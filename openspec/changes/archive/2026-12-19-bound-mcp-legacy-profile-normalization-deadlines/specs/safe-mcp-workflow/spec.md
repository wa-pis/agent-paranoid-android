## ADDED Requirements

### Requirement: Legacy Profile Normalization Shares the MCP Inference Deadline

When Generator MCP `infer_dataset_spec` accepts a saved or inline legacy JSON
profile, normalization of the existing `columns` metadata SHALL use the
original captured invocation budget. The adapter SHALL check that deadline
cooperatively during its existing column and evidence traversal, including
after classifying a top value. These checkpoints SHALL NOT charge or reset
deterministic work counters. Existing input dispatch, privacy decisions and
public tool arguments SHALL remain unchanged.

#### Scenario: Legacy profile normalization expires during classification

- **GIVEN** a saved or inline fictional legacy profile with several top values
- **WHEN** a classifier returns after the captured invocation deadline
- **THEN** normalization refuses before the next category, another column,
  or the completed-profile safety and artifact workflow phases
- **AND** MCP returns its existing value-free deadline error and publishes
  no specification

#### Scenario: Legacy profile normalization finishes within the budget

- **WHEN** saved or inline legacy profile metadata is normalized within the deadline
- **THEN** MCP inference preserves its existing output bytes, ordering and
  privacy and unknown-evidence decisions
- **AND** callers omitting the optional internal budget retain their existing
  normalization behavior
