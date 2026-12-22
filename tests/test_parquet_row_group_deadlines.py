"""Exercise the shared profiler's deadlines around native Parquet operations."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any

import pytest

from test_data_agent.adapters import parquet_dataset as adapter
from test_data_agent.cli import main
from test_data_agent.core.limits import InputLimitError
from test_data_agent.io import commands
from test_data_agent.profiling.budget import LocalProfileBudget, LocalProfileDimension, LocalProfileLimitError

pa = pytest.importorskip("pyarrow")
pq = pytest.importorskip("pyarrow.parquet")

_MARKER = "fictional cobalt parcel"


@dataclass
class _Trace:
    expire_at: str | None = None
    now: float = 0.0
    metadata_phase: str = "preflight"
    events: list[str] = field(default_factory=list)

    def record(self, event: str) -> None:
        self.events.append(event)
        if event == self.expire_at:
            self.now = 2.0

    def assert_stopped(self) -> None:
        assert self.now == 2.0
        assert self.events[-1] == self.expire_at


@dataclass
class _MetadataReads:
    native: Any
    trace: _Trace
    location: str = ""
    invalid_null_count: bool = False

    def __getattr__(self, attr: str) -> Any:
        value = getattr(self.native, attr)
        if attr in {"row_group", "column"}:
            def select(index: int) -> _MetadataReads:
                result = value(index)
                location = f"{self.location}/{index}"
                self.trace.record(f"{self.trace.metadata_phase}:{attr}{location}")
                return _MetadataReads(result, self.trace, location, self.invalid_null_count)

            return select
        if attr in {"num_rows", "total_uncompressed_size", "statistics", "path_in_schema",
                    "has_null_count", "null_count"}:
            self.trace.record(f"{self.trace.metadata_phase}:{attr}{self.location}")
        if attr == "statistics" and value is not None:
            return _MetadataReads(value, self.trace, self.location, self.invalid_null_count)
        if attr == "null_count" and self.invalid_null_count:
            return -1
        return value


def _observe_reads(monkeypatch: pytest.MonkeyPatch, trace: _Trace, *, invalid_null_count: bool = False) -> None:
    parquet_file = pq.ParquetFile
    inspect_batch = adapter.inspect_parquet_batch
    inspect_columns = adapter._inspect_parquet_columns

    class ObservedParquetFile:
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            self.native = parquet_file(*args, **kwargs)
            trace.record(f"pre_buffer={kwargs.get('pre_buffer')}")

        @property
        def metadata(self) -> _MetadataReads:
            return _MetadataReads(self.native.metadata, trace, invalid_null_count=invalid_null_count)

        def __getattr__(self, attr: str) -> Any:
            return getattr(self.native, attr)

        def iter_batches(self, **kwargs: Any) -> Iterator[Any]:
            if kwargs.get("row_groups") is None:
                groups = "all"
            else:
                groups = str(tuple(kwargs["row_groups"]))
            trace.record(f"open {groups} at {kwargs['batch_size']}")
            batches = self.native.iter_batches(**kwargs)

            def advance() -> Iterator[Any]:
                index = 0
                while True:
                    index += 1
                    trace.record(f"pull {groups} #{index}")
                    try:
                        batch = next(batches)
                    except StopIteration:
                        trace.record(f"exhausted {groups} #{index}")
                        return
                    trace.record(f"returned {groups} #{index}")
                    yield batch

            return advance()

    def inspect(batch: Any, **kwargs: Any) -> tuple[int, int]:
        trace.record(f"inspect {batch.num_rows} rows")
        return inspect_batch(batch, **kwargs)

    def scan(*args: Any, **kwargs: Any) -> Any:
        trace.record("enter payload scan")
        return inspect_columns(*args, **kwargs)

    def observe_metadata(phase: str, operation: Callable[..., Any]) -> Callable[..., Any]:
        def run(*args: Any, **kwargs: Any) -> Any:
            previous = trace.metadata_phase
            trace.metadata_phase = phase
            try:
                result = operation(*args, **kwargs)
                trace.record(f"{phase}:result")
                return result
            finally:
                trace.metadata_phase = previous

        return run

    monkeypatch.setattr(pq, "ParquetFile", ObservedParquetFile)
    monkeypatch.setattr(adapter, "inspect_parquet_batch", inspect)
    monkeypatch.setattr(adapter, "_inspect_parquet_columns", scan)
    monkeypatch.setattr(adapter, "enforce_parquet_metadata_limits", observe_metadata(
        "size", adapter.enforce_parquet_metadata_limits,
    ))
    monkeypatch.setattr(adapter, "_parquet_null_count", observe_metadata("null", adapter._parquet_null_count))


def _local_clock(monkeypatch: pytest.MonkeyPatch, clock: Callable[[], float]) -> None:
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_LOCAL_PROFILE_SECONDS", "1")
    def make_budget() -> LocalProfileBudget:
        return LocalProfileBudget(clock=clock)

    monkeypatch.setattr(adapter, "LocalProfileBudget", make_budget)
    monkeypatch.setattr(commands, "LocalProfileBudget", make_budget)


def _write_source(path: Path, *, rows: int = 3, group_size: int = 1, statistics: bool = True) -> Path:
    pq.write_table(pa.table({"quantity": list(range(rows)), "note": [_MARKER] * rows}), path,
                   row_group_size=group_size, write_statistics=statistics)
    return path


def _assert_python_deadline(source: Path) -> None:
    with pytest.raises(LocalProfileLimitError) as caught:
        adapter.parquet_file_to_dataset_profile(source)
    assert caught.value.dimension is LocalProfileDimension.DEADLINE_SECONDS
    assert caught.value.attempted == 2.0
    assert caught.value.limit == 1.0
    assert _MARKER not in str(caught.value)


@pytest.mark.parametrize("phase", [
    "enter payload scan",
    "open (0,) at 256",
    "returned (0,) #1",
    "exhausted (0,) #2",
])
def test_payload_expiry_stops_before_the_next_operation(tmp_path, monkeypatch, phase):
    source = _write_source(tmp_path / "fictional.parquet")
    trace = _Trace(phase)
    _observe_reads(monkeypatch, trace)
    _local_clock(monkeypatch, lambda: trace.now)

    _assert_python_deadline(source)

    trace.assert_stopped()
    assert "pre_buffer=False" in trace.events
    assert "open (1,) at 256" not in trace.events
    inspections = [event for event in trace.events if event.startswith("inspect ")]
    assert inspections == (["inspect 1 rows"] if phase.startswith("exhausted") else [])


def test_within_group_expiry_prevents_the_second_native_pull(tmp_path, monkeypatch):
    source = _write_source(tmp_path / "fictional.parquet", rows=258, group_size=257)
    trace = _Trace("last scalar of first batch")
    _observe_reads(monkeypatch, trace)
    _local_clock(monkeypatch, lambda: trace.now)
    observe_distinct = adapter._observe_distinct
    seen = 0

    def observe(evidence: Any, value: Any) -> None:
        nonlocal seen
        observe_distinct(evidence, value)
        seen += 1
        if seen == 256 * 2:
            trace.record("last scalar of first batch")

    monkeypatch.setattr(adapter, "_observe_distinct", observe)

    _assert_python_deadline(source)

    trace.assert_stopped()
    assert "inspect 256 rows" in trace.events
    assert "pull (0,) #2" not in trace.events


@pytest.mark.parametrize("phase", [
    "size:row_group/0",
    "size:column/0/0",
    "size:total_uncompressed_size/0/0",
    "size:total_uncompressed_size/2/1",
])
def test_footer_expiry_stops_before_more_metadata_or_payload(tmp_path, monkeypatch, phase):
    source = _write_source(tmp_path / "fictional.parquet")
    trace = _Trace(phase)
    _observe_reads(monkeypatch, trace)
    _local_clock(monkeypatch, lambda: trace.now)

    _assert_python_deadline(source)

    trace.assert_stopped()
    assert "size:result" not in trace.events
    assert "enter payload scan" not in trace.events


@pytest.mark.parametrize(("phase", "statistics", "invalid"), [
    ("null:row_group/0", True, False),
    ("null:column/0/0", True, False),
    ("null:statistics/0/0", False, False),
    ("null:has_null_count/0/0", True, False),
    ("null:null_count/0/0", True, True),
    ("null:null_count/2/0", True, False),
    ("null:num_rows", True, False),
])
def test_null_stat_expiry_cannot_accept_partial_or_unknown_evidence(
    tmp_path, monkeypatch, phase, statistics, invalid,
):
    source = _write_source(tmp_path / "fictional.parquet", statistics=statistics)
    trace = _Trace(phase)
    _observe_reads(monkeypatch, trace, invalid_null_count=invalid)
    _local_clock(monkeypatch, lambda: trace.now)

    _assert_python_deadline(source)

    trace.assert_stopped()
    assert "exhausted (2,) #2" in trace.events
    assert "null:result" not in trace.events


@pytest.mark.parametrize("overwrite", [False, True])
def test_cli_expiry_leaves_no_partial_profile(tmp_path, monkeypatch, capsys, overwrite):
    source = _write_source(tmp_path / "fictional.parquet")
    original = source.read_bytes()
    output = tmp_path / "profile.json"
    flags = []
    if overwrite:
        output.write_bytes(b'{"fictional_previous_profile":true}')
        flags = ["--overwrite"]
    trace = _Trace("returned (1,) #1")
    _observe_reads(monkeypatch, trace)
    _local_clock(monkeypatch, lambda: trace.now)

    assert main(["--json", "profile-parquet", str(source), "--output", str(output), *flags]) == 2

    trace.assert_stopped()
    assert trace.events.count("inspect 1 rows") == 1
    captured = capsys.readouterr()
    error = json.loads(captured.out)["error"]
    assert error["code"] == "invalid_input"
    assert "local profile deadline_seconds budget exceeded" in error["message"]
    for private in (_MARKER, str(source), str(output)):
        assert private not in captured.out + captured.err
    assert source.read_bytes() == original
    assert set(tmp_path.iterdir()) == ({source, output} if overwrite else {source})
    if overwrite:
        assert output.read_bytes() == b'{"fictional_previous_profile":true}'


def test_registered_mcp_uses_the_captured_deadline_while_local_time_is_live(tmp_path, monkeypatch):
    pytest.importorskip("mcp")
    from anyio import run
    from mcp import types
    from tests.mcp_sdk_helpers import call_tool_handler
    from test_data_agent import mcp_generator_server as server
    from test_data_agent.trino_work_budget import DEFAULT_QUERY_WORK_LIMITS, QueryWorkBudget

    source = _write_source(tmp_path / "fictional.parquet")
    original = source.read_bytes()
    output = "profile.json"
    trace = _Trace("open (1,) at 256")
    _observe_reads(monkeypatch, trace)
    _local_clock(monkeypatch, lambda: 0.0)
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(tmp_path))
    limits = replace(DEFAULT_QUERY_WORK_LIMITS, max_invocation_seconds=1.0)
    request_budget = QueryWorkBudget(limits, monotonic_clock=lambda: trace.now)
    service = server.create_generator_mcp(server.generator_mcp_services(
        work_limits=limits, budget_provider=lambda: request_budget,
    ), strict_arguments=True)
    assert service is not None
    request = types.CallToolRequest(method="tools/call", params=types.CallToolRequestParams(
        name="profile_parquet", arguments={"input_path": source.name, "output_path": output},
    ))

    result = run(call_tool_handler, service, request).root

    trace.assert_stopped()
    assert trace.events.count("inspect 1 rows") == 1
    assert result.isError
    payload = result.model_dump_json()
    assert "query work budget exceeded for invocation seconds" in payload
    for private in (_MARKER, str(tmp_path), source.name, output):
        assert private not in payload
    assert set(tmp_path.iterdir()) == {source}
    assert source.read_bytes() == original


def test_zero_row_parquet_keeps_complete_empty_evidence(tmp_path):
    source = tmp_path / "empty.parquet"
    pq.write_table(pa.table({"quantity": pa.array([], type=pa.int64())}), source)

    entity = adapter.parquet_file_to_dataset_profile(source).entities[0]

    assert entity.row_count == 0
    quantity = entity.field("quantity")
    assert quantity.unique_ratio == 0.0
    assert quantity.unique_ratio_kind == "exact"


@pytest.mark.parametrize("limit", ["nested cells", "decoded bytes", "dictionary expansion"])
def test_each_group_fits_but_together_exceeds_the_original_budget(tmp_path, monkeypatch, limit):
    if limit == "nested cells":
        values = pa.array([[True, False]] * 4)
        group_size = 2
        monkeypatch.setenv("TEST_DATA_AGENT_MAX_INPUT_CELLS", "6")
        error = "cells"
    else:
        values = pa.array(["fictional " * 128] * 32)
        if limit == "dictionary expansion":
            values = values.dictionary_encode()
        group_size = 16
        monkeypatch.setenv("TEST_DATA_AGENT_MAX_PARQUET_EXPANDED_BYTES", "32768")
        error = "decoded size"
    single = tmp_path / "single.parquet"
    multiple = tmp_path / "multiple.parquet"
    pq.write_table(pa.table({"note": values.slice(0, group_size)}), single, row_group_size=group_size)
    pq.write_table(pa.table({"note": values}), multiple, row_group_size=group_size)

    if limit == "dictionary expansion":
        with pq.ParquetFile(multiple) as native:
            assert pa.types.is_dictionary(native.schema_arrow.field("note").type)
            # The retained Arrow buffers alone fit; the logical values are the overage.
            assert sum(batch.nbytes for batch in native.iter_batches(batch_size=group_size)) < 32768
    assert adapter.parquet_file_to_dataset_profile(single).entities[0].row_count == group_size
    with pytest.raises(InputLimitError, match=error):
        adapter.parquet_file_to_dataset_profile(multiple)
