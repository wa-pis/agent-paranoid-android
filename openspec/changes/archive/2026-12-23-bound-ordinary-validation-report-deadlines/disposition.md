# Disposition: Completed and baselined

On 2026-12-23 (Europe/Samara), [PR #797](https://github.com/wa-pis/agent-paranoid-android/pull/797) was delivered
as signed merge `8b9fbb9716efb32b250e4e056e29fff346149c7d`. Its tree matches the independently
reviewed head `dbfd1489fdf45f6a131233554be0b2a3c55a0f01`, which had 51 successful checks
and 5 expected skips. All five push workflows on the exact merge passed.

The `artifact-contract` baseline now contains **Ordinary CLI Validation Report
Publication Shares the Validation Deadline** and all four scenarios. Ordinary
CLI validation retains its original invocation budget through optional report
preflight, serialization and atomic publication. Expiry prevents a late report
from being admitted as published; the existing identity-aware rollback removes
an owned new report or restores an authorized overwrite. The separate input
budget and timely report bytes remain unchanged. These are cooperative checks;
they do not preempt native validation, serialization or filesystem work.

The five original files remain byte for byte. This disposition closes the
historical delivery and baseline reconciliation task.
The [archive evidence](../../../../docs/development/evidence/2027-ordinary-validation-report-deadline-archive.json) records the
source hashes, exact-head review and merged checks.
