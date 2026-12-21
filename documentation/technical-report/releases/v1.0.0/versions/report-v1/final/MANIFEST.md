# Final Publication Package Manifest — OntoUML DirectKG `v1.0.0` Technical Report

## 1. Release, Baseline & Approval Record

| Field | Verified Value |
| --- | --- |
| **Title** | *OntoUML DirectKG `v1.0.0` — Design, Transformation Specification, Mereology Vocabulary, Software Architecture, and Verification of a Direct OntoUML-to-RDF/OWL Transformer* |
| **Author** | Pedro Paulo Favato Barcelos (`https://orcid.org/0000-0003-2736-7817`; `https://w3id.org/pedropaulofb`; no institutional affiliation declared) |
| **Software Release & Baseline** | Tag `v1.0.0` → full commit SHA `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5` (Apache License 2.0) |
| **Separate Vocabulary Baseline** | DirectKG Mereology Vocabulary (`DKGM`) `0.1.5` (`https://w3id.org/directkg/vocab/dkgm/0.1.5`, CC BY 4.0, cited separately); embedded-core ref.\ `0.1.1` |
| **Delivery Branch** | `technical-report/v1.0.0` |
| **Plan Revision (`plan-r2`, Owner Gate 1 `OK`)** | `2b7536f39bf3081980b046ed68fea026143ba1a8` |
| **Verified Evidence & Bibliography (`ev-r3`)** | `e9dd580d5005dbeb37b03ffbf0375063e94e954b` (35 verified bibliography entries) |
| **Accepted Section Reviews (`OK`)** | `d53b60b8db7565977b812337631ed3d82cfab362` (`WP-C` `r1` `OK`, `WP-D` `r1` `OK`)<br>`2b665e0a2c1bdff56757ba4dbb468ba3785bb958` (`WP-A` `r2` `OK`, `WP-B` `r2` `OK`)<br>`c9dc9573b19036e190fa8c956a552e1fc7d6769b` (`WP-E` `r1` `OK`) |
| **Approved Integrated Revision (`r2`)** | `8b4ce40df2498739383b18a923d00962a2b38061` (`documentation/technical-report/releases/v1.0.0/integrated/`) |
| **Independent Final Review (`r2`, `OK`)** | `d7a51f18417a92b6da279dcb7c4fc36c9eaacd6d` (`reviews/review-final-r2.md`) |
| **Owner Approval Gate 2** | **`OK`** (`2026-12-21`) |

*Note on revision verification:* All commit SHAs above were verified directly via `git cat-file -t` and `git log --no-abbrev-commit`. The `WP-A`/`WP-B` `r2` review record commit SHA is `2b665e0a2c1bdff56757ba4dbb468ba3785bb958`.

## 2. Exact Compiled PDF Identity

- **Filename:** `ontouml-directkg-v1.0.0-technical-report-v1.pdf`
- **Pages:** `63` (A4, `595.276 × 841.89 pts`; 3 frontmatter pages + 60 Arabic pages: §1–§9, Appendices A–B, References)
- **File size:** `993,664` bytes (PDF `1.5`, unencrypted)
- **SHA-256:** `05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae`

## 3. Integrity & Verification

At initial packaging, all 23 report files were **byte-for-byte identical** copies of the approved `integrated/` workspace at commit `8b4ce40df2498739383b18a923d00962a2b38061`; nothing was edited or recompiled during packaging. After relocation to the canonical manuscript workspace, the owner authorized a one-time filename normalization from `ontouml-directkg-v1.0.0-technical-report.pdf` to `ontouml-directkg-v1.0.0-technical-report-v1.pdf` in both `integrated/` and `final/`. The PDF bytes and manuscript source are unchanged. The corresponding `Makefile`, `BUILD.md`, this manifest and the checksum index were updated; the original package and historical approval record remain available at commit [`94b46fa36038fe012a814a63f3207f8464d7c91e`](https://github.com/pedropaulofb/ontouml-directkg/commit/94b46fa36038fe012a814a63f3207f8464d7c91e). To verify current package integrity from inside `documentation/technical-report/releases/v1.0.0/versions/report-v1/final/`:

```bash
sha256sum -c SHA256SUMS.txt
```

## 4. Packaged File Inventory

`SHA256SUMS.txt` covers all 23 copied report files plus `MANIFEST.md` (24 entries total).

| Relative Path | Bytes | Role |
| --- | ---: | --- |
| `ontouml-directkg-v1.0.0-technical-report-v1.pdf` | 993,664 | Exact approved compiled PDF (`63` pp., A4) |
| `main.tex` | 5,464 | Root LaTeX document (cover, metadata card, structure) |
| `preamble.tex` | 4,561 | Shared packages, `listings` styles, bibliography & `cleveref` setup |
| `macros.tex` | 2,206 | Semantic macros, breakable monospace, `\sha`, `\hexpair` |
| `references.bib` | 18,978 | Verified 35-entry bibliography (byte-identical to `ev-r3`) |
| `latexmkrc` | 269 | Deterministic `pdflatex` + `biber` `latexmk` configuration |
| `Makefile` | 655 | Build, fallback, and cleanup targets |
| `BUILD.md` | 4,419 | Toolchain versions, build commands, and PDF verification record |
| `build-log.txt` | 3,866 | Captured toolchain, `pdfinfo`, Biber log, and overfull-box summary |
| `editorial-changes.md` | 7,676 | Traceable log of non-substantive editorial/layout adjustments |
| `assets/figures/directkg-gufo-disjointness.pdf` | 38,464 | Vector figure converted from repository SVG (`rsvg-convert 2.58.0`) |
| `sections/sec-00-abstract.tex` | 1,935 | Abstract (`WP-E` `r1`) |
| `sections/sec-01-introduction.tex` | 12,414 | Section 1 (`WP-A` `r2`) |
| `sections/sec-02-background-related-work.tex` | 22,120 | Section 2 (`WP-A` `r2` + `N2` listing float polish) |
| `sections/sec-03-design-scope.tex` | 19,733 | Section 3 (`WP-B` `r1`/`r2`) |
| `sections/sec-04-transformation-mapping.tex` | 48,819 | Section 4 (`WP-B` `r2`) |
| `sections/sec-05-dkgm-vocabulary.tex` | 19,795 | Section 5 (`WP-C` `r1` + layout polish) |
| `sections/sec-06-architecture-interfaces.tex` | 29,010 | Section 6 (`WP-C` `r1` + `fig:arch-pipeline` polish) |
| `sections/sec-07-evaluation-examples.tex` | 36,583 | Section 7 (`WP-D` `r1` + caption/table polish) |
| `sections/sec-08-limitations-validity.tex` | 13,091 | Section 8 (`WP-D` `r1` + `\allowbreak` polish) |
| `sections/sec-09-conclusion.tex` | 5,943 | Section 9 (`WP-E` `r1`) |
| `sections/app-a-provenance-licenses.tex` | 17,825 | Appendix A (`WP-D` `r1` + `F1`/`N3` table polish) |
| `sections/app-b-quick-reference.tex` | 10,704 | Appendix B (`WP-D` `r1`) |
| `MANIFEST.md` | *(self)* | This packaging manifest and approval record |
| `SHA256SUMS.txt` | *(checksum index)* | Sorted SHA-256 index covering the 24 files above |

## 5. Publication Boundary

This package captures the final-reviewed and owner-approved technical report in the designated repository folder, with the filename and metadata normalization documented above. **External publication, Zenodo deposition, merging into `main`, release tagging, or public distribution is NOT authorized by this packaging step** and requires separate explicit authorization from the Project Owner specifying the action and destination.
