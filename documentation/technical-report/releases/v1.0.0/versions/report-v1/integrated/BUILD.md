# Build Instructions — OntoUML DirectKG `v1.0.0` Technical Report

## 1. Pinned Inputs & Revision Traceability

| Input | Source / Revision |
| --- | --- |
| Software baseline | Tag `v1.0.0` → full commit SHA `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5` |
| Approved report plan (`plan-r2`) | `2b7536f39bf3081980b046ed68fea026143ba1a8` (`plan/report-plan.md`) |
| Verified bibliography (`ev-r3`) | `e9dd580d5005dbeb37b03ffbf0375063e94e954b` (`evidence/references-verified.bib`, 35 entries; copied verbatim to `references.bib`) |
| Accepted `WP-E` (`r1`, `OK`) | `549c7f997ee9b2d12026e613fc92a0e34ea7e4a5` (`sec-00-abstract.tex`, `sec-09-conclusion.tex`) |
| Accepted `WP-A` (`r2`, `OK`) | `4b9ad656aefa932545206a56848ba71173dc46a4` (`sec-01-introduction.tex`, `sec-02-background-related-work.tex`) |
| Accepted `WP-B` (`r2`, `OK`) | `4b9ad656aefa932545206a56848ba71173dc46a4` (`sec-03-design-scope.tex` [`r1` carried forward], `sec-04-transformation-mapping.tex`) |
| Accepted `WP-C` (`r1`, `OK`) | `800de0e6376650eba1bae2150ab331422ae0ab41` (`sec-05-dkgm-vocabulary.tex`, `sec-06-architecture-interfaces.tex`) |
| Accepted `WP-D` (`r1`, `OK`) | `800de0e6376650eba1bae2150ab331422ae0ab41` (`sec-07-evaluation-examples.tex`, `sec-08-limitations-validity.tex`, `app-a-provenance-licenses.tex`, `app-b-quick-reference.tex`) |
| Vector diagram asset | `documentation/site/assets/images/directkg-gufo-disjointness.svg` → converted to `assets/figures/directkg-gufo-disjointness.pdf` via `rsvg-convert 2.58.0` (38,464 bytes, 750 × 324 pt) |

All non-substantive editorial adjustments made to the copies inside `sections/` are itemized in [`editorial-changes.md`](editorial-changes.md).

## 2. Verified Toolchain Versions (`D-07`)

- `pdflatex`: `pdfTeX 3.141592653-2.6-1.40.25 (TeX Live 2023/Debian)`, `kpathsea 6.3.5`
- `biber`: `2.19`
- `latexmk`: `4.83` (31 Jan. 2024)
- `rsvg-convert`: `2.58.0` (cairo `1.18.0`)
- `pdftoppm`: `24.02.0`
- `pdfinfo`: `24.02.0`
- Key LaTeX packages: `fontenc` (`T1`), `inputenc` (`utf8`), `lmodern`, `microtype`, `geometry`, `amsmath`, `amssymb`, `booktabs`, `longtable`, `tabularx`, `array`, `multirow`, `graphicx`, `xcolor`, `listings` (custom `turtle`/`json`/`bash`/`python` styles; no `minted`/shell-escape), `tikz` (`arrows.meta`, `positioning`), `enumitem`, `subcaption`, `seqsplit`, `csquotes`, `xurl`, `fancyhdr`, `biblatex` (`backend=biber,style=numeric-comp,sorting=none,doi=true,url=true,isbn=false`), `hyperref` (`hidelinks`), `cleveref` (`capitalize,noabbrev`).

## 3. Clean Build Commands

From `documentation/technical-report/releases/v1.0.0/versions/report-v1/integrated/`:

### Regenerate the vector figure (only if SVG changes)
```bash
rsvg-convert -f pdf \
  -o assets/figures/directkg-gufo-disjointness.pdf \
  ../../../../../../site/assets/images/directkg-gufo-disjointness.svg
```

### Primary deterministic build (`latexmk`)
```bash
latexmk -C main.tex
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
cp main.pdf ontouml-directkg-v1.0.0-technical-report-v1.pdf
```
Or simply `make pdf` (uses `latexmkrc` and copies `main.pdf` to `ontouml-directkg-v1.0.0-technical-report-v1.pdf`).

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

## 4. Delivered PDF Identity & Log Verification Summary

- **File:** `ontouml-directkg-v1.0.0-technical-report-v1.pdf`
- **Page count:** `63` pages (3 frontmatter pages: cover + `i`–`ii` Abstract/TOC; body + Appendices A–B + References: Arabic pages `1`–`60`)
- **Page size:** A4 (`595.276 × 841.89 pts`)
- **File size:** `993,664` bytes (PDF `1.5`, unencrypted)
- **SHA-256:** `05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae`
- **Compilation audit (`build-log.txt`):**
  - Fatal / LaTeX errors: **`0`**
  - Biber warnings / errors: **`0`** (`35` citekeys processed cleanly from `references.bib`)
  - Undefined citations / references, multiply-defined labels, missing characters, `hyperref`/`biblatex`/`cleveref` warnings: **`0`**
  - Overfull `\vbox`: **`0`**
  - Overfull `\hbox`: **`8`** minor instances (max `16.61 pt`, all strictly prose/camelCase monospace terms well within the A4 white margin; zero table overflows, zero clipping)
