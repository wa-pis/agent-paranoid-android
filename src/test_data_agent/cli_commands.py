"""CLI handlers for dataset and utility commands."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable
from dataclasses import asdict
from typing import Any, Protocol

from test_data_agent.audit import verify_audit_log_from_env
from test_data_agent.cli_contract import CliSuccessResponse, DoctorReport
from test_data_agent.cli_dependencies import DEFAULT_CLI_DEPENDENCY_RESOLVER
from test_data_agent.cli_presenter import (
    write_audit_verification_result,
    write_doctor_report,
    write_examples,
    write_shell_completion,
    write_validation_result,
)
from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.limits import (
    DEFAULT_MAX_PROFILE_PAYLOAD_BYTES, DEFAULT_MAX_TOTAL_INPUT_BYTES, GenerationBudget,
)
from test_data_agent.demo import run_demo
from test_data_agent.generation.constraint_solver import default_value_for_field
from test_data_agent.io import (
    generate_dataset_from_csv_command,
    generate_dataset_from_example_command,
    generate_dataset_from_profile_command,
    generate_dataset_command,
    export_postgres_sql_command,
    infer_dataset_spec_command,
    profile_postgres_command,
    profile_query_command,
    profile_csv_command,
    profile_example_command,
    validate_dataset_artifacts,
    write_generation_summary,
)
from test_data_agent.rules.business_config import apply_and_validate_business_rules_from_path, load_business_rules, make_business_rules_applier
from test_data_agent.io.workflows import (
    BusinessRulesApplier as DatasetBusinessRulesApplier,
    ensure_input_outside_output_folder,
    ensure_paths_distinct,
    ensure_rules_distinct_from_single_entity_output,
)
from test_data_agent.io.transformation_source import (
    prepare_csv_review_from_paths, trace_csv_review_request,
)
from test_data_agent.io.transformation_decisions import edit_csv_policy_decisions

BusinessRulesApplier = Callable[
    [dict[str, list[dict[str, Any]]], argparse.Namespace, int, DatasetSpec | None],
    Any | None,
]


class DoctorInspector(Protocol):
    def __call__(
        self,
        *,
        skip_smoke: bool = False,
        required_extras: set[str] | None = None,
    ) -> DoctorReport: ...


def run_dataset_command(
    args: argparse.Namespace,
    *,
    business_rules_applier: BusinessRulesApplier | None = None,
) -> int | None:
    """Run one dataset command, or return ``None`` when it is not dataset-owned."""

    if args.command == "import-postgres-ddl":
        return _run_ddl_import_command(args)

    if args.command == "import-json-schema":
        return _run_json_schema_import_command(args)

    configured_applier = _prepare_dataset_business_rules(args, business_rules_applier)

    if args.command == "estimate-capacity":
        from test_data_agent.io.capacity import estimate_dataset_capacity
        from test_data_agent.io.readers import load_dataset_spec
        estimate = estimate_dataset_capacity(load_dataset_spec(args.spec), database=args.database,
            calibrate=args.calibrate, sample_rows=args.sample_rows,
            workspace=args.spec.resolve().parent, use_cache=not args.no_cache)
        print(json.dumps(estimate.model_dump(mode="json")))
        return 0

    if args.command == "generate":
        streaming = getattr(args, "stream_csv", False)
        if getattr(args, "workers", None) is not None and not streaming:
            raise ValueError("--workers requires --stream-csv")
        if streaming and args.profile is not None:
            raise ValueError("--stream-csv requires a DatasetSpec, not --profile")
        if streaming and args.output_format not in (None, "csv"):
            raise ValueError("--stream-csv requires CSV output")
        if args.profile is not None:
            return generate_dataset_from_profile_command(
                args,
                business_rules_applier=configured_applier,
            )
        return generate_dataset_command(
            args,
            business_rules_applier=configured_applier,
        )

    if args.command == "export-postgres-sql":
        return export_postgres_sql_command(args)

    profile_result = _run_profile_command(args)
    if profile_result is not None:
        return profile_result
    transformation_result = _run_transformation_command(args)
    if transformation_result is not None:
        return transformation_result

    if args.command == "generate-from-csv":
        return generate_dataset_from_csv_command(
            args,
            business_rules_applier=configured_applier,
        )

    if args.command == "validate":
        report = validate_dataset_artifacts(
            args.spec,
            args.rows,
            output_path=args.output,
            overwrite=args.overwrite,
            business_rules_path=getattr(args, "business_rules", None),
        )
        return write_validation_result(report, args.output)

    if args.command in {"generate-from-example", "generate-from-csv-folder"}:
        return generate_dataset_from_example_command(args)

    return None


def _run_ddl_import_command(args: argparse.Namespace) -> int:
    from test_data_agent.io._postgres_ddl_import import DdlFileImportError, import_postgres_ddl_file

    failure = "internal_error"
    try:
        result = import_postgres_ddl_file(args.input, args.output, row_count=args.count, seed=args.seed)
        if getattr(args, "json_output", False):
            response = CliSuccessResponse(
                command="test-data-agent import-postgres-ddl", exit_code=0,
                status="succeeded", artifacts=[str(args.output.expanduser())], result=result.as_dict(),
            )
            print(response.model_dump_json(indent=2))
        else:
            print(
                f"Saved candidate specification: {result.entity_count} tables, {result.field_count} fields, "
                f"{result.rows_per_entity} planned rows per table. Review the saved spec before generation."
            )
            print("Synthetic ranges and DatasetSpec scalar conversions are assumptions; see the saved specification.")
            if "decimal_generation_privacy_may_refuse" in result.assumptions:
                print("Candidate import does not guarantee generation: sampled DECIMAL values may be refused by final privacy checks.")
        return 0
    except DdlFileImportError:
        raise
    except OSError:
        failure = "io_failure"
    except KeyboardInterrupt:
        failure = "cancelled"
    except Exception:
        pass
    raise DdlFileImportError(failure)


def _run_json_schema_import_command(args: argparse.Namespace) -> int:
    from test_data_agent.io._json_schema_import import (
        JsonSchemaFileImportError, import_json_schema_file,
    )

    failure = "internal_error"
    try:
        result = import_json_schema_file(
            args.input, args.output, entity_name=args.entity,
            row_count=args.count, seed=args.seed,
        )
        if getattr(args, "json_output", False):
            response = CliSuccessResponse(
                command="test-data-agent import-json-schema", exit_code=0,
                status="succeeded", artifacts=[str(args.output.expanduser())],
                result=result.as_dict(),
            )
            print(response.model_dump_json(indent=2))
        else:
            print(
                f"Saved candidate specification: {result.field_count} fields, "
                f"{result.row_count} planned rows. Review the saved spec before generation."
            )
            if "datasetspec_scalar_coercion" in result.assumptions:
                print("Validation uses DatasetSpec scalar conversions, not raw JSON Schema type checks.")
        return 0
    except JsonSchemaFileImportError:
        raise
    except OSError:
        failure = "io_failure"
    except KeyboardInterrupt:
        failure = "cancelled"
    except Exception:
        pass
    raise JsonSchemaFileImportError(failure)


def _prepare_dataset_business_rules(
    args: argparse.Namespace,
    business_rules_applier: BusinessRulesApplier | None,
) -> DatasetBusinessRulesApplier | None:
    """Retain shared path preflight before dispatch and bind the CLI callback."""

    has_business_rules = business_rules_applier is not None or getattr(args, "business_rules", None) is not None
    business_rules_applier = business_rules_applier or apply_business_rules_from_args
    rules_path = getattr(args, "business_rules", None)
    output = getattr(args, "output", None)
    # Validation owns its input checks in the shared artifact helper.
    if rules_path is not None and output is not None and args.command != "validate":
        ensure_paths_distinct(rules_path, output)
        if args.command == "generate-from-csv":
            ensure_rules_distinct_from_single_entity_output(
                rules_path, output, profile_artifact_name="csv_profile.json",
            )
        elif (
            args.command == "generate" and args.profile is None
            or args.command in {"generate-from-example", "generate-from-csv-folder"}
        ):
            ensure_input_outside_output_folder(rules_path, output)

    def apply_rules(
        rows_by_entity: dict[str, list[dict[str, Any]]],
        seed: int,
        spec: DatasetSpec | None,
    ) -> Any | None:
        return business_rules_applier(rows_by_entity, args, seed, spec)

    configured_applier = (
        make_business_rules_applier(load_business_rules(args.business_rules))
        if args.command in {"generate", "generate-from-csv"} and getattr(args, "business_rules", None) is not None
        else apply_rules if has_business_rules else None
    )
    return configured_applier


def _run_profile_command(args: argparse.Namespace) -> int | None:
    """Resolve optional profiling dependencies only for their owning command."""

    if args.command in {"profile-example", "profile-csv-folder"}:
        return profile_example_command(args)

    if args.command == "discover-relationships":
        from test_data_agent.io.commands import discover_relationships_command
        return discover_relationships_command(args)

    if args.command == "infer-spec":
        return infer_dataset_spec_command(args)

    if args.command == "profile-csv":
        return profile_csv_command(args)

    if args.command == "profile-parquet":
        from test_data_agent.io.commands import profile_parquet_command
        DEFAULT_CLI_DEPENDENCY_RESOLVER.require_module(
            "pyarrow", extra="parquet", purpose="Parquet profiling",
        )
        return profile_parquet_command(args)

    if args.command == "profile-postgres":
        driver = DEFAULT_CLI_DEPENDENCY_RESOLVER.require_module(
            "psycopg",
            extra="postgres",
            purpose="PostgreSQL profiling",
        )
        return profile_postgres_command(args, driver=driver)

    if args.command == "profile-query":
        adapter = str(args.adapter)
        extra = "postgres" if adapter == "postgres" else "trino"
        DEFAULT_CLI_DEPENDENCY_RESOLVER.require_module(
            "sqlglot",
            extra=extra,
            purpose="SQL query source profiling",
        )
        driver_module = "psycopg" if adapter == "postgres" else "trino"
        driver = DEFAULT_CLI_DEPENDENCY_RESOLVER.require_module(
            driver_module,
            extra=extra,
            purpose="SQL query source profiling",
        )
        return profile_query_command(args, driver=driver)

    return None


def _run_transformation_command(args: argparse.Namespace) -> int | None:
    """Route existing transformation handlers and bounded local review requests."""

    if args.command == "transform-execute":
        from test_data_agent.cli_transformation_candidate import _execute_candidate_namespace

        result = _execute_candidate_namespace(args)
        print(json.dumps({**result, "status": "transformation_completed"}))
        return 0

    if args.command == "transform-approve":
        from test_data_agent.cli_transformation_candidate import _approve_candidate_namespace

        result = _approve_candidate_namespace(args)
        print(json.dumps(result))
        return 0

    if args.command == "transform-review":
        if args.edit_formats and not args.decide:
            raise ValueError("--edit-formats requires --decide")
        if args.edit_actions and not args.decide:
            raise ValueError("--edit-actions requires --decide")
        if args.decide and args.trace:
            raise ValueError("use --trace separately after saving decisions")
        if args.decide:
            request = edit_csv_policy_decisions(
                args.source, args.table or args.source.stem, args.policy,
                input_stream=sys.stdin, output_stream=sys.stderr,
                edit_actions=args.edit_actions,
                edit_formats=args.edit_formats,
                max_total_bytes=None,
                max_review_bytes=DEFAULT_MAX_PROFILE_PAYLOAD_BYTES, budget=GenerationBudget(),
            )
        else:
            request = prepare_csv_review_from_paths(
                args.source, args.table or args.source.stem,
                args.policy.parent.absolute(), args.policy.name,
                max_total_bytes=None,
                max_review_bytes=DEFAULT_MAX_PROFILE_PAYLOAD_BYTES,
                budget=GenerationBudget(),
            )
        result = {"status": "policy_saved" if args.decide else "review_only",
                  "snapshot_sha256": request.snapshot_sha256,
                  "review": json.loads(request.review)}
        if args.trace:
            result["trace"] = asdict(trace_csv_review_request(
                request, max_events=50, max_cells=10_000,
                max_total_bytes=DEFAULT_MAX_TOTAL_INPUT_BYTES,
                max_review_bytes=DEFAULT_MAX_PROFILE_PAYLOAD_BYTES,
                budget=GenerationBudget(),
            ))
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 0

    return None


def run_utility_command(
    args: argparse.Namespace,
    *,
    examples_text: str,
    doctor_inspector: DoctorInspector,
) -> int | None:
    """Run one utility command, or return ``None`` when it is not utility-owned."""

    if args.command == "examples":
        return write_examples(examples_text)

    if args.command == "completion":
        return write_shell_completion(
            args.shell,
            args.completion_commands,
            args.completion_options,
        )

    if args.command == "demo":
        exit_code = run_demo(args.output)
        write_generation_summary(args.output)
        return exit_code

    if args.command == "doctor":
        return write_doctor_report(
            doctor_inspector(
                skip_smoke=args.skip_smoke,
                required_extras=set(args.require_extra),
            ),
            json_output=getattr(args, "json_output", False),
        )

    if args.command == "audit-verify":
        audit_result = verify_audit_log_from_env(args.log)
        return write_audit_verification_result(audit_result)

    return None


def apply_business_rules_from_args(
    rows_by_table: dict[str, list[dict[str, Any]]],
    args: argparse.Namespace,
    seed: int,
    spec: DatasetSpec | None = None,
) -> Any | None:
    field_defaults = None
    if spec is not None:
        field_defaults = {
            entity.name: {
                field.name: default_value_for_field(field)
                for field in entity.fields
            }
            for entity in spec.entities
        }
    return apply_and_validate_business_rules_from_path(
        rows_by_table,
        getattr(args, "business_rules", None),
        seed=seed,
        mode=spec.generation_settings.mode.value if spec is not None else args.mode or "valid",
        invalid_ratio=(
            spec.generation_settings.invalid_ratio
            if spec is not None else args.invalid_ratio or 0.0
        ),
        field_defaults=field_defaults,
        spec=spec,
    )
