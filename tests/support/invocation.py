"""Replaceable binding to REAL DirectKG interfaces.

The dataclasses below are a test-side observation format, not a proposed public
API. The binding covers actual file conversion, public result reads, diagnostic
codes, CLI reports and the explicitly implemented fault boundaries. Other
capabilities remain explicitly unbound.
Never populate observations from expected fixtures or implement mappings here.
"""

from ast import literal_eval
from calendar import monthrange
from dataclasses import dataclass, field, replace
from collections import Counter
from contextlib import ExitStack, contextmanager, nullcontext
import errno
import json
import inspect
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from typing import Any, Mapping, Protocol
from unittest.mock import patch

from rdflib import Graph, Literal, URIRef
from rdflib.term import Node


class ImplementationUnavailable(RuntimeError):
    """There is no verified production invocation to execute."""


@dataclass
class SourceInputAttempt:
    """Actual public-call result or native rejection; no rejection type is prescribed."""

    observation: "Observation | None" = None
    rejection: Exception | None = None


@dataclass
class SourceInputSurface:
    """Observed fileless/checksum extensions and the inspected interface evidence."""

    extensions: tuple[Any, ...]
    raw: Any


@dataclass(frozen=True)
class Diagnostic:
    """One observed event, retaining multiplicity and its original payload.

    ``kind`` and ``facts`` normalize the MEANING of actually produced fields or
    messages; they are not required production codes or JSON keys. A real
    binding must document each mapping and retain ``raw`` for reviewer audit.
    It must never infer an event, source locator or fact from the test request.

    ``source_ids`` retains IDs actually reported by the diagnostic. In contrast,
    ``identified_sources`` uses canonical source IDs to represent declarations
    unambiguously identified by any actually reported locator (for example a
    name, source path, native element reference, or ID). Resolve such locators
    against the actual source only when unambiguous; never fill this field from
    the expected affected element or the condition being tested.
    """

    severity: str
    kind: str
    message: str
    source_ids: tuple[str, ...] = ()
    source_types: tuple[str, ...] = ()
    generated_iris: tuple[str, ...] = ()
    facts: frozenset[str] = frozenset()
    raw: Any = None
    identified_sources: tuple[str, ...] = ()
    # The actual native/report identifier, distinct from normalized meaning.
    # None on console records whose inspected presentation displays no code.
    code: str | None = None


@dataclass
class CommentMeaning:
    """Meaning actually expressed by one produced RDF comment.

    Generated flag-comment wording is not standardized. A real binding may
    normalize its observed wording into field/value pairs, retaining the exact
    subject and literal as evidence. Never derive these meanings from input
    declarations or expected fixtures. Several meanings may share one comment.
    ``field`` uses the source field name, or ``stereotype`` for ``abstract``
    and the RD-18 property stereotypes ``begin`` / ``end``.
    This is a test-side reading of RDF, not a production metadata interface.
    """

    subject: URIRef
    literal: Literal
    field: str
    value: bool | str
    # Context actually expressed by the comment: attribute, relation,
    # source_end, target_end, or class. Resolve observed role wording, not the
    # source flag under test. Needed to distinguish end occurrences sharing a
    # primary-property target; older tests need not demand a context.
    context: str | None = None
    # RD-18: English meaning actually observed in the comment wording, not
    # inferred from an option, expected source stereotype or language tag alone.
    english: bool | None = None


@dataclass
class Observation:
    """Snapshot of actual public results, including policy-driven aborts.

    A binding must not hide a publicly delivered partial graph on abort,
    fabricate an outcome by counting severities, or discard diagnostic events.
    ``configuration_error`` carries the actual programmatic rejection signal;
    its production representation and exception class are deliberately open.
    """

    ontology: Graph | None
    outcome: str | None
    diagnostics: tuple[Diagnostic, ...]
    configuration_error: Any = None
    native: Any = field(default=None, repr=False)
    # Optional real-call input-processing trace, independent of returned status.
    conversion_started: bool | None = None
    execution_trace: Any = None
    comments: tuple[CommentMeaning, ...] = ()
    # Actual RDF statements expressing restrictedTo/nature information, read
    # from the produced graph regardless of predicate or comment wording. This
    # is a test-side semantic reading, not a production field. The binding must
    # report every such statement (including erroneous output), never derive
    # this evidence or an empty result from source inputs/expected omissions.
    restricted_to_output: tuple[tuple[Node, Node, Node], ...] = ()
    # Actual source-project description annotations, including erroneous empty
    # or fabricated replacement text. Read from output/interface evidence;
    # independent generated metadata is excluded. Never assume absence from
    # missing source text. Positive description tests require actual evidence.
    # This is a test-side reading, not a proposed production attribute.
    project_description_output: tuple[tuple[Node, Node, Node], ...] = ()
    # Actual prohibited logical/sequence output induced solely by the source
    # characteristics in GEN-05/CLS-01/PROP-04/05: extra logical axioms, dependence,
    # direction changes, value-order lists/sequences, or properties created
    # solely to represent a flag. Exclude independently required mappings and
    # permitted independent metadata. Read actual output/interface evidence;
    # never infer an empty result from the request or expected behavior.
    flag_semantic_output: tuple[tuple[Node, Node, Node], ...] = ()
    # Actual statements/auxiliary resources serving solely as RDF origin
    # markers for primary fallback labels. Exclude independent provenance and
    # metadata. Read output meaning; never infer absence from requested modes.
    relation_label_origin_output: tuple[tuple[Node, Node, Node], ...] = ()
    # Actual multi-member relation-set completeness/validation substitutes.
    # Exclude independently required hierarchy, disjointness and annotations.
    # This is output evidence, not an expected-input classification.
    relation_completeness_output: tuple[tuple[Node, Node, Node], ...] = ()
    # Actual element-level report entries about intentional inverse omissions,
    # including non-diagnostic native entries. Retain raw report evidence;
    # independently required structural/mapping diagnostics are not omissions.
    inverse_omission_reports: tuple[Any, ...] = ()
    # The actually imported core mereology URI, identified from the real
    # interface/publication evidence. Never fill from an expected constant or
    # assume that an arbitrary import is the required vocabulary.
    mereology_import: URIRef | None = None
    # Actual separately exposed provenance graph, when supplied by the public
    # Python result. Embedded statements remain in ontology. No reconstruction.
    provenance: Graph | None = None
    # Effective mode read from the live delivery result independently of YAML.
    provenance_mode: str | None = None
    # Actual output representing intentionally unrepresented relation-valued
    # connectors, including anonymous representations and grounding annotations.
    # Exclude independent endpoint mappings and reliable descriptive metadata
    # that does not represent the omitted connector.
    unrepresented_connector_output: tuple[Any, ...] | None = None
    # Actual additional semantics induced solely by a comparative-quality
    # derivation: comparison rules, chains/equivalence, counts or characteristics.
    comparative_semantic_output: tuple[Any, ...] | None = None
    # Actual leaks of discarded instantiation values in RDF/provenance/native
    # diagnostics. Includes booleans/characteristics whose meaning cannot be
    # identified by string searching; excludes category names and diagnostic
    # source-ID locators. Read actual evidence, never expected absence.
    discarded_instantiation_output: tuple[Any, ...] | None = None
    # Actual provenance resources grouped by observed role:
    # source, configuration, metadata, output, activity, software (DirectKG itself).
    # Metadata means input CLAIMED AS USED, including erroneous use claims.
    # A merely requested/failed-read entity without such a claim is not use.
    # Do not misclassify other software agents as DirectKG itself.
    # Never classify an input as used merely because it was requested.
    provenance_roles: Mapping[str, tuple[Node, ...]] | None = None
    # Normalize ONLY settings actually represented in the prov:value YAML.
    # Keys are semantic test terms, not proposed production configuration keys.
    configuration_controls: Mapping[str, Any] | None = None
    configuration_format: str | None = None  # actual prov configuration format: yaml
    configuration_literal: Literal | None = None  # actual designated prov:value, not synthesized YAML
    software_version: str | None = None  # read the actual softwareVersion meaning, not package defaults
    directkg_metadata_predicates: tuple[URIRef, ...] | None = None
    # Actual annotations attributable to external selected fields, including
    # erroneous fallback output. Independent generated metadata is excluded.
    external_metadata_output: tuple[tuple[Node, Node, Node], ...] | None = None
    # Actual evidence of provenance/output-artifact information, including
    # erroneous statements in ontology and configuration. Independent reliable
    # descriptive metadata is excluded; never presume these readers empty.
    transformation_provenance_output: tuple[Any, ...] | None = None
    output_artifact_output: tuple[Any, ...] | None = None
    embedded_output_configuration: tuple[Any, ...] | None = None
    # Actual filename/format evidence, each retained as RDF triples. These terms
    # have no prescribed predicate spelling beyond the normative vocabulary.
    output_filename: str | None = None
    output_format: str | None = None  # normalized actual format: turtle
    output_artifact_evidence: tuple[tuple[Node, Node, Node], ...] | None = None
    delivery_failures: tuple["DeliveryFailure", ...] = ()
    operations: tuple["Operation", ...] | None = None
    # Actual advertised valid deliveries and actual diagnostics-report writes,
    # identified from public results/console and instrumented I/O respectively.
    # Do not classify every JSON file as a report or infer validity from existence.
    valid_artifacts: tuple[Path, ...] | None = None
    diagnostics_exports: tuple[Path, ...] | None = None
    sidecar_writes: tuple[Path, ...] | None = None  # actual sidecars, regardless of filename spelling
    # Actual graph snapshot after successful ontology serialization/provenance
    # construction and immediately before file I/O. Obtain from the real I/O
    # interception, not from fixtures or an earlier conversion-only snapshot.
    # This permits independent metadata generated during normal output work.
    pre_delivery_ontology: Graph | None = None


@dataclass(frozen=True)
class Fault:
    """Test-only instruction to fail a REAL boundary, never a public option.

    kind: metadata, provenance, optional_enrichment, ontology, sidecar, diagnostics, transformation,
    stdout, stderr, runtime, network.
    operation: read, construct, output_construct, serialize, encode, create, write, flush,
    write_unexpected, flush_unexpected, unexpected, pre_conversion, parser_setup, post_delivery,
    enrich, emit_relations, emit_metadata, result_construction, allocate_resources, allocate_inverses,
    allocate_name_fallbacks, unavailable. Bind to an observed implementation operation or standard I/O,
    including child-process I/O for CLI cases. Do not implement a replacement transformation,
    pre-return expected outcomes, or add production fault hooks to satisfy this protocol.
    """

    kind: str
    operation: str
    path: Path | None = None


@dataclass(frozen=True)
class Operation:
    """Actual intercepted operation and raw trace/error evidence."""

    kind: str
    operation: str
    path: Path | None = None
    failed: bool = False
    raw: Any = None


@dataclass(frozen=True)
class DeliveryFailure:
    kind: str
    destination: Path | None
    reason: str
    raw: Any
    old_file_not_updated: bool | None = None


@dataclass
class ReportObservation:
    raw: Any
    diagnostics: tuple[Diagnostic, ...]
    outcomes: tuple[str, ...]
    # Actual shared report-schema evidence: published/native schema or inspected
    # common report-format definition, validated against these raw file bytes.
    # Never invent a schema identifier, infer equality from normalized events,
    # or require identical optional member presence in two JSON instances.
    schema: Any = None


@dataclass(frozen=True)
class ReportContent:
    """Actual outcome and native events, independent of JSON serialization.

    Each test-side record is (severity, code, message, effect, source triples,
    generated IRI); a source triple is (path, identifier, element type). These
    tuple representations are not a required Python production interface.
    """

    outcome: str
    events: tuple[tuple[Any, ...], ...]
    raw: Any


@dataclass
class SerializationObservation:
    data: bytes | None
    failure: Any = None


@dataclass
class DeliveryObservation:
    observation: Observation
    failure: Any = None


@dataclass
class CLIObservation:
    command: tuple[str, ...]
    returncode: int
    stdout: bytes
    stderr: bytes
    observation: Observation | None  # no conversion result for an actual invalid invocation
    console: tuple[Diagnostic, ...]
    # Observed conversion entry, from real instrumentation when needed; never
    # derive this solely from the expected exit code or configuration error.
    conversion_started: bool | None = None
    # Raw child-process instrumentation: actual input-processing entry and
    # native parser.error calls. This is not a production API or report.
    execution_trace: Any = None


@dataclass(frozen=True)
class Control:
    parameter: str
    choices: tuple[Any, ...] | None
    default: Any
    raw: Any  # actual help/signature/public-interface evidence
    arity: int | None = None


@dataclass
class ControlSurface:
    cli: Mapping[str, Control]
    python: Mapping[str, Control]  # indexed by semantic test-control name
    prohibited_features: Mapping[str, bool]  # actual observed feature presence
    software_version: str | None = None
    raw: Any = None
    # Conditional stream assertions must not invent entry-point support.
    stdout_supported: bool | None = None


def diagnostic_signatures(events):
    """Compare event meaning/multiplicity without imposing order or raw schema.

    The binding's semantic categories/facts must cover the actual event's
    meaning. Human wording and native object identity are not standardized.
    """
    return Counter((event.severity, event.kind, tuple(sorted(event.source_ids)),
                    tuple(sorted(event.source_types, key=lambda item: (type(item).__name__, repr(item)))),
                    tuple(sorted(event.generated_iris)),
                    tuple(sorted(event.facts)), tuple(sorted(event.identified_sources))) for event in events)


class Invocation(Protocol):
    def has_relation_cardinality_control(self, feature: str) -> bool:
        """Inspect actual public Python controls for the semantic feature
        omit_without_named_inverse or qualified. These test-side terms impose
        no production method/parameter spelling. CLI inspection is Wave 6.
        """
        ...

    def has_local_value_restriction_control(self) -> bool:
        """Inspect actual public Python controls for an optional allValuesFrom
        feature. No production parameter spelling is prescribed. Do not answer
        from the specification or tests; bind to the real interface evidence.
        The CLI surface is covered separately in its approved later wave.
        """
        ...

    def convert(
        self, source: Path, *, options: Mapping[str, Any], workdir: Path, faults: tuple[Fault, ...] = (),
        native_diagnostics_only: bool = False,
    ) -> Observation:
        """Execute the public library; options are TEST-side semantic controls.

        Omitted controls must stay omitted so tests can examine real defaults.
        Do not auto-export diagnostics or repair the source. Use workdir for
        temporary execution artifacts; never write in fixture directories.
        Native-only observation explicitly uses report_content rather than
        interpreting diagnostics through the shared semantic classification.
        """
        ...

    def attempt_source_input(self, source: Any, *, options: Mapping[str, Any], workdir: Path) -> SourceInputAttempt:
        """Submit the original object to the real public source argument.

        Retain native rejection or actual conversion result. Do not serialize,
        coerce, save, or pre-reject the object in this boundary.
        """
        ...

    def inspect_source_input_surface(self) -> SourceInputSurface:
        """Audit actual public entries/controls for fileless or checksum extensions."""
        ...

    def read_source_artifacts(self, graph: Graph) -> tuple[Node, ...]:
        """Identify source roles from actual provenance, retaining its RDF evidence."""
        ...

    def cli(self, source: Path | None, *, options: Mapping[str, Any], workdir: Path,
            output_path: Path | None = None, diagnostics_path: Path | None = None,
            extra_args: tuple[str, ...] = (), faults: tuple[Fault, ...] = ()) -> CLIObservation:
        """Run the REAL CLI subprocess; retain argv, both streams and native status.

        Omitted options stay omitted. Test semantic options map to inspected
        public flags; extra_args are literal CLI arguments. Never derive an
        outcome from severity/exit status, or rerun Python to fabricate CLI data.
        """
        ...

    def serialize(self, observation: Observation, *, target: str, faults: tuple[Fault, ...] = ()) -> SerializationObservation:
        """Explicit actual public ontology/provenance serialization to bytes."""
        ...

    def deliver(self, observation: Observation, *, output_path: Path, faults: tuple[Fault, ...] = ()) -> DeliveryObservation:
        """Actual public explicit file-delivery operation, including its failures.

        Do not implement delivery eligibility, failure precedence or sidecar
        sequencing in this test binding. Those are production assertions.
        """
        ...

    def export_diagnostics(self, observation: Observation, path: Path, *, faults: tuple[Fault, ...] = ()) -> DeliveryObservation:
        """Separate real Python export; normalize an actual return or exception."""
        ...

    def read_report(self, path: Path) -> ReportObservation:
        """Read the actual JSON using its real shared format; retain all events."""
        ...

    def report_content(self, observation: Observation) -> ReportContent:
        """Read actual public Python result fields without calling its writer."""
        ...

    def cli_report_content(self, process: CLIObservation) -> tuple[ReportContent, ReportContent]:
        """Read native conversion-return and post-delivery snapshots, independent of JSON."""
        ...

    def cli_console_records(
        self, process: CLIObservation, visible_events: tuple[tuple[Any, ...], ...]
    ) -> tuple[Counter[bytes], Counter[bytes]]:
        """Compare captured records with the CLI rendering of selected diagnostic fields."""
        ...

    def diagnostic_mirror_records(
        self, process: CLIObservation, report: ReportObservation
    ) -> tuple[Counter[bytes], Counter[bytes]]:
        """Read independent unfiltered console and JSON events as comparable records.

        Console rendering is binding knowledge, not required diagnostic wording.
        Preserve event content and multiplicity without requiring event order.
        """
        ...

    def inspect_controls(self) -> ControlSurface:
        """Inspect actual public help/signatures, defaults and feature availability."""
        ...

    def read_diagnostics(self, observation: Observation) -> tuple[Diagnostic, ...]:
        """Read actual public diagnostic access again, rather than this snapshot."""
        ...

    def read_outcome(self, observation: Observation) -> str:
        """Read the actual public conversion outcome again."""
        ...

    def read_ontology(self, observation: Observation) -> Graph | None:
        """Read the actual delivered graph again; do not reconstruct one."""
        ...

    def read_provenance(self, observation: Observation) -> Graph | None:
        """Read the current separate provenance graph from the public result."""
        ...

    def read_property_stereotype_comments(
            self, observation: Observation, *, source_descriptions: tuple[tuple[Node, Literal], ...] = (),
    ) -> tuple[CommentMeaning, ...]:
        """Read actual begin/end declaration meanings and their raw RDF literals.

        Association-end contexts must come from the actual comment, not the
        requested occurrence. Multiple meanings may share one combined literal.
        ``english`` records actual wording; no exact prose or mandatory @en
        spelling is prescribed. Unknown wording must remain unavailable.
        ``source_descriptions`` identifies exact source-authored subject/literal
        pairs whose RDF presence is asserted separately by the caller. They do
        not establish a generated stereotype occurrence.
        This test-side reader is not a production Python API.
        """
        ...

    def read_relation_limitation_source_ids(self, observation: Observation, source: Path) -> frozenset[str]:
        """Read the affected relation IDs identified by actual limitation warnings.

        Consolidated events may identify several relations. Uninterpreted
        reported locators remain unbound; no event is inferred from input.
        This reader is not a production API or prescribed locator format.
        """
        ...

    def read_relation_stereotype_annotations(self, observation: Observation, source: Path) -> tuple[tuple[Node, Node, Node], ...]:
        """Audit actual relation-declaration output; unknown forms are unbound.

        Source text and independently required annotations are retained.
        This is a replaceable test-side reader, not a production API.
        """
        ...

    def read_historical_dependence_annotations(self, observation: Observation, source: Path) -> tuple[tuple[Node, Node, Node], ...]:
        """Read additional stereotype-declaration annotations in actual RDF.

        Source-authored text and independent flag comments are not stereotype
        preservation. Retain raw triples for any interpreted output; unknown
        annotations require a verified interpretation, never assumed absence.
        This scoped test-side reader is not a production Python interface.
        """
        ...

    def read_relation_aggregation_comments(self, observation: Observation, source: Path) -> tuple[CommentMeaning, ...]:
        """Read aggregation value and end context from actual emitted comments.

        Retain each RDF subject/literal. Unknown native annotation forms must
        remain unavailable rather than establish absence. Test-side API only.
        """
        ...


class _UnboundInvocation:
    def has_relation_cardinality_control(self, feature):
        self._unavailable()

    def has_local_value_restriction_control(self):
        self._unavailable()

    def _unavailable(self) -> None:
        raise ImplementationUnavailable(
            "This adapter operation is not yet bound to the real DirectKG interface. "
            "RD-02 binds basic file conversion, result reads and fresh-file CLI reports; "
            "do not substitute a transformer, skip, or xfail other operations."
        )

    def convert(self, source, *, options, workdir, faults=(), native_diagnostics_only=False):
        self._unavailable()

    def attempt_source_input(self, source, *, options, workdir):
        self._unavailable()

    def inspect_source_input_surface(self):
        self._unavailable()

    def read_source_artifacts(self, graph):
        self._unavailable()

    def cli(self, source, *, options, workdir, output_path=None, diagnostics_path=None, extra_args=(), faults=()):
        self._unavailable()

    def serialize(self, observation, *, target, faults=()):
        self._unavailable()

    def deliver(self, observation, *, output_path, faults=()):
        self._unavailable()

    def export_diagnostics(self, observation, path, *, faults=()):
        self._unavailable()

    def read_report(self, path):
        self._unavailable()

    def report_content(self, observation):
        self._unavailable()

    def cli_report_content(self, process):
        self._unavailable()

    def cli_console_records(self, process, visible_events):
        self._unavailable()

    def diagnostic_mirror_records(self, process, report):
        self._unavailable()

    def inspect_controls(self):
        self._unavailable()

    def read_diagnostics(self, observation):
        self._unavailable()

    def read_outcome(self, observation):
        self._unavailable()

    def read_ontology(self, observation):
        self._unavailable()

    def read_provenance(self, observation):
        self._unavailable()

    def read_property_stereotype_comments(self, observation, *, source_descriptions=()):
        self._unavailable()

    def read_relation_limitation_source_ids(self, observation, source):
        self._unavailable()

    def read_relation_stereotype_annotations(self, observation, source):
        self._unavailable()

    def read_historical_dependence_annotations(self, observation, source):
        self._unavailable()

    def read_relation_aggregation_comments(self, observation, source):
        self._unavailable()


class _BoundFieldsOnly:
    """Partial bindings must not turn unread evidence into empty/false results."""

    def __getattribute__(self, name):
        if name in type(self).__dataclass_fields__ and name not in type(self)._available_fields:
            raise ImplementationUnavailable(f"Observation reader {name!r} is not bound in RD-02")
        return object.__getattribute__(self, name)

    def __repr__(self):
        return f"{type(self).__name__}(available={sorted(type(self)._available_fields)!r})"


class _BasicObservation(_BoundFieldsOnly, Observation):
    _available_fields = frozenset({"ontology", "outcome", "diagnostics", "configuration_error", "native"})


class _PythonObservation(_BasicObservation):
    _available_fields = _BasicObservation._available_fields | {"provenance"}


class _InputObservedPython(_PythonObservation):
    _available_fields = _PythonObservation._available_fields | {
        "conversion_started", "execution_trace", "diagnostics_exports"}


_PROVENANCE_FIELDS = frozenset({
    "provenance_roles", "configuration_controls", "configuration_format",
    "configuration_literal", "software_version",
    "transformation_provenance_output", "directkg_metadata_predicates",
    "output_artifact_output", "output_artifact_evidence",
    "output_filename", "output_format", "embedded_output_configuration",
})


class _MetadataPythonObservation(_PythonObservation):
    _available_fields = _PythonObservation._available_fields | {"external_metadata_output"}


class _InputObservedMetadataPython(_InputObservedPython):
    _available_fields = _InputObservedPython._available_fields | {"external_metadata_output"}


class _ProvenanceResultObservation(_InputObservedMetadataPython):
    _available_fields = _InputObservedMetadataPython._available_fields | _PROVENANCE_FIELDS | {"sidecar_writes"}


class _NativeInputObservedMetadataPython(_InputObservedMetadataPython):
    # Native records are available via report_content; do not imply that the
    # normalized diagnostic snapshot is empty when classification was omitted.
    _available_fields = _InputObservedMetadataPython._available_fields - {"diagnostics"}


class _ProvenanceObservedPython(_InputObservedMetadataPython):
    _available_fields = _InputObservedMetadataPython._available_fields | {"operations", "sidecar_writes"}


class _ProvenanceResultObservedPython(_ProvenanceObservedPython):
    _available_fields = _ProvenanceObservedPython._available_fields | _PROVENANCE_FIELDS


class _MetadataCLIObservation(_BasicObservation):
    _available_fields = _BasicObservation._available_fields | {"external_metadata_output"}


class _ProvenanceMetadataCLIObservation(_MetadataCLIObservation):
    _available_fields = _MetadataCLIObservation._available_fields | _PROVENANCE_FIELDS


class _InspectedControlSurface(_BoundFieldsOnly, ControlSurface):
    _available_fields = frozenset({"cli", "python", "prohibited_features", "software_version", "raw", "stdout_supported"})


class _NoReportCLIObservation(_BasicObservation):
    _available_fields = _BasicObservation._available_fields | {"diagnostics_exports"}


class _ProvenanceNoReportCLIObservation(_NoReportCLIObservation):
    _available_fields = _NoReportCLIObservation._available_fields | {"external_metadata_output"} | _PROVENANCE_FIELDS


class _LateProvenanceFaultCLIObservation(_BoundFieldsOnly, Observation):
    _available_fields = frozenset({"outcome", "diagnostics", "configuration_error", "native", "diagnostics_exports"})


class _SerializationFaultCLIObservation(_BoundFieldsOnly, Observation):
    _available_fields = frozenset({"outcome", "native"})


class _PythonDeliveryObservation(_InputObservedMetadataPython):
    _available_fields = _InputObservedMetadataPython._available_fields | _PROVENANCE_FIELDS | {
        "delivery_failures", "operations", "valid_artifacts", "pre_delivery_ontology", "provenance_mode",
    }


class _ReportProcess(_BoundFieldsOnly, CLIObservation):
    _available_fields = frozenset({"command", "returncode", "stdout", "stderr", "observation", "console",
                                   "conversion_started", "execution_trace"})


class _ConsoleDiagnostic(_BoundFieldsOnly, Diagnostic):
    _available_fields = frozenset({"severity", "message", "raw", "code"})


def _observed_console(stdout, stderr):
    """Read severity from actual console records on either captured stream.

    Renderer spellings belong here, not in behavioral assertions. Retain each
    raw byte record and its stream; do not obtain events from JSON or exit codes.
    Source/category/fact interpretation remains explicitly unbound.
    """
    header = re.compile(rb"^[ \t]*(?:\[(INFO|WARNING|ERROR)\]|(INFO|WARNING|ERROR):)[ \t]*",
                        re.MULTILINE | re.IGNORECASE)
    events = []
    for stream, data in (("stdout", stdout), ("stderr", stderr)):
        matches = list(header.finditer(data))
        for index, match in enumerate(matches):
            end = matches[index + 1].start() if index + 1 < len(matches) else len(data)
            raw = data[match.start():end]
            # The inspected bracket-header renderer displays CODE: immediately
            # after severity. A bare severity header does not establish a code.
            displayed = re.match(rb"([^:\s]*):", data[match.end():end]) if match.group(1) else None
            events.append(_ConsoleDiagnostic(
                (match.group(1) or match.group(2)).decode("ascii").upper(),
                "console", raw.decode("utf-8", errors="replace"),
                raw={"stream": stream, "data": raw},
                code=displayed.group(1).decode("utf-8", errors="replace") if displayed else None,
            ))
    return tuple(events)


class _MetadataCapture:
    """Observe actual RDF additions inside the inspected external-metadata writer.

    The current writer emits the selected external values only. Observing its
    real Graph.add calls distinguishes those contributions from independently
    generated metadata, including duplicate additions of an existing triple.
    This class is also copied into the temporary CLI observer, never production.
    """

    def __init__(self):
        from ontouml_directkg.conversion import emit_metadata
        from rdflib import Graph
        self.writer_code = emit_metadata.__code__
        self.add_code = Graph.add.__code__
        self.frames = {}
        self.entries = self.returns = 0
        self.triples = []

    def observe(self, frame, event, argument):
        if frame.f_code is self.writer_code:
            if event == "call":
                self.entries += 1
                self.frames[frame] = frame.f_locals["graph"]
            elif event == "return":
                self.returns += 1
                self.frames.pop(frame, None)
        elif event == "call" and frame.f_code is self.add_code:
            if any(frame.f_locals["self"] is graph for graph in self.frames.values()):
                self.triples.append(tuple(frame.f_locals["triple"]))


@contextmanager
def _observe_metadata_output():
    capture = _MetadataCapture()
    previous = sys.getprofile()

    def observe(frame, event, argument):
        capture.observe(frame, event, argument)
        if previous is not None:
            previous(frame, event, argument)

    sys.setprofile(observe)
    try:
        yield capture
    finally:
        active = sys.getprofile() is observe
        sys.setprofile(previous)
        if not active or capture.frames or capture.entries != capture.returns:
            raise ImplementationUnavailable("Incomplete native metadata-emission evidence")


def _captured_metadata(capture, ontology):
    if ontology is None:
        return ()  # actual public result has no eligible ontology
    if not capture.entries or capture.entries != capture.returns:
        raise ImplementationUnavailable("Interpret the current external-metadata emission boundary")
    return tuple(capture.triples)


class _OntologySerializationProbe:
    """Fault only the main ontology's native Turtle or encoding operation."""

    def __init__(self, operation):
        from ontouml_directkg.conversion import ConversionResult

        self.operation = operation
        self.to_turtle = ConversionResult.to_turtle
        self.before = None
        self.calls = []

    def capture(self, result):
        from rdflib import Graph

        if result.ontology is not None:
            self.before = Graph() + result.ontology

    def serialize(self, result):
        from unittest.mock import patch

        if self.operation == "serialize":
            def fail(*args, **kwargs):
                error = ValueError("Cyclic RDF list")
                self.calls.append(error)
                raise error

            with patch.object(result.ontology, "serialize", fail):
                return self.to_turtle(result)

        class UnencodableTurtle(str):
            def encode(text, *args, **kwargs):
                try:
                    return super().encode(*args, **kwargs)
                except UnicodeEncodeError as error:
                    self.calls.append(error)
                    raise

        return UnencodableTurtle(self.to_turtle(result) + "\ud800")

    def snapshot(self, result):
        from rdflib.compare import isomorphic

        return {
            "faults": [{"operation": self.operation, "error_type": type(error).__name__,
                        "reason": str(error)} for error in self.calls],
            "graph_preserved": (self.before is not None and result.ontology is not None
                                and isomorphic(self.before, result.ontology)),
            "provenance_mode": result.provenance_mode,
        }


def _native_diagnostic_fields(events):
    return [(event.severity, event.code, event.message, event.effect,
             tuple((source.path, source.identifier, source.element_type) for source in event.sources),
             event.generated_iri) for event in events]


@contextmanager
def relabel_native_diagnostic_for_harness(record, replacement_code):
    """Harness sensitivity only: change one emitted record's code at collection.

    The real conversion still produces its own outcome, message, effect and
    source locators. Match the complete previously observed record, not a
    particular provisional identifier, and restore the collector afterward.
    """
    with replace_native_diagnostic_for_harness(record, (record[0], replacement_code, *record[2:])):
        yield


@contextmanager
def replace_native_diagnostic_for_harness(record, replacement):
    """Replace one complete observed record at collection during a real conversion."""
    from ontouml_directkg.diagnostics import DiagnosticCollector, SourceLocation

    severity, code, message, effect, sources, generated_iri = replacement

    original_add = DiagnosticCollector.add

    def add(collector, *args, **kwargs):
        original_add(collector, *args, **kwargs)
        event = collector.events[-1]
        if _native_diagnostic_fields((event,))[0] == record:
            collector.events[-1] = replace(
                event, severity=severity, code=code, message=message, effect=effect,
                sources=tuple(SourceLocation(*source) for source in sources),
                generated_iri=generated_iri,
            )

    with patch.object(DiagnosticCollector, "add", add):
        yield


def diagnostic_record_counts(events):
    """Count native and traced diagnostic records without imposing source order."""
    return Counter((severity, code, message, effect, tuple(sorted(map(tuple, sources), key=repr)), iri)
                   for severity, code, message, effect, sources, iri in events)


def generalization_identifier_error(record, path, *, identity, document, input_policy):
    """Read the actual missing/invalid-ID claim for one malformed generalization.

    The selected declarations have either no ID or a non-string ID, so no
    string identifier is available. The location must identify that declaration
    unambiguously, with its available type and without a conflicting identifier.
    No provisional diagnostic code establishes the condition.
    """
    severity, code, message, effect, sources, _ = record
    # These fixtures declare the affected generalization directly in the root
    # package. Resolve extra context against the actual mutated input, not a
    # fixed number of locators or the diagnostic's own asserted identities.
    contents = document["model"]["contents"]
    declarations = {f"$.model.contents[{i}]": item for i, item in enumerate(contents)}
    focus = declarations[path]

    def locator(position, item):
        identifier = item.get("id")
        return (position, identifier if isinstance(identifier, str) else None, item["type"])

    affected = locator(path, focus)
    relevant = {affected, locator("$", document), locator("$.model", document["model"])}
    # The explicit general/specific endpoints can also be relevant context;
    # a different independent declaration cannot establish this error.
    for role in ("specific", "general"):
        reference = focus[role]
        relevant.add(locator(f"{path}.{role}", reference))
        relevant.update(locator(position, item) for position, item in declarations.items()
                        if item.get("id") == reference["id"] and item["type"] == reference["type"])
    if (severity != "ERROR" or not isinstance(code, str) or not code or code in {
        "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
        "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY",
    } or affected != (path, None, "Generalization") or affected not in sources
            or any(source not in relevant for source in sources)):
        return False

    def normalize(text):
        return " ".join(text.casefold().replace("`", "").replace("’", "'").split()).removesuffix(".")

    wording = normalize(message)
    target = (r"(?:the |a |an |its )?(?:supplied )?"
              r"(?:(?:source|generalization(?: declaration)?(?:'s)?|declaration(?:'s)?) )?"
              r"(?:identifier|id)(?: field)?")
    declaration = r"(?:the )?generalization(?: declaration)?"
    string_type = r"(?:non[- ]?empty )?(?:json )?string"
    missing_claims = (
        rf"{target} (?:is |was )?(?:missing|absent|not present|not supplied|not provided)(?: (?:from|in) {declaration})?",
        rf"(?:missing|absent) {target}",
        rf"{declaration} (?:has no|lacks|is missing|does not have) {target}",
        rf"no (?:source )?(?:identifier|id)(?: field)? (?:was |is )?(?:supplied|provided) for {declaration}",
    )
    invalid_claims = (
        rf"{target} (?:is |was )?(?:invalid|not valid)",
        rf"invalid (?:supplied )?{target}",
        rf"{declaration} (?:has|contains) (?:an? )?invalid (?:supplied )?{target}",
        rf"{target} (?:is not|was not) (?:a )?{string_type}",
        rf"{target} (?:has|contains) (?:a )?non-string value",
        rf"{target} (?:is|was) (?:an? )?(?:integer|number|numeric value)(?: (?:rather than|instead of|not) (?:a )?{string_type})?",
        rf"{target} (?:has|contains) (?:an? )?(?:integer|numeric) value(?: (?:rather than|instead of) (?:a )?{string_type})?",
    )
    if identity == "missing":
        claims, details = missing_claims, ()
    elif identity == "invalid":
        claims = invalid_claims
        details = (rf"expected (?:a )?{string_type}",
                   rf"{target} (?:must|should) be (?:a )?{string_type}")
    else:
        raise ValueError(f"Unknown identifier condition: {identity}")
    # Read the entire explanation, not a keyword/substring anywhere in it.
    # Every clause must affirm the same condition or explain its type constraint.
    clauses = re.split(r"\s*[:.;]\s*", wording)
    if not (any(re.fullmatch(claim, clause) for claim in claims for clause in clauses)
            and all(any(re.fullmatch(pattern, clause) for pattern in (*claims, *details))
                    for clause in clauses)):
        return False

    # Read the policy effect separately: a valid condition in the message
    # cannot give credit to a contradictory or meaningless effect. Accept
    # affirmative descriptions of the applicable consequence, including
    # paraphrases and additional consistent explanatory clauses.
    activity = r"(?:the )?(?:conversion|transformation|processing|operation)"
    passive = r"(?:(?:is|are|was|were|has been|have been|will be) )?"
    stopped = r"(?:aborted|stopped|terminated|halted|cancelled)"
    artifact = r"(?:(?:ontology|rdf|graph)(?: output)?|output)"
    abort_claims = (
        rf"{activity} {passive}{stopped}",
        rf"{activity} {passive}{stopped} without (?:delivering|producing|returning|writing|generating) (?:an? )?{artifact}",
        rf"{activity} {passive}{stopped} before (?:ontology |rdf |output )?(?:delivery|generation|serialization)",
        rf"(?:abort|aborting|stop|stopping|terminate|terminating|halt|halting) {activity}",
        rf"{activity} (?:cannot|could not|does not|did not) (?:continue|proceed|complete)",
        rf"no {artifact} {passive}(?:delivered|produced|returned|written|generated)",
        rf"(?:the )?{artifact} (?:is|was|will be) not (?:delivered|produced|returned|written|generated)",
    )
    affected_output = (
        r"(?:only )?(?:the |this )?(?:(?:affected|invalid|malformed|unusable) )?"
        r"(?:generalization(?: declaration| hierarchy| contribution| edge)?|declaration|"
        r"hierarchy (?:edge|axiom|contribution|output)|dependent (?:output|mappings|axioms)|"
        r"affected (?:edge|output))"
        r"(?: and (?:its )?(?:dependent output|dependent contributions|output requiring its ownership))?"
    )
    omitted = r"(?:omitted|skipped|excluded|discarded|ignored|not generated|not emitted|not mapped|not transformed)"
    remaining = (r"(?:(?:the )?(?:independent|unaffected|unrelated|remaining|valid|other) "
                 r"(?:valid )?(?:mappings|transformations|rdf|output|contributions|declarations|information|content)"
                 r"|the rest of the (?:model|document|input))")
    recovery_claims = (
        rf"{affected_output} {passive}{omitted}",
        rf"(?:omit|omitted|omitting|skip|skipped|skipping|exclude|excluded|excluding|discard|discarded|discarding) {affected_output}",
        rf"{remaining} {passive}(?:retained|preserved|mapped|generated|delivered|processed|converted)",
        rf"(?:retain|retained|retaining|preserve|preserved|preserving|map|mapped|mapping|process|processed|processing) {remaining}",
        rf"{activity} (?:continues|continued|proceeds|proceeded|completes|completed)(?: with (?:errors|{remaining}))?",
        rf"continue(?:s|d)? (?:with {remaining}|(?:transforming|processing) {remaining})",
    )
    consequences = recovery_claims if input_policy == "best-effort" else abort_claims
    effect_clauses = re.split(
        r"\s*[:.;]\s*|\s+(?:because|due to)\s+|(?:,\s*|\s+(?:and|but|while)\s+)(?=(?:the |this )?"
        r"(?:conversion|transformation|processing|operation|no (?:ontology|rdf|graph|output)|ontology|independent|"
        r"preserving|retaining|omitting|skipping|excluding|"
        r"unaffected|unrelated|remaining|rest|valid|other|affected|invalid|malformed|generalization|identifier|id)\b)",
        normalize(effect),
    )
    return (any(re.fullmatch(pattern, clause) for pattern in consequences for clause in effect_clauses)
            and all(any(re.fullmatch(pattern, clause) for pattern in (*consequences, *claims, *details))
                    for clause in effect_clauses))


def _fail_relation_emission(trace):
    """Raise at the actual stage, after collecting the native graph and diagnostic evidence."""
    import inspect
    from unittest.mock import patch
    from ontouml_directkg import conversion

    emit = conversion.emit_relations
    signature = inspect.signature(emit)

    def fail(*args, **kwargs):
        arguments = signature.bind(*args, **kwargs).arguments
        emit(*args, **kwargs)
        error = RuntimeError("RD04-TRANSFORM-417")
        trace["transformation_failure"] = {
            "graph_size": len(arguments["graph"]),
            "earlier_events": _native_diagnostic_fields(arguments["diagnostics"].events),
            "cause": str(error),
        }
        raise error

    return patch.object(conversion, "emit_relations", fail)


def _fail_emit_metadata_value_error(trace):
    """Raise ValueError at emit_metadata to verify ValueError isolation outside YAML loading."""
    import inspect
    from unittest.mock import patch
    from ontouml_directkg import conversion

    emit = conversion.emit_metadata
    signature = inspect.signature(emit)

    def fail(*args, **kwargs):
        arguments = signature.bind(*args, **kwargs).arguments
        error = ValueError("RD04-EMIT-METADATA-VALUE-418")
        trace["transformation_failure"] = {
            "stage": "emit_metadata",
            "graph_size": len(arguments["graph"]),
            "earlier_events": (),
            "cause": str(error),
        }
        raise error

    return patch.object(conversion, "emit_metadata", fail)


def _fail_result_construction(trace):
    """Raise once when constructing a non-aborted result, allowing aborted-result construction."""
    import inspect
    from unittest.mock import patch
    from ontouml_directkg import conversion

    real_result = conversion.ConversionResult
    real_init = real_result.__init__
    signature = inspect.signature(real_init)
    state = {"triggered": False}

    def fail_on_success(self, *args, **kwargs):
        bound = signature.bind(self, *args, **kwargs)
        bound.apply_defaults()
        arguments = bound.arguments
        ontology = arguments["ontology"]
        outcome = arguments["outcome"]
        if not state["triggered"] and ontology is not None and outcome != "aborted":
            state["triggered"] = True
            error = RuntimeError("RD04-RESULT-CONSTRUCTION-509")
            trace["transformation_failure"] = {
                "stage": "result_construction",
                "graph_size": len(ontology),
                "attempted_outcome": outcome,
                "earlier_events": _native_diagnostic_fields(arguments["diagnostics"]),
                "cause": str(error),
            }
            raise error
        return real_init(self, *args, **kwargs)

    return patch.object(real_result, "__init__", fail_on_success)


def _transformation_fault(faults):
    for operation in ("emit_relations", "emit_metadata", "result_construction",
                      "allocate_resources", "allocate_inverses", "allocate_name_fallbacks"):
        if faults == (Fault("transformation", operation),):
            return operation
    return None


def _force_escaped_id_collision(operation, trace):
    """Change one escape result in the real allocator, then observe its response."""
    import sys
    from unittest.mock import patch
    from ontouml_directkg import classifiers, conversion, inverses

    module, allocator_name, existing_id, changed_id = {
        "allocate_resources": (classifiers, "allocate_resources", "cA", "cB"),
        "allocate_inverses": (inverses, "allocate_inverses", "cA", "sFocus"),
        "allocate_name_fallbacks": (classifiers, "allocate_resources", "vPending", "vApproved"),
    }[operation]
    allocate = getattr(conversion, allocator_name)
    escape = module.escape_id

    def collision(identifier, *, whole_local_name=True):
        original = escape(identifier, whole_local_name=whole_local_name)
        evidence = trace["allocation_collision"]
        if identifier == existing_id:
            evidence["existing_candidate"] = original
            evidence["existing_whole_local_name"] = whole_local_name
        if identifier != changed_id:
            return original
        existing = escape(existing_id, whole_local_name=whole_local_name)
        evidence.update(
            original_candidates={existing_id: existing, identifier: original},
            forced_candidate=existing,
            forced_whole_local_name=whole_local_name,
        )
        return existing

    def observed_allocation(*args, **kwargs):
        native = sys._getframe(1).f_locals
        evidence = {
            "stage": native["stage"],
            "earlier_events": _native_diagnostic_fields(native["diagnostics"].events),
        }
        if operation == "allocate_inverses":
            evidence["existing_candidate"] = str(native["resources"][existing_id]).removeprefix(native["base"])
        trace["allocation_collision"] = evidence
        with patch.object(module, "escape_id", collision):
            try:
                return allocate(*args, **kwargs)
            except Exception as error:
                evidence["cause"] = str(error)
                raise

    return patch.object(conversion, allocator_name, observed_allocation)


def escaped_id_collision_diagnostic(record, evidence):
    """Tie the reported error to the observed allocator and its native cause."""
    severity, code, message, _, _, _ = record
    stage = (evidence.get("stage") or "").strip()
    cause = " ".join((evidence.get("cause") or "").split())
    return (severity == "ERROR" and code == "INTERNAL_TRANSFORMATION_FAILURE"
            and bool(stage) and stage in message
            and bool(cause) and cause in " ".join(message.split()))


def _fail_required_provenance(trace):
    """Inject a failure at the real required-provenance construction boundary."""
    import inspect
    from unittest.mock import patch
    from ontouml_directkg import provenance

    construct = provenance.construct_provenance
    signature = inspect.signature(construct)
    trace["provenance_probe"] = {"module": construct.__module__,
                                  "name": construct.__qualname__, "calls": []}

    def fail(*args, **kwargs):
        signature.bind(*args, **kwargs)
        error = RuntimeError("RD04-PROVENANCE-271")
        trace["provenance_probe"]["calls"].append({"cause": str(error), "operation": "construct"})
        raise error

    return patch.object(provenance, "construct_provenance", fail)


def _metadata_read_fault(faults):
    if len(faults) == 1 and faults[0].kind == "metadata" and faults[0].operation == "read":
        return faults[0]
    return None


def _fail_metadata_read(target_path, trace):
    """Inject PermissionError at the real metadata-read boundary for the target path."""
    import errno
    import os
    import sys
    from pathlib import Path
    from unittest.mock import patch
    from ontouml_directkg import metadata as metadata_mod

    read_fn = metadata_mod.read_metadata
    read_code = read_fn.__code__
    original_read_bytes = Path.read_bytes
    target = Path(target_path) if target_path is not None else None
    try:
        resolved_target = target.resolve() if target is not None else None
    except OSError:
        resolved_target = None

    trace["metadata_read_probe"] = {
        "module": read_fn.__module__,
        "name": read_fn.__qualname__,
        "target": str(target) if target is not None else None,
        "calls": [],
    }

    def _matches(path_obj):
        if target is None:
            return True
        if path_obj == target:
            return True
        if resolved_target is not None:
            try:
                return path_obj.resolve() == resolved_target
            except OSError:
                return False
        return False

    def failing_read_bytes(self):
        caller = sys._getframe(1)
        if caller.f_code is read_code and _matches(Path(self)):
            error = PermissionError(errno.EACCES, os.strerror(errno.EACCES), str(self))
            trace["metadata_read_probe"]["calls"].append({
                "path": str(self),
                "operation": "read",
                "error_type": type(error).__name__,
                "errno": error.errno,
                "cause": str(error),
            })
            raise error
        return original_read_bytes(self)

    return patch.object(Path, "read_bytes", failing_read_bytes)


_CLI_OBSERVER = '''\
import argparse
import atexit
import errno
import json
import os
import sys
from pathlib import Path

# C11: opt-in, child-process-only observation at actual Python socket
# boundaries, installed before importing the native converter. The separate
# self-check event shows that the audit hook really received an event; it is
# never counted as a network attempt.
cli_faults = json.loads(os.environ.get("DIRECTKG_TEST_CLI_FAULTS", "[]"))
network_probe = None
if any(f["kind"] == "network" and f["operation"] == "unavailable" for f in cli_faults):
    network_probe = {"active": False, "attempts": []}
    def observe_network(event, args):
        if event == "directkg.test.network_probe":
            network_probe["active"] = True
        elif event in {"socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyaddr",
                       "socket.getnameinfo", "socket.connect", "socket.sendto", "socket.sendmsg"}:
            network_probe["attempts"].append(event)
            raise OSError("Network access is unavailable during observed CLI execution")
    sys.addaudithook(observe_network)
    sys.audit("directkg.test.network_probe")

from ontouml_directkg.conversion import ConversionResult, read_project, convert
from ontouml_directkg.diagnostics import export_report

reader_code = read_project.__code__
conversion_code = convert.__code__
parser_error_code = argparse.ArgumentParser.error.__code__
trace = {"input_reader": {"module": read_project.__module__, "name": read_project.__qualname__},
         "conversion_started": False, "parser_errors": [],
         "conversion_calls": 0, "conversion_returns": 0, "diagnostics_exports": [],
         "console_io_errors": [], "report_export_errors": [], "runtime_faults": [],
         "delivery_faults": []}
if network_probe is not None:
    trace["network_probe"] = network_probe
metadata = _MetadataCapture()
native_result = None
ontology_fault = os.environ.get("DIRECTKG_TEST_ONTOLOGY_FAULT")
probe = _OntologySerializationProbe(ontology_fault) if ontology_fault is not None else None
transformation_fault = os.environ.get("DIRECTKG_TEST_TRANSFORMATION_FAULT")
provenance_fault = os.environ.get("DIRECTKG_TEST_PROVENANCE_FAULT") == "construct"
if transformation_fault == "emit_relations":
    _fail_relation_emission(trace).start()
elif transformation_fault == "emit_metadata":
    _fail_emit_metadata_value_error(trace).start()
elif transformation_fault == "result_construction":
    _fail_result_construction(trace).start()
elif transformation_fault:
    _force_escaped_id_collision(transformation_fault, trace).start()
if provenance_fault:
    _fail_required_provenance(trace).start()
if probe is not None:
    def observed_turtle(result):
        return probe.serialize(result)

    ConversionResult.to_turtle = observed_turtle

_wrapped_streams = []

class _FailingConsoleStream:
    def __init__(self, wrapped, stream_name, operation):
        self._wrapped = wrapped
        self._stream_name = stream_name
        self._operation = operation
        self.active = True

    def write(self, data):
        if self.active and self._operation in {"write", "encode", "write_unexpected"}:
            if self._operation == "encode":
                err = UnicodeEncodeError("ascii", "\\u2603", 0, 1, "ordinal not in range(128)")
            elif self._operation == "write_unexpected":
                err = RuntimeError(f"Unexpected {self._stream_name} write failure")
            else:
                err = OSError(errno.EIO, f"Injected {self._stream_name} write failure")
            trace["console_io_errors"].append({
                "stream": self._stream_name,
                "operation": self._operation,
                "error_type": type(err).__name__,
                "reason": str(err),
            })
            raise err
        return self._wrapped.write(data)

    def flush(self):
        if self.active and self._operation in {"flush", "flush_unexpected"}:
            if self._operation == "flush_unexpected":
                err = RuntimeError(f"Unexpected {self._stream_name} flush failure")
            else:
                err = OSError(errno.EIO, f"Injected {self._stream_name} flush failure")
            trace["console_io_errors"].append({
                "stream": self._stream_name,
                "operation": self._operation,
                "error_type": type(err).__name__,
                "reason": str(err),
            })
            raise err
        return self._wrapped.flush()

    def __getattr__(self, name):
        return getattr(self._wrapped, name)

for _fault in cli_faults:
    _kind, _op, _fpath = _fault["kind"], _fault["operation"], _fault.get("path")
    if _kind == "provenance" and _op == "output_construct":
        import ontouml_directkg.delivery as _delivery_mod
        _prov_mod = _delivery_mod.execution_provenance
        trace.setdefault("provenance_probe", {"module": _prov_mod.output_provenance.__module__,
                                              "name": _prov_mod.output_provenance.__qualname__, "calls": []})
        def _fail_output_provenance(*args, **kwargs):
            err = RuntimeError("RD04-OUTPUT-PROVENANCE-272")
            trace["provenance_probe"]["calls"].append({"cause": str(err), "operation": "output_construct"})
            raise err
        _prov_mod.output_provenance = _fail_output_provenance
    elif _kind == "sidecar" and _op == "encode":
        _orig_prov_turtle = ConversionResult.to_provenance_turtle
        def _unencodable_prov(result, _orig=_orig_prov_turtle):
            class _BadStr(str):
                def encode(text, *args, **kwargs):
                    try:
                        return super().encode(*args, **kwargs)
                    except UnicodeEncodeError as err:
                        trace["delivery_faults"].append({"kind": "sidecar", "operation": "encode", "reason": str(err)})
                        raise
            return _BadStr(_orig(result) + "\\ud800")
        ConversionResult.to_provenance_turtle = _unencodable_prov
    elif _kind in {"ontology", "sidecar"} and _op == "unexpected":
        import ontouml_directkg.delivery as _delivery_mod
        _orig_write_artifact = _delivery_mod._write_artifact
        def _failing_write_artifact(path, content, _k=_kind, _fp=_fpath, _orig=_orig_write_artifact):
            target_match = (_fp is not None and Path(path) == Path(_fp)) or (
                _fp is None and ((_k == "sidecar") == str(path).endswith(".provenance.ttl"))
            )
            if target_match:
                err = RuntimeError(f"Unexpected runtime error during {_k} delivery")
                trace["delivery_faults"].append({"kind": _k, "operation": "unexpected", "path": str(path), "reason": str(err)})
                raise err
            return _orig(path, content)
        _delivery_mod._write_artifact = _failing_write_artifact
    elif _kind == "diagnostics" and _op in {"serialize", "unexpected"}:
        import ontouml_directkg.diagnostics as _diag_mod
        def _failing_json_dumps(*args, _op_name=_op, **kwargs):
            err = (TypeError("Injected diagnostics JSON serialization failure")
                   if _op_name == "serialize" else RuntimeError("Unexpected diagnostics export error"))
            trace["report_export_errors"].append({"operation": _op_name, "error_type": type(err).__name__, "reason": str(err)})
            raise err
        _diag_mod.json.dumps = _failing_json_dumps
    elif _kind in {"stdout", "stderr"} and _op in {"write", "encode", "flush", "write_unexpected", "flush_unexpected"}:
        _proxy = _FailingConsoleStream(getattr(sys, _kind), _kind, _op)
        setattr(sys, _kind, _proxy)
        _wrapped_streams.append(_proxy)
    elif _kind == "runtime" and _op == "pre_conversion":
        import ontouml_directkg.conversion as _conv_mod
        def _failing_select_base(*args, **kwargs):
            err = RuntimeError("Unexpected pre-conversion runtime failure")
            trace["runtime_faults"].append({"stage": "pre_conversion", "reason": str(err)})
            raise err
        _conv_mod.select_base = _failing_select_base
    elif _kind == "runtime" and _op == "parser_setup":
        import ontouml_directkg.cli as _cli_mod
        def _failing_build_parser(*args, **kwargs):
            err = RuntimeError("Unexpected parser setup runtime failure")
            trace["runtime_faults"].append({"stage": "parser_setup", "reason": str(err)})
            raise err
        _cli_mod.build_parser = _failing_build_parser
    elif _kind == "runtime" and _op == "post_delivery":
        import ontouml_directkg.delivery as _delivery_mod
        _orig_deliver = _delivery_mod.deliver
        def _post_delivery_runtime_fail(result, destination, _orig=_orig_deliver):
            real_delivered = _orig(result, destination)
            class _FailingFailuresDeliveryResult:
                def __init__(self, wrapped):
                    self._wrapped = wrapped
                @property
                def failures(self):
                    err = RuntimeError("Unexpected post-delivery runtime failure")
                    trace["runtime_faults"].append({"stage": "post_delivery", "reason": str(err)})
                    raise err
                def __getattr__(self, name):
                    return getattr(self._wrapped, name)
            return _FailingFailuresDeliveryResult(real_delivered)
        _delivery_mod.deliver = _post_delivery_runtime_fail

_metadata_read_faults = [f for f in cli_faults if f["kind"] == "metadata" and f["operation"] == "read"]
if len(_metadata_read_faults) == 1:
    _fail_metadata_read(_metadata_read_faults[0].get("path"), trace).start()

_diag_write_fault = any(f["kind"] == "diagnostics" and f["operation"] == "write" for f in cli_faults)
write_bytes = Path.write_bytes

def observed_write_bytes(path, data):
    is_report = sys._getframe(1).f_code is export_report.__code__
    if is_report and _diag_write_fault:
        error = OSError(errno.EACCES, "Permission denied", str(path))
        trace["report_io_errors"].append({"destination": str(path), "errno": error.errno, "reason": str(error)})
        raise error
    try:
        return write_bytes(path, data)
    except OSError as error:
        if is_report:
            trace["report_io_errors"].append({"destination": str(path), "errno": error.errno,
                                              "reason": str(error)})
        raise

Path.write_bytes = observed_write_bytes
trace["report_at_export"] = []
trace["report_io_errors"] = []

def report_fields(outcome, events):
    return {"outcome": outcome, "events": _native_diagnostic_fields(events)}

def report_snapshot(result):
    # Copy public field values immediately, without calling the report writer.
    return report_fields(result.outcome, result.diagnostics)

def observe(frame, event, argument):
    global native_result
    metadata.observe(frame, event, argument)
    if frame.f_code is conversion_code:
        if event == "call":
            trace["conversion_calls"] += 1
        elif event == "return":
            trace["conversion_returns"] += 1
            native_result = argument
            if argument is not None:
                trace["conversion_report"] = report_snapshot(argument)
                if probe is not None:
                    probe.capture(argument)
    if event == "call":
        if frame.f_code is reader_code:
            trace["conversion_started"] = True
        elif frame.f_code is parser_error_code:
            trace["parser_errors"].append(frame.f_locals["message"])
        elif frame.f_code is export_report.__code__:
            trace["diagnostics_exports"].append(str(frame.f_locals["destination"]))
            if probe is not None or transformation_fault or provenance_fault or cli_faults:
                trace["report_at_export"].append(report_fields(
                    frame.f_locals["outcome"], frame.f_locals["events"]))

def finish():
    for _stream in _wrapped_streams:
        _stream.active = False
    trace["profile_active_at_exit"] = sys.getprofile() is observe
    sys.setprofile(None)
    trace["observation_completed"] = True
    trace["metadata"] = {"entries": metadata.entries, "returns": metadata.returns,
                         "active_frames": len(metadata.frames),
                         "triples": [[term.n3() for term in triple] for triple in metadata.triples]}
    if native_result is not None:
        # Copy the actual public result after CLI delivery has finished. Do not
        # call export_report/asdict or read its report to obtain these records.
        trace["native_report"] = report_snapshot(native_result)
        trace["provenance_mode"] = getattr(native_result, "provenance_mode", None)
        if probe is not None:
            trace["ontology_serialization"] = probe.snapshot(native_result)
    with open(os.environ["DIRECTKG_TEST_CLI_TRACE"], "w", encoding="utf-8") as output:
        json.dump(trace, output)

sys.setprofile(observe)
atexit.register(finish)
'''


@contextmanager
def _observe_python_input():
    """Observe the actual reader and shared report writer during one Python call.

    Like the CLI observer, this uses inspected native code objects and standard
    profiling. No function is replaced and no rejection is inferred from input
    options. Preserve any existing profile hook and refuse incomplete evidence.
    """
    from ontouml_directkg import delivery
    from ontouml_directkg.conversion import read_project
    from ontouml_directkg.diagnostics import export_report

    reader_code, writer_code = read_project.__code__, export_report.__code__
    deliver_code = delivery.deliver.__code__
    write_artifact_code = delivery._write_artifact.__code__
    write_bytes_code = Path.write_bytes.__code__
    write_text_code = Path.write_text.__code__
    trace = {"input_reader": read_project, "report_writer": export_report,
             "conversion_started": False, "diagnostics_exports": [], "sidecar_writes": []}
    previous = sys.getprofile()

    def observe(frame, event, argument):
        if event == "call":
            if frame.f_code is reader_code:
                trace["conversion_started"] = True
            elif frame.f_code is writer_code:
                trace["diagnostics_exports"].append(Path(frame.f_locals["destination"]))
            elif frame.f_code is deliver_code:
                trace["sidecar_writes"].append(Path(frame.f_locals["destination"]))
            elif frame.f_code is write_artifact_code:
                trace["sidecar_writes"].append(Path(frame.f_locals["destination"]))
            elif frame.f_code in {write_bytes_code, write_text_code}:
                path = Path(frame.f_locals["self"])
                if path.name.endswith(".provenance.ttl"):
                    trace["sidecar_writes"].append(path)
        if previous is not None:
            previous(frame, event, argument)

    sys.setprofile(observe)
    try:
        yield trace
    finally:
        active = sys.getprofile() is observe
        sys.setprofile(previous)
        trace["observation_completed"] = active
        if not active:
            raise ImplementationUnavailable("Incomplete Python input-processing evidence")


def _run_observed_cli(command, workdir, *, ontology_fault=None, transformation_fault=None, provenance_fault=False, cli_faults=()):
    """Observe the real -m CLI without replacing conversion or parser behavior.

    The inspected converter finishes configuration validation before calling
    its actual input reader. A standard Python profile hook observes that entry
    and native argparse rejection calls inside the same CLI execution. Startup
    and completion evidence are mandatory; no missing trace means 'not started'.
    Reader/renderer implementation knowledge stays in this replaceable binding.
    """
    with TemporaryDirectory(prefix="directkg-cli-observer-", dir=workdir) as directory:
        directory = Path(directory)
        observers = tuple(map(inspect.getsource, (_MetadataCapture, _OntologySerializationProbe,
                                                   _native_diagnostic_fields, _fail_relation_emission,
                                                   _fail_emit_metadata_value_error,
                                                   _fail_result_construction, _force_escaped_id_collision,
                                                   _fail_required_provenance, _fail_metadata_read)))
        (directory / "sitecustomize.py").write_text("\n".join((*observers, _CLI_OBSERVER)), encoding="utf-8")
        trace_path = directory / "execution.json"
        environment = dict(os.environ)
        environment["DIRECTKG_TEST_CLI_TRACE"] = str(trace_path)
        environment.pop("DIRECTKG_TEST_ONTOLOGY_FAULT", None)
        environment.pop("DIRECTKG_TEST_TRANSFORMATION_FAULT", None)
        environment.pop("DIRECTKG_TEST_PROVENANCE_FAULT", None)
        environment.pop("DIRECTKG_TEST_CLI_FAULTS", None)
        if ontology_fault is not None:
            environment["DIRECTKG_TEST_ONTOLOGY_FAULT"] = ontology_fault
        if transformation_fault:
            environment["DIRECTKG_TEST_TRANSFORMATION_FAULT"] = transformation_fault
        if provenance_fault:
            environment["DIRECTKG_TEST_PROVENANCE_FAULT"] = "construct"
        if cli_faults:
            environment["DIRECTKG_TEST_CLI_FAULTS"] = json.dumps([
                {"kind": f.kind, "operation": f.operation, "path": str(f.path) if f.path is not None else None}
                for f in cli_faults
            ])
        environment["PYTHONPATH"] = str(directory) + (
            os.pathsep + environment["PYTHONPATH"] if environment.get("PYTHONPATH") else ""
        )
        completed = subprocess.run(command, cwd=workdir, capture_output=True, check=False, env=environment)
        try:
            trace = json.loads(trace_path.read_bytes())
        except (OSError, ValueError) as exc:
            raise ImplementationUnavailable("The real CLI input-processing observer did not complete") from exc
        if (trace.get("profile_active_at_exit") is not True
                or trace.get("observation_completed") is not True
                or type(trace.get("conversion_started")) is not bool
                or not isinstance(trace.get("parser_errors"), list)):
            raise ImplementationUnavailable("Incomplete CLI input-processing evidence")
        if any((f.kind, f.operation) == ("network", "unavailable") for f in cli_faults):
            network = trace.get("network_probe")
            if (not isinstance(network, dict) or network.get("active") is not True
                    or not isinstance(network.get("attempts"), list)):
                raise ImplementationUnavailable("Incomplete CLI network-attempt evidence")
        if any((f.kind, f.operation) == ("metadata", "read") for f in cli_faults):
            metadata_probe = trace.get("metadata_read_probe")
            if (not isinstance(metadata_probe, dict)
                    or not isinstance(metadata_probe.get("calls"), list)):
                raise ImplementationUnavailable("Incomplete CLI metadata-read fault evidence")
        return completed, trace


_DIAGNOSTIC_KINDS = {
    "REQUIRED_PROVENANCE": "required_provenance",
    "INTERNAL_TRANSFORMATION_FAILURE": "internal_transformation_failure",
    "ONTOLOGY_DELIVERY": "ontology_delivery", "SIDECAR_DELIVERY": "sidecar_delivery",
    "MISSING_SOURCE_ID": "missing_id", "INVALID_SOURCE_ID": "invalid_id",
    "FAILED_RELATION": "failed_relation", "DUPLICATE_SOURCE_ID": "duplicate_id",
    "UNTRANSFORMABLE_ENUMERATION_VALUE": "invalid_enumeration_value",
    "ABSTRACTNESS_ANNOTATION": "abstractness", "MISSING_CLASS_NAME": "missing_name",
    "MISSING_NAME": "missing_name", "GENERIC_ID_FALLBACK": "generic_id_fallback",
    "MISSING_STEREOTYPE": "missing_stereotype", "UNRECOGNIZED_STEREOTYPE": "unrecognized_stereotype",
    "UNKNOWN_INFORMATION": "unknown_information", "UNPROCESSABLE_DOCUMENT": "unprocessable_document",
    "MATERIAL_CHAIN_COMPATIBILITY": "chain_compatibility", "MATERIAL_CHAIN_AMBIGUITY": "chain_ambiguity",
    "EXTENSIONALITY_ANNOTATION": "extensionality",
    "VOID_DATATYPE": "void_datatype", "ORDERING_ANNOTATION": "ordering",
    "RELATION_NAMING": "relation_naming", "MISSING_RELATION_NAME": "missing_name",
    "METADATA_FIELD": "metadata_field", "METADATA_INPUT": "metadata_input",
    "UNMAPPED_RELATION_STEREOTYPE": "unmapped_relation_stereotype",
    "MISSING_CARDINALITY": "missing_cardinality",
    "INVALID_CARDINALITY": "invalid_cardinality",
    "SINGLETON_COMPLETENESS": "singleton_completeness",
    "RELATION_SET_COMPLETENESS": "relation_set_completeness",
    "EMPTY_GENERALIZATION_SET": "empty_generalization_set",
    "FAILED_CLASS_GENERALIZATION": "failed_class_generalization",
    "FAILED_RELATION_GENERALIZATION": "failed_relation_generalization",
    "UNRESOLVED_GENERALIZATION_SET_MEMBER": "unresolved_generalization_set_member",
    "PLACEHOLDER_BASE": "placeholder_base",
    "DERIVED_STATUS_ANNOTATION": "derived_status",
    "DISCARDED_INSTANTIATION_INFORMATION": "discarded_instantiation_data",
    "UNRESOLVED_ATTRIBUTE_TYPE": "unresolved_attribute_type",
    "UNRESOLVED_PROPERTY_REFERENCE": "unresolved_property_reference",
    "INVALID_PROPERTY_REFERENCES": "invalid_property_references",
    "AMBIGUOUS_PROJECT_LANGUAGE": "ambiguous_language",
    "UNSUPPORTED_RELATION_CONNECTOR": "unsupported_connector",
    "COMPARATIVE_NAMING": "comparative_naming",
    "UNSUPPORTED_COMPARATIVE_DERIVATION": "comparative_derivation_semantics",
}


DKGM_CHAIN_WARNING_FACTS = frozenset({"dkgm_chains_absent", "dkgm_chains_consumer_supply"})


def read_dkgm_mode_setting(settings):
    """Read the effective setting from observed YAML, independent of CLI spelling."""
    keys = {"dkgm_vocabulary", "dkgm_vocabulary_mode"}
    values = [value for key, value in settings.items()
              if isinstance(key, str) and key.casefold().replace("-", "_") in keys]
    if len(values) > 1 and any(value != values[0] for value in values[1:]):
        raise ImplementationUnavailable("Conflicting native DKGM vocabulary settings in provenance")
    return values[0] if values else None


def relation_end_comment_meanings(graph, subject):
    """Interpret affirmative association-end facts from actual RDF comments.

    Known native wording and equivalent affirmative phrases are bound. The
    returned evidence retains the literal, its role, and the reported value.
    """
    from rdflib.namespace import RDFS

    pattern = (r"(?:ontouml source metadata:\s*)?(?:the )?(source|target) (?:association )?end\b"
               r"\s*:?\s*(?:(?:is )?(read[- ]only)|(?:has |uses |is marked with )?(shared|composite) aggregation)")
    for literal in graph.objects(subject, RDFS.comment):
        if not isinstance(literal, Literal):
            continue
        clauses = re.split(r"[.;!\n]|\s+and\s+(?=(?:the )?(?:source|target)\b)", str(literal).casefold())
        for clause in clauses:
            match = re.fullmatch(pattern, clause.strip())
            if match is None:
                continue
            end, read_only, aggregation = match.groups()
            context = end + "_end"
            if read_only is not None:
                yield CommentMeaning(subject, literal, "isReadOnly", True, context=context)
            else:
                yield CommentMeaning(subject, literal, "aggregationKind", aggregation.upper(), context=context)


def generated_comment_meanings(graph, subject=None, *, ignore_literals=()):
    """Read actual generated-comment meanings from an RDF graph.

    Reuses ``relation_end_comment_meanings`` for association-end read-only and
    aggregation comments, and reads class/attribute/relation/end flag,
    abstract-stereotype, boundary-stereotype and classifier-order comments from
    actual ``rdfs:comment`` literals without inspecting source JSON or fixtures.
    Any unrecognized ``rdfs:comment`` outside ``ignore_literals`` raises
    ``ImplementationUnavailable`` so unfamiliar wording cannot pass silently.
    """
    from rdflib.namespace import RDFS

    ignored = set(ignore_literals)
    order_re = re.compile(r"OntoUML classifier order: (.*)\.", re.DOTALL)
    boundary_re = re.compile(
        r"Declared OntoUML property stereotype(?: on the (source|target) association end)?: (begin|end)\."
    )
    abstract_stereo_re = re.compile(r"(?:ontouml\s+)?(?:class\s+)?stereotype\s*[:=]\s*abstract\.?")
    bool_flag_re = re.compile(
        r"(?:ontouml\s+)?(class|attribute|relation|source(?:\s+association)?\s+end|target(?:\s+association)?\s+end)\s+"
        r"(isabstract|isderived|isextensional|isreadonly|isordered)\s*[:=]\s*(true|false)\.?"
    )
    attr_meta_re = re.compile(
        r"(?:ontouml source metadata:\s*)?(?:this\s+)?attribute\s+is\s+(not\s+)?(?:(read[- ]only)|(ordered))\.?"
    )
    end_order_re = re.compile(
        r"(?:ontouml source metadata:\s*)?(?:the\s+)?(source|target)\s+(?:association\s+)?end\s+is\s+(not\s+)?ordered\.?"
    )
    end_meta_re = re.compile(
        r"(?:ontouml source metadata:\s*)?(?:the )?(source|target) (?:association )?end\b"
        r"\s*:?\s*(?:(?:is )?(read[- ]only)|(?:has |uses |is marked with )?(shared|composite) aggregation)"
    )

    def _ctx(raw: str) -> str:
        if raw.startswith("source"):
            return "source_end"
        if raw.startswith("target"):
            return "target_end"
        return raw

    subjects = (subject,) if subject is not None else tuple(dict.fromkeys(graph.subjects(RDFS.comment, None)))
    meanings = []
    for subj in subjects:
        end_by_literal = {}
        for item in relation_end_comment_meanings(graph, subj):
            end_by_literal.setdefault(item.literal, []).append(item)
        for literal in graph.objects(subj, RDFS.comment):
            if literal in ignored:
                continue
            if not isinstance(literal, Literal):
                raise ImplementationUnavailable(
                    f"Generated comment meaning is not bound for non-literal RDF statement: {(subj, RDFS.comment, literal)!r}"
                )
            text = str(literal)
            english = literal.language == "en"
            order_match = order_re.fullmatch(text)
            if order_match is not None:
                val = "*" if order_match[1] == "orderless (*)" else order_match[1]
                meanings.append(CommentMeaning(subj, literal, "order", val, context="class", english=english))
                continue
            boundary_match = boundary_re.fullmatch(text)
            if boundary_match is not None:
                end, stereo = boundary_match.groups()
                ctx = f"{end}_end" if end else "attribute"
                meanings.append(CommentMeaning(subj, literal, "stereotype", stereo, context=ctx, english=english))
                continue
            clauses = [c.strip() for c in re.split(r"[.;!\n]|\s+and\s+(?=(?:the )?(?:source|target)\b)", text.casefold()) if c.strip()]
            if not clauses:
                raise ImplementationUnavailable(
                    f"Generated comment meaning is not bound for empty RDF comment: {(subj, RDFS.comment, literal)!r}"
                )
            parsed = []
            unrecognized = False
            used_end_reader = False
            for clause in clauses:
                if abstract_stereo_re.fullmatch(clause):
                    parsed.append(CommentMeaning(subj, literal, "stereotype", "abstract", context="class", english=english))
                elif (m := bool_flag_re.fullmatch(clause)) is not None:
                    field_name = {
                        "isabstract": "isAbstract",
                        "isderived": "isDerived",
                        "isextensional": "isExtensional",
                        "isreadonly": "isReadOnly",
                        "isordered": "isOrdered",
                    }[m[2]]
                    parsed.append(CommentMeaning(subj, literal, field_name, m[3] == "true", context=_ctx(m[1]), english=english))
                elif (m := attr_meta_re.fullmatch(clause)) is not None:
                    negated, ro, ordered = m.groups()
                    field_name = "isReadOnly" if ro is not None else "isOrdered"
                    parsed.append(CommentMeaning(subj, literal, field_name, negated is None, context="attribute", english=english))
                elif (m := end_order_re.fullmatch(clause)) is not None:
                    parsed.append(CommentMeaning(subj, literal, "isOrdered", m[2] is None, context=f"{m[1]}_end", english=english))
                elif end_meta_re.fullmatch(clause) is not None and literal in end_by_literal:
                    if not used_end_reader:
                        parsed.extend(end_by_literal[literal])
                        used_end_reader = True
                else:
                    unrecognized = True
                    break
            if unrecognized or not parsed:
                raise ImplementationUnavailable(
                    "Generated comment meaning is not bound for this observed RDF statement; "
                    f"inspect and adapt its actual wording: {(subj, RDFS.comment, literal)!r}"
                )
            meanings.extend(parsed)
    return tuple(meanings)


def dkgm_chain_facts(message, effect):
    """Read the omission and affirmative supply guidance in a native event."""
    # Either field can contain a complete clause without terminal punctuation.
    clauses = [
        " ".join(clause.split())
        for field in (message, effect)
        for clause in re.split(r"[.!?;]+", field.casefold().replace("`", "").replace("’", "'"))
    ]
    chain = (r"(?:dkgm|generic)(?:[ -]+(?:dkgm|generic|mereological|mereology|property|inference))*"
             r"[ -]+chains?(?:[ -]+axioms?)?")
    count = r"(?:one|two|three|\d+)"
    chain_reference = (rf"(?:(?:all(?: {count})?|each|{count})(?: of)? )?"
                       rf"(?:the |these |those |every |some )?(?:{count} )?{chain}")
    whole_core = (rf"(?:(?:all(?: (?:three|3))?(?: of)?|each of) )?"
                  rf"(?:the |these |those |every )?(?:(?:three|3) )?{chain}")
    output = (r"(?:(?:the |this )?(?:(?:generated|delivered) (?:ontology|graph)"
              r"|(?:generated |delivered )?output(?: (?:graph|ontology))?)|(?:the|this) (?:ontology|graph))")
    recipient = r"(?:to (?:the )?(?:consumers?|readers?|users?|reasoners?) )?"
    location = rf"(?:in|within|from|as part of) {output}"
    # Availability describes output membership only when it names the output.
    absent = rf"absent|omitted|missing|unavailable {recipient}{location}"
    present = (rf"present|included|provided|emitted|generated|(?:in|within|part of) {output}"
               rf"|available {recipient}{location}")
    state = (r"(?:(?:is|are|was|were|remains?|will be|(?:has|have) been) )?"
             r"(?:(?:actually|already|currently|still|all) )?")
    negated_state = rf"(?:{state}not |(?:will not|won't) be |(?:has|have) not been )"
    negative_subject = r"no|none of|neither(?: of)?|not (?:one|a single)"
    # Read subject and predicate polarity together. A claim about the
    # separately supplied vocabulary can coexist with omission in the output.
    external_modifier = r"(?:separate|external|published|reference|dkgm)"
    outside_output = (rf"(?:the |a |an )?(?:(?:{external_modifier} )*(?:vocabulary|imports?)"
                      rf"|(?:{external_modifier} )+(?:ontology|graph))")
    chain_state = (
        rf"\b(?:(?P<negative_subject>{negative_subject}) )?"
        rf"(?P<chains>{chain_reference})(?: (?:in|from) {output})? "
        rf"(?:(?P<absent>{state}(?:{absent})|{negated_state}(?:{present}))"
        rf"|{state}(?:{present})|{negated_state}(?:{absent}))\b"
        rf"(?! {recipient}(?:separately|(?:in|within|from|by|via|through) {outside_output})\b)"
    )
    active_omission = (
        rf"\b(?:omits|without|(?:contains|includes) no|does not (?:include|emit|provide|contain)) "
        rf"(?:any )?{whole_core}\b(?![ -]+(?:omission|absence|loss|warning)\b)"
        rf"|\bno {whole_core}(?:$|[,:])"
    )
    include = r"include|contain|emit|provide|retain"
    inclusion = (
        rf"\b{output}(?: itself)? (?:(?:still|already|also|explicitly) )?"
        rf"(?:(?:will|does) (?:{include}|have)|(?:{include})s|has) "
        rf"(?:exactly |only )?{chain_reference}\b"
        rf"|\b{output} (?:(?:does not|doesn't|will not|won't) (?:omit|exclude) (?:any )?"
        rf"|(?:omits?|excludes?) no ){chain_reference}\b"
    )
    omission_claims = set()
    for clause in clauses:
        for claim in re.finditer(chain_state, clause):
            omitted = bool(claim["absent"]) != bool(claim["negative_subject"])
            if not omitted or re.fullmatch(whole_core, claim["chains"]):
                omission_claims.add(omitted)
        if re.search(active_omission, clause):
            omission_claims.add(True)
        if re.search(inclusion, clause):
            omission_claims.add(False)
    facts = set()
    if omission_claims == {True}:
        facts.add("dkgm_chains_absent")

    # An unqualified reference to the chains is meaningful after an omission
    # statement in the same event. Keep the directive and its objects together.
    target = rf"{chain}|dkgm axioms?|dkgm (?:ontology|vocabulary)"
    if "dkgm_chains_absent" in facts:
        target += r"|(?:omitted |missing )?(?:property[ -])?chains?(?:[ -]+axioms?)?"
    axioms = rf"(?:the |these |those )?(?:{target})\b"
    rules = r"(?:an? )?(?:equivalent|corresponding) (?:(?:inference|reasoning) )?rule(?:s| set|set)?\b"
    supply = r"(?:supply|provide|load|include|add|enable|assert|use|apply|import)"
    alternate = rf"(?:,?\s+or\s+|[, ]*\(or\s+)(?:{supply} )?"
    alternatives = rf"(?:either )?(?:{axioms}{alternate}{rules}|{rules}{alternate}{axioms})(?:\s*\))?"

    # Match affirmative verbs without skipping intervening negation. Recognize
    # both a consumer's obligation and a requirement stated in passive voice.
    audience = (r"\b(?:consumers?|you|users?|reasoners?|anyone)"
                r"(?: (?:who|requiring|needing|seeking|wanting) [^,;]+?)?\b")
    obligation = r"(?:must|needs? to|have to|has to|(?:are|is) required to|should)"
    action = rf"(?:{supply} {alternatives}|make {alternatives} available)"
    active = rf"(?:{audience} {obligation} |(?:^|[,:]\s+)){action}"
    need = rf"{audience} needs? {alternatives}"
    passive_guidance = (rf"\b{alternatives} {obligation} be "
                        r"(?:(?:made )?available|supplied|provided|loaded|included|added|asserted|used|applied|imported)\b")
    entailment = (rf"\b(?:recovering|preserving|deriving|inferring|obtaining) "
                  rf"(?:the |these |those )?(?:same |generic |dkgm )?(?:entailments|inferences) "
                  rf"(?:needs|requires) {alternatives}")
    conditional = (rf"\b(?:to |if you (?:need|want) to )"
                   rf"(?:recover|preserve|derive|infer|obtain) "
                   rf"(?:the |these |those )?(?:same |generic |dkgm )?(?:entailments|inferences), "
                   rf"(?:you )?(?:{obligation} )?{action}")
    guidance = rf"{active}|{need}|{passive_guidance}|{entailment}|{conditional}"
    negation = (r"\b(?:do|does|did) not (?:need|have to|require)\b"
                r"|\b(?:need|needs|must|should) not\b|\bnot (?:necessary|required)\b"
                r"|\b(?:don't|doesn't|didn't) (?:need|have to|require)\b|\bneedn't\b"
                r"|\bno (?:need|requirement) to\b")
    unrelated = (r"\b(?:for|to (?:derive|infer|enforce)) (?:the )?(?:material|cardinalit)\w*"
                 r"|\b(?:for (?:display|viewing|visuali[sz]ation|presentation|inspection|editing)|"
                 r"to (?:display|view|visuali[sz]e|document|inspect|edit))\b"
                 r"|\b(?:only|solely|just) (?:into|in|to) (?:an? |the )?(?:editor|viewer)\b")
    reasoning = r"\b(?:reason(?:er|ers|ing)|infer(?:ence|ences|ring|red)?|entail(?:ments?)?|deduc(?:e|tion))\b"
    for clause in clauses:
        if not re.search(guidance, clause) or re.search(rf"{negation}|{unrelated}", clause):
            continue
        # Guidance about explicit reasoning rules can identify the purpose
        # implicitly. For editor/viewer instructions require actual reasoning
        # context beyond the name of the rules.
        context = re.sub(rules, "", clause) if re.search(r"\b(?:editor|viewer)\b", clause) else clause
        if re.search(reasoning, context):
            facts.add("dkgm_chains_consumer_supply")
            break
    return facts


def reports_ontology_delivery_cause(diagnostic, failed_operation):
    """Compare observed cause wording with the operation recorded by the fault trace.

    A generic induced I/O failure is sufficient when the diagnostic does not
    specify a stage. Affirmed and excluded stages must agree with the trace,
    including when the message and effect express separate claims.
    """
    induced = r"(?:injected|forced|simulated|induced)"
    stage_forms = {
        "create": r"creat(?:e|ed|ing|ion)",
        "write": r"(?:writ(?:e|ing|ten)|wrote)",
        "serialize": r"seriali[sz](?:e[ds]?|ing|ation)",
    }
    stage = rf"(?:{'|'.join(stage_forms.values())})"
    target = r"(?:(?:ontology|output|destination) )?(?:(?:file|artifact) )?"
    failure = r"(?:failure|error|fault|exception)"
    named_failure = rf"{target}{stage} {failure}"
    io_failure = rf"(?:(?:i/o|io) {failure}|{named_failure})"
    cause = re.compile(
        rf"\b{induced}[- ](?:(?:a|an|the) )?{io_failure}\b"
        rf"|\b{io_failure} (?:was|had been) (?:(?:not|never|deliberately|intentionally) )*{induced}\b"
    )
    negation = r"(?:no|not|never|without)"
    denial_prefix = re.compile(
        rf"\b(?:{negation}(?: (?:(?:caused|triggered) by|(?:due|attributable) to|(?:result|stem) from))?|unrelated to)"
        r"(?: (?:a|an|the|any|actual|real))?(?: test[- ])? *$"
    )
    denying_predicate = (r" (?:was|had been) (?:not|never) (?:the (?:cause|reason)|responsible)\b"
                         r"| (?:did|could) (?:not|never) (?:cause|trigger)\b")
    denied_reference = re.compile(rf"\b(?:it|this|that)(?:{denying_predicate})")
    denial_suffix = re.compile(denying_predicate)
    denied_injection = re.compile(
        rf"\b(?:not|never) (?:inject|force|simulate|induce) (?:(?:a|an|the|any) )?{io_failure}\b"
    )
    stage_connector = r"(?:while|during|when|upon|on|at)"
    failure_reference = re.compile(
        rf"\b{named_failure}\b|\b(?P<generic>(?:(?:i/o|io) )?{failure})\b|\b(?:it|this|that) "
        r"(?:(?:did )?(?:not |never )?(?:happen(?:ed)?|occur(?:red)?|arise|arose|failed|took place)\b"
        rf"|(?:is|was) (?=(?:(?:not|never) )?{stage_connector}\b))"
    )
    operation_in_failure = re.compile(
        rf"\b(?:{target}(?P<nominal>{stage}) {failure}"
        rf"|(?:failed operation|failure stage) was (?:(?P<excluded>not|never) )?{target}(?P<stated>{stage}))\b"
    )
    stage_context = re.compile(
        rf"\b{stage_connector} "
        rf"(?:(?:the|it|was|being|attempting to|trying to) )*{target}({stage})\b"
    )
    stage_denial = re.compile(r"\b(?:not|never)(?: (?:happen|occur|arise|take place))? *$")

    observed_stage = re.compile(stage_forms[failed_operation.operation])

    confirmed = False
    for text in (diagnostic.raw.message, diagnostic.raw.effect):
        words = text.replace(str(failed_operation.path), "").casefold()
        words = " ".join(re.sub(r"n['’]t\b", " not", words).split())
        for statement in re.split(r"(?<=[.!?;]) ", words):
            if denied_reference.search(statement):
                return False
            references = list(failure_reference.finditer(statement))
            denials = set(denied_injection.finditer(statement))
            denials.update(reference for reference in references
                           if reference["generic"] and denial_prefix.search(statement[:reference.start()]))
            for match in cause.finditer(statement):
                if (denial_prefix.search(statement[:match.start()])
                        or re.search(rf"\b{negation}\b", match.group())
                        or denial_suffix.match(statement[match.end():])):
                    denials.add(match)
                else:
                    confirmed = True

            stage_claims = [
                (match, match["nominal"] or match["stated"], bool(match["excluded"]), match.start())
                for match in operation_in_failure.finditer(statement)
            ]
            if references:
                for match in stage_context.finditer(statement):
                    # A timing phrase inherits a denial of the failure it qualifies.
                    reference = next((ref for ref in reversed(references) if ref.end() <= match.start()),
                                     references[0])
                    stage_claims.append((match, match[1], False, reference.start()))
            scoped_denials = set()
            for match, stage_word, excluded, anchor in stage_claims:
                bound_denials = {denial for denial in denials if denial.start() <= anchor < denial.end()}
                scoped_denials.update(bound_denials)
                prefix = statement[:match.start()]
                excluded = excluded or bool(bound_denials or denial_prefix.search(prefix)
                                            or stage_denial.search(prefix) or denial_suffix.match(statement[match.end():]))
                if bool(observed_stage.fullmatch(stage_word)) == excluded:
                    return False
            if denials - scoped_denials:
                return False
    return confirmed


def _diagnostic_destination_pattern(destination):
    path = re.escape(str(destination))
    end = r"""(?=$|[\s'":,;)\]}]|\.(?=$|\s))"""
    return re.compile(rf"(?<![\w./\\]){path}" + end)


def _detailed_yaml_date_constructor_failure(detail):
    """Recognize detailed calendar-range errors emitted by Python 3.14.

    Check the stated numbers for consistency, rather than accepting arbitrary
    ValueError wording or freezing the specific invalid date in a fixture.
    """
    day_error = re.fullmatch(
        r"day ([0-9]{1,2}) must be in range 1\.\.(28|29|30|31) for month "
        r"([1-9]|1[0-2]) in year ([1-9][0-9]{0,3})", detail)
    if day_error:
        day, last, month, year = map(int, day_error.groups())
        return last == monthrange(year, month)[1] and not 1 <= day <= last
    component_error = re.fullmatch(r"(month|year) must be in 1\.\.(12|9999), not ([0-9]{1,5})", detail)
    if component_error:
        component, last, value = component_error.groups()
        limit = 12 if component == "month" else 9999
        return int(last) == limit and not 1 <= int(value) <= limit
    return False


def metadata_file_failure_diagnostic(record, path, failure, *, aborted):
    """C13: bind a whole-file metadata failure and its policy effect to native prose.

    The non-core identifier is not semantic evidence. Read the actual message,
    effect and filesystem location in the same record; never infer its meaning
    from the requested policy or the observed transformation outcome.
    """
    severity, code, message, effect, sources, _ = record
    stable_core = {
        "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
        "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY",
    }
    if severity != "ERROR" or not isinstance(code, str) or not code or code in stable_core:
        return False
    marker = "<metadata-path>"
    identifies_path = (repr(str(path)) in message or bool(_diagnostic_destination_pattern(path).search(message))
                       or any(source[0] == str(path) for source in sources))
    if not identifies_path:
        return False
    message = message.replace(repr(str(path)), marker)
    message = _diagnostic_destination_pattern(path).sub(marker, message)
    wording = " ".join(message.casefold().split()).removesuffix(".")
    # A full affirmative claim excludes incidental mentions, hedges, negated
    # failures, selected-field errors and explicitly different pathnames.
    target = rf"(?:the )?(?:external )?(?:metadata (?:file|input)|metadata\.yaml)(?: ['\"]?{marker}['\"]?)?"
    if failure == "wrong_root":
        condition = (rf"{target} (?:does not contain|lacks|has no) (?:a )?(?:valid )?(?:top[- ]level|root) mapping"
                     rf"|{target} (?:root|top[- ]level value) (?:is|was) not (?:a )?mapping"
                     rf"|{target} (?:has|contains) (?:a )?non[- ]mapping (?:root|top[- ]level value)"
                     rf"|{target} (?:root|top[- ]level value) (?:is|was) (?:a )?(?:list|sequence|scalar|null)")
        if not re.fullmatch(condition, wording):
            return False
    elif failure in {"missing", "unreadable", "malformed"}:
        action, participle = ((r"(?:read|read or parse)", r"(?:read|read or parsed)")
                              if failure != "malformed" else (r"(?:parse|read or parse)", r"(?:parsed|read or parsed)"))
        explicit = {
            "missing": r"(?:is|was) missing|(?:does|did) not exist|not found",
            "unreadable": r"(?:is|was) unreadable|(?:is|was) a directory",
            "malformed": r"(?:contains|has) (?:invalid|malformed) yaml|(?:is|was) malformed",
        }[failure]
        head = (rf"(?:cannot|could not|unable to|failed to) {action} {target}"
                rf"|{target} (?:cannot|could not) be {participle}"
                rf"|{target} (?:{explicit})")
        if failure == "malformed":
            head += rf"|(?:yaml )?(?:parse|parsing|syntax) (?:failed|error) (?:for|in) {target}"
        else:
            head += rf"|(?:read|reading) (?:failed|error) (?:for|in) {target}"
        claim = re.fullmatch(rf"(?:{head})(?::\s*(?P<detail>.+))?", wording)
        if claim is None:
            return False
        detail = claim["detail"]
        if detail:
            expected_reason = {
                "missing": r"(?:\[errno 2\] )?(?:no such file or directory|file not found|file does not exist)",
                "unreadable": r"(?:\[errno (?:21|13)\] )?(?:is a directory|permission denied|not a regular file)",
                "malformed": (r"(?:invalid yaml|malformed yaml|yaml (?:syntax|parse|parsing|constructor|construction|value) error"
                              r"|invalid (?:yaml )?(?:date|timestamp|value)"
                              r"|day is out of range for month|month must be in 1\.\.12|year (?:-?\d+ )?is out of range"
                              r"|hour must be in 0\.\.23|minute must be in 0\.\.59|second must be in 0\.\.59"
                              r"|could not determine a constructor for the tag [^\n]+"
                              r"|while (?:parsing|scanning) [a-z][a-z -]* expected [a-z][a-z -]*, but found "
                              r"(?:'[^']+'|\"[^\"]+\")(?: in \"<byte string>\", line \d+, column \d+: [^;]+ \^)?)"),
            }[failure]
            # The actual YAML parser may append a source excerpt and location;
            # do not freeze that excerpt or demand a particular parser token.
            if not (re.fullmatch(rf"(?:{expected_reason})(?:: ['\"]?{marker}['\"]?)?", detail)
                    or (failure == "malformed" and _detailed_yaml_date_constructor_failure(detail))):
                return False
        # DK-GEN-09 requires a whole-file read/parse failure to be reported,
        # not an errno, parser token, or more specific explanation. If a cause
        # is stated, it must nevertheless be consistent with the condition.
    else:
        raise ValueError(f"Unknown metadata failure evidence: {failure}")

    # Read a complete effect rather than looking for 'aborted' or 'omitted'
    # anywhere in the record. Accept affirmative paraphrases, not a denial or
    # a partial-field omission. Additional allowed clauses describe preservation.
    clauses = [" ".join(part.split()) for part in re.split(
        r"[.;]|\s+and\s+(?=(?:the )?(?:conversion|transformation)\b)", effect.casefold()) if part.strip()]
    abort_claim = r"(?:the )?(?:conversion|transformation) (?:(?:is|was|has been) )?aborted|(?:abort|aborting) (?:the )?(?:conversion|transformation)"
    omit_claim = (r"(?:all )?external metadata(?: contributions)? (?:(?:is|are|was|were|has been|have been) )?(?:omitted|discarded)"
                  r"|(?:omit|omitting|discard|discarding) (?:all )?external metadata(?: contributions)?"
                  r"|no external metadata(?: contributions)? (?:(?:is|are|was|were) )?(?:ingested|included|retained)")
    abort_detail = r"no ontology(?: output)? (?:(?:is|was|will be) )?(?:delivered|produced)"
    omit_detail = (r"(?:source metadata and independent transformations|source-project metadata and independent transformations) (?:(?:are|were) )?retained"
                   r"|(?:the )?(?:conversion|transformation)(?:(?: of)? (?:the )?source(?: model)?)? (?:continues|continued|proceeds|proceeded)"
                   r"|continue(?:s|d)? (?:transforming|processing) (?:the )?source(?: model)?")
    required, companion = (abort_claim, abort_detail) if aborted else (omit_claim, omit_detail)
    return (any(re.fullmatch(required, clause) for clause in clauses)
            and all(re.fullmatch(rf"(?:{required}|{companion})", clause) for clause in clauses))


def _delivery_clauses(message, effect, destination, *, destination_marker="<destination>"):
    """Split diagnostic prose while preserving which statement names the destination."""
    clauses = []
    destination_pattern = _diagnostic_destination_pattern(destination)
    quoted_destination = repr(str(destination))
    quoted_marker = quoted_destination[0] + destination_marker + quoted_destination[-1]
    for text in (message, effect):
        text = re.sub(r"^\s*\[ERROR\]\s+(?:[\w-]+:\s*)?", "", text)
        text = text.replace(quoted_destination, quoted_marker)
        text = destination_pattern.sub(destination_marker, text)
        text = text.casefold().replace("’", "'")
        text = re.sub(r"\bcan't\b", "cannot", text)
        text = " ".join(re.sub(r"n't\b", " not", text).split())
        clauses.extend(re.split(r"(?<=[.!?;])\s+", text))
    return clauses


def _excluded_diagnostic_claim(clause, match):
    prefix, suffix = clause[:match.start()], clause[match.end():]
    return bool(
        re.search(r"\b(?:no|not|never|without|rule[ds]? out|unrelated to)"
                  r"(?: (?:be|left|caused by|due to|because of|attributed to|evidence of))?"
                  r"(?: (?:a|an|the|any|actual|real))? $", prefix)
        or re.match(r"(?:,? (?:but|yet))? (?:was |were |is |are |had been )?"
                    r"(?:ruled out|excluded|unrelated|did not cause|not (?:the cause|involved|responsible|present|detected|found))\b",
                    suffix)
    )


def _delivery_step_failure(step):
    """Recognize an explicit failure at the named operation."""
    issue = r"(?:error|failure|failed)"
    modifiers = r"(?:(?:the|main|ontology|file|turtle|utf-8|json) )*"
    action = r"(?:(?:write|deliver|save|create|export)(?: or (?:write|create))? )?"
    gerund = r"(?:(?:writing|delivering|saving|creating|exporting) )?"
    failed = (r"(?:(?:has |had |was )?(?:failed|failure|error|unsuccessful)"
              r"|(?:could|can) not be (?:completed|written|created|saved|delivered|exported|finished))")
    return (
        rf"\b(?:(?:cannot|could not|unable to|failed to) {action}{modifiers}{step}"
        rf"|{issue}(?:(?: (?:occurred|arose))? (?:while|during|in|at|when|to))? {gerund}{modifiers}{step}"
        rf"|{step}(?: (?:attempt|step|stage|delivery|writing|export))?"
        rf"(?: (?:of|for|to) (?:the )?(?:main )?ontology)? {failed})\b"
    )


def _delivery_claim_targets_destination(statement, bound_destination):
    """Allow additional destination evidence only if the failure names no competing path."""
    other_path = (r"(?:^|[\s'\"(])(?:/|[a-z]:[\\/]|\.\.?[\\/])\S"
                  r"|\b(?:to|for|at) ['\"]?(?:[\w.-]+[\\/])*[\w.-]+\.(?:ttl|json)\b")
    if re.search(other_path, statement):
        return False
    return "<destination>" in statement or bound_destination


def _delivery_failure_claims(clauses, failure, reason):
    """Yield each named failure with an explanation matching the observed cause.

    The bound forms are an inline causal detail and an immediately following
    reason statement. An inline explanation takes precedence over a later
    mention of an otherwise matching condition.
    """
    link = re.compile(r":|\s+(?:because(?: of)?|due to|caused by|owing to)\s+")
    boundary = r"\b(?:and|but|while|whereas)\b"
    heading = r"(?P<heading>(?:the )?(?:cause|reason)(?: is| was|:)?\s+)?"
    wrappers = (r"(?:(?:\[(?:errno|winerror) \d+\]|[\w.]*(?:error|exception):|"
                r"(?:utf-8 )?encoding (?:error|failure):)\s*)*"
                r"(?:['\"]utf-8['\"] codec cannot encode [^:]+:\s*)?")
    cause = re.compile(rf"^{heading}{wrappers}(?:(?:the|a|an|its) )?{reason}")
    if any(_excluded_diagnostic_claim(clause, mention)
           for clause in clauses for mention in re.finditer(reason, clause)):
        return

    for index, clause in enumerate(clauses):
        for claim in re.finditer(failure, clause):
            if _excluded_diagnostic_claim(clause, claim):
                continue
            tail = clause[claim.end():]
            connection = link.search(tail)
            if connection is not None:
                qualifier = tail[:connection.start()]
                # A connector belonging to another asserted failure is not this cause.
                if re.search(r"\b(?:failed|succeeded|unrelated)\b", qualifier):
                    continue
                detail = tail[connection.end():].strip()
            else:
                qualifier = tail
                detail = clauses[index + 1] if index + 1 < len(clauses) else ""
            match = cause.match(detail)
            if match is None or _excluded_diagnostic_claim(detail, match):
                continue
            # Without an inline link, read an explicit reason or a complete
            # explanation fragment. A related term in a new claim is insufficient.
            if connection is not None or match["heading"] or not detail[match.end():].strip(" .;!?"):
                prefix = re.split(boundary, clause[:claim.start()])[-1]
                suffix = re.split(boundary, qualifier, maxsplit=1)[0]
                yield prefix + claim.group() + suffix, match


def ontology_serialization_error(record, operation, destination):
    """Read affirmative stage and cause at the observed destination without fixing a code."""
    severity, _, message, effect, sources, _ = record
    if severity != "ERROR":
        return False
    structured_destination = any(source[0] == str(destination) for source in sources)
    if not sources:
        # The CLI appends the source locators to the rendered event.
        message, _, context = message.partition(" Sources: ")
        source_text = context.split(" Generated IRI: ", 1)[0]
        structured_destination = bool(_diagnostic_destination_pattern(destination).search(source_text))
    clauses = _delivery_clauses(message, effect, destination)
    serialize = r"seriali[sz](?:e[drs]?|ing|ation)"
    encode = r"encod(?:e[drs]?|ing)"
    serialization = rf"{serialize}(?: (?:and|or) (?:utf-8 )?{encode})?"
    if operation == "serialize":
        stage = serialization
        reason = (r"\b(?:(?:cyclic|circular) (?:rdf )?(?:list|collection)"
                  r"|cycle in (?:a |an |the )?(?:rdf )?(?:list|collection)"
                  r"|(?:rdf )?(?:list|collection) (?:(?:was|is) (?:cyclic|circular)|(?:contains|included) a cycle))\b")
    else:
        stage = rf"(?:{serialization}|{encode})"
        reason = r"\bsurrogate(?:s| (?:code points?|characters?))?\b"
    undelivered = (r"^(?:as a result,? |therefore,? )?"
                   r"(?:no (?:new )?ontology(?: file)? (?:was |is |could be )?"
                   r"|(?:the )?(?:new )?ontology(?: file)? (?:(?:was|is) not |could not be ))"
                   r"(?:delivered|written|created|saved) (?:to|at) <destination>")
    effect_names_destination = any(re.match(undelivered, clause) for clause in clauses)
    return any(_delivery_claim_targets_destination(statement, structured_destination or effect_names_destination)
               for statement, _ in _delivery_failure_claims(clauses, _delivery_step_failure(stage), reason))


def reports_older_ontology_retained(record, destination):
    """Read retention of the pre-existing ontology at the requested path."""
    older = r"\b(?:older|old|existing|previous|prior|pre-existing) (?:ontology(?: file)?|file|output|artifact|destination)\b"
    target = rf"(?:{older}|<destination>|\b(?:the|requested) destination(?: file)?\b)"
    state = (r"\b(?:not (?:updated|changed|modified|overwritten|replaced)"
             r"|unchanged|untouched|intact|preserved|retained|exactly as it was)\b")
    change = r"\b(?:updated|changed|modified|overwritten|replaced|deleted|truncated)\b"
    active_change = rf"\b(?:overwrote|overwrite|replaced|updated|modified|deleted|truncated) (?:the )?{target}"
    other_location = r"\b(?:backup|elsewhere|another (?:path|file|location))\b|\b(?:at|in|under|as|to) ['\"]?(?:/|[a-z]:[\\/])"
    claims = []
    for clause in _delivery_clauses(record[2], record[3], destination):
        if any(not _excluded_diagnostic_claim(clause, match) for match in re.finditer(active_change, clause)):
            return False
        for reference in re.finditer(target, clause):
            # A coordinated subject can share the ontology's retention predicate.
            following = re.sub(r"^ and (?:its|the) (?:provenance )?sidecar\b", "", clause[reference.end():])
            following = re.split(r"\b(?:sidecar|(?:generated|in-memory) (?:ontology|graph)|graph)\b",
                                 following, maxsplit=1)[0]
            if any(not _excluded_diagnostic_claim(following, match) for match in re.finditer(change, following)):
                return False
            if not re.search(other_location, following):
                claims.extend((following, match) for match in re.finditer(state, following))
    return bool(claims) and all(not _excluded_diagnostic_claim(clause, match) for clause, match in claims)


def reports_older_sidecar_retained(record, destination):
    """Read retention of the pre-existing provenance sidecar at the requested path."""
    severity, code, message, effect, sources, _ = record
    if severity != "ERROR" or code in {
        "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
        "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY",
    }:
        return False
    if sources and not any(source[0] == str(destination) for source in sources):
        return False
    identifies_destination = any(source[0] == str(destination) for source in sources)
    if not identifies_destination:
        msg_body, _, context = message.partition(" Sources: ")
        identifies_destination = bool(
            _diagnostic_destination_pattern(destination).search(msg_body)
            or repr(str(destination)) in msg_body
            or _diagnostic_destination_pattern(destination).search(context.split(" Generated IRI: ", 1)[0])
        )
    if not identifies_destination:
        return False
    older = r"\b(?:older|old|existing|previous|prior|pre-existing) (?:(?:provenance )?sidecar(?: file)?|file|artifact|destination)\b"
    sidecar_ref = r"\b(?:the |its )?(?:provenance )?sidecar(?: file)?\b"
    target = rf"(?:{older}|{sidecar_ref}|<destination>|\b(?:the|requested) (?:sidecar )?destination(?: file)?\b)"
    state = (r"\b(?:not (?:updated|changed|modified|overwritten|replaced)"
             r"|unchanged|untouched|intact|preserved|retained|exactly as it was)\b")
    change = r"\b(?:updated|changed|modified|overwritten|replaced|deleted|truncated)\b"
    active_change = rf"\b(?:overwrote|overwrite|replaced|updated|modified|deleted|truncated) (?:the )?{target}"
    other_location = r"\b(?:backup|elsewhere|another (?:path|file|location))\b|\b(?:at|in|under|as|to) ['\"]?(?:/|[a-z]:[\\/])"
    claims = []
    for clause in _delivery_clauses(message, effect, destination):
        if any(not _excluded_diagnostic_claim(clause, match) for match in re.finditer(active_change, clause)):
            return False
        for reference in re.finditer(target, clause):
            following = re.split(r"\b(?:(?:main |delivered |generated |in-memory )?(?:ontology|graph))\b",
                                 clause[reference.end():], maxsplit=1)[0]
            if any(not _excluded_diagnostic_claim(following, match) for match in re.finditer(change, following)):
                return False
            if not re.search(other_location, following):
                claims.extend((following, match) for match in re.finditer(state, following))
    return bool(claims) and all(not _excluded_diagnostic_claim(clause, match) for clause, match in claims)


def transformation_failure_diagnostic(severity, message, effect, cause, *, stage="emit_relations"):
    """Read an affirmative failure at the observed stage and its observed cause."""
    if severity != "ERROR":
        return False
    operation = r"(?:mapping|emission|generation|transformation|creation|construction)"
    action = r"(?:mapping|emitting|generating|transforming|creating|constructing)"
    if stage == "emit_relations":
        relations = r"(?:relations?|relationships?)(?: (?:propert(?:y|ies)|axioms?))?"
        stage_pattern = re.compile(rf"\b(?:emit_relations|{relations} {operation}|{operation} of (?:the )?{relations}"
                                   rf"|{action} (?:the )?{relations})\b")
        other = r"(?:classes|provenance)"
        different_stage = re.compile(rf"\b(?:emit_classes|construct_provenance|(?:class(?:es)?|provenance) {operation}|"
                                     rf"(?:{operation} of|{action}) (?:the )?{other})\b")
    elif stage == "result_construction":
        result_noun = r"(?:conversion[- ])?result"
        stage_pattern = re.compile(
            rf"\b(?:result_construction|construct_result|build_result|conversionresult(?: construction)?|"
            rf"{result_noun} (?:construction|creation|building|assembly)|"
            rf"(?:construction|creation|building|assembly) of (?:the )?{result_noun}|"
            rf"(?:constructing|creating|building|assembling|construct|create|build|assemble) "
            rf"(?:the )?(?:{result_noun}|conversionresult))\b"
        )
        other = r"(?:classes|relations?|relationships?|metadata|provenance)"
        different_stage = re.compile(
            rf"\b(?:emit_classes|emit_relations|emit_metadata|read_metadata|construct_provenance|"
            rf"transformation[_ ]provenance|"
            rf"(?:class(?:es)?|relations?|relationships?|metadata|provenance) (?:{operation}|reading)|"
            rf"(?:{operation}|reading) of (?:the )?{other}|"
            rf"(?:{action}|reading) (?:the )?{other})\b"
        )
    elif stage == "emit_metadata":
        metadata_noun = r"(?:external )?metadata(?: (?:emission|output|annotations?))?"
        stage_pattern = re.compile(
            rf"\b(?:emit_metadata|{metadata_noun} {operation}|{operation} of (?:the )?{metadata_noun}"
            rf"|{action} (?:the )?{metadata_noun})\b"
        )
        other = r"(?:classes|relations?|relationships?|provenance|result(?: construction)?)"
        different_stage = re.compile(
            rf"\b(?:emit_classes|emit_relations|read_metadata|construct_provenance|result_construction|"
            rf"(?:class(?:es)?|relations?|relationships?|provenance) {operation}|"
            rf"(?:{operation} of|{action}) (?:the )?{other})\b"
        )
    else:
        raise ValueError(f"Unsupported transformation failure stage: {stage!r}")
    failure = re.compile(r"\b(?:(?:unexpected|internal|transformation) )*"
                         r"(?P<kind>failure|failed|error|exception|crashed)\b")
    cause_text = re.compile(rf"(?<![\w-]){re.escape(cause.casefold())}(?![\w-])")
    statements = []
    for field in (message, effect):
        field = re.sub(r"^\s*\[ERROR\]\s+(?:[\w-]+:\s*)?", "", field)
        words = " ".join(field.casefold().replace("’", "'").split())
        words = re.sub(r"n't\b", " not", words)
        # Sequence markers can start a new claim even without a full stop.
        statements.extend(re.split(r"(?<=[.!?;])\s+|, and |(?:, | (?:and )?)(?:then|afterwards?|subsequently|later) ",
                                   words))

    def stage_mentions(pattern, statement):
        for match in pattern.finditer(statement):
            if (not _excluded_diagnostic_claim(statement, match)
                    and not re.search(r"\b(?:after|following) (?:the )?$", statement[:match.start()])
                    and not re.match(r" (?:(?:was|had) )?(?:succeeded|completed|finished)\b",
                                     statement[match.end():])):
                yield match

    def describes_failure(location, claim, statement):
        if location.start() >= claim.end():
            between = statement[claim.end():location.start()]
            if claim.group("kind") == "failed" and between == " to " and re.match(
                r"(?:construct|create|build|assemble)\b", location.group(0)
            ):
                return True
            occurrence = r"(?:occurred|arose|happened|was(?: raised)?)"
            interruption = (r"(?:stopped|halted|interrupted|aborted|ended) (?:the )?"
                            r"(?:transformation|conversion|processing)")
            qualifier = r"(?:during|while|in|at|when) (?:(?:the )?stage:? )?(?:the )?['\"\x60]?"
            return bool(re.fullmatch(rf" (?:(?:{occurrence}|{interruption}) )?"
                                     rf"(?:{qualifier}|(?:interrupted|stopped|prevented) (?:the )?)", between))
        # In "relation transformation failed", the operation owns "transformation".
        claim_start = claim.start("kind") if claim.start() < location.end() else claim.start()
        between = statement[location.end():claim_start]
        subject_gap = (r"(?:: | )(?:(?:stage|has|had|raised|encountered) "
                       r"|(?:was )?(?:interrupted|stopped|aborted) by )?(?:an? )?")
        if re.fullmatch(subject_gap, between):
            return True
        # A leading stage qualifier may apply to a failure after its comma.
        return (bool(re.search(r"\b(?:during|while|in|at|when) (?:the )?$", statement[:location.start()]))
                and bool(re.fullmatch(r", (?:(?:the converter|directkg) (?:raised|encountered|reported) )?(?:an? )?",
                                      between)))

    for index, statement in enumerate(statements):
        claims = [
            match for match in failure.finditer(statement)
            if not re.search(r"\b(?:not true|denied) that\b", statement[:match.start()])
            and not _excluded_diagnostic_claim(statement, match)
            and not re.match(r"[^,;:]*\b(?:did not|never) (?:occur|arise|happen)\b", statement[match.end():])
        ]
        if not claims or any(describes_failure(location, claim, statement)
                             for location in stage_mentions(different_stage, statement) for claim in claims):
            continue
        # The next fields may explicitly describe the same failure's stage or reason.
        stage_reported = any(describes_failure(location, claim, statement)
                             for location in stage_mentions(stage_pattern, statement) for claim in claims)
        detail = cause_text.search(statement)
        cause_reported = bool(detail and not _excluded_diagnostic_claim(statement, detail))
        for following in statements[index + 1:]:
            if re.match(r"^(?:the )?(?:stage(?: was| is)?[: ]|during |while |when )", following):
                if any(stage_mentions(different_stage, following)):
                    stage_reported = False
                    break
                stage_reported |= any(stage_mentions(stage_pattern, following))
            elif re.match(r"^(?:the )?(?:cause|reason)(?: was| is|:)", following):
                detail = cause_text.search(following)
                if any(stage_mentions(different_stage, following)) or (
                        detail and _excluded_diagnostic_claim(following, detail)):
                    cause_reported = False
                    break
                cause_reported |= detail is not None
            elif following:
                break
        if stage_reported and cause_reported:
            return True
    return False


def console_covers_diagnostic_records(console, records):
    """Match captured events one-to-one with the records visible at the info threshold."""
    available = [(event.severity, " ".join(event.message.split()), event.code) for event in console]
    for severity, code, message, effect, sources, _ in records:
        text = (" ".join(message.split()), " ".join(effect.split()))
        for index, (display_severity, displayed, displayed_code) in enumerate(available):
            if display_severity != severity or not all(field in displayed for field in text):
                continue
            if displayed_code is not None and (not displayed_code or displayed_code != code):
                continue
            if not all(path in displayed or (identifier is not None and re.search(
                    rf"(?<!\w){re.escape(identifier)}(?!\w)", displayed)) for path, identifier, _ in sources):
                continue
            del available[index]
            break
        else:
            return False
    return True


_OTHER_DIAGNOSTIC_CODES = {
    "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
    "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY",
}


def diagnostics_delivery_error(event, destination, *, reason=None, alias=False, artifact=None,
                               artifact_kind=None):
    """Read an affirmative report-delivery failure and its applicable cause.

    Interpret complete supported claims, not mentions of a cause. A renderer
    may use any provisional identifier (or no displayed identifier); the
    failure stage is established by the prose, not a particular code. The
    stable first-release core identifies other conditions, never report
    delivery itself. Explicit artifact descriptions must match the observed
    protected destination's role, as well as any named pathname.
    """
    code = getattr(event, "code", None)
    if event.severity != "ERROR" or code in _OTHER_DIAGNOSTIC_CODES:
        return False
    message = re.sub(r"^\s*(?:\[ERROR\]|ERROR:)\s*", "", event.message, flags=re.IGNORECASE)
    if code:
        message = re.sub(rf"^{re.escape(code)}:\s*", "", message)

    path = re.escape(str(destination))
    target = rf"(?-i:{path}|{re.escape(repr(str(destination)))}|\"{path}\")"
    report = r"(?:the )?(?:diagnostics?(?:[- ](?:report|file))?|(?:json )?report)"
    action = r"(?:write|create|save|deliver|export|serialize)"
    gerund = r"(?:writing|creating|saving|delivering|exporting|serializing)"
    failure = (
        rf"(?:cannot|could not|unable to|failed to) {action} {report} (?:to|at|for) {target}"
        rf"|(?:error|failure) (?:while )?{gerund} {report} (?:to|at|for) {target}"
        rf"|{report}(?: (?:delivery|export|writing|serialization))? (?:has )?failed (?:to|at|for) {target}"
        rf"|{report}(?: (?:delivery|export|writing|serialization))? (?:to|at|for) {target} (?:has )?failed"
        rf"|{report} (?:delivery|export|writing|serialization) (?:error|failure) (?:to|at|for) {target}"
    )
    claim = re.fullmatch(rf"(?:{failure})(?::\s*|\s+(?:because(?: of)?|due to)\s+)(?P<cause>.+)",
                         message.strip(), re.IGNORECASE | re.DOTALL)
    if claim is None:
        return False
    detail = claim["cause"].strip().removesuffix(".")
    detail = re.sub(r"^(?:(?:the )?(?:cause|reason)(?: is| was|:)\s*|[\w.]*(?:Error|Exception):\s*)",
                    "", detail, flags=re.IGNORECASE)
    if not alias:
        return bool(reason and " ".join(detail.split()).casefold() ==
                    " ".join(reason.strip().removesuffix(".").split()).casefold())

    # Accept affirmative alias descriptions, including the observed artifact
    # pathname when supplied. Do not credit negations, hedges, or unrelated
    # trailing claims merely containing an alias-related word.
    same = r"(?:the )?same (?:file|path|destination|artifact|object)"
    # Actual CLI cases supply the role explicitly: an ontology output can
    # itself have a sidecar-shaped filename. The conventional suffix retains
    # the reader's pathname-only binding for simple standalone probes.
    if artifact_kind is None and artifact is not None:
        artifact_kind = "sidecar" if str(artifact).endswith(".provenance.ttl") else "output"
    roles = {
        "output": r"(?:main )?(?:ontology(?: output)?|output)",
        "sidecar": r"(?:provenance )?sidecar",
        None: r"(?!)",  # no independently known specific role
    }
    if artifact_kind not in roles:
        return False
    peer = (rf"(?:the )?(?:protected )?(?:{roles[artifact_kind]}|artifact)"
            r"(?: (?:file|path|destination))?|(?:the )?protected (?:file|path|destination)")
    if artifact is not None:
        artifact_path = re.escape(str(artifact))
        named_path = rf"(?-i:{artifact_path}|{re.escape(repr(str(artifact)))}|\"{artifact_path}\")"
        peer = rf"(?:(?:{peer})(?: (?:at|named) {named_path})?|{named_path})"
    else:
        peer = rf"(?:{peer})"
    subject = r"(?:the )?(?:diagnostics? (?:report|file|destination|path)|report(?: (?:destination|path))?|destination|path)"
    alias_claim = (
        rf"{same}(?: as {peer})?"
        rf"|(?:{subject} )?(?:refers to|resolves to|identifies|is) {same}(?: as {peer})?"
        rf"|(?:{subject} )?aliases {peer}"
        rf"|(?:an? )?(?:filesystem |pathname |path )?alias(?:ing)?(?: (?:of|with|to) {peer})?"
    )
    return bool(re.fullmatch(alias_claim, detail, re.IGNORECASE))


def diagnostics_report_write_error(event, destination, observed_error):
    """Bind a distinct console report-delivery error to the actual failed filesystem call."""
    number = observed_error["errno"]
    if (event.severity != "ERROR" or getattr(event, "code", None) in _OTHER_DIAGNOSTIC_CODES
            or observed_error["destination"] != str(destination)
            or number not in {errno.ENOTDIR, errno.ENOENT} or not observed_error["reason"]):
        return False
    # Reserve a marker absent from both incoming texts, including after case
    # folding. Only an actual pathname substitution may introduce this token;
    # a literal placeholder in the console or exception is not path evidence.
    incoming = "\n".join((event.message, observed_error["reason"], str(destination))).casefold()
    marker = "<destination>"
    while marker in incoming:
        marker = marker[:-1] + "_>"
    marker_pattern = re.escape(marker)
    # A regular-file parent can produce ENOTDIR on POSIX or ENOENT on
    # Windows. The trace is taken inside export_report's write_bytes call,
    # not during the earlier, handled samefile/resolve checks.
    detail = (r"no such file or directory" if number == errno.ENOENT else
              r"not (?:a )?(?:directory|folder)|non[- ]directory(?: (?:parent|component))?"
              r"|(?:parent(?: path)?|path component) (?:is|was|points to) (?:a )?(?:regular )?file"
              r"|(?:path component|component of (?:the )?path) (?:is|was) not (?:a )?(?:directory|folder)")
    reason = (rf"\b(?:{detail})\b"
              rf"""(?:\s*:\s*(?P<filename>'(?:\\.|[^'\\])*'|"(?:\\.|[^"\\])*"|{marker_pattern}))?""")

    # Validate the actual exception text as well as errno. In particular,
    # ENOENT must not turn a handled WinError 3 into writer evidence, and a
    # cause that names a different file cannot identify the requested report.
    observed = _delivery_clauses(observed_error["reason"], "", destination, destination_marker=marker)
    native = re.fullmatch(rf"(?:\[errno {number}\]\s*)?{reason}", observed[0])
    if (native is None or any(observed[1:])
            or (native["filename"] is not None and native["filename"].strip("'\"") != marker)):
        return False

    # Read the complete message, not an existential matching clause. The
    # affirmative failure and explanation may be joined or consecutive, but
    # no other claim can be ignored (e.g. a later success or different cause).
    clauses = [clause.rstrip(" .;") for clause in _delivery_clauses(
        event.message, "", destination, destination_marker=marker) if clause]
    target = rf"(?:{marker_pattern}|'{marker_pattern}'|\"{marker_pattern}\")"
    step = r"(?:diagnostics?(?:[- ](?:report|file))?|(?:json )?report)"
    write_to_path = rf"(?:cannot|could not|unable to|failed to) (?:write|create|save|deliver|export)(?: to)? {target}"
    failure = rf"(?:{_delivery_step_failure(step)}(?: (?:to|at|for) {target})?|{write_to_path})"
    error_type = "filenotfounderror" if number == errno.ENOENT else "notadirectoryerror"
    cause = (rf"(?:(?:the )?(?:cause|reason)(?: is| was|:)?\s+)?"
             rf"(?:(?:\[errno {number}\]|(?:oserror|{error_type}):)\s*)*"
             rf"(?:(?:the|a|an|its) )?{reason}")
    if len(clauses) == 1:
        # A native exception's filename can identify the destination even
        # when the failure statement itself does not name it.
        match = re.fullmatch(rf"(?P<stage>(?:the )?{failure})(?::\s*|\s+(?:because(?: of)?|due to|caused by|owing to)\s+){cause}", clauses[0])
        if match is None:
            return False
        statement, filename = match["stage"], match["filename"]
    elif len(clauses) == 2:
        if not re.fullmatch(rf"(?:the )?{failure}", clauses[0]):
            return False
        match = re.fullmatch(cause, clauses[1])
        if match is None:
            return False
        statement, filename = clauses[0], match["filename"]
    else:
        return False
    if filename is not None and filename.strip("'\"") != marker:
        return False
    # The full stage/filename grammar above allows only the reserved marker
    # at path positions, so no competing destination can satisfy the match.
    return marker in statement or filename is not None


def _generalization_membership_facts(message):
    """Interpret a complete affirmative claim about the membership field."""
    # Keep the quoted field name, but treat quoted IDs and payloads as opaque.
    quoted = r"""(?:`[^`]*`|'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")"""
    wording = re.sub(quoted, lambda match: (
        "generalizations" if match[0][1:-1].casefold() == "generalizations" else "<quoted>"
    ), message.casefold())
    wording = " ".join(wording.split()).removesuffix(".")
    field = r"(?:the )?(?:field )?(?:generalizations(?: field| container| value)?|membership (?:field|container|array|list))"
    locator = r"(?:<quoted>|[a-z0-9_.-]+)"
    declaration = rf"(?:the )?(?:generalization[- ]?set(?: {locator})?|element {locator})"
    prefix = rf"(?:{declaration}(?:[:,] ?| ))?"
    predicate = rf"{prefix}{field}(?: (?:is|was|has value|is set to) | *[:=] *)"
    actual = (
        rf"{prefix}{field}(?: *: *| )(?:(?:(?:is|was) )?expected (?:to be )?|(?:must|should) be )"
        r"(?:an? )?(?:json )?(?:array|list) *[,;:] *(?:but )?(?:got|found|received) "
    )
    field_description = rf"(?:{declaration} (?:has|contains|is|was) )?(?:an? |the )?"
    non_array = r"(?:non[- ](?:array|list)(?: value)?|object|dict(?:ionary)?|string|str|number|integer|int|float|boolean|bool)"
    claims = {
        "membership_absent": (
            rf"{predicate}(?:absent|missing|omitted|not (?:present|provided|supplied))"
            rf"|{field_description}(?:missing|absent|no) {field}"
        ),
        "membership_null": (
            rf"{predicate}(?:explicitly )?null(?:,? not (?:absent|missing))?"
            rf"|{field_description}(?:explicitly )?null {field}|{actual}null"
        ),
        "membership_non_array": (
            rf"{predicate}(?:an? )?(?:{non_array}|not (?:an? )?(?:json )?(?:array|list))"
            rf"|{field_description}non[- ](?:array|list) {field}"
            rf"|{actual}(?:an? )?{non_array}"
            rf"|{predicate}not null *[,;:] *(?:but )?it (?:is|was) (?:an? )?{non_array}"
        ),
    }
    # Full-claim matching rejects hedges, wider negation, and alternative
    # conditions even when one fragment resembles a supported assertion.
    return {fact for fact, pattern in claims.items() if re.fullmatch(pattern, wording)}


def _unusable_categorizer_facts(message):
    """Read an affirmative unusable-categorizer condition from the native reason.

    Rejects internal-guard wording, bare expectations, negated or hedged claims,
    valid/absent/null categorizer statements, and unrelated subjects.
    """
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|remains (?:unspecified|deferred|outside))\b",
        wording,
    ):
        return set()
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    # Mask literal container payloads so embedded punctuation or ID text cannot spoof prose.
    while re.search(r"\[[^\[\]]*\]", wording):
        wording = re.sub(r"\[[^\[\]]*\]", "<value>", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(r"""(?<!\w)(['"])(categorizer|class|owl[:\s]+class|null)\1""", r"\2", wording)
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    wording = " ".join(wording.split())
    cat_noun = (
        r"\bcategorizer(?:\s+(?:reference|value|field|target|declaration|class))?\b"
        r"(?!\s+(?:recovery|handling|policy|rule|mapping|assertions?|expansion|extension)\b)"
    )
    val = r"(?:\s+(?:<value>|<quoted>|-?\d+(?:\.\d+)?|true|false))?"
    gs_scope = r"(?:\s+(?:of|for|on|in)\s+(?:the\s+)?(?:class\s+)?generalization[- ]?set(?:\s+(?:<quoted>|<value>))?)?"
    cat_subj = rf"{cat_noun}{val}{gs_scope}(?:\s+(?:that|which))?"
    owl_class = r"(?:generated\s+)?(?:local\s+)?(?:owl[:\s]+)?class(?:\s+(?:declaration|resource|element))?"
    ref_noun = r"(?:(?:valid\s+)?(?:class\s+)?reference(?:\s+object)?|(?:json\s+)?object)"
    unusable_adj = r"(?:unusable|invalid|malformed|unresolved|unresolvable|dangling|broken|non[- ]class)"
    absent_adj = r"(?:absent|missing|null|omitted)"
    valid_adj = r"(?:usable|valid|resolved|resolvable|preserved|present)"
    non_class_decl = r"(?:generalization|generalizationset|relation|property|package|literal)"
    non_class_type = rf"(?:string|str|number|integer|int|float|boolean|bool|array|list|{non_class_decl}|datatype|primitive)"
    disqualifiers = (
        rf"(?<!\bnot\s)(?<!\bno\s)\b(?:usable|valid|resolved|preserved)\s+{cat_noun}",
        rf"{cat_subj}\s+(?:is|was)\s+(?:usable|valid|resolved|preserved)\b",
        rf"{cat_subj}\s+(?:is|was)\s+(?:explicitly\s+)?(?<!non-)(?<!non )(?:null|absent|missing|omitted|not\s+(?:present|provided|supplied))\b",
        rf"(?<!non-)(?<!non )\b(?:no|without(?:\s+(?:a|an))?|absent|missing|null)\s+{cat_noun}",
        rf"\b{valid_adj}\s+or\s+(?:{unusable_adj}|{absent_adj})\b",
        rf"\b(?:{unusable_adj}|{absent_adj})\s+or\s+{valid_adj}\b",
        rf"(?:{cat_subj}\s+(?:is|was)\s+(?:(?:an?\s+)?{unusable_adj}\s+or\s+{absent_adj}|{absent_adj}\s+or\s+{unusable_adj})"
        rf"|\b(?:{unusable_adj}\s+or\s+{absent_adj}|{absent_adj}\s+or\s+{unusable_adj})\s+{cat_noun})",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b|\busable\s+or\s+not\b",
        rf"{cat_subj}\s+(?:may|might|could)\s+(?:be|not\s+be|fail)\b",
        rf"\b(?:not|no|never|without|does\s+not\s+have|did\s+not\s+have|has\s+no)\s+"
        rf"(?:(?:a|an|the)\s+)?{unusable_adj}\s+{cat_noun}",
        rf"{cat_subj}\s+(?:is|was)\s+(?:not|neither)\s+(?:unusable|invalid|malformed|unresolved|unresolvable|dangling|broken|a\s+non[- ]class)\b",
    )
    guard_prefix = re.compile(
        r"\b(?:not|no|never|without|neither|cannot|may|might|could|must|should|if|whether|unless|when|whenever)\b[^.!?;]*$"
    )
    active_guard = re.compile(
        r"\b(?:did\s+not|does\s+not|not|never|if|whether|unless|when|whenever|may|might)\b[^.!?;]*$"
    )
    attributive = re.compile(
        rf"(?:^|[:,]\s*|\b(?:has|had|contains?|with|uses?|specifies?|declares?|found|encountered)\s+)"
        rf"(?:(?:a|an|the)\s+)?"
        rf"{unusable_adj}(?:\s+or\s+(?:{unusable_adj}|non[- ]local))?\s+{cat_noun}"
    )
    predicative = re.compile(
        rf"{cat_subj}\s*(?:"
        rf"\s+(?:is|was)\s+(?:(?:an?\s+)?(?:unusable|invalid|malformed|unresolved|unresolvable|dangling|broken"
        rf"|non[- ]class|non[- ]object|(?:supported\s+)?primitive\s+datatype|(?:visual\s+paradigm\s+)?void\b"
        rf"|(?:string|str|number|integer|int|float|boolean|bool|array|list|{non_class_decl})\b)"
        rf"|not\s+(?:usable|valid|resolved|resolvable|(?:a|an)\s+(?:usable\s+)?(?:{ref_noun}|{owl_class}))"
        rf"|(?:a|an)\s+{non_class_type}\b[^.!?;]*\b(?:not|instead\s+of|rather\s+than)\s+(?:a|an)\s+(?:{ref_noun}|{owl_class}))"
        rf"|\s+(?:is|was)\s+not\s+null\s*[,;:]\s*(?:but\s+)?it\s+(?:is|was)\s+(?:an?\s+)?{non_class_type}\b"
        rf"|\s+(?:cannot|could\s+not|does\s+not|did\s+not|fails?\s+to|failed\s+to)\s+"
        rf"(?:be\s+(?:resolved|used)|resolve(?:\s+to\s+(?:a|an)\s+{owl_class})?"
        rf"|(?:supply|provide|produce|yield|generate|map\s+to|identify)\s+(?:a|an)\s+(?:{ref_noun}|{owl_class})"
        rf"|(?:refer|point)\s+to\s+(?:a|an)\s+(?:{ref_noun}|{owl_class})|reference\s+(?:a|an)\s+(?:{ref_noun}|{owl_class}))"
        rf"|\s+(?:has|had)\s+(?:(?:a|an)\s+)?(?:(?:{unusable_adj}(?:\s+or\s+(?:{unusable_adj}|missing))?\s+"
        rf"(?:reference|id|identifier|value|target))|(?:missing(?:\s+or\s+{unusable_adj})?\s+(?:id|identifier))"
        rf"|(?:reference[- ])?type\s+mismatch)\b"
        rf"|\s+(?:reference\s+)?type\s+(?:does|did)\s+not\s+match(?:\s+(?:its|the)\s+(?:declaration|declared\s+type|class))?\b"
        rf"|:\s*reference\s+type\s+does\s+not\s+match\b"
        rf"|\s+(?:resolves?|resolved|points?|pointed|refers?|referred)\s+to\s+"
        rf"(?:(?:a|an)\s+(?:non[- ]class|(?:supported\s+)?primitive\s+datatype|(?:class|datatype)\s+(?:without|lacking)\s+(?:a\s+)?{owl_class}"
        rf"|{non_class_decl})\b|(?:visual\s+paradigm\s+)?void\b"
        rf"|<quoted>(?:,\s*|\s+)not\s+(?:a|an)\s+(?:{ref_noun}|{owl_class}))"
        rf"|\s+(?:has\s+no|lacks|is\s+without|without)\s+(?:a\s+)?{owl_class}"
        rf"|\s+(?:(?:(?:is|was)\s+)?expected\s+(?:to\s+(?:be|resolve\s+to)\s+)?|(?:must|should)\s+(?:be|resolve\s+to|supply)\s+)"
        rf"(?:a|an)\s+(?:{owl_class}|{ref_noun})\s*[,;:]\s*(?:but\s+)?(?:got|found|received|resolved\s+to|is|was)\s+"
        rf"(?!null\b|absent\b|missing\b|omitted\b)\S+"
        rf")"
    )
    active_failure = re.compile(
        rf"\b(?:cannot|could\s+not|unable\s+to|failed\s+to|fails\s+to)\s+(?:resolve|use)\s+(?:the\s+)?{cat_noun}"
    )
    matched = False
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if any(re.search(pattern, clause) for pattern in disqualifiers):
            return set()
        for pattern in (attributive, predicative, active_failure):
            for match in pattern.finditer(clause):
                local_prefix = re.split(r"[:,]|\b(?:and|but|so|yet)\b", clause[:match.start()])[-1]
                guard = active_guard if pattern is active_failure else guard_prefix
                if guard.search(local_prefix):
                    continue
                matched = True
    return {"unusable_categorizer"} if matched else set()


def unusable_categorizer_diagnostic(message: str) -> bool:
    """Return whether a native ERROR reason asserts an unusable-categorizer condition."""
    return bool(_unusable_categorizer_facts(message))


def _inapplicable_relation_categorizer_facts(message):
    """Read an affirmative inapplicable non-null categorizer condition on a relation set.

    Rejects internal-guard wording, bare expectations, negated or hedged claims,
    absent/null/valid categorizer statements, and unrelated subjects.
    """
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|remains (?:unspecified|deferred|outside))\b",
        wording,
    ):
        return set()
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    while re.search(r"\[[^\[\]]*\]", wording):
        wording = re.sub(r"\[[^\[\]]*\]", "<value>", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(r"""(?<!\w)(['"])(categorizer|class|relation|null)\1""", r"\2", wording)
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    wording = " ".join(wording.split())
    cat_noun = (
        r"\bcategorizer(?:\s+(?:reference|value|field|target|declaration|class))?\b"
        r"(?!\s+(?:recovery|handling|policy|rule|mapping|assertions?|expansion|extension|treatment)\b)"
    )
    val = r"(?:\s+(?:<value>|<quoted>|-?\d+(?:\.\d+)?|true|false))?"
    rel_gs = r"(?:relation(?:\s+generalization)?[- ]?set(?:\s+(?:<quoted>|<value>))?)"
    any_gs = r"(?:(?:relation\s+)?generalization[- ]?set(?:\s+(?:<quoted>|<value>))?)"
    gs_scope = rf"(?:\s+(?:of|for|on|in)\s+(?:the\s+)?{any_gs})?"
    cat_subj = rf"{cat_noun}{val}{gs_scope}(?:\s+(?:that|which))?"
    inapplicable_adj = r"(?:inapplicable|disallowed|forbidden|prohibited|unsupported|unusable|invalid)"
    absent_adj = r"(?:absent|missing|null|omitted)"
    valid_adj = r"(?:usable|valid|applicable|allowed|permitted|supported)"
    global_disqualifiers = (
        rf"{cat_subj}\s+(?:is|was)\s+(?:explicitly\s+)?(?<!non-)(?<!non )(?:null|absent|missing|omitted|not\s+(?:present|provided|supplied))\b",
        rf"{cat_subj}\s+(?:is|was)\s+(?:not|neither)\s+(?:inapplicable|disallowed|forbidden|prohibited|unsupported|unusable|invalid|non[- ]null)\b",
        rf"\bnot\s+(?:a|an)\s+(?:{inapplicable_adj}(?:\s+non[- ]null)?|non[- ]null(?:\s+{inapplicable_adj})?)\s+{cat_noun}",
        rf"\b(?:was|were|is|are)\s+not\s+checked\b",
    )
    clause_disqualifiers = (
        rf"(?<!\bnot\s)(?<!\bno\s)(?<!\bin)\b(?:usable|valid|applicable|allowed|permitted|supported)\s+{cat_noun}",
        rf"{cat_subj}\s+(?:is|was)\s+(?:usable|valid|applicable|allowed|permitted|supported)\b",
        rf"(?<!non-)(?<!non )\b(?:no|without(?:\s+(?:a|an))?|absent|missing|null)\s+{cat_noun}",
        rf"\b{valid_adj}\s+or\s+(?:{inapplicable_adj}|{absent_adj})\b",
        rf"\b(?:{inapplicable_adj}|{absent_adj})\s+or\s+{valid_adj}\b",
        rf"(?:{cat_subj}\s+(?:is|was)\s+(?:(?:an?\s+)?{inapplicable_adj}\s+or\s+{absent_adj}|{absent_adj}\s+or\s+{inapplicable_adj})"
        rf"|\b(?:{inapplicable_adj}\s+or\s+{absent_adj}|{absent_adj}\s+or\s+{inapplicable_adj})\s+{cat_noun})",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b|\b(?:applicable|inapplicable)\s+or\s+not\b",
        rf"{cat_subj}\s+(?:may|might|could)\s+(?:be|not\s+be|fail)\b",
        rf"\b(?:not|no|never|without|does\s+not\s+have|did\s+not\s+have|has\s+no)\s+"
        rf"(?:(?:a|an|the)\s+)?(?:{inapplicable_adj}(?:\s+non[- ]null)?|non[- ]null)\s+{cat_noun}",
    )
    guard_prefix = re.compile(
        r"\b(?:not|no|never|without|neither|cannot|may|might|could|must|should|if|whether|unless|when|whenever)\b[^.!?;]*$"
    )
    patterns = (
        re.compile(
            rf"\b{any_gs}\s+(?:has|had|contains?|with|uses?|specifies?|declares?|found|encountered)\s+"
            rf"(?:(?:a|an|the)\s+)?(?:present,?\s+)?(?:{inapplicable_adj}(?:\s+non[- ]null)?|non[- ]null\s+{inapplicable_adj})\s+{cat_noun}"
        ),
        re.compile(
            rf"(?:^|[:,]\s*)\s*(?:(?:a|an|the)\s+)?(?:present,?\s+)?(?:{inapplicable_adj}(?:\s+non[- ]null)?|non[- ]null\s+{inapplicable_adj})\s+{cat_noun}"
            rf"(?:\s+(?:<value>|<quoted>))?\s+(?:on|for|in)\s+(?:the\s+)?{any_gs}"
        ),
        re.compile(
            rf"\b{rel_gs}\s+(?:has|had|contains?|with|uses?|specifies?|declares?|found|encountered)\s+"
            rf"(?:(?:a|an|the)\s+)?(?:present,?\s+)?non[- ]null\s+{cat_noun}"
        ),
        re.compile(
            rf"(?:^|[:,]\s*)\s*(?:(?:a|an|the)\s+)?(?:present,?\s+)?non[- ]null\s+{cat_noun}"
            rf"(?:\s+(?:<value>|<quoted>))?\s+(?:on|for|in)\s+(?:the\s+)?{rel_gs}"
        ),
        re.compile(
            rf"{cat_noun}{val}\s+(?:of|for|on|in)\s+(?:the\s+)?{any_gs}(?:\s+(?:that|which))?\s+"
            rf"(?:is|was)\s+(?:(?:an?\s+)?{inapplicable_adj}|not\s+(?:applicable|allowed|permitted|supported))"
        ),
        re.compile(
            rf"\b{rel_gs}(?:\s+(?:that|which))?(?:\s+is\s+(?:a\s+)?{rel_gs})?\s+(?:and\s+)?(?:cannot|must\s+not|may\s+not|does\s+not|do\s+not)\s+"
            rf"(?:have|use|specify|declare|support|allow|accept)\s+(?:(?:a|an)\s+)?(?:non[- ]null\s+)?{cat_noun}"
        ),
    )
    if any(re.search(pattern, wording) for pattern in global_disqualifiers):
        return set()
    matched = False
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if any(re.search(pattern, clause) for pattern in clause_disqualifiers):
            continue
        for pattern in patterns:
            for match in pattern.finditer(clause):
                local_prefix = re.split(r"[:,]|\b(?:and|but|so|yet)\b", clause[:match.start()])[-1]
                if guard_prefix.search(local_prefix):
                    continue
                matched = True
    return {"inapplicable_relation_categorizer"} if matched else set()


def inapplicable_relation_categorizer_diagnostic(message: str) -> bool:
    """Return whether a native ERROR reason asserts an inapplicable non-null categorizer on a relation set."""
    return bool(_inapplicable_relation_categorizer_facts(message))


def _unresolved_attribute_type_facts(message: str) -> set[str]:
    """Read affirmative unresolved/unavailable attribute value-type ERROR wording."""
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|remains (?:unspecified|deferred|outside))\b",
        wording,
    ):
        return set()
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    wording = " ".join(wording.split())
    disqualifiers = (
        r"\b(?:is|was|can be|could be|has been)\s+resolved\b",
        r"\bnot\s+(?:unresolved|missing|unavailable|invalid)\b",
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\battribute\b",
        r"\b(?:may|might|could)\s+(?:be|fail)\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return set()
    attr_type = r"\battribute(?:\s+(?:<value>|<quoted>))?(?:\s+(?:value[- ]type|propertytype|target(?:\s+class)?))?(?:\s+reference)?(?:\s+(?:<value>|<quoted>))?"
    patterns = (
        re.compile(rf"{attr_type}\s+(?:cannot\s+be\s+resolved|could\s+not\s+be\s+resolved|is\s+unresolved|was\s+unresolved)\b"),
        re.compile(rf"{attr_type}\s+(?:resolves\s+to\s+no|has\s+no|lacks(?:\s+a)?)\s+(?:generated\s+)?(?:local\s+)?(?:owl:)?class\b"),
        re.compile(rf"\bunresolved\s+attribute\s+(?:value[- ]type|propertytype|target(?:\s+class)?)(?:\s+reference)?\b"),
    )
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if any(pattern.search(clause) for pattern in patterns):
            return {"unresolved_attribute_type"}
    return set()


def unresolved_attribute_type_diagnostic(message: str) -> bool:
    """Return whether a native ERROR reason asserts an unresolved/unavailable attribute target type."""
    return bool(_unresolved_attribute_type_facts(message))


_DIAGNOSTIC_ID_TOKEN = r"""(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"|`[^`]+`|[\w-]+)"""


def _diagnostic_identifier(token: str) -> str:
    """Read a source ID without case folding or discarding quoted content."""
    if token.startswith(("'", '"')):
        try:
            return literal_eval(token)
        except (SyntaxError, ValueError):
            return token[1:-1]
    return token.removeprefix("`").removesuffix("`")


def _absent_attribute_property_type_claim(message: str):
    """Return an affirmative claim match, retaining its optional explicit subject."""
    wording = message.strip().removesuffix(".")
    attribute = rf"(?:class )?attribute(?: (?P<subject>{_DIAGNOSTIC_ID_TOKEN}))?"
    field = r"(?:the )?(?:propertytype|'propertytype'|\"propertytype\"|`propertytype`)(?: field| carrier)?"
    absent = r"(?:absent|missing|not (?:present|provided|supplied))"
    for pattern in (
        rf"{attribute} (?:has no {field}|lacks (?:a )?(?:required )?{field}|has (?:an? )?(?:absent|missing) {field}|(?:is missing|is lacking) (?:a |the )?(?:required )?{field}|{field} (?:is|was) {absent})",
        rf"(?:absent|missing) {field} (?:on|for|in) {attribute}",
        rf"{field} (?:is|was) {absent} (?:on|for|in) {attribute}",
    ):
        match = re.fullmatch(pattern, wording, re.IGNORECASE)
        if match:
            return match
    return None


def absent_attribute_property_type_diagnostic(message: str) -> bool:
    """Read an affirmative claim of an absent attribute propertyType field."""
    return _absent_attribute_property_type_claim(message) is not None


def absent_attribute_property_type_error(event, identifier):
    """Check the actual source locator, severity and provisional error meaning."""
    stable_codes = {
        "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
        "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY",
    }
    # Observed display text combines native reason and effect; only the
    # native reason establishes the condition and its explicit subject.
    claim = _absent_attribute_property_type_claim(getattr(event.raw, "message", event.message))
    subject = claim.group("subject") if claim else None
    return (claim is not None and (subject is None or _diagnostic_identifier(subject) == identifier)
            and event.severity == "ERROR" and bool(event.code) and event.code not in stable_codes
            and identifier in event.identified_sources
            and "absent_attribute_property_type" in event.facts)


def unresolved_property_reference_between(event, referencing, field, referenced):
    """Read direction from the reported reference, not the order or count of locators.

    Native unresolved-reference reasons identify the field and reference value.
    The source locator identifies the referencing property; an explicit subject
    in the reason must agree with it. A target locator may also be present.
    """
    if (event.severity != "ERROR" or event.kind != "unresolved_property_reference"
            or referencing not in event.identified_sources):
        return False
    # IDs are opaque, not word tokens: punctuation can belong to the ID.
    # Consume the entire value up to the whitespace separating it from the
    # predicate. Native KeyError detail, when present, is a quoted string.
    quoted = r"""(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")"""
    token = rf"(?:{quoted}|`[^`]+`|[^\s'\"`]+)"
    unresolved = (r"(?:is|was) unresolved|(?:cannot|could not) be resolved|"
                  r"(?:cannot|could not) supply a property expression|"
                  r"does not resolve to a property expression")
    reason = getattr(event.raw, "message", event.message).strip().removesuffix(".")
    match = re.fullmatch(
        rf"(?:property|attribute)(?: (?P<subject>{token}))? "
        rf"{re.escape(field)} reference(?: (?:to|targeting))? "
        rf"(?P<target>\{{.*\}}|{token}) (?:{unresolved})(?:: {quoted})?",
        reason, re.IGNORECASE,
    )
    if not match:
        return False
    subject = match.group("subject")
    if subject is not None and _diagnostic_identifier(subject) != referencing:
        return False
    target = match.group("target")
    if target.startswith("{"):
        try:
            reference = literal_eval(target)
        except (SyntaxError, ValueError):
            return False
        return isinstance(reference, dict) and reference.get("id") == referenced
    return _diagnostic_identifier(target) == referenced


def _mixed_hierarchy_claim(message):
    """Read an affirmative mixed-declaration error, retaining its named subject."""
    token = r"""(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"|`[^`]+`|[^\s'\"`]+)"""
    subject = rf"(?P<construct>generalization(?:[ -]?set)?)(?: (?P<identifier>{token}))??"
    kinds = r"(?:(?:a )?class(?:es)? (?:and|to|with) (?:a )?relations?|(?:a )?relations? (?:and|to|with) (?:a )?class(?:es)?|class\s*/\s*relation|relation\s*/\s*class)"
    members = r"(?: endpoint(?:s| kinds)?| member(?:s| endpoints|ship)?| classifier(?:s| kinds| types)?| declaration(?:s| kinds| types)?| generalizations?)?"
    reason = message.strip().removesuffix(".")
    for pattern in (
        rf"{subject} (?:connects|mixes|combines|contains|has|groups) (?:both |mixed )?(?:resolved )?{kinds}{members}",
        rf"{subject} (?:has|contains|establishes) (?:a )?mixture of {kinds}{members}",
        rf"mixed {kinds} {subject}(?: membership| endpoints)?",
        rf"mixed {kinds} (?:membership|endpoints) (?:in|on|of) {subject}",
    ):
        match = re.fullmatch(pattern, reason, re.IGNORECASE)
        if match:
            return match
    return None


def _independent_hierarchy_claim(message):
    """Read an asserted arity error or unresolved general endpoint, not merely failed output."""
    token = r"""(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"|`[^`]+`|[^\s'\"`]+)"""
    relation = rf"(?:non[- ]?instantiation )?relation(?: (?P<identifier>{token}))??"
    generalization = rf"(?:relation )?generalization(?: (?P<identifier>{token}))??"
    reason = message.strip().removesuffix(".")
    patterns = (
        ("nonbinary_relation", rf"{relation} (?:has|contains) (?:a |an )?(?:non[- ]?binary properties(?: array| list| container)?(?: \(length 0, expected 2\))?|empty properties (?:array|list)|(?:0|zero) (?:association )?ends)"),
        ("nonbinary_relation", rf"{relation} (?:properties(?: array| list)? (?:is|was|are|were) (?:non[- ]?binary|empty))"),
        ("unresolved_general_reference", rf"{generalization} lacks both generated primary properties: general: ['\"]Unresolved source reference['\"]"),
        ("unresolved_general_reference", rf"{generalization} has (?:an? )?unresolved (?:general (?:endpoint )?|classifier |endpoint )?reference(?: (?:to )?(?P<target>{token}))?"),
        ("unresolved_general_reference", rf"{generalization} has (?:an? )?invalid or unresolved (?:general (?:endpoint )?|classifier |endpoint )?reference: ['\"]Unresolved source reference['\"]"),
        ("unresolved_general_reference", rf"{generalization} (?:general (?:endpoint )?reference|reference to (?:its )?general endpoint)(?: (?:to )?(?P<target>{token}))? (?:is unresolved|cannot be resolved|could not be resolved)"),
        ("unavailable_relation_expression", rf"{generalization} lacks both generated primary properties"),
    )
    for condition, pattern in patterns:
        match = re.fullmatch(pattern, reason, re.IGNORECASE)
        if match:
            return condition, match
    return None


def _hierarchy_condition_claims(message):
    """Read separate affirmative claims, including explicitly consolidated diagnostics.

    Try the complete reason first. A consolidated reason can contain separate
    sentence/semicolon-delimited claims; never split punctuation inside a
    quoted identifier or exception detail. Every clause must be recognized, so
    a conditional, negated or contradictory fragment cannot supply evidence.
    """
    def read(clause):
        mixed = _mixed_hierarchy_claim(clause)
        if mixed:
            return ("mixed_set" if mixed.group("construct").casefold().endswith("set") else "mixed_edge", mixed)
        return _independent_hierarchy_claim(clause)

    single = read(message)
    if single:
        return (single,)
    clauses = []
    start = 0
    for match in re.finditer(r"""'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*"|`[^`]+`|[.;](?=\s)""", message):
        if match.group() in {".", ";"}:
            clauses.append(message[start:match.start()].strip())
            start = match.end()
    clauses.append(message[start:].strip())
    claims = tuple(read(clause) for clause in clauses)
    return claims if all(claims) else ()


def hierarchy_condition_error(event, condition, identifier, *, reference=None):
    """Require affirmative condition and actual locator; permit a shared event for distinct claims."""
    if (event.severity != "ERROR" or identifier not in event.identified_sources
            or not event.code or event.code in {
                "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
                "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY",
            }):
        return False
    for actual, claim in _hierarchy_condition_claims(getattr(event.raw, "message", event.message)):
        if actual != condition:
            continue
        subject = claim.group("identifier")
        target = claim.groupdict().get("target")
        if subject is None:
            # A subjectless clause may use the native source context, but
            # multiple candidate subjects of the same type are ambiguous.
            subject_type = {"mixed_set": "GeneralizationSet", "mixed_edge": "Generalization",
                            "nonbinary_relation": "Relation", "unresolved_general_reference": "Generalization",
                            "unavailable_relation_expression": "Generalization"}[actual]
            candidates = {source.identifier for source in getattr(event.raw, "sources", ())
                          if source.element_type in {None, subject_type}}
            if candidates != {identifier}:
                continue
        elif _diagnostic_identifier(subject) != identifier:
            continue
        if target is None or _diagnostic_identifier(target) == reference:
            return True
    return False


def mixed_hierarchy_error(event, identifier, *, is_set=False):
    """Require observed structural meaning and source identity, not a provisional code."""
    return hierarchy_condition_error(event, "mixed_set" if is_set else "mixed_edge", identifier)


def _nonclassifier_hierarchy_claim(message):
    """Read a structural endpoint-kind error independently of its provisional code."""
    subject = rf"generalization(?: (?P<identifier>{_DIAGNOSTIC_ID_TOKEN}))?"
    reason = message.strip().removesuffix(".")
    for pattern in (
        rf"{subject} (?:has|contains) (?:an? )?(?:non-classifier|nonclassifier) endpoint(?: type| kind)?",
        rf"{subject} (?:has|contains) (?:an? )?(?:invalid|unsupported) endpoint (?:type|kind)(?: (?:Property|'Property'|\"Property\"))?",
        rf"{subject} (?:has|contains) (?:an? )?endpoint (?:that is|which is|of type Property, which is) not (?:a )?Class or (?:a )?Relation",
        rf"{subject} connects (?:a )?(?:Class|Relation) (?:to|and|with) (?:a )?Property",
        rf"{subject} connects (?:a )?Property (?:to|and|with) (?:a )?(?:Class|Relation)",
    ):
        match = re.fullmatch(pattern, reason, re.IGNORECASE)
        if match:
            return match
    return None


def nonclassifier_hierarchy_error(event, identifier):
    claim = _nonclassifier_hierarchy_claim(getattr(event.raw, "message", event.message))
    if not claim or event.severity != "ERROR" or identifier not in event.identified_sources:
        return False
    subject = claim.group("identifier")
    return ((subject is None or _diagnostic_identifier(subject) == identifier)
            and bool(event.code) and event.code not in {
                "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
                "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY",
            })


def _attribute_owner_without_local_class_facts(message: str, effect: str = "") -> set[str]:
    """Read affirmative ERROR wording for an attribute owned by a Class without a local owl:Class."""
    combined = f"{message} {effect}".strip()
    wording = combined.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|remains (?:unspecified|deferred|outside))\b",
        wording,
    ):
        return set()
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    wording = " ".join(wording.split())
    disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\b(?:attribute|owner|owning|class|primitive|void)\b",
        r"\b(?:may|might|could)\s+(?:be|have|lack|fail)\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return set()
    owl_class = r"(?:generated\s+)?(?:local\s+)?(?:owl[:\s]+)?class(?:\s+(?:declaration|resource|element|representation))?"
    owner_noun = r"(?:owning\s+(?:class|classifier|datatype)|owner(?:\s+(?:class|classifier|datatype))?)"
    clause_disqualifiers = (
        r"\b(?:value[- ]type|propertytype|target(?:\s+class)?|categorizer|generalization)\b",
        r"\brelation\b[^.!?;]*\b(?:source|target)\b",
        r"\b(?:is|was|can be|could be|has been)\s+(?:valid|usable|resolved|supported)\b",
        r"\bnot\s+(?:without|lacking|missing|invalid|unusable|incompatible)\b",
        r"\bdoes\s+not\s+lack\b",
        rf"(?<!not )(?<!cannot )\b(?:has|generates?|supplies?|provides?)\s+(?:a|an)\s+{owl_class}\b",
    )
    missing_class = rf"(?:has\s+no|lacks(?:\s+a)?|is\s+without|without|missing(?:\s+a)?|does\s+not\s+(?:have|generate)|cannot\s+(?:supply|provide|generate))\s+(?:a\s+)?{owl_class}"
    patterns = (
        re.compile(rf"\battribute\b[^.!?;]*\b{owner_noun}\b[^.!?;]*\b{missing_class}\b"),
        re.compile(rf"\b{owner_noun}\b[^.!?;]*\battribute\b[^.!?;]*\b{missing_class}\b"),
        re.compile(rf"\battribute\b[^.!?;]*\bowned\s+by\b[^.!?;]*\b{missing_class}\b"),
    )
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if any(re.search(pattern, clause) for pattern in clause_disqualifiers):
            continue
        if any(pattern.search(clause) for pattern in patterns):
            return {"attribute_owner_without_local_class"}
    return set()


def attribute_owner_without_local_class_diagnostic(message: str, effect: str = "") -> bool:
    """Return whether a native ERROR asserts an attribute owner lacks a generated local owl:Class."""
    return bool(_attribute_owner_without_local_class_facts(message, effect))


def _normalize_diagnostic_clauses(message: str) -> tuple[str, list[str]]:
    """Normalize prose into lowercase clauses, rejecting internal/deferred guard wording."""
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|remains (?:unspecified|deferred|outside))\b",
        wording,
    ):
        return "", []
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(r"""(?<!\w)(['"])(void)\1""", r"\2", wording)
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    wording = " ".join(wording.split())
    disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\b(?:relation|property|generalization|source|target|void|stereotype)\b",
        r"\b(?:may|might|could)\s+(?:be|fail|conflict)\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return "", []
    clauses = [clause.strip() for clause in re.split(r"[.!?;]+", wording) if clause.strip()]
    return wording, clauses


def _rd02_datatype_relation_facts(severity: str, message: str, effect: str = "") -> tuple[str | None, set[str]]:
    """Read affirmative RD-02 datatype-valued relation compatibility/warning conditions."""
    combined = f"{message} {effect}".strip()
    _, clauses = _normalize_diagnostic_clauses(combined)
    if not clauses:
        return None, set()
    facts: set[str] = set()
    kind: str | None = None
    datatype_prop = r"(?:owl:)?datatype[- ]?propert(?:y|ies)|datatype[- ]valued(?: ordinary)?(?: binary)? relation"
    object_prop = r"(?:owl:)?object[- ]?propert(?:y|ies)"
    owl_class = r"(?:generated\s+)?(?:local\s+)?(?:owl[:\s]+)?class(?:\s+(?:declaration|resource|element|representation))?"

    if severity == "ERROR":
        void_patterns = (
            re.compile(r"\b(?:relation|target(?:s|ing|ed)?(?: end| endpoint)?)\b[^.!?;]*\bvoid\b[^.!?;]*\b(?:no (?:registered )?datatype|no mapping|unsupported|cannot (?:generate|map)|not mapped|lacks|has no)\b"),
            re.compile(r"\bvoid\b[^.!?;]*\b(?:target(?:s|ing|ed)?|endpoint|relation)\b[^.!?;]*\b(?:no (?:registered )?datatype|no mapping|unsupported|cannot|lacks|has no)\b"),
        )
        source_patterns = (
            re.compile(rf"\bsource\b[^.!?;]*\b(?:no|lacks|without)\s+{owl_class}"),
            re.compile(rf"\bsource\b[^.!?;]*\b(?:primitive|void)\b[^.!?;]*\b(?:no|lacks|without|cannot)\b"),
            re.compile(rf"\b(?:primitive|void)\s+(?:datatype\s+)?source\b[^.!?;]*\b(?:cannot|rejected|unsupported|no\s+{owl_class}|lacks)\b"),
        )
        stereotype_names = r"(?:componentof|memberof|subcollectionof|subquantityof|characterization|mediation|participational|externaldependence)"
        stereo_patterns = (
            re.compile(rf"\bstereotype\b[^.!?;]*(?:{stereotype_names})?[^.!?;]*\b(?:incompatible|requires\s+(?:an?\s+)?{object_prop}|not compatible|cannot be used|rejected)\b[^.!?;]*(?:{datatype_prop})?"),
            re.compile(rf"\b{stereotype_names}\b[^.!?;]*\b(?:{datatype_prop})\b[^.!?;]*\b(?:incompatible|requires\s+(?:an?\s+)?{object_prop}|not compatible|cannot|rejected)\b"),
            re.compile(rf"\b(?:{datatype_prop})\b[^.!?;]*\b(?:stereotype|{stereotype_names})\b[^.!?;]*\b(?:incompatible|requires\s+(?:an?\s+)?{object_prop}|not compatible|cannot|rejected)\b"),
        )
        chain_patterns = (
            re.compile(rf"\b(?:material[- ]property[- ]chain|material chain|property chain)\b[^.!?;]*\b(?:requires\s+(?:an?\s+)?{object_prop}|incompatible|conflicts?)\b[^.!?;]*(?:{datatype_prop})?"),
            re.compile(rf"\b(?:{datatype_prop})\b[^.!?;]*(?:\b(?:incompatible|conflicts?)\b[^.!?;]*\b(?:material[- ]property[- ]chain|material chain|property chain)\b|\b(?:material[- ]property[- ]chain|material chain|property chain)\b[^.!?;]*\b(?:incompatible|requires\s+(?:an?\s+)?{object_prop}|conflicts?|cannot)\b)"),
        )
        comparative_patterns = (
            re.compile(rf"\b(?:comparative(?:[-– ]quality)? derivation|comparative relation)\b[^.!?;]*\b(?:requires\s+(?:an?\s+)?{object_prop}|incompatible|conflicts?)\b[^.!?;]*(?:{datatype_prop})?"),
            re.compile(rf"\b(?:{datatype_prop})\b[^.!?;]*(?:\b(?:incompatible|conflicts?)\b[^.!?;]*\b(?:comparative(?:[-– ]quality)? derivation)\b|\b(?:comparative(?:[-– ]quality)? derivation)\b[^.!?;]*\b(?:incompatible|requires\s+(?:an?\s+)?{object_prop}|conflicts?|cannot)\b)"),
        )
        mult_patterns = (
            re.compile(rf"\bsource(?:[- ]end)?\s+(?:multiplicit(?:y|ies)|cardinalit(?:y|ies)|bounds?|constraints?)\b[^.!?;]*\b(?:inverse|cannot|incompatible|requires\s+an?\s+(?:unavailable\s+)?inverse|no inverse)\b"),
            re.compile(rf"\b(?:unavailable|no)\s+inverse(?:\s+datatype\s+property)?\b[^.!?;]*\bsource(?:[- ]end)?\s+(?:multiplicit(?:y|ies)|cardinalit(?:y|ies)|bounds?|constraints?)\b"),
            re.compile(rf"\b(?:{datatype_prop})\b[^.!?;]*\bsource(?:[- ]end)?\s+(?:multiplicit(?:y|ies)|cardinalit(?:y|ies)|bounds?)\b[^.!?;]*\b(?:no inverse|unavailable|cannot|incompatible)\b"),
        )
        for clause in clauses:
            if not re.search(r"\bnot\s+(?:incompatible|unsupported|rejected|missing)\b", clause):
                if any(p.search(clause) for p in void_patterns) and not re.search(r"^\s*attribute\b", clause):
                    facts.add("void_relation_target")
                    kind = kind or "datatype_relation_incompatibility"
                if any(p.search(clause) for p in source_patterns):
                    facts.add("non_class_relation_source")
                    kind = kind or "failed_relation"
                if any(p.search(clause) for p in stereo_patterns) and (
                        "stereotype" in clause or re.search(stereotype_names, clause)):
                    if "datatype" in clause or "primitive" in clause:
                        facts.add("incompatible_datatype_relation_stereotype")
                        kind = kind or "datatype_relation_incompatibility"
                if any(p.search(clause) for p in chain_patterns) and (
                        "datatype" in clause or "primitive" in clause):
                    facts.add("incompatible_material_chain")
                    kind = kind or "datatype_relation_incompatibility"
                if any(p.search(clause) for p in comparative_patterns) and (
                        "datatype" in clause or "primitive" in clause):
                    facts.add("incompatible_comparative_derivation")
                    kind = kind or "datatype_relation_incompatibility"
                if any(p.search(clause) for p in mult_patterns):
                    facts.add("incompatible_source_multiplicity")
                    kind = kind or "datatype_relation_incompatibility"
    elif severity == "WARNING":
        role_patterns = (
            re.compile(r"\bsource(?:[- ]end)?\s+role(?:\s+name)?\b[^.!?;]*\b(?:cannot be represented|not represented|unrepresentable|omitted|no inverse|without an inverse)\b"),
            re.compile(r"\b(?:cannot represent|omitted|unrepresentable)\b[^.!?;]*\bsource(?:[- ]end)?\s+role(?:\s+name)?\b"),
        )
        for clause in clauses:
            if not re.search(r"\b(?:is|was)\s+represented\b", clause) and any(p.search(clause) for p in role_patterns):
                facts.add("unrepresentable_source_role")
                kind = kind or "unrepresentable_source_role"
    return kind, facts


def _rd02_mixed_kind_facts(severity: str, message: str, effect: str = "") -> tuple[str | None, set[str]]:
    """Read affirmative RD-02 DK-PROP-03 and DK-REL-14/15 mixed-kind / unavailable-inverse ERRORs."""
    if severity != "ERROR":
        return None, set()
    combined = f"{message} {effect}".strip()
    _, clauses = _normalize_diagnostic_clauses(combined)
    if not clauses:
        return None, set()
    facts: set[str] = set()
    kind: str | None = None
    mixed_cue = (
        r"(?:mix(?:ed|es|ing)\s+(?:owl\s+)?(?:object(?:/|\s+and\s+|\s+or\s+)data(?:type)?|property[- ]kind)"
        r"|cross[- ]kind"
        r"|(?:owl:)?object[- ]?propert(?:y|ies)\b[^.!?;]*\b(?:and|with|to|from|cannot\s+(?:subset|redefine|specialize|be\s+disjoint\s+with))\b[^.!?;]*\b(?:owl:)?datatype[- ]?propert(?:y|ies)"
        r"|(?:owl:)?datatype[- ]?propert(?:y|ies)\b[^.!?;]*\b(?:and|with|to|from|cannot\s+(?:subset|redefine|specialize|be\s+disjoint\s+with))\b[^.!?;]*\b(?:owl:)?object[- ]?propert(?:y|ies)"
        r"|property[- ]kind\s+incompatibilit(?:y|ies)"
        r"|incompatible\s+property\s+kinds?)"
    )
    unavail_inv_patterns = (
        re.compile(r"\b(?:subsettedproperties|redefinedproperties|subsetting|redefinition|property (?:reference|inclusion))\b[^.!?;]*\b(?:no|unavailable|lacks|has no|without)\b[^.!?;]*\binverse\b[^.!?;]*\bdatatype\b"),
        re.compile(r"\b(?:subsettedproperties|redefinedproperties|subsetting|redefinition|property (?:reference|inclusion))\b[^.!?;]*\binverse\b[^.!?;]*\bdatatype\b[^.!?;]*\b(?:no|unavailable|lacks|has no|cannot)\b"),
        re.compile(r"\b(?:datatype[- ]?propert(?:y|ies)|datatype[- ]valued relation)\b[^.!?;]*\b(?:no|lacks|has no|without)\b[^.!?;]*\binverse\b[^.!?;]*(?:subset|redefin|reference|inclusion|source(?:[- ]association)? end)"),
        re.compile(r"\bsource(?:[- ]association)? end\b[^.!?;]*\bdatatype\b[^.!?;]*\b(?:no|unavailable|lacks|has no)\b[^.!?;]*\binverse\b"),
    )
    for clause in clauses:
        if re.search(r"\bnot\s+(?:mixed|incompatible|cross[- ]kind)\b", clause):
            continue
        if any(p.search(clause) for p in unavail_inv_patterns):
            facts.add("unavailable_datatype_inverse_reference")
            kind = kind or "property_inclusion_incompatibility"
        if re.search(mixed_cue, clause):
            if re.search(r"\b(?:subset(?:ting|tedproperties)?|redefin(?:ing|ition|edproperties)?|property (?:reference|inclusion)|inclusion)\b", clause):
                facts.add("mixed_property_kind_inclusion")
                kind = kind or "property_inclusion_incompatibility"
            if re.search(r"\b(?:disjoint|disjointness|generalization[- ]set)\b", clause):
                facts.add("mixed_property_kind_disjointness")
                kind = kind or "mixed_property_kind_disjointness"
            if re.search(r"\b(?:generalization|subproperty)\b", clause) and not re.search(
                    r"\b(?:generalization[- ]set|disjoint|disjointness)\b", clause):
                facts.add("mixed_property_kind_generalization")
                kind = kind or "failed_relation_generalization"
    return kind, facts


def rd02_relation_diagnostic(severity: str, message: str, effect: str = "") -> frozenset[str]:
    """Return recognized RD-02 datatype-relation / mixed-kind semantic facts for harness checks."""
    _, rel_facts = _rd02_datatype_relation_facts(severity, message, effect)
    _, mixed_facts = _rd02_mixed_kind_facts(severity, message, effect)
    return frozenset(rel_facts | mixed_facts)


def _relation_properties_container_facts(message: str) -> set[str]:
    """Read affirmative RD-02 Relation.properties container/arity ERROR wording."""
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|outside this increment|remains (?:unspecified|deferred|outside))\b",
        wording,
    ):
        return set()
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    wording = re.sub(r"\bproperties\[\d+\]", "properties entry", wording)
    while re.search(r"\[[^\[\]]*\]", wording):
        wording = re.sub(r"\[[^\[\]]*\]", "<value>", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(r"""(?<!\w)(['"])(properties|property|relation|null|instantiation)\1""", r"\2", wording)
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    wording = " ".join(wording.split())

    disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\b(?:relation|association|properties|end|ends|arity)\b",
        r"\b(?:may|might|could)\s+(?:be|have|contain|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\b(?:absent|missing)\s+or\s+null\b|\bnull\s+or\s+(?:absent|missing)\b",
        r"\b(?:missing|absent|null)\s+or\s+(?:not\s+(?:an?\s+)?(?:json\s+)?array|non[- ]?array|malformed|non[- ]?binary)\b",
        r"\b(?:non[- ]?binary|malformed)\s+or\s+(?:absent|missing|null|non[- ]?array)\b",
        r"\bbinary\s+or\s+non[- ]?binary\b|\bvalid\s+or\s+(?:invalid|malformed|non[- ]?binary)\b",
        r"\bnot\s+(?:absent|missing|malformed|non[- ]?binary|non[- ]?array|invalid)\b",
        r"\b(?:generalizations|generalization[- ]?set|literals|categorizer|package\.contents|class\.properties)\b",
        r"^\s*(?:class|package|attribute|enumeration)\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return set()
    if not re.search(r"\b(?:relation|association)\b", wording):
        return set()

    prop_noun = r"(?:properties(?:\s+(?:field|container|array|list|value|entry|entries))?)"
    rel_scope = r"(?:\s+(?:on|of|for|in)\s+(?:the\s+)?(?:(?:non[- ]?instantiation|instantiation)\s+)?(?:relation|association)(?:\s+(?:<quoted>|<value>))?)?"
    non_array_type = r"(?:non[- ]?array(?:\s+(?:value|type))?|object|dict(?:ionary)?|string|str|int(?:eger)?|number|float|bool(?:ean)?)"
    absent_patterns = (
        re.compile(rf"\b{prop_noun}{rel_scope}\s+(?:is|was)\s+(?:absent|missing|omitted|not\s+(?:present|supplied|provided))\b"),
        re.compile(rf"\b(?:missing|absent|omitted|no)\s+(?:(?:its|their|a|an|the|required)\s+)?{prop_noun}\b"),
        re.compile(rf"\b(?:does\s+not|did\s+not)\s+(?:have|contain|supply|provide)\s+(?:(?:a|an|the|its|their|required)\s+)?{prop_noun}\b"),
        re.compile(rf"\b(?:lacks|is\s+without)\s+(?:(?:a|an|the|its|their|required)\s+)?{prop_noun}\b"),
    )
    null_patterns = (
        re.compile(rf"(?<!\bnot\s)\b{prop_noun}{rel_scope}\s+(?:is|was)\s+(?:explicitly\s+)?(?:null|none)\b"),
        re.compile(rf"(?<!\bnot\s)\b(?:explicitly\s+)?null\s+{prop_noun}\b"),
        re.compile(rf"\b{prop_noun}{rel_scope}[^.!?;]*(?:expected|must\s+be|should\s+be)\s+(?:a\s+)?(?:json\s+)?(?:array|list)\s*[,;:]\s*(?:but\s+)?(?:got|found|received|not\b[^.!?;]*)\s+(?:null|none|nonetype)\b"),
    )
    non_array_patterns = (
        re.compile(rf"\b{prop_noun}{rel_scope}\s+(?:is|was)\s+(?:(?:a|an)\s+)?(?:{non_array_type}|not\s+(?:a|an)\s+(?:json\s+)?(?:array|list))\b"),
        re.compile(rf"\b(?:has|had|contains|with)\s+(?:(?:a|an)\s+)?non[- ]?array\s+{prop_noun}\b"),
        re.compile(rf"\bnon[- ]?array\s+{prop_noun}\b"),
        re.compile(rf"\b{prop_noun}{rel_scope}[^.!?;]*(?:expected|must\s+be|should\s+be)\s+(?:a|an)\s+(?:json\s+)?(?:array|list)\s*[,;:]\s*(?:(?:but\s+)?(?:got|found|received)|not)\s+(?:type\s+)?(?:(?:a|an)\s+)?(?:(?:{non_array_type}|-?\d+(?:\.\d+)?|true|false)\b|<quoted>|<value>)"),
        re.compile(rf"\b{prop_noun}{rel_scope}\s+(?:is|was)\s+not\s+null\s*[,;:]\s*(?:but\s+)?it\s+(?:is|was)\s+(?:(?:a|an)\s+)?{non_array_type}\b"),
    )
    malformed_entry_patterns = (
        re.compile(rf"\b(?:properties|association[- ]?ends?)\b[^.!?;]*\b(?:contains?|has|had|with|entry|entries|item|items|element|elements)\b[^.!?;]*\b(?:non[- ]?object|non[- ]?property|not\s+(?:a|an)\s+(?:json\s+)?object|not\s+(?:a|an)\s+property(?:\s+object)?|malformed\s+(?:entry|entries|item|element)|has\s+(?:invalid\s+)?type\s+(?!property\b)\S+)\b"),
        re.compile(rf"\b(?:non[- ]?object|non[- ]?property)\b[^.!?;]*\b(?:entry|entries|item|items|element|elements)\b[^.!?;]*\b(?:in|inside|of|at)\s+(?:the\s+)?(?:relation\s+(?:<quoted>\s+)?)?{prop_noun}\b"),
        re.compile(rf"\bproperties\s+entry\b[^.!?;]*\b(?:must\s+be|should\s+be|expected)\s+(?:a\s+)?(?:property\s+object|json\s+object)\s*[,;:]\s*(?:but\s+)?(?:got|found|received)\s+(?:(?:null|none|{non_array_type}|array|list)\b|<quoted>|<value>)"),
        re.compile(rf"\bproperties\s+entry\b[^.!?;]*\b(?:is\s+not\s+(?:a|an)\s+(?:json\s+)?object|not\s+(?:a|an)\s+property(?:\s+object)?|is\s+(?:null|none)|has\s+(?:invalid\s+)?type\s+(?!property\b)\S+)\b"),
    )
    end_or_entry = r"(?:(?:association\s+)?ends?|entries|items|elements)"
    non_binary_patterns = (
        re.compile(r"\b(?:non[- ]?binary|unary|n[- ]?ary)\s+(?:relation|association|properties(?:\s+array)?|arity)\b"),
        re.compile(rf"\b(?:relation|association)\b[^.!?;]*\b(?:is|has)\s+(?:(?:a|an)\s+)?(?:non[- ]?binary|unary|n[- ]?ary|arity\s+(?!2\b)\d+|(?:length|size)\s+(?!2\b)\d+|(?!2\b)\d+\s+{end_or_entry})\b"),
        re.compile(rf"\b{prop_noun}\b[^.!?;]*(?:\bis\s+(?:empty|non[- ]?binary|unary|n[- ]?ary)\b|\b(?:has\s+)?(?:length|size|arity)\s+(?!2\b)\d+\b|\bhas\s+(?!2\b)\d+\s+{end_or_entry}\b)"),
        re.compile(rf"\b(?:must|should|expected(?:\s+to)?)\s+(?:have|contain)\s+(?:exactly\s+)?2\s+{end_or_entry}\b[^.!?;]*\b(?:got|found|received|has|length|arity)\s+(?!2\b)\d+\b"),
        re.compile(rf"\b(?:expected|requires?)\s+(?:exactly\s+)?2\s+{end_or_entry}\b[^.!?;]*\b(?:got|found|received)\s+(?!2\b)\d+\b"),
    )

    facts: set[str] = set()
    for clause in re.split(r"[.!?]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was)\s+(?:binary|valid)\b", clause) and not re.search(r"\bnot\s+(?:binary|valid)\b", clause):
            continue
        if any(p.search(clause) for p in absent_patterns):
            facts.add("relation_properties_absent")
        if any(p.search(clause) for p in null_patterns):
            facts.add("relation_properties_null")
        if any(p.search(clause) for p in non_array_patterns):
            facts.add("relation_properties_non_array")
        if any(p.search(clause) for p in malformed_entry_patterns):
            facts.add("relation_properties_malformed_entry")
        if any(p.search(clause) for p in non_binary_patterns):
            facts.add("relation_properties_non_binary")
    return facts


def relation_properties_container_diagnostic(message: str) -> frozenset[str]:
    """Return recognized RD-02 Relation.properties container/arity facts for harness checks."""
    return frozenset(_relation_properties_container_facts(message))


def malformed_package_contents_diagnostic(event, package_id, package_path):
    """Identify the structural package-contents error using its native context."""
    stable_codes = {
        "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
        "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY",
    }
    root = package_path == "$.model"
    if event.severity != "ERROR" or not event.code:
        return False
    if root and event.code != "UNPROCESSABLE_DOCUMENT":
        return False
    if not root and event.code in stable_codes:
        return False
    native = event.raw
    reason = " ".join(native.message.casefold().replace("`", "").split()).removesuffix(".")
    identifier = re.escape(package_id.casefold())
    path = re.escape(package_path.casefold())
    locator = rf"(?:{identifier}|'{identifier}'|\"{identifier}\")"
    path_locator = rf"{path}(?:\.contents)?(?![.\[\w])"
    located = (
        any(source.path in {package_path, package_path + ".contents"} or source.identifier == package_id
            for source in native.sources)
        or re.search(rf"(?<!\w){identifier}(?!\w)", reason)
        or re.search(path_locator, reason)
        or (root and reason.startswith(("root model ", "root package ")))
    )
    if not located:
        return False

    # Match the complete claim about the container, not unrelated adjectives
    # or an error about one of its entries. An expected type alone is not proof.
    prefix = r"(?:the )?(?:root model |root )?" if root else r"(?:the )?(?:nested )?"
    package = rf"package(?: {locator})?"
    field = rf"{prefix}{package}(?:\.|\s+)contents(?: (?:field|container|value))?(?: at {path_locator})?"
    array_type = r"(?:a |an )?(?:json )?(?:array|list)"
    actual = r"(?:an? )?(?:json )?(?:object|dict(?:ionary)?|string|str|number|int(?:eger)?|float|bool(?:ean)?|true|false|non[- ](?:array|list)(?: value)?)"
    condition = (
        rf"(?:is|are|was|were) (?:malformed|invalid|non[- ](?:array|list)|not {array_type}|{actual})"
        rf"|(?:must|should|(?:is |are )?expected to) be {array_type}(?: or null)?"
        rf"(?: \((?:got|found|received) {actual}\)|[,;:] (?:but )?(?:got|found|received) {actual})"
    )
    return bool(re.fullmatch(rf"{field} (?:{condition})|(?:malformed|invalid|non[- ](?:array|list)) {field}", reason))


def _normalize_container_message(message: str) -> str:
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|outside this increment|remains (?:unspecified|deferred|outside)"
        r"|(?:has|have) no assigned (?:baseline )?mapping)\b",
        wording,
    ):
        return ""
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    wording = re.sub(r"\bcontents\[\d+\]", "contents entry", wording)
    wording = re.sub(r"\bproperties\[\d+\]", "properties entry", wording)
    wording = re.sub(r"\bliterals\[\d+\]", "literals entry", wording)
    while re.search(r"\[[^\[\]]*\]", wording):
        wording = re.sub(r"\[[^\[\]]*\]", "<value>", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(
        r"""(?<!\w)(['"])(contents|properties|literals|package|class|property|literal|project|type|null|enumeration)\1""",
        r"\2",
        wording,
    )
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    return " ".join(wording.split())


def _package_contents_entry_facts(message: str, sources: tuple = ()) -> set[str]:
    """Read affirmative RD-02 Package.contents entry and misplaced-declaration ERROR wording."""
    wording = _normalize_container_message(message)
    if not wording:
        return set()
    disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\b(?:package|contents|entry|entries|type|project|property|literal)\b",
        r"\b(?:may|might|could)\s+(?:be|have|contain|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\bnot\s+(?:invalid|malformed|misplaced|disallowed|forbidden|prohibited|non[- ]?object|missing)\b",
        r"\b(?:class\.properties|relation\.properties|class\.literals|generalizations)\b",
        r"^\s*(?:relation|association|attribute|enumeration)\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return set()
    has_pkg_context = (
        ("package" in wording and "contents" in wording)
        or bool(re.search(r"\b(?:package\.contents|package[- ]contents|model\.contents)\b", wording))
        or any(".contents[" in (getattr(src, "path", "") or "") for src in sources)
    )
    if not has_pkg_context:
        return set()

    non_object_patterns = (
        re.compile(r"\b(?:non[- ]?object|not\s+(?:a|an)\s+(?:json\s+)?object)\b[^.!?;]*\b(?:entry|entries|item|items|element|elements)?[^.!?;]*\bcontents\b"),
        re.compile(r"\bcontents(?:\s+(?:entry|item|element))?\b[^.!?;]*\b(?:is\s+not\s+(?:a|an)\s+(?:json\s+)?object|is\s+(?:a|an)\s+non[- ]?object|(?:must|should|expected(?:\s+to)?)\s+be\s+(?:a|an)\s+(?:json\s+)?object)\b"),
    )
    invalid_type_patterns = (
        re.compile(r"\b(?:contents(?:\s+(?:entry|item|element))?|entry|item|element|object)\b[^.!?;]*\b(?:lacks?|missing|absent|without|has\s+(?:a|an)?\s*(?:invalid|missing|null|none|empty|blank|whitespace(?:-only)?|non[- ]?string))\s+(?:(?:a|an)\s+)?(?:valid\s+)?(?:non[- ]?empty\s+)?(?:string\s+)?type\b"),
        re.compile(r"\b(?:contents(?:\s+(?:entry|item|element))?|entry|item|element|object)\b[^.!?;]*\b(?:must|should|expected\s+to)\s+have\s+(?:a|an)\s+(?:valid\s+)?(?:non[- ]?empty\s+)?(?:string\s+)?type\b"),
        re.compile(r"\btype\b[^.!?;]*\b(?:is|was)\s+(?:absent|missing|null|none|empty|blank|whitespace(?:-only)?|non[- ]?string|not\s+(?:a|an)\s+(?:valid\s+)?(?:non[- ]?empty\s+)?(?:json\s+)?string)\b"),
        re.compile(r"\b(?:invalid|missing|empty|blank|non[- ]?string)\s+(?:element\s+)?type\b[^.!?;]*\bcontents\b"),
    )
    misplaced_patterns = (
        re.compile(r"\b(?:misplaced|disallowed|forbidden|prohibited|unsupported|not\s+(?:permitted|allowed))\b[^.!?;]*\b(?:project|property|literal)(?:\s+(?:declaration|entry|element|type))?\b"),
        re.compile(r"\b(?:project|property|literal)(?:\s+(?:declaration|entry|element|type))?\b[^.!?;]*\b(?:is|was|are)?\s*(?:misplaced|disallowed|forbidden|prohibited|not\s+(?:permitted|allowed)|cannot\s+(?:appear|be\s+(?:placed|declared|contained)))\b"),
        re.compile(r"\b(?:package\.contents|package\s+contents|contents)\b[^.!?;]*\b(?:cannot|must\s+not|does\s+not)\s+(?:contain|accept|allow|permit)\b[^.!?;]*\b(?:project|property|literal)\b"),
    )

    facts: set[str] = set()
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was)\s+(?:valid|permitted|allowed)\b", clause) and not re.search(r"\bnot\s+(?:valid|permitted|allowed)\b", clause):
            continue
        if any(p.search(clause) for p in non_object_patterns):
            facts.add("package_contents_non_object_entry")
        if any(p.search(clause) for p in invalid_type_patterns):
            facts.add("package_contents_invalid_type")
        if any(p.search(clause) for p in misplaced_patterns):
            facts.add("package_contents_misplaced_declaration")
    return facts


def package_contents_entry_diagnostic(message: str, sources: tuple = ()) -> frozenset[str]:
    """Return recognized RD-02 Package.contents entry/misplaced-declaration facts for harness checks."""
    return frozenset(_package_contents_entry_facts(message, sources))


def _class_properties_container_facts(message: str) -> set[str]:
    """Read affirmative RD-02 Class.properties container/entry ERROR wording."""
    wording = _normalize_container_message(message)
    if not wording:
        return set()
    disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\b(?:class|classifier|properties|entry|entries)\b",
        r"\b(?:may|might|could)\s+(?:be|have|contain|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\bnot\s+(?:invalid|malformed|non[- ]?array|non[- ]?object|non[- ]?property)\b",
        r"\b(?:relation|association|package\.contents|class\.literals|literals|generalizations)\b",
        r"^\s*(?:relation|association|package|enumeration)\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return set()
    if not (re.search(r"\b(?:class|classifier|datatype|enumeration)\b", wording) and "properties" in wording):
        return set()

    non_array_type = r"(?:non[- ]?array(?:\s+(?:value|container|type))?|object|dict(?:ionary)?|string|str|int(?:eger)?|number|float|bool(?:ean)?)"
    non_array_patterns = (
        re.compile(rf"\bproperties(?:\s+(?:field|container|value))?\b[^.!?;]*\b(?:is|was)\s+(?:(?:a|an)\s+)?(?:{non_array_type}|not\s+(?:a|an)\s+(?:json\s+)?(?:array|list)|malformed|invalid)\b"),
        re.compile(rf"\b(?:malformed|invalid|non[- ]?array)\s+(?:class\s+)?properties\b"),
        re.compile(rf"\bproperties(?:\s+(?:field|container|value))?\b[^.!?;]*(?:expected|must\s+be|should\s+be)\s+(?:a|an)\s+(?:json\s+)?(?:array|list)\b"),
        re.compile(r"\b(?:has|had|with)\s+(?:a|an)?\s*non[- ]?array\s+properties\b"),
    )
    invalid_entry_patterns = (
        re.compile(r"\bproperties(?:\s+(?:entry|entries|item|items|element|elements))?\b[^.!?;]*\b(?:non[- ]?object|non[- ]?property|not\s+(?:a|an)\s+(?:json\s+)?object|not\s+(?:a|an)\s+property(?:\s+object)?|malformed|invalid\s+(?:entry|type)|lacks?\s+(?:a\s+)?(?:valid\s+)?(?:property\s+)?type|missing\s+(?:a\s+)?type)\b"),
        re.compile(r"\b(?:non[- ]?object|non[- ]?property|invalid|malformed)\s+(?:entry|entries|item|items|element|elements)\b[^.!?;]*\bproperties\b"),
        re.compile(r"\bproperties(?:\s+(?:entry|item|element))?\b[^.!?;]*(?:must|should|expected(?:\s+to)?)\s+be\s+(?:a|an)\s+(?:property(?:\s+object)?|json\s+object)\b"),
        re.compile(r"\bproperties(?:\s+(?:entry|item|element))?\b[^.!?;]*\bhas\s+(?:invalid\s+|unsupported\s+|unexpected\s+)?type\b"),
    )

    facts: set[str] = set()
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was)\s+(?:valid|allowed|accepted)\b", clause) and not re.search(r"\bnot\s+(?:valid|allowed|accepted)\b", clause):
            continue
        if any(p.search(clause) for p in invalid_entry_patterns):
            facts.add("class_properties_invalid_entry")
        elif any(p.search(clause) for p in non_array_patterns):
            facts.add("class_properties_non_array")
    return facts


def class_properties_container_diagnostic(message: str) -> frozenset[str]:
    """Return recognized RD-02 Class.properties container/entry facts for harness checks."""
    return frozenset(_class_properties_container_facts(message))


def _non_enum_literals_facts(message: str) -> set[str]:
    """Read affirmative RD-02 non-enumeration Class.literals ERROR wording."""
    wording = _normalize_container_message(message)
    if not wording:
        return set()
    disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\b(?:class|literals?|enumeration)\b",
        r"\b(?:may|might|could)\s+(?:be|have|contain|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\bnot\s+(?:invalid|malformed|non[- ]?array|non[- ]?enumeration|disallowed|forbidden|prohibited)\b",
        r"\b(?:is|was)\s+(?:an\s+)?enumeration\b",
        r"^\s*enumeration\s+literals\b",
        r"\bno\s+enumeration\s+values\s+were\s+available\b",
        r"\b(?:relation|association|package\.contents|class\.properties|generalizations)\b",
        r"^\s*(?:relation|association|package)\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return set()
    has_non_enum_cue = bool(
        re.search(
            r"\bnon[- ]?enumeration\b|\bnot\s+(?:an?\s+)?enumeration\b"
            r"|\bwithout\s+(?:the\s+|stereotype\s+)?enumeration\b|\boutside\s+(?:an?\s+)?enumeration",
            wording,
        )
        or (
            re.search(r"\b(?:class|classifier|datatype)\b", wording)
            and not re.search(r"\benumeration\s+class\b|\bstereotype\s+enumeration\b", wording)
        )
    )
    if not (has_non_enum_cue and ("literal" in wording or "literals" in wording)):
        return set()

    non_array_type = r"(?:non[- ]?array(?:\s+(?:value|container|type))?|object|dict(?:ionary)?|string|str|int(?:eger)?|number|float|bool(?:ean)?)"
    non_array_patterns = (
        re.compile(rf"\bliterals(?:\s+(?:field|container|value))?\b[^.!?;]*\b(?:is|was)\s+(?:(?:a|an)\s+)?(?:{non_array_type}|not\s+(?:a|an)\s+(?:json\s+)?(?:array|list)|malformed|invalid)\b"),
        re.compile(r"\b(?:malformed|invalid|non[- ]?array)\s+(?:class\s+)?literals\b"),
        re.compile(r"\bliterals(?:\s+(?:field|container|value))?\b[^.!?;]*(?:expected|must\s+be|should\s+be)\s+(?:a|an)\s+(?:json\s+)?(?:array|list)\b"),
        re.compile(r"\b(?:has|had|with)\s+(?:a|an)?\s*non[- ]?array\s+literals\b"),
    )
    invalid_entry_patterns = (
        re.compile(r"\bliterals(?:\s+(?:entry|entries|item|items|element|elements))?\b[^.!?;]*\b(?:non[- ]?object|non[- ]?literal|not\s+(?:a|an)\s+(?:json\s+)?object|not\s+(?:a|an)\s+literal(?:\s+object)?|malformed|invalid\s+(?:entry|type)|missing\s+(?:a\s+)?type)\b"),
        re.compile(r"\b(?:non[- ]?object|non[- ]?literal|invalid|malformed)\s+(?:entry|entries|item|items|element|elements)\b[^.!?;]*\bliterals\b"),
        re.compile(r"\bliterals(?:\s+(?:entry|item|element))?\b[^.!?;]*(?:must|should|expected(?:\s+to)?)\s+be\s+(?:a|an)\s+(?:literal(?:\s+object)?|json\s+object)\b"),
    )
    disallowed_literal_patterns = (
        re.compile(r"\bliterals?\b[^.!?;]*\b(?:disallowed|forbidden|prohibited|unsupported|rejected|not\s+(?:permitted|allowed|supported)|cannot\s+(?:be\s+(?:declared|used|present)|appear))\b"),
        re.compile(r"\b(?:cannot|must\s+not|may\s+not)\s+(?:have|contain|declare|supply|provide)\s+(?:(?:a|an)\s+)?(?:non[- ]?empty\s+)?literals?\b"),
        re.compile(r"\bliteral\s+declarations?\b[^.!?;]*\b(?:outside\s+(?:an?\s+)?enumerations?|on\s+non[- ]?enumeration)\b"),
    )

    facts: set[str] = set()
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was)\s+(?:valid|permitted|allowed)\b", clause) and not re.search(r"\bnot\s+(?:valid|permitted|allowed)\b", clause):
            continue
        if any(p.search(clause) for p in invalid_entry_patterns):
            facts.add("non_enum_literals_invalid_entry")
        elif any(p.search(clause) for p in non_array_patterns):
            facts.add("non_enum_literals_non_array")
        if any(p.search(clause) for p in disallowed_literal_patterns):
            facts.add("non_enum_literals_disallowed_literal")
    return facts


def non_enum_literals_diagnostic(message: str) -> frozenset[str]:
    """Return recognized RD-02 non-enumeration Class.literals facts for harness checks."""
    return frozenset(_non_enum_literals_facts(message))


def _normalize_textual_message(message: str) -> str:
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|outside bi-w1|outside this increment|remains (?:unspecified|deferred|outside)"
        r"|(?:has|have) no assigned (?:baseline )?mapping)\b",
        wording,
    ):
        return ""
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    wording = re.sub(r"\bproject\.languages\b", "project languages", wording)
    wording = re.sub(r"\blanguages\[\d+\]", "languages entry", wording)
    while re.search(r"\[[^\[\]]*\]", wording):
        wording = re.sub(r"\[[^\[\]]*\]", "<value>", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(
        r"""(?<!\w)(['"])(name|description|languagestring|languages|project languages|project|class|relation|property|literal|null|string|object|array|list)\1""",
        r"\2",
        wording,
    )
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    return " ".join(wording.split())


def _textual_carrier_facts(message: str, sources: tuple = ()) -> set[str]:
    """Read affirmative RD-02 malformed name/description/languageString ERROR wording."""
    wording = _normalize_textual_message(message)
    if not wording:
        return set()
    disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\b(?:name|description|languagestring|language\s+tag|entry|carrier|field)\b",
        r"\b(?:may|might|could)\s+(?:be|have|contain|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\bnot\s+(?:invalid|malformed|non[- ]?string|non[- ]?object|erroneous)\b",
        r"\b(?:project\s+languages|package\.contents|class\.properties|class\.literals|relation\.properties|generalizations|cardinality|stereotype)\b",
        r"\bmultiple\s+project\s+languages\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return set()
    has_text_context = (
        bool(re.search(r"\b(?:name|description|languagestring)\b", wording))
        or any(
            (getattr(src, "path", "") or "").endswith((".name", ".description"))
            or ".name[" in (getattr(src, "path", "") or "")
            or ".description[" in (getattr(src, "path", "") or "")
            for src in sources
        )
    )
    if not has_text_context:
        return set()

    field = r"(?:name|description)(?:\s+(?:field|carrier|value))?"
    whole_type = r"(?:non[- ]?(?:string|object|dict(?:ionary)?)|int(?:eger)?|float|number|bool(?:ean)?|array|list)"
    whole_field_patterns = (
        re.compile(rf"\b{field}\b[^.!?;]*\b(?:is|was)\s+(?:(?:a|an)\s+)?(?:{whole_type}|malformed|invalid(?:\s+type)?|not\s+(?:a|an)\s+(?:json\s+)?(?:string|object|languagestring))\b"),
        re.compile(rf"\b{field}\b[^.!?;]*(?:must|should|expected(?:\s+to)?)\s+be\s+(?:a|an)\s+(?:(?:json\s+)?string|languagestring|object)"),
        re.compile(rf"\b(?:malformed|invalid|wrong)\s+(?:whole[- ]?field\s+)?(?:type\s+(?:for|on|of)\s+)?{field}\b"),
        re.compile(rf"\b{field}\b[^.!?;]*\b(?:has|had)\s+(?:an?\s+)?(?:invalid|wrong|unsupported)\s+(?:whole[- ]?field\s+)?type\b"),
    )
    entry_patterns = (
        re.compile(r"\blanguagestring\b[^.!?;]*\b(?:invalid|malformed|non[- ]?string|empty|blank|whitespace)\b"),
        re.compile(r"\b(?:invalid|malformed|empty|blank|whitespace(?:-only)?)\s+(?:explicit\s+)?(?:language\s+tag|languagestring\s+(?:key|entry|value))\b"),
        re.compile(r"\b(?:language\s+tag|languagestring\s+key|localized\s+key)\b[^.!?;]*\b(?:is|was)?\s*(?:invalid|malformed|fails?|must\s+match|does\s+not\s+match)\b"),
        re.compile(r"\b(?:languagestring|localized)\s+(?:entry|value)\b[^.!?;]*\b(?:is|was|must\s+be|should\s+be|expected\s+to\s+be|got)\b[^.!?;]*\b(?:non[- ]?string|string|int(?:eger)?|float|number|bool(?:ean)?|null|array|list|object|dict)\b"),
        re.compile(r"\bnon[- ]?string\s+(?:localized\s+|languagestring\s+)?value\b"),
    )

    facts: set[str] = set()
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was)\s+(?:valid|permitted|allowed|accepted)\b", clause) and not re.search(r"\bnot\s+(?:valid|permitted|allowed|accepted)\b", clause):
            continue
        if any(p.search(clause) for p in entry_patterns):
            facts.add("invalid_language_string_entry")
        elif any(p.search(clause) for p in whole_field_patterns):
            facts.add("malformed_textual_carrier")
    return facts


def textual_carrier_diagnostic(message: str, sources: tuple = ()) -> frozenset[str]:
    """Return recognized RD-02 malformed textual-carrier / languageString facts for harness checks."""
    return frozenset(_textual_carrier_facts(message, sources))


def _project_languages_facts(message: str) -> set[str]:
    """Read affirmative RD-02 malformed Project.languages ERROR wording."""
    wording = _normalize_textual_message(message)
    if not wording:
        return set()
    disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\b(?:languages?|tag|entry|entries|array|list)\b",
        r"\b(?:may|might|could)\s+(?:be|have|contain|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\bnot\s+(?:invalid|malformed|non[- ]?array|non[- ]?string|empty|blank)\b",
        r"\bmultiple\s+project\s+languages\b",
        r"\bassignment\s+is\s+unresolved\b",
        r"\b(?:languagestring|package\.contents|class\.properties|class\.literals|relation\.properties|generalizations)\b",
        r"\b(?:name|description)\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return set()
    if not ("project" in wording and "languages" in wording):
        return set()

    non_array_type = r"(?:non[- ]?array(?:\s+(?:value|container|type))?|object|dict(?:ionary)?|string|str|int(?:eger)?|number|float|bool(?:ean)?)"
    non_array_patterns = (
        re.compile(rf"\blanguages(?:\s+(?:field|container|value|carrier))?\b[^.!?;]*\b(?:is|was)\s+(?:(?:a|an)\s+)?(?:{non_array_type}|not\s+(?:a|an)\s+(?:json\s+)?(?:array|list))\b"),
        re.compile(r"\b(?:malformed|invalid|non[- ]?array)\s+project\s+languages\b"),
        re.compile(r"\blanguages(?:\s+(?:field|container|value|carrier))?\b[^.!?;]*(?:expected|must\s+be|should\s+be)\s+(?:a|an)\s+(?:json\s+)?(?:array|list)\b"),
        re.compile(r"\b(?:has|had|with)\s+(?:a|an)?\s*non[- ]?array\s+(?:project\s+)?languages\b"),
    )
    invalid_entry_patterns = (
        re.compile(r"\blanguages(?:\s+(?:entry|entries|element|elements|item|items))?\b[^.!?;]*\b(?:contains?|has|had)\b[^.!?;]*\b(?:non[- ]?string|empty|blank|whitespace(?:-only)?|invalid|malformed|null|int(?:eger)?|bool(?:ean)?|object|dict|array|list)\b"),
        re.compile(r"\b(?:project\s+)?languages\s+(?:entry|entries|element|elements|item|items)\b[^.!?;]*\b(?:must|should|expected(?:\s+to)?|is|was)\b[^.!?;]*\b(?:non[- ]?empty|string|valid|non[- ]?string|empty|blank|whitespace(?:-only)?|invalid|malformed|got)\b"),
        re.compile(r"\b(?:invalid|malformed|empty|blank|whitespace(?:-only)?|non[- ]?string)\s+(?:explicit\s+)?(?:language\s+tag|entry|entries|element|elements)\b[^.!?;]*\blanguages\b"),
        re.compile(r"\blanguage\s+tag\b[^.!?;]*\blanguages\b[^.!?;]*\b(?:is|was)?\s*(?:invalid|malformed|empty|blank|fails?|must\s+match)\b"),
    )

    facts: set[str] = set()
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was)\s+(?:valid|permitted|allowed|accepted)\b", clause) and not re.search(r"\bnot\s+(?:valid|permitted|allowed|accepted)\b", clause):
            continue
        if any(p.search(clause) for p in invalid_entry_patterns):
            facts.add("project_languages_invalid_entry")
        elif any(p.search(clause) for p in non_array_patterns):
            facts.add("project_languages_non_array")
    return facts


def project_languages_diagnostic(message: str) -> frozenset[str]:
    """Return recognized RD-02 Project.languages ERROR facts for harness checks."""
    return frozenset(_project_languages_facts(message))


def _malformed_stereotype_facts(message: str, sources: tuple = ()) -> set[str]:
    """Read affirmative RD-02 malformed stereotype ERROR wording.

    Rejects internal/deferred guard wording, conditionals, hedges, negations,
    bare expectations, missing/null/unrecognized DK-DIAG-06 wording, datatype-
    relation incompatibility wording, and unrelated carrier/container subjects.
    """
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|outside bi-w1|outside this increment|remains (?:unspecified|deferred|outside)"
        r"|(?:has|have) no assigned (?:baseline )?mapping)\b",
        wording,
    ):
        return set()
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    while re.search(r"\[[^\[\]]*\]", wording):
        wording = re.sub(r"\[[^\[\]]*\]", "<value>", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(r"(?<!\w)(?:''|\"\"|'\s+'|\"\s+\")(?=$|[\s.,;:)!?])", "<blank_quoted>", wording)
    wording = re.sub(
        r"""(?<!\w)(['"])(stereotype|class|relation|property|null|string)\1""",
        r"\2",
        wording,
    )
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    wording = " ".join(wording.split())

    global_disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\bstereotype\b",
        r"\b(?:may|might|could)\s+(?:be|have|contain|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\bnot\s+(?:malformed|invalid|empty|blank|whitespace(?:-only)?|non[- ]?string)\b",
        r"\b(?:missing|absent|unrecognized)\s+stereotype\b",
        r"\bstereotype(?:\s+(?:field|value))?\s+(?:is|was)\s+(?:explicitly\s+)?(?<!non-)(?<!non )(?:null|none|absent|missing|omitted|unrecognized|recognized|valid|allowed|accepted)\b",
        r"\b(?:null|absent|missing)\s+or\s+(?:empty|blank|malformed|invalid|non[- ]?string)\b",
        r"\b(?:empty|blank|malformed|invalid|non[- ]?string)\s+or\s+(?:null|absent|missing)\b",
        r"\bdatatype[- ]valued\b|\brequires\s+(?:an?\s+)?(?:owl:)?object[- ]?propert(?:y|ies)\b",
        r"\b(?:name|description|languagestring|project\s+languages|generalizations|categorizer|cardinality|propertytype)\b",
    )
    if any(re.search(pattern, wording) for pattern in global_disqualifiers):
        return set()

    has_stereotype_context = (
        "stereotype" in wording
        or any((getattr(src, "path", "") or "").endswith(".stereotype") for src in sources)
    )
    if not has_stereotype_context:
        return set()

    bad_adj = r"(?:malformed|invalid(?:\s+type)?|non[- ]?string(?:\s+value)?|empty|blank|whitespace(?:-only)?)"
    bad_type = r"(?:int(?:eger)?|float|number|bool(?:ean)?|array|list|object|dict(?:ionary)?|<blank_quoted>)"
    patterns = (
        re.compile(rf"(?<!\bnot\s)(?<!\bno\s)(?<!\bnever\s)\b{bad_adj}\s+(?:or\s+{bad_adj}\s+)?stereotype\b"),
        re.compile(rf"\bstereotype(?:\s+(?:field|value))?(?:\s+(?:<quoted>|<value>))?\s+(?:is|was)\s+(?:(?:a|an)\s+)?(?:{bad_adj}|{bad_type}|not\s+(?:a|an)\s+(?:valid\s+|non[- ]?empty\s+|non[- ]?whitespace\s+)?(?:json\s+)?string)\b"),
        re.compile(rf"\b(?:has|had|with)\s+(?:a|an)?\s*{bad_adj}(?:\s+or\s+{bad_adj})?\s+stereotype\b"),
        re.compile(r"\bstereotype(?:\s+(?:field|value))?\b[^.!?;]*(?:must|should|expected(?:\s+to)?)\s+be\b[^.!?;]*(?:got|found|received)\b"),
        re.compile(rf"\bstereotype(?:\s+(?:field|value))?\b[^.!?;]*\b(?:cannot|must\s+not)\s+be\s+(?:{bad_adj}|{bad_type})\b"),
    )
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was)\s+(?:valid|allowed|accepted|recognized)\b", clause) and not re.search(r"\bnot\s+(?:valid|allowed|accepted|recognized)\b", clause):
            continue
        if any(p.search(clause) for p in patterns):
            return {"malformed_stereotype"}
    return set()


def malformed_stereotype_diagnostic(message: str, sources: tuple = ()) -> frozenset[str]:
    """Return recognized RD-02 malformed-stereotype ERROR facts for harness checks."""
    return frozenset(_malformed_stereotype_facts(message, sources))


_BOOLEAN_FLAG_NAMES = (
    "isabstract", "isderived", "isextensional", "ispowertype",
    "isreadonly", "isordered", "iscomplete", "isdisjoint",
)


def _malformed_boolean_flag_facts(message: str, sources: tuple = ()) -> set[str]:
    """Read affirmative RD-02 malformed Boolean-flag ERROR wording.

    Rejects internal/deferred guard wording, conditionals, hedges, negations,
    bare expectations, valid/null/absent/true/false statements, UNKNOWN_INFORMATION
    unrecognized-field wording, and unrelated carrier/container subjects.
    """
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|outside bi-w1|outside this increment|remains (?:unspecified|deferred|outside)"
        r"|(?:has|have) no assigned (?:baseline )?mapping)\b",
        wording,
    ):
        return set()
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    while re.search(r"\[[^\[\]]*\]", wording):
        wording = re.sub(r"\[[^\[\]]*\]", "<value>", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(r"(?<!\w)(?:''|\"\"|'\s+'|\"\s+\")(?=$|[\s.,;:)!?])", "<blank_quoted>", wording)
    wording = re.sub(
        rf"""(?<!\w)(['"])({'|'.join(_BOOLEAN_FLAG_NAMES)}|class|relation|property|generalizationset|null|bool|boolean)\1""",
        r"\2",
        wording,
    )
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    wording = " ".join(wording.split())

    flag_alt = "|".join(_BOOLEAN_FLAG_NAMES)
    global_disqualifiers = (
        rf"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\b(?:{flag_alt}|boolean|flag)\b",
        r"\b(?:may|might|could)\s+(?:be|have|contain|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\bnot\s+(?:malformed|invalid|non[- ]?bool(?:ean)?)\b",
        rf"\b(?:{flag_alt}|boolean\s+(?:flag|field)|flag)(?:\s+(?:field|value))?\s+(?:is|was)\s+(?:explicitly\s+)?(?<!non-)(?<!non )(?:null|none|absent|missing|omitted|true|false|valid|allowed|accepted|preserved)\b",
        r"\b(?:null|absent|missing|valid)\s+or\s+(?:malformed|invalid|non[- ]?bool(?:ean)?)\b",
        r"\b(?:malformed|invalid|non[- ]?bool(?:ean)?)\s+or\s+(?:null|absent|missing|valid)\b",
        r"\b(?:unrecognized|unknown|unexpected|undefined|unsupported)\s+(?:input\s+)?fields?\b",
        r"\bnot\s+(?:a\s+)?(?:defined|recognized|supported)\s+(?:boolean\s+)?(?:flag|field)\b",
        r"\bpreserved as an annotation\b",
        r"\b(?:stereotype|name|description|languagestring|project\s+languages|generalizations|categorizer|cardinality|propertytype|package\.contents|class\.properties|class\.literals|relation\.properties)\b",
    )
    if any(re.search(pattern, wording) for pattern in global_disqualifiers):
        return set()

    has_flag_context = (
        bool(re.search(rf"\b(?:{flag_alt})\b", wording))
        or bool(re.search(r"\bboolean\s+(?:flag|field)\b", wording))
        or any(
            (getattr(src, "path", "") or "").casefold().endswith(tuple("." + f for f in _BOOLEAN_FLAG_NAMES))
            for src in sources
        )
    )
    if not has_flag_context:
        return set()

    flag_subj = rf"(?:(?:{flag_alt})(?:\s+(?:boolean\s+)?(?:flag|field|value))?|boolean\s+(?:flag|field)(?:\s+value)?)"
    bad_adj = r"(?:malformed|invalid(?:\s+type)?|non[- ]?bool(?:ean)?(?:\s+value)?)"
    bad_type = r"(?:str(?:ing)?|int(?:eger)?|float|number|array|list|object|dict(?:ionary)?|<blank_quoted>|<quoted>|<value>)"
    patterns = (
        re.compile(rf"(?<!\bnot\s)(?<!\bno\s)(?<!\bnever\s)\b{bad_adj}\s+(?:or\s+{bad_adj}\s+)?{flag_subj}\b"),
        re.compile(rf"\b{flag_subj}(?:\s+(?:<quoted>|<value>))?\s+(?:is|was)\s+(?:(?:a|an)\s+)?(?:{bad_adj}|{bad_type}|not\s+(?:a|an)\s+(?:valid\s+)?(?:json\s+)?bool(?:ean)?)\b"),
        re.compile(rf"\b(?:has|had|with)\s+(?:a|an)?\s*{bad_adj}(?:\s+or\s+{bad_adj})?\s+{flag_subj}\b"),
        re.compile(rf"\b{flag_subj}\b[^.!?;]*(?:must|should|expected(?:\s+to)?)\s+be\b[^.!?;]*(?:got|found|received)\s+(?!null\b|none\b|bool(?:ean)?\b|true\b|false\b)\S+"),
        re.compile(rf"\b{flag_subj}\b[^.!?;]*\b(?:cannot|must\s+not)\s+be\s+(?:{bad_adj}|{bad_type})\b"),
    )
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was)\s+(?:valid|allowed|accepted|preserved)\b", clause) and not re.search(r"\bnot\s+(?:valid|allowed|accepted|preserved)\b", clause):
            continue
        if any(p.search(clause) for p in patterns):
            return {"malformed_boolean_flag"}
    return set()


def malformed_boolean_flag_diagnostic(message: str, sources: tuple = ()) -> frozenset[str]:
    """Return recognized RD-02 malformed-boolean-flag ERROR facts for harness checks."""
    return frozenset(_malformed_boolean_flag_facts(message, sources))


def _malformed_class_order_facts(message: str, sources: tuple = ()) -> set[str]:
    """Read affirmative RD-02 malformed Class.order ERROR wording.

    Rejects internal/deferred guard wording, conditionals, hedges, negations,
    bare expectations, valid/null/absent/string statements, UNKNOWN_INFORMATION
    unrecognized-field wording, ORDERING_ANNOTATION property-ordering wording,
    and unrelated carrier/container/flag subjects.
    """
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|outside bi-w1|outside this increment|remains (?:unspecified|deferred|outside)"
        r"|(?:has|have) no assigned (?:baseline )?mapping)\b",
        wording,
    ):
        return set()
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    wording = re.sub(r"\bclass\.order\b", "class order", wording)
    while re.search(r"\[[^\[\]]*\]", wording):
        wording = re.sub(r"\[[^\[\]]*\]", "<value>", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(r"(?<!\w)(?:''|\"\"|'\s+'|\"\s+\")(?=$|[\s.,;:)!?])", "<blank_quoted>", wording)
    wording = re.sub(
        r"""(?<!\w)(['"])(class order|classifier order|order|class|null|str|string)\1""",
        r"\2",
        wording,
    )
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    wording = " ".join(wording.split())

    global_disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\border\b",
        r"\b(?:may|might|could)\s+(?:be|have|contain|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\bnot\s+(?:malformed|invalid|non[- ]?string)\b",
        r"\border(?:\s+(?:field|value))?\s+(?:is|was)\s+(?:explicitly\s+)?(?<!non-)(?<!non )(?:null|none|absent|missing|omitted|a\s+(?:json\s+)?str(?:ing)?|valid|allowed|accepted|preserved)\b",
        r"\b(?:null|absent|missing|valid)\s+or\s+(?:malformed|invalid|non[- ]?string)\b",
        r"\b(?:malformed|invalid|non[- ]?string)\s+or\s+(?:null|absent|missing|valid)\b",
        r"\b(?:unrecognized|unknown|unexpected|undefined|unsupported)\s+(?:input\s+)?fields?\b",
        r"\bnot\s+(?:a\s+)?(?:defined|recognized|supported)\s+(?:class\s+)?field\b",
        r"\bvalue\s+order\s+is\s+not\s+represented\b",
        r"\bpreserved\s+as\s+an\s+annotation\b",
        rf"\b(?:stereotype|name|description|languagestring|project\s+languages|generalizations|categorizer|cardinality|propertytype|package\.contents|class\.properties|class\.literals|relation\.properties|{'|'.join(_BOOLEAN_FLAG_NAMES)})\b",
    )
    if any(re.search(pattern, wording) for pattern in global_disqualifiers):
        return set()

    has_order_locator = any(
        (getattr(src, "path", "") or "").casefold().endswith(".order") for src in sources
    )
    has_order_context = bool(re.search(r"\b(?:(?:class|classifier)\s+)?order\b", wording)) or has_order_locator
    if not has_order_context:
        return set()

    order_subj = r"(?:(?:(?:class|classifier)\s+)?order(?:\s+(?:field|value))?)"
    bad_adj = r"(?:malformed|invalid(?:\s+type)?|non[- ]?string(?:\s+value)?)"
    bad_type = r"(?:int(?:eger)?|float|number|bool(?:ean)?|array|list|object|dict(?:ionary)?|<blank_quoted>|<quoted>|<value>)"
    patterns = (
        re.compile(rf"(?<!\bnot\s)(?<!\bno\s)(?<!\bnever\s)\b{bad_adj}\s+(?:or\s+{bad_adj}\s+)?{order_subj}\b"),
        re.compile(rf"\b{order_subj}(?:\s+(?:<quoted>|<value>))?\s+(?:is|was)\s+(?:(?:a|an)\s+)?(?:{bad_adj}|{bad_type}|not\s+(?:a|an)\s+(?:valid\s+)?(?:json\s+)?str(?:ing)?)\b"),
        re.compile(rf"\b(?:has|had|with)\s+(?:a|an)?\s*{bad_adj}(?:\s+or\s+{bad_adj})?\s+{order_subj}\b"),
        re.compile(rf"\b{order_subj}\b[^.!?;]*\b(?:has|had)\s+(?:a|an)?\s*(?:{bad_adj}|wrong\s+type)\b"),
        re.compile(rf"\b{order_subj}\b[^.!?;]*(?:must|should|expected(?:\s+to)?)\s+be\b[^.!?;]*(?:got|found|received)\s+(?!null\b|none\b|str(?:ing)?\b)\S+"),
        re.compile(rf"\b{order_subj}\b[^.!?;]*\b(?:cannot|must\s+not)\s+be\s+(?:{bad_adj}|{bad_type})\b"),
    )
    locator_pattern = re.compile(rf"(?<!\bnot\s)(?<!\bno\s)(?<!\bnever\s)\b{bad_adj}\b")
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was)\s+(?:valid|allowed|accepted|preserved)\b", clause) and not re.search(r"\bnot\s+(?:valid|allowed|accepted|preserved)\b", clause):
            continue
        if any(p.search(clause) for p in patterns) or (has_order_locator and locator_pattern.search(clause)):
            return {"malformed_class_order"}
    return set()


def malformed_class_order_diagnostic(message: str, sources: tuple = ()) -> frozenset[str]:
    """Return recognized RD-02 malformed Class.order ERROR facts for harness checks."""
    return frozenset(_malformed_class_order_facts(message, sources))


def _malformed_aggregation_kind_facts(message: str, sources: tuple = ()) -> set[str]:
    """Read affirmative malformed aggregationKind ERROR wording without fixing a code.

    Rejects internal/deferred guard wording, conditionals, hedges, negations,
    bare expectations, valid/null/absent/NONE/SHARED/COMPOSITE statements,
    UNKNOWN_INFORMATION unrecognized-field wording, generated aggregation-comment
    wording, and unrelated carrier/container/flag subjects.
    """
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|outside bi-w1|outside this increment|remains (?:unspecified|deferred|outside)"
        r"|(?:has|have) no assigned (?:baseline )?mapping)\b",
        wording,
    ):
        return set()
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    wording = re.sub(r"\bproperty\.aggregationkind\b", "property aggregationkind", wording)
    while re.search(r"\[[^\[\]]*\]", wording):
        wording = re.sub(r"\[[^\[\]]*\]", "<value>", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(r"(?<!\w)(?:''|\"\"|'\s+'|\"\s+\")(?=$|[\s.,;:)!?])", "<blank_quoted>", wording)
    wording = re.sub(
        r"""(?<!\w)(['"])(aggregationkind|aggregation(?:\s+(?:kind|metadata|field|value))?|property|association\s+end|null|none|shared|composite|str|string)\1""",
        r"\2",
        wording,
    )
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    wording = " ".join(wording.split())

    global_disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\b(?:aggregationkind|aggregation)\b",
        r"\b(?:may|might|could)\s+(?:be|have|contain|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\bnot\s+(?:malformed|invalid|non[- ]?string)\b",
        r"\baggregation(?:kind)?(?:\s+(?:kind|field|value|metadata))?\s+(?:is|was)\s+(?:explicitly\s+)?(?<!non-)(?<!non )(?:null|none|absent|missing|omitted|shared|composite|a\s+(?:json\s+)?str(?:ing)?|valid|allowed|accepted|preserved)\b",
        r"\b(?:null|absent|missing|valid|none|shared|composite)\s+or\s+(?:malformed|invalid|non[- ]?string)\b",
        r"\b(?:malformed|invalid|non[- ]?string)\s+or\s+(?:null|absent|missing|valid)\b",
        r"\b(?:unrecognized|unknown|unexpected|undefined|unsupported)\s+(?:input\s+)?fields?\b",
        r"\bnot\s+(?:a\s+)?(?:defined|recognized|supported)\s+(?:property|association[- ]?end)?\s*field\b",
        r"\bhas\s+(?:shared|composite)\s+aggregation\b",
        r"\bpreserved\s+as\s+an?\s+(?:annotation|comment)\b",
        rf"\b(?:stereotype|name|description|languagestring|project\s+languages|generalizations|categorizer|cardinality|propertytype|package\.contents|class\.properties|class\.literals|relation\.properties|order|{'|'.join(_BOOLEAN_FLAG_NAMES)})\b",
    )
    if any(re.search(pattern, wording) for pattern in global_disqualifiers):
        return set()

    has_agg_locator = any(
        (getattr(src, "path", "") or "").casefold().endswith(".aggregationkind") for src in sources
    )
    has_agg_context = bool(re.search(r"\b(?:aggregationkind|aggregation(?:\s+(?:kind|metadata|field|value))?)\b", wording)) or has_agg_locator
    if not has_agg_context:
        return set()

    agg_subj = r"(?:(?:(?:property|association[- ]?end)\s+)?aggregationkind|aggregation(?:\s+(?:kind|metadata|field|value))?)(?:\s+(?:field|value|metadata))?"
    bad_adj = r"(?:malformed|invalid(?:\s+type)?|non[- ]?string(?:\s+value)?)"
    bad_type = r"(?:(?:json\s+)?(?:array|list|object|dict(?:ionary)?)|int(?:eger)?|float|number|bool(?:ean)?|<blank_quoted>|<quoted>|<value>)"
    patterns = (
        re.compile(rf"(?<!\bnot\s)(?<!\bno\s)(?<!\bnever\s)\b{bad_adj}\s+(?:or\s+{bad_adj}\s+)?{agg_subj}\b"),
        re.compile(rf"\b{agg_subj}(?:\s+(?:<quoted>|<value>))?\s+(?:is|was)\s+(?:(?:a|an)\s+)?(?:{bad_adj}|{bad_type}|not\s+(?:a|an)\s+(?:(?:valid|supported)\s+)?(?:json\s+)?str(?:ing)?)\b"),
        re.compile(rf"\b(?:has|had|with)\s+(?:a|an)?\s*{bad_adj}(?:\s+or\s+{bad_adj})?\s+{agg_subj}\b"),
        re.compile(rf"\b{agg_subj}\b[^.!?;]*\b(?:has|had)\s+(?:a|an)?\s*(?:{bad_adj}|wrong\s+type)\b"),
        re.compile(rf"\b{agg_subj}\b[^.!?;]*(?:must|should|expected(?:\s+to)?)\s+be\b[^.!?;]*(?:got|found|received)\s+(?!null\b|none\b|str(?:ing)?\b)\S+"),
        re.compile(rf"\b{agg_subj}\b[^.!?;]*\b(?:cannot|must\s+not)\s+be\s+(?:{bad_type}|non[- ]?string(?:\s+value)?)\b"),
    )
    locator_pattern = re.compile(rf"(?<!\bnot\s)(?<!\bno\s)(?<!\bnever\s)\b{bad_adj}\b")
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was)\s+(?:valid|allowed|accepted|preserved)\b", clause) and not re.search(r"\bnot\s+(?:valid|allowed|accepted|preserved)\b", clause):
            continue
        if any(p.search(clause) for p in patterns) or (has_agg_locator and locator_pattern.search(clause)):
            return {"malformed_aggregation_kind"}
    return set()


def malformed_aggregation_kind_diagnostic(message: str, sources: tuple = ()) -> frozenset[str]:
    """Return recognized malformed aggregationKind ERROR facts for harness checks."""
    return frozenset(_malformed_aggregation_kind_facts(message, sources))


def _unresolved_relation_endpoint_facts(message: str) -> set[str]:
    """Read affirmative DK-DIAG-03 relation-endpoint failure ERROR wording without fixing a code."""
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|outside this increment|remains (?:unspecified|deferred|outside))\b",
        wording,
    ):
        return set()
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    while re.search(r"\[[^\[\]]*\]", wording):
        wording = re.sub(r"\[[^\[\]]*\]", "<value>", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(
        r"""(?<!\w)(['"])(propertytype|relation|endpoint|endpoints|association|classifier|null)\1""",
        r"\2",
        wording,
    )
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    wording = " ".join(wording.split())

    disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\b(?:relation|endpoint|endpoints|association|propertytype|classifier)\b",
        r"\b(?:may|might|could)\s+(?:be|have|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\b(?:valid|resolved|resolvable|transformable)\s+or\s+(?:unresolved|unresolvable|invalid|null|missing)\b",
        r"\b(?:unresolved|unresolvable|invalid|null|missing)\s+or\s+(?:valid|resolved|resolvable|transformable)\b",
        r"\b(?:not\s+true|denied)\s+that\b",
        r"\bnot\s+(?:unresolved|unresolvable|malformed|invalid|missing|null|failed|untransformable)\b",
        r"\b(?:generalization|generalizations|categorizer|attribute|package\.contents|class\.properties|class\.literals|relation\.properties|subsettedproperties|redefinedproperties|property\s+inclusion|datatype[- ]valued|void)\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return set()

    endpoint = r"(?:(?:association[- ]?end|endpoint)s?(?:\s+(?:<quoted>|<value>))?)"
    rel_subj = r"(?:relation(?:\s+(?:<quoted>|<value>))?)"
    bad_state = r"(?:unresolved|unresolvable|dangling|null|missing|malformed|invalid|non[- ]classifier)"
    patterns = (
        re.compile(rf"\b{rel_subj}\s+endpoints?\s+(?:cannot|could\s+not)\s+support\s+transformation\b"),
        re.compile(rf"\b{rel_subj}\b[^.!?;]*\b(?:has|had|with|contains?)\s+(?:an?\s+)?{bad_state}\s+(?:association[- ]?end|endpoint)(?:\s+(?:classifier|type|propertytype|reference|id|identifier))?\b"),
        re.compile(rf"\b{rel_subj}\b[^.!?;]*\b{endpoint}\s+(?:has|had|lacks|is\s+missing|is\s+without)\s+(?:(?:a|an|the)\s+)?(?:{bad_state}\s+)?(?:propertytype|classifier|reference|target|id|identifier)\b"),
        re.compile(rf"\b{rel_subj}\b[^.!?;]*\b{endpoint}\s+(?:propertytype|classifier|reference|target|id|identifier)?\s*(?:is|was)\s+(?:explicitly\s+)?{bad_state}\b"),
        re.compile(rf"\b{rel_subj}\b[^.!?;]*\b{endpoint}\s+(?:propertytype|classifier|reference)?\s*(?:cannot|could\s+not|failed\s+to)\s+(?:be\s+)?resolv(?:e|ed)\b"),
        re.compile(rf"\b{endpoint}\s+(?:of|for|on)\s+{rel_subj}[^.!?;]*\b(?:(?:is|was)\s+(?:explicitly\s+)?{bad_state}|(?:cannot|could\s+not)\s+(?:be\s+)?resolv(?:e|ed)|(?:has|had)\s+(?:an?\s+)?{bad_state}\s+(?:propertytype|classifier|reference|target))\b"),
    )
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was|are|were)\s+(?:valid|resolved|resolvable|transformable)\b", clause) and not re.search(
            r"\bnot\s+(?:valid|resolved|resolvable|transformable)\b", clause
        ):
            continue
        if any(p.search(clause) for p in patterns):
            return {"unresolved_relation_endpoint"}
    return set()


def unresolved_relation_endpoint_diagnostic(message: str) -> frozenset[str]:
    """Return recognized DK-DIAG-03 relation-endpoint failure facts for harness checks."""
    return frozenset(_unresolved_relation_endpoint_facts(message))


def _unresolved_property_reference_facts(message: str) -> set[str]:
    """Read affirmative DK-PROP-03 unresolved property-reference ERROR wording without fixing a code."""
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|outside this increment|remains (?:unspecified|deferred|outside))\b",
        wording,
    ):
        return set()
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    while re.search(r"\[[^\[\]]*\]", wording):
        wording = re.sub(r"\[[^\[\]]*\]", "<value>", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(
        r"""(?<!\w)(['"])(subsettedproperties|redefinedproperties|property|attribute|reference)\1""",
        r"\2",
        wording,
    )
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    wording = " ".join(wording.split())

    disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\b(?:property|attribute|reference|subsettedproperties|redefinedproperties)\b",
        r"\b(?:may|might|could)\s+(?:be|have|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\b(?:valid|resolved)\s+or\s+(?:unresolved|invalid)\b",
        r"\b(?:unresolved|invalid)\s+or\s+(?:valid|resolved)\b",
        r"\b(?:not\s+true|denied)\s+that\b",
        r"\bnot\s+(?:an?\s+)?(?:unresolved|unresolvable)\b",
        r"\b(?:is|was|has\s+been)\s+resolved\b",
        r"\b(?:does|did)\s+not\s+(?:emit|produce|generate|report)\b",
        r"\bno\s+unresolved\s+(?:property|attribute)\b",
        r"\b(?:attribute\s+value[- ]type|propertytype|generalization|categorizer|package\.contents|class\.properties|class\.literals|relation\.properties|not\s+a\s+reference\s+collection|unavailable\s+inverse|mixes|mixed)\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return set()

    unresolved_pred = (
        r"(?:is\s+unresolved|was\s+unresolved|(?:cannot|could\s+not)\s+be\s+resolved"
        r"|(?:cannot|could\s+not)\s+supply\s+(?:a\s+)?property\s+expression"
        r"|does\s+not\s+resolve\s+to\s+(?:a\s+)?property\s+expression)"
    )
    patterns = (
        re.compile(rf"\b(?:property|attribute)(?:\s+(?:<quoted>|<value>))?\s+(?:(?:subsettedproperties|redefinedproperties|subsetting|redefinition)\s+)?reference\b[^.!?;]*\b{unresolved_pred}\b"),
        re.compile(rf"\b(?:subsettedproperties|redefinedproperties)\s+reference\b[^.!?;]*\b{unresolved_pred}\b"),
        re.compile(r"\bunresolved\s+(?:property|attribute)(?:\s+(?:subsettedproperties|redefinedproperties|subsetting|redefinition))?\s+reference\b"),
    )
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was)\s+valid\b", clause):
            continue
        if any(p.search(clause) for p in patterns):
            return {"unresolved_property_reference"}
    return set()


def unresolved_property_reference_diagnostic(message: str) -> frozenset[str]:
    """Return recognized DK-PROP-03 unresolved property-reference facts for harness checks."""
    return frozenset(_unresolved_property_reference_facts(message))


def _normalize_stereotype_policy_message(message: str) -> str:
    wording = message.casefold().replace("`", "").replace("’", "'")
    if re.search(
        r"\b(?:unexpected internal|not implemented|unimplemented|outside the decided baseline"
        r"|outside bi-w1|outside this increment|remains (?:unspecified|deferred|outside)"
        r"|(?:has|have) no assigned (?:baseline )?mapping)\b",
        wording,
    ):
        return ""
    wording = re.sub(r"\bcan't\b", "cannot", wording)
    wording = re.sub(r"n't\b", " not", wording)
    while re.search(r"\[[^\[\]]*\]", wording):
        wording = re.sub(r"\[[^\[\]]*\]", "<value>", wording)
    while re.search(r"\{[^{}]*\}", wording):
        wording = re.sub(r"\{[^{}]*\}", "<value>", wording)
    wording = re.sub(r"(?<!\w)(?:''|\"\"|'\s+'|\"\s+\")(?=$|[\s.,;:)!?])", "<blank_quoted>", wording)
    wording = re.sub(
        r"""(?<!\w)(['"])(stereotype|class|relation|property|null|literal|literals|enumeration|value|id|identifier)\1""",
        r"\2",
        wording,
    )
    wording = re.sub(r"""(?<!\w)(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")(?=$|[\s.,;:)!?])""", "<quoted>", wording)
    return " ".join(wording.split())


def _missing_stereotype_facts(message: str) -> set[str]:
    """Read affirmative DK-DIAG-06 missing-stereotype ERROR wording without fixing a code."""
    wording = _normalize_stereotype_policy_message(message)
    if not wording or "stereotype" not in wording:
        return set()
    disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\bstereotype\b",
        r"\b(?:may|might|could)\s+(?:be|have|contain|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\bnot\s+(?:missing|absent|omitted|rejected|required)\b",
        r"\bno\s+(?:missing|absent)\s+stereotype\b",
        r"\b(?:missing|absent)\s+stereotype\b[^.!?;]*\b(?:is|was|are|were)\s+(?:accepted|allowed|permitted|valid)\b",
        r"\b(?:malformed|invalid|non[- ]?string|empty|blank|whitespace(?:-only)?|unrecognized|unknown|custom|incompatible)\b",
        r"\bdatatype[- ]valued\b|\brequires\s+(?:an?\s+)?(?:owl:)?object[- ]?propert(?:y|ies)\b",
        rf"\b(?:name|description|languagestring|project\s+languages|generalizations|categorizer|cardinality|propertytype|order|package\.contents|class\.properties|class\.literals|relation\.properties|{'|'.join(_BOOLEAN_FLAG_NAMES)})\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return set()
    patterns = (
        re.compile(r"\b(?:missing|absent|omitted)\s+(?:required\s+)?stereotype\b"),
        re.compile(r"\bstereotype(?:\s+(?:field|value))?\s+(?:is|was)\s+(?:missing|absent|omitted|not\s+(?:present|supplied|provided))\b"),
        re.compile(r"\b(?:lacks?|is\s+without|has\s+no|does\s+not\s+(?:have|supply|provide))\s+(?:a\s+)?(?:required\s+)?stereotype\b"),
        re.compile(r"\brequired\s+stereotype\s+(?:is|was)\s+(?:missing|absent|null|none|not\s+(?:present|supplied|provided))\b"),
        re.compile(r"\bnull\s+stereotype\b[^.!?;]*\b(?:rejected|not\s+(?:allowed|permitted|accepted)|requires?\s+(?:a\s+)?known\s+stereotype)\b"),
    )
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was|are|were)\s+(?:valid|allowed|accepted|permitted|recognized)\b", clause) and not re.search(
            r"\bnot\s+(?:valid|allowed|accepted|permitted|recognized)\b", clause
        ):
            continue
        if any(p.search(clause) for p in patterns):
            return {"missing_stereotype"}
    return set()


def missing_stereotype_diagnostic(message: str) -> frozenset[str]:
    """Return recognized DK-DIAG-06 missing-stereotype facts for harness checks."""
    return frozenset(_missing_stereotype_facts(message))


def _unrecognized_stereotype_facts(message: str) -> set[str]:
    """Read affirmative DK-DIAG-06 unrecognized-stereotype wording without fixing a code."""
    wording = _normalize_stereotype_policy_message(message)
    if not wording or "stereotype" not in wording:
        return set()
    disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\bstereotype\b",
        r"\b(?:may|might|could)\s+(?:be|have|contain|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\bnot\s+(?:unrecognized|unknown|custom|rejected)\b",
        r"\bno\s+(?:unrecognized|unknown)\s+stereotype\b",
        r"\b(?:missing|absent)\s+stereotype\b",
        r"\b(?:malformed|non[- ]?string|empty|blank|whitespace(?:-only)?)\b",
        r"\bdatatype[- ]valued\b|\brequires\s+(?:an?\s+)?(?:owl:)?object[- ]?propert(?:y|ies)\b",
        r"\b(?:unrecognized|unknown)\s+(?:input\s+)?(?:field|fields|element|elements|information)\b",
        rf"\b(?:name|description|languagestring|project\s+languages|generalizations|categorizer|cardinality|propertytype|order|package\.contents|class\.properties|class\.literals|relation\.properties|{'|'.join(_BOOLEAN_FLAG_NAMES)})\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return set()
    patterns = (
        re.compile(r"\b(?:unrecognized|unknown|unsupported)\s+(?:custom\s+)?stereotype\b"),
        re.compile(r"\bstereotype(?:\s+(?:field|value))?(?:\s+(?:<quoted>|<value>))?\s+(?:is|was)\s+(?:unrecognized|unknown|not\s+(?:recognized|known))\b"),
        re.compile(r"\b(?:has|had|uses?|used|carries|with)\s+(?:an?\s+)?(?:unrecognized|unknown)\s+(?:custom\s+)?stereotype\b"),
        re.compile(
            r"\bcustom\s+stereotype(?:\s+(?:<quoted>|<value>))?"
            r"(?:\s+(?:on|of|for|in)\s+(?:class|relation|property)(?:\s+(?:<quoted>|<value>))?)?"
            r"\s+(?:is|was)\s+(?:rejected|not\s+(?:allowed|permitted|accepted))\b"
        ),
    )
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was|are|were)\s+(?:valid|recognized|known)\b", clause) and not re.search(
            r"\bnot\s+(?:valid|recognized|known)\b", clause
        ):
            continue
        if any(p.search(clause) for p in patterns):
            return {"unrecognized_stereotype"}
    return set()


def unrecognized_stereotype_diagnostic(message: str) -> frozenset[str]:
    """Return recognized DK-DIAG-06 unrecognized-stereotype facts for harness checks."""
    return frozenset(_unrecognized_stereotype_facts(message))


def _invalid_enumeration_value_facts(message: str) -> set[str]:
    """Read affirmative DK-CLS-11/DK-DIAG-13 untransformable enumeration-value ERROR wording."""
    wording = _normalize_stereotype_policy_message(message)
    if not wording or not ("enumeration" in wording or "literal" in wording):
        return set()
    disqualifiers = (
        r"\b(?:if|whether|unless|when|whenever)\b[^.!?;]*\b(?:enumeration|literal|value)\b",
        r"\b(?:may|might|could)\s+(?:be|have|contain|fail)\b",
        r"\b(?:may|might|could)\s+or\s+(?:may|might|could)\s+not\b",
        r"\bnot\s+(?:untransformable|invalid|malformed|unusable)\b",
        r"\bnon[- ]?enumeration\b|\boutside\s+(?:an?\s+)?enumerations?\b|\bnot\s+(?:an?\s+)?enumeration\b",
        r"\benumeration\s+value[- ]list\b",
        r"\bno\s+enumeration\s+values\s+(?:were\s+)?available\b",
        r"\b(?:enumeration|class)\b[^.!?;]*\bhas\s+no\s+(?:enumeration\s+)?values\b",
        rf"\b(?:stereotype|name|description|languagestring|project\s+languages|generalizations|categorizer|cardinality|propertytype|order|package\.contents|class\.properties|relation\.properties|{'|'.join(_BOOLEAN_FLAG_NAMES)})\b",
    )
    if any(re.search(pattern, wording) for pattern in disqualifiers):
        return set()
    patterns = (
        re.compile(r"\b(?:untransformable|invalid|malformed|unusable)\s+(?:supplied\s+)?enumeration\s+(?:value|literal)\b"),
        re.compile(r"\bsupplied\s+enumeration\s+(?:value|literal)\b[^.!?;]*\b(?:is|was)\s+not\s+(?:a\s+)?(?:valid\s+|transformable\s+)?literal\b"),
        re.compile(
            r"\benumeration\s+(?:value|literal)(?:\s+(?:<quoted>|<value>))?\b[^.!?;]*"
            r"\b(?:(?:is|was)\s+(?:untransformable|invalid|malformed|not\s+(?:a\s+)?literal|missing\s+(?:a\s+)?(?:usable\s+)?(?:source\s+)?(?:id|identifier))"
            r"|lacks?\s+(?:a\s+)?(?:usable\s+)?(?:source\s+)?(?:id|identifier)"
            r"|has\s+(?:an?\s+)?(?:invalid|unusable|missing)\s+(?:source\s+)?(?:id|identifier))\b"
        ),
    )
    for clause in re.split(r"[.!?;]+", wording):
        clause = clause.strip()
        if not clause:
            continue
        if re.search(r"\b(?:is|was|are|were)\s+(?:valid|transformable|usable)\b", clause) and not re.search(
            r"\bnot\s+(?:valid|transformable|usable)\b", clause
        ):
            continue
        if any(p.search(clause) for p in patterns):
            return {"invalid_enumeration_value"}
    return set()


def invalid_enumeration_value_diagnostic(message: str) -> frozenset[str]:
    """Return recognized DK-CLS-11/DK-DIAG-13 invalid-enumeration-value facts for harness checks."""
    return frozenset(_invalid_enumeration_value_facts(message))


def _enumeration_list_subject(event):
    """Preserve explicit enumeration IDs before general wording normalization.

    The list reader combines facts into one subject's observation. Implicit
    subjects require unambiguous Class attribution; explicit subjects must all
    agree and identify a structured Class source. Other locators remain raw.
    """
    sources = {source.identifier for source in event.sources
               if source.element_type == "Class" and isinstance(source.identifier, str)}
    if not sources or any("<enum_subject>" in field.casefold() for field in (event.message, event.effect)):
        return None
    explicit = set()
    subject = re.compile(
        rf"(?P<prefix>\benumeration(?:\s+(?:class|classifier))?)\s+(?P<identifier>{_DIAGNOSTIC_ID_TOKEN})(?=$|[\s.,;:!?])",
        re.I,
    )
    # These are grammatical continuations, not unquoted source IDs.
    reserved = {"class", "classifier", "values", "literals", "literal", "value", "value-list", "closure", "owl",
                "has", "had", "contains", "lacks", "is", "was", "are", "were", "retained", "preserved",
                "and", "without", "not", "must", "should"}

    def preserve(field):
        def replace(match):
            token = match.group("identifier")
            identifier = _diagnostic_identifier(token)
            if token[0] not in "'\"`" and token.casefold() in reserved:
                return match.group(0)
            # Quoting the field name is also valid prose, not necessarily an
            # explicit ID: distinguish it from a named Class followed by a
            # subject predicate or a separate value-list field.
            if (identifier.casefold() in {"literals", "values"} and token[0] in "'\"`"
                    and re.match(r"\s+(?:field|collection|list|container|must|should|are|were|(?:is|was) (?:not an? |malformed\b|invalid\b))\b",
                                 field[match.end():], re.I)):
                return match.group(0)
            explicit.add(identifier)
            return match.group("prefix") + " <enum_subject>"
        return subject.sub(replace, field)

    message, effect = preserve(event.message), preserve(event.effect)
    identities = explicit or sources
    if len(identities) != 1 or not identities <= sources:
        return None
    return message, effect, next(iter(identities))


def _enumeration_list_diagnostic(event):
    """Interpret the complete T3 diagnostic, independently of provisional codes.

    Recognize affirmative clauses in either message or effect. An unfamiliar or
    conflicting clause makes this reading unavailable, rather than silently
    granting credit for a matching fragment. This is a bounded test-side
    interpretation of observed wording, not a prescribed message format.
    """
    stable_codes = {
        "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
        "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY",
    }
    if not isinstance(event.code, str) or not event.code or event.code in stable_codes:
        return None, set()
    if event.severity not in {"WARNING", "ERROR"}:
        return None, set()
    subject = _enumeration_list_subject(event)
    if subject is None:
        return None, set()
    message, effect, identifier = subject
    message, effect = _normalize_container_message(message), _normalize_container_message(effect)
    if (not message and event.message.strip()) or (not effect and event.effect.strip()):
        return None, set()
    wording = message + "; " + effect
    if not re.search(r"\benumeration\b", wording) or re.search(r"\bnon[- ]?enumeration\b", wording):
        return None, set()

    enum = r"(?:the |this |an )?enumeration(?: class| classifier)?(?: <enum_subject>)?"
    values = rf"(?:enumeration(?: <enum_subject>)? )?(?:values|literals)(?: (?:for|of|in) {enum})?"
    closure = r"(?:enumeration(?: <enum_subject>)? )?(?:closure(?: axiom| assertion)?|owl:oneof(?: axiom| assertion| triple)?)"
    omitted = r"(?:omitted|skipped|not (?:emitted|generated|asserted|produced|added|constructed|created))"
    list_subject = r"(?:value[- ]list(?: container| field)?|literal collection|literals(?: field| list| collection| container)?)"
    container = rf"(?:the |this |supplied )?(?:(?:enumeration(?:'s)?(?: <enum_subject>)? )?{list_subject}|{list_subject} (?:for|of|in) {enum})"
    collection = r"(?:a |an )?(?:json )?(?:array|list|collection)(?: of (?:source )?literals?(?: elements| objects| declarations| values)?)?"

    unavailable = (
        rf"(?:there (?:are|were) )?no (?:available |supplied |provided )?{values}(?: (?:are |were |have been |had been |could be )?(?:available|supplied|provided|found|obtained))?",
        rf"(?:the )?{values} (?:are |were )?(?:unavailable|absent|missing|not available|not supplied|not provided)",
        rf"(?:there (?:are|were) )?no (?:available |supplied |provided )?(?:values|literals) (?:are |were |have been )?(?:available|provided|supplied) (?:for|in) {enum}",
        rf"{enum} (?:has|had|contains) no (?:available |supplied |provided )?(?:values|literals)",
        rf"{enum} lacks (?:available |supplied |provided )?(?:values|literals)",
    )
    no_closure = (
        rf"(?:the |its )?{closure} (?:is |was |has been |will be )?{omitted}",
        rf"no {closure} (?:is |was |has been )?(?:emitted|generated|asserted|produced|added|constructed|created)",
        rf"(?:omit(?:ting|ted)|skip(?:ping|ped)) (?:the )?{closure}",
        rf"{enum} (?:is|was) not closed",
    )
    retained_without_closure = rf"{enum} (?:is |was )?(?:retained|preserved) without (?:the )?{closure}"
    malformed = (
        rf"{container} (?:must be|should be|is required to be|is expected to be) {collection}",
        rf"{container} (?:is|was|are|were) (?:malformed|invalid|non[- ]?array|not {collection})",
        rf"{container} (?:has|contains) (?:a )?non[- ]?array value",
        rf"{enum} (?:has|contains) (?:a |an )?(?:malformed|invalid|non[- ]?array) (?:value[- ]list|literals field|literal collection)",
        rf"(?:malformed|invalid|non[- ]?array) {container}(?: (?:is |was )?omitted)?",
    )
    # These are independently meaningful, compatible supplementary claims;
    # they cannot by themselves establish the condition. In particular the
    # optional owned-Property clarification must not be required for credit.
    supplementary = r"(?:enumeration[- ]owned |owned )?properties (?:are|were) not (?:reinterpreted|interpreted|treated|used) as (?:enumeration )?values"
    retention = (
        rf"{enum}(?: and (?:independently applicable |independent |other )?mappings)? (?:are |is |were |was )?(?:retained|preserved)",
        rf"(?:retain(?:ed|ing)|preserv(?:ed|ing)) {enum}(?: and (?:independently applicable |independent |other )?mappings)?",
        r"(?:independently applicable |independent )?mappings (?:are|were) (?:retained|preserved)",
        r"(?:independently |successfully )?transformable information (?:is |was )?(?:retained|preserved)",
    )
    malformed_details = (rf"(?:expected|required) {collection}",
                         r"(?:was|is|got|received) (?:a |an )?(?:string|object|number|boolean)(?: value)?",
                         r"affected (?:output|information) (?:is |was )?omitted")
    # Split complete assertions, not lexical occurrences of 'and' inside the
    # retained-class/mappings claim. A contrast marker does not erase its claim.
    divider = (r"[.!?;]+|:\s+|\s+[—–]\s+|\s+because\s+|,\s*(?=(?:and|so|thus|therefore|however|but|consequently|closure|enumeration closure|its closure)\b)"
               r"|\s+and\s+(?=(?:so |thus |therefore )?(?:the |its |no |enumeration |closure |owl:oneof))")
    clauses = [(clause, False) for clause in re.split(divider, message)] + [(clause, True) for clause in re.split(divider, effect)]
    facts = set()
    aborted = continued = False
    effect_facts = set()
    for clause, in_effect in clauses:
        clause = re.sub(r"^(?:(?:and|so|thus|therefore|however|but|consequently|because|as a result)\b[ ,]*)+", "", clause.strip())
        if not clause:
            continue
        if any(re.fullmatch(pattern, clause) for pattern in unavailable):
            facts.add("no_values_available")
        elif any(re.fullmatch(pattern, clause) for pattern in no_closure):
            facts.add("closure_omitted")
        elif re.fullmatch(retained_without_closure, clause):
            facts.add("closure_omitted")
            continued = True
            if in_effect:
                effect_facts.add("conversion_continued")
        elif any(re.fullmatch(pattern, clause) for pattern in malformed):
            facts.add("malformed_enumeration_values")
        elif re.fullmatch(r"(?:(?:the )?(?:conversion|transformation) (?:is |was )?)?aborted|no ontology (?:is|was) (?:delivered|returned|produced)", clause):
            aborted = True
            if in_effect:
                effect_facts.add("conversion_aborted")
        elif (re.fullmatch(r"(?:the )?(?:conversion|transformation|processing) (?:continues|continued|completes|completed)(?: with (?:errors|(?:successfully |independently )?transformable information))?", clause)
              or any(re.fullmatch(pattern, clause) for pattern in retention)):
            continued = True
            if in_effect:
                effect_facts.add("conversion_continued")
        elif not (re.fullmatch(supplementary, clause)
                  or (event.severity == "ERROR" and any(re.fullmatch(pattern, clause) for pattern in malformed_details))):
            return None, set()
    if event.severity == "WARNING" and not aborted and facts == {"no_values_available", "closure_omitted"}:
        return "enumeration_values_unavailable", facts | effect_facts | {"enumeration_subject:" + identifier}
    if (event.severity == "ERROR" and not (aborted and continued)
            and "malformed_enumeration_values" in facts and "no_values_available" not in facts and effect_facts):
        return "malformed_enumeration_values", facts | effect_facts | {"enumeration_subject:" + identifier}
    return None, set()


def _material_naming_diagnostic(event):
    """Read DK-REL-05 meaning from one event, without fixing provisional codes.

    Complete affirmative clauses are recognized in either field. Unknown or
    conflicting claims do not earn credit. Preserve explicit subject IDs
    before folding prose; do not combine conditions about different subjects.
    """
    stable_codes = {
        "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
        "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY",
    }
    if not isinstance(event.code, str) or not event.code or event.code in stable_codes:
        return None, set()
    if event.severity not in {"INFO", "WARNING", "ERROR"}:
        return None, set()
    raw = event.message + "; " + event.effect
    if not re.search(r"\bgrounding relator\b", raw, re.I) or "<naming_subject>" in raw.casefold():
        return None, set()
    relation_ids = {s.identifier for s in event.sources if s.element_type == "Relation" and isinstance(s.identifier, str)}
    relator_ids = {s.identifier for s in event.sources if s.element_type == "Class" and isinstance(s.identifier, str)}
    explicit = {"Relation": set(), "Class": set()}
    subject = re.compile(
        rf"(?P<prefix>\b(?:material )?relation|\bgrounding relator)\s+(?P<identifier>{_DIAGNOSTIC_ID_TOKEN})(?=$|[\s.,;:!?])",
        re.I,
    )
    reserved = {"name", "has", "had", "is", "was", "supplies", "provides", "determines", "could", "can",
                "cannot", "retains", "retained", "preserved", "uses", "falls", "and", "original"}

    def preserve(match):
        token = match.group("identifier")
        if token[0] not in "'\"`" and token.casefold() in reserved:
            return match.group(0)
        kind = "Class" if match.group("prefix").casefold() == "grounding relator" else "Relation"
        explicit[kind].add(_diagnostic_identifier(token))
        return match.group("prefix") + " <naming_subject>"

    wording = " ".join(subject.sub(preserve, raw).casefold().replace("`", "").split())
    if (len(explicit["Relation"]) > 1 or len(explicit["Class"]) > 1
            or not explicit["Relation"] <= relation_ids or not explicit["Class"] <= relator_ids):
        return None, set()

    relator = r"(?:the |a |an )?(?:usable |unique |resolved )*grounding relator(?: <naming_subject>)?(?: name)?"
    relation = r"(?:the )?(?:material )?relation(?: <naming_subject>)?"
    property_name = r"(?:the )?(?:lexical )?material[- ](?:property|relation) name"
    fallback = r"source[- ]target (?:naming|fallback)"
    grounded = (
        rf"{relator} (?:supplies|provides|determines) {property_name}",
        rf"{property_name} (?:is|was) derived from {relator}",
        rf"{relation} (?:is|was) named (?:from|using|after) {relator}",
    )
    unavailable = (
        rf"{relator} (?:is|was) (?:unavailable|missing|not available|not usable|not resolvable)",
        rf"no (?:usable |unique )*grounding relator(?: name)? (?:is|was|could be|can be) (?:available|resolved|found)(?: for {relation})?",
        rf"{relation} (?:has|had) no (?:usable |unique )*grounding relator(?: name)?",
    )
    endpoint_naming = (
        rf"(?:the )?(?:material )?property (?:is |was )?retained with {fallback}",
        rf"{fallback} (?:is |was )?used(?: for {relation})?",
        rf"{relation} (?:uses|falls back to) {fallback}",
    )
    retained = (
        r"(?:the )?(?:material )?property retains (?:the )?material relation's original source and target",
        rf"{relation}(?:'s)? (?:original )?(?:source and target|source[- ]target direction) (?:are|is|were|was) retained",
        r"ordinary primary-property mapping retained",
        r"(?:conversion|transformation|processing) (?:continues|continued|completes|completed)",
    )
    clauses = re.split(r"[.!?;]+|,\s*(?=(?:and|so|thus|therefore|however|but)\b)|\s+and\s+(?=(?:source[- ]target|the material relation|material property))", wording)
    facts = set()
    for clause in clauses:
        clause = re.sub(r"^(?:(?:and|so|thus|therefore|however|but)\b[ ,]*)+", "", clause.strip())
        if not clause:
            continue
        if any(re.fullmatch(pattern, clause) for pattern in grounded):
            facts.add("relator_naming")
        elif any(re.fullmatch(pattern, clause) for pattern in unavailable):
            facts.add("unavailable_grounding_relator")
        elif any(re.fullmatch(pattern, clause) for pattern in endpoint_naming):
            facts.add("source_target_naming")
        elif not any(re.fullmatch(pattern, clause) for pattern in retained):
            return None, set()
    affected = explicit["Relation"] or relation_ids
    if len(affected) == 1:
        facts.add("material_relation:" + next(iter(affected)))
    if ("relator_naming" in facts and not {"unavailable_grounding_relator", "source_target_naming"} & facts):
        return "relator_naming", facts
    if "unavailable_grounding_relator" in facts and "relator_naming" not in facts:
        return "unavailable_grounding_relator", facts
    return None, set()


def _diagnostic_observation(event, kind, facts):
    ids = tuple(source.identifier for source in event.sources if source.identifier is not None)
    return Diagnostic(
        event.severity, kind, event.message + " " + event.effect,
        source_ids=ids,
        source_types=tuple(source.element_type for source in event.sources if source.element_type is not None),
        generated_iris=() if event.generated_iri is None else (event.generated_iri,),
        facts=frozenset(facts), raw=event, identified_sources=ids,
        code=event.code,
    )


def _observed_diagnostics(events, *, retain_unclassified=False):
    """Read inspected production fields; retain every event and its raw object.

    Uninterpreted events fail explicitly. Facts below come only from the
    actual message/effect and source locators, never from an input or request.
    """
    observed = []
    for event in events:
        wording = (event.message + " " + event.effect).casefold()
        facts = dkgm_chain_facts(event.message, event.effect)
        enum_kind, enum_facts = _enumeration_list_diagnostic(event)
        if enum_kind is not None:
            facts.update(enum_facts)
            observed.append(_diagnostic_observation(event, enum_kind, facts))
            continue
        material_kind, material_facts = _material_naming_diagnostic(event)
        if material_kind is not None:
            facts.update(material_facts)
            observed.append(_diagnostic_observation(event, material_kind, facts))
            continue
        kind = _DIAGNOSTIC_KINDS.get(event.code)
        if event.severity == "ERROR":
            hierarchy_conditions = {condition for condition, _ in _hierarchy_condition_claims(event.message)}
            if hierarchy_conditions & {"mixed_set", "mixed_edge"}:
                facts.add("mixed_class_relation_hierarchy")
                if kind is None:
                    kind = "mixed_class_relation_hierarchy"
            if "nonbinary_relation" in hierarchy_conditions:
                facts.add("relation_properties_non_binary")
                if kind is None:
                    kind = "failed_relation"
            if "unresolved_general_reference" in hierarchy_conditions:
                facts.add("unresolved_general_reference")
                if kind is None:
                    kind = "failed_relation_generalization"
        if event.severity == "ERROR" and _nonclassifier_hierarchy_claim(event.message):
            facts.add("nonclassifier_hierarchy_endpoint")
            if kind is None:
                kind = "nonclassifier_hierarchy_endpoint"
        membership_facts = _generalization_membership_facts(event.message) if event.severity == "ERROR" else set()
        if membership_facts:
            facts.update(membership_facts)
            if kind is None:
                kind = "unusable_generalization_membership"
        categorizer_facts = (_unusable_categorizer_facts(event.message)
                             if event.severity == "ERROR" and event.code != "INTERNAL_TRANSFORMATION_FAILURE"
                             else set())
        if categorizer_facts:
            facts.update(categorizer_facts)
            if kind is None:
                kind = "unusable_categorizer"
        rel_categorizer_facts = (_inapplicable_relation_categorizer_facts(event.message)
                                 if event.severity == "ERROR" and event.code != "INTERNAL_TRANSFORMATION_FAILURE"
                                 else set())
        if rel_categorizer_facts:
            facts.update(rel_categorizer_facts)
            if kind is None:
                kind = "inapplicable_relation_categorizer"
        attr_type_facts = (_unresolved_attribute_type_facts(event.message)
                           if event.severity == "ERROR" and event.code != "INTERNAL_TRANSFORMATION_FAILURE"
                           else set())
        if attr_type_facts:
            facts.update(attr_type_facts)
            if kind is None:
                kind = "unresolved_attribute_type"
        elif kind == "unresolved_attribute_type":
            facts.add("unresolved_attribute_type")
        if (event.severity == "ERROR" and event.code != "INTERNAL_TRANSFORMATION_FAILURE"
                and absent_attribute_property_type_diagnostic(event.message)):
            facts.add("absent_attribute_property_type")
            if kind is None:
                kind = "absent_attribute_property_type"
        owner_missing_facts = (_attribute_owner_without_local_class_facts(event.message, event.effect)
                               if event.severity == "ERROR" and event.code != "INTERNAL_TRANSFORMATION_FAILURE"
                               else set())
        if owner_missing_facts:
            facts.update(owner_missing_facts)
            if kind is None:
                kind = "attribute_owner_without_local_class"
        if event.code != "INTERNAL_TRANSFORMATION_FAILURE":
            if event.severity == "ERROR":
                missing_stereo_facts = _missing_stereotype_facts(event.message)
                if missing_stereo_facts:
                    facts.update(missing_stereo_facts)
                    if kind is None:
                        kind = "missing_stereotype"
                invalid_enum_facts = _invalid_enumeration_value_facts(event.message)
                if invalid_enum_facts:
                    facts.update(invalid_enum_facts)
                    if kind is None:
                        kind = "invalid_enumeration_value"
            if event.severity in {"ERROR", "WARNING"}:
                unrec_stereo_facts = _unrecognized_stereotype_facts(event.message)
                if unrec_stereo_facts:
                    facts.update(unrec_stereo_facts)
                    if kind is None:
                        kind = "unrecognized_stereotype"
            rel_kind, rel_facts = _rd02_datatype_relation_facts(event.severity, event.message, event.effect)
            if rel_facts:
                facts.update(rel_facts)
                if kind is None:
                    kind = rel_kind
            mixed_kind, mixed_facts = _rd02_mixed_kind_facts(event.severity, event.message, event.effect)
            if mixed_facts:
                facts.update(mixed_facts)
                if kind is None:
                    kind = mixed_kind
            if event.severity == "ERROR":
                rel_prop_facts = _relation_properties_container_facts(event.message)
                if rel_prop_facts:
                    facts.update(rel_prop_facts)
                    if kind is None:
                        kind = "failed_relation"
        _structural_skip = {
            "INTERNAL_TRANSFORMATION_FAILURE", "UNKNOWN_INFORMATION", "DUPLICATE_SOURCE_ID",
            "MISSING_STEREOTYPE", "UNRECOGNIZED_STEREOTYPE", "MISSING_SOURCE_ID",
            "INVALID_SOURCE_ID", "UNPROCESSABLE_DOCUMENT", "AMBIGUOUS_PROJECT_LANGUAGE",
        }
        if (event.severity == "ERROR" and event.code not in _structural_skip
                and kind not in {"missing_stereotype", "unrecognized_stereotype", "invalid_enumeration_value"}):
            rel_endpoint_facts = _unresolved_relation_endpoint_facts(event.message)
            if rel_endpoint_facts:
                facts.update(rel_endpoint_facts)
                if kind is None:
                    kind = "failed_relation"
            prop_ref_facts = _unresolved_property_reference_facts(event.message)
            if prop_ref_facts:
                facts.update(prop_ref_facts)
                if kind is None:
                    kind = "unresolved_property_reference"
            elif kind == "unresolved_property_reference":
                facts.add("unresolved_property_reference")
            cls_prop_facts = _class_properties_container_facts(event.message)
            if cls_prop_facts:
                facts.update(cls_prop_facts)
                if kind is None:
                    kind = "malformed_class_properties"
            non_enum_facts = _non_enum_literals_facts(event.message)
            if non_enum_facts:
                facts.update(non_enum_facts)
                if kind is None:
                    kind = "invalid_non_enumeration_literals"
            pkg_entry_facts = _package_contents_entry_facts(event.message, event.sources)
            if pkg_entry_facts:
                facts.update(pkg_entry_facts)
                if kind is None:
                    kind = "invalid_package_contents_entry"
            proj_lang_facts = _project_languages_facts(event.message)
            if proj_lang_facts:
                facts.update(proj_lang_facts)
                if kind is None:
                    kind = "malformed_project_languages"
            textual_facts = _textual_carrier_facts(event.message, event.sources)
            if textual_facts:
                facts.update(textual_facts)
                if kind is None:
                    kind = "malformed_textual_carrier"
            stereo_facts = _malformed_stereotype_facts(event.message, event.sources)
            if stereo_facts:
                facts.update(stereo_facts)
                if kind is None:
                    kind = "malformed_stereotype"
            flag_facts = _malformed_boolean_flag_facts(event.message, event.sources)
            if flag_facts:
                facts.update(flag_facts)
                if kind is None:
                    kind = "malformed_boolean_flag"
            order_facts = _malformed_class_order_facts(event.message, event.sources)
            if order_facts:
                facts.update(order_facts)
                if kind is None:
                    kind = "malformed_class_order"
            agg_facts = _malformed_aggregation_kind_facts(event.message, event.sources)
            if agg_facts:
                facts.update(agg_facts)
                if kind is None:
                    kind = "malformed_aggregation_kind"
        if kind is None:
            if (event.severity == "ERROR" and
                    (re.search(r"\bpackage\b", event.message, re.I)
                     or any(source.element_type == "Package" for source in event.sources)) and
                    re.search(r"\bcontents\b", event.message, re.I)):
                kind = "malformed_package_contents"
        if kind is None:
            if not facts and not retain_unclassified:
                raise ImplementationUnavailable(f"Diagnostic interpretation not bound: {event.code}")
            kind = "dkgm_chain_omission" if facts else "unclassified"
        if event.code in {"RELATION_NAMING", "UNMAPPED_RELATION_STEREOTYPE"}:
            # Interpret each meaning in the bound native rendering. One
            # message/effect can report both, regardless of its primary code.
            if re.search(r"\bsource-target (?:naming|fallback) (?:is |was )?used\b", wording):
                facts.add("source_target_naming")
            if re.search(r"\bsemantics are (?:only )?partially (?:translated|represented)\b", wording):
                facts.add("residual_relation_semantics")
            if not facts and "target-end role supplies its lexical name" not in wording:
                raise ImplementationUnavailable(
                    f"Relation warning meaning needs interpretation: {event.message!r}"
                )
        if event.code == "MISSING_CLASS_NAME":
            # The inspected producer uses repr() for both the opaque ID and
            # supplied stereotype. Read the reported literal, never the source
            # fixture or a presumed default; quoted delimiters may occur in IDs.
            quoted = r"""(?:'(?:[^'\\]|\\.)*'|"(?:[^"\\]|\\.)*")"""
            match = re.fullmatch(
                rf"Class {quoted}, stereotype (?P<stereotype>{quoted}|None), "
                r"has no usable (?:name-based IRI name|source name)\.",
                event.message,
            )
            if match is None:
                raise ImplementationUnavailable(
                    f"Class naming diagnostic wording needs interpretation: {event.message!r}"
                )
            stereotype = literal_eval(match.group("stereotype"))
            if stereotype is not None:
                facts.add("stereotype:" + stereotype)
        if "aborted" in event.effect.casefold():
            facts.add("conversion_aborted")
        if event.code == "METADATA_INPUT" and "all external metadata omitted" in event.effect.casefold():
            facts.add("external_metadata_omitted")
        if event.code == "DUPLICATE_SOURCE_ID" and len(event.sources) >= 2 and "competing declarations" in wording:
            facts.add("competing_declarations")
        if "preserved as an annotation" in wording:
            facts.add("preserved_as_annotation")
        if "not additionally enforced" in wording:
            facts.add("not_logically_enforced")
        if "missing descriptive name" in wording:
            facts.add("missing_name")
        if event.code == "PLACEHOLDER_BASE":
            if "placeholder namespace" in wording:
                facts.add("placeholder_namespace")
            if "not recommended for publication" in wording:
                facts.add("not_recommended_for_publication")
        if event.code == "SINGLETON_COMPLETENESS":
            if "extensionally equivalent" in wording or "extensions equivalent" in wording:
                facts.add("extensional_equivalence")
            if "identifiers remain distinct" in wording:
                facts.add("distinct_identifiers")
        if event.code == "RELATION_SET_COMPLETENESS" and "coverage is not represented" in wording:
            facts.add("coverage_not_represented")
        if event.code == "ORDERING_ANNOTATION":
            if "ordering is documented" in wording:
                facts.add("preserved_as_annotation")
            if "value order is not represented" in wording:
                facts.add("ordering_not_represented")
        if event.code == "DERIVED_STATUS_ANNOTATION" and "supplies no derivation rule" in wording:
            facts.add("no_derivation_rule_supplied")
        if event.code == "EXTENSIONALITY_ANNOTATION" and "essential-parthood semantics are not enforced" in wording:
            facts.add("essential_parthood_not_enforced")
        if event.code == "VOID_DATATYPE":
            if "void" in wording: facts.add("void")
            if "without a range" in wording: facts.add("range_omitted")
        if event.code == "MATERIAL_CHAIN_COMPATIBILITY":
            effect = event.effect.casefold()
            if "does not guarantee owl 2 dl" in wording or "owl 2 dl conformance is not guaranteed" in wording:
                facts.add("not_dl_guarantee")
            if "omission policy applied" in effect:
                facts.add("omission_policy_applied")
            if "omitted affected" in effect:
                if "cardinality restrictions" in effect: facts.add("cardinalities_omitted")
                if "property-disjointness axioms" in effect: facts.add("property_disjointness_omitted")
            if "constraints preserved" in effect:
                facts.add("constraints_preserved")
            if "may place the output outside owl 2 dl" in wording:
                facts.add("possible_owl_dl_incompatibility")
        if event.code == "MATERIAL_CHAIN_AMBIGUITY":
            if "multiple matching" in wording:
                facts.add("ambiguous_correspondence")
            if "same-class material endpoints cannot be assigned uniquely" in wording:
                facts.add("same_class_occurrences_unassigned")
        if event.code == "DISCARDED_INSTANTIATION_INFORMATION":
            msg = event.message.casefold()
            eff = event.effect.casefold()
            if "association identifier" in msg:
                facts.add("discarded_identifier")
            if "association name" in msg:
                facts.add("discarded_association_name")
            if "role names" in msg:
                facts.add("discarded_role_names")
            if "multiplicities" in msg:
                facts.add("discarded_multiplicities")
            if "association-level characteristics" in msg or "association description" in msg:
                facts.add("discarded_characteristics")
            if "no association or property resource" in eff or "not materialized" in eff:
                facts.add("association_data_not_materialized")
        if event.code == "AMBIGUOUS_PROJECT_LANGUAGE":
            if "multiple project languages" in wording:
                facts.add("multiple_project_languages")
            if "unresolved" in wording:
                facts.add("language_unresolved")
        if event.code == "UNSUPPORTED_RELATION_CONNECTOR":
            if "no accepted mapping" in wording:
                facts.add("no_accepted_endpoint_mapping")
        observed.append(_diagnostic_observation(event, kind, facts))
    return tuple(observed)


_STANDARD_METADATA_PREFIXES = (
    "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "http://www.w3.org/2000/01/rdf-schema#",
    "http://www.w3.org/2002/07/owl#",
    "http://www.w3.org/2001/XMLSchema#",
    "http://purl.org/dc/terms/",
    "http://purl.org/dc/elements/1.1/",
    "http://www.w3.org/ns/dcat#",
    "https://w3id.org/mod#",
    "http://www.w3.org/ns/prov#",
    "http://spdx.org/rdf/terms#",
    "http://schema.org/",
    "https://schema.org/",
    "http://purl.org/vocab/vann/",
    "http://www.w3.org/2004/02/skos/core#",
    "http://xmlns.com/foaf/0.1/",
)


def read_rdf_provenance(ontology_graph, provenance_graph=None, provenance_mode=None):
    """Read provenance roles, configuration, software version and artifact evidence from actual RDF."""
    import yaml
    from rdflib import Namespace
    from rdflib.namespace import DCTERMS, OWL, PROV, RDF

    if ontology_graph is None and provenance_graph is None:
        return {}
    spdx = Namespace("http://spdx.org/rdf/terms#")
    schema_prefixes = ("http://schema.org/", "https://schema.org/")
    prov_ns = str(PROV)
    spdx_ns = str(spdx)
    provenance_types = {
        PROV.Activity, PROV.Entity, PROV.SoftwareAgent, spdx.Checksum,
        URIRef("http://schema.org/SoftwareApplication"),
        URIRef("https://schema.org/SoftwareApplication"),
    }
    provenance_links = {PROV.wasGeneratedBy, PROV.used, PROV.wasAssociatedWith, spdx.checksum}
    roots = set(ontology_graph.subjects(RDF.type, OWL.Ontology)) if ontology_graph is not None else set()

    def execution_activities(graph):
        return {activity for root in roots for activity in graph.objects(root, PROV.wasGeneratedBy)
                if (activity, RDF.type, PROV.Activity) in graph}

    def ontology_provenance_triples(graph):
        if graph is None:
            return ()
        subjects = set()
        for rdf_type in provenance_types:
            subjects.update(graph.subjects(RDF.type, rdf_type))
        for link in provenance_links:
            subjects.update(graph.objects(None, link))
        subjects.update(graph.subjects(DCTERMS.isFormatOf, None))
        activities = execution_activities(graph)
        inputs = {entity for activity in activities for entity in graph.objects(activity, PROV.used)
                  if (entity, RDF.type, PROV.Entity) in graph}
        outputs = {entity for root in roots for entity in graph.subjects(DCTERMS.isFormatOf, root)
                   if (entity, RDF.type, PROV.Entity) in graph
                   and activities.intersection(graph.objects(entity, PROV.wasGeneratedBy))}
        # These IRIs can also be mapped from ordinary source properties. A
        # declaration belongs in provenance evidence only when the graph uses it there.
        dcterms_declarations = set()
        if any(isinstance(value, Literal) for entity in inputs | outputs
               for value in graph.objects(entity, DCTERMS.format)):
            dcterms_declarations.add((DCTERMS.format, RDF.type, OWL.DatatypeProperty))
        if outputs:
            dcterms_declarations.add((DCTERMS.isFormatOf, RDF.type, OWL.ObjectProperty))
        found = []
        for s, p, o in graph:
            if (s in subjects or p in {DCTERMS.isFormatOf, DCTERMS.format}
                    or (s, p, o) in dcterms_declarations
                    or any(isinstance(term, URIRef) and (
                        str(term).startswith(prov_ns) or str(term).startswith(spdx_ns)
                        or str(term).startswith(schema_prefixes)
                    ) for term in (s, p, o))):
                found.append((s, p, o))
        return tuple(found), subjects

    ont_prov_triples, ont_prov_subjects = (
        ontology_provenance_triples(ontology_graph) if ontology_graph is not None else ((), set())
    )
    transformation_provenance_output = (
        tuple(provenance_graph) + ont_prov_triples
        if provenance_graph is not None
        else ont_prov_triples
    )

    directkg_predicates = set()
    if provenance_graph is not None:
        for _, predicate, _ in provenance_graph:
            text = str(predicate)
            lowered = text.casefold()
            if ("directkg" in lowered or "dkgm" in lowered or "ontouml" in lowered
                    or not text.startswith(_STANDARD_METADATA_PREFIXES)):
                directkg_predicates.add(predicate)
    if ontology_graph is not None:
        checked_subjects = roots | ont_prov_subjects
        for subject, predicate, _ in ontology_graph:
            text = str(predicate)
            lowered = text.casefold()
            if "directkg" in lowered or "dkgm" in lowered or "ontouml" in lowered:
                directkg_predicates.add(predicate)
            elif subject in checked_subjects and not text.startswith(_STANDARD_METADATA_PREFIXES):
                directkg_predicates.add(predicate)

    graph = provenance_graph if provenance_graph is not None else ontology_graph
    activities = tuple(sorted(execution_activities(graph), key=str))
    software = tuple(sorted({
        agent
        for activity in activities
        for agent in graph.objects(activity, PROV.wasAssociatedWith)
        if (agent, RDF.type, PROV.SoftwareAgent) in graph
        and any((agent, RDF.type, URIRef(ns + "SoftwareApplication")) in graph for ns in schema_prefixes)
        and any("directkg" in str(term).lower()
                for _, _, obj in graph.triples((agent, None, None))
                for term in (agent, obj))
    }, key=str))
    versions = {
        str(val)
        for agent in software
        for ns in schema_prefixes
        for val in graph.objects(agent, URIRef(ns + "softwareVersion"))
        if isinstance(val, Literal) and str(val)
    }
    if len(versions) > 1:
        raise ImplementationUnavailable("Conflicting native softwareVersion literals in provenance")
    software_version = next(iter(versions), None)

    used = {
        entity
        for activity in activities
        for entity in graph.objects(activity, PROV.used)
        if (entity, RDF.type, PROV.Entity) in graph
    }
    configurations = tuple(sorted({
        entity for entity in used if list(graph.objects(entity, PROV.value))
    }, key=str))
    values = {literal for entity in configurations for literal in graph.objects(entity, PROV.value)}
    if len(values) > 1:
        raise ImplementationUnavailable("Interpret multiple native output configuration literals")
    literal = next(iter(values), None)
    settings = None
    if literal is not None:
        settings = yaml.safe_load(str(literal))
        if not isinstance(settings, dict):
            raise ImplementationUnavailable("Read the actual native configuration YAML mapping")
    config_formats = {
        str(fmt) for entity in configurations for fmt in graph.objects(entity, DCTERMS.format)
    }
    if len(config_formats) > 1:
        raise ImplementationUnavailable("Interpret multiple native configuration format literals")
    raw_cfg_fmt = next(iter(config_formats), None)
    configuration_format = (
        "yaml" if raw_cfg_fmt is not None and "yaml" in raw_cfg_fmt.casefold() else raw_cfg_fmt
    )

    sources = tuple(sorted({
        entity for entity in used
        if entity not in configurations
        and any("json" in str(fmt).casefold() for fmt in graph.objects(entity, DCTERMS.format))
    }, key=str))
    metadata_entities = tuple(sorted({
        entity for entity in used
        if entity not in configurations and entity not in sources
        and any("yaml" in str(fmt).casefold() for fmt in graph.objects(entity, DCTERMS.format))
    }, key=str))
    outputs = tuple(sorted({
        entity for root in roots for entity in graph.subjects(DCTERMS.isFormatOf, root)
    }, key=str))
    triples = tuple(triple for entity in outputs for triple in graph.triples((entity, None, None)))
    schema_names = {URIRef("https://schema.org/name"), URIRef("http://schema.org/name")}
    filenames = {str(value) for _, predicate, value in triples if predicate in schema_names}
    formats = {str(value) for _, predicate, value in triples if predicate == DCTERMS.format}
    if len(filenames) > 1 or len(formats) > 1:
        raise ImplementationUnavailable("Interpret multiple native output artifact names or formats")
    media_type = next(iter(formats), None)
    embedded_output_configuration = (
        tuple(
            (key, value) for key, value in settings.items()
            if key == "output" or key.startswith(("output_", "destination", "ontology_file"))
        )
        if provenance_mode == "embedded" and isinstance(settings, dict)
        else (None if provenance_mode == "embedded" else ())
    )
    return dict(
        provenance_roles={
            "activity": activities,
            "software": software,
            "source": sources,
            "metadata": metadata_entities,
            "configuration": configurations,
            "output": outputs,
        },
        configuration_controls=settings,
        configuration_format=configuration_format,
        configuration_literal=literal,
        software_version=software_version,
        transformation_provenance_output=transformation_provenance_output,
        directkg_metadata_predicates=tuple(sorted(directkg_predicates, key=str)),
        output_artifact_output=triples,
        output_artifact_evidence=triples,
        output_filename=next(iter(filenames), None),
        output_format="turtle" if media_type == "text/turtle" else media_type,
        embedded_output_configuration=embedded_output_configuration,
    )


def _delivery_provenance(result):
    """Read deliverable metadata from the native ontology or separate graph."""
    return read_rdf_provenance(result.ontology, result.provenance, result.provenance_mode)


class _DirectKGInvocation(_UnboundInvocation):
    """Bind native calls and observations; no transformation rules live here."""

    def convert(self, source, *, options, workdir, faults=(), native_diagnostics_only=False):
        if native_diagnostics_only and faults:
            raise ImplementationUnavailable("Native-only Python observation is bound for unfaulted calls")
        transformation_fault = _transformation_fault(faults)
        provenance_fault = faults == (Fault("provenance", "construct"),)
        metadata_fault = _metadata_read_fault(faults)
        if faults and not (transformation_fault or provenance_fault or metadata_fault):
            self._unavailable()
        try:
            from ontouml_directkg import ConfigurationError, convert
        except ImportError as exc:
            raise ImplementationUnavailable("Install the actual DirectKG package before conversion tests") from exc
        request = dict(options)
        if "stereotype_relation_naming" in request:
            value = request.pop("stereotype_relation_naming")
            request["no_stereotype_relation_naming"] = (not value) if type(value) is bool else value
        if "dkgm_vocabulary" in request:
            try:
                inspect.signature(convert).bind(source, **request)
            except TypeError as exc:
                raise ImplementationUnavailable("Bind the public Python DKGM vocabulary mode control") from exc
        # Observe real input/report-writer calls for explicit persistence checks;
        # no input option is used to infer that a report was or was not written.
        with _observe_metadata_output() as metadata, _observe_python_input() as trace:
            injection = (_fail_relation_emission(trace) if transformation_fault == "emit_relations" else
                         _fail_emit_metadata_value_error(trace) if transformation_fault == "emit_metadata" else
                         _fail_result_construction(trace) if transformation_fault == "result_construction" else
                         _force_escaped_id_collision(transformation_fault, trace) if transformation_fault else
                         _fail_required_provenance(trace) if provenance_fault else
                         _fail_metadata_read(metadata_fault.path, trace) if metadata_fault else nullcontext())
            try:
                with injection:
                    result = convert(source, **request)
            except ConfigurationError as exc:
                observed = _BasicObservation(None, None, (), configuration_error=exc)
            else:
                if native_diagnostics_only:
                    # Preserve the native result before any semantic diagnostic
                    # classification. Even a provisional code resembling another
                    # bound code must not trigger its unrelated wording reader.
                    return _NativeInputObservedMetadataPython(
                        result.ontology, result.outcome, (), native=result, provenance=result.provenance,
                        external_metadata_output=_captured_metadata(metadata, result.ontology),
                        conversion_started=trace["conversion_started"], execution_trace=trace,
                        diagnostics_exports=tuple(trace["diagnostics_exports"]))
                observed = _MetadataPythonObservation(
                    result.ontology, result.outcome, _observed_diagnostics(
                        result.diagnostics, retain_unclassified=bool(transformation_fault)),
                    native=result, provenance=result.provenance,
                    external_metadata_output=_captured_metadata(metadata, result.ontology))
        if trace is not None:
            extra = ({"external_metadata_output": observed.external_metadata_output}
                     if observed.native is not None else {})
            has_graphs = observed.native is not None and (
                observed.ontology is not None or observed.provenance is not None
            )
            if has_graphs:
                extra.update(read_rdf_provenance(
                    observed.ontology, observed.provenance, observed.native.provenance_mode
                ))
                extra["sidecar_writes"] = tuple(trace["sidecar_writes"])
            cls = _ProvenanceResultObservation if has_graphs else _InputObservedMetadataPython if extra else _InputObservedPython
            if (provenance_fault or metadata_fault) and observed.native is not None:
                cls = _ProvenanceResultObservedPython if has_graphs else _ProvenanceObservedPython
                if provenance_fault:
                    extra["operations"] = tuple(
                        Operation("provenance", "construct", None, True, call)
                        for call in trace["provenance_probe"]["calls"]
                    )
                else:
                    extra["operations"] = tuple(
                        Operation("metadata", "read", Path(call["path"]), True, call)
                        for call in trace["metadata_read_probe"]["calls"]
                    )
                extra.setdefault("sidecar_writes", tuple(trace["sidecar_writes"]))
            return cls(observed.ontology, observed.outcome, observed.diagnostics,
                configuration_error=observed.configuration_error, native=observed.native,
                provenance=None if observed.native is None else observed.provenance,
                conversion_started=trace["conversion_started"], execution_trace=trace,
                diagnostics_exports=tuple(trace["diagnostics_exports"]), **extra)
        return observed

    def inspect_controls(self):
        """Inspect actions and parameters, and ask the native enum validators."""
        from ontouml_directkg import ConfigurationError, __version__, convert
        from ontouml_directkg.cli import build_parser

        signature = inspect.signature(convert)
        parser = build_parser()
        actions = {flag: action for action in parser._actions for flag in action.option_strings}
        negated = "no_stereotype_relation_naming"

        def semantic_value(name, value):
            return not value if name == negated and isinstance(value, bool) else value

        cli = {}
        python = {}
        rejections = {}
        for flag, action in actions.items():
            choices = None if action.choices is None else tuple(action.choices)
            if action.nargs == 0 and type(action.const) is type(action.default) is bool:
                choices = (action.default, action.const)
            cli[flag] = Control(flag, choices, semantic_value(action.dest, action.default), action,
                                arity=1 if action.nargs is None else action.nargs)

        # These are the enumerated parameters of the inspected Python API.
        # Obtain accepted values from its own validator, independently of CLI choices.
        enumerated = {"iri_strategy", "input_policy", "stereotype_policy", "inverse_properties",
                      "relation_labels", "material_property_chains", "dkgm_vocabulary", "provenance"}
        with TemporaryDirectory() as directory:
            absent_source = Path(directory) / "absent.json"
            for parameter in signature.parameters.values():
                if parameter.name == "source":
                    continue
                name = "stereotype_relation_naming" if parameter.name == negated else parameter.name
                python_choices = None
                if parameter.annotation is bool:
                    python_choices = (False, True)
                elif parameter.name in enumerated:
                    # A wrong-type rejection would leave string validation unchecked.
                    try:
                        convert(absent_source, **{parameter.name: "unsupported"})
                    except ConfigurationError as exc:
                        match = re.fullmatch(rf"Invalid {parameter.name}: expected one of (.+)", str(exc))
                        if not match:
                            raise ImplementationUnavailable(f"Interpret Python choices for {name}") from exc
                        python_choices = tuple(match[1].split(", "))
                        rejections[name] = exc
                    else:
                        raise AssertionError(f"Python accepted an unsupported string for {name}")
                    for choice in python_choices:
                        convert(absent_source, **{parameter.name: choice})
                python[name] = Control(parameter.name, python_choices,
                                       semantic_value(parameter.name, parameter.default), parameter)
        prohibited = {
            "ontology_iri": {"ontology_iri"},
            "local_value_restrictions": {"local_value_restrictions", "all_values_from"},
            "omit_reverse_cardinalities": {"omit_reverse_cardinalities", "no_reverse_cardinalities"},
            "qualified_relation_cardinalities": {"qualified_relation_cardinalities"},
        }
        observed_names = {"cli": {f.lstrip("-").replace("-", "_") for f in actions}
                          | {action.dest for action in actions.values()}, "python": set(signature.parameters)}
        features = {f"{interface}:{feature}": bool(names & aliases)
                    for interface, names in observed_names.items() for feature, aliases in prohibited.items()}
        output_action = actions.get("--output")
        stdout_supported = not (
            output_action is not None
            and getattr(output_action, "required", False) is True
            and "-o" in output_action.option_strings
            and "--output" in output_action.option_strings
            and not any(flag in actions for flag in ("--stdout", "-"))
        )
        return _InspectedControlSurface(cli, python, features, software_version=__version__,
                                        stdout_supported=stdout_supported,
                                        raw={"python_signature": signature, "cli_help": parser.format_help(),
                                             "python_enum_rejections": rejections})

    def attempt_source_input(self, source, *, options, workdir):
        try:
            result = self.convert(source, options=options, workdir=workdir)
        except (TypeError, ValueError, OSError) as exc:
            return SourceInputAttempt(rejection=exc)
        return SourceInputAttempt(observation=result)

    def inspect_source_input_surface(self):
        """Closed interpretation of inspected native interfaces, not a feature guess.

        Every currently exported name, conversion parameter and CLI action has
        been inspected below. Unfamiliar additions require interpretation; they
        cannot earn absence credit through spelling heuristics. This is not an
        expected public API whitelist: unknown surfaces raise unavailability,
        rather than assert that an independently accepted control is forbidden.
        """
        import inspect
        import ontouml_directkg
        from ontouml_directkg.cli import build_parser
        exports = tuple(ontouml_directkg.__all__)
        known_exports = {"ConfigurationError", "ConversionResult", "Diagnostic", "DiagnosticsExportError",
                         "SourceLocation", "convert", "DeliveryFailure", "DeliveryResult", "__version__"}
        signature = inspect.signature(ontouml_directkg.convert)
        known_parameters = {"source", "base_iri", "iri_strategy", "input_policy", "stereotype_policy",
                            "language", "omit_identifiers", "inverse_properties", "no_stereotype_relation_naming",
                            "relation_labels", "material_property_chains", "provenance", "metadata_file",
                            "ontology_version_iri", "dkgm_vocabulary"}
        parser = build_parser()
        known_flags = {"-h", "--help", "-o", "--output", "--version", "--base-iri", "--iri-strategy",
                       "--input-policy", "--stereotype-policy", "--inverse-properties",
                       "--no-stereotype-relation-naming", "--relation-labels", "--material-property-chains",
                       "--language", "--omit-identifiers", "--metadata-file", "--provenance",
                       "--diagnostics-file", "--console-level", "--ontology-version-iri", "--dkgm-vocabulary"}
        actions = tuple(parser._actions)
        unknown = (set(exports) - known_exports) | (set(signature.parameters) - known_parameters)
        unknown.update(flag for action in actions for flag in action.option_strings if flag not in known_flags)
        unknown.update(action.dest for action in actions if not action.option_strings and action.dest != "input")
        unknown.update(name for name, parameter in signature.parameters.items()
                       if parameter.kind in {parameter.VAR_POSITIONAL, parameter.VAR_KEYWORD})
        if unknown:
            raise ImplementationUnavailable(f"Interpret new public source/checksum surface before absence credit: {sorted(unknown)!r}")
        return SourceInputSurface((), {"exports": exports, "python_signature": signature,
                                      "cli_actions": actions, "cli_help": parser.format_help()})

    def read_source_artifacts(self, graph):
        """Current producer marks actually used JSON artifacts by their MIME format.

        This role reading is implementation knowledge, not a required RDF
        template or a role inferred from requested paths/checksums.
        """
        from rdflib.namespace import DCTERMS, PROV, RDF
        return tuple({artifact for activity in graph.subjects(RDF.type, PROV.Activity)
                      for artifact in graph.objects(activity, PROV.used)
                      if (artifact, DCTERMS.format, Literal("application/json")) in graph})

    def read_diagnostics(self, observation):
        native_trace = vars(observation).get("execution_trace") or {}
        return _observed_diagnostics(observation.native.diagnostics,
                                     retain_unclassified="transformation_failure" in native_trace)

    def read_outcome(self, observation):
        return observation.native.outcome

    def read_ontology(self, observation):
        return observation.native.ontology

    def read_provenance(self, observation):
        return observation.native.provenance

    def serialize(self, observation, *, target, faults=()):
        """Read the native result's public Turtle serialization."""
        applicable = {
            ("ontology", "serialize"), ("ontology", "encode"),
            ("provenance", "serialize"), ("provenance", "encode"),
        }
        if any((fault.kind, fault.operation) not in applicable or fault.kind != target for fault in faults):
            self._unavailable()
        method = {"ontology": "to_turtle", "provenance": "to_provenance_turtle"}[target]
        serializer = getattr(observation.native, method, None)
        if not callable(serializer):
            raise ImplementationUnavailable(f"Bind the public Python {target} serializer")
        graph_attr = "ontology" if target == "ontology" else "provenance"
        graph_obj = getattr(observation.native, graph_attr, None)
        fault = faults[0] if faults else None
        patch_ctx = nullcontext()
        if fault is not None and graph_obj is not None:
            if fault.operation == "serialize":
                def fail_serialize(*args, **kwargs):
                    raise ValueError("Cyclic RDF list")
                patch_ctx = patch.object(graph_obj, "serialize", fail_serialize)
            elif fault.operation == "encode":
                def fail_encode(*args, **kwargs):
                    raise UnicodeEncodeError("utf-8", "\ud800", 0, 1, "surrogates not allowed")
                patch_ctx = patch.object(graph_obj, "serialize", fail_encode)
        try:
            with patch_ctx:
                turtle = serializer()
            data = turtle.encode("utf-8")
        except (ValueError, RuntimeError, UnicodeEncodeError) as exc:
            return SerializationObservation(data=None, failure=exc)
        return SerializationObservation(data=data)

    def deliver(self, observation, *, output_path, faults=()):
        """Call real delivery while observing its write and serialization boundaries."""
        from ontouml_directkg import delivery

        native = observation.native
        destination = Path(output_path)
        sidecar = destination.with_name(destination.stem + ".provenance.ttl")
        targets = {"ontology": destination, "sidecar": sidecar, "provenance": sidecar}
        applicable = {("ontology", "create"), ("ontology", "write"),
                      ("ontology", "serialize"), ("ontology", "encode"), ("ontology", "unexpected"),
                      ("sidecar", "create"), ("sidecar", "write"),
                      ("sidecar", "serialize"), ("sidecar", "encode"), ("sidecar", "unexpected"),
                      ("provenance", "output_construct")}
        if any((fault.kind, fault.operation) not in applicable or
               (fault.path is not None and fault.path != targets[fault.kind]) for fault in faults):
            self._unavailable()
        before_io = None
        operations = []
        real_write = delivery._write_artifact
        real_open = delivery.tempfile.NamedTemporaryFile
        real_serialize = native.to_provenance_turtle
        real_output_provenance = delivery.execution_provenance.output_provenance
        serialization_fault = next((fault for fault in faults if fault.kind == "ontology"
                                    and fault.operation in {"serialize", "encode"}), None)
        probe = _OntologySerializationProbe(serialization_fault.operation) if serialization_fault else None

        def observe_operation(kind, operation, path):
            for fault in faults:
                if (kind, operation) == (fault.kind, fault.operation):
                    error = (RuntimeError(f"Unexpected runtime error during {kind} delivery")
                             if operation == "unexpected"
                             else OSError(f"Injected {kind} {operation} failure"))
                    operations.append(Operation(kind, operation, path, True, error))
                    raise error

        @contextmanager
        def open_observed(kind, path, *args, **kwargs):
            observe_operation(kind, "create", path)
            with real_open(*args, **kwargs) as stream:
                real_stream_write = stream.write

                def write_observed(*args, **kwargs):
                    observe_operation(kind, "write", path)
                    return real_stream_write(*args, **kwargs)

                with patch.object(stream, "write", write_observed):
                    yield stream

        def write_artifact(path, content):
            nonlocal before_io
            if before_io is None and native.ontology is not None:
                before_io = Graph() + native.ontology
            kind = "ontology" if path == destination else "sidecar" if path == sidecar else None
            if kind is None:
                raise ImplementationUnavailable(f"Interpret the native artifact write to {path}")
            observe_operation(kind, "unexpected", path)
            with patch.object(delivery.tempfile, "NamedTemporaryFile",
                              lambda *args, **kwargs: open_observed(kind, path, *args, **kwargs)):
                return real_write(path, content)

        def serialize_sidecar():
            observe_operation("sidecar", "serialize", sidecar)
            result_str = real_serialize()
            if any((f.kind, f.operation) == ("sidecar", "encode") for f in faults):
                class UnencodableSidecar(str):
                    def encode(text, *args, **kwargs):
                        try:
                            return super().encode(*args, **kwargs)
                        except UnicodeEncodeError as error:
                            operations.append(Operation("sidecar", "encode", sidecar, True, error))
                            raise
                return UnencodableSidecar(result_str + "\ud800")
            return result_str

        def failing_output_provenance(*args, **kwargs):
            if any((f.kind, f.operation) == ("provenance", "output_construct") for f in faults):
                error = RuntimeError("RD04-OUTPUT-PROVENANCE-272")
                operations.append(Operation("provenance", "output_construct", sidecar, True, error))
                raise error
            return real_output_provenance(*args, **kwargs)

        with patch.object(delivery, "_write_artifact", write_artifact), \
             patch.object(native, "to_provenance_turtle", serialize_sidecar), \
             patch.object(delivery.execution_provenance, "output_provenance", failing_output_provenance):
            if probe is None:
                delivered = native.deliver(destination)
            else:
                probe.capture(native)
                with patch.object(native, "to_turtle", lambda: probe.serialize(native)):
                    delivered = native.deliver(destination)
                before_io = probe.before
                operations.extend(Operation("ontology", probe.operation, destination, True, error)
                                  for error in probe.calls)
        failures = tuple(DeliveryFailure(item.kind, item.destination, item.reason, item,
                                         item.old_file_not_updated) for item in delivered.failures)
        fields = {**vars(observation), **_delivery_provenance(delivered.conversion)}
        fields.setdefault("external_metadata_output", None)
        fields.update(ontology=delivered.conversion.ontology, provenance=delivered.conversion.provenance,
                      provenance_mode=delivered.conversion.provenance_mode,
                      outcome=delivered.conversion.outcome, native=delivered.conversion,
                      diagnostics=_observed_diagnostics(
                          delivered.conversion.diagnostics, retain_unclassified=probe is not None or
                          "transformation_failure" in (vars(observation).get("execution_trace") or {})),
                      delivery_failures=failures, operations=tuple(operations), pre_delivery_ontology=before_io,
                      valid_artifacts=tuple(path for path in (delivered.ontology_path, delivered.provenance_path)
                                            if path is not None))
        return DeliveryObservation(_PythonDeliveryObservation(**fields), failures[0] if failures else None)

    def read_property_stereotype_comments(self, observation, *, source_descriptions=()):
        """Recognize native stereotype comments, distinct from source descriptions.

        Exclude only the exact separately asserted source-authored RDF pairs;
        never suppress equal text on another subject or with another RDF term.
        A source description resembling a generated comment cannot itself earn
        generated-comment credit. All other unfamiliar comments remain unbound.
        """
        from rdflib.namespace import RDFS
        descriptions = frozenset(source_descriptions)
        non_boundary = (
            r"OntoUML (?:class|attribute|relation|source association end|target association end) "
            r"(?:isAbstract|isDerived): (?:true|false)\.",
            r"OntoUML source metadata: (?:this attribute|the (?:source|target) association end) "
            r"(?:is read-only|is ordered|has (?:shared|composite) aggregation)\.",
        )
        boundary = re.compile(
            r"Declared OntoUML property stereotype(?: on the (source|target) association end)?: (begin|end)\."
        )
        meanings = []
        for subject, literal in self.read_ontology(observation).subject_objects(RDFS.comment):
            if isinstance(literal, Literal):
                if (subject, literal) in descriptions:
                    continue
                match = boundary.fullmatch(str(literal))
                if match:
                    end, stereotype = match.groups()
                    context = f"{end}_end" if end else "attribute"
                    meanings.append(CommentMeaning(subject, literal, "stereotype", stereotype,
                                                   context=context, english=True))
                    continue
                if any(re.fullmatch(pattern, str(literal)) for pattern in non_boundary):
                    continue
            raise ImplementationUnavailable(
                "RD-18 comment meaning is not bound for this observed RDF statement; "
                f"inspect and adapt its actual wording: {(subject, RDFS.comment, literal)!r}"
            )
        return tuple(meanings)

    def read_relation_limitation_source_ids(self, observation, source):
        """Interpret reported ID locators against the actual supplied document.

        The inspected native residual-warning renderer reports relation IDs.
        Resolve only those actually reported locators, never all declarations
        or an expected affected element. Preserve consolidation without an
        event count requirement. Other locator/rendering forms need binding
        when inspectable; their absence cannot earn invented condition coverage.
        """
        from tests.support.data import source_elements
        declarations = {}
        for element in source_elements(json.loads(Path(source).read_bytes())):
            identifier = element.get('id')
            if isinstance(identifier, str):
                declarations.setdefault(identifier, []).append(element)
        reported = set()
        for event in self.read_diagnostics(observation):
            if 'residual_relation_semantics' not in event.facts or event.severity != 'WARNING':
                continue
            identified = event.identified_sources or event.source_ids
            relation_ids = set()
            for identifier in identified:
                matches = declarations.get(identifier, ())
                if len(matches) != 1:
                    raise ImplementationUnavailable('Residual-warning source locator is not unambiguously bound')
                element = matches[0]
                if element.get('type') == 'Relation' and isinstance(element.get('stereotype'), str):
                    relation_ids.add(identifier)
            if not relation_ids:
                raise ImplementationUnavailable('This actual residual warning has no interpretable relation locator')
            reported.update(relation_ids)
        return frozenset(reported)

    def read_relation_stereotype_annotations(self, observation, source):
        """Reuse the inspected producer's RDF audit for RD-17's settled relations.

        The current writer emits no declaration annotations for these stereotypes.
        The existing audit reads every actual triple, source text and known flag
        form. Unknown output raises unavailability; no empty evidence is assumed.
        Positive declaration forms remain unbound until actually inspectable.
        """
        return self.read_historical_dependence_annotations(observation, source)

    def read_historical_dependence_annotations(self, observation, source):
        """Audit the current producer's actual annotation forms for absence.

        No historical-dependence annotation is currently produced. Recognize
        source descriptions from the actual input and inspected independent
        flag wording, not a search for the stereotype's spelling. Audit other
        RDF predicates as well, so an unfamiliar annotation/auxiliary structure
        cannot silently earn an empty result. Positive/unknown forms remain
        unavailable until their actual meanings can be inspected and bound.
        Property labels/identifiers are checked directly by the topical
        assertions. Class labels need actual source-name evidence; class typing
        alone never classifies a label as independent of the stereotype.
        Unfamiliar class/auxiliary labels remain explicitly unavailable.
        DK-GEN-11's identifier and description declarations are recognizable from
        actual source-ID and source-description uses; source descriptions on
        ``rdfs:comment`` are no longer excused under #60 (DK-LBL-02).
        """
        from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, XSD

        descriptions, names, identifiers = set(), set(), set()
        def read_descriptions(value):
            if isinstance(value, dict):
                if isinstance(value.get("id"), str): identifiers.add(value["id"])
                name = value.get("name")
                if isinstance(name, str): names.add(name)
                elif isinstance(name, dict): names.update(name.values())
                description = value.get("description")
                if isinstance(description, str): descriptions.add(description)
                elif isinstance(description, dict): descriptions.update(description.values())
                for key, child in value.items():
                    if key != "propertyAssignments": read_descriptions(child)
            elif isinstance(value, list):
                for child in value: read_descriptions(child)
        read_descriptions(json.loads(Path(source).read_bytes()))
        flag_forms = (
            r"OntoUML (?:class|attribute|relation|source association end|target association end) "
            r"(?:isAbstract|isDerived): (?:true|false)\.",
            r"OntoUML source metadata: (?:this attribute|the (?:source|target) association end) "
            r"(?:is read-only|is ordered|has (?:shared|composite) aggregation)\.",
            r"Declared OntoUML property stereotype(?: on the (?:source|target) association end)?: (?:begin|end)\.",
        )
        logical = {RDFS.domain, RDFS.range, RDFS.subClassOf, RDFS.subPropertyOf,
                   OWL.inverseOf, OWL.equivalentClass, OWL.equivalentProperty,
                   OWL.disjointWith, OWL.propertyDisjointWith, OWL.onProperty,
                   OWL.cardinality, OWL.minCardinality, OWL.maxCardinality,
                   OWL.qualifiedCardinality, OWL.minQualifiedCardinality, OWL.maxQualifiedCardinality,
                   OWL.onClass, OWL.onDataRange, OWL.someValuesFrom, OWL.allValuesFrom,
                   OWL.hasValue, OWL.hasSelf, OWL.unionOf, OWL.intersectionOf, OWL.complementOf,
                   OWL.oneOf, OWL.members, OWL.distinctMembers, OWL.propertyChainAxiom,
                   RDF.first, RDF.rest, OWL.imports}
        types = {OWL.Ontology, OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty,
                 OWL.Restriction, OWL.AsymmetricProperty, OWL.IrreflexiveProperty,
                 OWL.ReflexiveProperty, OWL.SymmetricProperty, OWL.TransitiveProperty,
                 OWL.FunctionalProperty, OWL.InverseFunctionalProperty, OWL.NamedIndividual,
                 OWL.AllDifferent, OWL.AllDisjointClasses, OWL.AllDisjointProperties}
        graph = self.read_ontology(observation)
        for triple in graph:
            subject, predicate, obj = triple
            if predicate in logical:
                continue
            if predicate == DCTERMS.identifier and isinstance(obj, Literal) and str(obj) in identifiers:
                continue
            if triple == (DCTERMS.identifier, RDF.type, OWL.AnnotationProperty) and any(
                isinstance(value, Literal) and str(value) in identifiers
                for value in graph.objects(None, DCTERMS.identifier)
            ):
                continue
            if predicate == DCTERMS.description and isinstance(obj, Literal) and str(obj) in descriptions:
                continue
            if triple == (DCTERMS.description, RDF.type, OWL.AnnotationProperty) and any(
                isinstance(value, Literal) and str(value) in descriptions
                for value in graph.objects(None, DCTERMS.description)
            ):
                continue
            if predicate == RDFS.label and isinstance(obj, Literal):
                if str(obj) in names or any((subject, RDF.type, kind) in graph
                                           for kind in (OWL.ObjectProperty, OWL.DatatypeProperty)):
                    continue
            if predicate == RDF.type and obj in types:
                continue
            if (predicate in {DCTERMS.created, DCTERMS.modified}
                    and isinstance(obj, Literal) and obj.datatype == XSD.dateTime):
                continue
            if predicate == RDFS.comment and isinstance(obj, Literal):
                if any(re.fullmatch(pattern, str(obj)) for pattern in flag_forms):
                    continue
            raise ImplementationUnavailable(
                "Historical-dependence annotation interpretation is not bound for this actual RDF statement: "
                f"{triple!r}"
            )
        return ()

    def read_relation_aggregation_comments(self, observation, source):
        # Reuse the inspected producer's annotation audit: unknown wording,
        # predicates and auxiliary structures cannot earn absence credit.
        # It excludes actual source descriptions, not expected fixture values.
        self.read_historical_dependence_annotations(observation, source)
        from rdflib.namespace import RDFS
        comments = []
        for subject, literal in self.read_ontology(observation).subject_objects(RDFS.comment):
            match = re.fullmatch(
                r"OntoUML source metadata: the (source|target) association end "
                r"has (shared|composite) aggregation\.", str(literal))
            if match:
                comments.append(CommentMeaning(subject, literal, "aggregationKind",
                    match[2].upper(), context=match[1] + "_end"))
        return tuple(comments)

    def export_diagnostics(self, observation, path, *, faults=()):
        """Execute native diagnostics export and independently observe failures.

        Production export_report() serializes via json.dumps and delegates file
        creation/writing to a single Path.write_bytes() call, so ("diagnostics",
        "create") has no separate Python export boundary and remains unbound.
        Recorded Operation entries observe which actual production operation
        executed or failed without copying fault.operation.
        """
        applicable = {
            ("diagnostics", "write"),
            ("diagnostics", "serialize"),
            ("diagnostics", "unexpected"),
        }
        target = Path(path)
        if len(faults) > 1 or any(
            (fault.kind, fault.operation) not in applicable
            or (fault.path is not None and fault.path != target)
            for fault in faults
        ):
            self._unavailable()
        from ontouml_directkg import DiagnosticsExportError
        from ontouml_directkg import conversion as conv_mod
        from ontouml_directkg import diagnostics as diag_mod
        operations = []
        active_export_depth = 0

        with ExitStack() as stack:
            if faults:
                fault = faults[0]
                if fault.operation == "write":
                    real_write_bytes = Path.write_bytes

                    def injected_write_bytes(self_path, data):
                        if active_export_depth > 0 and self_path == target:
                            raise OSError(errno.EACCES, "Injected diagnostics write failure", str(target))
                        return real_write_bytes(self_path, data)

                    stack.enter_context(patch.object(Path, "write_bytes", injected_write_bytes))
                elif fault.operation == "serialize":
                    def injected_serialize_failure(*args, **kwargs):
                        raise TypeError("Injected diagnostics JSON serialization failure")

                    stack.enter_context(patch.object(diag_mod.json, "dumps", injected_serialize_failure))
                else:
                    def injected_unexpected_failure(*args, **kwargs):
                        raise RuntimeError("Unexpected diagnostics export error")

                    stack.enter_context(patch.object(diag_mod.json, "dumps", injected_unexpected_failure))

            under_write_bytes = Path.write_bytes
            under_json_dumps = diag_mod.json.dumps
            real_export_report = conv_mod.export_report

            def observed_write_bytes(self_path, data):
                if active_export_depth <= 0 or self_path != target:
                    return under_write_bytes(self_path, data)
                try:
                    written = under_write_bytes(self_path, data)
                except OSError as err:
                    operations.append(Operation("diagnostics", "write", target, True, err))
                    raise
                except Exception as err:
                    operations.append(Operation("diagnostics", "unexpected", target, True, err))
                    raise
                operations.append(Operation("diagnostics", "write", target, False, written))
                return written

            def observed_json_dumps(*args, **kwargs):
                if active_export_depth <= 0:
                    return under_json_dumps(*args, **kwargs)
                try:
                    serialized = under_json_dumps(*args, **kwargs)
                except (TypeError, ValueError) as err:
                    operations.append(Operation("diagnostics", "serialize", target, True, err))
                    raise
                except Exception as err:
                    operations.append(Operation("diagnostics", "unexpected", target, True, err))
                    raise
                operations.append(Operation("diagnostics", "serialize", target, False, len(serialized)))
                return serialized

            def observed_export_report(*args, **kwargs):
                nonlocal active_export_depth
                active_export_depth += 1
                before_failed = sum(1 for op in operations if op.failed)
                try:
                    return real_export_report(*args, **kwargs)
                except Exception as err:
                    if sum(1 for op in operations if op.failed) == before_failed:
                        operations.append(Operation("diagnostics", "unexpected", target, True, err))
                    raise
                finally:
                    active_export_depth -= 1

            stack.enter_context(patch.object(Path, "write_bytes", observed_write_bytes))
            stack.enter_context(patch.object(diag_mod.json, "dumps", observed_json_dumps))
            stack.enter_context(patch.object(conv_mod, "export_report", observed_export_report))
            try:
                observation.native.export_diagnostics(path)
            except (DiagnosticsExportError, OSError, TypeError, ValueError, RuntimeError) as exc:
                fields = dict(vars(observation))
                fields["operations"] = tuple(operations)
                fields.setdefault("external_metadata_output", None)
                fields.setdefault("delivery_failures", ())
                fields.setdefault("valid_artifacts", ())
                fields.setdefault("pre_delivery_ontology", None)
                for field_name in _PROVENANCE_FIELDS:
                    fields.setdefault(field_name, None)
                fields.setdefault("provenance_mode", None)
                return DeliveryObservation(_PythonDeliveryObservation(**fields),
                                           DeliveryFailure("diagnostics", target, str(exc), exc))
        return DeliveryObservation(observation)

    def report_content(self, observation):
        result = observation.native
        return ReportContent(result.outcome, tuple(_native_diagnostic_fields(result.diagnostics)), result)

    def cli_report_content(self, process):
        trace = process.execution_trace
        if (not isinstance(trace, dict) or trace.get("conversion_calls") != 1
                or trace.get("conversion_returns") != 1
                or not {"conversion_report", "native_report"} <= trace.keys()):
            raise ImplementationUnavailable("Complete same-execution native CLI report evidence is unavailable")
        snapshots = []
        for key in ("conversion_report", "native_report"):
            actual = trace[key]
            events = tuple((event[0], event[1], event[2], event[3], tuple(tuple(source) for source in event[4]), event[5])
                           for event in actual["events"])
            snapshots.append(ReportContent(actual["outcome"], events, trace))
        return tuple(snapshots)

    def read_report(self, path):
        from ontouml_directkg.diagnostics import Diagnostic as NativeDiagnostic, SourceLocation, export_report
        payload = json.loads(Path(path).read_bytes())
        # Unknown members are compatible extensions. Retain the complete raw
        # payload while interpreting only the inspected native fields.
        events = tuple(NativeDiagnostic(
                           **{name: entry[name] for name in ("severity", "code", "message", "effect", "generated_iri")},
                           sources=tuple(SourceLocation(**{name: source[name] for name in ("path", "identifier", "element_type")})
                                         for source in entry["sources"]))
                       for entry in payload["diagnostics"])
        # The actual shared writer and its actual dataclasses are the inspected
        # report-format definition, not an invented JSON schema identifier.
        return ReportObservation(payload, _observed_diagnostics(events), (payload["outcome"],),
                                 schema=(export_report, NativeDiagnostic, SourceLocation))

    def diagnostic_mirror_records(self, process, report):
        """T1: compare real captured events with independently read report events.

        The inspected CLI's info threshold displays every produced diagnostic.
        Its current renderer prints the native code/message/effect, source
        locators and generated IRI. Reconstruct that presentation only for the
        reported events; the produced side reads captured bytes exclusively.
        Apply the child text stream's platform newline translation to the
        reconstructed presentation, not to the captured or structured data.
        A renderer change needs a binding update, not a new expected message.
        Filtered console output cannot establish complete production evidence.
        """
        from ontouml_directkg.cli import build_parser
        from ontouml_directkg.diagnostics import Diagnostic as NativeDiagnostic

        if process.command[1:3] != ("-m", "ontouml_directkg"):
            raise ImplementationUnavailable("Interpret this CLI command before diagnostic mirroring")
        threshold = build_parser().parse_args(process.command[3:]).console_level
        if threshold != "info":
            raise ImplementationUnavailable("Complete diagnostic mirroring requires unfiltered console evidence")
        events = []
        for event in report.diagnostics:
            if not isinstance(event.raw, NativeDiagnostic):
                raise ImplementationUnavailable("Interpret this report event before diagnostic mirroring")
            events.append(event.raw)
        return self.cli_console_records(process, tuple(_native_diagnostic_fields(events)))

    def cli_console_records(self, process, visible_events):
        captured = Counter(event.raw["data"] for event in process.console)
        rendered = Counter()
        for severity, code, message, effect, sources, generated_iri in visible_events:
            context = "; ".join(
                f"{element_type or 'source'} {identifier or ''} at {path}"
                for path, identifier, element_type in sources
            )
            record = (
                f"[{severity}] {code}: {message} {effect}"
                + (" Sources: " + context if context else "")
                + (" Generated IRI: " + generated_iri if generated_iri else "")
                + "\n"
            )
            # The inspected Python CLI's stderr escapes unencodable source
            # identifiers; retain that observed presentation for invalid IDs.
            # Default text streams translate each LF to the platform line
            # separator on writing, including LFs inside source identifiers.
            # Translate the reconstructed rendering in that direction only:
            # normalizing CRLF on both sides would conflate distinct identifiers.
            rendered[record.replace("\n", os.linesep).encode("utf-8", errors="backslashreplace")] += 1
        return captured, rendered

    def cli(self, source, *, options, workdir, output_path=None, diagnostics_path=None, extra_args=(), faults=()):
        serialization_fault = (faults[0] if len(faults) == 1 and faults[0].kind == "ontology"
                               and faults[0].operation in {"serialize", "encode"}
                               and (faults[0].path is None or faults[0].path == output_path) else None)
        transformation_fault = _transformation_fault(faults)
        provenance_fault = faults == (Fault("provenance", "construct"),)
        supported_cli_faults = {
            ("metadata", "read"),
            ("provenance", "output_construct"),
            ("ontology", "unexpected"),
            ("sidecar", "encode"), ("sidecar", "unexpected"),
            ("diagnostics", "write"),
            ("diagnostics", "serialize"), ("diagnostics", "unexpected"),
            ("stdout", "write"), ("stdout", "encode"), ("stdout", "flush"),
            ("stdout", "write_unexpected"), ("stdout", "flush_unexpected"),
            ("stderr", "write"), ("stderr", "encode"), ("stderr", "flush"),
            ("stderr", "write_unexpected"), ("stderr", "flush_unexpected"),
            ("runtime", "pre_conversion"), ("runtime", "parser_setup"), ("runtime", "post_delivery"),
            ("network", "unavailable"),
        }
        new_cli_faults = tuple(
            f for f in faults
            if (f.kind, f.operation) in supported_cli_faults
        )
        all_new_handled = bool(faults) and len(new_cli_faults) == len(faults)
        if sum(1 for f in new_cli_faults if f.kind == "metadata" and f.operation == "read") > 1:
            self._unavailable()
        # Also allow combined ontology/sidecar/diagnostics/console faults where ontology serialize/encode is combined
        if not all_new_handled and faults and not (serialization_fault or transformation_fault or provenance_fault):
            # Check if faults are a mix of ontology serialize/encode and supported_cli_faults
            ont_ser = [f for f in faults if f.kind == "ontology" and f.operation in {"serialize", "encode"}]
            rest = tuple(f for f in faults if f not in ont_ser)
            if len(ont_ser) <= 1 and rest and all((f.kind, f.operation) in supported_cli_faults for f in rest):
                serialization_fault = ont_ser[0] if ont_ser else None
                new_cli_faults = rest
                all_new_handled = True
        def resolve_in_workdir(path):
            if path is None:
                return None
            candidate = Path(path)
            return candidate if candidate.is_absolute() else Path(workdir) / candidate

        resolved_output = resolve_in_workdir(output_path)
        resolved_diagnostics = resolve_in_workdir(diagnostics_path)
        sidecar_path = (resolved_output.with_name(resolved_output.stem + ".provenance.ttl")
                        if resolved_output is not None else None)
        def shared_identity(artifact):
            if artifact is None or resolved_diagnostics is None:
                return False
            try:
                return resolved_diagnostics.samefile(artifact)
            except OSError:
                return False

        shared_output = shared_identity(resolved_output)
        shared_sidecar = options.get("provenance") == "sidecar" and shared_identity(sidecar_path)
        allow_existing_output = bool(faults and any(f.kind in {"ontology", "sidecar", "provenance", "diagnostics"} for f in faults)) or (
            resolved_output is not None and resolved_output.is_symlink()
        ) or shared_output
        allow_existing_diag = bool(faults and any(f.kind == "diagnostics" for f in faults)) or (
            resolved_diagnostics is not None and (
                resolved_diagnostics.is_symlink()
                or (resolved_output is not None and resolved_output.is_symlink())
                or (sidecar_path is not None and sidecar_path.is_symlink())
            )
        ) or shared_output or shared_sidecar
        if ((faults and not (serialization_fault or transformation_fault or provenance_fault or all_new_handled))
                or any(not isinstance(arg, str) for arg in extra_args)
                or (resolved_output is not None and not allow_existing_output and resolved_output.exists())
                or (resolved_diagnostics is not None and not allow_existing_diag and resolved_diagnostics.exists())):
            self._unavailable()
        command = [sys.executable, "-m", "ontouml_directkg"]
        if source is not None:
            command.append(str(source))
        if output_path is not None:
            command.extend(["--output", str(output_path)])
        if diagnostics_path is not None:
            command.extend(["--diagnostics-file", str(diagnostics_path)])
        for name, value in options.items():
            if name == "stereotype_relation_naming":
                if not value:
                    command.append("--no-stereotype-relation-naming")
            elif name in {"omit_identifiers", "no_stereotype_relation_naming"}:
                if value:
                    command.append("--" + name.replace("_", "-"))
            else:
                command.extend(("--" + name.replace("_", "-"), str(value)))
        if extra_args:
            command.extend(extra_args)
        completed, trace = _run_observed_cli(
            command, workdir, ontology_fault=serialization_fault.operation if serialization_fault else None,
            transformation_fault=transformation_fault, provenance_fault=provenance_fault,
            cli_faults=new_cli_faults)
        started = trace["conversion_started"]
        provenance_mode = trace.get("provenance_mode")
        # An inactive sidecar-shaped path may hold diagnostics JSON or another file.
        active_sidecar_path = sidecar_path if provenance_mode == "sidecar" else None
        has_runtime_fault = any(f.kind == "runtime" for f in new_cli_faults)
        has_console_fault = any(f.kind in {"stdout", "stderr"} for f in new_cli_faults)
        has_diag_fault = any(f.kind == "diagnostics" for f in new_cli_faults)
        has_late_prov_fault = any((f.kind, f.operation) == ("provenance", "output_construct") for f in new_cli_faults)
        has_delivery_fault = any(f.kind in {"ontology", "sidecar"} for f in new_cli_faults)
        if (completed.returncode == 2 and trace["parser_errors"] and not started) or (
                not started and (has_runtime_fault or has_console_fault or output_path is None)):
            # Actual native rejection or pre-conversion runtime failure has no conversion result.
            return _ReportProcess(tuple(command), completed.returncode, completed.stdout, completed.stderr,
                                  None, _observed_console(completed.stdout, completed.stderr),
                                  conversion_started=started, execution_trace=trace)
        if serialization_fault is not None:
            native = trace.get("native_report")
            if native is None or "ontology_serialization" not in trace:
                raise ImplementationUnavailable("Complete CLI file-serialization fault evidence is unavailable")
            observed = _SerializationFaultCLIObservation(None, native["outcome"], (), native=native)
            return _ReportProcess(tuple(command), completed.returncode, completed.stdout, completed.stderr,
                                  observed, _observed_console(completed.stdout, completed.stderr),
                                  conversion_started=started, execution_trace=trace)
        if transformation_fault:
            # Preserve the real status/console/trace if conversion raises instead of returning.
            return _ReportProcess(tuple(command), completed.returncode, completed.stdout, completed.stderr,
                                  None, _observed_console(completed.stdout, completed.stderr),
                                  conversion_started=started, execution_trace=trace)
        if (resolved_diagnostics is None or provenance_fault or has_late_prov_fault or has_diag_fault
                or has_delivery_fault or trace.get("report_io_errors") or trace.get("report_export_errors")
                or has_runtime_fault or (has_console_fault and not resolved_diagnostics.is_file())
                or completed.returncode == 4):
            from ontouml_directkg import Diagnostic as NativeDiagnostic, SourceLocation

            # Keep the native result if no report was requested or filesystem
            # evidence shows that report delivery failed.
            if trace.get("conversion_calls") != 1 or trace.get("conversion_returns") != 1 or "native_report" not in trace:
                raise ImplementationUnavailable("Complete native CLI result evidence is unavailable")
            native = trace["native_report"]
            events = tuple(NativeDiagnostic(severity, code, message, effect,
                                            tuple(SourceLocation(*item) for item in sources), iri)
                           for severity, code, message, effect, sources, iri in native["events"])
            observed_diagnostics = _observed_diagnostics(
                events, retain_unclassified=bool(has_delivery_fault or trace.get("delivery_faults")))
            exports = tuple(Path(item) for item in trace["diagnostics_exports"])
            if has_late_prov_fault:
                # CLI late provenance-construction fault does not establish
                # programmatic graph availability; leave .ontology unbound rather
                # than assigning a synthetic None.
                observed = _LateProvenanceFaultCLIObservation(
                    None, native["outcome"], observed_diagnostics,
                    native=native, diagnostics_exports=exports)
            else:
                graph = (
                    Graph().parse(resolved_output, format="turtle")
                    if resolved_output is not None and resolved_output.is_file()
                    and not resolved_output.is_symlink()
                    and native["outcome"] != "aborted"
                    and not has_delivery_fault
                    else None
                )
                sidecar_graph = (
                    Graph().parse(active_sidecar_path, format="turtle")
                    if active_sidecar_path is not None and active_sidecar_path.is_file()
                    and not active_sidecar_path.is_symlink()
                    and native["outcome"] != "aborted"
                    and not has_delivery_fault
                    else None
                )
                if not has_delivery_fault and not provenance_fault and (graph is not None or sidecar_graph is not None):
                    evidence = trace.get("metadata")
                    if (not isinstance(evidence, dict) or type(evidence.get("entries")) is not int
                            or evidence.get("entries") != evidence.get("returns") or evidence.get("active_frames") != 0
                            or not isinstance(evidence.get("triples"), list) or (graph is not None and not evidence["entries"])):
                        raise ImplementationUnavailable("Incomplete native CLI metadata-emission evidence")
                    from rdflib.util import from_n3
                    triples = tuple(tuple(from_n3(term) for term in triple) for triple in evidence["triples"])
                    prov_fields = read_rdf_provenance(graph, sidecar_graph, provenance_mode)
                    observed = _ProvenanceNoReportCLIObservation(
                        graph, native["outcome"], observed_diagnostics,
                        native=native, diagnostics_exports=exports,
                        external_metadata_output=triples if graph is not None else (),
                        **prov_fields)
                else:
                    observed = _NoReportCLIObservation(
                        graph, native["outcome"], observed_diagnostics,
                        native=native, diagnostics_exports=exports)
            return _ReportProcess(tuple(command), completed.returncode, completed.stdout, completed.stderr,
                                  observed, _observed_console(completed.stdout, completed.stderr),
                                  conversion_started=started, execution_trace=trace)
        # Missing reports are a visible failure, never reconstructed by running
        # Python again, guessing an outcome or creating a hidden report.
        try:
            report = self.read_report(resolved_diagnostics)
        except FileNotFoundError as exc:
            exc.add_note(f"Real CLI status {completed.returncode}; processing started={started}; "
                         f"stderr={completed.stderr.decode('utf-8', errors='replace')}")
            raise
        graph = Graph().parse(resolved_output, format="turtle") if resolved_output is not None and resolved_output.is_file() else None
        sidecar_graph = (
            Graph().parse(active_sidecar_path, format="turtle")
            if active_sidecar_path is not None and active_sidecar_path.is_file()
            else None
        )
        evidence = trace.get("metadata")
        if (not isinstance(evidence, dict) or type(evidence.get("entries")) is not int
                or evidence.get("entries") != evidence.get("returns") or evidence.get("active_frames") != 0
                or not isinstance(evidence.get("triples"), list) or (graph is not None and not evidence["entries"])):
            raise ImplementationUnavailable("Incomplete native CLI metadata-emission evidence")
        from rdflib.util import from_n3
        triples = tuple(tuple(from_n3(term) for term in triple) for triple in evidence["triples"])
        if graph is not None or sidecar_graph is not None:
            prov_fields = read_rdf_provenance(graph, sidecar_graph, provenance_mode)
            observed = _ProvenanceMetadataCLIObservation(
                graph, report.outcomes[0], report.diagnostics, native=report.raw,
                external_metadata_output=triples if graph is not None else (), **prov_fields)
        else:
            observed = _MetadataCLIObservation(
                graph, report.outcomes[0], report.diagnostics, native=report.raw,
                external_metadata_output=())
        return _ReportProcess(tuple(command), completed.returncode, completed.stdout, completed.stderr,
                              observed, _observed_console(completed.stdout, completed.stderr),
                              conversion_started=started, execution_trace=trace)


def get_invocation() -> Invocation:
    """Use real public file conversion; unbound capabilities still fail clearly."""
    return _DirectKGInvocation()
