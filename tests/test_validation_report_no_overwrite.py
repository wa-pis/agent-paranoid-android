"""Validation CLI publication honors overwrite permission across real file races."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest

from test_data_agent.cli import main
from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.io import commands, path_policy
from test_data_agent.io.readers import load_dataset_rows
from test_data_agent.io.workflows import generate_dataset_bundle
from test_data_agent.validation import DatasetValidationReport

_COMPETING_REPORT = b'{"previous": "independent fictional report"}\n'


@pytest.fixture(params=[
    pytest.param((False, "csv"), id="ordinary-csv"),
    pytest.param((False, "json"), id="ordinary-json"),
    pytest.param((False, "parquet"), id="ordinary-parquet"),
    pytest.param((True, "csv"), id="scalable-csv"),
    pytest.param((True, "json"), id="scalable-json"),
    pytest.param((True, "parquet"), id="scalable-parquet"),
])
def bundle(request: pytest.FixtureRequest, tmp_path: Path) -> Path:
    scalable, output_format = request.param
    if output_format == "parquet":
        pytest.importorskip("pyarrow")
    settings: dict[str, Any] = {"seed": 12, "output_format": output_format}
    if scalable:
        settings["execution_policy"] = {
            "engine": "scalable-v1", "batch_size": 1,
            "max_seconds": 60.0, "max_memory_bytes": 4 * 1024**3,
        }
    spec = DatasetSpec.model_validate({
        "entities": [{
            "name": "parcels", "row_count": 2, "primary_key": "parcel_id",
            "fields": [
                {"name": "parcel_id", "data_type": "integer", "is_identifier": True},
                {"name": "parcel_label", "data_type": "string"},
            ],
        }],
        "generation_settings": settings,
    })
    folder = tmp_path / "synthetic-bundle"
    generate_dataset_bundle(spec, output_folder=folder)
    return folder


@pytest.mark.parametrize("overwrite", [False, True], ids=["no-overwrite", "overwrite"])
@pytest.mark.parametrize("race_at", ["preflight", "serialization", "installation"])
def test_validation_report_respects_overwrite_during_publication_races(
    bundle: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str], overwrite: bool, race_at: str,
) -> None:
    original = {path.name: path.read_bytes() for path in bundle.iterdir()}
    expected_report = original["validation_report.json"]
    fictional_labels = [row["parcel_label"] for row in load_dataset_rows(bundle)["parcels"]]
    output = tmp_path / "comparison-report.json"
    parent = tmp_path.stat()
    parent_identity = (parent.st_dev, parent.st_ino)
    competing_identity: tuple[int, int] | None = None
    events: list[str] = []
    injections: list[str] = []
    preflight = commands.ensure_file_output_available
    dump_json = DatasetValidationReport.model_dump_json
    replace = path_policy.os.replace
    link = path_policy.os.link

    def create_competing_report(phase: str) -> None:
        nonlocal competing_identity
        if race_at != phase:
            return
        # A distinct writer wins the previously absent destination at this phase.
        with output.open("xb") as handle:
            handle.write(_COMPETING_REPORT)
        installed = output.stat()
        competing_identity = (installed.st_dev, installed.st_ino)
        injections.append(phase)

    def inspect_destination(path: Path, *, overwrite: bool = False) -> None:
        preflight(path, overwrite=overwrite)
        if path == output:
            events.append("preflight")
            create_competing_report("preflight")

    def serialize(report: DatasetValidationReport, *args: Any, **kwargs: Any) -> str:
        text = dump_json(report, *args, **kwargs)
        events.append("serialization")
        create_competing_report("serialization")
        return text

    def is_report_install(source: Any, destination: Any, kwargs: dict[str, Any]) -> bool:
        source_name = Path(os.fsdecode(source)).name
        destination_name = Path(os.fsdecode(destination)).name
        if (destination_name != output.name
                or not source_name.startswith(f".{output.name}.")
                or not source_name.endswith(".tmp")):
            return False
        descriptor = kwargs.get("dst_dir_fd")
        if descriptor is None:
            return False
        directory = os.fstat(descriptor)
        return (directory.st_dev, directory.st_ino) == parent_identity

    def install_by_replace(source: Any, destination: Any, **kwargs: Any) -> None:
        if is_report_install(source, destination, kwargs):
            events.append("installation")
            create_competing_report("installation")
        replace(source, destination, **kwargs)

    def install_by_link(source: Any, destination: Any, **kwargs: Any) -> None:
        if is_report_install(source, destination, kwargs):
            events.append("installation")
            create_competing_report("installation")
        link(source, destination, **kwargs)

    monkeypatch.setattr(commands, "ensure_file_output_available", inspect_destination)
    monkeypatch.setattr(DatasetValidationReport, "model_dump_json", serialize)
    # Hook both real publication primitives: no-overwrite uses link, overwrite
    # uses replace. The .tmp filter deliberately excludes rollback hard links.
    monkeypatch.setattr(path_policy.os, "replace", install_by_replace)
    monkeypatch.setattr(path_policy.os, "link", install_by_link)

    args = ["validate", str(bundle / "dataset_spec.yaml"), str(bundle),
            "--json", "--output", str(output)]
    exit_code = main(args + (["--overwrite"] if overwrite else []))
    captured = capsys.readouterr()
    assert injections == [race_at]
    assert competing_identity is not None
    # The descriptor policy converts publication OSError into this sanitized
    # ValueError, which retains the CLI's existing invalid-input contract.
    assert exit_code == (0 if overwrite else 2)

    raw_output = captured.out + captured.err
    assert captured.err == ""
    assert all(label not in raw_output for label in fictional_labels)
    assert _COMPETING_REPORT.decode().strip() not in raw_output
    assert expected_report.decode() not in raw_output
    status = json.loads(captured.out)
    if overwrite:
        assert events == ["preflight", "serialization", "installation"]
        assert status["ok"] is True and status["exit_code"] == 0
        assert status["status"] == "succeeded"
        assert status["artifacts"] == [str(output)]
        assert output.read_bytes() == expected_report
    else:
        assert events == (["preflight", "serialization", "installation"]
                          if race_at == "installation" else ["preflight", "serialization"])
        assert status["ok"] is False
        assert status["error"] == {
            "code": "invalid_input", "message": "unsafe filesystem path",
            "command": "test-data-agent validate", "exit_code": 2,
            "retryable": False, "help": None,
        }
        assert "Validation passed:" not in raw_output
        assert str(tmp_path) not in raw_output and output.name not in raw_output
        assert output.read_bytes() == _COMPETING_REPORT
        installed = output.stat()
        assert (installed.st_dev, installed.st_ino) == competing_identity

    # The input bundle is immutable, and neither staged nor rollback files leak.
    assert {path.name: path.read_bytes() for path in bundle.iterdir()} == original
    assert set(tmp_path.iterdir()) == {bundle, output}
