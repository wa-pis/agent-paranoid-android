# OpenSpec Archive

Completed design changes are retained in the
[OpenSpec archive](https://github.com/wa-pis/agent-paranoid-android/tree/main/openspec/changes/archive).
The archive records accepted proposals, designs, tasks, and capability deltas;
it is implementation history rather than user documentation.

Current product direction is summarized in the [Roadmap](roadmap.md). Public
behavior is described by the canonical
[OpenSpec capabilities](https://github.com/wa-pis/agent-paranoid-android/tree/main/openspec/specs)
and the task-oriented documentation site.

## 2027-01-01 RC2 publication recheck

The [1.9.0rc2 reconciliation](development/1.9.0rc2-openspec-reconciliation.md)
confirms the same four existing archives against all ten complete requirements
and 27 scenarios. Their archive tree, original files/modes and the earlier
manifest's 23 listed overlay hashes are unchanged. The full patch census retains
24 historical blobs/modes and RC2's one additional fictional docs overlay.
No additional active proposal is
confirmed closed; no new archive move is made.

Two baseline Purpose sections now identify published RC1 and RC2 with separate
evidence; requirements and scenarios remain unchanged. Six active proposals
retain seventeen unchecked tasks, including the unfinished original refactoring
program and external/human evidence. The updated
[stable 1.9.0 plan](development/stable-release-1.9.0-plan.md) uses accepted RC2,
requires new exact-stable source/artifact acceptance and a separate stable
publication decision. Stable 1.8.2 remains recommended.

## 2026-12-30 RC1 publication recheck

The [1.9.0rc1 reconciliation](development/1.9.0rc1-openspec-reconciliation.md)
rechecks four changes already archived on December 27 and 29: JSON Schema
import, PostgreSQL DDL import, relational onboarding and seed-aware identifier
forecasts. Their ten requirements and 27 scenarios are present in canonical
baselines, including the JSON Schema phase normalizations recorded by its
original manifest. Archive payloads and historical task/evidence bytes are
unchanged. No additional active change is confirmed closed or moved in this
checkpoint.

Two capability Purpose sections now identify published candidate 1.9.0rc1;
requirement and scenario bodies are unchanged. Five active proposals retain
six unresolved external/human evidence tasks. The
[stable 1.9.0 plan](development/stable-release-1.9.0-plan.md) uses the accepted
candidate runtime and requires fresh stable-source/artifact acceptance and a
separate publication decision. Stable 1.8.2 remains recommended.

## 2026-12-27 JSON Schema reconciliation

Archived [import-json-schema-metadata](https://github.com/wa-pis/agent-paranoid-android/tree/main/openspec/changes/archive/2026-12-27-import-json-schema-metadata)
after verifying reviewed head
[`2ebc8c6`](https://github.com/wa-pis/agent-paranoid-android/commit/2ebc8c622c1222ce96dea3c41478bb4eacb79456)
and merge
[`f450359`](https://github.com/wa-pis/agent-paranoid-android/commit/f45035920c4d4bc372728ff5543eed6e1a65f790)
in [PR #815](https://github.com/wa-pis/agent-paranoid-android/pull/815), independent
correction review, applicable source gates and successful remote CI. Normal
archival adopts all four complete requirements and 16 scenarios in the canonical
[json-schema-import capability](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/specs/json-schema-import/spec.md)
for merged development.

All four original proposal/design/tasks/delta files retain their bytes. The
separate [archive disposition](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/archive/2026-12-27-import-json-schema-metadata/disposition.md)
closes baseline reconciliation without rewriting historical checkpoints; the
[report and compact manifest](development/json-schema-import-baseline-review.md)
record the evidence and retained identities. Five evidence/work-dependent
changes remain active. This reconciliation changes no runtime, activation,
dependency, version or release publication. Product-release acceptance remains
separate; published stable 1.8.2 does not include this command.

## 2026-12-25 RC2 reconciliation

Archived `feedback-release-1-8-2rc2`,
`fix-transformation-root-option-diagnostics` and
`preserve-cli-artifact-no-overwrite` after confirming delivered behavior in
accepted 1.8.2rc2 and its separately verified public documentation.
Normal archival adds two complete requirements and eight scenarios to
`artifact-contract` and `selective-source-transformation`. The release-only
change has no spec delta and uses its declared `--skip-specs` scope.

All twelve original files retain their bytes and modes. Separate dispositions
close delivery/reconciliation without rewriting historical checkpoints.
The [report and compact manifest](development/rc2-openspec-archive-review.md)
record the evidence, exact baseline bodies and unchanged payload groups.
Five evidence-dependent proposals remain open. This local reconciliation
changes no runtime, activation, dependency, version or release publication;
stable/default remains 1.8.1. The next step is the
[stable 1.8.2 plan](development/stable-release-1.8.2-plan.md).

## 2026-10-25 reconciliation

Fourteen completed changes were archived after checking their actual merge,
review and release evidence. Their requirement deltas were integrated into
`openspec/specs` by the normal archive operation; archival did not skip baseline
updates. Nine changes were already complete, and five remaining delivery gates
were reconciled with [1.7.0rc1 public acceptance](release-evidence-1.7.0rc1.md).
Historical checkpoints retain their source identities.

Four changes remain active: external 1.6 feedback intake, historical Trino
configuration evidence, bounded-profile provenance and selective transformation
follow-through. Source-row EAV pivot/unpivot remains deferred in the roadmap,
outside the completed synthetic EAV slice. Unavailable historical
settings, live/private acceptance and new preservation authority are not inferred
from release publication. See the [current work plan](https://github.com/wa-pis/agent-paranoid-android/tree/main/openspec/changes).

Baseline reconciliation retains historical RC3 refusal text in its archive and
uses the later accepted edge/load/overwrite contract in current capabilities.
New capability purposes and ADR navigation are filled explicitly; current
release requirements use the authorized candidate rather than a historical
1.6-only version. No executable behavior or authority changes with this cleanup.

The historical activation-composition fixture retains its executable/contract
tail byte-for-byte. Its maintained documentation projection was refreshed for
the corrected architecture page so forward/reverse composition remains tested;
this is not a new activation patch applied to production.

Continued feedback work also reconciles nine completed transformation delivery
tasks and their public-contract subtask with actual stable/candidate evidence.
The [remaining scope and installed replay](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/archive/2026-11-10-selective-source-transformation/release-1.7-reconciliation.md)
retain the original source identities. A subsequent [installed feedback replay](feedback-acceptance-1.7.0rc1.md)
closes the findings 1–26/section E matrix and reviewed-script replay; three
transformation composite tasks remain unchecked.

The completed conditional-formula/source-free EAV change was also archived,
bringing this reconciliation to fifteen archives. Its exact requirement delta
already matched the business-rules baseline, so the normal archive operation
needed no duplicate specification update. The deferred source-row operation is
explicitly retained in both roadmaps; it was not implemented or accepted by
archival.


## 2026-11-01 hosting decisions

The Cloudflare proposal is archived as **cancelled**, and the earlier RTD
proposal as **superseded**. These are disposition archives, not completed
capabilities. Historical incomplete checkboxes remain open. Both were archived
with `--skip-specs`; neither unaccepted hosting delta was applied to the baseline.
The baseline records the maintainer's final choice of GitHub Pages, while its
existing edition/export/public-verification requirements remain intact.

[PR #683](https://github.com/wa-pis/agent-paranoid-android/pull/683) restored links
and new canonicals; [Documentation 41336088977](https://github.com/wa-pis/agent-paranoid-android/actions/runs/41336088977)
passed main build, publication, public verification and retained mike versions.
Both Cloudflare publishers are disabled; their projects and historical snapshots
are retained. RTD project-build retirement remains manual owner follow-up and
its configuration is retained until confirmed. No migration acceptance or
package promotion is inferred from these archives.

## 2026-11-09 RC3 reconciliation

Archived `dataset-scale-estimation-performance`, `scalable-relational-generation`
and `python-315-support` after their completed tasks and
[RC3 public release evidence](release-evidence-1.7.0rc3.md) were verified.
Normal archival integrated all 15 requirements into three new baseline
capabilities: `dataset-capacity`, `scalable-relational-generation` and
`python-runtime-support`; specification updates were not skipped. Historical
benchmark JSON and activation overlay patch bytes are retained unchanged.
The patch composition tests require the archived overlays explicitly.

Four changes remain active (excluding `_template`): selective transformation,
historical Trino configuration, external feedback intake and profile provenance.
The two remaining transformation tasks are reconciled in its
[dated follow-through](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/archive/2026-11-10-selective-source-transformation/follow-through-2026-11-09.md).
Neither the owner-waived RC3 manual client check nor private scale evidence is
relabelled as completed human or public/configured capacity acceptance.

## 2026-11-10 transformation reconciliation

Archived `selective-source-transformation` after
[36 registered format combinations and three SDK stdio refusals](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/archive/2026-11-10-selective-source-transformation/registered-format-matrix-2026-11-10.md)
passed at 1,000,000 × 100. The installed runs used fictional replacement-only
inputs and the published 1.7.0rc3 package. The
[archive disposition](https://github.com/wa-pis/agent-paranoid-android/blob/main/openspec/changes/archive/2026-11-10-selective-source-transformation/disposition.md)
explains which shipped requirements were integrated and why the original
historical deltas were retained. External feedback intake, historical Trino
configuration and bounded-profile provenance remain active.

## 2026-12-15 corrective-change reconciliation

Archived `rollback-scalable-publication`,
`redact-abbreviated-transformation-flags` and
`reject-aliased-relational-key-cells` after the reviewed exact heads, successful
remote CI and ordinary merges in PRs #753–755 were verified. The complete three
requirements and thirteen scenarios already match canonical baselines; no
duplicate amendment is needed. Original proposal/tasks/delta bytes and all
historical activation patches remain unchanged. Separate archive dispositions
record current closure while preserving the original unchecked checkpoint text.

The [reconciliation and byte manifest](development/corrective-boundary-archive-review.md)
retain exact source identities and distinguish AI technical review from human
acceptance. Other evidence gaps and the separate local refactor proposals remain
open; this archival step grants no new activation, approval, source authority,
release or delivery permission.

## 2026-12-16 refactor-boundary reconciliation

Archived `separate-application-preparation`,
`decompose-transformation-execution` and
`share-transformation-final-validation-budget` after verifying the exact reviewed
head and ordinary merge in [PR #757](https://github.com/wa-pis/agent-paranoid-android/pull/757),
successful reviewed-head checks and all five successful post-merge workflows.
Normal archival newly integrated all three complete requirements and twelve
scenarios into `public-contracts` and `selective-source-transformation`; these
bodies were absent from the fetched baselines. Specification updates were not
skipped and each body now occurs once.

All fifteen original files and fourteen retained historical activation patches
remain byte-for-byte unchanged. Separate dispositions close the remote-CI and
reviewed-delivery gates while retaining unchecked historical tasks and local-only
snapshot statements. The [reconciliation and manifests](development/refactor-boundary-archive-review.md)
record the exact review/head/merge identities and distinguish technical review
from human acceptance. Remaining evidence gaps and broader adapter/performance
work stay separate. This archive changes no runtime, source access, budget ceiling,
approval, registration, activation, dependency, version or release.


## 2026-12-16 schema-deadline reconciliation

Archived `bound-schema-validation-deadlines` after verifying the exact reviewed
head and ordinary merge in [PR #758](https://github.com/wa-pis/agent-paranoid-android/pull/758),
50 successful head checks with five conditional skips and a separate successful
Read the Docs status, plus 51 successful main checks with four conditional
skips and all five successful post-merge workflows. Normal archival newly
integrated the complete one requirement and five scenarios into
`dataset-validation`; the whole body was absent from the fetched baseline and
now occurs exactly once. Specification updates were not skipped.

All six original files and fourteen retained activation patches remain
byte-for-byte unchanged. The separate disposition closes reviewed delivery
without rewriting historical unchecked tasks or local-only evidence. The
[archival review and compact manifest](development/schema-deadline-archive-review.md)
retain exact source/head/merge/review identities. Normalization/privacy traversal,
hard CPU/RSS limits and other evidence gaps stay separate. No runtime, budget
ceiling, source authority, approval, registration, activation, dependency,
version or release changes with this archive.


## 2026-12-16 PR #759 reconciliation

Archived `bound-generated-privacy-validation-deadlines`,
`bound-dataset-normalization-deadlines`, `extract-scalable-entity-writer` and
`extract-capacity-calibration` after verifying the exact reviewed head and
ordinary merge in [PR #759](https://github.com/wa-pis/agent-paranoid-android/pull/759).
The head has 50 successful GitHub checks, five conditional skips and a separate
successful Read the Docs status; main has 51 successful checks, four conditional
skips and all five successful post-merge workflows. Normal archival newly
integrated all four complete requirements and 21 scenarios into
`dataset-validation` and `public-contracts`. Every whole body was absent from the
fetched baselines and now occurs exactly once; specification updates were not
skipped.

All 28 original files and fourteen retained activation patches remain
byte-for-byte unchanged. Separate dispositions close reviewed delivery without
rewriting historical unchecked tasks, manifests or local-only evidence. The
[archival review and compact manifest](development/pr759-refactor-archive-review.md)
retain exact source/head/merge/review identities and all 27 source-baseline
hashes. Other evidence gaps, spec/profile scans and broader adapter/performance
work remain separate. This archive changes no runtime, budget ceiling, source
authority, approval, registration, activation, dependency, version or release.

## 2026-12-23 validation report overwrite reconciliation

Archived `preserve-validation-report-no-overwrite` after verifying the exact
reviewed head and signed merge in
[PR #799](https://github.com/wa-pis/agent-paranoid-android/pull/799), successful
head checks and all five successful post-merge workflows. Normal archival
newly integrates one complete requirement and five scenarios into
`artifact-contract`; the whole body was absent from the fetched baseline and
now occurs exactly once.

All five original files remain byte-for-byte unchanged. The separate
disposition closes reviewed delivery and baseline reconciliation while
retaining historical unchecked tasks and local checkpoint statements.
The [compact manifest](development/evidence/2027-validation-report-no-overwrite-archive.json)
records exact source/head/merge identities and retained historical patch hashes.
It also records the confirmed open input/report alias implementation gap;
closure is limited to #799's delivered overwrite-policy/race fix and baseline
integration, without claiming universal input-immutability compliance.
The current inventory contains five remaining active changes; their evidence
gaps are unchanged. This archive changes no runtime, source access, dependency,
activation, version or release.


## 2026-12-29 merged 1.9 development reconciliation

Normal archival of `import-postgresql-ddl-metadata`,
`repair-relational-onboarding` and `seed-aware-identifier-forecast` integrates
six complete requirements and eleven scenarios after source delivery through
reviewed #823/#820/#822 and aggregate #825 at exact main `53bc9ecb947e02f300dc5ed73b0a6a16903c5020`.
The [reconciliation](development/1.9.0-baseline-reconciliation.md) and
[manifest](development/evidence/2027-1.9.0-baseline-reconciliation.json) bind all
14 original files, full canonical bodies and 23 historical activation patches.
Original unchecked tasks and verification checkpoints remain unchanged; separate
dispositions close only reviewed development delivery and baseline integration.
The two public-documentation bodies also match draft #756's proposed additions
verbatim; other draft leftovers and closure remain separate work.

The current inventory again contains five historical evidence-dependent
changes. Human review, participant pilot, historical Trino configuration and
profile provenance gaps remain open. No runtime, budget, approval, activation,
dependency, version or release publication changes with this bookkeeping.
