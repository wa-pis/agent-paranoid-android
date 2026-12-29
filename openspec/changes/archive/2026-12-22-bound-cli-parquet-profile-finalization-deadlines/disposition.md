# Disposition: Completed and baselined

On 2026-12-22 (Europe/Samara), [PR #785](https://github.com/wa-pis/agent-paranoid-android/pull/785) was delivered
as signed merge `86e917d349034cea5435228ea3de195ecc6ccbe7`. Its tree matches the independently
reviewed head `2a11233d3790f76cecde5236509fe88f7f8bdb57`, which had 51 successful checks
and five expected skips. All five push workflows on the exact merge passed.

The `safe-csv-profiling` baseline now contains **CLI Parquet Profile
Finalization Uses the Original Local Deadline** and all five scenarios.
The original local deadline covers CLI preflight, the adapter, safety checks,
serialization and the atomic profile commit. Tests cover late safety and
serialization, ordinary rollback for new and existing destinations, detected
destination conflicts and timely CLI output. Rollback uses an identity
check and preserves an observed competing replacement under the writer's
existing recovery contract. The checkpoints do not preempt native work or
promise to exclude all other filesystem writers. Stdout and stderr after a
successful commit are outside the artifact deadline.

The five original files remain byte for byte. This disposition closes the
historical delivery and baseline reconciliation task.
The [archive evidence](../../../../docs/development/evidence/2027-cli-parquet-profile-finalization-deadline-archive.json) records the
source hashes, exact-head review and merged checks. MCP finalization and
the local Parquet dataset validation reader retain their separate contracts.
