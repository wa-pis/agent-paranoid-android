# 1.8.2rc1 release evidence

The signed `v1.8.2rc1` tag targets `a05609d476872f9cd2f40a85863e0317792df1f1`
(tree `68395422ccd5c3a69dcb158d3279ffbf313c6395`); annotated tag object
`882c9a1a7b2d793d97a75c046d5accdbffcda59c`.

[GitHub Release](https://github.com/wa-pis/agent-paranoid-android/releases/tag/v1.8.2rc1),
[PyPI](https://pypi.org/project/agent-paranoid-android/1.8.2rc1/) and all three
signed images were published through
[Release](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48292006185),
[PyPI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48294090206) and
[Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48292006191).
Public [artifacts-scope acceptance](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48294633374)
passed **13/13 jobs, no skips or failures**, on 2026-12-09.

## Exact-source review and gates

[PR #738](https://github.com/wa-pis/agent-paranoid-android/pull/738) merged the
main-based feedback work after independent source and artifact review. Final
main and reviewed head `69b7e42` have identical source trees. Independent
[exact-main source approval](https://github.com/wa-pis/agent-paranoid-android/pull/738#issuecomment-7549156733)
records 386 focused passing tests and regression-scope closure of RC6-S1–S4
and RC6-S7–S19. The
[independent exact-main artifact/control approval](https://github.com/wa-pis/agent-paranoid-android/pull/738#issuecomment-7549531378)
verified 194 wheel RECORD entries, 189 package/resource payloads and all 1,536
tracked sdist files against exact Git bytes, without executing downloaded code.
These are separate technical AI reviewers, not a human audit.

Fresh exact-main gates all passed:

- [CI: Python 3.11–3.15, wheels, dependency profiles and integrations](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48289060265).
- [Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48289060377).
- [Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48289060297).
- [Containers: three targets, amd64 and ARM64](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48289060353).

[Ubuntu no-publish preflight](https://github.com/wa-pis/agent-paranoid-android/actions/runs/48289068933)
passed **6232 tests, 26 skipped, 92% coverage**, then built and checked the
installed wheel and doctor. Optional MkDocs tests absent from preflight ran in
the separate Documentation gate. Skips are not executed evidence. The earlier
local identical-tree gate passed 6,279 tests with 25 skips and 92% coverage; counts retain environment scope.

The signed tag contains the acceptance manifest with these exact-main gates,
reviewers, findings dispositions and Ubuntu artifact digests. Allowed-signer,
version/commit identity and artifact-digest checks passed before tag push and
again in the publication workflows. GitHub reports the main merge signature
valid; the local source reviewer did not possess GitHub's PGP verification key.

## Public artifact identities

Public GitHub/PyPI bytes match the accepted Ubuntu distributions:

- `agent_paranoid_android-1.8.2rc1-py3-none-any.whl` (469518 bytes):
  `d43834c81252fc4f2a31c8a8e4d5edc5f0a62fe684caf8b81f24479a091e49da`.
- `agent_paranoid_android-1.8.2rc1.tar.gz` (3197910 bytes):
  `877b8d64be9ffdb82092d148c760f817d8fbc0c73ae05f5290480cf995220055`.

Checksums, SBOM, GitHub attestations and portable Sigstore bundle were published
and verified. Public installation checks cover base, profiling, parquet, MCP,
Trino, MCP/Trino, OpenAI and all profiles with verified package hashes.

| Signed image | Publicly verified immutable digest |
| --- | --- |
| cli | `sha256:af7c07cfef565376ae34158538eaf1e3f00d5d20997568fba6a9db7c368d8ffa` |
| generator-mcp | `sha256:a727cc4fc5fce3bea19bb168e2edcf19620e8b32e347d281f3ba5c9616f6a007` |
| trino-mcp | `sha256:96b3710397b21529a4730f75d530e8ae78a2e33ec36a570166a82423f781b197` |

Public verification resolves amd64/ARM64 manifests, verifies GitHub provenance,
SBOM and keyless Cosign signatures, then pulls and runs hardened health checks.

## Scope and limits

The candidate adds fictional three-table onboarding/SQLite rehearsal and
Bookworm glibc/util-linux security updates for CVE-2026-136270 and
CVE-2026-53613. Production Python changes only the version constant relative
to the main 1.8.1 baseline; third-party locked dependencies and workflow
permissions remain unchanged. Seeds, SQL/read-only access, privacy, dataset
approval and transformation activation boundaries retain their accepted scope.

RC6-S20 is approved within independently observed GitHub-side control limits:
active signed-commit/strict-check/PR-thread and immutable-tag protections, with
no ruleset bypass actors. Main requires zero approving reviews. The GitHub
pypi environment permits main/v* and admin bypass, without a reviewer gate.
Private PyPI administrator/Trusted Publisher settings were not independently
inspected. No control was weakened for this release.

Stable 1.8.1 remains recommended and its catalog pointer is unchanged. Candidate
EN/RU documentation lives at versions/1.8.2rc1; later guide revisions have their
own documentation commit. The cited 13-job run verifies artifacts; it does not
claim browser JavaScript execution or a full later documentation revision.
Independent human audit, participant ETL pilot, large relational capacity and
competitor comparison remain open. Historical benchmarks retain their original
source identity. The native security-scan identity issue remains unresolved;
these technical AI reviews do not claim a completed native scan or formal
anonymity, enterprise readiness, live-source acceptance or dataset permission.
