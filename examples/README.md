# Real-world OntoUML/UFO Catalog examples

This directory hosts self-contained result packages for four real-world models from the [OntoUML/UFO Catalog](https://w3id.org/ontouml-models). Each package contains the unmodified source input export, applicable license and attribution notices, reproducible command-line interface (CLI) invocations, actual delivered ontology and provenance Turtle files where produced, complete JSON diagnostic reports, and a user-facing `README.md` explaining representative mappings and observed limitations.

For a concise overview and links back to the mapping reference, see the [OntoUML DirectKG documentation](https://w3id.org/directkg/docs) (`Examples` page).

## Package inventory

| Model | Package directory | Domain | Source license | Executions | Observed outcomes |
| --- | --- | --- | --- | ---: | --- |
| **ResiliOnt** (Resilience Core Ontology) | [`barcelos2024resiliont/`](barcelos2024resiliont/README.md) | Resilience and risk (core ontology) | [Apache-2.0](barcelos2024resiliont/LICENSE) | 3 | Baseline aborted; best-effort completed with errors; `allow-missing` aborted |
| **ROSE** (Ontology of Security from a Risk Treatment Perspective) | [`oliveira2022rose/`](oliveira2022rose/README.md) | Security, risk, value, and safety (core ontology) | [MIT](oliveira2022rose/LICENSE) | 3 | Baseline aborted; best-effort completed with errors; `require-known` aborted |
| **Person Birth** (Health-RI Ontology extract) | [`barcelos2026person-birth/`](barcelos2026person-birth/README.md) | Human birth and biological parentage (medicine) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | 1 | Baseline completed |
| **Sex and Gender** (Health-RI Ontology extract) | [`barcelos2026sex-and-gender/`](barcelos2026sex-and-gender/README.md) | Sex and gender modeling (medicine) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | 2 | Baseline completed; supplementary run completed |

The nine configurations used the published OntoUML DirectKG `1.0.0` package and verified 81 of 131 evaluated cases across the four models. The cases include generated mappings, accepted recovery, and policy rejections.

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

Install `ontouml-directkg==1.0.0` from PyPI in a virtual environment. With that environment active, run the package commands from the repository root, using the supplied input files. [Getting started](https://pedropaulofb.github.io/ontouml-directkg/getting-started/#installation-status)

Before running a command, create its output directories or substitute paths in an existing temporary directory. Choose distinct destinations for the ontology, its derived provenance sidecar, and diagnostics so that none can overwrite files under `input/` or the captured outputs. Compare RDF graphs independently of blank-node labels and statement order. Sidecars record execution-specific values, including the activity identifier and timestamp. The output-file digest can vary with the serialized Turtle bytes.

## Scope and boundaries

- All delivered `.ttl`, `.provenance.ttl`, and `-diagnostics.json` files are **actual captured CLI outputs**, not hand-edited illustrations.
- Aborted executions are retained intentionally without fabricating missing ontology or provenance files.
- These examples provide practical, evidence-based demonstrations for the four selected models only. They do not establish general compatibility with arbitrary models from the OntoUML/UFO Catalog, complete conformance across all transformation cases, or OWL 2 DL profile conformance.
- Third-party model inputs and transformed outputs remain subject to each source model's respective license and attribution requirements.
