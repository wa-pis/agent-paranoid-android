"""Private pure source-free mapping of a bounded PostgreSQL DDL subset."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from decimal import Decimal, localcontext
from typing import Any

from test_data_agent.adapters._postgres_ddl_parse import (
    DdlColumn, DdlImportError, DdlLimits, DdlTable, parse_ddl,
)
from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.entity import EntitySpec
from test_data_agent.core.field import FieldSpec, FieldType
from test_data_agent.core.limits import (
    GenerationBudget, GenerationLimitError, max_generation_count, max_input_columns,
    max_input_file_bytes, max_total_input_bytes,
)
from test_data_agent.core.privacy import is_sensitive_field, looks_sensitive_value
from test_data_agent.core.relationship import Relationship
from test_data_agent.core.settings import GenerationSettings, MAX_GENERATION_SEED
from test_data_agent.rules.contract import validate_business_rules_for_spec
from test_data_agent.rules.models import BusinessRules, FieldRule
from test_data_agent.safety import assert_spec_safe


_INTEGER_BITS = {"smallint": 16, "integer": 32, "bigint": 64}


@dataclass(frozen=True)
class DdlImportResult:
    spec: DatasetSpec = field(repr=False)
    field_count: int
    assumptions: tuple[str, ...]


def import_postgres_ddl(
    data: bytes, *, row_count: int, seed: int, budget: GenerationBudget,
    limits: DdlLimits | None = None,
) -> DdlImportResult:
    """Return an unapproved candidate; no file, provider, SQL or row operations."""
    failure = "invalid_options"
    try:
        if not isinstance(budget, GenerationBudget):
            raise DdlImportError("invalid_options")
        budget.check("DDL admission")
        ceiling = limits if limits is not None else DdlLimits()
        if type(ceiling) is not DdlLimits:
            raise DdlImportError("invalid_options")
        ceiling = replace(
            ceiling,
            max_bytes=min(ceiling.max_bytes, max_input_file_bytes(), max_total_input_bytes()),
            max_columns=min(ceiling.max_columns, max_input_columns()),
        )
        if (
            type(row_count) is not int or not 1 <= row_count <= max_generation_count()
            or type(seed) is not int or not 0 <= seed <= MAX_GENERATION_SEED
        ):
            raise DdlImportError("invalid_options")
        tables = parse_ddl(data, ceiling, budget)
        failure = "invalid_schema"
        with localcontext() as context:
            context.prec = 80
            return _map_tables(tables, row_count, seed, budget)
    except DdlImportError:
        raise
    except GenerationLimitError:
        failure = "deadline"
    except (ValueError, TypeError, ArithmeticError):
        pass
    # Raising outside the handlers detaches all input-bearing model/parser errors.
    raise DdlImportError(failure)


def _check_name(name: str) -> None:
    if is_sensitive_field(name) or looks_sensitive_value(name):
        raise DdlImportError("safety_conflict")


def _prepare_tables(tables: list[DdlTable], budget: GenerationBudget) -> dict[str, DdlTable]:
    by_name: dict[str, DdlTable] = {}
    for table in tables:
        budget.check("DDL structure validation")
        _check_name(table.name)
        if table.name in by_name or not table.columns:
            raise DdlImportError("invalid_schema")
        by_name[table.name] = table
        columns = {column.name: column for column in table.columns}
        if len(columns) != len(table.columns):
            raise DdlImportError("invalid_schema")
        for column in table.columns:
            budget.check("DDL structure validation")
            _check_name(column.name)
            if column.primary:
                if table.primary is not None:
                    raise DdlImportError("invalid_schema")
                table.primary = column.name
            if column.unique:
                table.unique.append(column.name)
            if column.reference is not None:
                table.foreign.append((column.name, *column.reference))
        if table.primary is not None:
            if table.primary not in columns or columns[table.primary].kind not in _INTEGER_BITS:
                raise DdlImportError("unsupported_constraint")
            columns[table.primary].not_null = True
        if any(name != table.primary for name in table.unique):
            raise DdlImportError("unsupported_constraint")
        if any(not column.not_null for column in table.columns):
            raise DdlImportError("unsupported_constraint")
        if any(check.field not in columns for check in table.checks):
            raise DdlImportError("invalid_schema")
    return by_name


def _relationships(
    tables: list[DdlTable], by_name: dict[str, DdlTable], budget: GenerationBudget,
) -> tuple[list[Relationship], set[tuple[str, str]]]:
    relationships: list[Relationship] = []
    key_fields = {(table.name, table.primary) for table in tables if table.primary is not None}
    child_fields: set[tuple[str, str]] = set()
    parents: dict[str, set[str]] = {table.name: set() for table in tables}
    for table in tables:
        columns = {column.name: column for column in table.columns}
        for child, parent_name, parent_field in table.foreign:
            budget.check("DDL relationship validation")
            if (
                (table.name, child) in child_fields or child not in columns
                or parent_name not in by_name or parent_name == table.name
            ):
                raise DdlImportError("invalid_schema")
            parent = by_name[parent_name]
            parent_columns = {column.name: column for column in parent.columns}
            if (
                parent.primary != parent_field or parent_field not in parent_columns
                or columns[child].kind not in _INTEGER_BITS
                or columns[child].kind != parent_columns[parent_field].kind
                or child == table.primary
            ):
                raise DdlImportError("unsupported_constraint")
            child_fields.add((table.name, child))
            key_fields.add((table.name, child))
            parents[table.name].add(parent_name)
            relationships.append(Relationship(
                parent_entity=parent_name, parent_field=parent_field,
                child_entity=table.name, child_field=child,
                confidence=1.0, status="declared",
            ))
    remaining = set(parents)
    while remaining:
        budget.check("DDL relationship ordering")
        ready = {name for name in remaining if not parents[name] & remaining}
        if not ready:
            raise DdlImportError("unsupported_constraint")
        remaining -= ready
    return relationships, key_fields


def _map_tables(
    tables: list[DdlTable], row_count: int, seed: int, budget: GenerationBudget,
) -> DdlImportResult:
    by_name = _prepare_tables(tables, budget)
    relationships, key_fields = _relationships(tables, by_name, budget)
    entities: list[EntitySpec] = []
    rules: list[FieldRule] = []
    kinds: set[str] = set()
    for table in tables:
        fields: list[FieldSpec] = []
        for column in table.columns:
            budget.check("DDL field mapping")
            kinds.add(column.kind)
            checks = [check for check in table.checks if check.field == column.name]
            is_key = (table.name, column.name) in key_fields
            if is_key and checks:
                raise DdlImportError("unsupported_constraint")
            rule: FieldRule | None
            if is_key:
                bits = _INTEGER_BITS[column.kind]
                largest = (seed * 1_000_000 + row_count) * len(key_fields)
                if largest > 2 ** (bits - 1) - 1:
                    raise DdlImportError("key_domain")
                mapped = FieldSpec(
                    name=column.name, data_type=FieldType.INTEGER, is_identifier=True,
                    distribution={"kind": "synthetic_identifier"},
                )
                rule = FieldRule(table=table.name, field=column.name,
                                 min_value=str(-(2 ** (bits - 1))), max_value=str(2 ** (bits - 1) - 1))
            else:
                mapped, rule = _map_column(table, column)
            fields.append(mapped)
            if rule is not None:
                rules.append(rule)
        entities.append(EntitySpec(
            name=table.name, row_count=row_count, fields=fields, primary_key=table.primary,
        ))
    spec = DatasetSpec(
        entities=entities, relationships=relationships,
        business_rules=BusinessRules(field_rules=rules) if rules else None,
        generation_settings=GenerationSettings(seed=seed),
    )
    budget.check("DDL candidate validation")
    safety_failure = False
    try:
        assert_spec_safe(spec, budget=budget)
        if spec.business_rules is not None:
            validate_business_rules_for_spec(spec.business_rules, spec)
    except GenerationLimitError:
        raise
    except ValueError:
        safety_failure = True
    if safety_failure:
        raise DdlImportError("safety_conflict")
    budget.check("DDL candidate validation")
    assumptions = ["unknown_semantics", "synthetic_null_ratio_zero", "datasetspec_scalar_coercion"]
    if kinds & {*_INTEGER_BITS, "numeric", "decimal", "real", "double"}:
        assumptions.append("synthetic_numeric_ranges")
    if kinds & {"numeric", "decimal"}:
        assumptions.append("decimal_generation_privacy_may_refuse")
    if "text" in kinds:
        assumptions.append("synthetic_text_length_1_32")
    if "boolean" in kinds:
        assumptions.append("synthetic_boolean_true_ratio_half")
    if kinds & {"date", "timestamp"}:
        assumptions.append("synthetic_temporal_range_2020_2025")
    if key_fields:
        assumptions.append("integer_key_seed_domain_checked")
    return DdlImportResult(spec, sum(len(entity.fields) for entity in entities), tuple(assumptions))


def _numeric_bounds(table: DdlTable, column: DdlColumn) -> tuple[Decimal, Decimal]:
    if column.kind in _INTEGER_BITS:
        bits = _INTEGER_BITS[column.kind]
        low, high = Decimal(-(2 ** (bits - 1))), Decimal(2 ** (bits - 1) - 1)
    elif column.kind in {"numeric", "decimal"}:
        precision, scale = column.arguments
        high = Decimal(10**precision - 1).scaleb(-scale)
        low = -high
    else:
        low, high = Decimal("-1000000"), Decimal("1000000")
    for check in table.checks:
        if check.field != column.name:
            continue
        value = Decimal(check.number)
        if abs(value) > 1_000_000:
            raise DdlImportError("unsupported_constraint")
        if column.kind in {"real", "double"} and value != value.quantize(Decimal("0.000001")):
            raise DdlImportError("unsupported_constraint")
        if column.kind in _INTEGER_BITS and value != value.to_integral_value():
            raise DdlImportError("unsupported_constraint")
        if column.kind in {"numeric", "decimal"}:
            scale = column.arguments[1]
            if value != value.quantize(Decimal(1).scaleb(-scale)):
                raise DdlImportError("unsupported_constraint")
        if check.operator in {">=", "="}:
            low = max(low, value)
        if check.operator in {"<=", "="}:
            high = min(high, value)
    if low > high:
        raise DdlImportError("invalid_schema")
    return low, high


def _synthetic_bounds(low: Decimal, high: Decimal) -> tuple[Decimal, Decimal]:
    # Select a small synthetic subdomain; never infer or reuse source extrema.
    if low > 1000:
        return low, min(high, low + 1000)
    if high < 0:
        return max(low, high - 1000), high
    return max(low, Decimal(0)), min(high, Decimal(1000))


def _map_column(table: DdlTable, column: DdlColumn) -> tuple[FieldSpec, FieldRule | None]:
    kind = column.kind
    distribution: dict[str, Any]
    rule: FieldRule | None = None
    if kind in {*_INTEGER_BITS, "numeric", "decimal", "real", "double"}:
        low, high = _numeric_bounds(table, column)
        chosen_low, chosen_high = _synthetic_bounds(low, high)
        rule = FieldRule(table=table.name, field=column.name,
                         min_value=format(chosen_low, "f"), max_value=format(chosen_high, "f"))
        if kind in {"numeric", "decimal"}:
            precision, scale = column.arguments
            distribution = {"kind": "decimal_range", "precision": precision, "scale": scale,
                            "min": format(chosen_low, "f"), "max": format(chosen_high, "f")}
            data_type = FieldType.DECIMAL
        else:
            data_type = FieldType.INTEGER if kind in _INTEGER_BITS else FieldType.FLOAT
            converter = int if data_type == FieldType.INTEGER else float
            distribution = {"kind": "numeric", "min_value": converter(chosen_low),
                            "max_value": converter(chosen_high)}
    else:
        if any(check.field == column.name for check in table.checks):
            raise DdlImportError("unsupported_constraint")
        if kind in {"varchar", "text"}:
            data_type = FieldType.STRING
            distribution = {"kind": "string_pattern", "min_length": 1,
                            "max_length": column.arguments[0] if kind == "varchar" else 32}
        elif kind == "boolean":
            data_type, distribution = FieldType.BOOLEAN, {"kind": "boolean", "true_ratio": 0.5}
        elif kind == "date":
            data_type = FieldType.DATE
            distribution = {"kind": "date_range", "min": "2020-01-01", "max": "2025-01-01"}
        else:
            data_type = FieldType.DATETIME
            distribution = {"kind": "datetime_range", "min": "2020-01-01T00:00:00", "max": "2025-01-01T00:00:00"}
    return FieldSpec(name=column.name, data_type=data_type, nullable=False,
                     null_ratio=0.0, distribution=distribution), rule
