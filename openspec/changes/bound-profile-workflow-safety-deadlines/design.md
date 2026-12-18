# Check the existing budget inside profile safety

The profile safety helper accepts an optional keyword-only generation budget.
The CSV profile artifact writer and the inferred-spec artifact precheck pass
the same budget they already use at their outer checkpoints. The helper
checks entry, completion, entities, fields, nested category and masked
pattern traversal, and classifier results before accepting them or emitting a
privacy decision. The fixed numeric summary classifier is checked when it
returns. No work units are charged and no allowance restarts.

The shared masked-pattern validator retains distinct profile and spec deadline
stages. The new checkpoints do not interrupt a classifier already running.
The inference workflow retains its outer phase checkpoints. Its separate
planner traversal and the MCP inference front-end checks remain outside this
slice; the public planner signature and budgetless callers are unchanged.
