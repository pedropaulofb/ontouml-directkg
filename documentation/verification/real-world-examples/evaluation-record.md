# Internal evaluation and verification record — Issue #36 real-world examples

**Historical record.** The dates, digests, graph counts, and coverage below apply to the original #36 execution. The [original captures](https://github.com/pedropaulofb/ontouml-directkg/tree/f29af98b8c9049061b1c2a6ef35ffe0488625034/examples) and the [reviewed evidence](https://github.com/pedropaulofb/ontouml-directkg/tree/f29af98b8c9049061b1c2a6ef35ffe0488625034/documentation/verification/real-world-examples) remain in immutable Git history. The [v1.0.0 revalidation](../v1.0.0-example-revalidation/README.md) identifies the current `examples/` outputs and links the intervening development evidence.

**Date:** 2026-12-09  
**Assignment:** [Issue #36 — Empirical evaluation and publication of real-world examples](https://github.com/pedropaulofb/ontouml-directkg/issues/36)  
**Authoritative methodological decisions:**
- [D01 — Model selection and licensing eligibility](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7487039744)
- [D02 — Input-adaptation policy](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7487104834)
- [D03 — Transformation configuration](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7487456073)
- [D04 — Unsuccessful transformations](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7487517683)
- [D05 — Evaluation methodology](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7487559510)
- [D06 — Public presentation and canonical result packages](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7487738997)
- [D07 — Artifact metadata](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7488276375) (with [META-01/R08](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7283201165))
- [Approved final model selection and D01 completeness clarification](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7516239786)
- [Publication pause pending #54 local-path provenance correction](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7519163103)
- [Resumption authorization following #54 closure](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7546155513)
- [Coordinator completion assessment — two targeted follow-ups (C1, C2)](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7546934611)

**Public documentation targets:**
- Website overview (P23): `documentation/site/examples/index.md`
- Canonical public result packages: `examples/` (`examples/README.md` and per-model directories under `examples/<model>/`)
- Bounded D06 structural reconciliation: `documentation/specification/documentation-structure.md`

**Durable internal verification artifacts in this directory:**
- [`eligible-model-coverage-matrix.csv`](eligible-model-coverage-matrix.csv) — Static potential coverage matrix (`8 eligible models × 131 cases = 1,048 rows`) for the approved final-scenario candidate pool (pre-execution model-selection evidence).
- [`targeted-solver-results.json`](targeted-solver-results.json) — Minimum-set selection solver outputs comparing the 6-model confirmed baseline, the approved 8-model final scenario (`including_both_health_ri_extracts`), and conditional alternatives.
- [`targeted-coverage-summary.json`](targeted-coverage-summary.json) — Independent enumeration verifying the confirmed optimum and the verified marginal case gains of the five targeted candidates.
- [`coverage-matrix.csv`](coverage-matrix.csv) — Empirically verified 131-row execution coverage matrix across the four selected models and nine post-#54 CLI runs.

This internal evaluation record resides outside `documentation/site/` so that exact source and execution revisions, static model-selection evidence, the pre-#54 historical run record, the 131-case empirical coverage matrix, SHA-256 digests, and review traceability remain preserved internally without cluttering user-facing documentation (DC03, DC07, DC08, DC10, D06). Canonical downloadable artifacts are stored once under `examples/` and referenced rather than duplicated here.

---

## 1. Authoritative baseline consulted

| Artifact | Revision / identifier | Notes |
| --- | --- | --- |
| DirectKG execution baseline (post-#54) | [`5469810e73f31ea7406cf3d97f11df5ef6685c9a`](https://github.com/pedropaulofb/ontouml-directkg/tree/5469810e73f31ea7406cf3d97f11df5ef6685c9a) | Incorporates accepted #54 provenance correction (`a15c730cd48d43b20c3a982d1b140061aa87b0fb`) and docs reconciliation (`5469810e73f31ea7406cf3d97f11df5ef6685c9a`); software version `0.0.0.dev1`. |
| Normative transformation specification (post-#54) | [`documentation/specification/transformation-specification.md`](https://github.com/pedropaulofb/ontouml-directkg/blob/5469810e73f31ea7406cf3d97f11df5ef6685c9a/documentation/specification/transformation-specification.md) | Status: Consolidated normative baseline; Consolidated: `2026-12-08`; Git blob `5e99e9f8345b2e22ca2e13aad3282ed8133109af` (updated from `fc7e97f778bddec2460de8d8d47a7215a6e60da3` by #54 Architect registration `f115dbe04ace1bb5e9d550886fb564e52c234a4f`). |
| Documentation structure specification | [`documentation/specification/documentation-structure.md`](https://github.com/pedropaulofb/ontouml-directkg/blob/5469810e73f31ea7406cf3d97f11df5ef6685c9a/documentation/specification/documentation-structure.md) | Stage A revision reconciled under explicit D06 authorization in this assignment. |
| Controlling Adviser investigation package | `issue36-adviser-investigation-part1-current.zip` (SHA-256 `dd891a8d5de40b479b5870bbccdafd3c1c18a4844a56bb6817b826f7e614a475`); final targeted investigation (`evidence/targeted-solver-results.json`, scenario `including_both_health_ri_extracts`) | Governs the approved four-model, nine-execution plan (81 of 131 source-level selection targets). Supersedes the earlier five-model, 64-case confirmed baseline. |
| Pinned OntoUML/UFO Catalog revision | [`OntoUML/ontouml-models@5a11a84e2fcd2b45c87e7b77bd68ec6cd256b8da`](https://github.com/OntoUML/ontouml-models/tree/5a11a84e2fcd2b45c87e7b77bd68ec6cd256b8da/models) | Exact source revision for all four models and supporting `metadata.yaml` for ROSE. |

---

## 2. Selected models, source verification, licensing, and input compatibility

All four models were selected under D01's coverage-driven minimum set-cover methodology (`including_both_health_ri_extracts` scenario), approved by the project owner (`#issuecomment-7516239786`). Under D02, **zero conceptual or technical modifications** were applied to any of the four pinned OntoUML/UFO Catalog exports for this evaluation.

### 2.1 Verified source artifact integrity

Every input file stored under `examples/<model>/input/` was verified byte-for-byte against `OntoUML/ontouml-models@5a11a84e2fcd2b45c87e7b77bd68ec6cd256b8da`:

| Model | Repository input path | Bytes | Git blob SHA | SHA-256 | Catalog match |
| --- | --- | ---: | --- | --- | --- |
| ResiliOnt | `examples/barcelos2024resiliont/input/ontology.json` | 453,931 | `19f198a641989c84fe9d445890a450fbff784795` | `bc8c3e99670dfea5b504f2cb609ae0414bfd03eea866de30c283217b85e5c93e` | Exact match (also matches upstream `pedropaulofb/resiliont@f6bfce664e030331a0813a19acf6874730fa77b6`) |
| ROSE | `examples/oliveira2022rose/input/ontology.json` | 285,234 | `dcd10391d2417897f1016e407c1f16edcf235890` | `4d05dad4c4fb93d87bc0f5cf039dded6cf3124af437e57b89e0067bbdba6a9d5` | Exact match |
| ROSE (external metadata) | `examples/oliveira2022rose/input/metadata.yaml` | 864 | `abac1ddaad348848bc9640ad0b87322d0c46cef0` | `26500ac5dd353c8d2539b38db641a084c04af0a2fc6897b9ca50df0229806408` | Exact match |
| Person Birth | `examples/barcelos2026person-birth/input/ontology.json` | 94,801 | `d93b019d642e3026bce075cf9feea90c7c0aafca` | `5f79ef4212672d38a8de890355879bda771bb60fcc92965efe4748b956218a08` | Exact match |
| Sex and Gender | `examples/barcelos2026sex-and-gender/input/ontology.json` | 1,232,048 | `8a055da54d0b150f125726b2a5e3fef269ba90be` | `0a03dea2599744650118e4a74cafeff753c659ce9ed33fc46ed2e5dcd59e5622` | Exact match |

### 2.2 Per-model rights, lineage, and input-contract assessment

1. **ResiliOnt (`barcelos2024resiliont`)**
   - **Title / domain:** Resilience Core Ontology (core ontology; resilience and risk; Social Sciences).
   - **Authors:** Pedro Paulo F. Barcelos, Rodrigo F. Calhau, Ítalo Oliveira, Tiago Prince Sales, Frederik Gailly, Geert Poels, and Giancarlo Guizzardi (ER 2024).
   - **License:** Apache License 2.0 (full text retained in `examples/barcelos2024resiliont/LICENSE`, Git blob `261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64`, matching upstream `pedropaulofb/resiliont@f6bfce664e030331a0813a19acf6874730fa77b6/LICENSE`). Upstream source credits COVER and Capabilities Ontology; both are preserved in the package README.
   - **Source declarations:** 1 Project (`Resilience Core Ontology`), 10 Packages, 56 Classes, 80 Relations, 160 Properties, 81 Generalizations, 18 GeneralizationSets, 32 Diagrams.
   - **Input-contract assessment:** Conforms to the `ontouml-vp-plugin` 0.5.3 JSON structure overall (historical exporter version unverified). Contains two naturally occurring input/stereotype conditions: (a) GeneralizationSet `8hEeYPGGAqAECCpY` (`$.model.contents[4].contents[2].contents[0]`) has `generalizations: null`, causing a fatal structural error under tolerant/strict input policies (`UNUSABLE_GENERALIZATION_SET_MEMBERSHIP`); and (b) 10 relations carry the non-standard/custom stereotype `'formal'` (for example, `SSNcuYmGAqAECBtq`), which is accepted with a warning under default `allow-custom` and rejected under `allow-missing`.

2. **ROSE (`oliveira2022rose`)**
   - **Title / domain:** Ontology of Security from a Risk Treatment Perspective (core ontology; security, risk, value, and safety; Social Sciences).
   - **Authors:** Ítalo Oliveira, Tiago Prince Sales, Riccardo Baratella, Mattia Fumagalli, and Giancarlo Guizzardi (ER 2022).
   - **License:** MIT License with `Copyright (c) 2022 CORE: Conceptual and Cognitive Modelling Research Group` (full text retained in `examples/oliveira2022rose/LICENSE`, Git blob `f8baeb94b0d50a80887df1fa79e37d81b88a3258`, matching upstream `unibz-core/security-ontology@50ef107989d747a5d38cba1653c5309bff328048/LICENSE`).
   - **Pre-existing Catalog provenance:** Author-submitted VPP and metadata; Catalog editorial notes document removal of non-ROSE draft/external diagrams prior to Catalog publication. All 180 exported core declaration IDs match the upstream VPP.
   - **Source declarations:** 1 Project (`COSS`), 4 Packages, 63 Classes, 86 Relations, 172 Properties, 23 Generalizations, 8 GeneralizationSets, 7 Diagrams.
   - **Input-contract assessment:** Conforms structurally to the `ontouml-vp-plugin` 0.5.3 contract (historical exporter version unverified), except for one naturally occurring malformed multiplicity `'2...*'` (three dots instead of two) on relation end `CHvhne6GAqAC6goV` (`$.model.contents[0].contents[48].properties[0]`), which aborts tolerant conversion (`INVALID_CARDINALITY`) and recovers under `best-effort`. Also contains relations without a stereotype (for example, `MN6.ne6GAqAC6glL`), exercising `--stereotype-policy require-known` rejection (`MISSING_STEREOTYPE`).

3. **Person Birth (`barcelos2026person-birth`)**
   - **Title / domain:** Health-RI Semantic Interoperability Initiative's Person Birth (domain ontology; human birth, biological parentage, birth events and provenance; Medicine).
   - **Attribution:** Health-RI Semantic Interoperability Initiative and SWAT4HCLS 2026 contributors (Pedro Paulo F. Barcelos, Niek van Ulzen, Reinier Groeneveld, Ana Konrad, Qasim Khalid, Shuxin Zhang, Annemarie Trompert, and Janet Vos).
   - **License:** CC BY 4.0 (`https://creativecommons.org/licenses/by/4.0/`), corroborated by the Catalog record, parent release (`Health-RI/semantic-interoperability@e021f253117809dfc7f9c79fc1c1579bfa39077a/LICENSE-ARTIFACTS.md`), and DOI `https://doi.org/10.5281/zenodo.20219613`.
   - **Pre-existing extraction history (D01 clarification & D02):** Author-contributed standalone extract from Health-RI Ontology (HRIO) v2.0.0. All 115 compared non-package declarations (including all 49 in the named package plus supporting elements) match licensed HRIO v2.0.0 by ID and payload. Explicitly admitted by the owner as a complete model for its declared scope (`#issuecomment-7516239786`). Unmodified for this evaluation.
   - **Source declarations:** 1 Project (`Health-RI Ontology`), 5 Packages, 20 Classes (including 2 registered primitive datatypes `int` and `string`, custom datatypes, and the 12-literal `Month` enumeration), 12 Relations, 59 Properties, 9 Generalizations, 3 GeneralizationSets, 12 Literals, 6 Diagrams.
   - **Input-contract assessment:** Cleanly passes baseline tolerant conversion (`completed`, exit code `0`, 0 errors). Historical exporter version unverified.

4. **Sex and Gender (`barcelos2026sex-and-gender`)**
   - **Title / domain:** Health-RI Semantic Interoperability Initiative's Sex and Gender Model (domain ontology; sex axes/outcomes, gender contexts/outcomes/modalities; Medicine).
   - **Attribution:** Health-RI Semantic Interoperability Initiative and SWAT4HCLS 2026 contributors (same contributor list and DOI `https://doi.org/10.5281/zenodo.20219613`).
   - **License:** CC BY 4.0 (`https://creativecommons.org/licenses/by/4.0/`), corroborated by the Catalog record and parent HRIO v2.1.0 release.
   - **Pre-existing extraction and adaptation history (D01 clarification & D02):** Author-contributed standalone extract from HRIO v2.1.0 containing all 627 non-package declarations of the named Sex and Gender package plus supporting declarations (788 compared non-package declarations total). Pre-existing extract adaptations relative to parent HRIO v2.1.0 consist of 46 generalization list-order differences, description and synonym edits on two classes inside the named package, and scoped supporting-element adjustments outside the named package (three cleared attribute type references, reduced living-status generalization-set membership, and trimmed `Person` property list). Explicitly admitted by the owner (`#issuecomment-7516239786`). Unmodified for this evaluation.
   - **Source declarations:** 1 Project (`Health-RI Ontology`), 14 Packages, 151 Classes (including 2 registered primitive datatypes), 85 Relations, 178 Properties, 293 Generalizations, 81 GeneralizationSets, 45 Diagrams.
   - **Input-contract assessment:** Cleanly passes baseline and supplementary conversions (`completed`, exit code `0`, 0 errors). Historical exporter version unverified.

### 2.3 Eligible-model coverage matrix and minimum-set selection evidence (static potential coverage)

To preserve durable model-selection traceability inside the repository without repeating the Adviser's investigation or duplicating unnecessary archive files (D06, `#issuecomment-7546934611`), the relevant final-scenario selection artifacts from the approved Adviser investigation package `issue36-adviser-investigation-part1-current.zip` (SHA-256 `dd891a8d5de40b479b5870bbccdafd3c1c18a4844a56bb6817b826f7e614a475`) are preserved directly in this directory:

| File | Bytes | SHA-256 | Source in approved Adviser package | Role |
| --- | ---: | --- | --- | --- |
| [`eligible-model-coverage-matrix.csv`](eligible-model-coverage-matrix.csv) | 107,296 | `5f2405877c9172012fe1bc7799e862cd541c8450d6ad36ce3e0ebcf5108e7a36` | Exact unmodified 8-model slice (`1,048` rows = `8 × 131`) extracted verbatim from `evidence/coverage-matrix.csv` (SHA-256 `1e9e67567d2d7e196c3065a0eb7becbbd4652d61eb226994f51aac663777c2e1`) | Static source-level model-to-case potential coverage matrix for all 8 eligible candidates in the approved final scenario (`including_both_health_ri_extracts`). |
| [`targeted-solver-results.json`](targeted-solver-results.json) | 160,482 | `86f843f272979356c97646bf7f0bb24306f6f7b431b3a5e48292e2ec2e0aa87d` | Verbatim copy of `evidence/targeted-solver-results.json` | Minimum-set solver results, objective values, per-run case contributions, unique-to-run cases, covered/uncovered case lists, and mathematical-optimality caveats across `confirmed`, `including_both_health_ri_extracts`, and conditional comparison scenarios. |
| [`targeted-coverage-summary.json`](targeted-coverage-summary.json) | 4,029 | `bf8d984f8834e4eeb0e06e5b98c849be8e2367ea423a7edf55d3ee280327289a` | Verbatim copy of `evidence/targeted-coverage-summary.json` | Independent enumeration confirming the 5-model / 5-supplement 64-case confirmed optimum, the 6-model `recomputed_confirmed_pool`, and verified marginal case gains and eligibility dispositions of the 5 targeted candidates. |

Redundant historical ZIP archives, helper scripts, full 209-model catalog screening dumps (covering 201 excluded or unresolved models), raw witness JSONL logs, and third-party native inputs from the Adviser package are intentionally **not** copied here.

#### Static potential coverage across the 8 final-scenario eligible models

All 8 models in the approved `including_both_health_ri_extracts` scenario enter the finite minimum-set selection problem: the 6 `confirmed_eligible` models plus the 2 Health-RI extracts explicitly admitted by the owner (`#issuecomment-7516239786`; their `eligible_status` column in `eligible-model-coverage-matrix.csv` retains the Adviser's pre-decision label `unresolved_completeness_scope` verbatim):

| Candidate model | Adviser pre-decision status | Static baseline cases | Static total cases (all profiles) | Unique cases in 8-model pool | Cases beyond selected 4 | Final selection disposition |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| `barcelos2024resiliont` | `confirmed_eligible` | 1 | 52 | 3 (`X17.set`, `X18.custom`, `X18.custom-reject`) | 0 | **Selected** (3 runs) |
| `oliveira2022rose` | `confirmed_eligible` | 1 | 51 | 4 (`R13.null`, `S10`, `X09.informed`, `X17.multiplicity`) | 0 | **Selected** (3 runs) |
| `barcelos2026person-birth` | `unresolved_completeness_scope` *(admitted by `#issuecomment-7516239786`)* | 43 | 47 | 12 (`A02`, `A03`, `A04`, `A08.bounded`, `A10`, `C11`, `I02`, `I04.collision`, `N03.property`, `N04`, `R17`, `S05`) | 0 | **Selected** (1 run) |
| `barcelos2026sex-and-gender` | `unresolved_completeness_scope` *(admitted by `#issuecomment-7516239786`)* | 44 | 51 | 3 (`C09`, `H03.base`, `H03.expansion`) | 0 | **Selected** (2 runs) |
| `duarte2023dblp` | `confirmed_eligible` | 26 | 32 | 0 | 0 | Not selected (dominated by selected 4) |
| `jochumsson2026hazard` | `confirmed_eligible` | 18 | 23 | 0 | 0 | Not selected (dominated by selected 4) |
| `oliveira2026mortgage` | `confirmed_eligible` | 24 | 28 | 0 | 0 | Not selected (dominated by selected 4) |
| `silva2026affective-learning` | `confirmed_eligible` | 25 | 30 | 0 | 0 | Not selected (dominated by selected 4) |

Across all 8 eligible models, the static union is **81 of 131** cases. Each of the 4 selected models contributes strictly unique cases within the 8-model pool (cannot be replaced by any subset of the remaining 7 candidates), while the 4 non-selected eligible models add **0** cases beyond the selected 4.

#### Minimum-set scenario comparison (`targeted-solver-results.json`)

| Solver scenario | Candidate pool size | Static potential cases (/ 131) | Gain vs. confirmed | Selected models | Baseline runs | Supplementary runs | Total runs | Status |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `confirmed` (recomputed baseline) | 6 | 64 | 0 | 5 | 5 | 5 | 10 | Superseded baseline (`barcelos2024resiliont`, `duarte2023dblp`, `oliveira2022rose`, `oliveira2026mortgage`, `silva2026affective-learning`) |
| `including_both_health_ri_extracts` | 8 | **81** | **+17** | **4** | **4** | **5** | **9** | **Approved final plan** (`#issuecomment-7516239786`): `barcelos2024resiliont`, `oliveira2022rose`, `barcelos2026person-birth`, `barcelos2026sex-and-gender` |
| `including_all_five_targets` *(counterfactual)* | 11 | 96 | +32 | 7 | 7 | 7 | 14 | Conditional counterfactual only (includes 3 unresolved rights/completeness holds: `lindeberg2022simple-ontorights`, `pinheiro2024api`, `cheng2026rojm`) |

**Static potential coverage vs. empirically verified coverage:** The three Adviser artifacts preserved above (`eligible-model-coverage-matrix.csv`, `targeted-solver-results.json`, and `targeted-coverage-summary.json`) record **read-only static source-level potential coverage** over the finite candidate pool prior to running DirectKG (carrying the Adviser's explicit caveat that mathematical optimality holds only for the supplied reviewed coverage/eligibility data and represents no executed conversion). **Empirically verified execution coverage** from actually running `ontouml-directkg` `0.0.0.dev1` at `5469810e73f31ea7406cf3d97f11df5ef6685c9a` on the 4 selected models across all 9 approved runs is recorded separately in [`coverage-matrix.csv`](coverage-matrix.csv) (§5.2), where all 81 static targets were empirically verified with 0 failures and 50 cases remain unavailable.

---

## 3. Preserved historical Stage 1 execution (pre-#54 baseline)

Before Issue #54 was opened and resolved, all nine approved executions were initially run on `2026-12-08` against DirectKG revision [`031ad878d6d47df1ae13ef83a5a1014b02260c1a`](https://github.com/pedropaulofb/ontouml-directkg/tree/031ad878d6d47df1ae13ef83a5a1014b02260c1a) (`0.0.0.dev1`, normative specification blob `fc7e97f778bddec2460de8d8d47a7215a6e60da3`).

### 3.1 Pre-#54 finding that triggered Issue #54

During pre-publication inspection of the five delivered provenance sidecar files, **11 automatically generated `prov:atLocation` triples** were observed containing absolute local machine filesystem paths (2 each in the four runs without external metadata — for the source JSON and concrete ontology output file — and 3 in the ROSE supplementary run — adding the supplied `metadata.yaml`). In accordance with the owner's pause decision (`#issuecomment-7519163103`), none of those sidecars were published, redacted, or omitted; the issue was routed separately as Issue #54 and resolved at `a15c730cd48d43b20c3a982d1b140061aa87b0fb` / `5469810e73f31ea7406cf3d97f11df5ef6685c9a`. Raw local filesystem paths from that run are intentionally excluded from this record.

### 3.2 Preserved pre-#54 execution metrics (`031ad878d6d47df1ae13ef83a5a1014b02260c1a`)

| Model / run | Outcome | Ontology triples / SHA-256 | Provenance triples / `prov:atLocation` / `endedAtTime` / SHA-256 | Diagnostics (E/W/I) / SHA-256 |
| --- | --- | --- | --- | --- |
| `barcelos2024resiliont` / `baseline` | `aborted` | Not delivered | Not delivered | 1 / 16 / 56 · `d23d12e9ba12ba3f1cb23307dad111cf9354afa80dd5445dfcad3f4fbf57b6ed` |
| `barcelos2024resiliont` / `best-effort-named-inverses` | `completed-with-errors` | 2,097 · `27af711cf367437db03a2808d1fa722ac764ff5ac9557229db4812ab552cc8b3` | 30 triples · 2 `prov:atLocation` · `2026-12-08T12:13:52.398084+00:00` · `e10cc7dca6df15d9c7e6b754e7423b3a3c3fa0c5fbd02ecf1f0909b2d907605b` | 1 / 73 / 156 · `0294c08c0ebbd6668e7887086559113b4255d43cdde0bc1ddfaf29f4ad1c9a3b` |
| `barcelos2024resiliont` / `allow-missing-stereotypes` | `aborted` | Not delivered | Not delivered | 1 / 0 / 0 · `a4edd95569a47d2881fa6b390c062db01b11fb09ce48ea0b1f8df5763886778c` |
| `oliveira2022rose` / `baseline` | `aborted` | Not delivered | Not delivered | 1 / 29 / 66 · `a19eb4d8738baa0d07ed4c9f58c41eb5900c6789971da17e507ba6e9c3c327ba` |
| `oliveira2022rose` / `best-effort-informed-id-metadata` | `completed-with-errors` | 2,868 · `6d8571853eb7f8870fb3d02192d7141ed4e48054e37c98cc2d39629d23f847d6` | 38 triples · 3 `prov:atLocation` · `2026-12-08T12:13:53.705077+00:00` · `83c88cb0ad31334612559577f1b8268f4a24b4028868c791398339107ac0c1df` | 1 / 88 / 144 · `14dbd13dfa78a8c4ef802661039041138c8373b2f3ab98fe477178051bdc6175` |
| `oliveira2022rose` / `require-known-stereotypes` | `aborted` | Not delivered | Not delivered | 1 / 0 / 0 · `7687fb5b95b4299a54b09ca038054688cb2a710fca8e56bd61d699fd00110d96` |
| `barcelos2026person-birth` / `baseline` | `completed` | 972 · `a73c3046432c153596e3ac7d54d69c5227b13409fbeece8c096766f3ced69f82` | 30 triples · 2 `prov:atLocation` · `2026-12-08T12:13:54.570628+00:00` · `1d151bdfdeb9b1906818833cd5c554eb6a71c3e4e0da7b6d7c412a17b30cef89` | 0 / 10 / 44 · `30a004c8a16c1007e2aa1c6312668c3c1d70af676a5f827234c9c1c802605d66` |
| `barcelos2026sex-and-gender` / `baseline` | `completed` | 4,342 · `a9eb97804809d5532c8fd79ecb40cf5850e059a5d56fcd3d5706a66fcb157863` | 30 triples · 2 `prov:atLocation` · `2026-12-08T12:13:55.167224+00:00` · `388e49c9a32fc32d9b5659289be0312317e7a8766417afe538db1d1acc5509d4` | 0 / 136 / 243 · `0469ce9998bf57e8670a754eadbdd00073f006e5a22a928a88f69ee29cd05fbc` |
| `barcelos2026sex-and-gender` / `no-dkgm-no-stereotype-naming` | `completed` | 4,342 · `4da396e6fbada9322134dbcedd437c32cdc1ea7d80d7d6cefee2c257b20a6bc2` | 30 triples · 2 `prov:atLocation` · `2026-12-08T12:13:55.920068+00:00` · `3348e8cd9c7a60799d903daa165c0955e5537c4f93776f2b19fe2cb4c470c99a` | 0 / 148 / 243 · `108820d17b5a0eebd53232b88d944a2ef7bccb5477cae1c4a3941c56cdd3efea` |

All nine diagnostic JSON reports from the post-#54 re-execution below are byte-identical to the pre-#54 reports above, and all five ontology graphs have identical triple counts and byte lengths (differing only in non-normative RDFlib blank-node identifiers and verified RDF-isomorphic).

---

## 4. Authoritative post-#54 empirical execution (`5469810e73f31ea7406cf3d97f11df5ef6685c9a`)

### 4.1 Execution environment

| Field | Verified value |
| --- | --- |
| Software distribution | `ontouml-directkg` (executed from repository `src/` via `PYTHONPATH=src python -m ontouml_directkg`) |
| Reported CLI version (`--version`) | `0.0.0.dev1` (matches `pyproject.toml`) |
| Exact execution revision | [`5469810e73f31ea7406cf3d97f11df5ef6685c9a`](https://github.com/pedropaulofb/ontouml-directkg/tree/5469810e73f31ea7406cf3d97f11df5ef6685c9a) |
| Execution date | `2026-12-09` |
| Python version | `3.12.16` |
| RDFlib version | `7.6.0` (matches `pyproject.toml`: `rdflib==7.6.0`) |
| PyYAML version | `6.0.4` (matches `pyproject.toml`: `PyYAML==6.0.4`) |
| Documentation build tools (Stage 2) | `zensical 0.0.71`, `mkdocstrings 1.0.8`, `mkdocstrings-python 2.0.10` |

### 4.2 Observed outcomes and delivered artifact digests

All nine executions were run from the repository root with relative paths so that no machine-local paths appear in CLI arguments or provenance `prov:value` effective-configuration records.

| # | Model / run | Extra CLI flags (beyond D03 baseline) | Exit | Outcome | Ontology (`ontology.ttl`) | Provenance (`ontology.provenance.ttl`) | Diagnostics (`ontology-diagnostics.json`) |
| ---: | --- | --- | ---: | --- | --- | --- | --- |
| 1 | `barcelos2024resiliont` / `baseline` | *(defaults)* | `3` | `aborted` | Not delivered | Not delivered | 35,317 B · 1E / 16W / 56I · `d23d12e9ba12ba3f1cb23307dad111cf9354afa80dd5445dfcad3f4fbf57b6ed` |
| 2 | `barcelos2024resiliont` / `best-effort-named-inverses` | `--input-policy best-effort --inverse-properties named` | `1` | `completed-with-errors` | 87,857 B · 2,097 triples · `7782d5d721178b10ac842ce3fcfb6baf831b02702663e23d2641f34b89ecf4c8` | 2,139 B · 28 triples · 0 `prov:atLocation` · `2026-12-09T09:16:58.242653+00:00` · `52199b329f32c463179712422dac88e502062f6c19e1d1ae79d82a2c949e3607` | 118,013 B · 1E / 73W / 156I · `0294c08c0ebbd6668e7887086559113b4255d43cdde0bc1ddfaf29f4ad1c9a3b` |
| 3 | `barcelos2024resiliont` / `allow-missing-stereotypes` | `--stereotype-policy allow-missing` | `3` | `aborted` | Not delivered | Not delivered | 472 B · 1E / 0W / 0I · `a4edd95569a47d2881fa6b390c062db01b11fb09ce48ea0b1f8df5763886778c` |
| 4 | `oliveira2022rose` / `baseline` | *(defaults)* | `3` | `aborted` | Not delivered | Not delivered | 46,420 B · 1E / 29W / 66I · `a19eb4d8738baa0d07ed4c9f58c41eb5900c6789971da17e507ba6e9c3c327ba` |
| 5 | `oliveira2022rose` / `best-effort-informed-id-metadata` | `--input-policy best-effort --inverse-properties informed --iri-strategy id --metadata-file examples/oliveira2022rose/input/metadata.yaml --relation-labels generated` | `1` | `completed-with-errors` | 110,504 B · 2,868 triples · `ead58fe3957822aa84d9e830f501296bd9604c85471a695a243a8acf4b175135` | 2,472 B · 35 triples · 0 `prov:atLocation` · `2026-12-09T09:16:59.646633+00:00` · `bfaf45509144fcba3db4b1f0306179dcf3a81f797d954ddd637efcfb4548ff8e` | 116,031 B · 1E / 88W / 144I · `14dbd13dfa78a8c4ef802661039041138c8373b2f3ab98fe477178051bdc6175` |
| 6 | `oliveira2022rose` / `require-known-stereotypes` | `--stereotype-policy require-known` | `3` | `aborted` | Not delivered | Not delivered | 453 B · 1E / 0W / 0I · `7687fb5b95b4299a54b09ca038054688cb2a710fca8e56bd61d699fd00110d96` |
| 7 | `barcelos2026person-birth` / `baseline` | *(defaults)* | `0` | `completed` | 45,122 B · 972 triples · `a0e1f00d9f91f27d31c39311c79dfb533c4e120614c166eb88ba3dbdc8dd4c7f` | 2,146 B · 28 triples · 0 `prov:atLocation` · `2026-12-09T09:17:01.095960+00:00` · `f827f7c2b97fe4208b30821a78197887866d8366ce82ca61ef90c271f451bfc8` | 27,573 B · 0E / 10W / 44I · `30a004c8a16c1007e2aa1c6312668c3c1d70af676a5f827234c9c1c802605d66` |
| 8 | `barcelos2026sex-and-gender` / `baseline` | *(defaults)* | `0` | `completed` | 232,233 B · 4,342 triples · `60f6766ed8dff6fdfd88c2c6d445baa52cabacef724edc090a4161f22e93aba8` | 2,154 B · 28 triples · 0 `prov:atLocation` · `2026-12-09T09:17:02.402666+00:00` · `ba59ba98fab181f8f94418f628e5874a7820b422e5b20e279a213a4ea0980fd6` | 203,582 B · 0E / 136W / 243I · `0469ce9998bf57e8670a754eadbdd00073f006e5a22a928a88f69ee29cd05fbc` |
| 9 | `barcelos2026sex-and-gender` / `no-dkgm-no-stereotype-naming` | `--dkgm-vocabulary none --no-stereotype-relation-naming` | `0` | `completed` | 233,239 B · 4,342 triples · `b9f38e6b775a116571ee4bb2a1ada8baff5350e4fc4bcc8e6167a85d1ece5ff3` | 2,153 B · 28 triples · 0 `prov:atLocation` · `2026-12-09T09:17:04.335575+00:00` · `940680b9f7178aa990c124a5566565e46de1eed63bd888879d2e1e47cf8813ee` | 209,167 B · 0E / 148W / 243I · `108820d17b5a0eebd53232b88d944a2ef7bccb5477cae1c4a3941c56cdd3efea` |

### 4.3 Delivered OWL entity summary

| Model / run | Triples | `owl:Class` | `owl:ObjectProperty` | `owl:DatatypeProperty` | `owl:NamedIndividual` | Named `owl:inverseOf` | Anonymous `owl:inverseOf` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `barcelos2024resiliont` / `best-effort-named-inverses` | 2,097 | 56 | 76 | 0 | 0 | 0 | 34 |
| `oliveira2022rose` / `best-effort-informed-id-metadata` | 2,868 | 63 | 157 | 0 | 0 | 78 | 0 |
| `barcelos2026person-birth` / `baseline` | 972 | 18 | 33 | 26 | 12 | 12 | 0 |
| `barcelos2026sex-and-gender` / `baseline` | 4,342 | 149 | 156 | 8 | 47 | 78 | 0 |
| `barcelos2026sex-and-gender` / `no-dkgm-no-stereotype-naming` | 4,342 | 149 | 157 | 8 | 47 | 78 | 0 |

Notes:
- In `barcelos2026person-birth` (20 source classes) and `barcelos2026sex-and-gender` (151 source classes), 2 source classes (`int` and `string`) are registered primitive datatypes mapped directly to XSD datatypes (`DK-DAT-01`) rather than declared as `owl:Class`.
- In `barcelos2026sex-and-gender`, all 47 `owl:NamedIndividual` resources are punned `owl:Class` resources participating in higher-order classification (`DK-HO-01`, `DK-HO-03`, `DK-INS-01`). Under `--dkgm-vocabulary none`, `owl:ObjectProperty` increases by 1 (156 → 157) because `dkgm:componentOf` is locally declared while `owl:imports <https://w3id.org/directkg/vocab/dkgm>` is omitted (`DK-GEN-04`).
- In `barcelos2024resiliont/best-effort-named-inverses`, `--inverse-properties named` produces 0 named inverse properties (no relation carries a source-end role name) and 34 anonymous `[ owl:inverseOf ... ]` expressions for reverse-side cardinality restrictions (`DK-INV-01`, `DK-REL-09`).

---

## 5. Verification results (D05)

### 5.1 RDF parsing, provenance correspondence, reproducibility, and local-information disclosure

1. **RDF parsing:** All 10 delivered Turtle artifacts (5 domain ontologies + 5 provenance sidecars) parsed cleanly with `rdflib 7.6.0`.
2. **Provenance correspondence (`DK-GEN-10`, `DK-GEN-11`, #54):**
   - All 5 sidecars contain **0 `prov:atLocation` triples** (confirming removal of all 11 pre-#54 local-path statements) and no substitute local filesystem path assertions.
   - All exact-byte SHA-256 checksums (`spdx:checksumValue`) match the actual `input/ontology.json`, `input/metadata.yaml` (ROSE only), and delivered `ontology.ttl` files byte-for-byte.
   - All 5 sidecars assert `schema:softwareVersion "0.0.0.dev1"`, `schema:name "ontology.ttl"`, `dcterms:isFormatOf` matching the generated ontology IRI, UTC `prov:endedAtTime`, and exact deterministic YAML effective configuration.
3. **Diagnostics consistency (`DK-DIAG-04`):** All 9 JSON diagnostic reports match the established shared report schema (`outcome` and `diagnostics[]` with nonempty `severity`, `code`, `message`, `effect`, `sources`, and `generated_iri`). Aborted runs (`exit 3`) deliver no ontology or provenance sidecar; `completed-with-errors` runs (`exit 1`) deliver recovered ontologies and sidecars with the triggering `ERROR` preserved in diagnostics; `completed` runs (`exit 0`) deliver ontologies and sidecars with 0 errors.
4. **Reproducibility:** Re-executing all 9 commands into an isolated temporary directory confirmed identical CLI exit codes (`3, 1, 3, 3, 1, 3, 0, 0, 0`), byte-identical JSON diagnostic reports for all 9 runs, exact RDF graph isomorphism (`rdflib.compare.isomorphic`) for all 5 ontologies, and 0 `prov:atLocation` triples in all 5 rerun sidecars.
5. **Local-information disclosure audit:** Automated full-tree scan across `examples/` and `documentation/` confirmed **0 occurrences** of local machine home paths, worktree paths, file-scheme URIs, usernames, or `prov:atLocation` predicates.

### 5.2 Empirical transformation-case coverage matrix (131 selection targets)

The complete 131-row **empirical** coverage matrix for the four selected models and nine post-#54 executions is recorded in [`coverage-matrix.csv`](coverage-matrix.csv), distinct from the **static potential** 8-model selection matrix preserved in [`eligible-model-coverage-matrix.csv`](eligible-model-coverage-matrix.csv) (§2.3). Every exercised case was verified programmatically against the actual post-#54 delivered RDF graphs and JSON diagnostics reports:

| D05 Disposition | Count | Share of 131 | Breakdown |
| --- | ---: | ---: | --- |
| **Verified** | **81** | 61.8% | 60 verified in baseline executions + 21 additional verified in supplementary executions. At least one representative occurrence per case checked directly against `transformation-specification.md`. |
| **Failed** | **0** | 0.0% | Zero specification conflicts or defects observed at `5469810e73f31ea7406cf3d97f11df5ef6685c9a`. |
| **Not exercised** | **0** | 0.0% | Every case present in the selected four-model, nine-execution plan was exercised and checked. |
| **Unavailable** | **50** | 38.2% | 26 cases absent from the entire screened OntoUML/UFO Catalog (0 positive witnesses) + 24 cases present only in excluded or unresolved Catalog candidates under D01/D02 (for example, `memberOf`/`subCollectionOf`/`subQuantityOf`, relator/mode derivations and material property chains, ordinary categorizer, subsetting, ordering, termination, and class name collisions). |
| **Total** | **131** | **100.0%** | |

---

## 6. Conditional artifact metadata assessment (D07 / META-01 / R08)

### 6.1 Four-way metadata boundary preserved

1. **Source-model metadata:** External Catalog `metadata.yaml` supplied as a transformation input where configured (exercised in `oliveira2022rose/best-effort-informed-id-metadata`).
2. **Generated ontology metadata:** Ontology-header RDF triples emitted into `ontology.ttl` under `DK-GEN-08` and `DK-GEN-09` (such as `rdfs:label`, `dcterms:title`, `mod:acronym`, `dcterms:contributor`, `dcat:keyword`, `dcterms:source`, `dcat:landingPage`, `dcterms:license`, and `owl:imports`).
3. **Transformation provenance:** Machine-readable execution provenance captured in `ontology.provenance.ttl` via `--provenance sidecar` (`DK-GEN-10`, `DK-GEN-11`).
4. **Descriptive metadata about published example artifacts (D07 scope):** Publication-level description of each example package's title, description, source, attribution, license, artifact formats, verified DirectKG version, and evidence status.

No publication-only metadata was injected into any source-model input or captured transformation output.

### 6.2 Assessment and disposition for #19

**Disposition:** **Do not create separate machine-readable companion metadata files** for the published result packages at this stage.

**Justification:**
- All R08 descriptive fields (title, description, source, attribution, license, artifact formats, verified DirectKG software version, and evidence status) are explicitly documented in each self-contained package's `README.md` and indexed in `examples/README.md` and `documentation/site/examples/index.md`.
- Machine-readable execution metadata (software identity and version, UTC timestamp, effective configuration, artifact formats, ontology IRI association, and exact-byte SHA-256 digests) is already delivered in `ontology.provenance.ttl` and `ontology-diagnostics.json`.
- DirectKG currently has no automated registry, catalog harvester, or downstream consumer that ingests per-example companion metadata files. Creating ad-hoc companion files now would require selecting an unstandardized schema/vocabulary before any consumer requirement exists (contrary to D07's guidance) and would duplicate descriptive fields maintained in the READMEs and provenance sidecars.
- **Input for subsequent #19 work:** If a future release or publication pipeline introduces automated discovery harvesting, Zenodo/FAIR packaging, or a cross-repository artifact catalog (for example under #19), separate companion metadata (such as RO-Crate, DCAT, or Codemeta/DataCite descriptors) can be added cleanly alongside each package `README.md` without altering the canonical `input/` or execution output artifacts.
