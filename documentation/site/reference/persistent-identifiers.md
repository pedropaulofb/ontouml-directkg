# Persistent identifiers and redirects

## Overview

OntoUML DirectKG registers persistent URLs (PIDs) with [W3ID](https://w3id.org/) under the namespace `https://w3id.org/directkg/`. These URLs identify project resources, technical reports and the DirectKG Mereology Vocabulary (DKGM). A **persistent identifier** is the URL to reference; a **redirect destination** is the current place an HTTP request is sent. Hosting locations can change while the PID remains stable. Prefer W3ID URLs when linking to the registered resources or using their RDF identities.

Use the `/vocab/dkgm` paths for the DKGM Vocabulary. The former generic DKGM paths have no compatibility aliases.

W3ID provides HTTP redirects, not the hosted documents or ontology content. Registration does not guarantee that a destination has been published or is reachable.

## Which identifier should I use?

| Purpose | Persistent identifier |
| --- | --- |
| Project entry point | `https://w3id.org/directkg/` |
| Documentation website | `https://w3id.org/directkg/docs` |
| Git repository | `https://w3id.org/directkg/git` |
| Project issue tracker | `https://w3id.org/directkg/issues` |
| PyPI distribution page (when available) | `https://w3id.org/directkg/pypi` |
| Latest GitHub release (when available) | `https://w3id.org/directkg/releases/latest` |
| Specific GitHub release (when available) | `https://w3id.org/directkg/releases/vX.Y.Z` |
| Technical report collection | `https://w3id.org/directkg/reports/` |
| Reports documenting a software release (when available) | `https://w3id.org/directkg/reports/vX.Y.Z` |
| Specific report manuscript's final package (when available) | `https://w3id.org/directkg/reports/vX.Y.Z/report-vN` |
| Specific report manuscript's PDF (when available) | `https://w3id.org/directkg/reports/vX.Y.Z/report-vN/pdf` |
| Current DKGM ontology identity | `https://w3id.org/directkg/vocab/dkgm` |
| Explicit current Turtle document | `https://w3id.org/directkg/vocab/dkgm/ttl` |
| Version 0.1.0 DKGM ontology identity | `https://w3id.org/directkg/vocab/dkgm/0.1.0` |

These are **project, report and vocabulary PIDs**. They are different from the ontology and entity IRIs DirectKG generates for a particular OntoUML model. For the latter, consult [Identifiers and naming](identifiers.md#base-and-ontology-iris).

### Software project and release identifiers

The registered software PIDs serve three distinct roles:

- **Software project PID (`https://w3id.org/directkg/`):** Identifies the OntoUML DirectKG software project as a whole across versions, matching the project identifier in [`CITATION.cff`](https://github.com/pedropaulofb/ontouml-directkg/blob/main/CITATION.cff). Use it to refer to the software project generally rather than to a specific release.
- **Version-specific release PID pattern (`https://w3id.org/directkg/releases/vX.Y.Z`):** Configured to redirect to the corresponding GitHub release tag (`https://github.com/pedropaulofb/ontouml-directkg/releases/tag/vX.Y.Z`). Cite version `1.0.0` using [`https://w3id.org/directkg/releases/v1.0.0`](https://w3id.org/directkg/releases/v1.0.0). The route can be registered before its destination is available. If you used a development snapshot, record the exact version and Git revision.
- **Mutable latest-release PID (`https://w3id.org/directkg/releases/latest`):** Configured to redirect to the latest published GitHub release. Use this PID for general navigation. For citation or reproducibility, use the version-specific PID because the latest-release target changes with each published release.

These software PIDs are distinct from the independently versioned DKGM Vocabulary PIDs (`https://w3id.org/directkg/vocab/dkgm` for the current ontology identity and `https://w3id.org/directkg/vocab/dkgm/X.Y.Z`, without a `v` prefix, for a specific vocabulary release). See [Citing OntoUML DirectKG](../index.md#citing-ontouml-directkg) for software citation guidance and [Mereology and DKGM](../mapping/mereology.md#canonical-vocabulary-and-import) for independent DKGM Vocabulary citation guidance.

### Technical report identifiers

- **Report collection PID (`https://w3id.org/directkg/reports/`):** Browse available software-baseline registries in the repository's technical-report releases folder, independently of the current software version.
- **Software-baseline report PID pattern (`https://w3id.org/directkg/reports/vX.Y.Z`):** Browse the registry for reports documenting the specified software release, if one exists.
- **Manuscript-specific PID pattern (`https://w3id.org/directkg/reports/vX.Y.Z/report-vN`):** Access the exact manuscript edition's final package, if available. The software tag identifies the documented baseline; `N` is a positive manuscript version number, independent of software versioning.
- **Direct PDF PID pattern (`https://w3id.org/directkg/reports/vX.Y.Z/report-vN/pdf`):** Access the manuscript PDF file directly, without navigating the final package folder. The browser may display or download the file.

Technical reports are optional. A software release may have zero, one or multiple manuscript editions. A report may be prepared or published after a later software release, and not every approved manuscript is deposited on Zenodo. The route patterns do not create or approve reports, and a matching request may lead to a nonexistent destination.

For scholarly citation, use the specific report edition's Zenodo version DOI if published there, or its manuscript-specific W3ID PID otherwise. The [report concept DOI](https://doi.org/10.5281/zenodo.25495705) identifies the evolving report independently of the software's DOI family. It resolves to the latest deposited report edition, which need not describe the latest software release. See [Citing OntoUML DirectKG](../index.md#citing-ontouml-directkg).

## Registered identifiers

The inventory covers the 20 redirect rules in the [registered W3ID configuration](https://github.com/perma-id/w3id.org/blob/master/ids/directkg/.htaccess). Actual HTTP responses depend on deployment and destination availability.

PID paths in these tables are relative to `https://w3id.org/directkg`. Destination abbreviations expand to:

- **SITE**: `https://pedropaulofb.github.io/ontouml-directkg`
- **REPO**: `https://github.com/pedropaulofb/ontouml-directkg`
- **RAW**: `https://raw.githubusercontent.com/pedropaulofb/ontouml-directkg/main`

`X.Y.Z` describes a numeric version **pattern**, and `N` a positive manuscript version **pattern**, not literal published identifiers. The expansions below represent the full absolute destinations in the rewrite rules.

### Project and distribution identifiers

| PID path / pattern | Resource or purpose | Configured redirect destination | HTTP | Qualification |
| --- | --- | --- | --- | --- |
| `/` | Project homepage | `SITE/` | 302 | Project PID; same destination as `/docs` |
| `/docs` | Documentation website | `SITE/` | 302 | Documentation entry point |
| `/git` | Source repository | `REPO` | 302 | Project source |
| `/issues` | Project issue tracker | `REPO/issues` | 302 | GitHub issue tracker |
| `/pypi` | Python distribution page | `https://pypi.org/project/ontouml-directkg/` | 302 | Package availability not guaranteed |
| `/releases/latest` | Latest GitHub release | `REPO/releases/latest` | 302 | Mutable target; requires a published release |
| `/releases/vX.Y.Z` | Specific GitHub release | `REPO/releases/tag/vX.Y.Z` | 302 | Version-specific pattern; matching tag may not exist |

### Technical report redirect rules

| PID path / pattern | Resource or purpose | Configured redirect destination | HTTP | Qualification |
| --- | --- | --- | --- | --- |
| `/reports/` | Technical report collection | `REPO/tree/main/documentation/technical-report/releases` | 302 | Browse available registries |
| `/reports/vX.Y.Z` | Software-baseline report registry | `REPO/tree/main/documentation/technical-report/releases/vX.Y.Z` | 302 | Matching software release may have no reports |
| `/reports/vX.Y.Z/report-vN` | Manuscript final package | `REPO/tree/main/documentation/technical-report/releases/vX.Y.Z/versions/report-vN/final` | 302 | Matching manuscript or final package may not exist |
| `/reports/vX.Y.Z/report-vN/pdf` | Manuscript PDF | `RAW/documentation/technical-report/releases/vX.Y.Z/versions/report-vN/final/ontouml-directkg-vX.Y.Z-technical-report-vN.pdf` | 302 | Matching PDF may not exist; see archived filename exception below |

The archived `v1.0.0/report-v1` PDF retains its original filename `ontouml-directkg-v1.0.0-technical-report.pdf` (without a manuscript suffix). An explicit rule preceding the general PDF rule resolves that edition's `/pdf` PID to this file without renaming it.

### Vocabulary and representation identifiers

| PID path / pattern | Resource or purpose | Configured redirect destination | HTTP | Qualification |
| --- | --- | --- | --- | --- |
| `/vocab/dkgm` | Current DKGM ontology IRI | `SITE/vocabulary/latest/index.html` or `SITE/vocabulary/latest/dkgm-vocabulary.ttl` | 303 | HTML by default; Turtle when `Accept` contains `text/turtle` |
| `/vocab/dkgm/ttl` | Current Turtle representation | `SITE/vocabulary/latest/dkgm-vocabulary.ttl` | 302 | Explicit Turtle route |
| `/vocab/dkgm/docs` | Current HTML documentation | `SITE/vocabulary/latest/index.html` | 302 | Explicit HTML route |
| `/vocab/dkgm/spec` | Alternative HTML documentation alias | `SITE/vocabulary/latest/index.html` | 302 | Not a separate transformation specification |
| `/vocab/dkgm/X.Y.Z` | Version-specific DKGM ontology IRI | `SITE/vocabulary/versioned/dkgm-vocabulary-vX.Y.Z.html` or `SITE/vocabulary/versioned/dkgm-vocabulary-vX.Y.Z.ttl` | 303 | HTML by default; Turtle when `Accept` contains `text/turtle` |
| `/vocab/dkgm/X.Y.Z/ttl` | Version-specific Turtle representation | `SITE/vocabulary/versioned/dkgm-vocabulary-vX.Y.Z.ttl` | 302 | Versioned document |
| `/vocab/dkgm/X.Y.Z/docs` | Version-specific HTML documentation | `SITE/vocabulary/versioned/dkgm-vocabulary-vX.Y.Z.html` | 302 | Versioned document |
| `/vocab/dkgm/X.Y.Z/spec` | Alternative version-specific HTML alias | `SITE/vocabulary/versioned/dkgm-vocabulary-vX.Y.Z.html` | 302 | Same document as `/docs` |

The registered paths for GitHub releases and technical-report software baselines include `vX.Y.Z`; vocabulary version paths use `X.Y.Z` **without** the `v`. See the [vocabulary version IRIs](#vocabulary-ontology-and-term-iris) for the current and earlier published DKGM releases.

## Vocabulary ontology and term IRIs

The [current DKGM Turtle artifact](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/latest/dkgm-vocabulary.ttl) declares the following:

| Kind | IRI | Meaning |
| --- | --- | --- |
| Ontology identity | `https://w3id.org/directkg/vocab/dkgm` | Current DKGM ontology |
| Current `owl:versionIRI` | `https://w3id.org/directkg/vocab/dkgm/0.1.5` | Annotation-property declarations in version 0.1.5 |
| Earlier `owl:versionIRI` | `https://w3id.org/directkg/vocab/dkgm/0.1.4` | Descriptive-metadata version 0.1.4 |
| Earlier `owl:versionIRI` | `https://w3id.org/directkg/vocab/dkgm/0.1.3` | Descriptive-metadata version 0.1.3 |
| Earlier `owl:versionIRI` | `https://w3id.org/directkg/vocab/dkgm/0.1.2` | Citation-only version 0.1.2 |
| Earlier `owl:versionIRI` | `https://w3id.org/directkg/vocab/dkgm/0.1.1` | Corrected version 0.1.1 |
| Earlier `owl:versionIRI` | `https://w3id.org/directkg/vocab/dkgm/0.1.0` | Corrected version 0.1.0 |
| RDF term namespace | `https://w3id.org/directkg/vocab/dkgm#` | Prefix for the generic property IRIs |

| Term | Full RDF term IRI |
| --- | --- |
| `dkgm:memberOf` | `https://w3id.org/directkg/vocab/dkgm#memberOf` |
| `dkgm:subCollectionOf` | `https://w3id.org/directkg/vocab/dkgm#subCollectionOf` |
| `dkgm:subQuantityOf` | `https://w3id.org/directkg/vocab/dkgm#subQuantityOf` |
| `dkgm:componentOf` | `https://w3id.org/directkg/vocab/dkgm#componentOf` |

The term IRIs are **not additional path rewrite rules**: their `#` fragments identify RDF properties. The versioned ontology IRI is not a versioned term namespace. The HTML and Turtle redirect targets are **documents describing or representing** the ontology, not alternative IRIs to substitute for the ontology or its terms in RDF.

The default `import` mode uses the stable vocabulary IRI `U = https://w3id.org/directkg/vocab/dkgm`. The generic property namespace is `U#` in every [vocabulary mode](../mapping/mereology.md#vocabulary-delivery-modes). Use the stable ontology IRI for imports and the version or representation URLs for their respective resources.

## HTTP resolution and content negotiation

The W3ID service applies Apache rewrite rules in order; the documented migration rules retain that behavior. Matching rules marked `[L]` stop further processing for that pass.

- **302 Found** is used for project and report navigation and direct document and representation redirects (such as report `/pdf` and `/vocab/dkgm/ttl`).
- **303 See Other** is used for ontology IRIs, pointing the requester to an HTML or Turtle document while leaving the ontology's identity distinct from the document URL.

For the current ontology IRI, the configured resolution is:

```text
https://w3id.org/directkg/vocab/dkgm
               |
               v
         W3ID .htaccess
               |
     Does Accept contain "text/turtle"?
          /              \
        yes               no
         |                 |
       303               303
         |                 |
         v                 v
SITE/vocabulary/latest/   SITE/vocabulary/latest/
dkgm-vocabulary.ttl       index.html
```

`SITE` is the destination base defined above. Versioned ontology IRIs use equivalent rules pointing to the corresponding versioned files. This diagram illustrates **configured behavior**, not observed HTTP responses.

| `Accept` header | Configured `/vocab/dkgm` redirect |
| --- | --- |
| `text/turtle` | Turtle, HTTP 303 |
| `text/html` | HTML, HTTP 303 |
| Absent, `*/*`, or `application/ld+json` | HTML, HTTP 303 |
| `text/turtle;q=0` | Turtle, HTTP 303 (literal substring still matches) |

The actual condition checks whether the `Accept` header **contains `text/turtle`**, case-insensitively; it does not rank HTTP quality factors. No JSON-LD or RDF/XML target is configured. Explicit `/vocab/dkgm/ttl` and `/vocab/dkgm/X.Y.Z/ttl` routes select Turtle regardless of `Accept`.

## URL patterns and edge cases

- **Numeric versions:** The patterns accept three dot-separated nonnegative integer components, without leading zeroes in multi-digit components. They do not cover prerelease labels or extra components. Manuscript versions use `report-vN`, where `N` is a positive integer without leading zeroes.
- **Trailing slash:** Named paths accept one optional terminal `/`. The namespace root rule matches `/`; a slashless namespace directory request may undergo separate server-level directory normalization.
- **Paths and subpaths:** Rules are anchored to their defined paths, with no catch-all for arbitrary suffixes (such as `/vocab/dkgm/0.1.0/other`).
- **Query strings:** No DirectKG rule examines query parameters. Apache would normally carry an incoming query string into these destinations because no substitution specifies a new query string. This is a configuration interpretation, not a verified runtime claim.
- **Fragments:** HTTP requests do not transmit fragments such as `#memberOf`; the redirect rules cannot match them. A corresponding HTML anchor is not guaranteed by the URL rule.
- **Unusual `Accept` values:** The substring match also selects Turtle for `text/turtle;q=0` and mixed headers containing `text/turtle`, regardless of preference weights.
- **Publication:** Registered routes may point to unpublished package distributions, GitHub releases, report registries, final packages or PDFs, or vocabulary versions. A matching rule does not establish destination availability.

## Practical examples

These commands illustrate how to **inspect or follow** the documented routes. They do not represent tested responses; actual `Location`, `Content-Type`, and final status depend on the running services.

Browse the report collection:

```bash
curl -L https://w3id.org/directkg/reports/
```

Inspect the configured current Turtle negotiation:

```bash
curl -I -H "Accept: text/turtle" https://w3id.org/directkg/vocab/dkgm
```

Inspect the default HTML choice:

```bash
curl -I -H "Accept: text/html" https://w3id.org/directkg/vocab/dkgm
```

Follow the explicit Turtle representation endpoint:

```bash
curl -L https://w3id.org/directkg/vocab/dkgm/ttl
```

Inspect the published 0.1.0 version ontology's Turtle negotiation:

```bash
curl -I -H "Accept: text/turtle" https://w3id.org/directkg/vocab/dkgm/0.1.0
```

Reference vocabulary terms using their persistent namespace, **not** a redirected Turtle or HTML document URL:

```turtle
@prefix dkgm: <https://w3id.org/directkg/vocab/dkgm#> .
# dkgm:memberOf expands to https://w3id.org/directkg/vocab/dkgm#memberOf
```

The ontology IRI `https://w3id.org/directkg/vocab/dkgm`, version IRI `https://w3id.org/directkg/vocab/dkgm/0.1.0`, and representation route `https://w3id.org/directkg/vocab/dkgm/ttl` are distinct. The [default import example](../mapping/mereology.md#canonical-vocabulary-and-import) uses the ontology IRI.

## Authority and maintenance

The registered rules are maintained in [`perma-id/w3id.org/ids/directkg/.htaccess`](https://github.com/perma-id/w3id.org/blob/master/ids/directkg/.htaccess) ([raw source](https://raw.githubusercontent.com/perma-id/w3id.org/refs/heads/master/ids/directkg/.htaccess)). The [upstream namespace README](https://github.com/perma-id/w3id.org/blob/master/ids/directkg/README.md) describes administration.

The external `.htaccess` is the **technical authority** for mappings, conditions, status codes, and destination URLs; this page is their user-facing explanation. Destination URLs can change without changing the registered PIDs. Recheck the upstream file when updating the table, and distinguish registered behavior from verified live HTTP availability.

The [vocabulary publication process](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/README.md) governs creation of versioned Turtle and HTML artifacts. Pattern-based redirects do not publish those artifacts or technical reports by themselves.
