# Home

<p align="center"><img src="assets/ontouml-directkg-logo-transparent.png" alt="OntoUML DirectKG logo" width="480"></p>

OntoUML DirectKG is an independent open-source project that transforms supported OntoUML models into a domain-oriented RDF/OWL graph. The resulting graph's classes and properties represent the modeled domain, rather than the OntoUML metamodel, Visual Paradigm diagrams, or the JSON document structure.

DirectKG grew out of a practical need to carry familiar concepts and relationships from OntoUML models into knowledge graphs that people can use. Read [Why DirectKG?](why-directkg.md) to learn what shaped the design and where the resulting ontology can help.

Consult the [technical reports](https://w3id.org/directkg/reports/) for versioned accounts of DirectKG's design, transformation specification, vocabulary, architecture, verification and limitations. Reports are optional: a software release may have no report or multiple manuscript editions, and reports can be published later than the software they describe.

## Current availability

The documented software release covers the supported **Python library and CLI**, version `1.0.0`. This continuously updated website follows the repository’s `main` branch and may differ from the latest published release. [Getting started](getting-started.md) explains how to install DirectKG from PyPI or from source. It walks through a CLI conversion with a downloadable JSON file and links to the equivalent Python call.

Use the [Command-line interface](guides/cli.md) and [Python library](guides/python.md) guides for practical instructions. See [Metadata and provenance](guides/metadata-and-provenance.md) for the supported mappings and artifact requirements. The [Python API reference](reference/api/index.md) shows the public signatures and docstrings. [Examples](examples/index.md) includes an introductory download, an inline binary-relation mapping, and real-world evaluation packages.

## Scope at a glance

| Question | Accepted boundary |
| --- | --- |
| What input is supported? | OntoUML Visual Paradigm plugin 0.5.3-style OntoUML JSON, with the explicitly bounded language enrichment. Other exporter versions may work, but compatibility is not guaranteed. |
| What is generated? | Domain-oriented RDF/OWL; RDF 1.1 Turtle is the sole officially supported ontology serialization. |
| Which interfaces are required? | A Python library and a CLI with semantically equivalent transformation controls. |
| Does conversion validate OntoUML semantics? | No. Structural processability is required, while semantic mistakes and possible ontology inconsistency are not repaired. |
| Is information preserved without loss? | No. Some constructs have partial mappings, comment-only preservation, or intentional omission. |
| Is an OWL profile guaranteed? | No general OWL profile guarantee is established. |

## Explore the documentation { #find-the-relevant-contract }

- Start with [Getting started](getting-started.md) to install DirectKG and run the downloadable example outside the checkout. Read [Semantics and limitations](concepts/semantics.md) to interpret the graph and its preservation boundaries.
- Read [Input requirements](reference/input.md) before preparing an export.
- Read [Output formats and guarantees](reference/output.md) to understand ontology identity, artifact formats, and graph-versus-text guarantees.
- Use [Configuration options](reference/controls.md) for the accepted option values, defaults, and interface boundaries. Read [Diagnostics and recovery](reference/diagnostics.md) for policies, outcomes, complete diagnostic access, and multiplicity recovery.
- Follow [Classes and enumerations](mapping/classes.md), [Higher-order classification](mapping/higher-order.md), and [Attributes and datatypes](mapping/attributes-and-datatypes.md) to interpret classifier and value mappings.
- Follow [Binary relations](mapping/relations.md), [Inverse properties](mapping/inverses.md), and [Property features](mapping/property-features.md) for relation direction, constraints, and partial property mappings.
- Read [Derivations and material chains](mapping/derivations-and-chains.md), [Mereology and DKGM](mapping/mereology.md), and [Instantiation associations](mapping/instantiation.md) for their distinct preservation and reasoning boundaries.
- Use [Identifiers and naming](reference/identifiers.md) and [Labels, comments, and language](reference/text.md) for generated identity and human-readable text; see [Persistent identifiers and redirects](reference/persistent-identifiers.md) for the registered project, report and vocabulary URLs.
- Inspect [Examples](examples/index.md) for the paired source data and mapping excerpt; use [Contributing](development/contributing.md) for build, preview, and maintenance instructions.

## Relationship to other approaches

DirectKG aims for a comparatively lightweight graph of domain concepts and relations. It does not adopt gUFO imports or its UFO-based representation merely because gUFO is a related approach. See [DirectKG and gUFO](directkg-and-gufo.md) for a comparison of their objectives, representations, comparative examples, and selection guidance. DirectKG also avoids reproducing the source JSON's serialization machinery. Simplification follows the accepted mapping rules without introducing additional semantics or omitting information beyond those rules.

## License

The repository includes the [Apache License 2.0](https://github.com/pedropaulofb/ontouml-directkg/blob/main/LICENSE). The [DirectKG Mereology Vocabulary](https://w3id.org/directkg/vocab/dkgm/ttl) separately declares **CC BY 4.0** in its RDF metadata.

## Authorship and independence

The OntoUML-to-RDF/OWL transformation was designed by **[Pedro Paulo Favato Barcelos](https://w3id.org/pedropaulofb)**, the project's creator, author, and developer. Profiles: [GitHub](https://github.com/pedropaulofb), [ORCID](https://orcid.org/0000-0003-2736-7817), and [LinkedIn](https://www.linkedin.com/in/pedro-paulo-favato-barcelos/).

OpenAI Codex through ChatGPT and Google Antigravity assisted with the implementation and technical documentation. Pedro Paulo Favato Barcelos directed and reviewed this work and remains responsible for the project.

OntoUML DirectKG is an independently developed and maintained open-source project for transforming OntoUML models into domain-oriented RDF/OWL ontologies. It is a personal contribution to the OntoUML community and is **not an official OntoUML project, tool, or implementation**. It is not sponsored, endorsed, or certified by the OntoUML maintainers.

### Citing OntoUML DirectKG

Use [`CITATION.cff`](https://github.com/pedropaulofb/ontouml-directkg/blob/main/CITATION.cff) for structured software citation metadata. To cite version `1.0.0`, use its version-specific persistent identifier (PID), [`https://w3id.org/directkg/releases/v1.0.0`](https://w3id.org/directkg/releases/v1.0.0). Use [`https://w3id.org/directkg/`](https://w3id.org/directkg/) for the project as a whole. See [Software project and release identifiers](reference/persistent-identifiers.md#software-project-and-release-identifiers).

Check the version you used with `ontouml-directkg --version`, `ontouml_directkg.__version__`, or `schema:softwareVersion` when transformation provenance is enabled. If you used a development snapshot, record its exact Git revision alongside the version.

Cite a technical report separately from the software when referring to its documented design, methodology, or evaluation. Cite the particular manuscript edition using its Zenodo version DOI when deposited there, or its manuscript-specific W3ID PID otherwise. Find available editions through the [technical report collection](https://w3id.org/directkg/reports/) or the [Zenodo report concept DOI](https://doi.org/10.5281/zenodo.25495705). See [Technical report identifiers](reference/persistent-identifiers.md#technical-report-identifiers).

Cite the DirectKG Mereology Vocabulary (DKGM Vocabulary) separately from the OntoUML DirectKG software: the vocabulary is independently versioned and licensed under CC BY 4.0. Reference the specific vocabulary version used following [Mereology and DKGM](mapping/mereology.md#canonical-vocabulary-and-import) and the [DKGM Vocabulary citation instructions](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/README.md#citing-dkgm).
