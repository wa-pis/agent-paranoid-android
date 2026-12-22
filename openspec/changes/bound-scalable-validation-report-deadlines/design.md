# Keep one policy budget through scalable report publication

Once the local artifact helper has loaded the spec and admitted the rows
folder, it creates the scalable execution-policy budget when a report path
is present. It passes the same object to the existing scalable validator
and to the JSON writer. The validator supplies its own existing default
when called without a budget, including by MCP and recovery. No new limit
or rule-work charge is introduced.

Check the policy before report destination preflight. Reuse the JSON
writer's checks around serialization and at publication, including the
check after the destination is installed. Retain the writer's existing
identity checks and rollback behavior: remove a late new report still owned
by the writer, or restore the previously admitted report while the writer
still owns the replacement. No new guarantee is made about interrupting
native work, elapsed time during manifest verification, or CLI stdout.

Use deterministic clocks with a fictional bundle to spend time during
validation and expire during report work. Check publication of a new report
and explicit overwrite independently. Compare timely report output with the
existing CLI result.
