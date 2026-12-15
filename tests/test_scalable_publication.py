"""Fictional failures at the scalable bundle publication boundary."""

from __future__ import annotations

import errno
import os
import stat
from collections.abc import Callable
from pathlib import Path

import pytest

from test_data_agent.core.dataset import DatasetSpec
from test_data_agent.core.generation_progress import GenerationProgress
from test_data_agent.io.workflows import generate_dataset_bundle


@pytest.fixture(params=["scalable-v1", "scalable-relational-v1"])
def publication_spec(request: pytest.FixtureRequest) -> DatasetSpec:
    return DatasetSpec.model_validate({
        "entities": [{
            "name": "widgets", "row_count": 3, "primary_key": "widget_id",
            "fields": [{"name": "widget_id", "data_type": "integer", "is_identifier": True}],
        }],
        "generation_settings": {
            "seed": 12, "output_format": "json",
            "execution_policy": {
                "engine": request.param, "workers": 1, "batch_size": 2,
                # The full coverage process retains earlier tests' RSS high-water.
                # Match the linked-engine fixture; these cases generate only 3 rows.
                "max_memory_bytes": 4 * 1024**3,
            },
        },
    })


def _fail_publication_fsync(
    monkeypatch: pytest.MonkeyPatch,
    parent: Path,
    before_failure: Callable[[], None] | None = None,
) -> OSError:
    from test_data_agent.io import path_policy

    expected = parent.stat()
    original_fsync = os.fsync
    failure = OSError(errno.EIO, "fictional publication fsync failure")

    def fail_parent_fsync(descriptor: int) -> None:
        current = os.fstat(descriptor)
        if stat.S_ISDIR(current.st_mode) and (
            current.st_dev, current.st_ino
        ) == (expected.st_dev, expected.st_ino):
            if before_failure is not None:
                before_failure()
            raise failure
        original_fsync(descriptor)

    monkeypatch.setattr(path_policy.os, "fsync", fail_parent_fsync)
    return failure


@pytest.mark.parametrize("fmt", ["csv", "json", "parquet"])
def test_failed_scalable_publication_removes_owned_output_and_allows_retry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, publication_spec: DatasetSpec, fmt: str,
) -> None:
    publication_spec.generation_settings.output_format = fmt
    output = tmp_path / "out"
    with monkeypatch.context() as fault:
        failure = _fail_publication_fsync(fault, tmp_path)
        with pytest.raises(ValueError, match="unsafe filesystem path") as raised:
            generate_dataset_bundle(publication_spec, output_folder=output)
        assert raised.value.__cause__ is failure

    assert not list(tmp_path.iterdir())
    result = generate_dataset_bundle(publication_spec, output_folder=output)
    assert result.validation.valid
    assert result.row_counts == {"widgets": 3}
    assert (output / "generation_manifest.json").is_file()
    assert list(tmp_path.iterdir()) == [output]


@pytest.mark.parametrize("replacement", ["directory", "symlink"])
def test_failed_scalable_publication_preserves_unrelated_destination(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, publication_spec: DatasetSpec, replacement: str,
) -> None:
    output = tmp_path / "out"
    moved = tmp_path / "moved-owned-output"
    foreign = tmp_path / "foreign"
    foreign.mkdir()
    (foreign / "keep").write_bytes(b"fictional unrelated content")

    def replace_destination() -> None:
        output.rename(moved)
        if replacement == "symlink":
            output.symlink_to(foreign, target_is_directory=True)
        else:
            output.mkdir()
            (output / "keep").write_bytes(b"fictional replacement content")

    _fail_publication_fsync(monkeypatch, tmp_path, replace_destination)
    with pytest.raises(ValueError, match="unsafe filesystem path"):
        generate_dataset_bundle(publication_spec, output_folder=output)

    assert (foreign / "keep").read_bytes() == b"fictional unrelated content"
    assert (moved / "generation_manifest.json").is_file()
    assert output.is_symlink() == (replacement == "symlink")
    expected = b"fictional unrelated content" if replacement == "symlink" else b"fictional replacement content"
    assert (output / "keep").read_bytes() == expected
    assert {path.name for path in tmp_path.iterdir()} == {"out", "foreign", "moved-owned-output"}


def test_failed_scalable_overwrite_restores_existing_output(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, publication_spec: DatasetSpec,
) -> None:
    output = tmp_path / "out"
    output.mkdir()
    (output / "keep").write_bytes(b"fictional previous output")
    _fail_publication_fsync(monkeypatch, tmp_path)
    with pytest.raises(ValueError, match="unsafe filesystem path"):
        generate_dataset_bundle(publication_spec, output_folder=output, overwrite=True)

    assert list(output.iterdir()) == [output / "keep"]
    assert (output / "keep").read_bytes() == b"fictional previous output"
    assert list(tmp_path.iterdir()) == [output]


@pytest.mark.parametrize("overwrite", [False, True])
def test_completed_notification_failure_keeps_committed_scalable_output(
    tmp_path: Path, publication_spec: DatasetSpec, overwrite: bool,
) -> None:
    output = tmp_path / "out"
    if overwrite:
        output.mkdir()
        (output / "keep").write_bytes(b"fictional previous output")

    def fail_completed(progress: GenerationProgress) -> None:
        if progress.phase == "completed":
            assert (output / "generation_manifest.json").is_file()
            raise RuntimeError("fictional completed notification failure")

    with pytest.raises(RuntimeError, match="fictional completed notification failure"):
        generate_dataset_bundle(publication_spec, output_folder=output, overwrite=overwrite, progress=fail_completed)

    assert (output / "generation_manifest.json").is_file()
    assert not (output / "keep").exists()
    assert list(tmp_path.iterdir()) == [output]
