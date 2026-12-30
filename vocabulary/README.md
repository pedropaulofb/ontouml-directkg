# DirectKG mereology vocabulary publication

The **normative** source for each release is the immutable Turtle file
`vocabulary/versioned/dkgm-vocabulary-vX.Y.Z.ttl`. Versioned PyLODE HTML
snapshots are stored beside their sources. No version directories are used.

The highest numeric `X.Y.Z` release (not the most recently edited filename)
is promoted automatically to:

- `vocabulary/latest/dkgm-vocabulary.ttl` — exact copy of that release's Turtle.
- `vocabulary/latest/index.html` — exact copy of that release's PyLODE documentation.

The project-owner decision of **2026-10-24** authorizes a one-time pre-release
identity correction of the existing `0.1.0` and `0.1.1` Turtle/HTML files in place.
Their version numbers, metadata and logical axioms are retained; no new release
is created. The canonical ontology and converter import IRI is `https://w3id.org/directkg/vocab/dkgm`,
with term namespace `https://w3id.org/directkg/vocab/dkgm#` and preferred prefix `dkgm`.
Version IRIs are `https://w3id.org/directkg/vocab/dkgm/0.1.0` and `https://w3id.org/directkg/vocab/dkgm/0.1.1`.
At the time of that correction, `latest/` remained an exact copy of the highest
release, `0.1.1`. No legacy vocabulary or term aliases are retained. Source
changes do not deploy them.

The existing `0.1.1` patch increment corrected the documentation and added descriptive discovery
metadata, scope notes and examples. No terms, definitions or logical axioms
change. Although SemVer permits flexibility below 1.0.0, a minor increment is
unnecessary for this correction of the existing vocabulary's presentation.

The `0.1.2` patch adds a version-specific bibliographic citation. It retains
the existing ontology and term IRIs, creator, license, creation date, property
definitions and logical axioms. Its version fields, predecessor and modification
date identify the new release.

The `0.1.3` patch adds seven subject-oriented English `dcat:keyword` literals
and the stable `dcat:landingPage` IRI `https://w3id.org/directkg/vocab/dkgm/docs`.
The existing `rdfs:seeAlso` project documentation and repository links remain
unchanged. The citation and version metadata identify the new release; the
ontology identity, creator, license, descriptions, property definitions and
logical axioms are retained.

The `0.1.4` patch completes the focused property documentation by adding English
examples for `subCollectionOf`, `subQuantityOf` and `componentOf`, and scope
notes for `subCollectionOf` and `subQuantityOf`. All existing term annotations,
ontology identity, creator, license and logical axioms remain unchanged. The
version-specific citation, version fields, predecessor and modification date
identify the new release.

The `0.1.5` patch adds explicit `owl:AnnotationProperty` declarations for the
14 external non-built-in annotation predicates used in the vocabulary
(`dcat:keyword`, `dcat:landingPage`, `dcterms:bibliographicCitation`,
`dcterms:created`, `dcterms:creator`, `dcterms:description`, `dcterms:license`,
`dcterms:modified`, `dcterms:title`, `skos:definition`, `skos:example`,
`skos:scopeNote`, `vann:preferredNamespacePrefix` and
`vann:preferredNamespaceUri`) to resolve residual OWL 2 DL undeclared
annotation-property findings when DKGM is checked standalone or imported. All
existing ontology and property identities, descriptive annotations, creator,
license and logical axioms (the four generic object properties and three ordered
property chains) remain unchanged. The version-specific citation, version
fields, predecessor and modification date identify the new release.

## Citing DKGM

Cite the specific DKGM vocabulary version used, separately from the DirectKG
converter software. For version 0.1.5:

> Barcelos, P. P. F. (2026). *DirectKG Mereology Vocabulary*, version 0.1.5.
> https://w3id.org/directkg/vocab/dkgm/0.1.5

The versioned Turtle source provides this citation as
`dcterms:bibliographicCitation` from 0.1.2 onward. The generated HTML displays
the corresponding citation. Earlier
released RDF and HTML remain unchanged; use the relevant historical version IRI
when citing those releases.

## Read-only source validation

Use the same production source validator without generating HTML, synchronizing
`latest/`, committing files, or publishing anything:

```bash
python vocabulary/scripts/build.py --check-only
```

By default this validates every versioned Turtle source, using the existing
numeric release discovery. To check selected versioned source files instead:

```bash
python vocabulary/scripts/build.py --check-only vocabulary/versioned/dkgm-vocabulary-v0.1.0.ttl
```

Validation failures return a nonzero status and identify the file, resource,
predicate, expected condition, and observed problem. `--base SHA` retains the
existing optional immutability comparison; source validation does not establish
a new comparison baseline or change publication workflows.

The source contract checks ontology/version identity, the hash namespace and
preferred prefix, the four object properties, and the three ordered binary
chains required by DK-GEN-04. RDF lists are checked structurally, including
branching, cycles and termination. Other logical axioms, including incoming
alignments and source-specific properties, are rejected by the current contract.
Equivalent serialization order, prefix aliases, list-node identifiers, repeated
identical statements and redundant identical chains do not change the contract.
This is source validation, not a general OWL equivalence or consistency reasoner.

Required ontology metadata is title, description, one or more creator IRIs, the
existing CC BY 4.0 license IRI, creation/modification date-times, namespace hints
and version fields. Identity fields, namespace hints, license and date-times are
single-valued; textual metadata may have multiple values. Each property needs a
nonempty English label and definition. Additional textual annotations and
languages are allowed under the existing descriptive predicates; language tags
are checked against RFC 5646 syntax without a network registry lookup.

Date-time checks preserve original literal spelling rather than allowing parser
normalization to hide invalid syntax. Chronology accounts for timezone offsets
and fractional seconds. Two timezone-less values are compared as local values;
mixed timezone presence must establish an unambiguous order across the possible
14-hour offset range. No execution-machine timezone or build timestamp is added.

`SOURCE_CONTRACTS` in `scripts/build.py` explicitly registers releases `0.1.0`,
`0.1.1`, `0.1.2`, `0.1.3`, `0.1.4` and `0.1.5`, sharing the same property/chain inventory.
Versions `0.1.1` onward also require term `rdfs:isDefinedBy`, verified project links, focused
English scope notes and examples, and `owl:priorVersion` derived from the actual
preceding release. Versions `0.1.2` onward additionally require their approved
version-specific bibliographic citation as a single English literal. Versions
`0.1.3` onward require exactly the seven approved English keywords and the stable
landing-page IRI; earlier contracts do not permit these new predicates. Versions
`0.1.4` onward also require the additional focused English examples for `subCollectionOf`,
`subQuantityOf` and `componentOf`, and scope notes for `subCollectionOf` and
`subQuantityOf`. Version `0.1.5` additionally requires explicit
`owl:AnnotationProperty` declarations for exactly the 14 approved external
annotation predicates, rejecting missing declarations, unrelated declarations,
incompatible entity typing and extra assertions on those predicates. Earlier
contracts retain their original annotation requirements and do not permit
`owl:AnnotationProperty` declarations.
For subsequent releases, retain the citation metadata in the reviewed contract.
Reuse the preceding contract when its rules and citation components remain
appropriate; review the author, title and citation year when they change.
The year is explicitly approved in the contract, not inferred from the
modification date or the execution clock. The citation's version and persistent
version IRI are derived automatically from the release version, using the same
formatter for preparation and validation.
An unregistered release fails with a request for a reviewed contract, rather
than silently inheriting rules that might be wrong for it. Future accepted
evolution must preserve the historical registration and deliberately add the
applicable contract. The historical release does not acquire new metadata
requirements. Source validation does not inspect HTML presentation or repair
generated representations; known 0.1.0 HTML limitations do not make it fail.

## Explicit source preparation

Edit a separate Turtle draft containing the approved annotations and an accurate
`dcterms:modified` date-time. Retain the original creation date and creator/license
metadata. Register the reviewed release contract, then explicitly select its
patch or minor increment:

```bash
python vocabulary/scripts/build.py --prepare-release patch --draft /path/to/edited-draft.ttl
```

Preparation validates existing sources, calculates the next version numerically,
and derives the immediate predecessor's version IRI from discovered release files.
It sets the draft's version fields and `owl:priorVersion` in a **new** versioned
Turtle file. For a citation-bearing release it also automatically generates
`dcterms:bibliographicCitation` from the reviewed citation components and the
calculated release version. A missing citation, the exact new citation, or the
unchanged preceding release citation is accepted in the draft; other conflicting
or ambiguous values are rejected. A subsequent release contract must retain
reviewed citation metadata once a preceding release has a citation.
A draft may identify either the preceding or prepared version. An unchanged
predecessor inherited from a copy of the preceding release is advanced
automatically; conflicting or ambiguous values are rejected. Existing Turtle or
HTML targets are never overwritten, and failed source validation creates no
release. The input draft, historical files, HTML and `latest/` stay unchanged.
Ordinary builds and `--check-only` never maintain or repair Turtle metadata.

This is a local preparation operation, not a GitHub release or deployment.
For `0.1.1`, it derives `https://w3id.org/directkg/vocab/dkgm/0.1.0` as predecessor.

## Generated documentation

The existing PyLODE `ontpub` profile is retained. Focused postprocessing reads
definitions, independent comments, scope notes, examples and ordered property
chains from the source graph. Chain expressions link both operands and their
conclusion to term anchors. Creator names are read from the existing creator
labels and shown beside their identifiers. Where the release contract requires
a bibliographic citation, its exact text and language are displayed and checked
against the source. For releases with reviewed discovery metadata, the keywords
(including their language tags) and landing-page link are displayed and checked
against the source. PyLODE's JSON-LD remains intact.

The existing transparent PNG logo and SVG favicon under `branding/` are embedded
unchanged as data URLs, making the standalone HTML independent of asset paths.
Only the logo's proportional size is styled; the PyLODE layout is retained.
Navigation uses the `/vocab/dkgm` routes
[merged upstream on 26 October 2026](https://github.com/perma-id/w3id.org/commit/51c4025f381ede8f543bc27bf9ff8b2f1feb6612):
project docs, repository, ontology, current Turtle, and this version's IRI/Turtle.
The Turtle alternate link always identifies the snapshot's own version, including
when the same HTML is copied to `latest/`. Version navigation is generated from
discovered releases up to that snapshot's version; immutable pages do not acquire
future entries.

The resource links use locally styled text pills with wrapping and a visible
keyboard-focus outline. The release links are labeled **Available versions**.
Postprocessing removes only PyLODE's orphaned comma-only separator spans directly
under the content container, preserving actual cardinality annotations and
separators inside property tables.

New-contract HTML is checked against its source graph for object-property term
sections, declared annotation-property sections (when required by the release
contract), exact annotation text, chains and references, creator attribution,
branding, navigation, Turtle alternate links, JSON-LD presence, unique anchors
and local resources. Historical `0.1.0` HTML retains its earlier presentation
contract; all releases check the exact ontology/property identities (including
exact object- and annotation-property section inventories) and embedded JSON-LD
ontology IRI. Builds check that `latest/` representations equal the highest
versioned artifacts byte for byte.

## Building representations locally

Run with Python 3.12:

```bash
python -m pip install -r vocabulary/scripts/requirements.txt
python vocabulary/scripts/build.py
python -m unittest discover -s vocabulary/scripts/tests -v
```

The build validates metadata and release immutability (with `--base SHA`),
generates missing HTML snapshots with PyLODE's `ontpub` profile, then
synchronizes `latest/`. It does not overwrite previously generated
versioned HTML. The GitHub Actions workflow (`.github/workflows/publish-vocabulary.yml`)
validates on pull requests (retaining pip caching in its `validate` job) and
automatically commits generated representations on pushes to `main` or manual
runs on `main`, after a read-only publication gate. Its `prepare` and
`publish-site` jobs disable Actions caching (`cache-mode: none`), and
`publish-site` calls `.github/workflows/docs.yml` (which also sets workflow-level
`cache-mode: none` and fail-fast bash defaults) with the prepared commit SHA.
That workflow builds the Zensical documentation and includes both
`vocabulary/latest/` and `vocabulary/versioned/` under the site's `vocabulary/`
path in a single GitHub Pages artifact. The documentation homepage and
vocabulary pages therefore share one publisher rather than replacing each
other's site. To serve the site, configure **Settings → Pages → Build and
deployment → GitHub Actions**. Workflow configuration alone is not evidence of
successful deployment.

## Publication gates and historical integrity

Generation and publication use the same source and HTML contracts. Publication
adds a required Git integrity gate; the ordinary `--check-only` source interface
remains available without Git history or HTML checks.

```bash
git fetch --no-tags origin refs/heads/main:refs/remotes/origin/main
python vocabulary/scripts/build.py --check-only --publication
```

The gate requires a complete checkout and the canonical DirectKG origin. Its
independent historical floor is reviewed main commit
`957a83454a3bcc9fcf73388fb2d2e2bb467a4561`, which contains the established 0.1.0
Turtle and HTML. Fetched main must retain that commit on its first-parent history,
and the candidate must contain fetched main. Later main snapshots extend the
protected inventory: each versioned path is compared with its earliest bytes in
that accepted history, including paths subsequently removed. The approved exceptions
are narrowly pinned in `scripts/build.py`. `IDENTIFIER_CORRECTION` contains four
path-specific SHA-256 before/after pairs for the authorized 0.1.0/0.1.1 identity correction.
`PRESENTATION_CORRECTION` adds one exact 0.1.1 HTML before/after pair for the
owner-approved 2026-10-25 navigation and stray-comma fix. These corrections are
applied in order, so older baselines require the final approved bytes; obsolete
intermediate HTML cannot be restored. All other comparisons require exact
equality. No runtime flag or caller-selected ref grants a general overwrite
permission. Other paths and later changes retain the existing byte protections,
even if a particular deployment failed.

When the candidate is itself main's tip, its strict prior history supplies the
comparison, allowing genuinely new artifacts at the tip. The pinned historical
floor remains protected, with only the exact corrections described above. The gate also compares the complete source
artifact inventory and bytes with the candidate's committed Git objects; this
separate cleanliness check does not serve as historical evidence. Missing refs,
shallow history, an untrusted origin, a missing anchor, stale candidates, changed
historical bytes and removed historical files all fail rather than skipping the
integrity check. No push-event predecessor, new state branch, publication ledger,
release list or additional write permission is required. Workflows fetch main
immediately before using this evidence; the read-only gate itself does not fetch
or write Git state.

For generation in publication workflows, `prepare` checks out the triggering
event commit (without `ref: main`), fetches trusted `origin/main`, and runs the
standard-library-only guard
`python3 vocabulary/scripts/publication_provenance.py check-prepare` before
`actions/setup-python` or `pip install` to verify the canonical repository and
origin, a non-shallow clean checkout, and that `HEAD` and `GITHUB_SHA` match
current `origin/main` on `refs/heads/main`.
`build.py --publication` then applies the same historical gate before
generating missing representations. Preparation commits generated files locally,
runs `--check-only --publication`, and only pushes the prepared commit if that
check succeeds. Existing branch protections and the main-only promotion
condition remain in place.

Both reusable and manual documentation runs check out the triggering event
commit (with `fetch-depth: 0` and `persist-credentials: false`), fetch full
trusted `origin/main`, and run
`python3 vocabulary/scripts/publication_provenance.py prepare-build` before
`actions/setup-python` or `pip install`. That guard authorizes only reusable
calls from `publish-vocabulary.yml` on `refs/heads/main` (`push` or
`workflow_dispatch` with a 40-character lowercase hex `source_ref`) or direct
`docs.yml` `workflow_dispatch` runs (with empty `source_ref`). It verifies the
canonical repository/origin, a non-shallow clean checkout matching `GITHUB_SHA`,
and first-parent `origin/main` ancestry (for reusable calls and
`refs/heads/main` runs). When the target commit differs from the event commit,
it allows only a single-parent child whose delta is limited to
`vocabulary/latest/` outputs and newly added `vocabulary/versioned/*.html`
snapshots matching existing event-commit `.ttl` blobs (leaving versioned
`.ttl` blobs unchanged), before detaching `HEAD` to that target commit and
recording `source_sha`. The `build` job then builds the Zensical site, copies
the vocabulary artifacts, and runs:

```bash
python vocabulary/scripts/build.py --check-only --publication --site site
```

This validates the actual staged RDF, HTML, version references, chains, internal
links, fragments and embedded assets, including links relative to `latest/`.
It checks required artifact pairs and inventories, latest/versioned equality,
and exact source-to-site bytes. It neither repairs stale copies nor regenerates
HTML. Historical 0.1.0 keeps its earlier presentation contract plus the shared
identity checks. Any required
failure stops Pages artifact upload. No external-link availability test is part
of this deterministic gate. GitHub Pages remains the single combined publisher.

## Coordinated W3ID validation

The W3ID migration was accepted in upstream
[commit `51c4025f381ede8f543bc27bf9ff8b2f1feb6612`](https://github.com/perma-id/w3id.org/commit/51c4025f381ede8f543bc27bf9ff8b2f1feb6612).
The [configuration at that commit](https://github.com/perma-id/w3id.org/blob/51c4025f381ede8f543bc27bf9ff8b2f1feb6612/ids/directkg/.htaccess)
and the [current upstream file](https://github.com/perma-id/w3id.org/blob/master/ids/directkg/.htaccess)
replace the deleted migration-branch reference. The former `/vocab` routes are
withdrawn under the explicit pre-release decision; no aliases or replacement
resource are introduced. Project navigation routes and representation targets
are unchanged. Accepted registration does not establish current HTTP availability.

Validate all required paths, optional slashes, negotiation defaults, release
patterns, retired paths and unrelated project rules against that actual file:

```bash
python vocabulary/scripts/tests/check_w3id_routes.py ../w3id.org/ids/directkg/.htaccess
# Add --baseline /path/to/upstream.htaccess to compare unchanged project rules.
```

This is a static rule check, not a live HTTP test. Run the W3ID repository checker
and Apache checks separately using its contribution instructions.

## Verification after an authorized deployment

The documentation workflow's read-only `verify-publication` job runs only when
the main-only `deploy` job confirms that `EXPECTED_SHA` is a 40-character
lowercase hex SHA matching the single `refs/heads/main` line returned by
`git ls-remote --heads`, the Pages deployment step succeeds, and `deploy`
emits the matching `deployed_sha`. Rather than checking out the prepared child
commit directly, `verify-publication` checks out the triggering event source
(`fetch-depth: 0`, `persist-credentials: false`), fetches trusted
`origin/main`, and runs the standard-library-only `stage-verify` step before
`actions/setup-python` or `pip install`:

```bash
python3 vocabulary/scripts/publication_provenance.py stage-verify
```

`stage-verify` requires `refs/heads/main`, an authorized caller/workflow identity,
and exact equality between `DEPLOYED_SHA`, `BUILD_SHA`, and the validated
target SHA, with both event and deployed commits on `origin/main` first-parent
history (and the same single-parent child-delta check if they differ). It
verifies the complete `latest/` and paired `versioned/` inventory against the
event commit's versioned `.ttl` blobs and writes only those passive Git blobs
read-only (`0400` files in `0500` directories) under a temporary
`directkg-verify-*` directory in `RUNNER_TEMP`, leaving the event checkout
unchanged. After Python and dependency installation, the job invokes:

```bash
python vocabulary/scripts/verify_deployment.py --vocabulary-dir "$STAGED_VOCABULARY_DIR"
```

An `always()` cleanup step runs whenever a stage directory was created to
remove that verified non-symlink `directkg-verify-*` direct child of
`RUNNER_TEMP`:

```bash
python3 vocabulary/scripts/publication_provenance.py cleanup-stage --stage-root "$STAGE_ROOT"
```

When invoked directly outside the workflow without `--vocabulary-dir`,
`verify_deployment.py` checks the repository's `vocabulary/` directory; passing
an empty or invalid `--vocabulary-dir` fails input validation.

Do not use this command to imply that a feature-branch version has been deployed.
It performs no deployment, commits or artifact changes. The verifier first uses
the shared local artifact contracts, then checks W3ID current/version
IRIs with HTML and Turtle Accept headers, plus their explicit `/docs` and `/ttl`
routes. Expected 303/302 locations follow the coordinated `/vocab/dkgm` W3ID rules;
available versions come from release files. Ordinary subsequent HTTPS redirects
are followed with cycle/redirect bounds, and final decoded HTTP bytes must equal
the intended artifacts. HTML media types are checked; Turtle also permits normal
static-file fallback media types because byte equality and validated source RDF
already establish representation identity.

HTTP requests have 5-second connect and 15-second read timeouts. Each failed check
gets at most three attempts with 1- and 2-second delays, except deterministic
redirect errors, which fail immediately. Successfully verified target responses
are reused for equivalent routes. Network errors, HTTP 408/429 and server errors
are reported as external-infrastructure uncertainty (exit 2). Unavailable
representations, incorrect redirects or content mismatches fail postdeployment
verification (exit 1); invalid CLI arguments or local expected artifacts fail
input validation (exit 3). These are separate from deployment-action failures and do not label a
temporary W3ID or Pages outage as an RDF/OWL semantic error. Verification does not
roll back a completed deployment. Unit tests use mocked HTTP responses and do
not establish that any real deployment has passed verification.

The repository provides the OntoUML DirectKG Python library and CLI. See
[Getting started](../documentation/site/getting-started.md) for installation
instructions and a runnable conversion example. A successful example does not
establish complete converter conformance. The vocabulary's RDF license is CC BY
4.0. The repository's overall software license is Apache 2.0.
