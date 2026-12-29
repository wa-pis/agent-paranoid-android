import json
import re
import stat
import tomllib
from pathlib import Path

import pytest
import yaml

from scripts.check_pypi_artifacts import maturity_classifier_for_version
from scripts.check_release_tag import check_release_tag
from test_data_agent.core.dataset import DATASET_SPEC_SCHEMA_VERSION, DatasetSpec


ROOT = Path(__file__).parent.parent
PROJECT_VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"][
    "version"
]


def test_dataset_spec_schema_matches_pydantic_contract() -> None:
    schema = json.loads((ROOT / "schemas" / "dataset_spec.schema.json").read_text())
    expected = DatasetSpec.model_json_schema(ref_template="#/$defs/{model}")

    assert schema["$schema"] == "https://json-schema.org/draft/2020-12/schema"
    assert schema["$id"].endswith("/schemas/dataset_spec.schema.json")
    assert schema["title"] == "DatasetSpec"
    assert schema["x-schema-version"] == DATASET_SPEC_SCHEMA_VERSION
    assert schema["properties"] == expected["properties"]
    assert schema["$defs"] == expected["$defs"]


def test_project_metadata_uses_public_name_and_stable_cli() -> None:
    metadata = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]

    assert metadata["name"] == "agent-paranoid-android"
    assert metadata["description"] == (
        "Reproducible synthetic test data for CSV and database workflows"
    )
    assert metadata["license"] == "MIT"
    assert "License :: OSI Approved :: MIT License" in metadata["classifiers"]
    maturity_classifiers = [
        classifier
        for classifier in metadata["classifiers"]
        if classifier.startswith("Development Status :: ")
    ]
    assert maturity_classifiers == [maturity_classifier_for_version(PROJECT_VERSION)]
    assert {
        "data-generation",
        "database-testing",
        "postgresql",
        "synthetic-data",
        "test-data",
        "test-fixtures",
        "trino",
    } <= set(metadata["keywords"])
    assert "agent" not in metadata["keywords"]
    assert "mcp" not in metadata["keywords"]
    for version in ("3.11", "3.12", "3.13", "3.14", "3.15"):
        assert (
            f"Programming Language :: Python :: {version}"
            in metadata["classifiers"]
        )
    assert metadata["scripts"]["test-data-agent"] == "test_data_agent.cli:main"
    assert set(metadata["dependencies"]) == {
        "faker>=25.0.0",
        "pydantic>=2.7.0",
        "PyYAML>=6.0.0",
    }
    assert set(metadata["optional-dependencies"]) == {
        "parquet",
        "profiling",
        "mcp",
        "openai",
        "gigachat",
        "trino",
        "postgres",
        "all",
        "dev",
    }
    assert metadata["optional-dependencies"]["mcp"] == ["mcp>=1.28.1,<3.0.0"]
    assert "mcp>=1.28.1,<3.0.0" in metadata["optional-dependencies"]["all"]
    assert metadata["optional-dependencies"]["gigachat"] == [
        "gigachat>=0.2.3,<0.2.5"
    ]
    assert metadata["optional-dependencies"]["profiling"] == [
        "duckdb>=2.0.1,<3.0.0", "pyarrow>=15.0.0",
    ]
    assert "duckdb>=2.0.1,<3.0.0" in metadata["optional-dependencies"]["all"]
    assert metadata["urls"] == {
        "Homepage": "https://github.com/wa-pis/agent-paranoid-android",
        "Repository": "https://github.com/wa-pis/agent-paranoid-android",
        "Documentation": "https://wa-pis.github.io/agent-paranoid-android/",
        "Issues": "https://github.com/wa-pis/agent-paranoid-android/issues",
        "Changelog": "https://github.com/wa-pis/agent-paranoid-android/blob/main/CHANGELOG.md",
        "Release Notes": "https://github.com/wa-pis/agent-paranoid-android/releases",
        "Container Images": "https://github.com/wa-pis/agent-paranoid-android/pkgs/container/agent-paranoid-android-cli",
    }


def test_public_release_artifacts_are_present() -> None:
    required_files = [
        "LICENSE",
        "SECURITY.md",
        "CONTRIBUTING.md",
        "docs/public_release_checklist.md",
        "docs/operations/containers.md",
        ".github/dependabot.yml",
        ".github/release-signers",
        ".github/workflows/ci.yml",
        ".github/workflows/containers.yml",
        ".github/workflows/docs.yml",
        ".github/workflows/publish-pypi.yml",
        ".github/workflows/release-preflight.yml",
        ".github/workflows/release.yml",
        ".github/workflows/scorecard.yml",
        ".github/workflows/security.yml",
        ".dockerignore",
        ".github/PULL_REQUEST_TEMPLATE.md",
        ".github/ISSUE_TEMPLATE/config.yml",
        ".github/ISSUE_TEMPLATE/bug_report.yml",
        ".github/ISSUE_TEMPLATE/feature_request.yml",
        "scripts/check_installed_package.py",
        "scripts/check_release_acceptance.py",
        "scripts/check_release_identity.py",
        "scripts/check_dependency_compatibility.py",
        "scripts/check_pypi_artifacts.py",
        "scripts/verify_pypi_release.py",
        "Dockerfile",
        "compose.yaml",
        "src/test_data_agent/py.typed",
        "uv.lock",
    ]

    for relative_path in required_files:
        assert (ROOT / relative_path).is_file(), relative_path


def test_public_docs_disclose_ai_assisted_development() -> None:
    readme = (ROOT / "README.md").read_text()
    contributing = (ROOT / "CONTRIBUTING.md").read_text()

    assert "## AI-Assisted Development" in readme
    assert "## AI-Assisted Contributions" in contributing
    assert "Do not send production data, raw PII, credentials" in contributing


def test_pypi_readme_starts_with_public_installation() -> None:
    readme = (ROOT / "README.md").read_text()
    recommended = re.search(r"Stable `([^`]+)` is the recommended release\.", readme)

    assert recommended is not None
    assert (
        f'python3 -m pip install "agent-paranoid-android=={recommended.group(1)}"'
        in readme
    )
    assert "PyPI Trusted Publishing" in readme
    assert 'pip install -e ".[dev]"' not in readme


def test_ci_uses_locked_dependencies_and_runs_vulnerability_audit() -> None:
    workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text()

    assert "uv sync --frozen --all-extras" in workflow
    assert "--all-extras --no-emit-project" in workflow
    assert "python -m pip_audit --require-hashes" in workflow
    assert "scripts/check_dependency_licenses.py" in workflow
    assert "python -m mypy" in workflow
    assert "name: Wheel smoke" in workflow
    assert "name: Optional wheel / ${{ matrix.profile }}" in workflow
    assert "scripts/check_installed_package.py" in workflow
    assert "Verify isolated base install and CSV/JSON quickstart" in workflow
    assert "--profile base --wheel" in workflow
    assert "test-data-agent doctor --require-extra \"${{ matrix.profile }}\"" in workflow
    assert "doctor --skip-smoke --require-extra trino" not in workflow
    assert "doctor --skip-smoke --require-extra openai" not in workflow
    jobs = yaml.safe_load(workflow)["jobs"]
    assert jobs["package-optional"]["strategy"]["matrix"]["profile"] == [
        "parquet",
        "profiling",
        "mcp",
        "openai",
        "gigachat",
        "postgres",
        "trino",
    ]
    assert jobs["package-optional"]["strategy"]["fail-fast"] is False
    assert "actions/checkout@v7" not in workflow
    assert "actions/setup-python@v7" not in workflow
    assert "astral-sh/setup-uv@v7" not in workflow


def test_ci_covers_supported_python_versions() -> None:
    workflow = yaml.safe_load(
        (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    )
    jobs = workflow["jobs"]

    assert jobs["quality"]["strategy"]["matrix"]["python-version"] == [
        "3.11",
        "3.12",
        "3.13",
        "3.14",
        "3.15",
    ]
    assert jobs["package-compatibility"]["strategy"]["matrix"][
        "python-version"
    ] == ["3.11", "3.12", "3.13", "3.14", "3.15"]
    assert jobs["package-compatibility"]["name"] == (
        "Wheel compatibility (Python ${{ matrix.python-version }})"
    )
    package_python = next(
        step
        for step in jobs["package"]["steps"]
        if step["name"] == "Set up Python"
    )
    assert package_python["with"]["python-version"] == "3.14"
    optional_python = next(
        step
        for step in jobs["package-optional"]["steps"]
        if step["name"] == "Set up Python"
    )
    assert optional_python["with"]["python-version"] == "${{ matrix.python-version }}"
    assert jobs["package-optional"]["strategy"]["matrix"]["python-version"] == [
        "3.14", "3.15",
    ]
    for name in ("quality", "package-compatibility", "package-optional"):
        assert not jobs[name].get("continue-on-error", False)


def test_documentation_workflow_builds_strict_site() -> None:
    workflow = (ROOT / ".github" / "workflows" / "docs.yml").read_text()

    assert "uv sync --frozen --group docs --extra dev" in workflow
    assert "scripts/check_dependency_licenses.py" in workflow
    assert "mkdocs build --strict" in workflow
    assert "name: documentation-site" in workflow
    assert "permissions:\n  contents: read" in workflow
    assert "persist-credentials: false" in workflow


def test_documentation_parallel_editions_reuse_pinned_uv_executable() -> None:
    workflow = yaml.safe_load(
        (ROOT / ".github" / "workflows" / "docs.yml").read_text()
    )
    steps = workflow["jobs"]["build"]["steps"]
    setup = next(step for step in steps if step["name"] == "Set up uv")
    assert re.fullmatch(r"astral-sh/setup-uv@[0-9a-f]{40}", setup["uses"])
    assert setup["with"]["version"] == "0.11.23"
    editions = next(
        step for step in steps
        if step["name"] == "Exercise parallel host editions without deployment"
    )
    assert steps.index(setup) < steps.index(editions)
    assert editions["run"].splitlines() == [
        "uv run --no-sync playwright install --no-shell chromium",
        "uv run --no-sync python -m scripts.build_readthedocs --output rtd-normal",
        "READTHEDOCS_VERSION_TYPE=external uv run --no-sync python -m scripts.build_readthedocs --output rtd-preview",
    ]


def test_workflow_actions_are_pinned_to_full_commit_shas() -> None:
    action_reference = re.compile(r"^\s*uses:\s*[^@\s]+@([^\s#]+)", re.MULTILINE)
    workflows = sorted((ROOT / ".github" / "workflows").glob("*.yml"))

    assert workflows
    for workflow in workflows:
        references = action_reference.findall(workflow.read_text())
        assert references, workflow
        assert all(re.fullmatch(r"[0-9a-f]{40}", reference) for reference in references), workflow


def test_setup_uv_keeps_cache_pruning_enabled() -> None:
    workflows = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
    setup_steps = [
        step
        for path in workflows
        for job in yaml.safe_load(path.read_text())["jobs"].values()
        for step in job.get("steps", [])
        if step.get("uses", "").startswith("astral-sh/setup-uv@")
    ]
    assert setup_steps
    assert all(step.get("with", {}).get("prune-cache") is True for step in setup_steps)


def test_release_preflight_builds_exact_artifacts_without_publish_permissions() -> None:
    workflow = (
        ROOT / ".github" / "workflows" / "release-preflight.yml"
    ).read_text()

    assert "workflow_dispatch:" in workflow
    assert "permissions:\n  contents: read" in workflow
    assert "CANDIDATE_COMMIT: ${{ inputs.commit }}" in workflow
    assert "fetch-tags: true" in workflow
    assert '[[ "${CANDIDATE_COMMIT}" =~ ^[0-9a-f]{40}$ ]]' in workflow
    assert 'test "$(git rev-parse HEAD^{commit})" = "${CANDIDATE_COMMIT}"' in workflow
    assert "uv run --no-sync scripts/check_release.sh" in workflow
    assert "SOURCE_DATE_EPOCH" in workflow
    assert "uv build --no-build-isolation" in workflow
    assert workflow.index("scripts/check_release.sh") < workflow.index(
        "uv build --no-build-isolation"
    )
    assert "sha256sum dist/*.whl dist/*.tar.gz > dist/ARTIFACT_SHA256" in workflow
    assert "scripts/check_installed_package.py" in workflow
    assert "name: release-preflight-${{ inputs.commit }}" in workflow
    assert "retention-days: 14" in workflow
    for forbidden in (
        "contents: write",
        "id-token: write",
        "packages: write",
        "attestations: write",
        "gh release",
        "pypa/gh-action-pypi-publish",
        "docker push",
    ):
        assert forbidden not in workflow


def test_security_workflow_runs_code_and_secret_scans() -> None:
    workflow = (ROOT / ".github" / "workflows" / "security.yml").read_text()
    codeql_references = re.findall(
        r"github/codeql-action/(?:init|analyze)@([0-9a-f]{40})", workflow
    )

    assert "permissions: {}" in workflow
    assert "github/codeql-action/init@" in workflow
    assert len(codeql_references) == 2
    assert len(set(codeql_references)) == 1
    assert "queries: security-extended" in workflow
    assert "gitleaks/gitleaks-action@" in workflow
    assert "actions/dependency-review-action@" in workflow
    assert "fail-on-severity: moderate" in workflow
    assert "fetch-depth: 0" in workflow
    assert "security-events: write" in workflow


def test_scorecard_workflow_publishes_security_results() -> None:
    workflow = (ROOT / ".github" / "workflows" / "scorecard.yml").read_text()

    assert "permissions: read-all" in workflow
    assert "ossf/scorecard-action@" in workflow
    assert "publish_results: true" in workflow
    assert "security-events: write" in workflow
    assert "id-token: write" in workflow
    assert "github/codeql-action/upload-sarif@" in workflow
    assert "persist-credentials: false" in workflow


def test_container_release_uses_oidc_and_no_stored_signing_key() -> None:
    workflow = (ROOT / ".github" / "workflows" / "containers.yml").read_text()

    assert "permissions:\n  contents: read" in workflow
    assert "packages: write" in workflow
    assert "id-token: write" in workflow
    assert "artifact-metadata: write" in workflow
    assert "actions/attest-build-provenance@" in workflow
    assert "sigstore/cosign-installer@" in workflow
    assert "cosign-release: v3.1.2" in workflow
    assert "cosign sign --yes" in workflow
    assert "cosign verify" in workflow
    assert "private-key" not in workflow
    assert "COSIGN_PASSWORD" not in workflow


def test_exact_commit_gates_can_be_dispatched_without_container_publication() -> None:
    ci_workflow = (ROOT / ".github" / "workflows" / "ci.yml").read_text()
    container_workflow = (
        ROOT / ".github" / "workflows" / "containers.yml"
    ).read_text()

    assert "workflow_dispatch:" in ci_workflow
    assert "workflow_dispatch:" in container_workflow
    assert "permissions:\n  contents: read" in ci_workflow
    assert "permissions:\n  contents: read" in container_workflow
    publish_job = container_workflow.split("\n  publish:\n", maxsplit=1)[1]
    assert "if: startsWith(github.ref, 'refs/tags/')" in publish_job


def test_container_validation_blocks_fixable_high_severity_vulnerabilities() -> None:
    workflow = (ROOT / ".github" / "workflows" / "containers.yml").read_text()

    assert "name: Scan image for release-blocking vulnerabilities" in workflow
    assert "aquasecurity/trivy-action@" in workflow
    assert "image-ref: agent-paranoid-android:${{ matrix.target }}-test" in workflow
    assert "scanners: vuln" in workflow
    assert "severity: HIGH,CRITICAL" in workflow
    assert "ignore-unfixed: true" in workflow
    assert 'exit-code: "1"' in workflow


def test_release_workflow_builds_sbom_and_attests_packages() -> None:
    workflow = (ROOT / ".github" / "workflows" / "release.yml").read_text()

    assert 'tags:\n      - "v*.*.*"' in workflow
    assert "permissions: {}" in workflow
    assert "Verify signed accepted release source" in workflow
    assert "RELEASE_ACCEPTED_COMMIT" in workflow
    assert "scripts/check_release_acceptance.py" in workflow
    assert "scripts/check_release_identity.py" in workflow
    assert "fetch-depth: 0" in workflow
    assert workflow.index("Verify signed accepted release source") < workflow.index(
        "Set up Python"
    )
    assert workflow.index(
        'python3 "${RUNNER_TEMP}/check_release_identity.py"'
    ) < workflow.index(
        'python3 "${RUNNER_TEMP}/check_release_acceptance.py"'
    )
    assert "SOURCE_DATE_EPOCH" in workflow
    assert workflow.index("uv build --no-build-isolation") < workflow.rindex(
        'python3 "${RUNNER_TEMP}/check_release_acceptance.py"'
    )
    assert workflow.rindex(
        'python3 "${RUNNER_TEMP}/check_release_acceptance.py"'
    ) < workflow.index("Attest build provenance")
    assert "scripts/check_release_tag.py" in workflow
    assert "scripts/check_release.sh" in workflow
    assert "uv build --no-build-isolation" in workflow
    assert "scripts/check_installed_package.py" in workflow
    assert "test-data-agent doctor --skip-smoke" in workflow
    assert "--format cyclonedx1.5" in workflow
    assert workflow.count("actions/attest@") == 2
    assert "sbom-path: dist/sbom.cdx.json" in workflow
    assert "id: provenance" in workflow
    assert "${{ steps.provenance.outputs.bundle-path }}" in workflow
    assert "name: Export and verify portable build provenance" in workflow
    assert 'bundle="dist/agent-paranoid-android-${GITHUB_REF_NAME#v}.sigstore.json"' in workflow
    assert '--bundle "${bundle}"' in workflow
    assert "dist/*.sigstore.json" in workflow
    assert workflow.index("Export and verify portable build provenance") < workflow.index(
        "Attest package SBOM"
    )
    assert workflow.index("Attest package SBOM") < workflow.index(
        "Write artifact checksums"
    )
    assert "softprops/action-gh-release@" in workflow
    assert "name: Build and attest distributions" in workflow
    assert "name: Create GitHub Release" in workflow
    assert "prerelease: ${{ contains(github.ref_name, 'rc') }}" in workflow
    assert "make_latest: ${{ contains(github.ref_name, 'rc') && 'false' || 'true' }}" in workflow
    assert "needs: build" in workflow
    assert "actions/download-artifact@" in workflow
    build_job = workflow.split("\n  build:\n", maxsplit=1)[1]
    build_job = build_job.split("\n  release:\n", maxsplit=1)[0]
    assert "contents: read" in build_job
    assert "contents: write" not in build_job
    release_job = workflow.split("\n  release:\n", maxsplit=1)[1]
    release_job = release_job.split("\n  publish-pypi:\n", maxsplit=1)[0]
    assert "contents: write" in release_job
    assert "actions/checkout@" not in release_job
    assert "needs: release" in workflow
    assert "name: Dispatch trusted PyPI workflow" in workflow
    assert "actions: write" in workflow
    assert "gh workflow run publish-pypi.yml" in workflow
    assert '--ref "${RELEASE_TAG}"' in workflow
    assert '--field "tag=${RELEASE_TAG}"' in workflow
    assert "uses: ./.github/workflows/publish-pypi.yml" not in workflow
    assert "files: dist/*" not in workflow
    assert "          path: dist/\n" not in workflow
    assert workflow.count("            dist/SHA256SUMS\n") == 2

    installed_check = (ROOT / "scripts" / "check_installed_package.py").read_text()
    assert "EXPECTED_PROJECT_URLS" in installed_check
    assert "installed wheel is missing project URLs" in installed_check


def test_pypi_workflow_uses_oidc_and_published_release_artifacts() -> None:
    workflow = (ROOT / ".github" / "workflows" / "publish-pypi.yml").read_text()

    assert "workflow_call:" not in workflow
    assert "workflow_dispatch:" in workflow
    assert "Verify signed accepted release source" in workflow
    assert "RELEASE_ACCEPTED_COMMIT" in workflow
    assert "scripts/check_release_acceptance.py" in workflow
    assert "scripts/check_release_identity.py" in workflow
    assert "fetch-depth: 0" in workflow
    assert workflow.index("Verify signed accepted release source") < workflow.index(
        "Download published release distributions"
    )
    assert workflow.index(
        'python3 "${RUNNER_TEMP}/check_release_identity.py"'
    ) < workflow.index(
        'python3 "${RUNNER_TEMP}/check_release_acceptance.py"'
    )
    assert workflow.count(
        'python3 "${RUNNER_TEMP}/check_release_acceptance.py"'
    ) == 2
    assert "environment:\n      name: pypi" in workflow
    assert "attestations: read" in workflow
    assert "contents: read" in workflow
    assert "actions: read" in workflow
    assert "id-token: write" in workflow
    assert "gh release view" in workflow
    assert "gh release download" in workflow
    assert "gh attestation verify" in workflow
    assert '--signer-workflow "${GITHUB_REPOSITORY}/.github/workflows/release.yml"' in workflow
    assert '--source-ref "refs/tags/${RELEASE_TAG}"' in workflow
    assert "--deny-self-hosted-runners" in workflow
    assert 'test "${published_tag}" = "${RELEASE_TAG}"' in workflow
    assert "scripts/check_pypi_artifacts.py" in workflow
    assert "actions/upload-artifact@" in workflow
    assert "actions/download-artifact@" in workflow
    assert "pypa/gh-action-pypi-publish@" in workflow
    assert "password:" not in workflow
    assert "skip-existing:" not in workflow
    assert "print-hash: true" in workflow
    assert "name: Verify public PyPI release" in workflow
    assert "scripts.verify_pypi_release" in workflow
    assert "/tmp/public-package-requirement.txt" in workflow
    assert "--no-emit-project" in workflow
    assert "--requirement /tmp/runtime-requirements.txt" in workflow
    assert "--requirement /tmp/public-package-requirement.txt" in workflow
    assert workflow.count("--require-hashes") == 2
    assert "--no-deps" in workflow
    assert "--index-url https://pypi.org/simple" in workflow
    assert "for attempt in {1..10}; do" in workflow
    assert "PyPI simple index is not ready" in workflow
    assert "/test-data-agent doctor" in workflow
    publish_job = workflow.split("\n  publish:\n", maxsplit=1)[1]
    publish_job = publish_job.split("\n  verify:\n", maxsplit=1)[0]
    assert "needs: prepare" in publish_job
    assert "actions/checkout@" not in publish_job
    assert "\n        run:" not in publish_job


def test_published_release_workflow_verifies_public_artifacts() -> None:
    workflow = (
        ROOT / ".github" / "workflows" / "verify-published-release.yml"
    ).read_text()

    assert "workflow_dispatch:" in workflow
    assert "permissions: {}" in workflow
    assert "scripts/check_release_tag.py" in workflow
    assert "gh release download" in workflow
    assert "mkdir -p /tmp/release-assets/dist" in workflow
    assert (
        "cp /tmp/release-assets/sbom.cdx.json /tmp/release-assets/dist/" in workflow
    )
    bundle_copy = "cp /tmp/release-assets/*.sigstore.json /tmp/release-assets/dist/"
    assert bundle_copy in workflow
    assert "sha256sum --check SHA256SUMS" in workflow
    assert workflow.index(bundle_copy) < workflow.index("sha256sum --check SHA256SUMS")
    assert "gh attestation verify" in workflow
    assert "bundle_count=" in workflow
    assert 'test "${bundle_count}" = "1"' in workflow
    assert "--bundle /tmp/release-assets/*.sigstore.json" in workflow
    assert "GITHUB_STEP_SUMMARY" in workflow
    assert "scripts.verify_pypi_release" in workflow
    assert "--require-hashes" in workflow
    upgrade_step = workflow.split(
        "      - name: Upgrade from public 0.12.0\n", maxsplit=1
    )[1]
    upgrade_step = upgrade_step.split("\n      - name:", maxsplit=1)[0]
    assert "agent-paranoid-android==0.12.0 --hash=sha256:" in upgrade_step
    assert "--index-url https://pypi.org/simple" in upgrade_step
    assert "--only-binary=:all:" in upgrade_step
    assert "--upgrade" in upgrade_step
    assert "-m pip check" in upgrade_step
    assert "test-data-agent --version" in upgrade_step
    assert "test-data-agent doctor" in upgrade_step
    assert "test-data-agent demo" in upgrade_step
    assert 'manifest["source_rows_copied"] is False' in upgrade_step
    assert "Run README quickstart from public wheel" in workflow
    assert 'print(test_data_agent.__version__)' in workflow
    assert '= "${PYPI_VERSION}"' in workflow
    assert "/test-data-agent doctor" in workflow
    assert "/test-data-agent demo" in workflow
    assert "/test-data-agent agent-plan" in workflow
    assert "/test-data-agent agent-review" in workflow
    assert "/test-data-agent agent-approve" in workflow
    assert "--requirement /tmp/runtime-requirements.txt" in upgrade_step
    assert "--requirement /tmp/public-0.12.0-requirement.txt" in upgrade_step
    assert "--requirement /tmp/public-package-requirement.txt" in upgrade_step

    profile_job = workflow.split("  public-install-profiles:\n", maxsplit=1)[1]
    assert "astral-sh/setup-uv@" in profile_job
    assert "uv export" in profile_job
    assert "--requirement \"/tmp/published-${PROFILE}-runtime-requirements.txt\"" in profile_job
    assert "WHEEL_SHA256: ${{ needs.prepare.outputs.wheel_sha256 }}" in profile_job
    assert "--requirement /tmp/public-package-requirement.txt" in profile_job
    assert "/test-data-agent audit-verify" in workflow
    assert 'files("test_data_agent.resources")' in workflow
    assert "audited_mcp_tool" in workflow
    assert "tests/fixtures" not in workflow
    assert "source_rows_copied" in workflow
    assert "wa-pis.github.io/agent-paranoid-android" in workflow
    profile_job = workflow.split("\n  public-install-profiles:\n", maxsplit=1)[1]
    profile_job = profile_job.split("\n  containers:\n", maxsplit=1)[0]
    for requirement in (
        "agent-paranoid-android",
        "agent-paranoid-android[trino]",
        "agent-paranoid-android[mcp]",
        "agent-paranoid-android[mcp,trino]",
        "agent-paranoid-android[parquet]",
        "agent-paranoid-android[profiling]",
        "agent-paranoid-android[openai]",
        "agent-paranoid-android[all]",
    ):
        assert f'requirement: "{requirement}"' in profile_job
    assert "--index-url https://pypi.org/simple" in profile_job
    assert "--only-binary=:all:" in profile_job
    assert "-m pip check" in profile_job
    assert "test-data-agent doctor" in profile_job
    assert "test-data-agent demo --output out/demo" in profile_job
    assert "test-data-agent --version" in profile_job
    assert "install-report.json" in profile_job
    assert "Wheel SHA-256" in profile_job
    assert 'manifest["synthetic"] is True' in profile_job
    assert 'manifest["source_rows_copied"] is False' in profile_job
    assert 'manifest["validation_valid"] is True' in profile_job
    assert "actions/checkout@" in profile_job
    assert "docker buildx imagetools inspect" in workflow
    assert "linux/amd64" in workflow
    assert "linux/arm64" in workflow
    assert "cosign verify" in workflow
    assert "docker pull --platform linux/amd64" in workflow
    assert "-m test_data_agent.container_health" in workflow
    assert workflow.count("image: agent-paranoid-android-") == 3


def test_release_tag_must_match_package_version() -> None:
    check_release_tag(f"v{PROJECT_VERSION}")

    with pytest.raises(ValueError, match="does not match"):
        check_release_tag("v9.9.9")
    with pytest.raises(ValueError, match="start with"):
        check_release_tag("0.5.0")


def test_release_script_is_executable_and_covers_release_gates() -> None:
    script = ROOT / "scripts" / "check_release.sh"
    text = script.read_text()

    assert script.stat().st_mode & stat.S_IXUSR
    assert 'TMP_DIR="$(cd "$TMP_DIR" && pwd -P)"' in text
    assert "python3 -m ruff check src tests scripts" in text
    assert "python3 -m mypy" in text
    assert "python3 -m compileall -q src tests scripts" in text
    assert "==> Direct API privacy and SQL boundaries" in text
    assert "tests/test_safety.py" in text
    assert "test_safe_select_service_rejects_before_cursor_execution" in text
    assert "test_metadata_and_basic_profilers_use_bounded_query_builders" in text
    assert "python3 -m pytest --cov=test_data_agent" in text
    assert "scripts/export_dataset_schema.py" in text
    assert "generate-from-example tests/fixtures/example_dataset" in text
    assert 'manifest.get("source_rows_copied") is False' in text
    assert "quickstart smoke failed" in text


def test_openspec_specs_have_requirements_and_scenarios() -> None:
    spec_paths = sorted((ROOT / "openspec" / "specs").glob("*/spec.md"))

    assert spec_paths
    for path in spec_paths:
        text = path.read_text()
        assert "## Purpose" in text
        assert "## Requirements" in text
        assert "### Requirement:" in text
        assert "#### Scenario:" in text


def test_openspec_change_template_is_complete() -> None:
    template = ROOT / "openspec" / "changes" / "_template"

    assert (template / "proposal.md").is_file()
    assert (template / "design.md").is_file()
    assert (template / "tasks.md").is_file()
    assert (template / "specs" / "capability" / "spec.md").is_file()


def test_plantuml_architecture_diagrams_are_present_and_well_formed() -> None:
    required_diagrams = {
        "architecture.puml",
        "architecture_agent_workflow.puml",
        "architecture_safety_boundaries.puml",
    }
    diagram_paths = {path.name: path for path in (ROOT / "docs").glob("*.puml")}

    assert required_diagrams <= diagram_paths.keys()
    for path in diagram_paths.values():
        text = path.read_text()
        assert text.startswith("@startuml")
        assert text.rstrip().endswith("@enduml")
