# Independent Re-Review — `WP-B` (`r2`: Section 4 revised; Section 3 unchanged)

## Review Metadata
- **Assignment:** Independent section re-review of `WP-B` (`r2`)
- **Owner-approved scope & plan revision:** `plan-r2` (`2b7536f39bf3081980b046ed68fea026143ba1a8`: `plan/report-plan.md`, `plan/handoff-writers.md`)
- **Prior review:** `reviews/review-wp-b-r1.md` (commit `800de0e6376650eba1bae2150ab331422ae0ab41`; verdict `NOT OK`, Findings F1–F4 + 2 polish notes)
- **Reviewed artifact revision (`r2`):** commit `4b9ad656aefa932545206a56848ba71173dc46a4`
  - `documentation/technical-report/releases/v1.0.0/drafts/sec-03-design-scope.tex` *(unchanged from `r1`)*
    - Git blob SHA: `e0bfb5c2deb3b21d3a89670ebba107fb74139f0e`
    - SHA-256: `06d73d695d9d8bc0fb2640a9e5879a2fcdc1a9d790d191cd749d19f6cea8e747` (`136` lines, `19,733` bytes)
  - `documentation/technical-report/releases/v1.0.0/drafts/sec-04-transformation-mapping.tex` *(revised)*
    - Git blob SHA: `cee1955c058567820bfab6a491fd613228d39f01`
    - SHA-256: `7bf17dfa894507ae674ee0578d9b763375e88cb994d35c87672c245c4b004175` (`435` lines, `48,819` bytes)
- **Evidence revision inspected:** `ev-r3` (`e9dd580d5005dbeb37b03ffbf0375063e94e954b`, `evidence/references-verified.bib`)
- **Software baseline verified:** tag `v1.0.0` → commit `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`
- **Normative specification blob verified:** `v1.0.0:documentation/specification/transformation-specification.md` → blob `1525dcb45bb5582733a3a5791cb5a170d570949c` (`3,869` lines)
- **Review disposition:** **`OK`**

---

## Rationale
All four blocking findings (F1–F4) and both optional polish notes from `reviews/review-wp-b-r1.md` have been resolved faithfully in `sec-04-transformation-mapping.tex` (`r2`, blob `cee1955c058567820bfab6a491fd613228d39f01`) with zero regressions introduced. `sec-03-design-scope.tex` is byte-identical to `r1` (`git diff` empty), so its prior clean verification carries forward directly. `WP-B` (`r2`) is accepted for Phase 4 integration.

---

## Verification of Prior Findings & Polish Notes

Diff inspected: `git diff 800de0e6376650eba1bae2150ab331422ae0ab41..4b9ad656aefa932545206a56848ba71173dc46a4` (7 single-line hunks in `sec-04-transformation-mapping.tex`; 0 hunks in `sec-03-design-scope.tex`).

| Prior Item | Location (`sec-04`) | Status | Verification against `v1.0.0` Spec |
| :--- | :--- | :--- | :--- |
| **F1 — `DK-INV-10` contradiction** | Line 357 (`tab:map-dk-inv`) | **Resolved** | Accurately states that changing inverse mode (or an inverse-facing role name) may alter generated inverse IRIs but never source-backed IRIs; intentional omission under `informed`/`named` is silent; and no *additional* diagnostic is emitted solely for `DK-INV-06` fallback, inverse-domain qualification, or `DK-INV-08` numeric allocation (preserving independently applicable diagnostics). Matches spec lines 2589–2595. |
| **F2 — `DK-IRI-09` strategy & scope** | Line 410 (`tab:map-dk-iri`) | **Resolved** | Accurately states that RD-28 `dcterms:identifier` annotations are emitted by default *only under `name` strategy* on eligible generated resources (classes/datatypes, literals, attributes, primary relations via target-end ID, and generated named inverses via source-end ID), omitted by default under `id` strategy, and that `--omit-identifiers` suppresses them under `name` and is a no-op under `id`. Matches spec lines 2915–2943. |
| **F3 — `DK-GEN-10` checksum scope** | Line 96 (`\paragraph{Execution provenance}`) | **Resolved** | Clarifies that input-file SHA-256 digests cover exact bytes read in both `embedded` and `sidecar` modes, while the concrete output-file entity (filename, serialization format, and SHA-256 digest over final serialized ontology bytes) is recorded *only* in `sidecar` mode and excluded from `embedded` provenance. Matches spec lines 528, 550, and 585. |
| **F4a — `DK-PROP-02` qualification** | Line 222 (`tab:map-dk-prop-lbl`) | **Resolved** | Correctly specifies qualifying *colliding* source-backed property local names by owning class (attributes) or source classifier (relations) as `<propertyName>_<ownerOrSourceName>`, reusing the `DK-IRI-04` fallback candidate when the qualifier has no usable normalized name. Matches spec lines 1270–1282. |
| **F4b — `DK-PROP-06` attributes** | Line 226 (`tab:map-dk-prop-lbl`) | **Resolved** | Correctly includes both supported attributes (on the attribute's generated property) and association ends (on the primary relation property, independently of named-inverse generation) as English `rdfs:comment` annotations (RD-18). Matches spec lines 1404–1414. |
| **Polish 1 — `DK-CLS-07` index** | Line 118 (`tab:map-dk-cls`) | **Resolved** | Aligned `$B_1,\dots,B_k$` with `$(B_1 \dots B_k)$`. |
| **Polish 2 — `DK-REL-20` inverse** | Line 258 (`tab:map-dk-rel`) | **Resolved** | Added reverse named-inverse `rdfs:subPropertyOf` for `owl:ObjectProperty` relations when both named inverses are generated (matches spec line 2615). |

---

## Regression & Contract Checks (`sec-04` `r2` & `sec-03` unchanged)
- **`sec-03-design-scope.tex` unchanged:** Verified empty diff between `800de0e` and `4b9ad65`; SHA-256 matches `r1` (`06d73d695d9d8bc0fb2640a9e5879a2fcdc1a9d790d191cd749d19f6cea8e747`).
- **BibTeX keys:** All **11** cited keys in `sec-04` remain present in `ev-r3:evidence/references-verified.bib` (`0` missing). Separate DKGM citations (`vocab:dkgm-0.1.1`, `vocab:dkgm-0.1.5`) preserved unchanged.
- **LaTeX authoring contract:** Zero forbidden commands (`\documentclass`, `\usepackage`, `\begin{document}`, `\end{document}`, `\bibliography`, `\addbibresource`, `minted`); brace balance = `0` (`open - close`); zero UK spelling hits; all lines clean (`L234` contains the intentionally escaped `\$` in the regex literal from `r1`).
- **No new issues introduced** by any of the 7 modified lines.

---

## Non-blocking Verification Boundaries
- **PDF compilation, layout, `cleveref` resolution on `lstlisting` labels (`lst:map-ho-punning`, `lst:map-rel-qualified`), and `T1` font-encoding rendering of `<`/`>` in `\code{...}`:** Deferred to Phase 4 integration build per `D-07`.
- **Automated Turtle parser:** `rdflib` not installed in the review environment; both illustrative Turtle fragments are unchanged from `r1` where they were verified manually token-by-token against RDF 1.1 Turtle syntax.

---

## Accepted Revisions & Next Recipient
- **Accepted `WP-B` (`r2`) revisions for integration handoff:**
  - `sec-03-design-scope.tex` — blob `e0bfb5c2deb3b21d3a89670ebba107fb74139f0e`, SHA-256 `06d73d695d9d8bc0fb2640a9e5879a2fcdc1a9d790d191cd749d19f6cea8e747` (`r1` acceptance carried forward)
  - `sec-04-transformation-mapping.tex` — blob `cee1955c058567820bfab6a491fd613228d39f01`, SHA-256 `7bf17dfa894507ae674ee0578d9b763375e88cb994d35c87672c245c4b004175`
- **Next recipient(s):** **Technical Writer** (integration / `WP-E` eligibility once all §§1–8 hold `OK`) and **LaTeX Editor** (Phase 4 integration, noting `T1` encoding and `cleveref`+`lstlisting` checks during compilation).
