# Targeted Re-Review (`r2`) — `BW3-REV-01` in `sec-08` — `TR-v1.0.0-R2-P6.4-REV-BW3-R2`

| Field | Record |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-R2-P6.4-REV-BW3-R2` (Phase 6.4b targeted `r2` re-review) |
| **Role** | Independent Report Reviewer (strictly read-only) |
| **Date** | `2026-12-21` |
| **Owner-Approved Plan / Disposition** | `r2-plan-r2` / `feedback-disposition.md` (`9798db2642a6da14139731144745b6544bec4cb8`) |
| **Software Baseline** | Tag `v1.0.0` → **`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`** |
| **Prior Review** | `review-bw3-ev-r1.md` (`4a07ef491ba41f3b5e369299840b3f3c6e06c1ef` — Finding `BW3-REV-01` in `sec-08:L10`) |
| **Reviewed Revision** | Commit **`1749f774c43fc6b8a73359a19708a4d3ce71ef97`** (`HEAD`; diff vs. `4a07ef491ba41f3b5e369299840b3f3c6e06c1ef`) |
| **Reviewed Artifact** | `documentation/technical-report/releases/v1.0.0/versions/report-v2/drafts/sec-08-limitations-validity.tex` *(plus byte-identity check on `sec-07`, `app-a`, `ev-r4-errata.md`)* |
| **Working-Tree Check** | `git status --short` → **empty** |

## Verification Summary
1. **Exact Diff (`4a07ef49..1749f774`):** Single-line edit at `sec-08-limitations-validity.tex:L10` replacing *"The 15 recognized relation stereotypes fall into..."* with:
   > *"Excluding the four recognized relation stereotypes governed by dedicated structural or discard rules (`\stereo{material}`, `\stereo{comparative}`, `\stereo{derivation}`, and `\stereo{instantiation}`; `\ruleid{DK-REL-05}`, `\ruleid{DK-REL-07}--\code{08}`, `\ruleid{DK-REL-18}`, `\ruleid{DK-INS-01}--\code{03}`), the remaining 15 of the 19 recognized relation stereotypes fall into three distinct axiomatization tiers (`\ruleid{DK-REL-01}`, `\ruleid{DK-REL-19}`):"*
   Zero other lines in `sec-08` were modified.
2. **Primary-Source Partition Check (`v1.0.0:src/ontouml_directkg/source.py:L34–39`):** Programmatically verified `_RELATION_STEREOTYPES` contains exactly **19** entries, and `{excluded (4)} ⊔ {tier i (4)} ⊔ {tier ii (4)} ⊔ {tier iii (7)}` is a **pairwise-disjoint, exact partition of all 19** recognized relation stereotypes.
3. **Rule-Citation Check (`v1.0.0:documentation/specification/transformation-specification.md`):**
   - `DK-REL-05` (`L1971`) — Material relation naming
   - `DK-REL-07` (`L1997`) — Material-property-chain modes and construction (`RD-17 / ODI-CONTROLS`)
   - `DK-REL-08` (`L2097`) — Transformation-time use of material derivations (`RD-16 / RD-17`)
   - `DK-REL-18` (`L2352`) — Quality-grounded comparative derivations (`RD-17 / RD-02`)
   - `DK-INS-01`–`03` (`L2635`, `L2647`, `L2667`) — Instantiation canonical representation, deliberately discarded association data, no reconciliation
   All cited rules match the four excluded stereotypes accurately; LaTeX macros (`\stereo{}`, `\ruleid{}`, `\code{}`) follow repository conventions with zero regressions.
4. **Carried-Forward Artifact Identity (`4a07ef49..1749f774`):** `git diff` confirms **zero bytes changed** in:
   - `versions/report-v2/drafts/sec-07-evaluation-examples.tex`
   - `versions/report-v2/drafts/app-a-provenance-licenses.tex`
   - `versions/report-v2/evidence/ev-r4-errata.md`
   Prior `OK` acceptances from `review-bw3-ev-r1.md` carry forward unchanged.

## Disposition of Prior Findings
- **`BW3-REV-01`:** **RESOLVED** (verified against `v1.0.0:source.py:L34–39` and `transformation-specification.md`).
- **New material findings:** **None.**
- **Accepted revisions cleared for `B-W4` ripple audit & Phase 6.5 `B-ED` integration:**
  - `ev-r4-errata.md` (`1749f774c43fc6b8a73359a19708a4d3ce71ef97`, byte-identical to `4a07ef491ba41f3b5e369299840b3f3c6e06c1ef`)
  - `sec-07-evaluation-examples.tex` (`1749f774c43fc6b8a73359a19708a4d3ce71ef97`, byte-identical to `4a07ef491ba41f3b5e369299840b3f3c6e06c1ef`)
  - `sec-08-limitations-validity.tex` (`1749f774c43fc6b8a73359a19708a4d3ce71ef97`)
  - `app-a-provenance-licenses.tex` (`1749f774c43fc6b8a73359a19708a4d3ce71ef97`, byte-identical to `4a07ef491ba41f3b5e369299840b3f3c6e06c1ef`)

## Next Recipients
- **Technical Writer** (for gated `B-W4`: `sec-00` + `sec-09` ripple audit once `B-W1`/`B-W2` are also `OK`) and **LaTeX Editor** (Phase 6.5 `B-ED` integration after all modified fragments hold `OK`).
- **Owner** (forwarding & tracking).

**Non-blocking carry-forward notes:** `app-a:L151` past-tense *"renewed owner approval"* presupposes actual Phase 6.5 Owner approval before packaging; no PDF build, HTTP probes, or new `OWL2DLProfile` runs were executed (per Phase 6.4 read-only scope and `R2-D03` Option A).

**Verdict (`B-W3` + `B-EV` acceptance):** **`OK`**
