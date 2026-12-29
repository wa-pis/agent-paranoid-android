"""The public bundle result stays shared and source-row-free across engines."""

from __future__ import annotations

from pathlib import Path
import pickle

import pytest
from pydantic import ValidationError

import test_data_agent
from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.io import DatasetGenerationResult
from test_data_agent.io.generation_result import DatasetGenerationResult as SharedResult
from test_data_agent.io.workflows import (
    DatasetGenerationResult as WorkflowResult,
    generate_dataset_bundle,
)


def test_generation_result_public_exports_share_one_class() -> None:
    assert DatasetGenerationResult is WorkflowResult
    assert DatasetGenerationResult is test_data_agent.DatasetGenerationResult
    assert DatasetGenerationResult is SharedResult
    assert DatasetGenerationResult.__module__ == "test_data_agent.io.workflows"


def test_generation_result_retains_the_historical_pickle_type_reference() -> None:
    result = DatasetGenerationResult.model_validate({
        "seed": 7, "output_format": "csv", "mode": "valid",
        "row_counts": {"widgets": 2}, "validation": {"valid": True, "sections": []},
    })
    # Only this locally constructed fictional metadata object is deserialized.
    payload = pickle.dumps(result, protocol=4)
    assert b"test_data_agent.io.workflows" in payload
    assert b"test_data_agent.io.generation_result" not in payload
    restored = pickle.loads(payload)
    assert type(restored) is DatasetGenerationResult
    assert restored.model_dump() == result.model_dump()


def test_generation_result_metadata_schema_preserves_origin_literals() -> None:
    assert list(DatasetGenerationResult.model_fields) == [
        "seed", "output_format", "mode", "row_counts", "validation",
        "business_validation", "synthetic", "source_rows_copied",
    ]
    schema = DatasetGenerationResult.model_json_schema()
    assert schema["required"] == ["seed", "output_format", "mode", "row_counts", "validation"]
    assert schema["properties"]["synthetic"]["const"] is True
    assert schema["properties"]["source_rows_copied"]["const"] is False


@pytest.mark.parametrize("origin", [{"synthetic": False}, {"source_rows_copied": True}])
def test_generation_result_rejects_an_incorrect_origin(origin: dict[str, bool]) -> None:
    with pytest.raises(ValidationError):
        DatasetGenerationResult.model_validate({
            "seed": 7, "output_format": "csv", "mode": "valid",
            "row_counts": {"widgets": 2}, "validation": {"valid": True, "sections": []},
            **origin,
        })


@pytest.mark.parametrize("engine", [None, "scalable-v1", "scalable-relational-v1"])
def test_every_bundle_engine_returns_the_public_result(tmp_path: Path, engine: str | None) -> None:
    spec = DatasetSpec.model_validate({
        "entities": [{
            "name": "widgets", "row_count": 2, "primary_key": "widget_id",
            "fields": [{"name": "widget_id", "data_type": "integer", "is_identifier": True}],
        }],
        "generation_settings": {
            "seed": 7, "output_format": "csv",
            # Match scalable functional fixtures after earlier suite allocations.
            **({"execution_policy": {"engine": engine, "workers": 1, "batch_size": 1,
                                    "max_memory_bytes": 4 * 1024**3}}
               if engine is not None else {}),
        },
    })
    result = generate_dataset_bundle(spec, output_folder=tmp_path / "generated")
    assert type(result) is DatasetGenerationResult
    assert result.validation.valid
    assert result.row_counts == {"widgets": 2}
    assert result.synthetic is True
    assert result.source_rows_copied is False
    assert "rows" not in result.model_dump()
