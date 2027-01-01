# 1.9.0rc3 release evidence

**Unpublished acceptance checklist.** Prepared 2027-01-01 UTC for the minimal
release-documentation guard correction and RC3 checks, without publication.
This is a preparation record, not a signed acceptance manifest. No final RC3
source, approvals, gate results, distribution hashes or public verification are
asserted here. Stable 1.8.2 remains recommended. See
[status](1.9.0rc3-release-status.md), [release process](release.md#190rc3-unpublished-preparation)
and the [stable plan](development/stable-release-1.9.0-plan.md).

## Comparison and preparation scope

| Identity | Value |
| --- | --- |
| Accepted comparison | Signed `v1.9.0rc2` |
| RC2 tag object | `5e800b21174db5a434bb7892ce1fcbf48bf42734` |
| RC2 package source | `7cc406b3481a0d0dc915b5b1aecd23410db7321d` |
| RC2 package tree | `8b5edeeffaa7d5738f45f42cf4ba6798c46f06de` |
| Preparation base | Main `94c95f4f7ddcd8525e6ad6dacc87d02c76898b0f`, [PR #867](https://github.com/wa-pis/agent-paranoid-android/pull/867) merge |
| Final frozen RC3 SHA/tree and commit epoch | Pending; the preparation base does not qualify the candidate |

Review every included hunk against RC2, including post-RC2 documentation and
OpenSpec metadata already merged. The new executable delta is confined to the
release-documentation guard/regressions. Application source changes only its
version; package and root lock metadata become `1.9.0rc3`. Dependency resolution,
workflows, schemas, tracked fixtures, public runtime and activation are retained.
The proposal at `openspec/changes/fix-unpublished-stable-documentation-guard/`
adds an explicit unpublished-stable preparation scenario while preserving the
complete existing requirement and its earlier scenarios. No original proposal
or task is closed by creating this additional change.

## Required fresh qualification

| Check | RC3 checkpoint |
| --- | --- |
| Guard regression and focused release/documentation/activation checks | Bind actual frozen-head execution externally; no result asserted by this checklist |
| Strict OpenSpec/MkDocs and full release gate on frozen head | Actual command, environment, counts/skips and outcome required |
| Independent complete-source and safety/policy review at frozen head | Exact SHA/tree and scope required |
| Authorized final-main merge and independent head/main source binding | Pending; head review alone does not accept a later merge |
| Exact final-main full gate and CI, Containers, Documentation, Security, Scorecard | Pending for the final RC3 source |
| Exact final-source Ubuntu no-publish preflight and wheel/sdist hashes | Pending; retain actual run, epoch, sizes and digests |
| Independent artifact contents/source binding and isolated installed acceptance | Pending for the actual RC3 distributions and executed profiles |
| Final source/artifact/evidence decision | Pending; keep failed attempts and conditional skips with their identities |
| Signed publication and public artifact verification | Deferred; requires a separate explicit publication decision |
| Separate release-documentation publication and full verification | Deferred; independent revision and retained-build/public-byte evidence required |

Keep logs, machine-readable results, Ubuntu distributions and independent
receipts outside the frozen source. Record actual head results in those receipts
or the PR body after freeze. Do not copy RC2 counts, cells, hashes or successful
workflows into RC3 result fields. Head and final-main artifacts retain their own
commit-derived epochs; tree equality alone does not qualify a different build.

The eventual schema-1 signed manifest needs the exact accepted source,
eighteen required finding dispositions, scoped approvals, four named gate
entries and actual Ubuntu wheel/sdist hashes. Scorecard remains separate
release evidence. This checklist does not create that manifest, set
`RELEASE_ACCEPTED_COMMIT`, sign a tag or dispatch publication.

## Retained limits

The owner authorized minimal RC3 preparation and checks only. Labelled routine
CI previews do not prove package publication, and no active installation command
is advanced to unpublished RC3. Catalog, root/stable/default and public stable
pins remain on 1.8.2; published RC2 history and evaluation pins remain intact.

The guard correction and its fresh candidate acceptance are prerequisites to
revisiting stable promotion. RC2 is still the accepted comparison; unpublished
RC3 is not adopted as the stable baseline. Human security audit, participant
ETL pilot, authenticated Trino provenance, broader numerical refactoring goals,
competitor comparison and larger relational capacity remain open. Technical AI
review is not human audit or dataset consent. No real-data access, preservation
approval or new transformation activation is authorized.
