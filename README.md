# OntoUML DirectKG

[![License: Apache-2.0](https://img.shields.io/github/license/pedropaulofb/ontouml-directkg?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/blob/main/LICENSE)
[![Project stage: Production/Stable](https://img.shields.io/badge/status-Production%2FStable-brightgreen?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/getting-started.md)
[![PyPI: latest published version](https://img.shields.io/pypi/v/ontouml-directkg?label=PyPI&style=flat-square)](https://pypi.org/project/ontouml-directkg/)
[![Zenodo Concept DOI: 10.5281/zenodo.25256682](https://img.shields.io/static/v1?label=DOI&message=10.5281%2Fzenodo.25256682&color=blue&style=flat-square)](https://doi.org/10.5281/zenodo.25256682)
[![Documentation: online](https://img.shields.io/badge/docs-online-blue?style=flat-square)](https://w3id.org/directkg/docs)
[![Tested Python versions: 3.12, 3.13 and 3.14](https://img.shields.io/badge/Python%20tested-3.12%2C%203.13%2C%203.14-blue?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/blob/main/README.md#getting-started-with-the-current-repository)
[![Tested operating systems: Ubuntu 24.04 x64, Windows Server 2025 x64 and macOS 15 ARM64](https://img.shields.io/badge/OS%20tested-Ubuntu%2024.04%20x64%2C%20Windows%20Server%202025%20x64%2C%20macOS%2015%20ARM64-blue?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/actions/runs/47452340998)
[![Converter tests: Python compatibility workflow on main](https://img.shields.io/github/actions/workflow/status/pedropaulofb/ontouml-directkg/test-compatibility.yml?branch=main&label=converter%20tests&style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/actions/workflows/test-compatibility.yml?query=branch%3Amain)
[![Last commit on main](https://img.shields.io/github/last-commit/pedropaulofb/ontouml-directkg/main?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/commits/main)

<p align="center"><img src="https://raw.githubusercontent.com/pedropaulofb/ontouml-directkg/main/branding/ontouml-directkg-logo-transparent.png" alt="OntoUML DirectKG logo" width="480"></p>

**OntoUML DirectKG** is an independent open-source Python library and command-line interface (CLI) for transforming supported [OntoUML](https://ontouml.org/) conceptual models into **domain-oriented RDF/OWL ontologies**. The intended output describes the modeled domain—its classes, properties, and selected logical constraints—rather than reproducing the OntoUML metamodel, diagrams, or JSON export structure.

It is intended for OntoUML modelers, ontology engineers, knowledge-graph developers, and contributors implementing the transformation.

Read [Why DirectKG?](https://pedropaulofb.github.io/ontouml-directkg/why-directkg/) for the project's origins, design goals, and practical use cases.

> **Current status: Production/Stable for the first release.** This designation applies to the documented Python API, CLI, and transformation scope of version `1.0.0`, subject to the limitations below. [Getting started](https://pedropaulofb.github.io/ontouml-directkg/getting-started/)

## Intended transformation

| Aspect | Specified behavior |
| --- | --- |
| **Input** | OntoUML JSON exported by the Visual Paradigm [`ontouml-vp-plugin` 0.5.3](https://github.com/OntoUML/ontouml-vp-plugin/releases/tag/0.5.3), with bounded support for localized text. Other exporter versions are not guaranteed. |
| **Output** | Domain-oriented RDF/OWL ontology; **RDF 1.1 Turtle** is the sole officially specified ontology serialization. |
| **Interfaces** | The Python library and CLI share the same transformation contract. Compatibility testing does not establish complete interface conformance. |

The [normative specification](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/specification/transformation-specification.md) defines mappings for:

- **Domain structure:** classes, generalizations, attributes, datatypes, binary relations, and applicable cardinality or generalization-set constraints.
- **Selected OntoUML semantics:** higher-order classification, enumerations, named inverse properties, and controlled material-relation property chains.
- **Mereology:** source-specific properties linked to generic `memberOf`, `subCollectionOf`, `subQuantityOf`, and `componentOf` properties in a reusable DirectKG vocabulary.
- **Identity and reporting:** generated IRIs, multilingual labels, configurable input-handling policies, diagnostics, outcomes, and provenance.

The design intentionally **does not perform general OntoUML semantic validation** or guarantee a particular OWL profile. It does not require gUFO or OntoUML-metamodel imports. Diagram layout, package organization, and custom `propertyAssignments` are outside the domain-graph output scope. [OWL profile conformance](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/reference/output.md#owl-profile-conformance)

## Explore the repository

| Resource | What it provides |
| --- | --- |
| [Current specification](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/specification/transformation-specification.md) | Authoritative requirements for mappings, controls, and intended behavior. |
| [Technical reports](https://w3id.org/directkg/reports/) | Versioned accounts of the design, transformation specification, vocabulary, architecture, verification and limitations for selected software releases. Reports are optional; not every release has one. |
| [Python implementation](https://github.com/pedropaulofb/ontouml-directkg/blob/main/src/ontouml_directkg/README.md) | Internal module organization and implementation entry points. |
| [DKGM Vocabulary](https://w3id.org/directkg/vocab/dkgm/docs) | Current Turtle representation of the four generic mereological properties and their accepted generic chains; archived releases and PyLODE documentation are maintained under [`vocabulary/`](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/README.md). **Not** conversion output. |
| [Tests](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/README.md) and [coverage inventory](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/coverage.md) | Executable development tests, fixtures, requirements traceability, and documented observation boundaries. |
| [Documentation structure](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/specification/documentation-structure.md) | Approved page organization and responsibilities; public website sources are under `documentation/site/`. |

## Getting started with the current repository

OntoUML DirectKG requires **Python 3.12 or later** (`requires-python = ">=3.12"`), with no upper installation bound. Development verification covers Python **3.12, 3.13 and 3.14** on Ubuntu 24.04 x64, Windows Server 2025 x64 and macOS 15 ARM64. Python 3.15 and later are not excluded by the installation metadata, but they and other OS versions or architectures remain unverified. Actual installation depends on dependency and environment compatibility.

Activate a virtual environment, then install OntoUML DirectKG from [PyPI](https://w3id.org/directkg/pypi).

```bash
python -m pip install ontouml-directkg
ontouml-directkg --version
```

To install a published release from source, choose its tag on [GitHub releases](https://github.com/pedropaulofb/ontouml-directkg/releases). Replace `RELEASE_TAG` below with the selected tag, including its `v` prefix. Installing from a development checkout instead of a release tag can select unreleased code.

```bash
git clone https://github.com/pedropaulofb/ontouml-directkg.git
cd ontouml-directkg
git checkout RELEASE_TAG
python -m pip install .
ontouml-directkg --version
```

Follow [Getting started](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/getting-started.md) for a complete conversion, [Python integration](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/guides/python.md) for a verified library example, and the [generated API reference](https://pedropaulofb.github.io/ontouml-directkg/reference/api/) for actual public signatures and result operations.

The compatibility tests use RDFlib 7.6.0 and PyYAML 6.0.4. See the [test instructions](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/README.md#actual-invocation-binding) for the scope of the CLI and Python checks.

## Documentation and development

The [documentation website](https://w3id.org/directkg/docs) covers installation, supported inputs, transformation mappings, and output. [Examples](https://pedropaulofb.github.io/ontouml-directkg/examples/) includes the runnable introduction, an inline binary-relation example, and real-world evaluation packages. The [Python API reference](https://pedropaulofb.github.io/ontouml-directkg/reference/api/) is generated from the public Python objects.

Use the [Command-line interface](https://pedropaulofb.github.io/ontouml-directkg/guides/cli/) and [Python library](https://pedropaulofb.github.io/ontouml-directkg/guides/python/) guides for interface-specific instructions. See [Metadata and provenance](https://pedropaulofb.github.io/ontouml-directkg/guides/metadata-and-provenance/) for the shared reference. [Diagnostics and recovery](https://pedropaulofb.github.io/ontouml-directkg/reference/diagnostics/) explains how to interpret results and failures. See [Output formats and guarantees](https://pedropaulofb.github.io/ontouml-directkg/reference/output/) for the documented output contract, including compatibility boundaries for repeated-label treatment.

See the [contribution guide](https://github.com/pedropaulofb/ontouml-directkg/blob/main/CONTRIBUTING.md) to report issues, submit changes, or build the documentation.

## Persistent identifiers

DirectKG registers persistent URLs under `https://w3id.org/directkg/` so its resource identifiers can remain stable when hosting destinations change. Useful entry points include:

- [Documentation](https://w3id.org/directkg/docs) — `https://w3id.org/directkg/docs`
- [Source repository](https://w3id.org/directkg/git) — `https://w3id.org/directkg/git`
- [Issue tracker](https://w3id.org/directkg/issues) — `https://w3id.org/directkg/issues`
- [Technical reports](https://w3id.org/directkg/reports/) — `https://w3id.org/directkg/reports/`
- [Current DKGM ontology](https://w3id.org/directkg/vocab/dkgm) — `https://w3id.org/directkg/vocab/dkgm`
- [Turtle representation](https://w3id.org/directkg/vocab/dkgm/ttl) — `https://w3id.org/directkg/vocab/dkgm/ttl`

See [Persistent identifiers and redirects](https://pedropaulofb.github.io/ontouml-directkg/reference/persistent-identifiers/) for the canonical inventory of 18 redirect-rule families, vocabulary term IRIs, version patterns, and examples. The [registered W3ID configuration](https://github.com/perma-id/w3id.org/blob/master/ids/directkg/.htaccess) defines the redirects. Availability depends on each destination being published and reachable.

## License

The repository includes the [Apache License 2.0](https://github.com/pedropaulofb/ontouml-directkg/blob/main/LICENSE). The [DirectKG Mereology Vocabulary](https://w3id.org/directkg/vocab/dkgm/ttl) separately declares **CC BY 4.0** in its RDF metadata.

## Authorship and independence

**[Pedro Paulo Favato Barcelos](https://w3id.org/pedropaulofb)** is the creator, author, and developer of OntoUML DirectKG. He developed the conceptual and technical design of the OntoUML-to-RDF/OWL transformation, including its semantic decisions and intended behavior. Profiles: [GitHub](https://github.com/pedropaulofb), [ORCID](https://orcid.org/0000-0003-2736-7817), and [LinkedIn](https://www.linkedin.com/in/pedro-paulo-favato-barcelos/).

The software implementation and technical documentation were created with substantial assistance from **OpenAI Codex through ChatGPT** and **Google Antigravity**, under his direction, supervision, and review. He retains responsibility for the transformation design, project decisions, and oversight of AI-assisted outputs.

OntoUML DirectKG is an independently developed and maintained open-source project for transforming OntoUML models into domain-oriented RDF/OWL ontologies. It is a personal contribution to the OntoUML community and is **not an official OntoUML project, tool, or implementation**. It is not sponsored, endorsed, or certified by the OntoUML maintainers.

### Citing OntoUML DirectKG

Use the root [`CITATION.cff`](https://github.com/pedropaulofb/ontouml-directkg/blob/main/CITATION.cff) file for structured software citation metadata. To cite version `1.0.0`, use its version-specific persistent identifier (PID), [`https://w3id.org/directkg/releases/v1.0.0`](https://w3id.org/directkg/releases/v1.0.0). Use [`https://w3id.org/directkg/`](https://w3id.org/directkg/) for the software project as a whole. See [Software project and release identifiers](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/reference/persistent-identifiers.md#software-project-and-release-identifiers).

Check the version you used with `ontouml-directkg --version`, `ontouml_directkg.__version__`, or `schema:softwareVersion` when transformation provenance is enabled. If you used a development snapshot, record its exact Git revision alongside the version.

Cite a technical report separately from the software when referring to its documented design, methodology, or evaluation. Cite the particular manuscript edition using its Zenodo version DOI when deposited there, or its manuscript-specific W3ID PID otherwise. Find available editions through the [technical report collection](https://w3id.org/directkg/reports/) or the [Zenodo report concept DOI](https://doi.org/10.5281/zenodo.25495705).

Cite the DirectKG Mereology Vocabulary (DKGM Vocabulary) separately from the OntoUML DirectKG software: the vocabulary is independently versioned and licensed under CC BY 4.0. When citing the vocabulary, reference the specific version used following the [DKGM Vocabulary citation instructions](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/README.md#citing-dkgm) and [vocabulary documentation](https://w3id.org/directkg/vocab/dkgm/docs).
