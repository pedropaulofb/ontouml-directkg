# Final Publication Package Manifest — OntoUML DirectKG `v1.0.0` Technical Report (`report-v2`)

## 1. Release, Baseline, Predecessor & Approval Record

| Field | Verified Value |
| --- | --- |
| **Title** | *OntoUML DirectKG `v1.0.0` — Design, Transformation Specification, Mereology Vocabulary, Software Architecture, and Verification of a Direct OntoUML-to-RDF/OWL Transformer* (Manuscript `report-v2`) |
| **Author** | Pedro Paulo Favato Barcelos (`https://orcid.org/0000-0003-2736-7817`; `https://w3id.org/pedropaulofb`; no institutional affiliation declared) |
| **Software Release & Baseline (unchanged)** | Tag `v1.0.0` → full commit SHA `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5` (Apache License 2.0) |
| **Separate Vocabulary Baseline** | DirectKG Mereology Vocabulary (`DKGM`) `0.1.5` (`https://w3id.org/directkg/vocab/dkgm/0.1.5`, CC BY 4.0, cited separately); embedded-core ref.\ `0.1.1` |
| **Manuscript Version** | **`report-v2`** (post-completion revision of `report-v1`; revised `2026-12-21`) |
| **Delivery Branch** | `technical-report/v1.0.0-report-v2` |
| **Predecessor Package (`report-v1`, immutable)** | Commit `94b46fa36038fe012a814a63f3207f8464d7c91e` (`documentation/technical-report/releases/v1.0.0/final/`); PDF `ontouml-directkg-v1.0.0-technical-report.pdf` (`63` pp., `993,664` bytes, SHA-256 `05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae`) |
| **External Review Input** | `report-v1-deepreview-01` (`documentation/technical-report/releases/v1.0.0/external-reviews/report-v1/deepreview-01/METADATA.md`, registered at commit `608a691485beed3c3f70347cafb4664e6fd30bae`). *Boundary:* No Google DeepReview upload receipt or input fingerprint was supplied; correspondence of the reviewed artifact to `report-v1` rests on owner identification rather than cryptographic verification of uploaded bytes. |
| **Phase 6.1 Intake & Finding Catalog** | `0404b4333de2347a0036b1b2fe74d64fc66c86db` |
| **Phase 6.2a Analyst Validation Evidence** | `d547d8ea177c3aa5cd8341647bd8db14ed346f05` |
| **Phase 6.2b Independent Reviewer Assessment** | `92227ee5af2995631faffe2746abf9b3976a89f3` |
| **Approved Plan & Dispositions (`r2-plan-r2`, `R2-D01`–`R2-D06`)** | `9798db2642a6da14139731144745b6544bec4cb8` (`versions/report-v2/plan/revision-plan.md`, `versions/report-v2/feedback/feedback-disposition.md`) |
| **Phase 6.4 Drafts, Errata & Section `OK` Reviews** | `B-EV` + `B-W1`–`B-W3` (`r1`): `4a07ef491ba41f3b5e369299840b3f3c6e06c1ef` (`r1` reviews: `206bc02c692f5420ac58aa919a238286fc611a49`, incl. `B-W1` `OK`, `B-EV` `OK`, `sec-05`–`07`/`app-a`/`app-b` `OK`)<br>`B-W2` (`F-1`) & `B-W3` (`BW3-REV-01`) `r2` fixes: `1749f774c43fc6b8a73359a19708a4d3ce71ef97` (`r2` `OK`: `b243b391286a96aa8bf82ade5160563536000299`)<br>`B-W4` `sec-00` (`INT-03`): `a4a1c49dee7cfe9897dd3c2204b5fdb171ef1fcf` (`r1` review: `96ce1c41842760bda56835b6dc83ab8f03454fbf`, `sec-00` `OK`)<br>`B-W4` `sec-09` (`BW4-REV-01`): `f01970bf74db7197bb4d4e51e46755d1a4a9b6d2` (`r2` `OK`: `c53d0fcc97f49ae90db1eba6119b7cb78f8e33e6`) |
| **Integrated Revision (`report-v2`)** | `81f412267fda5998a8156107519bf077d77193b0` (`documentation/technical-report/releases/v1.0.0/versions/report-v2/integrated/`) |
| **Independent Final Review (`r1`, `OK`)** | `31c9e3047bb078f5208869477fe5fc70b0048669` (`versions/report-v2/reviews/review-final-r1.md`) |
| **Pre-Gate-2 Disposition Register & Registry Update** | `867c2c3d7aff86be3a3ab963d35b0832457cc1e5` |
| **Owner Approval Gate 2** | **`OK`** (`2026-12-21`, exact final-reviewed `report-v2` manuscript) |
| **Publication Status** | **Packaged locally in `versions/report-v2/final/` only — NOT merged, tagged, deposited, or published** |

*Note on revision verification:* All 18 commit SHAs listed above were verified directly via `git cat-file -t` (returning `commit`). The packaged PDF Git blob SHA below was verified directly via `git hash-object`.

## 2. Exact Compiled PDF Identity

- **Filename:** `ontouml-directkg-v1.0.0-technical-report-v2.pdf`
- **Pages:** `65` (A4, `595.276 × 841.89 pts`; 3 frontmatter pages: cover + `i`–`ii` Abstract/TOC; 62 Arabic pages: §1–§9, Appendices A–B, References)
- **File size:** `1,013,398` bytes (PDF `1.5`, unencrypted)
- **SHA-256:** `ed605fd09f3439b356fad26cb73136c3ecd87889b9729a00a09528d761ee2171`
- **Git blob SHA:** `5f980f68aab2d8b2ce6a49f238482cadca3621f1`

## 3. Integrity & Verification

All 23 report files in this directory are **byte-for-byte identical** copies of the approved `versions/report-v2/integrated/` workspace at commit `81f412267fda5998a8156107519bf077d77193b0`; nothing was edited or recompiled during packaging. To verify package integrity from inside `documentation/technical-report/releases/v1.0.0/versions/report-v2/final/`:

```bash
sha256sum -c SHA256SUMS.txt
```

`SHA256SUMS.txt` covers all 24 checksummed files (`23` copied files + `MANIFEST.md`, excluding `SHA256SUMS.txt` itself). `diff -qr ../integrated .` reports only `MANIFEST.md` and `SHA256SUMS.txt`.

## 4. Complete Packaged File Inventory (25 Files)

| Relative Path | Bytes | Role |
| --- | ---: | --- |
| `ontouml-directkg-v1.0.0-technical-report-v2.pdf` | 1,013,398 | Exact approved compiled PDF (`65` pp., A4; Git blob `5f980f68aab2d8b2ce6a49f238482cadca3621f1`) |
| `main.tex` | 6,347 | Root LaTeX document (`R2-D06` cover metadata, structure) |
| `preamble.tex` | 4,663 | Shared packages, `listings` styles, `report-v2` header/PDF metadata, bibliography & `cleveref` |
| `macros.tex` | 2,206 | Semantic macros, breakable monospace, `\sha`, `\hexpair` (byte-identical to `report-v1`) |
| `references.bib` | 18,978 | Verified 35-entry bibliography (byte-identical to `report-v1` / `ev-r3`) |
| `latexmkrc` | 269 | Deterministic `pdflatex` + `biber` `latexmk` config (byte-identical to `report-v1`) |
| `Makefile` | 667 | Build, fallback, and cleanup targets (`OUT_PDF = ontouml-directkg-v1.0.0-technical-report-v2.pdf`) |
| `BUILD.md` | 7,428 | Pinned input revisions, toolchain versions, commands, and PDF verification summary |
| `build-log.txt` | 3,648 | Captured toolchain, `pdfinfo`, Biber log, programmatic checks, and overfull-box summary |
| `editorial-changes.md` | 9,341 | Traceable log of `DR01-14`, `DR01-18`, `DR01-24`, `INT-05`, `INT-06`, and `R2-D06` changes |
| `assets/figures/directkg-gufo-disjointness.pdf` | 38,464 | Vector figure (byte-identical to `report-v1`) |
| `sections/sec-00-abstract.tex` | 1,960 | Abstract (`B-W4` `r1` `OK`: `a4a1c49d`) |
| `sections/sec-01-introduction.tex` | 12,852 | Section 1 (`B-W1` `r1` `OK`: `4a07ef49`) |
| `sections/sec-02-background-related-work.tex` | 23,799 | Section 2 (`B-W1` `r1` `OK`: `4a07ef49`) |
| `sections/sec-03-design-scope.tex` | 19,733 | Section 3 (byte-identical carry-forward from `report-v1`) |
| `sections/sec-04-transformation-mapping.tex` | 52,509 | Section 4 (`B-W2` `r2` `OK`: `1749f774` + `DR01-14`, `INT-05`) |
| `sections/sec-05-dkgm-vocabulary.tex` | 20,328 | Section 5 (`B-W2` `r1`/`r2` `OK`: `1749f774` + `DR01-14`) |
| `sections/sec-06-architecture-interfaces.tex` | 30,762 | Section 6 (`B-W2` `r1`/`r2` `OK`: `1749f774` + `DR01-18`) |
| `sections/sec-07-evaluation-examples.tex` | 37,272 | Section 7 (`B-W3` `r1`/`r2` `OK`: `1749f774`) |
| `sections/sec-08-limitations-validity.tex` | 15,559 | Section 8 (`B-W3` `r2` `OK`: `1749f774`) |
| `sections/sec-09-conclusion.tex` | 5,974 | Section 9 (`B-W4` `r2` `OK`: `f01970bf`) |
| `sections/app-a-provenance-licenses.tex` | 18,614 | Appendix A (`B-W3` `r1`/`r2` `OK`: `1749f774` + `DR01-24`, `INT-06`; `142/142` hex tokens intact) |
| `sections/app-b-quick-reference.tex` | 10,817 | Appendix B (`B-W2` `r1`/`r2` `OK`: `1749f774`) |
| `MANIFEST.md` | *(self)* | This packaging manifest, provenance index, and approval record |
| `SHA256SUMS.txt` | *(checksum index)* | Deterministically sorted SHA-256 index covering the 24 files above |

## 5. Publication Boundary

This package captures the exact final-reviewed and owner-approved `report-v2` technical report artifacts inside `documentation/technical-report/releases/v1.0.0/versions/report-v2/final/` only. **Final packaging does NOT authorize pull-request creation, merging into `main`, software release or tagging, Zenodo/arXiv deposition, or external distribution.** Each of those actions requires separate, explicit authorization from the Project Owner specifying the exact action and destination.
