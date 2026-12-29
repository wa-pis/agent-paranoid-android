# Disposition: Completed and baselined

Recorded 2026-12-21 (Europe/Samara). [PR #783](https://github.com/wa-pis/agent-paranoid-android/pull/783)
merged as signed `a75111c537ed8d07ac3897ba4054ba96cf52af03` with the exact tree of
independently reviewed head `81e5f92bbaa58d53d2b310c6e84ac745d9189267`. The
review found no actionable issues and ran 259 focused tests on the published
head. This was separate from the 219-test pre-publication review recorded in
the original verification. All four PR workflows and Read the Docs passed,
with 51 successful checks and five conditional skips. All five push
workflows passed on the merge, with 51 successful checks and four conditional
skips, including the full secret history scan.

The baseline adds **Parquet Profiling Checks Its Deadline Before Row-Group and Batch Reads**
and all four scenarios to `safe-csv-profiling`. The requirement governs
selection of each row group, every batch result including exhaustion, and the
two footer metadata walks. The regression tests exercise those boundaries and
the typed CLI and MCP errors without publishing a partial profile. The exact
head review repeated the byte comparison on inputs admitted by both versions;
the separate batch layout still uses the existing cumulative cell and byte
limits. The requirement does not promise to interrupt native work or govern
CLI and Python work after profiling.

The five original files remain byte for byte. This disposition closes the
historical delivery task. The [archive evidence](../../../../docs/development/evidence/2027-parquet-row-group-read-deadline-archive.json)
records source hashes and delivery checks. The `safe-mcp-workflow` baseline
continues to cover post-adapter MCP finalization separately.
