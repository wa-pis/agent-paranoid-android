"""Streamed schema and key checks keep callback edits and failure priority."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.field import FieldType
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.io import scalable_validation
from test_data_agent.io.workflows import generate_dataset_bundle


def _spec(fmt: str, key_type: str | None = "integer") -> DatasetSpec:
    return DatasetSpec.model_validate({
        "entities": [{
            "name": name, "row_count": 5,
            "primary_key": "last_id" if key_type is not None else None,
            "fields": [
                {"name": "other_id", "data_type": key_type or "integer", "is_identifier": True},
                {"name": "标记", "data_type": "boolean"},
                {"name": "last_id", "data_type": key_type or "integer", "is_identifier": True},
            ],
        } for name in ("parcels", "warehouses")],
        "generation_settings": {
            "seed": 7, "output_format": fmt,
            "execution_policy": {
                "engine": "scalable-v1", "batch_size": 2,
                "max_memory_bytes": 4 * 1024**3,
                "require_distinct_rows": key_type is not None,
            },
        },
    })


@pytest.mark.parametrize("fmt", ["csv", "json", "parquet"])
@pytest.mark.parametrize("key_type", [None, "integer", "string"])
def test_streamed_field_order_key_domains_and_partial_batches(
    tmp_path: Path, fmt: str, key_type: str | None,
) -> None:
    if fmt == "parquet":
        pytest.importorskip("pyarrow")
    spec = _spec(fmt, key_type)
    folder = tmp_path / "bundle"
    generated = generate_dataset_bundle(spec, output_folder=folder)
    original_spec = spec.model_dump_json()
    original_files = {path.name: path.read_bytes() for path in folder.iterdir()}
    consumed: list[tuple[str, int]] = []

    def check(values: dict[str, list[dict[str, Any]]]) -> None:
        consumed.extend((name, len(rows)) for name, rows in values.items())

    report = scalable_validation.validate_scalable_bundle(spec, folder, check_batch=check)

    assert report == generated.validation
    assert consumed == [(name, size) for name in ("parcels", "warehouses") for size in (2, 2, 1)]
    assert spec.model_dump_json() == original_spec
    assert {path.name: path.read_bytes() for path in folder.iterdir()} == original_files


@pytest.fixture
def json_bundle(tmp_path: Path) -> tuple[DatasetSpec, Path]:
    spec = _spec("json")
    folder = tmp_path / "bundle"
    generate_dataset_bundle(spec, output_folder=folder)
    return spec, folder


@pytest.mark.parametrize("change", ["rename", "replace", "switch_key", "remove_key"])
def test_validation_observes_spec_edits_after_each_callback(
    json_bundle: tuple[DatasetSpec, Path], monkeypatch: pytest.MonkeyPatch, change: str,
) -> None:
    spec, folder = json_bundle
    entity = spec.entities[0]
    original_files = {path.name: path.read_bytes() for path in folder.iterdir()}
    checked: list[str] = []
    calls = 0
    identifier = scalable_validation.synthetic_identifier

    def observe_identifier(name: str, field: Any, *args: Any, **kwargs: Any) -> Any:
        if name == "parcels":
            checked.append(field.name)
        return identifier(name, field, *args, **kwargs)

    def change_after_first_batch(values: dict[str, list[dict[str, Any]]]) -> None:
        nonlocal calls
        calls += 1
        if calls != 1:
            return
        if change == "rename":
            entity.fields[-1].name = "renamed_id"
        elif change == "replace":
            entity.fields[-1] = entity.fields[-1].model_copy(update={"data_type": FieldType.STRING})
        elif change == "switch_key":
            entity.primary_key = "other_id"
        else:
            entity.primary_key = None

    monkeypatch.setattr(scalable_validation, "synthetic_identifier", observe_identifier)
    if change in {"rename", "replace"}:
        message = ("streamed row schema mismatch" if change == "rename"
                   else "streamed synthetic key range or ordering is invalid")
        with pytest.raises(ValueError, match=f"^{message}$"):
            scalable_validation.validate_scalable_bundle(spec, folder, check_batch=change_after_first_batch)
        assert calls == 1
        assert checked == ["last_id"] * (2 if change == "rename" else 3)
    else:
        assert scalable_validation.validate_scalable_bundle(
            spec, folder, check_batch=change_after_first_batch,
        ).valid
        assert checked == ["last_id"] * 2 + (["other_id"] * 3 if change == "switch_key" else [])
        assert calls == 6
    assert {path.name: path.read_bytes() for path in folder.iterdir()} == original_files


def test_expired_next_row_precedes_callback_schema_or_key_edits(
    json_bundle: tuple[DatasetSpec, Path],
) -> None:
    spec, folder = json_bundle
    now = 0.0
    budget = GenerationBudget(10, clock=lambda: now)
    calls = 0

    def expire_and_rename(values: dict[str, list[dict[str, Any]]]) -> None:
        nonlocal now, calls
        calls += 1
        spec.entities[0].fields[-1].name = "renamed_id"
        now = 11.0

    with pytest.raises(GenerationLimitError, match="during streaming validation$"):
        scalable_validation.validate_scalable_bundle(spec, folder, check_batch=expire_and_rename, budget=budget)
    assert calls == 1
