# Bound generated-row privacy validation by the caller deadline

## Why

At merged main `31ed9b3595c7da1f8255b05acfc225af82bbdc38`, the mandatory
generated-row privacy checker accepts no invocation budget. Finite fictional
public-generation probes expire a one-second controlled clock inside mandatory
privacy work. Mixed generation with optional reports disabled returns six rows
after expiry and starts eleven further detector calls. A separate negative-mode
probe expires in the first of twelve field-policy preparations, continues eleven
more and returns after expiry; its null cells do not call the value detector.
Valid generation rejects only later at schema entry. The privacy policy still
runs; the defect is missing cooperative time enforcement, not a content-policy
bypass.

## Change

Add an optional keyword-only internal budget to the generated-row privacy helper.
Check the original deadline at entry, completion, field-policy preparation,
entity/row/cell traversal and early failure returns. Forward the same budget at
its three production callers: validation reports, mandatory generated-data
validation and PostgreSQL SQL rendering. Do not charge/reset native/business
rule-work units, change privacy classification or enable any new source access.

Keep normalization's independently observed delayed rejection as separate debt.
See [design](design.md) and [tasks](tasks.md).
