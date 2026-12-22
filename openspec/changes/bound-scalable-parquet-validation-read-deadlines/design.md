# Check the scalable validator's budget at Parquet read boundaries

The scalable bundle validator already owns one budget created from the
reviewed execution policy before admission. Forward its time check into
the Parquet reader. When the call is made under MCP, the same budget checks
the captured request deadline before the execution-policy deadline. Keep
that ordering, the original budget across entities, and the separate
accounting of deterministic rule work.

Check around the regular file open and Arrow initialization, and after the
reviewed schema is read. Explicitly advance the
existing native iterator so one check precedes the advance and one follows
it, including exhaustion. Check after converting the admitted batch before
yielding any of its rows. Release those converted rows before advancing to
the next batch. Existing per-row validation remains in place.
Keep the execution policy's batch size and the existing schema, integrity,
memory, output and report contracts. The checks are cooperative and do not
change which exceptions a native operation may raise.

CSV and JSON keep their current reader behavior. This change starts at
Parquet read admission; it does not add checkpoints to manifest hashing or
report publication.
