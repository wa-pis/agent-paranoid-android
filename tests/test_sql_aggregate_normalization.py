from __future__ import annotations

from datetime import date

import pytest

from test_data_agent import postgres_profiler as postgres
from test_data_agent import sql_query_profiling as query
from test_data_agent.postgres_config import PostgresConfig
from test_data_agent.sql_query_source import SqlQueryAdapter, ValidatedSqlQuery


def column_profile(adapter: str, summary: dict[str, object], data_type: str = "bigint") -> dict[str, object]:
    if adapter == "postgres":
        config = PostgresConfig(
            source_id="fixture", host="db.example.test", port=5432,
            database="fixture", user="profiler", password_env=None,
            allowed_schemas=frozenset({"public"}),
            allowed_tables=frozenset({"public.measures"}),
            allowed_columns=frozenset({"public.measures.amount"}),
        )
        return postgres.PostgresProfiler(config, lambda _: [summary])._profile_column(
            "public", "measures", 3,
            {"column_name": "amount", "data_type": data_type, "is_nullable": True}, None,
        )
    plan = ValidatedSqlQuery(
        adapter=SqlQueryAdapter.POSTGRES, source_id="fixture", entity_name="measures",
        table_parts=("public", "measures"), output_fields=("amount",),
        fingerprint="a" * 64, sql='SELECT "amount" FROM "public"."measures"',
        safe_temporal_output_fields=frozenset({"amount"}),
    )
    return query._profile_column(
        plan, query.QueryResultColumn("amount", data_type, True), 3,
        lambda _: pytest.fail("normalization must not fetch source values"), None, summary,
    )


@pytest.fixture
def summary() -> dict[str, object]:
    return {"row_count": 3, "non_null_count": 2, "distinct_count": 1,
            "has_negative": False, "has_positive": True, "max_abs_magnitude": 2}


@pytest.mark.parametrize("adapter", ["postgres", "query"])
def test_common_count_and_numeric_metadata(adapter, summary):
    result = column_profile(adapter, summary)
    assert {key: result[key] for key in (
        "non_null_count", "null_count", "null_ratio", "approx_distinct_count", "numeric_shape",
    )} == {
        "non_null_count": 2, "null_count": 1, "null_ratio": 1 / 3,
        "approx_distinct_count": 1,
        "numeric_shape": {"max_abs_magnitude": 2, "has_negative": False, "has_positive": True},
    }


@pytest.mark.parametrize("adapter,prefix,error_type", [
    ("postgres", "PostgreSQL column ", postgres.PostgresProfileError),
    ("query", "SQL query ", query.SqlQueryProfileError),
])
@pytest.mark.parametrize("changes,suffix", [
    ({"row_count": True, "non_null_count": -1}, "row count is invalid"),
    ({"non_null_count": "fictional-private-value", "distinct_count": -1}, "non-null count is invalid"),
    ({"distinct_count": False}, "distinct count is invalid"),
    ({"row_count": 4, "non_null_count": 4}, "aggregate counts are invalid"),
    ({"non_null_count": 4}, "aggregate counts are invalid"),
    ({"distinct_count": 3}, "aggregate counts are invalid"),
])
def test_counts_keep_adapter_diagnostics_and_validation_order(adapter, prefix, error_type, changes, suffix, summary):
    summary.update(changes)
    with pytest.raises(error_type) as caught:
        column_profile(adapter, summary)
    assert str(caught.value) == prefix + suffix
    assert "fictional-private-value" not in str(caught.value)


def test_boolean_encodings_remain_adapter_specific(summary):
    summary.update(has_negative="NO", has_positive="yes")
    assert column_profile("postgres", summary)["numeric_shape"] == {
        "max_abs_magnitude": 2, "has_negative": False, "has_positive": True,
    }
    with pytest.raises(query.SqlQueryProfileError, match="^SQL query boolean aggregate is invalid$"):
        column_profile("query", summary)


@pytest.mark.parametrize("adapter,error_type,message", [
    ("postgres", postgres.PostgresProfileError, "PostgreSQL metadata contains an invalid boolean"),
    ("query", query.SqlQueryProfileError, "SQL query boolean aggregate is invalid"),
])
def test_boolean_failure_precedes_prevalence_and_magnitude(adapter, error_type, message, summary):
    summary.update(has_negative=1, zero_count=-1, subunit_count=-1, max_abs_magnitude="fictional-private-value")
    with pytest.raises(error_type) as caught:
        column_profile(adapter, summary)
    assert str(caught.value) == message


@pytest.mark.parametrize("adapter", ["postgres", "query"])
def test_prevalence_failure_precedes_invalid_magnitude(adapter, summary):
    summary.update(zero_count=-1, subunit_count=0, max_abs_magnitude="fictional-private-value")
    with pytest.raises(ValueError, match="^numeric prevalence aggregate counts are invalid$"):
        column_profile(adapter, summary)


@pytest.mark.parametrize("adapter", ["postgres", "query"])
def test_magnitude_without_sign_or_prevalence_is_not_retained(adapter, summary):
    summary.update(has_negative=None, has_positive=None, max_abs_magnitude="fictional-private-value")
    assert "numeric_shape" not in column_profile(adapter, summary)


@pytest.mark.parametrize("adapter", ["postgres", "query"])
def test_zero_only_prevalence_retains_zero_shape_without_magnitude(adapter, summary):
    summary.update(has_negative=False, has_positive=False, max_abs_magnitude=None,
                   zero_count=2, subunit_count=0, min_subunit_magnitude=None)
    assert column_profile(adapter, summary)["numeric_shape"] == {
        "max_abs_magnitude": 0, "has_negative": False, "has_positive": False,
        "zero_ratio": 1.0, "subunit_ratio": 0.0,
    }


def test_empty_temporal_aggregate_contracts_remain_distinct(summary):
    summary.update(non_null_count=0, distinct_count=0,
                   min_temporal=date(2000, 1, 1), max_temporal=date(2000, 1, 2))
    assert "min_date" not in column_profile("postgres", summary, "date")
    with pytest.raises(query.SqlQueryProfileError, match="^SQL query empty temporal bounds are invalid$"):
        column_profile("query", summary, "date")
