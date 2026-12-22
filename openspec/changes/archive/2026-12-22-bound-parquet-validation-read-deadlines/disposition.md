# Disposition: Completed and baselined

On 2026-12-22 (Europe/Samara), [PR #787](https://github.com/wa-pis/agent-paranoid-android/pull/787) was delivered
as signed merge `dc4be07bf2550afe1d7c6c775c6cea8792b213e6`. Its tree matches the independently
reviewed head `ead296613bc78275c7cd6cb7922233899207c270`, which had 51 successful checks
and five expected skips. All five push workflows on the exact merge passed.

The `artifact-contract` baseline now contains **Standalone Parquet Validation
Reads Share the Local Input Deadline** and all five scenarios. Ordinary
validation checks the original local input deadline during opening,
footer checks, batch advancement and inspection, and row conversion. MCP
validation of a non-scalable bundle also checks the captured request deadline
first. The tests cover late results and exhaustion, mixed inputs, shared
time across files, and both CLI and MCP report behavior. Timely results,
batch sizing and cumulative admission limits are preserved. These checks are
cooperative and separate from validation report publication and the scalable
bundle reader.

The five original files remain byte for byte. This disposition closes the
historical delivery and baseline reconciliation task.
The [archive evidence](../../../../docs/development/evidence/2027-parquet-validation-read-deadline-archive.json) records the
source hashes, exact-head review and merged checks.
