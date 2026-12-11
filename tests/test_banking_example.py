"""Fictional saved-row reconciliation, deterministic money and negative cases."""
import csv
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace
import subprocess
import sys

import pytest

from examples.banking.run import run, verify_bundle


def test_banking_saved_rows_are_exact_and_reproducible(tmp_path):
    first, second = tmp_path / "first", tmp_path / "second"
    result = run(first)
    assert (result.accounts, result.transactions, result.reconciled) == (4, 24, True)
    run(second)
    for name in ("accounts", "transactions"):
        assert (first / f"{name}.csv").read_bytes() == (second / f"{name}.csv").read_bytes()
    with (first / "transactions.csv").open(newline="") as handle:
        amounts = [Decimal(row["amount"]) for row in csv.DictReader(handle)]
    assert any(value > 0 for value in amounts)
    assert any(value < 0 for value in amounts)
    assert all(value.as_tuple().exponent == -2 for value in amounts)
    before = (first / "accounts.csv").read_bytes()
    with pytest.raises(FileExistsError):
        run(first)
    assert (first / "accounts.csv").read_bytes() == before


@pytest.mark.parametrize(("mutation", "independent_only"), [
    (mutation, False) for mutation in ("balance", "orphan", "amount", "duplicate", "count")
] + [(mutation, True) for mutation in ("balance", "orphan", "amount", "count")])
def test_banking_rejects_corrupted_saved_rows(tmp_path, mutation, independent_only, monkeypatch):
    bundle = tmp_path / "bundle"
    run(bundle)
    table = "accounts" if mutation == "balance" else "transactions"
    path = bundle / f"{table}.csv"
    with path.open(newline="") as handle:
        reader = csv.DictReader(handle)
        fields = reader.fieldnames
        rows = list(reader)
    if mutation == "balance":
        rows[0]["closing_balance"] = str(Decimal(rows[0]["closing_balance"]) + Decimal("0.01"))
    elif mutation == "orphan":
        rows[0]["account_id"] = "-1"
    elif mutation == "amount":
        rows[0]["amount"] = str(Decimal(rows[0]["amount"]) + Decimal("0.01"))
    elif mutation == "duplicate":
        rows[0]["transaction_id"] = rows[1]["transaction_id"]
    else:
        rows.pop()
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    if independent_only:
        monkeypatch.setattr("examples.banking.run.validate_dataset", lambda *_: SimpleNamespace(valid=True))
    with pytest.raises(ValueError, match="banking"):
        verify_bundle(bundle)


def test_banking_cli_summarizes_without_rows_and_refuses_overwrite(tmp_path):
    script = Path(__file__).resolve().parents[1] / "examples" / "banking" / "run.py"
    command = [sys.executable, str(script), str(tmp_path / "bundle")]
    result = subprocess.run(command, capture_output=True, text=True, check=True)
    assert result.stdout.strip() == '{"accounts": 4, "reconciled": true, "transactions": 24}'
    assert subprocess.run([*command, "--verify-only"], capture_output=True).returncode == 0
    refused = subprocess.run(command, capture_output=True, text=True)
    assert refused.returncode == 2
    assert "Traceback" not in refused.stderr
    assert "account_id" not in refused.stdout
