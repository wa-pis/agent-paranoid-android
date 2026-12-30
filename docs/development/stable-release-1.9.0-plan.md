# Stable 1.9.0 release plan

Prepared 2026-12-30. Status: **plan only; stable publication is not authorized**.
Promote only the
runtime already accepted in signed `v1.9.0rc1`, through the version and
documentation changes permitted by the [release contract](../release.md) and
[ADR-0019](../adr/0019-release-integrity.md). Stable 1.8.2 remains recommended.
This checkpoint changes no package version and performs no publication.
The owner's RC1 publication grant applies to that exact candidate; stable
publication needs its own explicit decision after the fresh gates below.

## Accepted starting point and fixed scope

| Identity | Value |
| --- | --- |
| Accepted signed tag | `v1.9.0rc1` |
| RC1 tag object | `77555666f2f7ea3a96a14fa8be5594fca89573ad` |
| Accepted package source | `21e4b9c80f3ee7c5a439bc27222326569c457879` |
| Accepted package tree | `b088eb42a291cd2a18a09421efedda3181f59697` |
| Planning base, freshly fetched main | `6e858d70434b6854cd2659d7a7fe356c0b72102a` |
| Published RC1 documentation revision | `6e858d70434b6854cd2659d7a7fe356c0b72102a` |

The [candidate status](../1.9.0rc1-release-status.md) and
[release evidence](../release-evidence-1.9.0rc1.md) record the accepted runtime,
exact-source gates, Ubuntu artifacts, installed acceptance and signed manifest.
[Release](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52732282158),
[Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52732282208)
and [PyPI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52734561081)
publication succeeded. The
[artifacts verifier](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52735539635)
passed 13/13 jobs with its documentation step intentionally skipped. The later
[full verifier](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52739453630)
passed 13/13 jobs including the published-documentation step. These are distinct
scopes, not two executions of the same documentation gate.

[Documentation PR #841](https://github.com/wa-pis/agent-paranoid-android/pull/841)
merged at the planning base with the reviewed documentation tree. All five main
workflows passed there; Deploy, Verify and Retain steps were read back. Public
EN/RU pages, four exports and all 265 Markdown sources were verified for that
documentation revision. The whole retained workflow ZIP and build-manifest
digest were not independently compared. Package acceptance remains bound to
`21e4b9c80f3ee7c5a439bc27222326569c457879`, not the later documentation commit.
Root/stable/numbered 1.8.2 guidance retained its previous identity.

At this planning base, the complete difference from RC1 comprises fifteen
documentation/metadata paths. Runtime, tests, dependencies, packaging and
workflows are unchanged. The [OpenSpec reconciliation](1.9.0rc1-openspec-reconciliation.md)
finds the four delivered feature changes already archived and no additional
archive eligible; all five active changes remain evidence-dependent. Its
baseline Purpose corrections describe the published candidate without changing
requirements or scenarios. Later changes must be classified again.

Retain the accepted DDL/JSON Schema import, generation, profiling, validation,
resource, privacy and transformation boundaries. No new feature, refactor,
dependency upgrade or changed activation belongs in stable promotion. RC1
approvals, Ubuntu hashes, installed results, benchmarks and public checks retain
their exact source/artifact identities. Never relabel them as stable acceptance.
The broader code-reduction targets remain unfinished, as do larger relational
measurements and other next-cycle work; those are separate from promoting an
unchanged accepted runtime. A reproduced release-blocking defect still stops
promotion.

## 1. Review the complete promotion diff

When stable preparation is authorized, start a focused branch from freshly
fetched main and preserve unrelated work. Compare every hunk directly with
signed `v1.9.0rc1`, including post-candidate changes already on main:

```bash
git diff --name-status v1.9.0rc1 HEAD
git diff v1.9.0rc1 HEAD
```

The permitted promotion changes are limited to:

- `pyproject.toml`: version `1.9.0` and release-status classifier only.
- `src/test_data_agent/version.py`: `__version__` only.
- `uv.lock`: root project version only; resolved dependency versions and hashes
  remain unchanged.
- `CHANGELOG.md`: dated stable promotion and links, retaining candidate history.
- Release-facing version references, release notes/evidence, roadmap and
  OpenSpec baseline/completion/archive metadata describing only behavior
  already accepted in RC1.
- Any necessary release-validation assertion change must meet the existing
  version-only metadata exception exactly; no scenario, fixture, runtime/safety
  assertion or product coverage may change.

File names do not establish eligibility. In particular, current unmerged
[PR #838](https://github.com/wa-pis/agent-paranoid-android/pull/838),
[PR #839](https://github.com/wa-pis/agent-paranoid-android/pull/839) and
[PR #840](https://github.com/wa-pis/agent-paranoid-android/pull/840) are outside
the accepted RC1 source. Any runtime/API, dependency, packaging/build,
workflow/container, security-boundary, schema, fixture or runtime/safety-test
change requires a **fresh numbered RC**, its own acceptance and public
verification before stable promotion. An ordinary merge to main does not make
such a change eligible for this plan. Keep unrelated improvements in their own
development cycle; stop this promotion if main no longer meets the permitted
diff or a blocking defect needs correction.

Exit: complete hunk classification against RC1, no blocking findings and an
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
The stable version and commit epoch produce new distributions; RC1 hashes
cannot qualify them. Independently inspect the actual wheel/sdist contents and
their source binding, then rerun the applicable isolated installed-artifact
acceptance, including wheel and sdist, supported optional/CLI/MCP profiles and
upgrade from official stable 1.8.2. Record executed cells and failures without
normalizing them into historical RC1 counts. Use fictional fixtures only; no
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
Retain its actual run URL, job results and platform limits. No RC1 publication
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
all historical catalog entries. Keep RC1's numbered edition, evidence and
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

The five [active proposals](roadmap-2027-openspec-inventory-current.json) remain
open. This reconciliation does not manufacture their missing evidence or
archive them through release promotion:

| Change | Remaining evidence |
| --- | --- |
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
correct the cause through the release contract rather than reusing RC1 proof.
The final stable record must retain each actual SHA/tree/tag, review, workflow,
artifact digest, publication and documentation checkpoint separately. None of
those future stable steps has been executed by this plan.
