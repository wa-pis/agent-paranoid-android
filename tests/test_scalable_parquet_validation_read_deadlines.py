"""Cooperative deadline checks for streamed synthetic Parquet bundle validation."""

from __future__ import annotations

import builtins
import json
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, BinaryIO

import pytest

from test_data_agent.cli import main
from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.core.settings import OutputFormat
from test_data_agent.io import scalable_validation
from test_data_agent.io.workflows import generate_dataset_bundle
from test_data_agent.trino_work_budget import DEFAULT_QUERY_WORK_LIMITS, QueryWorkBudget

pa = pytest.importorskip("pyarrow")
pq = pytest.importorskip("pyarrow.parquet")
_MARKER = "fictional copper parcel"
_POLICY_SECONDS = 60.0


@dataclass
class _Trace:
    expire_at: str | None
    expires_to: float = 1.1
    conversion_seconds: float = 0.0
    now: float = 0.0
    events: list[str] = field(default_factory=list)

    def visit(self, operation: str) -> None:
        self.events.append(operation)
        if operation == "conversion return":
            self.now += self.conversion_seconds
        if self.expire_at == operation:
            self.now = self.expires_to


def _observe_parquet(monkeypatch: pytest.MonkeyPatch, trace: _Trace) -> None:
    native_file = pq.ParquetFile
    open_file = scalable_validation.open_regular_file

    @contextmanager
    def observed_open(path: Path) -> Iterator[BinaryIO]:
        with open_file(path) as handle:
            trace.visit("regular file open")
            yield handle

    class ObservedBatch:
        def __init__(self, batch: Any) -> None:
            self._batch = batch

        def to_pylist(self) -> list[dict[str, Any]]:
            trace.visit("conversion start")
            rows = self._batch.to_pylist()
            trace.visit("conversion return")
            return rows

    class ObservedParquetFile:
        def __init__(self, handle: BinaryIO) -> None:
            self._file = native_file(handle)
            trace.visit("Arrow open")

        @property
        def schema_arrow(self) -> Any:
            schema = self._file.schema_arrow
            trace.visit("schema return")
            return schema

        def iter_batches(self, *, batch_size: int) -> Iterator[ObservedBatch]:
            batches = self._file.iter_batches(batch_size=batch_size)
            trace.visit(f"start {batch_size}-row iterator")

            def advance() -> Iterator[ObservedBatch]:
                while True:
                    trace.visit("batch pull")
                    batch = next(batches, None)
                    if batch is None:
                        trace.visit("exhaustion")
                        return
                    trace.visit("batch return")
                    yield ObservedBatch(batch)

            return advance()

    monkeypatch.setattr(scalable_validation, "open_regular_file", observed_open)
    monkeypatch.setattr(pq, "ParquetFile", ObservedParquetFile)


def _bundle(
    tmp_path: Path, *, entity_names: tuple[str, ...] = ("parcels",), count: int = 4,
) -> tuple[DatasetSpec, Path]:
    spec = DatasetSpec.model_validate({
        "entities": [{
            "name": entity,
            "row_count": count,
            "primary_key": "item_id",
            "fields": [
                {"name": "item_id", "data_type": "integer", "is_identifier": True},
                {"name": "note", "data_type": "string"},
            ],
        } for entity in entity_names],
        "generation_settings": {
            "seed": 12,
            "output_format": "parquet",
            "execution_policy": {
                "engine": "scalable-v1",
                "max_seconds": _POLICY_SECONDS,
                "max_memory_bytes": 4 * 1024**3,
                "batch_size": 2,
            },
        },
    })
    folder = tmp_path / "synthetic-bundle"
    generate_dataset_bundle(spec, output_folder=folder)
    return spec, folder


def _bundle_bytes(folder: Path) -> dict[str, bytes]:
    return {path.name: path.read_bytes() for path in folder.iterdir() if path.is_file()}


@pytest.mark.parametrize(("phase", "count", "stage"), [
    ("before open", 2, "file open"),
    ("regular file open", 2, "file open"),
    ("PyArrow import", 2, "file open"),
    ("Arrow open", 2, "file open"),
    ("schema return", 2, "schema"),
    ("start 1-row iterator", 2, "batch read"),
    ("batch return", 2, "batch read"),
    ("conversion return", 2, "row conversion"),
    ("exhaustion", 0, "batch read"),
    ("exhaustion", 2, "batch read"),
])
def test_streamed_parquet_expiry_rejects_before_the_next_operation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, phase: str, count: int, stage: str,
) -> None:
    source = tmp_path / "fictional.parquet"
    pq.write_table(pa.table({"label": pa.array([_MARKER] * count, type=pa.string())}), source)
    original = source.read_bytes()
    trace = _Trace(phase)
    _observe_parquet(monkeypatch, trace)
    budget = GenerationBudget(max_seconds=1, clock=lambda: trace.now)
    rows = scalable_validation._rows(source, OutputFormat.PARQUET, ["label"], 1, check_deadline=budget.check)
    if phase == "before open":
        trace.visit("before open")
    import_module = builtins.__import__

    def observed_import(name: str, *args: Any, **kwargs: Any) -> Any:
        module = import_module(name, *args, **kwargs)
        if name == "pyarrow.parquet":
            trace.visit("PyArrow import")
        return module

    with monkeypatch.context() as imports:
        imports.setattr(builtins, "__import__", observed_import)
        with pytest.raises(GenerationLimitError, match=f"streaming Parquet {stage}") as caught:
            if phase == "exhaustion":
                assert [next(rows) for _ in range(count)] == [{"label": _MARKER}] * count
            next(rows)

    assert trace.events[-1] == phase
    assert _MARKER not in str(caught.value) and str(source) not in str(caught.value)
    assert source.read_bytes() == original


def test_scalable_parquet_entities_share_one_existing_deadline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    spec, folder = _bundle(tmp_path, entity_names=("parcels", "warehouses"), count=2)
    original = _bundle_bytes(folder)
    trace = _Trace(None, conversion_seconds=31.0)
    _observe_parquet(monkeypatch, trace)
    budget_calls: list[float] = []

    def make_budget(*, max_seconds: float) -> GenerationBudget:
        budget_calls.append(max_seconds)
        return GenerationBudget(max_seconds=max_seconds, clock=lambda: trace.now)

    monkeypatch.setattr(scalable_validation, "generation_budget_for_invocation", make_budget)
    consumed: list[str] = []

    with pytest.raises(GenerationLimitError, match="streaming Parquet row conversion"):
        scalable_validation.validate_scalable_bundle(
            spec, folder, check_batch=lambda values: consumed.extend(values),
        )

    assert budget_calls == [_POLICY_SECONDS]
    assert consumed == ["parcels"]
    assert trace.events.count("start 2-row iterator") == 2
    assert trace.events.count("exhaustion") == 1
    assert trace.events[-1] == "conversion return"
    assert _bundle_bytes(folder) == original


@pytest.mark.parametrize(("expire", "overwrite"), [(True, False), (True, True), (False, False)])
def test_cli_scalable_parquet_validation_deadline_and_report_parity(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
    expire: bool, overwrite: bool,
) -> None:
    _, folder = _bundle(tmp_path)
    original = _bundle_bytes(folder)
    notes = pq.read_table(folder / "parcels.parquet", columns=["note"]).column(0).to_pylist()
    report = tmp_path / "comparison.json"
    previous = b'{"previous":true}'
    if overwrite:
        report.write_bytes(previous)
    trace = _Trace("batch return" if expire else None, expires_to=_POLICY_SECONDS + 1)
    _observe_parquet(monkeypatch, trace)
    monkeypatch.setattr(scalable_validation, "generation_budget_for_invocation",
        lambda *, max_seconds: GenerationBudget(max_seconds=max_seconds, clock=lambda: trace.now))

    args = ["validate", str(folder / "dataset_spec.yaml"), str(folder), "--json", "--output", str(report)]
    assert main(args + (["--overwrite"] if overwrite else [])) == (2 if expire else 0)
    captured = capsys.readouterr()
    assert all(note not in captured.out + captured.err for note in notes)
    if expire:
        error = json.loads(captured.out)["error"]
        assert error["code"] == "invalid_input"
        assert error["message"] == "generation exceeded the 60 second budget during streaming Parquet batch read"
        assert str(tmp_path) not in captured.out + captured.err
        assert trace.events[-1] == "batch return"
        if overwrite:
            assert report.read_bytes() == previous
        else:
            assert not report.exists()
    else:
        assert trace.events.count("start 2-row iterator") == 1
        assert trace.events.count("conversion return") == 2
        assert trace.events[-1] == "exhaustion"
        assert json.loads(report.read_bytes()) == json.loads(original["validation_report.json"])
    assert _bundle_bytes(folder) == original


@pytest.mark.parametrize("expire", [True, False])
def test_strict_mcp_scalable_parquet_uses_the_captured_request_deadline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, expire: bool,
) -> None:
    pytest.importorskip("mcp")
    from anyio import run
    from mcp import types
    from tests.mcp_sdk_helpers import call_tool_handler

    from test_data_agent import mcp_generator_server as server

    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(tmp_path))
    _, folder = _bundle(tmp_path)
    original = _bundle_bytes(folder)
    notes = pq.read_table(folder / "parcels.parquet", columns=["note"]).column(0).to_pylist()
    trace = _Trace("batch return" if expire else None, expires_to=1.0)
    _observe_parquet(monkeypatch, trace)
    limits = replace(DEFAULT_QUERY_WORK_LIMITS, max_invocation_seconds=1.0)
    request_budget = QueryWorkBudget(limits, monotonic_clock=lambda: trace.now)
    mcp = server.create_generator_mcp(
        server.generator_mcp_services(work_limits=limits, budget_provider=lambda: request_budget),
        strict_arguments=True,
    )
    assert mcp is not None
    output = "mcp-report.json"
    request = types.CallToolRequest(
        method="tools/call",
        params=types.CallToolRequestParams(name="validate_dataset", arguments={
            "spec_path": f"{folder.name}/dataset_spec.yaml", "rows_folder": folder.name, "output_path": output,
        }),
    )
    result = run(call_tool_handler, mcp, request).root
    payload = next(item["text"] for item in json.loads(result.model_dump_json())["content"] if item["type"] == "text")
    report = tmp_path / output

    assert all(note not in payload for note in notes)
    assert str(tmp_path) not in payload
    if expire:
        assert result.isError
        assert "query work budget exceeded for invocation seconds" in payload
        assert trace.events[-1] == "batch return"
        assert not report.exists()
    else:
        assert not result.isError
        assert trace.events[-1] == "exhaustion"
        response = json.loads(payload)
        assert response["validation"] == json.loads(report.read_bytes()) == json.loads(original["validation_report.json"])
        assert response["report_path"] == output
    assert _bundle_bytes(folder) == original
