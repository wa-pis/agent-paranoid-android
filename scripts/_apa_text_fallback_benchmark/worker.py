#!/usr/bin/env python3
"""Unexecuted finite worker; a separately reviewed controller owns admission.

One selected source context only. No warmup, calibration, retries, or verdict.
The six-worker order and FULL source/environment binding belong to the controller.
Both roots must be clean Git worktrees. Use bounded src-only sparse worktrees;
plain copies without .git do not satisfy binding or the 16 MiB scratch budget.
"""
from __future__ import annotations

import argparse
import contextlib
from datetime import date, datetime
import hashlib
import importlib
import io
import json
import os
from pathlib import Path
import resource
import signal
import stat
import subprocess
import sys
import time
import tracemalloc

HEADS = {"before": "ae7222a14d8bec8c1c47c5e45d508f7658834de4",
         "after": "7c5bc9c32fa6ca0beef0fae501246f9fdacecb53"}
MODULE_HASHES = {"before": "a8b62d69bba07f25e5813ffc527d12dca6261c9b915b749fc18ffbf1914eb4a8",
                 "after": "377b8855a8555f36ffabc3c092e40c2152dbb83659cad13702c67b5567bec80b"}
FIXTURE_SHA256 = "78a78ff7f49c9f5a0e494e3798001c46ba1ea23450de795b57316c66c158e37b"
MEMORY_CAP = 256 * 1024 * 1024
SCRATCH_CAP = 16 * 1024 * 1024
CALLS_PER_CASE = 256
CALL_CAP = 8208
WORKER_SECONDS = 15
COUNTS = {"semantic": 0, "timing": 0, "allocation": 0}


class Refusal(Exception):
    """An allowlisted technical refusal code only."""


def require(condition: bool, code: str) -> None:
    if not condition:
        raise Refusal(code)


def deadline(_signum: int, _frame: object) -> None:
    raise Refusal("WORKER_DEADLINE")


def regular_bytes(path: Path, limit: int) -> bytes:
    flags = os.O_RDONLY | os.O_NOFOLLOW
    descriptor = os.open(path, flags)
    with os.fdopen(descriptor, "rb") as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_size <= limit, "INPUT_FILE_BOUND")
        data = stream.read(limit + 1)
    require(len(data) <= limit, "INPUT_FILE_BOUND")
    return data


def git_read(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), *args], check=False, capture_output=True,
        timeout=2, env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"},
    )
    require(result.returncode == 0 and len(result.stdout) <= 8192, "SOURCE_GIT_CHECK")
    return result.stdout.decode("ascii").strip()


def bind_sources(args: argparse.Namespace) -> dict[str, Path]:
    roots = {"before": Path(args.before_source), "after": Path(args.after_source)}
    require(roots["before"].is_absolute() and roots["after"].is_absolute(), "SOURCE_ROOT")
    require(roots["before"].resolve() != roots["after"].resolve(), "SOURCE_ROOT")
    for variant, root in roots.items():
        require(root.is_dir() and not root.is_symlink(), "SOURCE_ROOT")
        require(getattr(args, variant + "_head") == HEADS[variant], "SOURCE_HEAD_ARGUMENT")
        require(getattr(args, variant + "_module_sha256") == MODULE_HASHES[variant], "SOURCE_HASH_ARGUMENT")
        require(git_read(root, "rev-parse", "HEAD") == HEADS[variant], "SOURCE_HEAD_CHANGED")
        require(git_read(root, "status", "--porcelain", "--untracked-files=all") == "", "SOURCE_DIRTY")
        data = regular_bytes(root / "src/test_data_agent/postgres_sql_export.py", 128 * 1024)
        require(hashlib.sha256(data).hexdigest() == MODULE_HASHES[variant], "SOURCE_MODULE_CHANGED")
    return roots


class QuietProductOutput(io.TextIOBase):
    def write(self, text: str) -> int:
        require(not text, "UNEXPECTED_PRODUCT_STDOUT")
        return 0


def decode_value(case: dict[str, object]) -> object:
    kind = case["value_kind"]
    value = case["value"]
    if kind == "date":
        return date.fromisoformat(value)
    if kind == "datetime":
        return datetime.fromisoformat(value)
    require(kind in {"int", "float", "bool", "str", "null"}, "FIXTURE_VALUE_KIND")
    return value


def invoke(function: object, error_type: type[Exception], value: object, field_type: object,
           phase: str) -> dict[str, str]:
    require(sum(COUNTS.values()) < CALL_CAP, "PRODUCT_CALL_CAP")
    COUNTS[phase] += 1
    try:
        result = function(value, field_type)
    except error_type as error:
        require(len(error.args) == 1 and isinstance(error.args[0], str), "PRODUCT_ERROR_SHAPE")
        return {"kind": "error", "class": "PostgresSqlExportError", "message": error.args[0]}
    except Exception:
        raise Refusal("UNEXPECTED_PRODUCT_EXCEPTION") from None
    require(isinstance(result, str) and len(result) <= 256, "PRODUCT_RETURN_SHAPE")
    return {"kind": "return", "value": result}


def run() -> dict[str, object]:
    require(sys.platform == "linux", "LINUX_REQUIRED")
    signal.signal(signal.SIGALRM, deadline)
    signal.setitimer(signal.ITIMER_REAL, WORKER_SECONDS)
    started_ns = time.perf_counter_ns()
    resource.setrlimit(resource.RLIMIT_AS, (MEMORY_CAP, MEMORY_CAP))
    resource.setrlimit(resource.RLIMIT_FSIZE, (SCRATCH_CAP, SCRATCH_CAP))
    resource.setrlimit(resource.RLIMIT_CPU, (WORKER_SECONDS, WORKER_SECONDS))
    sys.dont_write_bytecode = True
    parser = argparse.ArgumentParser(add_help=False, exit_on_error=False)
    for name in ("before-source", "after-source", "before-head", "after-head",
                 "before-module-sha256", "after-module-sha256", "fixture", "fixture-sha256"):
        parser.add_argument("--" + name, required=True)
    parser.add_argument("--variant", choices=("before", "after"), required=True)
    parser.add_argument("--repeat", type=int, choices=(1, 2, 3), required=True)
    args = parser.parse_args()
    roots = bind_sources(args)
    fixture_path = Path(args.fixture)
    require(fixture_path.is_absolute(), "FIXTURE_PATH")
    fixture_bytes = regular_bytes(fixture_path, 64 * 1024)
    require(args.fixture_sha256 == FIXTURE_SHA256, "FIXTURE_HASH_ARGUMENT")
    require(hashlib.sha256(fixture_bytes).hexdigest() == FIXTURE_SHA256, "FIXTURE_CHANGED")
    fixture = json.loads(fixture_bytes)
    cases = fixture["cases"]
    require(fixture["seed"] == 7 and len(cases) == 16, "FIXTURE_COHORT")
    require([sum(c["category"] == category for c in cases)
             for category in ("native", "text", "invalid", "none")] == [5, 5, 5, 1], "FIXTURE_COHORT")
    require(not any(name == "test_data_agent" or name.startswith("test_data_agent.")
                    for name in sys.modules), "PRODUCT_ALREADY_IMPORTED")
    selected_src = (roots[args.variant] / "src").resolve()
    sys.path.insert(0, str(selected_src))
    measurements = []
    semantic_outputs = []
    with contextlib.redirect_stdout(QuietProductOutput()):
        module = importlib.import_module("test_data_agent.postgres_sql_export")
        for name, imported in tuple(sys.modules.items()):
            if name == "test_data_agent" or name.startswith("test_data_agent."):
                origin = getattr(imported, "__file__", None)
                require(origin is not None and Path(origin).resolve().is_relative_to(selected_src),
                        "PRODUCT_IMPORT_ORIGIN")
        function = module.postgres_literal
        error_type = module.PostgresSqlExportError
        prepared = [(case, decode_value(case), module.FieldType(case["field_type"])) for case in cases]
        for case, value, field_type in prepared:
            outcome = invoke(function, error_type, value, field_type, "semantic")
            require(outcome == case["expected"], "SEMANTIC_MISMATCH")
            semantic_outputs.append({"case_id": case["id"], "outcome": outcome})
        for phase in ("timing", "allocation"):
            for index, (case, value, field_type) in enumerate(prepared):
                require(sum(COUNTS.values()) + CALLS_PER_CASE <= CALL_CAP, "PRODUCT_CALL_CAP")
                # Reservation is outside measurement. It becomes exact only after
                # the batch completes; refusal output labels it an upper bound.
                COUNTS[phase] += CALLS_PER_CASE
                if phase == "allocation":
                    tracemalloc.start(1)
                    baseline, _ = tracemalloc.get_traced_memory()
                    tracemalloc.reset_peak()
                expected_error = case["expected"]["kind"] == "error"
                last_error = None
                unexpected_return = False
                if expected_error:
                    phase_start = time.perf_counter_ns()
                    for _ in range(CALLS_PER_CASE):
                        try:
                            result = function(value, field_type)
                        except error_type as error:
                            last_error = error
                        else:
                            unexpected_return = True
                    elapsed = time.perf_counter_ns() - phase_start
                else:
                    phase_start = time.perf_counter_ns()
                    for _ in range(CALLS_PER_CASE):
                        result = function(value, field_type)
                    elapsed = time.perf_counter_ns() - phase_start
                if phase == "allocation":
                    current, peak = tracemalloc.get_traced_memory()
                    tracemalloc.stop()
                    require(peak <= MEMORY_CAP, "TRACEMALLOC_CAP")
                if expected_error:
                    require(not unexpected_return and last_error is not None, "BATCH_ERROR_EXPECTED")
                    require(last_error.args == (case["expected"]["message"],), "BATCH_ERROR_MISMATCH")
                else:
                    require(result == case["expected"]["value"], "BATCH_RETURN_MISMATCH")
                if phase == "timing":
                    measurements.append({"case_id": case["id"], "category": case["category"],
                                         "timing_calls": CALLS_PER_CASE, "timing_elapsed_ns": elapsed,
                                         "ns_per_call": elapsed / CALLS_PER_CASE})
                else:
                    measurements[index].update({"allocation_calls": CALLS_PER_CASE,
                                                "allocation_elapsed_ns": elapsed,
                                                "traced_baseline_bytes": baseline,
                                                "traced_current_bytes": current,
                                                "traced_peak_bytes": peak,
                                                "traced_peak_increment_bytes": max(0, peak - baseline)})
    require(COUNTS == {"semantic": 16, "timing": 4096, "allocation": 4096}, "CALL_COUNTS")
    rss_bytes = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    require(rss_bytes <= MEMORY_CAP, "RSS_CAP")
    # Revalidate metadata without importing or calling the product again.
    bind_sources(args)
    require(regular_bytes(fixture_path, 64 * 1024) == fixture_bytes, "FIXTURE_CHANGED")
    elapsed_ns = time.perf_counter_ns() - started_ns
    require(elapsed_ns <= WORKER_SECONDS * 1_000_000_000, "WORKER_DEADLINE")
    digest_payload = {"semantic_outputs": semantic_outputs, "counts": COUNTS,
                      "timing_last_outcomes_match": True, "allocation_last_outcomes_match": True}
    output_digest = hashlib.sha256(json.dumps(digest_payload, sort_keys=True,
                                              separators=(",", ":")).encode()).hexdigest()
    return {"schema_version": 1, "state": "FINITE_WORKER_COMPLETED_NO_PERFORMANCE_VERDICT",
            "variant": args.variant, "repeat": args.repeat, "source_head": HEADS[args.variant],
            "module_sha256": MODULE_HASHES[args.variant], "fixture_sha256": FIXTURE_SHA256,
            "seed": 7, "case_count": 16, "counts": COUNTS,
            "counts_semantics": "EXACT_COMPLETED_CALLS", "total_product_calls": sum(COUNTS.values()),
            "measurements": measurements, "output_digest_sha256": output_digest,
            "elapsed_ns_including_imports": elapsed_ns, "max_rss_bytes": rss_bytes,
            "worker_memory_cap_bytes": MEMORY_CAP, "worker_deadline_seconds": WORKER_SECONDS,
            "worker_scratch_writes_bytes": 0, "scratch_cap_bytes": SCRATCH_CAP,
            "no_warmup_calibration_or_retries": True, "performance_verdict": "NOT_EVALUATED",
            "rss_continuous_monitoring_required_from_controller": True}


def main() -> int:
    try:
        result = run()
        encoded = json.dumps(result, sort_keys=True, separators=(",", ":"))
        require(len(encoded.encode()) <= 64 * 1024, "OUTPUT_BOUND")
        print(encoded, flush=True)
        return 0
    except BaseException as error:
        code = str(error) if isinstance(error, Refusal) else "WORKER_REFUSED"
        signal.setitimer(signal.ITIMER_REAL, 0)
        print(json.dumps({"schema_version": 1, "state": "FINITE_WORKER_REFUSED",
                          "code": code, "counts": COUNTS,
                          "counts_semantics": "SEMANTIC_ATTEMPTS_PLUS_BATCH_RESERVATION_UPPER_BOUNDS",
                          "performance_verdict": "NOT_EVALUATED"}, sort_keys=True), flush=True)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
