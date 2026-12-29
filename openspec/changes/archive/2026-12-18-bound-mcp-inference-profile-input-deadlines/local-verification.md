# Local verification: MCP inference profile input deadlines

The candidate is based on `fced331b69f4c66f0ea9489f2447812d6337a11d`.
Fictional strict MCP requests on that base started another category check after
expiry in each of three cases: saved input after load, inline input during the
loader scan, and inline input during the shared post-load scan. The same cases
now stop when the running classifier returns and before the next category or
the artifact workflow. The response retains the existing value-free error and
no new specification appears.

The regression covers 36 combinations of the three checkpoints, four profile
metadata source labels and three output suffixes. The on-time golden artifacts
retain their JSON, YAML and YML bytes. The full activation patch stack still
reverses and reapplies; no historical patch bytes changed. Independent review
passed 135 focused tests and found no issues in the reviewed runtime,
tests, overlay and OpenSpec bytes.

`bash scripts/check_release.sh` ran the full suite with 6,872 tests passing,
25 skips and 92.62% coverage. The sole failure was the hard-coded list of
active OpenSpec changes. After adding this change ID, all 70 documentation
and inventory tests passed on rerun, including the formerly failing test; the
implementation and its tests were identical to the full-suite run. The remaining
release checks passed for operational budgets, schema freshness and the seeded
quickstart. Strict OpenSpec passed all 35 entries and strict MkDocs passed.
