#!/usr/bin/env python3
"""Apply the fictional example's reviewed order-total contract to inferred metadata."""

from __future__ import annotations

import argparse
from pathlib import Path

from test_data_agent.core.constraint import Constraint, ConstraintStatus, ConstraintType
from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.io.artifacts import write_dataset_spec_artifact
from test_data_agent.io.readers import load_dataset_spec


def review_spec(spec: DatasetSpec) -> DatasetSpec:
    reviewed = spec.model_copy(deep=True)
    # Four one-item source orders also suggest the reverse edge. The reviewed
    # business model keeps only customers -> orders -> order_items active.
    for relationship in reviewed.relationships:
        if (relationship.parent_entity == "order_items" and relationship.child_entity == "orders"
                and relationship.parent_field == relationship.child_field == "order_id"
                and relationship.status == "inferred"):
            relationship.status = "rejected"
    # Keep candidate inference auditable while replacing its parent row formula.
    for constraint in reviewed.constraints:
        if (constraint.entity == "orders" and constraint.type == ConstraintType.FORMULA
                and constraint.fields and constraint.fields[0] == "amount"
                and constraint.expression == "quantity * unit_price"
                and constraint.status == ConstraintStatus.INFERRED):
            constraint.status = ConstraintStatus.REJECTED
    reviewed.constraints.append(Constraint(
        type=ConstraintType.AGGREGATE_MAPPING,
        entity="orders", fields=["amount"],
        target_entity="order_items", target_field="line_total", aggregate="sum",
        confidence=1.0, status=ConstraintStatus.CONFIRMED,
    ))
    return reviewed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inferred_spec", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.output.exists() or args.output.resolve() == args.inferred_spec.resolve():
        parser.exit(2, "reviewed specification output already exists\n")
    write_dataset_spec_artifact(review_spec(load_dataset_spec(args.inferred_spec)), args.output)


if __name__ == "__main__":
    main()
