## ADDED Requirements

### Requirement: Final transformation validation shares the invocation budget

Final validation of synthesized transformation projections SHALL use the same
explicit invocation budget as preparation, generation and row execution, including
all projections and inputs sharing a batch invocation. It SHALL retain the
original deadline and cumulative deterministic rule-work usage without creating
a new allowance at this boundary. Sufficient-budget results SHALL preserve
existing bytes, logical values, seeded generation and provenance. Nested budget
failure SHALL stop before returning a successful result or publishing output,
with the existing value-free error and identity-limited cleanup boundaries.
This requirement changes no receipt authority, source access, supported action,
resource ceiling, public registration or source-free generation contract.

#### Scenario: Final validation charges remaining cumulative work

- **GIVEN** a bounded fictional invocation with work already charged before final validation
- **WHEN** final synthesis projections require additional deterministic validation work
- **THEN** that work uses the original counter across projections and shared inputs
- **AND** exhaustion rejects rather than restarting an allowance.

#### Scenario: The caller deadline applies inside nested validation

- **GIVEN** a fictional invocation with a controlled caller clock
- **WHEN** the original deadline expires during final nested validation
- **THEN** its cooperative checkpoints stop further validation work before the outer final checkpoint
- **AND** no successful partial result or publication is returned.

#### Scenario: Shared source consumers retain safe failure order

- **GIVEN** CSV, Parquet or frozen query snapshots using the shared transformation executor
- **WHEN** final validation encounters competing budget and validation failures
- **THEN** existing checks before this boundary retain their order and the original budget governs nested work
- **AND** errors expose no source or mapping literal, and publication retains its existing ownership guarantees.

#### Scenario: Ample-budget output compatibility remains

- **GIVEN** the same admitted fictional snapshot and explicit seed with sufficient invocation budgets
- **WHEN** final validation receives the original budget
- **THEN** every result field and output byte matches the previous executor
- **AND** no action, registration, receipt or source-access authority is added.
