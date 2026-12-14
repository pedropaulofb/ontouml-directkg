# Person Birth — Health-RI Ontology extract

This result package documents the OntoUML DirectKG (`ontouml-directkg` `0.0.0.dev1`) baseline execution on **Health-RI Semantic Interoperability Initiative's Person Birth**, a domain OntoUML model covering human birth events, birth multiplicity, birth places, derived temporal attributes, and genetic and gestational parentage. It retains the unmodified source JSON export and all delivered artifacts.

These captures were produced by `ontouml-directkg 0.0.0.dev1` at [`938e014b35ed6775ace08ecbcace0968e758ea60`](https://github.com/pedropaulofb/ontouml-directkg/commit/938e014b35ed6775ace08ecbcace0968e758ea60). See the [refresh verification record](../../documentation/verification/pre-release-example-refresh/README.md) for SHA-256 digests and the [historical result package](https://github.com/pedropaulofb/ontouml-directkg/tree/f29af98b8c9049061b1c2a6ef35ffe0488625034/examples/barcelos2026person-birth) for the original captures.

## Source model, attribution, and licensing

- **Source catalog entry:** [OntoUML/UFO Catalog — `barcelos2026person-birth`](https://github.com/OntoUML/ontouml-models/tree/master/models/barcelos2026person-birth)
- **Parent ontology and initiative:** [Health-RI Semantic Interoperability Initiative](https://w3id.org/health-ri/semantic-interoperability) — Health-RI Ontology (HRIO v2.0.0; archive [DOI: 10.5281/zenodo.20219613](https://doi.org/10.5281/zenodo.20219613))
- **Contributors:** Health-RI Semantic Interoperability Initiative and catalog-listed contributors: Pedro Paulo F. Barcelos, Niek van Ulzen, Reinier Groeneveld, Ana Konrad, Qasim Khalid, Shuxin Zhang, Annemarie Trompert, and Janet Vos
- **Bibliographic reference:** Barcelos, P. P. F., van Ulzen, N., Groeneveld, R., Konrad, A., Khalid, Q., Zhang, S., Trompert, A., & Vos, J. (2026). *Enabling Semantic Traceability in Health Data: The Health-RI Semantic Interoperability Initiative*. In *Proceedings of the 17th International Conference on Semantic Web Applications and Tools for Health Care and Life Sciences (SWAT4HCLS 2026)*.
- **License:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) (applicable to both the parent Health-RI Ontology release and this OntoUML/UFO Catalog extract). When reusing the input or transformed artifacts, preserve credit to the Health-RI Semantic Interoperability Initiative and listed contributors, include the license link, link to the parent and OntoUML/UFO Catalog extract, and indicate changes.
- **Extraction history and change indication:** This OntoUML/UFO Catalog entry is an independently published, author-contributed extract of the Person Birth package from the larger Health-RI Ontology (HRIO v2.0.0), together with supporting elements retained for structural coherence within its declared scope. Its non-package declarations match the parent HRIO v2.0.0 release. No conceptual or technical modifications were applied to [`input/ontology.json`](input/ontology.json) for this evaluation; the transformed artifacts in `baseline/` reflect the OntoUML DirectKG transformation of that unmodified export. The historical OntoUML Visual Paradigm plugin (`ontouml-vp-plugin`) version used to produce the export is unverified.

### Source model overview

The source project (`Health-RI Ontology`) contains 20 classes (including 2 registered primitive datatypes `int` and `string`, custom datatypes, and the 12-literal `Month` enumeration), 12 relations, 59 properties, 9 generalizations, 3 generalization sets, 12 enumeration literals, 5 packages, and 6 diagrams.

## Execution and observed outcome

Person Birth is evaluated under the baseline configuration using `--base-iri https://example.org/directkg/examples/barcelos2026person-birth#`, `--provenance sidecar`, explicit `--output`, explicit `--diagnostics-file`, and established defaults for all other controls. No supplementary execution is required.

| Execution | Additional CLI options | Exit code | Outcome | Delivered artifacts | Diagnostics (`ERROR` / `WARNING` / `INFO`) |
| --- | --- | ---: | --- | --- | --- |
| **Baseline** | None (defaults) | `0` | `completed` | [Ontology (1,005 triples)](baseline/ontology.ttl), [Provenance sidecar](baseline/ontology.provenance.ttl), [Diagnostics](baseline/ontology-diagnostics.json) | 0 / 10 / 44 |

## Reproducible CLI invocation

Run from the repository root with an installed `ontouml-directkg` executable (`0.0.0.dev1`), or replace `ontouml-directkg` with `PYTHONPATH=src python -m ontouml_directkg`. Choose output paths that do not overwrite `input/ontology.json`.

```bash
ontouml-directkg examples/barcelos2026person-birth/input/ontology.json \
  --base-iri https://example.org/directkg/examples/barcelos2026person-birth# \
  --provenance sidecar \
  --output /tmp/person-birth-baseline/ontology.ttl \
  --diagnostics-file /tmp/person-birth-baseline/ontology-diagnostics.json
```

## Representative mappings and observed behavior

DirectKG completes cleanly with exit code `0` and delivers a 1,005-triple ontology containing 18 `owl:Class` declarations (with `int` and `string` mapped directly to XSD datatypes), 33 `owl:ObjectProperty` declarations, 26 `owl:DatatypeProperty` declarations, 12 `owl:NamedIndividual` enumeration values, and 12 named `owl:inverseOf` properties:

- **Typed attributes across all four range categories:**
  - *Primitive datatypes:* Attributes typed by `string` and `int` become `owl:DatatypeProperty` declarations with `xsd:string` and `xsd:int` ranges (for example, `:birth_city_or_location` with domain `:Person` and range `xsd:string`, and `:birth_position` with domain `:Multiple_Birth_Component` and range `xsd:int`).
  - *Custom datatypes, enumerations, and ordinary classes:* Attributes typed by non-primitive datatypes, enumerations, or domain classes map to `owl:ObjectProperty` declarations pointing to the corresponding generated `owl:Class`.
  - *Attribute cardinalities and distinct property identity:* Exact (`1`) and bounded (`0..1`) data-valued attributes use `owl:cardinality` and `owl:maxCardinality`. Class-valued attributes use the corresponding qualified predicates with `owl:onClass`. Each restriction is on the owning class, and same-named attributes on different owners receive distinct owner-qualified IRIs.
- **Enumerations with individuals, inequality, and closure:** The `Month` enumeration (`X4jkZFmGAqAEHA_Z`) generates `owl:Class :Month`, 12 typed `owl:NamedIndividual` resources (`:Month_January` through `:Month_December`, labeled `"January"` through `"December"`) with distinct enumeration-qualified value identities, an `owl:AllDifferent` axiom over all 12 literals, and an `owl:oneOf` closure list.
- **Complete singleton relation generalization set:** Generalization set `rO1FeTmGAqAEHBVa` (one relation generalization between `:is_born_in_Birth` and `:is_born_in_Person`) emits both the forward and reverse `rdfs:subPropertyOf` assertions and logs `INFO:SINGLETON_COMPLETENESS`, reflecting extensional equivalence while keeping identifiers distinct.
- **Named inverses, collisions, and specialization:** Under default `--inverse-properties all`, role-named source ends preserve their source label, unnamed source ends receive structural fallback IRIs without fabricated labels, colliding inverse candidates are disambiguated without renaming source-backed IRIs, and explicit relation generalizations materialize `rdfs:subPropertyOf` between the corresponding named inverse properties.
- **Participational and other relation stereotypes:** The `participational` relation (`3gxxWTmAUygefizt`) emits `owl:AsymmetricProperty` alongside its residual-semantics warning; `creation`, `participation`, `mediation`, and `characterization` relations map to ordinary properties with `WARNING:UNMAPPED_RELATION_STEREOTYPE` (10 warnings total).
- **Comments and intentional omissions:** The 18 source descriptions use `dcterms:description`, declared locally alongside `dcterms:identifier`. Read-only flags, composite aggregation, `isAbstract` (30 `INFO:ABSTRACTNESS_ANNOTATION`), and `isDerived` (13 `INFO:DERIVED_STATUS_ANNOTATION`) remain `rdfs:comment` annotations. Packages, diagrams, `restrictedTo`, and custom `propertyAssignments` are omitted without error.

The ontology contains 31 qualified object restrictions, including seven for class-valued attributes, and 26 datatype restrictions. The separate 45-triple provenance graph includes 17 entity declarations.

## Diagnostics and limitations

- **Zero errors, 10 warnings, 44 info diagnostics:** All 10 warnings are `WARNING:UNMAPPED_RELATION_STEREOTYPE` for partially translated OntoUML relation stereotypes. All 44 `INFO` entries record comment-only preservation of `isAbstract` (30), `isDerived` (13), and singleton relation completeness (1).
- **No general guarantees:** This evaluation verifies `ontouml-directkg` `0.0.0.dev1` on the Person Birth extract only. Domains, ranges, and cardinality restrictions express open-world inferential axioms rather than closed-world validation rules, and this result does not assert OWL 2 DL profile conformance or general compatibility with other OntoUML/UFO Catalog models.
