# Disposition: Completed and baselined

On 2026-12-22 (Europe/Samara), [PR #791](https://github.com/wa-pis/agent-paranoid-android/pull/791) was delivered
as signed merge `efcea0938af251bffecf4bfd73e3b94e98d075ba`. Its tree matches the independently
reviewed head `7df3ad268ee7f8b1b04d2bf436d54c56a43922fd`, which had 51 successful checks
and five expected skips. All five push workflows on the exact merge passed.

The `artifact-contract` baseline now contains **Scalable CLI Validation
Report Publication Shares the Execution Deadline** and all four scenarios.
The CLI uses one execution-policy budget for scalable validation and writing
an explicitly requested report file. The existing JSON writer stops a late
serialization before staging and rolls back a late publication while it
still owns the installed artifact. Timely report bytes, CLI results and
existing overwrite behavior stay the same. MCP report publication retains
its request deadline; manifest hashing is separate.

The five original files remain byte for byte. This disposition closes the
historical delivery and baseline reconciliation task.
The [archive evidence](../../../../docs/development/evidence/2027-scalable-validation-report-deadline-archive.json) records the
source hashes, exact-head review and merged checks.
