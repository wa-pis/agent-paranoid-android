"""Repository-only inventory must distinguish evidence gaps from completion."""
import os
import subprocess
import sys
from pathlib import Path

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


def test_shorter_fence_inside_example_cannot_hide_actual_open_work(tmp_path):
    change(tmp_path, "pending", "````md\n```python\n- [x] Example\n````\n- [ ] Actual work\n")
    row, = inventory(tmp_path)
    assert row.completed == 0
    assert row.open_tasks == ("Actual work",)
    assert row.disposition == "open-work-or-evidence"


def test_checked_in_inventory_matches_generator_output():
    root = Path(__file__).resolve().parents[1]
    generated = subprocess.run(
        [sys.executable, str(root / "scripts/inventory_openspec.py"), "--root", str(root)],
        cwd=root,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
        timeout=30,
    )
    snapshot = root / "docs/development/roadmap-2027-openspec-inventory-current.json"
    assert generated.stdout == snapshot.read_text(encoding="utf-8"), (
        "Regenerate docs/development/roadmap-2027-openspec-inventory-current.json "
        "with python scripts/inventory_openspec.py."
    )
