# Detach PostgreSQL query-adapter backend failures

## Why

The PostgreSQL query adapter raises a fixed public error inside a generic
exception handler. `from None` suppresses displayed chaining but retains a
PostgresQueryError and its original driver object through `__context__`.
Fictional actual-client metadata failures reproduce this; the Trino adapter
already detaches its corresponding generic error outside the handler.

## Change

Raise the same fixed SqlQueryProfileError after leaving the PostgreSQL handler.
Retain known policy/profile-error passthrough, existing queries, read-only
sessions, budgets and cleanup. Test connect, metadata execute and metadata fetch
failures through the actual client with a fictional driver. No acquisition
abstraction, new access, registration, SQL, dependency or version changes.
