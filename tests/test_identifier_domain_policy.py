"""Keep synthetic identifier domains stable across the existing engines."""

from __future__ import annotations

from typing import Any

import pytest

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.entity import EntitySpec
from test_data_agent.core.execution_policy import GenerationExecutionPolicy
from test_data_agent.core.field import FieldSpec
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.core.relationship import Relationship
from test_data_agent.generation import entity_generator, relational, scalable, tiled_generator


ENGINES = ("ordinary", "tiled", "scalable", "relational")
DOMAIN_OWNERS = (entity_generator, tiled_generator, scalable, relational)


def _fictional_spec(*, linked: bool = False, mode: str = "valid") -> DatasetSpec:
    spec = DatasetSpec(entities=[
        EntitySpec(name=name, row_count=5, primary_key="a_id", fields=[
            FieldSpec(name="z_id", data_type="string", is_identifier=True,
                      distribution={"kind": "synthetic_identifier", "pool_size": 3}),
            FieldSpec(name="amount", data_type="float",
                      distribution={"kind": "numeric", "min_value": -2, "max_value": 7}),
            FieldSpec(name="a_id", data_type="integer", is_identifier=True),
            FieldSpec(name="optional_flag", data_type="boolean", nullable=True, null_ratio=0.4),
        ]) for name in ("zeta", "alpha")
    ])
    spec.generation_settings.mode = mode
    if linked:
        spec.entity("alpha").fields.append(FieldSpec(
            name="parent_id", data_type="integer", is_identifier=True,
            nullable=True, null_ratio=0.4,
        ))
        spec.relationships.append(Relationship(
            parent_entity="zeta", parent_field="a_id", child_entity="alpha",
            child_field="parent_id", confidence=1, status="confirmed",
        ))
    return spec


def _previous_domains(spec: DatasetSpec) -> dict[tuple[str, str], int]:
    """The duplicated pre-refactor expression, retained as a differential oracle."""
    return {key: index for index, key in enumerate(sorted(
        (entity.name, field.name)
        for entity in spec.entities for field in entity.fields if field.is_identifier
    ))}


class _RecordingBudget(GenerationBudget):
    def __init__(self) -> None:
        super().__init__(30, clock=lambda: 0.0)
        self.events: list[tuple[str, str | int]] = []

    def check(self, stage: str) -> None:
        self.events.append(("check", stage))
        super().check(stage)

    def consume_rule_work(self, count: int = 1) -> None:
        self.events.append(("work", count))
        super().consume_rule_work(count)


def _run_engine(
    engine: str, original: DatasetSpec, seed: int, budget: GenerationBudget,
) -> dict[str, list[dict[str, Any]]]:
    spec = original.model_copy(deep=True)
    if engine == "ordinary":
        return entity_generator.generate_dataset(spec, seed, budget=budget)
    if engine == "tiled":
        return {entity.name: tiled_generator.generate_tile(spec, index, 0, seed, budget=budget)
                for index, entity in enumerate(spec.entities)}
    spec.generation_settings.execution_policy = GenerationExecutionPolicy(
        engine="scalable-relational-v1" if engine == "relational" else "scalable-v1",
        max_rows=100, max_cells=1000, batch_size=5, max_seconds=30,
        max_memory_bytes=4*1024**3,
    )
    plan = relational.plan_relational_spec(spec, budget=budget) if engine == "relational" else None
    order = plan.entity_order if plan is not None else range(len(spec.entities))
    return {
        spec.entities[index].name: scalable.generate_task(scalable.RowTask(
            spec, index, 0, spec.entities[index].row_count, seed, plan,
        ), budget=budget).rows for index in order
    }


def test_lexical_domains_ignore_declaration_order_and_nonidentifiers() -> None:
    spec = DatasetSpec(entities=[
        EntitySpec(name="zeta", row_count=1, fields=[FieldSpec(name="id", data_type="integer", is_identifier=True)]),
        EntitySpec(name="alpha", row_count=1, fields=[
            FieldSpec(name="a2", data_type="integer", is_identifier=True),
            FieldSpec(name="ignored", data_type="integer"),
            FieldSpec(name="a10", data_type="integer", is_identifier=True),
        ]),
    ])
    expected = {("alpha", "a10"): 0, ("alpha", "a2"): 1, ("zeta", "id"): 2}
    assert list(entity_generator._identifier_domain_ordinals(spec).items()) == list(expected.items())
    spec.entities.reverse()
    for entity in spec.entities:
        entity.fields.reverse()
    assert list(entity_generator._identifier_domain_ordinals(spec).items()) == list(expected.items())


def test_empty_domains_are_fresh_and_duplicate_keys_keep_last_ordinal() -> None:
    spec = DatasetSpec(entities=[EntitySpec(name="alpha", row_count=1, fields=[
        FieldSpec(name="measure", data_type="integer"),
    ])])
    first = entity_generator._identifier_domain_ordinals(spec)
    first["fictional", "only_in_first_result"] = 1
    assert entity_generator._identifier_domain_ordinals(spec) == {}
    # Private callers historically enumerate before dict duplicate collapse.
    duplicate = FieldSpec(name="a", data_type="integer", is_identifier=True)
    duplicate_spec = spec.model_copy(update={"entities": [EntitySpec.model_construct(
        name="alpha", row_count=1, fields=[
            FieldSpec(name="z", data_type="integer", is_identifier=True), duplicate, duplicate,
        ],
    )]})
    assert entity_generator._identifier_domain_ordinals(duplicate_spec) == {("alpha", "a"): 1, ("alpha", "z"): 2}


@pytest.mark.parametrize("engine", ENGINES)
@pytest.mark.parametrize("seed", (-7, 0, 73))
@pytest.mark.parametrize("mode", ("valid", "edge"))
def test_each_engine_preserves_rows_rng_and_budget_trace(
    engine: str, seed: int, mode: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    spec = _fictional_spec(linked=engine == "relational", mode=mode)
    original = spec.model_dump(mode="json")
    row_owner = {"ordinary": entity_generator, "tiled": tiled_generator}.get(engine, scalable)
    generate_row = row_owner.generate_row
    states: list[tuple[Any, ...]] = []

    def record_row(*args: Any, **kwargs: Any) -> dict[str, Any]:
        result = generate_row(*args, **kwargs)
        states.append((args[0].name, args[1], args[2].getstate(), args[3].random.getstate()))
        return result

    monkeypatch.setattr(row_owner, "generate_row", record_row)

    def observe() -> tuple[Any, ...]:
        states.clear()
        budget = _RecordingBudget()
        rows = _run_engine(engine, spec, seed, budget)
        return rows, budget.events, list(states)

    with monkeypatch.context() as previous:
        for owner in DOMAIN_OWNERS:
            previous.setattr(owner, "_identifier_domain_ordinals", _previous_domains)
        expected = observe()
    actual = observe()
    assert actual == expected
    assert observe() == actual
    assert actual[1] and len(actual[2]) == 10
    assert spec.model_dump(mode="json") == original
    if engine == "relational":
        rows = actual[0]
        parents = {row["a_id"] for row in rows["zeta"]}
        assert {row["parent_id"] for row in rows["alpha"] if row["parent_id"] is not None} <= parents


def test_identifier_values_keep_domains_across_engines_and_declaration_order() -> None:
    spec = _fictional_spec()

    def identifier_projection(engine: str) -> dict[str, list[tuple[Any, ...]]]:
        rows = _run_engine(engine, spec, 73, _RecordingBudget())
        return {name: [(row["a_id"], row["z_id"]) for row in entity_rows]
                for name, entity_rows in rows.items()}

    expected = identifier_projection("ordinary")
    assert len({key for entity_rows in expected.values() for key, _ in entity_rows}) == 10
    assert len({key for entity_rows in expected.values() for _, key in entity_rows}) == 6
    for engine in ENGINES:
        assert identifier_projection(engine) == expected
    spec.entities.reverse()
    for entity in spec.entities:
        entity.fields.reverse()
    for engine in ENGINES:
        assert identifier_projection(engine) == expected


@pytest.mark.parametrize("engine", ENGINES)
def test_exhausted_budget_still_rejects_before_domain_preparation(
    engine: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    class ExhaustedBudget(GenerationBudget):
        def check(self, stage: str) -> None:
            raise GenerationLimitError("fictional exhausted budget")

    def unexpected_domains(spec: DatasetSpec) -> dict[tuple[str, str], int]:
        pytest.fail("identifier domains were prepared before budget admission")

    for owner in DOMAIN_OWNERS:
        monkeypatch.setattr(owner, "_identifier_domain_ordinals", unexpected_domains)
    with pytest.raises(GenerationLimitError, match="fictional exhausted budget"):
        _run_engine(engine, _fictional_spec(), 73, ExhaustedBudget())
