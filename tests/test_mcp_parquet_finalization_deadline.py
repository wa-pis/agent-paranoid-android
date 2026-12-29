"""Exercise Parquet finalization deadlines through the registered SDK tool."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest
from tests.mcp_sdk_helpers import call_tool_handler

from test_data_agent import mcp_generator_server as server, safety
from test_data_agent.adapters import parquet_dataset
from test_data_agent.core import privacy
from test_data_agent.core.dataset import DatasetProfile
from test_data_agent.io import artifacts
from test_data_agent.trino_work_budget import DEFAULT_QUERY_WORK_LIMITS, QueryWorkBudget

pytest.importorskip("mcp")
pa = pytest.importorskip("pyarrow")
pq = pytest.importorskip("pyarrow.parquet")

_ENTITY = "fictional_parcels"
_FIELDS = ("parcel_quantity", "parcel_width", "parcel_status")
_ROW_MARKER = "fictional cobalt parcel status"
_OUTPUT = "profile.json"


@pytest.fixture
def parquet_workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, bytes]:
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(tmp_path))
    source = tmp_path / "fictional-source.parquet"
    pq.write_table(pa.table({
        _FIELDS[0]: [1, 2, 2],
        _FIELDS[1]: [4, None, 8],
        _FIELDS[2]: [_ROW_MARKER, "waiting", None],
    }), source, row_group_size=1)
    return source, source.read_bytes()


def _call_profile(source: Path, clock: list[float]) -> tuple[bool, str]:
    from anyio import run
    from mcp import types

    limits = replace(DEFAULT_QUERY_WORK_LIMITS, max_invocation_seconds=1.0)
    budget = QueryWorkBudget(limits, monotonic_clock=lambda: clock[0])
    mcp = server.create_generator_mcp(
        server.generator_mcp_services(work_limits=limits, budget_provider=lambda: budget),
        strict_arguments=True,
    )
    assert mcp is not None
    request = types.CallToolRequest(
        method="tools/call",
        params=types.CallToolRequestParams(name="profile_parquet", arguments={
            "input_path": source.name,
            "output_path": _OUTPUT,
            "table_name": _ENTITY,
        }),
    )
    result = run(call_tool_handler, mcp, request).root
    payload = json.loads(result.model_dump_json())
    return result.isError, next(item["text"] for item in payload["content"] if item["type"] == "text")


@pytest.mark.parametrize("phase", [
    "adapter complete",
    f"schema name {_ENTITY}",
    f"profile field {_FIELDS[0]}",
    "profile summary",
    "profile serialization",
])
def test_parquet_deadline_stops_before_the_next_finalization_operation(
    parquet_workspace: tuple[Path, bytes], monkeypatch: pytest.MonkeyPatch, phase: str,
) -> None:
    source, original = parquet_workspace
    clock = [0.0]
    visited: list[str] = []
    adapt = parquet_dataset.parquet_file_to_dataset_profile
    classify_name = privacy.infer_sensitive_value_type
    classify_field = safety.is_sensitive_field
    summarize = server.profile_summary
    dump_json = DatasetProfile.model_dump_json
    write_bounded_text = artifacts.write_bounded_text

    def visit(operation: str) -> None:
        visited.append(operation)
        if operation == phase:
            clock[0] = 2.0

    def complete_adapter(*args: Any, **kwargs: Any) -> DatasetProfile:
        profile = adapt(*args, **kwargs)
        visit("adapter complete")
        return profile

    def check_schema_name(name: Any) -> str | None:
        result = classify_name(name)
        if "adapter complete" in visited:
            visit(f"schema name {name}")
        return result

    def check_profile_field(name: str, semantic_type: str | None = None) -> bool:
        result = classify_field(name, semantic_type)
        if "adapter complete" in visited:
            visit(f"profile field {name}")
        return result

    def finish_summary(profile: DatasetProfile) -> dict[str, Any]:
        result = summarize(profile)
        visit("profile summary")
        return result

    def serialize_profile(profile: DatasetProfile, *args: Any, **kwargs: Any) -> str:
        result = dump_json(profile, *args, **kwargs)
        visit("profile serialization")
        return result

    def begin_publication(*args: Any, **kwargs: Any) -> None:
        visit("profile publication")
        write_bounded_text(*args, **kwargs)

    monkeypatch.setattr(parquet_dataset, "parquet_file_to_dataset_profile", complete_adapter)
    monkeypatch.setattr(privacy, "infer_sensitive_value_type", check_schema_name)
    monkeypatch.setattr(safety, "is_sensitive_field", check_profile_field)
    monkeypatch.setattr(server, "profile_summary", finish_summary)
    monkeypatch.setattr(DatasetProfile, "model_dump_json", serialize_profile)
    monkeypatch.setattr(artifacts, "write_bounded_text", begin_publication)
    is_error, payload = _call_profile(source, clock)

    assert clock[0] == 2.0
    assert visited[0] == "adapter complete"
    assert is_error
    assert "query work budget exceeded for invocation seconds" in payload
    for private in (str(source.parent), source.name, _OUTPUT, _ENTITY, *_FIELDS, _ROW_MARKER):
        assert private not in payload
    assert list(source.parent.iterdir()) == [source]
    assert source.read_bytes() == original
    assert visited[visited.index(phase) + 1:] == []


def test_timely_parquet_profile_keeps_the_aggregate_response_and_saved_profile(
    parquet_workspace: tuple[Path, bytes],
) -> None:
    source, original = parquet_workspace
    expected_profile = parquet_dataset.parquet_file_to_dataset_profile(source, table_name=_ENTITY)

    is_error, payload = _call_profile(source, [0.0])

    assert not is_error
    assert json.loads(payload) == {
        "operation": "profile_parquet",
        "profile_path": _OUTPUT,
        "source_type": "parquet",
        "entity_count": 1,
        "entities": [{
            "name": _ENTITY, "row_count": 3, "field_count": len(_FIELDS), "sensitive_field_count": 0,
        }],
    }
    artifact = source.with_name(_OUTPUT)
    saved = artifact.read_bytes()
    assert saved == expected_profile.model_dump_json(indent=2).encode()
    assert _ROW_MARKER.encode() not in saved
    assert set(source.parent.iterdir()) == {source, artifact}
    assert source.read_bytes() == original
