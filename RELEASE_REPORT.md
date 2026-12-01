# DriveLens public release preparation

Prepared December 1, 2026. This is a reviewed export, not a clone of the
original Git repository. No original history is included in the new repository.

## Outcome

The release application passes its enabled tests and startup checks. Publication
has not occurred. The release is prepared for owner review; no files are staged,
no commit exists, and no remote has been configured.

## Source and preservation

The export was taken from original branch `v2-sidebar-navigation`, commit
`be35077368b46ae33520f9b68723dfa1196e7413`, using current working-tree files.
It includes the pre-existing uncommitted versions of `page_presentation.py` and
`pages/add_model.py`; it is not represented as an exact export of that commit.
Source hashes are in `RELEASE_MANIFEST.json`.

After validation, all original tracked-file hashes, HEAD, refs, and index hash
matched the pre-copy snapshot. Portfolio file hashes and inventory also matched.
No application, portfolio, Git history, AWS resource, or original deployment
configuration was modified by this preparation. Tests ran against the release
copy and disposable test storage. No original Git commands that change state
were used.

## Included and excluded files

The exact publication allowlist is `PUBLICATION_FILES.txt`. The source-file
inventory and documented release-copy edits are in `RELEASE_MANIFEST.json`.

Included: application modules, seven application pages, public model metadata,
the six-model benchmark CSV, initially empty job/execution registries, tests and
synthetic fixtures, WorldLens Figure 5 and lossless crops, the safe Streamlit
theme configuration, and project/attribution/publication documentation.

Excluded: original `.git`, all legacy GIFs and their comparison metadata,
the unconfirmed hero illustration, `portfolio/`, virtual environments from the
original project, credentials, subscriber records, approvals, real job artifacts,
archives, deployment bundles, patches, and the obsolete Day 1 README.

The ignored `.venv/` in this directory is only a local validation environment.
It is excluded from the publication allowlist and Git.

## Exact adaptations in the release copy

| File | Change |
|---|---|
| `pages/overview.py` | Replace the excluded hero image with the existing SVG brand mark |
| `tests/test_visual_assets.py` | Explicitly skip one legacy GIF/crop integrity test |
| `tests/test_readiness.py` | Assert Unknown for absent local GIF examples; retain benchmark eligibility checks |
| `requirements.txt` | Pin the three direct runtime dependencies to tested installed versions |
| `.gitignore` | Exclude credentials, private runtime directories, archives, legacy media, portfolio and local validation files |
| `.gitattributes` | Define text normalization and PNG binary handling |

Added documentation and inventories: `README.md`, `THIRD_PARTY_NOTICES.md`,
`LICENSING.md`, `requirements-dev.txt`, `requirements-lock.txt`,
`DEPENDENCIES.json`, `RELEASE_MANIFEST.json`, `VALIDATION_RESULTS.json`,
`RELEASE_REPORT.md`, `PUBLISH.md`, and `PUBLICATION_FILES.txt`.

## Validation

| Check | Result |
|---|---|
| Python syntax | All release Python files parsed |
| Python version | 3.12.16 |
| Streamlit / pandas / Plotly / Pillow | 1.64.0 / 3.0.5 / 7.1.0 / 12.3.0 |
| Dependency consistency | `pip check`: no broken requirements |
| Unit and Streamlit tests | 48 discovered; 47 passed, 1 explicitly skipped; no failures/errors |
| Page startup | All seven pages rendered under Streamlit AppTest without exceptions |
| Live local server | Loopback root and health endpoints returned HTTP 200; server stopped afterward |
| Figure integrity | Included original figure and crops passed hash and pixel/crop checks |
| Comparisons | Existing suite covers all 30 ordered model pairs |
| Secret pattern scan | No matched AWS/OpenAI/GitHub keys or private key headers in release files |
| Excluded-file scan | No legacy GIFs, portfolio, deployment archives or private key files in publication files |
| Original integrity | Tracked files, HEAD, refs, index and portfolio unchanged |

### Environment limitations

A clean package-index install was attempted but could not resolve the pinned
Streamlit distribution in this environment. The isolated local validation venv
was populated offline from 38 already-installed distributions, then checked with
`pip check` and used for the final tests and startup checks. This verifies the
observed environment; it does not prove a fresh public-index installation works.
`requirements-lock.txt` records observed versions, not wheel hashes.

Python 3.12's restrictive temporary-directory ACLs failed in this managed Windows
session. The validation harness used normal inherited Windows permissions for
new directories beneath the authorized task-temp directory. No existing ACLs,
application logic, or source files were changed for that workaround. Test results
were obtained with this harness; a standard end-user Windows run was not claimed.

No live OpenAI requests, GPU jobs, external result computations, AWS changes,
production security verification, or browser-based visual review were performed.
The AI provider tests use mocked responses. Secret scanning uses known patterns
and is not a proof that every possible confidential value is absent.

## Attribution and licensing

WorldLens v1 HTML and its arXiv license link explicitly identify CC BY-SA 4.0.
Included reconstruction crops preserve source metadata and are accompanied by
author credit, source/license links, modification notices, and the same license.
The original source-figure SHA-256 was checked against its supplied metadata;
the live remote image bytes were not downloaded for an independent hash comparison.

The 36 CSV metric values were visually cross-checked against WorldLens v1
Table 1. Metric values match; the source paper is internally inconsistent about
MagicDrive's venue year (Table 1 says ICLR 2023, later tables say ICLR 2024).
The release retains the original application's ICLR 2024 label. No benchmark
computation was reproduced. Paper-derived material is attributed separately
from the owner's application code.

The legacy GIF redistribution question is avoided in this new history by not
including the GIFs or their metadata. The original hero image is also excluded
pending provenance confirmation. The existing SVG mark is retained from the
owner's code; independent trademark clearance is not claimed.

Dependency licenses were inspected through installed distribution metadata;
packages are not vendored in publication files. See `DEPENDENCIES.json` and
`THIRD_PARTY_NOTICES.md`.

**Owner decision still pending:** a source-code license. No permissive license
was selected on the owner's behalf. The project may be presented as publicly
visible source, but should not be described as permissively open source until
the owner selects a license. Third-party CC BY-SA permissions remain intact.

## Missing presentation items

Verified live-application URL, portfolio URL, demo video, and reviewed product
screenshots are pending. No placeholder URLs or unverified screenshots are
published. These omissions do not prevent local application use.

## Publication

Follow `PUBLISH.md` only after owner approval. Stage only `PUBLICATION_FILES.txt`
entries. Re-run validation and inspect the staged diff if anything changes.
No original history repair or force push is needed for this fresh export.
