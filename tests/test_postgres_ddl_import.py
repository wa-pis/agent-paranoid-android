"""Fictional metadata-only DDL import and independent generation regressions."""

from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from test_data_agent.adapters._postgres_ddl import import_postgres_ddl
from test_data_agent.adapters._postgres_ddl_parse import DdlImportError, DdlLimits
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.generation import generate_dataset
from test_data_agent.rules.validation import validate_business_rules
from test_data_agent.validation import validate_dataset


EXAMPLE = Path("examples/postgres_ddl/schema.sql").read_bytes()


def mapped(data: bytes = EXAMPLE, **options: Any) -> Any:
    return import_postgres_ddl(data, row_count=options.pop("row_count", 20),
                               seed=options.pop("seed", 7),
                               budget=options.pop("budget", GenerationBudget()), **options)


def test_relational_example_is_deterministic_exact_and_independently_valid() -> None:
    first, second = mapped(), mapped()
    assert first.spec.model_dump() == second.spec.model_dump()
    assert first.field_count == 10
    assert first.spec.generation_settings.seed == 7
    assert first.spec.business_rules is not None
    assert len(first.spec.relationships) == 1
    assert first.spec.relationships[0].status == "declared"
    assert all(field.semantic_type is None for entity in first.spec.entities for field in entity.fields)
    rows = generate_dataset(first.spec, seed=7)
    assert rows == generate_dataset(second.spec, seed=7)
    assert validate_dataset(rows, first.spec).valid
    assert validate_business_rules(rows, first.spec.business_rules).valid
    items = rows["catalog_items"]
    assert all(type(row["unit_price"]) is Decimal for row in items)
    assert all(Decimal("0.01") <= row["unit_price"] <= Decimal("999.99") for row in items)
    assert len({row["item_id"] for row in items}) == 20
    assert {row["item_id"] for row in rows["purchases"]} <= {row["item_id"] for row in items}
    assert {"unknown_semantics", "synthetic_null_ratio_zero", "synthetic_text_length_1_32",
            "synthetic_temporal_range_2020_2025", "integer_key_seed_domain_checked"} <= set(first.assumptions)
    for table, field, value in (("catalog_items", "unit_price", Decimal("1000.00")),
                                ("purchases", "quantity", 0), ("purchases", "quantity", 13)):
        broken = deepcopy(rows)
        broken[table][0][field] = value
        assert not validate_business_rules(broken, first.spec.business_rules).valid
    broken = deepcopy(rows)
    broken["purchases"][0]["item_id"] = -1
    assert not validate_dataset(broken, first.spec).valid
    broken = deepcopy(rows)
    broken["catalog_items"][0]["item_id"] = broken["catalog_items"][1]["item_id"]
    assert not validate_dataset(broken, first.spec).valid


def test_named_table_constraints_and_forward_references() -> None:
    result = mapped(b'''CREATE TABLE child_rows (
        row_id BIGINT NOT NULL, owner_id BIGINT NOT NULL, units INT NOT NULL,
        CONSTRAINT child_pk PRIMARY KEY (row_id),
        CONSTRAINT child_fk FOREIGN KEY (owner_id) REFERENCES owner_rows(row_id),
        CONSTRAINT unit_bounds CHECK (units >= 2 AND units <= 4));
        CREATE TABLE owner_rows (row_id BIGINT CONSTRAINT owner_pk PRIMARY KEY UNIQUE);''')
    rows = generate_dataset(result.spec, seed=7)
    assert validate_dataset(rows, result.spec).valid
    assert validate_business_rules(rows, result.spec.business_rules).valid
    assert all(2 <= row["units"] <= 4 for row in rows["child_rows"])
    assert "child_pk" not in result.spec.model_dump_json()


@pytest.mark.parametrize("kind", ["SMALLINT", "INTEGER", "INT", "BIGINT", "REAL", "DOUBLE PRECISION",
                                   "NUMERIC(6,2)", "DECIMAL(4,4)", "VARCHAR(1)", "TEXT", "BOOLEAN",
                                   "DATE", "TIMESTAMP", "TIMESTAMP WITHOUT TIME ZONE"])
def test_supported_scalar_types_generate_valid_rows(kind: str) -> None:
    result = mapped(f"CREATE TABLE values_table (value_col {kind} NOT NULL);".encode())
    rows = generate_dataset(result.spec, seed=7)
    assert validate_dataset(rows, result.spec).valid
    if result.spec.business_rules is not None:
        assert validate_business_rules(rows, result.spec.business_rules).valid


@pytest.mark.parametrize("kind,checks", [("INTEGER", "value_col = -7"), ("DECIMAL(6,2)", "value_col >= -0.02 AND value_col <= -0.01"),
                                         ("REAL", "value_col = 0.125"), ("INTEGER", "value_col >= 2000 AND value_col <= 2001")])
def test_exact_inclusive_check_domains(kind: str, checks: str) -> None:
    result = mapped(f"CREATE TABLE values_table (value_col {kind} NOT NULL CHECK ({checks}));".encode())
    rows = generate_dataset(result.spec, seed=7)
    assert validate_business_rules(rows, result.spec.business_rules).valid


@pytest.mark.parametrize("data", [
    b"", b"\xff", b"SELECT 1;", b"DROP TABLE items;", b"CREATE TEMP TABLE items (id INT);",
    b"CREATE TABLE IF NOT EXISTS items (id INT PRIMARY KEY);", b'CREATE TABLE "items" (id INT PRIMARY KEY);',
    b"CREATE TABLE public.items (id INT PRIMARY KEY);", b"CREATE TABLE items (id INT PRIMARY KEY)",
    b"CREATE TABLE items ();", b"CREATE TABLE items (id INT PRIMARY KEY,);",
    b"CREATE TABLE items (id INT PRIMARY KEY); SELECT 1;", b"-- comment\nCREATE TABLE items (id INT PRIMARY KEY);",
    b"CREATE TABLE items (id INT PRIMARY KEY /* comment */);", b"CREATE TABLE select (id INT PRIMARY KEY);",
    b"CREATE TABLE items (id SERIAL PRIMARY KEY);", b"CREATE TABLE items (id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY);",
    b"CREATE TABLE items (id INT DEFAULT 1 NOT NULL);", b"CREATE TABLE items (id INT NULL);",
    b"CREATE TABLE items (id INT);", b"CREATE TABLE items (id INT NOT NULL UNIQUE);",
    b"CREATE TABLE items (id INT NOT NULL, UNIQUE (id));", b"CREATE TABLE items (id INT NOT NULL, x INT NOT NULL, PRIMARY KEY (id,x));",
    b"CREATE TABLE items (id TEXT PRIMARY KEY);", b"CREATE TABLE items (id DECIMAL(5,2) PRIMARY KEY);",
    b"CREATE TABLE items (id INT PRIMARY KEY CHECK (id >= 1));", b"CREATE TABLE items (id INT PRIMARY KEY, id INT NOT NULL);",
    b"CREATE TABLE items (id INT PRIMARY KEY, PRIMARY KEY(id));", b"CREATE TABLE items (id INT PRIMARY KEY); CREATE TABLE ITEMS (id INT PRIMARY KEY);",
    b"CREATE TABLE items (id INT PRIMARY KEY, UNIQUE (missing));", b"CREATE TABLE items (id INT NOT NULL, PRIMARY KEY (missing));",
    b"CREATE TABLE items (value_col DECIMAL NOT NULL);", b"CREATE TABLE items (value_col NUMERIC(2) NOT NULL);",
    b"CREATE TABLE items (value_col DECIMAL(39,2) NOT NULL);", b"CREATE TABLE items (value_col DECIMAL(2,3) NOT NULL);",
    b"CREATE TABLE items (value_col VARCHAR(0) NOT NULL);", b"CREATE TABLE items (value_col VARCHAR(257) NOT NULL);",
    b"CREATE TABLE items (value_col TIMESTAMP WITH TIME ZONE NOT NULL);", b"CREATE TABLE items (value_col TIMESTAMP(6) NOT NULL);",
    b"CREATE TABLE items (value_col JSONB NOT NULL);", b"CREATE TABLE items (value_col INT[] NOT NULL);",
    b"CREATE TABLE items (value_col INT NOT NULL CHECK (value_col > 0));", b"CREATE TABLE items (value_col INT NOT NULL CHECK (value_col != 0));",
    b"CREATE TABLE items (value_col INT NOT NULL CHECK (value_col >= 0 OR value_col <= 2));",
    b"CREATE TABLE items (value_col INT NOT NULL CHECK ((value_col >= 0)));",
    b"CREATE TABLE items (value_col INT NOT NULL CHECK (value_col >= other_col));",
    b"CREATE TABLE items (value_col INT NOT NULL CHECK (abs(value_col) <= 2));",
    b"CREATE TABLE items (value_col INT NOT NULL CHECK (value_col >= 2 AND value_col <= 1));",
    b"CREATE TABLE items (value_col INT NOT NULL CHECK (missing >= 2));",
    b"CREATE TABLE items (value_col TEXT NOT NULL CHECK (value_col >= 2));",
    b"CREATE TABLE items (value_col INT NOT NULL CHECK (value_col = 0.1));",
    b"CREATE TABLE items (value_col REAL NOT NULL CHECK (value_col = 0.0000001));",
    b"CREATE TABLE items (value_col DECIMAL(3,2) NOT NULL CHECK (value_col = 0.001));",
    b"CREATE TABLE items (value_col DECIMAL(3,2) NOT NULL CHECK (value_col >= 99));",
    b"CREATE TABLE items (value_col INT NOT NULL CHECK (value_col = 1e5));",
    b"CREATE TABLE items (value_col INT NOT NULL CHECK (value_col = 1000001));",
    b"CREATE TABLE items (value_col INT NOT NULL DEFAULT 'literal');",
    b"CREATE TABLE items (value_col INT NOT NULL); CREATE INDEX foo ON items(value_col);",
    b"CREATE TABLE items (value_col INT NOT NULL) INHERITS (other_table);",
    b"CREATE TABLE items (value_col INT NOT NULL, CONSTRAINT same CHECK (value_col >= 0), CONSTRAINT same CHECK (value_col <= 2));",
    b"CREATE TABLE items (id BIGINT PRIMARY KEY, other_id BIGINT NOT NULL REFERENCES items(id));",
    b"CREATE TABLE items (id BIGINT PRIMARY KEY, other_id BIGINT NOT NULL REFERENCES missing(id));",
    b"CREATE TABLE items (id BIGINT PRIMARY KEY); CREATE TABLE child_rows (id BIGINT PRIMARY KEY, owner_id INTEGER NOT NULL REFERENCES items(id));",
    b"CREATE TABLE items (id BIGINT PRIMARY KEY); CREATE TABLE child_rows (id BIGINT PRIMARY KEY REFERENCES items(id));",
    b"CREATE TABLE items (id BIGINT PRIMARY KEY); CREATE TABLE child_rows (owner_id BIGINT NOT NULL REFERENCES items(id) ON DELETE CASCADE);",
    b"CREATE TABLE items (id BIGINT PRIMARY KEY, other_id BIGINT NOT NULL REFERENCES child_rows(id)); CREATE TABLE child_rows (id BIGINT PRIMARY KEY, other_id BIGINT NOT NULL REFERENCES items(id));",
])
def test_unsupported_malformed_and_unrepresentable_input_has_no_candidate(data: bytes) -> None:
    with pytest.raises(DdlImportError) as caught:
        mapped(data)
    assert caught.value.__context__ is None
    assert caught.value.__cause__ is None
    assert str(caught.value).startswith("PostgreSQL DDL import refused:")


@pytest.mark.parametrize("name", ["password", "access_token", "ssn", "email"])
def test_sensitive_field_names_are_not_declassified(name: str) -> None:
    with pytest.raises(DdlImportError, match="safety_conflict"):
        mapped(f"CREATE TABLE items ({name} TEXT NOT NULL);".encode())


def test_key_domain_is_checked_before_candidate_but_remains_independently_enforced() -> None:
    data = b"CREATE TABLE items (id SMALLINT PRIMARY KEY);"
    with pytest.raises(DdlImportError, match="key_domain"):
        mapped(data)
    spec = mapped(data, seed=0).spec
    rows = generate_dataset(spec, seed=0)
    assert validate_business_rules(rows, spec.business_rules).valid
    rows["items"][0]["id"] = 32768
    assert not validate_business_rules(rows, spec.business_rules).valid


@pytest.mark.parametrize("options", [{"row_count": 0}, {"row_count": True}, {"seed": -1}, {"seed": True},
                                      {"seed": 2**63}, {"budget": object()}, {"limits": object()}])
def test_invalid_options_are_refused(options: dict[str, Any]) -> None:
    with pytest.raises(DdlImportError, match="invalid_options"):
        mapped(**options)


@pytest.mark.parametrize("limits,data,code", [
    (replace(DdlLimits(), max_bytes=1), b"  ", "byte_limit"),
    (replace(DdlLimits(), max_tokens=2), EXAMPLE, "token_limit"),
    (replace(DdlLimits(), max_name_chars=1), EXAMPLE, "name_limit"),
    (replace(DdlLimits(), max_number_chars=1), EXAMPLE, "number_limit"),
    (replace(DdlLimits(), max_tables=1), EXAMPLE, "table_limit"),
    (replace(DdlLimits(), max_columns=1), EXAMPLE, "column_limit"),
    (replace(DdlLimits(), max_comparisons=1), EXAMPLE, "comparison_limit"),
])
def test_each_fixed_ceiling_can_only_be_narrowed(limits: DdlLimits, data: bytes, code: str) -> None:
    with pytest.raises(DdlImportError, match=code):
        mapped(data, limits=limits)


@pytest.mark.parametrize("options", [{"max_bytes": 65537}, {"max_tokens": 8193}, {"max_columns": 0},
                                      {"max_tables": True}, {"max_name_chars": 65}])
def test_limit_expansion_is_refused(options: dict[str, Any]) -> None:
    with pytest.raises(DdlImportError, match="invalid_options"):
        DdlLimits(**options)


def test_expired_budget_is_value_free_and_detached() -> None:
    class Expired(GenerationBudget):
        def check(self, stage: str) -> None:
            raise GenerationLimitError("fictional-hidden-input")
    with pytest.raises(DdlImportError, match="deadline") as caught:
        mapped(budget=Expired())
    assert caught.value.__context__ is None
    assert "fictional-hidden-input" not in repr(caught.value)


@pytest.mark.parametrize("setting", ["TEST_DATA_AGENT_MAX_INPUT_FILE_BYTES", "TEST_DATA_AGENT_MAX_TOTAL_INPUT_BYTES",
                                     "TEST_DATA_AGENT_MAX_INPUT_COLUMNS", "TEST_DATA_AGENT_MAX_INPUT_CELL_CHARS",
                                     "TEST_DATA_AGENT_MAX_INPUT_CELLS"])
def test_inherited_limits_narrow_import(monkeypatch: pytest.MonkeyPatch, setting: str) -> None:
    monkeypatch.setenv(setting, "1")
    with pytest.raises(DdlImportError):
        mapped()


def test_mapping_has_no_sql_file_provider_or_generation_operations(monkeypatch: pytest.MonkeyPatch) -> None:
    import builtins
    import socket
    import sqlite3
    import subprocess
    import test_data_agent.generation as generation

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("metadata mapping attempted an external or row operation")
    monkeypatch.setattr(builtins, "open", forbidden)
    monkeypatch.setattr(Path, "open", forbidden)
    monkeypatch.setattr(socket.socket, "connect", forbidden)
    monkeypatch.setattr(sqlite3, "connect", forbidden)
    monkeypatch.setattr(subprocess, "run", forbidden)
    monkeypatch.setattr(generation, "generate_dataset", forbidden)
    result = mapped()
    assert result.field_count == 10


@pytest.mark.parametrize("stage", ["DDL tokenization", "DDL parsing", "DDL structure validation",
                                   "DDL relationship validation", "DDL field mapping", "DDL candidate validation"])
def test_original_deadline_retained_across_pure_stages(stage: str) -> None:
    class ExpiresAtStage(GenerationBudget):
        def check(self, current: str) -> None:
            if current == stage:
                raise GenerationLimitError("fictional-hidden-expiry")
    with pytest.raises(DdlImportError, match="deadline") as caught:
        mapped(budget=ExpiresAtStage())
    assert caught.value.__context__ is None


@pytest.mark.parametrize("data", [
    b"CREATE TABLE items (id INTEGER PRIMARY KEY);",
    b"CREATE TABLE items (value_col REAL NOT NULL CHECK (value_col = 0.000001));",
])
def test_existing_literal_safety_veto_is_preserved(data: bytes) -> None:
    with pytest.raises(DdlImportError, match="safety_conflict"):
        mapped(data)


@pytest.mark.parametrize("kind", ["VARCHAR(32)", "TEXT"])
def test_inherited_cell_length_restricts_synthetic_string_shapes(monkeypatch: pytest.MonkeyPatch, kind: str) -> None:
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_INPUT_CELL_CHARS", "16")
    with pytest.raises(DdlImportError, match="unsupported_type"):
        mapped(f"CREATE TABLE items (title {kind} NOT NULL);".encode())


def test_decimal_candidate_admission_does_not_certify_sampled_value_privacy() -> None:
    from test_data_agent.validation.reconciliation import GenerationValidationError

    candidate = mapped(
        b"CREATE TABLE fictional_values (amount_value DECIMAL(8,4) NOT NULL);",
        row_count=7, seed=0,
    )
    assert "decimal_generation_privacy_may_refuse" in candidate.assumptions
    assert candidate.spec.entity("fictional_values").field("amount_value").semantic_type is None
    with pytest.raises(GenerationValidationError, match="post-solve privacy validation"):
        generate_dataset(candidate.spec, seed=0)
