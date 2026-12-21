# Phase 6.2a Pre-Approval Evidentiary Investigation — `report-v2` (`DR01-01`–`DR01-24`)

| Field | Record |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-R2-P6.2-ANALYST` |
| **Workflow Phase** | Phase 6.2a — Pre-approval factual and evidentiary validation of registered external review findings |
| **Role** | Research and Evidence Analyst (`research-and-evidence-analyst-v2`) |
| **Date** | 2026-12-21 |
| **Repository / Branch** | `https://github.com/pedropaulofb/ontouml-directkg` / `technical-report/v1.0.0-report-v2` (HEAD `0404b4333de2347a0036b1b2fe74d64fc66c8db`) |
| **Software Baseline** | Tag `v1.0.0` → **`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`** (separate vocabulary baseline: DKGM `0.1.5`, CC BY 4.0; embedded-core ref. `0.1.1`) |
| **Predecessor Manuscript** | `report-v1`, commit `94b46fa36038fe012a814a63f3207f8464d7c91e`, `documentation/technical-report/releases/v1.0.0/final/` (`ontouml-directkg-v1.0.0-technical-report.pdf`, `63` physical PDF pp. = `3` frontmatter + `60` Arabic pp., `993,664` B, SHA-256 `05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae`) |
| **Prior Evidence Packet** | `ev-r3`, commit `e9dd580d5005dbeb37b03ffbf0375063e94e954b` (`documentation/technical-report/releases/v1.0.0/evidence/`, zero diff vs. HEAD) |
| **External Review Input** | `report-v1-deepreview-01` (`documentation/technical-report/releases/v1.0.0/external-reviews/report-v1/deepreview-01/{METADATA.md,feedback.pdf,feedback.txt}`) |
| **Intake Reference** | `documentation/technical-report/releases/v1.0.0/versions/report-v2/feedback/intake-and-validation-handoff.md` (commit `0404b4333de2347a0036b1b2fe74d64fc66c8db`) |
| **Execution Constraints** | Read-only relative to `report-v1`, `external-reviews/`, `README.md`, `prompts/`, and all project source/docs/vocab/tests/examples. **No new experiments, OWL API runs, or reasoner runs executed. No accept/reject dispositions issued.** |
| **Disposition** | **`READY FOR ASSESSMENT`** *(Next recipients: Independent Report Reviewer `report-reviewer-v2`, Report Architect `report-architect-v2`, and Project Owner)* |

> **Pagination convention used throughout:** `report-v1` has 1 unnumbered cover page (PDF p. 1), 2 Roman-numbered frontmatter pages (`i`–`ii`, PDF pp. 2–3), and 60 Arabic-numbered pages (Arabic p. $p$ = physical PDF p. $p+3$). Both are given as `Arabic p. X (PDF p. Y)`. Note that DeepReview's section headers (`Pages: 1-16`, `16-34, 57-58`, `34-40, 57-59`, `40-57`) use **physical PDF pages**, whereas its inline finding citations (e.g., `p. 7`, `p. 17`, `p. 25`, `p. 46`, `pp. 52–53`, `pp. 54–55`) use **printed Arabic pages**.

> **Baseline-pinning verification:** `git diff --stat v1.0.0..HEAD` confirms **zero diffs** in `src/`, `vocabulary/`, and `documentation/architecture/` (and only `documentation-structure.md` changed in `documentation/specification/`), while `tests/`, `examples/`, `documentation/site/`, and `README.md` differ post-release (PR #70/#72/#74/#83). All authoritative project file inspections below used **`git show v1.0.0:<path>`** unless explicitly marked as post-release PR #72 verification artifacts (`documentation/verification/v1.0.0-example-revalidation/`).

---

## 1. Independent Verification: `feedback.pdf` vs. `feedback.txt`

| Check | Observed Result | Comparison to Intake Handoff (`0404b43`) |
| --- | --- | --- |
| **PDF metadata (`pdfinfo`)** | `8` pages, A4 (`594.96 × 841.92 pts`), `495,056` B, PDF `1.4`, unencrypted, tagged (`yes`), Creator Chrome `159` / Producer `Skia/PDF m159`, `CreationDate`/`ModDate: Mon Dec 21 09:23:04 2026 UTC`. | Exact match. |
| **Normalized text comparison** | After stripping CRLF, Markdown syntax (`#`, `*`, `` ` ``, horizontal rules), and collapsing whitespace, `difflib.SequenceMatcher` yielded ratio **`0.992886`** (`TXT = 24,110` chars vs. `PDF = 24,244` chars; slight difference from intake's `0.992937` solely due to punctuation-whitespace regex). | Substantively identical. |
| **Substantive diffs** | Word-level diff excluding pure spacing/hyphenation artifacts yields **only 2 items**: (1) PDF p. 1 export banner `ontouml-directkg-v1.0.0-technical-report.pdf Deep Review Report · Dec 21, 2026`; (2) heading label `Potential Issues And Suggestions` (TXT L19) vs. `DETAILED FEEDBACK` (PDF p. 3). | Exact match — **100% substantive agreement** (`Reference Paper:` = `3`/`3`; `–-` = `1`/`1`/`1` in TXT/PDF/raw; `--dkgm-vocabulary` intact in raw stream). |
| **Nuance on wrapped hyphens (`pdftotext -raw`)** | Intake handoff §3.4 item 4 states every hyphen is preserved in the PDF stream. Verified: **`pdftotext -raw` retains the literal `-` glyph followed by `\n` at line wraps** (e.g., `'pre-\nrelease'`, `'subclass-\ninherited'`, `'DK-HO-\n03'`, `'non-\nbreaking'`, `'Cross-\nreferencing'`, `'line-\ncount'`, `'ontouml-\njs'`, `'property-\nchain/simplici'`). That is why a naive substring search without removing `-\n` returns `False` for those terms in `raw` output even though the hyphen character is indeed present in the PDF stream. | Minor clarification confirmed; **no content discrepancy**. |
| **Unverified external input bytes** | As recorded in `deepreview-01/METADATA.md:L12`, no Google DeepReview submission receipt, job ID, or cryptographic input hash exists. Byte identity of the uploaded PDF is **not independently cryptographically verified** (boundary preserved). | Exact match. |

---

## 2. Claim-to-Evidence Summary Table (`DR01-01`–`DR01-24`)

*Note: No accept/reject dispositions are issued here. The "Factual Finding Status" column strictly states what the pinned primary sources show.*

| ID | Primary Target in `report-v1` (Arabic / PDF p.) | Factual Finding Status (Pre-Approval Evidence Only) | Core Evidence Kind |
| --- | --- | --- | --- |
| `DR01-01` | §7.4, Table 33 p. 49 (52), §9 p. 50 (53) | **Confirmed boundary; already disclosed in `report-v1`.** Zero reasoner tests in `v1.0.0` pytest/CI (one historical pre-impl HermiT probe in `tests/coverage.md:L16404`). | Tests/CI + `report-v1` + `plan-r2` |
| `DR01-02` | §7.3 p. 44 (47), Table 33 p. 49 (52), §9 p. 50 (53) | **Confirmed empirical gap; already disclosed in `report-v1`.** All 4 mereological stereotypes and material chain modes have unit tests in `test_relations.py`, while `S13`–`S15` and `X01`–`X06` are in the 50/131 unavailable D05 cases. | Tests + `evaluation-and-licenses.md` + `report-v1` |
| `DR01-03` | §4.1 p. 14 (17), §5.4 p. 29 (32), §8.2 p. 47 (50) | **Confirmed `v1.0.0` design trade-off; already disclosed in `report-v1`.** `DK-GEN-04` and `dkgm.py` emit unversioned `U`; `0.1.4`→`0.1.5` (`32`→`0`) verified in `profile-results.json`. | Spec + Code + PR #72 JSON + `report-v1` |
| `DR01-04` | §7 p. 40 (43), §8.2 p. 47 (50), Table 33 p. 49 (52) | **Confirmed verification boundary; already disclosed in `report-v1`.** Reused archived logs/CSVs/JSONs; no live HTTP probing or independent rerun (`D-04`). | `ev-r3` + `report-v1` |
| `DR01-05` | §7.3 p. 41 (44), Table 33 p. 49 (52) | **Confirmed; already disclosed in `report-v1`.** Barcelos co-authored 3/4 Catalog models (ResiliOnt, Person Birth, Sex & Gender); Oliveira/Sales/Guizzardi co-authored both ResiliOnt and ROSE. | `examples/*/README.md` + `report-v1` |
| `DR01-06` | §2.3–2.4, §8 Table 33 p. 49 (52), §9 p. 50 (53), `references.bib` | **Benchmarks explicitly excluded by `plan-r2` (`D-04`).** DeepReview citation check: `Almeida et al. 2026` **matches** `lit:almeida2026gufo` (arXiv:2603.20948); `Fonseca et al. 2021` has **no standalone `.bib` entry** (mentioned only in `lit:ontouml-js` note); `Barcelos et al. 2013` in DeepReview **omits 5th author `Maxwell E. Monteiro`** (`lit:barcelos2013ontouml2owl` has all 5). | `plan-r2` + `references.bib` |
| `DR01-07` | §1 p. 1 (4), §2.1 p. 4 (7), §2.3–2.4, §3.4–3.5 | **Confirmed omission of explicit "atemporal/snapshot" framing.** Neither `report-v1` nor `transformation-specification.md` uses `atemporal`/`snapshot` or states non-enforcement of rigidity/anti-rigidity/dynamic classification; §1 mentions "how entities change over time" and §2.1 introduces rigid vs. anti-rigid sortals. Spec `L1424`, `L1740` and `documentation/site/` do mention non-enforcement of temporal/modal semantics for specific stereotypes (`begin`/`end`, `creation`, `mediation`/`characterization`/`externalDependence`, `bringsAbout`/`triggers`). | `report-v1` + Spec + `documentation/site/` |
| `DR01-08` | §1.2 p. 2 (5), Cover (PDF p. 1), App. A.3 p. 54 (57) | **Confirmed circular pointer.** §1.2 points to "the front matter"; cover page points to "Appendix A.3". | `report-v1` `.tex` |
| `DR01-09` | §2.4 & Fig. 1 caption p. 7 (10), Table 9 p. 17 (20) | **Confirmed unqualified spec-layout reference.** Both body text and Fig. 1 caption say "below `DK-CLS-04`" without qualifying "in specification [4]", echoing spec `L747`. | `report-v1` `.tex` + Spec |
| `DR01-10` | §4.7 Table 17 p. 25 (28); cf. §7.3 p. 43 (46), §8.1 p. 46 (49) | **Confirmed clarity/omission gap in Table 17 summary (not in spec/code).** Spec `DK-INS-01` explicitly says the declaration itself produces no RDF/OWL statement (`"may produce no"`), and `relations.py:L102–105` **unconditionally discards** `«instantiation»` without emitting `rdf:type`. Table 17 omits the crucial fact that no `rdf:type` triple is emitted from explicit `«instantiation»` associations in `v1.0.0`. | Spec + Code + `report-v1` |
| `DR01-11` | §4.2 Table 9 & prose pp. 17–18 (20–21) | **Confirmed in spec & implementation (no direct-subclass exemption).** `DK-CLS-03` (`L739–747`) includes `type` in `_ULTIMATE` (same-stereotype pairs included). `classifiers.py:L191–200` emits `owl:disjointWith` for **all** pairs in `combinations(...)` **without inspecting `rdfs:subClassOf` or `Generalization`**. Test `test_classes.py:L124–150` uses a flat hierarchy only. Under OWL 2 Direct Semantics, both stated multi-level patterns trigger unsatisfiability (`B ⊑ A` ∧ `B ⊥ A`) / inconsistency (`C : T1` ∧ `C : T2` ∧ `T1 ⊥ T2`). `report-v1` mirrors spec `L747` faithfully without flagging those consequences. | Spec + Code + Tests + `report-v1` |
| `DR01-12` | §4.2 Table 9 & prose pp. 17–18 (20–21) | **Confirmed accurate transcription of `DK-CLS-04`.** Spec `L756` and `classifiers.py:L19–20` place `type` in Group 4 alongside first-order endurant stereotypes. | Spec + Code + `report-v1` |
| `DR01-13` | §4.6.1 Table 14 p. 23 (26), §5.1 Table 20 pp. 27–28 (30–31) | **Confirmed omission of explicit "Part → Whole" warning in §4.6.1 and §5.1.** DKGM `0.1.5` definitions/examples and mixed chain `(dkgm:memberOf dkgm:subCollectionOf) ⊑ dkgm:memberOf` strictly assume **Part → Whole**. Spec `DK-REL-19` (`L2379`, `L2387`) explicitly warns opposite orientation yields unintended generic assertions; `report-v1` notes unchecked primary direction (§3.5, §4.6.1) but omits the Part → Whole assumption & chain-failure consequence. | Spec + DKGM `0.1.5` + `report-v1` |
| `DR01-14` | Listings 3 (pp. 18–19 / PDF 21–22), 4 (pp. 21–23 / PDF 24–26), 5 (pp. 27–28 / PDF 30–31) | **Confirmed layout defect.** All 3 listings split code from captions across page breaks/floats in the compiled PDF. | `report-v1` `.tex` + PDF |
| `DR01-15` | §4.1 `DK-GEN-04` p. 14 (17) → Fig. 1 p. 7 (10) | **Confirmed imprecise cross-reference.** `DK-GEN-04` cites Fig. 1 (class-level `:Person` vs. `:Employment` disjointness) for mereology/gUFO independence; §5.2 (`sec-05:L55–59`) explicitly covers DKGM's independence from gUFO and draws the parallel to Fig. 1. | `report-v1` `.tex` |
| `DR01-16` | §6.4 Table 26 p. 35 (38) | **Confirmed unqualified external section refs.** Table 26 prints `§3.2` and `§3.4` without `spec ... [4]` (unlike Table 25's `spec §15 [4]`). In `report-v1`, `§3.4` is OWL 2 profile boundary; source-ID scope is `§3.5`. | Spec + `report-v1` `.tex` |
| `DR01-17` | §6.2 p. 33 (36), §6.5 p. 36 (39) | **Confirmed omission of exact in-memory contract details.** Verified in `conversion.py:L47–57, L308–316` & `delivery.py:L84–106`: (a) before `deliver()` in `sidecar` mode, `provenance` is the pre-delivery `record.graph` (omitting output-file entity, `dcterms:isFormatOf`, output digest); (b) in `embedded`/`none` or aborted runs, `provenance` is `None` and `to_provenance_turtle()` raises `ValueError("No separate provenance graph is available")`; (c) when aborted (`ontology is None`), `to_turtle()` raises `ValueError("An aborted conversion has no deliverable ontology")`. | Code + Tests + `report-v1` |
| `DR01-18` | §6 Table 24 p. 32 (35) | **Confirmed rendering defect.** `datatypes.py` (`DK-DAT-01--02/04--05`) and `enumerations.py` (`DK-CLS-10--11`) wrap `--` inside `\ruleid{}` (which runs `\tl_replace_all` inserting `\penalty180\scan_stop:` after every `-` inside `\texttt`). | `report-v1` `.tex` + `macros.tex` + PDF |
| `DR01-19` | App. B.2 pp. 54–55 (57–58) vs. Table 26 p. 35 (38) | **Confirmed omission.** Items 3 (`DUPLICATE_SOURCE_ID`), 6 (`INTERNAL_TRANSFORMATION_FAILURE`), and 8 (`SIDECAR_DELIVERY`) omit parenthetical rule refs present in Table 26 and spec `L3220, L3223, L3225`. | Spec + `report-v1` `.tex` |
| `DR01-20` | §8.1 bullet 1 p. 46 (49) vs. §2.4 Listing 2 & §4.6.1 Table 13 | **Confirmed direct contradiction in `report-v1` §8.1.** `«characterization»`, `«mediation»`, and `«externalDependence»` (plus `«participational»`) receive RD-17 gated `owl:AsymmetricProperty` / `owl:IrreflexiveProperty` / `owl:propertyDisjointWith` axioms in `relation_axioms.py:L14–68` — NOT merely "ordinary `owl:ObjectProperty` declarations". (All 11 non-mereological stereotypes *do* emit `WARNING:UNMAPPED_RELATION_STEREOTYPE`.) | Spec + Code + `report-v1` |
| `DR01-21` | §7.3–7.4 Tables 31–33 pp. 42, 44–45, 49 (45, 47–48, 52) | **Confirmed.** `0/11` PR #72 configs and `0/26` `OWL2DLProfile` checks exercise `--provenance embedded` or `--dkgm-vocabulary embed`. Historical pre-impl checks in `tests/coverage.md:L16330, L16370` tested those modes against `DKGM 0.1.4` only; pytest tests cover functional/provenance behavior, not `OWL2DLProfile`. Table 33 says only "arbitrary configurations were not tested". | PR #72 JSON + `tests/coverage.md` + `report-v1` |
| `DR01-22` | §8.1 bullet 2 p. 46 (49) | **Confirmed rule-ref mismatch.** `restrictedTo` omission is specified in `DK-CLS-01` (`L719–727`) and cross-referenced in `DK-HO-04` (`L997`), not in `DK-GEN-06` (`L383–410`) or `DK-GEN-07` (`L412–422`). | Spec + `report-v1` `.tex` |
| `DR01-23` | Multiple locations (Arabic pp. 41, 44, 47, 51, 54; PDF 44, 47, 50, 54, 57) | **Confirmed all 6 flagged labels plus additional workflow-term hits.** Regex sweep across all `final/*.tex` files inventoried in §3.23 below. | `report-v1` `.tex` |
| `DR01-24` | App. A Tables 36–37 pp. 52–53 (55–56) | **Confirmed rendering defect (`16` cells).** `6` cells in Table 36 (`Git Blob SHA` col) and `10` cells in Table 37 (`Ontology`/`Provenance` cols) render `–-` (U+2013 U+002D) because `---` is inside `>{\ttfamily\scriptsize}l` / `>{\ttfamily\tiny}l` under `lmodern` T1 encoding; Table 36 `Bytes` col uses roman `r` and renders `—` (U+2014). | `report-v1` `.tex` + `preamble.tex` + PDF |

---

## 3. Detailed Primary-Source Findings (`DR01-01` – `DR01-24`)

### 3.1 `DR01-01` — Reasoner-Based Consistency / Satisfiability Verification
- **Pinned `v1.0.0` repo check:** `git grep -i -l -E 'hermit|pellet|fact\+\+|openllet|owlapi|owl2dlprofile|\belk\b' v1.0.0 -- tests/ .github/ src/ vocabulary/ pyproject.toml` returned **only** `v1.0.0:tests/coverage.md`. Zero reasoner or OWL API dependencies exist in the automated test suite or CI.
- **Nuance in `tests/coverage.md`:** Historical **pre-implementation** verification notes (`v1.0.0:tests/coverage.md:L16404`) record an ad hoc probe using **HermiT `1.4.5.456`** for Issue #59 cardinality bounds (`0`, `1`, `2`) — explicitly marked *"pre-implementation evidence. Repeat the comparisons on the integrated candidate."* It is not part of `v1.0.0` pytest/CI.
- **`report-v1` disclosures:**
  - `sec-03-design-scope.tex:L54` (§3.4, Arabic p. 11 / PDF p. 14): *"A successful conversion outcome asserts neither profile conformance nor logical consistency, and runtime profile validation is outside the `v1.0.0` scope."*
  - `sec-07-evaluation-examples.tex:L262` (§7.4, Arabic p. 45 / PDF p. 48): checks cover *"OWL 2 DL syntax and global restrictions only"*.
  - `sec-08-limitations-validity.tex:L58` (Table 33, Arabic p. 49 / PDF p. 52): *"Logical consistency, entailment, satisfiability, and arbitrary configurations were not tested."*
  - `sec-09-conclusion.tex:L38` (Arabic p. 50 / PDF p. 53): lists *"consistency, entailment, and runtime evaluations beyond `OWL2DLProfile` syntax checks"* as future work.
- **Verification boundary:** No new reasoner run executed (pre-approval phase). Adding HermiT/Pellet experiments would be a scope expansion requiring owner approval.

### 3.2 `DR01-02` — 50/131 Unavailable D05 Cases, Mereological Bridges, and Material Chains
- **Verified D05 breakdown (`ev-r3` `evidence/evaluation-and-licenses.md:L104–163`):** `81` verified (`61.8%`), `0` failed, `0` not exercised within plan, `50` unavailable (`38.2%`): `23` `no_positive_witness_from_screen`, `3` `no_direct_source_prerequisite_in_screened_exports`, `24` `only_supported_on_unresolved_candidates`. Specifically confirmed absent from the 4 Catalog models:
  - `S13` (`memberOf`), `S14` (`subCollectionOf`), `S15` (`subQuantityOf`) — `only_supported_on_unresolved_candidates` (`L153–155`).
  - `X01` (relator-grounded chain), `X02` (mode-grounded chain), `X04` (same-class omission), `X05` (omit conflicting constraints), `X06` (preserve conflicting constraints) — `only_supported_on_unresolved_candidates` (`L157–161`).
  - `X03` (ambiguous grounding omission), `X07` (per-axiom simplicity gate) — `no_positive_witness_from_screen` (`L133–134`).
- **Existing `v1.0.0` unit tests:**
  - `v1.0.0:tests/transformation/test_relations.py:L2395–2400`: `test_mereology_uses_primary_direction_generic_bridge_and_primary_only_asserted_asymmetry` parametrizes over `['memberOf', 'subCollectionOf', 'subQuantityOf', 'componentOf']`, `reverse in [False, True]`, `inverse_mode in ['all', 'none']`, and `CHAIN_MODES`.
  - `v1.0.0:tests/transformation/test_relations.py:L1935–1941`: `test_material_chain_order_and_anonymous_backward_steps_follow_primary_directions` tests `GROUNDINGS`, all 8 orientation combinations, `CHAIN_MODES[1:]`, and `inverse_mode in ['all', 'none']`; `L2131` tests superproperty non-simplicity propagation (`test_chain_constraint_policy_propagates_only_through_actual_generated_hierarchy`).
- **`report-v1` disclosures:** Already stated explicitly in `sec-07-evaluation-examples.tex:L238–244` (§7.3, Arabic p. 44 / PDF p. 47), `sec-08-limitations-validity.tex:L54` (Table 33, Arabic p. 49 / PDF p. 52), and `sec-09-conclusion.tex:L37` (Arabic p. 50 / PDF p. 53).

### 3.3 `DR01-03` — Mutable Default `owl:imports` (`DKGM 0.1.4` → `0.1.5`)
- **Normative spec (`v1.0.0:transformation-specification.md:L309, L336–338`, `DK-GEN-04`):** Default `import` mode *"MUST use the selected stable URI `U` [`https://w3id.org/directkg/vocab/dkgm`] as the object of its `owl:imports` statement... MUST NOT be pinned to a vocabulary release"*. The non-normative rationale (`L338`) explicitly notes resolved axioms may change over time.
- **Implementation (`v1.0.0:src/ontouml_directkg/dkgm.py:L9, L23–25`):** `DKGM_ONTOLOGY = URIRef("https://w3id.org/directkg/vocab/dkgm")`; `if mode == "import": graph.add((ontology, OWL.imports, DKGM_ONTOLOGY))`.
- **Empirical evidence (`documentation/verification/v1.0.0-example-revalidation/profile-results.json`):** `DKGM 0.1.4` asserted = `32` `root|UseOfUndeclaredAnnotationProperty` findings; all 6 import-enabled examples × `0.1.4` = `32` `import|UseOfUndeclaredAnnotationProperty` findings; `DKGM 0.1.5` asserted & all 6 examples × `0.1.5` = `0` findings. (`dkgm-vocabulary-v0.1.5.ttl:L11–37` adds 14 `owl:AnnotationProperty` declarations.)
- **`report-v1` disclosures:** Already documented in `sec-05-dkgm-vocabulary.tex:L128` (Table 22, Arabic p. 29 / PDF p. 32), `sec-07-evaluation-examples.tex:L285` (§7.4, Arabic p. 45 / PDF p. 48), `sec-08-limitations-validity.tex:L22` (§8.2, Arabic p. 47 / PDF p. 50), and `sec-09-conclusion.tex:L33` (Arabic p. 50 / PDF p. 53).

### 3.4 `DR01-04` — Archived Logs / No Independent Re-Execution or Live HTTP Probing
- **Verified scope:** `report-v1` reused archived CI logs, PR #72 JSON/CSV files, and owner-forwarded Issue #57 review acceptance without independent re-execution (`plan-r2` `D-04`; `ev-r3` `evidence/evidence-packet.md:L68–70`) and without live HTTP probing of `w3id.org` or Zenodo DOIs.
- **Note on PR #72 `profile-results.json`:** That *archived post-release artifact* itself recorded `resolved_version: https://w3id.org/directkg/vocab/dkgm/0.1.5` and HTTP content negotiation on `2026-12-17`, whereas the *report preparation phase* did not re-probe HTTP endpoints live.
- **`report-v1` disclosures:** `sec-01-introduction.tex:L15` fn. 1, `sec-05-dkgm-vocabulary.tex:L137`, `sec-06-architecture-interfaces.tex:L204`, `sec-08-limitations-validity.tex:L25` (§8.2, Arabic p. 47 / PDF p. 50), and `sec-08-limitations-validity.tex:L60` (Table 33, Arabic p. 49 / PDF p. 52).

### 3.5 `DR01-05` — Author-Overlap Selection Bias
- **Verified authorship (`ev-r3` `evidence/evaluation-and-licenses.md:L43–50`; `references.bib:L93–141`):**
  1. `barcelos2024resiliont`: **Barcelos** (1st author), Calhau, Oliveira, Sales, Gailly, Poels, Guizzardi.
  2. `barcelos2026person-birth`: **Barcelos** (1st contributor), van Ulzen, Groeneveld, Konrad, Khalid, Zhang, Trompert, Vos.
  3. `barcelos2026sex-and-gender`: **Barcelos** (1st contributor), same 8 Health-RI contributors.
  4. `oliveira2022rose`: Oliveira, Sales, Baratella, Fumagalli, Guizzardi (**not** Barcelos; shares 3 co-authors—Oliveira, Sales, Guizzardi—with ResiliOnt).
- **`report-v1` disclosures:** Explicitly disclosed in `sec-07-evaluation-examples.tex:L137` (pointer) and `sec-08-limitations-validity.tex:L53, L56` (Table 33, Arabic p. 49 / PDF p. 52).

### 3.6 `DR01-06` — Head-to-Head Comparisons & Verification of 3 Papers Cited by DeepReview
- **Scope (`plan-r2` `report-plan.md:L42, L98`):** New head-to-head empirical benchmarks against `gUFO`, OntoUML JSON to Graph/`ontouml-js`, or OntoUML-to-OWL/SWRL are **explicitly excluded** per owner decision `D-04`. `report-v1` states this in `sec-01-introduction.tex:L35`, `sec-02-background-related-work.tex:L3, L43`, `sec-08-limitations-validity.tex:L59` (Table 33), and `sec-09-conclusion.tex:L38` (future work).
- **Verification of the 3 papers cited inline by DeepReview (`feedback.txt:L16`) against `report-v1/final/references.bib`:**
  1. *`gUFO: A Gentle Foundational Ontology for Semantic Web Knowledge Graphs` (Almeida, Guizzardi, Sales, Fonseca, **2026**):* **Matches `lit:almeida2026gufo` (`references.bib:L312–319`)** — `@online`, `eprint = {2603.20948}`, `archivePrefix = {arXiv}`, `year = {2026}`, `url = {https://arxiv.org/abs/2603.20948}`, exact same 4 authors. (The earlier 2019 ontology doc is cited separately as `lit:gufo`, `L304–310`, with Falbo as 4th author.) *Boundary:* arXiv metadata was not re-queried online during this read-only check.
  2. *`Ontology-Driven Conceptual Modeling as a Service` (Fonseca, Sales, Viola, da Fonseca, Guizzardi, Almeida, **2021**):* **No standalone BibTeX entry exists in `references.bib`.** Referenced only informally in `lit:ontouml-js` `note` (`L324`): *"The related `ontouml2gufo` service is noted in Fonseca et al. (PMC8442656)."* *Boundary:* PMC8442656 bibliographic fields (title, exact author list, venue, year, DOI) were **not** verified online in this read-only check.
  3. *`An Automated Transformation from OntoUML to OWL and SWRL` (Barcelos, dos Santos, Brasileiro, Garcia, **2013**):* **Discrepancy in DeepReview's author list.** `lit:barcelos2013ontouml2owl` (`references.bib:L291–302`, CEUR-WS Vol. 1041, ONTOBRAS 2013, pp. 130–141) records **5 authors**: `Barcelos, Pedro Paulo F.`, `dos Santos, Victor Amorim`, `Silva, Freddy Brasileiro`, **`Monteiro, Maxwell E.` (omitted by DeepReview)**, and `Garcia, Anilton Salles`.

### 3.7 `DR01-07` — Atemporal / Modal-Semantics Boundary
- **`report-v1` text check:**
  - `sec-01-introduction.tex:L3` (Arabic p. 1 / PDF p. 4): *"Conceptual modeling languages grounded in foundational ontologies enable domain experts and ontology engineers to capture subtle distinctions about what exists in a domain, **how entities change over time**, and how relationships depend on one another."* (General motivation for ontology-driven conceptual modeling languages, not claiming DirectKG enforces temporal change.)
  - `sec-02-background-related-work.tex:L7` (Arabic p. 4 / PDF p. 7): introduces *"rigid substantial sortals (`«kind»`, `«collective»`, `«quantity»`)"* and *"anti-rigid specializations ... contingent relational (`«role»`) or intrinsic (`«phase»`) classification conditions"*.
  - `sec-02-background-related-work.tex` (§§2.3–2.4), `sec-03-design-scope.tex` (§§3.4–3.5), and `sec-08-limitations-validity.tex`: **zero** occurrence of `atemporal`, `snapshot`, `modal`, `anti-rigid`, `rigidity`, `4D`, `fluent`, or `time-index`.
- **Pinned `v1.0.0` spec & docs check:**
  - `transformation-specification.md` also has **zero** global `atemporal`/`snapshot`/`rigidity`/`anti-rigid` statement in §§2–3. However, it **does** state non-enforcement of temporal/modal semantics locally for specific stereotypes: `DK-PROP-06` `L1424` (*"preserve boundary-stereotype declarations [`begin`/`end`] without enforcing temporal semantics"*), `DK-REL-01` `L1692` (`creation`/`termination`/`participation`: *"does not establish a complete temporal lifecycle theory"*), and `DK-REL-01` `L1740` (`mediation`/`characterization`/`externalDependence`: *"without representing the complete modal/existential-dependence semantics"*).
  - `v1.0.0:documentation/site/` matches (`concepts/semantics.md:L81`, `mapping/property-features.md:L75`, `mapping/relations.md:L150, L164, L194, L198, L214`, `reference/diagnostics.md:L200`).
- **Factual summary:** DirectKG `v1.0.0` indeed emits no temporal indices, 4D fluents, trope reification, or modal axioms enforcing rigidity/anti-rigidity or dynamic role/phase migration over time, and neither `report-v1` §§2.3–2.4/§3 nor §8.1 states that overarching boundary explicitly.

### 3.8 `DR01-08` — Circular AI-Assistance Disclosure Pointer
- **`sec-01-introduction.tex:L21` (Arabic p. 2 / PDF p. 5):** *"A complete disclosure statement appears in the front matter."*
- **`main.tex:L70` (Cover/title page, unnumbered PDF p. 1):** *"**AI-Assistance Disclosure.** ... full disclosure appears in `\cref{app:subsec-ai-disclosure}`."*
- **`app-a-provenance-licenses.tex:L146–152` (Appendix A.3, Arabic p. 54 / PDF p. 57):** Contains the full two-item disclosure statement.
- **Confirmed:** Direct circularity (`§1.2` → cover → `Appendix A.3`).

### 3.9 `DR01-09` — Ambiguous Layout Phrase "below `DK-CLS-04`"
- **`sec-02-background-related-work.tex:L74` (Arabic p. 7 / PDF p. 10):** *"under the shared serialization rule immediately below `\ruleid{DK-CLS-04}` that governs both rules."*
- **`sec-02-background-related-work.tex:L79` (Fig. 1 caption, Arabic p. 7 / PDF p. 10):** *"serialized pairwise under the shared rule below `\ruleid{DK-CLS-04}` governing both `\ruleid{DK-CLS-03}` and `\ruleid{DK-CLS-04}`"*.
- **External spec (`v1.0.0:transformation-specification.md:L747, L760`):** `DK-CLS-03` (`L747`) says *"Serialization MUST follow the shared pairwise rule below DK-CLS-04 (ODI-DISJOINT)."*; that shared rule sits at `L760–766` immediately below `DK-CLS-04` (`L749–758`).
- **`report-v1` Table 9 (`sec-04-transformation-mapping.tex:L114–115`, Arabic p. 17 / PDF p. 20):** Summarizes `DK-CLS-03` and `DK-CLS-04` with no separate shared rule block immediately below `DK-CLS-04` (the pairwise rule is integrated into prose at `L128`). Thus the phrases in §2.4 refer to **spec `[4]`'s layout**, not Table 9's.

### 3.10 `DR01-10` — `DK-INS-01–03` (`«instantiation»` Associations) — **CRITICAL**
- **Verbatim normative spec (`v1.0.0:transformation-specification.md:L2635–2669`):**
  - `DK-INS-01` (`L2637–2645`):
    > "`rdf:type` is the canonical representation of actual instantiation facts.
    > An explicit `«instantiation»` association MUST NOT become an ordinary `owl:ObjectProperty`, and DirectKG MUST NOT mint a property IRI for it. Because the current conceptual-model input does not provide concrete instantiation links merely by declaring the association, the declaration itself MAY produce no RDF/OWL statement.
    > If concrete instantiation links are supported in the future, each link MUST be represented directly as: `:Instance rdf:type :Classifier .`"
  - `DK-INS-02` (`L2649–2657`): lists discarded association-level data (name, role names, identifier/IRI, multiplicities, other characteristics) and mandates one consolidated warning without reproducing discarded values; `L2665` states malformed `properties` still triggers `DK-DIAG-03` `ERROR`.
  - `DK-INS-03` (`L2669`): *"An `«instantiation»` association is not compared or reconciled with categorizer-derived classifications."*
- **Actual `v1.0.0` implementation (`v1.0.0:src/ontouml_directkg/relations.py:L102–105` & `L80–83`):**
  ```python
  if data.get("stereotype") == "instantiation":
      _discard_instantiation(element, diagnostics, policy)
      omitted.add(identifier)
      continue
  ```
  Line 82 diagnostic effect: `"No association or property resource, annotations, or instantiation fact is generated."` **No `rdf:type` triple is ever emitted** from an explicit `«instantiation»` association; `rdf:type` emission occurs solely from categorizer rules `DK-HO-02–03` (`generalizations.py`).
- **Comparison against `report-v1`:**
  - `sec-04-transformation-mapping.tex:L378–379` (Table 17, Arabic p. 25 / PDF p. 28):
    - `DK-INS-01`: *"Establish `rdf:type` as the canonical target for concrete instantiation links; never convert an `«instantiation»` association into an `owl:ObjectProperty` or mint a property IRI for it."* → **Omits** the decisive clause from spec `L2639` (that `«instantiation»` declarations carry no concrete links and emit **no** `rdf:type` triples in `v1.0.0`!).
    - `DK-INS-02`: *"Deliberately discard association-level name, role names, identifier/IRI, multiplicities, and other characteristics..."* → Read together with `DK-INS-01`, implies only metadata is discarded rather than the entire association.
  - `sec-07-evaluation-examples.tex:L195` (Arabic p. 43 / PDF p. 46): reports the ablation on `MwLMwjmGAqAEHDlg` vs. categorizer `KNiBg.mGAqAEHA.y` confirming explicit `«instantiation»` emits no `rdf:type`.
  - `sec-08-limitations-validity.tex:L13` (Arabic p. 46 / PDF p. 49): *"Explicit `«instantiation»` associations are discarded with warnings and never reconciled against categorizer-generated `rdf:type` assertions (`DK-INS-01–03`)."*
- **Note:** Spec `L2639` uses `"MAY produce no RDF/OWL statement"`, while `relations.py:L102–105` *always* omits it with zero triples. Both the spec and implementation agree that no concrete instantiation facts are produced in `v1.0.0`, and **Table 17 omits that key boundary**.

### 3.11 `DR01-11` — `DK-CLS-03` Pairwise Disjointness Including `«type»` — **CRITICAL**
- **Verbatim normative spec (`v1.0.0:transformation-specification.md:L739–747`, `L760–762`):**
  > "The ultimate-sortal set is: `collective, kind, mode, quality, quantity, relator, type`
  > Any two distinct generated OWL classes directly carrying any stereotype in this set MUST be disjoint, including two classes carrying the same ultimate-sortal stereotype. Redundant subclass-inherited disjointness assertions need not be emitted. Serialization MUST follow the shared pairwise rule below DK-CLS-04 (ODI-DISJOINT)."
  - **No exemption** is stated anywhere in `DK-CLS-03` or `DK-CLS-04` for directly subclass-related pairs or for `«type»` classes.
- **Actual `v1.0.0` implementation (`v1.0.0:src/ontouml_directkg/classifiers.py:L16, L191–200`):**
  ```python
  _ULTIMATE = frozenset({"collective", "kind", "mode", "quality", "quantity", "relator", "type"})
  def emit_stereotype_disjointness(graph: Graph, classes: tuple[SourceElement, ...],
                                   resources: dict[str, URIRef]) -> None:
      """Assert exactly the direct stereotype pairs, using one orientation each."""
      for left, right in combinations(sorted(classes, key=lambda element: element.data["id"]), 2):
          a, b = left.data.get("stereotype"), right.data.get("stereotype")
          ga = next((n for n, group in enumerate(_GROUPS) if a in group), None)
          gb = next((n for n, group in enumerate(_GROUPS) if b in group), None)
          if (a in _ULTIMATE and b in _ULTIMATE) or (ga is not None and gb is not None and ga != gb):
              graph.add((resources[left.data["id"]], OWL.disjointWith, resources[right.data["id"]]))
  ```
  - Note: `emit_stereotype_disjointness` does **not** accept `index` or inspect `Generalization` elements or `rdfs:subClassOf` triples. Directly subclass-related pairs (including two `«type»` classes where `B ⊑ A`) **are emitted** with `owl:disjointWith`.
  - Also verified in `v1.0.0:src/ontouml_directkg/generalizations.py` — no disjointness suppression exists there.
- **Existing tests:** `v1.0.0:tests/transformation/test_classes.py:L124–150` (`test_domain_classes_and_exact_stereotype_disjointness`) asserts exact pairwise emission on fixture `classes/disjointness/input.json`, which includes `cType` and `cSecondType` — docstring explicitly notes: *"No hierarchy exists here, so the permission to omit redundant inherited pairs cannot hide a missing pair."* No test verifies `«type»` subclassing or overlapping `«type»` categorizers under a reasoner.
- **OWL 2 Direct Semantics entailment analysis (logical deduction, not an executed reasoner run):**
  1. Higher-order specialization (`B`, `A` both `«type»`, `B rdfs:subClassOf A` via `DK-CLS-02`, plus `B owl:disjointWith A` via `DK-CLS-03`): entails `B rdfs:subClassOf owl:Nothing` (class `B` is unsatisfiable).
  2. Overlapping higher-order categorizers (`T1`, `T2` both `«type»`, `C rdf:type T1` and `C rdf:type T2` via `DK-HO-02`/`03`, plus `T1 owl:disjointWith T2` via `DK-CLS-03`): entails `C` belongs to disjoint classes → ontology is logically inconsistent under OWL 2 Direct Semantics.
- **Comparison against `report-v1`:** `sec-04-transformation-mapping.tex:L114, L128, L135` (Arabic pp. 17–18 / PDF pp. 20–21) accurately reproduces `DK-CLS-03` and `"Redundant subclass-inherited disjointness assertions need not be emitted."` It does **not** state that directly subclass-related `«type»` pairs are emitted (no exemption) or discuss the resulting OWL 2 unsatisfiability/inconsistency risk. *(Note: changing `type` membership in `DK-CLS-03` would alter `v1.0.0` normative semantics and is outside `report-v2` scope; only report clarification applies to `v1.0.0`.)*

### 3.12 `DR01-12` — `DK-CLS-04` Group 4 Placement of `type`
- **Verbatim normative spec (`v1.0.0:transformation-specification.md:L751–758`):**
  > Group 4: `kind, collective, quantity, relator, mode, quality, subkind, role, phase, category, mixin, roleMixin, phaseMixin, historicalRole, historicalRoleMixin, type`
- **Implementation (`v1.0.0:src/ontouml_directkg/classifiers.py:L17–21`):** Exact match (`"type"` in `_GROUPS[3]`).
- **`report-v1` (`sec-04-transformation-mapping.tex:L133`, Arabic p. 18 / PDF p. 21):** Exact match.
- **Logical observation:** Grouping `type` in Group 4 makes `type` classes pairwise disjoint with Groups 1 (`abstract`, `datatype`, `enumeration`), 2 (`event`), and 3 (`situation`) — *not* with first-order endurant stereotypes in Group 4 (though `DK-CLS-03` independently makes `type` disjoint from the 6 first-order ultimate sortals `{collective, kind, mode, quality, quantity, relator}`).

### 3.13 `DR01-13` — `DK-REL-19` & DKGM Part → Whole Orientation
- **Verbatim normative spec (`v1.0.0:transformation-specification.md:L2379, L2387`):**
  - `L2379`: *"DirectKG MUST use the relation's already established primary direction... DirectKG MUST NOT reverse, normalize, repair, or otherwise reinterpret the source relation... The supported source representation and its primary direction are authoritative even when they do not express the author's intended mereological orientation."*
  - `L2387` (non-normative example): *"A model whose primary direction is opposite its intended mereological direction may consequently yield an unintended generic assertion; this mapping does not validate or fix that model."*
- **DKGM `0.1.5` (`v1.0.0:vocabulary/versioned/dkgm-vocabulary-v0.1.5.ttl:L44, L55–58, L66–68, L76–78`):**
  - `dkgm:componentOf`: *"Relates a functional complex to a functional complex of which it is a component."* (Part → Whole)
  - `dkgm:memberOf`: *"Relates a member to a collective of which it is a member."* + `owl:propertyChainAxiom ( dkgm:memberOf dkgm:subCollectionOf )` + example `ex:alice dkgm:memberOf ex:team` and `ex:team dkgm:subCollectionOf ex:organisation` → `ex:alice dkgm:memberOf ex:organisation`. (Part → Whole)
  - `dkgm:subQuantityOf`: *"Relates a quantity to a quantity of which it is a subquantity."* + `( dkgm:subQuantityOf dkgm:subQuantityOf )` (Part → Whole)
  - `dkgm:subCollectionOf`: *"Relates a collective to a collective of which it is a subcollection."* + `( dkgm:subCollectionOf dkgm:subCollectionOf )` (Part → Whole)
  - Note: Under Whole → Part orientation, `(part, whole)` edges run backwards relative to `(dkgm:memberOf dkgm:subCollectionOf)`, so the asymmetric mixed chain `(memberOf ∘ subCollectionOf) ⊑ memberOf` fails to entail `organisation → alice` (or even `alice → organisation`).
- **`report-v1` check:** `sec-03-design-scope.tex:L81` (§3.5, Arabic p. 12 / PDF p. 15) and `sec-04-transformation-mapping.tex:L299` (§4.6.1, Arabic p. 23 / PDF p. 26) state bridges never reverse or check primary direction; `sec-05-dkgm-vocabulary.tex:L18–27` (Table 20, Arabic p. 27 / PDF p. 30) quotes the Part → Whole definitions — **neither §4.6.1 nor §5.1 explicitly states the consequence** that Whole → Part source relations silently invert DKGM's Part → Whole semantics and prevent intended mixed-chain entailments.

### 3.14 `DR01-14` — Split Listings 3, 4, and 5 Across Page Breaks / Floats
Verified directly in `pdftotext -layout` extraction of `report-v1/final/ontouml-directkg-v1.0.0-technical-report.pdf`:
- **Listing 3** (`sec-04-transformation-mapping.tex:L169–176`, no `float=` option): code block at bottom of **Arabic p. 18 (PDF p. 21)**; caption `Listing 3:` orphaned at **Arabic p. 19 (PDF p. 22)** beneath Table 11 (§4.4).
- **Listing 4** (`sec-04-transformation-mapping.tex:L271–296`, no `float=` option): code begins at bottom of **Arabic p. 21 (PDF p. 24)**, interrupted by Table 13 (**Arabic p. 22 / PDF p. 25**) and Tables 14–15 (top of **Arabic p. 23 / PDF p. 26**), with caption `Listing 4:` mid **Arabic p. 23 (PDF p. 26)**.
- **Listing 5** (`sec-05-dkgm-vocabulary.tex:L33–44`, no `float=` option): code block at bottom of **Arabic p. 27 (PDF p. 30)**; caption `Listing 5:` orphaned at top of **Arabic p. 28 (PDF p. 31)**.

### 3.15 `DR01-15` — Imprecise Cross-Reference to Figure 1 Under `DK-GEN-04`
- **`sec-04-transformation-mapping.tex:L66` (Arabic p. 14 / PDF p. 17):** *"It deliberately leaves `dkgm:componentOf` without transitivity, declares no generic asymmetry, and maintains strict independence from gUFO (`\cref{fig:bg-directkg-gufo-disjointness}`)."*
- Figure 1 (`sec-02-background-related-work.tex:L79`, Arabic p. 7 / PDF p. 10) depicts class-level disjointness (`:Person` vs. `:Employment`), not DKGM or mereology.
- Section 5.2 (`sec-05-dkgm-vocabulary.tex:L55–59`, Arabic p. 28 / PDF p. 31) is titled *Independence from gUFO* and explicitly explains the parallel to Figure 1.

### 3.16 `DR01-16` — Unqualified External Section References in Table 26
- **`sec-06-architecture-interfaces.tex:L155–156` (Table 26, Arabic p. 35 / PDF p. 38):**
  - `UNPROCESSABLE_DOCUMENT`: `\S3.2, \ruleid{DK-DIAG-05}`
  - `DUPLICATE_SOURCE_ID`: `"within \S3.4 scope"` and `\S3.4, \ruleid{DK-DIAG-05}`
- Compare Table 25 caption (`sec-06:L120`), which explicitly qualifies **`spec \S15 [4]`**.
- **Verified spec numbering (`v1.0.0:transformation-specification.md`):** `§3.2` = *Current input scope* (`L53`); `§3.4` = *Semantic validation boundary* (contains *Minimal opaque source identifiers* & *Duplicate source-element IDs*, `L193–219`); `L3219–3220` (`DK-DIAG-04`) cites `§3.2` and `§3.4`.
- **Verified `report-v1` numbering (`sec-03-design-scope.tex`):** **`§3.4`** (`L52`) is *OWL 2 Profile Boundary and Compatibility Guidance* (Arabic p. 11 / PDF p. 14); **`§3.5`** (`L76`) is *Semantic-Validation Boundary and Source Identifiers* (Arabic p. 12–13 / PDF p. 15–16).

### 3.17 `DR01-17` — `ConversionResult` In-Memory Contract — **CRITICAL**
Verified directly from **`v1.0.0:src/ontouml_directkg/conversion.py:L40–58, L289–316`**, **`v1.0.0:src/ontouml_directkg/delivery.py:L84–106`**, and **`v1.0.0:src/ontouml_directkg/provenance.py:L71–118`**:
- **(a) Pre-`deliver()` in `sidecar` mode:** `convert()` calls `construct_provenance(...)` (`conversion.py:L294`) and stores **`record.graph`** in `ConversionResult.provenance` (`L309`: `record.graph if provenance == "sidecar" else None`). Thus before `deliver()`, `result.provenance` is a **non-`None` partial RDF graph** containing the activity, software agent, input JSON (and optional `metadata.yaml`) entities/SHA-256s, sorted YAML config, UTC `endedAtTime`, and OWL declarations — **omitting** the concrete output-file entity, `dcterms:isFormatOf`, output `schema:name` basename, and output-bytes SHA-256 digest (only added by `delivery.py:L87` calling `output_provenance()` and assigning `result.provenance = sidecar_graph` at `L99` **after** writing the main ontology file succeeds!). Calling `to_provenance_turtle()` pre-delivery succeeds and returns that partial graph serialized as Turtle. *(Confirmed by `v1.0.0:tests/transformation/test_ontology.py:L997–1005`.)*
- **(b) `to_provenance_turtle()` when `provenance_mode` is `"embedded"` or `"none"` (or `provenance is None`):** `conversion.py:L309` sets `provenance = None` for both `"embedded"` and `"none"` (and `L311, L316` leave it `None` on abort). Calling `to_provenance_turtle()` (`L53–57`) **raises `ValueError("No separate provenance graph is available")`**.
- **(c) `to_turtle()` when `outcome == "aborted"` (`ontology is None`):** `conversion.py:L47–51` **raises `ValueError("An aborted conversion has no deliverable ontology")`**.
- **`report-v1` check (`sec-06-architecture-interfaces.tex:L102, L193`, Arabic pp. 33, 36 / PDF pp. 36, 39):** Documents field types and method signatures accurately, and describes `deliver()` calling `output_provenance()`, **but omits** all three exact in-memory behaviors (a), (b), and (c) — including the `ValueError` exceptions and the partial pre-delivery `sidecar` graph. *(No error/misstatement in `report-v1`; strictly an omission of API-contract detail.)*

### 3.18 `DR01-18` — Table 24 Double Hyphens (`--`)
- **`sec-06-architecture-interfaces.tex:L59, L63` (Arabic p. 32 / PDF p. 35):**
  - `datatypes.py`: `\ruleid{DK-DAT-01--02/04--05}` → renders as literal `DK-DAT-01--02/04--05` in PDF.
  - `enumerations.py`: `\ruleid{DK-CLS-10--11}` → renders as literal `DK-CLS-10--11` in PDF.
- **Root cause (`macros.tex:L20`):** `\__dkg_breakable_mono:n` replaces every `-` with `-\penalty180\scan_stop:` inside `\texttt{...}`, preventing any en-dash ligature and rendering two separate ASCII hyphens. Elsewhere (e.g., Table 6, Table 38), ranges use en-dashes outside `\ruleid{}` (e.g., `\ruleid{DK-CLS-01}--\ruleid{11}`).

### 3.19 `DR01-19` — Appendix B.2 Missing Rule References
- **`app-b-quick-reference.tex:L42–51` (Arabic pp. 54–55 / PDF pp. 57–58):**
  - Items **with** parenthetical rule refs: `1` (`DK-IRI-01`), `2` (`DK-DIAG-05`), `4` (`DK-DIAG-05`), `5` (`DK-GEN-10`), `7` (`DK-DIAG-04`).
  - Items **without** parenthetical rule refs: **`3` (`DUPLICATE_SOURCE_ID`)**, **`6` (`INTERNAL_TRANSFORMATION_FAILURE`)**, **`8` (`SIDECAR_DELIVERY`)**.
- **Table 26 (`sec-06:L156, L159, L161`) & spec `DK-DIAG-04` (`L3220, L3223, L3225`):** Item 3 → `spec §3.4, DK-DIAG-05`; item 6 → `DK-DIAG-05`; item 8 → `DK-GEN-10`.

### 3.20 `DR01-20` — Section 8.1 Contradiction on Relation Stereotypes — **CRITICAL**
Complete verified matrix for all **15** recognized OntoUML relation stereotypes in `v1.0.0` (`transformation-specification.md:L1619–1620, L1652–1848, L2362–2388`; `src/ontouml_directkg/relations.py:L20–23, L530–552`; `src/ontouml_directkg/relation_axioms.py:L14–68`):

| Stereotype | Spec Rule | Property Axioms Emitted (if eligible `owl:ObjectProperty`) | Datatype Target? | `WARNING:UNMAPPED_RELATION_STEREOTYPE`? |
| --- | --- | --- | --- | --- |
| `memberOf`, `subCollectionOf`, `subQuantityOf`, `componentOf` (4) | `DK-REL-19` | `rdfs:subPropertyOf dkgm:<st>` + `owl:AsymmetricProperty` (ungated, primary only) | Rejected (`ERROR`) | **No** (`relations.py:L532–535`) |
| `characterization` (1) | `DK-REL-01` (RD-17) | `owl:AsymmetricProperty` (gated) + `owl:propertyDisjointWith` aligned `externalDependence` (gated) | Rejected (`ERROR`) | **Yes** (nonfatal, `relations.py:L547–551`) |
| `externalDependence` (1) | `DK-REL-01` (RD-17) | `owl:IrreflexiveProperty` (gated) + `owl:propertyDisjointWith` aligned `characterization` (gated) | Rejected (`ERROR`) | **Yes** (nonfatal, `relations.py:L547–551`) |
| `mediation` (1) | `DK-REL-01` (RD-17) | `owl:AsymmetricProperty` (gated) | Rejected (`ERROR`) | **Yes** (nonfatal, `relations.py:L547–551`) |
| `participational` (1) | `DK-REL-01` (RD-17) | `owl:AsymmetricProperty` (gated) | Rejected (`ERROR`) | **Yes** (nonfatal, `relations.py:L536–546`) |
| `historicalDependence`, `participation`, `creation`, `termination`, `manifestation`, `bringsAbout`, `triggers` (7) | `DK-REL-01` (RD-17) | **None** solely from stereotype (ordinary mapping only) | Allowed (`owl:DatatypeProperty` if compatible) | **Yes** (nonfatal, `relations.py:L536–551`) |

- **Direct contradiction in `report-v1`:** `sec-08-limitations-validity.tex:L10` (Arabic p. 46 / PDF p. 49) states:
  > *"Stereotype distinctions such as `«historicalDependence»`, `«participation»`, `«manifestation»`, `«characterization»`, `«externalDependence»`, `«mediation»`, `«bringsAbout»`, `«triggers»`, and `«creation»` map to ordinary `owl:ObjectProperty` declarations accompanied by `WARNING:UNMAPPED_RELATION_STEREOTYPE` diagnostics."*
  That **directly contradicts** `DK-REL-01` (`L1730–1758, L1788–1848`), `relation_axioms.py:L14–68`, `sec-02` Listing 2 (`L108–114`), and `sec-04` Table 13 (`L254`) for **`«characterization»`, `«externalDependence»`, and `«mediation»`**. (It also omits `«termination»` and `«participational»`, and implies `owl:ObjectProperty` only, overlooking compatible datatype-valued mappings for the 7 unaxiomatized stereotypes — noted under `INT-CAND-2` below.)

### 3.21 `DR01-21` — Unexercised `--provenance embedded` and `--dkgm-vocabulary embed`
- **Verified directly from `documentation/verification/v1.0.0-example-revalidation/artifact-inventory.json` (`configurations`) and `profile-results.json` (`checks`):**
  - `--provenance` across 11 PR #72 runs: **`0` `embedded`**, `2` `none` (runs 1–2), `9` `sidecar` (runs 3–11).
  - `--dkgm-vocabulary` across 11 PR #72 runs: **`0` `embed`**, `10` default `import` (runs 1–10), `1` `none` (run 11).
  - `OWL2DLProfile` (`26` checks): **`0`** checks exercise `embedded` provenance or `embed` DKGM mode.
- **Repository unit/pre-impl coverage:** `v1.0.0:tests/transformation/test_ontology.py:L757, L979, L1168, L1740` exercise functional/RDF behavior of `provenance="embedded"` and `dkgm_vocabulary="embed"` (without running OWL API). Earlier **pre-implementation** offline `OWL2DLProfile` probes recorded in `v1.0.0:tests/coverage.md:L16330, L16370` checked `embedded` provenance and `embed` DKGM against `DKGM 0.1.4` only (not re-run post-PR #58/`0.1.5` in PR #72).
- **`report-v1` Table 33 (`sec-08:L58`, Arabic p. 49 / PDF p. 52):** States only generically *"arbitrary configurations were not tested"*; does not explicitly note the `0/11` and `0/26` omission of default `--provenance embedded` and `--dkgm-vocabulary embed`.

### 3.22 `DR01-22` — Section 8.1 Bullet 2 `restrictedTo` Rule Attribution
- **`sec-08-limitations-validity.tex:L11` (Arabic p. 46 / PDF p. 49):** *"Package hierarchies, diagrammatic layout/presentation, custom `propertyAssignments`, and `restrictedTo` constraints are omitted from domain output (`DK-GEN-06–07`)."*
- **Verified spec locations (`v1.0.0:transformation-specification.md`):**
  - Package hierarchies & diagrammatic layout/presentation → **`DK-GEN-06`** (`L383–410`).
  - Custom `propertyAssignments` → **`DK-GEN-07`** (`L412–422`).
  - `restrictedTo` omission → **`DK-CLS-01`** (`L719–727`, *"Recognized omission of `restrictedTo` (RD-22)"*), cross-referenced in **`DK-HO-04`** (`L997`). **Zero** mention of `restrictedTo` inside `DK-GEN-06` or `DK-GEN-07`.

### 3.23 `DR01-23` — Comprehensive Inventory of Internal Workflow / Governance Identifiers
**All 6 items flagged by DeepReview (verified):**

| # | Exact Text in `report-v1` | `.tex` File & Line | Arabic / PDF p. | Defined in `report-v1`? |
| --- | --- | --- | --- | --- |
| 1 | `(\code{ev:issue36-evaluation})` *(raw BibTeX key in caption instead of `\autocite`)* | `sec-07-evaluation-examples.tex:L141` (Table 30 caption) | p. 41 (PDF p. 44) | No (internal citation key printed literally) |
| 2 | `three Adviser gap categories` | `sec-07-evaluation-examples.tex:L238` | p. 44 (PDF p. 47) | No ("Adviser" role undefined) |
| 3 | `during Phase~2 evidence auditing` | `sec-08-limitations-validity.tex:L25` | p. 47 (PDF p. 50) | No ("Phase 2" undefined) |
| 4 | `earlier Architect discussions` | `sec-08-limitations-validity.tex:L30` | p. 47 (PDF p. 50) | No ("Architect" role undefined) |
| 5 | `Per owner decision \code{D-06}` | `app-a-provenance-licenses.tex:L134` | p. 51 (PDF p. 54) | No (`D-06` undefined) |
| 6 | `In accordance with owner decision \code{D-03}` | `app-a-provenance-licenses.tex:L148` | p. 54 (PDF p. 57) | No (`D-03` undefined) |

**Additional matches surfaced by regex sweep across ALL `final/*.tex` files:**
- **`ev:issue36-evaluation` (etc.):** All other 34 hits of `ev:*` are inside `\autocite{...}` (valid BibTeX keys); **only `sec-07:L141`** prints the raw key literally.
- **`this report's evidence audit` / `evidence audit`:** `sec-02-background-related-work.tex:L74` fn. 2 (Arabic p. 7 / PDF p. 10), `sec-05-dkgm-vocabulary.tex:L63` (Arabic p. 28 / PDF p. 31), `sec-06-architecture-interfaces.tex:L204` (Arabic p. 37 / PDF p. 40) — readable plain English, though mild self-reference.
- **`Project Owner` / workflow role names:**
  - `sec-01-introduction.tex:L21` (Arabic p. 2 / PDF p. 5) & `main.tex:L70` (PDF p. 1): *"Project Owner supervision and mandatory approval gates"*.
  - `sec-07-evaluation-examples.tex:L253` (Arabic p. 45 / PDF p. 48): *"the Project Owner accepted the owner-forwarded independent Documentation Reviewer `OK`"*.
  - `app-a-provenance-licenses.tex:L151` (Arabic p. 54 / PDF p. 57): names `Report Architect`, `Research and Evidence Analyst`, `Technical Writer`, `independent Report Reviewer`, `LaTeX Editor`, `Project Owner` — **contextually appropriate** inside Appendix A.3 AI-assistance disclosure describing the multi-agent workflow.
- **`RD-*` normative decision IDs (`26` occurrences)** across `sec-03`, `sec-04`, and `sec-08`: originate in the **normative specification `[4]`** (`transformation-specification.md`), not internal report-process labels — though `report-v1` never gives a one-line glossary note clarifying that `RD-*` refers to historical design-decision records in `[4]`.
- **`D-02`, `plan-r2`:** Appear **only** inside `%` LaTeX comments (`main.tex:L2, L34`), not rendered in the PDF.
- **`D05` (`13` occurrences):** Introduced in `sec-07:L118` as *"methodology `D05`"* (from Issue #36 `evaluation-record.md`); undefined at earlier mentions in Abstract (`sec-00:L2`) and §1 (`sec-01:L32`). *(No `WP-[A-E]`, `ev-r[0-9]`, `Gate `, `TR-v`, or `report-v` leaked into rendered text.)*

### 3.24 `DR01-24` — Tables 36 and 37 `–-` Rendering Artifact
- **Compiled PDF verification (`pdftotext -layout`):** Exact **`16` occurrences** of `–-` (U+2013 en-dash + U+002D hyphen) across the entire 63-page PDF, **exclusively** in Tables 36 and 37:
  - **Table 36** (`app-a-provenance-licenses.tex:L42, L58, L60, L62, L88, L90, L92`; Arabic p. 52 / PDF p. 55): **`6` cells** in `Git Blob SHA` column (PyPI wheel, PyPI sdist, Release `SHA256SUMS.txt`, `cardinality-witnesses.csv`, `profile-results.json`, ROBOT 1.9.7 JAR). By contrast, `Bytes` column (`r`, roman text font) renders `---` properly as `—` (U+2014).
  - **Table 37** (`app-a-provenance-licenses.tex:L103, L107, L109, L111, L115, L117, L121`; Arabic p. 53 / PDF p. 56): **`10` cells** across `Ontology` (`4`: runs 3, 5, 6, 8) and `Provenance` (`6`: runs 1, 2, 3, 5, 6, 8) columns.
- **Root cause:** Column specs `>{\ttfamily\scriptsize}l` (`L42`) and `>{\ttfamily\tiny}l` (`L103`) apply Latin Modern typewriter font (`\usepackage{lmodern}`, `[T1]{fontenc}`, `preamble.tex:L5, L7`), in which `---` partially ligatures into `–-` instead of `—`. Using `\textnormal{---}` or `\textemdash` fixes both tables uniformly.

---

## 4. Additional Material Candidates Discovered During Inspection (`INT-CAND-*`)

| Candidate ID | Location | Verified Observation | Impact Scope |
| --- | --- | --- | --- |
| **`INT-CAND-1`** | `ev-r3` `documentation/technical-report/releases/v1.0.0/evidence/evaluation-and-licenses.md:L20` | Lists post-`#67` capture commit as **`fa0331f6...`** — **nonexistent in repository** (`git log --all` returns zero matches). The actual commit is **`4567ccd69b4e0e591b9c23023ee79031e06a23fc`** (`4567ccd examples: regenerate and verify captures following #67`). **`report-v1` is unaffected:** both `sec-07-evaluation-examples.tex:L125` and `app-a-provenance-licenses.tex:L25` already record the correct SHA `4567ccd6...`. | Internal `ev-r3` evidence-record defect only (does not affect `report-v1` PDF; should be corrected in any successor `ev-r4` evidence packet if carried forward). |
| **`INT-CAND-2`** | `report-v1` `sec-08-limitations-validity.tex:L10` (Arabic p. 46 / PDF p. 49) | Adjacent to `DR01-20`: the same bullet omits **`«termination»`** and **`«participational»`** from its enumerated relation stereotypes, and says *"map to ordinary `owl:ObjectProperty` declarations"* without noting that the 7 unaxiomatized stereotypes (`historicalDependence`, `participation`, `creation`, `termination`, `manifestation`, `bringsAbout`, `triggers`) may also map to `owl:DatatypeProperty` when targeting a registered primitive (`DK-REL-01`, `L1620`). | Co-located with `DR01-20` in §8.1 bullet 1. |
| **`INT-CAND-3`** | `report-v1` `sec-00-abstract.tex:L2`, `sec-01-introduction.tex:L32` | Mentions `"D05"` before `"methodology D05"` is first introduced in `sec-07-evaluation-examples.tex:L118` (and `RD-*` decision IDs appear 26 times without a brief note pointing readers to spec `[4]`). | Minor clarity candidate adjacent to `DR01-23`. |
| **`INT-CAND-4`** | `report-v1` `sec-07-evaluation-examples.tex:L253` (Arabic p. 45 / PDF p. 48) | Uses internal workflow phrasing *"the Project Owner accepted the owner-forwarded independent Documentation Reviewer `OK`"* without defining `Project Owner` or `Documentation Reviewer` as repository governance terms (though grounded in Issue #57 comment `7816319716`). | Minor editorial candidate adjacent to `DR01-23`. |

*(Note: `sec-04-transformation-mapping.tex:L254` Table 13 `DK-REL-01` says `"(incl. historicalDependence, participation, creation, termination)"` — non-exhaustive `incl.`, factually accurate, though listing `manifestation`, `bringsAbout`, `triggers`, `mediation`, `characterization`, `externalDependence`, and `participational` as also emitting `WARNING:UNMAPPED_RELATION_STEREOTYPE` would improve completeness. Not a defect.)*

---

## 5. Verification Boundaries & Unverified Items

1. **External web / DOI / arXiv / PMC verification NOT re-run:** Consistent with read-only Phase 6.2a pre-approval constraints, live HTTP requests were **not** executed for `w3id.org`, Zenodo DOIs, `lit:almeida2026gufo` (`arXiv:2603.20948`), or `PMC8442656` (`Fonseca et al., 2021`). If `report-v2` adds a standalone BibTeX entry for `Fonseca et al. (2021)`, its full metadata must be verified from the primary publisher/PMC record during an authorized Phase 6.3/6.4 evidence update.
2. **No new empirical experiments, OWL API checks, or reasoner runs:** Per instructions, zero conversions, HermiT/Pellet checks, or targeted `OWL2DLProfile` runs (`--provenance embedded`, `--dkgm-vocabulary embed`) were executed. If the owner later authorizes such checks under `report-v2`, a separate bounded protocol is needed.
3. **Unverified DeepReview input bytes:** Preserved limitation from `deepreview-01/METADATA.md:L12` — no service submission receipt or upload SHA-256 exists.
4. **No disposition or manuscript changes:** No finding above is accepted, rejected, deferred, or edited. This record provides verified factual evidence only.

---

## 6. Handoff Summary

- **Deliverable:** `documentation/technical-report/releases/v1.0.0/versions/report-v2/feedback/analyst-validation-evidence.md` (this file).
- **Files modified:** **None** other than creating this single file (no `git commit`, no `git push`, no edits to `report-v1`, `external-reviews/`, `README.md`, `prompts/`, or project source/docs/vocab/tests/examples).
- **Disposition:** **`READY FOR ASSESSMENT`**
- **Next Recipients:** Independent Report Reviewer (`report-reviewer-v2`) for independent finding assessment (`reviewer-assessment.md`), Report Architect (`report-architect-v2`) for consolidation, and Project Owner.
