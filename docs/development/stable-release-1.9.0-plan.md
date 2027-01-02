# Stable 1.9.0 release plan

Updated 2027-01-02. **Stable preparation authorized; publication not authorized.**
The owner selected the publicly verified RC3 for version/documentation-only
promotion. Stable 1.8.2 remains recommended; catalog, public installation pins,
root/stable/default and published aliases remain unchanged during preparation.

## Selected baseline and fixed scope

| Identity | Value |
| --- | --- |
| Accepted signed tag | `v1.9.0rc3` |
| Tag object | `15fa6784a599bb7300107ea41f1d5dc23dbadced` |
| Accepted package source | `2059d8a58045b148a0f4d2fc82295ffc83e44974` |
| Accepted package tree | `77f441cb85dc45f6951f58443f0cb7c580b1d63a` |
| Freshly fetched main / preparation base | `03f1929a36f67fbd02fb3e4f041724054d8040e6` |
| Separate published RC3 documentation revision | `03f1929a36f67fbd02fb3e4f041724054d8040e6` |

RC3 [status](../1.9.0rc3-release-status.md) and
[evidence](../release-evidence-1.9.0rc3.md) bind signed acceptance, source,
Ubuntu distributions, installed acceptance and public packages/images/docs.
The separate documentation checkpoint passed
[full verification](https://github.com/wa-pis/agent-paranoid-android/actions/runs/53184695911).
Its receipts retain their original identities and do not accept stable bytes.

The stable preparation branch starts from the fresh main above, separately
from strategic planning and product documentation improvements. No open
refactoring/dependency PR is selected. `BLOCKED_STABLE-DOC-GUARD-1` is already
corrected in accepted RC3 (#868/#869); no further executable guard change is
eligible here. Cosmetic release documentation alone does not require another RC
under the existing [version-only exception](../release.md).

## 1. Classify the complete promotion diff

Compare every hunk directly with signed `v1.9.0rc3`, including the sixteen
post-candidate factual documentation paths merged by #870:

```bash
git diff --name-status v1.9.0rc3 HEAD
git diff v1.9.0rc3 HEAD
```

Eligible hunks are root project version in `pyproject.toml`/`uv.lock`,
`__version__` in `src/test_data_agent/version.py`, release-status classifier
only if needed, changelog/release notes/status/evidence, paired release-facing
notices/navigation and release-planning metadata. File membership alone is
insufficient: classify actual content. Dependency records/hashes, entry points,
build, workflows/containers, schemas, fixtures and runtime/policy remain RC3.
Existing tests need no change unless the narrow version-only assertion
exception in release policy actually applies; no test scenario or runtime/safety
assertion may change.

A new functional defect, executable change, dependency or public-contract
change stops this composition. Keep it separate and qualify a new numbered RC
only when the existing release policy requires it. Do not mix the open
refactoring queue, onboarding corrections or future 1.10.0 functions into stable.

## 2. Qualify source and distributions

Freeze a focused signed preparation commit after focused checks. Retain
external receipts instead of changing its source to embed its own SHA/results.
Run the full `scripts/check_release.sh` once for that unchanged head: Ruff,
mypy, compilation, licenses/compatibility, direct safety boundaries, full
pytest/coverage, resource budgets, schema freshness and seeded smoke. Also run
strict MkDocs and all strict OpenSpec validation. Keep failed attempts and
diagnose them; do not silently retry or relabel historical candidate proof.

Build wheel and sdist using the exact frozen commit epoch. Independently compare
their tracked payloads, metadata, RECORD and dependency graph with source.
Execute clean installation, official stable 1.8.2 upgrade, applicable supported
profiles, CLI, Python API and real local MCP on fictional inputs. Record actual
environments, commands, reproducibility scope and failures. Candidate hashes
cannot qualify stable distributions. Reuse sufficient unchanged-SHA evidence
within its actual scope, without duplicating expensive gates for reporting.

Create a separate draft release PR and obtain independent exact-SHA complete
source/policy/artifact review and green applicable CI. This task authorizes
preparation and the release PR; do not infer publication authority. A future
authorized merge needs head/merge identity binding and fresh final-main CI,
Containers, Documentation, Security and Scorecard evidence. The no-publish
Ubuntu preflight may qualify an exact reachable preparation SHA but a head run
does not replace final-main acceptance:

```bash
gh workflow run release-preflight.yml --ref main --field commit=<exact-reviewed-sha>
```

Retain the actual Ubuntu wheel/sdist, sizes, SHA-256, epoch and run URL, inspect
their source binding and run applicable actual-artifact installed acceptance.
Technical AI review is labelled as such; it does not close a human-audit task.

## 3. Decision and future publication boundary

Report local technical readiness separately from final-main/publication GO.
Any blocking defect, disallowed hunk, missing exact-source/artifact review,
required gate or installed acceptance is NO-GO. A separate owner publication
decision remains mandatory. This preparation does not update
`RELEASE_ACCEPTED_COMMIT`, create a public tag/Release, upload PyPI or publish
release containers.

After the separate authorization and complete final-main gates, prepare the
existing schema-1 signed annotated manifest binding exact stable main/tree,
eighteen RC6-S1–S4/S7–S20 finding dispositions, scoped approvals, actual Ubuntu
distribution names/hashes and four named gate keys (CI, Containers,
Documentation, Security). Record Scorecard separately. Never manufacture human
approval, private PyPI control inspection or dataset consent. Read back the
accepted-commit control, validate signature/manifest and tag identity, and
publish immutable `v1.9.0` only from accepted main. The tag build must reproduce
accepted Ubuntu bytes before publication. Verify actual GitHub/PyPI assets,
attestations, SBOM, source-bound signatures/provenance and all three multiarch
images, then run artifacts-scope public verification.

## 4. Future stable documentation checkpoint

Only after stable artifact verification, prepare a separate independently
reviewed documentation revision and update the stable-only catalog with the
actual package commit and verifier run. Follow [native mike publication](documentation.md): deploy, verify served identities, retain matching native
state, compare EN/RU entry/navigation and all four exports with that retained
build, preserve historical versions and the existing next state, then run the
full public verifier. Advance stable/root only at this stage; do not create an
extra default alias or run `mike set-default`. Each later documentation revision
has its own applicable acceptance. No preparation document claims these future
steps succeeded.

## Remaining evidence and product priorities

The owner paused metric-only deep refactoring on 2027-01-02. Historical LOC,
Radon and F/E measurements remain unchanged and unmet targets are not marked
achieved; these metrics are advisory, not stable-release completion gates.
Targeted maintenance remains possible for confirmed defects, security risks,
measured bottlenecks, substantial support cost or an agreed feature obstacle.
CI, security, independent monitoring and release gates remain active.

The seven current OpenSpec items retain their individual disposition pending
baseline reconciliation. Human security audit, actual external ETL pilots and
external Trino/profile provenance cannot be supplied by AI or fictional tests.
Their absence must be disclosed honestly; do not silently make them completed
or invent a new release waiver. No preservation approval, real-source access or
new transformation activation is granted.

## Historical RC2 planning evidence — retained, superseded as active baseline

The following text retains the earlier RC2 measurements and identities as
history. Its references to a current base/future selection are relative to that
earlier checkpoint; the active RC3 table and steps above take precedence.


| Identity | Value |
| --- | --- |
| Accepted signed tag | `v1.9.0rc2` |
| RC2 tag object | `5e800b21174db5a434bb7892ce1fcbf48bf42734` |
| Accepted package source | `7cc406b3481a0d0dc915b5b1aecd23410db7321d` |
| Accepted package tree | `8b5edeeffaa7d5738f45f42cf4ba6798c46f06de` |
| Current preparation base, freshly fetched main | `94c95f4f7ddcd8525e6ad6dacc87d02c76898b0f`, PR #867 merge |
| Published RC2 documentation revision | `301a07f67d7a430d08580efe661ddcae46b34ed9`, separate from package source |

The [candidate status](../1.9.0rc2-release-status.md) and
[release evidence](../release-evidence-1.9.0rc2.md) record completed exact-source
review, five main workflows, Ubuntu preflight and 22 installed-artifact profiles
with 220 successful commands. The schema-1 signed tag binds the accepted
source, scoped finding dispositions, technical AI approval, four main gates
and actual Ubuntu distribution hashes. These are RC2 results, not stable gates.

[Release 52911702508](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52911702508),
[Containers 52911702298](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52911702298)
and automatically dispatched [PyPI 52913027745](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52913027745)
succeeded. Actual public distributions match the signed Ubuntu hashes; their
portable source/tag-bound attestations passed. The
[artifacts verifier 52915732559](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52915732559)
passed 13/13 jobs with its documentation step intentionally skipped. The later
[full verifier 52919205257](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52919205257)
passed 13/13 including that step. These are distinct scopes, not two executions
of the same documentation gate. Public image workloads ran on AMD64; the
separate pre-publication target/platform gates supply ARM64 runtime evidence.

[Documentation PR #857](https://github.com/wa-pis/agent-paranoid-android/pull/857)
merged at the documentation revision above with its independently reviewed tree.
Applicable PR/main CI and the separate deployment, verification and native
retention jobs passed. The
[Documentation run 52918396531](https://github.com/wa-pis/agent-paranoid-android/actions/runs/52918396531)
produced the retained build. Independent verification compared EN/RU candidate
pages and all four exports with that build, checked all 274 Markdown source
files against exact documentation revision, and verified the whole retained
workflow ZIP against its API digest. Embedded identities, root/stable retention
and the `next` mapping were checked separately. The durable publication bundle
`publication-rc2-main-7cc406b3` and its independently verified archive retain the
actual receipts; the earlier qualification archive remains unchanged.

The package remains bound to `7cc406b3481a0d0dc915b5b1aecd23410db7321d`, not the
later documentation commit. At the RC2 publication checkpoint, the difference
from RC2 was PR #857's fifteen documentation/metadata paths. The current base
also includes PR #867's [OpenSpec reconciliation](1.9.0rc2-openspec-reconciliation.md)
and its reviewable baseline/status metadata: the complete RC2-to-`94c95f4f7`
base comparison has 21 documentation/metadata paths. New RC3 guard/version
changes follow that base and require their own candidate review. Every hunk in an eventual stable
composition must still be classified. That recheck did not complete the six
proposals or their missing numerical/external evidence. Published RC1 and its
[original evidence](../release-evidence-1.9.0rc1.md) remain historical; neither
RC1 nor earlier RC2 feature-head receipts are relabelled as final RC2 or stable
acceptance.

Retain the accepted DDL/JSON Schema import, generation, profiling, validation,
resource, privacy and transformation boundaries. The refactoring developed in
#838–#840 and integrated through #845 is already accepted in RC2, together with
#844's three test repairs. No further feature, refactor, dependency upgrade or
changed activation belongs in stable promotion. RC2 approvals, Ubuntu hashes,
installed results and public checks retain their own source/artifact identities;
never reuse them as stable acceptance. Broader production-code reduction goals,
larger relational measurements and other next-cycle work remain open; they are
separate from promoting an unchanged accepted runtime. A reproduced
release-blocking defect still stops promotion.

The future stable checkpoint remains entirely pending: no stable SHA/tree,
five exact-stable main gate results, fresh Ubuntu hashes or installed-artifact
matrix, independent stable approvals, explicit stable publication grant,
stable artifacts/full verification or stable documentation checkpoint has
been recorded by this plan.
