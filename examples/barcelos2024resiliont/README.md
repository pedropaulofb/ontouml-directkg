# ResiliOnt — Resilience Core Ontology

This result package documents OntoUML DirectKG (`ontouml-directkg` `0.0.0.dev1`) executions on **ResiliOnt (Resilience Core Ontology)**, a core OntoUML model of resilience and risk. It retains the unmodified source JSON export, three actual CLI executions (one baseline and two targeted supplementary runs), and all delivered artifacts.

These captures were produced by `ontouml-directkg 0.0.0.dev1` at [`938e014b35ed6775ace08ecbcace0968e758ea60`](https://github.com/pedropaulofb/ontouml-directkg/commit/938e014b35ed6775ace08ecbcace0968e758ea60). See the [refresh verification record](../../documentation/verification/pre-release-example-refresh/README.md) for SHA-256 digests and the [historical result package](https://github.com/pedropaulofb/ontouml-directkg/tree/f29af98b8c9049061b1c2a6ef35ffe0488625034/examples/barcelos2024resiliont) for the original captures.

## Source model, attribution, and licensing

- **Source catalog entry:** [OntoUML/UFO Catalog — `barcelos2024resiliont`](https://github.com/OntoUML/ontouml-models/tree/master/models/barcelos2024resiliont)
- **Upstream repository:** [ResiliOnt on GitHub](https://w3id.org/resiliont/git) (OntoUML v0.7.0 archive)
- **Authors:** Pedro Paulo F. Barcelos, Rodrigo F. Calhau, Ítalo Oliveira, Tiago Prince Sales, Frederik Gailly, Geert Poels, and Giancarlo Guizzardi
- **Bibliographic reference:** Barcelos, P. P. F., Calhau, R. F., Oliveira, Í., Sales, T. P., Gailly, F., Poels, G., & Guizzardi, G. (2024). *Ontological Foundations of Resilience*. In *Proceedings of the 43rd International Conference on Conceptual Modeling (ER 2024)*.
- **Related source credits:** As documented in the upstream ResiliOnt repository, ResiliOnt builds on concepts from the [Common Ontology of Value and Risk (COVER)](https://github.com/unibz-core/value-and-risk-ontology) (Sales et al., 2018) and the Capabilities Ontology (Calhau et al., 2023).
- **License:** [Apache License 2.0](LICENSE) (full license text included alongside this package). Preserve attribution, license notices, and source credits when reusing the input or transformed artifacts.
- **Adaptations:** None. [`input/ontology.json`](input/ontology.json) is the unmodified OntoUML/UFO Catalog JSON export. The historical OntoUML Visual Paradigm plugin (`ontouml-vp-plugin`) version used to produce the export is unverified.

### Source model overview

The source project (`Resilience Core Ontology`) contains 56 classes, 80 relations, 160 association-end properties, 81 generalizations, 18 generalization sets, 10 packages, and 32 diagrams. Two naturally occurring input characteristics make ResiliOnt informative for testing DirectKG's error-recovery and stereotype policies:

1. One generalization set (`8hEeYPGGAqAECCpY`) has an explicit `null` `generalizations` list, which is structurally unusable under the default tolerant input policy.
2. Ten relations carry the custom stereotype `formal`, which DirectKG accepts with a warning under the default `allow-custom` stereotype policy and rejects under `allow-missing`.

## Executions and observed outcomes

All runs use `--base-iri https://example.org/directkg/examples/barcelos2024resiliont#`, `--provenance sidecar`, explicit `--output`, and explicit `--diagnostics-file`, with established defaults for all other controls unless noted.

| Execution | Additional CLI options | Exit code | Outcome | Delivered artifacts | Diagnostics (`ERROR` / `WARNING` / `INFO`) |
| --- | --- | ---: | --- | --- | --- |
| **Baseline** | None (defaults) | `3` | `aborted` | [Diagnostics](baseline/ontology-diagnostics.json) only (no ontology or provenance sidecar delivered) | 1 / 16 / 56 |
| **Best-effort with named inverses** | `--input-policy best-effort --inverse-properties named` | `1` | `completed-with-errors` | [Ontology (2,181 triples)](best-effort-named-inverses/ontology.ttl), [Provenance sidecar](best-effort-named-inverses/ontology.provenance.ttl), [Diagnostics](best-effort-named-inverses/ontology-diagnostics.json) | 1 / 73 / 156 |
| **Allow-missing stereotypes** | `--stereotype-policy allow-missing` | `3` | `aborted` | [Diagnostics](allow-missing-stereotypes/ontology-diagnostics.json) only (no ontology or provenance sidecar delivered) | 1 / 0 / 0 |

## Reproducible CLI invocations

Run from the repository root with an installed `ontouml-directkg` executable (`0.0.0.dev1`), or replace `ontouml-directkg` with `PYTHONPATH=src python -m ontouml_directkg`. Choose output paths that do not overwrite `input/ontology.json`.

### Baseline (aborted)

```bash
ontouml-directkg examples/barcelos2024resiliont/input/ontology.json \
  --base-iri https://example.org/directkg/examples/barcelos2024resiliont# \
  --provenance sidecar \
  --output /tmp/resiliont-baseline/ontology.ttl \
  --diagnostics-file /tmp/resiliont-baseline/ontology-diagnostics.json
```

### Best-effort with named inverses (completed with errors)

```bash
ontouml-directkg examples/barcelos2024resiliont/input/ontology.json \
  --base-iri https://example.org/directkg/examples/barcelos2024resiliont# \
  --provenance sidecar \
  --input-policy best-effort \
  --inverse-properties named \
  --output /tmp/resiliont-best-effort/ontology.ttl \
  --diagnostics-file /tmp/resiliont-best-effort/ontology-diagnostics.json
```

### Allow-missing stereotypes (aborted)

```bash
ontouml-directkg examples/barcelos2024resiliont/input/ontology.json \
  --base-iri https://example.org/directkg/examples/barcelos2024resiliont# \
  --provenance sidecar \
  --stereotype-policy allow-missing \
  --output /tmp/resiliont-allow-missing/ontology.ttl \
  --diagnostics-file /tmp/resiliont-allow-missing/ontology-diagnostics.json
```

## Representative mappings and observed behavior

In the recovered `best-effort-named-inverses` execution, DirectKG delivers a 2,181-triple domain ontology with 56 `owl:Class` declarations, 76 `owl:ObjectProperty` declarations, 0 named inverse properties, and 34 anonymous inverse expressions:

- **Tolerant baseline abort versus best-effort recovery:** In the baseline run, `UNUSABLE_GENERALIZATION_SET_MEMBERSHIP` on generalization set `8hEeYPGGAqAECCpY` (`generalizations: null`) aborts conversion with exit code `3` and delivers no ontology or provenance sidecar. Under `--input-policy best-effort`, DirectKG logs the same `ERROR`, omits only the unusable set, retains all independently valid mappings, and finishes with outcome `completed-with-errors` (exit code `1`).
- **Named-inverse gating and anonymous inverse expressions:** Under `--inverse-properties named`, DirectKG generates a named inverse property only when the inverse-facing association end carries a source role name. Because ResiliOnt's ordinary relations carry source-end multiplicities without source-end role names, DirectKG emits **0 named inverse properties** and instead represents all 34 reverse-side cardinality restrictions using anonymous inverse expressions, such as:

```turtle
:Resilience_Producer_Threat_Object rdfs:subClassOf [
    a owl:Restriction ;
    owl:onProperty [ owl:inverseOf :inheres_in_Resilience_Producer_Threat_Capability ] ;
    owl:minQualifiedCardinality "1"^^xsd:nonNegativeInteger ;
    owl:onClass :Resilience_Producer_Threat_Capability
] .
```

- **Custom stereotype acceptance and rejection:** Under the default `allow-custom` policy (used in `best-effort-named-inverses`), the 10 relations with custom stereotype `formal` are mapped as ordinary `owl:ObjectProperty` declarations accompanied by 10 `WARNING:UNRECOGNIZED_STEREOTYPE` diagnostics. Under `--stereotype-policy allow-missing`, the first custom stereotype (`SSNcuYmGAqAECBtq`) aborts conversion immediately (exit code `3`, `ERROR:UNRECOGNIZED_STEREOTYPE`).
- **Self-relations and partial stereotype mappings:** ResiliOnt exercises self-relations (the `historicalDependence`-stereotyped relation `fYYkVt6GAqACCiWN` named `"causes"`, mapped to `:causes` with identical `rdfs:domain` and `rdfs:range` `:Event`), explicit `instantiation` declarations (4 relations mapped to `rdf:type` without ordinary properties, with `WARNING:DISCARDED_INSTANTIATION_INFORMATION`), and partial stereotype mappings with residual-semantics warnings (`historicalDependence`, `participation`, `manifestation`, `characterization`, `externalDependence`, `bringsAbout`, and `triggers`, totaling 53 `WARNING:UNMAPPED_RELATION_STEREOTYPE` diagnostics).
- **Relation generalization sets:** Complete multi-member relation generalization sets emit `WARNING:RELATION_SET_COMPLETENESS` (4 warnings) because multi-member relation coverage is an accepted mapping limitation, while disjoint relation sets emit property disjointness axioms.

## Diagnostics and limitations

- **Expected missing artifacts:** Neither `baseline/` nor `allow-missing-stereotypes/` contains `ontology.ttl` or `ontology.provenance.ttl` because both executions aborted (`exit 3`). Complete JSON diagnostics are retained in each directory.
- **Captured RDF and provenance:** The recovered ontology has 83 qualified object restrictions and a local declaration for `dcterms:identifier`. Its separate provenance graph contains 45 triples, including 17 entity declarations.
- **Residual semantics and comments:** Explicit `isAbstract` (132 `INFO:ABSTRACTNESS_ANNOTATION`), `isDerived` (24 `INFO:DERIVED_STATUS_ANNOTATION`), read-only, aggregation, and classifier-order declarations are preserved as `rdfs:comment` annotations without OWL logical enforcement. Package hierarchies, diagrams, and `restrictedTo` declarations are omitted by design.
- **No general guarantees:** This evaluation verifies the observed behavior of `ontouml-directkg` `0.0.0.dev1` on ResiliOnt's pinned export only. It does not assert OWL 2 DL profile conformance, OntoUML semantic validation, or general compatibility with other OntoUML/UFO Catalog models.
