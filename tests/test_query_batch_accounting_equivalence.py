"""Fictional differential SQL/common snapshot accounting; no drivers or receipts.

The two complete caller functions are frozen from 53518966230304b0e7563624d9d61157558977cd.
Only these callers are duplicated; their real parsers, bounded reader and loader
remain shared. No git access is needed while running this test module.
"""
import hashlib
from contextlib import contextmanager
from dataclasses import replace

import pytest

from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.core.transformation_limits import TransformationLimitError
from test_data_agent.core.transformation_policy import transformation_schema_fingerprint
from test_data_agent.core.transformation_snapshot import SnapshotPart
from test_data_agent.core.transformation_yaml import dump_behavior_policy_yaml, load_behavior_policy_yaml
from test_data_agent.io import transformation_batch_profile as batch_profile
from test_data_agent.io import transformation_query_workflow as workflow
from test_data_agent.io.transformation_batch import TransformationBatchError
from test_data_agent.io.transformation_source import _profile_transformation_source
from test_data_agent.sql_query_source import SqlQueryAdapter
from tests.test_transformation_query_workflow import fixture

_QUERY_SOURCE = r'''@contextmanager
def _temporary_query_batch_profile(root: Path, profile: BatchProfile, *,
        queries: Mapping[str, _QueryBatchInput], max_total_bytes: int,
        max_review_bytes: int, budget: GenerationBudget,
        ) -> Iterator[tuple[Path, TransformationBatch]]:
    """Trusted configuration only; adapters and factories cannot be caller code."""
    captured: dict[str, SnapshotPart] = {}
    try:
        profile = BatchProfile.model_validate(profile.model_dump(mode="json", exclude_unset=True, warnings=False))
        if type(max_total_bytes) is not int or max_total_bytes < 1:
            raise ValueError
        resolve_input_limit(InputDimension.TOTAL_BYTES, profile.resource_limits, os.environ).check(
            max_total_bytes, requested=True)
        if (not queries or set(queries) - {item.source for item in profile.inputs}
                or len({item.source for item in profile.inputs}) != len(profile.inputs)):
            raise ValueError
        # Freeze every policy before any driver connection. The temporary common
        # loader checks these same bytes again after capture before publication.
        policies = {}
        policy_snapshots: dict[str, bytes] = {}
        forbidden = {profile.validation, *(item.policy for item in profile.inputs),
                     *(path for item in profile.inputs for path in (*item.mappings, *item.generation_policies))}
        if set(queries) & forbidden:
            raise ValueError
        for item in profile.inputs:
            if item.source not in queries:
                continue
            binding = queries[item.source]
            if (type(binding) is not _QueryBatchInput
                    or type(binding.max_bytes) is not int or not 0 < binding.max_bytes <= max_total_bytes
                    or type(binding.max_rows) is not int or not 0 < binding.max_rows < 2**63 - 1
                    or type(binding.max_seconds) not in {int, float}
                    or not math.isfinite(binding.max_seconds) or not 0.1 <= binding.max_seconds <= 3600):
                raise ValueError
            binding.request.validate()
            source_path = Path(item.source)
            if (source_path.is_absolute() or ".." in source_path.parts
                    or not source_path.parts or source_path.parts[0] == "batch.yaml"
                    or item.entity != binding.request.entity_name):
                raise ValueError
            policy_bytes = read_mapping_snapshot(root, item.policy,
                max_bytes=max_total_bytes, budget=budget,
                total_limit=EffectiveInputLimit(InputDimension.TOTAL_BYTES, max_total_bytes, "batch_input_run"),
                consumed_bytes=sum(len(data) for data in policy_snapshots.values())).payload
            if sum(len(data) for data in policy_snapshots.values()) + len(policy_bytes) > max_total_bytes:
                raise ValueError
            policy = load_behavior_policy_yaml(policy_bytes, max_bytes=max_total_bytes, budget=budget)
            if (policy.input_format != f"{binding.request.adapter.value}_query"
                    or {field.entity for field in policy.fields} != {item.entity}):
                raise ValueError
            if ((binding.request.adapter is SqlQueryAdapter.POSTGRES
                    and type(binding.config) is not PostgresConfig)
                    or (binding.request.adapter is SqlQueryAdapter.TRINO
                        and type(binding.config) is not TrinoConfig)):
                raise ValueError
            if isinstance(binding.config, PostgresConfig):
                binding.config.validate()
            else:
                binding.config.validate_security()
            for dimension, amount in ((InputDimension.BYTES, binding.max_bytes),
                                      (InputDimension.ROWS, binding.max_rows)):
                resolve_input_limit(dimension, policy.resource_limits, os.environ).check(amount, requested=True)
            policies[item.source] = policy
            policy_snapshots[item.source] = policy_bytes
        for item in profile.inputs:
            if item.source not in queries:
                continue
            binding = queries[item.source]
            if (type(binding.max_bytes) is not int or binding.max_bytes <= 0
                    or binding.max_bytes > max_total_bytes - sum(len(part.payload) for part in captured.values())
                    - sum(len(data) for data in policy_snapshots.values())):
                raise ValueError
            seconds = min(binding.max_seconds, budget.remaining_seconds())
            if binding.request.adapter is SqlQueryAdapter.POSTGRES:
                from test_data_agent.io.transformation_postgres_capture import (
                    _PostgresCapture, _capture_configured_postgres,
                )
                source = _capture_configured_postgres(_PostgresCapture(
                    binding.request, cast(PostgresConfig, binding.config), (), None, policies[item.source],
                    binding.max_rows, binding.max_bytes), max_seconds=seconds)
            else:
                from test_data_agent.io.transformation_trino_stream import (
                    _TrinoCapture, _capture_configured_trino,
                )
                source = _capture_configured_trino(_TrinoCapture(
                    binding.request, cast(TrinoConfig, binding.config), binding.request.source_id,
                    policies[item.source], binding.max_rows, binding.max_bytes),
                    max_seconds=seconds)
            budget.check("common SQL capture")
            if sum(len(part.payload) for part in captured.values()) + len(source.payload) > max_total_bytes:
                raise ValueError
            captured[item.source] = source
    except (GenerationLimitError, TransformationLimitError, QueryWorkBudgetExceeded):
        raise
    except Exception:
        raise TransformationBatchError("invalid common SQL capture") from None
    with temporary_batch_profile(root, profile, max_total_bytes=max_total_bytes,
            max_review_bytes=max_review_bytes, budget=budget,
            _captured_query_sources=captured,
            _captured_query_policies=policy_snapshots) as materialized:
        yield materialized
'''

_PROFILE_SOURCE = r'''@contextmanager
def temporary_batch_profile(root: Path, profile: BatchProfile, *, max_total_bytes: int,
                            max_review_bytes: int, budget: GenerationBudget,
                            create_csv_policies: bool = False, seed: int | None = None,
                            _captured_query_sources: Mapping[str, SnapshotPart] | None = None,
                            _captured_query_policies: Mapping[str, bytes] | None = None
                            ) -> Iterator[tuple[Path, TransformationBatch]]:
    """Materialize explicit fictional candidate references; no user-file writes or approval."""
    valid = False
    try:
        # Exclude unset inherited limits: serializing their defaults would add
        # unsupported shared dimensions and silently change configuration identity.
        payload = profile.model_dump(mode="json", exclude_unset=True, warnings=False)
        profile = BatchProfile.model_validate(payload)
        profile_yaml = yaml.safe_dump(payload, sort_keys=True).encode()
        limit = EffectiveInputLimit(InputDimension.TOTAL_BYTES, max_total_bytes, "batch_input_run")
        resolve_input_limit(InputDimension.TOTAL_BYTES, profile.resource_limits, os.environ).check(
            max_total_bytes, requested=True)
        consumed = len(profile_yaml)
        limit.check(consumed)
        paths = [profile.validation]
        source_limits: dict[str, EffectiveInputLimit] = {}
        policy_paths = {Path(item.policy) for item in profile.inputs}
        for item in profile.inputs:
            paths.extend((item.source, *item.mappings, *item.generation_policies))
            if not create_csv_policies:
                paths.append(item.policy)
        if type(create_csv_policies) is not bool or create_csv_policies and (
                type(seed) is not int or len(policy_paths) != len(profile.inputs)
                or policy_paths.intersection(Path(path) for path in paths)
                or any(path.is_absolute() or ".." in path.parts or not path.parts
                       or path.parts[0] == "batch.yaml" for path in policy_paths)):
            raise ValueError
        captured: dict[str, bytes] = {}
        query_sources = dict(_captured_query_sources or {})
        query_policies = dict(_captured_query_policies or {})
        if set(query_sources) != set(query_policies):
            raise ValueError
        if create_csv_policies and query_sources:
            raise ValueError
        forbidden = {profile.validation, *(item.policy for item in profile.inputs),
                     *(path for item in profile.inputs for path in (*item.mappings, *item.generation_policies))}
        if set(query_sources) - {item.source for item in profile.inputs} or set(query_sources) & forbidden:
            raise ValueError
        for path in query_sources:
            relative = Path(path)
            if relative.is_absolute() or ".." in relative.parts or not relative.parts:
                raise ValueError
        # Existing policies determine each source ceiling before any source capture.
        if not create_csv_policies:
            for item in profile.inputs:
                if item.policy not in captured:
                    data = read_mapping_snapshot(root, item.policy, max_bytes=max_total_bytes,
                        budget=budget, total_limit=limit, consumed_bytes=consumed).payload
                    captured[item.policy] = data
                    consumed += len(data)
                policy = load_behavior_policy_yaml(captured[item.policy],
                    max_bytes=max_total_bytes, budget=budget)
                if item.source in query_sources:
                    source = query_sources[item.source]
                    if captured[item.policy] != query_policies[item.source]:
                        raise ValueError
                    if (type(source) is not SnapshotPart or source.kind != "source"
                            or source.name != item.entity
                            or policy.input_format not in {"postgres_query", "trino_query"}):
                        raise ValueError
                    from test_data_agent.io.transformation_query_snapshot import _query_result_payload
                    _query_result_payload(source.payload, policy.input_format)
                input_limit = resolve_input_limit(InputDimension.BYTES, policy.resource_limits, os.environ)
                previous = source_limits.get(item.source)
                if previous is None or input_limit.value < previous.value:
                    source_limits[item.source] = input_limit
        else:
            source_limits = {item.source: resolve_input_limit(InputDimension.BYTES, None, os.environ)
                             for item in profile.inputs}
        for path in dict.fromkeys(paths):
            if Path(path).parts and Path(path).parts[0] == "batch.yaml":
                raise ValueError
            if path in captured:
                if path in source_limits:
                    source_limits[path].check(len(captured[path]))
                continue
            if path in query_sources:
                data = query_sources[path].payload
                source_limits[path].check(len(data))
                consumed += len(data)
                limit.check(consumed)
                captured[path] = data
                continue
            snapshot = read_mapping_snapshot(root, path, max_bytes=max_total_bytes,
                budget=budget, total_limit=limit, consumed_bytes=consumed,
                input_limit=source_limits.get(path))
            captured[path] = snapshot.payload
            consumed += len(snapshot.payload)
        if create_csv_policies:
            for item in profile.inputs:
                source = SnapshotPart("source", item.entity, captured[item.source])
                evidence = _profile_transformation_csv(source, null_token=None,
                    max_bytes=max_total_bytes, budget=budget)
                draft = BehaviorPolicy.model_validate({"schema_version": "0.1", "seed": seed,
                    "schema_fingerprint": transformation_schema_fingerprint(evidence),
                    "fields": [{"entity": entity.name, "field": field.name,
                                "sensitivity": "unknown", "behavior": {"action": "drop"}}
                               for entity in evidence.entities for field in entity.fields]})
                data = dump_behavior_policy_yaml(draft, max_bytes=max_total_bytes, budget=budget)
                consumed += len(data)
                limit.check(consumed)
                captured[item.policy] = data
    except (GenerationLimitError, TransformationLimitError):
        raise
    except (OSError, ValueError, TypeError, AttributeError, yaml.YAMLError):
        pass
    else:
        valid = True
    if not valid:
        raise TransformationBatchError("invalid transformation batch profile") from None
    # All writes confined to an owned temporary root. Existing policy/source
    # writers deliberately replace files and are not create-only APIs.
    with TemporaryDirectory(prefix="apa-fictional-profile-") as temporary:
        candidate_root = Path(temporary).resolve()
        for path, data in captured.items():
            budget.check("batch profile materialization")
            atomic_write_bytes(candidate_root / path, data)
        atomic_write_bytes(candidate_root / "batch.yaml", profile_yaml)
        batch = load_batch_profile(candidate_root, "batch.yaml",
            max_total_bytes=max_total_bytes, max_review_bytes=max_review_bytes, budget=budget)
        yield candidate_root, batch
'''

_QUERY_SHA256 = 'ab4db2e063ffcb709de95646a483e27782670003d8ad660cf31b98d78326cfbc'
_PROFILE_SHA256 = '2aa3f1c3bc69bfbd6c35cf5197ef9e746a11515aa57aee8ffd5eed85e6433105'


def _oracle(text, module, name):
    namespace = dict(vars(module))
    exec(compile(text, "<pinned-query-accounting>", "exec"), namespace)
    return namespace[name]


def test_frozen_callers_are_complete_and_source_bound():
    assert hashlib.sha256(_QUERY_SOURCE.encode()).hexdigest() == _QUERY_SHA256
    assert hashlib.sha256(_PROFILE_SOURCE.encode()).hexdigest() == _PROFILE_SHA256
    assert _QUERY_SOURCE.startswith("@contextmanager\ndef _temporary_query_batch_profile(")
    assert _PROFILE_SOURCE.startswith("@contextmanager\ndef temporary_batch_profile(")


class _ObservedBudget(GenerationBudget):
    def __init__(self, events, now):
        super().__init__(10, clock=lambda: now[0])
        self.events = events

    def check(self, stage):
        self.events.append(("budget", stage))
        super().check(stage)


def _observe(tmp_path, monkeypatch, adapter, case, *, legacy, handoff_only=False):
    profile, bindings, captures = fixture(tmp_path, adapter)
    if case == "valid":
        bindings = dict(reversed(tuple(bindings.items())))
    if case == "mixed":
        item = profile.inputs[1]
        bindings.pop(item.source)
        item.source = "local.csv"
        source = SnapshotPart("source", item.entity, b"label,measured\nalpha,2\nbeta,1\n")
        (tmp_path / item.source).write_bytes(source.payload)
        policy_path = tmp_path / item.policy
        policy = load_behavior_policy_yaml(policy_path.read_bytes(),
            max_bytes=65536, budget=GenerationBudget(5)).model_copy(update={"input_format": "csv"})
        evidence = _profile_transformation_source(source, policy,
            max_bytes=65536, budget=GenerationBudget(5))
        policy = policy.model_copy(update={"schema_fingerprint": transformation_schema_fingerprint(evidence)})
        policy_path.write_bytes(dump_behavior_policy_yaml(policy,
            max_bytes=65536, budget=GenerationBudget(5)))
    elif case == "repeated_policy":
        first, second = profile.inputs
        second.entity, second.policy = first.entity, first.policy
        bindings[second.source] = bindings[first.source]
    policy_total = sum(len((tmp_path / item.policy).read_bytes())
                       for item in profile.inputs if item.source in bindings)
    source_total = sum(len(captures[binding.request.entity_name].payload) for binding in bindings.values())
    cap = 65536
    if case in {"allocation_fit", "allocation_over"}:
        cap = policy_total + source_total
        bindings = {path: replace(binding, max_bytes=len(captures[binding.request.entity_name].payload))
                    for path, binding in bindings.items()}
        if case == "allocation_over":
            last = next(reversed(bindings))
            bindings[last] = replace(bindings[last], max_bytes=bindings[last].max_bytes + 1)
    elif case in {"policy_fit", "policy_over"}:
        cap = policy_total - (case == "policy_over")
        bindings = {path: replace(binding, max_bytes=1) for path, binding in bindings.items()}
    before = {path.name: path.read_bytes() for path in tmp_path.iterdir() if path.is_file()}
    events, now, parsed, owned = [], [0.0], [], []
    real_read = workflow.read_mapping_snapshot
    real_load = workflow.load_behavior_policy_yaml

    def read(root, path, **kwargs):
        events.append(("read", path, kwargs.get("consumed_bytes", 0)))
        return real_read(root, path, **kwargs)

    def load(*args, **kwargs):
        result = real_load(*args, **kwargs)
        parsed.append(result)
        events.append(("policy", len(parsed)))
        if case == "deadline" and len(parsed) == len(bindings):
            now[0] = 11.0
        return result

    def capture(binding, *, max_seconds):
        events.append(("capture", binding.request.entity_name, max_seconds))
        if case == "capture_exception" and sum(event[0] == "capture" for event in events) == 2:
            raise RuntimeError("fictional capture failure")
        if case == "policy_change":
            path = tmp_path / profile.inputs[0].policy
            path.write_bytes(path.read_bytes() + b"\n")
        return captures[binding.request.entity_name]

    @contextmanager
    def handoff(root, current_profile, **kwargs):
        sources = kwargs["_captured_query_sources"]
        policies = kwargs["_captured_query_policies"]
        events.append(("handoff", tuple((path, part.name, len(part.payload)) for path, part in sources.items()),
                       tuple((path, hashlib.sha256(data).hexdigest()) for path, data in policies.items())))
        yield root, None

    with monkeypatch.context() as patch:
        patch.setattr(workflow, "read_mapping_snapshot", read)
        patch.setattr(batch_profile, "read_mapping_snapshot", read)
        patch.setattr(workflow, "load_behavior_policy_yaml", load)
        module = ("transformation_postgres_capture._capture_configured_postgres"
                  if adapter is SqlQueryAdapter.POSTGRES
                  else "transformation_trino_stream._capture_configured_trino")
        patch.setattr(f"test_data_agent.io.{module}", capture)
        materialize = (_oracle(_PROFILE_SOURCE, batch_profile, "temporary_batch_profile")
                       if legacy else batch_profile.temporary_batch_profile)
        patch.setattr(workflow, "temporary_batch_profile", handoff if handoff_only else materialize)
        call = (_oracle(_QUERY_SOURCE, workflow, "_temporary_query_batch_profile")
                if legacy else workflow._temporary_query_batch_profile)
        try:
            with call(tmp_path, profile, queries=bindings, max_total_bytes=cap,
                      max_review_bytes=32768, budget=_ObservedBudget(events, now)) as (root, batch):
                if not handoff_only:
                    owned.append(root)
                    assert root != tmp_path and root.is_dir()
                    events.append(("materialized", batch.snapshot_sha256,
                        tuple(sorted((str(path.relative_to(root)), hashlib.sha256(path.read_bytes()).hexdigest())
                                     for path in root.rglob("*") if path.is_file()))))
                if case == "consumer_failure":
                    raise RuntimeError("fictional consumer failure")
            outcome = ("success",)
        except (GenerationLimitError, TransformationLimitError, TransformationBatchError, RuntimeError) as error:
            outcome = (type(error).__name__, str(error))
            if isinstance(error, TransformationLimitError):
                outcome += (error.dimension.value, error.amount, error.limit, error.origin, error.code)
    assert all(not path.exists() for path in owned)
    after = {path.name: path.read_bytes() for path in tmp_path.iterdir() if path.is_file()}
    if case != "policy_change":
        assert after == before
    assert not list(tmp_path.glob("*.query"))
    return outcome, events, policy_total, cap


@pytest.mark.parametrize("adapter", list(SqlQueryAdapter))
@pytest.mark.parametrize("case", ["valid", "mixed", "policy_change", "capture_exception", "consumer_failure", "deadline"])
def test_materialization_error_deadline_and_cleanup_match(tmp_path, monkeypatch, adapter, case):
    observations = []
    for legacy in (True, False):
        root = tmp_path / str(legacy)
        root.mkdir()
        observations.append(_observe(root, monkeypatch, adapter, case, legacy=legacy))
    assert observations[0] == observations[1]
    outcome, events, _, _ = observations[1]
    captures = [event for event in events if event[0] == "capture"]
    assert len(captures) == (0 if case == "deadline" else 1 if case == "mixed" else 2)
    assert outcome[0] == ({"valid": "success", "mixed": "success", "policy_change": "TransformationBatchError",
        "capture_exception": "TransformationBatchError", "consumer_failure": "RuntimeError",
        "deadline": "GenerationLimitError"}[case])
    first_capture = next((index for index, event in enumerate(events) if event[0] == "capture"), len(events))
    assert sum(event[0] == "policy" for event in events[:first_capture]) == (1 if case == "mixed" else 2)


@pytest.mark.parametrize("adapter", list(SqlQueryAdapter))
@pytest.mark.parametrize("case", ["allocation_fit", "allocation_over", "policy_fit", "policy_over", "repeated_policy"])
def test_policy_and_source_allocations_match_at_exact_boundaries(tmp_path, monkeypatch, adapter, case):
    observations = []
    for legacy in (True, False):
        root = tmp_path / str(legacy)
        root.mkdir()
        observations.append(_observe(root, monkeypatch, adapter, case, legacy=legacy, handoff_only=True))
    assert observations[0] == observations[1]
    outcome, events, policy_total, cap = observations[1]
    reads = [event for event in events if event[0] == "read"]
    captures = [event for event in events if event[0] == "capture"]
    assert len(reads) == 2
    assert len(captures) == ({"allocation_fit": 2, "allocation_over": 1,
                             "policy_fit": 0, "policy_over": 0, "repeated_policy": 2}[case])
    if case in {"allocation_fit", "repeated_policy"}:
        assert outcome == ("success",)
    elif case == "policy_over":
        assert outcome[0] == "TransformationLimitError"
        assert outcome[2:] == ("max_total_input_bytes", policy_total, cap, "batch_input_run", "limit_exceeded")
    else:
        assert outcome == ("TransformationBatchError", "invalid common SQL capture")
    if case == "repeated_policy":
        assert [event[1] for event in reads] == ["policy0.yaml", "policy0.yaml"]
        assert reads[1][2] * 2 == policy_total
