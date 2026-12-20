"""Safe MCP tools for synthetic dataset profiling, generation, and validation."""

from __future__ import annotations

from test_data_agent.mcp_transformation_candidate import _mcp_transformation_budget
import json
import os
import sys
import itertools
from collections.abc import Callable
from dataclasses import replace
from functools import partial
from importlib import import_module
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, cast

if TYPE_CHECKING:
    from test_data_agent.io.transformation_query_sessions import _ConfiguredQuerySessions

from test_data_agent.adapters import load_profile_or_spec
from test_data_agent.adapters.json_profile import json_payload_to_dataset_profile
from test_data_agent.agent import (
    AgentGenerationSummary,
    AgentPlanSummary,
    AgentRecoverySummary,
    AgentRequest,
    AgentResult,
    AgentSourceType,
    approve_agent_workspace,
    detect_agent_source_type,
    inspect_agent_workspace,
    plan_agent_profile,
    plan_agent_request,
    recover_agent_workspace,
)
from test_data_agent.audit import audit_logger_from_env
from test_data_agent.core.dataset import DatasetProfile, DatasetSpec
from test_data_agent.core.inference import parse_inference_options
from test_data_agent.core.execution_policy import GenerationExecutionPolicy
from test_data_agent.core.limits import (
    GenerationBudget,
    enforce_business_rules_payload_size,
    enforce_profile_payload_size,
    read_limited_text,
    positive_float_env,
)
from test_data_agent.core.settings import GenerationMode, OutputFormat
from test_data_agent.generation.planner import InferenceMetadataError
from test_data_agent.io import (
    dataset_spec_fingerprint,
    generate_dataset_bundle,
    infer_dataset_spec_artifact,
    load_dataset_spec,
    validate_dataset_artifacts,
    write_csv_profile_artifact,
)
from test_data_agent.mcp_generator_transport import (
    create_generator_mcp,
    run_bounded_generator_mcp,
)
from test_data_agent.io.workspace_paths import (
    WORKSPACE_ROOT_ENV as WORKSPACE_ROOT_ENV,
    WorkspacePathError as WorkspacePathError,
    resolve_confined_path,
    validate_workspace_root,
)
from test_data_agent.io.artifacts import (
    business_validation_manifest,
    validate_generation_bundle,
    write_json_artifact,
)
from test_data_agent.rules.business_config import make_business_rules_applier
from test_data_agent.rules.contract import validate_business_rules_for_spec
from test_data_agent.rules.models import (
    BusinessRules,
    business_rules_from_dict,
    load_business_rules,
)
from test_data_agent.rules.validation import BusinessValidationReport
from test_data_agent.safety import assert_profile_safe
from test_data_agent.trino_work_budget import (
    DEFAULT_QUERY_WORK_LIMITS,
    InvocationGenerationBudget,
    QueryWorkBudget,
    QueryWorkLimits,
    current_query_work_budget,
    with_query_work_budget,
)
from test_data_agent.version import __version__


MCP_MAX_INVOCATION_SECONDS_ENV = "TEST_DATA_AGENT_MCP_MAX_INVOCATION_SECONDS"


def review_transformation(input_path: str, policy_path: str, table_name: str | None = None) -> dict[str, Any]:
    """Review fixed local snapshots; no execution, DB access or approval receipt."""
    from test_data_agent.core.limits import (
        DEFAULT_MAX_PROFILE_PAYLOAD_BYTES,
    )
    from test_data_agent.io.transformation_source import prepare_csv_review_from_paths
    from test_data_agent.mcp_transformation_candidate import _mcp_transformation_budget

    source = resolve_workspace_path(input_path, must_exist=True, expect_file=True)
    policy = resolve_workspace_path(policy_path, must_exist=True, expect_file=True)
    _require_suffix(policy, {".yaml", ".yml"}, "behavior policy")
    with _mcp_transformation_budget() as budget:
        request = prepare_csv_review_from_paths(source, table_name or source.stem,
            policy.parent, policy.name, max_total_bytes=None,
            max_review_bytes=DEFAULT_MAX_PROFILE_PAYLOAD_BYTES, budget=budget)
    return {"operation": "review_transformation", "status": "review_only",
            "snapshot_sha256": request.snapshot_sha256, "review": json.loads(request.review)}


def estimate_dataset_capacity(spec_path: str, calibrate: bool = False,
                              sample_rows: int = 2000,
                              database: Literal["logical", "postgresql"] = "logical",
                              use_cache: bool = True) -> dict[str, Any]:
    """Forecast file bytes, DB payload and local generation time from a workspace spec.

    Metadata-only by default. Explicit calibration generates bounded temporary
    synthetic samples (no final dataset); responses contain numeric summaries,
    uncertainty and assumptions only. This does not approve generation.
    """
    from test_data_agent.io.capacity import estimate_dataset_capacity as estimate
    source = resolve_workspace_path(spec_path, must_exist=True, expect_file=True)
    _require_suffix(source, {".json", ".yaml", ".yml"}, "spec input")
    return estimate(load_dataset_spec(source), database=database, calibrate=calibrate,
                    sample_rows=sample_rows, workspace=workspace_root(), use_cache=use_cache).model_dump(mode="json")


def profile_csv(input_path: str, output_path: str, table_name: str | None = None) -> dict[str, Any]:
    """Create a safe aggregate profile for one workspace CSV file."""

    source = resolve_workspace_path(input_path, must_exist=True, expect_file=True)
    output = resolve_workspace_path(output_path)
    _require_suffix(source, {".csv"}, "input CSV")
    _require_suffix(output, {".json"}, "profile output")
    _require_distinct(source, output)
    _require_new_output(output)

    profile = write_csv_profile_artifact(source, output_path=output, table_name=table_name)
    return {
        "operation": "profile_csv",
        "profile_path": workspace_path_label(output),
        **profile_summary(profile),
    }


def _safe_tool_error(message: str) -> Exception:
    try:
        tool_error = import_module("mcp.server.fastmcp.exceptions").ToolError
    except ImportError:
        tool_error = import_module("mcp.server.mcpserver.exceptions").ToolError
    return cast(Exception, tool_error(message))


def profile_parquet(input_path: str, output_path: str, table_name: str | None = None) -> dict[str, Any]:
    """Profile one workspace Parquet file into a new JSON artifact. Returns a relative path and counts, never rows. Requires the parquet extra; use the saved profile with plan_dataset."""
    from test_data_agent.adapters.parquet_dataset import (
        ParquetDependencyError, parquet_file_to_dataset_profile,
    )
    from test_data_agent.core.limits import max_local_profile_seconds
    from test_data_agent.core.privacy import infer_sensitive_value_type
    from test_data_agent.io.path_policy import open_regular_file
    from test_data_agent.trino_work_budget import generation_budget_for_invocation

    budget = generation_budget_for_invocation(max_seconds=max_local_profile_seconds())
    source = resolve_workspace_path(input_path, must_exist=True, expect_file=True)
    output = resolve_workspace_path(output_path, reject_symlink=True)
    _require_suffix(source, {".parquet"}, "input Parquet")
    _require_suffix(output, {".json"}, "profile output")
    _require_new_output(output)
    profile_path = workspace_path_label(output)

    budget.check("Parquet profile preflight")
    try:
        with open_regular_file(source) as handle:
            profile = parquet_file_to_dataset_profile(source, table_name=table_name, source=handle)
    except ParquetDependencyError:
        raise _safe_tool_error(
            "Parquet profiling requires the parquet extra. "
            "Install agent-paranoid-android[mcp,parquet] in the server environment."
        ) from None
    entity = profile.entities[0]
    for name in itertools.chain((entity.name,), (field.name for field in entity.fields)):
        budget.check("Parquet schema name safety")
        detected = infer_sensitive_value_type(name)
        budget.check("Parquet schema name safety")
        if detected:
            raise ValueError("Parquet schema names contain recognizable sensitive values")
    assert_profile_safe(profile, budget=budget)
    summary = {
        "operation": "profile_parquet",
        "profile_path": profile_path,
        **profile_summary(profile),
    }
    write_json_artifact(profile, output, budget=budget, overwrite=False)
    return summary


def infer_dataset_spec(
    output_path: str,
    profile_path: str | None = None,
    profile_payload: dict[str, Any] | None = None,
    count: int | None = None,
    inference_options: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Infer and persist a versioned DatasetSpec from safe profile metadata."""

    from test_data_agent.trino_work_budget import generation_budget_for_invocation

    budget = generation_budget_for_invocation()
    budget.check("spec inference preflight")
    output = resolve_workspace_path(output_path)
    _require_suffix(output, {".json", ".yaml", ".yml"}, "spec output")
    _require_new_output(output)
    if (profile_path is None) == (profile_payload is None):
        raise ValueError("provide exactly one of profile_path or profile_payload")
    budget.check("spec profile loading")
    if profile_path is not None:
        source = resolve_workspace_path(profile_path, must_exist=True, expect_file=True)
        _require_suffix(source, {".json"}, "profile input")
        _require_distinct(source, output)
        loaded = load_profile_or_spec(source, budget=budget)
        if isinstance(loaded, DatasetSpec):
            raise ValueError("infer_dataset_spec expects a dataset profile, not a dataset spec")
    else:
        loaded = load_inline_profile_payload(profile_payload or {}, budget=budget)
    budget.check("spec profile loading")
    assert_profile_safe(loaded, budget=budget)
    budget.check("spec profile safety")
    try:
        spec = infer_dataset_spec_artifact(
            loaded, output_path=output, count=count,
            inference_options=parse_inference_options(inference_options) if inference_options is not None else None,
            budget=budget, overwrite=False,
        )
    except InferenceMetadataError as exc:
        raise _safe_tool_error(str(exc)) from None
    summary = {
        "operation": "infer_dataset_spec",
        "spec_path": workspace_path_label(output),
        **spec_summary(spec),
    }
    budget.check("spec inference response")
    return summary


def generate_dataset(
    spec_path: str,
    output_folder: str,
    output_format: str | None = None,
    seed: int | None = None,
    count: int | None = None,
    business_rules_path: str | None = None,
    business_rules_payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate synthetic files and validation artifacts without returning rows."""

    return _generate_dataset(
        operation="generate_dataset",
        spec_path=spec_path,
        output_folder=output_folder,
        output_format=output_format,
        seed=seed,
        count=count,
        business_rules_path=business_rules_path,
        business_rules_payload=business_rules_payload,
    )


def validate_dataset(
    spec_path: str,
    rows_folder: str,
    output_path: str | None = None,
) -> dict[str, Any]:
    """Validate generated workspace artifacts against a DatasetSpec."""

    request_budget = current_query_work_budget()
    # Keep the request's ceiling; the validation engines retain their own limits.
    budget = (
        InvocationGenerationBudget(request_budget, max_seconds=request_budget.limits.max_invocation_seconds)
        if request_budget is not None else None
    )
    if budget is not None:
        budget.check("validation preflight")
    spec = resolve_workspace_path(spec_path, must_exist=True, expect_file=True)
    rows = resolve_workspace_path(rows_folder, must_exist=True, expect_directory=True)
    _require_suffix(spec, {".json", ".yaml", ".yml"}, "spec input")
    if not (rows / "generation_manifest.json").is_file():
        raise WorkspacePathError("rows folder is not a synthetic generation bundle")
    if budget is not None:
        budget.check("validation path resolution")
    try:
        manifest = validate_generation_bundle(rows)
    except ValueError as exc:
        raise WorkspacePathError("generation bundle is incomplete or invalid") from exc
    if budget is not None:
        budget.check("validation bundle verification")
    loaded_spec = load_dataset_spec(spec)
    if manifest.spec_sha256 != dataset_spec_fingerprint(loaded_spec):
        raise WorkspacePathError("generation manifest does not match the dataset spec")
    if budget is not None:
        budget.check("validation spec verification")
    business_report_path = rows / "business_validation_report.json"
    if manifest.business_validation is not None:
        if not business_report_path.is_file():
            raise WorkspacePathError("business validation report is missing")
        try:
            business_report = BusinessValidationReport.model_validate_json(
                read_limited_text(business_report_path)
            )
        except ValueError as exc:
            raise WorkspacePathError("business validation report is invalid") from exc
        if business_validation_manifest(business_report) != manifest.business_validation:
            raise WorkspacePathError(
                "business validation report does not match the generation manifest"
            )
    report_path = None
    if output_path is not None:
        report_path = resolve_workspace_path(output_path)
        _require_suffix(report_path, {".json"}, "validation output")
        _require_new_output(report_path)
    if budget is not None:
        budget.check("validation input verification")
    report = validate_dataset_artifacts(spec, rows)
    if budget is not None:
        budget.check("dataset validation")
    summary = {
        "operation": "validate_dataset",
        "rows_folder": workspace_path_label(rows),
        "report_path": workspace_path_label(report_path) if report_path is not None else None,
        "validation": report.model_dump(mode="json"),
        "business_validation": (
            manifest.business_validation.model_dump(mode="json")
            if manifest.business_validation is not None
            else None
        ),
        "business_validation_report_path": (
            workspace_path_label(business_report_path)
            if manifest.business_validation is not None
            else None
        ),
    }
    if budget is not None:
        budget.check("validation response preparation")
    if report_path is not None:
        write_json_artifact(report, report_path, budget=budget, overwrite=False)
    return summary


def plan_trino_dataset(
    profile_payload: dict[str, Any],
    workspace_path: str,
    count: int = 100,
    seed: int = 12345,
    output_format: str = "csv",
) -> dict[str, Any]:
    """Write a review-first agent plan from safe Trino profile metadata."""

    profile = load_inline_profile_payload(profile_payload)
    if profile.source_type != "trino":
        raise ValueError(
            "plan_trino_dataset accepts only a profile returned by Trino MCP"
        )
    workspace = resolve_workspace_path(workspace_path)
    if workspace.exists() and not workspace.is_dir():
        raise WorkspacePathError("agent workspace must be a folder")
    if workspace.exists() and any(workspace.iterdir()):
        raise WorkspacePathError("agent workspace must be empty for planning")
    request = AgentRequest(
        source_type=AgentSourceType.PROFILE,
        source_path=workspace / "profile.json",
        workspace=workspace,
        count=count,
        seed=seed,
        output_format=OutputFormat(output_format),
    )
    result = plan_agent_profile(request, profile)
    if not isinstance(result.summary, AgentPlanSummary):
        raise RuntimeError("Trino planning did not produce an agent plan summary")
    return agent_plan_response("plan_trino_dataset", result)


def plan_dataset(
    source_path: str,
    workspace_path: str,
    source_type: Literal["csv", "csv-folder", "profile"] | None = None,
    count: int = 100,
    seed: int = 12345,
    output_format: Literal["csv", "json", "parquet"] = "csv",
    mode: Literal["valid", "negative", "mixed"] = "valid",
    invalid_ratio: float = 0.0,
    table_name: str | None = None,
    rule_sample_rows: int = 50_000,
    use_cache: bool = True,
    execution_policy: GenerationExecutionPolicy | None = None,
) -> dict[str, Any]:
    """Start a synthetic dataset plan from a workspace CSV, CSV folder or safe profile. Use a new or empty agent workspace and explicit count and seed. Returns spec paths, capacity forecasts and summaries without generating rows; inspect the plan and obtain human review before approval. Optional execution_policy selects bounded scalable-v1 for independent tables or scalable-relational-v1 for acyclic synthetic-primary-key many-to-one/one-to-one links. Both enforce explicit rows/cells/disk/time/memory limits and 1-4 workers; cycles and global rules reject. Policy changes require renewed exact-fingerprint review."""

    policy = GenerationExecutionPolicy.model_validate(execution_policy) if execution_policy is not None else None
    source = resolve_workspace_path(source_path, must_exist=True)
    workspace = resolve_workspace_path(workspace_path)
    ensure_new_agent_workspace(workspace)
    selected_source_type = (
        detect_agent_source_type(source)
        if source_type is None
        else parse_agent_source_type(source_type)
    )
    result = plan_agent_request(
        AgentRequest(
            execution_policy=policy,
            source_type=selected_source_type,
            source_path=source,
            workspace=workspace,
            count=count,
            seed=seed,
            output_format=OutputFormat(output_format),
            mode=GenerationMode(mode),
            invalid_ratio=invalid_ratio,
            table_name=table_name,
            rule_sample_rows=rule_sample_rows,
            use_cache=use_cache,
        )
    )
    return agent_plan_response("plan_dataset", result)


def agent_plan_response(operation: str, result: AgentResult) -> dict[str, Any]:
    if not isinstance(result.summary, AgentPlanSummary):
        raise RuntimeError("agent planning did not produce an agent plan summary")
    if result.review is None:
        raise RuntimeError("agent planning did not produce fingerprint review state")
    return {
        "operation": operation,
        "approval_required": result.approval_required,
        "workspace": workspace_path_label(result.artifacts.workspace),
        "profile_path": workspace_path_label(result.artifacts.profile_path),
        "spec_path": workspace_path_label(result.artifacts.dataset_spec_path),
        "plan_path": workspace_path_label(result.artifacts.plan_path),
        **result.review.model_dump(mode="json"),
        **compact_agent_plan_summary(result.summary),
    }


def ensure_new_agent_workspace(workspace: Path) -> None:
    if workspace.exists() and not workspace.is_dir():
        raise WorkspacePathError("agent workspace must be a folder")
    if workspace.exists() and any(workspace.iterdir()):
        raise WorkspacePathError("agent workspace must be empty for planning")


def parse_agent_source_type(value: str) -> AgentSourceType:
    source_types = {
        "csv": AgentSourceType.CSV,
        "csv-folder": AgentSourceType.CSV_FOLDER,
        "profile": AgentSourceType.PROFILE,
    }
    try:
        return source_types[value]
    except KeyError as exc:
        raise ValueError(
            "source_type must be one of: csv, csv-folder, profile"
        ) from exc


def approve_dataset_plan(
    workspace_path: str,
    reviewed_spec_sha256: str,
) -> dict[str, Any]:
    """Generate a planned synthetic dataset only after explicit human review of the exact current specification. Pass reviewed_spec_sha256 from inspect_dataset_plan after that review. A stale fingerprint is rejected. Returns validation summaries and artifact paths, not rows."""

    workspace = resolve_workspace_path(
        workspace_path,
        must_exist=True,
        expect_directory=True,
    )
    result = approve_agent_workspace(
        workspace,
        reviewed_spec_sha256=reviewed_spec_sha256,
    )
    artifacts = result.artifacts
    if (
        artifacts.generated_folder is None
        or artifacts.validation_report_path is None
        or artifacts.manifest_path is None
        or artifacts.approval_receipt_path is None
        or result.approval_receipt is None
    ):
        raise RuntimeError("approved agent plan did not produce expected artifacts")
    return {
        "operation": "approve_dataset_plan",
        "approval_required": result.approval_required,
        "workspace": workspace_path_label(artifacts.workspace),
        "output_folder": workspace_path_label(artifacts.generated_folder),
        "validation_report_path": workspace_path_label(
            artifacts.validation_report_path
        ),
        "manifest_path": workspace_path_label(artifacts.manifest_path),
        "approval_receipt_path": workspace_path_label(
            artifacts.approval_receipt_path
        ),
        "approval_receipt": result.approval_receipt.model_dump(mode="json"),
        **result.summary.model_dump(mode="json"),
    }


def recover_dataset_plan(
    workspace_path: str,
    reviewed_spec_sha256: str,
) -> dict[str, Any]:
    """Recover an interrupted synthetic approval only when inspect_dataset_plan reports next_action recover. Pass the exact reviewed specification fingerprint. Retains published datasets without regenerating rows; inspect completed plans instead of retrying approval."""

    workspace = resolve_workspace_path(
        workspace_path,
        must_exist=True,
        expect_directory=True,
    )
    result = recover_agent_workspace(
        workspace,
        reviewed_spec_sha256=reviewed_spec_sha256,
    )
    artifacts = result.artifacts
    if (
        artifacts.generated_folder is None
        or artifacts.validation_report_path is None
        or artifacts.manifest_path is None
        or artifacts.approval_receipt_path is None
        or result.approval_receipt is None
    ):
        raise RuntimeError("recovered agent plan did not produce expected artifacts")
    return {
        "operation": "recover_dataset_plan",
        "approval_required": result.approval_required,
        "workspace": workspace_path_label(artifacts.workspace),
        "output_folder": workspace_path_label(artifacts.generated_folder),
        "validation_report_path": workspace_path_label(
            artifacts.validation_report_path
        ),
        "manifest_path": workspace_path_label(artifacts.manifest_path),
        "approval_receipt_path": workspace_path_label(
            artifacts.approval_receipt_path
        ),
        "approval_receipt": result.approval_receipt.model_dump(mode="json"),
        **result.summary.model_dump(mode="json"),
    }


def inspect_dataset_plan(workspace_path: str) -> dict[str, Any]:
    """Read synthetic plan state without changing or approving it. Returns phase, next_action and review.current_spec_sha256. Use before human review, approval or recovery and after a lost response; completed plans need no regeneration."""

    workspace = resolve_workspace_path(
        workspace_path,
        must_exist=True,
        expect_directory=True,
    )
    status = inspect_agent_workspace(workspace)
    response: dict[str, Any] = {
        "operation": "inspect_dataset_plan",
        "phase": status.phase.value,
        "next_action": status.next_action.value,
        "approval_required": status.approval_required,
        "workspace": workspace_path_label(status.artifacts.workspace),
        "spec_path": workspace_path_label(status.artifacts.dataset_spec_path),
        "review": (
            status.review.model_dump(mode="json")
            if status.review is not None
            else None
        ),
        "approval_receipt": (
            status.approval_receipt.model_dump(mode="json")
            if status.approval_receipt is not None
            else None
        ),
    }
    if isinstance(status.summary, AgentPlanSummary):
        response["summary"] = compact_agent_plan_summary(status.summary)
    elif isinstance(status.summary, AgentGenerationSummary):
        response["summary"] = status.summary.model_dump(mode="json")
    elif isinstance(status.summary, AgentRecoverySummary):
        response["summary"] = status.summary.model_dump(mode="json")
    progress_path = workspace / "generation_progress.json"
    if progress_path.exists():
        from test_data_agent.core.generation_progress import GenerationProgress
        from test_data_agent.core.limits import read_limited_text
        progress = GenerationProgress.model_validate_json(read_limited_text(progress_path, max_bytes=8192))
        if status.review is not None and progress.spec_sha256 == status.review.current_spec_sha256:
            response["generation_progress"] = progress.model_dump(mode="json")
    return response


def compact_agent_plan_summary(summary: AgentPlanSummary) -> dict[str, Any]:
    """Preserve the existing metadata-minimal MCP response contract."""

    return {
        **({"capacity_estimate": summary.capacity_estimate.model_dump(mode="json")} if summary.capacity_estimate is not None else {}),
        "source_type": summary.source_type,
        "entities": [
            {
                "name": entity.name,
                "row_count": entity.row_count,
                "field_count": entity.field_count,
            }
            for entity in summary.entities
        ],
        "relationship_count": summary.relationship_count,
        "constraint_count": summary.constraint_count,
        "seed": summary.seed,
        "output_format": summary.output_format.value,
    }


def export_dataset(
    spec_path: str,
    output_folder: str,
    output_format: str,
    seed: int | None = None,
    count: int | None = None,
    business_rules_path: str | None = None,
    business_rules_payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Generate and export fresh synthetic data; source-row conversion is not supported."""

    return _generate_dataset(
        operation="export_dataset",
        spec_path=spec_path,
        output_folder=output_folder,
        output_format=output_format,
        seed=seed,
        count=count,
        business_rules_path=business_rules_path,
        business_rules_payload=business_rules_payload,
    )


def resolve_workspace_path(
    raw_path: str,
    *,
    must_exist: bool = False,
    expect_file: bool = False,
    expect_directory: bool = False,
    reject_symlink: bool = False,
) -> Path:
    # Keep invalid-input refusal ahead of ambient configuration validation.
    if not raw_path or "\x00" in raw_path:
        raise WorkspacePathError("path must be a non-empty workspace path")
    return resolve_confined_path(
        raw_path, confinement_root=workspace_root(), must_exist=must_exist,
        expect_file=expect_file, expect_directory=expect_directory,
        reject_symlink=reject_symlink,
    )


def workspace_root() -> Path:
    configured = os.environ.get(WORKSPACE_ROOT_ENV)
    root = Path(configured).expanduser() if configured else Path.cwd()
    return validate_workspace_root(root)


def workspace_path_label(path: Path) -> str:
    return path.relative_to(workspace_root()).as_posix()


def profile_summary(profile: DatasetProfile) -> dict[str, Any]:
    return {
        "source_type": profile.source_type,
        "entity_count": len(profile.entities),
        "entities": [
            {
                "name": entity.name,
                "row_count": entity.row_count,
                "field_count": len(entity.fields),
                "sensitive_field_count": sum(field.sensitive for field in entity.fields),
            }
            for entity in profile.entities
        ],
    }


def spec_summary(spec: DatasetSpec) -> dict[str, Any]:
    return {
        "schema_version": spec.schema_version,
        "entity_count": len(spec.entities),
        "entities": [
            {"name": entity.name, "row_count": entity.row_count, "field_count": len(entity.fields)}
            for entity in spec.entities
        ],
        "relationship_count": len(spec.relationships),
        "constraint_count": len(spec.constraints),
    }


def _generate_dataset(
    *,
    operation: str,
    spec_path: str,
    output_folder: str,
    output_format: str | None,
    seed: int | None,
    count: int | None,
    business_rules_path: str | None,
    business_rules_payload: dict[str, Any] | None,
) -> dict[str, Any]:
    source = resolve_workspace_path(spec_path, must_exist=True, expect_file=True)
    output = resolve_workspace_path(output_folder)
    _require_suffix(source, {".json", ".yaml", ".yml"}, "spec input")
    if output.exists() and not output.is_dir():
        raise WorkspacePathError("generation output must be a folder")
    if output.exists() and any(output.iterdir()):
        raise WorkspacePathError("generation output folder must be empty")
    spec = load_dataset_spec(source)
    business_rules = load_mcp_business_rules(
        business_rules_path,
        business_rules_payload,
        spec,
    )
    selected_format = None if output_format is None else OutputFormat(output_format)
    result = generate_dataset_bundle(
        spec,
        output_folder=output,
        output_format=selected_format,
        seed=seed,
        count=count,
        business_rules_applier=(
            make_business_rules_applier(business_rules)
            if business_rules is not None
            else None
        ),
    )
    business_summary = business_validation_manifest(result.business_validation)
    return {
        "operation": operation,
        "output_folder": workspace_path_label(output),
        "manifest_path": workspace_path_label(output / "generation_manifest.json"),
        "business_validation_report_path": (
            workspace_path_label(output / "business_validation_report.json")
            if business_summary is not None
            else None
        ),
        **result.model_dump(mode="json", exclude={"business_validation"}),
        "business_validation": (
            business_summary.model_dump(mode="json")
            if business_summary is not None
            else None
        ),
    }


def load_mcp_business_rules(
    rules_path: str | None,
    rules_payload: dict[str, Any] | None,
    spec: DatasetSpec,
) -> BusinessRules | None:
    if rules_path is not None and rules_payload is not None:
        raise ValueError(
            "provide at most one of business_rules_path or business_rules_payload"
        )
    if rules_path is None and rules_payload is None:
        return None
    if rules_path is not None:
        source = resolve_workspace_path(
            rules_path,
            must_exist=True,
            expect_file=True,
        )
        _require_suffix(
            source,
            {".json", ".yaml", ".yml"},
            "business rules input",
        )
        rules = load_business_rules(source)
    else:
        try:
            serialized = json.dumps(
                rules_payload,
                ensure_ascii=True,
                separators=(",", ":"),
            ).encode("utf-8")
        except (TypeError, ValueError, RecursionError) as exc:
            raise ValueError("business rules payload must be JSON-compatible") from exc
        enforce_business_rules_payload_size(len(serialized))
        rules = business_rules_from_dict(rules_payload or {})
    if spec.business_rules is not None:
        raise ValueError("business rules are already embedded in the reviewed spec; use one rule source")
    validate_business_rules_for_spec(rules, spec)
    return rules


def load_inline_profile_payload(
    payload: dict[str, Any], *, budget: GenerationBudget | None = None,
) -> DatasetProfile:
    try:
        serialized = json.dumps(
            payload,
            ensure_ascii=True,
            separators=(",", ":"),
        ).encode("utf-8")
    except (TypeError, ValueError, RecursionError) as exc:
        raise ValueError("profile payload must be JSON-compatible") from exc
    enforce_profile_payload_size(len(serialized))
    profile = json_payload_to_dataset_profile(payload, budget=budget)
    assert_profile_safe(profile, budget=budget)
    return profile


def _require_suffix(path: Path, allowed: set[str], label: str) -> None:
    if path.suffix.lower() not in allowed:
        expected = ", ".join(sorted(allowed))
        raise WorkspacePathError(f"{label} must use one of: {expected}")


def _require_distinct(first: Path, second: Path) -> None:
    if first == second:
        raise WorkspacePathError("input and output paths must be different")


def _require_new_output(path: Path) -> None:
    if path.exists():
        raise WorkspacePathError("MCP output path already exists")


def execute_transformation(
    input_path: str, policy_path: str, output_path: str, snapshot_sha256: str,
    table_name: str | None = None, receipt_path: str | None = None,
    max_output_bytes: int | None = None, max_total_input_bytes: int | None = None,
) -> dict[str, object]:
    """Explicit local mixed-origin execution; cannot issue preservation receipts.

    Requires the reviewed snapshot digest and, for preservation, a matching
    receipt issued by the separate controlling-TTY local approval operation.
    Returns bounded counts and digest metadata, never source or output rows.
    """
    from test_data_agent.mcp_transformation_candidate import _execute_candidate_transformation

    result = _execute_candidate_transformation(
        input_path, policy_path, output_path, snapshot_sha256,
        table_name=table_name, receipt_path=receipt_path,
        max_output_bytes=max_output_bytes, max_total_input_bytes=max_total_input_bytes,
    )
    return {**result, "status": "transformation_completed"}


_GENERATOR_MCP_TOOLS = (
    estimate_dataset_capacity,
    execute_transformation,
    review_transformation,
    profile_csv,
    infer_dataset_spec,
    plan_dataset,
    plan_trino_dataset,
    inspect_dataset_plan,
    approve_dataset_plan,
    recover_dataset_plan,
    generate_dataset,
    validate_dataset,
    export_dataset,
    profile_parquet,
)


def generator_mcp_services(
    *,
    work_limits: QueryWorkLimits = DEFAULT_QUERY_WORK_LIMITS,
    budget_provider: Callable[[], QueryWorkBudget | None] | None = None,
    query_sessions: "_ConfiguredQuerySessions | None" = None,
    workspace: Path | None = None,
) -> list[Callable[..., Any]]:
    from test_data_agent.mcp_transformation_candidate import _common_batch_tool
    tools: tuple[Callable[..., Any], ...] = _GENERATOR_MCP_TOOLS
    if workspace is not None:
        tools = (*tools, _common_batch_tool(workspace))
    if query_sessions is not None:
        from test_data_agent.mcp_transformation_candidate import _configured_query_session_tool
        tools = (*tools, _configured_query_session_tool(query_sessions))
    return [
        with_query_work_budget(tool, work_limits, budget_provider=budget_provider)
        for tool in tools
    ]


def _new_transport_work_budget(
    raw_payload_bytes: int,
    *,
    work_limits: QueryWorkLimits = DEFAULT_QUERY_WORK_LIMITS,
) -> QueryWorkBudget:
    budget = QueryWorkBudget(work_limits)
    budget.consume_raw_transport_payload_bytes(raw_payload_bytes)
    return budget


def _current_transport_work_budget() -> QueryWorkBudget | None:
    if mcp is None:
        return None
    try:
        request = mcp.get_context().request_context.request
    except (LookupError, ValueError):
        return None
    return request if isinstance(request, QueryWorkBudget) else None


mcp: Any = create_generator_mcp(
    generator_mcp_services(budget_provider=_current_transport_work_budget),
    strict_arguments=True,
)


def main() -> int:
    global mcp

    if mcp is None:
        print(
            "Generator MCP requires the `mcp` extra. Install it with: "
            f'python -m pip install "agent-paranoid-android[mcp]=={__version__}"',
            file=sys.stderr,
        )
        return 69
    try:
        work_limits = replace(
            DEFAULT_QUERY_WORK_LIMITS,
            max_invocation_seconds=positive_float_env(
                MCP_MAX_INVOCATION_SECONDS_ENV,
                DEFAULT_QUERY_WORK_LIMITS.max_invocation_seconds,
            ),
        )
    except ValueError:
        print(
            f"{MCP_MAX_INVOCATION_SECONDS_ENV} must be a finite positive number",
            file=sys.stderr,
        )
        return 78
    audit_logger_from_env("generator-mcp")
    from test_data_agent.io.transformation_query_sessions import _ConfiguredQuerySessions
    try:
        configured_workspace = workspace_root()
        sessions = _ConfiguredQuerySessions(configured_workspace, budget_factory=_mcp_transformation_budget, confinement_root=configured_workspace,
            max_active=int(os.environ.get("TEST_DATA_AGENT_QUERY_SESSION_MAX_ACTIVE", "4")),
            max_cumulative_bytes=int(os.environ.get("TEST_DATA_AGENT_QUERY_SESSION_MAX_CUMULATIVE_BYTES", str(64 * 1024**2))),
            max_seconds=float(os.environ.get("TEST_DATA_AGENT_QUERY_SESSION_MAX_SECONDS", "300")))
    except (ValueError, OSError):
        print("Invalid bounded SQL session configuration", file=sys.stderr)
        return 78
    try:
        mcp = create_generator_mcp(
            generator_mcp_services(work_limits=work_limits,
                budget_provider=_current_transport_work_budget, query_sessions=sessions, workspace=configured_workspace),
            strict_arguments=True,
        )
        run_bounded_generator_mcp(
            mcp, max_payload_bytes=work_limits.raw_transport_payload_bytes,
            request_context_factory=partial(_new_transport_work_budget, work_limits=work_limits),
        )
    finally:
        sessions.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
