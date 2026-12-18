"""Workflow helpers for DatasetSpec-oriented CLI commands."""

from __future__ import annotations

import inspect
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Literal, cast

from pydantic import BaseModel

from test_data_agent.adapters import (
    csv_file_to_dataset_profile,
    csv_profile_to_dataset_profile,
)
from test_data_agent.adapters.parallel_generation import ParallelGenerationPolicy
from test_data_agent.csv_profiler import profile_csv_with_row_digests
from test_data_agent.core.dataset import DatasetProfile, DatasetSpec
from test_data_agent.core.field import FieldSpec
from test_data_agent.core.inference import InferenceOptions
from test_data_agent.core.generation_progress import GenerationProgress
from test_data_agent.rules.validation import BusinessValidationReport
from test_data_agent.rules.models import BusinessRules
from test_data_agent.rules.business_config import embed_configured_business_rules
from test_data_agent.core.limits import (
    GenerationBudget,
    enforce_output_capacity,
    enforce_output_folder_size,
    enforce_output_payload_size,
    enforce_row_count_limit,
    max_generation_count as configured_max_generation_count,
    max_local_profile_seconds,
)
from test_data_agent.core.privacy import LocalCategoryField
from test_data_agent.core.settings import GenerationMode, OutputFormat
from test_data_agent.generation.entity_generator import _generate_dataset_candidates, generate_dataset
from test_data_agent.generation.tiled_generator import ENGINE_VERSION
from test_data_agent.generation.limits import (
    estimate_dataset_output_bytes,
    estimate_field_output_bytes as estimate_field_output_bytes,
)
from test_data_agent.generation.planner import infer_dataset_spec
from test_data_agent.generation.relational import RelationalPlan
from test_data_agent.io.artifacts import (
    write_dataset_generation_artifacts,
    write_dataset_profile_artifact,
    write_dataset_spec_artifact,
    write_dataset_validation_report,
    write_generation_manifest,
    write_json_artifact,
)
from test_data_agent.io.path_policy import (
    PathIdentity,
    ensure_directory,
    make_staging_directory,
    path_identity,
    publish_directory,
    remove_tree,
    remove_tree_if_identity,
    replace_path,
)
from test_data_agent.io.writers import write_dataset_rows, write_single_entity_rows
from test_data_agent.io.streaming_csv import can_stream_csv, write_streaming_csv
from test_data_agent.safety import (
    assert_no_csv_folder_source_rows,
    assert_no_profiled_csv_rows,
    assert_profile_safe,
)
from test_data_agent.trino_work_budget import generation_budget_for_invocation
from test_data_agent.validation import DatasetValidationReport, validate_dataset
from test_data_agent.validation.reconciliation import (
    GenerationValidationError,
    _validate_generated_dataset,
    assert_generated_dataset_valid,
)


BusinessRulesApplier = Callable[..., Any | None]


class DatasetGenerationResult(BaseModel):
    seed: int
    output_format: OutputFormat
    mode: GenerationMode
    row_counts: dict[str, int]
    validation: DatasetValidationReport
    business_validation: Any | None = None
    synthetic: Literal[True] = True
    source_rows_copied: Literal[False] = False


@dataclass(frozen=True)
class _PreparedDatasetGeneration:
    spec: DatasetSpec
    seed: int
    output_format: OutputFormat
    use_streaming: bool
    combine_csv_validation: bool
    scalable_budget: GenerationBudget | None
    scalable_plan: RelationalPlan | None


def _prepare_dataset_generation(
    spec: DatasetSpec,
    *,
    output_format: OutputFormat | None,
    seed: int | None,
    count: int | None,
    mode: str | None,
    invalid_ratio: float | None,
    has_business_rules_applier: bool,
    has_source_folder: bool,
    streaming: ParallelGenerationPolicy | None,
) -> _PreparedDatasetGeneration:
    """Normalize a private spec copy before allocation or artifact I/O.

    Eligibility and row limits deliberately precede count/seed overrides and
    configured-rule embedding, retaining the existing admission order.
    """
    effective_spec = spec.model_copy(deep=True)
    if mode is not None or invalid_ratio is not None:
        apply_dataset_mode_options(
            effective_spec,
            mode=mode or effective_spec.generation_settings.mode.value,
            invalid_ratio=(
                (effective_spec.generation_settings.invalid_ratio
                 if mode is None or mode in {"mixed", "negative"} else 0.0)
                if invalid_ratio is None else invalid_ratio
            ),
        )
    if not effective_spec.entities:
        raise ValueError("dataset spec must contain at least one entity")
    effective_output_format = output_format or effective_spec.generation_settings.output_format
    execution_policy = effective_spec.generation_settings.execution_policy
    if streaming is not None and effective_output_format != OutputFormat.CSV:
        raise ValueError("streaming generation requires CSV output")
    if streaming is not None and execution_policy is not None:
        raise ValueError("select either tiled CSV streaming or a reviewed execution policy")
    use_streaming = bool(
        streaming is not None and not has_business_rules_applier
        and not has_source_folder and can_stream_csv(effective_spec)
    )
    combine_csv_validation = (
        effective_output_format == OutputFormat.CSV
        and effective_spec.generation_settings.mode == GenerationMode.VALID
        and not has_business_rules_applier and effective_spec.business_rules is None
        and not effective_spec.relational_scenarios
    )
    max_count = (
        execution_policy.max_rows if execution_policy is not None
        else streaming.max_rows if use_streaming and streaming is not None and streaming.max_rows is not None
        else max_generation_count()
    )
    if count is not None:
        if count < 1:
            raise ValueError("count must be positive")
        if count > max_count:
            raise ValueError(f"count must be <= {max_count}")
        for entity in effective_spec.entities:
            entity.row_count = count
    if effective_spec.generation_settings.mode == GenerationMode.LOAD_TEST:
        if count is None:
            for entity in effective_spec.entities:
                entity.row_count *= effective_spec.generation_settings.load_multiplier
        effective_spec.generation_settings.load_multiplier = 1
    scalable_budget = (
        generation_budget_for_invocation(max_seconds=execution_policy.max_seconds)
        if execution_policy is not None else None
    )
    scalable_plan = enforce_generation_row_count_limits(
        effective_spec, max_count=max_count, budget=scalable_budget,
    )
    effective_seed = effective_spec.generation_settings.seed if seed is None else seed
    if effective_seed is None:
        effective_seed = 0
    if effective_seed < 0:
        raise ValueError("seed must be non-negative")
    effective_spec.generation_settings.seed = effective_seed
    effective_spec.generation_settings.output_format = effective_output_format

    return _PreparedDatasetGeneration(
        spec=effective_spec,
        seed=effective_seed,
        output_format=effective_output_format,
        use_streaming=use_streaming,
        combine_csv_validation=combine_csv_validation,
        scalable_budget=scalable_budget,
        scalable_plan=scalable_plan,
    )


def generate_dataset_bundle(
    spec: DatasetSpec,
    *,
    output_folder: Path,
    output_format: OutputFormat | None = None,
    seed: int | None = None,
    count: int | None = None,
    mode: str | None = None,
    invalid_ratio: float | None = None,
    business_rules_applier: BusinessRulesApplier | None = None,
    overwrite: bool = False,
    profile: DatasetProfile | None = None,
    source_folder: Path | None = None,
    progress: Callable[[GenerationProgress], None] | None = None,
    streaming: ParallelGenerationPolicy | None = None,
) -> DatasetGenerationResult:
    if profile is not None:
        assert_profile_safe(profile)
    if source_folder is not None:
        ensure_folders_distinct(source_folder, output_folder)
    prepared = _prepare_dataset_generation(
        spec, output_format=output_format, seed=seed, count=count,
        mode=mode, invalid_ratio=invalid_ratio,
        has_business_rules_applier=business_rules_applier is not None,
        has_source_folder=source_folder is not None, streaming=streaming,
    )
    effective_spec = prepared.spec
    effective_seed = prepared.seed
    effective_output_format = prepared.output_format
    use_streaming = prepared.use_streaming
    combine_csv_validation = prepared.combine_csv_validation
    execution_policy = effective_spec.generation_settings.execution_policy

    if embed_configured_business_rules(effective_spec, business_rules_applier):
        business_rules_applier = None
    if execution_policy is not None:
        from test_data_agent.io.scalable import generate_scalable_bundle
        if business_rules_applier is not None:
            raise ValueError("scalable-v1 does not support callback business rules")
        return generate_scalable_bundle(effective_spec, output_folder=output_folder,
            seed=effective_seed, profile=profile, overwrite=overwrite, progress=progress,
            budget=prepared.scalable_budget, _admitted_plan=prepared.scalable_plan,
            check_batch=(lambda rows: assert_no_csv_folder_source_rows(source_folder, rows)) if source_folder is not None else None)
    if use_streaming:
        enforce_output_capacity(output_folder.parent)
        budget = generation_budget_for_invocation()
    else:
        budget = prepare_generation_budget(effective_spec, output_folder)
    embedded_reports: list[BusinessValidationReport] = []
    rows_by_entity: dict[str, list[dict[str, Any]]] = {}
    report: DatasetValidationReport | None = None
    if not use_streaming:
        generator = _generate_dataset_candidates if combine_csv_validation else generate_dataset
        rows_by_entity = generator(
            effective_spec, seed=effective_seed, budget=budget, business_reports=embedded_reports,
        )
    budget.check("dataset generation")
    business_report = (
        invoke_business_rules_applier(
            business_rules_applier,
            rows_by_entity,
            effective_seed,
            effective_spec,
            budget=budget,
        )
        if business_rules_applier is not None
        else None
    )
    business_report = business_report or (embedded_reports[0] if embedded_reports else None)
    budget.check("business rule application")
    if source_folder is not None:
        assert_no_csv_folder_source_rows(source_folder, rows_by_entity)
    if not use_streaming:
        if combine_csv_validation:
            report, _ = _validate_generated_dataset(rows_by_entity, effective_spec, budget=budget)
        else:
            assert_generated_dataset_valid(rows_by_entity, effective_spec, budget=budget)
    assert_business_report_valid(business_report, effective_spec.generation_settings.mode)
    temp_folder = make_temp_output_folder(output_folder)
    temp_identity = path_identity(temp_folder)
    try:
        if use_streaming:
            assert streaming is not None
            report = write_streaming_csv(
                effective_spec, output_folder=temp_folder, seed=effective_seed,
                policy=streaming, budget=budget,
            )
            row_counts = {entity.name: entity.row_count for entity in effective_spec.entities}
        else:
            write_dataset_rows(rows_by_entity, effective_output_format, temp_folder, spec=effective_spec, budget=budget)
            budget.check("dataset export")
            if not combine_csv_validation:
                report = validate_dataset(rows_by_entity, effective_spec, budget=budget)
            row_counts = {name: len(rows) for name, rows in rows_by_entity.items()}
        budget.check("dataset validation")
        assert report is not None
        generation_valid = report.valid and business_report_is_valid(
            business_report,
            effective_spec.generation_settings.mode,
        )
        if profile is not None:
            write_dataset_profile_artifact(profile, temp_folder / "profile.json")
        write_dataset_spec_artifact(effective_spec, temp_folder / "dataset_spec.yaml")
        write_dataset_validation_report(report, temp_folder)
        if business_report is not None:
            write_json_artifact(business_report, temp_folder / "business_validation_report.json")
        write_generation_manifest(
            effective_spec,
            seed=effective_seed,
            output_format=effective_output_format,
            row_counts=row_counts,
            validation_valid=generation_valid,
            business_report=business_report,
            output_folder=temp_folder,
            generator_algorithm_version=ENGINE_VERSION if use_streaming else None,
        )
        enforce_output_folder_size(temp_folder)
        budget.check("artifact publication")
        if overwrite:
            publish_directory(temp_folder, output_folder, overwrite=True)
        else:
            commit_temp_output_folder(temp_folder, output_folder)
    except BaseException:
        cleanup_failed_folder_publication(temp_folder, output_folder, temp_identity)
        raise
    return DatasetGenerationResult(
        seed=effective_seed,
        output_format=effective_output_format,
        mode=effective_spec.generation_settings.mode,
        row_counts=row_counts,
        validation=report,
        business_validation=business_report,
    )


def generate_dataset_artifacts(
    spec: DatasetSpec,
    *,
    output_folder: Path,
    output_format: OutputFormat | None = None,
    seed: int | None = None,
    count: int | None = None,
    mode: str | None = None,
    invalid_ratio: float | None = None,
    business_rules_applier: BusinessRulesApplier | None = None,
    overwrite: bool = False,
    streaming: ParallelGenerationPolicy | None = None,
) -> int:
    result = generate_dataset_bundle(
        spec,
        output_folder=output_folder,
        output_format=output_format,
        seed=seed,
        count=count,
        mode=mode,
        invalid_ratio=invalid_ratio,
        business_rules_applier=business_rules_applier,
        overwrite=overwrite,
        streaming=streaming,
    )
    return 0 if result_is_valid(result) else 1


def build_dataset_spec_from_profile(
    profile: DatasetProfile,
    *,
    count: int,
    seed: int,
    output_format: OutputFormat | None = None,
    mode: str = "valid",
    invalid_ratio: float = 0.0,
) -> DatasetSpec:
    assert_profile_safe(profile)
    spec = infer_dataset_spec(profile, count=count)
    spec.generation_settings.seed = seed
    if output_format is not None:
        spec.generation_settings.output_format = output_format
    apply_dataset_mode_options(spec, mode=mode, invalid_ratio=invalid_ratio)
    if spec.generation_settings.mode == GenerationMode.LOAD_TEST:
        spec.generation_settings.load_multiplier = 1
    enforce_generation_row_count_limits(spec)
    return spec


def infer_dataset_spec_artifact(
    profile: DatasetProfile,
    *,
    output_path: Path,
    count: int | None = None,
    entity_counts: dict[str, int] | None = None,
    max_total_rows: int | None = None,
    decimal_fields: dict[str, FieldSpec] | None = None,
    business_rules: BusinessRules | None = None,
    inference_options: InferenceOptions | None = None,
    budget: GenerationBudget | None = None,
    overwrite: bool = True,
) -> DatasetSpec:
    budget = budget if budget is not None else generation_budget_for_invocation()
    budget.check("spec inference preflight")
    assert_profile_safe(profile)
    budget.check("spec profile safety")
    spec = infer_dataset_spec(
        profile, count=count, decimal_fields=decimal_fields,
        entity_counts=entity_counts, max_total_rows=max_total_rows, inference_options=inference_options,
    )
    budget.check("spec planning")
    if business_rules is not None:
        from test_data_agent.rules.contract import validate_business_rules_for_spec
        validate_business_rules_for_spec(business_rules, spec)
        spec.business_rules = business_rules
        budget.check("spec business rules")
    write_dataset_spec_artifact(spec, output_path, budget=budget, overwrite=overwrite)
    return spec


def write_csv_profile_artifact(
    input_path: Path,
    *,
    output_path: Path,
    table_name: str | None = None,
    local_category_fields: tuple[LocalCategoryField, ...] = (),
) -> DatasetProfile:
    ensure_paths_distinct(input_path, output_path)
    require_output_suffix(output_path, {".json"}, "profile output")
    budget = generation_budget_for_invocation(max_seconds=max_local_profile_seconds())
    budget.check("CSV profile preflight")
    profile = csv_file_to_dataset_profile(
        input_path,
        table_name=table_name,
        local_category_fields=local_category_fields,
        budget=budget,
    )
    assert_profile_safe(profile)
    write_dataset_profile_artifact(profile, output_path, budget=budget)
    return profile


def generate_single_entity_profile_artifacts(
    profile: DatasetProfile,
    spec: DatasetSpec,
    *,
    output_path: Path,
    rows_by_entity: dict[str, list[dict[str, Any]]] | None = None,
    business_report: Any | None = None,
    profile_artifact_name: str = "profile.json",
    budget: GenerationBudget | None = None,
    overwrite: bool = False,
) -> DatasetValidationReport:
    budget = budget or prepare_generation_budget(spec, output_path or Path.cwd())
    embedded_reports: list[BusinessValidationReport] = []
    rows_by_entity = rows_by_entity or generate_dataset(
        spec,
        seed=spec.generation_settings.seed or 0,
        budget=budget,
        business_reports=embedded_reports,
    )
    budget.check("dataset generation")
    assert_generated_dataset_valid(rows_by_entity, spec, budget=budget)
    business_report = business_report or (embedded_reports[0] if embedded_reports else None)
    assert_business_report_valid(business_report, spec.generation_settings.mode)
    report = validate_dataset(rows_by_entity, spec, budget=budget)
    budget.check("dataset validation")
    if output_path is None:
        write_single_entity_rows(rows_by_entity, spec.generation_settings.output_format, output_path, spec=spec, budget=budget)
        write_dataset_generation_artifacts(
            profile,
            spec,
            report,
            output_path,
            business_report=business_report,
            profile_artifact_name=profile_artifact_name,
            row_counts={name: len(rows) for name, rows in rows_by_entity.items()},
        )
        budget.check("artifact publication")
        return report

    temp_folder = make_temp_output_folder(output_path.parent / output_path.stem)
    temp_identity = path_identity(temp_folder)
    temp_output_path = temp_folder / output_path.name
    try:
        write_single_entity_rows(rows_by_entity, spec.generation_settings.output_format, temp_output_path, spec=spec, budget=budget)
        write_dataset_generation_artifacts(
            profile,
            spec,
            report,
            temp_output_path,
            business_report=business_report,
            profile_artifact_name=profile_artifact_name,
            row_counts={name: len(rows) for name, rows in rows_by_entity.items()},
        )
        enforce_output_folder_size(temp_folder)
        budget.check("artifact publication")
        commit_single_entity_bundle(
            temp_folder,
            output_path.parent,
            primary_output_name=output_path.name,
            overwrite=overwrite,
            budget=budget,
        )
    except BaseException:
        remove_tree(temp_folder, temp_identity)
        raise
    return report


def generate_dataset_from_profile_artifacts(
    profile: DatasetProfile,
    *,
    count: int,
    seed: int,
    output_path: Path,
    output_format: OutputFormat | None = None,
    mode: str = "valid",
    invalid_ratio: float = 0.0,
    business_rules_applier: BusinessRulesApplier | None = None,
    profile_artifact_name: str = "profile.json",
    overwrite: bool = False,
) -> tuple[DatasetValidationReport, Any | None]:
    spec = build_dataset_spec_from_profile(
        profile,
        count=count,
        seed=seed,
        output_format=output_format,
        mode=mode,
        invalid_ratio=invalid_ratio,
    )
    if len(spec.entities) != 1:
        if output_path is None:
            raise ValueError("multi-entity profile generation requires an output folder")
        result = generate_dataset_bundle(spec, output_folder=output_path, seed=seed,
                                         count=count, business_rules_applier=business_rules_applier,
                                         profile=profile, overwrite=overwrite)
        return result.validation, result.business_validation
    require_output_format_suffix(output_path, spec.generation_settings.output_format)
    if embed_configured_business_rules(spec, business_rules_applier):
        business_rules_applier = None
    budget = prepare_generation_budget(spec, output_path)
    embedded_reports: list[BusinessValidationReport] = []
    rows_by_entity = generate_dataset(
        spec,
        seed=spec.generation_settings.seed or 0,
        budget=budget,
        business_reports=embedded_reports,
    )
    budget.check("dataset generation")
    business_report = embedded_reports[0] if embedded_reports else None
    if business_rules_applier is not None:
        business_report = invoke_business_rules_applier(
            business_rules_applier,
            rows_by_entity,
            spec.generation_settings.seed or 0,
            spec,
            budget=budget,
        )
        budget.check("business rule application")
    report = generate_single_entity_profile_artifacts(
        profile,
        spec,
        output_path=output_path,
        rows_by_entity=rows_by_entity,
        business_report=business_report,
        profile_artifact_name=profile_artifact_name,
        budget=budget,
        overwrite=overwrite,
    )
    return report, business_report


def generate_dataset_from_csv_artifacts(
    input_path: Path,
    *,
    count: int,
    seed: int,
    output_path: Path,
    output_format: OutputFormat,
    table_name: str | None = None,
    mode: str = "valid",
    invalid_ratio: float = 0.0,
    business_rules_applier: BusinessRulesApplier | None = None,
    overwrite: bool = False,
    local_category_fields: tuple[LocalCategoryField, ...] = (),
) -> tuple[DatasetValidationReport, Any | None]:
    ensure_paths_distinct(input_path, output_path)
    require_output_format_suffix(output_path, output_format)
    csv_profile, source_rows = profile_csv_with_row_digests(
        input_path,
        table_name=table_name,
        local_category_fields=local_category_fields,
    )
    profile = csv_profile_to_dataset_profile(csv_profile)
    spec = build_dataset_spec_from_profile(
        profile,
        count=count,
        seed=seed,
        output_format=output_format,
        mode=mode,
        invalid_ratio=invalid_ratio,
    )
    if embed_configured_business_rules(spec, business_rules_applier):
        business_rules_applier = None
    budget = prepare_generation_budget(spec, output_path)
    embedded_reports: list[BusinessValidationReport] = []
    rows_by_entity = generate_dataset(spec, seed=seed, budget=budget, business_reports=embedded_reports)
    budget.check("dataset generation")
    business_report = embedded_reports[0] if embedded_reports else None
    if business_rules_applier is not None:
        business_report = invoke_business_rules_applier(
            business_rules_applier,
            rows_by_entity,
            seed,
            spec,
            budget=budget,
        )
        budget.check("business rule application")
    assert_no_profiled_csv_rows(
        source_rows,
        rows_by_entity[spec.entities[0].name],
        entity_name=spec.entities[0].name,
    )
    report = generate_single_entity_profile_artifacts(
        profile,
        spec,
        output_path=output_path,
        rows_by_entity=rows_by_entity,
        business_report=business_report,
        profile_artifact_name="csv_profile.json",
        budget=budget,
        overwrite=overwrite,
    )
    return report, business_report


def generate_dataset_review_artifacts(
    profile: DatasetProfile,
    spec: DatasetSpec,
    *,
    output_folder: Path,
    output_format: OutputFormat,
    seed: int,
    source_folder: Path | None = None,
) -> int:
    result = generate_dataset_bundle(spec, output_folder=output_folder,
                                     output_format=output_format, seed=seed,
                                     profile=profile, source_folder=source_folder)
    return 0 if result_is_valid(result) else 1


def assert_business_report_valid(report: Any | None, mode: GenerationMode) -> None:
    if mode not in {GenerationMode.MIXED, GenerationMode.NEGATIVE} and not business_report_is_valid(report, mode):
        raise GenerationValidationError("generated dataset failed business validation")


def business_report_is_valid(report: Any | None, mode: GenerationMode) -> bool:
    if report is None or mode in {GenerationMode.MIXED, GenerationMode.NEGATIVE}:
        return True
    return bool(report.valid)


def invoke_business_rules_applier(
    applier: BusinessRulesApplier,
    rows_by_entity: dict[str, list[dict[str, Any]]],
    seed: int,
    spec: DatasetSpec,
    *,
    budget: GenerationBudget | None = None,
) -> Any | None:
    signature = inspect.signature(applier)
    parameters = list(signature.parameters.values())
    positional = [
        parameter for parameter in parameters
        if parameter.kind in {
            inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD,
        }
    ]
    args = (rows_by_entity, seed, spec) if (
        len(positional) >= 3
        or any(parameter.kind == inspect.Parameter.VAR_POSITIONAL for parameter in parameters)
    ) else (rows_by_entity, seed)
    budget_parameter = signature.parameters.get("budget")
    kwargs = {"budget": budget} if (
        budget_parameter is not None
        and budget_parameter.kind == inspect.Parameter.KEYWORD_ONLY
    ) else {}
    return cast(Callable[..., Any], applier)(*args, **kwargs)


def result_is_valid(result: DatasetGenerationResult) -> bool:
    return result.validation.valid and business_report_is_valid(
        result.business_validation,
        result.mode,
    )


def apply_dataset_mode_options(spec: DatasetSpec, *, mode: str, invalid_ratio: float) -> None:
    if mode in {"mixed", "negative"}:
        if not 0.0 <= invalid_ratio <= 1.0:
            raise ValueError("--invalid-ratio must be between 0 and 1")
        spec.generation_settings.mode = GenerationMode(mode)
        spec.generation_settings.invalid_ratio = invalid_ratio
    elif invalid_ratio:
        raise ValueError(
            "the selected mode does not support a nonzero --invalid-ratio; "
            "omit --invalid-ratio or use --mode mixed or --mode negative"
        )
    else:
        spec.generation_settings.mode = GenerationMode(mode)
        spec.generation_settings.invalid_ratio = 0.0


def max_generation_count() -> int:
    return configured_max_generation_count()


def enforce_generation_row_count_limits(
    spec: DatasetSpec, *, max_count: int | None = None, budget: GenerationBudget | None = None,
) -> RelationalPlan | None:
    policy = spec.generation_settings.execution_policy
    plan = None
    if policy is not None:
        from test_data_agent.generation.scalable import check_scalable_spec
        if budget is None:
            budget = generation_budget_for_invocation(max_seconds=policy.max_seconds)
        plan = check_scalable_spec(spec, budget=budget)
        max_count = policy.max_rows
    for entity in spec.entities:
        try:
            enforce_row_count_limit(entity.row_count, max_count=max_count)
        except ValueError as exc:
            effective_max = max_generation_count() if max_count is None else max_count
            raise ValueError(f"entity row_count must be <= {effective_max}: {entity.name}; for supported independent tables, review an explicit finite execution_policy") from exc
    return plan


def prepare_generation_budget(spec: DatasetSpec, output_path: Path | None) -> GenerationBudget:
    target_folder = Path.cwd() if output_path is None else output_path
    if target_folder.suffix:
        target_folder = target_folder.parent
    enforce_output_capacity(target_folder)
    enforce_output_payload_size(
        estimate_dataset_output_bytes(spec),
        label="estimated generated data",
    )
    return generation_budget_for_invocation()


def make_temp_output_folder(output_folder: Path) -> Path:
    enforce_output_capacity(output_folder.parent)
    return make_staging_directory(output_folder)


def commit_temp_output_folder(temp_folder: Path, output_folder: Path) -> PathIdentity:
    return publish_directory(temp_folder, output_folder)


def commit_single_entity_bundle(
    temp_folder: Path,
    output_folder: Path,
    *,
    primary_output_name: str,
    overwrite: bool = False,
    budget: GenerationBudget | None = None,
) -> None:
    output_identity, output_created = ensure_directory(output_folder)
    staged_paths = sorted(
        temp_folder.iterdir(),
        key=lambda path: (path.name == "generation_manifest.json", path.name),
    )
    existing_paths = sorted(
        (path for path in output_folder.iterdir() if path != temp_folder),
        key=lambda path: path.name,
    )
    if existing_paths and not overwrite:
        if output_created:
            remove_tree_if_identity(output_folder, output_identity)
        raise ValueError(
            "single-entity output folder is not empty; use a new folder or "
            "--overwrite to replace the same bundle"
        )
    if existing_paths:
        _validate_existing_single_entity_bundle(
            output_folder,
            primary_output_name=primary_output_name,
            staged_names={path.name for path in staged_paths},
            existing_names={path.name for path in existing_paths},
        )
    collisions = [path for path in staged_paths if (output_folder / path.name).exists()]
    rollback_folder = temp_folder / ".rollback"
    rollback_identity, _ = ensure_directory(rollback_folder)
    temp_identity = path_identity(temp_folder)
    try:
        for path in collisions:
            if budget is not None:
                budget.check("bundle publication")
            destination = output_folder / path.name
            replace_path(destination, rollback_folder / path.name)
        for path in staged_paths:
            if budget is not None:
                budget.check("bundle publication")
            destination = output_folder / path.name
            replace_path(path, destination)
        if budget is not None:
            budget.check("bundle publication complete")
    except BaseException:
        for path in reversed(staged_paths):
            destination = output_folder / path.name
            backup = rollback_folder / path.name
            if not path.exists() and (destination.exists() or destination.is_symlink()):
                replace_path(destination, path)
            if backup.exists() or backup.is_symlink():
                replace_path(backup, destination)
        remove_tree(rollback_folder, rollback_identity)
        if output_created:
            remove_tree_if_identity(output_folder, output_identity)
        raise
    remove_tree(rollback_folder, rollback_identity)
    remove_tree(temp_folder, temp_identity)


def _validate_existing_single_entity_bundle(
    output_folder: Path,
    *,
    primary_output_name: str,
    staged_names: set[str],
    existing_names: set[str],
) -> None:
    from test_data_agent.io.artifacts import validate_generation_bundle

    if existing_names == {primary_output_name}:
        return
    try:
        manifest = validate_generation_bundle(output_folder)
        reproducibility = manifest.reproducibility
        if reproducibility is None:
            raise ValueError
        tracked_names = set(reproducibility.output_sha256)
        expected_names = tracked_names | {"generation_manifest.json"}
        if (
            primary_output_name not in tracked_names
            or existing_names != expected_names
            or staged_names != expected_names
        ):
            raise ValueError
    except (OSError, ValueError):
        raise ValueError(
            "--overwrite may replace only the same complete single-entity "
            "bundle; use a new output folder"
        ) from None


def cleanup_failed_folder_publication(
    temp_folder: Path,
    output_folder: Path,
    expected: PathIdentity,
) -> None:
    remove_tree_if_identity(temp_folder, expected)
    remove_tree_if_identity(output_folder, expected)


def ensure_paths_distinct(first: Path, second: Path) -> None:
    first, second = first.expanduser(), second.expanduser()
    if first.resolve(strict=False) == second.resolve(strict=False):
        raise ValueError("input and output paths must be different")
    if first.exists() and second.exists() and first.samefile(second):
        raise ValueError("input and output paths must be different")


def ensure_input_outside_output_folder(input_path: Path, output_folder: Path) -> None:
    input_path, output_folder = input_path.expanduser(), output_folder.expanduser()
    if (
        output_folder.absolute() in input_path.absolute().parents
        or output_folder.resolve(strict=False) in input_path.resolve(strict=False).parents
    ):
        raise ValueError("output folder must not contain the input business rules")


def ensure_rules_distinct_from_single_entity_output(
    rules_path: Path,
    output_path: Path | None,
    *,
    profile_artifact_name: str,
) -> None:
    output_folder = Path.cwd() if output_path is None else output_path.parent
    if output_path is not None:
        ensure_paths_distinct(rules_path, output_path)
    for artifact_name in (
        profile_artifact_name, "dataset_spec.json", "validation_report.json",
        "business_validation_report.json", "generation_manifest.json",
    ):
        ensure_paths_distinct(rules_path, output_folder / artifact_name)


def ensure_folders_distinct(source_folder: Path, output_folder: Path) -> None:
    if source_folder.resolve(strict=True) == output_folder.resolve(strict=False):
        raise ValueError("source and output folders must be different")


def ensure_empty_output_folder(output_folder: Path) -> None:
    if output_folder.exists() and not output_folder.is_dir():
        raise ValueError("generation output must be a folder")
    if output_folder.exists() and any(output_folder.iterdir()):
        raise ValueError("generation output folder must be empty")


def require_output_suffix(path: Path, allowed: set[str], label: str) -> None:
    if path.suffix.lower() not in allowed:
        expected = ", ".join(sorted(allowed))
        raise ValueError(f"{label} must use one of: {expected}")


def require_output_format_suffix(path: Path | None, output_format: OutputFormat) -> None:
    if path is None:
        return
    expected = f".{output_format.value}"
    if path.suffix.lower() != expected:
        raise ValueError(
            f"{output_format.value} output must use a {expected} suffix: {path.name}"
        )
