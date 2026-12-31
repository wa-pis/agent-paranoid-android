# 1.9.0rc2 release evidence

English · [Русский](ru/release-evidence-1.9.0rc2.md)

**Published candidate; public artifacts verified.** The owner authorized signed
acceptance and publication on 2026-12-31. Stable 1.8.2 remains recommended.
The [immutable tagged checklist](https://github.com/wa-pis/agent-paranoid-android/blob/7cc406b3481a0d0dc915b5b1aecd23410db7321d/docs/release-evidence-1.9.0rc2.md)
retains the earlier no-publication preparation decision; this later factual
record does not rewrite it. See [status](1.9.0rc2-release-status.md),
[release notes](release-notes-1.9.0rc2.md) and
[release process](release.md#190rc2-published-candidate).

## Accepted source and signed identity

| Identity | Value |
| --- | --- |
| Signed annotated tag | `v1.9.0rc2` |
| Tag object | `5e800b21174db5a434bb7892ce1fcbf48bf42734` |
| Accepted package source | `7cc406b3481a0d0dc915b5b1aecd23410db7321d` |
| Accepted tree | `8b5edeeffaa7d5738f45f42cf4ba6798c46f06de` |
| Independently reviewed composition | `203170e06cc5e9b2cdb17e9d6620d36e8dab1b45`; identical complete tree |
| Commit-derived SOURCE_DATE_EPOCH | `1798664412` |
| Published comparison baseline | `v1.9.0rc1`, source `21e4b9c80f3ee7c5a439bc27222326569c457879` |

[PR #846 signed acceptance](https://github.com/wa-pis/agent-paranoid-android/pull/846#signed-acceptance-for-v190rc2)
records independent technical AI review of complete source, safety/policy
composition and actual artifacts. The integrated candidate includes #845/main
`f99231876089c4b24c5e58fefb0546b99d16731e` and its #838–#840 refactoring
stack, the three #844 test repairs, the documentation workflow classification
guard and release metadata. No blocking P1/P2 findings remain. This is technical
AI review, not a human security audit or dataset approval.

The schema-1 signed manifest binds this exact source, eighteen findings,
independent exact-source AI approval, four main gate entries and both Ubuntu
distribution hashes below. RC6-S1–S4/S7–S19 are closed within their technical
source/artifact/regression scope. S20 is approved only for the observable GitHub
controls described below. Tag/package/signature/acceptance validators passed
before the single remote tag push; `RELEASE_ACCEPTED_COMMIT` was set and read
back as the exact package SHA.

## Exact-source qualification

| Gate | Successful run |
| --- | --- |
| CI | [52838933401](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52838933401) |
| Containers | [52838933232](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52838933232) |
| Documentation | [52838933181](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52838933181) |
| Security | [52838933352](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52838933352) |
| OpenSSF Scorecard | [52838933491](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52838933491) |
| Ubuntu no-publish preflight | [52839828511](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52839828511) |

The five main workflows used the exact package SHA. Scorecard is separate from
the manifest's four gate keys. Python 3.11–3.15 CI passed 8,246 tests with 35
conditional skips per interpreter and 93.11–93.15% line coverage. Fictional
PostgreSQL/Trino, configured security scans, strict docs/OpenSpec and six
container target/platform build, health and synthetic workload checks passed.
Configured Trivy checks passed; this is not a zero-vulnerability claim.

The local full release gate passed 8,293 tests with 34 skips and 93.14% line
coverage. Ubuntu 26.04.1 LTS/Python 3.12.16 preflight passed 8,246/35 with 93.15%
line coverage; pytest took 726.37s. Its two docs-group module skips replace 48
cases run by the dedicated Documentation workflow; one Linux resource case
explains the remaining local difference (`8293 - 48 + 1 = 8246`). Source and
environment identities remain attached to their own results.

The independently reviewed installed-artifact matrix passed all 22 unique
profiles in one actual attempt, with 220 successful commands and no failed
command attempts. It covered Python 3.11–3.14, wheel/extras, two sdist profiles,
seven actual MCP stdio profiles and two upgrades from the official stable
1.8.2 wheel. All created environments were removed. The local matrix used
macOS/ARM64; it is separate from Ubuntu preflight and public-index acceptance.
Cross-Python byte identity is not claimed.

Earlier feature-head `b80c9a6c764e519943bdd6809d1364b4b505c12e` excluded #845;
its receipts and all RC1 receipts remain historical. They are not reused as
final-main results. Exact-main evidence was retained outside the frozen source,
with independent readback of its bounded 384-file archive. Evidence collection
did not mutate the source being qualified.

## Distributions and actual publication

| Distribution | Bytes | Accepted and public SHA-256 |
| --- | ---: | --- |
| `agent_paranoid_android-1.9.0rc2-py3-none-any.whl` | 499721 | `5e738cceaa0c5fd57168d39bc75b966f4c0214cddded5ee3b50c1953b9944269` |
| `agent_paranoid_android-1.9.0rc2.tar.gz` | 4030783 | `11bb9b2029f9359633a7b7e58be9bdaceebec6802fe8fc98984c49d7cf4e6dfe` |

Ubuntu artifact ZIP SHA-256
`164978b4437a1f4a27a5d3434ad47b4623b0a07db04eb107eee604abc79ae1e4`
matched the API artifact digest. All 203 wheel runtime payloads, 208 RECORD
entries and 1,986 tracked sdist files were independently bound to exact Git
source. The wheel rebuilt from the sdist matched the Ubuntu wheel bytes.

[Release 52911702508](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52911702508),
automatically dispatched [PyPI 52913027745](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52913027745)
and [Containers 52911702298](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52911702298)
completed successfully on their first attempts. The public
[GitHub Release](https://github.com/wa-pis/agent-paranoid-android/releases/tag/v1.9.0rc2)
was published at `2026-12-31T06:04:15Z`; the package is on
[PyPI](https://pypi.org/project/agent-paranoid-android/1.9.0rc2/).
The tagged Release and Containers full gates each passed 8,246/35 on Python
3.12.16 with 93.15% line coverage (23,109 total lines; 1,584 missing). Their
pytest times were 552.27s and 525.86s respectively, separate from preflight.

All five public Release assets matched API digests; all four SHA256SUMS entries
matched. Wheel and sdist matched the signed acceptance and official PyPI bytes
and metadata. The portable Sigstore bundle verified with the exact `release.yml`
signer, tag source ref, source digest and hosted-runner requirement. These are
actual public bytes, separate from local build results. The Release API reports
`immutable=false`; protected tag refs and signed artifact identities are
separate controls.

## Public artifact verification

[Artifacts verifier 52915732559](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52915732559)
passed all 13 jobs on its first attempt: one immutable release resolution,
eight public installation profiles (`base`, `trino`, `mcp`, `mcp-trino`,
`parquet`, `profiling`, `openai`, `all`), one Python workflow and three published
containers. It checked hash-pinned installation, doctor/demo, upgrade from
public 0.12.0, fictional seeded agent planning, approval, validation and audit
verification. These public cells are separate from the 22-profile
pre-publication matrix. The documentation step was skipped for artifacts scope
and is not counted as a docs pass.

Each public GHCR index contains linux/amd64, linux/arm64 and attestations:

| Target (`ghcr.io/wa-pis/agent-paranoid-android-<target>`) | Verified index digest |
| --- | --- |
| `cli` | `sha256:cb6379d2a21ec45908c8f4f2395279c2cf9d60efd445dae556dbbfa2d86d8cc9` |
| `generator-mcp` | `sha256:b1d3288a03d74804f31db4a88d34e45a88023e630434fa6feaacf8339fbe2d8f` |
| `trino-mcp` | `sha256:1b1a0d47a01ccfaee98145a91fabfbbf3d7d3b3ba6a3fd9dcfa68437bc107d8a` |

The verifier checked BuildKit SBOM, GitHub provenance and keyless Cosign
signatures for the immutable indexes, then pulled and ran each on AMD64 under
hardened settings. This evidence is the successful exact-source workflow and
retained actual run log, not duplicate local container execution. ARM64 runtime
evidence belongs to the separate six target/platform pre-publication checks;
the public verifier did not execute ARM64 workloads.

## Control scope and remaining debt

Fresh readbacks on 2026-12-31 confirmed active main ruleset 19376395 (signed
commits, strict checks, PR/thread resolution, zero required approving reviews)
and tag ruleset 19637531 (no deletion/update/non-FF); neither has configured
bypass actors. The `pypi` environment allows main/v*, has no required reviewer
and permits administrator bypass. Default workflow tokens are read-only and
cannot approve PRs. Actions policy is `allowed_actions=all` and
`sha_pinning_required=false`. Private PyPI administrator/Trusted Publisher
settings and human identities were not inspected.

Deferred #803 changes asset-upload/replacement and immutable-release lifecycle.
The pinned release uses its reviewed action for first creation with fixed owned
asset patterns and no pre-existing assets to replace. Historical glob/minimatch
advisory candidates are not declared fixed. A workflow/runtime correction needs
a new reviewed source and candidate, never retagging this release.

The [refactoring ledger](development/deep-refactor-original-targets.md) retains
its bounded measurements and unfinished numerical goals; no general speedup or
new broad benchmark is claimed. Human security audit, participant ETL pilot,
authenticated Trino provenance, competitor comparison and larger relational
capacity remain open. Publication grants no real-source access, dataset
authorization, local preservation consent or new transformation activation.

## Separate documentation revision

Package/tag source is permanently `7cc406b3481a0d0dc915b5b1aecd23410db7321d`.
This factual update has its own `documentation_revision`, exposed separately
from `package_commit` in `documentation.json`. Verify each documentation
checkpoint separately with exact-revision Pages evidence, retained-build/served-byte
comparison and full-verifier receipts; the artifacts-only verifier above proves
no later documentation revision. The numbered RC2 edition and `next` alias are labelled
release candidate / not stable. Root/stable, catalog and default pins remain on
1.8.2. The tagged README and PyPI long description retain the original
preparation checkpoint. Old RC1 publication records and the immutable
pre-publication RC2 archive retain their original identities and no-publication
boundary. The later owner authorization applies to this candidate only;
it does not authorize stable 1.9.0 or unrelated roadmap completion.
