# 1.8.2 release evidence

Stable 1.8.2 source/artifact acceptance, publication and public verification
are pending. This is a preparation record, not a signed acceptance manifest;
no stable hashes, approvals, gate results or image digests are asserted here.

Preparation starts from main `f58278267c2d55d7a4e6cc0c78e0ba474b0237fa`,
the merge of [PR #809](https://github.com/wa-pis/agent-paranoid-android/pull/809).
Its tree equals reviewed head `c1425634d5b773631e1afe5c04c3b232f62299e6`.
These are preparation-base identities, not the final stable release SHA.
The immutable accepted candidate remains `v1.8.2rc2` at
`aa0691fa998fb79bd0259e88adc72fef10acff44`.

The full comparison with that candidate must contain only permitted release
metadata. Independent scope review classifies the exact three-name active
OpenSpec inventory expectation change as archive metadata: enumeration, the
equality assertion, scenarios and runtime/safety coverage are unchanged.
The stable preparation additionally updates only the hard-coded stable-version
expectation in that test. Neither classification permits other test edits.
Fresh independent review must bind the complete final stable SHA and artifacts.

Before signing, record that SHA/tree, closed findings, actual scoped reviews,
five successful exact-main workflows, full release gate, strict OpenSpec/MkDocs,
and fresh Ubuntu wheel/sdist hashes. The signed manifest retains its four gate
entries; Scorecard is separate evidence. Historical RC2 runs and digests cannot
be substituted. No accepted-commit setting or tag is changed by preparation.

After explicit publication authorization, record Release/PyPI/container runs,
public distribution/hash-pinned installations, attestations and three signed
multi-platform image digests. Verify artifacts before advancing the stable
catalog. Separately bind the documentation revision, Pages verification and
retained mike state, EN/RU entry points, metadata/four export hashes and full
public-release checks. The catalog stays on verified 1.8.1 until those artifact
requirements are met.

The [stable plan](development/stable-release-1.8.2-plan.md) defines the sequence.
[RC2 evidence](release-evidence-1.8.2rc2.md) and historical release/ADR records
retain their original source, artifact and review limits. Technical AI reviews
do not close human-review or participant-pilot tasks. See
[release status](1.8.2-release-status.md) for current readiness.
