# Bounded Revision Plan — OntoUML DirectKG `v1.0.0` Technical Report (`report-v2`)

| Field | Value |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-R2-P6.3-APPROVE` *(updating `TR-v1.0.0-R2-P6.3-PLAN` committed at `fd89710789aaafe8ea8543daf51d9784e32dd2a0`)* |
| **Status** | **`APPROVED BY OWNER`** (`2026-12-21`; decisions `R2-D01`–`R2-D06` resolved — Phase 6.4 authorized to begin) |
| **Plan Revision** | `r2-plan-r2` (`versions/report-v2/plan/revision-plan.md`; prior proposed revision `r2-plan-r1` committed at `fd89710789aaafe8ea8543daf51d9784e32dd2a0`) |
| **Date** | 2026-12-21 |
| **Working Branch** | `technical-report/v1.0.0-report-v2` |
| **Software Baseline (Unchanged)** | Release tag `v1.0.0` → **`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`** (Apache License 2.0) |
| **Separate Vocabulary Baseline** | DKGM `0.1.5` (`https://w3id.org/directkg/vocab/dkgm/0.1.5`, CC BY 4.0); embedded-core ref. `0.1.1` |
| **Predecessor Manuscript** | `report-v1` (legacy layout, immutable): package commit `94b46fa36038fe012a814a63f3207f8464d7c91e`, integrated `r2` `8b4ce40df2498739383b18a923d00962a2b38061`, `plan-r2` `2b7536f39bf3081980b046ed68fea026143ba1a8`, `ev-r3` `e9dd580d5005dbeb37b03ffbf0375063e94e954b`, Final Review `r2` `OK` `d7a51f18417a92b6da279dcb7c4fc36c9eaacd6d` |
| **Predecessor Exact PDF** | `documentation/technical-report/releases/v1.0.0/final/ontouml-directkg-v1.0.0-technical-report.pdf` (`63` pp., `993,664` B, SHA-256 `05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae`) |
| **Target Successor Manuscript** | **`report-v2`** *(manuscript version only — NOT a new software release)* |
| **Intended Successor PDF** | `documentation/technical-report/releases/v1.0.0/versions/report-v2/final/ontouml-directkg-v1.0.0-technical-report-v2.pdf` *(not yet created)* |
| **Feedback & Assessment Inputs** | `report-v1-deepreview-01` (`METADATA.md` at `608a691485beed3c3f70347cafb4664e6fd30bae`); Phase 6.1 intake (`0404b4333de2347a0036b1b2fe74d64fc66c86db`); Phase 6.2a Analyst evidence (`d547d8ea177c3aa5cd8341647bd8db14ed346f05`); Phase 6.2b Independent Reviewer assessment (`92227ee5af2995631faffe2746abf9b3976a89f3`); approved disposition register (`versions/report-v2/feedback/feedback-disposition.md`, prior `fd89710789aaafe8ea8543daf51d9784e32dd2a0`) |

---

## 1. Scope, Non-Goals & Semantic Preservation

### 1.1 Revision Scope (Bounded to Verified Defects & Approved Optional Polish)
Address all **18 `ACCEPT` defects** and all **6 owner-approved `ACCEPT-OPTIONAL` improvements** (**24 authorized items total**, per `R2-D01`–`R2-D02` on `2026-12-21`), copy-forward all genuinely unaffected accepted `report-v1` artifacts unchanged (`sec-03`, `assets/figures/directkg-gufo-disjointness.pdf`, `references.bib`, `macros.tex`, `ev-r3`; plus `sec-09` unless ripple requires adjustment) into `versions/report-v2/`, update manuscript-version metadata cleanly for `report-v2`, rebuild and visually inspect the complete successor PDF, and execute independent section and final re-review before seeking renewed owner approval.

### 1.2 Explicit Non-Goals & Hard Boundaries
- **Zero changes to `v1.0.0` software or normative semantics:** Do not alter `src/`, `vocabulary/`, `tests/`, `examples/`, `documentation/specification/`, `documentation/site/`, or `README.md` (repo root). Do not change `DK-CLS-03`/`DK-CLS-04` `«type»` membership, `DK-GEN-04` unversioned `owl:imports`, `DK-REL-19` primary direction behavior, or `DK-INS-01` behavior.
- **Zero mutation of immutable history:** Never edit `report-v1` (`plan/`, `evidence/`, `drafts/`, `reviews/`, `integrated/`, `final/`), `external-reviews/`, or `prompts/`.
- **No new experiments/benchmarks by default:** `DR01-01` (HermiT/Pellet), `DR01-02` (expanded D05 Catalog sample), and `DR01-06` (head-to-head benchmarks vs. `gUFO`/`ontouml-js`/`OntoUML2OWL+SWRL`) are **`DEFER`** (excluded from `report-v2`). Targeted `OWL2DLProfile` checks for `DR01-21` run **only if** the Owner explicitly authorizes Option B under `R2-D03`.
- **No PR, merge into `main`, release tagging, Zenodo deposition, or public distribution** is authorized by this plan.

### 1.3 Preserved Verification Boundary
Google DeepReview's original service submission receipt/input fingerprint was not supplied (`METADATA.md:L12`). Preserve this boundary verbatim in `report-v2`'s provenance/revision note if DeepReview is mentioned (note: `report-v2` should not claim cryptographic proof of the uploaded bytes).

---

## 2. Resolved Owner Decisions (`R2-D01` – `R2-D06`)

All six decisions were explicitly approved by the Project Owner on **`2026-12-21`** (approving all recommendations plus `INT-03`):

| Decision ID | Topic & Approved Scope | Approved Resolution (`2026-12-21`) |
| --- | --- | --- |
| **`R2-D01`** | **Mandatory defect corrections — 18 `ACCEPT` items:** `DR01-07`, `DR01-08`, `DR01-09`, `DR01-10`, `DR01-11`, `DR01-13`, `DR01-14`, `DR01-15`, `DR01-16`, `DR01-17`, `DR01-18`, `DR01-19`, `DR01-20`, `DR01-21` (disclosure baseline), `DR01-22`, `DR01-23`, `DR01-24`, `INT-02`. | **`OK` — All 18 approved.** **`DR01-07`** (atemporal/modal boundary) placed in **§2.4 (`sec-02`) + brief pointer in §8.1 (`sec-08`)**, keeping `sec-03` a 100% byte-identical carry-forward. |
| **`R2-D02`** | **Optional improvements — 6 `ACCEPT-OPTIONAL` items:** `DR01-12`, `INT-01`, `INT-03`, `INT-04`, `INT-05`, `INT-06`. | **`OK` — All 6 approved.** **`INT-03`:** place `D05` framing in **`sec-00` & `sec-01`**, and add a 1-line `RD-*` specification-decision glossary parenthetical in **`sec-01`** (keeping `sec-03` untouched). |
| **`R2-D03`** | **Evaluation scope for `DR01-21`** (`--provenance embedded` & `--dkgm-vocabulary embed`). | **`OK` — Option A (disclosure only, zero new runs).** Disclose exact `0/11` runs & `0/26` `OWL2DLProfile` counts in §7.4 & Table 33, noting historical pre-impl `0.1.4` probes in `tests/coverage.md`. |
| **`R2-D04`** | **Deferred scope-expanding proposals — 3 `DEFER` items:** `DR01-01` (HermiT/Pellet), `DR01-02` (expanded D05 sample), `DR01-06` (cross-tool benchmarks & optional standalone `PMC8442656`). | **`OK` — Confirmed `DEFER`** for all 3 items (no standalone unverified `PMC8442656` entry; existing `report-v1` disclosures & future-work statements retained). |
| **`R2-D05`** | **Rejected non-defects — 3 `REJECT` items:** `DR01-03` (unversioned `owl:imports`), `DR01-04` (archived logs / no live HTTP), `DR01-05` (author-overlap sample bias). | **`OK` — Confirmed `REJECT`** as non-defects / already-disclosed `v1.0.0` boundaries. |
| **`R2-D06`** | **Successor metadata & AI-assistance disclosure:** Cover/header/PDF metadata, output filename, and Appendix A.3 update. | **`OK` — Approved both.** Output PDF: **`ontouml-directkg-v1.0.0-technical-report-v2.pdf`**; add 1 factual sentence in **Appendix A.3** noting the Phase 6 / `report-v2` DeepReview cycle (preserving the unavailable service upload fingerprint boundary). |

---

## 3. Affected Files, Work Batches, Ripple Analysis & Dependencies

Starting point for **every** modified file is the exact approved `report-v1` source at `documentation/technical-report/releases/v1.0.0/final/` (package commit `94b46fa36038fe012a814a63f3207f8464d7c91e`, byte-identical to `integrated/` at `8b4ce40df2498739383b18a923d00962a2b38061`). All Phase 6.4 outputs go **exclusively** inside `versions/report-v2/` (directories created only after Owner `OK`).

### 3.1 Proposed Work Batches (Post-Approval)

| Batch | Owner Role | Target Files (under `versions/report-v2/`) | Items Handled | Nature of Change & Dependencies |
| --- | --- | --- | --- | --- |
| **B-EV** *(active)* | Research & Evidence Analyst | `evidence/ev-r4-errata.md` | `INT-01` | Records `fa0331f6...` (`#67` merge) vs. `4567ccd6...` (`#67` capture) clarification without touching `ev-r3`. Zero new empirical runs (`R2-D03` = Option A). |
| **B-W1** (Framing) | Technical Writer | `drafts/sec-01-introduction.tex`, `drafts/sec-02-background-related-work.tex` | `DR01-08` (`sec-01:L21`), **`INT-03`** (`sec-01`: `D05` framing + 1-line `RD-*` specification-decision glossary parenthetical); `DR01-07` (`sec-02` §2.4), `DR01-09` (`sec-02:L74, L79`) | Substantive/editorial text fixes (`sec-03` kept untouched). Parallel with B-W2 & B-W3. |
| **B-W2** (Spec, DKGM, Arch) | Technical Writer | `drafts/sec-04-transformation-mapping.tex`, `drafts/sec-05-dkgm-vocabulary.tex`, `drafts/sec-06-architecture-interfaces.tex`, `drafts/app-b-quick-reference.tex` | `sec-04`: `DR01-10`, `DR01-11` + `DR01-12`, `DR01-13`, `DR01-15`;<br>`sec-05`: `DR01-13`;<br>`sec-06`: `DR01-16`, `DR01-17`;<br>`app-b`: `DR01-19` | Substantive precision & cross-ref fixes. Parallel with B-W1 & B-W3. *(Note: `DR01-14`, `DR01-18`, `INT-05` applied later in B-ED after text edits settle.)* |
| **B-W3** (Eval, Limits, App. A) | Technical Writer | `drafts/sec-07-evaluation-examples.tex`, `drafts/sec-08-limitations-validity.tex`, `drafts/app-a-provenance-licenses.tex` | `sec-07`: `DR01-21` (Option A disclosure), `DR01-23` (`L141`, `L238`), `INT-04` (`L253`);<br>`sec-08`: **`DR01-20` + `INT-02` (single atomic edit at `L10`)**, `DR01-21` (Table 33 Option A), `DR01-22` (`L11`), `DR01-23` (`L25`, `L30`), brief pointers for `DR01-07`/`DR01-11`;<br>`app-a`: `DR01-23` (`L134`, `L148`) + **`R2-D06` App. A.3 sentence** | Substantive contradiction fix, Option A disclosures, and clean governance wording. Parallel with B-W1 & B-W2. |
| **B-W4** *(active — gated)* | Technical Writer | `drafts/sec-00-abstract.tex` (`INT-03`), `drafts/sec-09-conclusion.tex` *(ripple audit only)* | `INT-03` (`sec-00:L2` `D05` framing); verify zero ripple conflict in `sec-09` with `DR01-07`/`DR01-11`/`DR01-20`/`DR01-21` | **Gated:** finalize `sec-00` and audit `sec-09` only after B-W1/B-W2/B-W3 receive independent `OK`. Carry `sec-09` forward byte-identically if ripple audit finds no conflict. |
| **B-ED** (Integration, Metadata & Layout) | LaTeX Editor | `integrated/` (`main.tex`, `preamble.tex`, `Makefile`, `latexmkrc`, `BUILD.md`, `editorial-changes.md`, copied `sections/`, `assets/`, `references.bib`) | `DR01-14` (Listings 3, 4, 5), `DR01-18` (Table 24 en-dashes), `DR01-24` (Tables 36 & 37 `\textemdash`), `INT-05` (Table 14 `llL`), `INT-06` (`app-a:L140` `\allowbreak`), `R2-D06` (`report-v2` metadata & PDF filename) | **Gated:** integrate **only** after all modified Writer sections pass independent section `OK`. Reconcile `editorial-changes.md` for `report-v2` (noting carried-forward vs. changed files). |
| **B-REV** (Independent Re-Review) | Report Reviewer *(independent)* | `reviews/review-sec-*.md`, `reviews/review-final-r2.md` | Verifies every modified section against `feedback-disposition.md` (and `ev-r4-errata.md`), checks regressions & dependencies, and inspects complete integrated `report-v2` source + compiled PDF visually. | Section `OK` before integration; final `OK` before renewed Owner approval. |

### 3.2 Ripple-Effect Check Across Substantive Sections
- **Abstract (`sec-00`):** Edited under approved `INT-03` (`D05` framing; preserve concise Abstract budget). Re-verify zero claims about temporal/modal enforcement, `«instantiation»` emitting `rdf:type`, `«type»` disjointness exemptions, `DK-REL-01` lacking axioms, or `embedded`/`embed` profile checks.
- **Conclusion (`sec-09`):** Contains zero contradictory statements against `DR01-07`, `DR01-10`, `DR01-11`, `DR01-13`, `DR01-17`, or `DR01-20`. Reviewer/Writer will perform ripple audit against accepted B-W1/B-W2/B-W3; carry forward byte-identically if clean.
- **Section 3 (`sec-03`):** **100% byte-identical carry-forward** (`DR01-07` placed in §2.4 + §8.1; `INT-03` `RD-*` parenthetical placed in `sec-01`).
- **Cross-references:** Updating `DR01-15` (§4.1 → §5.2), `DR01-16` (Table 26 → `spec §3.2 [4]`, `spec §3.4 [4]` / report §3.5), `DR01-19` (App. B.2 → matching Table 26), and `DR01-08` (§1.2 → App. A.3) uses `\cref{...}` / consistent labels; zero label renames required.

---

## 4. Explicit Carry-Forward Inventory (Unaffected Accepted `report-v1` Work)

The following artifacts retain their prior verified acceptance (`WP-A`–`WP-E`, `ev-r3`, Final Review `r2` `d7a51f18417a92b6da279dcb7c4fc36c9eaacd6d`) and must be copied verbatim without gratuitous editing:

| Artifact (from `releases/v1.0.0/final/` or `evidence/`) | Prior Acceptance | Carry-Forward Condition |
| --- | --- | --- |
| `sections/sec-03-design-scope.tex` (`19,733` B) | `WP-B` `r1`/`r2` `OK` | **Byte-identical carry-forward** (`R2-D01(i)` & `R2-D02` keep `sec-03` untouched). |
| `sections/sec-09-conclusion.tex` (`5,943` B) | `WP-E` `r1` `OK` | Byte-identical if `B-W4` ripple audit finds zero conflict. |
| `assets/figures/directkg-gufo-disjointness.pdf` (`38,464` B) | `WP-A` `r2` / Final `r2` `OK` | Byte-identical vector asset (`rsvg-convert 2.58.0`). |
| `references.bib` (`18,978` B, `35` verified entries) | `ev-r3` (`e9dd580d...`) `OK` | Byte-identical (`R2-D04` deferred standalone `PMC8442656`). |
| `macros.tex` (`2,206` B) | Final `r2` `OK` | Byte-identical (`DR01-18` fixed in `sec-06` Table 24 by moving `--` outside `\ruleid{}`). |
| `ev-r3` evidence files | `ev-r3` (`e9dd580d...`) `OK` | Referenced immutably; **never** edited in place (`INT-01` errata recorded separately in `ev-r4-errata.md`). |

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

## 7. Active Post-Approval Phase 6.4 / 6.5 Handoffs (`APPROVED BY OWNER`, `2026-12-21`)

All assignments below are **ACTIVE** under owner-approved `r2-plan-r2` (based on committed proposal `fd89710789aaafe8ea8543daf51d9784e32dd2a0`, software baseline `v1.0.0` / `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`, predecessor `report-v1` / `94b46fa36038fe012a814a63f3207f8464d7c91e`, PDF SHA-256 `05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae`). Dispatch respecting dependency gates:

| Handoff ID | Recipient | Trigger / Inputs | Deliverable Location |
| --- | --- | --- | --- |
| **`TR-v1.0.0-R2-P6.4-EV`** | `research-and-evidence-analyst-v2` | Active immediately (`INT-01` errata note only; zero new runs per `R2-D03` Option A) | `versions/report-v2/evidence/ev-r4-errata.md` |
| **`TR-v1.0.0-R2-P6.4-W1..W3`** | `technical-writer-v2` *(parallelizable)* | Active immediately (approved `r2-plan-r2` + `report-v1/final/sections/` starting files) | `versions/report-v2/drafts/{sec-01,sec-02,sec-04,sec-05,sec-06,sec-07,sec-08,app-a,app-b}*.tex` |
| **`TR-v1.0.0-R2-P6.4-W4`** | `technical-writer-v2` *(gated)* | After `B-W1`–`B-W3` pass independent section `OK` (`INT-03` on `sec-00` + `sec-09` ripple audit) | `versions/report-v2/drafts/sec-00-abstract.tex` *(+ `sec-09` note/copy)* |
| **`TR-v1.0.0-R2-P6.4-SEC-REV`** | `report-reviewer-v2` *(independent)* | Exact modified `drafts/*.tex` + `ev-r4-errata.md` | `versions/report-v2/reviews/review-sec-*.md` |
| **`TR-v1.0.0-R2-P6.5-ED`** | `latex-editor-v2` *(gated)* | Independent `OK` on all modified fragments (`DR01-14`, `DR01-18`, `DR01-24`, `INT-05`, `INT-06`, `R2-D06` metadata) | `versions/report-v2/integrated/` + compiled `ontouml-directkg-v1.0.0-technical-report-v2.pdf` |
| **`TR-v1.0.0-R2-P6.5-FINAL-REV`** | `report-reviewer-v2` *(independent)* | Complete `integrated/` + compiled PDF | `versions/report-v2/reviews/review-final-r2.md` |
| **`TR-v1.0.0-R2-P6.5-PKG`** | `latex-editor-v2` → `report-architect-v2` *(gated)* | Final `OK` + renewed exact Owner approval | `versions/report-v2/final/` + updated `releases/v1.0.0/README.md` |

---

*Plan status: **`APPROVED BY OWNER`** (`r2-plan-r2`, `2026-12-21`). Do not create `evidence/`, `drafts/`, `integrated/`, or `final/` until respective Phase 6.4/6.5 agents execute their assignments.*
