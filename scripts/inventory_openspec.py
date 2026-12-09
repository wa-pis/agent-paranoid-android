#!/usr/bin/env python3
"""Report top-level OpenSpec task state; never infer release or archive approval."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
TASK = re.compile(r"^\s*[-*] \[([ xX])\] (.+)$")


@dataclass(frozen=True)
class ChangeInventory:
    change: str
    completed: int
    open_tasks: tuple[str, ...]
    missing_documents: tuple[str, ...]
    spec_files: tuple[str, ...]
    evidence_files: tuple[str, ...]
    disposition: str


def inventory(root: Path) -> list[ChangeInventory]:
    changes = root / "openspec" / "changes"
    result = []
    for directory in sorted(changes.iterdir()):
        if directory.name == "archive" or directory.name.startswith("_"):
            continue
        if directory.is_symlink() or not directory.is_dir():
            continue
        missing = tuple(name for name in ("proposal.md", "tasks.md")
                        if not (directory / name).is_file())
        tasks = []
        task_file = directory / "tasks.md"
        if task_file.is_file():
            # Fenced examples are not workflow tasks.
            fence = None
            for line in task_file.read_text(encoding="utf-8").splitlines():
                marker = FENCE.match(line)
                if marker:
                    delimiter, suffix = marker.groups()
                    if fence is None:
                        fence = delimiter
                    elif (delimiter[0] == fence[0] and len(delimiter) >= len(fence)
                          and not suffix.strip()):
                        fence = None
                    continue
                if fence is None and (match := TASK.match(line)):
                    tasks.append(match.groups())
        opened = tuple(text for state, text in tasks if state == " ")
        completed = sum(state.lower() == "x" for state, _ in tasks)
        state = ("incomplete-metadata" if missing or not tasks else
                 "open-work-or-evidence" if opened else "baseline-review-required")
        specs = tuple(str(path.relative_to(directory)) for path in
                      sorted((directory / "specs").glob("*/spec.md")))
        evidence = tuple(path.name for path in sorted(directory.iterdir())
                         if path.is_file() and any(word in path.stem for word in
                            ("verification", "evidence", "results", "review", "checks")))
        result.append(ChangeInventory(directory.name, completed, opened, missing,
                                      specs, evidence, state))
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    print(json.dumps({"schema_version": 1, "changes": [asdict(item) for item in inventory(args.root)]},
                     ensure_ascii=False, indent=2) )


if __name__ == "__main__":
    main()
