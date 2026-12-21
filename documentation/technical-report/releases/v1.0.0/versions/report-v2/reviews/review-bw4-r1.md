# Independent Section Review Report — Batch `B-W4` (`TR-v1.0.0-R2-P6.4-REV-BW4`)

## 1. Assignment Header & Verified Identities

| Field | Verified Record |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-R2-P6.4-REV-BW4` (Phase 6.4c independent section review & ripple audit — **strictly read-only**) |
| **Reviewer Role** | Report Reviewer (independent; zero edits made to repository or report files) |
| **Date** | `2026-12-21` |
| **Owner-Approved Plan & Dispositions** | `r2-plan-r2` (`versions/report-v2/plan/revision-plan.md`) and `feedback-disposition.md` at commit **`9798db2642a6da14139731144745b6544bec4cb8`** |
| **Software Baseline** | Tag `v1.0.0` → **`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`** (verified via `git rev-parse v1.0.0^{}`) |
| **Predecessor (`report-v1`)** | Package commit **`94b46fa36038fe012a814a63f3207f8464d7c91e`** (`final/sections/sec-00-abstract.tex`, `final/sections/sec-09-conclusion.tex`) |
| **Draft Commit Under Review** | **`a4a1c49dee7cfe9897dd3c2204b5fdb171ef1fcf`** (`HEAD`; `docs(technical-report): clarify D05 on first mention in report-v2 abstract (B-W4, INT-03)`) |
| **Accepted `B-W1`–`B-W3` Reference Commit** | **`1749f774c43fc6b8a73359a19708a4d3ce71ef97`** (`review-bw1-r1.md`, `review-bw2-r2.md`, `review-bw3-r2.md`) |
| **Working-Tree Cleanliness** | `git status --short` → **empty** (verified before and after inspection) |
| **Verdict** | **`NOT OK`** *(1 material finding `BW4-REV-01` in `sec-09-conclusion.tex:L22`; `sec-00-abstract.tex` passes)* |

## 2. Exact Artifact Identity & Static Checks

| Artifact | Path | Size (B) | Git Blob SHA | SHA-256 | Brace Balance (`bal`/`min`) | Citations | Approx. Words |
| --- | --- | ---: | --- | --- | :---: | ---: | ---: |
| Predecessor `sec-00` | `final/sections/sec-00-abstract.tex` | `1,935` | `7634906f81cb7b15bcd44a6a9c1b90a9afa4482a` | `e28731d359af967f7dc0aefbcf4742157b5e3890912b990ef219d56fc4dc519f` | `0 / 0` | `0` | `281` |
| **Draft `sec-00`** | `versions/report-v2/drafts/sec-00-abstract.tex` | `1,960` | `2862b5954e1ee53f50aa9d9ed848c73a68f08543` | `9ecd8751f7238c0989306bcb643a49b436bfda8ab4277ff066f7fb8472a79f9d` | `0 / 0` | `0` | `283` |
| Predecessor `sec-09` *(not yet copied to `drafts/`)* | `final/sections/sec-09-conclusion.tex` | `5,943` | `2d7a0ca3d99494270d4159676c0f0a43fb2178c7` | `fb5199ab5252deb0176a16380d6031f715c0937755a4c4add798666bada56551` | `0 / 0` | `14` | `713` |

## 3. Mandatory Check 1 — `sec-00-abstract.tex` (`INT-03`) — **PASS**

Exact `diff -u` (`final/sections/sec-00-abstract.tex` vs. `versions/report-v2/drafts/sec-00-abstract.tex`):
- Single-line change at `L2`:
  - `- ... on four OntoUML/UFO Catalog models---81/131 D05 coverage cases were verified (0 failed, 0 not exercised, 50 unavailable).`
  - `+ ... on four OntoUML/UFO Catalog models (evaluation methodology D05)---81/131 coverage cases were verified (0 failed, 0 not exercised, 50 unavailable).`
- **Accuracy & alignment:** Matches `sec-01:L32` (`evaluation methodology \code{D05}`) and `sec-07:L118` (`methodology \code{D05}`).
- **Conciseness:** Adds only 2 words (`281` → `283`, `+25` B).
- **Citations & LaTeX:** `0` citation commands; unescaped brace balance `0` (minimum `0`); valid `\input`-ready fragment.
- **Cross-check vs. accepted `B-W1`–`B-W3` drafts:** Zero contradictions. Contains no claims of temporal/modal enforcement (`DR01-07`), `«instantiation»` `rdf:type` emission (`DR01-10`/`F-1`), `«type»` disjointness exemption (`DR01-11`), `DK-REL-01` lacking axioms (`DR01-20`/`INT-02`/`BW3-REV-01`), or `embedded`/`embed` profile checks (`DR01-21` — explicitly scoped to `"per import-enabled closure"`). All counts (`0.5.3`, `2026-12-14`, `113` rules / `13` families, `dkgm 0.1.5` / `0.1.1`, `22` modules / `3,983` lines, `9/9` CI, `10,464`/`444`/`2`, `444`/`10,908`, `81/131`/`50`, `0` vs. `32`) match accepted `B-W1`–`B-W3`.
- **Status:** **`sec-00-abstract.tex` at commit `a4a1c49dee7cfe9897dd3c2204b5fdb171ef1fcf` (blob `2862b5954e1ee53f50aa9d9ed848c73a68f08543`) is ACCEPTED** and requires no further edits.

## 4. Mandatory Check 2 — `sec-09-conclusion.tex` Ripple Audit — **1 Material Finding (`BW4-REV-01`)**

### Line-by-Line Verification Against `r2-plan-r2` Corrections
- **`L1–L21`, `L23–L24`:** Consistent with `v1.0.0`, `sec-03` goals, `DR01-03` (rejected non-defect), `DR01-07`, `DR01-10`/`F-1` (`L21`: `"non-reconciled \stereo{instantiation}"`), `DR01-11`, `DR01-13`, `DR01-21`.
- **`L22` (`tab:conc-goals`, Goal 4, `Key Boundary`):** **`FAIL` — see Finding `BW4-REV-01` below.**
- **`L29`:** Consistent. Explicitly scopes PR `#72` `OWL2DLProfile` results to `"import-enabled closure"` (`0` with `dkgm 0.1.5` vs. `32` with `0.1.4`), making no claim that `--provenance embedded` or `--dkgm-vocabulary embed` were checked (`DR01-21`). Matches `sec-00` (`INT-03`) and `sec-07`. *(Non-blocking note: the `0/11` / `0/26` `embedded`/`embed` breakdown is already stated explicitly in `sec-07` §7.4 and `sec-08` Table 33 and need not be duplicated in `sec-09:L29`.)*
- **`L33`:** Consistent with `DR01-03`, `DR01-13` (refers to `\cref{sec:dkgm,sec:limitations}`), and `DR01-21`; explicitly marks future directions as non-normative and leaving `v1.0.0` unchanged.
- **`L34–L40`:** Consistent with `DR01-01`/`DR01-02`/`DR01-06` (`DEFER`), `DR01-17` (`L39` mentions missing return-type annotation on `ConversionResult.deliver`), `DK-CONF-05` / Issue `#68`, and Issues `#29–#32`, `#48`, `#49`, `#55`, `#61`, `#65`, `#75`, `#79–#82`.
- **`L42`:** Consistent with `DR01-08` and `R2-D06` (points directly to `\cref{app:provenance-licenses}` / `\cref{app:subsec-ai-disclosure}`, where `report-v2`'s DeepReview revision note appears).

## 5. Numbered Actionable Finding

### Finding `BW4-REV-01` (Material — Internal Contradiction / Ripple from `DR01-20` + `INT-02` + `BW3-REV-01`)
- **Location:** `documentation/technical-report/releases/v1.0.0/final/sections/sec-09-conclusion.tex:L22` (`\cref{tab:conc-goals}`, Goal 4 `Stereotypes as guides`, column `Key Boundary`)
- **Current Text:**
  > `Residual stereotypes warn without OWL enforcement.`
- **Affected Criterion:** Cross-section consistency and technical accuracy against `v1.0.0` implementation (`relation_axioms.py`, `relations.py`) and accepted `report-v2` sections (`DR01-20` + `INT-02` + `BW3-REV-01` in `sec-08:L10`; `DK-REL-01` in `sec-04:L254`).
- **Evidence:**
  1. In `v1.0.0:src/ontouml_directkg/relations.py:L538–551`, `WARNING:UNMAPPED_RELATION_STEREOTYPE` is emitted on **11** recognized relation stereotypes:
     - **4 partially axiomatized RD-17 stereotypes** (`characterization`, `externalDependence`, `mediation`, `participational`), which **DO** receive per-axiom OWL 2 DL-gated axioms in `v1.0.0:src/ontouml_directkg/relation_axioms.py:L14–68` (`owl:AsymmetricProperty` for `characterization`/`mediation`/`participational`, `owl:IrreflexiveProperty` for `externalDependence`, and `owl:propertyDisjointWith` for aligned `characterization`/`externalDependence` sharing a single explicit `mode`/`quality` endpoint), and warn *only* for their remaining unencoded ontological commitments.
     - **7 unaxiomatized stereotypes** (`historicalDependence`, `participation`, `creation`, `termination`, `manifestation`, `bringsAbout`, `triggers`), which receive **no** stereotype-specific OWL property-characteristic axioms and emit `WARNING:UNMAPPED_RELATION_STEREOTYPE`.
  2. Accepted `sec-08-limitations-validity.tex:L10` (`DR01-20` + `INT-02` + `BW3-REV-01`) and `sec-04-transformation-mapping.tex:L254` (Table 13, `DK-REL-01`) were specifically revised to remove the false claim that warning-emitting stereotypes lack OWL enforcement.
  3. Because `sec-09:L22` says `"Residual stereotypes warn without OWL enforcement"` rather than scoping warnings to *unencoded/residual semantics* or separating the 4 RD-17 stereotypes from the 7 unaxiomatized stereotypes, it directly echoes the exact `report-v1` overstatement/contradiction that `DR01-20` (`ACCEPT`) was created to eliminate.
- **Required Correction (minimal 1-line edit):** Copy `final/sections/sec-09-conclusion.tex` to `versions/report-v2/drafts/sec-09-conclusion.tex` (per `r2-plan-r2` §1.1 & §4) and revise **only `L22` `Key Boundary`**, e.g.:
  > `4 RD-17 stereotypes warn on residual semantics; 7 warn without stereotype axioms.`
  *(or equivalent concise wording that preserves the exact 4-partial / 7-unaxiomatized distinction without exceeding Table 34's column width).*
- **Recipient:** **Technical Writer** (for 1-line edit in `drafts/sec-09-conclusion.tex:L22`), then **Report Reviewer** (targeted `r2` re-review of `sec-09` only; `sec-00` remains accepted and need not be re-edited).
- **Dependencies:** Blocks Phase 6.5 `B-ED` integration of `sec-09-conclusion.tex` until the 1-line fix receives independent `OK`. Does **not** affect `B-W1`, `B-W2`, `B-W3`, `ev-r4-errata.md`, or `sec-00-abstract.tex` acceptance.

## 6. Verification Boundaries
- Strictly read-only inspection; no files created, modified, deleted, staged, or committed in `/home/antigravity/pedropaulofb/ontouml-directkg` (`git status --short` verified empty).
- No LaTeX compilation or PDF rendering performed during this fragment review (scheduled for Phase 6.5 `B-ED` integration and final review).

## 7. Verdict & Next Recipients

- **Verdict:** **`NOT OK`** (due solely to `BW4-REV-01` at `sec-09-conclusion.tex:L22`; `sec-00-abstract.tex` at `a4a1c49dee7cfe9897dd3c2204b5fdb171ef1fcf` is **PASS** / accepted for carry-forward to `B-ED`).
- **Next Recipients:**
  1. **Technical Writer:** Apply the 1-line `BW4-REV-01` correction to `versions/report-v2/drafts/sec-09-conclusion.tex:L22` (keep `sec-00-abstract.tex` unchanged).
  2. **Report Reviewer:** Perform targeted `r2` re-review of `sec-09-conclusion.tex:L22` before unlocking Phase 6.5 `B-ED` integration.
  3. **Owner / Orchestrator:** Forward routing and track closure of `BW4-REV-01` (note: `r2-plan-r2` §1.1 & §4 explicitly authorize adjusting `sec-09` when ripple audit identifies a conflict).
