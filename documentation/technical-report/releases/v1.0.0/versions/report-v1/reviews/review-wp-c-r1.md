# Independent Section Review — `WP-C` (`r1`: Sections 5 & 6)

| Field | Value |
| --- | --- |
| **Assignment** | Independent section review of `WP-C` (`r1`): Sections 5 & 6 |
| **Verdict** | **`OK`** *(accepted for integration; non-blocking polish notes & verification boundaries listed below)* |
| **Approved Plan Revision** | `plan-r2` (`2b7536f39bf3081980b046ed68fea026143ba1a8` — `plan/report-plan.md`, `plan/handoff-writers.md`) |
| **Evidence Packet Revision** | `ev-r3` (`e9dd580d5005dbeb37b03ffbf0375063e94e954b` — `evidence-packet.md`, `dkgm-and-provenance-audit.md`, `spec-rule-matrix.md`, `github-issues-and-ci-evidence.md`, `evaluation-and-licenses.md`, `references-verified.bib`) |
| **Software Baseline** | Tag `v1.0.0` → full commit SHA `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5` *(verified via `git rev-parse v1.0.0^{commit}`)* |
| **Reviewed Draft Commit** | `800de0e6376650eba1bae2150ab331422ae0ab41` |
| **Accepted Artifacts & Checksums** | `documentation/technical-report/releases/v1.0.0/drafts/sec-05-dkgm-vocabulary.tex` (`143` lines, `19,624` bytes, Git blob `0ab7b1e1a41d220be3ab48dba26e18dca6191d3a`, SHA-256 `692aa7ae24710c1c618ce98c47fd196bccc4e8af832bb9c40d84c02198327526`)<br>`documentation/technical-report/releases/v1.0.0/drafts/sec-06-architecture-interfaces.tex` (`238` lines, `28,981` bytes, Git blob `2f1bfaffb2ae321c17de511d95ab89e49c57a054`, SHA-256 `78da252f099761dda6afd1ae1f75ef97b079cc6f7a0a82f8dc58646fb7aa164e`) |
| **Reviewer Write Check** | Read-only review complete; `git status --short` clean (zero files created, modified, or deleted in repo) |
| **Next Recipient(s)** | **Technical Writer** (accepted revision for Phase 4 integration handoff; optional polish items may be applied during Phase 4 by the **LaTeX Editor** without altering substantive meaning) |

---

## 1. Rationale

Both `sec-05-dkgm-vocabulary.tex` and `sec-06-architecture-interfaces.tex` satisfy all applicable scientific, technical, epistemic-separation, citation, provenance, and LaTeX authoring-contract criteria without any material defect or verification blocker. Every quantitative claim, cryptographic digest, Git blob SHA, module line count, API signature, CLI flag/exit code, provenance declaration breakdown, W3ID redirect family, and cited BibTeX key was independently verified against pinned `v1.0.0` sources, `ev-r3`, and live read-only GitHub release/PR metadata.

---

## 2. Independent Verification Summary

### 2.1 Section 5 — DKGM Vocabulary (`sec-05-dkgm-vocabulary.tex`)
- **Logical core (`tab:dkgm-terms`, `lst:dkgm-core-ttl`):** Confirmed identically across `0.1.0`–`0.1.5`: 4 `owl:ObjectProperty` terms (`dkgm:componentOf`, `dkgm:memberOf`, `dkgm:subQuantityOf`, `dkgm:subCollectionOf`) and 3 `owl:propertyChainAxiom` axioms (`memberOf o subCollectionOf -> memberOf`, `subQuantityOf o subQuantityOf -> subQuantityOf`, `subCollectionOf o subCollectionOf -> subCollectionOf`). `lst:dkgm-core-ttl` Turtle syntax and prefixes match `vocabulary/latest/dkgm-vocabulary.ttl`.
- **Semantic restraint & gUFO independence:** Verified zero occurrences of `owl:TransitiveProperty`, `owl:AsymmetricProperty`, `rdfs:domain`, `rdfs:range`, or `gufo` across all six versioned TTL files. Verified `dkgm:componentOf`'s `skos:scopeNote` was absent in `0.1.0` and introduced in `0.1.1`. Cross-reference `\Cref{fig:bg-directkg-gufo-disjointness}` is present as required by `plan-r2`/`D-05`.
- **14 `owl:AnnotationProperty` declarations in `0.1.5`:** Verified exact 14 declarations (`dcterms:bibliographicCitation`, `dcterms:created`, `dcterms:creator`, `dcterms:description`, `dcterms:license`, `dcterms:modified`, `dcterms:title`, `vann:preferredNamespacePrefix`, `vann:preferredNamespaceUri`, `skos:definition`, `skos:example`, `skos:scopeNote`, `dcat:keyword`, `dcat:landingPage`) in `vocabulary/versioned/dkgm-vocabulary-v0.1.5.ttl` and confirmed `0` in `0.1.0`–`0.1.4`.
- **Version evolution, digests & byte identity (`tab:dkgm-versions`, `tab:dkgm-digests`):** Programmatically verified all 6 Git blob SHAs, 6 full SHA-256 digests, byte counts, line counts, `dcterms:created` (`2026-09-28T12:19:26+02:00`), and `dcterms:modified` timestamps against `git show v1.0.0:vocabulary/versioned/dkgm-vocabulary-v0.1.X.ttl`, plus byte-identity between `vocabulary/latest/dkgm-vocabulary.ttl` and `v0.1.5`. Verified `vocabulary/scripts/build.py` pinning (`PUBLICATION_ANCHOR = "957a83454a3bcc9fcf73388fb2d2e2bb467a4561"`, `2026-10-24` identity correction, `2026-10-25` HTML presentation fix, `SOURCE_CONTRACTS`, RFC 5646 regex, PyLODE `ontpub`).
- **Distinction of `0.1.5`, `0.1.1`, `0.1.4`:** Verified `0.1.5` as latest bundled release (`vocabulary/latest/`), `0.1.1` as embedded-core reference (`DK-GEN-04` and `src/ontouml_directkg/dkgm.py:L1`), and `0.1.4` in `v1.0.0`-tagged `examples/barcelos2026sex-and-gender/README.md:L67`.
- **Delivery modes & W3ID behavior (`tab:dkgm-delivery-modes`):** Verified `import`/`embed`/`none` and `DKGM_CHAINS_OMITTED` warning against `src/ontouml_directkg/dkgm.py:L1–L43`. Verified case-insensitive `text/turtle` substring matching without `q=` ranking against `documentation/site/reference/persistent-identifiers.md:L135–L146`.
- **Mandatory separate CC BY 4.0 citation:** Verified verbatim match to `dcterms:bibliographicCitation` in `0.1.5` and `vocabulary/README.md:L65–L66`, clearly separated from the Apache-2.0 software license.

### 2.2 Section 6 — Architecture, Interfaces & Diagnostics (`sec-06-architecture-interfaces.tex`)
- **Modules & pipeline (`tab:arch-modules`, `fig:arch-pipeline`):** Programmatically verified all 22 Python module names and exact line counts under `src/ontouml_directkg/` summing to **`3,983`** lines. Verified all staged orchestration calls listed in prose (L41) against `conversion.py:L150–L316`.
- **Python public API (`lst:arch-convert-sig`):** Verified all 9 `__all__` exports in `__init__.py` (`__version__` = `provenance.SOFTWARE_VERSION` = `"1.0.0"`), exact `convert()` signature against `conversion.py:L81–L87`, `ConversionResult` fields/methods, omitted return-type annotation on `ConversionResult.deliver(self, destination: str | os.PathLike)` at `conversion.py:L59`, and frozen dataclass/exception definitions in `diagnostics.py` and `delivery.py`.
- **CLI, policies & exit codes (`tab:arch-exit-codes`):** Verified `build_parser()` (`prog="ontouml-directkg"`, `allow_abbrev=False`), **1 positional argument** (`input`) + **18 optional flags**, alias protection (`_same_destination_entry`, symlink loop, `samefile()`, `resolve(strict=False)`), and all 8 exit codes `0`–`7` with exact precedence in `cli.py:L41–L234`.
- **Diagnostics (`tab:arch-diag-core`):** Verified `DK-DIAG-01`–`DK-DIAG-19` coverage, shared JSON contract (6 diagnostic members, 3 source-location members, no `schema_version`), and all 8 stable core codes against `transformation-specification.md` (`DK-DIAG-04`) and `spec-rule-matrix.md`.
- **Metadata & PROV-O provenance (`tab:arch-prov-decls`):** Verified `metadata.py`'s exact 7 fields (`dcterms:title`, `mod:acronym`, `dcterms:contributor`, `dcat:keyword`, `dcterms:source`, `dcat:landingPage`, `dcterms:license`). Verified `provenance.py:L20–L118`: **17 declarations in `sidecar` mode** (5 `owl:Class` + 6 `owl:ObjectProperty` + 6 `owl:DatatypeProperty`, **0 `owl:AnnotationProperty`**), **16 in `embedded` mode** (`dcterms:isFormatOf` added only in `output_provenance()`), **0 `prov:atLocation`**, `urn:uuid:<uuid4>`, `yaml.safe_dump(..., sort_keys=True)`, `spdx:checksumAlgorithm_sha256`, `xsd:hexBinary`, and bare `destination.name`.
- **Delivery boundary:** Verified `.directkg-*` temp file + `os.replace()` + cleanup, late sidecar `output_provenance()` abort with `REQUIRED_PROVENANCE`, `ONTOLOGY_DELIVERY`, and `SIDECAR_DELIVERY` in `delivery.py:L40–L110`.
- **Packaging, docs, W3ID & CI (`tab:arch-w3id`):** Verified `pyproject.toml` (`ontouml-directkg` `1.0.0`, Apache-2.0, `setuptools>=77`, `Development Status :: 5 - Production/Stable`, `>=3.12`, 3.12–3.14, `rdflib==7.6.0`, `PyYAML==6.0.4`, console script), `zensical.toml` (`mkdocstrings`, `paths = ["src"]`, `show_signature_annotations = true`), all **15 W3ID redirect families** (7 project/dist + 8 vocab/repr) in `persistent-identifiers.md`, and `documentation-structure.md` `2026-12-08` baseline reference at `v1.0.0`. Independently confirmed via read-only `gh`: release assets (`ontouml_directkg-1.0.0-py3-none-any.whl` = `70,420` bytes, `ontouml_directkg-1.0.0.tar.gz` = `63,053` bytes, matching SHA-256s) and PR `#78` / Issue `#76` (`mergedAt: 2026-12-19T00:25:47Z`, merge `e3da9bed3ea58537f80de7db1b786bdf3c1522f0`).

### 2.3 Citations, Cross-References, TikZ & LaTeX Contract
- **BibTeX membership:** 100% of cited keys exist in `evidence/references-verified.bib` (`10` unique keys in §5; `6` unique keys in §6). Spot-checked metadata of all 14 unique entries across §5–§6: consistent with `ev-r3` and primary sources.
- **Cross-references & labels:** All labels follow approved prefixes (`sec:`, `subsec:`, `tab:`, `fig:`, `lst:`); all `\cref`/`\Cref` targets resolve across the draft set (including `label={lst:dkgm-core-ttl}` and `label={lst:arch-convert-sig}`).
- **Authoring contract:** Both files are `\input`-ready (no `\documentclass`, `\usepackage`, `\begin{document}`, `\bibliography`, or `minted`), use `\autocite`/`\cref`/`\Cref` and shared macros, have balanced braces (`bal=0`, `min_bal=0`) and closed environments, and follow American English (`organisation` in §5 L52 appears solely inside verbatim quoted Turtle identifier `ex:organisation`).
- **TikZ sanity (`fig:arch-pipeline`):** Row 1 spans ~`[-1.37, 11.42]` cm (~`12.8` cm total, fits A4 text width), Row 2 boxes do not overlap (`res` right ≈ `5.34` cm, `del` left ≈ `6.51` cm, boundary at `x = 5.9` cm), no unsupported TikZ libraries used.

---

## 3. Non-Blocking Editorial / Precision Notes (Optional Polish for Phase 4)

These items do **not** affect technical correctness or acceptance and require no re-review if handled carefully during Phase 4 integration:

1. **`sec-06-architecture-interfaces.tex` L31 & L34 (`fig:arch-pipeline`):** The vertical dashed line `(5.9,-1.3) -- (5.9,-3.0)` passes directly behind the `separate call` arrow-label text at `y ≈ -2.0`. Adding `fill=white, inner sep=1pt` on that label node will keep the text crisp in the PDF.
2. **`sec-06-architecture-interfaces.tex` L172 (`provenance.py` declaration guard):** `_declare_used_entities()` checks `known_types.isdisjoint(existing_kinds)` (`provenance.py:L41,L51`), suppressing re-declaration whenever *any* compatible *or* incompatible class/property typing already exists in the graph/`receiving_graph`/`imported_object_properties` (not only incompatible typing).
3. **`sec-06-architecture-interfaces.tex` L131 (`tab:arch-exit-codes` row `4`):** In `cli.py:L215–L216,L231–L232`, exit code `4` also overrides `7` in addition to `0, 1, 3, 5, 6`; optionally mention `7` alongside the listed codes.
4. **`sec-06-architecture-interfaces.tex` L238 (CodeQL workflow wording):** CodeQL run `49650390411` is a GitHub `dynamic` analysis run rather than a static YAML file in `.github/workflows/` (unlike the other four workflow areas; note `approve-dependabot.yml` also exists in `.github/workflows/`). Optionally clarify "automated CI and analysis checks" instead of "workflows."
5. **`sec-05-dkgm-vocabulary.tex` L49 (macro nesting):** `\curie{dkgm:componentOf}` is nested inside `\code{...}`. Verify clean visual rendering during Phase 4 compilation (or simplify to plain `\code{ex:engine dkgm:componentOf ex:powertrain}`).
6. **Preamble dependency (`lst:dkgm-core-ttl`):** Uses `language=turtle`, which requires the custom `turtle` style in the Phase 4 preamble (authorized in `handoff-writers.md` §3).
7. **Spec-section shorthand (`sec-06` L120, L155–L156):** Uses `\S15`, `\S3.2`, `\S3.4` to cite normative specification sections (distinct from report `\cref{}`s); confirm consistent style across integrated sections.

---

## 4. Verification Boundaries (Non-Blocking)

- **LaTeX PDF compilation & visual inspection** are deferred to Phase 4 (`D-07`); syntax, brace/environment balance, label/citation resolution, and TikZ coordinates were verified statically.
- **Fresh `rdflib` triple counting** of DKGM `0.1.0`–`0.1.5` TTL files was not executed (`rdflib` is absent from system Python on this host); declaration/axiom counts, byte/line counts, digests, and diffs were verified directly from raw Turtle in Git.
- **Live HTTP resolution** of `https://w3id.org/directkg/*` redirects and Zenodo DOIs was not probed; §5 and §6 transparently label W3ID rules as *configured* rules.
- **Historical CI & OWL API logs** (`49526700398`, `49650392950`, `49650392979`, `49650390411`, `PR #72` / `OWL2DLProfile`) were verified via `ev-r3` records (and release assets / PR `#78` re-checked live via `gh`); independent test-suite / OWL API re-execution is not required under `D-04`.
