"""Cardinality reconciliation retains null policy, diagnostics and work charges."""

from copy import deepcopy

import pytest

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.validation.relationship_validator import validate_relationships


def relationship_spec(count: int, *, nullable: bool = True) -> DatasetSpec:
    return DatasetSpec.model_validate({"entities": [
        {"name": "parents", "row_count": 2, "fields": [{"name": "id", "data_type": "string"}]},
        {"name": "children", "row_count": count,
         "fields": [{"name": "parent_id", "data_type": "string", "nullable": nullable}]},
    ], "relationships": [{"parent_entity": "parents", "parent_field": "id",
        "child_entity": "children", "child_field": "parent_id", "confidence": 1,
        "relationship_type": "one_to_one"}]})


@pytest.mark.parametrize("values", [
    [None, None, ""], ["", "", "a"], ["a", "b", "a"],
    ["missing", "a", "missing"], ["a", "b", ""],
])
@pytest.mark.parametrize("empty_string_is_null", [False, True])
@pytest.mark.parametrize("nullable", [False, True])
def test_cardinality_errors_metrics_and_null_policy(values, empty_string_is_null, nullable):
    rows = {"parents": [{"id": "a"}, {"id": ""}],
            "children": [{"parent_id": value} for value in values]}
    before = deepcopy(rows)
    spec = relationship_spec(len(values), nullable=nullable)
    nulls = (None, "") if empty_string_is_null else (None,)
    checked = [(index, value) for index, value in enumerate(values) if not (nullable and value in nulls)]
    expected = [f"children[{index}].parent_id has no parent"
                for index, value in checked if value not in {"a", ""}]
    present = [value for value in values if value not in nulls]
    expected.extend(["children.parent_id violates one_to_one cardinality"] * (len(present) - len(set(present))))
    metrics = []
    assert validate_relationships(rows, spec, empty_string_is_null=empty_string_is_null, metrics=metrics) == expected
    assert metrics[0].checked_references == len(checked)
    assert metrics[0].resolved_references == sum(value in {"a", ""} for _, value in checked)
    assert metrics[0].null_references == len(values) - len(checked)
    assert metrics[0].valid == (not expected)
    assert rows == before


def test_one_to_one_keeps_original_cumulative_work_allowance(monkeypatch):
    rows = {"parents": [{"id": "a"}, {"id": "b"}],
            "children": [{"parent_id": "a"}, {"parent_id": "a"}, {"parent_id": None}]}
    spec = relationship_spec(3)
    # One relationship, two parents, two scans of three children, one duplicate.
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_BUSINESS_RULE_EVALUATIONS", "9")
    with pytest.raises(GenerationLimitError, match="evaluations"):
        validate_relationships(rows, spec, budget=GenerationBudget())
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_BUSINESS_RULE_EVALUATIONS", "10")
    assert validate_relationships(rows, spec, budget=GenerationBudget()) == [
        "children.parent_id violates one_to_one cardinality"]
