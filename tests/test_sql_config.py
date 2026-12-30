from __future__ import annotations

import os
from collections.abc import Callable

import pytest

from test_data_agent.core.sql_config import SqlConfigParser
from test_data_agent.postgres_config import PostgresConfig, PostgresConfigurationError
from test_data_agent.trino_config import TrinoConfig, TrinoConfigurationError, parse_env_bool


@pytest.fixture(autouse=True)
def configured_sql_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in tuple(os.environ):
        if name.startswith(("POSTGRES_", "TRINO_")):
            monkeypatch.delenv(name)
    monkeypatch.setenv("POSTGRES_ALLOWED_SCHEMAS", "public")
    monkeypatch.setenv("POSTGRES_ALLOWED_TABLES", "public.items")
    monkeypatch.setenv("POSTGRES_ALLOWED_COLUMNS", "public.items.id")
    monkeypatch.setenv("TRINO_ALLOWED_CATALOGS", "warehouse")
    monkeypatch.setenv("TRINO_ALLOWED_SCHEMAS", "public")


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (None, False), ("1", True), (" TRUE ", True), ("Yes", True), ("on", True),
        ("0", False), (" FALSE ", False), ("No", False), ("off", False),
    ],
)
def test_boolean_opt_ins_keep_the_same_contract_in_both_adapters(
    monkeypatch: pytest.MonkeyPatch, raw: str | None, expected: bool,
) -> None:
    if raw is not None:
        monkeypatch.setenv("POSTGRES_ALLOW_INSECURE", raw)
        monkeypatch.setenv("TRINO_ALLOW_INSECURE_HTTP", raw)
    assert PostgresConfig.from_env().allow_insecure is expected
    assert TrinoConfig.from_env().allow_insecure_http is expected
    assert parse_env_bool("TRINO_ALLOW_INSECURE_HTTP") is expected


@pytest.mark.parametrize("raw", ["", " ", "enabled", "2", "true\nfalse"])
@pytest.mark.parametrize(
    ("name", "load", "error"),
    [
        ("POSTGRES_ALLOW_INSECURE", PostgresConfig.from_env, PostgresConfigurationError),
        ("TRINO_ALLOW_INSECURE_HTTP", TrinoConfig.from_env, TrinoConfigurationError),
    ],
)
def test_invalid_boolean_opt_ins_keep_adapter_errors_without_values(
    monkeypatch: pytest.MonkeyPatch, raw: str, name: str,
    load: Callable[[], PostgresConfig | TrinoConfig], error: type[ValueError],
) -> None:
    monkeypatch.setenv(name, raw)
    with pytest.raises(error) as captured:
        load()
    assert str(captured.value) == f"{name} must be a boolean"
    assert captured.value.__cause__ is None
    assert captured.value.__context__ is None


@pytest.mark.parametrize(
    ("prefix", "jdbc", "load"),
    [
        ("POSTGRES", "jdbc:postgresql://example.test/postgres", PostgresConfig.from_env),
        ("TRINO", "jdbc:trino://example.test", TrinoConfig.from_env),
    ],
)
def test_explicit_host_casefolds_for_jdbc_comparison_without_changing_output(
    monkeypatch: pytest.MonkeyPatch, prefix: str, jdbc: str,
    load: Callable[[], PostgresConfig | TrinoConfig],
) -> None:
    monkeypatch.setenv(f"{prefix}_JDBC_URL", jdbc)
    monkeypatch.setenv(f"{prefix}_HOST", "  EXAMPLE.TEST  ")
    assert load().host == "EXAMPLE.TEST"


@pytest.mark.parametrize(
    ("raw", "jdbc", "default", "expected"),
    [
        (None, None, "fallback", "fallback"),
        (None, None, None, None),
        (None, " Bound Value ", "fallback", " Bound Value "),
        (" explicit ", None, None, "explicit"),
        (" value ", "value", "fallback", "value"),
        (" ", None, "fallback", ""),
    ],
)
def test_pure_text_resolution_keeps_absence_and_blank_values_distinct(
    raw: str | None, jdbc: str | None, default: str | None, expected: str | None,
) -> None:
    parser = SqlConfigParser(PostgresConfigurationError, "POSTGRES_JDBC_URL")
    assert parser.resolve_text(raw, jdbc, default) == expected


def test_text_normalization_applies_only_to_explicit_component_values() -> None:
    parser = SqlConfigParser(TrinoConfigurationError, "TRINO_JDBC_URL")
    normalized: list[str] = []

    def normalize(value: str) -> str:
        normalized.append(value)
        return value.lower()

    assert parser.resolve_text(None, "HTTPS", "HTTP", normalize=normalize) == "HTTPS"
    assert parser.resolve_text(None, None, "HTTP", normalize=normalize) == "HTTP"
    assert normalized == []
    assert parser.resolve_text(" HTTPS ", "https", "HTTP", normalize=normalize) == "https"
    assert normalized == ["HTTPS"]


@pytest.mark.parametrize("error", [PostgresConfigurationError, TrinoConfigurationError])
def test_text_conflict_uses_the_bound_error_without_component_values(
    error: type[ValueError],
) -> None:
    parser = SqlConfigParser(error, "SQL_JDBC_URL")
    with pytest.raises(error) as captured:
        parser.resolve_text("explicit.example.test", "jdbc.example.test", None)
    assert str(captured.value) == "SQL_JDBC_URL conflicts with explicit component configuration"
    assert captured.value.__cause__ is None
    assert captured.value.__context__ is None
