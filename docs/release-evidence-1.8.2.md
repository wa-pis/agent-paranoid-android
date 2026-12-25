# 1.8.2 release evidence

Stable 1.8.2 is published on
[GitHub](https://github.com/wa-pis/agent-paranoid-android/releases/tag/v1.8.2)
and [PyPI](https://pypi.org/project/agent-paranoid-android/1.8.2/), with three
signed multi-platform GHCR images. Public artifacts verification passed.
**This documentation revision's publication and acceptance remain pending**;
package acceptance and documentation acceptance have separate identities.

## Accepted source and signed identity

| Identity | Value |
| --- | --- |
| Signed tag | `v1.8.2` |
| Tag object | `9d186e285ea093866aa92f6d33f85b2ffb709199` |
| Accepted package source | `8b3c5b8dfbf9ce3267d7b762fd31943dc865f694` |
| Accepted tree | `444c4bcc07fdad2c1fe7ff806ab98b56f83e2e49` |
| Reviewed preparation head | `d0c521556bdaef0474a5a153a2a9a1608b60d8b6` |
| Commit-derived `SOURCE_DATE_EPOCH` | `1798207190` |

The final main tree equals the independently reviewed preparation tree.
[PR #810](https://github.com/wa-pis/agent-paranoid-android/pull/810) records the
independent technical AI source, promotion-scope, documentation and actual-Ubuntu
artifact/control reviews. This is technical AI review, not human security-audit
acceptance. The signed schema-1 manifest binds the exact source, four gate
entries, actual stable distribution hashes and eighteen scoped finding
dispositions: RC6-S1–S4/S7–S19 closed within technical source/distribution/
regression scope, and S20 approved within its observable-control limits below.

This version and release-documentation promotion retains the accepted
[1.8.2rc2 runtime](release-evidence-1.8.2rc2.md). The three-name active OpenSpec
inventory adjustment is independently classified as archive metadata; the
additional stable-version literal is release metadata. No test algorithm,
runtime/safety assertion, dependency, build, workflow, schema or activation
change is included. Preparation-base `f58278267c2d55d7a4e6cc0c78e0ba474b0237fa`
and PR #809 head `c1425634d5b773631e1afe5c04c3b232f62299e6` retain their
historical roles; neither is the stable package source.

## Exact-source gates and Ubuntu acceptance

All five workflows passed on the accepted main SHA:
[CI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51796178251),
[Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51796178236),
[Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51796178217),
[Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51796178211)
and [OpenSSF Scorecard](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51796178299).
The signed manifest has four gate keys; Scorecard is separate evidence.
CI's stable CPython 3.11–3.15 suites and wheel-profile matrix have their own
scope, distinct from the actual Ubuntu distribution acceptance.

| Full release-gate environment | Passed | Skipped | Coverage | Pytest seconds |
| --- | ---: | ---: | ---: | ---: |
| Local macOS, CPython 3.13.14 | 7,370 | 34 | 92.77% | — |
| [Ubuntu preflight](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51796427332), CPython 3.12.16 | 7,323 | 35 | 92.77% | 497.47 |
| [Signed-tag Release build](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51799741834) | 7,323 | 35 | 92.77% | 464.37 |
| [Container signed-tag gate](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51799741862) | 7,323 | 35 | 92.77% | 712.36 |

Counts and skips retain their environment/run scope; they are not added into
one test total. The preflight also passed the full release gate and installed
base-wheel/doctor checks. The independent artifact review verified the actual
Ubuntu wheel's 198 archive members/RECORD entries, 193 package/resource files
plus LICENSE against final Git bytes, generated metadata and the 512 KiB budget.
The sdist contains 1,867 tracked files plus generated PKG-INFO; all tracked
bytes/modes and commit-epoch metadata matched. Independent sdist acceptance was
static; no separate sdist installation or rebuild was claimed.

Three clean local macOS arm64 CPython 3.13.14 environments installed that exact
Ubuntu wheel under hash-locked binary-only dependency requirements: base,
gigachat and all. Installed payload, version, checker, doctor and fictional
CSV/JSON/demo checks passed. Ninety fictional parser canaries passed across the
three profiles. These are local actual-release-wheel cells, not a new local
3.11–3.15 matrix or live provider/database tests.

## Published distributions and provenance

| Distribution | Bytes | Accepted and public SHA-256 |
| --- | ---: | --- |
| `agent_paranoid_android-1.8.2-py3-none-any.whl` | 478613 | `0b678854e03f73f94530d855364b051f7a57f5e44d4d23b2413d1f31cecf8fcd` |
| `agent_paranoid_android-1.8.2.tar.gz` | 3689340 | `fb837ffee05d22e9a299db7d0c72aefc614be65eb8d5a7861df297512ce8239a` |

[Release](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51799741834)
and automatically dispatched
[Publish PyPI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51800902960)
each completed three successful jobs. The signed-tag build reproduced both
accepted Ubuntu hashes before attestation/publication. Independent public-byte
checks matched both GitHub assets and public PyPI names, sizes and hashes;
neither PyPI file is yanked. All four entries in
[SHA256SUMS](https://github.com/wa-pis/agent-paranoid-android/releases/download/v1.8.2/SHA256SUMS)
matched the wheel, sdist, SBOM and portable Sigstore bundle.

Both distributions passed official attestation verification against the actual
[portable bundle](https://github.com/wa-pis/agent-paranoid-android/releases/download/v1.8.2/agent-paranoid-android-1.8.2.sigstore.json),
with exact repository, `release.yml`, tag, source digest and GitHub-hosted-runner
identity enforced. The verified provenance subjects are the accepted hashes.
The CycloneDX 1.5 SBOM contains eight components; this is not a broad native
component security audit. The PyPI pipeline also passed its exact hash-pinned
public installation and installed checker/doctor.

## Published containers and public artifact verification

[Container publication](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51799741862)
passed **11/11 jobs, with no failures or skips**. All three images publish
`linux/amd64` and `linux/arm64`, BuildKit SBOM/maximal provenance, GitHub
provenance attestations and verified keyless Cosign signatures:

| Image | Manifest-list digest |
| --- | --- |
| `ghcr.io/wa-pis/agent-paranoid-android-cli:1.8.2` | `sha256:d26c47438a9795e3fa680316dd0901a948621672a77f15825250f7331df9f72d` |
| `ghcr.io/wa-pis/agent-paranoid-android-generator-mcp:1.8.2` | `sha256:0aacb16e45e2fdaa28f016e1712549827184c88eeb66d356509f66e30aba4ac2` |
| `ghcr.io/wa-pis/agent-paranoid-android-trino-mcp:1.8.2` | `sha256:8c719192424ea4869ff5d80d2e0d5434923522a658bd5200db81c6e573b4440d` |

The publication workflow's six target/architecture cells passed hardened
health/workload checks. Its AMD64 Trivy scans reported zero HIGH/CRITICAL rows
under the configured `ignore-unfixed: true` filter; ARM64 was not separately
Trivy-scanned. This is not a claim that every severity/unfixed vulnerability is
absent.

The [artifacts-scope public verifier](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51802205606)
completed **13/13 successful jobs**, with no failed or skipped jobs. It resolved
signed `v1.8.2` to the exact accepted package commit, verified public Python
assets/install profiles and each image's immutable digest, provenance, SBOM
and signature, then pulled and ran the three published images on **AMD64**.
Its eight public wheel profiles were base, Trino, MCP, MCP/Trino, Parquet,
profiling, OpenAI and all; every profile installed the accepted wheel hash
above and passed dependency/version/doctor/demo checks. The public upgrade and
fictional source-free agent flow also passed, including fingerprint-bound
generation approval and two verified audit records. These public cells are
separate from the three local base/gigachat/all installations above.
The six publisher-workflow architecture cells above are separate evidence,
not six public-verifier runtime cells. The documentation step was intentionally
skipped in artifacts scope; this run does not accept a stable guide or advance
its aliases by itself.

## Observable control approval and retained limits

S20's scoped approval is recorded in
[PR #810](https://github.com/wa-pis/agent-paranoid-android/pull/810), with fresh
GitHub-side readbacks on 2026-12-25 14:09:27–14:09:51 UTC. Main rules require
signed commits, PR/thread resolution and strict checks, with **zero approving
reviews**; matching release tags restrict deletion, update and non-fast-forward
changes. Neither ruleset has a configured bypass actor. The `pypi` environment
permits main/v* with **administrator bypass and
no required reviewer gate**. Default workflow tokens are read-only and cannot
approve PRs; repository Actions policy is **allowed_actions=all** and
**sha_pinning_required=false**. Reviewed source pins all 110 external references
in 11 workflows to immutable SHAs; that source property does not strengthen
host-wide policy. The readback was pre-publication; the later signed tag and
release workflows separately verified accepted-source/manifest identity.

Private PyPI administrator/Trusted Publisher settings and human identities were
not inspected. Technical AI reviews do not satisfy human audit, native security
scan identity/completion, participant ETL pilot, historical external provenance/
configuration, competitor comparison or new capacity measurements. Five
evidence-dependent OpenSpec proposals remain open. No real dataset, preservation
consent, broader source access or new transformation activation is authorized.

## Documentation publication and acceptance pending

After successful package verification, this separate documentation revision
prepares the stable catalog and EN/RU guidance for package source
`8b3c5b8dfbf9ce3267d7b762fd31943dc865f694`.
Its generated `documentation_revision` will be its actual clean documentation
commit, not the package commit. **Pages publication/public verification, native
mike-state retention, independent EN/RU metadata and same-build entry/four-export
hashes, and full-scope release verification remain pending.** No future run,
revision or download hash is asserted here.

The existing [documentation procedure](development/documentation.md) and
[stable plan](development/stable-release-1.8.2-plan.md) govern those gates.
The retained numbered stable/RC editions and actual next state must survive;
RC2 documentation proofs retain their own revision and cannot accept this new
stable edition. A later evidence-closure revision must identify the exact
revision verified by its earlier proofs and complete its own applicable
publication/retention/byte checks.
