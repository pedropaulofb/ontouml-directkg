# OntoUML DirectKG pre-release empirical comparison

**Owner review · 14 December 2026 · Development revision `938e014b35ed6775ace08ecbcace0968e758ea60`**

## Executive summary

All eleven requested configurations ran in the Work execution environment. Five completed, two completed with errors and delivered their expected best-effort results, and four aborted for the same model and policy reasons as the historical runs. The converter delivered **seven ontologies, five provenance sidecars, and eleven complete diagnostics reports**. Every diagnostics report was byte-identical to its comparison reference. The four abortions were expected converter outcomes. The investigation environment ran every conversion.

- **#58** added 12 local annotation-property declarations across the ontologies and 17 declarations to each sidecar. OWL API cleared the historical local annotation findings and all sidecar findings. The six imported ontology closures each retained 32 findings from pinned DKGM v0.1.4.
- **#59** qualified **512 object cardinality restrictions**, including 510 across the five real-world ontologies. All 40 datatype restrictions were preserved. The underlying cardinality bounds, datatypes, placement, property expressions, and global domain and range axioms were preserved.
- **#60** moved **316 source-authored descriptions** to `dcterms:description`, added its declaration in the three ontologies that use it, and preserved **2,859 generated comments**. Source JSON locations and target identities were established for all 316 migrations.
- The observed changes fully account for a net increase of **527 asserted ontology triples** and **85 sidecar triples**. No unexpected graph or diagnostic differences were identified. This is development-revision evidence for owner review under the requested scope. The post-release work remains tracked in [#57](https://github.com/pedropaulofb/ontouml-directkg/issues/57).

## 1. Baselines and source authority

GitHub's branch API and Git's remote ref agreed on the following `main` head. It matches the earlier investigation, so there were no intervening changes to include. The clone was complete and the checked-out tree was detached at the verified SHA. The acceptance records govern the comparisons.

| Evidence | Immutable revision and meaning |
| --- | --- |
| Current execution | [`938e014b35ed6775ace08ecbcace0968e758ea60`](https://github.com/pedropaulofb/ontouml-directkg/commit/938e014b35ed6775ace08ecbcace0968e758ea60), also the accepted #60 implementation |
| Introductory original execution | [`25bf7b2259331d0c439fe0f79f826bae0218b8f7`](https://github.com/pedropaulofb/ontouml-directkg/commit/25bf7b2259331d0c439fe0f79f826bae0218b8f7), recorded on Python 3.12.14 |
| Introductory dependency-matched execution | [`9cd4101611974235e19a51db62b09eddbb615b30`](https://github.com/pedropaulofb/ontouml-directkg/commit/9cd4101611974235e19a51db62b09eddbb615b30), recorded on Python 3.12.16 with RDFlib 7.6.0 and PyYAML 6.0.4 |
| Binary original execution | [`22d1371f89c7152a89ccd9772ef92cf581834fc8`](https://github.com/pedropaulofb/ontouml-directkg/commit/22d1371f89c7152a89ccd9772ef92cf581834fc8), Python 3.12.16, RDFlib 7.6.0, PyYAML 6.0.3 |
| Binary publication and dependency-matched execution | [`916857900279956abebc956995d8aa3eac2bd8af`](https://github.com/pedropaulofb/ontouml-directkg/commit/916857900279956abebc956995d8aa3eac2bd8af), which published the original capture and established a byte-identical rerun with PyYAML 6.0.4 |
| Real-world execution | [`5469810e73f31ea7406cf3d97f11df5ef6685c9a`](https://github.com/pedropaulofb/ontouml-directkg/commit/5469810e73f31ea7406cf3d97f11df5ef6685c9a), authoritative post-#54 baseline, Python 3.12.16, RDFlib 7.6.0, PyYAML 6.0.4 |
| Real-world first artifact publication | [`8eef83024e0b1375d703a32c5b9f3a7a7362fb54`](https://github.com/pedropaulofb/ontouml-directkg/commit/8eef83024e0b1375d703a32c5b9f3a7a7362fb54) |
| Reviewed real-world artifact revision | [`f29af98b8c9049061b1c2a6ef35ffe0488625034`](https://github.com/pedropaulofb/ontouml-directkg/commit/f29af98b8c9049061b1c2a6ef35ffe0488625034), with later editorial acceptance before owner closure |

The published introductory Turtle is a 10-triple specification illustration. The original complete 20-triple output and diagnostics were unavailable in tracked history. To enable a full graph comparison, I repeated the documented introductory execution once on the dependency-matched historical source in a second isolated environment. The reference rerun produced 20 triples, exit 0 and two INFO entries, confirming the recorded quantities. All ten illustration triples occur in both newly executed graphs. The archive labels this extra execution as a historical-revision rerun and keeps it outside the eleven current-revision runs. [Contemporaneous introductory record](https://github.com/pedropaulofb/ontouml-directkg/blob/53a97a1f9caa347118ac577d9b7d95600c917e18/documentation/site/getting-started.md) · [Current Getting started](https://github.com/pedropaulofb/ontouml-directkg/blob/938e014b35ed6775ace08ecbcace0968e758ea60/documentation/site/getting-started.md) · [Examples page](https://github.com/pedropaulofb/ontouml-directkg/blob/938e014b35ed6775ace08ecbcace0968e758ea60/documentation/site/examples/index.md)

For #27 and #36, the captured diagnostics, Turtle graphs and recorded hashes provided the primary reference. All **19** real-world captures were byte-identical across initial publication, the reviewed artifact revision and current `main`. Their SHA-256 digests and recorded outcomes were checked against the evaluation record. The original execution SHAs designate the software used to produce those files. In particular, the real-world input and output package paths enter Git only at publication. The 81-of-131 empirical coverage figure comes from the accepted #36 study and remains historical context. [#27 acceptance](https://github.com/pedropaulofb/ontouml-directkg/issues/27#issuecomment-7486324347) · [#27 verification](https://github.com/pedropaulofb/ontouml-directkg/blob/916857900279956abebc956995d8aa3eac2bd8af/documentation/verification/binary-relation-example/verification-record.md) · [#36 acceptance](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7549756648) · [#36 evaluation record](https://github.com/pedropaulofb/ontouml-directkg/blob/f29af98b8c9049061b1c2a6ef35ffe0488625034/documentation/verification/real-world-examples/evaluation-record.md) · [Canonical example packages](https://github.com/pedropaulofb/ontouml-directkg/tree/938e014b35ed6775ace08ecbcace0968e758ea60/examples)

### Canonical input integrity

The seven input byte streams were checked before execution. The introductory input matches both historical Git snapshots. The binary input matches the recorded SHA-256 and the capture's Git blob. The five real-world input files match the Git blobs and SHA-256 values recorded in the #36 evaluation, including the ROSE YAML. The manifest contains the tested SHA-to-blob mappings for each path.

| Repository path | Exact-byte SHA-256 |
| --- | --- |
| `documentation/site/examples/files/classes-and-attributes.json` | `2b7e103a7bc3f984527c4ec0a3e2abb615c046a8c566b2f24b0c98ac4f1bfa47` |
| `documentation/verification/binary-relation-example/input.json` | `f5ba330d598f62c46fa1e4a590c9100ed379e75642fd5ddf1ab3fda0d15be0c5` |
| `examples/barcelos2024resiliont/input/ontology.json` | `bc8c3e99670dfea5b504f2cb609ae0414bfd03eea866de30c283217b85e5c93e` |
| `examples/oliveira2022rose/input/ontology.json` | `4d05dad4c4fb93d87bc0f5cf039dded6cf3124af437e57b89e0067bbdba6a9d5` |
| `examples/oliveira2022rose/input/metadata.yaml` | `26500ac5dd353c8d2539b38db641a084c04af0a2fc6897b9ca50df0229806408` |
| `examples/barcelos2026person-birth/input/ontology.json` | `5f79ef4212672d38a8de890355879bda771bb60fcc92965efe4748b956218a08` |
| `examples/barcelos2026sex-and-gender/input/ontology.json` | `0a03dea2599744650118e4a74cafeff753c659ce9ed33fc46ed2e5dcd59e5622` |

## 2. Execution environment and reproduction

| Field | Verified value |
| --- | --- |
| Execution date | 14 December 2026, Europe/Amsterdam |
| Software distribution and CLI version | `ontouml-directkg 0.0.0.dev1` |
| Python | CPython 3.12.16 on Linux x86-64, declared minimum 3.12 |
| Declared and installed direct dependencies | `rdflib==7.6.0`, `PyYAML==6.0.4` |
| Installed transitive runtime dependency | `pyparsing==3.3.3` |
| Installation | Non-editable build with `setuptools.build_meta` and pip 26.3.1 in a fresh virtual environment. Source was a complete `git archive` of the pinned tree at `study/install-source`, beside the read-only checkout. `pip check` passed. |
| Execution boundary | Installed console entry point, or `python -m ontouml_directkg` for the recorded binary command. Each configuration received a fresh output directory outside the checkout. |
| Secondary evidence | 816 existing regression tests passed on the pinned converter, covering selected provenance, declaration, description, qualification, chain, and cardinality behavior. |
| OWL 2 DL profile checks | OWL API 4.5.29 `OWL2DLProfile`, OpenJDK 21.0.13.1. RDFLib parsed the captured graphs independently. |

The archive includes exact CLI argv, working directory, output, error stream, exit status, resolved controls, and file digests for every execution. `scripts/run.py` extracts the commands from the pinned documentation and changes only the delivery paths and launcher location. For the introductory run it copies the exact input bytes to the working directory specified by Getting started. `scripts/compare.py` reads historical bytes directly from Git and profiles use a pinned local vocabulary file. `README.md` provides the clean reproduction commands. [Pinned packaging configuration](https://github.com/pedropaulofb/ontouml-directkg/blob/938e014b35ed6775ace08ecbcace0968e758ea60/pyproject.toml) · [Normative transformation specification](https://github.com/pedropaulofb/ontouml-directkg/blob/938e014b35ed6775ace08ecbcace0968e758ea60/documentation/specification/transformation-specification.md)

### Effective controls

The applicable base IRI was explicit for every run. Baseline controls were name-based IRIs, tolerant input, allow-custom stereotypes, all inverse properties, enabled stereotype-derived naming, source-only relation labels, DKGM import, and no material chains. No ontology version IRI, language override, identifier-omission flag, or external metadata was supplied unless shown below. The nine real-world runs requested sidecars. Introductory and binary runs disabled provenance. The binary base was `https://example.org/employment#`, the introductory base was `https://example.org/directkg-example#`, and the four model bases followed `https://example.org/directkg/examples/{model-directory}#`.

| Run | Effective deviations from those defaults |
| --- | --- |
| Introductory | `iri-strategy=id`, `language=pt-BR`, `provenance=none` |
| Binary relation | `provenance=none` |
| ResiliOnt best effort | `input-policy=best-effort`, `inverse-properties=named` |
| ResiliOnt allow missing | `stereotype-policy=allow-missing` |
| ROSE best effort | `input-policy=best-effort`, `inverse-properties=informed`, `iri-strategy=id`, `relation-labels=generated`, canonical `metadata.yaml` |
| ROSE require known | `stereotype-policy=require-known` |
| Sex and Gender supplementary | `dkgm-vocabulary=none`, stereotype-derived relation naming disabled |

All five sidecar snapshots confirm exact equality of historical and fresh effective configuration. For the other six executions, the controls are established from the recorded arguments and inspected CLI defaults. The default `info` console threshold applied to all eleven.

## 3. Outcomes and diagnostics

The exit, outcome and diagnostic counts in this table apply to both the historical reference and the current execution. Graph additions and removals are from RDFLib's blank-node canonicalization of the full parsed graphs. A changed blank-node restriction can appear as a replacement of its entire canonical fragment, including shared-looking triples. Section 4 pairs those restrictions by structural role. Every row delivered a JSON report. A dash in the ontology column denotes an expected absence.

| Example and configuration | Exit | Outcome | Ontology triples, historical → current | Added / removed | E/W/I | Sidecar triples, historical → current |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Introductory, Getting started | 0 | completed | 20 → 20 | 0 / 0 | 0/0/2 | — |
| Binary relation, #27 primary | 0 | completed | 36 → 39 | 11 / 8 | 0/0/3 | — |
| ResiliOnt, baseline | 3 | aborted | — | — | 1/16/56 | — |
| ResiliOnt, `best-effort-named-inverses` | 1 | completed-with-errors | 2,097 → 2,181 | 504 / 420 | 1/73/156 | 28 → 45 |
| ResiliOnt, `allow-missing-stereotypes` | 3 | aborted | — | — | 1/0/0 | — |
| ROSE, baseline | 3 | aborted | — | — | 1/29/66 | — |
| ROSE, `best-effort-informed-id-metadata` | 1 | completed-with-errors | 2,868 → 2,973 | 497 / 392 | 1/88/144 | 35 → 52 |
| ROSE, `require-known-stereotypes` | 3 | aborted | — | — | 1/0/0 | — |
| Person Birth, baseline | 0 | completed | 972 → 1,005 | 175 / 142 | 0/10/44 | 28 → 45 |
| Sex and Gender, baseline | 0 | completed | 4,342 → 4,493 | 896 / 745 | 0/136/243 | 28 → 45 |
| Sex and Gender, `no-dkgm-no-stereotype-naming` | 0 | completed | 4,342 → 4,493 | 896 / 745 | 0/148/243 | 28 → 45 |

### Diagnostic effects and affected elements

All eleven JSON files matched byte for byte, including event order, severities, codes, substantive messages, effects, source IDs and paths, and generated IRIs. The archive contains the full files and per-code metrics. These are the six ERROR cases.

| Run | Error and affected element | Recorded behavior |
| --- | --- | --- |
| ResiliOnt baseline | `UNUSABLE_GENERALIZATION_SET_MEMBERSHIP` on GeneralizationSet `8hEeYPGGAqAECCpY` | Explicit null `generalizations` aborts under tolerant policy. |
| ResiliOnt best effort | Same code and GeneralizationSet | The affected set is omitted while independent mappings continue. |
| ResiliOnt allow missing | `UNRECOGNIZED_STEREOTYPE` on relation `SSNcuYmGAqAECBtq` | The custom `formal` stereotype triggers an abort under this policy. |
| ROSE baseline | `INVALID_CARDINALITY` on association end `CHvhne6GAqAC6goV` | The malformed `2...*` bound aborts under tolerant policy. |
| ROSE best effort | Same code and association end | The relation property is retained and the unparseable cardinality yields no guessed restriction. |
| ROSE require known | `MISSING_STEREOTYPE` on relation `MN6.ne6GAqAC6glL` | The missing stereotype triggers an abort under the stricter policy. |

The small examples only report explicit class or relation abstractness. Person Birth retains its 10 `UNMAPPED_RELATION_STEREOTYPE` warnings. Sex and Gender's supplementary configuration retains the historical 12 additional `RELATION_NAMING` warnings relative to its baseline. ROSE's best-effort run retains 43 `MISSING_RELATION_NAME` warnings associated with generated fallback labels. The historical table entries were confirmed against the original records and parsed captures, or the separately identified introductory rerun.

## 4. RDF and OWL changes

### #59 qualified object cardinalities

For each restriction I compared the named owner class, property IRI or anonymous inverse of a named property, inverse role, min/max/exact predicate family, and RDF literal, including datatype. For each new object restriction the audit found exactly one `owl:onClass`, equal to the named property's asserted object range or the forward property's domain for an anonymous inverse. Each filler was declared as a class. Canonicalizing the graphs after reversing just the expected cardinality, declaration and description changes yielded full RDF isomorphism against every available full reference.

| Delivered ontology | Forward relation | Named inverse | Anonymous inverse | Class-valued attribute | Object total | Min / max / exact | Unchanged data |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Introductory | 0 | 0 | 0 | 0 | 0 | 0 / 0 / 0 | 0 |
| Binary relation | 1 | 1 | 0 | 0 | 2 | 1 / 1 / 0 | 0 |
| ResiliOnt best effort | 49 | 0 | 34 | 0 | 83 | 57 / 8 / 18 | 0 |
| ROSE best effort | 56 | 42 | 0 | 0 | 98 | 58 / 12 / 28 | 0 |
| Person Birth | 12 | 12 | 0 | 7 | 31 | 11 / 0 / 20 | 26 |
| Sex and Gender baseline | 77 | 72 | 0 | 0 | 149 | 50 / 7 / 92 | 7 |
| Sex and Gender supplementary | 77 | 72 | 0 | 0 | 149 | 50 / 7 / 92 | 7 |
| **Total** | **272** | **199** | **34** | **7** | **512** | **227 / 35 / 250** | **40** |

These samples contain zero emitted object bounds with value zero. Exact-zero and chain-omission behavior were exercised separately by the existing focused regression suite, including `test_relation_counts_use_directional_qualified_necessary_restrictions` and the chain-mode cases in `test_relations.py`. The eleven example configurations all use `material_property_chains=none`, so their outputs exercise neither material-chain generation nor its conflict-omission mode. The ROSE malformed multiplicity stayed outside the restriction inventory. Person Birth's datatype constraints include both maxima and exact counts and retain their unqualified predicates. All global domain/range pairs were preserved, including all 59/59 in Person Birth and 164/161 in each Sex and Gender graph. [#59 owner acceptance](https://github.com/pedropaulofb/ontouml-directkg/issues/59#issuecomment-7658272611) · [Implementation `37ee130993b540ebc952e20df6bf40d63d4a1b7e`](https://github.com/pedropaulofb/ontouml-directkg/commit/37ee130993b540ebc952e20df6bf40d63d4a1b7e) · [Verification plan](https://github.com/pedropaulofb/ontouml-directkg/blob/938e014b35ed6775ace08ecbcace0968e758ea60/documentation/verification/qualified-object-cardinalities.md)

Actual lines from the binary artifact for the restriction on `:Person`, whose `:worksFor` range is `:Organization`. The named inverse restriction on `:Organization` gains `owl:onClass :Person`.

**Historical**

```turtle
    rdfs:subClassOf [ a owl:Restriction ;
            owl:maxCardinality "1"^^xsd:nonNegativeInteger ;
            owl:onProperty :worksFor ] .
```

**Current**

```turtle
    rdfs:subClassOf [ a owl:Restriction ;
            owl:maxQualifiedCardinality "1"^^xsd:nonNegativeInteger ;
            owl:onClass :Organization ;
            owl:onProperty :worksFor ] .
```

### #58 local entity declarations

**Problem A.** The binary, ResiliOnt and Person Birth ontologies and both Sex and Gender ontologies gained the `dcterms:identifier` declaration, covering respectively 4, 132, 89, 313 and 313 uses. ROSE, with ID-based IRIs and explicit metadata, gained seven declarations covering 14 metadata assertions. The predicates are `dcterms:title`, `dcterms:contributor`, `dcterms:source`, `dcterms:license`, `mod:acronym`, `dcat:keyword` and `dcat:landingPage`. The introductory run exercised omission of unused declarations. All new ontology annotation declarations had a use. Existing conflicting logical typing and embedded-provenance collision policies were exercised by the focused suite, including `test_external_annotation_declaration_respects_logical_property_typing`, `test_description_annotation_declaration_respects_logical_property_typing`, and `test_embedded_provenance_respects_existing_property_typing`. The examples exhibited no such collision. [#58 consolidated acceptance](https://github.com/pedropaulofb/ontouml-directkg/issues/58#issuecomment-7692002073) · [Problem A implementation](https://github.com/pedropaulofb/ontouml-directkg/commit/8a4ecaed51ae40c86e8da4fcbec323e6ac18fc39) · [Annotation verification plan](https://github.com/pedropaulofb/ontouml-directkg/blob/938e014b35ed6775ace08ecbcace0968e758ea60/documentation/verification/annotation-property-declarations.md)

Actual lines from the binary ontology. The historical file used `dcterms:identifier` without a local declaration. The current file retains the use and adds the declaration.

**Historical**

```turtle
:employee a owl:ObjectProperty ;
    rdfs:label "employee" ;
    dcterms:identifier "end_employee" ;
```

**Current, newly asserted declaration**

```turtle
dcterms:identifier a owl:AnnotationProperty .
```

**Problem B.** The accepted disposition preserves the source-specific mereological asymmetry in the affected chain modes. An emitted material chain can make the relevant property non-simple through property hierarchies or inverses. Targeted omission can remove conflicting cardinality constraints while the intentional asymmetry axiom still yields an OWL 2 DL profile finding. The two chain-generating modes and their DKGM delivery variants are covered by the focused tests `test_existing_mereological_asymmetry_survives_non_simple_material_superproperty` and `test_dkgm_keeps_existing_asymmetry_on_a_non_simple_source_property`. The eleven example configurations are outside that condition. [Problem B final acceptance](https://github.com/pedropaulofb/ontouml-directkg/issues/58#issuecomment-7659127035) · [Mereology limitation](https://github.com/pedropaulofb/ontouml-directkg/blob/938e014b35ed6775ace08ecbcace0968e758ea60/documentation/site/mapping/mereology.md#simplicity-and-controls)

**Problem C.** Each concrete sidecar gained five class, six object-property, and six datatype-property declarations. The six object-property declarations include delivery-only `dcterms:isFormatOf`, in addition to the 16 core declarations. Each declared term had an associated use in the same graph. No sidecar-only declarations leaked into any main ontology. The `none` configurations emitted no provenance. Existing provenance facts were checked independently of declarations in Section 5. [Problem C final acceptance](https://github.com/pedropaulofb/ontouml-directkg/issues/58#issuecomment-7694579204) · [Implementation `c15f176f6a548cc349935ad9d3089b2f901a5739`](https://github.com/pedropaulofb/ontouml-directkg/commit/c15f176f6a548cc349935ad9d3089b2f901a5739)

Actual lines from the Person Birth sidecar. The historical output entity's delivery statement was already present and remains present. The current graph adds its predicate declaration alongside class and checksum declarations.

**Historical, within the output entity**

```turtle
[] a prov:Entity ;
    dcterms:format "text/turtle" ;
    dcterms:isFormatOf <https://example.org/directkg/examples/barcelos2026person-birth> ;
```

**Current, selection of new declarations**

```turtle
dcterms:isFormatOf a <http://www.w3.org/2002/07/owl#ObjectProperty> .
spdx:checksum a <http://www.w3.org/2002/07/owl#ObjectProperty> .
prov:Activity a <http://www.w3.org/2002/07/owl#Class> .
```

### Executable OWL 2 DL profile results

I checked the saved historical and fresh artifacts with OWL API 4.5.29. The asserted-graph check ignored the DKGM import. The closure check mapped its stable IRI `https://w3id.org/directkg/vocab/dkgm` explicitly to the versioned **0.1.4** Turtle, with version IRI `https://w3id.org/directkg/vocab/dkgm/0.1.4`. Its Git bytes match a direct retrieval from the pinned raw URL. The SHA-256 is `9b9f090980adbbea23f348f0036f58121cb5ce2841061e51d6dac05b5088ec8b`. [Pinned DKGM retrieval URL](https://raw.githubusercontent.com/pedropaulofb/ontouml-directkg/938e014b35ed6775ace08ecbcace0968e758ea60/vocabulary/versioned/dkgm-vocabulary-v0.1.4.ttl)

| Delivered ontology | Asserted, historical → current | With pinned DKGM, historical → current | Sidecar, historical → current |
| --- | ---: | ---: | ---: |
| Introductory | 0 → 0 | 32 → 32 | — |
| Binary relation | 4 → 0 | 36 → 32 | — |
| ResiliOnt best effort | 132 → 0 | 164 → 32 | 28 → 0 |
| ROSE best effort | 14 → 0 | 46 → 32 | 35 → 0 |
| Person Birth | 89 → 0 | 121 → 32 | 28 → 0 |
| Sex and Gender baseline | 321 → 8 | 345 → 32 | 28 → 0 |
| Sex and Gender supplementary | 313 → 0 | Import absent | 28 → 0 |
| DKGM v0.1.4 standalone | 32 | — | — |

The five identifier-using ontologies and metadata-using ROSE lost **865** local missing annotation declaration findings. Each current closure's 32 findings matched the standalone vocabulary findings by full OWL API message. They concern 14 undeclared annotation property IRIs used in DKGM itself. The eight Sex and Gender asserted-only findings all reference `dkgm:componentOf` as a superproperty. Resolving DKGM supplies its object-property declaration and clears those eight findings. The five separate sidecars and the import-disabled Sex and Gender output returned zero findings from this checker. The six import-enabled closures still have documented vocabulary-level findings. These results establish the profile checker outcomes for the specific bytes and import resolution tested. Consistency, satisfiability, and entailment were outside this profile run. [#58 vocabulary disposition](https://github.com/pedropaulofb/ontouml-directkg/issues/58#issuecomment-7694579204)

### #60 source-authored descriptions

The audit established origin from the canonical JSON `description` carriers and the accepted subject mapping, using the ontology header, emitted source ID, or ID-mode identity as appropriate. For relation descriptions, the primary property owns relation and target-end descriptions. The named inverse, when present, owns the source-end descriptions. I compared the exact literal terms and target IRIs and checked all generated comment pairs independently. The migration counts refer to distinct RDF assertions per delivered graph.

| Delivered ontology | Descriptions migrated | Generated comments retained | New `dcterms:description` declaration |
| --- | ---: | ---: | --- |
| Introductory | 0 | 6 | Absent |
| Binary relation | 0 | 8 | Absent |
| ResiliOnt best effort | 0 | 523 | Absent |
| ROSE best effort | 0 | 526 | Absent |
| Person Birth | 18 | 140 | Present |
| Sex and Gender baseline | 149 | 828 | Present |
| Sex and Gender supplementary | 149 | 828 | Present |
| **Total** | **316** | **2,859** | **3 graphs** |

All 316 descriptions in this sample are plain RDFLib literals, with the same lexical value, subject, and language/datatype status. The sample contained no migrated language-tagged descriptions. The introductory language override does produce labels, which were unchanged. The focused label regression suite covers the language-tagged and override cases. The remainder of each graph, including unrelated annotations and logical axioms other than the #59 migration, was identical under structural comparison. [#60 final acceptance](https://github.com/pedropaulofb/ontouml-directkg/issues/60#issuecomment-7698529415) · [Pinned accepted implementation](https://github.com/pedropaulofb/ontouml-directkg/commit/938e014b35ed6775ace08ecbcace0968e758ea60)

Actual excerpts from the Person Birth `:Month` declaration. The source description comes from class ID `X4jkZFmGAqAEHA_Z`. The generated English comments remain as before.

**Historical**

```turtle
:Month a owl:Class ;
    rdfs:label "Month" ;
    dcterms:identifier "X4jkZFmGAqAEHA_Z" ;
    rdfs:comment "An enumeration with exactly twelve values: January, February, March, April, May, June, July, August, September, October, November, and December. These values are used to designate the month component of a calendar date.",
        "OntoUML class isAbstract: false."@en,
        "OntoUML class isDerived: false."@en ;
```

**Current**

```turtle
dcterms:description a owl:AnnotationProperty .

:Month a owl:Class ;
    rdfs:label "Month" ;
    dcterms:description "An enumeration with exactly twelve values: January, February, March, April, May, June, July, August, September, October, November, and December. These values are used to designate the month component of a calendar date." ;
    dcterms:identifier "X4jkZFmGAqAEHA_Z" ;
    rdfs:comment "OntoUML class isAbstract: false."@en,
        "OntoUML class isDerived: false."@en ;
```

### Headers, imports, and other model effects

Every ontology header was preserved. Six ontologies still assert the stable DKGM import. The supplementary Sex and Gender configuration still omits that import, and its accepted naming differences remain reflected in its IRIs and diagnostics. ROSE retains all metadata values and their placement on the ontology header. Blank-node identifiers, ordering, and prefix spelling were handled by parsing and canonicalization. The production-source diff from the real-world execution baseline consists of four implementation commits for #58 A/C, #59 and #60. The graph comparison found no other material changes.

## 5. Provenance and checksums

Each sidecar retained the activity's use of the source JSON and serialized configuration, its association with the same software agent, the relationship to the ontology IRI, the concrete Turtle artifact and basename, and the applicable RDF checksum facts. ROSE also retained the YAML input and its checksum. The software IRI remains `https://github.com/pedropaulofb/ontouml-directkg`, the agent name remains `OntoUML DirectKG`, and the software version remains `0.0.0.dev1`. The identical version labels identify different software revisions, as recorded by the exact Git SHAs in the manifest.

| Sidecar | Current checksum roles checked | Historical → current triples |
| --- | --- | ---: |
| ResiliOnt best effort | Source JSON, ontology TTL | 28 → 45 |
| ROSE best effort | Source JSON, external YAML, ontology TTL | 35 → 52 |
| Person Birth | Source JSON, ontology TTL | 28 → 45 |
| Sex and Gender baseline | Source JSON, ontology TTL | 28 → 45 |
| Sex and Gender supplementary | Source JSON, ontology TTL | 28 → 45 |

All **11 current and 11 historical SHA-256 assertions** matched the actual corresponding bytes and used the registered algorithm and typed `xsd:hexBinary` values. All five output Turtle byte digests changed. Input digests, artifact basenames and serialized configuration content were stable. The only execution-specific normalization replaced the one actual activity IRI per graph with a common comparison IRI and ignored its `prov:endedAtTime` value and the concrete output artifact's expected changed checksum value. The complete normalized diff was exactly the 17 expected declarations for each graph. The raw graphs preserve the original timestamp, UUID, and checksum values.

Neither the historical nor the fresh sidecars assert `prov:atLocation`, and the supplied ROSE metadata path in the configuration stays repository-relative. The output path is absent from the provenance configuration, with only the output basename recorded as the artifact name. This preserves the #54 filesystem disclosure boundary. Local investigation paths in the separately captured command logs record reproduction details. [#54 owner acceptance](https://github.com/pedropaulofb/ontouml-directkg/issues/54#issuecomment-7546148711)

## 6. Findings, limits, and disposition

- **Regressions and unexplained differences.** None observed across the eleven configurations. Subtracting or reversing the accepted changes accounts for every asserted RDF difference in the delivered artifacts. The diagnostic evidence remained identical.
- **Confirmed profile limits.** DKGM 0.1.4 owns the 32 residual findings in each import-enabled closure. Problem B's conditional non-simple asymmetry remains an accepted converter boundary. The primary executions use material chains `none`.
- **Historical evidence limit.** The original full introductory capture is unavailable from the checked Git records. The 20-to-20 graph comparison uses a reproduced historical revision. The other ten comparisons use repository-captured evidence.
- **Coverage limit.** The 81-of-131 historical empirical coverage claim was consulted as scope context. Exact zero, descriptions with language tags, alternative provenance placement and typing collisions rely on the separately run focused regression controls where the examples lack coverage. The profile investigation establishes the observed executable checker results for the tested artifacts. Generalized OWL consistency and mapping coverage were not re-audited.

The practical effect of these accepted changes is a more explicit local OWL signature, direction-specific qualified cardinalities without changes to the observed bounds, and a distinct predicate for source descriptions. Delivery policy, diagnostics, ontology imports, and stable execution provenance behaved as before in the tested configurations.
