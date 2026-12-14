# Input requirements { #input-contract }

Check the input file, exporter version, and supported model structure before running OntoUML DirectKG.

## Supported exporters { #exporter-contract }

The supported baseline is JSON exported from Visual Paradigm by the official [OntoUML Visual Paradigm plugin release 0.5.3](https://github.com/OntoUML/ontouml-vp-plugin/releases/tag/0.5.3), within DirectKG's accepted transformation scope. Its Project/model structure, element variants, identifiers, nesting, and references remain the baseline. The bounded language extension below does not replace that structure.

Earlier or later exporter versions may work, but compatibility is not guaranteed and is outside the current development/testing commitment. This contract does not require automatic exporter-version detection or historical compatibility adapters.

The standalone OntoUML Schema is an interpretation reference. Arbitrary schema-conformant documents and arbitrary `ontouml-js` output are not thereby accepted. The current association extraction supplies two ends; n-ary relation support is outside scope.

An `ontology.json` file from the OntoUML/UFO Catalog is a candidate example, not evidence of compatibility. A selected file must be checked against this contract before being presented as a supported complete input.

The [classes-and-attributes example](../examples/index.md#catalog-source-and-adaptation) describes an adaptation of an OntoUML/UFO Catalog model checked against the 0.5.3 serialization structure. It identifies the source, the changes made for the example, and the retained references. The check applies to the adapted input only.

### Source file input

Every transformation in the current version requires a concrete OntoUML JSON input file identified by a file path, through both CLI and Python, independently of provenance mode, including `none`. The file's contents remain subject to the exporter baseline above and the accepted language enrichment below.

Preserving the supplied JSON and any explicitly supplied `metadata.yaml` is the caller's responsibility: choose ontology, active sidecar, and diagnostics destinations independent of these inputs. Unsafe destinations can irreversibly damage inputs, even when conversion aborts and diagnostics are exported. See [Preserve your input files](output.md#preserve-your-input-files) for the complete first-release boundary.

Python accepts `str | os.PathLike[str]` for the required source file. Path-like objects must provide a string-valued filesystem path; raw `bytes` and bytes-valued path-like objects are not accepted or automatically decoded. Already parsed JSON objects, Python dictionaries, `None`, and other unsupported representations cannot substitute for the required source file. Passing an unsupported Python source-input representation must be rejected **before conversion starts** under every input policy as a configuration/invocation error under `§15` (signaled programmatically; producing no conversion start, transformation outcome, ontology, provenance sidecar, or conversion-diagnostics report), preserving the distinction from source-file read, parse, or root-structure failures on a supplied path (`UNPROCESSABLE_DOCUMENT`). Internal parsing and processing of that file in memory remain allowed. This restriction does not change Python output or diagnostic capabilities.

Alternative source-input mechanisms are outside the current version's scope, with no commitment to implement them in a future release. Source checksums follow [Artifacts and digests](../guides/metadata-and-provenance.md#artifacts-and-digests).

## Language enrichment

In textual fields already supported by DirectKG, both plain strings and the schema-defined `languageString` representation are accepted. The schema-defined top-level `Project.languages` field supplies project-level language information. Top-level `Project.description` is supported in plain-string or accepted localized form and maps to an ontology `dcterms:description` annotation when nonempty under the accepted mapping ([Description targets](text.md#description-targets)).

The following is a **JSON field fragment illustrating a localized name**. It is not a complete OntoUML Visual Paradigm plugin input document and has not been executed through DirectKG.

```json
{
  "name": {
    "en": "Person",
    "nl": "Persoon"
  }
}
```

For supported source-authored text, language assignment uses this precedence:

1. An explicit user language override.
2. Explicit local language information on the textual value.
3. Exactly one applicable declared project language.
4. An untagged literal.

Without an override, applicable localized values are preserved independently. The empty language key supplies no explicit local tag. Multiple project languages do not authorize choosing one arbitrarily: an otherwise unresolved value remains untagged and produces the specified nonfatal language-assignment warning, with repetition/consolidation.

The override changes literal tagging; it does not select or reorder the original source text used for naming or primitive recognition. Generated/built-in text and external YAML metadata have separate exclusions from source-language propagation. Plain strings in the export remain untagged unless the override or a single applicable project language supplies a tag; the exporter's internal English default is not language evidence.

This extension adds no package-local language declarations, general newer-schema support, or new metadata mappings. Custom `propertyAssignments`, even keys named `language`, `lang`, or `locale`, never supply language information.

Nonempty explicit language tags in supported `languageString` keys, `Project.languages` array elements, and `--language` must satisfy a full-string match against `^[a-zA-Z]+(?:-[a-zA-Z0-9]+)*$` (without trailing newline characters), matching RDF 1.1 Turtle `LANGTAG` lexical syntax. This pattern is explicitly a **simplified lexical validation rule**—not a complete BCP 47 validator or IANA language-subtag registry check. In `languageString`, `""` remains a valid unknown-language key; absent `Project.languages`, `Project.languages: null`, and `Project.languages: []` remain accepted as no declared project languages without a diagnostic.

As an input precondition, the source-data provider must supply grammatically well-formed BCP 47 tags in supported nonempty `languageString` keys and `Project.languages` entries. The caller is likewise responsible for tags supplied through the CLI or Python override. Each is responsible for the grammatical well-formedness and semantic correctness of the tags they supply. DirectKG does not independently enforce this precondition beyond its existing lexical rule. See [Language resolution](text.md#language-resolution) for the distinction and its implications for RDF 1.1 conformance.

On covered elements (`Project`, `Class` [including `«datatype»` `name`], `Relation`, surviving `Property`, and surviving `Literal`; excluding intentionally omitted text), a wrong whole-field `name`/`description` type, an invalid `languageString` entry (non-string value or invalid nonempty lexical tag, including whitespace-only keys), or a malformed `Project.languages` carrier emits a structural **ERROR** regardless of `--language` or `--iri-strategy id` (`strict` and `tolerant` abort; `best-effort` omits only the malformed field, invalid `languageString` entry, or whole `Project.languages` carrier without inventing a single-language tag or issuing a project-language ambiguity warning). See [Malformed textual and language-tag carriers](diagnostics.md#malformed-textual-and-language-tag-carriers) for the policy table, precedence.

See [Labels, comments, and language](text.md) for the text targets and exclusions, and [Multilingual naming](identifiers.md#multilingual-naming) for the separate deterministic selection of naming input.

## Structural requirements

Accepted mappings require source elements and their necessary references to be structurally resolvable. For an ordinary relation undergoing directional-property generation, both classifier endpoints and the required association-end IDs must be valid before either primary or inverse property is generated. A resolved relation-valued endpoint has a different mapping boundary from a null, malformed, or unresolved endpoint.

Non-`«instantiation»` `Relation` elements (including ordinary relations and `«derivation»` relations) require a 2-element `properties` JSON array of `Property` objects. If `properties` is absent, explicitly `null`, not a JSON array, contains non-object or non-`Property` entries, or has length other than `2` (empty, unary, or unsupported n-ary with `>= 3` ends), DirectKG reports a structural **ERROR** (`strict` and `tolerant` abort; `best-effort` omits the relation and all dependent output and continues, without adding n-ary relation support). For `«instantiation»` relations, absent `properties`, explicit `properties: null`, and valid `Property`-object arrays (regardless of length) are discarded under the instantiation mapping, whereas non-array or malformed containers trigger the structural **ERROR**. See [Non-binary and malformed relation properties containers](diagnostics.md#non-binary-and-malformed-relation-properties-containers) for policy outcomes, diagnostic precedence, downstream `best-effort` handling.

Within the existing scope of accepted mappings and required reference resolution, source IDs are opaque strings. An `id` field is **missing** when absent. A supplied ID is **invalid** when null, not a JSON string, empty (`""`), or not encodable as UTF-8. Accept every other string unchanged, including whitespace-only strings. Do not trim, normalize, case-fold, coerce, or invent replacement IDs.

Missing and invalid IDs follow the existing [structural-error policies](diagnostics.md#policies-and-precedence). The duplicate-ID abort rule below remains unchanged.

!!! warning "Duplicate declaration IDs abort under every input policy"

    For separate declarations participating in accepted mappings or required reference resolution, decoded JSON ID strings are compared exactly: no trimming, normalization, or case folding. A duplicate declaration ID is fatal under **every** input policy, even when the declarations have identical contents or unrelated fragments could be transformed. Selecting a declaration, merging declarations, or assigning replacement IDs is prohibited. Ordinary repeated reference objects pointing to one declaration are not duplicate declarations.

Other structural failures follow their applicable recovery rules. Where a specific rule is absent, apply [residual structural recovery](diagnostics.md#residual-structural-recovery) when the existing requirements unambiguously determine affected contributions and safe continuation. `best-effort` does not authorize inventing missing information or delivering syntactically invalid RDF; RDF 1.1 language-tag conformance remains subject to the provider/caller precondition above. It also does not authorize continuation after a stereotype condition rejected by the separate stereotype policy. See [Configuration options](controls.md#control-boundaries) for the policy boundaries.

On any indexed `Class`, `Relation`, or `Property` (including classifier-owned attributes, valid `Property` entries in `Relation.properties`, and indexed misplaced `Property` entries in `Package.contents`), any `stereotype` value that is neither `null`/absent nor a string with at least one non-whitespace character (specifically non-`null`, non-string JSON values and empty or whitespace-only strings) triggers a structural **ERROR** regardless of `--stereotype-policy`: `strict` and `tolerant` abort, while `best-effort` applies hybrid recovery (omitting affected `Class` or `Relation` elements together with their owned `properties`/`literals` descendants at element level, and omitting only the malformed `stereotype` field on surviving `Property` elements). See [Malformed stereotype values](diagnostics.md#malformed-stereotype-values) for policy outcomes, precedence.

Boolean-flag validation is restricted strictly to the defined Boolean flags of each surviving element type (`Class`: `isAbstract`, `isDerived`, `isExtensional`, `isPowertype`; `Relation`: `isAbstract`, `isDerived`; `Property`: `isDerived`, `isReadOnly`, `isOrdered`; `GeneralizationSet`: `isComplete`, `isDisjoint`), while `Project`, `Package`, `Generalization`, and `Literal` define no Boolean flags and unrecognized fields outside an element type's defined field set (such as `isReadOnly`/`isOrdered` on `Relation` or `isAbstract` on `Property`) remain governed by `UNKNOWN_INFORMATION`. Absent fields and explicit `null`, `true`, and `false` keep their existing behavior; any non-`null`, non-boolean value (`type(val) is not bool`) triggers a structural **ERROR** (`strict` and `tolerant` abort; `best-effort` omits only the malformed flag field while preserving the owning element, valid sibling flags, and independent mappings). See [Malformed Boolean flags](diagnostics.md#malformed-boolean-flags) for per-flag omission effects, precedence.

`order` is defined only on `Class` (an `order` field on any other element type remains unrecognized input information governed by `UNKNOWN_INFORMATION`). On a surviving `Class`, absent fields, explicit `null`, and any JSON string are accepted without lexical validation, trimming, or normalization; any non-`null`, non-string JSON value (`int`, `float`, `bool`, `list`, `dict`) triggers a structural **ERROR** (`strict` and `tolerant` abort; `best-effort` omits only the malformed `order` field while preserving the owning `Class`, valid sibling fields, and independent mappings). See [Class declarations preserved as comments](../mapping/classes.md#class-declarations-preserved-as-comments) and [Malformed class order](diagnostics.md#malformed-class-order).

An explicit attribute `propertyType: null` is supported as [unspecified typing](../mapping/attributes-and-datatypes.md#untyped-and-void). An absent `propertyType` field on a class attribute is a structural ERROR. `strict` and `tolerant` abort, while `best-effort` omits the affected attribute and preserves independently transformable elements. See [Absent attribute property type](diagnostics.md#absent-attribute-property-type) for recovery and diagnostic boundaries.

An explicit `cardinality: null` on supported attributes and ordinary relation ends is accepted without substituting a multiplicity or producing a diagnostic solely for null. An absent cardinality field instead has the accepted warning-and-continuation fallback. See [Multiplicity parsing and recovery](diagnostics.md#multiplicity-parsing-and-recovery) for the detailed rules and [Policies and precedence](diagnostics.md#policies-and-precedence) for continuation and abortion.

### Package contents

The root model package and nested packages accept an absent `contents` field, explicit `null`, or an empty JSON array (`[]`) as an empty collection. These representations produce no diagnostic solely for being empty. The OntoUML Visual Paradigm plugin 0.5.3 can export an empty collection as `null`.

A non-null, non-array `contents` value is a structural error. At the root model (`Project.model.contents`) it prevents reliable discovery of declarations and aborts under every input policy. In a nested package, `best-effort` permits omission of the affected contents.

Within valid `Package.contents` arrays (root and nested), permitted package-level declaration types are `Package`, `Class`, `Relation`, `Generalization`, and `GeneralizationSet`. Non-object entries, objects lacking a valid nonempty string `type` (absent, `null`, non-string, empty, or whitespace-only), and misplaced declarations of known OntoUML types not permitted in `Package.contents` (`Project`, `Property`, `Literal`) trigger a structural **ERROR**: `strict` and `tolerant` abort, while `best-effort` retains **ERROR** severity, omits only the malformed or misplaced entry without aborting the root package, and preserves valid siblings in both root and nested packages. Objects inside `Package.contents` carrying a valid nonempty string `type` outside the supported OntoUML declaration-type set (`Project`, `Package`, `Class`, `Relation`, `Property`, `Generalization`, `GeneralizationSet`, `Literal`) continue to use `UNKNOWN_INFORMATION`. See [Malformed package contents](diagnostics.md#malformed-package-contents) for policy outcomes, diagnostic precedence, and dependent property-inclusion handling.

### Class properties and non-enumeration literals

- **`Class.properties`:** Absent `properties`, explicit `properties: null`, and `properties: []` are accepted as empty without a diagnostic. Any non-null, non-array `Class.properties` value, non-object entry, or non-`Property` entry (including known non-`Property` OntoUML types, valid unknown string `type` values, or objects lacking a valid string `type`) triggers a structural **ERROR** (not `UNKNOWN_INFORMATION`): `strict` and `tolerant` abort, while `best-effort` retains **ERROR** severity, omits the malformed container or invalid entry, and retains the owning `Class` (where eligible), valid `Property` siblings, and independent mappings.
- **Non-enumeration `Class.literals`:** For any `Class` without `stereotype == "enumeration"`, absent `literals`, explicit `literals: null`, and `literals: []` are accepted as empty without a diagnostic. Any non-null, non-array `literals` value, non-object/non-`Literal` entry, or valid `Literal` entry triggers a structural **ERROR**: `strict` and `tolerant` abort, while `best-effort` retains **ERROR** severity, omits those `literals` without creating `owl:NamedIndividual`s or enumeration axioms, and retains the owning `Class` (where eligible) and independent mappings. Enumeration classes (`stereotype == "enumeration"`) remain governed by [Enumerations and closure](../mapping/classes.md#enumerations-and-closure).

See [Class properties and non-enumeration literals](diagnostics.md#class-properties-and-non-enumeration-literals) for policy outcomes, duplicate-ID, stereotype, and declaration-ID precedence, and dependent property-inclusion handling.

### Generalization-set membership

Generalizations connecting a resolved `Class` and `Relation` in either direction, and sets whose resolved member endpoints establish mixed class/relation membership, are structural errors. Under `strict` and `tolerant` they abort; under `best-effort` the affected hierarchy contribution or entire mixed-set contribution is omitted. See [Mixed class and relation generalizations and sets](diagnostics.md#mixed-class-and-relation-generalizations-and-sets) for detection and recovery.

Within each set's `generalizations` array, otherwise valid references resolving to the same source `Generalization` declaration count as **one membership**. Identity uses the exact decoded source-ID string, without trimming, normalization, or case folding. Counting is separate for each set and applies under `strict`, `tolerant`, and `best-effort`. The existing class, relation, and categorizer mappings use that effective membership.

Distinct generalization declarations remain distinct members even when they share endpoint classifiers. Repeated references are also distinct from separate declarations sharing an ID: duplicate declaration IDs still abort under every input policy. Repetition alone adds no diagnostic or control; independently required diagnostics remain applicable.

These are **specification illustrations** using shorthand references to declarations, not complete JSON inputs or observed conversion results:

| References in one set | Accepted treatment |
| --- | --- |
| Fully resolved eligible homogeneous set `[g1, g1]` | One member. Apply the existing singleton rules, including required INFO when completeness is applied. |
| Fully resolved `[g1, g2, g1]`, with distinct declarations | Two members. Apply the existing mappings and their prerequisites. |
| `[g1, g1, g2]`, with `g2` unresolved or its transformation failed | Retain the existing error/recovery treatment. Counting `g1` once cannot authorize singleton completeness. |

Counting repeated references once does not authorize ignoring invalid references, unresolved references, or failed member transformations. An explicitly empty array has its own structural-error rule. An incomplete class set with a usable categorizer follows [the bounded categorizer recovery rule](../mapping/higher-order.md#recovery-for-incomplete-categorized-class-sets). A class set with a nonempty `generalizations` array and a present, non-null unusable `categorizer` follows [unusable-categorizer recovery](../mapping/higher-order.md#recovery-for-an-unusable-categorizer), and a relation set with a nonempty `generalizations` array and a present, non-null `categorizer` follows [relation-set categorizer recovery](../mapping/higher-order.md#non-null-categorizer-on-relation-generalization-sets), while an absent or explicit `null` `categorizer` on either set remains uncategorized without error. See [class-set recovery](../mapping/classes.md#singleton-and-recovery-boundaries), [relation-set completeness](../mapping/relations.md#relation-set-completeness), and [diagnostic conditions](diagnostics.md#structural-failures-sets-and-connectors).

A recognized set with an absent, explicitly `null`, or other non-array `generalizations` value follows the [membership-container error rule](diagnostics.md#missing-or-malformed-generalization-set-membership). The OntoUML Visual Paradigm plugin 0.5.3 can export an empty membership collection as JSON `null`. DirectKG processes that value as explicit null.

## Intentional omissions

| Source information | Accepted treatment |
| --- | --- |
| Packages | Traverse when needed to discover supported elements; generate no package resources or annotations, names, descriptions, paths, hierarchy, or membership. |
| Diagrams and presentation data | Omit diagram identities/names, appearances, placement, coordinates, dimensions, routing, grouping, layout, colors, and other concrete syntax. |
| Custom `propertyAssignments` | Recognize and omit; do not derive output, transformation settings, or language information from custom entries. Dedicated exported fields retain their own mappings. |

These defined omissions alone produce no diagnostic and are not unsupported-input conditions under any input policy. Package organization and diagram membership/layout must not alter generated domain-level semantics, entity IRIs, or namespaces. Structural traversal remains distinct from preserving organizational data.

Other recognized omissions, such as `restrictedTo`, have their own rules. Not every omission warrants a warning, and absence of warnings does not establish lossless transformation. The [semantic preservation overview](../concepts/semantics.md#preservation-boundaries) distinguishes partial mappings, comments, and intentional omission.
