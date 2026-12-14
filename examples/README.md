# Real-world OntoUML/UFO Catalog examples

This directory hosts self-contained result packages from evaluating OntoUML DirectKG (`ontouml-directkg` `0.0.0.dev1`) on four real-world models from the [OntoUML/UFO Catalog](https://github.com/OntoUML/ontouml-models). Each package contains the unmodified source input export, applicable license and attribution notices, reproducible command-line interface (CLI) invocations, actual delivered ontology and provenance Turtle files where produced, complete JSON diagnostic reports, and a user-facing `README.md` explaining representative mappings and observed limitations.

For a concise overview and links back to the mapping reference, see the [OntoUML DirectKG documentation](https://w3id.org/directkg/docs) (`Examples` page).

## Package inventory

| Model | Package directory | Domain | Source license | Executions | Observed outcomes |
| --- | --- | --- | --- | ---: | --- |
| **ResiliOnt** (Resilience Core Ontology) | [`barcelos2024resiliont/`](barcelos2024resiliont/README.md) | Resilience and risk (core ontology) | [Apache-2.0](barcelos2024resiliont/LICENSE) | 3 | Baseline aborted; best-effort completed with errors; `allow-missing` aborted |
| **ROSE** (Ontology of Security from a Risk Treatment Perspective) | [`oliveira2022rose/`](oliveira2022rose/README.md) | Security, risk, value, and safety (core ontology) | [MIT](oliveira2022rose/LICENSE) | 3 | Baseline aborted; best-effort completed with errors; `require-known` aborted |
| **Person Birth** (Health-RI Ontology extract) | [`barcelos2026person-birth/`](barcelos2026person-birth/README.md) | Human birth and biological parentage (medicine) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | 1 | Baseline completed |
| **Sex and Gender** (Health-RI Ontology extract) | [`barcelos2026sex-and-gender/`](barcelos2026sex-and-gender/README.md) | Sex and gender modeling (medicine) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | 2 | Baseline completed; supplementary run completed |

The nine captures use development revision [`938e014b35ed6775ace08ecbcace0968e758ea60`](https://github.com/pedropaulofb/ontouml-directkg/commit/938e014b35ed6775ace08ecbcace0968e758ea60). The [refresh verification record](../documentation/verification/pre-release-example-refresh/README.md) records the artifact checksums and the observed effects of the object cardinality, annotation and provenance updates. The [historical evaluation](https://github.com/pedropaulofb/ontouml-directkg/blob/f29af98b8c9049061b1c2a6ef35ffe0488625034/documentation/verification/real-world-examples/evaluation-record.md) records 81 of 131 evaluated cases at the original execution baseline. The refresh compared outputs on the same configurations without repeating the full coverage audit.

## Package organization

Each model directory follows a consistent layout:

- `README.md`: model description, source attribution, licensing, existing source adaptation history where relevant, reproducible CLI commands, effective configurations, actual outcomes, representative mappings, diagnostics, and limitations.
- `LICENSE`: full third-party license text where required by the source license (Apache-2.0 and MIT); Creative Commons attribution and license links appear directly in the corresponding `README.md` files.
- `input/`: exact unmodified OntoUML JSON export (`ontology.json`) and, for ROSE, the supporting OntoUML/UFO Catalog `metadata.yaml` file.
- `<execution-name>/`: one directory per execution (`baseline/` and any targeted supplementary run), holding the actual delivered artifacts:
  - `ontology.ttl` — complete captured RDF 1.1 Turtle domain ontology (omitted when the execution aborts).
  - `ontology.provenance.ttl` — separate transformation provenance sidecar produced with `--provenance sidecar` (omitted when the execution aborts).
  - `ontology-diagnostics.json` — complete JSON diagnostic report (retained for every execution, including aborted runs).

## Reproducing the executions

Run the commands documented in each package from the repository root with the pinned development revision installed. The version string `0.0.0.dev1` is shared by multiple revisions. From a source checkout without an installed executable, replace `ontouml-directkg` with `PYTHONPATH=src python -m ontouml_directkg`.

When reproducing conversions, always direct `--output` and `--diagnostics-file` to non-colliding paths (for example, under a temporary directory) so that you do not overwrite files under `input/` or the captured reference outputs. Exact RDF graph content is reproducible modulo blank-node identifiers and serialization order; provenance sidecars vary in execution timestamp, activity UUID, and the output-file SHA-256 digest when Turtle serialization details differ.

## Scope and boundaries

- All delivered `.ttl`, `.provenance.ttl`, and `-diagnostics.json` files are **actual captured CLI outputs**, not hand-edited illustrations.
- Aborted executions are retained intentionally without fabricating missing ontology or provenance files.
- These examples provide practical, evidence-based demonstrations for the four selected models only. They do not establish general compatibility with arbitrary models from the OntoUML/UFO Catalog, complete conformance across all transformation cases, or OWL 2 DL profile conformance.
- Third-party model inputs and transformed outputs remain subject to each source model's respective license and attribution requirements.
