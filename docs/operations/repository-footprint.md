# Repository Footprint

Local read-only diagnosis on 2026-12-08, HEAD `26af6904`, development branch
`codex/1-6-parquet-typed` with pre-existing uncommitted changes. This is not a
measurement of remote main or an installed release.

| Observation | Result |
| --- | ---: |
| Git packed objects (`git count-objects -vH`) | 383.52 MiB |
| Local `.git` directory (`du -sh .git`) | about 396 MiB |
| Distinct reachable `site.zip` blobs across local refs | 107 |
| Their summed uncompressed Git object sizes | 589,389,881 bytes (about 562 MiB) |

The largest reachable blobs are generated documentation ZIPs under `downloads/`
and `versions/`. This establishes a contributor to history growth, not its exact
packed disk share: Git compression/deltas mean raw sizes cannot be subtracted
from pack sizes. Other blobs also contribute. Local refs can include publishing
history; these figures do not imply those archives are in the Python package.
No wheel/sdist files were present under `dist` during the initial diagnosis.
The later local-build measurement is recorded below; installed footprint remains
unmeasured.

## Reproduce The Diagnosis

```bash
git count-objects -vH
git rev-list --objects --all | \
  git cat-file --batch-check='%(objecttype) %(objectname) %(objectsize) %(rest)' | \
  sort -k3nr | head -20
```

Review the publishing workflow and supported version-download requirements
before changing retention. Prefer avoiding repeated generated ZIPs in future
Git commits, using release/hosting artifacts where existing download contracts
can be preserved. Measure a prospective policy on a disposable clone first.
History rewriting is not part of this change; it requires coordinating branch
protection, deployment, old links and existing clones.

## Historical Retention Decision

The 1.5.0-based checkout's `.github/workflows/docs.yml` builds `site/` in CI,
keeps its `documentation-site` Actions artifact for seven days, and deploys a
Pages artifact. It does not commit `site.zip` or push a publishing branch.
Retain this artifact-based policy; no workflow change is needed for this path.
Keep historical version downloads and Git refs intact until their consumers and
hosting configuration are reviewed separately. The historical ZIP inventory
does not show that the current deployment workflow still creates those blobs.

## Current Main Baseline

The 2026-12-09 review uses main `13bafa312` (1.8.1). Its documentation workflow
retains build, mike-state and verified-site artifacts for 90 days, and failed
deployment diagnostics for 14 days. After verification it preserves native mike
state on `gh-pages`; versioned downloads are an existing supported contract.
The old seven-day/no-publishing-branch description above applies only to the
historical checkout. This review changes neither retention nor publishing.
Do not delete historical downloads or rewrite refs based on the old diagnosis.

## Built Distribution Sizes

Local Hatchling build on 2026-12-08, using this dirty development checkout and
its declared build configuration (not a published-release measurement):

```bash
.venv/bin/python -m hatchling build -t wheel -t sdist \
  -d /private/tmp/apa-footprint-dist
```

| Artifact | Bytes |
| --- | ---: |
| `agent_paranoid_android-1.5.0-py3-none-any.whl` | 282,635 |
| `agent_paranoid_android-1.5.0.tar.gz` | 5,597,916 |

These build artifacts are far smaller than Git history. Installed footprint,
optional dependencies and historical release distributions were not measured.

Artifact SHA-256 fingerprints of that local build:

- `agent_paranoid_android-1.5.0-py3-none-any.whl`: `c8c419f91be5fce142f4819f57653b11a26e1b07dbae79b61830452fd3f92afe`
- `agent_paranoid_android-1.5.0.tar.gz`: `fde700ea665bd03ba0513a82637da7985528c9b297862ee901d8370290221f16`
