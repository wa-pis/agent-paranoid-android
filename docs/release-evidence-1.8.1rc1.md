# 1.8.1rc1 release evidence

The signed `v1.8.1rc1` tag targets `ac594195f30df7d6899386be91c226b396b79c13`
(tree `22bf3b4b84777436c32d89295f57028dbf17f697`); annotated tag object
`ac3fc2519323f8ee2beb4a26e2a7eb2a526c30c8`.

[GitHub Release](https://github.com/wa-pis/agent-paranoid-android/releases/tag/v1.8.1rc1),
[PyPI](https://pypi.org/project/agent-paranoid-android/1.8.1rc1/) and all three signed
images were published through [Release](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46477514638),
[PyPI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46479327518) and
[Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46477514702).
Public [artifacts-scope acceptance](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46480962646) passed **13/13 jobs, with no skips or failures**.

## Exact-source gates and independent review

- [ci](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46474653732): passed on the exact candidate source.
- [containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46474653785): passed on the exact candidate source.
- [documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46474653763): passed on the exact candidate source.
- [security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46474653791): passed on the exact candidate source.

[Ubuntu preflight](https://github.com/wa-pis/agent-paranoid-android/actions/runs/46474730108)
passed the complete release gate: **6,222 passed, 26 skipped, 92.25% coverage**.
Skipped tests were not executed. The separate Documentation gate ran the 48
MkDocs-dependent tests absent from that preflight environment; the Linux-only
memory test accounts for the remaining difference from local 6,269/25 results.

[Independent exact-source technical AI review](https://github.com/wa-pis/agent-paranoid-android/pull/731)
recorded 17 closed findings and RC6-S20 approved within explicit limits. Active
GitHub branch/tag and PyPI-environment controls were inspected; private PyPI
administrator publisher settings were not. This is not human or dataset approval.

The [independent artifact audit](https://github.com/wa-pis/agent-paranoid-android/releases/download/v1.8.1rc1/independent-artifact-audit-1.8.1rc1-ac594195.md)
has SHA-256 `98304cfc37197ea82a63d8e4e76fb6968a7151502af1cfcc97f501198fd0cff6`.
It compared actual wheel/sdist bytes to exact source without artifact execution.
All wheel payloads retain 1.8.0 parity after normalizing version.py; the locked
dependency graph is unchanged. The sdist contains the reviewed PAM/zstd/zlib fixes.

## Public artifact identities

Anonymous GitHub and PyPI downloads match the accepted Ubuntu artifacts:

- `agent_paranoid_android-1.8.1rc1-py3-none-any.whl`: `dc419d4c303b39be26ab1fe12f5049afdbbca50c58f7dcf47756d9aa87741cce`
- `agent_paranoid_android-1.8.1rc1.tar.gz`: `352eff1a444f77383014c35059439450212844944437c58a640c861720e2fb77`

| Signed image | Immutable digest |
| --- | --- |
| cli | `sha256:0ed816130f188df86f872829965ad829de60ab2fa381dea1ff99b28af79ba7f4` |
| generator-mcp | `sha256:ce990a819921ab1c4b47feb93427468201cfc2cf89ef6bfd650b42fc951f840f` |
| trino-mcp | `sha256:dfa963de1c8158e1344f9dac49e5e14661cb3a730fb86e5669b4a3d5815a3338` |

Anonymous GHCR manifests confirm `linux/amd64` and `linux/arm64` for each image.

## Documentation and retained boundaries

Candidate EN/RU pages, shared search and four export files passed bounded public
checks. Their identity matches the exact candidate source; export hashes match
the manifest retained at immutable `gh-pages` commit
`94b80bda8109baec4a8165f272f9d3ff71eb93a1`, deployed by the exact-source
Documentation workflow. Root/stable remained on 1.8.0 at that checkpoint.
HTTP/DOM/index checks do not claim browser JavaScript execution.

Application behavior, dependency graph, seeds, privacy/source-access policy and
transformation registration retain 1.8.0 parity. No new capacity campaign, live
database/provider acceptance, manual human acceptance or dataset authorization
is claimed. Historical evidence and ADRs retain their original identities.
