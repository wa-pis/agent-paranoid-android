"""Constraint solving over synthetic rows."""

from __future__ import annotations

from collections import defaultdict
from graphlib import CycleError, TopologicalSorter
from typing import Any

from test_data_agent.core.constraint import Constraint, ConstraintStatus, ConstraintType
from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.distribution import (
    CategoricalDistribution,
    NumericDistribution,
    DateRangeDistribution,
    DateTimeRangeDistribution,
)
from test_data_agent.core.field import FieldSpec, FieldType
from test_data_agent.core.relationship import Relationship, RelationshipType
from test_data_agent.core.settings import GenerationMode
from test_data_agent.rules.conditions import Condition, condition_matches
from test_data_agent.rules.expressions import comparable_number, expression_references, parse_datetime, safe_eval


def solve_constraints(rows_by_entity: dict[str, list[dict[str, Any]]], spec: DatasetSpec, seed: int) -> None:
    ordered = ordered_constraints(spec)
    apply_relationships(rows_by_entity, spec)
    for constraint in ordered:
        if constraint.type == ConstraintType.FORMULA:
            apply_formula_constraint(rows_by_entity, spec, constraint)
        elif constraint.type == ConstraintType.AGGREGATE_MAPPING:
            apply_aggregate_mapping_constraint(rows_by_entity, spec, constraint)
        elif constraint.type == ConstraintType.TEMPORAL:
            apply_temporal_constraint(rows_by_entity, constraint)
        elif constraint.type == ConstraintType.CONDITIONAL_REQUIRED:
            apply_conditional_required_constraint(rows_by_entity, spec, constraint)


def apply_relationships(rows_by_entity: dict[str, list[dict[str, Any]]], spec: DatasetSpec) -> None:
    relationships = [r for r in spec.relationships if r.status != "rejected"]
    writers: dict[tuple[str, str], list[int]] = defaultdict(list)
    for index, relationship in enumerate(relationships):
        writers[relationship.child_entity, relationship.child_field].append(index)
    dependencies = {
        index: [writer for writer in writers.get(
            (relationship.parent_entity, relationship.parent_field), []
        ) if writer != index]
        for index, relationship in enumerate(relationships)
    }
    groups = {index: index for index in dependencies}
    while True:
        graph: dict[int, set[int]] = {group: set() for group in groups.values()}
        for index, parents in dependencies.items():
            graph[groups[index]].update(
                groups[parent] for parent in parents if groups[parent] != groups[index]
            )
        try:
            group_order = list(TopologicalSorter(graph).static_order())
            break
        except CycleError as exc:
            # Collapse only cyclic components; preserve external dependencies.
            cycle = set(exc.args[1])
            representative = min(cycle)
            groups = {index: representative if group in cycle else group
                      for index, group in groups.items()}
    # Inside a cycle retain legacy input order and unconditional final validation.
    order = [index for group in group_order for index in groups if groups[index] == group]
    for index in order:
        relationship = relationships[index]
        parent_rows = rows_by_entity.get(relationship.parent_entity, [])
        child_rows = rows_by_entity.get(relationship.child_entity, [])
        parent_values = [row.get(relationship.parent_field) for row in parent_rows if row.get(relationship.parent_field) is not None]
        if not parent_values:
            continue
        child_field = spec.entity(relationship.child_entity).field(relationship.child_field)
        child_rows = [
            row for row in child_rows
            if not (child_field.nullable and row.get(relationship.child_field) is None)
        ]
        if relationship.relationship_type == RelationshipType.ONE_TO_ONE and len(child_rows) > len(parent_values):
            raise ValueError(
                f"one_to_one relationship has more child rows than parent rows: "
                f"{relationship.parent_entity}->{relationship.child_entity}"
            )
        for index, child_row in enumerate(child_rows):
            if relationship.relationship_type == RelationshipType.ONE_TO_ONE:
                child_row[relationship.child_field] = parent_values[index]
            else:
                child_row[relationship.child_field] = parent_values[index % len(parent_values)]


def aggregate_relationship(spec: DatasetSpec, constraint: Constraint) -> Relationship | None:
    return next((
        item for item in spec.relationships
        if item.status != "rejected" and item.parent_entity == constraint.entity
        and item.child_entity == constraint.target_entity
    ), None)


def ordered_constraints(spec: DatasetSpec) -> list[Constraint]:
    active = [constraint for constraint in spec.constraints if constraint.status != ConstraintStatus.REJECTED]
    calculations: dict[tuple[str, str], int] = {}
    repairs: dict[tuple[str, str], list[int]] = defaultdict(list)
    inputs: dict[int, set[tuple[str, str]]] = {}
    outputs: dict[int, set[tuple[str, str]]] = {}
    for index, constraint in enumerate(active):
        reads: set[tuple[str, str]] = set()
        if constraint.type in {ConstraintType.FORMULA, ConstraintType.AGGREGATE_MAPPING}:
            key = (constraint.entity, constraint.fields[0])
            if key in calculations:
                if constraint.type == active[calculations[key]].type == ConstraintType.FORMULA:
                    raise ValueError("duplicate formula target")
                raise ValueError("duplicate calculated target")
            calculations[key] = index
            outputs[index] = {key}
        elif constraint.type == ConstraintType.TEMPORAL:
            outputs[index] = {(constraint.entity, constraint.fields[1])}
            reads.add((constraint.entity, constraint.fields[0]))
        else:
            outputs[index] = {(constraint.entity, name) for name in constraint.fields}
            assert constraint.condition is not None
            reads.add((constraint.entity, constraint.condition["field"]))
        if constraint.type in {ConstraintType.TEMPORAL, ConstraintType.CONDITIONAL_REQUIRED}:
            for key in outputs[index]:
                repairs[key].append(index)
        if constraint.type == ConstraintType.FORMULA:
            try:
                names, _, _ = expression_references(constraint.expression or "")
            except ValueError:
                raise ValueError("formula expression is invalid") from None
            reads.update((constraint.entity, name) for name in names)
        elif constraint.type == ConstraintType.AGGREGATE_MAPPING:
            relationship = aggregate_relationship(spec, constraint)
            if relationship is not None:
                reads.update({
                    (relationship.parent_entity, relationship.parent_field),
                    (relationship.child_entity, relationship.child_field),
                })
                if constraint.aggregate != "count" and constraint.target_field is not None:
                    reads.add((relationship.child_entity, constraint.target_field))
        inputs[index] = reads
    dependencies: dict[int, set[int]] = {index: set() for index in inputs}
    final_writers: dict[tuple[str, str], int] = {}
    for key in calculations.keys() | repairs.keys():
        writers = ([calculations[key]] if key in calculations else []) + sorted(
            repairs.get(key, []), key=lambda index: (active[index].type != ConstraintType.TEMPORAL, index),
        )
        for previous, following in zip(writers, writers[1:]):
            dependencies[following].add(previous)
        final_writers[key] = writers[-1]
    for index, reads in inputs.items():
        for key in reads:
            if key not in final_writers:
                continue
            if active[index].type in {ConstraintType.TEMPORAL, ConstraintType.CONDITIONAL_REQUIRED} and key in outputs[index]:
                continue
            dependencies[index].add(final_writers[key])
    try:
        order = list(TopologicalSorter(dependencies).static_order())
    except CycleError:
        raise ValueError("cyclic formula/aggregate/repair dependencies") from None
    return [active[index] for index in order]


def apply_formula_constraint(
    rows_by_entity: dict[str, list[dict[str, Any]]], spec: DatasetSpec, constraint: Constraint,
) -> None:
    allow_invalid_values = spec.generation_settings.mode in {GenerationMode.MIXED, GenerationMode.NEGATIVE}
    assert constraint.expression is not None
    target = constraint.fields[0]
    for row in rows_by_entity.get(constraint.entity, []):
        failed = False
        try:
            row[target] = safe_eval(constraint.expression, row)
        except Exception:
            if allow_invalid_values:
                continue
            failed = True
        if failed:
            raise ValueError("formula evaluation failed")


def apply_temporal_constraint(rows_by_entity: dict[str, list[dict[str, Any]]], constraint: Constraint) -> None:
    start_field, end_field = constraint.fields[:2]
    for row in rows_by_entity.get(constraint.entity, []):
        start = parse_datetime(row.get(start_field))
        end = parse_datetime(row.get(end_field))
        if start is not None and (end is None or end < start):
            row[end_field] = row[start_field]


def apply_conditional_required_constraint(
    rows_by_entity: dict[str, list[dict[str, Any]]], spec: DatasetSpec, constraint: Constraint,
) -> None:
    assert constraint.condition is not None
    condition = Condition(**constraint.condition)
    for row in rows_by_entity.get(constraint.entity, []):
        if condition_matches(row, condition):
            for field in constraint.fields:
                if row.get(field) in (None, ""):
                    row[field] = default_value_for_field(spec.entity(constraint.entity).field(field))


def apply_aggregate_mapping_constraint(
    rows_by_entity: dict[str, list[dict[str, Any]]], spec: DatasetSpec, constraint: Constraint,
) -> None:
    relationship = aggregate_relationship(spec, constraint)
    if relationship is None:
        return
    totals: dict[Any, int | float] = defaultdict(int)
    counts: dict[Any, int] = defaultdict(int)
    target_field = constraint.target_field
    for child_row in rows_by_entity.get(relationship.child_entity, []):
        key = child_row.get(relationship.child_field)
        if constraint.aggregate == "count":
            totals[key] += 1
            continue
        if target_field is None:
            continue
        value = comparable_number(child_row.get(target_field))
        if value is None:
            continue
        totals[key] += value
        counts[key] += 1
    parent_field = constraint.fields[0]
    for parent_row in rows_by_entity.get(relationship.parent_entity, []):
        key = parent_row.get(relationship.parent_field)
        aggregate_value = totals.get(key, 0)
        if constraint.aggregate == "avg" and counts.get(key, 0):
            aggregate_value /= counts[key]
        parent_row[parent_field] = normalize_number(aggregate_value)


def normalize_number(value: int | float) -> int | float:
    if isinstance(value, int):
        return value
    rounded = round(value, 6)
    return int(rounded) if float(rounded).is_integer() else rounded


def default_value_for_field(field: FieldSpec) -> Any:
    distribution = field.typed_distribution
    if isinstance(distribution, CategoricalDistribution) and distribution.categories:
        return distribution.categories[0].value
    if isinstance(distribution, NumericDistribution):
        return next(
            (
                value
                for value in (
                    distribution.min_value,
                    distribution.p05,
                    distribution.max_value,
                    distribution.p95,
                )
                if value is not None
            ),
            0,
        )
    if isinstance(distribution, DateRangeDistribution):
        return distribution.min or "2000-01-01"
    if isinstance(distribution, DateTimeRangeDistribution):
        return distribution.min or "2000-01-01T00:00:00"
    if field.data_type == FieldType.INTEGER:
        return 0
    if field.data_type == FieldType.FLOAT:
        return 0.0
    if field.data_type == FieldType.BOOLEAN:
        return False
    if field.data_type == FieldType.DATE:
        return "2000-01-01"
    if field.data_type == FieldType.DATETIME:
        return "2000-01-01T00:00:00"
    if field.semantic_type == "email":
        return "synthetic@example.test"
    if field.semantic_type == "phone":
        return "+1-202-555-0100"
    return "required"
