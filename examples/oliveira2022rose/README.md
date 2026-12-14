# ROSE — Ontology of Security from a Risk Treatment Perspective

This result package documents OntoUML DirectKG (`ontouml-directkg` `0.0.0.dev1`) executions on **ROSE (Reference Ontology for Security Engineering / Ontology of Security from a Risk Treatment Perspective)**, a core OntoUML model covering risk, value, security, and safety. It retains the unmodified source JSON export, the OntoUML/UFO Catalog `metadata.yaml` file, three actual CLI executions (one baseline and two targeted supplementary runs), and all delivered artifacts.

These captures were produced by `ontouml-directkg 0.0.0.dev1` at [`938e014b35ed6775ace08ecbcace0968e758ea60`](https://github.com/pedropaulofb/ontouml-directkg/commit/938e014b35ed6775ace08ecbcace0968e758ea60). See the [refresh verification record](../../documentation/verification/pre-release-example-refresh/README.md) for SHA-256 digests and the [historical result package](https://github.com/pedropaulofb/ontouml-directkg/tree/f29af98b8c9049061b1c2a6ef35ffe0488625034/examples/oliveira2022rose) for the original captures.

## Source model, attribution, and licensing

- **Source catalog entry:** [OntoUML/UFO Catalog — `oliveira2022rose`](https://github.com/OntoUML/ontouml-models/tree/master/models/oliveira2022rose)
- **Upstream repository:** [unibz-core/security-ontology](https://github.com/unibz-core/security-ontology)
- **Authors:** Ítalo Oliveira, Tiago Prince Sales, Riccardo Baratella, Mattia Fumagalli, and Giancarlo Guizzardi
- **Bibliographic reference:** Oliveira, Í., Sales, T. P., Baratella, R., Fumagalli, M., & Guizzardi, G. (2022). *An Ontology of Security from a Risk Treatment Perspective*. In *Proceedings of the 41st International Conference on Conceptual Modeling (ER 2022)* ([DOI: 10.1007/978-3-031-17995-2_26](https://doi.org/10.1007/978-3-031-17995-2_26)).
- **License:** [MIT License](LICENSE), `Copyright (c) 2022 CORE: Conceptual and Cognitive Modelling Research Group` (full license text included alongside this package). Preserve the copyright and permission notice when reusing the input or transformed artifacts.
- **Adaptations and source history:** No modifications were applied for this evaluation. [`input/ontology.json`](input/ontology.json) and [`input/metadata.yaml`](input/metadata.yaml) are the unmodified OntoUML/UFO Catalog files. As noted in the OntoUML/UFO Catalog editorial record, the author-provided source project had draft diagrams and diagrams belonging to external ontologies removed before OntoUML/UFO Catalog publication while retaining ROSE's model declarations. The historical OntoUML Visual Paradigm plugin (`ontouml-vp-plugin`) version used to produce the JSON export is unverified.

### Source model overview

The source project (`COSS`) contains 63 classes, 86 relations, 172 association-end properties, 23 generalizations, 8 generalization sets, 4 packages, and 7 diagrams. Two naturally occurring source characteristics make ROSE valuable for evaluating DirectKG:

1. One relation end (`CHvhne6GAqAC6goV`) contains a malformed multiplicity string (`2...*` with three dots), which causes the tolerant baseline to abort (`INVALID_CARDINALITY`) and demonstrates bounded recovery under `best-effort`.
2. Some relations omit a stereotype (for example, `MN6.ne6GAqAC6glL`), allowing `--stereotype-policy require-known` rejection to be exercised.

## Executions and observed outcomes

All runs use `--base-iri https://example.org/directkg/examples/oliveira2022rose#`, `--provenance sidecar`, explicit `--output`, and explicit `--diagnostics-file`, with established defaults for all other controls unless noted.

| Execution | Additional CLI options | Exit code | Outcome | Delivered artifacts | Diagnostics (`ERROR` / `WARNING` / `INFO`) |
| --- | --- | ---: | --- | --- | --- |
| **Baseline** | None (defaults) | `3` | `aborted` | [Diagnostics](baseline/ontology-diagnostics.json) only (no ontology or provenance sidecar delivered) | 1 / 29 / 66 |
| **Best-effort, informed inverses, ID strategy, external metadata, and generated labels** | `--input-policy best-effort --inverse-properties informed --iri-strategy id --metadata-file examples/oliveira2022rose/input/metadata.yaml --relation-labels generated` | `1` | `completed-with-errors` | [Ontology (2,973 triples)](best-effort-informed-id-metadata/ontology.ttl), [Provenance sidecar](best-effort-informed-id-metadata/ontology.provenance.ttl), [Diagnostics](best-effort-informed-id-metadata/ontology-diagnostics.json) | 1 / 88 / 144 |
| **Require-known stereotypes** | `--stereotype-policy require-known` | `3` | `aborted` | [Diagnostics](require-known-stereotypes/ontology-diagnostics.json) only (no ontology or provenance sidecar delivered) | 1 / 0 / 0 |

## Reproducible CLI invocations

Run from the repository root with an installed `ontouml-directkg` executable (`0.0.0.dev1`), or replace `ontouml-directkg` with `PYTHONPATH=src python -m ontouml_directkg`. Choose output paths that do not overwrite `input/ontology.json` or `input/metadata.yaml`.

### Baseline (aborted)

```bash
ontouml-directkg examples/oliveira2022rose/input/ontology.json \
  --base-iri https://example.org/directkg/examples/oliveira2022rose# \
  --provenance sidecar \
  --output /tmp/rose-baseline/ontology.ttl \
  --diagnostics-file /tmp/rose-baseline/ontology-diagnostics.json
```

### Best-effort with informed inverses, ID strategy, external metadata, and generated labels (completed with errors)

```bash
ontouml-directkg examples/oliveira2022rose/input/ontology.json \
  --base-iri https://example.org/directkg/examples/oliveira2022rose# \
  --provenance sidecar \
  --input-policy best-effort \
  --inverse-properties informed \
  --iri-strategy id \
  --metadata-file examples/oliveira2022rose/input/metadata.yaml \
  --relation-labels generated \
  --output /tmp/rose-best-effort/ontology.ttl \
  --diagnostics-file /tmp/rose-best-effort/ontology-diagnostics.json
```

### Require-known stereotypes (aborted)

```bash
ontouml-directkg examples/oliveira2022rose/input/ontology.json \
  --base-iri https://example.org/directkg/examples/oliveira2022rose# \
  --provenance sidecar \
  --stereotype-policy require-known \
  --output /tmp/rose-require-known/ontology.ttl \
  --diagnostics-file /tmp/rose-require-known/ontology-diagnostics.json
```

## Representative mappings and observed behavior

In the recovered `best-effort-informed-id-metadata` execution, DirectKG delivers a 2,973-triple ontology containing 63 `owl:Class` declarations, 157 `owl:ObjectProperty` declarations, and 78 named `owl:inverseOf` properties:

- **Malformed multiplicity abort and best-effort recovery:** Under the default tolerant policy, `2...*` on association end `CHvhne6GAqAC6goV` aborts conversion (`exit 3`, `ERROR:INVALID_CARDINALITY`). Under `--input-policy best-effort`, DirectKG logs the same `ERROR`, retains the relation property without guessing unparsed bounds, and delivers the recovered ontology (`exit 1`, `completed-with-errors`).
- **ID-based resource identity (`--iri-strategy id`):** Local IRI names derive deterministically from escaped source IDs rather than human-readable labels, omitting `dcterms:identifier` annotations (0 triples). For example, class ID `.3A.ne6GAqAC6ghi` escapes `.` to `_x2E`, producing `:_x2E3A_x2Ene6GAqAC6ghi`, and association end `Pv6.ne6GAqAC6glQ` produces `:Pv6_x2Ene6GAqAC6glQ`; digit-leading IDs receive the `id_` prefix.
- **Explicit external metadata ingestion (`--metadata-file`):** Passing `input/metadata.yaml` adds only the seven whitelisted ontology metadata fields onto `<https://example.org/directkg/examples/oliveira2022rose>`: `dcterms:title`, `mod:acronym` (`"ROSE"`), five `dcterms:contributor` IRIs, four `dcat:keyword` literals, `dcterms:source`, `dcat:landingPage`, and `dcterms:license`. The source project name remains distinct as `rdfs:label "COSS"`, and non-whitelisted YAML fields (`issued`, `theme`, `ontologyType`, `editorialNote`, `language`, `context`, `designedForTask`, `representationStyle`) are intentionally ignored. The provenance sidecar records the SHA-256 checksum of `input/metadata.yaml` alongside `input/ontology.json` and `ontology.ttl`.
- **Qualified object restrictions and local declarations:** The 98 object restrictions identify their qualifying classes. The seven metadata predicates used from the explicit YAML input are declared locally as annotation properties. The separate 52-triple provenance graph includes 17 entity declarations.
- **Informed inverse gating (`--inverse-properties informed`) and null cardinalities:** DirectKG generates 78 named inverse properties where the source end provides either a role name or non-null cardinality, while omitting a named inverse when the source end carries neither (for example, `bBgwQgGAUB2yOB0Q`, which has explicit `cardinality: null` and emits no restriction or warning).
- **Generated fallback relation labels (`--relation-labels generated`):** Unnamed relations that would omit `rdfs:label` under default `source-only` mode receive generated fallback labels (accompanied by 43 `WARNING:MISSING_RELATION_NAME` diagnostics).
- **Characterization and external-dependence disjointness:** Shared-bearer `characterization` and `externalDependence` relations (for example, `xThTv.6AUB2wURcv` and `RXXTv.6AUB2wURdd` on bearer `msEjv.6AUB2wURZ5`) receive `owl:propertyDisjointWith`.
- **Missing stereotype rejection:** Under `--stereotype-policy require-known`, the first stereotype-less relation (`MN6.ne6GAqAC6glL`) aborts conversion immediately (`exit 3`, `ERROR:MISSING_STEREOTYPE`).

## Diagnostics and limitations

- **Expected missing artifacts:** Neither `baseline/` nor `require-known-stereotypes/` contains `ontology.ttl` or `ontology.provenance.ttl` because both executions aborted (`exit 3`). Complete JSON diagnostics are retained in each directory.
- **Residual semantics and comments:** In `best-effort-informed-id-metadata`, DirectKG logs 142 `INFO:ABSTRACTNESS_ANNOTATION`, 2 `INFO:DERIVED_STATUS_ANNOTATION`, 7 `WARNING:DISCARDED_INSTANTIATION_INFORMATION`, 43 `WARNING:MISSING_RELATION_NAME`, and 38 `WARNING:UNMAPPED_RELATION_STEREOTYPE` diagnostics alongside the single recovered `ERROR:INVALID_CARDINALITY`.
- **No general guarantees:** This evaluation verifies `ontouml-directkg` `0.0.0.dev1` on ROSE's pinned export only. It does not assert OWL 2 DL profile conformance, OntoUML semantic validation, or general compatibility with other OntoUML/UFO Catalog models.
