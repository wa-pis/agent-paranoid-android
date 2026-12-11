#!/usr/bin/env python3
"""Inventory explicit package imports without importing or executing the package."""
from __future__ import annotations

import argparse
import ast
from dataclasses import dataclass
import hashlib
from importlib.util import resolve_name
import json
from pathlib import Path


@dataclass(frozen=True)
class ImportGraphs:
    eager: dict[str, set[str]]
    deferred: dict[str, set[str]]
    typing: dict[str, set[str]]
    source_digest: str


def inventory(package: Path) -> ImportGraphs:
    paths = {}
    for path in sorted(package.rglob("*.py"), key=lambda item: item.relative_to(package).as_posix()):
        relative = path.relative_to(package).with_suffix("")
        parts = relative.parts[:-1] if path.name == "__init__.py" else relative.parts
        paths[".".join((package.name, *parts))] = path
    if not paths:
        raise ValueError("package contains no Python sources")
    graphs: dict[str, dict[str, set[str]]] = {kind: {name: set() for name in paths} for kind in ("eager", "deferred", "typing")}

    class Imports(ast.NodeVisitor):
        def __init__(self, module: str) -> None:
            self.module = module
            self.kind = "eager"

        def add(self, target: str) -> None:
            if target in paths:
                graphs[self.kind][self.module].add(target)

        def visit_Import(self, node: ast.Import) -> None:
            for alias in node.names:
                self.add(alias.name)

        def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
            name = node.module or ""
            if node.level:
                parent = (self.module if paths[self.module].name == "__init__.py"
                          else self.module.rpartition(".")[0])
                name = resolve_name("." * node.level + name, parent)
            for alias in node.names:
                target = name + "." + alias.name
                # A submodule import does not read a re-export from its package.
                self.add(target if target in paths else name)

        def visit_FunctionDef(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
            old = self.kind
            if old != "typing":
                self.kind = "deferred"
            self.generic_visit(node)
            self.kind = old

        visit_AsyncFunctionDef = visit_FunctionDef

        def visit_If(self, node: ast.If) -> None:
            if ast.unparse(node.test) in {"TYPE_CHECKING", "typing.TYPE_CHECKING"}:
                old = self.kind
                self.kind = "typing"
                for item in node.body:
                    self.visit(item)
                self.kind = old
                for item in node.orelse:
                    self.visit(item)
            else:
                self.generic_visit(node)

    digest = hashlib.sha256()
    for module, path in paths.items():
        payload = path.read_bytes()
        name = path.relative_to(package).as_posix().encode()
        digest.update(len(name).to_bytes(8, "big") + name + hashlib.sha256(payload).digest())
        Imports(module).visit(ast.parse(payload))
    return ImportGraphs(graphs["eager"], graphs["deferred"], graphs["typing"], digest.hexdigest())


def cyclic_components(graph: dict[str, set[str]]) -> list[list[str]]:
    """Return strongly connected groups, excluding acyclic singleton modules."""
    indices: dict[str, int] = {}
    low: dict[str, int] = {}
    stack: list[str] = []
    active: set[str] = set()
    result: list[list[str]] = []

    def visit(module: str) -> None:
        indices[module] = low[module] = len(indices)
        stack.append(module)
        active.add(module)
        for target in sorted(graph[module]):
            if target not in indices:
                visit(target)
                low[module] = min(low[module], low[target])
            elif target in active:
                low[module] = min(low[module], indices[target])
        if low[module] == indices[module]:
            group = []
            while True:
                target = stack.pop()
                active.remove(target)
                group.append(target)
                if target == module:
                    break
            if len(group) > 1 or module in graph[module]:
                result.append(sorted(group))

    for module in sorted(graph):
        if module not in indices:
            visit(module)
    return sorted(result)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        graphs = inventory(args.root / "src" / "test_data_agent")
    except (OSError, ValueError, SyntaxError):
        parser.exit(2, "cannot inventory Python package sources\n")
    combined = {name: graphs.eager[name] | graphs.deferred[name] for name in graphs.eager}
    print(json.dumps({
        "schema_version": 1,
        "source_tree_sha256": graphs.source_digest,
        "tool_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "modules": len(graphs.eager),
        "eager_edges": sum(map(len, graphs.eager.values())),
        "deferred_edges": sum(map(len, graphs.deferred.values())),
        "typing_edges": sum(map(len, graphs.typing.values())),
        "eager_components": cyclic_components(graphs.eager),
        "with_deferred_components": cyclic_components(combined),
    }, indent=2) )


if __name__ == "__main__":
    main()
