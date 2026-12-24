# Protect validation inputs from report overwrite

## Why

Fetched main `acc79aac5370c557ab801fd1f3cbbc53798a6444` permits
`validate --overwrite --output INPUT` to replace its own specification, entity
data or bundle control file with a successful report. Ordinary and scalable
validation both reach this shared publication path. Explicit overwrite grants
replacement of an independent report, not destruction of validation inputs.

## What changes

Reject a report destination that aliases the explicit specification, optional
external business rules or an existing top-level bundle entry. Reuse resolved
path and existing-file identity checks, including symlink/hardlink aliases.
Stream the bundle-entry comparisons under the original report deadline.

## Scope and compatibility

The shared `validate_dataset_artifacts` helper owns local report admission;
CLI validation delegates its input checks there. New ordinary
in-folder reports and independent external reports retain existing behavior;
explicit overwrite of an unrelated external report remains supported. All
existing bundle entries are protected conservatively, including metadata.
No-output validation, MCP publication, schemas, report fields, seeds, source
access, transformation authority and dependencies are unchanged. Existing
atomic no-follow publication and identity-aware rollback remain authoritative.

Implementation, local checks and independent review are complete. Delivery,
remote CI and baseline reconciliation remain pending; this is not a delivered fix.
