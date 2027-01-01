"""One fixed, fictional six-worker context measurement; never a release verdict."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import platform
import re
import selectors
import signal
import stat
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
CHECKOUT = HERE.parents[1]
BASE = "11d892b7eac7e4b38c219a2366a6bf39ede7fd6e"
PARENT = "f86fa64af3b41b0a028b78452dc634c2244e8bf4"
BRANCH = "refs/heads/codex/apa-text-fallback-benchmark-7c5"
FILES = {".github/workflows/apa-text-fallback-benchmark.yml", *(
    "scripts/_apa_text_fallback_benchmark/" + name for name in
    ("controller.py", "worker.py", "fixture.json", "plan.json", "environment-identity.json"))}
CAP = 16 * 1024 * 1024
MEMORY = 256 * 1024 * 1024
OWN = None
OWNED_ROOT = None
METADATA_ROOTS = []
START = time.monotonic()
DEADLINE = START + 180
HZ = os.sysconf("SC_CLK_TCK")
PREVIOUS = None
ANCESTORS = {}
OBSERVATIONS = {"samples": 0, "selected": [], "pre_worker_admissions": []}
RESULT = {"schema_version": 1, "state": "CONSUMED_INCOMPLETE", "plan_consumed": True,
          "workers": [], "started_workers": [], "performance_verdict": "NOT_EVALUATED", "cleanup": []}
# The gate blocks the fresh session before worker execution, until identity registration.
BOOTSTRAP = "import os,sys,signal; f=int(sys.argv[1]); b=os.read(f,1); os.close(f); b==b'1' or sys.exit(2); signal.pthread_sigmask(signal.SIG_UNBLOCK,{signal.SIGINT,signal.SIGTERM}); os.execv(sys.executable,[sys.executable,'-I','-B',*sys.argv[2:]])"
PS_BOOTSTRAP = "import os,sys; f=int(sys.argv[1]); b=os.read(f,1); os.close(f); b==b'1' or sys.exit(2); os.execv('/usr/bin/ps',['ps','-eo','pid=,ppid=,pgid=,pcpu=,rss=,comm='])"


class Refusal(Exception):
    pass


def require(value, code):
    if not value:
        raise Refusal(code)


def cancel(_signum, _frame):
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    raise Refusal("CANCELLED")


def bounded(path, cap):
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(descriptor, "rb") as stream:
        info = os.fstat(stream.fileno())
        require(stat.S_ISREG(info.st_mode) and info.st_size <= cap, "REGULAR_INPUT_BOUND")
        data = stream.read(cap + 1)
    require(len(data) <= cap, "INPUT_BOUND")
    return data


def digest(path, cap=4 * 1024 * 1024):
    return hashlib.sha256(bounded(path, cap)).hexdigest()


def decode_json(data):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "DUPLICATE_JSON_KEY")
            result[key] = value
        return result
    def invalid_constant(_value):
        raise Refusal("NONFINITE_JSON")
    return json.loads(data, object_pairs_hook=pairs, parse_constant=invalid_constant)


def json_read(path, cap=65536):
    return decode_json(bounded(path, cap))


def command(args, cwd=CHECKOUT):
    require(time.monotonic() < DEADLINE, "PARENT_DEADLINE")
    completed = subprocess.run(args, cwd=cwd, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, timeout=3,
                               env={**os.environ, "GIT_OPTIONAL_LOCKS": "0"})
    require(completed.returncode == 0 and len(completed.stdout) <= 262144, "METADATA_COMMAND")
    return completed.stdout.decode("utf-8").strip()


def git(*args, root=CHECKOUT):
    return command(["git", "-C", str(root), *args])


def parse_proc_stat(pid, data):
    tail = data[data.rindex(")") + 2:].split()
    return {"pid": pid, "ppid": int(tail[1]), "pgid": int(tail[2]), "session": int(tail[3]),
            "ticks": int(tail[11]) + int(tail[12]), "start": int(tail[19])}


def proc_info(pid):
    return parse_proc_stat(pid, bounded(Path("/proc") / str(pid) / "stat", 4096).decode())


def initialize_ancestors():
    current = os.getpid()
    while current > 0:
        require(current not in ANCESTORS, "ANCESTOR_CYCLE")
        info = proc_info(current)
        ANCESTORS[current] = info["start"]
        current = info["ppid"]


def is_ours(info, table):
    if OWN is not None and info["pgid"] == OWN["pid"]:
        require(info["session"] == OWN["pid"] and info["start"] >= OWN["start"], "OWN_GROUP_IDENTITY")
        leader = table.get(OWN["pid"])
        if leader is not None:
            require(leader["start"] == OWN["start"] and leader["session"] == OWN["pid"], "OWN_LEADER_REUSED")
        else:
            require(OWN["members"].get(info["pid"]) == info["start"], "ORPHAN_IDENTITY_UNPROVEN")
        OWN["members"][info["pid"]] = info["start"]
        return True
    if ANCESTORS.get(info["pid"]) == info["start"]:
        return True
    current = info
    for _ in range(64):
        if current["pid"] == os.getpid() and current["start"] == ANCESTORS[os.getpid()]:
            return True
        parent = table.get(current["ppid"])
        if parent is None or parent["start"] > current["start"]:
            return False
        current = parent
    raise Refusal("PROCESS_ANCESTRY_AMBIGUOUS")


def ps_snapshot():
    read_gate, write_gate = os.pipe()
    process = None
    try:
        process = subprocess.Popen([sys.executable, "-I", "-B", "-c", PS_BOOTSTRAP, str(read_gate)],
                                   stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, pass_fds=(read_gate,))
        identity = proc_info(process.pid)
        require(identity["ppid"] == os.getpid(), "PS_CHILD_IDENTITY")
        os.write(write_gate, b"1")
        os.close(write_gate)
        write_gate = None
        output, _ = process.communicate(timeout=0.2)
        require(process.returncode == 0 and len(output) <= 262144, "PS_SNAPSHOT_BOUND")
        return output.decode("utf-8").strip(), identity
    finally:
        os.close(read_gate)
        if write_gate is not None:
            os.close(write_gate)
        if process is not None and process.poll() is None:
            process.kill()  # Only this exact unreaped Popen metadata child.
            process.wait(timeout=0.2)


def snapshot():
    global PREVIOUS
    started = time.monotonic()
    # ps reports bounded lifetime CPU; /proc provides interval ticks and reuse identity.
    raw, ps_identity = ps_snapshot()
    rows = raw.splitlines()
    require(len(rows) <= 2048, "PROCESS_COUNT_BOUND")
    table = {}
    for row in rows:
        parts = row.split(None, 5)
        require(len(parts) == 6, "PROCESS_METADATA_SHAPE")
        pid, ppid, pgid = map(int, parts[:3])
        # Exempt only the exact gated metadata child whose starttime was captured
        # before exec; no other direct child receives a blanket exemption.
        if pid == ps_identity["pid"]:
            require((ppid, pgid) == (ps_identity["ppid"], ps_identity["pgid"]), "PS_SNAPSHOT_IDENTITY")
            continue
        try:
            info = proc_info(pid)
        except FileNotFoundError:
            raise Refusal("PROCESS_SNAPSHOT_RACE") from None
        require((info["ppid"], info["pgid"]) == (ppid, pgid), "PROCESS_METADATA_RACE")
        info.update(cpu=float(parts[3]), rss=int(parts[4]) * 1024, comm=parts[5])
        require(math.isfinite(info["cpu"]) and info["cpu"] >= 0 and info["rss"] >= 0,
                "PROCESS_NUMERIC_METADATA")
        table[pid] = info
    now = time.monotonic()
    require(now - started <= 0.25, "RESOURCE_SAMPLE_LATE")
    selected = []
    for pid, info in table.items():
        if is_ours(info, table):
            continue
        cpu = info["cpu"]
        if PREVIOUS is not None:
            previous_time, previous = PREVIOUS
            old = previous.get(pid)
            require(old is not None and old["start"] == info["start"], "PROCESS_IDENTITY_CHANGED")
            elapsed = now - previous_time
            require(elapsed > 0 and info["ticks"] >= old["ticks"], "PROCESS_TICK_METADATA")
            cpu = max(cpu, (info["ticks"] - old["ticks"]) * 100 / HZ / elapsed)
        worklike = re.search(r"python|pytest|uv|ruff|mypy|coverage|git|gcc|clang|cmake|cargo|rustc|node|java|docker|build", info["comm"], re.I)
        if (worklike and (cpu >= 5 or info["rss"] >= MEMORY)) or (not worklike and cpu >= 25):
            selected.append({"pid": pid, "ppid": info["ppid"], "pgid": info["pgid"],
                             "cpu_percent": round(cpu, 3), "rss_bytes": info["rss"]})
    PREVIOUS = (now, table)
    OBSERVATIONS["samples"] += 1
    if selected:
        OBSERVATIONS["selected"] = selected[:8]
        raise Refusal("RESOURCE_CONTAMINATION_OBSERVED")
    if OWN is not None:
        group = [info for info in table.values() if info["pgid"] == OWN["pid"]]
        for info in group:
            require(info["session"] == OWN["pid"] and info["start"] >= OWN["start"], "OWN_GROUP_IDENTITY")
            OWN["members"][info["pid"]] = info["start"]
        require(sum(info["rss"] for info in group) <= MEMORY, "OWN_GROUP_RSS_CAP")
    return now


def scratch_check():
    logical = allocated = entries = 0
    roots = [OWNED_ROOT, *METADATA_ROOTS]
    for root in roots:
        require(root is not None and root.is_dir() and not root.is_symlink(), "SCRATCH_ROOT")
        for path in [root, *root.rglob("*")]:
            info = path.lstat()
            require(not stat.S_ISLNK(info.st_mode), "SCRATCH_SYMLINK")
            require(stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode), "SCRATCH_SPECIAL_FILE")
            entries += 1
            logical += info.st_size
            allocated += info.st_blocks * 512
            require(entries <= 4096 and logical <= CAP and allocated <= CAP, "SCRATCH_CAP")
    return {"logical_bytes": logical, "allocated_bytes": allocated, "entries": entries}


def distribution_maps(pairs):
    raw, canonical, aliases = {}, {}, {}
    for name, version in pairs:
        require(isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9_.-]{1,128}", name), "DISTRIBUTION_NAME")
        require(isinstance(version, str) and re.fullmatch(r"[A-Za-z0-9_.+!-]{1,128}", version), "DISTRIBUTION_VERSION")
        normalized = re.sub(r"[-_.]+", "-", name).lower()
        require(name not in raw and normalized not in canonical, "DISTRIBUTION_COLLISION")
        raw[name], canonical[normalized], aliases[name] = version, version, normalized
        require(len(raw) <= 500, "DISTRIBUTION_COUNT")
    return raw, canonical, aliases


def environment(expected):
    actual_python = {"version": list(sys.version_info[:3]), "releaselevel": sys.version_info.releaselevel,
                     "serial": sys.version_info.serial, "implementation": sys.implementation.name,
                     "platform": sys.platform, "machine": platform.machine(),
                     "binary_sha256": digest(Path(sys.executable).resolve(), 128 * 1024 * 1024)}
    require(actual_python == expected["python"], "PYTHON_IDENTITY_CHANGED")
    raw, canonical, aliases = distribution_maps(
        (distribution.metadata["Name"], distribution.version)
        for distribution in importlib.metadata.distributions())
    require(raw == expected["raw_name_versions"] and canonical == expected["canonical_name_versions"]
            and aliases == expected["raw_to_canonical"] and len(raw) == expected["distribution_count"],
            "LOCKED_ENVIRONMENT_CHANGED")
    require(digest(CHECKOUT / "uv.lock") == expected["uv_lock_sha256"] and
            digest(CHECKOUT / "pyproject.toml") == expected["pyproject_sha256"], "LOCK_CONFIG_CHANGED")


def source_inventory(root, expected):
    require(git("rev-parse", "HEAD", root=root) == expected["head"], "SOURCE_HEAD_CHANGED")
    require(git("status", "--porcelain", "--untracked-files=all", root=root) == "", "SOURCE_DIRTY")
    require(git("rev-parse", "HEAD:src", root=root) == expected["full_src_tree_git_oid"], "SOURCE_TREE_CHANGED")
    names = sorted(git("ls-tree", "-r", "--name-only", "HEAD", "--", "src", root=root).splitlines())
    actual = sorted(path.relative_to(root).as_posix() for path in (root / "src").rglob("*") if path.is_file() or path.is_symlink())
    require(names == actual and len(names) == expected["full_src_files"], "SOURCE_INVENTORY_CHANGED")
    total, checksum = 0, hashlib.sha256()
    for name in names:
        encoded = name.encode()
        data = bounded(root / name, 4 * 1024 * 1024)
        total += len(data)
        checksum.update(len(encoded).to_bytes(8, "big") + encoded + hashlib.sha256(data).digest())
    require(total == expected["full_src_bytes"] and checksum.hexdigest() == expected["full_src_sha256"], "SOURCE_BYTES_CHANGED")


def group_members(until):
    require(OWN is not None, "OWN_GROUP_MISSING")
    OWN["process"].poll()  # Reap our leader so a zombie cannot prolong cleanup.
    members = []
    count = 0
    for path in Path("/proc").iterdir():
        count += 1
        require(count <= 4096 and time.monotonic() < until, "GROUP_SCAN_BOUND")
        if not path.name.isdigit():
            continue
        try:
            info = proc_info(int(path.name))
        except FileNotFoundError:
            continue
        if info["pgid"] == OWN["pid"]:
            members.append(info)
    leader = next((info for info in members if info["pid"] == OWN["pid"]), None)
    if leader is not None:
        require(leader["start"] == OWN["start"] and leader["session"] == OWN["pid"], "OWN_LEADER_REUSED")
    for info in members:
        require(info["session"] == OWN["pid"] and info["start"] >= OWN["start"], "OWN_GROUP_IDENTITY")
        if leader is None:
            require(OWN["members"].get(info["pid"]) == info["start"], "ORPHAN_IDENTITY_UNPROVEN")
        OWN["members"][info["pid"]] = info["start"]
    require(time.monotonic() < until, "GROUP_SCAN_DEADLINE")
    return members


def stop_owned():
    global OWN
    if OWN is None:
        return
    started = OWN.setdefault("cleanup_started", time.monotonic())
    until = OWN.setdefault("cleanup_deadline", started + 5)
    require(time.monotonic() < until, "OWN_GROUP_CLEANUP_DEADLINE")
    members = group_members(until)
    if members:
        os.killpg(OWN["pid"], signal.SIGTERM)
    while group_members(until) and time.monotonic() - started < 1:
        time.sleep(0.05)
    if group_members(until):
        os.killpg(OWN["pid"], signal.SIGKILL)
    while group_members(until):
        require(time.monotonic() < until, "OWN_GROUP_CLEANUP_FAILED")
        time.sleep(0.05)
    remaining = until - time.monotonic()
    require(remaining > 0, "OWN_GROUP_CLEANUP_DEADLINE")
    OWN["process"].wait(timeout=remaining)
    require(time.monotonic() <= until, "OWN_GROUP_CLEANUP_DEADLINE")
    RESULT["cleanup"].append({"group_gone": True, "seconds": time.monotonic() - started})
    OWN = None


def validate_worker(data, variant, repeat, plan):
    allowed = {"schema_version", "state", "variant", "repeat", "source_head", "module_sha256", "fixture_sha256", "seed", "case_count", "counts", "counts_semantics", "total_product_calls", "measurements", "output_digest_sha256", "elapsed_ns_including_imports", "max_rss_bytes", "worker_memory_cap_bytes", "worker_deadline_seconds", "worker_scratch_writes_bytes", "scratch_cap_bytes", "no_warmup_calibration_or_retries", "performance_verdict", "rss_continuous_monitoring_required_from_controller"}
    require(set(data) == allowed and data["state"] == "FINITE_WORKER_COMPLETED_NO_PERFORMANCE_VERDICT", "WORKER_INCOMPLETE")
    require(data["variant"] == variant and data["repeat"] == repeat and data["source_head"] == plan["sources"][variant]["head"], "WORKER_BINDING")
    require(data["module_sha256"] == plan["module_sha256"][variant] and data["fixture_sha256"] == plan["fixture_sha256"], "WORKER_HASH_BINDING")
    require(data["counts"] == {"semantic": 16, "timing": 4096, "allocation": 4096} and data["total_product_calls"] == 8208 and data["counts_semantics"] == "EXACT_COMPLETED_CALLS", "WORKER_COUNTS")
    require(data["case_count"] == 16 and data["seed"] == 7 and data["performance_verdict"] == "NOT_EVALUATED", "WORKER_SCOPE")
    require(re.fullmatch(r"[0-9a-f]{64}", data["output_digest_sha256"]) is not None, "WORKER_OUTPUT_DIGEST")
    require(type(data["schema_version"]) is int and data["schema_version"] == 1 and type(data["repeat"]) is int, "WORKER_INTEGER_FIELDS")
    for key, upper in (("max_rss_bytes", MEMORY), ("elapsed_ns_including_imports", 15_000_000_000)):
        require(type(data[key]) is int and 0 < data[key] <= upper, "WORKER_LIMITS")
    require(data["worker_memory_cap_bytes"] == MEMORY and data["worker_deadline_seconds"] == 15
            and data["scratch_cap_bytes"] == CAP and type(data["worker_scratch_writes_bytes"]) is int
            and data["worker_scratch_writes_bytes"] == 0, "WORKER_REPORTED_CAPS")
    require(data["no_warmup_calibration_or_retries"] is True
            and data["rss_continuous_monitoring_required_from_controller"] is True, "WORKER_SCOPE_FLAGS")
    cases = json_read(HERE / "fixture.json")["cases"]
    require(isinstance(data["measurements"], list) and len(data["measurements"]) == len(cases) == 16, "WORKER_CASE_COUNT")
    keys = {"case_id", "category", "timing_calls", "timing_elapsed_ns", "ns_per_call", "allocation_calls",
            "allocation_elapsed_ns", "traced_baseline_bytes", "traced_current_bytes", "traced_peak_bytes",
            "traced_peak_increment_bytes"}
    for item, case in zip(data["measurements"], cases, strict=True):
        require(isinstance(item, dict) and set(item) == keys, "WORKER_CASE_FIELDS")
        require(item["case_id"] == case["id"] and item["category"] == case["category"], "WORKER_CASE_BINDING")
        require(type(item["timing_calls"]) is int and type(item["allocation_calls"]) is int
                and item["timing_calls"] == item["allocation_calls"] == 256, "WORKER_CASE_COUNTS")
        require(all(type(item[key]) in {int, float} and math.isfinite(item[key]) and item[key] >= 0
                    for key in keys - {"case_id", "category"}), "WORKER_NUMERIC_RESULT")
        require(type(item["timing_elapsed_ns"]) is int and 0 < item["timing_elapsed_ns"] <= 15_000_000_000
                and item["ns_per_call"] == item["timing_elapsed_ns"] / 256, "WORKER_TIMING_BINDING")
        require(type(item["allocation_elapsed_ns"]) is int and 0 <= item["allocation_elapsed_ns"] <= 15_000_000_000,
                "WORKER_ALLOCATION_ELAPSED")
        baseline, current, peak = (item[key] for key in ("traced_baseline_bytes", "traced_current_bytes", "traced_peak_bytes"))
        require(all(type(value) is int for value in (baseline, current, peak, item["traced_peak_increment_bytes"]))
                and baseline <= peak <= MEMORY and current <= peak
                and item["traced_peak_increment_bytes"] == max(0, peak - baseline), "WORKER_TRACEMALLOC_BINDING")


def record_worker_refusal(output, variant, repeat, exit_code):
    record = {"variant": variant, "repeat": repeat, "exit_code": exit_code,
              "bounded_refusal_json_validated": False}
    try:
        data = decode_json(output)
        require(set(data) == {"schema_version", "state", "code", "counts", "counts_semantics", "performance_verdict"}, "REFUSAL_SHAPE")
        require(data["schema_version"] == 1 and data["state"] == "FINITE_WORKER_REFUSED" and data["performance_verdict"] == "NOT_EVALUATED", "REFUSAL_SCOPE")
        require(isinstance(data["code"], str) and re.fullmatch(r"[A-Z0-9_]{1,64}", data["code"]), "REFUSAL_CODE")
        counts = data["counts"]
        require(set(counts) == {"semantic", "timing", "allocation"}, "REFUSAL_COUNTS")
        require(all(type(counts[key]) is int and 0 <= counts[key] <= cap for key, cap in (("semantic", 16), ("timing", 4096), ("allocation", 4096))) and sum(counts.values()) <= 8208, "REFUSAL_COUNT_BOUND")
        require(data["counts_semantics"] == "SEMANTIC_ATTEMPTS_PLUS_BATCH_RESERVATION_UPPER_BOUNDS", "REFUSAL_COUNT_SCOPE")
        record.update(bounded_refusal_json_validated=True, code=data["code"], counts=counts,
                      counts_semantics=data["counts_semantics"])
    except Exception:
        pass  # Raw or malformed stdout is never copied into evidence.
    RESULT["worker_refusal"] = record


def run_worker(variant, repeat, roots, plan):
    global OWN
    require(DEADLINE - time.monotonic() >= 30, "INSUFFICIENT_REMAINING_BUDGET")
    args = [str(HERE / "worker.py"), "--variant", variant, "--repeat", str(repeat),
            "--before-source", str(roots["before"]), "--after-source", str(roots["after"]),
            "--before-head", plan["sources"]["before"]["head"], "--after-head", plan["sources"]["after"]["head"],
            "--before-module-sha256", plan["module_sha256"]["before"], "--after-module-sha256", plan["module_sha256"]["after"],
            "--fixture", str(HERE / "fixture.json"), "--fixture-sha256", plan["fixture_sha256"]]
    started = time.monotonic()
    read_gate, write_gate = os.pipe()
    blocked = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGINT, signal.SIGTERM})
    process = None
    try:
        process = subprocess.Popen([sys.executable, "-I", "-B", "-c", BOOTSTRAP, str(read_gate), *args],
                                   cwd=OWNED_ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                   start_new_session=True, pass_fds=(read_gate,))
        info = proc_info(process.pid)
        require(info["pgid"] == process.pid and info["session"] == process.pid, "OWN_SESSION_REGISTRATION")
        OWN = {"pid": process.pid, "start": info["start"], "process": process, "members": {process.pid: info["start"]}}
        RESULT["started_workers"].append({"variant": variant, "repeat": repeat, "product_calls_upper_bound": 8208})
        os.write(write_gate, b"1")
    finally:
        os.close(read_gate)
        os.close(write_gate)
        try:
            if process is not None and OWN is None:
                # The gate was never released: only our bootstrap exists, with
                # its unreaped Popen child identity; no product can have started.
                until = time.monotonic() + 5
                try:
                    process.wait(timeout=0.5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=max(0.01, until - time.monotonic()))
                require(time.monotonic() <= until, "BOOTSTRAP_REAP_DEADLINE")
                RESULT["bootstrap_reaped_without_target_execution"] = True
        finally:
            signal.pthread_sigmask(signal.SIG_SETMASK, blocked)
    require(process is not None and OWN is not None, "WORKER_REGISTRATION")
    output = bytearray()
    selector = selectors.DefaultSelector()
    for stream, label in ((process.stdout, "stdout"), (process.stderr, "stderr")):
        os.set_blocking(stream.fileno(), False)
        selector.register(stream, selectors.EVENT_READ, label)
    last_sample = started
    try:
        while selector.get_map() or process.poll() is None:
            require(time.monotonic() - started <= 15 and time.monotonic() < DEADLINE, "WORKER_OUTER_DEADLINE")
            for key, _ in selector.select(0.08):
                chunk = os.read(key.fileobj.fileno(), 16384)
                if not chunk:
                    selector.unregister(key.fileobj)
                elif key.data == "stderr":
                    raise Refusal("UNEXPECTED_WORKER_STDERR")
                else:
                    output.extend(chunk)
                    require(len(output) <= 65536, "WORKER_STDOUT_BOUND")
            require(time.monotonic() - last_sample <= 0.25, "RESOURCE_MONITOR_LATE")
            completed_sample = snapshot()
            require(completed_sample - last_sample <= 0.25, "RESOURCE_MONITOR_COMPLETION_LATE")
            last_sample = completed_sample
            scratch_check()
        if process.returncode != 0:
            record_worker_refusal(output, variant, repeat, process.returncode)
            raise Refusal("WORKER_REFUSED_OR_FAILED")
        data = decode_json(output)
        validate_worker(data, variant, repeat, plan)
        require(time.monotonic() - started <= 15 and time.monotonic() < DEADLINE,
                "WORKER_FINAL_ELAPSED_BOUND")
        return data
    finally:
        selector.close()
        stop_owned()


def harness_bindings(plan, plan_sha256):
    require(digest(HERE / "plan.json", 65536) == plan_sha256, "PLAN_CHANGED")
    require(digest(HERE / "controller.py", 131072) == plan["controller_sha256"], "CONTROLLER_CHANGED")
    for name, key in (("worker.py", "worker_sha256"), ("fixture.json", "fixture_sha256"),
                      ("environment-identity.json", "environment_identity_sha256")):
        require(digest(HERE / name, 65536) == plan[key], "HARNESS_BINDING_CHANGED")


def execute():
    global OWNED_ROOT
    require(sys.platform == "linux" and len(sys.argv) == 2, "FIXED_LINUX_INVOCATION")
    require(re.fullmatch(r"[0-9a-f]{64}", sys.argv[1]) is not None, "PLAN_ARGUMENT")
    require(digest(HERE / "plan.json", 65536) == sys.argv[1], "PLAN_CHANGED")
    plan = json_read(HERE / "plan.json")
    require(plan["harness_parent"] == PARENT and plan["cumulative_scope_base"] == BASE, "HARNESS_HISTORY_BINDING")
    require(plan["controller_sha256"] == digest(HERE / "controller.py", 131072), "CONTROLLER_CHANGED")
    require(digest(HERE / "worker.py", 65536) == plan["worker_sha256"] and digest(HERE / "fixture.json", 65536) == plan["fixture_sha256"], "WORKER_FIXTURE_CHANGED")
    require(digest(HERE / "environment-identity.json", 65536) == plan["environment_identity_sha256"], "ENVIRONMENT_BINDING_CHANGED")
    require(os.environ.get("GITHUB_EVENT_NAME") == "push" and os.environ.get("GITHUB_REF") == BRANCH and os.environ.get("GITHUB_RUN_ATTEMPT") == "1", "FIXED_INITIAL_PUSH_ONLY")
    require(os.environ.get("APA_PUSH_CREATED") == "true" and os.environ.get("APA_PUSH_DELETED") == "false" and os.environ.get("APA_PUSH_BEFORE") == "0" * 40, "FIXED_INITIAL_PUSH_ONLY")
    checkout = os.environ.get("GITHUB_SHA", "")
    require(re.fullmatch(r"[0-9a-f]{40}", checkout) and git("rev-parse", "HEAD") == checkout and git("rev-parse", "HEAD^") == PARENT, "CHECKOUT_BINDING")
    require(set(git("diff", "--name-only", BASE, checkout).splitlines()) == FILES and not git("status", "--porcelain", "--untracked-files=all"), "SIX_FILE_SCOPE")
    require(git("rev-parse", "HEAD:src") == plan["sources"]["after"]["full_src_tree_git_oid"], "HARNESS_SOURCE_TREE")
    require(git("rev-parse", plan["sources"]["after"]["head"] + "^") == plan["sources"]["before"]["head"], "SOURCE_PARENT_BINDING")
    require(set(git("diff", "--name-only", plan["sources"]["before"]["head"], plan["sources"]["after"]["head"]).splitlines()) == {"src/test_data_agent/postgres_sql_export.py", "tests/test_postgres_literal_text_fallback_equivalence.py"}, "SAME_LOCK_CONFIG_SOURCE_INCREMENT")
    runner_temp = Path(os.environ["RUNNER_TEMP"])
    require(runner_temp.is_absolute() and runner_temp.is_dir() and not runner_temp.is_symlink(), "RUNNER_TEMP_ROOT")
    root = runner_temp / "apa-text-fallback-benchmark-once"
    root.mkdir(mode=0o700)
    OWNED_ROOT = root
    descriptor = os.open(root / "CONSUMED", os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(descriptor, "w") as stream:
        stream.write(sys.argv[1] + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    RESULT.update(checkout_commit=checkout, source_before=plan["sources"]["before"]["head"],
                  source_after=plan["sources"]["after"]["head"], plan_sha256=sys.argv[1],
                  environment_provenance=plan["environment_identity_sha256"], no_old_plan_reuse=True)
    initialize_ancestors()
    expected_environment = json_read(HERE / "environment-identity.json")
    environment(expected_environment)
    roots = {}
    common = (CHECKOUT / git("rev-parse", "--git-common-dir")).resolve()
    for variant in ("before", "after"):
        target = root / variant
        require(not target.exists(), "SPARSE_TARGET_EXISTS")
        git("worktree", "add", "--detach", "--no-checkout", str(target), plan["sources"][variant]["head"])
        metadata = Path(git("rev-parse", "--absolute-git-dir", root=target))
        require(metadata.parent == common / "worktrees" and metadata.is_dir() and not metadata.is_symlink(), "OWN_WORKTREE_METADATA")
        METADATA_ROOTS.append(metadata)
        git("sparse-checkout", "set", "--no-cone", "/src/", root=target)
        git("read-tree", "-mu", "HEAD", root=target)  # Only this new owned sparse index.
        roots[variant] = target
        source_inventory(target, plan["sources"][variant])
        scratch_check()
    for repeat, order in enumerate((("before", "after"), ("after", "before"), ("before", "after")), 1):
        for variant in order:
            harness_bindings(plan, sys.argv[1])
            environment(expected_environment)
            for name in roots:
                source_inventory(roots[name], plan["sources"][name])
            scratch_check()
            admission = {"variant": variant, "repeat": repeat, "samples": []}
            for sample in range(3):
                completed = snapshot()
                admission["samples"].append({"completed_seconds_from_parent_start": completed - START, "observed_at": datetime.now(timezone.utc).isoformat(), "clear": True})
                if sample < 2:
                    time.sleep(0.1)
            OBSERVATIONS["pre_worker_admissions"].append(admission)
            require(DEADLINE - time.monotonic() >= 30, "INSUFFICIENT_REMAINING_BUDGET")
            data = run_worker(variant, repeat, roots, plan)
            RESULT["workers"].append(data)
            harness_bindings(plan, sys.argv[1])
            environment(expected_environment)
            for name in roots:
                source_inventory(roots[name], plan["sources"][name])
            scratch_check()
    require(len(RESULT["workers"]) == 6 and sum(w["total_product_calls"] for w in RESULT["workers"]) == 49248, "FINITE_TOTAL_COUNTS")
    require(len({w["output_digest_sha256"] for w in RESULT["workers"]}) == 1, "PAIRED_OUTPUT_DIGEST_MISMATCH")
    ratios = []
    for repeat in (1, 2, 3):
        paired = {w["variant"]: w for w in RESULT["workers"] if w["repeat"] == repeat}
        for before, after in zip(paired["before"]["measurements"], paired["after"]["measurements"], strict=True):
            require(before["case_id"] == after["case_id"], "PAIRED_CASE_MISMATCH")
            ratios.append({"repeat": repeat, "case_id": before["case_id"],
                           "timing_after_over_before": after["ns_per_call"] / before["ns_per_call"],
                           "peak_after_minus_before_bytes": after["traced_peak_bytes"] - before["traced_peak_bytes"]})
    require(time.monotonic() < DEADLINE, "PARENT_DEADLINE")
    RESULT.update(state="MEASURED_CONTEXT_ONLY", paired_case_ratios=ratios,
                  total_product_calls=49248, performance_verdict="INVESTIGATE_REPRODUCIBLE_OVER_5_PERCENT_NO_PASS_ASSERTION")


def encoded_result():
    encoded = (json.dumps(RESULT, sort_keys=True, separators=(",", ":")) + "\n").encode()
    require(len(encoded) <= 65536, "RESULT_BOUND")
    return encoded


def same_inode(info, identity):
    return stat.S_ISREG(info.st_mode) and (info.st_dev, info.st_ino) == identity


def write_descriptor(descriptor, encoded):
    offset = 0
    while offset < len(encoded):
        written = os.write(descriptor, encoded[offset:])
        require(written > 0, "RESULT_WRITE_FAILED")
        offset += written
    os.fsync(descriptor)


def publish_result(code):
    path = OWNED_ROOT / "result.json"
    identity = None
    descriptor = None
    try:
        RESULT["scratch"] = scratch_check()
        require(RESULT["scratch"]["logical_bytes"] + 65536 <= CAP and RESULT["scratch"]["allocated_bytes"] + 65536 + 4096 <= CAP, "RESULT_SCRATCH_RESERVE")
        encoded = encoded_result()
        descriptor = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
        info = os.fstat(descriptor)
        identity = (info.st_dev, info.st_ino)
        write_descriptor(descriptor, encoded)
        closing, descriptor = descriptor, None
        os.close(closing)
        scratch_check()
        # This is after serialization, write, fsync, close and final scratch I/O.
        require(time.monotonic() < DEADLINE, "PARENT_DEADLINE_DURING_FINAL_RECEIPT")
        return code
    except BaseException as error:
        code = 2
        reason = str(error) if isinstance(error, Refusal) else "RESULT_PUBLICATION_FAILED"
        RESULT.update(state="CONSUMED_INCOMPLETE", reason=reason,
                      final_receipt_failed=True, elapsed_seconds=time.monotonic() - START)
        # Revoke a late positive receipt through only its captured owned inode.
        # Never truncate or overwrite a pre-existing or replacement foreign file.
        try:
            if descriptor is not None:
                closing, descriptor = descriptor, None
                try:
                    os.close(closing)
                except BaseException:
                    pass
            require(identity is not None and same_inode(path.lstat(), identity), "OWN_RESULT_IDENTITY")
            descriptor = os.open(path, os.O_WRONLY | os.O_NOFOLLOW)
            require(same_inode(os.fstat(descriptor), identity) and same_inode(path.lstat(), identity), "OWN_RESULT_IDENTITY")
            encoded = encoded_result()
            os.ftruncate(descriptor, 0)
            write_descriptor(descriptor, encoded)
            closing, descriptor = descriptor, None
            os.close(closing)
        except BaseException:
            if descriptor is not None:
                closing, descriptor = descriptor, None
                try:
                    os.close(closing)
                except BaseException:
                    pass
            try:
                if identity is not None and same_inode(path.lstat(), identity):
                    path.unlink()  # Remove only our unusable receipt link.
            except BaseException:
                pass
            print('{"state":"CONSUMED_INCOMPLETE","reason":"RESULT_PUBLICATION_FAILED"}', flush=True)
        return code


def main():
    signal.signal(signal.SIGINT, cancel)
    signal.signal(signal.SIGTERM, cancel)
    code = 2
    try:
        execute()
        code = 0
    except BaseException as error:
        RESULT["reason"] = str(error) if isinstance(error, Refusal) else "CONTROLLER_REFUSED"
    finally:
        try:
            stop_owned()
        except BaseException:
            RESULT.update(state="CONSUMED_INCOMPLETE", cleanup_proven=False, reason="OWN_GROUP_CLEANUP_UNPROVEN")
            code = 2
        if time.monotonic() >= DEADLINE:
            RESULT.update(state="CONSUMED_INCOMPLETE", reason="PARENT_DEADLINE")
            code = 2
        RESULT.update(completed_workers=len(RESULT["workers"]), started_workers_count=len(RESULT["started_workers"]),
                      not_started_workers=6 - len(RESULT["started_workers"]),
                      product_calls_reservation_upper_bound=8208 * len(RESULT["started_workers"]),
                      partial_actual_product_call_count_unknown=(len(RESULT["workers"]) != len(RESULT["started_workers"])),
                      observed_at=datetime.now(timezone.utc).isoformat(), elapsed_seconds=time.monotonic() - START,
                      resource_observation=OBSERVATIONS, sigkill_uncatchable=True,
                      continuous_native_peak_or_physical_host_idle_proof=False)
        if OWNED_ROOT is not None:
            code = publish_result(code)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
