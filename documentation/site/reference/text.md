# Labels, comments, and language

OntoUML DirectKG preserves supported names and descriptions as annotations. Name selection, language tagging, and logical axioms follow separate rules.

## Labels and descriptions

### Source labels

A named source property/relation that successfully generates a property preserves its original name as `rdfs:label`. Successfully transformed source-backed non-property resources with names also receive source labels, under either IRI strategy. This includes named classes and enumeration-value individuals. The IRI local name is not a substitute for the label, even when it derives from that same text.

Preserve original wording rather than normalized, qualified, or collision-suffixed IRI text. Selecting one localized value for naming must not discard other applicable source-authored labels. Keep available source text even if it cannot supply an ASCII naming candidate. Do not invent labels for unnamed classes or enumeration literals; [source-ID fallback](identifiers.md#unnamed-or-unusably-named-resources) does not change that boundary.

The generated ontology receives a nonempty top-level `Project.name` as `rdfs:label`. Absent, null, or empty project names produce neither fallback labels nor a diagnostic solely for that absence. Naming the project does not select ontology identity or create a project-ID annotation.

### Primary-relation labels

For a successfully generated primary property, both relation-label modes first use the original relation name, or otherwise a usable **target-end** role name. The source-end role does not substitute for that target role.

| When neither source label is available | Accepted behavior |
| --- | --- |
| `source-only` (default) | Generate no primary-property label |
| `generated` | Add a fallback label from the lexical candidate selected by applicable name-based relation-naming rules |

That lexical candidate retains the established source-field/stereotype/grounding-relator/endpoint naming precedence and conditions. See [Primary direction and naming](../mapping/relations.md#primary-direction-and-naming) for the relation-naming algorithm. The fallback label uses the candidate **before IRI-specific processing**, under both IRI strategies; do not parse the final IRI or include IRI-only encoding, collision qualification, or suffixes.

Stereotype-derived candidates follow the [supported structural-evidence conditions](../mapping/relations.md#structural-evidence-for-semantic-naming). When required roles remain undetermined, the selected endpoint fallback also supplies the generated label; this includes `historicalDependence` when the semantic naming step is reached. Generating that label adds no naming diagnostic solely for label generation; independently applicable naming and limitation warnings remain.

Generated fallback labels receive no automatic source-language propagation, including the explicit language override. Do not add RDF markers, annotations, or auxiliary resources solely to distinguish them from source-authored labels. Absence of such a marker adds no diagnostic or control. These modes leave inverse-label rules and existing naming diagnostics unchanged. See [Configuration options](controls.md#established-controls) for the canonical options and Python `relation_labels` parameter.

### Description targets

Under the accepted mapping, DirectKG preserves nonempty supported source-authored descriptions as `dcterms:description` (`http://purl.org/dc/terms/description`) annotations, without translation, summarization, or automatic removal of embedded markup. RDF serialization escaping may change the serialization while preserving lexical content. Absent, null, or empty descriptions produce no description annotation and no diagnostic solely for that condition.

DirectKG distinguishes source-authored descriptions (`dcterms:description`) from transformation-generated explanatory comments (`rdfs:comment`) by the **origin** of each value. It does not duplicate source descriptions as `rdfs:comment` for compatibility or classify text from its wording. Existing transformation-generated explanatory comments (such as derived-status, abstractness, extensionality, classifier-order, read-only, aggregation, ordering, and boundary-stereotype comments) continue to use `rdfs:comment` with their established wording, language, placement, occurrence conditions, and diagnostics. When a source description and a transformation-generated explanatory comment have identical literal content on the same resource, both annotations are emitted with their respective predicates if both mappings apply.

Because `dcterms:description` is not a built-in OWL 2 annotation property, emitting it in the generated ontology follows the [annotation-property declaration rules](../guides/metadata-and-provenance.md#annotation-property-declarations): DirectKG reuses a compatible declaration already present in the receiving ontology or guaranteed by the active import contract, or otherwise adds one local `dcterms:description a owl:AnnotationProperty` statement (subject to the object/data property typing-conflict guard, without adding imports or performing runtime vocabulary lookups). Absent, omitted, or rejected descriptions do not trigger a declaration.

| Description source | Target, when successfully generated |
| --- | --- |
| Top-level `Project.description` | Generated ontology resource |
| Class, including an enumeration or custom datatype mapped to a local class | Corresponding local class |
| Enumeration literal | Corresponding enumeration-value individual |
| Attribute | Corresponding attribute property |
| Relation | Corresponding primary relation property |
| Target association end | Corresponding primary relation property |
| Source association end | Corresponding named inverse property, if generated |

Relation and target-end descriptions are emitted independently as separate `dcterms:description` values on the primary property; do not concatenate them. Do not automatically copy the enclosing relation's description to its generated inverse. A source-end description does not itself cause inverse generation; if no named inverse exists—including for compatible [datatype-valued relations](../mapping/relations.md#datatype-valued-relations-and-compatibility)—omit it without an extra diagnostic solely for that omission. (An explicit, nonempty source-end role name on a compatible datatype-valued relation still triggers a nonfatal warning for the unavailable inverse role.)

Do not create a resource solely to host a description or attach primitive-datatype descriptions to shared external datatype IRIs. Package descriptions and custom `propertyAssignments` retain their recognized-omission rules. `Project.description` accepts the supported plain and localized forms within the [bounded input contract](input.md#language-enrichment); that does not establish additional metadata mappings, and the [external `metadata.yaml` field whitelist](../guides/metadata-and-provenance.md#external-field-whitelist) does not include `description`.

The following **specification illustration** (not captured converter output) assumes entity base `https://example.org/model#`, a class `Person` with the localized source description `"A human being."@en`, and an explicit `isAbstract: false` declaration. It omits the ontology header, default DKGM import, labels, source-ID annotations, and provenance:

```turtle
@prefix : <https://example.org/model#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .

:Person a owl:Class ;
    dcterms:description "A human being."@en ;
    rdfs:comment "OntoUML class isAbstract: false."@en .

dcterms:description a owl:AnnotationProperty .
```

**Querying asserted RDF and earlier output.** Direct queries against output governed by this mapping retrieve source-authored descriptions through `dcterms:description`, while transformation-generated explanatory comments remain under `rdfs:comment`. Consumers that previously queried `rdfs:comment` to retrieve source descriptions must update those queries to use `dcterms:description` for new output. Outputs from before the description-predicate change may contain both kinds of text under `rdfs:comment`. Use the source model to determine their origin. Some development revisions share the same version string, so use the execution revision to identify the applicable mapping.

## Language resolution

Recognized carriers are the explicit user language override, explicit local keys in supported `languageString` fields, and schema-defined top-level `Project.languages`. For supported source-authored text, use this precedence:

1. Apply the explicit user override in preference to local/project language information.
2. Otherwise preserve the individual value's explicit local language.
3. Otherwise apply exactly one applicable declared project language.
4. Otherwise preserve an untagged literal.

The override accepts one language tag, not a list. Nonempty explicit language tags in `languageString` keys, `Project.languages` array elements, and `--language` must satisfy a full-string match against `^[a-zA-Z]+(?:-[a-zA-Z0-9]+)*$` (without trailing newline characters), matching RDF 1.1 Turtle `LANGTAG` lexical syntax; this is a **simplified lexical validation rule**, not a complete BCP 47 validator or IANA language-subtag registry check. Without an override, preserve applicable explicitly localized versions independently with their respective tags. The empty key denotes unknown language and supplies no explicit local tag; its value can still use a qualifying override or single project language.

**Language-tag responsibility.** Source-data providers and callers supplying a CLI or Python override must supply grammatically well-formed BCP 47 tags ([RFC 5646 §§2.1 and 2.2.9](https://www.rfc-editor.org/rfc/rfc5646.html#section-2.2.9)) and are responsible for their semantic correctness. For example, `a` and `en-a` satisfy the simplified lexical rule but are not grammatically well-formed BCP 47 tags. DirectKG applies the existing language-resolution and naming rules to lexical matches under every input policy, without an additional diagnostic solely for this precondition violation. It adds no BCP 47 grammar validation, normalization, repair, canonicalization, or registry-dependent checks. RDF 1.1 language-tag conformance of emitted literals is conditional on satisfying this precondition; successful conversion or Turtle serialization does not establish it.

Multiple applicable project languages do not authorize choosing one arbitrarily. A source value with neither override nor explicit local language remains untagged and produces the nonfatal ambiguity warning. Avoid unnecessary repetition for individual literals; the warning may be consolidated for the affected project/conversion. Explicitly localized values or values covered by an override do not trigger that ambiguity warning. Several explicit local languages are not themselves ambiguous.

Supplying `--language` does not mask invalid `languageString` entries or malformed `Project.languages`. Under `best-effort`, a malformed `Project.languages` carrier is omitted as a whole—supplying no declared project languages, without a project-language ambiguity warning—and otherwise untagged source text falls back to untagged literals unless `--language` is supplied; malformed whole-field `name`/`description` values or invalid `languageString` entries are omitted individually while valid siblings are retained. See [Malformed textual and language-tag carriers](diagnostics.md#malformed-textual-and-language-tag-carriers) for covered carriers, policy outcomes, precedence.

Plain strings in the export remain untagged unless an override or single applicable project language supplies a tag. Do not infer language from lexical content, locale, editor defaults, or the exporter's internal English default. Custom assignments such as `language`, `lang`, or `locale` are not language carriers; no Visual Paradigm tagged-value convention or package-local declaration is introduced.

This applies only where source-authored text already has a supported mapping: names/roles, descriptions, enumeration labels, project text, and similar supported annotations. It does not add newer-schema features or expand input beyond the bounded enrichment.

| Text category | Boundary |
| --- | --- |
| Supported source-authored text | Apply the precedence above |
| Generated/built-in text, including stereotype names, explanatory comments, diagnostics, vocabulary terms, fixed tool text, and generated fallback labels | No automatic source-language propagation or override; existing required-English comments retain their wording/language rule |
| source-ID annotations | Untagged original strings; no language override |
| External YAML text | Untagged; neither override nor project languages propagate to it |

External descriptive metadata retains its separate [accepted whitelist and mappings](../guides/metadata-and-provenance.md#descriptive-metadata). [Multilingual naming](identifiers.md#multilingual-naming) chooses original lexical input independently of this tagging precedence. Retagging does not choose a different name, reorder translations, or change primitive-recognition input.

## Derived-status comments

Explicit Boolean `isDerived` values, **both `true` and `false`**, are preserved as transformation-generated `rdfs:comment` annotations when their eligible local target is successfully generated.

| Source occurrence | Comment target |
| --- | --- |
| Class, including enumeration/custom datatype | Corresponding local class |
| Attribute | Corresponding attribute property |
| Relation | Corresponding primary relation property |
| Source association end | Corresponding primary relation property |
| Target association end | Corresponding primary relation property |

Relation/end comments must distinguish whether each value belongs to the relation, its source end, or its target end. Each explicit occurrence remains distinguishable. Both end flags are preserved independently of named inverse generation; these comments are not copied onto inverses or enumeration-value individuals.

When no eligible local target exists, omit the comment. Do not create a resource, redirect the comment onto a shared XSD datatype or generic DKGM term, or use another target solely to preserve the flag. Absent/null `isDerived` does not imply either Boolean value.

!!! note "A derived flag does not supply a derivation rule"

    The flag alone supplies no derivation rule, property chain, equivalence, calculation, or other extra logical constraint, and does not suppress ordinary transformation. For example, derived `age` does not authorize inventing a calculation from a birth date. Independently accepted explicit derivation connectors retain their own mappings.

`true` requires a nonfatal INFO **only when its derived-status comment is generated**, identifying the element and explaining that annotation preservation supplies no derivation rule. This limitation alone is not a warning. Do not claim an independently applicable explicit derivation mapping was omitted if it was applied. `false`, or a flag lacking an eligible target, produces no diagnostic solely for that condition; other independently required diagnostics remain.

`isDerived` is a defined Boolean flag on `Class`, `Relation`, and `Property` (surviving attributes and association ends of surviving ordinary relations). Any non-`null`, non-boolean value (`type(val) is not bool`) on a surviving element triggers a structural **ERROR** (`strict` and `tolerant` abort; `best-effort` retains **ERROR** severity, omits only the malformed `isDerived` field—producing no derived-status comment and no INFO for that field—and preserves the owning element, valid sibling flags, and independently applicable mappings). Elements omitted earlier (`«instantiation»`, `«derivation»`, unsupported connectors, or attributes whose owning `Class` lacks a generated local `owl:Class`) retain precedence before flag validation. See [Malformed Boolean flags](diagnostics.md#malformed-boolean-flags).

Descriptions have their separate target rules above. Abstractness, extensionality, and order belong to [Class declarations preserved as comments](../mapping/classes.md#class-declarations-preserved-as-comments); read-only, aggregation, and ordering declarations belong to [Property features](../mapping/property-features.md).

Produced INFO and warnings remain accessible/exportable under the diagnostic contract even when hidden by [console filtering](controls.md#presentation-and-persistence-do-not-change-transformation-outcomes). [Diagnostics and recovery](diagnostics.md#diagnostic-conditions-and-intentional-silence) owns the detailed diagnostic conditions.
