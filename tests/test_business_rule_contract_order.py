"""Ordered, value-free contract refusals on fictional rule definitions."""

from copy import deepcopy

import pytest

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.limits import InputLimitError
from test_data_agent.rules.contract import (
    BusinessRuleContractError, validate_business_rules_for_spec,
)
from test_data_agent.rules.models import BusinessRules


def _spec() -> DatasetSpec:
    return DatasetSpec.model_validate({
        "entities": [{"name": "records", "row_count": 2, "fields": [
            {"name": "quantity", "data_type": "integer"},
            {"name": "status", "data_type": "string"},
            {"name": "opened", "data_type": "date"},
        ]}],
    })


@pytest.mark.parametrize(("first_family", "unknown_field"), [
    (0, "missing_field"), (1, "missing_start"),
    (2, "missing_child"), (3, "missing_scenario"),
])
def test_binding_rejects_first_invalid_family_without_mutation(
    first_family: int, unknown_field: str,
) -> None:
    families = {
        "field_rules": [{"table": "records", "field": "missing_field", "required": True}],
        "row_rules": [{"type": "temporal_ordering", "table": "records",
                       "start_field": "missing_start", "end_field": "opened"}],
        "cross_table_rules": [{"type": "foreign_key", "child_table": "records",
                               "child_field": "missing_child", "parent_table": "records",
                               "parent_field": "quantity"}],
        "scenarios": [{"name": "fictional", "weight": 1,
                       "field_values": {"records": {"missing_scenario": "synthetic_x"}}}],
    }
    rules = BusinessRules.model_validate(dict(list(families.items())[first_family:]))
    spec = _spec()
    before_rules, before_spec = deepcopy(rules), deepcopy(spec)

    with pytest.raises(BusinessRuleContractError) as error:
        validate_business_rules_for_spec(rules, spec)

    assert str(error.value) == f"business rule references unknown field: records.{unknown_field}"
    assert rules == before_rules
    assert spec == before_spec


def test_work_preflight_precedes_invalid_field_binding(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_BUSINESS_RULE_EVALUATIONS", "1")
    rules = BusinessRules.model_validate({"field_rules": [
        {"table": "records", "field": "missing", "required": True},
    ]})
    with pytest.raises(InputLimitError, match="estimated evaluations"):
        validate_business_rules_for_spec(rules, _spec())


def test_sensitive_field_veto_precedes_later_row_error() -> None:
    spec = _spec()
    spec.entity("records").field("quantity").sensitive = True
    rules = BusinessRules.model_validate({
        "field_rules": [{"table": "records", "field": "quantity", "allowed_values": [7]}],
        "row_rules": [{"type": "temporal_ordering", "table": "records",
                       "start_field": "missing", "end_field": "opened"}],
    })
    with pytest.raises(BusinessRuleContractError) as error:
        validate_business_rules_for_spec(rules, spec)
    assert str(error.value) == (
        "business rules cannot assign or compare sensitive field values: "
        "records.quantity allowed_values"
    )
