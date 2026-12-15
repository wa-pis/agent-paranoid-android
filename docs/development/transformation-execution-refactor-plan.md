# Transformation execution decomposition plan

Planning snapshot: fetched main `6b20ab6c1efe5fac495e15262673e87275086e1b`,
2026-12-15. This is the later fourth refactoring stage, separate from application
preparation. The local candidate now implements private preparation, row and
finalization helpers inside the existing executor. Registration and policy
baseline remain unchanged. No real input access, dataset authorization, receipt
issuance or delivery is claimed; local checks and review have separate gates.

## Signal and bounded scope

[`_replace_csv_snapshot`](https://github.com/wa-pis/agent-paranoid-android/blob/6b20ab6c1efe5fac495e15262673e87275086e1b/src/test_data_agent/io/transformation_execute.py)
occupies 382 lines (138–519 at this snapshot) and combines reviewed-input
preparation/action compilation, row execution and result finalization. Extract
only these three responsibilities inside that owner first; preserve the public
`replace_csv_snapshot` wrapper and private batch handoff. Do not combine source
adapters, redesign publication, introduce a dispatch framework or pursue a LOC
percentage. The proposed boundaries and stop conditions are in the
OpenSpec design at `openspec/changes/decompose-transformation-execution/design.md` in the local checkout.

Current admission order is significant: validate output cap → canonicalize and
revalidate exact evidence/source snapshots → parse policy and effective output
cap → compile typed mappings/synthesis → verify any required local/batch receipt
→ construct reader/check headers → execute rows → validate final synthesis →
return restricted result → existing output adapters/publication. Preserve this
order, including compilation before receipt checks and receipts before the
transformation row loop. Canonical revalidation already decodes/profiles fixed
source bytes before receipt verification; this earlier bounded pass remains.
The executor checkpoints share the caller's budget. At the decomposition snapshot,
final synthesis
reconciliation does not forward it into the nested validator, which creates its
own default allowance; the original caller checkpoint follows that call. This
pre-existing gap against the shared-budget target remains a separate corrective
scope. The decomposition adds no budget allocation/reset and must preserve that
delegation order rather than claim stronger accounting. Retention comparison
also stays after output-byte admission and accumulation.

Complete totals include policy, evidence/classification, displayed review, source,
referenced mappings and generation policies; common-batch validation/review bytes
retain their own existing aggregate accounting. Existing input/output/transport
limits remain distinct. Equality is neither mapping provenance nor preservation
authority; ADR-0029 and the whole-row/synthesis guards must survive unchanged.

## Characterization matrix

The anchors below are tests present in the planning snapshot, identified by code
inspection. Their presence alone is not new acceptance evidence. The final
column describes the required characterization; actual run results and limits
are recorded separately for the local implementation snapshot.
All future cases use finite fictional inputs, temporary outputs and offline
sources; no live database or provider calls.

| Invariant / boundary | Existing test anchors | Planned decomposition evidence |
| --- | --- | --- |
| Canonical exact-byte identity, classification/evidence revalidation and no source-path reopen | `test_transformation_snapshot.py::test_identity_binds_every_byte_and_is_order_independent`; `test_transformation_receipt.py::test_receipt_boundary_rejects_source_conflicting_with_reviewed_evidence`, `test_receipt_binds_mapping_and_evidence_exact_bytes` | Mutate each bound part independently; instrument the transformation reader to prove stale requests stop before execution; compare first error with the unchanged executor. |
| Complete snapshot and common-batch totals; effective requested versus observed limits | `test_transformation_approval.py::test_incomplete_or_unsafe_request_is_value_free`; `test_transformation_snapshot.py::test_budget_and_bad_digest_fail_closed`; `test_transformation_batch.py::test_closed_batch_input_limit_includes_validation`, `test_batch_output_diagnostic_uses_shared_counter` | Exact-limit/one-byte-over cases including review, classification and referenced generation policy; prove helper boundaries do not reset cumulative accounting. |
| Receipt gates for direct/fallback preservation and private batch scope | `test_transformation_execute.py::test_closed_preservation_requires_exact_local_receipt`; `test_transformation_batch.py::test_batch_confirmation_rejects_wrong_scope_or_digest`, `test_batch_confirmation_requires_real_controlling_tty`; `test_transformation_receipt.py::test_non_tty_cannot_confirm` | Characterize missing/stale/local-versus-batch receipt precedence with transformation-reader-not-called assertions; no agent-created receipt. |
| Compilation and first-error order; shared per-row/cell/output deadline checks | `test_transformation_execute.py::test_closed_csv_rejects_invalid_output_limits`, `test_closed_csv_enforces_invocation_deadline`, `test_synthesis_rejects_allocation_before_generating_rows` | Controlled-clock/failure injection at preparation, row, cell, append and final validation; compare typed error fields and ensure no extra I/O. |
| Typed original-tuple matching, one-pass scope and mapped provenance, including explicit sensitive permutations | `test_transformation_execute.py::test_closed_csv_exact_text_override_no_cascade`, `test_composite_domain_matches_whole_original_tuple`; `test_transformation_unified_mapping.py::test_mapped_fictional_email_permutation_across_outputs` | Old/new differential CSV/native logical rows with inline/CSV/domain maps, duplicate/identity keys and fallback variants; compare mapped-cell masks, not source membership. |
| Logical null versus empty text, exact DECIMAL and temporal behavior | `test_transformation_execute.py::test_nullable_substitution_keeps_empty_distinct_from_null`, `test_declared_decimal_substitution_matches_numeric_text`, `test_literal_date_replacement_ignores_temporal_format_settings`; `test_transformation_batch.py::test_saved_linked_batch_distinguishes_empty_and_null` | Cross-format old/new results for null tokens, empty strings, DECIMAL scales/overflow and temporal normalization; preserve unsupported native-type refusals. |
| Seeded synthesis, private derivation order, privacy and whole-row guards | `test_transformation_execute.py::test_closed_synthesis_uses_bound_spec_seed_and_source_row_count`, `test_derive_uses_transformed_dependencies_in_topological_order`, `test_numeric_zero_synthesis_origin_and_whole_row_guard`, `test_closed_csv_fails_without_returning_partial_output` | Compare seeded results and late final-schema/uniqueness failures; keep private derive unregistered and numeric coincidence exceptions scoped. |
| Ordered output, retention availability, dropped and executed-origin counts | `test_transformation_execute.py::test_execution_uses_profile_dialect_and_source_column_order`, `test_engine_retention_excludes_dropped_cells`, `test_all_dropped_columns_have_no_retention_measurement` | Compare every `CsvTransformationResult` field, including masks, logical nulls, temporal/typed retention-unavailable cases and all-dropped output. |
| Validation before publication, final-format/output-manifest budget and identity-limited rollback | `test_transformation_execute.py::test_fixed_review_to_closed_destination_publication`, `test_final_format_budget_diagnostic_and_exact_boundary`, `test_publication_fsync_failure_after_rename_rolls_back_own_bundle`, `test_publication_identity_mismatch_warns_without_deleting_replacement`, `test_failed_rollback_has_distinct_value_free_retained_output_error` | Reuse actual publication owner with the decomposed executor; inject late validation, cancellation and staging/rename/cleanup failure; verify original inputs/destinations and distinct cleanup error. |
| Fixed value-free failures, registration and source-free/transport separation | `test_transformation_execute.py::test_source_evidence_error_has_no_private_context`; `test_transformation_activation_boundary.py::test_agent_surfaces_expose_consumers_not_receipt_issuers`; existing CLI/MCP contract gates | Compare exception type/message/context and all observable summaries against bounded fictional sentinels; verify no new command/tool/issuer/row response or generated-output path. |

## Execution and completion gates

1. Add missing characterization before production movement. Record exact snapshot
   and focused results; existing test names alone are not new acceptance evidence.
2. Extract preparation, row execution and finalization separately. Use private
   typed results with restricted fields excluded from representations; retain
   explicit dependencies, reader/writer injection points and the outer error boundary.
3. Differentially compare unchanged and decomposed behavior offline. Include first
   failing boundary and work/I/O ordering, not only successful output. Remove the
   temporary comparison copy from production deliverables.
4. Run affected snapshot/approval/receipt, mapping/native-format, batch, output,
   publication, CLI/MCP contracts, architecture, lint/type and full applicable
   local checks. Record limitations; no historical scale run certifies a new snapshot.
5. Obtain independent safety review of the final complete code/policy snapshot,
   fix findings and satisfy applicable remote CI/review/delivery gates separately.
   Do not archive from local checks or claim activation/delivery from implementation.

Accepted decisions remain [ADR-0021](../adr/0021-local-preservation-approval.md),
[ADR-0024](../adr/0024-format-adapters.md),
[ADR-0029](../adr/0029-unified-replacement-contract.md),
[ADR-0014](../adr/0014-filesystem-publication.md) and
[ADR-0015](../adr/0015-resource-limits.md), together with the maintained
[selective transformation baseline](https://github.com/wa-pis/agent-paranoid-android/blob/6b20ab6c1efe5fac495e15262673e87275086e1b/openspec/specs/selective-source-transformation/spec.md)
and historical [safety boundary](https://github.com/wa-pis/agent-paranoid-android/blob/6b20ab6c1efe5fac495e15262673e87275086e1b/openspec/changes/archive/2026-11-10-selective-source-transformation/safety-boundary.md).

## Local implementation candidate

`_prepare_execution` returns a private typed compiled configuration;
`_transform_row` returns restricted row evidence; `_finish_execution` validates
and assembles the existing result. The public wrapper, reader/output admission,
accumulation, post-admission retention comparison and detached outer failure
boundary retain their existing owners/order. Prepared configuration carries no
budget or output accumulators; all of its fourteen fields and all four row-result
fields are excluded from representations. Existing nested-final-validation
budget delegation remains the separate gap described above.

Seventeen new characterization cases passed before production movement on
executor SHA-256 `8148e03cf497f794c190cd855a2f188bab9a55238e04bf658e8d5ba901b3cb2d`.
Subsequent checks and independent review bind the final local snapshot in the
OpenSpec verification record; an uncommitted candidate is not remote delivery.

The final local candidate passed the combined project check: 6490 tests passed,
25 skipped, coverage 92.45% on CPython 3.14.2. Independent old/new review compared
790 executions without mismatches and found no introduced runtime issue. A minor
design wording issue was corrected. Details and complete-snapshot evidence are
recorded in `openspec/changes/decompose-transformation-execution/local-verification.md`
and local `.shrink/decomposition/REPORT.md`; remote CI/delivery remain open.

A separate local corrective candidate now forwards the caller budget into final
synthesis validation; its intentional work/deadline accounting delta is tracked
in `openspec/changes/share-transformation-final-validation-budget/`. The prior
comparison results above refer to the unchanged/decomposed pair, not that later
correction or its newly charged final work.
