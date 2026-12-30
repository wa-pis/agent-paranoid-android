"""Differential native metadata policy tests using fictional column declarations.

The full legacy functions below are frozen from f99231876089c4b24c5e58fefb0546b99d16731e;
only their names changed. They remain independent of the shared implementation.
No database, query, source row, receipt or activation surface is used here.
"""

import builtins
from types import ModuleType, SimpleNamespace
import sys
from typing import Any

import pytest

from test_data_agent.core.limits import DEFAULT_MAX_INPUT_COLUMNS
from test_data_agent.io.transformation_postgres_capture import _postgres_capture_schema
from test_data_agent.io.transformation_trino_stream import _trino_capture_schema
from test_data_agent.postgres_client import PostgresResultColumn
from test_data_agent.sql_query_profiling import QueryResultColumn

pa = pytest.importorskip("pyarrow")


def _legacy_postgres_capture_schema(columns: tuple[PostgresResultColumn, ...]) -> Any:
    """Build exact native capture types; unsupported metadata fails closed."""
    import re
    import pyarrow as pa
    from test_data_agent.core.limits import DEFAULT_MAX_INPUT_COLUMNS

    types = {"text": pa.string(), "character varying": pa.string(),
        "character": pa.string(), "smallint": pa.int16(), "integer": pa.int32(),
        "bigint": pa.int64(), "real": pa.float64(), "double precision": pa.float64(),
        "boolean": pa.bool_(), "date": pa.date32(),
        "timestamp with time zone": pa.timestamp("us", tz="UTC")}
    valid = False
    try:
        if (type(columns) is not tuple or not 0 < len(columns) <= DEFAULT_MAX_INPUT_COLUMNS
                or any(type(item) is not PostgresResultColumn for item in columns)
                or len({item.name for item in columns}) != len(columns)):
            raise ValueError
        fields = []
        for item in columns:
            if (type(item.name) is not str or not item.name or len(item.name) > 256
                    or type(item.data_type) is not str or len(item.data_type) > 128
                    or type(item.nullable) is not bool):
                raise ValueError
            kind = types.get(item.data_type)
            if kind is None:
                match = re.fullmatch(r"(?:numeric|decimal)\(([0-9]{1,2}),\s*([0-9]{1,2})\)", item.data_type)
                if match is None:
                    raise ValueError
                precision, scale = map(int, match.groups())
                if not 1 <= precision <= 38 or not 0 <= scale <= precision:
                    raise ValueError
                kind = pa.decimal128(precision, scale)
            fields.append(pa.field(item.name, kind, nullable=item.nullable))
        schema = pa.schema(fields)
        valid = True
    except Exception:
        pass
    if not valid:
        raise ValueError("unsupported PostgreSQL capture schema") from None
    return schema

def _legacy_trino_capture_schema(columns: tuple[QueryResultColumn, ...]) -> Any:
    """Retain declared scalar types; ambiguous or composite types fail closed."""
    import re
    import pyarrow as pa
    from test_data_agent.core.limits import DEFAULT_MAX_INPUT_COLUMNS

    types = {"varchar": pa.string(), "tinyint": pa.int8(), "smallint": pa.int16(),
        "integer": pa.int32(), "bigint": pa.int64(), "real": pa.float64(),
        "double": pa.float64(), "boolean": pa.bool_(), "date": pa.date32()}
    valid = False
    try:
        if (type(columns) is not tuple or not 0 < len(columns) <= DEFAULT_MAX_INPUT_COLUMNS
                or any(type(item) is not QueryResultColumn for item in columns)
                or len({item.name for item in columns}) != len(columns)):
            raise ValueError
        fields = []
        for item in columns:
            if (type(item.name) is not str or not item.name or len(item.name) > 256
                    or type(item.data_type) is not str or len(item.data_type) > 128
                    or type(item.nullable) is not bool):
                raise ValueError
            kind = types.get(item.data_type)
            if kind is None:
                match = re.fullmatch(r"decimal\(([0-9]{1,2}),\s*([0-9]{1,2})\)", item.data_type)
                if match is None:
                    raise ValueError
                precision, scale = map(int, match.groups())
                if not 1 <= precision <= 38 or not 0 <= scale <= precision:
                    raise ValueError
                kind = pa.decimal128(precision, scale)
            fields.append(pa.field(item.name, kind, nullable=item.nullable))
        result = pa.schema(fields)
        valid = True
    except Exception:
        pass
    if not valid:
        raise ValueError("unsupported Trino capture schema") from None
    return result

_MAP_FACTORIES = {
    "postgres": ("string", "string", "string", "int16", "int32", "int64", "float64",
                 "float64", "bool_", "date32", "timestamp"),
    "trino": ("string", "int8", "int16", "int32", "int64", "float64", "float64",
              "bool_", "date32"),
}


class _FictionalFactoryError(RuntimeError):
    pass


class _TupleSubclass(tuple):
    pass


class _StringSubclass(str):
    pass


class _UnhashableName:
    def __hash__(self):
        raise RuntimeError("fictional metadata diagnostic")


@pytest.fixture(params=["postgres", "trino"])
def adapter(request):
    if request.param == "postgres":
        return SimpleNamespace(name="postgres", column=PostgresResultColumn,
            other=QueryResultColumn, current=_postgres_capture_schema,
            legacy=_legacy_postgres_capture_schema, text="text",
            error="unsupported PostgreSQL capture schema")
    return SimpleNamespace(name="trino", column=QueryResultColumn,
        other=PostgresResultColumn, current=_trino_capture_schema,
        legacy=_legacy_trino_capture_schema, text="varchar",
        error="unsupported Trino capture schema")


def _exception_state(error):
    return (type(error), error.args,
        None if error.__cause__ is None else (type(error.__cause__), error.__cause__.args),
        None if error.__context__ is None else (type(error.__context__), error.__context__.args),
        error.__suppress_context__)


def _observe(function, columns, monkeypatch, *, arrow_fault=None, import_fault=None,
             regex_fault=False, fault_type=_FictionalFactoryError):
    import re

    events = []
    imported = builtins.__import__
    arrow = ModuleType("pyarrow")
    arrow.__dict__.update(vars(pa))
    regex = ModuleType("re")
    regex.__dict__.update(vars(re))

    def trace(name, function):
        def call(*args, **kwargs):
            events.append((name, args, tuple(kwargs.items())))
            if arrow_fault == len([e for e in events if e[0] != "import"]):
                raise fault_type("fictional Arrow factory diagnostic") from LookupError(
                    "fictional native cause")
            return function(*args, **kwargs)
        return call

    for name in set(_MAP_FACTORIES["postgres"] + _MAP_FACTORIES["trino"] + (
            "decimal128", "field", "schema")):
        setattr(arrow, name, trace(name, getattr(pa, name)))

    def fullmatch(*args, **kwargs):
        events.append(("fullmatch", args, tuple(kwargs.items())))
        if regex_fault:
            raise RuntimeError("fictional decimal parser diagnostic")
        return re.fullmatch(*args, **kwargs)

    regex.fullmatch = fullmatch

    def importing(name, globals=None, locals=None, fromlist=(), level=0):
        if globals is not None and globals.get("__name__") == function.__module__:
            events.append(("import", (name,), ()))
            if name == import_fault:
                raise ImportError("fictional unavailable dependency")
        return imported(name, globals, locals, fromlist, level)

    with monkeypatch.context() as local:
        local.setitem(sys.modules, "pyarrow", arrow)
        local.setitem(sys.modules, "re", regex)
        local.setattr(builtins, "__import__", importing)
        try:
            result = function(columns)
        except BaseException as error:
            return _exception_state(error), None, events
        return None, result, events


@pytest.fixture
def compare(adapter, monkeypatch, capsys, request):
    pairs = 0

    def equivalent(columns, **faults):
        nonlocal pairs
        old = _observe(adapter.legacy, columns, monkeypatch, **faults)
        new = _observe(adapter.current, columns, monkeypatch, **faults)
        pairs += 1
        assert old[0] == new[0]
        assert old[2] == new[2]
        assert [event[1][0] for event in new[2] if event[0] == "import"] == (
            ["re", "pyarrow", "test_data_agent.core.limits"][:
                {"re": 1, "pyarrow": 2, "test_data_agent.core.limits": 3}.get(
                    faults.get("import_fault"), 3)])
        if old[0] is None:
            assert old[1].equals(new[1], check_metadata=True)
            assert old[1].serialize().to_pybytes() == new[1].serialize().to_pybytes()
        assert capsys.readouterr() == ("", "")
        return new

    yield equivalent
    request.node.user_properties.append(("legacy_candidate_pairs", pairs))


@pytest.mark.parametrize("kind,expected,accepted", [
    ("text", pa.string(), {"postgres"}),
    ("character varying", pa.string(), {"postgres"}),
    ("character", pa.string(), {"postgres"}),
    ("varchar", pa.string(), {"trino"}),
    ("tinyint", pa.int8(), {"trino"}),
    ("smallint", pa.int16(), {"postgres", "trino"}),
    ("integer", pa.int32(), {"postgres", "trino"}),
    ("bigint", pa.int64(), {"postgres", "trino"}),
    ("real", pa.float64(), {"postgres", "trino"}),
    ("double precision", pa.float64(), {"postgres"}),
    ("double", pa.float64(), {"trino"}),
    ("boolean", pa.bool_(), {"postgres", "trino"}),
    ("date", pa.date32(), {"postgres", "trino"}),
    ("timestamp with time zone", pa.timestamp("us", tz="UTC"), {"postgres"}),
    ("timestamp without time zone", None, set()),
    ("jsonb", None, set()),
    ("integer[]", None, set()),
    ("array(varchar)", None, set()),
    ("VARCHAR", None, set()),
    (" Text", None, set()),
    ("varchar(32)", None, set()),
    ("varbinary", None, set()),
    ("timestamp(9) with time zone", None, set()),
])
def test_native_types_and_adapter_distinctions(adapter, compare, kind, expected, accepted):
    columns = (adapter.column("fictional_first", kind, False),
               adapter.column("fictional_second", kind, True))
    state, schema, events = compare(columns)
    if adapter.name in accepted:
        assert state is None
        assert schema == pa.schema([pa.field("fictional_first", expected, nullable=False),
                                    pa.field("fictional_second", expected, nullable=True)])
    else:
        assert state == (ValueError, (adapter.error,), None, None, True)
    assert tuple(event[0] for event in events if event[0] != "import")[:
        len(_MAP_FACTORIES[adapter.name])] == _MAP_FACTORIES[adapter.name]


@pytest.mark.parametrize("kind,shape,postgres_only", [
    ("decimal(1,0)", (1, 0), False),
    ("decimal(1,1)", (1, 1), False),
    ("decimal(8,2)", (8, 2), False),
    ("decimal(38,0)", (38, 0), False),
    ("decimal(38,38)", (38, 38), False),
    ("decimal(38, 6)", (38, 6), False),
    ("decimal(08,02)", (8, 2), False),
    ("decimal(8,\t2)", (8, 2), False),
    ("decimal(8,\n2)", (8, 2), False),
    ("decimal(8,\u00a02)", (8, 2), False),
    ("numeric(38,6)", (38, 6), True),
    ("numeric(8, 2)", (8, 2), True),
    ("numeric", None, False),
    ("decimal", None, False),
    ("decimal(0,0)", None, False),
    ("decimal(39,2)", None, False),
    ("decimal(8,9)", None, False),
    ("decimal(8,-1)", None, False),
    ("decimal(003,2)", None, False),
    ("decimal(8,002)", None, False),
    ("decimal(8,2)\n", None, False),
    (" decimal(8,2)", None, False),
    ("decimal(8 ,2)", None, False),
    ("decimal(8,2 )", None, False),
    ("DECIMAL(8,2)", None, False),
    ("decimal(\u0668,2)", None, False),
])
def test_decimal_shape_and_exact_regex(adapter, compare, kind, shape, postgres_only):
    state, schema, _ = compare((adapter.column("fictional_amount", kind, False),))
    if shape is not None and (not postgres_only or adapter.name == "postgres"):
        assert state is None
        assert schema == pa.schema([pa.field("fictional_amount", pa.decimal128(*shape),
                                             nullable=False)])
    else:
        assert state == (ValueError, (adapter.error,), None, None, True)


_MALFORMED = ["none", "list", "tuple-subclass", "empty", "too-many", "wrong-class",
    "model-subclass", "mapping", "duplicate", "empty-name", "long-name", "integer-name",
    "boolean-name", "null-name", "list-name", "name-subclass", "hash-error", "empty-kind",
    "long-kind", "integer-kind", "null-kind", "list-kind", "kind-subclass", "integer-nullable",
    "null-nullable", "string-nullable"]


def _malformed(adapter, case):
    column = adapter.column
    item = column("fictional", adapter.text, True)
    if case == "none":
        return None
    if case == "list":
        return [item]
    if case == "tuple-subclass":
        return _TupleSubclass((item,))
    if case == "empty":
        return ()
    if case == "too-many":
        return (item,) * (DEFAULT_MAX_INPUT_COLUMNS + 1)
    if case == "wrong-class":
        return (adapter.other("fictional", adapter.text, True),)
    if case == "model-subclass":
        class Derived(column):
            pass
        return (Derived("fictional", adapter.text, True),)
    if case == "mapping":
        return ({"name": "fictional", "data_type": adapter.text, "nullable": True},)
    if case == "duplicate":
        return (item, column("fictional", "integer", False))
    values = {
        "empty-name": ("name", ""), "long-name": ("name", "x" * 257),
        "integer-name": ("name", 3), "boolean-name": ("name", True),
        "null-name": ("name", None), "list-name": ("name", []),
        "name-subclass": ("name", _StringSubclass("fictional")),
        "hash-error": ("name", _UnhashableName()), "empty-kind": ("data_type", ""),
        "long-kind": ("data_type", "x" * 129), "integer-kind": ("data_type", 3),
        "null-kind": ("data_type", None), "list-kind": ("data_type", []),
        "kind-subclass": ("data_type", _StringSubclass(adapter.text)),
        "integer-nullable": ("nullable", 1), "null-nullable": ("nullable", None),
        "string-nullable": ("nullable", "true"),
    }
    key, value = values[case]
    object.__setattr__(item, key, value)
    return (item,)


@pytest.mark.parametrize("case", _MALFORMED)
def test_malformed_metadata_and_detached_errors(adapter, compare, case):
    columns = _malformed(adapter, case)
    state, _, events = compare(columns)
    assert state == (ValueError, (adapter.error,), None, None, True)
    assert tuple(event[0] for event in events if event[0] != "import") == (
        _MAP_FACTORIES[adapter.name] + (("fullmatch",) if case == "empty-kind" else ()))


def test_bounds_order_nullability_and_nonmutation(adapter, compare):
    columns = tuple(adapter.column(f"fictional_{i}", adapter.text, i % 2 == 0)
                    for i in range(DEFAULT_MAX_INPUT_COLUMNS))
    before = tuple((id(item), item.name, item.data_type, item.nullable) for item in columns)
    state, schema, _ = compare(columns)
    assert state is None and len(schema) == DEFAULT_MAX_INPUT_COLUMNS
    assert schema.names == [item.name for item in columns]
    assert [field.nullable for field in schema] == [item.nullable for item in columns]
    assert before == tuple((id(item), item.name, item.data_type, item.nullable) for item in columns)
    state, schema, _ = compare((adapter.column("x" * 256, adapter.text, False),
                                adapter.column("X" * 256, "integer", True)))
    assert state is None and schema.names == ["x" * 256, "X" * 256]


@pytest.mark.parametrize("malformed", [False, True])
def test_eager_type_factories_preserve_unsanitized_failure_order(
        adapter, compare, malformed):
    columns = () if malformed else (adapter.column("fictional", adapter.text, True),)
    for position in range(1, len(_MAP_FACTORIES[adapter.name]) + 1):
        state, _, events = compare(columns, arrow_fault=position)
        assert state == (_FictionalFactoryError, ("fictional Arrow factory diagnostic",),
                         (LookupError, ("fictional native cause",)), None, True)
        assert tuple(event[0] for event in events if event[0] != "import") == (
            _MAP_FACTORIES[adapter.name][:position])


@pytest.mark.parametrize("stage", ["decimal", "first-field", "second-field", "schema", "regex"])
def test_arrow_and_decimal_failures_are_safe_and_preserve_order(adapter, compare, stage):
    columns = (adapter.column("fictional_a", "decimal(8,2)", False),
               adapter.column("fictional_b", adapter.text, True))
    # fullmatch participates in event ordering but is not an Arrow factory.
    offset = {"decimal": 2, "first-field": 3, "second-field": 4, "schema": 5}
    fault = None if stage == "regex" else len(_MAP_FACTORIES[adapter.name]) + offset[stage]
    state, _, _ = compare(columns, arrow_fault=fault, regex_fault=stage == "regex")
    assert state == (ValueError, (adapter.error,), None, None, True)


@pytest.mark.parametrize("dependency", ["re", "pyarrow", "test_data_agent.core.limits"])
def test_import_failures_precede_factories_and_metadata_checks(adapter, compare, dependency):
    state, _, events = compare((), import_fault=dependency)
    assert state == (ImportError, ("fictional unavailable dependency",), None, None, False)
    assert all(event[0] == "import" for event in events)


@pytest.mark.parametrize("fault_type", [KeyboardInterrupt, SystemExit])
@pytest.mark.parametrize("stage", ["factory", "field", "schema"])
def test_native_cancellation_is_never_sanitized(adapter, compare, fault_type, stage):
    columns = (adapter.column("fictional", adapter.text, True),)
    position = {"factory": 1, "field": len(_MAP_FACTORIES[adapter.name]) + 1,
                "schema": len(_MAP_FACTORIES[adapter.name]) + 2}[stage]
    state, _, _ = compare(columns, arrow_fault=position, fault_type=fault_type)
    assert state == (fault_type, ("fictional Arrow factory diagnostic",),
                     (LookupError, ("fictional native cause",)), None, True)
