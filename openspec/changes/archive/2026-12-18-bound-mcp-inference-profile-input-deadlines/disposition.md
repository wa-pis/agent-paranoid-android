# Disposition: Completed and baselined

Recorded 2026-12-18 (Europe/Samara). [PR #774](https://github.com/wa-pis/agent-paranoid-android/pull/774) delivered the same
invocation deadline to both existing MCP input safety scans of a completed
profile. Signed merge `494a4c54c7e0751ada73d1ce49235003221a58e4` retained the exact tree
`5184308cb588c6ae0ad986e31c6e6dd33a968c5b` of the independently reviewed head `aef920a132c91e027c3c6ab37617c8ea0aae44e1`.

The exact-head local review passed 222 focused tests and strict OpenSpec
with no findings. The local release gate passed 6,874 tests with 25 skips and
92.63% coverage. The reviewed head passed 50 checks, five expected skips and
Read the Docs. The exact merge passed all five push workflows (51 checks,
four expected skips), including the [Python and integration CI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/50343547672)
and [Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/50343547553) with six AMD64/ARM64 workload checks
and three AMD64 Trivy scans.

Archival replaces the existing **Inferred Specification Publication Shares Its Invocation Deadline** requirement in
`safe-mcp-workflow` with the complete reviewed amendment. Its five existing
scenarios are unchanged, and the scenario for expiry between categories is new.
All five original files remain byte for byte, including the earlier task and
local evidence. This disposition closes the remaining delivery task. The
[archive evidence](../../../../docs/development/evidence/2027-mcp-inference-profile-input-deadline-archive.json) records the exact review, GitHub
checks and source file digests.

The amendment covers two safety scans of completed profiles. Legacy JSON
normalization and hard preemption were outside the delivered change.
