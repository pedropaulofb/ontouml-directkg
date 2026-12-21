# Editorial Changes Log — Phase 4 Integration (`TR-v1.0.0-P4-INTEGRATE`)

All 12 independently accepted section fragments were copied from `drafts/` into `integrated/sections/` without modifying any file in `drafts/`, `reviews/`, `evidence/`, or `plan/`. `evidence/references-verified.bib` (`ev-r3`, 35 entries) was copied **byte-for-byte** to `integrated/references.bib`.

- **Substantive technical/scientific changes:** **None (`0`).**
- **Citation-key renames or new/removed references:** **None (`0`).**
- **Original accepted artifacts overwritten:** **None (`0`).**

## Itemized Non-Substantive Editorial & Layout Adjustments

| # | File (under `integrated/`) | Location | Adjustment Made | Rationale / Source |
| --- | --- | --- | --- | --- |
| 1 | `preamble.tex` & `macros.tex` | Integration scaffolding | Configured `plan-r2` §4.3 packages, custom `listings` languages & styles (`turtle`, `json`, `bash`, `python`, no `minted`), `cleveref` names for `lstlisting`, `\pdfstringdefDisableCommands` for PDF bookmarks (eliminating 11 `hyperref` warnings), `\emergencystretch=2.5em`, and compact mixed-case running headers (`\footnotesize`, `\nouppercase{\leftmark}`) to prevent header collisions on long section titles. | `plan-r2` §4.3; visual PDF inspection. |
| 2 | `macros.tex` | `\sha`, `\code`, `\curie`, `\diag`, `\flag`, `\ruleid` | Defined `\sha{#1}` with `\seqsplit` and table-font-size inheritance (fixes unbreakable 40/64-char SHA overflow and prevents enlarging `\scriptsize` cells). Added LaTeX3 `\tl_replace_all:Nnn` discretionary break penalties (`150`–`220`) after `/`, `\_`, `-`, `.`, `:`, `,` inside monospace semantic macros — cut overfull `\hbox` count from `71` (max `278.80 pt`) to `10` (max `40.33 pt`) without altering any character of accepted text. | `review-wp-e-r1.md` Note **N1**; compilation log hygiene. |
| 3 | `main.tex` | Title/cover page & References | Built cover page with single author (**Pedro Paulo Favato Barcelos**, ORCID, website; no fabricated affiliation), pinned release/baseline metadata card, independence disclaimer, and AI-assistance note pointing to `app:subsec-ai-disclosure`; added `\noindent` on cover rules/author block and exact `\dimexpr\linewidth-4.1cm-2\tabcolsep\relax` width on metadata card; wrapped `\printbibliography` in `\raggedright` so long URLs wrap cleanly without stretched inter-token spaces. | `plan-r2` (`D-01`, `D-02`, `D-03`); visual PDF inspection. |
| 4 | `sections/sec-05-dkgm-vocabulary.tex` | Lines 49, 52 | Removed redundant nested `\curie{...}` wrappers inside `\code{...}` (`ex:engine dkgm:componentOf ex:powertrain`, `ex:alice dkgm:memberOf ex:team`, etc.). | `review-wp-c-r1.md` Note **5**. |
| 5 | `sections/sec-05-dkgm-vocabulary.tex` | Lines 15–16 (`tab:dkgm-terms`), lines 88–99 (`tab:dkgm-digests`), line 104 | Adjusted `tab:dkgm-terms` to `\scriptsize` with balanced column widths (`p{3.05cm}`, `p{2.35cm}`, `p{3.65cm}`); switched `tab:dkgm-digests` from `tabular{lll}` to `tabularx{\textwidth}` at `\fontsize{6.3}{7.6}` so every 40-char Git blob SHA and 64-char SHA-256 sits on one crisp line; added `\allowbreak` hints inside `UseOfUndeclaredAnnotationProperty` on line 104. | Visual PDF inspection; eliminates `142.19 pt` table overflow and orphan hash wraps. |
| 6 | `sections/sec-06-architecture-interfaces.tex` | Lines 23–35 (`fig:arch-pipeline`) | Added `fill=white, inner sep=1pt` on the `separate call` arrow-label node so the dashed delivery boundary line does not strike through the text; shifted Row 2 boxes down slightly (`y=-2.15` → `-2.55`), adjusted vertical jog (`-0.48` → `-0.32`), and extended the dashed boundary (`-1.65` to `-3.48`) so the incoming arrowhead lands cleanly on Box 5's top border. | `review-wp-c-r1.md` Note **1**; visual PDF inspection. |
| 7 | `sections/sec-07-evaluation-examples.tex` | Line 22 (`tab:eval-ci-matrix`), line 209 (`lst:eval-prov-excerpt`), line 269 (`tab:eval-owl-profile`) | Set `tab:eval-ci-matrix` from `\small` to `\footnotesize` (eliminated `10.56 pt` table overflow); tightened `lst:eval-prov-excerpt` caption from `lines 37--53 and 75--82` to `selected lines 37--40, 46--52, and 75--82` (verified directly against `examples/barcelos2026person-birth/baseline/ontology.provenance.ttl`); switched `tab:eval-owl-profile` col 1 from `X` to ragged-right `L` to eliminate stretched spacing on `Sex & Gender`. | `review-wp-d-r1.md` Note **2**; visual PDF inspection. |
| 8 | `sections/sec-08-limitations-validity.tex` | Line 54 (`tab:lim-threats`) | Inserted `\allowbreak` after `/` in `\code{memberOf}/\allowbreak\code{subCollectionOf}/\allowbreak\code{subQuantityOf}` inside the narrow column to eliminate a `71.33 pt` overflow. | Compilation log hygiene; visual PDF inspection. |

## Deferred Non-Blocking Reviewer Notes (Left Unchanged to Preserve Accepted Substantive Text)

To avoid silently altering accepted wording without section re-review, the following optional precision notes from `review-wp-c-r1.md` and `review-wp-e-r1.md` were **left untouched** and remain recorded here for owner/reviewer awareness:
- `review-wp-c-r1.md` Note 2 (`sec-06` L172: `_declare_used_entities()` `isdisjoint` guard nuance).
- `review-wp-c-r1.md` Note 3 (`sec-06` L131: exit code `4` also overrides `7` in `tab:arch-exit-codes`).
- `review-wp-c-r1.md` Note 4 (`sec-06` L238: CodeQL dynamic analysis vs. static YAML workflow wording).
- `review-wp-e-r1.md` Note N2 (`sec-09` L39: compressed Issue `#75` mention without repeating PR `#83` merge date).
- `review-wp-e-r1.md` Note N3 (`sec-00` L2: compressed `0 not exercised` wording).

## Round 2 Targeted Final-Review Fixes (`TR-v1.0.0-P4-INTEGRATE-R2`, addressing `review-final-r1.md`)

All changes below are **strictly non-substantive formatting/layout adjustments** inside `integrated/` (`0` substantive changes, `0` hex digits altered, `0` citation changes, `0` files modified outside `integrated/`):

| ID | File (under `integrated/`) | Location | Adjustment Made | Rationale |
| --- | --- | --- | --- | --- |
| **F1** *(blocking)* | `macros.tex` & `sections/app-a-provenance-licenses.tex` | Tables 36 (`tab:app-a-checksums`) & 37 (`tab:app-a-runs`) | Added top-aligned `\hexpair{#1}{#2}` helper (`\vtop{\offinterlineskip\hbox{\strut #1}\vskip0.6pt\hbox{#2}}`, inheriting current monospace font/size). Replaced all `65` bottom-aligned `\shortstack[l]{...\\...}` cells with `\hexpair{...}{...}` (programmatically verified `142/142` hex tokens identical, `0` `\shortstack` remaining) and inserted `\addlinespace[2.5pt]` between consecutive data rows (not before `\midrule`/`\bottomrule`). | Eliminates upward baseline shift and row collision on 2-line Git blob SHAs and SHA-256 digests (`review-final-r1.md` **F1**). |
| **N1** *(optional)* | `sections/sec-05-dkgm-vocabulary.tex` | Lines 104–105 | Wrapped the 14-CURIE paragraph in `{\emergencystretch=3em\sloppy ... \par}`. | Eliminates the `40.33 pt` and `28.74 pt` overfull `\hbox`es on PDF p. 32; global max drops from `40.33 pt` (`10` instances) to `16.61 pt` (`8` instances). |
| **N2** *(optional)* | `sections/sec-02-background-related-work.tex` | `lst:bg-gufo-relator` & `lst:bg-directkg-relator` | Added `float=htbp` to **both** consecutive listings to preserve order while keeping `Listing 1` intact. | Eliminates the single-line orphan split of `Listing 1` at the bottom of PDF p. 10; `Listings 1–2` now sit cleanly paired on PDF p. 11. |
| **N3** *(optional)* | `sections/app-a-provenance-licenses.tex` | Table 35 (`tab:app-a-commits`) | Changed column spec from `@{lX@{}}` to ragged-right `@{lL@{}}`. | Eliminates stretched inter-word spacing on CI Run ID cells, matching report table style. |

