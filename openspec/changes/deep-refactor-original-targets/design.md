# Design: preserve semantics while reducing repeated implementation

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
