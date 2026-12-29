# 1.8.2rc2 OpenSpec reconciliation

Local checkpoint: 2026-12-25 UTC, against freshly fetched `origin/main`
`800758d7d62545cc24c20f5170c2f96fca4ef05d` (tree
`2213c5ac308a269fe103eefbbb5ac15af21f627d`). The accepted signed
`v1.8.2rc2` source remains `aa0691fa998fb79bd0259e88adc72fef10acff44`.
This checkpoint prepares baseline/archive metadata and a
[stable release plan](stable-release-1.8.2-plan.md); it does not publish 1.8.2.

## Confirmed closure

| Change | Baseline result | Delivery evidence |
| --- | --- | --- |
| `feedback-release-1-8-2rc2` | No capability delta; metadata-only archive | Nine completed tasks; signed/public RC2 acceptance and separate documentation closure in PRs #806–808 |
| `fix-transformation-root-option-diagnostics` | Add one full requirement and three scenarios to `selective-source-transformation` | PR #806 and accepted RC2 composition, including the corrected malformed leading-flag diagnostics |
| `preserve-cli-artifact-no-overwrite` | Add one full requirement and five scenarios to `artifact-contract` | PR #801 delivery, retained in the independently reviewed and accepted RC2 composition |

The two spec-bearing changes used normal `openspec archive <change> --yes`.
The release bookkeeping change declares `skip_specs: true`, has no delta and
used `--skip-specs`. Validation was not skipped. Each complete added requirement
body occurs exactly once in its baseline; both preceding baselines remain exact
byte prefixes. Related earlier requirements were not substituted for these
distinct scopes.

All twelve original files retain their bytes and modes. In particular, the
historical unchecked delivery task in `preserve-cli-artifact-no-overwrite`
remains untouched; a new disposition closes delivery/baseline reconciliation.
Its historical input/report alias observation is resolved by the separately
archived #804 input-protection change, without rewriting the earlier evidence.
The [compact manifest](evidence/2027-rc2-openspec-archive.json) binds original
paths/hashes, integrated bodies, retained payload groups and active inventory.

## Evidence boundaries

[PR #801](https://github.com/wa-pis/agent-paranoid-android/pull/801) merged head
`3d81ec84d754ef63a26b7d061aef80d87fa2f0b7` as
`acc79aac5370c557ab801fd1f3cbbc53798a6444`. The closure does not invent an
independent final-head review for that PR. The broader runtime was subsequently
covered by RC2's independent technical AI composition reviews:
[source A](https://github.com/wa-pis/agent-paranoid-android/pull/806#issuecomment-8047336128),
[source B and diagnostic correction](https://github.com/wa-pis/agent-paranoid-android/pull/806#issuecomment-8048000856),
[artifact/control review](https://github.com/wa-pis/agent-paranoid-android/pull/806#issuecomment-8048258994)
and [signed-tag binding](https://github.com/wa-pis/agent-paranoid-android/pull/806#issuecomment-8048355955).
PR #806 head `c3837ff77a244580b5e048909d793021d618da06` and merge
`aa0691fa998fb79bd0259e88adc72fef10acff44` have the accepted tree
`f99b7da6dec118f1d5a2b91dcaef1c48527e2eae`.

[RC2 release evidence](../release-evidence-1.8.2rc2.md) records the Ubuntu
preflight, signed manifest, public distributions/images and independent
installed-wheel checks with their actual scopes and skips. Public artifact
acceptance does not itself verify candidate documentation. The full-release
verifier checks documentation entry/version/quickstart; Pages' built-in
verification follows the stable root. Separate
[candidate documentation verification](https://github.com/wa-pis/agent-paranoid-android/pull/808#issuecomment-8049903123)
checks EN/RU entry points, metadata and four export hashes against the retained
native Git state. Stable/default remains 1.8.1.

## Remaining work

The regenerated [active inventory](roadmap-2027-openspec-inventory-current.json)
contains five real proposals, down from eight; all retained rows are unchanged.

| Retained change | Missing evidence |
| --- | --- |
| `bounded-profile-statistics` | S4 external-profile provenance/version; implement only independently reproduced adapter gaps |
| `external-feedback-1-6` | Historical Trino application authentication configuration explaining the external 401 |
| `trino-authenticated-profiling` | A3 external version/configuration evidence |
| `port-local-improvements-1-7-1` | Human review decision against an explicit SHA |
| `project-evidence-and-onboarding` | Independent fixed-revision security review and actual participant target-ETL pilot |

Technical AI reviews and fictional rehearsals do not complete human review,
native security-audit identity, participant pilots, competitor comparison,
private PyPI administration inspection or new capacity measurements. This
archive grants no dataset approval, source authority or transformation activation.

## Local verification

The focused documentation/inventory, parser, overwrite/helper compatibility
and activation composition suite passed **225 tests**. A separate read-only
auditor reproduced **140 parser/overwrite/helper/activation tests**, checking
imports resolve to this worktree. Original payload preservation, complete-body
parity and unchanged inventory rows are checked against the fetched source.
The final documentation/inventory rerun passed **85 tests**; strict OpenSpec
passed **33/33 items**, and strict MkDocs and `git diff --check` passed.
Independent technical AI review of the complete local diff, including untracked
documents, dispositions and manifest, found **no actionable findings**. A separate
read-only audit confirmed the stable plan's release-contract boundaries. These
are local metadata reviews, not acceptance of a future stable SHA or artifacts.
The only test edit removes the three archived IDs from the existing
documentation inventory expectation; its promotion classification remains an
explicit future review gate in the stable plan.
No runtime, dependency, build, workflow, version or release publication changes.
