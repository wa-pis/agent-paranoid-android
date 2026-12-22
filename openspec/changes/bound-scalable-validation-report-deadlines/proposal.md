# Share the scalable validation deadline with CLI report publication

## Why

Standalone `validate --output` starts the execution-policy budget in the
scalable validator. The validated report then reaches a JSON writer that
does not receive that budget. A fictional bundle reproduced a successful CLI
response and a report published after the original policy limit expired.

## What changes

- Create the existing policy budget before scalable revalidation when the
  caller requests a filesystem report, and pass the same budget into the
  validation engine and JSON artifact writer.
- Reject expiry before report preflight, during serialization, and at the
  existing atomic publication checkpoints, using the existing deadline error.
- Keep the report format, result, filesystem admission and overwrite
  contract for timely calls.

## Scope

Standalone CLI and the local artifact helper for scalable bundles with a
report path. The ordinary validator, CLI without `--output`, MCP response and
report handling, and agent recovery retain their existing budgets. Do not
change any reader, manifest verification, or writer rollback policy.
