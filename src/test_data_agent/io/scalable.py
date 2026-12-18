"""Bounded streaming publication for explicitly opted-in synthetic datasets."""
from __future__ import annotations

import multiprocessing
import time
from collections.abc import Callable, Generator
from pathlib import Path
from typing import TYPE_CHECKING

from test_data_agent.core.dataset import DatasetProfile, DatasetSpec
from test_data_agent.core.execution_policy import MAX_SCALABLE_JSON_ROW_CHARS
from test_data_agent.core.generation_progress import GenerationProgress
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError, enforce_output_capacity, enforce_output_folder_size
from test_data_agent.core.settings import OutputFormat, MAX_GENERATION_SEED
from test_data_agent.generation.relational import RelationalPlan
from test_data_agent.validation.relationship_validator import RelationshipMetrics
from test_data_agent.generation.scalable import RowTask, RowBatch, check_scalable_spec, generate_task, resident_high_water_bytes
from test_data_agent.io.artifacts import write_dataset_spec_artifact, write_dataset_profile_artifact, write_dataset_validation_report, write_generation_manifest, write_json_artifact
from test_data_agent.io.path_policy import make_staging_directory, discard_staging_directory, path_identity, publish_directory, remove_tree_if_identity
from test_data_agent.validation.reconciliation import DatasetValidationReport, ValidationSection, ValidationUtilityEvidence
from test_data_agent.core.fingerprints import model_fingerprint
from test_data_agent.io.scalable_writer import BatchCheck, ScalableWriteState, write_scalable_entity
from test_data_agent.io.scalable_writer import _LimitedWriter as _LimitedWriter


from test_data_agent.trino_work_budget import generation_budget_for_invocation, current_query_work_budget

if TYPE_CHECKING:
    from test_data_agent.io.workflows import DatasetGenerationResult


BeforePublish = Callable[[Path, DatasetValidationReport], None]


def _batches(spec: DatasetSpec, index: int, seed: int, budget: GenerationBudget, plan: RelationalPlan | None = None) -> Generator[RowBatch, None, None]:
    policy = spec.generation_settings.execution_policy
    assert policy is not None
    tasks = (RowTask(spec, index, start, min(policy.batch_size, spec.entities[index].row_count-start), seed, plan)
             for start in range(0, spec.entities[index].row_count, policy.batch_size))
    if policy.workers == 1:
        for task in tasks:
            budget.check("streaming generation")
            yield generate_task(task, budget=budget, reference_work_precharged=plan is not None)
        return
    budget.check("parallel entity setup")
    pool = multiprocessing.get_context("spawn").Pool(policy.workers)
    try:
        while True:
            group = []
            for _ in range(policy.workers):
                next_task = next(tasks, None)
                if next_task is None:
                    break
                group.append(pool.apply_async(generate_task, (next_task,)))
            if not group:
                break
            for pending in group:
                budget.check("parallel generation")
                try:
                    # The parent owns the end-to-end deadline, including blocked workers.
                    request_budget = current_query_work_budget()
                    remaining = budget.remaining_seconds()
                    if request_budget is not None:
                        remaining = min(remaining, request_budget.remaining_invocation_seconds())
                    yield pending.get(timeout=max(.001, remaining))
                except GenerationLimitError:
                    raise GenerationLimitError("scalable worker exceeded its resource policy; reduce workers or batch size, or review the finite budget") from None
                except Exception:
                    raise GenerationLimitError("scalable worker failed or exceeded its deadline; inspect policy and retry") from None
    finally:
        pool.terminate()
        pool.join()


def generate_scalable_bundle(
    spec: DatasetSpec, *, output_folder: Path, seed: int,
    profile: DatasetProfile | None = None, overwrite: bool = False,
    check_batch: BatchCheck | None = None, before_publish: BeforePublish | None = None,
    progress: Callable[[GenerationProgress], None] | None = None,
    budget: GenerationBudget | None = None,
    _admitted_plan: RelationalPlan | None = None,
) -> DatasetGenerationResult:
    from test_data_agent.io.workflows import DatasetGenerationResult
    if type(seed) is not int or not 0 <= seed <= MAX_GENERATION_SEED:
        raise GenerationLimitError('scalable bundle seed must be a nonnegative signed 64-bit integer')
    if spec.generation_settings.seed not in (None, seed):
        raise ValueError('scalable bundle seed must match the reviewed specification')
    if spec.generation_settings.seed is None:
        spec = spec.model_copy(deep=True)
        spec.generation_settings.seed = seed
    policy = spec.generation_settings.execution_policy
    assert policy is not None
    if spec.generation_settings.output_format not in {OutputFormat.CSV, OutputFormat.JSON, OutputFormat.PARQUET}:
        raise ValueError("scalable-v1 supports csv, json and parquet")
    if budget is None:
        budget = generation_budget_for_invocation(max_seconds=policy.max_seconds)
    # Workflow preparation already proved this private spec's graph. Seed,
    # output format and configured business rules do not change its links.
    plan = check_scalable_spec(spec, budget=budget, _admitted_plan=_admitted_plan)
    if plan is not None:
        budget.consume_rule_work(sum(entity.row_count*len(plan.incoming[index]) for index, entity in enumerate(spec.entities)))
    started = time.monotonic()
    enforce_output_capacity(output_folder.parent)
    stage = make_staging_directory(output_folder)
    stage_identity = path_identity(stage)
    counts: dict[str, int] = {}
    total_rows = sum(e.row_count for e in spec.entities)
    fingerprint = model_fingerprint(spec)
    state = ScalableWriteState(started=started, total_rows=total_rows,
        fingerprint=fingerprint, last_update=started)
    try:
        for index in (plan.entity_order if plan is not None else range(len(spec.entities))):
            entity = spec.entities[index]
            count = write_scalable_entity(
                spec, index, stage=stage, seed=seed, policy=policy, budget=budget,
                plan=plan, state=state, batches_factory=lambda: _batches(spec, index, seed, budget, plan),
                max_json_row_chars=MAX_SCALABLE_JSON_ROW_CHARS,
                resident_bytes=lambda: resident_high_water_bytes(),
                check_batch=check_batch, progress=progress)
            counts[entity.name] = count
        report = scalable_validation_report(spec, state.relationship_metrics)
        write_dataset_spec_artifact(spec, stage/'dataset_spec.yaml')
        if profile is not None:
            write_dataset_profile_artifact(profile, stage/'profile.json')
        write_dataset_validation_report(report, stage)
        write_json_artifact({'engine': policy.engine, 'rows': sum(counts.values()),
            'generation_and_validation_seconds': state.generation_seconds, 'writing_seconds': state.writing_seconds,
            'task_generation_seconds': state.task_generation_seconds, 'task_validation_seconds': state.task_validation_seconds,
            'task_count': state.task_count,
            'elapsed_seconds': time.monotonic()-started, 'dataset_bytes': state.actual_bytes,
            'process_tree_peak_upper_bound_bytes': resident_high_water_bytes()+state.peak_workers}, stage/'generation_statistics.json')
        write_generation_manifest(spec, seed=seed, output_format=spec.generation_settings.output_format,
            row_counts=counts, validation_valid=True, output_folder=stage)
        if before_publish is not None:
            before_publish(stage, report)
        enforce_output_folder_size(stage)
        size = sum(p.stat().st_size for p in stage.iterdir() if p.is_file())
        if size > min(policy.max_output_bytes, policy.max_temporary_bytes):
            raise GenerationLimitError("bundle exceeds output or temporary-disk policy")
        budget.check("scalable publication")
        try:
            publish_directory(stage, output_folder, overwrite=overwrite)
        except BaseException:
            # A failed parent fsync can follow the no-overwrite rename.
            # Overwrite owns its rollback; completed notifications are post-commit.
            if not overwrite:
                remove_tree_if_identity(output_folder, stage_identity)
            raise
        if progress is not None:
            progress(GenerationProgress(spec_sha256=fingerprint, phase='completed', rows_completed=total_rows,
                rows_total=total_rows, elapsed_seconds=time.monotonic()-started,
                remaining_seconds_low=0, remaining_seconds_high=0))
    except BaseException:
        discard_staging_directory(stage)
        raise
    return DatasetGenerationResult(seed=seed, output_format=spec.generation_settings.output_format,
        mode=spec.generation_settings.mode, row_counts=counts, validation=report)


def scalable_validation_report(spec: DatasetSpec, metrics: list[RelationshipMetrics] | None = None) -> DatasetValidationReport:
    """Successful report only after mandatory row and synthetic-reference proofs."""
    by_key = {(item.parent_entity, item.parent_field, item.child_entity, item.child_field): item for item in metrics or []}
    active = [relationship for relationship in spec.relationships if relationship.status != "rejected"]
    ordered = []
    for relationship in active:
        key = (relationship.parent_entity, relationship.parent_field, relationship.child_entity, relationship.child_field)
        if key not in by_key:
            raise ValueError("missing executed relationship evidence")
        ordered.append(by_key[key])
    settings = spec.validation_settings.model_copy(deep=True)
    sections = []
    for name, enabled in [('schema', settings.validate_schema), ('relationships', settings.validate_relationships),
                          ('constraints', settings.validate_constraints), ('privacy', settings.validate_privacy)]:
        if enabled or (name == 'relationships' and active):
            sections.append(ValidationSection(name=name, passed=len(ordered) if name == 'relationships' else 1,
                checked=len(ordered) if name == 'relationships' else None,
                relationship_metrics=ordered if name == 'relationships' else None))
    return DatasetValidationReport(valid=True, settings=settings, sections=sections,
        utility=ValidationUtilityEvidence(spec_sha256=model_fingerprint(spec), active_relationships=len(active),
            relationship_checks='executed' if active else 'not_declared', active_temporal_constraints=0, temporal_checks='not_declared'))
