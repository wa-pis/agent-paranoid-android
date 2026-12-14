"""Independent exact-money controls for the fictional local SQLite rehearsal."""

from __future__ import annotations

import csv
from decimal import Decimal
from pathlib import Path
import runpy

import pytest

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.io.artifacts import write_dataset_spec_artifact
from test_data_agent.validation import validate_dataset


CHECKER = runpy.run_path(str(Path(__file__).parents[1] / "examples/relational_csv/check_etl.py"))


def test_decimal_reconciliation_handles_fractional_lines_and_empty_orders() -> None:
    CHECKER["reconcile_financial_totals"]({
        "orders": [{"order_id": "fictional_order", "amount": "0.32"},
                   {"order_id": "fictional_empty", "amount": "0.00"}],
        "order_items": [
            {"order_id": "fictional_order", "quantity": 3, "unit_price": "0.10", "line_total": "0.30"},
            {"order_id": "fictional_order", "quantity": 2, "unit_price": "0.01", "line_total": "0.02"},
        ],
    })


@pytest.mark.parametrize("value", [0.1, True, "0.001", "NaN", "Infinity", "-0.01", "1000000.00", "1e1000"])
def test_financial_check_rejects_float_nonfinite_and_noncent_money(value: object) -> None:
    with pytest.raises(ValueError, match="decimal money"):
        CHECKER["money"](value)


@pytest.mark.parametrize("value", [0, 10_001, True, 1.0])
def test_financial_check_requires_bounded_integer_quantity(value: object) -> None:
    with pytest.raises(ValueError, match="bounded positive item quantity"):
        CHECKER["quantity"](value)


@pytest.mark.parametrize("amount,line_total,message", [
    ("0.31", "0.31", "line total reconciliation failed"),
    ("0.31", "0.30", "order total reconciliation failed"),
])
def test_financial_check_rejects_fractional_arithmetic_mismatches(
    amount: str, line_total: str, message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        CHECKER["reconcile_financial_totals"]({
            "orders": [{"order_id": "fictional_order", "amount": amount}],
            "order_items": [{"order_id": "fictional_order", "quantity": 3,
                             "unit_price": "0.10", "line_total": line_total}],
        })


@pytest.mark.parametrize("parent_price,parent_amount,item_total", [
    ("10.00", "20.00", "10.00"), ("0.15", "0.30", "0.10"),
])
def test_parent_sum_mismatch_is_rejected_without_native_aggregate_rule(
    tmp_path: Path, parent_price: str, parent_amount: str, item_total: str,
) -> None:
    # Both original row formulas and both FK links hold, yet grouped totals differ.
    rows = {
        "customers": [{"customer_id": "fictional_customer"}],
        "orders": [{"order_id": "fictional_order", "customer_id": "fictional_customer",
                    "quantity": 2, "unit_price": parent_price, "amount": parent_amount, "status": "paid",
                    "created_at": "2025-01-01T00:00:00", "fulfilled_at": "2025-01-02T00:00:00"}],
        "order_items": [{"item_id": "fictional_item", "order_id": "fictional_order",
                         "quantity": 1, "unit_price": item_total, "line_total": item_total}],
    }
    entities = []
    for name, records in rows.items():
        fields = []
        for field in records[0]:
            kind = "integer" if field == "quantity" else "string"
            payload = {"name": field, "data_type": kind, "is_identifier": field.endswith("_id")}
            if field in {"unit_price", "amount", "line_total"}:
                payload.update(data_type="decimal", semantic_type="numeric_measure", distribution={
                    "kind": "decimal_range", "precision": 8, "scale": 2,
                    "min": "0.00", "max": "999999.99",
                })
            fields.append(payload)
        entities.append({"name": name, "row_count": 1, "fields": fields,
                         "primary_key": {"customers": "customer_id", "orders": "order_id",
                                         "order_items": "item_id"}[name]})
        with (tmp_path / f"{name}.csv").open("w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    spec = DatasetSpec.model_validate({"entities": entities, "relationships": [
        {"parent_entity": "customers", "parent_field": "customer_id", "child_entity": "orders",
         "child_field": "customer_id", "confidence": 1},
        {"parent_entity": "orders", "parent_field": "order_id", "child_entity": "order_items",
         "child_field": "order_id", "confidence": 1},
    ]})
    validation = validate_dataset(rows, spec)
    assert validation.valid, validation.sections
    assert Decimal(rows["orders"][0]["amount"]) == 2 * Decimal(parent_price)
    assert Decimal(rows["order_items"][0]["line_total"]) == Decimal(item_total)
    write_dataset_spec_artifact(spec, tmp_path / "dataset_spec.yaml")
    with pytest.raises(ValueError, match="order total reconciliation failed"):
        CHECKER["verify_etl"](tmp_path)
