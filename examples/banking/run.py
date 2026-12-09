#!/usr/bin/env python3
"""Generate and independently reconcile the fixed fictional banking example."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from decimal import Decimal
import json
from pathlib import Path

from test_data_agent import generate_dataset_bundle, validate_dataset
from test_data_agent.io.readers import load_dataset_rows, load_dataset_spec
from test_data_agent.validation.values import normalize_dataset_values

ROOT = Path(__file__).parent
SEED = 2027


@dataclass(frozen=True)
class BankingResult:
    accounts: int
    transactions: int
    reconciled: bool = True


def verify_bundle(bundle: Path) -> BankingResult:
    """Check saved rows with exact arithmetic, independently of generator formulas."""
    spec = load_dataset_spec(ROOT / "dataset_spec.yaml")
    rows, errors = normalize_dataset_values(load_dataset_rows(bundle), spec)
    if errors or not validate_dataset(rows, spec).valid:
        raise ValueError("banking bundle validation failed")
    accounts, transactions = rows["accounts"], rows["transactions"]
    if len(accounts) != 4 or len(transactions) != 24:
        raise ValueError("banking example requires its fixed row counts")
    balances = {row["account_id"]: Decimal("0.00") for row in accounts}
    for row in transactions:
        if row["account_id"] not in balances:
            raise ValueError("banking transaction references an unknown account")
        balances[row["account_id"]] += Decimal(row["amount"])
    for row in accounts:
        movement = balances[row["account_id"]]
        if (Decimal(row["net_change"]) != movement
                or Decimal(row["closing_balance"]) != Decimal(row["opening_balance"]) + movement
                or Decimal(row["closing_balance"]) < 0):
            raise ValueError("banking balance reconciliation failed")
    return BankingResult(len(accounts), len(transactions))


def run(output: Path) -> BankingResult:
    if output.exists():
        raise FileExistsError("banking output already exists")
    spec = load_dataset_spec(ROOT / "dataset_spec.yaml")
    result = generate_dataset_bundle(spec, output_folder=output, seed=SEED)
    if (not result.validation.valid or result.business_validation is None
            or not result.business_validation.valid):
        raise ValueError("banking generation failed validation")
    return verify_bundle(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    try:
        result = verify_bundle(args.output) if args.verify_only else run(args.output)
    except (ValueError, OSError):
        parser.exit(2, "banking example failed; check the fixed spec and output path\n")
    print(json.dumps(asdict(result), sort_keys=True))


if __name__ == "__main__":
    main()
