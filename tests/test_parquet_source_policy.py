"""Parquet schema types use scalar Arrow meaning without reading column rows."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from test_data_agent.adapters.parquet_dataset import (
    dataset_profile_from_parquet,
    dataset_spec_from_parquet,
    parquet_file_to_dataset_profile,
    parquet_file_to_dataset_spec,
)
from test_data_agent.generation import generate_dataset


@pytest.mark.parametrize("entrypoint", [
    parquet_file_to_dataset_profile,
    dataset_profile_from_parquet,
    parquet_file_to_dataset_spec,
    dataset_spec_from_parquet,
])
def test_parquet_scalar_types_are_preserved_without_column_reads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, entrypoint: Any,
) -> None:
    cases = [
        ("integer_value", pa.int64(), "integer"),
        ("unsigned_value", pa.uint32(), "integer"),
        ("fractional_value", pa.float64(), "float"),
        ("decimal_value", pa.decimal128(12, 2), "float"),
        ("boolean_value", pa.bool_(), "boolean"),
        ("date_value", pa.date32(), "date"),
        ("timestamp_value", pa.timestamp("us", tz="UTC"), "datetime"),
        ("dictionary_value", pa.dictionary(pa.int8(), pa.string()), "string"),
        ("integer_dictionary", pa.dictionary(pa.int8(), pa.int32()), "integer"),
        ("list_value", pa.list_(pa.int64()), "string"),
        ("struct_value", pa.struct([("measure", pa.int64())]), "string"),
        ("map_value", pa.map_(pa.string(), pa.int64()), "string"),
        ("phone_count", pa.int64(), "integer"),
        ("access_token", pa.dictionary(pa.int8(), pa.string()), "string"),
    ]
    path = tmp_path / "records.parquet"
    pq.write_table(pa.Table.from_arrays(
        [pa.array([], type=arrow_type) for _, arrow_type, _ in cases],
        names=[name for name, _, _ in cases],
    ), path)

    def reject_rows(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("Parquet profiling must use schema metadata only")

    monkeypatch.setattr(pq, "read_table", reject_rows)
    for method in ("read", "read_row_group", "read_row_groups", "iter_batches", "scan_contents"):
        monkeypatch.setattr(pq.ParquetFile, method, reject_rows)

    result = entrypoint(path)
    entity = result.entity("records")
    for name, _, expected in cases:
        field = entity.field(name)
        assert field.data_type == expected, f"wrong physical type for {name}"
        assert field.semantic_type is None
        assert field.distribution == {}
    assert entity.field("phone_count").sensitive
    assert entity.field("access_token").sensitive


def test_parquet_spec_seed_override_stays_deterministic(tmp_path: Path) -> None:
    path = tmp_path / "records.parquet"
    pq.write_table(pa.table({"measure": pa.array([], type=pa.int64())}), path)

    first = dataset_spec_from_parquet(path, count=3, seed=17)
    second = dataset_spec_from_parquet(path, count=3, seed=17)

    assert first == second
    assert first.generation_settings.seed == 17
    assert first.entity("records").row_count == 3
    generated = generate_dataset(first, seed=first.generation_settings.seed)
    assert generated == generate_dataset(second, seed=second.generation_settings.seed)
    assert all(type(row["measure"]) is int for row in generated["records"])
