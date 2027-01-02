# Release Process

Use this process before merging release candidates or creating tags.

The [project-feedback handoff](development/project-feedback-review.md) preserves
the preparation context. [1.8.2rc2 acceptance](release-evidence-1.8.2rc2.md)
records the actual signed release, exact-source gates and public artifacts.

## 1.9.0 Stable Preparation

The owner authorized local version/documentation-only stable `1.9.0`
preparation and a separate release PR from accepted RC3 on 2027-01-02.
See the [current plan](development/stable-release-1.9.0-plan.md),
[unpublished status](1.9.0-release-status.md) and
[acceptance checklist](release-evidence-1.9.0.md). Fresh exact-source/artifact
review, applicable gates and a separate owner publication decision remain
required. No tag, Release, PyPI or images are authorized here; stable catalog,
root/default and public installation pins stay on verified 1.8.2.

## 1.9.0rc3 Published Candidate

The owner separately authorized signed acceptance and candidate publication of
[1.9.0rc3](1.9.0rc3-release-status.md) from exact package source
`2059d8a58045b148a0f4d2fc82295ffc83e44974`, tree
`77f441cb85dc45f6951f58443f0cb7c580b1d63a`. The signed annotated tag,
GitHub Release, PyPI distributions and three signed GHCR images are published.
[Public artifact verification](release-evidence-1.9.0rc3.md#public-artifact-verification)
passed. Factual documentation has a separate revision and verification;
stable catalog, root/default and normal installation pins stay on 1.8.2.

The candidate corrects `BLOCKED_STABLE-DOC-GUARD-1`: release validation now
accepts consistently labelled unpublished numeric-stable preparation while
retaining verified stable guidance. #868 adds the branch and regressions;
#869 closes equivalent exact pins. Runtime changes only the version;
dependencies, workflows, schemas, fixtures and transformation activation are
retained. [Release notes](release-notes-1.9.0rc3.md) describe scope and migration.

The [evidence](release-evidence-1.9.0rc3.md) binds complete exact-source review,
five main workflows, strict documentation/OpenSpec, full gates, actual Ubuntu
distributions and 22 installed-artifact profiles to their own identities. It
retains the original local worker-cleanup failure with undetermined cause and
the single independently admitted unchanged successful retry. RC2/head receipts
remain historical and are not relabelled as final-main qualification.

The immutable tagged preparation and its no-publication authority remain
historical; the later decision authorizes RC3 only. The
[stable plan](development/stable-release-1.9.0-plan.md) remains future work:
this candidate publication does not select or publish stable 1.9.0, complete
open numerical/external programs, approve a dataset or activate a new extension.

## 1.9.0rc2 Published Candidate

The owner authorized signed acceptance and publication of
[1.9.0rc2](1.9.0rc2-release-status.md) on 2026-12-31 from exact package source
`7cc406b3481a0d0dc915b5b1aecd23410db7321d`, tree
`8b5edeeffaa7d5738f45f42cf4ba6798c46f06de`. Its signed annotated tag,
GitHub Release, PyPI distributions and three signed GHCR images are published.
[Public artifact verification](release-evidence-1.9.0rc2.md#public-artifact-verification)
passed; later factual documentation has a separate revision and verification.
Stable catalog, pins and default remain on 1.8.2.

The accepted composition includes #845 and its #838–#840 refactoring stack,
the three #844 test repairs, the documentation workflow classification guard
and release metadata. Runtime/test changes required a new candidate and fresh
complete-source review, five main workflows, local full release gates, Ubuntu
preflight and actual installed-artifact acceptance. The
[release notes](release-notes-1.9.0rc2.md) describe scope and retained migration;
the [evidence](release-evidence-1.9.0rc2.md) binds actual results, distributions
and public verification to the exact source.

The immutable tagged preparation and earlier no-publication qualification remain
historical. RC1 receipts and earlier RC2 `b80c9a6` receipts, which excluded #845,
were not reused as final-main qualification. This publication does not promote
stable 1.9.0, close external/program debt, approve a dataset or activate a new
transformation extension.

The [post-publication RC2 OpenSpec recheck](development/1.9.0rc2-openspec-reconciliation.md)
confirms four existing archives and retains six active proposals. The current
[stable 1.9.0 plan](development/stable-release-1.9.0-plan.md) promotes the accepted
RC2 composition only through the permitted version/documentation categories,
with fresh exact-stable review, gates and artifacts. Preparing that plan does
not authorize stable publication or close the refactoring program.

## 1.9.0rc1 Published Candidate

The owner authorized signed acceptance and publication of candidate
[1.9.0rc1](1.9.0rc1-release-status.md) from exact source
`21e4b9c80f3ee7c5a439bc27222326569c457879`. Its signed tag, GitHub Release, PyPI and three signed GHCR images are published.
[Public artifact acceptance](release-evidence-1.9.0rc1.md#public-artifact-verification)
passed; subsequent documentation revisions have their own acceptance.
Stable 1.8.2 remains the recommended installation.

The [release notes](release-notes-1.9.0rc1.md) classify the changes since stable
1.8.2. The [release evidence](release-evidence-1.9.0rc1.md) records the exact
source, signed acceptance, gates, Ubuntu preflight and publication results.
Historical preparation and release evidence retain their own source identities;
their results cannot be reused as final 1.9.0rc1 qualification.

The historical [RC1 OpenSpec recheck](development/1.9.0rc1-openspec-reconciliation.md)
confirmed four existing archives and five evidence-dependent proposals at that
checkpoint. The current stable plan uses the later accepted RC2 composition
described above; RC1 receipts retain their own source identities.

## 1.8.2 Stable Publication

Stable [1.8.2](1.8.2-release-status.md) is published from the accepted RC2
runtime through the permitted version and documentation changes. Fresh exact-main
review/gates, Ubuntu acceptance, signed publication and
[public artifact verification](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51802205606)
passed. The [release evidence](release-evidence-1.8.2.md) retains their exact
identities and scopes separately from candidate history.
The first stable documentation checkpoint passed Pages publication, native
retention, independent EN/RU/same-build export checks and full verification at
C1 revision `e6269d2370385525aa1d23bf64271b4e93e67e9c`; see the
[exact evidence](release-evidence-1.8.2.md). Later documentation revisions have
their own metadata and publication checks under the
[plan](development/stable-release-1.8.2-plan.md).

## 1.8.2rc2 Candidate

Candidate [1.8.2rc2](1.8.2rc2-release-status.md) is published with publicly
verified artifacts. It packages the full post-RC1 main delta, including merged
fixes, refactoring, the fictional banking rehearsal and the value-free parser
diagnostic correction found during final source review. Exact-main technical
source/artifact review, five main gates, Ubuntu preflight and signed acceptance
are recorded in its [release evidence](release-evidence-1.8.2rc2.md).

Post-publication EN/RU guides and four download formats passed independent
candidate verification; the release evidence records its proof and the separate
Pages/full-release verification scopes. Stable 1.8.1 remains recommended.
Historical evidence retains its own source and artifacts; publication does not
authorize a dataset, preservation consent or new transformation activation.

The [stable 1.8.2 plan](development/stable-release-1.8.2-plan.md) records the
permitted promotion diff, fresh exact-source/artifact gates and separate stable
documentation publication. It prepares no tag or stable publication.

## 1.8.2rc1 Feedback Candidate

Candidate [1.8.2rc1](1.8.2rc1-release-status.md) is published and publicly verified.
It packages the fictional three-table onboarding/SQLite example and shared
Bookworm glibc/util-linux security corrections. Exact-main independent technical
AI source/artifact review, all four gates, Ubuntu hashes, signed acceptance and
13/13 public artifacts-scope jobs passed. Stable 1.8.1 remains recommended.
See [release evidence](release-evidence-1.8.2rc1.md) for source and artifact
identities, observable external-control limits and remaining human audit/pilot
gaps. Publication is not dataset authorization or changed activation authority.

## Versioned Documentation

Follow [Publishing Documentation](development/documentation.md) for mike version
management, the verified stable catalog, offline exports and deployed identity
checks. Advance the stable documentation pointer only after the package's public
verification succeeds. Documentation revisions are separate from package source;
historical evidence is retained unchanged; later guide corrections carry their
own documentation revision.

## 1.8.1 Corrective Release

The owner requested 1.8.1 for container PAM/zstd/zlib security fixes and EN/RU
documentation corrections. Because the shared container runtime changes,
the [1.8.1rc1 candidate](release-evidence-1.8.1rc1.md) completed public
acceptance before stable promotion. Stable 1.8.1 changes only version and
release documentation; compare every hunk with signed `v1.8.1rc1`.
See [stable status](1.8.1-release-status.md) and
[stable evidence](release-evidence-1.8.1.md).
Both phases require fresh exact-main CI, Containers, Documentation and Security
gates, independent technical AI review, Ubuntu preflight hashes, signed
acceptance and public package/image verification. Retain stable documentation
1.8.0 until the stable artifacts pass public verification.
No dependency, generation, privacy, SQL or transformation activation change is
included, and publication is not dataset authorization.

## 1.8.0 Stable Promotion

Stable [1.8.0](1.8.0-release-status.md) promotes the runtime of the
[publicly verified 1.8.0rc1 candidate](release-evidence-1.8.0rc1.md).
Compare every hunk with signed `v1.8.0rc1`: only version/classifier metadata,
the root lockfile version, release documentation and version-only validation
assertions may change. Retain the accepted runtime, dependencies, build,
packaging, security boundaries and test scenarios unchanged.

The exact stable-source gates, independent reviews, Ubuntu artifact hashes,
installed-artifact acceptance, signed manifest and public verification are
recorded in [stable release evidence](release-evidence-1.8.0.md). Candidate
evidence retains its original identity and does not qualify the stable artifacts.
The documentation revision and full-scope verification are tracked separately.
Publication does not grant dataset approval or new transformation activation;
the separate human-review task remains open.

## 1.8.0rc1 Profiling And Generation Candidate

Candidate [1.8.0rc1](1.8.0rc1-release-status.md) packages shared profiling/privacy,
optional exact distinct counting, opt-in tiled/streaming CSV and validation/
calculation changes. Its exact-source gates, installed fictional acceptance and
public package/image verification are recorded in
[release evidence](release-evidence-1.8.0rc1.md). At that candidate checkpoint,
stable 1.7.1 remained recommended. Prior port and benchmark evidence keeps its
original source identity. Candidate guidance belongs at `versions/1.8.0rc1/`;
its publication did not advance the stable catalog or default. Stable promotion
requires the separate authorization and gates described above.

## 1.7.1 Corrective Release

Qualify the CLI and MCP corrections from PR #714 in
[1.7.1rc1](1.7.1rc1-release-status.md) before promoting the accepted runtime
to stable 1.7.1. Both versions require fresh exact-main gates, independent
review, Ubuntu artifact hashes, a signed manifest, and public verification.

## 1.7.0 Stable Promotion

Promote the [publicly verified 1.7.0rc4 candidate](release-evidence-1.7.0rc4.md).
Compare every hunk with the signed candidate tag; see [status](1.7.0-release-status.md).

## 1.7.0rc4 Candidate

See [candidate status](1.7.0rc4-release-status.md) for scope and gates.
Publish candidate documentation at `versions/1.7.0rc4/` after verification.
The manual client exception for rc3 does not carry over.

## 1.7.0rc3 Python 3.15 And Relational Candidate

The owner authorized the next RC on 2026-11-08 after Python 3.15 support
merged. Select `1.7.0rc3`, including the already merged bounded relational
engine and dependency/security workflow corrections since rc2. Fresh exact-main
CI, Containers, Documentation and Security, independent technical AI review,
Ubuntu artifact preflight, signed acceptance and public verification remain
mandatory. For this RC only, the owner explicitly waived the fictional manual
client acceptance required by `scalable-relational-generation`; it was not
executed or passed. See [the recorded exception](release-evidence-1.7.0rc3.md#explicit-manual-client-exception). Candidate documentation
belongs at `versions/1.7.0rc3/`; stable 1.6.0 remains the default.
See [candidate status](1.7.0rc3-release-status.md) and
[source-bound evidence](release-evidence-1.7.0rc3.md). GitHub, PyPI and all three
signed container targets are published; all 12 public acceptance jobs passed.

## 1.7.0rc2 Capacity And Performance Candidate

The owner authorized `1.7.0rc2` on 2026-11-08 after implementation of
`dataset-scale-estimation-performance`. Follow the same exact-source gates,
independent technical AI review, Ubuntu preflight, signed acceptance and public
verification described below. Candidate documentation belongs at
`versions/1.7.0rc2/`; stable 1.6.0 remains the default. See
[candidate status](1.7.0rc2-release-status.md). Publication and all 12 public
acceptance jobs passed; see [published evidence](release-evidence-1.7.0rc2.md).

## 1.7.0rc1 Feedback Candidate

The owner requested `1.7.0rc1` on 2026-10-25. It packages the post-1.6.0
feedback changes recorded in the changelog: reviewed CSV numeric declarations,
metadata-only relationship discovery, unequal entity sizes, bounded statistics,
conditional formulas/EAV modeling and controlled synthetic relational scenarios.
Existing transformation activation and local approval boundaries remain unchanged.
Historical Trino application settings and external profile provenance remain
unconfirmed; they are not claimed fixed by this release.

Use fresh exact-main checks, independent technical AI review, Ubuntu artifact
preflight hashes, signed acceptance and public package/container verification.
Release authorization does not issue dataset approval or activate source-row EAV
transformation. Publish candidate guidance at `versions/1.7.0rc1/` and retain
stable 1.6.0 at the root and `versions/stable/`. Public RC verification uses the
candidate documentation URL. See [candidate status](1.7.0rc1-release-status.md).

The candidate is published and passed all 12 public acceptance jobs.
See [1.7.0rc1 published evidence](release-evidence-1.7.0rc1.md).

## Preflight

1. Review `openspec/project.md` and the affected capability specs.
2. Confirm the change belongs in the MVP or has an OpenSpec proposal under
   `openspec/changes/`.
3. Update README examples, user-facing docs, and `CHANGELOG.md` for visible
   behavior changes. Follow the [changelog policy](changelog-policy.md); do not
   turn release notes into an internal engineering log.
4. Regenerate `schemas/dataset_spec.schema.json` when `DatasetSpec` changes:

```bash
python3 scripts/export_dataset_schema.py
```

## Checks

Run the executable release gate:

```bash
scripts/check_release.sh
```

The gate runs direct Python privacy checks plus direct PostgreSQL and Trino
service-boundary tests before the full coverage suite, so transport-level tests
cannot mask a bypass in the underlying application API.

The script runs linting, strict type checks for the full production package,
compilation, coverage tests, DatasetSpec schema freshness, and the README
quickstart smoke flow. The smoke flow verifies the generated manifest reports
`synthetic: true`, `source_rows_copied: false`, a valid validation report, the
expected seed, and expected row counts.

### Pre-RC Coverage Evidence

The unit, property, and contract suite passed locally on 2026-08-01 against
`origin/main` commit `3862753` with:

```bash
uv run --no-sync pytest \
  --cov=test_data_agent \
  --cov-report=term-missing \
  --cov-fail-under=85
```

Result: 518 passed, 2 live-Trino integration tests skipped, and 87.94% total
coverage. This establishes the configured pre-RC coverage gate; it does not
replace the required rerun against the exact release-candidate commit or the
published artifact checks.

CI and tagged releases also build the wheel and install it in an isolated
environment. That smoke check verifies package version metadata, the PEP 561
`py.typed` marker, console entry points, and `test-data-agent doctor
--skip-smoke` before release attestations are created.
The compressed project wheel has a 512 KiB regression ceiling; optional
dependency-count budgets are checked separately.

For a candidate containing GigaChat, the release matrix additionally requires
isolated base, `gigachat`, and `all` wheel checks on Python 3.11 through 3.15,
`doctor --require-extra gigachat`, dependency/license verification, and the
fake-SDK provider suite with no credentials or network access. A live provider
call is optional manual evidence and must use only the fictional fixture.

## RC6 To Stable Promotion

### Current 1.6.0 promotion

The owner authorized stable `1.6.0` on 2026-10-16, selecting publicly verified
`v1.6.0rc5`, commit `890925afdff68e97cafe38a28605d2874c9dad79`, as the accepted
runtime. Documentation consistency fixes at main
`304e75d7f998fae6c8d58595a432880ac9da1531` may accompany its version-only
promotion. Apply the permitted-hunk policy below directly against `v1.6.0rc5`.
This authorization supersedes earlier pending-authorization status; all fresh
stable gates, independent exact-main review, artifact hashes and signed
acceptance remain required. See [stable status](1.6.0-release-status.md).

RC5 human and automated evidence retains its original source/artifact identity.
For this requested full stable release, complete the outstanding fictional
transformation/session campaign, binding its installed-artifact results and
genuine local-terminal human steps before declaring the combined work accepted.
It remains open while those results are missing; version promotion cannot close
it, manufacture human preservation consent or broaden runtime activation. This
does not reopen completed historical RC5 gates. Any behavior correction first
needs a newly accepted RC.

Stable `1.6.0` completed this process at exact main
`258c035c22408becf17ab090635710a50dda8ccc`; see the
[stable release evidence](release-evidence-1.6.0.md) for hashes, independent
review, genuine local-terminal fictional acceptance and successful public
verification. Prior RC evidence remains bound to its historical source.

### Historical promotion baselines

The historical 1.0.0 RC6 baseline is the exact commit named by the annotated
`v1.0.0rc6` tag after the public-package, documentation, container,
attestation, signature, integration, invocation-hardening, and
clean-environment acceptance checks have all passed. RC5 remains historical
release evidence and is superseded for stable promotion. Record the RC6 tag
commit and acceptance evidence before opening the stable release pull request.
The accepted baseline, artifact hashes, public profile checks, and container
digests are recorded in the
[RC6 published release evidence](release-evidence-1.0.0rc6.md).
Stable `v1.0.0` was subsequently published from exact commit
`eb4ef2a5d111ef31390f0a204068369e3f934a3b`; its signed tag, artifact hashes,
image digests, and post-publish checks are recorded in the
[stable published release evidence](release-evidence-1.0.0.md).

The post-1.0 GigaChat adapter changes runtime behavior, dependencies,
packaging, public CLI selection, and an external security boundary. It must be
accepted in a new minor release candidate; it cannot be folded into a
documentation-only `1.0.0` promotion. Version selection, tagging, and
publication remain separate explicit release work. Candidate `v1.1.0rc1` was
published from exact commit `5f95ccfd3774a6d16a4a5c77d1460a8cebf5eca1`;
its signed tag, artifact hashes, image digests, and post-publish checks are
recorded in the
[1.1.0rc1 published release evidence](release-evidence-1.1.0rc1.md).

The subsequent CLI automation and artifact-integrity work changes runtime
behavior, adds the public `completion` command and core success JSON contract,
and extends documented process codes. It therefore requires `1.1.0rc2` before
stable `1.1.0`. The implementation PR may prepare tests, OpenSpec, changelog,
and acceptance steps, but it must not create the tag or publish artifacts.
Exact-commit RC2 acceptance must repeat the core/doctor JSON, malformed-input,
missing-extra entrypoint, Ctrl+C cleanup, suffix/overwrite rollback,
80-column help, four-shell completion, full package, and isolated-wheel gates.
Candidate `v1.1.0rc2` targets accepted commit
`9ff776b8fc59ed8037f7dc5aa23d124a61eb6a90`. Its signed multi-platform
container images were published, but Python publication failed closed before a
GitHub Release or PyPI upload because a macOS-derived sdist digest did not
match the Linux release build. The protected tag remains immutable. Stable
`1.1.0` therefore promotes the same accepted runtime through a version- and
documentation-only diff with Linux-derived artifact digests. Exact outcomes
and published container digests are recorded in the
[1.1.0rc2 partial release evidence](release-evidence-1.1.0rc2.md).

Stable `v1.1.0` was subsequently published from exact commit
`a536629c209878754c4250ef21a47f69e4c01cae`. Its signed tag, independent
exact-commit approval, package hashes, signed image digests, and successful
post-publish checks are recorded in the
[1.1.0 published release evidence](release-evidence-1.1.0.md).

The post-1.1 portable-provenance and security-boundary changes first shipped as
`1.2.0rc1`. Its package and container publication succeeded, but post-publish
acceptance failed because the verifier did not stage the portable bundle at the
path recorded in `SHA256SUMS`. That published candidate remains immutable and
is superseded by `1.2.0rc2`, which contains only the verifier correction and
release identity changes. RC2 completed public acceptance; its immutable
results are recorded in the
[1.2.0rc2 published release evidence](release-evidence-1.2.0rc2.md). Future
candidates must still pass the complete release gate and independent approval
before tagging, then verify the downloaded portable `*.sigstore.json` bundle
against both Python distributions before acceptance.

Stable `1.2.0` promotes that accepted RC2 runtime through the permitted
version- and documentation-only diff. No application runtime, public API,
dependency, workflow, container, or security-boundary change belongs in the
promotion. The signed tag, reviewed promotion, package hashes, signed image
digests, and successful post-publish checks are recorded in the
[1.2.0 published release evidence](release-evidence-1.2.0.md).

The database-source ergonomics implemented after `1.2.0` add credential-free
JDBC-style endpoint syntax, table-qualified column wildcards, and one bounded
aggregate-only SQL query-source workflow. These change runtime behavior,
public CLI/Python contracts, and database security boundaries, so they are
assigned to `1.3.0rc1`. The candidate completed exact-commit review, the
component/JDBC/wildcard/query installed-wheel matrices for PostgreSQL and
Trino, and public artifact verification. Its immutable results are recorded in
the [1.3.0rc1 published release evidence](release-evidence-1.3.0rc1.md).

Stable `1.3.0` promotes that accepted RC1 runtime through the permitted
version- and documentation-only diff. No application runtime, public API,
dependency, workflow, container, or security-boundary change belongs in the
promotion. The signed tag, reviewed promotion, package hashes, signed image
digests, and successful post-publish checks are recorded in the
[1.3.0 published release evidence](release-evidence-1.3.0.md).

Patch candidate `1.3.1rc1` packaged the post-`1.3.0` documentation and package
discovery cleanup together with audited build-tool and pinned workflow-action
maintenance. Its release failed closed before GitHub Release or PyPI
publication because artifact digests generated on macOS differed from the
Ubuntu release build; container publication was canceled before push. The
immutable failed tag is superseded by `1.3.1rc2`, which adds a no-publish Ubuntu
artifact preflight and otherwise retains the same application runtime, public
APIs, dependencies, and security boundaries. RC2 completed exact-commit gates,
independent review, GitHub and PyPI publication, multi-platform signed container
publication, and public-artifact verification. Its immutable results are
recorded in the
[1.3.1rc2 published release evidence](release-evidence-1.3.1rc2.md).

Stable `1.3.1` promotes that accepted RC2 tree through the permitted version-
and documentation-only diff. It introduces no application runtime, public API,
dependency, packaging, workflow, container, or security-boundary change.

Review the stable promotion directly against the accepted candidate:

```bash
git diff --name-status v1.3.1rc2 HEAD
git diff v1.3.1rc2 HEAD
```

A new release candidate is required only when a change affects runtime
behavior, public APIs, dependencies, packaging, security boundaries,
container behavior, or published artifact integrity. Documentation,
changelog, review evidence, checklist reconciliation, release notes, and
version-only promotion changes do not require a new release candidate when the
accepted runtime tree remains unchanged.

The stable promotion diff may contain only these reviewed release changes:

- `pyproject.toml`: the project version and release-status classifiers only;
  dependencies, build settings, entry points, and extras remain unchanged;
- `src/test_data_agent/version.py`: `__version__` only;
- `uv.lock`: the root `agent-paranoid-android` version only, with the resolved
  dependency graph and hashes unchanged;
- `CHANGELOG.md`: add the stable promotion entry, date, and links while
  retaining prerelease history and introducing no new behavior claim;
- release-facing version references, release evidence, roadmap status, and
  OpenSpec completion or archive metadata. These documentation files may
  describe only behavior already accepted in the selected candidate.

Release-validation assertions that only replace a hard-coded candidate
version with the active package version are generated release metadata for
this purpose. They may be normalized during promotion, but no test scenario,
fixture, runtime assertion, safety assertion, or product coverage may change.

File membership alone is not approval: every changed hunk must match one of
those categories. All other changes require a new release candidate. In
particular, any executable production, runtime or safety test, schema, fixture,
dependency, build, workflow, or container change means the candidate is not
the accepted stable source tree. Stop the promotion, make the change in a newly
numbered release candidate, and complete that candidate's acceptance before
trying stable promotion again.

Before any candidate or stable publication, the release workflow must validate
the machine-readable RC acceptance manifest. It must bind the tag to the
reviewed commit digest, require closed release-blocking findings and recorded
approval, and match the published artifact digests. A version-matching tag or
unchecked Markdown checklist is not sufficient evidence.

The manifest is the complete JSON message of the signed annotated tag. Schema
version `1` requires exact `release`, `findings`, `approvals`, `gates`, and
`artifacts` objects. Findings RC6-S1-S4 and RC6-S7-S20 must be `closed` or
explicitly `approved` with HTTPS evidence; every approval and the CI,
Containers, Documentation, and Security gate result must identify the reviewed
commit and an HTTPS evidence URL. `artifacts` contains the exact wheel and
sdist basenames with lowercase SHA-256 digests.

Before recording candidate digests, run the no-publish Ubuntu artifact
preflight for the exact reviewed commit:

```bash
gh workflow run release-preflight.yml \
  --ref main \
  --field commit=<reviewed-main-commit>
gh run download <preflight-run-id> \
  --name release-preflight-<reviewed-main-commit> \
  --dir /tmp/release-preflight
```

The preflight has read-only repository permissions, runs the full release gate,
sets `SOURCE_DATE_EPOCH` from the reviewed commit timestamp, and uploads the
wheel, source distribution, and `ARTIFACT_SHA256` as temporary workflow
artifacts. It cannot create a tag, release, attestation, package, or container.
Copy those Ubuntu-derived digests into the signed acceptance manifest. The
tag-triggered build uses the same runner, checkout depth and tags, Python, uv,
lockfile, release gate, build command, and epoch and fails before attestation or
publication if either digest is different.

Run every final release gate, including `scripts/check_release.sh` and
`mkdocs build --strict`, on the exact stable release commit. Merge only after
the required pipeline is green and conflict-free. Create the stable tag only
from the verified merge commit in `main`; tagging and post-publish checks are
separate explicit steps.

If a `main` push event does not create an expected gate run, dispatch CI,
Containers, Documentation, and Security manually with `--ref main` while the
reviewed commit is still the exact `main` tip. Manual container dispatch runs
validation only; image publication remains restricted to accepted signed
version tags. Record all four exact-commit run URLs in the acceptance manifest.

## Generation Contract Corrective Release

The generation and validation corrections in PR #490 completed public
acceptance in `1.3.2rc1` at exact commit
`5eb29ce4af94049e27c32462211725e5f896d9b6`; see
[the immutable RC1 evidence](release-evidence-1.3.2rc1.md).

Stable preparation then exposed a pre-existing randomized safety-test defect:
unquoted catalog `AS` was rejected as invalid SQL before the test's expected
allowlist rejection. Production behavior remained fail-closed. The corrected
test prefixes unquoted generated names with `outside_` and retains quoted-name
coverage and strict `AllowlistError` assertions. Explicit examples retain the
regression. Since safety-test changes are excluded from stable promotion,
`1.3.2rc2` repeated and passed the entire acceptance process before stable `1.3.2`.
No production code, dependency, schema, fixture, workflow, or container behavior
changes from RC1. The accepted RC2 commit is
`1b32c24fce2ba13916ee5e2a800de8aaa5176c8a`; its hashes, independent approval,
signed images and public checks are recorded in
[the RC2 evidence](release-evidence-1.3.2rc2.md).

Stable `1.3.2` promotes this runtime through version and documentation changes
only. Review every changed hunk against the accepted candidate:

```bash
git diff --name-status v1.3.2rc2 HEAD
git diff v1.3.2rc2 HEAD
```

Exact-main gates, independent approval, Ubuntu preflight, signed manifest and
public verification remain mandatory for stable.

Stable `1.3.2` completed these gates and public acceptance from exact commit
`28d1176867d3ba155a420a5dfae0f6944597470d`. Its signed identity, approvals,
package hashes and image digests are recorded in
[the stable release evidence](release-evidence-1.3.2.md).

## 1.4.0 Minor Version Release

The requested minor version `1.4.0` retains the publicly accepted `1.3.2`
runtime at `28d1176867d3ba155a420a5dfae0f6944597470d`, itself promoted
from accepted `1.3.2rc2`. Since only version and documentation metadata change,
the existing version-only exception applies: a new RC is not required. No new
feature, runtime behavior, API, dependency or safety-test change is included.
The [1.3.2 evidence](release-evidence-1.3.2.md) remains the runtime baseline.

Review every hunk directly against the accepted stable source:

```bash
git diff --name-status v1.3.2 HEAD
git diff v1.3.2 HEAD
```

The final `1.4.0` main commit still requires all exact-commit gates, independent
approval, Ubuntu preflight hashes, a signed acceptance manifest and successful
public-artifact verification. Prior approval is not reused for the new commit.

Stable `1.4.0` completed these requirements at exact commit
`5bcaef2cd991e63098de4d1601f8ae2a8207bd14`; see the
[1.4.0 published evidence](release-evidence-1.4.0.md) for hashes, signed images,
approval and public verification, including the successful Parquet retry.

## 1.6.0rc5 Feedback And Interface Parity Candidate

The owner requested `1.6.0rc5` after the RC4 feedback corrections, shared
source/output contract, portable business rules and MCP permission documentation.
See [the feedback disposition](rc4-external-feedback.md),
[cross-interface acceptance evidence](acceptance-evidence-1.6.0rc5.md) and
[RC5 release status](rc5-release-status.md). The `rc5-release` OpenSpec
change records the authorized release scope. Published RC3 and RC4 stay immutable.

Earlier runtime campaign results retain their actual commit and artifact
identities; they do not constitute exact-RC5 release gates. Fresh local gates,
independent AI review, all four main workflows and Ubuntu no-publish hash checks
have since completed for frozen main
`890925afdff68e97cafe38a28605d2874c9dad79`; the
[candidate checkpoint](acceptance-evidence-1.6.0rc5.md#exact-rc5-candidate-checkpoint)
records their identities and limits. A later documentation commit does not
inherit these results as its own exact-commit execution evidence.

Actual Codex full-current-specification human acceptance passed for that frozen
main. Fresh inspection, full-file display and new specific human consent preceded
generation; validation, completed-plan inspection and a separate artifact audit
passed. The [manual acceptance record](acceptance-evidence-1.6.0rc5.md#actual-codex-and-human-specification-acceptance)
preserves the exact specification hashes and the limits: separate trust/tool UI
prompts and normal interactive exit/disconnect were not captured.

For a client interrupted after planning,
[resume the existing synthetic plan](how-to/mcp.md#resume-an-existing-synthetic-plan)
with the same connection and tool policy. Resume preflight, an early consent
phrase or a finished assistant turn does not replace current-file review and
new consent. Signed-tag publication workflows have passed for GitHub, PyPI and
all three container targets; [publication evidence](release-evidence-1.6.0rc5.md)
records the source binding and distribution hashes. Public-artifact verification
passed on its first attempt with all 12 jobs: Python-package/documentation, all
seven installation profiles and all three container targets. RC5 publication and
release-specific public acceptance are complete.
Permission to publish a release does not approve a dataset or issue local
preservation authority. At that RC5 checkpoint the separate transformation/session
campaign remained open; its later stable completion is recorded in
[1.6.0 evidence](release-evidence-1.6.0.md) with the original source and coverage limits.

## 1.6.0rc4 Generation Modes Candidate

The user requested RC4 after implementing full folder overwrite, edge and
load_test behavior. See [generation modes and replacement](reference/generation-modes.md)
and the `generation-modes-and-folder-overwrite` OpenSpec change. RC3 remains
immutable. RC4 requires fresh exact-commit independent review, all four main
gates, Ubuntu artifact preflight, signed acceptance and public verification.
RC4 completed publication and public acceptance at exact main
`e62a28b75b710afa541aa15b12b5c6fe1f1ecaac`; see the
[RC4 published evidence](release-evidence-1.6.0rc4.md).

## 1.6.0rc3 Feedback Candidate

The user requested RC3 to address the external RC1 feedback. Build on published
RC2 and preserve its transformation safety amendment. See
[feedback corrections and migration](rc3-feedback.md). RC3 requires fresh
exact-commit independent review, all four gates, Ubuntu preflight digests,
signed acceptance manifest and post-publication verification. RC3 completed publication and public acceptance at exact main
`450f6319cbad4b39c54e42b1fcb56529ca0de214`; see the
[RC3 published evidence](release-evidence-1.6.0rc3.md). No live database
acceptance is claimed.

## Version And Tag

### 1.6.0rc2 MCP Workflow Candidate

The `mcp-client-workflow-1-6-rc2` OpenSpec change targets the explicitly
requested `1.6.0rc2`. It improves local MCP connection, tool guidance,
fingerprint review and recovery, and corrects unexpected MCP 1 runtime-error
reflection found during real-client interruption testing. Stable `1.6.0` is
not authorized. This change does not expand source-preserving execution.

The baseline `1.6.0rc1` completed public acceptance at exact commit
`68a20cf333b6d1bdbb02d36e64fb62ef929b2173`; see
[RC1 evidence](release-evidence-1.6.0rc1.md). Preserve its reviewed policy and
security boundaries. RC2 requires fresh exact-commit gates, independent review,
Ubuntu preflight hashes, signed acceptance manifest and public verification.
Automated SDK approval of fictional fixtures is not manual human acceptance.
Record the actual client/version, final candidate SHA, human specification
review and resulting artifact checks before declaring manual client acceptance.
Do not tag or publish while those candidate requirements remain open.

RC2 publication completed at exact main `21f4a04ed4acd7c33caac9fda8c6c03b7f0501d1`.
See [RC2 published evidence](release-evidence-1.6.0rc2.md) for acceptance,
artifact hashes and public verification status.

### 1.5.0 Stable Promotion

Stable `1.5.0` promotes candidate `1.5.0rc1` at
`f303a3ad054ebf2fd1dba666e7fb9294132f13d3`. The runtime includes the
numeric-identifier privacy and short-string diversity corrections identified
by independent AI review before candidate publication. No further runtime,
dependency, workflow, container, schema or safety-test changes are included.
Compare the complete promotion diff with `git diff v1.5.0rc1 HEAD`.
Public RC acceptance, renewed independent exact-main approval, all four gates,
Ubuntu hashes and signed-tag verification remain required before publication.
The RC completed public acceptance; hashes, signed images and successful checks
are recorded in the [candidate evidence](release-evidence-1.5.0rc1.md).

Stable `1.5.0` completed publication and public acceptance at exact commit
`dee79d4980934cf444a1f5d57ed05ec21d41ea2b`. Signed identity, independent
approval, package hashes, image digests and the successful public-index retry
are recorded in the [stable release evidence](release-evidence-1.5.0.md).

### 1.5.0 Candidate

`1.5.0rc1` includes CSV generation corrections, OpenAI 3 compatibility,
MCP 2 compatibility with a corrected 1.28.1 minimum, and runtime container
hardening. These are runtime and dependency changes, not a version-only
promotion. During candidate acceptance the quickstart pin targeted this
candidate and `1.4.0` remained the recommended stable release. Public candidate
acceptance is now complete; the stable promotion updates the pin to `1.5.0`.
Independent AI-assisted exact-commit review follows the explicitly labelled
process recorded for 1.4.0; it must not be presented as human approval.
Run all exact-commit gates and Ubuntu artifact preflight before the signed tag.
Promote to `1.5.0` only after public package and container acceptance, with
version/documentation changes only and renewed exact-commit approval.

1. Bump `pyproject.toml` and `src/test_data_agent/version.py` together.
2. Review every `Unreleased` entry using the
   [changelog policy](changelog-policy.md), then move the classified categories
   to the new version.
3. Commit the release preparation.
4. Tag the commit after `scripts/check_release.sh` passes.

Merging a release pull request does not publish a package. After the full
security review and independent approval, set the repository variable
`RELEASE_ACCEPTED_COMMIT` to that exact immutable commit. Publication starts
only after a matching tag signed by a key in `.github/release-signers` is
pushed:

```bash
git tag -s vX.Y.Z -F /path/to/acceptance-manifest.json <verified-main-commit>
git push origin vX.Y.Z
```

Release, container, and PyPI workflows fail before building or publishing when
the tag is unsigned, its signer is not allowed, or its target and checked-out
source differ from `RELEASE_ACCEPTED_COMMIT`. They also fail when the signed
manifest is missing, stale, incomplete, or disagrees with the built wheel and
sdist. The tag triggers
`.github/workflows/release.yml`, which creates the GitHub Release and then
dispatches the dedicated PyPI Trusted Publishing workflow. It also triggers
`.github/workflows/containers.yml`, which independently validates and publishes
the three GHCR images.

Keep compatibility changes explicit. Breaking `DatasetSpec`, CLI, artifact, or
Python API changes require a migration guide and a versioned changelog entry.

## Container Publication

Container images are never pushed from pull requests or ordinary branch
builds. A matching version tag publishes separate CLI, generator MCP, and Trino
MCP images for `linux/amd64` and `linux/arm64`.

The workflow attaches BuildKit SBOM and maximal provenance attestations,
creates a GitHub provenance attestation for each manifest digest, and signs the
same digest with keyless Cosign using GitHub OIDC. It does not use a registry
password or signing key. After the first publication, confirm all three GHCR
packages are public and linked to this repository.

For Python distributions, `release.yml` also exports the signed GitHub build
attestation as one `agent-paranoid-android-<version>.sigstore.json` release
asset covering the wheel and source distribution. Before the GitHub Release is
created, both files are verified against that local bundle, the release tag,
and the exact `release.yml` signer identity. The bundle is included in
`SHA256SUMS`; the GitHub attestation API record remains available as a second
verification path.

## Post-Publish Verification

After a GitHub Release, PyPI version, documentation site, and all three GHCR
images are public, run the `Verify Published Release` workflow with the exact
release tag. The workflow checks out the immutable annotated tag and records
its commit, then:

- verifies GitHub Release checksums and tag-bound attestations, including the
  downloaded portable Sigstore bundle without relying on the attestation API;
- compares the public PyPI hashes with the GitHub Release distributions;
- installs the hash-pinned wheel from public PyPI and runs `doctor` plus the
  bundled synthetic demo;
- uses only that installed wheel's synthetic fixture to run agent planning,
  metadata-only review, exact-fingerprint approval, validation, and signed
  audit-log verification;
- confirms the public documentation names the same package version; and
- resolves each GHCR tag to an immutable multi-platform digest, verifies its
  SBOM, GitHub provenance attestation, and keyless Cosign signature, then pulls
  and runs the published image under the hardened health-check settings.

Keep the successful workflow run URL and emitted image digests in the release
evidence. This is a post-publish gate and never creates or mutates a release.

Users can verify either distribution from the downloaded release assets:

```bash
gh attestation verify agent_paranoid_android-<version>-py3-none-any.whl \
  --bundle agent-paranoid-android-<version>.sigstore.json \
  --repo wa-pis/agent-paranoid-android \
  --signer-workflow wa-pis/agent-paranoid-android/.github/workflows/release.yml \
  --source-ref refs/tags/v<version> \
  --deny-self-hosted-runners
```

## PyPI Trusted Publishing

After creating a GitHub Release, `.github/workflows/release.yml` explicitly
invokes `.github/workflows/publish-pypi.yml`. The called workflow downloads the
release wheel and sdist, validates their embedded distribution name and
version, verifies that both were attested by `release.yml` for the selected tag,
and publishes with short-lived GitHub OIDC credentials. The public-index smoke
test installs runtime dependencies from the hash-locked `uv.lock` export and
installs the exact PyPI wheel by its verified SHA-256 digest. The workflow does
not use a PyPI API token and does not build or execute repository code in the
OIDC-enabled publish job.

Configure the pending or project Trusted Publisher with these exact values:

- PyPI project: `agent-paranoid-android`
- GitHub owner: `wa-pis`
- GitHub repository: `agent-paranoid-android`
- Workflow filename: `publish-pypi.yml`
- Environment: `pypi`

The manual dispatch input exists only for recovering a published GitHub
Release that predates the workflow. Duplicate PyPI versions fail loudly;
`skip-existing` is intentionally disabled.

## Public Release Readiness

Before making the repository public or announcing a public release, complete
the [Public Release Checklist](public_release_checklist.md). In particular:

1. Confirm `LICENSE`, `SECURITY.md`, `CONTRIBUTING.md`, issue templates, pull
   request template, and Dependabot configuration are present.
2. Confirm author and committer emails are public-safe.
3. Run a secret scan over the working tree and reachable Git history.
4. Build and smoke-test the installed wheel:

```bash
uv build --no-build-isolation
uv run --isolated --no-project --with ./dist/*.whl \
  python scripts/check_installed_package.py
uv run --isolated --no-project --with ./dist/*.whl \
  test-data-agent doctor --skip-smoke
```

5. Enable GitHub security settings after publication: secret scanning,
   Dependabot alerts, Dependabot security updates, private vulnerability
   reporting, required CI and dependency-review checks, and active branch/tag
   rulesets.
6. Confirm the `pypi` GitHub environment and matching PyPI Trusted Publisher
   use the exact workflow identity documented above.
