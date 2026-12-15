"""Fictional regressions for restricted values introduced by executor decomposition."""

import csv
import traceback
from typing import Any

import pytest

from test_data_agent.core.limits import GenerationBudget
from test_data_agent.io import transformation_execute as executor
from tests.test_transformation_execute import request
from tests.test_transformation_execution_contract import _execute, _null_drop_request


@pytest.mark.parametrize("with_nulls", [False, True])
def test_live_private_execution_values_hide_payloads_and_row_metadata(
    monkeypatch: pytest.MonkeyPatch, with_nulls: bool,
) -> None:
    replacement = "fictional-replacement-canary"
    material = _null_drop_request() if with_nulls else request(target=replacement)
    prepared_values: list[Any] = []
    row_values: list[Any] = []
    prepare = executor._prepare_execution
    transform = executor._transform_row

    def observe_prepare(*args: Any, **kwargs: Any) -> Any:
        value = prepare(*args, **kwargs)
        prepared_values.append(value)
        return value

    def observe_row(*args: Any, **kwargs: Any) -> Any:
        value = transform(*args, **kwargs)
        row_values.append(value)
        return value

    monkeypatch.setattr(executor, "_prepare_execution", observe_prepare)
    monkeypatch.setattr(executor, "_transform_row", observe_row)
    result = _execute(material)
    assert len(prepared_values) == 1
    assert len(row_values) == len(result.rows) > 0
    prepared = prepared_values[0]
    if with_nulls:
        # These values really occupy source, mapping, null and action-evidence fields.
        assert b"alpha" in prepared.source.payload
        assert prepared.substitutions["code"][("alpha",)] == "beta"
        assert prepared.policy.csv_nulls.output_token == "\\N"
        assert row_values[1].null_fields == {"code"}
        assert row_values[1].mapped_fields == {"code", "flag"}
        assert row_values[1].origins == {"code": "replacement", "flag": "replacement"}
        canaries = ("alpha", "beta", "gamma", "\\N", "code", "flag", "replacement")
    else:
        assert b"001" in prepared.source.payload
        assert row_values[1].values == ("yes", replacement)
        assert prepared.file_table is not None
        assert prepared.column_tables["code"] is not None
        canaries = ("true", "false", "001", "002", "global", "cascade", replacement)
    for value in (prepared, *row_values):
        rendered = repr(value)
        assert not any(canary in rendered for canary in canaries)


def test_receipt_refusal_does_not_return_prepared_configuration_or_enter_rows(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    material = request(behavior={"action": "preserve", "authorization_ref": "fictional-only",
        "comment": "Fictional unapproved preservation refusal"})
    prepared_values: list[Any] = []
    prepare = executor._prepare_execution

    def observe_prepare(*args: Any, **kwargs: Any) -> Any:
        value = prepare(*args, **kwargs)
        prepared_values.append(value)
        return value

    def forbidden_row(*args: Any, **kwargs: Any) -> None:
        pytest.fail("unapproved preservation reached row execution")

    monkeypatch.setattr(executor, "_prepare_execution", observe_prepare)
    monkeypatch.setattr(executor, "_transform_row", forbidden_row)
    with pytest.raises(executor.TransformationExecutionError) as error:
        _execute(material)
    assert prepared_values == []
    assert str(error.value) == "invalid CSV replacement"
    assert error.value.__context__ is None


@pytest.mark.parametrize("failing_seam", ["row", "writer"])
def test_private_row_failures_are_redacted_at_existing_execution_boundary(
    monkeypatch: pytest.MonkeyPatch, failing_seam: str,
) -> None:
    canary = "fictional-private-output-canary"
    material = request(target=canary)
    visited: list[tuple[str, ...]] = []
    if failing_seam == "row":
        transform = executor._transform_row

        def fail_row(*args: Any, **kwargs: Any) -> Any:
            value = transform(*args, **kwargs)
            visited.append(value.values)
            if len(visited) > 1:
                # Include both an original row and output in the private failure.
                raise ValueError(f"{canary}: {args[2]!r}; {value.values!r}")
            return value

        monkeypatch.setattr(executor, "_transform_row", fail_row)
    else:
        writer = executor.csv.writer

        def fail_writer(*args: Any, **kwargs: Any) -> Any:
            delegate = writer(*args, **kwargs)

            class FailingWriter:
                def writerow(self, values: tuple[str, ...]) -> Any:
                    visited.append(values)
                    if len(visited) > 2:
                        raise csv.Error(f"{canary}: {values!r}")
                    return delegate.writerow(values)

            return FailingWriter()

        monkeypatch.setattr(executor.csv, "writer", fail_writer)
    with pytest.raises(executor.TransformationExecutionError) as error:
        executor.replace_csv_snapshot(material, max_total_bytes=8192, max_review_bytes=4096,
            max_output_bytes=8192, budget=GenerationBudget(5))
    assert canary in visited[-1]
    assert str(error.value) == "invalid CSV replacement"
    assert error.value.__context__ is None
    rendered = "".join(traceback.format_exception(error.value))
    assert canary not in rendered
    assert "'code': '002'" not in rendered
    assert repr(visited[-1]) not in rendered
