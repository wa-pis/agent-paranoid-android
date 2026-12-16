# Independent schema-deadline review

Recorded 2026-12-16. Source base: `26bf4e65697aa08015ae33fe50a1282d464fee2f`.
The candidate is an uncommitted tree, not a new Git commit or release. The file
hashes below bind this finite review to the actual bytes examined.

## Scope and independence

The reviewer authored none of the three changed runtime modules, schema-deadline
regressions, new `bound-schema-validation-deadlines` proposal or schema-specific
operational guidance. Review covers those files and the new schema-deadline
section of `docs/development/roadmap-2027-debt-review.md`. The reviewer authored
earlier archival bookkeeping; those sections and archival documentation tests
are excluded from this self-review and have a separate independent audit.

## Findings and enforcement

No remaining correctness, compatibility or safety findings were identified in
this scope. Schema traversal checks entry/completion, entity-name preparation,
unexpected and expected entities, field policy preparation, rows, primary keys
and cells. Checks precede malformed-row, missing-entity and nullable-cell
continuations. A deadline reached during a type predicate is rejected at the
next cooperative checkpoint, including the final-cell completion boundary.

Both reconciliation call sites and batch final schema validation forward the
same invocation budget. The helper allocates its bounded default only when its
optional budget is absent. Schema calls `check`, preserving the caller clock and
existing native/business-rule counter; it adds no rule-work charges. Existing
validation settings, error order with sufficient time, prepared predicates,
caller data and seeded results remain compatible. Public exports, CLI/MCP
registration, receipt authority and publication ownership are unchanged.

AST comparison confirms that removing only the new schema-call budget keywords
restores the complete previous reconciliation and batch module ASTs. All nine
other schema helper function ASTs are unchanged. The new helper keyword is an
internal interface addition; public contract fixtures passed unchanged.

## Independent frozen old/new evidence

A separate harness loaded saved source from the exact base and frozen candidate
modules. It performed **1,000 ample-budget old/new comparisons with zero
mismatches**:

- 168 direct schema cases and 672 public validation reports across seven field
  types, nullable/required cells, native/text/invalid/null values, row counts,
  schema-report settings and fail-fast settings;
- six malformed/missing/extra/entity/duplicate-key schema cases and six matching
  report cases, preserving ordered diagnostics;
- 140 successful seeded generations across seven types, all five generation
  modes, optional report settings and two bounded row counts;
- eight successful multi-input executions across CSV, Parquet, frozen PostgreSQL
  and frozen Trino snapshots, with one/two synthesis references per source.

The comparisons check report/result fields, generated values, all batch result
fields and output byte digests. Existing rule counters match and direct schema
checks leave a precharged counter unchanged. Caller data and specifications
remain unchanged. All material is fictional and bounded; no database reconnect,
live provider, operational receipt or dataset approval is involved.

Four additional controlled-clock probes independently verify the intended change:
wide/long twelve-cell cases expire in the first predicate and change from twelve
checks with eleven starting after expiry to one check with none starting late;
a last-cell expiry now refuses at completion; expiry at the sixth wide-row cell
stops after six checks rather than continuing through twelve. These are
intentional earlier refusals, not old/new trace equality.

## Executed focused checks

The reviewer independently ran the two frozen budget-regression files together
with schema equivalence, combined generation validation, normalized values, CSV
validation reuse and public contract fixtures: **173 passed**. Ruff passed for
all three runtime files and both changed test files. The new source/batch tests
cover all four fictional source formats, arm batch-final expiry only after both
sources complete, assert exact caller identity and verify that the temporary CSV
publication refusal leaves no destination.

The reviewer also read the author's complete project-gate log: **6,546 passed,
25 skipped, 92.46% coverage**, ending with successful release checks. The reviewer
did not independently repeat that complete suite. All three runtime and both
budget-test file hashes remain unchanged from the reviewed freeze.

## Final documentation rereview

The final local-verification record, task list and new schema-deadline debt
section accurately distinguish completed local implementation/checks/review from
the one remaining remote-delivery task. The current inventory matches its
generator exactly: six active changes, with eight local tasks complete and only
remote delivery open for this change. Copying this report adds a detected
evidence filename, so that generated inventory must then be refreshed.

Post-copy documentation, archive/inventory, strict MkDocs and OpenSpec checks
are still pending at this review checkpoint. They are separate bookkeeping
validation and are not claimed as already passed here.

## Limits and remaining gates

This is schema-specific cooperative deadline enforcement. Existing normalization
and privacy traversal remain intentionally outside scope; no hard CPU, peak-RSS
or universal inner-loop interruption guarantee is made. The change adds no
source access, action, resource ceiling, dependency, receipt issuer, approval,
registration, activation, release or dataset authorization. Test publication
uses bounded temporary fictional locations only. Remote CI and reviewed merged
delivery remain open until separately completed and recorded; this change stays
active. Final byte changes require corresponding review of their affected scope.

## Reviewed full-file SHA-256 values

For the debt review, the hash binds the entire file while the review scope is
only its new schema-deadline section; archival authored sections are excluded.
The report itself is excluded to avoid circular hashes. Generated inventory
facts were independently checked above; its evidence list changes after the
report is copied.

| Repository path | SHA-256 |
| --- | --- |
| `src/test_data_agent/validation/schema_validator.py` | `5e69972986dcce6ed46a17494d0a1a7b1de4aeb904e64be677b97dd49574dba3` |
| `src/test_data_agent/validation/reconciliation.py` | `77d9145beca6a85c46ed5ad1ddfaa236125fbeae79180d103b3fa90675a58227` |
| `src/test_data_agent/io/transformation_batch.py` | `cbc5f37e573556d9ac8f0b07013a3777f423a2a87d1d8bfee221e15e6a31fac6` |
| `tests/test_schema_validation_budget.py` | `6701f5f6b6986a531a268c2663e949b1d1bec6cbe499af7cd64e15b646d19ffa` |
| `tests/test_transformation_final_validation_budget.py` | `f3b1cf20bae71aaa5d24289d6ce604f2a6a730334222c815b4df0e47f85d3420` |
| `CHANGELOG.md` | `c7bb0c6ff1d58501555d4d5b4ba215e8859cbbe9692a7de87766420bf7ffca2b` |
| `docs/operations/resource-budgets.md` | `40d98bd5e24d1cf4c37b7ad84754901a41cd00265fc3ba2171ba57dedb301ea3` |
| `docs/ru/operations/resource-budgets.md` | `c73a7b1eb8623fc8f997c167f3053f9aaf21cc054b53a524744853b8d6981925` |
| `docs/agent-guides/generation-and-rules.md` | `93f94efea4e330e1c0e7be8e34afd71c861e29d115ad2a767c11dad25e124956` |
| `docs/development/roadmap-2027-debt-review.md` | `747cea89fb9fbfc6d29d72bacd75d2fefc68923e32b347c1f62f1b952e0a69c3` |
| `openspec/changes/bound-schema-validation-deadlines/design.md` | `45f92a14e12969e646a4318adc23632ee56e23fc354567c8211aab3e92f2cd85` |
| `openspec/changes/bound-schema-validation-deadlines/proposal.md` | `36d3797f4e0f117d2181fe259211bbd0e31ce524ccb1c7694a166528cb77bf66` |
| `openspec/changes/bound-schema-validation-deadlines/specs/dataset-validation/spec.md` | `4ddd0c454ac519493365f2b56d5108d4f210cd918621d33ed0264590872cf60c` |
| `openspec/changes/bound-schema-validation-deadlines/tasks.md` | `740f55e7494d8245334027bff3d683e5419f348597ba15da220b580f04249ca7` |
| `openspec/changes/bound-schema-validation-deadlines/local-verification.md` | `d383ac971e6c8f9ef9a229d3c426de987d1762496ee71d90b362683cd4836ab8` |
