"""Ordinary JSON validation retains the input deadline through inspection."""

from __future__ import annotations

import json
from dataclasses import dataclass, field, replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from test_data_agent.cli import main
from test_data_agent.core import limits, serialization
from test_data_agent.io import readers
from test_data_agent.profiling.budget import LocalProfileBudget, LocalProfileDimension, LocalProfileLimitError
from test_data_agent.trino_work_budget import DEFAULT_QUERY_WORK_LIMITS, QueryWorkBudget

_LABEL = "fictional blue parcel"
_ROWS = [{"quantity": 1, "label": _LABEL}, {"quantity": 2, "label": _LABEL}]


@dataclass
class _Trace:
    expire_after: str | None = None
    parse_seconds: float = 0.0
    now: float = 0.0
    events: list[str] = field(default_factory=list)

    def visit(self, operation: str) -> None:
        self.events.append(operation)
        if operation == "parse":
            self.now += self.parse_seconds
        if operation == self.expire_after:
            self.now = 1.0


def _observe_json(monkeypatch: pytest.MonkeyPatch, trace: _Trace, *sources: Path) -> None:
    names = {path.name for path in sources}
    labels = {f"JSON {name!r}" for name in names}
    payloads = {path.read_text() for path in sources}
    read_text = readers.read_limited_text
    enforce_cells = limits.enforce_input_cell_count

    class ObservedText(str):
        def __getitem__(self, key: Any) -> str:
            value = super().__getitem__(key)
            if isinstance(key, slice):
                trace.visit("scan block")
            return value

    def read(path: Path, **options: Any) -> str:
        result = read_text(path, **options)
        if path.name in names:
            trace.visit("read")
            if trace.expire_after == "scan block":
                return ObservedText(result)
        return result

    def parse(text: str) -> Any:
        result = json.loads(text)
        if text in payloads:
            trace.visit("parse")
        return result

    def count(value: int, *, label: str) -> None:
        enforce_cells(value, label=label)
        if label in labels:
            trace.visit("cell")

    monkeypatch.setenv("TEST_DATA_AGENT_MAX_LOCAL_PROFILE_SECONDS", "1")
    monkeypatch.setattr(readers, "LocalProfileBudget", lambda: LocalProfileBudget(clock=lambda: trace.now))
    monkeypatch.setattr(readers, "read_limited_text", read)
    monkeypatch.setattr(serialization, "json", SimpleNamespace(loads=parse))
    monkeypatch.setattr(limits, "enforce_input_cell_count", count)


@pytest.mark.parametrize(("operation", "payload"), [
    ("read", _ROWS),
    ("parse", _ROWS),
    ("parse", {"ignored": _LABEL}),
    ("cell", [*_ROWS, {"label": [1, {"nested": [2, _LABEL]}]}]),
    ("scan block", _ROWS),
])
def test_json_expiry_rejects_before_further_work(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, operation: str, payload: Any,
) -> None:
    source = tmp_path / "parcel.json"
    text = json.dumps(payload)
    if operation == "scan block":
        text = " " * (128 * 1024) + text
    source.write_text(text)
    original = source.read_bytes()
    trace = _Trace(expire_after=operation)
    _observe_json(monkeypatch, trace, source)

    with pytest.raises(LocalProfileLimitError) as caught:
        readers.load_dataset_rows(tmp_path)

    assert caught.value.dimension is LocalProfileDimension.DEADLINE_SECONDS
    assert caught.value.attempted == caught.value.limit == 1.0
    assert trace.events[-1] == operation
    assert trace.events.count(operation) == 1
    assert _LABEL not in str(caught.value) and str(source) not in str(caught.value)
    assert source.read_bytes() == original


def test_json_files_share_one_deadline(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    first, second = tmp_path / "parcel-a.json", tmp_path / "parcel-b.json"
    for path in (first, second):
        path.write_text(json.dumps(_ROWS))
    trace = _Trace(parse_seconds=0.5)
    _observe_json(monkeypatch, trace, first, second)

    with pytest.raises(LocalProfileLimitError):
        readers.load_dataset_rows(tmp_path)

    assert trace.events.count("parse") == 2
    assert trace.events.count("cell") == 4
    assert trace.events[-1] == "parse"


def test_json_scan_preserves_escaped_quotes_across_blocks(tmp_path: Path) -> None:
    source = tmp_path / "parcel.json"
    prefix = '[{"label":"'
    # Put an escape at the end of one block and its quote in the next.
    text = prefix + "x" * (4095 - len(prefix)) + '\\"' + "[" * 200 + '"}]'
    source.write_text(text)

    assert readers.load_dataset_rows(tmp_path) == {"parcel": json.loads(text)}


def test_json_inspection_preserves_existing_limit_order(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_JSON_DEPTH", "2")
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_INPUT_CELL_CHARS", "3")
    rows = [{"label": {"nested": {"value": 1}}}, {"label": _LABEL}]

    with pytest.raises(limits.InputLimitError, match="values must contain <= 3 characters"):
        limits.inspect_json_rows(rows, label="fictional JSON")


def _write_spec(path: Path) -> None:
    path.write_text(json.dumps({
        "entities": [{
            "name": "parcel", "row_count": 2, "fields": [
                {"name": "quantity", "data_type": "integer"},
                {"name": "label", "data_type": "string"},
            ],
        }],
        "generation_settings": {"seed": 12, "output_format": "json"},
    }))


@pytest.mark.parametrize(("operation", "overwrite"), [("read", False), ("cell", True)])
def test_late_json_cli_read_never_writes_a_report(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
    operation: str, overwrite: bool,
) -> None:
    bundle = tmp_path / "bundle"
    bundle.mkdir()
    source = bundle / "parcel.json"
    source.write_text(json.dumps(_ROWS))
    original = source.read_bytes()
    spec = tmp_path / "spec.json"
    _write_spec(spec)
    report = tmp_path / "report.json"
    previous = b'{"previous":true}\n'
    if overwrite:
        report.write_bytes(previous)
    trace = _Trace(expire_after=operation)
    _observe_json(monkeypatch, trace, source)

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
def test_strict_mcp_json_checks_the_captured_request_before_inspection(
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
    server.generate_dataset(spec.name, "generated", output_format="json", seed=12)
    generated = tmp_path / "generated"
    expected_report = validate_dataset_artifacts(spec, generated).model_dump(mode="json")
    source = generated / "parcel.json"
    original = source.read_bytes()

    trace = _Trace(expire_after="parse" if expire else None)
    _observe_json(monkeypatch, trace, source)
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_LOCAL_PROFILE_SECONDS", "60")
    work_limits = replace(DEFAULT_QUERY_WORK_LIMITS, max_invocation_seconds=1.0)
    budget = QueryWorkBudget(work_limits, monotonic_clock=lambda: trace.now)
    mcp = server.create_generator_mcp(
        server.generator_mcp_services(work_limits=work_limits, budget_provider=lambda: budget),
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
    response = next(item["text"] for item in json.loads(result.model_dump_json())["content"] if item["type"] == "text")

    assert str(tmp_path) not in response
    if expire:
        assert result.isError
        assert "query work budget exceeded for invocation seconds" in response
        assert report.name not in response
        assert trace.events == ["read", "parse"]
        assert not report.exists()
    else:
        assert not result.isError
        assert trace.events.count("cell") == 4
        assert json.loads(response)["validation"] == expected_report == json.loads(report.read_bytes())
    assert source.read_bytes() == original
