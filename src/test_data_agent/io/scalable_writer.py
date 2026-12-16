"""Per-entity streaming writes beneath scalable bundle coordination."""
from __future__ import annotations

import csv
import io
import json
import os
import time
from collections.abc import Callable, Generator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.execution_policy import GenerationExecutionPolicy
from test_data_agent.core.generation_progress import GenerationProgress
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError, enforce_output_capacity, max_output_bytes
from test_data_agent.core.settings import OutputFormat
from test_data_agent.generation.relational import RelationalPlan, merge_relationship_metrics, validate_relational_rows
from test_data_agent.generation.scalable import RowBatch
from test_data_agent.io.csv_encoding import encode_csv_cell
from test_data_agent.io.writers import safe_entity_artifact_path, typed_parquet_table, json_decimal
from test_data_agent.validation.relationship_validator import RelationshipMetrics


class _LimitedWriter(io.BufferedWriter):
    def __init__(self, path: Path, limit: int) -> None:
        super().__init__(path.open("xb", buffering=0))
        self.limit = limit

    def write(self, data: Any) -> int:
        if self.tell()+len(data) > self.limit:
            raise GenerationLimitError("streaming output exceeds output or temporary-disk policy")
        return super().write(data)

BatchCheck = Callable[[dict[str, list[dict[str, Any]]]], None]


@dataclass
class ScalableWriteState:
    """Invocation-local accounting shared in original batch order across entities."""

    started: float
    total_rows: int
    fingerprint: str
    last_update: float
    actual_bytes: int = 0
    peak_workers: int = 0
    generation_seconds: float = 0.
    writing_seconds: float = 0.
    task_generation_seconds: float = 0.
    task_validation_seconds: float = 0.
    task_count: int = 0
    completed_rows: int = 0
    relationship_metrics: list[RelationshipMetrics] = field(default_factory=list)


def write_scalable_entity(
    spec: DatasetSpec, index: int, *, stage: Path, seed: int,
    policy: GenerationExecutionPolicy, budget: GenerationBudget,
    plan: RelationalPlan | None, state: ScalableWriteState,
    batches_factory: Callable[[], Generator[RowBatch, None, None]],
    max_json_row_chars: int, resident_bytes: Callable[[], int],
    check_batch: BatchCheck | None = None,
    progress: Callable[[GenerationProgress], None] | None = None,
) -> int:
    """Write and close one entity without scheduling or publishing its bundle."""
    budget.check("streaming entity setup")
    entity = spec.entities[index]
    path = safe_entity_artifact_path(stage, entity.name, '.'+spec.generation_settings.output_format.value)
    parquet = None
    count = 0
    with _LimitedWriter(path, min(policy.max_output_bytes, policy.max_temporary_bytes, max_output_bytes())-state.actual_bytes) as binary:
        if spec.generation_settings.output_format == OutputFormat.CSV:
            handle = io.TextIOWrapper(binary, encoding='utf-8', newline='', write_through=True)
            writer = csv.writer(handle)
            writer.writerow([encode_csv_cell(f.name) for f in entity.fields])
        else:
            handle = None
            writer = None
        if spec.generation_settings.output_format == OutputFormat.JSON:
            binary.write(b'[')
        batches: Generator[RowBatch, None, None] | None = None
        try:
            batches = batches_factory()
            while True:
                start = time.monotonic()
                batch = next(batches, None)
                state.generation_seconds += time.monotonic()-start
                if batch is None:
                    break
                rows, memory = batch.rows, batch.memory_bytes
                state.task_generation_seconds += batch.generation_seconds
                state.task_validation_seconds += batch.validation_seconds
                state.task_count += 1
                state.peak_workers = max(state.peak_workers, memory*policy.workers)
                if resident_bytes()+state.peak_workers > policy.max_memory_bytes:
                    raise GenerationLimitError("process-tree memory exceeds execution policy")
                if check_batch is not None:
                    check_batch({entity.name: rows})
                if plan is not None:
                    merge_relationship_metrics(state.relationship_metrics, validate_relational_rows(
                        spec, plan, index, rows, start=count, seed=seed, budget=budget))
                start = time.monotonic()
                if writer is not None:
                    writer.writerows([[encode_csv_cell(row[f.name]) for f in entity.fields] for row in rows])
                    assert handle is not None
                    handle.flush()
                elif spec.generation_settings.output_format == OutputFormat.JSON:
                    for row in rows:
                        if count:
                            binary.write(b',')
                        payload = json.dumps(row, indent=2, sort_keys=True, default=json_decimal)
                        rendered = payload.replace('\n', '\n  ')
                        if len(rendered) > max_json_row_chars:
                            raise GenerationLimitError('streamed JSON row exceeds bounded decode size')
                        binary.write(('\n  '+rendered).encode('utf-8'))
                        count += 1
                else:
                    import pyarrow as pa
                    import pyarrow.parquet as pq
                    table = typed_parquet_table(rows, entity.fields, pa)
                    if parquet is None:
                        parquet = pq.ParquetWriter(binary, table.schema, compression='snappy')
                    parquet.write_table(table)
                if spec.generation_settings.output_format != OutputFormat.JSON:
                    count += len(rows)
                state.writing_seconds += time.monotonic()-start
                binary.flush()
                if state.actual_bytes+os.fstat(binary.fileno()).st_size > min(policy.max_output_bytes, policy.max_temporary_bytes):
                    raise GenerationLimitError("streaming output exceeds output or temporary-disk policy")
                enforce_output_capacity(stage)
                budget.check("streaming export")
                state.completed_rows += len(rows)
                now = time.monotonic()
                if progress is not None and (now-state.last_update >= 1 or state.completed_rows == state.total_rows):
                    remaining = (now-state.started)*(state.total_rows-state.completed_rows)/max(1, state.completed_rows)
                    progress(GenerationProgress(spec_sha256=state.fingerprint, phase='generating',
                        rows_completed=state.completed_rows, rows_total=state.total_rows, elapsed_seconds=now-state.started,
                        remaining_seconds_low=remaining*.65, remaining_seconds_high=remaining*1.5))
                    state.last_update = now
            if spec.generation_settings.output_format == OutputFormat.JSON:
                binary.write(b'\n]' if count else b']')
        finally:
            # Closing the iterator reaps processes even if writing or checks fail.
            if batches is not None:
                batches.close()
            if parquet is not None:
                parquet.close()
            if handle is not None:
                handle.flush()
                handle.detach()
    if count != entity.row_count:
        raise ValueError("streamed row count mismatch")
    state.actual_bytes += path.stat().st_size
    return count
