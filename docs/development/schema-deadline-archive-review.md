# Schema deadline: merged baseline and archival review

Recorded 2026-12-16 (Europe/Samara), against fetched default `origin/main`
`31ed9b3595c7da1f8255b05acfc225af82bbdc38`. This bookkeeping archives
`bound-schema-validation-deadlines` after its reviewed delivery in
[PR #758](https://github.com/wa-pis/agent-paranoid-android/pull/758).

## Complete baseline integration

The complete **Schema traversal shares the invocation deadline** requirement
and all **five scenarios** were absent from the fetched dataset-validation
baseline. Normal `openspec archive bound-schema-validation-deadlines --yes
--json`, with `TZ=Europe/Samara` and `OPENSPEC_TELEMETRY=0`, integrated the whole
body into `openspec/specs/dataset-validation/spec.md`; specification updates were
not skipped. It now occurs exactly once. The
[source-bound manifest](evidence/2027-schema-deadline-archive.json) binds the
entire stripped requirement body, rather than only its title.

## Exact reviewed delivery

The reviewed head `cbf33206acc5d5fe457d62e3a8dce7eb02b37f2e` and ordinary merge
`31ed9b3595c7da1f8255b05acfc225af82bbdc38` share Git tree
`2b476d3ed8ee02b03db38f8b7595ad15e57b9d4f`.
[Review 6365521068](https://github.com/wa-pis/agent-paranoid-android/pull/758#pullrequestreview-6365521068)
binds independent AI technical review to that complete exact head with no
remaining findings. It is not human acceptance or a GitHub approving review.
Public GitHub metadata was read again for this reconciliation.

The exact head has **50 successful GitHub checks and five conditional skips**,
plus a separate successful
[Read the Docs status](https://agent-paranoid-android--758.org.readthedocs.build/en/758/).
Merged main has **51 successful checks and four conditional skips**. All five
workflows on that exact merged commit succeeded:

- [CI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49729132667)
- [Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49729132731)
- [Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49729132705)
- [Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49729132739)
- [OpenSSF Scorecard](https://github.com/wa-pis/agent-paranoid-android/actions/runs/49729132716)

The manifest retains compact identities, counts and links. Conditional skips
are not recorded as performed checks. These delivery records close the scoped
remote-CI/merged-delivery gate; they do not rerun or re-date historical local
checks, differential comparisons or reviews.

## Historical integrity and limits

All six original files move byte-for-byte to the dated archive, including the
independent review and the unchecked final task. A separate
[disposition](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/archive/2026-12-16-bound-schema-validation-deadlines/disposition.md)
records current closure. The manifest binds each original to the fetched source
and retains all fourteen historical/test-only activation patch hashes. Each
archived file and patch was compared directly with its source-commit bytes.

Documentation regressions guard those six byte hashes, the whole body exactly
once with five scenarios, the disposition, compact delivery proof and unchanged
patches. The [current inventory](roadmap-2027-openspec-inventory-current.json)
is regenerated from actual active directories; historical inventories and
source-bound observations in the [debt review](roadmap-2027-debt-review.md)
remain unchanged.

This archive changes no runtime, dependency, public fixture, source access,
budget ceiling, receipt authority, approval, registration, activation, version
or release. Normalization/privacy traversal and hard CPU/RSS interruption remain
outside the delivered correction. Other evidence gaps and broader adapter and
performance work retain their own gates. No live data, provider, operational
receipt or dataset approval is involved.


## Local bookkeeping validation

The documentation and inventory suites passed **66 tests**. Ruff on the changed
documentation test file, strict MkDocs and Git whitespace checks passed. Strict
OpenSpec validation passed all **34 entries** (27 baselines and seven change
entries including the template). The regenerated inventory contains six active
changes: the five existing evidence/work items and the separate new
`bound-generated-privacy-validation-deadlines` proposal. That follow-up retains
its own implementation and delivery gates; these archive checks certify no
privacy correction or universal inner-loop deadline behavior.
