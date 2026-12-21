# Build Instructions — OntoUML DirectKG `v1.0.0` Technical Report (`report-v2`)

## 1. Pinned Inputs & Revision Traceability

| Input | Source / Revision | Git Blob SHA | Status |
| --- | --- | --- | --- |
| Software baseline | Tag `v1.0.0` → full commit SHA `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5` | — | Unchanged |
| Owner-approved plan & dispositions | `r2-plan-r2` / `feedback-disposition.md` (`9798db2642a6da14139731144745b6544bec4cb8`) | — | Approved (`2026-12-21`) |
| Predecessor package (`report-v1`) | `documentation/technical-report/releases/v1.0.0/final/` (`94b46fa36038fe012a814a63f3207f8464d7c91e`; PDF SHA-256 `05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae`) | — | Immutable predecessor |
| Accepted `sec-01-introduction.tex` | `versions/report-v2/drafts/` (`4a07ef491ba41f3b5e369299840b3f3c6e06c1ef`, `review-bw1-r1.md` `OK`) | `2076b1cf30e5e5b9ba72f252e0bb3bffaf0889d4` | Copied verbatim |
| Accepted `sec-02-background-related-work.tex` | `versions/report-v2/drafts/` (`4a07ef491ba41f3b5e369299840b3f3c6e06c1ef`, `review-bw1-r1.md` `OK`) | `c552dee16a1dc29acf89fe0e04a88545d876aa4b` | Copied verbatim |
| Accepted `sec-04-transformation-mapping.tex` | `versions/report-v2/drafts/` (`1749f774c43fc6b8a73359a19708a4d3ce71ef97`, `review-bw2-r2.md` `OK`) | `c8efebd9005ef285c15b5eb5510ec60a66afc9b9` | Copied + `DR01-14`, `INT-05` |
| Accepted `sec-05-dkgm-vocabulary.tex` | `versions/report-v2/drafts/` (`1749f774c43fc6b8a73359a19708a4d3ce71ef97`, `review-bw2-r2.md` `OK`) | `20b9cd336e3aa45acb1e0b47456d93731c4a93bd` | Copied + `DR01-14` |
| Accepted `sec-06-architecture-interfaces.tex` | `versions/report-v2/drafts/` (`1749f774c43fc6b8a73359a19708a4d3ce71ef97`, `review-bw2-r2.md` `OK`) | `5a28431ebf194908d818fa915b30e4434e5cfb08` | Copied + `DR01-18` |
| Accepted `app-b-quick-reference.tex` | `versions/report-v2/drafts/` (`1749f774c43fc6b8a73359a19708a4d3ce71ef97`, `review-bw2-r2.md` `OK`) | `22d761a1e84b062334ccd780f1785697ef286ce6` | Copied verbatim |
| Accepted `sec-07-evaluation-examples.tex` | `versions/report-v2/drafts/` (`1749f774c43fc6b8a73359a19708a4d3ce71ef97`, `review-bw3-r2.md` `OK`) | `8537450bdda1801aa5ae600fb69f22ed2659e21c` | Copied verbatim |
| Accepted `sec-08-limitations-validity.tex` | `versions/report-v2/drafts/` (`1749f774c43fc6b8a73359a19708a4d3ce71ef97`, `review-bw3-r2.md` `OK`) | `55c551838006f551fb20f47a8c2345b3182124e1` | Copied verbatim |
| Accepted `app-a-provenance-licenses.tex` | `versions/report-v2/drafts/` (`1749f774c43fc6b8a73359a19708a4d3ce71ef97`, `review-bw3-r2.md` `OK`) | `ab58a14e7ba1760ac1d32e3cc5ecd46a927de4cf` | Copied + `DR01-24`, `INT-06` |
| Accepted `sec-00-abstract.tex` | `versions/report-v2/drafts/` (`a4a1c49dee7cfe9897dd3c2204b5fdb171ef1fcf`, `review-bw4-r1.md` `OK`) | `2862b5954e1ee53f50aa9d9ed848c73a68f08543` | Copied verbatim |
| Accepted `sec-09-conclusion.tex` | `versions/report-v2/drafts/` (`f01970bf74db7197bb4d4e51e46755d1a4a9b6d2`, `review-bw4-r2.md` `OK`) | `7b7d51da74dd11efbfaf38e7d3270b7ed3e8e6e0` | Copied verbatim |
| Carried-forward `sec-03-design-scope.tex` | `releases/v1.0.0/final/sections/` (`94b46fa36038fe012a814a63f3207f8464d7c91e`, `report-v1` `OK`) | `e0bfb5c2deb3b21d3a89670ebba107fb74139f0e` | Byte-identical |
| Vector diagram asset | `releases/v1.0.0/final/assets/figures/directkg-gufo-disjointness.pdf` (38,464 B) | `1cc626720f7f99bfdccaec8269ecfb8d42fe2dc3` | Byte-identical |
| Verified bibliography (`ev-r3`, 35 entries) | `releases/v1.0.0/final/references.bib` | `92919b75cbd57e3d332bd84ec2a45857f9a016fc` | Byte-identical |
| Semantic macros | `releases/v1.0.0/final/macros.tex` | `799f23ac2c6c563ecfcad4e6fffed9ca00eb0809` | Byte-identical |
| `latexmk` config | `releases/v1.0.0/final/latexmkrc` | `c0ca22b8b199e9754cd414a28d9108755babff80` | Byte-identical |
| Integration scaffolding (`main.tex`, `preamble.tex`, `Makefile`) | Copied from `releases/v1.0.0/final/` and updated | — | `R2-D06` metadata & PDF filename |

All authorized pure editorial/layout adjustments and `R2-D06` metadata updates are itemized in [`editorial-changes.md`](editorial-changes.md).

## 2. Verified Toolchain Versions

- `latexmk`: `Latexmk, John Collins, 31 Jan. 2024. Version 4.83`
- `pdflatex`: `pdfTeX 3.141592653-2.6-1.40.25 (TeX Live 2023/Debian)`, `kpathsea version 6.3.5`
- `biber`: `biber version: 2.19`
- `pdftoppm`: `pdftoppm version 24.02.0`
- `pdfinfo`: `pdfinfo version 24.02.0`
- `pdftotext`: `pdftotext version 24.02.0`
- Key LaTeX packages: retained unchanged from `report-v1` (`fontenc` [`T1`], `inputenc` [`utf8`], `lmodern`, `microtype`, `geometry`, `amsmath`, `amssymb`, `booktabs`, `longtable`, `tabularx`, `array`, `multirow`, `graphicx`, `xcolor`, `listings` with custom `turtle`/`json`/`bash`/`python` styles and no `minted`/shell-escape, `tikz`, `enumitem`, `subcaption`, `seqsplit`, `csquotes`, `xurl`, `fancyhdr`, `biblatex` [`backend=biber,style=numeric-comp,sorting=none,doi=true,url=true,isbn=false`], `hyperref` [`hidelinks`], `cleveref` [`capitalize,noabbrev`]).

## 3. Clean Build Commands

From `documentation/technical-report/releases/v1.0.0/versions/report-v2/integrated/`:

### Primary deterministic build (`latexmk`)
```bash
latexmk -C main.tex && latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
cp main.pdf ontouml-directkg-v1.0.0-technical-report-v2.pdf
```
Or simply `make pdf` (uses `latexmkrc` and outputs `ontouml-directkg-v1.0.0-technical-report-v2.pdf`).

### Fallback manual sequence (without `latexmk`)
```bash
make fallback
# runs: pdflatex -> biber main -> pdflatex -> pdflatex -> cp
```

### Clean auxiliary files
```bash
make clean      # removes TeX/biber auxiliary files, preserves PDF
make distclean  # removes auxiliary files and generated PDF
```

*(Note: After capturing `build-log.txt`, `main.pdf` and all scratch LaTeX/Biber auxiliary files were removed from `integrated/`, leaving the clean standalone source tree plus `ontouml-directkg-v1.0.0-technical-report-v2.pdf`.)*

## 4. Delivered PDF Identity & Verification Summary

- **File:** `ontouml-directkg-v1.0.0-technical-report-v2.pdf`
- **Page count:** `65` pages (3 frontmatter pages: cover + `i`–`ii` Abstract/TOC; Arabic body + Appendices A–B + References: pages `1`–`62`)
- **Page size:** A4 (`595.276 x 841.89 pts`)
- **File size:** `1,013,398` bytes (PDF `1.5`, unencrypted)
- **SHA-256:** `ed605fd09f3439b356fad26cb73136c3ecd87889b9729a00a09528d761ee2171`
- **PDF metadata (`pdfinfo`):**
  - `Title`: `OntoUML DirectKG v1.0.0 – Technical Report (report-v2)`
  - `Author`: `Pedro Paulo Favato Barcelos`
  - `Subject`: `Technical report (manuscript report-v2, revision of report-v1) on OntoUML DirectKG v1.0.0 transformation specification, DKGM 0.1.5 vocabulary, architecture, and empirical verification`
- **Compilation & programmatic audit ([`build-log.txt`](build-log.txt)):**
  - Exit status: `0`
  - Fatal / LaTeX errors: **`0`**
  - Biber warnings / errors: **`0`** (`35` citekeys processed cleanly from `references.bib`)
  - Undefined refs/cites, multiply-defined labels, missing characters, LaTeX/package warnings: **`0`**
  - Overfull `\vbox`: **`0`**
  - Overfull `\hbox`: **`7`** minor prose/monospace instances (max `16.61 pt`; `0` in Appendix A; `0` table overflows; `0` clipping)
  - `pdftotext -layout` scan for `–-` (U+2013 + U+002D): **`0`**
  - `app-a` hex tokens vs. `report-v1`: **`142/142`** identical (exact order match)
