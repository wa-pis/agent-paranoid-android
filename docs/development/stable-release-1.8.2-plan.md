# Stable 1.8.2 release plan

Prepared 2026-12-25 UTC. Status: **stable package/public artifacts and first
stable documentation checkpoint accepted**. Signed `v1.8.2`
binds accepted package source `8b3c5b8dfbf9ce3267d7b762fd31943dc865f694`;
the [artifacts verifier](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51802205606)
passed 13/13 jobs. The [stable evidence](../release-evidence-1.8.2.md) records
completed source/artifact acceptance and publication from steps 1–3 below.
Step 4 first passed at C1 documentation revision
`e6269d2370385525aa1d23bf64271b4e93e67e9c`: Pages publication/native retention,
independent EN/RU metadata and same-build exports, and full public verification
are recorded in that exact checkpoint's [evidence](../release-evidence-1.8.2.md).
This later evidence update has its own generated documentation revision and
must complete its own applicable publication/retention/byte checks. The original
preparation checkpoint was PR #809's
merge `f58278267c2d55d7a4e6cc0c78e0ba474b0237fa`; its role and the procedure
below are retained. The promotion procedure is governed by
[the release contract](../release.md), not by task completion or a version string.

## Accepted starting point and fixed scope

Promote the runtime already accepted in immutable signed `v1.8.2rc2`:

| Identity | Value |
| --- | --- |
| RC2 tag object | `7fe612e0df943c02ee45d75f9daee66b34fdd8c9` |
| Accepted source | `aa0691fa998fb79bd0259e88adc72fef10acff44` |
| Accepted tree | `f99b7da6dec118f1d5a2b91dcaef1c48527e2eae` |
| Planning base, freshly fetched main | `800758d7d62545cc24c20f5170c2f96fca4ef05d` |

The fetched main differs from RC2 in fifteen documentation/metadata paths;
runtime, tests, dependencies, packaging and workflows are unchanged at that
checkpoint. The [OpenSpec reconciliation](rc2-openspec-archive-review.md)
archives three confirmed changes, adds two full baseline requirements/eight
scenarios and retains five evidence-dependent proposals. It introduces no
new behavior. Retain the RC2 refactors, overwrite/input protection, sanitized
CLI diagnostics, MCP responses and fictional banking example as accepted.
Defer new features, unrelated refactors and dependency upgrades.

RC2's [release evidence](../release-evidence-1.8.2rc2.md) remains historical
evidence for that artifact. Its Ubuntu digests, approvals, gate URLs and public
checks cannot be relabelled as stable acceptance.

## 1. Review the complete promotion diff

After authorization to prepare stable, create a focused promotion branch from
fresh main. Review every hunk directly against `v1.8.2rc2`, including changes
already merged after the candidate:

```bash
git diff --name-status v1.8.2rc2 HEAD
git diff v1.8.2rc2 HEAD
```

Expected changes are limited to:

- `pyproject.toml`: version `1.8.2` and stable release-status classifier only.
- `src/test_data_agent/version.py`: `__version__` only.
- `uv.lock`: root project version only; resolved versions and hashes unchanged.
- `CHANGELOG.md`: dated promotion entry and links, retaining RC history.
- Active release-facing version references, stable evidence, roadmap and
  OpenSpec baseline/completion/archive metadata for already accepted behavior.
- Existing release-validation assertions that only normalize a hard-coded
  version to the active package version, under the existing release contract.

One specific reconciliation hunk received independent scope classification:
`tests/test_documentation.py` removes only the three archived names from the
existing active-OpenSpec inventory expectation. It changes no test logic,
scenario, fixture, runtime/safety assertion or product coverage. Proposed
classification: declarative archive inventory metadata. Independent review of
`c1425634d5b773631e1afe5c04c3b232f62299e6` found it fits the existing OpenSpec
archive-metadata category: enumeration and the equality assertion are unchanged.
This does not extend the separate version-only assertion exception or grant
general permission to edit documentation tests. Fresh final promotion review
must still bind the complete stable SHA, including this unchanged hunk.

**Stop promotion and prepare a new numbered RC** for any runtime/API, dependency,
packaging/build, workflow/container, security-boundary, schema, fixture or
runtime/safety-test change outside the permitted metadata categories. Resolve
known blocking defects or confirmed unremediated critical vulnerabilities in
supported routes before declaring go. File names alone never establish scope.

Exit: a complete hunk-by-hunk review against RC2, no blocking findings, and an
independent decision bound to the exact final promotion SHA/tree. Re-review any
subsequent change; do not reuse an approval from another source revision.

## 2. Accept the exact stable source and new Ubuntu artifacts

Run the full `scripts/check_release.sh`, `openspec validate --all --strict`,
strict MkDocs and all required checks on the promotion head. Merge only the reviewed, conflict-free result after
green PR checks; repeat exact-source acceptance on the final main commit and
record any head/merge tree equivalence. Require successful **CI, Containers,
Documentation, Security and OpenSSF Scorecard** runs for that main SHA.
Missing dispatches are handled by the existing release procedure while the
reviewed SHA remains the main tip. A later source change invalidates this
checkpoint.

Run the existing no-publish Ubuntu preflight for that exact reviewed main SHA:

```bash
gh workflow run release-preflight.yml \
  --ref main \
  --field commit=<reviewed-stable-main-sha>
```

The preflight must pass the full release gate and derive `SOURCE_DATE_EPOCH`
from that commit. Retain the run URL, environment, actual pass/skip counts,
wheel, sdist and `ARTIFACT_SHA256`. Obtain fresh independent technical source
and artifact acceptance for the stable composition, including the permitted
promotion diff and the actual new distributions. Record actual reviewer
identity/scope; technical AI review does not satisfy a human-review task.

Exit: exact stable main SHA/tree, final independent review, five green workflow
URLs and fresh Ubuntu wheel/sdist hashes. Do not copy RC2 hashes: the stable
version and commit epoch produce different artifacts.

## 3. Sign acceptance and publish after the release decision

Use the existing schema-version-1 signed annotated-tag manifest. Bind release,
the eighteen required findings, scoped approvals and artifact names/hashes to
the exact stable main SHA. The manifest has exactly four named gate entries:
CI, Containers, Documentation and Security. Record the fifth Scorecard run in
release evidence; do not add an unsupported manifest field. Every decision and
gate needs its actual HTTPS evidence and source identity.

After exact-source/artifact acceptance and the explicit stable release decision,
set `RELEASE_ACCEPTED_COMMIT` to the verified stable main SHA and create signed
immutable `v1.8.2` there. Never move or replace RC tags or the stable tag. The
tag build must reproduce the Ubuntu wheel/sdist digests before attestation or
publication. Require successful Release, PyPI and container publication runs;
record the actual package hashes, attestations, SBOM/provenance and image
digests for both supported architectures. A failed gate is investigated with
its real output; a workflow/dependency correction requires candidate review.

Exit: public GitHub/PyPI distributions match accepted hashes, accepted images
and signatures/attestations are available, and the stable release is public.
Run the public verifier with **artifacts** scope before advancing the stable
documentation catalog. Retain its successful run URL and observed job results.

## 4. Publish and verify stable documentation separately

Only after stable artifact verification, prepare a reviewed documentation
revision with stable 1.8.2 status/evidence, EN/RU entry points and active install
references. Add its exact package commit and actual successful artifacts
verification run to the stable-only `docs/releases.json`; preserve 1.8.1 and
all historical entries. Keep the candidate's immutable evidence and edition.

Publish using the existing Pages/mike process. Bind the documentation revision
separately from the package SHA; promote the stable alias and compatibility roots to 1.8.2
only at this stage. Verify selected-edition EN/RU entry points, metadata and
all four downloadable export hashes against the retained native Git manifest.
Check retained historical mike editions, the stable alias and compatibility roots;
preserve the actual preceding `next` state. This process does not set a separate
default alias or run `mike set-default`.
Require Pages public verification followed by its separate successful mike-state
retention job; recover the matching retained artifact before another publication
if retention fails. Then run the full public-release verifier and record its actual documentation
entry/version/quickstart checks. A successful Pages/root job or full verifier
alone does not establish all metadata/export hashes or every retained edition.

Exit: verified stable alias/compatibility roots and EN/RU edition, four matching exports,
retained history, full-scope public verification and published stable evidence
with separate package/documentation identities. Close release tasks only after
these observations; archive any promotion proposal through normal reconciliation.

## Retained limits and completion record

Keep the five [active proposals](roadmap-2027-openspec-inventory-current.json)
open until their own evidence exists. A human security audit, actual participant
ETL pilot, historical external configuration/provenance, competitor comparison,
new capacity measurements and private PyPI administration inspection are not
created by stable promotion. Track them without labelling the product audited
or fabricating acceptance. Any reproduced release-blocking defect still stops
the release regardless of which proposal records it.

The final release record must contain the reviewed promotion diff and decision,
exact main/tag/tree identities, source and artifact reviews, five main gate
URLs, Ubuntu preflight/digests, signed manifest, publication runs and separate
artifacts/full/documentation verification. Package source/artifact acceptance,
publication, artifacts verification and the first C1 documentation checkpoint
are complete and recorded with exact identities in the
[stable evidence](../release-evidence-1.8.2.md). Each later evidence revision
has its own generated identity and needs its own applicable Pages, retention,
public-byte and full-release checks; C1 proofs do not accept later bytes.
