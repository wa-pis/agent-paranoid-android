"""Local-only capture, publication and safe human/JSON CLI behavior."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from test_data_agent.cli import main
from test_data_agent.core.limits import GenerationBudget, GenerationLimitError
from test_data_agent.io import _postgres_ddl_import as workflow
from test_data_agent.io.readers import load_dataset_rows, load_dataset_spec
from test_data_agent.io.workflows import generate_dataset_bundle
from test_data_agent.validation import validate_dataset
from test_data_agent.validation.values import normalize_dataset_values
from test_data_agent.core.settings import OutputFormat
from test_data_agent.rules.validation import validate_business_rules


EXAMPLE = Path("examples/postgres_ddl/schema.sql").read_bytes()


def paths(tmp_path: Path) -> tuple[Path, Path]:
    source, output = tmp_path / "schema.sql", tmp_path / "candidate.json"
    source.write_bytes(EXAMPLE)
    return source, output


def command(source: Path, output: Path, *flags: str) -> list[str]:
    return ["import-postgres-ddl", str(source), "--count", "20", "--seed", "7", "--output", str(output), *flags]


def test_workflow_publishes_only_reviewable_spec_and_saved_rows_validate(tmp_path: Path) -> None:
    source, output = paths(tmp_path)
    result = workflow.import_postgres_ddl_file(source, output, row_count=20, seed=7)
    assert result.review_required
    assert result.entity_count == 2 and result.field_count == 10 and result.rows_per_entity == 20
    assert set(tmp_path.iterdir()) == {source, output}
    assert source.read_bytes() == EXAMPLE
    spec = load_dataset_spec(output)
    first, second = tmp_path / "first", tmp_path / "second"
    for destination in (first, second):
        bundle = generate_dataset_bundle(spec, output_folder=destination, output_format=OutputFormat.CSV, seed=7)
        assert bundle.validation.valid
        rows, errors = normalize_dataset_values(load_dataset_rows(destination), spec)
        assert not errors
        assert validate_dataset(rows, spec).valid
        assert validate_business_rules(rows, spec.business_rules).valid
    assert {p.name: p.read_bytes() for p in first.glob("*.csv")} == {p.name: p.read_bytes() for p in second.glob("*.csv")}


@pytest.mark.parametrize("flags", [(), ("--json",), ("--debug",), ("--json", "--debug")])
def test_human_json_debug_success_are_row_free(tmp_path: Path, capsys: pytest.CaptureFixture[str], flags: tuple[str, ...]) -> None:
    source, output = paths(tmp_path)
    assert main(command(source, output, *flags)) == 0
    stdout, stderr = capsys.readouterr()
    assert not stderr
    assert "unit_price" not in stdout and "catalog_items" not in stdout
    if "--json" in flags:
        response = json.loads(stdout)
        assert response["command"] == "test-data-agent import-postgres-ddl"
        assert response["result"]["review_required"] is True
        assert response["artifacts"] == [str(output)]
    else:
        assert "Review the saved spec" in stdout


@pytest.mark.parametrize("flags", [(), ("--json",), ("--debug",), ("--json", "--debug")])
def test_all_error_presentations_omit_source_and_paths(tmp_path: Path, capsys: pytest.CaptureFixture[str], flags: tuple[str, ...]) -> None:
    source, output = paths(tmp_path)
    source.write_text("CREATE TABLE fictional_hidden_marker (value_col TEXT DEFAULT 'never_return_me');")
    assert main(command(source, output, *flags)) == 2
    stdout, stderr = capsys.readouterr()
    presentation = stdout + stderr
    assert "unsupported_syntax" in presentation
    for secret in ("fictional_hidden_marker", "never_return_me", str(source), str(output), "Traceback"):
        assert secret not in presentation
    assert not output.exists()


def test_existing_destination_and_input_alias_are_preserved(tmp_path: Path) -> None:
    source, output = paths(tmp_path)
    output.write_text("fictional-existing-file")
    with pytest.raises(workflow.DdlFileImportError, match="unsafe"):
        workflow.import_postgres_ddl_file(source, output, row_count=20, seed=7)
    assert output.read_text() == "fictional-existing-file"
    alias = tmp_path / "alias.json"
    alias.hardlink_to(source)
    with pytest.raises(workflow.DdlFileImportError):
        workflow.import_postgres_ddl_file(source, alias, row_count=20, seed=7)
    assert source.read_bytes() == EXAMPLE and alias.read_bytes() == EXAMPLE


@pytest.mark.parametrize("kind", ["source-link", "output-link", "directory", "fifo"])
def test_nonregular_paths_fail_without_publication(tmp_path: Path, kind: str) -> None:
    import os
    source, output = paths(tmp_path)
    if kind == "source-link":
        link = tmp_path / "linked.sql"
        link.symlink_to(source)
        source = link
    elif kind == "output-link":
        output.symlink_to(source)
    elif kind == "directory":
        source = tmp_path
    else:
        source = tmp_path / "pipe.sql"
        os.mkfifo(source)
    with pytest.raises(workflow.DdlFileImportError):
        workflow.import_postgres_ddl_file(source, output, row_count=20, seed=7)
    if kind != "output-link":
        assert not output.exists()


@pytest.mark.parametrize("source,output", [(Path("-"), Path("candidate.json")),
                                           (Path("https://example.test/schema.sql"), Path("candidate.json")),
                                           (Path("schema.sql"), Path("candidate.yaml")),
                                           (Path("schema.sql"), Path("-"))])
def test_invalid_path_forms_fail_before_capture(source: Path, output: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def forbidden(*args: Any, **kwargs: Any) -> Any:
        raise AssertionError("capture must not run")
    monkeypatch.setattr(workflow, "_capture_schema", forbidden)
    with pytest.raises(workflow.DdlFileImportError) as caught:
        workflow.import_postgres_ddl_file(source, output, row_count=20, seed=7)
    assert caught.value.code == "invalid_path"


def test_oversized_input_and_expired_capture_never_publish(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    source, output = paths(tmp_path)
    source.write_bytes(b" " * 65537)
    with pytest.raises(workflow.DdlFileImportError):
        workflow.import_postgres_ddl_file(source, output, row_count=20, seed=7)
    assert not output.exists()
    source.write_bytes(EXAMPLE)
    class Expired(GenerationBudget):
        def check(self, stage: str) -> None:
            if stage == "DDL destination admission":
                raise GenerationLimitError("fictional-hidden-error")
    with pytest.raises(workflow.DdlFileImportError) as caught:
        workflow.import_postgres_ddl_file(source, output, row_count=20, seed=7, budget=Expired())
    assert caught.value.__context__ is None
    assert not output.exists()


@pytest.mark.parametrize("phase,error", [("_capture_schema", OSError("hidden-source-details")),
                                         ("import_postgres_ddl", RuntimeError("hidden-source-details")),
                                         ("write_dataset_spec_artifact", OSError("hidden-source-details"))])
def test_unexpected_failures_are_detached_and_sanitized(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, phase: str, error: Exception) -> None:
    source, output = paths(tmp_path)
    def fail(*args: Any, **kwargs: Any) -> Any:
        raise error
    monkeypatch.setattr(workflow, phase, fail)
    with pytest.raises(workflow.DdlFileImportError) as caught:
        workflow.import_postgres_ddl_file(source, output, row_count=20, seed=7)
    assert caught.value.__context__ is None
    assert caught.value.__cause__ is None
    assert "hidden-source-details" not in repr(caught.value)
    assert not output.exists()


def test_missing_source_uses_existing_error_code(tmp_path: Path) -> None:
    with pytest.raises(workflow.DdlFileImportError) as caught:
        workflow.import_postgres_ddl_file(tmp_path / "missing.sql", tmp_path / "new.json", row_count=20, seed=7)
    assert caught.value.code == "input_not_found"


def test_changed_source_during_shared_capture_is_refused(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from contextlib import contextmanager
    from test_data_agent.io import _json_schema_import as capture_owner

    source, output = paths(tmp_path)
    original_open = capture_owner.open_regular_file
    class MutatingHandle:
        def __init__(self, handle: Any) -> None:
            self.handle = handle
            self.changed = False
        def fileno(self) -> int:
            return self.handle.fileno()
        def read(self, size: int) -> bytes:
            data = self.handle.read(size)
            if not self.changed:
                self.changed = True
                source.write_bytes(EXAMPLE + b" ")
            return data
    @contextmanager
    def unstable_open(path: Path) -> Any:
        with original_open(path) as handle:
            yield MutatingHandle(handle)
    monkeypatch.setattr(capture_owner, "open_regular_file", unstable_open)
    with pytest.raises(workflow.DdlFileImportError) as caught:
        workflow.import_postgres_ddl_file(source, output, row_count=20, seed=7)
    assert caught.value.__context__ is None
    assert not output.exists()


def test_competing_destination_is_not_replaced_during_publication(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    source, output = paths(tmp_path)
    original = workflow.write_dataset_spec_artifact
    def competing_writer(*args: Any, **kwargs: Any) -> Any:
        output.write_bytes(b"fictional-other-writer")
        return original(*args, **kwargs)
    monkeypatch.setattr(workflow, "write_dataset_spec_artifact", competing_writer)
    with pytest.raises(workflow.DdlFileImportError):
        workflow.import_postgres_ddl_file(source, output, row_count=20, seed=7)
    assert output.read_bytes() == b"fictional-other-writer"


def test_decimal_candidate_can_save_but_unsafe_generation_publishes_no_bundle(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from test_data_agent.validation.reconciliation import GenerationValidationError

    source, candidate = tmp_path / "schema.sql", tmp_path / "candidate.json"
    source.write_text("CREATE TABLE fictional_values (amount_value DECIMAL(8,4) NOT NULL);")
    assert main(["import-postgres-ddl", str(source), "--count", "7", "--seed", "0", "--output", str(candidate)]) == 0
    stdout, stderr = capsys.readouterr()
    assert "does not guarantee generation" in stdout
    assert "sampled DECIMAL values may be refused" in stdout and not stderr
    destination = tmp_path / "generated"
    spec = load_dataset_spec(candidate)
    with pytest.raises(GenerationValidationError, match="post-solve privacy validation"):
        generate_dataset_bundle(spec, output_folder=destination, output_format=OutputFormat.CSV, seed=0)
    assert not destination.exists()
    assert set(tmp_path.iterdir()) == {source, candidate}


@pytest.mark.parametrize("flags", [(), ("--json",), ("--debug",), ("--json", "--debug")])
@pytest.mark.parametrize("root_flags", [False, True])
@pytest.mark.parametrize("invalid", ["count", "seed", "unknown", "extra", "debug-assignment", "json-assignment"])
def test_parser_errors_are_ddl_scoped_and_value_free(
    capsys: pytest.CaptureFixture[str], flags: tuple[str, ...], root_flags: bool, invalid: str,
) -> None:
    args = ["import-postgres-ddl", "fictional_hidden_source.sql", "--count", "7", "--seed", "0",
            "--output", "fictional_hidden_output.json"]
    marker = "fictional_hidden_option"
    if invalid in {"count", "seed"}:
        args[args.index("--" + invalid) + 1] = marker
    elif invalid == "unknown":
        args.extend(["--unknown=" + marker])
    elif invalid == "extra":
        args.append(marker)
    elif invalid == "debug-assignment":
        args.insert(0 if root_flags else len(args), "--debug=" + marker)
    else:
        args.insert(0 if root_flags else len(args), "--json=" + marker)
    args = [*flags, *args] if root_flags else [*args, *flags]
    with pytest.raises(SystemExit) as caught:
        main(args)
    assert caught.value.code == 2
    stdout, stderr = capsys.readouterr()
    presentation = stdout + stderr
    assert "invalid PostgreSQL DDL import arguments" in presentation
    for value in (marker, "fictional_hidden_source", "fictional_hidden_output", "Traceback", "transformation"):
        assert value not in presentation
    if "--json" in flags or invalid == "json-assignment":
        assert json.loads(stdout)["error"]["code"] == "invalid_arguments"
        assert not stderr


def test_invalid_root_option_value_before_ddl_is_also_redacted(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        main(["--json", "--unknown", "fictional_hidden_option", "import-postgres-ddl"])
    stdout, stderr = capsys.readouterr()
    assert "fictional_hidden_option" not in stdout + stderr
    assert "invalid PostgreSQL DDL import arguments" in stdout


def test_ddl_word_as_other_command_filename_preserves_other_parser_contract() -> None:
    from test_data_agent.cli import build_parser

    parser = build_parser(["profile-csv", "import-postgres-ddl"])
    assert parser._fixed_error_message is None


def test_english_russian_ddl_examples_and_fixed_warnings_match() -> None:
    import re

    sections = []
    for path in (Path("docs/reference/cli.md"), Path("docs/ru/reference/cli.md")):
        section = path.read_text().split("## import-postgres-ddl (", 1)[1]
        for detail in ("decimal_generation_privacy_may_refuse", "DECIMAL(8,4)", "seed 0",
                       "invalid PostgreSQL DDL import arguments"):
            assert detail in section
        sections.append(re.findall(r"```bash\n(.*?)```", section, flags=re.DOTALL))
    assert sections[0] == sections[1] and len(sections[0]) == 2
