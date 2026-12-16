"""Bounded fictional evidence for cumulative budgets in final synthesis validation."""

from collections.abc import Callable
import io
from pathlib import Path
import traceback
from typing import Any

import pytest
import yaml

from test_data_agent.core.limits import (
    GenerationBudget, GenerationLimitError, MAX_BUSINESS_RULE_EVALUATIONS_ENV,
)
from test_data_agent.core.transformation_approval import ApprovalRequest
from test_data_agent.core.transformation_policy import BehaviorPolicy, transformation_schema_fingerprint
from test_data_agent.core.transformation_snapshot import SnapshotPart
from test_data_agent.io import transformation_execute as executor
from test_data_agent.io import transformation_publish as publisher
from test_data_agent.io.transformation_batch import (
    execute_batch, prepare_batch, TransformationBatchError,
)
from test_data_agent.io.transformation_query_snapshot import _capture_query_result
from test_data_agent.io.transformation_source import _profile_transformation_source, prepare_csv_review_request
from test_data_agent.validation import reconciliation


_LIMITS = {"max_total_bytes": 131072, "max_review_bytes": 16384, "max_output_bytes": 32768}
_FORMATS = ("csv", "parquet", "postgres_query", "trino_query")


class _Clock:
    now = 0.0

    def __call__(self) -> float:
        return self.now


class _WorkBudget(GenerationBudget):
    def __init__(self, clock: _Clock | None = None) -> None:
        self.clock = clock or _Clock()
        super().__init__(1, clock=self.clock)
        self.work = 0
        self.expire_during_final = False
        self.expired = False
        self.stages: list[str] = []

    def check(self, stage: str) -> None:
        self.stages.append(stage)
        super().check(stage)

    def consume_rule_work(self, count: int = 1) -> None:
        super().consume_rule_work(count)
        self.work += count
        if self.expire_during_final:
            # Time passes only after actual nested rule-loop work has started.
            self.clock.now = 2.0
            self.expired = True


def _material(input_format: str = "csv", *, references: int = 2,
              entity: str = "items") -> ApprovalRequest:
    names = tuple(f"quantity_{index}" for index in range(references))
    columns = {name: [index * 2 + 1, index * 2 + 2] for index, name in enumerate(names)}
    if input_format == "csv":
        payload = (",".join(names) + "\n" + "\n".join(
            ",".join(str(columns[name][row]) for name in names) for row in range(2)) + "\n").encode()
        source = SnapshotPart("source", entity, payload)
    else:
        pa = pytest.importorskip("pyarrow")
        pq = pytest.importorskip("pyarrow.parquet")
        buffer = io.BytesIO()
        pq.write_table(pa.table(columns), buffer)
        source = (SnapshotPart("source", entity, buffer.getvalue()) if input_format == "parquet" else
            _capture_query_result(buffer.getvalue(), adapter=input_format, query_sha256="a" * 64, entity=entity))
    policy = BehaviorPolicy.model_validate({"schema_version": "0.1", "seed": 7,
        "input_format": input_format, "schema_fingerprint": "0" * 64, "fields": [
            {"entity": entity, "field": name, "sensitivity": "non_sensitive",
             "behavior": {"action": "synthesize", "generation_policy_ref": f"{name}.yaml"}}
            for name in names]})
    profile = _profile_transformation_source(source, policy, max_bytes=32768, budget=GenerationBudget(5))
    policy = policy.model_copy(update={"schema_fingerprint": transformation_schema_fingerprint(profile)})
    parts = []
    for index, name in enumerate(names):
        spec = {"schema_version": "1.1", "generation_settings": {"seed": 999},
            "entities": [{"name": entity, "row_count": 999,
                "fields": [{"name": name, "data_type": "integer", "distribution": {
                    "kind": "numeric", "min_value": 8 + index, "max_value": 8 + index}}]}],
            "constraints": [{"type": "formula", "entity": entity, "fields": [name],
                "expression": str(8 + index), "confidence": 1.0, "status": "confirmed"}]}
        parts.append(SnapshotPart("generation_policy", f"{name}.yaml", yaml.safe_dump(spec).encode()))
    return prepare_csv_review_request(yaml.safe_dump(policy.model_dump(mode="json")).encode(), source,
        tuple(parts), max_total_bytes=_LIMITS["max_total_bytes"],
        max_review_bytes=_LIMITS["max_review_bytes"], budget=GenerationBudget(5))


def _execution(input_format: str = "csv", *, references: int = 2, batch: bool = False,
               destination: Path | None = None) -> Callable[[GenerationBudget], Any]:
    if not batch:
        material = _material(input_format, references=references)
        if destination is not None:
            return lambda budget: publisher._publish_reviewed_test_snapshot(material, destination,
                **_LIMITS, budget=budget)
        return lambda budget: (executor.replace_csv_snapshot(material, **_LIMITS, budget=budget),)
    requests = tuple(_material(input_format, references=references, entity=name)
                     for name in ("first_items", "second_items"))
    spec = {"schema_version": "1.1", "entities": [
        {"name": name, "row_count": 2, "fields": [
            {"name": f"quantity_{index}", "data_type": "integer"} for index in range(references)]}
        for name in ("first_items", "second_items")]}
    material_batch = prepare_batch(requests, yaml.safe_dump(spec).encode(),
        max_total_bytes=_LIMITS["max_total_bytes"], max_review_bytes=_LIMITS["max_review_bytes"],
        budget=GenerationBudget(5))
    return lambda budget: execute_batch(material_batch,
        expected_snapshot_sha256=material_batch.snapshot_sha256, **_LIMITS, budget=budget)


def _assert_detached(error: BaseException, message: str) -> None:
    assert str(error) == message
    assert error.__context__ is None
    assert error.__cause__ is None
    rendered = "".join(traceback.format_exception(error))
    assert "generation exceeded" not in rendered
    assert "deterministic rules exceeded" not in rendered
    assert "quantity_0':" not in rendered


@pytest.mark.parametrize("input_format", _FORMATS)
@pytest.mark.parametrize("batch", [False, True])
def test_final_validation_keeps_caller_identity_in_real_constraint_loops(
    monkeypatch: pytest.MonkeyPatch, input_format: str, batch: bool,
) -> None:
    run = _execution(input_format, batch=batch)
    budget = _WorkBudget()
    final = executor.assert_generated_dataset_valid
    constraints = reconciliation.validate_constraints
    inside_final = False
    observed: list[GenerationBudget] = []

    def observe_final(*args: Any, **kwargs: Any) -> None:
        nonlocal inside_final
        inside_final = True
        try:
            return final(*args, **kwargs)
        finally:
            inside_final = False

    def observe_constraints(*args: Any, **kwargs: Any) -> Any:
        if inside_final:
            observed.append(kwargs["budget"])
        return constraints(*args, **kwargs)

    monkeypatch.setattr(executor, "assert_generated_dataset_valid", observe_final)
    monkeypatch.setattr(reconciliation, "validate_constraints", observe_constraints)
    results = run(budget)
    assert len(observed) == (4 if batch else 2)
    assert all(value is budget for value in observed)
    assert all(result.csv_bytes == b"quantity_0,quantity_1\n8,9\n8,9\n" for result in results)


@pytest.mark.parametrize("input_format,references,batch", [
    ("csv", 1, False), ("csv", 2, False), ("parquet", 2, False),
    ("postgres_query", 2, False), ("trino_query", 2, False), ("csv", 2, True),
])
def test_final_validation_exhausts_cumulative_real_rule_work_before_results(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path,
    input_format: str, references: int, batch: bool,
) -> None:
    monkeypatch.setenv(MAX_BUSINESS_RULE_EVALUATIONS_ENV, "100000")
    run = _execution(input_format, references=references, batch=batch)
    control = _WorkBudget()
    final = executor.assert_generated_dataset_valid
    measurements: list[tuple[int, int, int]] = []

    def measure_final(rows: Any, spec: Any, **kwargs: Any) -> None:
        before = control.work
        final(rows, spec, **kwargs)
        after = control.work
        # Calibrate against the live validator, not a mirrored operation-count formula.
        independent = _WorkBudget()
        final(rows, spec, budget=independent)
        measurements.append((before, after - before, independent.work))

    monkeypatch.setattr(executor, "assert_generated_dataset_valid", measure_final)
    run(control)
    assert len(measurements) == references * (2 if batch else 1)
    assert measurements[0][0] > 0  # Real generation/constraint work already spent the allowance.
    assert all(cost > 0 for _, _, cost in measurements)
    non_final_work = control.work - sum(charged for _, charged, _ in measurements)
    allowance = non_final_work + sum(cost for _, _, cost in measurements) - 1
    monkeypatch.setenv(MAX_BUSINESS_RULE_EVALUATIONS_ENV, str(allowance))
    limited = _WorkBudget()
    entered: list[int] = []
    failures: list[GenerationLimitError] = []

    def observe_final(*args: Any, **kwargs: Any) -> None:
        entered.append(limited.work)
        try:
            return final(*args, **kwargs)
        except GenerationLimitError as error:
            failures.append(error)
            raise

    monkeypatch.setattr(executor, "assert_generated_dataset_valid", observe_final)
    destination = tmp_path / "unpublished"
    # Exercise the actual publication boundary for the smallest case as well.
    if input_format == "csv" and references == 1:
        run = _execution(input_format, references=references, destination=destination)
        error_type, message = publisher.TransformationPublicationError, "invalid temporary transformation publication"
    elif batch:
        error_type, message = TransformationBatchError, "invalid transformation batch"
    else:
        error_type, message = executor.TransformationExecutionError, "invalid CSV replacement"
    with pytest.raises(error_type) as caught:
        run(limited)
    assert len(entered) == len(measurements)
    assert failures  # The limit was raised inside the real final validator.
    assert limited.work == allowance
    assert entered[-1] > 0
    assert list(tmp_path.iterdir()) == []
    _assert_detached(caught.value, message)


@pytest.mark.parametrize("input_format,batch", [("csv", False), ("trino_query", True)])
def test_deadline_expires_inside_second_final_validation_before_next_input(
    monkeypatch: pytest.MonkeyPatch, input_format: str, batch: bool,
) -> None:
    run = _execution(input_format, batch=batch)
    budget = _WorkBudget()
    final = executor.assert_generated_dataset_valid
    generate = executor.generate_dataset
    entered: list[str] = []
    completed: list[str] = []
    failures: list[GenerationLimitError] = []
    generated_entities: list[str] = []

    def observe_generation(spec: Any, *args: Any, **kwargs: Any) -> Any:
        generated_entities.append(spec.entities[0].name)
        return generate(spec, *args, **kwargs)

    def observe_final(rows: Any, spec: Any, **kwargs: Any) -> None:
        name = spec.entities[0].fields[0].name
        entered.append(name)
        budget.expire_during_final = len(entered) == 2
        try:
            final(rows, spec, **kwargs)
        except GenerationLimitError as error:
            failures.append(error)
            raise
        else:
            completed.append(name)
        finally:
            budget.expire_during_final = False

    monkeypatch.setattr(executor, "generate_dataset", observe_generation)
    monkeypatch.setattr(executor, "assert_generated_dataset_valid", observe_final)
    error_type = TransformationBatchError if batch else executor.TransformationExecutionError
    with pytest.raises(error_type) as caught:
        run(budget)
    assert entered == ["quantity_0", "quantity_1"]
    assert completed == ["quantity_0"]
    assert budget.expired and failures
    assert budget.stages.count("CSV synthesis final validation") == 1
    assert budget.stages[-1] in {"deterministic rule evaluation", "deterministic rule entry"}
    assert generated_entities == (["first_items"] * 2 if batch else ["items"] * 2)
    _assert_detached(caught.value, "invalid transformation batch" if batch else "invalid CSV replacement")


@pytest.mark.parametrize("batch", [False, True])
def test_ample_budget_keeps_original_seed_row_count_and_complete_results(
    monkeypatch: pytest.MonkeyPatch, batch: bool,
) -> None:
    run = _execution(batch=batch)
    generate = executor.generate_dataset
    budget = _WorkBudget()
    observed: list[tuple[int, int, GenerationBudget]] = []

    def observe_generation(spec: Any, seed: int, **kwargs: Any) -> Any:
        observed.append((seed, spec.entities[0].row_count, kwargs["budget"]))
        return generate(spec, seed, **kwargs)

    monkeypatch.setattr(executor, "generate_dataset", observe_generation)
    results = run(budget)
    assert observed == [(7, 2, budget)] * (4 if batch else 2)
    assert len(results) == (2 if batch else 1)
    assert all(result.csv_bytes == b"quantity_0,quantity_1\n8,9\n8,9\n" for result in results)
    assert all(result.rows == (("8", "9"), ("8", "9")) for result in results)
    assert all(result.mapped_cells == (b"\0\0", b"\0\0") for result in results)
    assert all(result.provenance is not None and result.provenance.synthetic_cells == 4 for result in results)
    assert run(_WorkBudget()) == results


@pytest.mark.parametrize("input_format", _FORMATS)
@pytest.mark.parametrize("batch", [False, True])
def test_final_synthesis_schema_uses_caller_deadline_before_more_type_checks(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, input_format: str, batch: bool,
) -> None:
    from test_data_agent.validation import schema_validator

    destination = tmp_path / "unpublished" if input_format == "csv" and not batch else None
    run = _execution(input_format, references=1, batch=batch, destination=destination)
    budget = _WorkBudget()
    final = executor.assert_generated_dataset_valid
    schema = reconciliation.validate_schema
    matches_integer = schema_validator._matches_integer
    inside_final = False
    observed: list[GenerationBudget | None] = []
    type_checks: list[float] = []
    failures: list[GenerationLimitError] = []

    def observe_final(*args: Any, **kwargs: Any) -> None:
        nonlocal inside_final
        inside_final = True
        try:
            final(*args, **kwargs)
        except GenerationLimitError as error:
            failures.append(error)
            raise
        finally:
            inside_final = False

    def observe_schema(*args: Any, **kwargs: Any) -> list[str]:
        if inside_final:
            observed.append(kwargs.get("budget"))
        return schema(*args, **kwargs)

    def expire_during_final(value: Any) -> bool:
        if inside_final:
            type_checks.append(budget.clock.now)
            budget.clock.now = 2.0
        return matches_integer(value)

    monkeypatch.setattr(executor, "assert_generated_dataset_valid", observe_final)
    monkeypatch.setattr(reconciliation, "validate_schema", observe_schema)
    monkeypatch.setattr(schema_validator, "_matches_integer", expire_during_final)
    if destination is not None:
        error_type, message = publisher.TransformationPublicationError, "invalid temporary transformation publication"
    elif batch:
        error_type, message = TransformationBatchError, "invalid transformation batch"
    else:
        error_type, message = executor.TransformationExecutionError, "invalid CSV replacement"
    with pytest.raises(error_type) as caught:
        run(budget)
    assert failures  # Refusal came from nested validation, before its outer checkpoint.
    assert observed and all(item is budget for item in observed)
    assert type_checks and all(started <= 1 for started in type_checks)
    assert list(tmp_path.iterdir()) == []
    _assert_detached(caught.value, message)


@pytest.mark.parametrize("input_format", _FORMATS)
def test_batch_final_schema_reuses_deadline_after_all_sources_finish(
    monkeypatch: pytest.MonkeyPatch, input_format: str,
) -> None:
    from test_data_agent.io import transformation_batch as batch_module
    from test_data_agent.validation import schema_validator

    run = _execution(input_format, references=2, batch=True)
    budget = _WorkBudget()
    schema = batch_module.validate_schema
    execute_source = batch_module._replace_csv_snapshot
    matches_integer = schema_validator._matches_integer
    inside_batch_schema = False
    completed_sources: list[executor.CsvTransformationResult] = []
    observed: list[GenerationBudget | None] = []
    type_checks: list[float] = []

    def observe_source(*args: Any, **kwargs: Any) -> executor.CsvTransformationResult:
        result = execute_source(*args, **kwargs)
        completed_sources.append(result)
        return result

    def observe_batch_schema(*args: Any, **kwargs: Any) -> list[str]:
        nonlocal inside_batch_schema
        observed.append(kwargs.get("budget"))
        inside_batch_schema = True
        try:
            return schema(*args, **kwargs)
        finally:
            inside_batch_schema = False

    def expire_during_batch(value: Any) -> bool:
        if inside_batch_schema:
            type_checks.append(budget.clock.now)
            budget.clock.now = 2.0
        return matches_integer(value)

    monkeypatch.setattr(batch_module, "_replace_csv_snapshot", observe_source)
    monkeypatch.setattr(batch_module, "validate_schema", observe_batch_schema)
    monkeypatch.setattr(schema_validator, "_matches_integer", expire_during_batch)
    with pytest.raises(GenerationLimitError) as caught:
        run(budget)
    assert len(completed_sources) == 2  # Expiry was armed only in batch final validation.
    assert all(result.csv_bytes == b"quantity_0,quantity_1\n8,9\n8,9\n" for result in completed_sources)
    assert observed and all(item is budget for item in observed)
    assert type_checks and all(started <= 1 for started in type_checks)
    assert "quantity_" not in str(caught.value)
    assert caught.value.__context__ is None and caught.value.__cause__ is None


@pytest.mark.parametrize("input_format", _FORMATS)
@pytest.mark.parametrize("batch", [False, True])
def test_final_synthesis_privacy_rejects_deadline_inside_original_shared_budget(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, input_format: str, batch: bool,
) -> None:
    import test_data_agent.safety as safety

    destination = tmp_path / "unpublished" if input_format == "csv" and not batch else None
    run = _execution(input_format, references=1, batch=batch, destination=destination)
    budget = _WorkBudget()
    final = executor.assert_generated_dataset_valid
    privacy = reconciliation.validate_generated_row_privacy
    field_policy = safety.is_sensitive_field
    inside_final = False
    observed: list[GenerationBudget | None] = []
    policy_starts: list[float] = []
    failures: list[GenerationLimitError] = []

    def observe_final(*args: Any, **kwargs: Any) -> None:
        nonlocal inside_final
        inside_final = True
        try:
            final(*args, **kwargs)
        finally:
            inside_final = False

    def expire_policy(*args: Any, **kwargs: Any) -> bool:
        policy_starts.append(budget.clock.now)
        budget.clock.now = 2.0
        return field_policy(*args, **kwargs)

    def observe_privacy(*args: Any, **kwargs: Any) -> list[str]:
        if not inside_final:
            return privacy(*args, **kwargs)
        observed.append(kwargs.get("budget"))
        before_work = budget.work
        with monkeypatch.context() as scoped:
            scoped.setattr(safety, "is_sensitive_field", expire_policy)
            try:
                return privacy(*args, **kwargs)
            except GenerationLimitError as error:
                failures.append(error)
                raise
            finally:
                assert budget.work == before_work

    monkeypatch.setattr(executor, "assert_generated_dataset_valid", observe_final)
    monkeypatch.setattr(reconciliation, "validate_generated_row_privacy", observe_privacy)
    if destination is not None:
        error_type, message = publisher.TransformationPublicationError, "invalid temporary transformation publication"
    elif batch:
        error_type, message = TransformationBatchError, "invalid transformation batch"
    else:
        error_type, message = executor.TransformationExecutionError, "invalid CSV replacement"
    with pytest.raises(error_type) as caught:
        run(budget)
    assert failures  # Refusal came from real nested privacy, before outer checkpoints.
    assert observed and all(item is budget for item in observed)
    assert policy_starts and all(started <= 1 for started in policy_starts)
    assert budget.stages[-1] == "row privacy validation"
    assert list(tmp_path.iterdir()) == []
    _assert_detached(caught.value, message)


@pytest.mark.parametrize("input_format", _FORMATS)
@pytest.mark.parametrize("batch", [False, True])
def test_final_synthesis_privacy_keeps_shared_budget_and_ample_results(
    monkeypatch: pytest.MonkeyPatch, input_format: str, batch: bool,
) -> None:
    run = _execution(input_format, references=2, batch=batch)
    expected = run(_WorkBudget())
    budget = _WorkBudget()
    final = executor.assert_generated_dataset_valid
    privacy = reconciliation.validate_generated_row_privacy
    inside_final = False
    observed: list[GenerationBudget | None] = []

    def observe_final(*args: Any, **kwargs: Any) -> None:
        nonlocal inside_final
        inside_final = True
        try:
            final(*args, **kwargs)
        finally:
            inside_final = False

    def observe_privacy(*args: Any, **kwargs: Any) -> list[str]:
        if inside_final:
            observed.append(kwargs.get("budget"))
        before_work = budget.work
        result = privacy(*args, **kwargs)
        assert budget.work == before_work
        return result

    monkeypatch.setattr(executor, "assert_generated_dataset_valid", observe_final)
    monkeypatch.setattr(reconciliation, "validate_generated_row_privacy", observe_privacy)
    assert run(budget) == expected
    assert len(observed) == (4 if batch else 2)
    assert all(item is budget for item in observed)
