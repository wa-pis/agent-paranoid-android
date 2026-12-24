# 1.8.2rc2 release evidence

The signed `v1.8.2rc2` tag targets
`aa0691fa998fb79bd0259e88adc72fef10acff44`
(tree `f99b7da6dec118f1d5a2b91dcaef1c48527e2eae`); annotated tag object
`7fe612e0df943c02ee45d75f9daee66b34fdd8c9`.

[GitHub Release](https://github.com/wa-pis/agent-paranoid-android/releases/tag/v1.8.2rc2),
[PyPI](https://pypi.org/project/agent-paranoid-android/1.8.2rc2/) and three signed
images were published through
[Release](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51678924696), [PyPI](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51680614702) and
[Containers](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51678924751).
Public [artifacts-scope verification](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51681009332) passed
**13/13 jobs, no skipped or failed jobs**, on 2026-12-24. This run does not verify a later
documentation revision. The published-documentation step was intentionally
skipped for artifacts scope.

## Exact-source review and gates

[PR #806](https://github.com/wa-pis/agent-paranoid-android/pull/806) merged reviewed
head `c3837ff77a244580b5e048909d793021d618da06`; its tree equals accepted main.
The complete delta from signed RC1 `a05609d476872f9cd2f40a85863e0317792df1f1`
is 203 commits and 485 changed paths (+38,612 / −1,542 lines); 50 runtime paths
account for +2,068 / −1,277 lines. These are repository delta metrics, not
distribution sizes or a net code-reduction claim.

Independent exact-main [generation/validation review](https://github.com/wa-pis/agent-paranoid-android/pull/806#issuecomment-8047336128)
covers 31 runtime paths; [transport/CLI/transformation review](https://github.com/wa-pis/agent-paranoid-android/pull/806#issuecomment-8048000856)
covers the other 19. RC2-B1, the malformed transformation root-flag diagnostic
finding, is closed. The correction retains fixed value-free errors, argparse
rejection and no-handler dispatch. The [independent installed-artifact/control
review](https://github.com/wa-pis/agent-paranoid-android/pull/806#issuecomment-8048258994) also binds all 26 candidate PR paths and
the identical final-main tree, recording its source and artifact scopes.
These are technical AI reviews,
not an independent human security audit or native security-scan completion.

Exact-main gates all passed:

- [CI: stable CPython 3.11–3.15, wheels, profiles and integrations](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51672039104).
- [Containers: three targets, amd64 and ARM64](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51672039078).
- [Documentation](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51672039052).
- [Security](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51672039079).
- [OpenSSF Scorecard](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51672039084).

PR checks passed 51 jobs with five expected skips; main recorded 58 checks with
no incomplete or failed check. These counts retain their own head and scope.
Strict MkDocs and all 36 strict OpenSpec validations passed. The local exact-main
macOS arm64 gate on CPython 3.13.14 passed **7,322 tests, 36 skipped, 92.77%
coverage**. The final successful gate supersedes the earlier candidate run with
two activation-fixture failures; the reversible test overlay retains archived
patch bytes and byte-identical apply/reverse composition.

[Ubuntu no-publish preflight](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51672152648)
on CPython 3.12.16 passed **7,323 tests, 35 skipped, 92.77% coverage**, then built
and checked the installed base wheel and doctor. It used
`SOURCE_DATE_EPOCH=1798148526`. Skips are not executed evidence; the separate
Documentation gate covers its own locked docs environment.

The stable exact-main CI matrix includes CPython 3.15.3 final. That is distinct
from preflight's Python 3.12/base smoke and from isolated local wheel acceptance:

The exact downloaded Ubuntu wheel passed 12 isolated macOS arm64 cells with
frozen, hash-checked binary dependencies: CPython 3.11.15, 3.12.13, 3.13.14 and
3.14.2, each with base, gigachat and all profiles. Each environment verified
197 installed payload files before project execution, then ran the installed
checker, doctor, fictional demo and CSV/JSON generation with manifest safety
assertions. All 36 additional fictional diagnostic canaries passed.

Three optional local CPython 3.15.0b2 beta cells were blocked before candidate
installation by unavailable frozen binary PyYAML 6.0.3 (base/gigachat) or lz4
4.4.5 (all). No upgrade or source-build fallback was used. This is 12 passed,
zero product failures and three blocked beta cases, not 15/15; the stable
CPython 3.15.3 CI result above concerns its own artifact.

The independent static distribution inventory contains 1,858 tracked Git files,
1,859 sdist members including generated `PKG-INFO`, and 198 wheel members.
The installed-artifact review above records the actual content/RECORD checks;
static inventory counts alone are not runtime acceptance.

The [post-tag independent binding](https://github.com/wa-pis/agent-paranoid-android/pull/806#issuecomment-8048355955)
confirms the final tag and accepted-commit setting. Local identity, SSH
tag/allowed-signer and signed-acceptance validators passed
for this exact tag, commit and accepted Ubuntu hashes. Before tag push,
`RELEASE_ACCEPTED_COMMIT` was set to
`aa0691fa998fb79bd0259e88adc72fef10acff44`. These subsequent release actions
are separate from the independent reviewer's earlier read-only observation.

That artifact/control review approved RC6-S12 within exact-source, distribution
and signed-acceptance-enforcement scope, and RC6-S20 within observed GitHub-side
controls. Main requires signed commits, PRs, resolved threads and seven strict
checks, with zero required approving reviews and no configured ruleset bypass
actor. Release tags are protected against update/deletion/non-fast-forward.
The pypi environment permits main/v* and administrator bypass, without a human
reviewer gate. Default workflow tokens are read-only and cannot approve PRs;
repository action policy is unrestricted, while all 110 inspected external
action references in 11 workflows are pinned immutable SHAs. Private PyPI
administrator/Trusted Publisher settings and human identities were not inspected.
The reviewer observed the previous RC1 accepted-commit value before the later
authorized update; the reviewer changed no setting.

## Public artifact identities

The accepted Ubuntu distributions are:

- `agent_paranoid_android-1.8.2rc2-py3-none-any.whl` (478620 bytes):
  `c8c9cf471aebf2d53eb53e78878c015b23165051a5e61a82a9b5d1f70b4d42c1`.
- `agent_paranoid_android-1.8.2rc2.tar.gz` (3673859 bytes):
  `f1516d35722e2b383549c66f64cb49bebdaf7ade6cf150e8ca5cb2dd457e7904`.

Public GitHub Release and PyPI bytes match these accepted Ubuntu hashes.
Checksums, the CycloneDX SBOM and portable Sigstore bundle were published;
the artifacts-scope run checked SHA256SUMS and verified both distribution
attestations against the release workflow and exact tag using that bundle.
Public installation checks on Python 3.12 passed all eight profiles: base,
profiling, parquet, MCP, Trino, MCP/Trino, OpenAI and all. Their package hashes
were verified separately from the local installed-wheel matrix.

| Signed image | Publicly verified immutable digest |
| --- | --- |
| cli | `sha256:84df19d7b49294f848751726665d39ffd4de47fbee45741d8943798110039528` |
| generator-mcp | `sha256:314f4afa857115721a597da4c5bf15a953cd77697e1c34bf570ee0ae84a500e4` |
| trino-mcp | `sha256:a3572255a1c291393d976c088d2b97838e4b83c1c30977776af4d5513351a74c` |

The artifacts-scope run resolved both amd64 and ARM64 manifests for each
immutable digest, inspected non-empty SBOM metadata, verified keyless Cosign
signatures and GitHub provenance, then pulled and ran hardened health checks.
These are public image/artifact checks, not a native-code or human security
audit.

## Documentation and retained limits

The package source/tag/artifacts above are fixed release identities. The
post-publication EN/RU guide at documentation revision
`e3b9078ae5f68c168b1654d7af3adca86fe22e4f`
(tree `80cc52e6a1e47ee542f78cb00c8107e46aebe955`) was published through
[Pages](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51682927669).
Its remote metadata, entry/export hashes and native stable-alias checks cover
the retained stable 1.8.1 root, not the RC2 candidate edition.
The separate [full-scope verification](https://github.com/wa-pis/agent-paranoid-android/actions/runs/51683459762) passed
**13/13 jobs, no skipped or failed jobs**, on 2026-12-24, checking the packages/images for signed
`v1.8.2rc2` at `aa0691fa998fb79bd0259e88adc72fef10acff44` and the public
candidate entry page's quickstart/version markers. That entry check does not
verify candidate metadata or export hashes.

The separate [independent candidate documentation verification](https://github.com/wa-pis/agent-paranoid-android/pull/807#issuecomment-8049179580)
compares the public candidate edition against its retained native Git build
manifest, rather than trusting only a public self-manifest.

At 2026-12-24 23:11:52 UTC, the bounded read-only check verified the public
[English](https://wa-pis.github.io/agent-paranoid-android/versions/1.8.2rc2/) and
[Russian](https://wa-pis.github.io/agent-paranoid-android/versions/1.8.2rc2/ru/)
guides, both installation pages and their six exact candidate commands.
Candidate metadata identifies package source `aa0691fa998fb79bd0259e88adc72fef10acff44`
and documentation revision `e3b9078ae5f68c168b1654d7af3adca86fe22e4f`.
The entry page and four exports match retained native Git build commit
`a572559fd17cc4042115209ac93e886c6760019f`
(tree `e0692c705d7728ea135c6c37a54a5ff68d7e8a35`):

| Verified candidate file | Public SHA-256 |
| --- | --- |
| English entry page | `539220731b1554cdb2b165e501b14b968018070cbb80f7e7ddf5c2c721df4b52` |
| handbook.pdf | `9ede1100f1a9e8ddefe5cb49c39bfa4ec1fa2559ca524e55a7140f4a2c8f6ec7` |
| handbook.html | `4f7eccd251eb77fe4a9b94c3aa0fd8641cee238767cc3b784d6e584e1b7d386c` |
| handbook.md.zip | `9ac8b7d5ac097f490f92fafa16978b5f2f6f0ba1670fc3ec52c7f587786776fd` |
| site.zip | `26ec4e6985469746c73be3d0c67f973ddeebe99db18cbd7927f9bb78ac92db83` |

Stable/root and next aliases retained their expected identities; historical
version content and stable-root files were preserved. This was an HTTP/hash
and retained-state check, not browser JavaScript execution, a new package or
container test matrix, or a human security audit.

The candidate proof verifies documentation revision `e3b9078ae5f68c168b1654d7af3adca86fe22e4f`.
This later evidence-closure update records their completed results; its own
later documentation revision is not claimed to have been verified by those
earlier runs. Stable 1.8.1 remains recommended; its catalog pointer and
historical guides/evidence remain unchanged. Candidate publication updates
`versions/1.8.2rc2/` and `next`, preserving the stable default. The earlier
artifacts-scope run retains its narrower scope and intentionally skipped
documentation step.

The release packages merged fixes, refactoring, shared deadline and
publication/overwrite corrections, the fictional banking rehearsal and the
parser diagnostic fix. Banking rehearsal is not a real participant pilot.
Existing generation, SQL/read-only access, privacy, dataset approval and
transformation activation boundaries retain their accepted scope.

Independent human security audit, real participant ETL pilot, independent
competitor comparison and large relational capacity remain open. Historical
benchmarks retain their original source/artifact identity. Native security-scan
identity and private PyPI administrator/Trusted Publisher inspection remain
outside this technical AI acceptance; observed external controls must be read
within the review's explicit scope. No enterprise readiness, formal anonymity,
live-source acceptance, dataset authorization, preservation consent or new
transformation route follows from publication. Stable promotion needs its own
owner decision and applicable gates.
