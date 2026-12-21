"""Exercise the local Parquet profile deadline through CLI publication."""

from __future__ import annotations

import json
import os
import stat
from pathlib import Path
from typing import Any

import pytest

from test_data_agent import safety
from test_data_agent.adapters import parquet_dataset
from test_data_agent.cli import main
from test_data_agent.core.dataset import DatasetProfile
from test_data_agent.io import artifacts, path_policy
from test_data_agent.profiling.budget import LocalProfileBudget, LocalProfileLimits

pa = pytest.importorskip("pyarrow")
pq = pytest.importorskip("pyarrow.parquet")

_FIELDS = ("parcel_quantity", "parcel_width", "parcel_status")
_TABLE = "fictional_inventory"
_MARKER = "fictional cobalt parcel"
_PREVIOUS = b'{"previous":true}'


@pytest.fixture
def parquet_source(tmp_path: Path) -> tuple[Path, bytes]:
    source = tmp_path / "fictional-input.parquet"
    pq.write_table(pa.table({
        _FIELDS[0]: [1, 2],
        _FIELDS[1]: [None, 4],
        _FIELDS[2]: [_MARKER, None],
    }), source, row_group_size=1)
    return source, source.read_bytes()


@pytest.fixture
def clock(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    now = [0.0]
    original_init = LocalProfileBudget.__init__

    def initialize(self: LocalProfileBudget, limits: LocalProfileLimits | None = None) -> None:
        original_init(self, limits or LocalProfileLimits(max_seconds=1.0), clock=lambda: now[0])

    monkeypatch.setattr(LocalProfileBudget, "__init__", initialize)
    return now


def _arguments(source: Path, output: Path, *, overwrite: bool = False) -> list[str]:
    return [
        "profile-parquet", str(source), "--output", str(output), "--table", _TABLE,
        *(["--overwrite"] if overwrite else []),
    ]


def _assert_deadline_error(
    capsys: pytest.CaptureFixture[str], source: Path, output: Path,
) -> None:
    captured = capsys.readouterr()
    error = json.loads(captured.out)["error"]
    assert error["code"] == "invalid_input"
    assert "local profile deadline_seconds budget exceeded" in error["message"]
    for private in (str(source), str(output), source.name, output.name, _TABLE, *_FIELDS, _MARKER):
        assert private not in captured.out + captured.err


@pytest.mark.parametrize(("expire_at", "expected"), [
    ("adapter return", ["adapter return"]),
    ("first field", ["adapter return", "first field"]),
    ("serialization", ["adapter return", "first field", "later field", "later field", "serialization"]),
])
def test_expiry_stops_before_the_next_finalization_phase(
    parquet_source: tuple[Path, bytes], clock: list[float], monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str], expire_at: str, expected: list[str],
) -> None:
    source, original = parquet_source
    output = source.with_name("fictional-profile.json")
    visited: list[str] = []
    adapt = parquet_dataset.parquet_file_to_dataset_profile
    is_sensitive = safety.is_sensitive_field
    dump_json = DatasetProfile.model_dump_json
    write_bounded_text = artifacts.write_bounded_text

    def visit(phase: str) -> None:
        visited.append(phase)
        if phase == expire_at:
            clock[0] = 1.25

    def profile(*args: Any, **kwargs: Any) -> DatasetProfile:
        # A fresh timer started here or after the adapter would still have time left.
        clock[0] = 0.75
        result = adapt(*args, **kwargs)
        visit("adapter return")
        return result

    def classify(name: str, semantic_type: str | None = None) -> bool:
        result = is_sensitive(name, semantic_type)
        visit("first field" if name == _FIELDS[0] else "later field")
        return result

    def serialize(self: DatasetProfile, *args: Any, **kwargs: Any) -> str:
        result = dump_json(self, *args, **kwargs)
        visit("serialization")
        return result

    def publish(*args: Any, **kwargs: Any) -> None:
        visit("bounded writer")
        write_bounded_text(*args, **kwargs)

    monkeypatch.setattr(parquet_dataset, "parquet_file_to_dataset_profile", profile)
    monkeypatch.setattr(safety, "is_sensitive_field", classify)
    monkeypatch.setattr(DatasetProfile, "model_dump_json", serialize)
    monkeypatch.setattr(artifacts, "write_bounded_text", publish)

    assert main(["--json", *_arguments(source, output)]) == 2
    _assert_deadline_error(capsys, source, output)
    assert clock[0] == 1.25
    assert visited == expected
    assert set(source.parent.iterdir()) == {source}
    assert source.read_bytes() == original


@pytest.mark.parametrize("directory_sync", [False, True], ids=["file-sync", "directory-sync"])
@pytest.mark.parametrize("overwrite", [False, True], ids=["new", "overwrite"])
def test_sync_expiry_preserves_destination_and_cleans_up(
    parquet_source: tuple[Path, bytes], clock: list[float], monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str], directory_sync: bool, overwrite: bool,
) -> None:
    source, original = parquet_source
    output = source.with_name("fictional-profile.json")
    if overwrite:
        output.write_bytes(_PREVIOUS)
    fsync = path_policy.os.fsync

    def expire(descriptor: int) -> None:
        fsync(descriptor)
        if not clock[0] and stat.S_ISDIR(os.fstat(descriptor).st_mode) == directory_sync:
            if directory_sync:
                # The profile is already installed. Exercise rollback, not only staging cleanup.
                assert json.loads(output.read_bytes())["source_type"] == "parquet"
            elif overwrite:
                assert output.read_bytes() == _PREVIOUS
            else:
                assert not output.exists()
            clock[0] = 2.0

    monkeypatch.setattr(path_policy.os, "fsync", expire)

    assert main(["--json", *_arguments(source, output, overwrite=overwrite)]) == 2
    _assert_deadline_error(capsys, source, output)
    assert clock[0] == 2.0
    assert set(source.parent.iterdir()) == ({source, output} if overwrite else {source})
    if overwrite:
        assert output.read_bytes() == _PREVIOUS
    assert source.read_bytes() == original


def test_destination_created_after_preflight_requires_overwrite(
    parquet_source: tuple[Path, bytes], monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    source, original = parquet_source
    output = source.with_name("fictional-profile.json")
    dump_json = DatasetProfile.model_dump_json

    def serialize(self: DatasetProfile, *args: Any, **kwargs: Any) -> str:
        result = dump_json(self, *args, **kwargs)
        with output.open("xb") as competing_file:
            competing_file.write(_PREVIOUS)
        return result

    monkeypatch.setattr(DatasetProfile, "model_dump_json", serialize)

    assert main(["--json", *_arguments(source, output)]) != 0
    assert "error" in json.loads(capsys.readouterr().out)
    assert output.read_bytes() == _PREVIOUS
    assert set(source.parent.iterdir()) == {source, output}
    assert source.read_bytes() == original


def test_timely_profile_keeps_bytes_and_status_without_reading_output(
    parquet_source: tuple[Path, bytes], monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    source, original = parquet_source
    output = source.with_name("fictional-profile.json")
    output.write_bytes(_PREVIOUS)
    expected = parquet_dataset.parquet_file_to_dataset_profile(
        source, table_name=_TABLE,
    ).model_dump_json(indent=2).encode()
    read_text = Path.read_text
    rereads: list[Path] = []

    def track_read(self: Path, *args: Any, **kwargs: Any) -> str:
        if self == output:
            rereads.append(self)
        return read_text(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", track_read)

    assert main(_arguments(source, output, overwrite=True)) == 0
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err == f"Wrote safe parquet profile: {output} (1 entities)\n"
    assert rereads == []
    saved = output.read_bytes()
    assert saved == expected
    assert _MARKER.encode() not in saved
    assert set(source.parent.iterdir()) == {source, output}
    assert source.read_bytes() == original
