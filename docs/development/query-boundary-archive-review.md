# Query boundary changes: merged baseline and archival review

Date: 2026-12-12 (Europe/Samara). Fetched development source:
`03763875c7754a0a974dc717f196297da2d58bf8`. The source branch was clean and
synchronized before this separate archival branch was created. A read-only
eligibility review confirmed complete baseline coverage and merged delivery
evidence for both changes below. This reconciliation closes their scoped
technical delivery; human acceptance and release decisions remain separate.

## Complete baseline coverage

| Archived change | Complete baseline coverage | Reviewed delivery |
| --- | --- | --- |
| `2026-12-12-detach-postgres-query-failures` | `sql-query-source-profiling`: Detached query-adapter backend failures, including Backend acquisition fails and Known policy refusal remains distinguishable | [PR #748](https://github.com/wa-pis/agent-paranoid-android/pull/748), final head `8779345058e5dbc48d037628fd5985b99652e470` |
| `2026-12-12-remove-orjson-trino-dependency` | `python-runtime-support`: Trino JSON dependency boundary, including Trino extra is installed, Dependency constraints are widened and Concurrent spooled query results | The same final PR #748 head and merged source |

The complete delta bodies already occur byte-for-byte in the respective
`openspec/specs/sql-query-source-profiling/spec.md` and
`openspec/specs/python-runtime-support/spec.md` baselines: two requirements and
five scenarios in total. Canonical baseline files need no amendment.

The [reviewed final delivery](https://github.com/wa-pis/agent-paranoid-android/commit/8779345058e5dbc48d037628fd5985b99652e470)
and [merge](https://github.com/wa-pis/agent-paranoid-android/commit/03763875c7754a0a974dc717f196297da2d58bf8)
have identical Git trees. The final PR had 51 successful checks and five
conditional skips. All five post-merge workflows completed successfully:
[CI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48863629933),
[Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48863629952),
[Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48863629802),
[Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48863629786)
and [Scorecard](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48863629876).
Conditional privileged publication/signing checks and Scorecard execution are
not claimed as performed by these results.

## Source-bound implementation evidence

The [query-adapter debt review](query-adapter-debt-review.md) retains the original
PostgreSQL correction evidence: **6334 passed, 25 skipped**, **92.29%** coverage,
and independent review of runtime/contract
`9cebc3841091c285ee9b6a592ac3f0abcd865446`. These results precede the later
dependency and concurrent-query corrections.

The final combined implementation at
`8779345058e5dbc48d037628fd5985b99652e470` passed the Python 3.13 full suite:
**6342 passed, 25 skipped**, **92.30%** coverage, in 323.59 seconds. Its independent
read-only final review ran **130 focused tests**. These historical results are
bound to that reviewed implementation SHA; archival does not rerun or re-date
them. Checks and review of the archival patch are separate delivery evidence.

## Archival integrity

The six original proposal, tasks and specification files move into the two
dated archives without byte changes. The
[source-bound byte manifest](evidence/2027-query-archive-bytes.json) records their
SHA-256 hashes and immutable Git source. A separate `disposition.md` in each
archive records current closure. Historical task statements about remaining
active until merge and baseline reconciliation retain their original meaning
and bytes.

The documentation guard verifies the original bytes and complete baseline
coverage. The [current inventory](roadmap-2027-openspec-inventory-current.json)
is regenerated and checked against the actual remaining active set. Its six
entries already describe that set: #748 had added these two active directories
without refreshing the inventory. Consequently, reconciliation can leave the
inventory file byte-for-byte unchanged. Historical inventory snapshots remain
unchanged.

## Remaining scope and validation

The temporary Trino range `>=0.330.0,<0.336.0`, optional Requests floor
`>=2.32.4`, locked Trino 0.335.0 and removal of orjson remain the reviewed
dependency boundary. All other pins, including Requests 2.34.2, remain unchanged.
Widening that range requires its own compatible remediation and safety evidence.
Plain-JSON negotiation addresses conforming spooled responses; it does not
establish a hard decoder or wire-memory cap for a backend that violates the
negotiated protocol.

The fictional banking change remains active on this source; its separate
[PR #749](https://github.com/wa-pis/agent-paranoid-android/pull/749) is not part of
this archive. External evidence tasks, participant pilots, human acceptance and
other technical-debt investigations remain open according to their own records.

This patch changes no runtime behavior, dependency versions, SQL authority,
resource budgets, approval, registration, activation, version or release. Local
archival checks, independent review of its exact final head and remote CI are
recorded in its own draft PR. Historical implementation checks above do not
replace those checks or authorize merging the archival patch.
