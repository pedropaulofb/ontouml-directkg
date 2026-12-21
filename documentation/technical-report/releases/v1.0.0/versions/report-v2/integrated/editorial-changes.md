# Editorial Changes Log — Phase 6.5a Successor Integration (`TR-v1.0.0-R2-P6.5-ED`)

All 11 independently accepted modified section fragments were copied from `versions/report-v2/drafts/` and all 5 byte-identical carried-forward files were copied from `releases/v1.0.0/final/` into `versions/report-v2/integrated/`. No file in `report-v1` (`releases/v1.0.0/final/`), `external-reviews/`, `drafts/`, `evidence/`, `plan/`, `reviews/`, `README.md`, `prompts/`, or project source/docs/vocab/tests/examples was modified.

- **Substantive technical/scientific changes:** **None (`0`).**
- **Citation-key renames or new/removed references:** **None (`0`).** (`references.bib` is byte-identical to `report-v1` / `ev-r3`: `35` verified entries.)
- **Hex token modifications in `app-a`:** **None (`0`).** (`142/142` hex tokens verified identical and in exact order vs. `report-v1`.)
- **Original accepted artifacts or predecessor files overwritten:** **None (`0`).**

## 1. Input Inventory — Carried-Forward vs. Updated

| File (under `integrated/`) | Source | Commit / Review Record | Change in `report-v2` Integration |
| --- | --- | --- | --- |
| `sections/sec-00-abstract.tex` | `drafts/` | `a4a1c49dee7cfe9897dd3c2204b5fdb171ef1fcf` (`review-bw4-r1.md`, `OK`) | Copied verbatim |
| `sections/sec-01-introduction.tex` | `drafts/` | `4a07ef491ba41f3b5e369299840b3f3c6e06c1ef` (`review-bw1-r1.md`, `OK`) | Copied verbatim |
| `sections/sec-02-background-related-work.tex` | `drafts/` | `4a07ef491ba41f3b5e369299840b3f3c6e06c1ef` (`review-bw1-r1.md`, `OK`) | Copied verbatim |
| `sections/sec-03-design-scope.tex` | `final/sections/` | `94b46fa36038fe012a814a63f3207f8464d7c91e` (`report-v1` `OK`) | Byte-identical carry-forward |
| `sections/sec-04-transformation-mapping.tex` | `drafts/` | `1749f774c43fc6b8a73359a19708a4d3ce71ef97` (`review-bw2-r2.md`, `OK`) | `DR01-14`, `INT-05` |
| `sections/sec-05-dkgm-vocabulary.tex` | `drafts/` | `1749f774c43fc6b8a73359a19708a4d3ce71ef97` (`review-bw2-r2.md`, `OK`) | `DR01-14` |
| `sections/sec-06-architecture-interfaces.tex` | `drafts/` | `1749f774c43fc6b8a73359a19708a4d3ce71ef97` (`review-bw2-r2.md`, `OK`) | `DR01-18` |
| `sections/sec-07-evaluation-examples.tex` | `drafts/` | `1749f774c43fc6b8a73359a19708a4d3ce71ef97` (`review-bw3-r2.md`, `OK`) | Copied verbatim |
| `sections/sec-08-limitations-validity.tex` | `drafts/` | `1749f774c43fc6b8a73359a19708a4d3ce71ef97` (`review-bw3-r2.md`, `OK`) | Copied verbatim |
| `sections/sec-09-conclusion.tex` | `drafts/` | `f01970bf74db7197bb4d4e51e46755d1a4a9b6d2` (`review-bw4-r2.md`, `OK`) | Copied verbatim |
| `sections/app-a-provenance-licenses.tex` | `drafts/` | `1749f774c43fc6b8a73359a19708a4d3ce71ef97` (`review-bw3-r2.md`, `OK`) | `DR01-24`, `INT-06` |
| `sections/app-b-quick-reference.tex` | `drafts/` | `1749f774c43fc6b8a73359a19708a4d3ce71ef97` (`review-bw2-r2.md`, `OK`) | Copied verbatim |
| `assets/figures/directkg-gufo-disjointness.pdf` | `final/assets/figures/` | `94b46fa36038fe012a814a63f3207f8464d7c91e` (`report-v1` `OK`) | Byte-identical carry-forward |
| `references.bib` | `final/` | `94b46fa36038fe012a814a63f3207f8464d7c91e` (`ev-r3` `OK`) | Byte-identical carry-forward |
| `macros.tex` | `final/` | `94b46fa36038fe012a814a63f3207f8464d7c91e` (`report-v1` `OK`) | Byte-identical carry-forward |
| `latexmkrc` | `final/` | `94b46fa36038fe012a814a63f3207f8464d7c91e` (`report-v1` `OK`) | Byte-identical carry-forward |
| `main.tex`, `preamble.tex`, `Makefile` | `final/` (base) | `r2-plan-r2` (`9798db2642a6da14139731144745b6544bec4cb8`) | `R2-D06` metadata & PDF filename |

## 2. Implemented Pure Editorial / Layout Fixes & `R2-D06` Metadata

| Finding / ID | File (under `integrated/`) | Location | Exact Change Made | Verification |
| --- | --- | --- | --- | --- |
| **`DR01-14`** | `sections/sec-04-transformation-mapping.tex` | Listing 3 (`L169`), Listing 4 (`L271`) | Added `float=htbp` to `\begin{lstlisting}[...]` options on both listings (matching `sec-02` Listings 1–2 convention). | Visually confirmed on PDF pp. 23 & 26: Listings 3 and 4 remain completely intact with captions; zero splits, zero table interruptions. |
| **`DR01-14`** | `sections/sec-05-dkgm-vocabulary.tex` | Listing 5 (`L33`) | Added `float=htbp` to `\begin{lstlisting}[...]` options. | Visually confirmed on PDF p. 31: Listing 5 remains completely intact with caption. |
| **`DR01-18`** | `sections/sec-06-architecture-interfaces.tex` | Table 24 (`L59`, `L63`) | Moved `--` outside `\ruleid{}`: `\ruleid{DK-DAT-01}--\ruleid{02}/\ruleid{04}--\ruleid{05}` and `\ruleid{DK-CLS-10}--\ruleid{11}` so `macros.tex`'s hyphen break penalty no longer blocks en-dash ligatures. | Visually confirmed on PDF p. 36 and via `pdftotext -layout`: crisp en-dashes (`–`) render (`DK-DAT-01–02/04–05`, `DK-CLS-10–11`). |
| **`DR01-24`** | `sections/app-a-provenance-licenses.tex` | Table 36 (`L58, L60, L62, L88, L90, L92`: 6 cells) & Table 37 (`L107, L109, L111, L115, L117, L121`: 4 + 6 = 10 cells) | Replaced all `16` literal `---` placeholders inside `\ttfamily` columns (`Git Blob SHA`, `Ontology`, `Provenance`) with `\textnormal{---}`, matching Table 36's solid em-dash in the roman `Bytes` column. | Visually confirmed on PDF pp. 57–58; `pdftotext -layout` scan returns **`0`** occurrences of `–-` (U+2013 + U+002D); `142/142` hex tokens byte-identical. |
| **`INT-05`** | `sections/sec-04-transformation-mapping.tex` | Table 14 (`L306`) | Changed column spec `llX` → `llL` (`>{\raggedright\arraybackslash}X` defined in `preamble.tex`). | Visually confirmed on PDF p. 27: ragged-right column 3 cleanly spaced with zero stretched inter-word gaps. |
| **`INT-06`** | `sections/app-a-provenance-licenses.tex` | `L140` (`oliveira2022rose` bullet) | Wrapped bullet body in `{\emergencystretch=3.5em\sloppy\frenchspacing ... \par}` (exact `sec-05` N1 idiom + `\frenchspacing` to avoid extra space after `):`). Zero wording altered. | Eliminated `14.05 pt` overfull `\hbox`; visually confirmed on PDF p. 58 inside the right margin (note: `xurl` wraps `security-ontology` as `security-ontolog`/`y` with zero protrusion). |
| **`R2-D06`** | `main.tex` | Header comments, cover eyebrow, metadata card, spacing | Distinguished **Software Release `v1.0.0`** (unchanged commit `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`) from **Manuscript Version `report-v2`** (revision of `report-v1`, package `94b46fa36038fe012a814a63f3207f8464d7c91e`, PDF SHA-256 `05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae`; `r2-plan-r2` informed by `report-v1-deepreview-01` with explicit no-upload-fingerprint boundary); set revision date `2026-12-21`; retained single author **Pedro Paulo Favato Barcelos** (ORCID `0000-0003-2736-7817`, `https://w3id.org/pedropaulofb`, no affiliation). Tightened cover vertical spacing and metadata-card font (`\small` → `\footnotesize`) so the full cover + disclaimers stay on PDF page 1. | Visually confirmed on PDF p. 1 (single-page cover, zero overflow). |
| **`R2-D06`** | `preamble.tex` | Header comment, `\fancyhead[L]`, `\hypersetup` | Updated left running header to `OntoUML DirectKG \texttt{v1.0.0} (report-v2)`, `pdftitle` to `{OntoUML DirectKG v1.0.0 -- Technical Report (report-v2)}`, and `pdfsubject` to reflect manuscript `report-v2` (revision of `report-v1`). | Confirmed visually on PDF pp. 4+ and via `pdfinfo`. |
| **`R2-D06`** | `Makefile` & `BUILD.md` | `OUT_PDF` & build documentation | Updated output filename to `ontouml-directkg-v1.0.0-technical-report-v2.pdf`; updated toolchain, commands, PDF stats, SHA-256, and input revision table. | Confirmed exact filename and SHA-256 `ed605fd09f3439b356fad26cb73136c3ecd87889b9729a00a09528d761ee2171`. |

*(Note: The `R2-D06` Appendix A.3 sentence was already incorporated and approved in `versions/report-v2/drafts/app-a-provenance-licenses.tex` [`L151`] under `B-W3` / `review-bw3-r2.md` and was preserved verbatim.)*

## 3. Minor Remaining Non-Blocking Warnings (`main.log`)

Zero fatal errors, zero LaTeX errors, zero Biber warnings/errors, zero undefined citations/references, zero multiply-defined labels, zero missing characters, zero LaTeX/package warnings, and zero overfull `\vbox`es. Only **`7`** minor overfull `\hbox` notices remain (down from `8` in `report-v1`; `0` in Appendix A; max `16.61 pt`, strictly unbreakable monospace identifiers/URLs inside prose):

- `sections/sec-05-dkgm-vocabulary.tex` L81 (`1.29 pt`)
- `sections/sec-06-architecture-interfaces.tex` L102–103 (`3.32 pt`), L104–105 (`13.19 pt`)
- `sections/sec-07-evaluation-examples.tex` L52–53 (`6.00 pt`), L134–135 (`6.34 pt`), L192–193 (`16.61 pt`), L241–242 (`11.42 pt`)

## 4. Minor Visual Observations (Non-Blocking, Left Unchanged)

- **Listing 6 (`sec-06`, `lst:arch-convert-sig`):** Continues to split across pages (unchanged from `report-v1`; not part of `DR01-14`, so left untouched to respect bounded integration scope).
- **Table 34 (`sec-09`, `p55`):** Goal 4 cell (`BW4-REV-01` wording) wraps cleanly onto 3 lines with zero overflow.
- **`sec-09` bottom (`p55`):** Accepted text reads `Appendix A (Appendix A.3).`; left verbatim to avoid altering accepted draft wording.
- **Appendix A.2 (`oliveira2022rose`, `p58`):** `xurl` wraps `https://github.com/unibz-core/security-ontology` as `security-ontolog`/`y` with zero right-margin protrusion.
