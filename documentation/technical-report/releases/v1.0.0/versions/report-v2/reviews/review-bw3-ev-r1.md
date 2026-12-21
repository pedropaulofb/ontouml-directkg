# Independent Review Report — Phase 6.4b (`B-EV` + `B-W3`) — `TR-v1.0.0-R2-P6.4-REV-BW3-EV`

| Field | Record |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-R2-P6.4-REV-BW3-EV` (Phase 6.4b Independent Section & Evidence Review) |
| **Role** | Independent Report Reviewer (strictly read-only; zero repository files modified) |
| **Date** | `2026-12-21` |
| **Owner-Approved Plan / Disposition** | `r2-plan-r2` / `feedback-disposition.md` (commit `9798db2642a6da14139731144745b6544bec4cb8`) |
| **Software Baseline** | Tag `v1.0.0` → **`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`** *(verified via `git rev-parse v1.0.0^{commit}`)* |
| **Predecessor (`report-v1` / `ev-r3`)** | `final/sections/{sec-07,sec-08,app-a}*.tex` (`94b46fa36038fe012a814a63f3207f8464d7c91e`); `evidence/` (`e9dd580d5005dbeb37b03ffbf0375063e94e954b`) |
| **Artifacts Under Review** | Commit **`4a07ef491ba41f3b5e369299840b3f3c6e06c1ef`** (`HEAD`):<br>• `versions/report-v2/evidence/ev-r4-errata.md` (`B-EV`)<br>• `versions/report-v2/drafts/sec-07-evaluation-examples.tex` (`B-W3`)<br>• `versions/report-v2/drafts/sec-08-limitations-validity.tex` (`B-W3`)<br>• `versions/report-v2/drafts/app-a-provenance-licenses.tex` (`B-W3`) |
| **Working-Tree Check** | `git status --short` → **empty** (clean, read-only) |
| **Overall Assignment Verdict** | **`NOT OK`** *(1 material factual finding in `sec-08-limitations-validity.tex:L10`; **`B-EV`, `sec-07`, and `app-a` are individually `OK`**)* |

### Per-Artifact Verdicts
| Batch / Artifact | Verdict | Summary |
| --- | :---: | --- |
| **`B-EV` — `ev-r4-errata.md`** | **`OK`** | All commit SHAs, timestamps, subjects, 6 `ev-r3` SHA-256/blob/byte records, `references.bib` identity, `analyst-validation-evidence.md` SHA-256, `report-v1` PDF metadata, `METADATA.md:L12` boundary, and explicit retraction of Phase 6.2a's `"nonexistent"` claim are verified. |
| **`B-W3` — `sec-07-evaluation-examples.tex`** | **`OK`** | `DR01-21` (Option A), `DR01-23` (`L141`, `L238`), and `INT-04` (`L253`) accurately resolved; all `\cref` / `lst:` labels and `\autocite` keys resolve; zero stray workflow IDs. |
| **`B-W3` — `sec-08-limitations-validity.tex`** | **`NOT OK`** | **`BW3-REV-01` (material factual error, `L10`):** states *"The 15 recognized relation stereotypes"*, contradicting `v1.0.0:src/ontouml_directkg/source.py:L34–39` (`_RELATION_STEREOTYPES` has **19** recognized relation stereotypes, not 15). All other `sec-08` edits (`DR01-22`, `DR01-07`/`DR01-11` pointers, `DR01-21` Table 33, `DR01-23` `L27`/`L32`, and the 3-tier classification of those 15 stereotypes) are verified accurate. |
| **`B-W3` — `app-a-provenance-licenses.tex`** | **`OK`** | `DR01-23` (`L134`, `L148`) and `R2-D06` (`L151`) accurately resolved; **142/142** (12–64 hex) and **157/157** (7–64 hex) tokens + 12/12 `\sha{...}` match `report-v1` identically; `DR01-24` and `INT-06` lines untouched; all `\cref` and `\autocite` keys resolve. |

---

## 1. Detailed Verification Performed

### 1.1 `B-EV`: `ev-r4-errata.md` (`INT-01` & `ev-r3` Carry-Forward)
1. **Git object & commit verification (`git cat-file -t` & `git log -1 --format="%H | %ai | %ci | %s"`):**
   - `fa0331f6646eb87c826fb7c00f6edb5476a8a99d` → `commit` | `2026-12-14 16:49:19 +0000` (both author and commit) | `Emit qualified data cardinalities for typed data properties (#67)` — **matches `ev-r4-errata.md:L30`**.
   - `4567ccd69b4e0e591b9c23023ee79031e06a23fc` → `commit` | `2026-12-14 21:25:52 +0000` (both author and commit) | `examples: regenerate and verify captures following #67` — **matches `ev-r4-errata.md:L31`**.
   - `b7e298e49a3ded64f3132b76c22fb96371fab72b` → `commit` | `2026-12-14 14:50:43 +0100` (both author and commit) | `docs(examples): refresh pre-release example results` — **matches `ev-r4-errata.md:L33`**.
   - Also verified cited workflow/historical commits exist and match subjects: `d547d8ea177c3aa5cd8341647bd8db14ed346f05`, `92227ee5af2995631faffe2746abf9b3976a89f3`, `94b46fa36038fe012a814a63f3207f8464d7c91e`, `e9dd580d5005dbeb37b03ffbf0375063e94e954b`.
2. **Retraction check:** `ev-r4-errata.md:L24` and `L72` explicitly retract and supersede the erroneous `"nonexistent in repository (git log --all returns zero matches)"` phrasing in `analyst-validation-evidence.md` §4 `INT-CAND-1` (`L312`) and confirm both commits exist. Also verified `ev-r3` `evaluation-and-licenses.md:L20` indeed conflates `b7e298e4... / fa0331f6...`, while `report-v1` `sec-07:L125` and `app-a:L25` already cite `4567ccd6...`.
3. **`ev-r3` immutability & all 6 carried-forward files:** `git diff --stat e9dd580d5005dbeb37b03ffbf0375063e94e954b..HEAD -- documentation/technical-report/releases/v1.0.0/evidence/` is **empty**. Independently recomputed byte counts, git blob SHAs at `e9dd580d`, and SHA-256 digests — **6/6 exact matches**:
   - `dkgm-and-provenance-audit.md`: `13,295` B | `d04e7115cdf4bdd30fccdaea11f32e32139cb760` | `f8a40bb815e135526ffb6c16aa3148ed17fddc903b3d96414c1a175118f5f4c1`
   - `evaluation-and-licenses.md`: `25,334` B | `5b0f2acb5a64fb36b7aea3acff3e21d57a78d7fb` | `bf1567b7af7d105aac4f2f9ad9311f6e463a8552e0d57b92b5d5ad2c92390b38`
   - `evidence-packet.md`: `19,529` B | `b80bd3c7018fd88e3485d8d993a77656b5285244` | `6d1ea94457c722e475adf0a58fadf8bca5df49794ce53cc1658d94e2f58a0047`
   - `github-issues-and-ci-evidence.md`: `12,867` B | `f254c31e40d258c0de75610fc4c32f7292edc141` | `a351e5d1e62b377fe5cff6a4c8c840c724df4d2120e42e25629ce2d7fc18fb08`
   - `references-verified.bib`: `18,978` B | `92919b75cbd57e3d332bd84ec2a45857f9a016fc` | `3c3afcf191d2c1383eefd14a9b49768aee485651a2625304149d954ab4e95cbf` (`35` `@` entries; byte-identical to `final/references.bib`)
   - `spec-rule-matrix.md`: `27,536` B | `94af4eb7a4ad4d802eb2ca45a198208a6e95e4df` | `7197a89716cb3efe702aa142c440a35ea9e2078f72f3c1a91c6f2cac105e2a01`
4. **Companion metadata checks:** `analyst-validation-evidence.md` SHA-256 = `8a2a85c92766332822d540dbedf9cef078b198700bb540112824b5b6fe037dad` (exact match). `report-v1` PDF = `63` pp., `993,664` B, SHA-256 = `05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae` (exact match via `pdfinfo` + Python `hashlib`). `external-reviews/report-v1/deepreview-01/METADATA.md:L12` confirms the preserved unavailable DeepReview input-fingerprint boundary.

### 1.2 `diff -u` Audit (`final/sections/` vs. `versions/report-v2/drafts/`)
- **`sec-07-evaluation-examples.tex` (4 hunks, exact authorized scope):**
  - `L141` (`DR01-23`): `(\code{ev:issue36-evaluation})` → `\autocite{ev:issue36-evaluation}` (valid key in `references.bib`).
  - `L238` (`DR01-23`): *"three Adviser gap categories"* → *"three unavailability categories defined in the evaluation protocol"*.
  - `L253` (`INT-04`): *"the Project Owner accepted the owner-forwarded independent Documentation Reviewer `OK`"* → *"the project owner accepted an independent documentation review finding of `OK` for `\sha{d925831b}` (both prior findings resolved; verified from the owner-forwarded review record)"* — explicitly preserves owner-forwarded boundary.
  - `L287` (`DR01-21` Option A): adds `\textbf{Unexercised delivery modes.}` paragraph disclosing `0/11` PR #72 configs (`9 sidecar`, `2 none`), `0/26` `OWL2DLProfile` checks, `--dkgm-vocabulary embed` (`10 import`, `1 none`), and pre-implementation `tests/coverage.md` L16330/L16370 probes against `DKGM 0.1.4` only.
- **`sec-08-limitations-validity.tex` (5 hunks, exact authorized scope, 1 defect found):**
  - `L10` (`DR01-20` + `INT-02`): replaces contradicted text with 3-tier breakdown (`4` mereological + `4` RD-17 partially axiomatized + `7` unaxiomatized = 15). **Technical axiomatization details verified accurate** against `relation_axioms.py`, `relations.py`, and `dkgm.py`; **however, calling them *"The 15 recognized relation stereotypes"* is factually wrong** — see Finding **`BW3-REV-01`** below.
  - `L11` (`DR01-22`): splits `restrictedTo` omission from `DK-GEN-06–07` and attributes it to `DK-CLS-01` (RD-22) and `DK-HO-04` (verified against `v1.0.0:transformation-specification.md` `L383`, `L412`, `L719–727`, `L997`).
  - `L12` (`DR01-07` pointer): adds atemporal/snapshot OWL 2 boundary bullet pointing to `\cref{subsec:bg-disjointness}` (verified `sec-02` draft `L131–132` sits inside `\label{subsec:bg-disjointness}`).
  - `L15` (`DR01-11` pointer): adds `«type»` `DK-CLS-03` disjointness-risk bullet pointing to `\cref{subsec:map-cls}` (verified `sec-04` draft `L135` sits inside `\label{subsec:map-cls}` and matches `v1.0.0:src/ontouml_directkg/classifiers.py:L16,L191–200`).
  - `L27`, `L32` (`DR01-23`): *"during Phase~2 evidence auditing"* → *"during evidence verification for this report"*; *"earlier Architect discussions"* → *"earlier design discussions"*.
  - `L60` (`DR01-21` Table 33): explicitly adds default `--provenance embedded` (`0/11 configs; 0/26 checks`) and `--dkgm-vocabulary embed` (`0/11; 0/26`) *"were not tested in PR #72"*.
- **`app-a-provenance-licenses.tex` (2 hunks, exact authorized scope):**
  - `L134` (`DR01-23`): *"Per owner decision `D-06`,"* → *"To respect third-party licensing while preserving traceability,"*.
  - `L148` (`DR01-23`): *"In accordance with owner decision `D-03` and"* → *"For transparency regarding automated assistance, and consistent with"*.
  - `L151` (`R2-D06`): appends 1 factual sentence describing `report-v2` revision informed by `report-v1-deepreview-01`, explicitly preserving the unavailable service submission receipt / input fingerprint boundary and stating *"(without implying external publication approval or repository merge)"*. Leaves contextually defined workflow role names in `L151` intact per `feedback-disposition.md`.
  - **Hex-token integrity (`app-a` `v1` vs. `v2`):** programmatically verified identical ordered lists for **142/142** tokens matching `\b[0-9a-f]{12,64}\b`, **157/157** tokens matching `\b[0-9a-f]{7,64}\b`, and **12/12** `\sha{...}` macros.
  - **Deferred Editor items untouched:** `DR01-24` lines (`42, 58, 60, 62, 88, 90, 92, 103, 107, 109, 111, 115, 117, 121` — `---` count = `21` unchanged) and `INT-06` (`L140` `oliveira2022rose`) are byte-identical to `report-v1`.

### 1.3 Technical Claim Verification Against `v1.0.0`
- **Relation stereotypes (`sec-08:L10` vs. `source.py`, `relations.py`, `relation_axioms.py`, `dkgm.py`, `transformation-specification.md`):**
  - `src/ontouml_directkg/source.py:L34–39` defines **`_RELATION_STEREOTYPES` with 19 recognized stereotypes**: `material`, `derivation`, `comparative`, `mediation`, `characterization`, `externalDependence`, `componentOf`, `memberOf`, `subCollectionOf`, `subQuantityOf`, `instantiation`, `termination`, `participational`, `participation`, `historicalDependence`, `creation`, `manifestation`, `bringsAbout`, `triggers`.
  - Tier (i) 4 mereological (`componentOf`, `memberOf`, `subCollectionOf`, `subQuantityOf`): `DKGM_PROPERTIES` (`dkgm.py:L12`) → `rdfs:subPropertyOf dkgm:<stereotype>` + ungated `owl:AsymmetricProperty` (`relations.py:L531–535`), in `_REJECTED_DATATYPE_STEREOTYPES` (`relations.py:L19–22`), no `WARNING:UNMAPPED_RELATION_STEREOTYPE`. **Verified.**
  - Tier (ii) 4 RD-17 partially axiomatized (`characterization`, `externalDependence`, `mediation`, `participational`): `_CHARACTERISTICS` (`relation_axioms.py:L14–19`) gated by `primary not in non_simple` (`L41–42`); `owl:propertyDisjointWith` between aligned `characterization` and `externalDependence` sharing a single explicit `mode`/`quality` endpoint (`L45–60`, resolved via `expressions.resolve(...)`, gated on both primaries not in `non_simple`); in `_REJECTED_DATATYPE_STEREOTYPES`; emit `WARNING:UNMAPPED_RELATION_STEREOTYPE` (`relations.py:L536–550`). **Verified.**
  - Tier (iii) 7 unaxiomatized (`historicalDependence`, `participation`, `creation`, `termination`, `manifestation`, `bringsAbout`, `triggers`): no stereotype-specific OWL property-characteristic axioms; not in `_REJECTED_DATATYPE_STEREOTYPES` (may map to `owl:ObjectProperty` or `owl:DatatypeProperty`); emit `WARNING:UNMAPPED_RELATION_STEREOTYPE` (`relations.py:L536–550`). **Verified.**
  - Remaining 4 recognized stereotypes **omitted from the `"15 recognized"` claim:** `material`, `comparative`, `derivation`, `instantiation`.
- **`DR01-21` PR #72 JSON + `tests/coverage.md`:**
  - `documentation/verification/v1.0.0-example-revalidation/artifact-inventory.json`: `11` configurations → `--provenance`: `9` `sidecar`, `2` `none`, **`0` `embedded`**; `--dkgm-vocabulary`: `10` default `import`, `1` `none`, **`0` `embed`**.
  - `profile-results.json`: `26` checks → **`0/26`** exercise `--provenance embedded` or `--dkgm-vocabulary embed`.
  - `git show v1.0.0:tests/coverage.md` (`nl -ba`): lines `16330` and `16370` document pre-implementation OWL API `4.5.29` `OWL2DLProfile` checks using `embedded`/`embed` modes pinned to `vocabulary/versioned/dkgm-vocabulary-v0.1.4.ttl` only. **Verified.**

### 1.4 Cross-References, Citations & Workflow-ID Hygiene
- `sec-07`: `19/19` `\cref` targets resolve (`14` `\label{...}` + `5` `listings` `label={lst:...}`); `44/44` `\autocite` keys resolve in `references.bib` (`35` keys); `0` raw cite-key prefixes; `0` stray workflow IDs/terms.
- `sec-08`: `16/16` `\cref` targets resolve; `15/15` `\autocite` keys resolve; `0` raw cite-key prefixes; `0` stray workflow IDs/terms.
- `app-a`: `4/4` `\cref` targets resolve; `23/23` `\autocite` keys resolve; `0` raw cite-key prefixes; `1` expected contextually defined `Project Owner` inside `L151` AI-assistance disclosure.

---

## 2. Findings

### Finding `BW3-REV-01` — Material Factual Inaccuracy in Recognized Relation-Stereotype Count (`sec-08`)
- **Severity:** **Material** (blocks `sec-08` acceptance and overall `B-W3` verdict).
- **Location:** `documentation/technical-report/releases/v1.0.0/versions/report-v2/drafts/sec-08-limitations-validity.tex:L10`.
- **Affected Criterion:** Technical accuracy against pinned `v1.0.0` implementation and cross-section terminology consistency (`DR01-20` + `INT-02`).
- **Evidence:** Line 10 opens:
  > `\item \textbf{Relation-stereotype tiers and residual-semantics annotations:} The 15 recognized relation stereotypes fall into three distinct axiomatization tiers (\ruleid{DK-REL-01}, \ruleid{DK-REL-19}):`
  In `v1.0.0:src/ontouml_directkg/source.py:L34–39`, `_RELATION_STEREOTYPES` contains **19** recognized relation stereotypes, not **15**. The omitted 4 are `material`, `comparative`, `derivation`, and `instantiation` (handled separately under `DK-REL-05/07/08`, `DK-REL-18`, and `DK-INS-01–03`). Saying *"The 15 recognized relation stereotypes"* is factually inaccurate and inconsistent with `sec-06:L113`, where "recognized class/relation stereotypes" refers to the full `require-known` set.
- **Required Correction:** Reword the lead-in of `sec-08:L10` to accurately distinguish the 15 stereotypes covered by the three tiers from the full set of 19 recognized relation stereotypes — e.g.:
  > *"Excluding the four recognized relation stereotypes governed by dedicated structural or discard rules (\stereo{material}, \stereo{comparative}, \stereo{derivation}, and \stereo{instantiation}; \ruleid{DK-REL-05}, \ruleid{DK-REL-07}--\code{08}, \ruleid{DK-REL-18}, \ruleid{DK-INS-01}--\code{03}), the remaining 15 of the 19 recognized relation stereotypes fall into three distinct axiomatization tiers (\ruleid{DK-REL-01}, \ruleid{DK-REL-19}):"*
- **Recipient:** **Technical Writer** (targeted fix to `sec-08:L10` only), followed by targeted independent re-review of `sec-08` before integration. *(Do not modify `ev-r4-errata.md`, `sec-07`, or `app-a`.)*

---

## 3. Non-Blocking Observations & Verification Boundaries
1. **Non-blocking note (`app-a:L151` tense):** The `R2-D06` sentence states `report-v2` *"was produced through ... and renewed owner approval of the exact revised manuscript"*. That phrasing is accurate for the **packaged `report-v2` deliverable**; actual renewed Owner approval remains required at Phase 6.5 before packaging/release.
2. **Non-blocking note (`ev-r4-errata.md`):** No changes requested. Note that `ev-r4-errata.md` table header `L28` says *"Author/Commit Timestamp (UTC)"*, and both `%ai` and `%ci` are indeed identical UTC for both table rows (`fa0331f6`, `4567ccd6`); `b7e298e4` in the footnote uses `+0100` (`13:50:43 UTC`).
3. **Verification boundaries:** No new `OWL2DLProfile` runs, reasoner executions, live HTTP/DOI probes, or LaTeX PDF compilation were performed (per Phase 6.4 read-only scope and `R2-D03` = Option A). Visual layout of `DR01-24` and `INT-06` remains deferred to the Phase 6.5 Editor pass and final PDF review.

---

## 4. Verdict, Dependencies & Routing
- **Overall Verdict (`TR-v1.0.0-R2-P6.4-REV-BW3-EV`):** **`NOT OK`**
- **Accepted / Reusable as-is (no re-edit needed):**
  - `B-EV`: `ev-r4-errata.md` (`4a07ef491ba41f3b5e369299840b3f3c6e06c1ef`) — **`OK`**
  - `sec-07-evaluation-examples.tex` (`4a07ef491ba41f3b5e369299840b3f3c6e06c1ef`) — **`OK`**
  - `app-a-provenance-licenses.tex` (`4a07ef491ba41f3b5e369299840b3f3c6e06c1ef`) — **`OK`**
- **Action Required Before Integration:**
  1. **Technical Writer** fixes **`BW3-REV-01`** in `sec-08-limitations-validity.tex:L10` (`15` → `15 of the 19`, naming the 4 excluded stereotypes).
  2. **Report Reviewer** performs targeted re-review of the revised `sec-08` commit before `sec-08` is cleared for `B-W4` ripple audit and Phase 6.5 `B-ED` integration.
- **Next Recipients:** Technical Writer (`BW3-REV-01` fix in `sec-08`) → Owner (forwarding & tracking). No plan revision or Architect/Analyst action is required.
