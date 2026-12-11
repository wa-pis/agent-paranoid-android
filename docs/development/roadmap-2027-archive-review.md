# PR #740 review and OpenSpec reconciliation

Review date: 2026-12-09. Starting PR head:
`972ff801a5473692237acbfd033837a462e5c33f`; development base:
`7eeab54a1e5b308b0ffe4e579604d01ab83fb4a2`.
This is the implementing agent's technical self-review, not independent review,
human audit, release acceptance or permission to access a dataset.

## Review findings and fixes

- **Inventory fence parsing:** an outer four-backtick example containing a
  three-backtick opening could hide a real unchecked task and falsely report
  `baseline-review-required`. Closing markers now require the same character,
  sufficient length and no trailing info string. A synthetic regression proves
  the actual open task remains visible.
- **Independent banking checks:** original corruption tests could pass solely
  through the common validator. Added isolated tests that bypass its result and
  prove the separate Decimal reconciliation rejects changed balances, amounts,
  missing references and row counts. Ordinary duplicate-key validation remains
  covered by the shared-validator case. The expected load is the fixed four
  accounts/24 postings, not an arbitrary untrusted banking workload.
- **Secret-scan false positives:** CI flagged only the SHA-256 entry for the
  tracked authentication module in each immutable smoke report. Both entries
  were recomputed from file bytes. Two exact commit/file/rule/line exceptions
  preserve those historical reports and the full scanner rule set; no general
  path/rule exclusion, history rewrite or secret was introduced.

## Baseline and archive decisions

All six checklists below were complete before archival. Four changes had
requirements still missing from baseline. `openspec archive <id> --yes --json`
materialized those requirements before moving each complete change to
`openspec/changes/archive/2026-12-09-<id>`. The two release-bookkeeping changes
have no capability delta and used the command's `--skip-specs` option. No
validation was skipped. All moved files, including historical JSON and the
inference activation overlay, were checked byte-for-byte against pre-move
SHA-256 snapshots. The overlay consumer test was updated for the archive path;
its patch and executable composition are unchanged.

| Archived change | Baseline reconciliation | Closure evidence and limits |
| --- | --- | --- |
| `artifact-integrity-refactor` | `agent-orchestration`: Reviewed source and completion integrity; `artifact-contract`: Cumulative Parquet admission | Completed tasks cite PR #707 / v1.7.0 / public verification 43649260328; current planning, recovery, inventory and cumulative-Parquet regressions rerun |
| `mcp-profile-parquet` | `safe-mcp-workflow`: Local Parquet Profiling Through Generator MCP | `verification.md` records installed fictional SDK 1/2 checks and PR #703 shipped in v1.7.0; current client profiling tests rerun. No new desktop/live-client acceptance claimed |
| `configurable-inference-heuristics` | `agent-orchestration`: Configurable deterministic inference; Reviewable precedence and configuration identity; Custom heuristics preserve enforcement boundaries | Tasks record delivered bounded version 1 via PR #704/v1.7.0 and interface matrix; current options/matrix regressions rerun. Original proposal prose is historical: generic executable plugins and unrestricted configuration remain unsupported |
| `bounded-capacity-evidence` | `public-documentation`: Bounded reproducible capacity evidence; Separate relational correctness and timing evidence | Historical validation and raw hashes retained; current six-run smoke separately bound to `bac0a6064`. Archival does not re-date historical capacity, claim statistical performance or close the parent's pilot/human-review tasks |
| `corrective-release-1-8-1` | No spec delta; existing release-supply-chain requirements retained | [Stable release evidence](../release-evidence-1.8.1.md) and [status](../1.8.1-release-status.md) record exact-source reviews, publication and full public verification |
| `feedback-release-1-8-2` | No spec delta; existing release-supply-chain and maturity requirements retained | [Candidate evidence](../release-evidence-1.8.2rc1.md) and [status](../1.8.2rc1-release-status.md) record reviewed publication. Stable 1.8.1 remains recommended; no stable promotion or new activation |

Requirement bodies in the four archived deltas were compared with the resulting
baseline. This records existing implemented contracts, not a new extension or a
new permission. Source-policy baseline and runtime registration remain unchanged.

The banking change stays active because it is new, under review in PR #740.
Historical Trino settings, external profile provenance, human review and external
participant pilot work remain active and unchecked in their existing changes.
The original inventory is retained as a historical snapshot; the
[current inventory](roadmap-2027-openspec-inventory-current.json) reflects archival.

## Verification

- Pre-archive focused planning/recovery/Parquet/inference regressions: **66 passed**.
- Post-archive patch round-trip, documentation, banking and inventory checks:
  **70 passed**; Ruff and focused mypy passed.
- All **34** remaining active/baseline OpenSpec items passed strict validation
  (six changes moved out of the active set); strict MkDocs build passed.
- Eight requirement bodies exactly matched their resulting baseline text.
- PR #740 records final-head CI results separately from these local checks.
- Only examples, tooling, tests, baseline specifications and documentation change;
  no production implementation, dependency, budget, release identity or policy
  activation changes.

## Subsequent banking reconciliation: 2026-12-11

The earlier active banking disposition above describes the PR #740 review point.
After that PR merged, a [separate reconciliation](banking-baseline-review.md)
confirmed the implemented full delta, materialized it in baseline and archived
the three original files without changing their bytes. This does not re-date the
historical verification above or close external pilot work.
