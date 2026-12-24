# Design

Keep the correction in `io.commands.validate_dataset_artifacts`, the shared
ordinary/scalable local artifact boundary. Before destination preflight, reuse
`ensure_paths_distinct` for the specification and each existing bundle entry.
Retain the early external-rules check in that shared helper and sanitize its
resolution errors there too. CLI validation delegates these checks to that owner;
generation keeps its existing CLI preflight. Use `os.scandir` with per-entry checks
against the original report budget: no materialized inventory or source reads.
Protect all existing top-level entries rather than duplicate reader suffixes
or manifest interpretation. An absent report inside an ordinary bundle remains
allowed; a later run treats that existing artifact as protected.

Do not pass a resolved output to the writer: its original no-follow checks,
explicit overwrite flag, serialization deadline and rollback remain intact.
Reject with the existing value-free input/output collision error. No temporary
report is created on collision.
Symlink-resolution failures on supported older Python versions are converted
locally to a value-free filesystem error rather than bypassing the intended
invalid-input classification.
There is no claim of an immutable input snapshot,
global filesystem transaction or protection from arbitrary concurrent mutation.
The existing writer still detects destination changes during publication.

Alternatives rejected: a blanket ban on in-folder reports breaks an existing
ordinary workflow; only comparing entity paths misses control files; changing
the generic writer broadens scope and requires unrelated consumers to know
validation inputs. No new abstraction or filesystem primitive is needed.
