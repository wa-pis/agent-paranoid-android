"""Finite fictional regressions for shared schema-validation deadlines."""

from __future__ import annotations

from copy import deepcopy
from typing import Any

import pytest

from test_data_agent import DatasetSpec, generate_dataset, validate_dataset
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.validation import schema_validator


class _Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def _spec(rows: int = 6, fields: int = 2, *, optional_reports: bool = True) -> DatasetSpec:
    return DatasetSpec.model_validate({
        "entities": [{"name": "widgets", "row_count": rows, "fields": [
            {"name": f"label_{index}", "data_type": "string"} for index in range(fields)
        ]}],
        "generation_settings": {"seed": 7},
        "validation_settings": {name: optional_reports for name in (
            "validate_schema", "validate_relationships", "validate_constraints", "validate_privacy")},
    })


def _rows(rows: int = 6, fields: int = 2) -> dict[str, list[dict[str, Any]]]:
    return {"widgets": [{f"label_{index}": "fictional" for index in range(fields)} for _ in range(rows)]}


@pytest.mark.parametrize("entry", ["validate_dataset", "generate_dataset"])
@pytest.mark.parametrize("rows,fields", [(6, 2), (1, 12)])
def test_public_schema_traversal_stops_before_checks_after_expiry(
    monkeypatch: pytest.MonkeyPatch, entry: str, rows: int, fields: int,
) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    original = schema_validator._matches_string
    calls: list[float] = []
    spec = _spec(rows, fields)
    data = _rows(rows, fields)
    before = deepcopy(data)
    before_spec = spec.model_dump(mode="python")

    def expire(value: Any) -> bool:
        calls.append(clock.now)
        clock.now = 2.0
        return original(value)

    monkeypatch.setattr(schema_validator, "_matches_string", expire)
    with pytest.raises(GenerationLimitError):
        if entry == "validate_dataset":
            validate_dataset(data, spec, budget=budget)
        else:
            generate_dataset(spec, seed=7, budget=budget)
    assert calls and all(started <= 1 for started in calls)
    assert data == before
    assert spec.model_dump(mode="python") == before_spec


@pytest.mark.parametrize("rows,fields", [(6, 2), (1, 12)])
def test_mandatory_schema_deadline_remains_when_optional_reports_are_disabled(
    monkeypatch: pytest.MonkeyPatch, rows: int, fields: int,
) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    original = schema_validator._matches_string
    calls: list[float] = []

    def expire(value: Any) -> bool:
        calls.append(clock.now)
        clock.now = 2.0
        return original(value)

    monkeypatch.setattr(schema_validator, "_matches_string", expire)
    with pytest.raises(GenerationLimitError):
        generate_dataset(_spec(rows, fields, optional_reports=False), seed=7, budget=budget)
    assert calls and all(started <= 1 for started in calls)


def test_expired_internal_budget_rejects_before_field_policy_or_replacement_budget(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    spec = _spec()
    clock.now = 2.0

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        pytest.fail("expired schema admission performed work or replaced its budget")

    monkeypatch.setattr(schema_validator, "_type_checker", forbidden)
    monkeypatch.setattr(schema_validator, "GenerationBudget", forbidden)
    with pytest.raises(GenerationLimitError):
        schema_validator.validate_schema(_rows(), spec, budget=budget)


def test_field_policy_preparation_stops_after_controlled_expiry(monkeypatch: pytest.MonkeyPatch) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    original = schema_validator._type_checker
    started: list[float] = []

    def expire(kind: Any) -> Any:
        started.append(clock.now)
        clock.now = 2.0
        return original(kind)

    monkeypatch.setattr(schema_validator, "_type_checker", expire)
    with pytest.raises(GenerationLimitError):
        schema_validator.validate_schema(_rows(1, 12), _spec(1, 12), budget=budget)
    assert started and all(value <= 1 for value in started)


def test_completion_checks_expiry_when_empty_row_iteration_has_no_body() -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)

    class EmptyRows(list[dict[str, Any]]):
        def __iter__(self):
            clock.now = 2.0
            return iter(())

    with pytest.raises(GenerationLimitError):
        schema_validator.validate_schema({"widgets": EmptyRows()}, _spec(1), budget=budget)


@pytest.mark.parametrize("entities", [1, 3])
def test_absent_entities_do_not_skip_the_next_deadline_checkpoint(entities: int) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    spec = _spec()
    spec.entities = [spec.entities[0].model_copy(update={"name": f"widgets_{index}"})
                     for index in range(entities)]
    started: list[float] = []

    class MissingRows(dict[str, list[dict[str, Any]]]):
        def get(self, name: str, default: Any = None) -> Any:
            started.append(clock.now)
            clock.now = 2.0
            return default

    with pytest.raises(GenerationLimitError):
        schema_validator.validate_schema(MissingRows(), spec, budget=budget)
    assert started and all(value <= 1 for value in started)


@pytest.mark.parametrize("row", [None, {"unexpected": "fictional"}])
def test_malformed_row_continuations_remain_interruptible(row: Any) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    yielded_at: list[float] = []

    class Rows(list[Any]):
        def __iter__(self):
            for index in range(6):
                if index:
                    clock.now = 2.0
                yielded_at.append(clock.now)
                yield row

    with pytest.raises(GenerationLimitError):
        schema_validator.validate_schema({"widgets": Rows([row] * 6)}, _spec(), budget=budget)
    # The next iterator item is admitted before its body checkpoint can run.
    # None of the four following malformed/mismatch rows may be traversed.
    assert yielded_at and sum(value > 1 for value in yielded_at) <= 1


@pytest.mark.parametrize("nullable,value", [(False, None), (True, None), (False, ""), (True, "")])
def test_null_cell_continuations_keep_wide_rows_interruptible(nullable: bool, value: Any) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    started: list[float] = []
    spec = _spec(1, 12)
    for field in spec.entities[0].fields:
        field.nullable = nullable

    class Row(dict[str, Any]):
        def get(self, name: str, default: Any = None) -> Any:
            started.append(clock.now)
            clock.now = 2.0
            return super().get(name, default)

    row = Row({f"label_{index}": value for index in range(12)})
    before = dict(row)
    with pytest.raises(GenerationLimitError):
        schema_validator.validate_schema({"widgets": [row]}, spec, budget=budget)
    assert started and all(value <= 1 for value in started)
    assert dict(row) == before


def test_primary_key_type_check_cannot_be_followed_by_expired_cell_work(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    spec = DatasetSpec.model_validate({"entities": [{"name": "widgets", "row_count": 1,
        "primary_key": "widget_id", "fields": [{"name": "widget_id", "data_type": "integer", "is_identifier": True},
            {"name": "label", "data_type": "string"}]}]})
    original = schema_validator._matches_integer
    started: list[float] = []

    def expire(value: Any) -> bool:
        started.append(clock.now)
        clock.now = 2.0
        return original(value)

    monkeypatch.setattr(schema_validator, "_matches_integer", expire)
    with pytest.raises(GenerationLimitError):
        schema_validator.validate_schema({"widgets": [{"widget_id": 1, "label": "fictional"}]},
                                         spec, budget=budget)
    assert started and all(value <= 1 for value in started)


def test_last_cell_expiry_is_checked_before_success(monkeypatch: pytest.MonkeyPatch) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    original = schema_validator._matches_string

    def expire(value: Any) -> bool:
        clock.now = 2.0
        return original(value)

    monkeypatch.setattr(schema_validator, "_matches_string", expire)
    with pytest.raises(GenerationLimitError):
        schema_validator.validate_schema(_rows(1, 1), _spec(1, 1), budget=budget)


def test_two_argument_helper_uses_one_bounded_default_budget(monkeypatch: pytest.MonkeyPatch) -> None:
    clock = _Clock()
    defaults: list[GenerationBudget] = []
    original = schema_validator._matches_string
    started: list[float] = []

    def default_budget() -> GenerationBudget:
        budget = GenerationBudget(1, clock=clock)
        defaults.append(budget)
        return budget

    def expire(value: Any) -> bool:
        started.append(clock.now)
        clock.now = 2.0
        return original(value)

    monkeypatch.setattr(schema_validator, "GenerationBudget", default_budget)
    monkeypatch.setattr(schema_validator, "_matches_string", expire)
    with pytest.raises(GenerationLimitError):
        schema_validator.validate_schema(_rows(), _spec())
    assert len(defaults) == 1
    assert started and all(value <= 1 for value in started)


def test_schema_does_not_consume_or_reset_existing_rule_work(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_BUSINESS_RULE_EVALUATIONS", "3")
    budget = GenerationBudget(1, clock=lambda: 0.0)
    budget.consume_rule_work(3)

    def forbidden() -> Any:
        pytest.fail("explicit schema budget was replaced")

    monkeypatch.setattr(schema_validator, "GenerationBudget", forbidden)
    assert schema_validator.validate_schema(_rows(), _spec(), budget=budget) == []
    with pytest.raises(GenerationLimitError, match="evaluations"):
        budget.consume_rule_work()


@pytest.mark.parametrize("entry", ["validate_dataset", "generate_dataset"])
def test_public_consumers_forward_the_exact_schema_budget_without_rule_charging(
    monkeypatch: pytest.MonkeyPatch, entry: str,
) -> None:
    from test_data_agent.validation import reconciliation

    class WorkBudget(GenerationBudget):
        def __init__(self) -> None:
            super().__init__(1, clock=lambda: 0.0)
            self.work = 0

        def consume_rule_work(self, count: int = 1) -> None:
            super().consume_rule_work(count)
            self.work += count

    budget = WorkBudget()
    budget.consume_rule_work(3)
    original = reconciliation.validate_schema
    observed: list[GenerationBudget] = []

    def observe(*args: Any, **kwargs: Any) -> list[str]:
        observed.append(kwargs["budget"])
        before = budget.work
        result = original(*args, **kwargs)
        assert budget.work == before
        return result

    spec = _spec()
    generated = generate_dataset(spec, seed=7)
    monkeypatch.setattr(reconciliation, "validate_schema", observe)
    data = _rows()
    before = deepcopy(data)
    if entry == "validate_dataset":
        assert validate_dataset(data, spec, budget=budget).valid
    else:
        assert generate_dataset(spec, seed=7, budget=budget) == generated
    assert observed and all(item is budget for item in observed)
    assert data == before


def test_ample_budget_preserves_schema_error_order_and_input_objects() -> None:
    spec = DatasetSpec.model_validate({"entities": [
        {"name": "widgets", "row_count": 3, "primary_key": "widget_id", "fields": [
            {"name": "widget_id", "data_type": "integer", "is_identifier": True}, {"name": "label", "data_type": "string"}]},
        {"name": "missing", "row_count": 1, "fields": [{"name": "flag", "data_type": "boolean"}]},
    ]})
    data = {"stray": [], "widgets": [
        {"widget_id": 1, "label": "fictional"},
        {"widget_id": 1, "label": None},
        {"widget_id": "invalid", "label": 7},
    ]}
    before, before_spec = deepcopy(data), spec.model_dump(mode="python")
    expected = [
        "unexpected entity: stray",
        "widgets[1].widget_id is not unique",
        "widgets[1].label is required",
        "widgets[2].widget_id has wrong type",
        "widgets[2].widget_id has wrong type",
        "widgets[2].label has wrong type",
        "missing entity: missing",
    ]
    assert schema_validator.validate_schema(data, spec, budget=GenerationBudget(1, clock=lambda: 0.0)) == expected
    assert schema_validator.validate_schema(data, spec) == expected
    assert data == before
    assert spec.model_dump(mode="python") == before_spec
