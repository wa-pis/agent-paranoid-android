# Roll back owned scalable output after a failed publication

## Why

On fetched main `03763875c7754a0a974dc717f196297da2d58bf8`, a failed parent-directory
fsync after the actual no-overwrite rename leaves the scalable bundle at its
final destination while reporting an error. Cleanup checks only the former
staging path, which no longer exists. A subsequent ordinary retry refuses the
nonempty destination. The common non-scalable workflow already removes its
owned destination on this failure.

A bounded fictional reproduction uses three JSON rows, seed 12, one worker and
batch size two. It injects an I/O failure at the final parent-directory fsync.
The deferred imports between `io.scalable` and `io.workflows` both initialize
successfully in fresh processes; this finding does not justify a cycle refactor.

## Change

Capture the original staging identity and limit failed no-overwrite publication
cleanup to a destination that still has that identity. Leave replacement
directories, symlinks and their targets untouched. Keep the existing overwrite
rollback and the existing committed output when a completed-progress callback
fails after publication returns. Scope the cleanup to the publication call,
rather than every later exception in the scalable workflow.

Add executable regressions for the post-rename failure, same-path retry,
destination replacement, overwrite rollback and post-commit callback controls.
Update the dataset-capacity baseline and usage documentation. Final checks,
independent exact-head review and remote CI belong to the implementation PR.

## Safety and compatibility

Cleanup remains limited to the invocation's original staging identity. Generated
rows remain synthetic and pass existing mandatory checks. No source access,
SQL authority, public registration, approval, activation, schema, API signature,
artifact fixture, dependency pin, generation budget or seeded output changes.
This corrects exception cleanup; it establishes no power-loss durability or
automatic recovery guarantee.
