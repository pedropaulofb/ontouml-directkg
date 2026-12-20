# DKGM Vocabulary, Provenance, and Conceptual Diagram Audit (`v1.0.0`)

| Field | Value |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-P2-EVIDENCE` |
| **Evidence Revision** | `ev-r1` |
| **Software Baseline** | Tag `v1.0.0` (`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`). **Zero changes** exist in `vocabulary/` or `src/ontouml_directkg/` between `v1.0.0` and `4b4efe111f7f27c8350855c6d67a04e752df38a0`. |
| **DKGM Latest at `v1.0.0`** | `0.1.5` (`https://w3id.org/directkg/vocab/dkgm/0.1.5`, CC BY 4.0) — verified byte-identical between `vocabulary/versioned/dkgm-vocabulary-v0.1.5.ttl` and `vocabulary/latest/dkgm-vocabulary.ttl`. |
| **Verification Tooling Note** | `rdflib` is not installed in the system Python on this host; TTL metadata, declarations, property chains, and unified diffs were parsed deterministically directly from `git show v1.0.0:...`. Exact full RDF triple counts are NOT asserted here beyond verified declaration/axiom counts and diffs (do not infer triple counts from line counts). |

---

## 1. Version-by-Version Audit of `vocabulary/versioned/dkgm-vocabulary-v0.1.0..0.1.5.ttl`

All six versions declare ontology IRI `https://w3id.org/directkg/vocab/dkgm`, term namespace `https://w3id.org/directkg/vocab/dkgm#`, creator `<https://orcid.org/0000-0003-2736-7817>` (`"Pedro Paulo Favato Barcelos"`), `dcterms:created "2026-09-28T12:19:26+02:00"^^xsd:dateTime`, and license `<https://creativecommons.org/licenses/by/4.0/>` (**CC BY 4.0** — separate from the DirectKG software's Apache-2.0 license).

| Version | `owl:versionIRI` | `dcterms:modified` | Lines / Bytes | Git Blob SHA | Exact SHA-256 | `owl:ObjectProperty` / Chains / `owl:AnnotationProperty` Decls | Verified Diff Summary vs. Prior Version |
| --- | --- | --- | ---: | --- | --- | :---: | --- |
| `0.1.0` | `.../dkgm/0.1.0` | `2026-09-28T10:49:25Z` | 59 / 3,349 | `5d5c99700d1afff9b8ed7165dd13b4b3d0710a91` | `73b823f1a317143109f51fa459278caac55feff17cbba6963cf247c6ccd16cf8` | 4 / 3 / 0 | Initial release: 4 properties (`memberOf`, `subCollectionOf`, `subQuantityOf`, `componentOf`), 3 chains, `skos:definition`, `rdfs:label`, `rdfs:comment`, `rdfs:seeAlso` (OntoUML RTD). |
| `0.1.1` | `.../dkgm/0.1.1` | `2026-10-23T19:30:12+00:00` | 63 / 4,691 | `b8f66ab08a1d33b77efcfa8b0f5b0bd0b274e87c` | `83876e698f5b66144cd7589b3fc1f5b3d4b5288c094310733711ccb137f05b48` | 4 / 3 / 0 | Adds `owl:priorVersion`, `rdfs:isDefinedBy`, ontology `rdfs:seeAlso` (`docs`, `git`), ontology-level `skos:scopeNote` (no formal domain/range; generic props not asymmetric), and `skos:example`/`skos:scopeNote` on `memberOf` and `componentOf`. Re-serialized canonically. **Identical logical core.** |
| `0.1.2` | `.../dkgm/0.1.2` | `2026-11-30T13:38:23+00:00` | 64 / 4,848 | `b47914189804ca8b31003872aa2c93eaaa9dd7c1` | `35c06ae9b2de08ee936cd58d7b6d3891f494fe9537c51ac9278733facf68b63d` | 4 / 3 / 0 | Citation-only update: adds `dcterms:bibliographicCitation`, updates `owl:priorVersion`, `owl:versionIRI`, `owl:versionInfo`, `dcterms:modified`. **Identical logical core.** |
| `0.1.3` | `.../dkgm/0.1.3` | `2026-11-30T14:22:49+00:00` | 73 / 5,201 | `8f44a109a30af4ac603eb2a47909f73f3a77a038` | `074e1c867784e586ba074de65b15019c88148a54be527902146cee2c437ccfc0` | 4 / 3 / 0 | Descriptive metadata: adds `dcat:` prefix, 7 `dcat:keyword` literals, `dcat:landingPage <https://w3id.org/directkg/vocab/dkgm/docs>`. Updates version/citation/modified. **Identical logical core.** |
| `0.1.4` | `.../dkgm/0.1.4` | `2026-11-30T15:36:31+00:00` | 78 / 6,328 | `6663d8366390dc400acf06d3441154820e8f3e30` | `9b9f090980adbbea23f348f0036f58121cb5ce2841061e51d6dac05b5088ec8b` | 4 / 3 / 0 | Adds `skos:example` on `componentOf`, and `skos:example` + `skos:scopeNote` on `subQuantityOf` and `subCollectionOf`. Updates version/citation/modified. **Identical logical core.** |
| `0.1.5` | `.../dkgm/0.1.5` | `2026-12-15T10:24:57+00:00` | 106 / 6,980 | `c28be2480f9728c5f1e1df500282f9c0e9f9b07c` | `56510626ce6946e30918ebf503d2967df17542257654be1a203dffacb6fbfb3c` | 4 / 3 / **14** | Adds **14 `owl:AnnotationProperty` declarations** (resolving the 32 OWL 2 DL `UseOfUndeclaredAnnotationProperty` findings seen in `0.1.4`; see §2 below and `evaluation-and-licenses.md`). Updates version/citation/modified. **Identical logical core.** |

### 1.1 Logical-Core Equivalence (`DKGM 0.1.0`–`0.1.5`, Specifically `0.1.1` vs. `0.1.5`)

Across all six versions (`0.1.0` through `0.1.5`), the logical OWL core is **100% identical**:
- **4 `owl:ObjectProperty` terms:** `dkgm:memberOf`, `dkgm:subCollectionOf`, `dkgm:subQuantityOf`, `dkgm:componentOf`.
- **3 `owl:propertyChainAxiom` axioms:**
  1. `dkgm:memberOf owl:propertyChainAxiom ( dkgm:memberOf dkgm:subCollectionOf ) .`
  2. `dkgm:subCollectionOf owl:propertyChainAxiom ( dkgm:subCollectionOf dkgm:subCollectionOf ) .`
  3. `dkgm:subQuantityOf owl:propertyChainAxiom ( dkgm:subQuantityOf dkgm:subQuantityOf ) .`
- **Non-transitivity of `dkgm:componentOf`:** NO `owl:TransitiveProperty` typing and NO `owl:propertyChainAxiom` are asserted. The `rdfs:comment` states transitivity depends on context; `skos:scopeNote` (from `0.1.1` onward) explicitly clarifies that absence of a transitivity axiom leaves transitivity unspecified rather than asserting universal intransitivity.
- **No formal domain/range or asymmetry on generic properties:** `skos:scopeNote` states that references to collectives, quantities, and functional complexes are intended-use descriptions, not formal `rdfs:domain`/`rdfs:range`, and that source-specific asymmetric subproperties do not make generic DKGM properties asymmetric.
- **Independence from gUFO:** Contains zero `owl:imports` of gUFO and zero alignment axioms (`owl:equivalentProperty`, `rdfs:subPropertyOf`, etc.) to gUFO.

### 1.2 The 14 `owl:AnnotationProperty` Declarations Added in `DKGM 0.1.5` (L11–L37)

1. `dcterms:bibliographicCitation`
2. `dcterms:created`
3. `dcterms:creator`
4. `dcterms:description`
5. `dcterms:license`
6. `dcterms:modified`
7. `dcterms:title`
8. `vann:preferredNamespacePrefix`
9. `vann:preferredNamespaceUri`
10. `skos:definition`
11. `skos:example`
12. `skos:scopeNote`
13. `dcat:keyword`
14. `dcat:landingPage`

*(Confirmed absent in `0.1.0`–`0.1.4`; confirmed present in `0.1.5` and `vocabulary/latest/dkgm-vocabulary.ttl`.)*

---

## 2. Reconciliation: `DKGM 0.1.1` vs. `0.1.5` vs. Historical `0.1.4`

- **Why `0.1.1` appears in `DK-GEN-04` and `src/ontouml_directkg/dkgm.py`:** `DK-GEN-04` (`transformation-specification.md:L330`) pins `DKGM 0.1.1` (blob `b8f66ab0...`, referencing commit `49122ec45a38378cf1fac0d6eae82456f4dedd5e`) as the **reference artifact for `--dkgm-vocabulary embed`**, which emits **only the logical core** (4 `owl:ObjectProperty` + 3 `owl:propertyChainAxiom`, excluding ontology header and all annotations). Accordingly, `dkgm.py:L1` states: `"""Vocabulary delivery for the DKGM 0.1.1 core specified by DK-GEN-04."""` Because `0.1.1` and `0.1.5` share the exact same logical core, `embed` output is logically identical to embedding `0.1.5`'s core without annotations.
- **Why `0.1.5` is the latest bundled vocabulary at `v1.0.0`:** Independently published via workflow run `49526700398` (pre-tag prerequisite recorded in Issue `#16` / `#17`) on `2026-12-15` to add the 14 `owl:AnnotationProperty` declarations without modifying the stable import IRI `https://w3id.org/directkg/vocab/dkgm` or logical core.
- **Why `0.1.4` appears in `v1.0.0`-tagged `examples/barcelos2026sex-and-gender/README.md` (L67):** At tag `v1.0.0`, the checked-in `examples/` outputs had not yet been refreshed post-release and still reflected pre-release `0.0.0.dev1` runs whose import resolved to `0.1.4` (yielding 32 vocabulary-only `UseOfUndeclaredAnnotationProperty` findings). Post-release PR `#72` (commit `a2b08d3`) refreshed those docs/outputs for the published `1.0.0` wheel, resolving the stable import to `0.1.5` (0 findings).

---

## 3. Provenance Module Audit (`src/ontouml_directkg/provenance.py` at `v1.0.0`)

Verified directly from `git show v1.0.0:src/ontouml_directkg/provenance.py` (118 lines) AND against all five delivered post-release `ontology.provenance.ttl` sidecars at `4b4efe11`:

- **Exact `SOFTWARE_VERSION`:** `"1.0.0"` (L18).
- **Important correction / clarification of declaration kinds:** `provenance.py` emits **zero `owl:AnnotationProperty` declarations**. Instead, `_DECLARATION_ENTITIES` (L20–L26) defines exactly **17 OWL entity declarations** used for execution provenance:
  - **5 `owl:Class`:** `prov:Activity`, `prov:Entity`, `prov:SoftwareAgent`, `schema:SoftwareApplication`, `spdx:Checksum`
  - **6 `owl:ObjectProperty`:** `prov:used`, `prov:wasAssociatedWith`, `prov:wasGeneratedBy`, `spdx:checksum`, `spdx:algorithm`, `dcterms:isFormatOf`
  - **6 `owl:DatatypeProperty`:** `prov:endedAtTime`, `prov:value`, `schema:name`, `schema:softwareVersion`, `dcterms:format`, `spdx:checksumValue`
  - **Verified in all 5 delivered `ontology.provenance.ttl` sidecars:** Every sidecar emits **exactly 17 declarations** (`5` `owl:Class` + `6` `owl:ObjectProperty` + `6` `owl:DatatypeProperty`).
  - *Note on `embedded` mode:* Because `dcterms:isFormatOf` is added only inside `output_provenance()` (sidecar mode, L109), `_declare_used_entities()` emits only actually-used roles (so `embedded` mode emits 16 unless `dcterms:isFormatOf` is otherwise present in the graph). Existing compatible typing is reused; incompatible typing suppresses re-declaration (`_PROPERTY_KINDS` check, L48–L52).
- **Confirmation of NO `prov:atLocation`:** `prov:atLocation` is **completely absent** from `provenance.py` (implementing Issue `#54`) and absent (`0` occurrences) from all five delivered sidecars at `4b4efe11`.
- **SHA-256 digest handling:** `_checksum()` (L55–L60) hashes exact in-memory `bytes` via `hashlib.sha256(content).hexdigest()` and emits `spdx:Checksum` with `spdx:algorithm spdx:checksumAlgorithm_sha256` and `spdx:checksumValue "<hex>"^^xsd:hexBinary`.
- **Activity & effective config:** `activity` uses `urn:uuid:<uuid4>` (L77); `software` uses `https://github.com/pedropaulofb/ontouml-directkg` (L78); configuration uses `yaml.safe_dump(..., allow_unicode=True, sort_keys=True, default_flow_style=False)` (L93–L94); `prov:endedAtTime` uses UTC `xsd:dateTime` (L95–L96).

---

## 4. Approved Figure Audit: `directkg-gufo-disjointness.svg` (`D-05`)

- **Path:** `documentation/site/assets/images/directkg-gufo-disjointness.svg` (identical at `v1.0.0` and `4b4efe11`)
- **Size / Checksums:** `8,014` bytes; Git blob `d9181f5487ce6daccd8490c4f26cd7000dbddcad`; SHA-256 `8ff2c0eb76c8d17dae06f48b93fb4c0ec215685340ce1279eab865949cc3b547`
- **Dimensions / Format:** Vector SVG, `width="1000" height="432" viewBox="0 0 1000 432"`, UTF-8, Apache License 2.0 (root `LICENSE`).
- **SVG `<title>`:** *"Class-level disjointness in gUFO versus DirectKG"*
- **Verified Alignment with `documentation/site/directkg-and-gufo.md` & `v1.0.0` Spec (`DK-CLS-03`–`04`):**
  - **Left panel (`gUFO`):** `:Person` `rdfs:subClassOf` `gufo:FunctionalComplex` `rdfs:subClassOf` `gufo:Object`; `:Employment` `rdfs:subClassOf` `gufo:Relator` `rdfs:subClassOf` `gufo:ExtrinsicAspect` `rdfs:subClassOf` `gufo:Aspect`; dashed `owl:disjointWith` between `gufo:Object` and `gufo:Aspect`. Matches `directkg-and-gufo.md` verbatim. *(Note: external gUFO ontology axioms were not re-parsed from the live gUFO URL during Phase 2; cite `directkg-and-gufo.md` and `lit:almeida2019gufo` once externally verified.)*
  - **Right panel (`DirectKG`):** Direct dashed `owl:disjointWith` between `:Person` (`«kind»`, ultimate sortal) and `:Employment` (`«relator»`, ultimate sortal). **Confirmed compliant with `DK-CLS-03` and `DK-CLS-04`:** both stereotypes belong to the ultimate-sortal set (`collective, kind, mode, quality, quantity, relator, type`), and DirectKG MUST serialize stereotype-based disjointness via pairwise `owl:disjointWith` (never `owl:AllDisjointClasses`).
- **Caption Caveat for Writers:** Label explicitly as an illustrative conceptual diagram (not a complete RDF graph), noting that DirectKG emits one directional `owl:disjointWith` triple per unordered pair (symmetric under OWL semantics) and does not reproduce the gUFO hierarchy.

---

## 5. Mandatory Separate DKGM Citation Records (`vocabulary/README.md`)

Per `README.md`, `vocabulary/README.md`, and `plan-r2` §3.2, **DKGM MUST be cited separately from the DirectKG converter software**:

1. **Latest bundled at `v1.0.0` (`vocab:dkgm-0.1.5`):**
   > Barcelos, P. P. F. (2026). *DirectKG Mereology Vocabulary*, version 0.1.5. https://w3id.org/directkg/vocab/dkgm/0.1.5 *(License: CC BY 4.0; SHA-256 `56510626ce6946e30918ebf503d2967df17542257654be1a203dffacb6fbfb3c`)*
2. **Embedded-core reference (`vocab:dkgm-0.1.1`):**
   > Barcelos, P. P. F. (2026). *DirectKG Mereology Vocabulary*, version 0.1.1. https://w3id.org/directkg/vocab/dkgm/0.1.1 *(License: CC BY 4.0; SHA-256 `83876e698f5b66144cd7589b3fc1f5b3d4b5288c094310733711ccb137f05b48`)*
3. **Pre-release comparison baseline (`vocab:dkgm-0.1.4`):**
   > Barcelos, P. P. F. (2026). *DirectKG Mereology Vocabulary*, version 0.1.4. https://w3id.org/directkg/vocab/dkgm/0.1.4 *(License: CC BY 4.0; SHA-256 `9b9f090980adbbea23f348f0036f58121cb5ce2841061e51d6dac05b5088ec8b`)*
