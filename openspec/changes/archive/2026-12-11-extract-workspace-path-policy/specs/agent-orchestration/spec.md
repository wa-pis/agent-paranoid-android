## ADDED Requirements

### Requirement: Explicit workspace confinement below MCP composition

The internal configured-session workspace resolver SHALL use shared I/O policy
with an explicitly supplied operator-selected confinement root, independently
from the requested session root. MCP composition SHALL retain root-selection and
compatibility wrappers without granting callers a new root-authority field.
Existing workspace refusal, publication identity, no-overwrite, session expiry,
receipt and capture-once controls SHALL remain enforced.

#### Scenario: Requested session root is outside operator confinement

- **GIVEN** a trusted configured workspace and a requested session root outside it
- **WHEN** a configured session owner is constructed
- **THEN** construction rejects before capture or session admission
- **AND** the requested root cannot authorize itself by being reused as confinement

#### Scenario: Existing supported helper and lifecycle behavior

- **GIVEN** fictional workspace inputs and existing server helper callers
- **WHEN** shared path policy replaces the composition-owned implementation
- **THEN** wrapper signatures, error identity and configured root behavior remain compatible
- **AND** publication and session-lifecycle safety checks continue at their existing layers
- **AND** no new MCP tool, approval issuer or transformation extension is activated


#### Scenario: Selected canonical root is replaced before resolution

- **GIVEN** composition has selected a canonical trusted root
- **WHEN** that path is replaced with a symlink outside the selected root
- **THEN** resolution rejects rather than retargeting confinement to the link target
- **AND** session construction performs no capture or publication
