# Formal Phase 3 Handoff — Technical Writer(s)

| Field | Value |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-P3-DRAFT` |
| **From / To** | Report Architect → Technical Writer instance(s) |
| **Disposition** | `READY WHEN PHASE 2 EVIDENCE READY` *(plan approved: `APPROVED BY OWNER`; writers start a WP only once its required Phase 2 evidence packet exists)* |
| **Approved Plan** | `plan-r2` (`APPROVED BY OWNER`) at `documentation/technical-report/releases/v1.0.0/plan/report-plan.md` *(record Git commit SHA once committed)* |
| **Software Baseline** | Release tag `v1.0.0` — full commit SHA `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5` |
| **Post-Release Reference** | `PR #72` (`a2b08d3753dfb975792687c2c454fd69f3bd4075`, Issue `#57`) on branch `technical-report/v1.0.0` (must always be labeled as post-release evidence for unchanged `v1.0.0` software) |
| **Input Evidence Path** | `documentation/technical-report/releases/v1.0.0/evidence/` (`evidence-packet.md`, `spec-rule-matrix.md`, `dkgm-and-provenance-audit.md`, `github-issues-and-ci-evidence.md`, `evaluation-and-licenses.md`, `references-verified.bib`) |
| **Authorized Write Path** | ONLY assigned disjoint fragment file(s) under `documentation/technical-report/releases/v1.0.0/drafts/` |
| **Next Recipient** | Independent Report Reviewer (`documentation/technical-report/releases/v1.0.0/reviews/`) per section/WP |

---

## 1. Disjoint Work Packages & Gating

| WP | Exclusive File Ownership (`releases/v1.0.0/drafts/`) | Required Evidence Input | Target Length | Gate / Parallelism |
| --- | --- | --- | ---: | --- |
| **WP-A** | `sec-01-introduction.tex`, `sec-02-background-related-work.tex` | `evidence-packet.md`, `references-verified.bib`, `dkgm-and-provenance-audit.md` (SVG check) | 4–5.5 pp. | Parallel with WP-B/C/D once evidence ready |
| **WP-B** | `sec-03-design-scope.tex`, `sec-04-transformation-mapping.tex` | `evidence-packet.md`, `spec-rule-matrix.md`, `references-verified.bib` | 8–10.5 pp. | Parallel with WP-A/C/D once evidence ready |
| **WP-C** | `sec-05-dkgm-vocabulary.tex`, `sec-06-architecture-interfaces.tex` | `evidence-packet.md`, `dkgm-and-provenance-audit.md`, `spec-rule-matrix.md`, `references-verified.bib` | 5–6.5 pp. | Parallel with WP-A/B/D once evidence ready |
| **WP-D** | `sec-07-evaluation-examples.tex`, `sec-08-limitations-validity.tex`, `app-a-provenance-licenses.tex`, `app-b-quick-reference.tex` *(mandatory, `D-05`)* | `evidence-packet.md`, `evaluation-and-licenses.md`, `github-issues-and-ci-evidence.md`, `spec-rule-matrix.md`, `dkgm-and-provenance-audit.md`, `references-verified.bib` | 8.5–11.5 pp. | Parallel with WP-A/B/C once evidence ready |
| **WP-E** | `sec-00-abstract.tex`, `sec-09-conclusion.tex` | All `OK` fragments §§1–8 + `reviews/` acceptance records | ~200–250 w + 0.75–1 p. | **STRICTLY GATED:** Start ONLY after independent `OK` on ALL of §§1–8 |

Do NOT edit another work package's file, `evidence/`, `plan/`, `integrated/`, or any repository source/spec/doc file. Do NOT run `git commit`, `git push`, or `git checkout`.

---

## 2. Mandatory Authoring, Style & Evidence Rules

### 2.1 Authorship, Independence & AI-Assistance Disclosure (`D-02`, `D-03`)
- **Author:** Single author **Pedro Paulo Favato Barcelos** (ORCID `https://orcid.org/0000-0003-2736-7817`, website `https://w3id.org/pedropaulofb`). **Do NOT invent an institutional affiliation.**
- **Independence disclaimer (§1, reiterated in Abstract/Conclusion as concise):** DirectKG is an independently developed open-source project and is **not** an official OntoUML project, tool, or implementation, nor endorsed or certified by the OntoUML maintainers.
- **AI-assistance disclosure (`D-03`):** Coordinate placement in front/back matter with LaTeX Editor (note concise pointer if relevant in §1/§9). Factually state: (a) software/documentation assistance disclosed in `README.md` (OpenAI Codex via ChatGPT and Google Antigravity, under human design/decision ownership), and (b) this report's production via the repository's documented multi-agent workflow (`documentation/technical-report/prompts/`) orchestrated through Google Antigravity under Project Owner supervision and mandatory approval gates.

### 2.2 Scientific Rigor & Claim-to-Evidence Traceability
- **Strict epistemic separation:** Clearly distinguish (1) *normative specification* (`transformation-specification.md`), (2) *`v1.0.0` implementation* (`src/ontouml_directkg/`), (3) *observed verification/empirical outputs*, and (4) *interpretation/non-normative future directions*.
- **Tag vs. post-release labeling:** Always distinguish pinned `v1.0.0`-tag artifacts (`0.0.0.dev1` pre-release example captures, DKGM `0.1.4` check) from post-release `PR #72` / Issue `#57` revalidation using the published PyPI `1.0.0` wheel (DKGM `0.1.5` check). Report the verified final Issue `#57` status from `github-issues-and-ci-evidence.md` — never guess.
- **Mandatory separate citation for DKGM:** Cite `vocab:dkgm-0.1.5` (CC BY 4.0) **separately** from `sw:directkg-v1.0.0` (Apache-2.0) and `spec:directkg-2026-12-14`. Distinguish `vocab:dkgm-0.1.1` (embedded-core reference in `DK-GEN-04`/`dkgm.py`) from `vocab:dkgm-0.1.5` (latest bundled at `v1.0.0`).
- **Third-party reuse (`D-06`):** Short verified excerpts, metadata, and aggregate metrics only — **no full third-party diagram or serialized file dumps**. Include required Apache-2.0, MIT (`Copyright (c) 2022 CORE`), and CC BY 4.0 attributions (Health-RI + 8 contributors + parent HRIO `10.5281/zenodo.20219613` + pre-existing HRIO v2.1.0 extract adaptations) in Appendix A. Note author overlap (Barcelos is co-author on 3 of 4 real-world models) and unverified historical `ontouml-vp-plugin` exporter versions in §8.
- **Zero fabricated facts or citations:** Only use BibTeX keys verified in `evidence/references-verified.bib`. Never invent numbers, citations, benchmarks, or claims. Never claim general OWL 2 DL conformance, OntoUML semantic validation, closed-world SHACL validation, or Catalog-wide compatibility.
- **Avoid redundant spec restatement:** Synthesize, tabulate, and explain rationale rather than reproducing all 3,869 lines of `transformation-specification.md`.

### 2.3 Approved Figure (`D-05`)
- **§2 (`WP-A`):** Include approved figure `assets/figures/directkg-gufo-disjointness.pdf` (converted from `documentation/site/assets/images/directkg-gufo-disjointness.svg` during Phase 4) via `\includegraphics[width=...]{assets/figures/directkg-gufo-disjointness.pdf}` with label `\label{fig:bg-directkg-gufo-disjointness}` and accurate caption verified against `evidence/dkgm-and-provenance-audit.md`.
- **§5 (`WP-C`):** Cross-reference `\Cref{fig:bg-directkg-gufo-disjointness}` where explaining DKGM's independence from gUFO.

### 2.4 Glossary & American English Rules
- **Spelling:** Consistent **American English** (`behavior`, `modeling`, `serialization`, `normalize`, `license`).
- **Canonical terms:** **OntoUML DirectKG** (first mention) / **DirectKG**; package `ontouml-directkg`; import `ontouml_directkg`; **DirectKG Mereology Vocabulary** / **DKGM**.
- **Enumerations & values (always `\code{...}`):** Outcomes (`completed`, `completed-with-errors`, `aborted`); input policies (`strict`, `tolerant`, `best-effort`); stereotype policies (`require-known`, `allow-missing`, `allow-custom`); DKGM modes (`import`, `embed`, `none`); material-property-chain modes (`none`, `omit-conflicting-constraints`, `preserve-conflicting-constraints`); provenance modes (`embedded`, `sidecar`, `none`); severities (`ERROR`, `WARNING`, `INFO`).

---

## 3. LaTeX Fragment Authoring Contract (`plan-r2` §4.3)
- **Toolchain:** `pdflatex` + `biber` via `latexmk`, `\documentclass[11pt,a4paper]{article}`, `biblatex` (`style=numeric-comp`, `sorting=none`).
- **`\input`-ready fragments ONLY:** NO `\documentclass`, `\usepackage`, `\begin{document}`, `\end{document}`, or `\bibliography` inside any draft file.
- **Section opening:** Start each fragment with `\section{...}\label{sec:<slug>}` (or `\section{...}\label{app:<slug>}` for appendices; `sec-00-abstract.tex` contains the `\begin{abstract}...\end{abstract}` content only, or prose as integrated by LaTeX Editor).
- **Citations:** Always `\autocite{...}` (parenthetical) or `\textcite{...}` (textual) using ONLY keys from `evidence/references-verified.bib`.
- **Cross-references:** Always `\cref{...}` / `\Cref{...}` (no hardcoded section/table/figure numbers).
- **Label namespaces:** `sec:`, `subsec:`, `app:`, `fig:`, `tab:`, `lst:`, `eq:`, `box:` (prefix with section slug, e.g., `tab:dkgm-versions`, `lst:eval-resiliont-inv`).
- **Shared semantic macros:** `\directkg`, `\dkgm`, `\stereo{...}`, `\ruleid{...}`, `\code{...}`, `\curie{...}`, `\diag{...}`, `\sha{...}`, `\flag{...}`.
- **Code & listings:** Use `listings` environments (`turtle`, `json`, `bash`, `python` styles — NO `minted`/shell-escape). Keep lines ≤ 80 chars where possible to avoid overfull boxes.
- **Tables:** Use `booktabs` (`\toprule`, `\midrule`, `\bottomrule`), `tabularx`/`longtable` for wide/multi-page tables; avoid vertical rules.

---

## 4. Submission Checklist for Each Work Package
When reporting completion of a WP to the caller/Reviewer, include:
1. Exact fragment paths written and their SHA-256 checksums.
2. List of all BibTeX keys cited (confirming 100% present in `references-verified.bib`).
3. List of all labels defined and cross-referenced (highlighting any cross-WP references).
4. Explicit claim-to-evidence mapping notes for quantitative claims, rule counts, and discrepancies, plus any open questions or missing evidence encountered.
