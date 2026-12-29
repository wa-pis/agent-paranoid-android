# Design: One CLI Parquet profiling budget through commit

Create the local budget before input and output preflight, using
`TEST_DATA_AGENT_MAX_LOCAL_PROFILE_SECONDS`. Pass it to the Parquet adapter
and carry it through the completed-profile safety scan and writer. The
adapter keeps its current default when called without a budget, including
through the existing MCP path. Keep the row-group and metadata checks,
expanded-byte and cell accounting, sensitivity decisions, and profile
payload unchanged.

Use the existing profile safety scan's checks around classifiers. Check
before and after JSON serialization and before admitting filesystem
publication. Derive the CLI summary from the completed profile in memory
rather than reopening the destination. Keep the human summary and JSON
success envelope unchanged; report success only after the artifact
commits. A stdout or stderr write after successful commit is outside the
artifact deadline.

Use the bounded atomic writer to stage, flush and sync the same JSON bytes.
The existing publication checkpoints cover the staged-file sync and check
again after syncing the parent directory. Pass the CLI overwrite setting
through to the writer. Without `--overwrite`, install only if the
destination is absent at publication. With it, preserve the ability to
restore the previous file if this invocation's install expires.

Keep cleanup confined to this write. A timeout before install leaves the
destination untouched. On timeout after install, remove the new profile or
restore the prior file only if the installed file still belongs to this
invocation. If the identity check observes a competing replacement, leave
it in place and use the writer's existing conflict and recovery behavior.
These checks do not preempt native work or guarantee control over unrelated
filesystem writers between checks. Keep the typed local deadline failure
and exclude source values from diagnostics.
