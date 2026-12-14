# Attributes and datatypes

OntoUML DirectKG maps attributes to OWL properties. The attribute type determines the kind of property and its range. See [Semantics and limitations](../concepts/semantics.md#domain-graph-and-inferential-axioms) for how to interpret domains and ranges.

## Property kinds and ranges

An attribute's resolved `propertyType` determines its property kind and range; `rdfs:domain` is always its owning class's generated local `owl:Class`. Primitive normalization and Visual Paradigm `void` recognition apply **only** when the resolved target `Class` has `stereotype == "datatype"`.

| Resolved source type | Property kind | Range |
| --- | --- | --- |
| Supported primitive datatype (`stereotype == "datatype"`) | `owl:DatatypeProperty` | Registered XSD datatype |
| Custom `datatype` (`stereotype == "datatype"`) | `owl:ObjectProperty` | Reified custom datatype class |
| `enumeration` | `owl:ObjectProperty` | Generated enumeration class |
| Other `Class` with a generated local `owl:Class` (ordinary OntoUML class stereotypes, `null` stereotype, or unrecognized custom stereotypes accepted under [stereotype policy](../reference/controls.md#established-controls)) | `owl:ObjectProperty` | Target `Class`'s generated local `owl:Class` |
| Explicit `null` | `owl:DatatypeProperty` | None |
| Recognized Visual Paradigm `void` (`stereotype == "datatype"`) | `owl:DatatypeProperty` | None; nonfatal warning |

An enumeration-valued attribute therefore links to enumeration individuals rather than string literals. See [Enumerations and closure](classes.md#enumerations-and-closure). Distinct modeled attributes remain distinct properties even when their names coincide; [identifier disambiguation](../reference/identifiers.md#names-escaping-and-collisions) never changes the property kind.

### Class-valued attributes

Whenever an eligible class attribute's `propertyType` resolves to any `Class` that has a generated local `owl:Class`—including custom `datatype`, `enumeration`, ordinary OntoUML class stereotypes (such as `kind`, `subkind`, `role`, `phase`, `category`, `mixin`, `roleMixin`, `phaseMixin`, `relator`, `mode`, `quality`, `event`, `historicalRole`, `situation`, `type`, etc.), a `null` stereotype (accepted under `allow-missing` or `allow-custom`), or an unrecognized custom stereotype (accepted under `allow-custom` with its standard warning)—DirectKG transforms the attribute as an **ordinary `owl:ObjectProperty`** with `rdfs:domain` equal to the owning class's generated local `owl:Class` and `rdfs:range` equal to the target `Class`'s generated local `owl:Class`.

Because primitive normalization and `void` recognition apply only when `stereotype == "datatype"`, a non-`datatype` class named `"string"` or `"void"` (for example with stereotype `kind`) receives its own local `owl:Class`, and an attribute typed by it becomes an `owl:ObjectProperty` targeting that local `owl:Class`.

For attributes transformed as `owl:ObjectProperty` under this rule:

- **No inferred relation stereotypes:** DirectKG generates ordinary `owl:ObjectProperty` declarations and axioms only. It does **not** infer any OntoUML relation stereotype or apply stereotype-specific relation mappings (for example, no `owl:AsymmetricProperty`, `owl:IrreflexiveProperty`, event, dependency, mereological, gUFO, or `dkgm` axioms inferred from attribute `propertyType`, and no derived `Relation` stereotypes).
- **No attribute flattening:** DirectKG does **not** infer or flatten owned attributes of the target `Class` onto the owning class.
- **No named inverses or redundant value restrictions:** Attributes remain excluded from named inverse generation under [Inverse properties](inverses.md#generation-and-eligibility), and no redundant local `owl:allValuesFrom` restriction is generated.
- **All existing attribute rules apply:** Necessary `rdfs:subClassOf` restrictions rather than `owl:equivalentClass`, preservation of explicit multiplicities (subject to `omit-conflicting-constraints` if a property expression becomes non-simple through `subsettedProperties` or `redefinedProperties` hierarchy links beneath an emitted material chain), `isDerived` annotations, distinct property identity, owner qualification, `subsettedProperties`/`redefinedProperties` (subject to rejection of mixed `owl:ObjectProperty`/`owl:DatatypeProperty` inclusions; see [Subsetting](property-features.md#subsetting)), and `isReadOnly`/`isOrdered`/`begin`/`end` comments, labels, descriptions, and language resolution, IRI construction and `dcterms:identifier` annotations, and multiplicity recovery and diagnostics all remain applicable.

Transforming a class attribute whose `propertyType` resolves to a `Class` with a generated local `owl:Class` outside `datatype` and `enumeration` is **non-erroneous under `strict`, `tolerant`, and `best-effort`**: DirectKG emits no extra warning or error solely because the target `Class` is not `datatype` or `enumeration`. Existing structural-error and recovery rules (`UNRESOLVED_ATTRIBUTE_TYPE`) continue to apply for unresolved or invalid `propertyType` references (such as a dangling ID, malformed reference, or non-`Class` reference). A target `Class` without a generated local `owl:Class` (other than handled primitives and `void`, for example a target omitted earlier under `best-effort`) retains its existing unresolved/unavailable-target boundary.

This **specification illustration** assumes `kind` class `Order` has attribute `customer` typed by `kind` class `Person` with explicit multiplicity `1`, and `Person` has its own attribute `fullName` typed by primitive `string`. With name-based identity, no collisions, and entity base `https://example.org/orders#`, the excerpt below shows the accepted v1.0.0 mapping. It omits labels, identifier annotations, the ontology header and import, and provenance.

```turtle
@prefix : <https://example.org/orders#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

:Order a owl:Class ;
    rdfs:subClassOf [ a owl:Restriction ;
        owl:onProperty :customer ;
        owl:qualifiedCardinality "1"^^xsd:nonNegativeInteger ;
        owl:onClass :Person ] .

:Person a owl:Class .

:customer a owl:ObjectProperty ;
    rdfs:domain :Order ;
    rdfs:range :Person .

:fullName a owl:DatatypeProperty ;
    rdfs:domain :Person ;
    rdfs:range xsd:string .
```

### Attributes owned without a local OWL class

When an attribute is owned by a `Class` that does **not** generate a local `owl:Class`—specifically, a registered primitive `datatype` or Visual Paradigm `void`—DirectKG cannot transform that attribute and reports a structural transformation **ERROR** identifying the affected attribute, its owning `Class`, and the missing local `owl:Class` representation.

DirectKG must **not** generate a local `owl:Class` for a registered primitive `datatype` or `void`, introduce a domainless attribute property, or silently discard mandatory `rdfs:domain` and cardinality mappings to retain an otherwise incompatible attribute.

Input-policy behavior follows [Policies and precedence](../reference/diagnostics.md#policies-and-precedence):

- **`strict` and `tolerant`:** Conversion aborts (`aborted` outcome, no ontology delivered).
- **`best-effort`:** DirectKG retains **ERROR** severity, omits the affected attribute and all output dependent on it—including any OWL property declaration, `rdfs:domain`, `rdfs:range`, labels, comments, source-ID annotations, multiplicity-derived cardinality restrictions, IRI candidate claims, and attribute-level processing or diagnostics (such as `propertyType` resolution, naming fallbacks, `void` warnings, flag annotations, and cardinality diagnostics) arising solely from transforming that attribute—and preserves independently transformable elements.

Dependent `subsettedProperties` and `redefinedProperties` references under `best-effort` follow [Subsetting](property-features.md#subsetting): inclusions referencing an attribute omitted under this rule, as well as inclusions declared on the omitted attribute itself, are omitted cleanly without generating an additional `UNRESOLVED_PROPERTY_REFERENCE` error. Suppression applies strictly to targets known to have been omitted under this owner-lacks-local-class rule (alongside omitted relations and unsupported relation-valued connectors); genuinely unresolved, malformed, or otherwise independently invalid references (including targets omitted due to `UNRESOLVED_ATTRIBUTE_TYPE`) retain their established diagnostics.

This rule does **not** affect attributes *owned by* classes that generate local `owl:Class` resources—including custom `datatype` classes, `enumeration` classes, ordinary OntoUML class stereotypes, `null` stereotype, and accepted custom stereotypes—and preserves the existing mappings for attributes *typed by* registered primitives, `void`, or `propertyType: null` when owned by a class with a generated local `owl:Class`. Established diagnostic precedence (fatal duplicate declaration IDs, stereotype acceptance and rejection, and source-ID validity ), identifier and stereotype policies, the eight stable diagnostic codes (selecting no new stable diagnostic identifier), and existing configuration options remain unchanged.

This rule addresses a DirectKG transformation limitation (because registered primitives and `void` lack a generated local `owl:Class` for mandatory `rdfs:domain` and `rdfs:subClassOf` cardinality restrictions); it must **not** be interpreted as declaring the source OntoUML model semantically invalid or introducing additional semantic validation.

### Class properties container and entry validation

Absent `Class.properties`, explicit `Class.properties: null`, and `Class.properties: []` are accepted as empty without an error or warning. Any non-null, non-array `Class.properties` value, any non-object entry, or any non-`Property` entry (including known non-`Property` OntoUML types, valid unknown string `type` values, or objects lacking a valid string `type`) triggers a structural **ERROR** (not `UNKNOWN_INFORMATION`): `strict` and `tolerant` abort, while `best-effort` retains **ERROR** severity, omits the malformed container or invalid entry without generating an attribute property or dependent output, and retains the owning `Class` (where eligible), valid `Property` siblings in the same array, and independent mappings. See [Class properties and non-enumeration literals](../reference/diagnostics.md#class-properties-and-non-enumeration-literals) for duplicate-ID, stereotype, and declaration-ID precedence, and dependent property-inclusion handling for unindexed non-`Property` entries.

`isDerived` does not suppress ordinary attribute transformation; its [comment mapping](../reference/text.md#derived-status-comments) is separate. Supported `isReadOnly: true` and `isOrdered: true` declarations also have comment mappings, with INFO for each preserved ordering occurrence. Those comments do not implement read-only enforcement or ordered property values. See [Property features](property-features.md#read-only-and-aggregation-comments) and its [ordering explanation](property-features.md#ordering-without-ordered-values).

`isDerived`, `isReadOnly`, and `isOrdered` are the defined Boolean flags on `Property` (`isAbstract` is not a defined field on `Property` and remains governed by `UNKNOWN_INFORMATION`). On surviving attributes, any non-`null`, non-boolean value triggers a structural **ERROR** (`strict` and `tolerant` abort; `best-effort` omits only the malformed flag field and its associated comment or INFO diagnostic while preserving the attribute, valid sibling flags, and independent mappings), whereas attributes omitted earlier under [Attributes owned without a local OWL class](#attributes-owned-without-a-local-owl-class) retain precedence and do not trigger secondary Boolean-flag errors. See [Malformed Boolean flags](../reference/diagnostics.md#malformed-boolean-flags).

Explicit recognized `begin` and `end` stereotypes have [boundary stereotype comment preservation](property-features.md#boundary-stereotype-comments). They do not select a temporal datatype or change the existing typing, range, or cardinality mapping.

## Primitive registry

The **complete current primitive registry contains nine entries** (reused for both primitive-valued attributes and compatible [datatype-valued ordinary relations](relations.md#datatype-valued-relations-and-compatibility)). Visual Paradigm `void` is recognized separately and is not a tenth primitive mapping.

| Normalized key | RDF range |
| --- | --- |
| `boolean` | `xsd:boolean` |
| `byte` | `xsd:byte` |
| `char` | `xsd:string` |
| `double` | `xsd:double` |
| `float` | `xsd:float` |
| `int` | `xsd:int` |
| `long` | `xsd:long` |
| `short` | `xsd:short` |
| `string` | `xsd:string` |

Here `xsd:` denotes `http://www.w3.org/2001/XMLSchema#`. Mapping `char` to `xsd:string` deliberately loses the one-character constraint. It adds no one-character validation or substitute restriction.

Primitive recognition is exact registry lookup after lexical normalization and applies only to `datatype` classifiers (`stereotype == "datatype"`). The normalization should perform Unicode normalization, surrounding-whitespace trimming and case folding; recognize known XSD prefix/namespace forms before ordinary normalization; and ignore whitespace, hyphen, and underscore separators. Recognition of standard prefixed/full XSD names should be limited to those supported entries. These recommendations do not register additional mappings.

No fuzzy matching, spelling correction, stemming, plural adjustment, abbreviation expansion, translation, or synonym detection is allowed. `int` and `integer` denote semantically distinct XSD datatypes; the registry registers only `int`. Aliases such as `bool`, `str`, `wholeNumber`, and `integer32` are not activated by resembling registered entries. Additional primitives require a separate accepted decision; an otherwise supported modeled datatype outside the registry receives custom-datatype treatment.

For a localized datatype name, first validate the textual fields and apply [deterministic multilingual selection](../reference/identifiers.md#multilingual-naming) over valid `languageString` entries only, then pass **only the selected original source text** through primitive normalization/lookup. Invalid `languageString` entries must not participate in or pollute primitive recognition (regardless of `--language` or `--iri-strategy id`); under `best-effort`, invalid entries or wrong whole-field `name` types are omitted with **ERROR** retained while valid siblings remain eligible, and if zero valid entries remain, the custom-datatype fallback applies. See [Malformed textual and language-tag carriers](../reference/diagnostics.md#malformed-textual-and-language-tag-carriers) for the policy table. Do not use a normalized/disambiguated IRI, synthetic fallback, or an alternative translation to find a primitive match. Selection is identical under both IRI strategies and independent of language overrides and `Project.languages`.

For example, `{"de":"Ganzzahl","en":"int"}` selects `Ganzzahl`, so existing custom-datatype treatment applies. `{"en":"int","nl":"float"}` selects `int` and resolves to `xsd:int`; the unselected translation adds no competing-outcome diagnostic. Multiple localized values introduce no new primitive-conflict check; existing naming, input, and `void` diagnostics still apply.

## Untyped and void

An explicit `propertyType: null` means **unspecified typing**. Keep the datatype property, owner domain, and applicable explicit cardinality in the unqualified data form (`owl:minCardinality`, `owl:maxCardinality`, or `owl:cardinality` with neither `owl:onClass` nor `owl:onDataRange`). Generate no range, qualifier, or value-type restriction; do not guess `rdfs:Literal`, `xsd:string`, or another datatype. Null typing is not automatically an input error.

An **absent `propertyType` field** on a class attribute is a structural ERROR. Under `strict` and `tolerant`, conversion aborts. Under `best-effort`, omit the affected attribute and its dependent output while preserving independently transformable elements. See [Absent attribute property type](../reference/diagnostics.md#absent-attribute-property-type) for recovery, dependent references.

The downloadable [classes-and-attributes example](../examples/index.md#classes-and-untyped-attributes) pairs a checked adaptation of an OntoUML/UFO Catalog model with a labeled Turtle illustration of two distinct untyped attributes and their owner domains.

Visual Paradigm `void` (`stereotype == "datatype"`) means **an explicitly selected, recognized but unsupported type**. This rangeless `owl:DatatypeProperty` and warning handling applies to **`void`-typed attributes only** (when owned by a class with a generated local `owl:Class`): keep the attribute as a datatype property, its domain, and applicable explicit cardinality in the unqualified data form (`owl:minCardinality`, `owl:maxCardinality`, or `owl:cardinality` with neither `owl:onClass` nor `owl:onDataRange`), but supply no range, qualifier, or local value-type restriction from `void`. The datatype element creates neither a local class nor an OWL datatype. A nonfatal warning must identify the attribute, owner, `void`, and missing mapping/range where available. By contrast, an ordinary binary relation whose target resolves to `void` (`Class → void`) is a structural **ERROR** under [Datatype-valued relations](relations.md#datatype-valued-relations-and-compatibility), and an attribute *owned by* `void` (or a registered primitive `datatype`) is a structural **ERROR** under [Attributes owned without a local OWL class](#attributes-owned-without-a-local-owl-class); neither generates a rangeless datatype property or domainless property.

!!! warning "The void type does not prohibit values"

    Do not substitute an XSD datatype, `rdfs:Literal`, `owl:Nothing`, `owl:bottomDataProperty`, `xsd:anySimpleType`, `xsd:anyAtomicType`, or an invented empty datatype for `void`. In particular, `void` does not mean that an attribute must have no values. Its warning and unsupported status distinguish it from null typing; both preserve an attribute's otherwise applicable mappings.

## Cardinalities and structured datatypes

### Necessary cardinality constraints

Attribute constraints use `rdfs:subClassOf` restrictions: they are necessary conditions, not exhaustive `owl:equivalentClass` definitions. Their OWL interpretation does not turn an absent assertion into a closed-world validation failure.

In the accepted v1.0.0 mapping, the cardinality restriction encoding depends on the attribute's resolved property kind and global range (see the complete predicate table in [Relation cardinalities](relations.md#relation-cardinalities)):

- **Class-valued attributes (`owl:ObjectProperty`):** Use the qualified object cardinality predicates (`owl:minQualifiedCardinality`, `owl:maxQualifiedCardinality`, `owl:qualifiedCardinality`) with exactly one `owl:onClass`, set to the same resolved value class used as the property's global `rdfs:range`, and no `owl:onDataRange`. This includes structured custom datatypes and enumerations mapped as classes. Do not emit an unqualified object cardinality as a fallback.
- **Supported primitive-valued attributes (`owl:DatatypeProperty` with a resolved registered primitive datatype):** Use the qualified data cardinality predicates (`owl:minQualifiedCardinality`, `owl:maxQualifiedCardinality`, `owl:qualifiedCardinality`) with exactly one `owl:onDataRange` referencing the same resolved XSD datatype IRI used as the property's global `rdfs:range`, and no `owl:onClass`. Use that resolved mapping directly without deriving a qualifier from other properties or axioms.
- **Untyped (`propertyType: null`) and recognized Visual Paradigm `void` attributes (`owl:DatatypeProperty` without a global range):** Retain the unqualified data cardinality predicates (`owl:minCardinality`, `owl:maxCardinality`, `owl:cardinality`) with neither `owl:onClass` nor `owl:onDataRange`. Do not invent a range or qualifier, including `rdfs:Literal`.

Every restriction preserves its owning `rdfs:subClassOf` holder, `owl:onProperty`, numeric bound, and `xsd:nonNegativeInteger` literal datatype. Neither the CLI nor the Python API exposes a representation selector. Cardinality mapping and the omission of redundant local `owl:allValuesFrom` restrictions remain separate rules. Note that the current `0.0.0.dev1` development implementation emits unqualified data cardinalities until qualified data cardinalities are implemented for v1.0.0.

Under OWL 2 Direct Semantics, the retained global `rdfs:range` entails that every value of a class-valued attribute belongs to the qualifying class and every value of a primitive-valued attribute lies in the qualifying datatype's value space, including values inherited through subproperty axioms. Qualified and unqualified minimum, maximum, and exact restrictions therefore count the same distinct interpreted values, including at a bound of zero—preserving class extension, consistency, and class satisfiability without implying identical asserted RDF graphs, equivalence under RDF-Based Semantics, or a reasoning-performance guarantee. See [Relation cardinalities](relations.md#relation-cardinalities) for the full comparison across all three encodings and [Graph and text stability](../reference/output.md#graph-and-text-stability) for adapting SPARQL queries.

This **specification illustration** (accepted v1.0.0 mapping, not captured converter output) assumes `Address` owns a primitive-valued attribute `house_number` (`string`, multiplicity `0..1`) and an untyped attribute `note` (`propertyType: null`, multiplicity `0..1`), with name-based identity, no collisions, and entity base `https://example.org/addresses#`. It omits labels, identifier annotations, ontology header and import, and provenance:

```turtle
@prefix : <https://example.org/addresses#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

:house_number a owl:DatatypeProperty ;
    rdfs:domain :Address ;
    rdfs:range xsd:string .

:note a owl:DatatypeProperty ;
    rdfs:domain :Address .

:Address a owl:Class ;
    rdfs:subClassOf [ a owl:Restriction ;
        owl:onProperty :house_number ;
        owl:maxQualifiedCardinality "1"^^xsd:nonNegativeInteger ;
        owl:onDataRange xsd:string ] ,
    [ a owl:Restriction ;
        owl:onProperty :note ;
        owl:maxCardinality "1"^^xsd:nonNegativeInteger ] .
```

| Explicit multiplicity | Required numeric constraint |
| --- | --- |
| `1` | Exactly one |
| `1..*` | Minimum one |
| `0..1` | Maximum one |
| `2..5` | Minimum two and maximum five |
| `l..u` | Minimum `l` when positive; maximum `u` when finite |
| `l..u` with equal numeric bounds | Exact cardinality may replace the separate minimum/maximum constraints |
| `*` or `0..*` | No numeric bound to express as a cardinality restriction |
| Explicit JSON `null` | No cardinality restriction, guessed default, or diagnostic solely for null |

An absent cardinality field also supplies no restriction/default, but requires a warning and continuation of all other applicable mappings under every input policy. Explicit null remains distinct from both absent and explicitly unbounded input.

Contradictory nonnegative numeric bounds such as `5..2` remain minimum five and maximum two under every policy, without a warning/error solely for the contradiction. The resulting class can be unsatisfiable. Untranslatable bounds, lexical normalization, and ambiguous malformed expressions instead follow the [multiplicity recovery rules](../reference/diagnostics.md#multiplicity-parsing-and-recovery); `best-effort` preserves independently valid bounds only where those rules permit. See [Multiplicity parsing and recovery](../reference/diagnostics.md#multiplicity-parsing-and-recovery) for the full parsing rules.

Multiplicity restrictions using object-property expressions made non-simple by actually emitted material chains are subject to the targeted `omit-conflicting-constraints` treatment, including accepted subproperty/inverse propagation. Other independently applicable constraints remain; see the [chain-control boundary](../reference/controls.md#material-chains-have-targeted-effects). [Material-chain modes](derivations-and-chains.md#material-chain-modes) explains the propagation and affected constraints.

### Structured custom datatypes

An otherwise supported `datatype` classifier that is neither a registered primitive nor `void` becomes a reified `owl:Class`. Attributes, and otherwise eligible explicit class-endpoint relations, targeting it become object properties with that class as range. Do not infer an XSD mapping from a suggestive name: `TimeInterval` does not automatically become `xsd:duration`.

Preserve the structured value. Do not flatten its attributes into the referring class; transform nested custom datatype properties recursively under the same rules. Relation-valued endpoints keep their independently specified connector boundaries.

This **specification illustration** assumes `Person` has an `address` attribute typed by custom datatype `Address`, whose `postcode` attribute has registered primitive type `string`. With name-based identity, no collisions, and entity base `https://example.org/addresses#`, the selected declarations below are a parseable excerpt. They omit cardinalities, labels, identifier annotations, ontology header/import, and provenance, and are not captured output.

```turtle
@prefix : <https://example.org/addresses#> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

:Person a owl:Class .
:Address a owl:Class .
:address a owl:ObjectProperty ;
    rdfs:domain :Person ;
    rdfs:range :Address .
:postcode a owl:DatatypeProperty ;
    rdfs:domain :Address ;
    rdfs:range xsd:string .
```

Typed attributes keep their global range. DirectKG does not add local `owl:allValuesFrom` solely to repeat that range, and the former optional control has been removed. No new class-specific value-restriction feature or extension to ordinary relations is established by that removal.
