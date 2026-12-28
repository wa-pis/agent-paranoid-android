"""Static source audits must count source structure without executing it."""

from pathlib import Path

import pytest

from scripts.audit_package import audit_package


def test_source_audit_counts_nested_functions_and_exact_bodies_without_execution(tmp_path: Path):
    source = '''raise RuntimeError("must never execute")
def first(value):
    """Repeated bounded body."""
    if value:
        return value
    return None
def second(value):
    """Repeated bounded body."""
    if value:
        return value
    return None
class Fictional:
    def method(self):
        def inner():
            return 1
        return inner()
'''
    path = tmp_path / "sample.py"
    path.write_text(source)
    report = audit_package(tmp_path)
    assert report["python_files"] == 1
    assert report["physical_lines"] == len(source.splitlines())
    assert report["functions_including_nested"] == 4
    clones = report["exact_function_body_clone_groups"]
    assert [[item["name"] for item in group] for group in clones] == [["first", "second"]]
    assert audit_package(tmp_path) == report
    path.write_text(source + "# metadata change\n")
    assert audit_package(tmp_path)["source_tree_sha256"] != report["source_tree_sha256"]


def test_source_audit_rejects_an_empty_package(tmp_path: Path):
    with pytest.raises(ValueError, match="no Python sources"):
        audit_package(tmp_path)
