"""Finite fictional regressions for caller-bound generated-row privacy checks."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

import pytest

from test_data_agent import DatasetSpec, generate_dataset, validate_dataset
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
import test_data_agent.safety as safety
from test_data_agent.validation import reconciliation


class _Clock:
    now = 0.0

    def __call__(self) -> float:
        return self.now


def _spec(rows: int = 6, fields: int = 2, *, mode: str = "valid") -> DatasetSpec:
    return DatasetSpec.model_validate({
        "entities": [{"name": "widgets", "row_count": rows, "fields": [
            {"name": f"label_{index}", "data_type": "string"} for index in range(fields)
        ]}],
        "generation_settings": {"seed": 7, "mode": mode},
        "validation_settings": {name: False for name in (
            "validate_schema", "validate_relationships", "validate_constraints", "validate_privacy")},
    })


def _rows(rows: int = 6, fields: int = 2) -> dict[str, list[dict[str, Any]]]:
    return {"widgets": [{f"label_{index}": "fictional" for index in range(fields)} for _ in range(rows)]}


@pytest.mark.parametrize("mode", ["valid", "mixed", "negative"])
@pytest.mark.parametrize("rows,fields", [(6, 2), (1, 12)])
def test_public_generation_stops_privacy_policy_work_after_expiry(
    monkeypatch: pytest.MonkeyPatch, mode: str, rows: int, fields: int,
) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    privacy = reconciliation.validate_generated_row_privacy
    field_policy = safety.is_sensitive_field
    starts: list[float] = []
    spec = _spec(rows, fields, mode=mode)
    before = spec.model_dump(mode="python")

    def expire_policy(*args: Any, **kwargs: Any) -> bool:
        starts.append(clock.now)
        clock.now = 2.0
        return field_policy(*args, **kwargs)

    def observe_privacy(*args: Any, **kwargs: Any) -> list[str]:
        # Arm expiry only inside the actual row checker; generation/spec checks
        # before this mandatory boundary use their normal implementation.
        with monkeypatch.context() as scoped:
            scoped.setattr(safety, "is_sensitive_field", expire_policy)
            return privacy(*args, **kwargs)

    monkeypatch.setattr(reconciliation, "validate_generated_row_privacy", observe_privacy)
    with pytest.raises(GenerationLimitError):
        generate_dataset(spec, seed=7, budget=budget)
    assert starts and all(started <= 1 for started in starts)
    assert spec.model_dump(mode="python") == before


def test_expired_caller_budget_rejects_before_policy_or_default_allocation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    clock.now = 2.0

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        pytest.fail("expired privacy call performed work or replaced its budget")

    monkeypatch.setattr(safety, "is_sensitive_field", forbidden)
    monkeypatch.setattr(safety, "GenerationBudget", forbidden)
    with pytest.raises(GenerationLimitError):
        safety.validate_generated_row_privacy(_rows(), _spec(), budget=budget)


def test_two_argument_helper_creates_one_bounded_default(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = _Clock()
    defaults: list[GenerationBudget] = []
    detector = safety.infer_sensitive_value_type
    starts: list[float] = []

    def default_budget() -> GenerationBudget:
        budget = GenerationBudget(1, clock=clock)
        defaults.append(budget)
        return budget

    def expire(value: Any) -> str | None:
        starts.append(clock.now)
        clock.now = 2.0
        return detector(value)

    monkeypatch.setattr(safety, "GenerationBudget", default_budget)
    monkeypatch.setattr(safety, "infer_sensitive_value_type", expire)
    with pytest.raises(GenerationLimitError):
        safety.validate_generated_row_privacy(_rows(), _spec())
    assert len(defaults) == 1
    assert starts and all(started <= 1 for started in starts)


@pytest.mark.parametrize("rows,fields", [(6, 2), (1, 12), (1, 1)])
def test_detector_and_last_cell_expiry_are_checked_before_success(
    monkeypatch: pytest.MonkeyPatch, rows: int, fields: int,
) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    detector = safety.infer_sensitive_value_type
    starts: list[float] = []
    data = _rows(rows, fields)
    before = deepcopy(data)

    def expire(value: Any) -> str | None:
        starts.append(clock.now)
        clock.now = 2.0
        return detector(value)

    monkeypatch.setattr(safety, "infer_sensitive_value_type", expire)
    with pytest.raises(GenerationLimitError):
        safety.validate_generated_row_privacy(data, _spec(rows, fields), budget=budget)
    assert starts and all(started <= 1 for started in starts)
    assert data == before


def test_empty_iteration_checks_completion_before_success() -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)

    class EmptyRows(list[dict[str, Any]]):
        def __iter__(self):
            clock.now = 2.0
            return iter(())

    with pytest.raises(GenerationLimitError):
        safety.validate_generated_row_privacy({"widgets": EmptyRows()}, _spec(1), budget=budget)


def test_absent_entity_does_not_skip_completion_checkpoint() -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)

    class MissingRows(dict[str, list[dict[str, Any]]]):
        def get(self, name: str, default: Any = None) -> Any:
            clock.now = 2.0
            return default

    with pytest.raises(GenerationLimitError):
        safety.validate_generated_row_privacy(MissingRows(), _spec(1), budget=budget)


@pytest.mark.parametrize("row", [None, []])
def test_malformed_row_iteration_refuses_expiry_before_failure_return(row: Any) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    visited: list[float] = []

    class Rows(list[Any]):
        def __iter__(self):
            clock.now = 2.0
            for _ in range(6):
                visited.append(clock.now)
                yield row

    with pytest.raises(GenerationLimitError):
        safety.validate_generated_row_privacy({"widgets": Rows()}, _spec(), budget=budget)
    assert len(visited) <= 1


@pytest.mark.parametrize("case", [
    "null", "empty", "integer", "float", "boolean", "numeric_integer_text",
    "numeric_float_text", "identifier", "decimal_measure",
])
def test_cell_continuations_keep_wide_rows_interruptible(case: str) -> None:
    from decimal import Decimal

    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    kind, value, options, parse = {
        "null": ("string", None, {}, False),
        "empty": ("string", "", {}, False),
        "integer": ("integer", 7, {}, False),
        "float": ("float", 1.25, {}, False),
        "boolean": ("boolean", True, {}, False),
        "numeric_integer_text": ("integer", "7", {}, True),
        "numeric_float_text": ("float", "1.25", {}, True),
        "identifier": ("string", "synthetic_7", {"is_identifier": True}, False),
        "decimal_measure": ("decimal", Decimal("1.25"), {
            "semantic_type": "numeric_measure", "distribution": {
                "kind": "decimal_range", "precision": 5, "scale": 2, "min": "1", "max": "2"}}, False),
    }[case]
    spec = DatasetSpec.model_validate({"schema_version": "1.1", "entities": [
        {"name": "widgets", "row_count": 1, "fields": [
            {"name": f"quantity_{index}", "data_type": kind, **options} for index in range(12)]}]})
    starts: list[float] = []

    class Row(dict[str, Any]):
        def get(self, name: str, default: Any = None) -> Any:
            starts.append(clock.now)
            clock.now = 2.0
            return super().get(name, default)

    row = Row({f"quantity_{index}": value for index in range(12)})
    before = dict(row)
    with pytest.raises(GenerationLimitError):
        safety.validate_generated_row_privacy({"widgets": [row]}, spec,
                                             parse_numeric_strings=parse, budget=budget)
    assert starts and all(started <= 1 for started in starts)
    assert dict(row) == before


@pytest.mark.parametrize("value", [{"nested": "fictional"}, ["fictional"], ("fictional",)])
def test_non_scalar_failure_checks_expiry_before_return(value: Any) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)

    class Row(dict[str, Any]):
        def get(self, name: str, default: Any = None) -> Any:
            clock.now = 2.0
            return super().get(name, default)

    with pytest.raises(GenerationLimitError):
        safety.validate_generated_row_privacy({"widgets": [Row(label_0=value)]}, _spec(1, 1), budget=budget)


def test_detected_failure_checks_expiry_before_return(monkeypatch: pytest.MonkeyPatch) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    detector = safety.infer_sensitive_value_type

    def expire(value: Any) -> str | None:
        clock.now = 2.0
        return detector(value)

    monkeypatch.setattr(safety, "infer_sensitive_value_type", expire)
    with pytest.raises(GenerationLimitError) as caught:
        safety.validate_generated_row_privacy({"widgets": [{"label_0": "fictional@example.invalid"}]},
                                             _spec(1, 1), budget=budget)
    assert "fictional" not in str(caught.value)
    assert "label_0" not in str(caught.value)
    assert "widgets" not in str(caught.value)


def test_decimal_detected_failure_checks_expiry_before_return(monkeypatch: pytest.MonkeyPatch) -> None:
    from decimal import Decimal

    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    spec = DatasetSpec.model_validate({"schema_version": "1.1", "entities": [
        {"name": "widgets", "row_count": 1, "fields": [
            {"name": "quantity", "data_type": "decimal", "distribution": {
                "kind": "decimal_range", "precision": 16, "scale": 0,
                "min": "1", "max": "9999999999999999"}}]}]})

    def expire(value: Any) -> str:
        clock.now = 2.0
        return "phone"

    monkeypatch.setattr(safety, "_decimal_sensitive_value_type", expire)
    with pytest.raises(GenerationLimitError):
        safety.validate_generated_row_privacy({"widgets": [{"quantity": Decimal("123")}]}, spec, budget=budget)


@pytest.mark.parametrize("entry", ["mandatory", "report", "sql"])
def test_production_callers_reuse_exact_budget_without_rule_work(
    monkeypatch: pytest.MonkeyPatch, entry: str,
) -> None:
    from test_data_agent import postgres_sql_export

    class WorkBudget(GenerationBudget):
        def __init__(self) -> None:
            super().__init__(1, clock=lambda: 0.0)
            self.work = 0

        def consume_rule_work(self, count: int = 1) -> None:
            super().consume_rule_work(count)
            self.work += count

    budget = WorkBudget()
    budget.consume_rule_work(3)
    spec = _spec()
    spec.validation_settings.validate_privacy = True
    data = _rows()
    before = deepcopy(data)
    privacy = safety.validate_generated_row_privacy
    observed: list[GenerationBudget | None] = []

    def observe(*args: Any, **kwargs: Any) -> list[str]:
        observed.append(kwargs.get("budget"))
        before_work = budget.work
        result = privacy(*args, **kwargs)
        assert budget.work == before_work
        return result

    monkeypatch.setattr(reconciliation, "validate_generated_row_privacy", observe)
    monkeypatch.setattr(postgres_sql_export, "validate_generated_row_privacy", observe)
    if entry == "mandatory":
        generate_dataset(spec, seed=7, budget=budget)
    elif entry == "report":
        assert validate_dataset(data, spec, budget=budget).valid
    else:
        assert postgres_sql_export.render_postgres_sql(spec, data, budget=budget).startswith("BEGIN;")
    assert observed and all(item is budget for item in observed)
    assert data == before


def test_privacy_does_not_reset_or_consume_existing_rule_allowance(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_BUSINESS_RULE_EVALUATIONS", "3")
    budget = GenerationBudget(1, clock=lambda: 0.0)
    budget.consume_rule_work(3)

    def forbidden() -> Any:
        pytest.fail("explicit privacy budget was replaced")

    monkeypatch.setattr(safety, "GenerationBudget", forbidden)
    assert safety.validate_generated_row_privacy(_rows(), _spec(), budget=budget) == []
    with pytest.raises(GenerationLimitError, match="evaluations"):
        budget.consume_rule_work()


@pytest.mark.parametrize("rows,fields", [(6, 2), (1, 12)])
def test_report_and_sql_refuse_detector_expiry_without_extra_cell_work(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, rows: int, fields: int,
) -> None:
    from test_data_agent import postgres_sql_export

    spec = _spec(rows, fields)
    spec.validation_settings.validate_privacy = True
    data = _rows(rows, fields)
    before = deepcopy(data)
    detector = safety.infer_sensitive_value_type
    for entry in ("report", "sql"):
        clock = _Clock()
        budget = GenerationBudget(1, clock=clock)
        starts: list[float] = []

        def expire(value: Any) -> str | None:
            starts.append(clock.now)
            clock.now = 2.0
            return detector(value)

        with monkeypatch.context() as scoped:
            scoped.setattr(safety, "infer_sensitive_value_type", expire)
            with pytest.raises(GenerationLimitError):
                if entry == "report":
                    validate_dataset(data, spec, budget=budget)
                else:
                    postgres_sql_export.write_postgres_sql(spec, data, tmp_path / "unpublished.sql", budget=budget)
        assert starts and all(started <= 1 for started in starts)
    assert data == before
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("mode", ["valid", "mixed", "negative"])
def test_ample_budget_keeps_seeded_results_and_disabled_report_semantics(mode: str) -> None:
    spec = _spec(mode=mode)
    before = spec.model_dump(mode="python")
    expected = generate_dataset(spec, seed=7)
    assert generate_dataset(spec, seed=7, budget=GenerationBudget(1, clock=lambda: 0.0)) == expected
    assert spec.model_dump(mode="python") == before


def test_ample_budget_keeps_error_order_early_refusal_and_input_identity() -> None:
    data: dict[str, Any] = {"widgets": [None, {"label_0": "fictional@example.invalid"}]}
    spec = _spec(2, 1)
    before = deepcopy(data)
    assert safety.validate_generated_row_privacy(data, spec) == ["row privacy validation requires object rows"]
    assert safety.validate_generated_row_privacy(data, spec,
        budget=GenerationBudget(1, clock=lambda: 0.0)) == ["row privacy validation requires object rows"]
    assert data == before
