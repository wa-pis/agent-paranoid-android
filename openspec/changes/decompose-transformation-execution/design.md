# Design

## Existing owners and accepted contracts

Follow ADR-0021 (exact-input local approval), ADR-0024 (typed adapters), ADR-0029
(explicit mapped replacement), ADR-0014 (publication) and ADR-0015 (budgets).
No successor decision is proposed. The archived [safety boundary](../archive/2026-11-10-selective-source-transformation/safety-boundary.md)
retains historical stage descriptions; current registration is defined by the
baseline and maintained implementation map.

`_canonical_request` in `io/transformation_receipt.py` rebuilds the approval
request, checks equality and revalidates evidence against fixed source bytes.
`core/transformation_approval.py` and `core/transformation_snapshot.py` own complete
byte totals and identity. The executor consumes those snapshots; it does not
reopen their source paths. Existing local/batch receipt verifiers retain ownership.
`io/transformation_publish.py` owns staging, final encoding/publication and
identity-limited rollback. This change does not extract or rewrite those owners.

## Finite extraction boundary

Keep helpers private in `io/transformation_execute.py` initially. Avoid a new
execution framework, action registry or one module per action. Proposed names
below describe responsibilities, not a new public Python API.

1. `_prepare_execution`: return a private typed prepared value after the current
   ordered prefix: output-cap validation, canonical revalidation, policy
   loading, effective output admission, evidence/scalar/type setup, fixed mapping and
   synthesis compilation, then any required local/batch receipt verification.
   Preserve compilation before receipt verification as today; do not make an
   unreviewed refusal-order change. A prepared value cannot bypass canonical
   checks. Canonicalization retains its earlier bounded in-memory source
   reprofiling; keep the separate transformation reader/loop after verification.
2. `_transform_row`: accept the prepared value, row index, original logical row
   and the same explicit invocation budget. Return a private typed row result
   containing ordered values/nulls, mapped-cell evidence and executed-origin
   contributions. Retention comparison remains after output-byte admission and
   accumulation, at its existing orchestration position. Preserve dependency
   order, original-tuple matching,
   one-pass replacement and all privacy/whole-row guards. Keep row-local mutable
   sets local; no global state or unconstrained context dictionary.
3. `_finish_execution`: after reader exhaustion and final budget checks, validate
   synthesis projections and assemble the unchanged `CsvTransformationResult`,
   retention availability, dropped counts and action-origin proportions. The
   orchestrator retains ordered reading, CSV output-buffer admission and cumulative
   accumulation, with no reset or per-helper budget allocation.

Private values containing rows, mapping literals or generated cells must suppress
those fields in representations. No helper may log or serialize restricted input.
Keep the existing outer exception boundary: `TransformationLimitError` propagates;
other caught failures become fixed `TransformationExecutionError` without source
values or exception context. Preserve existing reader and writer injection points.

## Compatibility evidence and stop conditions

The [matrix](../../../docs/development/transformation-execution-refactor-plan.md)
separates current test anchors from planned characterization. Compare the old
and decomposed executor using the same bounded fictional snapshots, explicit
seeds, budgets and controlled clocks: bytes, columns, logical rows, mapped masks,
retention/provenance, failure type/message/context, first failing boundary and
absence of publication must agree. Keep the comparison harness offline and
outside production code; do not preserve a second production engine.

Implement one extraction at a time. Stop if a helper needs broad mutable state,
changes the order of work checks/refusals or requires a new route/authority.
Re-scope rather than hiding such changes in this compatibility refactor. The
benefit is independently reviewable responsibilities; no LOC, throughput or
memory improvement is promised. Full affected checks and independent safety
review of the final complete code/policy snapshot remain required before delivery.

## Existing budget delegation gap

At the decomposition snapshot, final synthesis reconciliation calls
`assert_generated_dataset_valid(..., spec)` without forwarding the caller budget.
That callee creates its own default allowance; the caller checks its original
budget immediately afterward. This is a pre-existing implementation gap against
the shared-budget target, not a new policy decision or permission to reset work.
The mechanical decomposition preserves this exact delegation and caller
checkpoint order; its private helpers must introduce no additional budget or
reset. Forwarding into the nested final validator requires a separately scoped
corrective change and matching accounting regressions. Do not claim that every
nested validator already uses the caller's budget.

The subsequent corrective change is separately scoped in
[shared final-validation budget](../share-transformation-final-validation-budget/proposal.md).
Its additional nested work/deadline accounting does not retroactively change the
old/new equivalence evidence for the saved decomposition snapshot.
