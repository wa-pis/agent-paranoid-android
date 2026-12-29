#!/usr/bin/env python3
"""Measure auxiliary memory for deterministic fictional one-to-one validation.

Run the same script with PYTHONPATH pointing at each source snapshot. Run at
least three fresh processes per scenario. Rows are prepared before timing and
tracing; the RSS high-water mark includes setup and both validation calls.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import resource
import sys
import time
import tracemalloc

from test_data_agent.core.dataset import DatasetSpec
import test_data_agent.validation.relationship_validator as module
from test_data_agent.validation.relationship_validator import validate_relationships


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=100_000)
    parser.add_argument("--scenario", choices=("distinct", "duplicates"), required=True)
    args = parser.parse_args()
    if not 1 <= args.rows <= 100_000:
        parser.error("rows must be in 1..100000")
    count = args.rows
    keys = count if args.scenario == "distinct" else min(count, 1000)
    rows = {"parents": [{"id": index} for index in range(keys)],
            "children": [{"parent_id": index % keys} for index in range(count)]}
    spec = DatasetSpec.model_validate({"entities": [
        {"name": "parents", "row_count": keys, "fields": [{"name": "id", "data_type": "integer"}]},
        {"name": "children", "row_count": count, "fields": [{"name": "parent_id", "data_type": "integer"}]},
    ], "relationships": [{"parent_entity": "parents", "parent_field": "id",
        "child_entity": "children", "child_field": "parent_id", "confidence": 1,
        "relationship_type": "one_to_one"}]})
    started = time.perf_counter()
    errors = validate_relationships(rows, spec)
    elapsed = time.perf_counter() - started
    if len(errors) != count - keys:
        raise RuntimeError("unexpected fictional cardinality report")
    errors_hash = hashlib.sha256(json.dumps(errors).encode()).hexdigest()
    del errors
    tracemalloc.start()
    errors = validate_relationships(rows, spec)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    if len(errors) != count - keys:
        raise RuntimeError("unexpected fictional cardinality report")
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    print(json.dumps({
        "rows": count, "scenario": args.scenario, "seconds_without_tracing": elapsed,
        "auxiliary_tracemalloc_peak_bytes": peak,
        "peak_process_rss_bytes": rss if sys.platform == "darwin" else rss * 1024,
        "error_count": len(errors), "errors_sha256": errors_hash,
        "module_sha256": hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest(),
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
