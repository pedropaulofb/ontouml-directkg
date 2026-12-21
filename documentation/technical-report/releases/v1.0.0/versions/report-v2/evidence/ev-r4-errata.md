# Phase 6.4 Evidence Errata Packet (`ev-r4-errata`) — `report-v2`

| Field | Record |
| --- | --- |
| **Assignment ID** | `TR-v1.0.0-R2-P6.4-EV` (Batch `B-EV`) |
| **Evidence Revision** | `ev-r4-errata` *(additive errata companion to immutable predecessor `ev-r3`; zero files in `ev-r3` modified)* |
| **Target Manuscript** | `report-v2` (`documentation/technical-report/releases/v1.0.0/versions/report-v2/`) |
| **Approved Revision Plan** | `r2-plan-r2` (commit `9798db2642a6da14139731144745b6544bec4cb8`; `R2-D02` approved incl. `INT-01`, `R2-D03` = Option A disclosure only, `R2-D04` = `DEFER`) |
| **Software Baseline** | Tag `v1.0.0` → **`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`** *(unchanged; separate vocabulary baseline: DKGM `0.1.5`, CC BY 4.0; embedded-core ref. `0.1.1`)* |
| **Predecessor Manuscript** | `report-v1` (commit `94b46fa36038fe012a814a63f3207f8464d7c91e`; PDF `ontouml-directkg-v1.0.0-technical-report.pdf`, `63` pp., `993,664` B, SHA-256 `05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae`) |
| **Predecessor Evidence Packet** | `ev-r3` (commit `e9dd580d5005dbeb37b03ffbf0375063e94e954b`, `documentation/technical-report/releases/v1.0.0/evidence/`, zero diff vs. HEAD) |
| **Phase 6.2a Analyst Evidence** | `documentation/technical-report/releases/v1.0.0/versions/report-v2/feedback/analyst-validation-evidence.md` (commit `d547d8ea177c3aa5cd8341647bd8db14ed346f05`) |
| **Phase 6.2b Reviewer Assessment** | `documentation/technical-report/releases/v1.0.0/versions/report-v2/feedback/reviewer-finding-assessment.md` (commit `92227ee5af2995631faffe2746abf9b3976a89f3`) |
| **Author** | Research and Evidence Analyst (`research-and-evidence-analyst-v2`) |
| **Date** | 2026-12-21 |
| **Disposition** | **`READY FOR RE-REVIEW`** *(Next recipient: independent Report Reviewer `report-reviewer-v2` for evidence-only hygiene check)* |

---

## 1. `INT-01` Errata Record (`ev-r3` `evaluation-and-licenses.md:L20`)

### 1.1 Nature of the Defect & Retraction of Phase 6.2a Wording
1. **Defect in immutable `ev-r3`:** `documentation/technical-report/releases/v1.0.0/evidence/evaluation-and-licenses.md:L20` labels the post-`#67` *capture* refresh row as `b7e298e4... / fa0331f6... (2026-12-14)`, conflating the `#67` **code merge commit** with the post-`#67` **capture refresh commit**.
2. **Explicit retraction/correction of Phase 6.2a Analyst note:** In `analyst-validation-evidence.md` (`d547d8ea177c3aa5cd8341647bd8db14ed346f05`, §4 `INT-CAND-1`), `fa0331f6...` was erroneously described as *"nonexistent in repository (`git log --all` returns zero matches)"* because default `git log --oneline` abbreviated the hash to 7 characters (`fa0331f`). **That "nonexistent" statement is explicitly retracted.** Independent verification by the Report Reviewer (`92227ee5af2995631faffe2746abf9b3976a89f3`, §2.3) and re-verification via `git cat-file -t` / `git log -1` below confirm **both commits exist as distinct commit objects in this repository.**

### 1.2 Verified Git Identities (Re-Verified at `9798db26`)

| Role | Full Commit SHA | Author/Commit Timestamp (UTC) | Subject (`git log -1 --format=%s`) |
| --- | --- | --- | --- |
| **`#67` code merge commit** | `fa0331f6646eb87c826fb7c00f6edb5476a8a99d` | `2026-12-14 16:49:19 +0000` | `Emit qualified data cardinalities for typed data properties (#67)` |
| **Post-`#67` capture refresh commit** | `4567ccd69b4e0e591b9c23023ee79031e06a23fc` | `2026-12-14 21:25:52 +0000` | `examples: regenerate and verify captures following #67` |

*(For reference, `b7e298e49a3ded64f3132b76c22fb96371fab72b` remains the pre-`#67` capture commit cited alongside `4567ccd6...`.)*

### 1.3 Corrected Reading of `ev-r3` `evaluation-and-licenses.md:L20`
Without modifying the immutable `ev-r3` file, line 20 (`Pre-#67 / Post-#67 refresh`) shall be read as:
- **Pre-`#67` capture:** `b7e298e49a3ded64f3132b76c22fb96371fab72b` (`2026-12-14`)
- **`#67` code merge (context only):** `fa0331f6646eb87c826fb7c00f6edb5476a8a99d` (`2026-12-14 16:49:19 +0000`)
- **Post-`#67` capture refresh:** `4567ccd69b4e0e591b9c23023ee79031e06a23fc` (`2026-12-14 21:25:52 +0000`)

### 1.4 Impact on `report-v1` / `report-v2` Manuscript
**Zero manuscript text change required.** `report-v1` already records the correct post-`#67` capture SHA `4567ccd69b4e0e591b9c23023ee79031e06a23fc` in both:
- `documentation/technical-report/releases/v1.0.0/final/sections/sec-07-evaluation-examples.tex:L125` (`\sha{4567ccd6}`)
- `documentation/technical-report/releases/v1.0.0/final/sections/app-a-provenance-licenses.tex:L25` (`\sha{4567ccd69b4e0e591b9c23023ee79031e06a23fc}`)

---

## 2. Carry-Forward Inventory of Immutable `ev-r3` Files & Verified Bibliography

All six files reside unchanged under `documentation/technical-report/releases/v1.0.0/evidence/` at commit `e9dd580d5005dbeb37b03ffbf0375063e94e954b` (`git diff --stat e9dd580d..HEAD -- documentation/technical-report/releases/v1.0.0/evidence/` is empty; SHA-256 digests freshly computed against the working tree).

| File (under `releases/v1.0.0/evidence/`) | Bytes | Git Blob SHA (`e9dd580d`) | Verified SHA-256 | `report-v2` Carry-Forward Status |
| --- | ---: | --- | --- | --- |
| `dkgm-and-provenance-audit.md` | 13,295 | `d04e7115cdf4bdd30fccdaea11f32e32139cb760` | `f8a40bb815e135526ffb6c16aa3148ed17fddc903b3d96414c1a175118f5f4c1` | Carry forward **unchanged** |
| `evaluation-and-licenses.md` | 25,334 | `5b0f2acb5a64fb36b7aea3acff3e21d57a78d7fb` | `bf1567b7af7d105aac4f2f9ad9311f6e463a8552e0d57b92b5d5ad2c92390b38` | Carry forward **subject to `INT-01` errata (§1 above)** |
| `evidence-packet.md` | 19,529 | `b80bd3c7018fd88e3485d8d993a77656b5285244` | `6d1ea94457c722e475adf0a58fadf8bca5df49794ce53cc1658d94e2f58a0047` | Carry forward **unchanged** |
| `github-issues-and-ci-evidence.md` | 12,867 | `f254c31e40d258c0de75610fc4c32f7292edc141` | `a351e5d1e62b377fe5cff6a4c8c840c724df4d2120e42e25629ce2d7fc18fb08` | Carry forward **unchanged** |
| `references-verified.bib` (`35` `@` entries) | 18,978 | `92919b75cbd57e3d332bd84ec2a45857f9a016fc` | `3c3afcf191d2c1383eefd14a9b49768aee485651a2625304149d954ab4e95cbf` | Carry forward **unchanged** (`R2-D04` deferred standalone `PMC8442656` entry; no new BibTeX edits authorized) |
| `spec-rule-matrix.md` | 27,536 | `94af4eb7a4ad4d802eb2ca45a198208a6e95e4df` | `7197a89716cb3efe702aa142c440a35ea9e2078f72f3c1a91c6f2cac105e2a01` | Carry forward **unchanged** |

*(Also confirmed: `final/references.bib` in `report-v1` is byte-identical to `ev-r3` `references-verified.bib`: `18,978` bytes, `35` entries.)*

---

## 3. Cross-Reference to Phase 6.2a Verified Primary-Source Evidence

Primary-source verification supporting the owner-approved `report-v2` edits (`DR01-07`–`DR01-24`, `INT-02`, and optional items `DR01-12`, `INT-03`–`INT-06`) resides in:
- **`analyst-validation-evidence.md`** (`documentation/technical-report/releases/v1.0.0/versions/report-v2/feedback/analyst-validation-evidence.md`, commit `d547d8ea177c3aa5cd8341647bd8db14ed346f05`, SHA-256 `8a2a85c92766332822d540dbedf9cef078b198700bb540112824b5b6fe037dad`).
- **Companion independent verification:** **`reviewer-finding-assessment.md`** (commit `92227ee5af2995631faffe2746abf9b3976a89f3`).

**Qualification notes carried forward from Phase 6.2b (`92227ee5`, §2.3):**
1. **`INT-CAND-1` → `INT-01` correction:** The "nonexistent" phrasing in `analyst-validation-evidence.md` §4 (`INT-CAND-1`) is **superseded and retracted** by §1 of this errata packet (`fa0331f6...` exists as the `#67` code merge commit).
2. **Minor blank-line-numbering offsets:** The Reviewer noted minor blank-line offsets between `sed`/`nl` vs. raw line numbering for a few cited source lines (e.g., `transformation-specification.md`: `DK-INS-01` at `L2635`, `DK-CLS-03` at `L738`/`L739`; `classifiers.py`: `_ULTIMATE` at `L15`/`L16` and `emit_stereotype_disjointness` at `L189–197`/`L191–200`; `relation_axioms.py`: `_CHARACTERISTICS` at `L10–15`/`L14–19` in a 58-nonblank-line file). None alter any substantive conclusion, code excerpt, or normative requirement.
3. **Preserved external-review provenance boundary:** As recorded in `external-reviews/report-v1/deepreview-01/METADATA.md:L12`, no Google DeepReview submission receipt, job ID, or cryptographic upload hash was supplied; the exact byte identity of the PDF uploaded to DeepReview remains **not independently cryptographically verified**.

---

## 4. Verification Boundaries & Constraints

- **No new empirical experiments, OWL API checks, or reasoner runs:** Per **`R2-D03` = Option A** (disclosure only for `DR01-21` `--provenance embedded` and `--dkgm-vocabulary embed`) and **`R2-D04` = `DEFER`** (`DR01-01` HermiT/Pellet, `DR01-02` expanded D05 Catalog sample, `DR01-06` cross-tool benchmarks and standalone `PMC8442656`).
- **No live HTTP / DOI / arXiv / PMC re-queries:** Carried forward from `ev-r3` and Phase 6.2a; no external network verification was performed in Phase 6.4.
- **No mutation of historical or project artifacts:** `ev-r3`, `report-v1`, `external-reviews/`, `README.md`, `prompts/`, and all `v1.0.0` project files (`src/`, `vocabulary/`, `tests/`, `examples/`, `documentation/specification/`, `documentation/site/`) remain untouched.
- **Re-review note:** Because this packet adds an errata correction (`INT-01`) superseding a retracted phrase in `analyst-validation-evidence.md` and records carry-forward integrity for `ev-r3`, it requires independent evidence-only hygiene verification by `report-reviewer-v2` before final `report-v2` package sign-off.

---

## 5. Handoff Summary

- **Deliverable:** `documentation/technical-report/releases/v1.0.0/versions/report-v2/evidence/ev-r4-errata.md`
- **Disposition:** **`READY FOR RE-REVIEW`**
- **Next Recipient:** Independent Report Reviewer (`report-reviewer-v2`) — evidence-only hygiene check alongside `report-v2` section/final re-review.
- **Other Affected Roles:** None (Writers already have `analyst-validation-evidence.md` / `feedback-disposition.md`; `INT-01` requires zero manuscript edits).
