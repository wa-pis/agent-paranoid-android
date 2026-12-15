# Design

## Existing contract and ownership

ADR-0015 and the generation/rules guide require explicit cumulative work and
cooperative invocation deadlines. `GenerationBudget` carries the original clock,
start time and deterministic rule-work counter. Reconciliation accepts an
optional keyword-only budget; standalone callers retain their existing bounded
default. The transformation executor already has a required caller budget.
No successor ADR or new allowance is needed.

## Minimal corrective boundary

Change only the final projection validator call in `_finish_execution` to
`assert_generated_dataset_valid(..., spec, budget=budget)`. All references in
`generation_specs` use that same object. Batch execution already passes its
budget into each executor, and CSV/Parquet/frozen-query snapshot envelopes share
this executor. Do not copy, replace or reset the budget or supply a fresh clock.
Do not modify the final projection, row accumulation or final checkpoint order.

An additional nested budget check/work charge is intentional. Old/new result
compatibility is required with sufficient budget; exact old budget traces and
success under an allowance that formerly omitted final work are not preserved.
No output or result may be returned when nested final validation fails. Existing
publication/identity-limited rollback and outer detached errors retain ownership.
GenerationLimitError is currently caught as ValueError by the executor and
sanitized; this change does not redesign its error category or transport handling.

## Evidence

First run new behavioral regressions on the unchanged executor and record the
failures that reproduce missing forwarding. Prove real nested validation uses
pre-existing consumed work and the caller clock, not only a monkeypatched keyword
assertion. Exercise multiple projections/shared invocations and source variants
using bounded fictional inputs. With ample budgets, compare exact bytes and all
result fields against the saved executor. Check competing budget/validation
failures and absence of partial publication or private exception context.

Run affected transformation, reconciliation and budget checks; full project
checks, strict documentation/OpenSpec and an independent exact-content review.
Record complete local manifests after documentation freeze. Earlier decomposition
evidence remains evidence for its own saved snapshot; this corrective change
has a separate intentional accounting delta and separate verification.

## Limits

Cooperative checkpoints/work estimates are not CPU-instruction or exact memory
limits. Existing uninstrumented validator operations are outside this narrow
forwarding correction. No new capacity, remote CI, human acceptance, dataset
approval, commit, push or release is implied by local fictional tests.
