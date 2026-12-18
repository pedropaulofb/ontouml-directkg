# OntoUML DirectKG — Documentation Structure and Location Specification

**Document version:** 2.0  
**Status:** Active documentation structure.<br>
**Prepared:** 21 October 2026.  
**Repository:** [pedropaulofb/ontouml-directkg](https://github.com/pedropaulofb/ontouml-directkg).  
**Inspected default branch:** `main`.  
**Historical inspection commit:** `7870042a02e094dca772d6fdd6570ad7b2d02578` (21 October 2026; [N0], [R1]).<br>
**Current adopted normative baseline:** [N3], `documentation/specification/transformation-specification.md`, titled *OntoUML DirectKG Current Specification*, **Status: Consolidated normative baseline**, **Consolidated: 2026-12-08**, at `f115dbe04ace1bb5e9d550886fb564e52c234a4f` (issue #54 omission of generated local filesystem artifact locations in provenance). No numbered specification revision or DirectKG release version is asserted by that header.<br>
**Historical baseline adoption / C2 maintenance:** 26 November 2026; adopted [N1] (Consolidated 2026-11-26, at `3156ff81731a7ee5b4720245380bc2ccb72dcaf1`), verified byte-identical on `main` at `1a956c5f23dc3008017c02a55f410c9318df92ba` ([R3]).<br>
**Stage A documentation conventions and baseline reconciliation:** 2026-12-07; incorporates owner-approved conventions DC01–DC11 and clarifications ([I9]), and verifies [N2] byte-identical on `main` at `12e351b6166096eb8969d061d798e248de573b9f` ([R4]). Historical evidence remains tied to its original revision.<br>
**Issue #36 D06 reconciliation:** 2026-12-09; incorporates the owner-approved bounded layout exception D06 ([I36]), designating root `examples/` as the canonical repository location for self-contained real-world evaluation result packages and updating P23 and directly affected canonical-location, maintenance, and verification clauses while preserving the existing page inventory, navigation, framework, and unaffected responsibilities.

**Workflow maintenance — 2026-10-30:** Current role references follow the [agent workflow](../prompts/README.md). The evidence inventory and commit-pinned sources below retain their historical inspection context; discover the latest accepted specification directly from GitHub for new work. This maintenance changes workflow references only, not page responsibilities or transformation behavior.

## 1. Purpose, authority, and scope

This document governs the organization, repository locations, page responsibilities, navigation, content traceability, writing and content conventions, and maintenance conventions of DirectKG documentation. It supplies a page-level plan for subsequent documentation work. It does not create the pages or establish a working documentation website.

Four kinds of material have separate authority:

| Material | Authority and responsibility |
| --- | --- |
| Current normative DirectKG specification | Defines transformation behavior, accepted controls, defaults, diagnostics, and product boundaries. The Architect owns its consolidation and registration, subject to independent Architect Reviewer validation. Its §1 identifies §§2–16 as accepted scope and behavior. |
| This structure specification | Defines where and how that behavior is documented. It cannot amend transformation semantics, select unspecified APIs, or resolve a pending product decision. |
| Public user and developer documentation | Explains the accepted behavior and, where verified, its implemented use. It is derived guidance and reference material, not a second transformation specification. |
| Historical handoffs, open-design-issues notes, and workflow prompts | Preserve history or govern their respective workflows. Their proposals and alternatives do not establish accepted transformation requirements. |

For an owner-approved architectural decision, the Architect registers the decision and obtains Architect Reviewer OK for the exact scope and revision. The Documentation, Test and Implementation Engineers use the Architect's unified handoff and may proceed independently, each with its own reviewer. Documentation and testing logically prepare implementation. Retrieve authoritative repository files directly from GitHub. If the decision and registered baseline conflict, identify exact passages and obtain an explicit resolution through the Architect; documentation authors must not reconstruct or edit the normative baseline. [N3] §1; [W1]; [W2]

This document excludes documentation-page drafting, website configuration or deployment, source-code implementation, package design, test-suite design, and changes to Documentation Engineer or Reviewer prompts. It establishes no implementation waves, release schedule, or new software functionality.

## 2. Evidence baseline and source authority

### 2.1 Repository findings

The complete recursive tree at the inspected commit was available and was not truncated. GitHub identified `main` as the default branch. The commit is dated 21 October 2026 and adds the October 21 handoffs while archiving earlier ones. Authority is established by the specification's own status and §1, supported at that historical revision by the then-active specification-maintenance workflow; the filename and commit date alone are insufficient. [R1]; [N0]; [P1]; [P2]

| Observed material | Finding and consequence |
| --- | --- |
| `documentation/specification/2026-10-21 - specification handoff.md` | Then-current repository consolidated normative baseline ([N0]). Documentation requirements include DOC-FRAMEWORK in §2.3 and explicit explanation obligations throughout the rule sections. |
| `documentation/specification/2026-10-21 - remaining decisions handoff.md` | Identifies itself as non-normative and incompletely reconciled. It is not a source of additional accepted requirements and cannot override the consolidated baseline. |
| `documentation/specification/2026-10-21 - test suite structure.md` | Separate proposed test-organization specification, conditional on approval. It records an earlier inspection commit. Its historical paths and observations are not current-repository facts. |
| `documentation/specification/archive/` | Earlier specification and remaining-decisions handoffs. Retain as history. |
| `documentation/specification/prompts/` | Historical prompt location at this inspected revision. Current role-specific prompts are in `documentation/prompts/`; retired workflow instructions remain only as history. |
| `dkgm-vocabulary-v0.1.0.ttl` | Historical baseline artifact; its concrete URI did not settle the then-unselected normative import target. The 2026-10-24 decision now fixes the identity under DK-GEN-04 and corrects the current versioned artifact in place. See §11. |
| `logos/`; `LICENSE`; `.gitignore` | Existing branding, repository license, and ignore rules. The ignore rules already cover root `/site`; template comments about documentation tools do not establish an implemented toolchain. |

At the historical inspection [R1], there was no README, public documentation source tree, Zensical/MkDocs configuration, Python source/package, package/dependency manifest, CLI implementation, test suite, or GitHub Actions workflow in that tree. GitHub repository metadata reported `has_pages: false` and no homepage on the inspection date. No repository-hosted documentation website was identified. These observations do not establish whether unrelated external documentation exists. [R1]; [R2]

At the original inspection, no usable local checkout was available; the historical repository conclusions are pinned to [R1]. No newer consolidated specification was supplied at that time. The baseline's authority is its explicit normative designation, not an assumption that unseen later decisions cannot exist.

**Historical baseline check (C2 — 2026-11-26):** [R3] contains the active `transformation-specification.md`, `open-design-issues.md`, `documentation-structure.md` and `test-suite-structure.md` under `documentation/specification/`, and repository documentation sources, README, package metadata, Zensical configuration and documentation publication workflow. At [R3], the active transformation specification was byte-identical to [N1] and the active open-design-issues record reported no unresolved design issues. These were repository-content observations at [R3], not claims of runtime conformance, successful site build or deployment. The original inventory and target layout in §5.1 retain their historical inspection and planning context.

**Historical baseline check (Stage A — 2026-12-07):** [R4] contains the active `transformation-specification.md` (Consolidated 2026-12-02, byte-identical to [N2]), `open-design-issues.md` (reporting no unresolved design issues), `documentation-structure.md`, `test-suite-structure.md`, public site sources, `README.md`, `zensical.toml`, package metadata, and publication workflows. These are repository-content observations at [R4], not claims of complete runtime conformance, live site publication, or completed Stage B editorial harmonization of existing public pages.

### 2.2 Citation conventions

Current requirements, rule IDs, and section numbers refer to [N3] at the adopted baseline revision. Historical inspection findings and historical source references remain tied to [R1] and [N0]; C2 baseline-check observations remain tied to [R3] and [N1]. The source register at the end supplies immutable commit-pinned repository links for internal historical traceability and official tooling references (consistent with §8.3 and §8.8). Public user-facing documentation does not use commit-pinned links and follows §8.8. When a later consolidated baseline is adopted, refresh the baseline identification and affected traceability entries; do not silently reinterpret an old citation as a different revision.

## 3. Accepted foundations and organizational choices

### 3.1 Accepted project requirements

| Foundation | Accepted requirement and boundary | Source |
| --- | --- | --- |
| Website generator | Zensical provides the documentation website. | DOC-FRAMEWORK, §2.3 |
| Python API reference | mkdocstrings automatically generates Python API references from source code and docstrings. | DOC-FRAMEWORK, §2.3 |
| Repository integration | Documentation is maintained alongside source code in the project's GitHub repository. | DOC-FRAMEWORK, §2.3 |
| Publication | Documentation is automatically published through GitHub Pages. | DOC-FRAMEWORK, §2.3 |
| Product interfaces | Both a Python library and CLI are required. Exact package structure, supported Python versions, packaging, and most Python API names and types are unspecified. | §§2.2, 15 |
| Input and output scope | VP-plugin 0.5.3-style JSON with the bounded language enrichment is the supported baseline. RDF 1.1 Turtle is the sole officially supported ontology serialization; provenance sidecars use Turtle and diagnostic exports use JSON. | §§3.2–3.3; DK-GEN-10; DK-DIAG-04 |
| Semantic boundaries | DirectKG transforms structurally processable source information without becoming an OntoUML semantic validator. No general OWL profile guarantee is established. | §§3.3–3.4; DK-DIAG-02, 07 |

No separate theme, custom visual design, documentation dependency versions, configuration filename, public-source subdirectory, navigation scheme, or publication-workflow filename is selected by §2.3. None is inferred from archived notes or the existing ignore-file template. General application CI/CD and deployment remain unspecified under §2.2; the explicit documentation-publication obligation is an exception to that general boundary.

### 3.2 Choices made by this structure specification

Use a short starting path, task-oriented guides for the CLI and Python library, and a unified Reference hierarchy ([I62]). Group construct-specific transformation mappings separately from shared conversion and configuration contracts. Give the Python API and the project and vocabulary persistent identifiers their own entries under Reference.

Use `documentation/site/` for public site sources, alongside the existing internal `documentation/specification/`. Use root `zensical.toml` as the single authoritative site configuration and navigation definition. Reserve `.github/workflows/docs.yml` for the eventual documentation publication connection. These choices govern documentation organization.

Use Zensical's ordinary presentation without requiring theme customization or additional navigation/generation plugins. This specification adds no alternative framework, API generator, hosting service, versioned-site system, or documentation extension stack.

### 3.3 Verified tooling feasibility

Official documentation checked on 21 October 2026 confirms that Zensical supports a configured source directory and separate output directory, and explicit nested navigation with paths relative to the source directory. It documents mkdocstrings integration and automatic publication through GitHub Actions to GitHub Pages. The Python handler supports API-object directives in Markdown and configurable source discovery. [T1]–[T4]

These are verified tooling capabilities, not evidence of installed dependencies or a successful DirectKG build. The selected versions and the real package layout still require validation during authorized implementation. A curated Markdown API entry page with mkdocstrings directives is sufficient; automatic module-tree discovery and an additional page-generation plugin are not required by this plan.

## 4. Audiences and reading paths

| Audience | Primary need | Entry path |
| --- | --- | --- |
| Visitor exploring the project's purpose or potential uses | Understand why DirectKG exists, the design choices behind it, and how its result might fit their work. | Home → Why DirectKG? → DirectKG and gUFO, Getting started, or Examples. |
| First-time OntoUML modeler | Understand the product, input scope, and first conversion when runnable usage exists. | Home → Getting started → Input requirements → relevant topic under Transformation mappings. |
| CLI operator | Run conversions, select controls, retain diagnostics, and interpret delivery failures. | Command-line interface → Configuration options → Diagnostics and recovery. Consult Metadata and provenance as needed. |
| Python integrator | Integrate conversion, equivalent transformation controls, diagnostics, and separate exports. | Python library → Configuration options → Python API. |
| Ontology engineer or output consumer | Understand the domain graph, inferential semantics, identity, preservation limits, and reasoning consequences. | DirectKG and gUFO or Semantics and limitations → Transformation mappings → Output formats and guarantees. |
| Contributor or maintainer | Find authoritative sources and verified development/documentation practices. | Contributing → current specification and this structure specification in the repository. |

Installation belongs in Getting started and uses a supported installation mechanism. For a numbered software release, prepare the instructions for its intended distribution under §8.9. Do not create separate installation, tutorial, FAQ, troubleshooting, architecture, or release-documentation sections without a distinct content need. Initial troubleshooting belongs with the relevant guide or diagnostic reference.

## 5. Repository-relative location specification

### 5.1 Status notation

- **E — existing:** observed at the inspected commit.
- **P — planned:** destination selected here; no file or working feature is implied.
- **C — conditional:** a planned file or asset whose usable content depends on implementation or a further accepted decision.
- **G — generated:** eventual build output, not an authored source tree.

In the historical target layout below, all public Markdown pages were planned. The notation records the original inspection/planning status, not present-day file availability; active specification paths are identified in §2.1. The tree specifies source locations. Section 6 defines the active navigation hierarchy independently of those directories. Directories marked P include their displayed planned contents. Example-data filenames and future API subdivisions follow the conventions in §§8–9 and are not fabricated package/module names.

```text
README.md                                                   [P]
zensical.toml                                               [P]
.github/workflows/docs.yml                                  [P]
.gitignore                                                  [E]
LICENSE                                                     [E]
dkgm-vocabulary-v0.1.0.ttl                                   [E]
logos/                                                      [E: retain existing branding files]
documentation/                                             [E]
  specification/                                           [E]
    2026-10-21 - specification handoff.md                    [E: normative baseline]
    2026-10-21 - remaining decisions handoff.md              [E: non-normative state]
    2026-10-21 - test suite structure.md                     [E: separate structural proposal]
    archive/                                               [E: retain historical handoffs]
    prompts/                                               [E: retain workflow prompts]
    ontouml-directkg-documentation-structure.md              [P: approved home for this document]
  site/                                                    [P: public source root]
    index.md                                               [P]
    why-directkg.md                                        [P]
    directkg-and-gufo.md                                   [P]
    getting-started.md                                     [P/C]
    guides/                                                [P]
      cli.md                                               [P/C]
      python.md                                            [P/C]
      metadata-and-provenance.md                            [P/C]
    concepts/                                              [P]
      semantics.md                                         [P]
    mapping/                                               [P]
      classes.md                                           [P]
      higher-order.md                                      [P]
      attributes-and-datatypes.md                           [P]
      relations.md                                         [P]
      inverses.md                                          [P]
      property-features.md                                 [P]
      derivations-and-chains.md                             [P]
      mereology.md                                         [P: concrete vocabulary URI selected]
      instantiation.md                                     [P]
    reference/                                             [P]
      input.md                                             [P]
      output.md                                            [P]
      controls.md                                          [P]
      identifiers.md                                       [P]
      persistent-identifiers.md                            [P: approved PID reference]
      text.md                                              [P]
      diagnostics.md                                       [P]
      api/                                                 [P]
        index.md                                           [P/C: curated API-generation entry point]
    examples/                                              [P]
      index.md                                             [P/C]
      files/                                               [P/C: downloadable example data]
    assets/                                                [P]
      images/                                              [P/C: published images only as needed]
    development/                                           [P]
      contributing.md                                      [P/C]
site/                                                      [G: eventual rendered site output]
```

### 5.2 Responsibilities outside public pages

| Path | Responsibility |
| --- | --- |
| `README.md` | Brief repository entry: product purpose, truthful implementation/release status, concise authorship, licensing, and AI-assisted development disclosure, links to Why DirectKG?, Getting started, and registered PIDs (such as the published site, repository, issue tracker, and distribution under §§8.8–8.9), and a direct link to the maintained current normative specification on `main` following §8.8. Exclude internal agent-workflow details, commit-pinned links, and routine consulted-revision footers (§8.3). Link to detailed controls and mappings rather than copying them. The README also serves as the immutable PyPI long description for a built release (§8.9). |
| `zensical.toml` | Own site identity, source/output roots, explicit navigation, approved rendering settings, and mkdocstrings connection to real Python source. No parallel independent `mkdocs.yml` or distributed navigation files are needed. |
| `.github/workflows/docs.yml` | Own the eventual automated documentation build/publication connection to GitHub Pages. Workflow internals, triggers, permissions, and versions are for a later implementation task. |
| `documentation/specification/documentation-structure.md` | Stable repository destination for the approved structural plan and its obligation/location traceability. Saving the deliverable elsewhere for review does not create this repository path. |
| Existing handoffs, archives, and workflow prompts | Retain handoffs and `archive/` in `documentation/specification/`. Active workflow prompts reside in the adviser, architect, documentation, test, and implementation directories under `documentation/prompts/`, each with its own archive, outside the public documentation build. The repository inventory and tree in §§2.1 and 5.1 describe the historical inspected revision. |
| `examples/` | Canonical repository location for self-contained real-world evaluation result packages under the bounded D06 exception ([I36]), hosted outside `documentation/site/` so each downloadable input and captured transformation artifact has one canonical repository copy without duplication into `documentation/site/examples/files/`. Package `README.md` files are public documentation governed by DC01–DC12 as applicable (§§8, 10, and 12). |
| `documentation/verification/` | Internal evaluation and verification records outside `documentation/site/` holding exact source and execution revisions, empirical coverage matrices, verification evidence, and review traceability (§8.3). May reference canonical artifacts under `examples/` without duplicating them. |
| Existing vocabulary and `branding/` | Retain canonical repository artifacts. Public pages can link to the vocabulary as repository evidence; website prose does not edit it or finalize its persistent identity. Reuse branding; any image copy needed under public assets is derived from the existing original. |
| Root `site/` | Rendered HTML, generated API output, and copied publication assets. Keep outside the source root and out of committed documentation sources. Existing `/site` ignore coverage supports this placement. |

The public build root is `documentation/site/`, not all of `documentation/`. Excluding internal material from navigation alone is insufficient: it must remain outside the public content source and any broad include mechanism. Keep internal traceability records, detailed historical verification evidence, decision histories, and internal agent-workflow materials outside `documentation/site/` rather than placing them in unlisted or hidden website pages (§8.3).

## 6. Navigation and page inventory

### 6.1 Navigation contract

The owner-approved order is **Home**, **Why DirectKG?**, **DirectKG and gUFO**, **Getting started**, **Guides**, **Semantics and limitations**, **Reference**, **Examples**, **Contributing** ([I62]).

- **Guides** contains **Command-line interface** and **Python library**, in that order.
- **Reference** contains **Transformation mappings**, **Conversion and configuration**, **Python API**, and **Persistent identifiers and redirects**, in that order. The first two entries are groups. The latter two link directly to their pages.
- The sidebar uses the existing Zensical navigation and the page paths below.

The tables below define page order within each group and the complete inventory of 27 public pages. Each page appears once in navigation. Their paths are repository-relative. Configuration entries remove the `documentation/site/` prefix because Zensical navigation paths are relative to `docs_dir`. The entry page is `index.md` within that source root.

Section names shown in bold are planned page sections. Preserve their meaning and stable heading anchors, particularly where §7 cites them. Other headings can be added inside the assigned topic boundaries.

### 6.2 Orientation and guides

| ID / navigation title | Repository-relative path | Audience and distinct purpose | Principal content and source boundary |
| --- | --- | --- | --- |
| P01 · Home | `documentation/site/index.md` | All readers; orientation and route selection. | Domain-oriented conversion purpose, CLI/library targets, current availability, concise input/output scope, links to the starting path, semantic limits, and reference. Summarize the practical motivation and link prominently to P26. Keep related-approach comparisons brief and faithful to §§2–3, adding a contextual link to P27 in **Relationship to other approaches**. |
| P26 · Why DirectKG? | `documentation/site/why-directkg.md` | Visitors exploring the project's motivation, design, or fit for their work. | **The story behind DirectKG**, **The ideas behind the transformation**, **Designed for different needs**, **Designed with FAIRness in mind**, **Who is DirectKG for?**, **What can you use DirectKG for?** Own the project rationale, intended audiences, and representative use cases approved in [I50]. Retain a motivation-level acknowledgment of gUFO and link to P27 rather than reproducing the detailed comparison. Link to authoritative technical guidance and verified examples for capabilities and limitations. Place immediately after P01 and link from Home and the root README. |
| P27 · DirectKG and gUFO | `documentation/site/directkg-and-gufo.md` | Modelers, ontology engineers, and evaluators comparing DirectKG with gUFO-based representations. | **Different tools for different purposes**, **How ontological commitments are represented**, **What happens to the semantics?**, **Reasoning and computational requirements**, **Comparative examples**, **Choosing the right representation**. Own the balanced comparison between DirectKG and gUFO approved in [I51]: respective purposes, relationship to OntoUML, distinction between the gUFO foundational vocabulary and OntoUML-to-gUFO transformation tools, foundational dependencies and commitments, preservation mechanisms and boundaries, reasoning considerations, verified comparative excerpts and illustrative conceptual figure (`documentation/site/assets/images/directkg-gufo-disjointness.svg`), and streamlined conditional selection guidance without a prescriptive comparison table. Place immediately after P26 and link from P01, P06, and P26. |
| P02 · Getting started | `documentation/site/getting-started.md` | New users; shortest verified end-to-end path. | **Installation status**, **First conversion**, **Inspecting the result**. Verify the Python requirements, installation method, executable/import names, and one runnable conversion. Apply §8.9 to source-level verification of instructions for the intended release and to verification of live installation. Link to Input requirements, Configuration options, and the example pair; do not duplicate their reference material. |
| P03 · Command-line interface | `documentation/site/guides/cli.md` | CLI users and automation authors; operating procedure. | **Invocation**, **Files and console**, **Exit codes and delivery failures**. Document actual invocation mechanics when implemented; show supported control use by linking to P18. Own the complete accepted CLI exit-code table and precedence, including codes 0–7, the strictly residual scope of `7`, and the defined scope and precedence of failures (including console-only failure isolation) ([N3] §15, “CLI exit codes (RD-04)”). Link to P17 for the first-release input-file preservation boundary and P21 for outcomes and diagnostic policies. |
| P04 · Python library | `documentation/site/guides/python.md` | Application integrators; practical library use. | **Conversion and configuration**, **Diagnostics and aborts**, **Separate exports**. Explain semantic control parity, structured diagnostic access after abort, explicit JSON export, and separate provenance graph access. Add verified calls and concrete result/error handling only from the actual public API; link to P22 and to P17 for the first-release input-file preservation boundary during explicit delivery and export. §§15, DK-DIAG-04, DK-GEN-10. |
| P06 · Semantics and limitations | `documentation/site/concepts/semantics.md` | Modelers and RDF/OWL consumers; conceptual interpretation. | **Key terms**, **Domain graph and inferential axioms**, **Validation boundary**, **Preservation boundaries**, **Reasoner and profile expectations**. Define recurring terms from [N3] §4 and the applicable governing rules. Explain inferential domain/range, necessary conditions, and the absence of general consistency/profile guarantees. Include a contextual cross-reference to P27 without duplicating its comparison. Preservation boundaries is a linked limitation index. Summarize risks from material chains and link to P13's OWL compatibility section for chain-specific detail and P17's OWL profile conformance guidance for the broader §3.3 recommendations and limitations. §§3–5, DK-DIAG-02, 07. |

### 6.3 Transformation mappings

| ID / navigation title | Repository-relative path | Audience and distinct purpose | Principal content and source boundary |
| --- | --- | --- | --- |
| P07 · Classes and enumerations | `documentation/site/mapping/classes.md` | Modelers/ontology engineers; classifier output. | **Classes and disjointness**, **Generalization sets**, **Enumerations and closure**, **Class declarations preserved as comments**. Cover class mappings, stereotype disjointness, classifier order, complete/singleton sets, recovery, enumeration individuals and inequality, and closure only for fully transformed nonempty value lists. Explain abstractness, extensionality, and recognized omission of `restrictedTo`. DK-CLS-01–11; cross-reference higher order and identifiers. |
| P08 · Higher-order classification | `documentation/site/mapping/higher-order.md` | Advanced modelers and OWL consumers. | **Punning and separate facets**, **Categorizers and powertypes**, **No reconciliation**. Explain shared-IRI class/individual facets, explicit categorizer membership, modeled powertype extension, and absence of semantic reconciliation/validation. DK-HO-01–04. |
| P09 · Attributes and datatypes | `documentation/site/mapping/attributes-and-datatypes.md` | Modelers and Python/CLI users interpreting attributes. | **Property kinds and ranges**, **Primitive registry**, **Untyped and void**, **Cardinalities and structured datatypes**. Cover all nine registered primitives, `char` loss, custom datatype classes, enumeration-valued properties, necessary cardinality restrictions, and removal of redundant local `allValuesFrom` behavior. Distinguish null typing and unsupported `void`; link to P21 for malformed multiplicity handling. DK-ATT-01–04, DK-DAT-01–05. |
| P10 · Binary relations | `documentation/site/mapping/relations.md` | Modelers; ordinary relation and relation-set output. | **Primary direction and naming**, **Relation cardinalities**, **Generalization and disjointness**, **Relation-set completeness**, **Relation-valued endpoints**. Cover lexical/semantic naming precedence, qualified object and supported typed data cardinalities and reverse-side object property selection, generalization, property disjointness, multi-member coverage omission, singleton completeness, and unsupported resolved connectors. Explain the partial stereotype mappings and applicable residual-semantics warnings under DK-REL-01 (E11–E15) in the existing subsections of **Primary direction and naming**: **Historical dependence**, **Participation, creation, and termination**, **Participational and manifestation**, **Mediation, characterization, and external dependence**, and **BringsAbout and triggers**. DK-REL-01–06, 09–17, 20; delegate specialized derivations/mereology to P13/P14. |
| P11 · Inverse properties | `documentation/site/mapping/inverses.md` | Users selecting inverse modes; ontology engineers. | **Generation and eligibility**, **Direction and anonymous inverses**, **Inverse naming**, **Explicit inverse specialization**. Cover named-inverse modes, inverse domain/range and `owl:inverseOf`, mode-independent anonymous expressions, inverse-specific naming/collisions and source-backed precedence, multilingual role handling, and explicit specialization. DK-INV-01–12. Link to P19 for general identity rules. |
| P12 · Property features | `documentation/site/mapping/property-features.md` | Modelers using UML property relationships and qualifiers. | **Subsetting**, **Partial redefinition**, **Read-only and aggregation comments**, **Boundary stereotype comments**, **Ordering without ordered values**. Explain property inclusion and mixed object/data inclusion rejection, association-end expression selection, contextual semantics not preserved by redefinition, and comment-only qualifiers/boundary stereotypes without added logical or temporal enforcement. DK-PROP-03–06; §§3.3–3.4. |
| P13 · Derivations and material chains | `documentation/site/mapping/derivations-and-chains.md` | Advanced modelers; users enabling material chains. | **Recognized derivations**, **Derivation multiplicities**, **Material-chain modes**, **Ambiguity**, **OWL compatibility**. Cover material–relator/mode patterns, comparative–quality limitations, transformation-time connectors, all three chain modes and targeted constraint treatment, same-class/other ambiguity, exporter multiplicity loss and its conditional future objective, and reasoner/property-simplicity consequences. DK-REL-07–08, 18; DK-DIAG-07–08; cross-reference DK-REL-15. |
| P14 · Mereology and DKGM | `documentation/site/mapping/mereology.md` | Ontology engineers and modelers using part–whole relations. | **Import and vocabulary identity**, **Vocabulary delivery modes**, **Source-specific properties**, **Generic chains and direction**. Explain the default `import` of the complete vocabulary from the stable latest-version URI, `embed` of the fixed local core with four declarations and three ordered chains, and `none` with only the generic object-property declarations for emitted bridge targets. Cover the conditional nonfatal warning in `none`, source-specific bridges/asymmetry, direction preservation, and independence from material-chain controls. DK-GEN-04, DK-REL-19. Use the accepted stable URI `https://w3id.org/directkg/vocab/dkgm` and its derived hash namespace under §11. |
| P15 · Instantiation associations | `documentation/site/mapping/instantiation.md` | Modelers interpreting explicit `instantiation` declarations. | **Declaration and concrete links**, **Discarded association information**, **No reconciliation**. Explain the current declaration boundary, canonical `rdf:type` representation, absent ordinary property output, and warning/diagnostic content boundary for discarded data. Future concrete-link support is conditional normative context, not an existing feature or API. DK-INS-01–03. |

### 6.4 Conversion and configuration

| ID / navigation title | Repository-relative path | Audience and distinct purpose | Principal content and source boundary |
| --- | --- | --- | --- |
| P16 · Input requirements | `documentation/site/reference/input.md` | Exporters, modelers, and integrators; accepted input boundary. | **Supported exporters**, **Language enrichment**, **Structural requirements**, **Intentional omissions**. Cover VP-plugin 0.5.3-style structures, bounded multilingual carriers, IDs/references and duplicate-declaration distinction, binary scope, and recognized package/diagram/custom-assignment omissions. §§3.2, 3.4; DK-GEN-06–07. Link to P21 for policies; do not advertise arbitrary schema-conformant JSON. |
| P17 · Output formats and guarantees | `documentation/site/reference/output.md` | Consumers and integrators; graph/artifact contract. | **Artifacts and serialization**, **Ontology header**, **Vocabulary delivery and descriptive text**, **Graph and text stability**, **OWL profile conformance** (including **OWL 2 DL compatibility guidance** and **Known incompatibilities**), **Delivery boundaries** (including **Preserve your input files**). Own the §3.3 compatibility recommendations and limitations (with P06 providing conceptual context and P13 owning chain-specific details) and the §15 first-release input-file preservation caller-responsibility boundary (issue #28, E16). Own a concise artifact overview: ontology Turtle, conditional provenance Turtle sidecar, optional diagnostic JSON. Cover derived ontology identity, the selected DKGM contribution (default `import`, fixed local core in `embed`, or emitted bridge-target declarations in `none`), source project annotations, prefix flexibility, graph preservation and ordered RDF lists, absence of textual-repeatability guarantees, and provenance variability. Delivery boundaries summarizes artifact delivery and caller input-preservation responsibility: link to P03 for CLI codes and delivery failures, P05 for metadata/provenance failure details, and P21 for outcomes and output eligibility. §§3.3, 5, 15, 16; link to P05/P14/P19/P21 for other details. |
| P18 · Configuration options | `documentation/site/reference/controls.md` | Both interfaces; canonical shared control catalog. | **Established controls**, **Interface parity**, **Control boundaries**. Own one table of all §15 established controls, values, defaults, effects, and topic links; distinguish transformation controls, console filtering, and diagnostic persistence. Record the specifically prescribed Python `relation_labels` name and leave other unspecified Python names unresolved. Do not invent an executable, positional arguments, format/prefix/sorting switches, or the removed `allValuesFrom` control. [N3] §15, including “Semantic parity of transformation controls (ODI-CONTROLS)”; DK-LBL-01 / RD-26. |
| P19 · Identifiers and naming | `documentation/site/reference/identifiers.md` | Users choosing namespaces/identity behavior; ontology engineers. | **Base and ontology IRIs**, **Strategy and renaming**, **Names, escaping, and collisions**, **Source identifiers**, **Multilingual naming**. Cover base validation and placeholder warning, `name`/`id` trade-offs, designated relation-end IDs, owner qualification, generic source-ID fallback, enumeration identity, identifier annotations/opt-out, and the deterministic original-text selector. DK-IRI-01–10, DK-PROP-01–02, DK-CONF-01–03. P11 owns inverse-specific algorithms. |
| P20 · Labels, comments, and language | `documentation/site/reference/text.md` | Modelers and consumers; human-readable text treatment. | **Labels and descriptions**, **Language resolution**, **Derived-status comments**. Cover relation-label modes, lexical preservation, source project text, language carriers and override precedence, untagged fallbacks, generated/built-in text exclusions, and absence of fallback-label origin markers. Own cross-cutting `isDerived` annotation treatment; P07/P12 own other feature-specific comments. DK-LBL-01–02, DK-GEN-05, 08; link to P19 for naming selection and P05 for external metadata text. |
| P05 · Metadata and provenance | `documentation/site/guides/metadata-and-provenance.md` | Users enriching or tracing conversions. Reference for metadata and provenance contracts. | **Descriptive metadata**, **Provenance modes**, **Artifacts and digests**, **Failure boundaries**. Own the seven-field external YAML mapping, source-project/external-title distinction, ignored fields and language boundary, provenance representation, sidecar naming, digest scope, and construction-versus-delivery behavior. DK-GEN-08–11; link to P03/P21 for codes/policies. |
| P21 · Diagnostics and recovery | `documentation/site/reference/diagnostics.md` | CLI/Python users; interpreting processing and loss reports. | **Policies and precedence**, **Outcomes and output eligibility**, **Diagnostic collection and export**, **Diagnostic conditions and intentional silence**, **Multiplicity parsing and recovery**. Cover input/stereotype policies and their interaction, fatal duplicate IDs, three outcomes, console thresholds, complete JSON/Python mirrors, abort access, and diagnostic conditions grouped by source topic. Cover syntax/recovery in DK-DIAG-09–13 and INFO/language rules in 14–19. Explain the shared JSON report and stable first-release diagnostic core, residual structural recovery, and replacement-aware CLI aliasing under DK-DIAG-04–05. Source rule IDs are not invented runtime diagnostic codes; non-core codes remain implementation-defined/unguaranteed in v1. §14; §15 for cross-links to interface-specific delivery details. |

### 6.5 Other reference pages

| ID / navigation title | Repository-relative path | Audience and distinct purpose | Principal content and source boundary |
| --- | --- | --- | --- |
| P22 · Python API | `documentation/site/reference/api/index.md` | Python developers; automatically rendered API details. | Curated handwritten entry and mkdocstrings directives targeting real public Python objects, when available. Generated signatures/docstrings belong here; usage narrative belongs in P04 and shared semantics in P18/mapping pages. No fictional module hierarchy, result type, exception class, or directives to unresolved objects. DOC-FRAMEWORK; §15. |
| P25 · Persistent identifiers and redirects | `documentation/site/reference/persistent-identifiers.md` | Website users and semantic-web developers navigating registered project and vocabulary PIDs. | **Overview**, **Which identifier should I use?**, **Registered identifiers**, **Vocabulary ontology and term IRIs**, **HTTP resolution and content negotiation**, **URL patterns and edge cases**, **Practical examples**, **Authority and maintenance**. Own the single user-facing inventory of registered W3ID rewrite families and align vocabulary identity and the accepted normative converter import target, while keeping document URLs distinct. The external `.htaccess` remains technical authority. Place P25 directly under Reference after P22. |

### 6.6 Examples and contribution

| ID / navigation title | Repository-relative path | Audience and distinct purpose | Principal content and source boundary |
| --- | --- | --- | --- |
| P23 · Examples | `documentation/site/examples/index.md` | Users learning from verified complete examples and example artifacts. | **Examples and evidence status**, **Downloadable pairs**, **Real-world OntoUML/UFO Catalog examples**. Index the retained downloadable website examples (such as the Getting started introductory example under `documentation/site/examples/files/`) alongside a concise discovery-oriented overview of real-world OntoUML/UFO Catalog evaluations (purpose, selection rationale, per-model name/domain/description, demonstrated transformation cases, principal observed outcomes and relevant limitations, original OntoUML/UFO Catalog links, and links to the canonical self-contained GitHub result packages under `examples/` per D06 [I36]). Ordinary illustrative examples remain inline on their owning pages rather than requiring downloadable pairs (§8.6). Do not introduce dedicated per-model website pages, a new navigation hierarchy, or duplicate copies of real-world package artifacts under `documentation/site/examples/files/`. Distinguish illustrative examples from actual captured transformation output without exposing Git commit numbers, commit-pinned links, or internal verification history publicly (§§8.3, 8.6, 8.8). |
| P24 · Contributing | `documentation/site/development/contributing.md` | External code and documentation contributors. | **Contributing**, **Documentation maintenance**, **Verified development checks**. Provide practical external-contributor guidance for reporting bugs, suggesting improvements, submitting pull requests, building and previewing documentation, running relevant tests, and locating authoritative project specifications. Link to the maintained current normative specification on `main` following §8.8 and to the repository's documentation-structure and test-structure specifications with their actual status. Preserve concise disclosure of AI-assisted development, human authorship, and responsibility; keep detailed internal AI-agent roles, orchestration, prompt archives, approval cycles, and internal development procedures outside the public website (§8.3). Do not infer unconfigured tools, production architecture, or CI from historical proposals. §§2.2–2.3; DK-CONF-04. |

No developer architecture or internal module reference is planned before an implementation supplies a useful subject. The API entry may later be divided by real public API areas under `reference/api/`; such a division requires an inventory/navigation update, not speculative module pages now.

## 7. Documentation-obligation traceability

The destinations below identify the assigned page owners, whether the pages have already been authored or remain pending. They are not claims of fulfilled documentation obligations. Section fragments are planned stable anchors derived from the corresponding §6 heading names. Mapping explanations own precise conditions; P06 supplies discovery links and conceptual context.

### 7.1 Explicit public-documentation obligations

Every identified explicit public explanation requirement in [N3] has a primary destination. The DOC-FRAMEWORK obligations are covered separately by §§3, 5, and 9.

| ID | Governing rule | Required explanation | Primary destination within `documentation/site/` |
| --- | --- | --- | --- |
| E01 | DK-HO-01 | A shared IRI has logically separate class and individual facets under OWL 2 punning; axioms about one facet do not automatically entail facts about the other. | `mapping/higher-order.md#punning-and-separate-facets` |
| E02 | DK-DAT-04 | VP `void` is recognized and unsupported. Explain the retained property/domain/cardinality, missing range/type mapping, warning, and distinction from unspecified `null`. | `mapping/attributes-and-datatypes.md#untyped-and-void` |
| E03 | DK-PROP-03 | Redefinition is a partial translation preserving property inclusion without UML's complete contextual replacement semantics; its limitation alone requires no runtime warning. Explain rejection of mixed object/data property inclusions under DK-PROP-03 and applicable input-policy recovery. | `mapping/property-features.md#partial-redefinition`, `mapping/property-features.md#subsetting` (mixed property-kind rejection) |
| E04 | DK-REL-08, derivation-multiplicity documentation requirements | Derivation multiplicities can be meaningful; the inspected VP-plugin 0.5.3 association-class path exports default `"1"` values rather than independently specified connector-end multiplicities; those values cannot reliably establish author intent; DirectKG currently does not preserve these constraints. Also state the accepted objective: if reliable export becomes available, support SHOULD be added in future DirectKG versions supporting that exporter. No future mapping or delivery commitment is selected. | `mapping/derivations-and-chains.md#derivation-multiplicities` |
| E05 | DK-REL-16 | Coverage of complete relation sets with at least two distinct specifics is not represented and is a mapping limitation. Preserve the distinction from class coverage and fully resolved singleton relation completeness. | `mapping/relations.md#relation-set-completeness` |
| E06 | DK-IRI-02 | Renaming a source element MAY change its IRI under the default name strategy. Explain the ID-strategy identity trade-off. | `reference/identifiers.md#strategy-and-renaming` |
| E07 | DK-DIAG-07 | Combining chains with other axioms can cause reasoners to reject the ontology or disregard unsupported axioms. A chain is not inherently an OWL 2 DL violation; neither generating mode guarantees general conformance. | `mapping/derivations-and-chains.md#owl-compatibility` |
| E08 | DK-DIAG-07; DK-REL-15 | OWL 2 DL property-disjointness axioms require simple properties; chains that make participating properties non-simple can move the result outside OWL 2 DL. Explain relevant constraint omission/preservation. | `mapping/derivations-and-chains.md#owl-compatibility`; link from `mapping/relations.md#generalization-and-disjointness` |
| E09 | §3.3, “OWL 2 DL compatibility guidance”; §15 | Suitable source models and configurations can yield OWL 2 DL-conformant ontologies; no universal guarantee, dedicated OWL 2 DL mode, additional profile-specific controls or runtime profile-validation requirement. A successful transformation outcome does not assert profile conformance. Explain axiom-closure assessment; start with default `--material-property-chains none` and describe the limitations of both chain-generating modes; explain `--dkgm-vocabulary none`, `embed`, `import` and their distinct implications; recommend a dedicated domain `--base-iri`, `--omit-identifiers`, `--provenance none` or `sidecar`, and leaving `--metadata-file` unset where corresponding auxiliary statements are unnecessary; include equivalent Python controls. Explain mixed property-kind rejection, IRIs/declarations/auxiliary RDF, property simplicity and hierarchy regularity (including imports and consumer axioms), even with material chains disabled. | `reference/output.md#owl-2-dl-compatibility-guidance`, `reference/output.md#known-incompatibilities`; summary/link from `concepts/semantics.md#reasoner-and-profile-expectations`; chain details in P13 |
| E10 | DK-PROP-06 | `begin`/`end` comments preserve boundary-stereotype declarations without enforcing temporal semantics. | `mapping/property-features.md#boundary-stereotype-comments` |
| E11 | DK-REL-01, historical-dependence mapping | Historical-dependence semantics are only partially translated through ordinary mapping; no extra axiomatization solely from the stereotype. Preserve the applicable warning. | `mapping/relations.md#historical-dependence` |
| E12 | DK-REL-01, participation/creation/termination mapping | Ordinary mapping and explicit source constraints do not enforce the full participation, creation or termination semantics. Preserve applicable limitation warnings. | `mapping/relations.md#participation-creation-and-termination` |
| E13 | DK-REL-01, participational/manifestation mapping | Ordinary mappings and applicable participational asymmetry do not establish the full participant-dependent decomposition or manifestation semantics. Preserve applicable residual-semantics warnings. | `mapping/relations.md#participational-and-manifestation` |
| E14 | DK-REL-01, mediation/characterization/externalDependence mapping | Accepted mappings preserve useful structural constraints without representing complete modal/existential-dependence semantics; partial translation does not mean the ordinary properties or applicable axioms were discarded. Preserve applicable warnings. | `mapping/relations.md#mediation-characterization-and-external-dependence` |
| E15 | DK-REL-01, bringsAbout/triggers mapping | Ordinary properties and explicit source constraints preserve modeled links but do not encode when a result/trigger situation obtains or establish causal links between event occurrences. Preserve applicable residual-semantics warnings. | `mapping/relations.md#bringsabout-and-triggers` |
| E16 | §15, “First-release input-file preservation boundary (issue #28, Alternative A)” | CLI and Python callers must select destinations for ontology delivery, automatically derived active provenance-sidecar delivery, and explicitly requested diagnostics export (including diagnostics export after abortion and delayed Python operations) that do not overwrite, replace, or otherwise damage the supplied OntoUML JSON input or any explicitly supplied `metadata.yaml`, even when an input is unreadable or missing. Explain the risk of irreversible input-file damage, that successful conversion or delivery does not establish input preservation, that no additional source-to-destination alias protection is established for the first release (while C13 output-to-output aliasing remains unchanged), and that future source-file protection may be reconsidered without commitment. | `reference/output.md#preserve-your-input-files`; cross-referenced from `guides/cli.md` and `guides/python.md` |
| E17 | DK-GEN-10, “Local filesystem locations” (issue #54) | CLI and Python embedded and sidecar provenance omit automatically generated relative and absolute locations of the source JSON, supplied metadata file, and applicable output artifact, including substitute representations. Explain retention of required artifact information, the concrete sidecar-mode output filename, effective configuration, and caller-supplied descriptive metadata. | `guides/metadata-and-provenance.md#local-filesystem-locations` |

### 7.2 Other material contracts and limitations

These grouped topics are necessary content coverage for this plan, rather than claims that every cited rule contains an explicit “MUST document” requirement. They add no transformation functionality or independent runtime warning.

| Governing source | User-facing boundary or consequence | Primary destination(s) within `documentation/site/` |
| --- | --- | --- |
| [I50] M01–M06; [N3] §§2–3, DK-GEN-08–11, DK-IRI-01–10, DK-LBL-01–02 | Present the 2013 research and practical motivation, domain-oriented design, configurability and FAIRness rationale, eight audiences, and eight representative uses. Distinguish transformation capabilities from downstream uses, and link to the technical owners for the accepted constraints. Keep the gUFO distinction at the motivation level and link to P27 for the detailed comparison. | `why-directkg.md`; `index.md` and the root README provide entry links. |
| [I51] C01–C07; [N3] §§2–3, DK-CLS-03–04, DK-GEN-04, DK-REL-01, DK-REL-07–08, DK-DIAG-07 | Present the balanced, complementary comparison between DirectKG and gUFO-based representations: distinguish the gUFO foundational ontology from OntoUML-to-gUFO transformation tools, contrast explicit foundational commitments with semantics-guided transformation and DirectKG's preservation mechanisms (including configurable DKGM Vocabulary handling and diagnostics), clarify OWL 2 DL design goals and reasoning considerations without performance or general conformance claims, present the verified employment-model comparative excerpts and illustrative conceptual disjointness figure without exposing converter defects, and provide streamlined conditional selection guidance without a prescriptive comparison table. | `directkg-and-gufo.md`; `index.md`, `why-directkg.md`, and `concepts/semantics.md` provide contextual links. |
| §3.2; RD-01; RD-27 | Exporter commitment is bounded to the specified VP 0.5.3 structure plus language enrichment; other versions and arbitrary schema-conformant JSON are not guaranteed. Binary scope does not establish n-ary support. | `reference/input.md#exporter-contract`, `#language-enrichment` |
| §§3.3–3.4; DK-GEN-03; DK-ATT-02; DK-DIAG-02 | Domain/range are inferential; restrictions are necessary conditions. Structural processing does not imply OntoUML validation, consistency, or general OWL profile guarantees. Contradictory numeric bounds remain stated constraints. | `concepts/semantics.md#domain-graph-and-inferential-axioms`, `#validation-boundary`; detailed cardinalities in P09/P10 |
| §3.3; DK-CONF-01–03; DK-GEN-10 | Turtle-only ontology serialization, flexible prefixes/text order/blank-node labels, graph and RDF-list preservation, deterministic identity, and execution-specific provenance have different guarantees. | `reference/output.md#graph-and-text-stability`; `guides/metadata-and-provenance.md#artifacts-and-digests` |
| DK-GEN-04; DK-REL-19; DK-DIAG-01, 04 | Default `import` uses `https://w3id.org/directkg/vocab/dkgm` for the complete vocabulary. Resolved axioms can change with the version served. `embed` supplies the fixed core locally without the import. `none` omits the import and generic chains and locally declares only emitted bridge targets. An emitted bridge to `memberOf`, `subCollectionOf` or `subQuantityOf` in `none` triggers a nonfatal warning. Source-specific bridges, asymmetry and direction follow their existing rules. Material-chain controls are independent. | `mapping/mereology.md#import-and-vocabulary-identity`, `#vocabulary-delivery-modes`, `#generic-chains-and-direction`; `reference/output.md#required-import-and-descriptive-text` |
| DK-GEN-06–07; DK-CLS-01 / RD-22 | Package/diagram/presentation data, custom assignments, and `restrictedTo` are deliberately omitted without diagnostics solely for the defined omission. Packages still allow discovery of supported elements. | `reference/input.md#intentional-omissions`; `mapping/classes.md#class-declarations-preserved-as-comments` for `restrictedTo` |
| DK-GEN-05; DK-CLS-01 / RD-19, RD-21; DK-PROP-04–05; DK-DIAG-15–18 | Derived status, abstractness, extensionality, read-only/aggregation declarations, and ordering have bounded comment preservation. Comments do not implement the corresponding extra logical semantics, derivation rules, or value order. Preserve each rule's diagnostic conditions. | `reference/text.md#derived-status-comments`; `mapping/classes.md#class-declarations-preserved-as-comments`; `mapping/property-features.md#read-only-and-aggregation-comments`, `#ordering-without-ordered-values` |
| DK-DAT-01–05; DK-ATT-01, 04 | Nine-entry exact primitive registry; `char` loses the one-character restriction; untyped attributes receive no guessed range; custom datatypes become structured classes. No redundant local `allValuesFrom` option or inferred aliases. | `mapping/attributes-and-datatypes.md#primitive-registry`, `#untyped-and-void`, `#cardinalities-and-structured-datatypes` |
| DK-ATT-03; DK-REL-09–13; DK-DIAG-09–11; §3.4 | Null, absent, unbounded, malformed, and contradictory cardinalities differ. Ordinary relation constraints use the specified direction and applicable qualified form and can require anonymous inverses for object properties. Untyped and recognized void attributes retain the unqualified data form. Best-effort recovery preserves only permitted independent bounds. | `mapping/attributes-and-datatypes.md#cardinalities-and-structured-datatypes`; `mapping/relations.md#relation-cardinalities`; `reference/diagnostics.md#multiplicity-parsing-and-recovery` |
| DK-GEN-12; DK-CLS-06–11; DK-REL-20; DK-DIAG-12–14 | Complete/singleton/empty/partially recovered sets differ. Enumeration closure cannot be asserted over a surviving subset; distinct value IRIs alone do not establish inequality. One survivor after failure does not authorize singleton completeness. Mixed class/relation generalizations and sets follow the distinct omission boundary in DK-GEN-12. | `mapping/classes.md#generalization-sets`, `#enumerations-and-closure`; `mapping/relations.md#relation-set-completeness` |
| DK-REL-07–08, 17–18; DK-DIAG-07–08 | Material derivations lack a separate output resource; comparative derivations lack a supplied comparison rule; unsupported resolved relation-valued connectors differ from unresolved endpoints. Chain ambiguities omit affected chains with specified nonfatal diagnostics. | `mapping/derivations-and-chains.md#recognized-derivations`, `#ambiguity`; `mapping/relations.md#relation-valued-endpoints` |
| DK-REL-07; DK-DIAG-07 | Chain modes affect only eligible emitted material chains and targeted simplicity-dependent constraints. Omission propagates through accepted property hierarchies; unrelated constraints survive. Preservation mode does not mean full OntoUML preservation. | `mapping/derivations-and-chains.md#material-chain-modes`, `#owl-compatibility` |
| DK-INV-01–12; DK-PROP-03; DK-REL-09; DK-CONF-02 | Named inverse generation differs from anonymous inverse expressions. Inverse-mode changes do not change source-backed IRIs; explicit inverse hierarchy materialization has bounded scope. | `mapping/inverses.md#generation-and-eligibility`, `#direction-and-anonymous-inverses`, `#explicit-inverse-specialization` |
| DK-INS-01–03 | An instantiation declaration does not create an ordinary property or establish concrete instance links. Discarded association values cannot reappear as output, provenance, or diagnostic payload; the source ID can locate the warning. | `mapping/instantiation.md#declaration-and-concrete-links`, `#discarded-association-information` |
| DK-LBL-01–02; DK-IRI-10; DK-DAT-02 | Language override/tagging differs from deterministic original-text selection for naming/primitive recognition. Generated text and external YAML have their own exclusions; custom assignments supply no language. Lexical validation is unchanged; BCP 47 grammatical well-formedness is a provider/caller precondition and RDF language-tag conformance is conditional (DK-LBL-02, C1). No RDF marker distinguishes fallback relation labels solely by origin. | `reference/text.md#labels-and-descriptions`, `#language-resolution`; `reference/identifiers.md#multilingual-naming` |
| DK-IRI-01, 04–09; DK-PROP-01–02 | Placeholder namespace warning, invalid supplied-base rejection and exact derived DKGM ontology identity rejection (C11) before conversion, source-ID fallback and collisions, designated end IDs, and source-identifier annotations/opt-out. Ordinary source-backed secondary collisions repeat contiguous suffixing by current group; generated-inverse reservations retain their separate rules. A detected collision between distinct valid escaped source IDs under the same DK-IRI-05 construction is an internal transformation failure and aborts under every policy; duplicate declaration IDs remain separately fatal (DK-IRI-07, DK-DIAG-05). | `reference/identifiers.md#base-and-ontology-iris`, `#names-escaping-and-collisions`, `#source-identifiers` |
| DK-GEN-08–11 | Source project text, seven-field external `metadata.yaml`, and transformation provenance are distinct. No metadata autodiscovery, expanded field whitelist, or indirect ingestion of ignored fields. | `guides/metadata-and-provenance.md#descriptive-metadata`; `reference/text.md#labels-and-descriptions` |
| DK-GEN-09–10; DK-DIAG-04–05; §15 | Provenance modes, exact-byte digests and exclusions, sidecar path prerequisite, whole-file metadata failures, required-provenance construction abort, and sidecar/ontology delivery failure have different effects. | `guides/metadata-and-provenance.md#artifacts-and-digests`, `#failure-boundaries`; `guides/cli.md#exit-codes-and-delivery-failures` |
| §3.2; DK-GEN-09; DK-DIAG-04–06; §15, “CLI exit codes (RD-04)” | Input/stereotype policy precedence; fatal duplicate IDs under every policy; completed error recovery versus abort; bounded residual structural-error recovery where specific treatment is not otherwise established and safe continuation is unambiguous; console filtering versus complete diagnostic access/export (console-only failures do not change outcomes, delivery or exit codes); uniform pre-conversion rejection including Python text-valued path inputs (`str | os.PathLike[str]` for source and `str | os.PathLike[str] | None` for optional metadata, rejecting `bytes`, C13); established transformation, configuration, artifact-delivery and residual runtime failure boundaries, codes 0–7 and precedence. Replacement-aware invocation/export aliasing preserves active sidecar protection and existing failure reporting; first-release input-file preservation remains a caller responsibility (E16). | `reference/diagnostics.md#policies-and-precedence`, `#outcomes-and-output-eligibility`, `#diagnostic-collection-and-export`, `#replacement-aware-cli-aliasing`, `#residual-structural-recovery`; `guides/cli.md#exit-codes-and-delivery-failures`; `reference/output.md#preserve-your-input-files` |
| DK-DIAG-01, 04, 07–19 | CLI and explicit Python JSON exports share the minimum report structure and include every produced diagnostic. RD-04 settles the v1 catalogue boundary: every produced diagnostic has a nonempty `code`, only the eight specified identifier strings and condition meanings are stable, and other identifiers remain implementation-defined/unguaranteed without a separate v1 catalogue; required diagnostics are not suppressed. Intentional silence must not be presented as warning absence proving full preservation. | `reference/diagnostics.md#shared-json-report-contract`, `#stable-first-release-diagnostic-core`, `#diagnostic-conditions-and-intentional-silence`, `#diagnostic-collection-and-export` |
| §15; DOC-FRAMEWORK | Established transformation controls have semantic parity and identical defaults across CLI/Python. Most Python names, signatures, types, and exceptions remain unspecified; generated API describes real source. | `reference/controls.md#interface-parity`; `guides/python.md`; `reference/api/index.md` |
| DK-GEN-02; DK-HO-03; DK-INV-12; DK-PROP-03 | Explicit structures and specifically required materializations differ from emitting all inferred closure. Do not promise general inference materialization. | `concepts/semantics.md#domain-graph-and-inferential-axioms`; details in the relevant mapping pages |

## 8. Writing and content conventions

These conventions govern user-facing DirectKG documentation, including the public website pages under `documentation/site/`, the root README, public contribution and other user-facing repository guidance, applicable current example-package READMEs, and release notes. DC01–DC10 and their clarifications also govern the boundary between public documentation and internal development records ([I9]). DC11 governs incremental maintenance and verification (§§10 and 12). DC12 governs documentation for numbered software releases (§8.9, [I16]).

### 8.1 Language, spelling, and dates (DC01)

- Use **American English (en-US)** consistently in authored public documentation (for example, *behavior*, *modeling*, *modeler*, *organization*, *normalize*, *license*, *catalog*, *labeled*, *analyze*, *serialization*).
- Use the **Oxford comma** in enumerations.
- Use **ISO 8601 dates** (`YYYY-MM-DD`) for authored dates where applicable.
- Preserve original spelling in official names, quotations, source-model content, code identifiers, vocabulary terms, and external resource titles.
- Do not modify machine-readable identifiers merely to enforce linguistic consistency.

#### Dates in public documentation and internal records (DC01, DC03, DC10)

Include dates in public documentation only when they provide meaningful information to the reader, such as release dates, bibliographic references, attribution, or time-dependent qualifications. Avoid dates associated with internal development, implementation, design decisions, reviews, and routine documentation maintenance. Prefer software or vocabulary versions when identifying the applicability of functionality. Preserve meaningful dates in internal records for traceability.

| Context | Approved treatment |
| --- | --- |
| Feature implementation, design-decision adoption, specification approval, documentation updates, internal testing and review | Omit dates from the public narrative. |
| Software and vocabulary releases | Include dates where relevant. |
| Changelogs and release notes | Retain relevant dates. |
| Academic citations | Retain bibliographic dates. |
| Copyright and attribution | Retain dates where applicable. |
| Time-sensitive information | Include dates when necessary for accuracy. |
| Internal project records | Retain dates where useful for traceability. |

Apply ISO 8601 (`YYYY-MM-DD`) to authored dates where applicable; preserve external titles, quotations, source data, and bibliographic or legal information as required. Removing development dates must not remove technical qualifications, change historical facts, or create unsupported claims of current functionality. Dates in `documentation/specification/documentation-structure.md` may remain because this document is an internal governing record; preserve meaningful historical baseline dates and their associated evidence.

### 8.2 Terminology and nomenclature (DC02)

Use canonical names with controlled abbreviations:

| Canonical name or component | Permitted short form or identifier |
| --- | --- |
| OntoUML DirectKG | DirectKG |
| DirectKG Mereology Vocabulary | DKGM Vocabulary, DKGM |
| OntoUML/UFO Catalog | No abbreviated name |
| Visual Paradigm | No abbreviated name |
| OntoUML Visual Paradigm plugin | `ontouml-vp-plugin` |
| Command-line interface | CLI |
| Application programming interface | API |
| Persistent identifier | PID |
| Python distribution | `ontouml-directkg` |
| Python import package | `ontouml_directkg` |
| Command-line executable | `ontouml-directkg` |

- Introduce the full canonical name at its first meaningful occurrence on a standalone page, then use an approved short form where appropriate. Avoid repeatedly expanding widely understood technical abbreviations such as RDF, OWL, and JSON.
- Prefer **DKGM Vocabulary** in ordinary prose. **DKGM** is also permitted where its meaning is clear, especially in space-constrained tables, diagrams, headings, and technical references. Preserve the existing namespace prefix `dkgm`.
- Use the full names **OntoUML/UFO Catalog** and **Visual Paradigm**, rather than *Catalog* or *VP* as abbreviated names.
- Distinguish the project, Python distribution, Python import package, command-line executable, and independently versioned vocabulary. Qualify identifiers by component type in prose wherever necessary to avoid ambiguity: the `ontouml-directkg` distribution; the `ontouml_directkg` package; the `ontouml-directkg` executable. Unqualified identifiers are appropriate in commands, code blocks, or unambiguous contexts. Use OntoUML DirectKG or DirectKG for the software generally. Do not rename technical identifiers.
- Preserve official capitalization (for example, OntoUML, DirectKG, gUFO, PyPI, GitHub, RDFlib, PyYAML, Zensical) and exact machine-readable identifiers, stereotype names, option values, and diagnostic codes.
- Retain the normative transformation specification as the authority for technical meaning. Use its terms consistently—particularly *source-backed resource*, *generated auxiliary resource*, *primary property*, *named inverse property*, *anonymous inverse expression*, *ontology IRI*, *effective entity base*, *descriptive metadata*, *transformation provenance*, and the three transformation outcomes. Prefer precise terms such as *transformation*, *OntoUML model*, *source model*, *generated ontology*, *IRI*, *transformation provenance*, *diagnostic*, and *serialization*, distinguishing them from potentially misleading alternatives (such as an *OntoUML ontology*, *URI* when specifically referring to an IRI, *descriptive metadata* for provenance, *error* for any diagnostic, or *graph* for its textual serialization). These are semantic distinctions, not blanket prohibitions on otherwise valid terms; *conversion* remains appropriate for concrete converter invocations. Distinguish an OntoUML class, an OWL class, and a datatype when that distinction changes the mapping.
- Retain P06's Key terms section (`documentation/site/concepts/semantics.md`) for brief definitions of recurring transformation concepts; define specialized concepts in their designated pages and cross-reference rather than duplicating definitions. No separate glossary is required. Preserve existing normative technical terminology and do not establish new transformation definitions.

### 8.3 Writing style, public content boundaries, and internal traceability (DC03, DC10)

Write public documentation in a professional, reader-oriented style from the perspective of someone using, evaluating, or contributing to the software, rather than someone supervising its development:

| Aspect | Convention |
| --- | --- |
| Tone | Professional, neutral, factual, and accessible |
| Voice | Prefer active voice |
| Instructions | Use imperative sentences |
| Reader references | Use second person when helpful |
| Software descriptions | Use third person |
| First person | Avoid *I*, *we*, and *our* in technical explanations |
| Tense | Present tense for current functionality; past tense for relevant empirical observations |
| Conciseness | Avoid unnecessary repetition and introductory filler without sacrificing precision |
| Technical language | Use accepted domain terminology |
| Development history | Exclude internal decision-making, implementation, and review history |
| Claims | Avoid unsupported guarantees and promotional language |

Use direct instructions in guides, accessible conceptual explanations, precise technical references, practical evidence-based examples, and actionable contribution guidance. Preserve technically meaningful qualifications, normative distinctions, and the difference between specified behavior and verified functionality. Removing development history must not convert unverified or intended behavior into claims of implemented functionality.

#### Public versus internal content boundaries

Maintain a clear separation between user-facing documentation and internal development records:

| Content | User-facing documentation | Internal records |
| --- | --- | --- |
| Software purpose and capabilities | Yes | |
| Installation and usage | Yes | |
| Transformation semantics | Yes | |
| Technical references and examples | Yes | |
| Known limitations | Yes | |
| Supported and verified environments | Yes | |
| Authorship and attribution | Yes | |
| AI-assisted development disclosure | Yes | |
| Licensing and citation | Yes | |
| Contribution instructions | Yes | |
| Build and test instructions for contributors | Yes | |
| Internal AI-agent roles and orchestration | No | Yes |
| Agent prompts | No | Yes |
| Architectural decision history | No | Yes |
| Review reports and verdicts | No | Yes |
| Requirement-to-documentation traceability | No | Yes |
| Detailed historical verification evidence | No | Yes |

The user-facing column identifies content appropriate to the website and other public documentation; it does not require repeating each topic on every page or prohibit internal records from retaining user-facing facts.

- **Public narrative exclusions:** Exclude inspected-source references, Git commit numbers, routine commit-pinned provenance notes, governing-rule/consolidation-date footers, accepted-update and alternative-selection histories, and internal reviewer/agent orchestration details from public documentation. Present the technical facts directly, not the process by which the project reached them.
- **Preserved public information:** Retain meaningful authorship and concise, accurate disclosure of AI assistance, human authorship, and responsibility; licensing and citation; source attribution; verified software versions; reproducible instructions where applicable; actual artifacts and results; and relevant limitations.
- **AI-assisted development:** Preserve concise, accurate disclosure of AI assistance, human authorship, and responsibility. Exclude detailed descriptions of internal Architect, Engineer, Reviewer, and other agent roles, agent interactions, prompt archives, and approval cycles from user-facing documentation. Retain internal workflow instructions and records outside the website; this policy does not change those workflows or authorize deletion of their history.
- **Contribution guidance:** Retain practical guidance for external contributors to report bugs, suggest improvements, submit pull requests, build and preview the documentation, run relevant tests, and locate authoritative project specifications (following §8.8 for links). Detailed internal development procedures belong outside the website.
- **Verification evidence:** Present useful, technically accurate conclusions rather than historical execution reports (for example, state the Python versions for which compatibility has been verified, together with material environment and verification boundaries). Do not retain historical test counts, individual workflow execution reports, reviewer verdicts, or commit-specific verification narratives in public documentation. Preserve meaningful underlying evidence internally, and do not convert an unverified claim or historically bounded observation into an unsupported guarantee of current functionality.
- **Internal traceability locations:** Keep exact source and execution revisions and meaningful internal traceability outside the public website. Use `documentation-structure.md` (especially §7) for requirement-to-documentation traceability; GitHub issues and Git history for accepted decisions, historical revisions, and review evidence; and internal Markdown files outside `documentation/site/` for empirical or traceability evidence where existing records are insufficient. Use existing records rather than preserving every historical footer verbatim or duplicating evidence unnecessarily. Preserve actual captured technical evidence; do not rewrite it merely to eliminate references from the public narrative.
- **No unlisted website pages or normative-spec traceability edits:** Prefer internal Markdown files outside `documentation/site/` over unlisted or hidden website pages, which may still be built, indexed, or accessible by URL. Internal repository records need not be confidential, but must remain outside the user-facing website. Do not modify `transformation-specification.md` to accommodate documentation traceability; public documentation derives from it, not the reverse. Address genuine defects or ambiguities in that specification through the established architectural process.

### 8.4 Headings and page organization (DC04, DC06)

#### Headings and section titles

| Aspect | Approved convention |
| --- | --- |
| Capitalization | Use sentence case: capitalize the first word and preserve official names, acronyms, and identifiers. |
| Hierarchy | Use one H1 per page, followed by logically nested H2 and H3 headings. Introduce deeper levels only when necessary. |
| Naming | Use concise, descriptive, self-contained headings. |
| Guides | Prefer task-oriented headings, such as “Installing the distribution.” |
| References | Prefer topic-oriented headings, such as “Transformation outcomes.” |
| Numbering | Avoid section numbering unless it represents an actual ordered procedure or sequence. |
| Punctuation | Avoid terminal punctuation, except in meaningful question-based headings. |
| Anchors | Preserve existing functional anchors or update all affected references when changes are necessary. |

Examples of compliant headings include “Getting started,” “Classes and enumerations,” “Installing the Python distribution,” “Working with the DKGM Vocabulary,” and “Understanding transformation outcomes.” Use the lowercase, hyphen-separated section IDs listed in §7 and verify them in the rendered site. Preserve the planned obligation-section anchors; when a heading must change, update all inbound links and this document's traceability together.

#### Content-specific page organization

Preserve the website architecture, navigation, page inventory, and established content responsibilities defined in §§5–6. Organize individual pages according to their purpose using the following recommended patterns rather than rigid mandatory templates:

- **Guides** (help readers accomplish a task): (1) Purpose; (2) Prerequisites, where applicable; (3) Instructions; (4) Expected results and their interpretation; (5) Relevant limitations and further guidance.
- **Conceptual explanations** (help readers understand the software and its underlying concepts): (1) Concept introduction; (2) Explanation and relevant distinctions; (3) Illustrations or examples, where useful; (4) Practical implications.
- **Mapping pages** (explain how OntoUML constructs are transformed): (1) Supported source constructs; (2) Transformation behavior; (3) Generated RDF/OWL constructs; (4) Relevant exceptions, omissions, and diagnostics; (5) Examples, where useful.
- **Reference pages** (provide precise, authoritative technical information): (1) Scope; (2) Definitions or reference information; (3) Applicable conditions and defaults; (4) Exceptions and relevant cross-references.

These are recommended organizational patterns, not mandatory headings or mandatory section sequences. The transformation specification remains authoritative for transformation requirements. Avoid copying entire normative passages or making source rule numbers the reader's only explanation.

| Aspect | Approved convention |
| --- | --- |
| Introduction | Begin with a concise explanation of the page's purpose when useful. |
| Information order | Present essential information before specialized details. |
| Self-containedness | Provide sufficient context to understand the page without unnecessarily reproducing other pages. |
| Content ownership | Maintain one authoritative documentation location for each detailed topic. |
| Redundancy | Summarize and cross-reference rather than duplicate extensive explanations. |
| Page length | Let content complexity determine length; avoid arbitrary limits. |
| Limitations | Present them alongside the affected functionality rather than systematically relegating them to the end. |
| Closing sections | Include summaries or further-reading sections only when they provide value. |

### 8.5 Markdown formatting (DC05)

Apply formatting selectively and purposefully:

| Element | Approved purpose |
| --- | --- |
| Bold | Important conclusions, critical conditions, and concise introductory labels |
| Italic | Introducing or defining technical terms, or applying subtle emphasis |
| Inline code | Machine-readable identifiers, filenames, paths, commands, parameters, values, and RDF terms |
| Plain text | Ordinary explanations, project names, and technical terminology |
| Blockquotes | Actual quotations, not ordinary notices |
| Horizontal rules | Meaningful separation of major content blocks, used sparingly |

For example, prefer “DirectKG generates an `owl:ObjectProperty` for an eligible binary relation” to a sentence that bolds the project name, technical terms, and RDF identifier indiscriminately.

| Element | Approved convention |
| --- | --- |
| Unordered lists | Collections of independent items |
| Ordered lists | Sequential instructions or explicitly ordered items |
| Tables | Structured comparisons, controls, mappings, and reference information |
| Paragraphs | Explanations, reasoning, and contextual information |
| Nested lists | Use only when the hierarchy adds meaningful information |

Use parallel grammatical structures within lists and consistent punctuation according to whether the items are complete sentences or fragments. Avoid tables containing long explanatory paragraphs when ordinary prose would be easier to read.

- Use fenced code blocks with the appropriate language identifier, such as `python`, `bash`, `json`, `turtle`, `yaml`, or `text`.
- Use inline code for exact identifiers, such as `owl:Class`, `--base-iri`, and `metadata.yaml`.
- Keep executable commands directly copyable, without unnecessary shell prompts.
- Distinguish commands, source code, input data, and output.
- Preserve meaningful indentation, syntax, and whitespace.
- Avoid emojis and decorative symbols in technical documentation.
- Prefer standard Markdown over raw HTML, except where HTML serves a justified purpose.
- Use whitespace and heading hierarchy rather than excessive formatting to organize information.
- Do not use formatting alone to communicate critical technical distinctions.

### 8.6 Examples and reusable data (DC07)

Examples primarily help readers understand a concept, transformation, or usage scenario; they need not require readers to reproduce an execution.

#### Default inline-first presentation

- Prefer concise, self-contained inline illustrative examples throughout public documentation, particularly in conceptual explanations, mapping pages, and technical references.
- Include only the source and output fragments necessary to explain the intended concept. Do not require downloadable complete input/output files or reproducible commands for ordinary illustrative examples. For example, a generalization from Student to Person can be explained with the following Turtle fragment alone, without a complete source JSON file, full ontology download, execution command, or verification history:

```turtle
:Student rdfs:subClassOf :Person .
```

- Ensure examples conform to the accepted transformation rules. Do not invent API calls, CLI executable names, controls, JSON report schemas, vocabulary terms, or complete output artifacts to make an example look runnable. Use the accepted concrete DKGM URI (`https://w3id.org/directkg/vocab/dkgm`) for import examples.
- Clearly mark incomplete fragments and distinguish illustrative fragments from actual captured transformation output when necessary. Do not represent an incomplete fragment as a complete supported input file or complete conversion result.
- Apply this inline-first convention to ordinary verified topic examples as well (including the verified binary-relation mapping example under issue #27): preserve the complete valid source JSON, actual CLI execution, effective configuration, exact execution revision, parseable Turtle output, and diagnostic evidence internally, while presenting in public documentation only the concise source information, RDF/OWL fragment, and relevant settings, limitations, and diagnostics needed to explain the mapping. No public downloadable pair or published reproducible CLI invocation is required for such topic examples.
- Preserve internal verification evidence where applicable without exposing development history or exact Git revisions in the public narrative (§8.3). This policy establishes no new testing infrastructure or mandatory execution requirement for ordinary illustrative examples.

#### Complete, runnable examples (defined exceptions)

Retain complete downloadable or executable examples only where they serve a distinct purpose rather than making them the default:

- **Getting started:** retain one complete runnable introductory example.
- **Complete real-world model evaluations (such as issue #36):** retain the complete real-world evaluation and actual transformation artifacts under their defined scope and public/internal evidence separation—preserving exact source-model and DirectKG execution revisions internally, while public examples present the verified software version, source links, attribution, reproducible commands, actual input and output artifacts, diagnostics, and limitations without Git commit numbers or commit-pinned links in example descriptions.

Where complete downloadable example files are retained:

- Store reusable website downloadable pairs (such as the Getting started introductory example) in `documentation/site/examples/files/` using lowercase hyphenated stems: `<topic>.json` for the complete input and `<topic>.ttl` for its ontology example, adding `<topic>.provenance.ttl` or `<topic>-diagnostics.json` only when that example needs the corresponding artifact.
- Under the bounded D06 exception ([I36]), store self-contained real-world model evaluation result packages canonically in root `examples/<model>/` (with an optional index `examples/README.md`). Each model directory holds a user-facing `README.md` (governed by DC01–DC12 as applicable), applicable third-party license notices, `input/` for the exact transformation inputs, and one subdirectory per execution containing the actual delivered artifacts (`ontology.ttl`, `ontology.provenance.ttl`, and `ontology-diagnostics.json`, omitting undelivered artifacts for aborted runs rather than fabricating them). Link to these canonical packages from P23 without duplicating their downloadable artifacts into `documentation/site/examples/files/`.
- Identify the effective configuration and intended lesson, use bounded internally consistent source IDs and resolvable references within complete examples, and preserve RDF-list order where meaningful.
- Do not label expected Turtle as byte-exact output or promise fixed prefixes or blank-node labels; explain omitted execution-specific provenance in an illustrative excerpt when relevant.
- Preserve attribution, license, artifact integrity, and one canonical downloadable copy per example (linking or using verified framework-supported inclusion rather than maintaining competing copies). Existing or future test fixtures may be reused only when their purpose, validity, and ownership align; this plan does not establish a test corpus or alter the separate test structure.

### 8.7 Notices, warnings, and limitations (DC09)

Use ordinary prose or tables for most technical explanations and qualifications. Reserve highlighted notices for information that deserves particular attention.

| Category | Admonition syntax | Purpose |
| --- | --- | --- |
| Note | `!!! note` | Important supplementary information |
| Tip | `!!! tip` | Optional practical guidance |
| Warning | `!!! warning` | Significant risks or consequences that readers should actively consider |

Use Zensical's native admonition syntax (`!!! note`, `!!! tip`, and `!!! warning`) with concise, descriptive titles and correctly indented content. Limit highlighted notices to these three categories unless another category has a demonstrable purpose. Do not introduce custom components.

When communicating limitations, distinguish unsupported functionality, intentional omissions, partial semantic preservation, unverified compatibility or implementation, conditional behavior, and absence of guarantees. Preserve the distinctions between recognized omissions, comment-only preservation, unspecified behavior, and behavior specified but not yet implemented or verified. Do not collapse materially different conditions into a generic statement that something is unsupported.

- Place notices and limitations beside the affected functionality.
- Use concise, descriptive notice titles.
- State the triggering input or setting, what is preserved or omitted, the practical consequence, and any relevant mitigation or actual diagnostic behavior.
- Avoid repeating identical notices unnecessarily.
- Do not use notices to communicate internal implementation or review history.
- Distinguish documentation warnings from actual runtime `WARNING` diagnostics. A documentation notice does not establish a new runtime warning.
- Retain the documentation framework's supported admonition syntax rather than introducing custom components.

### 8.8 Links, persistent identifiers, and cross-references (DC08)

Use context-sensitive links that prioritize registered persistent identifiers (PIDs):

| Destination | Approved link type |
| --- | --- |
| Another page within the documentation website | Relative Markdown link, including the source `.md` path |
| Specific section within a documentation page | Relative link with a stable section anchor |
| Project homepage | Project PID |
| Documentation website entry point | Documentation PID |
| GitHub repository | Repository PID |
| Project issue tracker | Issue tracker PID |
| Specific GitHub issue or pull request | Direct GitHub URL |
| PyPI distribution page | Registered distribution PID, including for the intended release under §8.9 |
| Specific software release | Registered version-specific release PID, including for the intended release under §8.9 |
| DKGM Vocabulary | Appropriate vocabulary PID, including version and representation where relevant |
| Specific current repository file, including the transformation specification | Direct link to its maintained location on the default branch (`main`) |
| External resource | Official persistent identifier or authoritative URL |
| Internal historical evidence | Commit-pinned link only where exact historical identification is necessary |

Use registered PIDs rather than their redirect destinations whenever they identify the intended resource (for example, `https://w3id.org/directkg/docs` for the documentation entry point, `https://w3id.org/directkg/git` for the repository, `https://w3id.org/directkg/issues` for the issue tracker, `https://w3id.org/directkg/pypi` for the distribution page subject to §8.9, and `https://w3id.org/directkg/vocab/dkgm/docs` for current vocabulary documentation). Use version-specific references when the version is technically relevant (for example, `https://w3id.org/directkg/vocab/dkgm/0.1.1` identifies that vocabulary version, unlike the unversioned current vocabulary PID). Do not establish new PIDs merely to satisfy this convention; use maintained current locations where no appropriate PID exists. Preserve the distinction between an ontology identifier, a representation URL, and a hosting location.

#### Public and internal references

- Never use commit-pinned links in user-facing documentation. Do not display Git commit numbers, internal rule references, or decision histories merely to substantiate public technical explanations.
- Link to the maintained current transformation specification on `main` where useful to contributors (including in `README.md` and P24). Review the technical content for consistency whenever a new specification is adopted; a stable link does not replace that review.
- Use version-specific references for published versions when technically relevant and for the intended software release under §8.9. These references identify releases separately from commit-pinned development snapshots.
- Reserve commit-pinned links for internal traceability where exact historical identification is necessary. Preserve original historical references in internal records rather than silently updating them to later sources.
- Retain academic citations, source attribution, and licensing references.

#### Cross-references and general link conventions

Link to the owning page or section instead of repeating complete control tables, policy matrices, primitive registries, or mapping algorithms. In particular: P18 owns control values and defaults; P21 owns diagnostic policies and outcomes; P03 owns CLI codes; P19 owns general identity construction; P11 owns inverse-specific construction; P05 owns external metadata and provenance details; P13 owns detailed material-chain and OWL property-simplicity explanations; P06 provides conceptual summaries and links to mapping owners; P17 summarizes artifact delivery and owns the first-release input-file preservation boundary while linking to P03, P05, and P21 for interface- and policy-specific contracts.

- Use concise, descriptive link text that communicates the destination rather than generic text such as “click here.”
- Display literal URLs when the URL itself is relevant information, such as an ontology IRI, import target, or documented PID.
- Link to the authoritative source rather than an unnecessary intermediary, subject to the PID preference above.
- Avoid redundant links to the same destination within a short passage.
- Preserve existing functional URLs and section anchors.
- Use verified API-object cross-references only when the target exists.
- Give images descriptive alternative text.
- Verify links, anchors, downloads, and API cross-references. The only exception for a destination awaiting software publication is the intended release reference under §8.9. A registered route or a reference in prepared sources does not establish live resolution.

### 8.9 Release-aware documentation (DC12)

**Write durable, version-neutral maintained guidance by default.** General installation, orientation, usage, and references to the software or the independently versioned DKGM Vocabulary should avoid unnecessary repeated version numbers. Prefer ordinary compatible-release installation from PyPI, reporting the actual installed version, and clear instructions for selecting a published source tag rather than hard-coding a particular tag in general guidance. Distinguish a selected release from a development checkout; the continuously updated website follows the repository and does not necessarily describe exactly the latest published release. For general software navigation use stable project/latest-release identifiers; for the current DKGM ontology and its documentation use the stable ontology IRI and documentation PID respectively.

**Retain exact versions where they matter.** Preserve designated synchronized current-version declarations, approved maturity and compatibility boundaries, version-specific citation and publication requirements, reproducible instructions and captured results, historical evidence, and the fixed embedded DKGM baseline. Cite the actual software/vocabulary version used, not a mutable latest-version identifier. Before tagging and building final immutable distributions, prepare release-specific installation, usage, citation, and release notes from the intended released version's perspective. Keep exact-version PyPI or source-tag instructions where reproducing that release is the reader's objective. Remove temporary preparation-stage wording that would become stale upon publication; do not make unsupported availability claims or imply that a later vocabulary release changes embedded or historical content. [I56]

**Keep statements of publication and use evidence-based.** Prepared release sources may already contain direct instructions and references to the intended registered release PID and tag. Use evidence before stating that an upload succeeded, a release or package is available, a destination resolves, archival succeeded, installation from the live index worked, or compatibility was verified. Omit unknown publication dates, DOI values, and other publication-dependent facts until established. Keep accurate availability descriptions where the material genuinely describes current development. A preparation branch or a pre-publication state of `main` or the website does not establish a published software release.

**Check the source before tagging and the destination after publication.** Verify that instructions and references agree with the approved version, package and interface names, registered PID routes, technical scope, compatibility boundaries, and available evidence. Where the intended release destination or installation necessarily awaits publication, record the limitation internally and verify that destination and installation afterward through the established release procedures. This exception is limited to intended release references. Require functional links for other resources and evidence for claims of live verification. Preserve genuine historical evidence with explicit context, actual limitations, independent vocabulary versions, and immutable historical releases. Update current-version fields selectively and retain meaningful conditions and historical version strings.

**Use the existing content owners.** During release preparation, review all public content for release-stage consistency, including the README that supplies the immutable PyPI long description, the public site, public contribution and other user-facing repository guidance, applicable current example-package READMEs, and release notes. Reconcile directly affected structured software metadata through its established owner. Outside release preparation, apply DC01–DC11 through incremental maintenance (§10). Keep the review focused on release-stage issues. Issue #9 remains closed, and ordinary maintenance continues without recurring general audits. Preserve unaffected text, transformation semantics, and immutable archived artifacts.

**Keep the approved release checks.** DC12 supersedes only WP04/WP06's requirement for conditional PyPI, tag, and citation wording in final release documentation. Retain the approved version, maturity, and compatibility decisions, metadata identity and consistency requirements, prohibition of unsupported publication claims, current release workflow, actual publication checks, and fail-closed gates G01–G09. Reconcile the validator's conditional PyPI prose requirement and its regression expectations through their own bounded, independently reviewed test and implementation changes. Use wording that follows this convention rather than artificial qualifications added to pass a validator. [I16]

## 9. Documentation build and API-reference boundaries

### 9.1 Framework connections

| Connection | Convention selected by this plan |
| --- | --- |
| Configuration | Root `zensical.toml` is the single site configuration. |
| Public source | `docs_dir` points to `documentation/site`, relative to that root configuration. |
| Build output | `site_dir` points to root `site`, separate from sources and internal specifications. |
| Navigation | Explicit navigation follows §6 and contains only available pages. Paths are relative to `documentation/site/`. |
| API renderer | Configure approved mkdocstrings integration and the Python handler against the actual package/source layout. Do not select a fictitious package path. |
| Publication | The eventual `.github/workflows/docs.yml` connects the documentation build to automatic GitHub Pages publication. This plan supplies a location and responsibility, not workflow code. |

The source/output/navigation conventions are supported by [T1] and [T2]. Zensical's documented mkdocstrings support and the Python handler's object directives support the curated API entry-point design. [T3]; [T4]

When documentation dependencies are introduced, record them in the real project dependency mechanism selected for the implementation. This plan prescribes neither a nonexistent `pyproject.toml` nor a second dependency manifest. Record and verify compatible versions as part of that work.

### 9.2 Handwritten material and generated API

`reference/api/index.md` is an authored wrapper: title, scope, useful links, and curated mkdocstrings directives. Source code/docstrings remain the authority for rendered signatures and implemented API descriptions. Rendered API content is generated during the documentation build into `site/`; do not commit copied generated signatures or a parallel manually maintained API catalog.

Document the actual public entry points and their intended use. Do not expose all internal modules automatically or invent module-specific pages to match a presumed architecture. If real API size warrants multiple wrapper pages, keep them under `reference/api/`, choose names from verified public API areas, and amend the inventory/navigation accordingly.

Keep usage examples in the Python library guide and detailed transformation semantics in the relevant Reference pages. Correct a generated API description through its source/docstring, subject to the separate authorization for code changes, rather than editing rendered output. Documentation authors must report a real implementation/specification disagreement instead of describing either side as conforming without evidence.

### 9.3 Conditional implementation details

The following implementation-dependent details must be verified against the actual implementation or publication, rather than inferred from the normative requirements or historical inspection: installation/distribution names and channels; supported Python versions; executable and input/output invocation mechanics; Python imports, call signatures, representations and exception types; package discovery settings; documentation dependency versions; the actual Pages URL and publication settings. For intended release instructions, apply §8.9's distinction between checking the source before tagging and verifying actual availability and installation after publication.

The shared JSON report schema, v1 diagnostic identifier boundary and runtime/delivery contract are settled under DK-DIAG-04–05, DK-GEN-10 and §15. See §11.2 for the distinction between accepted requirements and unspecified or implementation-dependent details. Accepted CLI option spellings/defaults and the specifically prescribed Python `relation_labels` parameter are already normative in §15. Their presence in the specification is distinct from implementation verification. Record that distinction when pages are written.

Do not put unresolved object directives or nonexistent page paths into an active build. An API reference without source cannot yet satisfy the generation obligation; mark that connection pending rather than fabricating output. A practical incompatibility with the mandated generator/API integration/hosting choices must be raised as a precise project issue. It does not authorize switching technologies.

## 10. Incremental maintenance (DC11)

Whenever a change affects the documentation, update the relevant content as part of the corresponding development assignment. Preserve the existing incremental maintenance process and automated verification mechanisms, reconciling source-reference and traceability practices with §§8.3 and 8.8. During numbered release preparation, review the public documentation corpus for release-stage consistency under §8.9 and reconcile affected structured metadata through its established owner. This release-specific check leaves the ordinary scope of incremental maintenance in place.

1. **Establish the current accepted baseline.** Retrieve the Architect-maintained consolidated specification from GitHub, checking its header, authority, registered revision, and applicable Architect Reviewer OK, and consult relevant implementation evidence. Historical open-issue notes and memory do not fill missing normative wording.
2. **Locate the content owner.** Use §§6–7 to select the existing primary page. Update that explanation and link to it from guides, conceptual summaries, and related mappings. Add a page only for a distinct reader task or coherent reference subject that no longer fits its owner.
3. **Propagate the accepted change.** Review and update directly affected explanations, examples, defaults, limitations, diagnostic descriptions, API docstrings where separately authorized, cross-references, and internal traceability. Apply all accepted documentation conventions in §8 to new and modified content. Preserve qualifications, defaults, exceptions, and requirement strength, and avoid unrelated editorial changes during focused documentation assignments. Do not describe an accepted behavior as implemented until verified.
4. **Preserve navigation and paths.** Keep existing public paths stable and follow §8.8's link conventions. Keep the inventory and Zensical navigation aligned when organization changes. Update the source tree only where an approved file-location change requires it. Avoid renaming a page merely because a rule gains a new ID or a baseline gets a new date. Preserve old anchors or provide a verified redirect when a published target must move.
5. **Keep evidence and versions current.** Maintain exact source and execution revisions and meaningful verification evidence internally (§8.3), without adding commit-pinned links or consulted-revision footers to public pages (§8.8). Review public technical content for consistency whenever a new specification is adopted; a stable link to `main` does not replace technical review. Update this document's internal baseline register and §7 traceability when adoption of a new consolidated specification changes their meaning, and preserve genuine historical facts without rewriting them as current information. Apply the version-neutral default under §8.9 during ordinary maintenance; retain exact versions where their purpose requires them, and update designated current-version declarations through the established release procedures.
6. **Verify the affected documentation.** Apply §12 to the changed pages and their dependencies, including independent Documentation Reviewer acceptance and existing release-tooling checks for synchronized metadata where applicable. Preserve the distinction between applicable checks, actual results, and checks not performed, and report remaining conditional content precisely.

| Aspect | Approved convention |
| --- | --- |
| Authority | Consult the current accepted transformation specification and relevant implementation evidence. |
| Content ownership | Update the primary documentation location for the affected topic. |
| Consistency | Review directly affected explanations, examples, defaults, limitations, and cross-references. |
| Terminology and style | Apply all accepted documentation conventions to new and modified content. |
| Traceability | Maintain meaningful verification evidence internally. |
| Links | Preserve functional paths and anchors; follow §8.8 (DC08). |
| Software and vocabulary versions | Apply the version-neutral default and retain exact versions where their purpose requires them under §8.9. Update designated current-version declarations through the established release procedures. Check instructions, citations, release notes, and intended release links. |
| Historical information | Preserve genuine historical facts without rewriting them as current information; maintain detailed development history outside user-facing documentation. |
| Scope | Avoid unrelated editorial changes during focused documentation assignments. |

This target layout supports staged implementation without prescribing waves. Authors can publish self-contained, specification-derived explanations before a runnable package exists if the availability status is explicit. Reserve implementation-dependent pages until they contain useful verified material; avoid empty placeholders in public navigation. A missing planned page is pending coverage, not a completed obligation. Require existing destinations for public links, with the narrow exception for intended software release references in §8.9.

Use the existing public content owners as the maintenance index; a separate documentation dashboard, additional style-checking software, mandatory periodic audits, duplicated normative rulebook, machine-readable coverage registry, traceability database, or generated navigation system is not required.

## 11. Exceptions and unresolved boundaries

### 11.1 Structural deviations

Routine wording changes, technical content refreshes, additional inline examples, and new subsections within a page's assigned responsibility need no separate structural approval. A justified page addition/split within an existing group can be proposed with its inventory/navigation/traceability amendment and a clear content owner.

Obtain an explicit project-owner structural decision before changing the public source root, replacing the configuration/navigation ownership convention, reorganizing top-level navigation groups, moving published paths without a preservation plan, or abandoning an obligation's destination. Explain the concrete need and the effect on links, duplication, and maintenance. Changes to accepted framework, hosting, API-generation technology, or transformation semantics require the relevant owner-approved decision, Architect registration and Architect Reviewer OK; approval of a layout exception alone cannot authorize them.

### 11.2 Specific unresolved or implementation-dependent matters

| Matter | Evidence and treatment |
| --- | --- |
| Concrete persistent DKGM URI | The project-owner decision of 2026-10-24 selects `U = https://w3id.org/directkg/vocab/dkgm` and the derived namespace `U#`. DK-GEN-04, import examples and tests use that identity. The correction of versions 0.1.0 and 0.1.1 in place was a historical explicit pre-release exception. It does not select a further versioning policy. |
| Installation and public interface mechanics | At [R1], no implementation or package metadata was present. [R3] contains implementation and package metadata; use the existing guide/API destinations and verify concrete details against current implementation and applicable accepted decisions. |
| Diagnostic representation and residual failures (settled for v1) | DK-DIAG-04 fixes the minimum shared JSON report structure, required members, types and context representations; RD-04 Decision 1 closes the v1 catalogue boundary (eight stabilized identifiers and meanings; other identifiers implementation-defined/unguaranteed, all codes nonempty). RD-04 Decision 2 settles runtime, configuration and delivery failure stages, CLI exit codes 0–7 and precedence in DK-GEN-10, DK-DIAG-04–05 and §15. C13 further clarifies replacement-aware aliasing and Python text-valued path inputs (`str | os.PathLike[str]` and `str | os.PathLike[str] | None`), C11 settles exact derived DKGM ontology identity rejection under DK-IRI-01, and issue #28 settles first-release caller responsibility for input-file preservation under §15 ([N3]). These are accepted requirements, not open design issues; concrete Python result/exception representations remain unspecified. |
| Build and publication realization | At [R1], tool versions, source discovery, workflow details, Pages settings and final URL were unconfigured. Repository configuration and workflow now exist ([R3]); verification of actual build/API connections and published settings belongs to applicable documentation work. No site build or deployment was performed for the historical C2 correction; DOC-FRAMEWORK remains authoritative. |
| Styling and optional features | A separate theme, custom templates, custom admonition components, multilingual site, versioned documentation, analytics, extra plugins, a separate documentation dashboard, additional style-checking software, mandatory periodic audits, and a traceability database have no requirement in this plan. Absence is not a product backlog or a reason to add infrastructure. |

At the historical inspection, the accessible normative baseline established the documentation foundations, and no missing authoritative text blocked the proposal. That assessment is bounded to the inspected baseline. For subsequent maintenance, check the current accepted consolidation under §10.

## 12. Minimum verification for subsequent documentation work

Apply checks appropriate to what actually exists. Before a build exists, perform source/inventory checks and state that build/API/publication validation is pending. Once the relevant implementation exists, verify the actual connections rather than recording them as assumed.

| Check | Minimum evidence |
| --- | --- |
| Structure agreement | Each public Markdown page has one inventory responsibility and appears once in active navigation under its assigned group. Verify the configured group hierarchy and page order independently of source directories. The target inventory may contain pending pages, but active navigation contains no nonexistent targets. Example-data and image directories are assets, not phantom pages. |
| Authority and traceability | Consulted normative baseline revision and relevant implementation evidence are identified in internal traceability and review records (not as public footers); every E01–E17 obligation has its planned explanation when the corresponding material is delivered. Relevant §7.2 topics are covered or explicitly pending. Technical accuracy against authoritative requirements and implementation evidence is verified, preserving each governing rule's conditions and strength. |
| Writing conventions and public boundaries | New and modified public documentation complies with §8: American English, Oxford comma, and approved date conventions (§8.1); canonical terminology and component qualification (§8.2); reader-oriented tone and public/internal content separation—excluding internal AI-agent orchestration, prompts, architectural decision histories, reviewer verdicts, historical test counts, and commit-specific narratives while preserving concise AI-assistance disclosure, authorship, attribution, and licensing (§8.3); sentence-case headings and content-specific organization (§8.4); purpose-driven Markdown formatting (§8.5); and selective native Zensical admonitions with accurate limitation distinctions (§8.7). |
| Links and anchors | Check internal relative `.md` links, planned stable anchors, retained website example downloads (`documentation/site/examples/files/`), canonical real-world result packages (`examples/`), image paths, and API cross-references. Inspect links under the actual Pages base path when available. Check external and repository links against §8.8's context-sensitive PID and `main`-branch link conventions. Confirm that user-facing documentation (including package `README.md` files under `examples/`) contains no commit-pinned links, Git commit numbers, or routine consulted-revision footers. Apply §8.9 to intended release destinations and record which live checks await publication. |
| Content boundaries | No duplicate canonical tables/algorithms; no inferred feature, blanket compatibility promise, unknown package/API name, fabricated diagnostic schema, or invented vocabulary identity. Specified and verified implementation behavior remain distinguishable. |
| Examples | Inline illustrative fragments conform to accepted transformation rules without inventing interfaces, controls, vocabulary terms, or results, and are distinguished from actual captured output where necessary (§8.6). Where complete downloadable or runnable examples are retained (Getting started in `documentation/site/examples/files/` and complete real-world evaluations under `examples/` per D06 [I36]), complete JSON examples satisfy the supported structure and internal references, delivered Turtle examples and provenance sidecars parse and express the intended accepted graphs, captured outputs are inspected for unintended disclosure of local machine information, implementation validation is claimed only when performed (with exact source and execution revisions preserved internally under `documentation/verification/`), and comparison respects blank-node renaming, RDF-list order, and provenance variability instead of assuming byte equality. |
| Framework/API feasibility | With real dependencies and source available, run a strict Zensical build, resolve all curated mkdocstrings targets, and inspect representative guide, mapping, API, code-block, admonition, and download rendering. Use the configured tool's link and navigation checks; do not assume that a successful build validates transformation semantics. |
| Publication boundary | When publication is authorized and implemented, confirm automated delivery through GitHub Pages, correct base-path links and assets, and exclusion of internal specifications, prompts, internal traceability records, and build caches. Verify that Pages is configured to publish through GitHub Actions and that the uploaded artifact directory matches the configured `site_dir` (`site/` in this layout). [T4] Configuration text alone is not deployment evidence. |
| Release-aware documentation (DC12) | Check affected maintained content for durable version-neutral guidance and substantively justified exact software and vocabulary versions under §8.9. Before tagging and building final distributions, review the public corpus and release notes for durable release language. Check the README as the distribution description, version and package/interface names, registered release routes, technical scope, compatibility evidence and limits, and preservation of historical and vocabulary versions. Record unavailable release destinations and installations internally. After authorized software publication, verify actual destination resolution and installation from the live index under the existing gates. Source consistency and build results do not establish publication. |
| Review and synchronized metadata | Obtain independent Documentation Reviewer acceptance for the submitted revision, retain existing release-tooling checks for synchronized metadata where applicable, and preserve the explicit distinction between applicable checks, actual results, and checks not performed. |

Completion of this structure specification does not require creating a website, implementation, test suite, API reference, or publication workflow. Those are later authorized tasks governed by the accepted project requirements and this approved organization.

## Source register

Historical repository sources below are pinned to `7870042a02e094dca772d6fdd6570ad7b2d02578` unless noted. [N3] is the current adopted normative baseline; [R5] preserves the Stage B starting tree and its original page-level and verification notes; [R4] records the Stage A coordination baseline check; [N1] and [R3] preserve the historical C2 adoption and inspection; [I9] records the owner-approved Stage A documentation conventions and clarifications. Tooling pages were checked on 21 October 2026; later implementation should verify compatibility with its actual selected versions.

- **[R1]** [Complete inspected repository tree](https://github.com/pedropaulofb/ontouml-directkg/tree/7870042a02e094dca772d6fdd6570ad7b2d02578), retrieved through GitHub's recursive Git-tree API with `truncated: false`.
- **[R2]** [Repository metadata](https://api.github.com/repos/pedropaulofb/ontouml-directkg), inspected 21 October 2026; default branch, homepage, and Pages state are time-specific metadata rather than immutable commit content.
- **[R3]** [C2 applicability inspection tree](https://github.com/pedropaulofb/ontouml-directkg/tree/1a956c5f23dc3008017c02a55f410c9318df92ba), verified `main` on 26 November 2026; governing baseline bytes at that revision matched [N1].
- **[R4]** [Stage A coordination inspection tree](https://github.com/pedropaulofb/ontouml-directkg/tree/12e351b6166096eb8969d061d798e248de573b9f), verified `main` on 2026-12-07; governing baseline bytes match [N2].
- **[R5]** [Stage B starting tree](https://github.com/pedropaulofb/ontouml-directkg/tree/d404320be13680ef72ac4a64a30044f8d8cdb16f), verified on 2026-12-10 against [N3]. Git history at this revision retains the former public governing-rule references, inspected-source and execution evidence, and attribution records removed during harmonization. [Stage B assignment](https://github.com/pedropaulofb/ontouml-directkg/issues/9#issuecomment-7550220166).
- **[N0]** [Historical normative specification](https://github.com/pedropaulofb/ontouml-directkg/blob/7870042a02e094dca772d6fdd6570ad7b2d02578/documentation/specification/2026-10-21%20-%20specification%20handoff.md), consulted in the original 21 October 2026 inspection.
- **[N1]** [Historical C2 adopted normative specification](https://github.com/pedropaulofb/ontouml-directkg/blob/3156ff81731a7ee5b4720245380bc2ccb72dcaf1/documentation/specification/transformation-specification.md), Consolidated 2026-11-26, adopted during C2 maintenance on 26 November 2026.
- **[N2]** [Historical Stage A adopted normative specification](https://github.com/pedropaulofb/ontouml-directkg/blob/80d792ee8e1022087f6b1943e9bc372dd327ff6b/documentation/specification/transformation-specification.md), Consolidated 2026-12-02, especially §§1–3, rule sections 5–14, §15 (including issue #28 first-release input-file preservation caller responsibility), and §16.
- **[N3]** [Current adopted normative specification](https://github.com/pedropaulofb/ontouml-directkg/blob/f115dbe04ace1bb5e9d550886fb564e52c234a4f/documentation/specification/transformation-specification.md), Consolidated 2026-12-08. Issue #54 adds the local artifact-location omission and explanation obligation under DK-GEN-10. The specification is byte-identical at [R5].
- **[I9]** [Issue #9 Stage A execution assignment and documentation conventions register](https://github.com/pedropaulofb/ontouml-directkg/issues/9#issuecomment-7484410925), 2026-12-07, indexing owner-approved conventions DC01–DC11 and clarifications (`#issuecomment-7480944758`, `#issuecomment-7480973765`, `#issuecomment-7482685329`, `#issuecomment-7482752280`, `#issuecomment-7482938197`, `#issuecomment-7483018326`, `#issuecomment-7483412918`, `#issuecomment-7483527356`, `#issuecomment-7483902636`, `#issuecomment-7484076103`, `#issuecomment-7484213258`, and linked `#36#issuecomment-7480359131` and `#27#issuecomment-7483015098`).
- **[I36]** [Issue #36 D06 — Approved public presentation and canonical result packages](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7487738997), 2026-12-07, approving the bounded layout and canonical artifact-location exception (`examples/`) for real-world model evaluation packages and authorizing bounded reconciliation of P23 and directly affected clauses.
- **[I50]** [Issue #50 M06 — Final structural approval and consolidated implementation brief](https://github.com/pedropaulofb/ontouml-directkg/issues/50#issuecomment-7557264672), 2026-12-09, indexing all accepted M01–M06 decisions, including the supplementary FAIRness rationale, and approving P26, navigation immediately after Home, entry links from Home and the root README, and directly affected structural provisions.
- **[I51]** [Issue #51 C07 — Accepted documentation structure and consolidated implementation brief](https://github.com/pedropaulofb/ontouml-directkg/issues/51#issuecomment-7601890863), 2026-12-10, indexing all accepted C01–C07 decisions (`#issuecomment-7566240671`, `#issuecomment-7566638468`, `#issuecomment-7567049168`, `#issuecomment-7567202830`, `#issuecomment-7592439036`, `#issuecomment-7601727916`, and `#issuecomment-7601890863`) and approving P27 (`directkg-and-gufo.md`), its illustrative conceptual figure asset, navigation immediately after Why DirectKG?, contextual cross-references from P01, P06, and P26, and directly affected structural provisions.
- **[I16]** [Issue #16 — Owner-approved DC12 and final reconciliation](https://github.com/pedropaulofb/ontouml-directkg/issues/16#issuecomment-7617392443), 2026-12-11. Registers release-aware documentation, the limited supersession of WP04/WP06 wording, and separate policy, test and implementation, public documentation, and final integration cycles. Follows the [owner's publication-ready wording instruction](https://github.com/pedropaulofb/ontouml-directkg/issues/16#issuecomment-7616752817).
- **[I56]** [Issue #56 — Owner-approved bounded DC12 refinement](https://github.com/pedropaulofb/ontouml-directkg/issues/56#issuecomment-7841446165), 2026-12-18, approving version-neutral maintained documentation and the targeted amendment of this specification and public guidance while preserving exact-version evidence and established release requirements. The [accepted D56-01 text](https://github.com/pedropaulofb/ontouml-directkg/issues/56#issuecomment-7841360004) is distinguished from the preliminary modification assessment.
- **[I62]** [Issue #62 — Approved unified reference hierarchy](https://github.com/pedropaulofb/ontouml-directkg/issues/62), recording owner approval under §11.1 for the nine top-level entries, the Reference subgroups, and the affected labels while retaining all existing page responsibilities and public paths.
- **[I64]** [Issue #64 — Improve reader-facing documentation headings and terminology](https://github.com/pedropaulofb/ontouml-directkg/issues/64), recording owner approval for the bounded reader-oriented heading and label refinements (**Explore the documentation**, **Input requirements**, **Output formats and guarantees**, and **Supported exporters**) while preserving all existing page identities, responsibilities, public paths, existing anchors, and technical meaning.
- **[W1]** [Current Architect registration workflow](../prompts/architect/architect.md).
- **[W2]** [Current independent Architect Reviewer](../prompts/architect/architect-reviewer.md).
- **[P1]** [Historical retired Documenter initialization/operation](https://github.com/pedropaulofb/ontouml-directkg/blob/7870042a02e094dca772d6fdd6570ad7b2d02578/documentation/specification/prompts/documenter-01-initialize-and-operate.md), source authority and integration responsibilities.
- **[P2]** [Historical retired Documenter consolidation handoff](https://github.com/pedropaulofb/ontouml-directkg/blob/7870042a02e094dca772d6fdd6570ad7b2d02578/documentation/specification/prompts/documenter-99-session-consolidated-specification.md), consolidated-baseline and incomplete-consolidation conventions.
- **[H1]** [Remaining-decisions handoff](https://github.com/pedropaulofb/ontouml-directkg/blob/7870042a02e094dca772d6fdd6570ad7b2d02578/documentation/specification/2026-10-21%20-%20remaining%20decisions%20handoff.md), opening authority/incomplete-reconciliation statement only; not accepted-requirement authority.
- **[H2]** [Test-suite structure proposal](https://github.com/pedropaulofb/ontouml-directkg/blob/7870042a02e094dca772d6fdd6570ad7b2d02578/documentation/specification/2026-10-21%20-%20test%20suite%20structure.md), separate structural scope, status, and earlier inspection baseline.
- **[V1]** [Existing DKGM vocabulary artifact](https://github.com/pedropaulofb/ontouml-directkg/blob/7870042a02e094dca772d6fdd6570ad7b2d02578/dkgm-vocabulary-v0.1.0.ttl), historical pre-migration artifact identity/namespace; does not supersede [N3], historical [N2] or [N1], or the 2026-10-24 identity correction.
- **[T1]** [Zensical basics](https://zensical.org/docs/setup/basics/), configuration scope and source/output directory settings.
- **[T2]** [Zensical navigation](https://zensical.org/docs/setup/navigation/), explicit nested navigation and source-relative paths.
- **[T3]** [Zensical MkDocs-plugin compatibility](https://zensical.org/docs/compatibility/mkdocs/plugins/), documented mkdocstrings integration; [mkdocstrings Python usage](https://mkdocstrings.github.io/python/usage/), object directives and source discovery.
- **[T4]** [Zensical publication](https://zensical.org/docs/publish-your-site/), documented automatic GitHub Pages publication through GitHub Actions.

[R1]: https://github.com/pedropaulofb/ontouml-directkg/tree/7870042a02e094dca772d6fdd6570ad7b2d02578
[R2]: https://api.github.com/repos/pedropaulofb/ontouml-directkg
[R3]: https://github.com/pedropaulofb/ontouml-directkg/tree/1a956c5f23dc3008017c02a55f410c9318df92ba
[R4]: https://github.com/pedropaulofb/ontouml-directkg/tree/12e351b6166096eb8969d061d798e248de573b9f
[R5]: https://github.com/pedropaulofb/ontouml-directkg/tree/d404320be13680ef72ac4a64a30044f8d8cdb16f
[N0]: https://github.com/pedropaulofb/ontouml-directkg/blob/7870042a02e094dca772d6fdd6570ad7b2d02578/documentation/specification/2026-10-21%20-%20specification%20handoff.md
[N1]: https://github.com/pedropaulofb/ontouml-directkg/blob/3156ff81731a7ee5b4720245380bc2ccb72dcaf1/documentation/specification/transformation-specification.md
[N2]: https://github.com/pedropaulofb/ontouml-directkg/blob/80d792ee8e1022087f6b1943e9bc372dd327ff6b/documentation/specification/transformation-specification.md
[N3]: https://github.com/pedropaulofb/ontouml-directkg/blob/f115dbe04ace1bb5e9d550886fb564e52c234a4f/documentation/specification/transformation-specification.md
[I9]: https://github.com/pedropaulofb/ontouml-directkg/issues/9#issuecomment-7484410925
[I36]: https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7487738997
[I50]: https://github.com/pedropaulofb/ontouml-directkg/issues/50#issuecomment-7557264672
[I51]: https://github.com/pedropaulofb/ontouml-directkg/issues/51#issuecomment-7601890863
[W1]: ../prompts/architect/architect.md
[W2]: ../prompts/architect/architect-reviewer.md
[P1]: https://github.com/pedropaulofb/ontouml-directkg/blob/7870042a02e094dca772d6fdd6570ad7b2d02578/documentation/specification/prompts/documenter-01-initialize-and-operate.md
[P2]: https://github.com/pedropaulofb/ontouml-directkg/blob/7870042a02e094dca772d6fdd6570ad7b2d02578/documentation/specification/prompts/documenter-99-session-consolidated-specification.md
[H1]: https://github.com/pedropaulofb/ontouml-directkg/blob/7870042a02e094dca772d6fdd6570ad7b2d02578/documentation/specification/2026-10-21%20-%20remaining%20decisions%20handoff.md
[H2]: https://github.com/pedropaulofb/ontouml-directkg/blob/7870042a02e094dca772d6fdd6570ad7b2d02578/documentation/specification/2026-10-21%20-%20test%20suite%20structure.md
[V1]: https://github.com/pedropaulofb/ontouml-directkg/blob/7870042a02e094dca772d6fdd6570ad7b2d02578/dkgm-vocabulary-v0.1.0.ttl
[T1]: https://zensical.org/docs/setup/basics/
[T2]: https://zensical.org/docs/setup/navigation/
[T3]: https://zensical.org/docs/compatibility/mkdocs/plugins/
[T4]: https://zensical.org/docs/publish-your-site/
