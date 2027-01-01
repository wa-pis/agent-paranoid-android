"""Fictional differential reference policy, complete pinned caller oracles."""

from copy import deepcopy
from dataclasses import fields, is_dataclass
from hashlib import sha256
from pathlib import Path
from types import FunctionType, SimpleNamespace

import pytest
import yaml
from pydantic import BaseModel

from test_data_agent.core import transformation_approval as approval
from test_data_agent.core import transformation_policy as policy_module
from test_data_agent.io import transformation_source as source
from test_data_agent.core.dataset import DatasetProfile
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.core.transformation_limits import EffectiveInputLimit, InputDimension, TransformationLimitError
from test_data_agent.core.transformation_snapshot import SnapshotPart
from test_data_agent.io.mapping_snapshot import MappingSnapshot


# Complete pinned functions from f99231876089c4b24c5e58fefb0546b99d16731e.
# Runtime tests never invoke Git or depend on an external checkout.
_APPROVAL_SHA256 = '890630f716c5d6ed4820b3373af72d4e6a3eedc3f70d7e1d945e4275c53d4789'
_APPROVAL_LINES = 180
_APPROVAL_SOURCE = '''def prepare_approval_request(
    policy_yaml: bytes,
    evidence_json: bytes,
    external_parts: Sequence[SnapshotPart],
    *,
    max_total_bytes: int,
    max_review_bytes: int,
    budget: GenerationBudget,
) -> ApprovalRequest:
    """Bind displayed actions, full policy/evidence and exact referenced bytes."""
    try:
        budget.check("transformation approval material")
        if (
            type(policy_yaml) is not bytes or type(evidence_json) is not bytes
            or type(max_total_bytes) is not int or max_total_bytes < 1
            or type(max_review_bytes) is not int or max_review_bytes < 1
            or len(external_parts) > 3 * DEFAULT_MAX_INPUT_COLUMNS
            or any(not isinstance(part, SnapshotPart) or type(part.payload) is not bytes
                   for part in external_parts)
        ):
            raise ValueError
        run_limit = EffectiveInputLimit(InputDimension.TOTAL_BYTES, max_total_bytes, "snapshot_run")
        material_bytes = len(policy_yaml) + len(evidence_json) + sum(len(part.payload) for part in external_parts)
        run_limit.check(len(policy_yaml))
        policy = load_behavior_policy_yaml(policy_yaml, max_bytes=max_total_bytes, budget=budget)
        total_limit = resolve_input_limit(InputDimension.TOTAL_BYTES, policy.resource_limits, os.environ)
        total_limit.check(material_bytes)
        run_limit.check(material_bytes)
        profile = DatasetProfile.model_validate_json(evidence_json)
        review = render_policy_review(policy, profile, max_bytes=max_review_bytes)
        mapping_refs: set[str] = set()
        generation_refs: set[str] = set()
        for domain in policy.domains:
            if isinstance(domain.mapping, CsvMapping):
                mapping_refs.add(domain.mapping.path)
        if policy.file_text_mapping is not None:
            mapping_refs.add(policy.file_text_mapping.path)
        for decision in policy.fields:
            action = decision.behavior
            if isinstance(action, SynthesizeAction):
                generation_refs.add(action.generation_policy_ref)
            elif isinstance(action, SubstituteAction):
                if isinstance(action.mapping, CsvMapping):
                    mapping_refs.add(action.mapping.path)
                if isinstance(action.unmatched, SynthesizeAction):
                    generation_refs.add(action.unmatched.generation_policy_ref)
            elif isinstance(action, ReplaceTextAction):
                if action.mapping is not None:
                    mapping_refs.add(action.mapping.path)
                if isinstance(action.unmatched, SynthesizeAction):
                    generation_refs.add(action.unmatched.generation_policy_ref)
        actual_mappings = {part.name for part in external_parts if part.kind == "mapping"}
        actual_generation = {part.name for part in external_parts if part.kind == "generation_policy"}
        if mapping_refs != actual_mappings or generation_refs != actual_generation:
            raise ValueError
        fields = {(entity.name, field.name): field for entity in profile.entities for field in entity.fields}
        for decision in policy.fields:
            if decision.decimal_type is not None:
                identity = (decision.entity, decision.field)
                fields[identity] = fields[identity].model_copy(update={
                    "data_type": FieldType.DECIMAL, "decimal_precision": decision.decimal_type.precision,
                    "decimal_scale": decision.decimal_type.scale})

        def shapes(ordered: Sequence[FieldProfile]) -> tuple[tuple[int, int] | None, ...]:
            return tuple((field.decimal_precision, field.decimal_scale)
                         if field.decimal_precision is not None and field.decimal_scale is not None
                         else None for field in ordered)
        generation_specs = {
            part.name: load_generation_policy_yaml(part.payload, max_bytes=max_total_bytes, budget=budget)
            for part in external_parts if part.kind == "generation_policy"
        }
        for decision in policy.fields:
            action = decision.behavior
            synthesis = (action if isinstance(action, SynthesizeAction) else
                         action.unmatched if isinstance(action, (SubstituteAction, ReplaceTextAction)) else None)
            if not isinstance(synthesis, SynthesizeAction):
                continue
            budget.check("generation policy binding")
            spec = generation_specs[synthesis.generation_policy_ref]
            targets = [field for entity in spec.entities if entity.name == decision.entity
                       for field in entity.fields if field.name == decision.field]
            source_field = fields[(decision.entity, decision.field)]
            expected_type = FieldType.DECIMAL if decision.decimal_type is not None else source_field.data_type
            if len(targets) != 1 or targets[0].data_type != expected_type:
                raise ValueError
            if decision.decimal_type is not None:
                distribution = targets[0].typed_distribution
                if (not isinstance(distribution, DecimalRangeDistribution)
                        or distribution.precision != decision.decimal_type.precision
                        or distribution.scale != decision.decimal_type.scale):
                    raise ValueError
        domains = {domain.name: domain.mapping for domain in policy.domains}
        mapping_bytes = {part.name: part.payload for part in external_parts if part.kind == "mapping"}
        if policy.file_text_mapping is not None:
            compile_text_replacement_table(
                mapping_bytes[policy.file_text_mapping.path], policy.file_text_mapping, budget=budget,
            )
        domain_members: dict[str, dict[str, dict[int, tuple[FieldProfile, bool]]]] = {}
        for decision in policy.fields:
            action = decision.behavior
            if isinstance(action, ReplaceTextAction):
                if action.mapping is not None:
                    compile_text_replacement_table(
                        mapping_bytes[action.mapping.path], action.mapping, budget=budget,
                    )
                continue
            if not isinstance(action, SubstituteAction):
                continue
            field = fields[(decision.entity, decision.field)]
            if isinstance(action.mapping, DomainMapping):
                component = action.mapping.component
                members = domain_members.setdefault(action.mapping.name, {}).setdefault(decision.entity, {})
                position = component if component is not None else 0
                if position in members:
                    raise ValueError
                members[position] = (field, component is not None)
                continue
            mapping = action.mapping
            if isinstance(mapping, InlineMapping):
                typed = validate_inline_scalar_mapping(
                    mapping, data_types=(field.data_type,), nullable=(field.nullable,),
                    decimal_shapes=shapes((field,)),
                )
            elif isinstance(mapping, CsvMapping):
                parsed = parse_csv_mapping_bytes(
                    mapping_bytes[mapping.path], mapping, budget=budget, max_bytes=max_total_bytes,
                )
                typed = normalize_csv_mapping(
                    parsed, data_types=(field.data_type,), nullable=(field.nullable,), budget=budget,
                    decimal_shapes=shapes((field,)),
                )
            else:
                raise ValueError
            _reject_identity_components(typed, (field.data_type,))
        for name, mapping in domains.items():
            groups = domain_members.get(name)
            if not groups:
                raise ValueError
            width = len(mapping.entries[0].original) if isinstance(mapping, InlineMapping) else len(mapping.source_columns)
            expected = set(range(width))
            parsed = (mapping if isinstance(mapping, InlineMapping) else parse_csv_mapping_bytes(
                mapping_bytes[mapping.path], mapping, budget=budget, max_bytes=max_total_bytes,
            ))
            shared_types: tuple[FieldType, ...] | None = None
            shared_shapes: tuple[tuple[int, int] | None, ...] | None = None
            for members in groups.values():
                if set(members) != expected or (width > 1 and any(not explicit for _, explicit in members.values())):
                    raise ValueError
                ordered = [members[index][0] for index in range(width)]
                data_types = tuple(field.data_type for field in ordered)
                nullable = tuple(field.nullable for field in ordered)
                if shared_types is not None and data_types != shared_types:
                    raise ValueError
                if shared_shapes is not None and shapes(ordered) != shared_shapes:
                    raise ValueError
                shared_types = data_types
                shared_shapes = shapes(ordered)
                typed = (validate_inline_scalar_mapping(parsed, data_types=data_types, nullable=nullable,
                                                       decimal_shapes=shapes(ordered))
                         if isinstance(mapping, InlineMapping) else
                         normalize_csv_mapping(parsed, data_types=data_types, nullable=nullable, budget=budget,
                                               decimal_shapes=shapes(ordered)))
                _reject_identity_components(typed, data_types)
        parts = (
            SnapshotPart("review", "display", review),
            SnapshotPart("policy", "behavior.yaml", policy_yaml),
            SnapshotPart("evidence", "profile.json", evidence_json),
            *external_parts,
        )
        complete_bytes = sum(len(part.payload) for part in parts)
        total_limit.check(complete_bytes)
        run_limit.check(complete_bytes)
        digest = snapshot_identity(parts, max_total_bytes=max_total_bytes)
        budget.check("transformation approval material")
        return ApprovalRequest(review, parts, digest)
    except TransformationLimitError:
        raise
    except (ValueError, TypeError, AttributeError):
        pass
    raise_detached(ApprovalMaterialError("invalid transformation approval material"))
'''

_LOADER_SHA256 = '7e1620b805a67342ba7b76e55ced6d513791cb29cbce38a4453fcb7397486e75'
_LOADER_LINES = 45
_LOADER_SOURCE = '''def load_policy_references(
    policy: BehaviorPolicy, policy_root: Path, *, max_bytes: int, budget: GenerationBudget,
    total_limit: EffectiveInputLimit | None = None, consumed_bytes: int = 0,
) -> tuple[SnapshotPart, ...]:
    """Load the exact restricted mapping/generation references of a draft."""
    try:
        if type(max_bytes) is not int or max_bytes < 0 or max_bytes == 0 and total_limit is None:
            raise ValueError
        policy = parse_behavior_policy(policy)
        remaining = max_bytes
        mapping_paths = {domain.mapping.path for domain in policy.domains
                         if isinstance(domain.mapping, CsvMapping)}
        if policy.file_text_mapping is not None:
            mapping_paths.add(policy.file_text_mapping.path)
        generation_paths: set[str] = set()
        for decision in policy.fields:
            action = decision.behavior
            if isinstance(action, SynthesizeAction):
                generation_paths.add(action.generation_policy_ref)
            elif isinstance(action, SubstituteAction):
                if isinstance(action.mapping, CsvMapping):
                    mapping_paths.add(action.mapping.path)
                if isinstance(action.unmatched, SynthesizeAction):
                    generation_paths.add(action.unmatched.generation_policy_ref)
            elif isinstance(action, ReplaceTextAction):
                if action.mapping is not None:
                    mapping_paths.add(action.mapping.path)
                if isinstance(action.unmatched, SynthesizeAction):
                    generation_paths.add(action.unmatched.generation_policy_ref)
        if len(mapping_paths) + len(generation_paths) > 3 * DEFAULT_MAX_INPUT_COLUMNS:
            raise ValueError
        referenced_parts: list[SnapshotPart] = []
        for kind, paths in (("mapping", mapping_paths), ("generation_policy", generation_paths)):
            for path in sorted(paths):
                snapshot = read_mapping_snapshot(
                    policy_root, path, max_bytes=remaining, budget=budget,
                    total_limit=total_limit, consumed_bytes=consumed_bytes + max_bytes - remaining,
                )
                remaining -= len(snapshot.payload)
                referenced_parts.append(SnapshotPart(kind, path, snapshot.payload))
        return tuple(referenced_parts)
    except TransformationLimitError:
        raise
    except (OSError, ValueError, TypeError, AttributeError):
        raise TransformationSourceError("invalid transformation references") from None
'''

def _oracle(text, module, name):
    namespace = dict(vars(module))
    exec(compile(text, "<pinned-reference-caller>", "exec"), namespace)
    return namespace[name]


_OLD_APPROVAL = _oracle(_APPROVAL_SOURCE, approval, "prepare_approval_request")
_OLD_LOADER = _oracle(_LOADER_SOURCE, source, "load_policy_references")


def _snapshot(value):
    if isinstance(value, BaseModel):
        return type(value), _snapshot(value.model_dump(mode="python"))
    if is_dataclass(value) and not isinstance(value, type):
        return type(value), tuple((item.name, _snapshot(getattr(value, item.name))) for item in fields(value))
    if isinstance(value, dict):
        return type(value), tuple((_snapshot(key), _snapshot(item)) for key, item in value.items())
    if isinstance(value, (tuple, list)):
        return type(value), tuple(map(_snapshot, value))
    if isinstance(value, float):
        return type(value), value.hex()
    return type(value), value


def _error(error):
    if error is None:
        return None
    return (type(error), _snapshot(error.args), _error(error.__cause__),
            _error(error.__context__), error.__suppress_context__)


def _observe(function, *args, **kwargs):
    try:
        raise ArithmeticError("fictional ambient boundary")
    except ArithmeticError:
        try:
            return "ok", _snapshot(function(*args, **kwargs))
        except Exception as error:
            return "error", _error(error)


def _clone(function, overrides):
    clone = FunctionType(function.__code__, dict(function.__globals__, **overrides),
                         function.__name__, function.__defaults__)
    clone.__kwdefaults__ = function.__kwdefaults__
    return clone


def _csv(path):
    return dict(kind="csv", path=path, source_columns=["old"], replacement_columns=["new"])


def _material(kind="csv", fallback="reject", *, global_map=False):
    profile = DatasetProfile.model_validate({"entities": [{"name": "items", "row_count": 1,
        "fields": [{"name": "code", "data_type": "string"}]}]})
    if global_map and not kind.startswith("replace"):
        profile.entities[0].fields.append(profile.entities[0].fields[0].model_copy(update={"name": "other"}))
    preserve = dict(action="preserve", authorization_ref="fictional-private-ref",
                    comment="Reviewed fictional code")
    synthesis = dict(action="synthesize", generation_policy_ref="generation.yaml")
    unmatched = dict(action="reject") if fallback == "reject" else preserve if fallback == "preserve" else synthesis
    inline = dict(kind="inline", entries=[dict(original=["fictional-a"], replacement=["synthetic-b"])])
    mapping = _csv("mapping.csv") if "csv" in kind else inline
    domains = []
    if kind.startswith("domain"):
        domains = [dict(name="shared", mapping=mapping)]
        mapping = dict(kind="domain", name="shared")
    if kind in {"drop", "preserve", "synthesize"}:
        action = dict(action="drop") if kind == "drop" else preserve if kind == "preserve" else synthesis
    elif kind.startswith("replace"):
        action = dict(action="replace_text", unmatched=unmatched)
        if kind == "replace_csv":
            action["mapping"] = _csv("mapping.csv")
    else:
        action = dict(action="substitute", mapping=mapping, unmatched=unmatched)
    policy = dict(schema_version="0.1", seed=7,
        schema_fingerprint=policy_module.transformation_schema_fingerprint(profile), domains=domains,
        fields=[dict(entity="items", field="code", sensitivity="non_sensitive", behavior=action)])
    if global_map or kind == "replace_none":
        policy["file_text_mapping"] = _csv("global.csv")
    if global_map and not kind.startswith("replace"):
        policy["fields"].append(dict(entity="items", field="other", sensitivity="non_sensitive",
                                     behavior=dict(action="replace_text")))
    files = {"mapping.csv": b"old,new\nfictional-a,synthetic-b\n",
             "global.csv": b"old,new\nfictional-x,synthetic-y\n",
             "generation.yaml": yaml.safe_dump(dict(schema_version="1.1", entities=[
                 dict(name="items", row_count=1, fields=[dict(name="code", data_type="string")])])).encode()}
    return policy, profile.model_dump_json().encode(), files


def _references(raw):
    """Explicit expected dependency inventory for fictional material only."""
    action = raw["fields"][0]["behavior"]
    mappings = {"global.csv"} if raw.get("file_text_mapping") else set()
    if raw.get("domains") and raw["domains"][0]["mapping"]["kind"] == "csv":
        mappings.add("mapping.csv")
    if action.get("mapping", {}).get("kind") == "csv":
        mappings.add("mapping.csv")
    generation = {"generation.yaml"} if (action["action"] == "synthesize"
        or action.get("unmatched", {}).get("action") == "synthesize") else set()
    return mappings, generation


def _parts(raw, files):
    mapping, generation = _references(raw)
    source_bytes = b"code\nfictional-a\n" if len(raw["fields"]) == 1 else b"code,other\nfictional-a,fictional-x\n"
    return (SnapshotPart("source", "items", source_bytes),
        *(SnapshotPart("mapping", name, files[name]) for name in sorted(mapping)),
        *(SnapshotPart("generation_policy", name, files[name]) for name in sorted(generation)))


class _Events:
    def __init__(self, failure=None):
        self.trace, self.counts, self.failure = [], {}, failure

    def record(self, name, *args):
        self.trace.append((name, *args))
        self.counts[name] = self.counts.get(name, 0) + 1
        if self.failure and (name, self.counts[name]) == self.failure[:2]:
            kind = self.failure[2]
            error = (TransformationLimitError(InputDimension.TOTAL_BYTES, 11, 10, "snapshot_run")
                if kind is TransformationLimitError else kind("fictional injected failure"))
            error.__cause__ = LookupError("fictional injected cause")
            error.__suppress_context__ = True
            raise error


class _Budget(GenerationBudget):
    def __init__(self, events):
        super().__init__(5)
        self.events = events

    def check(self, stage="generation"):
        self.events.record("budget", stage)
        return super().check(stage)


class _Limit:
    def __init__(self, limit, events):
        self.limit, self.events = limit, events

    def check(self, amount, *, requested=False):
        self.events.record("limit", self.limit.dimension.value, self.limit.origin, amount, requested)
        return self.limit.check(amount, requested=requested)

    def __getattr__(self, name):
        return getattr(self.limit, name)


def _traced_approval(function, events, policy_override=None):
    overrides = {}
    for name in ("load_behavior_policy_yaml", "render_policy_review", "load_generation_policy_yaml",
                 "compile_text_replacement_table", "parse_csv_mapping_bytes", "normalize_csv_mapping",
                 "validate_inline_scalar_mapping", "_reject_identity_components", "snapshot_identity"):
        actual = function.__globals__[name]

        def wrapped(*args, _name=name, _actual=actual, **kwargs):
            events.record(_name)
            if policy_override is not None and _name == "load_behavior_policy_yaml":
                return policy_override
            if policy_override is not None and _name == "render_policy_review":
                return b"fictional review"
            return _actual(*args, **kwargs)
        overrides[name] = wrapped
    def resolve(*args, **kwargs):
        events.record("resolve_input_limit")
        return _Limit(approval.resolve_input_limit(*args, **kwargs), events)
    def effective(*args, **kwargs):
        events.record("effective_input_limit")
        return _Limit(EffectiveInputLimit(*args, **kwargs), events)
    def profile(payload):
        events.record("profile")
        return DatasetProfile.model_validate_json(payload)
    overrides.update(resolve_input_limit=resolve, EffectiveInputLimit=effective,
                     DatasetProfile=SimpleNamespace(model_validate_json=profile))
    return _clone(function, overrides)


def _traced_loader(function, events, files, policy_override=None):
    def parse(value):
        events.record("parse_behavior_policy")
        return source.parse_behavior_policy(value) if policy_override is None else policy_override
    def read(root, path, *, max_bytes, budget, total_limit, consumed_bytes):
        events.record("read", str(root), path, max_bytes, consumed_bytes, _snapshot(total_limit))
        budget.check("fictional snapshot")
        payload = files[path]
        if total_limit is not None:
            total_limit.check(consumed_bytes + len(payload))
        if len(payload) > max_bytes:
            raise ValueError("fictional bounded read")
        return MappingSnapshot(payload, sha256(payload).hexdigest())
    return _clone(function, dict(parse_behavior_policy=parse, read_mapping_snapshot=read))


def _approval_pair(raw, evidence, files, *, failure=None, parts=None, limits=None):
    payload = yaml.safe_dump(raw).encode() if not isinstance(raw, bytes) else raw
    original_parts = _parts(raw, files) if parts is None else parts
    limits = limits or dict(max_total_bytes=65536, max_review_bytes=32768)
    results, traces = [], []
    for function in (_OLD_APPROVAL, approval.prepare_approval_request):
        args = deepcopy((payload, evidence, original_parts))
        before = _snapshot(args)
        events = _Events(failure)
        results.append(_observe(_traced_approval(function, events), *args,
                                **limits, budget=_Budget(events)))
        assert _snapshot(args) == before
        traces.append(events.trace)
    assert results[0] == results[1]
    assert traces[0] == traces[1]
    return results[1], traces[1]


def _loader_pair(raw, files, *, failure=None, max_bytes=65536, consumed=0, total_limit=None):
    results, traces = [], []
    for function in (_OLD_LOADER, source.load_policy_references):
        material = deepcopy(raw)
        before = _snapshot(material)
        events = _Events(failure)
        results.append(_observe(_traced_loader(function, events, files), material,
            Path("/fictional/private"), max_bytes=max_bytes, budget=_Budget(events),
            consumed_bytes=consumed, total_limit=total_limit))
        assert _snapshot(material) == before
        traces.append(events.trace)
    assert results[0] == results[1]
    assert traces[0] == traces[1]
    return results[1], traces[1]


def test_complete_oracles_have_pinned_hashes_and_shared_class_identity():
    assert len(_APPROVAL_SOURCE.splitlines()) == _APPROVAL_LINES == 180
    assert len(_LOADER_SOURCE.splitlines()) == _LOADER_LINES == 45
    assert sha256(_APPROVAL_SOURCE.encode()).hexdigest() == _APPROVAL_SHA256
    assert sha256(_LOADER_SOURCE.encode()).hexdigest() == _LOADER_SHA256
    assert _OLD_APPROVAL.__globals__["ApprovalRequest"] is approval.ApprovalRequest
    assert _OLD_APPROVAL.__globals__["ApprovalMaterialError"] is approval.ApprovalMaterialError
    assert _OLD_LOADER.__globals__["SnapshotPart"] is source.SnapshotPart
    assert _OLD_LOADER.__globals__["TransformationSourceError"] is source.TransformationSourceError


_ACTIONS = ["drop", "preserve", "synthesize", "inline", "csv", "domain_inline",
            "domain_csv", "replace_none", "replace_csv"]


@pytest.mark.parametrize("kind", _ACTIONS)
@pytest.mark.parametrize("fallback", ["reject", "preserve", "synthesize"])
@pytest.mark.parametrize("global_map", [False, True])
def test_real_approval_and_public_loader_keep_all_action_reference_sets(kind, fallback, global_map, monkeypatch):
    raw, evidence, files = _material(kind, fallback, global_map=global_map)
    mappings, generation = _references(raw)
    parsed = policy_module.parse_behavior_policy(raw)
    assert policy_module._external_policy_references(parsed) == (mappings, generation)
    result, trace = _approval_pair(raw, evidence, files)
    assert result[0] == "ok"
    actual = approval.prepare_approval_request(yaml.safe_dump(raw).encode(), evidence, _parts(raw, files),
        max_total_bytes=65536, max_review_bytes=32768, budget=GenerationBudget(5))
    assert _snapshot(actual) == result[1]
    events = _Events()
    fake_read = _traced_loader(source.load_policy_references, events, files).__globals__["read_mapping_snapshot"]
    with monkeypatch.context() as patch:
        patch.setattr(source, "read_mapping_snapshot", fake_read)
        loaded = source.load_policy_references(parsed, Path("/fictional/private"),
            max_bytes=65536, budget=GenerationBudget(5))
    assert [(part.kind, part.name) for part in loaded] == [
        *(("mapping", name) for name in sorted(mappings)),
        *(("generation_policy", name) for name in sorted(generation))]
    assert trace[0] == ("budget", "transformation approval material")


@pytest.mark.parametrize("case", ["missing", "extra", "duplicate", "wrong_kind", "bad_policy",
    "bad_evidence", "bad_map", "bad_generation", "identity", "review_cap", "total_cap", "wrong_total", "wrong_review"])
def test_approval_shape_reference_review_and_limit_failures_preserve_order(case):
    raw, evidence, files = _material("csv", "synthesize", global_map=True)
    parts = _parts(raw, files)
    limits = dict(max_total_bytes=65536, max_review_bytes=32768)
    if case == "missing":
        parts = parts[:-1]
    elif case == "extra":
        parts += (SnapshotPart("mapping", "extra.csv", b"old,new\na,b\n"),)
    elif case == "duplicate":
        parts += (parts[-1],)
    elif case == "wrong_kind":
        parts = tuple(SnapshotPart("source" if p.kind == "mapping" else p.kind, p.name, p.payload) for p in parts)
    elif case == "bad_policy":
        raw = b"private: ["
    elif case == "bad_evidence":
        evidence = b"{fictional"
    elif case in {"bad_map", "identity", "bad_generation"}:
        name = "generation.yaml" if case == "bad_generation" else "global.csv"
        payload = b"private: [" if case == "bad_generation" else b"old,new\na,a\n" if case == "identity" else b"invalid"
        parts = tuple(SnapshotPart(p.kind, p.name, payload if p.name == name else p.payload) for p in parts)
    elif case == "review_cap":
        limits["max_review_bytes"] = 1
    elif case == "total_cap":
        limits["max_total_bytes"] = 1
    elif case == "wrong_total":
        limits["max_total_bytes"] = True
    else:
        limits["max_review_bytes"] = 0
    result, trace = _approval_pair(raw, evidence, files, parts=parts, limits=limits)
    assert result[0] == "error"
    if case in {"review_cap", "missing", "extra"}:
        assert ("render_policy_review",) in trace
        assert not any(event[0] == "load_generation_policy_yaml" for event in trace)


@pytest.mark.parametrize("max_bytes,consumed,total", [(65536, 0, None), (65536, 7, 65543),
    (0, 0, None), (-1, 0, None), (True, 0, None), (5, 0, None), (65536, 65535, 65536)])
def test_loader_preserves_sorted_kind_order_remaining_and_cumulative_limits(max_bytes, consumed, total):
    raw, _, files = _material("csv", "synthesize", global_map=True)
    limit = EffectiveInputLimit(InputDimension.TOTAL_BYTES, total, "snapshot_run") if total else None
    result, trace = _loader_pair(raw, files, max_bytes=max_bytes, consumed=consumed, total_limit=limit)
    reads = [event for event in trace if event[0] == "read"]
    if result[0] == "ok":
        assert [event[2] for event in reads] == ["global.csv", "mapping.csv", "generation.yaml"]
        used = 0
        for event in reads:
            assert event[3:5] == (max_bytes - used, consumed + used)
            used += len(files[event[2]])
    if type(max_bytes) is not int or max_bytes < 1:
        assert not reads


@pytest.mark.parametrize("failure_name", ["load_behavior_policy_yaml", "profile", "render_policy_review",
    "load_generation_policy_yaml", "compile_text_replacement_table", "parse_csv_mapping_bytes",
    "normalize_csv_mapping", "_reject_identity_components", "snapshot_identity", "budget", "limit"])
@pytest.mark.parametrize("kind", [ValueError, TypeError, RuntimeError, TransformationLimitError, GenerationLimitError])
def test_approval_dependency_failures_keep_complete_error_envelope_and_operation_order(failure_name, kind):
    raw, evidence, files = _material("csv", "synthesize", global_map=True)
    result, trace = _approval_pair(raw, evidence, files, failure=(failure_name, 1, kind))
    assert result[0] == "error"
    assert any(event[0] == failure_name for event in trace)


@pytest.mark.parametrize("failure_name,occurrence", [("parse_behavior_policy", 1), ("read", 1),
    ("read", 2), ("read", 3), ("budget", 1), ("budget", 2)])
@pytest.mark.parametrize("kind", [ValueError, TypeError, OSError, RuntimeError, TransformationLimitError, GenerationLimitError])
def test_loader_dependency_failures_keep_envelope_and_stop_before_later_capture(failure_name, occurrence, kind):
    raw, _, files = _material("csv", "synthesize", global_map=True)
    result, trace = _loader_pair(raw, files, failure=(failure_name, occurrence, kind))
    assert result[0] == "error"
    assert sum(event[0] == failure_name for event in trace) == occurrence


@pytest.mark.parametrize("raw", [None, {}, {"schema_version": "unknown"},
    dict(schema_version="0.1", seed=1, schema_fingerprint="0" * 64, fields=[]),
    dict(schema_version="0.1", seed=1, schema_fingerprint="0" * 64,
         fields=[dict(entity="items", field="code", sensitivity="unknown", behavior=None)])])
def test_public_loader_rejects_null_unknown_and_malformed_policy_before_read(raw):
    result, trace = _loader_pair(raw, {})
    assert result[0] == "error"
    assert trace == [("parse_behavior_policy",)]


@pytest.mark.parametrize("action_type", [policy_module.SubstituteAction, policy_module.ReplaceTextAction])
@pytest.mark.parametrize("mode", ["alternate", "raise_second", "mutate"])
@pytest.mark.parametrize("caller", ["approval", "loader"])
def test_frozen_action_getters_preserve_repeated_access_errors_and_mutation(action_type, mode, caller):
    results, traces = [], []
    for function in ((_OLD_APPROVAL, approval.prepare_approval_request) if caller == "approval"
                     else (_OLD_LOADER, source.load_policy_references)):
        events = _Events()
        first = policy_module.SynthesizeAction(action="synthesize", generation_policy_ref="first.yaml")
        second = policy_module.SynthesizeAction(action="synthesize", generation_policy_ref="second.yaml")
        accesses = []

        class ChangingFallback(action_type):
            def __getattribute__(self, name):
                if name in {"mapping", "unmatched"}:
                    events.record("getter", name)
                if name == "unmatched":
                    accesses.append(name)
                    if mode == "raise_second" and len(accesses) == 2:
                        raise ValueError("fictional getter failure")
                    if mode == "alternate":
                        return first if len(accesses) == 1 else second
                    if mode == "mutate" and len(accesses) == 1:
                        object.__setattr__(self, "unmatched", second)
                        return first
                return super().__getattribute__(name)

        action = ChangingFallback.model_construct(action="substitute" if action_type is policy_module.SubstituteAction else "replace_text",
            mapping=policy_module.CsvMapping(**_csv("map.csv")), unmatched=first)
        private = SimpleNamespace(domains=(), file_text_mapping=None,
            fields=(SimpleNamespace(behavior=action),), resource_limits=None)
        files = {"map.csv": b"old,new\na,b\n", "first.yaml": b"fictional", "second.yaml": b"fictional"}
        if caller == "loader":
            result = _observe(_traced_loader(function, events, files, private), private,
                Path("/fictional/private"), max_bytes=100, budget=_Budget(events),
                total_limit=None, consumed_bytes=0)
        else:
            _, evidence, _ = _material()
            result = _observe(_traced_approval(function, events, private), b"fictional", evidence,
                (SnapshotPart("mapping", "map.csv", files["map.csv"]),
                 SnapshotPart("generation_policy", "second.yaml", files["second.yaml"])),
                max_total_bytes=65536, max_review_bytes=32768, budget=_Budget(events))
        results.append((result, object.__getattribute__(action, "unmatched").generation_policy_ref))
        traces.append(events.trace)
    assert results[0] == results[1]
    assert traces[0] == traces[1]
    assert traces[1].count(("getter", "unmatched")) >= 2


@pytest.mark.parametrize("action", [None, "unknown", SimpleNamespace(action="unknown"),
    policy_module.DropAction(action="drop"),
    policy_module.PreserveAction(action="preserve", authorization_ref="fictional", comment="Fictional review"),
    policy_module.DeriveAction.model_construct(action="derive", expression="base + 1", dependencies=("base",)),
    policy_module.SubstituteAction.model_construct(action="substitute", mapping=None, unmatched=None),
    policy_module.ReplaceTextAction.model_construct(action="replace_text", mapping=None, unmatched=None)])
def test_injected_malformed_and_nonreference_actions_keep_complete_loader_behavior(action):
    results, traces = [], []
    for function in (_OLD_LOADER, source.load_policy_references):
        events = _Events()
        private = SimpleNamespace(domains=(), file_text_mapping=None,
                                  fields=(SimpleNamespace(behavior=deepcopy(action)),))
        result = _observe(_traced_loader(function, events, {}, private), private,
            Path("/fictional/private"), max_bytes=100, budget=_Budget(events),
            total_limit=None, consumed_bytes=0)
        results.append(result)
        traces.append(events.trace)
    assert results[0] == results[1]
    assert traces[0] == traces[1] == [("parse_behavior_policy",)]
    assert results[1] == ("ok", (tuple, ()))


def test_unicode_sort_duplicates_and_overlapping_kind_paths_keep_separate_reads():
    raw, _, files = _material("csv", "synthesize", global_map=True)
    raw["fields"][0]["behavior"]["mapping"]["path"] = "z.csv"
    raw["fields"][0]["behavior"]["unmatched"]["generation_policy_ref"] = "a.csv"
    raw["file_text_mapping"]["path"] = "α.csv"
    raw["domains"] = [dict(name="unused", mapping=_csv("a.csv")),
                      dict(name="same_path", mapping=_csv("z.csv"))]
    files = {path: files["mapping.csv"] for path in ("a.csv", "z.csv", "α.csv")}
    result, trace = _loader_pair(raw, files, consumed=7)
    assert result[0] == "ok"
    reads = [event for event in trace if event[0] == "read"]
    assert [event[2] for event in reads] == ["a.csv", "z.csv", "α.csv", "a.csv"]
    assert [event[4] for event in reads] == [7 + index * len(files["a.csv"]) for index in range(4)]
    parsed = policy_module.parse_behavior_policy(raw)
    assert policy_module._external_policy_references(parsed) == ({"a.csv", "z.csv", "α.csv"}, {"a.csv"})


def test_approval_overlap_names_do_not_collapse_reference_kinds():
    raw, evidence, files = _material("csv", "synthesize")
    raw["fields"][0]["behavior"]["unmatched"]["generation_policy_ref"] = "mapping.csv"
    parts = (SnapshotPart("source", "items", b"code\nfictional-a\n"),
             SnapshotPart("mapping", "mapping.csv", files["mapping.csv"]),
             SnapshotPart("generation_policy", "mapping.csv", files["mapping.csv"]))
    result, trace = _approval_pair(raw, evidence, files, parts=parts)
    assert result[0] == "error"
    assert ("load_generation_policy_yaml",) in trace
    assert ("parse_csv_mapping_bytes",) not in trace


@pytest.mark.parametrize("mode", ["ordinary", "domain_second_error", "file_mutates_fields", "null_domains", "null_fields"])
def test_domain_file_and_policy_getters_preserve_errors_and_mutation_order(mode):
    results, traces = [], []
    for function in (_OLD_LOADER, source.load_policy_references):
        events = _Events()
        counts = []
        mapping = policy_module.CsvMapping(**_csv("map.csv"))

        class Domain:
            @property
            def mapping(self):
                events.record("getter", "domain.mapping")
                counts.append(1)
                if mode == "domain_second_error" and len(counts) == 2:
                    raise ValueError("fictional domain getter failure")
                return mapping

        class Policy:
            def __getattribute__(self, name):
                if name in {"domains", "file_text_mapping", "fields"}:
                    events.record("getter", name)
                if name == "file_text_mapping" and mode == "file_mutates_fields":
                    object.__setattr__(self, "fields", ())
                return object.__getattribute__(self, name)

        private = Policy()
        private.domains = None if mode == "null_domains" else (Domain(),)
        private.file_text_mapping = mapping
        private.fields = None if mode == "null_fields" else (SimpleNamespace(behavior=
            policy_module.SynthesizeAction(action="synthesize", generation_policy_ref="generation.yaml")),)
        files = {"map.csv": b"fictional", "generation.yaml": b"fictional"}
        result = _observe(_traced_loader(function, events, files, private), private,
            Path("/fictional/private"), max_bytes=100, budget=_Budget(events),
            total_limit=None, consumed_bytes=0)
        final_fields = object.__getattribute__(private, "fields")
        results.append((result, None if final_fields is None else len(final_fields)))
        traces.append(events.trace)
    assert results[0] == results[1]
    assert traces[0] == traces[1]
    if mode == "ordinary":
        assert traces[1][1:8] == [("getter", "domains"), ("getter", "domain.mapping"),
            ("getter", "domain.mapping"), ("getter", "file_text_mapping"),
            ("getter", "file_text_mapping"), ("getter", "fields"),
            next(event for event in traces[1] if event[0] == "read")]


def test_reference_count_refusal_precedes_first_capture_under_small_injected_bound():
    raw, _, files = _material("csv", "synthesize", global_map=True)
    raw["domains"] = [dict(name="unused", mapping=_csv("extra.csv"))]
    files["extra.csv"] = files["mapping.csv"]
    results, traces = [], []
    for function in (_OLD_LOADER, source.load_policy_references):
        events = _Events()
        clone = _traced_loader(function, events, files)
        clone.__globals__["DEFAULT_MAX_INPUT_COLUMNS"] = 1
        results.append(_observe(clone, raw, Path("/fictional/private"),
            max_bytes=100, budget=_Budget(events), total_limit=None, consumed_bytes=0))
        traces.append(events.trace)
    assert results[0] == results[1]
    assert results[1][0] == "error"
    assert traces[0] == traces[1] == [("parse_behavior_policy",)]


@pytest.mark.parametrize("case", ["review_before_missing", "references_before_bad_map", "generation_before_bad_map", "total_before_bad_yaml"])
def test_combined_failures_keep_first_validation_and_parser_order(case):
    raw, evidence, files = _material("csv", "synthesize", global_map=True)
    parts = _parts(raw, files)
    limits = dict(max_total_bytes=65536, max_review_bytes=32768)
    if case == "review_before_missing":
        parts = parts[:-1]
        limits["max_review_bytes"] = 1
    elif case == "references_before_bad_map":
        parts = tuple(p for p in parts if p.kind != "generation_policy")
        parts = tuple(SnapshotPart(p.kind, p.name, b"invalid" if p.kind == "mapping" else p.payload) for p in parts)
    elif case == "generation_before_bad_map":
        parts = tuple(SnapshotPart(p.kind, p.name, b"private: [" if p.kind != "source" else p.payload) for p in parts)
    else:
        raw = b"private: ["
        limits["max_total_bytes"] = 1
    result, trace = _approval_pair(raw, evidence, files, parts=parts, limits=limits)
    assert result[0] == "error"
    if case == "total_before_bad_yaml":
        assert ("load_behavior_policy_yaml",) not in trace
    elif case == "generation_before_bad_map":
        assert ("load_generation_policy_yaml",) in trace
        assert ("compile_text_replacement_table",) not in trace
    else:
        assert ("render_policy_review",) in trace
        assert ("load_generation_policy_yaml",) not in trace
        assert ("compile_text_replacement_table",) not in trace
