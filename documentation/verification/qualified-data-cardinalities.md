# Verification guidance for qualified data cardinalities

This internal record tracks documentation traceability and post-implementation example verification for the accepted [qualified data cardinality migration](https://github.com/pedropaulofb/ontouml-directkg/issues/67). The authoritative normative baseline is [`transformation-specification.md`](../specification/transformation-specification.md) registered at commit [`3f84d416b9332a4a0877a418498258aa09f3dbe7`](https://github.com/pedropaulofb/ontouml-directkg/commit/3f84d416b9332a4a0877a418498258aa09f3dbe7) (`DK-GEN-03`, `DK-ATT-03`, `DK-DAT-03`–`04`, `DK-REL-01`, `DK-REL-10`–`12`, and `§15`).

## Structure-specification baseline note

[`documentation-structure.md`](../specification/documentation-structure.md) currently records its adopted normative baseline at `[N3]` (`f115dbe04ace1bb5e9d550886fb564e52c234a4f`, Consolidated 2026-12-08, prior to `#59` and `#67`). Its §6.3 P10 and §7.2 summaries therefore still refer to unqualified cardinality forms and do not yet index the `#59`/`#67` documentation obligation in §7.1. Consistent with §1 of `documentation-structure.md`, `transformation-specification.md` governs transformation semantics and explicit documentation obligations while `documentation-structure.md` governs approved page destinations (`mapping/attributes-and-datatypes.md`, `mapping/relations.md`, `reference/output.md`, `reference/controls.md`, `examples/index.md`, and canonical `examples/` packages) and DC01–DC11 conventions without modifying either specification document during this assignment.

## Pre-implementation documentation state (historical context)

At the registration commit [`3f84d416b9332a4a0877a418498258aa09f3dbe7`](https://github.com/pedropaulofb/ontouml-directkg/commit/3f84d416b9332a4a0877a418498258aa09f3dbe7), `src/ontouml_directkg/multiplicity.py` still emitted unqualified data cardinality restrictions (`owl:cardinality`, `owl:minCardinality`, `owl:maxCardinality`). During that pre-implementation documentation stage (`578e5d2f3d695a9f848b1c5fe2d3ec9357f256f0` / `86fd46c0da3c4c0afc5c8c074dea960f3b556a77`):

- Inline specification illustrations in `mapping/attributes-and-datatypes.md` and `mapping/relations.md`, and the SPARQL migration query in `reference/output.md`, documented the accepted v1.0.0 mapping as specification illustrations.
- All pre-#67 `0.0.0.dev1` captured artifacts from the [pre-release example refresh](pre-release-example-refresh/README.md) (`938e014b35ed6775ace08ecbcace0968e758ea60`, published at [`b7e298e49a3ded64f3132b76c22fb96371fab72b`](https://github.com/pedropaulofb/ontouml-directkg/tree/b7e298e49a3ded64f3132b76c22fb96371fab72b/examples)), the [binary-relation verification record](binary-relation-example/verification-record.md), and the [original #36 evaluation record](real-world-examples/evaluation-record.md) were preserved unchanged.
- Public notes on `examples/index.md`, `examples/barcelos2026person-birth/README.md`, and `examples/barcelos2026sex-and-gender/README.md` temporarily distinguished the pre-#67 captures from the accepted v1.0.0 mapping until post-implementation regeneration completed.

## Candidate regeneration and graph-comparison checklist (verified)

Following independent acceptance of the `#67` production implementation at [`fa0331f6646eb87c826fb7c00f6edb5476a8a99d`](https://github.com/pedropaulofb/ontouml-directkg/commit/fa0331f6646eb87c826fb7c00f6edb5476a8a99d), all checklist items below were executed and verified on **2026-12-14**:

1. **Person Birth (`examples/barcelos2026person-birth/baseline`):** **Verified.** All **26** primitive-valued attribute restrictions (16 `xsd:string` and 10 `xsd:int`; 12 exact `1` and 14 bounded `0..1`) converted from `owl:cardinality` / `owl:maxCardinality` to `owl:qualifiedCardinality` / `owl:maxQualifiedCardinality`, each with exactly one `owl:onDataRange` equal to the property's retained global `rdfs:range` and no `owl:onClass` (+26 triples: `1,005 → 1,031`, all else equal under reverse-transform RDF isomorphism). All 31 qualified object restrictions (including seven class-valued attribute restrictions), domains, ranges, annotations, and diagnostics (`0 / 10 / 44`, byte-identical) remain unchanged.
2. **Sex and Gender (`examples/barcelos2026sex-and-gender/baseline` and `no-dkgm-no-stereotype-naming`):** **Verified.** In each execution, the **4** primitive-valued attribute restrictions on `:Person` (`:birth_city_or_location` `xsd:string`, `:birth_country` `xsd:string`, `:birth_year` `xsd:int`, `:current_age` `xsd:int`) converted from `owl:cardinality` to `owl:qualifiedCardinality` with matching `owl:onDataRange` and no `owl:onClass` (+4 triples per ontology: `4,493 → 4,497`, all else equal under reverse-transform RDF isomorphism). The **3** untyped (`propertyType: null`) attribute restrictions (`:birth_date`, `:birth_date_time`, `:birth_place_address`) retain unqualified `owl:cardinality` with neither `rdfs:range` nor `owl:onDataRange` nor `owl:onClass`. All 149 qualified object restrictions, 149 `dcterms:description` annotations, and diagnostics (`0 / 136 / 243` and `0 / 148 / 243`, byte-identical) remain unchanged.
3. **Unaffected examples:** **Verified.** The introductory classes-and-attributes example (`20` triples, byte-identical), the binary-relation example (`39` triples, byte-identical), ResiliOnt (`examples/barcelos2024resiliont/`, `2,181` triples, RDF-isomorphic), and ROSE (`examples/oliveira2022rose/`, `2,973` triples, RDF-isomorphic) contain zero datatype cardinality restrictions and retain identical domain graphs and byte-identical diagnostics.
4. **Provenance, digests, and profiles:** **Verified.** All five regenerated provenance sidecars contain exact SHA-256 digests over the final serialized `ontology.ttl` bytes and canonical inputs, match the prior sidecars up to activity UUID, timestamp, and output checksum, preserve the `#54` location-omission boundary, and report zero OWL 2 DL profile findings. Paired OWL API 4.5.29 `OWL2DLProfile` checks (asserted-only and with pinned DKGM v0.1.4) confirm zero migration-induced findings. HermiT checks confirm semantic preservation across all affected configurations.
5. **Published-release revalidation:** [#57](https://github.com/pedropaulofb/ontouml-directkg/issues/57) remains open for independent revalidation against the installed published `ontouml-directkg==1.0.0` package after release publication under [#16](https://github.com/pedropaulofb/ontouml-directkg/issues/16) and [#17](https://github.com/pedropaulofb/ontouml-directkg/issues/17).

## Post-implementation example regeneration and verification results

**Historical development evidence.** The current canonical captures are documented in the [v1.0.0 revalidation](v1.0.0-example-revalidation/README.md). The captures discussed below are available at [the post-#67 publication revision](https://github.com/pedropaulofb/ontouml-directkg/tree/4567ccd69b4e0e591b9c23023ee79031e06a23fc/examples).

### Execution environment and baselines

| Field | Verified value |
| --- | --- |
| Execution date | `2026-12-14` (UTC) |
| Converter revision | [`fa0331f6646eb87c826fb7c00f6edb5476a8a99d`](https://github.com/pedropaulofb/ontouml-directkg/commit/fa0331f6646eb87c826fb7c00f6edb5476a8a99d) (`ontouml-directkg 0.0.0.dev1`) |
| Prior comparison baseline | [`b7e298e49a3ded64f3132b76c22fb96371fab72b`](https://github.com/pedropaulofb/ontouml-directkg/tree/b7e298e49a3ded64f3132b76c22fb96371fab72b/examples) (executed at `938e014b35ed6775ace08ecbcace0968e758ea60`) |
| Runtime | Python `3.12.16`, `rdflib==7.6.0`, `PyYAML==6.0.4`, `pyparsing==3.3.3` |
| Invocation | `PYTHONPATH=<worktree>/src python -m ontouml_directkg ...` into isolated temporary output directories, preserving canonical inputs and exact documented controls |
| OWL 2 DL profile and reasoner | OWL API `4.5.29` (`OWL2DLProfile`) and HermiT via ROBOT `1.9.7` on OpenJDK `21.0.13.0.3` |
| Pinned DKGM import target | `vocabulary/versioned/dkgm-vocabulary-v0.1.4.ttl` (SHA-256 `9b9f090980adbbea23f348f0036f58121cb5ce2841061e51d6dac05b5088ec8b`) |

### Canonical input integrity

All seven canonical input files matched their recorded pre-release SHA-256 checksums byte for byte and remained unmodified:

| Canonical input path | Exact-byte SHA-256 |
| --- | --- |
| `documentation/site/examples/files/classes-and-attributes.json` | `2b7e103a7bc3f984527c4ec0a3e2abb615c046a8c566b2f24b0c98ac4f1bfa47` |
| `documentation/verification/binary-relation-example/input.json` | `f5ba330d598f62c46fa1e4a590c9100ed379e75642fd5ddf1ab3fda0d15be0c5` |
| `examples/barcelos2024resiliont/input/ontology.json` | `bc8c3e99670dfea5b504f2cb609ae0414bfd03eea866de30c283217b85e5c93e` |
| `examples/oliveira2022rose/input/ontology.json` | `4d05dad4c4fb93d87bc0f5cf039dded6cf3124af437e57b89e0067bbdba6a9d5` |
| `examples/oliveira2022rose/input/metadata.yaml` | `26500ac5dd353c8d2539b38db641a084c04af0a2fc6897b9ca50df0229806408` |
| `examples/barcelos2026person-birth/input/ontology.json` | `5f79ef4212672d38a8de890355879bda771bb60fcc92965efe4748b956218a08` |
| `examples/barcelos2026sex-and-gender/input/ontology.json` | `0a03dea2599744650118e4a74cafeff753c659ce9ed33fc46ed2e5dcd59e5622` |

### Execution outcomes, RDF graph comparisons, and diagnostics

Every configuration produced its expected exit code, outcome, and artifact set. All eleven `ontology-diagnostics.json` / diagnostics files were **byte-identical** to the prior captures and therefore required no file edits. Both unaffected control ontologies (`introductory` and `binary-relation`) were also **byte-identical** and required no file edits. All five delivered real-world `(ontology.ttl, ontology.provenance.ttl)` pairs were replaced in place with the newly captured files from `fa0331f6646eb87c826fb7c00f6edb5476a8a99d`.

| Configuration | Exit | Outcome | Triples (prev → new) | Canonical added / removed | Graph equivalence | Qual. obj. | Qual. data | Unqual. data | E/W/I (byte-identical) |
| --- | ---: | --- | ---: | ---: | --- | ---: | ---: | ---: | --- |
| Introductory (control) | 0 | `completed` | 20 → 20 | 0 / 0 | Byte-identical & isomorphic | 0 | 0 | 0 | 0 / 0 / 2 (yes) |
| Binary relation (control) | 0 | `completed` | 39 → 39 | 0 / 0 | Byte-identical & isomorphic | 2 | 0 | 0 | 0 / 0 / 3 (yes) |
| ResiliOnt — `baseline` | 3 | `aborted` | — | — | — | — | — | — | 1 / 16 / 56 (yes) |
| ResiliOnt — `best-effort-named-inverses` | 1 | `completed-with-errors` | 2,181 → 2,181 | 0 / 0 | Directly isomorphic | 83 | 0 | 0 | 1 / 73 / 156 (yes) |
| ResiliOnt — `allow-missing-stereotypes` | 3 | `aborted` | — | — | — | — | — | — | 1 / 0 / 0 (yes) |
| ROSE — `baseline` | 3 | `aborted` | — | — | — | — | — | — | 1 / 29 / 66 (yes) |
| ROSE — `best-effort-informed-id-metadata` | 1 | `completed-with-errors` | 2,973 → 2,973 | 0 / 0 | Directly isomorphic | 98 | 0 | 0 | 1 / 88 / 144 (yes) |
| ROSE — `require-known-stereotypes` | 3 | `aborted` | — | — | — | — | — | — | 1 / 0 / 0 (yes) |
| Person Birth — `baseline` | 0 | `completed` | 1,005 → 1,031 (+26) | 130 / 104 | Isomorphic after reversing 26 #67 restrictions | 31 | 26 | 0 | 0 / 10 / 44 (yes) |
| Sex and Gender — `baseline` | 0 | `completed` | 4,493 → 4,497 (+4) | 20 / 16 | Isomorphic after reversing 4 #67 restrictions | 149 | 4 | 3 | 0 / 136 / 243 (yes) |
| Sex and Gender — `no-dkgm-no-stereotype-naming` | 0 | `completed` | 4,493 → 4,497 (+4) | 20 / 16 | Isomorphic after reversing 4 #67 restrictions | 149 | 4 | 3 | 0 / 148 / 243 (yes) |

For ResiliOnt (`best-effort-named-inverses`) and ROSE (`best-effort-informed-id-metadata`), textual Turtle differences relative to `b7e298e49a3ded64f3132b76c22fb96371fab72b` consist solely of RDFlib anonymous blank-node serialization ordering; parsed graphs are directly isomorphic (`0` canonical additions/removals).

### Verification of #67 data cardinality changes

Programmatic inspection of every `owl:Restriction` across all seven delivered ontologies confirmed:

- **Person Birth (`baseline`):** **26** typed primitive data cardinality restrictions changed (`14` on `:Address`, `5` on `:OffsetDateTime`, `4` on `:Person`, `2` on `:Date`, `1` on `:Multiple_Birth_Component`), comprising **16** `xsd:string` and **10** `xsd:int` properties, and **12** `owl:cardinality` → `owl:qualifiedCardinality` (`"1"^^xsd:nonNegativeInteger`) plus **14** `owl:maxCardinality` → `owl:maxQualifiedCardinality` (`"1"^^xsd:nonNegativeInteger`). Every changed restriction has exactly one `owl:onDataRange` matching its property's retained global `rdfs:range`, zero `owl:onClass`, and unchanged holder, property IRI, numeric value, and literal datatype. Zero unqualified data restrictions remain; all 31 qualified object restrictions are preserved.
- **Sex and Gender (`baseline` and `no-dkgm-no-stereotype-naming`):** In each graph, **4** typed primitive data cardinality restrictions on `:Person` converted from `owl:cardinality` to `owl:qualifiedCardinality` (`"1"^^xsd:nonNegativeInteger`) with exact `owl:onDataRange` matching global `rdfs:range` and no `owl:onClass`: `:birth_city_or_location` (`xsd:string`), `:birth_country` (`xsd:string`), `:birth_year` (`xsd:int`), and `:current_age` (`xsd:int`). The **3** untyped (`propertyType: null`) attribute restrictions on `:Person` (`:birth_date`, `:birth_date_time`, `:birth_place_address`) retain unqualified `owl:cardinality` (`"1"^^xsd:nonNegativeInteger`) with no `rdfs:range`, `owl:onDataRange`, or `owl:onClass`. All 149 qualified object restrictions are preserved.
- **Zero unrelated domain-graph changes:** Reversing only the 26 (Person Birth) or 4 (each Sex and Gender) expected `#67` changes on the regenerated RDF graphs produced exact RDFlib graph isomorphism (`rdflib.compare.isomorphic == True`) with the prior committed graphs, verifying complete preservation of all class/property identities, global domains and ranges, annotations, RDF list order, and hierarchy axioms.

### Refreshed real-world artifact digests and provenance verification

All five regenerated sidecars preserve `schema:softwareVersion "0.0.0.dev1"`, 17 execution-provenance declarations (`45` triples each, `52` for ROSE), identical serialized effective configuration YAML, zero `prov:atLocation` statements, exact output basename `"ontology.ttl"`, and exact `spdx:checksumValue` (`xsd:hexBinary`, `spdx:checksumAlgorithm_sha256`) matching the committed `ontology.ttl` and canonical input bytes. Normalizing only the activity UUID, `prov:endedAtTime`, and output checksum produced exact RDFlib isomorphism against the prior sidecars.

| Execution | Refreshed `ontology.ttl` SHA-256 | Refreshed `ontology.provenance.ttl` SHA-256 | Activity IRI | `prov:endedAtTime` (UTC) |
| --- | --- | --- | --- | --- |
| ResiliOnt `best-effort-named-inverses` | `c950da3886c338cba44e0166e855ed944095fc37a3a72d197885b97dc8c12971` | `35aaa52f7049dc3703d3e108e199b726e5220c051d96ad4afcdac4a09a69a0ae` | `urn:uuid:182bc103-1eda-4aa0-ba27-7ba69c6e2dc2` | `2026-12-14T21:18:09.193160+00:00` |
| ROSE `best-effort-informed-id-metadata` | `659d1511904402dd41e493cfcd72a86273eef49e9074d32b1134a21b50c72e1c` | `ae5647e1f58658f341e4e9149c12ddcca979e418ba8ace266385aaf043a3b768` | `urn:uuid:7253e868-15d7-41cd-83b5-257be929a50d` | `2026-12-14T21:18:10.426251+00:00` |
| Person Birth `baseline` | `08da37d7fdaa2b11b05388e1062f854e8c3f6bbadcd1accdf7ab55909a2c118b` | `96a182b3810c9f2869b7ef73df7936df53e6a38771e34a03d6fa52658ed437c9` | `urn:uuid:180ae8e5-b88d-40df-915a-dcb7772012b1` | `2026-12-14T21:18:11.255417+00:00` |
| Sex and Gender `baseline` | `51035a6f32ea30bf67ca1a7268a57dfd9abd3b0f90a595025ed57157b3239041` | `4ec1e42ea0f9ed643f886203dbacc1d4c80fa879b21dc75e4da95cde670ac36b` | `urn:uuid:e383d75c-15e4-45ea-b01c-e932ed4436e0` | `2026-12-14T21:18:11.893961+00:00` |
| Sex and Gender `no-dkgm-no-stereotype-naming` | `2daaeea4151a99235e4aaf3a87ea1b3e9d4ca1f5b9093d090f9b0d032ad20ed5` | `92175b9ba1eb46317f5f560bda657a60468e8cb483d2c1fe9c77e6933bb36db7` | `urn:uuid:d96d3ecf-5a33-4ebd-81a8-7327e7e82de6` | `2026-12-14T21:18:12.664732+00:00` |

### Paired OWL 2 DL profile comparisons (OWL API 4.5.29)

Every ontology and sidecar was checked with OWL API `4.5.29` `OWL2DLProfile` both asserted-only (ignoring `https://w3id.org/directkg/vocab/dkgm`) and with the import mapped to pinned `vocabulary/versioned/dkgm-vocabulary-v0.1.4.ttl` (which standalone reports 32 undeclared-annotation-property findings):

| Delivered ontology | Asserted (prev → new) | Pinned DKGM v0.1.4 closure (prev → new) | Sidecar (new) | Migration-induced findings |
| --- | ---: | ---: | ---: | ---: |
| Introductory (control) | 0 → 0 | 32 → 32 (exact match to DKGM v0.1.4) | — | 0 |
| Binary relation (control) | 0 → 0 | 32 → 32 (exact match to DKGM v0.1.4) | — | 0 |
| ResiliOnt `best-effort-named-inverses` | 0 → 0 | 32 → 32 (exact match to DKGM v0.1.4) | 0 | 0 |
| ROSE `best-effort-informed-id-metadata` | 0 → 0 | 32 → 32 (exact match to DKGM v0.1.4) | 0 | 0 |
| Person Birth `baseline` | 0 → 0 | 32 → 32 (exact match to DKGM v0.1.4) | 0 | 0 |
| Sex and Gender `baseline` | 8 → 8 | 32 → 32 (exact match to DKGM v0.1.4) | 0 | 0 |
| Sex and Gender `no-dkgm-no-stereotype-naming` | 0 → 0 | Import absent | 0 | 0 |

The 8 asserted-only findings on Sex and Gender `baseline` are unchanged references to `dkgm:componentOf` as a superproperty without the resolved import, cleared when DKGM v0.1.4 is resolved. Zero new profile violations were introduced by `#67`.

### Representative semantic-preservation verification (HermiT)

Using HermiT (via ROBOT `1.9.7` / OWL API `4.5.29`) on paired previous vs. regenerated graphs:

- **Person Birth (`baseline`, with pinned DKGM v0.1.4):** Both ontologies are consistent (`old=true`, `new=true`), have identical unsatisfiable class sets (`12 = 12`, pre-existing source/mapping satisfiability; `:Address`, `:Date`, and `:OffsetDateTime` are satisfiable while `:Multiple_Birth_Component` and `:Person` are pre-existingly unsatisfiable in both), exhibit `0` subclass or equivalence differences across all 18 named classes, and satisfy **26/26** bidirectional entailment (`old |= new` 26/26 and `new |= old` 26/26). On an isolated data-restriction slice containing all data property domains, ranges, and all 26 cardinality restrictions, both graphs are consistent, all **5/5** holder classes are satisfiable (non-vacuous), and bidirectional entailment holds **26/26** in both directions.
- **Sex and Gender (`baseline` with pinned DKGM v0.1.4 and `no-dkgm-no-stereotype-naming` without import):** In both configurations, the full ontology is pre-existingly inconsistent in both previous and regenerated versions (`old=false`, `new=false`), attributable to pre-existing source-model axioms rather than `#67`. Removing ABox individual assertions (TBox + RBox closure) yields consistent graphs (`old=true`, `new=true`) with identical unsatisfiable class sets (`136 = 136`), `0` subclass or equivalence differences across all 149 named classes, and **4/4** bidirectional entailment of the changed restrictions. On an isolated data-restriction slice containing `:Person`, all 7 data properties, their domains/ranges, and all 7 cardinality axioms, both graphs are consistent, `:Person` is satisfiable (`true, true`, non-vacuous), and bidirectional entailment holds **4/4** in both directions while all 3 untyped restrictions remain identical.
