from __future__ import annotations

import re
from pathlib import Path

import pytest
import yaml

from scripts.check_container_version import (
    main as check_container_version,
    package_version,
)
from test_data_agent import container_health
from test_data_agent.container_health import ContainerHealthError


ROOT = Path(__file__).parent.parent


def test_dockerfile_uses_digest_pinned_minimal_targets() -> None:
    dockerfile = (ROOT / "Dockerfile").read_text()
    dockerignore = (ROOT / ".dockerignore").read_text()

    assert dockerfile.startswith(
        "# syntax=docker/dockerfile:1.7@sha256:"
        "a57df69d0ea827fb7266491f2813635de6f17269be881f696fbfdf2d83dda33e\n"
    )
    assert re.search(
        r"ARG PYTHON_IMAGE=python:3\.12-slim-bookworm@sha256:[0-9a-f]{64}",
        dockerfile,
    )
    assert re.search(
        r"ARG UV_IMAGE=ghcr\.io/astral-sh/uv:0\.11\.23@sha256:[0-9a-f]{64}",
        dockerfile,
    )
    assert "USER 65532:65532" in dockerfile
    assert "FROM runtime-base AS cli" in dockerfile
    assert "FROM runtime-base AS generator-mcp" in dockerfile
    assert "FROM runtime-base AS trino-mcp" in dockerfile
    assert "--extra mcp" in dockerfile
    assert "--extra mcp --extra trino" in dockerfile
    assert "--extra all" not in dockerfile
    assert dockerfile.count("HEALTHCHECK ") == 3
    assert "PATH=/app/.venv/bin" in dockerfile
    assert dockerfile.count("/app/.venv /app/.venv") == 3
    assert "COPY .agents/skills ./.agents/skills" in dockerfile
    assert "!.agents/skills/**" in dockerignore
    assert "COPY prompts ./prompts" in dockerfile
    assert "!prompts\n" in dockerignore
    assert "!prompts/**" in dockerignore
    assert "/app/.venv /opt/venv" not in dockerfile
    assert "ARG APP_VERSION\n" in dockerfile
    assert "ARG APP_VERSION=" not in dockerfile


def test_runtime_base_requires_fixed_bookworm_security_packages() -> None:
    dockerfile = (ROOT / "Dockerfile").read_text()
    runtime = dockerfile.split("FROM ${PYTHON_IMAGE} AS runtime-base", maxsplit=1)[1]

    assert "apt-get -o Acquire::Retries=0 install" in runtime
    for package, fixed in (
        ("apt", "2.6.2"),
        ("libapt-pkg6.0", "2.6.2"),
        ("libpcre2-8-0", "10.42-1+deb12u2"),
        ("perl-base", "5.36.0-7+deb12u4"),
        ("libssl3", "3.0.22-1~deb12u2"),
        ("openssl", "3.0.22-1~deb12u2"),
        ("libpam-modules", "1.5.2-6+deb12u3"),
        ("libpam-modules-bin", "1.5.2-6+deb12u3"),
        ("libpam-runtime", "1.5.2-6+deb12u3"),
        ("libpam0g", "1.5.2-6+deb12u3"),
        ("libzstd1", "1.5.4+dfsg2-5+deb12u1"),
        ("zlib1g", "1:1.2.13.dfsg-1+deb12u1"),
        ("bsdutils", "1:2.38.1-5+deb12u4"),
        ("libblkid1", "2.38.1-5+deb12u4"),
        ("libmount1", "2.38.1-5+deb12u4"),
        ("libsmartcols1", "2.38.1-5+deb12u4"),
        ("libuuid1", "2.38.1-5+deb12u4"),
        ("mount", "2.38.1-5+deb12u4"),
        ("util-linux", "2.38.1-5+deb12u4"),
        ("util-linux-extra", "2.38.1-5+deb12u4"),
        ("libc-bin", "2.36-9+deb12u15"),
        ("libc6", "2.36-9+deb12u15"),
    ):
        assert f"{package}={fixed}" in runtime
        assert f"dpkg-query -W -f='${{Version}}' {package})\" ge {fixed}" in runtime
    assert "--only-upgrade" in runtime
    assert "--allow-remove-essential" not in runtime
    assert "rm -rf /var/lib/apt/lists/*" in runtime

def test_container_versions_have_no_release_default() -> None:
    compose = (ROOT / "compose.yaml").read_text()

    assert "0.8.1" not in compose
    assert compose.count("APP_VERSION: \"${APP_VERSION:?") == 3
    assert check_container_version([package_version()]) == 0
    with pytest.raises(SystemExit, match="does not match package version"):
        check_container_version(["0.8.1"])


def test_compose_keeps_generator_and_trino_boundaries_separate() -> None:
    config = yaml.safe_load((ROOT / "compose.yaml").read_text())
    services = config["services"]

    assert set(services) == {"cli", "generator-mcp", "trino-mcp"}
    for service in services.values():
        assert service["read_only"] is True
        assert service["cap_drop"] == ["ALL"]
        assert service["security_opt"] == ["no-new-privileges:true"]
        assert service["pids_limit"] == 128
        assert service.get("privileged", False) is False
        assert "ports" not in service

    generator = services["generator-mcp"]
    trino = services["trino-mcp"]
    assert generator["environment"]["TEST_DATA_AGENT_MCP_MAX_INVOCATION_SECONDS"] == (
        "${TEST_DATA_AGENT_MCP_MAX_INVOCATION_SECONDS:-120}"
    )
    assert generator["network_mode"] == "none"
    assert "networks" not in generator
    assert {volume["target"] for volume in generator["volumes"]} == {
        "/audit",
        "/workspace",
    }
    assert {volume["target"] for volume in trino["volumes"]} == {"/audit"}
    assert "network_mode" not in trino
    assert trino["networks"] == ["trino-egress"]
    assert "TEST_DATA_AGENT_AUDIT_HMAC_KEY" not in generator["environment"]
    assert (
        generator["environment"]["TEST_DATA_AGENT_AUDIT_HMAC_KEY_FILE"]
        == "/run/secrets/generator_audit_hmac_key"
    )
    assert (
        trino["environment"]["TEST_DATA_AGENT_AUDIT_HMAC_KEY_FILE"]
        == "/run/secrets/trino_audit_hmac_key"
    )
    assert set(config["secrets"]) == {
        "generator_audit_hmac_key",
        "trino_audit_hmac_key",
    }
    assert generator["volumes"][1]["source"] != trino["volumes"][0]["source"]
    assert "TRINO_ALLOW_UNRESTRICTED" not in trino["environment"]
    assert "TRINO_ALLOW_INSECURE_HTTP" not in trino["environment"]


def test_container_workflow_builds_before_tag_only_publish() -> None:
    workflow = (ROOT / ".github" / "workflows" / "containers.yml").read_text()
    validate_job = workflow.split("\n  validate:\n", maxsplit=1)[1]
    validate_job = validate_job.split("\n  release-gate:\n", maxsplit=1)[0]
    release_gate = workflow.split("\n  release-gate:\n", maxsplit=1)[1]
    release_gate = release_gate.split("\n  publish:\n", maxsplit=1)[0]
    publish_job = workflow.split("\n  publish:\n", maxsplit=1)[1]

    assert 'tags:\n      - "v*.*.*"' in workflow
    assert "packages: write" not in validate_job
    assert "push: false" in validate_job
    assert "release-gate" in validate_job
    assert "scripts/check_release_tag.py" in release_gate
    assert "scripts/check_release.sh" in release_gate
    assert "Verify signed accepted release source" in release_gate
    assert "RELEASE_ACCEPTED_COMMIT" in release_gate
    assert "scripts/check_release_identity.py" in release_gate
    assert "scripts/check_release_acceptance.py" in release_gate
    assert "fetch-depth: 0" in release_gate
    assert release_gate.index(
        "Verify signed accepted release source"
    ) < release_gate.index("Set up Python")
    assert release_gate.index(
        'python3 "${RUNNER_TEMP}/check_release_identity.py"'
    ) < release_gate.index(
        'python3 "${RUNNER_TEMP}/check_release_acceptance.py"'
    )
    assert (
        "needs:\n      - validate\n      - validate-arm64\n      - release-gate"
        in publish_job
    )
    assert "startsWith(github.ref, 'refs/tags/')" in publish_job
    assert "platforms: linux/amd64,linux/arm64" in publish_job
    assert "provenance: mode=max" in publish_job
    assert "sbom: true" in publish_job
    assert "actions/attest-build-provenance@" in publish_job
    assert "cosign sign --yes" in publish_job
    assert "cosign verify" in publish_job
    assert "id-token: write" in publish_job
    assert "packages: write" in publish_job
    assert "password: ${{ secrets.GITHUB_TOKEN }}" in publish_job
    assert "COSIGN_PASSWORD" not in publish_job
    assert "type=raw,value=${{ steps.package.outputs.version }}" in publish_job
    assert "type=semver" not in publish_job
    assert publish_job.count("enable=${{ steps.package.outputs.stable }}") == 3
    assert '[[ "${version}" =~ ^[0-9]+\\.[0-9]+\\.[0-9]+$ ]]' in publish_job
    assert "cache-from:" not in publish_job
    assert "cache-to:" not in publish_job
    assert "docker run --rm" in validate_job
    assert "--read-only" in validate_job
    assert "--network none" in validate_job
    assert "--cap-drop ALL" in validate_job


def test_container_workflow_uses_node24_docker_actions() -> None:
    workflow = (ROOT / ".github" / "workflows" / "containers.yml").read_text()

    assert (
        workflow.count(
            "docker/build-push-action@c3c9e263c25d99ce0380d002d59b67737d91b0dc # v7.4.0"
        )
        == 3
    )
    assert (
        "docker/setup-qemu-action@99012661954931238ded8c8b007157a8430204e1 # v4.4.0"
        in workflow
    )
    assert (
        "docker/login-action@8aa5831fb8d48d8f76594c7ddde61ae58019f550 # v4.8.0"
        in workflow
    )


def test_container_workflow_validates_arm64_runtime() -> None:
    workflow = yaml.safe_load(
        (ROOT / ".github" / "workflows" / "containers.yml").read_text()
    )
    job = workflow["jobs"]["validate-arm64"]

    assert job["strategy"]["matrix"]["target"] == [
        "cli",
        "generator-mcp",
        "trino-mcp",
    ]
    build = next(step for step in job["steps"] if step["name"] == "Build ARM64 target")
    assert build["with"]["platforms"] == "linux/arm64"
    assert build["with"]["load"] is True
    verify = next(
        step
        for step in job["steps"]
        if step["name"] == "Verify ARM64 runtime and health check"
    )
    assert "--platform linux/arm64" in verify["run"]
    assert "{{.Architecture}}" in verify["run"]


def test_dependabot_tracks_docker_and_workflow_dependencies() -> None:
    config = yaml.safe_load((ROOT / ".github" / "dependabot.yml").read_text())
    ecosystems = {update["package-ecosystem"] for update in config["updates"]}

    assert {"docker", "github-actions", "pip"} <= ecosystems


def test_generator_health_contract_accepts_only_expected_modules(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    required, _ = container_health.TARGET_MODULES["generator-mcp"]
    monkeypatch.setattr(container_health.os, "geteuid", lambda: 65532)
    monkeypatch.setattr(
        container_health.importlib.util,
        "find_spec",
        lambda module_name: object() if module_name in required else None,
    )
    monkeypatch.setenv(container_health.WORKSPACE_ROOT_ENV, str(tmp_path))
    monkeypatch.delenv("TEST_DATA_AGENT_AUDIT_LOG", raising=False)
    monkeypatch.delenv("TEST_DATA_AGENT_AUDIT_HMAC_KEY", raising=False)
    monkeypatch.delenv("TEST_DATA_AGENT_AUDIT_HMAC_KEY_FILE", raising=False)

    assert (
        container_health.check_container_health("generator-mcp")
        == "generator-mcp container healthy"
    )


def test_container_health_rejects_root_and_unexpected_dependency(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(container_health.os, "geteuid", lambda: 0)
    with pytest.raises(ContainerHealthError, match="must not run as root"):
        container_health.check_container_health("cli")

    monkeypatch.setattr(container_health.os, "geteuid", lambda: 65532)
    monkeypatch.setenv(container_health.WORKSPACE_ROOT_ENV, str(tmp_path))
    required, _ = container_health.TARGET_MODULES["cli"]
    monkeypatch.setattr(
        container_health.importlib.util,
        "find_spec",
        lambda module_name: object()
        if module_name in required | {"trino"}
        else None,
    )
    with pytest.raises(ContainerHealthError, match="unexpected modules: trino"):
        container_health.check_container_health("cli")


def test_container_workloads_run_in_both_architecture_jobs() -> None:
    workflow = yaml.safe_load((ROOT / ".github/workflows/containers.yml").read_text())
    for job, platform in (("validate", "linux/amd64"), ("validate-arm64", "linux/arm64")):
        steps = workflow["jobs"][job]["steps"]
        workload = next(step for step in steps if "scripts/accept_container_workloads.py" in step.get("run", ""))
        assert f"--platform {platform}" in workload["run"]
        assert "--target ${{ matrix.target }}" in workload["run"]


def test_container_workload_launcher_preserves_runtime_restrictions() -> None:
    from scripts.accept_container_workloads import container_arguments

    command = container_arguments("fictional:image", "generator-mcp", "linux/arm64", "fictional-test")
    assert command[:4] == ["docker", "run", "--rm", "-i"]
    for required in ("--read-only", "--network", "none", "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--memory", "512m"):
        assert required in command
    assert "--privileged" not in command
    assert "--volume" not in command
    assert "--publish" not in command
    assert "/workspace:size=1g,nosuid,nodev,uid=65532,gid=65532" in command


def test_postgres_acquisition_ci_uses_installed_package_and_disposable_examples() -> None:
    workflow = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text())
    job = workflow["jobs"]["postgres-integration"]
    assert job["env"]["TEST_POSTGRES_INTEGRATION"] == "1"
    assert job["env"]["TDA_PYTHON"] == "${{ github.workspace }}/.venv/bin/python"
    commands = "\n".join(step.get("run", "") for step in job["steps"])
    assert "--no-editable --no-build-isolation" in commands
    assert "tests/integration/test_postgres_query_example.py" in commands
    assert "--junitxml=postgres-integration.xml" in commands
    source = (ROOT / "examples/local_postgres/source.sql").read_text()
    assert "REVOKE CREATE ON SCHEMA public FROM PUBLIC" in source
    assert "REVOKE TEMPORARY ON DATABASE apa_source FROM PUBLIC" in source


def test_container_stdio_deadline_covers_partial_frames() -> None:
    import sys
    import time
    from scripts.accept_container_workloads import StdioClient

    program = "import sys,time;sys.stdin.buffer.readline();sys.stdout.buffer.write(b'{\"jsonrpc\":');sys.stdout.buffer.flush();time.sleep(2)"
    client = StdioClient([sys.executable, "-c", program])
    client.response_timeout = 0.1
    started = time.monotonic()
    try:
        with pytest.raises(TimeoutError, match="response deadline exceeded"):
            client.request("fixture", {})
        assert time.monotonic() - started < 1
    finally:
        client.process.kill()
        client.close()
    assert client.process.stdin is not None and client.process.stdin.closed
    assert client.process.stdout is not None and client.process.stdout.closed
    assert client.process.poll() is not None


def test_container_stdio_rejects_oversized_frames() -> None:
    import sys
    from scripts.accept_container_workloads import StdioClient

    program = "import sys;sys.stdin.buffer.readline();sys.stdout.buffer.write(b'x'*2048+b'\\n');sys.stdout.buffer.flush()"
    client = StdioClient([sys.executable, "-c", program])
    client.frame_limit = 1024
    try:
        with pytest.raises(ValueError, match="response frame limit exceeded"):
            client.request("fixture", {})
    finally:
        client.close()
    assert client.process.stdin is not None and client.process.stdin.closed
    assert client.process.stdout is not None and client.process.stdout.closed
    assert client.process.poll() is not None
