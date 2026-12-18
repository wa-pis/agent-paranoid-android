# Bound profile safety scans at two artifact workflow boundaries

On fetched main `7980eb178eb0b16a1db640e2291da52d35fb0bca`, an original one-second deadline expired
in the first real metadata classifier in each of two already-budgeted
workflows: CSV profile artifact writing and the profile precheck before
inferred-spec artifact planning. In fictional cases with twelve fields or
twelve categorical entries, each scan ran eleven more classifications before
an outer checkpoint rejected it. Neither workflow published an artifact.

Pass the existing budget to the scan in those two workflows. Keep their
existing budgets, classifiers, source-free metadata policy and publication
boundaries. Callers without a passed budget retain their existing scan.
The separate MCP inference input checks and planner's own scan, model loading,
profiler acquisition, and hard process limits are outside this change.
