# Independent Section Review — `WP-B` (`r1`: Sections 3 & 4)

## Review Metadata
- **Assignment:** Independent section review of `WP-B` (`r1`)
- **Owner-approved scope & plan revision:** `plan-r2` (`2b7536f39bf3081980b046ed68fea026143ba1a8`: `plan/report-plan.md`, `plan/handoff-writers.md`)
- **Reviewed artifact revision:** commit `800de0e6376650eba1bae2150ab331422ae0ab41`
  - `documentation/technical-report/releases/v1.0.0/drafts/sec-03-design-scope.tex` (`136` lines, SHA-256: `06d73d695d9d8bc0fb2640a9e5879a2fcdc1a9d790d191cd749d19f6cea8e747`)
  - `documentation/technical-report/releases/v1.0.0/drafts/sec-04-transformation-mapping.tex` (`435` lines, SHA-256: `dba5ae5ce755cdb9029b822aca15ebeaa5727d0e130720fa21dfe03a011fede2`)
- **Evidence revision inspected:** `ev-r3` (`e9dd580d5005dbeb37b03ffbf0375063e94e954b`, `evidence/references-verified.bib` — 35 verified entries)
- **Software baseline verified:** tag `v1.0.0` → commit `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`
- **Normative specification blob verified:** `v1.0.0:documentation/specification/transformation-specification.md` → blob `1525dcb45bb5582733a3a5791cb5a170d570949c` (`3,869` lines, `554,628` bytes)
- **Other repository sources inspected at `v1.0.0`:**
  - `src/ontouml_directkg/dkgm.py`
  - `vocabulary/versioned/dkgm-vocabulary-v0.1.1.ttl` and `vocabulary/versioned/dkgm-vocabulary-v0.1.5.ttl`
  - `documentation/verification/binary-relation-example/output.ttl`
- **Review disposition:** **`NOT OK`**

---

## Rationale
`sec-03-design-scope.tex` (`r1`) passes all normative, citation, and LaTeX-contract checks with zero material defects. However, `sec-04-transformation-mapping.tex` (`r1`) contains **one direct normative contradiction** (`DK-INV-10`, claiming fallback/collision diagnostics are emitted when the specification explicitly forbids adding diagnostics solely for those steps), **one material normative misstatement** (`DK-IRI-09`, omitting the `--iri-strategy name` condition and generated named inverses), and **two targeted accuracy defects** (`DK-GEN-10` output-file checksum scope and `DK-PROP-02`/`DK-PROP-06` summary accuracy). These require correction by the Technical Writer and independent re-review of `WP-B` (`r2`) prior to integrating §4.

---

## Verification Performed & Boundaries

### Verified Independently
1. **Git SHAs & line counts:** Confirmed `v1.0.0` (`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`), spec blob (`1525dcb45bb5582733a3a5791cb5a170d570949c`), `3,869` lines, `plan-r2` (`2b7536f3...`), `ev-r3` (`e9dd580d...`), and drafts commit (`800de0e6...`).
2. **Rule inventory & gap check (Python regex scan over pinned spec):** Confirmed **113 contiguously numbered `DK-*` rules** across **13 families**, **zero numbering gaps**, matching `tab:map-rule-families` exactly (`DK-GEN` 12 in §5, `DK-CLS` 11 in §6, `DK-HO` 4 in §7, `DK-ATT` 4 in §8, `DK-DAT` 5 in §8, `DK-PROP` 6 in §9, `DK-LBL` 2 in §9, `DK-REL` 20 in §10, `DK-INV` 12 in §11, `DK-INS` 3 in §12, `DK-IRI` 10 in §13, `DK-DIAG` 19 in §14, `DK-CONF` 5 in §16; total = `94` in §4 + `19` `DK-DIAG` in §6 = `113`).
3. **Spot-checks against normative specification clauses:**
   - **§3 (`sec-03`):** Six design goals (§3.1); file-only input & `str | os.PathLike[str]` & `UNPROCESSABLE_DOCUMENT` (§3.2, RD-05); VP plugin `0.5.3` baseline; bounded language enrichment (RD-27/RD-01); simplified lexical regex `^[a-zA-Z]+(?:-[a-zA-Z0-9]+)*$` vs RFC 5646 / `C1`; exact Boolean flags per element type; sole Turtle serialization (RD-04); OWL 2 profile boundary (no general DL/EL/QL/RL guarantee); semantic-validation boundary, RD-11 `5..2`, RD-02 Alt A `DUPLICATE_SOURCE_ID`; §4 terminology table (`tab:scope-terms`); §15 canonical outcomes, policies, modes, defaults, and severities (`tab:scope-enums`). All verified accurate.
   - **`DK-GEN-04`:** Confirmed `dkgm.py` docstring pins `DKGM 0.1.1` (`vocab:dkgm-0.1.1`, 0 `owl:AnnotationProperty` declarations, 4 `owl:ObjectProperty` + 3 `owl:propertyChainAxiom`), while `vocabulary/versioned/dkgm-vocabulary-v0.1.5.ttl` (`vocab:dkgm-0.1.5`) has exactly **14** `owl:AnnotationProperty` declarations (`dcterms:bibliographicCitation`, `dcterms:created`, `dcterms:creator`, `dcterms:description`, `dcterms:license`, `dcterms:modified`, `dcterms:title`, `vann:preferredNamespacePrefix`, `vann:preferredNamespaceUri`, `skos:definition`, `skos:example`, `skos:scopeNote`, `dcat:keyword`, `dcat:landingPage`). Both separate BibTeX citations (`vocab:dkgm-0.1.1`, `vocab:dkgm-0.1.5`) are properly distinguished.
   - **`DK-GEN-09`:** Confirmed 7-field `metadata.yaml` whitelist and `mod:acronym` (`https://w3id.org/mod#acronym`), plus external `title` supplementing `Project.name`.
   - **`DK-CLS-03..04`:** Python set-equality check confirmed exact match for all **7** ultimate sortals (`collective`, `kind`, `mode`, `quality`, `quantity`, `relator`, `type`) and all **4** stereotype groups (Group 4 has all **16** exact names). Confirmed pairwise `owl:disjointWith` and prohibition on `owl:AllDisjointClasses`.
   - **`DK-CLS-05`, `DK-CLS-08`, `DK-CLS-10..11`:** Verified `Class.order` comment rule, singleton complete reverse subclass + `DK-DIAG-14`, and enumeration closure matrix.
   - **`DK-HO-01..04`:** Verified OWL 2 punning, categorizer rule, powertype explicit materialization, and no-reconciliation/`restrictedTo` omission rule.
   - **`DK-ATT-01..04` & `DK-DAT-01..05`:** Python set-equality check confirmed exact match for all **10** VP built-in names (`boolean`, `byte`, `char`, `double`, `float`, `int`, `long`, `short`, `string`, `void`) and exact **9-entry** primitive registry (`char -> xsd:string`, etc.).
   - **`DK-LBL-01..02`:** Verified `^[a-zA-Z]+(?:-[a-zA-Z0-9]+)*$` matches RDF 1.1 Turtle `LANGTAG` (so `a` and `en-a` pass lexically) and is not a full BCP 47 / IANA validator; `C1` places RFC 5646 well-formedness on the provider/caller.
   - **`DK-REL-01..20`:** Python set-equality check confirmed all **8** object-only stereotypes (`componentOf`, `memberOf`, `subCollectionOf`, `subQuantityOf`, `characterization`, `mediation`, `participational`, `externalDependence`). Verified **5** RD-17 additions (`characterization`, `mediation`, `participational` asymmetry; `externalDependence` irreflexivity; `characterization`–`externalDependence` disjointness) and per-axiom OWL 2 DL simplicity gate; verified `DK-REL-04` names (`componentOf`/`hasComponent`, `externallyDependsOn`) and `--no-stereotype-relation-naming`; verified `DK-REL-07` modes and `DK-REL-19` mereological bridges.
   - **`DK-INV-01..09, 11..12`:** Verified 4 `--inverse-properties` modes (`all`, `informed`, `named`, `none`), eligibility, domain/range swap, `DK-INV-06` fallback, `DK-INV-07` source precedence, `DK-INV-08` collision skipping, `DK-INV-09` source-end ID basis, `DK-INV-11` multilingual scope, `DK-INV-12` (`RD-12`) explicit inverse specialization. *(See Finding 1 for `DK-INV-10`.)*
   - **`DK-INS-01..03`:** Verified canonical `rdf:type` target, consolidated discard warning without reproducing discarded values, malformed `properties` structural error (`DK-DIAG-03`), and no reconciliation.
   - **`DK-IRI-01..08, 10`:** Verified `C11` exact derived `dkgm` ontology IRI rejection (CLI exit code `2`; slash-delimited `.../dkgm/` not rejected by `C11`), `DK-IRI-05` injective escaping (`_xHH`, `id_`), `DK-IRI-06` target/source end IDs, `DK-IRI-07` `_1.._N` collision rounds and `INTERNAL_TRANSFORMATION_FAILURE`, `DK-IRI-08` (`RD-09`), `DK-IRI-10`. *(See Finding 2 for `DK-IRI-09`.)*
   - **`DK-CONF-01..05`:** Verified determinism boundary, identity preservation, strategy separation, testing boundary, and Issue `#68` non-binding forward-compatibility note.
4. **Illustrative listings & `ev:issue27-binary`:**
   - `lst:map-ho-punning` (`sec-04:169–176`): Explicitly marked illustrative/non-normative; faithful to `DK-HO-01..03`; syntactically valid RDF 1.1 Turtle fragment (standard prefixes `:`, `owl:`, `rdfs:` omitted for brevity).
   - `lst:map-rel-qualified` (`sec-04:271–296`): Explicitly marked illustrative/non-normative; matches `ev:issue27-binary` (`documentation/verification/binary-relation-example/output.ttl`) faithfully for `:employee`, `:worksFor`, `:Organization`, `:Person`, `owl:inverseOf`, `owl:minQualifiedCardinality`, `owl:maxQualifiedCardinality`, and `owl:onClass` (omitting `@prefix`, `dcterms:identifier`, `rdfs:comment`, and class declarations as a focused fragment); syntactically valid RDF 1.1 Turtle fragment.
5. **Bibliography, cross-references & LaTeX authoring contract:**
   - All **10** keys cited in `sec-03` and **11** keys cited in `sec-04` exist in `ev-r3:evidence/references-verified.bib` (`0` missing).
   - Separate DKGM citations (`vocab:dkgm-0.1.5` and `vocab:dkgm-0.1.1`) verified in both text and BibTeX.
   - No invented guarantees (explicitly disclaims general OWL 2 DL conformance and OntoUML semantic validation).
   - `\input`-ready fragments: no `\documentclass`, `\usepackage`, `\begin{document}`, `\end{document}`, `\bibliography`, or `minted`; `\autocite`/`\textcite` and `\cref`/`\Cref` used consistently; no hardcoded report section/table/figure numbers; `booktabs` + `tabularx` without vertical rules; listing lines all `<= 80` chars; `\$` properly escaped in regex prose; all shared semantic macros follow the contract; **0** UK spelling hits (consistent American English).
   - Cross-WP labels (`sec:architecture`, `sec:background`, `sec:dkgm`, `sec:evaluation`, `fig:bg-directkg-gufo-disjointness`, `app:quick-reference`) all exist in the other `800de0e` drafts; `0` duplicate labels across all drafts.

### Verification Boundaries (Non-blocking)
- **PDF compilation / layout / overfull-box inspection:** Deferred to Phase 4 integration per `D-07` (no `pdflatex`+`biber` build executed in this section review).
- **Automated Turtle parser:** `rdflib` is not installed in the review environment; Turtle syntax of the two short illustrative fragments (`lst:map-ho-punning`, `lst:map-rel-qualified`) was verified manually token-by-token against RDF 1.1 Turtle grammar (balanced brackets, proper `;`/`,`/`.` punctuation, valid typed literal `"1"^^xsd:nonNegativeInteger`, valid prefixed names assuming omitted standard prefix declarations).

---

## Numbered Findings (Blocking — `NOT OK`)

### Finding 1 — Direct Normative Contradiction in `DK-INV-10` Summary
- **Location:** `documentation/technical-report/releases/v1.0.0/drafts/sec-04-transformation-mapping.tex:357` (`tab:map-dk-inv`)
- **Affected criterion:** Technical/normative fidelity to the pinned `v1.0.0` specification (`DK-INV-10`).
- **Evidence:** The draft states:
  > `\ruleid{DK-INV-10} & Guarantee deterministic inverse naming and emit applicable collision/fallback diagnostics.`
  However, `v1.0.0:documentation/specification/transformation-specification.md` (`DK-INV-10`, lines 2593–2595; diagnostic matrix line 3053) mandates:
  > `When informed or named intentionally omits an inverse, DirectKG MUST emit no warning, information message, or element-level report entry.`
  > `DirectKG MUST NOT introduce an additional diagnostic solely because the structural role fallback under DK-INV-06, inverse-domain qualification, or numeric allocation under DK-INV-08 is used. Existing missing-name, input, and other independently applicable diagnostics remain required under their established conditions.`
- **Required correction:** Revise the `DK-INV-10` row to state that changing inverse mode may alter generated inverse IRIs (never source-backed IRIs), intentional omission under `informed`/`named` is silent, and no *additional* diagnostic is emitted solely for `DK-INV-06` fallback, inverse-domain qualification, or `DK-INV-08` numeric allocation (while preserving independently applicable diagnostics).
- **Recipient:** Technical Writer

### Finding 2 — Material Strategy-Condition and Scope Omission in `DK-IRI-09` Summary
- **Location:** `documentation/technical-report/releases/v1.0.0/drafts/sec-04-transformation-mapping.tex:410` (`tab:map-dk-iri`)
- **Affected criterion:** Technical/normative fidelity to the pinned `v1.0.0` specification (`DK-IRI-09`).
- **Evidence:** The draft states:
  > `\ruleid{DK-IRI-09} & Emit \curie{dcterms:identifier} source-ID annotations on source-backed resources (using designated end IDs for relations); \flag{--omit-identifiers} suppresses them under \code{name} strategy and is a no-op under \code{id} strategy.`
  This omits two normative facts from `DK-IRI-09` (spec lines 2915–2938):
  1. `dcterms:identifier` RD-28 annotations are emitted by default **only under `--iri-strategy name`** (under `--iri-strategy id`, DirectKG MUST NOT emit them solely for RD-28 traceability — which is why `--omit-identifiers` is a no-op under `id`).
  2. The table of designated source identifiers (spec line 2923) also covers **named inverse properties** (generated *auxiliary* resources, not source-backed), using the source association-end ID.
- **Required correction:** Revise the `DK-IRI-09` row to specify that RD-28 `dcterms:identifier` annotations are emitted by default **only under `name` strategy** on eligible generated resources (including generated named inverses via their source association-end ID, and primary relations via their target-end ID), are omitted by default under `id` strategy, and that `--omit-identifiers` suppresses them under `name` and is a no-op under `id`.
- **Recipient:** Technical Writer

### Finding 3 — Overbroad Output-Checksum Scope in `DK-GEN-10` Prose
- **Location:** `documentation/technical-report/releases/v1.0.0/drafts/sec-04-transformation-mapping.tex:96` (`\paragraph{Execution provenance}`)
- **Affected criterion:** Technical/normative fidelity to the pinned `v1.0.0` specification (`DK-GEN-10`).
- **Evidence:** The draft states unconditionally:
  > `... and SHA-256 checksums (\curie{spdx:Checksum} \autocite{std:spdx}) over exact serialized input/output bytes using PROV-O \autocite{std:prov-o}.`
  Per `DK-GEN-10` (spec lines 528 and 550):
  > `Concrete output-file information—including its filename, serialization format, and content digest—MUST be described only in sidecar mode. Embedded provenance MUST describe the generated ontology and transformation without representing the containing serialization file as an external artifact describing itself.`
- **Required correction:** Clarify that SHA-256 checksums cover exact input bytes in both provenance modes, while the concrete output-file entity and its SHA-256 digest are recorded **only in `sidecar` mode** (excluded from `embedded` provenance).
- **Recipient:** Technical Writer

### Finding 4 — Minor Normative Scope Inaccuracies in `DK-PROP-02` and `DK-PROP-06` Summaries
- **Location:** `documentation/technical-report/releases/v1.0.0/drafts/sec-04-transformation-mapping.tex:222, 226` (`tab:map-dk-prop-lbl`)
- **Affected criterion:** Technical/normative fidelity to the pinned `v1.0.0` specification (`DK-PROP-02`, `DK-PROP-06`).
- **Evidence:**
  1. Line 222 (`DK-PROP-02`): states *"qualify attribute local names by owning class and relation local names by source/target context where required to preserve readable disambiguation."* Spec `DK-PROP-02` (lines 1270–1274) qualifies **colliding** source-backed properties as `<propertyName>_<ownerOrSourceName>` (owning class for attributes, **source classifier** for relations — not "source/target context").
  2. Line 226 (`DK-PROP-06`): states *"Preserve `begin`/`end` property stereotypes on association ends as comments on the primary relation property (RD-18), independently of named-inverse generation."* Spec `DK-PROP-06` (lines 1408–1412) also preserves `begin`/`end` on **supported attributes** (annotated on the attribute's generated property).
- **Required correction:** Align `DK-PROP-02` to "qualify colliding source-backed property local names by owning class (attributes) or source classifier (relations) as `<propertyName>_<ownerOrSourceName>`" and add supported attributes to `DK-PROP-06`.
- **Recipient:** Technical Writer

---

## Non-blocking Editorial Notes (Optional Polish in `r2`)
1. `sec-04-transformation-mapping.tex:118` (`DK-CLS-07`): Align the index variable (`$\ge 2$ distinct specifics $B_1,\dots,B_k$` matching `$(B_1 \dots B_k)$` rather than $B_i$ then $B_k$).
2. `sec-04-transformation-mapping.tex:258` (`DK-REL-20`): Optionally note that for complete singleton relation sets of `owl:ObjectProperty` relations, `DK-REL-20` also emits the reverse named-inverse `rdfs:subPropertyOf` when both named inverses are generated (spec line 2615).
3. `sec-04-transformation-mapping.tex:169, 271`: During Phase 4 LaTeX integration, confirm `cleveref` resolves `label={lst:...}` inside `\begin{lstlisting}` options properly as `Listing N`. (Also optionally note in prose that standard Turtle prefix declarations are omitted in illustrative fragments for brevity.)

---

## Dependencies & Routing
- **No owner/plan decision or evidence correction is required** — all verified facts come directly from the pinned `v1.0.0` spec (`1525dcb4...`) and `ev-r3`.
- **Next recipient:** **Technical Writer** to apply Findings 1–4 in `sec-04-transformation-mapping.tex` (`r2`). `sec-03-design-scope.tex` (`r1`, SHA-256 `06d73d69...`) has **zero findings** and may remain unchanged (if untouched, its verification carries forward directly).
- **Re-review gate:** Submit `WP-B` (`r2`) back to the **Report Reviewer** for independent re-review before integrating §4 into the final report.
