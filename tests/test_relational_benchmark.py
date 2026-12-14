from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from scripts import benchmark_relational_csv as relational


def test_relational_worker_audits_saved_three_table_bundle(tmp_path: Path) -> None:
    result = relational.worker(3, tmp_path / "bundle")
    assert result["row_counts"] == {"customers": 3, "orders": 3, "order_items": 3}
    assert result["rule_count"] == 5
    assert result["saved_rules_valid"] and result["broken_formula_rejected"]
    assert result["manifest_and_permissions_valid"]
    assert set(result["csv_sha256"]) == {"customers", "orders", "order_items"}
    assert result["peak_process_rss_bytes"] > 0


def test_relational_failure_retained_without_worker_diagnostics(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = tmp_path / "report.json"
    monkeypatch.setattr(relational.sys, "argv", ["benchmark", "--rows", "3", "--repeats", "1",
                                               "--output", str(output)])
    monkeypatch.setattr(relational.subprocess, "run", Mock(return_value=Mock(
        returncode=7, stdout="", stderr="synthetic private diagnostic")))
    assert relational.main() == 1
    report = json.loads(output.read_text())
    assert not report["completed"]
    assert report["runs"][0]["status"] == "failed"
    assert report["runs"][0]["scratch_removed"]
    assert "synthetic private diagnostic" not in output.read_text()
    rules_key = "examples/relational_csv/benchmark-rules.yaml"
    assert report["source_sha256"][rules_key] == relational.digest(relational.BENCHMARK_RULES)
    assert "examples/relational_csv/rules.yaml" not in report["source_sha256"]


def test_relational_existing_evidence_is_preserved(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    output = tmp_path / "report.json"
    output.write_text("existing")
    monkeypatch.setattr(relational.sys, "argv", ["benchmark", "--output", str(output)])
    with pytest.raises(SystemExit):
        relational.main()
    assert output.read_text() == "existing"
