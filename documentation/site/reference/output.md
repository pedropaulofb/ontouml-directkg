# Output formats and guarantees { #output-contract }

Use this reference to interpret the ontology and other artifacts produced by OntoUML DirectKG. Artifact delivery depends on the transformation outcome and selected controls.

## Artifacts and serialization

| Artifact | Format | Availability under the accepted contract |
| --- | --- | --- |
| Ontology serialization | RDF 1.1 Turtle | The sole officially supported ontology serialization for CLI output and Python serialization capabilities, subject to transformation eligibility and successful delivery. |
| Separate transformation provenance | Turtle | Sidecar mode, with a concrete output-file path; separate provenance is also available programmatically as a graph under the specified Python contract. |
| Persistent diagnostics | JSON | Explicitly requested CLI diagnostics file, or a separate explicitly invoked Python export operation. Python conversion does not write it automatically. |

A conversion eligible for ontology delivery produces the RDF/OWL graph defined by its applicable mappings. The CLI and Python use RDF 1.1 Turtle when serializing that graph.

Under [RDF 1.1 Concepts §3.3](https://www.w3.org/TR/rdf11-concepts/#section-Graph-Literal), RDF 1.1 language-tag conformance of emitted literals is conditional on the source-data provider or language-override caller supplying grammatically well-formed BCP 47 tags. Successful conversion or Turtle serialization, including acceptance by DirectKG's simplified lexical rule, does not establish grammatical well-formedness. See [Language resolution](text.md#language-resolution) for the responsibility boundary.

The contract establishes no format-selection control. Separate provenance beside `hospital.ttl` uses `hospital.provenance.ttl`; no automatic sidecar filename is invented for stdout or an in-memory graph, and CLI `stdout` ontology streaming remains outside the first-release scope. `<output-stem>.provenance.ttl` is a protected output-artifact path only when `--provenance sidecar` is active. Under `embedded` or `none`, that pathname alone does not cause diagnostics-path alias rejection; the main ontology destination is protected in every mode. The [replacement-aware aliasing contract](diagnostics.md#replacement-aware-cli-aliasing) applies at invocation and export. A new sidecar must not be delivered for an ontology file whose delivery failed.

## Ontology header

### Identity from the entity base

The ontology IRI is derived from the effective entity base: remove a final `#`; otherwise preserve the base, including a final `/`. There is no separate ontology-IRI control.

| Supplied base | Effective entity base | Ontology IRI |
| --- | --- | --- |
| `https://example.org/model` | `https://example.org/model#` | `https://example.org/model` |
| `https://example.org/model/` | `https://example.org/model/` | `https://example.org/model/` |

These are namespace illustrations, not published ontology addresses. The [base control](controls.md#established-controls) records the placeholder default. Invalid supplied bases and configurations deriving the exact stable DKGM ontology IRI are rejected before conversion. Delimiter handling does not authorize trimming or repairing them. See [Exact DKGM ontology identity restriction](identifiers.md#exact-dkgm-ontology-identity-restriction) and [Identifiers and naming](identifiers.md) for identity construction and source-ID annotations.

### Optional ontology version IRI

The optional `--ontology-version-iri IRI` control, with an equivalent optional Python control, adds `owl:versionIRI` on the generated ontology resource when supplied and valid. Its subject remains the ontology IRI derived above; its object is the supplied version IRI. When the control is absent, emit no `owl:versionIRI` statement and no diagnostic solely for its absence.

Validate the supplied value as an absolute IRI permitted for OWL ontology version identifiers. Invalid values follow [configuration rejection before conversion](diagnostics.md#policies-and-precedence), independently of the selected input policy.

This **specification illustration**, not converter output or publication, assumes entity base `https://example.org/model#` and caller-supplied version IRI `https://example.org/model/versions/1`. It shows only the added header statement:

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .

<https://example.org/model>
    owl:versionIRI <https://example.org/model/versions/1> .
```

The caller assigns version identifiers. Do not derive one from a filename, execution timestamp, checksum, or DirectKG software version. This control adds no field to the [supported metadata fields](../guides/metadata-and-provenance.md#external-field-whitelist).

Supplying or changing only the version IRI retains the ontology IRI derivation, generated entity IRIs and selected DKGM vocabulary mode. The version statement is an ontology-header contribution independent of provenance mode.

When provenance is enabled, the [effective configuration record](../guides/metadata-and-provenance.md#required-provenance-representation) must reflect the ontology version IRI setting. In sidecar mode, the [output checksum](../guides/metadata-and-provenance.md#artifacts-and-digests) covers the final serialized ontology bytes, including the version IRI statement when present. This introduces no special provenance exclusion or requirement for provenance values to remain invariant.

Emitting a version IRI neither publishes the ontology nor verifies across executions that repeated use identifies identical ontology content. No cross-run version registry is introduced.

### Vocabulary delivery and descriptive text { #required-import-and-descriptive-text }

The default `import` mode adds `owl:imports <https://w3id.org/directkg/vocab/dkgm>` for the complete vocabulary, even when no covered mereological relation is mapped. `embed` supplies the fixed core locally. `none` supplies only declarations for generic properties targeted by emitted bridges. Both `embed` and `none` omit the DKGM import. See [Vocabulary delivery modes](../mapping/mereology.md#vocabulary-delivery-modes) for the full contract.

!!! warning "Imported axioms can change without changes to the output file"

    In `import` mode, the target is the stable URI representing the vocabulary's latest version, without the property's `#` namespace suffix. Resolving the same import later can bring in changed imported axioms without changing the generated ontology file. The [import example](../mapping/mereology.md#canonical-vocabulary-and-import) uses the stable IRI.

A nonempty source `Project.name` supplies an ontology `rdfs:label`; under the accepted mapping, a nonempty supported `Project.description` supplies an ontology `dcterms:description` ([Description targets](text.md#description-targets)), following source-language rules and the [annotation-property declaration rules](../guides/metadata-and-provenance.md#annotation-property-declarations). Their absence does not generate fallback text or a diagnostic solely for that condition. They do not select ontology identity. An explicitly supplied external title supplements the project name using its separate metadata predicate rather than replacing the source label.

Descriptive metadata remains in the ontology independently of provenance mode. The ontology declaration, selected vocabulary output and domain axioms remain part of the ontology when provenance is `none`.

## Graph and text stability

For unchanged supported input and identical configuration, identity generation and collision resolution obey their governing deterministic rules. This is distinct from byte-identical output.

Turtle serialization preserves the generated graph, including IRIs, literal values, graph connections, and order encoded in RDF lists. Consistent blank-node relabeling is permitted. Statement order, whitespace layout, serialized blank-node labels, exact prefix labels, and declaration order are not guaranteed. Conventional prefixes, including `:` for the effective entity base, are recommended rather than fixed identifiers.

Do not compare RDF examples or conversion results solely as text. Graph comparison can allow blank-node renaming while preserving connections and RDF-list order. This contract requires neither a canonicalization algorithm nor sorting, prefix-selection, or canonicalization controls.

SPARQL queries and other RDF consumers that inspect cardinality restrictions directly must account for DirectKG's qualified cardinality encoding. Both **object restrictions** and **typed primitive data restrictions** (primitive-valued attributes and target ends of compatible datatype-valued binary relations) use the qualified predicates (`owl:minQualifiedCardinality`, `owl:maxQualifiedCardinality`, and `owl:qualifiedCardinality`). Only **untyped (`propertyType: null`) and recognized Visual Paradigm `void` attributes** retain the unqualified predicates (`owl:minCardinality`, `owl:maxCardinality`, and `owl:cardinality`) with neither qualifier. A pattern such as `?restriction owl:maxCardinality ?bound` therefore does not match object restrictions or typed primitive data restrictions in current output. Distinguish the two qualified forms by their qualifier predicate: qualified object restrictions carry exactly one `owl:onClass` (and no `owl:onDataRange`), whereas qualified data restrictions carry exactly one `owl:onDataRange` (and no `owl:onClass`).

Earlier pre-release development outputs (including earlier `0.0.0.dev1` graphs) may contain unqualified data restrictions or unqualified object restrictions instead of the current qualified forms. Consumers querying both earlier development graphs and current graphs should match both predicate families and inspect `owl:onClass` and `owl:onDataRange` (and, when neither qualifier is present, the property's type declaration). The following illustrative SPARQL pattern retrieves minimum, maximum, and exact cardinality restrictions across both encodings:

```sparql
PREFIX owl:  <http://www.w3.org/2002/07/owl#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

SELECT ?holder ?property ?predicate ?bound ?qualifierClass ?qualifierDatatype
WHERE {
  ?holder rdfs:subClassOf ?restriction .
  ?restriction a owl:Restriction ;
               owl:onProperty ?property ;
               ?predicate ?bound .
  VALUES ?predicate {
    owl:minQualifiedCardinality owl:maxQualifiedCardinality owl:qualifiedCardinality
    owl:minCardinality          owl:maxCardinality          owl:cardinality
  }
  OPTIONAL { ?restriction owl:onClass     ?qualifierClass . }
  OPTIONAL { ?restriction owl:onDataRange ?qualifierDatatype . }
}
```

In current output, `?qualifierClass` is bound for object restrictions, `?qualifierDatatype` is bound for primitive-valued data restrictions, and both remain unbound for rangeless untyped or `void` attribute restrictions. Unchanged entailments under OWL 2 Direct Semantics with the [retained typing axioms](../mapping/relations.md#relation-cardinalities) do not imply identical RDF graphs, equivalence of arbitrary graphs under RDF-Based Semantics, or a reasoning-performance guarantee.

Likewise, direct queries against output governed by the accepted mapping retrieve source-authored descriptions through `dcterms:description`, while transformation-generated explanatory comments remain under `rdfs:comment`. Earlier development output may contain both kinds of text under `rdfs:comment`, so consumers cannot reliably recover their origin from that predicate alone. See [Description targets](text.md#description-targets).

Execution provenance can differ between conversions, including the distinct [transformation activity identifier](../guides/metadata-and-provenance.md#transformation-activity-identifiers) and completion timestamp. Its effective-configuration YAML has a separate deterministic-serialization requirement. Source JSON checksums use SHA-256 over the exact bytes read from the [required source file](input.md#source-file-input), not a serialization of parsed data. A sidecar's ontology-file digest still covers the final serialized ontology bytes. Self-referential digests of embedded provenance remain prohibited. See [Artifacts and digests](../guides/metadata-and-provenance.md#artifacts-and-digests) for checksum scope and accepted exclusions.

### Compatibility of repeated-label treatment

DirectKG v1.0.0 preserves distinct generated entities even when they share the same label. The default treatment of repeated labels, including label disambiguation and the introduction of additional generated superclasses or superproperties, may evolve in future minor releases.

If the default changes, the original treatment will remain explicitly selectable through both the CLI and the Python API. Alternative strategies will preserve existing entity identities, source terminology, and core domain semantics, but may change the generated labels and associated RDF structure.

Such changes will be documented in the release notes and accompanying documentation, including migration guidance. This limited compatibility provision does not relax other guarantees or authorize backward-incompatible changes under [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## OWL profile conformance

DirectKG can produce OWL 2 DL-conformant ontologies from suitable source models and configurations, but gives no general guarantee of OWL 2 DL, EL, QL, or RL conformance. DirectKG does not perform general runtime OWL profile validation, is not an OntoUML semantic validator, and does not select a fallback reasoning regime merely because an ontology falls outside OWL 2 DL. A `completed` transformation outcome, successful Turtle serialization, valid RDF graph, or absence of a particular diagnostic does not establish OWL 2 DL conformance.

Assess conformance for the particular ontology and its **axiom closure**, which includes its own axioms, the axioms of resolved imports, and—when assessing a consumer's combined ontology—any separately supplied axioms. The selected [DKGM Vocabulary delivery mode](../mapping/mereology.md#vocabulary-delivery-modes) determines which vocabulary axioms enter that assessment.

| DKGM mode | Axioms to include in the assessment |
| --- | --- |
| `import` | Include the DKGM Vocabulary actually resolved through the import. |
| `embed` | Include the fixed local DKGM core as part of the generated graph. |
| `none` | Include separately supplied axioms only when assessing the consumer's combined ontology. |

The [annotation declaration rule](../guides/metadata-and-provenance.md#annotation-property-declarations) supplies missing types for eligible annotations in the generated ontology. The [execution-provenance declaration rule](../guides/metadata-and-provenance.md#execution-provenance-declarations) supplies missing class, object property, and datatype property declarations in the graph carrying the corresponding provenance facts. These rules add observable RDF triples while preserving the original assertions and domain axioms.

Local declarations address specific typing requirements. Assess any remaining profile findings against the actual axiom closure, including incompatible typing in the receiving graph or in imports resolved by the consumer, such as the DKGM Vocabulary. An embedded execution record is part of the ontology graph. A separate provenance sidecar is its own artifact and has no standalone OWL 2 DL conformance requirement. If you combine it with the ontology, assess the combined axiom closure.

DirectKG distinguishes three compatibility mechanisms with separate scopes:

- **Targeted material-chain omission:** Under `--material-property-chains omit-conflicting-constraints`, DirectKG omits only multiplicity-derived object cardinality restrictions and relation-generalization-set property-disjointness axioms whose property expressions become non-simple from emitted material chains. See [Material-chain compatibility and notices](../mapping/derivations-and-chains.md#owl-compatibility).
- **Per-axiom compatibility gate:** In every material-chain mode, DirectKG checks five specific additional relation axioms individually for simplicity before emitting them: asymmetry for `characterization`, `mediation`, and `participational`; irreflexivity for `externalDependence`; and applicable characterization–external-dependence property disjointness. See [Per-axiom compatibility](../mapping/relations.md#compatibility-of-each-addition).
- **Retained source-specific mereological asymmetry:** Primary-property `owl:AsymmetricProperty` declarations for covered mereological relations (`componentOf`, `memberOf`, `subCollectionOf`, and `subQuantityOf`) remain applicable in every material-chain mode and every DKGM Vocabulary mode, outside both targeted material-chain omission and the five-addition gate. See [Simplicity and controls](../mapping/mereology.md#simplicity-and-controls).

The profile contract adds no runtime validation or conversion outcome; outcomes follow the [transformation and recovery rules](diagnostics.md#outcomes-and-output-eligibility). For authoritative profile definitions and conformance criteria, see [W3C OWL 2 Conformance](https://www.w3.org/TR/owl2-conformance/) and [W3C OWL 2 Profiles](https://www.w3.org/TR/owl2-profiles/).

### OWL 2 DL compatibility guidance

The settings below reduce known incompatibilities without guaranteeing OWL 2 DL conformance for every supported input. Assess the ontology and its axiom closure for each input, including when the outcome is `completed`. A dedicated OWL 2 DL mode and additional profile-specific configuration constraints are outside first-release scope.

These recommendations apply to both interfaces. The Python names below match the [conversion signature](api/index.md#ontouml_directkg.convert). Equivalent controls have the same choices, defaults, and effects. [Interface parity](controls.md#interface-parity) · [Conversion API](api/index.md#ontouml_directkg.convert)

- **Material chains.** Start with the default `--material-property-chains none` (Python `material_property_chains="none"`). This disables material–relator and material–mode chains while retaining independently applicable cardinality and property-disjointness axioms. The `omit-conflicting-constraints` mode omits only the specified multiplicity restrictions and relation-set disjointness axioms on property expressions made non-simple by actually emitted material chains, including effects propagated through the hierarchy and inverses. The `preserve-conflicting-constraints` mode retains otherwise applicable cardinality and relation-set disjointness constraints, including those that conflict with a chain. Selecting a chain-generating mode does not by itself place an ontology outside OWL 2 DL, and selecting `none` or `omit-conflicting-constraints` does not guarantee conformance. Choosing between modes trades chain-derived entailments, retained logical constraints, and OWL 2 DL compatibility. [Targeted treatment and notices](../mapping/derivations-and-chains.md#owl-compatibility)
- **DKGM delivery.** Use `--dkgm-vocabulary none` (Python `dkgm_vocabulary="none"`) when generic mereological chains are unnecessary in the generated ontology. It omits the import and generic chains, retains source-specific bridges and primary-property asymmetry, and declares the generic targets of emitted bridges locally; consumers needing the generic entailments must supply the chain axioms or equivalent rules to their reasoner. The `embed` mode retains the fixed core locally, where `dkgm:memberOf`, `dkgm:subCollectionOf`, and `dkgm:subQuantityOf` are non-simple chain conclusions while `dkgm:componentOf` has no generic chain or transitivity axiom in the accepted core. An ordinary bridge alone does not make its source-specific subproperty non-simple. In default `import` mode, assess the vocabulary actually resolved through the import; DirectKG does not dynamically retrieve or validate arbitrary import closures at runtime. DKGM delivery and material chains have independent controls, so selecting `--dkgm-vocabulary none` does not resolve a non-simple source-specific mereological property caused by an emitted material chain. [Vocabulary delivery modes and warnings](../mapping/mereology.md#vocabulary-delivery-modes)
- **Domain namespace.** Use `--base-iri` (Python `base_iri`) with a dedicated namespace such as `https://example.org/model#` to keep generated IRIs separate from reserved OWL terms and terms in DKGM and other vocabularies used by the ontology. DirectKG rejects a derived ontology IRI equal to the DKGM ontology IRI, but is not a general collision check or a guarantee of OWL profile conformance. [Base and ontology IRIs](identifiers.md#base-and-ontology-iris)
- **Auxiliary RDF.** Use `--omit-identifiers` (Python `omit_identifiers=True`) to suppress the optional source-ID annotations under the `name` strategy. Set `--provenance` (Python `provenance`) to `none` to omit transformation provenance or `sidecar` to keep provenance out of the ontology graph. Automatic sidecar delivery requires a concrete ontology output path. Leave `--metadata-file` (Python `metadata_file`) unset to skip external descriptive metadata. Source-authored descriptive annotations follow their existing rules. [Source identifiers](identifiers.md#source-identifiers) · [Provenance modes](../guides/metadata-and-provenance.md#provenance-modes)

### Known OWL 2 DL compatibility risks { #known-incompatibilities }

These issues can affect OWL 2 DL conformance depending on the source model, configuration, and assessed axiom closure—including when material chains are disabled. Falling outside OWL 2 DL does not, by itself, establish RDF invalidity, ontology inconsistency, class unsatisfiability, or undecidability of a particular reasoning task.

| Risk | Triggering conditions | Available mitigation | Semantic cost or trade-off |
| --- | --- | --- | --- |
| Material chains and cardinality restrictions | An emitted material chain makes a property expression non-simple (directly or via superproperty or inverse links) while a qualified or unqualified object cardinality restriction uses it under `preserve-conflicting-constraints`. | Use `--material-property-chains omit-conflicting-constraints` to omit affected cardinality restrictions, or `--material-property-chains none`. | `omit-conflicting-constraints` removes affected cardinality constraints, reducing logical information; `none` loses chain-derived entailments; `preserve-conflicting-constraints` keeps both despite the simplicity conflict. |
| Material chains and property disjointness | An emitted material chain makes a property expression non-simple (directly or via propagation) while a relation-generalization-set `owl:propertyDisjointWith` axiom uses it under `preserve-conflicting-constraints`. | Use `--material-property-chains omit-conflicting-constraints` to omit affected disjointness pairs, or `--material-property-chains none`. | `omit-conflicting-constraints` omits affected disjointness pairs; `none` loses chain-derived entailments; `preserve-conflicting-constraints` keeps affected pairs despite the simplicity conflict. |
| Source-specific mereological asymmetry | A covered mereological primary property becomes non-simple through an emitted material chain and hierarchy or inverse propagation while retaining `owl:AsymmetricProperty` in both chain-generating modes and all DKGM modes. | Disable material chains (`--material-property-chains none`), or revise an unintended source specialization or propagation path. Changing `--dkgm-vocabulary` alone does not remove this conflict. See [Simplicity and controls](../mapping/mereology.md#simplicity-and-controls). | `none` loses material-chain entailments; retaining asymmetry preserves the prohibition against reciprocal and reflexive links; revising an unintended source link removes that propagation path. |
| Generic DKGM chains | Generic chains for `dkgm:memberOf`, `dkgm:subCollectionOf`, and `dkgm:subQuantityOf` (`import` or `embed`) make those generic properties non-simple; conflicts arise if axioms in the assessed closure require simplicity on them or propagated superproperties/inverses, or affect regularity. Ordinary bridges do not propagate non-simplicity downwards, and `dkgm:componentOf` has no generic chain in the accepted core. | Use `--dkgm-vocabulary none` when generic chains are unnecessary, or avoid conflicting axioms on affected properties in the assessed closure. | Omitting generic chains loses their generic entailments unless supplied separately to the reasoner. |
| Property hierarchy regularity | The combined property hierarchy and property chains across the assessed closure (material chains, generic DKGM chains, resolved imports, or consumer axioms) violate OWL 2 DL's global regularity restriction. | Disable material chains (`--material-property-chains none`), omit generic chains (`--dkgm-vocabulary none`) if involved, or revise the source hierarchy and check the full closure externally. | Removing chains or hierarchy links trades chain-derived or subproperty entailments for regularity; resolving simplicity conflicts alone does not establish regularity. |
| Vocabulary, declarations, and auxiliary RDF | Reserved OWL terms in prohibited positions, IRI collisions assigning conflicting property types, missing non-built-in annotation-property declarations (including in embedded provenance, resolved imports, or consumer axioms), or incompatible typing when the local annotation-declaration rule omits a declaration for an IRI already used as an object or data property. | Use a dedicated `--base-iri`, use `--omit-identifiers`, `--provenance none` or `sidecar`, and leave `--metadata-file` unset when unnecessary, and assess resolved imports and consumer axioms together. | Omitting auxiliary RDF removes optional metadata or in-graph provenance; keeping colliding IRIs retains both the annotation and logical mapping without repairing typing conflicts. |

- **Mixed property kinds.** DirectKG **rejects** mixed `owl:ObjectProperty` and `owl:DatatypeProperty` inclusions (affecting both classifier-owned attributes and relations), mixed object/data relation generalizations, and cross-kind disjointness pairs as structural **ERROR**s, omitting incompatible axioms under `best-effort` rather than emitting subproperty or disjointness axioms across OWL object and datatype properties. For example, an attribute targeting a reified custom datatype cannot subset or redefine an `int` attribute. This targeted property-kind check removes that cross-kind incompatibility without introducing general semantic validation or guaranteeing overall OWL 2 DL conformance. [Subsetting and redefinition](../mapping/property-features.md#subsetting) · [Generalization and disjointness](../mapping/relations.md#generalization-and-disjointness) · [OWL 2 Mapping to RDF Graphs §3.2.5](https://www.w3.org/TR/owl2-mapping-to-rdf/#Parsing_of_Axioms)
- **IRIs, declarations, and auxiliary RDF.** An IRI valid in RDF can be a reserved OWL term used in a prohibited position. A collision with a vocabulary term can assign incompatible property types to one IRI. Non-built-in annotation properties such as `dcterms:identifier` and `dcterms:description` require a compatible declaration in the axiom closure. The local rule omits the new declaration if the IRI already has an object or data property use or type under the applicable contract. The annotation and logical mapping remain, so property-type conflicts can still affect conformance. Declarations and OWL encoding in embedded provenance, resolved imports, and consumer-supplied axioms also affect the assessment. [OWL 2 Structural Specification §§2.4, 3.1, and 5.8.1](https://www.w3.org/TR/owl2-syntax/)
- **Property simplicity and hierarchy regularity.** In OWL 2 DL, a property-chain conclusion becomes non-simple, and non-simplicity can propagate upwards through superproperty links and across inverses. Participating in a chain body alone, or being a subproperty of a non-simple property, does not by itself make a property non-simple. Both qualified and unqualified object cardinality restrictions require simple object property expressions; asymmetry, irreflexivity, and object-property disjointness also require simple properties. This simplicity requirement does not apply to data cardinalities, though applicable OWL typing, datatype, and imports-closure requirements still apply. Property hierarchy regularity is a separate global restriction, so removing specified simplicity conflicts does not establish hierarchy regularity or overall profile conformance. Assess these conditions across the applicable axiom closure, including resolved imports and, for a consumer's combined ontology, separately supplied axioms. The conversion-time gate covers only the five specified additions using the generated graph and known DKGM logical core, rather than all asymmetry, irreflexivity, or disjointness axioms or dynamically retrieved external imports. [OWL 2 Structural Specification §11](https://www.w3.org/TR/owl2-syntax/#Global_Restrictions_on_Axioms_in_OWL_2_DL) · [Per-axiom compatibility](../mapping/relations.md#compatibility-of-each-addition) · [Simplicity and controls](../mapping/mereology.md#simplicity-and-controls)

## Delivery boundaries

### Preserve your input files

!!! warning "Caller responsibility — risk of irreversible input-file damage"

    When using the CLI or Python API, you must select safe destinations for every file-writing operation. None may overwrite, replace, or otherwise damage the supplied OntoUML JSON or any explicitly supplied `metadata.yaml`:

    - Ontology delivery to the selected output path.
    - Automatically derived provenance-sidecar delivery, when active (`<output-stem>.provenance.ttl` beside the ontology output).
    - Explicitly requested diagnostics export, including export after an aborted conversion.

    Check that all of these destinations are independent of both input files before running the CLI or invoking explicit Python delivery or export, including operations performed later. This responsibility applies even if an input is unreadable or missing, or conversion aborts. Unsafe destinations can cause irreversible input-file damage; successful conversion or delivery is not proof that the inputs were preserved.

    DirectKG provides [alias protection between output destinations](diagnostics.md#replacement-aware-cli-aliasing). Check for input-to-output aliases yourself before writing files.

### Transformation outcome and delivery

Transformation outcome and artifact delivery are separate. `completed` and `completed-with-errors` are eligible for ontology delivery, including permitted partial output; `aborted` prohibits delivery of the accumulated ontology. A [reportable unexpected internal failure during transformation](diagnostics.md#unexpected-internal-failures-during-transformation) (once conversion starts through result construction) aborts (`INTERNAL_TRANSFORMATION_FAILURE`) and yields neither an ontology file nor a provenance sidecar. Produced diagnostics remain accessible after accepted aborts, and requested CLI diagnostics export is still attempted. Uniform pre-conversion configuration and invocation rejection—covering all invalid transformation controls, unsupported Python `source` representations (outside `str | os.PathLike[str]`) and metadata-file input representations (outside `str | os.PathLike[str] | None`), and a `--diagnostics-file` alias with a protected destination subject to the invocation-time rejection rule—happens before conversion and creates no ontology, sidecar, diagnostics file, transformation outcome, or conversion-diagnostics report. Raw `bytes` and bytes-valued path-like objects are unsupported for both transformation inputs and are never automatically decoded. `None` denotes absence only for optional metadata; a supplied metadata path must identify `metadata.yaml`. File-processing failures on accepted paths instead follow the [input-handling policies](diagnostics.md#policies-and-precedence).

Conversion and direct programmatic serialization operations (such as `convert()`, `to_turtle()`, and `to_provenance_turtle()`) write no files; direct programmatic serialization errors signal failure programmatically without mutating `diagnostics`, `outcome`, or `ontology`. Explicit delivery (such as `deliver()`) writes complete ontology and sidecar bytes safely without leaving partial artifacts at the destination, and writes no files and adds no diagnostics on an already-aborted result (`outcome == "aborted"`).

Any post-conversion main-ontology file delivery failure before the main ontology write completes—including destination path handling, Turtle serialization, UTF-8 encoding, file creation/writing/replacement, or an unexpected runtime error in that stage (excluding `sidecar` output-provenance construction aborts)—produces `ONTOLOGY_DELIVERY` ERROR (`6` on CLI) and leaves any existing ontology and provenance sidecar untouched, with neither new artifact delivered and Python retaining access to the conversion result and generated graph on serialization or encoding failure. A post-ontology sidecar delivery failure after main ontology writing succeeds produces `SIDECAR_DELIVERY` ERROR (`5` on CLI) while retaining the written ontology and leaving any existing sidecar untouched. Failed diagnostics-file delivery (`4`, including I/O errors, export-time/late aliasing, and unexpected export/serialization errors) likewise does not alter transformation outcome or ontology/sidecar delivery eligibility. Delivery failures must be reported explicitly; a partial file must not be presented as a valid ontology or sidecar, and an older destination left in place must be identified as not updated.

Required-provenance construction failure—including both conversion-time provenance construction and post-conversion `sidecar` output-provenance construction inside explicit delivery before writing any ontology or sidecar file—produces `REQUIRED_PROVENANCE` and aborts before writing under every input policy, leaving existing ontology and sidecar files untouched while still attempting requested `--diagnostics-file` export (`3` on CLI, overridden by `4`). It must not silently change the requested provenance mode. Console-only (`stdout` or `stderr`) write, encode, or flush failures alone do not alter outcomes, collected diagnostics, Python results, delivered files, requested `--diagnostics-file` export attempts, or applicable CLI exit codes (`0`–`7`). Residual unexpected runtime failures unclassifiable under `0`–`6` (excluding console-only failures) use CLI exit code `7` without adding a fourth transformation outcome or expanding the eight-code diagnostic core.

See [CLI exit codes and delivery failures](../guides/cli.md#exit-codes-and-delivery-failures), [Metadata and provenance failure boundaries](../guides/metadata-and-provenance.md#failure-boundaries), and [Diagnostics and recovery](diagnostics.md) for the detailed contracts. Their accepted controls are already listed in [Configuration options](controls.md).
