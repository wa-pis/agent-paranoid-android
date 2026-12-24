# Redact malformed leading transformation options

## Why

Final 1.8.2rc2 source review reproduced a pre-existing diagnostic disclosure:
an invalid attached value such as `--json=fictional-private-value`, or an
unknown leading flag, prevented early selection of transformation diagnostics.
Argparse then echoed the rejected token. The same issue exists in RC1 and
violates the retained value-free transformation error contract.

## What changes

- Select the diagnostic policy from the first non-option command before `--`,
  including when malformed option-shaped tokens precede it.
- Recognize the JSON option spelling before `=` only for transformation error
  formatting. Argparse still rejects attached values and unknown options.
- Exercise all three transformation commands with fictional canaries, asserting
  fixed errors, JSON/text behavior, exit code 2 and no handler dispatch.

## Boundaries

This changes rejection diagnostics only. Valid parsing and dispatch, ordinary
command diagnostics, literal `--` behavior, source access, local receipt
authority, tool registration, dependencies and transformation execution remain
unchanged. No new preservation approval or activation is introduced.
