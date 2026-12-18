"""The artifact workflow's deadline reaches both safety scans inside planning."""

from pathlib import Path

import pytest

from test_data_agent import DatasetProfile, infer_dataset_spec, safety
from test_data_agent.core.inference import InferenceOptions
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.io.workflows import infer_dataset_spec_artifact


def _profile(fields: int, categories: int) -> DatasetProfile:
    return DatasetProfile.model_validate({
        "source_type": "json_profile",
        "entities": [{
            "name": "widgets", "row_count": 24,
            "fields": [{
                "name": f"label_{index}", "data_type": "string", "null_ratio": 0,
                "distribution": {
                    "kind": "categorical",
                    "categories": [
                        {"value": f"fictional_group_{chr(97 + candidate)}", "count": 24 // categories}
                        for candidate in range(categories)
                    ],
                },
            } for index in range(fields)],
        }],
    })


@pytest.mark.parametrize(("fields", "categories"), [(12, 1), (1, 12)])
@pytest.mark.parametrize("phase", ["profile", "built-spec"])
def test_expiry_inside_planner_stops_the_current_safety_scan(
    phase: str, fields: int, categories: int, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    profile = _profile(fields, categories)
    before = profile.model_dump()
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    budget.consume_rule_work(3)
    # The first full scan belongs to the artifact workflow. The next one is
    # the planner's profile check, followed by its conditional built-spec check.
    candidates = fields * categories
    expire_at = (1 if phase == "profile" else 2) * candidates + 1
    calls: list[float] = []
    detector = safety.infer_category_value_signal

    def expire(value: object) -> str | None:
        calls.append(clock[0])
        outcome = detector(value)
        if len(calls) == expire_at:
            clock[0] = 2.0
        return outcome

    monkeypatch.setattr(safety, "infer_category_value_signal", expire)
    with pytest.raises(GenerationLimitError) as caught:
        infer_dataset_spec_artifact(
            profile, output_path=tmp_path / "spec.json", budget=budget,
            inference_options=InferenceOptions(version="1") if phase == "built-spec" else None,
        )

    assert len(calls) == expire_at
    assert calls == [0.0] * expire_at
    stage = "dataset profile safety" if phase == "profile" else "dataset specification safety"
    assert stage in str(caught.value)
    assert "fictional_group_" not in str(caught.value)
    assert list(tmp_path.iterdir()) == []
    assert profile.model_dump() == before
    assert budget._rule_evaluations == 3


def test_timely_artifact_matches_direct_budgetless_planning(tmp_path: Path) -> None:
    profile = _profile(2, 3)
    options = InferenceOptions(version="1")
    expected = infer_dataset_spec(profile, inference_options=options)
    budget = GenerationBudget(1, clock=lambda: 0.0)
    budget.consume_rule_work(3)
    output = tmp_path / "spec.json"

    actual = infer_dataset_spec_artifact(profile, output_path=output, budget=budget, inference_options=options)

    assert actual.model_dump_json() == expected.model_dump_json()
    assert output.read_bytes() == expected.model_dump_json(indent=2).encode()
    assert budget._rule_evaluations == 3
