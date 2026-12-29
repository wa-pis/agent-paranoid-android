## ADDED Requirements

### Requirement: Repeat Validation Preserves Generation Evidence

Relational onboarding guides and CLI help SHALL use a distinct report path for
repeat validation, preserving the original generation validation report. Guides
SHALL describe the actual fixture tables and relationships and retain the same
reviewed business rules when regenerating and revalidating example output.

#### Scenario: A reader repeats the documented validation command

- **WHEN** generation has already written its validation report
- **THEN** the documented repeat command succeeds using a fresh report filename
- **AND** the original report bytes remain unchanged.

### Requirement: Fictional E-commerce Totals Reconcile Independently

The fictional e-commerce example SHALL use reviewed exact fixed-scale money
metadata and the existing per-order aggregate contract. Its bounded local ETL
rehearsal SHALL independently check saved item arithmetic and each order amount
against its item sum, including zero for an order without items. It SHALL retain
four target refusal controls, avoid binary-float money comparisons, and emit
value-free summaries without connecting to an external database.

#### Scenario: Saved totals disagree despite valid foreign keys

- **WHEN** an order amount differs from the sum of its saved item totals
- **THEN** the independent reconciliation rejects the bundle
- **AND** fractional-cent, nonfinite, over-budget and invalid item arithmetic
  cases are rejected without disclosing their values in CLI errors.
