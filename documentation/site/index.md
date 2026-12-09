# Home

<p align="center"><img src="assets/ontouml-directkg-logo-transparent.png" alt="OntoUML DirectKG logo" width="480"></p>

OntoUML DirectKG is an independent open-source project that transforms supported OntoUML models into a domain-oriented RDF/OWL graph. The resulting graph's classes and properties represent the modeled domain, rather than the OntoUML metamodel, Visual Paradigm diagrams, or the JSON document structure.

## Current availability

**A development Python library and CLI are available**, version `0.0.0.dev1`, with source installation instructions in [Getting started](getting-started.md). Both interfaces can convert a supplied JSON file outside the repository checkout after installation. [Verified development checks](development/contributing.md#verified-development-checks) summarizes the successful compatibility matrix and its observation boundaries. This evidence does not establish complete transformation conformance or package-release availability. The mapping and reference pages describe accepted behavior; specific execution evidence is identified separately.

The website provides shared contracts, conceptual guidance, mappings, and [CLI](guides/cli.md), [Python](guides/python.md), and [Metadata and provenance](guides/metadata-and-provenance.md) guides. The [Python API reference](reference/api/index.md) renders actual public signatures and docstrings. [Examples](examples/index.md) supplies a checked Catalog adaptation paired with an illustrative Turtle excerpt. [Contributing](development/contributing.md) explains documentation maintenance, executable tests and the limits of available test observations.

## Scope at a glance

| Question | Accepted boundary |
| --- | --- |
| What input is supported? | VP-plugin 0.5.3-style OntoUML JSON, with the explicitly bounded language enrichment. Other exporter versions may work, but compatibility is not guaranteed. |
| What is generated? | Domain-oriented RDF/OWL; RDF 1.1 Turtle is the sole officially supported ontology serialization. |
| Which interfaces are required? | A Python library and a CLI with semantically equivalent transformation controls. |
| Does conversion validate OntoUML semantics? | No. Structural processability is required, while semantic mistakes and possible ontology inconsistency are not repaired. |
| Is information preserved without loss? | No. Some constructs have partial mappings, comment-only preservation, or intentional omission. |
| Is an OWL profile guaranteed? | No general OWL profile guarantee is established. |

## Find the relevant contract

- Start with [Getting started](getting-started.md) to install the development package and run the downloadable example outside the checkout; read [Semantics and limitations](concepts/semantics.md) to interpret the graph and its preservation boundaries.
- Read the [Input contract](reference/input.md) before preparing an export.
- Read the [Output contract](reference/output.md) to understand ontology identity, artifact formats, and graph-versus-text guarantees.
- Use [Controls](reference/controls.md) for the accepted option values, defaults, and interface boundaries. Read [Diagnostics and recovery](reference/diagnostics.md) for policies, outcomes, complete diagnostic access, and multiplicity recovery.
- Follow [Classes and enumerations](mapping/classes.md), [Higher-order classification](mapping/higher-order.md), and [Attributes and datatypes](mapping/attributes-and-datatypes.md) to interpret classifier and value mappings.
- Follow [Binary relations](mapping/relations.md), [Inverse properties](mapping/inverses.md), and [Property features](mapping/property-features.md) for relation direction, constraints, and partial property mappings.
- Read [Derivations and material chains](mapping/derivations-and-chains.md), [Mereology and DKGM](mapping/mereology.md), and [Instantiation associations](mapping/instantiation.md) for their distinct preservation and reasoning boundaries.
- Use [Identifiers and naming](reference/identifiers.md) and [Labels, comments, and language](reference/text.md) for generated identity and human-readable text; see [Persistent identifiers and redirects](reference/persistent-identifiers.md) for the registered project and vocabulary URLs.
- Inspect [Examples](examples/index.md) for the paired source data and mapping excerpt; use [Contributing](development/contributing.md) for build, preview, and maintenance instructions.

## Relationship to other approaches

DirectKG aims for a comparatively lightweight graph of domain concepts and relations. It does not adopt gUFO imports or its UFO-based representation merely because gUFO is a related approach. It also avoids reproducing the source JSON's serialization machinery. Simplification follows the accepted mapping rules without introducing additional semantics or omitting information beyond those rules.

---

Governing source: §§2–3; baseline consolidated: **2026-10-21**; repository commit: `9e52a66af43e39b374d0a642298b1117d12be4d8`; source: [`documentation/specification/2026-10-21 - specification handoff.md`](https://github.com/pedropaulofb/ontouml-directkg/blob/9e52a66af43e39b374d0a642298b1117d12be4d8/documentation/specification/2026-10-21%20-%20specification%20handoff.md).

## License

The repository includes the [Apache License 2.0](https://github.com/pedropaulofb/ontouml-directkg/blob/main/LICENSE). The [mereology vocabulary](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/latest/dkgm-vocabulary.ttl) separately declares **CC BY 4.0** in its RDF metadata.

## Authorship and independence

The OntoUML-to-RDF/OWL transformation was designed by **[Pedro Paulo Favato Barcelos](https://w3id.org/pedropaulofb)**, the project's creator, author, and developer. Profiles: [GitHub](https://github.com/pedropaulofb), [ORCID](https://orcid.org/0000-0003-2736-7817), and [LinkedIn](https://www.linkedin.com/in/pedro-paulo-favato-barcelos/).

Implementation and technical documentation were created with substantial assistance from **OpenAI Codex through ChatGPT** and **Google Antigravity**, under his direction, supervision, and review. He retains responsibility for project decisions and oversight. See [AI-assisted development and prompts](development/contributing.md#ai-assisted-development-and-prompts) for the published workflow instructions.

OntoUML DirectKG is an independently developed and maintained open-source project for transforming OntoUML models into domain-oriented RDF/OWL ontologies. It is a personal contribution to the OntoUML community and is **not an official OntoUML project, tool, or implementation**. It is not sponsored, endorsed, or certified by the OntoUML maintainers.

### Citing OntoUML DirectKG

Use the repository's [`CITATION.cff`](https://github.com/pedropaulofb/ontouml-directkg/blob/main/CITATION.cff) file for structured software citation metadata. Identify the exact software version used via `ontouml-directkg --version` on the CLI, `ontouml_directkg.__version__` in the `ontouml_directkg` package, or `schema:softwareVersion` in generated transformation provenance when provenance is enabled. Because OntoUML DirectKG is currently under development and no numbered software release has been published yet, record the exact Git revision (commit hash, for example from `git rev-parse HEAD`) alongside the development version for reproducibility. See [Software project and release identifiers](reference/persistent-identifiers.md#software-project-and-release-identifiers) for how to distinguish the software project persistent identifier (PID), version-specific release references once published, and the mutable latest-release reference.

Cite the DirectKG Mereology Vocabulary (DKGM Vocabulary) separately from the OntoUML DirectKG software: the vocabulary is independently versioned and licensed under CC BY 4.0. Reference the specific vocabulary version used following [Mereology and DKGM](mapping/mereology.md#canonical-vocabulary-and-import) and the [DKGM Vocabulary citation instructions](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/README.md#citing-dkgm).
