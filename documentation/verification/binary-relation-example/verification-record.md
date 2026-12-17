# Internal verification record — Issue #27 inline binary-relation example

**Historical record.** The claims below describe the original #27 execution and its dependency-matched follow-up. Retrieve the [original captured files](https://github.com/pedropaulofb/ontouml-directkg/tree/916857900279956abebc956995d8aa3eac2bd8af/documentation/verification/binary-relation-example) from their publication revision. The [pre-release refresh](../pre-release-example-refresh/README.md) records the intervening development capture. The [v1.0.0 revalidation](../v1.0.0-example-revalidation/README.md) records the published-package execution at the current output paths.

**Date:** 2026-12-07  
**Assignment:** [Issue #27 — Add a verified binary-relation conversion example](https://github.com/pedropaulofb/ontouml-directkg/issues/27)  
**Approved scope revision:** [Issue #27 scope revision comment](https://github.com/pedropaulofb/ontouml-directkg/issues/27#issuecomment-7483015098)  
**Stage A dependency acceptance:** [Issue #9 Stage A completion comment](https://github.com/pedropaulofb/ontouml-directkg/issues/9#issuecomment-7485203050)  
**Public documentation target:** [`documentation/site/examples/index.md#ordinary-binary-relation`](https://github.com/pedropaulofb/ontouml-directkg/blob/916857900279956abebc956995d8aa3eac2bd8af/documentation/site/examples/index.md#ordinary-binary-relation) (cross-referenced from `documentation/site/mapping/relations.md#primary-direction-and-naming`)

This internal verification record resides outside `documentation/site/` so that exact Git revisions, reproducible execution evidence, complete captured outputs, and specification traceability remain preserved without cluttering the user-facing website (DC03, DC07, DC08, DC10).

## Authoritative baseline consulted

- **Transformation specification:** [`documentation/specification/transformation-specification.md`](https://github.com/pedropaulofb/ontouml-directkg/blob/22d1371f89c7152a89ccd9772ef92cf581834fc8/documentation/specification/transformation-specification.md) (Status: Consolidated normative baseline; Consolidated: `2026-12-02`; byte-identical to consolidation commit `80d792ee8e1022087f6b1943e9bc372dd327ff6b`).
- **Documentation structure specification:** [`documentation/specification/documentation-structure.md`](https://github.com/pedropaulofb/ontouml-directkg/blob/22d1371f89c7152a89ccd9772ef92cf581834fc8/documentation/specification/documentation-structure.md) (Stage A revision `22d1371f89c7152a89ccd9772ef92cf581834fc8`).

## Source model selection, fixture assessment, and licensing

Existing shared test fixtures were inspected for validity and public-documentation suitability before authoring the input:

- `tests/fixtures/shared/binary_relation/input.json`: Structurally valid under the `ontouml-vp-plugin` 0.5.3 input contract, but intentionally uses synthetic acronym-casing class names (`HTTPServer` `worksFor` `XMLNode`, with association-end roles `workers` and `employers`) and `null` cardinalities on both ends. It is therefore unsuitable verbatim for a reader-oriented domain example.
- `tests/fixtures/shared/core_model/input.json`: Contains a domain-coherent `Person` `worksFor` `Organization` relation, but also includes test-sentinel package naming (`ROOT_CONTAINER_SENTINEL`), unrelated attributes and datatypes (`age`, `note`, `address`, `Address`, `int`), and `null` cardinalities.

**Selected input:** [`input.json`](input.json) (SHA-256: `f5ba330d598f62c46fa1e4a590c9100ed379e75642fd5ddf1ab3fda0d15be0c5`).

- **Authorship and licensing:** Original minimal OntoUML model authored for OntoUML DirectKG under the repository's Apache License 2.0 (`LICENSE`). No third-party model or external license terms are incorporated.
- **Input-contract validity (`§3.2`, `§3.4`, `DK-GEN-06`, `DK-DIAG-03`, `DK-DIAG-05`, `DK-DIAG-06`):**
  - Follows the `ontouml-vp-plugin` 0.5.3 `Project` / `Package` / `Class` / `Relation` / `Property` JSON structure with no unknown fields or arbitrary schema-only extensions.
  - Contains 7 declarations with unique, nonempty UTF-8 string IDs: `employment_project` (`Project`), `employment_root` (`Package`), `cls_person` (`Class`, `kind`), `cls_organization` (`Class`, `category`), `rel_works_for` (`Relation`, `material`), `end_employee` (`Property`, source end), and `end_employer` (`Property`, target end).
  - All `propertyType` references resolve locally (`cls_person`, `cls_organization`).
  - Association `properties` is a 2-element array of `Property` objects with valid explicit multiplicities (`"1..*"` on source end `end_employee`, `"0..1"` on target end `end_employer`).
  - Verified clean under `--input-policy strict --stereotype-policy require-known` (exit code `0`, outcome `completed`, zero warnings, zero errors).

## Execution environment and reproducible CLI invocation

| Field | Recorded value |
| --- | --- |
| Software distribution | `ontouml-directkg` |
| Reported CLI version (`--version`) | `0.0.0.dev1` |
| Exact execution revision | `22d1371f89c7152a89ccd9772ef92cf581834fc8` |
| Execution date | `2026-12-07` |
| Python version | `3.12.16` |
| RDFlib version | `7.6.0` |
| PyYAML version | `6.0.3` |

**Historical note:** The table above preserves the original Issue #27 verification run executed at `22d1371f89c7152a89ccd9772ef92cf581834fc8` (published at `916857900279956abebc956995d8aa3eac2bd8af`), which ran with `PyYAML 6.0.3`. See [Follow-up verification with exact declared runtime dependencies](#follow-up-verification-with-exact-declared-runtime-dependencies) below for the re-verification using the exact declared runtime dependencies (`rdflib==7.6.0`, `PyYAML==6.0.4`).

### Reproducible CLI invocation

Run from the repository root with an installed `ontouml-directkg` environment (or with `PYTHONPATH=src python -m ontouml_directkg ...`), choosing output and diagnostics paths that do not overwrite the input file:

```bash
python -m ontouml_directkg \
  documentation/verification/binary-relation-example/input.json \
  --output /tmp/binary-relation-output.ttl \
  --base-iri https://example.org/employment# \
  --provenance none \
  --diagnostics-file /tmp/binary-relation-diagnostics.json
```

For the recorded capture stored alongside this file, `--output` targeted `documentation/verification/binary-relation-example/output.ttl` and `--diagnostics-file` targeted `documentation/verification/binary-relation-example/diagnostics.json`.

### Effective configuration

| Control | Effective value | Source |
| --- | --- | --- |
| `--base-iri` | `https://example.org/employment#` | Explicit |
| `--ontology-version-iri` | Not supplied | Default |
| `--iri-strategy` | `name` | Default |
| `--input-policy` | `tolerant` | Default |
| `--stereotype-policy` | `allow-custom` | Default |
| `--inverse-properties` | `all` | Default |
| `--no-stereotype-relation-naming` | Not supplied (stereotype naming enabled) | Default |
| `--relation-labels` | `source-only` | Default |
| `--material-property-chains` | `none` | Default |
| `--dkgm-vocabulary` | `import` | Default |
| `--language` | Not supplied (no override) | Default |
| `--omit-identifiers` | Not supplied (RD-28 annotations enabled) | Default |
| `--metadata-file` | Not supplied | Default |
| `--provenance` | `none` | Explicit |
| `--diagnostics-file` | Explicit JSON report path | Explicit |
| `--console-level` | `info` | Default |

## Observed outcome, artifacts, and diagnostics

- **CLI exit code:** `0`
- **Transformation outcome:** `completed`
- **Captured Turtle output:** [`output.ttl`](https://github.com/pedropaulofb/ontouml-directkg/blob/916857900279956abebc956995d8aa3eac2bd8af/documentation/verification/binary-relation-example/output.ttl) (SHA-256: `9d800bbea7eb138815de5d4dbc765815fb506e1871b1199b8a7381b1ba3c53ef`; parsed cleanly with RDFlib 7.6.0; **36 triples**)
- **Captured JSON diagnostics report:** [`diagnostics.json`](https://github.com/pedropaulofb/ontouml-directkg/blob/916857900279956abebc956995d8aa3eac2bd8af/documentation/verification/binary-relation-example/diagnostics.json) (SHA-256: `1a0b0a9ee31f0b66f2126d6a7366be2cf8b23f6619692e0a3b292ceedd54378d`; **3 `INFO` diagnostics**, **0 `WARNING`**, **0 `ERROR`**)

Observed console output:

```text
[INFO] ABSTRACTNESS_ANNOTATION: Explicit isAbstract=false is preserved as an annotation; its meaning is not additionally enforced through OWL logical constraints. Class and annotation retained. Sources: Class cls_person at $.model.contents[0]
[INFO] ABSTRACTNESS_ANNOTATION: Explicit isAbstract=false is preserved as an annotation; its meaning is not additionally enforced through OWL logical constraints. Class and annotation retained. Sources: Class cls_organization at $.model.contents[1]
[INFO] ABSTRACTNESS_ANNOTATION: Explicit isAbstract=false is preserved as an annotation; its meaning is not additionally enforced through OWL logical constraints. Primary property and comment retained. Sources: Relation rel_works_for at $.model.contents[2]
Transformation outcome: completed
```

## Parsed RDF verification against `transformation-specification.md`

Every triple in the parsed 36-triple RDF graph from `output.ttl` was verified programmatically with RDFlib 7.6.0 against the accepted normative baseline:

| Graph content | Triple count | Governing rules | Included in public excerpt? |
| --- | ---: | --- | --- |
| Ontology header (`<https://example.org/employment> a owl:Ontology`, `rdfs:label "Employment Model"`, `owl:imports <https://w3id.org/directkg/vocab/dkgm>`) | 3 | `DK-IRI-01`, `DK-GEN-04`, `DK-GEN-08`, `DK-LBL-02` | Omitted (explicitly noted) |
| `:Person` class declaration, `rdfs:label "Person"`, `dcterms:identifier "cls_person"`, and target-end restriction (`rdfs:subClassOf [ a owl:Restriction ; owl:onProperty :worksFor ; owl:maxCardinality "1"^^xsd:nonNegativeInteger ]`) | 7 | `DK-CLS-01`, `DK-IRI-02`, `DK-IRI-03`, `DK-IRI-09`, `DK-LBL-02`, `DK-REL-10`, `DK-REL-11` | Yes |
| `:Organization` class declaration, `rdfs:label "Organization"`, `dcterms:identifier "cls_organization"`, and source-end restriction (`rdfs:subClassOf [ a owl:Restriction ; owl:onProperty :employee ; owl:minCardinality "1"^^xsd:nonNegativeInteger ]`) | 7 | `DK-CLS-01`, `DK-IRI-02`, `DK-IRI-03`, `DK-IRI-09`, `DK-LBL-02`, `DK-REL-09`, `DK-REL-10`, `DK-REL-11`, `DK-REL-12` | Yes |
| `:worksFor` primary property (`owl:ObjectProperty`, `rdfs:label "worksFor"`, `dcterms:identifier "end_employer"`, `rdfs:domain :Person`, `rdfs:range :Organization`) | 5 | `DK-REL-01`, `DK-REL-02`, `DK-GEN-03`, `DK-IRI-06`, `DK-IRI-09`, `DK-LBL-01`, `DK-LBL-02` | Yes |
| `:employee` named inverse property (`owl:ObjectProperty`, `rdfs:label "employee"`, `dcterms:identifier "end_employee"`, `rdfs:domain :Organization`, `rdfs:range :Person`, single directed `owl:inverseOf :worksFor`) | 6 | `DK-INV-01`, `DK-INV-02`, `DK-INV-03`, `DK-INV-04`, `DK-INV-05`, `DK-GEN-03`, `DK-IRI-06`, `DK-IRI-09`, `DK-LBL-02` | Yes |
| Explicit `isAbstract: false` and `isDerived: false` comment annotations on `:Person` (2), `:Organization` (2), and `:worksFor` (4, including source and target ends) | 8 | `DK-CLS-01` (RD-19), `DK-GEN-05` (RD-20), `DK-DIAG-15`, `DK-DIAG-16` | Omitted (explicitly noted) |
| **Total** | **36** | | **25 included / 11 omitted** |

Additional verification assertions confirmed:

1. **Directed inverse (`DK-INV-04`):** `(:employee, owl:inverseOf, :worksFor)` is present; the redundant reciprocal triple `(:worksFor, owl:inverseOf, :employee)` is absent.
2. **Diagnostics (`DK-DIAG-04`, `DK-DIAG-15`, `DK-DIAG-16`):** Exactly three `INFO` diagnostics with code `ABSTRACTNESS_ANNOTATION` are produced (for `cls_person`, `cls_organization`, and `rel_works_for`); explicit `isDerived: false` produces comments without an `INFO` diagnostic; zero warnings and zero errors occur.
3. **Strict-policy check:** Re-running the CLI with `--input-policy strict --stereotype-policy require-known` produced exit code `0`, an RDF-isomorphic 36-triple graph, and an identical JSON diagnostics report.
4. **Disabled-inverse check:** Re-running the CLI with `--inverse-properties none` produced exit code `0`, omitted `:employee`, and replaced `owl:onProperty :employee` on `:Organization`'s `owl:minCardinality` restriction with an anonymous `[ owl:inverseOf :worksFor ]` expression (`DK-REL-09`, `DK-INV-04`).
5. **Public excerpt fidelity:** The 25-triple inline Turtle code block in [`documentation/site/examples/index.md#ordinary-binary-relation`](https://github.com/pedropaulofb/ontouml-directkg/blob/916857900279956abebc956995d8aa3eac2bd8af/documentation/site/examples/index.md#ordinary-binary-relation) parses cleanly with RDFlib 7.6.0 and is an exact subgraph of the parsed 36-triple `output.ttl` (modulo blank-node relabeling).

## Follow-up verification with exact declared runtime dependencies

**Trigger and scope:** Owner-authorized narrowly scoped follow-up verification for [Issue #27](https://github.com/pedropaulofb/ontouml-directkg/issues/27) because the initial recorded run above used `PyYAML 6.0.3`, whereas `pyproject.toml` declares `dependencies = ["rdflib==7.6.0", "PyYAML==6.0.4"]`.

### Follow-up execution environment

| Field | Recorded value |
| --- | --- |
| Software distribution | `ontouml-directkg` (executed from repository `src/` via `PYTHONPATH`) |
| Reported CLI version (`--version`) | `0.0.0.dev1` (matches `pyproject.toml`) |
| Exact execution revision | `916857900279956abebc956995d8aa3eac2bd8af` (`src/` and `pyproject.toml` unchanged from `22d1371f89c7152a89ccd9772ef92cf581834fc8`) |
| Execution date | `2026-12-07` |
| Python version | `3.12.16` |
| RDFlib version | `7.6.0` (matches `pyproject.toml`: `rdflib==7.6.0`) |
| PyYAML version | `6.0.4` (matches `pyproject.toml`: `PyYAML==6.0.4`) |

Active versions were verified directly via Python `importlib.metadata` against `pyproject.toml`.

### Follow-up checks and observed results

All applicable CLI conversions and programmatic RDF verification checks were repeated against [`input.json`](input.json) (SHA-256: `f5ba330d598f62c46fa1e4a590c9100ed379e75642fd5ddf1ab3fda0d15be0c5`) into temporary output files and compared against the committed artifacts published at `916857900279956abebc956995d8aa3eac2bd8af`:

1. **Default conversion** (same CLI invocation and effective configuration recorded above):
   - Exit code: `0`; transformation outcome: `completed` (`stdout`: `Transformation outcome: completed`; `stderr`: the same three `[INFO] ABSTRACTNESS_ANNOTATION` lines for `cls_person`, `cls_organization`, and `rel_works_for`).
   - Generated Turtle output: **byte-identical** (SHA-256: `9d800bbea7eb138815de5d4dbc765815fb506e1871b1199b8a7381b1ba3c53ef`) and **RDF-isomorphic** (36 triples, parsed with RDFlib 7.6.0) to committed [`output.ttl`](https://github.com/pedropaulofb/ontouml-directkg/blob/916857900279956abebc956995d8aa3eac2bd8af/documentation/verification/binary-relation-example/output.ttl).
   - Generated JSON diagnostics report: **byte-identical** (SHA-256: `1a0b0a9ee31f0b66f2126d6a7366be2cf8b23f6619692e0a3b292ceedd54378d`; 3 `INFO`, 0 `WARNING`, 0 `ERROR`) to committed [`diagnostics.json`](https://github.com/pedropaulofb/ontouml-directkg/blob/916857900279956abebc956995d8aa3eac2bd8af/documentation/verification/binary-relation-example/diagnostics.json).
2. **Strict-policy check** (`--input-policy strict --stereotype-policy require-known`):
   - Exit code: `0`; outcome: `completed`.
   - Generated Turtle output: **byte-identical** (SHA-256: `9d800bbea7eb138815de5d4dbc765815fb506e1871b1199b8a7381b1ba3c53ef`) and **RDF-isomorphic** (36 triples) to committed [`output.ttl`](https://github.com/pedropaulofb/ontouml-directkg/blob/916857900279956abebc956995d8aa3eac2bd8af/documentation/verification/binary-relation-example/output.ttl).
   - Generated JSON diagnostics report: **byte-identical** (SHA-256: `1a0b0a9ee31f0b66f2126d6a7366be2cf8b23f6619692e0a3b292ceedd54378d`) to committed [`diagnostics.json`](https://github.com/pedropaulofb/ontouml-directkg/blob/916857900279956abebc956995d8aa3eac2bd8af/documentation/verification/binary-relation-example/diagnostics.json).
3. **Disabled-inverse check** (`--inverse-properties none`):
   - Exit code: `0`; outcome: `completed`.
   - Generated Turtle output: 31-triple graph (SHA-256: `c2de2c8437c869b65fa3e38b42752e2e411089f7497a2fb643189fef890792f8`), omitting `:employee` and replacing `owl:onProperty :employee` on `:Organization`'s `owl:minCardinality` restriction with `[ owl:inverseOf :worksFor ]` (`DK-REL-09`, `DK-INV-04`).
   - Generated JSON diagnostics report: **byte-identical** to committed [`diagnostics.json`](https://github.com/pedropaulofb/ontouml-directkg/blob/916857900279956abebc956995d8aa3eac2bd8af/documentation/verification/binary-relation-example/diagnostics.json).
4. **Normative assertions and public excerpt fidelity:**
   - Directed inverse confirmed (`(:employee, owl:inverseOf, :worksFor)` present; reciprocal triple absent under `DK-INV-04`).
   - Exact diagnostic set confirmed (3 `INFO` `ABSTRACTNESS_ANNOTATION` entries for `cls_person`, `cls_organization`, and `rel_works_for`; 0 `WARNING`; 0 `ERROR`).
   - Public excerpt fidelity confirmed: the 25-triple inline Turtle code block in [`documentation/site/examples/index.md#ordinary-binary-relation`](https://github.com/pedropaulofb/ontouml-directkg/blob/916857900279956abebc956995d8aa3eac2bd8af/documentation/site/examples/index.md#ordinary-binary-relation) parses cleanly with RDFlib 7.6.0 and is an exact subgraph (modulo blank-node relabeling) of the verified 36-triple graph (omitting only the 3 ontology-header triples and 8 `rdfs:comment` triples).

### Follow-up disposition

Re-running with the exact declared runtime dependencies (`rdflib==7.6.0`, `PyYAML==6.0.4`) produced byte-identical and RDF-isomorphic outputs and diagnostics. Therefore, [`output.ttl`](https://github.com/pedropaulofb/ontouml-directkg/blob/916857900279956abebc956995d8aa3eac2bd8af/documentation/verification/binary-relation-example/output.ttl), [`diagnostics.json`](https://github.com/pedropaulofb/ontouml-directkg/blob/916857900279956abebc956995d8aa3eac2bd8af/documentation/verification/binary-relation-example/diagnostics.json), and the public documentation (`documentation/site/examples/index.md` and `documentation/site/mapping/relations.md`) require no factual correction and remain unchanged.
