# Historical local verification checkpoint

This checkpoint records the input-protection iteration before the subsequent
MCP extraction and combined final review. Hashes, counts and unchanged-file
claims in this section refer to that snapshot, not the later accumulated tree.
The final review follow-up is recorded below and in the refactoring plan.

Base/HEAD: fetched default `origin/main`,
`acc79aac5370c557ab801fd1f3cbbc53798a6444`, branch
`codex/plan-bounded-code-reduction`, ahead/behind 0/0. Existing local CLI
deduplication and its plan were retained. No commit, push or release.

Snapshot source: `src/test_data_agent/io/commands.py`, SHA-256
`7d0315af29278d783ba15569fb3bd95d18eb622a6a1a27d7bcc6efe09d112b56`.
Snapshot regression file: `tests/test_validation_report_input_protection.py`, SHA-256
`caa740df0df5029d40c965c96b0f97fb23cff086cc2881880d1d12948a6cac7b`.

The final regressions on a frozen export of the exact baseline produced
140 failures / 49 passes / 9 structural skips. Failures are distinguished:
40 direct paths, 40 hardlinks and 6 relative aliases wrongly succeeded;
40 output-symlink cases already refused with the older writer error;
12 cases exercise the new traversal/exhaustion deadline checks and 2 exercise
new admission error sanitation. These are not 140 distinct data-loss bugs.
The corrected runtime passes all 189 applicable cases; the same 9 combinations
skip because ordinary bundles do not have scalable generation statistics.

The combined focused run passes **688 tests, 9 structural skips**: new CLI
regressions, publication deadlines/races, I/O, CLI, MCP, public contracts,
architecture, documentation and inventory. CSV/JSON/Parquet routes all ran,
with ordinary generated SQL input also checked. Tests verify bytes, inode,
link targets, cleanup, no-output behavior and distinct report compatibility.
Runs pin `PYTHONPATH=src` to this worktree using local Python 3.13.14.

Whole-source/tests Ruff, full configured mypy (180 files), compileall,
strict MkDocs, all 35 strict OpenSpec items and diff checks pass. The current
OpenSpec inventory is regenerated; existing contract/activation fixtures,
dependency manifests, MCP server and generic atomic writer are unchanged.

Independent review found a Python 3.11/3.12 `Path.resolve` symlink-loop error
bypassing the intended invalid-input classification. Local conversion to a value-free filesystem error resolves
it without changing the generic helper. Mocked regressions cover both ignored
input and output loops; an actual Python 3.11 stdlib/helper reproduction confirms
the underlying error. This is not a full Python 3.11 CLI test run.
The reviewer independently passes **363 tests / 9 structural skips**, Ruff,
focused mypy, strict documentation/OpenSpec and identity/fixture checks;
these tests overlap the primary count. No findings remain in code/tests.

The fix adds 13 runtime lines; prior CLI deduplication removes 20. Combined
local runtime: 40,999 → 40,992 physical lines, still 178 Python files. This
safety correction is not presented as an architectural reduction. Raw logs and
frozen-baseline harnesses stay outside Git in
`/private/tmp/apa-validate-input-protection`. Remote CI, the other supported
Python/platform matrix, delivery and baseline reconciliation remain pending.

## Combined final review follow-up

The early external-rules comparison now uses the same local value-free error
conversion. CLI validation delegates input checks to the shared I/O owner instead
of performing a second unsanitized comparison. Generation preflight is unchanged.
Eight real CLI regressions cover input/output loops with/without valid external
rules and with/without debug; all preserve input bytes, inode and link targets.

I/O source SHA-256 at the combined review checkpoint:
`6fe76d7f1fed1d8955a5244b1ef0cf8f36a721cf365e512a367187e3a74592f3`;
CLI dispatcher SHA-256:
`19fdba0b3d350340db906d540134fcfad12855e4a33136e43baa00b59a8645bb`;
regression SHA-256:
`2b8750fafa1dc5a7123aa136910b725f27996d7c23768850af83f1639ef45171`.
The boundary reviewer independently passed 360 distinct checks / 9 structural
skips, including the expanded loop cases, report deadline/race tests and CLI
business-rule protection. The protection change now adds 17 runtime lines across
the I/O helper and CLI dispatcher. Final combined checks and commit grouping
are recorded in `docs/development/refactor-feedback-plan.md`.

## PR #804: Python 3.12 fixture correction

The first remote matrix found six failing scalable deadline cases on Python
3.12. Its `Path.walk` iterates the original `scandir` object; the test's global
context-manager mock did not implement that iterator protocol. Install the mock
only after real validation returns, so it instruments report preflight alone.
Runtime code, original-budget assertions, both expiry scenarios and input
immutability assertions are unchanged; independent whole-module AST comparison
confirmed that single relocation.

Real Python 3.12 reproduced 6 failed / 6 passed before the correction. Afterwards,
the protection/deadline/no-overwrite focus passes 263 tests / 9 structural skips;
all 12 deadline cases also pass on Python 3.13. Corrected regression SHA-256:
`4ce30c922646e6c2a872cc89443fa1c28c4cec7493090dd91b27e4d7d58b5a63`.
These are local focused checks; the updated remote matrix remains pending.
