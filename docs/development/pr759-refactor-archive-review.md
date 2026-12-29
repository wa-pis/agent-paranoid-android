# PR #759 refactors: merged baseline and archival review

Recorded 2026-12-16 (Europe/Samara), against fetched default `origin/main`
`ed700595bb3d422ad321dc8ee8ead7da3e5403a5`. This bookkeeping archives four
completed changes delivered together in
[PR #759](https://github.com/wa-pis/agent-paranoid-android/pull/759).

## Complete baseline integration

| Change | Canonical baseline | Requirements | Scenarios |
| --- | --- | --- | --- |
| `bound-generated-privacy-validation-deadlines` | `dataset-validation` | 1 | 5 |
| `bound-dataset-normalization-deadlines` | `dataset-validation` | 1 | 5 |
| `extract-scalable-entity-writer` | `public-contracts` | 1 | 5 |
| `extract-capacity-calibration` | `public-contracts` | 1 | 6 |

All four complete bodies and their **21 scenarios** were absent from the
fetched baselines. Normal `openspec archive <change> --yes --json`, with
`TZ=Europe/Samara` and `OPENSPEC_TELEMETRY=0`, integrated each whole body exactly
once; specification updates were not skipped. The
[source-bound manifest](evidence/2027-pr759-refactor-archive.json) binds the
entire stripped bodies, all 28 original files, all 27 source baselines and
fourteen retained historical/test-only activation patches. Only the two declared
baselines change; the other 25 retain their source bytes.

## Exact reviewed delivery

The reviewed head `560990c089ed8f349e576e7281381adbf4674304` and ordinary merge
`ed700595bb3d422ad321dc8ee8ead7da3e5403a5` share Git tree
`c3dc093d98b63a9e7150b0cd4609d3af766f8a00`.
[Review 6371712687](https://github.com/wa-pis/agent-paranoid-android/pull/759#pullrequestreview-6371712687)
binds independent AI technical review to that complete exact head with no
remaining findings. It is not human acceptance or a GitHub approving review.
Public GitHub metadata was read again for this reconciliation; the earlier
temporary review proof was cross-checked as historical supporting evidence.

The exact head has **50 successful GitHub checks and five conditional skips**,
plus a separate successful
[Read the Docs status](https://agent-paranoid-android--759.org.readthedocs.build/en/759/):
51 successful results in total. Merged main has **51 successful checks and four
conditional skips**. All five workflows on that exact merged commit succeeded:

- [CI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49803160065)
- [Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49803160215)
- [Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49803160102)
- [Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49803160349)
- [OpenSSF Scorecard](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49803160018)

The manifest retains compact identities, counts, review-body hash and links.
Conditional skips are not recorded as performed checks. These delivery records
close the scoped remote-CI/merged-delivery gates; they do not rerun or re-date
historical local checks, differential comparisons or reviews.

## Contract assessment and historical integrity

The merged implementation and focused regressions retain the privacy helper's
three original caller budgets and normalization's two reconciliation budgets,
including refusal after a parser before row copying or assignment. Both use
cooperative checks without charging native/business-rule work; ordinary direct
mandatory generation and transformation synthesis do not call the normalizer.
The lower scalable writer owns per-entity resources and cumulative state while
the coordinator retains scheduling and publication. Calibration retains typed
original inputs, numeric-only cache, bounded synthetic child/sample policy and
the same module worker alias; pure forecasting and public admission stay above
it. Architecture checks enforce the one-way ownership of both extractions.

All 28 original files move byte-for-byte, including historical local-only
verification, reviews, manifests and unchecked delivery tasks. Four separate
archive dispositions record current closure. Every original and retained patch
was compared directly with its source-commit bytes. Historical inventories and
source-bound debt observations retain their original scope; the current
inventory follows actual active directories.

This archive changes no runtime, dependency, public fixture, source access,
budget ceiling, receipt authority, approval, registration, activation, version
or release. Cooperative deadlines do not forcibly interrupt a single operation
or establish CPU/RSS guarantees. The extractions claim neither net code shrink
nor speedup or expanded capacity. Spec/profile scans, broader adapter/performance
work and human/external evidence gaps retain their own gates. No live data,
provider, operational receipt or dataset approval is involved.


## Local archival validation

A fresh focused run passed **396 tests with one existing platform skip** across
privacy and normalization budgets/equivalence, writer and calibration boundaries,
capacity/relational/publication behavior, architecture, public fixtures, SQL,
transformation budgets and retained activation-patch composition. Strict
OpenSpec passed all **33 entries** at the archive snapshot (27 baselines and
five active changes plus the template), before any separate next-debt proposal.
Direct source-byte checks confirm the 28 originals, four complete bodies,
fourteen patches and 25 unchanged baselines. Scoped whitespace checks pass.
These checks validate this reconciliation and reuse the exact merged runtime;
they are not a new complete project gate or expanded capacity campaign.
