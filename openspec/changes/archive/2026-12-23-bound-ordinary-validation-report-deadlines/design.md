# Reuse the ordinary validation budget for its report

After the ordinary reader returns rows under its existing
`LocalProfileBudget`, the local artifact helper creates the existing
invocation `GenerationBudget`. Retain that object for dataset validation
and, when `--output` is present, for report publication. Do not start a
second budget for report work or move validation-budget creation before
input reading. CLI validation without a report keeps its current budget
ownership and behavior.

Check the retained budget before report destination preflight. Pass it to
`write_json_artifact`, which already checks before and after serialization
and delegates to the existing bounded atomic writer. Reuse its publication
checkpoints, including the checkpoint after installation and directory
synchronization. Do not change filesystem admission, overwrite handling,
staging, installed-file identity checks or rollback ownership.

When expiry is observed after installation, the existing writer removes a
late new report or restores the previous report after an authorized
overwrite, while it still owns the installed artifact. A changed artifact
must not be deleted or replaced by cleanup. Error rendering remains at the
CLI boundary and must not disclose input values, previous report contents
or destination paths.

This is cooperative deadline enforcement. Native validation,
serialization and filesystem operations are not interrupted; the next
existing checkpoint observes their elapsed time. The same budget retains
all elapsed validation time and work charges. This change does not extend
the local input deadline to report work or combine the input and generation
budgets. MCP, scalable validation, recovery and stdout rendering remain
outside this change.

Regression coverage uses generated fictional bundles and a deterministic
clock. Cross CSV, JSON and Parquet input with new and explicitly overwritten
reports. Spend time in validation, then expire after validation returns,
after serialization or during the real post-install directory sync. Assert
that late calls fail at the expected checkpoint, preserve input bytes,
remove owned staging artifacts and leave no late report; restore admitted
previous bytes for overwrite. Timely calls must preserve report bytes and
CLI output.

A separate follow-up is that the current artifact-writer call omits an
explicit overwrite argument after destination preflight. This deadline
change does not alter that argument or claim to close a separate overwrite
race.
