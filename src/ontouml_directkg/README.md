# Python implementation

This directory contains the Python implementation of OntoUML DirectKG. This README provides contributors and maintainers with an overview of the implementation's organization, entry points, and module responsibilities.

The descriptions below are informative rather than normative. Transformation requirements are defined in the [Transformation Specification](../../documentation/specification/transformation-specification.md).

## Entry points

The implementation provides two public entry points:

- **Python API:** the public conversion interface exposed through [`__init__.py`](__init__.py), including `convert()` and `ConversionResult`.
- **Command-line interface (CLI):** the command-line interface implemented in [`cli.py`](cli.py), with module execution supported through [`__main__.py`](__main__.py).

Both interfaces use the conversion orchestration implemented in [`conversion.py`](conversion.py).

## Conversion overview

The conversion process coordinates source ingestion, identity allocation, transformation rule application, ontology construction, diagnostics, metadata, and execution provenance.

The resulting `ConversionResult` provides access to diagnostics, the transformation outcome, and the ontology and separate provenance graphs when available. Artifact delivery is an explicit operation, separate from the transformation itself.

## Module organization

| Module | Responsibility |
|---|---|
| [`__init__.py`](__init__.py) | Public Python interface and exported package objects. |
| [`__main__.py`](__main__.py) | Package execution through `python -m ontouml_directkg`. |
| [`cli.py`](cli.py) | Command-line argument processing and execution. |
| [`conversion.py`](conversion.py) | Conversion orchestration and result construction. |
| [`source.py`](source.py) | Source input processing, element representation, and declaration lookup. |
| [`identity.py`](identity.py) | IRI validation, lexical naming, and source identifier handling. |
| [`annotations.py`](annotations.py) | Source-authored textual annotations and language handling. |
| [`classifiers.py`](classifiers.py) | Class identity allocation, declarations, annotations, and stereotype disjointness. |
| [`generalizations.py`](generalizations.py) | Class and relation generalizations and generalization sets. |
| [`enumerations.py`](enumerations.py) | Enumeration collection and transformation. |
| [`datatypes.py`](datatypes.py) | Primitive datatype recognition and registry lookup. |
| [`properties.py`](properties.py) | Classifier-owned attributes and explicit property-inclusion references. |
| [`multiplicity.py`](multiplicity.py) | Multiplicity processing and corresponding ontology restrictions. |
| [`relations.py`](relations.py) | Relation identification and transformation. |
| [`inverses.py`](inverses.py) | Generated inverse properties and their identity handling. |
| [`relation_axioms.py`](relation_axioms.py) | Additional relation-specific axioms and applicable constraints. |
| [`chains.py`](chains.py) | Material grounding chains and their associated constraint handling. |
| [`dkgm.py`](dkgm.py) | DKGM vocabulary integration and delivery modes. |
| [`metadata.py`](metadata.py) | External metadata processing and ontology metadata representation. |
| [`provenance.py`](provenance.py) | Execution provenance, checksums, and configuration representation. |
| [`diagnostics.py`](diagnostics.py) | Diagnostic collection, representation, outcomes, and report export. |
| [`delivery.py`](delivery.py) | Explicit artifact delivery and delivery failure handling. |

This organization describes the current implementation. Listing a module here does not establish it as part of the public Python API.

## Related documentation

- [Project overview](../../README.md)
- [Transformation Specification](../../documentation/specification/transformation-specification.md)
- [Python usage guide](../../documentation/site/guides/python.md)
- [Python API reference](../../documentation/site/reference/api/index.md)
- [Contribution guidelines](../../CONTRIBUTING.md)
- [Test suite](../../tests/README.md)
- [DKGM vocabulary](../../vocabulary/README.md)
