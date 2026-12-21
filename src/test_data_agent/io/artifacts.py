"""Persist generation artifacts for CLI workflows."""

from __future__ import annotations

from test_data_agent.io.csv_encoding import CSV_ENCODING

import hashlib
import importlib.metadata
import json
import platform
import re
from pathlib import Path, PurePosixPath
from typing import Any, Literal

from pydantic import BaseModel, Field, model_serializer
from faker.config import DEFAULT_LOCALE

from test_data_agent.core.dataset import DatasetProfile, DatasetSpec
from test_data_agent.core.fingerprints import model_fingerprint
from test_data_agent.core.limits import DeadlineBudget, GenerationBudget, max_input_file_bytes, max_output_bytes
from test_data_agent.core.settings import GenerationMode, OutputFormat, ValidationSettings
from test_data_agent.io.writers import (
    dataset_spec_to_json,
    dataset_spec_to_yaml,
    require_safe_artifact_name,
    write_bounded_text,
)
from test_data_agent.io.path_policy import open_regular_file
from test_data_agent.version import __version__


class BusinessValidationManifest(BaseModel):
    distribution_bounds_checked_count: int = Field(default=0, ge=0)
    distribution_bounds_violation_count: int = Field(default=0, ge=0)
    assigned_row_count: int = Field(default=0, ge=0)
    checked_formula_count: int = Field(default=0, ge=0)
    rules_sha256: str | None = None
    rule_count: int = Field(default=0, ge=0)
    rule_pass_count: int = Field(default=0, ge=0)
    rule_fail_count: int = Field(default=0, ge=0)
    valid: bool
    errors_truncated: bool = False
    expected_violation_count: int = Field(default=0, ge=0)
    observed_violation_count: int = Field(default=0, ge=0)
    unexpected_violation_count: int = Field(default=0, ge=0)
    missing_expected_violation_count: int = Field(default=0, ge=0)
    expectations_met: bool = True


class ReproducibilityEvidence(BaseModel):
    guarantee: Literal["same_environment_logical"] = "same_environment_logical"
    byte_identical_across_versions: Literal[False] = False
    python_implementation: str
    python_version: str
    dependencies: dict[str, str]
    dependencies_sha256: str
    normalized_dependencies: dict[str, str] = Field(default_factory=dict)
    normalized_dependencies_sha256: str | None = None
    locale: str
    serializer: str
    generator_algorithm_version: str
    output_sha256: dict[str, str]


class EffectiveRuleSetManifest(BaseModel):
    spec_sha256: str
    generation_mode: GenerationMode
    invalid_ratio: float = Field(ge=0.0, le=1.0)
    locale: str
    validation_settings: ValidationSettings
    relationship_count: int = Field(ge=0)
    constraint_count: int = Field(ge=0)
    distributed_field_count: int = Field(ge=0)
    business_rules_sha256: str | None = None
    business_rule_count: int = Field(default=0, ge=0)


class GenerationManifest(BaseModel):
    artifact_type: Literal["synthetic_dataset"] = "synthetic_dataset"
    package_version: str = __version__
    dataset_spec_schema_version: str
    spec_sha256: str
    seed: int
    output_format: OutputFormat
    row_counts: dict[str, int]
    validation_valid: bool
    business_validation: BusinessValidationManifest | None = None
    effective_rules: EffectiveRuleSetManifest | None = None
    reproducibility: ReproducibilityEvidence | None = None
    synthetic: Literal[True] = True
    source_rows_copied: Literal[False] = False
    entity_artifacts: dict[str, str] | None = Field(default=None)
    csv_encoding: Literal["backslash-null-v1"] | None = Field(default=None)
    generation_execution: dict[str, Any] | None = None

    @model_serializer(mode="wrap")
    def serialize_optional_fields(self, handler: Any) -> dict[str, Any]:
        payload: dict[str, Any] = handler(self)
        for name in ("entity_artifacts", "csv_encoding", "generation_execution"):
            if getattr(self, name) is None:
                payload.pop(name, None)
        return payload


def write_json_artifact(
    payload: Any, output: Path, *, budget: DeadlineBudget | None = None, overwrite: bool = True,
) -> None:
    if budget is not None:
        budget.check("JSON artifact serialization")
    if hasattr(payload, "model_dump_json"):
        text = payload.model_dump_json(indent=2)
    else:
        text = json.dumps(payload, indent=2, sort_keys=True, default=str)
    if budget is not None:
        budget.check("JSON artifact serialization")
    write_bounded_text(text, output, budget=budget, overwrite=overwrite)


def write_json_artifact_atomic(payload: Any, output: Path) -> None:
    write_json_artifact(payload, output)


def write_dataset_profile_artifact(
    profile: DatasetProfile, output: Path, *, budget: GenerationBudget | None = None,
    overwrite: bool = True,
) -> None:
    write_bounded_text(profile.model_dump_json(indent=2), output, budget=budget, overwrite=overwrite)


def write_dataset_spec_artifact(
    spec: DatasetSpec, output: Path, *, budget: GenerationBudget | None = None,
    overwrite: bool = True,
) -> None:
    if budget is not None:
        budget.check("spec serialization")
    if output.suffix.lower() == ".json":
        text = dataset_spec_to_json(spec)
    else:
        text = dataset_spec_to_yaml(spec)
    if budget is not None:
        budget.check("spec serialization")
    write_bounded_text(text, output, budget=budget, overwrite=overwrite)


def write_dataset_spec_artifact_atomic(spec: DatasetSpec, output: Path) -> None:
    write_dataset_spec_artifact(spec, output)


def write_dataset_generation_artifacts(
    profile: DatasetProfile,
    spec: DatasetSpec,
    report: Any,
    output: Path | None,
    business_report: Any | None = None,
    profile_artifact_name: str = "csv_profile.json",
    row_counts: dict[str, int] | None = None,
) -> None:
    require_safe_artifact_name(profile_artifact_name)
    artifact_dir = output.parent if output is not None else Path.cwd()
    write_bounded_text(profile.model_dump_json(indent=2), artifact_dir / profile_artifact_name)
    write_bounded_text(spec.model_dump_json(indent=2), artifact_dir / "dataset_spec.json")
    write_bounded_text(report.model_dump_json(indent=2), artifact_dir / "validation_report.json")
    if business_report is not None:
        write_bounded_text(
            business_report.model_dump_json(indent=2),
            artifact_dir / "business_validation_report.json",
        )
    write_generation_manifest(
        spec,
        seed=spec.generation_settings.seed or 0,
        output_format=spec.generation_settings.output_format,
        row_counts=row_counts or {entity.name: entity.row_count for entity in spec.entities},
        validation_valid=bool(
            report.valid
            and (
                business_report is None
                or spec.generation_settings.mode in {GenerationMode.MIXED, GenerationMode.NEGATIVE}
                or bool(business_report.valid)
            )
        ),
        business_report=business_report,
        output_folder=artifact_dir,
        entity_artifacts={spec.entities[0].name: output.name} if output is not None else None,
    )


def write_dataset_validation_report(report: Any, output_folder: Path) -> None:
    write_json_artifact(report, output_folder / "validation_report.json")


def write_generation_manifest(
    spec: DatasetSpec,
    *,
    seed: int,
    output_format: OutputFormat,
    row_counts: dict[str, int],
    validation_valid: bool,
    output_folder: Path,
    business_report: Any | None = None,
    entity_artifacts: dict[str, str] | None = None,
    generator_algorithm_version: str | None = None,
) -> GenerationManifest:
    spec_sha256 = dataset_spec_fingerprint(spec)
    business_validation = business_validation_manifest(business_report)
    manifest = GenerationManifest(
        generation_execution=(spec.generation_settings.execution_policy.model_dump()
                              if spec.generation_settings.execution_policy is not None else None),
        entity_artifacts=entity_artifacts,
        csv_encoding=CSV_ENCODING if output_format == OutputFormat.CSV else None,
        dataset_spec_schema_version=spec.schema_version,
        spec_sha256=spec_sha256,
        seed=seed,
        output_format=output_format,
        row_counts=row_counts,
        validation_valid=validation_valid,
        business_validation=business_validation,
        effective_rules=effective_rule_set_manifest(
            spec,
            spec_sha256=spec_sha256,
            business_validation=business_validation,
        ),
        reproducibility=reproducibility_evidence(
            spec, output_format, output_folder,
            generator_algorithm_version=generator_algorithm_version,
        ),
    )
    write_json_artifact(manifest, output_folder / "generation_manifest.json")
    return manifest


def effective_rule_set_manifest(
    spec: DatasetSpec,
    *,
    spec_sha256: str,
    business_validation: BusinessValidationManifest | None,
) -> EffectiveRuleSetManifest:
    return EffectiveRuleSetManifest(
        spec_sha256=spec_sha256,
        generation_mode=spec.generation_settings.mode,
        invalid_ratio=spec.generation_settings.invalid_ratio,
        locale=spec.generation_settings.locale or DEFAULT_LOCALE,
        validation_settings=spec.validation_settings.model_copy(deep=True),
        relationship_count=len(spec.relationships),
        constraint_count=len(spec.constraints),
        distributed_field_count=sum(
            bool(field.distribution)
            for entity in spec.entities
            for field in entity.fields
        ),
        business_rules_sha256=(
            business_validation.rules_sha256 if business_validation is not None else None
        ),
        business_rule_count=(
            business_validation.rule_count if business_validation is not None else 0
        ),
    )


def reproducibility_evidence(
    spec: DatasetSpec,
    output_format: OutputFormat,
    output_folder: Path,
    *,
    generator_algorithm_version: str | None = None,
) -> ReproducibilityEvidence:
    dependencies = {
        name: importlib.metadata.version(name)
        for name in ["Faker", "pydantic", "PyYAML"]
    }
    if output_format == OutputFormat.PARQUET:
        dependencies["pyarrow"] = importlib.metadata.version("pyarrow")
    dependency_payload = json.dumps(
        dependencies,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    normalized_dependencies = normalized_dependency_versions()
    normalized_dependency_payload = json.dumps(
        normalized_dependencies,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    serializer = (
        f"pyarrow-{dependencies['pyarrow']}"
        if output_format == OutputFormat.PARQUET
        else f"python-stdlib-{output_format.value}"
    )
    return ReproducibilityEvidence(
        python_implementation=platform.python_implementation(),
        python_version=platform.python_version(),
        dependencies=dependencies,
        dependencies_sha256=hashlib.sha256(dependency_payload).hexdigest(),
        normalized_dependencies=normalized_dependencies,
        normalized_dependencies_sha256=hashlib.sha256(
            normalized_dependency_payload
        ).hexdigest(),
        locale=spec.generation_settings.locale or DEFAULT_LOCALE,
        serializer=serializer,
        generator_algorithm_version=generator_algorithm_version or __version__,
        output_sha256=artifact_hashes(output_folder),
    )


def normalized_dependency_versions() -> dict[str, str]:
    required = ("Faker", "pydantic", "PyYAML")
    optional = (
        "pyarrow",
        "duckdb",
        "mcp",
        "sqlglot",
        "trino",
        "requests",
        "openai",
        "gigachat",
        "psycopg",
    )
    versions: dict[str, str] = {}
    for distribution in (*required, *optional):
        try:
            version = importlib.metadata.version(distribution)
        except importlib.metadata.PackageNotFoundError:
            if distribution in required:
                raise
            continue
        canonical_name = re.sub(r"[-_.]+", "-", distribution).lower()
        versions[canonical_name] = version
    return dict(sorted(versions.items()))


def artifact_hashes(output_folder: Path) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for path in sorted(output_folder.rglob("*")):
        if not path.is_file() or path.name == "generation_manifest.json":
            continue
        digest = hashlib.sha256()
        with open_regular_file(path) as handle:
            for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                digest.update(chunk)
        hashes[path.relative_to(output_folder).as_posix()] = digest.hexdigest()
    return hashes


def validate_generation_bundle(
    output_folder: Path, *, manifest_sha256: str | None = None,
) -> GenerationManifest:
    manifest_path = output_folder / "generation_manifest.json"
    try:
        with open_regular_file(manifest_path) as handle:
            limit = max_input_file_bytes()
            payload = handle.read(limit + 1)
        if len(payload) > limit:
            raise ValueError
        if manifest_sha256 is not None and hashlib.sha256(payload).hexdigest() != manifest_sha256:
            raise ValueError
        manifest = GenerationManifest.model_validate_json(payload)
        reproducibility = manifest.reproducibility
        if reproducibility is None:
            raise ValueError
        expected_hashes = reproducibility.output_sha256
        if not expected_hashes:
            raise ValueError
    except (OSError, ValueError):
        raise ValueError("generation bundle is incomplete or invalid") from None

    total_size = 0
    output_limit = max_output_bytes()
    for name, expected in expected_hashes.items():
        relative = PurePosixPath(name)
        if (
            relative.is_absolute()
            or not relative.parts
            or any(part in {"", ".", ".."} for part in relative.parts)
            or "\\" in name
        ):
            raise ValueError("generation bundle is incomplete or invalid")
        digest = hashlib.sha256()
        try:
            with open_regular_file(output_folder.joinpath(*relative.parts)) as handle:
                for chunk in iter(lambda: handle.read(1024 * 1024), b""):
                    total_size += len(chunk)
                    if total_size > output_limit:
                        raise ValueError
                    digest.update(chunk)
        except (OSError, ValueError):
            raise ValueError("generation bundle is incomplete or invalid") from None
        if digest.hexdigest() != expected:
            raise ValueError("generation bundle is incomplete or invalid")
    return manifest


def business_validation_manifest(
    report: Any | None,
) -> BusinessValidationManifest | None:
    if report is None:
        return None
    return BusinessValidationManifest(
        distribution_bounds_checked_count=getattr(report, "distribution_bounds_checked_count", 0),
        distribution_bounds_violation_count=getattr(report, "distribution_bounds_violation_count", 0),
        assigned_row_count=sum(getattr(result, "assigned_row_count", 0) for result in getattr(report, "results", [])),
        checked_formula_count=sum(getattr(result, "application", None) == "check" for result in getattr(report, "results", [])),
        rules_sha256=getattr(report, "rules_sha256", None),
        rule_count=int(getattr(report, "rule_count", 0)),
        rule_pass_count=int(getattr(report, "rule_pass_count", 0)),
        rule_fail_count=int(getattr(report, "rule_fail_count", 0)),
        valid=bool(report.valid),
        errors_truncated=any(
            bool(getattr(result, "errors_truncated", False))
            for result in getattr(report, "results", [])
        ),
        expected_violation_count=int(
            getattr(report, "expected_violation_count", 0)
        ),
        observed_violation_count=int(
            getattr(report, "observed_violation_count", 0)
        ),
        unexpected_violation_count=int(
            getattr(report, "unexpected_violation_count", 0)
        ),
        missing_expected_violation_count=int(
            getattr(report, "missing_expected_violation_count", 0)
        ),
        expectations_met=bool(getattr(report, "expectations_met", True)),
    )


def dataset_spec_fingerprint(spec: DatasetSpec) -> str:
    return model_fingerprint(spec)


def dataset_profile_fingerprint(profile: DatasetProfile) -> str:
    return model_fingerprint(profile)



def write_dataset_review_artifacts(
    profile: DatasetProfile,
    spec: DatasetSpec,
    report: Any,
    output_folder: Path,
) -> None:
    output_folder.mkdir(parents=True, exist_ok=True)
    write_dataset_profile_artifact(profile, output_folder / "profile.json")
    write_dataset_spec_artifact(spec, output_folder / "dataset_spec.yaml")
    write_dataset_validation_report(report, output_folder)
