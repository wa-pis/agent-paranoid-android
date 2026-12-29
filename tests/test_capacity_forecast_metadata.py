"""Independent metadata cases for the existing file-size forecast model."""

from __future__ import annotations

import pytest

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.generation.capacity import estimate_capacity


@pytest.mark.parametrize("fmt", ["csv", "json", "parquet"])
def test_forecast_uses_utf8_field_names_and_existing_null_weight(fmt: str) -> None:
    names = ["标记", "значение"]
    spec = DatasetSpec.model_validate({
        "entities": [{
            "name": "flags", "row_count": 3,
            "fields": [
                {"name": names[0], "data_type": "boolean", "nullable": True, "null_ratio": .5},
                {"name": names[1], "data_type": "boolean"},
            ],
        }],
        "generation_settings": {"output_format": fmt},
    })
    before = spec.model_dump_json()
    encoded_names = sum(len(name.encode("utf-8")) for name in names)
    expected = {
        "csv": encoded_names + 4 + 3 * (6.75 + 4),
        "json": 3 * (6.75 + encoded_names + 20 + 8) + 2,
        "parquet": 2048 + 3 * 1.5 * .65,
    }
    report = estimate_capacity(spec, database="postgresql")
    assert report.file_bytes.expected == expected[fmt]
    assert report.logical_database_bytes.expected == 4.5
    assert report.postgres_table_bytes is not None
    assert report.postgres_table_bytes.expected == 8192
    assert spec.model_dump_json() == before


@pytest.mark.parametrize("child_identifier", [False, True])
def test_relational_child_uses_the_existing_identifier_fallback_width(child_identifier: bool) -> None:
    spec = DatasetSpec.model_validate({
        "entities": [
            {"name": "children", "row_count": 31, "fields": [
                {"name": "parent_id", "data_type": "integer", "is_identifier": child_identifier},
            ]},
            {"name": "parents", "row_count": 12, "primary_key": "parent_id", "fields": [
                {"name": "parent_id", "data_type": "integer", "is_identifier": True},
            ]},
        ],
        "relationships": [{
            "parent_entity": "parents", "parent_field": "parent_id",
            "child_entity": "children", "child_field": "parent_id", "confidence": 1,
        }],
        "generation_settings": {"seed": 7, "output_format": "csv",
                                "execution_policy": {"engine": "scalable-relational-v1"}},
    })
    before = spec.model_dump_json()
    report = estimate_capacity(spec)
    assert [entity.entity for entity in report.entities] == ["children", "parents"]
    child = report.entities[0]
    assert child.file_bytes.expected == len("parent_id") + 3 + 31 * (24 + 3)
    assert child.logical_database_bytes.expected == 31 * 8
    assert spec.model_dump_json() == before
