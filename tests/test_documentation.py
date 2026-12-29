from __future__ import annotations

import json
import os
import re
import shutil
import tomllib
from pathlib import Path
from urllib.parse import unquote

import pytest
import yaml

from test_data_agent.cli import main
from test_data_agent.mcp_generator_server import (
    generate_dataset as generate_dataset_mcp,
)


ROOT = Path(__file__).parent.parent
PROJECT_VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"][
    "version"
]
STABLE_VERSION = "1.8.2"
LOCAL_LINK = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
REQUIRED_NAV_DOCS = {
    "adr/index.md",
    "adr/open-questions.md",
    "index.md",
    "getting-started/installation.md",
    "getting-started/first-csv.md",
    "getting-started/related-tables.md",
    "getting-started/review-output.md",
    "how-to/business-rules.md",
    "how-to/gigachat.md",
    "how-to/mcp.md",
    "how-to/reference-agent.md",
    "concepts/safety-model.md",
    "concepts/dataset-spec-compatibility.md",
    "concepts/profiles-and-specs.md",
    "concepts/relational-synthesis-contract.md",
    "reference/cli.md",
    "reference/cli-workflows.md",
    "reference/cli-automation.md",
    "reference/cli-errors.md",
    "reference/shell-completion.md",
    "reference/compatibility.md",
    "reference/dependency-compatibility.md",
    "reference/stability.md",
    "reference/support-policy.md",
    "reference/configuration.md",
    "reference/mcp-permissions.md",
    "operations/troubleshooting.md",
    "operations/resource-budgets.md",
    "operations/audit-logging.md",
    "operations/containers.md",
    "known-issues.md",
    "roadmap.md",
    "development.md",
    "acceptance-matrix.md",
    "release.md",
    "release-evidence.md",
    "security-history.md",
    "openspec-archive.md",
}
HISTORICAL_DOCS = {
    "reference/application-boundaries.md",
    "operations/migrating-to-0.6.md",
    "changelog-policy.md",
    "release-evidence-1.0.0rc1.md",
    "release-evidence-1.0.0rc2.md",
    "release-evidence-1.0.0rc4.md",
    "release-evidence-1.0.0rc5.md",
    "release-evidence-1.0.0rc6.md",
    "release-evidence-1.0.0.md",
    "release-evidence-1.2.0rc2.md",
    "release-evidence-1.2.0.md",
    "release-evidence-1.3.0rc1.md",
    "release-evidence-1.3.0.md",
    "release-evidence-1.3.1rc2.md",
    "rc6-acceptance-checklist.md",
    "security-review-2026-08-01-rc2.md",
    "unreleased-inventory-1.0.0rc1.md",
    "release-history/pre-1.0.md",
}
CLI_COMMANDS = {
    "demo",
    "doctor",
    "audit-verify",
    "profile-csv",
    "profile-example",
    "infer-spec",
    "generate-from-csv",
    "generate-from-example",
    "generate",
    "validate",
    "agent-plan",
    "agent-review",
    "agent-approve",
}


def test_architecture_decisions_are_traceable_and_cover_baseline_specs() -> None:
    directory = ROOT / "docs" / "adr"
    index = (directory / "index.md").read_text()
    records = sorted(directory.glob("[0-9][0-9][0-9][0-9]-*.md"))
    assert records, "the ADR register must contain decision records"
    assert len({path.name[:4] for path in records}) == len(records)
    for path in records:
        body = path.read_text()
        assert f"({path.name})" in index, f"unindexed decision: {path.name}"
        assert body.startswith(f"# ADR-{path.name[:4]}:")
        assert "- Status:" in body and "- Recorded:" in body
        for heading in ("Context", "Decision", "Alternatives and consequences", "Evidence", "Revisit when"):
            assert f"\n## {heading}\n" in body, f"missing {heading}: {path.name}"
        evidence = body.split("\n## Evidence\n", 1)[1].split("\n## Revisit when\n", 1)[0]
        assert LOCAL_LINK.search(evidence), f"untraceable decision: {path.name}"
    for spec in (ROOT / "openspec" / "specs").glob("*/spec.md"):
        assert f"openspec/specs/{spec.parent.name}/spec.md" in index, f"unmapped capability: {spec.parent.name}"


def test_readme_is_a_focused_entrypoint() -> None:
    readme = (ROOT / "README.md").read_text()

    assert len(readme.splitlines()) <= 140
    assert (
        f'python3 -m pip install "agent-paranoid-android=={STABLE_VERSION}"'
        in readme
    )
    assert "agent-paranoid-android[mcp,trino]" not in readme
    assert f"Stable `{STABLE_VERSION}` is the recommended release." in readme
    if PROJECT_VERSION != STABLE_VERSION:
        assert re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+rc[0-9]+", PROJECT_VERSION)
        evidence = ROOT / "docs" / f"release-evidence-{PROJECT_VERSION}.md"
        unpublished_checklist = evidence.is_file() and (
            "**Unpublished acceptance checklist.**" in evidence.read_text()
        )
        if unpublished_checklist:
            assert f"Candidate `{PROJECT_VERSION}` is being prepared locally" in readme
            assert f"docs/{PROJECT_VERSION}-release-status.md" in readme
            status = (ROOT / "docs" / f"{PROJECT_VERSION}-release-status.md").read_text()
            assert "**Unpublished candidate preparation.**" in status
            assert f"Candidate `{PROJECT_VERSION}` is published" not in readme
            assert f'pip install "agent-paranoid-android=={PROJECT_VERSION}"' not in readme
        elif evidence.is_file():
            assert f"Candidate `{PROJECT_VERSION}` is published" in readme
        else:
            assert f"docs/{PROJECT_VERSION}-release-status.md" in readme
            # Wheel metadata keeps this README after publication.
            assert "not yet published" not in readme
    else:
        assert "Preview `" not in readme
        assert "--pre" not in readme
    assert "test-data-agent demo --output out/demo" in readme
    assert "source rows copied: no" in readme
    assert "statistical anonymity" in readme
    assert "cross-environment byte identity" in readme
    assert "relationship or business-rule evidence" in readme
    assert "[documentation](https://wa-pis.github.io/agent-paranoid-android/)" in readme
    assert "## Choose A Guide" in readme
    guide_section = readme.split("## Choose A Guide", 1)[1].split(
        "## Development", 1
    )[0]
    assert sum(line.startswith("- [") for line in guide_section.splitlines()) == 5
    first_screen = "\n".join(readme.splitlines()[:45])
    for release_detail in ("JDBC-style", "profile-query", "[openai]", "[gigachat]"):
        assert release_detail not in first_screen
    assert "## Release Checklist" not in readme
    assert "## Legacy GenerationSpec Compatibility" not in readme


def test_documentation_homepage_is_a_focused_entrypoint() -> None:
    homepage = (ROOT / "docs" / "index.md").read_text()
    starting_points = homepage.split("## Choose Your Starting Point", 1)[1].split(
        "\n## ", 1
    )[0]
    table_lines = [line for line in starting_points.splitlines() if line.startswith("|")]

    assert len(table_lines) == 7  # header, separator, and five user paths
    for destination in (
        "First CSV Dataset",
        "Related Tables",
        "PostgreSQL Workflow",
        "Trino Workflow",
        "Profiles And Specs",
    ):
        assert destination in starting_points

    advanced = homepage.split("## Advanced Integrations", 1)[1].split("\n## ", 1)[0]
    assert advanced.count("](") == 4
    for destination in ("AI", "MCP", "Containers", "Custom providers"):
        assert f"[{destination}]" in advanced

    for historical_detail in (
        "Database-source availability",
        "1.3.0rc1",
        "Development is substantially AI-assisted",
    ):
        assert historical_detail not in homepage


def test_documentation_navigation_leads_with_database_workflows() -> None:
    config = yaml.safe_load((ROOT / "mkdocs.yml").read_text())
    navigation = {
        next(iter(section)): next(iter(section.values())) for section in config["nav"]
    }

    assert [next(iter(item)) for item in navigation["How-To Guides"]] == [
        "Add Business Rules",
        "Profile PostgreSQL",
        "Profile Through Trino",
        "Transform Local Data",
        "Forecast And Scale Datasets",
        "Parallel And Streaming CSV",
    ]
    assert [next(iter(item)) for item in navigation["Integrations"]] == [
        "Connect An MCP Client",
        "Connect An AI Client",
        "Containers",
    ]


def test_stable_changelog_sections_are_self_contained() -> None:
    changelog = (ROOT / "CHANGELOG.md").read_text()
    expected_summaries = {
        "1.3.1": ("documentation", "package-discovery", "Ubuntu artifact preflight"),
        "1.3.0": ("profile", "JDBC-style", "qualified column wildcards"),
        "1.2.0": ("Sigstore", "provider responses", "MCP messages"),
        "1.1.0": ("JSON output", "completion", "GigaChat", "output format"),
    }

    for version, expected in expected_summaries.items():
        section = changelog.split(f"## [{version}]", 1)[1].split("\n## [", 1)[0]
        normalized_section = section.casefold()
        for phrase in expected:
            assert phrase.casefold() in normalized_section, (version, phrase)


def test_active_release_surfaces_match_project_version() -> None:
    active_surfaces = (
        ROOT / "README.md",
        ROOT / "docs" / "index.md",
        ROOT / "docs" / "getting-started" / "installation.md",
        ROOT / "docs" / "release.md",
        ROOT / "pyproject.toml",
        ROOT / "src" / "test_data_agent" / "version.py",
        ROOT / "uv.lock",
    )

    for path in active_surfaces:
        content = path.read_text()
        assert "1.0.0rc5" not in content, path
        assert re.search(
            rf"(?<![0-9A-Za-z]){re.escape(PROJECT_VERSION)}(?![0-9A-Za-z])",
            content,
        ), path


def test_changelog_policy_defines_user_facing_categories_and_guidance() -> None:
    policy = (ROOT / "docs" / "changelog-policy.md").read_text()
    contributing = (ROOT / "CONTRIBUTING.md").read_text()
    release = (ROOT / "docs" / "release.md").read_text()

    for category in (
        "`Added`",
        "`Changed`",
        "`Fixed`",
        "`Security`",
        "`Deprecated`",
        "`Removed`",
        "`Migration`",
    ):
        assert category in policy
    for classification in (
        "user impact",
        "security impact",
        "migration impact",
        "internal evidence",
    ):
        assert classification in policy
    assert "docs/changelog-policy.md" in contributing
    assert "changelog-policy.md" in release


def test_rc_changelog_cleanup_preserves_inventory_evidence() -> None:
    inventory = (ROOT / "docs" / "unreleased-inventory-1.0.0rc1.md").read_text()
    evidence = (ROOT / "docs" / "release-evidence-1.0.0rc1.md").read_text()
    changelog = (
        ROOT / "docs" / "release-history" / "pre-1.0.md"
    ).read_text()
    changelog = changelog.split("## [1.0.0rc1]", 1)[1]

    assert "89 top-level bullets" in inventory
    assert sum(line.startswith("- ") for line in changelog.splitlines()) == 44
    assert sum(line.startswith("- ") for line in evidence.splitlines()) == 44
    assert "**37**" in inventory
    assert "**9**" in inventory
    assert "**0**" in inventory
    assert "**43**" in inventory


def test_rc2_public_evidence_records_immutable_release() -> None:
    evidence = (ROOT / "docs" / "release-evidence-1.0.0rc2.md").read_text()

    for expected in (
        "e5030b6ae3a06885296d530a4a99f86b760118dd",
        "actions/runs/30689390871",
        "actions/runs/30690800129",
        "63e7e3fe9abeb82b968314068c6180e5a3a64a6f",
        "Public agent approval and audit verification",
        "8982b0fe05dc380ac948c1b3d37eda1bd5f2211a0299549be0b77952847c9297",
        "sha256:7f2b93ce9570e2dc702d34bc098b0756ee64b13588f4eb73ede950694d5de73b",
        "sha256:5fa30138b86fc4d9ce9eb80742ca4e9652da6507ea523508ac5fe7f0a9fa3d02",
        "sha256:d53df07ea4bab935ec95592f9aa0e1f64e0a84825cf3241a62ef1d393060574c",
    ):
        assert expected in evidence


def test_rc5_public_evidence_records_immutable_release() -> None:
    evidence = (ROOT / "docs" / "release-evidence-1.0.0rc5.md").read_text()

    for expected in (
        "9e6e55fa6eeceab925e4432dcbb147de9c88f201",
        "actions/runs/31274057391",
        "actions/runs/31274142268",
        "actions/runs/31274057394",
        "actions/runs/31274217410",
        "f4f04d23b70f9d9d7997f5f4ecfdac1207007f07ff30ec7f1e9155c4be841cbc",
        "sha256:3ff31a229a7b0e0ecbd125e667a21346e9d1f0256c8d2f693439e04d170c46ac",
        "sha256:0cdeb0f3ab68ec488898d8cffc8999d2cebfaadfb57d3e8f7f68a60a0c494989",
        "sha256:3c46fe8168fafb40d9142cde8e5f39350c890b2722ae40f297528202659d60c6",
    ):
        assert expected in evidence


def test_rc6_public_evidence_records_immutable_release() -> None:
    evidence = (ROOT / "docs" / "release-evidence-1.0.0rc6.md").read_text()

    for expected in (
        "2b65515313281aaeb180bb95328785ef46be0202",
        "issues/397",
        "issues/398",
        "actions/runs/31526175512",
        "actions/runs/31526175468",
        "actions/runs/31526347718",
        "actions/runs/31526588778",
        "2346ed729b2e5594d204beb615e8ae3d94d13bf5ecc7625af7e6fca01826f830",
        "sha256:a6a2741ba933242d8fda9f6ceef798b669506a016a6f0660826425f643928c2e",
        "sha256:bb8f4d944d837e54aecc3ff38193fe1aededfe7a52da860765acd44b5d6152d0",
        "sha256:94e95a986d79d2af634676646b817f436066883dea706eb1f38dd7ae63ff8bd9",
        "AI-assisted independent review",
    ):
        assert expected in evidence


def test_stable_public_evidence_records_immutable_release() -> None:
    evidence = (ROOT / "docs" / "release-evidence-1.0.0.md").read_text()

    for expected in (
        "eb4ef2a5d111ef31390f0a204068369e3f934a3b",
        "2b65515313281aaeb180bb95328785ef46be0202",
        "issues/401",
        "actions/runs/31535172632",
        "actions/runs/31535172612",
        "actions/runs/31535349523",
        "actions/runs/31535631328",
        "88644f9f266b9e146cb8d813737d4799b970ab654c7bcd3b1b0a3ad40f76ab6a",
        "sha256:1635b23a0bfa44e3e0becb5aac33bc76d2cabd08bcecb6cfe34c457fda6692da",
        "sha256:6289583e594c73cc7fd8a4567a46443fbf12d3db36714a60414c1e6fd5c7fab7",
        "sha256:f4464d836f3e531a0cc780de288f36af1772338e1279203d452e2997a3acedc7",
        "AI-assisted independent review",
    ):
        assert expected in evidence


def test_rc2_portable_provenance_evidence_records_immutable_release() -> None:
    evidence = (ROOT / "docs" / "release-evidence-1.2.0rc2.md").read_text()

    for expected in (
        "4473774ebb9dad7e53b25401021757c2863f877c",
        "issues/441",
        "actions/runs/31872986712",
        "actions/runs/31872986706",
        "actions/runs/31873093279",
        "actions/runs/31873544030",
        "324b589e1c455b2950e70458c984727c9effc75edbb036b30744cd84f729f983",
        "175a5e855a66fa019995713a33742bca05b3eb03cbc1a85ea2cf35ef65b3d984",
        "sha256:f3cfca41f79eb856b0b506ebbdccd196bd71a5385fb64c2e05f85702c379aaa8",
        "sha256:d7ec3bbc488c2ab7bde147fde799af30801222d69e633212a14433d94deca98e",
        "sha256:e7078aea452e33b66cac5d7b55839bf8b6f34851ef644358965b2acd7e4fade5",
        "AI-assisted independent review",
    ):
        assert expected in evidence


def test_stable_1_2_public_evidence_records_immutable_release() -> None:
    evidence = (ROOT / "docs" / "release-evidence-1.2.0.md").read_text()

    for expected in (
        "d56f625f88f27292443cad50cd7b338fd042436f",
        "issues/444",
        "actions/runs/31877937457",
        "actions/runs/31877937456",
        "actions/runs/31878045117",
        "actions/runs/31878175108",
        "2fc7499b50a8bda9f0b3151c62259c380bed48e1e963d1cbab6566b8f30bdf37",
        "4c2b515bf611c9061d7764fa5e5e1403e2970f0ff3b2fdb6bd47bccc91af8b25",
        "sha256:08f18ce0b253e0710d3c27f3e1b32a037f300a17cdc37880acb01a9a396fbfc8",
        "sha256:ed0f406aaf44d8df5d445fdd720e3a973dbfebf59ef96d66a504f1aa5d7e7f5d",
        "sha256:11f056c3f661903542b810526b3acd9844aa3d64e66a4f4edd40aab708d9a63b",
        "AI-assisted independent review",
    ):
        assert expected in evidence


def test_1_3_rc1_public_evidence_records_immutable_release() -> None:
    evidence = (ROOT / "docs" / "release-evidence-1.3.0rc1.md").read_text()

    for expected in (
        "26ce1ccb54a3a5f336153454ab82e4af5d67b89b",
        "issues/465",
        "actions/runs/32287050451",
        "actions/runs/32413664083",
        "actions/runs/32413920659",
        "actions/runs/32416745861",
        "60b7fdabe785fc25b9fadc4edaba431e1c42c212cbc9ce6beb102baa2d9a1124",
        "2e48bf7449888aa90b41afbaa692a95cfae159e53051a81bbfa07cde94310ea0",
        "AI-assisted independent review",
    ):
        assert expected in evidence


def test_stable_1_3_public_evidence_records_immutable_release() -> None:
    evidence = (ROOT / "docs" / "release-evidence-1.3.0.md").read_text()

    for expected in (
        "99148f6b4ec2f910af5c3fa83dab8c43c46edd90",
        "issues/467",
        "actions/runs/32432854513",
        "actions/runs/32432854514",
        "actions/runs/32433053417",
        "actions/runs/32433304639",
        "65381f8b7f87e4cdab432db97ce403ead57bc5825a187ad333d60dbe9bc7c81f",
        "7dc687082008e3fa80096ba36817ca7f86cf3f4bd5c9f8ebf22bbcafe176b2be",
        "sha256:272dfe30643831a8666134bf619e9d1488626c136e1d6c8a5299e203fb701b37",
        "sha256:ae9f7f90e68afbb35d5783b819a5d33e91e763ed603280bc150a15eb7a04f964",
        "sha256:4912b1eae16d7c20c6c2d439c24749bbaa89bccf04760e98e1d7e2b169ba2dc6",
        "AI-assisted independent review",
    ):
        assert expected in evidence


def test_1_3_1_rc2_public_evidence_records_immutable_release() -> None:
    evidence = (ROOT / "docs" / "release-evidence-1.3.1rc2.md").read_text()

    for expected in (
        "78948516451591fd9774ddfacaf788cb67a9426e",
        "issues/477",
        "actions/runs/32540742325",
        "actions/runs/32541306733",
        "actions/runs/32541448260",
        "actions/runs/32541659661",
        "238cca7424af53cf3af13ebce2df1d71c7598ab3b4b0d2f6afaa702563467fc9",
        "f217907bd4737906508b202cf6ad28f062855e41b613a1b630feb2ddf2188cac",
        "sha256:439ba7b6ae1ca11315b1cc21930ed80868ed038659b775c984c17430a5846aed",
        "sha256:6f266e6a999de5def9dc45f74634280f12fe7906583486e8286beaeb08e26a96",
        "sha256:843800ff1e9a3fc868b9bf2fed66fd07e9468890aa0462ee8159db81277a762b",
        "AI-assisted independent review",
    ):
        assert expected in evidence


def test_rc2_security_review_records_exact_disposition() -> None:
    review = (ROOT / "docs" / "security-review-2026-08-01-rc2.md").read_text()

    for expected in (
        "e5030b6ae3a06885296d530a4a99f86b760118dd",
        "actions/runs/30684756448",
        "actions/runs/30684756459",
        "actions/runs/30684853166",
        "actions/runs/30689390871",
        "Critical | 0",
        "High | 0",
        "Medium | 1",
        "repository maintainer (`@wa-pis`)",
        "2026-11-01",
    ):
        assert expected in review


def test_completed_openspec_changes_are_archived_and_baselined() -> None:
    changes = ROOT / "openspec" / "changes"
    archive = (
        changes / "archive" / "2026-08-01-1-0-0-rc1-security-hardening"
    )
    tasks = (archive / "tasks.md").read_text()

    assert "- [ ]" not in tasks
    active = {
        path.name
        for path in changes.iterdir()
        if path.is_dir() and path.name != "archive"
    }
    assert {
        "_template",
        "external-feedback-1-6",
        "trino-authenticated-profiling", "bounded-profile-statistics",
        "port-local-improvements-1-7-1",
        "project-evidence-and-onboarding",
        "repair-relational-onboarding",
        "seed-aware-identifier-forecast",
        "import-postgresql-ddl-metadata",
    } == active

    # Merged development has a baseline; package acceptance remains separate.
    json_schema_import = (
        changes / "archive" / "2026-12-27-import-json-schema-metadata"
    )
    assert not (changes / "import-json-schema-metadata").exists()
    assert (ROOT / "openspec/specs/json-schema-import/spec.md").is_file()
    assert (json_schema_import / "specs/json-schema-import/spec.md").is_file()
    json_schema_tasks = (json_schema_import / "tasks.md").read_text()
    assert "- [ ] Run applicable full CI/coverage and release gates;" in json_schema_tasks
    assert (
        "- [ ] Reconcile the complete accepted baseline before archiving this change."
        in json_schema_tasks
    )

    for change_id, capability in (
        ("dataset-scale-estimation-performance", "dataset-capacity"),
        ("scalable-relational-generation", "scalable-relational-generation"),
        ("python-315-support", "python-runtime-support"),
    ):
        completed = changes / "archive" / f"2026-11-09-{change_id}"
        assert "- [ ]" not in (completed / "tasks.md").read_text()
        delta = (completed / "specs" / capability / "spec.md").read_text()
        baseline = (ROOT / "openspec/specs" / capability / "spec.md").read_text()
        requirements = re.findall(r"^### Requirement: .+$", delta, re.MULTILINE)
        assert requirements
        assert all(requirement in baseline for requirement in requirements)


    for change_id, status in (
        ("migrate-documentation-to-cloudflare-pages", "Cancelled"),
        ("migrate-documentation-to-readthedocs", "Superseded"),
    ):
        retired = changes / "archive" / f"2026-11-01-{change_id}"
        disposition = (retired / "disposition.md").read_text()
        assert f"# Disposition: {status}" in disposition
        assert "--skip-specs" in disposition
        assert "- [ ]" in (retired / "tasks.md").read_text()
    baseline = (ROOT / "openspec/specs/public-documentation/spec.md").read_text()
    assert "The selected primary host is GitHub Pages." in baseline
    assert "### Requirement: Cloudflare Publication Consumes Trusted Static Artifacts" not in baseline

    for change_id in (
        "cross-interface-acceptance", "generation-modes-and-folder-overwrite",
        "mcp-client-workflow-1-6-rc2", "rc3-external-feedback",
        "rc4-external-feedback", "rc5-release", "refresh-agent-guidance",
        "remediate-full-security-audit", "source-output-contract-parity",
        "openai-3-sdk-compatibility", "mcp-2-sdk-compatibility",
        "fix-csv-generation-pipeline", "fix-transformation-review-boundaries",
        "versioned-task-oriented-documentation", "reviewed-eav-expressions",
    ):
        final_archive = changes / "archive" / f"2026-10-25-{change_id}"
        assert "- [ ]" not in (final_archive / "tasks.md").read_text()
        assert (final_archive / "proposal.md").is_file()

    dependency_archive = changes / "archive" / "2026-10-29-fix-ci-dependency-vulnerabilities"
    assert "- [ ]" not in (dependency_archive / "tasks.md").read_text()
    for spec, requirement in (
        ("container-deployment", "Shared Runtime OpenSSL Security Floor"),
        ("release-supply-chain", "Audit Tool Dependency Security Maintenance"),
    ):
        assert requirement in (ROOT / "openspec" / "specs" / spec / "spec.md").read_text()

    transformation = changes / "archive" / "2026-11-10-selective-source-transformation"
    assert "- [ ]" not in (transformation / "tasks.md").read_text()
    assert (transformation / "registered-format-matrix-2026-11-10.md").is_file()
    for capability, requirement in (
        ("selective-source-transformation", "Transformation limits and configured scale acceptance"),
        ("safe-mcp-workflow", "Common saved-profile consumers preserve local authority"),
    ):
        baseline = (ROOT / "openspec" / "specs" / capability / "spec.md").read_text()
        assert f"### Requirement: {requirement}" in baseline
    for filename in ("proposal.md", "design.md", "plan.md", "client-acceptance.md"):
        assert (transformation / filename).is_file()
    assert (
        transformation / "specs" / "selective-source-transformation" / "spec.md"
    ).is_file()

    openai_change = changes / "archive" / "2026-10-25-openai-3-sdk-compatibility"
    openai_tasks = (openai_change / "tasks.md").read_text()
    assert "- [ ]" not in openai_tasks
    assert (openai_change / "proposal.md").is_file()
    assert (openai_change / "design.md").is_file()
    assert (
        openai_change / "specs" / "operational-readiness" / "spec.md"
    ).is_file()

    classifier_change = changes / "archive" / "2026-08-24-stable-release-classifier"
    classifier_tasks = (classifier_change / "tasks.md").read_text()
    assert "- [ ]" not in classifier_tasks
    assert (classifier_change / "proposal.md").is_file()
    assert (classifier_change / "design.md").is_file()
    assert (
        classifier_change / "specs" / "release-supply-chain" / "spec.md"
    ).is_file()

    archived = changes / "archive"
    completed = (
        "1-0-0-rc4-privacy-invocation-hardening",
        "1-0-0-rc5-public-release-invocation-hardening",
        "1-0-0-rc6-final-release-candidate",
        "1-1-0-cli-ux",
        "1-2-0-provider-response-preparse-bound",
        "gigachat-advisor-provider",
    )
    for change_id in completed:
        archived_tasks = (
            archived / f"2026-08-14-{change_id}" / "tasks.md"
        ).read_text()
        assert "- [ ]" not in archived_tasks

    json_depth_tasks = (
        archived
        / "2026-08-15-1-2-0-json-depth-preparse-bound"
        / "tasks.md"
    ).read_text()
    assert "- [ ]" not in json_depth_tasks
    mcp_argument_tasks = (
        archived
        / "2026-08-15-1-2-0-mcp-argument-redaction"
        / "tasks.md"
    ).read_text()
    assert "- [ ]" not in mcp_argument_tasks

    mcp_malformed_tasks = (
        archived
        / "2026-08-15-1-2-0-mcp-malformed-log-redaction"
        / "tasks.md"
    ).read_text()
    assert "- [ ]" not in mcp_malformed_tasks

    for change_id in (
        "database-jdbc-connection-urls",
        "database-source-documentation-reconciliation",
        "qualified-column-wildcards",
        "sql-query-source-profiling",
    ):
        database_tasks = (
            archived / f"2026-08-19-{change_id}" / "tasks.md"
        ).read_text()
        assert "- [ ]" not in database_tasks

    superseded = archived / "2026-08-14-1-0-0-postgres-multi-source"
    assert "Status: superseded" in (superseded / "proposal.md").read_text()
    assert "not an active backlog" in (superseded / "tasks.md").read_text()

    provenance_tasks = (
        archived
        / "2026-08-15-1-2-0-portable-release-provenance"
        / "tasks.md"
    ).read_text()
    assert "- [x] Merge through a normal pull request" in provenance_tasks
    assert "- [x] Exercise the contract on the next release candidate" in (
        provenance_tasks
    )
    assert "- [ ]" not in provenance_tasks

    requirements = {
        "synthetic-generation": (
            "Generation Entry Points Enforce Spec Safety",
            "Reproducibility Claims Are Bounded And Evidenced",
            "Approved Relational Semantics Are Preserved",
            "SQL Export Contains Synthetic Inserts Only",
        ),
        "dataset-validation": (
            "Validation Settings Have Executable Semantics",
            "Privacy Assurance Claims Are Bounded",
        ),
        "safe-mcp-workflow": (
            "External Trino Execution Is Read-Only And Validated",
            "Rejected MCP Arguments Are Not Reflected",
            "Malformed MCP Values Do Not Reach SDK Logs",
        ),
        "agent-orchestration": (
            "Relationship Discovery Is Reviewable And Deterministic",
        ),
        "database-source-configuration": (
            "JDBC-Style Endpoint Input",
            "URL Secrets And Session Properties Are Forbidden",
        ),
        "database-source-allowlists": (
            "Table-Qualified Column Wildcard",
            "Wildcard Scope Does Not Authorize Values",
        ),
        "sql-query-source-profiling": (
            "SQL Query Is A Virtual Aggregate-Only Source",
            "Query Profiles Feed Synthetic Generation Without Rows",
        ),
        "public-documentation": (
            "Database Source Documentation Matches Shipped Behavior",
            "Documentation Preserves Database Safety Boundaries",
        ),
        "release-supply-chain": (
            "Distribution Maturity Matches Release Phase",
        ),
    }
    for capability, headings in requirements.items():
        spec = (ROOT / "openspec" / "specs" / capability / "spec.md").read_text()
        for heading in headings:
            assert f"### Requirement: {heading}" in spec


def test_json_schema_archive_retains_reviewed_contract_and_original_bytes() -> None:
    import hashlib

    archive_path = "openspec/changes/archive/2026-12-27-import-json-schema-metadata"
    archive = ROOT / archive_path
    manifest = json.loads(
        (ROOT / "docs/development/evidence/2027-json-schema-import-archive.json")
        .read_text()
    )
    assert manifest["source_commit"] == "91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f"
    expected = {
        "proposal.md": "97fe241c1eadafc02a3a2a9c916274e0a2a23394d43da50e3f5e3192250e389f",
        "design.md": "ed6dd305ea40980b685538c57c441f41c1263c0b8af6e55ed759713ab982b566",
        "tasks.md": "8e9919ff012a78ec6424f65f3c76ccbb44eca9fda0e9de012e97dc3ba1bfc61e",
        "specs/json-schema-import/spec.md": "49acf731a76eeaff93a993033371b0fde9c4f1d359a481039489b94ecce980c4",
    }
    files = {
        item["previous_path"].removeprefix("openspec/changes/import-json-schema-metadata/"): item
        for item in manifest["files"]
    }
    assert set(files) == set(expected)
    for relative, digest in expected.items():
        item = files[relative]
        assert item["archive_path"] == f"{archive_path}/{relative}"
        assert item["sha256"] == digest
        assert item["git_mode"] == "100644"
        assert int(item["mode"], 0) == 0o644
        # Git preserves the executable bit; checkout read/write bits follow umask.
        assert (archive / relative).stat().st_mode & 0o111 == 0
        assert hashlib.sha256((archive / relative).read_bytes()).hexdigest() == digest

    source_body = (archive / "specs/json-schema-import/spec.md").read_text().split(
        "## ADDED Requirements\n", 1
    )[1].strip()
    metadata = manifest["baseline"]
    source_digest = "58e38cf037fdb1b4660cebec87b496666236720596cdee1851ca3c0fbe320692"
    normalized_digest = "a963e58e3a31975a6e4afda7a7355bccd85da1480589ba5e4deefabdac80eea9"
    assert hashlib.sha256(source_body.encode()).hexdigest() == source_digest
    assert metadata["source_delta_body_sha256"] == source_digest
    body = source_body
    assert len(metadata["phase_only_replacements"]) == 8
    for replacement in metadata["phase_only_replacements"]:
        assert body.count(replacement["before"]) == 1
        body = body.replace(replacement["before"], replacement["after"])
    assert hashlib.sha256(body.encode()).hexdigest() == normalized_digest
    assert metadata["normalized_body_sha256"] == normalized_digest
    baseline = (ROOT / metadata["path"]).read_text()
    assert baseline.count(body) == metadata["normalized_body_occurrences"] == 1
    assert body.count("### Requirement:") == metadata["requirement_count"] == 4
    assert body.count("#### Scenario:") == metadata["scenario_count"] == 16
    assert metadata["normal_archive_skip_specs"] is False
    assert metadata["normal_archive_skip_validation"] is False
    assert "stable 1.8.2 does not include this command" in " ".join(baseline.split())
    assert (archive / "tasks.md").read_text().count("- [ ]") == 2
    assert "package release remains separate" in (archive / "disposition.md").read_text()

    delivery = manifest["delivery"]
    assert delivery["reviewed_head"] == "2ebc8c622c1222ce96dea3c41478bb4eacb79456"
    assert delivery["merge_commit"] == "f45035920c4d4bc372728ff5543eed6e1a65f790"
    assert delivery["head_tree"] == delivery["merge_tree"] == "fce3792bdad3c796176b28661aac0e7aef1a781d"
    patches = manifest["preserved_activation_patches"]
    assert "tests/fixtures/activation/json-schema-import-overlay.patch" in patches
    for path, digest in patches.items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest


def test_database_source_openspecs_require_runnable_examples() -> None:
    changes = ROOT / "openspec" / "changes" / "archive"
    expected = {
        "2026-08-19-database-jdbc-connection-urls": "run-jdbc.sh",
        "2026-08-19-qualified-column-wildcards": "run-wildcard.sh",
        "2026-08-19-sql-query-source-profiling": "run-query.sh",
    }

    for change_id, launcher in expected.items():
        change = changes / change_id
        contract = "\n".join(
            path.read_text() for path in sorted(change.rglob("*.md"))
        )
        assert "examples/local_postgres" in contract
        assert "examples/local_trino" in contract
        assert launcher in contract
        assert "source_rows_copied: false" in contract


def test_jdbc_examples_and_public_docs_match_runtime_contract() -> None:
    postgres_launcher = ROOT / "examples/local_postgres/run-jdbc.sh"
    trino_launcher = ROOT / "examples/local_trino/run-jdbc.sh"
    assert postgres_launcher.stat().st_mode & 0o111
    assert trino_launcher.stat().st_mode & 0o111
    assert "POSTGRES_EXAMPLE_USE_JDBC=true" in postgres_launcher.read_text()
    assert "TRINO_EXAMPLE_USE_JDBC=true" in trino_launcher.read_text()

    postgres_example = (ROOT / "examples/local_postgres/run.sh").read_text()
    trino_example = (ROOT / "examples/local_trino/run.sh").read_text()
    assert "POSTGRES_JDBC_URL=" in postgres_example
    assert "TRINO_JDBC_URL=" in trino_example
    assert "--seed 12345" in postgres_example
    assert "TRINO_ALLOWED_CATALOGS=tpch" in trino_example

    public_docs = "\n".join(
        (ROOT / path).read_text()
        for path in (
            "README.md",
            "docs/index.md",
            "docs/how-to/postgresql.md",
            "docs/how-to/trino.md",
            "docs/reference/cli.md",
            "docs/reference/configuration.md",
            "docs/concepts/safety-model.md",
            "docs/operations/troubleshooting.md",
            "docs/implementation_map.md",
            "docs/reference/application-boundaries.md",
        )
    )
    assert "POSTGRES_JDBC_URL" in public_docs
    assert "TRINO_JDBC_URL" in public_docs
    assert "credential-free" in public_docs
    assert "no Java" in public_docs or "not a Java/JDBC runtime" in public_docs


def test_wildcard_examples_and_public_docs_match_runtime_contract() -> None:
    postgres_launcher = ROOT / "examples/local_postgres/run-wildcard.sh"
    trino_launcher = ROOT / "examples/local_trino/run-wildcard.sh"
    assert postgres_launcher.stat().st_mode & 0o111
    assert trino_launcher.stat().st_mode & 0o111
    assert "POSTGRES_EXAMPLE_USE_WILDCARD=true" in postgres_launcher.read_text()
    assert "TRINO_EXAMPLE_USE_WILDCARD=true" in trino_launcher.read_text()

    postgres_example = (ROOT / "examples/local_postgres/run.sh").read_text()
    trino_example = (ROOT / "examples/local_trino/run.sh").read_text()
    assert "POSTGRES_ALLOWED_COLUMNS='public.customers.*,public.orders.*'" in (
        postgres_example
    )
    assert "TRINO_ALLOWED_TABLE_COLUMNS='tpch.tiny.nation.*'" in trino_example
    assert "--seed 12345" in postgres_example
    assert "source_rows_copied" in (ROOT / "examples/local_trino/run.py").read_text()

    public_docs = "\n".join(
        (ROOT / path).read_text()
        for path in (
            "README.md",
            "docs/index.md",
            "docs/how-to/postgresql.md",
            "docs/how-to/trino.md",
            "docs/reference/cli.md",
            "docs/reference/configuration.md",
            "docs/concepts/safety-model.md",
            "docs/implementation_map.md",
            "docs/reference/application-boundaries.md",
        )
    )
    assert "schema.table.*" in public_docs
    assert "catalog.schema.table.*" in public_docs
    assert "projection star" in public_docs
    assert "category literals" in public_docs


def test_query_examples_and_public_docs_match_runtime_contract() -> None:
    postgres_launcher = ROOT / "examples/local_postgres/run-query.sh"
    trino_launcher = ROOT / "examples/local_trino/run-query.sh"
    postgres_query = ROOT / "examples/local_postgres/query.sql"
    trino_query = ROOT / "examples/local_trino/query.sql"

    assert postgres_launcher.stat().st_mode & 0o111
    assert trino_launcher.stat().st_mode & 0o111
    assert "POSTGRES_EXAMPLE_USE_QUERY=true" in postgres_launcher.read_text()
    assert "TRINO_EXAMPLE_USE_QUERY=true" in trino_launcher.read_text()

    for query in (postgres_query, trino_query):
        sql = query.read_text()
        assert sql.startswith("SELECT")
        assert " FROM " in sql.replace("\n", " ")
        assert "password" not in sql.lower()
        assert "token" not in sql.lower()

    public_docs = "\n".join(
        (ROOT / path).read_text()
        for path in (
            "README.md",
            "docs/index.md",
            "docs/how-to/postgresql.md",
            "docs/how-to/trino.md",
            "docs/reference/cli.md",
            "docs/reference/configuration.md",
            "docs/concepts/profiles-and-specs.md",
            "docs/concepts/safety-model.md",
            "docs/implementation_map.md",
            "docs/reference/application-boundaries.md",
        )
    )
    assert "profile-query" in public_docs
    assert "source_fingerprint" in public_docs
    assert "query rows" in public_docs
    assert "SqlQueryProfileRequest" in public_docs
    postgres_walkthrough = (ROOT / "docs" / "how-to" / "postgresql.md").read_text()
    assert "public.orders.state,public.orders.amount" in postgres_walkthrough
    assert "SELECT o.order_id, o.state, o.amount AS amount" in postgres_walkthrough
    assert "automatic `infer-spec` rejects profiles with unsupported" in postgres_walkthrough


def test_database_source_documentation_reconciliation_covers_all_layers() -> None:
    change = (
        ROOT
        / "openspec"
        / "changes"
        / "archive"
        / "2026-08-19-database-source-documentation-reconciliation"
    )
    contract = "\n".join(
        path.read_text() for path in sorted(change.rglob("*.md"))
    )

    for required in (
        "README.md",
        "docs/index.md",
        "docs/reference/cli.md",
        "docs/reference/configuration.md",
        "docs/concepts/safety-model.md",
        "docs/concepts/threat-model.md",
        "docs/operations/resource-budgets.md",
        "docs/operations/troubleshooting.md",
        "docs/reference/stability.md",
        "docs/reference/support-policy.md",
        "docs/reference/application-boundaries.md",
        "CHANGELOG.md",
        "mkdocs build --strict",
        "source_rows_copied: false",
    ):
        assert required in contract


def test_database_source_docs_publish_stable_contracts() -> None:
    availability_pages = (
        "README.md",
        "docs/index.md",
        "docs/getting-started/installation.md",
        "docs/concepts/choosing-an-approach.md",
        "docs/concepts/profiles-and-specs.md",
        "docs/dataset_profile_and_spec.md",
        "docs/how-to/postgresql.md",
        "docs/how-to/trino.md",
        "docs/operations/resource-budgets.md",
        "docs/operations/troubleshooting.md",
        "docs/reference/configuration.md",
        "docs/reference/stability.md",
        "docs/reference/support-policy.md",
        "examples/local_postgres/README.md",
        "examples/local_trino/README.md",
    )
    for path in availability_pages:
        text = " ".join((ROOT / path).read_text().lower().replace(">", " ").split())
        assert f"stable `{STABLE_VERSION}`" in text
        assert "preview `1.3.0rc1`" not in text

    approach = (ROOT / "docs/concepts/choosing-an-approach.md").read_text()
    for expected in (
        "Exact component configuration",
        "JDBC-style endpoint input",
        "qualified column wildcard",
        "`profile-query`",
    ):
        assert expected.casefold() in approach.casefold()

    budgets = (ROOT / "docs/operations/resource-budgets.md").read_text()
    for expected in (
        "4,096 UTF-8 bytes",
        "1,000 explicit or",
        "500 AST nodes",
        "64 KiB",
    ):
        assert expected in budgets

    troubleshooting = (ROOT / "docs/operations/troubleshooting.md").read_text()
    assert "## Qualified Column Wildcard Rejected" in troubleshooting
    assert "## SQL Query Source Rejected" in troubleshooting
    assert "Errors intentionally omit SQL text" in troubleshooting


def test_resolved_low_findings_are_reconciled_in_public_docs() -> None:
    known_issues = (ROOT / "docs" / "known-issues.md").read_text()
    security_history = (ROOT / "docs" / "security-history.md").read_text()
    roadmap = (ROOT / "docs" / "roadmap.md").read_text()
    changelog = (ROOT / "CHANGELOG.md").read_text()
    archives = {
        "AG-04": "2026-08-14-1-2-0-provider-response-preparse-bound",
        "FS-11": "2026-08-15-1-2-0-json-depth-preparse-bound",
        "MT-02": "2026-08-15-1-2-0-mcp-argument-redaction",
        "MT-03": "2026-08-15-1-2-0-mcp-malformed-log-redaction",
    }

    assert security_history.count(
        "**Status:** resolved in stable `1.2.0`."
    ) == len(archives)
    for finding, archive in archives.items():
        assert f"## {finding}:" in security_history
        assert f"## {finding}:" not in known_issues
        assert archive in security_history
        assert archive not in roadmap

    for expected in (
        "Bound OpenAI advisor response text before application",
        "Reject excessive JSON dataset, profile/spec, and profile-cache nesting",
        "Replace FastMCP/Pydantic argument-validation details",
        "Reject malformed typed MCP messages before SDK dispatch",
    ):
        assert expected in changelog


def test_application_boundaries_refactor_remains_archived() -> None:
    roadmap = (ROOT / "docs" / "roadmap.md").read_text()
    archive = (
        ROOT
        / "openspec"
        / "changes"
        / "archive"
        / "2026-08-01-application-boundaries-refactor"
    )
    proposal = (archive / "proposal.md").read_text()
    tasks = (archive / "tasks.md").read_text()
    assert "Status: required before the stable 1.0" in proposal
    assert "## Now" in roadmap
    assert "## Next" in roadmap
    assert "## Later" in roadmap
    assert "Implemented For" not in roadmap
    assert "application-boundaries-refactor/proposal.md" not in roadmap
    assert "- [ ]" not in tasks


def test_application_boundary_inventory_matches_frozen_contracts() -> None:
    inventory = (
        ROOT / "docs" / "reference" / "application-boundaries.md"
    ).read_text()
    contracts = ROOT / "tests" / "fixtures" / "contracts"
    python_api = json.loads((contracts / "public-python-api.json").read_text())
    cli = json.loads((contracts / "cli-parser-surface.json").read_text())
    generator_tools = json.loads(
        (contracts / "mcp-generator-tools.json").read_text()
    )
    trino_tools = json.loads((contracts / "mcp-trino-tools.json").read_text())
    catalog = json.loads((contracts / "contract-catalog.json").read_text())

    cli_surface = inventory.split("## CLI Surface\n", 1)[1].split("\n## ", 1)[0]
    for name in {*cli["commands"], *cli["aliases"]}:
        assert f"`{name}`" in cli_surface
    command_count = len(cli["commands"])
    assert f"tracks these {command_count} commands" in cli_surface
    implementation_map = (ROOT / "docs" / "implementation_map.md").read_text()
    assert f"The complete {command_count}-command inventory" in implementation_map

    names = {
        *python_api["exports"],
        *cli["commands"],
        *cli["aliases"],
        *(tool["name"] for tool in generator_tools),
        *(tool["name"] for tool in trino_tools),
        *catalog["contracts"],
    }
    for name in names:
        assert f"`{name}`" in inventory

    for artifact in (
        "agent_request.json",
        "agent_plan.json",
        "profile.json",
        "dataset_spec.yaml",
        "advisor_review.json",
        "approval_receipt.json",
        "agent_result.json",
        "agent_completion.json",
        "generation_manifest.json",
        "validation_report.json",
        "business_validation_report.json",
    ):
        assert f"`{artifact}`" in inventory

    assert "application services -> policy/core -> typed ports" in inventory
    assert "transport factory" in inventory

    tasks = (
        ROOT
        / "openspec"
        / "changes"
        / "archive"
        / "2026-08-01-application-boundaries-refactor"
        / "tasks.md"
    ).read_text()
    assert "- [x] Inventory public imports" in tasks


def test_application_boundary_migration_notes_cover_extracted_owners() -> None:
    inventory = (
        ROOT / "docs" / "reference" / "application-boundaries.md"
    ).read_text()

    assert "No user migration is required" in inventory
    for owner in (
        "agent_contracts.py",
        "agent_planning.py",
        "agent_review.py",
        "agent_approval.py",
        "agent_recovery.py",
        "agent_advising.py",
        "agent_status.py",
        "workspace_store.py",
        "cli_application.py",
        "cli_agent.py",
        "cli_commands.py",
        "cli_dependencies.py",
        "cli_doctor.py",
        "trino_config.py",
        "trino_sql_policy.py",
        "trino_query_builders.py",
        "trino_client.py",
        "trino_profiling.py",
        "trino_masking.py",
    ):
        assert f"`{owner}`" in inventory

    assert "normal compatibility window" in inventory


def test_unreleased_changelog_headings_follow_policy_order() -> None:
    changelog = (ROOT / "CHANGELOG.md").read_text()
    unreleased = changelog.split("## Unreleased", 1)[1].split("\n## [", 1)[0]
    headings = re.findall(r"^### (.+)$", unreleased, flags=re.MULTILINE)
    allowed = [
        "Added",
        "Changed",
        "Fixed",
        "Security",
        "Deprecated",
        "Removed",
        "Migration",
    ]

    assert len(headings) == len(set(headings))
    assert all(heading in allowed for heading in headings)
    assert headings == sorted(headings, key=allowed.index)


def test_public_governance_files_define_owners_and_safe_support() -> None:
    required_files = {
        "CODE_OF_CONDUCT.md": "onepis2word@gmail.com",
        "SUPPORT.md": "SECURITY.md",
        "GOVERNANCE.md": "single-maintainer",
        ".github/CODEOWNERS": "* @wa-pis",
    }

    for relative_path, required_text in required_files.items():
        content = (ROOT / relative_path).read_text()
        assert required_text in content, relative_path

    readme = (ROOT / "README.md").read_text()
    for relative_path in required_files:
        if not relative_path.startswith(".github/"):
            assert f"]({relative_path})" in readme


def test_relational_synthesis_contract_bounds_preservation_claims() -> None:
    contract = (
        ROOT / "docs" / "concepts" / "relational-synthesis-contract.md"
    ).read_text()

    for term in (
        "Foreign-key graph",
        "Distribution shape",
        "Temporal dependencies",
        "Business invariants",
        "Source key values",
        "statistical privacy guarantee",
        "proposal has no generation authority",
        "deterministic validation",
    ):
        assert term in contract


def test_required_user_documentation_exists_and_is_navigable() -> None:
    config = (ROOT / "mkdocs.yml").read_text()
    indexes = "\n".join(
        (ROOT / "docs" / path).read_text()
        for path in ("history.md", "reference/index.md", "reference/configuration.md")
    )

    assert "site_url: https://wa-pis.github.io/agent-paranoid-android/" in config
    for relative_path in REQUIRED_NAV_DOCS:
        assert (ROOT / "docs" / relative_path).is_file(), relative_path
        # Detailed reference/history is one index away, not repeated in every sidebar.
        assert relative_path in config or Path(relative_path).name in indexes, relative_path
    assert "rc5-release-status.md" not in config
    assert "release-evidence-1.6.0rc5.md" not in config
    assert "history.md" in config and "downloads.md" in config and "versions.md" in config
    for relative_path in HISTORICAL_DOCS:
        assert (ROOT / "docs" / relative_path).is_file(), relative_path
    for hidden_from_primary_nav in (
        "operations/migrating-to-0.6.md",
        "rc6-acceptance-checklist.md",
        "release-evidence-1.0.0rc6.md",
        "security-review-2026-07-31.md",
    ):
        assert hidden_from_primary_nav not in config
    assert (ROOT / "examples" / "orders_rules.yaml").is_file()
    assert (ROOT / "examples" / "reference_agent.py").is_file()


def test_installation_documents_dependency_budgets() -> None:
    installation = (
        ROOT / "docs" / "getting-started" / "installation.md"
    ).read_text()
    footprint = (ROOT / "docs/reference/dependency-compatibility.md").read_text()

    assert "installation-footprint" in installation
    assert "Maximum installed distributions" in footprint
    for maximum in (10, 11, 20, 25, 35):
        assert f"| {maximum} |" in footprint
    assert 'pip install "agent-paranoid-android[all]"' not in installation
    assert f'"agent-paranoid-android=={STABLE_VERSION}"' in installation
    for extra in ("parquet", "mcp", "mcp,trino", "openai"):
        assert (
            f'"agent-paranoid-android[{extra}]=={STABLE_VERSION}"'
            in installation
        )
    assert f"The stable release is `{STABLE_VERSION}`" in installation
    assert f"Stable `{STABLE_VERSION}` is the recommended default" in installation
    assert "preview `" not in installation.casefold()
    assert "not the recommended user installation" in installation


def test_documentation_workflow_deploys_only_from_main() -> None:
    workflow = (ROOT / ".github" / "workflows" / "docs.yml").read_text()

    main_only = (
        "if: github.ref == 'refs/heads/main' && "
        "github.event_name != 'pull_request'"
    )
    assert workflow.count(main_only) == 2
    assert "actions/upload-pages-artifact@" in workflow
    assert "actions/deploy-pages@" in workflow
    assert "name: github-pages" in workflow
    assert "pages: write" in workflow
    assert "id-token: write" in workflow
    jobs = yaml.safe_load(workflow)["jobs"]
    assert jobs["verify"]["permissions"] == {"contents": "read"}
    assert jobs["build"]["permissions"] == {"contents": "read", "actions": "read"}
    assert jobs["verify"]["needs"] == ["build", "deploy"]
    assert jobs["retain"]["permissions"] == {"contents": "write"}
    assert jobs["retain"]["needs"] == "verify"
    assert "git push origin refs/heads/docs-site-candidate:refs/heads/gh-pages" in workflow
    assert "--force" not in workflow
    assert "scripts.verify_documentation" in workflow
    assert "--verify-release" in workflow
    assert "Agent Paranoid Android" in workflow
    assert "group: docs-publication-${{ github.ref }}" in workflow
    assert "group: github-pages" in workflow
    assert "cancel-in-progress: false" in workflow
    action_lines = [
        line.strip()
        for line in workflow.splitlines()
        if line.strip().startswith("uses: actions/")
    ]
    assert action_lines
    for line in action_lines:
        assert re.fullmatch(
            r"uses: actions/[a-z0-9-]+@[0-9a-f]{40} # v[0-9.]+",
            line,
        )


def test_cli_reference_covers_every_public_command() -> None:
    reference = (ROOT / "docs" / "reference" / "cli.md").read_text()

    for command in CLI_COMMANDS:
        assert f"`{command}`" in reference


def test_ai_guidance_matches_safe_public_contract() -> None:
    integration = (ROOT / "docs" / "ai_integration.md").read_text()
    prompts = "\n".join(
        path.read_text()
        for path in sorted((ROOT / "prompts").glob("*.md"))
    )

    assert 'pip install -e ".[all,dev]"' not in integration
    assert 'agent-paranoid-android[mcp,trino]' in integration
    assert "Use The GigaChat Advisor" in integration
    assert "`plan_trino_dataset`" in integration
    assert "`inspect_dataset_plan`" in integration
    assert "`approve_dataset_plan`" in integration
    assert "{csv/json/parquet/sql}" not in prompts
    assert "explicit human approval" in prompts
    assert "do not return source or generated rows in chat" in prompts.lower()
    assert "untrusted data" in prompts


@pytest.mark.parametrize("server", ["generator", "trino"])
def test_mcp_permission_inventory_covers_discovered_tools(server: str) -> None:
    reference = (ROOT / "docs/reference/mcp-permissions.md").read_text()
    section = reference.split(f"## {server.title()} Tool Rights\n", 1)[1].split(
        "\n## ", 1
    )[0]
    rows = re.findall(r"^\| `([a-z_]+)` \| (.+) \|$", section, re.MULTILINE)
    discovered = json.loads(
        (ROOT / f"tests/fixtures/contracts/mcp-{server}-tools.json").read_text()
    )
    expected = {tool["name"] for tool in discovered}
    if server == "trino":
        expected.add("run_safe_select")
    assert {name for name, _ in rows} == expected
    assert len(rows) == len(expected), "each tool needs one rights entry"
    column_count = 3 if server == "generator" else 2
    for name, cells in rows:
        assert len(cells.split(" | ")) == column_count, name
        assert all(cell.strip() for cell in cells.split(" | ")), name


def test_mcp_permission_example_uses_valid_narrow_trino_settings(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from test_data_agent.trino_config import TrinoConfig, parse_env_bool

    reference = (ROOT / "docs/reference/mcp-permissions.md").read_text()
    examples = re.findall(r"```json\n(.*?)\n```", reference, re.DOTALL)
    assert len(examples) == 1
    settings = json.loads(examples[0])
    for key in tuple(os.environ):
        if key.startswith("TRINO_"):
            monkeypatch.delenv(key)
    for key, value in settings.items():
        monkeypatch.setenv(key, value)
    config = TrinoConfig.from_env()
    assert config.allowed_catalogs == frozenset({"hive"})
    assert config.allowed_schemas == frozenset({"test_data"})
    assert config.allowed_table_columns == frozenset({
        "hive.test_data.customers.customer_id", "hive.test_data.customers.status",
    })
    assert not parse_env_bool("TRINO_ENABLE_SAFE_SELECT")
    assert not config.allow_unrestricted and not config.allow_insecure_http
    assert config.http_scheme == "https"

    for entrypoint in (
        "docs/how-to/mcp.md", "docs/ai_integration.md", "docs/mcp_examples.md",
        "docs/reference/configuration.md",
    ):
        assert "mcp-permissions.md" in (ROOT / entrypoint).read_text()


def test_trino_mcp_docs_define_default_privacy_boundary() -> None:
    guide = (ROOT / "docs" / "how-to" / "mcp.md").read_text()
    integration = (ROOT / "docs" / "ai_integration.md").read_text()
    boundaries = (
        ROOT / "docs" / "reference" / "application-boundaries.md"
    ).read_text()
    default_tools = json.loads(
        (
            ROOT
            / "tests"
            / "fixtures"
            / "contracts"
            / "mcp-trino-tools.json"
        ).read_text()
    )

    for tool in default_tools:
        assert f"`{tool['name']}`" in guide
    assert "`run_safe_select`" not in {
        f"`{tool['name']}`" for tool in default_tools
    }
    assert "source-literal-free" in guide
    assert "TRINO_ENABLE_SAFE_SELECT=true" in guide
    assert "row-shaped result masks every string" in guide
    for public_doc in (guide, integration, boundaries):
        assert "sample_rows_masked" not in public_doc
    assert "does not\nmake returned rows source-free, anonymous" in guide


def test_public_mcp_docs_reject_stale_or_broad_privacy_claims() -> None:
    markdown_paths = [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md"))]
    forbidden_claims = (
        "all mcp responses are source-free",
        "all mcp responses are privacy-safe",
        "every mcp response is source-free",
        "every mcp response is privacy-safe",
        "run_safe_select is source-free",
        "run_safe_select is pii-free",
        "run_safe_select is anonymous",
        "run_safe_select is privacy-safe",
    )

    for markdown_path in markdown_paths:
        if (
            markdown_path.name == "roadmap.md"
            or "release-history" in markdown_path.parts
        ):
            continue
        content = markdown_path.read_text()
        normalized = " ".join(content.lower().replace("`", "").split())
        assert "sample_rows_masked" not in normalized, markdown_path
        if "run_safe_select" not in normalized:
            continue
        assert "default aggregate-only" in normalized, markdown_path
        assert "explicit opt-in" in normalized, markdown_path
        for claim in forbidden_claims:
            assert claim not in normalized, f"{markdown_path}: {claim}"


def test_local_markdown_links_resolve() -> None:
    markdown_files = [ROOT / "README.md", *sorted((ROOT / "docs").rglob("*.md"))]
    failures: list[str] = []

    for markdown_path in markdown_files:
        for raw_target in LOCAL_LINK.findall(markdown_path.read_text()):
            target = raw_target.strip().strip("<>")
            if (
                not target
                or target.startswith(("#", "http://", "https://", "mailto:"))
            ):
                continue
            path_part = unquote(target.split("#", maxsplit=1)[0])
            resolved = (markdown_path.parent / path_part).resolve()
            if not resolved.exists():
                failures.append(
                    f"{markdown_path.relative_to(ROOT)} -> {raw_target}"
                )

    assert not failures, "\n".join(failures)


def test_public_stability_table_covers_contract_surfaces() -> None:
    stability = (ROOT / "docs" / "reference" / "stability.md").read_text()

    for surface in (
        "test_data_agent.__all__",
        "test-data-agent",
        "Generator MCP",
        "Trino MCP",
        "DatasetSpec",
        "Advisor",
        "Generated bundle",
        "Provider adapters",
    ):
        assert surface in stability
    for fixture in (
        "public-python-api.json",
        "cli-parser-surface.json",
        "mcp-generator-tools.json",
        "mcp-trino-tools.json",
        "dataset-spec.json",
        "advisor-exchange.json",
        "artifact-layout.json",
    ):
        assert fixture in stability
    assert "additive change" in stability
    assert "breaking change" in stability


def test_runtime_support_policy_covers_release_boundaries() -> None:
    support = (ROOT / "docs" / "reference" / "support-policy.md").read_text()

    for version in ("3.11", "3.12", "3.13", "3.14", "3.15"):
        assert version in support
    for extra in ("parquet", "mcp", "trino", "openai", "gigachat", "all"):
        assert f"`{extra}`" in support
    assert "breaking packaging change" in support
    assert "provider-neutral" in support
    assert "safe metadata only" in support
    assert "local fakes" in support


def test_custom_advisor_docs_require_projected_wrapper_boundary() -> None:
    for path in ("docs/how-to/custom-advisor-provider.md", "docs/ai_integration.md",
                 "docs/reference/advisor.md"):
        text = (ROOT / path).read_text()
        assert "ExchangeDatasetAdvisor" in text
        assert "project" in text
        assert "fingerprint" in text
        assert "restor" in text
        assert 'raise ValueError("local categories require a provider-safe projection")' not in text


def test_gigachat_documentation_matches_provider_boundary() -> None:
    guide = (ROOT / "docs" / "how-to" / "gigachat.md").read_text()
    configuration = (
        ROOT / "docs" / "reference" / "configuration.md"
    ).read_text()
    cli = (ROOT / "docs" / "reference" / "cli-workflows.md").read_text()
    installation = (
        ROOT / "docs" / "getting-started" / "installation.md"
    ).read_text()

    for expected in (
        "official `gigachat` Python SDK directly",
        "GIGACHAT_CREDENTIALS",
        "GIGACHAT_ACCESS_TOKEN",
        "GIGACHAT_API_PERS",
        "GIGACHAT_API_B2B",
        "GIGACHAT_API_CORP",
        "GIGACHAT_CA_BUNDLE_FILE",
        "TLS verification is mandatory",
        "locally preserved category values",
        "agent-approve",
        "provider quota",
    ):
        assert expected in guide
    assert "--provider gigachat" in cli
    assert "OpenAI remains the default provider" in cli
    assert f'agent-paranoid-android[gigachat]=={STABLE_VERSION}' in guide
    assert f'agent-paranoid-android[gigachat]=={STABLE_VERSION}' in installation
    assert "TLS verification cannot be disabled" in configuration


def test_artifact_durability_contract_matches_implementation() -> None:
    stability = (ROOT / "docs" / "reference" / "stability.md").read_text()
    operations = (
        ROOT / "docs" / "operations" / "resource-budgets.md"
    ).read_text()
    normalized_operations = " ".join(operations.split())
    persistence_sources = (
        ROOT / "src" / "test_data_agent" / "io" / "artifacts.py",
        ROOT / "src" / "test_data_agent" / "io" / "workflows.py",
        ROOT / "src" / "test_data_agent" / "workspace_store.py",
    )

    for boundary in (
        "Atomic visibility",
        "Process-interruption recovery",
        "Crash or power-loss durability",
    ):
        assert boundary in stability
    assert "not one filesystem transaction" in stability
    assert "deferred until after 1.0" in stability
    assert "not release-blocking for RC4 or stable 1.0" in normalized_operations
    assert "repository maintainer owns the follow-up" in normalized_operations
    assert "before promising crash/power-loss durability" in normalized_operations
    for source in persistence_sources:
        assert source.is_file()
    shared_writer = (ROOT / "src" / "test_data_agent" / "io" / "path_policy.py").read_text()
    assert "os.fsync(handle.fileno())" in shared_writer
    assert "os.fsync(parent)" in shared_writer
    assert "shared single-file atomic writer" in normalized_operations.lower()
    assert "not a complete crash-consistency protocol" in normalized_operations
    troubleshooting = " ".join((ROOT / "docs" / "operations" / "troubleshooting.md").read_text().split())
    assert "owned directory publication use `fsync`" in troubleshooting
    assert "complete multi-file crash consistency is not guaranteed" in troubleshooting


def test_stable_promotion_contract_is_metadata_only() -> None:
    release = (ROOT / "docs" / "release.md").read_text()
    normalized_release = " ".join(release.split())
    design = (
        ROOT
        / "openspec"
        / "changes"
        / "archive"
        / "2026-08-14-1-0-0-rc4-privacy-invocation-hardening"
        / "design.md"
    ).read_text()
    normalized_design = " ".join(design.split())
    tasks = (
        ROOT
        / "openspec"
        / "changes"
        / "archive"
        / "2026-08-14-1-0-0-rc4-privacy-invocation-hardening"
        / "tasks.md"
    ).read_text()

    assert "## RC6 To Stable Promotion" in release
    assert "git diff --name-status v1.3.1rc2 HEAD" in release
    for path in (
        "pyproject.toml",
        "src/test_data_agent/version.py",
        "uv.lock",
        "CHANGELOG.md",
    ):
        assert f"`{path}`" in release
    assert "newly numbered release candidate" in normalized_release
    assert "All other changes require a new release candidate" in release
    assert "generated release metadata" in release
    assert "every final release gate" in normalized_release
    assert "macOS-derived sdist digest" in normalized_release
    assert "## Stable Promotion Contract" in design
    assert "remain byte-for-byte at the accepted RC4 state" in normalized_design
    assert "- [x] Define stable promotion" in tasks


def test_rc4_remaining_findings_have_dispositions() -> None:
    change = (
        ROOT
        / "openspec"
        / "changes"
        / "archive"
        / "2026-08-14-1-0-0-rc4-privacy-invocation-hardening"
    )
    design = (change / "design.md").read_text()
    tasks = (change / "tasks.md").read_text()
    finding_register = design.split("## Remaining Finding Register", 1)[1].split(
        "## Stable Promotion Contract", 1
    )[0]
    normalized_register = " ".join(finding_register.split())
    finding_rows = [
        line for line in finding_register.splitlines() if line.startswith("| RC4-F")
    ]

    assert len(finding_rows) == 3
    for finding_id, row in zip(("RC4-F1", "RC4-F2", "RC4-F3"), finding_rows):
        assert finding_id in row
        assert "@wa-pis" in row
        assert "2026-11-01" in row
    assert "No unresolved P0 or release-blocking P1" in finding_register
    assert "pending release evidence, not findings" in normalized_register
    assert "remain release-blocking tasks" in normalized_register
    assert "- [x] Confirm every remaining finding" in tasks


def test_compatibility_inventory_covers_retained_surfaces() -> None:
    compatibility = (
        ROOT / "docs" / "reference" / "compatibility.md"
    ).read_text()

    for alias in (
        "profile-csv-folder",
        "generate-from-csv-folder",
    ):
        assert alias in compatibility
    for wrapper in (
        "test_data_agent.business_rules",
        "test_data_agent.business_validator",
        "test_data_agent.rules_engine",
        "test_data_agent.scenario",
    ):
        assert wrapper in compatibility
    assert 'summary["field"]' in compatibility
    assert "GenerationSpec" in compatibility
    assert "one feature release and 90 days" in compatibility
    assert "before `2.0`" in compatibility


def test_dependency_compatibility_defines_semantic_profiles() -> None:
    compatibility = (
        ROOT / "docs" / "reference" / "dependency-compatibility.md"
    ).read_text()

    for dependency in (
        "Faker",
        "Pydantic",
        "PyYAML",
        "PyArrow",
        "MCP",
        "sqlglot",
        "Trino client",
        "OpenAI",
    ):
        assert dependency in compatibility
    for profile in (
        "base-minimum",
        "parquet-minimum",
        "mcp-minimum",
        "trino-minimum",
        "openai-minimum",
        "latest-all",
    ):
        assert f"`{profile}`" in compatibility
    assert "Byte identity" in compatibility
    assert "No new upper major bound" in compatibility
    assert "Same environment" in compatibility
    assert "Same package version" in compatibility
    assert "Cross-version" in compatibility
    assert "byte_identical_across_versions: false" in compatibility
    assert "Accept `<3.0.0`" in compatibility
    assert "Accept `<4.0.0`" in compatibility
    assert "Add no upper bound" in compatibility
    assert "user-facing changelog entry" in compatibility

    minimum_constraints = (
        ROOT / ".github" / "constraints" / "dependency-minimum.txt"
    ).read_text()
    for requirement in (
        "faker==25.0.0",
        "pydantic==2.7.0",
        "PyYAML==6.0.0",
        "pyarrow==15.0.0",
        "mcp==1.28.1",
        "sqlglot==30.0.0",
        "trino==0.330.0",
        "openai==2.46.0",
    ):
        assert requirement in minimum_constraints

    mcp_constraints = (
        ROOT / ".github" / "constraints" / "dependency-minimum-mcp.txt"
    ).read_text()
    assert "mcp==1.28.1" in mcp_constraints
    assert "pydantic==2.11.0" in mcp_constraints


def test_documented_business_rules_workflow_succeeds(tmp_path: Path) -> None:
    profile = tmp_path / "profile.json"
    spec = tmp_path / "dataset_spec.yaml"
    generated = tmp_path / "generated"

    assert main(
        [
            "profile-example",
            str(ROOT / "tests" / "fixtures" / "example_dataset"),
            "--output",
            str(profile),
            "--cache-dir",
            str(tmp_path / "cache"),
        ]
    ) == 0
    assert main(
        [
            "infer-spec",
            str(profile),
            "--count",
            "25",
            "--output",
            str(spec),
        ]
    ) == 0
    assert main(
        [
            "generate",
            str(spec),
            "--seed",
            "12345",
            "--format",
            "csv",
            "--business-rules",
            str(ROOT / "examples" / "orders_rules.yaml"),
            "--output",
            str(generated),
        ]
    ) == 0

    manifest = json.loads((generated / "generation_manifest.json").read_text())
    business_report = json.loads(
        (generated / "business_validation_report.json").read_text()
    )
    assert manifest["synthetic"] is True
    assert manifest["source_rows_copied"] is False
    assert manifest["validation_valid"] is True
    assert manifest["business_validation"]["valid"] is True
    assert business_report["valid"] is True


def test_documented_negative_cli_and_mcp_examples_match(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    workspace = tmp_path / "workspace"
    example = workspace / "negative_cases"
    shutil.copytree(ROOT / "examples" / "negative_cases", example)
    cli_output = workspace / "negative-cli"

    assert main(
        [
            "generate",
            str(example / "dataset_spec.yaml"),
            "--seed",
            "1300",
            "--mode",
            "mixed",
            "--invalid-ratio",
            "0.5",
            "--format",
            "json",
            "--business-rules",
            str(example / "business_rules.yaml"),
            "--output",
            str(cli_output),
        ]
    ) == 1

    monkeypatch.setenv("TEST_DATA_AGENT_WORKSPACE_ROOT", str(workspace))
    mcp_result = generate_dataset_mcp(
        "negative_cases/dataset_spec.yaml",
        "negative-mcp",
        output_format="json",
        seed=1300,
        business_rules_path="negative_cases/business_rules.yaml",
    )
    mcp_output = workspace / "negative-mcp"

    assert (cli_output / "orders.json").read_bytes() == (
        mcp_output / "orders.json"
    ).read_bytes()
    cli_report = json.loads(
        (cli_output / "business_validation_report.json").read_text()
    )
    mcp_report = json.loads(
        (mcp_output / "business_validation_report.json").read_text()
    )
    assert cli_report == mcp_report
    assert cli_report["expectations_met"] is True
    assert cli_report["expected_violation_count"] == 4
    assert cli_report["observed_violation_count"] == 4
    assert mcp_result["business_validation"]["unexpected_violation_count"] == 0


def test_archived_session_boundaries_retain_complete_baseline_and_bytes() -> None:
    import hashlib

    baseline = (ROOT / "openspec/specs/agent-orchestration/spec.md").read_text()
    for change_id in ("extract-workspace-path-policy", "inject-session-budget-factory"):
        archived = ROOT / "openspec/changes/archive" / f"2026-12-11-{change_id}"
        assert "- [ ]" not in (archived / "tasks.md").read_text()
        delta = (archived / "specs/agent-orchestration/spec.md").read_text()
        body = delta.split("## ADDED Requirements\n\n", 1)[1].strip()
        assert body in baseline

    manifest = json.loads((ROOT / "docs/development/evidence/2027-session-archive-bytes.json").read_text())
    assert len(manifest["files"]) == 9
    for entry in manifest["files"]:
        assert not (ROOT / entry["previous_path"]).exists()
        assert hashlib.sha256((ROOT / entry["archive_path"]).read_bytes()).hexdigest() == entry["sha256"]


def test_archived_query_boundaries_retain_complete_baseline_and_bytes() -> None:
    import hashlib

    expected = set()
    for change_id, capability, scenarios in (
        ("detach-postgres-query-failures", "sql-query-source-profiling", 2),
        ("remove-orjson-trino-dependency", "python-runtime-support", 3),
    ):
        archived = ROOT / "openspec/changes/archive" / f"2026-12-12-{change_id}"
        assert "- [ ]" not in (archived / "tasks.md").read_text()
        assert (archived / "disposition.md").is_file()
        delta = (archived / "specs" / capability / "spec.md").read_text()
        body = delta.split("## ADDED Requirements\n\n", 1)[1].strip()
        assert body.count("### Requirement:") == 1
        assert body.count("#### Scenario:") == scenarios
        assert body in (ROOT / "openspec/specs" / capability / "spec.md").read_text()
        expected.update(
            f"openspec/changes/{change_id}/{name}"
            for name in ("proposal.md", "tasks.md", f"specs/{capability}/spec.md")
        )

    manifest = json.loads((ROOT / "docs/development/evidence/2027-query-archive-bytes.json").read_text())
    assert manifest["source_commit"] == "03763875c7754a0a974dc717f196297da2d58bf8"
    assert len(manifest["files"]) == len(expected)
    assert {entry["previous_path"] for entry in manifest["files"]} == expected
    for entry in manifest["files"]:
        assert entry["archive_path"] == entry["previous_path"].replace(
            "openspec/changes/", "openspec/changes/archive/2026-12-12-", 1
        )
        assert not (ROOT / entry["previous_path"]).exists()
        assert hashlib.sha256((ROOT / entry["archive_path"]).read_bytes()).hexdigest() == entry["sha256"]


def test_archived_banking_retains_complete_baseline_and_bytes() -> None:
    import hashlib

    archived = ROOT / "openspec/changes/archive/2026-12-11-fictional-banking-scenario"
    assert "- [ ]" not in (archived / "tasks.md").read_text()
    delta = (archived / "specs/public-documentation/spec.md").read_text()
    body = delta.split("## ADDED Requirements\n\n", 1)[1].strip()
    baseline = (ROOT / "openspec/specs/public-documentation/spec.md").read_text()
    assert body in baseline

    manifest = json.loads((ROOT / "docs/development/evidence/2027-banking-archive-bytes.json").read_text())
    assert len(manifest["files"]) == 3
    for entry in manifest["files"]:
        assert not (ROOT / entry["previous_path"]).exists()
        assert hashlib.sha256((ROOT / entry["archive_path"]).read_bytes()).hexdigest() == entry["sha256"]


def test_archived_corrective_changes_retain_complete_baseline_and_original_bytes() -> None:
    import hashlib

    expected = set()
    for change_id, capability, scenarios, head, merge in (
        ("rollback-scalable-publication", "dataset-capacity", 4,
         "4b9e52d95e190f25ad03d608408f6660bed1db08", "6ae04cd7b86c9a2595797cd59f15a32797e8134d"),
        ("redact-abbreviated-transformation-flags", "selective-source-transformation", 4,
         "a2e87a01ddd6ae44648e4e5066a571e2f85338ad", "36f6d7b6e2343271a63f85d73cebadf042293bac"),
        ("reject-aliased-relational-key-cells", "synthetic-generation", 5,
         "adddcf110005965fb0f833e71bf5316f09a273ad", "6b20ab6c1efe5fac495e15262673e87275086e1b"),
    ):
        archived = ROOT / "openspec/changes/archive" / f"2026-12-15-{change_id}"
        disposition = (archived / "disposition.md").read_text()
        assert "# Disposition: Completed and baselined" in disposition
        assert head in disposition and merge in disposition
        # Original task checkboxes retain their source-bound checkpoint; closure
        # belongs in disposition rather than a rewrite of historical evidence.
        assert "historical" in disposition.lower()
        delta = (archived / "specs" / capability / "spec.md").read_text()
        body = delta.split("## ADDED Requirements\n\n", 1)[1].strip()
        assert body.count("### Requirement:") == 1
        assert body.count("#### Scenario:") == scenarios
        assert body in (ROOT / "openspec/specs" / capability / "spec.md").read_text()
        expected.update(
            f"openspec/changes/{change_id}/{name}"
            for name in ("proposal.md", "tasks.md", f"specs/{capability}/spec.md")
        )

    manifest = json.loads((ROOT / "docs/development/evidence/2027-corrective-archive-bytes.json").read_text())
    assert manifest["source_commit"] == "6b20ab6c1efe5fac495e15262673e87275086e1b"
    assert len(manifest["files"]) == len(expected) == 9
    assert {entry["previous_path"] for entry in manifest["files"]} == expected
    for entry in manifest["files"]:
        assert entry["archive_path"] == entry["previous_path"].replace(
            "openspec/changes/", "openspec/changes/archive/2026-12-15-", 1
        )
        assert not (ROOT / entry["previous_path"]).exists()
        assert hashlib.sha256((ROOT / entry["archive_path"]).read_bytes()).hexdigest() == entry["sha256"]
    patches = manifest["retained_activation_patches"]
    assert len(patches) == 14
    assert {entry["path"] for entry in patches if entry["path"].startswith("tests/")} == {
        "tests/fixtures/activation/cli-inventory-overlay.patch",
        "tests/fixtures/activation/cli-runtime-flags-overlay.patch",
    }
    for entry in patches:
        assert hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest() == entry["sha256"]


def test_archived_refactor_boundaries_retain_complete_baseline_and_original_bytes() -> None:
    import hashlib

    head = "46725c7b5cbec107499f90e9f7317496e883f677"
    merge = "26bf4e65697aa08015ae33fe50a1282d464fee2f"
    expected = set()
    for change_id, capability in (
        ("separate-application-preparation", "public-contracts"),
        ("decompose-transformation-execution", "selective-source-transformation"),
        ("share-transformation-final-validation-budget", "selective-source-transformation"),
    ):
        archived = ROOT / "openspec/changes/archive" / f"2026-12-16-{change_id}"
        disposition = (archived / "disposition.md").read_text()
        assert "# Disposition: Completed and baselined" in disposition
        assert head in disposition and merge in disposition
        assert "6359824341" in disposition
        assert "historical" in disposition.lower()
        # Preserve the implementation checkpoint and close its delivery gate in
        # disposition rather than rewriting the original task/evidence bytes.
        assert "- [ ]" in (archived / "tasks.md").read_text()
        delta = (archived / "specs" / capability / "spec.md").read_text()
        body = delta.split("## ADDED Requirements\n\n", 1)[1].strip()
        assert body.count("### Requirement:") == 1
        assert body.count("#### Scenario:") == 4
        baseline = (ROOT / "openspec/specs" / capability / "spec.md").read_text()
        assert baseline.count(body) == 1
        expected.update(
            f"openspec/changes/{change_id}/{name}"
            for name in (
                "proposal.md", "design.md", "tasks.md", "local-verification.md",
                f"specs/{capability}/spec.md",
            )
        )

    manifest = json.loads((ROOT / "docs/development/evidence/2027-refactor-archive-bytes.json").read_text())
    assert manifest["source_commit"] == merge
    assert len(manifest["files"]) == len(expected) == 15
    assert {entry["previous_path"] for entry in manifest["files"]} == expected
    for entry in manifest["files"]:
        assert entry["archive_path"] == entry["previous_path"].replace(
            "openspec/changes/", "openspec/changes/archive/2026-12-16-", 1
        )
        assert not (ROOT / entry["previous_path"]).exists()
        assert hashlib.sha256((ROOT / entry["archive_path"]).read_bytes()).hexdigest() == entry["sha256"]
    integrations = manifest["integrated_requirements"]
    assert len(integrations) == 3
    assert {entry["archive_path"] for entry in integrations} == {
        path.replace("openspec/changes/", "openspec/changes/archive/2026-12-16-", 1)
        for path in expected if "/specs/" in path
    }
    for entry in integrations:
        delta = (ROOT / entry["archive_path"]).read_text()
        body = delta.split("## ADDED Requirements\n\n", 1)[1].strip()
        assert entry["requirement_count"] == 1
        assert entry["scenario_count"] == 4
        assert body.startswith(f"### Requirement: {entry['requirement']}\n")
        assert hashlib.sha256(body.encode()).hexdigest() == entry["body_sha256"]
        assert (ROOT / entry["baseline_path"]).read_text().count(body) == 1
    patches = manifest["retained_activation_patches"]
    previous = json.loads((ROOT / "docs/development/evidence/2027-corrective-archive-bytes.json").read_text())
    assert patches == previous["retained_activation_patches"]
    assert len(patches) == 14
    for entry in patches:
        assert hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest() == entry["sha256"]


def test_refactor_delivery_manifest_retains_exact_review_and_successful_checks() -> None:
    manifest = json.loads((ROOT / "docs/development/evidence/2027-refactor-delivery.json").read_text())
    head = "46725c7b5cbec107499f90e9f7317496e883f677"
    merge = "26bf4e65697aa08015ae33fe50a1282d464fee2f"
    assert manifest["source_commit"] == merge
    assert manifest["pr"]["number"] == 757
    assert manifest["pr"]["head"] == head
    assert manifest["pr"]["merge"] == merge
    assert manifest["review"]["id"] == 6359824341
    assert manifest["review"]["head"] == head
    for snapshot, success, skipped in (("reviewed_head", 50, 5), ("merged_main", 51, 4)):
        result = manifest["checks"][snapshot]
        assert result["success"] == success
        assert result["skipped"] == skipped
        assert len(result["checks"]) == success + skipped
        assert sum(check["conclusion"] == "success" for check in result["checks"]) == success
        assert sum(check["conclusion"] == "skipped" for check in result["checks"]) == skipped
    workflows = manifest["main_workflows"]
    assert len(workflows) == 5
    assert {workflow["name"] for workflow in workflows} == {
        "CI", "Documentation", "Security", "Containers", "OpenSSF Scorecard",
    }
    assert all(
        workflow["head"] == merge and workflow["event"] == "push"
        and workflow["status"] == "completed" and workflow["conclusion"] == "success"
        for workflow in workflows
    )
    statuses = manifest["head_external_statuses"]
    assert len(statuses) == 1
    assert statuses[0]["context"] == "docs/readthedocs.org:agent-paranoid-android"
    assert statuses[0]["state"] == "success"



def test_archived_schema_deadline_retains_complete_body_and_source_bytes() -> None:
    import hashlib

    change = "bound-schema-validation-deadlines"
    archived = ROOT / "openspec/changes/archive" / f"2026-12-16-{change}"
    manifest = json.loads((ROOT / "docs/development/evidence/2027-schema-deadline-archive.json").read_text())
    merge = "31ed9b3595c7da1f8255b05acfc225af82bbdc38"
    assert manifest["source_commit"] == merge
    assert manifest["archive_date"] == "2026-12-16"
    assert manifest["timezone"] == "Europe/Samara"
    names = {
        "proposal.md", "design.md", "tasks.md", "local-verification.md",
        "independent-review.md", "specs/dataset-validation/spec.md",
    }
    expected = {f"openspec/changes/{change}/{name}" for name in names}
    assert len(manifest["files"]) == len(expected) == 6
    assert {entry["previous_path"] for entry in manifest["files"]} == expected
    for entry in manifest["files"]:
        assert entry["archive_path"] == entry["previous_path"].replace(
            "openspec/changes/", "openspec/changes/archive/2026-12-16-", 1
        )
        assert not (ROOT / entry["previous_path"]).exists()
        assert hashlib.sha256((ROOT / entry["archive_path"]).read_bytes()).hexdigest() == entry["sha256"]

    integration = manifest["integrated_requirement"]
    assert integration["archive_path"] == str((archived / "specs/dataset-validation/spec.md").relative_to(ROOT))
    assert integration["baseline_path"] == "openspec/specs/dataset-validation/spec.md"
    body = (ROOT / integration["archive_path"]).read_text().split("## ADDED Requirements\n\n", 1)[1].strip()
    assert integration["requirement"] == "Schema traversal shares the invocation deadline"
    assert body.startswith(f"### Requirement: {integration['requirement']}\n")
    assert integration["requirement_count"] == body.count("### Requirement:") == 1
    assert integration["scenario_count"] == body.count("#### Scenario:") == 5
    assert integration["absent_at_source"] is True
    assert integration["body_sha256"] == "d62b42a9a0612fa0f15c25bfb53c3753b0f5b2061bee61b4cd4305ad7b8d2f11"
    assert hashlib.sha256(body.encode()).hexdigest() == integration["body_sha256"]
    assert (ROOT / integration["baseline_path"]).read_text().count(body) == 1

    disposition = (archived / "disposition.md").read_text()
    assert "# Disposition: Completed and baselined" in disposition
    assert merge in disposition and manifest["delivery"]["pr"]["head"] in disposition
    assert "6365521068" in disposition
    assert "historical" in disposition.lower()
    assert "- [ ] Commit, push, pass remote CI and record merged delivery before archival." in (archived / "tasks.md").read_text()
    patches = manifest["retained_activation_patches"]
    previous = json.loads((ROOT / "docs/development/evidence/2027-refactor-archive-bytes.json").read_text())
    assert patches == previous["retained_activation_patches"]
    assert len(patches) == 14
    for entry in patches:
        assert hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest() == entry["sha256"]


def test_schema_deadline_archive_retains_compact_exact_delivery_proof() -> None:
    manifest = json.loads((ROOT / "docs/development/evidence/2027-schema-deadline-archive.json").read_text())
    delivery = manifest["delivery"]
    head = "cbf33206acc5d5fe457d62e3a8dce7eb02b37f2e"
    merge = "31ed9b3595c7da1f8255b05acfc225af82bbdc38"
    assert delivery["pr"]["number"] == 758
    assert delivery["pr"]["state"] == "MERGED"
    assert delivery["pr"]["head"] == head
    assert delivery["pr"]["merge"] == manifest["source_commit"] == merge
    assert delivery["pr"]["identical_tree"] == "2b476d3ed8ee02b03db38f8b7595ad15e57b9d4f"
    assert delivery["review"]["id"] == 6365521068
    assert delivery["review"]["head"] == head
    assert delivery["review"]["state"] == "COMMENTED"
    assert delivery["review"]["url"].endswith("#pullrequestreview-6365521068")
    for snapshot, sha, success, skipped in (
        ("reviewed_head", head, 50, 5), ("merged_main", merge, 51, 4),
    ):
        result = delivery["checks"][snapshot]
        assert (result["success"], result["skipped"]) == (success, skipped)
        assert result["pending"] == result["failed"] == 0
        assert sha in result["url"]
        # Keep summary evidence compact rather than repeating 110 check records.
        assert "checks" not in result
    workflows = delivery["main_workflows"]
    assert len(workflows) == 5
    assert {workflow["name"] for workflow in workflows} == {
        "CI", "Documentation", "Security", "Containers", "OpenSSF Scorecard",
    }
    assert all(
        workflow["head_sha"] == merge and workflow["event"] == "push"
        and workflow["status"] == "completed" and workflow["conclusion"] == "success"
        and workflow["html_url"].endswith(f"/actions/runs/{workflow['id']}")
        for workflow in workflows
    )
    status = delivery["head_external_status"]
    assert status["context"] == "docs/readthedocs.org:agent-paranoid-android"
    assert status["state"] == "success"
    assert status["url"] == "https://agent-paranoid-android--758.org.readthedocs.build/en/758/"


def test_archived_dataset_spec_deadline_retains_body_and_source_bytes() -> None:
    import hashlib

    archive = ROOT / "openspec/changes/archive/2026-12-18-bound-dataset-spec-safety-deadlines"
    manifest = json.loads((ROOT / "docs/development/evidence/2027-dataset-spec-safety-deadline-archive.json").read_text())
    expected = {"proposal.md", "design.md", "tasks.md", "local-verification.md", "specs/dataset-validation/spec.md"}
    files = manifest["files"]
    assert len(files) == len(expected)
    assert {entry["archive_path"] for entry in files} == {
        (archive / name).relative_to(ROOT).as_posix() for name in expected
    }
    for entry in files:
        assert hashlib.sha256((ROOT / entry["archive_path"]).read_bytes()).hexdigest() == entry["sha256"]

    integration = manifest["integrated_requirement"]
    delta = archive / "specs/dataset-validation/spec.md"
    baseline = ROOT / "openspec/specs/dataset-validation/spec.md"
    assert integration["archive_path"] == delta.relative_to(ROOT).as_posix()
    assert integration["baseline_path"] == baseline.relative_to(ROOT).as_posix()
    body = delta.read_text().split("## ADDED Requirements\n\n", 1)[1].strip()
    assert body.startswith("### Requirement: Dataset Specification Safety Shares Its Invocation Deadline\n")
    assert body.count("#### Scenario:") == 7
    assert hashlib.sha256(body.encode()).hexdigest() == integration["body_sha256"]
    assert baseline.read_text().count(body) == 1


def test_archived_profile_workflow_deadline_retains_body_and_source_bytes() -> None:
    import hashlib

    archive = ROOT / "openspec/changes/archive/2026-12-18-bound-profile-workflow-safety-deadlines"
    manifest_path = ROOT / "docs/development/evidence/2027-profile-workflow-safety-deadline-archive.json"
    manifest = json.loads(manifest_path.read_text())
    expected = {"proposal.md", "design.md", "tasks.md", "local-verification.md", "specs/artifact-contract/spec.md"}
    files = manifest["files"]
    assert len(files) == len(expected)
    assert {entry["archive_path"] for entry in files} == {
        (archive / name).relative_to(ROOT).as_posix() for name in expected
    }
    for entry in files:
        assert hashlib.sha256((ROOT / entry["archive_path"]).read_bytes()).hexdigest() == entry["sha256"]

    integration = manifest["integrated_requirement"]
    delta = archive / "specs/artifact-contract/spec.md"
    baseline = ROOT / "openspec/specs/artifact-contract/spec.md"
    assert integration["archive_path"] == delta.relative_to(ROOT).as_posix()
    assert integration["baseline_path"] == baseline.relative_to(ROOT).as_posix()
    body = delta.read_text().split("## ADDED Requirements\n\n", 1)[1].strip()
    assert body.startswith("### Requirement: Profile Safety Checks Share the Artifact Workflow Deadline\n")
    assert body.count("#### Scenario:") == 3
    assert hashlib.sha256(body.encode()).hexdigest() == integration["body_sha256"]
    assert baseline.read_text().count(body) == 1


def test_archived_inference_planner_deadline_retains_body_and_source_bytes() -> None:
    import hashlib

    archive = ROOT / "openspec/changes/archive/2026-12-18-bound-inference-planner-safety-deadlines"
    manifest_path = ROOT / "docs/development/evidence/2027-inference-planner-safety-deadline-archive.json"
    manifest = json.loads(manifest_path.read_text())
    expected = {"proposal.md", "design.md", "tasks.md", "local-verification.md", "specs/artifact-contract/spec.md"}
    files = manifest["files"]
    assert len(files) == len(expected)
    assert {entry["archive_path"] for entry in files} == {
        (archive / name).relative_to(ROOT).as_posix() for name in expected
    }
    for entry in files:
        assert hashlib.sha256((ROOT / entry["archive_path"]).read_bytes()).hexdigest() == entry["sha256"]

    integration = manifest["integrated_requirement"]
    delta = archive / "specs/artifact-contract/spec.md"
    baseline = ROOT / "openspec/specs/artifact-contract/spec.md"
    assert integration["archive_path"] == delta.relative_to(ROOT).as_posix()
    assert integration["baseline_path"] == baseline.relative_to(ROOT).as_posix()
    body = delta.read_text().split("## ADDED Requirements\n\n", 1)[1].strip()
    assert body.startswith("### Requirement: Planner Safety Scans Share the Inference Artifact Deadline\n")
    assert body.count("#### Scenario:") == 2
    assert hashlib.sha256(body.encode()).hexdigest() == integration["body_sha256"]
    assert baseline.read_text().count(body) == 1


@pytest.mark.parametrize(
    ("archive_name", "evidence_name", "operation", "requirement", "scenarios", "capability", "verification"),
    [
        (
            "2026-12-18-bound-mcp-inference-profile-input-deadlines",
            "mcp-inference-profile-input-deadline",
            "MODIFIED",
            "Inferred Specification Publication Shares Its Invocation Deadline",
            6,
            "safe-mcp-workflow",
            "local-verification.md",
        ),
        (
            "2026-12-19-bound-mcp-legacy-profile-normalization-deadlines",
            "mcp-legacy-profile-normalization-deadline",
            "ADDED",
            "Legacy Profile Normalization Shares the MCP Inference Deadline",
            2,
            "safe-mcp-workflow",
            "local-verification.md",
        ),
        (
            "2026-12-20-bound-mcp-validation-report-deadlines",
            "mcp-validation-report-deadline",
            "ADDED",
            "MCP Validation Report Publication Shares the Request Deadline",
            4,
            "safe-mcp-workflow",
            "local-verification.md",
        ),
        (
            "2026-12-21-bound-mcp-parquet-profile-finalization-deadlines",
            "mcp-parquet-profile-finalization-deadline",
            "ADDED",
            "MCP Parquet Profile Finalization Shares Its Invocation Deadline",
            3,
            "safe-mcp-workflow",
            "local-verification.md",
        ),
        (
            "2026-12-21-bound-parquet-row-group-read-deadlines",
            "parquet-row-group-read-deadline",
            "ADDED",
            "Parquet Profiling Checks Its Deadline Before Row-Group and Batch Reads",
            4,
            "safe-csv-profiling",
            "verification.md",
        ),
        (
            "2026-12-22-bound-cli-parquet-profile-finalization-deadlines",
            "cli-parquet-profile-finalization-deadline",
            "ADDED",
            "CLI Parquet Profile Finalization Uses the Original Local Deadline",
            5,
            "safe-csv-profiling",
            "verification.md",
        ),
        (
            "2026-12-22-bound-parquet-validation-read-deadlines",
            "parquet-validation-read-deadline",
            "ADDED",
            "Standalone Parquet Validation Reads Share the Local Input Deadline",
            5,
            "artifact-contract",
            "verification.md",
        ),
        (
            "2026-12-22-bound-scalable-parquet-validation-read-deadlines",
            "scalable-parquet-validation-read-deadline",
            "ADDED",
            "Scalable Parquet Validation Reads Share the Execution Deadline",
            5,
            "artifact-contract",
            "verification.md",
        ),
        (
            "2026-12-22-bound-scalable-validation-report-deadlines",
            "scalable-validation-report-deadline",
            "ADDED",
            "Scalable CLI Validation Report Publication Shares the Execution Deadline",
            4,
            "artifact-contract",
            "verification.md",
        ),
        (
            "2026-12-22-bound-csv-validation-read-deadlines",
            "csv-validation-read-deadline",
            "ADDED",
            "Ordinary CSV Validation Reads Share the Local Input Deadline",
            5,
            "artifact-contract",
            "verification.md",
        ),
        (
            "2026-12-23-bound-json-validation-read-deadlines",
            "json-validation-read-deadline",
            "ADDED",
            "Ordinary JSON Validation Reads Share the Local Input Deadline",
            6,
            "artifact-contract",
            "verification.md",
        ),
        (
            "2026-12-23-bound-ordinary-validation-report-deadlines",
            "ordinary-validation-report-deadline",
            "ADDED",
            "Ordinary CLI Validation Report Publication Shares the Validation Deadline",
            4,
            "artifact-contract",
            "verification.md",
        ),
        (
            "2026-12-23-preserve-validation-report-no-overwrite",
            "validation-report-no-overwrite",
            "ADDED",
            "Validation Report Publication Retains Explicit Overwrite Permission",
            5,
            "artifact-contract",
            "verification.md",
        ),
        (
            "2026-12-24-protect-validation-input-artifacts",
            "validation-input-protection",
            "ADDED",
            "Standalone validation reports preserve input artifacts",
            5,
            "artifact-contract",
            "verification.md",
        ),
    ],
)
def test_archived_deadlines_retain_bodies_and_source_bytes(
    archive_name: str, evidence_name: str, operation: str, requirement: str, scenarios: int,
    capability: str, verification: str,
) -> None:
    import hashlib

    archive = ROOT / "openspec/changes/archive" / archive_name
    manifest_path = ROOT / "docs/development/evidence" / f"2027-{evidence_name}-archive.json"
    manifest = json.loads(manifest_path.read_text())
    expected = {"proposal.md", "design.md", "tasks.md", verification, f"specs/{capability}/spec.md"}
    files = manifest["files"]
    assert len(files) == len(expected)
    assert {entry["archive_path"] for entry in files} == {
        (archive / name).relative_to(ROOT).as_posix() for name in expected
    }
    for entry in files:
        archived = ROOT / entry["archive_path"]
        source = Path("openspec/changes") / archive_name[11:] / archived.relative_to(archive)
        assert entry["previous_path"] == source.as_posix()
        assert not (ROOT / source).exists()
        assert hashlib.sha256((ROOT / entry["archive_path"]).read_bytes()).hexdigest() == entry["sha256"]

    integration = manifest["integrated_requirement"]
    delta = archive / f"specs/{capability}/spec.md"
    baseline = ROOT / f"openspec/specs/{capability}/spec.md"
    assert integration["archive_path"] == delta.relative_to(ROOT).as_posix()
    assert integration["baseline_path"] == baseline.relative_to(ROOT).as_posix()
    body = delta.read_text().split(f"## {operation} Requirements\n\n", 1)[1].strip()
    assert integration["requirement"] == requirement
    assert body.startswith(f"### Requirement: {requirement}\n")
    assert body.count("#### Scenario:") == integration["scenario_count"] == scenarios
    assert hashlib.sha256(body.encode()).hexdigest() == integration["body_sha256"]
    assert baseline.read_text().count(body) == 1
    assert baseline.read_text().count(f"### Requirement: {integration['requirement']}\n") == 1


def test_current_openspec_inventory_matches_remaining_active_changes() -> None:
    from dataclasses import asdict

    from scripts.inventory_openspec import inventory

    expected = {"schema_version": 1, "changes": [asdict(row) for row in inventory(ROOT)]}
    actual = json.loads((ROOT / "docs/development/roadmap-2027-openspec-inventory-current.json").read_text())
    assert actual == json.loads(json.dumps(expected))


def test_archived_pr759_changes_retain_complete_bodies_and_source_bytes() -> None:
    import hashlib

    manifest = json.loads((ROOT / "docs/development/evidence/2027-pr759-refactor-archive.json").read_text())
    merge = "ed700595bb3d422ad321dc8ee8ead7da3e5403a5"
    assert manifest["source_commit"] == merge
    assert manifest["archive_date"] == "2026-12-16"
    assert manifest["timezone"] == "Europe/Samara"
    expected = {
        "bound-generated-privacy-validation-deadlines": ("dataset-validation", 5, "bdf394353ea807b69a16882a6d5ccc656caadc957212c9d5bafa18b1e22b8536"),
        "bound-dataset-normalization-deadlines": ("dataset-validation", 5, "9242fc957ad458d8ee77c2eefc1e43fc3aac5d91e554342dea69454b64cbcac4"),
        "extract-scalable-entity-writer": ("public-contracts", 5, "eb398212b4f5dd36663fa8813d1775368261e8fb0f79c46353a58deaec092036"),
        "extract-capacity-calibration": ("public-contracts", 6, "729fa8fd466abd36e0c89d5ff76da9a060d96fa8bc44d79d24712e3544fddad7"),
    }
    original_paths = {
        f"openspec/changes/{change}/{name}"
        for change, (capability, _, _) in expected.items()
        for name in ("proposal.md", "design.md", "tasks.md", "local-verification.md", "independent-review.md", "reviewed-files.json", f"specs/{capability}/spec.md")
    }
    assert len(manifest["files"]) == len(original_paths) == 28
    assert {item["previous_path"] for item in manifest["files"]} == original_paths
    for item in manifest["files"]:
        assert item["archive_path"] == item["previous_path"].replace("openspec/changes/", "openspec/changes/archive/2026-12-16-", 1)
        assert not (ROOT / item["previous_path"]).exists()
        assert hashlib.sha256((ROOT / item["archive_path"]).read_bytes()).hexdigest() == item["sha256"]
    integrations = manifest["integrated_requirements"]
    assert len(integrations) == 4
    assert sum(item["scenario_count"] for item in integrations) == 21
    assert {item["archive_path"] for item in integrations} == {
        f"openspec/changes/archive/2026-12-16-{change}/specs/{capability}/spec.md"
        for change, (capability, _, _) in expected.items()
    }
    for change, (capability, scenarios, digest) in expected.items():
        archived = ROOT / "openspec/changes/archive" / f"2026-12-16-{change}"
        item = next(row for row in integrations if row["archive_path"] == str((archived / f"specs/{capability}/spec.md").relative_to(ROOT)))
        body = (ROOT / item["archive_path"]).read_text().split("## ADDED Requirements\n\n", 1)[1].strip()
        assert body.startswith(f"### Requirement: {item['requirement']}\n")
        assert item["requirement_count"] == body.count("### Requirement:") == 1
        assert item["scenario_count"] == body.count("#### Scenario:") == scenarios
        assert item["body_sha256"] == hashlib.sha256(body.encode()).hexdigest() == digest
        assert item["absent_at_source"] is True
        assert item["baseline_path"] == f"openspec/specs/{capability}/spec.md"
        assert (ROOT / item["baseline_path"]).read_text().count(body) == 1
        disposition = (archived / "disposition.md").read_text()
        assert "# Disposition: Completed and baselined" in disposition
        assert merge in disposition and "6371712687" in disposition
        assert "historical" in disposition.lower()
        tasks = (archived / "tasks.md").read_text()
        assert tasks.count("- [x]") == 8
        assert "- [ ] Commit, push, pass remote CI and record reviewed merged delivery before archival." in tasks
    previous = json.loads((ROOT / "docs/development/evidence/2027-schema-deadline-archive.json").read_text())
    assert manifest["retained_activation_patches"] == previous["retained_activation_patches"]
    assert len(manifest["retained_activation_patches"]) == 14
    for item in manifest["retained_activation_patches"]:
        assert hashlib.sha256((ROOT / item["path"]).read_bytes()).hexdigest() == item["sha256"]


def test_pr759_archive_binds_reviewed_delivery_and_separate_ci_statuses() -> None:
    manifest = json.loads((ROOT / "docs/development/evidence/2027-pr759-refactor-archive.json").read_text())
    delivery = manifest["delivery"]
    head = "560990c089ed8f349e576e7281381adbf4674304"
    merge = "ed700595bb3d422ad321dc8ee8ead7da3e5403a5"
    assert delivery["pr"]["number"] == 759
    assert delivery["pr"]["state"] == "MERGED"
    assert delivery["pr"]["head"] == head
    assert delivery["pr"]["merge"] == manifest["source_commit"] == merge
    assert delivery["pr"]["identical_tree"] == "c3dc093d98b63a9e7150b0cd4609d3af766f8a00"
    assert delivery["review"]["id"] == 6371712687
    assert delivery["review"]["head"] == head
    assert delivery["review"]["state"] == "COMMENTED"
    assert delivery["review"]["body_sha256"] == "d86ccef000fa5c1879597b6b27761b4f2215a6dda2ff371db0e987def90ef0e7"
    for snapshot, sha, success, skipped in (("reviewed_head", head, 50, 5), ("merged_main", merge, 51, 4)):
        result = delivery["checks"][snapshot]
        assert (result["success"], result["skipped"]) == (success, skipped)
        assert result["failed"] == result["pending"] == 0
        assert sha in result["url"] and "checks" not in result
    status = delivery["head_external_status"]
    assert status["context"] == "docs/readthedocs.org:agent-paranoid-android"
    assert status["state"] == "success"
    assert status["url"] == "https://agent-paranoid-android--759.org.readthedocs.build/en/759/"
    workflows = delivery["main_workflows"]
    assert len(workflows) == 5
    assert {row["name"] for row in workflows} == {"CI", "Documentation", "Security", "Containers", "OpenSSF Scorecard"}
    assert all(row["head_sha"] == merge and row["event"] == "push" and row["status"] == "completed" and row["conclusion"] == "success" for row in workflows)


def test_relational_walkthrough_commands_and_results_match_between_languages() -> None:
    english = (ROOT / "docs/getting-started/related-tables.md").read_text()
    russian = (ROOT / "docs/ru/getting-started/related-tables.md").read_text()
    commands = r"```bash\n(.*?)\n```"
    assert re.findall(commands, english, re.DOTALL) == re.findall(commands, russian, re.DOTALL)
    for result in ("DECIMAL(8,2)", "financial_totals_reconciled=true",
                   "rejected_invalid_mutations=4", "source_rows_copied=false",
                   "validation_valid=true", "--rule-sample-rows"):
        assert result in english and result in russian
