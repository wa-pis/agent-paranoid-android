from __future__ import annotations

import ast
from collections.abc import Iterable
from pathlib import Path

import pytest


PACKAGE_ROOT = Path(__file__).parents[1] / "src" / "test_data_agent"

LOWER_LAYER_MODULES = {
    "test_data_agent._jdbc",
    "test_data_agent.core.sql_config",
    "test_data_agent.core.detached_errors",
    "test_data_agent.profiling.sql_aggregates",
    "test_data_agent.io.generation_result",
    "test_data_agent.io.workspace_paths",
    "test_data_agent.io.scalable_writer",
    "test_data_agent.io.capacity_calibration",
    "test_data_agent.agent_contracts",
    "test_data_agent.agent_planning",
    "test_data_agent.agent_review",
    "test_data_agent.agent_approval",
    "test_data_agent.agent_recovery",
    "test_data_agent.agent_advising",
    "test_data_agent.agent_status",
    "test_data_agent.workspace_store",
    "test_data_agent.postgres_config",
    "test_data_agent.sql_query_source",
    "test_data_agent.sql_query_profiling",
    "test_data_agent.trino_config",
    "test_data_agent.trino_sql_policy",
    "test_data_agent.trino_query_builders",
    "test_data_agent.trino_client",
    "test_data_agent.trino_profiling",
    "test_data_agent.trino_masking",
}

BOUNDARY_MODULES = LOWER_LAYER_MODULES | {
    "test_data_agent.io.scalable",
    "test_data_agent.io.capacity",
    "test_data_agent.agent",
    "test_data_agent.cli",
    "test_data_agent.cli_agent",
    "test_data_agent.cli_application",
    "test_data_agent.cli_commands",
    "test_data_agent.cli_contract",
    "test_data_agent.cli_dependencies",
    "test_data_agent.cli_doctor",
    "test_data_agent.cli_parser",
    "test_data_agent.cli_presenter",
    "test_data_agent.mcp_generator_server",
    "test_data_agent.mcp_generator_transport",
    "test_data_agent.mcp_trino_server",
    "test_data_agent.mcp_trino_transport",
}

REQUIRED_POLICY_IMPORTS = {
    "test_data_agent.core.transformation_approval": {"test_data_agent.core.detached_errors"},
    "test_data_agent.core.transformation_policy": {"test_data_agent.core.detached_errors"},
    "test_data_agent.core.transformation_csv": {"test_data_agent.core.detached_errors"},
    "test_data_agent.core.transformation_yaml": {"test_data_agent.core.detached_errors"},
    "test_data_agent.core.transformation_limits": {"test_data_agent.core.detached_errors"},
    "test_data_agent.core.transformation_mapping": {"test_data_agent.core.detached_errors"},
    "test_data_agent.core.transformation_report": {"test_data_agent.core.detached_errors"},
    "test_data_agent.io.transformation_receipt": {"test_data_agent.core.detached_errors"},
    "test_data_agent.io.transformation_decisions": {"test_data_agent.core.detached_errors"},
    "test_data_agent.io.transformation_publish": {"test_data_agent.core.detached_errors"},
    "test_data_agent.io.behavior_policy_files": {"test_data_agent.core.detached_errors"},
    "test_data_agent.io.mapping_snapshot": {"test_data_agent.core.detached_errors"},
    "test_data_agent.io.transformation_source": {"test_data_agent.core.detached_errors"},
    "test_data_agent.io.mapping_loader": {"test_data_agent.core.detached_errors"},
    "test_data_agent.io.transformation_execute": {"test_data_agent.core.detached_errors"},

    "test_data_agent.postgres_profiler": {"test_data_agent.profiling.sql_aggregates"},
    "test_data_agent.sql_query_profiling": {"test_data_agent.profiling.sql_aggregates"},
    "test_data_agent.postgres_config": {"test_data_agent.core.sql_config"},
    "test_data_agent.trino_config": {"test_data_agent.core.sql_config"},
    "test_data_agent.agent_approval": {"test_data_agent.safety"},
    "test_data_agent.agent_planning": {"test_data_agent.safety"},
    "test_data_agent.agent_review": {"test_data_agent.safety"},
    "test_data_agent.generation.entity_generator": {"test_data_agent.safety"},
    "test_data_agent.validation.reconciliation": {"test_data_agent.safety"},
    "test_data_agent.trino_query_builders": {
        "test_data_agent.trino_sql_policy"
    },
    "test_data_agent.trino_profiling": {"test_data_agent.trino_sql_policy"},
    "test_data_agent.trino_masking": {"test_data_agent.trino_sql_policy"},
}

POLICY_SYMBOL_OWNERS = {
    "raise_detached": "test_data_agent.core.detached_errors",
    "SqlAggregateNormalizer": "test_data_agent.profiling.sql_aggregates",
    "ColumnAggregateCounts": "test_data_agent.profiling.sql_aggregates",
    "SqlConfigParser": "test_data_agent.core.sql_config",
    "DatasetGenerationResult": "test_data_agent.io.generation_result",
    "calibrate_capacity": "test_data_agent.io.capacity_calibration",
    "_calibrate": "test_data_agent.io.capacity_calibration",
    "_budget_findings": "test_data_agent.io.capacity",
    "write_scalable_entity": "test_data_agent.io.scalable_writer",
    "ScalableWriteState": "test_data_agent.io.scalable_writer",
    "_LimitedWriter": "test_data_agent.io.scalable_writer",
    "authorize_query_source": "test_data_agent.sql_query_source",
    "profile_validated_query": "test_data_agent.sql_query_profiling",
    "resolve_confined_path": "test_data_agent.io.workspace_paths",
    "validate_workspace_root": "test_data_agent.io.workspace_paths",
    "WorkspacePathError": "test_data_agent.io.workspace_paths",
    "assert_profile_safe": "test_data_agent.safety",
    "assert_spec_safe": "test_data_agent.safety",
    "check_allowlist": "test_data_agent.trino_sql_policy",
    "infer_sensitive_from_name": "test_data_agent.core.privacy",
    "mask_row": "test_data_agent.trino_masking",
    "summarize_top_values": "test_data_agent.trino_masking",
    "validate_safe_select": "test_data_agent.trino_sql_policy",
    "validate_safe_select_shape": "test_data_agent.trino_sql_policy",
}


@pytest.mark.parametrize("module", sorted(LOWER_LAYER_MODULES))
def test_lower_layers_do_not_import_cli_or_mcp(module: str) -> None:
    imports = imported_modules(module)
    forbidden = sorted(
        imported
        for imported in imports
        if imported.startswith(("test_data_agent.cli", "test_data_agent.mcp_"))
    )

    assert forbidden == []


@pytest.mark.parametrize(
    ("module", "required"),
    sorted(REQUIRED_POLICY_IMPORTS.items()),
)
def test_safety_policy_is_enforced_below_transports(
    module: str,
    required: set[str],
) -> None:
    assert required <= imported_modules(module)


@pytest.mark.parametrize(
    ("module", "allowed_imports"),
    [
        (
            "test_data_agent.mcp_generator_transport",
            {
                "test_data_agent.audit",
                "test_data_agent.mcp_trino_transport",
            },
        ),
        (
            "test_data_agent.mcp_trino_transport",
            {"test_data_agent.audit", "test_data_agent.trino_work_budget",
             "test_data_agent.core.transformation_limits",
             "test_data_agent.core.transformation_errors"},
        ),
    ],
)
def test_mcp_transports_only_register_injected_services(
    module: str,
    allowed_imports: set[str],
) -> None:
    application_imports = {
        imported
        for imported in imported_modules(module)
        if imported.startswith("test_data_agent.")
    }

    assert application_imports == allowed_imports


@pytest.mark.parametrize(
    ("symbol", "owner"),
    sorted(POLICY_SYMBOL_OWNERS.items()),
)
def test_policy_symbol_has_one_owner(symbol: str, owner: str) -> None:
    definitions = {
        module
        for module in package_modules()
        if symbol in top_level_definitions(module)
    }

    assert definitions == {owner}


def test_application_boundary_import_graph_is_acyclic() -> None:
    graph = {
        module: imported_modules(module) & BOUNDARY_MODULES
        for module in BOUNDARY_MODULES
    }

    assert find_cycle(graph) is None


def package_modules() -> Iterable[str]:
    for path in PACKAGE_ROOT.rglob("*.py"):
        if path.name != "__init__.py":
            yield module_name(path)


def module_name(path: Path) -> str:
    relative = path.relative_to(PACKAGE_ROOT).with_suffix("")
    return ".".join(("test_data_agent", *relative.parts))


def module_path(module: str) -> Path:
    relative = module.removeprefix("test_data_agent.").replace(".", "/")
    return PACKAGE_ROOT / f"{relative}.py"


def module_tree(module: str) -> ast.Module:
    return ast.parse(module_path(module).read_text(encoding="utf-8"))


def imported_modules(module: str) -> set[str]:
    imports: set[str] = set()
    for node in ast.walk(module_tree(module)):
        if isinstance(node, ast.ImportFrom) and node.module is not None:
            imports.add(node.module)
        elif isinstance(node, ast.Import):
            imports.update(alias.name for alias in node.names)
    return imports


def top_level_definitions(module: str) -> set[str]:
    return {
        node.name
        for node in module_tree(module).body
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
    }


def find_cycle(graph: dict[str, set[str]]) -> tuple[str, ...] | None:
    visited: set[str] = set()
    active: list[str] = []

    def visit(module: str) -> tuple[str, ...] | None:
        if module in active:
            start = active.index(module)
            return (*active[start:], module)
        if module in visited:
            return None
        active.append(module)
        for dependency in sorted(graph[module]):
            cycle = visit(dependency)
            if cycle is not None:
                return cycle
        active.pop()
        visited.add(module)
        return None

    for module in sorted(graph):
        cycle = visit(module)
        if cycle is not None:
            return cycle
    return None


def test_query_session_resolver_stays_below_mcp_composition() -> None:
    imports = imported_modules("test_data_agent.io.transformation_query_sessions")
    assert "test_data_agent.io.workspace_paths" in imports
    assert "test_data_agent.mcp_generator_server" not in imports


def test_sessions_do_not_import_mcp_budget_composition() -> None:
    assert not any(name.startswith("test_data_agent.mcp_") for name in
        imported_modules("test_data_agent.io.transformation_query_sessions"))


def test_scalable_entity_writer_stays_below_bundle_composition() -> None:
    module = "test_data_agent.io.scalable_writer"
    tree = module_tree(module)
    imports = imported_modules(module)
    # Include from-package imports so `from ...io import scalable` cannot hide
    # the prohibited reverse dependency behind the package name.
    imports.update(f"{node.module}.{alias.name}" for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module
        for alias in node.names)
    forbidden = (
        "test_data_agent.cli", "test_data_agent.cli_", "test_data_agent.mcp_",
        "test_data_agent.agent", "test_data_agent.agent_",
        "test_data_agent.io.scalable", "test_data_agent.io.workflows",
        "test_data_agent.trino_work_budget", "multiprocessing", "concurrent.futures",
    )
    assert not any(name == prefix or name.startswith(prefix + ".")
        or prefix.endswith("_") and name.startswith(prefix)
        for name in imports for prefix in forbidden)
    assert module in imported_modules("test_data_agent.io.scalable")


def test_generation_result_is_shared_without_a_reverse_workflow_import() -> None:
    owner = "test_data_agent.io.generation_result"
    assert imported_modules(owner) == {
        "typing", "pydantic", "test_data_agent.core.settings",
        "test_data_agent.validation.reconciliation",
    }
    assert owner in imported_modules("test_data_agent.io.workflows")
    assert owner in imported_modules("test_data_agent.io.scalable")
    scalable_imports = imported_modules("test_data_agent.io.scalable")
    scalable_imports.update(f"{node.module}.{alias.name}"
        for node in ast.walk(module_tree("test_data_agent.io.scalable"))
        if isinstance(node, ast.ImportFrom) and node.module
        for alias in node.names)
    assert "test_data_agent.io.workflows" not in scalable_imports


def test_scalable_entity_writer_cannot_create_or_publish_an_invocation() -> None:
    tree = module_tree("test_data_agent.io.scalable_writer")
    forbidden = {
        "GenerationBudget", "generation_budget_for_invocation", "Pool", "Process",
        "make_staging_directory", "discard_staging_directory", "publish_directory",
        "remove_tree_if_identity", "write_dataset_spec_artifact",
        "write_dataset_profile_artifact", "write_dataset_validation_report",
        "write_generation_manifest", "write_json_artifact", "scalable_validation_report",
    }
    called = {node.func.id if isinstance(node.func, ast.Name) else node.func.attr
        for node in ast.walk(tree) if isinstance(node, ast.Call)
        and isinstance(node.func, (ast.Name, ast.Attribute))}
    imported = {alias.name for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
        for alias in node.names}
    assert not (called & forbidden)
    assert not ((imported - {"GenerationBudget"}) & forbidden)


def test_capacity_calibration_stays_below_forecast_and_transports() -> None:
    module = "test_data_agent.io.capacity_calibration"
    tree = module_tree(module)
    imports = imported_modules(module)
    imports.update(f"{node.module}.{alias.name}" for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom) and node.module
        for alias in node.names)
    forbidden = (
        "test_data_agent.io.capacity", "test_data_agent.cli", "test_data_agent.cli_",
        "test_data_agent.mcp_", "test_data_agent.agent", "test_data_agent.agent_",
    )
    assert not any(name == prefix or name.startswith(prefix + ".")
        or prefix.endswith("_") and name.startswith(prefix)
        for name in imports for prefix in forbidden)
    assert module in imported_modules("test_data_agent.io.capacity")
    # Synthetic bundle generation remains lazy and confined to the child worker.
    workflow_imports = [node for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)
        and node.module == "test_data_agent.io.workflows"]
    worker = next(node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_calibrate")
    assert workflow_imports
    assert all(node in set(ast.walk(worker)) for node in workflow_imports)


def test_capacity_forecast_retains_safety_and_does_not_spawn_samples() -> None:
    tree = module_tree("test_data_agent.io.capacity")
    entry = next(node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "estimate_dataset_capacity")
    calls = {node.func.id if isinstance(node.func, ast.Name) else node.func.attr
        for node in ast.walk(entry) if isinstance(node, ast.Call)
        and isinstance(node.func, (ast.Name, ast.Attribute))}
    assert {"assert_spec_safe", "estimate_capacity", "_budget_findings", "calibrate_capacity"} <= calls
    assert not calls & {"Popen", "TemporaryDirectory", "write_json_artifact", "generate_dataset_bundle"}
