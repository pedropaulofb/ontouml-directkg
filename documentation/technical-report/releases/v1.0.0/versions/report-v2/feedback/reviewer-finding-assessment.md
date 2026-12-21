# Phase 6.2b Independent Feedback Finding Assessment — `TR-v1.0.0-R2-P6.2-REVIEWER`

> **Governance Notice:** This document is an **independent, read-only Phase 6.2 finding assessment** per `documentation/technical-report/prompts/README.md` §6.2. It is **NOT** a section or final acceptance verdict (`OK`/`NOT OK`), does **NOT** approve a revision plan, does **NOT** authorize corrections or new experiments, and does **NOT** substitute for Project Owner approval.

## 1. Metadata & Verification Boundaries

| Field | Verified Record |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-R2-P6.2-REVIEWER` |
| **Role** | Independent Report Reviewer (`report-reviewer-v2`) |
| **Date** | 2026-12-21 |
| **Repository / Branch / HEAD** | `/home/antigravity/pedropaulofb/ontouml-directkg` / `technical-report/v1.0.0-report-v2` / `d547d8ea177c3aa5cd8341647bd8db14ed346f05` |
| **Software Baseline** | Tag `v1.0.0` → **`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`** *(independently verified via `git rev-parse v1.0.0^{commit}`)* |
| **Predecessor Manuscript (`report-v1`)** | Package commit `94b46fa36038fe012a814a63f3207f8464d7c91e`; PDF `documentation/technical-report/releases/v1.0.0/final/ontouml-directkg-v1.0.0-technical-report.pdf` (`63` pp., A4 `595.276 × 841.89 pts`, PDF `1.5`, `993,664` B, SHA-256 **`05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae`** — independently verified) |
| **Prior Approved Plan (`plan-r2`)** | Commit `2b7536f39bf3081980b046ed68fea026143ba1a8` (`report-plan.md`) |
| **External Review (`report-v1-deepreview-01`)** | `external-reviews/report-v1/deepreview-01/{METADATA.md,feedback.pdf,feedback.txt}` (`feedback.pdf`: `495,056` B, SHA-256 `bb25e5ba9e0ca650dbba013ae60f412c7f3d500065cd409c9c9e3bb376b9a799`; `feedback.txt`: `25,282` B, SHA-256 `b19231c2a06974c111af816b6663e8ba567093962f0102c9da40499c4ddb282c` — independently verified) |
| **Intake Handoff (Phase 6.1)** | `versions/report-v2/feedback/intake-and-validation-handoff.md` (commit `0404b4333de2347a0036b1b2fe74d64fc66c8db`) |
| **Analyst Evidence (Phase 6.2a)** | `versions/report-v2/feedback/analyst-validation-evidence.md` (commit `d547d8ea177c3aa5cd8341647bd8db14ed346f05`) |
| **Working-Tree Check** | `git status --short` → **empty** (strictly read-only; all temporary renders stored under `/tmp/directkg-v2-assessment/`) |

**Pagination convention:** `report-v1` has 1 unnumbered cover (PDF p. 1), 2 Roman frontmatter pages (`i`–`ii`, PDF pp. 2–3), and 60 Arabic-numbered pages (Arabic p. *X* = physical PDF p. *X+3*).

**Preserved verification boundaries:**
1. **Unavailable DeepReview input fingerprint:** No Google DeepReview submission receipt, job ID, or cryptographic upload hash exists (`METADATA.md:L12`). Byte identity of the PDF originally uploaded to the external service is not independently cryptographically verified.
2. **No new empirical/reasoner/OWL API/live HTTP runs executed:** Consistent with read-only Phase 6.2 rules, zero conversions, HermiT/Pellet runs, targeted `OWL2DLProfile` runs, or live HTTP requests (including `arXiv:2603.20948` and `PMC8442656`) were performed.
3. **Not an exhaustive new audit:** `INT-05` and `INT-06` are minor visual defects incidentally observed during rendered-page inspection; no claim of exhaustive re-audit of every unmodified paragraph is made.

---

## 2. Independent Format & Visual Verification

### 2.1 `feedback.pdf` vs. `feedback.txt` Correspondence
- **Byte hashes verified:** Exact match to `METADATA.md` and Phase 6.1 intake (`feedback.txt` = `25,282` B / `100` lines / `b19231c2...`; `feedback.pdf` = `495,056` B / `bb25e5ba...`).
- **Normalized text similarity:** `difflib.SequenceMatcher` after normalizing CRLF, Markdown markers (`#`, `` ` ``, `*`, `---`), and whitespace yielded **`0.996122`**. Exact marker counts match across `TXT`, `pdftotext`, and `pdftotext -raw`: `Reference Paper:` = `3/3/3`, `Recommendation:` = `3/3/3`, `–-` = `1/1/1`.
- **Wrapped-hyphen nuance confirmed:** Standard `pdftotext` drops wrapped hyphens (`pre-release`, `property-chain/simplicity`, `subclass-inherited`, `DK-HO-03`, `non-breaking`, `Cross-referencing`, `line-count`). `pdftotext -raw` **confirms** every literal `-` glyph is preserved in the PDF stream immediately before `\n` (e.g., `'pre-\nrelease'`, `'DK-\nCLS-03'`, `'property-\nchain/simplicity'`, `'subclass-\ninherited'`, `'DK-HO-\n03'`, `'non-\nbreaking'`, `'Cross-\nreferencing'`, `'line-\ncount'`), and `'--dkgm-vocabulary'` is intact verbatim. **100% substantive agreement** between formats.

### 2.2 Direct Visual Inspection of Rendered `report-v1` PDF Pages (`pdftoppm -r 140` + PNG inspection)

| Finding | Physical PDF pp. (Arabic pp.) | Visual Observation Confirmed in Rendered PNG |
| --- | --- | --- |
| **`DR01-14` Listing 3** | PDF pp. 21–22 (Arabic pp. 18–19) | Code block sits at the bottom of Arabic p. 18; caption `Listing 3:` is orphaned on Arabic p. 19 **beneath Table 11** (which belongs to §4.4). Confirmed. |
| **`DR01-14` Listing 4** | PDF pp. 24–26 (Arabic pp. 21–23) | Code block starts at the bottom of Arabic p. 21, is interrupted by **Table 13** (full page, Arabic p. 22) and **Tables 14 & 15** (top of Arabic p. 23), and resumes with its final lines and caption `Listing 4:` mid Arabic p. 23. Confirmed. |
| **`DR01-14` Listing 5** | PDF pp. 30–31 (Arabic pp. 27–28) | Code block sits at the bottom of Arabic p. 27; caption `Listing 5:` is orphaned at the top of Arabic p. 28. Confirmed. |
| **`DR01-18` Table 24** | PDF p. 35 (Arabic p. 32) | `datatypes.py` renders `DK-DAT-01--02/04--05` and `enumerations.py` renders `DK-CLS-10--11` with **literal double hyphens (`--`)** in monospace font. Confirmed (root cause: `macros.tex:L20` breaks `-` inside `\ruleid{}`). |
| **`DR01-24` Tables 36 & 37** | PDF pp. 55–56 (Arabic pp. 52–53) | Empty cells inside `\ttfamily` columns visibly render as **`–-`** (en-dash + hyphen, U+2013 U+002D; confirmed exact count **`16`** across entire 63-page PDF via `pdftotext -layout`), distinctly broken compared to the solid em-dash **`—`** in Table 36's roman `Bytes` column. Table 36: `6` cells (`Git Blob SHA`); Table 37: `4` cells (`Ontology`: runs 3, 5, 6, 8) + `6` cells (`Provenance`: runs 1, 2, 3, 5, 6, 8). Confirmed (root cause: `---` in `lmodern` T1 `\ttfamily`). |
| **`INT-05` Table 14** *(new)* | PDF p. 26 (Arabic p. 23) | Top-right cell (`Conclusion of memberOf ◦ subCollectionOf`) exhibits visibly stretched inter-word gaps because `tabularx` uses justified `X` (`sec-04:L306`) instead of ragged-right. |
| **`INT-06` App. A.3** *(new)* | PDF p. 56 (Arabic p. 53) | The `\code{oliveira2022rose}` bullet line protrudes slightly past the right margin (`oliveira2022rose` overhangs slightly in `app-a:L140`). |

### 2.3 Key Correction to Analyst Evidence (`INT-CAND-1` → `INT-01`)
The Analyst's `analyst-validation-evidence.md:L60` stated that commit `fa0331f6...` cited in `ev-r3` `evidence/evaluation-and-licenses.md:L20` is *"nonexistent in repository (`git log --all` returns zero matches)"*. **Independent verification refutes the "nonexistent" claim:**
- `git rev-parse fa0331f6` resolves to **`fa0331f6646eb87c826fb7c00f6edb5476a8a99d`** (`commit` object).
- `git log --oneline` shows **`fa0331f Emit qualified data cardinalities for typed data properties (#67)`** (default 7-char abbreviation caused `grep fa0331f6` to miss it!).
- The real defect in `ev-r3` `evidence/evaluation-and-licenses.md:L20` is **conflating the code merge commit (`fa0331f6...`) with the post-`#67` *capture* commit (`4567ccd69b4e0e591b9c23023ee79031e06a23fc`)**, matching `review-wp-d-r1.md:L77`. **`report-v1` is unaffected** (`sec-07:L125` and `app-a:L25` both cite `4567ccd6...`).

*(All other substantive technical findings in `analyst-validation-evidence.md` were independently verified against `git show v1.0.0:...` and `final/sections/*.tex`, with minor blank-line-numbering offsets from `sed`/`nl` noted where applicable — e.g., `transformation-specification.md` `DK-INS-01` starts at `L2635`, `DK-CLS-03` at `L738`, `classifiers.py` `_ULTIMATE` at `L15` and `emit_stereotype_disjointness` at `L189–197`, `relation_axioms.py` `_CHARACTERISTICS` at `L10–15` in a 58-nonblank-line file; none alter any substantive conclusion.)*

---

## 3. Summary Disposition Matrix (30 Items)

| Disposition | Count | IDs |
| --- | ---: | --- |
| **`ACCEPT`** (supported material defect requiring correction in `report-v2`) | **18** | `DR01-07`, `DR01-08`, `DR01-09`, `DR01-10`, `DR01-11`, `DR01-13`, `DR01-14`, `DR01-15`, `DR01-16`, `DR01-17`, `DR01-18`, `DR01-19`, `DR01-20`, `DR01-21`, `DR01-22`, `DR01-23`, `DR01-24`, `INT-02` |
| **`ACCEPT-OPTIONAL`** (supported improvement, not a material defect; owner authorization needed) | **6** | `DR01-12`, `INT-01`, `INT-03`, `INT-04`, `INT-05`, `INT-06` |
| **`REJECT`** (false positive, already-disclosed non-defect, or out-of-scope change) | **3** | `DR01-03`, `DR01-04`, `DR01-05` |
| **`DEFER`** (valid/useful item explicitly postponed; material consequence stated) | **3** | `DR01-01`, `DR01-02`, `DR01-06` |
| **`NEEDS-EVIDENCE`** (cannot yet resolve; required evidence stated) | **0** | *(None; note unverified external `PMC8442656` metadata only if owner opts to add a standalone BibTeX entry under `DR01-06`.)* |

---

## 4. Detailed Finding-by-Finding Assessment

### A. High-Level / Cross-Cutting Weaknesses (`DR01-01` – `DR01-06`)

#### `DR01-01` — Absence of Reasoner-Based Consistency & Satisfiability Verification
- **Location:** §3.4 (`sec-03:L54`, Arabic p. 11 / PDF p. 14), §7.4 (`sec-07:L262`, Arabic p. 45 / PDF p. 48), §8.3 Table 33 (`sec-08:L58`, Arabic p. 49 / PDF p. 52), §9 (`sec-09:L38`, Arabic p. 50 / PDF p. 53).
- **Proposed Disposition:** **`DEFER`**
- **Rationale & Independent Evidence:** Verified zero reasoner/OWL API tests exist in `v1.0.0` `tests/`, `.github/`, `src/`, `vocabulary/`, or `pyproject.toml` (only a historical pre-implementation HermiT `1.4.5.456` probe in `v1.0.0:tests/coverage.md:L16404`). `report-v1` already discloses honestly that `OWL2DLProfile` checks syntax/global restrictions only and that logical consistency, entailment, and satisfiability were not tested (`sec-03:L54`, Table 33 `L58`, `sec-09:L38`). Thus there is **no misstatement** in `report-v1`. Running HermiT/Pellet experiments is a valid future evaluation step beyond `plan-r2` scope. **Material consequence of deferral:** logical consistency, class satisfiability, and intended entailments of `v1.0.0` outputs remain empirically unverified by automated reasoning.
- **Uncertainty / Limits:** Logical entailment risks for `DK-CLS-03` (`«type»`) are addressed analytically under `DR01-11` without running a reasoner.
- **Affected Sections / Files:** None required unless owner authorizes new experiments (already disclosed in §3.4, §7.4, Table 33, §9).
- **Recommended Responsible Role:** Owner / Architect (future-release evaluation planning only).
- **Dependencies / Scope-Expansion Flag:** **Scope expansion** if HermiT/Pellet runs are requested for `report-v2` (would route to Analyst first).

#### `DR01-02` — 50/131 Unavailable D05 Cases, Mereological Bridges, and Material Chains
- **Location:** §7.3 (`sec-07:L238–244`, Arabic p. 44 / PDF p. 47), §8.3 Table 33 (`sec-08:L54`, Arabic p. 49 / PDF p. 52), §9 (`sec-09:L37`, Arabic p. 50 / PDF p. 53).
- **Proposed Disposition:** **`DEFER`**
- **Rationale & Independent Evidence:** Verified `ev-r3` `evaluation-and-licenses.md:L104–163`: `81` verified (`61.8%`), `50` unavailable (`38.2%`). Confirmed `S13` (`memberOf`), `S14` (`subCollectionOf`), `S15` (`subQuantityOf`), and `X01`, `X02`, `X04`, `X05`, `X06` are in `only_supported_on_unresolved_candidates`, while `X03` and `X07` are in `no_positive_witness_from_screen`. Verified unit tests exist in `v1.0.0:tests/transformation/test_relations.py` (`L1940`, `L2131`, `L2399`). `report-v1` already discloses this limitation explicitly in §7.3, Table 33, and §9. **Material consequence of deferral:** those constructs remain validated by unit tests rather than real-world Catalog witnesses.
- **Uncertainty / Limits:** Does not address default `--provenance embedded` / `--dkgm-vocabulary embed` omission (assessed separately in `DR01-21`).
- **Affected Sections / Files:** None required (already disclosed in §7.3, Table 33, §9).
- **Recommended Responsible Role:** Owner / Architect (future-release Catalog expansion).
- **Dependencies / Scope-Expansion Flag:** **Scope expansion** if expanding the Catalog sample beyond D05's four models.

#### `DR01-03` — Mutable Default `owl:imports` (`DKGM 0.1.4` → `0.1.5`, `32` → `0` Findings)
- **Location:** §4.1 (`DK-GEN-04`, Arabic p. 14 / PDF p. 17), §5.4 Table 22 (Arabic p. 29 / PDF p. 32), §7.4 (Arabic p. 45 / PDF p. 48), §8.2 (`sec-08:L22`, Arabic p. 47 / PDF p. 50), §9 (`sec-09:L33`, Arabic p. 50 / PDF p. 53).
- **Proposed Disposition:** **`REJECT`** *(as a defect against `report-v1`; `v1.0.0` software/spec change is out of scope)*
- **Rationale & Independent Evidence:** Verified `v1.0.0:src/ontouml_directkg/dkgm.py:L9, L23–25` emits unversioned `https://w3id.org/directkg/vocab/dkgm` per normative `DK-GEN-04`, and `profile-results.json` confirms `0.1.4` = `32` findings vs. `0.1.5` = `0` findings. `report-v1` already reports this design trade-off accurately across five sections and explicitly recommends pinning a versioned IRI when immutable closures are required (`sec-08:L22`, `sec-09:L33`). Pinning `owl:imports` in code would violate immutable `v1.0.0` normative semantics.
- **Uncertainty / Limits:** None for `report-v1` accuracy.
- **Affected Sections / Files:** None.
- **Recommended Responsible Role:** None (report); Owner/Spec Maintainer only if revisiting default import pinning in a future software version.
- **Dependencies / Scope-Expansion Flag:** **Out of scope** (normative `v1.0.0` behavior cannot be altered in `report-v2`).

#### `DR01-04` — Archived Logs / No Independent Re-Execution or Live HTTP Probing
- **Location:** §1 fn. 1, §5.4, §6.5, §8.2 (`sec-08:L25`, Arabic p. 47 / PDF p. 50), §8.3 Table 33 (`sec-08:L60`, Arabic p. 49 / PDF p. 52).
- **Proposed Disposition:** **`REJECT`** *(as a defect against `report-v1`)*
- **Rationale & Independent Evidence:** `plan-r2` (`D-04`) explicitly authorized reusing archived CI logs, PR #72 JSON/CSV outputs, and owner-forwarded Issue #57 review acceptance without mandatory re-execution. `report-v1` transparently discloses this boundary (and notes live HTTP endpoints were not re-probed during report preparation; note also that PR #72's own *archived* `profile-results.json` did record `resolved_version: https://w3id.org/directkg/vocab/dkgm/0.1.5` from `2026-12-17`). Under workflow rules, non-re-execution is not a defect when boundaries are documented honestly and evidence artifacts support verification.
- **Uncertainty / Limits:** Live link stability over time remains externally unverified (already disclosed).
- **Affected Sections / Files:** None *(note: phrasing `"during Phase 2 evidence auditing"` in `sec-08:L25` is handled under `DR01-23`)*.
- **Recommended Responsible Role:** None.
- **Dependencies / Scope-Expansion Flag:** **Scope expansion** if owner mandates fresh CI/HTTP re-execution for `report-v2`.

#### `DR01-05` — Author-Overlap Selection Bias in Four-Model Catalog Sample
- **Location:** Abstract (`sec-00:L2`), §1.3 (`sec-01:L32`), §7.3 (`sec-07:L137`), §8.3 Table 33 (`sec-08:L56`, Arabic p. 49 / PDF p. 52).
- **Proposed Disposition:** **`REJECT`** *(as a defect against `report-v1`)*
- **Rationale & Independent Evidence:** Verified `ev-r3` and `references.bib`: Barcelos co-authored 3 of 4 models (ResiliOnt, Person Birth, Sex & Gender); Oliveira, Sales, and Guizzardi co-authored both ResiliOnt and ROSE. `report-v1` already discloses this explicitly in the Abstract, §1.3, §7.3, and Table 33 (`sec-08:L56`). Cannot retroactively alter the completed D05 evaluation sample within `report-v2`.
- **Uncertainty / Limits:** None.
- **Affected Sections / Files:** None.
- **Recommended Responsible Role:** None.
- **Dependencies / Scope-Expansion Flag:** None (no scope change).

#### `DR01-06` — Head-to-Head Empirical Comparisons Against Related Transformers (+ Ref Verification)
- **Location:** §2.3–2.4, §8.3 Table 33 (`sec-08:L59`, Arabic p. 49 / PDF p. 52), §9 (`sec-09:L38`, Arabic p. 50 / PDF p. 53), `references.bib`.
- **Proposed Disposition:** **`DEFER`**
- **Rationale & Independent Evidence:** `plan-r2` (`D-04`, `report-plan.md:L42, L223–224`) explicitly excluded head-to-head empirical benchmarks against `gUFO`, `ontouml-js`, and `OntoUML2OWL+SWRL`. `report-v1` already lists them honestly as non-normative future work (`sec-09:L38`). **Material consequence of deferral:** claims remain strictly descriptive/functional, not comparative or performance-oriented.
  - **Independent verification of DeepReview's 3 inline references against `report-v1/final/references.bib`:**
    1. `Almeida et al. (2026)` — **matches** `lit:almeida2026gufo` (`references.bib:L312–319`, `arXiv:2603.20948`, same 4 authors).
    2. `Fonseca et al. (2021)` — **no standalone `.bib` entry**; mentioned only in `lit:ontouml-js` `note` (`L324`: `"Fonseca et al. (PMC8442656)"`).
    3. `Barcelos et al. (2013)` — **DeepReview omits 5th author `Maxwell E. Monteiro`**; `report-v1`'s `lit:barcelos2013ontouml2owl` (`L291–302`) correctly lists all 5 authors (CEUR-WS Vol. 1041, pp. 130–141).
- **Uncertainty / Limits:** `arXiv:2603.20948` and `PMC8442656` were not re-queried live online.
- **Affected Sections / Files:** None required *(if owner later requests a standalone BibTeX entry for `PMC8442656`, primary publisher/PMC metadata must be verified first)*.
- **Recommended Responsible Role:** Owner / Architect (future benchmark planning only).
- **Dependencies / Scope-Expansion Flag:** **Scope expansion** (explicitly excluded by `D-04`).

---

### B. Framing, Background, Design Goals, and Semantic Boundaries (`DR01-07` – `DR01-09`)

#### `DR01-07` — Missing Explicit Atemporal / Modal-Semantics Boundary
- **Location:** §1 (`sec-01:L3`, Arabic p. 1 / PDF p. 4), §2.1 (`sec-02:L7`, Arabic p. 4 / PDF p. 7), §§2.3–2.4, §§3.4–3.5, §8.1.
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** Verified zero occurrences of `atemporal`, `snapshot`, `modal`, `anti-rigid`, `rigidity`, `4D`, `fluent`, or `time-index` across all `final/sections/*.tex`. Meanwhile `sec-01:L3` motivates OntoUML via `"how entities change over time"` and `sec-02:L7` defines rigid vs. anti-rigid sortals (`«kind»` vs. `«role»`/`«phase»`). Confirmed in `v1.0.0:transformation-specification.md` (`L1424`, `L1692`, `L1740`) that DirectKG emits no temporal indices, 4D fluents, trope reification, or modal axioms enforcing rigidity/anti-rigidity or dynamic classification over time. Adding a concise, faithful statement prevents readers from inferring temporal/modal enforcement.
- **Uncertainty / Limits:** Strictly a report clarification matching `v1.0.0` (does not alter spec/code).
- **Affected Sections / Files:** `sec-02-background-related-work.tex` (§2.4) or `sec-03-design-scope.tex` (§3.5) + brief pointer in `sec-08-limitations-validity.tex` (§8.1). *Ripple check:* Abstract/Conclusion do not claim temporal/modal enforcement; no Abstract/Conclusion edit required unless desired for symmetry.
- **Recommended Responsible Role:** Technical Writer (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** None (no new evidence or software change needed).

#### `DR01-08` — Circular AI-Assistance Disclosure Pointer
- **Location:** §1.2 (`sec-01:L21`, Arabic p. 2 / PDF p. 5), cover (`main.tex:L70`, PDF p. 1), Appendix A.3 (`app-a:L146–152`, Arabic p. 54 / PDF p. 57).
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** Independently verified direct circularity: `sec-01:L21` says *"A complete disclosure statement appears in the front matter"*, while `main.tex:L70` says *"full disclosure appears in `\cref{app:subsec-ai-disclosure}`"*. Fix §1.2 to point directly to Appendix A.3 (and optionally note the cover summary).
- **Uncertainty / Limits:** None.
- **Affected Sections / Files:** `sec-01-introduction.tex` (`L21`).
- **Recommended Responsible Role:** Technical Writer / LaTeX Editor (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** None.

#### `DR01-09` — Unqualified External-Spec Layout Phrase ("below `DK-CLS-04`")
- **Location:** §2.4 (`sec-02:L74`) and Figure 1 caption (`sec-02:L79`, Arabic p. 7 / PDF p. 10); compare Table 9 (`sec-04:L114–115`, Arabic p. 17 / PDF p. 20).
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** Verified both `sec-02:L74` and `sec-02:L79` say *"below `\ruleid{DK-CLS-04}`"* without specifying `in specification [4]` (`transformation-specification.md:L751–754`). In `report-v1`'s Table 9, no separate shared rule block sits immediately beneath `DK-CLS-04` (the rule is integrated into prose). Qualifying with `in specification [4]` (and optionally referencing §4.2) eliminates the misleading pointer.
- **Uncertainty / Limits:** None.
- **Affected Sections / Files:** `sec-02-background-related-work.tex` (`L74`, `L79`).
- **Recommended Responsible Role:** Technical Writer (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** None.

---

### C. Normative Transformation Specification and DKGM Mereology Vocabulary (`DR01-10` – `DR01-15`)

#### `DR01-10` — `DK-INS-01–03` Summary Omits Zero `rdf:type` Emission in `v1.0.0`
- **Location:** §4.7 Table 17 (`sec-04:L378–379`, Arabic p. 25 / PDF p. 28); cf. §7.3 (`sec-07:L195`, Arabic p. 43 / PDF p. 46) & §8.1 (`sec-08:L13`, Arabic p. 46 / PDF p. 49).
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** **Confirmed material clarity defect.** Verified `v1.0.0:transformation-specification.md:L2637` (`DK-INS-01`): *"Because the current conceptual-model input does not provide concrete instantiation links merely by declaring the association, the declaration itself MAY produce no RDF/OWL statement."* Verified `v1.0.0:src/ontouml_directkg/relations.py:L100–103` unconditionally discards `«instantiation»` relations (`L82`: *"No association or property resource, annotations, or instantiation fact is generated."*). Table 17's summary omits that decisive clause, creating an apparent contradiction with §7.3 ablation and §8.1.
- **Uncertainty / Limits:** Explicitly note both spec wording (`MAY produce no`) and `v1.0.0` implementation behavior (always emits zero `rdf:type` triples; categorizer rules `DK-HO-02–03` are the sole `rdf:type` emitters).
- **Affected Sections / Files:** `sec-04-transformation-mapping.tex` (§4.7 prose & Table 17 `L378–379`). *Ripple check:* §7.3 and §8.1 already state this accurately; Abstract/Conclusion unaffected.
- **Recommended Responsible Role:** Technical Writer (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** None.

#### `DR01-11` — `DK-CLS-03` Pairwise Disjointness Including `«type»` (No Direct-Subclass Exemption)
- **Location:** §4.2 Table 9 & prose (`sec-04:L114, L128, L135`, Arabic pp. 17–18 / PDF pp. 20–21); cf. §8.1.
- **Proposed Disposition:** **`ACCEPT`** *(for **report clarification only**; altering `type` membership in `DK-CLS-03` is **out of scope** for `report-v2`)*
- **Rationale & Independent Evidence:** **Confirmed material omission.** Verified `v1.0.0:transformation-specification.md:L738–743` includes `type` in `_ULTIMATE` (including same-stereotype pairs) with **no direct-subclass exemption**. Verified `v1.0.0:src/ontouml_directkg/classifiers.py:L15, L189–197` iterates over `combinations(sorted(classes, ...), 2)` without inspecting `rdfs:subClassOf` or `Generalization` elements — directly subclass-related `«type»` pairs **do** receive `owl:disjointWith`. Verified `test_classes.py:L124–148` uses a flat hierarchy only. Under OWL 2 Direct Semantics (analytical deduction, no reasoner run executed): (1) higher-order specialization (`B ⊑ A ∧ B ⊥ A`) makes `B` unsatisfiable (`owl:Nothing`); (2) overlapping higher-order categorizers (`C rdf:type T1 ∧ C rdf:type T2 ∧ T1 ⊥ T2`) render the ontology inconsistent. `report-v1` reproduces spec wording faithfully without stating the absence of a direct-subclass exemption or flagging these logical consequences.
- **Uncertainty / Limits:** Analytical OWL 2 Direct Semantics entailment only (no reasoner execution performed, consistent with `DR01-01`). Do **not** alter `v1.0.0` spec or claim an unapproved future fix.
- **Affected Sections / Files:** `sec-04-transformation-mapping.tex` (§4.2 prose) and `sec-08-limitations-validity.tex` (§8.1 cross-reference). *Ripple check:* Verify §9 does not imply multi-level `«type»` modeling is exempt from disjointness.
- **Recommended Responsible Role:** Technical Writer (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** Revisiting `type` membership in `DK-CLS-03` is a **normative software/spec change** (out of scope for `report-v2`; future release decision for Owner).

#### `DR01-12` — `DK-CLS-04` Group 4 Placement of `type`
- **Location:** §4.2 Table 9 & prose (`sec-04:L133`, Arabic p. 18 / PDF p. 21).
- **Proposed Disposition:** **`ACCEPT-OPTIONAL`**
- **Rationale & Independent Evidence:** Verified exact match across `v1.0.0:transformation-specification.md:L749`, `classifiers.py:L18–19`, and `report-v1` `sec-04:L133`. There is **no factual defect** in `report-v1`. Under `DK-CLS-04`, placing `type` in Group 4 makes `type` disjoint from Groups 1–3 (`abstract`/`datatype`/`enumeration`, `event`, `situation`), *not* from first-order endurants in Group 4 (though `DK-CLS-03` independently asserts disjointness between `type` and the 6 first-order ultimate sortals). A brief one-sentence note clarifying that Group 4 placement is an intentional `v1.0.0` spec choice (not a separate higher-order group) is optional polish.
- **Uncertainty / Limits:** Changing Group 4 membership is out of scope for `report-v2`.
- **Affected Sections / Files:** `sec-04-transformation-mapping.tex` (§4.2 prose, co-located with `DR01-11`).
- **Recommended Responsible Role:** Technical Writer (if owner authorizes optional polish).
- **Dependencies / Scope-Expansion Flag:** Depends on owner decision whether to include optional clarification alongside `DR01-11`.

#### `DR01-13` — `DK-REL-19` & DKGM `0.1.5` Part → Whole Orientation Assumption
- **Location:** §4.6.1 Table 14 & prose (`sec-04:L299–316`, Arabic p. 23 / PDF p. 26); §5.1 Table 20 (`sec-05:L18–27`, Arabic p. 27 / PDF p. 30).
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** **Confirmed material clarity omission.** Verified `v1.0.0:vocabulary/versioned/dkgm-vocabulary-v0.1.5.ttl:L38–74`: all four property definitions, examples, and the asymmetric mixed chain `(dkgm:memberOf dkgm:subCollectionOf) ⊑ dkgm:memberOf` strictly assume **Part → Whole** orientation. Verified `v1.0.0:transformation-specification.md:L2376, L2380` explicitly warns that opposite primary direction yields unintended generic assertions and is never reversed/fixed. `report-v1` notes unchecked primary direction (§3.5, §4.6.1) but omits the explicit **Part → Whole** assumption and the consequence that Whole → Part models silently invert DKGM semantics and prevent intended mixed-chain entailments.
- **Uncertainty / Limits:** None.
- **Affected Sections / Files:** `sec-04-transformation-mapping.tex` (§4.6.1 prose) and `sec-05-dkgm-vocabulary.tex` (§5.1 prose/Table 20 note). *Ripple check:* Brief cross-reference in §8.1 optional.
- **Recommended Responsible Role:** Technical Writer (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** None.

#### `DR01-14` — Split Listings 3, 4, and 5 Across Page Breaks / Floats
- **Location:** Listing 3 (`sec-04:L169–176`, Arabic pp. 18–19 / PDF pp. 21–22); Listing 4 (`sec-04:L271–296`, Arabic pp. 21–23 / PDF pp. 24–26); Listing 5 (`sec-05:L33–44`, Arabic pp. 27–28 / PDF pp. 30–31).
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** Visually confirmed on rendered PDF pp. 21–22, 24–26, and 30–31 (§2.2 above). None of the three `\begin{lstlisting}` blocks specifies `float=` (or non-breaking container), separating captions from code — severely so for Listing 4 (interrupted by Tables 13, 14, and 15). Material readability/layout defect.
- **Uncertainty / Limits:** Float adjustments must be visually re-verified on the recompiled `report-v2` PDF to avoid introducing new pagination defects.
- **Affected Sections / Files:** `sec-04-transformation-mapping.tex` (`L169`, `L271`), `sec-05-dkgm-vocabulary.tex` (`L33`).
- **Recommended Responsible Role:** LaTeX Editor (final PDF verification by Reviewer).
- **Dependencies / Scope-Expansion Flag:** Coordinate after substantive edits to §§4–5 (Technical Writer) so final float placement settles cleanly.

#### `DR01-15` — Imprecise Cross-Reference to Figure 1 Under `DK-GEN-04`
- **Location:** §4.1 `DK-GEN-04` (`sec-04:L66`, Arabic p. 14 / PDF p. 17) → Fig. 1 (`sec-02:L79`, Arabic p. 7 / PDF p. 10) vs. §5.2 (`sec-05:L55–59`, Arabic p. 28 / PDF p. 31).
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** Verified `sec-04:L66` cites `\cref{fig:bg-directkg-gufo-disjointness}` (which depicts class-level `:Person` vs. `:Employment` disjointness, not DKGM/mereology) for DKGM's independence from gUFO. Section 5.2 is titled *Independence from gUFO* and directly explains the parallel to Fig. 1. Repointing to `\cref{subsec:dkgm-gufo-independence}` (§5.2) fixes the imprecise cross-reference.
- **Uncertainty / Limits:** None.
- **Affected Sections / Files:** `sec-04-transformation-mapping.tex` (`L66`).
- **Recommended Responsible Role:** Technical Writer / LaTeX Editor (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** None.

---

### D. Software Architecture, Public Interfaces, Diagnostics, and Quick-Reference (`DR01-16` – `DR01-19`)

#### `DR01-16` — Unqualified External Section References (`§3.2`, `§3.4`) in Table 26
- **Location:** §6.4 Table 26 (`sec-06:L155–156`, Arabic p. 35 / PDF p. 38); cf. Table 25 (`sec-06:L120`), report §3.4 (`sec-03:L52`) vs. §3.5 (`sec-03:L76`).
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** Verified Table 26 prints `\S3.2, \ruleid{DK-DIAG-05}` and `within \S3.4 scope` / `\S3.4, \ruleid{DK-DIAG-05}` without qualifying `spec ... [4]` (unlike Table 25's `spec \S15 [4]`). Inside `report-v1`, **`§3.4`** is *OWL 2 Profile Boundary*, whereas source-ID scope is **`§3.5`**. Material cross-reference ambiguity.
- **Uncertainty / Limits:** None.
- **Affected Sections / Files:** `sec-06-architecture-interfaces.tex` (`L155–156`).
- **Recommended Responsible Role:** Technical Writer (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** None.

#### `DR01-17` — Missing Exact In-Memory Contract Details for `ConversionResult`
- **Location:** §6.2 (`sec-06:L102`, Arabic p. 33 / PDF p. 36) & §6.5 (`sec-06:L193`, Arabic p. 36 / PDF p. 39).
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** **Confirmed material API-contract omission.** Verified directly against `v1.0.0:src/ontouml_directkg/conversion.py:L40–55, L294–316` and `delivery.py:L84–106`:
  - **(a) Pre-`deliver()` in `sidecar` mode:** `convert()` populates `result.provenance = record.graph` (partial graph omitting the output-file entity, `dcterms:isFormatOf`, output basename, and output SHA-256 digest, which are added only when `delivery.py:L87, L99` calls `output_provenance()` and replaces `result.provenance`). Calling `to_provenance_turtle()` pre-delivery succeeds and returns that partial graph.
  - **(b) `to_provenance_turtle()` when `provenance_mode` is `"embedded"` or `"none"` (or aborted):** `result.provenance` is `None`; raises **`ValueError("No separate provenance graph is available")`**.
  - **(c) `to_turtle()` when `outcome == "aborted"` (`ontology is None`):** raises **`ValueError("An aborted conversion has no deliverable ontology")`**.
- **Uncertainty / Limits:** None. (No error in existing signatures; strictly missing contract behavior.)
- **Affected Sections / Files:** `sec-06-architecture-interfaces.tex` (`L102`, `L193`).
- **Recommended Responsible Role:** Technical Writer (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** None.

#### `DR01-18` — Literal Double Hyphens (`--`) in Table 24
- **Location:** §6 Table 24 (`sec-06:L59, L63`, Arabic p. 32 / PDF p. 35): `datatypes.py` and `enumerations.py`.
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** Visually confirmed on rendered PDF p. 35 (`DK-DAT-01--02/04--05`, `DK-CLS-10--11`). Root cause verified in `macros.tex:L20`: `\tl_replace_all:Nnn` replaces every `-` inside `\ruleid{}` with `-\penalty180\scan_stop:`, blocking en-dash ligatures. Fix by placing en-dashes outside `\ruleid{}` (matching Tables 6 and 38: e.g., `\ruleid{DK-CLS-10}--\ruleid{11}`).
- **Uncertainty / Limits:** None.
- **Affected Sections / Files:** `sec-06-architecture-interfaces.tex` (`L59`, `L63`).
- **Recommended Responsible Role:** LaTeX Editor (visual check by Reviewer).
- **Dependencies / Scope-Expansion Flag:** None.

#### `DR01-19` — Missing Parenthetical Primary-Rule References in Appendix B.2
- **Location:** Appendix B.2 (`app-b:L45, L48, L50`, Arabic pp. 54–55 / PDF pp. 57–58) vs. Table 26 (`sec-06:L156, L159, L161`).
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** Verified items 3 (`DUPLICATE_SOURCE_ID`), 6 (`INTERNAL_TRANSFORMATION_FAILURE`), and 8 (`SIDECAR_DELIVERY`) omit parenthetical rule references present on the other 5 items and in Table 26 (item 3 → `spec §3.4, DK-DIAG-05`; item 6 → `DK-DIAG-05`; item 8 → `DK-GEN-10`). Easy consistency fix.
- **Uncertainty / Limits:** None.
- **Affected Sections / Files:** `app-b-quick-reference.tex` (`L45`, `L48`, `L50`).
- **Recommended Responsible Role:** Technical Writer / LaTeX Editor (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** None.

---

### E. Verification, Empirical Evaluation, Limitations, and Artifact Provenance (`DR01-20` – `DR01-24`)

#### `DR01-20` — Section 8.1 Contradicts `DK-REL-01` / RD-17 on Relation Stereotypes
- **Location:** §8.1 bullet 1 (`sec-08:L10`, Arabic p. 46 / PDF p. 49); cf. §2.4 Listing 2 (`sec-02:L108–114`) & §4.6.1 Table 13 (`sec-04:L254`).
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** **Confirmed high-severity internal contradiction.** Verified directly in `v1.0.0:src/ontouml_directkg/relation_axioms.py:L10–58` and `relations.py:L19–22, L530–552` across all **15** recognized stereotypes:
  - 4 mereological (`memberOf`, `subCollectionOf`, `subQuantityOf`, `componentOf`): `rdfs:subPropertyOf dkgm:<st>` + ungated `owl:AsymmetricProperty`; datatype target rejected; **no** `UNMAPPED_RELATION_STEREOTYPE`.
  - 3 named in §8.1 (`characterization`, `externalDependence`, `mediation`) + `participational`: **RD-17 gated** `owl:AsymmetricProperty` (`characterization`, `mediation`, `participational`), `owl:IrreflexiveProperty` (`externalDependence`), and `owl:propertyDisjointWith` (`characterization` vs. `externalDependence`); datatype target rejected; **yes** `WARNING:UNMAPPED_RELATION_STEREOTYPE`.
  - 7 unaxiomatized (`historicalDependence`, `participation`, `creation`, `termination`, `manifestation`, `bringsAbout`, `triggers`): **no** stereotype-only property axioms; compatible datatype target allowed (`owl:DatatypeProperty`); **yes** `WARNING:UNMAPPED_RELATION_STEREOTYPE`.
  - `sec-08:L10` falsely collapses `«characterization»`, `«externalDependence»`, and `«mediation»` into *"ordinary `owl:ObjectProperty` declarations"*, contradicting `DK-REL-01`, `relation_axioms.py`, Listing 2, and Table 13.
- **Uncertainty / Limits:** None.
- **Affected Sections / Files:** `sec-08-limitations-validity.tex` (`L10` — **combine with `INT-02`**). *Ripple check:* Verify Abstract/Conclusion contain no overbroad claim mirroring `sec-08:L10`.
- **Recommended Responsible Role:** Technical Writer (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** Co-edit with `INT-02` (single atomic edit in `sec-08:L10`).

#### `DR01-21` — Unexercised Default `--provenance embedded` and `--dkgm-vocabulary embed`
- **Location:** §7.3–7.4 Tables 31–32 (Arabic pp. 42, 44–45 / PDF pp. 45, 47–48) & §8.3 Table 33 (`sec-08:L58`, Arabic p. 49 / PDF p. 52).
- **Proposed Disposition:** **`ACCEPT`** *(for **explicit disclosure** in §7.4 & Table 33; targeted new `OWL2DLProfile` runs flagged as optional scope expansion)*
- **Rationale & Independent Evidence:** Independently verified directly from `documentation/verification/v1.0.0-example-revalidation/artifact-inventory.json` and `profile-results.json`:
  - `--provenance` across 11 runs: **`0` `embedded`**, `2` `none`, `9` `sidecar`.
  - `--dkgm-vocabulary` across 11 runs: **`0` `embed`**, `10` `import`, `1` `none`.
  - `OWL2DLProfile` (`26` checks): **`0`** exercise `embedded` provenance or `embed` DKGM mode.
  - Pre-implementation historical probes in `v1.0.0:tests/coverage.md:L16330, L16370` checked those modes against **`DKGM 0.1.4` only** (not re-run post-`0.1.5` in PR #72).
  - Table 33 states only *"arbitrary configurations were not tested"*, obscuring that **default** `--provenance embedded` and `--dkgm-vocabulary embed` were unexercised by PR #72's `OWL2DLProfile` suite.
- **Uncertainty / Limits:** Historical `0.1.4` pre-implementation probes are not post-release `0.1.5` evidence.
- **Affected Sections / Files:** `sec-07-evaluation-examples.tex` (§7.4) and `sec-08-limitations-validity.tex` (Table 33 `L58`). *Ripple check:* Brief precision check in §9 (`L33` / `L37`) optional.
- **Recommended Responsible Role:** Technical Writer (then Reviewer) for disclosure; **Analyst first** only if Owner authorizes targeted `OWL2DLProfile` checks.
- **Dependencies / Scope-Expansion Flag:** Adding new `OWL2DLProfile` runs on `embedded`/`embed` would be a **scope expansion** requiring explicit Owner authorization.

#### `DR01-22` — Misattributed `restrictedTo` Rule Reference in §8.1 Bullet 2
- **Location:** §8.1 bullet 2 (`sec-08:L11`, Arabic p. 46 / PDF p. 49).
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** Verified `v1.0.0:transformation-specification.md`: `DK-GEN-06` (`L383`) covers packages/diagrams; `DK-GEN-07` (`L412`) covers custom `propertyAssignments`; **`restrictedTo` omission is specified in `DK-CLS-01` (`L719–727`, RD-22)** and cross-referenced in `DK-HO-04` (`L997`). Zero mention of `restrictedTo` inside `DK-GEN-06–07`. Fix attribution to `DK-GEN-06–07` (packages/diagrams/propertyAssignments) and `DK-CLS-01` / `DK-HO-04` (`restrictedTo`).
- **Uncertainty / Limits:** None.
- **Affected Sections / Files:** `sec-08-limitations-validity.tex` (`L11`).
- **Recommended Responsible Role:** Technical Writer (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** None.

#### `DR01-23` — Six Undefined Internal Workflow / Governance Labels (Incl. Raw BibTeX Key)
- **Location:** All 6 independently verified:
  1. `sec-07:L141` (Table 30 caption, Arabic p. 41 / PDF p. 44): literal `(\code{ev:issue36-evaluation})` instead of `\autocite{ev:issue36-evaluation}` (only raw `ev:*` key across the report).
  2. `sec-07:L238` (Arabic p. 44 / PDF p. 47): `three Adviser gap categories`.
  3. `sec-08:L25` (Arabic p. 47 / PDF p. 50): `during Phase~2 evidence auditing`.
  4. `sec-08:L30` (Arabic p. 47 / PDF p. 50): `earlier Architect discussions`.
  5. `app-a:L134` (Arabic p. 51 / PDF p. 54): `Per owner decision \code{D-06}`.
  6. `app-a:L148` (Arabic p. 54 / PDF p. 57): `In accordance with owner decision \code{D-03}`.
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** All 6 are confirmed undefined for external readers — and item 1 (`\code{ev:issue36-evaluation}`) is a literal raw BibTeX key printed in a caption. Replace with reader-facing phrasing and proper `\autocite{...}` without altering provenance facts.
- **Uncertainty / Limits:** Leave `app-a:L151` role names intact (contextually defined inside the AI-assistance disclosure describing the multi-agent workflow).
- **Affected Sections / Files:** `sec-07-evaluation-examples.tex` (`L141`, `L238`), `sec-08-limitations-validity.tex` (`L25`, `L30`), `app-a-provenance-licenses.tex` (`L134`, `L148`).
- **Recommended Responsible Role:** Technical Writer (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** None.

#### `DR01-24` — `–-` Rendering Artifact in Tables 36 and 37 (16 Cells)
- **Location:** Appendix A, Table 36 (`app-a:L42, L58, L60, L62, L88, L90, L92`, Arabic p. 52 / PDF p. 55) and Table 37 (`app-a:L103, L107, L109, L111, L115, L117, L121`, Arabic p. 53 / PDF p. 56).
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** Visually confirmed on rendered PDF pp. 55–56 and verified exact count **`16`** (`6` in Table 36 `Git Blob SHA` + `4` in Table 37 `Ontology` + `6` in Table 37 `Provenance`) via `pdftotext -layout`. Caused by `---` inside `>{\ttfamily\scriptsize}l` / `>{\ttfamily\tiny}l` under `lmodern` T1 (`preamble.tex:L5, L7`). Fix using `\textnormal{---}` or `\textemdash` so empty cells match Table 36's roman `Bytes` column (`—`).
- **Uncertainty / Limits:** Re-check rendered PDF pp. 55–56 after rebuild.
- **Affected Sections / Files:** `app-a-provenance-licenses.tex` (Tables 36 & 37).
- **Recommended Responsible Role:** LaTeX Editor (visual check by Reviewer).
- **Dependencies / Scope-Expansion Flag:** None.

---

### F. Internal Candidates & Newly Discovered Visual Findings (`INT-01` – `INT-06`)

#### `INT-01` *(mapped from `INT-CAND-1`)* — `ev-r3` Conflates `#67` Code Merge SHA With Post-`#67` Capture SHA
- **Location:** `ev-r3` `documentation/technical-report/releases/v1.0.0/evidence/evaluation-and-licenses.md:L20` (**`report-v1` is unaffected**).
- **Proposed Disposition:** **`ACCEPT-OPTIONAL`** *(evidence-record hygiene in `ev-r4` if carried forward)*
- **Rationale & Independent Evidence:** **Reviewer correction to Analyst:** `fa0331f6646eb87c826fb7c00f6edb5476a8a99d` **exists** in git (`fa0331f Emit qualified data cardinalities for typed data properties (#67)`) — it is **not** nonexistent. However, `evaluation-and-licenses.md:L20` mislabels it as the post-`#67` *capture* refresh commit; the actual capture commit is **`4567ccd69b4e0e591b9c23023ee79031e06a23fc`** (`examples: regenerate and verify captures following #67`), matching `review-wp-d-r1.md:L77`. Both `report-v1` `sec-07:L125` and `app-a:L25` already cite `4567ccd6...`.
- **Uncertainty / Limits:** Zero impact on `report-v1` PDF.
- **Affected Sections / Files:** `ev-r4` successor evidence ledger only (if created for `report-v2`).
- **Recommended Responsible Role:** Research and Evidence Analyst (optional hygiene).
- **Dependencies / Scope-Expansion Flag:** None (no change to `report-v1`/`report-v2` manuscript text needed).

#### `INT-02` *(mapped from `INT-CAND-2`)* — §8.1 Bullet 1 Omits `«termination»`/`«participational»` & Datatype-Valued Possibility
- **Location:** §8.1 bullet 1 (`sec-08:L10`, Arabic p. 46 / PDF p. 49).
- **Proposed Disposition:** **`ACCEPT`**
- **Rationale & Independent Evidence:** Co-located with `DR01-20`. Verified in `v1.0.0:src/ontouml_directkg/relations.py:L19–22, L536–551` and `DK-REL-01`: `sec-08:L10` omits `«termination»` (one of the 7 unaxiomatized stereotypes) and `«participational»` (RD-17 gated `owl:AsymmetricProperty` + warning), and states all listed stereotypes map to `owl:ObjectProperty` without noting that the 7 unaxiomatized stereotypes may also map to `owl:DatatypeProperty` when targeting a registered primitive. Must be corrected cleanly together with `DR01-20`.
- **Uncertainty / Limits:** None.
- **Affected Sections / Files:** `sec-08-limitations-validity.tex` (`L10`).
- **Recommended Responsible Role:** Technical Writer (then Reviewer).
- **Dependencies / Scope-Expansion Flag:** **Bundle directly with `DR01-20`.**

#### `INT-03` *(mapped from `INT-CAND-3`)* — Early `"D05"` Mentions & Unexplained `RD-*` Prefix
- **Location:** `sec-00-abstract.tex:L2`, `sec-01-introduction.tex:L32` (`D05` first introduced in `sec-07:L118`); 26 `RD-*` occurrences across `sec-03`, `sec-04`, `sec-08`.
- **Proposed Disposition:** **`ACCEPT-OPTIONAL`**
- **Rationale & Independent Evidence:** Confirmed `D05` appears in Abstract and §1 before `"Issue #36 (methodology D05)"` in §7.3 (`sec-07:L118`), and `RD-*` design-decision IDs (originating in spec `[4]`) lack a brief one-line glossary note. Minor readability polish, not a material error.
- **Uncertainty / Limits:** Check Abstract word budget if editing `sec-00`.
- **Affected Sections / Files:** `sec-00-abstract.tex` (`L2`), `sec-01-introduction.tex` (`L32`), optional footnote/note at first `RD-*` mention.
- **Recommended Responsible Role:** Technical Writer (if owner authorizes optional polish).
- **Dependencies / Scope-Expansion Flag:** None.

#### `INT-04` *(mapped from `INT-CAND-4`)* — Undefined Governance Terms in §7.4 Issue #57 Note
- **Location:** §7.4 (`sec-07:L253`, Arabic p. 45 / PDF p. 48).
- **Proposed Disposition:** **`ACCEPT-OPTIONAL`**
- **Rationale & Independent Evidence:** Confirmed phrasing *"the Project Owner accepted the owner-forwarded independent Documentation Reviewer `OK`"* is grounded in Issue #57 comment `7816319716` but uses repository-workflow role labels without briefly framing them for external readers (adjacent to `DR01-23`).
- **Uncertainty / Limits:** Preserve the owner-forwarded verification boundary explicitly if reworded.
- **Affected Sections / Files:** `sec-07-evaluation-examples.tex` (`L253`).
- **Recommended Responsible Role:** Technical Writer (if owner authorizes optional polish).
- **Dependencies / Scope-Expansion Flag:** None.

#### `INT-05` *(new Reviewer visual finding)* — Justified Inter-Word Stretching in Table 14 Column 3
- **Location:** §4.6.1 Table 14 (`sec-04:L306`, Arabic p. 23 / PDF p. 26).
- **Proposed Disposition:** **`ACCEPT-OPTIONAL`**
- **Rationale & Independent Evidence:** Visually observed on rendered `p26-26.png` (`Conclusion   of   memberOf   ◦`). Root cause: `tabularx` column spec `llX` uses full justification on a narrow column with non-breakable `\code{}` tokens. Switching to `>{\raggedright\arraybackslash}X` resolves the spacing cleanly.
- **Uncertainty / Limits:** Minor cosmetic polish; not a material defect.
- **Affected Sections / Files:** `sec-04-transformation-mapping.tex` (`L306`).
- **Recommended Responsible Role:** LaTeX Editor (if owner authorizes optional polish).
- **Dependencies / Scope-Expansion Flag:** Can be bundled with `DR01-14` layout pass.

#### `INT-06` *(new Reviewer visual finding)* — Slight Right-Margin Protrusion on `oliveira2022rose` Bullet
- **Location:** Appendix A.3 (`app-a:L140`, Arabic p. 53 / PDF p. 56).
- **Proposed Disposition:** **`ACCEPT-OPTIONAL`**
- **Rationale & Independent Evidence:** Visually observed on rendered `p56-56.png`: the monospace token `oliveira2022rose` at the end of line 1 slightly overhangs the right text margin. Adding `\allowbreak` or minor rephrasing fixes it cleanly.
- **Uncertainty / Limits:** Minor cosmetic polish; no text truncated or illegible.
- **Affected Sections / Files:** `app-a-provenance-licenses.tex` (`L140`).
- **Recommended Responsible Role:** LaTeX Editor (if owner authorizes optional polish).
- **Dependencies / Scope-Expansion Flag:** Can be bundled with `DR01-24` layout pass.

---

## 5. Recommended Routing & Dependency Order (For Architect Consolidation)

1. **Owner Decisions First (Phase 6.3):** Approve/adjust proposed dispositions for `DR01-01`–`DR01-24` and `INT-01`–`INT-06`; explicitly confirm whether `report-v2` stays strictly **no new experiments** (deferring `DR01-01`/`02`/`06`, handling `DR01-21` via disclosure only) or authorizes any bounded targeted `OWL2DLProfile` runs for `embedded`/`embed`.
2. **Optional Evidence Hygiene (Parallel / Pre-Writing if authorized):** Research and Evidence Analyst updates `ev-r4` for `INT-01` (and runs targeted `OWL2DLProfile` checks *only* if authorized under `DR01-21`, or verifies `PMC8442656` metadata *only* if a standalone BibTeX entry is requested).
3. **Substantive & Editorial Text Fixes (Technical Writer):** Batch accepted text items cleanly by section file:
   - `sec-01`: `DR01-08` (+ optional `INT-03`)
   - `sec-02`: `DR01-07`, `DR01-09`
   - `sec-04`: `DR01-10`, `DR01-11` (+ optional `DR01-12`), `DR01-13`, `DR01-15`
   - `sec-05`: `DR01-13`
   - `sec-06`: `DR01-16`, `DR01-17`
   - `sec-07`: `DR01-21`, `DR01-23` (`L141`, `L238`) (+ optional `INT-04`)
   - `sec-08`: `DR01-20` + `INT-02` *(combined)*, `DR01-21`, `DR01-22`, `DR01-23` (`L25`, `L30`), brief pointers for `DR01-07`/`DR01-11`
   - `app-a`: `DR01-23` (`L134`, `L148`)
   - `app-b`: `DR01-19`
4. **LaTeX Typography & Float Pass (LaTeX Editor — after text edits settle):** `DR01-14` (Listings 3, 4, 5), `DR01-18` (Table 24), `DR01-24` (Tables 36 & 37), plus optional `INT-05` (Table 14) and `INT-06` (`app-a:L140`).
5. **Independent Re-Review (Phase 6.4):** All modified sections and the integrated `report-v2` PDF/source require independent Report Reviewer verification before owner approval.

---

## 6. Cleanliness & Handoff

- **Repository cleanliness verified:** `git status --short` returned **empty** inside `/home/antigravity/pedropaulofb/ontouml-directkg`. No project or report file was created, modified, deleted, staged, or committed.
- **Temporary renders:** `/tmp/directkg-v2-assessment/p{21,22,24,25,26,30,31,35,55,56}-*.png` (outside repo).
- **Next Recipients:** Report Architect (`report-architect-v2`) for consolidation into the Phase 6.3 disposition register and revision plan proposal, and Project Owner for authorization decisions.
