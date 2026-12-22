"""Ordinary CSV validation uses its original input deadline."""

from __future__ import annotations

import json
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import pytest

from test_data_agent.cli import main
from test_data_agent.io import readers
from test_data_agent.io.csv_encoding import CSV_ENCODING
from test_data_agent.profiling.budget import LocalProfileBudget, LocalProfileDimension, LocalProfileLimitError
from test_data_agent.trino_work_budget import DEFAULT_QUERY_WORK_LIMITS, QueryWorkBudget

_LABEL = "fictional copper parcel"


@dataclass
class _Trace:
    expire_after: str | None = None
    row_seconds: float = 0.0
    now: float = 0.0
    events: list[str] = field(default_factory=list)

    def visit(self, operation: str) -> None:
        self.events.append(operation)
        if operation == "row":
            self.now += self.row_seconds
        if operation == self.expire_after:
            self.now = 1.0


def _observe_csv(monkeypatch: pytest.MonkeyPatch, trace: _Trace) -> None:
    detect_encoding = readers.detect_csv_encoding
    validate_headers = readers.validate_csv_headers
    decode_cell = readers.decode_csv_cell

    class ObservedCSVReader(readers.ScopedDictReader):
        def __next__(self) -> dict[str, Any]:
            try:
                row = super().__next__()
            except StopIteration:
                trace.visit("exhaustion")
                raise
            trace.visit("row")
            return row

    def detect(path: Path) -> str:
        encoding = detect_encoding(path)
        trace.visit("encoding")
        return encoding

    def headers(names: list[str] | None) -> list[str]:
        fields = validate_headers(names)
        trace.visit("headers")
        return fields

    def decode(value: str | None) -> str | None:
        decoded = decode_cell(value)
        if decoded == _LABEL:
            trace.visit("conversion")
        return decoded

    monkeypatch.setenv("TEST_DATA_AGENT_MAX_LOCAL_PROFILE_SECONDS", "1")
    monkeypatch.setattr(readers, "LocalProfileBudget", lambda: LocalProfileBudget(clock=lambda: trace.now))
    monkeypatch.setattr(readers, "ScopedDictReader", ObservedCSVReader)
    monkeypatch.setattr(readers, "detect_csv_encoding", detect)
    monkeypatch.setattr(readers, "validate_csv_headers", headers)
    monkeypatch.setattr(readers, "decode_csv_cell", decode)


def _write_rows(path: Path, count: int) -> None:
    path.write_text(
        "quantity,label\n" + "".join(f"{n},{_LABEL}\n" for n in range(1, count + 1)),
        encoding="utf-8-sig",
    )


@pytest.mark.parametrize("operation", ["encoding", "headers", "conversion", "exhaustion"])
def test_csv_expiry_rejects_before_further_work(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, operation: str,
) -> None:
    source = tmp_path / "parcel.csv"
    _write_rows(source, 0 if operation == "exhaustion" else 2)
    (tmp_path / "generation_manifest.json").write_text(json.dumps({"csv_encoding": CSV_ENCODING}))
    original = source.read_bytes()
    trace = _Trace(expire_after=operation)
    _observe_csv(monkeypatch, trace)

    with pytest.raises(LocalProfileLimitError) as caught:
        readers.load_dataset_rows(tmp_path)

    assert caught.value.dimension is LocalProfileDimension.DEADLINE_SECONDS
    assert caught.value.attempted == caught.value.limit == 1.0
    assert trace.events[-1] == operation
    assert _LABEL not in str(caught.value) and str(source) not in str(caught.value)
    assert source.read_bytes() == original


def test_csv_files_share_one_deadline(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ("parcel-a.csv", "parcel-b.csv"):
        _write_rows(tmp_path / name, 1)
    trace = _Trace(row_seconds=0.5)
    _observe_csv(monkeypatch, trace)

    with pytest.raises(LocalProfileLimitError):
        readers.load_dataset_rows(tmp_path)

    assert trace.events.count("row") == 2
    assert trace.events.count("exhaustion") == 1
    assert trace.events[-1] == "row"


def _write_spec(path: Path) -> None:
    path.write_text(json.dumps({
        "entities": [{
            "name": "parcel", "row_count": 2, "fields": [
                {"name": "quantity", "data_type": "integer"},
                {"name": "label", "data_type": "string"},
            ],
        }],
        "generation_settings": {"seed": 12, "output_format": "csv"},
    }))


@pytest.mark.parametrize(("operation", "overwrite"), [("row", False), ("exhaustion", True)])
def test_late_csv_cli_read_never_writes_a_report(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
    operation: str, overwrite: bool,
) -> None:
    bundle = tmp_path / "bundle"
    bundle.mkdir()
    _write_rows(bundle / "parcel.csv", 2)
    source = bundle / "parcel.csv"
    original = source.read_bytes()
    spec = tmp_path / "spec.json"
    _write_spec(spec)
    report = tmp_path / "report.json"
    previous = b'{"previous":true}\n'
    if overwrite:
        report.write_bytes(previous)
    trace = _Trace(expire_after=operation)
    _observe_csv(monkeypatch, trace)

    assert main([
        "validate", str(spec), str(bundle), "--json", "--output", str(report),
        *(["--overwrite"] if overwrite else []),
    ]) == 2
    captured = capsys.readouterr()
    error = json.loads(captured.out)["error"]
    assert error["code"] == "invalid_input"
    assert "local profile deadline_seconds budget exceeded" in error["message"]
    assert all(value not in captured.out + captured.err for value in (_LABEL, str(source), str(report)))
    assert trace.events[-1] == operation
    if overwrite:
        assert report.read_bytes() == previous
    else:
        assert not report.exists()
    assert source.read_bytes() == original


@pytest.mark.parametrize("expire", [True, False])
def test_strict_mcp_csv_checks_the_captured_request_before_advancing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, expire: bool,
) -> None:
    pytest.importorskip("mcp")
    from anyio import run
    from mcp import types
    from tests.mcp_sdk_helpers import call_tool_handler

    from test_data_agent import mcp_generator_server as server
    from test_data_agent.io.commands import validate_dataset_artifacts

    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(tmp_path))
    spec = tmp_path / "spec.json"
    _write_spec(spec)
    server.generate_dataset(spec.name, "generated", output_format="csv", seed=12)
    generated = tmp_path / "generated"
    expected_report = validate_dataset_artifacts(spec, generated).model_dump(mode="json")
    source = generated / "parcel.csv"
    original = source.read_bytes()

    trace = _Trace(expire_after="row" if expire else None)
    _observe_csv(monkeypatch, trace)
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_LOCAL_PROFILE_SECONDS", "60")
    limits = replace(DEFAULT_QUERY_WORK_LIMITS, max_invocation_seconds=1.0)
    budget = QueryWorkBudget(limits, monotonic_clock=lambda: trace.now)
    mcp = server.create_generator_mcp(
        server.generator_mcp_services(work_limits=limits, budget_provider=lambda: budget),
        strict_arguments=True,
    )
    assert mcp is not None
    report = tmp_path / "report.json"
    request = types.CallToolRequest(
        method="tools/call",
        params=types.CallToolRequestParams(name="validate_dataset", arguments={
            "spec_path": spec.name, "rows_folder": generated.name, "output_path": report.name,
        }),
    )
    result = run(call_tool_handler, mcp, request).root
    payload = next(item["text"] for item in json.loads(result.model_dump_json())["content"] if item["type"] == "text")

    assert str(tmp_path) not in payload
    if expire:
        assert result.isError
        assert "query work budget exceeded for invocation seconds" in payload
        assert report.name not in payload
        assert trace.events[-1] == "row"
        assert trace.events.count("row") == 1
        assert not report.exists()
    else:
        assert not result.isError
        assert trace.events[-1] == "exhaustion"
        assert json.loads(payload)["validation"] == expected_report == json.loads(report.read_bytes())
    assert source.read_bytes() == original
