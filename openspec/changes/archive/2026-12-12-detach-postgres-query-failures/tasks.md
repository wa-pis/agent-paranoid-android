# Tasks

- [x] Compare adapter acquisition and shared policy owners on fetched main.
- [x] Reproduce context retention with a fictional driver through the actual client.
- [x] Add three failing-before-fix acquisition regressions and detach generic errors.
- [x] Preserve known policy errors and resource cleanup with focused checks.
- [x] Complete applicable checks, independent exact-SHA review and source-bound evidence.

## Evidence

Runtime/contract SHA `9cebc3841091c285ee9b6a592ac3f0abcd865446` received
independent agent technical/privacy approval with no findings. The reviewer ran
205 focused tests and reproduced all three acquisition failures against the
baseline function in an isolated interpreter. Full corrected suite: 6334 passed,
25 skipped, coverage 92.29% (85% gate), Python 3.13, 313.16 seconds.
351 focused and 56 docs/overlay tests, Ruff, mypy, compileall, strict MkDocs,
all 37 OpenSpec validations, diff checks and committed-range gitleaks passed.
No live database, real credential, provider or dataset approval was used.
Final delivery SHA and remote CI are separate implementation-PR evidence;
this change remains active until merge and baseline reconciliation.
