# 1.9.0rc1 acceptance preparation

English · [Русский](ru/release-evidence-1.9.0rc1.md)

**Unpublished acceptance checklist.** This file contains no completed release
acceptance, signed tag, accepted-commit setting, distribution hashes or public
artifact verification. Stable [1.8.2 remains recommended](1.8.2-release-status.md).
See [candidate status](1.9.0rc1-release-status.md),
[release notes](release-notes-1.9.0rc1.md) and the [release process](release.md).

## Source-bound checkpoint

The fetched default development source is `main` at
[`53bc9ecb947e02f300dc5ed73b0a6a16903c5020`](https://github.com/wa-pis/agent-paranoid-android/commit/53bc9ecb947e02f300dc5ed73b0a6a16903c5020),
tree `70dccfad6225f7ea73ceca2ac09305659a02e472`.
Stable comparison `v1.8.2` resolves to
`8b3c5b8dfbf9ce3267d7b762fd31943dc865f694`.
The version/documentation input starts from this source. It changes project
metadata, the package version constant and only the root package version in
`uv.lock`; dependency resolution and upgrades are outside its scope.

The final integrated candidate commit/tree is **pending**. The consolidated
readiness report, complete independent source review, fresh gate links and
artifact identities must bind that exact candidate after integration. Individual
PR checks and historical source-bound reports remain evidence for their own
revisions. None is promoted to final-candidate evidence here.

## Required final-candidate evidence

- [ ] Record the final commit, tree, parent inputs and comparison against stable
  1.8.2; retain all immutable historical reports and open external-evidence tasks.
- [ ] Independently review the complete final source/policy/documentation SHA;
  resolve findings and identify the review as technical AI review where applicable.
  This does not substitute for the separate human security audit.
- [ ] Run `scripts/check_release.sh` on the exact candidate, retaining environment,
  command, elapsed-time scope, test/skip/coverage results and every failed attempt.
- [ ] Verify deterministic generation, validation, CLI/MCP, source-free safety,
  read-only database budgets, privacy boundaries and existing receipt-gated
  transformation contracts with fictional inputs only.
- [ ] Validate strict OpenSpec, generated inventory and strict EN/RU documentation;
  review compatibility, migration, known debt and classified changelog entries.
- [ ] Complete serialized baseline/candidate measurements and the unified readiness
  report. Bind metrics to source/environment and preserve functional equivalence;
  do not infer performance from forecast accuracy or code census.
- [ ] Build wheel and sdist from the frozen source with the recorded toolchain
  and `SOURCE_DATE_EPOCH`; record exact payload inventories and SHA-256 digests.
- [ ] Independently inspect/install those exact distributions in bounded isolated
  environments. Record base/optional profiles, Python versions, wheel/sdist smoke,
  doctor/demo checks, reproducibility/safety results, skips and blocked cases.
- [ ] Require fresh applicable CI, Containers, Documentation, Security and Scorecard
  for the exact RC head; retain links and distinguish PR heads from future main.
- [ ] Run Ubuntu no-publish preflight for that same pushed SHA and retain its
  independently scoped tests, distribution hashes and installed smoke evidence.
- [ ] Publish a reviewable RC PR with exact-source evidence and an explicit
  release/no-release recommendation. A green PR does not authorize its merge.

## Publication boundary

The owner permits version `1.9.0rc1`, local builds/testing and an RC pull request.
Do not create or push a candidate tag, create a GitHub Release, publish packages
to PyPI or publish container images. Do not set `RELEASE_ACCEPTED_COMMIT` or
create a signed acceptance manifest as a substitute for pending evidence.
Any later merge/publication requires its own owner authorization and the
existing exact-source, review, signature and release-gate policy.

The [earlier preparation report](development/1.9.0-preparation.md), previous
release evidence and accepted historical transformation campaigns keep their
original identities and limits. New preparation does not approve any dataset,
grant real database access, issue local preservation consent, activate an
extension, or close human/pilot/Trino provenance tasks.
