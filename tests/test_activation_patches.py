"""Registration patch sequences must compose and preserve strict factories."""
import ast
import subprocess
from pathlib import Path


def _compose_activation_patches(root: Path, destination: Path) -> None:
    directory = root / "openspec/changes/archive/2026-11-10-selective-source-transformation"
    names = ["common-cli-activation.patch", "common-mcp-activation.patch",
        "oauth-browser-registration.patch", "registration-contract-activation.patch"]
    sql = directory / "sql-query-public-activation.patch"
    if sql.exists():
        names.append(sql.name)
    reconciliation = directory / "public-contract-reconciliation.patch"
    if reconciliation.exists():
        names.append(reconciliation.name)
    patches = [directory / name for name in names]
    archive = root / "openspec/changes/archive"
    patches.extend([
        archive / "2026-11-09-dataset-scale-estimation-performance/public-contract-overlay.patch",
        archive / "2026-11-09-scalable-relational-generation/public-contract-overlay.patch",
        archive / "2026-12-09-configurable-inference-heuristics/public-contract-overlay.patch",
    ])
    patches.append(root / "openspec/changes/archive/2026-12-11-extract-workspace-path-policy/public-contract-overlay.patch")
    patches.append(root / "openspec/changes/archive/2026-12-11-inject-session-budget-factory/public-contract-overlay.patch")
    # Keep historical registration patches unchanged when correcting their docs.
    patches.append(root / "tests/fixtures/activation/cli-inventory-overlay.patch")
    # Unwind later runtime corrections before the historical overlays.
    patches.append(root / "tests/fixtures/activation/cli-runtime-flags-overlay.patch")
    # Unwind the later inference budget correction before historical inference.
    patches.append(root / "tests/fixtures/activation/inference-publication-budget-overlay.patch")
    # Unwind the newer ingress scan checkpoints before the publication correction.
    patches.append(root / "tests/fixtures/activation/inference-ingress-profile-budget-overlay.patch")
    # Unwind legacy-route deadline wiring before the earlier ingress checkpoints.
    patches.append(root / "tests/fixtures/activation/inference-legacy-profile-normalization-overlay.patch")
    # Unwind CLI/MCP deduplication before historical context; reapply last.
    patches.append(root / "tests/fixtures/activation/cli-mcp-deduplication-overlay.patch")
    # Unwind malformed-root diagnostic routing before the earlier parser overlays.
    patches.append(root / "tests/fixtures/activation/transformation-root-option-diagnostics-overlay.patch")
    # Unwind the local JSON Schema CLI before historical registrations; reapply last.
    patches.append(root / "tests/fixtures/activation/json-schema-import-overlay.patch")
    # Unwind the local DDL CLI before the earlier metadata importer.
    patches.append(root / "tests/fixtures/activation/postgres-ddl-import-overlay.patch")
    # Unwind current maturity wording before historical documentation context.
    patches.append(root / "tests/fixtures/activation/documentation-maturity-overlay.patch")
    # Unwind published candidate wording first; restore current docs last.
    patches.append(root / "tests/fixtures/activation/publication-docs-overlay.patch")
    # Handle both Git-style and unified patches, including newly created files.
    targets = {line[6:] for patch in patches for line in patch.read_text().splitlines()
        if line.startswith("+++ b/")}
    for target in targets:
        relative = Path(target)
        assert not relative.is_absolute() and ".." not in relative.parts
        original = root / relative
        if original.exists():
            output = destination / relative
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(original.read_bytes())

    def applies(patch: Path, *, reverse: bool = False) -> bool:
        arguments = ["git", "apply", "--check"]
        if reverse:
            arguments.append("--reverse")
        return subprocess.run([*arguments, str(patch)], cwd=destination,
            capture_output=True).returncode == 0

    def apply(patch: Path, *, reverse: bool = False) -> None:
        assert applies(patch, reverse=reverse), patch.name
        arguments = ["git", "apply"]
        if reverse:
            arguments.append("--reverse")
        subprocess.run([*arguments, str(patch)], cwd=destination, check=True, capture_output=True)

    # Unwind a fully composed SQL overlay before the four earlier registrations.
    # A four-patch copy and a closed author checkout remain valid starting points.
    for overlay in reversed(patches[4:]):
        if applies(overlay, reverse=True):
            apply(overlay, reverse=True)
    if applies(patches[0], reverse=True):
        for patch in reversed(patches[:4]):
            apply(patch, reverse=True)
    for patch in patches:
        apply(patch)
    expected = {target: (destination / target).read_bytes() for target in targets}
    # Verify reversibility of the COMPLETE composition, not only the first patch.
    for patch in reversed(patches):
        apply(patch, reverse=True)
    for patch in patches:
        apply(patch)
    assert {target: (destination / target).read_bytes() for target in targets} == expected


def test_common_mcp_patch_enables_strict_arguments_at_both_factories(tmp_path):
    root = Path(__file__).resolve().parents[1]
    _compose_activation_patches(root, tmp_path)
    tree = ast.parse((tmp_path / "src/test_data_agent/mcp_generator_server.py").read_text())
    factories = [node for node in ast.walk(tree) if isinstance(node, ast.Call)
                 and isinstance(node.func, ast.Name) and node.func.id == "create_generator_mcp"]
    assert len(factories) == 2
    for factory in factories:
        strict = [keyword.value for keyword in factory.keywords if keyword.arg == "strict_arguments"]
        assert len(strict) == 1 and isinstance(strict[0], ast.Constant) and strict[0].value is True


def test_activation_patches_compose_with_current_contracts(tmp_path):
    root = Path(__file__).resolve().parents[1]
    _compose_activation_patches(root, tmp_path)
    cli = Path("src/test_data_agent/cli.py")
    assert (tmp_path / cli).read_bytes() == (root / cli).read_bytes()
    parser = Path("src/test_data_agent/cli_parser.py")
    assert (tmp_path / parser).read_bytes() == (root / parser).read_bytes()
    mcp = Path("src/test_data_agent/mcp_generator_server.py")
    assert (tmp_path / mcp).read_bytes() == (root / mcp).read_bytes()
    boundaries = Path("docs/reference/application-boundaries.md")
    assert (tmp_path / boundaries).read_bytes() == (root / boundaries).read_bytes()
    cli_docs = Path("docs/reference/cli.md")
    assert (tmp_path / cli_docs).read_bytes() == (root / cli_docs).read_bytes()
