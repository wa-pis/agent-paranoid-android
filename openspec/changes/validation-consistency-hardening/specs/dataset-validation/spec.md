# Dataset validation consistency

## ADDED Requirements

### Requirement: Consistent typed validation and calculation order

- Equivalent declared boolean/integer values in memory, JSON and CSV MUST yield
  the same conditional validation result without modifying caller data.
- String fields MUST retain string identity, including leading zeroes.
- Composite scalar-field inputs and malformed rows MUST fail enabled validation
  sections without leaking their contents or raising an unhandled exception.
- Integer formulas, comparisons and sum/count aggregates MUST preserve integers
  above 2**53. Explicit numeric tolerance MUST retain its meaning.
- Formula and aggregate dependencies MUST execute in dependency order, independent
  of their declaration order. Cycles and conflicting writers MUST fail before
  output publication. Rejected constraints MUST NOT participate.
- Conditional/temporal repairs MUST run after their calculated inputs and before
  calculations consuming repaired fields. Multiple repairs retain their existing
  temporal-then-conditional priority and declaration order within each kind.
  Static repair cycles MUST also fail, including potentially convergent cycles;
  the implementation does not search for a fixed point.
- Optional report settings MUST NOT disable generation privacy/type/invariant
  enforcement or alter controlled negative-generation semantics.

#### Scenario: Equivalent typed values are validated from CSV and memory

- **WHEN** declared numeric and boolean values are supplied in either representation
- **THEN** conditional validation has the same result without mutating caller rows
- **AND** string identifiers retain their leading zeroes.

#### Scenario: Calculation dependencies are declared out of order

- **WHEN** formula and aggregate rules depend on other calculated fields
- **THEN** calculations and repairs execute in dependency order
- **AND** cycles and conflicting writers fail before output publication.

#### Scenario: Report sections are disabled

- **WHEN** generation runs with optional validation-report sections disabled
- **THEN** mandatory privacy, type and invariant checks remain enforced.
