"""Preserve complete merged contracts and their source-bound archive evidence."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
from typing import Any

import pytest

ROOT = Path(__file__).parent.parent
MANIFEST = ROOT / "docs/development/evidence/2027-1.9.0-baseline-reconciliation.json"


@pytest.fixture(scope="module")
def evidence() -> dict[str, Any]:
    return json.loads(MANIFEST.read_text())


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


@pytest.mark.parametrize("change", [
    "import-postgresql-ddl-metadata",
    "repair-relational-onboarding",
    "seed-aware-identifier-forecast",
])
def test_complete_requirement_bodies_occur_once_in_baselines(
    evidence: dict[str, Any], change: str,
) -> None:
    record = next(item for item in evidence["changes"] if item["change"] == change)
    archived = ROOT / record["archive"] / "specs" / record["capability"] / "spec.md"
    body = "### Requirement:" + archived.read_text().split("### Requirement:", 1)[1]
    body = body.rstrip()
    assert digest(body.encode()) == record["complete_body_sha256"]
    assert (ROOT / record["canonical"]).read_text().count(body) == 1
    assert re.findall(r"^### Requirement: (.+)$", body, re.MULTILINE) == record["requirements"]
    assert len(re.findall(r"^#### Scenario:", body, re.MULTILINE)) == record["scenario_count"]
    assert record["body_normalizations"] == []
    assert not (ROOT / "openspec/changes" / change).exists()


def test_original_archive_files_keep_source_bytes_and_executable_modes(
    evidence: dict[str, Any],
) -> None:
    originals = [item for change in evidence["changes"] for item in change["files"]]
    assert len(originals) == evidence["preserved_source_files"] == 14
    for item in originals:
        path = ROOT / item["archive"]
        data = path.read_bytes()
        assert len(data) == item["bytes"]
        assert digest(data) == item["sha256"]
        assert bool(path.stat().st_mode & 0o111) == (item["mode"] == "100755")
        assert not (ROOT / item["source"]).exists()
    # Unchecked historical delivery gates are closed by separate dispositions.
    for change in evidence["changes"]:
        assert "- [ ]" in (ROOT / change["archive"] / "tasks.md").read_text()


def test_historical_activation_patches_and_external_evidence_tasks_are_untouched(
    evidence: dict[str, Any],
) -> None:
    patches = evidence["preserved_activation_patches"]
    assert len(patches) == 23
    for name, expected in patches.items():
        assert digest((ROOT / name).read_bytes()) == expected
    tasks = evidence["remaining_external_evidence_task_hashes"]
    assert set(tasks) == {
        "bounded-profile-statistics", "external-feedback-1-6",
        "port-local-improvements-1-7-1", "project-evidence-and-onboarding",
        "trino-authenticated-profiling",
    }
    for name, expected in tasks.items():
        path = ROOT / "openspec/changes" / name / "tasks.md"
        assert digest(path.read_bytes()) == expected
        assert "- [ ]" in path.read_text()


def test_old_draft_requirement_salvage_binds_the_complete_body(
    evidence: dict[str, Any],
) -> None:
    comparison = evidence["pr756_requirement_body_comparison"]
    onboarding = next(item for item in evidence["changes"]
                      if item["change"] == "repair-relational-onboarding")
    assert comparison["pull_request"] == 756
    assert comparison["matches_repair_onboarding_complete_body"] is True
    assert comparison["complete_body_sha256"] == onboarding["complete_body_sha256"]
    assert len(onboarding["requirements"]) == onboarding["scenario_count"] == 2


def test_delivery_records_bind_successful_workflows_to_the_exact_source(
    evidence: dict[str, Any],
) -> None:
    delivery = evidence["delivery"]
    assert evidence["source_commit"] == delivery["merge_commit"]
    assert evidence["normal_archive"] == {
        "specs_updated": True, "validation_skipped": False, "timezone": "Europe/Samara",
    }
    assert evidence["requirements_added"] == 6
    assert evidence["scenarios_added"] == 11
    assert {item["workflowName"] for item in delivery["main_workflows"]} == {
        "CI", "Security", "Documentation", "Containers", "OpenSSF Scorecard",
    }
    for item in delivery["main_workflows"]:
        assert item["headSha"] == evidence["source_commit"]
        assert item["status"] == "completed"
        assert item["conclusion"] == "success"
