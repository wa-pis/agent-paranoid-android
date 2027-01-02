# Design: preserve semantics while reducing repeated implementation

Current disposition 2027-01-02: the techniques below are historical/conditional,
not an automatic implementation queue. The metric-driven program is paused;
targeted work requires the practical-need criteria in `openspec/project.md`.
Measurements and prior independent evidence remain unchanged.

Use the existing package owners and dependency direction. A shared helper belongs
below both callers, receives explicit inputs and retains source-specific checks
at the adapter. Do not replace small, meaningful typed adapters with a generic
framework merely to change clone counts. Characterize differences before merging
similar-looking implementations.

First increment: shared PostgreSQL/Trino environment parsing. Compare unset,
empty, whitespace, explicit/JDBC precedence, normalization, invalid boolean,
configuration error and lazy-secret behavior across both adapters. Preserve their
exception classes and messages. No database or optional driver is required.

Subsequent increments require their own file claims and evidence. Candidates are
shared aggregate normalization and coherent high-complexity policies; these are
investigations, not promises of measured savings. CLI parser work overlaps draft
#756 and must not be duplicated without resolving ownership.

Relational capacity preflight is a metadata-only phase, separate from allocator
actual-key validation. Keep precedence, empty declarations, RNG state, ordinal
bounds and every checkpoint/work charge. Record any increased LOC/total CC
alongside the F-bucket reduction.

Shared SQL normalization owns counts and numeric shape only. PostgreSQL YES/NO
metadata and strict query booleans remain explicit adapter callbacks, alongside
diagnostic labels and distinct all-null temporal policy. Sign, prevalence and
magnitude errors retain their ordering. Add no query or source-row read.

Detached-exception consolidation replaces only identical miniature
raise/catch/context-clear/reraise blocks. A typed helper accepts an already
created value-free exception. It must clear ambient caller context; `from None`
alone is insufficient. Preserve classes/args/cause/suppression, outer exception
filters, cleanup and limit propagation. Fresh executable error-chain evidence
and independent exact-composition safety review remain required.

Per-entity capacity forecasting has a typed metadata boundary returning one
`EntityCapacity`. Keep global admission, sorted identifier-list cardinality,
relationship context and final aggregation in the coordinator. Construct each
result before inspecting the next entity. Preserve field-width and arithmetic
order, wide-value and int64 scans even in logical mode, zero-row behavior and
known/unknown physical-layout decisions. Add no generation, budget, RNG or I/O
dependency. Report the extraction's increased LOC and total CC alongside its F
reduction. Comparable timing waits for verified resource availability; an
unidentified active process is not permission to benchmark concurrently.

The audit uses `scripts/audit_package.py` with Radon 6.0.1 and
`scripts/inventory_imports.py`. Keep the production package scope, physical-line
definition, nested-function handling, class exclusion and import modes identical
to the historical measurements. Report net whole-package totals including new
helpers; do not report the reduction of one old function as a total CC reduction.

Only executable evidence closes implementation tasks. Full-suite coverage and
resource/performance acceptance remain separate from a focused unit-test PASS.
Unchanged bytes may reuse existing evidence with an explicit identity binding;
changed source needs fresh applicable gates. No benchmark runs overlap tests,
builds or other measurements. Historical main21e qualification remains immutable.
