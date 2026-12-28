from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest

from scripts import benchmark_relational_csv as relational
from test_data_agent.core.settings import OutputFormat
from test_data_agent.io import workflows
from test_data_agent.io.artifacts import dataset_spec_fingerprint
from test_data_agent.io.readers import load_dataset_spec
from test_data_agent.rules import load_business_rules


def test_relational_worker_audits_saved_three_table_bundle(tmp_path: Path) -> None:
    output = tmp_path / "bundle"
    result = relational.worker(3, output)
    assert result["row_counts"] == {"customers": 3, "orders": 3, "order_items": 3}
    assert result["rule_count"] == 5
    assert result["saved_rules_valid"] and result["broken_formula_rejected"]
    assert result["manifest_and_permissions_valid"]
    assert set(result["csv_sha256"]) == {"customers", "orders", "order_items"}
    assert result["peak_process_rss_bytes"] > 0
    effective_spec = load_dataset_spec(output / "dataset_spec.yaml")
    manifest = json.loads((output / "generation_manifest.json").read_text())
    assert result["effective_spec_sha256"] == manifest["spec_sha256"] == dataset_spec_fingerprint(effective_spec)
    assert effective_spec.generation_settings.seed == 24680
    assert effective_spec.generation_settings.output_format == OutputFormat.CSV
    assert effective_spec.business_rules == load_business_rules(relational.BENCHMARK_RULES)
    csv_file_bytes = {name: (output / name).stat().st_size
                      for name in ("customers.csv", "order_items.csv", "orders.csv")}
    assert result["csv_file_bytes"] == csv_file_bytes
    assert result["csv_bytes"] == sum(csv_file_bytes.values()) < result["output_bytes"]
    assert result["output_bytes"] == sum(path.stat().st_size for path in output.iterdir())


def test_relational_worker_refuses_manifest_fingerprint_mismatching_saved_spec(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    generate = workflows.generate_dataset_bundle

    def mismatched_manifest(*args: Any, **kwargs: Any) -> Any:
        result = generate(*args, **kwargs)
        path = kwargs["output_folder"] / "generation_manifest.json"
        manifest = json.loads(path.read_text())
        manifest["spec_sha256"] = "0" * 64
        path.write_text(json.dumps(manifest))
        return result

    monkeypatch.setattr(workflows, "generate_dataset_bundle", mismatched_manifest)
    with pytest.raises(AssertionError):
        relational.worker(3, tmp_path / "bundle")


@pytest.mark.parametrize("mismatch", [None, "spec", "hashes", "sizes"])
def test_relational_repeats_require_matching_spec_hashes_and_per_file_bytes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mismatch: str | None,
) -> None:
    output = tmp_path / "report.json"
    good = {"effective_spec_sha256": "a" * 64, "api_seconds": 0.0,
            "csv_sha256": {name: "b" * 64 for name in ("customers", "orders", "order_items")},
            "csv_file_bytes": {"customers.csv": 100, "orders.csv": 200, "order_items.csv": 300},
            "csv_bytes": 600}
    changed = deepcopy(good)
    if mismatch == "spec":
        changed["effective_spec_sha256"] = "c" * 64
    elif mismatch == "hashes":
        changed["csv_sha256"]["orders"] = "c" * 64
    elif mismatch == "sizes":
        changed["csv_file_bytes"]["customers.csv"] += 1
        changed["csv_file_bytes"]["orders.csv"] -= 1
    runs = iter([good, changed])

    def successful_worker(arguments: list[str], **_kwargs: Any) -> Mock:
        Path(arguments[arguments.index("--output") + 1]).mkdir(mode=0o700)
        return Mock(returncode=0, stdout=json.dumps(next(runs)), stderr="")

    monkeypatch.setattr(relational.sys, "argv", ["benchmark", "--rows", "3", "--repeats", "2",
                                               "--output", str(output)])
    monkeypatch.setattr(relational.platform, "platform", lambda: "fictional-test-platform")
    monkeypatch.setattr(relational.subprocess, "run", successful_worker)
    assert relational.main() == (0 if mismatch is None else 1)
    report = json.loads(output.read_text())
    assert report["completed"] is (mismatch is None)
    assert report["repeat_effective_spec_identical"] is (mismatch != "spec")
    assert report["repeat_csv_identical"] is (mismatch != "hashes")
    assert report["repeat_csv_bytes_identical"] is (mismatch != "sizes")
    assert report["source_unchanged"] and len(report["runs"]) == 2
    assert all(run["status"] == "succeeded" and run["scratch_removed"] for run in report["runs"])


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
