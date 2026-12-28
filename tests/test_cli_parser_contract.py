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


@pytest.mark.parametrize("flag", ["--debug", "--deb", "--d", "--json", "--js", "--j"])
@pytest.mark.parametrize("command", ["transform-execute", "transform-approve", "transform-batch"])
def test_transformation_parser_redacts_rejected_values_with_runtime_flags(
    flag: str, command: str, capsys,
) -> None:
    marker = "fictional-private-argument-marker"
    arguments = [flag, command]
    if command == "transform-batch":
        # The outer parser rejects an unknown flag before handing off an operation.
        arguments.append(f"--{marker}")
    else:
        arguments.extend([
            "fictional.csv", "fictional.yaml", "fictional-destination",
            "--snapshot-sha256", "0" * 64, "--max-output-bytes", marker,
        ])

    with pytest.raises(SystemExit) as exc_info:
        cli_module.build_parser(arguments).parse_args(arguments)

    output = capsys.readouterr()
    assert exc_info.value.code == 2
    assert marker not in output.out + output.err
    if flag.startswith("--j"):
        assert output.err == ""
        document = json.loads(output.out)
        assert document["error"]["code"] == "invalid_arguments"
        assert document["error"]["message"] == "invalid transformation arguments"
    else:
        assert output.out == ""
        assert "invalid transformation arguments" in output.err


@pytest.mark.parametrize("position", ["before_command", "after_command", "after_arguments"])
def test_abbreviated_json_preserves_transformation_parser_error_mode(position: str, capsys) -> None:
    arguments = [
        "transform-execute", "fictional.csv", "fictional.yaml", "fictional-destination",
        "--snapshot-sha256", "0" * 64, "--max-output-bytes", "fictional-private-marker",
    ]
    arguments.insert({"before_command": 0, "after_command": 1,
                      "after_arguments": len(arguments)}[position], "--jso")

    with pytest.raises(SystemExit) as exc_info:
        cli_module.build_parser(arguments).parse_args(arguments)

    output = capsys.readouterr()
    assert exc_info.value.code == 2
    assert output.err == ""
    assert json.loads(output.out)["error"]["message"] == "invalid transformation arguments"
    assert "fictional-private-marker" not in output.out


@pytest.mark.parametrize("flag", ["--json", "--jso", "--j", "--debug", "--debu", "--d"])
@pytest.mark.parametrize("command", ["transform-execute", "transform-approve", "transform-batch"])
def test_transformation_rejects_attached_root_flag_values_without_disclosure(
    flag: str, command: str, monkeypatch: pytest.MonkeyPatch, capsys,
) -> None:
    marker = "fictional-private-root-option"
    arguments = [f"{flag}={marker}", command, "fictional.csv", "fictional.yaml",
                 "fictional-destination"]
    _assert_transformation_root_error(arguments, marker, flag.startswith("--j"), monkeypatch, capsys)


@pytest.mark.parametrize("prefix", ["--", "-"])
@pytest.mark.parametrize("json_output", [False, True])
@pytest.mark.parametrize("command", ["transform-execute", "transform-approve", "transform-batch"])
def test_transformation_rejects_unknown_leading_flags_without_disclosure(
    prefix: str, json_output: bool, command: str, monkeypatch: pytest.MonkeyPatch, capsys,
) -> None:
    marker = "fictional-private-root-option"
    arguments = [f"{prefix}{marker}", *(["--json"] if json_output else []), command,
                 "fictional.csv", "fictional.yaml", "fictional-destination"]
    _assert_transformation_root_error(arguments, marker, json_output, monkeypatch, capsys)


def _assert_transformation_root_error(
    arguments: list[str], marker: str, json_output: bool,
    monkeypatch: pytest.MonkeyPatch, capsys,
) -> None:
    from test_data_agent import cli_transformation_candidate

    def unexpected_dispatch(*args, **kwargs):
        pytest.fail("rejected arguments reached a command handler")

    monkeypatch.setattr(cli_module, "run_command", unexpected_dispatch)
    monkeypatch.setattr(cli_transformation_candidate, "_candidate_common_main", unexpected_dispatch)
    with pytest.raises(SystemExit) as exc_info:
        cli_module.main(arguments)
    output = capsys.readouterr()
    assert exc_info.value.code == 2
    assert marker not in output.out + output.err
    if json_output:
        assert output.err == ""
        document = json.loads(output.out)
        assert document["error"]["code"] == "invalid_arguments"
        assert document["error"]["message"] == "invalid transformation arguments"
    else:
        assert output.out == ""
        assert "invalid transformation arguments" in output.err


def test_root_literal_delimiter_does_not_select_a_later_transformation_command(capsys) -> None:
    arguments = ["--", "transform-execute", "--fictional-unknown-option"]
    with pytest.raises(SystemExit) as exc_info:
        cli_module.build_parser(arguments).parse_args(arguments)
    output = capsys.readouterr()
    assert exc_info.value.code == 2
    assert "invalid transformation arguments" not in output.err


@pytest.mark.parametrize("flags", [["--j"], ["--debu"], ["--de", "--jso"], ["--js", "--d"]])
def test_abbreviated_root_flags_reach_dispatch_without_execution(
    flags: list[str], monkeypatch: pytest.MonkeyPatch,
) -> None:
    parsed: list[argparse.Namespace] = []

    def capture(args: argparse.Namespace) -> int:
        parsed.append(args)
        return 0

    monkeypatch.setattr(cli_module, "run_command", capture)
    assert cli_module.main([*flags, "examples"]) == 0
    assert len(parsed) == 1
    assert parsed[0].json_output is any(flag.startswith("--j") for flag in flags)
    assert parsed[0].debug is any(flag.startswith("--d") for flag in flags)


def test_subcommand_decimal_option_is_not_a_global_debug_abbreviation(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    parsed: list[argparse.Namespace] = []

    def capture(args: argparse.Namespace) -> int:
        parsed.append(args)
        return 0

    monkeypatch.setattr(cli_module, "run_command", capture)
    assert cli_module.main(["infer-spec", "fictional-profile.json", "--dec", "fields.yaml",
                            "--output", "fictional-spec.yaml"]) == 0
    assert parsed[0].decimal_fields == Path("fields.yaml")
    assert parsed[0].debug is False


@pytest.mark.parametrize("literal", ["--json", "--js", "--debug", "--deb"])
def test_delimited_runtime_prefix_is_a_positional_value_not_an_output_flag(
    literal: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    parsed: list[argparse.Namespace] = []

    def capture(args: argparse.Namespace) -> int:
        parsed.append(args)
        return 0

    monkeypatch.setattr(cli_module, "run_command", capture)
    assert cli_module.main(["infer-spec", "--output", "fictional-spec.yaml", "--", literal]) == 0
    assert parsed[0].json_output is False
    assert parsed[0].debug is False
    assert parsed[0].profile == Path(literal)


def test_transformation_name_as_a_source_does_not_select_transformation_errors(capsys) -> None:
    arguments = ["profile-csv", "transform-execute", "--output", "fictional-profile.json",
                 "--fictional-unknown-option"]
    with pytest.raises(SystemExit) as exc_info:
        cli_module.build_parser(arguments).parse_args(arguments)
    output = capsys.readouterr()
    assert exc_info.value.code == 2
    assert "invalid transformation arguments" not in output.err
    assert "--fictional-unknown-option" in output.err


def test_json_prefix_is_unambiguous_across_public_parsers() -> None:
    root = cli_module.build_parser([])
    parsers = [root]
    for action in root._actions:
        if isinstance(action, argparse._SubParsersAction):
            parsers.extend(set(action.choices.values()))
    for parser in parsers:
        json_options = {option for action in parser._actions
                        for option in action.option_strings if option.startswith("--j")}
        assert json_options == {"--json"}, parser.prog


@pytest.mark.parametrize("prefix", ["--d", "--de"])
def test_subcommand_ambiguous_runtime_prefix_stays_rejected(prefix: str, capsys) -> None:
    arguments = ["infer-spec", "fictional.json", "--output", "fictional.yaml", prefix]
    with pytest.raises(SystemExit) as exc_info:
        cli_module.build_parser(arguments).parse_args(arguments)
    output = capsys.readouterr()
    assert exc_info.value.code == 2
    assert "ambiguous option" in output.err


def test_batch_dispatch_preserves_operation_arguments_without_execution(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from test_data_agent import cli_transformation_candidate

    captured: list[tuple[list[str], bool]] = []

    def capture(arguments: list[str], *, versioned_output: bool) -> int:
        captured.append((arguments, versioned_output))
        return 0

    monkeypatch.setattr(cli_transformation_candidate, "_candidate_common_main", capture)
    operation = ["review", "fictional-root", "fictional.yaml", "--js", "--max-review-bytes", "2048"]
    assert cli_module.main(["--de", "--jso", "transform-batch", *operation]) == 0
    assert captured == [(operation, True)]
