# Formal Phase 2 Handoff — Research and Evidence Analyst

| Field | Value |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-P2-EVIDENCE` |
| **From / To** | Report Architect → Research and Evidence Analyst |
| **Disposition** | `READY FOR DISPATCH` *(authorized by owner `OK` on `plan-r1` / `f1bc9f5cbdb0a5f9b2bf11859e3d999433b5c4f3`)* |
| **Approved Plan** | `plan-r2` (`APPROVED BY OWNER`) at `documentation/technical-report/releases/v1.0.0/plan/report-plan.md` *(record Git commit SHA once committed)* |
| **Software Baseline** | Release tag `v1.0.0` — full commit SHA `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5` |
| **Post-Release Reference** | Branch `technical-report/v1.0.0` (original `origin/main` HEAD `4b4efe111f7f27c8350855c6d67a04e752df38a0`; `PR #72` merge commit `a2b08d3753dfb975792687c2c454fd69f3bd4075`, Issue `#57`) |
| **Normative Spec Baseline** | `documentation/specification/transformation-specification.md` (Consolidated `2026-12-14`, blob `1525dcb45bb5582733a3a5791cb5a170d570949c`) |
| **DKGM Baseline** | Latest at `v1.0.0`: `0.1.5` (blob `c28be2480f9728c5f1e1df500282f9c0e9f9b07c`, SHA-256 `56510626ce6946e30918ebf503d2967df17542257654be1a203dffacb6fbfb3c`, CC BY 4.0); Embedded-core ref: `0.1.1` (blob `b8f66ab08a1d33b77efcfa8b0f5b0bd0b274e87c`) |
| **Authorized Write Path** | ONLY `documentation/technical-report/releases/v1.0.0/evidence/` |
| **Next Recipient** | Technical Writer(s) (`TR-v1.0.0-P3-DRAFT`) once evidence packets are complete |

---

## 1. Owner-Approved Scope & Evaluation Decisions
- **D-04 (Evaluation Depth):** Reuse as much verifiable evidence as possible from existing documentation, verification records (`documentation/verification/*`, `examples/*`), **and open and closed GitHub issues, PRs, and CI runs** (`gh issue list --state all`, `gh pr list --state all`, `gh run list`). **No new cross-tool benchmarks** are authorized.
- **D-05 (Approved Additions):** Gather mapping/CLI data for **mandatory Appendix B** (`app-b-quick-reference.tex`) and verify caption/semantic fidelity of the approved figure `documentation/site/assets/images/directkg-gufo-disjointness.svg` (label `fig:bg-directkg-gufo-disjointness` in §2, cross-referenced in §5).
- **D-06 (Third-Party Reuse):** Audit metadata, attribution notices, licenses, and short excerpt provenance for Appendix A (no full third-party diagram or serialized file dumps).
- **Strict Separation:** Clearly separate (a) **normative specification**, (b) **`v1.0.0` implementation**, (c) **pre-release `0.0.0.dev1` captures**, (d) **post-release `v1.0.0` published-wheel revalidation (`PR #72` / Issue `#57`)**, and (e) **scholarly interpretation**. Flag discrepancies rather than silently resolving them.

---

## 2. Required Deliverables (under `documentation/technical-report/releases/v1.0.0/evidence/`)

1. **`evidence-packet.md`** — Master evidence index mapping every report section (`§1`–`§8`, `App. A`–`B`) to exact evidence files, pinned commit/blob SHAs, verified key claims, open discrepancies/nuances, and readiness status for `WP-A`..`WP-D`.
2. **`spec-rule-matrix.md`** — Verified inventory extracted from `transformation-specification.md` (blob `1525dcb4...`): all `DK-*` rule families (`DK-GEN`, `DK-CLS`, `DK-HO`, `DK-ATT`, `DK-DAT`, `DK-PROP`, `DK-LBL`, `DK-REL`, `DK-INV`, `DK-INS`, `DK-IRI`, `DK-DIAG`, `DK-CONF`), exact counts, normative vs. non-normative status, key omissions/residual-semantics warnings, `open-design-issues.md` closure summary, plus a clean `DK-*` → `src/ontouml_directkg/*.py` module table and CLI-flag → Python-API parity table for **§4, §6, and mandatory Appendix B**.
3. **`dkgm-and-provenance-audit.md`** —
   - Version-by-version diff audit of `vocabulary/versioned/dkgm-vocabulary-v0.1.0..0.1.5.ttl`; verify logical-core equivalence (4 `owl:ObjectProperty` terms + 3 `owl:propertyChainAxiom` axioms) across `0.1.0`–`0.1.5` and document `0.1.5`'s 14 `owl:AnnotationProperty` declarations.
   - Reconcile **`DKGM 0.1.1`** (referenced in `DK-GEN-04` and `dkgm.py` docstring for `embed` mode) vs. **`DKGM 0.1.5`** (latest bundled at `v1.0.0`) vs. historical **`0.1.4`** (cited in `v1.0.0`-tagged `examples/barcelos2026sex-and-gender/README.md`).
   - Audit `src/ontouml_directkg/` (22 modules): exact public API signatures (`__init__.py`, `conversion.py`, `diagnostics.py`, `delivery.py`), CLI options, exit codes `0`–`7`, provenance sidecar contract (17 entity declarations, 0 `prov:atLocation`, SHA-256 digests), and the 15 W3ID redirect-rule families.
   - Confirm **`directkg-gufo-disjointness.svg`** aligns accurately with `v1.0.0` semantics and `documentation/site/directkg-and-gufo.md`.
   - Record **mandatory separate citation details** for DKGM (`0.1.5`, CC BY 4.0; plus `0.1.1` / `0.1.4` where referenced).
4. **`github-issues-and-ci-evidence.md`** — Read-only mining of **open and closed GitHub issues, PRs, and CI workflow runs** (`gh issue list --state all`, `gh pr list --state all`, `gh run list`):
   - Exact `v1.0.0` GitHub Actions compatibility matrix outcome (Ubuntu 24.04 x64, Windows Server 2025 x64, macOS 15 ARM64 × Python 3.12, 3.13, 3.14), run ID/URL, exact SHA tested, and **verified total test count at `v1.0.0`** (do not reuse pre-`#54` `10,727` from `tests/coverage.md` as final without confirming).
   - Release acceptance records (e.g., `#16`, `#17`, `#44`, `#54`, `#56`, `#57`, `#60`, `#67`, `#68`, `#70`, `#72`, `#73`, `#74`, `#75`, `#76`, `#77`, `#78`, `#83` and any others relevant).
   - **Mandatory Reconciliation of Issue `#57`:** Resolve the text drift between `documentation/verification/v1.0.0-example-revalidation/README.md` (*"Independent Documentation Reviewer acceptance is pending"*) and PR `#72` merge commit `a2b08d3` (*"independently reviewed and owner-accepted"*). Check actual Issue `#57` comments/state and report exact facts.
   - Inventory of **remaining open issues** (if any) relevant to §8 (Limitations / post-release context), clearly marked as post-release issue state.
   - Verify Zenodo Concept DOI / PyPI release metadata if cited from PR `#70` / `#16` / `#17`.
5. **`evaluation-and-licenses.md`** —
   - Exact verified metrics for all 11 runs (2 first-party controls + 9 real-world runs across 4 models), distinguishing `v1.0.0`-tag `0.0.0.dev1` captures vs. post-release `PR #72` PyPI `ontouml_directkg-1.0.0-py3-none-any.whl` captures (SHA-256 `4b286e8fe3729c711fbc32134457cb50472e5d3efb3f981ec857b55ec96f29c1`).
   - Cross-checked totals from `artifact-inventory.json`, `coverage-matrix.csv` (**81 verified / 0 failed / 50 unavailable**, plus exact categorized list of all 50 unavailable D05 cases & rationales!), `cardinality-witnesses.csv`, and `profile-results.json` (DKGM `0.1.4` 32 findings vs. `0.1.5` 0 findings; OWL API `4.5.29` scope boundary).
   - Verify `barcelos2024resiliont`, `oliveira2022rose`, `barcelos2026person-birth`, `barcelos2026sex-and-gender` provenance, pre-existing HRIO v2.1.0 extract adaptations, unverified historical `ontouml-vp-plugin` exporter versions, **author-overlap disclosure** (Barcelos co-author on 3 of 4 models), complete third-party attribution/license notices (Apache-2.0, MIT, CC BY 4.0), and SHA-256 checksums for **Appendix A**.
   - List 3 excluded counterfactual Catalog models (`lindeberg2022simple-ontorights`, `pinheiro2024api`, `cheng2026rojm`) and reasons.
6. **`references-verified.bib`** — Complete, **verified** BibTeX entries following `plan-r2` §4.3 key conventions:
   - `sw:directkg-v1.0.0`, `spec:directkg-2026-12-14`, `spec:directkg-odi-2026-11-25`, `spec:directkg-docstruct`
   - **Separate DKGM entries:** `vocab:dkgm-0.1.5` (and `vocab:dkgm-0.1.1`, `vocab:dkgm-0.1.4`)
   - Third-party models/datasets: `model:barcelos2024resiliont`, `model:oliveira2022rose`, `model:barcelos2026hrio-person-birth`, `model:barcelos2026hrio-sex-gender`, `data:hrio-zenodo`
   - Standards/specs: `std:owl2-syntax`, `std:rdf11-turtle`, `std:prov-o`, `std:dcmi-terms`, `std:spdx`, `std:ontouml-vp-0.5.3`
   - Verification records: `ev:pr72-revalidation`, `ev:issue36-evaluation`, `ev:issue27-binary`
   - Scholarly literature (`lit:<firstauthor><year><keyword>`): UFO/OntoUML, gUFO, OntoUML JSON to Graph, *Automated Transformation from OntoUML to OWL and SWRL* (2013), OntoUML/UFO Catalog, and directly relevant conceptual-model-to-OWL/KG works.
   - **Zero invented citations or unverified DOIs/pages/years.** Record how each entry was verified (e.g., repository file, DOI/CrossRef/primary webpage, `citation` field). Mark any unverified field explicitly as `UNVERIFIED` or exclude the entry.

---

## 3. Hard Constraints & Escalation Rules
- **Read-only on repository:** Never modify `src/`, `tests/`, `vocabulary/`, `examples/`, `documentation/specification/`, `documentation/site/`, `documentation/technical-report/prompts/`, or `plan/`. Do NOT run `git commit`, `git push`, or `git checkout`.
- **No fabrication:** Never invent numbers, test counts, CI outcomes, URLs, DOIs, author affiliations, or bibliographic metadata.
- **Access / blocker escalation:** If `gh` authentication, network access, or any required primary source is unavailable, record the exact gap and escalate to the owner/orchestrator rather than guessing.
- **Authorship check:** Confirm zero institutional affiliation is recorded in `CITATION.cff` / `README.md` (`D-02`).
- **Revision hygiene:** Record SHA-256 checksums for every created file under `evidence/` in your completion report.
