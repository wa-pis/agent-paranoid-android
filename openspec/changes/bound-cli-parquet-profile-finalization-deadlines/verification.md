# Baseline verification

Both probes pinned `a75111c537ed8d07ac3897ba4054ba96cf52af03` (merged #783)
and used PyArrow 26.0.1. The probes called the public CLI with `--json`,
real fictional inputs, and a one-second profiling limit. They advanced a
controlled monotonic clock from zero to two seconds at a specific
operation. These results describe the unmodified baseline.

The first probe used a two-row, three-field Parquet file with two row
groups in a worktree whose Git tree matched the merge exactly. All five
expired calls exited zero with a success envelope and published a
profile. Expiry immediately after adapter return still ran all three
safety classifications; expiry after the first classifier still ran the
other two. Expiry during JSON serialization or directory sync also
published. The directory-sync case reproduced both fresh publication and
replacement of a prior profile under `--overwrite`. The fictional
text marker did not appear in the artifact, and source bytes were unchanged.

An independent probe unpacked the exact commit and used Python 3.13.14.
It compared two-row, three-numeric-field Parquet and CSV inputs on the
same five boundaries: adapter return, first completed-profile safety
classifier, JSON serialization, temporary-file sync, and post-install
directory sync. It exercised each boundary with a new destination and
with an existing destination plus `--overwrite`.

| Baseline calls | Expiry outcomes |
| --- | --- |
| 10 Parquet calls | All exited zero and published or replaced the profile. The two later classifiers still ran after the first classifier expired, and every call reread the saved JSON for the CLI summary. |
| 10 CSV calls | All exited two. New destinations stayed absent, prior bytes were restored or retained, and no temporary or rollback files remained. |

All four timely controls succeeded; source bytes were unchanged throughout.
The baseline probes did not test a competing destination.

The standalone validation reader is outside this change. A separate
fictional 258-row, three-group probe on the same baseline expired the
reader's inventory budget during conversion of the first batch. The reader
then converted a second batch and still returned the complete row count.
That follow-up needs a validation deadline contract of its own.

## Implementation verification to record

Use the real registered CLI with fictional Parquet and a controlled clock.
Verify that expiry stops further classification and serialization, blocks
installation after serialization or staged-file sync, and rolls back after
directory sync. Check new and existing destinations, a competing
destination, typed output without source details, source integrity, and
temporary-file cleanup. Compare timely profile bytes and the human and
JSON success summaries with this baseline. Run the existing row-group and
MCP finalization tests to check the unchanged boundaries.

## Local implementation

The CLI passes the same local profiling budget through the adapter,
completed-profile safety checks, JSON serialization, and atomic publication.
The writer checks the staged file's identity before undoing an installation
and retains the previous file's recovery link if it detects an ownership
conflict. These checks do not make a filesystem identity check and the next
operation indivisible.

The nine fictional CLI tests cover expiry at adapter return, first field
classification, serialization, and both file and directory sync with new
and existing destinations. They verify the typed deadline error without
source disclosure, successful cleanup or preservation of the old profile,
refusal to overwrite a destination created after preflight, and unchanged
timely profile bytes without reopening the file. The eight non-conflict
regressions fail on exact merged #783, as expected. A separate filesystem
test models an ownership mismatch at the metadata boundary and confirms
that rollback refuses to change that destination.

The combined focus suite passed 302 tests. Independent local review passed
137 focused tests and found no blockers. The reviewer compared the exact
merged #783 tree and this implementation using the same fictional input:
human and JSON CLI output and the saved profile bytes matched. The input
was unchanged and its fictional values were absent from the outputs.

`scripts/check_release.sh` passed on Python 3.13.14: 6,934 tests passed,
25 were skipped, and coverage was 92.69% (85% required). Lint, type checks,
dependency and operational budgets, schema freshness, and the synthetic
quickstart passed. Strict MkDocs and all 35 strict OpenSpec validations
passed on the independent worktree based on merged #783. Delivery and
baseline reconciliation are still open.
