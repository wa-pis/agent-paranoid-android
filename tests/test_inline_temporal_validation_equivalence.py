"""Fictional differential coverage against the complete pinned scalar validator."""

from copy import deepcopy
from datetime import date, datetime
from decimal import Decimal
from hashlib import sha256
from types import FunctionType

import pytest
from pydantic import BaseModel

from test_data_agent.core import transformation_mapping as mapping
from test_data_agent.core.field import FieldType


# Complete 71-line function from f99231876089c4b24c5e58fefb0546b99d16731e.
# Runtime tests use this literal, never a checkout or Git subprocess.
_OLD_SOURCE_SHA256 = 'ad3627a1892837b86e86386d9aceeddfbcfeb905876b362fbcf513c9368984cf'
_OLD_SOURCE = '''def validate_inline_scalar_mapping(
    payload: object, *, data_types: tuple[FieldType, ...], nullable: tuple[bool, ...],
    decimal_shapes: tuple[tuple[int, int] | None, ...] | None = None,
) -> InlineMapping:
    """Validate primitives and canonical ISO dates, without coercion."""
    declaration = validate_inline_mapping_shape(payload, key_width=len(data_types))
    if FieldType.DECIMAL in data_types or decimal_shapes is not None:
        try:
            shapes = decimal_shapes or tuple(None for _ in data_types)
            if len(shapes) != len(data_types):
                raise ValueError
            for kind, shape in zip(data_types, shapes, strict=True):
                if (kind == FieldType.DECIMAL) != (shape is not None):
                    raise ValueError
                if shape is not None:
                    precision, scale = shape
                    decimal_from_units(0, precision=precision, scale=scale)
            entries = []
            for entry in declaration.entries:
                converted: dict[str, list[object]] = {}
                for side, values in (("original", entry.original), ("replacement", entry.replacement)):
                    converted[side] = []
                    for value, kind, shape in zip(values, data_types, shapes, strict=True):
                        if shape is not None and value is not None:
                            if not isinstance(value, str):
                                raise ValueError
                            precision, scale = shape
                            units = decimal_to_units(value, precision=precision, scale=scale)
                            value = format(decimal_from_units(units, precision=precision, scale=scale), "f")
                        converted[side].append(value)
                entries.append(converted)
            return validate_inline_scalar_mapping({"kind": "inline", "entries": entries},
                data_types=tuple(FieldType.STRING if kind == FieldType.DECIMAL else kind for kind in data_types),
                nullable=nullable)
        except (ValueError, TypeError):
            pass
        raise_detached(MappingDeclarationError("invalid typed inline mapping"))
    scalar_types = {FieldType.STRING: str, FieldType.INTEGER: int,
                    FieldType.FLOAT: float, FieldType.BOOLEAN: bool,
                    FieldType.DATE: str, FieldType.DATETIME: str}
    valid = len(nullable) == len(data_types) and all(type(flag) is bool for flag in nullable)
    valid = valid and all(type(kind) is FieldType and kind in scalar_types for kind in data_types)
    if valid:
        for entry in declaration.entries:
            for values in (entry.original, entry.replacement):
                for value, kind, allows_null in zip(values, data_types, nullable, strict=True):
                    if (value is None and not allows_null) or (
                        value is not None and type(value) is not scalar_types[kind]
                    ):
                        valid = False
                    if value is not None and kind == FieldType.DATE:
                        try:
                            if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
                                valid = False
                        except ValueError:
                            valid = False
                    if value is not None and kind == FieldType.DATETIME:
                        if not isinstance(value, str):
                            valid = False
                        else:
                            try:
                                canonical = datetime.fromisoformat(value).isoformat()
                                if value.endswith("Z") and canonical.endswith("+00:00"):
                                    canonical = canonical[:-6] + "Z"
                                if canonical != value:
                                    valid = False
                            except ValueError:
                                valid = False
    if valid:
        return declaration
    raise_detached(MappingDeclarationError("invalid typed inline mapping"))
'''

_OLD_GLOBALS = dict(vars(mapping))
exec(compile(_OLD_SOURCE, "<pinned-inline-scalar-validator>", "exec"), _OLD_GLOBALS)
_OLD_VALIDATE = _OLD_GLOBALS["validate_inline_scalar_mapping"]


def _snapshot(value):
    """Retain primitive types, signed zero, container order and model identity."""
    if isinstance(value, BaseModel):
        return type(value), _snapshot(value.model_dump(mode="python"))
    if isinstance(value, dict):
        return type(value), tuple((_snapshot(key), _snapshot(item)) for key, item in value.items())
    if isinstance(value, (tuple, list)):
        return type(value), tuple(map(_snapshot, value))
    if isinstance(value, float):
        return type(value), value.hex()
    return type(value), value


def _exception(error):
    if error is None:
        return None
    return (type(error), _snapshot(error.args), _exception(error.__cause__),
            _exception(error.__context__), error.__suppress_context__)


def _observe(function, payload, kwargs):
    try:
        return "ok", _snapshot(function(payload, **kwargs))
    except Exception as error:
        return "error", _exception(error)


def _paired(payload, *, functions=None, **kwargs):
    functions = functions or (_OLD_VALIDATE, mapping.validate_inline_scalar_mapping)
    results = []
    for function in functions:
        candidate_payload, candidate_kwargs = deepcopy((payload, kwargs))
        before = _snapshot((candidate_payload, candidate_kwargs))
        try:
            raise ArithmeticError("fictional ambient boundary")
        except ArithmeticError:
            results.append(_observe(function, candidate_payload, candidate_kwargs))
        assert _snapshot((candidate_payload, candidate_kwargs)) == before
    assert results[0] == results[1]
    return results[1]


def _payload(original, replacement=None):
    return {"kind": "inline", "entries": [{
        "original": original, "replacement": original if replacement is None else replacement,
    }]}


def _assert_typed_error(result, message="invalid typed inline mapping"):
    assert result == ("error", (mapping.MappingDeclarationError,
        (tuple, ((str, message),)), None, None, False))


def test_literal_oracle_is_complete_source_bound_and_self_recursive():
    assert len(_OLD_SOURCE.splitlines()) == 71
    assert sha256(_OLD_SOURCE.encode()).hexdigest() == _OLD_SOURCE_SHA256
    assert _OLD_VALIDATE.__globals__["validate_inline_scalar_mapping"] is _OLD_VALIDATE
    assert _OLD_VALIDATE.__globals__["MappingDeclarationError"] is mapping.MappingDeclarationError
    assert _OLD_VALIDATE.__globals__["InlineMapping"] is mapping.InlineMapping


_SCALARS = [None, False, True, 0, 1, -1, 0.0, -0.0, 1.5, "", "1", "fictional_δ",
            "2024-02-29", "2025-01-02T03:04:05Z"]
_KINDS = [FieldType.STRING, FieldType.INTEGER, FieldType.FLOAT,
          FieldType.BOOLEAN, FieldType.DATE, FieldType.DATETIME]


@pytest.mark.parametrize("kind", _KINDS)
@pytest.mark.parametrize("value", _SCALARS)
@pytest.mark.parametrize("allows_null", [False, True])
@pytest.mark.parametrize("side", ["original", "replacement"])
def test_public_scalar_matrix_keeps_strict_types_nulls_and_both_sides(kind, value, allows_null, side):
    default = {FieldType.STRING: "fictional", FieldType.INTEGER: 2, FieldType.FLOAT: 2.5,
               FieldType.BOOLEAN: False, FieldType.DATE: "2025-01-02",
               FieldType.DATETIME: "2025-01-02T03:04:05Z"}[kind]
    payload = _payload([default])
    payload["entries"][0][side] = [value]
    result = _paired(payload, data_types=(kind,), nullable=(allows_null,))
    if value is None:
        assert (result[0] == "ok") is allows_null


_TEMPORAL_CASES = [
    (FieldType.DATE, "0001-01-01", True), (FieldType.DATE, "9999-12-31", True),
    (FieldType.DATE, "2024-02-29", True), (FieldType.DATE, "2025-02-29", False),
    (FieldType.DATE, "20250102", False), (FieldType.DATE, "2025-W01-4", False),
    (FieldType.DATE, "2025-1-2", False), (FieldType.DATE, "2025-01-02T00:00:00", False),
    (FieldType.DATE, "2025-01-02Z", False), (FieldType.DATE, " 2025-01-02", False),
    (FieldType.DATE, "2025-01-02\n", False), (FieldType.DATE, "２０２５-０１-０２", False),
    (FieldType.DATE, "٢٠٢٥-٠١-٠٢", False), (FieldType.DATE, "2025‐01‐02", False),
    (FieldType.DATE, "\ufeff2025-01-02", False), (FieldType.DATE, "2025-01-02\x00", False),
    (FieldType.DATETIME, "0001-01-01T00:00:00", True),
    (FieldType.DATETIME, "9999-12-31T23:59:59.999999", True),
    (FieldType.DATETIME, "2024-02-29T03:04:05Z", True),
    (FieldType.DATETIME, "2025-01-02T03:04:05+00:00", True),
    (FieldType.DATETIME, "2025-01-02T03:04:05+05:30", True),
    (FieldType.DATETIME, "2025-01-02T03:04:05-03:30", True),
    (FieldType.DATETIME, "2025-01-02T03:04:05.000001Z", True),
    (FieldType.DATETIME, "2025-01-02T03:04:05+00:00:30.000001", True),
    (FieldType.DATETIME, "2025-01-02T03:04:05.1", False),
    (FieldType.DATETIME, "2025-01-02T03:04:05.100000", True),
    (FieldType.DATETIME, "2025-01-02T03:04:05.1000000", False),
    (FieldType.DATETIME, "2025-01-02T03:04:05-00:00", False),
    (FieldType.DATETIME, "2025-01-02T03:04:05+0000", False),
    (FieldType.DATETIME, "2025-01-02T03:04:05z", False),
    (FieldType.DATETIME, "2025-01-02 03:04:05", False),
    (FieldType.DATETIME, "2025-01-02δ03:04:05", False),
    (FieldType.DATETIME, "2025-01-02\u202803:04:05", False),
    (FieldType.DATETIME, "20250102T030405", False),
    (FieldType.DATETIME, "2025-W01-4T03:04:05", False),
    (FieldType.DATETIME, "2025-01-02", False), (FieldType.DATETIME, "2025-01-02T03", False),
    (FieldType.DATETIME, "2025-01-02T24:00:00", False),
    (FieldType.DATETIME, "2025-02-29T03:04:05Z", False),
    (FieldType.DATETIME, "٢٠٢٥-٠١-٠٢T03:04:05", False),
]


@pytest.mark.parametrize("kind,value,accepted", _TEMPORAL_CASES)
@pytest.mark.parametrize("side", ["original", "replacement"])
def test_public_temporal_canonicalization_has_explicit_expected_results(kind, value, accepted, side):
    default = "2025-01-02" if kind == FieldType.DATE else "2025-01-02T03:04:05Z"
    payload = _payload([default])
    payload["entries"][0][side] = [value]
    result = _paired(payload, data_types=(kind,), nullable=(False,))
    assert (result[0] == "ok") is accepted
    if not accepted:
        _assert_typed_error(result)


class _String(str):
    pass


class _Integer(int):
    pass


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf"), Decimal("1.00"),
    b"2025-01-02", date(2025, 1, 2), datetime(2025, 1, 2), {"fictional": 1}, ["fictional"],
    _String("2025-01-02"), _Integer(1)])
def test_declaration_rejects_nonprimitive_and_nonfinite_values_before_temporal_validation(value):
    result = _paired(_payload([value]), data_types=(FieldType.DATE,), nullable=(False,))
    _assert_typed_error(result, "invalid mapping declaration")


@pytest.mark.parametrize("data_types,nullable", [
    ((FieldType.DATE,), ()), ((FieldType.DATE,), (False, True)),
    ((FieldType.DATE,), (0,)), ((FieldType.DATE,), (1,)),
    ((FieldType.DATE,), (None,)), ((FieldType.DATE,), ("false",)),
    (("date",), (False,)), ((None,), (False,)), ((1,), (False,)),
    ((FieldType.DECIMAL,), (False,)), ((FieldType.DATE, FieldType.DATETIME), (False,)),
])
def test_invalid_nullable_lengths_flags_and_kinds_remain_typed_errors(data_types, nullable):
    payload = _payload(["2025-01-02"] * len(data_types))
    _assert_typed_error(_paired(payload, data_types=data_types, nullable=nullable))


@pytest.mark.parametrize("payload,data_types,message", [
    ({"kind": "inline", "entries": []}, (FieldType.DATE,), "invalid mapping declaration"),
    ({"kind": "domain", "name": "fictional"}, (FieldType.DATE,), "invalid inline mapping shape"),
    (_payload([]), (), "invalid mapping declaration"),
    (_payload(["2025-01-02"], []), (FieldType.DATE,), "invalid mapping declaration"),
    (_payload(["2025-01-02"], ["2025-01-02", "extra"]), (FieldType.DATE,), "invalid inline mapping shape"),
    ({"kind": "inline", "entries": [{"original": ["not-a-date"], "replacement": ["x"]}] * 2},
     (FieldType.DATE,), "invalid inline mapping shape"),
])
def test_shape_and_duplicate_checks_precede_scalar_failures(payload, data_types, message):
    _assert_typed_error(_paired(payload, data_types=data_types, nullable=(False,)), message)


@pytest.mark.parametrize("values,shape,accepted", [
    (("1.0", "2"), (20, 2), True), (("-0", "0.00"), (3, 2), True),
    (("1234567890123456789012.1234567890123456", "0"), (38, 16), True),
    ((None, None), (3, 2), True), ((1, "2"), (3, 2), False),
    (("1.001", "2"), (3, 2), False), (("1e0", "2"), (3, 2), False),
    (("01", "2"), (3, 2), False), (("١", "2"), (3, 2), False),
    (("10", "2"), (3, 2), False), (("1", "2"), (0, 0), False),
    ((None, None), (True, 0), False), ((None, None), (3, -1), False),
    ((None, None), (3, 4), False), ((None, None), (39, 2), False),
    ((None, None), (3,), False), ((None, None), "bad", False),
])
def test_decimal_shape_conversion_and_recursive_validation(values, shape, accepted):
    result = _paired(_payload([values[0]], [values[1]]), data_types=(FieldType.DECIMAL,),
                     nullable=(True,), decimal_shapes=(shape,))
    assert (result[0] == "ok") is accepted
    if not accepted:
        _assert_typed_error(result)


@pytest.mark.parametrize("decimal_shapes", [None, (), (None,), ((3, 2), None), ((3, 2), (3, 2))])
def test_decimal_shape_width_and_nondecimal_shape_rejections(decimal_shapes):
    result = _paired(_payload(["1.0"]), data_types=(FieldType.DECIMAL,),
                     nullable=(False,), decimal_shapes=decimal_shapes)
    _assert_typed_error(result)


@pytest.mark.parametrize("shapes", [(), (None,), [None]])
def test_supplied_nondecimal_shapes_still_revalidate_recursively(shapes):
    assert _paired(_payload(["2025-01-02"]), data_types=(FieldType.DATE,),
                   nullable=[False], decimal_shapes=shapes)[0] == "ok"


def test_normalized_decimal_duplicates_fail_at_recursive_shape_boundary():
    payload = {"kind": "inline", "entries": [
        {"original": ["1.0"], "replacement": ["2"]},
        {"original": ["1.00"], "replacement": ["3"]},
    ]}
    _assert_typed_error(_paired(payload, data_types=(FieldType.DECIMAL,),
        nullable=(False,), decimal_shapes=((20, 2),)))


def test_mixed_composite_keys_keep_typed_values_order_and_recursive_decimal_normalization():
    kinds = (FieldType.STRING, FieldType.INTEGER, FieldType.FLOAT, FieldType.BOOLEAN,
             FieldType.DATE, FieldType.DATETIME, FieldType.DECIMAL)
    original = ["fictional_δ", 1, -0.0, True, "2024-02-29", "2025-01-02T03:04:05Z", "1.0"]
    replacement = ["fictional_λ", 2, 1.5, False, "2025-01-02", "2025-01-02T03:04:05+05:30", "2"]
    result = _paired(_payload(original, replacement), data_types=kinds, nullable=(False,) * 7,
                     decimal_shapes=(None,) * 6 + ((20, 2),))
    assert result[0] == "ok"
    for value, expected in [(True, False), (1, True), (1.0, False)]:
        payload = {"kind": "inline", "entries": [
            {"original": [value], "replacement": [2]},
            {"original": [3], "replacement": [2]},
        ]}
        assert (_paired(payload, data_types=(FieldType.INTEGER,), nullable=(False,))[0] == "ok") is expected


def test_legacy_nonenum_decimal_kind_is_normalized_before_recursive_kind_check():
    # StrEnum equality already admits this malformed private input in the old path.
    assert _paired(_payload(["1.0"], ["2"]), data_types=("decimal",),
                   nullable=(False,), decimal_shapes=((20, 2),))[0] == "ok"


@pytest.mark.parametrize("valid", [False, True])
def test_preconstructed_models_are_revalidated_without_input_mutation(valid):
    entry = mapping.MappingEntry.model_construct(original=("2025-01-02",),
        replacement=("2024-02-29",) if valid else ("2024-02-29", "extra"))
    payload = mapping.InlineMapping.model_construct(kind="inline", entries=(entry,))
    result = _paired(payload, data_types=(FieldType.DATE,), nullable=(False,))
    assert (result[0] == "ok") is valid
    if not valid:
        _assert_typed_error(result, "invalid inline mapping shape")


def _traced(function, events, failure=None):
    """Instrument private FunctionType globals; never mutate production globals."""
    globals_copy = dict(function.__globals__)
    counts = {}

    def record(label, *args):
        events.append((label, *args))
        counts[label] = counts.get(label, 0) + 1
        if failure is not None and (label, counts[label]) == failure[:2]:
            error = failure[2]("fictional injected failure")
            error.__cause__ = LookupError("fictional injected cause")
            error.__suppress_context__ = True
            raise error

    class Parsed:
        def __init__(self, value, label, text):
            self.value, self.label, self.text = value, label, text

        def isoformat(self):
            record(self.label + ".isoformat", self.text)
            return self.value.isoformat()

    class Parser:
        def __init__(self, parser, label):
            self.parser, self.label = parser, label

        def fromisoformat(self, text):
            record(self.label + ".parse", text)
            return Parsed(self.parser.fromisoformat(text), self.label, text)

    def shape(payload, *, key_width):
        record("shape", key_width)
        return mapping.validate_inline_mapping_shape(payload, key_width=key_width)

    def to_units(value, *, precision, scale):
        record("decimal.to", value, precision, scale)
        return mapping.decimal_to_units(value, precision=precision, scale=scale)

    def from_units(value, *, precision, scale):
        record("decimal.from", value, precision, scale)
        return mapping.decimal_from_units(value, precision=precision, scale=scale)

    globals_copy.update(date=Parser(date, "date"), datetime=Parser(datetime, "datetime"),
                        validate_inline_mapping_shape=shape, decimal_to_units=to_units,
                        decimal_from_units=from_units)
    clone = FunctionType(function.__code__, globals_copy, function.__name__, function.__defaults__)
    clone.__kwdefaults__ = function.__kwdefaults__
    globals_copy["validate_inline_scalar_mapping"] = clone
    return clone


def _trace_pair(payload, kwargs, failure=None):
    traces = [[], []]
    functions = tuple(_traced(function, trace, failure) for function, trace in
                      zip((_OLD_VALIDATE, mapping.validate_inline_scalar_mapping), traces, strict=True))
    result = _paired(payload, functions=functions, **kwargs)
    assert traces[0] == traces[1]
    return result, traces[1]


def test_temporal_events_keep_full_entry_side_and_cell_order_after_invalid_values():
    payload = {"kind": "inline", "entries": [
        {"original": [123, "2025-01-02T03:04:05Z"],
         "replacement": ["not-a-date", "2025-01-02T03:04:05+05:30"]},
        {"original": ["2024-02-29", None],
         "replacement": [None, "2025-01-02 03:04:05"]},
    ]}
    result, trace = _trace_pair(payload, dict(data_types=(FieldType.DATE, FieldType.DATETIME),
                                            nullable=(False, False)))
    _assert_typed_error(result)
    assert trace == [("shape", 2),
        ("datetime.parse", "2025-01-02T03:04:05Z"), ("datetime.isoformat", "2025-01-02T03:04:05Z"),
        ("date.parse", "not-a-date"),
        ("datetime.parse", "2025-01-02T03:04:05+05:30"), ("datetime.isoformat", "2025-01-02T03:04:05+05:30"),
        ("date.parse", "2024-02-29"), ("date.isoformat", "2024-02-29"),
        ("datetime.parse", "2025-01-02 03:04:05"), ("datetime.isoformat", "2025-01-02 03:04:05")]


@pytest.mark.parametrize("allows_null", [False, True])
def test_null_temporal_cells_do_not_call_either_parser(allows_null):
    result, trace = _trace_pair(_payload([None, None]),
        dict(data_types=[FieldType.DATE, FieldType.DATETIME], nullable=[allows_null] * 2))
    assert (result[0] == "ok") is allows_null
    assert trace == [("shape", 2)]


def test_duplicate_shape_error_precedes_decimal_conversion_and_temporal_parsing():
    payload = _payload(["1.0", "not-a-date", "not-a-datetime"])
    payload["entries"] *= 2
    result, trace = _trace_pair(payload, _MIXED_KWARGS)
    _assert_typed_error(result, "invalid inline mapping shape")
    assert trace == [("shape", 3)]


_MIXED_PAYLOAD = _payload(["1.0", "2024-02-29", "2025-01-02T03:04:05Z"],
                          ["2", "2025-01-02", "2025-01-02T03:04:05+05:30"])
_MIXED_KWARGS = dict(data_types=(FieldType.DECIMAL, FieldType.DATE, FieldType.DATETIME),
                     nullable=(False,) * 3, decimal_shapes=((20, 2), None, None))


def test_decimal_events_precede_recursive_temporal_validation_and_nullable_gate():
    result, trace = _trace_pair(_MIXED_PAYLOAD, _MIXED_KWARGS)
    assert result[0] == "ok"
    assert trace == [("shape", 3), ("decimal.from", 0, 20, 2),
        ("decimal.to", "1.0", 20, 2), ("decimal.from", 100, 20, 2),
        ("decimal.to", "2", 20, 2), ("decimal.from", 200, 20, 2), ("shape", 3),
        ("date.parse", "2024-02-29"), ("date.isoformat", "2024-02-29"),
        ("datetime.parse", "2025-01-02T03:04:05Z"), ("datetime.isoformat", "2025-01-02T03:04:05Z"),
        ("date.parse", "2025-01-02"), ("date.isoformat", "2025-01-02"),
        ("datetime.parse", "2025-01-02T03:04:05+05:30"), ("datetime.isoformat", "2025-01-02T03:04:05+05:30")]
    invalid = dict(_MIXED_KWARGS, nullable=(0, False, False))
    result, rejected_trace = _trace_pair(_MIXED_PAYLOAD, invalid)
    _assert_typed_error(result)
    assert rejected_trace == trace[:7]


@pytest.mark.parametrize("with_decimal,label,occurrence", [(with_decimal, label, occurrence)
    for with_decimal in (False, True)
    for label in ("date.parse", "date.isoformat", "datetime.parse", "datetime.isoformat", "decimal.to", "decimal.from")
    if with_decimal or not label.startswith("decimal.")
    for occurrence in (1, 2)])
@pytest.mark.parametrize("error_type", [ValueError, TypeError, RuntimeError])
def test_injected_parser_isoformat_and_decimal_failures_keep_envelope_and_event_order(with_decimal, label, occurrence, error_type):
    payload, kwargs = _MIXED_PAYLOAD, _MIXED_KWARGS
    if not with_decimal:
        entry = _MIXED_PAYLOAD["entries"][0]
        payload = _payload(entry["original"][1:], entry["replacement"][1:])
        kwargs = dict(data_types=(FieldType.DATE, FieldType.DATETIME), nullable=(False, False))
    result, trace = _trace_pair(payload, kwargs, (label, occurrence, error_type))
    assert sum(event[0] == label for event in trace) >= occurrence
    assert result[0] == "error"
    if error_type is ValueError or (error_type is TypeError and with_decimal):
        _assert_typed_error(result)
    else:
        assert result[1][0] is error_type
        assert result[1][2][0] is LookupError
        assert result[1][3][0] is ArithmeticError
        assert result[1][4] is True


@pytest.mark.parametrize("kwargs", [dict(data_types=(FieldType.DATE,), nullable=(0,)),
    dict(data_types=("date",), nullable=(False,)),
    dict(data_types=(FieldType.DECIMAL,), nullable=(False,), decimal_shapes=((0, 0),))])
def test_rejected_metadata_never_calls_temporal_parsers(kwargs):
    result, trace = _trace_pair(_payload(["not-a-date"]), kwargs)
    _assert_typed_error(result)
    assert not any(event[0].startswith(("date.", "datetime.")) for event in trace)
