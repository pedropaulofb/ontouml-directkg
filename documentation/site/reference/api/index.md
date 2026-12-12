# Python API

This reference displays signatures, fields, and docstrings from the public objects exported by the `ontouml_directkg` package.

Start with the [Python library](../../guides/python.md) for verified usage and failure handling. [Configuration options](../controls.md) owns accepted behavior and defaults; [Diagnostics and recovery](../diagnostics.md) owns outcomes and diagnostic policies. Conversion requires a concrete source file. Within `convert()`'s protected transformation boundary—from source reading through `ConversionResult` construction—policy-driven aborts and reportable unexpected internal failures return an `aborted` `ConversionResult`, adding `INTERNAL_TRANSFORMATION_FAILURE` for unexpected internal failures rather than propagating those internal exceptions to callers. Pre-conversion configuration rejection and explicit serialization, artifact delivery, and diagnostics export follow their [separate failure contracts](#exceptions); the specification prescribes no particular Python exception or result classes.

## Conversion

::: ontouml_directkg.convert
    options:
      heading_level: 3
      show_root_heading: true
      show_source: false

## Result and explicit exports

Obtain the result from `convert`. Ontology serialization, file delivery and diagnostics export are explicit operations. Inspect the transformation outcome separately from delivery success; see [Exceptions](#exceptions) and the [Python library](../../guides/python.md#diagnostics-and-aborts) for the implemented failure boundaries.

The caller must choose safe file-delivery and diagnostics-export destinations, including any automatically derived active sidecar, even for later operations or diagnostics export after abortion. Unsafe destinations risk irreversible damage to supplied inputs. See [Preserve your input files](../output.md#preserve-your-input-files).

::: ontouml_directkg.ConversionResult
    options:
      heading_level: 3
      show_root_heading: true
      show_source: false
      show_if_no_docstring: true
      members:
        - ontology
        - outcome
        - diagnostics
        - provenance
        - provenance_mode
        - to_turtle
        - to_provenance_turtle
        - deliver
        - export_diagnostics

## Diagnostics and source locations

::: ontouml_directkg.Diagnostic
    options:
      heading_level: 3
      show_root_heading: true
      show_source: false
      show_if_no_docstring: true
      members:
        - severity
        - code
        - message
        - effect
        - sources
        - generated_iri

::: ontouml_directkg.SourceLocation
    options:
      heading_level: 3
      show_root_heading: true
      show_source: false
      show_if_no_docstring: true
      members:
        - path
        - identifier
        - element_type

## Delivery results

::: ontouml_directkg.DeliveryResult
    options:
      heading_level: 3
      show_root_heading: true
      show_source: false
      show_if_no_docstring: true
      members:
        - conversion
        - ontology_path
        - provenance_path
        - failures
        - successful

::: ontouml_directkg.DeliveryFailure
    options:
      heading_level: 3
      show_root_heading: true
      show_source: false
      show_if_no_docstring: true
      members:
        - kind
        - destination
        - cause
        - old_file_not_updated
        - reason

## Exceptions

The Python API separates four failure boundaries. The transformation contract requires programmatic signaling where indicated. Specific exception and result classes describe this API.

- **Pre-conversion configuration rejection (`convert()`).** Supply a `str` or `os.PathLike[str]` for `source`. Set `metadata_file` to `None` or a text-valued path named `metadata.yaml`. The API rejects invalid controls, `bytes`, bytes-valued path-like objects, and unsupported input representations with `ConfigurationError` (a `ValueError` subclass) before reading the source, under every input policy. Rejection produces no result, ontology, sidecar, or conversion report. File-processing failures on accepted paths follow the [input-handling policies](../diagnostics.md#policies-and-precedence).
- **Transformation aborts (`convert()`):** Once conversion starts through `ConversionResult` construction, policy-driven aborts (including `UNPROCESSABLE_DOCUMENT`, `DUPLICATE_SOURCE_ID`, input- or stereotype-policy rejections, and conversion-time `REQUIRED_PROVENANCE`) and reportable unexpected internal failures (including exceptional escaped-ID collisions) are caught inside `convert()` and returned as `ConversionResult` with `outcome="aborted"`, `ontology=None`, `provenance=None`, and all produced diagnostics (adding `INTERNAL_TRANSFORMATION_FAILURE` for unexpected internal failures). Reportable internal transformation exceptions within this boundary are not propagated out of `convert()`.
- **Direct programmatic serialization (`to_turtle()`, `to_provenance_turtle()`):** Writes no files; raises `ValueError` when no eligible ontology or separate provenance graph is available, and propagates serialization exceptions without mutating `diagnostics`, `outcome`, or `ontology`.
- **Explicit artifact delivery (`deliver()`) and diagnostics export (`export_diagnostics()`):** For valid path destinations, `deliver()` returns `DeliveryResult` rather than raising delivery failures as exceptions: already-`aborted` results write no files and add no diagnostics; post-conversion `sidecar` output-provenance construction failures before writing abort the result (`REQUIRED_PROVENANCE`, `outcome="aborted"`, `ontology=None`, `provenance=None`) with no files written; and post-conversion ontology-file or post-ontology sidecar delivery failures record `ONTOLOGY_DELIVERY` or `SIDECAR_DELIVERY` in `result.diagnostics` and `DeliveryFailure` in `DeliveryResult.failures` while preserving the established transformation outcome. `export_diagnostics()` raises `DiagnosticsExportError` (an `OSError` subclass) on `OSError` write failures and propagates invalid-report `ValueError` or JSON-serialization errors directly, leaving `result`, `diagnostics`, `outcome`, and `ontology` unchanged.

::: ontouml_directkg.ConfigurationError
    options:
      heading_level: 3
      show_root_heading: true
      show_source: false
      members: []

::: ontouml_directkg.DiagnosticsExportError
    options:
      heading_level: 3
      show_root_heading: true
      show_source: false
      members: []
