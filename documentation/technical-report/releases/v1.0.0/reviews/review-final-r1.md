# Independent Final Integrated-Report Review — `TR-v1.0.0-P4-FINAL-REVIEW` (`r1`)

| Field | Value |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-P4-FINAL-REVIEW` (`r1`) |
| **Role** | Independent Report Reviewer (read-only; isolated build in `/tmp/directkg-reviewer-build/`, PNG renders in `/tmp/directkg-final-inspect/`) |
| **Review Target Revision** | Commit **`5cba06e6c846b8b8e668aa0d5bdd3e96f4690fe0`** on branch `technical-report/v1.0.0` |
| **Integrated Workspace** | `documentation/technical-report/releases/v1.0.0/integrated/` |
| **Delivered PDF** | `ontouml-directkg-v1.0.0-technical-report.pdf` (`63` pp., `993,347` B, A4 `595.276 × 841.89 pts`, PDF `1.5`, SHA-256 `f5fe6cf430c224221902d6c68cc90f4baa28eebfc45bd149777ffab72b392315`) |
| **Software Baseline** | Tag `v1.0.0` → full commit SHA **`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`** *(independently verified via `git rev-parse v1.0.0^{commit}`)* |
| **Approved Plan (`plan-r2`)** | `2b7536f39bf3081980b046ed68fea026143ba1a8` (`plan/report-plan.md`) |
| **Verified Evidence (`ev-r3`)** | `e9dd580d5005dbeb37b03ffbf0375063e94e954b` (`evidence/references-verified.bib`, 35 entries) |
| **Accepted Section Reviews** | `WP-A` `r2` (`4b9ad656…`, `OK`), `WP-B` `r2` (`4b9ad656…`, `OK`), `WP-C` `r1` (`800de0e6…`, `OK`), `WP-D` `r1` (`800de0e6…`, `OK`), `WP-E` `r1` (`549c7f99…`, `OK`) |
| **Verdict** | **`NOT OK`** |
| **Next Recipient** | **LaTeX Editor** *(single pure layout/legibility defect **F1** in Appendix A Tables 36–37; zero substantive edits, no section re-review required; return rebuilt PDF for targeted `r2` final check)* |

---

## Executive Rationale

The technical content, substantive preservation, metadata compliance, bibliography integrity, and deterministic reproducibility of the integrated report at `5cba06e6c846b8b8e668aa0d5bdd3e96f4690fe0` are **exemplary**: all 12 section files preserve their independently accepted substance (8 byte-for-byte identical, 4 with strictly non-substantive editorial/caption-precision adjustments matching `editorial-changes.md`), `references.bib` is byte-identical to `ev-r3`, and an independent clean `latexmk` rebuild reproduced an exact 63-page, 993,347-byte PDF with zero LaTeX/Biber errors, zero undefined references/citations, and byte-identical `pdftotext` output.

However, visual inspection of the delivered PDF identified **one material layout/legibility defect (F1)** in the report's canonical checksum traceability tables — **Table 36 (`tab:app-a-checksums`) and Table 37 (`tab:app-a-runs`)** on PDF p. 55 (printed p. 52) — caused by bottom-aligned `\shortstack[l]{...\\...}` cells combined with zero inter-row spacing. Every 2-line Git blob SHA and SHA-256 digest is visually shifted upward relative to its row label and pressed flush against the preceding row's hash, creating serious visual ambiguity for readers reading or copying cryptographic digests. Because this is a pure LaTeX formatting fix (zero change to any hash, wording, or scientific claim), it routes solely to the **LaTeX Editor**, requires **no section re-review**, and clears quickly via a targeted `r2` final inspection.

---

## Detailed Verification Results

### 1. Substantive Preservation Audit (`drafts/` vs. `integrated/sections/` & `references.bib`) — **PASS**

- **Byte-for-byte identical (8 of 12 files):** `sec-00-abstract.tex`, `sec-01-introduction.tex`, `sec-02-background-related-work.tex`, `sec-03-design-scope.tex`, `sec-04-transformation-mapping.tex`, `sec-09-conclusion.tex`, `app-a-provenance-licenses.tex`, `app-b-quick-reference.tex`.
- **Non-substantive editorial diffs only (4 of 12 files, all matching `editorial-changes.md` items #4–#8):**
  - `sec-05-dkgm-vocabulary.tex`: `tab:dkgm-terms` (`\footnotesize` → `\scriptsize`, adjusted `tabularx` widths); removed redundant nested `\curie{}` inside `\code{}` on L49 and L52; `tab:dkgm-digests` (`\scriptsize` `tabular` → `\fontsize{6.3}{7.6}\selectfont` `tabularx`); added `\allowbreak` inside `UseOfUndeclaredAnnotationProperty` (L104).
  - `sec-06-architecture-interfaces.tex`: `fig:arch-pipeline` TikZ row-2 shift (`-2.15` → `-2.55`), arrow jog (`-0.48` → `-0.32`), `fill=white, inner sep=1pt` on `"separate call"` node, dashed line extended (`-1.3..-3.0` → `-1.65..-3.48`).
  - `sec-07-evaluation-examples.tex`: `tab:eval-ci-matrix` (`\small` → `\footnotesize`); `tab:eval-owl-profile` col 1 (`X` → ragged-right `L`); `lst:eval-prov-excerpt` caption tightened from `lines 37--53 and 75--82` to `selected lines 37--40, 46--52, and 75--82` *(independently verified verbatim against `examples/barcelos2026person-birth/baseline/ontology.provenance.ttl` lines 35–84)*.
  - `sec-08-limitations-validity.tex`: inserted `\allowbreak` after `/` in `memberOf/subCollectionOf/subQuantityOf` (`tab:lim-threats` L54).
- **`references.bib`:** Byte-identical to `evidence/references-verified.bib` (`35` entries; SHA-256 `3c3afcf191d2c1383eefd14a9b49768aee485651a2625304149d954ab4e95cbf`).
- **Deferred optional notes:** All 5 non-blocking notes (`review-wp-c-r1.md` Notes 2–4; `review-wp-e-r1.md` Notes N2–N3) remain explicitly documented and untouched in `editorial-changes.md`, preserving accepted prose verbatim.

### 2. Authoring Contract, Metadata & Policy Check — **PASS**

- **Authorship (`D-02`):** Single author **Pedro Paulo Favato Barcelos** (ORCID `0000-0003-2736-7817`, website `https://w3id.org/pedropaulofb`); **zero fabricated institutional affiliation**. Matches `CITATION.cff` and `pyproject.toml` at `v1.0.0`.
- **AI-Assistance Disclosure (`D-03`):** Summary on cover page (`main.tex` L70) pointing to full disclosure in `app:subsec-ai-disclosure` (`app-a-provenance-licenses.tex` L117–123), covering both software/documentation (OpenAI Codex through ChatGPT and Google Antigravity) and multi-agent report preparation (Google Antigravity under Project Owner supervision and mandatory approval gates).
- **Independence Disclaimer:** Present on cover page (`main.tex` L67), Abstract (PDF p. 2), and Appendix A.2 (L108) — explicitly states OntoUML DirectKG is *not* an official OntoUML project and *not* endorsed by OntoUML maintainers.
- **Separate DKGM Citation & License Separation:** `DKGM` `0.1.5` (`https://w3id.org/directkg/vocab/dkgm/0.1.5`, **CC BY 4.0**) is clearly separated from `ontouml-directkg` `v1.0.0` (**Apache License 2.0**), with embedded-core reference `0.1.1` and historical `0.1.4` distinguished consistently across cover, §5, and App. A.2.
- **Baseline & Spot-Checks vs. `v1.0.0`:**
  - `git rev-parse v1.0.0^{commit}` = `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`.
  - `git diff --stat v1.0.0..5cba06e6c846b8b8e668aa0d5bdd3e96f4690fe0 -- src/ vocabulary/ CITATION.cff pyproject.toml LICENSE documentation/specification/transformation-specification.md documentation/specification/open-design-issues.md` is **empty**.
  - Verified at `v1.0.0`: `src/ontouml_directkg/` = **22** `.py` modules, **3,983** lines; `transformation-specification.md` = **3,869** lines, blob `1525dcb45bb5582733a3a5791cb5a170d570949c`; DKGM `0.1.5` blob `c28be2480f9728c5f1e1df500282f9c0e9f9b07c`; DKGM `0.1.1` blob `b8f66ab08a1d33b77efcfa8b0f5b0bd0b274e87c`; all 9 repository/DKGM files checked in Table 36 match exact byte size, Git blob SHA, and SHA-256.
- **Mandatory Appendix B & Vector Figure (`D-05`):** Appendix B present (printed pp. 54–56, Tables 38–40). `assets/figures/directkg-gufo-disjointness.pdf` (38,464 B, `750 × 324 pts`, Cairo 1.18.0, SHA-256 `3aeba8739e7a6adbda5f126268c97cbb168abccf563f4f69f0ad405cbf486bc1`) matches source `documentation/site/assets/images/directkg-gufo-disjointness.svg` (SHA-256 `8ff2c0eb76c8d17dae06f48b93fb4c0ec215685340ce1279eab865949cc3b547`) faithfully on visual side-by-side comparison.
- **Section Review Coverage:** Confirmed `OK` verdict headers in `review-wp-a-r2.md`, `review-wp-b-r2.md`, `review-wp-c-r1.md`, `review-wp-d-r1.md`, and `review-wp-e-r1.md`.

### 3. Independent Clean Rebuild & Consistency Check — **PASS**

Isolated build copied from `integrated/` (excluding delivered PDF and `build-log.txt`) into `/tmp/directkg-reviewer-build/` and compiled with `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex`:

- **Exit code:** `0`
- **Output:** `63 pages, 993,347 bytes` (exact match to delivered PDF)
- **Delivered PDF SHA-256:** `f5fe6cf430c224221902d6c68cc90f4baa28eebfc45bd149777ffab72b392315` *(matches `BUILD.md` and `build-log.txt`)*
- **`pdfinfo` diff (excluding `CreationDate`/`ModDate`):** **Identical**
- **`pdftotext` diff (delivered vs. rebuilt):** **Byte-identical**
- **Independent log & `blg` audit:**
  - Fatal/LaTeX errors: **`0`**
  - Biber warnings/errors: **`0`** (`35` citekeys processed cleanly)
  - Undefined citations/references, multiply-defined labels, missing characters, `hyperref`/`biblatex`/`cleveref`/LaTeX warnings: **`0`**
  - Overfull `\vbox`: **`0`**
  - Overfull `\hbox`: **`10`** (max `40.33194 pt` on `sec-05` L104–105; see non-blocking note **N1**)
- **Text-layer (`pdftotext`) spot checks:**
  - Blank pages: **`0`**
  - Broken refs/cites (`??`, `[?]`, raw citekeys): **`0` / `0` / `0`**
  - Term counts verified: `v1.0.0` (`187`), `2ad9933b` (`14`), `10,908` (`4`), `81` (`45`), `50` (`63`), `DKGM` (`220`), `0.1.5` (`47`), `Pedro Paulo Favato Barcelos` (`13`), `not an official OntoUML` (`3`), `CC BY 4.0` (`21`), `Apache License 2.0` (`3`), `10.5281/zenodo.25256683` (`3`), `10.5281/zenodo.25256682` (`5`).

### 4. Visual PDF Inspection (`pdftoppm -png -r 140`, plus `220 dpi` zoom on `p-55`) — **FAIL (see F1)**

Inspected 19 rendered pages (`p-01`, `p-02`, `p-03`, `p-10`, `p-30`, `p-32`, `p-33`, `p-34`, `p-41`, `p-45`, `p-46`, `p-48`, `p-52`, `p-53`, `p-54`, `p-55` + zoom, `p-57`, `p-58`, `p-59`, `p-60`, `p-63`) plus `orig-svg-disjointness.png`:

- **Clean / publication quality:** Cover (`p-01`), Abstract & TOC (`p-02`–`p-03`), `Figure 1` (`p-10`, crisp vector match to source SVG), `Table 20` & `Listing 5` (`p-30`), `Tables 21–22` (`p-32`, every 40/64-char SHA sits on one crisp line), `Table 23` (`p-33`), `Figure 2` (`p-34`, `"separate call"` masked cleanly, arrow lands on Box 5 top border), `Table 29` (`p-41`), `Table 31` (`p-45`), `Listings 9–10` (`p-46`), `Table 32` & `Listing 11` (`p-48`), `Tables 33–34` (`p-52`), Conclusion (`p-53`), `Table 35` (`p-54`), `Tables 38–40` (`p-57`–`p-59`), References (`p-60`–`p-63`). Running headers/footers, guillemets (`«»`), Unicode, and math/arrow symbols render cleanly.
- **Defect found:** **Tables 36 and 37** on PDF p. 55 (printed p. 52) — see **Finding F1**.
- **Scope check for `\shortstack`:** Confirmed via `grep` across all 12 section files that `\shortstack` appears **exclusively** in `app-a-provenance-licenses.tex` (Tables 36 and 37).

### 5. Repository Integrity Check — **PASS**

- `git status --short`: **empty** (repository untouched; zero files created, modified, or deleted in `/home/antigravity/pedropaulofb/ontouml-directkg`).
- `git diff --name-only origin/main..5cba06e6c846b8b8e668aa0d5bdd3e96f4690fe0`: **ONLY** files under `documentation/technical-report/releases/v1.0.0/`.

### 6. Page Budget Assessment (`plan-r2` `D-01`) — **Non-Blocking Observation**

`plan-r2` §1.5 (`D-01`) stated a *provisional* planning target of `~22–32 pages body (excluding references and Appendices A–B)`. The rendered report contains **50 Arabic body pages** (§1–§9, printed pp. `1`–`50`) plus 1 cover, 2 frontmatter pages (`i`–`ii`), 6 appendix pages (pp. `51`–`56`), and 4 reference pages (pp. `57`–`60`) = **63 PDF pages** total. Because `D-01` did not enforce a hard page ceiling and the length reflects substantive reference material (40 tables, 11 listings, 2 vector figures, 11pt `lmodern` typography) rather than filler or bloat, **this is NOT a blocking defect**. It is flagged transparently for Owner awareness at final acceptance.

---

## Blocking Findings (Required for `OK`)

### F1 — Misaligned Bottom-Aligned `\shortstack` Digest Cells & Zero Row Separation in Tables 36 and 37
- **Location:** `integrated/sections/app-a-provenance-licenses.tex`, lines 46–73 (`tab:app-a-checksums`, **Table 36**) and lines 88–98 (`tab:app-a-runs`, **Table 37**); rendered on **PDF p. 55 (printed p. 52)**.
- **Affected Criterion:** Final integrated-report visual accuracy, table legibility, and checksum traceability.
- **Evidence:** In LaTeX, `\shortstack[l]{line1\\line2}` anchors its baseline on the **bottom** line (`line2`), whereas row labels, byte counts, and `---` cells sit on the **top** baseline. Combined with zero inter-row padding (`\addlinespace`), visual inspection at 220 dpi (`/tmp/directkg-final-inspect/p55-zoom-55.png`) shows every 2-line Git blob SHA and SHA-256 digest shifted upward by one line relative to its row label and jammed directly against the prior row's hash. Examples:
  - In **Table 36**, `CITATION.cff`'s first half (`cec45f850e58afabd452`) sits flush under `LICENSE`'s row above `CITATION.cff`; `transformation-specification.md`'s first half (`1525dcb45bb5582733a3`) sits beside `pyproject.toml`; `PyPI wheel`'s `4b286e8fe3729c711fbc32134457cb50` floats upward beside the `\midrule`.
  - In **Table 37**, Run 3 (`ResiliOnt / baseline`) Diagnostics first half (`d23d12e9ba12ba3f1cb23307dad111cf`) sits directly under Run 2 (`Binary / primary`)'s digest with no gap, visually resembling a single 3-line block.
- **Required Correction:** Replace `\shortstack[l]{...\\...}` in **both** Table 36 and Table 37 with a **top-aligned** two-line construct (e.g., `\begin{tabular}[t]{@{}l@{}}...\end{tabular}` or a small helper macro `\newcommand{\hexpair}[2]{\begin{tabular}[t]{@{}l@{}}#1\\#2\end{tabular}}` or `\parbox[t]{...}` — ensuring `tabular` retains exact monospace font sizing and zero extra horizontal overflow), and add subtle vertical separation between rows (e.g., `\addlinespace[2pt]` or `\renewcommand{\arraystretch}{1.15}` / `\addlinespace[2.5pt]` as needed so Table 36 and Table 37 stay crisp — note Tables 36–37 may naturally flow onto p. 55–56, which is completely fine). Do **not** modify any hexadecimal digit, byte count, or text.
- **Recipient:** **LaTeX Editor**
- **Dependency:** Pure editorial/formatting fix in `integrated/sections/app-a-provenance-licenses.tex` (and optionally `macros.tex` if defining a helper). **Does NOT require Technical Writer edit or section re-review.** Record the editorial adjustment in `editorial-changes.md`, rebuild cleanly, refresh `ontouml-directkg-v1.0.0-technical-report.pdf`, `build-log.txt`, and `BUILD.md` SHA-256/page count, and return for targeted **`r2` Final Review** inspecting the re-rendered Table 36–37 pages and verifying the rebuild log.

---

## Non-Blocking Polish Notes (Optional — NOT Acceptance Conditions)

These minor typographic items are acceptable as-is; the LaTeX Editor may optionally address **N1–N3** during the F1 pass if convenient (with zero text changes):

- **N1 — Overfull `\hbox` (`40.33 pt`, `28.74 pt`) on PDF p. 32 bottom (`sec-05` L104–105):** The list of 14 `owl:AnnotationProperty` CURIEs (`dcterms:title, vann:preferredNamespacePrefix, vann:preferredNamespaceUri, skos:definition,`) protrudes ~1.4 cm into the right A4 margin (unclipped, legible). Adding `\allowbreak` or wrapping that sentence with slightly looser line-breaking (`\sloppy` or discretionary breaks before `preferred`) eliminates the largest overfull boxes in the entire build.
- **N2 — Single-line listing split on PDF p. 10 bottom (`Listing 1`):** Only the first line (`:Employment a owl:Class, gufo:Kind, owl:NamedIndividual ;`) appears at the bottom of p. 10 before continuing on p. 11. Adding `float=htbp` or `\nopagebreak` / keeping short listings together avoids the orphan line.
- **N3 — Stretched inter-word space in `Table 35` (`p-54`):** Col 2 of `tab:app-a-commits` uses justified `X`, stretching `Run  49650392980  (DKGM  0.1.5  prerequisite:`. Switching col 2 to ragged-right `L` matches the rest of the report's table style.
- **N4 — Deferred reviewer precision notes (`editorial-changes.md`):** The 5 optional notes from `review-wp-c-r1.md` (Notes 2–4) and `review-wp-e-r1.md` (Notes N2–N3) remain intentionally untouched to preserve accepted section wording.

---

## Verification Boundaries & Limitations

- No software, normative specification, test, vocabulary, `drafts/`, `evidence/`, `plan/`, or `reviews/` files were modified.
- Third-party `gufo` ontology file, live W3ID HTTP resolution, and archived GitHub Actions/PR `#72` runs were not re-queried online or re-executed during final review (consistent with `plan-r2` scope and verified against the pinned repository artifacts and `ev-r3` evidence records).
- Visual inspection covered 21 key pages (cover, Abstract, TOC, all figures, all major evaluation/DKGM/architecture/limitations/appendix tables, conclusion, references start & end) rather than every single intermediate prose page; zero defects were observed on any other inspected page.
- Only the Project Owner may authorize publication once `r2` final review returns **`OK`**.
