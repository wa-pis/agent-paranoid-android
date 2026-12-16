"""Finite fictional regressions for caller-bound value normalization."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any

import pytest

from test_data_agent import DatasetSpec
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.postgres_sql_export import render_postgres_sql
from test_data_agent.validation import reconciliation, values


class _Clock:
    now = 0.0

    def __call__(self) -> float:
        return self.now


def _spec(rows: int = 6, fields: int = 2, *, mode: str = "valid") -> DatasetSpec:
    return DatasetSpec.model_validate({
        "entities": [{"name": "widgets", "row_count": rows, "fields": [
            {"name": f"quantity_{index}", "data_type": "integer"} for index in range(fields)
        ]}],
        "generation_settings": {"seed": 7, "mode": mode},
        "validation_settings": {name: False for name in (
            "validate_schema", "validate_relationships", "validate_constraints", "validate_privacy")},
    })


def _rows(rows: int = 6, fields: int = 2) -> dict[str, list[dict[str, Any]]]:
    return {"widgets": [{f"quantity_{index}": "7" for index in range(fields)} for _ in range(rows)]}


@pytest.mark.parametrize("entry", ["report", "combined", "sql"])
@pytest.mark.parametrize("rows,fields", [(6, 2), (1, 12), (1, 1)])
@pytest.mark.parametrize("mode", ["valid", "mixed", "negative"])
def test_shared_consumers_stop_inside_normalization_before_return(
    monkeypatch: pytest.MonkeyPatch, entry: str, rows: int, fields: int, mode: str,
) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    budget.consume_rule_work(3)
    parser = values.parse_int
    normalize = reconciliation.normalize_dataset_values
    starts: list[float] = []
    returned: list[Any] = []
    budgets: list[GenerationBudget | None] = []
    data, spec = _rows(rows, fields), _spec(rows, fields, mode=mode)
    before, spec_before = deepcopy(data), spec.model_dump(mode="python")

    def expire(value: str) -> int | None:
        starts.append(clock.now)
        clock.now = 2.0
        return parser(value)

    def observe(*args: Any, **kwargs: Any) -> Any:
        budgets.append(kwargs.get("budget"))
        result = normalize(*args, **kwargs)
        returned.append(result)
        return result

    monkeypatch.setattr(values, "parse_int", expire)
    monkeypatch.setattr(reconciliation, "normalize_dataset_values", observe)
    with pytest.raises(GenerationLimitError):
        if entry == "report":
            reconciliation.validate_dataset(data, spec, budget=budget)
        elif entry == "combined":
            reconciliation._validate_generated_dataset(data, spec, budget=budget)
        else:
            render_postgres_sql(spec, data, budget=budget)
    assert returned == []  # An outer rejection cannot replace an inner checkpoint.
    assert starts == [0.0]
    assert budgets == [budget] and budgets[0] is budget
    assert budget._rule_evaluations == 3
    assert data == before and spec.model_dump(mode="python") == spec_before


def test_expired_explicit_budget_stops_before_default_or_input_traversal(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    clock.now = 2.0

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        pytest.fail("expired normalization performed work or replaced the caller budget")

    class Rows(dict[str, Any]):
        items = forbidden

    monkeypatch.setattr(values, "GenerationBudget", forbidden)
    with pytest.raises(GenerationLimitError):
        values.normalize_dataset_values(Rows(), _spec(), budget=budget)


def test_omitted_internal_budget_creates_one_bounded_default(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = _Clock()
    defaults: list[GenerationBudget] = []
    parser = values.parse_int

    def default_budget() -> GenerationBudget:
        budget = GenerationBudget(1, clock=clock)
        defaults.append(budget)
        return budget

    def expire(value: str) -> int | None:
        clock.now = 2.0
        return parser(value)

    monkeypatch.setattr(values, "GenerationBudget", default_budget)
    monkeypatch.setattr(values, "parse_int", expire)
    with pytest.raises(GenerationLimitError):
        values.normalize_dataset_values(_rows(), _spec())
    assert len(defaults) == 1


@pytest.mark.parametrize("boundary", ["entity", "field"])
def test_metadata_preparation_rejects_expiry_before_further_fields(boundary: str) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    spec = _spec(1, 12)
    visited: list[float] = []

    class ExpiringList(list[Any]):
        def __iter__(self):
            for item in super().__iter__():
                visited.append(clock.now)
                clock.now = 2.0
                yield item

    if boundary == "entity":
        object.__setattr__(spec, "entities", ExpiringList(spec.entities))
    else:
        object.__setattr__(spec.entities[0], "fields", ExpiringList(spec.entities[0].fields))
    with pytest.raises(GenerationLimitError):
        values.normalize_dataset_values({}, spec, budget=budget)
    assert visited == [0.0]


@pytest.mark.parametrize("boundary", ["entities", "rows", "cells"])
def test_empty_iterators_check_completion(boundary: str) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)

    class EmptyMap(dict[str, Any]):
        def items(self):
            clock.now = 2.0
            return iter(())

    class EmptyRows(list[dict[str, Any]]):
        def __iter__(self):
            clock.now = 2.0
            return iter(())

    data: dict[str, Any] = (
        EmptyMap() if boundary == "entities" else
        {"widgets": EmptyRows()} if boundary == "rows" else
        {"widgets": [EmptyMap()]}
    )
    with pytest.raises(GenerationLimitError):
        values.normalize_dataset_values(data, _spec(), budget=budget)


@pytest.mark.parametrize("boundary", ["malformed_entity", "malformed_row"])
def test_structural_error_continuations_keep_deadline(boundary: str) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    visited: list[float] = []

    class Rows(list[Any]):
        def __iter__(self):
            for _ in range(12):
                visited.append(clock.now)
                clock.now = 2.0
                yield None

    class Entities(dict[str, Any]):
        def items(self):
            for index in range(12):
                visited.append(clock.now)
                clock.now = 2.0
                yield f"fictional_{index}", None

    data = Entities() if boundary == "malformed_entity" else {"widgets": Rows()}
    with pytest.raises(GenerationLimitError):
        values.normalize_dataset_values(data, _spec(), budget=budget)
    assert visited == [0.0]


@pytest.mark.parametrize("case", [
    "null", "native_integer", "native_float", "native_boolean", "native_date",
    "native_datetime", "native_decimal", "text", "unknown_field", "decimal_text", "nonscalar",
])
@pytest.mark.parametrize("fields", [1, 12])
def test_cell_continuations_reject_before_further_classification_or_return(
    monkeypatch: pytest.MonkeyPatch, case: str, fields: int,
) -> None:
    from datetime import date, datetime
    from decimal import Decimal

    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    kind, value = {
        "null": ("integer", None),
        "native_integer": ("integer", 7),
        "native_float": ("float", 1.25),
        "native_boolean": ("boolean", True),
        "native_date": ("date", date(2026, 1, 1)),
        "native_datetime": ("datetime", datetime(2026, 1, 1)),
        "native_decimal": ("decimal", Decimal("1.25")),
        "text": ("string", "fictional"),
        "unknown_field": ("string", "fictional"),
        "decimal_text": ("decimal", "1.25"),
        "nonscalar": ("string", {"nested": "fictional"}),
    }[case]
    options = ({"distribution": {"kind": "decimal_range", "precision": 5,
        "scale": 2, "min": "1", "max": "2"}} if kind == "decimal" else {})
    spec = DatasetSpec.model_validate({"schema_version": "1.1", "entities": [{
        "name": "widgets", "row_count": 1, "fields": [
            {"name": f"quantity_{index}", "data_type": kind, **options} for index in range(fields)
        ]}]})
    starts: list[float] = []

    def classify(candidate: Any, classes: Any) -> bool:
        # Expire during the real per-cell type classification, after admission.
        # Native and no-parser paths must still reach a following checkpoint.
        if candidate is value and (classes is str if value is None else isinstance(classes, tuple)):
            starts.append(clock.now)
            clock.now = 2.0
        return isinstance(candidate, classes)

    names = [f"quantity_{index}" for index in range(fields)]
    if case == "unknown_field":
        names = [f"unlisted_{index}" for index in range(fields)]
    row = {name: value for name in names}
    before = deepcopy(row)
    monkeypatch.setattr(values, "isinstance", classify, raising=False)
    with pytest.raises(GenerationLimitError):
        values.normalize_dataset_values({"widgets": [row]}, spec, budget=budget)
    assert starts == [0.0]
    assert row == before


@pytest.mark.parametrize("parser_name,value", [
    ("parse_int", "7"), ("parse_float", "1.25"), ("parse_bool", "false"),
    ("parse_int", "fictional"), ("parse_float", "fictional"), ("parse_bool", "fictional"),
])
def test_parser_expiry_precedes_copy_even_for_failed_or_last_conversion(
    monkeypatch: pytest.MonkeyPatch, parser_name: str, value: str,
) -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    parser = getattr(values, parser_name)
    copied: list[float] = []
    kind = {"parse_int": "integer", "parse_float": "float", "parse_bool": "boolean"}[parser_name]
    spec = _spec(1, 1)
    spec.entities[0].fields[0].data_type = kind

    class Row(dict[str, Any]):
        def copy(self):
            copied.append(clock.now)
            return super().copy()

    def expire(text: str) -> Any:
        clock.now = 2.0
        return parser(text)

    monkeypatch.setattr(values, parser_name, expire)
    row = Row(quantity_0=value)
    with pytest.raises(GenerationLimitError) as caught:
        values.normalize_dataset_values({"widgets": [row]}, spec, budget=budget)
    assert copied == [] and row == {"quantity_0": value}
    assert "widgets" not in str(caught.value) and "quantity_0" not in str(caught.value)
    assert "fictional" not in str(caught.value)


def test_nullable_empty_conversion_checks_before_copy() -> None:
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    spec = _spec(1, 1)
    spec.entities[0].fields[0].nullable = True
    copied: list[float] = []

    class Empty(str):
        def __eq__(self, other: object) -> bool:
            clock.now = 2.0
            return super().__eq__(other)

    class Row(dict[str, Any]):
        def copy(self):
            copied.append(clock.now)
            return super().copy()

    row = Row(quantity_0=Empty(""))
    with pytest.raises(GenerationLimitError):
        values.normalize_dataset_values({"widgets": [row]}, spec, budget=budget)
    assert copied == []


def test_normalization_keeps_existing_rule_allowance_and_caller_identity(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_BUSINESS_RULE_EVALUATIONS", "3")
    budget = GenerationBudget(1, clock=lambda: 0.0)
    budget.consume_rule_work(3)

    def forbidden() -> Any:
        pytest.fail("normalization replaced explicit caller budget")

    monkeypatch.setattr(values, "GenerationBudget", forbidden)
    normalized, errors = values.normalize_dataset_values(_rows(), _spec(), budget=budget)
    assert normalized["widgets"][0] == {"quantity_0": 7, "quantity_1": 7} and not errors
    assert budget._rule_evaluations == 3
    with pytest.raises(GenerationLimitError, match="evaluations"):
        budget.consume_rule_work()


def test_ample_budget_preserves_copy_on_write_and_unparsed_values() -> None:
    from decimal import Decimal

    spec = DatasetSpec.model_validate({"schema_version": "1.1", "entities": [{
        "name": "widgets", "row_count": 3, "fields": [
            {"name": "quantity", "data_type": "integer"},
            {"name": "fraction", "data_type": "float"},
            {"name": "flag", "data_type": "boolean"},
            {"name": "optional", "data_type": "integer", "nullable": True},
            {"name": "label", "data_type": "string"},
            {"name": "amount", "data_type": "decimal", "distribution": {
                "kind": "decimal_range", "precision": 5, "scale": 2, "min": "1", "max": "2"}},
        ]}]})
    unchanged = {"quantity": 7, "label": "007", "amount": Decimal("1.20"), "optional": None}
    conversions = {"quantity": "7", "fraction": "1.25", "flag": "false", "optional": "",
                   "amount": "1.20", "label": "007", "extra": "007"}
    unparsed = {"quantity": "fictional", "flag": "fictional"}
    data = {"widgets": [unchanged, conversions, unparsed], "unlisted": [{"raw": "007"}]}
    before = deepcopy(data)
    normalized, errors = values.normalize_dataset_values(data, spec, budget=GenerationBudget(1, clock=lambda: 0.0))
    assert errors == [] and normalized is not data
    assert normalized["widgets"][0] is unchanged
    assert normalized["widgets"][1] is not conversions
    assert normalized["widgets"][1] == {
        "quantity": 7, "fraction": 1.25, "flag": False, "optional": None,
        "amount": "1.20", "label": "007", "extra": "007"}
    assert normalized["widgets"][2] is unparsed
    assert normalized["unlisted"][0] is data["unlisted"][0]
    assert data == before
    canonical = {"widgets": [unchanged]}
    assert values.normalize_dataset_values(canonical, spec)[0] is canonical


def test_structural_errors_retain_original_order_and_caller_inputs() -> None:
    data: dict[str, Any] = {
        "widgets": [{"quantity_0": [7], "quantity_1": {"nested": 7}}, None, {"quantity_0": "7"}],
        "unlisted": [{"raw": (7,)}],
        "broken": {"rows": 7},
    }
    before = deepcopy(data)
    normalized, errors = values.normalize_dataset_values(data, _spec(), budget=GenerationBudget(1, clock=lambda: 0.0))
    assert errors == [
        "widgets[0].quantity_0 must be a scalar",
        "widgets[0].quantity_1 must be a scalar",
        "widgets[1] row must be an object",
        "unlisted[0].raw must be a scalar",
        "broken rows must be a list",
    ]
    assert normalized["widgets"][1] == {"quantity_0": 7}
    assert "broken" not in normalized
    assert data == before


@pytest.mark.parametrize("storage", ["python", "csv", "json", "parquet"])
def test_artifact_values_share_normalization_and_caller_deadline(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, storage: str,
) -> None:
    import json

    from test_data_agent.io.readers import load_dataset_rows
    from test_data_agent.io.writers import rows_to_csv

    spec = _spec(2, 1)
    data = _rows(2, 1)
    if storage == "csv":
        (tmp_path / "widgets.csv").write_text(rows_to_csv(data["widgets"]))
    elif storage == "json":
        (tmp_path / "widgets.json").write_text(json.dumps(data["widgets"]))
    elif storage == "parquet":
        pa = pytest.importorskip("pyarrow")
        pq = pytest.importorskip("pyarrow.parquet")
        pq.write_table(pa.Table.from_pylist(data["widgets"]), tmp_path / "widgets.parquet")
    loaded = data if storage == "python" else load_dataset_rows(tmp_path)
    before = deepcopy(loaded)
    budget = GenerationBudget(1, clock=lambda: 0.0)
    seen: list[GenerationBudget | None] = []
    normalize = reconciliation.normalize_dataset_values

    def observe(*args: Any, **kwargs: Any) -> Any:
        seen.append(kwargs.get("budget"))
        return normalize(*args, **kwargs)

    monkeypatch.setattr(reconciliation, "normalize_dataset_values", observe)
    report = reconciliation.validate_dataset(loaded, spec, budget=budget)
    assert report.valid and seen == [budget] and seen[0] is budget
    assert loaded == before
    normalized, errors = values.normalize_dataset_values(loaded, spec, budget=budget)
    assert normalized == {"widgets": [{"quantity_0": 7}, {"quantity_0": 7}]} and not errors


def test_sql_writer_leaves_destination_unpublished_after_normalizer_expiry(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
) -> None:
    from test_data_agent.postgres_sql_export import write_postgres_sql

    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    parse = values.parse_int

    def expire(text: str) -> int | None:
        clock.now = 2.0
        return parse(text)

    monkeypatch.setattr(values, "parse_int", expire)
    with pytest.raises(GenerationLimitError):
        write_postgres_sql(_spec(), _rows(), tmp_path / "fictional.sql", budget=budget)
    assert list(tmp_path.iterdir()) == []


def test_streaming_writer_cleans_staged_file_after_normalizer_expiry(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
) -> None:
    from test_data_agent.adapters.parallel_generation import ParallelGenerationPolicy
    from test_data_agent.io import streaming_csv

    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    parse = values.parse_int
    normalize = reconciliation.normalize_dataset_values
    seen: list[GenerationBudget | None] = []

    def tiles(spec: Any, seed: int, *, policy: Any, budget: GenerationBudget, consume: Any) -> None:
        consume(0, 0, _rows(2, 1)["widgets"])

    def expire(text: str) -> int | None:
        clock.now = 2.0
        return parse(text)

    def observe(*args: Any, **kwargs: Any) -> Any:
        seen.append(kwargs.get("budget"))
        return normalize(*args, **kwargs)

    monkeypatch.setattr(streaming_csv, "_visit_generated_tiles", tiles)
    monkeypatch.setattr(values, "parse_int", expire)
    monkeypatch.setattr(reconciliation, "normalize_dataset_values", observe)
    with pytest.raises(GenerationLimitError):
        streaming_csv.write_streaming_csv(_spec(2, 1), output_folder=tmp_path, seed=7,
            policy=ParallelGenerationPolicy(workers=1), budget=budget)
    assert seen == [budget] and seen[0] is budget
    assert list(tmp_path.iterdir()) == []
