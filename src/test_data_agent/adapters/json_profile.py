"""JSON adapters for DatasetProfile and DatasetSpec inputs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pydantic import ValidationError

from test_data_agent.adapters.legacy_profile import (
    legacy_profile_to_dataset_profile,
    legacy_profile_to_dataset_spec,
)
from test_data_agent.core.dataset import (
    DatasetProfile,
    DatasetSpec,
    parse_dataset_spec_payload,
)
from test_data_agent.core.limits import GenerationBudget, read_limited_text
from test_data_agent.core.serialization import load_limited_json
from test_data_agent.generation.planner import infer_dataset_spec
from test_data_agent.migration import reject_removed_spec_payload


def load_json_payload(path: Path) -> dict[str, Any]:
    payload = load_limited_json(read_limited_text(path), label=f"JSON {path.name!r}")
    if not isinstance(payload, dict):
        raise ValueError("JSON adapter expects an object payload")
    return payload


def json_payload_to_dataset_profile(
    payload: dict[str, Any], *, budget: GenerationBudget | None = None,
) -> DatasetProfile:
    if "entities" in payload:
        return DatasetProfile.model_validate(payload)
    if "columns" in payload:
        source_type = str(payload.get("source_type", "json_profile"))
        return legacy_profile_to_dataset_profile(payload, source_type=source_type, budget=budget)
    raise ValueError("JSON payload does not match DatasetProfile or legacy profile shape")


def json_payload_to_dataset_spec(
    payload: dict[str, Any],
    *,
    count: int | None = None,
    seed: int | None = None,
) -> DatasetSpec:
    reject_removed_spec_payload(payload)
    if (
        "schema_version" in payload
        or "privacy_rules" in payload
        or "business_rules" in payload
        or "privacy_settings" in payload
        or "generation_settings" in payload
        or "validation_settings" in payload
    ):
        spec = parse_dataset_spec_payload(payload)
        if count is not None:
            for entity in spec.entities:
                entity.row_count = count
        if seed is not None:
            spec.generation_settings.seed = seed
        return spec
    if "entities" in payload:
        first_entity = payload["entities"][0] if payload["entities"] else {}
        if isinstance(first_entity, dict) and "primary_key_candidates" in first_entity:
            spec = infer_dataset_spec(DatasetProfile.model_validate(payload), count=count)
        else:
            spec = parse_dataset_spec_payload(payload)
            if count is not None:
                for entity in spec.entities:
                    entity.row_count = count
        if seed is not None:
            spec.generation_settings.seed = seed
        return spec
    if "columns" in payload:
        source_type = str(payload.get("source_type", "json_profile"))
        return legacy_profile_to_dataset_spec(payload, count=count, seed=seed, source_type=source_type)
    raise ValueError("JSON payload does not match DatasetSpec, DatasetProfile, or legacy profile shape")


def load_json_dataset_profile(path: Path) -> DatasetProfile:
    return json_payload_to_dataset_profile(load_json_payload(path))


def load_json_dataset_spec(
    path: Path,
    *,
    count: int | None = None,
    seed: int | None = None,
) -> DatasetSpec:
    return json_payload_to_dataset_spec(load_json_payload(path), count=count, seed=seed)


def load_profile_or_spec(
    path: Path, *, budget: GenerationBudget | None = None,
) -> DatasetProfile | DatasetSpec:
    payload = load_json_payload(path)
    reject_removed_spec_payload(payload)
    if (
        "schema_version" in payload
        or "privacy_rules" in payload
        or "business_rules" in payload
        or "privacy_settings" in payload
        or "generation_settings" in payload
        or "validation_settings" in payload
    ):
        return parse_dataset_spec_payload(payload)
    if "columns" in payload:
        return json_payload_to_dataset_profile(payload, budget=budget)
    if "source_type" in payload:
        try:
            return DatasetProfile.model_validate(payload)
        except ValidationError:
            if "columns" in payload:
                return json_payload_to_dataset_profile(payload, budget=budget)
            raise
    if "entities" in payload:
        first_entity = payload["entities"][0] if payload["entities"] else {}
        if isinstance(first_entity, dict) and "primary_key_candidates" in first_entity:
            return DatasetProfile.model_validate(payload)
        return parse_dataset_spec_payload(payload)
    return json_payload_to_dataset_profile(payload, budget=budget)
