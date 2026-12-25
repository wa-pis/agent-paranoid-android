# Disposition: Published RC2 and reconciled release bookkeeping

On 2026-12-25 UTC, all nine tasks were confirmed against accepted source
`aa0691fa998fb79bd0259e88adc72fef10acff44`, immutable signed `v1.8.2rc2`,
public artifact verification and the later documentation closure on fetched
main `800758d7d62545cc24c20f5170c2f96fca4ef05d`.
The [release evidence](../../../../docs/release-evidence-1.8.2rc2.md) retains
separate source, artifact and public-documentation acceptance scopes.

This change declares `skip_specs: true` and contains no capability delta;
archival used `--skip-specs` without disabling validation. All three original
files retain their exact bytes and modes. Existing supply-chain, maturity and
activation contracts are unchanged. The
[reconciliation report](../../../../docs/development/rc2-openspec-archive-review.md)
and [manifest](../../../../docs/development/evidence/2027-rc2-openspec-archive.json)
bind the historical source and local archive checkpoint.

This is local archive preparation, not stable promotion or publication.
Stable/default remains 1.8.1. Human review, actual participant pilot and other
external evidence tasks remain open; no dataset or new activation is approved.
