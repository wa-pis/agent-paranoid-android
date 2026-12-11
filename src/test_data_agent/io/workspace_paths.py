"""Internal workspace confinement; publication identity checks remain separate."""
from pathlib import Path


WORKSPACE_ROOT_ENV = "TEST_DATA_AGENT_WORKSPACE_ROOT"


class WorkspacePathError(ValueError):
    """Raised when a path violates the configured workspace boundary."""


def validate_workspace_root(root: Path) -> Path:
    try:
        resolved = root.resolve(strict=True)
    except FileNotFoundError as exc:
        raise WorkspacePathError(f"{WORKSPACE_ROOT_ENV} does not exist") from exc
    if not resolved.is_dir():
        raise WorkspacePathError(f"{WORKSPACE_ROOT_ENV} must be a directory")
    return resolved


def resolve_confined_path(
    raw_path: str,
    *,
    confinement_root: Path,
    must_exist: bool = False,
    expect_file: bool = False,
    expect_directory: bool = False,
    reject_symlink: bool = False,
) -> Path:
    if not raw_path or "\x00" in raw_path:
        raise WorkspacePathError("path must be a non-empty workspace path")
    root = validate_workspace_root(confinement_root)
    # A selected canonical root must not acquire authority through a later symlink.
    if root != confinement_root:
        raise WorkspacePathError(f"path escapes {WORKSPACE_ROOT_ENV}")
    candidate = Path(raw_path).expanduser()
    if not candidate.is_absolute():
        candidate = root / candidate
    resolved = candidate.resolve(strict=False)
    if not resolved.is_relative_to(root):
        raise WorkspacePathError(f"path escapes {WORKSPACE_ROOT_ENV}")
    if reject_symlink and candidate.is_symlink():
        raise WorkspacePathError("workspace output path must not be a symbolic link")
    if must_exist and not resolved.exists():
        raise WorkspacePathError("workspace input path does not exist")
    if expect_file and resolved.exists() and not resolved.is_file():
        raise WorkspacePathError("workspace input path must be a file")
    if expect_directory and resolved.exists() and not resolved.is_dir():
        raise WorkspacePathError("workspace input path must be a directory")
    return resolved
