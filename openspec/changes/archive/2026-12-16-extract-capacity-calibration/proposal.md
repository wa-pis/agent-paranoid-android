# Extract bounded capacity calibration

## Why

The next scoped mechanical debt item is the 141-line public capacity estimator
and its 49-line child worker in the 240-line `io.capacity` module. Metadata
forecasting and admission share an owner with cache/process/sample/extrapolation
I/O. No defect, speedup or capacity increase is claimed. Freshly resolved and
fetched default `origin/main` is `31ed9b3595c7da1f8255b05acfc225af82bbdc38`.
The preceding 59-path local candidate is preserved before this new delta.

## What changes

Keep the public signature, spec safety/schema bounds, pure forecast and budget
findings in `io.capacity`. Delegate only its opt-in calibration branch to
`io.capacity_calibration` with typed original inputs and an explicit findings
callback at the original two recomputation points. Move the child worker to
that same owner and retain a same-function alias and the existing
`python -m test_data_agent.io.capacity` bootstrap/command.

## Scope and evidence

Preserve sample admission/order, unsupported-workload reasons, numeric-only
cache reuse/key/TTL/nonoverwrite, bounded synthetic process/environment/stdin,
shared request deadline, errors/termination/reaping and temporary cleanup.
Keep sampling, extrapolation, assumptions and result/cache shapes unchanged.
The pure generation estimator, public CLI/MCP/Python contracts, seeded streams,
limits, dependencies and versions remain unchanged. No source/database/provider
access, dataset approval, activation or release. Follow ADR-0005/0015/0027 and
the existing dataset-capacity baseline without reopening their decisions.
Freeze preservation tests before extraction, run real supported format/engine
cases and full local gates, and independently compare old/new behavior. Keep
volatile measurements separate from controlled equivalence. Delivery/archival
remain open until a separately reviewed commit, CI and merge.
