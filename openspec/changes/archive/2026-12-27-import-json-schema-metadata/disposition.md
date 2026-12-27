# Disposition: Merged development; package release remains separate

Recorded 2026-12-27 (Europe/Samara), against fetched default main
`91e86dd5f460c8e80e2cec128bdf3c96fa3ef32f`. This reconciliation adopts the
bounded JSON Schema importer delivered in [PR #815](https://github.com/wa-pis/agent-paranoid-android/pull/815)
as a source-development contract. It does not publish or accept a package.

The reviewed head `2ebc8c622c1222ce96dea3c41478bb4eacb79456` and merge
`f45035920c4d4bc372728ff5543eed6e1a65f790` share tree
`fce3792bdad3c796176b28661aac0e7aef1a781d`. Independent agent resolution review
closed both confirmed P2 findings on that final head. Its 51 successful checks
and five conditional release/publication skips are distinct from the five
successful post-merge workflows. The corrected local release-check script
passed 7,745 tests, with 34 skips and 92.88% coverage; its success is source
verification, not product publication or installed-artifact acceptance.

Normal OpenSpec archival integrates all four requirements and sixteen scenarios.
Only phase prose is normalized in the canonical baseline: proposed/future
implementation language becomes the already reviewed development behavior.
The [reconciliation and compact manifest](https://github.com/wa-pis/agent-paranoid-android/blob/main/docs/development/json-schema-import-baseline-review.md)
retain complete requirement-body hashes, each explicit normalization, exact
delivery links, original file identities and the remaining limitations.

All four original proposal/design/tasks/delta files retain their bytes and modes.
The two unchecked historical task lines remain unchanged. The applicable
source-delivery CI/coverage/release-script gate and complete baseline
reconciliation are closed by the evidence above and this separate disposition.
Product-release acceptance is not silently folded into that closure: published
stable 1.8.2 does not contain this command. Any future package or candidate still
needs its own authorized version, exact-source review, build and artifact gates.

The accepted scope remains one bounded local metadata-only JSON Schema 2020-12
CLI, a reviewable DatasetSpec candidate and separate source-free generation.
Ordinary DatasetSpec scalar coercion is explicit; strict raw JSON Schema instance
validation, optional/nullable/nested/reference support, SQL DDL and Python/MCP
exports are not added. No runtime, budget, dependency, activation patch,
registration, source access, preservation authority, receipt, dataset approval,
version or release changes with this bookkeeping. Agent reviews are not human
audits or participant pilots. Other evidence-dependent changes remain open.
