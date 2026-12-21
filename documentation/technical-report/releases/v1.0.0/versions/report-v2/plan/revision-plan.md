# Bounded Revision Plan — OntoUML DirectKG `v1.0.0` Technical Report (`report-v2`)

| Field | Value |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-R2-P6.3-PLAN` |
| **Status** | **`PENDING OWNER APPROVAL`** *(Do NOT start Phase 6.4 edits, evidence updates, or new experiments until explicit owner `OK`.)* |
| **Plan Revision** | `r2-plan-r1` (`versions/report-v2/plan/revision-plan.md`) |
| **Date** | 2026-12-21 |
| **Working Branch** | `technical-report/v1.0.0-report-v2` |
| **Software Baseline (Unchanged)** | Release tag `v1.0.0` → **`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`** (Apache License 2.0) |
| **Separate Vocabulary Baseline** | DKGM `0.1.5` (`https://w3id.org/directkg/vocab/dkgm/0.1.5`, CC BY 4.0); embedded-core ref. `0.1.1` |
| **Predecessor Manuscript** | `report-v1` (legacy layout, immutable): package commit `94b46fa36038fe012a814a63f3207f8464d7c91e`, integrated `r2` `8b4ce40df2498739383b18a923d00962a2b38061`, `plan-r2` `2b7536f39bf3081980b046ed68fea026143ba1a8`, `ev-r3` `e9dd580d5005dbeb37b03ffbf0375063e94e954b`, Final Review `r2` `OK` `d7a51f18417a92b6da279dcb7c4fc36c9eaacd6d` |
| **Predecessor Exact PDF** | `documentation/technical-report/releases/v1.0.0/final/ontouml-directkg-v1.0.0-technical-report.pdf` (`63` pp., `993,664` B, SHA-256 `05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae`) |
| **Target Successor Manuscript** | **`report-v2`** *(manuscript version only — NOT a new software release)* |
| **Intended Successor PDF** | `documentation/technical-report/releases/v1.0.0/versions/report-v2/final/ontouml-directkg-v1.0.0-technical-report-v2.pdf` *(not yet created)* |
| **Feedback & Assessment Inputs** | `report-v1-deepreview-01` (`METADATA.md` at `608a691485beed3c3f70347cafb4664e6fd30bae`); Phase 6.1 intake (`0404b4333de2347a0036b1b2fe74d64fc66c86db`); Phase 6.2a Analyst evidence (`d547d8ea177c3aa5cd8341647bd8db14ed346f05`); Phase 6.2b Independent Reviewer assessment (`92227ee5af2995631faffe2746abf9b3976a89f3`); Phase 6.2c consolidated register (`versions/report-v2/feedback/feedback-disposition.md`) |

---

## 1. Scope, Non-Goals & Semantic Preservation

### 1.1 Revision Scope (Bounded to Verified Defects & Approved Optional Polish)
Address the **18 `ACCEPT` defects** identified through independent validation of `report-v1-deepreview-01` and internal checks (plus any subset of the **6 `ACCEPT-OPTIONAL` improvements** explicitly authorized by the Project Owner in `R2-D02`), copy-forward all genuinely unaffected accepted `report-v1` artifacts unchanged into `versions/report-v2/`, update manuscript-version metadata cleanly for `report-v2`, rebuild and visually inspect the complete successor PDF, and execute independent section and final re-review before seeking renewed owner approval.

### 1.2 Explicit Non-Goals & Hard Boundaries
- **Zero changes to `v1.0.0` software or normative semantics:** Do not alter `src/`, `vocabulary/`, `tests/`, `examples/`, `documentation/specification/`, `documentation/site/`, or `README.md` (repo root). Do not change `DK-CLS-03`/`DK-CLS-04` `«type»` membership, `DK-GEN-04` unversioned `owl:imports`, `DK-REL-19` primary direction behavior, or `DK-INS-01` behavior.
- **Zero mutation of immutable history:** Never edit `report-v1` (`plan/`, `evidence/`, `drafts/`, `reviews/`, `integrated/`, `final/`), `external-reviews/`, or `prompts/`.
- **No new experiments/benchmarks by default:** `DR01-01` (HermiT/Pellet), `DR01-02` (expanded D05 Catalog sample), and `DR01-06` (head-to-head benchmarks vs. `gUFO`/`ontouml-js`/`OntoUML2OWL+SWRL`) are **`DEFER`** (excluded from `report-v2`). Targeted `OWL2DLProfile` checks for `DR01-21` run **only if** the Owner explicitly authorizes Option B under `R2-D03`.
- **No PR, merge into `main`, release tagging, Zenodo deposition, or public distribution** is authorized by this plan.

### 1.3 Preserved Verification Boundary
Google DeepReview's original service submission receipt/input fingerprint was not supplied (`METADATA.md:L12`). Preserve this boundary verbatim in `report-v2`'s provenance/revision note if DeepReview is mentioned (note: `report-v2` should not claim cryptographic proof of the uploaded bytes).

---

## 2. Owner Decision Checklist (`R2-D01` – `R2-D06`)

Please respond with explicit approval or itemized adjustments for each decision below before Phase 6.4 begins:

| Decision ID | Topic & Proposed Items | Architect Recommendation | Decision (`OK` / Option / Note) |
| --- | --- | --- | --- |
| **`R2-D01`** | **Mandatory defect corrections — 18 `ACCEPT` items:** `DR01-07`, `DR01-08`, `DR01-09`, `DR01-10`, `DR01-11`, `DR01-13`, `DR01-14`, `DR01-15`, `DR01-16`, `DR01-17`, `DR01-18`, `DR01-19`, `DR01-20`, `DR01-21` (disclosure baseline), `DR01-22`, `DR01-23`, `DR01-24`, `INT-02`.<br>**Sub-choice for `DR01-07` placement:** (i) §2.4 (`sec-02`) + brief pointer in §8.1 (`sec-08`), *or* (ii) §3.5 (`sec-03`) + §8.1. | **Approve all 18 `ACCEPT` items.** Choose **placement (i): §2.4 + brief §8.1 pointer** so `sec-03-design-scope.tex` stays a 100% clean carry-forward with zero edits. | `PENDING` |
| **`R2-D02`** | **Optional improvements — 6 `ACCEPT-OPTIONAL` items** (approve selectively or in bulk):<br>• `DR01-12` (1-sentence Group 4 `type` note in `sec-04` §4.2)<br>• `INT-01` (`ev-r4` errata note clarifying `fa0331f6...` = `#67` merge vs. `4567ccd6...` = capture)<br>• `INT-03` (early `D05` framing in `sec-00`/`sec-01` + 1-line `RD-*` glossary note)<br>• `INT-04` (external-reader framing for `sec-07:L253` Issue #57 roles)<br>• `INT-05` (Table 14 `llX` → `llL` ragged-right col)<br>• `INT-06` (`app-a:L140` `\allowbreak` margin fix) | **Recommended: Approve `DR01-12`, `INT-01`, `INT-04`, `INT-05`, `INT-06`** (tiny, high-value, co-located with files already being edited!). **Optional/neutral on `INT-03`** (accept if willing to touch `sec-00-abstract.tex` and re-review it; otherwise defer to preserve `sec-00` as exact carry-forward). | `PENDING` |
| **`R2-D03`** | **Evaluation scope for `DR01-21`** (`--provenance embedded` & `--dkgm-vocabulary embed`):<br>• **Option A:** Explicit disclosure only in §7.4 & Table 33 (exact `0/11` & `0/26` counts; mention pre-impl `0.1.4` probes in `tests/coverage.md`) — **zero new runs**.<br>• **Option B:** Authorize bounded, targeted `OWL2DLProfile` checks on existing controls/examples using published `v1.0.0` wheel + `DKGM 0.1.5` (requires Analyst run before Writer edits §7.4/§8.3, plus **scope-expansion** approval). | **Option A (Recommended)** — keeps `report-v2` tightly bounded, reproducible, and strictly faithful to the `plan-r2` archived-evidence contract without introducing a new post-hoc experimental protocol. | `PENDING` |
| **`R2-D04`** | **Deferred scope-expanding proposals — 3 `DEFER` items:** `DR01-01` (HermiT/Pellet reasoner runs), `DR01-02` (expand D05 Catalog sample beyond 4 models), `DR01-06` (empirical benchmarks vs. `gUFO`/`ontouml-js`/`OntoUML2OWL+SWRL`, plus optional standalone `PMC8442656` BibTeX entry). | **Confirm `DEFER` for all 3 items** (retain existing `report-v1` disclosures & future-work statements; do **not** add unverified standalone `PMC8442656` entry unless live metadata verification is authorized). | `PENDING` |
| **`R2-D05`** | **Rejected non-defects — 3 `REJECT` items:** `DR01-03` (unversioned `owl:imports` design trade-off), `DR01-04` (archived logs / no live HTTP re-probing), `DR01-05` (author-overlap sample bias). | **Confirm `REJECT`** as non-defects/already-disclosed `v1.0.0` boundaries. | `PENDING` |
| **`R2-D06`** | **Successor metadata & AI-assistance disclosure:**<br>1. Confirm cover/header/PDF metadata distinguishes software release `v1.0.0` from manuscript version `report-v2`, output PDF **`ontouml-directkg-v1.0.0-technical-report-v2.pdf`**.<br>2. Confirm whether **Appendix A.3** (`app-a:L146–152`) should add a brief factual sentence noting the Phase 6 / `report-v2` revision cycle informed by Google DeepReview feedback (`report-v1-deepreview-01`), independent Reviewer validation, and renewed owner approval. | **Approve both.** Adding 1 factual sentence in Appendix A.3 keeps the AI-assistance disclosure accurate for `report-v2` (and `app-a` is already being edited for `DR01-23`/`DR01-24`). | `PENDING` |

---

## 3. Affected Files, Work Batches, Ripple Analysis & Dependencies

Starting point for **every** modified file is the exact approved `report-v1` source at `documentation/technical-report/releases/v1.0.0/final/` (package commit `94b46fa36038fe012a814a63f3207f8464d7c91e`, byte-identical to `integrated/` at `8b4ce40df2498739383b18a923d00962a2b38061`). All Phase 6.4 outputs go **exclusively** inside `versions/report-v2/` (directories created only after Owner `OK`).

### 3.1 Proposed Work Batches (Post-Approval)

| Batch | Owner Role | Target Files (under `versions/report-v2/`) | Items Handled | Nature of Change & Dependencies |
| --- | --- | --- | --- | --- |
| **B-EV** *(optional / conditional)* | Research & Evidence Analyst | `evidence/ev-r4-errata.md` *(+ targeted run logs **only if** `R2-D03` = Option B)* | `INT-01` *(optional)*; `DR01-21` Option B *(only if authorized)* | Records `fa0331f6...` (`#67` merge) vs. `4567ccd6...` (`#67` capture) clarification without touching `ev-r3`. If `R2-D03` Option B is chosen, executes targeted `OWL2DLProfile` runs **before** B-W3 (`sec-07`/`sec-08`) begins. |
| **B-W1** (Framing) | Technical Writer | `drafts/sec-01-introduction.tex`, `drafts/sec-02-background-related-work.tex` | `DR01-08` (`sec-01:L21`); `DR01-07` (`sec-02` §2.4, if `R2-D01(i)`), `DR01-09` (`sec-02:L74, L79`); optional `INT-03` (`sec-01:L32`) | Substantive/editorial text fixes. Parallel with B-W2 & B-W3. |
| **B-W2** (Spec, DKGM, Arch) | Technical Writer | `drafts/sec-04-transformation-mapping.tex`, `drafts/sec-05-dkgm-vocabulary.tex`, `drafts/sec-06-architecture-interfaces.tex`, `drafts/app-b-quick-reference.tex` | `sec-04`: `DR01-10`, `DR01-11` (+ opt. `DR01-12`), `DR01-13`, `DR01-15`;<br>`sec-05`: `DR01-13`;<br>`sec-06`: `DR01-16`, `DR01-17`;<br>`app-b`: `DR01-19` | Substantive precision & cross-ref fixes. Parallel with B-W1 & B-W3. *(Note: `DR01-14` & `DR01-18` applied later in B-ED after text edits settle.)* |
| **B-W3** (Eval, Limits, App. A) | Technical Writer | `drafts/sec-07-evaluation-examples.tex`, `drafts/sec-08-limitations-validity.tex`, `drafts/app-a-provenance-licenses.tex` | `sec-07`: `DR01-21`, `DR01-23` (`L141`, `L238`), opt. `INT-04` (`L253`);<br>`sec-08`: **`DR01-20` + `INT-02` (single atomic edit at `L10`)**, `DR01-21` (Table 33), `DR01-22` (`L11`), `DR01-23` (`L25`, `L30`), brief pointers for `DR01-07`/`DR01-11`;<br>`app-a`: `DR01-23` (`L134`, `L148`) (+ `R2-D06` App. A.3 sentence if approved) | Substantive contradiction fix, disclosures, and clean governance wording. Depends on B-EV **only if** `R2-D03` = Option B. |
| **B-W4** *(conditional ripple check / `INT-03`)* | Technical Writer | `drafts/sec-00-abstract.tex`, `drafts/sec-09-conclusion.tex` *(only if `INT-03` or `R2-D03` Option B or ripple change)* | `INT-03` (`sec-00:L2` if authorized); verify no ripple conflict with `DR01-07`/`DR01-11`/`DR01-20`/`DR01-21` | **Gated:** finalize only after B-W1/B-W2/B-W3 receive independent `OK`. Otherwise carry forward `sec-00`/`sec-09` byte-identically! |
| **B-ED** (Integration, Metadata & Layout) | LaTeX Editor | `integrated/` (`main.tex`, `preamble.tex`, `Makefile`, `latexmkrc`, `BUILD.md`, `editorial-changes.md`, copied `sections/`, `assets/`, `references.bib`) | `DR01-14` (Listings 3, 4, 5), `DR01-18` (Table 24 `macros`/en-dashes), `DR01-24` (Tables 36 & 37 `\textemdash`), opt. `INT-05` (Table 14 `llL`), opt. `INT-06` (`app-a:L140` `\allowbreak`), `R2-D06` (`report-v2` metadata & PDF filename) | **Gated:** integrate **only** after all modified Writer sections pass independent section `OK`. Reconcile `editorial-changes.md` for `report-v2` (noting carried-forward vs. changed files). |
| **B-REV** (Independent Re-Review) | Report Reviewer *(independent)* | `reviews/review-batch-*.md`, `reviews/review-final-r2.md` | Verifies every modified section against `feedback-disposition.md`, checks regressions & dependencies, and inspects complete integrated `report-v2` source + compiled PDF visually. | Section `OK` before integration; final `OK` before renewed Owner approval. |

### 3.2 Ripple-Effect Check Across Substantive Sections
- **Abstract (`sec-00`):** Contains zero claims about temporal/modal enforcement, `«instantiation»` emitting `rdf:type`, `«type»` disjointness exemptions, `DK-REL-01` lacking axioms, or `embedded`/`embed` profile checks. Unaffected unless `INT-03` (`D05` phrasing) or `R2-D03` Option B is approved.
- **Conclusion (`sec-09`):** Contains zero contradictory statements against `DR01-07`, `DR01-10`, `DR01-11`, `DR01-13`, `DR01-17`, or `DR01-20`. Reviewer will re-check `sec-09:L33, L37–38` for consistency if `R2-D03` Option B adds new numbers; otherwise clean carry-forward.
- **Section 3 (`sec-03`):** Unaffected if Owner selects `R2-D01(i)` (`DR01-07` in §2.4 + §8.1). Note `INT-03`'s optional `RD-*` note could go at first mention in `sec-04` instead if desired to keep `sec-03` untouched.
- **Cross-references:** Updating `DR01-15` (§4.1 → §5.2), `DR01-16` (Table 26 → `spec §3.2 [4]`, `spec §3.4 [4]` / report §3.5), `DR01-19` (App. B.2 → matching Table 26), and `DR01-08` (§1.2 → App. A.3) uses `\cref{...}` / consistent labels; zero label renames required.

---

## 4. Explicit Carry-Forward Inventory (Unaffected Accepted `report-v1` Work)

The following artifacts retain their prior verified acceptance (`WP-A`–`WP-E`, `ev-r3`, Final Review `r2` `d7a51f18417a92b6da279dcb7c4fc36c9eaacd6d`) and must be copied verbatim without gratuitous editing:

| Artifact (from `releases/v1.0.0/final/` or `evidence/`) | Prior Acceptance | Carry-Forward Condition |
| --- | --- | --- |
| `sections/sec-03-design-scope.tex` (`19,733` B) | `WP-B` `r1`/`r2` `OK` | Byte-identical if `R2-D01(i)` places `DR01-07` in §2.4 (+ §8.1) and any `RD-*` note goes in §4. |
| `sections/sec-00-abstract.tex` (`1,935` B) | `WP-E` `r1` `OK` | Byte-identical unless `INT-03` is approved. |
| `sections/sec-09-conclusion.tex` (`5,943` B) | `WP-E` `r1` `OK` | Byte-identical unless `R2-D03` Option B adds new results or Reviewer flags ripple. |
| `assets/figures/directkg-gufo-disjointness.pdf` (`38,464` B) | `WP-A` `r2` / Final `r2` `OK` | Byte-identical vector asset (`rsvg-convert 2.58.0`). |
| `references.bib` (`18,978` B, `35` verified entries) | `ev-r3` (`e9dd580d...`) `OK` | Byte-identical unless Owner separately authorizes verifying & adding standalone `PMC8442656`. |
| `macros.tex` (`2,206` B) | Final `r2` `OK` | Byte-identical (`DR01-18` is fixed in `sec-06` Table 24 by moving `--` outside `\ruleid{}`). |
| `ev-r3` evidence files (except `evaluation-and-licenses.md:L20` errata if `INT-01` approved) | `ev-r3` (`e9dd580d...`) `OK` | Referenced immutably; **never** edited in place. |

---

## 5. Retained LaTeX Authoring & Build Contract (`report-v2`)

All settings from `plan-r2` §4.3 (`report-plan.md`) and `final/BUILD.md` are **retained unchanged** except for the explicit manuscript-version identity updates below:

- **Class & Layout:** `\documentclass[11pt,a4paper]{article}`, `[margin=2.5cm,headheight=14pt]{geometry}`, `lmodern` (`T1`), `microtype`, `listings` (no `minted`/shell-escape), `\newcolumntype{L}{>{\raggedright\arraybackslash}X}` (used for `INT-05` if approved).
- **Toolchain & Build:** `pdflatex` (`pdfTeX 3.141592653-2.6-1.40.25`, TeX Live 2023/Debian), `biber` (`2.19`), `latexmk` (`4.83`) with `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex` (fallback `pdflatex` → `biber` → `pdflatex` → `pdflatex`).
- **Bibliography:** `biblatex` (`backend=biber,style=numeric-comp,sorting=none,doi=true,url=true,isbn=false`), `\autocite{...}` / `\textcite{...}`, same key conventions (`sw:`, `spec:`, `vocab:`, `model:`, `std:`, `lit:`, `ev:`).
- **Fragment Rules & Namespaces:** `\input`-ready fragments, `\cref`/`\Cref` cross-refs, existing label prefixes (`sec:`, `subsec:`, `app:`, `fig:`, `tab:`, `lst:`, `eq:`, `box:`), American English.
- **Successor Manuscript Identity Updates (Editor, `R2-D06`):**
  - **Cover (`main.tex`):** Distinguish **Software Release `v1.0.0`** (unchanged commit `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`) from **Manuscript Version `report-v2`** (revision of `report-v1`, package `94b46fa3...`, PDF SHA-256 `05e218e1...`; informed by `report-v1-deepreview-01`). Record revision date accurately.
  - **Running header (`preamble.tex:L48`):** `OntoUML DirectKG \texttt{v1.0.0} (report-v2)` (or matching concise form).
  - **PDF metadata (`preamble.tex:L139–144`):** Update `pdftitle` to `{OntoUML DirectKG v1.0.0 -- Technical Report (report-v2)}` and `pdfsubject` to reflect `report-v2` manuscript revision.
  - **Output filename (`Makefile` / `BUILD.md`):** **`ontouml-directkg-v1.0.0-technical-report-v2.pdf`** (final packaged at `versions/report-v2/final/ontouml-directkg-v1.0.0-technical-report-v2.pdf`).
  - **No institutional affiliation** (retain `D-02` rule: Pedro Paulo Favato Barcelos, ORCID `0000-0003-2736-7817`, `https://w3id.org/pedropaulofb`).

---

## 6. Proportionate Acceptance Criteria (Phases 6.4 & 6.5)

1. **Disposition fidelity:** Every approved `ACCEPT` and authorized `ACCEPT-OPTIONAL` item in `feedback-disposition.md` is accurately implemented with exact primary-source fidelity; zero unapproved changes to `v1.0.0` semantics or unaffected carried-forward text.
2. **Evidence & scientific rigor:** Exact preservation of normative vs. implementation vs. observed vs. analytical distinctions (especially `DR01-10` spec `"MAY"` vs. impl zero-triple; `DR01-11` analytical OWL 2 entailment without executed reasoner; `DR01-20`+`INT-02` 15-stereotype matrix; `DR01-21` `0/11` & `0/26` exact counts).
3. **Independent section re-review (`OK`):** Every modified section fragment (and any new `ev-r4` evidence if produced) receives independent Reviewer `OK` before integration; regressions and cross-section dependencies checked.
4. **Clean deterministic build:** Zero LaTeX/fatal errors, zero Biber errors/warnings, zero undefined citations/references, zero multiply-defined labels, zero missing characters; exact toolchain versions, commands, `build-log.txt`, and `editorial-changes.md` recorded.
5. **Direct visual PDF inspection (Reviewer):** Rendered-page inspection of **every** modified page — explicitly verifying:
   - **`DR01-14`:** Listings 3, 4, and 5 each remain intact with their captions (zero split blocks or orphaned captions).
   - **`DR01-18`:** Table 24 `datatypes.py` & `enumerations.py` show en-dashes (`–`), not `--`.
   - **`DR01-24`:** Tables 36 & 37 show solid em-dashes (`—`) across all 16 empty cells (zero `–-` remaining anywhere in the PDF via `pdftotext -layout` scan).
   - **`INT-05` / `INT-06` (if approved):** Table 14 col. 3 ragged-right cleanly spaced; `app-a:L140` `oliveira2022rose` inside right margin.
   - **Cover / headers / PDF metadata (`R2-D06`):** `report-v2` clearly distinguished from software release `v1.0.0`.
6. **Exact packaging & registry (Phase 6.5 — only after renewed Owner approval):** Byte-for-byte copy of approved `integrated/` artifacts into `versions/report-v2/final/` with `MANIFEST.md` and `SHA256SUMS.txt`, preserving `report-v1` and `external-reviews/` untouched; update `releases/v1.0.0/README.md` only from actual commits/hashes.

---

## 7. Placeholder Post-Approval Handoff Table *(Inactive Until Owner `OK`)*

> **Do NOT dispatch these assignments yet.** Active handoffs with exact approved disposition revision SHAs will be issued after explicit Owner approval of `R2-D01`–`R2-D06`.

| Handoff ID | Recipient | Trigger / Inputs | Deliverable Location |
| --- | --- | --- | --- |
| `TR-v1.0.0-R2-P6.4-EV` *(if `INT-01` or `R2-D03` Opt. B)* | `research-and-evidence-analyst-v2` | Owner `OK` on `R2-D02`/`R2-D03` | `versions/report-v2/evidence/ev-r4-errata.md` *(+ logs if Opt. B)* |
| `TR-v1.0.0-R2-P6.4-W1..W3` | `technical-writer-v2` *(parallelizable)* | Owner `OK` on `R2-D01`–`R2-D03` (+ `B-EV` if Opt. B) | `versions/report-v2/drafts/*.tex` |
| `TR-v1.0.0-R2-P6.4-SEC-REV` | `report-reviewer-v2` *(independent)* | Modified `drafts/*.tex` (+ `ev-r4` if created) | `versions/report-v2/reviews/review-sec-*.md` |
| `TR-v1.0.0-R2-P6.5-ED` | `latex-editor-v2` | Section `OK` on all modified fragments | `versions/report-v2/integrated/` + compiled `ontouml-directkg-v1.0.0-technical-report-v2.pdf` |
| `TR-v1.0.0-R2-P6.5-FINAL-REV` | `report-reviewer-v2` *(independent)* | Complete `integrated/` + compiled PDF | `versions/report-v2/reviews/review-final-r2.md` |
| `TR-v1.0.0-R2-P6.5-PKG` | `latex-editor-v2` → `report-architect-v2` | Final `OK` + renewed exact Owner approval | `versions/report-v2/final/` + updated `releases/v1.0.0/README.md` |

---

*Plan status: **`PENDING OWNER APPROVAL`**. No `versions/report-v2/{evidence,drafts,integrated,final}/` directories created.*
