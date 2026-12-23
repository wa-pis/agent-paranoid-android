"""Keep the ordinary CLI validation budget through report publication."""

from __future__ import annotations

import json
import os
import stat
from pathlib import Path
from typing import Any

import pytest

from test_data_agent.cli import main
from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.limits import GenerationBudget
from test_data_agent.io import commands, path_policy, writers
from test_data_agent.io.readers import load_dataset_rows
from test_data_agent.io.workflows import generate_dataset_bundle
from test_data_agent.validation import DatasetValidationReport

_VALIDATION_SECONDS = 60.0
_PREVIOUS = b'{"previous": "fictional report"}\n'


@pytest.fixture(params=["csv", "json", "parquet"])
def bundle(request: pytest.FixtureRequest, tmp_path: Path) -> Path:
    if request.param == "parquet":
        pytest.importorskip("pyarrow")
    spec = DatasetSpec.model_validate({
        "entities": [{
            "name": "parcels",
            "row_count": 2,
            "primary_key": "parcel_id",
            "fields": [
                {"name": "parcel_id", "data_type": "integer", "is_identifier": True},
                {"name": "parcel_label", "data_type": "string"},
            ],
        }],
        "generation_settings": {"seed": 12, "output_format": request.param},
    })
    folder = tmp_path / "synthetic-bundle"
    generate_dataset_bundle(spec, output_folder=folder)
    return folder


@pytest.mark.parametrize("overwrite", [False, True], ids=["new", "overwrite"])
@pytest.mark.parametrize("expire_at", ["validation return", "report serialization", "directory sync", None])
def test_ordinary_cli_report_keeps_the_validation_deadline(
    bundle: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
    overwrite: bool, expire_at: str | None,
) -> None:
    original = {path.name: path.read_bytes() for path in bundle.iterdir()}
    expected_report = original["validation_report.json"]
    fictional_labels = [row["parcel_label"] for row in load_dataset_rows(bundle)["parcels"]]
    output = tmp_path / "comparison-report.json"
    if overwrite:
        output.write_bytes(_PREVIOUS)

    now = 0.0
    starts: list[tuple[float | None, float]] = []
    events: list[str] = []
    build_report = commands.validate_dataset
    preflight = commands.ensure_file_output_available
    dump_json = DatasetValidationReport.model_dump_json
    open_writer = writers.atomic_binary_writer
    fsync = path_policy.os.fsync

    def make_budget(*, max_seconds: float | None = None) -> GenerationBudget:
        starts.append((max_seconds, now))
        return GenerationBudget(max_seconds=_VALIDATION_SECONDS, clock=lambda: now)

    def validation_returned(*args: Any, **kwargs: Any) -> DatasetValidationReport:
        nonlocal now
        report = build_report(*args, **kwargs)
        events.append("validation return")
        now = 61.0 if expire_at == "validation return" else 50.0
        return report

    def inspect_destination(path: Path, *, overwrite: bool = False) -> None:
        events.append("destination preflight")
        preflight(path, overwrite=overwrite)

    def serialize(report: DatasetValidationReport, *args: Any, **kwargs: Any) -> str:
        nonlocal now
        text = dump_json(report, *args, **kwargs)
        events.append("report serialization")
        if expire_at == "report serialization":
            # Eleven seconds only exhausts the original 60-second allowance.
            now += 11.0
        return text

    def start_staging(*args: Any, **kwargs: Any) -> Any:
        events.append("staging")
        return open_writer(*args, **kwargs)

    def sync(descriptor: int) -> None:
        nonlocal now
        fsync(descriptor)
        if not stat.S_ISDIR(os.fstat(descriptor).st_mode) or "directory sync" in events:
            return
        # Observe the real installed report before deadline-driven rollback.
        assert output.read_bytes() == expected_report
        events.append("directory sync")
        if expire_at == "directory sync":
            now += 11.0

    monkeypatch.setattr(commands, "generation_budget_for_invocation", make_budget)
    monkeypatch.setattr(commands, "validate_dataset", validation_returned)
    monkeypatch.setattr(commands, "ensure_file_output_available", inspect_destination)
    monkeypatch.setattr(DatasetValidationReport, "model_dump_json", serialize)
    monkeypatch.setattr(writers, "atomic_binary_writer", start_staging)
    monkeypatch.setattr(path_policy.os, "fsync", sync)

    args = ["validate", str(bundle / "dataset_spec.yaml"), str(bundle), "--json", "--output", str(output)]
    assert main(args + (["--overwrite"] if overwrite else [])) == (0 if expire_at is None else 2)
    captured = capsys.readouterr()
    assert starts == [(None, 0.0)]
    expected_events = ["validation return", "destination preflight", "report serialization", "staging", "directory sync"]
    if expire_at is not None:
        expected_events = expected_events[: expected_events.index(expire_at) + 1]
    assert events == expected_events
    raw_output = captured.out + captured.err
    assert all(label not in raw_output for label in fictional_labels)

    if expire_at is None:
        assert output.read_bytes() == expected_report
        status = json.loads(captured.out)
        assert status["ok"] is True and status["exit_code"] == 0
        assert status["artifacts"] == [str(output)] and captured.err == ""
    else:
        error = json.loads(captured.out)["error"]
        assert error["code"] == "invalid_input"
        assert "exceeded the 60 second budget" in error["message"]
        assert "Validation passed:" not in raw_output
        assert str(tmp_path) not in raw_output and output.name not in raw_output
        assert _PREVIOUS.decode().strip() not in raw_output
        if overwrite:
            assert output.read_bytes() == _PREVIOUS
        else:
            assert not output.exists()

    assert set(tmp_path.iterdir()) == ({bundle, output} if overwrite or expire_at is None else {bundle})
    assert {path.name: path.read_bytes() for path in bundle.iterdir()} == original
