# Session boundary changes: merged baseline and archival review

Date: 2026-12-11 (Europe/Samara). Fetched development source:
`3b33a4a00fd5890a43dc534168f059e874c1ef9a`; local main was clean, synchronized
and had no ahead/behind divergence. All five post-merge main workflows
(CI, Documentation, Security, Containers and OpenSSF) completed successfully.
A separate read-only agent confirmed both changes complete for archival.
This is technical reconciliation, not human acceptance or release approval.

## Complete baseline coverage

| Archived change | Coverage already in agent-orchestration baseline | Reviewed delivery and merged evidence |
| --- | --- | --- |
| `2026-12-11-extract-workspace-path-policy` | Explicit workspace confinement below MCP composition: complete requirement and all three scenarios, including selected-root symlink replacement refusal | [PR #743](https://github.com/wa-pis/agent-paranoid-android/pull/743), delivery `477ed23fe94173f269248a335e185441efa83dbc`, merge `ba956f6cdd4a35c5132a037b0452aa1baf718dae`; 51 successful checks, 5 conditional skips |
| `2026-12-11-inject-session-budget-factory` | Explicit per-request session budget factory: complete requirement and request-switching scenario | [PR #746](https://github.com/wa-pis/agent-paranoid-android/pull/746), delivery `e5cb286aa7f7a04046c65b7d01b563206ed368d5`, merge `3b33a4a00fd5890a43dc534168f059e874c1ef9a`; 51 successful checks, 5 conditional skips |

The complete delta bodies—not only requirement titles—are already byte-for-byte
contained in baseline. No specification amendment or behavior change is needed.
Each merged tree equals its independently reviewed delivery tree. The resolver's
initial root-retarget regression remains recorded as a rejected candidate, with
its correction and three refusal regressions retained. Historical full-suite
results (6327/6329 passed and 92.29%/92.28% coverage respectively) remain bound
to those implementation revisions; archival does not rerun or re-date them.

## Archival integrity

All original files move to the dated directories under `openspec/changes/archive`.
[Byte manifest](evidence/2027-session-archive-bytes.json) binds all nine original
files, including both overlays, to SHA-256 values captured before the move and
verified afterward. The new `disposition.md` in each archive records current
closure without editing historical proposal/tasks/evidence bytes. Canonical
baseline files, source modules and public contract fixtures remain unchanged.

The overlay consumer test now reads the archived paths in its existing order:
resolver, then budget factory. Complete composition, reversal and reapplication
remain executable. Documentation guards require archived tasks to be complete,
full delta bodies to remain in baseline and every original file to match its
recorded hash. The [current inventory](roadmap-2027-openspec-inventory-current.json)
is regenerated; historical inventory snapshots retain their original meaning.

## Remaining scope

Human review, external pilots, historical Trino configuration and external profile
provenance are unaffected. Other active changes, including the fictional banking
scenario, are outside this two-change reconciliation. Broader import-cycle,
adapter-duplication and resource-admitted performance work remains open.

No production code, dependencies, limits, database/source access, approvals,
registration, version or release is changed. Local checks and independent review
of this archival patch are recorded in its draft PR; merging it requires separate
authorization.


## Local validation

Post-archive documentation/inventory, workspace/session/workflow, architecture,
public-contract fixture and complete overlay round-trip checks: **176 passed**.
Ruff, strict MkDocs, all **34** remaining active/baseline OpenSpec items and diff
checks passed. All nine archived original files were also compared with the
fetched source commit, not only with the pre-move filesystem snapshot. Source
modules, canonical baseline, dependencies and public fixtures have no diff.
The full runtime suite is not repeated for this archival-only patch; the
implementation-bound full-suite evidence above remains historical. Remote CI
and final independent patch review are separate draft-PR evidence.
