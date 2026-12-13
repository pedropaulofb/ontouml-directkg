# Metadata and provenance

Use descriptive metadata to describe the ontology and transformation provenance to record how OntoUML DirectKG produced it. Choose the [provenance mode](#provenance-modes) independently of whether you supply descriptive metadata.

## Descriptive metadata

Source `Project.name` supplies the generated ontology's `rdfs:label`, and supported `Project.description` supplies its `rdfs:comment`, with the [source-text language rules](../reference/text.md#language-resolution). Absent/null/empty source text produces neither a fallback annotation nor a diagnostic solely for that condition. Project naming does not select ontology identity, mint a project resource, or add a project-ID annotation.

### External metadata file

DirectKG supports optional external descriptive metadata in a YAML file to enrich the generated ontology with publication-level annotations. External descriptive metadata is distinct from both source-project metadata (`Project.name` and `Project.description`) and [transformation provenance](#provenance-modes), and remains in the generated ontology in every provenance mode.

The supported YAML field structure follows the model-level `metadata.yaml` files maintained alongside model representations in the [OntoUML/UFO Catalog](https://w3id.org/ontouml-models). You can reuse an existing OntoUML/UFO Catalog metadata file or create your own compatible file. Your OntoUML model does not need to belong to the OntoUML/UFO Catalog, and the complete OntoUML/UFO Catalog metadata schema is not required. DirectKG ingests only the seven [supported metadata fields](#external-field-whitelist), all of which are optional.

External enrichment requires explicitly supplying a file named **`metadata.yaml`** through `--metadata-file PATH` on the command-line interface (CLI) or through the equivalent optional Python control. DirectKG does not discover or load `metadata.yaml` automatically. JSON, RDF, Ion, and other formats are not accepted through this mechanism. Python must expose an equivalent optional metadata-file control of type `str | os.PathLike[str] | None` without a prescribed parameter name; `None` denotes no explicitly supplied metadata file. In the current implementation, [`convert()`](../reference/api/index.md#ontouml_directkg.convert) exposes this control as `metadata_file`. Path-like objects must provide a string-valued filesystem path; raw `bytes` and bytes-valued path-like objects are not accepted or automatically decoded. Supplying an unsupported Python input representation or a path whose filename is not `metadata.yaml` is rejected **before conversion starts** under every input policy (CLI exit `2`; Python programmatic configuration error; no conversion start, outcome, ontology, provenance sidecar, or conversion-diagnostics report), remaining distinct from file-existence, read, YAML-parse, or content failures on an explicit `metadata.yaml` path (see [Metadata input](#metadata-input)).

The following snippets are **illustrative usage examples**, not actual captured execution outputs. They show how to supply an explicit `metadata.yaml` file through both supported interfaces:

**CLI:**

```bash
ontouml-directkg model.json --output ontology.ttl --metadata-file metadata.yaml
```

See the [Command-line interface](cli.md) guide and [Configuration options](../reference/controls.md#established-controls) for full invocation options, output-path requirements, and exit codes.

**Python:**

```python
from ontouml_directkg import convert

result = convert(
    "model.json",
    metadata_file="metadata.yaml",
)
```

In Python, `convert()` performs the conversion in memory and writes no files; writing the generated ontology (and any active provenance sidecar) requires explicit artifact delivery such as `result.deliver(...)`. See the [Python library](python.md) guide and the [Python API reference](../reference/api/index.md) for delivery, serialization, and diagnostic-export operations.

Unlike the illustrative snippets above, the historically captured [ROSE evaluation](https://github.com/pedropaulofb/ontouml-directkg/tree/main/examples/oliveira2022rose) demonstrates external metadata ingestion on a real-world model using its actual [input `metadata.yaml` file](https://github.com/pedropaulofb/ontouml-directkg/blob/main/examples/oliveira2022rose/input/metadata.yaml).

### Supported metadata fields { #external-field-whitelist }

Only these seven fields are ingested from the supported OntoUML/UFO Catalog metadata structure:

| Field | Ontology predicate | Accepted nonempty shape |
| --- | --- | --- |
| `title` | `dcterms:title` | One string |
| `acronym` | `mod:acronym` | One untagged string |
| `contributor` | `dcterms:contributor` | List of contributor IRIs |
| `keyword` | `dcat:keyword` | List of strings |
| `source` | `dcterms:source` | List of source-resource IRIs |
| `landingPage` | `dcat:landingPage` | One IRI or a list of IRIs |
| `license` | `dcterms:license` | One license-document IRI |

`mod:acronym` denotes `https://w3id.org/mod#acronym`. All these statements describe the generated **ontology resource**. Optional absent/null/empty values add no annotation. Emit separate statements for list members, preserving supplied text and IRIs rather than concatenating values, inventing contributor identities, or looking up names externally.

Ignore all other fields, including `issued`, `modified`, `theme`, `editorialNote`, `ontologyType`, `language`, `designedForTask`, `context`, and `representationStyle`. They supply neither annotations, language information, nor transformation settings. Validate the supported subset rather than requiring unrelated OntoUML/UFO Catalog fields. The YAML document must nevertheless parse as a top-level mapping.

External YAML text is **untagged**: neither `Project.languages` nor the user language override propagates to it. An external title supplements the source project label through `dcterms:title`; it never replaces that label or supplies another `rdfs:label`, even when the project name is absent.

### Annotation-property declarations

The specified mapping adds one local `rdf:type owl:AnnotationProperty` triple per non-built-in annotation predicate actually used in the generated ontology. This applies to both literal and IRI values, including the seven metadata predicates above and [source identifiers](../reference/identifiers.md#source-identifiers). Multiple values or subjects using the same predicate share one declaration. A field that contributes no annotation because its value is absent, omitted, or rejected does not trigger a declaration.

An existing compatible declaration in the generated ontology or one guaranteed by the active import contract suffices. A prefix binding by itself supplies no declaration. OWL 2 already declares built-ins such as `rdfs:label` and `rdfs:comment`. The `owl:versionIRI` statement identifies the ontology version as part of the ontology structure.

If the generated ontology uses the IRI as an object or data property, or the selected vocabulary contract gives it either type, DirectKG omits the new declaration and preserves the annotation and logical property mapping. This check uses the generated ontology and the existing vocabulary contract. The usual controls and reporting apply. See [OWL profile conformance](../reference/output.md#owl-profile-conformance) for the limits of local declarations.

The following valid YAML is a **specification illustration**, not a file processed by DirectKG:

```yaml
title: Clinical Study Ontology
keyword:
  - clinical study
  - research
source:
  - https://example.org/study-source
language: pt
```

Assume a supported source project named `Clinical Study`, explicit language override `en`, entity base `https://example.org/study#`, default DKGM `import` and provenance mode `none`. The Turtle shows the selected metadata assertions and one declaration for each of the three external predicates used. The external `language` value is ignored. The excerpt omits the ontology declaration, default import, and domain axioms.

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix dcat: <http://www.w3.org/ns/dcat#> .

<https://example.org/study>
    rdfs:label "Clinical Study"@en ;
    dcterms:title "Clinical Study Ontology" ;
    dcat:keyword "clinical study", "research" ;
    dcterms:source <https://example.org/study-source> .

dcterms:title a owl:AnnotationProperty .
dcat:keyword a owl:AnnotationProperty .
dcterms:source a owl:AnnotationProperty .
```

## Provenance modes

The [control catalog](../reference/controls.md#established-controls) owns selectable controls and defaults. Provenance defaults to `embedded`:

| Mode | Transformation provenance | Descriptive metadata |
| --- | --- | --- |
| `none` | Not generated | Retained in ontology |
| `embedded` | Included in ontology graph | Retained in ontology |
| `sidecar` | Written separately as Turtle | Retained in ontology |

The ontology declaration, domain axioms, [selected DKGM output](../mapping/mereology.md#vocabulary-delivery-modes), descriptive metadata, and the applicable local [annotation-property declarations](#annotation-property-declarations) remain in the ontology in every provenance mode. Only locally emitted annotations trigger these declarations. Embedded provenance and the sidecar follow their respective execution-record mappings below. For annotations found only in imports, assess typing in the resolved imports closure. Under provenance `none`, do not perform provenance-only operations whose failure could prevent an otherwise valid conversion.

### Required provenance representation

When enabled, provenance records the following without selecting resource-IRI templates, Python objects, or a configuration-key schema:

| Information | Required representation |
| --- | --- |
| Each execution | A distinct `prov:Activity` |
| DirectKG software | A resource typed `prov:SoftwareAgent` and `schema:SoftwareApplication` |
| Software association | Activity → `prov:wasAssociatedWith` → software resource |
| DirectKG version | `schema:softwareVersion` on software resource |
| Completion timestamp | Activity's `prov:endedAtTime`, in UTC |
| Generated ontology | Ontology → `prov:wasGeneratedBy` → activity |
| Source JSON artifact | A `prov:Entity` used by the activity through `prov:used` |
| Effective configuration | Separate `prov:Entity`, also linked through `prov:used` |
| Supplied metadata file | Separate input entity through `prov:used`, without claiming successful use of a file never read or parsed |
| File content digest | SPDX checksum structure using SHA-256 |
| Concrete output file, sidecar mode only | Separate entity linked to ontology by `dcterms:isFormatOf`, with filename, serialization format, checksum, and generation relationship |

The configuration entity contains a **deterministically serialized YAML string** under `prov:value`, identified by `dcterms:format`. Record effective transformation settings, including defaults, subject to the embedded-output-file exclusion below. Configuration keys inside this literal are data, not RDF predicates.

When provenance is enabled, the effective configuration record must reflect the [ontology version IRI setting](../reference/output.md#optional-ontology-version-iri).

When provenance is enabled, the effective configuration YAML records the selected DKGM vocabulary mode, including default `import`. Recording the mode can change the YAML for a default run. See [Vocabulary delivery modes](../mapping/mereology.md#vocabulary-delivery-modes) for the default graph behavior.

Descriptive citations through `dcterms:source` differ from execution inputs actually processed through `prov:used`. Do not treat every cited source as an execution input.

#### Transformation activity identifiers

When transformation provenance is enabled, each conversion execution requires a distinct `prov:Activity` resource so provenance statements can link the generated ontology (`prov:wasGeneratedBy`), the generating software (`prov:wasAssociatedWith`), the UTC completion timestamp (`prov:endedAtTime`), the used input and configuration entities (`prov:used`), and—in `sidecar` mode—the concrete output file (`prov:wasGeneratedBy`) to that specific run.

The accepted specification requires a distinct `prov:Activity` for each execution without mandating a particular IRI scheme or template. In the current implementation, DirectKG generates each activity identifier automatically as a random version 4 UUID formatted with the `urn:uuid:` scheme (for example, `urn:uuid:a3bb189e-8bf9-4888-9912-ace4e6543002`). Using `urn:uuid:` with version 4 UUIDs is current implementation behavior rather than a normative identifier-format requirement.

These identifiers represent the transformation execution itself, distinct from both the source model and the generated ontology:

- **Transformation execution identity:** The `prov:Activity` identifier identifies one specific run of DirectKG. Repeated conversions of the same input file with identical settings are distinct execution events, so each run generates a new random version 4 UUID and records its own completion timestamp.
- **Source model identity:** The source OntoUML JSON artifact is represented separately as a `prov:Entity` linked from the activity through `prov:used` and characterized by its exact-byte SHA-256 checksum, while individual source elements are traced through their own [source identifiers](../reference/identifiers.md#source-identifiers) or `id`-strategy IRIs. Source filenames and source element identifiers do not become the activity identifier.
- **Generated ontology identity:** The generated ontology (`owl:Ontology`) keeps its own [ontology IRI](../reference/output.md#identity-from-the-entity-base) derived deterministically from the effective entity base, together with any caller-supplied `owl:versionIRI`. The ontology IRI and generated entity IRIs remain stable across repeated runs of unchanged input with identical settings, even though each run generates a different `prov:Activity` identifier.

Because `urn:uuid:` identifiers are Uniform Resource Names (URNs) rather than web addresses (HTTP or HTTPS URLs), they do not need to resolve to web resources. Their purpose is to provide a globally unique, location-independent identifier inside the RDF graph for an individual transformation run, not a dereferenceable page or hosted artifact.

This **specification illustration** shows the generated ontology resource, the per-execution `urn:uuid:` activity, the source JSON input artifact, and the declarations for the provenance terms shown. It omits domain axioms, the software-agent description, SPDX checksum details, the effective configuration entity, and any sidecar output-file entity.

```turtle
@prefix dcterms: <http://purl.org/dc/terms/> .
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix prov: <http://www.w3.org/ns/prov#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

<https://example.org/study> a owl:Ontology ;
    prov:wasGeneratedBy <urn:uuid:a3bb189e-8bf9-4888-9912-ace4e6543002> .

<urn:uuid:a3bb189e-8bf9-4888-9912-ace4e6543002> a prov:Activity ;
    prov:endedAtTime "2026-01-15T12:00:00Z"^^xsd:dateTime ;
    prov:wasAssociatedWith <https://github.com/pedropaulofb/ontouml-directkg> ;
    prov:used [
        a prov:Entity ;
        dcterms:format "application/json"
    ] .

prov:Activity a owl:Class .
prov:Entity a owl:Class .
prov:wasGeneratedBy a owl:ObjectProperty .
prov:wasAssociatedWith a owl:ObjectProperty .
prov:used a owl:ObjectProperty .
prov:endedAtTime a owl:DatatypeProperty .
dcterms:format a owl:DatatypeProperty .
```

### Execution-provenance declarations

The specified mapping requires a compatible `rdf:type` declaration for each term below when an emitted provenance statement uses it in the listed role. The prefixes in the table refer to `http://www.w3.org/ns/prov#` (`prov:`), `https://schema.org/` (`schema:`), `http://spdx.org/rdf/terms#` (`spdx:`), and `http://purl.org/dc/terms/` (`dcterms:`).

| Declaration type | Terms |
| --- | --- |
| `owl:Class` | `prov:Activity`, `prov:Entity`, `prov:SoftwareAgent`, `schema:SoftwareApplication`, `spdx:Checksum` |
| `owl:ObjectProperty` | `prov:used`, `prov:wasAssociatedWith`, `prov:wasGeneratedBy`, `spdx:checksum`, `spdx:algorithm` |
| `owl:DatatypeProperty` | `prov:endedAtTime`, `prov:value`, `schema:name`, `schema:softwareVersion`, `dcterms:format`, `spdx:checksumValue` |
| `owl:ObjectProperty` | `dcterms:isFormatOf`, only when the delivered sidecar links a concrete output file to the ontology |

The CLI and Python use the same placement rules. In the default `embedded` mode, the generated ontology carries both the provenance facts and their declarations. In `sidecar` mode, the separate provenance graph carries them, including when you access that graph in Python before delivery. Delivery adds the concrete output artifact to the sidecar, including its `dcterms:isFormatOf` link and the corresponding declaration when needed. The main ontology receives no declarations solely for sidecar provenance. Mode `none` produces no execution-provenance declarations.

An OWL built-in type for the role, a compatible declaration in the receiving graph, or one guaranteed by that graph's active import contract satisfies the requirement. Otherwise, the mapping adds one local triple per required term and type. Declarations in a separate artifact do not count. If the receiving graph or its guaranteed imports already give a required property a different OWL property type (object, datatype, or annotation), or type a required class IRI as a datatype, the mapping omits the conflicting new declaration and preserves the facts, mappings, diagnostics, and transformation outcome. It adds no imports and does not fetch vocabularies to check typing.

These declarations add triples to the asserted RDF while preserving existing provenance facts, resource identities, literal representations, and domain axioms. The generated ontology's `prov:wasGeneratedBy` link remains an object property assertion. Built-in terms, XSD datatypes, resource identities, and the reference to `spdx:checksumAlgorithm_sha256` do not independently trigger declarations. See [OWL profile conformance](../reference/output.md#owl-profile-conformance) for the limits of these declarations.

### Optional automatic enrichment

The seven-field whitelist limits only external-file ingestion. Additional metadata or provenance may be generated when reliably determined from the transformation context, source artifact, generated ontology, software execution, or output process and meaningfully useful. This permission remains subject to the selected provenance mode, the sidecar-only output-file boundary, and explicit omission rules: it cannot generate [local filesystem artifact locations](#local-filesystem-locations), indirectly ingest ignored external metadata fields, or add RDF origin markers solely to distinguish generated relation labels.

This permission does not authorize additional annotations solely recording the `participation`, `creation`, `termination`, `participational`, or `manifestation` stereotype declarations. Their [ordinary-mapping](../mapping/relations.md#participation-creation-and-termination) and [partial-mapping](../mapping/relations.md#participational-and-manifestation) boundaries still preserve independently required source descriptions, labels, applicable source-ID annotations, and association-end annotations under their own rules.

The same exclusion applies to [`mediation`, `characterization`, and `externalDependence`](../mapping/relations.md#mediation-characterization-and-external-dependence), while their independently required annotations and accepted axioms remain applicable. For [`bringsAbout` and `triggers`](../mapping/relations.md#bringsabout-and-triggers), omit annotations added solely to record either stereotype declaration. Authored descriptions that mention the stereotype and other independently required annotations follow their existing rules.

Use appropriate **established external vocabulary terms**, without DirectKG-specific metadata/provenance predicates. Where no appropriate standard representation has been identified, the concept remains unsupported pending such identification or an accepted decision. Unavailable optional enrichment alone does not require abortion.

## Artifacts and digests

Before choosing an ontology output destination, also check the automatically derived sidecar destination when sidecar provenance is active, and any requested diagnostics destination. The caller must protect the supplied JSON and explicitly supplied `metadata.yaml` from irreversible damage in either interface, including delayed Python delivery and diagnostics export. See [Preserve your input files](../reference/output.md#preserve-your-input-files).

Sidecars use Turtle beside a **concrete ontology output path**, named `<output-stem>.provenance.ttl`: for example, `hospital.ttl` → `hospital.provenance.ttl`. Do not invent a name for stdout or an in-memory graph; CLI `stdout` ontology streaming remains outside the first-release scope. `<output-stem>.provenance.ttl` is a protected output-artifact path **only when `--provenance sidecar` is active**. Under `embedded` or `none`, no sidecar artifact is produced or protected; that pathname alone does not exclude its use for diagnostics, subject to the ordinary alias protection of the main ontology destination. See [Replacement-aware CLI aliasing](../reference/diagnostics.md#replacement-aware-cli-aliasing) for invocation and export treatment. Python must also expose separate provenance as a graph with explicit serialization, without a prescribed graph class or method.

Concrete output-file information—filename, serialization format, and content digest—belongs **only in sidecar mode**. Embedded provenance describes the ontology and transformation without representing its containing serialization as an external artifact describing itself. The embedded configuration record also excludes that concrete output-file information.

For file inputs, SHA-256 covers the **exact bytes read**. For the [required source JSON file](../reference/input.md#source-file-input), the checksum must use the bytes read from that file for the transformation; a serialization of parsed data must not substitute. These checksum requirements follow the existing provenance modes; `none` generates no transformation provenance. A sidecar's ontology-file digest covers the **final serialized ontology bytes**. Graph-equivalent files can have different byte digests because prefixes, statement order, blank-node labels, and whitespace need not be identical. The [serialization contract](../reference/output.md#graph-and-text-stability) preserves graph connections and ordered RDF lists.

The final ontology bytes used for that sidecar checksum include the `owl:versionIRI` statement when present. Version identification does not exempt that statement from the existing digest scope.

Do not compute a self-referential digest of embedded provenance. Accepted provenance exclusions remain valid and are not, by themselves, provenance-construction failures. The current version must not introduce canonicalized in-memory source checksums, additional checksum controls, or failure handling for such an extension. Existing input, provenance, and output failure policies remain unchanged.

### Local filesystem locations

In both `embedded` and `sidecar` provenance modes, and through both the CLI and the Python API, DirectKG does not automatically generate `prov:atLocation` statements for local filesystem locations of:

- the source OntoUML JSON file,
- an explicitly supplied `metadata.yaml` file, or
- the concrete ontology output artifact in `sidecar` mode.

This omission applies to both relative and absolute local filesystem paths. DirectKG also does not emit substitute or alternative representations of those omitted artifact locations in place of `prov:atLocation`, and [optional automatic enrichment](#optional-automatic-enrichment) cannot reintroduce them. Omitting these location statements is an accepted exclusion, not a provenance-construction failure.

All [required provenance records](#required-provenance-representation) remain in full and differ from this location omission:

- **Artifact entities, links, formats, and checksums:** Provenance retains the execution `prov:Activity`, software identity and version, UTC completion timestamp, ontology generation link (`prov:wasGeneratedBy`), applicable artifact `prov:Entity` nodes and `prov:used` links, serialization formats (`dcterms:format`), and exact-byte SHA-256 SPDX checksums.
- **Sidecar output filename:** In `sidecar` mode, the concrete ontology output entity retains the ontology output filename, its serialization format, its exact-byte checksum over the final serialized ontology bytes, its `dcterms:isFormatOf` link to the ontology, and its `prov:wasGeneratedBy` relationship to the activity, without adding a local filesystem location.
- **Effective configuration:** The effective configuration entity still records effective transformation settings in its deterministically serialized YAML literal, which can include a caller-supplied metadata-file path (`--metadata-file` in the CLI or the equivalent Python control) when external metadata was requested. Embedded provenance still excludes concrete output-file information from both the graph and the effective configuration record.
- **Caller-supplied descriptive metadata:** Source-project annotations and values ingested from an explicitly supplied `metadata.yaml` remain governed by [Descriptive metadata](#descriptive-metadata) and are not filtered or modified by this provenance omission.

Because the effective configuration record can include a caller-supplied metadata path, `sidecar` provenance retains the concrete ontology output filename, and caller-supplied descriptive metadata or source-model text is preserved under its own rules, this omission applies only to automatically generated local filesystem artifact locations in provenance and **does not guarantee path-free RDF output**.

## Failure boundaries

### Metadata input

An explicitly requested file that is missing, unreadable, malformed YAML, or not a top-level mapping produces ERROR. It is not absence of optional enrichment. `strict` and `tolerant` abort without ontology delivery. `best-effort` omits **all external metadata**, retains error severity, and continues other transformable input; absent another abort condition, the outcome is `completed-with-errors`.

Do not salvage fragments of malformed YAML. Once a valid mapping exists, invalid selected values follow the input-policy pattern: errors under `strict`/`tolerant`, with abortion under their structural-error rules; under `best-effort`, omit affected values and report errors, applying the member-level recovery below to supported lists. Ignored fields generate no field-validation diagnostics, although YAML syntax still must parse.

Best-effort metadata omission preserves source-project metadata, required ontology structure, domain axioms, and independently available provenance. Report the file failure and whether conversion aborted or external metadata was omitted through existing diagnostic mechanisms. Provenance must not claim successful use of metadata never read/parsed; effective configuration may record that it was requested.

### Recovery within metadata lists

With parseable YAML and a valid top-level mapping, `best-effort` validates each member of `contributor`, `keyword`, `source`, and list-valued `landingPage` independently against the [existing field requirements](#external-field-whitelist). Keep every valid member, including valid siblings of invalid members, preserving supplied text and IRIs as separate statements under their existing mappings.

| Supported list contents | Specified `best-effort` result |
| --- | --- |
| All supplied members valid | Retain all members under the existing mappings. |
| Both valid and invalid members | Retain every valid member, omit invalid members, and retain applicable ERROR diagnostics. |
| Nonempty list containing only invalid members | Produce no statements from that field, retain applicable ERROR diagnostics, and continue independent processing. |

An invalid member alone must not discard valid siblings, other independently valid selected metadata fields, or independent source transformations. Continue those contributions and preserve source-project metadata, required ontology structure, domain axioms, and independently available provenance under their existing rules.

When invalid members are encountered, conversion returns `completed-with-errors` unless another condition requires abortion. Eligible ontology output, structured diagnostic access and requested diagnostics-file delivery retain their [existing contracts](../reference/diagnostics.md#outcomes-and-output-eligibility). [CLI exit codes and delivery-failure precedence](cli.md#exit-codes-and-delivery-failures) also remain unchanged.

`strict` and `tolerant` still report ERROR and abort for invalid selected metadata. Member-level recovery changes neither whole-file failure handling nor the accepted field shapes, optional absent/null/empty-field handling, ignored fields, or provenance. Scalar `landingPage` remains one IRI; malformed YAML cannot be salvaged and invalid field shapes are not made acceptable.

This recovery rule adds no control, diagnostic identifier or report schema, and prescribes no diagnostic count. Preserve the diagnostics actually produced through the existing access and export mechanisms.

### Required construction versus later delivery

| Failure stage | Required behavior |
| --- | --- |
| Required provenance cannot be constructed under `embedded` or `sidecar` (conversion-time or post-conversion `sidecar` output-provenance construction inside explicit delivery before writing) | `REQUIRED_PROVENANCE` ERROR and `aborted` before writing any ontology or sidecar file under every input policy, including `best-effort`; leave existing ontology and sidecar files untouched, retain diagnostic access, and still attempt requested CLI JSON export |
| Post-conversion ontology-file delivery fails before main ontology write completes (path handling, Turtle serialization, UTF-8 encoding, creation/writing/replacement, or unexpected runtime error in that stage) | `ONTOLOGY_DELIVERY` ERROR; preserve established outcome and generated graph, leave existing ontology and sidecar files untouched, leave no partial ontology presented as valid, deliver no new sidecar, and attempt requested CLI JSON export (Python retains result/graph on serialization/encoding failure) |
| Post-ontology provenance-sidecar delivery fails after main ontology write succeeds (preparing, serializing, encoding, creating, or writing sidecar, or unexpected runtime error in that stage) | `SIDECAR_DELIVERY` ERROR and failed sidecar delivery; retain successfully written ontology and established transformation outcome, leave existing sidecar untouched, expose failure programmatically, and attempt requested CLI JSON export |
| Requested diagnostics file cannot be serialized, created, or written (I/O error, export-time/late aliasing, or unexpected export/serialization error) | Follow the separate report-delivery policy without changing transformation outcome or ontology/sidecar delivery eligibility |

Do not replace a failed required provenance record with an incomplete one or silently downgrade to another mode. After sidecar delivery failure, do not switch to embedded/none, modify the ontology graph to compensate, or delete the successfully written ontology solely because its sidecar failed. Report incomplete delivery explicitly, independently of input policy.

A partial sidecar must not be presented as valid. If an older sidecar remains, report that it was not updated for this execution. Requested CLI diagnostics export is attempted after recording the sidecar failure (unaffected by console-only write, encode, or flush failures). Python explicitly exposes failed delivery rather than fully successful delivery.

Required-construction abortion uses CLI `3`, overridden by diagnostics-file failure `4`. Post-ontology sidecar delivery failure uses `5`, with `4` and applicable ontology-file failure `6` taking precedence. Diagnostics-file delivery failure uses `4`. The complete table (`0`–`7`, including residual unexpected runtime fallback `7`), exact scopes, and retained-file rules belong to [Exit codes and delivery failures](cli.md#exit-codes-and-delivery-failures). The [diagnostics reference](../reference/diagnostics.md#outcomes-and-output-eligibility) owns transformation outcomes; delivery failure does not relabel a completed transformation as aborted.
