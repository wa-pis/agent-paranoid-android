"""Generation option admission must precede allocation and preserve caller input."""

from pathlib import Path
from typing import Any

import pytest

from test_data_agent.adapters.parallel_generation import ParallelGenerationPolicy
from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.execution_policy import GenerationExecutionPolicy
from test_data_agent.core.limits import GenerationBudget
from test_data_agent.core.settings import GenerationMode, OutputFormat
from test_data_agent.io import workflows


class _ReachedGeneration(Exception):
    """Stop at the existing allocation boundary without producing artifacts."""


def _spec() -> DatasetSpec:
    return DatasetSpec.model_validate({
        "entities": [{
            "name": "records", "row_count": 3, "primary_key": "record_id",
            "fields": [{"name": "record_id", "data_type": "integer", "is_identifier": True}],
        }],
    })


@pytest.mark.parametrize(
    ("settings", "options", "expected"),
    [
        ({}, {}, (3, 0, "json", "valid", 0.0, 10)),
        ({"seed": 17}, {}, (3, 17, "json", "valid", 0.0, 10)),
        ({"seed": 17}, {"seed": 0}, (3, 0, "json", "valid", 0.0, 10)),
        ({"mode": "mixed", "invalid_ratio": 0.4}, {"mode": "negative"},
         (3, 0, "json", "negative", 0.4, 10)),
        ({"mode": "mixed", "invalid_ratio": 0.4}, {"mode": "valid"},
         (3, 0, "json", "valid", 0.0, 10)),
        ({"mode": "mixed", "invalid_ratio": 0.4}, {"invalid_ratio": 0.2},
         (3, 0, "json", "mixed", 0.2, 10)),
        ({"load_multiplier": 4}, {"mode": "load_test"}, (12, 0, "json", "load_test", 0.0, 1)),
        ({"load_multiplier": 4}, {"mode": "load_test", "count": 2},
         (2, 0, "json", "load_test", 0.0, 1)),
        ({}, {"mode": "edge", "count": 2, "seed": 7, "output_format": OutputFormat.CSV},
         (2, 7, "csv", "edge", 0.0, 10)),
    ],
)
def test_bundle_normalizes_options_without_mutating_caller(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    settings: dict[str, Any], options: dict[str, Any], expected: tuple[Any, ...],
) -> None:
    spec = _spec()
    for name, value in settings.items():
        setattr(spec.generation_settings, name, value)
    original = spec.model_dump(mode="json")
    observed: list[DatasetSpec] = []

    def capture(effective: DatasetSpec, output: Path | None) -> None:
        observed.append(effective)
        raise _ReachedGeneration

    monkeypatch.setattr(workflows, "prepare_generation_budget", capture)
    with pytest.raises(_ReachedGeneration):
        workflows.generate_dataset_bundle(spec, output_folder=tmp_path / "out", **options)

    effective = observed[0]
    actual = effective.generation_settings
    assert (effective.entities[0].row_count, actual.seed, actual.output_format,
            actual.mode, actual.invalid_ratio, actual.load_multiplier) == expected
    assert spec.model_dump(mode="json") == original
    assert effective is not spec
    assert effective.entities[0] is not spec.entities[0]
    assert effective.entities[0].fields[0] is not spec.entities[0].fields[0]
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize(
    ("kind", "options", "error"),
    [
        ("ordinary", {"count": 0, "seed": -1}, "count must be positive"),
        ("ordinary", {"count": 11, "seed": -1}, "count must be <= 10"),
        ("ordinary", {"mode": "valid", "invalid_ratio": 0.3, "count": 0},
         "the selected mode does not support a nonzero --invalid-ratio"),
        ("streaming", {"output_format": OutputFormat.JSON, "count": 0},
         "streaming generation requires CSV output"),
        ("both", {"output_format": OutputFormat.CSV, "count": 0},
         "select either tiled CSV streaming or a reviewed execution policy"),
        ("scalable", {"mode": "negative", "seed": -1},
         "scalable-v1 supports valid and edge modes only"),
    ],
)
def test_invalid_options_preserve_error_order_before_allocation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    kind: str, options: dict[str, Any], error: str,
) -> None:
    spec = _spec()
    if kind in {"both", "scalable"}:
        spec.generation_settings.execution_policy = GenerationExecutionPolicy(max_rows=20)
    if kind in {"both", "streaming"}:
        options = {**options, "streaming": ParallelGenerationPolicy()}
    original = spec.model_dump(mode="json")
    monkeypatch.setattr(workflows, "max_generation_count", lambda: 10)
    budget_for_invocation = workflows.generation_budget_for_invocation

    def fail_allocation(*args: Any, **kwargs: Any) -> None:
        pytest.fail("invalid generation options reached allocation or publication")

    def admission_budget(*, max_seconds: float | None = None) -> GenerationBudget:
        # Scalable eligibility checks its policy deadline before allocating output.
        policy = spec.generation_settings.execution_policy
        assert kind == "scalable" and policy is not None, "invalid options reached budget setup"
        assert max_seconds == policy.max_seconds
        return budget_for_invocation(max_seconds=max_seconds)

    monkeypatch.setattr(workflows, "generation_budget_for_invocation", admission_budget)
    for name in ("prepare_generation_budget", "make_temp_output_folder",
                 "generate_dataset", "_generate_dataset_candidates"):
        monkeypatch.setattr(workflows, name, fail_allocation)
    with pytest.raises(ValueError, match=error):
        workflows.generate_dataset_bundle(spec, output_folder=tmp_path / "out", **options)

    assert spec.model_dump(mode="json") == original
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("fallback", ["callback", "source", "mode"])
def test_streaming_override_does_not_expand_fallback_row_limit(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, fallback: str,
) -> None:
    spec = _spec()
    options: dict[str, Any] = {}
    if fallback == "callback":
        options["business_rules_applier"] = lambda *args: None
    elif fallback == "source":
        source = tmp_path / "source"
        source.mkdir()
        options["source_folder"] = source
    else:
        options["mode"] = "edge"
    monkeypatch.setattr(workflows, "max_generation_count", lambda: 10)

    with pytest.raises(ValueError, match="count must be <= 10"):
        workflows.generate_dataset_bundle(
            spec, output_folder=tmp_path / "out", output_format=OutputFormat.CSV,
            count=11, streaming=ParallelGenerationPolicy(max_rows=20), **options,
        )

    assert spec.entities[0].row_count == 3
    assert not (tmp_path / "out").exists()


def test_load_test_count_override_is_not_multiplied_and_seed_replays(tmp_path: Path) -> None:
    spec = _spec()
    spec.generation_settings.mode = GenerationMode.LOAD_TEST
    spec.generation_settings.load_multiplier = 4
    original = spec.model_dump(mode="json")
    first = tmp_path / "first"
    second = tmp_path / "second"

    results = [workflows.generate_dataset_bundle(spec, output_folder=output, count=2, seed=7)
               for output in (first, second)]

    assert [result.row_counts for result in results] == [{"records": 2}, {"records": 2}]
    assert (first / "records.json").read_bytes() == (second / "records.json").read_bytes()
    assert spec.model_dump(mode="json") == original
