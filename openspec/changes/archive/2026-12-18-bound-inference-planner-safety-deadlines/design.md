# Carry the artifact deadline into the planner's safety scans

`infer_dataset_spec_artifact` passes the exact budget already used for early
profile safety and later publication to `infer_dataset_spec`. The planner
accepts it as an optional keyword-only argument and passes it only into its
existing profile scan and the existing constructed-spec scan for reviewed
overrides or inference options. Neither scan creates a budget or charges
rule-work units. Workflow phase checks and publication cleanup are unchanged.

The safety helpers reject a detector result after expiry, including the final
candidate. Single detector calls run to completion. The change does not add
checkpoints to the planner's field/rule/relationship traversal or to the MCP
inference input scans. Sufficient-time decisions and output bytes remain the
same. Direct planner calls without an explicit budget retain both existing
safety decisions and the conditions under which they are made.
