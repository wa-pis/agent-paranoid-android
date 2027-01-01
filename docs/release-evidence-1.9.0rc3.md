# 1.9.0rc3 release evidence

English · [Русский](ru/release-evidence-1.9.0rc3.md)

**Published candidate; public artifacts verified.** The owner separately
authorized signed acceptance and candidate publication on 2027-01-01.
Stable 1.8.2 remains recommended. The
[immutable tagged checklist](https://github.com/wa-pis/agent-paranoid-android/blob/2059d8a58045b148a0f4d2fc82295ffc83e44974/docs/release-evidence-1.9.0rc3.md)
retains the original preparation-only decision; this later factual record does
not rewrite it. See [status](1.9.0rc3-release-status.md),
[release notes](release-notes-1.9.0rc3.md) and
[release process](release.md#190rc3-published-candidate).

## Accepted source and signed identity

| Identity | Value |
| --- | --- |
| Signed annotated tag | `v1.9.0rc3` |
| Tag object | `15fa6784a599bb7300107ea41f1d5dc23dbadced` |
| Accepted package source | `2059d8a58045b148a0f4d2fc82295ffc83e44974` |
| Accepted tree | `77f441cb85dc45f6951f58443f0cb7c580b1d63a` |
| Independently reviewed fix head | `5da7fbef416d43f8c03ef52ca34d9ea71ac06e70`; identical complete tree |
| Commit-derived SOURCE_DATE_EPOCH | `1798819738` |
| Accepted comparison | `v1.9.0rc2`, source `7cc406b3481a0d0dc915b5b1aecd23410db7321d` |

[PR #868](https://github.com/wa-pis/agent-paranoid-android/pull/868) introduced the
release-documentation guard correction and preparation regressions;
[PR #869](https://github.com/wa-pis/agent-paranoid-android/pull/869) added the
independently reviewed exact-pin correction. Full comparison includes the
post-RC2 documentation and OpenSpec metadata. Runtime differs only in version;
dependencies, workflows, schemas, fixtures and transformation activation remain
unchanged. No RC2/head result substitutes for final-main evidence.

Independent technical AI source/policy, helper, local/CI, Ubuntu artifact,
installed-artifact and retained-archive reviews bound the complete composition
to the exact source and found no unresolved P1/P2 findings. The signed schema-1
manifest binds eighteen required finding dispositions, scoped independent
approval, four named main gate entries and both actual Ubuntu distribution
hashes. Scorecard and Ubuntu remain separate gate evidence. Fresh publication
approval covers the candidate only; the original qualification receipts retain
their preparation-only authority and do not themselves authorize publication.
[Signed acceptance on #869](https://github.com/wa-pis/agent-paranoid-android/pull/869#signed-acceptance-for-v190rc3) records the dispositions and authority scope.

## Exact-source qualification

| Gate | Successful run |
| --- | --- |
| CI | [53163646916](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53163646916) |
| Containers | [53163646806](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53163646806) |
| Documentation | [53163646794](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53163646794) |
| Security | [53163646833](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53163646833) |
| OpenSSF Scorecard | [53163647094](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53163647094) |
| Ubuntu no-publish preflight | [53163965930](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53163965930) |

All five main workflows used the exact package SHA; 51 checks succeeded and
four expected conditional checks skipped. CI executed full suites and wheel
checks for Python 3.11–3.15. Fictional database checks, configured security
checks, strict documentation/OpenSpec and separate container target/platform
build, health and synthetic workloads passed. Configured Trivy success is not
a zero-vulnerability claim.

The accepted local full release gate passed 8,353 tests with 34 skips, 93.14%
line coverage and 415.69s pytest time. Its first attempt retained 8,304 passed,
one failed and 36 skipped: a fictional `metadata_fetch` worker refused cleanup
as incomplete and returned no snapshot. The original cause remains undetermined;
no infrastructure root cause is asserted. Five unchanged focused diagnostic
repetitions passed, then exactly one independently admitted unchanged full
retry ran after installing the existing frozen documentation group. No source,
test or deadline was changed, and the initial failure remains in evidence.

Ubuntu 26.04.1 LTS/Python 3.12.16 preflight passed 8,306 tests with 35 skips,
93.15% coverage and 555.14s pytest time. The 48 documentation-group cases and
one Linux-only accounting case explain the accepted local/Ubuntu difference:
`8353 - 48 + 1 = 8306`; the associated module and platform skips reconcile
34 to 35. All sixty new guard regressions executed in both successful scopes.

The independent installed-artifact review checked all 22 actual profiles and
220 successful commands in one attempt, including command-log hashes and
terminal process cleanup. Python 3.11–3.14 wheel/extras, two sdist profiles,
seven actual MCP stdio profiles and two upgrades from official stable 1.8.2
passed on macOS/ARM64. Every created environment was removed. Repeatability is
within each seeded environment; cross-Python byte identity is not claimed.
These cells are separate from CI, Ubuntu and public-index acceptance.

The exact-source qualification archive was frozen and independently read back.
Its original preparation-only authority, unsuccessful attempts and subsequent
checker corrections remain preserved. Evidence collection did not mutate the
source being qualified. Durable qualification index SHA-256 is `430d751ef087c0608acffb8acd1ab47d8cef4d8946ca6b2ce1548da7f619f76c`; summary SHA-256 is `0f1d35876c5046fbbd4e0d663f8d8e1dfde8bd0848ef2a188e6e53acf49e412c`. The archive contains 540 files, 21,089,744 bytes and an explicit source-to-archive mapping.

## Distributions and actual publication

| Distribution | Bytes | Accepted and public SHA-256 |
| --- | ---: | --- |
| `agent_paranoid_android-1.9.0rc3-py3-none-any.whl` | 499772 | `7c7e89d9d453b3f5d151bfbea632d3beadb79d7c1dc99ba91ce8af7036c69619` |
| `agent_paranoid_android-1.9.0rc3.tar.gz` | 4054501 | `f82472c0f09349135807295066be6cf1c5b044b8f17d2d1e027e3d1a1707e966` |

Ubuntu artifact ZIP SHA-256
`872665e53113c1d020fff2a374340ce9d0af004d21f9d07acb92c2afffe3c7d8`
matched the API artifact digest. All 203 wheel runtime payloads, RECORD entries
and 1,997 tracked sdist files were independently bound to exact source. The
wheel rebuilt from sdist matched the actual Ubuntu wheel bytes.

[Release 53179763981](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53179763981),
[PyPI 53181071151](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53181071151)
and [Containers 53179764052](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53179764052)
completed successfully. The public
[GitHub Release](https://github.com/wa-pis/agent-paranoid-android/releases/tag/v1.9.0rc3)
was published at `2027-01-01T18:31:38Z`; the package is on
[PyPI](https://pypi.org/project/agent-paranoid-android/1.9.0rc3/).
All five public Release assets matched API sizes and digests; all four
SHA256SUMS entries matched. Wheel/sdist matched signed Ubuntu bytes and
PyPI metadata/bytes. The portable Sigstore bundle verified both distributions
with the exact `release.yml` signer, tag ref, source digest and hosted-runner
requirement. The Release API reports `immutable=false`; protected tag refs and
signed artifact identities are separate controls. The release is a prerelease.

Both tag-publication full gates passed 8,306/35 on Python 3.12.16 with 93.15%
coverage (23,109 total lines; 1,584 missing). Release pytest took 535.81s and
Containers 737.64s; each also passed 28 direct boundary checks. These are
separate results from Ubuntu preflight and the local full gate.

| Public Release asset | Bytes | SHA-256 |
| --- | ---: | --- |
| `SHA256SUMS` | 432 | `5ee6b0768f45fc0857e0fd7eadf7adac5931a5cca8d2963988cf0d9c70edbdb2` |
| `agent-paranoid-android-1.9.0rc3.sigstore.json` | 11193 | `9a117a9e7f3ec4a907d4ed4cad3655704509a42c3376d0be9f0ceeefb5b1eb73` |
| `agent_paranoid_android-1.9.0rc3-py3-none-any.whl` | 499772 | `7c7e89d9d453b3f5d151bfbea632d3beadb79d7c1dc99ba91ce8af7036c69619` |
| `agent_paranoid_android-1.9.0rc3.tar.gz` | 4054501 | `f82472c0f09349135807295066be6cf1c5b044b8f17d2d1e027e3d1a1707e966` |
| `sbom.cdx.json` | 3166 | `9244cff437a4dca2bfece3fa7baf28aec3dd2299da02f74550d4d30f87a7ece7` |

## Public artifact verification

[Artifacts verifier 53182286691](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53182286691)
passed all thirteen jobs: immutable release resolution, eight public
installation profiles (`base`, `trino`, `mcp`, `mcp-trino`, `parquet`,
`profiling`, `openai`, `all`), one Python workflow and three signed containers.
Hash-pinned public installation, doctor/demo, upgrade from public 0.12.0,
fictional seeded planning/approval/validation and audit verification passed.
Its documentation step was skipped for artifacts scope and is not a docs pass.

Each public GHCR index includes linux/amd64, linux/arm64 and attestations:

| Target (`ghcr.io/wa-pis/agent-paranoid-android-<target>`) | Verified index digest |
| --- | --- |
| `cli` | `sha256:6b6ed0c21e672e244f66cfc322d1e2299813d21fc2ebbeae93f84e42c1e7b2e3` |
| `generator-mcp` | `sha256:64159425edc16b17b375fc56de6e46acb64e97c877f5f0ee3f85ec088fc21362` |
| `trino-mcp` | `sha256:35852581e83b9a8aa77fdfdb07c99286babe61aa8dc5202b5fd08c5faf30a1e5` |

The public verifier checked BuildKit SBOM, source-bound GitHub provenance and
keyless Cosign signatures, then pulled and ran each immutable index on AMD64
under hardened settings. ARM64 runtime evidence belongs to the separate
pre-publication target/platform checks; the public verifier did not execute
ARM64 workloads.

## Separate documentation revision and remaining limits

Package/tag source remains `2059d8a58045b148a0f4d2fc82295ffc83e44974`.
This factual documentation uses a separate revision, exposed as
`documentation_revision` alongside `package_commit` in `documentation.json`.
Each checkpoint needs exact-revision Pages evidence, retained-build/served-byte
comparison and separate full-verifier receipts. The artifacts-only verifier
above proves no later documentation revision. The numbered RC3 edition and
`next` alias are labelled release candidate / not stable. Root/stable, the
stable-only catalog and normal pins remain on 1.8.2; older RC editions remain
retained. The immutable tagged README/PyPI description retain their original
preparation checkpoint and no-publication boundary.

Fresh readbacks on 2027-01-01 confirmed active main ruleset 19376395 (signed commits, PR/thread resolution, strict checks and zero required approving reviews) and tag ruleset 19637531 (no delete/update/non-FF), with no configured bypass actors. The PyPI environment allows main/v*, has no required reviewer and permits administrator bypass. Default tokens are read-only and cannot approve PRs; Actions policy permits all actions and does not require global SHA pinning. Private PyPI/Trusted Publisher settings and human identities were not inspected. Deferred #803 remains closed and unmerged; its release-lifecycle change needs separate qualification. Historical glob/minimatch advisories are not asserted fixed; no zero-vulnerability claim is made.

Stable 1.9.0 publication is not authorized by candidate acceptance. The six
pre-existing OpenSpec proposals and their unfinished numerical/external work
remain open; the additional guard proposal does not close them. Human security
audit, participant ETL pilot, authenticated Trino provenance, competitor
comparison, broader refactoring goals and larger relational capacity retain
their own evidence requirements. AI review is not human audit or dataset
consent. No real-data access, preservation approval or new transformation
activation is granted by candidate publication or this documentation.
