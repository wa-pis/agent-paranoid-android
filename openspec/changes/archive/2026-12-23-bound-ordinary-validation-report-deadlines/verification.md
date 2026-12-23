# Local verification: ordinary CLI validation report publication

Source: exact main `be2ae374cee7a3f179310681f8b07725ec9bddc9`.
The inspected checkout is `5297bcc8d7479a17ea0caa168f97c6d5462a0a57`;
its tree matches that source. The local implementation retains the same
budget for validation and optional report publication. Delivery and baseline
reconciliation remain open.

## Baseline reproduction

At the baseline, the ordinary branch in `io/commands.py` created a
`GenerationBudget` for `validate_dataset` after input reading but did not
retain it. Report preflight and `write_json_artifact` consequently received
no budget.

The regression module `tests/test_ordinary_validation_report_deadlines.py`
exercises 24 real CLI calls against generated two-row fictional bundles:
CSV, JSON and Parquet; new report and explicit `--overwrite`; and expiry
after validation returns, after JSON serialization or during the real
post-install directory sync, plus timely controls. It invokes
`validate <spec> <bundle> --json --output <report>` and adds `--overwrite`
for the overwrite cases. A deterministic 60-second `GenerationBudget`
replaces only the invocation-budget factory. Interceptors delegate to real
validation, serialization and filesystem work, then advance the clock.
Input reading remains under its separate existing local budget.

On the exact source tree, all 18 expiry cases failed because the CLI
returned exit code 0 instead of the expected deadline failure. The six
timely cases passed, including expected report-byte comparisons. The log
is `/private/tmp/apa-after793/ordinary-report-baseline.log`. The expiry
cases fail at the CLI exit assertion; they are evidence of the missing
deadline propagation, not successful verification of future rollback or
error assertions.

An earlier six-case JSON-only probe also observed late new reports and
replacement of existing fictional report bytes at those three phases,
while the original validation budget was expired. No real data, database
or external source was used. Reproduction artifacts stay in bounded local
temporary locations.

## Local implementation checks

All 24 real CLI cases pass with the patch. They check the original allowance,
checkpoint ordering, unchanged input bytes, owned-artifact cleanup,
restoration after authorized overwrite, safe errors and timely report-byte
compatibility across CSV, JSON and Parquet. The three expiry phases stop
before the next phase; the directory-sync cases exercise the real installed
report before rollback.

An additional 61 tests passed across existing scalable report deadlines,
MCP report publication, path policy, agent recovery, validation utility,
public contract fixtures and the four ordinary CLI validation cases.
The 224 documentation and OpenSpec-inventory contract tests also passed,
for 309 distinct passing tests across these local checks. Ruff, focused
mypy, strict MkDocs and all 35 strict OpenSpec items passed.

## Independent review

Independent read-only review found no runtime issues and passed 186 focused
tests, including the new regressions, ordinary/scalable/MCP report handling,
readers, I/O workflows, path policy and recovery. The review clarified the
baseline paragraph above so that it describes the old defect rather than
the corrected candidate.

Fifteen real CLI comparisons with the exact source tree matched exit code,
stdout, stderr and report bytes: nine timely stdout/create/overwrite cases
across CSV, JSON and Parquet; three existing-destination errors; and three
unchanged no-output completions. The no-output checks separately confirmed
that the validation budget still starts after reading input. Input bytes
remained unchanged. The reviewed command helper SHA-256 is
`c4833fe1fbddef3eea24ea5c0c6a795dd5a3c48d3817444dc28d3c60865ec583`;
the new regression module is
`5b352e7fc32eadb6fc37f6f9295bbd65a4b0e2006a113b85687cc1814adcd2be`.

No hosted CI, reviewed delivery or baseline reconciliation is claimed for
this change at its original local checkpoint. The archive of #795 was delivered
by PR #796 as signed merge `e7ab194825a3b3893ea7781a4a99df440ed58d9b`.

## Synchronization for publication

The original local evidence above predates integration onto signed main
`e7ab194825a3b3893ea7781a4a99df440ed58d9b` (merged #796). Integration preserves all archived
OpenSpec files and baseline specifications from that main tree. The command
helper and new regression module retain their independently reviewed hashes.
Post-sync checks passed 310 distinct tests: 85 report/CLI/MCP/recovery/path
and public-contract tests, plus 225 documentation and inventory tests.
All 34 strict OpenSpec items, Ruff, focused mypy, strict MkDocs and
`git diff --check` passed. The six-row active inventory reproduces exactly;
the new change retains seven completed tasks and its delivery task remains
open. Independent review of the integrated candidate found no issues and
passed 16 metadata/archive/inventory tests plus four ordinary CSV report
deadline/timely cases. It confirmed the original runtime and regression
hashes, full preservation of the archived baseline and unchanged source
snapshot. The earlier 186-test and 15-comparison evidence therefore still
describes the same runtime and regression bytes.
