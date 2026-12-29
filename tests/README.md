# DirectKG executable development tests

This suite exercises the DirectKG Python library and command-line interface (CLI), including transformation behavior, diagnostics, metadata, provenance and artifact delivery. It also contains independent fixture and test-helper checks.

## Authoritative references

- [Current transformation specification](../documentation/specification/transformation-specification.md): normative behavior and acceptance criteria.
- [Test Suite Structure and Location Specification](../documentation/specification/test-suite-structure.md): test placement, fixture conventions, shared support boundaries and traceability requirements.
- [Coverage inventory](coverage.md): exact behavioral baseline revisions, accepted decision and wave references, rule-to-test mappings, pytest node/parameter IDs, fixture pairings, review status and recorded execution evidence.
- [Agent workflow](../documentation/prompts/README.md): assignment and independent review procedures.

Use the current authoritative specification and applicable accepted decisions for new work. The inventory records traceability, not line coverage or proof that all implemented tests pass. Historical validation results apply to the revisions and scopes recorded there.

## Run from the repository root

Create and activate a virtual environment with the Python version you want to test. [pyproject.toml](../pyproject.toml) declares Python 3.12 as the installation minimum. Install the package and pinned test dependencies as CI does. Use `-e .` in place of `.` for an editable development installation.

```bash
python -m pip install . -r tests/requirements.txt
python -m pip check
ontouml-directkg --version
```

Collect the suite, run the independent fixture/helper and vocabulary-resource checks, or run the full suite:

```bash
python -m pytest --rootdir=. --collect-only -q tests
python -m pytest --rootdir=. -q tests -k 'fixture_contract or rdf_helper or existing_mereology_vocabulary'
python -m pytest --rootdir=. -q tests --tb=short
```

For a focused run, replace `tests` with a repository-relative module path or pytest node ID listed in [coverage.md](coverage.md), retaining `--rootdir=.`. Invocation from inside a test subdirectory is not supported. No standalone pytest configuration is currently tracked; dependencies are declared in [requirements.txt](requirements.txt) and the project configuration.

To execute the release-tooling regression tests ([`tests/transformation/test_release_metadata.py`](transformation/test_release_metadata.py), [`tests/transformation/test_release_publish.py`](transformation/test_release_publish.py), and [`tests/transformation/test_release_verify.py`](transformation/test_release_verify.py)), install the isolated release-tooling dependencies in a separate virtual environment (keeping them out of `pyproject.toml` and `tests/requirements.txt`):

```bash
python -m pip install . -r tests/requirements.txt -r scripts/requirements-release.txt
python -m pytest --rootdir=. -q tests/transformation/test_release_metadata.py tests/transformation/test_release_publish.py tests/transformation/test_release_verify.py --tb=short
```

Within [`tests/transformation/test_release_verify.py`](transformation/test_release_verify.py), deterministic offline unit/contract tests and the dependency-intensive end-to-end distribution build/install/transformation test are cleanly selectable for `CI-REL-TEST` and local runs without extra pytest configuration:

```bash
# Deterministic offline unit/contract checks only (zero network, no full distribution builds):
python -m pytest --rootdir=. -q tests/transformation/test_release_verify.py -k 'not e2e' --tb=short

# Isolated end-to-end distribution build, clean-venv install, API/CLI/RDF/DKGM & bundle check:
python -m pytest --rootdir=. -q tests/transformation/test_release_verify.py -k 'e2e' --tb=short
```

When the isolated release-tooling dependencies from `scripts/requirements-release.txt` are absent—including in the converter-only nine-job compatibility workflow—`tests/transformation/test_release_metadata.py`, `tests/transformation/test_release_publish.py`, and `tests/transformation/test_release_verify.py` collect deterministically and skip cleanly without affecting converter or CLI test execution. Specifically:
- `tests/transformation/test_release_metadata.py` requires `cffconvert`, `jsonschema`, `packaging`, and `ruamel.yaml` (offline).
- `tests/transformation/test_release_publish.py` requires `packaging` and `requests` (plus `PyYAML` from `tests/requirements.txt` and `git` and `bash` on `PATH`), uses only local disposable repositories, synthetic artifacts, loopback HTTP simulations, and offline execution of `.github/workflows/publish-release.yml` pre-setup guards, and does not require `build`, `twine`, `readme-renderer`, or `comrak` (offline).
- `tests/transformation/test_release_verify.py` requires `build`, `comrak`, `packaging`, `readme-renderer[md]`, and `twine` (plus `rdflib`, `PyYAML`, `pytest`, and `git` on `PATH`). Its deterministic checks (`-k 'not e2e'`) are strictly offline; its single end-to-end check (`-k 'e2e'`) executes `python -m build --sdist --wheel` and clean-venv `pip install` (requiring package acquisition of `setuptools>=77`, `rdflib==7.6.0`, and `PyYAML==6.0.4` from PyPI or an environment-configured local wheelhouse such as `PIP_FIND_LINKS`/`PIP_NO_INDEX`, distinct from publication-service interaction). No release-tooling test ever mutates maintained files, creates public tags, or performs publication.

Collection and independent fixture/helper checks do not certify production transformation behavior. The full suite includes test-first expectations and partial integration bindings; do not assume a passing full suite from historical results or successful focused runs.

## Compatibility testing in GitHub Actions

The [Python compatibility workflow](../.github/workflows/test-compatibility.yml) evaluates pull requests targeting `main` and pushes to `main` with a lightweight relevance job. It runs the full nine-job matrix unless the job successfully determines that the entire change set consists only of known irrelevant documentation, example and verification artifacts, documentation dependencies, branding assets, or generated vocabulary HTML. Package inputs (including the root README and license), source code, tests and fixtures, relevant vocabulary resources, workflows, unknown changes, and uncertain comparisons require the matrix. Manual dispatch and Dependabot pull requests always run all nine jobs. The relevance job records why the matrix runs or skips. Dependabot automated approval and merge additionally require a successful compatibility pull-request run for the exact current head, with all nine jobs successful in the same latest run attempt. If a partial rerun does not provide complete matrix evidence, rerun all jobs before automated integration.

Each runner uses a clean environment and logs the interpreter version, platform and resolved dependencies. The pinned direct dependencies are shared with local execution. Runner images, Python patch versions and transitive dependencies can change between runs.

A skipped matrix is not compatibility evidence. The software release gate G03 requires a successful `push` or `workflow_dispatch` run for the exact release-source commit, with all nine jobs and their required steps successful. If an automatic run skips the matrix, manually run **Python compatibility** on the exact candidate ref before publication and verify that the run's head SHA equals the candidate SHA and all nine jobs succeeded.

| GitHub-hosted runner | Architecture | Python versions assessed |
| --- | --- | --- |
| Ubuntu 24.04 | x64 | 3.12, 3.13, 3.14 |
| Windows Server 2025 | x64 | 3.12, 3.13, 3.14 |
| macOS 15 | ARM64 | 3.12, 3.13, 3.14 |

Review the individual job outcomes in [GitHub Actions](https://github.com/pedropaulofb/ontouml-directkg/actions/workflows/test-compatibility.yml). A green job provides evidence for its runner, interpreter, dependencies and commit. Each job reports its own outcome even if another combination fails. Python 3.15 is evaluated outside this matrix and remains experimental for DirectKG. Other runner images and architectures are unverified by this workflow.

## Test organization

| Location | Responsibility |
| --- | --- |
| [transformation/](transformation/) | Topical transformation and public Python-library tests. |
| [cli/](cli/) | CLI process-interface and CLI artifact-delivery tests. |
| [conftest.py](conftest.py) | Shared pytest fixtures and invocation wiring. |
| [support/](support/) | Shared fixture loading, RDF comparison, invocation adaptation and DKGM assertions. |
| [fixtures/transformation/](fixtures/transformation/) | Versioned topic-owned input and expectation bundles. |
| [fixtures/shared/](fixtures/shared/) | Canonical data reused across topics or interfaces. |

Follow the placement and pairing rules in the structure specification. Use absolute `tests.support` imports. Select exact input, metadata and expectation paths explicitly in tests and the inventory, including cross-bundle pairings. Promote reused data to the canonical shared location rather than duplicating it.

Stored RDF expectations may be partial graphs or specialized patterns; they are not necessarily complete conversion outputs. Compare actual RDF evidence according to the accepted test design, without substituting inferred or expected results. Keep runtime mutations and generated artifacts in pytest-managed temporary locations; never overwrite versioned fixtures during execution.

Vocabulary-resource checks read existing [vocabulary artifacts](../vocabulary/) without modifying them. The vocabulary's current and versioned representations are maintained separately from test fixtures.

**Justified topical extension (`release_metadata`, per structure specification §10):** [`tests/transformation/test_release_metadata.py`](transformation/test_release_metadata.py) with fixture topic `release_metadata` (`tests/fixtures/transformation/release_metadata/registered_w3id_routes/w3id_directkg.htaccess`) provides permanent regression coverage for `scripts/release_metadata.py` under accepted REL-02 (#16) / WP04 / WP06 requirements. Release-source metadata synchronization and validation do not fit the ten OntoUML transformation topics or DirectKG CLI invocation in `tests/cli/test_cli.py`; adding a topical module under `tests/transformation/` preserves the single `tests/` suite root, transformation/CLI separation, fixture pairing conventions, and shared-support boundary without requiring a structural revision. All cases operate on disposable temporary copies and never mutate maintained files, create public tags, or perform network publication.

**Justified topical extension (`release_publish`, per structure specification §10):** [`tests/transformation/test_release_publish.py`](transformation/test_release_publish.py) (no stored fixtures; uses deterministic disposable git repositories, synthetic release bundles, loopback HTTP simulations, and offline `bash` execution of workflow pre-setup steps) provides permanent regression coverage for all ten subcommands of `scripts/release_publish.py`, static workflow contracts, and D89-01 (#89) cache-mode, triggering-event checkout, provenance, and single-producer identity guards for `.github/workflows/publish-release.yml` under accepted REL-02 (#16) / WP04 / WP06 and Issue #89 WP2 (D89-01, R2-N5) requirements. Coordinated publication, recovery, and workflow-contract/provenance checks do not fit the ten OntoUML transformation topics or DirectKG CLI tests; placing them in `tests/transformation/test_release_publish.py` alongside `test_release_metadata.py` preserves the single `tests/` layout, dependency isolation, and shared-support boundary without structural revision. All cases remain strictly local and never mutate maintained files, create public tags, or contact external publication services.

**Justified topical extension (`release_verify`, per structure specification §10):** [`tests/transformation/test_release_verify.py`](transformation/test_release_verify.py) (no stored fixtures; uses deterministic disposable repositories, synthetic wheel/sdist archives, and one isolated disposable tagged release candidate) provides permanent regression coverage for `scripts/release_verify.py` under accepted REL-02 (#16) / WP04 / WP05 (including F1/F2) / WP06 (G02/G05/G06/G07/G08/G09) / WP07 requirements. Distribution construction, archive integrity, strict Twine and rendered Markdown validation, clean-venv installation, and retained release-bundle verification do not fit the ten OntoUML transformation topics or DirectKG CLI tests; placing them in `tests/transformation/test_release_verify.py` alongside `test_release_metadata.py` and `test_release_publish.py` preserves the single `tests/` layout, dependency isolation, and shared-support boundary without structural revision. Deterministic checks run strictly offline; the single end-to-end check runs inside isolated temporary virtual environments and never mutates maintained files, creates public tags, or contacts external publication services.

## Actual invocation binding

[tests/support/invocation.py](support/invocation.py) is the implementation-dependent test-side boundary. Its protocol, observation classes and normalized diagnostic facts are not production API requirements.

- **Python:** the adapter calls the actual public `ontouml_directkg.convert(source, **options)` with a source file, retains the native result and reads its ontology, outcome, diagnostics, `sidecar_writes` profiling, and available RDF provenance/configuration/comment observations (`read_rdf_provenance`, `relation_end_comment_meanings`, and `generated_comment_meanings`). Omitted controls remain omitted; the semantic `stereotype_relation_naming` option maps to the native negative control. For C13 metadata-file failure tests, the test-side native-only observation bypasses semantic diagnostic classification and reads all actual records through `report_content`; the normalized diagnostic snapshot is explicitly unavailable.
- **CLI:** the adapter runs the real `sys.executable -m ontouml_directkg` subprocess in `workdir` (with mapped options, literal relative or absolute paths, and literal `extra_args`), retaining actual command, exit status, stdout/stderr, delivered ontology/sidecar RDF provenance/configuration observations (`read_rdf_provenance`, resolving relative output/diagnostics paths against `workdir` on host-side reads), and the available output/report evidence (including `external_metadata_output` on non-delivery-faulted no-report runs when an output graph is delivered). CLI observations must not be manufactured by a second Python conversion.
- **Serialization and delivery:** the adapter calls the actual public result serializers, file-delivery and diagnostic-export operations for supported targets; it reads actual JSON reports and RDF artifacts.
- **Controls and faults:** public control inspection uses the actual Python signature, CLI parser and native validation. Fault directives are test-side only and are bound to selected real implementation or I/O operations (including `Fault("metadata", "read", path)` raising path-scoped `PermissionError(errno.EACCES, ...)` at `metadata.read_metadata`'s `Path.read_bytes` call for Python conversion and CLI subprocesses independently or combined with CLI `Fault("diagnostics", "write", ...)`, and `Fault("transformation", "emit_metadata")` raising `ValueError` at `conversion.emit_metadata` to isolate non-parser `ValueError` internal-failure boundaries).

Bindings are partial. The legacy adapter methods `has_relation_cardinality_control` and `has_local_value_restriction_control` remain unbound; other limitations include unsupported fault combinations, `Fault("optional_enrichment", "enrich")` (retired from `provenance._artifact_location` under #54 because automatically generated local filesystem artifact locations are now prohibited and no other optional enrichment operation is bound), `Fault("diagnostics", "create", ...)` (consolidated into `"write"` under C4/C8), non-conversion CLI invocations that neither start conversion nor trigger native parser rejection, selected existing-destination scenarios and observation fields or semantic readers without sufficient actual evidence (including unbound legacy CLI `process.console` `.kind`, CLI `Observation.operations`, CLI `Observation.delivery_failures`, and legacy `Observation` fields retained under `_BoundFieldsOnly` such as `comments`, `flag_semantic_output`, `mereology_import`, `restricted_to_output`, `relation_label_origin_output`, `relation_completeness_output`, `inverse_omission_reports`, `unrepresented_connector_output`, `comparative_semantic_output`, and `discarded_instantiation_output`; C9-B remediated tests read actual RDF graphs, `generated_comment_meanings`, `read_rdf_provenance`, `report_content`, `cli_report_content`, and `diagnostic_mirror_records`, with `COMPARATIVE_NAMING` and `UNSUPPORTED_COMPARATIVE_DERIVATION` bound in `_DIAGNOSTIC_KINDS`). Consult the current adapter and relevant inventory entries for the exact supported scope. Unbound operations and unread observation fields raise `ImplementationUnavailable`; never treat missing evidence as an empty or false observation.

Preserve raw diagnostic events, locators, multiplicity and actual observed facts. Do not fabricate observations, implement transformation mappings in the adapter, suppress failures with new skips/xfails, or derive outcomes from expectations. Most graph-focused tests use the shared `run` fixture, which supplies a base IRI and `provenance=none` unless overridden; other controls remain absent unless explicitly selected.

## Maintaining the suite

Choose topical ownership by the behavior under test. When adding, changing or moving tests, maintain stable pytest node/parameter IDs where possible and update the exact rule references, fixture paths and approved decision provenance in [coverage.md](coverage.md). Record the same applicable rule IDs in the test function's `Rules:` docstring line. Follow the governing structure specification for justified structural exceptions and record any required exception here.

The [pre-cleanup README at the inspected revision](https://github.com/pedropaulofb/ontouml-directkg/blob/b128225b6e04490861c8332a5b46c3f5e45e5d12/tests/README.md) preserves the former historical development and review notes for audit purposes; it is not current operational guidance.
