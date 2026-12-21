# Independent Section Review Report — `TR-v1.0.0-R2-P6.4-REV-BW2`

- **Assignment:** Phase 6.4b Independent Section Review — Batch **`B-W2`** (`sec-04`, `sec-05`, `sec-06`, `app-b`)
- **Disposition / Verdict:** **`NOT OK`** *(single material factual overstatement introduced in `sec-04:L367, L378` under `DR01-10`; `sec-05`, `sec-06`, and `app-b` have zero material defects)*
- **Owner-approved plan & dispositions:** `r2-plan-r2`, commit `9798db2642a6da14139731144745b6544bec4cb8` (`documentation/technical-report/releases/v1.0.0/versions/report-v2/feedback/feedback-disposition.md`)
- **Software baseline:** tag `v1.0.0` → **`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`** (verified via `git rev-parse v1.0.0^{commit}`)
- **Predecessor (`report-v1`):** commit `94b46fa36038fe012a814a63f3207f8464d7c91e` (`documentation/technical-report/releases/v1.0.0/final/sections/`; verified zero diff vs. `HEAD` for all 4 files)
- **Target draft revision (`report-v2`):** commit **`4a07ef491ba41f3b5e369299840b3f3c6e06c1ef`**
  - `documentation/technical-report/releases/v1.0.0/versions/report-v2/drafts/sec-04-transformation-mapping.tex` (blob `0cc9257b7b5f07d8e2b6eba39f4fe991b8f399d7`, SHA-256 `bff1a251da60d05829702dd4a38e000bc83566a9fae886a199bb8ad1f635b4d5`)
  - `documentation/technical-report/releases/v1.0.0/versions/report-v2/drafts/sec-05-dkgm-vocabulary.tex` (blob `20b9cd336e3aa45acb1e0b47456d93731c4a93bd`, SHA-256 `78ed4bba2defae7a232068b614655fc9364811131dd64bf98a64c43f5ac51d7c`)
  - `documentation/technical-report/releases/v1.0.0/versions/report-v2/drafts/sec-06-architecture-interfaces.tex` (blob `5a28431ebf194908d818fa915b30e4434e5cfb08`, SHA-256 `c0a6965ce7e531129b1cc664884c77e3d759f444effad79841d1d210ab81de60`)
  - `documentation/technical-report/releases/v1.0.0/versions/report-v2/drafts/app-b-quick-reference.tex` (blob `22d761a1e84b062334ccd780f1785697ef286ce6`, SHA-256 `1f7c66c3be55216fcefa57cc62ce51c65e531fde6ee77b8e52d9d912595fe045`)
- **Supporting evidence inspected:** `ev-r4-errata.md` (`4a07ef49`), `feedback-disposition.md` (`9798db26`), and direct `git show v1.0.0:<path>` inspection of `transformation-specification.md`, `dkgm-vocabulary-v0.1.5.ttl`, `relations.py`, `classifiers.py`, `conversion.py`, `delivery.py`, `provenance.py`, `enumerations.py`, `generalizations.py`, and `tests/transformation/test_classes.py`.
- **Repository cleanliness:** `git status --short` verified **empty**; isolated LaTeX check ran under `/tmp/bw2_check/` and was removed afterward.

---

## 1. Diff Scope & Editor-Only Deferral Check

Exact `diff -u` between `final/sections/` and `versions/report-v2/drafts/` confirms strictly surgical edits only:

| File | Changed Hunks (line numbers in `final` → `draft`) | Authorized Findings | Editor-Only Items Untouched? |
| --- | --- | --- | --- |
| `sec-04-transformation-mapping.tex` | `L66`, `L135`, `L299`, `L367`, `L378–379` | `DR01-10`, `DR01-11`, `DR01-12`, `DR01-13`, `DR01-15` | **YES** — `DR01-14` (Listings 3–4 at `L169`, `L271`) and `INT-05` (`llX` at `L306`) untouched. |
| `sec-05-dkgm-vocabulary.tex` | `L31` | `DR01-13` | **YES** — `DR01-14` (Listing 5 at `L33`) untouched. |
| `sec-06-architecture-interfaces.tex` | `L102`, `L155–156`, `L193` | `DR01-16`, `DR01-17` | **YES** — `DR01-18` (Table 24 `L59`, `L63`) untouched. |
| `app-b-quick-reference.tex` | `L45`, `L48`, `L50` | `DR01-19` | N/A |

---

## 2. Finding-by-Finding Primary-Source Verification

| Finding | File / Line | Status | Verification Evidence (`v1.0.0` → `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`) |
| --- | --- | --- | --- |
| **`DR01-10`** | `sec-04:L367, L378–379` | **FAIL (`F-1`)** | `transformation-specification.md:L2639` (`DK-INS-01`), `relations.py:L102–105` (unconditional discard), and verbatim diagnostic effect at `relations.py:L82` (*"No association or property resource, annotations, or instantiation fact is generated."*) all match. **However**, both `L367` and `L378` add the unqualified claim that `\ruleid{DK-HO-02}--\ruleid{03}` are ***"the sole `rdf:type` emitters in `v1.0.0`"***. That is factually false — see Finding `F-1` below. |
| **`DR01-11`** | `sec-04:L135` | **PASS** | `transformation-specification.md:L739–747` (`DK-CLS-03`: 7-stereotype set `{collective, kind, mode, quality, quantity, relator, type}`, no exemption for direct subclass pairs — only redundant subclass-inherited pairs). `classifiers.py:L16, L191–199` (`combinations(...)` never checks `rdfs:subClassOf` / `Generalization`). `tests/transformation/test_classes.py:L124–149` (flat hierarchy only; docstring L127 *"No hierarchy exists here"*). Both OWL 2 Direct Semantics entailments (unsatisfiability of `B ⊑ A` with `B ⊥ A`; inconsistency of `C : T_1, T_2` with `T_1 ⊥ T_2`) are valid deductive implications and explicitly framed as *analytical* (not executed reasoner runs). Future spec revision properly marked out of scope for `v1.0.0`. |
| **`DR01-12`** | `sec-04:L135` | **PASS** | Matches `transformation-specification.md:L749–758` (`DK-CLS-04`) and `classifiers.py:L17–21`. Correctly clarifies Group 4 placement makes `«type»` disjoint from Groups 1–3 (not Group 4 endurants), while `DK-CLS-03` independently makes `«type»` disjoint from the six first-order ultimate sortals. |
| **`DR01-13`** | `sec-04:L299`, `sec-05:L31` | **PASS** | `dkgm-vocabulary-v0.1.5.ttl:L44–78` confirms all 4 `skos:definition` entries and all `skos:example` entries use strict **Part → Whole** orientation, plus `dkgm:memberOf` chain `( dkgm:memberOf dkgm:subCollectionOf )` (`L55`). `transformation-specification.md:L2379, L2387` explicitly states `DK-REL-19` uses the primary direction verbatim without checking/reversing/repairing and warns opposite direction yields unintended generic assertions. Cross-references `\cref{subsec:dkgm-terms}` (`sec-05:L7`) and `\cref{subsubsec:map-rel}` (`sec-04:L241`) resolve cleanly. |
| **`DR01-15`** | `sec-04:L66` | **PASS** | `\cref{subsec:dkgm-gufo-independence}` resolves to `sec-05-dkgm-vocabulary.tex:L55` (`\subsection{Independence from gUFO}`). Replaces wrong Fig. 1 pointer cleanly. |
| **`DR01-16`** | `sec-06:L155–156` | **PASS** | `transformation-specification.md`: `### 3.2 Current input scope` (`L53`), `### 3.4 Semantic validation boundary` (`L177`), `DK-DIAG-04` (`L3219–3220`). Report `\cref{subsec:design-semantic-boundary}` resolves to `sec-03-design-scope.tex:L76` (report §3.5). Table 26 renders cleanly with zero Overfull `\hbox`. |
| **`DR01-17`** | `sec-06:L102, L193` | **PASS** | Verified verbatim against `conversion.py:L47–57, L64–70, L308–316` and `delivery.py:L84–106`: exact `ValueError` strings match character-for-character (`"No separate provenance graph is available"` and `"An aborted conversion has no deliverable ontology"`). Pre-delivery `sidecar` holds partial `record.graph` (`conversion.py:L309`), and `delivery.py:L99` replaces `result.provenance = sidecar_graph` only after `_write_artifact(destination, content)` succeeds (`L94`). `_abort_provenance` (`L68–70`) sets `outcome = "aborted"`, `ontology = provenance = None` when `output_provenance()` fails at `delivery.py:L87`. |
| **`DR01-19`** | `app-b:L45, L48, L50` | **PASS** | Items 3 (`spec §3.4 [4], DK-DIAG-05`), 6 (`DK-DIAG-05`), and 8 (`DK-GEN-10`) match Table 26 (`sec-06:L156, L159, L161`) and `DK-DIAG-04` (`L3220, L3223, L3225`) verbatim. |

---

## 3. Isolated LaTeX & Cross-Reference Verification

- **Static audit (`sec-04`–`sec-06`, `app-b` drafts + unchanged `final/sections/`):** `116` labels, `35` BibTeX entries, **`0` missing `\cref`/`\ref`**, **`0` missing `\autocite`**.
- **Isolated `latexmk -pdf` build in `/tmp/bw2_check/`** (overlaying the 4 `B-W2` drafts onto `final/`): **exit 0**, `64` pages (`1,000,564` bytes), **`0` LaTeX errors**, **`0` undefined references/citations**, **`0` Overfull `\hbox` warnings in Table 26** (verified via `pdftotext -layout`). Note: pre-existing minor Overfull `\hbox` at `sec-06:L102–103` (`3.32pt`, `to_turtle() -> str`) and `sec-06:L104–105` (`13.19pt`, `SourceLocation(...)`) remain for Editor awareness; `sec-06:L192–193` (`16.61pt`) is an unrelated paragraph in `sec-06`.
- **Verification boundaries:** No new Python tests, reasoner runs, or network/DOI checks were executed (none required by `B-W2` or `r2-plan-r2`). Note that `sec-04:L135` correctly labels OWL 2 Direct Semantics consequences as analytical deductions rather than executed reasoner results.

---

## 4. Numbered Findings (Blocking for `OK`)

1. **`F-1` — Unqualified, factually inaccurate *"sole `rdf:type` emitters"* claim (`DR01-10`)**
   - **Location:** `versions/report-v2/drafts/sec-04-transformation-mapping.tex:L367` (`\subsection{Explicit «instantiation» Associations}` prose) and `L378` (Table 17, `DK-INS-01` row).
   - **Affected criterion:** Technical/implementation accuracy against `v1.0.0` (`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`).
   - **Exact text under review:**
     - `L367`: `categorizer rules \ruleid{DK-HO-02}--\ruleid{03} are therefore the sole \curie{rdf:type} emitters in \code{v1.0.0} (cf.\ \cref{sec:evaluation,sec:limitations}).`
     - `L378`: `\ruleid{DK-HO-02}--\ruleid{03} are the sole \curie{rdf:type} emitters`
   - **Evidence:** Direct `git grep -n 'RDF\.type' v1.0.0 -- src/ontouml_directkg/` shows:
     1. Even restricting to **domain class-membership** `rdf:type` assertions (excluding OWL/PROV schema typing), `src/ontouml_directkg/enumerations.py:L78` (`DK-CLS-10` / `DK-IRI-08`) also emits `graph.add((target, RDF.type, subject))` typing each enumeration literal as an instance of its `«enumeration»` class.
     2. Including schema typing, `RDF.type` triples are also emitted across `classifiers.py:L150`, `conversion.py:L215, L272`, `dkgm.py:L29, L37`, `enumerations.py:L77, L95`, `generalizations.py:L243, L262`, `multiplicity.py:L126`, `properties.py:L144`, `provenance.py:L52, L58, L65, L82, L84, L85, L93, L111`, `relation_axioms.py:L44`, and `relations.py:L455, L468, L534`.
   - **Required correction:** Qualify both `L367` and `L378` so they accurately distinguish classifier-level / higher-order instantiation assertions from enumeration-literal typing (`DK-CLS-10`) and OWL/PROV schema typing — e.g.:
     - *`categorizer rules \ruleid{DK-HO-02}--\ruleid{03} are therefore the sole emitters of classifier-to-classifier \curie{rdf:type} instantiation assertions in \code{v1.0.0} (distinct from enumeration-literal typing under \ruleid{DK-CLS-10} and OWL/PROV schema declarations; cf.\ \cref{sec:evaluation,sec:limitations}).`*
     - Mirror the same concise qualifier in Table 17 (`L378`).
   - **Recipient:** **Technical Writer** (then targeted independent re-review of `sec-04` only).
   - **Dependencies:** None (does not require Analyst or Owner decision; `feedback-disposition.md` used shorthand that must simply be stated precisely in the manuscript). `sec-05`, `sec-06`, and `app-b` have zero defects and need no edits.

---

## 5. Non-Blocking Observations (Not Required for `OK`)

- **`OB-1` (`sec-04:L299`, `sec-05:L31` — `DR01-13`):** The phrase *"asymmetric mixed chain"* (inherited from `feedback-disposition.md`) is slightly loose in OWL terminology because OWL property chains are not declared `owl:AsymmetricProperty`; *"order-sensitive (non-commutative) mixed chain"* is technically sharper.
- **`OB-2` (`sec-04:L135` — `DR01-11`):** `test_classes.py` resides at `tests/transformation/test_classes.py` (using the full relative path is slightly more precise than bare basename).
- **`OB-3` (`sec-06:L102` — `DR01-17`):** `output_provenance()` (`provenance.py:L110–117`) also adds `prov:wasGeneratedBy` and `dcterms:format "text/turtle"` on the output-file entity (and calls `_declare_used_entities(graph)`); the current summary names the four primary output-file items and is not misleading. Note also pre-existing `3.32pt` overfull hbox on `L102–103` (`to_turtle() -> str`) for the Phase 6.5 Editor pass.
- **`OB-4` (`app-b:L44` — `DR01-19`):** Pre-existing item 2 (`UNPROCESSABLE_DOCUMENT`) retains `(\ruleid{DK-DIAG-05})` without `spec~\S3.2~\autocite{spec:directkg-2026-12-14}` (unlike Table 26), and the App. B.2 intro cites `L3215--L3228` (table is `L3216–3225`, prose continues to `L3229`). Both pre-exist outside `DR01-19`'s explicit items 3, 6, and 8.

---

## 6. Per-File Acceptance Status & Next Routing

- **`sec-04-transformation-mapping.tex`:** **`NOT OK`** — resolve **`F-1`** (`L367`, `L378`) → targeted re-review of `sec-04`.
- **`sec-05-dkgm-vocabulary.tex`:** **No material defects** (ready to preserve; Editor-only `DR01-14` awaits Phase 6.5).
- **`sec-06-architecture-interfaces.tex`:** **No material defects** (ready to preserve; Editor-only `DR01-18` awaits Phase 6.5).
- **`app-b-quick-reference.tex`:** **No material defects** (ready to preserve).
- **Overall Batch `B-W2` Verdict:** **`NOT OK`**
- **Next recipient(s):** **Technical Writer** (surgical fix for `F-1` in `sec-04:L367, L378` only), then **Report Reviewer** for quick targeted re-review of `sec-04` before `B-W2` advances to Phase 6.5 LaTeX Editor pass (`DR01-14`, `DR01-18`, `INT-05`). Note that `sec-05`, `sec-06`, and `app-b` do not need rewriting or re-review unless modified.
