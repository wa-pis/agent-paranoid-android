"""Exercise validation report deadlines through the registered MCP SDK tool."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from tests.mcp_sdk_helpers import call_tool_handler

from test_data_agent import mcp_generator_server as server
from test_data_agent.io import path_policy
from test_data_agent.io.commands import validate_dataset_artifacts
from test_data_agent.trino_work_budget import DEFAULT_QUERY_WORK_LIMITS, QueryWorkBudget
from test_data_agent.validation import DatasetValidationReport

pytest.importorskip("mcp")

_SPEC = """entities:
  - name: parcels
    row_count: 2
    primary_key: parcel_id
    fields:
      - name: parcel_id
        data_type: integer
        is_identifier: true
      - name: parcel_state
        data_type: string
generation_settings:
  seed: 12
  output_format: json
"""


def _workspace(monkeypatch: pytest.MonkeyPatch, root: Path, *, scalable: bool) -> dict[Path, bytes]:
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(root))
    spec = _SPEC
    if scalable:
        spec += """  execution_policy:
    engine: scalable-v1
    workers: 1
    batch_size: 1
    max_memory_bytes: 4294967296
"""
    (root / "spec.yaml").write_text(spec)
    server.generate_dataset("spec.yaml", "generated")
    return _snapshot(root)


def _snapshot(root: Path) -> dict[Path, bytes]:
    return {path.relative_to(root): path.read_bytes() for path in root.rglob("*") if path.is_file()}


def _call_validation(clock: list[float], *, with_report: bool = True) -> tuple[bool, str]:
    from anyio import run
    from mcp import types

    limits = replace(DEFAULT_QUERY_WORK_LIMITS, max_invocation_seconds=1.0)
    budget = QueryWorkBudget(limits, monotonic_clock=lambda: clock[0])
    mcp = server.create_generator_mcp(
        server.generator_mcp_services(work_limits=limits, budget_provider=lambda: budget),
        strict_arguments=True,
    )
    assert mcp is not None
    args = {"spec_path": "spec.yaml", "rows_folder": "generated"}
    if with_report:
        args["output_path"] = "report.json"
    request = types.CallToolRequest(
        method="tools/call",
        params=types.CallToolRequestParams(name="validate_dataset", arguments=args),
    )
    result = run(call_tool_handler, mcp, request).root
    payload = json.loads(result.model_dump_json())
    return result.isError, next(item["text"] for item in payload["content"] if item["type"] == "text")


def _check_no_rows(payload: str, original: dict[Path, bytes]) -> None:
    rows = json.loads(original[Path("generated/parcels.json")])
    assert len(rows) == 2
    assert all(row["parcel_state"] not in payload for row in rows)


@pytest.mark.parametrize(
    ("phase", "with_report", "scalable"),
    [
        ("response", False, False),
        ("response", True, False),
        ("report JSON", True, False),
        ("report JSON", True, True),
        ("installed report", True, False),
    ],
)
def test_validation_deadline_rejects_late_reports_and_metadata(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    phase: str,
    with_report: bool,
    scalable: bool,
) -> None:
    original = _workspace(monkeypatch, tmp_path, scalable=scalable)
    output = tmp_path / "report.json"
    clock = [0.0]
    phases: list[str] = []
    model_dump = DatasetValidationReport.model_dump
    model_dump_json = DatasetValidationReport.model_dump_json
    fsync = path_policy.os.fsync

    def dump(report: DatasetValidationReport, *args: Any, **kwargs: Any) -> Any:
        payload = model_dump(report, *args, **kwargs)
        phases.append("response")
        if phase == "response":
            clock[0] = 2.0
        return payload

    def dump_json(report: DatasetValidationReport, *args: Any, **kwargs: Any) -> str:
        payload = model_dump_json(report, *args, **kwargs)
        phases.append("report JSON")
        if phase == "report JSON":
            clock[0] = 2.0
        return payload

    def sync(descriptor: int) -> None:
        fsync(descriptor)
        if output.is_file():
            phases.append("installed report")
            if phase == "installed report":
                clock[0] = 2.0

    monkeypatch.setattr(DatasetValidationReport, "model_dump", dump)
    monkeypatch.setattr(DatasetValidationReport, "model_dump_json", dump_json)
    monkeypatch.setattr(path_policy.os, "fsync", sync)
    is_error, payload = _call_validation(clock, with_report=with_report)

    assert phase in phases
    assert is_error
    assert phases[-1] == phase
    assert "invocation seconds" in payload
    assert str(tmp_path) not in payload
    _check_no_rows(payload, original)
    assert _snapshot(tmp_path) == original


@pytest.mark.parametrize("scalable", [False, True])
def test_timely_validation_publishes_the_same_report_as_the_mcp_response(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, scalable: bool,
) -> None:
    original = _workspace(monkeypatch, tmp_path, scalable=scalable)
    is_error, payload = _call_validation([0.0])

    assert not is_error
    _check_no_rows(payload, original)
    response = json.loads(payload)
    assert response["operation"] == "validate_dataset"
    assert response["rows_folder"] == "generated"
    assert response["report_path"] == "report.json"
    assert response["validation"]["valid"] is True
    current = _snapshot(tmp_path)
    report = current.pop(Path("report.json"))
    assert json.loads(report) == response["validation"]
    assert current == original

    cli_output = tmp_path / "cli-report.json"
    validate_dataset_artifacts(tmp_path / "spec.yaml", tmp_path / "generated", output_path=cli_output)
    assert cli_output.read_bytes() == report


def test_validation_preserves_a_destination_created_during_serialization(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = _workspace(monkeypatch, tmp_path, scalable=False)
    output = tmp_path / "report.json"
    contents = b'{"fictional": "concurrent output"}'
    model_dump_json = DatasetValidationReport.model_dump_json

    def dump_json(report: DatasetValidationReport, *args: Any, **kwargs: Any) -> str:
        payload = model_dump_json(report, *args, **kwargs)
        with output.open("xb") as handle:
            handle.write(contents)
        return payload

    monkeypatch.setattr(DatasetValidationReport, "model_dump_json", dump_json)
    is_error, payload = _call_validation([0.0])

    assert is_error
    assert contents.decode() not in payload
    assert str(tmp_path) not in payload
    _check_no_rows(payload, original)
    assert _snapshot(tmp_path) == {**original, Path("report.json"): contents}


def test_validation_rollback_preserves_a_concurrent_destination(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    original = _workspace(monkeypatch, tmp_path, scalable=False)
    output = tmp_path / "report.json"
    replacement = tmp_path / "replacement.json"
    replacement.write_bytes(b'{"fictional": "concurrent output"}')
    contents = replacement.read_bytes()
    clock = [0.0]
    fsync = path_policy.os.fsync

    def replace_before_expiry(descriptor: int) -> None:
        fsync(descriptor)
        if output.is_file() and replacement.is_file():
            replacement.replace(output)
            clock[0] = 2.0

    monkeypatch.setattr(path_policy.os, "fsync", replace_before_expiry)
    is_error, payload = _call_validation(clock)

    assert clock[0] == 2.0
    assert is_error
    assert contents.decode() not in payload
    assert str(tmp_path) not in payload
    _check_no_rows(payload, original)
    assert _snapshot(tmp_path) == {**original, Path("report.json"): contents}
