"""Privacy errors discard ambient context without rewriting their identity."""

from collections.abc import Callable
from typing import NoReturn

import pytest

from test_data_agent.core.detached_errors import raise_detached
from test_data_agent.core.limits import GenerationBudget
from test_data_agent.core.transformation_limits import (
    EffectiveInputLimit, InputDimension, TransformationLimitError,
)
from test_data_agent.core.transformation_mapping import (
    MappingDeclarationError, parse_mapping_declaration,
)
from test_data_agent.core.transformation_policy import BehaviorPolicyError, parse_behavior_policy
from test_data_agent.core.transformation_yaml import load_behavior_policy_yaml


RaiseError = Callable[[Exception], NoReturn]


def _previous_raise(error: Exception) -> NoReturn:
    """Frozen miniature error boundary used by the original transformation code."""
    try:
        raise error
    except Exception as caught:
        caught.__context__ = None
        raise


@pytest.fixture(params=[_previous_raise, raise_detached], ids=["original", "shared"])
def raise_error(request) -> RaiseError:
    return request.param


def _capture(raise_error: RaiseError, error: Exception, *, ambient: bool) -> Exception:
    try:
        if ambient:
            try:
                raise LookupError("fictional ambient context")
            except LookupError:
                raise_error(error)
        else:
            raise_error(error)
    except Exception as caught:
        return caught


@pytest.mark.parametrize("ambient", [False, True])
@pytest.mark.parametrize("suppress", [False, True])
@pytest.mark.parametrize("has_cause", [False, True])
@pytest.mark.parametrize("error_type", [ValueError, MappingDeclarationError, BehaviorPolicyError])
def test_identity_arguments_notes_and_explicit_cause_survive_detachment(
    raise_error, ambient, suppress, has_cause, error_type,
):
    error = error_type("fictional rejection", 3)
    cause = RuntimeError("fictional explicit cause") if has_cause else None
    error.__cause__ = cause
    error.__suppress_context__ = suppress
    error.__context__ = LookupError("fictional previous context")
    error.add_note("fictional bounded note")

    caught = _capture(raise_error, error, ambient=ambient)

    assert caught is error
    assert type(caught) is error_type
    assert caught.args == ("fictional rejection", 3)
    assert caught.__notes__ == ["fictional bounded note"]
    assert caught.__cause__ is cause
    assert caught.__context__ is None
    assert caught.__suppress_context__ is suppress


def test_custom_error_observes_one_context_clear_on_each_rethrow(raise_error):
    changes = []

    class ObservedError(ValueError):
        def __setattr__(self, name, value):
            changes.append((name, value))
            super().__setattr__(name, value)

    error = ObservedError("fictional rejection")
    for ambient in (True, False, True):
        assert _capture(raise_error, error, ambient=ambient) is error
        assert error.__context__ is None
    assert changes == [("__context__", None)] * 3


def test_detachment_preserves_finally_order_and_original_error(raise_error):
    events = []
    error = ValueError("fictional rejection")
    try:
        try:
            events.append("before")
            raise_error(error)
        finally:
            events.append("finally")
    except ValueError as caught:
        assert caught is error
        events.append("caught")
    assert events == ["before", "finally", "caught"]


def test_exception_group_children_keep_their_own_context(raise_error):
    child = ValueError("fictional child")
    child_context = RuntimeError("fictional child context")
    child.__context__ = child_context
    error = ExceptionGroup("fictional group", [child])
    caught = _capture(raise_error, error, ambient=True)
    assert caught is error and caught.__context__ is None
    assert error.exceptions == (child,)
    assert child.__context__ is child_context


@pytest.mark.parametrize("kind", ["mapping", "policy", "yaml", "limit"])
def test_real_transformation_boundaries_detach_ambient_errors_without_budget_work(kind):
    budget = GenerationBudget(clock=lambda: 0.0)
    try:
        raise RuntimeError("fictional ambient context")
    except RuntimeError:
        with pytest.raises((MappingDeclarationError, BehaviorPolicyError, TransformationLimitError)) as caught:
            if kind == "mapping":
                parse_mapping_declaration({})
            elif kind == "policy":
                parse_behavior_policy({})
            elif kind == "yaml":
                load_behavior_policy_yaml(b"[]", max_bytes=32, budget=budget)
            else:
                EffectiveInputLimit(InputDimension.ROWS, 2, "default").check(3)
    assert caught.value.__context__ is None
    assert caught.value.__cause__ is None
    assert budget._rule_evaluations == 0
    if kind == "limit":
        assert type(caught.value) is TransformationLimitError
        assert caught.value.dimension is InputDimension.ROWS
        assert caught.value.amount == 3 and caught.value.limit == 2
