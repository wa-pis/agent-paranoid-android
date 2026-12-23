# Forward the caller's report overwrite policy

The local `validate_dataset_artifacts` helper accepts `overwrite=False` by
default. Its caller already passes the CLI `--overwrite` choice. Keep that
same value through `ensure_file_output_available` and `write_json_artifact`.
The JSON writer forwards it to the bounded text writer and existing atomic
binary writer. Pass the original report budget alongside the flag; do not
reset its time or work allowance.

With no overwrite authorization, the existing writer checks destination
admission and uses a hard-link installation that fails atomically if another
writer has acquired the destination, even after the last userspace check.
Retain the existing staging cleanup and leave the competing file untouched.
The existing parent-descriptor wrapper converts this filesystem conflict
to `ValueError("unsafe filesystem path")`; the CLI returns its existing
`invalid_input` envelope and exit code 2, without exposing paths or contents.
Do not change error conversion to achieve the publication fix.

With explicit overwrite authorization, retain the existing replacement and
identity-aware deadline rollback. The fix does not add a stronger comparison
and replacement contract for authorized overwrite. Timely publication to an
absent destination, no-output validation, MCP's separate no-overwrite writer,
recovery and input-budget ownership keep their existing behavior.

Exercise the real CLI with two-row, seeded fictional CSV, JSON and Parquet
bundles under ordinary and scalable policies. Inject one competing report
after real successful preflight, after real JSON serialization or immediately
before the real final installation syscall. Intercept both link and replace
only for the report's staged `.tmp` installation, excluding rollback links.
Cross every phase with default refusal and explicit-overwrite controls. Check
the competing bytes and inode on refusal, compatible report bytes with
authorization, immutable inputs, sanitized errors and no staging/backup leaks.
Existing deadline and rollback tests separately cover late publication.
