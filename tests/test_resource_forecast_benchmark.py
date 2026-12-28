from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from unittest.mock import Mock

import pytest

from scripts import benchmark_resource_forecasts as benchmark
from test_data_agent.io import capacity


def test_comparison_has_signed_percentage_and_unknown_zero_denominator() -> None:
    assert benchmark.comparison(12, 10)["error_pct"] == 20
    assert benchmark.comparison(8, 10)["error_pct"] == -20
    assert benchmark.comparison(0, 0)["error_pct"] is None


@pytest.mark.parametrize("scenario", ["relational", "independent"])
def test_forecast_is_bound_to_saved_spec_and_separate_actual_controls(
    tmp_path: Path, scenario: str,
) -> None:
    output = tmp_path / "out"
    result = benchmark.worker(scenario, 3, output)
    assert result["effective_spec_sha256"] == result["forecast"]["spec_sha256"]
    comparisons = result["forecast_comparison"]
    assert comparisons["data"]["actual_bytes"] == sum(result["csv_file_bytes"].values())
    assert comparisons["controls"]["actual_bytes"] == sum(result["control_file_bytes"].values())
    assert comparisons["bundle"]["actual_bytes"] == sum(p.stat().st_size for p in output.iterdir())
    assert comparisons["rss"]["model"] is comparisons["scratch"]["model"] is None
    assert comparisons["duration"]["model"] is None
    assert result["api_seconds"] > 0 and result["rows_per_second"] > 0
    assert all(value >= 0 for value in result["stage_seconds"].values())
    if scenario == "relational":
        assert result["profiling_seconds"] > 0 and result["inference_seconds"] > 0
        assert result["rule_count"] == 5
        assert result["saved_rules_valid"] and result["broken_formula_rejected"]
    else:
        assert "profiling_seconds" not in result and "inference_seconds" not in result
        assert result["exact_header_count_ordered_unique_keys"]


def test_forecast_identity_tampering_is_rejected(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    original = capacity.estimate_dataset_capacity

    def tampered(*args: Any, **kwargs: Any) -> Any:
        result = original(*args, **kwargs)
        result.spec_sha256 = "0" * 64
        return result

    monkeypatch.setattr(capacity, "estimate_dataset_capacity", tampered)
    with pytest.raises(AssertionError):
        benchmark.worker("relational", 3, tmp_path / "out")


def test_failed_worker_retains_only_bounded_failure_metadata(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    report = tmp_path / "report.json"
    process = Mock(returncode=1)
    process.poll.return_value = 1
    process.communicate.return_value = ("private synthetic worker output", "private synthetic diagnostic")
    monkeypatch.setattr(benchmark.sys, "argv", ["benchmark", "--scenario", "relational", "--rows", "3",
                                                "--repeats", "1", "--output", str(report)])
    monkeypatch.setattr(benchmark.platform, "platform", lambda: "fictional-test-platform")
    monkeypatch.setattr(benchmark.subprocess, "Popen", Mock(return_value=process))
    monkeypatch.setattr(benchmark.monitor, "stop_group", Mock())
    assert benchmark.main() == 1
    result = json.loads(report.read_text())
    assert result["completed"] is False
    assert result["runs"][0]["scratch_removed"]
    assert result["runs"][0]["error_type"] == "RuntimeError"
    assert result["runs"][0]["samples"] == 0
    assert result["runs"][0]["sampled_peak_tree_rss_bytes"] == 0
    assert "private synthetic" not in report.read_text()


def test_existing_report_and_relational_row_ceiling_are_preserved(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    report = tmp_path / "report.json"
    report.write_text("existing")
    for rows in ("3", "10001"):
        monkeypatch.setattr(benchmark.sys, "argv", ["benchmark", "--scenario", "relational", "--rows", rows,
                                                    "--output", str(report)])
        with pytest.raises(SystemExit):
            benchmark.main()
        assert report.read_text() == "existing"
