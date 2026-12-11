from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from scripts.check_dependency_compatibility import (
    CompatibilityError,
    check_manifest,
    check_repository,
)
from test_data_agent.io import artifacts as artifacts_module


ROOT = Path(__file__).parent.parent


def test_dependency_compatibility_policy_matches_repository() -> None:
    reviewed = check_repository(ROOT)

    assert reviewed["faker"] == "40.35.0"
    assert reviewed["duckdb"] == "2.0.1"
    assert reviewed["mcp"] == "2.2.0"
    assert reviewed["openai"] == "3.18.0"
    assert reviewed["psycopg"] == "3.3.4"


def test_manifest_dependency_evidence_must_be_complete_and_hashed(
    tmp_path: Path,
) -> None:
    dependencies = {
        "faker": "40.35.0",
        "pydantic": "2.13.4",
    }
    digest = hashlib.sha256(
        json.dumps(dependencies, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    manifest = tmp_path / "generation_manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "package_version": "0.12.0",
                "reproducibility": {
                    "generator_algorithm_version": "0.12.0",
                    "normalized_dependencies": dependencies,
                    "normalized_dependencies_sha256": digest,
                }
            }
        )
    )

    check_manifest(manifest, {"faker": "40.35.0", "pydantic": "2.13.4"})

    with pytest.raises(CompatibilityError, match="incomplete"):
        check_manifest(manifest, {"faker": "40.35.0", "pyyaml": "6.0.3"})


@pytest.mark.parametrize("distribution", ["psycopg", "requests"])
def test_manifest_dependency_discovery_includes_installed_optional_transport(
    monkeypatch: pytest.MonkeyPatch,
    distribution: str,
) -> None:
    monkeypatch.setattr(artifacts_module.importlib.metadata, "version", lambda name: name)

    assert artifacts_module.normalized_dependency_versions()[distribution] == distribution


def test_manifest_dependency_discovery_allows_missing_requests(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def installed_version(name: str) -> str:
        if name == "requests":
            raise artifacts_module.importlib.metadata.PackageNotFoundError(name)
        return name

    monkeypatch.setattr(artifacts_module.importlib.metadata, "version", installed_version)

    dependencies = artifacts_module.normalized_dependency_versions()
    assert "requests" not in dependencies
    assert dependencies["faker"] == "Faker"


@pytest.mark.parametrize("algorithm", ["tiled-v1", "unknown-engine", None])
def test_manifest_algorithm_is_an_explicit_known_engine(tmp_path: Path, algorithm: str | None) -> None:
    dependencies = {"faker": "40.35.0"}
    digest = hashlib.sha256(json.dumps(dependencies, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    manifest = tmp_path / "generation_manifest.json"
    manifest.write_text(json.dumps({"package_version": "1.7.1", "reproducibility": {
        "generator_algorithm_version": algorithm,
        "normalized_dependencies": dependencies, "normalized_dependencies_sha256": digest,
    }}))
    if algorithm == "tiled-v1":
        check_manifest(manifest, dependencies)
    else:
        with pytest.raises(CompatibilityError, match="generator version"):
            check_manifest(manifest, dependencies)
