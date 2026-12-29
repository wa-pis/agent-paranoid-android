## ADDED Requirements

### Requirement: Dataset normalization shares the invocation deadline

Dataset scalar normalization SHALL reuse the invocation budget from dataset
reports and combined generated-dataset validation. It SHALL check the
cooperative deadline at entry/completion, schema entity/field preparation and
supplied entity/row/cell traversal, including malformed, empty, nullable,
unknown-field and no-conversion paths. It SHALL check after parser/nullable
processing before copying or assigning a converted row. Omitted internal
budgets SHALL receive one bounded default. Normalization SHALL NOT charge or
reset native/business-rule work. Sufficient-budget parsing, ordered errors,
copy-on-write identity, caller objects, exact text/DECIMAL and seeded outputs
SHALL remain unchanged. This does not promise hard CPU/RSS preemption or cover
spec/profile safety scans.

#### Scenario: The caller deadline expires in scalar parsing

- **WHEN** a parser expires the caller budget during normalization
- **THEN** the helper raises the existing generation-limit error before the next row copy, assignment or parse
- **AND** the caller does not receive a partially normalized result

#### Scenario: Time expires at a preparation or continuation boundary

- **WHEN** field preparation or an empty, native, nullable, unknown-field or malformed-input path reaches expiry
- **THEN** the next cooperative checkpoint rejects before returning a normalization result
- **AND** new timeout diagnostics contain no input values

#### Scenario: Report and combined consumers normalize data

- **WHEN** report construction, combined writer validation or PostgreSQL SQL rendering reaches the normalizer
- **THEN** both reconciliation call sites forward the original invocation budget
- **AND** expiry publishes no successful replacement artifact and preserves caller rows

#### Scenario: Sufficient allowance preserves normalization semantics

- **WHEN** the invocation has sufficient time
- **THEN** parsing, error order, identity and copy-on-write results match the prior behavior
- **AND** text, DECIMAL, seeded results, caller objects and native/business-rule counters remain unchanged

#### Scenario: An internal call omits its budget

- **WHEN** a compatible two-argument internal normalizer call supplies no budget
- **THEN** one bounded default covers preparation and the complete traversal
- **AND** no other consumer's invocation budget is restarted
