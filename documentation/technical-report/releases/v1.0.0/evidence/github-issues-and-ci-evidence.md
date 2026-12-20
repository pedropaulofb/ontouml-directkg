# GitHub Release, Issues, Pull Requests, and CI Evidence (`v1.0.0`)

| Field | Value |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-P2-EVIDENCE` |
| **Evidence Revision** | `ev-r1` |
| **Retrieval Method** | Read-only `gh` CLI queries (`gh release view`, `gh issue list --state all`, `gh pr list --state all`, `gh run list`, `gh run view --log`, `gh api`) executed `2026-12-20` UTC |
| **Software Baseline** | Tag `v1.0.0` → full commit SHA `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5` *(verified via `git rev-parse v1.0.0^{}`)* |
| **Post-Release Reference** | `origin/main` HEAD `4b4efe111f7f27c8350855c6d67a04e752df38a0` (`PR #83`, merged `2026-12-20`) |

---

## 1. GitHub Release `v1.0.0` & Distribution Artifacts

- **Release URL:** `https://github.com/pedropaulofb/ontouml-directkg/releases/tag/v1.0.0`
- **Tag / Target Commit:** `v1.0.0` → `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5` (neither draft nor prerelease)
- **Published Timestamp (UTC):** `2026-12-15T21:56:37Z` (PyPI verification timestamp in release body: `2026-12-15T21:56:32.642819Z`)
- **PyPI Release:** `https://pypi.org/project/ontouml-directkg/1.0.0/` (Production/Stable classifier)
- **Version-Specific PID:** `https://w3id.org/directkg/releases/v1.0.0`
- **Zenodo DOIs (recorded in Issue `#17` & PR `#70` / `README.md`):**
  - Concept DOI: `10.5281/zenodo.25256682` (`https://doi.org/10.5281/zenodo.25256682` — added as README badge in post-release PR `#70`, commit `8f76e14` / merge `9f05780`)
  - Version DOI for `v1.0.0`: `10.5281/zenodo.25256683` (`https://doi.org/10.5281/zenodo.25256683` — recorded in Issue `#17` closure comment)
  - *Verification boundary:* These DOIs were retrieved from GitHub Issue `#17` and PR `#70` / `README.md` at `4b4efe11`; **external HTTP resolution of `doi.org` / Zenodo was NOT performed** in Phase 2.
- **Release Assets (verbatim from release body & Issue `#16` closure comment):**

| Asset | Size (bytes) | SHA-256 |
| --- | ---: | --- |
| `ontouml_directkg-1.0.0-py3-none-any.whl` | 70,420 | `4b286e8fe3729c711fbc32134457cb50472e5d3efb3f981ec857b55ec96f29c1` |
| `ontouml_directkg-1.0.0.tar.gz` | 63,053 | `c5a7721fca015cc3f6330866673e9253b67c45d5d573f75f9b419cfad91a2129` |
| `SHA256SUMS.txt` | 202 | `73b1e6c93a5144df890bb6cd3d440e92733097c8bbd0ee79f2ede63ef90ba40f` |

---

## 2. Exact `v1.0.0` GitHub Actions CI Evidence (`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`)

### 2.1 Python Compatibility Matrix — Run `49650392950` (`push` on `main`)

- **URL:** `https://github.com/pedropaulofb/ontouml-directkg/actions/runs/49650392950`
- **Overall Result:** `completed` / `success` (**9/9 jobs passed**, `0` failed)
- **Installed Packages (verified in logs):** `ontouml-directkg-1.0.0`, `rdflib-7.6.0`, `PyYAML-6.0.4`, `pytest-9.1.1`
- **Command:** `python -m pytest --rootdir=. -q tests --tb=short`
- **Exact Test Count in EVERY Job:** **`10,464 passed, 444 skipped, 2 warnings`** (total across 9 matrix jobs = `94,176` passing test executions). The 444 skipped tests are the intentionally isolated release-tooling tests executed separately (see §2.2).
- **Exact Warnings (all 9 jobs):** 2 `UserWarning` messages from `tests/transformation/test_attributes_datatypes.py:216` via RDFlib (`Code: anySimpleType is not defined in namespace XSD`, `Code: anyAtomicType is not defined in namespace XSD`).

| Runner / OS | Python | Conclusion | Start (UTC) | End (UTC) | Pytest Duration | Exact Result |
| --- | :---: | :---: | --- | --- | ---: | --- |
| `ubuntu-24.04` (x64) | 3.12 | `success` | `2026-12-15T21:21:22Z` | `2026-12-15T21:29:08Z` | 448.81s | `10464 passed, 444 skipped, 2 warnings` |
| `ubuntu-24.04` (x64) | 3.13 | `success` | `2026-12-15T21:21:22Z` | `2026-12-15T21:27:38Z` | 362.79s | `10464 passed, 444 skipped, 2 warnings` |
| `ubuntu-24.04` (x64) | 3.14 | `success` | `2026-12-15T21:21:22Z` | `2026-12-15T21:28:01Z` | 379.62s | `10464 passed, 444 skipped, 2 warnings` |
| `windows-2025` (x64) | 3.12 | `success` | `2026-12-15T21:21:22Z` | `2026-12-15T21:43:33Z` | 1296.38s | `10464 passed, 444 skipped, 2 warnings` |
| `windows-2025` (x64) | 3.13 | `success` | `2026-12-15T21:21:22Z` | `2026-12-15T21:32:36Z` | 641.09s | `10464 passed, 444 skipped, 2 warnings` |
| `windows-2025` (x64) | 3.14 | `success` | `2026-12-15T21:21:22Z` | `2026-12-15T21:34:12Z` | 732.60s | `10464 passed, 444 skipped, 2 warnings` |
| `macos-15` (ARM64) | 3.12 | `success` | `2026-12-15T21:21:23Z` | `2026-12-15T21:31:31Z` | 590.79s | `10464 passed, 444 skipped, 2 warnings` |
| `macos-15` (ARM64) | 3.13 | `success` | `2026-12-15T21:43:54Z` | `2026-12-15T21:50:06Z` | 354.70s | `10464 passed, 444 skipped, 2 warnings` |
| `macos-15` (ARM64) | 3.14 | `success` | `2026-12-15T21:43:54Z` | `2026-12-15T21:49:40Z` | 329.71s | `10464 passed, 444 skipped, 2 warnings` |

*Note:* The two macOS 3.13/3.14 jobs started at `21:43:54Z` (targeted retry after runner-availability cancellation, as noted in Issue `#17` closure).

### 2.2 Other Workflows on `v1.0.0` (`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`)

| Run ID | Workflow | Event | Status / Conclusion | Verified Details |
| --- | --- | --- | --- | --- |
| `49650392979` | `Release tooling tests` | `push` | `completed` / `success` | **Combined: `444 passed, 0 failed, 0 errors, 0 skipped`** (`test_release_metadata.py`: 111; `test_release_publish.py`: 196; `test_release_verify.py -k 'not e2e'`: 136; `test_release_verify.py -k 'e2e'`: 1). |
| `49650392980` | `Validate and publish DirectKG vocabulary` | `push` | `completed` / `success` | 5/5 jobs succeeded (`validate`, `prepare`, `publish-site / build`, `publish-site / deploy`, `publish-site / verify-publication`). |
| `49656329543` | `Publish software release` | `push` (tag) | `completed` / `success` | 4/4 applicable jobs succeeded (`prepare-and-verify`, `publish-pypi`, `publish-github-release`, `verify-published-release`); `stage-recovery-bundle` skipped (not needed). |
| `49650390411` | `CodeQL` | `dynamic` | `completed` / `success` | Static analysis completed without blocking failures. |
| `49549166140` | `Python compatibility` | `workflow_dispatch` | `completed` / `success` | Pre-tag exact-candidate matrix run cited in Issue `#16` (9/9 passed). |
| `49549176320` | `Release tooling tests` | `workflow_dispatch` | `completed` / `success` | Pre-tag exact-candidate release-tooling run cited in Issue `#16` (444 passed). |
| `49526700398` | DKGM `v0.1.5` publication & PID verification | — | `completed` / `success` | Referenced in Issues `#16`/`#17` as completed prerequisite (`56510626...`). |

**Combined distinct test count at `v1.0.0`:** **`10,464` (converter/CLI) + `444` (release tooling) = `10,908` tests** (`0` failures, `0` errors).
*Reconciliation with `tests/coverage.md`:* Earlier `tests/coverage.md` sections cite `10,727` (`#54` baseline), while the top `#67` section records `10,464` converter/CLI + `433` release-tooling = `10,897` tests. Adding 11 release-metadata tests during `#16` (`100` → `111`) accounts for the exact `10,908` total verified in `v1.0.0` CI logs.

---

## 3. Mandatory Reconciliation: Issue `#57` & PR `#72`

**Factual Discrepancy Identified in `plan-r2`:**
- `documentation/verification/v1.0.0-example-revalidation/README.md` (at `4b4efe11`, L73) states: *"Independent Documentation Reviewer acceptance is pending. Issue #57 tracks that decision."*
- PR `#72` merge commit (`a2b08d3753dfb975792687c2c454fd69f3bd4075`, merged `2026-12-17`) states: *"Integrate the independently reviewed and owner-accepted example revalidation at `d925831b14a18a66c71374f3b2026728517c4407` after successful applicable CI."*

**Verified Resolution from GitHub (`gh issue view 57 --comments` & `gh api`):**
1. The `README.md` line stating *"acceptance is pending"* was written inside the candidate commit `d925831b14a18a66c71374f3b2026728517c4407` **prior to** the reviewer issuing a verdict, and was not updated after acceptance so as not to alter the exact reviewed commit SHA.
2. **Comment `7816319716` (`2026-12-17T18:22:55Z`):** Owner explicitly recorded acceptance of the owner-forwarded independent Documentation Reviewer **`OK`** for `d925831b14a18a66c71374f3b2026728517c4407` (both prior findings resolved; 81/131 verified) and authorized merging PR `#72` subject to CI.
3. **Comment `7817062562` (`2026-12-17T18:50:32Z`):** Confirmed PR `#72` compatibility matrix run `50123434146` succeeded (9/9 jobs) plus vocabulary (`50123434189`) and release-tooling (`50123434207`) workflows; merged `d925831b14a18a66c71374f3b2026728517c4407` into `main` as `a2b08d3753dfb975792687c2c454fd69f3bd4075` (identical Git tree to PR head).
4. **Comment `7817155527` (`2026-12-17T18:54:10Z`):** Verified main publication workflow `50130731340` (5/5 jobs) and release-tooling run `50130731336` passed, checked live Examples page, and closed **Issue `#57` as `CLOSED` (`2026-12-17T18:54:14Z`)**.

**Report Writer Guidance:** State clearly that Issue `#57` / PR `#72` is **independently reviewed (owner-forwarded OK), owner-accepted, merged, published, and closed**, while noting transparently that the static sentence inside the frozen reviewed `README.md` at `d925831b...` reflects its pre-acceptance snapshot.

---

## 4. Key Closed & Open GitHub Issues (Post-Release Snapshot, `2026-12-20`)

### 4.1 Selected Closed Issues Relevant to §§1, 6, 7, 8

| Issue | Closed | Title / Relevance |
| --- | --- | --- |
| `#16` | `2026-12-16` | Automate coordinated GitHub and PyPI releases (REL-02; final bundle/SHA-256 evidence) |
| `#17` | `2026-12-16` | Publish and verify the first software release (`v1.0.0`, PyPI, Zenodo DOIs) |
| `#19` | `2026-12-16` | Vocabulary and citation metadata improvements |
| `#27` | `2026-12-07` | Add verified binary-relation conversion example (`documentation/verification/binary-relation-example/`) |
| `#36` | `2026-12-09` | Evaluate and document transformations of real-world OntoUML models (4 models, 9 runs, 81/131) |
| `#44` | `2026-12-16` | Publication & citation badges in root `README.md` (`PR #70`, `9f05780`, Concept DOI `10.5281/zenodo.25256682`) |
| `#50` | `2026-12-10` | Project motivation, rationale, and use cases (`why-directkg.md`) |
| `#51` | `2026-12-10` | Relationship between DirectKG and gUFO (`directkg-and-gufo.md`, SVG) |
| `#54` | `2026-12-09` | Omit automatically generated local filesystem locations (`prov:atLocation`) from provenance |
| `#56` | `2026-12-18` | Version-neutral wording in public docs (`PR #74`, `ec8131f`) |
| `#57` | `2026-12-17` | Revalidate and update public examples for `v1.0.0` (`PR #72`, `a2b08d3`) |
| `#58` | `2026-12-14` | OWL 2 DL conformance fixes (annotation-property & provenance declarations) |
| `#59` | `2026-12-12` | Qualified object-property cardinality restrictions (`owl:onClass`) |
| `#60` | `2026-12-14` | Source descriptions (`dcterms:description`) vs. generated comments (`rdfs:comment`) |
| `#67` | `2026-12-14` | Qualified cardinality restrictions for typed data properties (`owl:onDataRange`) |
| `#76` | `2026-12-19` | Refine Python compatibility workflow triggers (`PR #78`, `e3da9be`) |

### 4.2 Open GitHub Issues Relevant to §8 (Limitations / Post-Release Future Work)

Total PRs fetched: **21** (`21` merged, `0` open, `0` closed unmerged). Post-release open issues relevant to report §§8–9 (clearly labeled as *post-release issue tracker state*, NOT `v1.0.0` defects or normative changes):
- **`#25`** (documentation, browser): Privacy & local data processing for browser converter
- **`#29`, `#30`, `#31`, `#32`, `#79`**: Interoperability/input-format investigations (Tonto textual models, OntoUML Vocabulary Turtle, gUFO-to-DirectKG, Eclipse Papyrus profile)
- **`#34`, `#35`**: FAIRness assessment for repository and DKGM vocabulary
- **`#37`, `#38`**: Automated verification & executable docs examples
- **`#48`**: Cascading IRI collisions involving enumeration-name reconstruction *(relevant to §8!)*
- **`#49`**: Runtime protection against source-file overwrites during artifact delivery *(relevant to §8!)*
- **`#52`**: Technical report or academic paper (tracks this report workflow; `PR #77` merged `99d73ca`)
- **`#55`**: Optional normalization of malformed cardinality expressions
- **`#61`**: Optional control to omit transformation-generated comments
- **`#65`**: Exhaustive enumeration of higher-order type instances
- **`#66`**: Release-specific versions of public documentation
- **`#68`**: Optional treatment of repeated entity labels and equivalent properties (corresponding to `DK-CONF-05`!)
- **`#75`**: Remove obsolete development-version guidance and release metadata validation *(note: PR `#83` merged `2026-12-20` at `4b4efe1`, though Issue `#75` remained `OPEN` in the `2026-12-20` snapshot!)*
- **`#80`, `#81`, `#82`**: Configurable alignment with established ontologies/KGs, gUFO, and external imports
- *(Plus `#33`, `#69`: AI assessor prototype, agent workflow evolution.)*
