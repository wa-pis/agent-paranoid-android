# 1.8.1 release evidence

Stable 1.8.1 is published on [GitHub](https://github.com/wa-pis/agent-paranoid-android/releases/tag/v1.8.1)
and [PyPI](https://pypi.org/project/agent-paranoid-android/1.8.1/), with three signed
multi-platform GHCR images. Public
[artifacts-scope acceptance](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46501347627)
passed **13/13 jobs, with no skips or failures**.

The signed `v1.8.1` tag targets `4f3663ce2f6442def57f47185ed47c48cb545af8`
(tree `f41e5b73f0c9df9e89dd6f4266f6396c20f68b59`); annotated tag object
`253acb2fd94686f56f2c219f895c019cd56edb58`.
Publication completed through [Release](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46486959654),
[PyPI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46489267972) and
[Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46486959750).

## Promotion and exact-source gates

This version/documentation-only promotion retains the
[publicly accepted 1.8.1rc1 runtime](release-evidence-1.8.1rc1.md), including the
shared Bookworm PAM/zstd/zlib fixes and EN/RU documentation corrections.
Application code, dependencies, seeds, privacy/source-access boundaries and
transformation registration retain the accepted candidate's behavior.

Exact-source [CI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46484239807),
[Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46484239897),
[Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46484239725) and
[Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46484239997)
passed. The [Ubuntu preflight](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46484246427)
passed the complete release gate: **6,222 passed, 26 skipped, 92.25% coverage**.
Skipped tests were not executed; no live database/provider acceptance is inferred.
The separate Documentation gate covered the MkDocs-dependent tests omitted
from the preflight environment.

[Independent exact-source technical AI approval](https://github.com/wa-pis/agent-paranoid-android/pull/732)
was renewed for the exact stable main SHA at 2026-11-30 18:26 UTC by
`codex-independent-release-scope-1.8.1`, with no authorship. Seventeen findings
remain closed; RC6-S20 remains approved within explicit limits: current GitHub
protection/environment settings were inspected, while private PyPI administrator
publisher settings were not. AI review is not human or dataset approval.

## Artifacts

Accepted Ubuntu preflight SHA-256 and sizes:

- Wheel: `4f019ce898c9a7073f915e592dcfe149ce353e13e4489b2ee2bf55e596877003` (469,334 bytes)
- Sdist: `2dca01cf973176924fc7284de01cf88ad2b2e494f62153615ef2f2b25833e007` (3,097,879 bytes)

The public verifier matched GitHub assets and PyPI distribution metadata to
these accepted hashes, and installed the exact hash-bound public wheel.
The [independent artifact audit](https://github.com/wa-pis/agent-paranoid-android/releases/download/v1.8.1/independent-artifact-audit-1.8.1-4f3663ce.md)
has SHA-256 `3168684622ee6b4d3bf2874ecbb462ad0099659d62e81d2e405785b22d31be04`.
It checked the actual Ubuntu archives against exact source, including metadata,
RECORD hashes and normalized RC/baseline payload and dependency parity, without
executing artifact code. Public installed checks are a separate finite scope.

The separate [independent public-byte audit](https://github.com/wa-pis/agent-paranoid-android/releases/download/v1.8.1/independent-public-artifact-audit-1.8.1.md)
has SHA-256 `b4db35ad2b26770789af35afe72688b95b0fff79fdd2b332b25bcd9fffb80ebd`.
It anonymously matched both GitHub/PyPI distributions to the signed manifest,
checked exact-source contents and metadata, and independently verified portable
provenance against the exact tag, workflow and source SHA, without execution.

| Signed image | Published immutable digest |
| --- | --- |
| CLI | `sha256:67cb927f34a0d0214164c4a704480507f13570ff6812f0348164b7c699404c2d` |
| Generator MCP | `sha256:a4577ba3a4cebd3a61e47da6eef19fd38138b7764fc577aff6b78d1fdbb7d8f5` |
| Trino MCP | `sha256:43a13e29e9ba2f569aefe2ab7d41f7b4563a894af0fb7105e3db131034d68c5a` |

## Finite public acceptance scope

The artifacts verifier checks GitHub/PyPI distribution identity and hashes,
portable Sigstore provenance, public wheel installation, upgrade from public
0.12.0, installed payload, doctor/demo, the fictional source-free agent approval
route and audit-log verification. Its eight installation profiles are `base`,
`trino`, `mcp`, `mcp-trino`, `parquet`, `profiling`, `openai` and `all`.
These are smoke routes, not exhaustive option combinations.

For each GHCR target it verifies AMD64/ARM64 manifests, the tag-bound Cosign
signature, provenance and SBOM, then pulls AMD64 and checks the package version,
non-root identity, health configuration and hardened network-isolated health.
The exact-source Containers gate separately exercised installed workloads on
both architectures and retained blocking image scans.

Public acceptance completed with **13/13 successful jobs, no skips or failures**.
Anonymous GHCR manifests independently confirmed both architectures and the
`1.8`, `1` and `latest` aliases matching each exact `1.8.1` digest.
No historical 600-route campaign, new capacity measurement, live source access,
manual human acceptance or dataset approval is claimed.

## Documentation and retained boundaries

The stable catalog advanced after artifacts-scope acceptance. Documentation
revision `eba71285b941191f3c9e1f318a18a3c5ba43c855` then passed
[build, deployment, public verification and native-state retention](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46502910961).
[Full-scope release acceptance](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46503549832)
passed **13/13 jobs, with no skips or failures**, including the public
documentation step. The workflow head is that documentation revision; its
verified package remains the exact signed stable source above.

Independent HTTP/DOM checks passed for 27 HTML pages and three shared search
indexes across root, `versions/stable/` and `versions/1.8.1/`: EN/RU controls,
page/edition language links, current container guidance and historical search
exclusion. Browser checks also confirmed the home language switch, rendered
EN/RU navigation, live `zlib` search in both languages and the stable landing.

All four downloads passed at each of those three roots against their own
immutable retained manifests at native-state commit
`22caa677f50c8de55ec8c2842082f194406746a3`. The compatibility root and mike edition
are separate builds and legitimately have different export hashes. Six retained
1.8.0/1.7.1 entry-page/identity resources kept their pre-release hashes; this
sample does not claim independent comparison of every historical byte. The
Documentation workflow separately passed native-state retention.

These initial acceptance results retain their exact documentation revision.
Later documentation corrections and evidence updates carry their own generated
`documentation_revision` and are checked by the Documentation workflow; they do
not relabel the package source or historical campaigns.
Historical evidence, ADRs and benchmarks retain their original source/artifact
identities. Publication grants no new transformation activation or data access.
