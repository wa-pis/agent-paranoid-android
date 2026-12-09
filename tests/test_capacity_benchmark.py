from __future__ import annotations

import json
from pathlib import Path
from unittest.mock import Mock

import pytest

from scripts import benchmark_capacity as capacity


def test_oversized_attempt_does_not_start_a_worker(monkeypatch: pytest.MonkeyPatch) -> None:
    start = Mock(side_effect=AssertionError("must not spawn"))
    monkeypatch.setattr(capacity.subprocess, "Popen", start)
    result = capacity.measure(10_000_000, 4)
    assert result["status"] == "budget_rejected" and result["reason"] == "row_limit"
    assert result["scratch_removed"]
    start.assert_not_called()
    assert not capacity.accepted([result])


def test_acceptance_requires_cleanup_and_identical_hashes_across_worker_counts() -> None:
    run = {"rows": 100, "mode": "streaming", "status": "succeeded",
           "scratch_removed": True, "csv_sha256": "synthetic_hash"}
    rejected = capacity.measure(10_000_000, 4)
    assert capacity.accepted([run, {**run, "workers": 2}, rejected])
    assert not capacity.accepted([run, {**run, "csv_sha256": "different"}])
    assert not capacity.accepted([run, {**run, "scratch_removed": False}])
    assert not capacity.accepted([run, {**run, "status": "failed"}])
    assert not capacity.accepted([run, {**rejected, "rows": 100}])


def test_rss_stop_terminates_process_and_removes_scratch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    process = Mock()
    process.poll.return_value = None
    stop = Mock()
    monkeypatch.setattr(capacity.subprocess, "Popen", Mock(return_value=process))
    monkeypatch.setattr(capacity.monitor, "memory_sample", Mock(return_value=(capacity.MAX_RSS + 1, 0, 1)))
    monkeypatch.setattr(capacity.monitor, "stop_group", stop)
    monkeypatch.setattr(capacity.tempfile, "tempdir", str(tmp_path))
    result = capacity.measure(10, 4)
    assert result["status"] == "failed" and result["error_type"] == "MemoryError"
    assert result["sampled_peak_tree_rss_bytes"] > capacity.MAX_RSS
    assert result["scratch_removed"] and not list(tmp_path.iterdir())
    stop.assert_called_once_with(process)


def test_summary_retains_rejected_and_failed_attempts() -> None:
    result = capacity.summarize([
        capacity.measure(10_000_000, 4),
        {"rows": 10_000_000, "workers": 4, "status": "failed"},
    ])
    assert result == [{"rows": 10_000_000, "workers": 4, "attempts": 2,
                       "succeeded": 0, "budget_rejected": 1, "failed": 1}]


def test_capacity_main_preserves_attempts_and_reports_hash_mismatch(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    output = tmp_path / "capacity.json"
    monkeypatch.setattr(capacity.sys, "argv", ["capacity", "--rows", "10", "--workers", "1", "2",
                                             "--repeats", "1", "--output", str(output)])
    monkeypatch.setattr(capacity.monitor, "memory_sample", Mock())
    good = {"rows": 10, "mode": "streaming", "status": "succeeded", "scratch_removed": True,
            "api_seconds": 1, "sampled_peak_tree_rss_bytes": 100, "csv_bytes": 123}
    monkeypatch.setattr(capacity, "measure", Mock(side_effect=[
        {**good, "workers": 1, "csv_sha256": "first"},
        {**good, "workers": 2, "csv_sha256": "changed"},
    ]))
    assert capacity.main() == 1
    report = json.loads(output.read_text())
    assert not report["completed"] and len(report["runs"]) == 2
    assert report["source_unchanged"]


def test_existing_report_is_not_overwritten(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "evidence.json"
    path.write_text("existing evidence")
    monkeypatch.setattr(capacity.sys, "argv", ["capacity", "--output", str(path)])
    with pytest.raises(SystemExit):
        capacity.main()
    assert path.read_text() == "existing evidence"


def test_explicit_ten_million_budget_is_forwarded_without_changing_defaults(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    process = Mock(returncode=7)
    process.poll.return_value = 7
    process.communicate.return_value = ("", "synthetic private diagnostic")
    start = Mock(return_value=process)
    monkeypatch.setattr(capacity.subprocess, "Popen", start)
    monkeypatch.setattr(capacity.monitor, "stop_group", Mock())
    run = capacity.measure(10_000_000, 4, row_budget=10_000_000)
    assert run["status"] == "failed" and run["error_type"] == "RuntimeError"
    assert start.call_args.kwargs["env"]["TEST_DATA_AGENT_MAX_GENERATION_COUNT"] == "10000000"
    assert "--row-budget" in start.call_args.args[0]
    assert capacity.MAX_ROWS == 1_000_000
    assert capacity.CAPS["TEST_DATA_AGENT_MAX_GENERATION_COUNT"] == "1000000"
    assert "synthetic private diagnostic" not in json.dumps(run)
