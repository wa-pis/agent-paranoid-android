## ADDED Requirements

### Requirement: Failed scalable publication cleanup

The scalable bundle workflow SHALL capture its original staging-directory
identity before publication. If no-overwrite publication raises after renaming
that directory to the destination and before publication returns, cleanup SHALL
remove the destination only while it retains the captured identity. Cleanup
SHALL preserve a replacement destination directory or symlink and its target.
The existing overwrite rollback SHALL remain unchanged. An exception from the
completed-progress callback after successful publication SHALL retain the
committed output. Existing generation, validation, privacy, resource and source
controls SHALL remain enforced. This exception cleanup SHALL NOT establish a
power-loss durability or automatic recovery guarantee.

#### Scenario: No-overwrite publication fails after rename

- **GIVEN** a bounded fictional scalable bundle and a destination retaining the original staging identity
- **WHEN** no-overwrite publication renames the staging directory and then fails before returning
- **THEN** the workflow reports the failure and removes its owned destination
- **AND** after the underlying failure is resolved the same specification and seed can retry at that path without overwrite.

#### Scenario: Failed publication destination is replaced

- **GIVEN** the destination has been replaced by another directory or a symlink after the original staging identity was captured
- **WHEN** failed no-overwrite publication cleanup runs
- **THEN** the replacement and any symlink target remain unchanged
- **AND** cleanup does not delete or follow the replacement as if it were the original staging directory.

#### Scenario: Overwrite publication fails after rename

- **GIVEN** an existing fictional bundle and an explicit overwrite request
- **WHEN** replacement publication fails after renaming the new staging directory
- **THEN** the existing publication rollback retains or restores the previous bundle
- **AND** the new no-overwrite cleanup does not alter that rollback.

#### Scenario: Completed progress callback fails after commit

- **GIVEN** scalable publication has returned successfully with or without overwrite
- **WHEN** the completed-progress callback raises
- **THEN** the callback error propagates and the committed new bundle remains
- **AND** failed-publication cleanup does not roll back that successful commit.
