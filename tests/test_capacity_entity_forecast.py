"""Fictional metadata characterizes the existing per-entity forecast boundary."""
from __future__ import annotations

import random

import pytest

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.field import FieldType
from test_data_agent.core.fingerprints import model_fingerprint
from test_data_agent.core.settings import OutputFormat
from test_data_agent.generation import capacity


def forecast_unchanged(spec, *, database="postgresql"):
    before = spec.model_dump_json()
    rng = random.getstate()
    try:
        result = capacity.estimate_capacity(spec, database=database)
        assert result.spec_sha256 == model_fingerprint(spec)
        return result
    finally:
        assert spec.model_dump_json() == before
        assert random.getstate() == rng


def flags_spec():
    return DatasetSpec.model_validate({"entities": [
        {"name": name, "row_count": 3, "fields": [
            {"name": f"{name}_flag", "data_type": "boolean"},
        ]} for name in ("alpha", "beta")
    ]})


@pytest.mark.parametrize("reverse", [False, True])
def test_mixed_known_unknown_layouts_keep_entity_order_and_unknown_total(reverse):
    spec = flags_spec()
    spec.entities[1].fields[0] = spec.entities[1].fields[0].model_copy(update={
        "data_type": FieldType.STRING, "distribution": {"min_length": 451, "max_length": 451},
    })
    if reverse:
        spec.entities.reverse()
    report = forecast_unchanged(spec)
    assert [item.entity for item in report.entities] == [item.name for item in spec.entities]
    layouts = {item.entity: item.postgres_table_bytes for item in report.entities}
    assert layouts["alpha"].expected == 8192
    assert layouts["beta"] is None
    assert report.postgres_table_bytes is None
    assert report.method == "metadata" and report.duration_seconds is None


@pytest.mark.parametrize("characters,known", [(600, True), (601, False)])
def test_utf8_category_boundary_keeps_file_arithmetic_and_physical_unknown(characters, known):
    spec = DatasetSpec.model_validate({"entities": [{"name": "labels", "row_count": 2,
        "fields": [{"name": "значение", "data_type": "string", "distribution": {
            "kind": "categorical", "categories": [{"value": "界" * characters, "count": 1}],
        }}]}], "generation_settings": {"output_format": "csv"}})
    report = forecast_unchanged(spec)
    assert report.file_bytes.expected == len("значение".encode()) + 3 + 2 * (3 * characters + 3)
    assert report.logical_database_bytes.expected == 2 * 3 * characters
    if known:
        assert report.postgres_table_bytes.model_dump() == {"low": 6553.6, "expected": 8192.0, "high": 12288.0}
    else:
        assert report.postgres_table_bytes is None


@pytest.mark.parametrize("fmt", ["csv", "json", "parquet"])
@pytest.mark.parametrize("mode,multiplier", [("valid", 1), ("load_test", 10)])
@pytest.mark.parametrize("seed", [0, 2**63 - 1])
@pytest.mark.parametrize("pool", [None, 2])
def test_identifier_forecast_retains_effective_counts_seed_pool_and_format(fmt, mode, multiplier, seed, pool):
    spec = DatasetSpec.model_validate({"entities": [{"name": "keys", "row_count": 3,
        "fields": [{"name": "key", "data_type": "integer", "is_identifier": True,
                    "distribution": {"kind": "synthetic_identifier", "pool_size": pool}}]}],
        "generation_settings": {"seed": seed, "mode": mode, "load_multiplier": 10, "output_format": fmt}})
    report = forecast_unchanged(spec)
    assert report.entities[0].rows == report.entities[0].cells == 3 * multiplier
    assert report.output_format == fmt and report.estimator_version == "2"
    assert (report.postgres_table_bytes is not None) is (seed == 0)


@pytest.mark.parametrize("magnitude,known", [(17, True), (18, False)])
def test_numeric_shape_int64_threshold_keeps_physical_unknown(magnitude, known):
    spec = DatasetSpec.model_validate({"entities": [{"name": "measures", "row_count": 2,
        "fields": [{"name": "quantity", "data_type": "integer", "distribution": {
            "kind": "numeric_shape", "max_abs_magnitude": magnitude,
            "has_negative": False, "has_positive": True,
        }}]}]})
    report = forecast_unchanged(spec)
    assert (report.entities[0].postgres_table_bytes is not None) is known


@pytest.mark.parametrize("status", ["inferred", "rejected"])
@pytest.mark.parametrize("parent_rows", [775806, 775807])
def test_scalable_reference_int64_guard_uses_parent_count_and_edge_status(status, parent_rows):
    spec = DatasetSpec.model_validate({"entities": [
        {"name": "children", "row_count": 3, "fields": [{"name": "parent_key", "data_type": "integer"}]},
        {"name": "parents", "row_count": parent_rows, "fields": [
            {"name": "key", "data_type": "integer", "is_identifier": True},
        ]},
    ], "relationships": [{"parent_entity": "parents", "parent_field": "key",
        "child_entity": "children", "child_field": "parent_key", "confidence": 1, "status": status}],
        "generation_settings": {"seed": (2**63 - 1) // 1_000_000, "output_format": "csv",
                                "execution_policy": {"engine": "scalable-relational-v1"}}})
    child = forecast_unchanged(spec).entities[0]
    assert child.file_bytes.expected == 13 + 3 * ((24 if status == "inferred" else 4) + 3)
    assert (child.postgres_table_bytes is not None) is (status == "rejected" or parent_rows == 775806)


@pytest.mark.parametrize("database", ["logical", "postgresql"])
def test_logical_mode_still_evaluates_postgres_metadata_guards(database):
    spec = flags_spec()
    spec.entities[0].fields[0] = spec.entities[0].fields[0].model_copy(update={
        "data_type": FieldType.STRING, "distribution": {
            "categories": [{"value": "fictional", "count": 1}], "max_length": "fictional-invalid-width",
        },
    })
    with pytest.raises(ValueError, match="^invalid literal for int"):
        forecast_unchanged(spec, database=database)


def test_field_width_failure_precedes_simultaneously_invalid_physical_guard():
    spec = flags_spec()
    spec.entities[0].fields[0] = spec.entities[0].fields[0].model_copy(update={
        "data_type": FieldType.DECIMAL, "distribution": {},
    })
    spec.entities[0].fields.append(spec.entities[1].fields[0].model_copy(update={
        "data_type": FieldType.STRING, "distribution": {
            "categories": [{"value": "fictional", "count": 1}], "max_length": "fictional-invalid-width",
        },
    }))
    with pytest.raises(KeyError) as caught:
        forecast_unchanged(spec, database="logical")
    assert caught.value.args == ("precision",)


def test_wide_value_short_circuit_does_not_skip_integer_guard():
    spec = flags_spec()
    spec.entities[0].fields[0] = spec.entities[0].fields[0].model_copy(update={
        "data_type": FieldType.STRING, "distribution": {"min_length": 451, "max_length": 451},
    })
    spec.entities[0].fields.append(spec.entities[1].fields[0].model_copy(update={
        "data_type": FieldType.INTEGER, "distribution": {
            "kind": "numeric_shape", "max_abs_magnitude": "fictional-invalid-magnitude",
        },
    }))
    with pytest.raises(TypeError, match="not supported"):
        forecast_unchanged(spec, database="logical")


@pytest.mark.parametrize("fmt,expected", [("csv", 2), ("json", 2), ("parquet", 2048)])
def test_empty_field_zero_row_metadata_keeps_existing_size_constants(fmt, expected):
    spec = flags_spec()
    spec.entities = [spec.entities[0].model_copy(update={"row_count": 0, "fields": []})]
    spec.generation_settings.output_format = fmt
    report = forecast_unchanged(spec)
    assert report.file_bytes.expected == expected
    assert report.logical_database_bytes.expected == 0
    assert report.postgres_table_bytes.expected == 0


@pytest.mark.parametrize("fail_first", [False, True])
def test_entity_model_is_validated_before_next_entity_width(monkeypatch, fail_first):
    events = []
    original_width, original_model = capacity.field_width, capacity.EntityCapacity

    def width(field, *args, **kwargs):
        events.append(("width", field.name))
        return original_width(field, *args, **kwargs)

    def entity_model(**values):
        events.append(("model", values["entity"]))
        if fail_first:
            raise ValueError("fictional entity model failure")
        return original_model(**values)

    monkeypatch.setattr(capacity, "field_width", width)
    monkeypatch.setattr(capacity, "EntityCapacity", entity_model)
    if fail_first:
        with pytest.raises(ValueError, match="^fictional entity model failure$"):
            forecast_unchanged(flags_spec())
        assert events == [("width", "alpha_flag"), ("model", "alpha")]
    else:
        forecast_unchanged(flags_spec())
        assert events == [("width", "alpha_flag"), ("model", "alpha"),
                          ("width", "beta_flag"), ("model", "beta")]


@pytest.mark.parametrize("database,fmt,message", [
    ("unsupported", OutputFormat.SQL, "supported database models are logical and postgresql; other physical layouts are unknown"),
    ("logical", OutputFormat.SQL, "capacity forecasts support csv, json and parquet"),
    ("logical", OutputFormat.CSV, "capacity estimation requires entities"),
])
def test_global_admission_errors_keep_priority(database, fmt, message):
    spec = flags_spec().model_copy(update={"entities": []})
    spec.generation_settings.output_format = fmt
    with pytest.raises(ValueError) as caught:
        forecast_unchanged(spec, database=database)
    assert str(caught.value) == message
