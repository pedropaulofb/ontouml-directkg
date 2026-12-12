# Contributing

Help improve OntoUML DirectKG by reporting bugs, suggesting improvements, or contributing documentation and code. Check the [issue tracker](https://w3id.org/directkg/issues) before opening a new issue. Include the version, a minimal input when you can share it, steps to reproduce the problem, and the expected and actual results.

## Contributing

Keep [pull requests](https://github.com/pedropaulofb/ontouml-directkg/pulls) focused. Explain the change, link the relevant issue, and report the checks you ran. See the [repository contribution guide](https://github.com/pedropaulofb/ontouml-directkg/blob/main/CONTRIBUTING.md) for contribution and licensing information.

| Source | What it covers |
| --- | --- |
| [Transformation specification](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/specification/transformation-specification.md) | Supported inputs, transformation behavior, controls, and limitations |
| [Documentation structure](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/specification/documentation-structure.md) | Page responsibilities, navigation, and writing conventions |
| [Test suite structure](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/specification/test-suite-structure.md) | Test organization and ownership |

<span id="ai-assisted-development-and-prompts"></span>

## AI-assisted development

OpenAI Codex through ChatGPT and Google Antigravity assisted with the implementation and documentation under the author's direction and review. See [Authorship and independence](../index.md#authorship-and-independence).

## Documentation maintenance

Edit public pages in `documentation/site/`. Use `zensical.toml` to locate existing navigation entries. Keep generated HTML out of commits.

Update the page that owns the topic. Use [Configuration options](../reference/controls.md) for selectable values and defaults, [Diagnostics and recovery](../reference/diagnostics.md) for policy and outcome behavior, and the [Command-line interface](../guides/cli.md) for exit codes. Link to the owning section from related pages. Use relative Markdown links within the site, registered persistent identifiers for project resources, and maintained `main` links for specific repository files. Preserve public paths and stable section anchors.

Use concise, labeled fragments for ordinary illustrations. Keep the [introductory download pair](../examples/index.md#downloadable-pairs) runnable and link to [canonical result packages](../examples/index.md#real-world-ontoumlufo-catalog-examples) for complete model evaluations. Check JSON declarations and references against the exporter contract, parse Turtle, and distinguish illustrations from captured output. Retain source attribution and licensing. Keep exact source and execution evidence in the repository's internal records.

### Docstrings and API generation

Zensical uses mkdocstrings to generate the [Python API reference](../reference/api/index.md) from exported objects in `src/`. Check that directives resolve to public objects, keep usage examples in the [Python library](../guides/python.md), and inspect generated signatures and links after a build.

### Build and preview

From the repository root, activate an isolated Python environment and run the strict build.

```bash
python -m pip install -r requirements-docs.txt
python -m zensical build --clean --strict
```

Preview the built pages locally.

```bash
python -m zensical serve
```

Open the printed URL. Check navigation, anchors, images, downloads, and rendered API content. Stop the local server with Ctrl+C. The [documentation workflow](https://github.com/pedropaulofb/ontouml-directkg/blob/main/.github/workflows/docs.yml) also copies the published vocabulary assets into the site before deployment.

## Verified development checks

Python 3.12, 3.13, and 3.14 have been tested on Ubuntu 24.04 x64, Windows Server 2025 x64, and macOS 15 ARM64 with RDFlib 7.6.0 and PyYAML 6.0.4. See [Installation status](../getting-started.md#installation-status) for the installation requirement and unverified environments.

Follow the [test instructions](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/README.md) to set up the development suite. From the repository root, use collection to check that tests are discoverable and the focused selection to check fixture integrity and RDF helpers.

```bash
python -m pip install -e . -r tests/requirements.txt
python -m pytest --rootdir=. --collect-only -q tests
python -m pytest --rootdir=. -q tests -k 'fixture_contract or rdf_helper'
```

The [test adapter](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/README.md#actual-invocation-binding) invokes the real CLI and Python interfaces for the operations it supports. Treat unavailable observations as unknown. Use the [coverage inventory](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/coverage.md) to identify verified cases and remaining boundaries.

For changes to the DirectKG Mereology Vocabulary (DKGM Vocabulary), consult the [vocabulary maintenance guide](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/README.md) and run its unit checks.

```bash
python -m pip install -r vocabulary/scripts/requirements.txt
python -m unittest discover -s vocabulary/scripts/tests -v
```
