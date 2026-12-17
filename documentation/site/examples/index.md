# Examples

Explore the downloadable introductory example, an inline binary-relation mapping, and real-world evaluation packages. [Getting started](../getting-started.md) shows how to run the introductory example.

## Introductory and inline examples { #examples-and-evidence-status }

### Classes and untyped attributes

The example retains two banking-model classes, `Operação` and `Recibo`, each with a distinct attribute named `valor`. It illustrates [class declarations](../mapping/classes.md#classes-and-disjointness), [unspecified attribute typing](../mapping/attributes-and-datatypes.md#untyped-and-void), and [source-ID identity](../reference/identifiers.md#strategy-and-renaming).

The JSON is a complete, small adaptation of a project from the OntoUML/UFO Catalog. The adapted input follows the [supported exporters](../reference/input.md#exporter-contract) baseline and runs in the introductory example. The exporter version used for the original project is unverified.

### Source model and adaptation { #catalog-source-and-adaptation }

The adaptation comes from the [Bank Account Ontology model](https://github.com/OntoUML/ontouml-models/tree/master/models/bank-account2013) in the OntoUML/UFO Catalog.

- [Source model JSON](https://github.com/OntoUML/ontouml-models/blob/master/models/bank-account2013/ontology.json).
- [Model metadata and attribution record](https://github.com/OntoUML/ontouml-models/blob/master/models/bank-account2013/metadata.yaml), which describes a classroom model and declares [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The adaptation retains the original Project, root Package, and enclosing `Caixa Banco` Package. It keeps only classes `1H9APOGFS_j2pNya` and `1H9APOGFS_j2pNye` and their complete owned attributes. Those class/attribute objects, source IDs, names, flags, and null values are unchanged. Other model declarations are removed, diagrams are set to `null`, and JSON is reformatted. Package organization remains input structure, not an output mapping.

The retained file has seven declarations with unique nonempty IDs: one Project, two Packages, two Classes, and two Properties. It has no non-null cross-reference to a declaration outside that file. Both attribute `propertyType` and `cardinality` fields are explicitly null; neither is a missing or unresolved reference.

The adapted JSON and introductory Turtle files are distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), consistent with the [OntoUML/UFO Catalog license](https://github.com/OntoUML/ontouml-models/blob/master/LICENSE). Retain the source attribution, license links, and adaptation notice when reusing the pair.

### Effective configuration and interpretation

The illustration uses the same settings as the runnable [first conversion](../getting-started.md#first-conversion).

| Setting | Selected behavior |
| --- | --- |
| Entity base | `https://example.org/directkg-example#` |
| IRI strategy | `id` |
| Language override | `pt-BR` |
| DKGM vocabulary | `import` (default) |
| Provenance | `none` |
| External metadata | Not supplied |
| Other controls | Their [established defaults](../reference/controls.md#established-controls) |

The language override tags supported source-authored labels while preserving their text. Each class/attribute uses its own designated source ID. The source underscore becomes `_x5F`, and the leading digit requires the `id_` prefix under [technical ID escaping](../reference/identifiers.md#technical-source-id-escaping). For example, `1H9APOGFS_j2pNyb` becomes local name `id_1H9APOGFS_x5Fj2pNyb`. Equal `valor` labels do not merge the two properties. ID mode adds no source-ID annotation.

Both untyped attributes remain `owl:DatatypeProperty` with their respective owner as `rdfs:domain`. Explicit null typing supplies no range; do not infer `xsd:decimal`, `xsd:string`, or another datatype from the banking context or attribute name. Explicit null cardinality supplies no restriction or default. These nulls alone require no diagnostic. Domains remain [inferential axioms](../concepts/semantics.md#domain-graph-and-inferential-axioms), not closed-world validation rules.

The Turtle excerpt includes only those class/property declarations, labels, and domains. It omits the ontology header, including the default DKGM import and Project label, and the applicable classifier-order/flag comments. For example, retained `isAbstract: false` declarations still have the accepted comment/INFO treatment; the excerpt does not show those comments or claim an empty diagnostic report. Provenance is disabled for this illustration.

The [default DKGM import example](../mapping/mereology.md#canonical-vocabulary-and-import) shows the stable import IRI. This `.ttl` file retains its focused scope as a parseable mapping excerpt, **not a complete conversion result or deployable ontology**. Prefix spelling, statement order, and whitespace are illustrative; see [Graph and text stability](../reference/output.md#graph-and-text-stability).

### Ordinary binary relation

This example shows a primary object property, its named inverse, and their qualified cardinality restrictions. The source model is distributed under the repository's Apache License 2.0.

#### Source model summary

The source model defines one `Project` (`Employment Model`) containing two domain classes and one ordinary binary relation:

| Source element | Type and stereotype | Relevant fields |
| --- | --- | --- |
| `Person` (`cls_person`) | `Class` (`kind`) | `isAbstract: false`, `isDerived: false` |
| `Organization` (`cls_organization`) | `Class` (`category`) | `isAbstract: false`, `isDerived: false` |
| `worksFor` (`rel_works_for`) | `Relation` (`material`) | Source end `end_employee`: role `employee`, type `Person`, cardinality `1..*`; target end `end_employer`: role `employer`, type `Organization`, cardinality `0..1`; `isAbstract: false`, `isDerived: false` |

#### Applicable settings

| Setting | Effective value |
| --- | --- |
| Entity base (`--base-iri`) | `https://example.org/employment#` |
| IRI strategy (`--iri-strategy`) | `name` (default) |
| Named inverses (`--inverse-properties`) | `all` (default) |
| DirectKG Mereology Vocabulary (`--dkgm-vocabulary`) | `import` (default) |
| Material property chains (`--material-property-chains`) | `none` (default) |
| Transformation provenance (`--provenance`) | `none` |
| Other controls | Their [established defaults](../reference/controls.md#established-controls) |

#### RDF/OWL illustration { #generated-rdfowl-excerpt }

This excerpt from the ontology generated by OntoUML DirectKG `1.0.0` shows the two qualified restrictions and the local `dcterms:identifier` declaration. It omits the ontology header, vocabulary import, and generated comments.

```turtle
@prefix : <https://example.org/employment#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

dcterms:identifier a owl:AnnotationProperty .

:Person a owl:Class ;
    rdfs:label "Person" ;
    dcterms:identifier "cls_person" ;
    rdfs:subClassOf [ a owl:Restriction ;
            owl:onProperty :worksFor ;
            owl:maxQualifiedCardinality "1"^^xsd:nonNegativeInteger ;
            owl:onClass :Organization ] .

:Organization a owl:Class ;
    rdfs:label "Organization" ;
    dcterms:identifier "cls_organization" ;
    rdfs:subClassOf [ a owl:Restriction ;
            owl:onProperty :employee ;
            owl:minQualifiedCardinality "1"^^xsd:nonNegativeInteger ;
            owl:onClass :Person ] .

:worksFor a owl:ObjectProperty ;
    rdfs:label "worksFor" ;
    dcterms:identifier "end_employer" ;
    rdfs:domain :Person ;
    rdfs:range :Organization .

:employee a owl:ObjectProperty ;
    rdfs:label "employee" ;
    dcterms:identifier "end_employee" ;
    rdfs:domain :Organization ;
    rdfs:range :Person ;
    owl:inverseOf :worksFor .
```

#### Mapping explanation and boundaries

- **Primary property and direction:** Because both endpoints resolve to domain classes, DirectKG maps `worksFor` to the primary `owl:ObjectProperty` `:worksFor` with `rdfs:domain :Person` and `rdfs:range :Organization`. Under name-based identity, the relation name takes precedence over the target-end role `employer`, and `dcterms:identifier` records the designated target association-end ID (`end_employer`). See [Primary direction and naming](../mapping/relations.md#primary-direction-and-naming) and [Source identifiers](../reference/identifiers.md#source-identifiers).
- **Generated named inverse:** Under default `--inverse-properties all`, DirectKG generates `:employee` from the source-end role, assigns reversed `rdfs:domain :Organization` and `rdfs:range :Person`, preserves `rdfs:label "employee"` and `dcterms:identifier "end_employee"`, and emits a single directed `owl:inverseOf :worksFor` assertion without a redundant reciprocal triple. See [Direction and anonymous inverses](../mapping/inverses.md#direction-and-anonymous-inverses).
- **Multiplicity-derived restrictions:** The target-end multiplicity `0..1` yields `owl:maxQualifiedCardinality` on `:Person` over `:worksFor`, qualified by `:Organization`. The source-end multiplicity `1..*` yields `owl:minQualifiedCardinality` on `:Organization` over `:employee`, qualified by `:Person`. With named inverses disabled (`--inverse-properties none`), the reverse restriction uses an anonymous inverse expression (`[ owl:inverseOf :worksFor ]`) with the same `:Person` qualifier. See [Relation cardinalities](../mapping/relations.md#relation-cardinalities).
- **Diagnostics:** The conversion produced three `INFO` diagnostics for explicit `isAbstract: false` declarations. DirectKG preserves these declarations as comments without OWL logical enforcement. This example uses `--provenance none`.
- **Scope and limitations:** The example covers one class-to-class `material` relation without grounding derivations. Domains and ranges are [inferential axioms](../concepts/semantics.md#domain-graph-and-inferential-axioms), and cardinality restrictions express necessary conditions in open-world semantics.

## Downloadable pairs

| Pair | Complete adapted input | Illustrative mapping excerpt | Question answered |
| --- | --- | --- | --- |
| Classes and attributes | [classes-and-attributes.json](files/classes-and-attributes.json) | [classes-and-attributes.ttl](files/classes-and-attributes.ttl) | How do distinct same-named attributes with null typing/cardinality retain their identity and owner domains? |

The introductory example also has a [complete captured ontology](files/classes-and-attributes-output.ttl) and [diagnostics report](files/classes-and-attributes-diagnostics.json). Run the example with the [command-line interface](../getting-started.md#first-conversion) or the [Python library](../guides/python.md#conversion-and-configuration).

## Real-world OntoUML/UFO Catalog examples

Four models from the [OntoUML/UFO Catalog](https://w3id.org/ontouml-models) demonstrate OntoUML DirectKG across different domains and source structures. The packages include default and supplementary command-line configurations, including ones that demonstrate recovery or expected abortion.

The captured OntoUML DirectKG `1.0.0` ontologies show [qualified object cardinalities](../mapping/relations.md#relation-cardinalities), [qualified data cardinalities](../mapping/attributes-and-datatypes.md#necessary-cardinality-constraints) (`owl:onDataRange`) on primitive-valued attributes while untyped attributes retain unqualified restrictions, applicable annotation-property declarations, and [source descriptions under `dcterms:description`](../reference/text.md#description-targets). Generated explanatory comments use `rdfs:comment`. The sidecars include declarations for the terms used in their execution-provenance records. (ResiliOnt and ROSE contain no datatype cardinality restrictions.)

Each model has a self-contained result package in the [repository examples directory](https://github.com/pedropaulofb/ontouml-directkg/tree/main/examples) containing its unmodified source input (`ontology.json`, plus external `metadata.yaml` for ROSE), applicable attribution and license notices, reproducible CLI commands, actual delivered ontology and provenance sidecar Turtle files where produced, and complete JSON diagnostic reports.

Each model's baseline execution uses DirectKG's default transformation settings (see [Established controls](../reference/controls.md#established-controls)), except for the explicitly specified `--base-iri`, `--provenance sidecar`, `--output`, and `--diagnostics-file` arguments required by the evaluation setup. Where shown, supplementary configurations override selected defaults to demonstrate additional transformation cases without introducing more source models.

| Model | Domain | License | Configurations tested | Observed outcomes | Links |
| --- | --- | --- | ---: | --- | --- |
| **ResiliOnt** (Resilience Core Ontology) | Resilience and risk (core ontology) | Apache-2.0 | 3 | Baseline aborted; best-effort completed with errors (2,181 triples); `allow-missing` aborted | [OntoUML/UFO Catalog entry](https://github.com/OntoUML/ontouml-models/tree/master/models/barcelos2024resiliont) · [Result package](https://github.com/pedropaulofb/ontouml-directkg/tree/main/examples/barcelos2024resiliont) |
| **ROSE** (Ontology of Security from a Risk Treatment Perspective) | Security, risk, value, and safety (core ontology) | MIT | 3 | Baseline aborted; best-effort completed with errors (2,973 triples); `require-known` aborted | [OntoUML/UFO Catalog entry](https://github.com/OntoUML/ontouml-models/tree/master/models/oliveira2022rose) · [Result package](https://github.com/pedropaulofb/ontouml-directkg/tree/main/examples/oliveira2022rose) |
| **Person Birth** (Health-RI Ontology extract) | Human birth and biological parentage (medicine) | CC BY 4.0 | 1 | Baseline completed (1,031 triples) | [OntoUML/UFO Catalog entry](https://github.com/OntoUML/ontouml-models/tree/master/models/barcelos2026person-birth) · [Result package](https://github.com/pedropaulofb/ontouml-directkg/tree/main/examples/barcelos2026person-birth) |
| **Sex and Gender** (Health-RI Ontology extract) | Sex and gender modeling (medicine) | CC BY 4.0 | 2 | Baseline completed (4,497 triples); supplementary run completed (4,497 triples) | [OntoUML/UFO Catalog entry](https://github.com/OntoUML/ontouml-models/tree/master/models/barcelos2026sex-and-gender) · [Result package](https://github.com/pedropaulofb/ontouml-directkg/tree/main/examples/barcelos2026sex-and-gender) |

The aborted transformations and transformations completed with errors in the table above were expected outcomes consistent with the accepted transformation specification, rather than identified software defects. They reflect three distinct specified behaviors (see [Policies and precedence](../reference/diagnostics.md#policies-and-precedence) and [Outcomes and output eligibility](../reference/diagnostics.md#outcomes-and-output-eligibility)):

- **Structural input errors:** Malformed or unprocessable source-model constructs produce structural `ERROR` diagnostics and abort conversion under the default `tolerant` input policy without delivering an ontology.
- **Intentional policy-based rejections:** Stricter `--stereotype-policy` configurations (`allow-missing` and `require-known`) deliberately abort conversion when encountering policy-disallowed custom or missing stereotypes, independently of `--input-policy`.
- **Controlled best-effort recovery:** Where accepted recovery permits, running with `--input-policy best-effort` retains the structural `ERROR` diagnostic, omits only the affected invalid contribution without guessing missing information, and delivers the independently valid remainder with the `completed-with-errors` outcome.

In all three cases, expected diagnostic errors report handled source-input or policy conditions and remain distinct from unexpected transformation-rule failures, which would indicate a defect in how DirectKG implements the accepted specification.

### Model summaries and demonstrated cases

- **ResiliOnt** models resilience, capabilities, vulnerabilities, and threats. Its baseline conversion aborts on a generalization set with an explicit `null` member list, while `--input-policy best-effort --inverse-properties named` recovers and delivers a 2,181-triple ontology demonstrating anonymous inverse expressions (34 reverse-side restrictions with 0 named inverses), custom-stereotype acceptance (`formal`), self-relations, partial relation-stereotype mappings, and multi-member relation-set completeness limitations. A separate `--stereotype-policy allow-missing` run demonstrates custom-stereotype rejection.
- **ROSE** models security mechanisms, threats, and risk treatment. Its baseline conversion aborts on a malformed multiplicity (`2...*`), while `--input-policy best-effort --inverse-properties informed --iri-strategy id --metadata-file ... --relation-labels generated` recovers and delivers a 2,973-triple ontology demonstrating bounded multiplicity recovery, ID-based IRI escaping, external OntoUML/UFO Catalog metadata ingestion, informed inverse gating, explicit `null` cardinalities, generated fallback relation labels, and shared-bearer characterization/external-dependence disjointness. A separate `--stereotype-policy require-known` run demonstrates missing-stereotype rejection.
- **Person Birth** is an independently published Health-RI Ontology extract covering birth events, birth multiplicity, birth locations, and genetic and gestational parentage. Its baseline conversion completes with zero errors (1,031 triples), demonstrating all four attribute range kinds (primitive, custom datatype, enumeration, and ordinary class), exact and bounded qualified attribute cardinalities, same-named property disambiguation, the 12-value `Month` enumeration with `owl:oneOf` closure and `owl:AllDifferent`, named inverse generation and collision/specialization handling, a complete singleton relation generalization set, and `participational` asymmetry.
- **Sex and Gender** is an independently published Health-RI Ontology extract covering sex axes, gender contexts and modalities, and shared sex-gender outcomes (including documented pre-existing supporting-element adaptations from the parent ontology). Its baseline conversion completes with zero errors (4,497 triples), demonstrating higher-order powertype classification with OWL 2 punning (47 punned classes), discard warnings for omitted `instantiation` declarations, complete singleton class generalization sets, qualified primitive-valued and unqualified untyped attributes, and `componentOf` mereological bridges with default DirectKG Mereology Vocabulary (DKGM Vocabulary) import. A supplementary `--dkgm-vocabulary none --no-stereotype-relation-naming` run contrasts local `dkgm:componentOf` declaration without vocabulary import and endpoint-synthesized relation naming.

### Coverage and evaluation boundaries

The nine real-world configurations verified 81 of 131 evaluated cases with the published `1.0.0` package. This count includes representative mappings, diagnostics, recoveries, and expected policy rejections from the four supplied models.

!!! note "Scope of real-world evaluation evidence"
    The OntoUML Visual Paradigm plugin versions used to export these four inputs are unverified. An OWL 2 DL profile check reported zero findings for the four import-enabled real-world ontologies when the stable import resolved to [DKGM Vocabulary 0.1.5](https://w3id.org/directkg/vocab/dkgm/0.1.5). The import-disabled Sex and Gender graph also returned zero findings. These results concern the tested graphs and import closure. Logical consistency and entailment require separate assessment. See [Semantics and limitations](../concepts/semantics.md#validation-boundary) and [OWL profile conformance](../reference/output.md#owl-profile-conformance).
