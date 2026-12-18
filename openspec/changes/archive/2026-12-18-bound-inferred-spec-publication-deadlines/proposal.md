# Bound inferred specification publication by the invocation deadline

## Why

A finite fictional probe on fetched `origin/main`
`ed700595bb3d422ad321dc8ee8ead7da3e5403a5` demonstrated that the registered
generator service and actual FastMCP handler can return success and retain a
new specification after the original request expires during profile safety
inspection. The specification remains source-free; this is a deadline and
publication defect, not evidence of a privacy bypass.

## What changes

Capture one invocation `GenerationBudget` before MCP profile loading and check
it around loading and the outer profile-safety phase. Pass that same object
through the artifact inference workflow and specification writer. The workflow
checks entry and completion of its existing safety, planning and optional
business-rule phases. The writer checks before and after JSON/YAML serialization
and reuses the bounded atomic writer's publication checks and rollback. MCP
publication remains confined to a new workspace destination even if another
writer creates it after preflight. Workflow calls omitting a budget create one
bounded invocation budget; direct writer calls retain their optional budget and
default overwrite behavior.

MCP checks the same budget after preparing its response summary. If that later
check expires, the operation returns an error while the already committed
artifact remains; rollback authority is limited to the atomic commit window.

## Scope and limits

Cooperative checkpoints detect expiry after each existing phase returns; they
do not interrupt individual safety/planner traversals, parsers or filesystem
operations. Do not change the root Python planner API, safety helper signatures,
transport response policy, registered tools, source access, rule-work accounting,
resource ceilings, dependencies, version or transformation authority. Preserve
sufficient-budget metadata decisions, spec bytes, ordering and fingerprints.
Freeze red regressions before runtime edits; complete local gates and independent
review before delivery. Commit, push, remote CI and merged delivery are separate.
