"""Safety checks shared by local and MCP generation workflows."""

from __future__ import annotations

from test_data_agent.core.csv_reader import ScopedDictReader
import json
import re
from collections.abc import Iterable, Iterator, Mapping
from contextlib import contextmanager
import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import TYPE_CHECKING, Any

from test_data_agent.core.dataset import DatasetProfile, DatasetSpec
from test_data_agent.core.decimal_units import MAX_DECIMAL_DIGITS, value_matches_decimal
from test_data_agent.core.distribution import DecimalRangeDistribution
from test_data_agent.core.field import FieldType
from test_data_agent.core.limits import (
    DeadlineBudget,
    GenerationBudget,
    enforce_input_cell_count,
    enforce_input_column_count,
    enforce_input_files,
    enforce_input_row_count,
)
from test_data_agent.core.privacy import (
    PrivacyClassification,
    SENSITIVE_SEMANTIC_TYPES,
    SYNTHETIC_PREFIX,
    has_sensitive_numeric_summary,
    infer_category_value_signal,
    infer_sensitive_value_type,
    is_sensitive_field,
)
from test_data_agent.csv_profiler import (
    CSVSourceRowDigests,
    bound_csv_reader,
    csv_row_digest,
    parse_int,
    parse_float,
    detect_csv_dialect,
    detect_csv_encoding,
    validate_csv_headers,
)


if TYPE_CHECKING:
    from test_data_agent.io.csv_source import CsvSourceBinding


class ProfileSafetyError(ValueError):
    """Raised when a profile contains raw-looking sensitive metadata."""


class SpecSafetyError(ValueError):
    """Raised when a generation spec could publish unsafe source-derived values."""


class SourceRowReuseError(ValueError):
    """Raised when generated output exactly repeats a source CSV row."""


_SAFE_SENSITIVE_DISTRIBUTIONS = frozenset(
    {"masked_patterns", "numeric", "numeric_shape", "synthetic_identifier"}
)
_TEXT_LENGTH_PATTERN = re.compile(r"text_len_\d+")


def _check_safety_deadline(
    budget: DeadlineBudget | None, stage: str = "dataset specification safety",
) -> None:
    if budget is not None:
        budget.check(stage)


def _decimal_sensitive_value_type(
    value: Any, *, budget: GenerationBudget | None = None,
) -> str | None:
    _check_safety_deadline(budget)
    if isinstance(value, str):
        if len(value) > MAX_DECIMAL_DIGITS + 2:
            return "secret"
        try:
            value = Decimal(value)
        except InvalidOperation:
            detected = infer_sensitive_value_type(value)
            _check_safety_deadline(budget)
            return detected
    if not isinstance(value, Decimal):
        detected = infer_sensitive_value_type(value)
        _check_safety_deadline(budget)
        return detected
    exponent = value.as_tuple().exponent
    if not value.is_finite() or (
        value.adjusted() >= MAX_DECIMAL_DIGITS
        or not isinstance(exponent, int)
        or exponent < -MAX_DECIMAL_DIGITS
    ):
        return "secret"
    text = format(value, "f")
    whole, _, fraction = text.removeprefix("-").partition(".")
    for candidate in (text, whole, fraction, whole + fraction):
        _check_safety_deadline(budget)
        detected = infer_sensitive_value_type(candidate)
        _check_safety_deadline(budget)
        if detected is not None:
            return detected
    return None


def assert_spec_safe(spec: DatasetSpec, *, budget: GenerationBudget | None = None) -> None:
    """Reject unsafe distributions before generation or artifact publication."""

    _check_safety_deadline(budget)
    if spec.privacy_settings.allow_raw_sensitive_values:
        raise SpecSafetyError("dataset spec cannot allow raw sensitive values")

    for entity in spec.entities:
        _check_safety_deadline(budget)
        for field in entity.fields:
            _check_safety_deadline(budget)
            sensitive = _spec_field_is_sensitive(spec, entity.name, field.name, budget=budget)
            _check_safety_deadline(budget)
            if sensitive and not field.sensitive:
                raise SpecSafetyError(
                    f"dataset spec field {entity.name!r}.{field.name!r} must be marked sensitive"
                )
            if not field.distribution:
                continue

            kind = str(field.distribution.get("kind", ""))
            if field.semantic_type == "numeric_measure" and sensitive:
                raise SpecSafetyError("numeric_measure conflicts with sensitive privacy classification")
            if field.semantic_type != "numeric_measure" and kind == "decimal_range" and isinstance(
                field.typed_distribution, DecimalRangeDistribution
            ) and any(
                _decimal_sensitive_value_type(bound, budget=budget) is not None
                for bound in (field.typed_distribution.min, field.typed_distribution.max)
            ):
                raise SpecSafetyError("exact decimal bounds contain sensitive-looking values")
            if sensitive and kind not in _SAFE_SENSITIVE_DISTRIBUTIONS:
                raise SpecSafetyError(
                    f"sensitive dataset spec field {entity.name!r}.{field.name!r} "
                    f"uses unsafe distribution kind {kind!r}"
                )
            if sensitive and kind == "masked_patterns":
                _validate_masked_patterns(
                    entity.name,
                    field.name,
                    field.distribution.get("patterns", []),
                    error_type=SpecSafetyError,
                    context="dataset spec",
                    budget=budget,
                )
            if sensitive and kind == "numeric":
                if field.data_type.value not in {"integer", "float"}:
                    raise SpecSafetyError(
                        f"sensitive dataset spec field {entity.name!r}.{field.name!r} "
                        "uses a numeric distribution for a non-numeric field"
                    )
                if float(field.distribution.get("scale_factor", 1.0)) == 1.0:
                    raise SpecSafetyError(
                        f"sensitive dataset spec field {entity.name!r}.{field.name!r} "
                        "requires a non-identity numeric scale_factor"
                    )
            if sensitive and kind == "numeric_shape" and field.data_type.value not in {
                "integer",
                "float",
            }:
                raise SpecSafetyError(
                    f"sensitive dataset spec field {entity.name!r}.{field.name!r} "
                    "uses a numeric shape for a non-numeric field"
                )
            if kind != "categorical":
                continue

            categories = field.distribution.get("categories", [])
            if len(categories) > spec.privacy_settings.max_safe_categories:
                raise SpecSafetyError(
                    f"dataset spec field {entity.name!r}.{field.name!r} exceeds the safe category limit"
                )
            for item in categories:
                _check_safety_deadline(budget)
                if not isinstance(item, dict):
                    continue
                detected = infer_category_value_signal(item.get("value"))
                _check_safety_deadline(budget)
                if detected is not None:
                    raise SpecSafetyError(
                        f"dataset spec field {entity.name!r}.{field.name!r} "
                        "contains raw-looking sensitive values"
                    )
    _check_safety_deadline(budget)


def _spec_field_is_sensitive(
    spec: DatasetSpec, entity_name: str, field_name: str, *, budget: GenerationBudget | None = None,
) -> bool:
    field = spec.entity(entity_name).field(field_name)
    if field.sensitive or is_sensitive_field(field.name, field.semantic_type):
        return True
    sensitive_classes = {
        PrivacyClassification.SENSITIVE,
        PrivacyClassification.SECRET,
    }
    for rule in spec.privacy_rules:
        _check_safety_deadline(budget)
        if (
            rule.classification in sensitive_classes
            and (rule.entity is None or rule.entity == entity_name)
            and (rule.field is None or rule.field == field_name)
        ):
            return True
    return False


def assert_profile_safe(profile: DatasetProfile, *, budget: DeadlineBudget | None = None) -> None:
    """Reject raw distributions for fields that are or look sensitive."""

    stage = "dataset profile safety"
    _check_safety_deadline(budget, stage)
    for entity in profile.entities:
        _check_safety_deadline(budget, stage)
        for field in entity.fields:
            _check_safety_deadline(budget, stage)
            sensitive = field.sensitive or is_sensitive_field(field.name, field.semantic_type)
            _check_safety_deadline(budget, stage)
            if not field.distribution:
                continue
            kind = str(field.distribution.get("kind", ""))
            if kind == "categorical" and not sensitive:
                categories = field.distribution.get("categories", [])
                for item in categories:
                    _check_safety_deadline(budget, stage)
                    if not isinstance(item, dict):
                        continue
                    detected = infer_category_value_signal(item.get("value"))
                    _check_safety_deadline(budget, stage)
                    if detected is not None:
                        raise ProfileSafetyError(
                            f"profile field {entity.name!r}.{field.name!r} contains raw-looking sensitive values"
                        )
            if kind == "numeric":
                has_sensitive_summary = has_sensitive_numeric_summary(field.distribution)
                _check_safety_deadline(budget, stage)
                sensitive = sensitive or has_sensitive_summary
            if not sensitive:
                continue
            if kind == "numeric" and any(
                field.distribution.get(key) is not None
                for key in ("min_value", "max_value", "p05", "p95")
            ):
                raise ProfileSafetyError(
                    f"sensitive profile field {entity.name!r}.{field.name!r} "
                    "contains exact numeric summaries"
                )
            if kind not in _SAFE_SENSITIVE_DISTRIBUTIONS:
                raise ProfileSafetyError(
                    f"sensitive profile field {entity.name!r}.{field.name!r} uses unsafe distribution kind {kind!r}"
                )
            if kind == "masked_patterns":
                _validate_masked_patterns(
                    entity.name, field.name, field.distribution.get("patterns", []), budget=budget,
                )
    _check_safety_deadline(budget, stage)


@contextmanager
def _source_row_reader(
    path: Path, binding: CsvSourceBinding | None,
) -> Iterator[csv.DictReader[str]]:
    if binding is not None:
        from test_data_agent.profiling.budget import LocalProfileBudget
        budget = LocalProfileBudget()
        with bound_csv_reader(path, binding, check=lambda: budget.check_deadline("CSV row reuse")) as reader:
            yield reader
        return
    encoding = detect_csv_encoding(path)
    with path.open(newline="", encoding=encoding) as handle:
        sample = handle.read(8192)
        handle.seek(0)
        yield ScopedDictReader(handle, dialect=detect_csv_dialect(sample))


def assert_no_csv_source_rows(
    source_path: Path,
    generated_rows: Iterable[Mapping[str, Any]],
    *,
    entity_name: str | None = None,
    source_binding: CsvSourceBinding | None = None,
) -> None:
    """Stream a CSV and fail without exposing values when any full row is reused."""

    generated = list(generated_rows)
    if not generated and source_binding is None:
        return
    enforce_input_files([source_path])
    with _source_row_reader(source_path, source_binding) as reader:
        fieldnames = validate_csv_headers(
            list(reader.fieldnames) if reader.fieldnames is not None else None
        )
        enforce_input_column_count(len(fieldnames), label="source CSV")
        reader.fieldnames = fieldnames
        signatures = {_row_signature(row, fieldnames) for row in generated}
        for row_count, source_row in enumerate(reader, start=1):
            enforce_input_row_count(row_count, label="source CSV")
            enforce_input_cell_count(row_count * len(fieldnames), label="source CSV")
            if _row_signature(source_row, fieldnames) in signatures:
                label = entity_name or source_path.stem
                raise SourceRowReuseError(
                    f"generated entity {label!r} repeats a complete source row; generation stopped"
                )


def assert_no_profiled_csv_rows(
    source_rows: CSVSourceRowDigests,
    generated_rows: Iterable[Mapping[str, Any]],
    *,
    entity_name: str,
) -> None:
    """Fail when generated output repeats a row from the profiled CSV read."""

    if any(
        csv_row_digest(row, source_rows.field_names) in source_rows.digests
        for row in generated_rows
    ):
        raise SourceRowReuseError(
            f"generated entity {entity_name!r} repeats a complete source row; generation stopped"
        )


def assert_no_csv_folder_source_rows(
    source_folder: Path,
    generated_rows_by_entity: Mapping[str, Iterable[Mapping[str, Any]]],
) -> None:
    for entity_name, rows in generated_rows_by_entity.items():
        source_path = source_folder / f"{entity_name}.csv"
        if source_path.exists():
            assert_no_csv_source_rows(source_path, rows, entity_name=entity_name)


def _validate_masked_patterns(
    entity_name: str,
    field_name: str,
    patterns: Any,
    *,
    error_type: type[ValueError] = ProfileSafetyError,
    context: str = "profile",
    budget: DeadlineBudget | None = None,
) -> None:
    stage = "dataset profile safety" if context == "profile" else "dataset specification safety"
    _check_safety_deadline(budget, stage)
    if not isinstance(patterns, list):
        raise error_type(
            f"sensitive {context} field {entity_name!r}.{field_name!r} has invalid masked patterns"
        )
    for item in patterns:
        _check_safety_deadline(budget, stage)
        pattern = item.get("pattern") if isinstance(item, dict) else None
        if pattern in SENSITIVE_SEMANTIC_TYPES:
            continue
        is_text_length = isinstance(pattern, str) and _TEXT_LENGTH_PATTERN.fullmatch(pattern)
        _check_safety_deadline(budget, stage)
        if is_text_length:
            continue
        raise error_type(
            f"sensitive {context} field {entity_name!r}.{field_name!r} has a raw-looking masked pattern"
        )


def _row_signature(row: Mapping[str, Any], field_names: list[str]) -> str:
    values = ["" if row.get(name) is None else str(row.get(name)) for name in field_names]
    return json.dumps(values, ensure_ascii=True, separators=(",", ":"))


def validate_generated_row_privacy(
    rows_by_entity: dict[str, list[dict[str, Any]]],
    spec: DatasetSpec,
    *,
    parse_numeric_strings: bool = False,
    budget: GenerationBudget | None = None,
) -> list[str]:
    """Check row values with the same synthetic namespace policy as generation."""
    budget = budget or GenerationBudget()
    budget.check("row privacy validation")
    for entity in spec.entities:
        budget.check("row privacy validation")
        # Field policy is constant for this validation call, not for the model lifetime.
        field_policies = []
        for field in entity.fields:
            budget.check("row privacy validation")
            field_policies.append((field, field.sensitive or is_sensitive_field(field.name, field.semantic_type)))
        for row in rows_by_entity.get(entity.name, []):
            budget.check("row privacy validation")
            if not isinstance(row, Mapping):
                budget.check("row privacy validation")
                return ["row privacy validation requires object rows"]
            for field, sensitive in field_policies:
                budget.check("row privacy validation")
                value = row.get(field.name)
                if value in (None, ""):
                    continue
                if isinstance(value, (dict, list, tuple)):
                    budget.check("row privacy validation")
                    return ["row privacy validation requires scalar fields"]
                if not isinstance(value, str) and field.data_type != FieldType.DECIMAL:
                    continue
                # CSV encodes numeric synthetic values as strings. Classify their
                # declared numeric representation, not those digits as a phone.
                if parse_numeric_strings and isinstance(value, str) and (
                    field.data_type == FieldType.INTEGER and parse_int(value) is not None
                    or field.data_type == FieldType.FLOAT and parse_float(value) is not None
                ):
                    continue
                if (
                    field.semantic_type == "numeric_measure"
                    and not _spec_field_is_sensitive(spec, entity.name, field.name)
                    and field.data_type == FieldType.DECIMAL
                    and (isinstance(value, Decimal) or parse_numeric_strings and isinstance(value, str))
                    and isinstance(field.typed_distribution, DecimalRangeDistribution)
                    and value_matches_decimal(
                        value, precision=field.typed_distribution.precision,
                        scale=field.typed_distribution.scale,
                        low=field.typed_distribution.min, high=field.typed_distribution.max,
                    )
                ):
                    continue
                detected = (
                    _decimal_sensitive_value_type(value)
                    if field.data_type == FieldType.DECIMAL
                    else infer_sensitive_value_type(value)
                )
                if field.data_type == FieldType.DECIMAL and isinstance(value, Decimal) and detected:
                    budget.check("row privacy validation")
                    return ["generated dataset failed post-solve privacy validation"]
                # Identifier generation takes precedence over semantic formatting.
                # Accept only its exact source-free token, not arbitrary prefixed text.
                if field.is_identifier and isinstance(value, str) and re.fullmatch(
                    re.escape(SYNTHETIC_PREFIX) + r"-?[0-9]+", value,
                ):
                    continue
                if isinstance(value, str) and (
                    sensitive or detected is not None
                ) and not _is_synthetic_sensitive_value(
                    value,
                    field.semantic_type or detected,
                ):
                    budget.check("row privacy validation")
                    return ["generated dataset failed post-solve privacy validation"]
    budget.check("row privacy validation")
    return []


def _is_synthetic_sensitive_value(value: Any, value_type: str | None) -> bool:
    if not isinstance(value, str):
        return False
    if value_type == "email":
        return value.endswith("@example.test")
    if value_type == "phone":
        return value.startswith("+1-202-555-")
    if value_type == "ssn":
        return value.startswith("000-00-")
    return value.startswith(SYNTHETIC_PREFIX)
