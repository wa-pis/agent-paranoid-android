import argparse
import csv
import json
from pathlib import Path

import pytest

import test_data_agent.agent as agent_module
import test_data_agent.agent_approval as agent_approval_module
import test_data_agent.cli as cli_module
from test_data_agent.agent import AgentRequest, AgentSourceType, plan_agent_request
from test_data_agent.advisor import AdvisorExchange, AdvisorProposal, AdvisorRequest
from test_data_agent.cli import main
from test_data_agent.cli_contract import CliExternalServiceError
from test_data_agent.cli_dependencies import CliDependencyError
from test_data_agent.postgres_config import PostgresConfigurationError


FIXTURE_CUSTOMERS = Path("tests/fixtures/customers.csv")
FIXTURE_EXAMPLE_DATASET = Path("tests/fixtures/example_dataset")


def test_cli_without_command_shows_starting_points(capsys) -> None:
    exit_code = main([])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert "Quick start:" in captured.out
    assert "test-data-agent doctor" in captured.out
    assert "test-data-agent generate-from-csv" in captured.out
    assert "test-data-agent examples" in captured.out
    assert "the following arguments are required: command" not in captured.out


def test_cli_help_mentions_quickstart_paths(capsys) -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["--help"])

    captured = capsys.readouterr()

    assert exc_info.value.code == 0
    assert "generate-from-csv" in captured.out
    assert "generate-from-example" in captured.out
    assert "doctor" in captured.out
    assert "generation_manifest.json" in captured.out
    assert "synthetic" in captured.out


def test_query_profile_help_freezes_file_only_safe_contract(capsys) -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["profile-query", "--help"])

    captured = capsys.readouterr()
    assert exc_info.value.code == 0
    assert "query.sql" in captured.out
    assert "--adapter" in captured.out
    assert "--source-id" in captured.out
    assert "--entity" in captured.out
    assert "Query rows are never returned or copied" in captured.out
    assert max(map(len, captured.out.splitlines())) <= 80


def test_help_is_checkout_free_and_readable_at_80_columns(
    monkeypatch,
    capsys,
) -> None:
    monkeypatch.setenv("COLUMNS", "80")

    with pytest.raises(SystemExit) as exc_info:
        main(["agent-plan", "--help"])

    captured = capsys.readouterr()
    assert exc_info.value.code == 0
    assert "tests/fixtures" not in captured.out
    assert "(default: 100)" in captured.out
    assert max(map(len, captured.out.splitlines())) <= 80


@pytest.mark.parametrize("width", [80, 120])
def test_all_public_help_respects_terminal_width(width, monkeypatch) -> None:
    monkeypatch.setenv("COLUMNS", str(width))
    parser = cli_module.build_parser([])
    subparsers = next(
        action
        for action in parser._actions
        if isinstance(action, argparse._SubParsersAction)
    )

    for command_parser in {id(value): value for value in subparsers.choices.values()}.values():
        assert max(map(len, command_parser.format_help().splitlines())) <= width


@pytest.mark.parametrize("shell", ["bash", "zsh", "fish", "powershell"])
def test_completion_is_generated_from_public_inventory(shell, capsys) -> None:
    assert main(["completion", shell]) == 0

    captured = capsys.readouterr()
    assert captured.err == ""
    assert "test-data-agent" in captured.out
    assert "generate-from-csv" in captured.out
    assert "--json" in captured.out or "-l json" in captured.out


def test_cli_examples_cover_supported_input_workflows(capsys) -> None:
    exit_code = main(["examples"])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert "One CSV file" in captured.out
    assert "Related CSV files" in captured.out
    assert "Reviewed DatasetSpec" in captured.out
    assert "Safe profile metadata" in captured.out
    assert "Review-first agent workflow" in captured.out


def test_cli_version_is_available(capsys) -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["--version"])

    captured = capsys.readouterr()

    assert exc_info.value.code == 0
    assert captured.out == f"test-data-agent {cli_module.__version__}\n"


def test_generate_without_input_shows_two_valid_forms(capsys) -> None:
    exit_code = main(["generate"])

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Error: choose a DatasetSpec path or --profile." in captured.err
    assert "test-data-agent generate dataset_spec.yaml" in captured.err
    assert "test-data-agent generate --profile profile.json" in captured.err
    assert "test-data-agent generate --help" in captured.err


def test_generate_rejects_two_input_sources_with_help(capsys) -> None:
    exit_code = main(["generate", "dataset_spec.yaml", "--profile", "profile.json"])

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "a DatasetSpec path and --profile cannot be used together" in captured.err
    assert "test-data-agent generate --help" in captured.err


def test_generate_does_not_accept_transformation_approval(capsys) -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["generate", "dataset_spec.yaml", "--output", "out",
              "--transformation-policy", "policy.yaml", "--receipt", "approval.json"])

    captured = capsys.readouterr()
    assert exc_info.value.code == 2
    assert "unrecognized arguments" in captured.err
    assert "test-data-agent --help" in captured.err


def test_generate_missing_output_has_recovery_hint(capsys) -> None:
    exit_code = main(["generate", "dataset_spec.yaml"])

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Error: dataset generation requires --output folder" in captured.err
    assert "test-data-agent generate --help" in captured.err


def test_argument_error_points_to_command_help(capsys) -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["profile-csv", "data.csv"])

    captured = capsys.readouterr()

    assert exc_info.value.code == 2
    assert "the following arguments are required: --output/-o" in captured.err
    assert "Try 'test-data-agent profile-csv --help'" in captured.err


def test_doctor_runs_quickstart_smoke_without_repository_fixture(
    tmp_path, monkeypatch, capsys
) -> None:
    monkeypatch.chdir(tmp_path)

    exit_code = main(["doctor"])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "python: ok" in captured.err
    assert "dependency pydantic: ok" in captured.err
    assert "quickstart smoke: ok" in captured.err
    assert "doctor passed" in captured.err


def test_doctor_can_skip_smoke(capsys) -> None:
    exit_code = main(["doctor", "--skip-smoke"])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "dependency pydantic: ok" in captured.err
    assert "quickstart smoke: ok" not in captured.err
    assert "doctor passed" in captured.err


def test_doctor_json_reports_explicit_local_states(capsys) -> None:
    assert main(["doctor", "--skip-smoke", "--json"]) == 0

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert captured.err == ""
    assert payload["schema_version"] == "1.0"
    assert payload["ok"] is True
    states = {check["name"]: check["status"] for check in payload["checks"]}
    assert states["python"] == "available"
    assert states["quickstart"] == "skipped"


def test_doctor_json_retains_checks_when_quickstart_fails(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def fail_quickstart(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("secret-local-path")

    monkeypatch.setattr(
        "test_data_agent.cli_doctor.generate_dataset_from_example_artifacts",
        fail_quickstart,
    )

    assert main(["doctor", "--json"]) == 1
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    states = {check["name"]: check["status"] for check in payload["checks"]}
    assert payload["ok"] is False
    assert payload["exit_code"] == 1
    assert states["python"] == "available"
    assert states["dependency:pydantic"] == "available"
    assert states["quickstart"] == "failed"
    assert "secret-local-path" not in captured.out + captured.err


def test_doctor_allows_missing_optional_extra(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    real_import = cli_module.importlib.import_module

    def import_without_pyarrow(name: str):
        if name == "pyarrow":
            raise ModuleNotFoundError("not installed", name=name)
        return real_import(name)

    monkeypatch.setattr(cli_module.importlib, "import_module", import_without_pyarrow)

    assert main(["doctor", "--skip-smoke"]) == 0
    assert "extra parquet: not installed (optional)" in capsys.readouterr().err


def test_doctor_fails_when_required_extra_is_missing(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    real_import = cli_module.importlib.import_module

    def import_without_pyarrow(name: str):
        if name == "pyarrow":
            raise ModuleNotFoundError("not installed", name=name)
        return real_import(name)

    monkeypatch.setattr(cli_module.importlib, "import_module", import_without_pyarrow)

    assert main(["doctor", "--skip-smoke", "--require-extra", "parquet"]) == 1
    captured = capsys.readouterr()
    assert "extra parquet: missing pyarrow" in captured.err
    assert "agent-paranoid-android[parquet]" in captured.err
    assert f"=={cli_module.__version__}" in captured.err


def test_doctor_runs_required_parquet_capability_smoke(capsys) -> None:
    assert main(["doctor", "--require-extra", "parquet"]) == 0

    captured = capsys.readouterr()
    assert "capability parquet: ok" in captured.err
    assert "doctor passed" in captured.err


def test_doctor_redacts_parquet_capability_failure(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        cli_module,
        "run_parquet_doctor_smoke",
        lambda *args: (_ for _ in ()).throw(RuntimeError("secret-provider-token")),
    )

    assert main(["doctor", "--require-extra", "parquet"]) == 1
    captured = capsys.readouterr()
    assert "capability parquet: failed" in captured.err
    assert "reinstall agent-paranoid-android[parquet]" not in captured.err
    assert "secret-provider-token" not in captured.err


def test_doctor_parquet_capability_failure_retains_json_checks(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    def fail_parquet_smoke(_fixture: Path, _output: Path) -> None:
        raise RuntimeError("secret-provider-token")

    monkeypatch.setattr(cli_module, "run_parquet_doctor_smoke", fail_parquet_smoke)

    assert main(["doctor", "--require-extra", "parquet", "--json"]) == 1
    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    checks = {check["name"]: check for check in payload["checks"]}
    assert captured.err == ""
    assert payload["ok"] is False
    assert payload["exit_code"] == 1
    assert checks["dependency:pydantic"]["status"] == "available"
    assert checks["extra:parquet"]["status"] == "available"
    assert checks["quickstart"]["status"] == "available"
    assert checks["capability:parquet"]["status"] == "failed"
    assert checks["capability:parquet"]["remediation"] == (
        "check local capability setup and rerun doctor"
    )
    assert "secret-provider-token" not in captured.out
    assert "reinstall" not in captured.out


def test_doctor_runs_required_mcp_capability_smoke(capsys) -> None:
    assert main(["doctor", "--require-extra", "mcp"]) == 0

    captured = capsys.readouterr()
    assert "capability mcp: ok" in captured.err
    assert "doctor passed" in captured.err


def test_doctor_redacts_mcp_capability_failure(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        cli_module,
        "run_mcp_doctor_smoke",
        lambda: (_ for _ in ()).throw(RuntimeError("secret-audit-key")),
    )

    assert main(["doctor", "--require-extra", "mcp"]) == 1
    captured = capsys.readouterr()
    assert "capability mcp: failed" in captured.err
    assert "reinstall agent-paranoid-android[mcp]" not in captured.err
    assert "secret-audit-key" not in captured.err


def test_doctor_runs_required_trino_capability_smoke(capsys) -> None:
    assert main(["doctor", "--require-extra", "trino"]) == 0

    captured = capsys.readouterr()
    assert "capability trino: ok" in captured.err
    assert "doctor passed" in captured.err


def test_doctor_redacts_trino_capability_failure(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        cli_module,
        "run_trino_doctor_smoke",
        lambda: (_ for _ in ()).throw(RuntimeError("secret-trino-password")),
    )

    assert main(["doctor", "--require-extra", "trino"]) == 1
    captured = capsys.readouterr()
    assert "capability trino: failed" in captured.err
    assert "reinstall agent-paranoid-android[trino]" not in captured.err
    assert "secret-trino-password" not in captured.err


def test_doctor_runs_required_openai_capability_smoke(capsys) -> None:
    assert main(["doctor", "--require-extra", "openai"]) == 0

    captured = capsys.readouterr()
    assert "capability openai: ok" in captured.err
    assert "doctor passed" in captured.err


def test_doctor_redacts_openai_capability_failure(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        cli_module,
        "run_openai_doctor_smoke",
        lambda: (_ for _ in ()).throw(RuntimeError("secret-provider-token")),
    )

    assert main(["doctor", "--require-extra", "openai"]) == 1
    captured = capsys.readouterr()
    assert "capability openai: failed" in captured.err
    assert "reinstall agent-paranoid-android[openai]" not in captured.err
    assert "secret-provider-token" not in captured.err


def test_agent_plan_and_approve_cli_flow(tmp_path, capsys) -> None:
    workspace = tmp_path / "agent"

    plan_exit = main(
        [
            "agent-plan",
            str(FIXTURE_EXAMPLE_DATASET),
            "--source-type",
            "csv-folder",
            "--workspace",
            str(workspace),
            "--count",
            "3",
            "--seed",
            "42",
            "--format",
            "csv",
        ]
    )

    plan_output = capsys.readouterr()

    assert plan_exit == 0
    assert "Agent plan ready:" in plan_output.err
    assert "Entities:" in plan_output.err
    assert "customers: 3 rows" in plan_output.err
    assert "Sensitive fields: customers.email" in plan_output.err
    assert "orders.customer_id -> customers.customer_id" in plan_output.err
    assert "confidence: 1.00" in plan_output.err
    assert "Warning: Entity and field names are untrusted metadata" in plan_output.err
    assert "current spec SHA-256:" in plan_output.err
    assert (workspace / "dataset_spec.yaml").is_file()
    assert not (workspace / "generated").exists()

    plan = json.loads((workspace / "agent_plan.json").read_text())
    approve_exit = main(
        [
            "agent-approve",
            str(workspace),
            "--reviewed-spec-sha256",
            plan["review"]["current_spec_sha256"],
        ]
    )

    approve_output = capsys.readouterr()
    manifest = json.loads((workspace / "generated" / "generation_manifest.json").read_text())

    assert approve_exit == 0
    assert "Agent generation completed:" in approve_output.err
    assert "source rows copied: no" in approve_output.err
    assert "approval receipt:" in approve_output.err
    assert manifest["source_rows_copied"] is False
    assert manifest["row_counts"] == {"customers": 3, "orders": 3}


def test_agent_plan_and_approve_cli_json_contract(tmp_path, capsys) -> None:
    workspace = tmp_path / "agent"

    plan_exit = main(
        [
            "agent-plan",
            str(FIXTURE_EXAMPLE_DATASET),
            "--workspace",
            str(workspace),
            "--count",
            "3",
            "--json",
        ]
    )

    planned_output = capsys.readouterr()
    planned = json.loads(planned_output.out)
    assert plan_exit == 0
    assert planned_output.err == ""
    assert planned["schema_version"] == "1.0"
    assert planned["phase"] == "awaiting_approval"
    assert planned["summary"]["metadata_trust"] == "untrusted"
    assert planned["summary"]["sensitive_fields"] == [
        {"entity": "customers", "field": "email"}
    ]

    approve_exit = main(
        [
            "agent-approve",
            str(workspace),
            "--reviewed-spec-sha256",
            planned["review"]["current_spec_sha256"],
            "--json",
        ]
    )

    approved_output = capsys.readouterr()
    approved = json.loads(approved_output.out)
    assert approve_exit == 0
    assert approved_output.err == ""
    assert approved["schema_version"] == "1.0"
    assert approved["phase"] == "completed"
    assert approved["summary"]["validation_valid"] is True
    assert approved["summary"]["source_rows_copied"] is False
    assert (
        approved["approval_receipt"]["reviewed_spec_sha256"]
        == planned["review"]["current_spec_sha256"]
    )


def test_agent_approve_cli_rejects_unreviewed_spec_fingerprint(
    tmp_path,
    capsys,
) -> None:
    workspace = tmp_path / "agent"
    assert (
        main(
            [
                "agent-plan",
                str(FIXTURE_EXAMPLE_DATASET),
                "--workspace",
                str(workspace),
            ]
        )
        == 0
    )
    capsys.readouterr()

    exit_code = main(
        [
            "agent-approve",
            str(workspace),
            "--reviewed-spec-sha256",
            "0" * 64,
            "--json",
        ]
    )

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exit_code == 2
    assert captured.err == ""
    assert payload["error"]["code"] == "invalid_input"
    assert "fingerprint mismatch" in payload["error"]["message"]
    assert not (workspace / "generated").exists()


def test_agent_json_runtime_error_is_structured(tmp_path, capsys) -> None:
    spec_path = tmp_path / "dataset_spec.json"
    spec_path.write_text('{"schema_version":"1.0","entities":[]}')

    exit_code = main(
        [
            "agent-plan",
            str(spec_path),
            "--workspace",
            str(tmp_path / "agent"),
            "--json",
        ]
    )

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exit_code == 2
    assert captured.err == ""
    assert payload == {
        "schema_version": "1.0",
        "ok": False,
        "error": {
            "code": "invalid_input",
            "message": (
                "agent-plan detected a DatasetSpec; use "
                "'test-data-agent generate' for reviewed specs"
            ),
            "command": "test-data-agent agent-plan",
            "exit_code": 2,
            "retryable": False,
            "help": None,
        },
    }


def test_agent_json_argument_error_is_structured(capsys) -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["agent-plan", str(FIXTURE_EXAMPLE_DATASET), "--json"])

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exc_info.value.code == 2
    assert captured.err == ""
    assert payload["schema_version"] == "1.0"
    assert payload["ok"] is False
    assert payload["error"]["code"] == "invalid_arguments"
    assert payload["error"]["command"] == "test-data-agent agent-plan"
    assert payload["error"]["help"] == "test-data-agent agent-plan --help"


def test_core_json_mode_emits_one_document_without_stderr(tmp_path, capsys) -> None:
    output = tmp_path / "demo"

    assert main(["demo", "--output", str(output), "--json"]) == 0

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert captured.err == ""
    assert payload == {
        "schema_version": "1.0",
        "ok": True,
        "command": "test-data-agent demo",
        "exit_code": 0,
        "status": "succeeded",
        "artifacts": [str(output)],
        "result": None,
    }


def test_missing_dependency_has_stable_json_error_and_exit_code(
    monkeypatch,
    capsys,
) -> None:
    monkeypatch.setattr(
        cli_module,
        "run_command",
        lambda args: (_ for _ in ()).throw(
            CliDependencyError("install the optional extra")
        ),
    )

    assert main(["examples", "--json"]) == 69

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert captured.err == ""
    assert payload["error"]["code"] == "missing_dependency"
    assert payload["error"]["exit_code"] == 69


def test_configuration_error_has_stable_json_category(monkeypatch, capsys) -> None:
    monkeypatch.setattr(
        cli_module,
        "run_command",
        lambda args: (_ for _ in ()).throw(
            PostgresConfigurationError("allowlist is required")
        ),
    )

    assert main(["profile-postgres", "--output", "profile.json", "--json"]) == 2

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert captured.err == ""
    assert payload["error"]["code"] == "configuration"


@pytest.mark.parametrize(
    ("error", "exit_code", "error_code"),
    [
        (CliExternalServiceError("provider unavailable"), 69, "external_service"),
        (OSError("disk unavailable"), 74, "io_failure"),
    ],
)
def test_technical_failures_have_stable_json_categories(
    error,
    exit_code,
    error_code,
    monkeypatch,
    capsys,
) -> None:
    monkeypatch.setattr(
        cli_module,
        "run_command",
        lambda args: (_ for _ in ()).throw(error),
    )

    assert main(["examples", "--json"]) == exit_code

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert captured.err == ""
    assert payload["error"]["code"] == error_code
    assert payload["error"]["exit_code"] == exit_code
    assert "disk unavailable" not in captured.out


def test_unexpected_error_is_redacted_without_debug(monkeypatch, capsys) -> None:
    monkeypatch.setattr(
        cli_module,
        "run_command",
        lambda args: (_ for _ in ()).throw(RuntimeError("secret internal detail")),
    )

    assert main(["examples"]) == 70

    captured = capsys.readouterr()
    assert "unexpected internal error" in captured.err
    assert "secret internal detail" not in captured.err
    assert "Traceback" not in captured.err


def test_keyboard_interrupt_is_reported_without_traceback(monkeypatch, capsys) -> None:
    monkeypatch.setattr(
        cli_module,
        "run_command",
        lambda args: (_ for _ in ()).throw(KeyboardInterrupt()),
    )

    assert main(["examples"]) == 130

    captured = capsys.readouterr()
    assert "operation cancelled" in captured.err
    assert "Traceback" not in captured.err


def test_generate_json_semantic_error_is_one_document(capsys) -> None:
    assert main(["generate", "--json"]) == 2

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert captured.err == ""
    assert payload["error"]["code"] == "invalid_arguments"


def test_profile_generation_json_requires_artifact_output(tmp_path, capsys) -> None:
    profile = tmp_path / "profile.json"
    profile.write_text(
        json.dumps(
            {
                "table": "orders",
                "columns": [{"name": "order_id", "data_type": "bigint"}],
            }
        )
    )

    assert (
        main(
            [
                "generate",
                "--profile",
                str(profile),
                "--count",
                "1",
                "--seed",
                "1",
                "--format",
                "json",
                "--json",
            ]
        )
        == 2
    )

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert captured.err == ""
    assert payload["error"]["code"] == "invalid_arguments"
    assert "requires --output" in payload["error"]["message"]


def test_agent_plan_cli_detects_csv_folder_without_source_type(tmp_path, capsys) -> None:
    workspace = tmp_path / "agent"

    assert (
        main(
            [
                "agent-plan",
                str(FIXTURE_EXAMPLE_DATASET),
                "--workspace",
                str(workspace),
                "--count",
                "3",
            ]
        )
        == 0
    )

    captured = capsys.readouterr()
    request = json.loads((workspace / "agent_request.json").read_text())
    assert "Agent plan ready:" in captured.err
    assert request["source_type"] == "csv_folder"


def test_agent_status_cli_supports_human_and_json_output(tmp_path, capsys) -> None:
    workspace = tmp_path / "agent"
    assert (
        main(
            [
                "agent-plan",
                str(FIXTURE_EXAMPLE_DATASET),
                "--source-type",
                "csv-folder",
                "--workspace",
                str(workspace),
                "--count",
                "3",
            ]
        )
        == 0
    )
    capsys.readouterr()

    assert main(["agent-status", str(workspace)]) == 0
    human = capsys.readouterr()
    assert "Agent status: awaiting approval" in human.err
    assert "dataset_spec.yaml" in human.err

    assert main(["agent-status", str(workspace), "--json"]) == 0
    machine = capsys.readouterr()
    payload = json.loads(machine.out)
    assert machine.err == ""
    assert payload["schema_version"] == "1.0"
    assert payload["phase"] == "awaiting_approval"
    assert payload["next_action"] == "review_and_approve"
    assert len(payload["review"]["current_spec_sha256"]) == 64
    assert "rows" not in payload

    assert (
        main(
            [
                "agent-approve",
                str(workspace),
                "--reviewed-spec-sha256",
                payload["review"]["current_spec_sha256"],
            ]
        )
        == 0
    )
    capsys.readouterr()
    assert main(["agent-status", str(workspace), "--json"]) == 0
    completed = json.loads(capsys.readouterr().out)
    assert completed["phase"] == "completed"
    assert completed["next_action"] == "none"
    assert completed["summary"]["validation_valid"] is True
    assert completed["summary"]["source_rows_copied"] is False


def test_agent_review_cli_provides_human_checklist_and_json_contract(
    tmp_path,
    capsys,
) -> None:
    workspace = tmp_path / "agent"
    assert (
        main(
            [
                "agent-plan",
                str(FIXTURE_EXAMPLE_DATASET),
                "--workspace",
                str(workspace),
                "--count",
                "3",
            ]
        )
        == 0
    )
    capsys.readouterr()

    assert main(["agent-review", str(workspace)]) == 0
    human = capsys.readouterr()
    assert human.out == ""
    assert "DatasetSpec review:" in human.err
    assert "Current spec SHA-256:" in human.err
    assert "raw sensitive values blocked" in human.err
    assert "unknown fields sensitive" in human.err
    assert "email: string | required | sensitive | semantic=email" in human.err
    assert "Approve only after reviewing the complete DatasetSpec:" in human.err
    assert "alice@example.com" not in human.err
    assert not (workspace / "generated").exists()

    assert main(["agent-review", str(workspace), "--json"]) == 0
    machine = capsys.readouterr()
    payload = json.loads(machine.out)
    assert machine.err == ""
    assert payload["schema_version"] == "1.0"
    assert payload["phase"] == "awaiting_approval"
    assert payload["approval_required"] is True
    assert payload["generation_performed"] is False
    assert payload["safety"]["raw_sensitive_values_blocked"] is True
    assert payload["entities"][0]["fields"][1]["distribution_kind"] == (
        "masked_patterns"
    )
    assert "alice@example.com" not in machine.out
    assert "categories" not in machine.out


def test_agent_review_cli_rejects_completed_workspace(tmp_path, capsys) -> None:
    workspace = tmp_path / "agent"
    planned = plan_agent_request(
        AgentRequest(
            source_type=AgentSourceType.CSV_FOLDER,
            source_path=FIXTURE_EXAMPLE_DATASET,
            workspace=workspace,
            count=3,
        )
    )
    assert planned.review is not None
    agent_module.approve_agent_workspace(
        workspace,
        reviewed_spec_sha256=planned.review.current_spec_sha256,
    )

    assert main(["agent-review", str(workspace), "--json"]) == 2
    output = capsys.readouterr()
    error = json.loads(output.out)
    assert output.err == ""
    assert error["error"]["code"] == "invalid_input"
    assert "awaiting-approval workspace" in error["error"]["message"]
    assert "traceback" not in output.out.lower()


def test_agent_advise_cli_guides_review_without_generating(
    tmp_path,
    monkeypatch,
    capsys,
) -> None:
    from test_data_agent.providers import openai as openai_provider

    workspace = tmp_path / "agent"
    models: list[str] = []

    class FakeOpenAIAdvisorClient:
        def __init__(self, *, model: str) -> None:
            models.append(model)

        def complete(self, exchange):
            request = exchange.request
            return AdvisorProposal(
                profile_sha256=request.profile_sha256,
                baseline_spec_sha256=request.baseline_spec_sha256,
                dataset_spec=request.baseline_spec.model_copy(deep=True),
            ).model_dump(mode="json")

    monkeypatch.setattr(
        openai_provider,
        "OpenAIAdvisorClient",
        FakeOpenAIAdvisorClient,
    )

    assert (
        main(
            [
                "agent-plan",
                str(FIXTURE_EXAMPLE_DATASET),
                "--workspace",
                str(workspace),
                "--count",
                "3",
            ]
        )
        == 0
    )
    plan_output = capsys.readouterr()
    assert "Next: test-data-agent agent-review" in plan_output.err

    assert main(["agent-review", str(workspace)]) == 0
    review_output = capsys.readouterr()
    assert "Optional AI advice" in review_output.err
    assert "test-data-agent agent-advise" in review_output.err

    assert (
        main(
            [
                "agent-advise",
                str(workspace),
                "--provider",
                "openai",
                "--model",
                "test-model",
            ]
        )
        == 0
    )
    advice_output = capsys.readouterr()
    assert advice_output.out == ""
    assert "AI proposal ready; review required" in advice_output.err
    assert "Next: test-data-agent agent-review" in advice_output.err
    assert models == ["test-model"]
    assert (workspace / "advisor_review.json").is_file()
    assert not (workspace / "generated").exists()

    assert main(["agent-advise", str(workspace), "--json"]) == 0
    repeated = capsys.readouterr()
    payload = json.loads(repeated.out)
    assert repeated.err == ""
    assert payload["phase"] == "awaiting_approval"
    assert payload["approval_required"] is True
    assert payload["next_action"] == "review_and_approve"
    assert not (workspace / "generated").exists()


def test_agent_advise_cli_supports_gigachat_and_closes_client(
    tmp_path,
    monkeypatch,
    capsys,
) -> None:
    from test_data_agent.providers import gigachat as gigachat_provider

    workspace = tmp_path / "agent-gigachat"
    models: list[str] = []
    closed: list[bool] = []

    class FakeGigaChatAdvisorClient:
        def __init__(self, *, model: str) -> None:
            models.append(model)

        def complete(self, exchange):
            request = exchange.request
            return AdvisorProposal(
                profile_sha256=request.profile_sha256,
                baseline_spec_sha256=request.baseline_spec_sha256,
                dataset_spec=request.baseline_spec.model_copy(deep=True),
            ).model_dump(mode="json")

        def close(self) -> None:
            closed.append(True)

    monkeypatch.setattr(
        gigachat_provider,
        "GigaChatAdvisorClient",
        FakeGigaChatAdvisorClient,
    )
    assert (
        main(
            [
                "agent-plan",
                str(FIXTURE_EXAMPLE_DATASET),
                "--workspace",
                str(workspace),
                "--count",
                "3",
            ]
        )
        == 0
    )
    capsys.readouterr()
    assert main(["agent-review", str(workspace)]) == 0
    capsys.readouterr()

    assert (
        main(
            [
                "agent-advise",
                str(workspace),
                "--provider",
                "gigachat",
                "--model",
                "test-gigachat-model",
            ]
        )
        == 0
    )

    output = capsys.readouterr()
    assert "AI proposal ready; review required" in output.err
    assert models == ["test-gigachat-model"]
    assert closed == [True]
    assert (workspace / "advisor_review.json").is_file()
    assert not (workspace / "generated").exists()


def test_agent_advise_cli_rejects_missing_gigachat_secret_locally(
    tmp_path,
    monkeypatch,
    capsys,
) -> None:
    workspace = tmp_path / "agent-gigachat-missing-secret"
    plan_agent_request(
        AgentRequest(
            source_type=AgentSourceType.CSV_FOLDER,
            source_path=FIXTURE_EXAMPLE_DATASET,
            workspace=workspace,
            count=3,
        )
    )
    monkeypatch.delenv("GIGACHAT_CREDENTIALS", raising=False)
    monkeypatch.delenv("GIGACHAT_ACCESS_TOKEN", raising=False)

    exit_code = main(
        [
            "agent-advise",
            str(workspace),
            "--provider",
            "gigachat",
            "--json",
        ]
    )

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exit_code == 2
    assert captured.err == ""
    assert payload["error"]["code"] == "invalid_input"
    assert "requires exactly one" in payload["error"]["message"]
    assert "Traceback" not in captured.out
    assert not (workspace / "advisor_review.json").exists()
    assert not (workspace / "generated").exists()


def test_agent_advisor_cli_json_handoff_stops_before_generation(
    tmp_path,
    capsys,
) -> None:
    workspace = tmp_path / "agent"
    plan_agent_request(
        AgentRequest(
            source_type=AgentSourceType.CSV_FOLDER,
            source_path=FIXTURE_EXAMPLE_DATASET,
            workspace=workspace,
            count=3,
        )
    )

    assert main(["agent-advisor-request", str(workspace)]) == 0
    request_output = capsys.readouterr()
    request = AdvisorRequest.model_validate_json(request_output.out)
    assert request_output.err == ""
    assert "alice@example.com" not in request_output.out

    candidate = request.baseline_spec.model_copy(deep=True)
    candidate.entities[0].row_count = 4
    proposal_path = tmp_path / "advisor_proposal.json"
    proposal_path.write_text(
        json.dumps(
            {
                "schema_version": "1.0",
                "profile_sha256": request.profile_sha256,
                "baseline_spec_sha256": request.baseline_spec_sha256,
                "approval_required": True,
                "generation_performed": False,
                "dataset_spec": candidate.model_dump(mode="json"),
            }
        )
    )

    assert (
        main(
            [
                "agent-advisor-apply",
                str(workspace),
                str(proposal_path),
                "--json",
            ]
        )
        == 0
    )
    apply_output = capsys.readouterr()
    status = json.loads(apply_output.out)
    assert apply_output.err == ""
    assert status["phase"] == "awaiting_approval"
    assert status["summary"]["entities"][0]["row_count"] == 4
    assert not (workspace / "generated").exists()


def test_agent_advisor_cli_exports_self_describing_exchange(
    tmp_path,
    capsys,
) -> None:
    workspace = tmp_path / "agent"
    plan_agent_request(
        AgentRequest(
            source_type=AgentSourceType.CSV_FOLDER,
            source_path=FIXTURE_EXAMPLE_DATASET,
            workspace=workspace,
            count=3,
        )
    )
    spec_before = (workspace / "dataset_spec.yaml").read_bytes()

    assert (
        main(["agent-advisor-request", str(workspace), "--exchange"])
        == 0
    )

    output = capsys.readouterr()
    exchange = AdvisorExchange.model_validate_json(output.out)
    assert output.err == ""
    assert exchange.instructions_trust == "trusted_static"
    assert exchange.request.metadata_trust == "untrusted"
    assert exchange.response_json_schema["title"] == "AdvisorProposal"
    assert "alice@example.com" not in output.out
    assert (workspace / "dataset_spec.yaml").read_bytes() == spec_before
    assert not (workspace / "advisor_review.json").exists()
    assert not (workspace / "generated").exists()


def test_agent_advisor_apply_rejects_linked_proposal_with_json_error(
    tmp_path,
    capsys,
) -> None:
    workspace = tmp_path / "agent"
    plan_agent_request(
        AgentRequest(
            source_type=AgentSourceType.CSV_FOLDER,
            source_path=FIXTURE_EXAMPLE_DATASET,
            workspace=workspace,
            count=3,
        )
    )
    proposal = tmp_path / "proposal.json"
    proposal.write_text("{}")
    linked_proposal = tmp_path / "linked-proposal.json"
    linked_proposal.symlink_to(proposal)

    exit_code = main(
        [
            "agent-advisor-apply",
            str(workspace),
            str(linked_proposal),
            "--json",
        ]
    )

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert exit_code == 2
    assert captured.err == ""
    assert payload["error"]["code"] == "invalid_input"
    assert "symbolic link inputs are not allowed" in payload["error"]["message"]
    assert not (workspace / "advisor_review.json").exists()


def test_agent_recover_cli_explains_and_completes_interrupted_approval(
    monkeypatch,
    tmp_path,
    capsys,
) -> None:
    workspace = tmp_path / "agent"
    planned = plan_agent_request(
        AgentRequest(
            source_type=AgentSourceType.CSV_FOLDER,
            source_path=FIXTURE_EXAMPLE_DATASET,
            workspace=workspace,
            count=3,
        )
    )
    assert planned.review is not None
    original_publish = agent_approval_module.publish_agent_completion
    monkeypatch.setattr(
        agent_approval_module,
        "publish_agent_completion",
        lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError("interrupted")),
    )
    with pytest.raises(RuntimeError, match="interrupted"):
        agent_module.approve_agent_workspace(
            workspace,
            reviewed_spec_sha256=planned.review.current_spec_sha256,
        )
    monkeypatch.setattr(
        agent_approval_module,
        "publish_agent_completion",
        original_publish,
    )

    assert main(["agent-status", str(workspace)]) == 0
    status_output = capsys.readouterr()
    assert "Agent status: recovery required" in status_output.err
    assert "agent-recover" in status_output.err
    assert planned.review.current_spec_sha256 in status_output.err

    assert (
        main(
            [
                "agent-recover",
                str(workspace),
                "--reviewed-spec-sha256",
                planned.review.current_spec_sha256,
                "--json",
            ]
        )
        == 0
    )
    recovered = json.loads(capsys.readouterr().out)
    assert recovered["phase"] == "completed"
    assert recovered["summary"]["validation_valid"] is True


def test_quickstart_subcommand_help_mentions_artifacts(capsys) -> None:
    with pytest.raises(SystemExit) as csv_help:
        main(["generate-from-csv", "--help"])

    csv_output = capsys.readouterr().out

    with pytest.raises(SystemExit) as folder_help:
        main(["generate-from-example", "--help"])

    folder_output = capsys.readouterr().out

    assert csv_help.value.code == 0
    assert "data/customers.csv" in csv_output
    assert "tests/fixtures" not in csv_output
    assert "csv_profile.json" in csv_output
    assert "generation_manifest.json" in csv_output
    assert folder_help.value.code == 0
    assert "data/example_dataset" in folder_output
    assert "tests/fixtures" not in folder_output
    assert "dataset_spec.yaml" in folder_output
    assert "generation_manifest.json" in folder_output


def test_generate_help_explains_spec_and_profile_modes(capsys) -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["generate", "--help"])

    captured = capsys.readouterr()

    assert exc_info.value.code == 0
    assert "Choose exactly one input" in captured.out
    assert "Reviewed DatasetSpec" in captured.out
    assert "Safe profile" in captured.out
    assert "one output file and requires --count and --seed" in captured.out


def test_quickstart_folder_golden_path_writes_safe_artifacts(tmp_path, capsys) -> None:
    output_dir = tmp_path / "generated"

    exit_code = main(
        [
            "generate-from-example",
            str(FIXTURE_EXAMPLE_DATASET),
            "--count",
            "25",
            "--seed",
            "12345",
            "--format",
            "csv",
            "--output",
            str(output_dir),
        ]
    )

    captured = capsys.readouterr()
    profile_text = (output_dir / "profile.json").read_text()
    manifest = json.loads((output_dir / "generation_manifest.json").read_text())
    report = json.loads((output_dir / "validation_report.json").read_text())
    generated_rows = load_csv_folder(output_dir)
    source_rows = load_csv_folder(FIXTURE_EXAMPLE_DATASET)

    assert exit_code == 0
    assert "Generated synthetic dataset:" in captured.err
    assert "customers=25" in captured.err
    assert "orders=25" in captured.err
    assert "seed: 12345" in captured.err
    assert "source rows copied: no" in captured.err
    assert manifest["synthetic"] is True
    assert manifest["source_rows_copied"] is False
    assert manifest["validation_valid"] is True
    assert manifest["seed"] == 12345
    assert manifest["output_format"] == "csv"
    assert manifest["row_counts"] == {"customers": 25, "orders": 25}
    assert report["valid"] is True
    assert "alice@example.com" not in profile_text
    assert "bob@example.com" not in profile_text
    assert not copied_rows(generated_rows, source_rows)


def test_generate_from_profile_writes_data_spec_and_report(tmp_path) -> None:
    profile_path = tmp_path / "orders_profile.json"
    output_path = tmp_path / "out" / "orders.csv"
    profile_path.write_text(
        json.dumps(
            {
                "table": "orders",
                "columns": [
                    {"name": "order_id", "data_type": "bigint", "p05": 1, "p95": 100},
                    {
                        "name": "status",
                        "data_type": "varchar",
                        "top_values": [{"value": "new"}, {"value": "shipped"}],
                        "approx_distinct_count": 2,
                    },
                    {
                        "name": "created_at",
                        "data_type": "timestamp",
                        "min_timestamp": "2024-01-01T00:00:00",
                        "max_timestamp": "2024-01-02T00:00:00",
                    },
                ],
            }
        )
    )

    exit_code = main(
        [
            "generate",
            "--profile",
            str(profile_path),
            "--count",
            "10",
            "--mode",
            "mixed",
            "--invalid-ratio",
            "0.25",
            "--seed",
            "12345",
            "--format",
            "csv",
            "--output",
            str(output_path),
        ]
    )

    assert exit_code == 1
    assert output_path.exists()

    with output_path.open() as handle:
        rows = list(csv.DictReader(handle))

    profile = json.loads((output_path.parent / "profile.json").read_text())
    spec = json.loads((output_path.parent / "dataset_spec.json").read_text())
    report = json.loads((output_path.parent / "validation_report.json").read_text())

    assert len(rows) == 10
    assert profile["source_type"] == "json_profile"
    assert spec["generation_settings"]["seed"] == 12345
    assert spec["generation_settings"]["output_format"] == "csv"
    assert spec["generation_settings"]["mode"] == "mixed"
    assert spec["generation_settings"]["invalid_ratio"] == 0.25
    assert spec["entities"][0]["row_count"] == 10
    assert report["valid"] is False
    assert sum(section["failed"] for section in report["sections"]) > 0


def test_generate_from_profile_uses_dataset_pipeline(tmp_path) -> None:
    profile_path = tmp_path / "orders_profile.json"
    output_path = tmp_path / "out" / "orders.json"
    profile_path.write_text(
        json.dumps(
            {
                "table": "orders",
                "columns": [
                    {"name": "order_id", "data_type": "bigint", "p05": 1, "p95": 100},
                ],
            }
        )
    )

    exit_code = main(
        [
            "generate",
            "--profile",
            str(profile_path),
            "--count",
            "2",
            "--seed",
            "3",
            "--format",
            "json",
            "--output",
            str(output_path),
        ]
    )

    assert exit_code == 0


def test_infer_spec_routes_through_dataset_command_helper(tmp_path) -> None:
    profile_path = tmp_path / "orders_profile.json"
    output_path = tmp_path / "dataset_spec.yaml"
    profile_path.write_text(
        json.dumps(
            {
                "table": "orders",
                "columns": [
                    {"name": "order_id", "data_type": "bigint", "p05": 1, "p95": 100},
                ],
            }
        )
    )

    exit_code = main(["infer-spec", str(profile_path), "--output", str(output_path), "--count", "4"])

    spec_yaml = output_path.read_text()

    assert exit_code == 0
    assert "name: orders" in spec_yaml
    assert "row_count: 4" in spec_yaml


def test_profile_csv_routes_through_dataset_command_helper(tmp_path) -> None:
    output_path = tmp_path / "profile.json"

    exit_code = main(
        [
            "profile-csv",
            str(FIXTURE_CUSTOMERS),
            "--table",
            "customers_cli",
            "--output",
            str(output_path),
        ]
    )

    payload = json.loads(output_path.read_text())

    assert exit_code == 0
    assert payload["source_type"] == "csv"
    assert payload["entities"][0]["name"] == "customers_cli"


def test_profile_example_routes_through_dataset_command_helper(tmp_path) -> None:
    output_path = tmp_path / "profile.json"

    exit_code = main(
        [
            "profile-example",
            str(FIXTURE_EXAMPLE_DATASET),
            "--output",
            str(output_path),
            "--cache-dir",
            str(tmp_path / "cache"),
        ]
    )

    payload = json.loads(output_path.read_text())

    assert exit_code == 0
    assert payload["source_type"] == "csv_folder"
    assert {entity["name"] for entity in payload["entities"]} == {"customers", "orders"}


def test_generate_dataset_spec_uses_embedded_seed_when_cli_seed_is_omitted(tmp_path) -> None:
    spec_path = tmp_path / "dataset_spec.yaml"
    output_path = tmp_path / "generated"
    spec_path.write_text(
        """
entities:
  - name: customers
    row_count: 3
    primary_key: customer_id
    fields:
      - name: customer_id
        data_type: integer
        is_identifier: true
      - name: status
        data_type: string
        distribution:
          kind: categorical
          categories:
            - value: active
              count: 2
            - value: paused
              count: 1
generation_settings:
  seed: 17
  output_format: csv
"""
    )

    first_exit = main(["generate", str(spec_path), "--format", "csv", "--output", str(output_path)])
    with (output_path / "customers.csv").open() as handle:
        first_rows = list(csv.DictReader(handle))

    second_output = tmp_path / "generated_again"
    second_exit = main(["generate", str(spec_path), "--format", "csv", "--output", str(second_output)])
    with (second_output / "customers.csv").open() as handle:
        second_rows = list(csv.DictReader(handle))

    assert first_exit == 0
    assert second_exit == 0
    assert first_rows == second_rows
    assert [row["customer_id"] for row in first_rows] == ["17000001", "17000002", "17000003"]


def test_generate_dataset_spec_uses_embedded_output_format_when_cli_format_is_omitted(tmp_path) -> None:
    spec_path = tmp_path / "dataset_spec.yaml"
    output_path = tmp_path / "generated"
    spec_path.write_text(
        """
entities:
  - name: customers
    row_count: 2
    primary_key: customer_id
    fields:
      - name: customer_id
        data_type: integer
        is_identifier: true
      - name: status
        data_type: string
generation_settings:
  seed: 7
  output_format: json
"""
    )

    exit_code = main(["generate", str(spec_path), "--output", str(output_path)])

    rows = json.loads((output_path / "customers.json").read_text())
    report = json.loads((output_path / "validation_report.json").read_text())

    assert exit_code == 0
    assert rows[0]["customer_id"] == 7000001
    assert report["valid"] is True
    assert not (output_path / "customers.csv").exists()


def test_generate_dataset_spec_uses_dataset_pipeline(tmp_path) -> None:
    spec_path = tmp_path / "dataset_spec.yaml"
    output_path = tmp_path / "generated"
    spec_path.write_text(
        """
entities:
  - name: customers
    row_count: 1
    primary_key: customer_id
    fields:
      - name: customer_id
        data_type: integer
        is_identifier: true
generation_settings:
  seed: 5
  output_format: json
"""
    )

    exit_code = main(["generate", str(spec_path), "--output", str(output_path)])

    assert exit_code == 0
    assert (output_path / "generation_manifest.json").is_file()


def test_generate_accepts_dataset_spec_json(tmp_path) -> None:
    spec_path = tmp_path / "dataset_spec.json"
    output_path = tmp_path / "generated"
    spec_path.write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "name": "customers",
                        "row_count": 2,
                        "primary_key": "customer_id",
                        "fields": [
                            {"name": "customer_id", "data_type": "integer", "is_identifier": True},
                            {"name": "status", "data_type": "string"},
                        ],
                    }
                ],
                "generation_settings": {"seed": 21, "output_format": "json"},
            }
        )
    )

    exit_code = main(["generate", str(spec_path), "--format", "json", "--output", str(output_path)])

    rows = json.loads((output_path / "customers.json").read_text())
    report = json.loads((output_path / "validation_report.json").read_text())

    assert exit_code == 0
    assert len(rows) == 2
    assert rows[0]["customer_id"] == 21000001
    assert report["valid"] is True


def test_generate_rejects_raw_sensitive_category_before_writing_output(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    raw_email = "private-person@example.com"
    spec_path = tmp_path / "unsafe_spec.json"
    output_path = tmp_path / "generated"
    spec_path.write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "name": "records",
                        "row_count": 1,
                        "fields": [
                            {
                                "name": "segment",
                                "data_type": "string",
                                "distribution": {
                                    "kind": "categorical",
                                    "categories": [{"value": raw_email, "count": 1}],
                                },
                            }
                        ],
                    }
                ]
            }
        )
    )

    exit_code = main(["generate", str(spec_path), "--output", str(output_path)])
    captured = capsys.readouterr()

    assert exit_code == 2
    assert "raw-looking sensitive values" in captured.err
    assert raw_email not in captured.err
    assert not output_path.exists()


def test_validate_accepts_dataset_spec_json(tmp_path) -> None:
    spec_path = tmp_path / "dataset_spec.json"
    rows_dir = tmp_path / "rows"
    rows_dir.mkdir()
    spec_path.write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "name": "customers",
                        "row_count": 2,
                        "primary_key": "customer_id",
                        "fields": [
                            {"name": "customer_id", "data_type": "integer", "is_identifier": True},
                            {"name": "status", "data_type": "string"},
                        ],
                    }
                ]
            }
        )
    )
    (rows_dir / "customers.json").write_text(
        json.dumps(
            [
                {"customer_id": 1, "status": "active"},
                {"customer_id": 2, "status": "paused"},
            ]
        )
    )

    exit_code = main(["validate", str(spec_path), str(rows_dir)])

    assert exit_code == 0


def test_validate_rejects_single_rows_file_with_folder_help(tmp_path, capsys) -> None:
    spec_path = tmp_path / "dataset_spec.json"
    rows_path = tmp_path / "customers.json"
    spec_path.write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "name": "customers",
                        "row_count": 1,
                        "fields": [{"name": "customer_id", "data_type": "integer"}],
                    }
                ]
            }
        )
    )
    rows_path.write_text(json.dumps([{"customer_id": 1}]))

    exit_code = main(["validate", str(spec_path), str(rows_path)])

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "validate expects a dataset output folder" in captured.err


def test_validate_rejects_removed_spec_with_migration_help(tmp_path, capsys) -> None:
    spec_path = tmp_path / "removed_spec.json"
    rows_path = tmp_path / "rows"
    rows_path.mkdir()
    spec_path.write_text(
        json.dumps(
            {
                "seed": 11,
                "output_format": "json",
                "table": {
                    "name": "customers",
                    "row_count": 1,
                    "columns": [
                        {"name": "customer_id", "data_type": "integer", "strategy": "sequence"},
                    ],
                },
            }
        )
    )
    (rows_path / "customers.json").write_text(json.dumps([{"customer_id": 1}]))

    exit_code = main(["validate", str(spec_path), str(rows_path)])

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "GenerationSpec was removed in 0.6.0" in captured.err
    assert "operations/migrating-to-0.6/" in captured.err


def test_generate_rejects_removed_spec_before_writing_output(tmp_path, capsys) -> None:
    spec_path = tmp_path / "removed_spec.json"
    output_path = tmp_path / "out"
    spec_path.write_text(
        json.dumps(
            {
                "seed": 11,
                "output_format": "json",
                "table": {
                    "name": "customers",
                    "row_count": 2,
                    "columns": [
                        {"name": "customer_id", "data_type": "integer", "strategy": "sequence"},
                        {"name": "status", "data_type": "string", "strategy": "choice", "choices": ["new", "active"]},
                    ],
                },
            }
        )
    )

    exit_code = main(["generate", str(spec_path), "--output", str(output_path)])

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "GenerationSpec was removed in 0.6.0" in captured.err
    assert "operations/migrating-to-0.6/" in captured.err
    assert not output_path.exists()


def test_generate_from_csv_applies_business_rules_via_neutral_rules_helper(tmp_path) -> None:
    output_path = tmp_path / "out" / "customers.json"
    rules_path = tmp_path / "rules.yaml"
    rules_path.write_text(
        """
field_rules:
  - table: customers
    field: status
    required: true
    allowed_values: [new, active, paused]
"""
    )

    exit_code = main(
        [
            "generate-from-csv",
            str(FIXTURE_CUSTOMERS),
            "--count",
            "5",
            "--mode",
            "valid",
            "--seed",
            "9",
            "--format",
            "json",
            "--output",
            str(output_path),
            "--business-rules",
            str(rules_path),
        ]
    )

    report = json.loads((output_path.parent / "business_validation_report.json").read_text())

    assert exit_code == 0
    assert report["valid"] is True
    assert report["rule_fail_count"] == 0


def test_generate_from_csv_routes_through_dataset_command_helper(tmp_path) -> None:
    output_path = tmp_path / "out" / "customers.json"

    exit_code = main(
        [
            "generate-from-csv",
            str(FIXTURE_CUSTOMERS),
            "--count",
            "3",
            "--mode",
            "valid",
            "--seed",
            "15",
            "--format",
            "json",
            "--output",
            str(output_path),
            "--table",
            "customers_cli",
        ]
    )

    rows = json.loads(output_path.read_text())
    profile = json.loads((output_path.parent / "csv_profile.json").read_text())

    assert exit_code == 0
    assert len(rows) == 3
    assert profile["entities"][0]["name"] == "customers_cli"


def test_missing_csv_reports_friendly_error_without_traceback(tmp_path, capsys) -> None:
    exit_code = main(
        [
            "profile-csv",
            str(tmp_path / "missing.csv"),
            "--output",
            str(tmp_path / "profile.json"),
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "Error: file not found:" in captured.err
    assert "Traceback" not in captured.err


def test_malformed_yaml_reports_structured_error_without_traceback(
    tmp_path,
    capsys,
) -> None:
    spec = tmp_path / "broken.yaml"
    output = tmp_path / "generated"
    spec.write_text("entities: [SECRET_SOURCE_LITERAL\n")

    assert main(["generate", str(spec), "--output", str(output), "--json"]) == 2

    captured = capsys.readouterr()
    payload = json.loads(captured.out)
    assert captured.err == ""
    assert payload["error"]["code"] == "invalid_input"
    assert payload["error"]["message"] == "invalid YAML document"
    assert "SECRET_SOURCE_LITERAL" not in captured.out
    assert "Traceback" not in captured.out
    assert not output.exists()


def test_generate_from_csv_refuses_to_overwrite_existing_output(tmp_path, capsys) -> None:
    output_path = tmp_path / "customers.csv"
    output_path.write_text("existing")

    exit_code = main(
        [
            "generate-from-csv",
            str(FIXTURE_CUSTOMERS),
            "--count",
            "3",
            "--seed",
            "15",
            "--format",
            "csv",
            "--output",
            str(output_path),
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "output already exists" in captured.err
    assert output_path.read_text() == "existing"


def test_generate_from_csv_overwrite_replaces_existing_output(tmp_path, capsys) -> None:
    output_path = tmp_path / "customers.csv"
    output_path.write_text("existing")

    exit_code = main(
        [
            "generate-from-csv",
            str(FIXTURE_CUSTOMERS),
            "--count",
            "3",
            "--seed",
            "15",
            "--format",
            "csv",
            "--output",
            str(output_path),
            "--overwrite",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Generated synthetic dataset:" in captured.err
    assert "source rows copied: no" in captured.err
    with output_path.open() as handle:
        assert len(list(csv.DictReader(handle))) == 3


def load_csv_folder(folder: Path) -> dict[str, list[dict[str, str]]]:
    rows = {}
    for path in folder.glob("*.csv"):
        with path.open(newline="") as handle:
            rows[path.stem] = list(csv.DictReader(handle))
    return rows


def copied_rows(generated: dict[str, list[dict[str, str]]], source: dict[str, list[dict[str, str]]]) -> bool:
    for table, rows in generated.items():
        generated_normalized = {tuple(row.items()) for row in rows}
        source_normalized = {tuple(row.items()) for row in source.get(table, [])}
        if generated_normalized & source_normalized:
            return True
    return False


def test_validate_prints_human_summary_to_stderr(tmp_path, capsys) -> None:
    spec_path = tmp_path / "dataset_spec.yaml"
    rows_dir = tmp_path / "rows"
    rows_dir.mkdir()
    spec_path.write_text(
        """
entities:
  - name: customers
    row_count: 1
    fields:
      - name: customer_id
        data_type: integer
        is_identifier: true
"""
    )
    (rows_dir / "customers.json").write_text(json.dumps([{"customer_id": 1}]))

    exit_code = main(["validate", str(spec_path), str(rows_dir)])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Validation passed:" in captured.err
    assert json.loads(captured.out)["valid"] is True
