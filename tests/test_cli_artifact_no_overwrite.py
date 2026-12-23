"""Local single-file CLI writers retain the operator's overwrite permission."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from test_data_agent import cli_commands
from test_data_agent.cli import main
from test_data_agent.core.dataset import DatasetProfile, DatasetSpec
from test_data_agent.io import commands, path_policy
from test_data_agent.postgres_config import PostgresConfig
from test_data_agent.trino_config import TrinoConfig


_ROUTES = [
    "infer-json", "infer-yaml", "infer-yml", "profile-csv", "profile-example",
    "profile-csv-folder", "profile-postgres", "query-postgres", "query-trino",
    "discover-relationships", "export-postgres-sql",
]
_COMPETITOR = b"Independent fictional competing artifact\n"


@dataclass(frozen=True)
class _Invocation:
    arguments: list[str]
    output: Path
    original_entries: frozenset[Path]
    inputs: dict[Path, tuple[bytes, tuple[int, int]]]


@pytest.fixture(params=_ROUTES)
def invocation(
    request: pytest.FixtureRequest, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
) -> _Invocation:
    route = str(request.param)
    folder = tmp_path / "source-folder"
    folder.mkdir()
    csv = folder / "widgets.csv"
    csv.write_text("quantity\n4\n5\n6\n", encoding="utf-8")
    profile = DatasetProfile.model_validate({
        "source_type": "csv",
        "entities": [{
            "name": "widgets", "row_count": 3,
            "fields": [{"name": "quantity", "data_type": "integer", "null_ratio": 0}],
        }],
    })
    source_profile = tmp_path / "safe-profile.json"
    source_profile.write_text(profile.model_dump_json(), encoding="utf-8")
    source_spec = tmp_path / "source-spec.json"
    spec = DatasetSpec.model_validate({
        "entities": [{
            "name": "widgets", "row_count": 3,
            "fields": [{"name": "quantity", "data_type": "integer"}],
        }],
        "generation_settings": {"seed": 12},
    })
    source_spec.write_text(spec.model_dump_json(), encoding="utf-8")
    query = tmp_path / "fictional-query.sql"
    query.write_text("SELECT quantity FROM widgets", encoding="utf-8")

    suffix = "." + route.removeprefix("infer-") if route.startswith("infer-") else (
        ".sql" if route == "export-postgres-sql" else ".json"
    )
    output = tmp_path / ("destination" + suffix)
    if route.startswith("infer-"):
        arguments = ["infer-spec", str(source_profile)]
    elif route == "discover-relationships":
        arguments = [route, str(source_profile)]
    elif route == "export-postgres-sql":
        arguments = [route, str(source_spec)]
    elif route == "profile-csv":
        arguments = [route, str(csv)]
    elif route in {"profile-example", "profile-csv-folder"}:
        arguments = [route, str(folder), "--cache-dir", str(tmp_path / "unused-cache"), "--no-cache"]
    elif route == "profile-postgres":
        arguments = [route]
    else:
        arguments = [
            "profile-query", str(query), "--adapter", route.removeprefix("query-"),
            "--source-id", "fictional", "--entity", "widgets",
        ]

    if route in {"profile-postgres", "query-postgres", "query-trino"}:
        # The command and writer are real. Only external configuration,
        # optional-driver resolution and database acquisition are replaced.
        driver = ModuleType("fictional_driver")

        def refuse_connection(*args: Any, **kwargs: Any) -> None:
            pytest.fail("the filesystem regression must never connect to a database")

        driver.connect = refuse_connection  # type: ignore[attr-defined]

        class Dependencies:
            def require_module(self, *args: Any, **kwargs: Any) -> ModuleType:
                return driver

        monkeypatch.setattr(cli_commands, "DEFAULT_CLI_DEPENDENCY_RESOLVER", Dependencies())
        postgres = PostgresConfig(
            source_id="fictional", host="fictional.invalid", port=5432,
            database="fictional", user="fictional", allowed_schemas=frozenset({"public"}),
            allowed_tables=frozenset({"public.widgets"}),
            allowed_columns=frozenset({"public.widgets.quantity"}),
        )
        trino = TrinoConfig(
            host="fictional.invalid", port=443, user="fictional", http_scheme="https",
            allowed_catalogs=frozenset({"fictional"}),
            allowed_schemas=frozenset({"fictional.public"}),
            allowed_table_columns=frozenset({"fictional.public.widgets.quantity"}),
        )
        monkeypatch.setattr(commands.PostgresConfig, "from_env", lambda: postgres)
        monkeypatch.setattr(commands.TrinoConfig, "from_env", lambda: trino)

        def aggregate_profile(*args: Any, **kwargs: Any) -> DatasetProfile:
            assert kwargs.get("driver", driver) is driver
            # Only schema and aggregate metadata; no source rows or backend text.
            return profile.model_copy(update={
                "source_type": {
                    "query-trino": "trino_query", "query-postgres": "postgres_query",
                    "profile-postgres": "postgres",
                }[route],
                "has_unmodeled_expressions": False,
            }, deep=True)

        monkeypatch.setattr(commands, "dataset_profile_from_postgres", aggregate_profile)
        monkeypatch.setattr(commands, "profile_postgres_query_source", aggregate_profile)
        monkeypatch.setattr(commands, "profile_trino_query_source", aggregate_profile)

    entries = frozenset(tmp_path.rglob("*"))
    inputs = {
        path: (path.read_bytes(), (path.stat().st_dev, path.stat().st_ino))
        for path in entries if path.is_file()
    }
    return _Invocation(arguments + ["--output", str(output), "--json"], output, entries, inputs)


def _assert_input_and_cleanup(invocation: _Invocation, tmp_path: Path) -> None:
    for path, (payload, identity) in invocation.inputs.items():
        assert path.read_bytes() == payload
        current = path.stat()
        assert (current.st_dev, current.st_ino) == identity
    assert frozenset(tmp_path.rglob("*")) == invocation.original_entries | {invocation.output}


def test_cli_single_file_artifact_writes_an_absent_destination(
    invocation: _Invocation, tmp_path: Path, capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(invocation.arguments) == 0
    captured = capsys.readouterr()
    assert captured.err == ""
    status = json.loads(captured.out)
    assert status["ok"] is True
    assert invocation.output.is_file()
    assert invocation.output.read_bytes()
    assert invocation.output.read_text() not in captured.out
    _assert_input_and_cleanup(invocation, tmp_path)


@pytest.mark.parametrize("overwrite", [False, True], ids=["no-overwrite", "overwrite"])
@pytest.mark.parametrize("race_at", ["preflight", "installation"])
def test_cli_single_file_artifact_preserves_overwrite_permission(
    invocation: _Invocation, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str], overwrite: bool, race_at: str,
) -> None:
    # An on-time real CLI run gives the expected byte contract for this source
    # and format; the competing writer must never change successful content.
    assert main(invocation.arguments) == 0
    capsys.readouterr()
    expected = invocation.output.read_bytes()
    invocation.output.unlink()
    output = invocation.output
    parent = tmp_path.stat()
    parent_identity = (parent.st_dev, parent.st_ino)
    competing_identity: tuple[int, int] | None = None
    injections: list[str] = []
    preflight = commands.ensure_file_output_available
    replace = path_policy.os.replace
    link = path_policy.os.link

    def create_competitor(phase: str) -> None:
        nonlocal competing_identity
        if race_at != phase:
            return
        with output.open("xb") as handle:
            handle.write(_COMPETITOR)
        current = output.stat()
        competing_identity = (current.st_dev, current.st_ino)
        injections.append(phase)

    def inspect(path: Path, *, overwrite: bool = False) -> None:
        preflight(path, overwrite=overwrite)
        if path == output:
            create_competitor("preflight")

    def is_install(source: Any, destination: Any, kwargs: dict[str, Any]) -> bool:
        source_name = Path(os.fsdecode(source)).name
        if (Path(os.fsdecode(destination)).name != output.name
                or not source_name.startswith(f".{output.name}.")
                or not source_name.endswith(".tmp")):
            return False
        descriptor = kwargs.get("dst_dir_fd")
        if descriptor is None:
            return False
        current = os.fstat(descriptor)
        return (current.st_dev, current.st_ino) == parent_identity

    def install_by_replace(source: Any, destination: Any, **kwargs: Any) -> None:
        if is_install(source, destination, kwargs):
            create_competitor("installation")
        replace(source, destination, **kwargs)

    def install_by_link(source: Any, destination: Any, **kwargs: Any) -> None:
        if is_install(source, destination, kwargs):
            create_competitor("installation")
        link(source, destination, **kwargs)

    monkeypatch.setattr(commands, "ensure_file_output_available", inspect)
    # Both primitives stay real: no-overwrite uses link, overwrite uses replace.
    # The .tmp filter excludes rollback links and other filesystem operations.
    monkeypatch.setattr(path_policy.os, "replace", install_by_replace)
    monkeypatch.setattr(path_policy.os, "link", install_by_link)
    code = main(invocation.arguments + (["--overwrite"] if overwrite else []))
    captured = capsys.readouterr()
    assert injections == [race_at]
    assert competing_identity is not None
    assert code == (0 if overwrite else 2)
    assert captured.err == ""
    raw_output = captured.out + captured.err
    assert _COMPETITOR.decode().strip() not in raw_output
    assert expected.decode() not in raw_output
    assert all(payload.decode() not in raw_output for payload, _ in invocation.inputs.values())
    status = json.loads(captured.out)
    if overwrite:
        assert status["ok"] is True
        assert output.read_bytes() == expected
    else:
        assert status["ok"] is False
        assert status["error"]["code"] == "invalid_input"
        assert status["error"]["message"] == "unsafe filesystem path"
        assert str(tmp_path) not in raw_output and output.name not in raw_output
        assert output.read_bytes() == _COMPETITOR
        current = output.stat()
        assert (current.st_dev, current.st_ino) == competing_identity
    _assert_input_and_cleanup(invocation, tmp_path)
