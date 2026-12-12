# Remove the vulnerable Trino JSON dependency

## Why

Main and PR #748 dependency audits report PYSEC-2026-4403, PYSEC-2026-4404,
PYSEC-2026-4405 and PYSEC-2026-4406 for the locked transitive orjson 3.13.0.
Trino 0.338.0 uses it to decode backend JSON before application validation.
An upstream orjson fix is unavailable at the investigated snapshot. The owner
explicitly authorized this bounded dependency change on 2026-12-11.

## What changes

Cap Trino at >=0.330.0,<0.336.0 in both documented extras and lock 0.335.0,
whose client uses standard-library json. Remove the sole orjson lock entry.
Keep requests>=2.32.4 explicit in both extras so the older client's lower floor
cannot weaken new installations; retain locked Requests 2.34.2 and all other pins.
Align compatibility policy, minimum constraints, installed metadata checks and
normalized optional-dependency evidence. Add executable backend/graph/range
regressions and document the temporary upper bound.

## Scope and compatibility

Trino >=0.336.0 remains unsupported pending reviewed dependency remediation and
fresh compatibility evidence. The downgrade removes later upstream changes;
existing auth, SQL, profiling, configured capture, resource and installed-wheel
gates must still pass. No import shim, audit exclusion, live database, source
access, new registration, release or source-free generation policy change.
