# OntoUML DirectKG

[![License: Apache-2.0](https://img.shields.io/github/license/pedropaulofb/ontouml-directkg?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/blob/main/LICENSE)
[![Project stage: development implementation](https://img.shields.io/badge/status-development%20implementation-blue?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/getting-started.md)
[![Documentation: online](https://img.shields.io/badge/docs-online-blue?style=flat-square)](https://w3id.org/directkg/docs)
[![Tested Python versions: 3.12, 3.13 and 3.14](https://img.shields.io/badge/Python%20tested-3.12%2C%203.13%2C%203.14-blue?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/blob/main/README.md#getting-started-with-the-current-repository)
[![Tested operating systems: Ubuntu 24.04 x64, Windows Server 2025 x64 and macOS 15 ARM64](https://img.shields.io/badge/OS%20tested-Ubuntu%2024.04%20x64%2C%20Windows%20Server%202025%20x64%2C%20macOS%2015%20ARM64-blue?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/actions/runs/47452340998)
[![Converter tests: Python compatibility workflow on main](https://img.shields.io/github/actions/workflow/status/pedropaulofb/ontouml-directkg/test-compatibility.yml?branch=main&label=converter%20tests&style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/actions/workflows/test-compatibility.yml?query=branch%3Amain)
[![Last commit on main](https://img.shields.io/github/last-commit/pedropaulofb/ontouml-directkg/main?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/commits/main)

<p align="center"><img src="https://raw.githubusercontent.com/pedropaulofb/ontouml-directkg/f4fa4cb58ed87469dddc2e73930ed9772e3545c9/branding/ontouml-directkg-logo-transparent.png" alt="OntoUML DirectKG logo" width="480"></p>

**OntoUML DirectKG** is an independent open-source Python library and command-line interface (CLI) for transforming supported [OntoUML](https://ontouml.org/) conceptual models into **domain-oriented RDF/OWL ontologies**. The intended output describes the modeled domain—its classes, properties, and selected logical constraints—rather than reproducing the OntoUML metamodel, diagrams, or JSON export structure.

It is intended for OntoUML modelers, ontology engineers, knowledge-graph developers, and contributors implementing the transformation.

> **Current status: development implementation.** The repository provides a source-installable Python library and CLI, version `0.0.0.dev1`, alongside the accepted specification, mereology vocabulary and development tests. A bounded conversion is verified in [Getting started](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/getting-started.md). The compatibility evidence below does not establish complete transformation conformance or a published package release.

## Intended transformation

| Aspect | Specified behavior |
| --- | --- |
| **Input** | OntoUML JSON exported by the Visual Paradigm [`ontouml-vp-plugin` 0.5.3](https://github.com/OntoUML/ontouml-vp-plugin/releases/tag/0.5.3), with bounded support for localized text. Other exporter versions are not guaranteed. |
| **Output** | Domain-oriented RDF/OWL ontology; **RDF 1.1 Turtle** is the sole officially specified ontology serialization. |
| **Interfaces** | A source-installable Python library and CLI are available. Equivalent transformation behavior is the accepted contract; compatibility testing does not establish complete interface conformance. |

The [normative specification](https://github.com/pedropaulofb/ontouml-directkg/blob/80d792ee8e1022087f6b1943e9bc372dd327ff6b/documentation/specification/transformation-specification.md) defines mappings for:

- **Domain structure:** classes, generalizations, attributes, datatypes, binary relations, and applicable cardinality or generalization-set constraints.
- **Selected OntoUML semantics:** higher-order classification, enumerations, named inverse properties, and controlled material-relation property chains.
- **Mereology:** source-specific properties linked to generic `memberOf`, `subCollectionOf`, `subQuantityOf`, and `componentOf` properties in a reusable DirectKG vocabulary.
- **Identity and reporting:** generated IRIs, multilingual labels, configurable input-handling policies, diagnostics, outcomes, and provenance.

The design intentionally **does not perform general OntoUML semantic validation** or guarantee a particular OWL profile. It does not require gUFO or OntoUML-metamodel imports. Diagram layout, package organization, and custom `propertyAssignments` are outside the domain-graph output scope. [OWL profile conformance](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/reference/output.md#owl-profile-conformance)

## Explore the repository

| Resource | What it provides |
| --- | --- |
| [Current specification](https://github.com/pedropaulofb/ontouml-directkg/blob/80d792ee8e1022087f6b1943e9bc372dd327ff6b/documentation/specification/transformation-specification.md) | Authoritative requirements for mappings, controls, and intended behavior. |
| [Python implementation](https://github.com/pedropaulofb/ontouml-directkg/blob/main/src/ontouml_directkg/README.md) | Internal module organization and implementation entry points. |
| [Mereology vocabulary](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/latest/dkgm-vocabulary.ttl) | Current Turtle representation of the four generic mereological properties and their accepted generic chains; archived releases and PyLODE documentation are maintained under [`vocabulary/`](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/README.md). **Not** conversion output. |
| [Tests](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/README.md) and [coverage inventory](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/coverage.md) | Executable development tests, fixtures, requirements traceability, and documented observation boundaries. |
| [Open design issues](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/specification/open-design-issues.md) | Non-normative state record of design issues (zero open issues remain following the 2026-11-25 closures). |
| [Documentation structure](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/specification/documentation-structure.md) | Approved page organization and responsibilities; public website sources are under `documentation/site/`. |

## Getting started with the current repository

OntoUML DirectKG requires **Python 3.12 or later** (`requires-python = ">=3.12"`), with no upper installation bound. Compatibility has been verified with Python **3.12, 3.13 and 3.14** on Ubuntu 24.04 x64, Windows Server 2025 x64 and macOS 15 ARM64. Python 3.15 and later are not excluded by the installation metadata, but they and other OS versions or architectures remain unverified. Actual installation depends on dependency and environment compatibility.

Use a virtual environment. The source installation and example were verified with Python **3.12.14** against `25bf7b2259331d0c439fe0f79f826bae0218b8f7`:

```bash
git clone https://github.com/pedropaulofb/ontouml-directkg.git
cd ontouml-directkg
python -m pip install .
ontouml-directkg --version
```

Follow [Getting started](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/getting-started.md) for a complete conversion, [Python integration](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/guides/python.md) for a verified library example, and the [generated API reference](https://pedropaulofb.github.io/ontouml-directkg/reference/api/) for actual public signatures and result operations. Source installation does not establish availability on PyPI.

The [Python compatibility run](https://github.com/pedropaulofb/ontouml-directkg/actions/runs/47384494242) at [`0d3a102cb4cf869529bd59e916c3d6b145263a6b`](https://github.com/pedropaulofb/ontouml-directkg/commit/0d3a102cb4cf869529bd59e916c3d6b145263a6b) passed all nine jobs with RDFlib **7.6.0** and PyYAML **6.0.4**: 10,264 passing tests per environment, 92,376 passing test executions and zero failures in total. The earlier [compatibility run](https://github.com/pedropaulofb/ontouml-directkg/actions/runs/47297050311) recorded 92,286 passing executions at [`f113b3f416437a061b86adda1bb5648b26c9f25a`](https://github.com/pedropaulofb/ontouml-directkg/commit/f113b3f416437a061b86adda1bb5648b26c9f25a) with RDFlib 7.6.0 and PyYAML 6.0.3. These results establish compatibility of the tested revisions and environments, not complete converter conformance or verification of a future release. See the [test instructions](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/README.md#actual-invocation-binding) for the actual invocation and observation boundaries.

## Documentation and development

The current source of truth is the [consolidated specification](https://github.com/pedropaulofb/ontouml-directkg/blob/80d792ee8e1022087f6b1943e9bc372dd327ff6b/documentation/specification/transformation-specification.md), not the archived specifications or design-issues record. Baseline consolidated: **2026-12-02**; repository commit: `80d792ee8e1022087f6b1943e9bc372dd327ff6b`; source path: `documentation/specification/transformation-specification.md`. Accepted test expectations and verified production execution are separate evidence.

The [documentation website](https://w3id.org/directkg/docs) uses **Zensical**, with **mkdocstrings** generating the [Python API reference](https://pedropaulofb.github.io/ontouml-directkg/reference/api/) from public source objects and docstrings. Start with [Getting started](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/getting-started.md), [Semantics and limitations](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/concepts/semantics.md), [Input contract](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/reference/input.md), [Output contract](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/reference/output.md), and [Controls](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/reference/controls.md). [Examples](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/examples/index.md) provides a checked Catalog adaptation and illustrative Turtle excerpt. [Contributing](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/development/contributing.md) covers documentation maintenance, build/preview, and available development checks.

Available mapping pages cover [Classes and enumerations](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/mapping/classes.md), [Higher-order classification](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/mapping/higher-order.md), and [Attributes and datatypes](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/mapping/attributes-and-datatypes.md). Further mappings explain [Binary relations](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/mapping/relations.md), [Inverse properties](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/mapping/inverses.md), [Property features](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/mapping/property-features.md), [Derivations and material chains](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/mapping/derivations-and-chains.md), [Mereology and DKGM](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/mapping/mereology.md), and [Instantiation associations](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/mapping/instantiation.md). Shared references explain [Identifiers and naming](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/reference/identifiers.md) and [Labels, comments, and language](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/reference/text.md).

Guides explain the [CLI](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/guides/cli.md), [Python integration](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/guides/python.md), and [Metadata and provenance](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/guides/metadata-and-provenance.md). [Diagnostics and recovery](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/reference/diagnostics.md) covers accepted policies, outcomes, and diagnostic conditions. The bounded runnable examples are identified separately from these wider contracts.

Root `zensical.toml` owns the site configuration and navigation. `.github/workflows/docs.yml` builds public sources from `documentation/site/` into `site/` and includes the existing vocabulary publications. The vocabulary workflow calls this single publisher after preparing its artifacts. Internal specifications and prompts stay outside the public source root. GitHub Pages publication still depends on repository settings and a successful deployment; configured workflows alone do not establish a live website.

## Persistent identifiers

DirectKG registers persistent URLs under `https://w3id.org/directkg/` so its resource identifiers can remain stable when hosting destinations change. Useful entry points include:

- [Documentation](https://w3id.org/directkg/docs) — `https://w3id.org/directkg/docs`
- [Source repository](https://w3id.org/directkg/git) — `https://w3id.org/directkg/git`
- [Issue tracker](https://w3id.org/directkg/issues) — `https://w3id.org/directkg/issues`
- [Current DKGM ontology](https://w3id.org/directkg/vocab/dkgm) — `https://w3id.org/directkg/vocab/dkgm`
- [Turtle representation](https://w3id.org/directkg/vocab/dkgm/ttl) — `https://w3id.org/directkg/vocab/dkgm/ttl`

See [Persistent identifiers and redirects](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/reference/persistent-identifiers.md) for the **canonical inventory of all 15 redirect-rule families**, vocabulary term IRIs, HTTP behavior, version patterns, and examples. The [official W3ID configuration](https://github.com/perma-id/w3id.org/blob/master/ids/directkg/.htaccess) controls the redirects; registration does not guarantee published destinations. The available [DKGM vocabulary modes](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/mapping/mereology.md#vocabulary-delivery-modes) are `import` (default, using `https://w3id.org/directkg/vocab/dkgm`), `embed` (include the fixed core locally), and `none` (omit the import and generic chains but retain declarations of generic properties targeted by emitted bridges). The DKGM route migration was [merged upstream on 26 October 2026](https://github.com/perma-id/w3id.org/commit/51c4025f381ede8f543bc27bf9ff8b2f1feb6612); that integration does not by itself establish current HTTP availability.

## License

The repository includes the [Apache License 2.0](https://github.com/pedropaulofb/ontouml-directkg/blob/main/LICENSE). The [mereology vocabulary](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/latest/dkgm-vocabulary.ttl) separately declares **CC BY 4.0** in its RDF metadata.

## Authorship and independence

**[Pedro Paulo Favato Barcelos](https://w3id.org/pedropaulofb)** is the creator, author, and developer of OntoUML DirectKG. He developed the conceptual and technical design of the OntoUML-to-RDF/OWL transformation, including its semantic decisions and intended behavior. Profiles: [GitHub](https://github.com/pedropaulofb), [ORCID](https://orcid.org/0000-0003-2736-7817), and [LinkedIn](https://www.linkedin.com/in/pedro-paulo-favato-barcelos/).

The software implementation and technical documentation were created with substantial assistance from **OpenAI Codex through ChatGPT** and **Google Antigravity**, under his direction, supervision, and review. He retains responsibility for the transformation design, project decisions, and oversight of AI-assisted outputs.

The [agent workflow and active prompts](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/prompts/README.md) define Architect registration and independent review, parallel documentation/testing and their reviews, then test-informed implementation and its review. The Adviser operates independently. See [AI-assisted development and prompts](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/development/contributing.md#ai-assisted-development-and-prompts) for context.

OntoUML DirectKG is an independently developed and maintained open-source project for transforming OntoUML models into domain-oriented RDF/OWL ontologies. It is a personal contribution to the OntoUML community and is **not an official OntoUML project, tool, or implementation**. It is not sponsored, endorsed, or certified by the OntoUML maintainers.

### Citing OntoUML DirectKG

Use the root [`CITATION.cff`](https://github.com/pedropaulofb/ontouml-directkg/blob/main/CITATION.cff) file for structured software citation metadata. Cite the exact software version you used: check it with `ontouml-directkg --version` on the CLI, `ontouml_directkg.__version__` in the `ontouml_directkg` package, or `schema:softwareVersion` in generated transformation provenance when provenance is enabled. Because OntoUML DirectKG is currently under development and no numbered software release has been published yet, record the exact Git revision (commit hash, for example via `git rev-parse HEAD`) alongside the development version for reproducibility. For guidance on distinguishing the software project persistent identifier (PID) (`https://w3id.org/directkg/`), version-specific release PIDs (`https://w3id.org/directkg/releases/vX.Y.Z`, once published), and the mutable latest-release reference, see [Software project and release identifiers](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/reference/persistent-identifiers.md#software-project-and-release-identifiers).

Cite the DirectKG Mereology Vocabulary (DKGM Vocabulary) separately from the OntoUML DirectKG software: the vocabulary is independently versioned and licensed under CC BY 4.0. When citing the vocabulary, reference the specific version used (for example, `https://w3id.org/directkg/vocab/dkgm/0.1.4` for version 0.1.4) following the [DKGM Vocabulary citation instructions](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/README.md#citing-dkgm) and [vocabulary documentation](https://w3id.org/directkg/vocab/dkgm/docs).
