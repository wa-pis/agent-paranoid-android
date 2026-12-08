"""Profile safety cannot depend on a caller-selected source label."""

from __future__ import annotations

import pytest

from test_data_agent.adapters.legacy_profile import legacy_profile_to_dataset_profile
from test_data_agent.generation.planner import infer_dataset_spec
from test_data_agent.safety import assert_profile_safe


SOURCE_TYPES = (
    "csv", "csv_folder", "parquet", "postgres", "postgres_query", "trino",
    "trino_query", "json_profile", "legacy_profile", "custom",
)
EXACT_SUMMARIES = {
    "min_value": 12731.25, "max_value": 92737.75,
    "p05": 12871.5, "p95": 81291.5,
}


@pytest.mark.parametrize("source_type", SOURCE_TYPES)
@pytest.mark.parametrize("classification", ["flag", "name", "semantic"])
def test_legacy_sensitive_summaries_are_suppressed_for_every_source(
    source_type: str, classification: str,
) -> None:
    name = "customer_email" if classification == "name" else "payload"
    profile = legacy_profile_to_dataset_profile({
        "table": "records", "row_count": 2,
        "columns": [{
            "name": name, "data_type": "double", "approx_distinct_count": 2,
            "sensitive": classification == "flag",
            "semantic_type": "ssn" if classification == "semantic" else None,
            **EXACT_SUMMARIES,
        }],
    }, source_type=source_type)

    field = profile.entity("records").field(name)
    assert field.sensitive
    assert field.distribution == {}
    assert_profile_safe(profile)
    spec = infer_dataset_spec(profile)
    for serialized in (profile.model_dump_json(), spec.model_dump_json()):
        assert all(str(value) not in serialized for value in EXACT_SUMMARIES.values())


@pytest.mark.parametrize("source_type", SOURCE_TYPES)
@pytest.mark.parametrize("kind", ["numeric_shape", "masked_patterns", "synthetic_identifier"])
def test_safe_sensitive_distributions_survive_normalization_for_every_source(
    source_type: str, kind: str,
) -> None:
    name = "account_id" if kind == "synthetic_identifier" else "payload"
    profile = legacy_profile_to_dataset_profile({
        "table": "records", "row_count": 2,
        "columns": [{
            "name": name, "data_type": "bigint", "sensitive": True,
            "approx_distinct_count": 2,
            "numeric_shape": {
                "kind": "numeric", "max_abs_magnitude": 3,
                "has_negative": False, "has_positive": True, **EXACT_SUMMARIES,
            } if kind == "numeric_shape" else None,
            "masked_patterns": [{"pattern": "text_len_6", "count": 2}]
            if kind == "masked_patterns" else [],
            **EXACT_SUMMARIES,
        }],
    }, source_type=source_type)

    field = profile.entity("records").field(name)
    assert field.sensitive
    assert field.distribution["kind"] == kind
    assert_profile_safe(profile)
    assert all(str(value) not in profile.model_dump_json() for value in EXACT_SUMMARIES.values())


@pytest.mark.parametrize("source_type", SOURCE_TYPES)
def test_non_sensitive_summaries_remain_available_for_every_source(source_type: str) -> None:
    summaries = {"min_value": 12.5, "max_value": 92.75, "p05": 12.8, "p95": 81.25}
    profile = legacy_profile_to_dataset_profile({
        "table": "records", "row_count": 2,
        "columns": [{"name": "quantity", "data_type": "double", **summaries}],
    }, source_type=source_type)

    field = profile.entity("records").field("quantity")
    assert not field.sensitive
    assert field.distribution["kind"] == "numeric"
    assert all(field.distribution[key] == value for key, value in summaries.items())
    assert_profile_safe(profile)


@pytest.mark.parametrize("source_type", SOURCE_TYPES)
@pytest.mark.parametrize("distinct_count", [4, 100])
def test_lower_bound_cardinality_cannot_create_a_pool_or_primary_key(
    source_type: str, distinct_count: int,
) -> None:
    profile = legacy_profile_to_dataset_profile({
        "table": "records", "row_count": 100,
        "columns": [{
            "name": "record_id", "data_type": "bigint",
            "approx_distinct_count": distinct_count, "unique_ratio_kind": "lower_bound",
        }],
    }, source_type=source_type)

    entity = profile.entity("records")
    field = entity.field("record_id")
    assert field.unique_ratio_kind == "lower_bound"
    assert "pool_size" not in field.distribution
    assert entity.primary_key_candidates == []


@pytest.mark.parametrize("kind,expected_pool", [
    ("exact", 99_999), ("unspecified", None), ("lower_bound", None),
])
def test_csv_exact_cardinality_bypasses_only_the_historical_censor(
    kind: str, expected_pool: int | None,
) -> None:
    profile = legacy_profile_to_dataset_profile({
        "table": "records", "row_count": 100_001,
        "columns": [{
            "name": "record_id", "data_type": "bigint",
            "approx_distinct_count": 99_999, "unique_ratio_kind": kind,
        }],
    }, source_type="csv")

    field = profile.entity("records").field("record_id")
    assert field.unique_ratio_kind == kind
    assert field.distribution.get("pool_size") == expected_pool
