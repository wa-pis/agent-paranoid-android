# Project Feedback: Review And Candidate Handoff

Historical preparation checkpoint on 2026-12-09;
[1.8.2rc1 public acceptance](../release-evidence-1.8.2rc1.md) now records the
completed release. The text below preserves preparation-time scope and gates.

At that checkpoint, PR #738 was reviewed and 1.8.2rc1 preparation requested;
see [candidate status](../1.8.2rc1-release-status.md) and [review](pr-738-review.md).
This remains preparation, not release acceptance.
Stable **1.8.1 remains recommended**. No tag, release, approval variable,
deployment or publication is changed by this handoff.

## Source And Scope

The original development branch `codex/1-6-parquet-typed` remains frozen at
`fcd2790b7b78cb9e79df33d5a4fc5de3ee7f3ed4`. It is based on 1.5.0 and is
576 commits behind the current main baseline. A trial merge produced 101
conflicted paths. Its isolated CI is not evidence that it can safely merge.

The review branch `codex/project-feedback-review` starts instead from main
`13bafa3125aee338d7444124a23d297ea7bebbbe` (1.8.1). It carries only the new evidence documents, pilot/review
checklists, three-table synthetic example, SQLite rehearsal, bounded benchmark
drivers and their focused tests. Existing production modules, Python support,
dependency lock, runtime budgets, database policies and release workflows
are inherited from current main. The runtime base additionally receives the
container security updates described below. No old runtime changes are replayed wholesale.

Secret scanning retains all rules and history coverage. Two exact fingerprints
from the retained development branch are added to the existing exceptions:
one verified file digest and one deliberately constructed fictional detector
fixture. No file, rule, commit range or new unknown finding is excluded.

OpenSpec metadata marks the already published 1.8.1 corrective release as
having no new capability delta, so strict validation can distinguish its
release bookkeeping from application-contract changes.

The existing public-CSV benchmark worker accepts explicit experiment-only row
and worker bounds; its defaults remain 750,000 rows and four workers. These
arguments do not change production defaults or source-access permissions.

## Completed Feedback Work

| Area | Evidence and scope |
| --- | --- |
| Onboarding | Customers, orders and order items; two foreign keys, formulas and temporal rules; saved-row checks |
| ETL rehearsal | In-memory SQLite imports and four rejected mutations, using generated fictional rows only |
| Performance | [Evidence register](../operations/performance.md): bounded 100k/1M and separate 10M experiments, with original hashes and limitations |
| Repository size | [Footprint diagnosis](../operations/repository-footprint.md): history ZIPs distinguished from distribution size; no history rewrite |
| Audit preparation | [Review boundaries and current inventory](../operations/external-review.md); no audit certification |
| Product validation | [Participant scorecard](../getting-started/product-validation-pilot.md#pilot-scorecard); no external participant result |

The old branch's final commit passed [CI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48254304402),
[Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48254309904),
[Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48254314831)
and [Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48254319607).
These close its CI repair, including Linux initialization and container scans.
They do not approve this new main-based branch or reproduce its performance.
New branch checks must be evaluated on the pull request's exact head.

## Local Preparation Checks

The main-based checkout passed the full `scripts/check_release.sh` gate on
2026-12-09 with CPython 3.13.14: **6279 passed, 25 skipped**, 92% coverage,
lint, strict source typing, compile, license/compatibility policy, schema
freshness, operational budgets and quickstart. The gate required execution
outside the macOS sandbox: the first restricted run rejected existing
controlling-TTY approval tests; the same isolated test and the complete rerun
passed without changing the approval implementation.

The combined focused example/benchmark/documentation checks passed **112
tests**. Strict MkDocs build and OpenSpec validation (**38/38**) passed.
Gitleaks 8.24.3 scanned all 1539 locally reachable commits with redacted output,
and separately scanned the staged patch, with no findings after the precise
historical exceptions. The preparation inventory verified 535 selected
files before the version bump; the refreshed manifest records its new count; it is not a security certification or an independent review.

Local checks precede the final documentation commit. Remote pull-request checks
must run on its exact head; neither these local results nor historical branch
gates substitute for them or for later version-bump acceptance.

## Container Gate Follow-up

The first main-based PR container scan reported ten installed packages affected
by [CVE-2026-53613](https://security-tracker.debian.org/tracker/CVE-2026-53613)
and [CVE-2026-136270](https://security-tracker.debian.org/tracker/CVE-2026-136270).
All three targets share the runtime base. It now pins the eight installed
util-linux binaries to Debian Bookworm `2.38.1-5+deb12u4` (including the
`bsdutils` epoch) and `libc-bin`/`libc6` to `2.36-9+deb12u15`, with explicit
installed-version checks. The non-root user and fail-closed scanner are retained.
The package-lock and production Python code are unchanged. Fresh amd64/ARM64
container builds, health checks and scans must pass on the final PR head.

## Review Order

1. Compare the PR against the recorded main baseline. Confirm that `src/`,
   package versions, lock, workflow permissions and source-safety settings are
   unchanged. Review the two exact scanner fingerprints separately.
2. Run the synthetic relational example and its ETL rehearsal. Check both valid
   imports and rejection of the two FK, formula and temporal mutations.
3. Check experiment limits, subprocess termination, value-free reports and
   scratch cleanup. Historical measurements retain their original source hashes;
   the newly ported drivers require fresh measurements for new capacity claims.
4. Verify the current inventory, CI results and the remaining evidence gaps.
5. Record reviewer identity, date, immutable SHA, scope and findings. Material
   AI assistance was used to prepare the code and documents; this is not an
   independent human security review.

## Release-Candidate Decision

The proposed next version, if this limited scope is accepted for packaging, is
**1.8.2rc1**. The proposal adds examples, evidence and developer experiments to
the existing 1.8.1 runtime; it does not justify replaying a 1.6 prerelease or
claiming a new runtime feature release. The owner subsequently requested candidate preparation. Version metadata is
1.8.2rc1 with the Beta classifier, while recommended stable installation stays
on 1.8.1. The candidate changelog contains onboarding and container security
impact; internal CI and historical evidence stay here.

Before a candidate can be tagged:

- Obtain exact-SHA review and the approval required by the current
  [release process](../release.md). CI is not that approval.
- Bump package metadata and `version.py` together, use the Beta classifier,
  move reviewed changelog entries and update candidate-specific guidance while
  retaining the recommended stable pin.
- Run the full release gate, wheel/sdist and Ubuntu artifact preflight, every
  applicable exact-commit CI/security/documentation/container gate, and the
  signed acceptance-manifest checks. A version bump requires renewed evidence.
- Only after acceptance set the approved commit and create the signed tag.
  Published package/image verification remains a post-publication gate.

## Open External Evidence

Independent security audit, participant ETL pilot, independent competitor
comparison and large relational capacity remain open. No formal anonymity
guarantee, customer adoption or enterprise-readiness certification is added.
The historical native security scan failed to launch; workbench target identity
must be resolved before retrying it. CodeQL and secret scanning are separate
checks and do not close that limitation.
