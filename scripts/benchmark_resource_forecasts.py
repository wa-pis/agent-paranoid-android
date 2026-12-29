#!/usr/bin/env python3
"""Bounded forecast/actual evidence using the reviewed fictional benchmark workers."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
import time
from typing import TYPE_CHECKING, Any
from unittest.mock import patch

if TYPE_CHECKING or __package__:
    from . import benchmark_capacity as capacity
    from . import benchmark_parallel_generation as monitor
    from . import benchmark_public_csv as public
    from . import benchmark_relational_csv as relational
else:
    import benchmark_capacity as capacity
    import benchmark_parallel_generation as monitor
    import benchmark_public_csv as public
    import benchmark_relational_csv as relational

ROOT = Path(__file__).resolve().parents[1]


def comparison(predicted: float, actual: int) -> dict[str, float | int | None]:
    return {"predicted_bytes": predicted, "actual_bytes": actual,
            "error_pct": (predicted - actual) / actual * 100 if actual else None}


def file_sizes(folder: Path) -> tuple[int, int]:
    """Sample logical and allocated scratch bytes, tolerating disappearing stages."""
    logical = allocated = 0
    for path in folder.rglob("*"):
        try:
            if path.is_file():
                info = path.stat()
                logical += info.st_size
                allocated += info.st_blocks * 512
        except FileNotFoundError:
            pass
    return logical, allocated


def worker(scenario: str, rows: int, output: Path) -> dict[str, Any]:
    from test_data_agent import generation, profiling
    from test_data_agent.io import workflows
    from test_data_agent.io.artifacts import dataset_spec_fingerprint
    from test_data_agent.io.capacity import estimate_dataset_capacity
    from test_data_agent.io.readers import load_dataset_spec
    from test_data_agent.rules.business_config import embed_configured_business_rules

    measured: dict[str, Any] = {}
    original = workflows.generate_dataset_bundle

    def forecast_and_generate(spec: Any, **kwargs: Any) -> Any:
        started = time.perf_counter()
        prepared = workflows._prepare_dataset_generation(
            spec, output_format=kwargs.get("output_format"), seed=kwargs.get("seed"),
            count=kwargs.get("count"), mode=kwargs.get("mode"),
            invalid_ratio=kwargs.get("invalid_ratio"),
            has_business_rules_applier=kwargs.get("business_rules_applier") is not None,
            has_source_folder=False, streaming=kwargs.get("streaming"),
        )
        embed_configured_business_rules(prepared.spec, kwargs.get("business_rules_applier"))
        forecast = estimate_dataset_capacity(prepared.spec, calibrate=False)
        measured["forecast_seconds_outside_generation"] = time.perf_counter() - started
        measured["forecast"] = forecast.model_dump(mode="json")
        started = time.perf_counter()
        if scenario == "relational":
            phases = public.Phases()
            with public.instrument(phases):
                phases.last = time.perf_counter()
                result = original(spec, **kwargs)
                phases.tick()
            measured["stage_seconds"] = dict(phases.seconds)
        else:
            result = original(spec, **kwargs)
        measured["api_seconds"] = time.perf_counter() - started
        return result

    def timed(original: Any, name: str) -> Any:
        def call(*args: Any, **kwargs: Any) -> Any:
            started = time.perf_counter()
            result = original(*args, **kwargs)
            measured[name] = time.perf_counter() - started
            return result
        return call

    with patch.object(workflows, "generate_dataset_bundle", forecast_and_generate), \
            patch.object(profiling, "profile_example_folder", timed(profiling.profile_example_folder, "profiling_seconds")), \
            patch.object(generation, "infer_dataset_spec", timed(generation.infer_dataset_spec, "inference_seconds")):
        if scenario == "relational":
            result = relational.worker(rows, output)
        else:
            result = public.worker(rows, "streaming", output, workers=4,
                                               max_rows=capacity.MAX_ROWS)
            result.update(public.audit(output, rows, "streaming"))
    result.update(measured)
    if scenario == "independent":
        # The reused worker starts its timer before our forecast wrapper.
        # Exclude that observation from its setup phase as well as API latency.
        result["stage_seconds"]["setup_and_bookkeeping"] -= measured["forecast_seconds_outside_generation"]
    saved = load_dataset_spec(output / "dataset_spec.yaml")
    identity = dataset_spec_fingerprint(saved)
    manifest = json.loads((output / "generation_manifest.json").read_text())
    assert identity == manifest["spec_sha256"] == result["forecast"]["spec_sha256"]
    result["effective_spec_sha256"] = identity
    sizes = {p.name: p.stat().st_size for p in output.iterdir()}
    csv_sizes = {name: size for name, size in sizes.items() if name.endswith(".csv")}
    result.update(csv_file_bytes=csv_sizes, csv_bytes=sum(csv_sizes.values()),
                  output_bytes=sum(sizes.values()), control_file_bytes={
                      name: size for name, size in sizes.items() if name not in csv_sizes})
    actual_controls = result["output_bytes"] - result["csv_bytes"]
    forecast = result["forecast"]
    result["forecast_comparison"] = {
        "data": comparison(forecast["file_bytes"]["expected"], result["csv_bytes"]),
        "controls": comparison(forecast["control_artifact_bytes"]["expected"], actual_controls),
        "bundle": comparison(forecast["file_bytes"]["expected"] + forecast["control_artifact_bytes"]["expected"], result["output_bytes"]),
        "per_csv": {entity["entity"] + ".csv": comparison(entity["file_bytes"]["expected"], csv_sizes[entity["entity"] + ".csv"])
                    for entity in forecast["entities"]},
        "duration": {"model": None, "reason": forecast["duration_unknown_reason"]},
        "rss": {"model": None}, "scratch": {"model": None},
    }
    result["rows_per_second"] = sum(result.get("row_counts", {"fictional": rows}).values()) / result["api_seconds"]
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=("relational", "independent"), required=True)
    parser.add_argument("--rows", nargs="+", type=int, required=True)
    parser.add_argument("--repeats", type=int, default=3)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    maximum = 10000 if args.scenario == "relational" else capacity.MAX_ROWS
    if not __debug__ or not 1 <= args.repeats <= 3 or len(set(args.rows)) != len(args.rows) or any(not 1 <= n <= maximum for n in args.rows):
        parser.error("requires assertions, distinct admitted row counts and repeats 1..3")
    if args.worker:
        if len(args.rows) != 1:
            parser.error("worker requires one row count")
        print(json.dumps(worker(args.scenario, args.rows[0], args.output)))
        return 0
    if args.output.exists():
        parser.error("choose a new report path")
    from test_data_agent.io.path_policy import atomic_write_bytes

    caps = relational.CAPS if args.scenario == "relational" else capacity.CAPS
    timeout = 90 if args.scenario == "relational" else monitor.WORKER_SECONDS + 60
    sources = [*sorted((ROOT / "src/test_data_agent").rglob("*.py")),
               *sorted((ROOT / "scripts").glob("benchmark_*.py")), ROOT / "uv.lock",
               *sorted(relational.EXAMPLE.rglob("*.csv")),
               getattr(relational, "BENCHMARK_RULES", relational.EXAMPLE / "rules.yaml")]
    hashes = {str(p.relative_to(ROOT)): relational.digest(p) for p in sources}
    report: dict[str, Any] = {
        "completed": False, "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {"python": sys.version, "platform": platform.platform(),
                        "dependencies": {name: version(name) for name in ("agent-paranoid-android", "Faker", "pydantic", "PyYAML")}},
        "settings": {"scenario": args.scenario, "rows": args.rows, "repeats": args.repeats,
                     "caps": caps, "outer_seconds": timeout, "sample_seconds": monitor.SAMPLE_SECONDS,
                     "sampled_rss_stop_bytes": capacity.MAX_RSS,
                     "limitations": "sampled RSS/scratch can miss peaks; allocated bytes count file blocks, not directory or filesystem overhead; no duration/RSS/scratch forecast; independent workload has no profiling, FK or business rules"},
        "source_sha256": hashes, "runs": [],
    }

    def save() -> None:
        atomic_write_bytes(args.output, (json.dumps(report, indent=2) + "\n").encode())

    save()
    for rows in args.rows:
        for repeat in range(1, args.repeats + 1):
            run: dict[str, Any] = {"rows": rows, "repeat": repeat, "status": "failed"}
            scratch = None
            try:
                with tempfile.TemporaryDirectory(prefix="apa-resource-evidence-") as temporary:
                    scratch = Path(temporary).resolve()
                    started = time.monotonic()
                    process = subprocess.Popen([
                        sys.executable, str(Path(__file__).resolve()), "--worker", "--scenario", args.scenario,
                        "--rows", str(rows), "--output", str(scratch / "out"),
                    ], env={**os.environ, **caps}, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                        text=True, start_new_session=True)
                    peak_rss = peak_disk = peak_allocated = samples = 0
                    try:
                        while process.poll() is None:
                            if time.monotonic() - started > timeout:
                                raise TimeoutError("outer_deadline")
                            rss, _, _ = monitor.memory_sample(process.pid)
                            peak_rss = max(peak_rss, rss)
                            disk, allocated = file_sizes(scratch)
                            peak_disk, peak_allocated = max(peak_disk, disk), max(peak_allocated, allocated)
                            samples += 1
                            if rss > capacity.MAX_RSS:
                                raise MemoryError("sampled_rss_limit")
                            time.sleep(monitor.SAMPLE_SECONDS)
                        stdout, stderr = process.communicate(timeout=5)
                        run.update(returncode=process.returncode, stderr_present=bool(stderr))
                        if process.returncode:
                            raise RuntimeError("worker_failed")
                        run.update(json.loads(stdout))
                        disk, allocated = file_sizes(scratch)
                        run.update(sampled_peak_tree_rss_bytes=peak_rss,
                                   sampled_peak_scratch_bytes=max(peak_disk, disk),
                                   sampled_peak_allocated_scratch_bytes=max(peak_allocated, allocated),
                                   samples=samples, status="succeeded")
                    finally:
                        run.update(sampled_peak_tree_rss_bytes=peak_rss,
                                   sampled_peak_scratch_bytes=max(peak_disk, run.get("sampled_peak_scratch_bytes", 0)),
                                   sampled_peak_allocated_scratch_bytes=max(peak_allocated, run.get("sampled_peak_allocated_scratch_bytes", 0)),
                                   samples=samples)
                        monitor.stop_group(process)
            except Exception as error:
                run["error_type"] = type(error).__name__
            finally:
                run["scratch_removed"] = scratch is not None and not scratch.exists()
            report["runs"].append(run)
            save()
            print(json.dumps({key: run[key] for key in ("rows", "repeat", "status", "api_seconds", "error_type") if key in run}), flush=True)
    report["source_unchanged"] = hashes == {str(p.relative_to(ROOT)): relational.digest(p) for p in sources}
    report["repeat_identity"] = all(len({json.dumps([r["effective_spec_sha256"], r["csv_sha256"], r["csv_file_bytes"]], sort_keys=True)
        for r in report["runs"] if r["rows"] == rows and r["status"] == "succeeded"}) == 1 for rows in args.rows)
    report["completed"] = report["source_unchanged"] and report["repeat_identity"] and all(
        run["status"] == "succeeded" and run["scratch_removed"] for run in report["runs"])
    save()
    return 0 if report["completed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
