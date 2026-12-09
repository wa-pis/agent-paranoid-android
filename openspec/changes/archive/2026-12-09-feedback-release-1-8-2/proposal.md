# Feedback release candidate 1.8.2rc1

## Why

The owner requested PR #738 review and candidate preparation on 2026-12-09.
Package the existing project-evidence-and-onboarding and bounded-capacity-evidence
changes plus their shared runtime security fix without changing source policy.

## What changes

- Set package/version.py/root lock to 1.8.2rc1 and Beta maturity.
- Move onboarding and container security impact to candidate release notes.
- Retain stable 1.8.1 recommendation and explicit candidate acceptance gates.
- Renew exact-source CI and no-publish artifact evidence; independent technical
  review and signed acceptance remain prerequisites to publication.

## Boundaries

Release bookkeeping introduces no new capability delta. Existing OpenSpec changes
retain their behavior requirements. No dependency graph, production behavior,
privacy, SQL, approval, transformation activation or dataset authority change.
No tag, publication or release-variable mutation is authorized by this change.
