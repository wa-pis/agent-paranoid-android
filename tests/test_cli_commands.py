from __future__ import annotations

import argparse
import json
from pathlib import Path

import pytest

import test_data_agent.cli_commands as cli_commands_module
from test_data_agent.cli import build_parser
from test_data_agent.cli_commands import run_dataset_command, run_utility_command
from test_data_agent.cli_contract import DoctorReport


def test_dataset_handler_does_not_claim_non_dataset_command() -> None:
    args = argparse.Namespace(command="agent-status")

    assert run_dataset_command(args) is None


def test_postgres_profile_command_loads_optional_driver(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    driver = object()
    captured: dict[str, object] = {}

    class Resolver:
        def require_module(self, module_name: str, *, extra: str, purpose: str) -> object:
            captured["dependency"] = (module_name, extra, purpose)
            return driver

    def profile_postgres(args: argparse.Namespace, *, driver: object) -> int:
        captured["output"] = args.output
        captured["driver"] = driver
        return 0

    monkeypatch.setattr(cli_commands_module, "DEFAULT_CLI_DEPENDENCY_RESOLVER", Resolver())
    monkeypatch.setattr(cli_commands_module, "profile_postgres_command", profile_postgres)
    arguments = ["profile-postgres", "--output", str(tmp_path / "profile.json")]
    args = build_parser(arguments).parse_args(arguments)

    assert run_dataset_command(args) == 0
    assert captured == {
        "dependency": ("psycopg", "postgres", "PostgreSQL profiling"),
        "output": tmp_path / "profile.json",
        "driver": driver,
    }


@pytest.mark.parametrize(
    ("adapter", "extra", "driver_module"),
    [
        ("postgres", "postgres", "psycopg"),
        ("trino", "trino", "trino"),
    ],
)
def test_query_profile_command_loads_parser_and_adapter_driver(
    adapter: str,
    extra: str,
    driver_module: str,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    driver = object()
    captured: dict[str, object] = {"dependencies": []}

    class Resolver:
        def require_module(
            self,
            module_name: str,
            *,
            extra: str,
            purpose: str,
        ) -> object:
            dependencies = captured["dependencies"]
            assert isinstance(dependencies, list)
            dependencies.append((module_name, extra, purpose))
            return driver

    def profile_query(args: argparse.Namespace, *, driver: object) -> int:
        captured["adapter"] = args.adapter
        captured["query"] = args.query
        captured["driver"] = driver
        return 0

    monkeypatch.setattr(
        cli_commands_module,
        "DEFAULT_CLI_DEPENDENCY_RESOLVER",
        Resolver(),
    )
    monkeypatch.setattr(
        cli_commands_module,
        "profile_query_command",
        profile_query,
    )
    query = tmp_path / "query.sql"
    arguments = [
        "profile-query",
        str(query),
        "--adapter",
        adapter,
        "--source-id",
        "warehouse",
        "--entity",
        "orders_view",
        "--output",
        str(tmp_path / "profile.json"),
    ]
    args = build_parser(arguments).parse_args(arguments)

    assert run_dataset_command(args) == 0
    assert captured == {
        "dependencies": [
            ("sqlglot", extra, "SQL query source profiling"),
            (driver_module, extra, "SQL query source profiling"),
        ],
        "adapter": adapter,
        "query": query,
        "driver": driver,
    }


def test_utility_handler_injects_doctor_boundary(capsys) -> None:
    captured: dict[str, object] = {}

    def inspect_doctor(
        *,
        skip_smoke: bool = False,
        required_extras: set[str] | None = None,
    ) -> DoctorReport:
        captured["skip_smoke"] = skip_smoke
        captured["required_extras"] = required_extras
        return DoctorReport(checks=("injected doctor: ok",), failures=())

    exit_code = run_utility_command(
        argparse.Namespace(
            command="doctor",
            skip_smoke=True,
            require_extra=["trino"],
        ),
        examples_text="unused",
        doctor_inspector=inspect_doctor,
    )

    assert exit_code == 0
    assert captured == {"skip_smoke": True, "required_extras": {"trino"}}
    assert capsys.readouterr().err == "injected doctor: ok\ndoctor passed\n"


def test_direct_dataset_handler_keeps_sensitive_spec_gate(tmp_path: Path) -> None:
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
    arguments = ["generate", str(spec_path), "--output", str(output_path)]
    args = build_parser(arguments).parse_args(arguments)

    with pytest.raises(ValueError, match="raw-looking sensitive values") as exc_info:
        run_dataset_command(args)

    assert raw_email not in str(exc_info.value)
    assert not output_path.exists()


@pytest.mark.parametrize("exit_code", [0, 7])
def test_profile_dispatch_preserves_live_handler_and_exit_code(
    exit_code: int,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    args = argparse.Namespace(command="profile-csv")
    seen: list[argparse.Namespace] = []

    def profile(parsed: argparse.Namespace) -> int:
        seen.append(parsed)
        return exit_code

    monkeypatch.setattr(cli_commands_module, "profile_csv_command", profile)

    assert run_dataset_command(args) == exit_code
    assert seen == [args]


@pytest.mark.parametrize("adapter", ["postgres", "trino"])
def test_query_profile_stops_at_missing_parser_before_driver_or_handler(
    adapter: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[str] = []

    class Resolver:
        def require_module(self, module_name: str, *, extra: str, purpose: str) -> object:
            calls.append(module_name)
            raise RuntimeError("fictional unavailable parser")

    def unexpected_profile(*args: object, **kwargs: object) -> int:
        raise AssertionError("profiling ran without its parser")

    monkeypatch.setattr(cli_commands_module, "DEFAULT_CLI_DEPENDENCY_RESOLVER", Resolver())
    monkeypatch.setattr(cli_commands_module, "profile_query_command", unexpected_profile)

    with pytest.raises(RuntimeError, match="fictional unavailable parser"):
        run_dataset_command(argparse.Namespace(command="profile-query", adapter=adapter))

    assert calls == ["sqlglot"]


def test_dataset_path_preflight_precedes_optional_dependency_resolution(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    calls: list[str] = []

    def reject_overlap(source: Path, destination: Path) -> None:
        assert source == destination == tmp_path / "rules.json"
        calls.append("path preflight")
        raise ValueError("paths overlap")

    class Resolver:
        def require_module(self, module_name: str, *, extra: str, purpose: str) -> object:
            raise AssertionError("dependency resolution ran before path preflight")

    monkeypatch.setattr(cli_commands_module, "ensure_paths_distinct", reject_overlap)
    monkeypatch.setattr(cli_commands_module, "DEFAULT_CLI_DEPENDENCY_RESOLVER", Resolver())
    args = argparse.Namespace(
        command="profile-postgres",
        business_rules=tmp_path / "rules.json",
        output=tmp_path / "rules.json",
    )

    with pytest.raises(ValueError, match="paths overlap"):
        run_dataset_command(args)

    assert calls == ["path preflight"]


@pytest.mark.parametrize(
    ("command", "profile", "handler_name"),
    [
        ("generate", None, "generate_dataset_command"),
        ("generate", Path("fictional-profile.json"), "generate_dataset_from_profile_command"),
        ("generate-from-csv", None, "generate_dataset_from_csv_command"),
    ],
)
def test_generation_dispatch_binds_injected_rules_to_the_original_namespace(
    command: str,
    profile: Path | None,
    handler_name: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    args = argparse.Namespace(command=command, profile=profile, output_format=None)
    rows: dict[str, list[dict[str, object]]] = {"records": []}
    seen: list[tuple[object, ...]] = []
    report = object()

    def apply_rules(generated: object, parsed: argparse.Namespace, seed: int, spec: object) -> object:
        seen.append((generated, parsed, seed, spec))
        return report

    def generate(parsed: argparse.Namespace, *, business_rules_applier: object) -> int:
        assert parsed is args
        assert callable(business_rules_applier)
        assert business_rules_applier(rows, 2027, None) is report
        return 0

    monkeypatch.setattr(cli_commands_module, handler_name, generate)

    assert run_dataset_command(args, business_rules_applier=apply_rules) == 0
    assert seen == [(rows, args, 2027, None)]


def test_rule_loading_precedes_generation_option_rejection(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    rules = tmp_path / "rules.json"
    calls: list[Path] = []

    def reject_rules(path: Path) -> object:
        calls.append(path)
        raise ValueError("fictional rules rejected")

    monkeypatch.setattr(cli_commands_module, "load_business_rules", reject_rules)
    args = argparse.Namespace(
        command="generate", business_rules=rules, profile=None,
        workers=2, stream_csv=False, output_format=None,
    )

    with pytest.raises(ValueError, match="fictional rules rejected"):
        run_dataset_command(args)

    assert calls == [rules]


@pytest.mark.parametrize(
    ("edit_formats", "edit_actions", "decide", "trace", "expected"),
    [
        (True, True, False, True, "--edit-formats requires --decide"),
        (False, True, False, True, "--edit-actions requires --decide"),
        (False, False, True, True, "use --trace separately after saving decisions"),
    ],
)
def test_transformation_option_precedence_prevents_review_io(
    edit_formats: bool,
    edit_actions: bool,
    decide: bool,
    trace: bool,
    expected: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unexpected_io(*args: object, **kwargs: object) -> object:
        raise AssertionError("review I/O ran before argument checks")

    monkeypatch.setattr(cli_commands_module, "prepare_csv_review_from_paths", unexpected_io)
    monkeypatch.setattr(cli_commands_module, "edit_csv_policy_decisions", unexpected_io)
    args = argparse.Namespace(
        command="transform-review", edit_formats=edit_formats,
        edit_actions=edit_actions, decide=decide, trace=trace,
    )

    with pytest.raises(ValueError) as captured:
        run_dataset_command(args)

    assert str(captured.value) == expected
