# Corrective release 1.8.1

## Why

Publish the reviewed container PAM/zstd/zlib security corrections and EN/RU
documentation fixes without changing synthetic generation or safety policy.

## What changes

- Accept 1.8.1rc1 under the existing exact-source release gates, then promote
  the same runtime to 1.8.1 with version and documentation changes only.
- Retain fixed shared-runtime packages, fail-closed version assertions,
  vulnerability scans and hardened workload checks for all three images.
- Verify public PyPI distributions and signed dual-architecture GHCR images
  before advancing the stable documentation catalog.

## Scope and boundaries

No application-runtime, dependency, source-adapter, seed, SQL, privacy or
transformation activation changes. No new dataset authorization or manual
acceptance claim. Historical evidence and ADRs remain unchanged.
