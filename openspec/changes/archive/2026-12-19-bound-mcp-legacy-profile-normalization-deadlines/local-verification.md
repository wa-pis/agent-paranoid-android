# Local verification: legacy MCP profile normalization deadlines

On `494a4c54c7e0751ada73d1ce49235003221a58e4`, a controlled fictional request on each of the saved
and inline strict MCP routes started three additional classifications after
its first classifier expired. With the candidate, the first classifier
returns and the next deadline checkpoint refuses. The SDK response keeps the
value-free deadline diagnostic and the request publishes no specification.

Independent technical review of the exact implementation, regression and
OpenSpec bytes found no actionable issues. The review compared timely
legacy output and existing shape precedence against the base and verified
that historical activation patch files are unchanged.

`bash scripts/check_release.sh` passed 6,882 tests with 25 skips
and 92.63% coverage. It also checked lint, types, dependencies, operational
budgets, schema freshness and the seeded quickstart. Strict OpenSpec passed
all 35 entries and strict MkDocs passed.
