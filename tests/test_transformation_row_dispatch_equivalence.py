"""Bounded fictional private-row equivalence; no receipts or publication.

The full pre-refactor function below is a pinned differential oracle, not a
second hand-written dispatch. Direct prepared fixtures exercise its internal
contract after admission; they grant no preservation or public execution
permission. Existing interface tests retain the real admission/approval gates.
"""

import copy
import hashlib
import io
import random
from dataclasses import replace
from datetime import date
from decimal import Decimal
from importlib import import_module

import pytest
import yaml
from pydantic import ValidationError

from test_data_agent.core.field import FieldType
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.core.transformation_mapping import CsvMapping, InlineMapping
from test_data_agent.core.transformation_policy import (
    CsvNullSettings, DeriveAction, DropAction, ParquetOutput, PreserveAction,
    RejectUnmatched, ReplaceTextAction, SubstituteAction, SynthesizeAction,
    TemporalType, transformation_schema_fingerprint,
)
from test_data_agent.core.transformation_snapshot import SnapshotPart
from test_data_agent.core.transformation_yaml import load_behavior_policy_yaml
from test_data_agent.io.transformation_source import (
    _profile_transformation_source, prepare_csv_review_request,
)
from tests.test_transformation_execute import request

executor = import_module("test_data_agent.io.transformation_execute")
ORACLE_BASE = "796f0bdefb1a57d651947a8e79d602f6cff1ef33"
ORACLE_SHA256 = "2d686542d85a1c5a99ba55569d0234e1db03f438e3c573744a2f2e735ed8c069"
ORACLE_SOURCE = r'''def _transform_row(
    prepared: _PreparedExecution, row_index: int, row: dict[str, Any], *,
    names: tuple[str, ...], output_names: tuple[str, ...],
    execution_names: tuple[str, ...], budget: GenerationBudget,
) -> _TransformedRow:
    """Apply one row's ordered actions and guards without output admission."""
    policy = prepared.policy
    decimal_types = prepared.decimal_types
    field_types = prepared.field_types
    scalar = prepared.scalar
    file_table = prepared.file_table
    column_tables = prepared.column_tables
    substitutions = prepared.substitutions
    substitution_columns = prepared.substitution_columns
    actions = prepared.actions
    temporal_types = prepared.temporal_types
    generated = prepared.generated

    def preserved(name: str, original: str, action: PreserveAction) -> str:
        origins[name] = "replacement" if action.format_temporal else "original"
        if policy.output is not None:
            target = next(item for item in policy.output.fields if item.name == name)
            if target.type != field_types[name].value or target.temporal_type is not None:
                origins[name] = "replacement"
        if original == policy.csv_nulls.input_token:
            if policy.csv_nulls.output_token is None and policy.output is None:
                raise ValueError
            null_fields.add(name)
            return policy.csv_nulls.output_token or ""
        return temporal_types[name].render(original) if action.format_temporal else original

    def synthesized(action: SynthesizeAction, row_index: int, name: str, original: str) -> str:
        origins[name] = "synthetic"
        value = generated[action.generation_policy_ref][row_index][name]
        if value is None:
            if policy.csv_nulls.output_token is None and policy.output is None:
                raise ValueError
            null_fields.add(name)
            return policy.csv_nulls.output_token or ""
        rendered = str(value)
        if original != policy.csv_nulls.input_token and scalar(name, rendered) == scalar(name, original):
            # Owner-approved numeric zero coincidence: generation already ran.
            # Never applies to text/bool, mappings, preservation or whole rows.
            if (field_types[name] not in {FieldType.INTEGER, FieldType.FLOAT, FieldType.DECIMAL}
                    or scalar(name, rendered) != 0):
                raise ValueError
            coincident_zero_fields.add(name)
        return rendered

    mapped_fields: set[str] = set()
    origins = dict.fromkeys(execution_names, "replacement")
    null_fields: set[str] = set()
    coincident_zero_fields: set[str] = set()
    budget.check("CSV replacement")
    if set(row) != set(names) or any(type(value) is not str and not (policy.input_format != "csv" and (value is None or type(value) in (int, float, bool, Decimal, date, datetime))) for value in row.values()):
        raise ValueError
    for name in decimal_types:
        if row[name] != policy.csv_nulls.input_token:
            scalar(name, row[name])
    values: list[str] = []
    preserved_fields: set[str] = set()
    for name in execution_names:
        budget.check("CSV replacement cell")
        action = actions[name]
        if isinstance(action, DeriveAction):
            if null_fields.intersection(action.dependencies):
                raise ValueError
            transformed = dict(zip(execution_names, values))
            operands = {
                dependency: scalar(dependency, transformed[dependency])
                for dependency in action.dependencies}
            if name in decimal_types:
                shape = decimal_types[name]
                values.append(format(eval_exact_decimal(action.expression, operands,
                    precision=shape.precision, scale=shape.scale, budget=budget), "f"))
                continue
            if field_types[name] == FieldType.INTEGER:
                values.append(str(eval_exact_integer(action.expression, operands, budget=budget)))
                continue
            result = safe_eval(action.expression, operands)
            if type(result) not in (int, float) or not math.isfinite(result):
                raise ValueError
            values.append(str(float(result)))
            continue
        if isinstance(action, PreserveAction):
            preserved_fields.add(name)
            values.append(preserved(name, row[name], action))
            continue
        if isinstance(action, SynthesizeAction):
            values.append(synthesized(action, row_index, name, row[name]))
            continue
        if isinstance(action, SubstituteAction):
            key = tuple(None if row[column] == policy.csv_nulls.input_token else
                        format(scalar(column, row[column]), "f") if column in decimal_types
                        else scalar(column, row[column])
                        for column in substitution_columns[name])
            if key in substitutions[name]:
                mapped_fields.add(name)
                replacement = substitutions[name][key]
                if replacement is None:
                    if policy.csv_nulls.output_token is None and policy.output is None:
                        raise ValueError
                    null_fields.add(name)
                    replacement = policy.csv_nulls.output_token or ""
                values.append(replacement)
            elif isinstance(action.unmatched, PreserveAction):
                preserved_fields.add(name)
                values.append(preserved(name, row[name], action.unmatched))
            elif isinstance(action.unmatched, SynthesizeAction):
                values.append(synthesized(action.unmatched, row_index, name, row[name]))
            else:
                raise ValueError
            continue
        match = (match_scoped_text(matching_text(policy, name, row[name]), name, file_table, column_tables) if row[name] is not None else None)
        if match is not None:
            mapped_fields.add(name)
            values.append(match.replacement)
        elif isinstance(action, ReplaceTextAction) and isinstance(action.unmatched, PreserveAction):
            preserved_fields.add(name)
            values.append(preserved(name, row[name], action.unmatched))
        elif isinstance(action, ReplaceTextAction) and isinstance(action.unmatched, SynthesizeAction):
            values.append(synthesized(action.unmatched, row_index, name, row[name]))
        else:
            raise ValueError
    transformed = dict(zip(execution_names, values, strict=True))
    replaced = tuple(transformed[name] for name in output_names)
    if policy.output is None and policy.csv_nulls.output_token is not None and any(
            value == policy.csv_nulls.output_token and name not in null_fields
            for name, value in zip(output_names, replaced, strict=True)):
        raise ValueError
    for name in decimal_types:
        if name in transformed and name not in null_fields:
            scalar(name, transformed[name])
    if output_names == names and (tuple(None if name in null_fields else
            row[name] if name in coincident_zero_fields else value
            for name, value in zip(output_names, replaced, strict=True))
            == tuple(None if row[name] == policy.csv_nulls.input_token else row[name] for name in names)
            or preserved_fields | coincident_zero_fields == set(names)):
        raise ValueError
    if policy.input_format != "csv" and output_names == names and all(
            same_native_value(row[name], None if name in null_fields else value)
            for name, value in zip(output_names, replaced, strict=True)):
        raise ValueError
    if any(name not in mapped_fields and looks_sensitive_value(value)
           for name, value in zip(output_names, replaced, strict=True)):
        raise ValueError
    return _TransformedRow(replaced, null_fields, mapped_fields, origins)
'''


class RecordingBudget(GenerationBudget):
    """Use the real cooperative deadline check with a deterministic clock."""

    def __init__(self, trace, expire_at):
        self.trace = trace
        self.expire_at = expire_at
        self.check_count = 0
        super().__init__(5, clock=lambda: 6 if (
            self.expire_at is not None and self.check_count >= self.expire_at) else 0)

    def check(self, stage):
        self.check_count += 1
        self.trace.append(("budget", stage))
        super().check(stage)


def _exception(error):
    if error is None:
        return None
    return (type(error), error.args, _exception(error.__cause__),
            _exception(error.__context__), error.__suppress_context__,
            tuple(getattr(error, "__notes__", ())))


def _observe(prepared, row, *, oracle, names, output_names, execution_names,
             row_index, expire_at, fault):
    trace = []
    counts = {}

    def traced(label, function):
        def call(*args, **kwargs):
            trace.append((label, args, kwargs))
            counts[label] = counts.get(label, 0) + 1
            if fault is not None and fault[:2] == (label, counts[label]):
                try:
                    raise KeyError("fictional-cause")
                except KeyError as cause:
                    error = ValueError("fictional-row-failure")
                    error.add_note("fictional-note")
                    if len(fault) == 3:
                        raise error from cause
                    raise error
            return function(*args, **kwargs)
        return call

    scalar = traced("scalar", prepared.scalar)
    observed = replace(prepared, scalar=scalar)
    budget = RecordingBudget(trace, expire_at)
    with pytest.MonkeyPatch.context() as patches:
        for name in ("matching_text", "match_scoped_text", "same_native_value",
                     "looks_sensitive_value"):
            patches.setattr(executor, name, traced(name, getattr(executor, name)))
        if oracle:
            namespace = dict(vars(executor))
            exec(compile(ORACLE_SOURCE, "<pinned-transform-row>", "exec"), namespace)
            transform = namespace["_transform_row"]
        else:
            transform = executor._transform_row
        try:
            result = transform(observed, row_index, row, names=names,
                output_names=output_names, execution_names=execution_names, budget=budget)
        except Exception as error:
            outcome = ("error", _exception(error))
        else:
            assert type(result) is executor._TransformedRow
            outcome = ("result", result.values, result.null_fields,
                       result.mapped_fields, result.origins)
    return outcome, trace, budget._rule_evaluations


def _equivalent(prepared, row, *, names=("flag", "code"), output_names=None,
                execution_names=None, row_index=0, expire_at=None, fault=None):
    output_names = names if output_names is None else output_names
    execution_names = names if execution_names is None else execution_names
    before = copy.deepcopy((row, prepared.policy, prepared.generated,
                            prepared.substitutions, prepared.substitution_columns))
    actions_before = dict(prepared.actions)
    rng = random.getstate()
    arguments = dict(names=names, output_names=output_names,
        execution_names=execution_names, row_index=row_index, expire_at=expire_at, fault=fault)
    old = _observe(prepared, row, oracle=True, **arguments)
    new = _observe(prepared, row, oracle=False, **arguments)
    assert new == old
    assert random.getstate() == rng
    assert (row, prepared.policy, prepared.generated,
            prepared.substitutions, prepared.substitution_columns) == before
    assert prepared.actions == actions_before
    return new


def _preserve(*, temporal=False):
    return PreserveAction(action="preserve", format_temporal=temporal,
        authorization_ref="fictional-private-reference", comment="Fictional row unit fixture")


def _synthesize():
    return SynthesizeAction(action="synthesize", generation_policy_ref="fictional-policy")


def _substitute(unmatched=None):
    return SubstituteAction(action="substitute", mapping=InlineMapping.model_validate({
        "kind": "inline", "entries": [
            {"original": ["fictional-hit"], "replacement": ["fictional-mapped"]}]}),
        unmatched=RejectUnmatched() if unmatched is None else unmatched)


def _table(pairs):
    buffer = io.StringIO(newline="")
    import csv
    csv.writer(buffer).writerows([("old", "new"), *pairs])
    return executor.compile_text_replacement_table(buffer.getvalue().encode(),
        CsvMapping(kind="csv", path="fictional.csv", source_columns=("old",),
                   replacement_columns=("new",)), budget=GenerationBudget(5))


@pytest.fixture(scope="module")
def prepared_factory():
    """Real scalar closures from bounded CSV/Parquet admission, without preserve."""
    cache = {}

    def make(kind="string", input_format="csv"):
        key = (kind, input_format)
        if key not in cache:
            original = request()
            policy = yaml.safe_load(next(p.payload for p in original.parts if p.kind == "policy"))
            values = {
                "string": ["fictional-one", "fictional-two"], "integer": [1, 2], "float": [1.25, 2.5],
                "boolean": [True, False], "decimal": [Decimal("1.25"), Decimal("2.50")],
                "date": [date(2026, 1, 2), date(2026, 2, 3)],
            }[kind]
            replacements = {"string": ["first", "second"], "integer": [7, 8],
                "float": [7.5, 8.25], "boolean": [False, True],
                "decimal": ["7.50", "8.25"], "date": ["2027-03-04", "2027-04-05"]}[kind]
            policy["input_format"] = input_format
            policy["fields"][1]["behavior"] = {"action": "substitute", "mapping": {
                "kind": "inline", "entries": [
                    {"original": [str(a) if kind in {"decimal", "date"} else a],
                     "replacement": [b]} for a, b in zip(values, replacements, strict=True)]}}
            if kind == "boolean" and input_format == "csv":
                # CSV boolean substitution is rejected during real admission.
                policy["fields"][1]["behavior"] = {"action": "replace_text"}
            if kind == "decimal":
                policy["fields"][1]["decimal_type"] = {"precision": 5, "scale": 2}
            if input_format == "csv":
                rows = io.StringIO(newline="")
                import csv
                csv.writer(rows).writerows([("flag", "code"),
                    ("true", str(values[0]).lower() if kind == "boolean" else values[0]),
                    ("false", str(values[1]).lower() if kind == "boolean" else values[1])])
                source = SnapshotPart("source", "items", rows.getvalue().encode())
            else:
                pa = pytest.importorskip("pyarrow")
                pq = pytest.importorskip("pyarrow.parquet")
                buffer = io.BytesIO()
                column = pa.array(values, type=pa.decimal128(5, 2)) if kind == "decimal" else values
                pq.write_table(pa.table({"flag": ["true", "false"], "code": column}), buffer)
                source = SnapshotPart("source", "items", buffer.getvalue())
            parsed = load_behavior_policy_yaml(yaml.safe_dump(policy).encode(),
                max_bytes=8192, budget=GenerationBudget(5))
            profile = _profile_transformation_source(source, parsed,
                budget=GenerationBudget(5), max_bytes=8192)
            policy["schema_fingerprint"] = transformation_schema_fingerprint(profile)
            material = prepare_csv_review_request(yaml.safe_dump(policy).encode(), source,
                tuple(p for p in original.parts if p.kind == "mapping" and p.name == "all.csv"),
                max_total_bytes=8192, max_review_bytes=4096, budget=GenerationBudget(5))
            cache[key] = executor._prepare_execution(material, max_total_bytes=8192,
                max_review_bytes=4096, max_output_bytes=8192, budget=GenerationBudget(5),
                receipt_path=None, batch_receipt=None)
        stored = cache[key]
        return replace(stored, decimal_types=dict(stored.decimal_types),
            field_types=dict(stored.field_types), column_tables=dict(stored.column_tables),
            substitutions=copy.deepcopy(stored.substitutions),
            substitution_columns=dict(stored.substitution_columns), dropped=set(stored.dropped),
            actions=dict(stored.actions), temporal_types=dict(stored.temporal_types),
            generation_specs=copy.deepcopy(stored.generation_specs),
            generated=copy.deepcopy(stored.generated))

    return make


def _dispatch(prepared, action, *, generated="fictional-new", pairs=(), substitutions=None,
              input_token="\\N", output_token="\\N"):
    # Exercise the private admitted-row function directly; no issuer/consumer is mocked.
    policy = prepared.policy.model_copy(update={"csv_nulls": CsvNullSettings(
        input_token=input_token, output_token=output_token)})
    return replace(prepared, policy=policy, actions={**prepared.actions, "code": action},
        file_table=_table([("true", "no"), ("false", "yes"), *pairs]), column_tables={},
        substitutions={"code": {} if substitutions is None else substitutions},
        substitution_columns={"code": ("code",)},
        generated={"fictional-policy": [{"code": generated}, {"code": "fictional-next"}]})


def test_oracle_is_the_complete_pinned_function():
    import ast
    assert len(ORACLE_BASE) == 40
    assert hashlib.sha256(ORACLE_SOURCE.encode()).hexdigest() == ORACLE_SHA256
    tree = ast.parse(ORACLE_SOURCE)
    assert len(tree.body) == 1
    assert tree.body[0].name == "_transform_row"
    assert len([n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]) == 3


@pytest.mark.parametrize("route,fallback", [(route, fallback)
    for route in ("direct", "substitute", "replace_text")
    for fallback in ("preserve", "synthesize", "reject")
    if route != "direct" or fallback != "reject"])
@pytest.mark.parametrize("original", ["002", "\\N", ""])
def test_fallback_dispatch_values_evidence_and_trace(prepared_factory, route, fallback, original):
    action = {"preserve": _preserve(), "synthesize": _synthesize(),
              "reject": RejectUnmatched()}[fallback]
    if route == "substitute":
        action = _substitute(action)
    elif route == "replace_text":
        action = ReplaceTextAction(action="replace_text", unmatched=action)
    prepared = _dispatch(prepared_factory(), action)
    outcome, trace, _ = _equivalent(prepared, {"flag": "true", "code": original})
    if fallback == "reject":
        assert outcome[:2] == ("error", (ValueError, (), None, None, False, ()))
    else:
        null = {"code"} if fallback == "preserve" and original == "\\N" else set()
        expected = original if fallback == "preserve" else "fictional-new"
        origin = "original" if fallback == "preserve" else "synthetic"
        assert outcome == ("result", ("no", expected), null, {"flag"},
                           {"flag": "replacement", "code": origin})
    assert [entry[1] for entry in trace if entry[0] == "budget"] == [
        "CSV replacement", "CSV replacement cell", "CSV replacement cell"]


@pytest.mark.parametrize("route", ["direct", "substitute", "replace_text"])
@pytest.mark.parametrize("fallback", ["synthesize", "preserve"])
@pytest.mark.parametrize("output_token,typed,valid", [(None, False, False),
    ("\\N", False, True), (None, True, True)])
def test_null_fallback(prepared_factory, route, fallback, output_token, typed, valid):
    action = _synthesize() if fallback == "synthesize" else _preserve()
    if route == "substitute":
        action = _substitute(action)
    elif route == "replace_text":
        action = ReplaceTextAction(action="replace_text", unmatched=action)
    prepared = _dispatch(prepared_factory(), action, generated=None, output_token=output_token)
    if typed:
        prepared = replace(prepared, policy=prepared.policy.model_copy(update={
            "output": ParquetOutput.model_validate({"format": "parquet", "fields": [
                {"name": "flag", "type": "string"},
                {"name": "code", "type": "string", "nullable": True}]})}))
    outcome, _, _ = _equivalent(prepared, {
        "flag": "true", "code": "002" if fallback == "synthesize" else "\\N"})
    assert outcome[0] == ("result" if valid else "error")
    if valid:
        assert outcome == ("result", ("no", output_token or ""), {"code"}, {"flag"},
            {"flag": "replacement", "code": "synthetic" if fallback == "synthesize" else "original"})


@pytest.mark.parametrize("original,replacement", [("\\N", ""), ("", None),
    ("002", "\\N"), ("002", "002"), ("002", "fictional.person@example.invalid")])
def test_explicit_substitution_null_and_sensitive_evidence(prepared_factory, original, replacement):
    key = None if original == "\\N" else original
    prepared = _dispatch(prepared_factory(), _substitute(), substitutions={(key,): replacement})
    outcome, _, _ = _equivalent(prepared, {"flag": "true", "code": original})
    if replacement == "\\N":
        assert outcome[:2] == ("error", (ValueError, (), None, None, False, ()))
    else:
        assert outcome == ("result", ("no", replacement or ("\\N" if replacement is None else "")),
            {"code"} if replacement is None else set(), {"flag", "code"},
            {"flag": "replacement", "code": "replacement"})


@pytest.mark.parametrize("route", ["substitute", "replace_text"])
@pytest.mark.parametrize("replacement", ["002", "fictional.person@example.invalid"])
def test_explicit_mapping_hits_precede_all_fallbacks(prepared_factory, route, replacement):
    action = _substitute(_synthesize()) if route == "substitute" else ReplaceTextAction(
        action="replace_text", unmatched=_synthesize())
    prepared = _dispatch(prepared_factory(), action, generated=None,
        pairs=[("fictional-unmatched", replacement)], substitutions={("fictional-unmatched",): replacement})
    outcome, trace, _ = _equivalent(prepared, {"flag": "true", "code": "fictional-unmatched"})
    assert outcome == ("result", ("no", replacement), set(), {"flag", "code"},
                       {"flag": "replacement", "code": "replacement"})
    assert [entry[1] for entry in trace if entry[0] == "scalar"] == (
        [("code", "fictional-unmatched")] if route == "substitute" else [])


def test_column_match_precedes_file_without_cascading(prepared_factory):
    prepared = _dispatch(prepared_factory(), ReplaceTextAction(action="replace_text"),
        pairs=[("fictional-code", "file-value"), ("column-value", "file-cascade")])
    prepared = replace(prepared, column_tables={
        "code": _table([("fictional-code", "column-value")])})
    outcome, trace, _ = _equivalent(prepared, {"flag": "true", "code": "fictional-code"})
    assert outcome == ("result", ("no", "column-value"), set(), {"flag", "code"},
                       {"flag": "replacement", "code": "replacement"})
    assert len([entry for entry in trace if entry[0] == "match_scoped_text"]) == 2


@pytest.mark.parametrize("columns", [("code", "flag"), ("flag", "code")])
@pytest.mark.parametrize("original", ["1.25", "\\N"])
def test_composite_substitution_retains_decimal_and_null_scalar_order(prepared_factory, columns, original):
    key = {"code": None if original == "\\N" else original, "flag": "true"}
    prepared = _dispatch(prepared_factory("decimal"), _substitute(),
        substitutions={tuple(key[name] for name in columns): "7.50"})
    prepared = replace(prepared, substitution_columns={"code": columns})
    outcome, trace, _ = _equivalent(prepared, {"flag": "true", "code": original})
    assert outcome == ("result", ("no", "7.50"), set(), {"flag", "code"},
                       {"flag": "replacement", "code": "replacement"})
    expected = ([] if original == "\\N" else [("code", original)])
    expected += [(name, key[name]) for name in columns if key[name] is not None]
    expected += [("code", "7.50")]
    assert [entry[1] for entry in trace if entry[0] == "scalar"] == expected


@pytest.mark.parametrize("route", ["direct", "substitute", "replace_text"])
@pytest.mark.parametrize("fallback", ["preserve", "synthesize", "synthesize_null"])
def test_native_null_fallback_never_matches_or_normalizes_none(prepared_factory, route, fallback):
    action = _preserve() if fallback == "preserve" else _synthesize()
    if route == "substitute":
        action = _substitute(action)
    elif route == "replace_text":
        action = ReplaceTextAction(action="replace_text", unmatched=action)
    prepared = _dispatch(prepared_factory("string", "parquet"), action,
        generated=None if fallback == "synthesize_null" else "fictional-new", input_token=None)
    outcome, trace, _ = _equivalent(prepared, {"flag": "true", "code": None})
    null = fallback != "synthesize"
    assert outcome == ("result", ("no", "\\N" if null else "fictional-new"),
        {"code"} if null else set(), {"flag"},
        {"flag": "replacement", "code": "original" if fallback == "preserve" else "synthetic"})
    assert not [entry for entry in trace if entry[0] == "scalar"]
    assert len([entry for entry in trace if entry[0] == "match_scoped_text"]) == 1


@pytest.mark.parametrize("target_type", ["string", "integer"])
def test_preserved_typed_output_origin(prepared_factory, target_type):
    prepared = _dispatch(prepared_factory(), _preserve())
    prepared = replace(prepared, policy=prepared.policy.model_copy(update={
        "output": ParquetOutput.model_validate({"format": "parquet", "fields": [
            {"name": "flag", "type": "string"}, {"name": "code", "type": target_type}]})}))
    outcome, _, _ = _equivalent(prepared, {"flag": "true", "code": "002"})
    assert outcome == ("result", ("no", "002"), set(), {"flag"},
        {"flag": "replacement", "code": "original" if target_type == "string" else "replacement"})


@pytest.mark.parametrize("input_format", ["csv", "parquet"])
@pytest.mark.parametrize("kind,original,generated,valid", [
    ("integer", 0, 0, True), ("float", 0.0, 0.0, True),
    ("decimal", Decimal("0.00"), Decimal("0.00"), True),
    ("integer", 1, 1, False), ("float", 1.25, 1.25, False),
    ("decimal", Decimal("1.25"), Decimal("1.25"), False),
    ("string", "0", "0", False), ("boolean", False, False, False),
    ("integer", 1, 7, True), ("date", date(2026, 1, 2), date(2027, 3, 4), True),
])
def test_real_scalar_synthesis_zero_and_noncopy_order(
        prepared_factory, input_format, kind, original, generated, valid):
    prepared = _dispatch(prepared_factory(kind, input_format), _synthesize(), generated=generated,
        input_token=None if input_format != "csv" else "\\N")
    if input_format == "csv":
        original = str(original)
    outcome, trace, _ = _equivalent(prepared, {"flag": "true", "code": original})
    assert outcome[0] == ("result" if valid else "error")
    if valid:
        assert outcome == ("result", ("no", str(generated)), set(), {"flag"},
                           {"flag": "replacement", "code": "synthetic"})
    if kind == "decimal" and generated == 0:
        assert [entry[1] for entry in trace if entry[0] == "scalar"] == [
            ("code", original), ("code", str(generated)), ("code", original),
            ("code", str(generated)), ("code", str(generated))]


@pytest.mark.parametrize("input_format", ["csv", "parquet"])
@pytest.mark.parametrize("kind", ["string", "integer", "float", "boolean", "decimal", "date"])
def test_real_scalar_mapped_and_native_null_order(prepared_factory, input_format, kind):
    prepared = prepared_factory(kind, input_format)
    row = next(iter(executor.source_reader(prepared.source, prepared.policy, budget=GenerationBudget(5))))
    outcome, trace, _ = _equivalent(prepared, row)
    assert outcome[0] == "result"
    assert outcome[3] == {"flag", "code"}
    assert outcome[4] == {"flag": "replacement", "code": "replacement"}
    # A null lookup never normalizes None, including the DECIMAL pre-pass.
    replacement = {"string": "fictional-new", "integer": "7", "float": "7.5",
                   "boolean": "False", "decimal": "7.00", "date": "2027-03-04"}[kind]
    prepared = _dispatch(prepared, _substitute(), substitutions={(None,): replacement},
        input_token=None if input_format != "csv" else "\\N")
    null = None if input_format != "csv" else "\\N"
    outcome, trace, _ = _equivalent(prepared, {"flag": "true", "code": null})
    assert outcome[0] == "result"
    assert all(not (entry[0] == "scalar" and entry[1] == ("code", null)) for entry in trace)


@pytest.mark.parametrize("route", ["direct", "substitute", "replace_text"])
@pytest.mark.parametrize("original", ["2026-02-03", "not-a-date", "\\N"])
def test_preserve_temporal_origin_and_detached_failure(prepared_factory, route, original):
    action = _preserve(temporal=True)
    if route == "substitute":
        action = _substitute(action)
    elif route == "replace_text":
        action = ReplaceTextAction(action="replace_text", unmatched=action)
    prepared = _dispatch(prepared_factory(), action)
    prepared = replace(prepared, temporal_types={"code": TemporalType(type="date",
        format="%Y-%m-%d", output_format="%d/%m/%Y")})
    outcome, _, _ = _equivalent(prepared, {"flag": "true", "code": original})
    if original == "not-a-date":
        assert outcome[0] == "error"
        assert outcome[1][1] == ("invalid temporal conversion",)
        assert outcome[1][2:4] == (None, None)
    else:
        assert outcome == ("result", ("no", "\\N" if original == "\\N" else "03/02/2026"),
            {"code"} if original == "\\N" else set(), {"flag"},
            {"flag": "replacement", "code": "replacement"})


@pytest.mark.parametrize("action", [None, {}, object(), DropAction(action="drop"), RejectUnmatched()])
@pytest.mark.parametrize("matched", [True, False])
def test_unsupported_actions_keep_legacy_matching_order(prepared_factory, action, matched):
    prepared = _dispatch(prepared_factory(), action,
        pairs=[("002", "fictional-mapped")] if matched else [])
    outcome, trace, _ = _equivalent(prepared, {"flag": "true", "code": "002"})
    assert [entry[0] for entry in trace if entry[0] in {"matching_text", "match_scoped_text"}] == [
        "matching_text", "match_scoped_text", "matching_text", "match_scoped_text"]
    assert outcome[0] == ("result" if matched else "error")
    if matched:
        assert outcome[3] == {"flag", "code"}


@pytest.mark.parametrize("route", ["substitute", "replace_text"])
@pytest.mark.parametrize("invalid", [None, {}, DropAction(action="drop"), RejectUnmatched()])
def test_malformed_unmatched_rejects_without_reinterpreting(prepared_factory, route, invalid):
    action = _substitute() if route == "substitute" else ReplaceTextAction(action="replace_text")
    action = action.model_copy(update={"unmatched": invalid})
    prepared = _dispatch(prepared_factory(), action)
    outcome, _, _ = _equivalent(prepared, {"flag": "true", "code": "002"})
    assert outcome[:2] == ("error", (ValueError, (), None, None, False, ()))


@pytest.mark.parametrize("route", ["substitute", "replace_text"])
def test_validated_actions_are_frozen_and_reject_malformed_unmatched(route):
    action = _substitute(_preserve()) if route == "substitute" else ReplaceTextAction(
        action="replace_text", unmatched=_synthesize())
    assert action.model_config["frozen"] is True
    with pytest.raises(ValidationError, match="frozen"):
        action.unmatched = RejectUnmatched()
    with pytest.raises(ValidationError):
        type(action).model_validate({**action.model_dump(), "unmatched": {"action": "drop"}})


@pytest.mark.parametrize("expire_at", [1, 2, 3, 4])
def test_real_deadline_stops_at_same_cell(prepared_factory, expire_at):
    prepared = _dispatch(prepared_factory(), _synthesize())
    outcome, trace, _ = _equivalent(prepared, {"flag": "true", "code": "002"}, expire_at=expire_at)
    if expire_at <= 3:
        assert outcome[0] == "error"
        assert outcome[1][0] is GenerationLimitError
        assert len([entry for entry in trace if entry[0] == "budget"]) == expire_at
    else:
        assert outcome[0] == "result"


@pytest.mark.parametrize("fault", [("scalar", n) for n in range(1, 6)] + [
    ("matching_text", 1), ("matching_text", 2), ("match_scoped_text", 1),
    ("match_scoped_text", 2), ("looks_sensitive_value", 1)])
def test_dependency_failures_keep_class_args_cause_context_and_trace(prepared_factory, fault):
    action = _synthesize() if fault[0] == "scalar" else ReplaceTextAction(
        action="replace_text", unmatched=_synthesize())
    prepared = _dispatch(prepared_factory("decimal") if fault[0] == "scalar" else prepared_factory(),
        action, generated=Decimal("0.00") if fault[0] == "scalar" else "fictional-new")
    outcome, _, _ = _equivalent(prepared, {"flag": "true", "code": "0.00" if fault[0] == "scalar" else "002"}, fault=fault)
    assert outcome[0] == "error"
    assert outcome[1][0:2] == (ValueError, ("fictional-row-failure",))
    assert outcome[1][2] is None
    assert outcome[1][3][0:2] == (KeyError, ("fictional-cause",))
    assert outcome[1][5] == ("fictional-note",)


def test_explicit_dependency_exception_cause_is_retained(prepared_factory):
    prepared = _dispatch(prepared_factory(), _synthesize())
    outcome, _, _ = _equivalent(prepared, {"flag": "true", "code": "002"},
        fault=("scalar", 1, "cause"))
    assert outcome[0] == "error"
    assert outcome[1][2] == outcome[1][3]
    assert outcome[1][2][0:2] == (KeyError, ("fictional-cause",))
    assert outcome[1][4] is True


@pytest.mark.parametrize("case", ["preserved", "zero", "native_equal", "mapped_equal",
                                  "sensitive", "preserve_sensitive"])
def test_whole_row_and_unmapped_sensitive_guards_remain_effective(prepared_factory, case):
    if case == "preserved":
        prepared = _dispatch(prepared_factory(), _preserve())
        prepared = replace(prepared, actions={"flag": _preserve(), "code": _preserve()})
        row = {"flag": "true", "code": "002"}
    elif case == "zero":
        prepared = _dispatch(prepared_factory("integer"), _synthesize(), generated=0)
        prepared = replace(prepared, actions={"flag": _preserve(), "code": _synthesize()})
        row = {"flag": "true", "code": "0"}
    elif case == "native_equal":
        prepared = _dispatch(prepared_factory("integer", "parquet"), _substitute(),
            input_token=None, substitutions={(1,): "1"})
        prepared = replace(prepared, actions={"flag": _preserve(), "code": prepared.actions["code"]})
        row = {"flag": "true", "code": 1}
    elif case == "mapped_equal":
        prepared = _dispatch(prepared_factory(), _substitute(),
            substitutions={("002",): "002"})
        prepared = replace(prepared, actions={"flag": _preserve(), "code": prepared.actions["code"]})
        row = {"flag": "true", "code": "002"}
    elif case == "sensitive":
        prepared = _dispatch(prepared_factory(), _synthesize(),
            generated="fictional.person@example.invalid")
        row = {"flag": "true", "code": "002"}
    else:
        prepared = _dispatch(prepared_factory(), _preserve())
        row = {"flag": "true", "code": "fictional.person@example.invalid"}
    outcome, _, _ = _equivalent(prepared, row)
    assert outcome[:2] == ("error", (ValueError, (), None, None, False, ()))


@pytest.mark.parametrize("row", [{"flag": "true"}, {"flag": "true", "code": "002", "extra": "fictional"},
    {"flag": "true", "code": None}, {"flag": "true", "code": ["fictional"]}])
def test_malformed_rows_fail_before_cell_dispatch(prepared_factory, row):
    outcome, trace, _ = _equivalent(_dispatch(prepared_factory(), _preserve()), row)
    assert outcome[:2] == ("error", (ValueError, (), None, None, False, ()))
    assert trace == [("budget", "CSV replacement")]


@pytest.mark.parametrize("output_names,execution_names", [(("code", "flag"), ("flag", "code")),
    (("code",), ("code",)), (("flag", "code"), ("code", "flag"))])
def test_output_order_drop_and_execution_order(prepared_factory, output_names, execution_names):
    prepared = _dispatch(prepared_factory(), _synthesize())
    outcome, _, _ = _equivalent(prepared, {"flag": "true", "code": "002"},
        output_names=output_names, execution_names=execution_names, row_index=1)
    assert outcome[0] == "result"
    assert outcome[1] == tuple({"flag": "no", "code": "fictional-next"}[name] for name in output_names)


def test_derive_dependency_order_and_budget_are_unchanged(prepared_factory):
    prepared = prepared_factory("integer")
    prepared = replace(prepared, actions={"flag": DeriveAction(action="derive",
        expression="code + 3", dependencies=("code",)), "code": prepared.actions["code"]},
        field_types={**prepared.field_types, "flag": FieldType.INTEGER})
    outcome, trace, work = _equivalent(prepared, {"flag": "true", "code": "1"},
        execution_names=("code", "flag"))
    assert outcome == ("result", ("10", "7"), set(), {"code"},
                       {"flag": "replacement", "code": "replacement"})
    assert [entry[1] for entry in trace if entry[0] == "scalar"] == [("code", "1"), ("code", "7")]
    assert work == 0
    assert ("budget", "exact expression") in trace
