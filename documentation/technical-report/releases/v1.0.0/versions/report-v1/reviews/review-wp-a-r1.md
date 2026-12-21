# Independent Section Review — `WP-A` (`r1`: Sections 1 & 2)

## Review Metadata & Verdict

| Field | Value |
| --- | --- |
| **Target Assignment** | `WP-A` (`r1`): Sections 1 & 2 |
| **Owner-Approved Plan** | `plan-r2` (`2b7536f39bf3081980b046ed68fea026143ba1a8`: `plan/report-plan.md`, `plan/handoff-writers.md`) |
| **Evidence Revision Inspected** | `ev-r3` (`e9dd580d5005dbeb37b03ffbf0375063e94e954b`: `evidence/evidence-packet.md`, `evidence/dkgm-and-provenance-audit.md`, `evidence/github-issues-and-ci-evidence.md`, `evidence/references-verified.bib`) |
| **Reviewed Drafts Revision** | `800de0e6376650eba1bae2150ab331422ae0ab41` |
| **Reviewed Artifact Locations** | `documentation/technical-report/releases/v1.0.0/drafts/sec-01-introduction.tex` (62 lines; blob `3369a736e4851b35feeee6ce800448ff577afaf4`; SHA-256 `c17969043416b40d68032e43b2d49c980ac900a16b7b2f17bf32c4a14bfde191`)<br>`documentation/technical-report/releases/v1.0.0/drafts/sec-02-background-related-work.tex` (132 lines; blob `86e8f91c68769cd3c9e7854979a00c6108fd6f11`; SHA-256 `3b71fb91f2e793e17638f2b338e59bf883f357b67ce7f3301915d8ab9407b427`) |
| **Software Baseline** | Tag `v1.0.0` → full commit SHA `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5` *(verified via `git rev-parse --verify v1.0.0^{commit}`)* |
| **Verdict** | **`NOT OK`** |
| **Next Recipient(s)** | **Technical Writer (`WP-A`)** *(no `ev-r3` correction required; optional Owner confirmation only if the Owner explicitly wants `CORE`/`NEMO` named in the independence disclaimer — see Finding 3)* |

---

## Independent Verification Performed

All checks were executed strictly read-only against the pinned Git commits (`v1.0.0`, `plan-r2`, `ev-r3`, and drafts `800de0e6...`):

1. **SHAs & Integrity:** Verified exact commit SHAs for `v1.0.0` (`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`), `plan-r2`, `ev-r3`, and `800de0e6...`. Computed Git blob SHAs and SHA-256 digests for both draft fragments.
2. **Primary `v1.0.0` Source Verification:** Inspected `README.md`, `CITATION.cff`, `pyproject.toml`, `documentation/specification/transformation-specification.md` (header date `2026-12-14`, 3,869 lines, 113 contiguous `DK-*` rules across 13 families, §2.1, §3.2, `DK-CLS-03`–`04`, `DK-GEN-09`/`11`, `DK-IRI-09`, `DK-REL-07`–`08`), `src/ontouml_directkg/metadata.py` (7 fields), `src/ontouml_directkg/` (22 `.py` modules), `vocabulary/latest/dkgm-vocabulary.ttl` (`versionInfo "0.1.5"`, `CC BY 4.0`), `documentation/site/directkg-and-gufo.md`, and `documentation/site/assets/images/directkg-gufo-disjointness.svg` (SHA-256 `8ff2c0eb76c8d17dae06f48b93fb4c0ec215685340ce1279eab865949cc3b547`). Also verified `app-a-provenance-licenses.tex` L51 & L108 records that exact SVG digest and Apache-2.0 attribution, and checked `sec-04-transformation-mapping.tex` L3 & L27 for `DK-DIAG` delegation.
3. **Listings Fidelity:** Programmatically compared `lst:bg-gufo-relator` and `lst:bg-directkg-relator` against `documentation/site/directkg-and-gufo.md` (`v1.0.0`):
   - `lst:bg-gufo-relator`: **exact verbatim match** to the `ontouml-js` `0.4.1`/`0.5.0` normalized excerpt.
   - `lst:bg-directkg-relator`: **exact verbatim match** to the two `0.0.0.dev1` normalized excerpts joined only by the clearly marked comment `# Optional axiom emitted only in chain-enabled modes (DK-REL-07/08):`.
   - Both listings explicitly disclose `ontouml-js` `0.4.1`/`0.5.0` (`createObjectProperty=true`, `createInverses=false`) and DirectKG `0.0.0.dev1` vs. post-release `v1.0.0` wheel captures (`ev:pr72-revalidation`).
4. **Bibliography & Citations:** Parsed all 22 unique cited keys (`ev:pr72-revalidation`, `lit:almeida2026gufo`, `lit:barcelos2013ontouml2owl`, `lit:barcelos2022catalog`, `lit:fair2016`, `lit:gufo`, `lit:guizzardi2005ufo`, `lit:ontouml-js`, `lit:ontouml-models`, `spec:directkg-2026-12-14`, `std:dcmi-terms`, `std:dwbp`, `std:ontouml-vp-0.5.3`, `std:owl2-syntax`, `std:prov-o`, `std:rdf11-concepts`, `std:rdf11-turtle`, `std:rfc3987`, `std:rfc5646`, `std:spdx`, `sw:directkg-v1.0.0`, `vocab:dkgm-0.1.5`). **0 missing keys** in `references-verified.bib`. Separate DKGM citation (`vocab:dkgm-0.1.5`, CC BY 4.0) is consistently maintained.
5. **Authorship, AI Disclosure, DOI & Neutrality Checks:**
   - Single author (`Pedro Paulo Favato Barcelos`, ORCID `https://orcid.org/0000-0003-2736-7817`, website `https://w3id.org/pedropaulofb`), **no fabricated affiliation** (`D-02`).
   - AI-assistance disclosure (`D-03`) accurately reflects `README.md` (`OpenAI Codex` through ChatGPT and `Google Antigravity`) and the multi-agent report workflow.
   - Zenodo DOIs (`10.5281/zenodo.25256683` version, `10.5281/zenodo.25256682` concept) are properly qualified as recorded in repository metadata (Issue `#17`, PR `#70`) without claiming live HTTP resolution.
   - Tag vs. post-release separation (`ev:pr72-revalidation`) is explicit.
   - Conceptual comparison in §2 (`tab:bg-comparison`, `subsec:bg-related`, `subsec:bg-disjointness`) is neutral with no unsupported empirical superiority claims.
6. **LaTeX Authoring Contract Checks:** Both files are `\input`-ready (no `\documentclass`, `\usepackage`, `\begin{document}`, `\end{document}`, `\bibliography`, `\minted`), use `\autocite`/`\textcite`, `\cref`/`\Cref` (no hardcoded section/table/figure numbers), `booktabs` tables without vertical rules, approved label prefixes, shared semantic macros, listing lines ≤ 80 chars, clean escaping (0 unescaped `_`/`#`/`$`/`%` outside Turtle comment), and consistent American English (0 British spelling hits). Cross-ref `sec:conclusion` is expectedly unresolved until `WP-E` is drafted.

---

## Numbered Findings (Blocking `OK`)

### Finding 1 — Inaccurate DCMI Metadata Terms claim (`dcterms:created` & `dcterms:identifier`)
- **Location:** `sec-02-background-related-work.tex`, line 20.
- **Affected Criterion:** Technical accuracy against pinned `v1.0.0` specification and implementation.
- **Evidence:** The draft states:
  > *"Ontology-level metadata reuses DCMI Metadata Terms~\autocite{std:dcmi-terms} (such as \curie{dcterms:description}, \curie{dcterms:identifier}, \curie{dcterms:created}, and \curie{dcterms:license})."*
  
  Against `v1.0.0`:
  - `git grep -n 'created' v1.0.0 -- src/ontouml_directkg/ documentation/specification/transformation-specification.md` returns **zero** occurrences of `dcterms:created`. DirectKG does **not** emit `dcterms:created` for generated ontologies (`dcterms:created` appears in the independently authored `DKGM 0.1.5` vocabulary metadata, not in converter output).
  - `dcterms:identifier` is **element-level** traceability metadata (`DK-IRI-09`, emitted on generated resources under `--iri-strategy name`), not ontology-level metadata.
  - Per `src/ontouml_directkg/metadata.py` (`DK-GEN-09`) and `DK-LBL-02`, DirectKG's ontology-level `dcterms:*` properties are `dcterms:title`, `dcterms:contributor`, `dcterms:source`, `dcterms:license`, and `dcterms:description` (with `dcterms:isFormatOf` used in provenance sidecars).
- **Required Correction:** Replace the parenthetical examples so ontology-level `dcterms:*` terms reflect those actually emitted by DirectKG (e.g., `dcterms:title`, `dcterms:contributor`, `dcterms:source`, `dcterms:license`, and `dcterms:description`), and either mention `dcterms:identifier` separately as element-level source-ID metadata (`DK-IRI-09`) or omit `dcterms:created` (noting it only if specifically attributing it to `DKGM` vocabulary metadata).
- **Recipient:** Technical Writer (`WP-A`).

### Finding 2 — Imprecise `DK-CLS-03` / `DK-CLS-04` attribution for `:Person` and `:Employment`
- **Location:** `sec-02-background-related-work.tex`, line 74 (and line 79 figure caption).
- **Affected Criterion:** Normative rule accuracy (`transformation-specification.md` `DK-CLS-03`–`04`).
- **Evidence:** Line 74 states:
  > *"...instead, rules \ruleid{DK-CLS-03} and \ruleid{DK-CLS-04} emit a direct pairwise \curie{owl:disjointWith} axiom between \curie{:Person} and \curie{:Employment} because both originate from distinct ultimate sortals (never using \curie{owl:AllDisjointClasses})."*
  
  Per `transformation-specification.md` L739–L762 at `v1.0.0`:
  - `DK-CLS-03` (*Ultimate-sortal disjointness*) covers `{collective, kind, mode, quality, quantity, relator, type}` — any two distinct generated classes directly carrying stereotypes in that set, *including* two classes carrying the same stereotype.
  - `DK-CLS-04` (*Cross-group disjointness*) handles disjointness **across** Groups 1–4. Both `kind` (`:Person`) and `relator` (`:Employment`) lie in the **same** group (Group 4), so `DK-CLS-04` does *not* generate disjointness between them; rather, the **shared pairwise serialization requirement** (pairwise `owl:disjointWith`, never `owl:AllDisjointClasses`) is stated immediately below `DK-CLS-04` and governs both rules.
- **Required Correction:** Clarify in line 74 (and line 79 caption if needed) that **`DK-CLS-03`** requires disjointness between `:Person` (`«kind»`) and `:Employment` (`«relator»`) as distinct classes carrying ultimate-sortal stereotypes, serialized using pairwise `owl:disjointWith` (never `owl:AllDisjointClasses`) under the shared serialization rule below `DK-CLS-04` (which governs both `DK-CLS-03` and cross-group `DK-CLS-04`).
- **Recipient:** Technical Writer (`WP-A`).

### Finding 3 — Ungrounded `CORE` / `NEMO` names in independence disclaimer
- **Location:** `sec-01-introduction.tex`, line 19.
- **Affected Criterion:** Traceability to pinned `v1.0.0` repository metadata and `plan-r2` (`handoff-writers.md` §2.1).
- **Evidence:** Line 19 states:
  > *"It is \emph{not} an official OntoUML, CORE, or NEMO project, tool, or implementation, and it is not sponsored, endorsed, or certified by the OntoUML maintainers."*
  
  `README.md` (`v1.0.0` L103), `CITATION.cff`, and `plan-r2` disclaim only official **OntoUML** status/endorsement (`git grep -n -E 'CORE|NEMO' v1.0.0 -- README.md CITATION.cff documentation/site/ documentation/specification/` returns no hits). Neither `CORE` nor `NEMO` is expanded or defined in §1 (and `CORE` also refers to `Copyright (c) 2022 CORE` for `oliveira2022rose` in Appendix A).
- **Required Correction:** Remove `CORE, or NEMO` so the disclaimer matches `README.md` (`v1.0.0`) and `plan-r2` verbatim (*"not an official OntoUML project, tool, or implementation"*), **unless** the Project Owner explicitly directs retaining them (with full names defined).
- **Recipient:** Technical Writer (`WP-A`) *(Owner input only if retaining `CORE`/`NEMO` is desired)*.

### Finding 4 — Cross-section inconsistency on where `DK-DIAG-01`–`19` are detailed
- **Location:** `sec-01-introduction.tex`, line 29 and line 52 (`tab:intro-roadmap`).
- **Affected Criterion:** Internal consistency across modular sections (`sec-04` L3 & L27; `plan-r2`).
- **Evidence:** Line 52 describes `sec:transformation-mapping` as *"Rule-indexed synthesis of `DK-GEN` through `DK-CONF` (113 normative rules) with minimal illustrative examples"*, and line 29 points only to `\cref{sec:transformation-mapping,sec:dkgm}` for all 113 rules. In `sec-04-transformation-mapping.tex` (L3, L27), `sec:transformation-mapping` indexes all 13 families (113 rules) in `tab:map-rule-families` and synthesizes **94** mapping/IRI/compatibility rules, while delegating the **19** diagnostic rules (`DK-DIAG-01`–`19`) to `\cref{sec:architecture}`.
- **Required Correction:** Update line 29 to cite `\cref{sec:transformation-mapping,sec:dkgm,sec:architecture}` for the 113 rules, and revise `tab:intro-roadmap` line 52 to note that §4 indexes all 113 rules and synthesizes 94 rules (`DK-DIAG-01`–`19` are detailed in `\cref{sec:architecture}`).
- **Recipient:** Technical Writer (`WP-A`).

### Finding 5 — Ontological precision on `type` and `role`/`phase` under `lit:guizzardi2005ufo`
- **Location:** `sec-02-background-related-work.tex`, line 7.
- **Affected Criterion:** Scientific precision and citation support (`lit:guizzardi2005ufo` vs. `spec:directkg-2026-12-14` `DK-CLS-03`).
- **Evidence:** Line 7 cites `lit:guizzardi2005ufo` and states:
  > *"ultimate sortals such as `kind`, `collective`, `quantity`, `relator`, `quality`, `mode`, and `type` establish distinct identity principles and ontological categories, whereas anti-rigid specializations such as `role` and `phase` capture contingent or intrinsic classification conditions."*
  
  Two small precision issues: (a) `type` (higher-order/powertype stereotype) belongs to DirectKG's `DK-CLS-03` ultimate-sortal set (`spec:directkg-2026-12-14`), not Guizzardi's 2005 dissertation taxonomy, and `relator`/`quality`/`mode` are moment/aspect categories rather than substantial identity-providing kinds in classic UFO; (b) *both* `role` and `phase` are contingent (anti-rigid), differing in **relational (extrinsic)** (`role`) versus **intrinsic** (`phase`) classification conditions.
- **Required Correction:** Distinguish DirectKG's 7-stereotype `DK-CLS-03` ultimate-sortal set (or cite `spec:directkg-2026-12-14` when listing `type`), and change *"contingent or intrinsic"* to *"contingent relational (role) or intrinsic (phase)"*.
- **Recipient:** Technical Writer (`WP-A`).

### Finding 6 — Terminology precision: `"unavailable test cases"` vs. D05 coverage cases
- **Location:** `sec-01-introduction.tex`, line 32.
- **Affected Criterion:** Clarity and precision relative to `ev-r3` (`E-027`, `E-033`).
- **Evidence:** Line 32 refers to *"unavailable test cases"*, which could be confused with software unit tests (`pytest` had 0 unavailable tests; 444 skipped were intentionally isolated release-tooling tests). The 50 unavailable items are D05 empirical coverage cases (`E-033`).
- **Required Correction:** Change *"unavailable test cases"* to *"unavailable D05 coverage cases"* (or *"unavailable evaluation coverage cases"*).
- **Recipient:** Technical Writer (`WP-A`).

---

## Non-Blocking Verification Boundaries & Notes for Phase 4

- **PDF compilation deferred:** Per `D-07`, standalone fragment compilation, visual inspection of converted `assets/figures/directkg-gufo-disjointness.pdf`, and macro robustness inside `lstlisting` captions (`\code{}`, `\flag{}`, `\directkg{}`) are deferred to Phase 4 integration by the LaTeX Editor.
- **Cross-reference to `sec:conclusion`:** Unresolved solely because `WP-E` (`sec-00-abstract.tex`, `sec-09-conclusion.tex`) is strictly gated until §§1–8 receive independent `OK`.
- **External live resolution & gUFO file parsing:** Consistent with `ev-r3`, live HTTP resolution of Zenodo DOIs / W3ID redirects and online re-parsing of the external gUFO ontology file were not performed during this review; both caveats are already honestly disclosed in `sec-01` L15 footnote and `sec-02` L74 footnote.

## Rationale & Next Steps

The drafts are well-structured, balanced, faithful to the approved `plan-r2` scope and `ev-r3` evidence packet, verbatim-accurate on the normalized gUFO/DirectKG Turtle listings, and compliant with the LaTeX authoring contract, AI disclosure (`D-03`), authorship (`D-02`), and separate DKGM citation rules. However, Findings 1–2 represent factual/normative inaccuracies against the pinned `v1.0.0` source and specification, and Findings 3–6 are concise precision/traceability defects that must be corrected before `WP-A` can be accepted.

**Next step:** Route Findings 1–6 to **Technical Writer (`WP-A`)** for targeted revision (`r2`), followed by independent re-review of the updated `WP-A` revision. No `ev-r3` changes are needed. Dependencies: `WP-E` remains gated until `WP-A` (along with `WP-B`–`WP-D`) receives `OK`.
