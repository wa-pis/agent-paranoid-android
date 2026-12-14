# 2027 roadmap: first OpenSpec triage

Snapshot: 2026-12-09, development base `7eeab54a1e5b308b0ffe4e579604d01ab83fb4a2`.
This is the first P0 inventory slice, not completion of the architecture/debt audit.
The source-free runtime, release catalog and transformation activation are unchanged.

Reproduce the deterministic report from the repository root:

```sh
python3 scripts/inventory_openspec.py > /tmp/openspec-inventory.json
```

The checked-in [inventory](roadmap-2027-openspec-inventory.json) lists only immediate
active change directories, excluding archive and templates. It counts task markers
outside fenced examples, including nested checklist items. Task text is the first
checklist line; read the original document for continuations. Evidence filenames
are discovery hints, not verification of their contents. An all-checked checklist
means **baseline review required**, never automatic acceptance or archive authority.

## Initial disposition (before baseline reconciliation)

| Changes | Impact / disposition | Next action and evidence | Owner / revisit condition |
| --- | --- | --- | --- |
| `artifact-integrity-refactor`, `mcp-profile-parquet`, `configurable-inference-heuristics` | Shipped implementations still have active change directories | Compare each delta against its baseline spec and linked verification before archival; task records cite v1.7.0 / installed MCP evidence | Maintainer; next documentation cleanup |
| `corrective-release-1-8-1`, `feedback-release-1-8-2` | Completed release checklists, no local spec deltas | Reconcile proposals with release-status and exact-source evidence; RC acceptance does not decide stable promotion | Maintainer; next archival review |
| `bounded-capacity-evidence` | Completed historical experiments; all-checked is not current capacity | Preserve source-bound reports; compare documentation requirements to baseline before archival. New measurements need fresh resource admission | Maintainer; before capacity claims or archival |
| `external-feedback-1-6`, `trino-authenticated-profiling` | Historical authentication evidence missing; no newly reproduced defect | Obtain sanitized application auth mode/version evidence; never request passwords or repeat live access from this inventory | Maintainer + evidence owner; when historical configuration becomes available |
| `bounded-profile-statistics` | External profile provenance missing; implemented statistics remain reviewed | Obtain version/provenance metadata, independently reproduce any adapter gap with fictional inputs | Maintainer + evidence owner; on sanitized provenance receipt |
| `port-local-improvements-1-7-1` | Explicit human review remains open despite technical AI review/release evidence | Assign a human reviewer and exact revision; retain historical and current measurements separately | Maintainer; when reviewer/budget available |
| `project-evidence-and-onboarding` | Human security review and participant pilot remain open | Use external-review scope and pilot scorecard; owner rehearsal or AI review cannot close either item | Maintainer + external participant/reviewer; on recorded participation |

## Remaining repository debt work

These entries are investigation tasks, not asserted defects. The maintainer owns
triage; a concrete finding needs a location, observed impact, test/evidence and a
bounded proposed change before implementation.

| Area | Risk to investigate | Evidence to collect | Revisit / completion condition |
| --- | --- | --- | --- |
| Module cycles | Accidental coupling across application boundaries | Static import graph checked against `docs/reference/application-boundaries.md`; distinguish intentional imports and TYPE_CHECKING | Next architecture pass; confirm actual cycle before refactoring |
| Python API | Internal symbols mistaken for supported contracts | Compare exports/callers to `docs/reference/stability.md` and documented Python entry points | Before API changes; inventory public contracts first |
| Adapter duplication | Shared privacy/semantics may drift across sources | Compare implementation map and existing source/output parity tests | Before a shared-policy change; retain source evidence limits |
| Performance | Historical timings mistaken for current capacity | Resource-admitted current harness smoke, SHA/seed/budget/results including failures | Next benchmark pass; no limit increases inferred from smoke |

No new source access, dataset approval, external outreach or public activation is
part of this inventory. Six confirmed-complete changes were subsequently [reconciled with baseline and archived](roadmap-2027-archive-review.md); external evidence tasks remain open. The [banking scenario](https://github.com/wa-pis/agent-paranoid-android/tree/main/examples/banking)
is implemented as a separate P1 slice with fictional inputs and saved-row checks.
The [current-source smoke](../operations/performance.md#2027-roadmap-current-source-smoke)
records six successful bounded runs on `bac0a6064`. Larger resource-admitted
measurements and baseline/spec reconciliation remain open; the smoke establishes
harness correctness rather than capacity.


## First technical debt investigation

[Import/API investigation](roadmap-2027-debt-review.md) records the current-source
174-module inventory, explicit graph limits, supported API check and next resolver
ownership/adapter evidence tasks. It does not declare every deferred cycle a bug
or close the whole architecture/debt audit.


### Workspace resolver follow-up

The [debt investigation](roadmap-2027-debt-review.md#workspace-resolver-implementation)
now includes an internal explicit-root resolver implementation and retained
compatibility/lifecycle gates. Both resolver and budget-factory changes are now merged and
[reconciled for archival](session-boundary-archive-review.md), with complete
baseline coverage and retained exact-source review evidence. This closes those
two ownership items, not the whole cyclic-component inventory or a release.

### Fictional banking baseline follow-up

The implemented banking example is now [reconciled with its complete baseline
contract](banking-baseline-review.md): one requirement and both scenarios, with
saved-row regressions and byte-preserving archival. This closes the repository
example change only; external participant pilots and capacity evidence remain
separate work.
