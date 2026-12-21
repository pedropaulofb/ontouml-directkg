# OntoUML DirectKG v1.0.0 — report and external-review registry

This is the release-specific registry for the **software release** [`v1.0.0`](https://github.com/pedropaulofb/ontouml-directkg/releases/tag/v1.0.0), pinned to [`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`](https://github.com/pedropaulofb/ontouml-directkg/commit/2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5). The identifiers `report-v1`, `report-v2`, etc. describe independent manuscript versions, not new software releases. See the [versioning and optional revision workflow](../../prompts/README.md), workflow revision [`0bc9934fb6700d1a423fc1a5398867d783b9be9c`](https://github.com/pedropaulofb/ontouml-directkg/commit/0bc9934fb6700d1a423fc1a5398867d783b9be9c). Issue [#52](https://github.com/pedropaulofb/ontouml-directkg/issues/52) tracks the report. The registry does not authorize submission, publication, distribution or merge.

| Identifier | Type | Status | Relationship / location |
| --- | --- | --- | --- |
| `report-v1` | Manuscript | APPROVED AND PACKAGED | Initial manuscript at the preserved [legacy final package](final/). |
| `report-v1-deepreview-01` | External review | RECEIVED AND REGISTERED; assessment pending | Owner-identified review of `report-v1`; [metadata and original formats](external-reviews/report-v1/deepreview-01/METADATA.md). |
| `report-v2` | Manuscript | PENDING; revision plan not yet proposed or approved | Intended successor of `report-v1`, informed by independently assessed feedback; reserved workspace `versions/report-v2/`. No successor manuscript or package exists yet. |

## report-v1 — approved initial technical report

- Software tag/full SHA: `v1.0.0` / `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`.
- Package and historical execution commit: [`94b46fa36038fe012a814a63f3207f8464d7c91e`](https://github.com/pedropaulofb/ontouml-directkg/commit/94b46fa36038fe012a814a63f3207f8464d7c91e) on `technical-report/v1.0.0`. The branch and all historical artifacts are preserved in place. The package uses the documented legacy-layout exception; do not move or rename it.
- Exact approved integrated source: [`8b4ce40df2498739383b18a923d00962a2b38061`](https://github.com/pedropaulofb/ontouml-directkg/tree/8b4ce40df2498739383b18a923d00962a2b38061/documentation/technical-report/releases/v1.0.0/integrated).
- PDF: [`ontouml-directkg-v1.0.0-technical-report.pdf`](https://github.com/pedropaulofb/ontouml-directkg/blob/94b46fa36038fe012a814a63f3207f8464d7c91e/documentation/technical-report/releases/v1.0.0/final/ontouml-directkg-v1.0.0-technical-report.pdf); 63 pages, 993,664 bytes, Git blob `00f378f87081d586b9f2a95bf11ac8dc0fbfc844`, SHA-256 `05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae` (recorded in the verified package manifest and checksum list; not a new independent PDF rebuild).
- [Manifest](https://github.com/pedropaulofb/ontouml-directkg/blob/94b46fa36038fe012a814a63f3207f8464d7c91e/documentation/technical-report/releases/v1.0.0/final/MANIFEST.md), [checksum index](https://github.com/pedropaulofb/ontouml-directkg/blob/94b46fa36038fe012a814a63f3207f8464d7c91e/documentation/technical-report/releases/v1.0.0/final/SHA256SUMS.txt), [approved plan](https://github.com/pedropaulofb/ontouml-directkg/blob/94b46fa36038fe012a814a63f3207f8464d7c91e/documentation/technical-report/releases/v1.0.0/plan/report-plan.md), [evidence archive](https://github.com/pedropaulofb/ontouml-directkg/tree/94b46fa36038fe012a814a63f3207f8464d7c91e/documentation/technical-report/releases/v1.0.0/evidence), [review archive](https://github.com/pedropaulofb/ontouml-directkg/tree/94b46fa36038fe012a814a63f3207f8464d7c91e/documentation/technical-report/releases/v1.0.0/reviews), [final review](https://github.com/pedropaulofb/ontouml-directkg/blob/94b46fa36038fe012a814a63f3207f8464d7c91e/documentation/technical-report/releases/v1.0.0/reviews/review-final-r2.md).
- Plan approval: `plan-r2`, commit `2b7536f39bf3081980b046ed68fea026143ba1a8`; independent final `OK`: `d7a51f18417a92b6da279dcb7c4fc36c9eaacd6d`; owner Gate 2 `OK` recorded 2026-12-21.
- Predecessor: none. Independent review and exact packaging are complete as recorded by the historical workflow.
- Dissemination: no external publication/deposition or merge into `main` authorized or recorded by this registry. Branch push is distinct from publication.

## report-v1-deepreview-01 — Google DeepReview feedback

- Source: Google DeepReview, https://research.google/deepreview/
- Reviewed manuscript: `report-v1`, owner identified the exact approved report above as the subject. The service submission receipt/fingerprint was not supplied; correspondence to the actual uploaded bytes has not been independently established.
- Owner-supplied original formats received on 2026-12-21: [PDF](external-reviews/report-v1/deepreview-01/feedback.pdf) and [plain text](external-reviews/report-v1/deepreview-01/feedback.txt). See [metadata](external-reviews/report-v1/deepreview-01/METADATA.md) for original filenames, actual byte identities and storage authorization.
- Disposition: pending independent finding assessment. The feedback has not been validated; no finding has been accepted or rejected yet.

## report-v2 — pending successor

- Target software baseline: unchanged `v1.0.0` / `2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`; target predecessor `report-v1` at `94b46fa36038fe012a814a63f3207f8464d7c91e`, PDF SHA-256 `05e218e125e49846b890ce6e33d501c48074e4794d6292778575c02fcd1b97ae`.
- Input: `report-v1-deepreview-01`.
- Proposed workspace: `versions/report-v2/`, with `feedback/`, `plan/`, `evidence/`, `drafts/`, `reviews/`, `integrated/` and `final/` created when applicable. Intended final PDF: `versions/report-v2/final/ontouml-directkg-v1.0.0-technical-report-v2.pdf` (not yet produced).
- Status: registered pending only; no finding disposition, correction, approved revision plan, final review, owner manuscript approval or final package. Start Phase 6 with predecessor and feedback identity, independent validation and then the owner-approved revision plan before executing changes. Record future exact artifact revisions, hashes and approvals here upon completion; do not imply a new software release.
