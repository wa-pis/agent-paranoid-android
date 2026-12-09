#!/usr/bin/env python3
"""Load only the fictional example's generated bundle into an in-memory target."""

from __future__ import annotations

import argparse
import csv
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import sqlite3

from test_data_agent.io.readers import load_dataset_rows, load_dataset_spec
from test_data_agent.validation import validate_dataset
from test_data_agent.validation.values import normalize_dataset_values


@dataclass(frozen=True)
class EtlResult:
    row_counts: dict[str, int]
    rejected_invalid_mutations: int
    target: str = "sqlite_memory"


def verify_etl(bundle: Path) -> EtlResult:
    spec = load_dataset_spec(bundle / "dataset_spec.yaml")
    rows, errors = normalize_dataset_values(load_dataset_rows(bundle), spec)
    if errors or not validate_dataset(rows, spec).valid:
        raise ValueError("generated bundle validation failed")
    if set(rows) != {"customers", "orders", "order_items"} or any(
        not 1 <= len(records) <= 10_000 for records in rows.values()
    ):
        raise ValueError("expected a bounded fictional three-table bundle")

    connection = sqlite3.connect(":memory:")
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript("""
            CREATE TABLE customers (customer_id TEXT PRIMARY KEY NOT NULL);
            CREATE TABLE orders (
                order_id TEXT PRIMARY KEY NOT NULL,
                customer_id TEXT NOT NULL REFERENCES customers(customer_id),
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                amount REAL NOT NULL CHECK (amount >= 0),
                status TEXT NOT NULL CHECK (status IN ('paid', 'cancelled')),
                created_at TEXT NOT NULL,
                fulfilled_at TEXT NOT NULL CHECK (created_at <= fulfilled_at),
                CHECK (abs(amount - quantity * unit_price) < 0.000001)
            );
            CREATE TABLE order_items (
                item_id TEXT PRIMARY KEY NOT NULL,
                order_id TEXT NOT NULL REFERENCES orders(order_id),
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                line_total REAL NOT NULL,
                CHECK (abs(line_total - quantity * unit_price) < 0.000001)
            );
        """)
        connection.executemany("INSERT INTO customers VALUES (?)", [
            (row["customer_id"],) for row in rows["customers"]
        ])
        connection.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?, ?, ?)", [
            tuple(row[field] for field in ("order_id", "customer_id", "quantity", "unit_price",
                                          "amount", "status", "created_at", "fulfilled_at"))
            for row in rows["orders"]
        ])
        connection.executemany("INSERT INTO order_items VALUES (?, ?, ?, ?, ?)", [
            tuple(row[field] for field in ("item_id", "order_id", "quantity", "unit_price", "line_total"))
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
