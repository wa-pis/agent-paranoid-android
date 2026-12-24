"""Validation reports cannot replace their own fictional inputs."""

from __future__ import annotations

import hashlib
import json
import os
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from collections.abc import Iterator

import pytest

from test_data_agent.agent_contracts import AgentCompletionCheckpoint
from test_data_agent.cli import main
from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.limits import GenerationBudget
from test_data_agent.io import commands, scalable_validation
from test_data_agent.io.workflows import generate_dataset_bundle


@dataclass(frozen=True)
class _Inputs:
    root: Path
    bundle: Path
    spec: Path
    scalable: bool = False

    def arguments(self, output: Path, *, overwrite: bool = True) -> list[str]:
        return [
            "validate", str(self.spec), str(self.bundle), "--json", "--output", str(output),
            *(["--overwrite"] if overwrite else []),
        ]


@pytest.fixture(params=[
    pytest.param((False, "csv"), id="ordinary-csv"),
    pytest.param((False, "json"), id="ordinary-json"),
    pytest.param((False, "parquet"), id="ordinary-parquet"),
    pytest.param((True, "csv"), id="scalable-csv"),
    pytest.param((True, "json"), id="scalable-json"),
    pytest.param((True, "parquet"), id="scalable-parquet"),
])
def inputs(request: pytest.FixtureRequest, tmp_path: Path) -> _Inputs:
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
                {"name": "quantity", "data_type": "integer"},
            ],
        }],
        "generation_settings": settings,
    })
    bundle = tmp_path / "synthetic-bundle"
    generate_dataset_bundle(spec, output_folder=bundle)
    external_spec = tmp_path / "reviewed-spec.yaml"
    external_spec.write_bytes((bundle / "dataset_spec.yaml").read_bytes())
    # Model an already completed synthetic agent bundle, without issuing an
    # approval or exercising a transformation/receipt consumer.
    checkpoint = AgentCompletionCheckpoint(
        plan_id="0" * 32, profile_sha256="0" * 64, reviewed_spec_sha256="0" * 64,
        manifest_sha256=hashlib.sha256((bundle / "generation_manifest.json").read_bytes()).hexdigest(),
        source_type="fictional", row_counts={"parcels": 2}, seed=12,
        output_format=spec.generation_settings.output_format, validation_valid=True,
    )
    (bundle / "agent_completion.json").write_text(checkpoint.model_dump_json(), encoding="utf-8")
    return _Inputs(tmp_path, bundle, external_spec, scalable)


def _snapshot(root: Path) -> dict[Path, tuple[bytes, int, int, str | None]]:
    return {
        path.relative_to(root): (
            path.read_bytes(), path.lstat().st_dev, path.lstat().st_ino,
            os.readlink(path) if path.is_symlink() else None,
        )
        for path in root.rglob("*") if path.is_file()
    }


def _alias(target: Path, output: Path, kind: str) -> Path:
    if kind == "same-path":
        return target
    if kind == "hardlink":
        os.link(target, output)
    else:
        output.symlink_to(target)
    return output


def _assert_rejected_unchanged(
    inputs: _Inputs, output: Path, capsys: pytest.CaptureFixture[str],
    *, extra_arguments: list[str] | None = None,
    expected_error: str = "input and output paths must be different",
) -> None:
    before = _snapshot(inputs.root)
    entries = frozenset(inputs.root.rglob("*"))
    assert main(inputs.arguments(output) + (extra_arguments or [])) == 2
    captured = capsys.readouterr()
    status = json.loads(captured.out)
    assert status["ok"] is False
    assert status["error"]["code"] == "invalid_input"
    assert status["error"]["message"] == expected_error
    assert captured.err == ""
    assert str(inputs.root) not in captured.out
    assert "Validation passed:" not in captured.out
    assert _snapshot(inputs.root) == before
    assert frozenset(inputs.root.rglob("*")) == entries


@pytest.mark.parametrize("alias", ["same-path", "hardlink", "symlink"])
@pytest.mark.parametrize("target_kind", [
    "external-spec", "saved-spec", "data", "manifest", "report", "checkpoint", "statistics",
])
def test_validate_report_preserves_spec_and_every_bundle_input(
    inputs: _Inputs, capsys: pytest.CaptureFixture[str], alias: str, target_kind: str,
) -> None:
    targets = {
        "external-spec": inputs.spec,
        "saved-spec": inputs.bundle / "dataset_spec.yaml",
        "data": next(inputs.bundle.glob("parcels.*")),
        "manifest": inputs.bundle / "generation_manifest.json",
        "report": inputs.bundle / "validation_report.json",
        "checkpoint": inputs.bundle / "agent_completion.json",
    }
    if inputs.scalable:
        targets["statistics"] = inputs.bundle / "generation_statistics.json"
    elif target_kind == "statistics":
        pytest.skip("ordinary generation does not emit a statistics artifact")
    assert set(targets.values()) == {inputs.spec, *inputs.bundle.iterdir()}
    output = _alias(targets[target_kind], inputs.root / "report-alias.json", alias)
    _assert_rejected_unchanged(inputs, output, capsys)


def test_validate_report_preserves_spec_reached_through_input_symlink(
    inputs: _Inputs, capsys: pytest.CaptureFixture[str],
) -> None:
    link = inputs.root / "spec-link.yaml"
    link.symlink_to(inputs.spec)
    via_link = _Inputs(inputs.root, inputs.bundle, link, inputs.scalable)
    _assert_rejected_unchanged(
        via_link, inputs.spec, capsys,
        expected_error="symbolic link inputs are not allowed: 'spec-link.yaml'",
    )


def test_validate_report_rejects_relative_parent_components(
    inputs: _Inputs, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.chdir(inputs.root)
    output = Path("synthetic-bundle") / ".." / inputs.spec.name
    _assert_rejected_unchanged(inputs, output, capsys)


@pytest.mark.parametrize("alias", ["same-path", "hardlink", "symlink"])
def test_validate_report_still_protects_external_rule_input(
    inputs: _Inputs, capsys: pytest.CaptureFixture[str], alias: str,
) -> None:
    rules = inputs.root / "reviewed-rules.json"
    rules.write_text('{"field_rules": []}', encoding="utf-8")
    output = _alias(rules, inputs.root / "rules-alias.json", alias)
    _assert_rejected_unchanged(inputs, output, capsys, extra_arguments=["--business-rules", str(rules)])


@pytest.mark.parametrize("destination", ["absent", "overwrite", "no-overwrite"])
def test_validate_report_keeps_unrelated_destination_permission(
    inputs: _Inputs, capsys: pytest.CaptureFixture[str], destination: str,
) -> None:
    output = inputs.root / "comparison-report.json"
    previous = b'{"previous": "independent fictional report"}\n'
    if destination != "absent":
        output.write_bytes(previous)
    before = _snapshot(inputs.root)
    expected = (inputs.bundle / "validation_report.json").read_bytes()
    overwrite = destination == "overwrite"
    assert main(inputs.arguments(output, overwrite=overwrite)) == (2 if destination == "no-overwrite" else 0)
    captured = capsys.readouterr()
    status = json.loads(captured.out)
    after = _snapshot(inputs.root)
    assert {path: value for path, value in after.items() if path != Path(output.name)} == {
        path: value for path, value in before.items() if path != Path(output.name)
    }
    assert captured.err == ""
    assert previous.decode().strip() not in captured.out
    assert expected.decode() not in captured.out
    if destination == "no-overwrite":
        assert status["error"]["code"] == "invalid_input"
        assert output.read_bytes() == previous
        assert after == before
    else:
        assert status["ok"] is True
        assert output.read_bytes() == expected
        assert status["artifacts"] == [str(output)]
    assert set(inputs.root.iterdir()) == {inputs.bundle, inputs.spec, output}


def _ordinary_inputs(tmp_path: Path, *, sql: bool = False) -> _Inputs:
    spec = tmp_path / "spec.json"
    spec.write_text(DatasetSpec.model_validate({
        "entities": [{"name": "items", "row_count": 2,
                      "fields": [{"name": "quantity", "data_type": "integer"}]}],
    }).model_dump_json(), encoding="utf-8")
    bundle = tmp_path / "rows"
    bundle.mkdir()
    data = bundle / ("items.sql" if sql else "items.json")
    data.write_text(
        'INSERT INTO "items" ("quantity") VALUES (1);\n'
        'INSERT INTO "items" ("quantity") VALUES (2);\n' if sql else
        '[{"quantity": 1}, {"quantity": 2}]', encoding="utf-8",
    )
    return _Inputs(tmp_path, bundle, spec)


def test_ordinary_validation_still_allows_new_report_inside_input_folder(
    tmp_path: Path, capsys: pytest.CaptureFixture[str],
) -> None:
    inputs = _ordinary_inputs(tmp_path)
    before = _snapshot(tmp_path)
    output = inputs.bundle / "new-report.json"
    assert main(inputs.arguments(output, overwrite=False)) == 0
    status = json.loads(capsys.readouterr().out)
    assert status["ok"] is True
    assert json.loads(output.read_text())["valid"] is True
    after = _snapshot(tmp_path)
    del after[output.relative_to(tmp_path)]
    assert after == before


@pytest.mark.parametrize("alias", ["same-path", "hardlink", "symlink"])
def test_validate_report_preserves_ordinary_sql_input(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], alias: str,
) -> None:
    inputs = _ordinary_inputs(tmp_path, sql=True)
    output = _alias(inputs.bundle / "items.sql", tmp_path / "report-alias.json", alias)
    _assert_rejected_unchanged(inputs, output, capsys)


@pytest.mark.parametrize("location", ["ignored-input-entry", "output"])
@pytest.mark.parametrize("external_rules", [False, True])
@pytest.mark.parametrize("debug", [False, True])
def test_report_path_resolution_sanitizes_older_python_symlink_loop_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
    location: str, external_rules: bool, debug: bool,
) -> None:
    inputs = _ordinary_inputs(tmp_path)
    extra_arguments = ["--debug"] if debug else []
    if external_rules:
        rules = tmp_path / "rules.json"
        rules.write_text(
            '{"field_rules": [{"table": "items", "field": "quantity", "allowed_values": [1, 2]}]}',
            encoding="utf-8",
        )
        extra_arguments.extend(["--business-rules", str(rules)])
    loop = (inputs.bundle if location == "ignored-input-entry" else tmp_path) / "self-loop"
    loop.symlink_to(loop.name)
    identity = loop.lstat()
    resolve = Path.resolve
    visited: list[Path] = []

    def older_python_resolve(path: Path, *args: Any, **kwargs: Any) -> Path:
        if path == loop:
            visited.append(path)
            # Python 3.11/3.12 raise this exception for an actual looping link;
            # recent Python treats strict=False loops differently.
            raise RuntimeError(f"Symlink loop from {path}")
        return resolve(path, *args, **kwargs)

    monkeypatch.setattr(Path, "resolve", older_python_resolve)
    output = loop if location == "output" else tmp_path / "comparison-report.json"
    _assert_rejected_unchanged(
        inputs, output, capsys, extra_arguments=extra_arguments,
        expected_error="unsafe filesystem path",
    )
    assert visited == [loop]
    assert loop.is_symlink() and os.readlink(loop) == loop.name
    assert (loop.lstat().st_dev, loop.lstat().st_ino) == (identity.st_dev, identity.st_ino)


def test_validation_without_report_skips_report_input_guard(
    inputs: _Inputs, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    before = _snapshot(inputs.root)

    def reject_guard(*args: Any, **kwargs: Any) -> None:
        pytest.fail("validation without a report must not run report destination protection")

    monkeypatch.setattr(commands, "ensure_paths_distinct", reject_guard)
    assert main(["validate", str(inputs.spec), str(inputs.bundle), "--json"]) == 0
    status = json.loads(capsys.readouterr().out)
    assert status["ok"] is True
    assert _snapshot(inputs.root) == before


@pytest.mark.parametrize("expire_at", ["next-entry", "exhaustion"])
def test_report_input_inventory_keeps_the_original_validation_deadline(
    inputs: _Inputs, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
    expire_at: str,
) -> None:
    before = _snapshot(inputs.root)
    output = inputs.root / "comparison-report.json"
    clock = [0.0]
    starts: list[float] = []
    completed = False
    yielded: list[str] = []
    budget = GenerationBudget(60.0, clock=lambda: clock[0])
    scan = os.scandir
    owner = scalable_validation if inputs.scalable else commands
    name = "validate_scalable_bundle" if inputs.scalable else "validate_dataset"
    validate = getattr(owner, name)

    def make_budget(*, max_seconds: float | None = None) -> GenerationBudget:
        assert max_seconds == (60.0 if inputs.scalable else None)
        starts.append(clock[0])
        return budget

    def validation_returned(*args: Any, **kwargs: Any) -> Any:
        nonlocal completed
        assert kwargs["budget"] is budget
        result = validate(*args, **kwargs)
        completed = True
        # Instrument only report preflight. Python 3.12's real validation
        # walks the bundle using the full scandir iterator protocol.
        monkeypatch.setattr(os, "scandir", scan_with_expiry)
        return result

    @contextmanager
    def scan_with_expiry(path: Any) -> Iterator[Any]:
        with scan(path) as entries:
            if not completed or Path(path) != inputs.bundle:
                yield entries
                return

            def expired_entries() -> Iterator[os.DirEntry[str]]:
                for index, entry in enumerate(entries):
                    yielded.append(entry.name)
                    if expire_at == "next-entry" and index == 1:
                        clock[0] = 61.0
                    yield entry
                if expire_at == "exhaustion":
                    clock[0] = 61.0

            yield expired_entries()

    monkeypatch.setattr(commands, "generation_budget_for_invocation", make_budget)
    monkeypatch.setattr(owner, name, validation_returned)
    assert main(inputs.arguments(output)) == 2
    captured = capsys.readouterr()
    monkeypatch.setattr(os, "scandir", scan)
    status = json.loads(captured.out)
    assert starts == [0.0]
    assert completed
    assert len(yielded) == (2 if expire_at == "next-entry" else len(list(inputs.bundle.iterdir())))
    assert status["error"]["code"] == "invalid_input"
    assert "exceeded the 60 second budget" in status["error"]["message"]
    assert captured.err == "" and str(inputs.root) not in captured.out
    assert _snapshot(inputs.root) == before
    assert not output.exists()
