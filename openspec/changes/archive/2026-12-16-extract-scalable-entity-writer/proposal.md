# Extract scalable per-entity streaming writes

## Why

The next scoped debt item after local schema/privacy/normalization deadline work
is the 166-line `io.scalable.generate_scalable_bundle` coordinator. Its entity
loop combines file/format lifetime, batch consumption, limits, relational checks,
statistics and progress with bundle metadata/publication. No behavior defect or
capacity improvement is claimed. Freshly fetched `origin/main` is
`31ed9b3595c7da1f8255b05acfc225af82bbdc38`; the reviewed 46-path local candidate
is preserved byte-for-byte before this new internal delta.

## What changes

Extract one-way `io.scalable_writer` ownership of per-entity CSV/JSON/Parquet
writing, batch consumption and resource closure. Use typed invocation-local
state to retain cross-entity counters and exact accumulation order. Pass the
original budget, live batch factory and narrow resource inputs explicitly.
Keep scheduling/process pools, public entry/result, report/metadata creation,
staging identity, publication/rollback and completed notifications in
`io.scalable`. Preserve the existing `_LimitedWriter` class identity and JSON
row-limit override through the coordinator.

## Scope and evidence

This follows ADR-0003/0005/0014/0015 without changing their decisions. Public
signatures, fixtures, seeded dataset bytes, privacy/validation, limits, progress
cadence, callback ordering and cleanup remain unchanged. Internal ownership is
not a new public API. No source/database/provider access, activation, dependency,
version, release or resource-ceiling change. Add direct boundary/architecture
and failure-after-worker-start tests; retain existing publication/rollback tests.
Compare the frozen carry and candidate, distinguishing real volatile timing/RSS
statistics and their manifest digest from deterministic artifact content. Use
controlled clocks/task timings for whole-artifact identity. Full local gates and
independent review precede local completion; remote delivery/archival stay open.
