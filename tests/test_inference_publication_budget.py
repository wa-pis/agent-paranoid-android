"""Fictional inferred specifications share the original publication deadline."""

import hashlib
import json
import os
import stat
from dataclasses import replace
from pathlib import Path

import anyio
import pytest
import mcp.types as types

import test_data_agent.mcp_generator_server as server
import test_data_agent.safety as safety
from test_data_agent.adapters import legacy_profile
from test_data_agent.core.dataset import DatasetProfile
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.generation.planner import infer_dataset_spec
from test_data_agent.io import artifacts, path_policy, workflows
from test_data_agent.io.readers import load_dataset_spec
from test_data_agent.mcp_generator_transport import create_generator_mcp
from test_data_agent.rules.models import BusinessRules
from test_data_agent.trino_work_budget import DEFAULT_QUERY_WORK_LIMITS, QueryWorkBudget
from tests.mcp_sdk_helpers import call_tool_handler


class _Clock:
    now = 0.0

    def __call__(self) -> float:
        return self.now


def _profile(source_type: str = "json_profile") -> DatasetProfile:
    # Quantity intentionally has no semantic or distribution evidence, including
    # on aggregate-only SQL labels. No source adapter/connection is opened.
    return DatasetProfile.model_validate({
        "source_type": source_type, "has_unmodeled_expressions": False,
        "entities": [{"name": "widgets", "row_count": 3, "fields": [
            {"name": "label", "data_type": "string", "null_ratio": 0,
             "distribution": {"kind": "categorical", "categories": [
                 {"value": "fictional", "count": 3}]}},
            {"name": "quantity", "data_type": "integer", "null_ratio": 0},
        ]}],
    })


def _rules() -> BusinessRules:
    return BusinessRules.model_validate({"field_rules": [
        {"table": "widgets", "field": "label", "required": True},
    ]})


def _sdk(monkeypatch, root: Path, clock: _Clock, arguments: dict):
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(root))
    monkeypatch.setattr("test_data_agent.audit.audit_logger_from_env", lambda *a, **k: None)
    limits = replace(DEFAULT_QUERY_WORK_LIMITS, max_invocation_seconds=1)
    budget = QueryWorkBudget(limits, monotonic_clock=clock)
    services = server.generator_mcp_services(work_limits=limits, budget_provider=lambda: budget)
    mcp = create_generator_mcp(services, strict_arguments=True)
    request = types.CallToolRequest(method="tools/call", params=types.CallToolRequestParams(
        name="infer_dataset_spec", arguments=arguments))
    return lambda: anyio.run(call_tool_handler, mcp, request).root, budget


def _arguments(
    root: Path, route: str, suffix: str, *, profile: DatasetProfile | None = None,
) -> dict:
    payload = (profile if profile is not None else _profile()).model_dump(mode="json")
    return _profile_arguments(root, route, suffix, payload)


def _profile_arguments(root: Path, route: str, suffix: str, payload: dict) -> dict:
    args = {"output_path": "spec" + suffix, "count": 5}
    if route == "inline":
        args["profile_payload"] = payload
    else:
        (root / "profile.json").write_text(json.dumps(payload))
        args["profile_path"] = "profile.json"
    return args


def _assert_deadline_error(result) -> None:
    wire = result.model_dump_json()
    assert result.isError is True, wire
    assert "invocation seconds" in wire
    assert "fictional" not in wire


@pytest.mark.parametrize("source_type", ["csv", "parquet", "postgres_query", "trino_query"])
@pytest.mark.parametrize(("route", "completed_scans"), [("inline", 0), ("inline", 1), ("saved", 0)])
@pytest.mark.parametrize("suffix", [".json", ".yaml", ".yml"])
def test_actual_sdk_rejects_expiry_inside_ingress_safety_scan(
    monkeypatch, tmp_path, source_type, route, completed_scans, suffix,
):
    clock = _Clock()
    profile = _profile(source_type)
    categories = [
        {"value": "fictional", "count": 2},
        {"value": "invented", "count": 1},
    ]
    profile.entities[0].fields[0].distribution["categories"] = categories
    arguments = _arguments(tmp_path, route, suffix, profile=profile)
    invoke, budget = _sdk(monkeypatch, tmp_path, clock, arguments)
    original = safety.infer_category_value_signal
    starts = []

    first_category_of_target_scan = len(categories) * completed_scans + 1

    def expire(value):
        starts.append(clock.now)
        signal = original(value)
        if len(starts) == first_category_of_target_scan:
            clock.now = 2.0
        return signal

    monkeypatch.setattr(safety, "infer_category_value_signal", expire)
    monkeypatch.setattr(server, "infer_dataset_spec_artifact", lambda *a, **k: pytest.fail("late workflow"))
    result = invoke()
    _assert_deadline_error(result)
    assert "invented" not in result.model_dump_json()
    assert starts == [0.0] * first_category_of_target_scan
    assert not (tmp_path / arguments["output_path"]).exists()
    assert sorted(p.name for p in tmp_path.iterdir()) == ([] if route == "inline" else ["profile.json"])
    assert budget.snapshot().profiled_columns == 0


def _legacy_profile_payload() -> dict:
    return {
        "table": "widgets", "row_count": 4, "source_type": "csv",
        "columns": [
            {
                "name": name, "data_type": "string", "approx_distinct_count": 2,
                "top_values": [{"value": "fictional", "count": 2}, {"value": "invented", "count": 2}],
                "sensitive": name == "shape",
            }
            for name in ("color", "shape")
        ],
    }


@pytest.mark.parametrize("route", ["inline", "saved"])
@pytest.mark.parametrize("operation", ["infer_category_value_signal", "mask_pattern"])
def test_actual_sdk_stops_legacy_normalization_when_first_item_expires(
    monkeypatch, tmp_path, route, operation,
):
    clock = _Clock()
    arguments = _profile_arguments(tmp_path, route, ".json", _legacy_profile_payload())
    invoke, budget = _sdk(monkeypatch, tmp_path, clock, arguments)
    original = getattr(legacy_profile, operation)
    starts = []

    def expire(*args, **kwargs):
        starts.append(clock.now)
        value = original(*args, **kwargs)
        clock.now = 2.0
        return value

    monkeypatch.setattr(legacy_profile, operation, expire)
    monkeypatch.setattr(server, "infer_dataset_spec_artifact", lambda *a, **k: pytest.fail("late workflow"))
    result = invoke()
    _assert_deadline_error(result)
    wire = result.model_dump_json()
    assert "invented" not in wire and str(tmp_path) not in wire
    assert starts == [0.0]
    assert sorted(p.name for p in tmp_path.iterdir()) == ([] if route == "inline" else ["profile.json"])
    assert budget.snapshot().profiled_columns == 0


@pytest.mark.parametrize("route", ["inline", "saved"])
@pytest.mark.parametrize(("suffix", "expected_hash"), [
    (".json", "684eb12bfa01fac0843ed506222f5f3073509bc31b17071ddb354baa4fa64ab1"),
    (".yaml", "f3108cd0b0aec80b373f023b7fe0c5aa2e02da4b309cac4d1aac3132c7b86f17"),
])
def test_actual_sdk_ample_budget_keeps_frozen_legacy_spec_and_metadata(
    monkeypatch, tmp_path, route, suffix, expected_hash,
):
    arguments = _profile_arguments(tmp_path, route, suffix, _legacy_profile_payload())
    invoke, _ = _sdk(monkeypatch, tmp_path, _Clock(), arguments)
    result = invoke()
    assert result.isError is False
    wire = result.model_dump_json()
    assert "infer_dataset_spec" in wire
    assert "fictional" not in wire and "invented" not in wire
    artifact = (tmp_path / arguments["output_path"]).read_bytes()
    assert hashlib.sha256(artifact).hexdigest() == expected_hash


@pytest.mark.parametrize("route", ["inline", "saved"])
def test_sdk_rechecks_after_loading_before_outer_safety(monkeypatch, tmp_path, route):
    clock = _Clock()
    invoke, _ = _sdk(monkeypatch, tmp_path, clock, _arguments(tmp_path, route, ".json"))
    name = "load_inline_profile_payload" if route == "inline" else "load_profile_or_spec"
    original = getattr(server, name)

    def expire(*args, **kwargs):
        result = original(*args, **kwargs)
        clock.now = 2.0
        return result

    monkeypatch.setattr(server, name, expire)
    monkeypatch.setattr(server, "infer_dataset_spec_artifact", lambda *a, **k: pytest.fail("late workflow"))
    _assert_deadline_error(invoke())
    assert not (tmp_path / "spec.json").exists()


def test_sdk_rechecks_outer_safety_before_workflow(monkeypatch, tmp_path):
    clock = _Clock()
    invoke, _ = _sdk(monkeypatch, tmp_path, clock, _arguments(tmp_path, "saved", ".json"))
    original = server.assert_profile_safe

    def expire(profile, *, budget):
        original(profile, budget=budget)
        clock.now = 2.0

    monkeypatch.setattr(server, "assert_profile_safe", expire)
    monkeypatch.setattr(server, "infer_dataset_spec_artifact", lambda *a, **k: pytest.fail("late workflow"))
    _assert_deadline_error(invoke())
    assert not (tmp_path / "spec.json").exists()


def test_preexpired_sdk_does_not_load_profile(monkeypatch, tmp_path):
    clock = _Clock()
    invoke, _ = _sdk(monkeypatch, tmp_path, clock, _arguments(tmp_path, "inline", ".json"))
    clock.now = 2.0
    monkeypatch.setattr(server, "load_inline_profile_payload", lambda *a: pytest.fail("late load"))
    _assert_deadline_error(invoke())
    assert list(tmp_path.iterdir()) == []


def test_sdk_refuses_expired_summary_without_deleting_committed_artifact(monkeypatch, tmp_path):
    clock = _Clock()
    invoke, _ = _sdk(monkeypatch, tmp_path, clock, _arguments(tmp_path, "inline", ".json"))
    original = server.spec_summary

    def expire(spec):
        summary = original(spec)
        clock.now = 2.0
        return summary

    monkeypatch.setattr(server, "spec_summary", expire)
    _assert_deadline_error(invoke())
    # Atomic commit finished in time. Later response failure has no authority
    # to delete that committed path or a subsequent writer's replacement.
    assert load_dataset_spec(tmp_path / "spec.json").entities[0].row_count == 5
    assert [p.name for p in tmp_path.iterdir()] == ["spec.json"]


@pytest.mark.parametrize("phase", ["entry", "safety", "planner", "rules"])
@pytest.mark.parametrize("explicit", [True, False])
def test_artifact_workflow_stops_at_expired_phase(monkeypatch, tmp_path, phase, explicit):
    from test_data_agent.rules import contract

    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    created = []

    def capture():
        created.append(budget)
        return budget

    monkeypatch.setattr(workflows, "generation_budget_for_invocation", capture)
    if phase == "entry":
        clock.now = 2.0
        monkeypatch.setattr(workflows, "assert_profile_safe", lambda *a: pytest.fail("late safety"))
    else:
        owner, name = {
            "safety": (workflows, "assert_profile_safe"),
            "planner": (workflows, "infer_dataset_spec"),
            "rules": (contract, "validate_business_rules_for_spec"),
        }[phase]
        original = getattr(owner, name)

        def expire(*args, **kwargs):
            result = original(*args, **kwargs)
            clock.now = 2.0
            return result

        monkeypatch.setattr(owner, name, expire)
        if phase == "safety":
            monkeypatch.setattr(workflows, "infer_dataset_spec", lambda *a, **k: pytest.fail("late planner"))
        elif phase == "planner":
            monkeypatch.setattr(contract, "validate_business_rules_for_spec", lambda *a: pytest.fail("late rules"))
    with pytest.raises(GenerationLimitError, match="second budget"):
        workflows.infer_dataset_spec_artifact(
            _profile(), output_path=tmp_path / "spec.json", business_rules=_rules(),
            **({"budget": budget} if explicit else {}),
        )
    assert created == ([] if explicit else [budget])
    assert list(tmp_path.iterdir()) == []
    assert budget._rule_evaluations == 0


@pytest.mark.parametrize("suffix", [".json", ".yaml", ".yml"])
@pytest.mark.parametrize("preexpired", [True, False])
def test_spec_writer_checks_around_serialization(monkeypatch, tmp_path, suffix, preexpired):
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    spec = infer_dataset_spec(_profile())
    name = "dataset_spec_to_json" if suffix == ".json" else "dataset_spec_to_yaml"
    original = getattr(artifacts, name)
    calls = []

    def expire(value):
        calls.append(value)
        text = original(value)
        clock.now = 2.0
        return text

    monkeypatch.setattr(artifacts, name, expire)
    if preexpired:
        clock.now = 2.0
    with pytest.raises(GenerationLimitError, match="second budget"):
        artifacts.write_dataset_spec_artifact(spec, tmp_path / ("spec" + suffix), budget=budget)
    assert len(calls) == (0 if preexpired else 1)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("stage", ["flush", "file_fsync", "replace", "directory_fsync"])
@pytest.mark.parametrize("existing", [True, False])
def test_original_budget_reaches_atomic_publication_and_rollback(monkeypatch, tmp_path, stage, existing):
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    output = tmp_path / "spec.json"
    prior = b"fictional prior specification"
    if existing:
        output.write_bytes(prior)
    fsync, replace_file, link, fdopen = os.fsync, os.replace, os.link, os.fdopen
    expired = []

    def expire():
        expired.append(stage)
        clock.now = 2.0

    def sync(descriptor):
        result = fsync(descriptor)
        directory = stat.S_ISDIR(os.fstat(descriptor).st_mode)
        if not expired and stage == ("directory_fsync" if directory else "file_fsync"):
            expire()
        return result

    def replace_output(source, destination, **kwargs):
        result = replace_file(source, destination, **kwargs)
        if stage == "replace" and not expired and destination == output.name:
            expire()
        return result

    def link_output(source, destination, **kwargs):
        result = link(source, destination, **kwargs)
        if stage == "replace" and not expired and destination == output.name:
            expire()
        return result

    class FlushExpiry:
        def __init__(self, handle):
            self.handle = handle

        def __getattr__(self, name):
            return getattr(self.handle, name)

        def flush(self):
            result = self.handle.flush()
            expire()
            return result

    monkeypatch.setattr(path_policy.os, "fsync", sync)
    monkeypatch.setattr(path_policy.os, "replace", replace_output)
    monkeypatch.setattr(path_policy.os, "link", link_output)
    if stage == "flush":
        monkeypatch.setattr(path_policy.os, "fdopen", lambda *a, **k: FlushExpiry(fdopen(*a, **k)))
    with pytest.raises(GenerationLimitError, match="second budget"):
        workflows.infer_dataset_spec_artifact(
            _profile(), output_path=output, budget=budget, overwrite=existing,
        )
    assert expired == [stage]
    assert output.read_bytes() == prior if existing else not output.exists()
    assert list(tmp_path.iterdir()) == ([output] if existing else [])


def test_mcp_nooverwrite_is_atomic_if_destination_appears_after_preflight(monkeypatch, tmp_path):
    clock = _Clock()
    invoke, _ = _sdk(monkeypatch, tmp_path, clock, _arguments(tmp_path, "inline", ".json"))
    output = tmp_path / "spec.json"
    original = os.link

    def race(*args, **kwargs):
        output.write_bytes(b"fictional competing writer")
        return original(*args, **kwargs)

    monkeypatch.setattr(path_policy.os, "link", race)
    result = invoke()
    assert result.isError is True
    assert "fictional competing writer" not in result.model_dump_json()
    assert output.read_bytes() == b"fictional competing writer"
    assert list(tmp_path.iterdir()) == [output]


@pytest.mark.parametrize("existing", [True, False])
def test_rollback_preserves_concurrent_replacement_identity(monkeypatch, tmp_path, existing):
    clock = _Clock()
    budget = GenerationBudget(1, clock=clock)
    output = tmp_path / "spec.json"
    if existing:
        output.write_bytes(b"fictional prior")
    original = os.fsync
    replaced = []

    def replace_after_publication(descriptor):
        result = original(descriptor)
        if not replaced and stat.S_ISDIR(os.fstat(descriptor).st_mode):
            output.unlink()
            output.write_bytes(b"fictional competing replacement")
            replaced.append(True)
            clock.now = 2.0
        return result

    monkeypatch.setattr(path_policy.os, "fsync", replace_after_publication)
    with pytest.raises(ValueError, match="changed during rollback"):
        workflows.infer_dataset_spec_artifact(_profile(), output_path=output, budget=budget, overwrite=existing)
    assert output.read_bytes() == b"fictional competing replacement"
    leftovers = [p for p in tmp_path.iterdir() if p != output]
    # Existing writer conservatively retains its rollback link when identity
    # cannot be verified. No foreign output is deleted to manufacture cleanup.
    assert len(leftovers) == (1 if existing else 0)
    if existing:
        assert leftovers[0].suffix == ".rollback"
        assert leftovers[0].read_bytes() == b"fictional prior"


@pytest.mark.parametrize("suffix", [".json", ".yaml", ".yml"])
@pytest.mark.parametrize("source_type", ["csv", "parquet", "postgres_query", "trino_query"])
def test_ample_budget_keeps_frozen_complete_bytes_and_fingerprint(tmp_path, suffix, source_type):
    profile = _profile(source_type)
    before = profile.model_dump_json()
    budget = GenerationBudget(1, clock=lambda: 0.0)
    budget.consume_rule_work(3)
    output = tmp_path / ("spec" + suffix)
    spec = workflows.infer_dataset_spec_artifact(profile, output_path=output, count=5, budget=budget)
    expected_hash = (
        "a0c2dbe952783a7f5aa01ec9d43301607caf6a8ee0f3ebbf929273c6e3453381" if suffix == ".json"
        else "6b93f2fc592f0f90ce19d45cdab93610022af74a3d157f165c9fae24e348b9a2"
    )
    assert hashlib.sha256(output.read_bytes()).hexdigest() == expected_hash
    assert artifacts.dataset_spec_fingerprint(spec) == "d5ebe022199e2c23a5b47c0e5cdeb9cbdd8f7da6a200b436c6d212c45dd8d384"
    assert load_dataset_spec(output) == spec
    assert profile.model_dump_json() == before
    assert budget._rule_evaluations == 3
    assert profile.entities[0].fields[1].semantic_type is None
    assert profile.entities[0].fields[1].distribution == {}


def test_mcp_forwards_one_captured_budget_and_overwrite_choice(monkeypatch, tmp_path):
    import test_data_agent.trino_work_budget as work_budget

    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(tmp_path))
    budget = GenerationBudget(1, clock=lambda: 0.0)
    captured, published = [], []
    original = artifacts.write_bounded_text

    def capture():
        captured.append(budget)
        return budget

    def publish(text, output, **kwargs):
        published.append(kwargs)
        return original(text, output, **kwargs)

    monkeypatch.setattr(work_budget, "generation_budget_for_invocation", capture)
    monkeypatch.setattr(workflows, "generation_budget_for_invocation", lambda: pytest.fail("reset budget"))
    monkeypatch.setattr(artifacts, "write_bounded_text", publish)
    server.infer_dataset_spec("spec.json", profile_payload=_profile().model_dump(mode="json"))
    assert captured == [budget]
    assert published == [{"budget": budget, "overwrite": False}]
    assert budget._rule_evaluations == 0


@pytest.mark.parametrize("atomic_alias", [False, True])
def test_legacy_writer_call_preserves_default_overwrite(tmp_path, atomic_alias):
    spec = infer_dataset_spec(_profile(), count=5)
    output = tmp_path / "spec.json"
    output.write_bytes(b"fictional prior")
    writer = artifacts.write_dataset_spec_artifact_atomic if atomic_alias else artifacts.write_dataset_spec_artifact
    writer(spec, output)
    assert load_dataset_spec(output) == spec
    assert list(tmp_path.iterdir()) == [output]


@pytest.mark.parametrize("phase", ["planner", "serialization", "file_fsync", "replace", "directory_fsync"])
def test_sdk_original_request_deadline_survives_to_publication(monkeypatch, tmp_path, phase):
    clock = _Clock()
    invoke, _ = _sdk(monkeypatch, tmp_path, clock, _arguments(tmp_path, "inline", ".json"))
    if phase in {"planner", "serialization"}:
        owner, name = (workflows, "infer_dataset_spec") if phase == "planner" else (artifacts, "dataset_spec_to_json")
        original = getattr(owner, name)

        def expire(*args, **kwargs):
            result = original(*args, **kwargs)
            clock.now = 2.0
            return result

        monkeypatch.setattr(owner, name, expire)
    elif phase == "replace":
        original = os.link

        def expire(*args, **kwargs):
            result = original(*args, **kwargs)
            clock.now = 2.0
            return result

        monkeypatch.setattr(path_policy.os, "link", expire)
    else:
        original = os.fsync

        def expire(descriptor):
            result = original(descriptor)
            directory = stat.S_ISDIR(os.fstat(descriptor).st_mode)
            if phase == ("directory_fsync" if directory else "file_fsync"):
                clock.now = 2.0
            return result

        monkeypatch.setattr(path_policy.os, "fsync", expire)
    _assert_deadline_error(invoke())
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("route", ["inline", "saved"])
@pytest.mark.parametrize("suffix", [".json", ".yaml", ".yml"])
def test_sdk_ample_budget_keeps_frozen_spec_and_metadata_summary(monkeypatch, tmp_path, route, suffix):
    arguments = _arguments(tmp_path, route, suffix)
    invoke, _ = _sdk(monkeypatch, tmp_path, _Clock(), arguments)
    result = invoke()
    assert result.isError is False
    wire = result.model_dump_json()
    assert "infer_dataset_spec" in wire
    assert "fictional" not in wire
    output = tmp_path / arguments["output_path"]
    expected_hash = (
        "a0c2dbe952783a7f5aa01ec9d43301607caf6a8ee0f3ebbf929273c6e3453381" if suffix == ".json"
        else "6b93f2fc592f0f90ce19d45cdab93610022af74a3d157f165c9fae24e348b9a2"
    )
    assert hashlib.sha256(output.read_bytes()).hexdigest() == expected_hash


@pytest.mark.parametrize("fault", ["sensitive", "unmodeled", "unknown_null"])
def test_sdk_retains_safety_and_metadata_error_policy(monkeypatch, tmp_path, fault):
    arguments = _arguments(tmp_path, "inline", ".json")
    payload = arguments["profile_payload"]
    if fault == "sensitive":
        payload["entities"][0]["fields"][0]["distribution"]["categories"][0]["value"] = "fictional.user@example.test"
    elif fault == "unmodeled":
        payload["has_unmodeled_expressions"] = True
    else:
        payload["entities"][0]["fields"][0]["null_ratio"] = None
    invoke, _ = _sdk(monkeypatch, tmp_path, _Clock(), arguments)
    result = invoke()
    assert result.isError is True
    wire = result.model_dump_json()
    assert "fictional.user@example.test" not in wire
    assert str(tmp_path) not in wire
    if fault == "unmodeled":
        assert "SQL expression dependencies are unsupported for inferred generation" in wire
    elif fault == "unknown_null":
        assert "unknown null statistics require an explicit reviewed generation spec" in wire
    assert list(tmp_path.iterdir()) == []


def test_mcp_nooverwrite_preserves_symlink_competitor_and_target(monkeypatch, tmp_path):
    clock = _Clock()
    invoke, _ = _sdk(monkeypatch, tmp_path, clock, _arguments(tmp_path, "inline", ".json"))
    output = tmp_path / "spec.json"
    target = tmp_path / "other.json"
    target.write_bytes(b"fictional target")
    original = os.link

    def race(*args, **kwargs):
        output.symlink_to(target)
        return original(*args, **kwargs)

    monkeypatch.setattr(path_policy.os, "link", race)
    result = invoke()
    assert result.isError is True
    assert output.is_symlink()
    assert target.read_bytes() == b"fictional target"
    assert sorted(p.name for p in tmp_path.iterdir()) == ["other.json", "spec.json"]
