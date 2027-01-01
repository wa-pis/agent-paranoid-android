"""Fictional differential byte-accounting policy; no provider requests.

The full old helpers below come from f99231876089c4b24c5e58fefb0546b99d16731e;
only their names changed. Private alias ownership/pickle changes are explicit.
"""

from __future__ import annotations

from decimal import Decimal
import importlib
import inspect
import json
from pathlib import Path
import pickle
import socket
import subprocess
import sys
from typing import Any

import pytest

from test_data_agent import advisor


def _legacy_openai_json_size(value: Any) -> int:
    return len(
        json.dumps(
            value,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
    )


def _legacy_gigachat_json_size(value: Any) -> int:
    return len(
        json.dumps(
            value,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
    )


class _FictionalEncodingError(RuntimeError):
    pass


class _ExplodingMapping(dict):
    def items(self):
        raise _FictionalEncodingError("fictional JSON mapping diagnostic") from LookupError(
            "fictional mapping cause")


def _cycle():
    value = []
    value.append(value)
    return value


@pytest.fixture(autouse=True)
def _offline(monkeypatch):
    def blocked(*args, **kwargs):
        raise AssertionError("network unavailable in fictional metadata tests")
    monkeypatch.setattr(socket.socket, "connect", blocked)
    monkeypatch.setattr(socket.socket, "connect_ex", blocked)
    monkeypatch.setattr(socket, "getaddrinfo", blocked)


@pytest.fixture(params=["openai", "gigachat"])
def adapter(request):
    module = importlib.import_module("test_data_agent.providers." + request.param)
    request.node.user_properties.append(("provider_module_file", module.__file__))
    legacy = (_legacy_openai_json_size if request.param == "openai"
              else _legacy_gigachat_json_size)
    return module, legacy


def _exception_state(error):
    return (type(error), error.args,
        None if error.__cause__ is None else (type(error.__cause__), error.__cause__.args),
        None if error.__context__ is None else (type(error.__context__), error.__context__.args),
        error.__suppress_context__)


def _observe(function, value, monkeypatch, events):
    original = json.dumps
    calls = []
    events.clear()

    def dumps(*args, **kwargs):
        assert len(args) == 1 and args[0] is value
        calls.append(tuple(kwargs.items()))
        return original(*args, **kwargs)

    with monkeypatch.context() as local:
        local.setattr(json, "dumps", dumps)
        try:
            result = function(value)
        except Exception as error:
            return _exception_state(error), None, calls, tuple(events)
        return None, result, calls, tuple(events)


@pytest.fixture
def compare(adapter, monkeypatch, capsys, request):
    module, legacy = adapter
    pairs = 0

    def equivalent(value, *, events=None):
        nonlocal pairs
        if events is None:
            events = []
        previous = repr(value)
        old = _observe(legacy, value, monkeypatch, events)
        new = _observe(module._json_size, value, monkeypatch, events)
        pairs += 1
        assert old == new
        assert new[2] == [(('ensure_ascii', False), ('separators', (',', ':')),
                           ('sort_keys', True))]
        assert repr(value) == previous
        assert capsys.readouterr() == ("", "")
        return new

    yield equivalent
    request.node.user_properties.append(("legacy_candidate_pairs", pairs))
    request.node.user_properties.append(("json_owner_file", inspect.getfile(module._json_size)))


@pytest.mark.parametrize("name,maker,expected,error", [
    ("null", lambda: None, 4, None),
    ("true", lambda: True, 4, None),
    ("false", lambda: False, 5, None),
    ("integer", lambda: -73, 3, None),
    ("float", lambda: 1.25, 4, None),
    ("nan", lambda: float("nan"), 3, None),
    ("infinity", lambda: float("inf"), 8, None),
    ("negative-infinity", lambda: float("-inf"), 9, None),
    ("empty-mapping", dict, 2, None),
    ("empty-sequence", list, 2, None),
    ("latin-unicode", lambda: "é", 4, None),
    ("emoji", lambda: "🤖", 6, None),
    ("compact-mapping", lambda: {"b": 2, "a": 1}, 13, None),
    ("tuple", lambda: (1, 2), 5, None),
    ("escapes", lambda: 'fictional\n\t"\\', None, None),
    ("unicode-metadata", lambda: {"fictional_ключ": "значение", "emoji": "🤖"}, None, None),
    ("nested-metadata", lambda: {"entity": "fictional", "fields": [
        {"name": "fictional_id", "nullable": False}, {"name": "fictional_label", "limit": 7}]},
        None, None),
    ("unicode-bound", lambda: "я" * 256, 514, None),
    ("native-object", object, None, TypeError),
    ("native-set", lambda: {1, 2}, None, TypeError),
    ("native-decimal", lambda: Decimal("7.50"), None, TypeError),
    ("unsortable-keys", lambda: {1: "fictional", "x": 1}, None, TypeError),
    ("invalid-key", lambda: {(1, 2): "fictional"}, None, TypeError),
    ("cycle", _cycle, None, ValueError),
    ("unpaired-surrogate", lambda: "\ud800", None, UnicodeEncodeError),
    ("mapping-failure", lambda: _ExplodingMapping(fictional=1), None, _FictionalEncodingError),
], ids=lambda item: item if isinstance(item, str) else None)
def test_utf8_json_size_and_errors(compare, name, maker, expected, error):
    state, size, _, _ = compare(maker())
    if error is not None:
        assert state[0] is error
    else:
        assert state is None and type(size) is int
        if expected is not None:
            assert size == expected


def test_mapping_callback_order_is_preserved(compare):
    events = []

    class FictionalMapping(dict):
        def items(self):
            events.append("items")
            return super().items()

    state, _, _, observed = compare(FictionalMapping(b=2, a=1), events=events)
    assert state is None and observed == ("items",)


def test_encoding_error_context_is_not_rewritten(compare):
    try:
        raise LookupError("fictional caller context")
    except LookupError:
        state, _, _, _ = compare(object())
    assert state[0] is TypeError
    assert state[2] is None
    assert state[3] == (LookupError, ("fictional caller context",))
    assert state[4] is False


def test_private_aliases_preserve_import_and_signature_with_declared_owner(adapter):
    module, legacy = adapter
    function = module._json_size
    assert function is advisor._json_size
    assert str(inspect.signature(function)) == str(inspect.signature(legacy))
    assert function.__annotations__ == legacy.__annotations__
    assert function.__name__ == function.__qualname__ == "_json_size"
    assert function.__module__ == "test_data_agent.advisor"
    assert Path(inspect.getfile(function)).name == "advisor.py"
    assert "ensure_ascii=False" in inspect.getsource(function)


def test_historical_function_pickle_path_loads_and_new_path_is_explicit(adapter):
    module, _ = adapter
    legacy_pickle = f"c{module.__name__}\n_json_size\n.".encode("ascii")
    assert pickle.loads(legacy_pickle) is module._json_size
    new_pickle = pickle.dumps(module._json_size, protocol=0)
    assert new_pickle.startswith(b"ctest_data_agent.advisor\n_json_size\n")
    assert new_pickle != legacy_pickle
    assert pickle.loads(new_pickle) is module._json_size


def test_usage_guard_remains_lazy_after_mutating_getter(adapter, monkeypatch):
    module, _ = adapter
    openai = module.__name__.endswith(".openai")
    limit = "MAX_OPENAI_USAGE_TOKENS" if openai else "MAX_USAGE_TOKENS"
    function = module._bounded_provider_usage if openai else module._bounded_usage
    events = []

    class Usage:
        @property
        def input_tokens(self):
            events.append("input")
            return None

        @property
        def output_tokens(self):
            events.append("output")
            return 1

        @property
        def total_tokens(self):
            events.append("total")
            return 1

    class Response:
        @property
        def usage(self):
            events.append("usage")
            monkeypatch.delattr(module, limit)
            return Usage()

    assert function(Response()) is None
    assert events == ["usage", "input", "output", "total"]


@pytest.mark.parametrize("order", [
    ("openai", "advisor", "gigachat"),
    ("gigachat", "openai", "advisor"),
], ids=["openai-first", "gigachat-first"])
def test_cold_alias_import_orders_bind_the_explicit_package_root(order):
    package_root = Path(advisor.__file__).resolve().parents[1]
    script = """
import importlib
from pathlib import Path
import socket
import sys

def blocked(*args, **kwargs):
    raise AssertionError("network unavailable in fictional cold import")
socket.socket.connect = socket.socket.connect_ex = socket.getaddrinfo = blocked
sys.path.insert(0, sys.argv[1])
for name in sys.argv[2:]:
    module = "test_data_agent.advisor" if name == "advisor" else "test_data_agent.providers." + name
    importlib.import_module(module)
owner = sys.modules["test_data_agent.advisor"]
assert Path(owner.__file__).resolve().parents[1] == Path(sys.argv[1])
for name in ("openai", "gigachat"):
    adapter = sys.modules["test_data_agent.providers." + name]
    assert Path(adapter.__file__).resolve().parents[2] == Path(sys.argv[1])
    assert adapter._json_size is owner._json_size
    assert adapter._json_size("é") == 4
print("fictional cold alias import passed")
"""
    result = subprocess.run([sys.executable, "-I", "-c", script, str(package_root), *order],
        capture_output=True, text=True, timeout=15, check=False)
    assert result.returncode == 0, result.stderr
    assert result.stdout == "fictional cold alias import passed\n"
