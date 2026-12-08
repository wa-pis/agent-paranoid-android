"""Combined validation report."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from pydantic import BaseModel, Field

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.settings import GenerationMode, ValidationSettings
from test_data_agent.safety import SpecSafetyError, assert_spec_safe, validate_generated_row_privacy
from test_data_agent.validation.constraint_validator import validate_constraints
from test_data_agent.validation.relationship_validator import validate_relationships
from test_data_agent.validation.schema_validator import validate_schema
from test_data_agent.validation.values import normalize_dataset_values


class ValidationSection(BaseModel):
    name: str
    passed: int = 0
    failed: int = 0
    errors: list[str] = Field(default_factory=list)


class DatasetValidationReport(BaseModel):
    valid: bool
    sections: list[ValidationSection]
    settings: ValidationSettings = Field(default_factory=ValidationSettings)


def validate_dataset(rows_by_entity: dict[str, list[dict[str, Any]]], spec: DatasetSpec) -> DatasetValidationReport:
    settings = spec.validation_settings.model_copy(deep=True)
    rows_by_entity, input_errors = normalize_dataset_values(rows_by_entity, spec)
    return _validation_report(settings, _dataset_validators(rows_by_entity, spec, settings), input_errors)


def _dataset_validators(
    rows_by_entity: dict[str, list[dict[str, Any]]], spec: DatasetSpec,
    settings: ValidationSettings,
) -> list[tuple[str, bool, Callable[[], list[str]]]]:
    validators: list[tuple[str, bool, Callable[[], list[str]]]] = [
        ("schema", settings.validate_schema, lambda: validate_schema(rows_by_entity, spec)),
        (
            "relationships",
            settings.validate_relationships,
            lambda: validate_relationships(rows_by_entity, spec),
        ),
        (
            "constraints",
            settings.validate_constraints,
            lambda: validate_constraints(rows_by_entity, spec),
        ),
        ("privacy", settings.validate_privacy, lambda: validate_privacy(spec) or validate_generated_row_privacy(rows_by_entity, spec, parse_numeric_strings=True)),
    ]
    return validators


def _validation_report(
    settings: ValidationSettings,
    validators: list[tuple[str, bool, Callable[[], list[str]]]],
    input_errors: list[str],
) -> DatasetValidationReport:
    sections: list[ValidationSection] = []
    for name, enabled, validator in validators:
        if not enabled:
            continue
        result = section(name, input_errors or validator())
        sections.append(result)
        if settings.fail_fast and result.failed:
            break
    return DatasetValidationReport(
        valid=not any(item.failed for item in sections),
        sections=sections,
        settings=settings,
    )


def validate_privacy(spec: DatasetSpec) -> list[str]:
    try:
        assert_spec_safe(spec)
    except SpecSafetyError as exc:
        return [str(exc)]
    return []


def section(name: str, errors: list[str]) -> ValidationSection:
    return ValidationSection(name=name, passed=0 if errors else 1, failed=len(errors), errors=errors)


class GenerationValidationError(ValueError):
    """Raised when final rows cannot satisfy the requested generation contract."""


def assert_generated_dataset_valid(
    rows_by_entity: dict[str, list[dict[str, Any]]], spec: DatasetSpec,
) -> None:
    """Enforce invariants independently of optional validation report settings."""
    _validate_generated_mandatory(rows_by_entity, spec)


def _validate_generated_mandatory(
    rows_by_entity: dict[str, list[dict[str, Any]]], spec: DatasetSpec,
) -> None:
    assert_spec_safe(spec)
    if validate_generated_row_privacy(rows_by_entity, spec):
        raise GenerationValidationError("generated dataset failed post-solve privacy validation")
    if spec.generation_settings.mode in {GenerationMode.MIXED, GenerationMode.NEGATIVE}:
        return
    if validate_schema(rows_by_entity, spec):
        raise GenerationValidationError("generated dataset failed post-solve type validation")
    if validate_relationships(rows_by_entity, spec) or validate_constraints(rows_by_entity, spec):
        raise GenerationValidationError("generated dataset failed post-solve constraint validation")


def _validate_generated_dataset(
    rows_by_entity: dict[str, list[dict[str, Any]]], spec: DatasetSpec,
) -> tuple[DatasetValidationReport, dict[str, list[dict[str, Any]]]]:
    """Share mandatory checks only within this call, before rows can be mutated."""
    _validate_generated_mandatory(rows_by_entity, spec)
    settings = spec.validation_settings.model_copy(deep=True)
    normalized, input_errors = normalize_dataset_values(rows_by_entity, spec)
    # Raw privacy is stricter; other checks require unchanged normalized values.
    completed = {"privacy"}
    if normalized is rows_by_entity and spec.generation_settings.mode not in {
        GenerationMode.MIXED, GenerationMode.NEGATIVE,
    }:
        completed.update({"schema", "relationships", "constraints"})
    validators = [
        (name, enabled, (lambda: []) if name in completed else validator)
        for name, enabled, validator in _dataset_validators(normalized, spec, settings)
    ]
    return _validation_report(settings, validators, input_errors), normalized
