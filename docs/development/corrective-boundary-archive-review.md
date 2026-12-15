# Corrective changes: merged baseline and archival review

Date: 2026-12-15 (Europe/Samara). Fetched development source:
`6b20ab6c1efe5fac495e15262673e87275086e1b`. The feature branch began at that
source with no ahead/behind divergence, then retained the separately reviewed
local shrink patch. This reconciliation records three completed corrections;
it does not approve the current local refactor or authorize its delivery.

## Complete baseline coverage

| Archived change | Complete baseline coverage | Independently reviewed delivery and ordinary merge |
| --- | --- | --- |
| `2026-12-15-rollback-scalable-publication` | `dataset-capacity`: Failed scalable publication cleanup, one requirement and four scenarios | [PR #753](https://github.com/wa-pis/agent-paranoid-android/pull/753), head `4b9e52d95e190f25ad03d608408f6660bed1db08`, merge `6ae04cd7b86c9a2595797cd59f15a32797e8134d` |
| `2026-12-15-redact-abbreviated-transformation-flags` | `selective-source-transformation`: Value-free transformation runtime-flag diagnostics, one requirement and four scenarios | [PR #754](https://github.com/wa-pis/agent-paranoid-android/pull/754), head `a2e87a01ddd6ae44648e4e5066a571e2f85338ad`, merge `36f6d7b6e2343271a63f85d73cebadf042293bac` |
| `2026-12-15-reject-aliased-relational-key-cells` | `synthetic-generation`: Relational scenario projected key-cell identity, one requirement and five scenarios | [PR #755](https://github.com/wa-pis/agent-paranoid-android/pull/755), head `adddcf110005965fb0f833e71bf5316f09a273ad`, merge `6b20ab6c1efe5fac495e15262673e87275086e1b` |

The complete delta bodies already occur byte-for-byte in their canonical
baselines: three requirements and thirteen scenarios. Baseline specification
files need no amendment. Local Git objects confirm each merged tree equals
its reviewed delivery tree; GitHub confirms the exact merged head/merge IDs.

## Reviewed delivery evidence

Each PR records independent read-only AI technical/safety review of its exact
complete integration head with no findings, and final remote CI with
**51 successful checks and five conditional skips**. This is AI technical
review, not human acceptance. The successful exact-head workflows are linked
from the PRs:

- #753: [CI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49514326643),
  [Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49514326484),
  [Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49514326645),
  [Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49514326632).
- #754: [CI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49533272586),
  [Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49533272554),
  [Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49533272530),
  [Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49533272465).
- #755: [CI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49544195067),
  [Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49544194864),
  [Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49544195010),
  [Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49544194714).

The respective exact-head focused checks were 112, 135 and 166. Independent
review additionally exercised the new publication cleanup and key-cell guards
with in-memory mutations, and complete CLI/activation composition for #754
and #755. Their finite evidence and limits remain recorded in those PRs.
Conditional privileged publication/signing checks and Scorecard execution are
not claimed as performed. Historical full-suite counts and rejected first
runs remain bound to their original source revisions; they are not relabelled
as checks of a newer snapshot.

## Archival integrity and current work

All nine original proposal, tasks and delta files move to dated archives
without changing bytes. The [source-bound manifest](evidence/2027-corrective-archive-bytes.json)
records their immutable source and SHA-256 values, plus all fourteen retained
historical/test-only activation patch files. The existing complete composition
tests exercise thirteen patches, retaining CLI inventory correction first and
runtime-flag correction last among the two CLI overlays.

Each archive has a separate `disposition.md`. The original unchecked final
delivery/review tasks describe a historical checkpoint; the confirmed merged
review/CI evidence satisfies those scoped technical conditions. Closure is
recorded in the disposition rather than by editing historical task evidence.
The current inventory is regenerated from the actual remaining active set;
historical inventories and source-bound investigation content are retained.

At the archival reconciliation checkpoint, application preparation and the
later transformation decomposition remained active under their own tasks;
decomposition was then scope/design only, with implementation, characterization,
independent review and delivery still open. Subsequent local work completed the
implementation and technical checks recorded in the
[decomposition plan](transformation-execution-refactor-plan.md), followed by the
separate final-validation budget correction recorded in the
[debt review](roadmap-2027-debt-review.md#2026-12-15-local-correction-of-final-validation-budget-delegation).
All three current changes retain their remote-CI/reviewed-delivery gate. No
transformation execution extension or activation follows from this archive.

Human security review, participant pilots, historical Trino configuration and
external-profile provenance remain open in their existing changes. Resolver
and session-budget-factory ownership remain closed as recorded in the earlier
[session reconciliation](session-boundary-archive-review.md). Broader adapter
and performance investigations remain separate. This archival/guard step changes
no runtime policy, public contract, dependency, budget, source authority,
approval, registration, activation, version or release. Local changes are not
committed, pushed or delivered by this reconciliation.

## Existing ownership guards

The architecture gate now also checks `postgres_config`, private `_jdbc`,
`sql_query_source` and `sql_query_profiling` for reverse CLI/MCP imports. It
fixes the existing single owners of `authorize_query_source` and
`profile_validated_query` without moving either implementation. These modules
remain internal owners, not new public imports. Named-module cycle checks
remain narrower than whole-package import-execution proof; deferred cycles
alone do not establish a runtime failure.

## Local reconciliation checks

The focused archival/inventory, architecture, public-contract and complete
activation-composition checks passed **59 tests** with warnings treated as
errors. In-memory mutation probes separately confirmed all four new reverse
CLI/MCP import guards and both SQL-policy owner guards reject violations;
their six unchanged controls passed. Ruff on the changed tests, Git whitespace
checks and all **35** strict active/baseline OpenSpec validations passed.
All nine archived originals and fourteen retained patch files were compared
directly with the immutable source commit as well as their recorded hashes.

These are local reconciliation checks. The complete current refactor's full
suite, release/documentation checks and independent final-snapshot review are
separate evidence; earlier implementation CI does not approve the current
uncommitted tree. No live database/provider or real-data approval was used.
