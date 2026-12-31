"""Frozen-C751 characterization of full-version guards on genuine stat records.

Private helper-call/attribute traces for malformed or mutable stat substitutes
are outside this contract. Filesystem operations, supported faults and cleanup
remain observable and are compared using bounded fictional temporary files.
"""

import errno
import hashlib
import os
import stat
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from test_data_agent.io import path_policy


# Literal C751 sources, including the writer decorator, with a separate helper.
# Runtime tests never invoke git or bind the oracle to the new _file_version.
_C751_FILE_VERSION_SOURCE = """def _file_version(value: os.stat_result) -> tuple[PathIdentity, int, int]:
    return _identity(value), value.st_ctime_ns, value.st_size
"""

_C751_WRITER_SOURCE = """@contextmanager
def atomic_binary_writer(
    path: Path, *, check_publication: Callable[[], None] | None = None, overwrite: bool = True,
) -> Iterator[BinaryIO]:
    with _parent_descriptor(path, create=True) as (parent, name):
        original = _stat_at(parent, name)
        if not overwrite and original is not None:
            raise FileExistsError("output path already exists")
        if original is not None and not stat.S_ISREG(original.st_mode):
            raise ValueError("output path must be a regular file")
        temporary_name = f".{name}.{secrets.token_hex(8)}.tmp"
        descriptor = os.open(
            temporary_name,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600,
            dir_fd=parent,
        )
        staged_identity = None
        handle: BinaryIO | None = None
        try:
            staged_identity = _identity(os.fstat(descriptor))
            # Retain the descriptor after closing the buffered handle to pin its inode.
            handle = os.fdopen(descriptor, "wb", closefd=False)
            yield handle
            handle.flush()
            os.fsync(handle.fileno())
            staged = _file_content_version(os.fstat(handle.fileno()))
            handle.close()
            current = _stat_at(parent, name)
            if original is None:
                changed = current is not None
            else:
                changed = current is None or _file_version(current) != _file_version(original)
            if changed:
                raise ValueError("output path changed during publication")
            backup_name = None
            backup_created = False
            retain_backup = False
            published = False
            replacement = None
            try:
                if check_publication is not None:
                    check_publication()
                    if original is not None:
                        backup_name = f".{name}.{secrets.token_hex(8)}.rollback"
                        os.link(name, backup_name, src_dir_fd=parent, dst_dir_fd=parent, follow_symlinks=False)
                        backup_created = True
                        backup = _stat_at(parent, backup_name)
                        # Creating our hard link changes ctime; retain identity/content checks.
                        if backup is None or _file_content_version(backup) != _file_content_version(original):
                            raise ValueError("output path changed during publication")
                if check_publication is not None:
                    current = _stat_at(parent, name)
                    expected = _stat_at(parent, backup_name) if backup_created and backup_name is not None else original
                    if ((expected is None and current is not None)
                            or (expected is not None and (current is None or _file_version(current) != _file_version(expected)))):
                        raise ValueError("output path changed during publication")
                temporary = _stat_at(parent, temporary_name)
                if temporary is None or _file_content_version(temporary) != staged:
                    raise ValueError("staging path changed during publication")
                if overwrite:
                    os.replace(temporary_name, name, src_dir_fd=parent, dst_dir_fd=parent)
                else:
                    # Publish atomically only if the destination is still absent.
                    os.link(temporary_name, name, src_dir_fd=parent, dst_dir_fd=parent, follow_symlinks=False)
                published = True
                replacement = _stat_at(parent, name)
                if replacement is None or _file_content_version(replacement) != staged:
                    raise ValueError("output path changed during publication")
                os.fsync(parent)
                if check_publication is not None:
                    check_publication()
                current = _stat_at(parent, name)
                if current is None or _file_version(current) != _file_version(replacement):
                    raise ValueError("output path changed during publication")
            except BaseException:
                if published and check_publication is not None:
                    retain_backup = backup_created
                    current = _stat_at(parent, name)
                    if (replacement is None or _file_content_version(replacement) != staged
                            or current is None or _file_version(current) != _file_version(replacement)):
                        raise ValueError("output path changed during rollback") from None
                    if backup_name is None:
                        os.unlink(name, dir_fd=parent)
                    else:
                        os.replace(backup_name, name, src_dir_fd=parent, dst_dir_fd=parent)
                    retain_backup = False
                    os.fsync(parent)
                raise
            finally:
                if backup_name is not None and backup_created and not retain_backup:
                    try:
                        os.unlink(backup_name, dir_fd=parent)
                    except FileNotFoundError:
                        pass
        finally:
            try:
                if handle is not None and not handle.closed:
                    handle.close()
            finally:
                try:
                    # A failed identity capture cannot authorize pathname cleanup.
                    temporary = _stat_at(parent, temporary_name) if staged_identity is not None else None
                    if temporary is not None:
                        if _identity(temporary) != staged_identity:
                            raise ValueError("staging path changed during cleanup")
                        try:
                            os.unlink(temporary_name, dir_fd=parent)
                        except FileNotFoundError:
                            pass
                finally:
                    os.close(descriptor)
"""

_C751_FILE_VERSION_SHA256 = "2d593c410ebec95541e83646e7fe870767dee2022896dd369b1bbe3c77eba36d"
_C751_WRITER_SHA256 = "0c2a655e8bd704f3f015f8d038dab9fef9e5c31bd38eadf46385ac0b750cdafd"


@dataclass(frozen=True)
class Case:
    label: str
    window: str | None = None
    mutation: str = "none"
    existing: bool = True
    overwrite: bool = True
    checkpoint: bool = True
    failure: str | None = None


_WINDOWS = {
    "before_checkpoint": 2,
    "before_install": 3,
    "after_checkpoint": 5,
    "rollback": 5,
}
_CASES = [
    Case(f"publish-{overwrite}-{existing}-{checkpoint}", existing=existing,
         overwrite=overwrite, checkpoint=checkpoint)
    for overwrite, existing in [(False, False), (True, False), (True, True)]
    for checkpoint in [False, True]
] + [
    Case(f"{window}-{mutation}", window=window, mutation=mutation)
    for window in _WINDOWS
    for mutation in ["missing", "inode", "ctime", "same_size", "directory", "symlink", "access"]
] + [
    Case(f"{window}-created", window=window, mutation="created", existing=False)
    for window in ["before_checkpoint", "before_install"]
] + [
    Case(f"fault-{failure}", failure=failure)
    for failure in ["fstat", "flush", "stage_fsync", "publish_fsync", "link", "replace",
                    "unlink", "callback_first", "callback_late", "rollback_fsync", "rollback_replace"]
] + [
    Case("no-overwrite-existing", overwrite=False),
    Case("no-overwrite-concurrent-install", existing=False, overwrite=False,
         failure="concurrent_link"),
]


def _frozen_namespace() -> dict[str, Any]:
    namespace = dict(vars(path_policy))
    for source in [_C751_FILE_VERSION_SOURCE, _C751_WRITER_SOURCE]:
        exec(compile(source, "<frozen-C751-path-policy>", "exec"), namespace)
    frozen_writer = namespace["atomic_binary_writer"]
    assert frozen_writer.__wrapped__.__globals__["_file_version"] is namespace["_file_version"]
    assert namespace["_file_version"] is not path_policy._file_version
    return namespace


def _exception(error: BaseException | None, seen: set[int] | None = None) -> Any:
    if error is None:
        return None
    seen = set() if seen is None else seen
    if id(error) in seen:
        return "seen"
    seen.add(id(error))
    return (type(error).__name__, error.args, error.__suppress_context__,
            _exception(error.__cause__, seen), _exception(error.__context__, seen))


def _inventory(root: Path) -> tuple[tuple[str, str, bytes | str], ...]:
    result: list[tuple[str, str, bytes | str]] = []
    for path in sorted(root.rglob("*")):
        name = path.relative_to(root).as_posix()
        if path.is_symlink():
            result.append((name, "symlink", os.readlink(path)))
        elif path.is_dir():
            result.append((name, "directory", ""))
        else:
            result.append((name, "file", path.read_bytes()))
    return tuple(result)


def _mutate(output: Path, mutation: str) -> None:
    if mutation == "missing":
        output.unlink()
    elif mutation in {"inode", "directory", "symlink"}:
        output.rename(output.with_name("displaced.bin"))
        if mutation == "inode":
            output.write_bytes(b"competing")
        elif mutation == "directory":
            output.mkdir()
        else:
            output.symlink_to("fictional-target")
    elif mutation == "created":
        output.write_bytes(b"competing")
    elif mutation == "access":
        assert output.read_bytes()
    else:
        before = output.stat()
        # Bounded fixture construction waits for an observed metadata change;
        # no sleep, product retry, fabricated stat or mutable getter is used.
        for _ in range(8):
            if mutation == "ctime":
                os.utime(output, ns=(before.st_atime_ns + 2_000_000_000, before.st_mtime_ns))
            else:
                assert mutation == "same_size"
                output.write_bytes(b"x" * before.st_size)
            after = output.stat()
            if after.st_ctime_ns != before.st_ctime_ns:
                break
        assert (after.st_dev, after.st_ino, after.st_mode, after.st_size) == (
            before.st_dev, before.st_ino, before.st_mode, before.st_size)
        if mutation == "ctime":
            assert after.st_mtime_ns == before.st_mtime_ns
        assert after.st_ctime_ns != before.st_ctime_ns


def _observe(root: Path, case: Case, *, frozen: bool,
             monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    root.mkdir()
    output = root / "result.bin"
    if case.existing:
        output.write_bytes(b"baseline")
    namespace = _frozen_namespace()
    original_stat_at = path_policy._stat_at
    originals = {name: getattr(os, name) for name in
                 ["open", "close", "fstat", "fdopen", "fsync", "link", "replace", "unlink"]}
    events: list[tuple[Any, ...]] = []
    descriptors: dict[int, str] = {}
    opened: set[int] = set()
    open_serial = 0
    calls: dict[str, int] = {}
    muted = False
    output_reads = 0
    checkpoints = 0
    mutation_fired = False
    failure_fired = False

    def label(value: Any) -> Any:
        if isinstance(value, int):
            return descriptors.get(value, f"external-{value}")
        value = os.fspath(value)
        if value in {"before", "after"}:
            return "$ARM"
        return value.replace(str(root), "$ARM")

    def record(*event: Any) -> None:
        if not muted:
            events.append(event)

    def fault(kind: str) -> None:
        nonlocal failure_fired
        if case.failure == kind and not failure_fired:
            failure_fired = True
            raise OSError(f"fictional {kind}")

    def tracked_open(path: Any, flags: int, mode: int = 0o777, *, dir_fd: int | None = None) -> int:
        nonlocal open_serial
        record("open", label(path), flags, mode, label(dir_fd) if dir_fd is not None else None)
        descriptor = originals["open"](path, flags, mode, dir_fd=dir_fd)
        open_serial += 1
        descriptors[descriptor] = f"descriptor-{open_serial}"
        opened.add(descriptor)
        return descriptor

    def tracked_close(descriptor: int) -> None:
        record("close", label(descriptor))
        originals["close"](descriptor)

    def tracked_fstat(descriptor: int) -> os.stat_result:
        record("fstat", label(descriptor))
        fault("fstat")
        return originals["fstat"](descriptor)

    class Handle:
        def __init__(self, handle: Any) -> None:
            self.handle = handle

        @property
        def closed(self) -> bool:
            return self.handle.closed

        def write(self, payload: bytes) -> int:
            record("write", payload)
            return self.handle.write(payload)

        def flush(self) -> None:
            record("flush")
            fault("flush")
            self.handle.flush()

        def fileno(self) -> int:
            return self.handle.fileno()

        def close(self) -> None:
            record("handle_close")
            self.handle.close()

    def tracked_fdopen(descriptor: int, *args: Any, **kwargs: Any) -> Handle:
        record("fdopen", label(descriptor), args, tuple(sorted(kwargs.items())))
        return Handle(originals["fdopen"](descriptor, *args, **kwargs))

    def tracked_fsync(descriptor: int) -> None:
        calls["fsync"] = calls.get("fsync", 0) + 1
        record("fsync", label(descriptor))
        fault({1: "stage_fsync", 2: "publish_fsync", 3: "rollback_fsync"}.get(calls["fsync"], "none"))
        originals["fsync"](descriptor)

    def tracked_link(source: Any, destination: Any, **kwargs: Any) -> None:
        nonlocal muted, failure_fired
        record("link", label(source), label(destination),
               tuple(sorted((key, label(value) if key.endswith("dir_fd") else value)
                            for key, value in kwargs.items())))
        fault("link")
        if case.failure == "concurrent_link" and destination == output.name:
            muted = True
            try:
                output.write_bytes(b"competing")
                failure_fired = True
            finally:
                muted = False
        originals["link"](source, destination, **kwargs)

    def tracked_replace(source: Any, destination: Any, **kwargs: Any) -> None:
        calls["replace"] = calls.get("replace", 0) + 1
        record("replace", label(source), label(destination),
               tuple(sorted((key, label(value)) for key, value in kwargs.items())))
        fault("replace" if calls["replace"] == 1 else "rollback_replace")
        originals["replace"](source, destination, **kwargs)

    def tracked_unlink(path: Any, **kwargs: Any) -> None:
        record("unlink", label(path), tuple(sorted((key, label(value)) for key, value in kwargs.items())))
        fault("unlink")
        originals["unlink"](path, **kwargs)

    def observed_stat_at(parent: int, name: str) -> os.stat_result | None:
        nonlocal muted, output_reads, mutation_fired
        if name == output.name:
            output_reads += 1
            if case.window is not None and output_reads == _WINDOWS[case.window]:
                muted = True
                try:
                    _mutate(output, case.mutation)
                    mutation_fired = True
                finally:
                    muted = False
        value = original_stat_at(parent, name)
        record("stat_at", label(parent), name, value is not None,
               stat.S_IFMT(value.st_mode) if value is not None else None)
        return value

    def checkpoint() -> None:
        nonlocal checkpoints
        checkpoints += 1
        record("checkpoint", checkpoints)
        if checkpoints == 1 and case.failure == "callback_first":
            raise TimeoutError("fictional first checkpoint")
        if checkpoints == 2 and (case.window == "rollback" or case.failure in {
                "callback_late", "rollback_fsync", "rollback_replace"}):
            raise TimeoutError("fictional late checkpoint")

    error: BaseException | None = None
    with monkeypatch.context() as patch:
        for name, replacement in {
            "open": tracked_open, "close": tracked_close, "fstat": tracked_fstat,
            "fdopen": tracked_fdopen, "fsync": tracked_fsync, "link": tracked_link,
            "replace": tracked_replace, "unlink": tracked_unlink,
        }.items():
            patch.setattr(os, name, replacement)
        patch.setattr(path_policy.secrets, "token_hex", lambda _: "fictional")
        if frozen:
            namespace["_stat_at"] = observed_stat_at
            writer = namespace["atomic_binary_writer"]
        else:
            patch.setattr(path_policy, "_stat_at", observed_stat_at)
            writer = path_policy.atomic_binary_writer
        try:
            with writer(output, overwrite=case.overwrite,
                        check_publication=checkpoint if case.checkpoint else None) as handle:
                handle.write(b"candidate")
        except BaseException as caught:
            error = caught
    for descriptor in opened:
        with pytest.raises(OSError) as caught:
            originals["fstat"](descriptor)
        assert caught.value.errno == errno.EBADF
    return {"events": events, "error": _exception(error), "inventory": _inventory(root),
            "checkpoints": checkpoints, "mutation_fired": mutation_fired,
            "failure_fired": failure_fired, "opened_descriptors_closed": True}


def test_frozen_c751_writer_and_helper_are_bound_independently() -> None:
    assert hashlib.sha256(_C751_FILE_VERSION_SOURCE.encode()).hexdigest() == _C751_FILE_VERSION_SHA256
    assert hashlib.sha256(_C751_WRITER_SOURCE.encode()).hexdigest() == _C751_WRITER_SHA256
    namespace = _frozen_namespace()
    assert namespace["atomic_binary_writer"].__wrapped__.__globals__ is namespace
    assert namespace["_file_version"].__globals__ is namespace


@pytest.mark.parametrize("kind", ["file", "directory", "symlink"])
def test_nullable_version_retains_every_full_stat_field(tmp_path: Path, kind: str) -> None:
    path = tmp_path / "snapshot"
    if kind == "file":
        path.write_bytes(b"fictional")
    elif kind == "directory":
        path.mkdir()
    else:
        path.symlink_to("fictional-target")
    snapshot = path.lstat()
    expected = (path_policy.PathIdentity(snapshot.st_dev, snapshot.st_ino, snapshot.st_mode),
                snapshot.st_ctime_ns, snapshot.st_size)
    assert path_policy._file_version(snapshot) == expected
    assert _frozen_namespace()["_file_version"](snapshot) == expected
    assert path_policy._file_version(None) is None
    assert path_policy._file_version(snapshot) != path_policy._file_version(None)
    assert path_policy._file_version(None) == path_policy._file_version(None)


@pytest.mark.parametrize("case", _CASES, ids=lambda case: case.label)
def test_full_version_writer_matches_frozen_c751(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: Case,
) -> None:
    before = _observe(tmp_path / "before", case, frozen=True, monkeypatch=monkeypatch)
    after = _observe(tmp_path / "after", case, frozen=False, monkeypatch=monkeypatch)
    assert after == before
    assert after["opened_descriptors_closed"]
    if case.window is not None:
        assert after["mutation_fired"]
    if case.label.startswith("publish-"):
        assert after["error"] is None
        assert after["inventory"] == (("result.bin", "file", b"candidate"),)
        assert after["checkpoints"] == (2 if case.checkpoint else 0)
    if case.label == "no-overwrite-existing":
        assert after["error"] == (
            "ValueError", ("unsafe filesystem path",), True,
            ("FileExistsError", ("output path already exists",), False, None, None),
            "seen",
        )
        assert after["inventory"] == (("result.bin", "file", b"baseline"),)
    if case.label == "no-overwrite-concurrent-install":
        assert after["error"] is not None
        assert after["inventory"] == (("result.bin", "file", b"competing"),)
    if case.window in {"before_checkpoint", "before_install", "after_checkpoint", "rollback"} and case.mutation in {
            "missing", "inode", "directory", "symlink", "created"}:
        assert after["error"] is not None
        assert "output path changed" in after["error"][1][0]
    if case.window == "before_checkpoint":
        assert after["checkpoints"] == (2 if after["error"] is None else 0)
    if case.window == "before_install":
        assert after["checkpoints"] == (2 if after["error"] is None else 1)
    if case.window in {"after_checkpoint", "rollback"}:
        assert after["checkpoints"] == 2
    if case.failure is not None:
        assert after["error"] is not None
        if case.failure not in {"callback_first", "callback_late"}:
            assert after["failure_fired"]
        else:
            assert after["checkpoints"] == (1 if case.failure == "callback_first" else 2)
