"""Command helpers for DatasetSpec-oriented CLI flows."""

from __future__ import annotations

from test_data_agent.trino_work_budget import generation_budget_for_invocation

import argparse
import json
import os
import sys
import webbrowser
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlsplit

from yaml import YAMLError

from pydantic import TypeAdapter, ValidationError

from test_data_agent.adapters import load_profile_or_spec
from test_data_agent.adapters.parallel_generation import ParallelGenerationPolicy
from test_data_agent.cli_contract import CliExternalServiceError
from test_data_agent.cli_text import display_untrusted_text
from test_data_agent.core.dataset import DatasetProfile, DatasetSpec
from test_data_agent.core.privacy import LocalCategoryField
from test_data_agent.core.settings import OutputFormat
from test_data_agent.core.limits import max_generation_count, read_limited_text
from test_data_agent.generation import generate_dataset
from test_data_agent.generation.planner import infer_dataset_spec
from test_data_agent.io.artifacts import validate_generation_bundle, write_dataset_profile_artifact, write_json_artifact
from test_data_agent.io.path_policy import inspect_file_output
from test_data_agent.io.readers import load_dataset_rows, load_dataset_spec
from test_data_agent.io.workflows import (
    ensure_empty_output_folder,
    ensure_folders_distinct,
    ensure_input_outside_output_folder,
    ensure_paths_distinct,
    ensure_rules_distinct_from_single_entity_output,
    require_output_suffix,
    generate_dataset_artifacts,
    generate_dataset_from_csv_artifacts,
    generate_dataset_from_profile_artifacts,
    generate_dataset_review_artifacts,
    infer_dataset_spec_artifact,
    write_csv_profile_artifact,
)
from test_data_agent.profiling import profile_example_folder
from test_data_agent.profiling.budget import LocalProfileBudget
from test_data_agent.postgres_client import PostgresClient, PostgresClientError
from test_data_agent.postgres_config import PostgresConfig
from test_data_agent.postgres_profiler import PostgresProfileError, dataset_profile_from_postgres
from test_data_agent.postgres_sql_export import write_postgres_sql
from test_data_agent.core.field import FieldSpec
from test_data_agent.core.inference import parse_inference_options
from test_data_agent.core.serialization import load_limited_json, load_limited_yaml
from test_data_agent.rules.business_config import load_business_rules
from test_data_agent.safety import assert_profile_safe
from test_data_agent.sql_query_adapters import (
    profile_postgres_query_source,
    profile_trino_query_source,
)
from test_data_agent.sql_query_profiling import SqlQueryProfileError
from test_data_agent.sql_query_source import (
    SqlQueryAdapter,
    SqlQueryProfileLimits,
    SqlQueryProfileRequest,
    SqlQuerySourceError,
)
from test_data_agent.trino_config import TrinoConfig, TrinoConfigurationError
from test_data_agent.trino_work_budget import current_query_work_budget
from test_data_agent.validation import DatasetValidationReport, validate_dataset

BusinessRulesApplier = Callable[..., Any | None]


def generate_dataset_from_spec_path(
    spec_path: Path,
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
    if output_folder.resolve() in spec_path.resolve().parents:
        raise ValueError("output folder must not contain the input specification")
    spec = load_dataset_spec(spec_path)
    exit_code = generate_dataset_artifacts(
        spec,
        output_folder=output_folder,
        output_format=output_format,
        seed=seed,
        count=count,
        mode=mode,
        invalid_ratio=invalid_ratio,
        business_rules_applier=business_rules_applier,
        overwrite=overwrite,
        **({"streaming": streaming} if streaming is not None else {}),
    )
    write_generation_summary(output_folder)
    return exit_code


def generate_dataset_command(
    args: argparse.Namespace,
    *,
    business_rules_applier: BusinessRulesApplier | None = None,
) -> int:
    if args.output is None:
        raise SystemExit("dataset generation requires --output folder")
    output_format = None if args.output_format is None else OutputFormat(args.output_format)
    if getattr(args, "stream_csv", False) and output_format is None:
        output_format = OutputFormat.CSV
    streaming_options: dict[str, Any] = {}
    if getattr(args, "stream_csv", False):
        workers = getattr(args, "workers", None)
        streaming_options["streaming"] = ParallelGenerationPolicy(
            workers=4 if workers is None else workers,
            max_rows=1_000_000,
            max_cells=25_000_000,
        )
    return generate_dataset_from_spec_path(
        args.spec,
        output_folder=args.output,
        output_format=output_format,
        seed=args.seed,
        count=args.count,
        mode=getattr(args, "mode", None),
        invalid_ratio=getattr(args, "invalid_ratio", None),
        business_rules_applier=business_rules_applier,
        overwrite=getattr(args, "overwrite", False),
        **streaming_options,
    )


def export_postgres_sql_command(args: argparse.Namespace) -> int:
    """Generate validated synthetic rows and atomically export PostgreSQL SQL."""

    ensure_paths_distinct(args.spec, args.output)
    ensure_file_output_available(args.output, overwrite=args.overwrite)
    spec = load_dataset_spec(args.spec).model_copy(deep=True)
    if not spec.entities:
        raise ValueError("dataset spec must contain at least one entity")
    if args.count is not None:
        if args.count > max_generation_count():
            raise ValueError(f"count must be <= {max_generation_count()}")
        for entity in spec.entities:
            entity.row_count = args.count
        if spec.generation_settings.mode == "load_test":
            spec.generation_settings.load_multiplier = 1
    if spec.generation_settings.mode == "load_test":
        for entity in spec.entities:
            entity.row_count *= spec.generation_settings.load_multiplier
        spec.generation_settings.load_multiplier = 1
    seed = args.seed
    if seed is None:
        seed = spec.generation_settings.seed
    if seed is None:
        seed = 0
    spec.generation_settings.seed = seed
    budget = generation_budget_for_invocation()
    rules_path = getattr(args, "business_rules", None)
    if rules_path is not None:
        ensure_paths_distinct(rules_path, args.output)
        if spec.business_rules is not None:
            raise ValueError("business rules are already embedded in the reviewed spec; use one rule source")
        spec.business_rules = load_business_rules(rules_path)
    rows_by_entity = generate_dataset(spec, seed=seed, budget=budget)
    write_postgres_sql(spec, rows_by_entity, args.output, budget=budget, overwrite=args.overwrite)
    print(
        "Wrote PostgreSQL SQL: "
        f"{display_untrusted_text(str(args.output), limit=240)}",
        file=sys.stderr,
    )
    return 0


def generate_dataset_from_profile_command(
    args: argparse.Namespace,
    *,
    business_rules_applier: BusinessRulesApplier | None = None,
) -> int:
    if args.spec is not None:
        raise SystemExit("generate accepts either a spec path or --profile, not both")
    if args.profile is None:
        raise SystemExit("generate requires a spec path or --profile")
    if args.count is None:
        raise SystemExit("--count is required with --profile")
    if args.seed is None:
        raise SystemExit("--seed is required with --profile")
    if args.output is not None:
        ensure_paths_distinct(args.profile, args.output)

    loaded = load_profile_or_spec(args.profile)
    if isinstance(loaded, DatasetSpec):
        raise SystemExit("--profile expects a dataset profile, not a dataset spec")
    profile = loaded
    rules_path = getattr(args, "business_rules", None)
    if rules_path is not None:
        if len(profile.entities) == 1:
            ensure_rules_distinct_from_single_entity_output(
                rules_path, args.output, profile_artifact_name="profile.json",
            )
        elif args.output is not None:
            ensure_input_outside_output_folder(rules_path, args.output)
    if args.output is not None and len(profile.entities) != 1 and args.output.resolve() in args.profile.resolve().parents:
        raise ValueError("output folder must not contain the input profile")
    if args.output is not None and len(profile.entities) == 1:
        ensure_file_output_available(args.output, overwrite=getattr(args, "overwrite", False))

    try:
        report, business_report = generate_dataset_from_profile_artifacts(
            profile,
            count=args.count,
            seed=args.seed,
            output_path=args.output,
            output_format=None if args.output_format is None else OutputFormat(args.output_format),
            mode=args.mode or "valid",
            invalid_ratio=0.0 if args.invalid_ratio is None else args.invalid_ratio,
            business_rules_applier=business_rules_applier,
            overwrite=getattr(args, "overwrite", False),
        )
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    if should_fail_generation(report, business_report, args.mode or "valid"):
        write_generation_errors(report, business_report)
        return 1
    write_generation_summary((args.output if len(profile.entities) != 1 else args.output.parent)
                             if args.output is not None else Path.cwd())
    return 0


def profile_example_command(args: argparse.Namespace) -> int:
    ensure_file_output_available(args.output, overwrite=getattr(args, "overwrite", False))
    profile_example_artifacts(
        args.input_folder,
        output_path=args.output,
        cache_dir=args.cache_dir,
        use_cache=not args.no_cache,
        rule_sample_rows=args.rule_sample_rows,
        overwrite=getattr(args, "overwrite", False),
    )
    write_profile_summary(args.output)
    return 0


def validate_dataset_artifacts(
    spec_path: Path,
    rows_path: Path,
    *,
    output_path: Path | None = None,
    overwrite: bool = False,
    business_rules_path: Path | None = None,
) -> DatasetValidationReport:
    spec = load_dataset_spec(spec_path)
    if business_rules_path is not None:
        if output_path is not None:
            try:
                ensure_paths_distinct(business_rules_path, output_path)
            except RuntimeError:
                raise ValueError("unsafe filesystem path") from None
        if spec.business_rules is not None:
            raise ValueError("business rules are already embedded in the reviewed spec; use one rule source")
        spec.business_rules = load_business_rules(business_rules_path)
    if not rows_path.is_dir():
        raise ValueError(
            "validate expects a dataset output folder; pass the folder containing generated entity files"
        )
    policy = spec.generation_settings.execution_policy
    report_budget = None
    if policy is not None:
        from test_data_agent.io.scalable_validation import validate_scalable_bundle
        if output_path is not None:
            report_budget = generation_budget_for_invocation(max_seconds=policy.max_seconds)
        report = validate_scalable_bundle(spec, rows_path, budget=report_budget)
    else:
        rows_by_entity = load_dataset_rows(rows_path)
        report_budget = generation_budget_for_invocation()
        report = validate_dataset(rows_by_entity, spec, budget=report_budget)
    if output_path is not None:
        if report_budget is not None:
            report_budget.check("validation report preflight")
        try:
            ensure_paths_distinct(spec_path, output_path)
            with os.scandir(rows_path) as entries:
                for entry in entries:
                    if report_budget is not None:
                        report_budget.check("validation report input protection")
                    ensure_paths_distinct(Path(entry.path), output_path)
        except RuntimeError:
            # Path.resolve raises RuntimeError for symlink loops on Python 3.11/3.12.
            raise ValueError("unsafe filesystem path") from None
        if report_budget is not None:
            report_budget.check("validation report input protection")
        ensure_file_output_available(output_path, overwrite=overwrite)
        write_json_artifact(report, output_path, budget=report_budget, overwrite=overwrite)
    return report


def discover_relationships_command(args: argparse.Namespace) -> int:
    from test_data_agent.core.limits import enforce_profile_payload_size, enforce_output_payload_size
    from test_data_agent.io.artifacts import dataset_profile_fingerprint
    from test_data_agent.io.path_policy import atomic_binary_writer
    from test_data_agent.profiling.budget import LocalProfileBudget
    from test_data_agent.relationship_discovery import (
        RelationshipDiscoveryReport, mine_relationship_candidates,
    )

    ensure_paths_distinct(args.profile, args.output)
    require_output_suffix(args.output, {".json"}, "relationship report")
    ensure_file_output_available(args.output, overwrite=getattr(args, "overwrite", False))
    budget = LocalProfileBudget()
    profile = load_profile_or_spec(args.profile)
    if not isinstance(profile, DatasetProfile):
        raise ValueError("relationship discovery expects a dataset profile")
    enforce_profile_payload_size(len(profile.model_dump_json().encode("utf-8")))
    candidates = mine_relationship_candidates(profile, budget=budget)
    report = RelationshipDiscoveryReport(
        profile_fingerprint=dataset_profile_fingerprint(profile), candidates=candidates,
    )
    payload = report.model_dump_json(indent=2).encode("utf-8")
    enforce_profile_payload_size(len(payload))
    enforce_output_payload_size(len(payload), label="relationship report")
    budget.check_deadline("relationship report serialization")
    with atomic_binary_writer(
        args.output, overwrite=getattr(args, "overwrite", False),
        check_publication=lambda: budget.check_deadline("relationship report publication"),
    ) as handle:
        handle.write(payload)
    return 0


def infer_dataset_spec_command(args: argparse.Namespace) -> int:
    ensure_paths_distinct(args.profile, args.output)
    ensure_file_output_available(args.output, overwrite=getattr(args, "overwrite", False))
    loaded = load_profile_or_spec(args.profile)
    if isinstance(loaded, DatasetSpec):
        raise SystemExit(
            "infer-spec expects a dataset profile, not a dataset spec. "
            "JSON spec-only keys (schema_version, privacy_rules, privacy_settings, "
            "generation_settings, validation_settings) select spec parsing, even "
            "when profile fields are present. Use an unmodified profile-csv or "
            "other profiling-command artifact for inference; pass an existing "
            "spec to generate. Do not remove privacy settings merely to force "
            "profile parsing."
        )
    decimal_path = getattr(args, "decimal_fields", None)
    decimal_fields = None
    if decimal_path is not None:
        ensure_paths_distinct(decimal_path, args.output)
        try:
            decimal_fields = TypeAdapter(dict[str, FieldSpec]).validate_python(
                load_limited_yaml(read_limited_text(decimal_path))
            )
        except (ValidationError, ValueError):
            raise ValueError("reviewed decimal mapping is invalid; expected ENTITY.FIELD to exact decimal FieldSpec") from None
    rules_path = getattr(args, "business_rules", None)
    if rules_path is not None:
        ensure_paths_distinct(rules_path, args.output)
    count_pairs = getattr(args, "entity_count", ())
    entity_counts = dict(count_pairs)
    if len(entity_counts) != len(count_pairs):
        raise ValueError("entity count overrides must not repeat an entity")
    options_path = getattr(args, "inference_options", None)
    inference_options = None
    if options_path is not None:
        ensure_paths_distinct(options_path, args.output)
        try:
            text = read_limited_text(options_path, max_bytes=512 * 1024)
            payload = load_limited_json(text) if options_path.suffix.lower() == ".json" else load_limited_yaml(text)
            inference_options = parse_inference_options(payload)
        except (ValueError, YAMLError):
            raise ValueError("invalid inference options file") from None
    spec = infer_dataset_spec_artifact(
        loaded, output_path=args.output, count=args.count, decimal_fields=decimal_fields,
        entity_counts=entity_counts, max_total_rows=getattr(args, "max_total_rows", None),
        business_rules=load_business_rules(rules_path) if rules_path is not None else None,
        inference_options=inference_options,
        overwrite=getattr(args, "overwrite", False),
    )
    print(
        "Wrote dataset spec: "
        f"{display_untrusted_text(str(args.output), limit=240)} "
        f"({len(spec.entities)} entities)",
        file=sys.stderr,
    )
    return 0


def profile_parquet_command(args: argparse.Namespace) -> int:
    from test_data_agent.adapters.parquet_dataset import parquet_file_to_dataset_profile
    from test_data_agent.safety import assert_profile_safe

    budget = LocalProfileBudget()
    budget.check_deadline("Parquet CLI preflight")
    overwrite = getattr(args, "overwrite", False)
    ensure_paths_distinct(args.input, args.output)
    require_output_suffix(args.output, {".json"}, "profile output")
    ensure_file_output_available(args.output, overwrite=overwrite)
    profile = parquet_file_to_dataset_profile(args.input, table_name=args.table, budget=budget)
    assert_profile_safe(profile, budget=budget)
    write_json_artifact(profile, args.output, budget=budget, overwrite=overwrite)
    _print_profile_summary(args.output, profile.source_type, len(profile.entities))
    return 0


def profile_csv_command(args: argparse.Namespace) -> int:
    ensure_file_output_available(args.output, overwrite=getattr(args, "overwrite", False))
    write_csv_profile_artifact(
        args.input,
        output_path=args.output,
        table_name=args.table,
        local_category_fields=tuple(getattr(args, "local_category_fields", ())),
        overwrite=getattr(args, "overwrite", False),
    )
    write_profile_summary(args.output)
    return 0


def profile_postgres_command(args: argparse.Namespace, *, driver: Any) -> int:
    ensure_file_output_available(args.output, overwrite=getattr(args, "overwrite", False))
    config = PostgresConfig.from_env()
    try:
        profile = dataset_profile_from_postgres(
            PostgresClient(config=config, driver=driver),
            local_category_fields=tuple(getattr(args, "local_category_fields", ())),
        )
    except (PostgresClientError, PostgresProfileError) as exc:
        raise CliExternalServiceError(str(exc)) from None
    write_dataset_profile_artifact(profile, args.output, overwrite=getattr(args, "overwrite", False))
    write_profile_summary(args.output)
    return 0


def profile_query_command(args: argparse.Namespace, *, driver: Any) -> int:
    ensure_file_output_available(
        args.output,
        overwrite=getattr(args, "overwrite", False),
    )
    adapter = SqlQueryAdapter(args.adapter)
    browser_enabled = getattr(args, "trino_oauth_browser", False)
    if browser_enabled and adapter is not SqlQueryAdapter.TRINO:
        raise TrinoConfigurationError("OAuth2 browser authentication requires the Trino adapter")
    request = SqlQueryProfileRequest(
        adapter=adapter,
        source_id=args.source_id,
        entity=args.entity,
        query_file=args.query,
        limits=SqlQueryProfileLimits.from_env(),
    )
    try:
        if adapter is SqlQueryAdapter.POSTGRES:
            profile = profile_postgres_query_source(
                request,
                config=PostgresConfig.from_env(),
                driver=driver,
                local_category_fields=tuple(
                    getattr(args, "local_category_fields", ())
                ),
            )
        else:
            config = TrinoConfig.from_env()
            redirect = _cli_trino_oauth_redirect(config) if browser_enabled else None
            profile = profile_trino_query_source(
                request,
                config=config,
                driver=driver,
                oauth_redirect=redirect,
                local_category_fields=tuple(
                    getattr(args, "local_category_fields", ())
                ),
            )
    except (SqlQueryProfileError, SqlQuerySourceError) as exc:
        raise CliExternalServiceError(str(exc)) from None
    write_dataset_profile_artifact(profile, args.output, overwrite=getattr(args, "overwrite", False))
    write_profile_summary(args.output)
    return 0


def _cli_trino_oauth_redirect(config: TrinoConfig) -> Callable[[str], None]:
    """Explicit CLI-only browser opt-in, never the driver's console callback."""
    if config.authentication is None or config.authentication.method != "oauth2":
        raise TrinoConfigurationError("OAuth2 browser authentication requires TRINO_AUTH_METHOD=oauth2")
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        raise TrinoConfigurationError("OAuth2 browser authentication requires a local interactive terminal")

    def redirect(url: str) -> None:
        allowed = False
        try:
            if isinstance(url, str) and len(url) <= 8192 and not any(ord(char) < 32 for char in url):
                endpoint = urlsplit(url)
                allowed = (
                    endpoint.scheme == "https" and endpoint.hostname == config.host.lower()
                    and (endpoint.port or 443) == config.port
                    and endpoint.username is None and endpoint.password is None
                    and not endpoint.fragment
                )
        except ValueError:
            pass
        if not allowed:
            raise TrinoConfigurationError("OAuth2 browser redirect requires the configured HTTPS Trino origin")
        budget = current_query_work_budget()
        if budget is not None:
            budget.check_invocation_deadline()
        opened = False
        try:
            opened = webbrowser.open(url, new=2)
        except Exception:
            pass
        if not opened:
            raise TrinoConfigurationError("OAuth2 browser could not be opened")
        if budget is not None:
            budget.check_invocation_deadline()

    return redirect


def generate_dataset_from_csv_command(
    args: argparse.Namespace,
    *,
    business_rules_applier: BusinessRulesApplier | None = None,
) -> int:
    ensure_paths_distinct(args.input, args.output)
    ensure_file_output_available(args.output, overwrite=getattr(args, "overwrite", False))
    report, business_report = generate_dataset_from_csv_artifacts(
        args.input,
        count=args.count,
        seed=args.seed,
        output_path=args.output,
        output_format=OutputFormat(args.output_format),
        table_name=args.table,
        mode=args.mode,
        invalid_ratio=args.invalid_ratio,
        business_rules_applier=business_rules_applier,
        overwrite=getattr(args, "overwrite", False),
        local_category_fields=tuple(getattr(args, "local_category_fields", ())),
    )
    if should_fail_generation(report, business_report, args.mode):
        write_generation_errors(report, business_report)
        return 1
    write_generation_summary(args.output.parent)
    return 0


def profile_example_artifacts(
    input_folder: Path,
    *,
    output_path: Path,
    cache_dir: Path,
    use_cache: bool = True,
    rule_sample_rows: int = 50_000,
    local_category_fields: tuple[LocalCategoryField, ...] = (),
    overwrite: bool = True,
) -> DatasetProfile:
    require_output_suffix(output_path, {".json"}, "profile output")
    input_folder_resolved = input_folder.resolve(strict=True)
    output_resolved = output_path.resolve(strict=False)
    if output_resolved.parent == input_folder_resolved and output_resolved.suffix.lower() == ".csv":
        raise ValueError("profile output must not overwrite a source CSV")
    profile = profile_example_folder(
        input_folder,
        cache_dir=cache_dir,
        use_cache=use_cache,
        rule_sample_rows=rule_sample_rows,
        local_category_fields=local_category_fields,
    )
    assert_profile_safe(profile)
    write_json_artifact(profile, output_path, overwrite=overwrite)
    return profile


def generate_dataset_from_example_artifacts(
    input_folder: Path,
    *,
    output_folder: Path,
    seed: int,
    count: int | None,
    output_format: OutputFormat,
    cache_dir: Path,
    use_cache: bool = True,
    rule_sample_rows: int = 50_000,
    local_category_fields: tuple[LocalCategoryField, ...] = (),
    business_rules_path: Path | None = None,
) -> int:
    ensure_folders_distinct(input_folder, output_folder)
    ensure_empty_output_folder(output_folder)
    profile = profile_example_folder(
        input_folder,
        cache_dir=cache_dir,
        use_cache=use_cache,
        rule_sample_rows=rule_sample_rows,
        local_category_fields=local_category_fields,
    )
    spec = infer_dataset_spec(profile, count=count)
    if business_rules_path is not None:
        spec.business_rules = load_business_rules(business_rules_path)
    return generate_dataset_review_artifacts(
        profile,
        spec,
        output_folder=output_folder,
        output_format=output_format,
        seed=seed,
        source_folder=input_folder,
    )


def generate_dataset_from_example_command(args: argparse.Namespace) -> int:
    exit_code = generate_dataset_from_example_artifacts(
        args.input_folder,
        business_rules_path=getattr(args, "business_rules", None),
        output_folder=args.output,
        seed=args.seed,
        count=args.count,
        output_format=OutputFormat(args.output_format),
        cache_dir=args.cache_dir,
        use_cache=not args.no_cache,
        rule_sample_rows=args.rule_sample_rows,
        local_category_fields=tuple(getattr(args, "local_category_fields", ())),
    )
    write_generation_summary(args.output)
    return exit_code


def write_generation_errors(schema_report: Any, business_report: Any | None) -> None:
    for section in schema_report.sections:
        for error in section.errors:
            print(display_untrusted_text(str(error)), file=sys.stderr)
    if business_report is not None and not business_report.valid:
        print("business validation failed", file=sys.stderr)


def should_fail_generation(schema_report: Any, business_report: Any | None, mode: str) -> bool:
    # Mode selects generation, not whether failed validation is reported.
    # Keep the exported helper's mode argument for caller compatibility.
    if not schema_report.valid:
        return True
    return business_report is not None and not business_report.valid


def ensure_file_output_available(path: Path, *, overwrite: bool = False) -> None:
    existing = inspect_file_output(path)
    if existing is None:
        return
    if not overwrite:
        raise ValueError(f"output already exists: {path}. Use --overwrite to replace it.")


def write_profile_summary(profile_path: Path) -> None:
    try:
        profile = json.loads(profile_path.read_text())
    except (OSError, json.JSONDecodeError):
        print(
            f"Wrote safe profile: {display_untrusted_text(str(profile_path), limit=240)}",
            file=sys.stderr,
        )
        return
    _print_profile_summary(profile_path, str(profile.get("source_type", "profile")), len(profile.get("entities", [])))


def _print_profile_summary(profile_path: Path, source_type: str, entity_count: int) -> None:
    print(
        f"Wrote safe {display_untrusted_text(source_type)} profile: "
        f"{display_untrusted_text(str(profile_path), limit=240)} "
        f"({entity_count} entities)",
        file=sys.stderr,
    )


def write_generation_summary(artifact_folder: Path) -> None:
    manifest_path = artifact_folder / "generation_manifest.json"
    if not manifest_path.exists():
        return
    try:
        manifest = validate_generation_bundle(artifact_folder).model_dump(mode="json")
    except ValueError:
        print("Synthetic dataset bundle is incomplete", file=sys.stderr)
        return
    row_counts = manifest.get("row_counts", {})
    rows_text = (
        display_untrusted_text(
            ", ".join(f"{name}={count}" for name, count in row_counts.items())
        )
        if row_counts
        else "no rows"
    )
    validation = "passed" if manifest.get("validation_valid") else "failed"
    copied = "yes" if manifest.get("source_rows_copied") else "no"
    business = manifest.get("business_validation") or {}
    drift = business.get("distribution_bounds_violation_count", 0)
    if drift:
        print(f"Numeric generation-bound drift after assignments: {drift} cells; explicit business constraints are reported separately", file=sys.stderr)
    rules = manifest.get("effective_rules") or {}
    if validation == "failed" and rules.get("generation_mode") in {"mixed", "negative"}:
        print("Published controlled-invalid artifacts with validation evidence; exit status reflects failed validation", file=sys.stderr)
    print(
        "Generated synthetic dataset: "
        f"{display_untrusted_text(str(artifact_folder), limit=240)} | "
        f"rows: {rows_text} | seed: {manifest.get('seed')} | "
        f"validation: {validation} | source rows copied: {copied}",
        file=sys.stderr,
    )
