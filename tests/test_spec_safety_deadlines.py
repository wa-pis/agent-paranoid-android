"""Cooperative spec safety deadlines on finite fictional metadata."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import anyio
import mcp.types as types
import pytest

from test_data_agent import DatasetSpec, generate_dataset, safety, validate_dataset
from test_data_agent import mcp_generator_server as server
from test_data_agent.agent_contracts import AgentRequest, AgentSourceType
from test_data_agent.agent_planning import validate_spec_for_approval
from test_data_agent.core import limits
from test_data_agent.core.entity import EntitySpec
from test_data_agent.adapters.parallel_generation import ParallelGenerationPolicy, generate_dataset_parallel
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.core.privacy import PrivacyRule
from test_data_agent.generation import entity_generator
from test_data_agent.generation.scalable import check_scalable_spec
from test_data_agent.io import scalable as scalable_io, workflows
from test_data_agent.io.capacity import estimate_dataset_capacity
from test_data_agent.io.streaming_csv import write_streaming_csv
from test_data_agent.mcp_generator_transport import create_generator_mcp
from test_data_agent.postgres_sql_export import render_postgres_sql
from test_data_agent.trino_work_budget import DEFAULT_QUERY_WORK_LIMITS, QueryWorkBudget
from test_data_agent.validation.reconciliation import validate_privacy
from tests.mcp_sdk_helpers import call_tool_handler


def _spec(fields: list[dict[str, Any]], **kwargs: Any) -> DatasetSpec:
    return DatasetSpec.model_validate({
        "schema_version": "1.1",
        "entities": [{"name": "widgets", "row_count": 1, "fields": fields}],
        **kwargs,
    })


def _categorical_spec(fields: int, categories: int, *, scalable: bool = False) -> DatasetSpec:
    settings = {"execution_policy": {"require_distinct_rows": False}} if scalable else {}
    return _spec([
        {"name": f"label_{i}", "data_type": "string", "distribution": {
            "kind": "categorical", "categories": [
                {"value": f"fictional_{j}", "count": 1} for j in range(categories)
            ],
        }} for i in range(fields)
    ], generation_settings=settings, validation_settings={
        "validate_schema": False, "validate_relationships": False,
        "validate_constraints": False, "validate_privacy": True,
    })


def _expire_after(
    detector: Callable[..., Any], clock: list[float], budget: GenerationBudget,
    calls: list[int], *, on: int = 1,
) -> Callable[..., Any]:
    def detect(*args: Any, **kwargs: Any) -> Any:
        result = detector(*args, **kwargs)
        calls.append(budget._rule_evaluations)
        if len(calls) == on:
            clock[0] = 2.0
        return result
    return detect


@pytest.mark.parametrize("fields,categories", [(3, 1), (1, 3)])
@pytest.mark.parametrize("route", [
    "generation", "standalone_candidates", "post_solve", "report", "sql",
    "scalable", "parallel", "streaming",
])
def test_original_deadline_stops_spec_safety_before_another_detector_call(
    fields: int, categories: int, route: str, monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    spec = _categorical_spec(fields, categories, scalable=route == "scalable")
    rows = {"widgets": [{f"label_{i}": "fictional_0" for i in range(fields)}]}
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    budget.consume_rule_work(3)
    calls: list[int] = []
    # The post-solve case passes the complete first scan, then expires on the
    # first detector call of mandatory validation with reports disabled.
    if route == "post_solve":
        spec.validation_settings.validate_privacy = False
    expire_on = fields * categories + 1 if route == "post_solve" else 1
    monkeypatch.setattr(safety, "infer_category_value_signal", _expire_after(
        safety.infer_category_value_signal, clock, budget, calls, on=expire_on,
    ))
    if route == "standalone_candidates":
        monkeypatch.setattr(entity_generator, "GenerationBudget", lambda: budget)
    policy = ParallelGenerationPolicy(workers=1)
    routes = {
        "generation": lambda: generate_dataset(spec, 7, budget=budget),
        "standalone_candidates": lambda: entity_generator._generate_dataset_candidates(spec, 7),
        "post_solve": lambda: generate_dataset(spec, 7, budget=budget),
        "report": lambda: validate_dataset(rows, spec, budget=budget),
        "sql": lambda: render_postgres_sql(spec, rows, budget=budget),
        "scalable": lambda: check_scalable_spec(spec, budget=budget),
        "parallel": lambda: generate_dataset_parallel(spec, 7, budget=budget, policy=policy),
        "streaming": lambda: write_streaming_csv(
            spec, output_folder=tmp_path, seed=7, budget=budget, policy=policy,
        ),
    }
    with pytest.raises(GenerationLimitError, match="second budget"):
        routes[route]()
    assert len(calls) == expire_on
    assert calls[0] == 3
    assert budget._rule_evaluations == calls[-1]
    assert not list(tmp_path.iterdir())


def test_spec_safety_checks_preexpired_budget_even_for_empty_spec() -> None:
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    clock[0] = 2.0
    with pytest.raises(GenerationLimitError, match="second budget"):
        safety.assert_spec_safe(DatasetSpec(), budget=budget)


@pytest.mark.parametrize("boundary", ["single_category", "unsafe_category", "masked_pattern", "decimal_candidate"])
def test_spec_safety_checks_between_nested_candidates_and_before_completion(
    boundary: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    calls: list[int] = []
    if boundary in {"single_category", "unsafe_category"}:
        spec = _categorical_spec(1, 1)
        if boundary == "unsafe_category":
            spec = _spec([{"name": "label", "data_type": "string", "distribution": {
                "kind": "categorical", "categories": [{"value": "marker@invalid.example", "count": 1}],
            }}])
        monkeypatch.setattr(safety, "infer_category_value_signal", _expire_after(
            safety.infer_category_value_signal, clock, budget, calls,
        ))
    elif boundary == "masked_pattern":
        spec = _spec([{"name": "email", "data_type": "string", "sensitive": True,
                       "distribution": {"kind": "masked_patterns", "patterns": [
                           {"pattern": f"text_len_{size}", "count": 1} for size in (5, 6, 7)
                       ]}}])
        monkeypatch.setattr(safety, "_TEXT_LENGTH_PATTERN", SimpleNamespace(fullmatch=_expire_after(
            safety._TEXT_LENGTH_PATTERN.fullmatch, clock, budget, calls,
        )))
    else:
        spec = _spec([{"name": "amount", "data_type": "decimal", "distribution": {
            "kind": "decimal_range", "precision": 4, "scale": 2, "min": "12.30", "max": "13.40",
        }}])
        monkeypatch.setattr(safety, "infer_sensitive_value_type", _expire_after(
            safety.infer_sensitive_value_type, clock, budget, calls,
        ))
    with pytest.raises(GenerationLimitError, match="second budget"):
        safety.assert_spec_safe(spec, budget=budget)
    assert calls == [0]
    assert budget._rule_evaluations == 0


def test_spec_safety_checks_between_empty_entities() -> None:
    spec = DatasetSpec()
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    calls: list[float] = []
    armed = False

    class ObservedEntity(EntitySpec):
        def __getattribute__(self, name: str) -> Any:
            value = super().__getattribute__(name)
            if armed and name == "fields":
                calls.append(clock[0])
                clock[0] = 2.0
            return value

    spec.entities.extend(ObservedEntity(name=f"widget_{i}", row_count=1) for i in range(3))
    armed = True
    with pytest.raises(GenerationLimitError, match="second budget"):
        safety.assert_spec_safe(spec, budget=budget)
    assert calls == [0.0]
    assert budget._rule_evaluations == 0


def test_spec_safety_stops_privacy_rule_inspection_after_expiry() -> None:
    spec = _categorical_spec(1, 1)
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    calls: list[float] = []

    class ObservedRule(PrivacyRule):
        def __getattribute__(self, name: str) -> Any:
            value = super().__getattribute__(name)
            if name == "classification":
                calls.append(clock[0])
                clock[0] = 2.0
            return value

    spec.privacy_rules.extend(ObservedRule(classification="internal") for _ in range(3))
    assert not calls
    with pytest.raises(GenerationLimitError, match="second budget"):
        safety.assert_spec_safe(spec, budget=budget)
    assert calls == [0.0]
    assert budget._rule_evaluations == 0


def test_spec_safety_retains_decisions_and_sanitized_errors_with_time() -> None:
    canary = "fictional-marker@invalid.example"
    unsafe = _spec([{"name": "label", "data_type": "string", "distribution": {
        "kind": "categorical", "categories": [{"value": canary, "count": 1}],
    }}])
    budget = GenerationBudget(1, clock=lambda: 0.0)
    safe = _categorical_spec(1, 1)
    safety.assert_spec_safe(safe, budget=budget)
    assert validate_privacy(safe, budget=budget) == []
    assert validate_privacy(unsafe, budget=budget) == validate_privacy(unsafe)
    with pytest.raises(safety.SpecSafetyError, match="contains raw-looking sensitive values") as exc:
        safety.assert_spec_safe(unsafe, budget=budget)
    assert canary not in str(exc.value)
    assert budget._rule_evaluations == 0


def test_mcp_scalable_admission_shares_the_original_invocation_deadline(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
) -> None:
    spec = _categorical_spec(1, 3, scalable=True)
    source = tmp_path / "spec.json"
    payload = spec.model_dump_json().encode()
    source.write_bytes(payload)
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(tmp_path))
    monkeypatch.setattr("test_data_agent.audit.audit_logger_from_env", lambda *a, **k: None)
    clock = [0.0]
    limits = replace(DEFAULT_QUERY_WORK_LIMITS, max_invocation_seconds=1)
    request_budget = QueryWorkBudget(limits, monotonic_clock=lambda: clock[0])
    real_detector = safety.infer_category_value_signal
    calls: list[float] = []

    def detector(value: Any) -> Any:
        calls.append(clock[0])
        outcome = real_detector(value)
        clock[0] = 2.0
        return outcome

    monkeypatch.setattr(safety, "infer_category_value_signal", detector)
    services = server.generator_mcp_services(work_limits=limits, budget_provider=lambda: request_budget)
    mcp = create_generator_mcp(services, strict_arguments=True)
    request = types.CallToolRequest(method="tools/call", params=types.CallToolRequestParams(
        name="generate_dataset", arguments={"spec_path": source.name, "output_folder": "generated"},
    ))
    result = anyio.run(call_tool_handler, mcp, request).root
    wire = result.model_dump_json()
    assert result.isError is True
    assert "invocation seconds" in wire
    assert "fictional_0" not in wire and str(tmp_path) not in wire
    assert sorted(p.name for p in tmp_path.iterdir()) == [source.name]
    assert source.read_bytes() == payload
    assert calls == [0.0]


def test_local_scalable_generation_shares_deadline_across_admission_scans(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    spec = _categorical_spec(1, 1, scalable=True)
    policy = spec.generation_settings.execution_policy
    assert policy is not None
    spec.generation_settings.execution_policy = policy.model_copy(update={"max_seconds": 1.0})
    clock = [0.0]
    real_detector = safety.infer_category_value_signal
    calls: list[float] = []

    def advance_clock(value: Any) -> Any:
        calls.append(clock[0])
        outcome = real_detector(value)
        clock[0] += 0.6
        return outcome

    def invocation_budget(*, max_seconds: float) -> GenerationBudget:
        return GenerationBudget(max_seconds=max_seconds, clock=lambda: clock[0])

    def fail_before_setup(_path: Path) -> None:
        pytest.fail("capacity setup reached after the original scalable deadline")

    monkeypatch.setattr(safety, "infer_category_value_signal", advance_clock)
    monkeypatch.setattr(workflows, "generation_budget_for_invocation", invocation_budget)
    monkeypatch.setattr(scalable_io, "generation_budget_for_invocation", invocation_budget)
    monkeypatch.setattr(scalable_io, "enforce_output_capacity", fail_before_setup)
    with pytest.raises(GenerationLimitError, match="dataset specification safety"):
        workflows.generate_dataset_bundle(spec, output_folder=tmp_path / "out")

    assert calls == [0.0, 0.6]
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(("route", "expire_on"), [("capacity", 2), ("approval", 1)])
def test_budgetless_scalable_prechecks_do_not_use_the_writer_deadline(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, route: str, expire_on: int,
) -> None:
    spec = _categorical_spec(1, 1, scalable=True)
    settings = spec.generation_settings
    policy = settings.execution_policy
    assert policy is not None
    settings.execution_policy = policy.model_copy(update={
        "engine": "scalable-relational-v1", "max_seconds": 1.0,
    })
    settings.seed = 42
    clock = [0.0]
    calls = []
    real_detector = safety.infer_category_value_signal

    def advance_clock(value: Any) -> Any:
        calls.append(clock[0])
        outcome = real_detector(value)
        if len(calls) == expire_on:
            clock[0] = 2.0
        return outcome

    monkeypatch.setattr(limits, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    monkeypatch.setattr(safety, "infer_category_value_signal", advance_clock)
    if route == "capacity":
        assert estimate_dataset_capacity(spec).budget_findings == []
    else:
        request = AgentRequest(
            source_type=AgentSourceType.PROFILE, source_path=tmp_path / "profile.json",
            workspace=tmp_path, seed=42, output_format=settings.output_format,
            execution_policy=settings.execution_policy,
        )
        validate_spec_for_approval(spec, request)

    assert len(calls) == expire_on and clock[0] == 2.0
    assert list(tmp_path.iterdir()) == []
