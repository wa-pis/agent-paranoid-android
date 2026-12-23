# Local verification: validation report overwrite permission

Base: signed main `8b9fbb9716efb32b250e4e056e29fff346149c7d`, after #797.
This change remains local; delivery and baseline reconciliation remain open.

## Baseline reproduction

The artifact helper passed the explicit overwrite choice to preflight, then
omitted it from the JSON writer, whose default permits replacement.
`tests/test_validation_report_no_overwrite.py` exercises 36 real CLI calls:
ordinary/scalable validation, CSV/JSON/Parquet, three competing-publication
phases and default/explicit overwrite. Inputs are seeded two-row fictional
bundles in bounded temporary locations.

On the unchanged source, 18 default cases incorrectly returned success
after a competing report was installed; all 18 explicit-overwrite controls
passed. The baseline log is
`/private/tmp/apa-after797/no-overwrite-baseline.log`. The baseline assertion
initially expected exit 74. Inspecting the existing parent-descriptor wrapper
corrected the expected refusal to `invalid_input` / exit 2 with the fixed
message `unsafe filesystem path`. The observed baseline successes remain
evidence of the overwrite defect, not evidence that subsequent preservation
assertions had passed on the old source.

## Implementation checks

With the explicit flag forwarded, all 36 cases pass. The 18 default refusals
preserve competing bytes and inode; all 18 authorized controls retain report
bytes. Both policies and all three formats pass input-immutability, disclosure
and staging/backup cleanup assertions. The log is
`/private/tmp/apa-after797/no-overwrite-fixed.log`.

The test calls real preflight and serialization and wraps both real kernel
installation primitives. It injects a competing destination after preflight,
after serialization or at staged-file installation, without intercepting
rollback links. The runtime patch adds only `overwrite=overwrite` to the
existing budgeted report writer call.

An encompassing focused run passed 213 tests, including the 36 new cases,
ordinary and scalable report deadline/rollback tests, MCP report publication,
path policy, I/O workflows, agent recovery, public contract fixtures and CLI
coverage. Eighteen unrelated doctor, profile-generation and transformation
cases were deselected. The separate documentation and OpenSpec inventory
run passed 82 tests, for 295 distinct passing tests in these two runs.
Logs are `/private/tmp/apa-after797/debt-focused.log` and
`/private/tmp/apa-after797/debt-docs.log`.

Ruff on the changed Python files, focused mypy, strict MkDocs, all 35 strict
OpenSpec items and `git diff --check` passed. The seven-row active inventory
includes the previous ordinary-report deadline change because this worktree
is separate from its prepared archive; publication will require integration
with the delivered archive before closing that historical entry.

## Independent review

Read-only review of the complete local delta found no actionable issues. It
confirmed that both validation branches retain the same budget, no-overwrite
uses the existing atomic link operation and explicit overwrite retains the
existing replacement/rollback behavior. The reviewer independently passed
160 runtime tests, including all 36 new race cases, and 85 documentation,
inventory and public-contract tests: 245 distinct tests. All 35 strict
OpenSpec items and `git diff --check` also passed.

The reviewed new regression module SHA-256 is
`f5ff548e669cde8e81f673120cffc2949962bcbc54d0c931f8d39ee23b9a46ff`.
No hosted CI, reviewed delivery or baseline reconciliation is claimed for
this local change. Only the delivery and baseline reconciliation task remains
open.
