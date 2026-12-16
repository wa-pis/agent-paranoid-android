"""Finite fictional contracts for scalable per-entity streaming ownership."""

from __future__ import annotations

from collections.abc import Callable, Generator
import json
import multiprocessing
from pathlib import Path
from typing import Any

import pytest

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.generation_progress import GenerationProgress
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.generation.scalable import RowBatch
from test_data_agent.io import scalable
from test_data_agent.validation.reconciliation import DatasetValidationReport


def _spec(fmt: str = "csv", *, relational: bool = False, workers: int = 1) -> DatasetSpec:
    return DatasetSpec.model_validate({"entities": [
        {"name": "details", "row_count": 7, "primary_key": "detail_id", "fields": [
            {"name": "detail_id", "data_type": "integer", "is_identifier": True},
            *([{"name": "header_id", "data_type": "integer", "is_identifier": True}] if relational else []),
            {"name": "label", "data_type": "string"}]},
        {"name": "headers", "row_count": 5, "primary_key": "header_id", "fields": [
            {"name": "header_id", "data_type": "integer", "is_identifier": True}]}],
        "relationships": ([{"parent_entity": "headers", "parent_field": "header_id",
            "child_entity": "details", "child_field": "header_id", "confidence": 1}] if relational else []),
        "generation_settings": {"seed": 12, "output_format": fmt, "execution_policy": {
            "engine": "scalable-relational-v1" if relational else "scalable-v1",
            "workers": workers, "batch_size": 3, "max_memory_bytes": 4 * 1024**3}}})


@pytest.mark.parametrize("fmt", ["csv", "json", "parquet"])
@pytest.mark.parametrize("relational", [False, True])
def test_entity_order_callbacks_and_shared_budget_survive_streaming(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fmt: str, relational: bool,
) -> None:
    if fmt == "parquet":
        pytest.importorskip("pyarrow")
    spec = _spec(fmt, relational=relational)
    original = spec.model_dump(mode="json")
    output = tmp_path / "out"
    budget = GenerationBudget(60)
    budget.consume_rule_work(3)
    created: list[GenerationBudget] = []
    batches: list[str] = []
    work: list[int] = []
    events: list[str] = []

    def budget_for_invocation(**kwargs: Any) -> GenerationBudget:
        created.append(budget)
        return budget

    def check_batch(rows: dict[str, list[dict[str, Any]]]) -> None:
        assert not output.exists()
        batches.extend(rows)
        work.append(budget._rule_evaluations)

    def progress(update: GenerationProgress) -> None:
        if update.phase == "generating":
            assert not output.exists()
            assert 0 < update.rows_completed <= 12
        else:
            assert update.phase == "completed" and update.rows_completed == 12
            assert (output / "generation_manifest.json").is_file()
        events.append(update.phase)

    def before_publish(stage: Path, report: DatasetValidationReport) -> None:
        assert not output.exists() and report.valid
        assert (stage / "generation_manifest.json").is_file()
        assert all((stage / f"{name}.{fmt}").is_file() for name in ("details", "headers"))
        events.append("before_publish")

    monkeypatch.setattr(scalable, "generation_budget_for_invocation", budget_for_invocation)
    result = scalable.generate_scalable_bundle(spec, output_folder=output, seed=12,
        check_batch=check_batch, progress=progress, before_publish=before_publish)

    expected = ["headers"] * 2 + ["details"] * 3 if relational else ["details"] * 3 + ["headers"] * 2
    assert batches == expected
    assert created == [budget] and created[0] is budget
    assert work == sorted(work) and work[0] >= 3
    assert events[-3:] == ["generating", "before_publish", "completed"]
    assert result.row_counts == {"details": 7, "headers": 5} and result.validation.valid
    statistics = json.loads((output / "generation_statistics.json").read_text())
    assert statistics["rows"] == 12 and statistics["task_count"] == 5
    assert statistics["dataset_bytes"] == sum((output / f"{name}.{fmt}").stat().st_size
        for name in ("details", "headers"))
    assert spec.model_dump(mode="json") == original
    assert not multiprocessing.active_children()


@pytest.mark.parametrize("relational", [False, True])
def test_disk_failure_after_spawned_batch_keeps_previous_output_and_reaps_children(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, relational: bool,
) -> None:
    spec = _spec(relational=relational, workers=2)
    output = tmp_path / "out"
    output.mkdir()
    marker = output / "keep"
    marker.write_bytes(b"fictional previous bundle")
    checked = False
    writes_after_batch: list[int] = []
    original_write = scalable._LimitedWriter.write

    def check_batch(rows: dict[str, list[dict[str, Any]]]) -> None:
        nonlocal checked
        assert rows and multiprocessing.active_children()
        checked = True

    def fail_after_batch(self: Any, data: Any) -> int:
        if checked:
            children = multiprocessing.active_children()
            writes_after_batch.append(len(children))
            assert children
            raise OSError("fictional disk full after active batch")
        return original_write(self, data)

    monkeypatch.setattr(scalable._LimitedWriter, "write", fail_after_batch)
    with pytest.raises(OSError, match="fictional disk full after active batch"):
        scalable.generate_scalable_bundle(spec, output_folder=output, seed=12,
            overwrite=True, check_batch=check_batch)
    assert checked and writes_after_batch
    assert marker.read_bytes() == b"fictional previous bundle"
    assert list(output.iterdir()) == [marker]
    assert list(tmp_path.iterdir()) == [output]
    assert not multiprocessing.active_children()


def _rows(spec: DatasetSpec, index: int) -> list[dict[str, Any]]:
    entity = spec.entities[index]
    return [{field.name: "fictional" if field.data_type == "string" else ordinal + 1
        for field in entity.fields} for ordinal in range(entity.row_count)]


def _write(
    stage: Path, spec: DatasetSpec, index: int,
    factory: Callable[[], Generator[RowBatch, None, None]], *,
    budget: GenerationBudget | None = None, state: Any = None, **options: Any,
) -> tuple[int, Any, GenerationBudget]:
    from test_data_agent.io.scalable_writer import ScalableWriteState, write_scalable_entity
    budget = budget if budget is not None else GenerationBudget(60)
    state = state if state is not None else ScalableWriteState(
        started=0, total_rows=sum(entity.row_count for entity in spec.entities),
        fingerprint="f" * 64, last_update=0)
    supplied = {"stage": stage, "seed": 12, "policy": spec.generation_settings.execution_policy,
        "budget": budget, "plan": None, "state": state, "batches_factory": factory,
        "max_json_row_chars": 1024, "resident_bytes": lambda: 0}
    supplied.update(options)
    return write_scalable_entity(spec, index, **supplied), state, budget


@pytest.mark.parametrize("fmt", ["csv", "json", "parquet"])
def test_direct_writer_accumulates_entities_without_resetting_progress_or_statistics(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fmt: str,
) -> None:
    from test_data_agent.io import scalable_writer as writer
    if fmt == "parquet":
        pytest.importorskip("pyarrow")
    spec = _spec(fmt)
    budget = GenerationBudget(60, clock=lambda: 0)
    budget.consume_rule_work(3)
    state = writer.ScalableWriteState(started=0, total_rows=12,
        fingerprint="f" * 64, last_update=0)
    updates: list[GenerationProgress] = []
    closed: list[int] = []
    task_times = iter((0.1, 0.2, 0.2, 0.1))
    memory = iter((2, 3, 5, 7))
    monkeypatch.setattr(writer.time, "monotonic", lambda: 0)
    for index in range(2):
        rows = _rows(spec, index)

        def batches() -> Generator[RowBatch, None, None]:
            try:
                for chunk in (rows[:3], rows[3:]):
                    yield RowBatch(chunk, next(memory), next(task_times), 0.25)
            finally:
                closed.append(index)

        count, same_state, same_budget = _write(tmp_path, spec, index, batches,
            budget=budget, state=state, progress=updates.append)
        assert count == len(rows) and same_state is state and same_budget is budget

    assert closed == [0, 1]
    assert state.completed_rows == 12 and state.task_count == 4
    # Per-entity subtotal regrouping would yield 0.6000000000000001 here.
    assert state.task_generation_seconds == 0.6
    assert state.task_validation_seconds == 1
    assert state.peak_workers == 7
    assert state.actual_bytes == sum(path.stat().st_size for path in tmp_path.iterdir())
    assert [update.rows_completed for update in updates] == [12]
    assert updates[0].phase == "generating" and updates[0].spec_sha256 == "f" * 64
    assert budget._rule_evaluations == 3
    assert {path.name for path in tmp_path.iterdir()} == {f"details.{fmt}", f"headers.{fmt}"}


@pytest.mark.parametrize("fmt", ["csv", "json", "parquet"])
@pytest.mark.parametrize("cancel", [False, True])
def test_direct_failure_closes_iterator_before_format_and_binary_resources(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fmt: str, cancel: bool,
) -> None:
    from test_data_agent.io import scalable_writer as writer
    if fmt == "parquet":
        pytest.importorskip("pyarrow")
    spec = _spec(fmt)
    rows = _rows(spec, 0)
    opened: list[Any] = []
    closed: list[bool] = []
    checks = 0
    original_init = writer._LimitedWriter.__init__

    def observe_init(self: Any, *args: Any, **kwargs: Any) -> None:
        original_init(self, *args, **kwargs)
        opened.append(self)

    def batches() -> Generator[RowBatch, None, None]:
        try:
            yield RowBatch(rows[:3], 1, 0.1, 0.1)
            yield RowBatch(rows[3:], 1, 0.1, 0.1)
        finally:
            # Worker iterators close before the surrounding file/format wrapper.
            closed.append(bool(opened) and not opened[0].closed)

    def check_batch(data: dict[str, list[dict[str, Any]]]) -> None:
        nonlocal checks
        checks += 1
        if checks == 2:
            if cancel:
                raise KeyboardInterrupt("fictional direct cancellation")
            raise RuntimeError("fictional direct batch rejection")

    monkeypatch.setattr(writer._LimitedWriter, "__init__", observe_init)
    with pytest.raises(KeyboardInterrupt if cancel else RuntimeError, match="fictional direct"):
        _write(tmp_path, spec, 0, batches, check_batch=check_batch)
    assert checks == 2 and closed == [True]
    assert len(opened) == 1 and opened[0].closed
    if fmt == "parquet":
        pq = pytest.importorskip("pyarrow.parquet")
        assert pq.read_table(tmp_path / "details.parquet").num_rows == 3
    assert not (tmp_path / "generation_manifest.json").exists()


def test_expired_direct_budget_stops_before_file_or_batch_allocation(tmp_path: Path) -> None:
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    clock[0] = 2.0

    def forbidden() -> Generator[RowBatch, None, None]:
        pytest.fail("expired entity created a batch iterator")
        yield  # pragma: no cover

    with pytest.raises(GenerationLimitError, match="streaming entity setup"):
        _write(tmp_path, _spec(), 0, forbidden, budget=budget)
    assert not list(tmp_path.iterdir())


def test_direct_memory_bound_uses_shared_prior_peak_before_batch_callback(tmp_path: Path) -> None:
    from test_data_agent.io.scalable_writer import ScalableWriteState
    spec = _spec()
    policy = spec.generation_settings.execution_policy
    assert policy is not None
    state = ScalableWriteState(started=0, total_rows=12, fingerprint="f" * 64,
        last_update=0, peak_workers=policy.max_memory_bytes)
    closed: list[bool] = []

    def batches() -> Generator[RowBatch, None, None]:
        try:
            yield RowBatch(_rows(spec, 0), 1, 0.1, 0.1)
        finally:
            closed.append(True)

    def forbidden(_: Any) -> None:
        pytest.fail("over-memory entity reached the batch callback")

    with pytest.raises(GenerationLimitError, match="process-tree memory"):
        _write(tmp_path, spec, 0, batches, state=state, resident_bytes=lambda: 1,
            check_batch=forbidden)
    assert closed == [True] and state.actual_bytes == 0


@pytest.mark.parametrize("limit", ["max_output_bytes", "max_temporary_bytes"])
def test_direct_byte_limit_subtracts_prior_entity_size(tmp_path: Path, limit: str) -> None:
    from test_data_agent.io.scalable_writer import ScalableWriteState
    spec = _spec("json")
    policy = spec.generation_settings.execution_policy
    assert policy is not None
    policy = policy.model_copy(update={limit: 100})
    state = ScalableWriteState(started=0, total_rows=12, fingerprint="f" * 64,
        last_update=0, actual_bytes=99)
    closed: list[bool] = []

    def batches() -> Generator[RowBatch, None, None]:
        try:
            yield RowBatch(_rows(spec, 0), 1, 0.1, 0.1)
        finally:
            closed.append(True)

    with pytest.raises(GenerationLimitError, match="output or temporary-disk policy"):
        _write(tmp_path, spec, 0, batches, policy=policy, state=state)
    assert closed == [True] and state.actual_bytes == 99


def test_direct_writer_preserves_explicit_admitted_policy(tmp_path: Path) -> None:
    spec = _spec("json")
    admitted = spec.generation_settings.execution_policy
    assert admitted is not None
    spec.generation_settings.execution_policy = admitted.model_copy(update={"max_output_bytes": 1})
    rows = _rows(spec, 0)

    def batches() -> Generator[RowBatch, None, None]:
        yield RowBatch(rows, 1, 0.1, 0.1)

    count, state, _ = _write(tmp_path, spec, 0, batches, policy=admitted)
    assert count == 7 and state.actual_bytes > 1


def test_direct_json_cap_and_row_count_refusal_close_the_iterator(tmp_path: Path) -> None:
    spec = _spec("json")
    closed: list[bool] = []

    def batches() -> Generator[RowBatch, None, None]:
        try:
            yield RowBatch(_rows(spec, 0), 1, 0.1, 0.1)
        finally:
            closed.append(True)

    with pytest.raises(GenerationLimitError, match="bounded decode size"):
        _write(tmp_path, spec, 0, batches, max_json_row_chars=16)
    assert closed == [True]
    (tmp_path / "details.json").unlink()

    def missing_rows() -> Generator[RowBatch, None, None]:
        try:
            yield RowBatch(_rows(spec, 0)[:1], 1, 0.1, 0.1)
        finally:
            closed.append(True)

    with pytest.raises(ValueError, match="row count mismatch"):
        _write(tmp_path, spec, 0, missing_rows)
    assert closed == [True, True]


def test_compatibility_limited_writer_keeps_same_class_identity() -> None:
    from test_data_agent.io import scalable_writer
    assert scalable._LimitedWriter is scalable_writer._LimitedWriter
