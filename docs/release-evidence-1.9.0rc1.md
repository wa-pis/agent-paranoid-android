# 1.9.0rc1 release evidence

English · [Русский](ru/release-evidence-1.9.0rc1.md)

**Published candidate; public artifacts verified.**
The owner authorized exact-SHA publication on 2026-12-30. Stable 1.8.2 remains
recommended. This record replaces the preparation checklist; its historical
bytes remain in the immutable [tagged source](https://github.com/wa-pis/agent-paranoid-android/blob/21e4b9c80f3ee7c5a439bc27222326569c457879/docs/release-evidence-1.9.0rc1.md).
See [status](1.9.0rc1-release-status.md) and [release notes](release-notes-1.9.0rc1.md).

## Accepted source and signed identity

| Identity | Value |
| --- | --- |
| Signed annotated tag | `v1.9.0rc1` |
| Tag object | `77555666f2f7ea3a96a14fa8be5594fca89573ad` |
| Accepted package source | `21e4b9c80f3ee7c5a439bc27222326569c457879` |
| Accepted tree | `b088eb42a291cd2a18a09421efedda3181f59697` |
| Independently reviewed composition | `e91fbfd95c777ed5fa799ac1a35d8cc787e415e6`; identical complete tree |
| Commit-derived SOURCE_DATE_EPOCH | `1798579545` |

[PR #836 signed acceptance](https://github.com/wa-pis/agent-paranoid-android/pull/836#signed-acceptance-for-v190rc1)
records the independent technical AI source, complete policy/docs composition,
actual Ubuntu artifacts and final evidence reviews. No blocking findings were
confirmed. This is not a human security audit. The schema-1 signed JSON binds
this source, eighteen finding dispositions, exact-source AI approval, four gate
entries and the distribution hashes below. RC6-S1–S4/S7–S19 are closed within
technical source/artifact/regression scope; S20 has the limited control approval
below. Four tag/package/signature/acceptance validators passed before push.
`RELEASE_ACCEPTED_COMMIT` was set and read back as the exact package SHA.

## Exact-source gates and installed acceptance

| Gate | Successful run |
| --- | --- |
| CI | [52617198869](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52617198869) |
| Containers | [52617198842](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52617198842) |
| Documentation | [52617198872](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52617198872) |
| Security | [52617198811](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52617198811) |
| OpenSSF Scorecard | [52617198946](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52617198946) |
| Ubuntu no-publish preflight | [52617447487](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52617447487) |

Five main workflows completed 51 successful jobs and 4 conditional skips. The
Python 3.11–3.15 suites, optional/minimum profiles, fictional PostgreSQL/Trino,
strict docs/OpenSpec and six platform/target container checks ran successfully.
Scorecard remains separate from the manifest's four gate keys.

Ubuntu preflight's full `scripts/check_release.sh` passed 8,042 tests with 35
conditional skips; pytest took 547.33s, line coverage 93.00693% (21,599/23,223). Its two
docs-group module skips replace 48 cases covered by the dedicated Documentation
job; the Linux resource case explains the remaining difference from historical
local 8,089/34. Results keep their own source/environment identities.

The independently reviewed installed-artifact matrix passed 22 unique profiles:
Python 3.11–3.14, wheel/extras, two sdist cells, seven real MCP profiles and two
upgrades from the official stable 1.8.2 wheel. Successes are 19+2+1 retained
partitions, not rewritten partial receipts. Of 227 retained command attempts,
226 succeeded and one dependency-index timeout preceded product probes. The
last clean cell used 53 original cached wheels checked against frozen full
hashes; no archive reconstruction, TLS weakening or assertion removal occurred.
All 24 created environments were removed. These are pre-publication exact-byte
checks; they do not replace the subsequent public-index verifier.

## Distributions and publication

| Distribution | Bytes | Accepted SHA-256 |
| --- | ---: | --- |
| `agent_paranoid_android-1.9.0rc1-py3-none-any.whl` | 498012 | `e34d87623b0d494d5e2d27851e24996f1d96af5241a2e5e7adfce4d1e462c0ef` |
| `agent_paranoid_android-1.9.0rc1.tar.gz` | 3995588 | `bdb831ba3272b43b4de30fc56fa6a9a510ca03456f0da775575e3d3f57726cce` |

Ubuntu ZIP digest `e5f98e1298b0e6b3a58536b9fa886c741e0d6dcb819a53bd87319830ac8e8d0e`
matched the GitHub API artifact digest. Both distributions match the local
main build byte-for-byte. All wheel RECORD entries/200 runtime payloads and
1,967 tracked sdist files were independently checked; rebuilt-sdist wheel hash
also matched. Historical e91 distribution hashes are not reused.

[Release 52732282158](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52732282158),
automatically dispatched [PyPI 52734561081](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52734561081)
and [Containers 52732282208](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52732282208)
completed successfully. The candidate is public on
[GitHub](https://github.com/wa-pis/agent-paranoid-android/releases/tag/v1.9.0rc1) and
[PyPI](https://pypi.org/project/agent-paranoid-android/1.9.0rc1/).
Both tagged full gates passed 8,042/35 with 93.00693% line coverage on
CPython 3.12.16: pytest took 718.84s in Release and 734.59s in Containers.
Those times are separate from the preflight and whole-job elapsed times.

All five public Release assets matched their API digests; all four SHA256SUMS
entries matched. Wheel and sdist also matched the signed acceptance and official
PyPI metadata. Their portable Sigstore bundle verified independently with the
exact release.yml signer, tag source-ref and hosted-runner requirement.

## Public artifact verification

[Artifacts verifier 52735539635](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52735539635) completed all 13 jobs: one release
resolution, eight public installation profiles, one Python workflow and three
published containers. It checked hash-pinned installation, doctor/demo, upgrade
from public 0.12.0, seeded fictional agent planning/approval/validation and audit
verification. These public cells are separate from the earlier 22-cell matrix.
The documentation step was skipped for artifacts scope; it is not a docs pass.

Each published index includes linux/amd64 and linux/arm64 plus attestations:

| GHCR target (`ghcr.io/wa-pis/agent-paranoid-android-<target>`) | Verified index digest |
| --- | --- |
| `cli` | `sha256:36cde32db25b4b6106e3cc4a0c91f2208aa8ad37c85b11a04c4fbb1268b9c51a` |
| `generator-mcp` | `sha256:dd2ca5c4353527cc344039677e5036df52544a8fa75df51edd18bb60d987e7ae` |
| `trino-mcp` | `sha256:2b6febab6197899c8ca302c49632433c7e04a8777c526c2641dfaafc6f3833e1` |

The verifier checked BuildKit SBOM, GitHub provenance and keyless Cosign
signatures for those immutable indexes, then pulled and ran each on AMD64 under
hardened settings. ARM64 runtime checks were the separate six-target/platform
pre-publication validation jobs, not these public pulls. Local Docker metadata
also confirmed CLI platforms; local reads of the other targets encountered
network EOF and are not claimed as independent successful checks.


## Control scope, retained limits and documentation

Fresh readbacks on 2026-12-30 confirmed active main ruleset 19376395 (signed
commits, strict checks, PR/thread resolution, zero required approving reviews)
and tag ruleset 19637531 (no deletion/update/non-FF); neither has configured
bypass actors. The pypi environment allows main/v*, has no required reviewer
and permits administrator bypass. Default workflow tokens are read-only and
cannot approve PRs. Actions policy is allowed_actions=all and
sha_pinning_required=false. The public Release API reports immutable=false;
protected tag refs and signed artifact identities are separate controls.
Private PyPI admin/Trusted Publisher settings and
human identities were not inspected.

Deferred #803 was revisited: its action update changes asset-upload/replacement
and immutable-release lifecycle. The pinned release uses the reviewed action
for first creation with fixed owned asset patterns and no existing assets to
replace. Historical glob/minimatch advisory candidates are not declared fixed;
no zero-vulnerability claim is made. Workflow/runtime correction requires a new
reviewed source and candidate, never retagging this release.

The paired 53bc/f86 benchmark remains historical 60 serialized runs with matching
spec/data identities and no median API regression above 5%; no new main timing
run or general speedup is claimed. Production LOC 42473→42494, CC 10165→10158,
F 17→16: the broader reduction goals are unfinished. Human audit/pilot, Trino
provenance and other external-evidence tasks remain open. No real dataset,
preservation approval, source access or transformation activation is authorized.

The numbered candidate guide and next alias already use package SHA `21e4b9c80f3ee7c5a439bc27222326569c457879`;
the stable root/catalog stay 1.8.2. The site exposes documentation_revision separately in documentation.json;
this factual update and its deployment need their own verification. The
immutable tagged README/PyPI description retain their preparation checkpoint. The disabled Cloudflare publication
workflow is not counted as a new passing gate. GitHub network/TLS failures and
the local-tag-before-evidence-readback sequencing error were retained; exact
public evidence readback and all validators passed before remote tag push.
