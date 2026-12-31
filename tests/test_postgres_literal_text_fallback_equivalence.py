"""Fictional differential coverage against the complete exactAE scalar renderer."""
from __future__ import annotations

import copy
import hashlib
import inspect
from collections.abc import Callable
from datetime import date, datetime, timezone
from decimal import Decimal
from typing import Any

import pytest

from test_data_agent import postgres_sql_export as sql
from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.entity import EntitySpec
from test_data_agent.core.field import FieldSpec, FieldType
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError


# Complete function from AEae7222, not a reconstruction of the new helper.
_OLD_POSTGRES_LITERAL_SOURCE = r'''def postgres_literal(
    value: Any, field_type: FieldType, *, precision: int | None = None,
    scale: int | None = None,
) -> str:
    if value is None:
        return "NULL"
    if field_type == FieldType.INTEGER:
        parsed = (
            value
            if type(value) is int
            else parse_int(value)
            if isinstance(value, str)
            else None
        )
        if parsed is None:
            raise PostgresSqlExportError("PostgreSQL integer value is invalid")
        return str(parsed)
    if field_type == FieldType.FLOAT:
        parsed_float = (
            float(value)
            if type(value) in {int, float}
            else parse_float(value)
            if isinstance(value, str)
            else None
        )
        if parsed_float is None or not math.isfinite(parsed_float):
            raise PostgresSqlExportError("PostgreSQL float value is invalid")
        return repr(parsed_float)
    if field_type == FieldType.DECIMAL:
        if type(value) not in {Decimal, str} or precision is None or scale is None:
            raise PostgresSqlExportError("PostgreSQL decimal value is invalid")
        try:
            text = decimal_to_text(value) if isinstance(value, Decimal) else value
            decimal_to_units(text, precision=precision, scale=scale)
        except ExactDecimalError:
            raise PostgresSqlExportError("PostgreSQL decimal value is invalid") from None
        return text
    if field_type == FieldType.BOOLEAN:
        parsed_bool = (
            value
            if type(value) is bool
            else parse_bool(value)
            if isinstance(value, str)
            else None
        )
        if parsed_bool is None:
            raise PostgresSqlExportError("PostgreSQL boolean value is invalid")
        return "TRUE" if parsed_bool else "FALSE"
    if field_type == FieldType.DATE:
        parsed_date = (
            value
            if type(value) is date
            else parse_date_value(value)
            if isinstance(value, str)
            else None
        )
        if parsed_date is None:
            raise PostgresSqlExportError("PostgreSQL date value is invalid")
        return f"DATE '{parsed_date.isoformat()}'"
    if field_type == FieldType.DATETIME:
        parsed_datetime = (
            value
            if isinstance(value, datetime)
            else parse_datetime_value(value)
            if isinstance(value, str)
            else None
        )
        if parsed_datetime is None:
            raise PostgresSqlExportError("PostgreSQL datetime value is invalid")
        text = parsed_datetime.isoformat(sep=" ")
        return f"TIMESTAMPTZ '{text}'"
    if field_type == FieldType.STRING and isinstance(value, str):
        if "\x00" in value:
            raise PostgresSqlExportError("PostgreSQL string value is unsupported")
        return f"'{value.replace(chr(39), chr(39) * 2)}'"
    raise PostgresSqlExportError("PostgreSQL scalar value is unsupported")
'''
_OLD_POSTGRES_LITERAL_SHA256 = "f23ed81306f17f5eb618f054b8fa6fbfef103a42ce16921f4d83adc7052febc0"


def _oracle() -> Callable[..., str]:
    namespace = dict(vars(sql))
    code = compile("from __future__ import annotations\n" + _OLD_POSTGRES_LITERAL_SOURCE,
                   "<exactAE postgres_literal>", "exec", dont_inherit=True)
    exec(code, namespace)
    return namespace["postgres_literal"]


def _exception_shape(exc: BaseException | None) -> Any:
    if exc is None:
        return None
    return (type(exc), exc.args, exc.__suppress_context__,
            _exception_shape(exc.__cause__), _exception_shape(exc.__context__))


def _outcome(function: Callable[..., str], value: Any, field: FieldType, **options: Any) -> Any:
    try:
        return "return", function(value, field, **options)
    except BaseException as exc:
        return "raise", _exception_shape(exc)


class _Text(str):
    pass


class _Integer(int):
    pass


class _Float(float):
    pass


class _Date(date):
    pass


class _Datetime(datetime):
    pass


def test_frozen_whole_function_and_public_signature() -> None:
    assert hashlib.sha256(_OLD_POSTGRES_LITERAL_SOURCE.encode()).hexdigest() == _OLD_POSTGRES_LITERAL_SHA256
    assert "_parse_text_scalar" not in _OLD_POSTGRES_LITERAL_SOURCE
    assert inspect.signature(sql.postgres_literal) == inspect.signature(_oracle())


@pytest.mark.parametrize(('value', 'field', 'options'), [
    (None, FieldType.INTEGER, {}),
    (True, FieldType.INTEGER, {}),
    (_Integer(7), FieldType.INTEGER, {}),
    (_Text(' 42 '), FieldType.INTEGER, {}),
    ('invalid-integer', FieldType.INTEGER, {}),
    (10**400, FieldType.FLOAT, {}),
    (float('nan'), FieldType.FLOAT, {}),
    ('inf', FieldType.FLOAT, {}),
    (_Float(1.5), FieldType.FLOAT, {}),
    (Decimal('1.5'), FieldType.FLOAT, {}),
    (1, FieldType.BOOLEAN, {}),
    ('false', FieldType.BOOLEAN, {}),
    ('invalid-boolean', FieldType.BOOLEAN, {}),
    (_Date(2024, 2, 29), FieldType.DATE, {}),
    (datetime(2024, 2, 29), FieldType.DATE, {}),
    ('2024-02-29', FieldType.DATE, {}),
    ('2024-02-30', FieldType.DATE, {}),
    (_Datetime(2024, 2, 29, 12, 30), FieldType.DATETIME, {}),
    ('2024-02-29T12:30:00+00:00', FieldType.DATETIME, {}),
    (date(2024, 2, 29), FieldType.DATETIME, {}),
    (Decimal('1.25'), FieldType.DECIMAL, {'precision': 4, 'scale': 2}),
    ('1.25', FieldType.DECIMAL, {'precision': 4, 'scale': 2}),
    (Decimal('1.25'), FieldType.DECIMAL, {}),
    ('1.25);SELECT 1;--', FieldType.DECIMAL, {'precision': 4, 'scale': 2}),
    ("fictional O'Reilly", FieldType.STRING, {}),
    ('fictional\x00text', FieldType.STRING, {}),
    (b'fictional', FieldType.STRING, {}),
])
def test_scalar_outcomes_and_exception_chains_match_whole_oracle(
    value: Any, field: FieldType, options: dict[str, Any],
) -> None:
    assert _outcome(sql.postgres_literal, value, field, **options) == _outcome(
        _oracle(), value, field, **options)


@pytest.mark.parametrize(('value', 'field', 'expected'), [
    (0, FieldType.INTEGER, '0'),
    (7, FieldType.FLOAT, '7.0'),
    (False, FieldType.BOOLEAN, 'FALSE'),
    (date(2024, 2, 29), FieldType.DATE, "DATE '2024-02-29'"),
    (datetime(2024, 2, 29, tzinfo=timezone.utc), FieldType.DATETIME,
     "TIMESTAMPTZ '2024-02-29 00:00:00+00:00'"),
    (None, FieldType.FLOAT, 'NULL'),
    ('safe', FieldType.STRING, "'safe'"),
])
def test_native_fast_paths_never_enter_text_helper(
    monkeypatch: pytest.MonkeyPatch, value: Any, field: FieldType, expected: str,
) -> None:
    def forbidden(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError('native path entered text admission')

    monkeypatch.setattr(sql, '_parse_text_scalar', forbidden)
    assert sql.postgres_literal(value, field) == expected


_PARSER_CASES = [
    (FieldType.INTEGER, 'parse_int', '42', 42),
    (FieldType.FLOAT, 'parse_float', '1.5', 1.5),
    (FieldType.BOOLEAN, 'parse_bool', 'false', False),
    (FieldType.DATE, 'parse_date_value', '2024-02-29', date(2024, 2, 29)),
    (FieldType.DATETIME, 'parse_datetime_value', '2024-02-29T12:30:00',
     datetime(2024, 2, 29, 12, 30)),
]


@pytest.mark.parametrize(('field', 'parser_name', 'text', 'native'), _PARSER_CASES)
@pytest.mark.parametrize('kind', ['text', 'subclass', 'unsupported', 'native'])
def test_only_selected_text_parser_runs_once_at_the_original_boundary(
    monkeypatch: pytest.MonkeyPatch, field: FieldType, parser_name: str,
    text: str, native: Any, kind: str,
) -> None:
    calls: list[tuple[str, Any]] = []
    original = getattr(sql, parser_name)

    def parse(value: str) -> Any:
        calls.append((parser_name, value))
        return original(value)

    monkeypatch.setattr(sql, parser_name, parse)
    value = {'text': text, 'subclass': _Text(text), 'unsupported': object(), 'native': native}[kind]
    expected = _outcome(_oracle(), value, field)
    expected_calls = calls.copy()
    calls.clear()
    assert _outcome(sql.postgres_literal, value, field) == expected
    assert calls == expected_calls == ([(parser_name, value)] if kind in {'text', 'subclass'} else [])


@pytest.mark.parametrize(('field', 'parser_name', 'text', 'native'), _PARSER_CASES)
@pytest.mark.parametrize('suppress', [False, True])
def test_parser_failure_cause_context_and_suppression_propagate_unchanged(
    monkeypatch: pytest.MonkeyPatch, field: FieldType, parser_name: str,
    text: str, native: Any, suppress: bool,
) -> None:
    calls: list[str] = []

    def fail(value: str) -> Any:
        calls.append(value)
        try:
            raise LookupError('fictional inner parser failure')
        except LookupError as inner:
            if suppress:
                raise RuntimeError('fictional parser failure') from None
            raise RuntimeError('fictional parser failure') from inner

    monkeypatch.setattr(sql, parser_name, fail)
    expected = _outcome(_oracle(), text, field)
    calls.clear()
    assert _outcome(sql.postgres_literal, text, field) == expected
    assert calls == [text]
    calls.clear()
    assert _outcome(sql.postgres_literal, native, field) == _outcome(_oracle(), native, field)
    assert calls == []


class _TraceBudget(GenerationBudget):
    def __init__(self, fail_stage: str | None) -> None:
        super().__init__(max_seconds=5., clock=lambda: 0.)
        self.events: list[tuple[str, Any]] = []
        self.fail_stage = fail_stage

    def check(self, stage: str) -> None:
        self.events.append(('check', stage))
        if stage == self.fail_stage:
            raise GenerationLimitError('fictional budget refusal')
        super().check(stage)


def _render_outcome(
    monkeypatch: pytest.MonkeyPatch, literal: Callable[..., str], spec: DatasetSpec,
    rows: dict[str, list[dict[str, Any]]], fail_stage: str | None,
) -> tuple[Any, list[tuple[str, Any]]]:
    budget = _TraceBudget(fail_stage)

    def traced(*args: Any, **kwargs: Any) -> str:
        budget.events.append(('literal', args[1]))
        return literal(*args, **kwargs)

    with monkeypatch.context() as context:
        context.setattr(sql, 'postgres_literal', traced)
        try:
            outcome: Any = ('return', sql.render_postgres_sql(spec, rows, budget=budget))
        except BaseException as exc:
            outcome = ('raise', _exception_shape(exc))
    return outcome, budget.events


@pytest.mark.parametrize('fail_stage', [None, 'PostgreSQL SQL entity render'])
def test_fictional_render_bytes_input_identity_and_budget_order(
    monkeypatch: pytest.MonkeyPatch, fail_stage: str | None,
) -> None:
    spec = DatasetSpec(entities=[EntitySpec(name='widgets', row_count=2, fields=[
        FieldSpec(name='quantity', data_type=FieldType.INTEGER),
        FieldSpec(name='weight', data_type=FieldType.FLOAT),
        FieldSpec(name='enabled', data_type=FieldType.BOOLEAN),
        FieldSpec(name='day', data_type=FieldType.DATE),
        FieldSpec(name='instant', data_type=FieldType.DATETIME),
        FieldSpec(name='note', data_type=FieldType.STRING),
    ])])
    native = {'quantity': 7, 'weight': 1.5, 'enabled': False, 'day': date(2024, 2, 29),
              'instant': datetime(2024, 2, 29, tzinfo=timezone.utc), 'note': "fictional widget's"}
    text = {'quantity': '7', 'weight': '1.5', 'enabled': 'false', 'day': '2024-02-29',
            'instant': '2024-02-29T00:00:00+00:00', 'note': "fictional widget's"}
    rows = {'widgets': [native, text]}
    before_rows, before_spec = copy.deepcopy(rows), spec.model_dump_json()
    actual = _render_outcome(monkeypatch, sql.postgres_literal, spec, rows, fail_stage)
    expected = _render_outcome(monkeypatch, _oracle(), spec, rows, fail_stage)
    assert actual == expected
    assert rows == before_rows and spec.model_dump_json() == before_spec
    if fail_stage is None:
        assert actual[0][0] == 'return'
        assert actual[0][1].startswith('BEGIN;\n')
        assert "'fictional widget''s'" in actual[0][1]
        assert sum(kind == 'literal' for kind, _ in actual[1]) == 12
    else:
        assert actual[0][0] == 'raise' and actual[0][1][0] is GenerationLimitError
        assert not any(kind == 'literal' for kind, _ in actual[1])
