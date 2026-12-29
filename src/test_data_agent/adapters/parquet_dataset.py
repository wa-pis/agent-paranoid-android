"""Parquet metadata adapters for DatasetProfile and DatasetSpec."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field
import hashlib
import math
import os
from pathlib import Path
from decimal import Decimal
from typing import Any, BinaryIO

from test_data_agent.core.dataset import DatasetProfile, DatasetSpec
from test_data_agent.core.limits import (
    InputLimitError, enforce_input_files, enforce_input_file_size,
    enforce_parquet_metadata_limits, max_total_input_bytes,
)
from test_data_agent.core.parquet_limits import inspect_parquet_batch
from test_data_agent.core.privacy import infer_sensitive_from_name, infer_source_value_signal
from test_data_agent.csv_profiler import CSVProfile, CSVColumnProfile
from test_data_agent.adapters.csv_file import csv_profile_to_dataset_profile
from test_data_agent.generation.planner import infer_dataset_spec
from test_data_agent.profiling.budget import LocalProfileBudget


class ParquetDependencyError(RuntimeError):
    """The optional Parquet reader could not be imported."""


def parquet_file_to_dataset_spec(
    path: Path,
    *,
    table_name: str | None = None,
    count: int | None = None,
    seed: int | None = None,
) -> DatasetSpec:
    spec = infer_dataset_spec(parquet_file_to_dataset_profile(path, table_name=table_name), count=count)
    if seed is not None:
        spec.generation_settings.seed = seed
    return spec


def dataset_profile_from_parquet(path: Path, table_name: str | None = None) -> DatasetProfile:
    return parquet_file_to_dataset_profile(path, table_name=table_name)


def dataset_spec_from_parquet(
    path: Path,
    *,
    table_name: str | None = None,
    count: int | None = None,
    seed: int | None = None,
) -> DatasetSpec:
    return parquet_file_to_dataset_spec(
        path,
        table_name=table_name,
        count=count,
        seed=seed,
    )


def parquet_file_to_dataset_profile(
    path: Path, table_name: str | None = None, *, source: BinaryIO | None = None,
    budget: LocalProfileBudget | None = None,
) -> DatasetProfile:
    """Profile Parquet from a path or an already opened regular file."""
    if budget is None:
        budget = LocalProfileBudget()
    budget.check_deadline("Parquet profiling preflight")
    try:
        import pyarrow.parquet as pq
    except ImportError as exc:
        raise ParquetDependencyError("Parquet adapters require pyarrow") from exc

    if source is None:
        enforce_input_files([path])
    else:
        size = os.fstat(source.fileno()).st_size
        enforce_input_file_size(path, size=size)
        if size > max_total_input_bytes():
            raise InputLimitError("Parquet input exceeds the total input byte limit")
    budget.check_deadline("Parquet input preflight")
    parquet_file = pq.ParquetFile(path if source is None else source, pre_buffer=False)
    budget.check_deadline("Parquet expanded-size metadata")
    metadata = parquet_file.metadata
    enforce_parquet_metadata_limits(
        metadata, label=f"Parquet {path.name!r}", check_deadline=budget.check_deadline,
    )
    arrow_schema = parquet_file.schema_arrow
    budget.check_deadline("Parquet field metadata")
    row_count = metadata.num_rows
    evidence = _inspect_parquet_columns(parquet_file, budget=budget)
    columns = []
    for index, arrow_field in enumerate(arrow_schema):
        budget.check_deadline("Parquet field metadata")
        null_count = _parquet_null_count(metadata, index, arrow_field.name, budget=budget)
        scalar_type = _scalar_arrow_type(arrow_field.type)
        data_type = _csv_data_type_from_arrow(scalar_type)
        columns.append(CSVColumnProfile(
            name=arrow_field.name,
            data_type=data_type,
            decimal_precision=scalar_type.precision if data_type == "decimal" else None,
            decimal_scale=scalar_type.scale if data_type == "decimal" else None,
            nullable=arrow_field.nullable,
            null_count=null_count,
            null_ratio=(round(null_count / row_count, 6) if row_count else 0.0)
            if null_count is not None else None,
            approx_distinct_count=None,
            sensitive=evidence[index].sensitive,
        ))
    budget.check_deadline("Parquet profile complete")
    profile = csv_profile_to_dataset_profile(CSVProfile(
        source_type="parquet", table=table_name or path.stem,
        row_count=row_count, columns=columns,
    ))
    profile.source_type = "parquet"
    entity = profile.entities[0]
    for result, observed in zip(entity.fields, evidence, strict=True):
        budget.check_deadline("Parquet distinct evidence")
        if observed.rows != row_count:
            raise InputLimitError("Parquet inspection row count is inconsistent")
        if observed.unknown:
            continue
        result.unique_ratio = len(observed.digests) / observed.non_null if observed.non_null else 0.0
        result.unique_ratio_kind = "lower_bound" if observed.overflow else "exact"
    # Distinct counts alone do not establish a semantic primary key or relationship.
    budget.check_deadline("Parquet profile complete")
    return profile


def _parquet_sensitive_columns(parquet_file: Any, *, budget: LocalProfileBudget | None = None) -> list[bool]:
    """Compatibility helper for the existing bounded sensitivity inspection."""
    return [item.sensitive for item in _inspect_parquet_columns(parquet_file, budget=budget)]


MAX_PARQUET_DISTINCT_DIGESTS = 10_000


@dataclass
class _ParquetColumnEvidence:
    sensitive: bool
    rows: int = 0
    non_null: int = 0
    digests: set[bytes] = field(default_factory=set, repr=False)
    overflow: bool = False
    unknown: bool = False


def _iter_profile_batches(parquet_file: Any, budget: LocalProfileBudget) -> Iterator[Any]:
    stage = "Parquet row-group read"
    budget.check_deadline(stage)
    for index in range(parquet_file.num_row_groups):
        budget.check_deadline(stage)
        # One iterator over the whole file can decode multiple groups in a single advance.
        batches = iter(parquet_file.iter_batches(batch_size=256, row_groups=[index]))
        while True:
            budget.check_deadline(stage)
            batch = next(batches, None)
            budget.check_deadline(stage)
            if batch is None:
                break
            yield batch
    budget.check_deadline(stage)


def _inspect_parquet_columns(
    parquet_file: Any, *, budget: LocalProfileBudget | None = None,
) -> list[_ParquetColumnEvidence]:
    """One bounded scan retains sensitivity and capped, private scalar digests."""
    budget = budget or LocalProfileBudget()
    budget.check_deadline("Parquet sensitivity inspection")
    schema = parquet_file.schema_arrow
    budget.check_deadline("Parquet sensitivity inspection")
    observations = [_ParquetColumnEvidence(infer_sensitive_from_name(item.name)) for item in schema]
    expanded = 0
    total_cells = 0
    for batch in _iter_profile_batches(parquet_file, budget):
        expanded, total_cells = inspect_parquet_batch(
            batch, decoded_bytes=expanded, total_cells=total_cells,
            check_deadline=budget.check_deadline,
        )
        for index, column in enumerate(batch.columns):
            for scalar in column:
                budget.check_deadline("Parquet sensitivity inspection")
                value = scalar.as_py()
                # Binary/composite content is unsupported evidence, not proof of safety.
                if isinstance(value, (bytes, list, tuple, dict)) or infer_source_value_signal(value):
                    observations[index].sensitive = True
                _observe_distinct(observations[index], value)
    budget.check_deadline("Parquet sensitivity inspection")
    return observations


def _observe_distinct(evidence: _ParquetColumnEvidence, value: Any) -> None:
    evidence.rows += 1
    if value is None:
        return
    evidence.non_null += 1
    if evidence.unknown:
        return
    if isinstance(value, (bytes, list, tuple, dict)) or (
        isinstance(value, float) and not math.isfinite(value)
    ) or (isinstance(value, Decimal) and not value.is_finite()):
        evidence.unknown = True
        evidence.digests.clear()
        return
    # Arrow fixes the scalar type per field; normalize signed floating zero.
    text = "0" if isinstance(value, (float, Decimal)) and value == 0 else str(value)
    encoded = f"{type(value).__name__}:{text}".encode("utf-8")
    digest = hashlib.sha256(encoded).digest()
    if digest in evidence.digests:
        return
    if len(evidence.digests) < MAX_PARQUET_DISTINCT_DIGESTS:
        evidence.digests.add(digest)
    else:
        evidence.overflow = True


def _parquet_null_count(
    metadata: Any, index: int, field_name: str, *, budget: LocalProfileBudget | None = None,
) -> int | None:
    """Use only complete, consistent flat-column row-group statistics."""
    check = (budget or LocalProfileBudget()).check_deadline
    stage = "Parquet null statistics"
    check(stage)
    missing = metadata is None or index >= metadata.num_columns
    check(stage)
    if missing:
        return None
    total = 0
    rows = 0
    for row_group_index in range(metadata.num_row_groups):
        check(stage)
        row_group = metadata.row_group(row_group_index)
        check(stage)
        group_rows = row_group.num_rows
        check(stage)
        column = row_group.column(index)
        check(stage)
        stats = column.statistics
        check(stage)
        matches = column.path_in_schema == field_name
        check(stage)
        available = matches and stats is not None and stats.has_null_count
        check(stage)
        if not available:
            return None
        count = stats.null_count
        check(stage)
        if type(count) is not int or count < 0 or count > group_rows:
            return None
        rows += group_rows
        total += count
    check(stage)
    complete = rows == metadata.num_rows
    check(stage)
    return total if complete and total <= rows else None


def _scalar_arrow_type(arrow_type: Any) -> Any:
    import pyarrow as pa

    while pa.types.is_dictionary(arrow_type):
        arrow_type = arrow_type.value_type
    return arrow_type


def _csv_data_type_from_arrow(arrow_type: object) -> str:
    import pyarrow as pa

    arrow_type = _scalar_arrow_type(arrow_type)
    if pa.types.is_decimal(arrow_type):
        return "decimal"
    if pa.types.is_integer(arrow_type):
        return "integer"
    if pa.types.is_floating(arrow_type):
        return "float"
    if pa.types.is_boolean(arrow_type):
        return "boolean"
    if pa.types.is_timestamp(arrow_type):
        return "datetime"
    if pa.types.is_date(arrow_type):
        return "date"
    return "string"
