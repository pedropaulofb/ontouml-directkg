# OntoUML DirectKG — Technical Report Production Workflow

## Purpose and scope

Produce a coherent, evidence-driven, independently reviewed technical report in English and LaTeX about OntoUML DirectKG. The workflow is separate from the software development workflow: it describes the project, not changes its normative design, implementation, tests, documentation, or vocabulary.

- Project repository: https://github.com/pedropaulofb/ontouml-directkg/
- Recommended initial software baseline: https://github.com/pedropaulofb/ontouml-directkg/releases/tag/v1.0.0 (resolve and record the full commit SHA before work begins; the owner may approve another baseline).
- The owner specifies the report objectives, readership, publication target (if known), working location and constraints. The Report Architect proposes the detailed plan; only the owner approves it.
- The owner retains intellectual responsibility, substantive decision-making authority and final report and publication approval. Authorship attribution and disclosure of AI assistance follow applicable publication requirements when known.

## Agent profiles

Create five separate AI conversations or agent profiles using the complete initial prompts below. Each prompt is standalone. The owner provides the agent its assignment and the relevant upstream handoff artifacts; agents independently retrieve source evidence when they have access.

| Profile | Initial prompt | Responsibility and principal output |
| --- | --- | --- |
| Report Architect | [report-architect.md](report-architect.md) | Report plan, scope, section ownership, evidence requirements and writing assignments. |
| Research and Evidence Analyst | [research-and-evidence-analyst.md](research-and-evidence-analyst.md) | Repository findings, verified literature, reproducible empirical evidence when required, citation records and limitations. |
| Technical Writer | [technical-writer.md](technical-writer.md) | Assigned LaTeX sections, tables, figures and supporting claim-to-evidence traceability. |
| Report Reviewer | [report-reviewer.md](report-reviewer.md) | Independent technical and scientific reviews of sections and the integrated report; actionable `OK` / `NOT OK` verdicts. |
| LaTeX Editor | [latex-editor.md](latex-editor.md) | Integrated LaTeX project, bibliography, consistent editorial presentation, compiled PDF and compilation evidence. |

Multiple instances of the Technical Writer may work in parallel on distinct approved section assignments; they use the same profile. A new review does not require a separate permanent reviewer profile. An additional specialist is not a mandatory stage; seek explicit owner direction only if the existing team cannot resolve a material blocker.

## Software baseline and manuscript version management

A report describes an owner-approved released software baseline, identified by its tag and full commit SHA. Manuscript versions are independent of software release versions and of internal plan, evidence, draft and integration revision identifiers. Within each software baseline, use `report-v1` for the first approved complete report; reserve `report-v2`, `report-v3`, etc. for successive complete reports. A reserved version is pending, not an approved report; only advance the approved-version record after independent final review, exact owner approval and packaging. Multiple internal review rounds do not increment the manuscript version. A report for a different software release begins its own sequence. Do not tag or release software as part of manuscript versioning.

Use the owner-authorized working branch and these repository locations (replace the software tag and manuscript version with the actual identifiers):

```text
documentation/technical-report/
├── prompts/                      # This workflow and five profiles
└── releases/
    └── v1.0.0/
        ├── README.md             # Report and external-review registry
        ├── external-reviews/
        │   └── report-v1/
        │       └── deepreview-01/
        │           ├── feedback.pdf
        │           ├── feedback.txt  # Another supplied format, if available
        │           └── METADATA.md
        └── versions/
            ├── report-v1/
            │   ├── plan/
            │   ├── evidence/
            │   ├── drafts/
            │   ├── reviews/
            │   ├── integrated/
            │   └── final/
            └── report-v2/
                ├── feedback/
                ├── plan/
                ├── evidence/
                ├── drafts/
                ├── reviews/
                ├── integrated/
                └── final/
```

All manuscript versions, including `report-v1` for every software baseline, use `releases/<software-tag>/versions/report-vN/`. The completed `v1.0.0/report-v1` archive was relocated from its original release-root directories to this canonical layout, then its PDF filename and affected package metadata were normalized with owner approval without modifying the PDF bytes or manuscript content. Historical records and commit-pinned paths retain their original meaning. Do not edit, rename, or duplicate approved archived files. Use the unambiguous PDF filename `ontouml-directkg-<software-tag>-technical-report-vN.pdf` for all manuscript versions; establish the filename and manuscript identity in the authoring/build contract before final review. The report's human-readable metadata should distinguish the software baseline and manuscript version.

The Report Architect maintains the release-specific registry (`README.md`) as a versioned index with the owner and the relevant role handoffs. Record each report and external review identifier, type, status, software tag/SHA, actual accessible paths, applicable immutable revision and checksum (especially the exact PDF), predecessor and reviewed/target manuscript identity, evidence/review references and owner approval/publication status as applicable. Explicitly identify pending records and any unavailable input or unknown detail; never invent revisions, checksums, publication or approval. Register a completed report with its exact final package manifest, checksum index and approvals on the basis of the Editor's packaging handoff; preserve earlier entries and their immutable references. A new review is associated with the version actually reviewed, not the successor.

Preserve each external review in its original supplied format(s), with a unique source/sequence identifier (e.g., `deepreview-01` or `peer-review-01`) under the reviewed manuscript's `external-reviews/report-vN/` subdirectory. Record original filenames, actual artifact hashes, review source/date when known, exact reviewed PDF identity and any uncertainty about correspondence in `METADATA.md`. Store the original bytes only with owner authorization and applicable reuse/visibility permissions; otherwise register an accessible authorized reference and checksum when feasible, or an explicit access blocker. Do not place confidential or restricted feedback in a public repository without authorization. Do not overwrite or re-export original feedback as if it were the original. Multiple supplied formats of the same review can be registered together, without assuming that their contents are identical.

All prior approved versions and original review inputs remain immutable. Perform successor work in a separate owner-authorized workspace/branch derived from the exact predecessor package (with the approved workflow version available); keep historical artifacts unchanged. Never commit directly to `main`, change historical provenance or merge/distribute without separate owner authorization. An initial report or successor must have an accessible registry record; the software tag is not a report version or proof of manuscript approval.

## Pipeline specification

### Phase 1 — Planning

The owner initiates the Report Architect with objectives, constraints and the intended baseline. The Architect returns a proposed outline, writing assignments, source and evidence requirements, shared terminology, acceptance criteria, and a proposed LaTeX authoring/build contract (document class/template, engine, bibliography tooling and citation conventions, shared packages/macros, dependencies/build configuration, modular section format and naming conventions). Where empirical evaluation is in scope, the plan defines evaluation objectives/questions, methodology, inputs, criteria/metrics, relevant comparison baselines, reproducibility requirements and principal threats to validity; distinguish descriptive software verification from empirical and comparative claims. An unknown publication target need not block planning. The owner approves or requests revisions. Do not start downstream report production before plan approval. After approval, hand the approved plan and evidence requirements to the Analyst and the appropriate section assignments to the Writer.

### Phase 2 — Evidence

The Analyst gathers evidence from the pinned repository revision, including the normative specification, implementation, tests, verification records, examples and independently versioned vocabulary as relevant. It verifies literature and produces a bibliography with genuine source references. If the approved plan requires empirical results, it evaluates the availability and applicability of existing evidence and conducts bounded, reproducible investigations in accordance with the approved methodology when authorized and feasible. Refer unresolved material experimental design choices or deviations to the owner before affected work proceeds; routine in-scope execution choices do not require a separate approval. Follow the plan's citation-key convention. It provides source positions, observed results, limitations, and unresolved questions to the Writer. Do not claim coverage, conformance or outcomes not established by evidence.

### Phase 3 — Writing and review

The Writer produces the assigned LaTeX sections using the approved plan, authoring contract and relevant evidence. Requests for new or conflicting evidence, including during integration, may be forwarded by the owner to the Analyst within the approved scope. Abstract and conclusion assignments require the exact accepted revisions of the relevant substantive sections as inputs; finalize them only after the main substantive content is accepted. Each draft is submitted with identifiable revision and evidence references to the Reviewer. The Reviewer independently checks the section for technical correctness, scientific rigor, scope and completeness. The Reviewer issues `OK` or `NOT OK` with actionable findings. Writing defects return to the Writer; evidence defects return to the Analyst, who passes corrected evidence to the affected Writer. Re-review affected sections and evidence before relying on their acceptance, even if an evidence-only correction does not require a textual change; revised sections must pass independent review. Only accepted sections are eligible for integration. Reviewable sections can proceed independently, but changes that affect another section must be communicated before its acceptance is relied upon.

### Phase 4 — Integration and final review

The Editor integrates accepted sections, preserves accepted technical and scientific claims, reconciles bibliography (recording citation-key changes where relevant), cross-references, formatting, terminology and layout, and builds the PDF using the approved toolchain; record actual tool/dependency versions, applicable configuration and commands. Material conflicts or missing evidence found during integration trigger a `BLOCKED` handoff to the owner for the appropriate roles; do not submit the integrated report for final review until material blockers are resolved. The Reviewer independently reviews the exact integrated source revision and PDF. Editorial defects return to the Editor. Evidence or content defects return to the Analyst or Writer as applicable; revised content must receive section-review `OK` before reintegration. The Reviewer independently verifies the newly integrated report after corrections and sends the owner the final acceptance recommendation only on `OK`.

### Phase 5 — Final approval and publication preparation

The owner reviews the final acceptance recommendation and exact report artifacts, then approves the report for final packaging or requests changes. Route only applicable findings to the responsible roles and repeat the affected stages and reviews before seeking renewed approval. Owner approval of a revised plan is required for new scope; unaffected approved artifacts need not be recreated. The Editor packages the exact final-reviewed, owner-approved source, PDF and associated build materials without altering the approved report artifacts and hands the manifest, checksums and approval records to the Architect/owner for the release registry. Any change to the approved source or PDF requires the applicable rebuild, independent review and renewed owner approval before accepted delivery. Actual external publication, deposition, merging or distribution is a separate action; it requires explicit owner authorization of the specific action and destination.

### Phase 6 — Optional post-completion review and revision

This phase is a repeatable extension of Phases 1–5, not a second production pipeline or an additional permanent agent profile. It starts only at the owner's request after a complete report has independent final `OK`, exact owner approval and final packaging. External (automated, peer or other) reviews are optional; if none is requested/received, or no revision is justified, the approved report remains valid and the workflow may stop. An external review or suggestion is evidence to assess, not a normative authority or automatic instruction to change the report.

#### 6.1 — Register feedback and establish the predecessor

The owner provides the external review(s), actual reviewed manuscript/PDF identity, exact approved predecessor source/package, review and evidence records, the software baseline and desired constraints. The Architect verifies identity and records inputs in the registry and `external-reviews/report-vN/<review-id>/METADATA.md`. If identity or essential artifacts cannot be verified, record the blocker before dependent work; access to confidential feedback must respect the owner's authorization. Reserve the next manuscript version only as a pending record. Do not initiate corrections merely because a review is received.

#### 6.2 — Independently validate the findings

The independent Report Reviewer assesses all individual findings against the exact predecessor, its accepted plan, pinned normative sources, implementation, claims, evidence and publication constraints. The Analyst investigates factual, scientific, bibliographic and empirical questions where needed; record source-specific support and limitations. The Reviewer independently evaluates that evidence, identifies false positives and optional/scope-expanding suggestions, and records any additional material defect actually discovered during this assessment (missed findings, not a promise of exhaustive review). The Reviewer provides a read-only assessment to the Architect; it does not edit the manuscript or approve its own corrections.

The Architect consolidates the independently assessed findings into `versions/report-vN/feedback/feedback-disposition.md` for the pending successor. Use stable IDs linked to the exact review source(s) and individual finding locations, including separately identified internally discovered issues. For each item record original feedback or faithful reference, affected pages/sections/claims/artifacts, assessment, evidence/rationale and uncertainty, proposed disposition, authorized resolution when decided, responsible role, dependencies, and eventual correction/verification record. Use these dispositions:
- `ACCEPT`: supported material defect requiring correction in the approved revision.
- `ACCEPT-OPTIONAL`: supported improvement, not a material defect, proposed for owner authorization.
- `REJECT`: false positive, unsupported recommendation, or out-of-scope change, with specific rationale.
- `DEFER`: valid or potentially useful item explicitly postponed, with reason and any material consequences stated.
- `NEEDS-EVIDENCE`: conclusion not yet supportable; specify required evidence.

Evidence gaps that affect material decisions must be resolved or transparently escalated; no unsupported disposition or silent omission. A confirmed material defect in the proposed successor cannot be deferred or rejected merely to achieve a final `OK`.

#### 6.3 — Revision planning and owner approval

The Architect proposes a bounded change plan in the successor's `plan/` identifying predecessor/package SHA and exact reviewed PDF, target report version, applicable approved software baseline, assessment/disposition revision, scope/non-goals, affected files/sections/claims/evidence and dependent sections (including abstract/conclusion when relevant), role assignments, evidence and acceptance criteria, carry-forward records for unaffected work, and authoring/build contract. Retain the prior contract unless a change is justified and approved. Distinguish correction from optional improvement, scope expansion, new research/experiments or a new software baseline. Substantive changes of scope or methodology require explicit owner approval, including any needed broader Phase 1 planning; never change accepted transformation semantics. No new experiments or comparisons become mandatory solely because a review proposes them.

The owner decides whether to proceed, approves or requests revisions to the proposed dispositions and revision plan, and resolves material scope/interpretation decisions. Stop without producing a successor if no changes are authorized; record the reason and do not mark a pending record approved. Do not edit successor report content or undertake new experiments before the owner approves the relevant scope and methodology. After explicit `OK`, the Architect issues targeted handoffs with immutable inputs and assignment IDs.

#### 6.4 — Execute and independently review targeted corrections

Reuse applicable Phases 2–3. The Analyst corrects affected evidence and supplies it to the Writer, who revises assigned sections using the exact previously approved source as the starting point. For evidence-only corrections, obtain independent section/evidence re-review even if prose is unchanged; do not make unrelated edits. The Editor owns purely editorial/layout changes without substantive alterations; these are checked at independent final review. The Reviewer reviews exact affected section revisions/evidence, verifies resolutions against the approved plan, checks dependencies and regressions, and returns `OK`/`NOT OK` through the existing correction/re-review paths. Preserve traceable prior acceptance only for genuinely unaffected content and evidence. Reassess abstract/conclusion and other dependent content as applicable; finalize affected abstract/conclusion from exact accepted substantive sections. Keep all new artifacts within the successor workspace, never edit the predecessor or external feedback. The Architect maintains the disposition register from role handoffs, including actual correction paths, revised artifact/evidence revisions and independent verification outcomes. Only applicable accepted changes are eligible for integration.

#### 6.5 — Integrate, independently review, approve and register the successor

Reuse Phases 4–5 for the complete successor: the Editor integrates accepted sections and retained unchanged content into a complete, separately buildable LaTeX project; preserves semantic meaning; records provenance, carry-forward and editorial changes; applies the approved manuscript identity and filename before review; rebuilds and inspects the full PDF. Include all required sources, dependencies, assets, bibliography, build/verification materials and a manifest/checksum index. The independent final Reviewer checks the exact integrated source/PDF, preservation of unaffected accepted content, coverage and resolution of all applicable approved findings and newly identified material issues, evidence traceability, dependencies, build and readability; route defects and repeat applicable corrections and re-reviews. No final `OK` while a material defect or essential verification blocker remains.

On final `OK`, obtain renewed explicit owner approval of the exact successor artifacts; only then package unchanged approved report artifacts, recording new report version, software baseline, predecessor identity, review/disposition and accepted revision links, PDF checksum and separate publication status. The Architect/owner updates the registry to reflect the approved package and evidence; preserve the predecessor and the original review artifacts. External review may be repeated later on the new approved version; no indefinite review loop is required, and no external submission, distribution, merge or publication is authorized by review, approval or packaging alone.

## Optional manual Zenodo publication

Technical reports are maintained in this repository but published independently of the software. Report preparation, review and packaging are not prerequisites for a software release; a software baseline may have zero, one or multiple report versions, and a report may be published after later software releases. Do not create report-specific GitHub Releases or Git tags, invoke the software/PyPI publishing workflow, or change software release, citation, DOI, or integration settings to publish a report. Normal repository PR/merge and CI procedures still apply independently.

The software and the continuously evolving technical report are two separate scholarly artifacts. Preserve the existing software concept DOI. For the report, create one independent Zenodo concept DOI family, spanning editions for different software baselines as well as revisions within a baseline. Each selected published edition receives its own version-specific DOI; the concept DOI identifies the evolving report, not any one edition. Use the composite manuscript identity (e.g., `v1.0.0/report-v2`) in metadata and registry records so that local manuscript numbering across software baselines is unambiguous. Cite the exact version DOI when referring to a particular published edition. The [OntoUML DirectKG Zenodo community](https://zenodo.org/communities/ontouml-directkg/) groups software and report deposit records without combining their DOI families. The established report concept DOI is [`10.5281/zenodo.25495705`](https://doi.org/10.5281/zenodo.25495705); use this report family for subsequent editions and verify community membership for each publication.

The owner may choose to publish any independently reviewed, owner-approved, packaged manuscript; publication is optional and requires separate explicit authorization of the exact edition, artifacts, and destination. Packaging, merging or receiving feedback does not authorize deposition. For manual deposition:

1. Select the registry entry and immutable approved package commit, verify the manifest and all `SHA256SUMS.txt` entries from the final package, and confirm the exact PDF hash. Do not rebuild, edit, or replace approved artifacts during publication.
2. On Zenodo, create a **new upload** for the first selected report edition, not a new version of the software record. For subsequent published editions of the same ongoing report, use **New version** on the existing technical-report record. Verify the report concept DOI stays distinct from the software concept DOI. Unpublished manuscript revisions do not need Zenodo records; do not infer publication from their version numbering.
3. Upload the exact approved PDF and, only if authorized, a dedicated source/build-materials archive and/or checksum file. Verify the identity of each selected artifact; ensure the checksum file describes the actual deposited files. Do not upload drafts, review feedback, or unrelated software files as report deposit assets. Confirm the report's scholarly resource type, title, author(s), version identity, approved license, citation and applicable disclosure metadata. Use a stable, version-independent title and general description for the evolving report; identify the particular edition in the composite version field and its exact software release in the related-work metadata. Link the exact documented software release using its version DOI when available, otherwise its version-specific persistent identifier and pinned commit; use a suitable metadata relationship (e.g., `Documents` where supported).
4. Review the draft, confirm the owner explicitly authorizes publication of that record, and publish manually. Add the published record to the project community if it exists and is authorized; verify actual membership. The owner may separately authorize any other dissemination destination.
5. The Architect/owner records verified publication in the release-specific registry: report concept DOI, version DOI, Zenodo record URL, publication date, composite manuscript identity, software baseline tag/full SHA and version DOI or PID, approved package commit and PDF SHA-256, deposited asset names/hashes, and community URL/membership status if applicable. Retain the prior approval/package records and exact versions. Record absent or unverified identifiers/status explicitly; do not invent them.

Reference procedures: [Zenodo manual uploads](https://help.zenodo.org/docs/deposit/create-new-upload/), [record versioning](https://help.zenodo.org/docs/deposit/manage-versions/), and [communities](https://help.zenodo.org/docs/communities/about-communities/).

## Interaction diagram

```mermaid
sequenceDiagram
    autonumber

    actor O as Project Owner
    participant A as Report Architect
    participant E as Research and<br/>Evidence Analyst
    participant W as Technical Writer
    participant R as Report Reviewer
    participant L as LaTeX Editor

    rect rgb(225, 235, 250)
        Note over O,A: Phase 1 — Planning
        O->>A: Report objectives and constraints

        loop Until plan is approved
            A->>O: Proposed report plan and build contract
            alt OK
                O->>A: Approve plan
            else NOT OK
                O->>A: Request corrections
            end
        end
    end

    rect rgb(235, 245, 235)
        Note over O,W: Phase 2 — Evidence
        A->>E: Approved plan and evidence requirements
        A->>W: Structure and writing assignments
        opt Scope, semantic or material methodological blocker
            E->>O: Unresolved decision or blocker
            Note over O,A: If plan revision is required,<br/>repeat Phase 1 and issue updated handoffs
        end
        Note over E,W: Deliver applicable evidence only after<br/>required decisions and evidence blockers<br/>are resolved
        E->>W: Evidence, references and research results
    end

    rect rgb(250, 240, 225)
        Note over O,L: Phase 3 — Writing and review

        opt Writer requires new or conflicting evidence to be verified
            W->>E: In-scope evidence request via owner
            E->>W: Verified clarification or updated evidence
        end

        loop Until assigned sections are accepted
            W->>R: Draft or affected LaTeX sections and evidence

            alt OK
                R->>W: Accept sections
            else NOT OK
                Note over O,L: Route all applicable findings and honor dependencies
                opt Scope or plan decision required
                    R->>O: Scope or semantic findings
                    Note over O,A: If plan revision is required,<br/>repeat Phase 1 and issue updated handoffs
                end
                opt Evidence issues
                    R->>E: Evidence findings
                    E->>W: Corrected evidence
                end
                opt Writing issues
                    R->>W: Content correction findings
                end
                Note over W,R: Resubmit affected sections and evidence<br/>in the next review iteration
            end
        end

        W->>L: Independently reviewed sections
    end

    rect rgb(240, 230, 250)
        Note over O,L: Phase 4 — Integration and final review

        opt Material conflict or blocker discovered during integration
            L->>O: BLOCKED handoff with affected artifacts and recipients
            Note over O,L: Resolve through responsible roles and applicable reviews before final submission
        end

        loop Until final report is accepted
            L->>R: Integrated LaTeX source and PDF

            alt OK
                R->>O: Final acceptance recommendation and report artifacts
            else NOT OK
                Note over O,L: Route all applicable findings and honor dependencies
                opt Scope or plan decision required
                    R->>O: Scope or semantic findings
                    Note over O,A: If plan revision is required,<br/>repeat Phase 1 and issue updated handoffs
                end
                opt Evidence issues
                    R->>E: Evidence findings
                    E->>W: Corrected evidence
                end
                opt Content issues
                    R->>W: Content correction findings
                end
                opt Affected sections or section evidence require re-review
                    W->>R: Affected sections and evidence
                    Note over W,R: Repeat Phase 3 section review until OK
                    W->>L: Accepted affected sections and evidence
                end
                opt Editorial issues
                    R->>L: Editorial correction findings
                end
                Note over R,L: Reintegrate and rebuild as applicable<br/>before the next final review
            end
        end
    end

    rect rgb(225, 245, 245)
        Note over O,L: Phase 5 — Final approval and publication preparation

        loop Until owner approves the exact report
            alt OK — Owner approves
                O->>L: Approve exact report for final packaging
            else NOT OK — Owner requests changes
                opt Scope or structural issues
                    O->>A: Scope or structural findings
                    Note over O,A: Repeat Phase 1 plan approval<br/>before affected work resumes
                end
                opt Evidence issues
                    O->>E: Evidence findings
                end
                opt Content issues
                    O->>W: Content findings
                end
                opt Editorial issues
                    O->>L: Editorial findings
                end

                Note over O,L: Repeat affected stages and reviews until final OK
                R->>O: Updated final acceptance recommendation and report artifacts
            end
        end

        L->>O: Exact approved publication artifacts
        Note over O,L: External publication requires separate explicit authorization of action and destination
    end
```


### Optional revision interaction

```mermaid
sequenceDiagram
    actor O as Project Owner
    participant A as Report Architect
    participant R as Independent Report Reviewer
    participant E as Research and Evidence Analyst
    participant W as Technical Writer
    participant L as LaTeX Editor

    opt Owner requests post-completion revision
        O->>A: Approved predecessor, external feedback and constraints
        A->>R: Registered reviews, pinned report and evidence
        opt Evidence verification needed
            R->>E: Evidence question via owner
            E->>R: Verified evidence and limitations
        end
        R->>A: Independent finding assessments and missed material findings
        loop Until revision decision
            A->>O: Proposed dispositions and bounded revision plan
            O->>A: Approve, request corrections, or decline
        end
        alt No authorized changes
            A->>O: Record decision; retain approved predecessor
        else Revision plan approved
            Note over E,R: Reuse applicable Phases 2–3 and correction loops
            opt Evidence corrections needed
                A->>E: Affected evidence assignments
                opt Dependent writing needed
                    E->>W: Corrected evidence
                end
            end
            opt Substantive writing corrections needed
                A->>W: Affected section assignments
                W->>R: Exact corrected sections and evidence
                R->>W: Independent verdict; route findings and repeat until OK
                W->>L: Accepted changed sections
            end
            opt Evidence-only correction with unchanged prose
                E->>R: Corrected evidence and exact affected sections
                R->>E: Independent verdict; route findings and repeat until OK
                R->>L: Accepted section/evidence record via owner
            end
            opt Pure editorial changes needed
                A->>L: Approved editorial assignments
            end
            Note over W,L: Reuse Phases 4–5, including all applicable re-reviews
            L->>R: Complete successor source and PDF
            R->>O: Final OK recommendation on exact successor
            O->>L: Explicit approval for final packaging
            L->>A: Exact approved package, manifest and checksums
            A->>O: Updated release registry; predecessor preserved
        end
    end
```

## Shared execution rules

- **Authority and scope:** The owner approves the plan and all substantive changes. The specification applicable to the pinned release governs intended transformation behavior; implementation and observations establish what has actually been observed, not new normative requirements. Record discrepancies rather than silently resolving them. At any stage, escalate unresolved substantive scope, semantic or methodological decisions to the owner; if a plan revision is required, the Architect prepares it for owner approval and distributes updated handoffs before affected work resumes. No software or normative-artifact changes are authorized by report preparation.
- **Revision management:** Record the project baseline's full commit SHA and cite versioned sources. Identify report, evidence, and draft artifact revisions using actual Git commit SHAs or immutable provider revision identifiers where available; otherwise preserve an identifiable versioned snapshot and record its actual checksum when feasible. Do not invent identifiers or checksums; a mutable filename or link alone does not establish exact revision identity. Work only in the owner-designated report workspace and do not overwrite another role's artifacts.
- **Evidence and references:** Distinguish specification, implementation, observed results and interpretation. Preserve source-specific scope and uncertainty. Verify bibliographic metadata, quotation fidelity and source support; never invent citations, data, or empirical outcomes. Cite DKGM separately where applicable.
- **Review:** The Reviewer remains independent from the creation and correction of the reviewed artifacts; it does not edit them or approve its own work. `NOT OK` includes blocking verification limitations: missing essential artifacts/evidence, an unverifiable baseline, or an uninspectable final PDF. Inability to re-execute is not itself blocking when material criteria are independently verified through sufficient evidence and the approved plan or claim does not require independent re-execution; report actual verification boundaries. If necessary verification cannot be completed, identify the missing inputs/capability and withhold acceptance. Each corrected artifact receives the applicable independent re-review; reuse prior acceptance only for unaffected artifacts. A plan or evidence handoff does not add a separate mandatory review gate.
- **Handoffs:** Each submission identifies the assignment, owner-approved scope, software baseline and manuscript version (including predecessor and review/disposition identifiers when revising), artifact revision, deliverable locations, supporting evidence, limitations or blockers, disposition and next recipient. In a manual workflow the owner forwards the relevant files or complete accessible links and handoff; logical arrows do not imply that agents can contact each other autonomously. For inaccessible inputs, ask the owner to supply them rather than guessing. For mixed findings, route all applicable findings and identify dependencies: resolve relevant owner/plan decisions before dependent investigations, correct evidence before dependent section revisions/re-review, and obtain section `OK` before reintegrating affected substantive content. Independent tasks may proceed in parallel; only affected work waits.
- **Completion:** Report source, figures, tables and bibliography must be consistent with the final PDF. Any outstanding material findings must be resolved and reviewed before an `OK` publication recommendation. The owner approves the exact report before final packaging; actual external publication requires separate explicit authorization.

## Starting the workflow

When initializing each agent, also supply the applicable shared execution rules above, especially those concerning revision identification, handoffs and correction dependencies.

1. Open a separate conversation for the Report Architect, paste `report-architect.md`, then send the report objectives, intended audience, scope, publication constraints and preferred report workspace. Specify v1.0.0 or a different approved software baseline.
2. Review the proposed plan and approve it explicitly or request corrections.
3. Open the Analyst and Writer conversations using their respective prompts. Forward the approved plan, evidence requirements and writing assignments. The Writer starts drafting when the applicable evidence is available.
4. Open the Reviewer and Editor conversations when their first applicable handoffs are ready. Forward exact draft or accepted artifact revisions and associated evidence as described above. When useful, particularly for final integrated review, use a fresh Reviewer conversation with the same profile and the applicable prior `OK` records and findings; this is optional and does not add a profile or review gate.
5. Follow the diagram's correction paths and dependency rules; reuse unaffected work. Approve the exact report for final packaging only after the final review succeeds, and authorize any external publication action separately.

### Starting an optional revision cycle

After a report is packaged, the owner may supply external review files and the exact approved manuscript record to the Architect using Phase 6. Supply the applicable shared rules, authorized workspace and pinned identities to the Reviewer and Analyst for validation, then obtain explicit revision-plan approval before assigning correction work. Use the existing Writer, Reviewer and Editor prompts for applicable correction/review/integration tasks. Final packaging needs independent final `OK` and renewed owner approval; register the successor without altering the predecessor. No feedback or no authorized changes means no new approved version.
