# Configured-session budget ownership: bounded investigation

Current status (2026-12-11): implemented in merged PR #746 and
[reconciled for archival](session-boundary-archive-review.md). The investigation
below retains its original source-bound snapshot.

Snapshot: 2026-12-09; fetched development base
`13bfeee613c8ace6af8f4758c42910ba6139f465`. This is a read-only investigation
and implementation plan, not an implemented extraction or a new defect report.
The independently reviewed resolver candidate is separate PR #743 at
`477ed23fe94173f269248a335e185441efa83dbc`; its 51 checks passed with five
conditional skips. It remains unmerged and is not this report's source base.

## Observed ownership

[Static evidence](evidence/2027-session-budget-imports.json) records source-file
SHA-256 hashes, direct imports and calls without executing source modules. It
covers three explicitly named modules, not the whole package or dynamic aliases.

`mcp_transformation_candidate.py` owns `_McpTransformationBudget` and the
`_mcp_transformation_budget` context manager. Six direct context-manager calls
occur across three modules: three in candidate composition, one in the generator
server and two in `io/transformation_query_sessions.py` (`open` and `consume`).
The latter two service imports reach back into transport composition. The single
server import is composition-to-composition and is not the same boundary defect.
This coupling is maintenance debt; it does not demonstrate a deadline bypass.

The adapter combines the current request's `QueryWorkBudget` invocation deadline
with the existing `GenerationBudget` deadline at work checkpoints. Its context
manager preserves `TransformationCleanupError` unchanged. For other `ValueError`
failures it rechecks the same budget before reraising, preserving typed deadline
refusals without parsing backend exception text.

Each `open` creates a fresh request-scoped generation budget and caps its
`max_seconds` by the configured session lifetime. Each subsequent `consume`
creates a budget for that request and caps it by the remaining frozen session
lifetime. Closing a session does not create that work budget. Neither a budget
instance nor its captured request may be cached across session requests.

## Smallest proposed change

Follow accepted ADR-0003's dependency direction. Before runtime work, record an
OpenSpec change for the private dependency injection and its acceptance matrix.
The following is a proposal, not authority to change activation or read data.

1. Inject a typed context-manager factory into the private session constructor.
   Both server composition sites supply the existing adapter explicitly. Keep
   ambient request selection at composition; the service creates a new context
   for each work operation. Do not inject a single long-lived budget instance.
2. Retain the current context-manager implementation and compatibility imports
   initially. Reuse an existing helper only if its exception/deadline semantics
   match; inheritance from `GenerationBudget` alone does not establish parity.
3. Keep the existing session deadline cap, non-refundable admission, root
   identity, frozen capture, exact receipts, cleanup latch and publication checks.
   No new MCP field, configured source, limit increase, approval issuer or query
   capability is needed. A private dependency is not caller authorization.
4. Add a focused architecture check preventing session imports of the adapter.
   Do not claim all services are transport-independent or every deferred cycle
   is removed. Reconcile this plan with the resolver after #743 is merged;
   this plan does not authorize that merge.

## Acceptance matrix

| Boundary | Evidence required before delivering runtime changes |
| --- | --- |
| Request capture | Two different request contexts across open/consume; fresh factory invocation each time; no cached ambient request |
| Deadline composition | Invocation expiry and generation expiry both remain typed; session lifetime cap cannot extend either deadline |
| Preflight | Expiry after policy validation rejects before worker/capture for PostgreSQL and Trino fictional routes |
| Exceptions | Parser `ValueError` preserves deadline recheck; cleanup warnings retain their distinct type; no raw values in errors |
| Lifecycle | Frozen batch reused without reconnect, active/cumulative admission, timer expiry, cleanup health and shutdown unchanged |
| Publication | Expiry before and after retained rename preserves existing identity-limited cleanup and no-overwrite behavior |
| Interfaces | Both runtime compositions and direct test/tooling callers updated; public schemas/fixtures unchanged; complete activation overlay round-trip |
| Delivery | Applicable full checks and independent exact complete code/policy SHA review; no historical review reused for changed code |

## Baseline verification and remaining work

On the source base above, existing fictional budget, review-regression,
query-workflow and session tests produced **100 passed, 2 conditional skips**:

```sh
.venv/bin/python -m pytest -q tests/test_trino_work_budget.py \
  tests/test_transformation_review_regressions.py \
  tests/test_transformation_query_workflow.py \
  tests/test_transformation_query_sessions.py
```

This confirms the tested baseline paths, not the proposed injection or full
suite acceptance. New cross-request injection tests, runtime implementation,
OpenSpec, final independent review and any merge remain future work. No live
DB/provider, production data, real approval or release was exercised. The
maintainer owns the follow-up; revisit before changing session budget ownership.


## Implementation follow-up

The now archived `inject-session-budget-factory` change implements the scoped injection.
Both compositions explicitly pass the existing MCP factory; the context-manager
and deadline/error behavior remain unchanged. The service calls its factory
separately for open/consume work; close creates no work budget. Tests verify two
distinct request contexts and budget instances on one frozen session. Public
contracts and historical overlay composition remain checked. Full checks and
independent exact-source review gate delivery; this does not authorize a release.


Implementation validation: full suite **6329 passed, 25 skipped**, coverage
**92.28%** (85% gate). Both prerequisite PRs #743 and #745 are merged. Independent
agent review approved runtime/policy SHA `02d10ec57d39594751169da52b8d77f57fdfa46d`;
main integration retained its exact tree. Final delivery metadata and remote CI
remain separate in the implementation PR. No new public contract was introduced.
