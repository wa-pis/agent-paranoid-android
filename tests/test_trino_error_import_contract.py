"""Trino exception identity survives internal ownership and cold import order."""

from __future__ import annotations

import inspect
import itertools
from pathlib import Path
import pickle
import subprocess
import sys
import textwrap
import typing

import pytest

from test_data_agent import trino_auth, trino_config, trino_work_budget
from test_data_agent._trino_errors import TrinoConfigurationError


# Protocol-0 globals retain the original configuration module/class path.
HISTORICAL_CLASS_PICKLE = b"ctest_data_agent.trino_config\nTrinoConfigurationError\n."
HISTORICAL_ERROR_PICKLE = (
    b"ctest_data_agent.trino_config\nTrinoConfigurationError\n"
    b"(Vfictional configuration failure\ntR."
)


def test_error_aliases_keep_historical_identity_and_qualification() -> None:
    assert TrinoConfigurationError is trino_config.TrinoConfigurationError
    assert TrinoConfigurationError is trino_auth.TrinoConfigurationError
    assert TrinoConfigurationError.__bases__ == (ValueError,)
    assert TrinoConfigurationError.__module__ == "test_data_agent.trino_config"
    assert TrinoConfigurationError.__qualname__ == "TrinoConfigurationError"
    assert repr(TrinoConfigurationError) == (
        "<class 'test_data_agent.trino_config.TrinoConfigurationError'>"
    )
    error = TrinoConfigurationError("fictional configuration failure")
    assert error.args == ("fictional configuration failure",)
    assert error.__cause__ is error.__context__ is None
    assert error.__suppress_context__ is False


def test_historical_pickles_resolve_the_same_exception_alias() -> None:
    assert pickle.loads(HISTORICAL_CLASS_PICKLE) is TrinoConfigurationError
    error = pickle.loads(HISTORICAL_ERROR_PICKLE)
    assert type(error) is TrinoConfigurationError
    assert error.args == ("fictional configuration failure",)
    assert error.__cause__ is error.__context__ is None
    assert error.__suppress_context__ is False


@pytest.mark.parametrize("protocol", range(pickle.HIGHEST_PROTOCOL + 1))
def test_new_pickles_keep_the_historical_path(protocol: int) -> None:
    for value in (TrinoConfigurationError, TrinoConfigurationError("fictional configuration failure")):
        payload = pickle.dumps(value, protocol=protocol)
        assert b"test_data_agent.trino_config" in payload
        assert b"_trino_errors" not in payload
        restored = pickle.loads(payload)
        if isinstance(value, type):
            assert restored is value
        else:
            assert type(restored) is TrinoConfigurationError
            assert restored.args == value.args


def test_oauth_budget_annotation_remains_a_forward_reference() -> None:
    function = trino_auth.bounded_oauth_session
    assert function.__annotations__ == {
        "host": "str", "port": "int", "request_timeout": "float",
        "budget": "QueryWorkBudget | None", "return": "Any",
    }
    parameters = inspect.signature(function).parameters
    assert list(parameters) == ["host", "port", "request_timeout", "budget"]
    assert all(parameter.kind is inspect.Parameter.KEYWORD_ONLY for parameter in parameters.values())
    assert all(parameter.default is inspect.Parameter.empty for parameter in parameters.values())
    resolved = typing.get_type_hints(function, globalns={
        **vars(trino_auth), "QueryWorkBudget": trino_work_budget.QueryWorkBudget,
    })
    assert resolved["budget"] == trino_work_budget.QueryWorkBudget | None


IMPORT_MODULES = ("_trino_errors", "trino_auth", "trino_config", "trino_work_budget")


@pytest.mark.parametrize(("isolate_modules", "order"), [
    (True, order) for order in itertools.permutations(IMPORT_MODULES)
] + [(False, (name,)) for name in IMPORT_MODULES])
def test_exception_alias_and_pickle_survive_cold_module_order(
    isolate_modules: bool, order: tuple[str, ...],
) -> None:
    # Namespace shells isolate the direct module graph from package/core
    # re-export bootstraps. The other four cases use the normal public bootstrap.
    script = textwrap.dedent("""\
        import importlib
        import importlib.machinery
        import pickle
        import sys
        import types

        isolate_modules = sys.argv[2] == "direct"
        if isolate_modules:
            for name, path in (
                ("test_data_agent", sys.argv[1]),
                ("test_data_agent.core", sys.argv[1] + "/core"),
            ):
                package = types.ModuleType(name)
                package.__path__ = [path]
                package.__spec__ = importlib.machinery.ModuleSpec(name, loader=None, is_package=True)
                sys.modules[name] = package
        else:
            sys.path.insert(0, sys.argv[1] + "/..")
        order = sys.argv[3:]
        first = importlib.import_module("test_data_agent." + order[0])
        if isolate_modules and order[0] in {"_trino_errors", "trino_auth"}:
            assert "test_data_agent.trino_config" not in sys.modules
            assert "test_data_agent.trino_work_budget" not in sys.modules
            error_type = first.TrinoConfigurationError
            # Pickling an early error may load the historical alias module.
            payload = pickle.dumps(error_type("fictional configuration failure"))
            assert type(pickle.loads(payload)) is error_type
        for name in order[1:]:
            importlib.import_module("test_data_agent." + name)
        owner = sys.modules["test_data_agent._trino_errors"]
        auth = sys.modules["test_data_agent.trino_auth"]
        config = sys.modules["test_data_agent.trino_config"]
        assert owner.TrinoConfigurationError is auth.TrinoConfigurationError
        assert owner.TrinoConfigurationError is config.TrinoConfigurationError
        historical = b"ctest_data_agent.trino_config\\nTrinoConfigurationError\\n."
        assert pickle.loads(historical) is owner.TrinoConfigurationError
        assert auth.bounded_oauth_session.__annotations__["budget"] == "QueryWorkBudget | None"
        print("ok")
    """)
    package_root = Path(__file__).resolve().parents[1] / "src" / "test_data_agent"
    result = subprocess.run(
        [sys.executable, "-I", "-c", script, str(package_root),
         "direct" if isolate_modules else "public", *order],
        env={}, capture_output=True, text=True, timeout=15, check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == "ok\n"
