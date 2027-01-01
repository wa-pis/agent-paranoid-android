"""Fictional differential contract against complete frozen AE query authorization."""
from __future__ import annotations

import copy
from dataclasses import fields, replace
import hashlib
from pathlib import Path
from typing import Any, Callable

import pytest

import test_data_agent.sql_query_source as source


# Exact AE authorizer and every private policy helper it calls. No Git, live
# provider, database, source rows, or external oracle is needed by these tests.
_FROZEN_AE_HEAD = "ae7222a14d8bec8c1c47c5e45d508f7658834de4"
_FROZEN_AE_MODULE_SHA256 = "72dd258b9bafc50dd37358c3ba2aca30fe1f036fd87436091ed9953f3a98aa6a"
_FROZEN_AUTHORIZATION_SHA256 = 'b9e1d2515c45458c1cfc09a85eacc55f8972c8e211267695d19dbbd88dd0340e'
_FROZEN_AUTHORIZATION = r'''def authorize_query_source(
    draft: QuerySourceDraft,
    columns: tuple[QuerySourceColumn, ...],
) -> ValidatedSqlQuery:
    """Authorize every source column and expand stars to explicit projections."""

    if exp is None:
        raise SqlQuerySourceError("SQL query parser is unavailable")
    metadata = {column.name: column for column in columns}
    if not metadata or len(metadata) != len(columns):
        raise SqlQuerySourceError("SQL query source metadata is invalid")
    for column in columns:
        if not _IDENTIFIER_RE.fullmatch(column.name) or not column.data_type.strip():
            raise SqlQuerySourceError("SQL query source metadata is invalid")

    statement = draft.statement.copy()
    projections: list[Any] = []
    for projection in statement.expressions:
        if _is_star_projection(projection):
            if (
                isinstance(projection, exp.Column)
                and projection.table != draft.table_alias
            ):
                raise SqlQuerySourceError(
                    "SQL query wildcard qualification is invalid"
                )
            for name in sorted(metadata):
                projections.append(exp.column(name, table=draft.table_alias))
            continue
        projections.append(projection)
    if len(projections) > draft.request.limits.max_projected_columns:
        raise SqlQuerySourceError("SQL query projected-column budget exceeded")
    statement.set("expressions", projections)
    _validate_aggregate_shape(statement)

    for column in statement.find_all(exp.Column):
        if isinstance(column.this, exp.Star):
            raise SqlQuerySourceError("SQL query wildcard expansion failed")
        if column.db or column.catalog:
            raise SqlQuerySourceError("SQL query column qualification is invalid")
        if column.table and column.table != draft.table_alias:
            raise SqlQuerySourceError("SQL query column qualification is invalid")
        if column.name not in metadata:
            raise SqlQuerySourceError("SQL query references an unauthorized column")

    output_fields = tuple(_projection_name(item) for item in statement.expressions)
    if len(output_fields) != len(set(output_fields)):
        raise SqlQuerySourceError("SQL query output field names must be unique")
    sensitive_output_fields = frozenset(
        output
        for projection, output in zip(statement.expressions, output_fields, strict=True)
        if infer_sensitive_from_name(output)
        or any(
            infer_sensitive_from_name(column.name)
            for column in projection.find_all(exp.Column)
        )
    )
    source_fields_are_non_sensitive = all(
        not infer_sensitive_from_name(column.name)
        for column in statement.find_all(exp.Column)
    )
    safe_temporal_output_fields = frozenset(
        output
        for projection, output in zip(statement.expressions, output_fields, strict=True)
        if source_fields_are_non_sensitive
        and (source := _direct_source_field(projection)) is not None
        and not infer_sensitive_from_name(source)
        and not infer_sensitive_from_name(output)
    )
    safe_local_category_output_fields = frozenset(
        output
        for projection, output in zip(statement.expressions, output_fields, strict=True)
        if (source := _direct_source_field(projection)) is not None
        and _local_category_field_is_safe(source)
        and _local_category_field_is_safe(output)
    )
    dialect = "postgres" if draft.request.adapter is SqlQueryAdapter.POSTGRES else "trino"
    canonical_sql = statement.sql(dialect=dialect, pretty=False)
    fingerprint = hashlib.sha256(
        (
            f"{QUERY_SOURCE_POLICY_VERSION}\n{draft.request.adapter.value}\n"
            f"{canonical_sql}"
        ).encode("utf-8")
    ).hexdigest()
    return ValidatedSqlQuery(
        adapter=draft.request.adapter,
        source_id=draft.request.source_id,
        entity_name=draft.request.entity_name,
        table_parts=draft.table_parts,
        output_fields=output_fields,
        fingerprint=fingerprint,
        sql=canonical_sql,
        safe_temporal_output_fields=safe_temporal_output_fields,
        safe_local_category_output_fields=safe_local_category_output_fields,
        has_unmodeled_expressions=any(
            bool(projection.find(exp.AggFunc))
            or _direct_source_field(projection) is None and any(projection.find_all(exp.Column))
            for projection in statement.expressions
        ),
        sensitive_output_fields=sensitive_output_fields,
    )


def _validate_aggregate_shape(statement: Any) -> None:
    """Bound the approved single-table aggregate subset before derived queries."""
    aggregates = tuple(statement.find_all(exp.AggFunc))
    group = statement.args.get("group")
    if not aggregates and group is None:
        return
    groups = tuple(group.expressions) if group is not None else ()
    if (group is not None and (not groups or any(
            value for key, value in group.args.items() if key != "expressions"))
            or any(not isinstance(item, exp.Column) or item.is_star for item in groups)):
        raise SqlQuerySourceError("SQL query requires explicit grouping columns")
    grouped_names = {item.name for item in groups}
    projected_aggregates = []
    for projection in statement.expressions:
        value = projection.this if isinstance(projection, exp.Alias) else projection
        if isinstance(value, exp.AggFunc):
            projected_aggregates.append(value)
            argument = value.this
            if (argument is None or value.expressions
                    or any(argument.find_all(exp.AggFunc))
                    or any(argument.find_all(exp.Star)) and not (
                        isinstance(value, exp.Count) and type(argument) is exp.Star)):
                raise SqlQuerySourceError("SQL query aggregate argument is unsupported")
        elif not isinstance(value, exp.Column) or value.is_star or value.name not in grouped_names:
            raise SqlQuerySourceError("SQL query projection must be grouped or aggregated")
    if len(aggregates) != len(projected_aggregates):
        raise SqlQuerySourceError("SQL query aggregate placement is unsupported")
    # Grouping and MIN/MAX can reveal source values; aliases cannot declassify them.
    if any(infer_sensitive_from_name(column.name) for column in statement.find_all(exp.Column)):
        raise SqlQuerySourceError("SQL query aggregate source is sensitive")


def _local_category_field_is_safe(name: str) -> bool:
    try:
        validate_local_category_field(field_name=name, semantic_type=None, sensitive=False)
    except ValueError:
        return False
    return True


def _direct_source_field(projection: Any) -> str | None:
    source = projection.this if isinstance(projection, exp.Alias) else projection
    return source.name if isinstance(source, exp.Column) else None


def _projection_name(projection: Any) -> str:
    if isinstance(projection, exp.Column):
        name = projection.name
    elif isinstance(projection, exp.Alias):
        name = projection.alias
    else:
        raise SqlQuerySourceError("SQL query expressions require explicit aliases")
    if not _IDENTIFIER_RE.fullmatch(name):
        raise SqlQuerySourceError("SQL query output field name is invalid")
    return name


def _is_star_projection(projection: Any) -> bool:
    return isinstance(projection, exp.Star) or (
        isinstance(projection, exp.Column) and isinstance(projection.this, exp.Star)
    )
'''


@pytest.fixture
def frozen_authorize() -> Callable[..., source.ValidatedSqlQuery]:
    assert hashlib.sha256(_FROZEN_AUTHORIZATION.encode()).hexdigest() == _FROZEN_AUTHORIZATION_SHA256
    namespace = vars(source).copy()
    exec(compile(_FROZEN_AUTHORIZATION, "<frozen-AE-query-authorization>", "exec"), namespace)
    return namespace["authorize_query_source"]


def _draft(
    tmp_path: Path,
    adapter: source.SqlQueryAdapter,
    selection: str,
    suffix: str = "",
    *,
    projected_limit: int = 100,
) -> source.QuerySourceDraft:
    table = "public.fictional_records" if adapter is source.SqlQueryAdapter.POSTGRES else "lake.safe.fictional_records"
    path = tmp_path / "fictional-query.sql"
    path.write_text(f"SELECT {selection} FROM {table} AS o{suffix}", encoding="utf-8")
    request = source.SqlQueryProfileRequest(
        adapter, "fictional", "records", path,
        source.SqlQueryProfileLimits(max_projected_columns=projected_limit),
    )
    return source.inspect_query_source(request)


def _columns() -> tuple[source.QuerySourceColumn, ...]:
    return tuple(source.QuerySourceColumn(name, data_type, nullable) for name, data_type, nullable in (
        ("status", "varchar", False), ("amount", "numeric", True),
        ("order_id", "bigint", False), ("customer_email", "varchar", True),
        ("observed_at", "timestamp", True),
    ))


def _public_fields(query: source.ValidatedSqlQuery) -> dict[str, Any]:
    result = {
        "adapter": query.adapter,
        "source_id": query.source_id,
        "entity_name": query.entity_name,
        "table_parts": query.table_parts,
        "output_fields": query.output_fields,
        "fingerprint": query.fingerprint,
        "sql": query.sql,
        "safe_local_category_output_fields": query.safe_local_category_output_fields,
        "safe_temporal_output_fields": query.safe_temporal_output_fields,
        "has_unmodeled_expressions": query.has_unmodeled_expressions,
        "sensitive_output_fields": query.sensitive_output_fields,
    }
    assert set(result) == {field.name for field in fields(source.ValidatedSqlQuery)}
    return result


def _capture(function: Callable[..., Any], draft: source.QuerySourceDraft, columns: tuple) -> tuple:
    before = copy.deepcopy(draft.statement.dump())
    metadata = copy.deepcopy(columns)
    try:
        result = function(draft, columns)
    except Exception as error:
        return ("error", type(error), error.args, type(error.__cause__),
                type(error.__context__), error.__suppress_context__)
    else:
        return ("query", _public_fields(result))
    finally:
        assert draft.statement.dump() == before
        assert columns == metadata


def _compare(frozen_authorize: Callable[..., Any], draft: source.QuerySourceDraft, columns: tuple) -> tuple:
    expected = _capture(frozen_authorize, draft, columns)
    actual = _capture(source.authorize_query_source, draft, columns)
    assert actual == expected
    return actual


@pytest.mark.parametrize("adapter", list(source.SqlQueryAdapter))
@pytest.mark.parametrize("selection,suffix,temporal,local,sensitive,unmodeled", [
    ("status AS state", "", {"state"}, {"state"}, set(), False),
    ("status AS state", " WHERE customer_email IS NOT NULL", set(), {"state"}, set(), False),
    ("customer_email AS payload", "", set(), set(), {"payload"}, False),
    ("status AS customer_email", "", set(), set(), {"customer_email"}, False),
    ("LOWER(status) AS state", "", set(), set(), set(), True),
    ("'fictional_category' AS state", "", set(), set(), set(), False),
    ("1 + 2 AS constant_value", "", set(), set(), set(), False),
    ("COALESCE(status, 'fictional') AS state", "", set(), set(), set(), True),
    ("COUNT(*) AS total", "", set(), set(), set(), True),
    ("SUM(amount) AS total", "", set(), set(), set(), True),
    ("status AS state, COUNT(*) AS total", " GROUP BY status", {"state"}, {"state"}, set(), True),
    ("order_id", "", {"order_id"}, set(), set(), False),
    ("observed_at AS measured_at", "", {"measured_at"}, {"measured_at"}, set(), False),
])
def test_fictional_projection_policy_matches_complete_ae(
    tmp_path, frozen_authorize, adapter, selection, suffix, temporal, local, sensitive, unmodeled,
):
    outcome, result = _compare(frozen_authorize, _draft(tmp_path, adapter, selection, suffix), _columns())
    assert outcome == "query"
    assert result["safe_temporal_output_fields"] == temporal
    assert result["safe_local_category_output_fields"] == local
    assert result["sensitive_output_fields"] == sensitive
    assert result["has_unmodeled_expressions"] is unmodeled


@pytest.mark.parametrize("adapter", list(source.SqlQueryAdapter))
@pytest.mark.parametrize("selection", ["*", "o.*", "amount, status", "status, amount"])
def test_explicit_and_wildcard_order_sql_and_fingerprint_match(tmp_path, frozen_authorize, adapter, selection):
    draft = _draft(tmp_path, adapter, selection)
    outcome, result = _compare(frozen_authorize, draft, tuple(reversed(_columns())))
    assert outcome == "query"
    expected = tuple(sorted(column.name for column in _columns())) if "*" in selection else tuple(selection.split(", "))
    assert result["output_fields"] == expected
    if "*" in selection:
        assert "*" not in result["sql"]
        assert result["safe_temporal_output_fields"] == frozenset()
        assert "status" in result["safe_local_category_output_fields"]
        assert result["sensitive_output_fields"] == {"customer_email"}
    assert result["fingerprint"] == hashlib.sha256(
        f"1.2\n{adapter.value}\n{result['sql']}".encode()
    ).hexdigest()


@pytest.mark.parametrize("adapter", list(source.SqlQueryAdapter))
@pytest.mark.parametrize("selection,suffix,columns,limit,message", [
    ("wrong.*", "", (), 100, "source metadata is invalid"),
    ("wrong.*", "", (source.QuerySourceColumn("status", "text", False),), 100, "wildcard qualification is invalid"),
    ("*", "", _columns(), 2, "projected-column budget exceeded"),
    ("SUM(amount) + 1 AS bad", "", _columns(), 100, "projection must be grouped or aggregated"),
    ("customer_email AS payload, COUNT(*) AS total", " GROUP BY customer_email", (source.QuerySourceColumn("status", "text", False),), 100, "aggregate source is sensitive"),
    ("unlisted", "", _columns(), 100, "unauthorized column"),
    ("wrong.status", "", _columns(), 100, "column qualification is invalid"),
    ("status AS state, amount AS state", "", _columns(), 100, "output field names must be unique"),
    ("amount * 2", "", _columns(), 100, "expressions require explicit aliases"),
    ('status AS "bad-name"', "", _columns(), 100, "output field name is invalid"),
    ("status", "", (source.QuerySourceColumn("status", "text", False), source.QuerySourceColumn("status", "text", False)), 100, "source metadata is invalid"),
    ("status", "", (source.QuerySourceColumn("bad-name", "text", False),), 100, "source metadata is invalid"),
    ("status", "", (source.QuerySourceColumn("status", " ", False),), 100, "source metadata is invalid"),
    ("*, status", "", _columns(), 100, "output field names must be unique"),
])
def test_guard_priority_and_fixed_error_match_ae(tmp_path, frozen_authorize, adapter, selection, suffix, columns, limit, message):
    # Inspection originally sees a valid projection count; a manually supplied
    # lower authorization cap exercises expansion precedence independently.
    draft = _draft(tmp_path, adapter, selection, suffix)
    draft = replace(draft, request=replace(draft.request, limits=source.SqlQueryProfileLimits(max_projected_columns=limit)))
    result = _compare(frozen_authorize, draft, columns)
    assert result[0] == "error"
    assert result[1] is source.SqlQuerySourceError
    assert message in result[2][0]
    assert "fictional_records" not in result[2][0]
    assert "customer_email" not in result[2][0]


@pytest.mark.parametrize("adapter", list(source.SqlQueryAdapter))
@pytest.mark.parametrize("extra", ["literal", "aggregate"])
def test_exported_manual_draft_extra_ast_arguments_match(tmp_path, frozen_authorize, adapter, extra):
    draft = _draft(tmp_path, adapter, "status")
    value = source.exp.Literal.number(7) if extra == "literal" else source.exp.Min(this=source.exp.column("status"))
    draft.statement.expressions[0].set("fictional_extra", value)
    _compare(frozen_authorize, draft, _columns())


@pytest.mark.parametrize("adapter", list(source.SqlQueryAdapter))
@pytest.mark.parametrize("selection", ["status AS state, amount AS total", "LOWER(status) AS state, amount AS total"])
@pytest.mark.parametrize("serialization_fails", [False, True])
def test_inference_find_remains_late_and_short_circuits_like_ae(
    tmp_path, frozen_authorize, monkeypatch, adapter, selection, serialization_fails,
):
    draft = _draft(tmp_path, adapter, selection)
    original_find = source.exp.Expression.find
    original_sha256 = source.hashlib.sha256
    events: list[str] = []

    def sql(statement, *args, **kwargs):
        events.append("serialize")
        if serialization_fails:
            raise RuntimeError("fictional serialization refusal")
        return "SELECT fictional_serialization"

    def fingerprint(payload):
        events.append("fingerprint")
        return original_sha256(payload)

    def find(expression, *types, **kwargs):
        if types == (source.exp.AggFunc,):
            events.append("late_aggregate_find")
        return original_find(expression, *types, **kwargs)

    monkeypatch.setattr(source.exp.Select, "sql", sql)
    monkeypatch.setattr(source.exp.Expression, "find", find)
    monkeypatch.setattr(source.hashlib, "sha256", fingerprint)
    expected = _capture(frozen_authorize, draft, _columns())
    expected_events = events.copy()
    events.clear()
    actual = _capture(source.authorize_query_source, draft, _columns())
    assert actual == expected
    assert events == expected_events
    if serialization_fails:
        assert events == ["serialize"]
    else:
        assert events[:2] == ["serialize", "fingerprint"]
        assert events.count("late_aggregate_find") == (1 if selection.startswith("LOWER") else 2)
