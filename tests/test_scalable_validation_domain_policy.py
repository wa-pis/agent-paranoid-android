"""The shared domain owner preserves streamed validation and admission order."""

from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import Any, Callable

import pytest

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.field import FieldType
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.io import scalable_validation
from test_data_agent.io.workflows import generate_dataset_bundle


DomainOwner = Callable[[DatasetSpec], dict[tuple[str, str], int]]


def _spec(fmt: str, *, key_type: str | None = "integer", linked: bool = False) -> DatasetSpec:
    return DatasetSpec.model_validate({
        "entities": [{
            "name": name, "row_count": 5,
            "primary_key": "last_id" if key_type is not None else None,
            "fields": [
                {"name": "other_id", "data_type": key_type or "integer", "is_identifier": True},
                {"name": "pooled_id", "data_type": "string", "is_identifier": True,
                 "distribution": {"kind": "synthetic_identifier", "pool_size": 3}},
                {"name": "maybe_id", "data_type": "string", "is_identifier": True,
                 "nullable": True, "null_ratio": 0.4},
                {"name": "flag", "data_type": "boolean", "nullable": True, "null_ratio": 0.4},
                {"name": "last_id", "data_type": key_type or "integer", "is_identifier": True},
                *([{"name": "alpha_id", "data_type": key_type, "is_identifier": True,
                    "nullable": True, "null_ratio": 0.4}] if linked and name == "zeta" else []),
            ],
        } for name in ("zeta", "alpha")],
        "relationships": ([{
            "parent_entity": "alpha", "parent_field": "last_id", "child_entity": "zeta",
            "child_field": "alpha_id", "confidence": 1, "status": "confirmed",
        }] if linked else []),
        "generation_settings": {
            "seed": 7, "output_format": fmt,
            "execution_policy": {
                "engine": "scalable-relational-v1" if linked else "scalable-v1",
                "batch_size": 2, "max_seconds": 30, "max_memory_bytes": 4 * 1024**3,
                "require_distinct_rows": key_type is not None,
            },
        },
    })


def _previous_domains(spec: DatasetSpec) -> dict[tuple[str, str], int]:
    """The former expression is the runtime differential oracle."""
    return {key: index for index, key in enumerate(sorted(
        (entity.name, field.name) for entity in spec.entities
        for field in entity.fields if field.is_identifier
    ))}


class _RecordingBudget(GenerationBudget):
    def __init__(self, events: list[tuple[Any, ...]]) -> None:
        self.now = 0.0
        self.events = events
        super().__init__(30, clock=lambda: self.now)

    def check(self, stage: str) -> None:
        self.events.append(("check", stage))
        super().check(stage)

    def consume_rule_work(self, count: int = 1) -> None:
        self.events.append(("work", count))
        super().consume_rule_work(count)


def _observe(
    original: DatasetSpec, folder: Path, owner: DomainOwner,
    monkeypatch: pytest.MonkeyPatch, *, change: str | None = None,
) -> tuple[tuple[Any, ...], list[tuple[Any, ...]]]:
    spec = original.model_copy(deep=True)
    events: list[tuple[Any, ...]] = []
    budget = _RecordingBudget(events)
    callbacks = 0
    rows = scalable_validation._rows
    identifier = scalable_validation.synthetic_identifier
    validate_batch = scalable_validation._validate_batch
    relational_rows = scalable_validation.validate_relational_rows
    resident_bytes = scalable_validation.resident_high_water_bytes

    def domains(current: DatasetSpec) -> dict[tuple[str, str], int]:
        result = owner(current)
        events.append(("domains", tuple(result.items())))
        return result

    def read_rows(path: Path, *args: Any, **kwargs: Any) -> Any:
        events.append(("reader", path.name))
        return rows(path, *args, **kwargs)

    def check_identifier(name: str, field: Any, ordinal: int, *args: Any, **kwargs: Any) -> Any:
        events.append(("key", name, field.name, ordinal, tuple(kwargs.items())))
        return identifier(name, field, ordinal, *args, **kwargs)

    def check_batch(batch: Any, name: str, *args: Any, **kwargs: Any) -> None:
        events.append(("mandatory start", name, len(batch)))
        validate_batch(batch, name, *args, **kwargs)
        events.append(("mandatory finish", name, len(batch)))

    def check_relational(*args: Any, **kwargs: Any) -> Any:
        events.append(("relational", args[2], kwargs["start"], len(args[3])))
        return relational_rows(*args, **kwargs)

    def check_memory() -> int:
        events.append(("rss",))
        return resident_bytes()

    def callback(values: dict[str, list[dict[str, Any]]]) -> None:
        nonlocal callbacks
        callbacks += 1
        events.append(("callback", deepcopy(values)))
        if callbacks != 1 or change is None:
            return
        entity = spec.entity("zeta")
        field = entity.field("last_id")
        if change == "rename":
            field.name = "renamed_id"
        elif change == "replace":
            entity.fields[entity.fields.index(field)] = field.model_copy(update={"data_type": FieldType.STRING})
        elif change == "switch_key":
            entity.primary_key = "other_id"
        elif change == "remove_key":
            entity.primary_key = None
        else:
            budget.now = 31.0

    with monkeypatch.context() as observed:
        observed.setattr(scalable_validation, "_identifier_domain_ordinals", domains)
        observed.setattr(scalable_validation, "_rows", read_rows)
        observed.setattr(scalable_validation, "synthetic_identifier", check_identifier)
        observed.setattr(scalable_validation, "_validate_batch", check_batch)
        observed.setattr(scalable_validation, "validate_relational_rows", check_relational)
        observed.setattr(scalable_validation, "resident_high_water_bytes", check_memory)
        try:
            report = scalable_validation.validate_scalable_bundle(spec, folder, check_batch=callback, budget=budget)
        except Exception as error:
            outcome = ("error", type(error), error.args, type(error.__cause__),
                       type(error.__context__), error.__suppress_context__)
        else:
            outcome = ("value", report.model_dump(mode="json"))
    return outcome, events


@pytest.mark.parametrize("fmt", ("csv", "json", "parquet"))
@pytest.mark.parametrize("linked,key_type", (
    (False, None), (False, "integer"), (False, "string"),
    (True, "integer"), (True, "string"),
))
def test_streamed_validation_matches_previous_domains_and_event_order(
    tmp_path: Path, fmt: str, linked: bool, key_type: str | None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    if fmt == "parquet":
        pytest.importorskip("pyarrow")
    spec = _spec(fmt, key_type=key_type, linked=linked)
    folder = tmp_path / "fictional-bundle"
    generated = generate_dataset_bundle(spec, output_folder=folder)
    original_spec = spec.model_dump_json()
    original_files = {path.name: path.read_bytes() for path in folder.iterdir()}
    expected = _observe(spec, folder, _previous_domains, monkeypatch)
    actual = _observe(spec, folder, scalable_validation._identifier_domain_ordinals, monkeypatch)

    assert actual == expected
    assert actual[0] == ("value", generated.validation.model_dump(mode="json"))
    events = actual[1]
    assert [event[0] for event in events].count("domains") == 1
    assert next(index for index, event in enumerate(events) if event[0] == "domains") < next(
        index for index, event in enumerate(events) if event[0] == "reader"
    )
    names = ("alpha", "zeta") if linked else ("zeta", "alpha")
    assert [(next(iter(event[1])), len(next(iter(event[1].values()))))
            for event in events if event[0] == "callback"] == [
        (name, size) for name in names for size in (2, 2, 1)
    ]
    assert bool([event for event in events if event[0] == "relational"]) is linked
    assert spec.model_dump_json() == original_spec
    assert {path.name: path.read_bytes() for path in folder.iterdir()} == original_files


@pytest.mark.parametrize("change", ("rename", "replace", "switch_key", "remove_key", "expire"))
def test_live_callback_edits_preserve_errors_keys_and_original_budget(
    tmp_path: Path, change: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    spec = _spec("json")
    folder = tmp_path / "fictional-bundle"
    generate_dataset_bundle(spec, output_folder=folder)
    original_files = {path.name: path.read_bytes() for path in folder.iterdir()}
    expected = _observe(spec, folder, _previous_domains, monkeypatch, change=change)
    actual = _observe(spec, folder, scalable_validation._identifier_domain_ordinals, monkeypatch, change=change)

    assert actual == expected
    if change in {"switch_key", "remove_key"}:
        assert actual[0][0] == "value"
        assert len([event for event in actual[1] if event[0] == "callback"]) == 6
    else:
        error_type = GenerationLimitError if change == "expire" else ValueError
        assert actual[0][0:2] == ("error", error_type)
        assert len([event for event in actual[1] if event[0] == "callback"]) == 1
    assert {path.name: path.read_bytes() for path in folder.iterdir()} == original_files


@pytest.mark.parametrize("gate", ("plan", "manifest", "size", "binding", "required_hashes", "inventory"))
def test_original_admission_failures_precede_domain_preparation(
    tmp_path: Path, gate: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    spec = _spec("json")
    folder = tmp_path / "fictional-bundle"
    generate_dataset_bundle(spec, output_folder=folder)

    def unexpected_domains(current: DatasetSpec) -> dict[tuple[str, str], int]:
        pytest.fail("domains were prepared before existing admission completed")

    def reject(*args: Any, **kwargs: Any) -> Any:
        raise ValueError("fictional admission refusal")

    monkeypatch.setattr(scalable_validation, "_identifier_domain_ordinals", unexpected_domains)
    if gate == "plan":
        monkeypatch.setattr(scalable_validation, "check_scalable_spec", reject)
    elif gate == "manifest":
        monkeypatch.setattr(scalable_validation, "validate_generation_bundle", reject)
    elif gate == "size":
        monkeypatch.setattr(scalable_validation, "output_folder_size", lambda path: 8*1024**3)
    elif gate == "binding":
        spec.generation_settings.seed = 8
    elif gate == "required_hashes":
        manifest = scalable_validation.validate_generation_bundle(folder)
        assert manifest.reproducibility is not None
        hashes = dict(manifest.reproducibility.output_sha256)
        hashes.pop("validation_report.json")
        reproducibility = manifest.reproducibility.model_copy(update={"output_sha256": hashes})
        incomplete = manifest.model_copy(update={"reproducibility": reproducibility})
        monkeypatch.setattr(scalable_validation, "validate_generation_bundle", lambda path: incomplete)
    else:
        (folder / "fictional-extra.txt").write_text("synthetic extra")
    with pytest.raises(GenerationLimitError if gate == "size" else ValueError):
        scalable_validation.validate_scalable_bundle(spec, folder)
