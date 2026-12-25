# 1.8.2 release evidence

Stable 1.8.2 is published on
[GitHub](https://github.com/wa-pis/agent-paranoid-android/releases/tag/v1.8.2)
and [PyPI](https://pypi.org/project/agent-paranoid-android/1.8.2/), with three
signed multi-platform GHCR images. Public artifacts verification passed.
The first stable documentation checkpoint, C1, also passed publication and
acceptance at the exact revision recorded below. This later evidence update
records C1; package, C1 and subsequent documentation revisions have separate identities.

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

## First accepted documentation checkpoint: C1

This checkpoint accepts the first stable 1.8.2 documentation publication for
the unchanged package source `8b3c5b8dfbf9ce3267d7b762fd31943dc865f694`.
It does not accept the bytes of this later evidence update.

| Documentation identity | Accepted C1 value |
| --- | --- |
| Clean main documentation revision | `e6269d2370385525aa1d23bf64271b4e93e67e9c` |
| Documentation source tree | `9d9fadaecd1a0cc64cd1d2918507527e798f5d37` |
| Reviewed [PR #811](https://github.com/wa-pis/agent-paranoid-android/pull/811) head, same tree | `3a424dc9619f155c912bbca3bf4f47bb099b2836` |
| Retained native mike commit | `f75da3a0a9b337e0485f062a8be57c295a90d4ff` |
| Retained native tree | `2197baa91482bc7c00706ecb0cb3d894231207cf` |
| Generated status | `Maintained stable guidance` |

[Documentation/Pages run 51808436827](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51808436827)
completed four successful publication jobs:
[build](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51808436827/job/160167606638),
[deploy](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51808436827/job/160168434468),
[public verification](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51808436827/job/160168647937)
and [native retention](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51808436827/job/160168731599).
The isolated PR preview job was intentionally skipped on main. Retention verified
the same-run native artifact and fast-forwarded `gh-pages` from
`2ad33e254be158eff1134a77738503860938c07c` to the native commit above.

| Same-run retained artifact | Artifact ID | SHA-256 |
| --- | ---: | --- |
| [documentation-site](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51808436827/artifacts/17856494853) | 17856494853 | `661484f7e0c2e37bff21852ca7a2baf8e624afb547ee05575857b3380d79cc4c` |
| [documentation-mike-state](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51808436827/artifacts/17856294371) | 17856294371 | `0b647bf01815af2d427658596b166b40bf1ac747741ec72e28105bc90d7c37c7` |

These workflow artifacts have 90-day retention. The independent public-byte
check used the matching retained native Git state and each edition's own
trusted manifest, not a local rebuild or a baseline derived from the live site.
Artifact metadata/logs and fetched native Git objects established the same-run
binding; the independent reviewer did not redundantly download the large
workflow artifacts.

### Same-build public bytes and bilingual scope

Root, `versions/stable/` and `versions/1.8.2/` all identified package 1.8.2,
the accepted package commit and C1 documentation revision above. The native
index had 16 entries, with stable mapped only to 1.8.2. The root was a separate
build; stable and numbered copies had identical retained manifests and exports:

| C1 edition | Native download-manifest SHA-256 | EN entry SHA-256 | RU entry SHA-256 |
| --- | --- | --- | --- |
| Root | `b29b89a497eab83cccf053cef7ba5e15964b9c4581437de817b2b1bb627839ef` | `a1006a7b00cae788a0d48a22fff3fc3d7c320f1ed7f7c38b68cb3d7c9d96b57e` | `2928afecb9e0b1b0abd7f9a8d0b3fd6d1d75c8c885760cc6da7bf3e556b1c647` |
| Stable and numbered 1.8.2 | `3336ede6e4a64d7c9b5b4c959eacacb6cb920e9dbb99ca61b758c39eb32da4e3` | `8b0c1e6ac61c5c5d628840ee4f1d36fe79ac11db7c0cd4270e37166cb8b8e97f` | `86fb520572336c1a7d0077321102cd3d423f19086ed5f8936abb6b9f9c33d7ea` |

| C1 export | Root SHA-256 | Stable and numbered 1.8.2 SHA-256 |
| --- | --- | --- |
| `handbook.pdf` | `32bd2917cc842ea3a085be6146a288e4384fe8434337662053b463949b154c19` | `b3f5913afdeaf95a159cb9e02af33ad0c6427c5712b688084b917754187c4ac6` |
| `handbook.html` | `a27b9854a1de4b400cabc47f5c8e8047ac24c6eb754089ce248574e584ea3044` | `0f133316b18ecd05c43cf6e30e3af887cb4bb4181852252bd5e07d2ff61166f3` |
| `handbook.md.zip` | `07f1119228191ea907e9938d8a491597af5b3bcf5a0844c5d60b3e835c07fe69` | `a738b584d3c17ffeccca6ccd7c6a9e920d1e91d3d9f4254189ed9eeb06e7e5f7` |
| `site.zip` | `533a812829748b26d9833b75da0d12bd8374424a84a650bda8628f6279f55f16` | `05a24c57c4108fa040ab5aa38b6b2bc248a4e84d2e5d022135b432bc6a0acaf8` |

The independent bounded check made **40 HTTPS GETs, all HTTP 200, totalling
40,266,959 bytes**. It matched 12 EN/RU entry/installation pages byte-for-byte,
12 language links/canonicals, nine exact installation-pin checks where commands
occur, six same-language entry-to-installation navigation checks and six search
page byte checks. All three bilingual search indices matched, with 1,132
documents each, `en`/`ru` configuration and Trino documents in both languages.
These are static served-byte/navigation/search-content checks, not interactive
browser execution.

All twelve public export downloads matched the retained hashes. Three PDFs
passed header/EOF checks; three standalone HTML exports had no remote resources;
six ZIPs passed CRC, safe-path, identity and nested chapter/site checks without
extraction or execution. All **4,084** pre-promotion historical edition paths,
including **338** actual `next` paths, retained exact Git mode/type/object identity
and native ancestry. The mutable compatibility `versions/index.html` was
excluded from that immutable-edition comparison.

### Full public-release verifier: F1

[Full verifier 51809169436](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51809169436)
completed **13/13 successful jobs**, with no failed or skipped jobs, for
`v1.8.2`, exact package source `8b3c5b8dfbf9ce3267d7b762fd31943dc865f694`
and `scope=full`. Its workflow ran from main C1 revision
`e6269d2370385525aa1d23bf64271b4e93e67e9c`. All **113/113 recorded steps**
succeeded, including the live documentation step and `quickstart smoke: ok`.
Fresh public identity readbacks before and after that executed step both
identified the same C1 revision.

F1 rechecked the eight public wheel profiles and three actual published images.
Its public container runtime checks were AMD64; the six publisher architecture
cells remain separate evidence. Its documentation step checks the English
stable root/version/quickstart and does not replace the independent bilingual,
same-build metadata/export or retained-history checks above.

### Later evidence revisions

This later C2 evidence update records the accepted C1 checkpoint. Generated
`documentation_revision` always identifies its own actual clean documentation
commit, separately from package source and C1. C1 run results and hashes accept
C1 bytes; they do not self-certify this later source revision. Each later
revision requires its own Pages publication, native retention, same-build public
entry/metadata/four-export checks and applicable full verification under the
[documentation procedure](development/documentation.md) and
[stable plan](development/stable-release-1.8.2-plan.md). Actual later acceptance
is recorded in its run artifacts and external verification report, without
inventing future revisions, workflow IDs or export hashes in this source.

RC2 and all earlier documentation proofs retain their original identities.
These technical checks do not constitute human audit, private-service or native
security-scan acceptance, participant-pilot evidence, dataset/preservation consent or
new transformation activation.
