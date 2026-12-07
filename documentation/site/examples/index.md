# Examples

This page presents verified inline mapping examples and downloadable example files. For the classes-and-attributes pair below, the downloadable Turtle remains a **specification illustration**, not captured output. [Getting started](../getting-started.md) supplies a verified development-package installation and conversion of the same JSON, while the [Python API reference](../reference/api/index.md) is generated from real source objects.

## Examples and evidence status

### Classes and untyped attributes

The example retains two banking-model classes, `Operação` and `Recibo`, each with a distinct attribute named `valor`. It illustrates [class declarations](../mapping/classes.md#classes-and-disjointness), [unspecified attribute typing](../mapping/attributes-and-datatypes.md#untyped-and-void), and [source-ID identity](../reference/identifiers.md#strategy-and-renaming).

The JSON is a complete, bounded **adaptation** of a Catalog project. Its structure and retained values were checked against the supported [input contract](../reference/input.md#exporter-contract) and the official VP-plugin 0.5.3 serializers. That is structural evidence, not an executed conversion, a Visual Paradigm round trip, or a guarantee for the full source project or other Catalog models. The original export's plugin version is not established by its Catalog location.

### Catalog source and adaptation

Source: **Bank Account Ontology**, [OntoUML/UFO Catalog model](https://github.com/OntoUML/ontouml-models/tree/99d23ff1e1c2bf58a7bd99ef0156eba79a611c99/models/bank-account2013), at immutable commit `99d23ff1e1c2bf58a7bd99ef0156eba79a611c99`.

- [Original `ontology.json`](https://github.com/OntoUML/ontouml-models/blob/99d23ff1e1c2bf58a7bd99ef0156eba79a611c99/models/bank-account2013/ontology.json), blob `93d9a809d0f88d18344b50f6e961f8090a7ae10e`.
- [Model metadata and attribution record](https://github.com/OntoUML/ontouml-models/blob/99d23ff1e1c2bf58a7bd99ef0156eba79a611c99/models/bank-account2013/metadata.yaml), which describes a classroom model and declares [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The adaptation retains the original Project, root Package, and enclosing `Caixa Banco` Package. It keeps only classes `1H9APOGFS_j2pNya` and `1H9APOGFS_j2pNye` and their complete owned attributes. Those class/attribute objects, source IDs, names, flags, and null values are unchanged. Other model declarations are removed, diagrams are set to `null`, and JSON is reformatted. Package organization remains input structure, not an output mapping.

The retained file has seven declarations with unique nonempty IDs: one Project, two Packages, two Classes, and two Properties. It has no non-null cross-reference to a declaration outside that file. Both attribute `propertyType` and `cardinality` fields are explicitly null; neither is a missing or unresolved reference.

The field/nesting comparison used the [VP-plugin 0.5.3 serialization sources](https://github.com/OntoUML/ontouml-vp-plugin/tree/9fc02b8162db9910f21b8713549cafce2627dad0/src/main/java/it/unibz/inf/ontouml/vp/model/ontouml/serialization) at commit `9fc02b8162db9910f21b8713549cafce2627dad0`: Project/model, Package/contents, Class/properties, Property/null typing and cardinality, their inherited fields, and nullable-array/reference handling. No arbitrary schema-only extensions were introduced.

The adapted JSON and illustrative Turtle pair are distributed under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), consistent with the [Catalog repository license](https://github.com/OntoUML/ontouml-models/blob/99d23ff1e1c2bf58a7bd99ef0156eba79a611c99/LICENSE). Retain the source attribution, license links, and adaptation notice when reusing the pair.

### Effective configuration and interpretation

These settings describe the illustration. [First conversion](../getting-started.md#first-conversion) records a verified development invocation of the same example.

| Setting | Selected behavior |
| --- | --- |
| Entity base | `https://example.org/directkg-example#` |
| IRI strategy | `id` |
| Language override | `pt-BR` |
| DKGM vocabulary | `import` (default) |
| Provenance | `none` |
| External metadata | Not supplied |
| Other controls | Their [established defaults](../reference/controls.md#established-controls) |

The language override tags supported source-authored labels while preserving their text. Each class/attribute uses its own designated source ID. The source underscore becomes `_x5F`, and the leading digit requires the `id_` prefix under [technical ID escaping](../reference/identifiers.md#technical-source-id-escaping). For example, `1H9APOGFS_j2pNyb` becomes local name `id_1H9APOGFS_x5Fj2pNyb`. Equal `valor` labels do not merge the two properties. ID mode adds no RD-28 source-ID annotation.

Both untyped attributes remain `owl:DatatypeProperty` with their respective owner as `rdfs:domain`. Explicit null typing supplies no range; do not infer `xsd:decimal`, `xsd:string`, or another datatype from the banking context or attribute name. Explicit null cardinality supplies no restriction or default. These nulls alone require no diagnostic. Domains remain [inferential axioms](../concepts/semantics.md#domain-graph-and-inferential-axioms), not closed-world validation rules.

The Turtle excerpt includes only those class/property declarations, labels, and domains. It omits the ontology header, including the default DKGM import and Project label, and the applicable classifier-order/flag comments. For example, retained `isAbstract: false` declarations still have the accepted comment/INFO treatment; the excerpt does not show those comments or claim an empty diagnostic report. Provenance is disabled for this illustration.

The [default DKGM import example](../mapping/mereology.md#canonical-vocabulary-and-import) shows the stable import IRI. This `.ttl` file retains its focused scope as a parseable mapping excerpt, **not a complete conversion result or deployable ontology**. Prefix spelling, statement order, and whitespace are illustrative; see [Graph and text stability](../reference/output.md#graph-and-text-stability).

### Ordinary binary relation

This standalone inline example illustrates how OntoUML DirectKG maps a class-to-class ordinary binary relation to a primary OWL object property, a generated named inverse property, and unqualified cardinality restrictions. It is grounded in a verified CLI conversion using the `ontouml-directkg` executable (`0.0.0.dev1`) on a small, original OntoUML model conforming to the supported OntoUML Visual Paradigm plugin (`ontouml-vp-plugin`) 0.5.3 [input contract](../reference/input.md#exporter-contract), distributed under the repository's Apache License 2.0.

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

#### Generated RDF/OWL excerpt

The following Turtle block is a **focused, verified excerpt** of the generated ontology, not a complete conversion output:

```turtle
@prefix : <https://example.org/employment#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

:Person a owl:Class ;
    rdfs:label "Person" ;
    dcterms:identifier "cls_person" ;
    rdfs:subClassOf [ a owl:Restriction ;
            owl:onProperty :worksFor ;
            owl:maxCardinality "1"^^xsd:nonNegativeInteger ] .

:Organization a owl:Class ;
    rdfs:label "Organization" ;
    dcterms:identifier "cls_organization" ;
    rdfs:subClassOf [ a owl:Restriction ;
            owl:onProperty :employee ;
            owl:minCardinality "1"^^xsd:nonNegativeInteger ] .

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
- **Multiplicity-derived restrictions:** The target-end multiplicity `0..1` becomes an unqualified `owl:maxCardinality` necessary condition on `:Person` over `:worksFor`. The source-end multiplicity `1..*` becomes an unqualified `owl:minCardinality` necessary condition on `:Organization` over `:employee`. When named inverses are disabled (`--inverse-properties none`), the reverse restriction instead uses an anonymous inverse expression (`[ owl:inverseOf :worksFor ]`). See [Relation cardinalities](../mapping/relations.md#relation-cardinalities).
- **Omitted output and diagnostics:** The complete conversion (`completed`, zero warnings, zero errors) also emits the ontology header (`<https://example.org/employment> a owl:Ontology`, `rdfs:label "Employment Model"`, and default `owl:imports <https://w3id.org/directkg/vocab/dkgm>`), `rdfs:comment` annotations preserving the explicit `isAbstract: false` and `isDerived: false` declarations on the classes, relation, and association ends, and three `INFO` diagnostics reporting that explicit `isAbstract: false` declarations are preserved as comments without OWL logical enforcement. Transformation provenance is omitted because `--provenance none` is selected; default conversions embed provenance in the ontology graph.
- **Scope and limitations:** This example covers one named class-to-class `material` relation without grounding derivations. It does not illustrate datatype-valued relations, stereotype-derived naming, material property chains, mereological bridges, relation hierarchies, or broader exporter compatibility beyond `ontouml-vp-plugin` 0.5.3. Domains and ranges remain [inferential axioms](../concepts/semantics.md#domain-graph-and-inferential-axioms), and cardinality restrictions express necessary conditions rather than closed-world validation checks. Prefix bindings, statement order, whitespace, and blank-node presentation are not guaranteed byte-for-byte; see [Graph and text stability](../reference/output.md#graph-and-text-stability).

This example is presented inline as a focused excerpt rather than a downloadable file pair.

## Downloadable pairs

| Pair | Complete adapted input | Illustrative mapping excerpt | Question answered |
| --- | --- | --- | --- |
| Classes and attributes | [classes-and-attributes.json](files/classes-and-attributes.json) | [classes-and-attributes.ttl](files/classes-and-attributes.ttl) | How do distinct same-named attributes with null typing/cardinality retain their identity and owner domains? |

These are the canonical downloadable copies. Use [Getting started](../getting-started.md) and the [Python guide](../guides/python.md#conversion-and-configuration) for bounded verified conversion calls; the [CLI guide](../guides/cli.md) explains the wider specified contract.

---

Governing rules: §3.2–3.3; DK-CLS-01; DK-ATT-01–03; DK-DAT-03; DK-IRI-02, 05, 09; DK-LBL-02; DK-GEN-04–08, 10; DK-DIAG-15; §15; baseline consolidated: **2026-11-12**; repository commit: `31ee95dbc43cd411987862a81b80f6f8383e2761`; source: [`documentation/specification/transformation-specification.md`](https://github.com/pedropaulofb/ontouml-directkg/blob/31ee95dbc43cd411987862a81b80f6f8383e2761/documentation/specification/transformation-specification.md).
