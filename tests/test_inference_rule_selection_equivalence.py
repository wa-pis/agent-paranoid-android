"""Inference priority, first-winner evidence and admission remain source-neutral."""

from __future__ import annotations

import random
from typing import Any

import pytest

from test_data_agent.core.dataset import DatasetProfile
from test_data_agent.core.inference import InferenceOptions
from test_data_agent.core.limits import GenerationBudget
from test_data_agent.generation.planner import InferenceMetadataError, infer_dataset_spec


def _profile(source_type: str = "parquet", **field_changes: Any) -> DatasetProfile:
    return DatasetProfile.model_validate({
        "source_type": source_type,
        "entities": [{
            "name": "widgets", "row_count": 3,
            "fields": [{"name": "widget_tag", "data_type": "string", **field_changes}],
        }],
    })


def _rule(action: str, priority: int = 0, **selector: Any) -> dict[str, Any]:
    return {"field_suffix": "_tag", "action": action, "priority": priority, **selector}


@pytest.mark.parametrize("source_type", ["csv", "csv_folder", "parquet", "postgres", "trino"])
@pytest.mark.parametrize(("rules", "expected_index", "expected_action"), [
    ([], None, None),
    ([_rule("synthetic_identifier", entity="other")], None, None),
    ([_rule("synthetic_identifier", field_suffix="_other")], None, None),
    ([_rule("synthetic_identifier"), _rule("synthetic_identifier")], 0, "synthetic_identifier"),
    ([_rule("keep_builtin"), _rule("keep_builtin", entity="widgets")], 0, "keep_builtin"),
    ([_rule("keep_builtin", -100), _rule("synthetic_identifier", 100)], 1, "synthetic_identifier"),
    ([_rule("synthetic_identifier", 100), _rule("keep_builtin", -100)], 0, "synthetic_identifier"),
    ([_rule("keep_builtin"), _rule("synthetic_identifier"), _rule("keep_builtin", 1)], 2, "keep_builtin"),
    ([_rule("keep_builtin"), _rule("synthetic_identifier", 1), _rule("synthetic_identifier", 1)],
     1, "synthetic_identifier"),
    ([_rule("keep_builtin", field_suffix="tag"), _rule("keep_builtin", field_suffix="widget_tag")],
     0, "keep_builtin"),
])
def test_highest_priority_keeps_first_matching_rule_index(
    source_type: str, rules: list[dict[str, Any]], expected_index: int | None, expected_action: str | None,
) -> None:
    profile = _profile(source_type)
    options = InferenceOptions.model_validate({"version": "1", "field_rules": rules})
    before = profile.model_dump_json(), options.model_dump_json(), random.getstate()
    budget = GenerationBudget(1, clock=lambda: 0.0)
    budget.consume_rule_work(3)

    spec = infer_dataset_spec(profile, inference_options=options, budget=budget)

    assert spec.inference_evidence is not None
    assert spec.inference_evidence.options_sha256 == options.fingerprint()
    effects = [effect.model_dump() for effect in spec.inference_evidence.field_effects]
    assert effects == ([] if expected_index is None else [{
        "entity_index": 0, "field_index": 0, "rule_index": expected_index, "action": expected_action,
    }])
    assert spec.entities[0].fields[0].is_identifier == (expected_action == "synthetic_identifier")
    assert budget._rule_evaluations == 3
    assert (profile.model_dump_json(), options.model_dump_json(), random.getstate()) == before


@pytest.mark.parametrize("rules", [
    [_rule("keep_builtin"), _rule("synthetic_identifier")],
    [_rule("synthetic_identifier"), _rule("keep_builtin")],
    [_rule("keep_builtin", 1), _rule("synthetic_identifier", 1), _rule("keep_builtin", -1)],
    [_rule("keep_builtin"), _rule("synthetic_identifier"), _rule("keep_builtin", 100, entity="other")],
    [_rule("keep_builtin"), _rule("synthetic_identifier"), _rule("keep_builtin", 100, field_suffix="_other")],
])
def test_only_a_matching_higher_priority_can_clear_a_conflict(rules: list[dict[str, Any]]) -> None:
    options = InferenceOptions.model_validate({"version": "1", "field_rules": rules})
    with pytest.raises(ValueError) as caught:
        infer_dataset_spec(_profile(), inference_options=options)
    assert type(caught.value) is ValueError
    assert caught.value.args == ("conflicting inference rules; adjust the priority of matching rules",)
    assert caught.value.__cause__ is None
    assert caught.value.__context__ is None
    assert not caught.value.__suppress_context__


def test_identifier_alias_precedes_equivalent_field_rule() -> None:
    options = InferenceOptions.model_validate({
        "version": "1", "identifier_rules": [{"field_suffix": "_tag"}],
        "field_rules": [_rule("synthetic_identifier")],
    })
    spec = infer_dataset_spec(_profile(), inference_options=options)
    assert spec.inference_evidence is not None
    assert spec.inference_evidence.field_effects[0].rule_index == 0


@pytest.mark.parametrize("field_changes", [
    {"is_identifier": True}, {"sensitive": True}, {"semantic_type": "email"},
    {"name": "email"}, {"data_type": "integer"}, {"data_type": "boolean"},
])
def test_protected_or_nonstring_fields_do_not_evaluate_conflicts(field_changes: dict[str, Any]) -> None:
    profile = _profile(**field_changes)
    options = InferenceOptions.model_validate({"version": "1", "field_rules": [
        _rule("keep_builtin", field_suffix=profile.entities[0].fields[0].name),
        _rule("synthetic_identifier", field_suffix=profile.entities[0].fields[0].name),
    ]})
    spec = infer_dataset_spec(profile, inference_options=options)
    assert spec.inference_evidence is not None
    assert spec.inference_evidence.field_effects == []


def test_unknown_null_statistics_precede_field_rule_conflicts() -> None:
    profile = _profile()
    profile.entities[0].fields.append(profile.entities[0].fields[0].model_copy(update={
        "name": "unknown_tag", "null_ratio": None,
    }))
    options = InferenceOptions.model_validate({"version": "1", "field_rules": [
        _rule("keep_builtin"), _rule("synthetic_identifier"),
    ]})
    with pytest.raises(InferenceMetadataError) as caught:
        infer_dataset_spec(profile, inference_options=options)
    assert caught.value.args == ("unknown null statistics require an explicit reviewed generation spec",)


def test_category_preservation_skips_inference_rule_conflicts() -> None:
    profile = _profile(distribution={
        "kind": "categorical", "categories": [{"value": "fictional_group_a", "count": 3}],
    })
    profile = DatasetProfile.model_validate({
        **profile.model_dump(), "local_category_fields": [{"entity": "widgets", "field": "widget_tag"}],
    })
    options = InferenceOptions.model_validate({"version": "1", "field_rules": [
        _rule("keep_builtin"), _rule("synthetic_identifier"),
    ]})
    spec = infer_dataset_spec(profile, inference_options=options)
    assert spec.inference_evidence is not None
    assert spec.inference_evidence.field_effects == []
    assert spec.entities[0].fields[0].distribution == profile.entities[0].fields[0].distribution
