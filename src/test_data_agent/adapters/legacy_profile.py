"""Normalize legacy profile payloads into DatasetProfile and DatasetSpec."""

from __future__ import annotations

import math
from collections.abc import Iterable, Iterator, Mapping
import re
from typing import Any, TypeVar

from test_data_agent.core.dataset import DatasetProfile, DatasetSpec
from test_data_agent.core.distribution import CategoryWeight, MaskedPattern
from test_data_agent.core.entity import EntityProfile
from test_data_agent.core.field import FieldProfile, FieldType
from test_data_agent.core.limits import GenerationBudget
from test_data_agent.core.privacy import (
    LocalCategoryField,
    has_sensitive_numeric_summary,
    infer_category_value_signal,
    is_sensitive_field,
    mask_pattern,
)
from test_data_agent.core.semantics import (
    ColumnSemanticEvidence,
    semantic_name_hint,
    supported_signal_type,
)
from test_data_agent.generation.planner import infer_dataset_spec
from test_data_agent.profile_types import ProfileDataType, coerce_profile_type


# Older single-CSV profiles stopped counting at this historical boundary.
_LEGACY_CSV_DISTINCT_CENSOR = 99_999
_NormalizationItem = TypeVar("_NormalizationItem")


def _check_normalization_deadline(budget: GenerationBudget | None) -> None:
    if budget is not None:
        budget.check("legacy profile normalization")


def _normalization_items(
    items: Iterable[_NormalizationItem], budget: GenerationBudget | None,
) -> Iterator[_NormalizationItem]:
    if budget is None:
        yield from items
        return
    for item in items:
        _check_normalization_deadline(budget)
        yield item
    _check_normalization_deadline(budget)


def legacy_profile_to_dataset_profile(
    profile: Mapping[str, Any],
    *,
    source_type: str = "legacy_profile",
    max_chars: int | None = None,
    budget: GenerationBudget | None = None,
) -> DatasetProfile:
    _check_normalization_deadline(budget)
    table_name = str(profile.get("table", "synthetic_table"))
    row_count = int(profile.get("row_count", 0) or 0)
    field_profiles = [
        _field_profile_from_column(
            table_name,
            row_count,
            column,
            non_null_count=_exact_non_null_count(profile.get("row_count"), column),
            max_chars=max_chars,
            budget=budget,
        )
        for column in _normalization_items(profile.get("columns", []), budget)
    ]

    for field, column in _normalization_items(
        zip(field_profiles, profile.get("columns", []), strict=True), budget,
    ):
        if field.null_ratio is None:
            continue
        distinct = column.get("approx_distinct_count")
        non_null_rows = row_count * (1 - field.null_ratio)
        if (
            field.is_identifier and field.unique_ratio_kind != "lower_bound"
            and type(distinct) is int
            and 0 < distinct < non_null_rows
            and not (
                source_type == "csv" and field.unique_ratio_kind != "exact"
                and distinct >= _LEGACY_CSV_DISTINCT_CENSOR
            )
        ):
            field.distribution = {**field.distribution, "pool_size": distinct}

    primary_key_candidates = [
        field.name
        for field in _normalization_items(field_profiles, budget)
        if field.is_identifier and field.unique_ratio is not None and field.unique_ratio >= 1.0
        and field.unique_ratio_kind != "lower_bound"
    ]

    local_category_fields = [
        LocalCategoryField.model_validate(item)
        for item in _normalization_items(profile.get("local_category_fields", []), budget)
    ]
    entity = EntityProfile(
        name=table_name,
        row_count=row_count,
        fields=field_profiles,
        primary_key_candidates=primary_key_candidates,
    )
    _check_normalization_deadline(budget)
    result = DatasetProfile(
        source_type=source_type, local_category_fields=local_category_fields, entities=[entity],
    )
    _check_normalization_deadline(budget)
    return result


def legacy_profile_to_dataset_spec(
    profile: Mapping[str, Any],
    *,
    count: int | None = None,
    seed: int | None = None,
    source_type: str = "legacy_profile",
) -> DatasetSpec:
    dataset_spec = infer_dataset_spec(
        legacy_profile_to_dataset_profile(profile, source_type=source_type),
        count=count,
    )
    if seed is not None:
        dataset_spec.generation_settings.seed = seed
    return dataset_spec


def _field_profile_from_column(
    table_name: str,
    row_count: int,
    column: Mapping[str, Any],
    *,
    non_null_count: int | None = None,
    max_chars: int | None = None,
    budget: GenerationBudget | None,
) -> FieldProfile:
    name = str(column.get("name", "column"))
    unique_ratio = None if column.get("approx_distinct_count", 0) is None else _safe_ratio(
        column.get("approx_distinct_count"), row_count
    )
    is_identifier = _is_identifier(name, unique_ratio if unique_ratio is not None else 0.0) and not (
        column.get("top_values") and unique_ratio is not None and unique_ratio < 1.0
    )
    semantic_type = _optional_string(column.get("semantic_type"))
    top_values = column.get("top_values") or []
    evidence = ColumnSemanticEvidence()
    signals = []
    frequencies: list[int] = []
    valid_coverage = True
    for item in _normalization_items(top_values, budget):
        if not isinstance(item, Mapping):
            raise ValueError("profile top values must contain object entries")
        value = item.get("value")
        signal = infer_category_value_signal(value, max_chars=max_chars)
        _check_normalization_deadline(budget)
        count = item.get("count")
        frequency = count if type(count) is int and count > 0 else 0
        valid_coverage = valid_coverage and frequency > 0 and value is not None
        try:
            numeric = value is not None and math.isfinite(float(value))
        except (TypeError, ValueError, OverflowError):
            numeric = False
        evidence.add(signal, numeric=numeric, count=frequency)
        signals.append(signal)
        frequencies.append(frequency)
    inferred_semantic = evidence.resolve_aggregate(
        name, non_null_count=non_null_count if valid_coverage else None,
    )
    if any(signal.strong_secret for signal in evidence.matches) or semantic_type is None:
        semantic_type = inferred_semantic or semantic_type
    sensitive = (
        bool(column.get("sensitive", False))
        or is_sensitive_field(name, semantic_type)
        or evidence.sensitive
        or has_sensitive_numeric_summary(column, max_chars=max_chars)
    )
    _check_normalization_deadline(budget)
    precision, scale = _declared_decimal_shape(column)
    hint = semantic_name_hint(name, numeric=evidence.all_numeric)
    masked_top_values = [
        MaskedPattern(
            pattern=mask_pattern(
                str(item.get("value", "")),
                (supported_signal_type(signal, hint=hint, numeric=evidence.all_numeric)
                 if signal is not None else None) or semantic_type,
            ),
            count=count,
        ).model_dump(mode="json")
        for item, signal, count in _normalization_items(
            zip(top_values, signals, frequencies, strict=True), budget,
        )
    ] if sensitive else []
    return FieldProfile(
        name=name,
        data_type=_field_type_from_raw(column.get("data_type", "string")),
        decimal_precision=precision,
        decimal_scale=scale,
        nullable=bool(column.get("nullable", False)),
        null_ratio=None if column.get("null_ratio", 0.0) is None
        else float(column.get("null_ratio", 0.0)),
        unique_ratio=unique_ratio,
        unique_ratio_kind=column.get("unique_ratio_kind", "unspecified"),
        sensitive=sensitive,
        semantic_type=semantic_type,
        numeric_storage_type=column.get("numeric_storage_type"),
        is_identifier=is_identifier,
        distribution=_distribution_from_profile_column(
            name,
            table_name,
            is_identifier,
            sensitive,
            column,
            masked_top_values=masked_top_values,
            budget=budget,
        ),
    )


def _field_type_from_raw(value: Any) -> FieldType:
    if isinstance(value, ProfileDataType):
        return _field_type_from_profile_type(value)
    normalized = str(value).lower()
    if normalized == FieldType.INTEGER.value:
        return FieldType.INTEGER
    if normalized == FieldType.FLOAT.value:
        return FieldType.FLOAT
    if normalized == FieldType.DECIMAL.value:
        return FieldType.DECIMAL
    if normalized == FieldType.BOOLEAN.value:
        return FieldType.BOOLEAN
    if normalized == FieldType.DATE.value:
        return FieldType.DATE
    if normalized == FieldType.DATETIME.value:
        return FieldType.DATETIME
    coerced = coerce_profile_type(normalized)
    if coerced in {
        ProfileDataType.EMAIL,
        ProfileDataType.PHONE,
        ProfileDataType.NAME,
        ProfileDataType.ADDRESS,
    }:
        return FieldType.STRING
    return _field_type_from_profile_type(coerced)


def _declared_decimal_shape(column: Mapping[str, Any]) -> tuple[Any, Any]:
    precision = column.get("decimal_precision")
    scale = column.get("decimal_scale")
    if precision is not None or scale is not None:
        return precision, scale
    raw = str(column.get("data_type", "")).lower().replace(" ", "")
    if not raw.startswith(("decimal(", "numeric(")):
        return None, None
    match = re.fullmatch(r"(?:decimal|numeric)\((\d{1,4})(?:,(\d{1,4}))?\)", raw)
    if match is None:
        raise ValueError("unsupported decimal type declaration")
    return int(match.group(1)), int(match.group(2) or "0")


def _field_type_from_profile_type(data_type: ProfileDataType) -> FieldType:
    if data_type == ProfileDataType.INTEGER:
        return FieldType.INTEGER
    if data_type == ProfileDataType.FLOAT:
        return FieldType.FLOAT
    if data_type == ProfileDataType.DECIMAL:
        return FieldType.DECIMAL
    if data_type == ProfileDataType.BOOLEAN:
        return FieldType.BOOLEAN
    if data_type == ProfileDataType.DATE:
        return FieldType.DATE
    if data_type == ProfileDataType.DATETIME:
        return FieldType.DATETIME
    return FieldType.STRING


def _distribution_from_profile_column(
    name: str,
    table_name: str,
    is_identifier: bool,
    sensitive: bool,
    column: Mapping[str, Any],
    *,
    masked_top_values: list[dict[str, Any]],
    budget: GenerationBudget | None,
) -> dict[str, Any]:
    raw_type = str(column.get("data_type", "")).lower()
    if raw_type == FieldType.DECIMAL.value or coerce_profile_type(raw_type) == ProfileDataType.DECIMAL:
        shape = column.get("numeric_shape")
        return {"kind": "numeric_shape", **dict(shape)} if isinstance(shape, Mapping) else {}
    top_values = column.get("top_values") or []
    masked_patterns = column.get("masked_patterns") or []
    if is_identifier:
        return {"kind": "synthetic_identifier", "prefix": _identifier_prefix(name, table_name)}
    if masked_patterns:
        return {
            "kind": "masked_patterns",
            "patterns": [
                MaskedPattern.model_validate(item).model_dump(mode="json")
                for item in _normalization_items(masked_patterns, budget)
            ],
        }
    if sensitive and top_values:
        return {
            "kind": "masked_patterns",
            "patterns": masked_top_values,
        }
    if top_values:
        categories = []
        for item in _normalization_items(top_values, budget):
            try:
                count = float(item.get("count", 1) or 1)
            except (TypeError, ValueError, OverflowError):
                raise ValueError("profile category counts must be numeric") from None
            if not math.isfinite(count) or count < 0:
                raise ValueError("profile category counts must be numeric")
            categories.append(
                CategoryWeight(value=item.get("value"), count=count).model_dump(mode="json")
            )
        return {
            "kind": "categorical",
            "categories": categories,
        }

    if sensitive:
        numeric_shape = column.get("numeric_shape")
        if isinstance(numeric_shape, Mapping):
            return {**dict(numeric_shape), "kind": "numeric_shape"}
        return {}

    numeric_shape = column.get("numeric_shape")
    if isinstance(numeric_shape, Mapping):
        return {**dict(numeric_shape), "kind": "numeric_shape"}

    numeric_distribution = {
        "kind": "numeric",
        "min_value": column.get("min_value"),
        "max_value": column.get("max_value"),
        "p05": column.get("p05"),
        "p95": column.get("p95"),
    }
    if any(value is not None for key, value in numeric_distribution.items() if key != "kind"):
        return numeric_distribution

    if column.get("min_date") is not None or column.get("max_date") is not None:
        return {"kind": "date_range", "min": column.get("min_date"), "max": column.get("max_date")}
    if column.get("min_timestamp") is not None or column.get("max_timestamp") is not None:
        return {"kind": "datetime_range", "min": column.get("min_timestamp"), "max": column.get("max_timestamp")}
    return {}


def _is_identifier(name: str, unique_ratio: float) -> bool:
    del unique_ratio
    normalized = name.lower()
    return normalized == "id" or normalized.endswith("_id")


def _identifier_prefix(name: str, table_name: str) -> str:
    stem = name.removesuffix("_id")
    if stem and stem != name:
        return f"{stem.upper()}-"
    return f"{table_name.upper()}-"


def _optional_string(value: Any) -> str | None:
    if value in (None, ""):
        return None
    return str(value)


def _exact_non_null_count(row_count: Any, column: Mapping[str, Any]) -> int | None:
    if type(row_count) is not int or row_count < 0:
        return None
    if "non_null_count" in column:
        count = column["non_null_count"]
        if type(count) is int and 0 <= count <= row_count:
            if "null_count" in column:
                null_count = column["null_count"]
                if type(null_count) is not int or null_count != row_count - count:
                    return None
            return count
        return None
    null_count = column.get("null_count")
    if type(null_count) is int and 0 <= null_count <= row_count:
        return row_count - null_count
    return None


def _safe_ratio(distinct_count: Any, row_count: int) -> float:
    if row_count <= 0:
        return 0.0
    try:
        return min(max(float(distinct_count or 0) / row_count, 0.0), 1.0)
    except (TypeError, ValueError):
        return 0.0


__all__ = [
    "legacy_profile_to_dataset_profile",
    "legacy_profile_to_dataset_spec",
]
