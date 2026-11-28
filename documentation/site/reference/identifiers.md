# Identifiers and naming

This reference describes **specified identity construction**, not tested converter behavior. Identity and display text serve different purposes: an IRI can require disambiguation while its source label remains unchanged. The [control catalog](controls.md#established-controls) owns selectable values and defaults. These are IRIs **generated for converted models**; registered project and vocabulary PIDs are described separately in [Persistent identifiers and redirects](persistent-identifiers.md).

## Base and ontology IRIs

The effective entity base supplies the prefix to which generated local names are appended. Preserve a supplied final `#` or `/`; otherwise append `#` without a warning. Derive the ontology IRI by removing a final `#` from that effective base, or preserving it unchanged otherwise, including a final `/`.

| Selected base | Effective entity base | Ontology IRI |
| --- | --- | --- |
| `https://example.org/model` | `https://example.org/model#` | `https://example.org/model` |
| `https://example.org/model#` | `https://example.org/model#` | `https://example.org/model` |
| `https://example.org/model/` | `https://example.org/model/` | `https://example.org/model/` |
| Omitted | `https://example.org/directkg#` | `https://example.org/directkg` |

These are namespace illustrations, not published ontology addresses. Omission requires a nonfatal warning that the default is a placeholder namespace and is not recommended for publication. It does not authorize treating an explicitly empty or whitespace-only supplied value as omission.

Before conversion, validate the supplied, effective, and derived ontology IRIs as syntactically valid absolute RDF IRIs. Beyond the delimiter rule, do not trim, percent-encode repairs, resolve a relative reference, or substitute the placeholder. There is no HTTP(S)-only restriction, network-availability check, or rejection of syntactically permitted Unicode solely because it is Unicode.

For example, relative `my-model` is rejected. `https://example.org/model#part` is itself an absolute IRI, but the delimiter rule would produce invalid `https://example.org/model#part#`; reject the configuration rather than repairing it.

### Exact DKGM ontology identity restriction

DK-IRI-01 (C11, Alternative B) adds one restriction beyond syntactic validation: after ordinary base handling, reject a derived ontology IRI that exactly equals the stable DKGM ontology IRI `https://w3id.org/directkg/vocab/dkgm` (denoted `U` below). Use RDF IRI string equality, with no additional normalization, redirect resolution, or network checks.

| Supplied base | Effective entity base | Derived ontology IRI | Specified disposition |
| --- | --- | --- | --- |
| `U` | `U#` | `U` | Reject |
| `U#` | `U#` | `U` | Reject |
| `U/` | `U/` | `U/` | Preserve existing acceptance |

The restriction protects DKGM's independent ontology identity and avoids using its `U#` term namespace for generated source-specific properties, which could otherwise coincide with the generic properties they specialize. It applies to `import`, `embed`, and `none`, to both `name` and `id`, and to every input policy, even for models without mereological relations. No automatic renaming, substitute base, general namespace reservation, collision detection, or change to caller-supplied version IRI handling is introduced. Other syntactically valid base configurations retain their existing treatment; continue to use a dedicated model namespace and assess [OWL compatibility](output.md#owl-2-dl-compatibility-guidance).

Both syntactic rejection and C11 rejection occur before conversion: CLI code `2`, programmatic Python signaling, and no ontology, provenance sidecar, diagnostics file, transformation outcome, or conversion-diagnostics report. The specification prescribes no particular Python exception class or new stable diagnostic identifier.

**Implementation status.** C11 states the accepted intended behavior. At [registration revision `f656d4ea89cc621a439849d2d4b7fcee726df589`](https://github.com/pedropaulofb/ontouml-directkg/blob/f656d4ea89cc621a439849d2d4b7fcee726df589/src/ontouml_directkg/identity.py#L85-L96), `select_base()` implements the existing syntax and delimiter rules; the additional C11 check remains subject to separate implementation and acceptance-test verification.

There is no independent ontology-IRI control. This derivation leaves entity IRIs intact. DKGM has its own persistent identity across the [vocabulary delivery modes](../mapping/mereology.md#vocabulary-delivery-modes). See [Ontology header](output.md#ontology-header).

The [optional caller-supplied version IRI](output.md#optional-ontology-version-iri) supplies an `owl:versionIRI` object on that same ontology resource. It changes neither ontology IRI derivation nor generated entity IRIs.

## Strategy and renaming

The default `name` strategy favors readable identifiers. **Renaming a source element may change its IRI** (E06 / DK-IRI-02). In particular, name-based enumeration-value identity also depends on its enumeration class's resolved local name. Adding a usable translation that sorts earlier can change the selected name even if an existing translation stays unchanged.

The `id` strategy favors source-identity stability. A named resource still uses its designated source ID, not its name; changing a label does not itself select a different ID-based local name. Stability depends on retaining that designated ID and base. It is not a promise that copied/re-exported models retain the same source IDs.

| Generated resource | Designated ID for `id` construction |
| --- | --- |
| Class or classifier-owned attribute | Its own source element ID |
| Enumeration-value individual | The literal element's own ID, without an enumeration-ID prefix |
| Primary relation property | Target association-end ID |
| Generated named inverse | Source association-end ID |

The enclosing association's ID is not the IRI basis for either direction, including self-relations. Disabling inverse generation leaves the primary property's target-end basis unchanged; the source-end ID then produces no separate inverse property. Association IDs can still be used internally or in diagnostics.

Changing inverse mode must not change source-backed IRIs. Generated inverse candidates are resolved only after all source-backed claims/final IRIs, preserving source-backed precedence. [Inverse naming](../mapping/inverses.md#inverse-naming) owns the inverse-specific algorithms and their collision order.

## Names, escaping, and collisions

### Source names

For a supported localized field, first [select its original text](#multilingual-naming). Name normalization then performs Unicode normalization, trimming, diacritic removal, replacement of whitespace/punctuation with `_`, collapse of repeated underscores, removal of leading/trailing underscores, restriction to ASCII letters/digits/underscores, and protection of a leading digit using `_`. Canonical decomposition-based Unicode normalization is recommended (DK-IRI-03).

This is lexical processing, not terminology repair. Do not translate, singularize/pluralize, expand abbreviations, correct spelling, substitute synonyms, fuzzy-match, or infer semantic equivalence. Retained source labels preserve their original wording rather than this IRI form.

### Unnamed or unusably named resources

Established naming rules and type-specific fallbacks take priority. In name mode, an unnamed or unusably named class uses `unnamedClass_<escaped-source-id>`, without its stereotype in that synthetic name or an invented label. Transformation continues with a nonfatal warning identifying available element type, ID, stereotype, and generated IRI. In ID mode an unnamed class uses its source ID while retaining the type-specific unnamed-source warning.

For an otherwise transformable source-backed resource still lacking a usable name-based candidate after applicable fallbacks, reuse its existing ID-strategy candidate **if its designated ID meets the [source-ID requirements](input.md#structural-requirements)**. This resource-specific fallback retains ID escaping, digit protection, collision handling, and source-backed precedence; it does not switch the configured strategy.

Enumeration literals use this generic fallback with their own IDs. They do not gain an `unnamedLiteral_` prefix. Keep any source-authored label even if it cannot supply an ASCII naming candidate; do not invent a label for an unnamed value. A fallback-preserved literal still counts as successfully transformed for [enumeration closure and inequality](../mapping/classes.md#enumerations-and-closure).

| Generic-policy condition | Diagnostic |
| --- | --- |
| `name` needs generic source-ID fallback | Nonfatal WARNING identifying the affected element and generated IRI |
| `id`, with name absent, null, empty, or whitespace-only | Nonfatal INFO identifying the element and missing-name condition |
| Ordinary designated-ID use under `id` | None solely for using that ID |

These generic diagnostics remain nonfatal under every input policy. Type-specific diagnostics, including the unnamed-class warning above, retain priority and are not replaced by the generic INFO rule. The generic ID-mode INFO condition concerns missing descriptive text; a nonempty source label that cannot normalize into an ASCII candidate is not thereby an absent name. This fallback defines no treatment for cases where its prerequisites fail and no other accepted rule resolves them.

### Technical source-ID escaping

IDs use byte escaping, not semantic name normalization. Preserve ASCII letters, digits, and case. Encode every other UTF-8 byte as `_xHH`, using uppercase hexadecimal; `_` itself becomes `_x5F`. Do not trim, transliterate, case-fold, or otherwise rewrite source IDs. The escaping must be injective with respect to source-ID bytes and should be reversible.

| Source ID | Escaped bytes | When used as the entire local name |
| --- | --- | --- |
| `A_B` | `A_x5FB` | `A_x5FB` |
| `9A` | `9A` | `id_9A` |
| `é` | `_xC3_xA9` | `_xC3_xA9` |

The `id_` protection applies only when an escaped ID is the entire local name and starts with a digit. Do not add it when that ID follows an already-safe synthetic prefix, such as `unnamedClass_`.

### Qualification and collision groups

Independently modeled properties remain distinct even when names coincide. A unique normalized source-backed property candidate may be used directly. Colliding ordinary source-backed properties are first qualified as `<propertyName>_<ownerOrSourceName>` (DK-PROP-01–02).

If the required owner/source qualifier has no usable name, use its class fallback candidate `unnamedClass_<escaped-source-id>`, based on that **owner/source classifier's own ID**. Reuse the candidate and technical escaping before classifier collision suffixes. Thus a colliding `name` property owned by an unnamed classifier with ID `C17` has qualified candidate `name_unnamedClass_C17`. Qualification itself adds no diagnostic; existing missing-name/fallback/input diagnostics remain.

After applicable fallbacks and qualification, check the current local-name candidates for collisions (DK-IRI-07). In each round, every member of a collision group of size `N` receives `_1` through `_N` appended to the group's current shared candidate; no member keeps that candidate unchanged. Candidates outside the round's collision groups remain unchanged in that round. If suffixing introduces further collisions, regroup the resulting candidates and repeat until all are distinct (C3, Alternative A). A previously unique candidate that now collides receives the same treatment as every other member of its new group.

Allocation must be deterministic and stable for unchanged supported input, using stable source information, preferably IDs or deterministic source order. The contract does not select which member receives a particular suffix independently of those rules.

For example, the following **specification illustration** assumes the existing deterministic order assigns suffixes as shown; it introduces no additional ordering rule.

| Initial candidate | First round | Second round |
| --- | --- | --- |
| `Person` | `Person_1` | `Person_1_1` |
| `Person` | `Person_2` | `Person_2` |
| `Person_1` | `Person_1` | `Person_1_2` |

The first round leaves the initially unique `Person_1` candidate unchanged, but the second round must suffix both current `Person_1` candidates. `Person_2` remains unchanged in the second round. The ordinary collision procedure does not merge the three source elements or trigger the fatal escaped-ID collision contract merely because further grouping is required.

Generated inverses follow the more specific [inverse numeric-allocation rules](../mapping/inverses.md#numeric-allocation): source-backed names remain fixed, reserved numeric slots are skipped, and reservations are shared across inverse groups. Unlike repeated source-backed grouping, generated-inverse allocation retains the original qualified candidate and may skip occupied slots; ordinary source-backed collision groups retain contiguous `_1` through `_N` numbering in every round. Keep original numeric text in the inverse's qualified candidate.

Do not merge properties, change an object/datatype property kind, replace them through inclusion axioms, or repair a merge by introducing union domains/ranges. In `name` mode, ordinary collision handling also applies when a source-ID fallback and a name-derived candidate yield the same local name.

For a usable name-based enumeration value, construct `<ResolvedEnumerationLocalName>_<NormalizedValueName>`. The enumeration prefix is its class's **already resolved** local name after naming/collisions. A value's normalized name follows the same lexical selector and normalization; distinct literals remain distinct even when their names coincide (DK-IRI-08).

### Collisions between distinct escaped source IDs

DK-IRI-05 requires distinct valid source IDs to produce distinct local names under the same ID-based construction. If allocation detects two such IDs yielding the same local name, the injectivity requirement has been violated. Under DK-IRI-07, DirectKG must abort under every input policy, including `best-effort`. It must neither merge the resources nor add a suffix to resolve the collision. The aborted conversion provides diagnostics and suppresses partial output. This exceptional condition is not an ordinary secondary name collision; a collision between a source-ID fallback and a name-derived candidate in name mode still follows ordinary collision grouping. [Internal-failure handling](diagnostics.md#unexpected-internal-failures-during-transformation)

Separate declarations with the same ID follow the fatal duplicate-ID rule whenever they fall within its defined scope. [Structural requirements](input.md#structural-requirements)

## Source identifiers

Name mode normally adds one untagged `dcterms:identifier` string to each eligible generated resource. Preserve the designated ID's original lexical content, without IRI escaping, normalization, or language tagging; ordinary RDF serialization escaping is allowed.

| Eligible generated resource | Identifier annotation value |
| --- | --- |
| Local class/custom datatype resource | Its source classifier ID |
| Enumeration-value individual | Its source literal ID |
| Attribute property | Its source attribute ID |
| Primary relation property | Target association-end ID |
| Named inverse property | Source association-end ID |

The source-ID fallback in name mode retains this default annotation. `--omit-identifiers` suppresses only these RD-28 annotations; it does not alter identity, strategy, internal IDs, diagnostics, or identifier annotations established independently. Under `id`, no RD-28 annotation is emitted solely for traceability and the flag is a valid no-op.

Do not additionally attach the association's ID to generated relation properties, add a project-ID annotation through the project-name mapping, or create a resource solely to hold an ID. Anonymous restrictions, omitted packages/diagrams, deliberately discarded instantiation information, and other out-of-scope resources do not acquire RD-28 annotations. Neither source-language propagation nor its explicit override applies to these strings (DK-IRI-09).

## Multilingual naming

Lexical selection and literal language tagging are separate. For a supported `languageString`, consider **only valid entries** under `DK-LBL-02` (JSON string values whose key is `""` or satisfies `^[a-zA-Z]+(?:-[a-zA-Z0-9]+)*$` without trailing newline characters) that yield a nonempty candidate under name normalization **before collision handling**, then choose the first under this ordering:

1. Compare language keys lexicographically after changing ASCII uppercase letters to lowercase. The empty key sorts first.
2. For equally comparing language keys, compare the original text values lexicographically by Unicode code points.
3. Identical text needs no further tie-break.

Invalid `languageString` entries must not participate in or pollute `DK-IRI-10` selection and are not masked by `--language` (or `--iri-strategy id`). Under `best-effort`, invalid entries are omitted with **ERROR** retained while valid localized siblings remain eligible; if zero valid usable entries remain (including after whole-field omission of a wrong `name` type), apply the affected resource's accepted unnamed/fallback rules (`DK-IRI-04`, `DK-REL-02–05`, `DK-INV-05–06/08`). A nonempty key passing the simplified lexical rule remains eligible even if it violates the provider's BCP 47 grammatical well-formedness precondition (C1); no extra naming filter or key reordering is introduced. See [Language resolution](text.md#language-resolution) and [Malformed textual and language-tag carriers](diagnostics.md#malformed-textual-and-language-tag-carriers) for the policy and implementation evidence.

Use the selected **original text** as input to applicable naming rules. Existing field precedence, normalization, synthesis, and collisions still apply. If no candidate is usable, apply the affected resource's accepted fallback/diagnostic rules; the selector adds no new fallback for unspecified cases.

This **JSON field-fragment illustration** is not a complete VP-plugin input and has not been executed through DirectKG:

```json
{
  "name": {
    "nl": "Persoon",
    "en": "Person"
  }
}
```

The naming input is `Person`, regardless of JSON key order. Both applicable labels remain preserved with their [language treatment](text.md#language-resolution). A usable value under the empty language key would sort first; for tagging, that key supplies no local language.

!!! note "Language overrides do not select naming text"

    Neither the user language override nor `Project.languages` selects or reorders candidates. Primitive recognition uses the same selected original text and [bounded registry lookup](../mapping/attributes-and-datatypes.md#primitive-registry) under both IRI strategies. Generated primary-relation fallback labels also use the applicable lexical candidate under either strategy, before IRI-specific artifacts; ID-based IRI construction itself remains unchanged.

Multiple localized values alone produce no additional diagnostic or new control. For inverse eligibility, a role is present when **any** value contains a non-whitespace character; successful ASCII normalization is not required merely to count it as present. Inverse eligibility and inverse-specific naming retain their own rules.

For generated inverses, a present role without a usable naming candidate uses the [primary-based fallback](../mapping/inverses.md#role-and-structural-fallback). An unusable inverse-domain name uses that classifier's `unnamedClass_<escaped-domain-class-id>` candidate before classifier collision suffixes. These are the accepted inverse-specific fallbacks; the lexical selector does not create others.

Deterministic identity does not guarantee byte-identical Turtle. See [Graph and text stability](output.md#graph-and-text-stability) for serialization, RDF-list order, and provenance boundaries.

---

Governing rules: DK-IRI-01–10; DK-PROP-01–02; DK-INV-05–08, 10; DK-CONF-01–03; DK-DIAG-01, 04–05; DK-GEN-04; DK-LBL-02; baseline consolidated: **2026-11-29**; repository commit: `f656d4ea89cc621a439849d2d4b7fcee726df589`; source: [`documentation/specification/transformation-specification.md`](https://github.com/pedropaulofb/ontouml-directkg/blob/f656d4ea89cc621a439849d2d4b7fcee726df589/documentation/specification/transformation-specification.md).

Accepted update: **RD-02 — Malformed textual and language-tag carriers (`name`, `description`, `languageString`, and `Project.languages`; Alternatives 1A + 2A)** (project-owner formalization included in the cited consolidation).

Accepted clarification: **RD-02 — Minimal opaque source identifiers, Alternative A** (project-owner formalization included in the cited consolidation).

Accepted update: **RD-05 — Optional caller-supplied ontology version IRI** (project-owner formalization, Option B, included in the cited consolidation).
