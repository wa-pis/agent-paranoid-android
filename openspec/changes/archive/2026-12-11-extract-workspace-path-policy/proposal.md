# Extract shared workspace path policy

## Why

The debt investigation confirms `_ConfiguredQuerySessions.__init__` imports a
workspace resolver from MCP server composition. ADR-0003 already requires policy
below transports; the application-boundary guide explicitly records this debt.
The next step is a narrow extraction, not a change to workspace authorization.

## What changes

Propose an internal explicit-root path helper in `io/workspace_paths.py`, preserve
MCP compatibility wrappers/error identity, and pass an operator-selected
confinement root separately from the requested session root. Inventory all direct
callers and characterize refusal/publication/lifecycle behavior first.

The implementation extracts the internal resolver and updates both composition
sites plus fictional tests and contract tooling. Tool registration, operator root
selection, approvals, dataset access, budgets and publication are unchanged.
Independent exact-source review and full validation gate delivery. No package
version or release publication follows.

## Boundaries

- Preserve ordinary source-free generation and metadata-only MCP responses.
- Preserve the registered selective-transformation consumers and local-only
  controlling-TTY approval issuance; do not activate any extension.
- Keep no-overwrite, owned publication and path-identity checks at their current
  layers. Canonical path resolution is not an atomic publication guarantee.
- Retain current dynamic server-wrapper configuration and fixed session roots.
- Do not use the requested session root as its own confinement authority.
- Keep execution-budget transport coupling as separate debt; this proposal does
  not claim to remove every dependency in the cyclic component.
