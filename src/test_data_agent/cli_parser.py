"""Reusable parsing primitives for the public command-line interface."""

from __future__ import annotations

import argparse
import sys
import textwrap
from pathlib import Path
from typing import Any, Never

from test_data_agent.cli_contract import (
    CliErrorCode,
    CliErrorDetail,
    CliErrorResponse,
)
from test_data_agent.cli_text import bound_untrusted_text, display_untrusted_text
from test_data_agent.core.privacy import LocalCategoryField
from test_data_agent.core.settings import (
    GenerationMode as CoreGenerationMode,
    OutputFormat as CoreOutputFormat,
)


class HelpfulArgumentParser(argparse.ArgumentParser):
    """Add a concrete recovery hint to argparse failures."""

    def __init__(
        self,
        *args: Any,
        json_errors: bool = False,
        **kwargs: Any,
    ) -> None:
        super().__init__(*args, **kwargs)
        self.json_errors = json_errors
        self._fixed_error_message: str | None = None

    def error(self, message: str) -> Never:
        if self._fixed_error_message is not None:
            message = self._fixed_error_message
        if self.json_errors:
            write_cli_error_response(
                code=CliErrorCode.INVALID_ARGUMENTS,
                message=message,
                command=self.prog,
                help_command=f"{self.prog} --help",
            )
            raise SystemExit(2)
        self.print_usage(sys.stderr)
        print(
            f"{self.prog}: error: {display_untrusted_text(message)}",
            file=sys.stderr,
        )
        print(f"Try '{self.prog} --help' for examples and options.", file=sys.stderr)
        raise SystemExit(2)


class JsonHelpfulArgumentParser(HelpfulArgumentParser):
    """Render parser failures as the public JSON error contract."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, json_errors=True, **kwargs)


class PublicHelpFormatter(
    argparse.RawDescriptionHelpFormatter,
    argparse.ArgumentDefaultsHelpFormatter,
):
    """Readable examples plus visible defaults for public command help."""

    def _fill_text(self, text: str, width: int, indent: str) -> str:
        if "\n" not in text:
            return textwrap.fill(
                text,
                width,
                initial_indent=indent,
                subsequent_indent=indent,
            )
        lines: list[str] = []
        for raw_line in text.splitlines():
            if not raw_line:
                lines.append("")
                continue
            leading = raw_line[: len(raw_line) - len(raw_line.lstrip())]
            content = raw_line.strip()
            wrapped = textwrap.wrap(
                content,
                max(20, width - len(leading)),
                subsequent_indent="  ",
            ) or [""]
            command = content.startswith(
                ("test-data-agent ", "python ", "python3 ", "TEST_DATA_AGENT_")
            )
            for index, part in enumerate(wrapped):
                continuation = " \\" if command and index < len(wrapped) - 1 else ""
                lines.append(f"{leading}{part}{continuation}")
        return "\n".join(lines)


def positive_int(value: str) -> int:
    parsed = int(value)
    if parsed < 1:
        raise argparse.ArgumentTypeError("must be greater than 0")
    return parsed


def entity_count(value: str) -> tuple[str, int]:
    name, separator, raw_count = value.rpartition("=")
    try:
        count = int(raw_count)
    except ValueError:
        raise argparse.ArgumentTypeError("expected ENTITY=POSITIVE_INTEGER") from None
    if not separator or not name or count <= 0:
        raise argparse.ArgumentTypeError("expected ENTITY=POSITIVE_INTEGER")
    return name, count


def non_negative_int(value: str) -> int:
    parsed = int(value)
    if parsed < 0:
        raise argparse.ArgumentTypeError("must be greater than or equal to 0")
    return parsed


def ratio(value: str) -> float:
    parsed = float(value)
    if not 0.0 <= parsed <= 1.0:
        raise argparse.ArgumentTypeError("must be between 0 and 1")
    return parsed


def local_category_field(value: str) -> LocalCategoryField:
    entity, separator, field = value.rpartition(".")
    if not separator:
        raise argparse.ArgumentTypeError("must use ENTITY.FIELD")
    try:
        return LocalCategoryField(entity=entity, field=field)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must use non-empty ENTITY.FIELD") from exc


def add_local_category_option(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--local-category",
        action="append",
        type=local_category_field,
        default=[],
        dest="local_category_fields",
        metavar="ENTITY.FIELD",
        help="Allow a reviewed bounded non-sensitive enum to remain local. Repeat per field.",
    )


def write_cli_error_response(
    *,
    code: CliErrorCode,
    message: str,
    command: str,
    help_command: str | None = None,
    exit_code: int = 2,
) -> None:
    response = CliErrorResponse(
        error=CliErrorDetail(
            code=code,
            message=bound_untrusted_text(message),
            command=bound_untrusted_text(command, limit=256),
            exit_code=exit_code,
            help=(
                bound_untrusted_text(help_command, limit=256)
                if help_command is not None
                else None
            ),
        )
    )
    print(response.model_dump_json(indent=2))


def add_common_runtime_options(parser: argparse.ArgumentParser) -> None:
    """Add automation and diagnostics flags without duplicating local options."""
    option_strings = {
        option
        for action in parser._actions
        for option in action.option_strings
    }
    if "--json" not in option_strings:
        parser.add_argument(
            "--json",
            action="store_true",
            dest="json_output",
            help="Write one versioned JSON document to stdout.",
        )
    if "--debug" not in option_strings:
        parser.add_argument(
            "--debug",
            action="store_true",
            help="Include a traceback for unexpected internal errors.",
        )


def register_completion_command(
    subparsers: argparse._SubParsersAction[HelpfulArgumentParser],
) -> None:
    parser = subparsers.add_parser(
        "completion",
        help="Generate shell completion from the installed command inventory.",
        description="Write a completion script for the installed CLI version.",
    )
    parser.add_argument(
        "shell",
        choices=["bash", "zsh", "fish", "powershell"],
        help="Shell whose completion script should be written to stdout.",
    )


def configure_completion_inventory(
    subparsers: argparse._SubParsersAction[HelpfulArgumentParser],
) -> None:
    commands = sorted(set(subparsers.choices))
    options: dict[str, tuple[str, ...]] = {}
    for command, command_parser in subparsers.choices.items():
        options[command] = tuple(
            sorted(
                {
                    option
                    for action in command_parser._actions
                    for option in action.option_strings
                    if option.startswith("--")
                }
            )
        )
    subparsers.choices["completion"].set_defaults(
        completion_commands=tuple(commands),
        completion_options=options,
    )


def register_dataset_commands(
    subparsers: argparse._SubParsersAction[HelpfulArgumentParser],
    *,
    generate_epilog: str,
) -> None:
    """Register dataset profiling, generation, and validation commands."""
    capacity_parser = subparsers.add_parser("estimate-capacity", help="Forecast file/database size and optionally calibrate generation time.")
    capacity_parser.add_argument("spec", type=Path, help="Reviewed DatasetSpec YAML/JSON.")
    capacity_parser.add_argument("--database", choices=["logical", "postgresql"], default="logical")
    capacity_parser.add_argument("--calibrate", action="store_true", help="Generate a bounded temporary synthetic sample for local size/time calibration.")
    capacity_parser.add_argument("--sample-rows", type=positive_int, default=2000)
    capacity_parser.add_argument("--no-cache", action="store_true", help="Skip the one-hour local aggregate calibration cache.")
    generate_parser = subparsers.add_parser(
        "generate",
        help="Generate a dataset from a DatasetSpec, or from a safe profile with --profile.",
        description="Generate synthetic rows from a DatasetSpec file or safe profile metadata.",
        epilog=generate_epilog,
        formatter_class=PublicHelpFormatter,
    )
    generate_parser.add_argument("spec", nargs="?", type=Path, help="Reviewed DatasetSpec YAML/JSON.")
    generate_parser.add_argument("--profile", type=Path, help="Safe profile JSON to generate from instead of a spec file.")
    generate_parser.add_argument("--count", type=positive_int, help="Override generated row count per entity.")
    generate_parser.add_argument("--mode", choices=[item.value for item in CoreGenerationMode], help="Dataset modes: valid, mixed, negative, edge (valid boundaries), load_test (10x volume; --count overrides).")
    generate_parser.add_argument("--invalid-ratio", type=ratio, help="Override saved invalid share for mixed/negative modes, between 0 and 1.")
    generate_parser.add_argument("--seed", type=non_negative_int, help="Deterministic seed for the same ordered spec and environment; changing entity order changes output.")
    generate_parser.add_argument("--format", choices=[item.value for item in CoreOutputFormat], dest="output_format", help="Output format for generated rows.")
    generate_parser.add_argument("--output", "-o", type=Path, help="Output folder for DatasetSpec generation, or output file for --profile.")
    generate_parser.add_argument("--business-rules", type=Path, help="Optional YAML/JSON business rules to enforce and validate.")
    generate_parser.add_argument("--overwrite", action="store_true", help="Replace the complete output folder or an existing single-entity file bundle.")
    generate_parser.add_argument(
        "--stream-csv", action="store_true",
        help="Stream eligible CSV with tiled-v1 seeds; up to 1,000,000 rows and 25,000,000 cells. Rules and relationships retain the ordinary path.",
    )
    generate_parser.add_argument(
        "--workers", type=int, choices=range(1, 5),
        help="Generation processes for --stream-csv (default: 4).",
    )

    postgres_sql_parser = subparsers.add_parser(
        "export-postgres-sql",
        help="Generate and export one validated PostgreSQL SQL file.",
        description=(
            "Generate deterministic synthetic rows from a reviewed DatasetSpec "
            "and atomically write one PostgreSQL SQL file."
        ),
        epilog=(
            "Example:\n"
            "  test-data-agent export-postgres-sql dataset_spec.yaml "
            "--seed 12345 --output out/dataset.sql"
        ),
        formatter_class=PublicHelpFormatter,
    )
    postgres_sql_parser.add_argument("spec", type=Path, help="Reviewed DatasetSpec YAML/JSON.")
    postgres_sql_parser.add_argument("--seed", type=non_negative_int, help="Deterministic seed; defaults to the spec seed, then 0.")
    postgres_sql_parser.add_argument("--count", type=positive_int, help="Override generated row count per entity.")
    postgres_sql_parser.add_argument("--business-rules", type=Path, help="Apply and validate the same business rules as generate before writing SQL.")
    postgres_sql_parser.add_argument("--output", "-o", type=Path, required=True, help="PostgreSQL .sql file to write.")
    postgres_sql_parser.add_argument("--overwrite", action="store_true", help="Allow atomically replacing an existing SQL file.")

    profile_example_parser = subparsers.add_parser(
        "profile-example",
        aliases=["profile-csv-folder"],
        help="Create a safe profile from a folder of related CSV files.",
        description="Profile a CSV folder without writing source rows or raw PII to the profile.",
        epilog=(
            "Example:\n"
            "  test-data-agent profile-example data/example_dataset "
            "--output out/profile.json\n\n"
            "Then review the profile and run:\n"
            "  test-data-agent infer-spec out/profile.json --output out/dataset_spec.yaml"
        ),
        formatter_class=PublicHelpFormatter,
    )
    profile_example_parser.add_argument("input_folder", type=Path, help="Folder containing one CSV file per table.")
    profile_example_parser.add_argument("--output", "-o", type=Path, required=True, help="Profile JSON to write.")
    profile_example_parser.add_argument("--cache-dir", type=Path, default=Path(".test_data_agent_cache/profiles"), help="Safe profile cache directory.")
    profile_example_parser.add_argument("--no-cache", action="store_true", help="Force a fresh profile instead of reusing the cache.")
    profile_example_parser.add_argument("--rule-sample-rows", type=positive_int, metavar="N", default=50_000, help="Rows sampled for relationship and rule mining.")
    profile_example_parser.add_argument("--overwrite", action="store_true", help="Allow replacing an existing profile JSON.")
    add_local_category_option(profile_example_parser)

    discovery_parser = subparsers.add_parser(
        "discover-relationships", help="Save metadata-only relationship hypotheses for human review.",
        description="Use a saved profile only. No database access, provider call or relationship activation.",
        formatter_class=PublicHelpFormatter,
    )
    discovery_parser.add_argument("profile", type=Path, help="Safe profile JSON containing authorized entities only.")
    discovery_parser.add_argument("--output", "-o", type=Path, required=True, help="Review-only candidate JSON report.")
    discovery_parser.add_argument("--overwrite", action="store_true", help="Allow replacing an existing candidate report.")

    schema_import_parser = subparsers.add_parser(
        "import-json-schema",
        help="Save a reviewable DatasetSpec from a bounded local JSON Schema.",
        description=(
            "Import a flat, required, non-nullable JSON Schema subset. "
            "Writes a new JSON spec only; review it before generating rows. "
            "DatasetSpec validation retains scalar coercion; it is not raw JSON Schema validation."
        ),
        formatter_class=PublicHelpFormatter,
    )
    schema_import_parser.add_argument("input", type=Path, help="Local UTF-8 JSON Schema file.")
    schema_import_parser.add_argument("--entity", required=True, help="Entity name for the candidate spec.")
    schema_import_parser.add_argument("--count", type=positive_int, required=True, help="Planned synthetic row count.")
    schema_import_parser.add_argument("--seed", type=non_negative_int, required=True, help="Explicit deterministic generation seed.")
    schema_import_parser.add_argument("--output", "-o", type=Path, required=True, help="New DatasetSpec .json file; existing files are refused.")
    schema_import_parser.add_argument(
        "--debug", action="store_true",
        help="Keep import failures sanitized; raw input tracebacks are suppressed.",
    )

    ddl_import_parser = subparsers.add_parser(
        "import-postgres-ddl",
        help="Save a reviewable DatasetSpec from bounded local PostgreSQL DDL.",
        description=(
            "Parse a restricted local CREATE TABLE subset without executing SQL. "
            "Writes a new JSON spec only; review it before generating rows. "
            "Nullable columns and independent UNIQUE/composite keys are refused."
        ),
        formatter_class=PublicHelpFormatter,
    )
    ddl_import_parser.add_argument("input", type=Path, help="Local UTF-8 PostgreSQL DDL file (64 KiB maximum).")
    ddl_import_parser.add_argument("--count", type=positive_int, required=True, help="Planned synthetic row count per table.")
    ddl_import_parser.add_argument("--seed", type=non_negative_int, required=True, help="Explicit deterministic generation seed.")
    ddl_import_parser.add_argument("--output", "-o", type=Path, required=True, help="New DatasetSpec .json file; existing files are refused.")
    ddl_import_parser.add_argument("--debug", action="store_true", help="Keep DDL failures sanitized; raw input tracebacks are suppressed.")

    infer_spec_parser = subparsers.add_parser(
        "infer-spec",
        help="Infer a reusable DatasetSpec YAML from a safe profile.",
        description="Turn a safe profile JSON into a DatasetSpec YAML recipe for generation.",
        epilog=(
            "Example:\n"
            "  test-data-agent infer-spec out/profile.json "
            "--count 100 --output out/dataset_spec.yaml\n\n"
            "Review the spec before passing it to the generate command."
        ),
        formatter_class=PublicHelpFormatter,
    )
    infer_spec_parser.add_argument("profile", type=Path, help="Safe profile JSON.")
    infer_spec_parser.add_argument("--output", "-o", type=Path, required=True, help="DatasetSpec YAML/JSON to write.")
    infer_spec_parser.add_argument("--count", type=positive_int, help="Override row count per entity in the inferred spec.")
    infer_spec_parser.add_argument("--entity-count", action="append", type=entity_count, default=[], metavar="ENTITY=COUNT", help="Override one exact entity name; repeat for different entities. Takes precedence over --count.")
    infer_spec_parser.add_argument("--max-total-rows", type=positive_int, help="Reject inference if the sum of planned entity counts exceeds this ceiling. This planning guard is not persisted in the spec.")
    infer_spec_parser.add_argument("--business-rules", type=Path, help="Embed typed business rules in the inferred specification for review and all generation interfaces.")
    infer_spec_parser.add_argument("--decimal-fields", type=Path, help="Reviewed JSON/YAML mapping ENTITY.FIELD to exact decimal FieldSpec with synthetic bounds; CSV numeric replacements require numeric_measure.")
    infer_spec_parser.add_argument("--inference-options", type=Path, help="Versioned JSON/YAML options for profile inference.")
    infer_spec_parser.add_argument("--overwrite", action="store_true", help="Allow replacing an existing spec file.")

    profile_csv_parser = subparsers.add_parser(
        "profile-csv",
        help="Create a safe profile from one CSV file.",
        description="Profile one CSV file into safe metadata: schema, distributions, ranges, and masked sensitive patterns.",
        epilog=(
            "Example:\n"
            "  test-data-agent profile-csv data/customers.csv "
            "--output out/customers_profile.json\n\n"
            "For the complete one-command workflow, use generate-from-csv."
        ),
        formatter_class=PublicHelpFormatter,
    )
    profile_csv_parser.add_argument("input", type=Path, help="Source CSV file. Source rows are not copied to the profile.")
    profile_csv_parser.add_argument("--table", type=str, help="Table/entity name to use in the profile.")
    profile_csv_parser.add_argument("--output", "-o", type=Path, required=True, help="Profile JSON to write.")
    profile_csv_parser.add_argument("--overwrite", action="store_true", help="Allow replacing an existing profile JSON.")
    add_local_category_option(profile_csv_parser)

    parquet_parser = subparsers.add_parser(
        "profile-parquet", help="Create a safe metadata profile from one Parquet file.",
        formatter_class=PublicHelpFormatter,
    )
    parquet_parser.add_argument("input", type=Path, help="Source Parquet file; rows are not retained.")
    parquet_parser.add_argument("--table", type=str, help="Table/entity name.")
    parquet_parser.add_argument("--output", "-o", type=Path, required=True, help="Profile JSON to write.")
    parquet_parser.add_argument("--overwrite", action="store_true", help="Replace an existing profile JSON.")

    from test_data_agent.cli_transformation_candidate import _add_execution_arguments

    transform_execute_parser = subparsers.add_parser(
        "transform-execute",
        formatter_class=PublicHelpFormatter,
        help="Execute a separately reviewed local mixed-origin transformation.",
    )
    _add_execution_arguments(transform_execute_parser)
    transform_approve_parser = subparsers.add_parser(
        "transform-approve", formatter_class=PublicHelpFormatter,
        help="Confirm an exact reviewed transformation at the local terminal.")
    transform_approve_parser.add_argument("source", type=Path)
    transform_approve_parser.add_argument("policy", type=Path)
    transform_approve_parser.add_argument("receipt", type=Path)
    transform_approve_parser.add_argument("--snapshot-sha256", required=True)
    transform_approve_parser.add_argument("--table")
    transform_approve_parser.add_argument("--max-total-input-bytes", type=int, metavar="BYTES")

    transform_review_parser = subparsers.add_parser(
        "transform-review",
        help="Review a transformation snapshot and policy without executing it.",
        description=("Read one fixed source snapshot and a local behavior policy. "
                     "The policy selects CSV, Parquet or an already captured query result; "
                     "this command does not capture query results or connect to databases. "
                     "Show value-free field decisions and a snapshot digest; "
                     "do not approve or transform source data. "
                     "With --decide, interactively edit and save sensitivity decisions."),
        formatter_class=PublicHelpFormatter,
    )
    transform_review_parser.add_argument("source", type=Path, help="Local source snapshot file; format selected by policy.")
    transform_review_parser.add_argument("policy", type=Path, help="Local behavior-policy YAML file.")
    transform_review_parser.add_argument("--table", type=str, help="Entity name; defaults to source filename stem.")
    transform_review_parser.add_argument(
        "--decide", action="store_true",
        help="Interactively edit each sensitivity decision and explicitly save the policy in place; not approval.",
    )
    transform_review_parser.add_argument(
        "--edit-actions", action="store_true",
        help="With --decide, also choose field actions, mapping declarations and unmatched behavior.",
    )
    transform_review_parser.add_argument(
        "--edit-formats", action="store_true",
        help="With --decide, edit field temporal-format metadata; does not execute conversion.",
    )
    transform_review_parser.add_argument(
        "--trace", action="store_true",
        help="Include bounded, value-free exact-text match ordinals and counts.",
    )

    profile_postgres_parser = subparsers.add_parser(
        "profile-postgres",
        help="Create a safe profile from an allowlisted PostgreSQL source.",
        description=(
            "Profile PostgreSQL metadata and bounded aggregates through the "
            "read-only POSTGRES_* configuration, including optional "
            "credential-free POSTGRES_JDBC_URL endpoint syntax."
        ),
        epilog=(
            "Example:\n"
            "  test-data-agent profile-postgres --output out/profile.json\n\n"
            "Install the postgres extra and configure the required schema, table, "
            "and column allowlists first."
        ),
        formatter_class=PublicHelpFormatter,
    )
    profile_postgres_parser.add_argument("--output", "-o", type=Path, required=True, help="Safe profile JSON to write.")
    profile_postgres_parser.add_argument("--overwrite", action="store_true", help="Allow replacing an existing profile JSON.")
    add_local_category_option(profile_postgres_parser)

    profile_query_parser = subparsers.add_parser(
        "profile-query",
        help="Create a safe profile from one reviewed SQL query file.",
        description=(
            "Profile one bounded PostgreSQL or Trino SELECT as a virtual "
            "aggregate-only source. Query rows are never returned or copied."
        ),
        epilog=(
            "Example:\n"
            "  test-data-agent profile-query query.sql --adapter postgres "
            "--source-id warehouse --entity paid_orders "
            "--output out/profile.json\n\n"
            "The adapter's exact table/column allowlists and resource budgets "
            "remain mandatory."
        ),
        formatter_class=PublicHelpFormatter,
    )
    profile_query_parser.add_argument(
        "query",
        type=Path,
        help="UTF-8 SQL file containing exactly one allowed SELECT.",
    )
    profile_query_parser.add_argument(
        "--adapter",
        choices=("postgres", "trino"),
        required=True,
        help="Database adapter used to parse and profile the query.",
    )
    profile_query_parser.add_argument(
        "--source-id",
        required=True,
        help="Stable identifier for the virtual source.",
    )
    profile_query_parser.add_argument(
        "--entity",
        required=True,
        help="Entity name assigned to the derived relation.",
    )
    profile_query_parser.add_argument(
        "--output",
        "-o",
        type=Path,
        required=True,
        help="Safe profile JSON to write.",
    )
    profile_query_parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Allow replacing an existing profile JSON.",
    )
    profile_query_parser.add_argument(
        "--trino-oauth-browser", action="store_true",
        help="Explicit local-terminal OAuth2 browser opt-in for Trino; never prints authentication URLs.",
    )

    add_local_category_option(profile_query_parser)

    generate_csv_parser = subparsers.add_parser(
        "generate-from-csv",
        help="Generate a synthetic single-table dataset directly from one CSV file.",
        description="Profile one CSV file, infer a DatasetSpec, generate synthetic rows, and validate the result.",
        epilog=(
            "Example:\n"
            "  test-data-agent generate-from-csv data/customers.csv "
            "--count 25 --seed 12345 --format csv --output out/customers.csv\n\n"
            "Writes csv_profile.json, dataset_spec.json, validation_report.json, "
            "and generation_manifest.json next to the output file."
        ),
        formatter_class=PublicHelpFormatter,
    )
    generate_csv_parser.add_argument("input", type=Path, help="Source CSV file used only for safe metadata.")
    generate_csv_parser.add_argument("--count", type=positive_int, required=True, help="Number of synthetic rows to generate.")
    generate_csv_parser.add_argument("--mode", choices=[item.value for item in CoreGenerationMode], default="valid", metavar="MODE", help="Modes: valid, mixed, negative, edge (valid boundaries), load_test (10x volume).")
    generate_csv_parser.add_argument("--invalid-ratio", type=ratio, default=0.0, help="Share of invalid values for mixed/negative modes, between 0 and 1.")
    generate_csv_parser.add_argument("--seed", type=non_negative_int, required=True, help="Deterministic seed for the same ordered spec and environment; changing entity order changes output.")
    generate_csv_parser.add_argument("--format", choices=[item.value for item in CoreOutputFormat], required=True, dest="output_format", help="Output format for generated rows.")
    generate_csv_parser.add_argument("--output", "-o", type=Path, required=True, help="Generated output file.")
    generate_csv_parser.add_argument("--table", type=str, help="Table/entity name to use for the generated dataset.")
    generate_csv_parser.add_argument("--business-rules", type=Path, help="Optional YAML/JSON business rules to enforce and validate.")
    generate_csv_parser.add_argument("--overwrite", action="store_true", help="Allow replacing an existing single-entity bundle.")
    add_local_category_option(generate_csv_parser)

    validate_parser = subparsers.add_parser(
        "validate",
        help="Validate generated rows against a DatasetSpec.",
        description="Validate generated files and optionally write a validation_report.json.",
        epilog=(
            "Example:\n"
            "  test-data-agent validate dataset_spec.yaml out/generated "
            "--output out/generated/revalidation_report.json\n\n"
            "The rows argument must be the generated dataset folder, not one data file."
        ),
        formatter_class=PublicHelpFormatter,
    )
    validate_parser.add_argument("spec", type=Path, help="DatasetSpec YAML/JSON.")
    validate_parser.add_argument("rows", type=Path, help="Generated output folder.")
    validate_parser.add_argument("--business-rules", type=Path, help="Validate rules without modifying the supplied rows; embedded rules are used by default.")
    validate_parser.add_argument("--output", "-o", type=Path, help="Validation report JSON to write.")
    validate_parser.add_argument("--overwrite", action="store_true", help="Allow replacing an existing validation report.")

    generate_example_parser = subparsers.add_parser(
        "generate-from-example",
        aliases=["generate-from-csv-folder"],
        help="Generate a related multi-table dataset from a folder of CSV examples.",
        description="Profile a CSV folder, infer a DatasetSpec, generate synthetic related tables, and validate them.",
        epilog=(
            "Example:\n"
            "  test-data-agent generate-from-example data/example_dataset "
            "--count 25 --seed 12345 --format csv --output out/example_dataset\n\n"
            "Writes profile.json, dataset_spec.yaml, validation_report.json, "
            "generation_manifest.json, and one synthetic data file per entity."
        ),
        formatter_class=PublicHelpFormatter,
    )
    generate_example_parser.add_argument("input_folder", type=Path, help="Folder containing one CSV file per table.")
    generate_example_parser.add_argument("--output", "-o", type=Path, required=True, help="Output folder for generated tables and review artifacts.")
    generate_example_parser.add_argument("--business-rules", type=Path, help="Embed, apply and validate reviewed business rules for every output format.")
    generate_example_parser.add_argument("--seed", type=non_negative_int, required=True, help="Deterministic seed for the same ordered spec and environment; changing entity order changes output.")
    generate_example_parser.add_argument("--count", type=positive_int, help="Override generated row count per entity.")
    generate_example_parser.add_argument("--format", choices=[item.value for item in CoreOutputFormat], required=True, dest="output_format", help="Output format for generated rows.")
    generate_example_parser.add_argument("--cache-dir", type=Path, default=Path(".test_data_agent_cache/profiles"), help="Safe profile cache directory.")
    generate_example_parser.add_argument("--no-cache", action="store_true", help="Force a fresh profile instead of reusing the cache.")
    generate_example_parser.add_argument("--rule-sample-rows", type=positive_int, metavar="N", default=50_000, help="Rows sampled for relationship and rule mining.")
    add_local_category_option(generate_example_parser)


def register_utility_commands(
    subparsers: argparse._SubParsersAction[HelpfulArgumentParser],
) -> None:
    """Register environment and audit utility commands."""
    demo_parser = subparsers.add_parser(
        "demo",
        help="Generate a deterministic offline demo dataset.",
        description=(
            "Run the installed package against a bundled fictional fixture "
            "without network access or optional integrations."
        ),
    )
    demo_parser.add_argument(
        "--output",
        "-o",
        type=Path,
        required=True,
        help="New folder for generated demo data and review artifacts.",
    )

    doctor_parser = subparsers.add_parser(
        "doctor",
        help="Run local environment and fixture smoke checks.",
        description="Check Python, installed features, and a small synthetic generation smoke test.",
        epilog=(
            "Examples:\n"
            "  test-data-agent doctor\n"
            "  test-data-agent doctor --require-extra gigachat"
        ),
        formatter_class=PublicHelpFormatter,
    )
    doctor_parser.add_argument("--skip-smoke", action="store_true", help="Only check Python and importable dependencies.")
    doctor_parser.add_argument(
        "--require-extra",
        action="append",
        choices=[
            "parquet",
            "profiling",
            "mcp",
            "trino",
            "postgres",
            "openai",
            "gigachat",
            "all",
        ],
        metavar="EXTRA",
        default=[],
        help="Fail when an optional feature is unavailable. Repeat to require multiple extras.",
    )

    audit_verify_parser = subparsers.add_parser(
        "audit-verify",
        help="Verify an HMAC-authenticated MCP audit log.",
        description="Verify the complete HMAC chain of a metadata-only MCP audit JSONL file.",
        epilog=(
            "Example:\n"
            "  TEST_DATA_AGENT_AUDIT_KEY_FILE=/run/secrets/audit.key "
            "test-data-agent audit-verify logs/mcp-audit.jsonl"
        ),
        formatter_class=PublicHelpFormatter,
    )
    audit_verify_parser.add_argument("log", type=Path, help="Audit JSONL file to verify.")


def register_examples_command(
    subparsers: argparse._SubParsersAction[HelpfulArgumentParser],
    *,
    examples_text: str,
) -> None:
    """Register the copy-ready workflow examples command."""
    subparsers.add_parser(
        "examples",
        help="Show copy-ready examples for common workflows.",
        description=examples_text,
        formatter_class=PublicHelpFormatter,
    )


def _add_agent_json_option(
    parser: argparse.ArgumentParser,
    *,
    help_text: str = "Write the versioned agent result as JSON.",
) -> None:
    """Register the agent JSON flag with the original command help."""
    parser.add_argument(
        "--json",
        action="store_true",
        dest="json_output",
        help=help_text,
    )


def _add_agent_workspace_argument(
    parser: argparse.ArgumentParser,
    *,
    help_text: str = "Awaiting-approval workspace created by agent-plan.",
) -> None:
    """Register an agent workspace positional with its original help."""
    parser.add_argument("workspace", type=Path, help=help_text)


def register_agent_commands(
    subparsers: argparse._SubParsersAction[HelpfulArgumentParser],
) -> None:
    """Register review-gated agent workflow commands."""
    agent_plan_parser = subparsers.add_parser(
        "agent-plan",
        help="Plan a safe agent workflow and stop before generation.",
        description="Profile input data, infer a reviewable DatasetSpec, and require approval before generation.",
        epilog=(
            "Example:\n"
            "  test-data-agent agent-plan data/example_dataset "
            "--workspace out/agent --count 25 --seed 12345 --format csv\n"
            "  test-data-agent agent-review out/agent\n"
            "  test-data-agent agent-approve out/agent "
            "--reviewed-spec-sha256 SHA256_FROM_STATUS"
        ),
        formatter_class=PublicHelpFormatter,
    )
    agent_plan_parser.add_argument(
        "source",
        type=Path,
        help="CSV file, CSV folder, or safe profile JSON.",
    )
    agent_plan_parser.add_argument(
        "--source-type",
        choices=["csv", "csv-folder", "profile"],
        help="Override automatic CSV, CSV-folder, or safe-profile detection.",
    )
    agent_plan_parser.add_argument(
        "--workspace",
        type=Path,
        required=True,
        help="Empty folder for agent artifacts.",
    )
    agent_plan_parser.add_argument(
        "--count",
        type=positive_int,
        default=100,
        help="Synthetic row count per entity.",
    )
    agent_plan_parser.add_argument(
        "--seed",
        type=non_negative_int,
        default=12345,
        help="Deterministic generation seed.",
    )
    agent_plan_parser.add_argument(
        "--format",
        choices=[item.value for item in CoreOutputFormat],
        default="csv",
        dest="output_format",
    )
    agent_plan_parser.add_argument(
        "--mode",
        choices=[item.value for item in CoreGenerationMode],
        default="valid",
    )
    agent_plan_parser.add_argument(
        "--invalid-ratio",
        type=ratio,
        default=0.0,
    )
    agent_plan_parser.add_argument(
        "--table",
        type=str,
        help="Table/entity name for single CSV sources.",
    )
    agent_plan_parser.add_argument(
        "--rule-sample-rows",
        type=positive_int,
        default=50_000,
    )
    agent_plan_parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Force a fresh profile instead of reusing the metadata-only cache.",
    )
    agent_plan_parser.add_argument("--execution-policy", type=Path, help="Explicit bounded scalable-v1 or scalable-relational-v1 policy JSON to include in human review.")
    add_local_category_option(agent_plan_parser)
    _add_agent_json_option(agent_plan_parser)

    agent_approve_parser = subparsers.add_parser(
        "agent-approve",
        help="Approve a planned agent workflow and generate synthetic data.",
        description="Load a prepared agent workspace, use the reviewed DatasetSpec, generate data, and validate it.",
        epilog=(
            "Example:\n"
            "  test-data-agent agent-review out/agent\n"
            "  test-data-agent agent-approve out/agent "
            "--reviewed-spec-sha256 SHA256_FROM_STATUS\n\n"
            "Run this only after reviewing out/agent/dataset_spec.yaml and "
            "recording the fingerprint reported by agent-review."
        ),
        formatter_class=PublicHelpFormatter,
    )
    _add_agent_workspace_argument(
        agent_approve_parser, help_text="Workspace created by agent-plan.",
    )
    agent_approve_parser.add_argument(
        "--reviewed-spec-sha256",
        required=True,
        help="SHA-256 reported by agent-review for the exact reviewed DatasetSpec.",
    )
    _add_agent_json_option(agent_approve_parser)

    agent_recover_parser = subparsers.add_parser(
        "agent-recover",
        help="Finish publishing an interrupted approved agent run.",
        description=(
            "Revalidate an existing generated bundle and publish missing completion "
            "metadata without regenerating rows."
        ),
        epilog=(
            "Example:\n"
            "  test-data-agent agent-status out/agent\n"
            "  test-data-agent agent-recover out/agent "
            "--reviewed-spec-sha256 SHA256_FROM_STATUS\n\n"
            "Use this only when agent-status reports recovery_required."
        ),
        formatter_class=PublicHelpFormatter,
    )
    _add_agent_workspace_argument(
        agent_recover_parser, help_text="Workspace whose approval was interrupted.",
    )
    agent_recover_parser.add_argument(
        "--reviewed-spec-sha256",
        required=True,
        help="SHA-256 reported by agent-status for the reviewed DatasetSpec.",
    )
    _add_agent_json_option(agent_recover_parser)

    agent_advise_parser = subparsers.add_parser(
        "agent-advise",
        help="Ask an optional AI provider to propose safe DatasetSpec changes.",
        description=(
            "Send safe profile metadata to a configured provider, validate its "
            "structured proposal, and stop for another human review."
        ),
        epilog=(
            "Example:\n"
            "  python3 -m pip install \"agent-paranoid-android[gigachat]\"\n"
            "  test-data-agent agent-advise out/agent --provider gigachat\n"
            "  test-data-agent agent-review out/agent\n\n"
            "The provider receives metadata, not source rows. This command never "
            "approves a spec or generates data."
        ),
        formatter_class=PublicHelpFormatter,
    )
    _add_agent_workspace_argument(agent_advise_parser)
    agent_advise_parser.add_argument(
        "--provider",
        choices=["openai", "gigachat"],
        default="openai",
        help="Structured-output provider. GigaChat support is experimental.",
    )
    agent_advise_parser.add_argument(
        "--model",
        help="Provider model override. Uses the adapter default when omitted.",
    )
    _add_agent_json_option(
        agent_advise_parser,
        help_text="Write the versioned pending workspace status as JSON.",
    )

    agent_advisor_request_parser = subparsers.add_parser(
        "agent-advisor-request",
        help="Export safe metadata for an external AI advisor.",
        description=(
            "Write one fingerprint-bound advisor request JSON document to stdout "
            "without changing the workspace."
        ),
        epilog=(
            "Recommended external AI exchange:\n"
            "  test-data-agent agent-advisor-request out/agent "
            "--exchange > advisor_exchange.json\n\n"
            "Raw request for custom adapters:\n"
            "  test-data-agent agent-advisor-request out/agent "
            "> advisor_request.json\n\n"
            "Exchange mode separates trusted instructions, untrusted request "
            "metadata, and the AdvisorProposal JSON Schema."
        ),
        formatter_class=PublicHelpFormatter,
    )
    _add_agent_workspace_argument(agent_advisor_request_parser)
    agent_advisor_request_parser.add_argument(
        "--exchange",
        action="store_true",
        help=(
            "Include trusted instructions and the AdvisorProposal JSON Schema "
            "around the request."
        ),
    )
    agent_advisor_request_parser.set_defaults(json_output=True)

    agent_advisor_apply_parser = subparsers.add_parser(
        "agent-advisor-apply",
        help="Validate and apply an external AI proposal for review.",
        description=(
            "Read a bounded proposal JSON file, validate it against the workspace "
            "request, and update the pending DatasetSpec without generating data."
        ),
        epilog=(
            "Example:\n"
            "  test-data-agent agent-advisor-apply "
            "out/agent advisor_proposal.json\n\n"
            "Review dataset_spec.yaml after this command, then use agent-review "
            "and agent-approve with the exact reviewed fingerprint."
        ),
        formatter_class=PublicHelpFormatter,
    )
    _add_agent_workspace_argument(
        agent_advisor_apply_parser,
        help_text="Awaiting-approval workspace used to create the advisor request.",
    )
    agent_advisor_apply_parser.add_argument(
        "proposal",
        type=Path,
        help="Bounded regular JSON file containing an AdvisorProposal.",
    )
    _add_agent_json_option(
        agent_advisor_apply_parser,
        help_text="Write the versioned pending workspace status as JSON.",
    )

    agent_status_parser = subparsers.add_parser(
        "agent-status",
        help="Inspect a planned or completed agent workspace.",
        description="Read an agent workspace and report its phase, next action, and artifact summary.",
        epilog=(
            "Examples:\n"
            "  test-data-agent agent-status out/agent\n"
            "  test-data-agent agent-status out/agent --json\n\n"
            "Status inspection never generates data or changes the workspace."
        ),
        formatter_class=PublicHelpFormatter,
    )
    _add_agent_workspace_argument(
        agent_status_parser, help_text="Workspace created by agent-plan.",
    )
    _add_agent_json_option(
        agent_status_parser, help_text="Write the versioned status contract as JSON.",
    )

    agent_review_parser = subparsers.add_parser(
        "agent-review",
        help="Review the current DatasetSpec before approval.",
        description=(
            "Show a metadata-only field, relationship, privacy, and fingerprint "
            "checklist without changing the workspace."
        ),
        epilog=(
            "Examples:\n"
            "  test-data-agent agent-review out/agent\n"
            "  test-data-agent agent-review out/agent --json\n\n"
            "Review dataset_spec.yaml, then pass the reported current SHA-256 "
            "unchanged to agent-approve."
        ),
        formatter_class=PublicHelpFormatter,
    )
    _add_agent_workspace_argument(agent_review_parser)
    _add_agent_json_option(
        agent_review_parser,
        help_text="Write the versioned metadata-only review report as JSON.",
    )
