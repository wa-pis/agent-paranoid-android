# Disposition: Completed and baselined

On 2026-12-22 (Europe/Samara), [PR #789](https://github.com/wa-pis/agent-paranoid-android/pull/789) was delivered
as signed merge `7ec8ad2185ab64abb73469e7cc3d037726a7ebb7`. Its tree matches the independently
reviewed head `17afad16b314f775d5a7e4335590e23c49de4339`, which had 51 successful checks
and five expected skips. All five push workflows on the exact merge passed.

The `artifact-contract` baseline now contains **Scalable Parquet Validation
Reads Share the Execution Deadline** and all five scenarios. The scalable
reader checks the original policy budget across entities during file
admission, schema checks, batch advancement including exhaustion, and row
conversion. A captured MCP request deadline takes precedence. Expiry at
these cooperative checkpoints rejects a late result before it can reach
validation or produce a report. On-time reports, policy batch size and
integrity checks remain unchanged. This requirement does not extend to
manifest hashing or report publication.

The five original files remain byte for byte. This disposition closes the
historical delivery and baseline reconciliation task.
The [archive evidence](../../../../docs/development/evidence/2027-scalable-parquet-validation-read-deadline-archive.json) records the
source hashes, exact-head review and merged checks.
