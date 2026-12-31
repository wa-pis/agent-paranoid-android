"""Frozen B5 factory equivalence, using real invocation budgets and no transport I/O."""

from __future__ import annotations

import ast
import hashlib
import inspect
from dataclasses import asdict, replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from test_data_agent import mcp_generator_server, mcp_trino_server, trino_work_budget
from test_data_agent.io import transformation_query_sessions
from test_data_agent.trino_work_budget import DEFAULT_QUERY_WORK_LIMITS, QueryWorkBudget


# Literal B5 definitions: neither oracle resolves the newly shared factory.
_BASELINE_FACTORIES = {
    '_new_transport_work_budget': """def _new_transport_work_budget(
    raw_payload_bytes: int,
    *,
    work_limits: QueryWorkLimits = DEFAULT_QUERY_WORK_LIMITS,
) -> QueryWorkBudget:
    budget = QueryWorkBudget(work_limits)
    budget.consume_raw_transport_payload_bytes(raw_payload_bytes)
    return budget""",
    '_new_transport_query_work_budget': """def _new_transport_query_work_budget(
    raw_payload_bytes: int,
    *,
    work_limits: QueryWorkLimits = DEFAULT_QUERY_WORK_LIMITS,
) -> QueryWorkBudget:
    budget = QueryWorkBudget(work_limits)
    budget.consume_raw_transport_payload_bytes(raw_payload_bytes)
    return budget""",
}
_BASELINE_SOURCE_SHA256 = {'_new_transport_work_budget': '3421c2db66d16b087f959d5f8d3774d30b1248f66de02fe5c2dd2b317074ca5f', '_new_transport_query_work_budget': '8e138f2e351748b507599807dbeaeece46e9a2183bb0f0db8d1467922e98975f'}
_ENTRIES = (
    (mcp_generator_server, "_new_transport_work_budget"),
    (mcp_trino_server, "_new_transport_query_work_budget"),
)


def _legacy_factory(name: str) -> Any:
    namespace = {
        "QueryWorkBudget": QueryWorkBudget,
        "QueryWorkLimits": trino_work_budget.QueryWorkLimits,
        "DEFAULT_QUERY_WORK_LIMITS": DEFAULT_QUERY_WORK_LIMITS,
    }
    exec(compile(_BASELINE_FACTORIES[name], "<frozen-B5-factory>", "exec"), namespace)
    return namespace[name]


def _outcome(factory: Any, amount: int, limits: Any) -> object:
    try:
        budget = factory(amount, work_limits=limits)
    except Exception as error:
        return (
            type(error), error.args, vars(error), error.__cause__, error.__context__,
            error.__suppress_context__,
        )
    return type(budget), budget.limits is limits, asdict(budget.snapshot())


def test_frozen_sources_bind_both_original_definitions() -> None:
    shared = ast.parse(inspect.getsource(trino_work_budget._new_transport_work_budget))
    for name, source in _BASELINE_FACTORIES.items():
        assert hashlib.sha256(source.encode()).hexdigest() == _BASELINE_SOURCE_SHA256[name]
        baseline = ast.parse(source)
        baseline.body[0].name = "_new_transport_work_budget"
        assert ast.dump(shared, include_attributes=False) == ast.dump(baseline, include_attributes=False)
        assert not any(isinstance(node, ast.Name) and node.id in _BASELINE_FACTORIES
                       for node in ast.walk(ast.Module(body=baseline.body[0].body, type_ignores=[])))


@pytest.mark.parametrize("server,name", _ENTRIES)
@pytest.mark.parametrize("ceiling", [1, 7, DEFAULT_QUERY_WORK_LIMITS.raw_transport_payload_bytes])
@pytest.mark.parametrize("boundary", ["negative", "zero", "just_fit", "one_over"])
def test_factory_matches_frozen_budget_and_error_contract(
    server: Any, name: str, ceiling: int, boundary: str,
) -> None:
    limits = replace(DEFAULT_QUERY_WORK_LIMITS, raw_transport_payload_bytes=ceiling)
    amount = {"negative": -1, "zero": 0, "just_fit": ceiling, "one_over": ceiling + 1}[boundary]
    actual = _outcome(getattr(server, name), amount, limits)
    assert actual == _outcome(_legacy_factory(name), amount, limits)
    if boundary == "one_over":
        assert actual[0] is trino_work_budget.QueryWorkBudgetExceeded
        assert actual[2] == {
            "dimension": trino_work_budget.QueryWorkDimension.RAW_TRANSPORT_PAYLOAD_BYTES,
            "attempted": ceiling + 1, "limit": ceiling,
        }
    elif boundary == "negative":
        assert actual[0] is ValueError
        assert actual[1] == ("raw transport payload bytes must be non-negative",)
    else:
        assert actual[0] is QueryWorkBudget
        assert actual[1] is True
        assert actual[2]["raw_transport_payload_bytes"] == amount


@pytest.mark.parametrize("server,name", _ENTRIES)
def test_aliases_keep_default_identity_and_fresh_budget_state(server: Any, name: str) -> None:
    factory = getattr(server, name)
    assert factory is trino_work_budget._new_transport_work_budget
    parameter = inspect.signature(factory).parameters["work_limits"]
    assert parameter.kind is inspect.Parameter.KEYWORD_ONLY
    assert parameter.default is DEFAULT_QUERY_WORK_LIMITS
    first, second = factory(3), factory(0)
    assert first is not second
    assert first.limits is second.limits is DEFAULT_QUERY_WORK_LIMITS
    first.consume_raw_transport_payload_bytes(2)
    assert first.snapshot().raw_transport_payload_bytes == 5
    assert second.snapshot().raw_transport_payload_bytes == 0


@pytest.mark.parametrize("server,name", _ENTRIES)
def test_main_keeps_factory_replacement_seam(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, server: Any, name: str,
) -> None:
    events: list[object] = []
    runtime = object()
    limits = replace(DEFAULT_QUERY_WORK_LIMITS, max_invocation_seconds=3.0)

    def replacement(amount: int, *, work_limits: Any) -> QueryWorkBudget:
        events.append((amount, work_limits))
        return trino_work_budget._new_transport_work_budget(amount, work_limits=work_limits)

    def run(mcp: Any, *, max_payload_bytes: int, request_context_factory: Any) -> None:
        assert mcp is runtime
        assert max_payload_bytes == limits.raw_transport_payload_bytes
        budget = request_context_factory(1)
        assert budget.limits == limits
        assert budget.snapshot().raw_transport_payload_bytes == 1

    monkeypatch.setattr(server, "mcp", object())
    monkeypatch.setattr(server, name, replacement)
    monkeypatch.setattr(server, "audit_logger_from_env", lambda service: None)
    if server is mcp_generator_server:
        monkeypatch.setenv(server.MCP_MAX_INVOCATION_SECONDS_ENV, "3")
        for suffix, value in (("MAX_ACTIVE", "4"), ("MAX_CUMULATIVE_BYTES", "1024"), ("MAX_SECONDS", "3")):
            monkeypatch.setenv("TEST_DATA_AGENT_QUERY_SESSION_" + suffix, value)
        monkeypatch.setattr(server, "workspace_root", lambda: tmp_path)
        monkeypatch.setattr(transformation_query_sessions, "_ConfiguredQuerySessions",
                            lambda *args, **kwargs: SimpleNamespace(close=lambda: events.append("closed")))
        monkeypatch.setattr(server, "generator_mcp_services", lambda **kwargs: [])
        monkeypatch.setattr(server, "create_generator_mcp", lambda *args, **kwargs: runtime)
        monkeypatch.setattr(server, "run_bounded_generator_mcp", run)
    else:
        monkeypatch.setattr(server, "sqlglot", object())
        monkeypatch.setattr(server, "trino", object())
        monkeypatch.setattr(server.TrinoConfig, "from_env", classmethod(lambda cls: object()))
        monkeypatch.setattr(server, "query_work_limits_from_env", lambda: limits)
        monkeypatch.setattr(server, "trino_mcp_services", lambda **kwargs: [])
        monkeypatch.setattr(server, "create_trino_mcp", lambda tools: runtime)
        monkeypatch.setattr(server, "run_bounded_trino_mcp", run)
    assert server.main() == 0
    assert events[0] == (1, limits)
    assert len(events) == (2 if server is mcp_generator_server else 1)
    if server is mcp_generator_server:
        assert events[1] == "closed"
