"""Fictional characterization before extracting shared workspace path policy."""
from test_data_agent.mcp_transformation_candidate import _mcp_transformation_budget
from pathlib import Path

import pytest

from test_data_agent.io.transformation_query_sessions import _ConfiguredQuerySessions
from test_data_agent.mcp_generator_server import WorkspacePathError, resolve_workspace_path, workspace_root


def test_session_requested_root_cannot_authorize_itself(tmp_path, monkeypatch):
    trusted, outside = tmp_path / "trusted", tmp_path / "outside"
    trusted.mkdir()
    outside.mkdir()
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(trusted))
    with pytest.raises(WorkspacePathError, match="escapes"):
        _ConfiguredQuerySessions(outside, budget_factory=_mcp_transformation_budget, confinement_root=trusted, max_active=1, max_cumulative_bytes=1024, max_seconds=1)
    assert list(outside.iterdir()) == []


@pytest.mark.parametrize("form", ["relative", "symlink"])
def test_session_requested_root_escape_forms_reject(tmp_path, monkeypatch, form):
    trusted, outside = tmp_path / "trusted", tmp_path / "outside"
    trusted.mkdir()
    outside.mkdir()
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(trusted))
    if form == "symlink":
        (trusted / "link").symlink_to(outside, target_is_directory=True)
        requested = trusted / "link"
    else:
        requested = Path("../outside")
    with pytest.raises(WorkspacePathError, match="escapes"):
        _ConfiguredQuerySessions(requested, budget_factory=_mcp_transformation_budget, confinement_root=trusted, max_active=1, max_cumulative_bytes=1024, max_seconds=1)


@pytest.mark.parametrize(("name", "flags", "message"), [
    ("", {}, "non-empty"),
    ("bad\x00path", {}, "non-empty"),
    ("missing", {"must_exist": True}, "does not exist"),
    ("folder", {"expect_file": True}, "must be a file"),
    ("file", {"expect_directory": True}, "must be a directory"),
])
def test_workspace_helper_refusal_flags(tmp_path, monkeypatch, name, flags, message):
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(tmp_path))
    (tmp_path / "folder").mkdir()
    (tmp_path / "file").write_text("fictional")
    with pytest.raises(WorkspacePathError, match=message) as failure:
        resolve_workspace_path(name, **flags)
    assert type(failure.value) is WorkspacePathError
    assert str(tmp_path) not in str(failure.value)


def test_leaf_symlink_policy_and_new_destination_semantics(tmp_path, monkeypatch):
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(tmp_path))
    target = tmp_path / "file"
    target.write_text("fictional")
    (tmp_path / "link").symlink_to(target)
    assert resolve_workspace_path("link", must_exist=True, expect_file=True) == target
    with pytest.raises(WorkspacePathError, match="symbolic link"):
        resolve_workspace_path("link", reject_symlink=True)
    new = tmp_path / "new"
    assert resolve_workspace_path("new", expect_directory=True) == new
    assert not new.exists()


def test_server_wrapper_reads_root_at_call_boundary(tmp_path, monkeypatch):
    first, second = tmp_path / "first", tmp_path / "second"
    first.mkdir()
    second.mkdir()
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(first))
    assert resolve_workspace_path("new") == first / "new"
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(second))
    assert resolve_workspace_path("new") == second / "new"
    monkeypatch.delenv("TEST_DATA_AGENT_WORKSPACE_ROOT")
    monkeypatch.chdir(first)
    assert workspace_root() == first


@pytest.mark.parametrize("value,error", [
    (None, WorkspacePathError), (False, WorkspacePathError), (0, WorkspacePathError),
    (True, TypeError), (1, TypeError), (b"x", TypeError), (Path("x"), TypeError),
])
def test_invalid_input_precedes_invalid_operator_root(tmp_path, monkeypatch, value, error):
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(tmp_path / "missing"))
    with pytest.raises(error) as failure:
        resolve_workspace_path(value)
    if error is WorkspacePathError:
        assert "non-empty" in str(failure.value)


@pytest.mark.parametrize("kind", ["missing", "file"])
def test_operator_root_validation_is_compatible(tmp_path, monkeypatch, kind):
    root = tmp_path / kind
    if kind == "file":
        root.write_text("fictional")
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(root))
    with pytest.raises(WorkspacePathError):
        workspace_root()


def test_explicit_policy_and_session_ignore_ambient_root(tmp_path, monkeypatch):
    from test_data_agent.io.workspace_paths import (
        WorkspacePathError as SharedError, resolve_confined_path,
    )
    assert SharedError is WorkspacePathError
    trusted, ambient = tmp_path / "trusted", tmp_path / "ambient"
    trusted.mkdir()
    ambient.mkdir()
    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(ambient))
    assert resolve_confined_path("new", confinement_root=trusted) == trusted / "new"
    with pytest.raises(WorkspacePathError, match="escapes"):
        resolve_confined_path(str(ambient), confinement_root=trusted)
    sessions = _ConfiguredQuerySessions(trusted, budget_factory=_mcp_transformation_budget, confinement_root=trusted,
        max_active=1, max_cumulative_bytes=1024, max_seconds=1)
    try:
        assert sessions._root == trusted
        monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(tmp_path / "missing"))
        assert sessions._root == trusted
    finally:
        sessions.close()


def test_session_construction_does_not_import_server(tmp_path, monkeypatch):
    import builtins
    original_import = builtins.__import__

    def without_server(name, *args, **kwargs):
        if name == "test_data_agent.mcp_generator_server":
            raise AssertionError("session construction imported MCP composition")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", without_server)
    sessions = _ConfiguredQuerySessions(tmp_path, budget_factory=_mcp_transformation_budget, confinement_root=tmp_path,
        max_active=1, max_cumulative_bytes=1024, max_seconds=1)
    sessions.close()


@pytest.mark.parametrize("surface", ["wrapper", "helper", "session"])
def test_selected_root_replaced_by_outside_symlink_cannot_retarget_authority(
    tmp_path, monkeypatch, surface,
):
    from test_data_agent import mcp_generator_server as server
    from test_data_agent.io.workspace_paths import resolve_confined_path

    trusted, outside = tmp_path / "trusted", tmp_path / "outside"
    trusted.mkdir()
    outside.mkdir()
    selected = trusted.resolve(strict=True)
    trusted.rename(tmp_path / "old")
    trusted.symlink_to(outside, target_is_directory=True)
    monkeypatch.setattr(server, "workspace_root", lambda: selected)
    with pytest.raises(WorkspacePathError, match="escapes"):
        if surface == "wrapper":
            resolve_workspace_path("new")
        elif surface == "helper":
            resolve_confined_path("new", confinement_root=selected)
        else:
            _ConfiguredQuerySessions(selected, budget_factory=_mcp_transformation_budget, confinement_root=selected,
                max_active=1, max_cumulative_bytes=1024, max_seconds=1)
    assert list(outside.iterdir()) == []
