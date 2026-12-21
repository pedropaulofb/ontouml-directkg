# Independent Section Review Report — `WP-D` (`r1`: Sections 7, 8, App. A & App. B)

| Field | Value |
| --- | --- |
| **Assignment** | Independent Section Review — `WP-D` (`r1`) |
| **Reviewed Files** | `documentation/technical-report/releases/v1.0.0/drafts/sec-07-evaluation-examples.tex`<br>`documentation/technical-report/releases/v1.0.0/drafts/sec-08-limitations-validity.tex`<br>`documentation/technical-report/releases/v1.0.0/drafts/app-a-provenance-licenses.tex`<br>`documentation/technical-report/releases/v1.0.0/drafts/app-b-quick-reference.tex` |
| **Drafts Commit SHA** | `800de0e6376650eba1bae2150ab331422ae0ab41` (verified via `git rev-parse --verify`) |
| **Approved Plan (`plan-r2`)** | `2b7536f39bf3081980b046ed68fea026143ba1a8` (`plan/report-plan.md`, `plan/handoff-writers.md`) |
| **Evidence Packet (`ev-r3`)** | `e9dd580d5005dbeb37b03ffbf0375063e94e954b` (`evidence/evidence-packet.md`, `evaluation-and-licenses.md`, `github-issues-and-ci-evidence.md`, `spec-rule-matrix.md`, `references-verified.bib`) |
| **Software Baseline** | Tag `v1.0.0` → `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5` (`git rev-parse --verify v1.0.0^{commit}`) |
| **Post-Release Reference** | `4b4efe111f7f27c8350855c6d67a04e752df38a0` (`PR #72` merge `a2b08d3753dfb975792687c2c454fd69f3bd4075`, Issue `#57`) |
| **Review Scope** | Read-only independent verification of quantitative metrics, provenance/tag boundaries, limitations/threats, SHA-256 & Git blob digests, licenses/attributions, AI-assistance disclosure, spec rule-family table, diagnostic core, CLI↔Python parity, exit codes `0`–`7`, and LaTeX fragment contract. |
| **Verdict** | **`OK`** |
| **Next Recipient(s)** | **Technical Writer (`WP-E` synthesis once §§1–8 all hold `OK`)** and **LaTeX Editor** (Phase 4 integration & PDF compilation; optional non-blocking polish notes below) |

---

## 1. Executive Rationale

All four `WP-D` (`r1`) fragments conform to the approved `plan-r2` scope, `D-01`–`D-07` owner decisions, `ev-r3` evidence packet, pinned `v1.0.0` normative specification/source code, post-release `PR #72` verification records, and LaTeX authoring contract. Independent programmatic verification against raw repository artifacts, Git objects, JSON/CSV inventories, and read-only GitHub CLI queries found **zero material defects, zero checksum mismatches, zero BibTeX/cross-reference gaps, and zero LaTeX escaping/contract violations**.

---

## 2. Independent Verification Performed

All checks were strictly read-only inside `/home/antigravity/pedropaulofb/ontouml-directkg`.

### 2.1 Revision & Baseline Integrity
- Confirmed all six supplied commit SHAs resolve as valid commits, `v1.0.0^{commit}` = `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`, and `git diff --stat v1.0.0..4b4efe111f7f27c8350855c6d67a04e752df38a0` across `src/`, `vocabulary/`, `CITATION.cff`, `pyproject.toml`, `LICENSE`, `documentation/specification/transformation-specification.md`, and `documentation/specification/open-design-issues.md` is empty (`''`).
- Confirmed all 10 unique commit SHAs cited in `tab:app-a-commits` resolve to valid local Git commits.

### 2.2 Section 7 — Quantitative Metrics, Lineage & Governance (`sec-07-evaluation-examples.tex`)
- **CI matrix & test totals (`tab:eval-ci-matrix`):** Independently verified via `gh run view 49650392950` and `gh run view 49650392979` on `headSha = 2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`: 9/9 jobs `success`, exact start/end timestamps matching `tab:eval-ci-matrix` to the second; `10,464 passed, 444 skipped, 2 warnings` per job (`94,176` passing executions), `444` isolated release-tooling tests, `10,908` distinct tests. Verified `tests/transformation/test_attributes_datatypes.py:216` references `XSD.anySimpleType` and `XSD.anyAtomicType`.
- **11-run aggregate metrics (`tab:eval-11runs`):** Independently parsed `documentation/verification/v1.0.0-example-revalidation/artifact-inventory.json` and `cardinality-witnesses.csv`:
  - Outcomes/exits: `5` `completed` (`0`), `2` `completed-with-errors` (`1`), `4` `aborted` (`3`).
  - Cardinality witnesses (`552` rows): `512` `qualified_object` + `34` `qualified_data` + `6` `unqualified_data` (3 `propertyType: null` IDs `8KBbHJmAUygeKymZ`, `GyDpKTmGAqAEHBv.`, `NOglWTmAUygefi9q` across both Sex & Gender runs). Predicate counts: `227` `minQualifiedCardinality`, `49` `maxQualifiedCardinality`, `270` `qualifiedCardinality`, `6` `cardinality` (`= 552`). Bounds: `545` bound `1`, `3` bound `2`, `4` bound `3` (`= 552`).
  - `dcterms:description`: `18 + 149 + 149 = 316` (independently confirmed in both `artifact-inventory.json` and raw Turtle files).
  - Provenance sidecars (5 delivered files): `0` `prov:atLocation` occurrences, `schema:softwareVersion "1.0.0"`, `17` declarations each (`5 owl:Class`, `6 owl:ObjectProperty`, `6 owl:DatatypeProperty`, `0 owl:AnnotationProperty`), `45/52/45/45/45` triples, `2+3+2+2+2 = 11` exact-byte SHA-256 assertions.
- **D05 coverage (`coverage-matrix.csv`, `131` rows):** Independently verified `81` verified (`60` baseline + `21` supplementary), `0` failed, `0` not exercised within plan, `50` unavailable partitioned as `23` `no_positive_witness_from_screen` + `3` `no_direct_source_prerequisite_in_screened_exports` + `24` `only_supported_on_unresolved_candidates`.
- **Worked examples & model-specific observations:** Verified `classes-and-attributes-output.ttl` (Portuguese labels *Operação*/*Recibo*, *valor*), `binary-relation-example/output.ttl` (`lst:eval-binary-ttl`, 39 triples) and `diagnostics.json` (`lst:eval-binary-diag`), ResiliOnt anonymous inverse (`lst:eval-resiliont-inv`, `34` `owl:inverseOf` occurrences, IDs `8hEeYPGGAqAECCpY`, `SSNcuYmGAqAECBtq`), ROSE Run 7 (`_x2E3A_x2Ene6GAqAC6ghi`, `0` `dcterms:identifier`, `78` `owl:inverseOf`, `bBgwQgGAUB2yOB0Q`, `CHvhne6GAqAC6goV`, `metadata.yaml` fields incl. `issued`, `theme`, `editorialNote`, `language`), Person Birth (`20/12/59/9/3/5/6`, `12` literals, `rO1FeTmGAqAEHBVa`), Sex & Gender (`156` → `157` `owl:ObjectProperty`, `owl:imports` removed, `dkgm:componentOf` declared locally, `8MzSJDmAUygefiCM`, `j7vxuemGAqAEHBpO`, `MwLMwjmGAqAEHDlg`, `KNiBg.mGAqAEHA.y` confirmed in `v1.0.0-example-revalidation/README.md`), and `lst:eval-repro-cmd` exact match to ROSE R7 `command` array.
- **Issue `#57` / `PR #72` closure reconciliation:** Independently confirmed via `gh issue view 57` (`CLOSED` at `2026-12-17T18:54:14Z`; comments `7816319716`, `7817062562`, `7817155527`) and confirmed frozen `v1.0.0-example-revalidation/README.md:L73` still reads *"acceptance is pending"*, properly reconciled with the owner-forwarded caveat.
- **Tag vs. post-release labeling & OWL API `4.5.29` checks (`tab:eval-owl-profile`):** Confirmed `v1.0.0:examples/barcelos2026sex-and-gender/README.md:L67` attributes import findings to DKGM `0.1.4`; confirmed `v1.0.0-example-revalidation/README.md` matches the statement that both control ontologies and all 11 diagnostics remained byte-identical while the 5 real-world Turtle files differed in serialization. Parsed `profile-results.json`: exact `26` checks; `0.1.5` asserted = `0`; `0.1.4` asserted = `32` `root|UseOfUndeclaredAnnotationProperty`; 6 import-enabled × `0.1.5` = `0`; 6 import-enabled × `0.1.4` = `32` `import|UseOfUndeclaredAnnotationProperty` each; 5 non-SG asserted = `0`; SG baseline asserted = `8` `root|UseOfUndeclaredObjectProperty`; SG `no-dkgm-no-stereotype-naming` asserted = `0`; 5 sidecars = `0`.
- **Reproducibility & scope restraint:** Normalization rules (isomorphism, event equality, UUID/timestamp/version/byte-digest normalization) and explicit non-generalization boundaries (no Catalog-wide or general OWL 2 DL claims, no cross-tool benchmarks) are stated clearly.

### 2.3 Section 8 — Limitations, Open Issues & Threats to Validity (`sec-08-limitations-validity.tex`)
- Verified semantic/mapping omissions (`isAbstract`/`isDerived`/`isReadOnly`/aggregation/`isOrdered`/`begin`/`end`/`Class.order`, packages/diagrams/`propertyAssignments`/`restrictedTo`, multi-member relation completeness `DK-REL-16`, discarded `«instantiation»` `DK-INS-01`–`03`, higher-order punning `DK-HO-01`–`04`, `DK-CONF-05` repeated-label boundary, simplified `DK-LBL-02` regex vs. RFC 5646).
- Verified `v1.0.0:src/ontouml_directkg/conversion.py:L59` omits a return-type annotation on `ConversionResult.deliver(self, destination: str | os.PathLike):` (returning `DeliveryResult` via `delivery.deliver()`).
- Verified `v1.0.0:documentation/specification/documentation-structure.md:L9` still referenced the `2026-12-08` baseline (`f115dbe04ace1bb5e9d550886fb564e52c234a4f`).
- Verified `v1.0.0:documentation/specification/open-design-issues.md` confirms zero open design issues, `2026-11-25` closure of `RD-02`/`RD-04`, and `2026-11-21` historical reconciliation of `RD-27`.
- Verified via `gh pr list --state all` (`21` `MERGED`) and `gh issue view 75` (`OPEN`, despite PR `#83` merged at `4b4efe11`).
- Verified `tab:lim-threats` covers all 8 required validity threats: finite non-random 4-model sample, 50 unavailable D05 cases, HRIO v2.1.0 pre-existing extract adaptations (qualitative descriptions matching `examples/barcelos2026sex-and-gender/README.md` without extrapolating unverified counts), author overlap (`3/4` Barcelos; `2/4` Oliveira/Sales/Guizzardi), unverified historical `ontouml-vp-plugin` exporters, OWL profile-check scope, absence of reasoning/runtime/cross-tool benchmarks, and archived-evidence reuse.

### 2.4 Appendix A — Provenance, Checksums, Licenses & AI Disclosure (`app-a-provenance-licenses.tex`)
- **Programmatic checksum audit (`tab:app-a-checksums`):** Checked all **20 repository-resident files** (at `v1.0.0` / `4b4efe11`) for exact byte length, 40-hex Git blob SHA, and concatenated 64-hex SHA-256 digest: **0 mismatches**. Checked `vocabulary/latest/dkgm-vocabulary.ttl == v0.1.5` (`True`), wheel/sdist SHA-256 against `artifact-inventory.json`, and ROBOT 1.9.7 JAR SHA-256 against `profile-results.json`: all exact matches.
- **Programmatic output digest audit (`tab:app-a-runs`):** Checked all **11 rows** (ontology, provenance, diagnostics 64-hex SHA-256s) against `artifact-inventory.json` (first repetition): **0 mismatches**.
- **Third-party licenses & notices (`D-06`):** Verified Apache-2.0 (`LICENSE`, ResiliOnt + COVER/Capabilities credits), MIT (`oliveira2022rose/LICENSE` verbatim line: `Copyright (c) 2022 CORE: Conceptual and Cognitive Modelling Research Group`), CC BY 4.0 for `person-birth` and `sex-and-gender` (Health-RI + all 8 contributors verified verbatim against `person-birth/README.md`, parent HRIO `10.5281/zenodo.20219613`, mandatory HRIO v2.1.0 pre-existing adaptation notice), separate DKGM CC BY 4.0 citation (`0.1.5`/`0.1.1`/`0.1.4`), excluded counterfactual candidates, and unverified exporter-version notes. No full third-party file/diagram dumps reproduced.
- **AI-assistance disclosure (`D-03`):** Both software/documentation assistance (OpenAI Codex through ChatGPT and Google Antigravity under human ownership) and report production (repository multi-agent workflow orchestrated through Google Antigravity under Project Owner supervision and gates) are clearly disclosed.

### 2.5 Appendix B — Rule-Family Table, Diagnostic Core & CLI Parity (`app-b-quick-reference.tex`)
- **Rule-family lookup (`tab:app-b-rules`):** Independently parsed `v1.0.0:documentation/specification/transformation-specification.md` (3,869 lines): verified **13 families**, **113 contiguously numbered rules**, **zero numbering gaps**, and exact line spans matching every row (`DK-GEN`: 12 L265–L680, `DK-CLS`: 11 L683–L959, `DK-HO`: 4 L962–L1047, `DK-ATT`: 4 L1050–L1140, `DK-DAT`: 5 L1141–L1255, `DK-PROP`: 6 L1258–L1436, `DK-LBL`: 2 L1437–L1595, `DK-REL`: 20 L1598–L2422, `DK-INV`: 12 L2427–L2632, `DK-INS`: 3 L2635–L2670, `DK-IRI`: 10 L2673–L2981, `DK-DIAG`: 19 L2984–L3684, `DK-CONF`: 5 L3839–L3869; total L263–L3869).
- **Module count & line count:** Independently counted `v1.0.0:src/ontouml_directkg/*.py`: **22 modules, 3,983 lines**.
- **8-code diagnostic core (`DK-DIAG-04`):** Verified all 8 stable codes and meanings against `v1.0.0:transformation-specification.md:L3218–L3225`.
- **CLI ↔ Python API parity (`tab:app-b-cli`) & exit codes `0`–`7` (`tab:app-b-exits`):** Verified against `v1.0.0:src/ontouml_directkg/cli.py`, `conversion.py`, and `dkgm.py` (`DKGM_MODES = ("import", "embed", "none")`): **1 positional + 18 optional flags** (`19` `add_argument` calls excluding `-h`/`--help`), exact choices, defaults, `allow_abbrev=False`, `--console-level` CLI-only scope, and exit-code precedence (`4` > `7` > `3` > `6` > `5` > `1`/`0`, with `2` pre-conversion via `parser.error`).

### 2.6 LaTeX Authoring Contract
- **Modular `\input`-ready:** Zero occurrences of `\documentclass`, `\usepackage`, `\begin{document}`, `\end{document}`, `\bibliography`, `\addbibresource`, `\appendix`, or `\begin{minted}` in any of the 4 fragments.
- **Citations & references:** Exclusively `\autocite` (no raw `\cite`/`\citep`/`\citet`). Citation counts: `sec-07` (`15`), `sec-08` (`13`), `app-a` (`14`), `app-b` (`2`); **0 missing keys** in `evidence/references-verified.bib`. **0 unresolved `\cref`/`\Cref` targets** across all drafts (including all 5 `lstlisting` labels defined via `label={lst:...}`).
- **Tables & escaping:** All 11 tables across WP-D have exact matching column counts, `booktabs`/`tabularx`, and zero vertical rules. Zero unescaped `_`, `#`, or `%` outside listings/URLs and zero unescaped special chars inside `\code`/`\flag`/`\diag`/`\curie`/`\ruleid`.
- **Language:** Consistent American English throughout (sole `Modelling` occurs inside the verbatim MIT copyright notice in `app-a:L111`).

---

## 3. Non-Blocking Observations & Verification Boundaries

1. **PDF compilation deferred to Phase 4 (`D-07`):** TeX Live is not yet installed on this VM, so compiled PDF layout inspection (checking potential overfull boxes in dense tables `tab:eval-11runs`, `tab:app-a-checksums`, `tab:app-a-runs`, confirming `listings` custom `turtle`/`json`/`bash` language definitions in `preamble.tex`, and inspecting `breaklines=true` wrapping on 4 lines >85 chars in `sec-07`: L104, L221, L225, L228) is deferred to Phase 4 integration & PDF review.
2. **Optional minor caption precision (`sec-07-evaluation-examples.tex:L209`):** `lst:eval-prov-excerpt`'s caption cites `lines 37--53 and 75--82`, whereas line 53 is `[ a prov:Entity ;` (opening the omitted YAML block) and lines 42/44 are two omitted declarations. Tightening to `(selected lines 37--40, 46--52, and 75--82)` during Phase 4 polish is optional and non-blocking.
3. **Upstream evidence-note discrepancy (NOT a WP-D defect):** In `ev-r3` `evidence/evaluation-and-licenses.md:L20`, the `post-#67` refresh commit is listed as `fa0331f6...` (the code merge `#67`), whereas the actual capture commit recorded in `artifact-inventory.json` is `4567ccd69b4e0e591b9c23023ee79031e06a23fc`. **`WP-D` (`sec-07:L125` and `app-a:L25`) correctly uses `4567ccd6` / `4567ccd69b4e0e591b9c23023ee79031e06a23fc`.** Logged for Analyst/orchestrator hygiene.
4. **Archived-evidence & external-probe boundaries:** Independent re-execution of the 10,908-test suite, PyPI `1.0.0` wheel, and OWL API `4.5.29` checker was not required under `D-04`; live HTTP probing of `w3id.org` and Zenodo DOIs and verification of historical `ontouml-vp-plugin` exporter versions remain explicit documented boundaries matching `ev-r3` and `sec-08`.

---

## 4. Verdict & Handoff

- **Disposition:** **`OK`** for `WP-D` (`r1`) at drafts commit `800de0e6376650eba1bae2150ab331422ae0ab41`:
  - `sec-07-evaluation-examples.tex` — **Accepted (`OK`)**
  - `sec-08-limitations-validity.tex` — **Accepted (`OK`)**
  - `app-a-provenance-licenses.tex` — **Accepted (`OK`)**
  - `app-b-quick-reference.tex` — **Accepted (`OK`)**
- **Next Recipients:**
  - **Technical Writer (`WP-E`):** `sec-07` and `sec-08` are cleared for the `WP-E` gate (pending `OK` on §§1–6).
  - **LaTeX Editor (Phase 4):** All four fragments are cleared for integration (define `turtle`/`json`/`bash` `listings` styles, optionally polish `lst:eval-prov-excerpt` line-range caption, verify PDF table/listing legibility).
