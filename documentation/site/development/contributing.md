# Contributing

Community contributions to OntoUML DirectKG are welcome. Use [GitHub Issues](https://github.com/pedropaulofb/ontouml-directkg/issues) to report problems, ask project-related questions, or suggest improvements, and [Pull Requests](https://github.com/pedropaulofb/ontouml-directkg/pulls) to contribute documentation, fixes, or new functionality. See the [complete contribution guide](https://github.com/pedropaulofb/ontouml-directkg/blob/28b05b60e725dab3366a8019deb031626d9ab22d/CONTRIBUTING.md) for practical guidance.

The software uses the [Apache License 2.0](https://github.com/pedropaulofb/ontouml-directkg/blob/28b05b60e725dab3366a8019deb031626d9ab22d/LICENSE). The [mereology vocabulary](https://github.com/pedropaulofb/ontouml-directkg/blob/28b05b60e725dab3366a8019deb031626d9ab22d/vocabulary/latest/dkgm-vocabulary.ttl) adopts the [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/) license.

OntoUML DirectKG is independently maintained as a personal side project. The maintainer welcomes constructive feedback and works to address issues, review contributions, and maintain and improve the project as time and resources permit. Response times and continuous support are not guaranteed.

The repository contains a development conversion library and CLI, documentation, the mereology vocabulary and its publication tools, and executable development tests. [Getting started](../getting-started.md) provides a source installation and bounded conversion of a downloadable example; this does not establish a published release or complete conformance. The checks below distinguish compatibility evidence, historical focused checks and test-observation boundaries.

## Contributing

Use the current accepted sources before changing a documented behavior:

| Source | Responsibility |
| --- | --- |
| [Current consolidated specification](https://github.com/pedropaulofb/ontouml-directkg/blob/80d792ee8e1022087f6b1943e9bc372dd327ff6b/documentation/specification/transformation-specification.md) | Authoritative product behavior, supported inputs, limitations, controls and documentation requirements; consolidated 2 December 2026. Retrieve the current accepted revision from GitHub for new work; individual pages retain their own consulted-baseline evidence. |
| [Approved documentation structure v2.0](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/specification/documentation-structure.md) | Public page inventory, paths, navigation, content ownership and writing/maintenance conventions. |
| [Test Suite Structure and Location Specification v2](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/specification/test-suite-structure.md) | Test organization and ownership, used with the [current test instructions](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/README.md). It does not determine product mappings or production architecture. |

Archived specifications, unresolved-decision records, prompts, and observed implementation behavior do not silently amend the accepted baseline. Bring a material conflict to the project owner with the exact passages and revision. Keep accepted intended behavior, verified functionality, and pending implementation-dependent guidance distinct.

## AI-assisted development and prompts

For human and AI responsibilities, see [Authorship and independence](../index.md#authorship-and-independence). The [current agent workflow and prompt index](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/prompts/README.md) links to the active role-specific instructions.

The Architect investigates owner-approved design and registers the specification and open issues in GitHub, preserving each replaced document in its archive. Architect Reviewer OK releases documentation and testing to run in parallel. Each engineer submits edits or a justified no-change result to its own reviewer. Implementation follows both reviewed outcomes and uses the accepted tests; its independent reviewer closes that stage. The Adviser is independent. Repository files are retrieved directly from GitHub; handoffs communicate decisions, scope, revisions and review evidence.

These files contain role instructions, not a complete development history or attribution of each artifact to a prompt revision. Superseded instructions remain in each role directory's archive/; they do not govern current work. Published commits alone do not establish reviewer acceptance.

## Documentation maintenance

Public sources live in `documentation/site/`. Internal specifications live in `documentation/specification/`, and AI workflow prompts live in `documentation/prompts/`. Both remain outside the website build root. Root `zensical.toml` owns navigation and the `site/` output directory. Keep generated HTML out of committed sources.

Update the existing content owner: [Controls](../reference/controls.md) for selectable behavior/defaults, [Diagnostics](../reference/diagnostics.md) for policies/outcomes, [CLI](../guides/cli.md) for exit codes, [Identifiers](../reference/identifiers.md) for identity, and the relevant mapping/metadata page for its transformation detail. Link from related pages rather than copying canonical tables or algorithms.

Preserve public paths and required section anchors. Use relative Markdown links between public pages and commit-pinned repository links for internal sources. Navigation must contain only pages that exist. Structural changes follow the approved structure's exception process.

When adopting a new consolidated baseline, verify the affected explanations, defaults, exceptions, examples, and links. Refresh their governing-rule notes with the consolidation date, full consulted SHA, and direct source-file link. Refresh the current-source links in this page and the README; retain valid historical citations on unaffected material.

Maintain one canonical [downloadable example pair](../examples/index.md#downloadable-pairs). Parse complete JSON, check declaration-ID uniqueness and reference resolution, and compare the chosen structures with the supported exporter contract. Parse Turtle and check its claimed mappings. State configuration, source provenance, adaptations, omitted content, and whether a converter actually produced it. An RDF parser pass alone does not validate DirectKG semantics or an OWL profile.

### Docstrings and API generation

Zensical builds the site; mkdocstrings and its Python handler are configured in `zensical.toml`, with source discovery under `src/`. [Getting started](../getting-started.md) supplies the bounded runnable path. The [Python API wrapper](../reference/api/index.md) selects actual exported conversion, result, diagnostic, delivery and exception objects and renders their signatures, fields and available docstrings during the build.

Keep curated directives tied to actual public objects as the package evolves, and keep usage narrative in the [Python guide](../guides/python.md). Correct source/docstring defects through separately authorized code work; do not hand-copy signatures, expose test helpers as the product API, or add unresolved imports to obtain an API page. Inspect rendered API content as part of documentation changes; a successful render does not establish runtime conformance.

### Build and preview

Run from the repository root in an isolated Python environment. The documentation workflow uses Python **3.12**; this is tooling evidence, not a supported production Python-version range. `requirements-docs.txt` pins documentation dependencies only.

```bash
python -m pip install -r requirements-docs.txt
python -m zensical build --clean --strict
```

For a local preview:

```bash
python -m zensical serve
```

Open the URL printed by the server and stop it with Ctrl+C. Inspect the changed pages, code blocks, navigation, anchors, and downloads. A successful build does not execute the converter or prove publication.

The [vocabulary publication workflow](https://github.com/pedropaulofb/ontouml-directkg/blob/9e52a66af43e39b374d0a642298b1117d12be4d8/.github/workflows/publish-vocabulary.yml) validates vocabulary artifacts and calls the [documentation workflow](https://github.com/pedropaulofb/ontouml-directkg/blob/9e52a66af43e39b374d0a642298b1117d12be4d8/.github/workflows/docs.yml). The latter builds Zensical, copies existing `vocabulary/latest/` and `vocabulary/versioned/` into `site/vocabulary/`, and uploads only `site/` before deployment. A standalone local Zensical command does not perform that additional asset-copy step. Verify the actual Actions run, uploaded artifact, and live routes when reporting publication.

## Verified development checks

The current development-test instructions provide these independent collection and fixture/RDF-helper checks:

```bash
python -m pip install -e . -r tests/requirements.txt
python -m pytest --rootdir=. --collect-only -q tests
python -m pytest --rootdir=. -q tests -k 'fixture_contract or rdf_helper'
```

Collection discovers tests; the selected fixture/helper checks exercise scaffolding and fixture integrity without certifying transformation behavior. Nine focused file-input cases also passed during the earlier documentation update at `25bf7b2259331d0c439fe0f79f826bae0218b8f7`; these are historical focused checks, not the compatibility matrix below.

The [successful Python compatibility run](https://github.com/pedropaulofb/ontouml-directkg/actions/runs/47384494242) at [`0d3a102cb4cf869529bd59e916c3d6b145263a6b`](https://github.com/pedropaulofb/ontouml-directkg/commit/0d3a102cb4cf869529bd59e916c3d6b145263a6b) passed all nine full-suite jobs (Python 3.12, 3.13 and 3.14 on Ubuntu 24.04 x64, Windows Server 2025 x64 and macOS 15 ARM64) with RDFlib 7.6.0 and PyYAML 6.0.4: 10,264 passing tests per environment and 92,376 passing executions in total, with zero failures. This evidence applies to the tested revision, environments and dependencies; it does not certify complete converter conformance or a future release.

The current [actual invocation binding](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/README.md#actual-invocation-binding) calls real Python conversion and CLI interfaces for scoped operations. Some legacy adapter operations remain unbound and some observation fields or semantic readers lack sufficient actual evidence. Missing observations must not be interpreted as empty or false converter results. Follow the [current test instructions](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/README.md) and [coverage inventory](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/coverage.md) for actual case ownership, pairings, review status, and remaining limits.

The publisher also runs the vocabulary unit checks:

```bash
python -m pip install -r vocabulary/scripts/requirements.txt
python -m unittest discover -s vocabulary/scripts/tests -v
```

See the [vocabulary maintenance instructions](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/README.md) before any vocabulary release work, including the narrowly scoped pre-release identity correction. The [default DKGM import](../mapping/mereology.md#import-and-vocabulary-identity) uses the fixed stable identity. Publication tests do not certify complete converter conformance or live resolution. DK-CONF-04 establishes no separate coverage threshold or detailed testing framework requirement.

---

Governing rules: §§2.2–2.3, 15; DOC-FRAMEWORK; DK-CONF-04; approved documentation structure §§8–12; baseline consolidated: **2026-12-02**; repository commit: `80d792ee8e1022087f6b1943e9bc372dd327ff6b`; source: [`documentation/specification/transformation-specification.md`](https://github.com/pedropaulofb/ontouml-directkg/blob/80d792ee8e1022087f6b1943e9bc372dd327ff6b/documentation/specification/transformation-specification.md). The previously recorded source installation, bounded conversion and nine focused integration checks used implementation revision `25bf7b2259331d0c439fe0f79f826bae0218b8f7`.
