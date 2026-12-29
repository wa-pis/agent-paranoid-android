#!/usr/bin/env python3
"""Load only the fictional example's generated bundle into an in-memory target."""

from __future__ import annotations

import argparse
import csv
from dataclasses import asdict, dataclass
from decimal import Decimal, localcontext
import json
from pathlib import Path
import re
import sqlite3

from test_data_agent.io.readers import load_dataset_rows, load_dataset_spec
from test_data_agent.validation import validate_dataset
from test_data_agent.validation.values import normalize_dataset_values


@dataclass(frozen=True)
class EtlResult:
    row_counts: dict[str, int]
    rejected_invalid_mutations: int
    target: str = "sqlite_memory"
    financial_totals_reconciled: bool = True


def money(value: object) -> Decimal:
    """Require bounded exact cents rather than recovering money from binary floats."""
    if isinstance(value, str):
        if re.fullmatch(r"[0-9]{1,6}(?:\.[0-9]{1,2})?", value) is None:
            raise ValueError("expected bounded decimal money text")
        value = Decimal(value)
    if (not isinstance(value, Decimal) or not value.is_finite()
            or not Decimal("0.00") <= value <= Decimal("999999.99")):
        raise ValueError("expected bounded nonnegative decimal money")
    exponent = value.as_tuple().exponent
    if not isinstance(exponent, int) or not -2 <= exponent <= 6:
        raise ValueError("expected bounded nonnegative decimal money")
    return value


def quantity(value: object) -> int:
    if type(value) is not int or not 1 <= value <= 10_000:
        raise ValueError("expected a bounded positive item quantity")
    return value


def reconcile_financial_totals(rows: dict[str, list[dict[str, object]]]) -> None:
    """Independently verify saved line arithmetic and each order, including empty ones."""
    # At most 10,000 rows, 8-digit money and 5-digit quantities fit this context.
    with localcontext() as context:
        context.prec = 32
        totals = {row["order_id"]: Decimal("0.00") for row in rows["orders"]}
        for row in rows["order_items"]:
            if row["order_id"] not in totals:
                raise ValueError("item references an unknown order")
            line_total = money(row["line_total"])
            if line_total != quantity(row["quantity"]) * money(row["unit_price"]):
                raise ValueError("line total reconciliation failed")
            totals[row["order_id"]] += line_total
        for row in rows["orders"]:
            if money(row["amount"]) != totals[row["order_id"]]:
                raise ValueError("order total reconciliation failed")


def cents(value: object) -> int:
    numerator, denominator = money(value).as_integer_ratio()
    return numerator * 100 // denominator


def verify_etl(bundle: Path) -> EtlResult:
    spec = load_dataset_spec(bundle / "dataset_spec.yaml")
    rows, errors = normalize_dataset_values(load_dataset_rows(bundle), spec)
    if errors or not validate_dataset(rows, spec).valid:
        raise ValueError("generated bundle validation failed")
    if set(rows) != {"customers", "orders", "order_items"} or any(
        not 1 <= len(records) <= 10_000 for records in rows.values()
    ):
        raise ValueError("expected a bounded fictional three-table bundle")
    reconcile_financial_totals(rows)

    connection = sqlite3.connect(":memory:")
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript("""
            CREATE TABLE customers (customer_id TEXT PRIMARY KEY NOT NULL);
            CREATE TABLE orders (
                order_id TEXT PRIMARY KEY NOT NULL,
                customer_id TEXT NOT NULL REFERENCES customers(customer_id),
                quantity INTEGER NOT NULL,
                unit_price INTEGER NOT NULL,
                amount INTEGER NOT NULL CHECK (amount >= 0),
                status TEXT NOT NULL CHECK (status IN ('paid', 'cancelled')),
                created_at TEXT NOT NULL,
                fulfilled_at TEXT NOT NULL CHECK (created_at <= fulfilled_at)
            );
            CREATE TABLE order_items (
                item_id TEXT PRIMARY KEY NOT NULL,
                order_id TEXT NOT NULL REFERENCES orders(order_id),
                quantity INTEGER NOT NULL,
                unit_price INTEGER NOT NULL,
                line_total INTEGER NOT NULL,
                CHECK (line_total = quantity * unit_price)
            );
        """)
        connection.executemany("INSERT INTO customers VALUES (?)", [
            (row["customer_id"],) for row in rows["customers"]
        ])
        connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)", [
            (row["order_id"], row["customer_id"], quantity(row["quantity"]),
             cents(row["unit_price"]), cents(row["amount"]), row["status"],
             row["created_at"], row["fulfilled_at"])
            for row in rows["orders"]
        ])
        connection.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", [
            (row["item_id"], row["order_id"], quantity(row["quantity"]),
             cents(row["unit_price"]), cents(row["line_total"]))
            for row in rows["order_items"]
        ])
        connection.commit()
        counts = connection.execute("""
            SELECT (SELECT count(*) FROM customers), (SELECT count(*) FROM orders),
                   (SELECT count(*) FROM order_items)
        """).fetchone()
        names = ("customers", "orders", "order_items")
        if counts != tuple(len(rows[name]) for name in names):
            raise ValueError("ETL row counts differ")
        if connection.execute("PRAGMA foreign_key_check").fetchall():
            raise ValueError("ETL foreign keys differ")
        if connection.execute("""
            SELECT 1 FROM orders LEFT JOIN order_items USING (order_id)
            GROUP BY orders.order_id
            HAVING orders.amount != coalesce(sum(order_items.line_total), 0)
        """).fetchone():
            raise ValueError("ETL order totals differ")
        rejected = 0
        for mutation in (
            "UPDATE orders SET customer_id = 'synthetic_missing_customer'",
            "UPDATE order_items SET order_id = 'synthetic_missing_order'",
            "UPDATE order_items SET line_total = -1",
            "UPDATE orders SET fulfilled_at = '1900-01-01T00:00:00'",
        ):
            connection.execute("SAVEPOINT invalid_case")
            try:
                connection.execute(mutation)
            except sqlite3.IntegrityError:
                rejected += 1
            finally:
                connection.execute("ROLLBACK TO invalid_case")
                connection.execute("RELEASE invalid_case")
        if rejected != 4:
            raise ValueError("target accepted an invalid relationship or business value")
        return EtlResult(dict(zip(names, counts, strict=True)), rejected)
    finally:
        connection.close()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bundle", type=Path)
    args = parser.parse_args()
    try:
        result = verify_etl(args.bundle)
    except (ValueError, KeyError, OSError, csv.Error, sqlite3.Error):
        print("ETL rehearsal failed; inspect the local generated bundle and specification.")
        return 1
    print(json.dumps(asdict(result), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
