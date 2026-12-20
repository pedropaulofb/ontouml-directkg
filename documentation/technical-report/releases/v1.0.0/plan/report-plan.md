# Technical Report Plan — OntoUML DirectKG `v1.0.0`

| Field | Value |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-P1-PLAN` |
| **Status** | `PENDING OWNER APPROVAL` |
| **Plan Revision** | `plan-r1` *(Git commit SHA to be recorded upon owner-authorized commit; mutable working-tree draft until committed)* |
| **Artifact Location** | `documentation/technical-report/releases/v1.0.0/plan/report-plan.md` |
| **Repository** | `https://github.com/pedropaulofb/ontouml-directkg` (active branch: `technical-report/v1.0.0`, HEAD `4b4efe111f7f27c8350855c6d67a04e752df38a0`) |
| **Software Baseline** | Release tag `v1.0.0` — full commit SHA `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5` *(verified via `git rev-parse v1.0.0^{}`)* |
| **Normative Spec Baseline** | `documentation/specification/transformation-specification.md` (Consolidated `2026-12-14`, Git blob SHA `1525dcb45bb5582733a3a5791cb5a170d570949c`) |
| **Open Design Issues** | `documentation/specification/open-design-issues.md` (Git blob SHA `146678e026ff1414562817ce7aa002c75735cc17`; no open design issues) |
| **DKGM Vocabulary (Latest at `v1.0.0`)** | `0.1.5` (`https://w3id.org/directkg/vocab/dkgm/0.1.5`, CC BY 4.0, blob `c28be2480f9728c5f1e1df500282f9c0e9f9b07c`, SHA-256 `56510626ce6946e30918ebf503d2967df17542257654be1a203dffacb6fbfb3c`) |
| **DKGM Embedded-Core Reference** | `0.1.1` (`https://w3id.org/directkg/vocab/dkgm/0.1.1`, blob `b8f66ab08a1d33b77efcfa8b0f5b0bd0b274e87c`; identical logical core: 4 properties + 3 chains) |
| **Role** | Report Architect (planning only; does not draft report prose, produce/approve empirical findings, approve this plan, or alter project artifacts) |
| **Approval Rule** | Submission or silence is **not** approval. Downstream production MUST NOT start until the Project Owner records explicit `OK`. |

---

## 1. Objectives, Audience, Scope, Baseline, and Provisional Publication Format

### 1.1 Objectives and Intended Contribution
Produce a comprehensive, coherent, evidence-driven, independently reviewed English-language LaTeX technical report describing **OntoUML DirectKG `v1.0.0`** — an independently developed open-source Python library and command-line interface (CLI) that transforms supported OntoUML conceptual models (Visual Paradigm plugin `0.5.3`-style JSON exports with bounded language enrichment) into lightweight, domain-oriented RDF/OWL (Turtle) ontologies with explicit diagnostics and PROV-O provenance.

The report's intended contributions are:
1. A self-contained technical synthesis of DirectKG's **design rationale, scope boundaries, and semantic principles** relative to metamodel-preserving and structural-JSON transformations (without redundantly reproducing the full 3,869-line specification verbatim).
2. A structured exposition of the **transformation mapping rules** (classes, generalizations, higher-order classification/punning, attributes/datatypes, property identity/labels, binary relations, inverse properties, instantiation, IRI generation, diagnostics, and determinism/compatibility) and the independently versioned **DirectKG Mereology Vocabulary (DKGM)**, strictly separating normative requirements from implementation details and observed behavior.
3. A descriptive overview of the **`v1.0.0` software architecture, public API, CLI, packaging, provenance, and artifact-delivery model**.
4. A traceable synthesis of **`v1.0.0` verification evidence, worked examples, and bounded real-world model evaluation** (including OWL 2 DL profile findings and diagnostic recovery behavior), explicitly distinguishing pinned `v1.0.0` artifacts from post-release `v1.0.0` package revalidation.
5. An honest accounting of **limitations, deliberate omissions, compatibility boundaries, and threats to validity**.

### 1.2 Target Audience
- **Primary:** Ontology engineers, conceptual modelers (OntoUML/UFO community), semantic web practitioners, and researchers evaluating or consuming DirectKG-generated knowledge graphs.
- **Secondary:** Software developers and research engineers integrating the Python library or CLI, and tool builders designing model-to-RDF/OWL transformations.

### 1.3 Scope and Non-Goals
- **In scope:** OntoUML DirectKG release `v1.0.0` (`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`), its normative specification (`2026-12-14`), bundled DKGM vocabulary (`0.1.5`, with `0.1.1` noted for embedded-core reference), existing test/verification records, post-release published-wheel revalidation (`PR #72` / commit `a2b08d3753dfb975792687c2c454fd69f3bd4075`, Issue `#57`) as explicitly labeled post-release evidence for the unchanged `v1.0.0` software, and verifiable scholarly literature positioning.
- **Non-goals (explicit exclusions):**
  - Reproducing the full normative specification line-by-line or acting as a user tutorial/CLI manual (direct readers to `https://w3id.org/directkg/docs` and the specification).
  - Changing accepted transformation semantics, software, tests, vocabulary, or public documentation.
  - Claiming official OntoUML endorsement, exhaustive OntoUML/UFO Catalog compatibility, OntoUML semantic validation, closed-world SHACL validation, or a general OWL 2 DL profile guarantee for arbitrary inputs.
  - Conducting new head-to-head empirical benchmarks against gUFO, OntoUML JSON to Graph, or OntoUML-to-OWL/SWRL tools unless explicitly authorized by the owner (see **D-04**).

### 1.4 Software Baseline vs. Post-Release Evidence Boundary
Inspection of `git diff --stat v1.0.0..4b4efe111f7f27c8350855c6d67a04e752df38a0` confirms:
- **Zero changes** between `v1.0.0` and branch `HEAD` (`4b4efe111f7f27c8350855c6d67a04e752df38a0`) to `src/`, `vocabulary/`, `CITATION.cff`, `pyproject.toml`, `LICENSE`, `documentation/specification/transformation-specification.md`, `documentation/specification/open-design-issues.md`, or `documentation/specification/test-suite-structure.md`.
- **Changes after `v1.0.0`** are confined to: `examples/` (revalidated/regenerated with published PyPI `1.0.0` wheel in PR `#72`, commit `a2b08d3`), `documentation/verification/v1.0.0-example-revalidation/` (new Issue `#57` record), `documentation/verification/README.md`, minor status/link updates in earlier verification records, `README.md` / `documentation/site/` (PyPI/Zenodo badges in PR `#70`; version-neutral guidance in PR `#74`/`#83`), `documentation/specification/documentation-structure.md` (Issue `#56`), `documentation/technical-report/prompts/` (PR `#77`), `scripts/`, `tests/` (metadata tests + doc links), `.github/workflows/`, and `.pre-commit-config.yaml`.

**Verified discrepancies / nuances requiring explicit handling:**
1. **Example outputs at `v1.0.0` tag vs. `HEAD`:** At tag `v1.0.0`, checked-in `examples/` outputs still recorded `0.0.0.dev1` pre-release executions (where `barcelos2026sex-and-gender` resolved `dkgm` to `0.1.4` with 32 vocabulary-only OWL 2 DL findings). At `HEAD`, PR `#72` regenerated those outputs using the published PyPI `ontouml_directkg-1.0.0-py3-none-any.whl` (70,420 bytes, SHA-256 `4b286e8fe3729c711fbc32134457cb50472e5d3efb3f981ec857b55ec96f29c1`), resolving `dkgm` to `0.1.5` with zero OWL 2 DL findings. The report MUST cite the tag/commit origin of each artifact clearly.
2. **Issue `#57` review-status text drift:** `documentation/verification/v1.0.0-example-revalidation/README.md` (at `HEAD`) states *"Independent Documentation Reviewer acceptance is pending. Issue #57 tracks that decision,"* whereas the PR `#72` merge commit message (`a2b08d3`) states *"Integrate the independently reviewed and owner-accepted example revalidation at `d925831b14a18a66c71374f3b2026728517c4407` after successful applicable CI."* The Research and Evidence Analyst must verify the exact final status of Issue `#57` before the report claims final reviewer acceptance of that record.
3. **DKGM `0.1.1` vs. `0.1.5` reference:** `DK-GEN-04` and the docstring in `src/ontouml_directkg/dkgm.py` name **DKGM `0.1.1`** as the reference artifact for `--dkgm-vocabulary embed` (logical core only: 4 properties + 3 chains, no annotations), while the bundled latest vocabulary at `v1.0.0` is **DKGM `0.1.5`** (which adds metadata/annotations and 14 `owl:AnnotationProperty` declarations without altering the logical core). Both must be distinguished precisely.

### 1.5 Provisional Publication Format *(Owner Decisions Pending)*
Because the publication venue, page budget, authorship list, and AI-use disclosure wording are not yet specified, the plan adopts a **venue-neutral provisional format** (non-blocking for planning):
- **Provisional artifact type:** Standalone technical report / preprint (e.g., arXiv / Zenodo / institutional report).
- **Provisional length target:** 22–32 pages (excluding references/appendices), adjusted once the owner sets a target venue or budget (**D-01**).
- **Provisional authorship & independence notice:** Repository metadata (`CITATION.cff`, `README.md`) records creator **Pedro Paulo Favato Barcelos** (ORCID `0000-0003-2736-7817`) and notes that DirectKG is an *independent* open-source project (not an official OntoUML tool). Final report authorship attribution (**D-02**) and venue-compliant AI-assistance disclosure text (**D-03** — note `README.md` already discloses substantial assistance from OpenAI Codex via ChatGPT and Google Antigravity in software/docs) require explicit owner direction.

---

## 2. Coherent Section Outline

To avoid premature claims and ensure synthesis matches verified content, **Section 0 (Abstract)** and **Section 9 (Conclusion and Future Directions)** are drafted/finalized **only after** Sections 1–8 receive independent `OK`.

| Sec. | Title | Purpose & Core Claims / Questions | Boundaries & Intentional Exclusions | Target Length |
| --- | --- | --- | --- | ---: |
| **0** | **Abstract** *(finalize last)* | Concise summary of problem, DirectKG `v1.0.0` approach, DKGM vocabulary, architecture, key empirical/verification findings, and main limitations. | No unverified claims, no citations absent from body, no new facts. | ~200–250 words |
| **1** | **Introduction and Motivation** | Establish the problem (gap between conceptual OntoUML models and directly usable domain RDF/OWL knowledge graphs), project independence, release `v1.0.0` scope, report contributions, and reading guide. | No detailed rule catalogs or literature comparison tables (defer to §2, §4). | 1.5–2 pp. |
| **2** | **Background and Related Work** | Contextualize OntoUML/UFO, Visual Paradigm plugin `0.5.3` exports, RDF/OWL 2 DL, PROV-O, and related approaches cited in spec §2.1: gUFO, OntoUML JSON to Graph, and *OntoUML-to-OWL/SWRL* (2013), plus verifiable ontology/KG transformation literature. | Position conceptually; do **not** claim empirical superiority over related tools (no comparative benchmark in scope). | 2.5–3.5 pp. |
| **3** | **Design Goals, Scope, and Semantic Boundaries** | Synthesize spec §§3–4: 6 core goals, file-only VP-plugin `0.5.3` input contract (+ bounded language enrichment), output scope (RDF 1.1 Turtle, JSON diagnostics, PROV-O sidecar/embedded), Turtle prefix/presentation policy, OWL profile boundary (no general OWL 2 DL guarantee), semantic-validation boundary, opaque IDs, duplicate IDs, and key terminology table. | Do not duplicate rule-by-rule syntax or CLI flag documentation. | 2–2.5 pp. |
| **4** | **Transformation Mapping Specification Overview** | Concise, authoritative synthesis of spec §§5–13 & §16 grouped cleanly: (4.1) General output model & metadata/provenance (`DK-GEN-01..12`), (4.2) Classes, generalizations & enumerations (`DK-CLS-01..11`), (4.3) Higher-order classification & OWL 2 punning (`DK-HO-01..04`), (4.4) Attributes & datatypes (`DK-ATT-01..04`, `DK-DAT-01..05`), (4.5) Property identity, labels & descriptions (`DK-PROP-01..06`, `DK-LBL-01..02`), (4.6) Primary relations, mereology, derivations/chains & inverses (`DK-REL-*`, `DK-INV-*`), (4.7) Explicit `«instantiation»` (`DK-INS-01..03`), (4.8) IRI generation, collisions & determinism/compatibility (`DK-IRI-01..10`, `DK-CONF-01..05`). Use summary tables and minimal illustrative snippets rather than restating all 3,869 lines. | Refer readers to pinned spec for exhaustive edge-case clauses; mark every rule as *normative* vs. *illustrative example*. | 6–8 pp. |
| **5** | **The DirectKG Mereology Vocabulary (DKGM)** | Document DKGM as an independently versioned, CC BY 4.0 ontology (`https://w3id.org/directkg/vocab/dkgm`): purpose, four generic `owl:ObjectProperty` terms, three `owl:propertyChainAxiom` axioms, deliberate non-transitivity of `componentOf`, non-asymmetry of generic properties, independence from gUFO, version evolution `0.1.0`–`0.1.5` (notably `0.1.5` 14 `owl:AnnotationProperty` declarations and `0.1.1` embedded-core reference), delivery modes (`import`/`embed`/`none`), W3ID PIDs, and separate citation requirement. | Do not conflate DKGM's license/version with the DirectKG software's Apache-2.0 / `1.0.0`. | 2–2.5 pp. |
| **6** | **Software Architecture, Interfaces, and Diagnostics** | Describe `v1.0.0` implementation (`src/ontouml_directkg/`, 22 modules), Python API (`convert()`, `ConversionResult`, etc.) and CLI (`ontouml-directkg`), configuration parity (summarizing §15 controls & exit codes `0`–`7`), input/stereotype policies (`strict`/`tolerant`/`best-effort`; `require-known`/`allow-missing`/`allow-custom`), diagnostic model (`DK-DIAG-01..19`), PROV-O provenance (no `prov:atLocation`, SHA-256 digests, 17 declarations), explicit artifact delivery boundary, packaging (`pyproject.toml`, Python ≥3.12, `rdflib==7.6.0`, `PyYAML==6.0.4`), and release/CI verification structure (documentation site via Zensical + mkdocstrings; W3ID redirect families). | Informative description of `v1.0.0` implementation; do not elevate implementation choices to normative spec rules. | 3–4 pp. |
| **7** | **Verification, Worked Examples, and Empirical Evaluation** | Present **separately labeled** evidence layers: (7.1) Software test suite & compatibility matrix (structure, coverage inventory, GitHub Actions 3-OS × Python 3.12–3.14 matrix — descriptive verification only); (7.2) First-party worked examples (introductory `classes-and-attributes`, ordinary binary relation); (7.3) Real-world OntoUML/UFO Catalog case study (`barcelos2024resiliont`, `oliveira2022rose`, `barcelos2026person-birth`, `barcelos2026sex-and-gender`): D05 selection methodology (8-model pool, 4 selected, 9 runs), static vs. empirically verified coverage (**81/131** cases, 0 failed, 50 unavailable), recovery vs. abort outcomes, cardinality witnesses, source-description migration; (7.4) Post-release `v1.0.0` wheel revalidation (`PR #72` / Issue `#57`) & OWL 2 DL profile checks (DKGM `0.1.4` 32 findings → `0.1.5` 0 findings); (7.5) Reproducibility package & exact digests. | Clearly distinguish pre-release `0.0.0.dev1` runs from post-release `1.0.0` wheel runs; do not extrapolate 4-model findings to all 200+ Catalog models or claim general OWL 2 DL conformance. | 5–6.5 pp. |
| **8** | **Limitations, Open Boundaries, and Threats to Validity** | Synthesize known semantic/mapping omissions (residual-semantics warnings, `restrictedTo`, packages/diagrams, `propertyAssignments`, multi-member relation completeness, non-reconciled `«instantiation»`, repeated-label future compatibility note `DK-CONF-05`), operational boundaries (single Turtle format, unverified historical VP-plugin exporter versions, mutable stable `owl:imports` target across time), `open-design-issues.md` closure status (bounded historical reconciliations), and methodological threats to validity (finite 4-model sample, 50 unavailable D05 cases, pre-existing HRIO extract adaptations, author overlap on 3 of 4 models, no comparative tool benchmark). | Do not propose unapproved changes to accepted semantics as if decided. | 1.5–2 pp. |
| **9** | **Conclusion and Future Directions** *(finalize last)* | Summarize achieved `v1.0.0` state against §3 goals, principal takeaways for practitioners/researchers, and clearly labeled non-normative future directions (e.g., `DK-CONF-05` repeated-label strategy option, broader Catalog/exporter validation, comparative benchmarks). | Introduce no new evidence or unverified claims. | 0.75–1 p. |
| **App. A** | **Artifact Provenance, Checksums, and Third-Party Licenses** | Compact traceability table of pinned SHAs, blob SHAs, PyPI wheel/sdist SHA-256, DKGM `0.1.5`/`0.1.1` hashes, and complete third-party example model attributions/licenses (Apache-2.0, MIT, CC BY 4.0 + HRIO adaptation notes). | Reference/audit convenience; do not copy entire Apache/MIT texts verbatim unless required by venue (link/cite canonical notices per **D-06**). | 1–1.5 pp. |
| **App. B** | **Consolidated Mapping & CLI Quick-Reference Summary** *(optional)* | Concise lookup table mapping spec rule families (`DK-*`) to sections/modules and CLI flags to Python API equivalents (if space permits; omit if redundant with §4/§6). | Must match pinned spec & `v1.0.0` code exactly. | 1–2 pp. |

---

## 3. Evidence Requirements & Third-Party Asset Governance

### 3.1 Section-by-Section Evidence Matrix

| Sec. | Available Evidence (Verified in Repo at `v1.0.0` or `HEAD`) | Evidence Still Needed (Research & Evidence Analyst) |
| --- | --- | --- |
| **1** | `README.md`, `CITATION.cff`, `LICENSE`, `transformation-specification.md` §§1–2 (`v1.0.0` blob `1525dcb4...`), `open-design-issues.md` (`146678e0...`). | Verify scholarly motivation citations (conceptual modeling → KG gap; OntoUML overview papers). Verify Zenodo Concept DOI badge target added post-release if cited (`PR #70`). |
| **2** | `transformation-specification.md` §2.1 & `open-design-issues.md` canonical URLs (`ontouml-vp-plugin` 0.5.3, `ontouml-metamodel`, `ontouml-schema`, `ontouml-js`, `ontouml-models`, OWL 2 Structural Spec, PROV-O, DCMI Terms, SPDX); `documentation/site/directkg-and-gufo.md`. | **Full bibliographic verification** (no invented citations!) for foundational literature: UFO/OntoUML (e.g., Guizzardi et al.), gUFO, OntoUML JSON to Graph, *Automated Transformation from OntoUML to OWL and SWRL* (2013), OntoUML/UFO Catalog, OWL 2 DL, PROV-O, and closely related model-to-OWL/KG approaches. Check `directkg-gufo-disjointness.svg` reuse suitability if referenced. |
| **3** | `transformation-specification.md` §§3–4 (`v1.0.0`), `open-design-issues.md` (`RD-02`/`RD-04`/`RD-27` closure context). | Verify exact wording/status of `ontouml-vp-plugin` `0.5.3` export contract citations and W3C Turtle/OWL 2 specs. |
| **4** | `transformation-specification.md` §§5–13, §16 (`v1.0.0`). | Extract structured rule-family matrix (`DK-GEN`, `DK-CLS`, `DK-HO`, `DK-ATT`, `DK-DAT`, `DK-PROP`, `DK-LBL`, `DK-REL`, `DK-INV`, `DK-INS`, `DK-IRI`, `DK-CONF`); verify all counts/rule IDs directly against blob `1525dcb4...`; verify exact conformance of examples in §4 against `v1.0.0` source/spec (note any discrepancy rather than resolving silently). |
| **5** | `vocabulary/README.md`, `vocabulary/latest/dkgm-vocabulary.ttl` (`0.1.5`), `vocabulary/versioned/dkgm-vocabulary-v0.1.0..0.1.5.ttl`, `src/ontouml_directkg/dkgm.py`, `documentation/verification/annotation-property-declarations.md`, DKGM citations inside `vocabulary/README.md`. | Confirm exact version-by-version changelog `0.1.0`→`0.1.5` from versioned `.ttl` diffs; verify `DKGM 0.1.1` vs `0.1.5` logical-core equivalence; verify live W3ID resolution status **only if** reported (do not assume live reachability without evidence). **Enforce separate BibTeX citation for DKGM!** |
| **6** | `pyproject.toml`, `src/ontouml_directkg/*.py` (22 modules) & `README.md`, `documentation/specification/transformation-specification.md` §§14–15, `documentation/specification/documentation-structure.md` (`v1.0.0`), `documentation/site/reference/persistent-identifiers.md`, `scripts/README.md` (note post-release), `.github/workflows/test-compatibility.yml`. | Extract exact CLI flags, Python public API signatures (`__init__.py` + `conversion.py` + `diagnostics.py` + `delivery.py`), exit codes `0`–`7`, diagnostic core codes (`DK-DIAG-01..19`), and 15 W3ID redirect-rule families from pinned `v1.0.0` files. Confirm whether `provenance.py` emits exactly 17 declarations at `v1.0.0`. |
| **7** | `tests/README.md`, `tests/coverage.md`, `documentation/specification/test-suite-structure.md`; `documentation/verification/binary-relation-example/`, `qualified-data-cardinalities.md`, `qualified-object-cardinalities.md`, `pre-release-example-refresh/`, `real-world-examples/`; **post-release (`HEAD`):** `documentation/verification/v1.0.0-example-revalidation/` (`README.md`, `artifact-inventory.json`, `cardinality-witnesses.csv`, `coverage-matrix.csv`, `profile-results.json`) and regenerated `examples/`. | Verify actual `v1.0.0` GitHub Actions compatibility run outcome (9 jobs: 3 OS × Python 3.12–3.14) and total test count at `v1.0.0` (do **not** rely on the pre-`#54` `10,727` figure in `coverage.md` as the final `v1.0.0` count without verifying!). Verify **Issue `#57`** final reviewer acceptance status (resolving the `README.md` vs PR `#72` commit-message drift). Confirm exact metrics from `artifact-inventory.json`, `coverage-matrix.csv`, `profile-results.json`, and `cardinality-witnesses.csv` (e.g., 512 qualified object + 34 qualified data restrictions, 316 `dcterms:description` values, 81/131 verified). Optionally re-execute checks only if required by owner (**D-04**). |
| **8** | `open-design-issues.md`, `transformation-specification.md` (all residual-semantics warnings & omissions, `DK-CONF-05`), `real-world-examples/evaluation-record.md` (model selection limits, HRIO adaptations, unverified exporter versions), `v1.0.0-example-revalidation/README.md` (profile check boundaries). | Enumerate exact list of the 50 unavailable D05 cases and their gap categories from `coverage-matrix.csv`. Verify author-overlap disclosure across the 4 selected models (Barcelos is co-author on 3 of 4: ResiliOnt, Person Birth, Sex and Gender). |
| **App. A** | `CITATION.cff`, `LICENSE`, `examples/*/README.md`, `examples/*/LICENSE`, `v1.0.0-example-revalidation/artifact-inventory.json`. | Cross-check every SHA-256 hash, blob SHA, URL, and attribution notice verbatim. Resolve **D-06** regarding CC BY 4.0 license-file inclusion / modification statements and Apache/MIT notice reproduction in the report PDF. |

### 3.2 Mandatory Separate Citation Rule for DKGM
Per `README.md`, `vocabulary/README.md`, and the workflow specification, **DKGM MUST be cited separately from the OntoUML DirectKG software** using its own BibTeX entry, version IRI, creator, year, and CC BY 4.0 license:
- Latest bundled at `v1.0.0`: `Barcelos, P. P. F. (2026). DirectKG Mereology Vocabulary, version 0.1.5. https://w3id.org/directkg/vocab/dkgm/0.1.5`
- Embedded-core reference (where specifically referenced): version `0.1.1` (`https://w3id.org/directkg/vocab/dkgm/0.1.1`)
- Historical comparison (where citing pre-release check): version `0.1.4` (`https://w3id.org/directkg/vocab/dkgm/0.1.4`)

### 3.3 Third-Party Models and Assets — Reuse, Attribution & Escalation

| Asset / Example | Source & Publication | License Verified at `v1.0.0` | Standalone `LICENSE` File in Repo? | Required Attribution / Reuse Conditions & Risks |
| --- | --- | --- | --- | --- |
| `barcelos2024resiliont` (ResiliOnt) | OntoUML/UFO Catalog; ER 2024 (`w3id.org/resiliont/git`) | **Apache License 2.0** | Yes (`examples/barcelos2024resiliont/LICENSE`) | Preserve attribution, license notice, and upstream credits to COVER (Sales et al., 2018) and Capabilities Ontology (Calhau et al., 2023). Historical `ontouml-vp-plugin` version unverified. |
| `oliveira2022rose` (ROSE) | OntoUML/UFO Catalog; ER 2022 (`doi:10.1007/978-3-031-17995-2_26`) | **MIT License** (`Copyright (c) 2022 CORE`) | Yes (`examples/oliveira2022rose/LICENSE`) | Preserve copyright and MIT permission notice for inputs, excerpts, and transformed outputs. Note OntoUML/UFO Catalog editorial history (draft/external diagrams removed). Exporter version unverified. |
| `barcelos2026person-birth` (HRIO v2.0.0 extract) | OntoUML/UFO Catalog; SWAT4HCLS 2026 (`doi:10.5281/zenodo.20219613`) | **CC BY 4.0** (linked in `README.md`) | **No** *(linked per `examples/README.md` convention)* | Credit Health-RI Semantic Interoperability Initiative & all 8 listed contributors; link CC BY 4.0, parent HRIO, and Catalog extract; indicate changes (DirectKG transformation). Exporter version unverified. |
| `barcelos2026sex-and-gender` (HRIO v2.1.0 extract) | OntoUML/UFO Catalog; SWAT4HCLS 2026 (`doi:10.5281/zenodo.20219613`) | **CC BY 4.0** (linked in `README.md`) | **No** *(linked per `examples/README.md` convention)* | Same CC BY 4.0 credit/links **plus** explicitly state pre-existing Catalog extract adaptations relative to HRIO v2.1.0 (46 generalization order diffs, 2 class desc/synonym edits, supporting-element adjustments including 3 cleared attribute types). Exporter version unverified. |
| `classes-and-attributes.json` / `binary-relation-example/input.json` | First-party DirectKG repo artifacts | **Apache License 2.0** (root `LICENSE`) | Yes (root `LICENSE`) | Verify no third-party snippets inside `binary-relation-example/input.json` (first-party per `verification-record.md`). |
| `directkg-gufo-disjointness.svg` / logo *(if reused)* | First-party repo assets under `documentation/site/assets/` | **Apache License 2.0** (root `LICENSE`) | Yes (root `LICENSE`) | Confirm author permission / vector conversion quality (`svg` → PDF) before embedding. |

**Escalation:** No blocking copyright prohibition is evident for reproducing *metadata, short Turtle excerpts, and aggregate metrics* under Apache-2.0, MIT, and CC BY 4.0 with proper attribution. However, if the owner intends to reproduce **complete third-party OntoUML diagrams or full serialized files** in a restricted publisher venue (e.g., copyright transfer), confirm license compatibility (**D-06**). Also note that 3 counterfactual Catalog models (`lindeberg2022simple-ontorights`, `pinheiro2024api`, `cheng2026rojm`) had unresolved rights/completeness holds in the Adviser pool and are **excluded** from DirectKG examples and this report.

---

## 4. Writing Assignments, Shared Conventions, and LaTeX Build Contract

### 4.1 Disjoint Writing Assignments & Parallelization
Section drafting is partitioned into disjoint modular files so optional parallel Technical Writer instances never edit the same fragment. **Writer work begins only after owner plan approval AND availability of each section's required evidence packet.**

| Work Package | Files Owned (under `releases/v1.0.0/drafts/`) | Dependencies | Parallelizable? |
| --- | --- | --- | --- |
| **WP-A** (Context & Framing) | `sec-01-introduction.tex`, `sec-02-background-related-work.tex` | Evidence packet for §§1–2 (verified bibliography) | Yes (with WP-B, WP-C, WP-D) |
| **WP-B** (Principles & Mapping) | `sec-03-design-scope.tex`, `sec-04-transformation-mapping.tex` | Evidence packet for §§3–4 (spec rule matrix) | Yes (align glossary/macros with WP-C) |
| **WP-C** (Vocabulary & Architecture) | `sec-05-dkgm-vocabulary.tex`, `sec-06-architecture-interfaces.tex` | Evidence packet for §§5–6 (DKGM diffs, `src/` API/CLI inventory) | Yes (with WP-A, WP-B, WP-D) |
| **WP-D** (Evaluation, Limits & App.) | `sec-07-evaluation-examples.tex`, `sec-08-limitations-validity.tex`, `app-a-provenance-licenses.tex` *(+ optional `app-b-quick-reference.tex`)* | Evidence packet for §§7–8 + App. A (incl. Issue `#57` check & CI run evidence) | Yes (with WP-A, WP-B, WP-C) |
| **WP-E** (Final Synthesis) | `sec-00-abstract.tex`, `sec-09-conclusion.tex` | **Gated:** Requires independent `OK` on **all** of Sections 1–8 | **No** (sequential finalization) |

*Note on LaTeX Editor ownership:* The LaTeX Editor owns `integrated/main.tex`, `integrated/preamble.tex`, `integrated/macros.tex`, `integrated/references.bib`, `integrated/Makefile` (or `latexmkrc`), figure/table polish, build logs, and `final/` packaging.

### 4.2 Shared Terminology & Glossary Rules
All writers MUST use consistent canonical terminology matching `transformation-specification.md` §4:
- **OntoUML DirectKG** (first mention), **DirectKG** (subsequent mentions); package name `ontouml-directkg`; Python import `ontouml_directkg`.
- **DirectKG Mereology Vocabulary** / **DKGM** (never conflate with the converter software or OntoUML metamodel).
- **Transformation outcomes:** `completed`, `completed-with-errors`, `aborted` (always typeset in `\code{...}` or monospace).
- **Input policies:** `strict`, `tolerant` (default), `best-effort`.
- **Stereotype policies:** `require-known`, `allow-missing`, `allow-custom` (default).
- **DKGM delivery modes:** `import` (default), `embed`, `none`.
- **Material-property-chain modes:** `none` (default), `omit-conflicting-constraints`, `preserve-conflicting-constraints`.
- **Provenance modes:** `embedded` (default), `sidecar`, `none`.
- **Severity levels:** `ERROR`, `WARNING`, `INFO` (never invent new diagnostic severities).
- Always distinguish **OntoUML stereotype** (typeset via `\stereo{kind}`, e.g., «kind»), **RDF/OWL term** (prefixed CURIE in monospace, e.g., `owl:Class`, `dkgm:componentOf`), and **JSON field/ID** (monospace).
- Use **British vs. American spelling:** **American English** (`behavior`, `modeling`, `serialization`, `normalize`, `license`) for consistency with `transformation-specification.md` and `README.md`.

### 4.3 LaTeX Authoring and Build Contract
*VM Environment Note:* No TeX distribution (`pdflatex`, `bibtex`, `biber`, `latexmk`) is currently preinstalled on this Linux VM (`apt-get` is available for later build phases). The contract therefore specifies a **standard, widely packaged TeX Live toolchain** with zero exotic packages.

- **Document class (provisional):** `\documentclass[11pt,a4paper]{article}` *(clean, universally supported; easily swapped to `llncs`, `acmart`, or `scrartcl` upon venue decision **D-01**)*.
- **Compilation engine & build tool:** `pdflatex` + `biber` orchestrated by `latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex` (fallback deterministic sequence: `pdflatex` → `biber` → `pdflatex` → `pdflatex`). *Justification:* Universal TeX Live support (`texlive-latex-recommended`, `texlive-latex-extra`, `texlive-bibtex-extra`, `biber`, `latexmk`, `texlive-fonts-recommended`), predictable PDF/A-friendly font embedding, and full UTF-8 / Unicode character handling via `inputenc`/`fontenc` (`T1`) + `biblatex`.
- **Bibliography backend & style:** `biblatex` with `backend=biber`, provisional `style=numeric-comp`, `sorting=none` (or switchable to `authoryear` for venue **D-01**); standard `\parencite{...}` / `\textcite{...}` / `\cite{...}` commands (use `\cite{...}` for numeric style or agree on `\autocite{...}` + `\textcite{...}` so switching numeric ↔ author-year is effortless — **contract: use `\autocite{...}` for parenthetical citations and `\textcite{...}` for textual citations**).
- **BibTeX key convention (lowercase ASCII, no spaces):**
  - Software release: `sw:directkg-v1.0.0`
  - Normative specification: `spec:directkg-2026-12-14` (and `spec:directkg-odi-2026-11-25` for `open-design-issues.md`, `spec:directkg-docstruct` for `documentation-structure.md`)
  - DKGM vocabulary (separate!): `vocab:dkgm-0.1.5`, `vocab:dkgm-0.1.1`, `vocab:dkgm-0.1.4`
  - Third-party example models & datasets: `model:barcelos2024resiliont`, `model:oliveira2022rose`, `model:barcelos2026hrio-person-birth`, `model:barcelos2026hrio-sex-gender` (plus parent dataset `data:hrio-zenodo` if distinct)
  - Standards & external specifications: `std:owl2-syntax`, `std:rdf11-turtle`, `std:prov-o`, `std:dcmi-terms`, `std:spdx`, `std:ontouml-vp-0.5.3`
  - Scholarly literature: `lit:<firstauthor><year><keyword>` (e.g., `lit:guizzardi2005ufo` — illustrative pattern only; **Analyst must verify real bibliographic records before adding any key!**)
  - Verification / archive records: `ev:pr72-revalidation`, `ev:issue36-evaluation`, `ev:issue27-binary`
- **Shared packages (`integrated/preamble.tex`):**
  `[T1]{fontenc}`, `[utf8]{inputenc}`, `lmodern`, `microtype`, `[margin=2.5cm]{geometry}`, `amsmath`, `amssymb`, `booktabs`, `longtable`, `tabularx`, `array`, `multirow`, `graphicx`, `xcolor`, `listings` (with custom `turtle`, `json`, `bash`, `python` styles — avoids `minted` shell-escape dependency!), `tikz` (optional, standard libs only), `enumitem`, `subcaption`, `[backend=biber,style=numeric-comp,doi=true,url=true,isbn=false]{biblatex}`, `[hidelinks]{hyperref}`, `[capitalize,noabbrev]{cleveref}` (loaded **last**), `csquotes`.
- **Shared semantic macros (`integrated/macros.tex`):**
  - `\directkg` → `OntoUML DirectKG`
  - `\dkgm` → `DKGM`
  - `\stereo{#1}` → `$\langle\!\langle$\textsf{#1}$\rangle\!\rangle$` (or guillemets `«#1»` via `fontenc` T1 `\guillemotleft #1\guillemotright`)
  - `\ruleid{#1}` → `\texttt{#1}` (e.g., `\ruleid{DK-GEN-04}`)
  - `\code{#1}` → `\texttt{#1}`
  - `\curie{#1}` → `\texttt{#1}`
  - `\diag{#1}` → `\texttt{#1}`
  - `\sha{#1}` → `\texttt{\small #1}`
  - `\flag{#1}` → `\texttt{#1}`
- **Modular fragment format:**
  - Every file under `drafts/` and `integrated/sections/` MUST be **`\input`-ready**: **no** `\documentclass`, `\usepackage`, `\begin{document}`, `\end{document}`, or `\bibliography` inside fragments.
  - Begin each section fragment with `\section{...}\label{sec:<slug>}` (or `\appendix` / `\section{...}\label{app:<slug>}` for appendices).
  - Do not hardcode section numbers or reference pages manually; always use `\cref{...}` / `\Cref{...}`.
- **Label prefix namespace:**
  `sec:` (sections), `subsec:` (subsections), `app:` (appendices), `fig:` (figures), `tab:` (tables), `lst:` (listings), `eq:` (equations/formal rules), `box:` (callout boxes). Prefix internal labels with section slug (e.g., `tab:dkgm-versions`, `fig:arch-pipeline`, `lst:eval-resiliont-inv`).
- **Directory & asset layout under `documentation/technical-report/releases/v1.0.0/`:**
  - `plan/` — `report-plan.md` (+ revision history if amended)
  - `evidence/` — analyst evidence packets, verified `references-candidates.bib`, rule/metric extraction CSVs/JSONs, literature verification logs, Asset/License audit
  - `drafts/` — disjoint section fragments (`sec-00-abstract.tex`, `sec-01-introduction.tex`, `sec-02-background-related-work.tex`, `sec-03-design-scope.tex`, `sec-04-transformation-mapping.tex`, `sec-05-dkgm-vocabulary.tex`, `sec-06-architecture-interfaces.tex`, `sec-07-evaluation-examples.tex`, `sec-08-limitations-validity.tex`, `sec-09-conclusion.tex`, `app-a-provenance-licenses.tex`, optional `app-b-quick-reference.tex`)
  - `reviews/` — independent Reviewer reports per artifact/gate (`review-sec-XX-rN.md`, `review-integrated-rN.md`, `review-final-pdf-rN.md`)
  - `integrated/` — `main.tex`, `preamble.tex`, `macros.tex`, `references.bib`, `latexmkrc` / `Makefile`, `sections/` (copies of `OK` fragments), `assets/figures/` (PDF/PNG vector-preferred), `assets/listings/` (verbatim excerpt files synced from verified captures), `assets/tables/` (generated tabular `.tex` if needed)
  - `final/` — owner-approved packaged source archive, final compiled `ontouml-directkg-v1.0.0-technical-report.pdf`, build log, SHA-256 checksum manifest

---

## 5. Acceptance Criteria, Empirical Scope, and Owner Decisions

### 5.1 Proportionate Acceptance Criteria

| Dimension | Acceptance Criterion (Verified Independently by Report Reviewer) |
| --- | --- |
| **Content & Scope** | Covers all approved outline sections within agreed boundaries; avoids redundant verbatim copying of the 3,869-line spec; Abstract and Conclusion finalized last and introduce zero unsupported claims; explicit project-independence disclaimer present. |
| **Scientific Rigor** | Clearly separates (a) *normative specification* (`transformation-specification.md`), (b) *implementation* (`v1.0.0` `src/`), (c) *observed verification/empirical outputs*, and (d) *interpretation/future work*. Preserves exact qualifications, uncertainty, and error/abort cases without cherry-picking. |
| **Evidence Traceability** | Every quantitative metric, triple count, diagnostic count, rule ID, CLI flag, SHA-256, and profile finding traces to a pinned Git commit/blob SHA or versioned artifact snapshot. Pre-release `0.0.0.dev1` runs are explicitly distinguished from post-release `v1.0.0` wheel runs (`PR #72`). Discrepancies (e.g., Issue `#57` status text, DKGM `0.1.1` vs `0.1.5`) are noted accurately, never silently smoothed over. |
| **Citations & Attribution** | Zero fabricated or unverified citations; all bibliographic fields checked against primary sources. DirectKG software (`sw:directkg-v1.0.0`), normative spec, **DKGM vocabulary (`vocab:dkgm-0.1.5`, CC BY 4.0)**, and all 4 third-party example models carry separate citations and required license/attribution notices (incl. HRIO extract adaptation disclosures). |
| **Reproducibility** | Lists exact Python/dependency versions, `v1.0.0` commit & wheel SHA-256, CLI commands, and normalization rules (blank nodes, timestamps, UUIDs, byte digests) needed to reproduce reported checks. Re-execution is **not** mandatory where verified archived evidence suffices, provided verification boundaries are honestly reported. |
| **Integration & PDF Quality** | Clean `latexmk`/`pdflatex`+`biber` build with zero fatal errors, zero undefined citations/references, zero missing assets, consistent terminology/macros, readable tables/listings/figures (no severe overfull boxes or clipped code), and visual inspection of the final PDF before `OK`. Source, tables, figures, and bibliography match the final PDF. |

### 5.2 Empirical Evaluation Scope & Methodology
To prevent overclaiming and avoid unjustified new experiments, the report clearly classifies its evidence into **three distinct tiers**:

1. **Descriptive Software Verification (Existing Evidence — In Scope):**
   - Unit/integration test suite organization (`tests/README.md`, `tests/coverage.md`, `test-suite-structure.md`) and GitHub Actions compatibility matrix (Ubuntu 24.04 x64, Windows Server 2025 x64, macOS 15 ARM64 × Python 3.12, 3.13, 3.14). *Status:* Analyst to retrieve exact `v1.0.0` CI run outcome and test count.
   - Worked first-party examples (`classes-and-attributes`, `binary-relation-example`).
2. **Bounded Real-World Empirical Evaluation (Existing Evidence — In Scope):**
   - **Evaluation questions:**
     - *EQ1 (Coverage):* Which of the 131 D05 transformation/diagnostic cases are empirically witnessed on the 4-model real-world pool under the 9 approved runs?
     - *EQ2 (Policy & Recovery Behavior):* Do `tolerant`, `best-effort`, `allow-custom`, `allow-missing`, and `require-known` policies trigger the specified aborts/recoveries and diagnostics on naturally occurring malformed/custom/missing constructs?
     - *EQ3 (Graph, Restriction & Provenance Fidelity):* Do generated RDF graphs, qualified/unqualified cardinality restrictions, `dcterms:description` migrations, and PROV-O sidecars (0 `prov:atLocation`, exact SHA-256s, 17 declarations) satisfy the specification?
     - *EQ4 (OWL 2 DL Profile Behavior):* What syntax/global-restriction findings are reported by OWL API 4.5.29 `OWL2DLProfile` on the 7 example graphs and 5 sidecars, both standalone and closed over DKGM `0.1.4` vs. `0.1.5`?
     - *EQ5 (Repeatability):* Are repeated CLI executions deterministic at the RDF-isomorphism, diagnostic-event, and normalized-sidecar levels?
   - **Inputs & Baselines:** 4 selected Catalog models (`barcelos2024resiliont`, `oliveira2022rose`, `barcelos2026person-birth`, `barcelos2026sex-and-gender`; 9 runs) + 2 first-party controls (2 runs) = **11 runs**, compared against pre-release `#27`, `#36`, pre-`#67`, and post-`#67` development baselines (regression/evolution comparison, **not** cross-tool benchmarking).
   - **Metrics:** Exit codes, outcomes, triple counts, declaration/restriction counts, `ERROR`/`WARNING`/`INFO` distributions, D05 case counts (`81` verified / `0` failed / `50` unavailable), OWL 2 DL profile finding counts, SHA-256 digests.
   - **Principal Threats to Validity:** (i) Finite 4-model sample selected by minimum-set optimization over 8 eligible models (not randomly sampled across 200+ Catalog models); (ii) 50 of 131 D05 cases remain unavailable; (iii) author overlap (Barcelos is co-author of 3 of 4 models); (iv) unverified historical `ontouml-vp-plugin` exporter versions; (v) pre-existing Catalog adaptations in `barcelos2026sex-and-gender`; (vi) OWL 2 DL check covers syntax/global restrictions on 7 examples only (not consistency or entailment); (vii) no runtime performance or scalability benchmarks included; (viii) no independent re-execution required unless **D-04** opts in.
3. **Comparative Cross-Tool Benchmarks (Out of Scope Unless Owner Directs):**
   - No new empirical runs comparing DirectKG against gUFO, OntoUML JSON to Graph, or OntoUML-to-OWL/SWRL are planned. Section 2 provides *conceptual* comparison grounded in verified documentation and literature only.

### 5.3 Owner Decisions Required

| ID | Decision Needed | Provisional Default in `plan-r1` | Impact / Blocking Status |
| --- | --- | --- | --- |
| **D-01** | Target publication venue, template, citation style, and page budget | Standalone `article` (11pt, A4), `biblatex`/`biber` `numeric-comp`, ~22–32 pp. body | Non-blocking for Evidence phase; **needed before final LaTeX styling/packaging** |
| **D-02** | Final report authorship list, affiliations, ORCIDs, and corresponding author | Placeholder pending owner confirmation (note repo lists Pedro Paulo Favato Barcelos as software creator) | Required before `final/` packaging & publication |
| **D-03** | Venue-compliant AI-assistance disclosure text for this technical report | Explicitly align with owner/venue policy (note repo `README.md` discloses Codex & Antigravity for software/docs) | Required before `final/` packaging & publication |
| **D-04** | Evaluation depth: reuse existing `#36` / `#57` records only, or authorize **new** experiments (e.g., runtime timing, additional Catalog models, live re-execution, or cross-tool comparison)? | Reuse verified existing records + fetch `v1.0.0` CI results (no new benchmarks) | **Needed before Evidence Analyst finalizes §7 packet** |
| **D-05** | Scope of **Appendix B** (consolidated mapping & CLI quick-reference table) and whether to include `directkg-gufo-disjointness.svg` | Include App. A (mandatory traceability/licenses); App. B optional depending on D-01 page budget | Non-blocking; confirm before WP-D / LaTeX Editor integration |
| **D-06** | Third-party reproduction boundary (short excerpts/metadata only vs. full diagrams/files) and license-notice style in PDF | Short verified excerpts + metadata + explicit Apache-2.0/MIT/CC BY 4.0 notices & HRIO adaptation notes in App. A | Escalate only if full diagrams/files are requested for a restricted venue |
| **D-07** | Confirm permission to install TeX Live (`texlive-*`, `biber`, `latexmk`) via `apt-get` in later build phase | Deferred to LaTeX Editor phase | Needed before PDF compilation |

---

## 6. Contingent Handoff Templates *(DO NOT DISPATCH UNTIL OWNER `OK`)*

> **Gate:** The drafts below are **contingent on explicit owner approval** of `plan-r1` (plus answers to applicable decisions **D-01–D-07**). They have **not** been dispatched and downstream roles MUST NOT begin work based on this `PENDING OWNER APPROVAL` document.

### 6.1 Contingent Handoff → Research and Evidence Analyst *(after Owner `OK`)*
- **Assignment:** `TR-v1.0.0-P2-EVIDENCE` (pending issuance)
- **Approved Baseline:** `v1.0.0` (`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`); post-release reference `HEAD` `4b4efe111f7f27c8350855c6d67a04e752df38a0` (`PR #72` / `a2b08d3`).
- **Authorized Output Path:** `documentation/technical-report/releases/v1.0.0/evidence/`
- **Deliverables:** (1) Verified rule-family matrix (`DK-*`) from spec blob `1525dcb4...`; (2) DKGM `0.1.0`–`0.1.5` diff & `0.1.1`/`0.1.5` verification (separate citation record); (3) `v1.0.0` `src/` API/CLI/exit-code/provenance extraction; (4) `v1.0.0` CI test-matrix run & test-count verification; (5) Reconciliation of Issue `#57` reviewer status (`README.md` vs `a2b08d3`) + exact metrics from `artifact-inventory.json`, `coverage-matrix.csv` (incl. 50 unavailable case rationales), `cardinality-witnesses.csv`, and `profile-results.json`; (6) Third-party attribution & SHA-256 table; (7) Verified scholarly literature candidates with complete BibTeX metadata (zero invented citations!).
- **Disposition / Next Recipient:** Pending owner `OK` on `plan-r1` (and **D-04**). After evidence completion, forward to **Technical Writer(s)**.

### 6.2 Contingent Handoff → Technical Writer(s) *(after Owner `OK` + Applicable Evidence)*
- **Assignment:** `TR-v1.0.0-P3-DRAFT` (`WP-A`..`WP-D`, then `WP-E` after `OK` on §§1–8)
- **Approved Baseline:** `v1.0.0` (`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`) + approved `plan-r1` (with exact SHA once committed) + completed `evidence/` packets.
- **Authorized Output Path:** `documentation/technical-report/releases/v1.0.0/drafts/` (strictly disjoint file ownership per §4.1).
- **Mandatory Constraints:** Follow §4.2 glossary & American English spelling, §4.3 `\input`-ready LaTeX contract (`\autocite`/`\textcite`, macros, label namespaces), separate DKGM citation, and §1.4 tag-vs-post-release labeling. No fabricated citations or unsupported claims.
- **Disposition / Next Recipient:** Pending owner `OK` on `plan-r1` and evidence readiness. Drafts route to independent **Report Reviewer** per section/WP.
