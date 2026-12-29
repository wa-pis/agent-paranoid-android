"""Bounded, fictional before/after provider projection probe; no transports."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import resource
import statistics
import subprocess
import sys
import time


def worker(case: str) -> dict:
    from test_data_agent.providers.category_privacy import _semantic_projection

    expression = "measure * 2 + 1" if case == "numeric" else " + ".join(["sum('measure')"] * 20)
    template = {"entities": [{"name": "items", "fields": [{"name": "measure", "distribution": {}}]}],
                "constraints": [{"type": "formula", "entity": "items", "expression": expression}]}
    elapsed = 0.0
    result = None
    for _ in range(1000):
        value = copy.deepcopy(template)
        started = time.perf_counter()
        _semantic_projection(value)
        elapsed += time.perf_counter() - started
        result = value
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return {"case": case, "calls": 1000, "projection_seconds": elapsed,
            "process_max_rss_bytes": rss if sys.platform == "darwin" else rss * 1024,
            "output_sha256": hashlib.sha256(json.dumps(result, sort_keys=True).encode()).hexdigest()}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reference", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--worker", choices=("numeric", "aggregates"), help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(worker(args.worker)))
        return
    if args.reference is None or args.candidate is None or args.output is None:
        parser.error("reference, candidate and a new output path are required")
    if args.output.exists():
        parser.error("choose a new output path")
    roots = {"baseline": str(args.reference.resolve()), "candidate": str(args.candidate.resolve())}
    modules = {label: Path(root) / "src/test_data_agent/providers/category_privacy.py"
               for label, root in roots.items()}
    hashes = {label: hashlib.sha256(path.read_bytes()).hexdigest() for label, path in modules.items()}
    runs = []
    for case in ("numeric", "aggregates"):
        for repeat in range(3):
            order = ("baseline", "candidate") if repeat % 2 == 0 else ("candidate", "baseline")
            for label in order:
                environment = os.environ.copy()
                environment["PYTHONPATH"] = str(Path(roots[label]) / "src")
                result = json.loads(subprocess.check_output([sys.executable, __file__, "--worker", case],
                                    env=environment, cwd=roots[label], text=True))
                result.update(snapshot=label, repeat=repeat + 1)
                runs.append(result)
    summaries = []
    for case in ("numeric", "aggregates"):
        selected = [run for run in runs if run["case"] == case]
        assert len({run["output_sha256"] for run in selected}) == 1
        before = [run["projection_seconds"] for run in selected if run["snapshot"] == "baseline"]
        after = [run["projection_seconds"] for run in selected if run["snapshot"] == "candidate"]
        summaries.append({"case": case, "baseline_median_seconds": statistics.median(before),
                          "candidate_median_seconds": statistics.median(after),
                          "median_change_percent": (statistics.median(after) / statistics.median(before) - 1) * 100,
                          "baseline_range": [min(before), max(before)], "candidate_range": [min(after), max(after)]})
    report = {"schema_version": 1, "scope": "projection only; setup, copy and transport excluded; fictional metadata",
              "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "module_sha256": hashes, "runs": runs, "summaries": summaries}
    assert hashes == {label: hashlib.sha256(path.read_bytes()).hexdigest() for label, path in modules.items()}
    destination = args.output
    with destination.open('x') as out:
        json.dump(report, out, indent=2)
        out.write('\n')
    print(json.dumps(summaries))


if __name__ == "__main__":
    main()
