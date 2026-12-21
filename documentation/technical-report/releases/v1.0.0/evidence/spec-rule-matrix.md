# Specification Rule Matrix, Interfaces, and Module Inventory (`v1.0.0`)

| Field | Value |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-P2-EVIDENCE` |
| **Evidence Revision** | `ev-r3` *(corrected `ConversionResult.deliver` annotation note and 22-module total line count to `3,983`; base `plan-r2` at `2b7536f39bf3081980b046ed68fea026143ba1a8`)* |
| **Software Baseline** | Tag `v1.0.0` → full commit SHA `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5` *(verified via `git rev-parse v1.0.0^{}`)* |
| **Normative Spec Source** | `documentation/specification/transformation-specification.md` at `v1.0.0` (`Consolidated: 2026-12-14`, 3,869 lines, 554,628 bytes, Git blob `1525dcb45bb5582733a3a5791cb5a170d570949c`, SHA-256 `b08947826fcfda3048ccf8a735589758d1f7e3d097cee59714fdf7978bc47b58`) |
| **Open Design Issues Ledger** | `documentation/specification/open-design-issues.md` at `v1.0.0` (9,091 bytes, Git blob `146678e026ff1414562817ce7aa002c75735cc17`, SHA-256 `b6fd99b15575272bbf1f9550be783d00c805efe252198d8f2a9a89ea05b3dbdd`) |
| **Scope Note** | All code, CLI, API, and W3ID extractions below are pinned strictly to tag `v1.0.0` (`git show v1.0.0:...`). Zero changes exist in `src/`, `vocabulary/`, `transformation-specification.md`, or `open-design-issues.md` between `v1.0.0` and `4b4efe111f7f27c8350855c6d67a04e752df38a0`. |

---

## 1. Specification Sections and Complete `DK-*` Rule-Family Inventory

Verified programmatically across `documentation/specification/transformation-specification.md` (`v1.0.0`, blob `1525dcb45bb5582733a3a5791cb5a170d570949c`). The document contains **16 top-level numbered sections (`§1`–`§16`)** and **113 uniquely numbered rule headings** across **13 rule families**. **Zero numbering gaps** exist within any family; every family runs contiguously from `01` through its maximum index. Non-normative rationale, examples, and explanatory notes appear inside rule subsections and are explicitly marked in the specification.

### 1.1 Rule-Family Summary Table

| Family | Spec Sec. | Line Span (First Heading–Next Sec.) | Exact Count | Exact Rule IDs | Numbering Gaps? | Primary Implementation Module(s) (`src/ontouml_directkg/`) |
| --- | --- | --- | ---: | --- | --- | --- |
| `DK-GEN` | §5 | L265–L680 | 12 | `DK-GEN-01`–`DK-GEN-12` | None | `conversion.py`, `dkgm.py`, `metadata.py`, `provenance.py`, `annotations.py`, `generalizations.py`, `source.py` |
| `DK-CLS` | §6 | L683–L959 | 11 | `DK-CLS-01`–`DK-CLS-11` | None | `classifiers.py`, `generalizations.py`, `enumerations.py` |
| `DK-HO` | §7 | L962–L1047 | 4 | `DK-HO-01`–`DK-HO-04` | None | `generalizations.py` |
| `DK-ATT` | §8 | L1050–L1140 | 4 | `DK-ATT-01`–`DK-ATT-04` | None | `properties.py`, `multiplicity.py` |
| `DK-DAT` | §8 | L1141–L1255 | 5 | `DK-DAT-01`–`DK-DAT-05` | None | `datatypes.py`, `properties.py` |
| `DK-PROP` | §9 | L1258–L1436 | 6 | `DK-PROP-01`–`DK-PROP-06` | None | `properties.py`, `identity.py`, `annotations.py` |
| `DK-LBL` | §9 | L1437–L1595 | 2 | `DK-LBL-01`–`DK-LBL-02` | None | `annotations.py`, `relations.py`, `identity.py` |
| `DK-REL` | §10 | L1598–L2422 | 20 | `DK-REL-01`–`DK-REL-20` | None | `relations.py`, `relation_axioms.py`, `chains.py`, `multiplicity.py`, `generalizations.py` |
| `DK-INV` | §11 | L2427–L2632 | 12 | `DK-INV-01`–`DK-INV-12` | None | `inverses.py`, `relations.py`, `generalizations.py` |
| `DK-INS` | §12 | L2635–L2670 | 3 | `DK-INS-01`–`DK-INS-03` | None | `relations.py`, `diagnostics.py` |
| `DK-IRI` | §13 | L2673–L2981 | 10 | `DK-IRI-01`–`DK-IRI-10` | None | `identity.py`, `classifiers.py`, `enumerations.py`, `relations.py`, `inverses.py` |
| `DK-DIAG` | §14 | L2984–L3684 | 19 | `DK-DIAG-01`–`DK-DIAG-19` | None | `diagnostics.py`, `conversion.py`, `delivery.py`, `source.py`, `cli.py` |
| `DK-CONF` | §16 | L3839–L3869 | 5 | `DK-CONF-01`–`DK-CONF-05` | None | Cross-cutting (`conversion.py`, `identity.py`, `inverses.py`, `provenance.py`) |
| **Total** | **§§5–14, 16** | **L263–L3869** | **113** | — | **None** | **22 `.py` modules** |

*Additional top-level sections without `DK-*` headings:* §1 Document purpose and authority (L7), §2 Project overview (L15; incl. §2.1 Related approaches, §2.2 Implementation form, §2.3 Documentation framework `DOC-FRAMEWORK`), §3 Scope, goals, and principles (L40; incl. §3.1 6 Goals, §3.2 Input scope, §3.3 Output scope, §3.4 Semantic validation boundary), §4 Terminology (L234), and §15 Configuration, CLI, and Python library API (L3685–L3836).

### 1.2 Complete Rule Heading Index (`113` Rules)

- **`DK-GEN` (12):** `01` Domain resources (L265); `02` Explicit source structures (L271); `03` Property domains and ranges (L279); `04` Reusable DirectKG mereology vocabulary and import (`RD-17`/`RD-25`/`RD-05`, L305); `05` Comment preservation of derived status (`RD-20`, option C, L352); `06` Omission of package organization and diagrammatic presentation (`RD-31`/`RD-32`, L383); `07` Recognized omission of custom property assignments (`RD-30`, L412); `08` Project name on the generated ontology (`RD-05`/`RD-27`, L424); `09` External descriptive metadata (`RD-05`/`RD-27`/`ODI-CONTROLS`, L436); `10` Transformation provenance (`RD-05`/`RD-27`/`ODI-CONTROLS`, L514); `11` Automatically generated metadata and external vocabularies (`RD-05`/`RD-27`/`ODI-CONTROLS`, L627); `12` Generalization-set membership identity (`RD-02`/`RD-13`, L651).
- **`DK-CLS` (11):** `01` Domain classes (L683); `02` Class generalization (L729); `03` Ultimate-sortal disjointness (`ODI-DISJOINT`, L739 — exact set: `collective, kind, mode, quality, quantity, relator, type`); `04` Cross-group disjointness (`ODI-DISJOINT`, L749 — 4 groups, pairwise `owl:disjointWith` only, MUST NOT use `owl:AllDisjointClasses`); `05` Classifier order (L768 — `"*"` → `"OntoUML classifier order: orderless (*)."@en`, string `S` → `"OntoUML classifier order: S."@en`, non-null non-string → structural error); `06` Pairwise disjointness for class generalization sets (`RD-13`, L794); `07` Coverage of complete class generalization sets (`RD-13`, L817); `08` Complete singleton class generalization sets (`RD-13`, L853); `09` Partial recovery of class generalization-set constraints (`RD-13`/`RD-02`, L877); `10` Enumeration representation (`RD-09`, L891); `11` Enumeration value sources and closure recovery (`RD-09`, L925).
- **`DK-HO` (4):** `01` OWL 2 punning (L962); `02` Ordinary categorizer rule (L976); `03` Powertype extension (L982); `04` No higher-order reconciliation or validation (L995).
- **`DK-ATT` (4):** `01` Attribute property kind (`RD-02`, L1050); `02` Necessary conditions (L1102); `03` Explicit attribute multiplicity (L1106); `04` No redundant local value-type restrictions (`ODI-VALUE-RESTRICTIONS`, L1129).
- **`DK-DAT` (5):** `01` Visual Paradigm built-ins (L1141); `02` Primitive normalization and registry (L1165); `03` Untyped attributes (L1223); `04` Visual Paradigm `void` (L1229); `05` Custom datatypes (L1246).
- **`DK-PROP` (6):** `01` Distinct property identity (L1258); `02` Name-based owner/source qualification (L1268); `03` UML property subsetting and redefinition (`RD-14`/`RD-02`, L1304); `04` Comments for read-only and aggregation metadata (`RD-24`/`RD-25`, L1350); `05` Comments for ordered attributes and relation ends (`RD-23`, L1383); `06` Comments for `begin` and `end` property stereotypes (`RD-18`, L1402).
- **`DK-LBL` (2):** `01` Source labels and configurable primary-relation labels (`RD-26`/`ODI-CONTROLS`, L1437); `02` Source descriptions and language resolution (`RD-27`/`ODI-CONTROLS`, L1490 — `dcterms:description`; lexical tag regex `^[a-zA-Z]+(?:-[a-zA-Z0-9]+)*$`, not full BCP 47 validator; provider/caller precondition C1 cites RFC 5646 §§2.1, 2.2.9).
- **`DK-REL` (20):** `01` Eligible ordinary relation (`RD-02`, L1598); `02` Forward name precedence (L1850); `03` Synthesized endpoint name (L1874); `04` Stereotype-derived names (L1886); `05` Material relation naming (L1971); `06` Relation naming diagnostics (L1989); `07` Material-property-chain modes and construction (`RD-17`/`ODI-CONTROLS`, L1997); `08` Transformation-time use of material derivations (`RD-16`/`RD-17`, L2097); `09` Property selection for reverse-side cardinality restrictions (`RD-11`, L2132); `10` Relation-cardinality restriction forms (`RD-11`/`#59`, L2148); `11` Direction and finite numeric relation-cardinality mapping (`RD-11`, L2200); `12` Unbounded relation-end multiplicities (`RD-11`, L2231); `13` Explicit null relation-end cardinalities (`RD-11`/`DK-ATT-03`, L2252); `14` Direct mapping of relation generalization (`RD-12`/`RD-02`, L2264); `15` Disjointness of relation specializations and generated inverses (`RD-13`/`RD-02`, L2288); `16` Completeness limitation for multi-member relation generalization sets (`RD-13`, L2322); `17` Binary relations with relation-valued endpoints (`RD-16`/`RD-17`, L2338); `18` Quality-grounded comparative derivations (`RD-17`/`RD-02`, L2352); `19` Source-specific mereological properties (`RD-17`/`RD-25`, L2362); `20` Complete singleton relation generalization sets (`RD-13`/`RD-02`, L2389).
- **`DK-INV` (12):** `01` Generation modes (`ODI-CONTROLS`, L2427); `02` Eligibility (L2444); `03` Inverse direction, domain, and range (L2464); `04` Explicit `owl:inverseOf` (L2470); `05` Inverse-facing role and label (L2482); `06` Name-strategy structural fallback (L2497); `07` Source-backed precedence (L2511); `08` Secondary name-strategy collisions (L2529); `09` ID-strategy inverse IRI (L2581); `10` Stability and diagnostics (L2587); `11` Multilingual scope (L2597); `12` Explicit specialization of generated named inverses (`RD-12`, L2603).
- **`DK-INS` (3):** `01` Canonical representation (L2635); `02` Deliberately discarded association data (L2647); `03` No reconciliation (L2667).
- **`DK-IRI` (10):** `01` Base IRI (L2673 — placeholder `https://example.org/directkg#`, C11 rejects exact derived ontology IRI `https://w3id.org/directkg/vocab/dkgm`); `02` Strategies (L2755); `03` Name normalization (L2773); `04` Unusable and unnamed names (`ODI-IRI`, option A, L2796); `05` Source ID escaping (L2841); `06` ID basis for relation-derived properties (L2856); `07` Ordinary name collision groups (L2869); `08` Enumeration value identity, IRIs, and labels (`RD-09`, L2889); `09` Source-ID annotations (`RD-28`/`ODI-CONTROLS`, L2913); `10` Deterministic multilingual naming (`RD-27`, option C, L2955).
- **`DK-DIAG` (19):** `01` Established diagnostics (L2984); `02` Semantically questionable input (L3110); `03` Failed relations (L3118); `04` Diagnostic format and persistent delivery (`RD-04`/`ODI-CONTROLS`, L3140 — shared JSON report contract + 8-code stable core); `05` Configurable input handling policies (`RD-02`/`RD-04`, L3296); `06` Stereotype acceptance policy (`RD-03`, L3481); `07` Material-property-chain compatibility notice (`RD-17`/`ODI-CONTROLS`, L3508); `08` Intentional non-representation of material derivations (`RD-16`/`RD-17`, L3520); `09` Missing cardinality field (`RD-11`/`RD-02`, L3528); `10` Partial recovery of untranslatable multiplicity bounds (`RD-11`/`RD-02`, L3540); `11` Cardinality syntax and limited lexical normalization (`RD-11`/`RD-02`, L3565); `12` Empty generalization sets (`RD-13`/`RD-02`, L3594); `13` Enumeration value-list input handling (`RD-09`/`RD-02`, L3620); `14` INFO for singleton completeness (`RD-13`, L3640); `15` INFO for abstractness comment preservation (`RD-19`, L3652); `16` INFO for derived-status annotations (`RD-20`, option C, L3658); `17` INFO for extensionality annotations (`RD-21`, L3665); `18` INFO for ordering declarations (`RD-23`, L3671); `19` Unresolved project/high-level language assignment (`RD-27`, L3677).
- **`DK-CONF` (5):** `01` Determinism (L3839); `02` Identity preservation (L3845); `03` Strategy separation (L3853); `04` Testing boundary (L3857); `05` Compatibility of repeated-label treatment (`#68`, L3861 — non-binding future evolution note; no control added in `v1.0.0`; if future minor release changes default, must retain `v1.0.0` treatment as explicit CLI and Python option).

### 1.3 Stable First-Release Diagnostic Core (`DK-DIAG-04`, L3215–L3228)

Only these **eight** identifier strings carry a normative `v1.0.0` stability guarantee; all other diagnostic `code` values must be nonempty strings but remain implementation-defined / unguaranteed:

1. `PLACEHOLDER_BASE` — No base IRI supplied; placeholder `https://example.org/directkg#` used (`DK-IRI-01`).
2. `UNPROCESSABLE_DOCUMENT` — Cannot read/parse source JSON or unsupported root (`§3.2`, `DK-DIAG-05`).
3. `DUPLICATE_SOURCE_ID` — Distinct declarations share an ID within `§3.4` scope (always fatal, including `best-effort`).
4. `UNKNOWN_INFORMATION` — Unrecognized non-stereotype input information (`DK-DIAG-05`), excluding recognized intentional omissions.
5. `REQUIRED_PROVENANCE` — Cannot construct required transformation provenance (`DK-GEN-10`).
6. `INTERNAL_TRANSFORMATION_FAILURE` — Reportable unexpected internal error after conversion starts through result construction (`DK-DIAG-05`).
7. `ONTOLOGY_DELIVERY` — Post-conversion main-ontology delivery failure before main write completes (`DK-DIAG-04`).
8. `SIDECAR_DELIVERY` — Post-ontology provenance-sidecar delivery failure after main ontology write succeeds (`DK-GEN-10`).

---

## 2. Exact CLI Flags, Choices, Defaults, Parity Mapping, and Exit Codes (`v1.0.0`)

Verified against `src/ontouml_directkg/cli.py` (234 lines), `src/ontouml_directkg/conversion.py` (`convert()` signature at L81), `src/ontouml_directkg/dkgm.py` (`DKGM_MODES = ("import", "embed", "none")`), and `documentation/specification/transformation-specification.md` §15.

`build_parser()` sets `prog="ontouml-directkg"` and `allow_abbrev=False`.

| CLI Flag | Type / Action | Choices | Default | Equivalent `convert()` Parameter & Default | Notes |
| --- | --- | --- | --- | --- | --- |
| `input` (positional) | `Path` | — | required | `source: str \| os.PathLike[str]` | File-only contract (`§3.2`; raw `bytes` rejected) |
| `-o`, `--output` | `Path` | — | required | `result.deliver(destination)` | Complete ontology output path; explicit delivery |
| `--version` | `action="version"` | — | `1.0.0` | `ontouml_directkg.__version__` (`"1.0.0"`) | From `provenance.SOFTWARE_VERSION` |
| `--base-iri` | `str` | — | `None` → `https://example.org/directkg#` | `base_iri: str \| None = None` | Appends `#` unless ending in `#` or `/`; C11 rejects derived `https://w3id.org/directkg/vocab/dkgm` |
| `--ontology-version-iri` | `str` (`IRI`) | — | `None` | `ontology_version_iri: str \| None = None` | Absolute IRI emitted as `owl:versionIRI` |
| `--iri-strategy` | `str` | `name`, `id` | `name` | `iri_strategy: str = "name"` | — |
| `--input-policy` | `str` | `strict`, `tolerant`, `best-effort` | `tolerant` | `input_policy: str = "tolerant"` | — |
| `--stereotype-policy` | `str` | `require-known`, `allow-missing`, `allow-custom` | `allow-custom` | `stereotype_policy: str = "allow-custom"` | Policy rejection aborts independently of `--input-policy` |
| `--inverse-properties` | `str` | `all`, `informed`, `named`, `none` | `all` | `inverse_properties: str = "all"` | Anonymous inverses may still occur in restrictions |
| `--no-stereotype-relation-naming` | `action="store_true"` | boolean | `False` | `no_stereotype_relation_naming: bool = False` | Disables stereotype-derived relation naming |
| `--relation-labels` | `str` | `source-only`, `generated` | `source-only` | `relation_labels: str = "source-only"` | — |
| `--material-property-chains` | `str` | `none`, `omit-conflicting-constraints`, `preserve-conflicting-constraints` | `none` | `material_property_chains: str = "none"` | Preserving conflicts may violate OWL 2 DL |
| `--dkgm-vocabulary` | `str` | `import`, `embed`, `none` | `import` | `dkgm_vocabulary: str = "import"` | From `DKGM_MODES` |
| `--language` | `str` | — | `None` | `language: str \| None = None` | Overrides language tag for supported source-authored text |
| `--omit-identifiers` | `action="store_true"` | boolean | `False` | `omit_identifiers: bool = False` | Suppresses `dcterms:identifier` under `name`; no-op under `id` |
| `--metadata-file` | `Path` | — | `None` | `metadata_file: str \| os.PathLike[str] \| None = None` | Explicit path; filename must be `metadata.yaml` |
| `--provenance` | `str` | `none`, `embedded`, `sidecar` | `embedded` | `provenance: str = "embedded"` | `sidecar` writes `<output-stem>.provenance.ttl` |
| `--diagnostics-file` | `Path` | — | `None` | `result.export_diagnostics(destination)` | CLI-only flag; Python uses explicit method |
| `--console-level` | `str` | `info`, `warning`, `error` | `info` | *(CLI-only presentation)* | Filters `stderr` only; never filters collected/exported diagnostics |

*Note:* Total CLI options excluding `-h`/`--help` = **1 positional + 18 optional flags** (16 conversion/delivery flags + `--version` + `--console-level`).

### 2.1 CLI Exit Codes (`0`–`7`, Spec §15 & `cli.py`)

| Code | Meaning / Condition | Precedence Notes |
| ---: | --- | --- |
| `0` | Outcome `completed`, requested output delivery succeeds | `INFO`/`WARNING` alone never cause nonzero exit |
| `1` | Outcome `completed-with-errors`, requested output delivery succeeds | Does not suppress eligible ontology output |
| `2` | Invalid CLI invocation or pre-conversion configuration rejection (e.g., bad IRI, C11, `--metadata-file` basename `!= metadata.yaml`, invocation-time `--diagnostics-file` alias) | No conversion starts; no outcome or report produced |
| `3` | Outcome `aborted` (policy abort, `DUPLICATE_SOURCE_ID`, `INTERNAL_TRANSFORMATION_FAILURE`, `REQUIRED_PROVENANCE` incl. late sidecar construction) | Overridden by `4` if diagnostics export fails |
| `4` | Failure to serialize, create, or write requested `--diagnostics-file` (incl. export-time aliasing) | Highest delivery precedence over `0`, `1`, `3`, `5`, `6`; console-only failures MUST NOT trigger `4` |
| `5` | Post-ontology provenance-sidecar delivery failure (after main ontology write succeeds) | Overridden by `4` and `6`; takes precedence over `0`, `1` |
| `6` | Post-conversion ontology-file delivery failure before main ontology write completes | Overridden by `4`; takes precedence over `0`, `1`, `5` |
| `7` | Residual fallback exclusively for reportable unexpected runtime failures unclassifiable under `0`–`6` | Excludes console-only failures; creates no fourth outcome |

---

## 3. Exact Python Public API Signatures & Exports (`v1.0.0`)

From `src/ontouml_directkg/__init__.py` (`__all__` has **9 exported symbols**):
- `convert` (from `conversion.py`)
- `ConversionResult` (from `conversion.py`)
- `Diagnostic` (from `diagnostics.py`)
- `DiagnosticsExportError` (from `diagnostics.py`)
- `SourceLocation` (from `diagnostics.py`)
- `ConfigurationError` (from `identity.py`)
- `DeliveryFailure` (from `delivery.py`)
- `DeliveryResult` (from `delivery.py`)
- `__version__` (alias of `provenance.SOFTWARE_VERSION`, value `"1.0.0"`)

*Note:* `len(__all__) == 9` (`__version__` included in `__all__`).

### 3.1 Signatures (Verified via AST Parsing at `v1.0.0`)

- **`convert(source: str | os.PathLike[str], *, base_iri: str | None = None, iri_strategy: str = 'name', input_policy: str = 'tolerant', stereotype_policy: str = 'allow-custom', language: str | None = None, omit_identifiers: bool = False, inverse_properties: str = 'all', no_stereotype_relation_naming: bool = False, relation_labels: str = 'source-only', material_property_chains: str = 'none', provenance: str = 'embedded', metadata_file: str | os.PathLike[str] | None = None, ontology_version_iri: str | None = None, dkgm_vocabulary: str = 'import') -> ConversionResult`** (`conversion.py:L81`)
- **`class ConversionResult`** (`conversion.py:L29`):
  - Fields: `ontology: Graph | None`, `outcome: Outcome`, `diagnostics: tuple[Diagnostic, ...]`, `provenance: Graph | None`, `provenance_mode: str` (plus private `_provenance_record: ProvenanceRecord | None`)
  - Methods: `to_turtle(self) -> str`, `to_provenance_turtle(self) -> str`, `deliver(self, destination: str | os.PathLike)` *(no return-type annotation in source at `conversion.py:L59`; returns `DeliveryResult` at runtime via `delivery.deliver()`)*, `export_diagnostics(self, destination: str | os.PathLike) -> Path`
- **`class SourceLocation`** (`diagnostics.py:L21`): `path: str`, `identifier: str | None`, `element_type: str | None`
- **`class Diagnostic`** (`diagnostics.py:L30`): `severity: Severity`, `code: str`, `message: str`, `effect: str`, `sources: tuple[SourceLocation, ...]`, `generated_iri: str | None`
- **`class DiagnosticsExportError`** (`diagnostics.py:L45`): Exception raised when explicit diagnostics JSON export fails.
- **`class ConfigurationError`** (`identity.py:L34`): Exception raised for invalid pre-conversion configuration (incl. C11).
- **`class DeliveryFailure`** (`delivery.py:L17`): `kind: str`, `destination: Path`, `cause: Exception`, `old_file_not_updated: bool | None`, method `reason(self) -> str`
- **`class DeliveryResult`** (`delivery.py:L29`): `conversion: 'ConversionResult'`, `ontology_path: Path | None`, `provenance_path: Path | None`, `failures: tuple[DeliveryFailure, ...]`, method `successful(self) -> bool`

---

## 4. Complete Package Module Layout (`22` `.py` Files at `v1.0.0`)

Verified via `git ls-tree --name-only -r v1.0.0 src/ontouml_directkg/` + `src/ontouml_directkg/README.md` + AST line counts & module docstrings:

| # | Module (`src/ontouml_directkg/`) | Lines | Verified Role (Informative, per `src/ontouml_directkg/README.md` & Module Docstring) |
| ---: | --- | ---: | --- |
| 1 | `__init__.py` | 17 | Public Python interface and `__all__` exports (9 symbols incl. `__version__`) |
| 2 | `__main__.py` | 5 | Module execution entry point (`python -m ontouml_directkg`) |
| 3 | `annotations.py` | 139 | Source-authored textual annotations and language handling |
| 4 | `chains.py` | 192 | Material grounding chains and associated constraint handling |
| 5 | `classifiers.py` | 199 | Local class identity allocation, declarations, annotations, stereotype disjointness |
| 6 | `cli.py` | 234 | Command-line argument parsing, alias checks, exit-code mapping (`0`–`7`), console output |
| 7 | `conversion.py` | 316 | Conversion orchestration and `ConversionResult` construction |
| 8 | `datatypes.py` | 38 | Primitive datatype recognition and registry lookup (`DK-DAT-01–02/04–05`) |
| 9 | `delivery.py` | 110 | Explicit artifact delivery and `DeliveryFailure` / `DeliveryResult` handling |
| 10 | `diagnostics.py` | 87 | Diagnostic collection, outcomes, and shared CLI/Python JSON export (`DK-DIAG-04`) |
| 11 | `dkgm.py` | 43 | DKGM vocabulary integration and `import`/`embed`/`none` delivery modes (`DK-GEN-04`) |
| 12 | `enumerations.py` | 96 | Explicit enumeration values, closure, and inequality (`DK-CLS-10–11`) |
| 13 | `generalizations.py` | 444 | Class/relation generalizations, set constraints, and categorizer punning |
| 14 | `identity.py` | 191 | IRI syntax validation, lexical normalization, source-ID escaping, `ConfigurationError` |
| 15 | `inverses.py` | 79 | Generated named inverse properties and identity handling (`DK-INV`) |
| 16 | `metadata.py` | 84 | Explicit `metadata.yaml` parsing restricted to `DK-GEN-09`'s seven fields (`dcterms:title`, `mod:acronym`, `dcterms:contributor`, `dcat:keyword`, `dcterms:source`, `dcat:landingPage`, `dcterms:license`) |
| 17 | `multiplicity.py` | 133 | Attribute/end multiplicity parsing and cardinality restrictions (`DK-ATT`/`DK-REL`/`DK-DIAG`) |
| 18 | `properties.py` | 340 | Classifier-owned attributes and explicit UML property-inclusion references (`DK-PROP-03`) |
| 19 | `provenance.py` | 118 | Execution provenance, 17 entity declarations, SHA-256 digests, config YAML (`DK-GEN-10`) |
| 20 | `relation_axioms.py` | 67 | RD-17's five additional relation-specific axioms, gated after constraint policies |
| 21 | `relations.py` | 552 | Ordinary binary relations and transformation-time connector recognition |
| 22 | `source.py` | 499 | Bounded VP-plugin `0.5.3` ingestion, declaration identity, and reference lookup |

*Total Python source size:* **3,983 lines** across 22 modules. Dependencies in `pyproject.toml`: Python `>=3.12`, `rdflib==7.6.0`, `PyYAML==6.0.4`. Console script: `ontouml-directkg = "ontouml_directkg.cli:main"`.

---

## 5. Exact W3ID Redirect-Rule Families (`v1.0.0`)

From `documentation/site/reference/persistent-identifiers.md` at `v1.0.0` (15 redirect-rule families under `https://w3id.org/directkg`, mirroring external authority `perma-id/w3id.org/ids/directkg/.htaccess`). Note: **configured behavior only** — live HTTP resolution was NOT executed during this Phase 2 audit.

Abbreviations: `SITE` = `https://pedropaulofb.github.io/ontouml-directkg`, `REPO` = `https://github.com/pedropaulofb/ontouml-directkg`.

**Project & distribution (7 families):**
1. `/` → `SITE/` (`302`)
2. `/docs` → `SITE/` (`302`)
3. `/git` → `REPO` (`302`)
4. `/issues` → `REPO/issues` (`302`)
5. `/pypi` → `https://pypi.org/project/ontouml-directkg/` (`302`)
6. `/releases/latest` → `REPO/releases/latest` (`302`, mutable)
7. `/releases/vX.Y.Z` → `REPO/releases/tag/vX.Y.Z` (`302`, version-specific)

**Vocabulary & representation (8 families):**
8. `/vocab/dkgm` → `SITE/vocabulary/latest/index.html` or `.../dkgm-vocabulary.ttl` (`303`; Turtle when `Accept` contains substring `text/turtle`, case-insensitive; no `q=` ranking)
9. `/vocab/dkgm/ttl` → `SITE/vocabulary/latest/dkgm-vocabulary.ttl` (`302`)
10. `/vocab/dkgm/docs` → `SITE/vocabulary/latest/index.html` (`302`)
11. `/vocab/dkgm/spec` → `SITE/vocabulary/latest/index.html` (`302`, HTML alias)
12. `/vocab/dkgm/X.Y.Z` → `SITE/vocabulary/versioned/dkgm-vocabulary-vX.Y.Z.html` or `.../dkgm-vocabulary-vX.Y.Z.ttl` (`303`, no `v` prefix)
13. `/vocab/dkgm/X.Y.Z/ttl` → `SITE/vocabulary/versioned/dkgm-vocabulary-vX.Y.Z.ttl` (`302`)
14. `/vocab/dkgm/X.Y.Z/docs` → `SITE/vocabulary/versioned/dkgm-vocabulary-vX.Y.Z.html` (`302`)
15. `/vocab/dkgm/X.Y.Z/spec` → `SITE/vocabulary/versioned/dkgm-vocabulary-vX.Y.Z.html` (`302`)

---

## 6. `open-design-issues.md` Closure Summary & Doc Drift Note (`v1.0.0`)

- **Status (`open-design-issues.md`, blob `146678e026ff1414562817ce7aa002c75735cc17`):** **Zero unresolved design issues remain open** following the `2026-11-25` closures of `RD-02` and `RD-04` (Decision 1 and Decision 2) and the `2026-11-21` bounded historical reconciliation of `RD-27`.
- Detailed dated research snapshots (incl. `ODI-IRI`, `RD-02`, `RD-04`, `ODI-INSTANCES`) are archived at `documentation/specification/archive/open-design-issues-20261125T154603Z.md`.
- **Minor documented metadata drift observed at `v1.0.0`:** `documentation/specification/documentation-structure.md` (v2.0, L9) still references the `2026-12-08` specification baseline (`f115dbe04ace1bb5e9d550886fb564e52c234a4f`) rather than the `2026-12-14` consolidated baseline (`1525dcb4...`). Post-release PR `#74` (Issue `#56`, merged at `ec8131f`) subsequently updated that file.
- **Minor API annotation nuance observed at `v1.0.0`:** `ConversionResult.deliver` in `src/ontouml_directkg/conversion.py` (L59) omits a return-type annotation (`def deliver(self, destination: str | os.PathLike):`) while returning `DeliveryResult` at runtime via `delivery.deliver()`. Verify in source if §6 prints exact Python return types.
