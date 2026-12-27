"""Finite fictional-file acceptance for the review-first JSON Schema consumer."""

from __future__ import annotations

from contextlib import contextmanager
import errno
import json
import os
from pathlib import Path
import socket
from typing import Any, BinaryIO, Callable, Iterator
import urllib.request

import pytest

from test_data_agent.cli import build_parser, main
from test_data_agent.cli_contract import CliSuccessResponse
from test_data_agent.core.limits import GenerationBudget
from test_data_agent.generation import entity_generator
from test_data_agent.io import _json_schema_import as workflow
from test_data_agent.io import artifacts, path_policy
from test_data_agent.io.readers import load_dataset_spec
from test_data_agent.validation import validate_dataset


MARKER = "fictional_private_schema_marker"
COMPETITOR = b"independent fictional artifact\n"


def _schema() -> dict[str, Any]:
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "properties": {
            "label": {"type": "string", "minLength": 2, "maxLength": 6},
            "amount": {"type": "integer", "minimum": 1, "maximum": 5},
            "active": {"type": "boolean"},
        },
        "required": ["label", "amount", "active"],
        "additionalProperties": False,
    }


def _files(tmp_path: Path, payload: bytes | None = None) -> tuple[Path, Path]:
    source = tmp_path / f"{MARKER}_input.json"
    source.write_bytes(json.dumps(_schema()).encode() if payload is None else payload)
    return source, tmp_path / f"{MARKER}_output.json"


def _args(source: Path, output: Path, *flags: str) -> list[str]:
    return [
        "import-json-schema", str(source), "--entity", "widgets", "--count", "24",
        "--seed", "7", "--output", str(output), *flags,
    ]


def _import(source: Path, output: Path, **options: Any) -> Any:
    return workflow.import_json_schema_file(
        source, output, entity_name="widgets", row_count=24, seed=7, **options,
    )


def _reject(source: Path, output: Path, **options: Any) -> Any:
    with pytest.raises(workflow.JsonSchemaFileImportError) as caught:
        _import(source, output, **options)
    error = caught.value
    assert error.code in {
        "invalid_input", "input_not_found", "invalid_path", "io_failure",
        "cancelled", "internal_error",
    }
    assert 0 < len(str(error)) <= 256
    assert MARKER not in str(error) + repr(error)
    assert str(source) not in str(error) and str(output) not in str(error)
    assert error.__cause__ is None
    assert error.__context__ is None or error.__suppress_context__
    return error


class _ReadHook:
    def __init__(self, handle: BinaryIO, hook: Callable[[BinaryIO, int, bytes], None]):
        self.handle = handle
        self.hook = hook

    def fileno(self) -> int:
        return self.handle.fileno()

    def read(self, size: int = -1) -> bytes:
        assert 0 < size <= 4096
        value = self.handle.read(size)
        self.hook(self.handle, size, value)
        return value


def _hook_reads(
    monkeypatch: pytest.MonkeyPatch,
    hook: Callable[[BinaryIO, int, bytes], None],
) -> None:
    original = workflow.open_regular_file

    @contextmanager
    def opened(path: Path) -> Iterator[_ReadHook]:
        with original(path) as handle:
            yield _ReadHook(handle, hook)

    monkeypatch.setattr(workflow, "open_regular_file", opened)


@pytest.mark.parametrize("json_output", [False, True], ids=["human", "json"])
def test_cli_saves_complete_reviewable_spec_and_value_free_summary(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], json_output: bool,
) -> None:
    source, output = _files(tmp_path)
    original = source.read_bytes(), path_policy.path_identity(source)
    assert main(_args(source, output, *(["--json"] if json_output else []))) == 0
    captured = capsys.readouterr()
    spec = load_dataset_spec(output)
    assert spec.entity("widgets").row_count == 24
    assert spec.generation_settings.seed == 7
    assert spec.business_rules is not None
    assert [field.name for field in spec.entity("widgets").fields] == ["active", "amount", "label"]
    assert all(not field.nullable and field.null_ratio == 0 for field in spec.entity("widgets").fields)
    assert original == (source.read_bytes(), path_policy.path_identity(source))
    assert {path.name for path in tmp_path.iterdir()} == {source.name, output.name}
    assert output.stat().st_mode & 0o777 == 0o600
    if json_output:
        status = json.loads(captured.out)
        assert status["schema_version"] == "1.0" and status["ok"] is True
        assert status["command"] == "test-data-agent import-json-schema"
        assert status["status"] == "succeeded" and status["exit_code"] == 0
        assert status["artifacts"] == [str(output)]
        result = status["result"]
        assert result["entity_count"] == 1 and result["field_count"] == 3
        assert result["row_count"] == 24 and result["review_required"] is True
        assert isinstance(result["assumptions"], list) and result["assumptions"]
        assert "datasetspec_scalar_coercion" in result["assumptions"]
        assert not {"schema", "spec", "rows", "input", "output"} & result.keys()
        assert not any(token in json.dumps(result) for token in (MARKER, "widgets", "label", "amount", "active"))
        assert captured.err == ""
    else:
        assert "review" in (captured.out + captured.err).lower()
        assert "DatasetSpec scalar conversions" in captured.out
        assert not any(token in captured.out + captured.err for token in (MARKER, "widgets", str(tmp_path)))
    assert spec.model_dump_json() not in captured.out + captured.err


def test_saved_spec_repeats_and_separately_generated_rows_conform(tmp_path: Path) -> None:
    source, output = _files(tmp_path)
    first = _import(source, output)
    second_path = tmp_path / "second.json"
    second = _import(source, second_path)
    assert first.as_dict() == second.as_dict()
    assert first.entity_count == 1 and first.review_required is True
    assert isinstance(first.assumptions, tuple)
    assert "widgets" not in repr(first) and MARKER not in repr(first)
    assert output.read_bytes() == second_path.read_bytes()
    spec = load_dataset_spec(output)
    rows = entity_generator.generate_dataset(spec, seed=spec.generation_settings.seed)
    assert rows == entity_generator.generate_dataset(load_dataset_spec(second_path), seed=7)
    assert len(rows["widgets"]) == 24
    for row in rows["widgets"]:
        assert set(row) == {"active", "amount", "label"}
        assert type(row["active"]) is bool
        assert type(row["amount"]) is int and 1 <= row["amount"] <= 5
        assert type(row["label"]) is str and 2 <= len(row["label"]) <= 6
    assert validate_dataset(rows, spec).valid
    for amount in (0, 6):
        tampered = {"widgets": [{"active": True, "amount": amount, "label": "ok"}]}
        assert not validate_dataset(tampered, spec).valid


def test_json_reports_expanded_quoted_user_destination_without_postpublication_stat(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    source, _ = _files(tmp_path)
    selected = Path("~/fictional-candidates/candidate.json")
    destination = tmp_path / "fictional-home" / "fictional-candidates" / "candidate.json"
    expanduser = Path.expanduser
    exists = Path.exists
    write = workflow.write_dataset_spec_artifact
    published = [False]

    def expanded(path: Path) -> Path:
        return destination if path == selected else expanduser(path)

    def checked_exists(path: Path) -> bool:
        if published[0] and path in {selected, destination}:
            pytest.fail("success presentation reinspected the published destination")
        return exists(path)

    def written(*args: Any, **kwargs: Any) -> None:
        write(*args, **kwargs)
        published[0] = True

    monkeypatch.setattr(Path, "expanduser", expanded)
    monkeypatch.setattr(Path, "exists", checked_exists)
    monkeypatch.setattr(workflow, "write_dataset_spec_artifact", written)
    assert main(_args(source, selected, "--json")) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    status = json.loads(captured.out)
    assert status["ok"] is True and status["artifacts"] == [str(destination)]
    assert load_dataset_spec(destination).generation_settings.seed == 7


def test_json_envelope_failure_is_sanitized_even_under_debug(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
) -> None:
    source, output = _files(tmp_path)

    def failed(*args: Any, **kwargs: Any) -> str:
        raise RuntimeError(MARKER + str(source))

    monkeypatch.setattr(CliSuccessResponse, "model_dump_json", failed)
    assert main(_args(source, output, "--json", "--debug")) == 70
    captured = capsys.readouterr()
    assert MARKER not in captured.out + captured.err
    assert str(tmp_path) not in captured.out + captured.err
    assert "Traceback" not in captured.out + captured.err
    status = json.loads(captured.out or captured.err)
    assert status["ok"] is False and status["error"]["code"] == "internal_error"
    # Presentation happens after successful publication; the reviewable spec remains.
    assert load_dataset_spec(output).entity("widgets").row_count == 24


def test_import_makes_no_generation_database_network_or_provider_calls(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    from test_data_agent.postgres_client import PostgresClient
    from test_data_agent.providers.gigachat import GigaChatAdvisorClient
    from test_data_agent.providers.openai import OpenAIAdvisorClient
    from test_data_agent.trino_client import TrinoClient

    source, output = _files(tmp_path)

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        pytest.fail("metadata-file import crossed a generation or external-I/O boundary")

    for owner, name in (
        (socket, "create_connection"), (socket.socket, "connect"),
        (urllib.request, "urlopen"), (OpenAIAdvisorClient, "__init__"),
        (GigaChatAdvisorClient, "__init__"), (PostgresClient, "session"),
        (TrinoClient, "execute_query"), (entity_generator, "generate_dataset"),
        (entity_generator, "_generate_dataset_candidates"),
    ):
        monkeypatch.setattr(owner, name, forbidden)
    assert _import(source, output).field_count == 3


@pytest.mark.parametrize("omitted", ["input", "--entity", "--count", "--seed", "--output"])
def test_parser_requires_all_import_arguments(tmp_path: Path, omitted: str) -> None:
    source, output = _files(tmp_path)
    arguments = _args(source, output)
    index = 1 if omitted == "input" else arguments.index(omitted)
    del arguments[index:index + (1 if omitted == "input" else 2)]
    with pytest.raises(SystemExit) as caught:
        build_parser(arguments).parse_args(arguments)
    assert caught.value.code == 2


@pytest.mark.parametrize("extra", [["--overwrite"], ["--count", "0"], ["--seed", "-1"]])
def test_parser_refuses_overwrite_and_invalid_generation_metadata(tmp_path: Path, extra: list[str]) -> None:
    source, output = _files(tmp_path)
    arguments = _args(source, output, *extra)
    with pytest.raises(SystemExit) as caught:
        build_parser(arguments).parse_args(arguments)
    assert caught.value.code == 2


@pytest.mark.parametrize("kind", ["same", "resolved", "hardlink", "input-link", "input-dangling", "input-parent-link",
                                  "output-link", "output-dangling", "output-parent-link", "directory", "fifo"])
def test_alias_links_and_nonregular_paths_fail_without_touching_inputs(
    tmp_path: Path, kind: str,
) -> None:
    source, output = _files(tmp_path)
    original = source.read_bytes()
    if kind == "same":
        output = source
    elif kind == "resolved":
        (tmp_path / "sub").mkdir()
        output = tmp_path / "sub" / ".." / source.name
    elif kind == "hardlink":
        os.link(source, output)
    elif kind in {"input-link", "input-dangling"}:
        link = tmp_path / "input-link.json"
        link.symlink_to(source if kind == "input-link" else tmp_path / "missing.json")
        source = link
    elif kind in {"input-parent-link", "output-parent-link"}:
        actual = tmp_path / "real"
        actual.mkdir()
        link = tmp_path / "parent-link"
        link.symlink_to(actual, target_is_directory=True)
        if kind == "input-parent-link":
            (actual / "source.json").write_bytes(original)
            source = link / "source.json"
        else:
            output = link / "candidate.json"
    elif kind in {"output-link", "output-dangling"}:
        output.symlink_to(source if kind == "output-link" else tmp_path / "missing.json")
    elif kind == "directory":
        source.unlink()
        source.mkdir()
    else:
        source.unlink()
        os.mkfifo(source)
    before = {path: path.lstat() for path in tmp_path.rglob("*")}
    _reject(source, output)
    assert before.keys() == {path for path in tmp_path.rglob("*")}
    for path, state in before.items():
        current = path.lstat()
        assert (state.st_dev, state.st_ino, state.st_mode) == (current.st_dev, current.st_ino, current.st_mode)
    if kind not in {"directory", "fifo", "input-dangling"}:
        assert source.read_bytes() == original


@pytest.mark.parametrize("which,name", [
    ("input", "-"), ("output", "-"),
    ("output", "candidate.yaml"), ("output", "candidate.txt"),
    ("input", "https://fictional.invalid/schema.json"),
    ("output", "https://fictional.invalid/candidate.json"),
])
def test_document_streams_and_non_json_suffixes_are_refused(
    tmp_path: Path, which: str, name: str,
) -> None:
    source, output = _files(tmp_path)
    if which == "input":
        source = Path(name) if name == "-" or "://" in name else source.rename(tmp_path / name)
    else:
        output = Path(name) if name == "-" or "://" in name else tmp_path / name
    _reject(source, output)
    if which == "output" and name != "-":
        assert not output.exists()


@pytest.mark.parametrize("kind", ["malformed", "unsupported", "privacy", "scalar", "duplicate", "utf8"])
@pytest.mark.parametrize("flags", [[], ["--json"], ["--debug"], ["--json", "--debug"]])
def test_rejected_schemas_never_disclose_keys_values_paths_or_create_parents(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], kind: str, flags: list[str],
) -> None:
    schema = _schema()
    if kind == "unsupported":
        schema["description"] = MARKER
    elif kind == "privacy":
        schema["properties"] = {"email": {"type": "string", "minLength": 2, "maxLength": 6}}
        schema["required"] = ["email"]
    payload = {
        "malformed": ('{"' + MARKER + '":}').encode(), "scalar": json.dumps(MARKER).encode(),
        "duplicate": ('{"' + MARKER + '":1,"' + MARKER + '":2}').encode(), "utf8": b"\xff",
    }.get(kind, json.dumps(schema).encode())
    source, _ = _files(tmp_path, payload)
    output = tmp_path / "uncreated" / "candidate.json"
    assert main(_args(source, output, *flags)) == 2
    captured = capsys.readouterr()
    assert MARKER not in captured.out + captured.err
    assert str(tmp_path) not in captured.out + captured.err
    assert "Traceback" not in captured.out + captured.err
    assert source.read_bytes() == payload and not output.parent.exists()
    if "--json" in flags:
        status = json.loads(captured.out or captured.err)
        assert status["schema_version"] == "1.0" and status["ok"] is False
        assert status["error"]["exit_code"] == 2
        assert status["error"]["code"] == "invalid_input"


@pytest.mark.parametrize("phase", ["existing", "serialization", "installation"])
def test_existing_and_racing_destinations_are_preserved(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, phase: str,
) -> None:
    source, output = _files(tmp_path)
    original = source.read_bytes()
    injected: list[str] = []

    def competitor() -> None:
        output.write_bytes(COMPETITOR)
        injected.append(phase)

    if phase == "existing":
        competitor()
    elif phase == "serialization":
        serialize = artifacts.dataset_spec_to_json

        def serialize_race(*args: Any, **kwargs: Any) -> str:
            value = serialize(*args, **kwargs)
            competitor()
            return value

        monkeypatch.setattr(artifacts, "dataset_spec_to_json", serialize_race)
    else:
        link = path_policy.os.link

        def link_race(src: Any, dst: Any, **kwargs: Any) -> Any:
            if dst == output.name:
                competitor()
            return link(src, dst, **kwargs)

        monkeypatch.setattr(path_policy.os, "link", link_race)
    _reject(source, output)
    assert injected == [phase]
    assert output.read_bytes() == COMPETITOR and source.read_bytes() == original
    assert set(tmp_path.iterdir()) == {source, output}


def test_one_budget_precedes_capture_and_reaches_import_and_no_overwrite_writer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    source, output = _files(tmp_path)
    factories: list[GenerationBudget] = []
    original_distinct = workflow.ensure_paths_distinct
    original_open = workflow.open_regular_file
    original_import = workflow._import_json_schema
    original_write = workflow.write_dataset_spec_artifact
    phases: list[str] = []

    class ObservedBudget(GenerationBudget):
        def __init__(self) -> None:
            super().__init__()
            factories.append(self)

    def distinct(*args: Any, **kwargs: Any) -> None:
        assert len(factories) == 1
        phases.append("paths")
        original_distinct(*args, **kwargs)

    @contextmanager
    def opened(path: Path) -> Iterator[BinaryIO]:
        assert len(factories) == 1
        phases.append("capture")
        with original_open(path) as handle:
            yield handle

    def imported(*args: Any, **kwargs: Any) -> Any:
        assert kwargs["budget"] is factories[0]
        phases.append("import")
        return original_import(*args, **kwargs)

    def written(*args: Any, **kwargs: Any) -> None:
        assert kwargs["budget"] is factories[0] and kwargs["overwrite"] is False
        phases.append("write")
        original_write(*args, **kwargs)

    monkeypatch.setattr(workflow, "GenerationBudget", ObservedBudget)
    monkeypatch.setattr(workflow, "ensure_paths_distinct", distinct)
    monkeypatch.setattr(workflow, "open_regular_file", opened)
    monkeypatch.setattr(workflow, "_import_json_schema", imported)
    monkeypatch.setattr(workflow, "write_dataset_spec_artifact", written)
    _import(source, output)
    assert len(factories) == 1 and phases == ["paths", "capture", "import", "write"]


@pytest.mark.parametrize("phase", ["read", "eof", "import", "serialization", "installed"])
def test_original_deadline_applies_through_capture_mapping_and_publication(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, phase: str,
) -> None:
    source, output = _files(tmp_path)
    clock = [0.0]
    budget = GenerationBudget(1, clock=lambda: clock[0])
    seen: list[str] = []

    def expire() -> None:
        seen.append(phase)
        clock[0] = 2.0

    if phase in {"read", "eof"}:
        def read_hook(handle: BinaryIO, size: int, value: bytes) -> None:
            if bool(value) == (phase == "read"):
                expire()
        _hook_reads(monkeypatch, read_hook)
    elif phase == "import":
        original_import = workflow._import_json_schema

        def imported(*args: Any, **kwargs: Any) -> Any:
            assert kwargs["budget"] is budget
            result = original_import(*args, **kwargs)
            expire()
            return result

        monkeypatch.setattr(workflow, "_import_json_schema", imported)
    elif phase == "serialization":
        serialize = artifacts.dataset_spec_to_json

        def serialized(*args: Any, **kwargs: Any) -> str:
            value = serialize(*args, **kwargs)
            expire()
            return value

        monkeypatch.setattr(artifacts, "dataset_spec_to_json", serialized)
    else:
        link = path_policy.os.link

        def installed(src: Any, dst: Any, **kwargs: Any) -> Any:
            result = link(src, dst, **kwargs)
            if dst == output.name:
                expire()
            return result

        monkeypatch.setattr(path_policy.os, "link", installed)
    _reject(source, output, budget=budget)
    assert seen == [phase]
    assert not output.exists() and set(tmp_path.iterdir()) == {source}


@pytest.mark.parametrize("replacement", [False, True], ids=["rollback", "preserve-replacement"])
def test_cancellation_after_installation_cleans_only_owned_artifact(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, replacement: bool,
) -> None:
    source, output = _files(tmp_path)
    neighbor = tmp_path / "unrelated.json"
    neighbor.write_bytes(COMPETITOR)
    link = path_policy.os.link
    fsync = path_policy.os.fsync
    installed = [False]
    triggered: list[bool] = []

    def linked(src: Any, dst: Any, **kwargs: Any) -> Any:
        result = link(src, dst, **kwargs)
        if dst == output.name:
            installed[0] = True
        return result

    def interrupted(fd: int) -> None:
        fsync(fd)
        if installed[0] and not triggered:
            triggered.append(True)
            if replacement:
                output.unlink()
                output.write_bytes(COMPETITOR)
            raise KeyboardInterrupt(MARKER)

    monkeypatch.setattr(path_policy.os, "link", linked)
    monkeypatch.setattr(path_policy.os, "fsync", interrupted)
    error = _reject(source, output)
    assert error.code in {"cancelled", "invalid_path"}
    assert triggered == [True] and neighbor.read_bytes() == COMPETITOR
    assert output.read_bytes() == COMPETITOR if replacement else not output.exists()
    assert set(tmp_path.iterdir()) == {source, neighbor} | ({output} if replacement else set())


@pytest.mark.parametrize("mutation", ["content", "mode", "replacement"])
def test_capture_refuses_changed_descriptor_or_named_input(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mutation: str,
) -> None:
    source, output = _files(tmp_path)
    changed: list[str] = []

    def mutate(handle: BinaryIO, size: int, value: bytes) -> None:
        if value or changed:
            return
        changed.append(mutation)
        if mutation == "content":
            original = source.stat()
            source.write_bytes(source.read_bytes() + b" ")
            os.utime(source, ns=(original.st_atime_ns, original.st_mtime_ns + 1))
        elif mutation == "mode":
            source.chmod(0o400)
        else:
            captured = source.read_bytes()
            source.rename(tmp_path / "old-input.json")
            source.write_bytes(captured)

    _hook_reads(monkeypatch, mutate)
    _reject(source, output)
    assert changed == [mutation] and not output.exists()


@pytest.mark.parametrize("limit", ["TEST_DATA_AGENT_MAX_INPUT_FILE_BYTES", "TEST_DATA_AGENT_MAX_TOTAL_INPUT_BYTES"])
def test_exact_inherited_byte_cap_and_one_byte_over(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, limit: str,
) -> None:
    source, output = _files(tmp_path)
    payload = source.read_bytes() + b" " * 9000
    source.write_bytes(payload)
    monkeypatch.setenv(limit, str(len(payload)))
    reads: list[tuple[int, int]] = []
    _hook_reads(monkeypatch, lambda handle, size, value: reads.append((size, len(value))))
    _import(source, output)
    assert reads and reads[-1] == (1, 0)
    assert max(size for size, _ in reads) <= 4096
    output.unlink()
    reads.clear()
    monkeypatch.setenv(limit, str(len(payload) - 1))
    _reject(source, output)
    assert not reads and not output.exists()


def test_fixed_byte_cap_is_not_raised_by_administrator_limits(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    source, output = _files(tmp_path)
    source.write_bytes(source.read_bytes() + b" " * 262_144)
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_INPUT_FILE_BYTES", "999999")
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_TOTAL_INPUT_BYTES", "999999")

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        pytest.fail("oversize input reached JSON mapping")

    monkeypatch.setattr(workflow, "_import_json_schema", forbidden)
    _reject(source, output)
    assert not output.exists()


def test_growing_input_reads_only_remaining_cap_plus_one_before_rejection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> None:
    source, output = _files(tmp_path)
    cap = len(source.read_bytes()) + 10
    monkeypatch.setenv("TEST_DATA_AGENT_MAX_INPUT_FILE_BYTES", str(cap))
    reads: list[tuple[int, int]] = []

    def growing(handle: BinaryIO, size: int, value: bytes) -> None:
        reads.append((size, len(value)))
        if len(reads) == 1:
            with source.open("ab") as writer:
                writer.write(b" " * 100)

    def forbidden(*args: Any, **kwargs: Any) -> Any:
        pytest.fail("over-cap capture reached mapping")

    _hook_reads(monkeypatch, growing)
    monkeypatch.setattr(workflow, "_import_json_schema", forbidden)
    _reject(source, output)
    assert reads[0][0] == cap + 1 and reads[-1] == (11, 11)
    assert sum(length for _, length in reads) == cap + 1
    assert not output.exists()


@pytest.mark.parametrize("limit,value", [
    ("TEST_DATA_AGENT_MAX_INPUT_CELL_CHARS", "3"),
    ("TEST_DATA_AGENT_MAX_INPUT_COLUMNS", "2"),
    ("TEST_DATA_AGENT_MAX_INPUT_CELLS", "1"),
    ("TEST_DATA_AGENT_MAX_JSON_DEPTH", "2"),
    ("TEST_DATA_AGENT_MAX_GENERATION_COUNT", "23"),
    ("TEST_DATA_AGENT_MAX_OUTPUT_BYTES", "32"),
])
def test_inherited_scalar_and_output_limits_still_refuse_before_publication(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, limit: str, value: str,
) -> None:
    source, output = _files(tmp_path)
    original = source.read_bytes()
    monkeypatch.setenv(limit, value)
    _reject(source, output)
    assert source.read_bytes() == original and not output.exists()
    assert set(tmp_path.iterdir()) == {source}


@pytest.mark.parametrize("kind,expected", [
    ("read", 74), ("unexpected", 70), ("adapter", 70), ("cancelled", 130),
])
@pytest.mark.parametrize("flags", [[], ["--json"], ["--debug"], ["--json", "--debug"]])
def test_cli_error_boundary_sanitizes_operating_system_internal_and_cancellation_errors(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
    kind: str, expected: int, flags: list[str],
) -> None:
    source, output = _files(tmp_path)

    def failed(*args: Any, **kwargs: Any) -> Any:
        error = {"read": OSError, "unexpected": RuntimeError,
                 "adapter": RuntimeError, "cancelled": KeyboardInterrupt}[kind]
        raise error(MARKER + str(source))

    method = {"read": "open_regular_file", "adapter": "import_json_schema_file"}.get(kind, "_import_json_schema")
    monkeypatch.setattr(workflow, method, failed)
    assert main(_args(source, output, *flags)) == expected
    captured = capsys.readouterr()
    assert MARKER not in captured.out + captured.err
    assert str(tmp_path) not in captured.out + captured.err
    assert "Traceback" not in captured.out + captured.err
    assert not output.exists()
    if "--json" in flags:
        status = json.loads(captured.out or captured.err)
        assert status["ok"] is False and status["schema_version"] == "1.0"
        assert status["error"]["exit_code"] == expected
        assert status["error"]["code"] == {
            "read": "io_failure", "unexpected": "internal_error",
            "adapter": "internal_error", "cancelled": "cancelled",
        }[kind]


@pytest.mark.parametrize("phase", ["fsync", "read", "missing"])
@pytest.mark.parametrize("flags", [[], ["--json"], ["--debug"], ["--json", "--debug"]])
def test_real_secure_helpers_keep_io_and_missing_input_classification_private(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
    phase: str, flags: list[str],
) -> None:
    source, output = _files(tmp_path)
    original = source.read_bytes(), path_policy.path_identity(source)
    failures: list[str] = []
    if phase == "fsync":
        def no_space(fd: int) -> None:
            failures.append(phase)
            raise OSError(errno.ENOSPC, MARKER + str(output))

        monkeypatch.setattr(path_policy.os, "fsync", no_space)
    elif phase == "read":
        def failed_read(handle: BinaryIO, size: int, value: bytes) -> None:
            failures.append(phase)
            raise OSError(errno.EIO, MARKER + str(source))

        # Raise inside the real secure open context, where the path helper
        # wraps its yielded body's OSError as ValueError with an OSError cause.
        _hook_reads(monkeypatch, failed_read)
    else:
        source.unlink()
    expected_exit = 2 if phase == "missing" else 74
    assert main(_args(source, output, *flags)) == expected_exit
    captured = capsys.readouterr()
    assert not any(token in captured.out + captured.err
                   for token in (MARKER, str(tmp_path), "Traceback", "ENOSPC", "EIO"))
    assert not output.exists()
    if phase == "missing":
        assert not source.exists() and not list(tmp_path.iterdir())
    else:
        assert failures == [phase]
        assert (source.read_bytes(), path_policy.path_identity(source)) == original
        assert set(tmp_path.iterdir()) == {source}
    if "--json" in flags:
        status = json.loads(captured.out or captured.err)
        assert status["schema_version"] == "1.0" and status["ok"] is False
        assert status["error"]["exit_code"] == expected_exit
        assert status["error"]["code"] == ("input_not_found" if phase == "missing" else "io_failure")


@pytest.mark.parametrize("number,expected_exit,expected_code", [
    (errno.ELOOP, 2, "invalid_path"),
    (errno.EIO, 70, "internal_error"),
    (None, 70, "internal_error"),
])
def test_python311_resolution_context_is_narrowly_classified_without_disclosure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str],
    number: int | None, expected_exit: int, expected_code: str,
) -> None:
    source, output = _files(tmp_path)
    original = source.read_bytes(), path_policy.path_identity(source)

    def failed_resolution(*args: Any, **kwargs: Any) -> None:
        if number is not None:
            try:
                raise OSError(number, MARKER + str(source))
            except OSError:
                raise RuntimeError(MARKER)
        raise RuntimeError(MARKER)

    monkeypatch.setattr(workflow, "ensure_paths_distinct", failed_resolution)
    error = _reject(source, output)
    assert error.code == expected_code
    assert error.__cause__ is None and error.__context__ is None
    assert main(_args(source, output, "--json", "--debug")) == expected_exit
    captured = capsys.readouterr()
    assert not any(token in captured.out + captured.err
                   for token in (MARKER, str(tmp_path), "Traceback", "OSError", "RuntimeError"))
    status = json.loads(captured.out or captured.err)
    assert status["ok"] is False and status["error"]["code"] == expected_code
    assert status["error"]["exit_code"] == expected_exit
    assert (source.read_bytes(), path_policy.path_identity(source)) == original
    assert set(tmp_path.iterdir()) == {source}
