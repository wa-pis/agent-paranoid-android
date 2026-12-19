# Share the request deadline across validation and report publication

Capture the active request deadline at entry to `validate_dataset`. Check it at
the boundaries of the existing workspace, bundle, spec and business-report
checks, after validating the generated dataset, and after constructing the
response. Keep manifest and fingerprint checks, workspace confinement and
sanitized errors in place. The non-scalable validator retains its general
generation allowance; scalable bundle validation retains its reviewed execution
policy. These additional checks spend no rule-work units and do not reset
existing budgets.

Run the existing validation workflow without asking it to write the report.
Build the existing response, including its workspace-relative path labels, and
check the captured deadline before any optional report serialization. For calls
without an output path, this is the final application check. For calls with an
output path, keep the same JSON encoding and check around serialization and
through the bounded atomic writer's publication callbacks. Use no-overwrite
publication so a destination created after preflight is protected as well.

The existing atomic writer checks after flushing and syncing the temporary
file, then again after syncing the directory that holds the installed report.
If the deadline expires in that window, the existing rollback checks whether
the current file still matches the captured report. A change detected at that
check aborts cleanup and returns a sanitized error.
Return the prepared response only after any requested report commits in time.

These are cooperative checks when existing phases return. Parsing, in-flight
filesystem calls and the validation engines' internal behavior are unchanged.
The check does not bound later SDK transport serialization. The CLI keeps its
existing report options, overwrite behavior and defaults. Neither response nor
report gains dataset values.
