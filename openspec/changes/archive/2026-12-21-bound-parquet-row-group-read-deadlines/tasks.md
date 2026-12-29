# Tasks

- [x] Reproduce the adapter deadline gap using fictional local Parquet input
  and an injected clock on the merged #780 baseline.
- [x] Pass the existing profiler budget through footer size and null-statistics
  checkpoints, preserving the shared validation reader's behavior.
- [x] Gate single-group selection, each native advance with the existing 256-row cap, its
  result and exhaustion before processing or moving on.
- [x] Exercise before-first, within-group, between-group and metadata expiry
  with injected clocks and fictional multi-group data. Expire the local
  and captured MCP deadlines independently; verify the existing Python,
  CLI and MCP failure paths and no partial publication.
- [x] Verify explicit pre-change artifact bytes and MCP summary, empty and
  unknown evidence, nested and dictionary accounting, and rejection when several individually
  admissible groups together exceed a limit. Measure overhead on many small
  groups using a fictional fixture.
- [x] Document the cooperative boundaries and the limits of native decoding
  in the profiling guide.
- [x] Record independent local review.
- [x] Complete repository checks.
- [ ] Deliver the implementation through a reviewed PR and confirm the merge
  checks before baselining or archiving the change.
