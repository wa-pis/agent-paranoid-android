# Stable 1.9.0 release plan

Updated 2027-01-01. Status: **plan only; stable publication is NO-GO and is not
authorized**. Signed `v1.9.0rc2` remains the last accepted candidate. The owner
selected minimal `1.9.0rc3` guard correction, preparation and checks, without
publication; unpublished RC3 is not adopted as the stable baseline. Stable
1.8.2 remains recommended, with its catalog, public pins and default unchanged.
No stable `1.9.0` version metadata or release is created at this checkpoint.
The [release contract](../release.md) and
[ADR-0019](../adr/0019-release-integrity.md) still govern future promotion.

## RC3 guard prerequisite — unpublished

`BLOCKED_STABLE-DOC-GUARD-1` reproduced a release-validation defect: when the
active project version is numeric stable `1.9.0` but the verified stable
recommendation remains `1.8.2`, the entrypoint test requires an RC suffix.
Advancing the public recommendation to satisfy the test would misrepresent an
unpublished release. The correction changes guard behavior and therefore needs
a new candidate; it is not eligible as a silent version-only stable hunk.

The [RC3 status](../1.9.0rc3-release-status.md) and
[acceptance checklist](../release-evidence-1.9.0rc3.md) cover the correction,
focused positive/negative preparation regressions and candidate metadata.
Application runtime remains RC2 except `__version__`; dependencies, workflows,
schemas, tracked fixtures, source authority and activation remain unchanged.
Frozen-head proof belongs in external receipts or the PR body. Final-main
binding, five fresh workflows, full gates, Ubuntu distributions, installed
acceptance and eventual public RC3 verification retain their own required
identities; no RC2 result substitutes for them.

The strict future numeric-stable preparation contract uses paired metadata:

- README: ``Stable `{version}` is being prepared locally``.
- Status: `**Unpublished stable promotion preparation.**`.
- Evidence: both `**Unpublished acceptance checklist.**` and
  `**Release scope: stable promotion preparation.**`.

Those markers distinguish future unpublished stable preparation from candidate
preparation; they do not label current RC3 as stable or publish either version.
RC3 keeps its existing candidate markers. The new proposal is
`openspec/changes/fix-unpublished-stable-documentation-guard/`; the six proposals
retained by RC2 reconciliation remain untouched.

Steps 1–4 below remain future promotion requirements. Do not restart stable
promotion or replace the accepted candidate table until RC3 earns complete
acceptance and public verification under a separate publication decision and
is explicitly selected. Then update the baseline and compare every promotion
hunk against that accepted tag. The present authorization performs no tagging,
accepted-commit setting, package/image or formal release-documentation
publication.

## Accepted starting point and fixed scope

| Identity | Value |
| --- | --- |
| Accepted signed tag | `v1.9.0rc2` |
| RC2 tag object | `5e800b21174db5a434bb7892ce1fcbf48bf42734` |
| Accepted package source | `7cc406b3481a0d0dc915b5b1aecd23410db7321d` |
| Accepted package tree | `8b5edeeffaa7d5738f45f42cf4ba6798c46f06de` |
| Current preparation base, freshly fetched main | `94c95f4f7ddcd8525e6ad6dacc87d02c76898b0f`, PR #867 merge |
| Published RC2 documentation revision | `301a07f67d7a430d08580efe661ddcae46b34ed9`, separate from package source |

The [candidate status](../1.9.0rc2-release-status.md) and
[release evidence](../release-evidence-1.9.0rc2.md) record completed exact-source
review, five main workflows, Ubuntu preflight and 22 installed-artifact profiles
with 220 successful commands. The schema-1 signed tag binds the accepted
source, scoped finding dispositions, technical AI approval, four main gates
and actual Ubuntu distribution hashes. These are RC2 results, not stable gates.

[Release 52911702508](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52911702508),
[Containers 52911702298](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52911702298)
and automatically dispatched [PyPI 52913027745](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52913027745)
succeeded. Actual public distributions match the signed Ubuntu hashes; their
portable source/tag-bound attestations passed. The
[artifacts verifier 52915732559](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52915732559)
passed 13/13 jobs with its documentation step intentionally skipped. The later
[full verifier 52919205257](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52919205257)
passed 13/13 including that step. These are distinct scopes, not two executions
of the same documentation gate. Public image workloads ran on AMD64; the
separate pre-publication target/platform gates supply ARM64 runtime evidence.

[Documentation PR #857](https://github.com/wa-pis/agent-paranoid-android/pull/857)
merged at the documentation revision above with its independently reviewed tree.
Applicable PR/main CI and the separate deployment, verification and native
retention jobs passed. The
[Documentation run 52918396531](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52918396531)
produced the retained build. Independent verification compared EN/RU candidate
pages and all four exports with that build, checked all 274 Markdown source
files against exact documentation revision, and verified the whole retained
workflow ZIP against its API digest. Embedded identities, root/stable retention
and the `next` mapping were checked separately. The durable publication bundle
`publication-rc2-main-7cc406b3` and its independently verified archive retain the
actual receipts; the earlier qualification archive remains unchanged.

The package remains bound to `7cc406b3481a0d0dc915b5b1aecd23410db7321d`, not the
later documentation commit. At the RC2 publication checkpoint, the difference
from RC2 was PR #857's fifteen documentation/metadata paths. The current base
also includes PR #867's [OpenSpec reconciliation](1.9.0rc2-openspec-reconciliation.md)
and its reviewable baseline/status metadata: the complete RC2-to-`94c95f4f7`
base comparison has 21 documentation/metadata paths. New RC3 guard/version
changes follow that base and require their own candidate review. Every hunk in an eventual stable
composition must still be classified. That recheck did not complete the six
proposals or their missing numerical/external evidence. Published RC1 and its
[original evidence](../release-evidence-1.9.0rc1.md) remain historical; neither
RC1 nor earlier RC2 feature-head receipts are relabelled as final RC2 or stable
acceptance.

Retain the accepted DDL/JSON Schema import, generation, profiling, validation,
resource, privacy and transformation boundaries. The refactoring developed in
#838–#840 and integrated through #845 is already accepted in RC2, together with
#844's three test repairs. No further feature, refactor, dependency upgrade or
changed activation belongs in stable promotion. RC2 approvals, Ubuntu hashes,
installed results and public checks retain their own source/artifact identities;
never reuse them as stable acceptance. Broader production-code reduction goals,
larger relational measurements and other next-cycle work remain open; they are
separate from promoting an unchanged accepted runtime. A reproduced
release-blocking defect still stops promotion.

The future stable checkpoint remains entirely pending: no stable SHA/tree,
five exact-stable main gate results, fresh Ubuntu hashes or installed-artifact
matrix, independent stable approvals, explicit stable publication grant,
stable artifacts/full verification or stable documentation checkpoint has
been recorded by this plan.

## 1. Review the complete promotion diff

When stable preparation is authorized, start a focused branch from freshly
fetched main and preserve unrelated work. Compare every hunk directly with
signed `v1.9.0rc2`, including post-candidate changes already on main:

```bash
git diff --name-status v1.9.0rc2 HEAD
git diff v1.9.0rc2 HEAD
```

The permitted promotion changes are limited to:

- `pyproject.toml`: version `1.9.0` and release-status classifier only.
- `src/test_data_agent/version.py`: `__version__` only.
- `uv.lock`: root project version only; resolved dependency versions and hashes
  remain unchanged.
- `CHANGELOG.md`: dated stable promotion and links, retaining candidate history.
- Release-facing version references, release notes/evidence, roadmap and
  OpenSpec baseline/completion/archive metadata describing only behavior
  already accepted in RC2.
- Any necessary release-validation assertion change must meet the existing
  version-only metadata exception exactly; no scenario, fixture, runtime/safety
  assertion or product coverage may change.

File names do not establish eligibility. The #838/#839/#840 refactoring
integrated through #845 and the #844 test repairs are already part of accepted
RC2; they are not unmerged work or extra stable-promotion hunks. Any further
runtime/API, dependency, packaging/build, workflow/container, security-boundary,
schema, fixture or runtime/safety-test change beyond RC2 requires a **fresh
numbered RC**, its own acceptance and public verification before stable
promotion. An ordinary merge to main does not make a new executable change
eligible. Keep unrelated improvements in their own development cycle; stop this
promotion if main no longer meets the permitted diff or a blocking defect needs
correction.

Exit: complete hunk classification against RC2, no blocking findings and an
independent review bound to the complete final stable SHA/tree. Any later
source change requires fresh applicable review; a reviewed branch head alone
does not accept a different merge commit.

## 2. Accept the exact stable source and new distributions

Run the full `scripts/check_release.sh`, strict OpenSpec, strict MkDocs and all
applicable release checks on the promotion head. Merge only the reviewed,
conflict-free result after green required checks, when that merge is
authorized. Repeat exact-source acceptance on final main and record any
reviewed-head/merge tree equivalence. Require successful **CI, Containers,
Documentation, Security and OpenSSF Scorecard** runs for that exact main SHA.
Handle missing dispatches through the existing release process while the
reviewed SHA remains main's tip; do not substitute a run on another commit.

Run the existing no-publish Ubuntu preflight for that exact reviewed main SHA:

```bash
gh workflow run release-preflight.yml \
  --ref main \
  --field commit=<reviewed-stable-main-sha>
```

Retain its actual environment, full-gate results, pass/skip reasons, commit
epoch, wheel, sdist and `ARTIFACT_SHA256`, with run URL and actual sizes/hashes.
The stable version and commit epoch produce new distributions; RC2 hashes
cannot qualify them. Independently inspect the actual wheel/sdist contents and
their source binding, then rerun the applicable isolated installed-artifact
acceptance, including wheel and sdist, supported optional/CLI/MCP profiles and
upgrade from official stable 1.8.2. Record executed cells and failures without
normalizing them into historical RC2 counts. Use fictional fixtures only; no
real database/source or local preservation approval is created by this gate.

Obtain fresh independent technical source/policy and artifact/evidence review
of the complete stable SHA/tree and actual Ubuntu distributions. Name the
reviewer and scope accurately; technical AI review does not close a human
security-audit or explicit human-review task.

Exit: exact stable main SHA/tree, no blocking findings, independent final
source/artifact acceptance, five successful main workflow URLs, fresh Ubuntu
wheel/sdist hashes and fresh installed-artifact results. Until these exist,
stable publication is **NO-GO**.

## 3. Obtain the stable decision, sign and publish

Prepare the existing schema-version-1 signed annotated-tag manifest for the
accepted stable source. Bind release identity, the eighteen required finding
dispositions (RC6-S1–S4 and RC6-S7–S20), scoped approvals and exact wheel/sdist
names and SHA-256 hashes to that main SHA. Every finding must be closed or
explicitly approved with actual HTTPS evidence. The manifest has exactly four
named gate entries: CI, Containers, Documentation and Security. Record
Scorecard separately in release evidence; do not add an unsupported fifth key.
Retain the actual scope of observable-control approvals, including any private
PyPI administration evidence that remains unavailable.

Only after exact-source/artifact acceptance and a separate explicit stable
publication decision, set and read back `RELEASE_ACCEPTED_COMMIT`, validate the
complete manifest and signatures, and create signed immutable `v1.9.0` at the
verified main SHA. Do not move or replace any candidate or stable tag. The tag
build must reproduce the accepted Ubuntu wheel/sdist hashes before attestation
or publication. Require successful Release, PyPI and three-target container
publication; record actual public hashes, SBOM/provenance, attestations,
signatures and image digests/platforms. A correction to workflows, dependencies
or runtime first requires a new accepted RC.

Run the public-release verifier with **artifacts** scope for stable `v1.9.0`
and its exact commit before advancing stable documentation. Inspect the actual
public GitHub/PyPI bytes against accepted hashes and the signatures,
attestations, installed-package workflows and images covered by the verifier.
Retain its actual run URL, job results and platform limits. No RC2 publication
receipt substitutes for these observations.

Exit: explicitly authorized signed stable publication, matching public
distributions/images and successful stable artifacts-scope verification.
Failure or missing evidence keeps documentation promotion **NO-GO**.

## 4. Publish stable documentation as a separate checkpoint

Only after stable artifacts verification succeeds, prepare a reviewed
documentation revision with stable status/evidence, EN/RU entry points and
active installation references. Add stable `1.9.0`, its exact package commit
and successful stable artifacts-verification run to the stable-only
`docs/releases.json`; advance its stable pointer only then. Preserve 1.8.2 and
all historical catalog entries. Keep RC2 and RC1 numbered editions, evidence and
identities intact.

Use the existing [Pages/mike process](documentation.md). Record the
documentation revision independently from the stable package SHA. Promote the
stable alias and compatibility root to 1.9.0 at this stage, retain historical
mike editions and verify the preceding `next` state is preserved. Do not add a
separate default alias or run `mike set-default`.

Require successful deployment and public documentation verification, followed
by the separate successful native mike-state retention job. Independently
check selected-edition EN/RU entry points and metadata, root/stable identities,
historical versions and all four downloadable formats: PDF, standalone HTML,
Markdown source ZIP and selected-version site ZIP. Compare downloaded bytes,
embedded identities and source inventory with the matching retained native
build/export manifest, not a newly constructed baseline from the live site.
If retention fails after deployment, recover the matching retained mike-state
artifact before another publication, as the documentation procedure requires.

Then run the public-release verifier with **full** scope and retain its actual
documentation version/entry/quickstart results separately. An artifacts-scope
pass has no documentation acceptance; a full verifier or Pages/root pass alone
does not prove every export hash or retained historical edition. Each later
documentation revision needs its own applicable publication, retention and
public-byte checks.

Exit: accepted stable catalog, verified EN/RU edition, stable alias/root,
retained history and `next`, four matching exports, successful native retention
and full-scope public verification, all bound to the separate package and
documentation identities.

## Retained OpenSpec work and final decision

The six proposals retained by the RC2 reconciliation remain open. The
[current inventory](roadmap-2027-openspec-inventory-current.json) additionally
tracks the new RC3 guard proposal as a seventh item. Its own candidate checks
remain separate; no existing task is closed or archived through this preparation:


| Change | Remaining evidence |
| --- | --- |
| `deep-refactor-original-targets` | Unfinished production LOC/complexity targets, duplication disposition and full-program compatibility, deterministic/performance and independent acceptance evidence; bounded accepted increments do not complete the program. |
| `bounded-profile-statistics` | External profile provenance/version; any adapter gap must be independently reproduced. |
| `external-feedback-1-6` | Historical Trino application authentication configuration and the external 401 cause. |
| `port-local-improvements-1-7-1` | A human review decision against an explicit SHA. |
| `project-evidence-and-onboarding` | Independent human security review and an actual participant ETL pilot with approved summaries. |
| `trino-authenticated-profiling` | Version/configuration evidence for the external failure; any correction requires separate reproduction. |

Fictional ETL demonstrations, automated gates, AI reviews, candidate publication
and stable version metadata cannot replace these inputs. No dataset approval,
real-source acceptance, new transformation activation or preservation consent
is granted by this plan or a package release. Other deferred comparison,
capacity and refactoring goals keep their own evidence and delivery scope.

Stable is **GO** only after the permitted complete diff, independent exact-SHA
source/artifact acceptance, five main gates, new Ubuntu distributions and
installed acceptance, signed manifest and explicit stable publication decision
are recorded. Public package acceptance and stable documentation completion
then require their own observed gates in steps 3–4. A disallowed hunk, blocking
defect, failed gate, missing approval or identity/hash mismatch is **NO-GO**;
correct the cause through the release contract rather than reusing RC2 proof.
The final stable record must retain each actual SHA/tree/tag, review, workflow,
artifact digest, publication and documentation checkpoint separately. None of
those future stable steps has been executed by this plan.
