# External Security Review Preparation

This is a review scope, not an audit result or a security certification.
Use a fixed commit plus a patch/hash inventory when the checkout is dirty.
Record Python/dependency versions, enabled extras and policy configuration.
Use only fictional fixtures, local temporary workspaces and stubbed providers;
never send production values or secrets to a reviewer or AI service.

## Scope And Acceptance Evidence

| Boundary | Review question | Required evidence |
| --- | --- | --- |
| SQL access | Can a request escape allowlists, read-only policy or resource budgets? | Denied query/identifier variants; bounded fake-driver timeout and result-limit tests; no live source needed |
| MCP authority | Can untrusted metadata invoke extra tools or expose source values? | Default aggregate-only tool inventory, malformed request tests, metadata-only responses and provider payload checks |
| Approval | Does execution use exactly the reviewed specification and rules? | Changed spec/rules, stale fingerprints, replay and interrupted-run tests |
| Filesystem | Can paths or symlinks escape the workspace or replace existing output? | Traversal/symlink tests, private staging permissions, atomic publication and failure cleanup |
| Data exposure | Can values escape through errors, logs, artifacts or nested payloads? | Synthetic sentinel tests across CSV, aggregate and schema-only adapters; unknown semantics remain unknown |

Start with [Safety Model](../concepts/safety-model.md),
[Threat Model](../concepts/threat-model.md) and
[Application Boundaries](../reference/application-boundaries.md).
The matching implementation guides are in `docs/agent-guides/`; read only the
ones needed for the selected boundary. Run focused tests before expanding scope.

## Deliverable

For each candidate record the immutable revision, affected public entry point,
preconditions, synthetic reproduction, expected/observed behavior and impact.
Distinguish confirmed defects from untested hypotheses. Retain summaries and
value-free diagnostics; report no source rows, credentials or provider secrets.
Track confirmed fixes with executable regressions and update OpenSpec and public
documentation when behavior changes. Rerun the same reproduction after the fix.

A maintainer-run test suite does not establish independent review. An external
reviewer and review date must be recorded before describing this as audited.

## Local Handoff Inventory

The current inventory is
`openspec/changes/project-evidence-and-onboarding/review-inventory-current.json`.
It records the main 1.8.1 baseline and SHA-256 fingerprints of selected runtime,
tests, policies, examples and review evidence. Its identity is the signed Git
commit containing it; it excludes itself and does not claim that checksums
authenticate their own delivery. It contains relative paths and hashes only.
New unlisted files are outside its coverage. Review the matching PR head.

The [historical inventory](https://github.com/wa-pis/agent-paranoid-android/blob/fcd2790b7b78cb9e79df33d5a4fc5de3ee7f3ed4/openspec/changes/project-evidence-and-onboarding/review-inventory.json)
and benchmark reports retain their original dirty-checkout identity. They are
not inventories or capacity evidence for the new main-based branch.

From the trusted checkout root, verify the supplied inventory before review:

```bash
python3 - <<'PY'
import hashlib
import json
from pathlib import Path

root = Path.cwd().resolve()
manifest = json.loads((root / "openspec/changes/project-evidence-and-onboarding/review-inventory-current.json").read_text())
changed = 0
for entry in manifest["files"]:
    name, expected = entry["path"], entry["sha256"]
    path = root / name
    if path.is_symlink() or not path.resolve().is_relative_to(root):
        raise SystemExit("Unsafe inventory path")
    if not path.is_file():
        changed += 1
        continue
    with path.open("rb") as handle:
        changed += hashlib.file_digest(handle, "sha256").hexdigest() != expected
print(f"Checked {len(manifest['files'])} files; changed or missing: {changed}")
raise SystemExit(bool(changed))
PY
```

Trust the delivery of the inventory separately; replacing both a file and its
hash defeats unauthenticated checksums. A mismatch requires a new reviewed
snapshot, not silently replacing historical benchmark evidence.

## Native Scan Launch Limitation

On 2026-12-08 the native Standard security scan refused to start because the
checkout did not match its recorded scan history. No scan ID, completed scan,
security findings or reviewed-code coverage were produced. No history was reset,
replacement scan created or target-validation guard bypassed.

Resolve the checkout/recorded-target identity through the security workbench
before retrying a native scan. This handoff inventory does not repair or override
that guard. The independent fixed-revision review remains an open task.

## Independent Technical AI Review Checkpoint

The [1.8.2rc1 evidence](../release-evidence-1.8.2rc1.md) records independent
exact-main technical AI source and artifact reviews, including unchanged-boundary
regression scope and observable GitHub-side control limits. These do not close
the independent human audit or the native scan launch limitation above. Later
documentation inventories do not replace the signed package acceptance snapshot.
