# Publishing Documentation

## Tools And Local Preview

Primary hosting is **GitHub Pages**. MkDocs renders pages, **mike** owns
version storage, aliases and the version selector, and **mkdocs-print-site-plugin**
assembles the printable handbook. HTMLArk embeds its assets; Chrome prints PDF.
The maintainer cancelled the Cloudflare migration on 2026-11-01 because it did
not add the managed documentation functionality sought from Read the Docs.
The [Cloudflare experiment record](cloudflare-pages.md) retains actual evidence;
both Cloudflare publisher workflows are disabled in GitHub.

Newly rendered editions use the configured GitHub Pages canonical URL. Retained
historical/root/stable snapshots keep their original HTML, identity, exports and
canonical URLs. Changing the primary host does not rewrite frozen snapshots or
claim a new package acceptance.

```bash
uv sync --frozen --only-group docs --no-install-project --python 3.12
uv run --no-sync mkdocs build --strict
uv run --no-sync python -m scripts.build_documentation --output site --verify-release --state-bundle site.bundle
python3 -m http.server --directory site 8000
```

The documentation tools require Python 3.11.5 or later for patched Soup Sieve.
The package runtime still supports Python 3.11.

The complete build needs Chrome/Chromium. Pass `--browser PATH` if necessary.
It uses a temporary browser profile and blocks DNS; HTML embedding can read only
resources inside the rendered site. Documentation export never reads datasets,
receipts, credentials or user browser profiles. A plain `mkdocs serve` includes
the print page but does not generate download files.

The small project adapter verifies release evidence, attaches provenance, keeps
legacy root URLs, scopes search and packages downloads. It delegates rendering,
version storage, aliases and selector behavior to the installed tools. The
locked documentation group is separate from runtime package dependencies.

## Versions And Compatibility

| Location | Meaning |
| --- | --- |
| Site root | Maintained guide for the verified stable package; existing URLs work |
| `versions/stable/` | mike's copy alias to the selected stable guide, with selector |
| `versions/X.Y.Z/` | Guide for that exact package version, with its own search index |
| `versions/X.Y.ZrcN/` | Exact release-candidate guide, explicitly not stable |
| `versions/next/` | Current development guide or copy alias of the latest RC |
| `documentation.json` | Package version/source, documentation revision and status |
| `downloads/` | PDF, standalone HTML, Markdown source ZIP, selected-version site ZIP |

A package-version guide may receive reviewed documentation corrections while it
is current. Its metadata records the documentation commit separately from the
package release commit. **It is not an untouched snapshot of the release-era
prose**, and it does not inherit the package's exact-SHA review. Once another
package becomes current, older rendered guides remain unchanged unless an
explicitly reviewed correction is published for them. Never relabel today's
prose as guidance for an unsupported historical package.

mike stores generated versions and aliases in the `gh-pages` branch. That branch
is publication state, not a source branch. The root tree is a compatibility copy
of maintained stable guidance; it links to the native version selector. All
other versions have independent search indexes. Historical/maintainer pages
remain available through the history index but are excluded from default search.

Local builds use `refs/remotes/origin/gh-pages` when available. Fetch it first to
retain existing versions, or pass `--state-ref REF` to a local branch containing
previous native state. First publication bootstraps only the current verified
stable package; it does not manufacture earlier snapshots. A development or RC build
requires already-published stable state and preserves the complete stable root.
RC builds retain their exact version directory and move only the `next` copy
alias; later candidates preserve earlier RC directories. RC identity binds to
its tag commit once available and otherwise to the candidate source. The label
does not claim successful package publication or public acceptance.

## Publication And Release Gates

1. Finish the exact-source package release gates. Run Verify Published Release
   on main with the release tag, its exact commit and `scope=artifacts`.
   This verifies the published packages and containers before the stable site moves.
2. Add its stable version, exact release commit and successful public-verification
   run ID to `docs/releases.json`; retain prior catalog entries. Advance `stable`
   only for the publicly verified stable package. RCs stay out of this pointer.
3. Review guides and fictional installed-package examples against that package.
   Run focused documentation checks and inspect the complete export.
4. Merge the reviewed source change. The main-only Pages workflow verifies the
   catalog, builds all formats and publishes the complete Pages artifact.
5. Public verification compares exact metadata, the native stable alias/destination, entry-page hash and all four
   download hashes. **Only after that succeeds** does a separate write-scoped job
   retain the native mike Git bundle in `gh-pages`, without force-pushing.
   Then run Verify Published Release with `scope=full` to include the live site.

PR builds have read-only repository permissions and never push state. Complete
main publications are serialized. Build/export failure leaves the deployed site
untouched. A failure after Pages deployment requires restoring a retained prior
successful Pages artifact; public verification is not an atomic deployment and
there is no automatic rollback. If retaining mike state fails after successful
verification, restore the matching `documentation-mike-state` workflow artifact
before another publication, so version history is not lost. Artifacts are retained
for 90 days; `gh-pages` retains published version history.

Builds use a disposable Git repository and cannot change a developer's branches.
Local site replacement is staged and restores the prior output on handled errors
or interruptions. If another writer prevents restoration, recover the preserved
sibling `.apa-docs-backup-*` directory manually.

## Checks

```bash
uv run --no-sync pytest tests/test_documentation.py tests/test_documentation_build.py
uv run --no-sync mkdocs build --strict
```

Tests require both the documentation group and development test dependencies.
The PDF and standalone HTML contain the current navigation's user chapters,
excluding history, roadmap and documentation administration. The Markdown ZIP
preserves the full documentation source tree so reference links remain reusable;
historical pages keep their original provenance. The site ZIP contains one
selected version, without recursively including other versions or its own ZIP.


## Russian Edition

`docs/ru/` mirrors current user-guide paths. Keep translated command blocks and
review gates synchronized with their English counterpart; untranslated specialist
API tutorials and historical records must be labelled English rather than
presented as translated content. `docs/ru/quality-report.md` records example and
build evidence, including checks that were not run.

The existing theme switches to the Russian navigation for `ru/` pages. Its
bundled Russian catalog translates theme controls in each page's render context,
including the Russian search page, without changing the shared theme locale.
English / Русский links resolve within the current mike version; a missing
counterpart falls back to the other language's home with an explicit label.
Markdown language links also work in the repository. Built-in search indexes
both English and Russian, while the history classification normalizes `ru/`.
No new localization plugin or runtime dependency is required.

The combined PDF/HTML handbook is bilingual. Print-site and the export chapter
manifest exclude history, roadmap, downloads and versions for both languages.
Markdown and offline-site ZIPs include both editions. Do not make language
switches point to the unversioned production root: that would silently change
the package version when reading an older guide.

## Hosting Decision And Retained RTD Evaluation

GitHub Pages remains the selected primary host. The Cloudflare experiment was
cancelled on 2026-11-01; its successful publication and recovery observations
remain historical evidence, not a reason to maintain a second active publisher.
RTD remains a partial evaluation, superseded without accepting its uncompleted
hosting delta. The owner is disabling its project builds manually; retain RTD
configuration until remote build triggers are confirmed disabled.

## Parallel Read the Docs Preparation

The superseded experiment is in the [RTD archive](https://github.com/wa-pis/agent-paranoid-android/tree/main/openspec/changes/archive/2026-11-01-migrate-documentation-to-readthedocs). GitHub Pages
remains the accepted publication while service access and public acceptance
are incomplete. The original connected-service failure has no confirmed cause. The maintainer
subsequently imported the public project; native normal and PR builds now
succeed. The evidence and remaining serving constraints are recorded below.

### Reuse And Host Responsibilities

| Existing component | Parallel build decision |
| --- | --- |
| `mkdocs.yml`, `docs/`, bilingual theme/search | Keep; use the host-provided edition canonical URL |
| `scripts/documentation_hooks.py` | Reuse identity, scoped search, chapter inventory and all four exporters |
| `docs/releases.json` | Keep accepted stable package identities; a host alias cannot replace release evidence |
| `scripts/build_documentation.py` | Retain Pages/mike publication, compatibility root, snapshots and atomic local output |
| `scripts/build_readthedocs.py` | Render one isolated edition; no mike tree, deployment credentials, default changes or Pages writes |
| `.github/workflows/docs.yml` | Retain licenses, strict builds, focused contracts, release verification, Pages deployment and public checks |
| `scripts/verify_documentation.py` | Retain all existing public Pages checks; its mike-specific mapping is not an RTD acceptance check |
| Pages build artifacts and `gh-pages` | Retain recovery bundle, rendered output and existing 90-day retention; no cleanup during parallel testing |

Normal RTD builds use the same PDF, standalone HTML, Markdown ZIP and offline
site ZIP exporters. `documentation.json` preserves package version, package
source and documentation revision separately. A development build can describe
a released candidate while having a newer documentation revision. A tagged
build must match a clean checkout and its package tag. A stable tag is labelled as awaiting public acceptance; its build alone does
not prove a public release or agreement with the accepted catalog. This
builder does not establish an accepted stable/default mapping.

Development package versions such as `1.7.0.dev1` remain labelled development,
including when built from a tag; they cannot acquire stable status.

PR builds (`READTHEDOCS_VERSION_TYPE=external`) have a visible preview label,
`noindex`, and bilingual download pages explaining that downloads are omitted.
They do not install the export browser. Normal builds require all four exports;
a failed strict build/export leaves the previous local output intact.

### Tooling And Local Reproduction

`.readthedocs.yaml` selects Ubuntu 24.04, Python 3.12 and uv 0.11.23.
Host jobs invoke `python -m uv` through the interpreter used to install it,
so they do not depend on the installed console script being on `PATH`.
Installation uses the frozen docs-only dependency group without installing the
application. Playwright is a docs-only browser distributor; its locked version
selects Chromium for the existing PDF exporter. It does not automate accounts
or use a user's browser profile. License checking runs before rendering.

```bash
uv sync --frozen --only-group docs --no-install-project --python 3.12
uv run --no-sync python scripts/check_dependency_licenses.py
uv run --no-sync playwright install --no-shell chromium
READTHEDOCS_VERSION_TYPE=branch \
READTHEDOCS_GIT_IDENTIFIER=main \
READTHEDOCS_CANONICAL_URL=https://example.invalid/en/latest/ \
uv run --no-sync python -m scripts.build_readthedocs --output /tmp/apa-rtd/html
```

Package tags are fetched explicitly after checkout so shallow service clones
do not silently lose released package provenance. The example URL is fictional,
not a deployed project. On the host, the builder
uses `READTHEDOCS_CANONICAL_URL`, verifies `READTHEDOCS_GIT_COMMIT_HASH` against
the checkout, and writes HTML plus downloads under `READTHEDOCS_OUTPUT/html`.
Ubuntu browser libraries and fonts are declared through RTD's supported
`build.apt_packages`, based on the locked Playwright Chromium dependency list;
installation does not require an ad hoc privileged shell command. Native
execution was confirmed by build 35554945; a successful build still does not
prove public byte integrity or accepted version/default mappings.

### Account Setup And Acceptance Still Required

The Community service documents a 15-minute build limit, 7 GB memory and two
concurrent builds. Confirm the actual account plan and configured limits. The public project is
imported and produces PR checks. Owner-only work still includes reviewing the
installed GitHub App repository selection/permissions and private-variable
isolation, and configuring version activation/defaults. Build success does not
prove these settings. Do not store private environment variables or publishing credentials
in preview builds. A paid plan, custom domain or broader repository access is
not assumed. The documented GitHub App permissions are: read account email,
repository contents and metadata; write commit statuses, pull requests and
checks; read organization membership where applicable. Select only
`wa-pis/agent-paranoid-android` when granting repository access. The actual
permission screen must be reviewed before installation; these documented
permissions are not evidence of an installed or authorized app. See the
[service integration reference](https://docs.readthedocs.com/platform/stable/reference/git-integration.html).


Do not let automatic `stable` tag selection act as release acceptance. Before
switching any canonical/default URL, the remaining work must prove accepted
stable/candidate/development mappings, faithful historical documentation refs
or retained snapshots, public release evidence, bilingual navigation/search,
old links and anchors, all four downloaded hashes and rollback. Immutable old
tags lacking host configuration stay intact.

Upstream source preflight at
[RTD commit f343b74](https://github.com/readthedocs/readthedocs.org/commit/f343b74e8cbe292a2d3b8f0ed415fd9cbe1aa57a)
shows a plan-dependent constraint:
[the settings form disables the global Addons switch outside Business](https://github.com/readthedocs/readthedocs.org/blob/f343b74e8cbe292a2d3b8f0ed415fd9cbe1aa57a/readthedocs/projects/forms.py#L931),
and [the serving middleware requests injection when the global flag is enabled](https://github.com/readthedocs/readthedocs.org/blob/f343b74e8cbe292a2d3b8f0ed415fd9cbe1aa57a/readthedocs/proxito/middleware.py#L338).
Turning off an individual flyout/search option must not be assumed to remove
HTML injection. This is source-based preflight evidence, not an observation of
our project's deployed settings. Business has not been selected or purchased.

Read the Docs can inject add-ons into served HTML. The current Pages verifier
checks the exact entry-page bytes as well as download bytes: host injection
must be resolved and verified against actual served output, not accommodated
by silently dropping the entry-page integrity check. No host acceptance or
retirement of Pages is implied by a successful local build. Verify the standalone
`handbook.html` download as well as the entry page on the actual service: its
original bytes, manifest digest and ability to work offline must survive
hosting. Do not silently exempt either file from verification, assume a paid
setting exists in Community, or label an untested workaround as accepted.


References: [configuration](https://docs.readthedocs.com/platform/stable/config-file/v2.html),
[environment](https://docs.readthedocs.com/platform/stable/reference/environment-variables.html),
[build limits](https://docs.readthedocs.com/platform/stable/builds.html),
[PR previews](https://docs.readthedocs.com/platform/stable/pull-requests.html),
[browser versions](https://playwright.dev/python/docs/browsers).

### Native Service Evidence — 2026-11-01

The public project is [agent-paranoid-android](https://app.readthedocs.org/projects/agent-paranoid-android/).
[Normal build 35554945](https://app.readthedocs.org/projects/agent-paranoid-android/builds/35554945/)
succeeded at documentation revision `0991058d08067284b8346a05c62944bd71131a57`.
Its [latest edition](https://agent-paranoid-android.readthedocs.io/en/latest/)
correctly identifies package `1.7.0rc1`, package source
`64b7c8c3bbb0174fd7e159c4dfb42312045a1716`, and `Development / not stable`.
[PR build 35554849](https://app.readthedocs.org/projects/agent-paranoid-android/builds/35554849/)
also succeeded for PR #671 at `5e2115b0386e9d039d248a112003bd48722d1b91`.
These are native service results, not only GitHub build simulations. PR #671
fixed the observed `uv: not found` by invoking the installed module through
Python; all 39 checks passed before merge.

The normal build's trusted raw log retains the full `DOCS_EXPORT_MANIFEST`.
Browser-downloaded PDF, Markdown ZIP and site ZIP matched these SHA-256 values;
both ZIP CRC checks passed and all 36 handbook chapter sources were present:

| Artifact | SHA-256 from that native build |
| --- | --- |
| `handbook.pdf` | `f548b04b538f665831aa095aac89dcd983bc5279e2b0ea525d440fa4e70a92a3` |
| `handbook.md.zip` | `1781c1ceeaffba643b742851a1f299d9b6afd38eea670ceeee02bc93123ebf56` |
| `site.zip` | `b508b3e29c379d3ee8b06909fd4f413e35392d8f299ef9f79269771f579e0e84` |
| `handbook.html` inside `site.zip` | `1f774626a043fc099a3f9824b14518bfee218301663f7fb38836fd88c76a6389` |

The archived standalone HTML matched its build digest, contained no RTD/Addons
or EthicalAds scripts and had no broken local fragment links. The archived
entry HTML matched `1c8010ac5c81f28c8c8226b1845d052bcfe2445d1e6b1fd52dec7b9f459f3d01`.
This proves the downloaded archive's original files, not the direct served HTML
bytes. The public export manifest was readable in the browser and showed the
same identity, chapter inventory and digests.

Browser checks confirmed English/Russian pages, Trino search results in both
search interfaces, and the stable link reaching maintained 1.6.0 guidance on
Pages. The RTD versions page still describes parallel publication; it does not
claim a managed release catalog. RTD's automatic `stable` resolves to package
source `258c035c22408becf17ab090635710a50dda8ccc`; builds 35554830 and 35554859
failed before executing checkout commands. That immutable old tag must not be
rewritten to add host configuration.

The directly served standalone HTML renders, but its browser DOM includes
`/_/static/javascript/readthedocs-addons.js` and external EthicalAds scripts
that are absent from the archived original. Ordinary HTTP verification received
403 before reading the public identity, so the exact served entry/HTML hashes
remain unverified; do not claim a measured raw-byte mismatch. A browser rendering
or a successful normal build cannot close this integrity/offline requirement.
Community remains a parallel experiment. No paid plan, host switch, relaxed
integrity gate, secret/fork isolation or hosted rollback is accepted by this
evidence. A maintainer decision on a compatible hosting/plan path is needed
before committing to managed release refs and a canonical switch.

Isolated rejection rehearsal: [test PR #673](https://github.com/wa-pis/agent-paranoid-android/pull/673)
was closed without merging. Its final source `8056bd791e7a2adaf2e0e7b6bd81986e54fb7398`
ran [native build 35555440](https://app.readthedocs.org/projects/agent-paranoid-android/builds/35555440/),
which reached the explicit fictional rejection and exited with code 17 before
rendering; GitHub's RTD status was `FAILURE`. Earlier rehearsal revisions failed
configuration/command parsing and are not evidence of that executable path.
After the final failure, the project API still selected default `latest`, normal
build 35554945 remained successful, and a fresh browser reload showed the same
package/source/documentation identity. This verifies external-build refusal and
status/default preservation for this same-repository test, not fork/private-variable
isolation, failure after rendering, rollback or release promotion.

### Verify A Published Normal Edition Against Its Build

The RTD builder emits `DOCS_EXPORT_MANIFEST=<JSON>` in its successful normal
build log. Retain that JSON from the trusted build record together with the
checkout revision and actual edition URL. Documentation CI also retains the
normal/preview identities and normal export manifest for 90 days in
`parallel-documentation-identities`. Each baseline belongs to its own build;
PDF and archive metadata can differ between separate rebuilds even at the same
source revision. A GitHub CI build is not the baseline for a different RTD build.

To verify an actual hosted normal edition, save the exact manifest JSON from
that build's trusted log/artifact as `retained-manifest.json`, then run:

```python
import json
from pathlib import Path
from scripts.verify_documentation import verify_edition

manifest = json.loads(Path("retained-manifest.json").read_text())
identity = {key: manifest[key] for key in (
    "package_version", "package_commit", "documentation_revision", "status"
)}
# Replace this fictional URL with the actual URL recorded for that same build.
verify_edition("https://example.invalid/en/latest/", identity, manifest)
```

The CLI equivalent adds `--edition-manifest retained-manifest.json` to
`python -m scripts.verify_documentation --url URL --expected-json IDENTITY_JSON`.
Without that option, the existing Pages verification still requires the native
mike stable alias and destination identity. The normal-edition check requires
an exact public manifest match, including chapter inventory, exact entry-page
bytes, and all four downloaded file hashes. Missing evidence or any mismatch
fails verification. Do not construct the baseline from the live website itself:
changing both a file and its hosted digest must not redefine the retained build.

This verifies an edition's bytes and provenance, not release acceptance or the
host's default/version mapping. Preview builds omit downloads and cannot pass
this normal-edition gate. Host add-on injection still fails the entry-page check;
actual service configuration must resolve it before promotion. Public URLs,
managed mappings and a rollback rehearsal remain required before switching.

### Retained Pages Recovery Rehearsal

On 2026-11-01, the `documentation-site` artifact from successful
[publication run 40960334365](https://github.com/wa-pis/agent-paranoid-android/actions/runs/40960334365)
was downloaded independently of the site. Its workflow source is
`d14d3dc06af541bd89f8b047e5d54207c925e9a8`; its maintained root describes package
1.6.0/source `258c035c22408becf17ab090635710a50dda8ccc`, documentation revision
`5344b390920a55aebbba6946740bb755c199ad6a`. The new edition gate verified the
actual public Pages root, exact entry HTML, chapter inventory and four downloaded
hashes against that retained artifact. The retained export manifest SHA-256 was
`815879a5da06078b57868f33dea5b2f84b76f64d266e3139e3d5231d82dc3d93`.

In an isolated temporary copy, a deliberately changed entry page was rejected
and the known-good local default remained byte-identical. The real atomic
publication helper then restored a deliberately damaged local deployment from
the retained artifact. All 1,211 retained files matched the original hashes;
both the legacy Pages alias gate and the retained-edition gate passed after
restoration. Temporary rollback backups were cleaned up only after success.

This was a local recovery rehearsal plus a read-only public Pages check. It did
not deploy a rollback, verify RTD output, restore an RTD default or demonstrate
RTD's failure behaviour. Keep the Pages workflows, retained state and normal
release gates until the actual hosted rollback/default procedures are exercised.
