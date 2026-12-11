# Fictional banking: baseline reconciliation and archival

Date: 2026-12-11 (Europe/Samara). Fetched development source:
`bcdafacf47f0047363889b9623c24db0e1e55e9f`. The reconciliation branch started
clean from that main, with no ahead/behind divergence. This is a bounded
documentation reconciliation, not a runtime change or whole debt-audit closure.

## Implemented contract

PR [#740](https://github.com/wa-pis/agent-paranoid-android/pull/740), delivery
`873c40a15ef5ffca888d44829991ee623477e442`, merged as
`213b0232fa8783bca9dc0f49af4ee1f2defa96d9`. A separate read-only agent checked
the implementation and tests against the complete delta, rather than treating
its all-checked task list as acceptance.

| Requirement or scenario | Executable evidence |
| --- | --- |
| Runnable fictional banking reconciliation example | `examples/banking/dataset_spec.yaml` and `run.py`: four accounts, 24 signed DECIMAL postings, fixed seed 2027, structured foreign keys and exact closing-balance reconciliation |
| Repeatable valid end-of-period balances | Saved CSV bytes match across two runs; positive/negative scale-two amounts and exact balances are checked; CLI returns only counts and reconciliation status |
| Damaged saved artifact | Nine cases reject balance, amount, foreign-key, unique-key and row-count corruption; four cases bypass the shared validator to prove independent arithmetic/reference/count checks; existing-output refusal preserves saved artifacts |

The unique-key check uses the common validator. The delta requires independent
exact arithmetic, not a second implementation of every schema constraint. The
[original review](roadmap-2027-archive-review.md) records that distinction.
The example README retains its single-currency, end-of-period limits and excludes
compliance, external-pilot and production-capacity claims.

## Baseline and retained history

The complete delta was absent from the `public-documentation` baseline at the
fetched source. This change adds its full requirement and both scenarios to that
baseline, then archives the three original files under
`openspec/changes/archive/2026-12-11-fictional-banking-scenario`. No new generation
capability or permission is introduced.

The [byte manifest](evidence/2027-banking-archive-bytes.json) binds all three
original files to their fetched Git bytes and SHA-256 values. A separate archived
disposition records closure without rewriting the proposal, tasks or delta.
Documentation checks require the entire delta body in baseline and verify every
retained byte; the [current inventory](roadmap-2027-openspec-inventory-current.json)
is regenerated. Earlier dated inventories and review findings remain historical.

## Verification and limits

Before archival, the independent reader ran 11 banking regressions and the active
change-set guard: **12 passed**. Focused Ruff, strict MkDocs and all **35** OpenSpec
items passed on the reviewed integration snapshot that also contained PR #748.
Post-archive checks and independent review of this patch are recorded in its PR;
those numbers are separate evidence and must not be inferred from this checklist.

At the reconciliation source, main's post-#747 dependency audit reported four
orjson advisories through the unchanged Trino dependency. The separate correction
in PR #748 subsequently merged as `03763875c7754a0a974dc717f196297da2d58bf8`
after final independent review and 51 successful checks with 5 conditional skips.
That main is integrated here without rewriting branch history. Both new active
changes are retained and the current inventory is regenerated. This archival
patch introduces no dependency change or audit bypass; main's new post-merge CI
and this branch's final CI remain separate delivery evidence.
No live source, provider, real approval, dependency, version, release or runtime
registration changes are part of this reconciliation. Human review, external
pilots, historical Trino configuration and profile provenance remain open in
their existing changes.

Initial post-archive checks before #748 integration, at
`57192cc1c817546c12a6a688a759334d40ac66da`: **72 passed**
across banking, documentation, inventory and complete activation-overlay tests.
Focused Ruff, strict MkDocs, all **33** remaining OpenSpec items and diff checks
passed. The three archived files were also compared directly with their fetched
Git bytes. No production module, example, dependency, public fixture or runtime
policy changed; the full runtime suite is not repeated for this archival patch.
Remote CI and independent exact-source patch review remain separate PR evidence.

After integrating main `03763875c7754a0a974dc717f196297da2d58bf8`, the focused
banking, documentation, inventory, overlays, public-contract and dependency
regressions passed: **80 tests**. Focused Ruff, strict MkDocs, all **35** remaining
OpenSpec items and diff checks passed. These final integration results are
separate from the initial 72-test/33-item snapshot above. Final exact-head review
and remote CI are recorded in PR #749; archival alone does not establish them.
