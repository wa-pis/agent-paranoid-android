#!/usr/bin/env python3
"""Measure the historical fictional five-rule workflow without grouped order totals."""

from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import platform
import resource
import subprocess
import sys
import tempfile
import time
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/relational_csv"
BENCHMARK_RULES = EXAMPLE / "benchmark-rules.yaml"
CAPS = {"TEST_DATA_AGENT_MAX_GENERATION_COUNT": "10000",
        "TEST_DATA_AGENT_MAX_OUTPUT_BYTES": str(128 * 1024**2),
        "TEST_DATA_AGENT_MAX_GENERATION_SECONDS": "60"}


def digest(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def worker(rows: int, output: Path) -> dict[str, Any]:
    from test_data_agent.core.settings import OutputFormat
    from test_data_agent.generation import infer_dataset_spec
    from test_data_agent.io.artifacts import dataset_spec_fingerprint
    from test_data_agent.io.readers import load_dataset_rows, load_dataset_spec
    from test_data_agent.io.workflows import generate_dataset_bundle
    from test_data_agent.profiling import profile_example_folder
    from test_data_agent.rules import load_business_rules
    from test_data_agent.rules.business_config import make_business_rules_applier
    from test_data_agent.rules.validation import validate_business_rules
    from test_data_agent.validation import validate_dataset
    from test_data_agent.validation.values import normalize_dataset_values

    started = time.perf_counter()
    profile = profile_example_folder(EXAMPLE / "input", cache_dir=None)
    spec = infer_dataset_spec(profile, count=rows)
    rules = load_business_rules(BENCHMARK_RULES)
    prepared = time.perf_counter()
    result = generate_dataset_bundle(spec, output_folder=output, output_format=OutputFormat.CSV,
                                     seed=24680, business_rules_applier=make_business_rules_applier(rules))
    generated = time.perf_counter()
    assert result.validation.valid and result.synthetic and not result.source_rows_copied
    assert result.row_counts == {name: rows for name in ("customers", "orders", "order_items")}
    saved, errors = normalize_dataset_values(load_dataset_rows(output), spec)
    assert not errors
    assert validate_dataset(saved, spec).valid
    independent = validate_business_rules(saved, rules)
    assert independent.valid and independent.rule_fail_count == 0
    assert len(saved["customers"]) == len(saved["orders"]) == len(saved["order_items"]) == rows
    assert {r["customer_id"] for r in saved["orders"]} <= {r["customer_id"] for r in saved["customers"]}
    assert {r["order_id"] for r in saved["order_items"]} <= {r["order_id"] for r in saved["orders"]}
    broken = deepcopy(saved)
    broken["order_items"][0]["line_total"] = -1
    assert not validate_business_rules(broken, rules).valid
    manifest = json.loads((output / "generation_manifest.json").read_text())
    assert manifest["synthetic"] and not manifest["source_rows_copied"] and manifest["validation_valid"]
    assert manifest["row_counts"] == result.row_counts
    hashes = manifest["reproducibility"]["output_sha256"]
    assert {p.name for p in output.iterdir()} == {*hashes, "generation_manifest.json"}
    assert all(digest(output / name) == sha for name, sha in hashes.items())
    effective_spec_sha256 = manifest["spec_sha256"]
    assert dataset_spec_fingerprint(load_dataset_spec(output / "dataset_spec.yaml")) == effective_spec_sha256
    csv_file_bytes = {f"{name}.csv": (output / f"{name}.csv").stat().st_size for name in sorted(saved)}
    assert output.stat().st_mode & 0o777 == 0o700
    assert all(p.stat().st_mode & 0o777 == 0o600 for p in output.iterdir())
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {"preparation_seconds": prepared - started, "api_seconds": generated - prepared,
            "independent_audit_seconds": time.perf_counter() - generated,
            "peak_process_rss_bytes": peak if sys.platform == "darwin" else peak * 1024,
            "csv_sha256": {name: digest(output / f"{name}.csv") for name in saved},
            "effective_spec_sha256": effective_spec_sha256,
            "csv_file_bytes": csv_file_bytes, "csv_bytes": sum(csv_file_bytes.values()),
            "output_bytes": sum(p.stat().st_size for p in output.iterdir()),
            "row_counts": result.row_counts, "rule_count": independent.rule_count,
            "saved_rules_valid": True, "broken_formula_rejected": True,
            "manifest_and_permissions_valid": True}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, nargs="+", default=[1000, 10000])
    parser.add_argument("--repeats", type=int, default=2)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--worker", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if (not __debug__ or not 1 <= args.repeats <= 3
            or any(not 1 <= n <= 10000 for n in args.rows) or len(set(args.rows)) != len(args.rows)):
        parser.error("requires assertions, distinct rows 1..10000, repeats 1..3")
    if args.worker:
        if len(args.rows) != 1:
            parser.error("worker requires one row count")
        print(json.dumps(worker(args.rows[0], args.output)))
        return 0
    if args.output.exists():
        parser.error("choose a new report path")
    from test_data_agent.io.path_policy import atomic_write_bytes

    sources = [*sorted((ROOT / "src/test_data_agent").rglob("*.py")), Path(__file__).resolve(),
               *sorted((EXAMPLE / "input").glob("*.csv")), BENCHMARK_RULES]
    hashes = {str(p.relative_to(ROOT)): digest(p) for p in sources}
    report: dict[str, Any] = {
        "completed": False, "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "environment": {"python": sys.version, "platform": platform.platform(),
                        "dependencies": {name: version(name) for name in ("agent-paranoid-android", "Faker", "pydantic", "PyYAML")}},
        "settings": {"rows_per_entity": args.rows, "repeats": args.repeats, "seed": 24680,
                     "caps": CAPS, "outer_seconds": 90,
                     "rss_method": "single serial process high-water RSS, including preparation and independent audit; no child workers",
                     "limitations": "small fictional workload; no hard RSS cap; order totals not reconciled to item sums"},
        "source_sha256": hashes, "runs": [],
    }

    def save() -> None:
        atomic_write_bytes(args.output, (json.dumps(report, indent=2) + "\n").encode())

    save()
    for rows in args.rows:
        for repeat in range(args.repeats):
            run: dict[str, Any] = {"rows_per_entity": rows, "repeat": repeat + 1, "status": "failed"}
            scratch = None
            try:
                with tempfile.TemporaryDirectory(prefix="apa-relational-benchmark-") as temporary:
                    scratch = Path(temporary).resolve()
                    process = subprocess.run([
                        sys.executable, str(Path(__file__).resolve()), "--worker", "--rows", str(rows),
                        "--output", str(scratch / "out"),
                    ], env={**os.environ, **CAPS}, capture_output=True, text=True, timeout=90)
                    run.update(returncode=process.returncode, stderr_present=bool(process.stderr))
                    if process.returncode:
                        raise RuntimeError("relational_worker_failed")
                    run.update(json.loads(process.stdout))
                    assert scratch.stat().st_mode & 0o777 == 0o700
                    assert {p.name for p in scratch.iterdir()} == {"out"}
                    run["status"] = "succeeded"
            except Exception as error:
                run["error_type"] = type(error).__name__
            finally:
                run["scratch_removed"] = scratch is not None and not scratch.exists()
            report["runs"].append(run)
            save()
            print(json.dumps({key: run[key] for key in ("rows_per_entity", "repeat", "status", "api_seconds", "error_type") if key in run}), flush=True)
    report["source_unchanged"] = hashes == {str(p.relative_to(ROOT)): digest(p) for p in sources}
    repeat_fields = {"repeat_csv_identical": "csv_sha256",
                     "repeat_effective_spec_identical": "effective_spec_sha256",
                     "repeat_csv_bytes_identical": "csv_file_bytes"}
    for flag, field in repeat_fields.items():
        report[flag] = all(len({json.dumps(r[field], sort_keys=True)
            for r in report["runs"] if r["rows_per_entity"] == rows and r["status"] == "succeeded"}) == 1 for rows in args.rows)
    report["completed"] = (all(r["status"] == "succeeded" and r["scratch_removed"] for r in report["runs"])
                           and all(report[flag] for flag in repeat_fields) and report["source_unchanged"])
    save()
    return 0 if report["completed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
