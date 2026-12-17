# Sex and Gender — Health-RI Ontology extract

This result package documents the published OntoUML DirectKG `1.0.0` package executions on **Health-RI Semantic Interoperability Initiative's Sex and Gender Model**, a domain OntoUML model covering sex axes and outcomes, gender contexts, outcomes, and modalities, and the shared sex-gender outcome layer. It retains the unmodified source JSON export, two actual CLI executions (one baseline and one targeted supplementary run), and all delivered artifacts.

## Source model, attribution, and licensing

- **Source catalog entry:** [OntoUML/UFO Catalog — `barcelos2026sex-and-gender`](https://github.com/OntoUML/ontouml-models/tree/master/models/barcelos2026sex-and-gender)
- **Parent ontology and initiative:** [Health-RI Semantic Interoperability Initiative](https://w3id.org/health-ri/semantic-interoperability) — Health-RI Ontology (HRIO v2.1.0; archive [DOI: 10.5281/zenodo.20219613](https://doi.org/10.5281/zenodo.20219613))
- **Contributors:** Health-RI Semantic Interoperability Initiative and catalog-listed contributors: Pedro Paulo F. Barcelos, Niek van Ulzen, Reinier Groeneveld, Ana Konrad, Qasim Khalid, Shuxin Zhang, Annemarie Trompert, and Janet Vos
- **Bibliographic reference:** Barcelos, P. P. F., van Ulzen, N., Groeneveld, R., Konrad, A., Khalid, Q., Zhang, S., Trompert, A., & Vos, J. (2026). *Enabling Semantic Traceability in Health Data: The Health-RI Semantic Interoperability Initiative*. In *Proceedings of the 17th International Conference on Semantic Web Applications and Tools for Health Care and Life Sciences (SWAT4HCLS 2026)*.
- **License:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) (applicable to both the parent Health-RI Ontology release and this OntoUML/UFO Catalog extract). When reusing the input or transformed artifacts, preserve credit to the Health-RI Semantic Interoperability Initiative and listed contributors, include the license link, link to the parent and OntoUML/UFO Catalog extract, and indicate changes.
- **Extraction history, pre-existing adaptations, and change indication:** This OntoUML/UFO Catalog entry is an independently published, author-contributed extract of the Sex and Gender package from the larger Health-RI Ontology (HRIO v2.1.0), together with supporting elements retained for structural coherence within its declared scope. Relative to parent HRIO v2.1.0, the published OntoUML/UFO Catalog extract retains all declarations of the named Sex and Gender package with pre-existing adaptations consisting of generalization list-order differences, description and synonym updates on two classes inside the package, and scoped supporting-element adjustments outside the package (three cleared attribute type references, reduced membership of the living-status generalization set, and a trimmed `Person` property list). No conceptual or technical modifications were applied to [`input/ontology.json`](input/ontology.json) for this evaluation; the transformed artifacts in `baseline/` and `no-dkgm-no-stereotype-naming/` reflect the OntoUML DirectKG transformations of that unmodified export. The historical OntoUML Visual Paradigm plugin (`ontouml-vp-plugin`) version used to produce the export is unverified.

### Source model overview

The source project (`Health-RI Ontology`) contains 151 classes (including 2 registered primitive datatypes `int` and `string`), 85 relations, 178 properties, 293 generalizations, 81 generalization sets, 14 packages, and 45 diagrams. It exercises higher-order powertype classification, singleton class completeness, untyped attributes, `componentOf` mereological bridges, and multi-member relation generalization sets.

## Executions and observed outcomes

Both runs use `--base-iri https://example.org/directkg/examples/barcelos2026sex-and-gender#`, `--provenance sidecar`, explicit `--output`, and explicit `--diagnostics-file`, with established defaults for all other controls unless noted.

| Execution | Additional CLI options | Exit code | Outcome | Delivered artifacts | Diagnostics (`ERROR` / `WARNING` / `INFO`) |
| --- | --- | ---: | --- | --- | --- |
| **Baseline** | None (defaults) | `0` | `completed` | [Ontology (4,497 triples)](baseline/ontology.ttl), [Provenance sidecar](baseline/ontology.provenance.ttl), [Diagnostics](baseline/ontology-diagnostics.json) | 0 / 136 / 243 |
| **No DKGM import and no stereotype relation naming** | `--dkgm-vocabulary none --no-stereotype-relation-naming` | `0` | `completed` | [Ontology (4,497 triples)](no-dkgm-no-stereotype-naming/ontology.ttl), [Provenance sidecar](no-dkgm-no-stereotype-naming/ontology.provenance.ttl), [Diagnostics](no-dkgm-no-stereotype-naming/ontology-diagnostics.json) | 0 / 148 / 243 |

## Reproducible CLI invocations

Run the commands from the repository root with the published package installed. Choose output paths that do not overwrite `input/ontology.json`. [Execution instructions](../README.md#reproducing-the-executions)

### Baseline (completed)

```bash
ontouml-directkg examples/barcelos2026sex-and-gender/input/ontology.json \
  --base-iri https://example.org/directkg/examples/barcelos2026sex-and-gender# \
  --provenance sidecar \
  --output /tmp/sex-and-gender-baseline/ontology.ttl \
  --diagnostics-file /tmp/sex-and-gender-baseline/ontology-diagnostics.json
```

### Without DKGM import and without stereotype-derived relation naming (completed)

```bash
ontouml-directkg examples/barcelos2026sex-and-gender/input/ontology.json \
  --base-iri https://example.org/directkg/examples/barcelos2026sex-and-gender# \
  --provenance sidecar \
  --dkgm-vocabulary none \
  --no-stereotype-relation-naming \
  --output /tmp/sex-and-gender-no-dkgm/ontology.ttl \
  --diagnostics-file /tmp/sex-and-gender-no-dkgm/ontology-diagnostics.json
```

## Representative mappings and observed behavior

Both executions completed (exit code `0`) and delivered 4,497-triple ontologies with 149 `owl:Class` declarations, 8 `owl:DatatypeProperty` declarations, 47 punned `owl:NamedIndividual` classes, and 78 named `owl:inverseOf` properties, while contrasting vocabulary delivery and relation naming:

- **Higher-order powertypes and OWL 2 punning:** Higher-order powertype categorizers (such as generalization set `5MyklDmGAqAEHCMh` with categorizer `4BKMwjmGAqAEHDiM`) classify both the common general class and modeled specializations beyond the listed set members via `rdf:type`. All 47 `owl:NamedIndividual` resources in the ontology are punned `owl:Class` resources whose class and individual facets remain logically separate under OWL 2 punning.
- **Explicit instantiation declarations:** DirectKG omits all seven `instantiation` associations from the RDF and reports one `WARNING:DISCARDED_INSTANTIATION_INFORMATION` per declaration. The Sex Axis categorizer supplies `:Sex rdf:type :Sex_Axis`.
- **Complete singleton class generalization sets:** Complete singleton class sets (such as `8MzSJDmAUygefiCM` on `:Sex_at_birth_assigned_Person` and `:Sex_at_birth_Determinate_sex_Person`) emit both forward and reverse `rdfs:subClassOf` axioms alongside `INFO:SINGLETON_COMPLETENESS` (2 info diagnostics).
- **Untyped attributes:** Attributes with explicit `propertyType: null` (resulting from the pre-existing supporting-element adjustments noted above) map to `owl:DatatypeProperty` declarations with owning-class `rdfs:domain`, no guessed `rdfs:range`, and unqualified cardinality restrictions without `owl:onDataRange` or `owl:onClass`.
- **DirectKG Mereology Vocabulary (`--dkgm-vocabulary` comparison):**
  - *Baseline (`import`):* The ontology header emits `owl:imports <https://w3id.org/directkg/vocab/dkgm>` and bridges `componentOf` relations to `dkgm:componentOf` with `owl:AsymmetricProperty` (156 `owl:ObjectProperty` declarations).
  - *Supplementary (`none`):* `owl:imports` is omitted and DirectKG emits a local `dkgm:componentOf a owl:ObjectProperty` declaration (157 `owl:ObjectProperty` declarations) while retaining the source-specific `rdfs:subPropertyOf dkgm:componentOf` bridge. Because `componentOf` does not depend on the generic mereology chains in the DKGM Vocabulary, no missing-chain warning is required.
- **Stereotype-derived relation naming (`--no-stereotype-relation-naming` comparison):**
  - *Baseline:* Unnamed stereotyped relations receive stereotype-derived IRIs (for example, `componentOf` relation `j7vxuemGAqAEHBpO` maps to `:componentOf_Person`), while unnamed relations without a target role or stereotype name fall back to endpoint synthesis with `WARNING:RELATION_NAMING` (45 warnings).
  - *Supplementary (`--no-stereotype-relation-naming`):* Disabling stereotype-derived naming shifts those relations to endpoint-synthesized IRIs (for example, `j7vxuemGAqAEHBpO` shifts from `:componentOf_Person` to `:person_visual_Sex_Characteristic`) and raises `WARNING:RELATION_NAMING` from 45 to 57 (+12 warnings).

Each captured ontology contains 149 qualified object restrictions, four qualified data restrictions (on primitive-valued `xsd:string` or `xsd:int` attributes, each using `owl:qualifiedCardinality` with `owl:onDataRange` matching its global `rdfs:range`), three unqualified data restrictions (on untyped `propertyType: null` attributes, retaining `owl:cardinality` with no range or qualifier), and 149 source descriptions under the locally declared `dcterms:description`. The two 45-triple sidecars each contain 17 execution-provenance declarations. The OWL 2 DL profile check reported zero findings for the baseline with its import resolved to [DKGM Vocabulary 0.1.5](https://w3id.org/directkg/vocab/dkgm/0.1.5), and for the supplementary graph, which omits the import. These checks cover OWL 2 DL syntax and global restrictions for the tested graphs.

## Diagnostics and limitations

- **Baseline diagnostics (0 errors, 136 warnings, 243 info):** Warnings comprise `UNMAPPED_RELATION_STEREOTYPE` (67), `RELATION_NAMING` (45), `RELATION_SET_COMPLETENESS` (17 — multi-member relation coverage is an accepted mapping limitation), and `DISCARDED_INSTANTIATION_INFORMATION` (7). Info entries comprise `ABSTRACTNESS_ANNOTATION` (227), `DERIVED_STATUS_ANNOTATION` (14), and `SINGLETON_COMPLETENESS` (2).
- **Supplementary diagnostics (0 errors, 148 warnings, 243 info):** Identical except for +12 `WARNING:RELATION_NAMING` entries caused by disabling stereotype-derived relation naming.
- **No general guarantees:** The findings apply to the supplied Sex and Gender extract and documented configurations. Under OWL 2 punning, axioms on a class facet do not automatically entail facts on its individual facet. These outputs do not assert OWL 2 DL profile conformance, OntoUML semantic validation, or general compatibility with other OntoUML/UFO Catalog models.
