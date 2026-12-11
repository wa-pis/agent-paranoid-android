# Workspace resolver extraction design

Status: internal extraction implemented under accepted ADR-0003; delivery remains
subject to applicable validation and exact-SHA review. Public activation is unchanged. No successor ADR is needed to implement
the existing dependency direction; any changed decision requires its own ADR.

## Observed baseline ownership before extraction

The baseline owner was `mcp_generator_server.py`: `WorkspacePathError`,
`WORKSPACE_ROOT_ENV`, `workspace_root`, `resolve_workspace_path` and
`workspace_path_label`. The static direct-call inventory has 27 resolver calls:
21 in the server, five in `mcp_transformation_candidate`, and one in
`io.transformation_query_sessions`. This is explicit call syntax, not dynamic
call tracing. Details and the exact source identity are in the linked debt record.

Runtime session construction occurs in server `main` and the closed
`_configured_query_session_server` composition. The baseline constructor validated its
requested root against the ambient operator-configured workspace, captures the
root identity and then reuses that owned root. It must not be changed into
`resolve(requested_root, root=requested_root)`.

## Smallest intended extraction

1. Add one internal I/O policy module with the existing error type and a typed
   resolver accepting an explicit trusted confinement `Path` plus the current
   flags. Reuse the current checks; do not introduce a configurable resolver
   framework or change generic descriptor-based publication helpers.
2. Retain the server's import paths, error identity and helper signatures as
   compatibility wrappers. The server continues reading the configured root at
   the same per-wrapper boundary. Defaults, expanduser handling, relative paths,
   type errors, missing paths, root validation and value-free messages retain
   their characterized behavior.
3. Pass the operator-selected confinement root to the private session
   constructor as a separate explicit keyword from the requested session root.
   Update both composition sites and direct fictional tests. Neither value can
   become a new MCP caller-supplied authority field. The composition must validate
   the requested session root before capture; private constructor arguments are
   not dataset authorization.
4. Keep `_root`/`_identity`, admission counters, frozen snapshots, deadlines,
   receipt consumption and cleanup unchanged. The server wrappers keep their
   documented environment behavior; sessions keep a fixed validated root.
5. Update the named architecture checks to prevent the resolver reverse import.
   Other late imports of `_mcp_transformation_budget` remain explicitly separate
   debt; do not claim a fully transport-independent session module yet.

The shared helper stays internal; it is not added to package `__all__`, tool
schemas or operator configuration. Existing `io/path_policy.py` continues to own
race-resistant publication; successful lexical/canonical resolution must never
replace identity checks or descriptor-based no-overwrite admission.

## Characterization and acceptance matrix

| Area | Required retained behavior |
| --- | --- |
| Root selection | Configured root/default cwd, nonexistent root and non-directory root; server wrappers retain current environment read behavior |
| Confinement | Relative traversal, absolute outside path, symlink escape and requested session root outside trusted root reject before capture |
| Path flags | Existing file/directory expectations and leaf `reject_symlink` behavior; no unreviewed narrowing of internal symlinks |
| Refusal | Empty/NUL path and invalid bounds produce the existing value-free error category/message; type handling must be characterized before edits |
| Publication | Existing output, symlink destination, root replacement and partial output remain refused by the current publication layer |
| Lifecycle | Session limits, non-refundable admission, finite expiry, identity checks, capture once/no reconnect, shutdown/cleanup latch and exact-receipt consumption remain enforced |
| Compatibility | Server helper import paths/error identity, 67 package exports, discovery fixtures and complete activation patch round-trip remain unchanged |

Use fictional inputs only, bounded temporary directories and fake captures. No
live database, provider, dataset approval or receipt fabrication for real inputs.
New or changed public activation still requires the matching policy/interface
and independent exact-SHA gates; passing the proposal's documentation checks is
not activation authority.


## Implementation notes

The shared helper requires an explicitly selected canonical absolute root; it
never reads the operator root environment setting. A subsequent canonicalization
that differs from that selected root is refused rather than retargeting authority.
The server retains its invalid-input preflight before configuration selection to
preserve refusal precedence. `_ConfiguredQuerySessions` requires a separate
`confinement_root` keyword, supplied by both runtime compositions; contract fixture
tooling and fictional constructors supply their own trusted temporary roots.
An additive `public-contract-overlay.patch` preserves complete historical activation
composition and reversibility without rewriting the archived patches.
