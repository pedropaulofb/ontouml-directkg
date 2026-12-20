# Empirical Evaluation, Revalidation Metrics, Licenses, and Provenance (`v1.0.0`)

| Field | Value |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-P2-EVIDENCE` |
| **Evidence Revision** | `ev-r3` *(removed leftover draft editorial note; `metadata.yaml` SHA-256 verified identical across `v1.0.0`, `4b4efe11`, and `artifact-inventory.json:L71`)* |
| **Software Baseline** | Tag `v1.0.0` (`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`) |
| **Post-Release Revalidation Ref** | `4b4efe111f7f27c8350855c6d67a04e752df38a0` (`PR #72` merge `a2b08d3753dfb975792687c2c454fd69f3bd4075`, Issue `#57`, executed against published PyPI `ontouml_directkg-1.0.0-py3-none-any.whl`, 70,420 bytes, SHA-256 `4b286e8fe3729c711fbc32134457cb50472e5d3efb3f981ec857b55ec96f29c1`) |
| **Verification Method** | Programmatically parsed directly from `artifact-inventory.json`, `coverage-matrix.csv`, `cardinality-witnesses.csv`, `profile-results.json`, and `examples/*` via Python; cross-checked against `evaluation-record.md` and `tests/coverage.md`. **No new conversions or cross-tool benchmarks were executed (`D-04`).** |

---

## 1. Evidence Tier Separation & Historical Lineage

| Tier / Capture Set | Source / Commit | Converter Version | Notes / Key Difference |
| --- | --- | --- | --- |
| **Test-suite inventory (`tests/coverage.md`)** | `v1.0.0` | pre-`#54` (`10,727`) → `#67` (`10,897`) → `v1.0.0` CI (`10,908`) | `tests/coverage.md` preserves chronological assignment entries. Definitive `v1.0.0` CI total verified in logs: **`10,464` converter/CLI + `444` release-tooling = `10,908` tests** (see `github-issues-and-ci-evidence.md`). |
| **Pre-`#54` `#36` capture** | `031ad878d6d47df1ae13ef83a5a1014b02260c1a` (`2026-12-08`) | `0.0.0.dev1` | Found **11 `prov:atLocation` triples** across 5 sidecars (2 each on 4 runs + 3 on ROSE). Triggered Issue `#54`. Never published. |
| **Post-`#54` `#36` baseline (at `v1.0.0` tag)** | `5469810e73f31ea7406cf3d97f11df5ef6685c9a` (`2026-12-09`) / `f29af98b...` | `0.0.0.dev1` | `0` `prov:atLocation`; pre-`#58`/`#59`/`#60`/`#67` graphs: `2,097`, `2,868`, `972`, `4,342`, `4,342` triples; DKGM `0.1.4` (32 vocab-only findings on `sex-and-gender`). |
| **Pre-`#67` / Post-`#67` refresh** | `b7e298e4...` / `fa0331f6...` (`2026-12-14`) | `0.0.0.dev1` | Added qualified object/data cardinalities, `dcterms:description`, local annotation declarations, and 17 provenance declarations (`2,181`, `2,973`, `1,005`→`1,031`, `4,493`→`4,497`, `4,493`→`4,497` triples). Pinned DKGM `0.1.4`. |
| **Post-release `v1.0.0` wheel revalidation (`PR #72` / `#57`)** | `a2b08d3753dfb975792687c2c454fd69f3bd4075` (`2026-12-17`) | **Published `1.0.0` wheel** | Identical domain graphs (RDF-isomorphic) to post-`#67`; byte-identical diagnostics for all 11 runs; resolves `dkgm` to **`0.1.5`** (**0** OWL 2 DL findings across all closures!). Environment: Python `3.12.16`, `Linux x86_64`, `rdflib 7.6.0`, `PyYAML 6.0.4`, `pyparsing 3.3.4`, `pip 26.3.1`. |

*Note on `v1.0.0` tag vs. `4b4efe11`:* `v1.0.0` tagged `examples/` still recorded `0.0.0.dev1` outputs (citing `DKGM 0.1.4` in `sex-and-gender/README.md`). Post-release `PR #72` refreshed `examples/` using the unmodified published `1.0.0` wheel.

---

## 2. D05 Model Selection Methodology & Excluded Counterfactuals

From `documentation/verification/real-world-examples/evaluation-record.md` (at `v1.0.0`):
- **Targeted minimum-set optimization (`targeted-solver-results.json`):**
  - `confirmed` (recomputed baseline, **6** eligible models): static potential **64/131** cases, 5 selected models, 10 runs (superseded).
  - **`including_both_health_ri_extracts` (approved final plan, 8 eligible models):** static potential **81/131** (+17 gain), **4 selected models**, **9 runs** (4 baseline + 5 supplementary). The 4 dominated eligible models (`duarte2023dblp`, `jochumsson2026hazard`, `oliveira2026mortgage`, `silva2026affective-learning`) add **0** unique cases beyond the selected 4.
  - **`including_all_five_targets` (counterfactual only, 11 models):** static potential **96/131** (+32 gain), 7 selected models, 14 runs. **Excluded** because 3 candidates carried unresolved rights/completeness holds:
    1. `lindeberg2022simple-ontorights`
    2. `pinheiro2024api`
    3. `cheng2026rojm`
- **Source model sizes (verified from `examples/*/README.md`):**
  - `barcelos2024resiliont`: 56 classes, 80 relations, 160 association-end properties, 81 generalizations, 18 gen-sets, 10 packages, 32 diagrams.
  - `oliveira2022rose`: 63 classes, 86 relations, 172 association-end properties, 23 generalizations, 8 gen-sets, 4 packages, 7 diagrams.
  - `barcelos2026person-birth`: 20 classes (incl. `int`, `string`), 12 relations, 59 properties, 9 generalizations, 3 gen-sets, 12 enum literals (`Month`), 5 packages, 6 diagrams.
  - `barcelos2026sex-and-gender`: 151 source classes (incl. `int`, `string`), 149 `owl:Class` emitted, 47 punned `owl:NamedIndividual` classes, 7 explicit `«instantiation»` associations (discarded with warnings; `:Sex rdf:type :Sex_Axis` supplied by categorizer), 2 complete singleton class gen-sets.

### 2.1 Author-Overlap Disclosure (Verified from `examples/*/README.md`)

- **Pedro Paulo F. Barcelos** (creator of OntoUML DirectKG) is a **co-author / contributor on 3 of the 4 selected models**:
  1. `barcelos2024resiliont` (first author; with Calhau, Oliveira, Sales, Gailly, Poels, Guizzardi)
  2. `barcelos2026person-birth` (first contributor; with van Ulzen, Groeneveld, Konrad, Khalid, Zhang, Trompert, Vos)
  3. `barcelos2026sex-and-gender` (first contributor; same 8 Health-RI contributors)
- **Not authored by Barcelos:** `oliveira2022rose` (Oliveira, Sales, Baratella, Fumagalli, Guizzardi).
- **Cross-model co-author overlap:** Ítalo Oliveira, Tiago Prince Sales, and Giancarlo Guizzardi co-authored both `barcelos2024resiliont` and `oliveira2022rose`.

---

## 3. Programmatically Verified `v1.0.0` Wheel Revalidation Metrics (All 11 Runs)

Parsed directly from `documentation/verification/v1.0.0-example-revalidation/artifact-inventory.json` (at `4b4efe11`). Every CLI run was executed **twice** (`2026-12-17T15:46Z`) and reproduced identical exit codes, outcomes, diagnostic events, RDF-isomorphic ontologies, and normalized sidecars.

| # | Model / Configuration | Non-Default Flags (besides `--base-iri`, `--output`, `--diagnostics-file`) | Exit | Outcome | `E` / `W` / `I` | Ont. Triples (Pre-`#67`) | `dcterms:description` | Cards (QO / QD / UD) | Prov. Triples / Decls | Ont. SHA-256 (first 12) |
| ---: | --- | --- | ---: | --- | :---: | ---: | ---: | :---: | :---: | --- |
| 1 | `introductory` / `getting-started` | `--iri-strategy id --language pt-BR --provenance none` | `0` | `completed` | `0 / 0 / 2` | `20` (`20`) | `0` | `0 / 0 / 0` | — | `d54f8cca66ce` |
| 2 | `binary-relation` / `primary` | `--provenance none` | `0` | `completed` | `0 / 0 / 3` | `39` (`39`) | `0` | `2 / 0 / 0` | — | `fb45d7b29e98` |
| 3 | `barcelos2024resiliont` / `baseline` | `--provenance sidecar` | `3` | `aborted` | `1 / 16 / 56` | — | — | — | — | — |
| 4 | `barcelos2024resiliont` / `best-effort-named-inverses` | `--provenance sidecar --input-policy best-effort --inverse-properties named` | `1` | `completed-with-errors` | `1 / 73 / 156` | `2,181` (`2,181`) | `0` | `83 / 0 / 0` | `45` / `17` | `ebee669670df` |
| 5 | `barcelos2024resiliont` / `allow-missing-stereotypes` | `--provenance sidecar --stereotype-policy allow-missing` | `3` | `aborted` | `1 / 0 / 0` | — | — | — | — | — |
| 6 | `oliveira2022rose` / `baseline` | `--provenance sidecar` | `3` | `aborted` | `1 / 29 / 66` | — | — | — | — | — |
| 7 | `oliveira2022rose` / `best-effort-informed-id-metadata` | `--provenance sidecar --input-policy best-effort --inverse-properties informed --iri-strategy id --metadata-file .../metadata.yaml --relation-labels generated` | `1` | `completed-with-errors` | `1 / 88 / 144` | `2,973` (`2,973`) | `0` | `98 / 0 / 0` | `52` / `17` | `8aac829cfb93` |
| 8 | `oliveira2022rose` / `require-known-stereotypes` | `--provenance sidecar --stereotype-policy require-known` | `3` | `aborted` | `1 / 0 / 0` | — | — | — | — | — |
| 9 | `barcelos2026person-birth` / `baseline` | `--provenance sidecar` | `0` | `completed` | `0 / 10 / 44` | `1,031` (`1,005`) | `18` | `31 / 26 / 0` | `45` / `17` | `fa4f4c45388e` |
| 10 | `barcelos2026sex-and-gender` / `baseline` | `--provenance sidecar` | `0` | `completed` | `0 / 136 / 243` | `4,497` (`4,493`) | `149` | `149 / 4 / 3` | `45` / `17` | `515ee313987b` |
| 11 | `barcelos2026sex-and-gender` / `no-dkgm-no-stereotype-naming` | `--provenance sidecar --dkgm-vocabulary none --no-stereotype-relation-naming` | `0` | `completed` | `0 / 148 / 243` | `4,497` (`4,493`) | `149` | `149 / 4 / 3` | `45` / `17` | `8449c4116c9c` |

*Totals verified programmatically:*
- **Runs:** 11 configurations (2 controls + 9 real-world); 4 `aborted` (exit `3`), 2 `completed-with-errors` (exit `1`), 5 `completed` (exit `0`).
- **`dcterms:description` values:** `0 + 0 + 0 + 0 + 18 + 149 + 149 =` **`316`**.
- **Cardinality witnesses (`cardinality-witnesses.csv`, SHA-256 `61cef877b639de4b4a74152963109ac916a3b6f7112aaf82f8c123f6beef270b`, 552 rows):**
  - `qualified_object`: **`512`** (`2 + 83 + 98 + 31 + 149 + 149`)
  - `qualified_data`: **`34`** (`26 + 4 + 4`)
  - `unqualified_data`: **`6`** (`3 + 3`, from 3 untyped `propertyType: null` attributes in `sex-and-gender`: `8KBbHJmAUygeKymZ`, `GyDpKTmGAqAEHBv.`, `NOglWTmAUygefi9q`, appearing in both runs)
  - Predicates: `minQualifiedCardinality` = `227`, `maxQualifiedCardinality` = `49`, `qualifiedCardinality` = `270`, `cardinality` = `6`.
  - Bounds: `1` = `545`, `2` = `3`, `3` = `4`.
- **Provenance sidecars (5 files, all at `4b4efe11`):**
  - **0 `prov:atLocation` triples** across all 5 sidecars.
  - **17 OWL entity declarations** each (`5 owl:Class` + `6 owl:ObjectProperty` + `6 owl:DatatypeProperty`).
  - `schema:softwareVersion "1.0.0"` in all 5 sidecars.
  - **11 exact-byte SHA-256 assertions** verified (5 source JSONs + 1 ROSE `metadata.yaml` + 5 delivered `ontology.ttl` files).
  - Full SHA-256s of `ontology.provenance.ttl` / `ontology-diagnostics.json`:
    - Run 1 diag: `69d7d40694d8000966cd7012cbb4b4138ec5ab5e007fbb69678648cddfe03592`
    - Run 2 diag: `1a0b0a9ee31f0b66f2126d6a7366be2cf8b23f6619692e0a3b292ceedd54378d`
    - Run 3 diag: `d23d12e9ba12ba3f1cb23307dad111cf9354afa80dd5445dfcad3f4fbf57b6ed`
    - Run 4 ont/prov/diag: `ebee669670dfe6166947c69ad5e50fb773d4baef02171f3a4715ee1085ca9558` / `a4f7ee6d1591887095a1c7d7a27bba23e935e422e12a27afe5a5ec64e348f372` / `0294c08c0ebbd6668e7887086559113b4255d43cdde0bc1ddfaf29f4ad1c9a3b`
    - Run 5 diag: `a4edd95569a47d2881fa6b390c062db01b11fb09ce48ea0b1f8df5763886778c`
    - Run 6 diag: `a19eb4d8738baa0d07ed4c9f58c41eb5900c6789971da17e507ba6e9c3c327ba`
    - Run 7 ont/prov/diag: `8aac829cfb93a50d0a9e618d24e9bd41910297b4e92fbdfbd975c96f2e231542` / `ffac6f87e6e2e1b83510e90d560cd7d7da927c9b4bb0a06bdf594de850df2875` / `14dbd13dfa78a8c4ef802661039041138c8373b2f3ab98fe477178051bdc6175`
    - Run 8 diag: `7687fb5b95b4299a54b09ca038054688cb2a710fca8e56bd61d699fd00110d96`
    - Run 9 ont/prov/diag: `fa4f4c45388ee0135d7da0a10a5a87fba8bfb2a6023f646d894af7cd7a114288` / `1eba42b9f8d289f38df7f4189072bbf1c63fff79ba6b6a0343383ace3a3beff0` / `30a004c8a16c1007e2aa1c6312668c3c1d70af676a5f827234c9c1c802605d66`
    - Run 10 ont/prov/diag: `515ee313987bae5665ebe07ec56f67b42a73ff671ae014cf874065635ab960e5` / `f5666f7526c38f00366a0408428dad99d47f843bd7940754be72e768088d9d7e` / `0469ce9998bf57e8670a754eadbdd00073f006e5a22a928a88f69ee29cd05fbc`
    - Run 11 ont/prov/diag: `8449c4116c9c39d010d3c6f2a85150505d60a0bdef00c8f66c79f0fa704cd4b7` / `47bb757664ea3eded11427efeed5d9ba5a7d8c99256bba2ee9ffff5aa952b8f3` / `108820d17b5a0eebd53232b88d944a2ef7bccb5477cae1c4a3941c56cdd3efea`

---

## 4. D05 Empirical Coverage Matrix (`131` Cases) & Complete Breakdown of All `50` Unavailable Cases

Verified programmatically from `documentation/verification/v1.0.0-example-revalidation/coverage-matrix.csv` (Git blob `9ddcf18eb3c5f8252d2f61227a0e513dc61ab1ce`, SHA-256 `a3f4f92074ec020f2b6b2ba8b47638b9708785fa3a70b36f286325c8c4c97052`; `artifact-inventory.json` blob `505d727976374a3f70b94ad05cf67720ea684cd4`, SHA-256 `869938ee515be5f701a568c25b7a669a348015113de5f7cdad021e3e031d952a`):
- **Verified:** **`81`** (`60` baseline + `21` supplementary witnesses; `61.8%`)
- **Failed:** **`0`** (`0.0%`)
- **Not exercised (within selected plan):** **`0`** (`0.0%`)
- **Unavailable:** **`50`** (`38.2%`), comprising exactly **3 Adviser gap categories**:
  - `no_positive_witness_from_screen`: **23**
  - `no_direct_source_prerequisite_in_screened_exports`: **3** (`G07.description`, `L04.project`, `L06.unresolved`) — *combined `23 + 3 = 26` absent from the entire screened Catalog!*
  - `only_supported_on_unresolved_candidates`: **24** (present only on excluded/unresolved candidates)

| # | Case ID | Provision(s) | Adviser Gap Status | Title |
| ---: | --- | --- | --- | --- |
| 1 | `G07.description` | `DK-LBL-02` | `no_direct_source_prerequisite_in_screened_exports` | Nonempty project description |
| 2 | `L04.project` | `DK-LBL-02` | `no_direct_source_prerequisite_in_screened_exports` | Single project language governing otherwise untagged text |
| 3 | `L06.unresolved` | `DK-LBL-02; DK-DIAG-19` | `no_direct_source_prerequisite_in_screened_exports` | Ambiguous project language on otherwise untagged source text |
| 4 | `G10.duplicate-member` | `DK-GEN-12` | `no_positive_witness_from_screen` | Repeated references to the same generalization |
| 5 | `G10.mixed` | `DK-GEN-12` | `no_positive_witness_from_screen` | Mixed class/relation generalization or set |
| 6 | `C10` | `DK-CLS-09` | `no_positive_witness_from_screen` | Partial recovery of class generalization-set constraints |
| 7 | `H04.multiple` | `DK-HO-04` | `no_positive_witness_from_screen` | One specific classified by two distinct usable categorizers |
| 8 | `H04.recovery` | `DK-HO-04` | `no_positive_witness_from_screen` | Unusable categorizer or incomplete categorized-set recovery |
| 9 | `A06` | `DK-DAT-04` | `no_positive_witness_from_screen` | Void attributes |
| 10 | `A12` | `DK-PROP-03` | `no_positive_witness_from_screen` | Redefinition |
| 11 | `A15` | `DK-PROP-06` | `no_positive_witness_from_screen` | `begin`/`end` annotations |
| 12 | `A16` | `DK-DAT-02; DK-IRI-10` | `no_positive_witness_from_screen` | Primitive normalization and multilingual selection |
| 13 | `R02` | `DK-REL-01` | `no_positive_witness_from_screen` | Compatible primitive-datatype-valued relation |
| 14 | `R12` | `DK-REL-18` | `no_positive_witness_from_screen` | Comparative-quality derivation |
| 15 | `R13.contradictory` | `DK-REL-11` | `no_positive_witness_from_screen` | Contradictory numeric interval retained as written |
| 16 | `N01.fallback` | `DK-IRI-03-04` | `no_positive_witness_from_screen` | Unnamed or unusable class/attribute uses source-ID fallback |
| 17 | `N06` | `DK-IRI-10` | `no_positive_witness_from_screen` | Multilingual naming |
| 18 | `L04.localized` | `DK-LBL-02` | `no_positive_witness_from_screen` | Explicit local language on source-authored text |
| 19 | `L06.malformed` | `DK-LBL-02; DK-DIAG-19` | `no_positive_witness_from_screen` | Malformed source-language carrier and recovery |
| 20 | `X03` | `DK-REL-07` | `no_positive_witness_from_screen` | Ambiguous grounding chain omission |
| 21 | `X07` | `DK-REL-01` | `no_positive_witness_from_screen` | Per-axiom simplicity gate |
| 22 | `X17.attribute` | `DK-ATT-01; DK-DIAG-05` | `no_positive_witness_from_screen` | Best-effort handling of structurally invalid attribute |
| 23 | `X17.fatal-id` | `DK-DIAG-05` | `no_positive_witness_from_screen` | Duplicate declaration ID aborts regardless of input policy |
| 24 | `X17.root` | `DK-DIAG-05` | `no_positive_witness_from_screen` | Source project lacks supported root or cannot be parsed |
| 25 | `X17.missing-cardinality` | `DK-DIAG-09` | `no_positive_witness_from_screen` | Omitted cardinality field and warning distinct from explicit null |
| 26 | `X17.empty-set` | `DK-DIAG-12` | `no_positive_witness_from_screen` | Explicit empty generalization set ignored with diagnostic |
| 27 | `C05.extensional` | `DK-CLS-01; DK-CLS-05` | `only_supported_on_unresolved_candidates` | Explicit positive extensional flag |
| 28 | `C12.empty` | `DK-CLS-11` | `only_supported_on_unresolved_candidates` | Explicit empty enumeration |
| 29 | `C12.literals` | `DK-CLS-11` | `only_supported_on_unresolved_candidates` | Malformed enumeration or non-enumeration literals |
| 30 | `H02` | `DK-HO-02` | `only_supported_on_unresolved_candidates` | Ordinary categorizer |
| 31 | `A08.minimum` | `DK-ATT-03` | `only_supported_on_unresolved_candidates` | Positive minimum with unbounded attribute maximum |
| 32 | `A11` | `DK-PROP-03` | `only_supported_on_unresolved_candidates` | Subsetting |
| 33 | `A14` | `DK-PROP-05` | `only_supported_on_unresolved_candidates` | Ordering annotations |
| 34 | `R03` | `DK-REL-01` | `only_supported_on_unresolved_candidates` | Incompatible datatype-valued relation |
| 35 | `R08` | `DK-REL-05` | `only_supported_on_unresolved_candidates` | Material grounding-based name |
| 36 | `R09` | `DK-REL-08` | `only_supported_on_unresolved_candidates` | Relator derivation omission |
| 37 | `R10` | `DK-REL-08` | `only_supported_on_unresolved_candidates` | Mode derivation omission |
| 38 | `R11` | `DK-REL-17` | `only_supported_on_unresolved_candidates` | Unsupported relation-valued endpoints |
| 39 | `S04` | `DK-REL-01` | `only_supported_on_unresolved_candidates` | Termination |
| 40 | `S13` | `DK-REL-19` | `only_supported_on_unresolved_candidates` | `memberOf` |
| 41 | `S14` | `DK-REL-19` | `only_supported_on_unresolved_candidates` | `subCollectionOf` |
| 42 | `S15` | `DK-REL-19` | `only_supported_on_unresolved_candidates` | `subQuantityOf` |
| 43 | `N03.class` | `DK-IRI-07; DK-PROP-02` | `only_supported_on_unresolved_candidates` | Class name collision requiring disambiguation |
| 44 | `X01` | `DK-REL-07` | `only_supported_on_unresolved_candidates` | Relator-grounded chain |
| 45 | `X02` | `DK-REL-07` | `only_supported_on_unresolved_candidates` | Mode-grounded chain |
| 46 | `X04` | `DK-REL-07` | `only_supported_on_unresolved_candidates` | Same-class grounding chain omission |
| 47 | `X05` | `DK-REL-07` | `only_supported_on_unresolved_candidates` | Omit conflicting constraints |
| 48 | `X06` | `DK-REL-07` | `only_supported_on_unresolved_candidates` | Preserve conflicting constraints |
| 49 | `X17.endpoint` | `DK-DIAG-03; DK-REL-01` | `only_supported_on_unresolved_candidates` | Best-effort omission of a structurally invalid relation |
| 50 | `X17.other` | `DK-DIAG-05; DK-DIAG-11-12` | `only_supported_on_unresolved_candidates` | Other naturally occurring structural recovery |

---

## 5. OWL 2 DL Profile Findings (`profile-results.json`, SHA-256 `bb31e58b79461c4bd8445eb6ecc7a49bbd5f0a06a66fa76b63fafa1749d6d4eb`)

- **Checker:** `OWL API 4.5.29 OWL2DLProfile (ROBOT 1.9.7 jar)` (jar SHA-256 `91890c2e83d0f092dd08731376f154b36610544cfbe8685337a1bf7244ccaa2d`), `openjdk 21.0.13.1`.
- **Scope:** **26 checks** covering syntax and global restrictions ONLY (logical consistency, entailment, and arbitrary inputs are outside scope).
- **Results:**
  - `DKGM 0.1.5` asserted (`closure=1`): **`0` findings**.
  - `DKGM 0.1.4` asserted (`closure=1`): **`32` `root|UseOfUndeclaredAnnotationProperty` findings**.
  - **All 6 import-enabled example ontologies × `DKGM 0.1.5` (`closure=2`):** **`0` findings** (6/6 clean).
  - **All 6 import-enabled example ontologies × `DKGM 0.1.4` (`closure=2`):** **`32` `import|UseOfUndeclaredAnnotationProperty` findings each** (all 32 originate in `0.1.4`).
  - **Import-disabled `sex-and-gender/no-dkgm-no-stereotype-naming` asserted (`closure=1`):** **`0` findings**.
  - **All 5 provenance sidecars asserted (`closure=1`):** **`0` findings** (5/5 clean).
  - **Asserted-only (without resolving import):** `sex-and-gender/baseline` reports **`8` `root|UseOfUndeclaredObjectProperty` findings** (references to `dkgm:componentOf` without resolving import); the other 6 asserted ontologies report `0`.

---

## 6. Appendix A Checksums & Verbatim License/Attribution Summary

### 6.1 Canonical Repository & Input Checksums (Identical at `v1.0.0` and `4b4efe11`)

| Path | Bytes | Git Blob SHA | Exact SHA-256 |
| --- | ---: | --- | --- |
| `LICENSE` | 11,357 | `261eeb9e9f8b2b4b0d119366dda99c6fd7d35c64` | `c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4` |
| `CITATION.cff` | 1,488 | `cec45f850e58afabd452906cf007ff645c330ecb` | `2e53641b3365e20defbb52f4c36962f34718b3b29f8d8ba52a60a261df63deaf` |
| `pyproject.toml` | 1,709 | `6708c6a20e7347d2036f728ea568ea27269265e1` | `3d5356677b34dff44df058e900a1774f8595345ec1843c5e4c43e002e6e44e55` |
| `documentation/specification/transformation-specification.md` | 554,628 | `1525dcb45bb5582733a3a5791cb5a170d570949c` | `b08947826fcfda3048ccf8a735589758d1f7e3d097cee59714fdf7978bc47b58` |
| `documentation/specification/open-design-issues.md` | 9,091 | `146678e026ff1414562817ce7aa002c75735cc17` | `b6fd99b15575272bbf1f9550be783d00c805efe252198d8f2a9a89ea05b3dbdd` |
| `documentation/site/assets/images/directkg-gufo-disjointness.svg` | 8,014 | `d9181f5487ce6daccd8490c4f26cd7000dbddcad` | `8ff2c0eb76c8d17dae06f48b93fb4c0ec215685340ce1279eab865949cc3b547` |
| `documentation/site/examples/files/classes-and-attributes.json` | 2,781 | `5aa0d8dfa2bc07b2f5e71deb85e37487fa80d68c` | `2b7e103a7bc3f984527c4ec0a3e2abb615c046a8c566b2f24b0c98ac4f1bfa47` |
| `documentation/verification/binary-relation-example/input.json` | 2,636 | `67e74f5af2bfe58b597be6a2a325f6749b6fc63a` | `f5ba330d598f62c46fa1e4a590c9100ed379e75642fd5ddf1ab3fda0d15be0c5` |
| `examples/barcelos2024resiliont/input/ontology.json` | 453,931 | `19f198a641989c84fe9d445890a450fbff784795` | `bc8c3e99670dfea5b504f2cb609ae0414bfd03eea866de30c283217b85e5c93e` |
| `examples/oliveira2022rose/input/ontology.json` | 285,234 | `dcd10391d2417897f1016e407c1f16edcf235890` | `4d05dad4c4fb93d87bc0f5cf039dded6cf3124af437e57b89e0067bbdba6a9d5` |
| `examples/oliveira2022rose/input/metadata.yaml` | 864 | `abac1ddaad348848bc9640ad0b87322d0c46cef0` | `26500ac5dd353c8d2539b38db641a084c04af0a2fc6897b9ca50df0229806408` |
| `examples/barcelos2026person-birth/input/ontology.json` | 94,801 | `d93b019d642e3026bce075cf9feea90c7c0aafca` | `5f79ef4212672d38a8de890355879bda771bb60fcc92965efe4748b956218a08` |
| `examples/barcelos2026sex-and-gender/input/ontology.json` | 1,232,048 | `8a055da54d0b150f125726b2a5e3fef269ba90be` | `0a03dea2599744650118e4a74cafeff753c659ce9ed33fc46ed2e5dcd59e5622` |

### 6.2 Verbatim Third-Party Notices & Adaptation Disclosures (`D-06`)

- **`barcelos2024resiliont`:** **Apache License 2.0** (`examples/barcelos2024resiliont/LICENSE`, 201 lines). Preserve attribution, license notice, and upstream credits to COVER (Sales et al., 2018) and Capabilities Ontology (Calhau et al., 2023). No modifications to `input/ontology.json`. Historical `ontouml-vp-plugin` version unverified.
- **`oliveira2022rose`:** **MIT License** (`examples/oliveira2022rose/LICENSE`, 21 lines): verbatim copyright line **`Copyright (c) 2022 CORE: Conceptual and Cognitive Modelling Research Group`**. Editorial history per `input/metadata.yaml`: draft/external diagrams removed before OntoUML/UFO Catalog publication. No modifications for DirectKG evaluation. Exporter version unverified.
- **`barcelos2026person-birth`:** **CC BY 4.0** (linked in README; no standalone `LICENSE` file). Credit Health-RI Semantic Interoperability Initiative & all 8 contributors (Barcelos, van Ulzen, Groeneveld, Konrad, Khalid, Zhang, Trompert, Vos); link parent HRIO v2.0.0 (`doi:10.5281/zenodo.20219613`), Catalog extract, and CC BY 4.0; indicate DirectKG transformation. Exporter version unverified.
- **`barcelos2026sex-and-gender`:** **CC BY 4.0** (linked in README; no standalone `LICENSE` file). Same credit/links **plus mandatory pre-existing adaptation note:** relative to parent HRIO v2.1.0, the published Catalog extract contains generalization list-order differences, description/synonym updates on 2 classes inside the package, and supporting-element adjustments outside the package (3 cleared attribute type references, reduced membership of living-status generalization set, trimmed `Person` property list). Exporter version unverified.

### 6.3 Short Verified Excerpts Safe Under `D-06` (File Path + Line Ranges)

- **Binary-relation qualified object cardinalities & annotations** (first-party Apache-2.0): `documentation/verification/binary-relation-example/output.ttl`, L1–L49 (at `4b4efe11`).
- **Binary-relation JSON diagnostics** (first-party Apache-2.0): `documentation/verification/binary-relation-example/diagnostics.json`, L1–L47 (at `4b4efe11`).
- **Provenance sidecar (`17` declarations, `0` `prov:atLocation`, SHA-256)** (CC BY 4.0 transformed output): `examples/barcelos2026person-birth/baseline/ontology.provenance.ttl`, L1–L83 (at `4b4efe11`).
- **DKGM `0.1.5` Turtle** (CC BY 4.0): `vocabulary/versioned/dkgm-vocabulary-v0.1.5.ttl`, L1–L106 (at `v1.0.0`).
- **ROSE Catalog `metadata.yaml` excerpt** (MIT): `examples/oliveira2022rose/input/metadata.yaml`, L1–L30 (at `v1.0.0`).
