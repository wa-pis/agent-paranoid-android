#!/usr/bin/env python3
"""Compare a revised metadata forecast with immutable fictional benchmark reports."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys
from typing import Any

from test_data_agent.adapters.parallel_generation import ParallelGenerationPolicy
from test_data_agent.core.settings import OutputFormat
from test_data_agent.generation import infer_dataset_spec
from test_data_agent.io.artifacts import dataset_spec_fingerprint
from test_data_agent.io.capacity import estimate_dataset_capacity
from test_data_agent.io.workflows import _prepare_dataset_generation
from test_data_agent.profiling import profile_example_folder
from test_data_agent.rules import load_business_rules
from test_data_agent.rules.business_config import embed_configured_business_rules, make_business_rules_applier

sys.path.insert(0, str(Path(__file__).resolve().parent))
from benchmark_parallel_generation import fictional_spec  # noqa: E402
import benchmark_relational_csv as relational  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--relational", type=Path, required=True)
    parser.add_argument("--independent", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("choose a fresh comparison path")
    report: dict[str, Any] = {"error_formula": "(predicted - actual) / actual * 100", "new_generation": False,
                    "method": "same-input metadata reconstruction with exact measured effective-spec identity", "reports": [], "cases": []}
    for path in (args.relational, args.independent):
        raw = path.read_bytes()
        measured = json.loads(raw)
        if measured.get("completed") is not True:
            raise ValueError("requires completed benchmark evidence")
        report["reports"].append({"name": path.name, "sha256": hashlib.sha256(raw).hexdigest()})
        scenario = measured["settings"]["scenario"]
        for rows in measured["settings"]["rows"]:
            sample = next(run for run in measured["runs"] if run["rows"] == rows)
            if scenario == "relational":
                example = ROOT / "examples/relational_csv"
                data = infer_dataset_spec(profile_example_folder(example / "input", cache_dir=None), count=rows)
                callback = make_business_rules_applier(load_business_rules(
                    getattr(relational, "BENCHMARK_RULES", example / "rules.yaml")))
            else:
                data, callback = fictional_spec(rows), None
            prepared = _prepare_dataset_generation(data, output_format=OutputFormat.CSV,
                seed=24680 if scenario == "relational" else 42, count=None, mode=None,
                invalid_ratio=None, has_business_rules_applier=callback is not None,
                has_source_folder=False, streaming=(ParallelGenerationPolicy(workers=4, max_rows=1_000_000,
                    max_cells=25_000_000) if scenario == "independent" else None))
            embed_configured_business_rules(prepared.spec, callback)
            identity = dataset_spec_fingerprint(prepared.spec)
            if identity != sample["effective_spec_sha256"]:
                raise ValueError("reconstructed spec does not match measured identity")
            forecast = estimate_dataset_capacity(prepared.spec, calibrate=False)
            old = sample["forecast_comparison"]
            data_error = (forecast.file_bytes.expected - sample["csv_bytes"]) / sample["csv_bytes"] * 100
            bundle_error = (forecast.file_bytes.expected + forecast.control_artifact_bytes.expected - sample["output_bytes"]) / sample["output_bytes"] * 100
            report["cases"].append({"scenario": scenario, "rows": rows, "effective_spec_sha256": identity,
                "old_data_error_pct": old["data"]["error_pct"], "new_data_error_pct": data_error,
                "old_bundle_error_pct": old["bundle"]["error_pct"], "new_bundle_error_pct": bundle_error,
                "control_error_pct_unchanged": old["controls"]["error_pct"],
                "new_forecast": forecast.model_dump(mode="json")})
    from test_data_agent.io.path_policy import atomic_write_bytes
    report["revised_source_sha256"] = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (ROOT / "src/test_data_agent/generation/capacity.py",
                     ROOT / "src/test_data_agent/io/capacity_calibration.py", Path(__file__).resolve())}
    atomic_write_bytes(args.output, (json.dumps(report, indent=2) + "\n").encode())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
