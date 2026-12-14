from __future__ import annotations

import argparse
import json
import shlex
from pathlib import Path
from typing import Any

import pytest

import test_data_agent.cli as cli_module
from test_data_agent.cli_parser import local_category_field


CONTRACT_PATH = Path("tests/fixtures/contracts/cli-parser-surface.json")


def load_contract() -> dict[str, Any]:
    return json.loads(CONTRACT_PATH.read_text())


def test_root_help_matches_public_command_contract(capsys) -> None:
    contract = load_contract()

    with pytest.raises(SystemExit) as exc_info:
        cli_module.main(["--help"])

    output = capsys.readouterr()
    assert exc_info.value.code == 0
    assert output.err == ""
    for command in contract["commands"]:
        assert command in output.out
    for alias, canonical in contract["aliases"].items():
        assert f"{canonical} ({alias})" in output.out


def test_validate_help_example_preserves_generation_report(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys,
) -> None:
    with pytest.raises(SystemExit) as exc_info:
        cli_module.main(["validate", "--help"])
    output = capsys.readouterr()
    assert exc_info.value.code == 0
    assert output.err == ""
    example = output.out.split("Example:\n", 1)[1].split("\n\n", 1)[0]
    command = shlex.split(example.replace("\\\n", ""))
    assert command[0] == "test-data-agent"
    arguments = command[1:]

    monkeypatch.chdir(tmp_path)
    spec_path = Path(arguments[1])
    rows_dir = Path(arguments[2])
    spec_path.write_text(
        json.dumps(
            {
                "entities": [
                    {
                        "name": "customers",
                        "row_count": 2,
                        "primary_key": "customer_id",
                        "fields": [
                            {
                                "name": "customer_id",
                                "data_type": "integer",
                                "is_identifier": True,
                            }
                        ],
                    }
                ]
            }
        )
    )
    assert (
        cli_module.main(
            [
                "generate",
                str(spec_path),
                "--seed",
                "24680",
                "--format",
                "csv",
                "--output",
                str(rows_dir),
            ]
        )
        == 0
    )
    original_report = rows_dir / "validation_report.json"
    original_bytes = original_report.read_bytes()

    assert cli_module.main(arguments) == 0

    assert original_report.read_bytes() == original_bytes
    revalidation_report = Path(arguments[arguments.index("--output") + 1])
    assert revalidation_report != original_report
    assert json.loads(revalidation_report.read_text())["valid"] is True


def test_parser_errors_escape_control_characters(capsys) -> None:
    parser = cli_module.HelpfulArgumentParser(prog="test-data-agent")

    with pytest.raises(SystemExit) as exc_info:
        parser.error("invalid\nFORGED\x1b[31m")

    output = capsys.readouterr()
    assert exc_info.value.code == 2
    assert output.err.count("\n") == 3
    assert r"invalid\nFORGED\u001b[31m" in output.err
    assert "\x1b" not in output.err


def test_doctor_parser_accepts_profiling_extra(monkeypatch: pytest.MonkeyPatch) -> None:
    parsed: list[argparse.Namespace] = []

    def capture(args: argparse.Namespace) -> int:
        parsed.append(args)
        return 0

    monkeypatch.setattr(cli_module, "run_command", capture)

    assert cli_module.main(["doctor", "--require-extra", "profiling", "--skip-smoke"]) == 0
    assert parsed[0].require_extra == ["profiling"]


def test_agent_plan_parser_defaults_match_contract(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    parsed: list[argparse.Namespace] = []

    def capture(args: argparse.Namespace) -> int:
        parsed.append(args)
        return 0

    monkeypatch.setattr(cli_module, "run_command", capture)

    assert (
        cli_module.main(
            [
                "agent-plan",
                "source.csv",
                "--workspace",
                "workspace",
            ]
        )
        == 0
    )

    assert len(parsed) == 1
    actual = vars(parsed[0])
    expected = load_contract()["agent_plan_defaults"]
    assert {name: actual[name] for name in expected} == expected


def test_agent_plan_parser_exposes_no_cache_as_an_explicit_refresh(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    parsed: list[argparse.Namespace] = []

    def capture(args: argparse.Namespace) -> int:
        parsed.append(args)
        return 0

    monkeypatch.setattr(cli_module, "run_command", capture)

    assert (
        cli_module.main(
            [
                "agent-plan",
                "source.csv",
                "--workspace",
                "workspace",
                "--no-cache",
            ]
        )
        == 0
    )

    assert len(parsed) == 1
    assert parsed[0].no_cache is True


def test_local_category_parser_preserves_qualified_entity_scope() -> None:
    field = local_category_field("hr.public.employees.status")

    assert field.entity == "hr.public.employees"
    assert field.field == "status"


@pytest.mark.parametrize(
    ("alias", "arguments"),
    [
        (
            "profile-csv-folder",
            ["source", "--output", "profile.json"],
        ),
        (
            "generate-from-csv-folder",
            [
                "source",
                "--output",
                "generated",
                "--seed",
                "1",
                "--format",
                "csv",
            ],
        ),
    ],
)
def test_cli_aliases_reach_dispatch(
    alias: str,
    arguments: list[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    parsed: list[argparse.Namespace] = []

    def capture(args: argparse.Namespace) -> int:
        parsed.append(args)
        return 0

    monkeypatch.setattr(cli_module, "run_command", capture)

    assert cli_module.main([alias, *arguments]) == 0
    assert len(parsed) == 1
    assert parsed[0].command == alias
    assert alias in load_contract()["aliases"]
