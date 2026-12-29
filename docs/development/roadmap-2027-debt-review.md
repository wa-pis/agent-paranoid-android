# 2027 roadmap: first technical debt investigation

2026-12-09, production-source base
`213b0232fa8783bca9dc0f49af4ee1f2defa96d9` (merged PR #740).
This pass inventories dependency structure and public API checks. It is not a
whole-repository security audit, import-execution proof or completed adapter
refactor. No production module, public export, activation or dataset permission
changes. The new script is repository tooling; its exact hash is in the report.

## Reproduction and scope

```sh
python3 scripts/inventory_imports.py > /tmp/apa-imports.json
python3 -m pytest -q tests/test_import_inventory.py tests/test_application_architecture.py tests/test_contract_fixtures.py
```

[Raw inventory](evidence/2027-debt-imports.json) binds the source tree and tool by
SHA-256. The tree digest frames sorted relative UTF-8 filenames with an 8-byte
big-endian name length, followed by filename and the SHA-256 digest bytes of the
file content. The script parses source with `ast`; it does not execute/import
the package or load optional providers. Synthetic tests include source that
would raise if executed.

Internal absolute and relative imports, package re-exports and submodule imports
are resolved against checked-in `.py` modules, including `__init__.py`. Function
and async-function imports are kept separate from eager imports. Imports under
exact `if TYPE_CHECKING` / `if typing.TYPE_CHECKING` guards are a third group;
the corresponding `else` branch retains its enclosing scope.

This is an approximate explicit-source graph: dynamic imports, implicit parent
package initialization, runtime rebinding and arbitrary condition evaluation are
not modeled. Other conditional imports are conservatively included. Therefore
an empty eager-cycle list is not proof that every import order works, and lazy
cycles are not automatically defects. The existing 28-module boundary gate
remains unchanged and has a narrower, documented purpose.

## Observations

- **174 modules**, **955 eager edges**, **135 function-deferred edges** and
  **14 typing-only edges**. No cyclic components in the explicit eager graph.
- Combining eager and deferred imports exposes **eight** cyclic components.
  These are review candidates, not eight reproduced runtime failures.
- All **67** supported package-root exports resolve and exactly match
  `public-python-api.json`. The fixture/signature gate passed; internal module
  paths in this report do not become supported public imports.
- The first naive graph counted `from test_data_agent.profiling import
  duckdb_distinct` as an attribute read from the package and invented a package/
  schema-profiler cycle. Correct submodule resolution removes it; a synthetic
  regression preserves that distinction. No runtime change was justified.

| Dependency group | Disposition / next evidence |
| --- | --- |
| `advisor` ↔ `providers.category_privacy` | Deferred privacy-helper path; confirm optional-provider ownership before any extraction. No import failure reproduced |
| `cli_parser`, `cli_presenter`, `cli_transformation_candidate` | Delayed command composition; preserve existing registrations and error presentation |
| `core.dataset`, `core.fingerprints`, `core.inference` | Deferred model/fingerprint binding; retain exact review identity and circular-import avoidance |
| `generation.constraint_solver`, `generation.relational_scenarios` | Deferred scenario integration; any extraction needs rule-budget and exact-count regressions |
| `io.scalable`, `io.workflows` | Deferred writer/workflow composition; preserve publication and generation-budget ownership |
| Eight `io.transformation_*` modules | Private/shared execution composition, not a new activation finding; changes require the applicable exact-source safety gates |
| `io.transformation_query_sessions`, `mcp_generator_server`, `mcp_transformation_candidate` | Confirmed maintenance coupling already documented in application boundaries; see next action below |
| `trino_auth`, `trino_config`, `trino_work_budget` | Deferred auth/config/error-budget dependencies; preserve sanitized errors and optional dependencies |

## Prioritized debt ledger

| Priority / item | Impact and concrete evidence | Owner / smallest next action / revisit condition |
| --- | --- | --- |
| P1: configured-session resolver ownership | `_ConfiguredQuerySessions.__init__` imports `resolve_workspace_path` from `mcp_generator_server`; the service reaches back into composition. Existing [application boundaries](../reference/application-boundaries.md) already disclose this exception; it is maintenance coupling, not evidence of unauthorized access | Maintainer; first trace every resolver caller and write an extraction proposal with workspace confinement, symlink, no-overwrite and expiry regressions. Revisit before altering configured-session composition; do not move a security boundary solely to erase a graph edge |
| P2: import-order coverage | Static boundary tests cover 28 named modules and exclude package initializers; whole-package static analysis cannot prove runtime initialization order | Maintainer; add a fresh-process import-order regression only when a specific order fails. No broad module rewrite without a reproduced failure |
| Verified checkpoint: public Python API | 67 names and signatures match the supported fixture; no incompatible change found in this pass | Maintainer; rerun contract gate on intentional public API changes. Do not regenerate fixtures merely to clear failures |
| Open: adapter duplication | PostgreSQL and Trino query routes both call `authorize_query_source` / `profile_validated_query`; source-specific session and acquisition logic differs. Named policy-owner checks pass, but this is not a full clone or semantic-equivalence audit | Maintainer; next compare actual duplicated acquisition/normalization paths and existing source/output parity tests. Retain unknown metadata and per-source read budgets; no unification based only on similar names |

The completed smoke remains separate capacity-limited evidence. Human security
review, external pilots, historical Trino configuration and profile provenance
remain open in their existing OpenSpec changes. This investigation changes no ADR
or accepted architectural decision; it supplies evidence for the next scoped
proposal rather than treating a progress note as refactor approval.


## Local verification

**95 tests passed** across the new synthetic import-inventory regressions and
existing architecture, public-contract and documentation gates. Ruff, focused
mypy, strict MkDocs and all **34** active/baseline OpenSpec items passed.
These are local evidence; the next draft PR records its own CI separately.


## Next bounded change: workspace resolver (historical proposal)

PR #741 merged as `08fb87c57d6d4f7c04c709c3345f1d3c77e9b2bd` after independent
technical review of `3a6affd9e3818f992e766a220459e90d86746a65` and 51 successful
checks (5 conditional skips). The merge tree matches that reviewed head.

At the proposal snapshot, OpenSpec change `extract-workspace-path-policy` proposed moving the
shared resolver below MCP composition while keeping operator-selected workspace
authority separate from requested session roots. Investigation found 27 direct
resolver calls and two runtime session-construction sites. Existing fictional
MCP/session/workflow/architecture/activation regressions pass (121 tests). Ten
additional characterization cases cover root refusal, traversal, symlinks,
helper flags, value-free error identity and dynamic wrapper configuration.

This step adds a proposal and tests only. Runtime extraction, exact-SHA review
and baseline reconciliation remain open. Session budget coupling is separate
debt; no public registration, dataset authorization or release changes follow.


## Workspace resolver implementation

Following merged PR #742 (`13bfeee613c8ace6af8f4758c42910ba6139f465`), the
internal `io/workspace_paths.py` now owns canonical confinement, root validation
and the shared error class. Server wrappers retain operator configuration and
input-refusal precedence. Both runtime compositions pass a distinct trusted
confinement root to the private session constructor. Contract fixture tooling
and direct fictional constructors were updated; checked-in public fixtures did
not change. A separate additive overlay preserves complete historical activation
patch composition and reversibility.

Focused evidence: 120 tests passed, including explicit-root isolation, existing
session/workflow/activation regressions, architecture and public contract
fixtures; Ruff and mypy passed. Final full-suite and exact-SHA review evidence
belongs in the implementation PR. This entry does not assert release acceptance,
new registration, external pilot evidence or dataset authorization. The broader
late session-budget dependency on MCP composition remains open.


Independent review of the initial extraction found that a second root
canonicalization could retarget confinement after a symlink replacement. Three
fictional regression cases reproduced acceptance at wrapper, helper and session
construction boundaries. The resolver now rejects any canonicalization that
differs from the already selected trusted root. Exact-source re-review and final
gates apply to the corrected commit, not the rejected initial candidate.


Corrected implementation evidence (`d6fe9b97bee6b65f12dff4c78921b91ff063770f`):
6327 tests passed, 25 conditional/environment-dependent tests skipped; coverage
92.29% passed the 85% gate. Fictional controlling-TTY tests ran with local PTY
access; no real approvals were issued. Independent technical/safety review
approved that complete runtime/policy SHA after the root-retarget fix, with
113 focused and 59 contract/MCP tests passing (6 conditional skips). This is an
agent review, not human acceptance or authorization of a dataset. Final delivery
metadata and remote CI are recorded in the implementation PR.


## Query adapter acquisition follow-up

The [bounded PostgreSQL/Trino comparison](query-adapter-debt-review.md) found
shared authorization and profile normalization already centralized, with genuine
source-specific session differences. It confirmed one PostgreSQL query-adapter
exception-context defect and scopes a detached generic-error correction with
fictional acquisition regressions. This is not a broad adapter rewrite or an
assertion that every acquisition path has been audited.

## Merged ownership follow-up

Both the resolver (#743) and per-request budget factory (#746) are merged.
Their complete requirements and scenarios already match baseline. The
[2026-12-11 reconciliation](session-boundary-archive-review.md) archives these two
completed changes and preserves all historical source-bound evidence. Session
resolver and budget reverse imports are closed in this scope; the broader
module-cycle, adapter-duplication and performance investigations remain open.

## Scalable publication follow-up

The 2026-12-12 bounded investigation used fetched main
`03763875c7754a0a974dc717f196297da2d58bf8` and source-bound investigation HEAD
`2e660b21bdd00117da2cfc49c8af42231315569c`, whose runtime modules match that
main. `io.workflows` defers loading the scalable engine until an explicit
execution policy selects it; `io.scalable` defers loading the common typed result.
Both requested fresh-process import orders passed. No import-order failure was
reproduced, and this work proposes no lazy-cycle refactor.

A P2 publication defect was reproduced with three fictional JSON rows, seed 12,
one worker and batch size two in a bounded temporary directory. Injecting an I/O
failure at the parent-directory fsync after the actual no-overwrite rename left
the new scalable bundle published while raising an error; retry then refused the
nonempty destination. The ordinary workflow removed its owned output under the
same failure. Existing overwrite rollback restored a fictional marker. A
completed-progress callback failure after successful publication retained the
new bundle in both overwrite modes, so broadening the outer exception cleanup
would change an unrelated post-commit behavior.

Eight existing focused regressions passed: output-limit preservation, progress
ordering, serial and later-entity deadlines, graph-cycle admission, ordinary
post-rename rollback and replacement-identity cleanup refusal. Existing scalable
disk/worker/cancellation cases cover failures before publication; they do not
exercise this post-rename failure. This bounded evidence does not establish a
privacy, SQL-authority or budget bypass, or whole-engine import/publication
coverage.

OpenSpec `rollback-scalable-publication` scopes cleanup to a failed no-overwrite
publication call and the original staging identity, retaining a replacement
directory/symlink, existing overwrite rollback and successfully committed output
after a completed-progress callback error. Final implementation SHA, new
regression results, applicable gates, independent exact-head review and remote CI
are separate implementation-PR evidence. No public activation, API-signature, artifact
fixture, dependency pin, budget, source access or release changes follow.

## CLI runtime-flag routing follow-up

The 2026-12-12 read-only investigation used fetched main
`03763875c7754a0a974dc717f196297da2d58bf8` and investigation HEAD
`8252b4ed806e2dc847f4609ca53f75d062bc7030`, whose CLI modules match that main.
The parser composes shared command registrars and the common-profile adapter;
candidate handlers defer presenter imports, and the presenter shares the parser's
versioned error writer. All six requested fresh-process import orders passed.
The public parser matched 30 fixture commands and both existing aliases. No
import-order or registration defect was reproduced.

A P2 argument-diagnostic defect was reproduced through
`build_parser(...).parse_args(...)` only. Argparse accepted root `--deb` and
`--js`, but early routing skipped only exact `--debug` / `--json`. A malformed
transformation cap therefore reflected a fictional rejected marker under either
abbreviation; `--js` also produced human stderr instead of JSON. Exact flags
retained the fixed transformation diagnostic and exact `--json` retained the
versioned response. No issuer, execution handler, source read or receipt was used.

All 31 existing focused parser/presenter/dispatch/help/completion regressions
passed before the fix. Their direct candidate-parser rejection checks do not
exercise this public-parser selection failure. OpenSpec
`redact-abbreviated-transformation-flags` scopes a correction that preserves
accepted unambiguous abbreviations, fixed transformation diagnostics and JSON
argument errors. Final implementation SHA, new regression results, independent
exact-head review and remote CI are separate draft-PR evidence. No cycle
refactor, activation, public fixture, budget, dependency pin or release changes
follow from this investigation.

## Relational scenario key-cell follow-up

The bounded investigation used fetched main
`03763875c7754a0a974dc717f196297da2d58bf8` and investigation source
`d32d774ece4e424e68e234d572f1c231861af272`, whose solver/scenario modules match
that main. `constraint_solver` defers explicit scenario allocation, and the
allocator reuses relationship ordering and assignment for unselected edges.
The shared invocation budget, bounded key preview, seed/spec/size binding,
count-only reconciliation and rollback retain their existing owners.

A P2 in-memory integrity defect was reproduced with three fictional parent
dictionaries, six child positions, explicit fan-out `(1,2,3)`, seed 7 and a
one-second GenerationBudget. With six references to one child dictionary, the
helper returned successful preview evidence `(1,2,3)` while actual committed
fan-out was `(0,6,0)`. Separate dictionaries satisfy the same declaration.
Preview creates separate projected dictionaries, but commit follows repeated
references to the same original mutable key cell.

`solve_constraints` is a supported package-root export in the frozen Python
fixture and stability map; its identity matches the examined solver. The
reproduction therefore reaches the supported Python mutation surface. Ordinary
generation creates distinct dictionaries, and mandatory validation rejected the
divergent result before writer publication. Incorrect publication, PII disclosure
and a budget bypass were not established. No suite was duplicated for this
in-memory probe, and no external source or output destination was used.

OpenSpec `reject-aliased-relational-key-cells` scopes rejection to repeated
projected `(row identity, field name)` cells before mutation. Distinct equal-value
rows, shared dictionaries with disjoint projected fields and omitted-scenario
behavior remain compatible. Final implementation SHA, new regressions,
applicable checks, independent exact-head review and CI belong to its own draft
PR. This changes no accepted architecture, API signature, public fixture,
registration, activation, dependency pin, default budget or release.

## Merged corrective changes and archival follow-up

The three corrective changes above were subsequently delivered and merged as
PRs #753–755. The [2026-12-15 reconciliation](corrective-boundary-archive-review.md)
records their exact independently reviewed delivery/merge identities, remote
CI and complete baseline coverage: three requirements and thirteen scenarios.
Their original proposal/tasks/delta files are archived byte-for-byte; separate
dispositions record closure without rewriting the source-bound investigation
sections above or claiming human acceptance. The current inventory retains the
other evidence gaps and the new local refactor proposals as active work.

The accompanying architecture guards cover the existing PostgreSQL/JDBC and
shared SQL-query owners without moving runtime policy. Resolver and session
budget ownership remain closed. No reproduced lazy import-order failure or
new evidence for combining adapter acquisition follows from this bookkeeping.


## 2026-12-15: final transformation validation budget delegation

The local executor decomposition exposed an existing implementation gap: final
synthesis reconciliation calls `assert_generated_dataset_valid(..., spec)` without
forwarding its caller's budget, then checks the original budget after return.
The nested validator creates a default allowance. This is a discrepancy against
the shared-budget target, not a changed ADR or authority to reset work.

The mechanical extraction preserves the original call and checkpoint order so
its old/new evidence remains interpretable. A separate corrective scope must
forward the budget with direct/shared-consumer accounting, deadline and failure
precedence regressions. It remains open and is not certified away by the
[decomposition candidate](transformation-execution-refactor-plan.md). No limit,
policy, source authority or public activation changes in this observation.


## 2026-12-15: local correction of final validation budget delegation

The separate corrective candidate forwards the existing caller budget into
`assert_generated_dataset_valid` at final transformation projection validation.
Multiple projections and shared batch inputs retain the original counter and
clock. Previously omitted final work can now exhaust the remaining allowance.
No capacity ceiling, accepted ADR, receipt authority or error/publication owner
changes. The earlier decomposition-stage open-gap statement describes its saved
snapshot, not this subsequent candidate.

New fictional regressions reproduced sixteen failures before the one-keyword
correction and all eighteen pass afterward. The combined focused set passed
362 tests. Independent old/new comparisons preserve all result fields with
ample budgets; controlled work/deadline and publication cases verify the
intentional earlier refusal. Full final checks and complete-snapshot evidence
are recorded separately under
`openspec/changes/share-transformation-final-validation-budget/local-verification.md`.
The implementation gap is corrected locally; remote CI/reviewed delivery remain
open and no release, dataset approval or new activation is claimed.


## 2026-12-16: merged refactor and final-validation budget closure

The three local candidates above were subsequently delivered together in
[PR #757](https://github.com/wa-pis/agent-paranoid-android/pull/757): reviewed head
`46725c7b5cbec107499f90e9f7317496e883f677`, ordinary merge
`26bf4e65697aa08015ae33fe50a1282d464fee2f`. Their Git trees are identical.
The [2026-12-16 reconciliation](refactor-boundary-archive-review.md) records the
exact independent technical review and successful head/post-merge checks.

Normal archival newly integrated the complete three requirements and twelve
scenarios into the canonical `public-contracts` and
`selective-source-transformation` baselines. All fifteen original files retain
their historical bytes; separate dispositions close the remote-CI and reviewed
delivery tasks. The earlier local-only snapshots, missing-delegation observation
and unchecked historical tasks remain intact rather than being presented as
current blockers. The corrected final transformation validation delegation is
closed in this scope; it does not certify budget enforcement inside every
validation operation. Broader performance and adapter investigations and the
remaining human/external evidence gaps stay separate. No new source access,
approval, registration, activation, dependency, capacity ceiling or release
follows from this reconciliation.


## 2026-12-16: schema traversal deadline follow-up

After the three merged refactor changes were reconciled and archived, the next
bounded debt investigation reproduced delayed schema rejection on merged main
`26bf4e65697aa08015ae33fe50a1282d464fee2f`. Public `validate_dataset` and
`generate_dataset`, including mandatory generation without optional reports,
continued checking eleven additional cells after a controlled deadline expired
inside the first of twelve cells. Subsequent validation rejected the run; this
is not evidence of successful publication or a schema/privacy bypass.

The new `bound-schema-validation-deadlines` OpenSpec change adds schema-specific
deadline checkpoints and forwards the original budget at
all three production call sites. It keeps existing native/business-rule work
accounting unchanged. Normalization/privacy traversal, large-scale performance
claims and new source/activation authority are outside this bounded correction.
Local verification records 6,546 passing tests, 25 skipped and 92.46% coverage;
strict documentation and OpenSpec checks pass. Separate independent review
finds no remaining issue after 1,000 ample-budget old/new comparisons and
controlled-clock probes. The change retains its local verification/review
records. Remote delivery remains open until the candidate is committed,
checked and merged; this new change stays active.


## 2026-12-16: merged schema deadline closure

The schema correction above was subsequently delivered in
[PR #758](https://github.com/wa-pis/agent-paranoid-android/pull/758), reviewed head
`cbf33206acc5d5fe457d62e3a8dce7eb02b37f2e`, ordinary merge
`31ed9b3595c7da1f8255b05acfc225af82bbdc38`; both have tree
`2b476d3ed8ee02b03db38f8b7595ad15e57b9d4f`. The
[archival review and source-bound manifest](schema-deadline-archive-review.md)
record independent exact-head review 6365521068, successful head/main checks
and all five successful post-merge workflows. This closes the scoped remote-CI
and reviewed-delivery gate. It is technical AI review, not human acceptance.

Normal archival newly integrated the complete schema deadline requirement and
five scenarios into `dataset-validation`, where the whole body was absent.
All six original files remain byte-for-byte unchanged; a separate disposition
records closure while retaining the historical unchecked task and local-only
statements above. Fourteen retained activation patches are unchanged. The
correction establishes cooperative schema checkpoints, not deadline enforcement
inside every normalization/privacy operation or hard CPU/RSS interruption.
Remaining evidence gaps and broader performance/adapter debt retain their own
gates. No source access, budget ceiling, receipt authority, approval,
registration, activation, dependency, version, release or dataset authorization
follows from this reconciliation.


## 2026-12-16: generated-row privacy deadline follow-up

After reconciling the delivered schema deadline, finite fictional probes found
a stronger remaining time-enforcement gap in generated-row privacy validation.
Mixed generation with disabled reports returned six rows after expiry inside
the first of twelve detector calls, performing eleven more. A separate negative
probe expired at the first of twelve field-policy preparations and returned
after eleven further preparations; its null values do not call the detector.
Valid generation rejected later at schema entry. Privacy classification still
ran; this is a missing cooperative deadline, not a content-policy bypass.

The `bound-generated-privacy-validation-deadlines` proposal covers only this
helper and its three existing callers in reports, mandatory validation and
PostgreSQL SQL rendering. It preserves privacy decisions and native/business
rule-work counters. Normalization independently has delayed rejection (twelve
parses, eleven after expiry) and stays next in the ranked queue, ahead of the
unproven scalable entity-writer and capacity-calibration extractions. Spec/profile
privacy scans, hard CPU/RSS limits and new activation remain outside this scope.

The local correction and independent review are recorded in the active change.
The full local gate passed 6,603 tests with 25 skipped and 92.46% coverage;
strict documentation and all 34 OpenSpec entries passed. The independent reviewer
passed 216 focused tests, compared 2,324 privacy cases and verified deterministic
generation/report/SQL and all four fictional transformation formats without
remaining findings. These results establish this local correction, not universal
inner-loop deadline enforcement. Commit, push, remote CI and reviewed merged
delivery remain separate pending work; the new change stays active.


## 2026-12-16: dataset normalization deadline follow-up

After the locally reviewed privacy correction, the next bounded investigation
used freshly fetched default `origin/main`
`31ed9b3595c7da1f8255b05acfc225af82bbdc38` plus the preserved local candidate.
All 37 prior changed/deleted paths were copied with exact hashes into isolated
`codex/bound-normalization-deadlines`; the original checkout remains untouched.
The earlier source-bound verification and review files retain their historical
bytes; they do not certify new changes to shared documents or runtime.

Twenty-seven finite fictional report/combined-validation/SQL probes across
valid/mixed/negative modes and tall/wide/final-cell layouts showed that the
normalizer returned a converted view after expiry; twelve-cell cases performed
eleven late parses before the outer deadline rejected. Another probe performed
`row.copy()` after expiry in the final parser. This is delayed cooperative
refusal, not evidence of successful public return, publication or a policy
bypass. Direct `generate_dataset` and transformation synthesis do not normalize.

The `bound-dataset-normalization-deadlines` proposal covers the helper and its
two existing reconciliation callers. It adds preparation/traversal/completion
checkpoints and a post-parser check before row copy/assignment, sharing the
original time allowance without rule-work charges. Parsing, ordered errors,
copy-on-write identity, caller immutability and text/DECIMAL policy remain the
same with sufficient time. Spec/profile scans, a single operation's hard CPU/RSS
preemption and new activation remain outside this correction.

The local correction and separate independent review are recorded in the active
change. The full local gate passed 6,677 tests with 25 skipped and 92.47%
coverage; strict documentation and all 35 OpenSpec entries passed. The independent
reviewer passed 273 focused tests, compared 730 normalization cases and verified
report/combined/SQL/seeded-report compatibility and five actual publication pairs
without remaining findings. A separate inherited-integrity audit confirms the
prior snapshot and historical records remain intact. These results establish
cooperative normalization refusal, not universal deadline enforcement or hard
CPU/RSS interruption. Commit, push, remote CI and reviewed merged delivery remain
pending; this new change stays active. The unproven scalable entity-writer and
capacity-calibration extractions retain their later mechanical debt scope.


## 2026-12-16: scalable entity writer extraction

After the locally reviewed normalization correction, the next mechanical debt
item separates the 166-line scalable bundle coordinator's per-entity writer.
Freshly resolved/fetched default `origin/main` remains
`31ed9b3595c7da1f8255b05acfc225af82bbdc38`. All 46 earlier changed/deleted paths
were copied with exact hashes into `codex/extract-scalable-entity-writer`; the
previous checkout and its source-bound evidence remain unchanged. No behavior
defect or capacity gain is claimed.

The `extract-scalable-entity-writer` OpenSpec moves one entity's limited file,
CSV/JSON/Parquet lifetime and batch consumption into `io.scalable_writer`.
The coordinator becomes 78 lines and retains `_batches`, budget creation,
metadata/report/manifest, staging identity and publication/rollback/completed
notification. A typed invocation-local state keeps cross-entity byte/memory and
relationship/statistics/progress accumulation in the original per-batch order.
Existing writer-class identity and live JSON-row cap remain effective. The new
owner cannot import coordinator/workflows/agent/CLI/MCP back, schedule processes,
create an allowance or publish a bundle. This follows ADR-0003/0005/0014/0015
without reopening their decisions.

Eight new public behavior-preservation tests passed before extraction; the
existing capacity/relational baseline passed 74 tests with one actual Linux-only
skip. Existing identity/overwrite/post-commit publication tests remain separate
and unchanged. The new failure case starts real workers before disk failure,
then verifies child/staging cleanup and old-output preservation. Real timing/RSS
statistics and their manifest digest are observational; whole-artifact byte
comparisons require controlled clocks, memory and task timings. Source-free
policy, seeded dataset contents, formats, public signatures, limits and callbacks
remain the preservation contract; no public feature/release note is added for
this internal move.

Local verification and separate independent review live in the active change.
Commit, push, remote CI, reviewed merged delivery and later archival remain
pending. Capacity-calibration separation remains the next mechanical debt item;
broader source/performance/hard-resource evidence gates retain their own scope.

The repeated full local gate passed 6,707 tests with 25 skips and
92.49% coverage. Its first run exposed two retained activation-patch
composition failures (independent finding R1); additive ownership notes restore
all original historical context and all fourteen patch bytes remain intact.
Both focused composition tests now pass. Independent review passed 168 focused
tests with one actual platform skip, six controlled whole-artifact pairs,
twelve real one/two-worker pairs, three edge pairs and eleven failure/limit
pairs. No finding remains after correction and final evidence review. Final
strict documentation, OpenSpec and inventory results bind this local candidate;
remote delivery and archival remain open. The extraction adds 52 aggregate
runtime lines (279 -> 175 + 156); no net shrink or capacity gain is claimed.

## 2026-12-16: capacity calibration extraction

Following the locally reviewed entity-writer extraction, the next mechanical
item separates opt-in calibration from the 240-line capacity module (141-line
public estimator, 49-line worker). Default `origin/main` was freshly resolved
and fetched at `31ed9b3595c7da1f8255b05acfc225af82bbdc38`, with zero divergence.
All 59 prior changed/deleted paths were copied with exact hashes to
`codex/extract-capacity-calibration`; the prior checkout and its source-bound
records remain unchanged. No defect, shrink, speedup or capacity gain is claimed.

The `extract-capacity-calibration` OpenSpec keeps public safety/schema/forecast,
initial findings and opt-in admission in `io.capacity`. The lower calibration
owner receives typed original inputs and an explicit findings callback, owns
calibration cache/sample/process/extrapolation and the moved worker, and keeps
the old module entry through a same-function alias. Preserve exact numeric-only
cache policy, key/TTL/nonoverwrite, unknown reasons, resource/error/cleanup
order and measured extrapolation. Lazy worker bundle generation is necessary;
reverse coordinator/CLI/MCP/agent dependencies are forbidden. This follows
ADR-0005/0015/0027 without changing accepted decisions or canonical baselines.

Pre-extraction characterization, real supported format/engine checks, full
local gates and independent old/new/source-integrity review remain required.
No public release note is needed for this internal move. Commit, push, remote
CI, reviewed merged delivery and archival remain pending.

The extraction leaves a 13-line public estimator (141 previously); the complete
runtime is 55 + 214 = 269 lines compared with 240 (+29), with no shrink or
performance claim. Sixteen new public characterization tests passed before any
runtime edit; the final author pair passed 75. Independent review passed 154
focused cases with one actual platform skip, 56 controlled exact result/cache/
child-protocol pairs and nine real all-format/engine calibration pairs with
only the four declared observational timing fields excluded. No runtime/test
finding remains. The full local gate passed 6,731 tests, 25 skips,
with 92.52% coverage. Strict docs, all 37 OpenSpec entries and final integrity
checks are recorded in the active change; prior eight inventory rows and all
historical source-bound records remain intact. Local tasks complete eight of
nine, with commit/push/remote CI/reviewed merged delivery still open. Remaining
broad capacity/performance and source-evidence gates keep their separate scope;
this closes only the planned mechanical calibration extraction locally.

## 2026-12-16: final accumulated local review

The complete 69-path candidate against freshly fetched `origin/main`
`31ed9b3595c7da1f8255b05acfc225af82bbdc38` received three fresh independent
reviews: validation/privacy, I/O/architecture and contracts/archive/evidence.
No actionable finding remained; no runtime/test/specification fix was needed.
Validation passed 368 focused tests and 3,600 comparisons across 1,200 fictional
cases. I/O passed 192 tests with one actual platform skip and 28 controlled
HEAD/candidate cases. Contracts passed 66 documentation/inventory tests and
37 strict OpenSpec entries, plus fresh exact archival-delivery verification.
The previous complete gate (6,731 passed, 25 skipped, 92.52%) is reused only
after exact original-candidate/base/package identity checks; the new edits are
consolidated review records and this append. The original checkout, all prior
source-bound records, the nine-entry inventory and open delivery gates remain
intact. The [final review](final-local-refactor-review-2026-12-16.md) binds the
77-path candidate and prepared complete patch/focused commit plan. No commit,
push, remote CI, future exact-commit acceptance or release is claimed.

## 2026-12-16: reviewed delivery and baseline closure of PR #759

The four preceding local corrections/extractions were delivered together in
[PR #759](https://github.com/wa-pis/agent-paranoid-android/pull/759): reviewed head
`560990c089ed8f349e576e7281381adbf4674304`, ordinary merge
`ed700595bb3d422ad321dc8ee8ead7da3e5403a5`. Both share tree
`c3dc093d98b63a9e7150b0cd4609d3af766f8a00`. The
[independent technical review](https://github.com/wa-pis/agent-paranoid-android/pull/759#pullrequestreview-6371712687)
records three fresh non-author review scopes without actionable findings,
520 focused tests, independent base comparisons and supplemental integration
checks. All applicable head checks and all five merge push workflows passed;
conditional skips remain distinct from performed checks. This is technical AI
review, not human acceptance or dataset authorization.

The [four-change reconciliation](pr759-refactor-archive-review.md) records fresh
delivery verification and the complete source-byte manifest. The two deadline
requirements and their ten scenarios are integrated once into
`dataset-validation`; the two ownership requirements and their eleven scenarios
are integrated once into `public-contracts`. All 28 historical originals,
including unchecked delivery tasks and earlier local-only evidence, are retained
byte-for-byte in the four dated archives. Separate dispositions record that the
delivery gate has now been met. Existing evidence/manifests and all fourteen
activation patches retain their original scope and bytes.

This closes only generated-row privacy/normalization deadline propagation and
the two mechanical I/O extractions. Five earlier active work/evidence changes
retain their separate gates. Spec/profile safety scans and broader performance,
adapter and hard-resource investigations remain open; the next bounded task
must be justified independently. This reconciliation changes no runtime,
source access, budget ceiling, receipt authority, public registration,
activation, dependency, version, release or dataset permission.


## 2026-12-16: next bounded debt — inferred-spec publication deadline

A separate read-only probe on fetched main
`ed700595bb3d422ad321dc8ee8ead7da3e5403a5` reproduced successful expired
profile-to-spec inference. Nine registered-service cases used fictional CSV,
Parquet and PostgreSQL-query metadata, with either twelve fields, twelve
categories or a single candidate. Expiring the original one-second request in
the first real safety detector still returned success and retained a new spec.
The actual FastMCP handler also returned `isError=False`; its 676-byte response
was accepted by the byte allowance after time expired. This is SDK/service
evidence, not a wire/stdio campaign, source access or a privacy-policy bypass.

The next P2 correction is
`openspec/changes/bound-inferred-spec-publication-deadlines/proposal.md`.
MCP captures and passes its original budget through the artifact workflow and
spec writer. Existing phases check completion before admitting the next phase;
JSON/YAML serialization and atomic publication use the same budget. The workflow
creates one bounded default when omitted. MCP publication atomically refuses a
concurrently created destination. Existing root planner API, deterministic work
counters, source-free decisions, legacy writer defaults and resource ceilings
retain their scope.

Safety/planner inner-loop traversal remains a separate debt. A second probe
found delayed refusal in generation, validation and PostgreSQL SQL rendering:
eleven additional detector calls after expiry in twelve-candidate examples,
then an existing outer refusal. It did not reproduce successful late output
on those routes. The chosen correction addresses the demonstrated successful
inference publication; it does not claim inner-loop or hard CPU/RSS preemption,
a global transport deadline, new activation or dataset authority. A response
failure after an already successful atomic commit retains the completed file.


The correction is implemented locally. Its final 84-case suite passes, with
514 author-focused tests, 448 independent tests, 108 exact-base comparison
pairs and six independent publication/SDK probes. The initial full gate exposed
only two historical-patch composition failures; a separate reversible test
overlay fixes these while preserving all fourteen retained patch bytes. The
fresh full gate passes **6,817 tests, 25 skips, 92.58% coverage**, including
lint/types, dependencies, operational budgets, schema freshness and seeded
quickstart. Strict docs and all 34 OpenSpec entries pass. The independent core
review has no actionable findings and binds unchanged source/test/doc hashes.

The new change's `local-verification.md`, `independent-review.md` and
`reviewed-files.json` distinguish original-source reproduction, historical red
snapshots, final test identity, current checks and the separate delivery gate.
The current inventory has the five earlier active changes plus this new change.
Its eight local tasks are complete; commit, push, remote CI and reviewed merged
delivery remain open. No release, dependency/version change, real-data access,
receipt, new activation or user dataset approval is performed.


## 2026-12-18: inferred-spec publication deadline baselined

[PR #765](https://github.com/wa-pis/agent-paranoid-android/pull/765) delivered
the reviewed inference deadline change at merge `82c9c4798573934a5b3293aa7acf060828da2b44`.
After Docker Hub recovered, three AMD64 Trivy scans still blocked containers
on that merge because of Debian `login` and `passwd`.
[PR #766](https://github.com/wa-pis/agent-paranoid-android/pull/766) fixed those
packages. The successor `19cd63c0638bb762cf4662f35fea1f439993316f` differs from
the #765 merge only in `Dockerfile`. All five push workflows passed there
(51 successful checks, four conditional skips), including six container builds
and workload checks and all three existing AMD64 Trivy scans.

The [archive evidence](evidence/2027-inference-publication-deadline-archive.json)
retains both historical #765 main snapshots and the successful successor checks.
Normal archival integrates one complete requirement with five scenarios into
`safe-mcp-workflow` and preserves seven original files byte-for-byte, including
the historical task file. The disposition records closure separately; the
current inventory now has five active changes. The archive changes no runtime.


## 2026-12-17: next P2 — dataset specification safety deadlines

A fresh bounded fictional probe on the exact `82c9c479` tree observed eleven
additional classifications after expiry in a twelve-candidate scan on each of
generation preflight, mandatory post-solve validation, report validation and
PostgreSQL SQL rendering. These four paths rejected later at an outer
checkpoint. Additional focused cases reproduced successful expired scalable
admission. The new
`openspec/changes/bound-dataset-spec-safety-deadlines` change checks the original
invocation budget inside the shared spec scan and its covered callers, with no
rule-work charge and unchanged classification policy. Profile/planner scanning
and hard preemption remain separate work.


## 2026-12-18: DatasetSpec safety deadline baselined

[PR #768](https://github.com/wa-pis/agent-paranoid-android/pull/768) delivered the bounded DatasetSpec safety scan.
The [independent review](https://github.com/wa-pis/agent-paranoid-android/pull/768#pullrequestreview-6407456469) confirmed that the final
head `13978d9162b535491538f60b5641eef09693ef8a` preserves forecast and approval behavior without
resetting the scalable writer's deadline. Merge `7980eb178eb0b16a1db640e2291da52d35fb0bca` retains the exact
reviewed tree; all five push workflows passed, with 51
successful checks and 4 conditional skips.

The [archive evidence](evidence/2027-dataset-spec-safety-deadline-archive.json) records
one complete requirement with seven scenarios added to `dataset-validation`
and five original files preserved byte-for-byte. The current inventory returns
to five active changes. Profile scanning and planner traversal remain separate
work.

## 2026-12-18: profile workflow safety deadlines baselined

[PR #770](https://github.com/wa-pis/agent-paranoid-android/pull/770) made both artifact workflow profile scans
use the invocation's existing deadline, including cooperative checks after
classifier results. The exact reviewed head passed the PR checks, and all five
push workflows passed on merge `0c31d7a1a744d76818be8a2713fe9624a4143293`.

The [archive evidence](evidence/2027-profile-workflow-safety-deadline-archive.json) records the reviewed
head, main checks and hashes of the five preserved files. The archive adds
one requirement with three scenarios to `artifact-contract`. The planner's
nested scans and MCP inference input checks remain separate follow-up work.

## 2026-12-18: inference planner safety deadlines baselined

[PR #772](https://github.com/wa-pis/agent-paranoid-android/pull/772) passes the original artifact invocation budget into
the planner's profile scan and its existing conditional built-spec scan. All five
push workflows passed on the exact signed merge `fced331b69f4c66f0ea9489f2447812d6337a11d`.

The [archive evidence](evidence/2027-inference-planner-safety-deadline-archive.json) records the reviewed head,
merged checks and the five original file digests. The complete requirement and
two scenarios are integrated in `artifact-contract`. The MCP inference input
safety scans remain separate follow-up work.

## 2026-12-18: next P2 — MCP inference input safety deadlines

On `fced331b`, fictional strict SDK requests still started another category
check after expiry in each of three cases: saved input after loading, inline
input inside the loader, and inline input in the common post-load scan. The new
`openspec/changes/bound-mcp-inference-profile-input-deadlines` change passes the
original invocation budget to both existing completed-profile safety scans. The
same requests now stop before the next category or artifact workflow. Legacy
normalization and hard preemption remain separate work.

## 2026-12-18: MCP inference input safety deadlines baselined

[PR #774](https://github.com/wa-pis/agent-paranoid-android/pull/774) bounded both completed-profile input safety scans
under the original MCP inference deadline. All five push workflows passed
on the exact signed merge `494a4c54c7e0751ada73d1ce49235003221a58e4`.

The [archive evidence](evidence/2027-mcp-inference-profile-input-deadline-archive.json) records the
exact-head review, merged checks and five preserved source files. The
`safe-mcp-workflow` baseline now contains the complete amended requirement:
five existing scenarios and one new scenario for expiry between categories.
Legacy profile normalization and hard preemption were outside this change.

## 2026-12-18: next P2 — legacy MCP profile normalization deadlines

On `494a4c54`, saved and inline strict MCP requests with fictional legacy
`columns` profiles each started three more classifications after expiry in the
first classifier. The outer checkpoint rejected the request, but only after
normalization finished. The new
`openspec/changes/bound-mcp-legacy-profile-normalization-deadlines` change checks the original
invocation budget in the legacy metadata adapter and retains shape selection,
privacy policy, output bytes on time and existing work accounting. Parsing and
individual metadata operations remain cooperative.

## 2026-12-19: legacy MCP profile normalization deadlines baselined

[PR #776](https://github.com/wa-pis/agent-paranoid-android/pull/776) made saved and inline legacy profile normalization
cooperative under the original inference deadline. All five push workflows
passed on signed merge `73c6a7b189322cae7c5a74330139b7ac840d2ac3`.

The [archive evidence](evidence/2027-mcp-legacy-profile-normalization-deadline-archive.json) records the exact-head review,
merged checks and five byte-preserved source files. The complete requirement
and two scenarios are added to `safe-mcp-workflow`; the current inventory
returns to five active changes. This archive changes no runtime.

## 2026-12-19: next P2 — MCP validation report deadlines

On `73c6a7b1`, strict MCP validation of a valid two-row fictional bundle
returned success after the original request expired during response preparation,
report serialization, or directory sync after report installation. Both
file-producing cases left a report on disk.
The `openspec/changes/bound-mcp-validation-report-deadlines` change checks the
same request at existing validation boundaries, prepares the response before
publication and passes the deadline into the atomic no-overwrite write. Timely
report bytes, validation-engine limits and CLI behavior remain unchanged.

## 2026-12-20: MCP validation report deadlines baselined

[PR #778](https://github.com/wa-pis/agent-paranoid-android/pull/778) retained the original request deadline through MCP
validation, response preparation and optional report publication. All five
push workflows passed on signed merge `2e6b067b1f4134335f393e9f1d70b99f088f74d5`.

The [archive evidence](evidence/2027-mcp-validation-report-deadline-archive.json) records the exact-head review,
merged checks and five byte-preserved source files. One complete requirement
and four scenarios are added to `safe-mcp-workflow` alongside the existing
manifest gate. The inventory returns to five active changes. This archive
changes no runtime.

## 2026-12-20: next P2 — MCP Parquet profile finalization deadlines

On `2e6b067b`, a strict MCP request with a fictional four-field Parquet file
continued checking later names and fields or started serialization after its
deadline. It eventually returned a deadline error without writing a profile.
The `openspec/changes/bound-mcp-parquet-profile-finalization-deadlines` change checks the
existing budget during post-adapter safety and before each publication phase.
On-time profile bytes, disclosure rules and file limits stay the same.
Parquet adapter row-group loops and native decoding remain separate work.

## 2026-12-21: MCP Parquet profile finalization deadlines baselined

[PR #780](https://github.com/wa-pis/agent-paranoid-android/pull/780) carries the original MCP request deadline
through schema-name checks, completed-profile safety and publication. All
five push workflows passed on signed merge `0cacc7dab9df3ae8301fb9d55f041523bdf3beee`.

The [archive evidence](evidence/2027-mcp-parquet-profile-finalization-deadline-archive.json) records the exact
reviewed head, merge checks and five preserved source files. One requirement
and three scenarios are now in `safe-mcp-workflow`. The current inventory
returns to five active changes. Reading and decoding inside the Parquet
adapter remain separate from this finalization contract.

## 2026-12-21: next P2 — Parquet row-group read deadlines

On `0cacc7dab`, fictional Parquet probes found that a late Arrow iterator
advance can decode another batch and that footer-size and null-statistics
walks can visit later groups after expiry. Requests that expired during
the scan failed without publishing a profile.
The proposal in `openspec/changes/bound-parquet-row-group-read-deadlines` defines where the shared
profiler shall check the original local and captured MCP deadlines before
admitting more work. This is separate from MCP publication after profiling
and from the standalone Parquet validation reader.

The local implementation now checks the same budget before selecting the
next group and before and after each Arrow batch advance, including
exhaustion. It also checks the footer size and null-statistics walks.
The OpenSpec verification records parity for timely inputs and the added
cost of reading many tiny groups. The change remains active until reviewed
delivery and baseline reconciliation.

## 2026-12-21: Parquet row-group read deadlines baselined

[PR #783](https://github.com/wa-pis/agent-paranoid-android/pull/783) checks the
existing local and captured MCP deadlines during Parquet row-group reads and
footer metadata inspection. All five push workflows passed on signed merge
`a75111c537ed8d07ac3897ba4054ba96cf52af03`.

The [archive evidence](evidence/2027-parquet-row-group-read-deadline-archive.json) records the
exact reviewed implementation, CI results and five preserved source files.
One requirement and four scenarios are now in `safe-csv-profiling`; the active
inventory returns to five changes. The validation reader and caller
finalization remain separate from this contract.

## 2026-12-21: next P2 — CLI Parquet profile finalization

On signed merge `a75111c5`, the shared adapter stops work at its deadline,
but the CLI can still check later profile fields, serialize JSON and install
the artifact after that deadline. Fictional probes also reproduced a late
overwrite. MCP finalization is already covered by #780.

The `openspec/changes/bound-cli-parquet-profile-finalization-deadlines` change
carries one local budget through CLI safety checks, serialization, and
publication. It uses the existing atomic writer, leaves competing
destinations alone on a detected conflict, and reports success from the
profile in memory. The separately identified deadline gap in the validation
reader remains follow-up work.

## 2026-12-22: CLI Parquet profile finalization deadlines baselined

[PR #785](https://github.com/wa-pis/agent-paranoid-android/pull/785) carries one local deadline through
`profile-parquet` preflight, safety checks, serialization and atomic
publication. All five push workflows passed on signed merge
`86e917d349034cea5435228ea3de195ecc6ccbe7`.

The [archive evidence](evidence/2027-cli-parquet-profile-finalization-deadline-archive.json) records the exact-head
review, merged checks and five byte-preserved source files. One requirement
and five scenarios are now in `safe-csv-profiling`; the current inventory
returns to five active changes. This archive changes no runtime behavior.

## 2026-12-22: next P2 — standalone Parquet validation read deadlines

The local dataset reader used by ordinary `validate` creates a local
budget for input inventory and SQL ingestion. On signed main
`86e917d349034cea5435228ea3de195ecc6ccbe7`, its Parquet branch does not consult the
same deadline when admitting footer and batch work. The separate profiling
adapter already checks its deadline.

The `openspec/changes/bound-parquet-validation-read-deadlines` change
applies the existing local input budget through Parquet admission and row
conversion. Ordinary MCP validation uses the same reader and keeps its
captured request deadline. A late read cannot produce a validation report.
Timely results, mixed-format accounting and the existing file, row, cell
and byte limits stay the same. Scalable, profiling and transformation readers
are separate.

## 2026-12-22: standalone Parquet validation read deadlines baselined

[PR #787](https://github.com/wa-pis/agent-paranoid-android/pull/787) uses the original local input deadline
during ordinary Parquet dataset validation. MCP also retains its captured
request deadline. All five push workflows passed on signed merge
`dc4be07bf2550afe1d7c6c775c6cea8792b213e6`.

The [archive evidence](evidence/2027-parquet-validation-read-deadline-archive.json) records the exact-head
review, merged checks and five byte-preserved source files. One requirement
and five scenarios are now in `artifact-contract`; the current inventory
returns to five active changes. This archive changes no runtime behavior.

## 2026-12-22: next P2 — scalable Parquet validation read deadlines

On signed merge `dc4be07bf2550afe1d7c6c775c6cea8792b213e6`, the scalable bundle validator creates
one execution-policy budget but checks it at the caller after a row
arrives. The Parquet iterator can finish a late batch and convert it to
Python rows before returning control.

The `openspec/changes/bound-scalable-parquet-validation-read-deadlines` change checks the
same deadline through Parquet file and schema admission, batch reads
including exhaustion, and row conversion. MCP keeps its captured request
deadline. Timely row order, policy batch size, integrity checks and validation
reports remain stable. The ordinary reader and other scalable formats keep
their existing contracts.

## 2026-12-22: scalable Parquet validation read deadlines baselined

[PR #789](https://github.com/wa-pis/agent-paranoid-android/pull/789) carries the original policy budget
through scalable Parquet reads and checks any captured MCP request deadline
first. All five push workflows passed on signed merge
`7ec8ad2185ab64abb73469e7cc3d037726a7ebb7`.

The [archive evidence](evidence/2027-scalable-parquet-validation-read-deadline-archive.json) records the reviewed
head, CI and five preserved source files. One requirement and five
scenarios are now in `artifact-contract`. The current inventory returns
to five active changes. This archive changes no runtime behavior.

## 2026-12-22: next P2 — scalable CLI validation report publication deadlines

On signed merge `7ec8ad2185ab64abb73469e7cc3d037726a7ebb7`, scalable `validate --output` checked the
execution-policy deadline during validation but omitted it when publishing
the report. On a fictional bundle, crossing the deadline during JSON
serialization still produced a report and a successful exit.

The `openspec/changes/bound-scalable-validation-report-deadlines` change shares
the existing policy budget between the local validator and the JSON
writer. It retains the existing destination checks and atomic rollback.
MCP report publication already shares its request deadline; manifest
hashing remains separate.

## 2026-12-22: scalable CLI validation report publication deadlines baselined

[PR #791](https://github.com/wa-pis/agent-paranoid-android/pull/791) uses the original execution-policy budget
for scalable validation and publication of an explicitly requested CLI
report. Late writes use the existing identity-aware rollback. All five
push workflows passed on signed merge
`efcea0938af251bffecf4bfd73e3b94e98d075ba`.

The [archive evidence](evidence/2027-scalable-validation-report-deadline-archive.json) records the reviewed
head, CI and five preserved source files. One requirement and four
scenarios are now in `artifact-contract`. The current inventory returns
to five active changes. This archive changes no runtime behavior.

## 2026-12-22: next P2 — ordinary CSV validation read deadlines

On signed merge `efcea0938af251bffecf4bfd73e3b94e98d075ba`, the ordinary
dataset reader checked the local deadline during inventory but not CSV reads.
With fictional rows, standalone validation still wrote a report when time
expired during the first row or at end of file. MCP rejected the result
after reading the remaining rows.

The `openspec/changes/bound-csv-validation-read-deadlines` change checks the
original budget during CSV admission, row reads and scalar conversion.
It preserves the captured MCP request deadline, CSV decoding and cumulative
limits. Scalable validation and the separate JSON reader keep their existing
contracts.

## 2026-12-22: ordinary CSV validation read deadlines baselined

[PR #793](https://github.com/wa-pis/agent-paranoid-android/pull/793) honors the original local input deadline throughout
ordinary CSV validation reads, including end of file. A late read stops
before validation or report publication. All five push workflows passed
on signed merge
`4af442d842d6cdc6de5b7c9f552cfd3488ae5ab9`.

The [archive evidence](evidence/2027-csv-validation-read-deadline-archive.json) records the reviewed
head, CI and five preserved source files. One requirement and five
scenarios are now in `artifact-contract`. The current inventory returns
to five active changes. This archive changes no runtime behavior.

## 2026-12-22: next P2 — ordinary JSON validation read deadlines

On signed merge `4af442d842d6cdc6de5b7c9f552cfd3488ae5ab9`, ordinary
`validate` could still publish a report when its input deadline expired
during a JSON read, parsing or row inspection. The strict MCP path rejected
the expired request only after continuing JSON work.

The `openspec/changes/bound-json-validation-read-deadlines` change checks the
original local and captured MCP deadlines during bounded JSON admission,
parsing and nested inspection. The existing decoder, metadata handling,
and cumulative row and scalar cell accounting remain in effect. Other
readers and report publication keep their existing contracts.

## 2026-12-23: ordinary JSON validation read deadlines baselined

[PR #795](https://github.com/wa-pis/agent-paranoid-android/pull/795) carries the original local input deadline
through JSON reading, parsing and row inspection, preserving any captured MCP
request deadline. Late reads cannot produce a validation report. All five
push workflows passed on signed merge
`be2ae374cee7a3f179310681f8b07725ec9bddc9`.

The [archive evidence](evidence/2027-json-validation-read-deadline-archive.json) records the reviewed head, CI
and five preserved source files. One requirement and six scenarios are now
in `artifact-contract`. The current inventory returns to five active changes.
This archive changes no runtime behavior.

## 2026-12-23: next P2 — ordinary CLI validation report publication deadlines

On signed merge `be2ae374cee7a3f179310681f8b07725ec9bddc9`, ordinary
`validate --output` passes an invocation budget into dataset validation but
does not retain it for report publication. With fictional CSV, JSON and
Parquet bundles, all 18 expiry cases still returned success and published
a new or replacement report after validation, serialization or installation.
Six timely controls preserved their report bytes.

The `openspec/changes/bound-ordinary-validation-report-deadlines` change
retains that budget after input reading and passes it through the existing
report preflight and JSON atomic writer. Late publication uses the writer's
existing ownership-limited rollback. The local input reader keeps its own
budget; no-output CLI, MCP, scalable validation and recovery retain their
existing contracts.

A separate confirmed follow-up concerns destination races: a fictional
report created by another writer after successful destination preflight
is currently replaced without `--overwrite`, because the artifact helper
omits the writer's explicit overwrite argument. This requires a separate
publication-policy change and concurrency regressions.

## 2026-12-23: ordinary CLI validation report publication deadlines baselined

[PR #797](https://github.com/wa-pis/agent-paranoid-android/pull/797) carries the original ordinary validation
budget through optional report preflight, serialization and atomic publication.
Late reports use the existing identity-aware rollback. The separate input
budget retains its existing ownership. All five push workflows passed on
signed merge `8b9fbb9716efb32b250e4e056e29fff346149c7d`.

The [archive evidence](evidence/2027-ordinary-validation-report-deadline-archive.json) records the reviewed
head, CI and five preserved source files. One requirement and four scenarios
are now in `artifact-contract`. The current inventory returns to five active
changes. This archive changes no runtime behavior.

## 2026-12-23: next P2 — retain validation report overwrite permission

On signed merge `8b9fbb9716efb32b250e4e056e29fff346149c7d` after
[PR #797](https://github.com/wa-pis/agent-paranoid-android/pull/797), the
confirmed follow-up above remains present in both ordinary and scalable
validation. All 18 default race cases replaced a competing fictional report
and returned success; 18 explicit-overwrite controls passed.

The `openspec/changes/preserve-validation-report-no-overwrite` change forwards
the existing overwrite flag to the existing budgeted JSON writer. Its
atomic no-overwrite installation preserves the competing file even at the
last filesystem race. All 36 new CLI cases pass across CSV, JSON and Parquet,
checking default refusal, authorized replacement, input immutability and
cleanup. The report deadline, existing sanitized error boundary, MCP and
recovery contracts remain in effect. Delivery and baseline reconciliation
are still open for this local change.

## 2026-12-23: validation report overwrite permission baselined

[PR #799](https://github.com/wa-pis/agent-paranoid-android/pull/799) retains the
caller's explicit overwrite permission through both destination preflight and
atomic report publication under ordinary and scalable validation. The 36 CLI
race cases preserve competing bytes and identity by default while retaining
authorized overwrite, the original report budget and input immutability.
The tested report paths are outside the input bundle and distinct from its
files. Separate primary-agent and independent technical reproductions on
the exact merge below confirmed that `validate --overwrite --output` can
replace its own input specification or input data file and return success.
The tests used fictional generated bundles and retained only hashes and
result metadata. This pre-existing input/output alias defect is a confirmed
open implementation gap against the input-immutability requirement. It needs
a separate fix and regression coverage; #799's bounded flag-forwarding/race
deliverable is closed without claiming universal input-immutability compliance.
All five push workflows passed on signed merge
`1f1d71a6787568f128a09c00fc0b79f6ab8f3f77`; its tree matches the independently
reviewed head `94a003f6e518604905395f3281f0cf02a57ac120`.

The complete requirement and all five scenarios are now in `artifact-contract`.
The [archive evidence](evidence/2027-validation-report-no-overwrite-archive.json)
retains all five original files and separates historical checkpoints from
confirmed reviewed delivery. The current inventory returns from six to five
active changes, with their other rows unchanged. This archive changes no
runtime behavior or external evidence status.

## 2026-12-23: standalone CLI overwrite permission follow-up

On fetched main `1f1d71a6787568f128a09c00fc0b79f6ab8f3f77`, eleven
command/format/adapter variants admit an absent destination but omit the CLI's
overwrite choice at final publication. Exact-source regressions reproduce 22
wrong-success default cases; 22 explicit-overwrite and 11 uncontended controls
pass. The local `preserve-cli-artifact-no-overwrite` change fixes this common
class together for inference, CSV/folder profiles, PostgreSQL and query profiles,
relationship reports and SQL export. All 55 cases pass after the correction;
446 focused compatibility tests pass. No dependency or source-access change is
needed. The bounded design and verification are recorded in
`openspec/changes/preserve-cli-artifact-no-overwrite/verification.md`.

Validation input/report aliases are a separate confirmed open implementation
gap: on the same main, explicit `validate --overwrite --output` can replace
its input specification or data file. This violates the input-immutability
norm and requires separate admission tests and a bounded correction. The
current overwrite-forwarding change does not claim to resolve that gap.

## Local follow-up: validation input preservation

The gap remains reproducible on fetched main `acc79aac5370c557ab801fd1f3cbbc53798a6444`.
The separate active change `openspec/changes/protect-validation-input-artifacts/`
adds shared report admission for the specification, external rules and existing
bundle entries, preserving new ordinary in-folder reports and unrelated external
report overwrite. Its tasks track local verification and independent review;
delivery and baseline reconciliation remain open. The updated bounded plan
(`docs/development/refactor-feedback-plan.md`) prioritizes this correction before
further code reduction. This entry does not mark the main-branch gap closed.

## 2026-12-24: validation input protection delivered; local archive prepared

[PR #804](https://github.com/wa-pis/agent-paranoid-android/pull/804) closes the
bounded input/report alias gap above on signed merge
`a9a364b838f6fc8024ec533d9f883a1618d6e6bb`. Its tree equals independently
reviewed head `2949e59fe29c6c32d34823297cf88b55b39f3fc9`; all five main
workflows passed with 51 successful checks and four expected skips.
Shared ordinary/scalable report admission refuses destinations aliasing the
specification, external rules or an existing top-level bundle entry, including
resolved aliases and hard links, while retaining the original deadline and
distinct-report behavior. Fictional regressions verify unchanged input bytes
and identities. No immutable snapshot, recursive inventory or arbitrary
concurrent-mutation guarantee is added.

The local `artifact-contract` baseline includes the complete new requirement
and all five scenarios. The [archive evidence](evidence/2027-validation-input-protection-archive.json)
retains all five original files and separates historical checkpoints from
confirmed delivery. The current inventory changes from seven to six active
changes, with all other rows retained. The historical #799 archive is unchanged;
its then-open alias defect is closed by this later, separately reviewed delivery.
At this pre-publication checkpoint, the archival metadata was local pending
its own delivery; this entry retains that historical status. No new runtime,
dependency, activation, version, release or unrelated evidence task is changed.

## 1.9.0 preparation: bounded progress and remaining evidence

The [consolidated checkpoint](1.9.0-preparation.md) records proposals based on
fetched main `73f3d88e5a3f405f4ddbb89838a76d8569c70434`:
[#819](https://github.com/wa-pis/agent-paranoid-android/pull/819) adds a whole-package
static census and removes the redundant one-to-one child-key list;
[#820](https://github.com/wa-pis/agent-paranoid-android/pull/820) ports useful #756
onboarding repairs; [#821](https://github.com/wa-pis/agent-paranoid-android/pull/821)
retains four resource reports with 24 successful runs;
[#822](https://github.com/wa-pis/agent-paranoid-android/pull/822) derives identifier
forecast widths without workload-fitted coefficients. They are draft proposals,
not merged or released work. Corrected DDL [#823](https://github.com/wa-pis/agent-paranoid-android/pull/823)
is locally integrated at `9eee32ec7d70488310719d5f6cdc05fc448c8a74`; its exact-head
re-review and 77-path integration review pass without findings. The combined
release gate and internal installed-artifact acceptance pass; remote CI/delivery
and final candidate decisions remain open. The #821 history-scan failure was
traced to four verified source-SHA values in immutable reports; scanner-only
follow-up `8579e0abefa830c43aafcb9a7d9dba20cae74597` adds four exact ignore
fingerprints, with independent review/fresh CI pending. It changes neither
runtime nor reports and is not part of qualified integration `9eee32ec7`.
No old evidence or active OpenSpec task is rewritten here.

| Priority / item | Verified progress / limitation | Owner / next action / revisit trigger |
| --- | --- | --- |
| P1: unnecessary relationship-key allocation | Three-repeat fictional probes show auxiliary traced peaks −7.09%/−7.21%; diagnostics, budget charges and caller rows retain their contract. There is no measured speedup | Maintainer; integrate #819 only after exact-head review and applicable CI, then retain combined regressions |
| P1: forecast accuracy | Exact saved-spec comparisons separate CSV, controls and full bundle. Seed-aware widths reduce error in both related and independent fixtures; control overhead remains materially high, time/RSS/scratch models are absent | Maintainer; integrate #822 after gates. Gather additional format/schema evidence before changing control heuristics or introducing timing/memory models |
| P1: onboarding usefulness | #820 independently reconciles exact saved money and SQLite imports; cached clean-wheel first result 2.562 s excludes downloads and human review | Owner plus external participant; run the scorecard on an actual ETL task. Automated checks cannot close the pilot or human audit |
| P2: structural complexity and duplication | Baseline → integrated census: 181→184 files, 1,529→1,559 AST functions, complexity sum 9,908→10,164; five exact-body clone pairs and zero eager/eight deferred cycle components remain. The 844 added physical lines primarily implement DDL. Clone contracts justified retention; partial duplication is not fully covered | Maintainer; characterize a cohesive high-complexity owner or reproduce an import-order/adapter defect before another extraction. Raw counts alone are not deletion authority |
| Open: five historical evidence changes | Current base retains profile provenance, external Trino application configuration, explicit human-SHA review and participant/security-audit tasks | Evidence/configuration owners, designated human reviewer and participant; supply sanitized evidence or a recorded exact-SHA decision. No raw secrets, live source access or fabricated closure |
| Release: combined source/artifact qualification | Baseline: 7,757 tests / 34 skips / 92.88%; integration: 8,031 / 34 / 92.97%. Exact integration review, strict docs/OpenSpec, wheel/sdist builds and isolated installed acceptance pass. Internal artifacts retain 1.8.2 and are not candidate publication | Maintainer plus owner; complete final report review, applicable remote CI/delivery and a separately authorized 1.9.0rc1 version/build/artifact-acceptance decision before publication |

The five pre-existing active changes remain open. New onboarding, DDL and model
changes stay active in their own PRs until delivered and reconciled with canonical
specifications. This inventory archives nothing and grants no dataset,
preservation, transformation activation, merge or publication authority.

## Bounded Parquet scalar-coercion proposal

The [source-bound assessment](1.9.0-parquet-coercion.md) separates strict scalar
coercion from Arrow column encoding in `io.writers.typed_parquet_table`, based
on fetched main `73f3d88e5a3f405f4ddbb89838a76d8569c70434`. Its writer is identical
to the initial integrated preparation checkpoint `9eee32ec7`; other preparation
PRs are not required by this focused branch.

One private typed helper preserves the original conversion-branch AST, all-row
schema admission, row-major error precedence, exact DECIMAL/null/type checks and
unchanged native/marked column encoding. The coordinator's Radon complexity
changes 62→33; the helper is 30, module sum 154→155 and physical lines 430→434.
This narrows ownership without claiming aggregate code reduction or a speedup.
The same 219 focused cases pass before/after, including six added boundary cases.

Three fresh processes per source produce identical Arrow schema/IPC hashes and
leave fictional inputs unchanged. The committed reproducible 10k×8 probe records
median time 0.610800→0.628361 s (+2.88%, overlapping ranges) and Python traced
peak 6,429,522→6,430,212 B; a small call overhead remains possible. Native Arrow
allocations and full-pipeline capacity are outside this memory scope. The narrow
maintenance benefit remains subject to independent exact-SHA review, remote CI
and the next combined release/artifact gate. No public contract, privacy, budget,
transformation activation, version or release changes are made; wider planner,
serialization and complexity debt remain open.

## Final preparation checkpoint: bounded Parquet boundary and combined gates

The [refreshed readiness report](1.9.0-preparation.md) binds isolated integration
`1b76a056c9c023af2c2807288ae6887b5fbc269d`: six implementation/evidence PRs
(#819/#820/#821/#822/#823/#826) plus report #825, with all seven heads ancestral,
89 changed paths independently reviewed and 224 focused tests. No GitHub merge,
version change or publication is performed. The four first-qualification
`9eee32ec7` JSON records remain byte-for-byte unchanged.

The Parquet change preserves the scalar decision AST and schema/row/column error
precedence; independent review includes 305 focused tests and 740 differential
observations. Coordinator complexity 62→33 and helper 30 narrow ownership;
module sum 154→155 and physical lines 430→434 do not reduce aggregate size.
The six-process probe reports +2.88% median call time with overlapping ranges,
+690 B Python traced peak and identical IPC outputs. A small overhead remains
possible; no global complexity or speedup claim is made. Current package census:
184 files, 42,473 physical lines, 1,560 AST functions, Radon sum 10,165, five
exact-body clone groups and zero eager/eight deferred cycle components.

The first same-source full-gate attempt failed eight controlling-TTY fixtures in
the filesystem sandbox (8,029 passed / 34 skipped); it remains a failed attempt.
The proper TTY rerun passes **8,037 / 34 / 92.99%**, pytest 378.28 s and separately
measured whole-gate wall 383.352630 s. New wheel/sdist artifacts remain internal
1.8.2 builds and pass clean base plus locked optional Parquet checks. These new
records qualify the helper; old artifacts do not. Maintainer retains failed and
successful attempt hashes, distinct timing scopes and conditional skips.

Observed #819/#820/#821/#822/#823 and prior #825 heads are green; #826 has
40 passed / 5 skipped / 11 pending, no failures at poll. The resource history-scan
false positives have a reviewed four-fingerprint correction and successful new
scan. Fresh report-head CI/review, remaining PR CI/delivery and owner candidate
version/build/artifact acceptance stay open. The five historical external-evidence
changes and three new unmerged OpenSpec changes remain active; this entry archives
nothing and supplies neither a human-SHA audit nor an actual participant pilot.


## 2026-12-29 source-delivery follow-up

The earlier 1.9 preparation proposals and their pending CI statements above
retain their original checkpoint. The [new reconciliation](1.9.0-baseline-reconciliation.md)
records all seven authorized merges at main `53bc9ecb947e02f300dc5ed73b0a6a16903c5020`,
independent exact-main technical review, five successful main workflows and the
source-qualified 8,037 / 34 / 92.99% local gate. The three delivered onboarding,
DDL and identifier-forecast changes now have complete canonical baselines and
separate archive dispositions; all original files and historical tests remain.

The current inventory retains five external-evidence changes. Human audit,
participant usefulness, profile provenance and historical Trino configuration
are still open. Forecast-control uncertainty, missing time/RSS/scratch models,
structural complexity and further regression investigation remain engineering
work; this archive does not claim their resolution or candidate publication.
