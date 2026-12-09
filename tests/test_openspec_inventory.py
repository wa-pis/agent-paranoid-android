"""Repository-only inventory must distinguish evidence gaps from completion."""
from scripts.inventory_openspec import inventory


def change(root, name, tasks):
    path = root / "openspec" / "changes" / name
    path.mkdir(parents=True)
    (path / "proposal.md").write_text("# Fictional proposal\n")
    (path / "tasks.md").write_text(tasks)
    return path


def test_inventory_excludes_archives_and_examples_and_keeps_evidence_gaps(tmp_path):
    change(tmp_path, "archive", "- [ ] Historical\n")
    change(tmp_path, "_template", "- [ ] Template\n")
    change(tmp_path, "pending", "- [x] Implement\n  - [ ] Obtain human review\n")
    complete = change(tmp_path, "complete", "```md\n- [ ] Example\n```\n- [X] Done\n")
    (complete / "verification.md").write_text("Historical evidence only")
    spec = complete / "specs" / "fictional"
    spec.mkdir(parents=True)
    (spec / "spec.md").write_text("# Requirement\n")
    rows = inventory(tmp_path)
    assert [row.change for row in rows] == ["complete", "pending"]
    assert rows[0].disposition == "baseline-review-required"
    assert rows[0].completed == 1
    assert rows[0].spec_files == ("specs/fictional/spec.md",)
    assert rows[0].evidence_files == ("verification.md",)
    assert rows[1].open_tasks == ("Obtain human review",)
    assert rows[1].disposition == "open-work-or-evidence"
    assert inventory(tmp_path) == rows


def test_missing_or_empty_task_metadata_never_looks_complete(tmp_path):
    empty = change(tmp_path, "empty", "# No checklist\n")
    (empty / "proposal.md").unlink()
    row, = inventory(tmp_path)
    assert row.missing_documents == ("proposal.md",)
    assert row.disposition == "incomplete-metadata"
