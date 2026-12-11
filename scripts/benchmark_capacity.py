#!/usr/bin/env python3
"""Bounded public CSV capacity/worker experiment; no runtime defaults change."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import statistics
import subprocess
import sys
import tempfile
import time
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING or __package__:
    from . import benchmark_public_csv as benchmark
    from . import benchmark_parallel_generation as monitor
else:
    import benchmark_public_csv as benchmark
    import benchmark_parallel_generation as monitor

ROOT = Path(__file__).resolve().parents[1]
MAX_ROWS = 1_000_000
MAX_RSS = 4 * 1024**3
OUTPUT_BYTES = 4 * 1024**3
CAPS = {**benchmark.CAPS, "TEST_DATA_AGENT_MAX_GENERATION_COUNT": str(MAX_ROWS)}


def measure(rows: int, workers: int, *, row_budget: int = MAX_ROWS) -> dict[str, Any]:
    """Zero workers means legacy serial; each attempt owns one temporary bundle."""
    if row_budget not in (MAX_ROWS, 10_000_000) or rows < 1 or workers not in (0, 1, 2, 4):
        raise ValueError("unsupported benchmark bounds")
    mode = "streaming" if workers else "legacy"
    result: dict[str, Any] = {"rows": rows, "workers": workers, "mode": mode, "status": "failed"}
    if rows > row_budget:
        return {**result, "status": "budget_rejected", "reason": "row_limit",
                "scratch_removed": True}
    scratch: Path | None = None
    try:
        with tempfile.TemporaryDirectory(prefix="apa-capacity-") as temporary:
            scratch = Path(temporary).resolve()
            output = scratch / "out"
            started = time.monotonic()
            last_status = started
            process = subprocess.Popen([
                sys.executable, str(Path(__file__).resolve()), "--worker", str(workers),
                "--rows", str(rows), "--row-budget", str(row_budget), "--output", str(output),
            ], env={**os.environ, **CAPS, "TEST_DATA_AGENT_MAX_GENERATION_COUNT": str(row_budget)}, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, start_new_session=True)
            peak_tree = samples = 0
            try:
                while process.poll() is None:
                    if time.monotonic() - started > monitor.WORKER_SECONDS + 60:
                        raise TimeoutError("outer_deadline")
                    total, _, _ = monitor.memory_sample(process.pid)
                    peak_tree = max(peak_tree, total)
                    samples += 1
                    if total > MAX_RSS:
                        raise MemoryError("sampled_rss_limit")
                    if time.monotonic() - last_status >= 30:
                        print(json.dumps({"status": "running", "rows": rows, "workers": workers,
                                          "elapsed_seconds": round(time.monotonic() - started, 1),
                                          "peak_sampled_rss_mib": round(peak_tree / 1024**2, 1)}), flush=True)
                        last_status = time.monotonic()
                    time.sleep(monitor.SAMPLE_SECONDS)
                stdout, stderr = process.communicate(timeout=5)
                result.update(returncode=process.returncode, stderr_present=bool(stderr))
                if process.returncode:
                    raise RuntimeError("worker_failed")
                result.update(json.loads(stdout))
            finally:
                result.update(sampled_peak_tree_rss_bytes=peak_tree, memory_samples=samples,
                              subprocess_seconds=time.monotonic() - started)
                monitor.stop_group(process)
            result.update(benchmark.audit(output, rows, mode))
            assert {path.name for path in scratch.iterdir()} == {"out"}
            assert scratch.stat().st_mode & 0o777 == 0o700
            result.update(status="succeeded", no_partial_staging=True)
    except Exception as error:
        # Never retain worker diagnostics or generated values in the report.
        result["error_type"] = type(error).__name__
    finally:
        result["scratch_removed"] = scratch is not None and not scratch.exists()
    return result


def accepted(runs: list[dict[str, Any]], *, row_budget: int = MAX_ROWS) -> bool:
    """Budget rejections are recorded outcomes, never successful measurements."""
    hashes: dict[tuple[int, str], set[str]] = {}
    measured = False
    for run in runs:
        if run["status"] == "budget_rejected":
            if run["rows"] <= row_budget or not run["scratch_removed"]:
                return False
            continue
        if run["status"] != "succeeded" or not run["scratch_removed"]:
            return False
        measured = True
        hashes.setdefault((run["rows"], run["mode"]), set()).add(run["csv_sha256"])
    return measured and all(len(values) == 1 for values in hashes.values())


def summarize(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    summaries = []
    for rows, workers in sorted({(run["rows"], run["workers"]) for run in runs}):
        attempts = [r for r in runs if (r["rows"], r["workers"]) == (rows, workers)]
        good = [r for r in attempts if r["status"] == "succeeded"]
        item: dict[str, Any] = {"rows": rows, "workers": workers, "attempts": len(attempts),
                                "succeeded": len(good),
                                "budget_rejected": sum(r["status"] == "budget_rejected" for r in attempts),
                                "failed": sum(r["status"] == "failed" for r in attempts)}
        if good:
            item.update(median_api_seconds=statistics.median(r["api_seconds"] for r in good),
                        api_seconds_range=[min(r["api_seconds"] for r in good), max(r["api_seconds"] for r in good)],
                        max_sampled_peak_tree_rss_bytes=max(r["sampled_peak_tree_rss_bytes"] for r in good),
                        csv_bytes=good[0]["csv_bytes"])
        summaries.append(item)
    return summaries


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, nargs="+", default=[100_000, 1_000_000, 10_000_000])
    parser.add_argument("--workers", type=int, nargs="+", choices=(0, 1, 2, 4), default=[0, 1, 2, 4])
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--row-budget", type=int, choices=(MAX_ROWS, 10_000_000), default=MAX_ROWS)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--worker", type=int, choices=(0, 1, 2, 4), help=argparse.SUPPRESS)
    args = parser.parse_args()
    if (not __debug__ or args.repeats < 1 or args.repeats > 3
            or any(not 1 <= r <= 10_000_000 for r in args.rows)
            or len(set(args.rows)) != len(args.rows) or len(set(args.workers)) != len(args.workers)):
        parser.error("requires assertions, distinct rows 1..10000000/workers, repeats 1..3")
    if args.worker is not None:
        if len(args.rows) != 1 or args.rows[0] > args.row_budget:
            parser.error("worker row budget exceeded")
        print(json.dumps(benchmark.worker(args.rows[0], "streaming" if args.worker else "legacy",
                                         args.output, workers=args.worker or 1, max_rows=args.row_budget)))
        return 0
    from test_data_agent.io.path_policy import atomic_write_bytes

    if args.output.exists():
        parser.error("choose a new report path; existing evidence is preserved")
    monitor.memory_sample(os.getpid())
    sources = [*sorted((ROOT / "src/test_data_agent").rglob("*.py")),
               Path(__file__).resolve(), ROOT / "scripts/benchmark_public_csv.py",
               ROOT / "scripts/benchmark_parallel_generation.py"]
    hashes = {str(path.relative_to(ROOT)): benchmark.digest(path) for path in sources}
    report: dict[str, Any] = {
        "completed": False, "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {"python": sys.version, "platform": platform.platform(), "logical_cpus": os.cpu_count(),
                        "dependencies": {name: version(name) for name in ("agent-paranoid-android", "Faker", "pydantic", "PyYAML")}},
        "settings": {"rows": args.rows, "workers": args.workers, "repeats": args.repeats,
                     "seed": 42, "fields": 25, "caps": {**CAPS, "TEST_DATA_AGENT_MAX_GENERATION_COUNT": str(args.row_budget)}, "max_rows": args.row_budget,
                     "max_cells": args.row_budget * 25, "max_output_bytes": OUTPUT_BYTES,
                     "sampled_rss_stop_bytes": MAX_RSS, "rss_sample_seconds": monitor.SAMPLE_SECONDS,
                     "outer_seconds": monitor.WORKER_SECONDS + 60,
                     "zero_workers": "legacy serial; other counts use tiled-v1 streaming",
                     "limitations": "sampled RSS is not a hard cap; sizes above explicit row budget rejected before generation; no relational rules"},
        "source_sha256": hashes, "runs": [],
    }

    def save() -> None:
        atomic_write_bytes(args.output, (json.dumps(report, indent=2) + "\n").encode())

    save()
    for rows in args.rows:
        for repeat in range(args.repeats):
            order = args.workers[repeat % len(args.workers):] + args.workers[:repeat % len(args.workers)]
            for workers in order:
                run = measure(rows, workers, row_budget=args.row_budget)
                run["repeat"] = repeat + 1
                report["runs"].append(run)
                report["summary"] = summarize(report["runs"])
                save()
                print(json.dumps({key: run[key] for key in ("rows", "workers", "repeat", "status", "api_seconds", "error_type") if key in run}), flush=True)
    report["source_unchanged"] = hashes == {str(path.relative_to(ROOT)): benchmark.digest(path) for path in sources}
    report["completed"] = accepted(report["runs"], row_budget=args.row_budget) and report["source_unchanged"]
    report["finished_at_utc"] = datetime.now(timezone.utc).isoformat()
    save()
    return 0 if report["completed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
