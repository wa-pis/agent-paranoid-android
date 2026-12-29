# Disposition: Completed and baselined

On 2026-12-23 (Europe/Samara), [PR #795](https://github.com/wa-pis/agent-paranoid-android/pull/795) was delivered
as signed merge `be2ae374cee7a3f179310681f8b07725ec9bddc9`. Its tree matches the independently
reviewed head `5297bcc8d7479a17ea0caa168f97c6d5462a0a57`, which had 51 successful checks
and 5 expected skips. All five push workflows on the exact merge passed.

The `artifact-contract` baseline now contains **Ordinary JSON Validation Reads
Share the Local Input Deadline** and all six scenarios. Ordinary JSON reads
share the input inventory deadline through bounded text reads, structural
scanning, native parsing and nested row inspection. A captured MCP request
deadline retains precedence. Expiry prevents late validation or report
publication, leaving existing report bytes unchanged. Timely parsing, metadata
handling, resource accounting and error ordering remain unchanged. These are
cooperative checks; they do not preempt a filesystem or parser operation.

The five original files remain byte for byte. This disposition closes the
historical delivery and baseline reconciliation task.
The [archive evidence](../../../../docs/development/evidence/2027-json-validation-read-deadline-archive.json) records the
source hashes, exact-head review and merged checks.
