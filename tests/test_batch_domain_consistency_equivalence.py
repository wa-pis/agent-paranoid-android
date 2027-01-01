"""Fictional contracts for the three canonical batch consistency bindings."""

from copy import deepcopy

import pytest
import yaml

from tests.test_transformation_batch import fixture_batch
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.core.transformation_policy import (
    BehaviorPolicy,
    transformation_schema_fingerprint,
)
from test_data_agent.core.transformation_snapshot import SnapshotPart
from test_data_agent.io.transformation_batch import (
    TransformationBatchError,
    execute_batch,
    prepare_batch,
)
from test_data_agent.io.transformation_source import (
    _profile_transformation_source,
    prepare_csv_review_request,
)


class TraceBudget(GenerationBudget):
    def __init__(self, stop=None):
        super().__init__(5)
        self.events = []
        self.stop = stop
        self.failure = GenerationLimitError("fictional contract stop")

    def check(self, stage="generation"):
        super().check(stage)
        self.events.append(stage)
        if self.stop == (stage, self.events.count(stage)):
            raise self.failure


def _batch_events(budget):
    return [event for event in budget.events if event.startswith("transformation batch ")]


def _execute(batch, budget):
    before = deepcopy(batch)
    try:
        return execute_batch(batch, expected_snapshot_sha256=batch.snapshot_sha256,
            max_total_bytes=65536, max_review_bytes=8192, max_output_bytes=8192,
            budget=budget)
    finally:
        assert batch == before


def _prepare_request(raw, source, mappings=()):
    policy = BehaviorPolicy.model_validate(raw)
    profile = _profile_transformation_source(source, policy,
        max_bytes=32768, budget=GenerationBudget(5))
    policy = policy.model_copy(update={
        "schema_fingerprint": transformation_schema_fingerprint(profile)})
    return prepare_csv_review_request(yaml.safe_dump(policy.model_dump(mode="json")).encode(),
        source, mappings, max_total_bytes=32768, max_review_bytes=8192,
        budget=GenerationBudget(5))


def _scalar_batch(kind, conflict):
    base = fixture_batch("decimal_mismatch" if kind == "decimal" else
        "conflict" if conflict and kind == "inline" else "valid")
    requests = []
    for index, request in enumerate(base.requests):
        raw = yaml.safe_load(next(part.payload for part in request.parts if part.kind == "policy"))
        source = next(part for part in request.parts if part.kind == "source")
        mappings = ()
        if kind == "csv":
            raw["domains"][0]["mapping"] = {"kind": "csv", "path": "shared.csv",
                "source_columns": ["old"], "replacement_columns": ["new"]}
            mappings = (SnapshotPart("mapping", "shared.csv",
                b"old,new\n1,11\n2,13\n3,14\n" if conflict and index else
                b"old,new\n1,11\n2,12\n3,14\n"),)
        elif kind == "decimal" and not conflict:
            raw["fields"][0]["decimal_type"]["precision"] = 8
        elif kind == "temporal":
            # Declared settings participate in binding even when substitution
            # does not request temporal formatting of the integer source.
            raw["fields"][0]["temporal_type"] = {"type": "date", "format": "%Y-%m-%d",
                "output_format": "%d/%m/%Y" if conflict and index else "%Y-%m-%d"}
        requests.append(_prepare_request(raw, source, mappings))
    spec = yaml.safe_load(base.validation_yaml)
    if kind == "decimal":
        for entity in spec["entities"]:
            entity["fields"][0]["data_type"] = "float"
    return prepare_batch(tuple(requests), yaml.safe_dump(spec).encode(),
        max_total_bytes=65536, max_review_bytes=8192, budget=GenerationBudget(5))


def _composite_batch(relationship_types):
    requests = []
    for entity in ("parents", "children"):
        source = SnapshotPart("source", entity, b"key_a,key_b\n1,2\n2,1\n")
        raw = {"schema_version": "0.1", "seed": 7, "schema_fingerprint": "0" * 64,
            "domains": [{"name": "shared", "mapping": {"kind": "inline", "entries": [
                {"original": [1, 2], "replacement": [11, 12]},
                {"original": [2, 1], "replacement": [12, 11]}]}}],
            "fields": [{"entity": entity, "field": name, "sensitivity": "non_sensitive",
                "behavior": {"action": "substitute", "mapping": {"kind": "domain",
                    "name": "shared", "component": component}}}
                for component, name in enumerate(("key_a", "key_b"))]}
        requests.append(_prepare_request(raw, source))
    spec = {"schema_version": "1.1", "entities": [
        {"name": entity, "row_count": 2, "fields": [
            {"name": name, "data_type": "integer", "is_identifier": True}
            for name in ("key_a", "key_b")]} for entity in ("parents", "children")],
        "relationships": [{"parent_entity": "parents", "parent_field": name,
            "child_entity": "children", "child_field": name, "confidence": 1,
            "relationship_type": relationship_type}
            for name, relationship_type in zip(("key_a", "key_b"), relationship_types, strict=True)],
        "validation_settings": {"validate_schema": False, "validate_relationships": False,
            "validate_constraints": False, "validate_privacy": False}}
    return prepare_batch(tuple(requests), yaml.safe_dump(spec).encode(),
        max_total_bytes=65536, max_review_bytes=8192, budget=GenerationBudget(5))


_PREFLIGHT = ["transformation batch preparation"] + ["transformation batch preflight"] * 2


def _assert_preflight_rejection(batch):
    # An execution-stage failure must lose to each earlier consistency guard.
    budget = TraceBudget(("transformation batch execution", 1))
    with pytest.raises(TransformationBatchError) as caught:
        _execute(batch, budget)
    assert caught.value.args == ("invalid transformation batch",)
    assert caught.value.__cause__ is None
    assert caught.value.__context__ is None
    assert caught.value.__suppress_context__ is True
    assert _batch_events(budget) == _PREFLIGHT


@pytest.mark.parametrize("kind", ["inline", "csv", "decimal", "temporal"])
@pytest.mark.parametrize("conflict", [False, True])
def test_scalar_domain_binding_contract(kind, conflict):
    batch = _scalar_batch(kind, conflict)
    if conflict:
        _assert_preflight_rejection(batch)
        return
    budget = TraceBudget()
    results = _execute(batch, budget)
    expected = ([b"key\n11.25\n12.25\n", b"key\n11.25\n12.25\n11.25\n"]
        if kind == "decimal" else [b"key\n11\n12\n", b"key\n11\n12\n11\n"])
    assert [result.csv_bytes for result in results] == expected
    assert [result.columns for result in results] == [("key",), ("key",)]
    values = ("11.25", "12.25") if kind == "decimal" else ("11", "12")
    assert [result.rows for result in results] == [
        tuple((value,) for value in values),
        tuple((value,) for value in (*values, values[0]))]
    assert _batch_events(budget) == _PREFLIGHT + [
        "transformation batch execution", *["transformation batch final row"] * 2,
        "transformation batch execution", *["transformation batch final row"] * 3,
        "transformation batch validation", "transformation batch complete"]


@pytest.mark.parametrize("relationship_types", [
    ("many_to_one", "many_to_one"), ("one_to_one", "one_to_one"),
    ("many_to_one", "one_to_one"), ("one_to_one", "many_to_one")])
def test_composite_relationship_binding_contract(relationship_types):
    batch = _composite_batch(relationship_types)
    if relationship_types[0] != relationship_types[1]:
        _assert_preflight_rejection(batch)
        return
    budget = TraceBudget()
    results = _execute(batch, budget)
    assert [result.csv_bytes for result in results] == [b"key_a,key_b\n11,12\n12,11\n"] * 2
    assert [result.rows for result in results] == [(("11", "12"), ("12", "11"))] * 2
    assert _batch_events(budget) == _PREFLIGHT + [
        "transformation batch execution", *["transformation batch final row"] * 2,
        "transformation batch execution", *["transformation batch final row"] * 2,
        "transformation batch validation", "transformation batch complete"]
    assert [event for event in budget.events if event.startswith("transformation composite ")] == [
        "transformation composite parent", "transformation composite parent",
        "transformation composite child", "transformation composite child"]


@pytest.mark.parametrize("stop", [
    ("transformation batch preflight", 2),
    ("transformation batch execution", 2),
    ("transformation batch validation", 1)])
def test_delegated_budget_failure_is_not_detached(stop):
    # The second preflight budget check precedes a competing domain conflict.
    batch = _scalar_batch("inline", stop == ("transformation batch preflight", 2))
    budget = TraceBudget(stop)
    with pytest.raises(GenerationLimitError) as caught:
        _execute(batch, budget)
    assert caught.value is budget.failure
    assert caught.value.args == ("fictional contract stop",)
    assert caught.value.__cause__ is None
    assert budget.events[-1] == stop[0]
    assert budget.events.count(stop[0]) == stop[1]
    assert "transformation batch complete" not in budget.events
