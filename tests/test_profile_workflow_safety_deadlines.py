"""The caller's deadline stops safety scans of fictional profile metadata."""

from __future__ import annotations

import csv
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from test_data_agent import DatasetProfile, safety
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.core.privacy import LocalCategoryField
from test_data_agent.io import workflows


def _profile(*fields: dict[str, Any]) -> DatasetProfile:
    return DatasetProfile.model_validate({
        "source_type": "json_profile",
        "entities": [{"name": "widgets", "row_count": 24, "fields": fields}],
    })


def _categorical(names: list[str], options: list[str]) -> DatasetProfile:
    return _profile(*[
        {
            "name": name, "data_type": "string", "null_ratio": 0.0,
            "distribution": {
                "kind": "categorical",
                "categories": [{"value": value, "count": 24 // len(options)} for value in options],
            },
        }
        for name in names
    ])


@pytest.mark.parametrize("route", ["profile_csv", "infer_spec"])
@pytest.mark.parametrize(("fields", "categories"), [(12, 1), (1, 12), (1, 1)])
def test_artifact_workflow_stops_at_expired_profile_detector(
    route: str, fields: int, categories: int, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    names = [f"label_{index}" for index in range(fields)]
    options = [f"group_{chr(97 + index)}" for index in range(categories)]
    clock = [0.0]
    budget = GenerationBudget(1.0, clock=lambda: clock[0])
    calls: list[float] = []
    real_detector = safety.infer_category_value_signal

    def detect(value: Any) -> Any:
        calls.append(clock[0])
        outcome = real_detector(value)
        clock[0] = 2.0
        return outcome

    monkeypatch.setattr(safety, "infer_category_value_signal", detect)
    if route == "profile_csv":
        source = tmp_path / "source.csv"
        with source.open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(names)
            writer.writerows([[value] * fields for value in options * 2])
        original = source.read_bytes()
        monkeypatch.setenv("TEST_DATA_AGENT_MAX_LOCAL_PROFILE_SECONDS", "1")
        monkeypatch.setattr(workflows, "generation_budget_for_invocation", lambda **kwargs: budget)
        with pytest.raises(GenerationLimitError) as caught:
            workflows.write_csv_profile_artifact(
                source, output_path=tmp_path / "profile.json", table_name="widgets",
                local_category_fields=tuple(LocalCategoryField(entity="widgets", field=name) for name in names),
            )
        assert source.read_bytes() == original
        assert list(tmp_path.iterdir()) == [source]
    else:
        with pytest.raises(GenerationLimitError) as caught:
            workflows.infer_dataset_spec_artifact(
                _categorical(names, options), output_path=tmp_path / "spec.json", budget=budget,
            )
        assert list(tmp_path.iterdir()) == []

    assert calls == [0.0]
    assert "dataset profile safety" in str(caught.value) and options[0] not in str(caught.value)
    assert budget._rule_evaluations == 0


@pytest.mark.parametrize("kind", ["masked_pattern", "numeric_summary"])
def test_profile_safety_refuses_a_late_classifier_result(
    kind: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    if kind == "masked_pattern":
        profile = _profile({
            "name": "secret_label", "data_type": "string", "sensitive": True,
            "distribution": {"kind": "masked_patterns", "patterns": [{"pattern": "text_len_7", "count": 24}]},
        })

        def expired_match(_value: str) -> None:
            clock[0] = 2.0

        monkeypatch.setattr(safety, "_TEXT_LENGTH_PATTERN", SimpleNamespace(fullmatch=expired_match))
    else:
        profile = _profile({
            "name": "quantity", "data_type": "integer",
            "distribution": {"kind": "numeric", "min_value": 1, "max_value": 24},
        })

        def expired_numeric(_distribution: Any) -> bool:
            clock[0] = 2.0
            return True

        monkeypatch.setattr(safety, "has_sensitive_numeric_summary", expired_numeric)

    with pytest.raises(GenerationLimitError, match="dataset profile safety"):
        safety.assert_profile_safe(profile, budget=budget)
    assert clock[0] == 2.0
