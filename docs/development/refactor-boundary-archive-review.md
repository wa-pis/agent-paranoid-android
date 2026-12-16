# Refactor boundaries: merged baseline and archival review

Date: 2026-12-16 (Europe/Samara). Fetched development source:
`26bf4e65697aa08015ae33fe50a1282d464fee2f`. This reconciliation closes three
changes delivered together in [PR #757](https://github.com/wa-pis/agent-paranoid-android/pull/757).
It records technical delivery and baseline integration, not human acceptance,
dataset approval or release authorization.

## Newly integrated complete baseline coverage

| Archived change | Newly integrated canonical requirement | Scenarios |
| --- | --- | --- |
| `2026-12-16-separate-application-preparation` | `public-contracts`: Behavior-preserving application preparation | 4 |
| `2026-12-16-decompose-transformation-execution` | `selective-source-transformation`: Transformation execution decomposition compatibility | 4 |
| `2026-12-16-share-transformation-final-validation-budget` | `selective-source-transformation`: Final transformation validation shares the invocation budget | 4 |

These complete three delta bodies were **absent** from the fetched canonical
baselines. The normal OpenSpec archive operation integrated all three
requirements and twelve scenarios into the two capabilities; specification
updates were not skipped. Each complete body now occurs exactly once in its
baseline. Unlike the earlier corrective archives, this reconciliation required
baseline amendments. Requirement titles alone are not coverage evidence.

## Exact reviewed delivery and post-merge evidence

The reviewed PR head is `46725c7b5cbec107499f90e9f7317496e883f677`; its ordinary
merge is `26bf4e65697aa08015ae33fe50a1282d464fee2f`. Local Git objects independently
confirm both have tree `a526d3089f006b9bcb813c2e32e677eab6afe231`.
[Review 6359824341](https://github.com/wa-pis/agent-paranoid-android/pull/757#pullrequestreview-6359824341)
records independent read-only AI technical/safety review of that exact complete
integration head with no remaining findings. This is technical review, not human
security acceptance. The [delivery manifest](evidence/2027-refactor-delivery.json)
records exact head/merge/review identities, individual checks, the external docs
status and main workflow identities.

The reviewed head has **50 successful GitHub check runs and five conditional
skips**, plus one separate successful
[Read the Docs status](https://agent-paranoid-android--757.org.readthedocs.build/en/757/).
Merged main has **51 successful check runs and four conditional skips**. All
five workflows on that exact merged commit completed successfully:

- [CI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49643241205)
- [Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49643241103)
- [Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49643240993)
- [Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49643241055)
- [OpenSSF Scorecard](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49643241021)

The independently verified GitHub delivery records satisfy the three scoped
remote-CI/reviewed-delivery gates. Conditional skipped checks are not claimed as
performed. These public records do not rerun or re-date any earlier local full
suite, differential comparison, rejected first run or AI review.

## Historical integrity and closure

All fifteen original files—proposal, design, tasks, local verification and delta
for each change—move to dated archives without changing bytes. The
[source-bound byte manifest](evidence/2027-refactor-archive-bytes.json) binds them
to the fetched source and retains the hashes of all fourteen historical/test-only
activation patches. No patch content or composition order changes here.

Each archive has a separate `disposition.md`. The original unchecked final tasks
and local-only statements remain historical snapshots; confirmed merged delivery
closes those technical conditions in the dispositions. The preparation record's
proposal-only description of decomposition and the decomposition record's
then-open final-budget gap accurately describe their saved stages. The later
budget correction was delivered in the same complete integration, closing that
specific delegation gap. This does not certify stronger accounting inside every
validation operation or remove broader performance investigations.

Documentation regressions require each complete baseline body exactly once,
four scenarios per requirement, all fifteen original hashes, unchanged fourteen
patch hashes and the separate closure records. The
[current inventory](roadmap-2027-openspec-inventory-current.json) is regenerated
from the actual active directories. Historical inventories and source-bound
investigations remain intact; current work is recorded separately in the
[debt review](roadmap-2027-debt-review.md).

## Scope and limits

This archival bookkeeping changes no runtime, dependency, public fixture,
resource ceiling, source access, receipt authority, approval, registration,
activation, version or release. Local validation of the reconciliation is
separate from the implementation-bound delivery evidence above. Human security
review, participant pilots, historical Trino configuration and external-profile
provenance remain under their existing open changes. Resolver and session-budget
factory ownership stay closed as recorded in the
[session reconciliation](session-boundary-archive-review.md); broader adapter and
performance work remains separate. No live database/provider, real input,
operational receipt or dataset approval is used for this reconciliation.

## Local reconciliation checks

The focused archive/delivery-manifest, exact active-change inventory and local
Markdown-link guards passed **5 tests**. Ruff on the changed test file, strict
MkDocs and Git whitespace checks passed. All fifteen archived originals and all
fourteen retained patch files were also compared directly with their bytes at
the fetched source commit. The three newly integrated bodies were checked as
absent at that source, present exactly once after archival and matched to their
recorded body hashes. The generated inventory includes the separate new
`bound-schema-validation-deadlines` proposal as active work.

These are local bookkeeping checks. They do not rerun the full runtime suite or
establish correctness of the separate active schema-deadline correction; its
implementation, test results and final review remain its own evidence.
