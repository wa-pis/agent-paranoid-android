# Feedback release candidate 1.8.2rc2

## Why

The owner requested independent review and merge of PR #805, then preparation
of 1.8.2rc2. The delivered main snapshot is
`08589b18411d066a7c0e15820eb22af633d8a42b`; its complete delta from signed
`v1.8.2rc1` contains 199 commits and 475 changed paths. The runtime has changed
since that accepted RC, so version-only stable promotion is not applicable.

## What changes

- Set project metadata, the Python version constant and only the root lock
  version to 1.8.2rc2, retaining Beta maturity and locked dependencies.
- Classify all delivered user-facing impact into candidate release notes.
- Update active EN/RU candidate guidance and a preparation-only status page;
  retain stable 1.8.1 and immutable historical release evidence.
- Track new exact-candidate source, artifact and publication acceptance gates.

## Boundaries

The candidate scope is the delivered main runtime plus release metadata.
No new capability or policy delta is introduced by this release bookkeeping;
existing baseline and archived changes retain their behavioral requirements.
No dependency graph, SQL, privacy, seed, dataset-approval or transformation
activation change is included. This change prepares a candidate; tagging,
acceptance-variable changes, publication and stable promotion are separate work.
