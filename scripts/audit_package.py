#!/usr/bin/env python3
"""Inventory Python source size, exact body clones and optional analysis tools.

Radon and Vulture are optional analysis-only tools, not project dependencies.
Source files are parsed without importing or executing the scanned package.
"""

from __future__ import annotations

import argparse
import ast
from collections import Counter, defaultdict
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
from typing import Any


def audit_package(package: Path) -> dict[str, Any]:
    paths = sorted(package.rglob("*.py"))
    if not paths:
        raise ValueError("package contains no Python sources")
    digest = hashlib.sha256()
    modules = []
    functions = []
    bodies: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for path in paths:
        payload = path.read_bytes()
        relative = path.relative_to(package).as_posix()
        name = relative.encode()
        digest.update(len(name).to_bytes(8, "big") + name + hashlib.sha256(payload).digest())
        source = payload.decode("utf-8")
        lines = source.splitlines()
        nodes = list(ast.walk(ast.parse(source)))
        module_functions = [node for node in nodes if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        modules.append({"path": relative, "physical_lines": len(lines),
                        "nonempty_lines": sum(bool(line.strip()) for line in lines),
                        "functions": len(module_functions)})
        for node in module_functions:
            assert node.end_lineno is not None
            item = {"path": relative, "name": node.name, "line": node.lineno,
                    "span_lines": node.end_lineno - node.lineno + 1}
            functions.append(item)
            if item["span_lines"] >= 5 and len(node.body) > 1:
                body = ast.dump(ast.Module(body=node.body, type_ignores=[]), include_attributes=False)
                bodies[body].append(item)
    return {
        "source_tree_sha256": digest.hexdigest(),
        "python_files": len(paths),
        "physical_lines": sum(module["physical_lines"] for module in modules),
        "nonempty_lines": sum(module["nonempty_lines"] for module in modules),
        "functions_including_nested": len(functions),
        "largest_modules": sorted(modules, key=lambda item: (-item["physical_lines"], item["path"]))[:20],
        "longest_functions": sorted(functions, key=lambda item: (-item["span_lines"], item["path"], item["line"]))[:20],
        "exact_function_body_clone_groups": sorted(
            (group for group in bodies.values() if len(group) > 1),
            key=lambda group: (group[0]["path"], group[0]["line"]),
        ),
    }


def radon_report(package: Path) -> dict[str, Any]:
    try:
        from radon.complexity import cc_rank, cc_visit
        from radon.raw import analyze
    except ImportError:
        return {"status": "unavailable"}
    functions: dict[tuple[str, int, str], dict[str, Any]] = {}
    raw_totals: Counter[str] = Counter()

    def collect(path: str, block: Any) -> None:
        if hasattr(block, "methods"):
            for method in block.methods:
                collect(path, method)
        else:
            functions[path, block.lineno, block.name] = {
                "path": path, "name": block.name, "line": block.lineno,
                "complexity": block.complexity, "rank": cc_rank(block.complexity),
            }
            for closure in block.closures:
                collect(path, closure)

    for path in sorted(package.rglob("*.py")):
        source = path.read_text(encoding="utf-8")
        raw = analyze(source)
        raw_totals.update({name: getattr(raw, name) for name in ("loc", "lloc", "sloc", "comments", "multi", "blank")})
        for block in cc_visit(source):
            collect(path.relative_to(package).as_posix(), block)
    items = list(functions.values())
    return {"status": "completed", "version": version("radon"), "raw_totals": dict(raw_totals),
            "functions": len(items), "complexity_sum": sum(item["complexity"] for item in items),
            "complexity_ranks": dict(sorted(Counter(item["rank"] for item in items).items())),
            "highest_complexity": sorted(items, key=lambda item: (-item["complexity"], item["path"], item["line"]))[:25]}


def vulture_report(package: Path) -> dict[str, Any]:
    try:
        from vulture import Vulture
    except ImportError:
        return {"status": "unavailable"}
    analyzer = Vulture()
    analyzer.scavenge([str(package)])
    findings = analyzer.get_unused_code(min_confidence=60)
    return {"status": "completed", "version": version("vulture"),
            "findings_by_confidence": dict(sorted(Counter(str(item.confidence) for item in findings).items())),
            "high_confidence_findings": [
                {"path": Path(item.filename).relative_to(package).as_posix(), "line": item.first_lineno,
                 "name": item.name, "type": item.typ, "confidence": item.confidence}
                for item in findings if item.confidence >= 80
            ]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, default=Path(__file__).resolve().parents[1] / "src/test_data_agent")
    parser.add_argument("--tools", action="store_true", help="Run Radon and Vulture when installed")
    args = parser.parse_args()
    package = args.package.resolve()
    try:
        report = audit_package(package)
        if args.tools:
            report.update(radon=radon_report(package), vulture=vulture_report(package))
    except (OSError, UnicodeError, ValueError, SyntaxError):
        parser.exit(2, "cannot audit Python package sources\n")
    print(json.dumps({"schema_version": 1, **report}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
