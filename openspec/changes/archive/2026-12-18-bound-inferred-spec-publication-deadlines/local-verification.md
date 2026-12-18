# Local verification: inferred-spec publication deadline

Recorded 2026-12-16 (Europe/Samara), local branch
`codex/archive-pr759-next-debt`, source/fetched `origin/main`
`ed700595bb3d422ad321dc8ee8ead7da3e5403a5`. This is a new bounded correction
following the separate PR #759 archival reconciliation. No commit, push,
remote CI, merged delivery, publication or dataset authorization is claimed.

## Reproduction and test identity

The read-only original-source probe returned expired success in nine fictional
registered-service cases (CSV, Parquet, PostgreSQL-query metadata), plus the
actual FastMCP handler. The handler returned `isError=False`, retained a spec
and accepted its 676-byte response against the byte allowance after time expired.
These are local SDK/service results, not wire/stdio acceptance or source access.

The initial 69-case regression snapshot was run before runtime edits:
66 failed and three passed. A later fixture assertion was corrected to the
original model's empty distribution `{}`, and additional SDK/concurrency/error
cases were added. Final test SHA-256:
`cd5dc4c89200e8d8315e01fdd0be9c8d868e004fb25f8edc578eb84f55188223`.
The identical final 84-case suite was rerun against the three original runtime
files in an isolated temporary source overlay: **72 failed, 12 passed**.
Failures include the old internal signatures lacking the proposed keyword-only
budget/overwrite arguments; these counts do not represent 72 separate runtime
bugs. The actual SDK late-success and destination-race cases demonstrate the
observable defect. Complete JSON/YAML byte hashes and fingerprint expectations
were captured from original no-budget behavior before runtime changes.

The final implementation passes **84 tests**. Existing inference, workflow,
CLI/MCP, writer, schema, safety and contract checks together pass **514 tests**;
focused mypy passes the three changed source modules, and focused Ruff passes.
Only bounded fictional metadata and temporary output paths are used. No database,
provider, real source rows, preservation receipts or external messages are used.

## Contract limits

The same original budget reaches MCP, artifact workflow and writer; direct
workflow calls create one bounded default when omitted. Phase completion,
serialization and atomic publication detect expiry. Existing identity-limited
rollback preserves concurrent replacements; MCP also atomically refuses a
newly competing regular file or symlink. Unsafe metadata keeps fixed sanitized
errors. Sufficient-budget JSON/YAML/YML bytes, model fingerprint, unknown
aggregate evidence, input immutability and work counters remain unchanged.
Legacy two-argument writer/atomic alias behavior remains compatible.

After an in-time atomic commit, a summary deadline failure returns an error
and retains the completed artifact. It grants no cleanup authority over that
path. Inner safety/planner loops, arbitrary parser/fsync interruption, global
transport deadlines and hard CPU/RSS preemption remain outside this correction.

## Full-gate follow-up

The first full gate passed lint, types, compilation, dependency gates and the
other 6,815 tests, with 25 conditional/platform skips and 92.58% coverage. Its
only two failures were reversible activation-patch composition: the retained
inference-heuristics overlay could not unwind the new MCP function body.
A separate test-only `inference-publication-budget-overlay.patch` represents
that current function delta and unwinds before the historical overlays. All
fourteen retained historical/test patches keep their exact bytes. Both
composition tests now pass and compare the complete composed MCP source as
well as CLI bytes. Empty context lines use the existing fixture format.
This adds no public tool, activation or dataset authority.

The fresh complete `scripts/check_release.sh` passed on the unchanged reviewed
core: **6,817 passed, 25 skipped**, **92.58% coverage** (299.98 seconds for
pytest). Full lint/types/compile, dependency licenses/compatibility, direct
privacy/SQL guards, operational budgets, both schema-freshness checks and
seeded quickstart smoke passed. The operational profile/generate/validate
measurements stayed below their existing 15-second/256-MiB ceilings. These are
finite local release checks, not remote CI or a performance/capacity campaign.

## Independent review

The unmodified [core review](independent-review.md) and
[file identities](reviewed-files.json) freeze 13 implementation, test, overlay,
proposal/design/delta and documentation files. Independent review passed
**448 tests**, **108 exact-base differential pairs** (54 workflow, 36 direct
MCP, 18 errors), **six publication/SDK edge probes**, both final composition
tests, Ruff and **34 strict OpenSpec entries**. No actionable finding remained.
All thirteen current core hashes match that reviewed candidate. The earlier
review's pending-full-gate wording records its own freeze time; the subsequently
completed gate is recorded above without rewriting that source-bound review.

The archive-only review and its 37 frozen files remain separate. Fourteen
retained patches, public fixtures, other runtime modules, ADRs, schemas,
dependencies and version retain their source bytes. Final task/inventory and
verification annotations receive separate focused bookkeeping checks; no full
runtime rerun is claimed for evidence-only annotations. The new OpenSpec remains
active with eight local tasks complete and its delivery task open.
Final post-gate documentation/inventory/activation bookkeeping: **70 passed**.

Temporary author proof is under
`/private/tmp/apa-pr759-archive-next-debt-20261216/inference-author/`; final
portable file identities and independent review are recorded separately.
