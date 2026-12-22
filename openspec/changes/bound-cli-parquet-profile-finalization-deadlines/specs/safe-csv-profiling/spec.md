## ADDED Requirements

### Requirement: CLI Parquet Profile Finalization Uses the Original Local Deadline

The local `profile-parquet` command SHALL carry one profiling deadline
from before command preflight through the adapter, completed-profile safety
checks, JSON serialization and atomic artifact commit. These phases SHALL
use the existing local profiling limit without restarting the timer and
SHALL stop at the next checkpoint after expiry with the existing local
profiling deadline error if recovery succeeds. Publication SHALL require
`--overwrite` to replace a destination and SHALL limit rollback to the
file installed by this invocation. These are cooperative checkpoints and
do not preempt an operation already in progress.

#### Scenario: The adapter or a profile safety operation completes after expiry

- **WHEN** the Parquet adapter or a completed-profile safety operation
  finishes after the deadline
- **THEN** the CLI refuses before starting the next safety operation or
  serializing the profile
- **AND** it publishes no profile and does not expose source values

#### Scenario: Serialization or staged-file sync completes after expiry

- **WHEN** the deadline expires during profile JSON serialization or
  staged-file sync
- **THEN** the CLI fails before installing a profile
- **AND** an absent destination stays absent and an existing destination
  stays unchanged

#### Scenario: Directory sync after installing the profile completes after expiry

- **WHEN** the CLI detects expiry after syncing the destination directory
- **THEN** it removes its newly installed profile or restores the previous
  destination if the invocation still owns the installed file
- **AND** it cleans up temporary files and returns a deadline failure after
  successful rollback

#### Scenario: A competing destination is detected

- **WHEN** a competing file appears at publication without `--overwrite`
  or a competing replacement is detected during rollback
- **THEN** the CLI leaves the competing file in place and does not report
  success

#### Scenario: A profile completes on time

- **WHEN** the CLI finishes within the existing limits
- **THEN** the saved JSON bytes and the successful CLI summary are
  unchanged
- **AND** the source remains unchanged and its rows are not retained
