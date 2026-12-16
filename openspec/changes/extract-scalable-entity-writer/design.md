# Scalable writer ownership

`io.scalable` remains the orchestrator and compatibility owner. It validates
seed/spec/format, creates the invocation budget/relational plan, schedules via
`_batches`, stages the bundle, writes metadata/report/manifest and publishes with
identity-limited rollback. The completed progress callback remains post-commit.

`io.scalable_writer` owns one entity file: limited binary writer, CSV wrapper,
JSON framing/bound, Parquet writer, batch memory/byte/disk/deadline checks,
relational checks, statistics and generating progress, count reconciliation and
file size. It receives the original budget and live batch factory; it never
creates a budget, schedules processes, stages or publishes a bundle, emits a
report, or imports the coordinator/workflows/agent/CLI/MCP back.

A typed invocation-local state holds cumulative numeric counters, relationship
metrics and progress context across entities. Keep each original per-batch
addition in order; summing per-entity subtotals later can regroup floating-point
statistics. Keep completed rows/last-update common and callbacks at their exact
pre-publication positions. Explicitly supply the coordinator's JSON-row cap and
resident-memory reader. Move/re-export `_LimitedWriter` as the same class object
so its existing method override still affects writing. Do not capture mutable
default callables or add a generic dependency bag.

Create batches at the original point after format admission/header, and close
the active iterator in the entity writer's finally block on success or failure,
before closing Parquet/text resources. Preserve resource/admission and error
order, output/temp limits, symlink-safe artifact path handling, seed/worker/batch
streams and relationship evidence. Keep all publication/overwrite decisions in
the existing coordinator. There is no new CPU/RSS/durability guarantee.

Freeze behavior-preservation tests on the original runtime before extraction;
add direct service tests after the new owner exists. Use fictional all-format
and relational entities, shared budgets/counters, post-header failure with real
spawn children and current cleanup/publication suites. Architecture checks
must enforce the one-way ownership. Independent old/new comparisons must report
precise volatile timing/RSS exclusions and associated statistics digest unless
controlled inputs make complete artifacts byte-identical. Preserve prior source-
bound evidence as history; verify final new records/tasks/inventory separately.
