"""Cooperative deadline checks for the ordinary local dataset reader."""

from __future__ import annotations

import json
from collections.abc import Iterator
from dataclasses import dataclass, field, replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from test_data_agent.cli import main
from test_data_agent.core import parquet_limits
from test_data_agent.io import parquet_encoding, readers
from test_data_agent.profiling.budget import LocalProfileBudget, LocalProfileDimension, LocalProfileLimitError
from test_data_agent.trino_work_budget import DEFAULT_QUERY_WORK_LIMITS, QueryWorkBudget

pa = pytest.importorskip("pyarrow")
pq = pytest.importorskip("pyarrow.parquet")

_MARKER = "fictional copper parcel"


@dataclass
class _Trace:
    expire_at: str | None
    conversion_seconds: float = 0.0
    now: float = 0.0
    events: list[str] = field(default_factory=list)

    def visit(self, operation: str) -> None:
        self.events.append(operation)
        if operation == "conversion return":
            self.now += self.conversion_seconds
        if self.expire_at == operation:
            self.now = 1.0


def _write_parquet(path: Path, count: int) -> None:
    pq.write_table(pa.table({
        "quantity": pa.array(range(count), type=pa.int64()),
        "label": pa.array([_MARKER] * count, type=pa.string()),
    }), path, row_group_size=1)


def _observe_parquet(monkeypatch: pytest.MonkeyPatch, trace: _Trace) -> None:
    native_file = pq.ParquetFile
    enforce_files = readers.enforce_input_files
    inspect_batch = readers.inspect_parquet_batch
    enforce_cell_count = parquet_limits.enforce_input_cell_count
    decode_rows = parquet_encoding.decode_batch_rows

    class ObservedMetadata:
        def __init__(self, native: Any) -> None:
            self.native = native

        def __getattr__(self, name: str) -> Any:
            return getattr(self.native, name)

        def row_group(self, index: int) -> SimpleNamespace:
            group = self.native.row_group(index)
            trace.visit(f"footer group {index}")

            def column(column_index: int) -> Any:
                result = group.column(column_index)
                trace.visit(f"footer column {column_index}")
                return result

            return SimpleNamespace(column=column)

    class ObservedParquetFile:
        def __init__(self, path: Path) -> None:
            self.native = native_file(path)
            trace.visit("file open")

        @property
        def metadata(self) -> ObservedMetadata:
            trace.visit("read metadata")
            return ObservedMetadata(self.native.metadata)

        def iter_batches(self, *, batch_size: int) -> Iterator[Any]:
            batches = self.native.iter_batches(batch_size=batch_size)
            trace.visit(f"start {batch_size}-row iterator")

            def advance() -> Iterator[Any]:
                while True:
                    trace.visit("batch pull")
                    try:
                        batch = next(batches)
                    except StopIteration:
                        trace.visit("exhaustion")
                        return
                    trace.visit("batch return")
                    yield batch

            return advance()

    def inspect(batch: Any, **kwargs: Any) -> tuple[int, int]:
        trace.visit("inspection start")
        result = inspect_batch(batch, **kwargs)
        trace.visit("inspection return")
        return result

    def check_files(paths: list[Path]) -> None:
        enforce_files(paths)
        trace.visit("input preflight")

    def count_cell(count: int, *, label: str) -> None:
        enforce_cell_count(count, label=label)
        trace.visit("logical cell")

    def convert(batch: Any) -> list[dict[str, Any]]:
        trace.visit("conversion start")
        result = decode_rows(batch)
        trace.visit("conversion return")
        return result

    monkeypatch.setenv("TEST_DATA_AGENT_MAX_LOCAL_PROFILE_SECONDS", "1")
    monkeypatch.setattr(readers, "LocalProfileBudget", lambda: LocalProfileBudget(clock=lambda: trace.now))
    monkeypatch.setattr(pq, "ParquetFile", ObservedParquetFile)
    monkeypatch.setattr(readers, "enforce_input_files", check_files)
    monkeypatch.setattr(readers, "inspect_parquet_batch", inspect)
    monkeypatch.setattr(parquet_limits, "enforce_input_cell_count", count_cell)
    monkeypatch.setattr(parquet_encoding, "decode_batch_rows", convert)


@pytest.mark.parametrize(("operation", "count", "stage"), [
    ("input preflight", 2, "dataset Parquet file open"),
    ("file open", 2, "dataset Parquet file open"),
    ("footer group 0", 2, "Parquet expanded-size metadata"),
    ("footer column 0", 2, "Parquet expanded-size metadata"),
    ("start 256-row iterator", 2, "dataset Parquet batch read"),
    ("batch return", 2, "dataset Parquet batch read"),
    ("logical cell", 2, "Parquet logical inspection"),
    ("inspection return", 2, "dataset Parquet row conversion"),
    ("conversion return", 2, "dataset Parquet row conversion"),
    ("exhaustion", 0, "dataset Parquet batch read"),
    ("exhaustion", 2, "dataset Parquet batch read"),
])
def test_parquet_expiry_rejects_before_the_next_operation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, operation: str, count: int, stage: str,
) -> None:
    source = tmp_path / "parcel.parquet"
    _write_parquet(source, count)
    original = source.read_bytes()
    trace = _Trace(operation)
    _observe_parquet(monkeypatch, trace)

    with pytest.raises(LocalProfileLimitError) as caught:
        readers.load_dataset_rows(tmp_path)

    assert caught.value.dimension is LocalProfileDimension.DEADLINE_SECONDS
    assert caught.value.attempted == caught.value.limit == 1.0
    assert caught.value.stage == stage
    assert _MARKER not in str(caught.value)
    assert trace.events[-1] == operation
    assert source.read_bytes() == original
    if operation == "logical cell":
        assert trace.events.count("logical cell") == 1


def test_parquet_files_share_the_original_reader_deadline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    _write_parquet(tmp_path / "parcel-a.parquet", 1)
    _write_parquet(tmp_path / "parcel-b.parquet", 1)
    trace = _Trace(None, conversion_seconds=0.5)
    _observe_parquet(monkeypatch, trace)

    with pytest.raises(LocalProfileLimitError) as caught:
        readers.load_dataset_rows(tmp_path)

    assert caught.value.attempted == caught.value.limit == 1.0
    assert caught.value.stage == "dataset Parquet row conversion"
    assert trace.events.count("conversion return") == 2
    assert trace.events.count("exhaustion") == 1
    assert trace.events[-1] == "conversion return"


def test_timely_mixed_dataset_reader_preserves_rows(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    _write_parquet(tmp_path / "parcel.parquet", 2)
    _write_parquet(tmp_path / "empty.parquet", 0)
    (tmp_path / "warehouse.csv").write_text("quantity\n7\n")
    trace = _Trace(None)
    _observe_parquet(monkeypatch, trace)

    assert readers.load_dataset_rows(tmp_path) == {
        "empty": [],
        "parcel": [{"quantity": index, "label": _MARKER} for index in range(2)],
        "warehouse": [{"quantity": "7"}],
    }
    assert trace.events.count("start 256-row iterator") == 2
    assert trace.events.count("exhaustion") == 2


@pytest.mark.parametrize("overwrite", [False, True])
def test_cli_expiry_during_parquet_read_leaves_report_destination_unmodified(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str], overwrite: bool,
) -> None:
    bundle = tmp_path / "bundle"
    bundle.mkdir()
    source = bundle / "parcel.parquet"
    _write_parquet(source, 2)
    original = source.read_bytes()
    spec = tmp_path / "spec.json"
    spec.write_text(json.dumps({"entities": [{
        "name": "parcel", "row_count": 2, "fields": [
            {"name": "quantity", "data_type": "integer"},
            {"name": "label", "data_type": "string"},
        ],
    }]}))
    report = tmp_path / "validation.json"
    previous = b'{"previous":true}'
    if overwrite:
        report.write_bytes(previous)
    trace = _Trace("batch return")
    _observe_parquet(monkeypatch, trace)

    assert main([
        "validate", str(spec), str(bundle), "--json", "--output", str(report),
        *(["--overwrite"] if overwrite else []),
    ]) == 2
    captured = capsys.readouterr()
    error = json.loads(captured.out)["error"]
    assert error["code"] == "invalid_input"
    assert "local profile deadline_seconds budget exceeded" in error["message"]
    for private in (_MARKER, source.name, str(bundle), str(report)):
        assert private not in captured.out + captured.err
    assert trace.events[-1] == "batch return"
    if overwrite:
        assert report.read_bytes() == previous
    else:
        assert not report.exists()
    assert source.read_bytes() == original


@pytest.mark.parametrize("expire", [True, False])
def test_strict_mcp_parquet_validation_uses_the_captured_request_deadline(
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
    spec.write_text(json.dumps({
        "entities": [{
            "name": "parcels", "row_count": 2, "primary_key": "parcel_id", "fields": [
                {"name": "parcel_id", "data_type": "integer", "is_identifier": True},
                {"name": "parcel_note", "data_type": "string"},
            ],
        }],
        "generation_settings": {"seed": 12, "output_format": "parquet"},
    }))
    server.generate_dataset("spec.json", "generated", output_format="parquet", seed=12)
    generated = tmp_path / "generated"
    expected_report = validate_dataset_artifacts(spec, generated).model_dump(mode="json")
    notes = pq.read_table(generated / "parcels.parquet", columns=["parcel_note"]).column(0).to_pylist()
    before = {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()}

    trace = _Trace("batch return" if expire else None)
    _observe_parquet(monkeypatch, trace)
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_LOCAL_PROFILE_SECONDS", "60")
    limits = replace(DEFAULT_QUERY_WORK_LIMITS, max_invocation_seconds=1.0)
    budget = QueryWorkBudget(limits, monotonic_clock=lambda: trace.now)
    mcp = server.create_generator_mcp(
        server.generator_mcp_services(work_limits=limits, budget_provider=lambda: budget),
        strict_arguments=True,
    )
    assert mcp is not None
    output = "reader-validation.json"
    request = types.CallToolRequest(
        method="tools/call",
        params=types.CallToolRequestParams(name="validate_dataset", arguments={
            "spec_path": spec.name, "rows_folder": generated.name, "output_path": output,
        }),
    )
    result = run(call_tool_handler, mcp, request).root
    payload = next(item["text"] for item in json.loads(result.model_dump_json())["content"] if item["type"] == "text")
    report = tmp_path / output
    after = {path: path.read_bytes() for path in tmp_path.rglob("*") if path.is_file()}

    assert len(notes) == 2
    assert all(note not in payload for note in notes)
    assert str(tmp_path) not in payload
    if expire:
        assert result.isError
        assert "query work budget exceeded for invocation seconds" in payload
        assert output not in payload
        assert trace.events[-1] == "batch return"
        assert not report.exists()
    else:
        assert not result.isError
        assert trace.events[-1] == "exhaustion"
        response = json.loads(payload)
        assert response["validation"] == expected_report == json.loads(after.pop(report))
        assert response["report_path"] == output
    assert after == before
