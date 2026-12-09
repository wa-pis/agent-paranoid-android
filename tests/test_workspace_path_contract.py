"""Fictional characterization before extracting shared workspace path policy."""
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
        _ConfiguredQuerySessions(outside, max_active=1, max_cumulative_bytes=1024, max_seconds=1)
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
        _ConfiguredQuerySessions(requested, max_active=1, max_cumulative_bytes=1024, max_seconds=1)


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
