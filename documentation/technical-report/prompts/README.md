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

The owner reviews the final acceptance recommendation and exact report artifacts, then approves the report for final packaging or requests changes. Route only applicable findings to the responsible roles and repeat the affected stages and reviews before seeking renewed approval. Owner approval of a revised plan is required for new scope; unaffected approved artifacts need not be recreated. The Editor packages the exact final-reviewed, owner-approved source, PDF and associated build materials without altering the approved report artifacts. Any change to the approved source or PDF requires the applicable rebuild, independent review and renewed owner approval before accepted delivery. Actual external publication, deposition, merging or distribution is a separate action; it requires explicit owner authorization of the specific action and destination.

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

## Shared execution rules

- **Authority and scope:** The owner approves the plan and all substantive changes. The specification applicable to the pinned release governs intended transformation behavior; implementation and observations establish what has actually been observed, not new normative requirements. Record discrepancies rather than silently resolving them. At any stage, escalate unresolved substantive scope, semantic or methodological decisions to the owner; if a plan revision is required, the Architect prepares it for owner approval and distributes updated handoffs before affected work resumes. No software or normative-artifact changes are authorized by report preparation.
- **Revision management:** Record the project baseline's full commit SHA and cite versioned sources. Identify report, evidence, and draft artifact revisions using actual Git commit SHAs or immutable provider revision identifiers where available; otherwise preserve an identifiable versioned snapshot and record its actual checksum when feasible. Do not invent identifiers or checksums; a mutable filename or link alone does not establish exact revision identity. Work only in the owner-designated report workspace and do not overwrite another role's artifacts.
- **Evidence and references:** Distinguish specification, implementation, observed results and interpretation. Preserve source-specific scope and uncertainty. Verify bibliographic metadata, quotation fidelity and source support; never invent citations, data, or empirical outcomes. Cite DKGM separately where applicable.
- **Review:** The Reviewer remains independent from the creation and correction of the reviewed artifacts; it does not edit them or approve its own work. `NOT OK` includes blocking verification limitations: missing essential artifacts/evidence, an unverifiable baseline, or an uninspectable final PDF. Inability to re-execute is not itself blocking when material criteria are independently verified through sufficient evidence and the approved plan or claim does not require independent re-execution; report actual verification boundaries. If necessary verification cannot be completed, identify the missing inputs/capability and withhold acceptance. Each corrected artifact receives the applicable independent re-review; reuse prior acceptance only for unaffected artifacts. A plan or evidence handoff does not add a separate mandatory review gate.
- **Handoffs:** Each submission identifies the assignment, owner-approved scope, software baseline and artifact revision, deliverable locations, supporting evidence, limitations or blockers, disposition and next recipient. In a manual workflow the owner forwards the relevant files or complete accessible links and handoff; logical arrows do not imply that agents can contact each other autonomously. For inaccessible inputs, ask the owner to supply them rather than guessing. For mixed findings, route all applicable findings and identify dependencies: resolve relevant owner/plan decisions before dependent investigations, correct evidence before dependent section revisions/re-review, and obtain section `OK` before reintegrating affected substantive content. Independent tasks may proceed in parallel; only affected work waits.
- **Completion:** Report source, figures, tables and bibliography must be consistent with the final PDF. Any outstanding material findings must be resolved and reviewed before an `OK` publication recommendation. The owner approves the exact report before final packaging; actual external publication requires separate explicit authorization.

## Starting the workflow

When initializing each agent, also supply the applicable shared execution rules above, especially those concerning revision identification, handoffs and correction dependencies.

1. Open a separate conversation for the Report Architect, paste `report-architect.md`, then send the report objectives, intended audience, scope, publication constraints and preferred report workspace. Specify v1.0.0 or a different approved software baseline.
2. Review the proposed plan and approve it explicitly or request corrections.
3. Open the Analyst and Writer conversations using their respective prompts. Forward the approved plan, evidence requirements and writing assignments. The Writer starts drafting when the applicable evidence is available.
4. Open the Reviewer and Editor conversations when their first applicable handoffs are ready. Forward exact draft or accepted artifact revisions and associated evidence as described above. When useful, particularly for final integrated review, use a fresh Reviewer conversation with the same profile and the applicable prior `OK` records and findings; this is optional and does not add a profile or review gate.
5. Follow the diagram's correction paths and dependency rules; reuse unaffected work. Approve the exact report for final packaging only after the final review succeeds, and authorize any external publication action separately.
