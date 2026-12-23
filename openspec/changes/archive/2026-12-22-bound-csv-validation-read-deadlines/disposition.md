# Disposition: Completed and baselined

On 2026-12-22 (Europe/Samara), [PR #793](https://github.com/wa-pis/agent-paranoid-android/pull/793) was delivered
as signed merge `4af442d842d6cdc6de5b7c9f552cfd3488ae5ab9`. Its tree matches the independently
reviewed head `1b55f05898fea482272cbd578ca5e1d1369486b1`, which had 51 successful checks
and five expected skips. All five push workflows on the exact merge passed.

The `artifact-contract` baseline now contains **Ordinary CSV Validation Reads
Share the Local Input Deadline** and all five scenarios. Ordinary CSV reads
share the inventory deadline while admitting the file and headers, advancing
rows including end of file, and converting values. An inherited MCP request
deadline retains precedence. Expiry prevents validation and report publication;
existing report bytes are unchanged. Timely decoding and resource limits are
unchanged.

The five original files remain byte for byte. This disposition closes the
historical delivery and baseline reconciliation task.
The [archive evidence](../../../../docs/development/evidence/2027-csv-validation-read-deadline-archive.json) records the
source hashes, exact-head review and merged checks.
