"""Private metadata import contract, using finite fictional schemas only."""

from __future__ import annotations

import builtins
from copy import deepcopy
import io
import json
from pathlib import Path
import socket
from typing import Any
import urllib.request

import pytest

from test_data_agent.adapters import _json_schema as importer
from test_data_agent.adapters import _json_schema_decode as decoder
from test_data_agent.adapters._json_schema_decode import (
    JsonSchemaImportError,
    JsonSchemaLimits,
)
from test_data_agent.core.limits import GenerationBudget
from test_data_agent.generation import entity_generator
from test_data_agent.rules.validation import validate_business_rules
from test_data_agent.validation import validate_dataset


DIALECT = "https://json-schema.org/draft/2020-12/schema"
MARKER = "fictional_forbidden_metadata_marker"


def _schema(properties: dict[str, Any] | None = None) -> dict[str, Any]:
    properties = properties if properties is not None else {
        "label": {"type": "string", "minLength": 2, "maxLength": 6},
        "amount": {"type": "integer", "minimum": 1, "maximum": 5},
        "active": {"type": "boolean"},
    }
    return {
        "$schema": DIALECT,
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


def _bytes(schema: Any) -> bytes:
    return json.dumps(schema, separators=(",", ":")).encode("utf-8")


def _import(schema: Any = None, **kwargs: Any) -> Any:
    options = {"entity_name": "widgets", "row_count": 24, "seed": 7,
               "budget": GenerationBudget()}
    options.update(kwargs)
    data = schema if isinstance(schema, bytes) else _bytes(_schema() if schema is None else schema)
    return importer._import_json_schema(data, **options)


def _reject(schema: Any, **kwargs: Any) -> JsonSchemaImportError:
    with pytest.raises(JsonSchemaImportError) as caught:
        _import(schema, **kwargs)
    error = caught.value
    assert isinstance(error.code, str) and 0 < len(error.code) <= 80
    assert len(str(error)) <= 256
    assert MARKER not in str(error)
    assert MARKER not in repr(error)
    assert error.__cause__ is None
    assert error.__context__ is None or error.__suppress_context__
    return error


def test_fictional_rows_independently_conform_and_repeat() -> None:
    schema = _schema()
    before = deepcopy(schema)
    result = _import(schema)
    spec = result.spec
    assert schema == before
    assert result.field_count == 3
    assert isinstance(result.assumptions, tuple) and result.assumptions
    assert "widgets" not in repr(result)
    assert "DatasetSpec" not in repr(result)
    assert [field.name for field in spec.entity("widgets").fields] == ["active", "amount", "label"]
    assert spec.generation_settings.seed == 7
    assert not spec.relationships and not spec.constraints
    assert spec.entity("widgets").primary_key is None
    assert all(not field.nullable and field.null_ratio == 0
               and not field.sensitive and not field.is_identifier and field.semantic_type is None
               for field in spec.entity("widgets").fields)
    reordered = _schema(dict(reversed(list(schema["properties"].items()))))
    assert _import(reordered).spec.model_dump(mode="json") == spec.model_dump(mode="json")
    rows = entity_generator.generate_dataset(spec, seed=7)
    assert rows == entity_generator.generate_dataset(_import(schema).spec, seed=7)
    assert len(rows["widgets"]) == 24
    for row in rows["widgets"]:
        assert set(row) == {"active", "amount", "label"}
        assert type(row["active"]) is bool
        assert type(row["amount"]) is int and 1 <= row["amount"] <= 5
        assert type(row["label"]) is str and 2 <= len(row["label"]) <= 6
    assert validate_dataset(rows, spec).valid


@pytest.mark.parametrize("kinds,expected", [
    (("boolean",), True), (("integer",), True), (("string",), False),
    (("boolean", "integer", "string"), True),
])
def test_candidate_exposes_existing_scalar_validation_contract(
    kinds: tuple[str, ...], expected: bool,
) -> None:
    declarations = {
        "boolean": {"type": "boolean"},
        "integer": {"type": "integer", "minimum": 1, "maximum": 5},
        "string": {"type": "string", "minLength": 2, "maxLength": 6},
    }
    result = _import(_schema({f"field_{kind}": declarations[kind] for kind in kinds}), row_count=1)
    assert ("datasetspec_scalar_coercion" in result.assumptions) is expected


@pytest.mark.parametrize("field,value,valid", [
    ("active", 0, True), ("active", 1, True), ("active", "true", True),
    ("active", "false", True), ("active", 2, False),
    ("amount", "3", True), ("amount", 3.0, False),
    ("amount", "6", False), ("amount", "", False),
])
def test_import_retains_datasetspec_validation_instead_of_raw_json_schema_types(
    field: str, value: Any, valid: bool,
) -> None:
    result = _import(row_count=1)
    row = {"active": True, "amount": 3, "label": "ok", field: value}
    before = deepcopy(row)
    assert validate_dataset({"widgets": [row]}, result.spec).valid is valid
    assert row == before
    generated = entity_generator.generate_dataset(result.spec, seed=7)["widgets"][0]
    assert type(generated["active"]) is bool
    assert type(generated["amount"]) is int and 1 <= generated["amount"] <= 5


@pytest.mark.parametrize("value", [0, 6])
def test_integer_constraints_reject_type_correct_tampering(value: int) -> None:
    spec = _import().spec
    assert spec.business_rules is not None
    row = {"active": True, "amount": value, "label": "ok"}
    report = validate_business_rules({"widgets": [row]}, spec.business_rules, spec=spec)
    assert not report.valid
    assert report.rule_fail_count > 0
    assert not validate_dataset({"widgets": [row]}, spec).valid


@pytest.mark.parametrize("field", ["active", "amount", "label"])
@pytest.mark.parametrize("value", [None, ""])
def test_nonnullable_scalars_reject_null_and_empty_string(field: str, value: Any) -> None:
    spec = _import(row_count=1).spec
    assert validate_dataset({"widgets": [{"active": True, "amount": 3, "label": "ok"}]}, spec).valid
    row = {"active": True, "amount": 3, "label": "ok", field: value}
    assert not validate_dataset({"widgets": [row]}, spec).valid


@pytest.mark.parametrize("field", ["active", "amount", "label"])
def test_required_scalars_reject_missing_cells(field: str) -> None:
    spec = _import(row_count=1).spec
    row = {"active": True, "amount": 3, "label": "ok"}
    assert validate_dataset({"widgets": [row]}, spec).valid
    del row[field]
    assert not validate_dataset({"widgets": [row]}, spec).valid


@pytest.mark.parametrize("field", ["active", "amount", "label"])
def test_nullable_type_unions_are_refused(field: str) -> None:
    schema = _schema()
    declaration = schema["properties"][field]
    declaration["type"] = [declaration["type"], "null"]
    _reject(schema)


@pytest.mark.parametrize("schema", [True, False, [], None, "fictional", 1])
def test_nonobject_root_schemas_are_refused(schema: Any) -> None:
    # Bypass the convenience helper's default-schema sentinel for JSON null.
    _reject(_bytes(schema))


@pytest.mark.parametrize("missing", ["$schema", "type", "properties", "required", "additionalProperties"])
def test_root_contract_requires_every_declared_component(missing: str) -> None:
    schema = _schema()
    del schema[missing]
    _reject(schema)


@pytest.mark.parametrize("key,value", [
    ("$schema", "https://fictional.invalid/schema"),
    ("type", "array"), ("additionalProperties", True),
    ("additionalProperties", 0), ("properties", {}), ("properties", []),
    ("required", []), ("required", ["active", "amount"]),
    ("required", ["active", "amount", "label", "extra"]),
    ("required", ["active", "amount", "label", "label"]),
    ("required", "active"), ("required", [True]),
])
def test_invalid_root_values_are_refused(key: str, value: Any) -> None:
    schema = _schema()
    schema[key] = value
    _reject(schema)


@pytest.mark.parametrize("keyword", [
    "$id", "$ref", "$dynamicRef", "$defs", "definitions", "$comment",
    "title", "description", "enum", "const", "default", "examples",
    "allOf", "anyOf", "oneOf", "not", "if", "then", "else",
    "dependentRequired", "unevaluatedProperties",
])
def test_unsupported_root_keywords_are_never_dropped_or_disclosed(keyword: str) -> None:
    schema = _schema()
    schema[keyword] = MARKER
    first = _reject(schema)
    schema[keyword] = "another_fictional_marker"
    assert _reject(schema).code == first.code


@pytest.mark.parametrize("keyword", [
    "$ref", "enum", "const", "default", "examples", "title", "description", "$comment",
    "pattern", "format", "contentEncoding", "contentMediaType", "multipleOf",
    "exclusiveMinimum", "exclusiveMaximum", "properties", "items", "additionalProperties",
])
def test_unsupported_property_keywords_are_never_dropped_or_disclosed(keyword: str) -> None:
    schema = _schema()
    schema["properties"]["label"][keyword] = MARKER
    _reject(schema)


@pytest.mark.parametrize("declaration", [
    True, False, None, [], {}, {"type": "number"}, {"type": "null"},
    {"type": "object"}, {"type": "array"}, {"type": ["integer"]},
    {"type": ["string", "null"]}, {"type": "boolean", "minimum": 1},
    {"type": "integer", "minimum": 1}, {"type": "integer", "maximum": 5},
    {"type": "integer", "minimum": True, "maximum": 5},
    {"type": "integer", "minimum": 1.0, "maximum": 5},
    {"type": "integer", "minimum": 5, "maximum": 1},
    {"type": "integer", "minimum": -1_000_001, "maximum": 5},
    {"type": "integer", "minimum": 1, "maximum": 1_000_001},
    {"type": "string", "minLength": 1}, {"type": "string", "maxLength": 5},
    {"type": "string", "minLength": True, "maxLength": 5},
    {"type": "string", "minLength": 1.0, "maxLength": 5},
    {"type": "string", "minLength": 0, "maxLength": 5},
    {"type": "string", "minLength": 5, "maxLength": 1},
    {"type": "string", "minLength": 1, "maxLength": 257},
])
def test_unsupported_or_inexact_scalar_declarations_fail_closed(declaration: Any) -> None:
    _reject(_schema({"value": declaration}))


@pytest.mark.parametrize("name", ["email", "phone", "password", "ssn"])
def test_existing_sensitivity_policy_vetoes_metadata_import(name: str) -> None:
    schema = _schema({name: {"type": "string", "minLength": 2, "maxLength": 6}})
    error = _reject(schema)
    assert name not in str(error)


@pytest.mark.parametrize("name", ["", "1label", "has space", "has-dash", "café", "a" * 65, MARKER + "!"])
def test_property_names_must_remain_bounded_ascii_identifiers(name: str) -> None:
    _reject(_schema({name: {"type": "boolean"}}))


@pytest.mark.parametrize("entity_name", ["", "../fictional", "widgets.json", "café", "a" * 65, "generation_manifest"])
def test_entity_names_and_reserved_artifacts_are_refused(entity_name: str) -> None:
    _reject(_schema(), entity_name=entity_name)


@pytest.mark.parametrize("option,value", [
    ("row_count", 0), ("row_count", -1), ("row_count", True),
    ("row_count", 1.0), ("row_count", "1"),
    ("seed", -1), ("seed", True), ("seed", 1.0), ("seed", "7"), ("seed", 1 << 63),
])
def test_generation_options_are_explicit_strict_and_bounded(option: str, value: Any) -> None:
    _reject(_schema(), **{option: value})


def test_zero_seed_is_an_admitted_explicit_seed() -> None:
    assert _import(seed=0).spec.generation_settings.seed == 0


@pytest.mark.parametrize("limits", [{}, 1, MARKER, False])
def test_invalid_limit_objects_refuse_without_raw_errors(limits: Any) -> None:
    error = _reject(_schema(), limits=limits)
    assert error.code == "invalid_limits"
    assert error.__context__ is None


@pytest.mark.parametrize("budget", [None, object()])
def test_invalid_budget_objects_refuse_without_raw_errors(budget: Any) -> None:
    error = _reject(_schema(), budget=budget)
    assert error.code == "invalid_options"
    assert error.__context__ is None


@pytest.mark.parametrize("data", [
    b"\xff", b"{", b'{"fictional_forbidden_metadata_marker":}',
    b'{"a":1,"a":2}', b'{"a":1,"\\u0061":2}',
    b'{"type":"object","type":"object"}',
    b'{"a":NaN}', b'{"a":Infinity}', b'{"a":-Infinity}',
    b'{"a":1e9999}', b'{"a":' + b"1" * 65 + b"}",
])
def test_malformed_duplicate_nonfinite_and_long_numeric_inputs_are_sanitized(data: bytes) -> None:
    _reject(data)


def test_duplicate_escaped_property_names_are_refused() -> None:
    data = _bytes(_schema({"active": {"type": "boolean"}}))
    data = data.replace(b'"active":{"type":"boolean"}',
                        b'"active":{"type":"boolean"},"\\u0061ctive":{"type":"boolean"}')
    _reject(data)


@pytest.mark.parametrize("name,value", [
    ("max_bytes", 1), ("max_depth", 2), ("max_nodes", 1),
    ("max_properties", 2), ("max_name_chars", 3), ("max_number_chars", 1),
])
def test_smaller_request_limits_remain_binding(name: str, value: int) -> None:
    schema = _schema()
    schema["properties"]["amount"]["maximum"] = 12
    _reject(schema, limits=JsonSchemaLimits(**{name: value}))


def test_exact_byte_limit_accepts_and_one_byte_less_refuses() -> None:
    data = _bytes(_schema())
    assert _import(data, limits=JsonSchemaLimits(max_bytes=len(data))).field_count == 3
    _reject(data, limits=JsonSchemaLimits(max_bytes=len(data) - 1))


@pytest.mark.parametrize("name,ceiling", [
    ("max_bytes", 262_144), ("max_depth", 8), ("max_nodes", 4_096),
    ("max_properties", 128), ("max_name_chars", 64), ("max_number_chars", 64),
])
@pytest.mark.parametrize("invalid", [0, -1, True, 1.0, "1", None, "increase"])
def test_request_limits_cannot_be_weakened_or_coerced(name: str, ceiling: int, invalid: Any) -> None:
    value = ceiling + 1 if invalid == "increase" else invalid
    with pytest.raises((ValueError, TypeError)):
        JsonSchemaLimits(**{name: value})


@pytest.mark.parametrize("name,value", [
    ("TEST_DATA_AGENT_MAX_INPUT_FILE_BYTES", "32"),
    ("TEST_DATA_AGENT_MAX_TOTAL_INPUT_BYTES", "32"),
    ("TEST_DATA_AGENT_MAX_JSON_DEPTH", "2"),
    ("TEST_DATA_AGENT_MAX_INPUT_CELLS", "1"),
    ("TEST_DATA_AGENT_MAX_INPUT_COLUMNS", "2"),
    ("TEST_DATA_AGENT_MAX_INPUT_CELL_CHARS", "3"),
    ("TEST_DATA_AGENT_MAX_GENERATION_COUNT", "2"),
])
def test_administrator_limits_remain_binding(name: str, value: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(name, value)
    _reject(_schema())


@pytest.mark.parametrize("declaration,code", [
    ({"type": "integer", "minimum": 1, "maximum": 12}, "number_limit"),
    ({"type": "string", "minLength": 1, "maxLength": 2}, "unsupported_schema"),
])
def test_administrator_cell_limit_bounds_numbers_and_string_output_independently_of_names(
    declaration: dict[str, Any], code: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_INPUT_CELL_CHARS", "1")
    error = _reject(_schema({"a": declaration}), entity_name="x")
    assert error.code == code


def test_default_byte_and_property_ceilings_remain_binding() -> None:
    _reject(_bytes(_schema()) + b" " * 262_144)
    _reject(_schema({f"field_{index}": {"type": "boolean"} for index in range(129)}))


def test_fixed_property_and_name_boundaries_are_admitted() -> None:
    properties = {f"field_{index}": {"type": "boolean"} for index in range(127)}
    properties["label_" + "a" * 58] = {"type": "boolean"}
    assert _import(_schema(properties)).field_count == 128


@pytest.mark.parametrize("low,high", [(-1_000_000, 1_000_000), (5, 5)])
def test_integer_endpoint_boundaries_generate_within_the_declared_domain(low: int, high: int) -> None:
    spec = _import(_schema({"amount": {"type": "integer", "minimum": low, "maximum": high}})).spec
    rows = entity_generator.generate_dataset(spec, seed=7)["widgets"]
    assert all(type(row["amount"]) is int and low <= row["amount"] <= high for row in rows)


@pytest.mark.parametrize("length", [1, 256])
def test_string_length_boundaries_generate_exact_lengths(length: int) -> None:
    spec = _import(_schema({"label": {"type": "string", "minLength": length, "maxLength": length}})).spec
    rows = entity_generator.generate_dataset(spec, seed=7)["widgets"]
    assert all(type(row["label"]) is str and len(row["label"]) == length for row in rows)


@pytest.mark.parametrize("data", [b" " * 262_145, b"[" * 9 + b"0" + b"]" * 9])
def test_byte_and_depth_admission_precede_recursive_json_construction(
    data: bytes, monkeypatch: pytest.MonkeyPatch,
) -> None:
    def forbidden(*args: Any, **kwargs: Any) -> Any:
        pytest.fail("over-budget bytes or structure reached recursive JSON construction")

    monkeypatch.setattr(decoder.json, "loads", forbidden)
    _reject(data)


@pytest.mark.parametrize("token,conversion", [(b"1" * 65, "int"), (b"0." + b"1" * 63, "float")])
def test_numeric_token_admission_precedes_numeric_conversion(
    token: bytes, conversion: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    limits = JsonSchemaLimits()
    budget = GenerationBudget()

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        pytest.fail("over-budget numeric token reached numeric conversion")

    monkeypatch.setattr(decoder, conversion, forbidden, raising=False)
    with pytest.raises(JsonSchemaImportError):
        decoder._decode_json_schema(b'{"a":' + token + b"}", limits=limits, budget=budget)


def test_decoded_node_and_depth_boundaries_are_bounded_independently() -> None:
    budget = GenerationBudget()
    assert decoder._decode_json_schema(b'{"a":1}', limits=JsonSchemaLimits(max_nodes=3), budget=budget) == {"a": 1}
    with pytest.raises(JsonSchemaImportError):
        decoder._decode_json_schema(b'{"a":1}', limits=JsonSchemaLimits(max_nodes=2), budget=budget)
    assert decoder._decode_json_schema(b"[" * 8 + b"0" + b"]" * 8, limits=JsonSchemaLimits(), budget=budget)
    with pytest.raises(JsonSchemaImportError):
        decoder._decode_json_schema(b"[" + b"null," * 4096 + b"null]", limits=JsonSchemaLimits(), budget=budget)


def test_import_performs_no_io_provider_database_or_generation_work(monkeypatch: pytest.MonkeyPatch) -> None:
    data = _bytes(_schema())
    from test_data_agent.providers.openai import OpenAIAdvisorClient
    from test_data_agent.providers.gigachat import GigaChatAdvisorClient
    from test_data_agent.postgres_client import PostgresClient
    from test_data_agent.trino_client import TrinoClient

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        pytest.fail("metadata import crossed an I/O or generation boundary")

    with monkeypatch.context() as guard:
        for owner, name in (
            (builtins, "open"), (io, "open"), (Path, "open"),
            (socket, "create_connection"), (socket.socket, "connect"),
            (urllib.request, "urlopen"),
            (OpenAIAdvisorClient, "__init__"), (GigaChatAdvisorClient, "__init__"),
            (PostgresClient, "session"), (TrinoClient, "execute_query"),
            (entity_generator, "generate_dataset"), (entity_generator, "_generate_dataset_candidates"),
        ):
            guard.setattr(owner, name, forbidden)
        assert _import(data).field_count == 3


def test_expired_budget_rejects_before_decoding(monkeypatch: pytest.MonkeyPatch) -> None:
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    clock[0] = 2.0

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        pytest.fail("expired import decoded data or restarted its budget")

    monkeypatch.setattr(importer, "_decode_json_schema", forbidden)
    _reject(_schema(), budget=budget)


def test_decoding_observes_original_budget_after_native_parser_returns(monkeypatch: pytest.MonkeyPatch) -> None:
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    original = decoder.json.loads
    calls: list[float] = []

    def expire(*args: Any, **kwargs: Any) -> Any:
        calls.append(clock[0])
        payload = original(*args, **kwargs)
        clock[0] = 2.0
        return payload

    monkeypatch.setattr(decoder.json, "loads", expire)
    _reject(_schema(), budget=budget)
    assert calls == [0.0]


def test_mapping_observes_original_budget_after_field_construction(monkeypatch: pytest.MonkeyPatch) -> None:
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    budget.consume_rule_work(3)
    original = importer.FieldSpec
    started: list[float] = []

    def expire(*args: Any, **kwargs: Any) -> Any:
        started.append(clock[0])
        field = original(*args, **kwargs)
        clock[0] = 2.0
        return field

    monkeypatch.setattr(importer, "FieldSpec", expire)
    _reject(_schema(), budget=budget)
    assert started == [0.0]
    assert budget._rule_evaluations == 3


def test_final_safety_receives_original_budget_and_cannot_return_late_candidate(monkeypatch: pytest.MonkeyPatch) -> None:
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    budget.consume_rule_work(3)
    original = importer.assert_spec_safe
    seen: list[GenerationBudget] = []

    def expire(*args: Any, **kwargs: Any) -> Any:
        seen.append(kwargs["budget"])
        result = original(*args, **kwargs)
        clock[0] = 2.0
        return result

    monkeypatch.setattr(importer, "assert_spec_safe", expire)
    _reject(_schema(), budget=budget)
    assert seen == [budget]
    assert budget._rule_evaluations == 3


def test_final_rule_validation_cannot_return_late_candidate(monkeypatch: pytest.MonkeyPatch) -> None:
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    budget.consume_rule_work(3)
    original = importer.validate_business_rules_for_spec
    seen: list[tuple[Any, Any]] = []

    def expire(rules: Any, spec: Any) -> Any:
        seen.append((rules, spec))
        result = original(rules, spec)
        clock[0] = 2.0
        return result

    monkeypatch.setattr(importer, "validate_business_rules_for_spec", expire)
    _reject(_schema(), budget=budget)
    assert len(seen) == 1 and seen[0][0] is seen[0][1].business_rules
    assert budget._rule_evaluations == 3
