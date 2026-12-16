# Capacity calibration ownership

`io.capacity` remains the compatibility and forecast/admission coordinator:
`assert_spec_safe`, schema ceilings, pure `estimate_capacity`, initial findings
and the opt-in decision keep their original order. Its `_budget_findings` stays
owned there and is passed explicitly to the lower calibration service. Do not
move its recomputation after every helper return: unsupported cases must retain
the original work/error order.

`io.capacity_calibration.calibrate_capacity` receives `DatasetSpec`, the original
`CapacityEstimate`, database, sample rows, optional workspace/use-cache and a
typed findings callback. It owns calibration-only admission, bounded cache reads
and numeric-only reuse, exact environment/dependency key, private sample copy,
finite child process, extrapolation and optional cache write. Keep body order,
constants, exceptions and input/result identity unchanged. No generic dependency
bag, global mutable state or new allowance is introduced.

Move `_calibrate` unchanged and re-export the same function from `io.capacity`.
Keep the existing module bootstrap, subprocess argv/stdin/environment, new
session, stderr suppression, timeout, kill/reap behavior and temporary lifetime.
The worker legitimately calls `io.workflows.generate_dataset_bundle` lazily for
private synthetic samples. It must not import `io.capacity`, CLI/MCP or agent
composition back. The pure `generation.capacity` remains free of I/O.

Cache artifacts remain untrusted. Keep the 128-KiB reader bound, one-hour age
window, matching key/spec/format validation, numeric-only reuse and whitelist of
stage names. Foreign artifact headers and caught read/parse/model/identity
failures retain the original nonoverwrite behavior; a recognized header with an
expired or mismatched key retains the original fresh-measurement/cache-write
path. Do not strengthen or weaken those existing branches in this extraction.
Use all existing sample row/cell/time/byte bounds and request deadline behavior.
Preserve graph sampling and one-bundle-at-a-time independent sampling/cleanup.
No output or source rows leave the child; only existing measurement metadata
returns. This adds no hard CPU/RSS/durability or scale guarantee.

Use fictional public characterization before runtime edits, direct service and
one-way ownership checks afterward, existing real format/relational tests and
controlled old/new result/cache/process traces. Document uncontrolled timing
and measurement differences precisely. Preserve all earlier source-bound
records, historical patches, baselines, fixtures and ADRs; new ownership notes
must sit outside retained activation-patch contexts. Final local records/tasks/
inventory receive a sequential independent reread and hash refresh.
