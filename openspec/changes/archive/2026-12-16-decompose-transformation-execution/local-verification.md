# Local verification, 2026-12-15

## Snapshot and implementation

Base: fetched `origin/main`, `6b20ab6c1efe5fac495e15262673e87275086e1b`;
branch `codex/decompose-transformation-execution`, HEAD unchanged, divergence 0/0.
This uncommitted candidate preserves a separate copy of the previous local
application refactor and shrink work. Their original checkouts remain unchanged.
The earlier `separate-application-preparation/local-verification.md` describes
that earlier snapshot; its proposal-only description of this change is historical.

Only `io/transformation_execute.py` changes production code in this stage.
The orchestrator shrinks from 382 to 105 lines; preparation, row execution and
finalization helpers occupy 177, 147 and 25 lines. The file grows from 519 to 628
lines: this is responsibility separation, not a LOC or performance improvement.
All fourteen prepared-value fields and four row-result fields suppress repr.
Public wrapper/trace AST, publication, receipt issuance and registration remain
unchanged. No new module, dependency, action, public route or authority is added.

Reviewed file SHA-256 values:

- Before executor: `8148e03cf497f794c190cd855a2f188bab9a55238e04bf658e8d5ba901b3cb2d`.
- Final executor: `e1e59c1eba43310008fddefed5caaa73eb4b93049956e5b610b5d6f0a79cdcb5`.
- Seventeen pre-extraction characterization cases: `30dbd0e61ab544d7dd253db98a2394ab33ad39fd2acad8c93ea16f283528fe7f`.
- Five new private-value cases: `2a09ade44cdca77e384de3d82dc938d11337fb436a6f54c392a3d3d2efedb1fe`.

## Checks

On unchanged code, the affected baseline passed **576 tests, 4 skipped**. All
**17** new characterization cases passed before production movement. Each of the
three extraction slices passed **324** focused tests, Ruff and mypy. Expanded
interface/receipt/batch/native/SQL coverage passed **730 tests, 12 skipped**:
eight controlling-TTY fixture cases first failed under restricted execution,
then passed with access to the test TTY; no runtime fix was needed. The separate
five private-value tests and an independent rerun of all **22** new cases passed.

On CPython **3.14.2**, the combined `scripts/check_release.sh` completed:
**6490 passed, 25 skipped**, coverage **92.45%**. Ruff, mypy (178 source files),
compile, dependency licenses/compatibility, direct privacy/SQL gates, operational
budgets, schema freshness and synthetic quickstart all passed. Also passed:
`uv lock --check --offline`, strict MkDocs and all **35** strict OpenSpec items.
Final documentation/task bookkeeping is checked separately after this full run;
source and test bytes remain the reviewed ones.

The import inventory source digest is
`f9a8527e06a58a58c36f793dfa5c659153de0d5d599dd4ecaf264c61195e9393`:
176 modules, 962 eager / 133 deferred / 14 typing edges, zero eager cyclic
components and eight deferred components. The single additional eager edge is
the existing snapshot model imported for the new typed boundary; no module or
cyclic component is added. Source-tree size is 40359 to 40468 physical lines.

## Independent review and equivalence

A reviewer who authored none of the runtime/tests compared **188** bounded
fictional materials across the saved and final executors: **790 comparisons**,
150 successes and 640 refusals, **zero mismatches**. Every result field, exact
bytes, logical nulls, mapped masks, retention/provenance, failure category and
context, receipt calls, caller budget identity/checkpoint order and work counts
were compared. Coverage includes CSV, Parquet, frozen query snapshots, typed/domain
mappings, private derivation and seeded synthesis, direct/fallback preservation
verifier stubs and injected failures at every caller checkpoint in representative
runs. No second engine is retained in production code.

Independent structural checks passed **16 assertions**, including unchanged
public wrapper/trace/result AST, original injection seam, helper budget identity,
all eighteen repr exclusions, actual prepared/row representations (including
occupied synthesis configuration), and final bytes construction after validation.
Another **16** old/new cases used the unchanged real publication owner, covering
late schema/uniqueness failures, byte refusal, fsync rollback, replaced destination
identity and distinct cleanup errors. The test author separately reviewed sibling
runtime through AST/source comparison, excluding their own tests. The runtime
author independently reviewed the new tests/docs, excluding their own source.

No introduced runtime findings remain. The test/docs review found one P3 wording
error in the design's preparation sequence; it now says policy loading, effective
output admission, then evidence/type setup, matching original execution. Permanent
repr tests exercise source/mapping/null/row data; the independent temporary harness
also checks occupied synthesis state. Reviews are finite AI technical reviews of
this decomposition and governing/integration contracts on the complete captured
local snapshot, not a new review of every previously copied refactor file.

## Limits and remaining gates

Final synthesis reconciliation still omits forwarding the caller budget into its
nested validator. This pre-existing gap against the shared-budget target remains
an open corrective scope in `docs/development/roadmap-2027-debt-review.md`. The
mechanical extraction preserves delegation/checkpoint order; passing comparisons
does not certify stronger nested accounting or resolve the debt.

All inputs are fictional and bounded; no live database/provider or real input
execution is involved. Receipt-related tests use temporary fictional fixtures;
no operational receipt or dataset approval is issued. No human acceptance,
capacity/performance certification, other Python/platform matrix or public
activation is claimed. No remote CI, commit, push, PR, merge or release occurred.
The remote-CI/reviewed-delivery task remains open and this change is not archived.

Complete manifests, patches, commands, logs and reviewer-owned reports are local
ignored evidence under `.shrink/decomposition/evidence`; the report is
`.shrink/decomposition/REPORT.md`. Their complete-snapshot digests identify local
content, not a Git commit or release approval. A final manifest is generated only
after documentation freeze; ignored evidence is excluded to avoid circular hashes.
