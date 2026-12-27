"""Private pure metadata-only JSON Schema candidate mapping."""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from typing import Any

from test_data_agent.adapters._json_schema_decode import (
    JsonSchemaImportError,
    JsonSchemaLimits,
    _decode_json_schema,
)
from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.distribution import (
    BooleanDistribution,
    NumericDistribution,
    StringPatternDistribution,
)
from test_data_agent.core.entity import EntitySpec
from test_data_agent.core.field import FieldSpec, FieldType
from test_data_agent.core.limits import (
    GenerationBudget,
    GenerationLimitError,
    max_generation_count,
    max_input_cell_chars,
    max_input_cells,
    max_input_columns,
    max_input_file_bytes,
    max_json_depth,
    max_total_input_bytes,
)
from test_data_agent.core.privacy import is_sensitive_field, looks_sensitive_value
from test_data_agent.core.settings import GenerationSettings, MAX_GENERATION_SEED
from test_data_agent.rules.contract import validate_business_rules_for_spec
from test_data_agent.rules.models import BusinessRules, FieldRule
from test_data_agent.safety import assert_spec_safe


@dataclass(frozen=True)
class JsonSchemaImportResult:
    spec: DatasetSpec = field(repr=False)
    field_count: int
    assumptions: tuple[str, ...]


def _import_json_schema(
    data: bytes,
    *,
    entity_name: str,
    row_count: int,
    seed: int,
    budget: GenerationBudget,
    limits: JsonSchemaLimits | None = None,
) -> JsonSchemaImportResult:
    """Build an unapproved candidate from admitted bytes, without file access."""
    if not isinstance(budget, GenerationBudget):
        raise JsonSchemaImportError("invalid_options")
    # Raise outside handlers so underlying input-bearing exceptions are not kept.
    failure = "invalid_options"
    try:
        budget.check("JSON Schema admission")
        ceiling = limits if limits is not None else JsonSchemaLimits()
        if type(ceiling) is not JsonSchemaLimits:
            raise JsonSchemaImportError("invalid_limits")
        ceiling = replace(
            ceiling,
            max_bytes=min(ceiling.max_bytes, max_input_file_bytes(), max_total_input_bytes()),
            max_depth=min(ceiling.max_depth, max_json_depth()),
            max_nodes=min(ceiling.max_nodes, max_input_cells()),
            max_properties=min(ceiling.max_properties, max_input_columns()),
            max_name_chars=min(ceiling.max_name_chars, max_input_cell_chars()),
            max_number_chars=min(ceiling.max_number_chars, max_input_cell_chars()),
        )
        _check_name(entity_name, ceiling, budget)
        if (
            type(row_count) is not int or not 1 <= row_count <= max_generation_count()
            or type(seed) is not int or not 0 <= seed <= MAX_GENERATION_SEED
        ):
            raise JsonSchemaImportError("invalid_options")
        payload = _decode_json_schema(data, limits=ceiling, budget=budget)
        failure = "safety_conflict"
        return _map_schema(payload, entity_name, row_count, seed, ceiling, budget)
    except JsonSchemaImportError:
        raise
    except GenerationLimitError:
        failure = "deadline"
    except (ValueError, TypeError, OverflowError):
        pass
    raise JsonSchemaImportError(failure)


def _check_name(name: str, limits: JsonSchemaLimits, budget: GenerationBudget) -> None:
    budget.check("JSON Schema name admission")
    if type(name) is not str or not 1 <= len(name) <= limits.max_name_chars:
        raise JsonSchemaImportError("name_limit")
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) is None:
        raise JsonSchemaImportError("unsupported_schema")
    if is_sensitive_field(name) or looks_sensitive_value(name):
        raise JsonSchemaImportError("safety_conflict")
    budget.check("JSON Schema name admission")


def _map_schema(
    payload: Any,
    entity_name: str,
    row_count: int,
    seed: int,
    limits: JsonSchemaLimits,
    budget: GenerationBudget,
) -> JsonSchemaImportResult:
    budget.check("JSON Schema mapping")
    if not isinstance(payload, dict) or set(payload) != {
        "$schema", "type", "properties", "required", "additionalProperties",
    }:
        raise JsonSchemaImportError("unsupported_schema")
    if (
        payload["$schema"] != "https://json-schema.org/draft/2020-12/schema"
        or payload["type"] != "object" or payload["additionalProperties"] is not False
    ):
        raise JsonSchemaImportError("unsupported_schema")
    properties, required = payload["properties"], payload["required"]
    if not isinstance(properties, dict) or not properties:
        raise JsonSchemaImportError("unsupported_schema")
    if len(properties) > limits.max_properties:
        raise JsonSchemaImportError("property_limit")
    if (
        not isinstance(required, list) or len(required) != len(properties)
        or any(type(name) is not str for name in required)
        or len(set(required)) != len(required) or set(required) != set(properties)
    ):
        raise JsonSchemaImportError("unsupported_schema")
    for name in properties:
        _check_name(name, limits, budget)
    fields: list[FieldSpec] = []
    rules: list[FieldRule] = []
    for name in sorted(properties):
        budget.check("JSON Schema field mapping")
        mapped, rule = _map_field(name, properties[name], entity_name)
        budget.check("JSON Schema field mapping")
        fields.append(mapped)
        if rule is not None:
            rules.append(rule)
    spec = DatasetSpec(
        entities=[EntitySpec(name=entity_name, row_count=row_count, fields=fields)],
        generation_settings=GenerationSettings(seed=seed),
        business_rules=BusinessRules(field_rules=rules) if rules else None,
    )
    budget.check("JSON Schema candidate validation")
    assert_spec_safe(spec, budget=budget)
    if spec.business_rules is not None:
        budget.check("JSON Schema rule validation")
        validate_business_rules_for_spec(spec.business_rules, spec)
    budget.check("JSON Schema candidate validation")
    assumptions: tuple[str, ...] = ("unknown_semantics", "synthetic_null_ratio_zero")
    if any(item.data_type in {FieldType.BOOLEAN, FieldType.INTEGER} for item in fields):
        assumptions += ("datasetspec_scalar_coercion",)
    if any(item.data_type == FieldType.BOOLEAN for item in fields):
        assumptions += ("synthetic_boolean_true_ratio_half",)
    return JsonSchemaImportResult(spec, len(fields), assumptions)


def _map_field(
    name: str, declaration: Any, entity_name: str,
) -> tuple[FieldSpec, FieldRule | None]:
    if not isinstance(declaration, dict):
        raise JsonSchemaImportError("unsupported_schema")
    kind = declaration.get("type")
    rule = None
    if kind == "boolean" and set(declaration) == {"type"}:
        distribution = BooleanDistribution().model_dump(mode="json")
        data_type = FieldType.BOOLEAN
    elif kind == "integer" and set(declaration) == {"type", "minimum", "maximum"}:
        low, high = declaration["minimum"], declaration["maximum"]
        if type(low) is not int or type(high) is not int or not -1_000_000 <= low <= high <= 1_000_000:
            raise JsonSchemaImportError("unsupported_schema")
        distribution = NumericDistribution(min_value=low, max_value=high).model_dump(mode="json")
        rule = FieldRule(table=entity_name, field=name, min_value=low, max_value=high)
        data_type = FieldType.INTEGER
    elif kind == "string" and set(declaration) == {"type", "minLength", "maxLength"}:
        low, high = declaration["minLength"], declaration["maxLength"]
        if (
            type(low) is not int or type(high) is not int
            or not 1 <= low <= high <= min(256, max_input_cell_chars())
        ):
            raise JsonSchemaImportError("unsupported_schema")
        distribution = StringPatternDistribution(min_length=low, max_length=high).model_dump(mode="json")
        data_type = FieldType.STRING
    else:
        raise JsonSchemaImportError("unsupported_schema")
    return FieldSpec(
        name=name, data_type=data_type, nullable=False, null_ratio=0.0,
        distribution=distribution,
    ), rule
