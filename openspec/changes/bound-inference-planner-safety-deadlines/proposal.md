# Bound the existing safety scans inside artifact inference planning

## Why

The artifact inference workflow already shares one deadline with its profile
precheck and publication. Its planner repeats profile safety, and checks the
constructed specification when reviewed overrides or inference options apply.
Those nested scans do not receive the workflow budget. The workflow refuses
late publication, but each nested scan can keep classifying after expiry.

## What changes

Pass the existing workflow budget to the planner's profile and conditional
specification safety scans. Direct Python callers may supply a keyword-only
budget; omitting it keeps the existing behavior. Keep the scan conditions,
privacy policy, plan ordering, budgets and artifact formats.

This change only covers the two safety scans. General planner traversal and
MCP input-side safety phases keep their existing deadline behavior.
