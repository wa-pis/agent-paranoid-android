from __future__ import annotations

import hashlib
import inspect
from collections import Counter
from datetime import date, datetime, timezone
from decimal import Decimal
from types import FunctionType
from typing import Any, Callable

import pytest

from test_data_agent.core.decimal_units import (
    ExactDecimalError,
    decimal_from_units,
    decimal_to_text,
    decimal_to_units,
)
from test_data_agent.core.distribution import DecimalRangeDistribution
from test_data_agent.core.field import FieldSpec, FieldType
from test_data_agent.io import writers


# Literal full function from f9244788c63ac688ebca6d5487ebb0fcb88aae50.
# Only its name differs; the integrity test binds its complete source below.
_OLD_FUNCTION_SHA256 = "f779d3b6a213e9415a1ba51c70a611e94484570874cdb66b1d62d14b7a072937"


# fmt: off
def _old_coerce_parquet_cell(value: Any, field: FieldSpec) -> Any:
    """Normalize one strict scalar before column-level Arrow encoding decisions."""
    if value is None and not field.nullable:
        raise ValueError("non-nullable Parquet field is null")
    if value is not None and field.data_type == FieldType.DATE:
        if isinstance(value, str):
            value = date.fromisoformat(value)
        elif not isinstance(value, date) or isinstance(value, datetime):
            raise TypeError("date field has incompatible value")
    elif value is not None and field.data_type == FieldType.DATETIME:
        if isinstance(value, str):
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        elif not isinstance(value, datetime):
            raise TypeError("timestamp field has incompatible value")
    elif value is not None and field.data_type == FieldType.INTEGER and type(value) is not int:
        raise TypeError("integer field has incompatible value")
    elif value is not None and field.data_type == FieldType.DECIMAL:
        distribution = field.typed_distribution
        if not isinstance(distribution, DecimalRangeDistribution) or type(value) not in {Decimal, str}:
            raise TypeError("decimal field has incompatible value")
        units = decimal_to_units(
            decimal_to_text(value) if isinstance(value, Decimal) else value,
            precision=distribution.precision, scale=distribution.scale,
        )
        if not (
            decimal_to_units(distribution.min, precision=distribution.precision, scale=distribution.scale)
            <= units <=
            decimal_to_units(distribution.max, precision=distribution.precision, scale=distribution.scale)
        ):
            raise ValueError("decimal field is outside declared range")
        value = decimal_from_units(
            units, precision=distribution.precision, scale=distribution.scale,
        )
    elif value is not None and field.data_type == FieldType.FLOAT and type(value) not in {int, float}:
        raise TypeError("float field has incompatible value")
    elif value is not None and field.data_type == FieldType.BOOLEAN and type(value) is not bool:
        raise TypeError("boolean field has incompatible value")
    elif value is not None and field.data_type == FieldType.STRING and not isinstance(value, str):
        raise TypeError("string field has incompatible value")
    return value

# fmt: on


class _DateSubclass(date):
    pass


class _DatetimeSubclass(datetime):
    pass


class _InjectedFailure(RuntimeError):
    pass


def _field(kind: FieldType, nullable: bool = False) -> FieldSpec:
    distribution = {}
    if kind == FieldType.DECIMAL:
        distribution = {
            "kind": "decimal_range", "min": "-4.50", "max": "4.50",
            "precision": 4, "scale": 2,
        }
    return FieldSpec(name="fictional_value", data_type=kind,
                     nullable=nullable, distribution=distribution)


def _representation(value: Any) -> Any:
    if isinstance(value, Decimal):
        return value.as_tuple()
    if isinstance(value, datetime):
        return value.isoformat(), value.fold
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, float):
        return value.hex()
    return value


def _exception_link(error: BaseException | None) -> Any:
    return None if error is None else (type(error), error.args)


def _capture(function: Callable[..., Any], value: Any, field: Any) -> tuple[Any, ...]:
    try:
        result = function(value, field)
    except Exception as error:
        return ("raise", type(error), error.args,
                _exception_link(error.__cause__), _exception_link(error.__context__),
                error.__suppress_context__)
    return "return", type(result), _representation(result), result is value


class _FieldSpy:
    def __init__(self, field: FieldSpec, event: Callable[[str, str], None]) -> None:
        self._field = field
        self._event = event

    def _read(self, name: str) -> Any:
        self._event("get", name)
        return getattr(self._field, name)

    @property
    def nullable(self) -> bool:
        return self._read("nullable")

    @property
    def data_type(self) -> FieldType:
        return self._read("data_type")

    @property
    def typed_distribution(self) -> Any:
        return self._read("typed_distribution")


def _temporal_facade(original: type, parser: Callable[..., Any]) -> type:
    class _TemporalMeta(type):
        def __instancecheck__(cls, instance: Any) -> bool:
            return isinstance(instance, original)

    class _Temporal(metaclass=_TemporalMeta):
        fromisoformat = staticmethod(parser)

    return _Temporal


def _traced(function: Callable[..., Any], value: Any, kind: FieldType,
            nullable: bool = False, failure: tuple[str, str, int] | None = None,
            ) -> tuple[tuple[Any, ...], list[tuple[str, str]]]:
    trace: list[tuple[str, str]] = []
    counts: Counter[tuple[str, str]] = Counter()

    def event(operation: str, name: str) -> None:
        key = operation, name
        trace.append(key)
        counts[key] += 1
        if failure == (operation, name, counts[key]):
            raise _InjectedFailure("fictional injected coercion failure")

    def record(name: str, original: Callable[..., Any]) -> Callable[..., Any]:
        def wrapped(*args: Any, **kwargs: Any) -> Any:
            event("convert", name)
            return original(*args, **kwargs)
        return wrapped

    namespace = dict(vars(writers))
    for name in ("decimal_to_text", "decimal_to_units", "decimal_from_units"):
        namespace[name] = record(name, namespace[name])
    namespace["date"] = _temporal_facade(
        date, record("date.fromisoformat", date.fromisoformat))
    namespace["datetime"] = _temporal_facade(
        datetime, record("datetime.fromisoformat", datetime.fromisoformat))
    bound = FunctionType(function.__code__, namespace, function.__name__)
    return _capture(bound, value, _FieldSpy(_field(kind, nullable), event)), trace


def test_literal_old_oracle_matches_pinned_source() -> None:
    source = inspect.getsource(_old_coerce_parquet_cell).replace(
        "def _old_coerce_parquet_cell(", "def _coerce_parquet_cell(", 1)
    normalized = source.rstrip("\n") + "\n"
    assert hashlib.sha256(normalized.encode()).hexdigest() == _OLD_FUNCTION_SHA256


@pytest.mark.parametrize("kind", list(FieldType), ids=lambda kind: kind.value)
@pytest.mark.parametrize("nullable", [False, True], ids=["required", "nullable"])
def test_null_cell_matches_literal_oracle(kind: FieldType, nullable: bool) -> None:
    old = _capture(_old_coerce_parquet_cell, None, _field(kind, nullable))
    current = _capture(writers._coerce_parquet_cell, None, _field(kind, nullable))
    assert current == old
    if nullable:
        assert current == ("return", type(None), None, True)
    else:
        assert current[:3] == (
            "raise", ValueError, ("non-nullable Parquet field is null",))
    old_trace = _traced(_old_coerce_parquet_cell, None, kind, nullable)
    current_trace = _traced(writers._coerce_parquet_cell, None, kind, nullable)
    assert current_trace == old_trace
    assert current_trace[1] == [("get", "nullable")]


@pytest.mark.parametrize(("kind", "value", "expected"), [
    pytest.param("integer", 0, 0, id="integer-zero"),
    pytest.param("integer", 2**80, 2**80, id="integer-wide"),
    pytest.param("float", 1, 1, id="float-native-integer"),
    pytest.param("float", 1.25, 1.25, id="float-native"),
    pytest.param("float", -0.0, -0.0, id="float-signed-zero"),
    pytest.param("boolean", True, True, id="boolean-true"),
    pytest.param("boolean", False, False, id="boolean-false"),
    pytest.param("string", "", "", id="string-empty"),
    pytest.param("string", "fictional label", "fictional label", id="string-native"),
    pytest.param("date", date(2024, 1, 2), date(2024, 1, 2), id="date-native"),
    pytest.param("date", "2024-01-02", date(2024, 1, 2), id="date-parse"),
    pytest.param("date", _DateSubclass(2024, 1, 2), _DateSubclass(2024, 1, 2),
                 id="date-subclass"),
    pytest.param("datetime", datetime(2024, 1, 2, fold=1),
                 datetime(2024, 1, 2, fold=1), id="datetime-native-fold"),
    pytest.param("datetime", "2024-01-02T03:04:05Z",
                 datetime(2024, 1, 2, 3, 4, 5, tzinfo=timezone.utc),
                 id="datetime-parse-z"),
    pytest.param("datetime", "2024-01-02T03:04:05+03:00",
                 datetime.fromisoformat("2024-01-02T03:04:05+03:00"),
                 id="datetime-parse-offset"),
    pytest.param("datetime", _DatetimeSubclass(2024, 1, 2, fold=1),
                 _DatetimeSubclass(2024, 1, 2, fold=1), id="datetime-subclass"),
    pytest.param("decimal", Decimal("1.20"), Decimal("1.20"), id="decimal-native"),
    pytest.param("decimal", "1.20", Decimal("1.20"), id="decimal-text"),
    pytest.param("decimal", "-4.50", Decimal("-4.50"), id="decimal-minimum"),
    pytest.param("decimal", "4.50", Decimal("4.50"), id="decimal-maximum"),
    pytest.param("decimal", Decimal("1E+0"), Decimal("1.00"),
                 id="decimal-exponent-native"),
    pytest.param("decimal", Decimal("-0.00"), Decimal("0.00"),
                 id="decimal-signed-zero"),
])
def test_successful_cell_matches_literal_oracle(kind: str, value: Any,
                                               expected: Any) -> None:
    field_type = FieldType(kind)
    old = _capture(_old_coerce_parquet_cell, value, _field(field_type))
    current = _capture(writers._coerce_parquet_cell, value, _field(field_type))
    assert current == old
    assert current[:3] == ("return", type(expected), _representation(expected))
    old_trace = _traced(_old_coerce_parquet_cell, value, field_type)
    current_trace = _traced(writers._coerce_parquet_cell, value, field_type)
    assert current_trace == old_trace
    assert current_trace[0] == current
    assert ("get", "nullable") not in current_trace[1]


@pytest.mark.parametrize(("kind", "value", "error", "message"), [
    pytest.param("integer", True, TypeError, "integer field has incompatible value",
                 id="integer-rejects-bool"),
    pytest.param("integer", "7", TypeError, "integer field has incompatible value",
                 id="integer-rejects-text"),
    pytest.param("float", True, TypeError, "float field has incompatible value",
                 id="float-rejects-bool"),
    pytest.param("float", "1.25", TypeError, "float field has incompatible value",
                 id="float-rejects-text"),
    pytest.param("boolean", 1, TypeError, "boolean field has incompatible value",
                 id="boolean-rejects-integer"),
    pytest.param("boolean", "true", TypeError, "boolean field has incompatible value",
                 id="boolean-rejects-text"),
    pytest.param("string", 7, TypeError, "string field has incompatible value",
                 id="string-rejects-integer"),
    pytest.param("date", datetime(2024, 1, 2), TypeError,
                 "date field has incompatible value", id="date-rejects-datetime"),
    pytest.param("date", _DatetimeSubclass(2024, 1, 2), TypeError,
                 "date field has incompatible value", id="date-rejects-datetime-subclass"),
    pytest.param("date", 7, TypeError, "date field has incompatible value",
                 id="date-rejects-integer"),
    pytest.param("date", "fictional-date", ValueError,
                 "Invalid isoformat string: 'fictional-date'", id="date-parse-failure"),
    pytest.param("datetime", date(2024, 1, 2), TypeError,
                 "timestamp field has incompatible value", id="datetime-rejects-date"),
    pytest.param("datetime", 7, TypeError, "timestamp field has incompatible value",
                 id="datetime-rejects-integer"),
    pytest.param("datetime", "fictional-time", ValueError,
                 "Invalid isoformat string: 'fictional-time'", id="datetime-parse-failure"),
    pytest.param("decimal", 1.2, TypeError, "decimal field has incompatible value",
                 id="decimal-rejects-float"),
    pytest.param("decimal", True, TypeError, "decimal field has incompatible value",
                 id="decimal-rejects-bool"),
    pytest.param("decimal", "fictional-decimal", ExactDecimalError,
                 "invalid decimal value", id="decimal-rejects-invalid-text"),
    pytest.param("decimal", "1.234", ExactDecimalError, "invalid decimal value",
                 id="decimal-rejects-excess-scale"),
    pytest.param("decimal", "100.00", ExactDecimalError, "invalid decimal value",
                 id="decimal-rejects-precision-overflow"),
    pytest.param("decimal", "1E1", ExactDecimalError, "invalid decimal value",
                 id="decimal-rejects-exponent-text"),
    pytest.param("decimal", Decimal("NaN"), ExactDecimalError,
                 "invalid decimal value", id="decimal-rejects-nonfinite"),
    pytest.param("decimal", "4.51", ValueError, "decimal field is outside declared range",
                 id="decimal-rejects-above-range"),
    pytest.param("decimal", "-4.51", ValueError, "decimal field is outside declared range",
                 id="decimal-rejects-below-range"),
])
def test_rejected_cell_matches_literal_oracle(kind: str, value: Any,
                                             error: type[Exception], message: str) -> None:
    field_type = FieldType(kind)
    old = _capture(_old_coerce_parquet_cell, value, _field(field_type))
    current = _capture(writers._coerce_parquet_cell, value, _field(field_type))
    assert current == old
    assert current[:3] == ("raise", error, (message,))
    old_trace = _traced(_old_coerce_parquet_cell, value, field_type)
    current_trace = _traced(writers._coerce_parquet_cell, value, field_type)
    assert current_trace == old_trace
    assert current_trace[0] == current
    assert ("get", "nullable") not in current_trace[1]


@pytest.mark.parametrize(("kind", "value", "nullable", "failure"), [
    pytest.param("string", None, True, ("get", "nullable", 1), id="nullable-getter"),
    *[pytest.param("string", "fictional label", False, ("get", "data_type", index),
                   id=f"data-type-getter-{index}") for index in range(1, 8)],
    pytest.param("decimal", Decimal("1.20"), False, ("get", "typed_distribution", 1),
                 id="distribution-getter"),
    pytest.param("date", "2024-01-02", False, ("convert", "date.fromisoformat", 1),
                 id="date-conversion"),
    pytest.param("datetime", "2024-01-02T03:04:05Z", False,
                 ("convert", "datetime.fromisoformat", 1), id="datetime-conversion"),
    pytest.param("decimal", Decimal("1.20"), False, ("convert", "decimal_to_text", 1),
                 id="decimal-text-conversion"),
    *[pytest.param("decimal", Decimal("1.20"), False,
                   ("convert", "decimal_to_units", index),
                   id=f"decimal-units-conversion-{index}") for index in range(1, 4)],
    pytest.param("decimal", Decimal("1.20"), False,
                 ("convert", "decimal_from_units", 1), id="decimal-result-conversion"),
])
def test_injected_failure_preserves_first_error_and_trace(
    kind: str, value: Any, nullable: bool, failure: tuple[str, str, int],
) -> None:
    field_type = FieldType(kind)
    old = _traced(_old_coerce_parquet_cell, value, field_type, nullable, failure)
    current = _traced(writers._coerce_parquet_cell, value, field_type, nullable, failure)
    assert current == old
    outcome, trace = current
    assert outcome[:3] == (
        "raise", _InjectedFailure, ("fictional injected coercion failure",))
    assert trace[-1] == failure[:2]
    assert trace.count(failure[:2]) == failure[2]


def test_decimal_access_and_conversion_trace_is_complete() -> None:
    value = Decimal("1.20")
    old = _traced(_old_coerce_parquet_cell, value, FieldType.DECIMAL)
    current = _traced(writers._coerce_parquet_cell, value, FieldType.DECIMAL)
    assert current == old
    assert current[1] == [
        ("get", "data_type"),
        ("get", "data_type"),
        ("get", "data_type"),
        ("get", "data_type"),
        ("get", "typed_distribution"),
        ("convert", "decimal_to_text"),
        ("convert", "decimal_to_units"),
        ("convert", "decimal_to_units"),
        ("convert", "decimal_to_units"),
        ("convert", "decimal_from_units"),
    ]
