# Restore branch CI acceptance

## Why

The exact-commit CI run exposed stale dependency locks, an unavailable Debian
package revision, an obsolete query example assertion and reviewed scanner
false positives. These must be resolved before release-candidate acceptance.

## What changes

- Refresh only the six dependency packages reported by the hash-locked audit.
- Apply available Bookworm updates to installed base-image packages, retaining
  the PCRE2 fixed version floor. A second scan exposed fixed base-package issues
  beyond PCRE2 after builds resumed.
- Align both database query examples with source policy 1.1.
- Ignore only eight reviewed historical scanner fingerprints; annotate the
  synthetic fixture inline. Keep all scanner rules and history scanning enabled.
- Set DuckDB scratch configuration before disabling external access, and
  disable it before registering or consuming digests. Native constructor option
  iteration differs across platforms. Preserve all remaining backend controls.
  Apply the same setup order to the two isolated benchmark-script connections.

## Compatibility

No source access, generated-data contract or production budget is broadened.
This is unreleased release-candidate work. Remote gates remain required.
