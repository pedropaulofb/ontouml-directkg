"""Actual CLI processes, delivery and parity; no executable name is invented."""

import copy
import errno
import io
import json
import socket
from collections import Counter
from datetime import datetime
from hashlib import sha256
from pathlib import Path, PurePosixPath
from types import SimpleNamespace

import pytest
import yaml
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCAT, DCTERMS, OWL, RDF, RDFS, XSD

from tests.support.data import fixture_path, fixture_issues, load_json, mixed_hierarchy_document, package_contents_document, source_element, source_elements, write_input
from tests.support.dkgm import DKGM, DKGM_CHAINS, DKGM_ONTOLOGY, DKGM_STEREOTYPES, assert_dkgm_vocabulary
from tests.support.provenance import OUTPUT_DECLARATION, PROVENANCE_DECLARATIONS, entity_declarations
from tests.support.invocation import (DKGM_CHAIN_WARNING_FACTS, Fault, ImplementationUnavailable,
                                      absent_attribute_property_type_error,
                                      console_covers_diagnostic_records,
                                      diagnostic_record_counts, diagnostic_signatures,
                                      diagnostics_delivery_error, diagnostics_report_write_error, dkgm_chain_facts, escaped_id_collision_diagnostic,
                                      generated_comment_meanings,
                                      malformed_package_contents_diagnostic, metadata_file_failure_diagnostic,
                                      ontology_serialization_error, mixed_hierarchy_error,
                                      read_dkgm_mode_setting, read_rdf_provenance,
                                      reports_older_ontology_retained, reports_older_sidecar_retained,
                                      transformation_failure_diagnostic)
from tests.support.rdf import (
    assert_cardinality_qualifiers, assert_contains, assert_graph_equal, cardinality_facts,
    load_graph, one_object, one_subject, property_chains, rdf_list, rooted_graph,
)

BASE=Namespace('https://example.test/model#')
ONTOLOGY=URIRef('https://example.test/model')
PROV=Namespace('http://www.w3.org/ns/prov#')
SPDX=Namespace('http://spdx.org/rdf/terms#')
METADATA='shared/external_metadata'
MOD = Namespace('https://w3id.org/mod#')
METADATA_ANNOTATIONS = {DCTERMS.title, MOD.acronym, DCTERMS.contributor,
                        DCAT.keyword, DCTERMS.source, DCAT.landingPage, DCTERMS.license}
POLICIES=['strict','tolerant','best-effort']


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("condition", ["whitespace", "non_utf8", "duplicate"])
def test_cli_opaque_identifier_policy_and_report(invoke, tmp_path, input_policy, condition):
    """Rules: DK-IRI-02, DK-IRI-05, DK-DIAG-04, DK-DIAG-05, DK-CONF-02; §3.4 and §15 exit codes. RD-02 Alternative A.

    T1 owner-authorized maintenance: report completeness uses independent,
    unfiltered console events, retaining their content and multiplicity.
    """
    document = load_json("shared/base_iri")
    focus = source_element(document, "C17")
    if condition == "whitespace":
        focus["id"] = "\t\n"
    elif condition == "non_utf8":
        focus["id"] = "\ud800"
    else:
        document["model"]["contents"].append(copy.deepcopy(focus))
    source = write_input(tmp_path, document, ensure_ascii=True)
    destination = tmp_path / "actual.ttl"
    report_path = tmp_path / "actual.json"
    process = invoke.cli(source, options={"base_iri": str(BASE), "iri_strategy": "id",
                                        "provenance": "none", "input_policy": input_policy,
                                        "console_level": "info"},
                         workdir=tmp_path, output_path=destination, diagnostics_path=report_path)
    assert process.command and isinstance(process.stdout, bytes) and isinstance(process.stderr, bytes)
    assert report_path.is_file()
    report = invoke.read_report(report_path)
    assert report.raw == json.loads(report_path.read_bytes())
    _cli_json_report_contract(report.raw)
    assert all(isinstance(d.code, str) and bool(d.code) for d in process.observation.diagnostics)
    assert all(isinstance(d.code, str) and bool(d.code) for d in report.diagnostics)
    if condition == "whitespace":
        expected_outcome, expected_code = "completed", 0
    elif condition == "non_utf8" and input_policy == "best-effort":
        expected_outcome, expected_code = "completed-with-errors", 1
    else:
        expected_outcome, expected_code = "aborted", 3
    assert process.returncode == expected_code
    assert process.observation.outcome == expected_outcome
    assert report.outcomes == (expected_outcome,)
    _, native = invoke.cli_report_content(process)
    assert _cli_json_report_contract(report.raw) == (native.outcome, diagnostic_record_counts(native.events))
    produced, reported = invoke.diagnostic_mirror_records(process, report)
    assert reported == produced
    if condition == "whitespace":
        assert any(location[1] == focus["id"] for *_, locations, _iri in native.events for location in locations)
        graph = Graph().parse(destination, format="turtle")
        assert set(graph.subjects(RDF.type, OWL.Class)) == {BASE._x09_x0A}
        assert not any(d.severity == "ERROR" for d in report.diagnostics)
    else:
        assert any(d.severity == "ERROR" for d in report.diagnostics)
        assert any(event.severity == "ERROR" for event in process.console)
        if expected_outcome == "aborted":
            assert not destination.exists()
            assert process.observation.ontology is None
        else:
            graph = Graph().parse(destination, format="turtle")
            assert not list(graph.subjects(RDF.type, OWL.Class))
        if condition == "duplicate":
            assert any(d.kind == "duplicate_id" for d in report.diagnostics)


DEFAULTS={'iri_strategy':'name','input_policy':'tolerant','stereotype_policy':'allow-custom','inverse_properties':'all',
          'material_property_chains':'none','relation_labels':'source-only','omit_identifiers':False,
          'stereotype_relation_naming':True,'provenance':'embedded','ontology_version_iri':None,
          'base_iri':None,'language':None,'metadata_file':None,'dkgm_vocabulary':'import'}
CONTROLS=[('--base-iri','base_iri',None),('--iri-strategy','iri_strategy',['name','id']),
          ('--ontology-version-iri','ontology_version_iri',None),
          ('--input-policy','input_policy',POLICIES),('--stereotype-policy','stereotype_policy',['require-known','allow-missing','allow-custom']),
          ('--inverse-properties','inverse_properties',['all','informed','named','none']),
          ('--no-stereotype-relation-naming','stereotype_relation_naming',[True,False]),
          ('--relation-labels','relation_labels',['source-only','generated']),
          ('--material-property-chains','material_property_chains',['none','omit-conflicting-constraints','preserve-conflicting-constraints']),
          ('--dkgm-vocabulary','dkgm_vocabulary',['import','embed','none']),
          ('--language','language',None),('--omit-identifiers','omit_identifiers',[True,False]),
          ('--metadata-file','metadata_file',None),('--provenance','provenance',['none','embedded','sidecar'])]
LOGICAL={RDF.type,RDF.first,RDF.rest,RDFS.subClassOf,RDFS.subPropertyOf,RDFS.domain,RDFS.range,RDFS.label,DCTERMS.identifier,
         OWL.onProperty,OWL.cardinality,OWL.minCardinality,OWL.maxCardinality,OWL.onClass,OWL.onDataRange,
         OWL.qualifiedCardinality,OWL.minQualifiedCardinality,OWL.maxQualifiedCardinality,OWL.someValuesFrom,OWL.allValuesFrom,
         OWL.unionOf,OWL.intersectionOf,OWL.oneOf,OWL.disjointUnionOf,OWL.disjointWith,OWL.propertyDisjointWith,
         OWL.inverseOf,OWL.propertyChainAxiom,OWL.equivalentClass,OWL.equivalentProperty,OWL.members,OWL.distinctMembers}


def _report(invoke,path,result):
    report=invoke.read_report(path)
    assert report.raw==json.loads(path.read_bytes()) and report.schema is not None
    _cli_json_report_contract(report.raw)
    assert all(isinstance(d.code, str) and bool(d.code) for d in result.diagnostics)
    assert all(isinstance(d.code, str) and bool(d.code) for d in report.diagnostics)
    assert report.outcomes==(result.outcome,)
    assert diagnostic_signatures(report.diagnostics)==diagnostic_signatures(result.diagnostics)
    return report


def _cli_json_report_contract(payload):
    """Assert the minimum JSON contract without closing compatible extensions."""
    assert isinstance(payload, dict)
    assert {"outcome", "diagnostics"} <= payload.keys()
    assert isinstance(payload["outcome"], str)
    assert payload["outcome"] in {"completed", "completed-with-errors", "aborted"}
    assert isinstance(payload["diagnostics"], list)
    records = []
    for event in payload["diagnostics"]:
        assert isinstance(event, dict)
        assert {"severity", "code", "message", "effect", "sources", "generated_iri"} <= event.keys()
        assert all(isinstance(event[name], str) for name in ("severity", "code", "message", "effect"))
        assert event["code"]
        assert event["severity"] in {"INFO", "WARNING", "ERROR"}
        assert event["generated_iri"] is None or isinstance(event["generated_iri"], str)
        assert isinstance(event["sources"], list)
        sources = []
        for source in event["sources"]:
            assert isinstance(source, dict)
            assert {"path", "identifier", "element_type"} <= source.keys()
            assert isinstance(source["path"], str)
            assert all(source[name] is None or isinstance(source[name], str) for name in ("identifier", "element_type"))
            sources.append((source["path"], source["identifier"], source["element_type"]))
        records.append((event["severity"], event["code"], event["message"], event["effect"],
                        tuple(sorted(sources, key=repr)), event["generated_iri"]))
    return payload["outcome"], Counter(records)


def _assert_cli_report_and_display(invoke, process, path, *, console_level="info"):
    converted, native = invoke.cli_report_content(process)
    assert converted.outcome == native.outcome == process.observation.outcome
    native_records = diagnostic_record_counts(native.events)
    assert diagnostic_record_counts(converted.events) <= native_records

    report = invoke.read_report(path)
    assert report.raw == json.loads(path.read_bytes()) and report.schema is not None
    assert report.outcomes == (native.outcome,)
    assert _cli_json_report_contract(report.raw) == (native.outcome, native_records)
    assert all(isinstance(d.code, str) and d.code for d in report.diagnostics)

    allowed = {
        "info": {"INFO", "WARNING", "ERROR"},
        "warning": {"WARNING", "ERROR"},
        "error": {"ERROR"},
    }[console_level]
    visible = tuple(event for event in native.events if event[0] in allowed)
    captured, rendered = invoke.cli_console_records(process, visible)
    assert captured == rendered
    return report, converted, native


def _json_contract_cli_source(tmp_path, scenario):
    document = load_json("shared/instantiation" if scenario == "instantiation" else "shared/base_iri")
    for element in source_elements(document):
        if element.get("type") == "Class":
            element.update(isAbstract=None, isDerived=None, isExtensional=None)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "none"}
    if scenario == "info":
        source_element(document, "C17")["isAbstract"] = True
    elif scenario == "generated_iri":
        source_element(document, "C17")["name"] = None
        options["iri_strategy"] = "name"
    elif scenario == "global_warning":
        options.pop("base_iri")
    elif scenario == "metadata_failure":
        options["metadata_file"] = tmp_path / "missing" / "metadata.yaml"
    elif scenario == "untyped_location":
        document["model"]["contents"].append({"id": "unknownItem", "name": None, "description": None,
                                               "type": None, "propertyAssignments": None})
    elif scenario == "partial":
        source_element(document, "C17")["id"] = None
        options["input_policy"] = "best-effort"
    elif scenario == "duplicate_abort":
        document["model"]["contents"].append(copy.deepcopy(source_element(document, "C17")))
        options.update(input_policy="best-effort")
        options.pop("base_iri")
    elif scenario == "unprocess":
        path = tmp_path / "source.json"
        path.write_bytes(b'{"id":')
        return path, options
    elif scenario == "instantiation":
        association = source_element(document, "rInstantiation")
        association.update(name="DISCARDED_ASSOCIATION_SENTINEL", description="DISCARDED_DESCRIPTION_SENTINEL")
        for end, role, cardinality in zip(association["properties"], ["DISCARDED_SOURCE_ROLE_SENTINEL", "DISCARDED_TARGET_ROLE_SENTINEL"], ["37..41", "43..47"]):
            end.update(name=role, cardinality=cardinality)
    defects = {"invalid_id"} if scenario == "partial" else {"duplicate_id:C17"} if scenario == "duplicate_abort" else {"unknown_element"} if scenario == "untyped_location" else set()
    assert fixture_issues(document) == defects
    return write_input(tmp_path, document, "source.json"), options


@pytest.mark.parametrize("console_level", ["info", "warning", "error"])
@pytest.mark.parametrize("scenario", ["clean", "info", "generated_iri", "global_warning", "partial",
                                      "unprocess", "metadata_failure", "untyped_location", "duplicate_abort", "instantiation"])
def test_shared_json_contract_cli_export_mirrors_native_events_despite_console_filtering(invoke, tmp_path, console_level, scenario):
    """Rules: DK-DIAG-04, DK-DIAG-05, DK-DIAG-15, DK-GEN-09, DK-IRI-01, DK-IRI-04, DK-INS-02; §3.4 and §15 JSON export and console levels.

    RD-04 alternative A at 37e68764202a2a18e0c54ac264df1536ff47e28c and v1
    catalogue boundary at bd80df44bf9f4bb70ab6b7b9047c8a716fa9466c. Every
    produced diagnostic populates code as a nonempty string; only the eight
    core identifiers carry v1 stability without a separate v1 catalogue, and
    no fixed messages or cross-execution ordering are required.
    """
    source, options = _json_contract_cli_source(tmp_path, scenario)
    destination, report_path = tmp_path / "output.ttl", tmp_path / "diagnostics.json"
    process = invoke.cli(source, options={**options, "console_level": console_level}, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report_path)
    assert process.conversion_started is True
    converted, native = invoke.cli_report_content(process)
    assert converted.raw is not None and native.raw is not None
    assert converted.outcome == native.outcome
    produced_records = Counter((severity, code, message, effect, tuple(sorted(sources, key=repr)), iri)
                               for severity, code, message, effect, sources, iri in converted.events)
    expected_records = Counter((severity, code, message, effect, tuple(sorted(sources, key=repr)), iri)
                               for severity, code, message, effect, sources, iri in native.events)
    assert produced_records <= expected_records, "CLI presentation/delivery discarded produced diagnostics"
    payload = json.loads(report_path.read_bytes())
    assert _cli_json_report_contract(payload) == (native.outcome, expected_records)
    assert all(isinstance(event.code, str) and bool(event.code) for event in process.observation.diagnostics)
    assert all(event.code is None or (isinstance(event.code, str) and bool(event.code)) for event in process.console)
    expected_outcome = (
        "completed-with-errors" if scenario == "partial"
        else "aborted" if scenario in {"unprocess", "metadata_failure", "duplicate_abort", "untyped_location"}
        else "completed"
    )
    assert native.outcome == process.observation.outcome == expected_outcome
    assert process.returncode == {"completed": 0, "completed-with-errors": 1, "aborted": 3}[expected_outcome]
    allowed = {"info": {"INFO", "WARNING", "ERROR"}, "warning": {"WARNING", "ERROR"}, "error": {"ERROR"}}[console_level]
    assert Counter(event.severity for event in process.console) == Counter(event[0] for event in native.events if event[0] in allowed)
    assert console_covers_diagnostic_records(process.console, [event for event in native.events if event[0] in allowed])
    if expected_outcome == "aborted":
        assert not destination.exists() and process.observation.ontology is None
    else:
        assert len(Graph().parse(destination, format="turtle")) > 0
    events = payload["diagnostics"]
    if scenario in {"partial", "unprocess", "metadata_failure", "duplicate_abort", "untyped_location"}:
        assert any(event["severity"] == "ERROR" for event in events)
    if scenario == "clean":
        assert events == []
    elif scenario == "info":
        assert any(event["severity"] == "INFO" and event["sources"] for event in events)
    elif scenario == "generated_iri":
        assert any(event["severity"] == "WARNING" and isinstance(event["generated_iri"], str) and event["sources"] for event in events)
    elif scenario == "global_warning":
        assert any(event["severity"] == "WARNING" and event["sources"] == [] and event["generated_iri"] is None for event in events)
    elif scenario == "partial":
        assert any(source["identifier"] is None and isinstance(source["element_type"], str)
                   for event in events for source in event["sources"])
    elif scenario == "untyped_location":
        assert any(isinstance(source["identifier"], str) and source["element_type"] is None
                   for event in events for source in event["sources"])
    elif scenario == "duplicate_abort":
        assert {"WARNING", "ERROR"} <= {event["severity"] for event in events}
        assert any(len(event["sources"]) >= 2 for event in events)
    elif scenario == "instantiation":
        losses = [event for event in events if any(source["identifier"] == "rInstantiation" for source in event["sources"])]
        assert len(losses) == 1 and losses[0]["severity"] == "WARNING"
        discarded = ("DISCARDED_ASSOCIATION_SENTINEL", "DISCARDED_DESCRIPTION_SENTINEL",
                     "DISCARDED_SOURCE_ROLE_SENTINEL", "DISCARDED_TARGET_ROLE_SENTINEL", "37..41", "43..47")
        assert not any(value in json.dumps(payload) for value in discarded)


def test_cli_json_report_contract_and_console_reject_empty_diagnostic_code():
    """Rules: DK-DIAG-04. Harness only: enforce nonempty code in CLI JSON and displayed console records."""
    from tests.support.invocation import _observed_console

    payload = {
        "outcome": "completed",
        "diagnostics": [{
            "severity": "WARNING",
            "code": "",
            "message": "Placeholder base used.",
            "effect": "Generated entities use placeholder base.",
            "sources": [],
            "generated_iri": None,
        }],
    }
    with pytest.raises(AssertionError):
        _cli_json_report_contract(payload)
    console = _observed_console(b"", b"[WARNING] : Placeholder base used.\n")
    assert len(console) == 1 and console[0].code == ""
    assert not console_covers_diagnostic_records(
        console, (("WARNING", "", "Placeholder base used.", "", (), None),)
    )


def test_diagnostic_mirror_records_preserve_newline_content_and_counts(invoke, tmp_path, monkeypatch):
    """Rules: DK-DIAG-04; §3.4. W3 harness only: independent text-stream translation and sensitivity."""
    from tests.support.invocation import _observed_console

    # Distinct opaque source IDs which would collapse under CRLF-to-LF
    # normalization of structured fields. Include a literal CR and duplicates.
    identifiers = ("left\nright", "left\r\nright", "left\rright", "left\nright")
    payload = {"outcome": "completed", "diagnostics": [
        {"severity": "INFO", "code": "ABSTRACTNESS_ANNOTATION", "message": "Line one\nLine two.",
         "effect": "Retained as annotation.",
         "sources": [{"path": "$.model.contents[0]", "identifier": identifier, "element_type": "Class"}],
         "generated_iri": "https://example.test/model#class"}
        for identifier in identifiers]}
    report_path = tmp_path / "report.json"

    def read_report(value):
        report_path.write_text(json.dumps(value, ensure_ascii=True), encoding="utf-8")
        return invoke.read_report(report_path)

    # Independently construct the console presentation and let a real text
    # stream perform LF or CRLF output translation; no production test credit.
    logical = tuple(f"[INFO] ABSTRACTNESS_ANNOTATION: Line one\nLine two. Retained as annotation. "
                    f"Sources: Class {identifier} at $.model.contents[0] "
                    "Generated IRI: https://example.test/model#class\n" for identifier in identifiers)
    for newline in ("\n", "\r\n"):
        with io.BytesIO() as capture:
            with io.TextIOWrapper(capture, encoding="utf-8", newline=newline) as stream:
                stream.writelines(reversed(logical))  # event order is not required
                stream.flush()
                raw = capture.getvalue()
        process = SimpleNamespace(command=("python", "-m", "ontouml_directkg", "source.json", "-o", "out.ttl"),
                                  stdout=b"", stderr=raw, console=_observed_console(b"", raw))
        before = tuple(event.raw["data"] for event in process.console)
        assert len(before) == len(identifiers) and b"".join(before) == raw
        report = read_report(payload)
        with monkeypatch.context() as platform:
            platform.setattr("tests.support.invocation.os.linesep", newline)
            produced, reported = invoke.diagnostic_mirror_records(process, report)
            assert produced == reported and sum(produced.values()) == 4
            assert sorted(produced.values()) == [1, 1, 2]

            mutations = []
            for field, value in (("message", "Different message."), ("effect", "Different effect."),
                                 ("generated_iri", "https://example.test/model#other"), ("severity", "WARNING"),
                                 ("code", "UNKNOWN_INFORMATION")):
                changed = copy.deepcopy(payload)
                changed["diagnostics"][0][field] = value
                mutations.append(changed)
            for field, value in (("identifier", "left\r\nright"), ("identifier", "left right"),
                                 ("identifier", "left\rright"),
                                 ("path", "$.model.contents[1]"), ("element_type", "Relation")):
                changed = copy.deepcopy(payload)
                changed["diagnostics"][0]["sources"][0][field] = value
                mutations.append(changed)
            missing = copy.deepcopy(payload)
            missing["diagnostics"].pop()
            extra = copy.deepcopy(payload)
            extra["diagnostics"].append(copy.deepcopy(extra["diagnostics"][0]))
            for changed in (*mutations, missing, extra):
                produced, reported = invoke.diagnostic_mirror_records(process, read_report(changed))
                assert produced != reported

        assert process.stderr == raw and tuple(event.raw["data"] for event in process.console) == before
        assert report.raw == payload
        assert tuple(event.raw.sources[0].identifier for event in report.diagnostics) == identifiers


def _source(tmp_path,scenario):
    document=load_json('shared/binary_relation' if scenario=='partial' else 'shared/instantiation' if scenario=='instantiation' else 'shared/base_iri')
    options={'base_iri':str(BASE),'iri_strategy':'id','provenance':'none'};faults=()
    if scenario=='warning':source_element(document,'C17')['name']=None;options['iri_strategy']='name'
    elif scenario=='info':source_element(document,'C17').update(isDerived=True,isExtensional=True)
    elif scenario=='partial':source_element(document,'tFocus')['propertyType']=None;options['input_policy']='best-effort'
    elif scenario=='duplicate_abort':document['model']['contents'].append(copy.deepcopy(source_element(document,'C17')))
    elif scenario=='unprocess':
        path=tmp_path/'input.json';path.write_bytes(b'{"id":');return path,options,faults
    elif scenario=='provenance_abort':options['provenance']='embedded';faults=(Fault('provenance','construct'),)
    elif scenario=='singleton':
        child=copy.deepcopy(source_element(document,'C17'));child.update(id='cChild',name='Child')
        document['model']['contents'] += [child,
            {'id':'gChild','name':None,'description':None,'type':'Generalization','propertyAssignments':None,
             'specific':{'id':'cChild','type':'Class'},'general':{'id':'C17','type':'Class'}},
            {'id':'gsSingleton','name':None,'description':None,'type':'GeneralizationSet','propertyAssignments':None,
             'generalizations':[{'id':'gChild','type':'Generalization'}],'isDisjoint':False,'isComplete':True,'categorizer':None}]
    return write_input(tmp_path,document),options,faults


def _assert_process(process):
    assert process.command and isinstance(process.stdout,bytes) and isinstance(process.stderr,bytes)
    assert process.conversion_started is True


@pytest.mark.parametrize('flag,semantic,choices',CONTROLS,ids=[row[1] for row in CONTROLS])
def test_cli_and_python_expose_all_established_controls_values_and_defaults(invoke,flag,semantic,choices):
    """Rules: DK-INV-01, DK-REL-04, DK-REL-07, DK-LBL-01, DK-LBL-02, DK-IRI-01, DK-IRI-02, DK-IRI-09, DK-GEN-04, DK-GEN-09, DK-GEN-10, DK-DIAG-05, DK-DIAG-06. Also §§2.2/15 parity."""
    surface=invoke.inspect_controls();cli=surface.cli[flag];python=surface.python[semantic]
    assert cli.raw is not None and python.raw is not None and surface.raw is not None
    assert cli.parameter==flag
    if choices is None:
        assert cli.choices is None and python.choices is None
    else:
        assert set(cli.choices) == set(python.choices) == set(choices)
    assert cli.default == python.default == DEFAULTS[semantic]
    if semantic=='relation_labels':assert python.parameter=='relation_labels'
    assert cli.arity == (0 if semantic in {'omit_identifiers', 'stereotype_relation_naming'} else 1)


@pytest.mark.parametrize('flag,choices,default',[('--console-level',['info','warning','error'],'info'),('--diagnostics-file',None,None)],ids=['console_level','diagnostics_file'])
def test_cli_delivery_and_presentation_controls_are_inspected_without_inventing_python_parameters(invoke,flag,choices,default):
    """Rules: DK-DIAG-04. Also §15 controls."""
    control=invoke.inspect_controls().cli[flag]
    assert control.parameter == flag and control.raw is not None and control.arity == 1
    if choices is not None:assert set(control.choices)==set(choices) and control.default==default
    else:assert control.choices is None and control.default==default


def test_cli_help_describes_every_public_option(invoke):
    """Rules: §15 CLI controls; issue #26 requires descriptions for all public options."""
    surface = invoke.inspect_controls()
    help_text = "".join(surface.raw["cli_help"].split())
    for flag, control in surface.cli.items():
        action = control.raw
        assert action.help and action.help.strip(), flag
        description = action.help.replace("%(default)s", str(action.default))
        assert "".join(description.split()) in help_text, flag


@pytest.mark.parametrize('feature',['ontology_iri','local_value_restrictions','omit_reverse_cardinalities','qualified_relation_cardinalities'])
@pytest.mark.parametrize('interface',['cli','python'])
def test_unestablished_semantic_shortcuts_are_not_exposed(invoke,feature,interface):
    """Rules: DK-IRI-01, DK-ATT-04, DK-REL-09, DK-REL-10. Also §15 configuration boundary."""
    assert invoke.inspect_controls().prohibited_features[interface+':'+feature] is False


PARITY_CASES=[('iri_strategy',v) for v in ('name','id')]+[('input_policy',v) for v in POLICIES]+[
    ('stereotype_policy',v) for v in ('require-known','allow-missing','allow-custom')]+[
    ('inverse_properties',v) for v in ('all','informed','named','none')]+[
    ('stereotype_relation_naming',v) for v in (True,False)]+[('relation_labels',v) for v in ('source-only','generated')]+[
    ('material_property_chains',v) for v in ('none','omit-conflicting-constraints','preserve-conflicting-constraints')]+[
    ('language','fr'),('omit_identifiers',False),('omit_identifiers',True),('metadata_file','selected')]+[
    ('provenance',v) for v in ('none','embedded','sidecar')]+[
    ('base_iri',v) for v in ('https://example.test/other#','https://example.test/other/','urn:directkg:test:')]


@pytest.mark.parametrize('control,value',PARITY_CASES,ids=[control+'_'+str(value).replace('/','_') for control,value in PARITY_CASES])
def test_equivalent_cli_and_python_controls_preserve_scoped_mapping_identity_and_lists(invoke,tmp_path,control,value):
    """Rules: DK-INV-01, DK-REL-04, DK-REL-07, DK-LBL-01, DK-LBL-02, DK-IRI-01, DK-IRI-02, DK-IRI-09, DK-GEN-09, DK-GEN-10, DK-GEN-11, DK-DIAG-04, DK-DIAG-05, DK-DIAG-06, DK-CONF-01. Also §§2.2/3.3/15 parity."""
    key='shared/material_pattern' if control=='material_property_chains' else 'shared/binary_relation' if control in {'inverse_properties','stereotype_relation_naming','relation_labels'} else 'shared/base_iri'
    document=load_json(key);options={'base_iri':str(BASE),'iri_strategy':'id','provenance':'none'}
    options[control]=fixture_path(METADATA,'metadata.yaml') if control=='metadata_file' else value
    if control=='input_policy':source_element(document,'C17')['unknownCLIInformation']='UNRECOGNIZED'
    elif control=='stereotype_policy':source_element(document,'C17')['stereotype']='unrecognizedCustomStereotype'
    elif control=='inverse_properties':
        source_element(document,'sFocus')['name']='workers' if value in {'named','none'} else None
        source_element(document,'sFocus')['cardinality']=None if value in {'named','all'} else '1'
    elif control in {'stereotype_relation_naming','relation_labels'}:
        source_element(document,'rFocus').update(name=None,stereotype='bringsAbout')
        source_element(document,'tFocus')['name']=None
        source_element(document,'cA')['stereotype']='event';source_element(document,'cB')['stereotype']='situation'
        if control=='stereotype_relation_naming':options['iri_strategy']='name'
    elif control=='omit_identifiers':options['iri_strategy']='name'
    elif control=='language':
        document.update(name='Project Text',languages=['nl'])
        source_element(document,'C17')['name']={'en':'Person','pt':'Pessoa'}
    source=write_input(tmp_path,document);destination=tmp_path/'actual.ttl';report_path=tmp_path/'actual.report'
    python=invoke.convert(source,options=options,workdir=tmp_path)
    process=invoke.cli(source,options=options,workdir=tmp_path,output_path=destination,diagnostics_path=report_path)
    _assert_process(process);cli=process.observation
    assert cli.outcome==python.outcome
    assert process.returncode=={'completed':0,'completed-with-errors':1,'aborted':3}[python.outcome]
    assert diagnostic_signatures(cli.diagnostics)==diagnostic_signatures(python.diagnostics)
    _report(invoke,report_path,cli)
    if python.outcome=='aborted':assert cli.ontology is None and not destination.exists();return
    actual=Graph().parse(destination,format='turtle')
    base=str(options['base_iri']);base=base if base.endswith(('#','/')) else base+'#'
    namespace=Namespace(base);ontology=URIRef(base[:-1] if base.endswith('#') else base)
    if options['iri_strategy']=='id':roots={namespace[element['id']] for element in source_elements(document)}
    elif control=='omit_identifiers':roots={namespace.Person}
    else:
        ids={element['id'] for element in source_elements(document)}
        mapping=lambda graph:{identifier:frozenset(graph.subjects(DCTERMS.identifier,Literal(identifier))) for identifier in ids}
        assert mapping(python.ontology)==mapping(actual)
        roots=set().union(*mapping(actual).values());assert roots
    roots.add(ontology)
    types={OWL.Class,OWL.ObjectProperty,OWL.DatatypeProperty,OWL.NamedIndividual,OWL.Restriction,OWL.Ontology,OWL.AsymmetricProperty,OWL.AllDifferent}|roots
    projected=lambda graph:rooted_graph(graph,roots,LOGICAL,type_objects=types,unordered_predicates={OWL.disjointWith,OWL.propertyDisjointWith})
    assert_graph_equal(projected(actual),projected(python.ontology))
    if control=='material_property_chains':
        assert property_chains(actual,BASE.tMaterial)==({(('inverse',BASE.tLeft),BASE.tRight)} if value!='none' else set())
    if control=='language':assert (BASE.C17,RDFS.label,Literal('Person',lang='fr')) in actual
    if control == 'omit_identifiers':
        for graph in (actual, python.ontology):
            assert ((BASE.Person, DCTERMS.identifier, Literal('C17')) in graph) == (not value)
            assert ((DCTERMS.identifier, RDF.type, OWL.AnnotationProperty) in graph) == (not value)
    if control=='metadata_file':
        assert (ontology,DCTERMS.title,Literal('External Ontology Title')) in actual
    if control=='provenance':
        if value=='none':assert cli.transformation_provenance_output==()
        elif value=='embedded':assert list(actual.objects(ontology,PROV.wasGeneratedBy)) and cli.embedded_output_configuration==()
        else:
            sidecar=destination.with_name(destination.stem+'.provenance.ttl')
            assert sidecar.is_file() and len(Graph().parse(sidecar,format='turtle'))>0


def test_cli_default_controls_match_python_defaults_and_record_effective_configuration(invoke,tmp_path):
    """Rules: DK-GEN-10, DK-IRI-02, DK-INV-01, DK-REL-07, DK-LBL-01, DK-DIAG-04, DK-DIAG-05, DK-DIAG-06. Also §15 defaults/parity."""
    source=fixture_path('shared/base_iri');destination=tmp_path/'defaults.ttl';report=tmp_path/'defaults.json'
    python=invoke.convert(source,options={'base_iri':str(BASE)},workdir=tmp_path)
    process=invoke.cli(source,options={'base_iri':str(BASE)},workdir=tmp_path,output_path=destination,diagnostics_path=report)
    _assert_process(process);assert process.returncode==0 and process.observation.outcome=='completed'
    for observed in (python,process.observation):
        assert observed.configuration_controls is not None
        for key,value in {**DEFAULTS,'base_iri':str(BASE)}.items():assert observed.configuration_controls[key]==value
        assert observed.provenance_roles is not None and observed.provenance_roles.get('configuration')
        config=observed.provenance_roles['configuration'][0]
        assert isinstance(observed.configuration_literal,Literal) and isinstance(yaml.safe_load(str(observed.configuration_literal)),dict)
        assert (config,PROV.value,observed.configuration_literal) in observed.ontology
        assert list(observed.ontology.objects(config,DCTERMS.format)) and observed.configuration_format=='yaml'
    assert (BASE.Person,RDF.type,OWL.Class) in Graph().parse(destination,format='turtle')
    assert process.observation.embedded_output_configuration==()
    reported=_report(invoke,report,process.observation)
    produced,mirrored=invoke.diagnostic_mirror_records(process,reported)
    assert mirrored==produced


def _dkgm_mode_from_provenance(invoke, graph, source_bytes):
    assert isinstance(graph, Graph)
    source_digest = sha256(source_bytes).hexdigest()
    source_artifacts = invoke.read_source_artifacts(graph)
    activities = {activity for activity in graph.objects(ONTOLOGY, PROV.wasGeneratedBy)
                  if (activity, RDF.type, PROV.Activity) in graph}
    used = {entity for activity in activities for entity in graph.objects(activity, PROV.used)}
    source_entities = {entity for entity in used for checksum in graph.objects(entity, SPDX.checksum)
                       if (entity, RDF.type, PROV.Entity) in graph
                       and (checksum, SPDX.algorithm, SPDX.checksumAlgorithm_sha256) in graph
                       and any(str(value).casefold() == source_digest
                               for value in graph.objects(checksum, SPDX.checksumValue))}
    assert source_entities, 'The activity must use the consumed source JSON artifact'
    configurations = {entity for entity in used if list(graph.objects(entity, PROV.value))
                      and any('yaml' in str(value).casefold() for value in graph.objects(entity, DCTERMS.format))}
    assert len(configurations) == 1
    configuration = next(iter(configurations))
    assert (configuration, RDF.type, PROV.Entity) in graph
    assert configuration not in source_entities and configuration not in source_artifacts
    assert any((activity, PROV.used, configuration) in graph
               and any((activity, PROV.used, entity) in graph for entity in source_entities)
               for activity in activities)
    literals = set(graph.objects(configuration, PROV.value))
    assert len(literals) == 1
    value = next(iter(literals))
    assert isinstance(value, Literal)
    settings = yaml.safe_load(str(value))
    assert isinstance(settings, dict)
    return read_dkgm_mode_setting(settings)


def _assert_dkgm_cli_diagnostics(invoke, process, report_path, python, mode):
    converted, native = invoke.cli_report_content(process)
    assert converted.outcome == native.outcome == 'completed'
    assert Counter(converted.events) <= Counter(native.events)
    payload = json.loads(report_path.read_bytes())
    records = Counter((severity, code, message, effect, tuple(sorted(sources, key=repr)), iri)
                      for severity, code, message, effect, sources, iri in native.events)
    assert _cli_json_report_contract(payload) == ('completed', records)
    assert not process.console

    def vocabulary_notices(events):
        return Counter(event for event in events if dkgm_chain_facts(event[2], event[3]))

    produced = vocabulary_notices(converted.events)
    assert vocabulary_notices(native.events) == produced
    for events in (produced, vocabulary_notices(invoke.report_content(python).events)):
        if mode == 'none':
            assert any(event[0] == 'WARNING' and DKGM_CHAIN_WARNING_FACTS <= dkgm_chain_facts(event[2], event[3])
                       for event in events)
        else:
            assert not events


@pytest.mark.parametrize('provenance', ['embedded', 'sidecar'])
@pytest.mark.parametrize('mode', [None, 'import', 'embed', 'none'],
                         ids=['default', 'import', 'embed', 'none'])
def test_dkgm_vocabulary_cli_python_parity_and_effective_configuration(invoke, tmp_path, monkeypatch, mode, provenance):
    """Rules: DK-GEN-03, DK-GEN-04, DK-GEN-09, DK-GEN-10, DK-GEN-11, DK-REL-09, DK-REL-10, DK-REL-11, DK-REL-19, DK-DIAG-01, DK-DIAG-04, DK-DIAG-05; §15 defaults and parity.

    Configurable DKGM vocabulary delivery, Alternative A, 31ee95dbc43cd411987862a81b80f6f8383e2761.
    #58 A F1/F2 cover exact declarations and imports and observe network attempts.
    """
    document = load_json('shared/binary_relation')
    source_element(document, 'rFocus')['stereotype'] = 'memberOf'
    source_element(document, 'sFocus')['cardinality'] = '1'
    source_element(document, 'tFocus')['cardinality'] = '2'
    assert not fixture_issues(document)
    source = write_input(tmp_path, document)
    source_bytes = source.read_bytes()
    options = {'base_iri': str(BASE), 'iri_strategy': 'id', 'input_policy': 'strict', 'provenance': provenance,
               'metadata_file': fixture_path(METADATA, 'metadata.yaml')}
    if mode is not None:
        options['dkgm_vocabulary'] = mode
    destination = tmp_path / 'output.ttl'
    report_path = tmp_path / 'report.json'
    process = invoke.cli(source, options={**options, 'console_level': 'error'}, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report_path,
                         faults=(Fault('network', 'unavailable'),))
    assert process.execution_trace['network_probe'] == {'active': True, 'attempts': []}
    assert process.returncode == 0, process.stderr.decode('utf-8', errors='replace')
    assert process.conversion_started is True
    python = _convert_without_network(invoke, monkeypatch, source, options, tmp_path)
    assert python.outcome == process.observation.outcome == 'completed'
    actual = Graph().parse(destination, format='turtle')
    expected_mode = 'import' if mode is None else mode
    expected_imports = {(ONTOLOGY, DKGM_ONTOLOGY)} if expected_mode == 'import' else set()
    for graph in (actual, python.ontology):
        assert_dkgm_vocabulary(graph, ONTOLOGY, expected_mode, bridges={(BASE.tFocus, DKGM.memberOf)})
        assert set(graph.subject_objects(OWL.imports)) == expected_imports
        assert (ONTOLOGY, DCTERMS.title, Literal('External Ontology Title')) in graph
        assert set(graph.subjects(RDF.type, OWL.AnnotationProperty)) == METADATA_ANNOTATIONS
        for owner, prop, qualifier, bound in (
                (BASE.cA, BASE.tFocus, BASE.cB, 2), (BASE.cB, BASE.sFocus, BASE.cA, 1)):
            assert set(graph.objects(prop, RDFS.domain)) == {owner}
            assert set(graph.objects(prop, RDFS.range)) == {qualifier}
            facts = cardinality_facts(graph, owner, prop)
            assert [(kind, number) for kind, number, _, _ in facts] == [('exact', bound)]
            assert_cardinality_qualifiers(graph, facts, qualifier)
    assert (BASE.tFocus, RDF.type, OWL.AsymmetricProperty) in actual
    # Both DKGM contributions match the same expected conclusions and ordered
    # members above. Compare the remaining graph without traversing core lists.
    roots = {ONTOLOGY, BASE.cA, BASE.cB, BASE.tFocus, BASE.sFocus}
    predicates = LOGICAL | {OWL.imports}
    assert_graph_equal(rooted_graph(actual, roots, predicates, unordered_predicates={OWL.disjointWith}),
                       rooted_graph(python.ontology, roots, predicates, unordered_predicates={OWL.disjointWith}))
    _assert_dkgm_cli_diagnostics(invoke, process, report_path, python, expected_mode)

    if provenance == 'sidecar':
        cli_provenance = Graph().parse(destination.with_name('output.provenance.ttl'), format='turtle')
        python_provenance = python.provenance
        for graph in (cli_provenance, python_provenance):
            assert not list(graph.subjects(RDF.type, OWL.AnnotationProperty))
    else:
        cli_provenance, python_provenance = actual, python.ontology
    assert {'cli': _dkgm_mode_from_provenance(invoke, cli_provenance, source_bytes),
            'python': _dkgm_mode_from_provenance(invoke, python_provenance, source_bytes)} == {
                'cli': expected_mode, 'python': expected_mode}


@pytest.mark.parametrize('scenario',['info','warning','singleton','instantiation','partial','duplicate_abort','unprocess','provenance_abort'])
def test_cli_exit_outcome_and_json_mirror_cover_success_recovery_abort_and_loss_notices(invoke,tmp_path,scenario):
    """Rules: DK-DIAG-04, DK-DIAG-05, DK-DIAG-14, DK-DIAG-15, DK-DIAG-16, DK-DIAG-17, DK-INS-02, DK-GEN-10; §15.

    T2 owner-authorized audit remediation verifies the report and default-info
    display against native records from the same CLI execution.
    """
    source,options,faults=_source(tmp_path,scenario);destination=tmp_path/'out.ttl';path=tmp_path/'exact-name.reportdata'
    process=invoke.cli(source,options=options,workdir=tmp_path,output_path=destination,diagnostics_path=path,faults=faults)
    _assert_process(process);result=process.observation
    expected='completed-with-errors' if scenario=='partial' else 'aborted' if scenario in {'duplicate_abort','unprocess','provenance_abort'} else 'completed'
    assert result.outcome==expected and process.returncode=={'completed':0,'completed-with-errors':1,'aborted':3}[expected]
    report, converted, native = _assert_cli_report_and_display(invoke, process, path)
    if expected=='aborted':assert not destination.exists() and result.ontology is None
    else:assert destination.is_file() and len(Graph().parse(destination,format='turtle'))>0
    if scenario=='info':
        assert {'abstractness','derived_status','extensionality'}<={d.kind for d in report.diagnostics if d.severity=='INFO'}
    elif scenario=='singleton':assert any(d.kind=='singleton_completeness' and d.severity=='INFO' for d in report.diagnostics)
    elif scenario=='instantiation':
        warnings=[d for d in report.diagnostics if d.kind=='discarded_instantiation_data']
        assert len(warnings)==1 and warnings[0].severity=='WARNING' and 'rInstantiation' in warnings[0].source_ids
        assert {'association_data_not_materialized','discarded_identifier','discarded_association_name',
                'discarded_role_names','discarded_multiplicities','discarded_characteristics'}<=warnings[0].facts
        assert warnings[0].generated_iris==()
        assert converted.outcome==native.outcome=='completed'
        non_info=[ev for ev in native.events if ev[0]!='INFO']
        assert len(non_info)==1 and non_info[0][0]=='WARNING' and non_info[0][5] is None
        assert {ev[1] for ev in native.events if ev[0]=='INFO'}<={'ABSTRACTNESS_ANNOTATION'}
        delivered=Graph().parse(destination,format='turtle')
        assert_graph_equal(delivered,result.ontology)
        baseline_doc=load_json('shared/instantiation')
        baseline_doc['model']['contents'].remove(source_element(baseline_doc,'rInstantiation'))
        baseline_res=invoke.convert(write_input(tmp_path,baseline_doc,'without_instantiation.json'),options=options,workdir=tmp_path)
        assert baseline_res.outcome=='completed'
        assert_graph_equal(delivered,baseline_res.ontology)
        for ptype in (OWL.ObjectProperty,OWL.DatatypeProperty,OWL.AnnotationProperty,OWL.Restriction,OWL.Axiom,RDF.Statement):
            assert not list(delivered.subjects(RDF.type,ptype))
        counts={OWL.minCardinality,OWL.maxCardinality,OWL.cardinality,OWL.minQualifiedCardinality,OWL.maxQualifiedCardinality,OWL.qualifiedCardinality}
        assert not any(p in counts for _,p,_ in delivered)
        assert not list(delivered.triples((None,OWL.propertyChainAxiom,None)))
        assert not list(delivered.triples((None,OWL.inverseOf,None)))
        assert not any(term in {BASE.rInstantiation,BASE.sInstantiation,BASE.tInstantiation} for triple in delivered for term in triple)
        assert not [c for c in generated_comment_meanings(delivered) if c.context in {'relation','source_end','target_end'}]
        assert read_rdf_provenance(delivered,None,'none')['transformation_provenance_output']==()
        assert {OWL.Class,OWL.NamedIndividual,BASE.cCategorizer,BASE.cOtherCategorizer}<=set(delivered.objects(BASE.cSpecific,RDF.type))
        assert (BASE.cOutside,RDF.type,BASE.cCategorizer) not in delivered
        discarded = ('DISCARDED_ASSOCIATION_SENTINEL', 'DISCARDED_SOURCE_ROLE_SENTINEL',
                     'DISCARDED_TARGET_ROLE_SENTINEL', 'DISCARDED_DESCRIPTION_SENTINEL', '37..41', '43..47')
        report_text=path.read_text(encoding='utf-8')
        console_text=(process.stdout+process.stderr).decode('utf-8',errors='replace')
        assert not any(value in text for text in (report_text,console_text,str(list(delivered))) for value in discarded)
        assert not any(ident in text for text in (report_text,console_text) for ident in ('sInstantiation','tInstantiation'))
    elif scenario=='partial':assert any(d.severity=='ERROR' for d in report.diagnostics)


@pytest.mark.parametrize('level',['info','warning','error'])
@pytest.mark.parametrize('scenario',['info','warning','partial','duplicate_abort'])
def test_console_threshold_filters_only_display_and_keeps_reports_outcomes_exit_and_graph(invoke,tmp_path,level,scenario):
    """Rules: DK-DIAG-04, DK-DIAG-05, DK-IRI-04; §15.

    T2 owner-authorized audit remediation checks both displays and reports
    against their own native events before comparing executions.
    """
    source, options, faults = _source(tmp_path, scenario)
    observations = []
    for label, selected in (('baseline', 'info'), ('selected', level)):
        directory = tmp_path / label
        directory.mkdir()
        destination = directory / 'out.ttl'
        report_path = directory / 'report.json'
        process = invoke.cli(source, options={**options, 'console_level': selected}, workdir=directory,
                             output_path=destination, diagnostics_path=report_path, faults=faults)
        _assert_process(process)
        _, converted, native = _assert_cli_report_and_display(invoke, process, report_path, console_level=selected)
        assert native.events  # These scenarios produce diagnostics even with a quiet display.
        assert destination.is_file() == (scenario != 'duplicate_abort')
        observations.append((process, converted, native))
    (first, first_converted, first_native), (second, second_converted, second_native) = observations
    assert first.returncode==second.returncode and first.observation.outcome==second.observation.outcome
    assert diagnostic_record_counts(first_converted.events) == diagnostic_record_counts(second_converted.events)
    assert diagnostic_record_counts(first_native.events) == diagnostic_record_counts(second_native.events)
    class_iri=BASE.unnamedClass_C17 if scenario=='warning' else BASE.C17
    if scenario=='warning':
        for observed in (first.observation,second.observation):
            assert observed.ontology is not None
            assert (class_iri,RDF.type,OWL.Class) in observed.ontology
    if first.observation.ontology is None:assert second.observation.ontology is None
    else:
        roots={class_iri,BASE.cA,BASE.cB,BASE.tFocus,BASE.sFocus,ONTOLOGY}
        types={OWL.Class,OWL.ObjectProperty,OWL.Restriction,OWL.Ontology}
        projection=lambda g:rooted_graph(g,roots,LOGICAL,type_objects=types)
        assert_graph_equal(projection(first.observation.ontology),projection(second.observation.ontology))


def test_cli_creates_no_diagnostics_report_when_option_is_absent(invoke,tmp_path):
    """Rules: DK-DIAG-04."""
    source, options, _ = _source(tmp_path, 'warning')
    destination = tmp_path / 'out.ttl'
    before = set(tmp_path.rglob('*'))
    process = invoke.cli(source, options=options, workdir=tmp_path, output_path=destination)
    assert '--diagnostics-file' not in process.command
    assert process.returncode == 0 and process.observation.outcome == 'completed'
    assert process.observation.diagnostics_exports == ()
    missing_name = [event for event in process.observation.diagnostics
                    if event.kind == 'missing_name' and event.severity == 'WARNING']
    assert missing_name
    for event in missing_name:
        warning_text = ' '.join(event.raw.message.split())
        assert any(display.severity == event.severity and warning_text in ' '.join(display.message.split())
                   for display in process.console)
    assert destination.is_file()
    assert set(tmp_path.rglob('*')) - before == {destination}


@pytest.mark.parametrize('scenario',['info','partial','duplicate_abort'])
def test_cli_and_separate_python_exports_use_the_same_real_schema_and_event_content(invoke,tmp_path,scenario):
    """Rules: DK-DIAG-04, DK-DIAG-05. Also §15 Python export/parity."""
    source,options,faults=_source(tmp_path,scenario)
    python=invoke.convert(source,options=options,workdir=tmp_path,faults=faults)
    python_path=tmp_path/'python.json';cli_path=tmp_path/'cli.json'
    assert invoke.export_diagnostics(python,python_path).failure is None
    process=invoke.cli(source,options=options,workdir=tmp_path,output_path=tmp_path/'out.ttl',diagnostics_path=cli_path,faults=faults)
    left=_report(invoke,python_path,python);right=_report(invoke,cli_path,process.observation)
    assert left.schema==right.schema
    assert left.outcomes==right.outcomes
    assert diagnostic_signatures(left.diagnostics)==diagnostic_signatures(right.diagnostics)


STABLE_DIAGNOSTIC_CODES = frozenset({
    "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
    "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY",
})


def _diagnostic_core_request(tmp_path, case, policy):
    """Keep the complete shared export-style source, except for the stated defect."""
    document = load_json("shared/core_model")
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "none", "input_policy": policy}
    faults, defects = (), set()
    source = tmp_path / "source.json"
    if case == "unreadable_source":
        assert not source.exists()
        return source, options, faults
    if case == "malformed_json":
        source.write_text('{"type": "Project",', encoding="utf-8")
        return source, options, faults
    if case == "placeholder_base":
        options.pop("base_iri")
    elif case == "unsupported_root":
        document["type"] = "UnsupportedRoot"
        defects = {"wrong_container_type", "unknown_element"}
    elif case == "duplicate_id":
        duplicate = copy.deepcopy(source_element(document, "cOrg"))
        duplicate["id"] = "cPerson"
        document["model"]["contents"].append(duplicate)
        defects = {"duplicate_id:cPerson"}
    elif case == "unknown_field":
        source_element(document, "cPerson")["unrecognizedField"] = True
        defects = {"unknown_field:unrecognizedField"}
    elif case == "unknown_element":
        foreign = copy.deepcopy(source_element(document, "cOrg"))
        foreign.update(id="foreignElement", type="ForeignElement")
        document["model"]["contents"].append(foreign)
        defects = {"unknown_element"}
    elif case in {"required_embedded", "required_sidecar"}:
        options["provenance"] = case.removeprefix("required_")
        faults = (Fault("provenance", "construct"),)
    elif case == "missing_cardinality":
        del source_element(document, "aAge")["cardinality"]
    elif case == "invalid_cardinality":
        # Explicitly untranslatable bound; the exporter-style carrier is a string.
        source_element(document, "aAge")["cardinality"] = "1..n"
    elif case == "recognized_omissions":
        document["model"]["description"] = "Omitted package description"
        document["model"]["propertyAssignments"] = {"language": "fr", "tag": "Omitted custom metadata"}
        source_element(document, "cPerson")["restrictedTo"] = ["situation"]
    else:
        raise AssertionError(f"Unlisted diagnostic-core case: {case}")
    assert fixture_issues(document) == defects
    return write_input(tmp_path, document, source.name), options, faults


def _assert_native_json_mirror(invoke, observation, path):
    content = invoke.report_content(observation)
    assert invoke.export_diagnostics(observation, path).failure is None
    assert _cli_json_report_contract(json.loads(path.read_bytes())) == (
        content.outcome, diagnostic_record_counts(content.events))
    return content


def _assert_cli_json_and_console(invoke, process, path):
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome
    delivered_records = diagnostic_record_counts(delivered.events)
    assert diagnostic_record_counts(converted.events) <= delivered_records
    assert _cli_json_report_contract(json.loads(path.read_bytes())) == (
        delivered.outcome, delivered_records)
    # Code equality is checked only when the observed console record displays it.
    assert console_covers_diagnostic_records(process.console, delivered.events)
    return delivered


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("case", ["mixed_edge", "mixed_set", "residual_id"])
def test_rd02_consolidation_cli_python_recovery_and_diagnostics(invoke, tmp_path, input_policy, case):
    """Rules: DK-GEN-12, DK-DIAG-04, DK-DIAG-05; §3.4, §15. Mixed constructs and residual identity recovery."""
    document = mixed_hierarchy_document()
    if case == "mixed_edge":
        source_element(document, "gLeft")["general"] = {"id": "cBase", "type": "Class"}
    elif case == "mixed_set":
        affected = source_element(document, "gsFirst")
        affected.update(isComplete=True, isDisjoint=True)
        affected["generalizations"] += [{"id": identifier, "type": "Generalization"} for identifier in ("gLeft", "gRight")]
    else:
        # An invalid identity prevents the independent relation mapping and
        # leaves its explicit generalization's required endpoint unresolved.
        del source_element(document, "rLeft")["id"]
    assert fixture_issues(document) == ({"invalid_id", "unresolved_reference:rLeft"} if case == "residual_id" else set())
    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "inverse_properties": "all",
               "provenance": "sidecar", "input_policy": input_policy}
    eligible = input_policy == "best-effort"
    expected = "completed-with-errors" if eligible else "aborted"
    destination, report = tmp_path / "out.ttl", tmp_path / "cli.json"
    process = invoke.cli(source, options=options, workdir=tmp_path, output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=tmp_path)
    assert process.conversion_started
    assert process.returncode == (1 if eligible else 3)
    assert invoke.read_outcome(python) == expected
    assert _assert_native_json_mirror(invoke, python, tmp_path / "python.json").outcome == expected
    assert _assert_cli_json_and_console(invoke, process, report).outcome == expected
    for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
        assert all(event.code != "INTERNAL_TRANSFORMATION_FAILURE" for event in events)
        if case == "residual_id":
            assert any(event.kind == "missing_id" and event.severity == "ERROR" for event in events)
        else:
            assert any(mixed_hierarchy_error(event, "gsFirst" if case == "mixed_set" else "gLeft", is_set=case == "mixed_set")
                       for event in events)
    assert (invoke.read_ontology(python) is not None) == eligible
    assert (invoke.read_provenance(python) is not None) == eligible
    assert destination.is_file() == eligible
    assert destination.with_name("out.provenance.ttl").is_file() == eligible
    if eligible:
        graph = load_graph(destination)
        assert_graph_equal(graph, invoke.read_ontology(python))
        assert (BASE.tRight, RDFS.subPropertyOf, BASE.tParent) in graph
        assert (BASE.sRight, RDFS.subPropertyOf, BASE.sParent) in graph
        assert (BASE.cOne, RDF.type, BASE.cOtherCategorizer) in graph
        if case == "mixed_set":
            assert not list(graph.subjects(RDF.type, BASE.cCategorizer))
            assert not list(graph.triples((None, OWL.propertyDisjointWith, None)))
        else:
            assert (BASE.tLeft, RDFS.subPropertyOf, BASE.tParent) not in graph
            assert (BASE.sLeft, RDFS.subPropertyOf, BASE.sParent) not in graph


@pytest.mark.parametrize("input_policy", ["strict", "best-effort"])
def test_rd02_consolidation_mixed_set_report_failure_precedence(invoke, tmp_path, input_policy):
    """Rules: DK-GEN-12, DK-DIAG-04, DK-DIAG-05; §15 exit code 4."""
    document = mixed_hierarchy_document()
    source_element(document, "gsFirst")["generalizations"].append({"id": "gLeft", "type": "Generalization"})
    source = write_input(tmp_path, document)
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar", "input_policy": input_policy}
    process = invoke.cli(source, options=options, workdir=tmp_path, output_path=destination, diagnostics_path=report)
    assert process.returncode == 4 and not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    eligible = input_policy == "best-effort"
    assert converted.outcome == delivered.outcome == ("completed-with-errors" if eligible else "aborted")
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert any(mixed_hierarchy_error(event, "gsFirst", is_set=True) for event in process.observation.diagnostics)
    assert destination.is_file() == eligible
    assert destination.with_name("out.provenance.ttl").is_file() == eligible


@pytest.mark.parametrize("carrier", ["absent", "null"])
@pytest.mark.parametrize("input_policy", POLICIES)
def test_absent_attribute_property_type_cli_python_parity(invoke, tmp_path, carrier, input_policy):
    """Rules: DK-ATT-01, DK-DAT-03, DK-DIAG-04, DK-DIAG-05; §15."""
    document = load_json("shared/core_model")
    focus = source_element(document, "aAge")
    if carrier == "absent":
        del focus["propertyType"]
    else:
        focus["propertyType"] = None
    assert not fixture_issues(document)
    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar",
               "input_policy": input_policy}
    expected = ("completed" if carrier == "null" else
                "completed-with-errors" if input_policy == "best-effort" else "aborted")
    eligible = expected != "aborted"
    destination, report = tmp_path / "out.ttl", tmp_path / "cli.json"
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=tmp_path)
    assert process.conversion_started
    assert process.returncode == {"completed": 0, "completed-with-errors": 1, "aborted": 3}[expected]
    assert invoke.read_outcome(python) == expected
    exported = _assert_native_json_mirror(invoke, python, tmp_path / "python.json")
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert exported.outcome == delivered.outcome == expected
    for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
        assert all(event.code != "INTERNAL_TRANSFORMATION_FAILURE" for event in events)
        if carrier == "absent":
            assert any(absent_attribute_property_type_error(event, "aAge") for event in events)
        else:
            assert not any(event.severity == "ERROR" or "absent_attribute_property_type" in event.facts
                           for event in events)
    assert (invoke.read_ontology(python) is not None) == eligible
    assert (invoke.read_provenance(python) is not None) == eligible
    assert destination.is_file() == eligible
    assert destination.with_name("out.provenance.ttl").is_file() == eligible
    if eligible:
        graph = load_graph(destination)
        assert_graph_equal(graph, invoke.read_ontology(python))
        assert (BASE.aNote, RDF.type, OWL.DatatypeProperty) in graph
        if carrier == "null":
            assert (BASE.aAge, RDF.type, OWL.DatatypeProperty) in graph
            assert (BASE.aAge, RDFS.domain, BASE.cPerson) in graph
            assert not list(graph.objects(BASE.aAge, RDFS.range))
        else:
            assert not any(BASE.aAge in triple for triple in graph)


@pytest.mark.parametrize("input_policy", ["strict", "best-effort"])
def test_absent_attribute_property_type_report_failure_takes_precedence(invoke, tmp_path, input_policy):
    """Rules: DK-ATT-01, DK-DIAG-04, DK-DIAG-05; §15 exit code 4."""
    document = load_json("shared/core_model")
    del source_element(document, "aAge")["propertyType"]
    source = write_input(tmp_path, document)
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar",
               "input_policy": input_policy}
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    assert process.returncode == 4
    assert not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    eligible = input_policy == "best-effort"
    assert converted.outcome == delivered.outcome == ("completed-with-errors" if eligible else "aborted")
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert any(absent_attribute_property_type_error(event, "aAge") for event in process.observation.diagnostics)
    assert destination.is_file() == eligible
    assert destination.with_name("out.provenance.ttl").is_file() == eligible


@pytest.mark.parametrize("scope", ["root", "nested"])
@pytest.mark.parametrize("form", ["absent", "object"])
@pytest.mark.parametrize("input_policy", POLICIES)
def test_package_contents_cli_python_parity(invoke, tmp_path, scope, form, input_policy):
    """Rules: DK-GEN-06, DK-DIAG-04, DK-DIAG-05; §15. RD-02 reduced-scope Alternative A."""
    source = write_input(tmp_path, package_contents_document(scope, form))
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar",
               "input_policy": input_policy}
    valid = form == "absent"
    recover = not valid and scope == "nested" and input_policy == "best-effort"
    outcome = "completed" if valid else "completed-with-errors" if recover else "aborted"
    eligible = valid or recover
    destination, report = tmp_path / "out.ttl", tmp_path / "cli.json"
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=tmp_path)
    assert process.conversion_started
    assert process.returncode == {"completed": 0, "completed-with-errors": 1, "aborted": 3}[outcome]
    assert invoke.read_outcome(python) == outcome
    exported = _assert_native_json_mirror(invoke, python, tmp_path / "python.json")
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert exported.outcome == delivered.outcome == outcome
    for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
        if valid:
            assert not any(event.severity in {"WARNING", "ERROR"} for event in events)
        else:
            package_id, package_path = ("binaryProjectRoot", "$.model") if scope == "root" else ("pNested", "$.model.contents[1]")
            assert any(malformed_package_contents_diagnostic(event, package_id, package_path) for event in events)
            assert all(event.code != "INTERNAL_TRANSFORMATION_FAILURE" for event in events)
            if scope == "nested":
                assert all(event.code != "UNPROCESSABLE_DOCUMENT" for event in events)
    assert (invoke.read_ontology(python) is not None) == eligible
    assert (invoke.read_provenance(python) is not None) == eligible
    assert destination.is_file() == eligible
    assert destination.with_name("out.provenance.ttl").is_file() == eligible
    if eligible:
        assert_graph_equal(load_graph(destination), invoke.read_ontology(python))


@pytest.mark.parametrize("scope", ["root", "nested"])
def test_package_contents_report_failure_takes_precedence(invoke, tmp_path, scope):
    """Rules: DK-GEN-06, DK-DIAG-04, DK-DIAG-05; §15 exit code 4."""
    source = write_input(tmp_path, package_contents_document(scope, "object"))
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar",
               "input_policy": "best-effort"}
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    assert process.returncode == 4
    assert not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    expected = "aborted" if scope == "root" else "completed-with-errors"
    assert converted.outcome == delivered.outcome == expected
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert destination.is_file() == (scope == "nested")
    assert destination.with_name("out.provenance.ttl").is_file() == (scope == "nested")
    package_id, package_path = ("binaryProjectRoot", "$.model") if scope == "root" else ("pNested", "$.model.contents[1]")
    assert any(malformed_package_contents_diagnostic(event, package_id, package_path)
               for event in process.observation.diagnostics)
    if scope == "nested":
        assert all(event.code != "UNPROCESSABLE_DOCUMENT" for event in process.observation.diagnostics)


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("case,expected_code", [
    ("placeholder_base", "PLACEHOLDER_BASE"),
    ("unreadable_source", "UNPROCESSABLE_DOCUMENT"),
    ("malformed_json", "UNPROCESSABLE_DOCUMENT"),
    ("unsupported_root", "UNPROCESSABLE_DOCUMENT"),
    ("duplicate_id", "DUPLICATE_SOURCE_ID"),
    ("unknown_field", "UNKNOWN_INFORMATION"),
    ("unknown_element", "UNKNOWN_INFORMATION"),
    ("required_embedded", "REQUIRED_PROVENANCE"),
    ("required_sidecar", "REQUIRED_PROVENANCE"),
], ids=["placeholder", "unreadable", "malformed_json", "unsupported_root", "duplicate",
        "unknown_field", "unknown_element", "required_embedded", "required_sidecar"])
def test_stable_diagnostic_core_matches_conditions_across_interfaces(invoke, tmp_path, case, expected_code, input_policy):
    """Rules: DK-DIAG-04, DK-DIAG-05, DK-IRI-01, DK-GEN-10; §3.2, §3.4, §15.

    RD-04 eight-code core, e62454b98933a6ba6cb5890084fa7353d671c5a5, and
    closed v1 catalogue boundary at bd80df44bf9f4bb70ab6b7b9047c8a716fa9466c.
    Native Python, separate JSON exports, actual CLI JSON and displayed codes
    must agree without fixing wording, diagnostic multiplicity or ordering.
    """
    source, options, faults = _diagnostic_core_request(tmp_path, case, input_policy)
    warning = case == "placeholder_base" or (case.startswith("unknown_") and input_policy != "strict")
    severity, outcome = ("WARNING", "completed") if warning else ("ERROR", "aborted")
    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    python = invoke.convert(source, options=options, workdir=python_dir, faults=faults)
    assert python.outcome == outcome
    events = invoke.read_diagnostics(python)
    assert any(event.code == expected_code and event.severity == severity for event in events)
    assert not list(python_dir.iterdir()), "Python conversion must not persist diagnostics automatically"
    native = _assert_native_json_mirror(invoke, python, python_dir / "report.json")
    assert any(code == expected_code and level == severity for level, code, *_ in native.events)

    destination, report = cli_dir / "out.ttl", cli_dir / "report.json"
    process = invoke.cli(source, options=options, workdir=cli_dir, output_path=destination,
                         diagnostics_path=report, faults=faults)
    assert process.returncode == (0 if outcome == "completed" else 3), process.stderr
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert delivered.outcome == outcome
    assert any(code == expected_code and level == severity for level, code, *_ in delivered.events)
    if outcome == "aborted":
        assert invoke.read_ontology(python) is None and invoke.read_provenance(python) is None
        assert not destination.exists() and not (cli_dir / "out.provenance.ttl").exists()
    else:
        assert isinstance(invoke.read_ontology(python), Graph)
        assert destination.is_file() and len(Graph().parse(destination, format="turtle")) > 0
    if case.startswith("required_"):
        assert python.operations and process.execution_trace["provenance_probe"]["calls"]


@pytest.mark.parametrize("input_policy", [None, *POLICIES], ids=["default", *POLICIES])
@pytest.mark.parametrize("condition", ["absent", "null", "non_array"])
def test_unusable_membership_container_diagnostics_match_python_and_cli(
        invoke, tmp_path, condition, input_policy):
    """Rules: DK-DIAG-12, DK-DIAG-04, DK-DIAG-05; §15 diagnostic access, exit codes and delivery.

    RD-02 Alternative A, 5f8de1888f307c42b55c40bfac82ea07f60836a7.
    Assert the condition and locator using native data, without fixing its provisional code.
    """
    document = load_json("shared/categorizers")
    affected = source_element(document, "gsFirst")
    if condition == "absent":
        del affected["generalizations"]
    else:
        affected["generalizations"] = None if condition == "null" else {"id": "gOne", "type": "Generalization"}
    assert fixture_issues(document) == ({"malformed_membership"} if condition == "non_array" else set())
    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar"}
    if input_policy is not None:
        options["input_policy"] = input_policy
    recover = input_policy == "best-effort"
    outcome = "completed-with-errors" if recover else "aborted"

    destination, report = tmp_path / "out.ttl", tmp_path / "cli.json"
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=tmp_path)
    assert process.conversion_started is True
    assert process.returncode == (1 if recover else 3), process.stderr
    assert invoke.read_outcome(python) == outcome
    assert (invoke.read_ontology(python) is not None) == recover
    assert (invoke.read_provenance(python) is not None) == recover
    assert destination.is_file() == recover
    assert destination.with_name("out.provenance.ttl").is_file() == recover
    assert not python.diagnostics_exports

    exported = _assert_native_json_mirror(invoke, python, tmp_path / "python.json")
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert exported.outcome == delivered.outcome == outcome
    for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
        assert any(event.severity == "ERROR" and "gsFirst" in event.identified_sources
                   and f"membership_{condition}" in event.facts
                   and event.code and event.code not in STABLE_DIAGNOSTIC_CODES for event in events), events


@pytest.mark.parametrize("input_policy", ["strict", "best-effort"])
def test_unusable_membership_container_report_failure_takes_precedence(invoke, tmp_path, input_policy):
    """Rules: DK-DIAG-12, DK-DIAG-04, DK-DIAG-05; §15 exit code 4 precedence.

    RD-02 Alternative A, 5f8de1888f307c42b55c40bfac82ea07f60836a7.
    """
    document = load_json("shared/categorizers")
    source_element(document, "gsFirst")["generalizations"] = None
    assert not fixture_issues(document)
    source = write_input(tmp_path, document)
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "none", "input_policy": input_policy}
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    recover = input_policy == "best-effort"
    assert process.returncode == 4, process.stderr
    assert not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert process.observation.outcome == ("completed-with-errors" if recover else "aborted")
    assert destination.is_file() == recover
    assert any(event.severity == "ERROR" and "gsFirst" in event.identified_sources
               and "membership_null" in event.facts for event in process.observation.diagnostics)


@pytest.mark.parametrize("input_policy", [None, *POLICIES], ids=["default", *POLICIES])
@pytest.mark.parametrize("defect", [
    "malformed_reference", "dangling_id", "non_class_declaration", "primitive_datatype",
])
def test_unusable_categorizer_diagnostics_match_python_and_cli(invoke, tmp_path, defect, input_policy):
    """Rules: DK-HO-04, DK-CLS-03, DK-CLS-06, DK-CLS-07, DK-DIAG-04, DK-DIAG-05; §15 diagnostic access, exit codes and delivery.

    RD-02 Alternative A, 0f290d3afb830418297af13c30c4c65be1e13ca8.
    Assert the condition and locator using native data without fixing a provisional code.
    """
    document = load_json("shared/categorizers")
    affected = source_element(document, "gsFirst")
    affected.update(isComplete=True, isDisjoint=True)
    expected_issues = frozenset()
    if defect == "malformed_reference":
        affected["categorizer"] = "cCategorizer"
        expected_issues = frozenset({"malformed_reference"})
    elif defect == "dangling_id":
        affected["categorizer"] = {"id": "missingCategorizer", "type": "Class"}
        expected_issues = frozenset({"unresolved_reference:missingCategorizer"})
    elif defect == "non_class_declaration":
        affected["categorizer"] = {"id": "gOne", "type": "Generalization"}
    elif defect == "primitive_datatype":
        datatype = copy.deepcopy(source_element(document, "cBase"))
        datatype.update(id="dString", name="string", stereotype="datatype", isPowertype=True)
        document["model"]["contents"].append(datatype)
        affected["categorizer"] = {"id": "dString", "type": "Class"}
    assert fixture_issues(document) == expected_issues

    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar"}
    if input_policy is not None:
        options["input_policy"] = input_policy
    recover = input_policy == "best-effort"
    outcome = "completed-with-errors" if recover else "aborted"

    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    destination, report = cli_dir / "out.ttl", cli_dir / "cli.json"
    process = invoke.cli(source, options=options, workdir=cli_dir,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=python_dir)
    assert process.conversion_started is True
    assert process.returncode == (1 if recover else 3), process.stderr
    assert invoke.read_outcome(python) == outcome
    assert (invoke.read_ontology(python) is not None) == recover
    assert (invoke.read_provenance(python) is not None) == recover
    assert destination.is_file() == recover
    assert destination.with_name("out.provenance.ttl").is_file() == recover
    assert not python.diagnostics_exports and not list(python_dir.iterdir())

    exported = _assert_native_json_mirror(invoke, python, python_dir / "python.json")
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert exported.outcome == delivered.outcome == outcome
    for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
        assert any(event.severity == "ERROR" and "gsFirst" in event.identified_sources
                   and "unusable_categorizer" in event.facts
                   and event.code and event.code not in STABLE_DIAGNOSTIC_CODES for event in events), events
    if recover:
        delivered_graph = load_graph(destination)
        assert_graph_equal(delivered_graph, invoke.read_ontology(python))
        assert {s for s in delivered_graph.subjects(RDF.type, OWL.Class) if isinstance(s, URIRef)} == {
            BASE.cBase, BASE.cOne, BASE.cTwo, BASE.cOutside, BASE.cDeep,
            BASE.cCategorizer, BASE.cOtherCategorizer,
        }
        assert {frozenset(pair) for pair in delivered_graph.subject_objects(OWL.disjointWith)} == {
            frozenset((BASE.cOne, BASE.cTwo)),
            frozenset((BASE.cCategorizer, BASE.cOtherCategorizer)),
        }
        unions = [o for o in delivered_graph.objects(BASE.cBase, RDFS.subClassOf) if isinstance(o, BNode)]
        assert len(unions) == 1
        assert set(rdf_list(delivered_graph, one_object(delivered_graph, unions[0], OWL.unionOf))) == {BASE.cOne, BASE.cTwo}
        assert set(delivered_graph.subjects(RDF.type, OWL.NamedIndividual)) == {BASE.cOne}
        assert not list(delivered_graph.subjects(RDF.type, BASE.cCategorizer))
        assert not any(term in {BASE.gsFirst, BASE.dString, XSD.string, BASE.missingCategorizer, BASE.gOne}
                       for triple in delivered_graph for term in triple)


@pytest.mark.parametrize("input_policy", ["strict", "best-effort"])
def test_unusable_categorizer_report_failure_takes_precedence(invoke, tmp_path, input_policy):
    """Rules: DK-HO-04, DK-DIAG-04, DK-DIAG-05; §15 exit code 4 precedence.

    RD-02 Alternative A, 0f290d3afb830418297af13c30c4c65be1e13ca8.
    """
    document = load_json("shared/categorizers")
    source_element(document, "gsFirst").update(
        isComplete=True, isDisjoint=True,
        categorizer={"id": "missingCategorizer", "type": "Class"},
    )
    assert fixture_issues(document) == {"unresolved_reference:missingCategorizer"}
    source = write_input(tmp_path, document)
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "none", "input_policy": input_policy}
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    recover = input_policy == "best-effort"
    assert process.returncode == 4, process.stderr
    assert not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert process.observation.outcome == ("completed-with-errors" if recover else "aborted")
    assert destination.is_file() == recover
    assert any(event.severity == "ERROR" and "gsFirst" in event.identified_sources
               and "unusable_categorizer" in event.facts
               and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
               for event in process.observation.diagnostics)


def _relation_set_categorizer_document(categorizer_case):
    document = load_json("shared/binary_relation")
    r_one = copy.deepcopy(source_element(document, "rFocus"))
    r_one.update(id="rOne", name="specializesOne")
    r_one["properties"][0].update(id="sOne", name="workersOne")
    r_one["properties"][1].update(id="tOne", name="employersOne")
    r_two = copy.deepcopy(source_element(document, "rFocus"))
    r_two.update(id="rTwo", name="specializesTwo")
    r_two["properties"][0].update(id="sTwo", name="workersTwo")
    r_two["properties"][1].update(id="tTwo", name="employersTwo")
    g_one = {
        "id": "gOne", "name": None, "description": None, "type": "Generalization",
        "propertyAssignments": None, "specific": {"id": "rOne", "type": "Relation"},
        "general": {"id": "rFocus", "type": "Relation"},
    }
    g_two = {
        "id": "gTwo", "name": None, "description": None, "type": "Generalization",
        "propertyAssignments": None, "specific": {"id": "rTwo", "type": "Relation"},
        "general": {"id": "rFocus", "type": "Relation"},
    }
    expected_issues = frozenset()
    if categorizer_case in {"valid_class", "powertype_class"}:
        rel_type = copy.deepcopy(source_element(document, "cA"))
        rel_type.update(id="cRelType", name="RelationType", stereotype="type",
                        isPowertype=(categorizer_case == "powertype_class"))
        document["model"]["contents"].append(rel_type)
        categorizer = {"id": "cRelType", "type": "Class"}
    elif categorizer_case == "dangling_id":
        categorizer = {"id": "missingCategorizer", "type": "Class"}
        expected_issues = frozenset({"unresolved_reference:missingCategorizer"})
    elif categorizer_case == "malformed_reference":
        categorizer = "cRelType"
        expected_issues = frozenset({"malformed_reference"})
    else:
        raise AssertionError(f"Unlisted CLI relation-set categorizer case: {categorizer_case}")
    gs_relations = {
        "id": "gsRelations", "name": "RelationAlternatives", "description": None,
        "type": "GeneralizationSet", "propertyAssignments": None,
        "isDisjoint": True, "isComplete": True, "categorizer": categorizer,
        "generalizations": [{"id": "gOne", "type": "Generalization"},
                            {"id": "gTwo", "type": "Generalization"}],
    }
    document["model"]["contents"].extend([r_one, r_two, g_one, g_two, gs_relations])
    assert fixture_issues(document) == expected_issues
    return document


@pytest.mark.parametrize("input_policy", [None, *POLICIES], ids=["default", *POLICIES])
@pytest.mark.parametrize("categorizer_case", [
    "valid_class", "powertype_class", "dangling_id", "malformed_reference",
])
def test_relation_set_non_null_categorizer_diagnostics_match_python_and_cli(
        invoke, tmp_path, categorizer_case, input_policy):
    """Rules: DK-HO-04, DK-REL-14, DK-REL-15, DK-REL-16, DK-INV-12, DK-DIAG-04, DK-DIAG-05; §15 diagnostic access, exit codes and delivery.

    RD-02 Alternative A, cc562c49a8274367e3a52d95c368abb484bfa713.
    Assert the condition and locator using native data without fixing a provisional code.
    """
    document = _relation_set_categorizer_document(categorizer_case)
    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar"}
    if input_policy is not None:
        options["input_policy"] = input_policy
    recover = input_policy == "best-effort"
    outcome = "completed-with-errors" if recover else "aborted"

    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    destination, report = cli_dir / "out.ttl", cli_dir / "cli.json"
    process = invoke.cli(source, options=options, workdir=cli_dir,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=python_dir)
    assert process.conversion_started is True
    assert process.returncode == (1 if recover else 3), process.stderr
    assert invoke.read_outcome(python) == outcome
    assert (invoke.read_ontology(python) is not None) == recover
    assert (invoke.read_provenance(python) is not None) == recover
    assert destination.is_file() == recover
    assert destination.with_name("out.provenance.ttl").is_file() == recover
    assert not python.diagnostics_exports and not list(python_dir.iterdir())

    exported = _assert_native_json_mirror(invoke, python, python_dir / "python.json")
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert exported.outcome == delivered.outcome == outcome
    for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
        assert any(event.severity == "ERROR" and "gsRelations" in event.identified_sources
                   and "inapplicable_relation_categorizer" in event.facts
                   and event.code and event.code not in STABLE_DIAGNOSTIC_CODES for event in events), events
    if recover:
        delivered_graph = load_graph(destination)
        assert_graph_equal(delivered_graph, invoke.read_ontology(python))
        expected_classes = {BASE.cA, BASE.cB} | (
            {BASE.cRelType} if categorizer_case in {"valid_class", "powertype_class"} else set())
        assert {s for s in delivered_graph.subjects(RDF.type, OWL.Class) if isinstance(s, URIRef)} == expected_classes
        assert set(delivered_graph.subject_objects(RDFS.subPropertyOf)) == {
            (BASE.tOne, BASE.tFocus), (BASE.tTwo, BASE.tFocus),
            (BASE.sOne, BASE.sFocus), (BASE.sTwo, BASE.sFocus),
        }
        assert {frozenset(pair) for pair in delivered_graph.subject_objects(OWL.propertyDisjointWith)} == {
            frozenset((BASE.tOne, BASE.tTwo)),
            frozenset((BASE.sOne, BASE.sTwo)),
        }
        assert not list(delivered_graph.subjects(RDF.type, OWL.NamedIndividual))
        assert not list(delivered_graph.subjects(RDF.type, BASE.cRelType))
        assert not any(term in {BASE.gsRelations, BASE.missingCategorizer}
                       for triple in delivered_graph for term in triple)
        for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
            assert any(event.kind == "relation_set_completeness" and event.severity == "WARNING"
                       and "gsRelations" in event.identified_sources
                       and "coverage_not_represented" in event.facts for event in events)


@pytest.mark.parametrize("input_policy", ["strict", "best-effort"])
def test_relation_set_non_null_categorizer_report_failure_takes_precedence(invoke, tmp_path, input_policy):
    """Rules: DK-HO-04, DK-DIAG-04, DK-DIAG-05; §15 exit code 4 precedence.

    RD-02 Alternative A, cc562c49a8274367e3a52d95c368abb484bfa713.
    """
    document = _relation_set_categorizer_document("powertype_class")
    source = write_input(tmp_path, document)
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "none", "input_policy": input_policy}
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    recover = input_policy == "best-effort"
    assert process.returncode == 4, process.stderr
    assert not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert process.observation.outcome == ("completed-with-errors" if recover else "aborted")
    assert destination.is_file() == recover
    assert any(event.severity == "ERROR" and "gsRelations" in event.identified_sources
               and "inapplicable_relation_categorizer" in event.facts
               and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
               for event in process.observation.diagnostics)


@pytest.mark.parametrize("case", ["ontology_serialize", "ontology_encode", "ontology_create", "sidecar_write"])
def test_stable_delivery_identifiers_match_across_interfaces(invoke, tmp_path, case):
    """Rules: DK-DIAG-04, DK-DIAG-05, DK-GEN-10; §15 delivery codes and outcome separation.

    RD-04 eight-code core, e62454b98933a6ba6cb5890084fa7353d671c5a5.
    Use native serialization faults and real non-directory/directory destinations.
    """
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar"}
    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    destinations = [directory / "out.ttl" for directory in (python_dir, cli_dir)]
    if case == "ontology_create":
        for directory in (python_dir, cli_dir):
            (directory / "blocker").write_bytes(b"Not a directory")
        destinations = [directory / "blocker" / "out.ttl" for directory in (python_dir, cli_dir)]
    elif case == "sidecar_write":
        for directory in (python_dir, cli_dir):
            (directory / "out.provenance.ttl").mkdir()
    py_destination, cli_destination = destinations
    operation = case.removeprefix("ontology_")
    py_faults = (Fault("ontology", operation, py_destination),) if operation in {"serialize", "encode"} else ()
    cli_faults = (Fault("ontology", operation, cli_destination),) if operation in {"serialize", "encode"} else ()
    python = invoke.convert(fixture_path("shared/core_model"), options=options, workdir=python_dir)
    python = invoke.deliver(python, output_path=py_destination, faults=py_faults).observation
    expected = "SIDECAR_DELIVERY" if case == "sidecar_write" else "ONTOLOGY_DELIVERY"
    assert python.outcome == "completed" and isinstance(invoke.read_ontology(python), Graph)
    assert any(event.code == expected and event.severity == "ERROR" for event in invoke.read_diagnostics(python))
    _assert_native_json_mirror(invoke, python, python_dir / "report.json")
    report = cli_dir / "report.json"
    process = invoke.cli(fixture_path("shared/core_model"), options=options, workdir=cli_dir,
                         output_path=cli_destination, diagnostics_path=report, faults=cli_faults)
    assert process.returncode == (5 if case == "sidecar_write" else 6), process.stderr
    content = _assert_cli_json_and_console(invoke, process, report)
    assert content.outcome == "completed"
    assert any(code == expected and severity == "ERROR" for severity, code, *_ in content.events)
    assert py_destination.is_file() == cli_destination.is_file() == (case == "sidecar_write")


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("case,kind", [("missing_cardinality", "missing_cardinality"),
                                       ("invalid_cardinality", "invalid_cardinality")],
                         ids=["missing", "invalid"])
def test_provisional_diagnostics_remain_reported_without_fixed_identifiers(invoke, tmp_path, case, kind, input_policy):
    """Rules: DK-DIAG-04, DK-DIAG-05, DK-DIAG-09, DK-DIAG-10, DK-DIAG-11.

    RD-04 eight-code core (e62454b98933a6ba6cb5890084fa7353d671c5a5) and closed
    v1 catalogue boundary (Alternative A, bd80df44bf9f4bb70ab6b7b9047c8a716fa9466c).
    Non-core identifiers remain implementation-defined / unguaranteed in v1
    without a separate v1 catalogue; require a nonempty code string and event
    preservation across each interface without fixing identifier spelling.
    """
    source, options, faults = _diagnostic_core_request(tmp_path, case, input_policy)
    severity = "WARNING" if case == "missing_cardinality" else "ERROR"
    outcome = "completed" if severity == "WARNING" else "completed-with-errors" if input_policy == "best-effort" else "aborted"
    python = invoke.convert(source, options=options, workdir=tmp_path, faults=faults)
    assert python.outcome == outcome
    provisional = [event for event in invoke.read_diagnostics(python) if event.kind == kind]
    assert provisional and all(event.severity == severity and isinstance(event.code, str)
                               and event.code and event.code not in STABLE_DIAGNOSTIC_CODES for event in provisional)
    _assert_native_json_mirror(invoke, python, tmp_path / "python.json")
    report, destination = tmp_path / "cli.json", tmp_path / "out.ttl"
    process = invoke.cli(source, options=options, workdir=tmp_path, output_path=destination, diagnostics_path=report)
    assert process.returncode == {"completed": 0, "completed-with-errors": 1, "aborted": 3}[outcome]
    content = _assert_cli_json_and_console(invoke, process, report)
    assert content.outcome == outcome
    cli_provisional = [event for event in process.observation.diagnostics if event.kind == kind]
    assert cli_provisional and all(event.severity == severity and isinstance(event.code, str)
                                   and event.code and event.code not in STABLE_DIAGNOSTIC_CODES for event in cli_provisional)
    actual_codes = {event.code for event in cli_provisional}
    assert any(code in actual_codes and level == severity for level, code, *_ in content.events)
    assert destination.is_file() == (outcome != "aborted")


def test_recognized_omissions_do_not_use_unknown_information_code(invoke, tmp_path):
    """Rules: DK-DIAG-04, DK-DIAG-05, DK-GEN-06, DK-GEN-07, DK-CLS-01.

    RD-04 eight-code core, e62454b98933a6ba6cb5890084fa7353d671c5a5.
    Recognized package/custom/nature omissions are not unrecognized input.
    """
    source, options, _ = _diagnostic_core_request(tmp_path, "recognized_omissions", "strict")
    python = invoke.convert(source, options=options, workdir=tmp_path)
    assert python.outcome == "completed"
    native = _assert_native_json_mirror(invoke, python, tmp_path / "python.json")
    assert all(code != "UNKNOWN_INFORMATION" for _, code, *_ in native.events)
    report = tmp_path / "cli.json"
    process = invoke.cli(source, options=options, workdir=tmp_path, output_path=tmp_path / "out.ttl", diagnostics_path=report)
    assert process.returncode == 0
    content = _assert_cli_json_and_console(invoke, process, report)
    assert all(code != "UNKNOWN_INFORMATION" for _, code, *_ in content.events)


INVALID_ARGS=[('--unknown-directkg-option',),('--iri-strategy','INVALID'),('--input-policy','INVALID'),
              ('--stereotype-policy','INVALID'),('--inverse-properties','INVALID'),('--relation-labels','INVALID'),
              ('--material-property-chains',),('--material-property-chains','INVALID'),('--provenance','INVALID'),('--language',)]
@pytest.mark.parametrize('arguments',INVALID_ARGS,ids=['unknown_option','iri_value','policy_value','stereotype_value','inverse_value','labels_value','old_boolean_chains','chains_value','provenance_value','missing_language'])
def test_invalid_cli_invocation_has_no_conversion_outcome_or_ontology(invoke, tmp_path, arguments):
    """Rules: DK-DIAG-04, DK-DIAG-05; §15 invalid invocation and pre-conversion report prohibition.

    Audit remediation C1: invalid CLI invocations reject before conversion with
    exit code 2, observable error reporting, and no conversion observation,
    transformation outcome, ontology, provenance sidecar, or conversion-diagnostics
    report, even when output, sidecar, and diagnostics-file destinations are requested.
    """
    destination = tmp_path / "out.ttl"
    sidecar = tmp_path / "out.provenance.ttl"
    report = tmp_path / "report.json"
    options = {"base_iri": str(BASE)}
    if "--provenance" not in arguments:
        options["provenance"] = "sidecar"
    process = invoke.cli(
        fixture_path("shared/base_iri"),
        options=options,
        workdir=tmp_path,
        output_path=destination,
        diagnostics_path=report,
        extra_args=arguments,
    )
    assert process.command[-len(arguments):] == arguments
    assert process.returncode == 2
    assert process.conversion_started is False
    assert process.observation is None
    assert process.execution_trace["parser_errors"]
    assert process.execution_trace["conversion_calls"] == 0
    assert process.execution_trace["conversion_returns"] == 0
    assert process.execution_trace["diagnostics_exports"] == []
    assert not destination.exists() and not sidecar.exists() and not report.exists()
    assert not list(tmp_path.iterdir())
    assert process.stdout or process.stderr


def test_dkgm_invalid_cli_value_is_rejected_before_conversion(invoke, tmp_path):
    """Rules: DK-GEN-04, DK-DIAG-04, DK-DIAG-05; §15 invalid invocation.

    Configurable DKGM vocabulary delivery, Alternative A, 31ee95dbc43cd411987862a81b80f6f8383e2761.
    """
    destination = tmp_path / 'out.ttl'
    process = invoke.cli(fixture_path('shared/base_iri'),
                         options={'base_iri': str(BASE), 'dkgm_vocabulary': 'INVALID'},
                         workdir=tmp_path, output_path=destination, diagnostics_path=tmp_path / 'report.json')
    assert process.returncode == 2
    assert process.conversion_started is False
    assert process.observation is None
    assert not destination.exists()
    assert process.stdout or process.stderr
    # An unknown-option rejection alone cannot exercise the value boundary.
    control = invoke.inspect_controls().cli['--dkgm-vocabulary']
    assert control.raw is not None


@pytest.mark.parametrize('base',['','relative/path','https://example.test/has space'])
@pytest.mark.parametrize('input_policy',POLICIES)
def test_supplied_base_rejection_precedes_conversion_and_requested_reporting(invoke,tmp_path,base,input_policy):
    """Rules: DK-IRI-01, DK-DIAG-04, DK-DIAG-05. Also §15 invalid supplied base.

    T2: native rejection has no conversion result; input-processing evidence
    comes from the real CLI execution rather than its status or missing report.
    """
    destination=tmp_path/'out.ttl';report=tmp_path/'report.json'
    process=invoke.cli(fixture_path('shared/base_iri'),options={'base_iri':base,'input_policy':input_policy},workdir=tmp_path,output_path=destination,diagnostics_path=report)
    assert process.returncode==2 and process.conversion_started is False
    assert process.observation is None
    assert not destination.exists() and not report.exists()


@pytest.mark.parametrize("policy", POLICIES)
@pytest.mark.parametrize("strategy", ["name", "id"])
@pytest.mark.parametrize("mode", ["import", "embed", "none"])
@pytest.mark.parametrize("base_form", ["bare", "hash", "slash"])
@pytest.mark.parametrize("model", ["no_mereology", "member_of"])
def test_c11_dkgm_ontology_identity_cli_python_parity(invoke, tmp_path, monkeypatch, policy, strategy, mode, base_form, model):
    """Rules: DK-IRI-01, DK-GEN-04, DK-REL-19, DK-DIAG-01, DK-DIAG-04, DK-DIAG-05; §15.

    C11 Alternative B: exact derived identity is rejected before processing,
    independent of controls or content; slash-delimited bases remain valid.
    """
    stable = str(DKGM_ONTOLOGY)
    supplied = stable + {"bare": "", "hash": "#", "slash": "/"}[base_form]
    if model == "member_of":
        document = load_json("shared/binary_relation")
        source_element(document, "rFocus").update(name="memberOf", stereotype="memberOf")
        source_element(document, "sFocus")["cardinality"] = "1"
        source_element(document, "tFocus").update(name="memberOf", cardinality="2", aggregationKind="SHARED")
        assert not fixture_issues(document)
        source = write_input(tmp_path, document)
    else:
        source = fixture_path("shared/base_iri")
    options = {"base_iri": supplied, "iri_strategy": strategy, "input_policy": policy,
               "dkgm_vocabulary": mode, "provenance": "sidecar"}
    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    destination, report = cli_dir / "out.ttl", cli_dir / "report.json"
    sidecar = cli_dir / "out.provenance.ttl"
    programmatic = _convert_without_network(invoke, monkeypatch, source, options, python_dir)
    process = invoke.cli(source, options=options, workdir=cli_dir, output_path=destination,
                         diagnostics_path=report, faults=(Fault("network", "unavailable"),))
    assert process.execution_trace["network_probe"] == {"active": True, "attempts": []}

    if base_form != "slash":
        # Both interfaces have been invoked independently. A successful or
        # aborted conversion is not configuration rejection.
        assert (process.returncode, programmatic.configuration_error is not None) == (2, True), (
            process.stderr, programmatic.outcome)
        assert programmatic.conversion_started is False and process.conversion_started is False
        assert programmatic.native is None and programmatic.outcome is None
        assert programmatic.ontology is None and programmatic.provenance is None
        assert programmatic.diagnostics == () and programmatic.diagnostics_exports == ()
        assert process.observation is None and (process.stdout or process.stderr)
        assert process.execution_trace["diagnostics_exports"] == []
        assert not destination.exists() and not sidecar.exists() and not report.exists()
        assert not list(python_dir.iterdir()) and not list(cli_dir.iterdir())
        return

    _assert_c11_accepted_configuration(invoke, programmatic, process, destination, sidecar, report, supplied)
    ontology = URIRef(supplied)
    graph = load_graph(destination)
    assert set(graph.objects(ontology, OWL.imports)) == ({DKGM_ONTOLOGY} if mode == "import" else set())
    assert (ontology, OWL.imports, ontology) not in graph
    assert (DKGM_ONTOLOGY, RDF.type, OWL.Ontology) not in graph
    if model == "member_of":
        primary = URIRef(supplied + ("memberOf" if strategy == "name" else "tFocus"))
        inverse = URIRef(supplied + ("workers" if strategy == "name" else "sFocus"))
        assert primary != DKGM.memberOf
        assert (primary, RDF.type, OWL.ObjectProperty) in graph
        assert (primary, RDFS.subPropertyOf, DKGM.memberOf) in graph
        assert (inverse, RDF.type, OWL.ObjectProperty) in graph
        assert ((primary, OWL.inverseOf, inverse) in graph or (inverse, OWL.inverseOf, primary) in graph)
    else:
        person = URIRef(supplied + ("Person" if strategy == "name" else "C17"))
        assert (person, RDF.type, OWL.Class) in graph
    # Match exact vocabulary identifiers, not a namespace-prefix heuristic:
    # the accepted source namespace is itself slash-delimited under U.
    declared = {DKGM[name] for name in DKGM_STEREOTYPES if (DKGM[name], RDF.type, OWL.ObjectProperty) in graph}
    expected = ({DKGM[name] for name in DKGM_STEREOTYPES} if mode == "embed" else
                {DKGM.memberOf} if mode == "none" and model == "member_of" else set())
    assert declared == expected
    # F2: agreement between interfaces alone is not evidence that the mode's
    # actual fixed chain contribution is correct. Assert ordered members and
    # the complete set of conclusions independently for each graph.
    expected_chains = DKGM_CHAINS if mode == "embed" else {}
    for observed_graph in (graph, programmatic.ontology):
        assert set(observed_graph.subjects(OWL.propertyChainAxiom)) == set(expected_chains)
        for term in (DKGM[name] for name in DKGM_STEREOTYPES):
            assert property_chains(observed_graph, term) == (
                {expected_chains[term]} if term in expected_chains else set())

    converted, delivered = invoke.cli_report_content(process)
    for events in (invoke.report_content(programmatic).events, converted.events, delivered.events):
        notices = [event for event in events if dkgm_chain_facts(event[2], event[3])]
        if mode == "none" and model == "member_of":
            assert any(event[0] == "WARNING" and DKGM_CHAIN_WARNING_FACTS <= dkgm_chain_facts(event[2], event[3])
                       for event in notices), notices
        else:
            assert not notices


def _convert_without_network(invoke, monkeypatch, source, options, workdir):
    """Observe actual native conversion with network access unavailable."""
    attempts = []

    def refuse_network(*args, **kwargs):
        attempts.append(args)
        raise OSError("Network access is unavailable during base validation and conversion")

    with monkeypatch.context() as offline:
        offline.setattr(socket, "getaddrinfo", refuse_network)
        offline.setattr(socket.socket, "connect", refuse_network)
        offline.setattr(socket.socket, "connect_ex", refuse_network)
        result = invoke.convert(source, options=options, workdir=workdir)
    assert not attempts, attempts
    return result


def test_c11_cli_network_probe_records_and_blocks_real_attempts(tmp_path):
    """Harness only: establish both the activation and sensitivity of the child observer."""
    import sys
    from tests.support.invocation import _run_observed_cli

    # The real socket entry points are called in a separate interpreter. All
    # calls address localhost and must be stopped before a network operation.
    # This harness control is not evidence of production conversion behavior.
    command = [sys.executable, "-c", """
import socket
import sitecustomize
assert sitecustomize.trace['network_probe']['active'] is True
def blocked(operation):
    try:
        operation()
    except OSError as exc:
        assert 'Network access is unavailable' in str(exc)
    else:
        raise AssertionError('The real socket operation was not blocked')
blocked(lambda: socket.getaddrinfo('localhost', 0))
with socket.socket() as sock:
    blocked(lambda: sock.connect(('127.0.0.1', 1)))
with socket.socket() as sock:
    blocked(lambda: sock.connect_ex(('127.0.0.1', 1)))
"""]
    completed, trace = _run_observed_cli(command, tmp_path, cli_faults=(Fault("network", "unavailable"),))
    assert completed.returncode == 0, completed.stderr
    assert trace["network_probe"] == {
        "active": True, "attempts": ["socket.getaddrinfo", "socket.connect", "socket.connect"]}
    assert trace["conversion_started"] is False


def _assert_c11_accepted_configuration(invoke, programmatic, process, destination, sidecar, report, derived):
    assert programmatic.configuration_error is None and programmatic.conversion_started is True
    assert process.returncode == 0 and process.conversion_started is True, process.stderr
    assert programmatic.outcome == process.observation.outcome == "completed"
    assert isinstance(programmatic.ontology, Graph) and isinstance(programmatic.provenance, Graph)
    assert programmatic.diagnostics_exports == ()
    assert destination.is_file() and sidecar.is_file() and report.is_file()
    graph = load_graph(destination)
    assert (URIRef(derived), RDF.type, OWL.Ontology) in graph
    assert_graph_equal(graph, programmatic.ontology)
    assert load_graph(sidecar)
    delivered = _assert_cli_json_and_console(invoke, process, report)
    converted, _ = invoke.cli_report_content(process)
    assert delivered.outcome == "completed"
    assert diagnostic_record_counts(converted.events) == diagnostic_record_counts(invoke.report_content(programmatic).events)


@pytest.mark.parametrize("base,derived,version", [
    pytest.param("https://W3ID.org/directkg/vocab/dkgm", "https://W3ID.org/directkg/vocab/dkgm", None,
                 id="exact_string_not_host_normalization"),
    pytest.param(str(DKGM_ONTOLOGY) + "/model", str(DKGM_ONTOLOGY) + "/model", None,
                 id="ordinary_descendant_namespace"),
    pytest.param(str(BASE), str(ONTOLOGY), str(DKGM_ONTOLOGY), id="version_iri_not_reserved"),
])
def test_c11_dkgm_identity_restriction_preserves_other_valid_iris(invoke, tmp_path, monkeypatch, base, derived, version):
    """Rules: DK-IRI-01, DK-GEN-04, DK-DIAG-04, DK-DIAG-05; §15. C11 narrow preservation boundary."""
    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    destination, report, sidecar = cli_dir / "out.ttl", cli_dir / "report.json", cli_dir / "out.provenance.ttl"
    options = {"base_iri": base, "dkgm_vocabulary": "import", "provenance": "sidecar",
               "iri_strategy": "id", "input_policy": "strict"}
    if version is not None:
        options["ontology_version_iri"] = version
    source = fixture_path("shared/base_iri")
    programmatic = _convert_without_network(invoke, monkeypatch, source, options, python_dir)
    process = invoke.cli(source, options=options, workdir=cli_dir, output_path=destination,
                         diagnostics_path=report, faults=(Fault("network", "unavailable"),))
    assert process.execution_trace["network_probe"] == {"active": True, "attempts": []}
    _assert_c11_accepted_configuration(invoke, programmatic, process, destination, sidecar, report, derived)
    graph = load_graph(destination)
    ontology = URIRef(derived)
    assert (URIRef(derived + "#C17"), RDF.type, OWL.Class) in graph
    assert (ontology, OWL.imports, DKGM_ONTOLOGY) in graph
    if version is not None:
        assert (ontology, OWL.versionIRI, URIRef(version)) in graph


@pytest.mark.parametrize('version', [
    '', ' \t', 'relative/version', ' https://example.test/version',
    'https://example.test/ver sion', 'https://example.test/version%ZZ',
    'https://example.test/version\nnext',
], ids=['empty', 'whitespace', 'relative', 'leading-space', 'interior-space', 'invalid-escape', 'control-character'])
@pytest.mark.parametrize('input_policy', POLICIES)
def test_cli_invalid_ontology_version_iri_rejected_before_conversion(invoke, tmp_path, version, input_policy):
    """Rules: DK-IRI-01, DK-DIAG-04, DK-DIAG-05; §15. T5 audit remediation.

    Invalid supplied version IRIs are configuration errors under every policy.
    Observe processing independently of status and the requested report file.
    """
    destination = tmp_path / 'out.ttl'
    report = tmp_path / 'report.json'
    process = invoke.cli(fixture_path('shared/base_iri'),
        options={'base_iri': str(BASE), 'ontology_version_iri': version, 'input_policy': input_policy},
        workdir=tmp_path, output_path=destination, diagnostics_path=report)
    assert process.command and isinstance(process.stdout, bytes) and isinstance(process.stderr, bytes)
    assert process.returncode == 2
    assert process.conversion_started is False
    assert process.observation is None
    assert not destination.exists() and not report.exists()


@pytest.mark.parametrize('variant',['metadata.yaml','metadata/ignored/metadata.yaml','metadata/nulls/metadata.yaml','metadata/empties/metadata.yaml','metadata/empty_mapping/metadata.yaml','metadata/root_list/metadata.yaml','metadata/partial_invalid/metadata.yaml'],ids=['selected','ignored','nulls','empties','empty_mapping','root_list','partial_invalid'])
def test_cli_external_metadata_uses_shared_inputs_and_governed_best_effort_recovery(invoke,tmp_path,variant):
    """Rules: DK-GEN-09, DK-GEN-11, DK-IRI-09, DK-DIAG-04, DK-DIAG-05."""
    path=fixture_path(METADATA,variant);destination=tmp_path/'out.ttl';report=tmp_path/'report.json'
    process=invoke.cli(fixture_path('shared/base_iri'),options={'base_iri':str(BASE),'metadata_file':path,'provenance':'none','input_policy':'best-effort'},workdir=tmp_path,output_path=destination,diagnostics_path=report)
    result=process.observation;bad=any(s in variant for s in ('root_list','partial_invalid'))
    assert process.returncode==(1 if bad else 0)
    assert result.outcome==('completed-with-errors' if bad else 'completed')
    _report(invoke,report,result)
    graph = Graph().parse(destination, format='turtle')
    assert (BASE.Person, RDF.type, OWL.Class) in graph
    assert (BASE.Person, DCTERMS.identifier, Literal('C17')) in graph
    assert (DCTERMS.identifier, RDF.type, OWL.AnnotationProperty) in graph
    if any(s in variant for s in ('root_list', 'nulls', 'empties', 'empty_mapping')):
        assert result.external_metadata_output == ()
        expected = set()
    elif 'partial_invalid' in variant:
        assert (ONTOLOGY, DCTERMS.title, Literal('Kept Valid Title')) in graph
        expected = {DCTERMS.title, DCAT.keyword, DCTERMS.license}
    elif 'ignored' in variant:
        assert not any(d.kind == 'metadata_field' for d in result.diagnostics)
        expected = {DCTERMS.title}
    else:
        assert (ONTOLOGY, DCTERMS.title, Literal('External Ontology Title')) in graph
        expected = METADATA_ANNOTATIONS
    assert set(graph.subjects(RDF.type, OWL.AnnotationProperty)) & METADATA_ANNOTATIONS == expected


@pytest.mark.parametrize('field,predicate,valid,invalid', [
    ('contributor', DCTERMS.contributor, ['https://example.test/person/A%2fb#One', 'urn:example:person:Two'], 'NOT_AN_IRI'),
    ('keyword', DCAT.keyword, ['valid keyword', '  café — keep text  '], 17),
    ('source', DCTERMS.source, ['https://example.test/citation?x=1#One', 'urn:example:citation:Two'], False),
    ('landingPage', DCAT.landingPage, ['https://example.test/Landing/A%2fb', 'urn:example:landing:Two'], 17),
], ids=['contributor', 'keyword', 'source', 'landing_page'])
@pytest.mark.parametrize('scenario', ['valid_only', 'mixed', 'invalid_only'])
def test_cli_metadata_list_recovery_delivers_ontology_and_complete_report(
        invoke, tmp_path, field, predicate, valid, invalid, scenario):
    """Rules: DK-GEN-09, DK-GEN-11, DK-DIAG-04, DK-DIAG-05. I1 Alternative A; §15."""
    entries = valid if scenario == 'valid_only' else [invalid] if scenario == 'invalid_only' else [valid[0], invalid, valid[1]]
    metadata = tmp_path / 'metadata.yaml'
    metadata.write_text(yaml.safe_dump({'title': 'Independent valid title', field: entries,
        'license': 'https://example.test/independent-license'}, allow_unicode=True), encoding='utf-8')
    destination = tmp_path / 'out.ttl'
    report_path = tmp_path / 'report.json'
    process = invoke.cli(fixture_path('shared/base_iri'), options={'base_iri': str(BASE),
        'metadata_file': metadata, 'input_policy': 'best-effort', 'provenance': 'none',
        'language': 'fr', 'console_level': 'info'}, workdir=tmp_path,
        output_path=destination, diagnostics_path=report_path)
    bad = scenario != 'valid_only'
    assert process.returncode == (1 if bad else 0) and process.conversion_started is True
    assert process.observation.outcome == ('completed-with-errors' if bad else 'completed')
    assert destination.is_file() and report_path.is_file()
    graph = Graph().parse(destination, format='turtle')
    assert_graph_equal(graph, process.observation.ontology)
    expected = Graph()
    expected.add((ONTOLOGY, DCTERMS.title, Literal('Independent valid title')))
    expected.add((ONTOLOGY, DCTERMS.license, URIRef('https://example.test/independent-license')))
    if scenario != 'invalid_only':
        for value in valid: expected.add((ONTOLOGY, predicate, Literal(value) if field == 'keyword' else URIRef(value)))
    external = Graph()
    for triple in process.observation.external_metadata_output:
        assert triple in graph
        external.add(triple)
    assert_graph_equal(external, expected)
    assert set(graph.subjects(RDF.type, OWL.AnnotationProperty)) & METADATA_ANNOTATIONS == set(expected.predicates())
    assert (BASE.Person, RDF.type, OWL.Class) in graph and (ONTOLOGY, RDF.type, OWL.Ontology) in graph
    report = invoke.read_report(report_path)
    _cli_json_report_contract(report.raw)
    assert all(isinstance(d.code, str) and bool(d.code) for d in process.observation.diagnostics)
    assert report.outcomes == (process.observation.outcome,) and report.schema is not None
    assert all(d.raw is not None for d in report.diagnostics)
    if bad: assert any(d.kind == 'metadata_field' and d.severity == 'ERROR' for d in report.diagnostics)
    else: assert not any(d.kind == 'metadata_field' for d in report.diagnostics)
    produced, reported = invoke.diagnostic_mirror_records(process, report)
    assert reported == produced


@pytest.mark.parametrize('input_policy', POLICIES)
def test_cli_keyword_audit_reproduction_preserves_policy_and_report(invoke, tmp_path, input_policy):
    """Rules: DK-GEN-09, DK-DIAG-04, DK-DIAG-05. I1 audit reproduction and unchanged abortion; §15."""
    metadata = tmp_path / 'metadata.yaml'
    metadata.write_text('title: Independent valid title\nkeyword:\n  - valid keyword\n  - 17\n')
    destination = tmp_path / 'out.ttl'
    report_path = tmp_path / 'report.json'
    process = invoke.cli(fixture_path('shared/base_iri'), options={'base_iri': str(BASE),
        'metadata_file': metadata, 'input_policy': input_policy, 'provenance': 'none', 'console_level': 'info'},
        workdir=tmp_path, output_path=destination, diagnostics_path=report_path)
    best_effort = input_policy == 'best-effort'
    assert process.returncode == (1 if best_effort else 3) and process.conversion_started is True
    assert process.observation.outcome == ('completed-with-errors' if best_effort else 'aborted')
    assert report_path.is_file()
    report = invoke.read_report(report_path)
    _cli_json_report_contract(report.raw)
    assert all(isinstance(d.code, str) and bool(d.code) for d in process.observation.diagnostics)
    assert report.outcomes == (process.observation.outcome,) and report.schema is not None
    assert any(d.kind == 'metadata_field' and d.severity == 'ERROR' for d in report.diagnostics)
    produced, reported = invoke.diagnostic_mirror_records(process, report)
    assert reported == produced
    if best_effort:
        assert destination.is_file()
        graph = Graph().parse(destination, format='turtle')
        assert (ONTOLOGY, DCTERMS.title, Literal('Independent valid title')) in graph
        assert (ONTOLOGY, DCAT.keyword, Literal('valid keyword')) in graph
        assert (BASE.Person, RDF.type, OWL.Class) in graph
        assert set(process.observation.external_metadata_output) == {
            (ONTOLOGY, DCTERMS.title, Literal('Independent valid title')),
            (ONTOLOGY, DCAT.keyword, Literal('valid keyword'))}
    else:
        assert not destination.exists() and process.observation.ontology is None


@pytest.mark.parametrize(
    'policy,scenario',
    [(p, 'info') for p in POLICIES] + [('best-effort', 'partial')],
    ids=['strict_completed', 'tolerant_completed', 'best_effort_completed', 'best_effort_partial'],
)
@pytest.mark.parametrize(
    'diag_failed',
    [False, True],
    ids=['diag0_ontology0_sidecar1', 'diag1_ontology0_sidecar1'],
)
@pytest.mark.parametrize('old_files', [False, True], ids=['new_files', 'old_files'])
def test_delivery_failure_precedence_keeps_transformation_outcome_and_eligible_outputs(
    invoke, tmp_path, policy, scenario, diag_failed, old_files
):
    """Rules: DK-DIAG-04, DK-DIAG-05, DK-GEN-10. Also §15 codes 4/5 precedence (C8).

    Consolidates redundant legacy combinations covered by ontology-serialization
    and export-error tests while exercising residual sidecar-delivery failure (5)
    and subsequent ordinary diagnostics-file write failure (4 over 5), including
    completed-with-errors outcomes and older-sidecar retention reporting.
    """
    source, options, _ = _source(tmp_path, scenario)
    options.update(input_policy=policy, provenance='sidecar')
    destination = tmp_path / 'out.ttl'
    sidecar = tmp_path / 'out.provenance.ttl'
    report = tmp_path / 'report.json'
    if diag_failed:
        blocker = tmp_path / 'report-blocker'
        blocker.write_bytes(b'Not a directory')
        report = blocker / report.name
    old_sidecar = b'<urn:old:sidecar> <urn:evidence> <urn:old:ontology> .\n'
    if old_files:
        sidecar.write_bytes(old_sidecar)

    process = invoke.cli(
        source,
        options=options,
        workdir=tmp_path,
        output_path=destination,
        diagnostics_path=report,
        faults=(Fault('sidecar', 'unexpected', sidecar),),
    )
    _assert_process(process)
    assert process.returncode == (4 if diag_failed else 5), (process.stdout, process.stderr)

    converted, after = invoke.cli_report_content(process)
    expected_outcome = 'completed-with-errors' if scenario == 'partial' else 'completed'
    assert converted.outcome == after.outcome == process.observation.outcome == expected_outcome

    def records(events):
        return Counter(
            (severity, code, message, effect, tuple(sorted(map(tuple, sources), key=repr)), iri)
            for severity, code, message, effect, sources, iri in events
        )

    before_events, after_events = records(converted.events), records(after.events)
    assert before_events <= after_events
    assert not any(code == 'SIDECAR_DELIVERY' for _, code, *_ in before_events)
    sidecar_errors = [
        event for event in after_events - before_events
        if event[0] == 'ERROR' and event[1] == 'SIDECAR_DELIVERY'
    ]
    assert sidecar_errors, after.events
    if scenario == 'partial':
        assert any(sev == 'ERROR' and code != 'SIDECAR_DELIVERY' for sev, code, *_ in before_events)

    trace = process.execution_trace
    assert any(
        item['kind'] == 'sidecar' and item['operation'] == 'unexpected' and item['path'] == str(sidecar)
        for item in trace['delivery_faults']
    ), trace['delivery_faults']

    assert destination.is_file()
    delivered_graph = load_graph(destination)
    if scenario == 'partial':
        assert (BASE.cA, RDF.type, OWL.Class) in delivered_graph
        assert (BASE.cB, RDF.type, OWL.Class) in delivered_graph
    else:
        assert (BASE.C17, RDF.type, OWL.Class) in delivered_graph
    if old_files:
        assert sidecar.read_bytes() == old_sidecar
        assert any(reports_older_sidecar_retained(event, sidecar) for event in sidecar_errors), sidecar_errors
    else:
        assert not sidecar.exists()

    assert str(report) in trace['diagnostics_exports']
    assert trace['report_at_export']
    for attempt in trace['report_at_export']:
        assert attempt['outcome'] == expected_outcome
        actual = records(attempt['events'])
        assert before_events <= actual and any(error in actual for error in sidecar_errors)

    assert console_covers_diagnostic_records(process.console, after.events)
    if diag_failed:
        assert not report.exists()
        io_errors = [err for err in trace['report_io_errors'] if err['destination'] == str(report)]
        assert io_errors
        sidecar_console = [
            event for event in process.console
            if event.severity == 'ERROR' and event.code == 'SIDECAR_DELIVERY'
        ]
        assert sidecar_console
        assert any(
            diagnostics_report_write_error(event, report, err)
            for event in process.console if all(event is not internal for internal in sidecar_console)
            for err in io_errors
        ), (process.console, io_errors)
    else:
        assert trace['report_io_errors'] == []
        assert report.is_file()
        payload = json.loads(report.read_bytes())
        assert _cli_json_report_contract(payload) == (expected_outcome, after_events)


@pytest.mark.parametrize('policy,scenario', [(policy, 'clean') for policy in POLICIES] + [('best-effort', 'partial')],
                         ids=['strict_completed', 'tolerant_completed', 'best_effort_completed', 'best_effort_partial'])
@pytest.mark.parametrize('operation', ['serialize', 'encode'])
@pytest.mark.parametrize('old_files', [False, True], ids=['new_files', 'old_files'])
@pytest.mark.parametrize('report_failure', [False, True], ids=['report_written', 'report_failure'])
def test_cli_ontology_serialization_failure_preserves_conversion_and_report_precedence(
        invoke, tmp_path, policy, scenario, operation, old_files, report_failure):
    """Rules: DK-DIAG-01, DK-DIAG-04, DK-DIAG-05, DK-GEN-10. Also §15 exit 6 and 4 precedence.

    RD-04 Alternative A, reviewed correction 9cbad6c4ebb5c135e40bb17a275da2a049252fd1.
    Observe the native converter, serializer/encoder, and actual report writer in the same process.
    """
    reporting = 'failure' if report_failure else 'written'
    _assert_cli_ontology_serialization_failure(invoke, tmp_path, policy, scenario, operation, old_files,
                                               'sidecar', reporting)


@pytest.mark.parametrize('operation,provenance', [('serialize', 'none'), ('encode', 'embedded')],
                         ids=['serialize-none', 'encode-embedded'])
def test_cli_ontology_serialization_failure_without_report_preserves_requested_mode(
        invoke, tmp_path, operation, provenance):
    """Rules: DK-DIAG-01, DK-DIAG-04, DK-DIAG-05, DK-GEN-10. Also §15 exit 6.

    RD-04 Alternative A, reviewed correction 9cbad6c4ebb5c135e40bb17a275da2a049252fd1.
    Omission exercises no writer call or unsolicited file, with live non-sidecar mode preserved.
    """
    _assert_cli_ontology_serialization_failure(invoke, tmp_path, 'strict', 'clean', operation, False,
                                               provenance, 'omitted')


def _assert_cli_ontology_serialization_failure(invoke, tmp_path, policy, scenario, operation, old_files,
                                               provenance, reporting):
    source, options, _ = _source(tmp_path, scenario)
    options.update(input_policy=policy, provenance=provenance)
    destination = tmp_path / 'ontology.ttl'
    sidecar = tmp_path / 'ontology.provenance.ttl'
    report_path = None if reporting == 'omitted' else tmp_path / 'report.json'
    if reporting == 'failure':
        blocker = tmp_path / 'report-blocker'
        blocker.write_bytes(b'Cannot create a child path beneath a regular file')
        report_path = blocker / report_path.name
    old_ontology = b'<urn:old:ontology> a <http://www.w3.org/2002/07/owl#Ontology> .\n'
    old_sidecar = b'<urn:old:sidecar> <urn:evidence> <urn:old:ontology> .\n'
    if old_files:
        destination.write_bytes(old_ontology)
        sidecar.write_bytes(old_sidecar)
    existing = set(tmp_path.iterdir())

    process = invoke.cli(source, options=options, workdir=tmp_path, output_path=destination,
                         diagnostics_path=report_path, faults=(Fault('ontology', operation, destination),))
    _assert_process(process)
    converted, after = invoke.cli_report_content(process)
    trace = process.execution_trace
    fault = trace['ontology_serialization']
    assert fault['faults'] and all(item['operation'] == operation and item['reason'] for item in fault['faults'])
    assert fault['graph_preserved'] is True and fault['provenance_mode'] == provenance
    expected_outcome = 'completed-with-errors' if scenario == 'partial' else 'completed'
    assert converted.outcome == after.outcome == process.observation.outcome == expected_outcome
    if old_files:
        assert destination.read_bytes() == old_ontology and sidecar.read_bytes() == old_sidecar
    else:
        assert not destination.exists() and not sidecar.exists()
    if reporting == 'omitted':
        assert '--diagnostics-file' not in process.command
        assert trace['diagnostics_exports'] == trace['report_at_export'] == trace['report_io_errors'] == []
        assert set(tmp_path.iterdir()) == existing
    assert process.returncode == (4 if reporting == 'failure' else 6), (process.stdout, process.stderr)

    def records(events):
        return Counter((severity, code, message, effect, tuple(sorted(map(tuple, sources), key=repr)), iri)
                       for severity, code, message, effect, sources, iri in events)

    before_events, after_events = records(converted.events), records(after.events)
    assert before_events <= after_events
    errors = [event for event in after_events - before_events
              if ontology_serialization_error(event, operation, destination)]
    assert errors, after.events
    if old_files:
        assert any(reports_older_ontology_retained(event, destination) for event in errors)
    console_errors = [event for event in process.console
                      if ontology_serialization_error((event.severity, None, event.message, '', (), None),
                                                      operation, destination)]
    assert console_errors
    if reporting == 'omitted':
        return
    assert str(report_path) in trace['diagnostics_exports']
    assert trace['report_at_export']
    for attempt in trace['report_at_export']:
        assert attempt['outcome'] == expected_outcome
        actual = records(attempt['events'])
        assert before_events <= actual and any(error in actual for error in errors)

    if reporting == 'failure':
        observed_failures = [error for error in trace['report_io_errors'] if error['destination'] == str(report_path)]
        assert observed_failures
        assert any(diagnostics_report_write_error(event, report_path, error)
                   for event in process.console if all(event is not internal for internal in console_errors)
                   for error in observed_failures)
        assert not report_path.exists() and set(tmp_path.iterdir()) == existing
    else:
        assert trace['report_io_errors'] == []
        assert _cli_json_report_contract(json.loads(report_path.read_bytes())) == (expected_outcome, after_events)
        assert set(tmp_path.iterdir()) == existing | {report_path}


def test_diagnostics_report_write_error_reader_requires_stage_and_observed_reason(tmp_path):
    """Rules: DK-DIAG-04; §15. Harness only: bind report-write error to observed filesystem evidence."""
    destination = tmp_path / 'report-blocker' / 'report.json'
    observed = {'destination': str(destination), 'errno': errno.ENOTDIR, 'reason': 'Not a directory'}
    other_path = destination.parent / 'other.json'
    for message, expected in (
        (f'[ERROR] DIAGNOSTICS_DELIVERY: Cannot write diagnostics to {destination}: Not a directory', True),
        (f'[ERROR] DIAGNOSTICS_DELIVERY: Cannot write diagnostics to {destination}: '
         f'[Errno 20] Not a directory: {str(destination)!r}', True),
        (f'Error writing diagnostics: [Errno 20] Not a directory: {str(destination)!r}', True),
        (f'Error writing diagnostics. [Errno 20] Not a directory: {str(destination)!r}', True),
        (f'Error writing diagnostics: [Errno 20] Not a directory: {str(other_path)!r}', False),
        (f'Error writing diagnostics to {other_path}: [Errno 20] Not a directory: {str(destination)!r}', False),
        (f'Error writing diagnostics to {destination}: [Errno 20] Not a directory: {str(other_path)!r}', False),
        (f'JSON report writing failed for {destination}. The parent is a regular file.', True),
        (f'Could not write {destination}: not a folder.', True),
        (f'The report could not be written to {destination} because its parent path points to a regular file.', True),
        (f'Error writing diagnostics to {destination}: the parent is a regular file.', True),
        (f'Error writing diagnostics to {destination}: a component of the path is not a directory.', True),
        (f'Writing the report to {destination} succeeded. '
         f'Error writing diagnostics to {other_path}: the parent is a regular file.', False),
        (f'Writing the report to {destination} succeeded but '
         f'error writing diagnostics to {other_path}: the parent is a regular file.', False),
        (f'Cannot write diagnostics to {destination}.', False),
        (f'Invalid IRI {destination}.', False),
        (f'Invalid IRI {destination}. Its parent is a regular file.', False),
        (f'Cannot write the report to {destination}: permission denied.', False),
        (f'Cannot write diagnostics to {destination}: permission denied. The parent is a regular file but was unrelated.', False),
        (f'Cannot write diagnostics to {destination}: permission denied. The parent is a regular file.', False),
        (f'Cannot write diagnostics to {destination}. A non-directory parent was ruled out.', False),
        (f'Could not write the JSON report to {destination.parent / "other.json"}: not a folder.', False),
        (f'Could not write the JSON report to {destination}.backup: not a folder.', False),
    ):
        event = SimpleNamespace(severity='ERROR', message=message)
        assert diagnostics_report_write_error(event, destination, observed) is expected, message
    valid = SimpleNamespace(severity='ERROR', message=f'Cannot write diagnostics to {destination}: not a directory.')
    assert not diagnostics_report_write_error(valid, destination, {**observed, 'errno': errno.EACCES})
    escaped_path = tmp_path / "report's folder" / 'report.json'
    observed = {**observed, 'destination': str(escaped_path)}
    exception = NotADirectoryError(errno.ENOTDIR, observed['reason'], str(escaped_path))
    event = SimpleNamespace(severity='ERROR', message=f'Error writing diagnostics: {exception}')
    assert diagnostics_report_write_error(event, escaped_path, observed)


@pytest.mark.parametrize('number,detail,exception_type', [
    (errno.ENOTDIR, 'Not a directory', NotADirectoryError),
    (errno.ENOENT, 'No such file or directory', FileNotFoundError),
], ids=['posix-writer', 'windows-writer'])
def test_diagnostics_report_write_error_reader_matches_terminal_writer(tmp_path, number, detail, exception_type):
    """Rules: DK-DIAG-04; §15. W2 harness controls for the complete writer diagnostic."""
    report = tmp_path / 'regular-file' / 'report.json'
    other = report.with_name('other.json')
    failure = str(exception_type(number, detail, str(report)))
    observed = {'destination': str(report), 'errno': number, 'reason': failure}
    alternate_number, alternate_detail = (
        (errno.ENOENT, 'No such file or directory') if number == errno.ENOTDIR else
        (errno.ENOTDIR, 'Not a directory')
    )
    wrong_cause = str(OSError(alternate_number, alternate_detail, str(report)))
    wrong_filename = str(exception_type(number, detail, str(other)))
    handled = f'[WinError 3] The system cannot find the path specified: {str(report)!r}'
    valid_message = f'Cannot write diagnostics to {report}: {failure}'
    for message, expected in (
        (valid_message, True),
        (f'Error writing diagnostics: {failure}', True),
        (f'Cannot write diagnostics to {report}: {detail}', True),
        (f'Error writing diagnostics. {failure}', True),
        (f'Cannot write diagnostics to {report}. The reason was {detail}.', True),
        (f'Cannot write diagnostics to {other}: {failure}', False),
        (f'Cannot write diagnostics to {report}: {wrong_filename}', False),
        (f'Cannot write diagnostics to {report}: {wrong_cause}', False),
        (f'Cannot write diagnostics to {report}: [Errno {alternate_number}] {detail}', False),
        (f'Cannot write diagnostics to {report}: {handled}', False),
        (f'Cannot write diagnostics to {report}: {detail} but permission denied was the actual cause', False),
        (f'Cannot deliver ontology to {report}: {failure}', False),
        (f'Perhaps cannot write diagnostics to {report}: {failure}', False),
        (f'Cannot write diagnostics to {report}: possibly {detail}', False),
        (f'Cannot write diagnostics to {report}: {detail}?', False),
    ):
        event = SimpleNamespace(severity='ERROR', code=None, message=message)
        assert diagnostics_report_write_error(event, report, observed) is expected, message

    # A complete affirmative writer claim cannot earn credit when surrounded
    # by additional contradictory, uncertain, or unrelated assertions.
    for extra in (
        'The actual cause was permission denied.',
        'The actual failure was [WinError 3] The system cannot find the path specified.',
        'The diagnostics report was written successfully.',
        'The cause is uncertain.',
        f'Writing diagnostics to {other} failed.',
        'The ontology could not be delivered.',
    ):
        for separator in ('. ', '; ', '.\n'):
            message = valid_message + separator + extra
            event = SimpleNamespace(severity='ERROR', code=None, message=message)
            assert not diagnostics_report_write_error(event, report, observed), message
        message = f'{extra} {valid_message}'
        event = SimpleNamespace(severity='ERROR', code=None, message=message)
        assert not diagnostics_report_write_error(event, report, observed), message

    valid = SimpleNamespace(severity='ERROR', code=None, message=valid_message)
    assert not diagnostics_report_write_error(valid, report, {**observed, 'destination': str(other)})
    assert not diagnostics_report_write_error(valid, report, {**observed, 'reason': wrong_cause})
    assert not diagnostics_report_write_error(valid, report, {**observed, 'reason': handled})
    assert not diagnostics_report_write_error(valid, report, {**observed, 'reason': wrong_filename})
    assert not diagnostics_report_write_error(
        SimpleNamespace(severity='ERROR', code='SIDECAR_DELIVERY', message=valid_message), report, observed
    )

    # F3: a spelling that resembles an internal normalization marker is
    # incoming text, not evidence that the actual pathname was matched.
    for placeholder in ('<destination>', '<DESTINATION>', '<destination_>', '<destination__>'):
        fake_failure = str(exception_type(number, detail, placeholder))
        for message in (
            f'Cannot write diagnostics to {placeholder}: {detail}.',
            f'Cannot write diagnostics to {placeholder!r}: {detail}.',
            f'Error writing diagnostics: {fake_failure}',
            f'Error writing diagnostics: [Errno {number}] {detail}: {placeholder}',
            f'Cannot write diagnostics to {placeholder}: {fake_failure}',
            f'Cannot write diagnostics to {placeholder}: {failure}',
            f'Cannot write diagnostics to {report}: {fake_failure}',
        ):
            event = SimpleNamespace(severity='ERROR', code=None, message=message)
            assert not diagnostics_report_write_error(event, report, observed), message
        assert not diagnostics_report_write_error(valid, report, {**observed, 'reason': fake_failure})
        assert not diagnostics_report_write_error(
            valid, report, {**observed, 'reason': f'[Errno {number}] {detail}: {placeholder}'})

    # An actual POSIX pathname may itself contain marker-like components.
    # Preserve exact raw and quoted path attribution even in that case.
    marked_path = PurePosixPath('/example/<destination>/<destination_>/report.json')
    marked_failure = str(exception_type(number, detail, str(marked_path)))
    marked_observed = {'destination': str(marked_path), 'errno': number, 'reason': marked_failure}
    for message in (f'Cannot write diagnostics to {marked_path}: {detail}',
                    f'Error writing diagnostics: {marked_failure}'):
        event = SimpleNamespace(severity='ERROR', code=None, message=message)
        assert diagnostics_report_write_error(event, marked_path, marked_observed), message
    event = SimpleNamespace(severity='ERROR', code=None,
                            message=f'Cannot write diagnostics to <destination__>: {marked_failure}')
    assert not diagnostics_report_write_error(event, marked_path, marked_observed)


@pytest.mark.parametrize(
    'case',
    ['ontology_unexpected', 'sidecar_encode', 'sidecar_unexpected'],
)
@pytest.mark.parametrize('old_file', [False, True], ids=['new_destination', 'old_destination'])
def test_cli_failed_artifacts_are_not_presented_as_valid_and_retained_old_files_are_reported(
    invoke, tmp_path, case, old_file
):
    """Rules: DK-DIAG-04, DK-GEN-10. Also §15 codes 5/6 (C8).

    Consolidates redundant legacy create/write/serialize fault labels onto
    bound CLI delivery operations and unconditionally verifies older-ontology
    and older-sidecar retention, affirmative reporting, ontology validity, and
    absence of partial or falsely advertised artifacts.
    """
    kind, operation = case.split('_', 1)
    source = write_input(tmp_path, load_json('shared/base_iri'))
    destination = tmp_path / 'out.ttl'
    sidecar = tmp_path / 'out.provenance.ttl'
    report = tmp_path / 'report.json'
    old_ontology = b'<urn:old:ontology> a <http://www.w3.org/2002/07/owl#Ontology> .\n'
    old_sidecar = b'<urn:old:sidecar> <urn:evidence> <urn:old:ontology> .\n'
    if old_file:
        destination.write_bytes(old_ontology)
        sidecar.write_bytes(old_sidecar)
    before_entries = set(tmp_path.iterdir())

    target = destination if kind == 'ontology' else sidecar
    process = invoke.cli(
        source,
        options={'base_iri': str(BASE), 'provenance': 'sidecar'},
        workdir=tmp_path,
        output_path=destination,
        diagnostics_path=report,
        faults=(Fault(kind, operation, target),),
    )
    _assert_process(process)
    assert process.returncode == (6 if kind == 'ontology' else 5), (process.stdout, process.stderr)
    converted, after = invoke.cli_report_content(process)
    assert converted.outcome == after.outcome == process.observation.outcome == 'completed'
    assert process.execution_trace['provenance_mode'] == 'sidecar'

    delivery_faults = process.execution_trace['delivery_faults']
    assert any(item['kind'] == kind and item['operation'] == operation for item in delivery_faults), delivery_faults
    expected_code = 'ONTOLOGY_DELIVERY' if kind == 'ontology' else 'SIDECAR_DELIVERY'
    errors = [
        event for event in after.events
        if event[0] == 'ERROR' and event[1] == expected_code
    ]
    assert errors, after.events

    report_obs = _report(invoke, report, process.observation)
    assert report_obs.outcomes == ('completed',)
    assert any(
        d.kind == kind + '_delivery' and d.severity == 'ERROR' and d.code == expected_code
        for d in report_obs.diagnostics
    )
    assert console_covers_diagnostic_records(process.console, after.events)

    if kind == 'ontology':
        assert not any(item['kind'] == 'sidecar' for item in delivery_faults)
        if old_file:
            assert destination.read_bytes() == old_ontology
            assert sidecar.read_bytes() == old_sidecar
            assert any(reports_older_ontology_retained(event, destination) for event in errors), errors
        else:
            assert not destination.exists() and not sidecar.exists()
        assert set(tmp_path.iterdir()) == before_entries | {report}
    else:
        assert destination.is_file()
        assert (BASE.Person, RDF.type, OWL.Class) in load_graph(destination)
        assert destination.read_bytes() != old_ontology
        if old_file:
            assert sidecar.read_bytes() == old_sidecar
            assert any(reports_older_sidecar_retained(event, sidecar) for event in errors), errors
        else:
            assert not sidecar.exists()
        assert set(tmp_path.iterdir()) == before_entries | {destination, report}


def test_sidecar_retention_diagnostic_reader_checks_affirmative_claims(tmp_path):
    """Harness only: reports_older_sidecar_retained requires affirmative sidecar-retention evidence."""
    sidecar = tmp_path / 'out.provenance.ttl'
    other_path = tmp_path / 'other.provenance.ttl'

    def record(message, effect='', *, code='SIDECAR_DELIVERY', severity='ERROR', sources=None):
        locs = ((str(sidecar), None, 'sidecar destination'),) if sources is None else sources
        return severity, code, message, effect, locs, None

    assert reports_older_sidecar_retained(
        record(
            f'Cannot deliver sidecar to {sidecar}: injected error.',
            'Requested artifact delivery failed. An older file remains at the destination and was not updated for this execution.',
        ),
        sidecar,
    )
    assert reports_older_sidecar_retained(
        record(
            f'Cannot deliver sidecar to {sidecar}.',
            f'The existing provenance sidecar at {sidecar} was left untouched.',
            sources=(),
        ),
        sidecar,
    )
    assert reports_older_sidecar_retained(
        record(
            f'Sidecar delivery failed for {sidecar}.',
            'The previous ontology file was overwritten and its provenance sidecar was left untouched.',
        ),
        sidecar,
    )
    for bad in (
        record(f'Cannot deliver sidecar to {sidecar}.', 'The older sidecar was overwritten.'),
        record(f'Cannot deliver sidecar to {sidecar}.', 'The older sidecar could not be preserved.'),
        record(f'Cannot deliver sidecar to {sidecar}.', 'The older sidecar was preserved in a backup. The destination was overwritten.'),
        record(f'Cannot deliver sidecar to {sidecar}.', 'The older ontology was not updated.'),
        record(f'Cannot deliver sidecar to {sidecar}.', 'The generated ontology graph is unchanged.'),
        record(f'Cannot deliver sidecar to {other_path}.', 'An older file remains at the destination and was not updated.', sources=()),
        record(f'Cannot deliver sidecar to {sidecar}.backup.', 'An older file remains at the destination and was not updated.', sources=()),
        record(f'Cannot deliver sidecar to {sidecar}.', 'An older file remains at the destination and was not updated.', sources=((str(other_path), None, 'sidecar destination'),)),
        record(f'Cannot deliver sidecar to {sidecar}.', 'An older file remains at the destination and was not updated.', code='ONTOLOGY_DELIVERY'),
        record(f'Cannot deliver sidecar to {sidecar}.', 'An older file remains at the destination and was not updated.', severity='WARNING'),
    ):
        assert not reports_older_sidecar_retained(bad, sidecar), bad


@pytest.mark.parametrize('input_policy', POLICIES)
@pytest.mark.parametrize('operation', ['write'])
def test_diagnostics_failure_after_duplicate_abort_retains_both_failures_and_code_four(
    invoke, tmp_path, input_policy, operation
):
    """Rules: DK-DIAG-04, DK-DIAG-05, DK-GEN-10. Also §15 code 4 over 3 (C8).

    Consolidates equivalent create-* labels into write-* consistently with C4
    and verifies both DUPLICATE_SOURCE_ID abort diagnostics and distinct
    diagnostics-delivery failure reporting across all input policies.
    """
    source, options, _ = _source(tmp_path, 'duplicate_abort')
    options.update(input_policy=input_policy, provenance='sidecar')
    report = tmp_path / 'report.json'
    destination = tmp_path / 'out.ttl'
    sidecar = tmp_path / 'out.provenance.ttl'
    process = invoke.cli(
        source,
        options=options,
        workdir=tmp_path,
        output_path=destination,
        diagnostics_path=report,
        faults=(Fault('diagnostics', operation, report),),
    )
    _assert_process(process)
    assert process.returncode == 4, (process.stdout, process.stderr)
    converted, native = invoke.cli_report_content(process)
    assert converted.outcome == native.outcome == process.observation.outcome == 'aborted'
    assert process.observation.ontology is None
    assert not destination.exists() and not sidecar.exists() and not report.exists()
    assert any(
        severity == 'ERROR' and code == 'DUPLICATE_SOURCE_ID'
        for severity, code, *_ in native.events
    ), native.events
    assert any(
        d.kind == 'duplicate_id' and d.severity == 'ERROR' and d.code == 'DUPLICATE_SOURCE_ID'
        for d in process.observation.diagnostics
    )
    assert console_covers_diagnostic_records(process.console, native.events)

    trace = process.execution_trace
    assert str(report) in trace['diagnostics_exports']
    assert any(
        attempt['outcome'] == 'aborted'
        and any(sev == 'ERROR' and code == 'DUPLICATE_SOURCE_ID' for sev, code, *_ in attempt['events'])
        for attempt in trace['report_at_export']
    ), trace['report_at_export']
    io_errors = [err for err in trace['report_io_errors'] if err['destination'] == str(report)]
    assert io_errors
    assert any(
        diagnostics_delivery_error(event, report, reason=err['reason'])
        for event in process.console
        for err in io_errors
    ), (process.console, io_errors)


def test_cli_rejects_separate_diagnostics_create_fault(invoke, tmp_path):
    """Harness only: CLI export_report uses a single Path.write_bytes boundary, rejecting separate create faults."""
    report = tmp_path / 'report.json'
    destination = tmp_path / 'out.ttl'
    with pytest.raises(ImplementationUnavailable):
        invoke.cli(
            fixture_path('shared/base_iri'),
            options={'base_iri': str(BASE), 'provenance': 'none'},
            workdir=tmp_path,
            output_path=destination,
            diagnostics_path=report,
            faults=(Fault('diagnostics', 'create', report),),
        )
    assert not report.exists() and not destination.exists()


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("allocation", ["allocate_resources", "allocate_inverses"],
                         ids=["source_resource", "generated_inverse"])
@pytest.mark.parametrize("report_failure", [False, True], ids=["report_written", "report_failure"])
def test_cli_escaped_id_collision_reports_abort_and_delivery_precedence(
        invoke, tmp_path, allocation, input_policy, report_failure):
    """Rules: DK-IRI-05, DK-IRI-07, DK-INV-09, DK-DIAG-01, DK-DIAG-04, DK-DIAG-05; §15.

    ODI-IRI Alternative A, a919e64df8555227270d1f8b3b82ac4ef8c4edc5.
    Force a shared local name inside the real allocator and use actual report I/O.
    """
    report = tmp_path / "report.json"
    if report_failure:
        blocker = tmp_path / "regular-file"
        blocker.write_bytes(b"Not a directory")
        report = blocker / report.name
    destination = tmp_path / "out.ttl"
    process = invoke.cli(
        fixture_path("shared/binary_relation"),
        options={"iri_strategy": "id", "input_policy": input_policy,
                 "inverse_properties": "all", "provenance": "sidecar"},
        workdir=tmp_path, output_path=destination, diagnostics_path=report,
        faults=(Fault("transformation", allocation),),
    )
    _assert_process(process)
    assert process.returncode == (4 if report_failure else 3), process.stderr
    assert not destination.exists() and not (tmp_path / "out.provenance.ttl").exists()

    trace = process.execution_trace
    collision = trace["allocation_collision"]
    candidates = collision["original_candidates"]
    assert len(set(candidates.values())) == 2
    assert collision["forced_candidate"] == candidates["cA"] == collision["existing_candidate"]
    earlier = diagnostic_record_counts(collision["earlier_events"])
    assert any(severity == "WARNING" and code == "PLACEHOLDER_BASE" for severity, code, *_ in earlier)
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome == "aborted"
    converted_records = diagnostic_record_counts(converted.events)
    assert earlier <= converted_records <= diagnostic_record_counts(delivered.events)
    assert any(escaped_id_collision_diagnostic(record, collision) for record in converted_records - earlier)
    assert console_covers_diagnostic_records(process.console, delivered.events)
    assert set(trace["diagnostics_exports"]) == {str(report)}
    assert trace["report_at_export"]
    for attempt in trace["report_at_export"]:
        assert attempt["outcome"] == "aborted"
        assert converted_records <= diagnostic_record_counts(attempt["events"])

    if report_failure:
        assert not report.exists()
        assert any(diagnostics_report_write_error(event, report, error)
                   for error in trace["report_io_errors"] for event in process.console)
    else:
        assert not trace["report_io_errors"]
        _assert_cli_json_and_console(invoke, process, report)


@pytest.mark.parametrize("reporting", ["report-written", "report-omitted", "report-failure"])
@pytest.mark.parametrize("input_policy", POLICIES)
def test_cli_unexpected_transformation_failure_aborts_with_diagnostics(invoke, tmp_path, input_policy, reporting):
    """Rules: DK-DIAG-01, DK-DIAG-04, DK-DIAG-05. Also §15 exit 3 and precedence of 4.

    RD-04 e62454b98933a6ba6cb5890084fa7353d671c5a5 fixes the internal-failure
    code without changing the existing stage/cause, delivery or export assertions.
    """
    source = fixture_path("shared/binary_relation")
    destination = tmp_path / "out.ttl"
    report = None if reporting == "report-omitted" else tmp_path / "report.json"
    if reporting == "report-failure":
        blocker = tmp_path / "regular-file"
        blocker.write_bytes(b"Not a directory")
        report = blocker / report.name
    existing = set(tmp_path.iterdir())

    process = invoke.cli(source, options={"input_policy": input_policy, "provenance": "sidecar"},
                         workdir=tmp_path, output_path=destination, diagnostics_path=report,
                         faults=(Fault("transformation", "emit_relations"),))
    _assert_process(process)
    trace = process.execution_trace
    failure = trace["transformation_failure"]
    assert failure["graph_size"] > 0
    earlier = diagnostic_record_counts(failure["earlier_events"])
    assert any(severity == "WARNING" and code == "PLACEHOLDER_BASE" and "placeholder" in message.casefold()
               for severity, code, message, _, _, _ in earlier)
    assert not destination.exists() and not (tmp_path / "out.provenance.ttl").exists()
    assert process.returncode == (4 if reporting == "report-failure" else 3), process.stderr

    converted, after = invoke.cli_report_content(process)
    assert converted.outcome == after.outcome == "aborted"
    actual = diagnostic_record_counts(after.events)
    assert earlier <= diagnostic_record_counts(converted.events) <= actual
    assert any(code == "INTERNAL_TRANSFORMATION_FAILURE"
               and transformation_failure_diagnostic(severity, message, effect, failure["cause"])
               for severity, code, message, effect, _, _ in actual - earlier)
    internal_errors = [event for event in process.console
                       if transformation_failure_diagnostic(event.severity, event.message, "", failure["cause"])]
    assert internal_errors
    assert all(event.code is None or event.code == "INTERNAL_TRANSFORMATION_FAILURE" for event in internal_errors)
    # The default info threshold displays every earlier record, including INFO.
    assert console_covers_diagnostic_records(process.console, failure["earlier_events"])

    if report is None:
        assert trace["diagnostics_exports"] == trace["report_at_export"] == []
        assert set(tmp_path.iterdir()) == existing
        return
    assert trace["diagnostics_exports"] and set(trace["diagnostics_exports"]) == {str(report)}
    assert trace["report_at_export"]
    for attempt in trace["report_at_export"]:
        at_export = diagnostic_record_counts(attempt["events"])
        assert attempt["outcome"] == "aborted" and earlier <= at_export
        assert any(code == "INTERNAL_TRANSFORMATION_FAILURE"
                   and transformation_failure_diagnostic(severity, message, effect, failure["cause"])
                   for severity, code, message, effect, _, _ in at_export - earlier)

    if reporting == "report-failure":
        failures = trace["report_io_errors"]
        assert any(diagnostics_report_write_error(event, report, error)
                   for event in process.console if all(event is not internal for internal in internal_errors)
                   for error in failures)
        assert not report.exists() and set(tmp_path.iterdir()) == existing
    else:
        assert trace["report_io_errors"] == []
        assert _cli_json_report_contract(json.loads(report.read_bytes())) == ("aborted", actual)
        assert set(tmp_path.iterdir()) == existing | {report}


def _assert_cli_result_construction_abort(invoke, source, tmp_path, input_policy, reporting,
                                          expected_attempted_outcome, *, expect_prior_error=False):
    destination = tmp_path / "out.ttl"
    report = None if reporting == "report-omitted" else tmp_path / "report.json"
    if reporting == "report-failure":
        blocker = tmp_path / "regular-file"
        blocker.write_bytes(b"Not a directory")
        report = blocker / report.name
    existing = set(tmp_path.iterdir())

    process = invoke.cli(source, options={"input_policy": input_policy, "provenance": "sidecar"},
                         workdir=tmp_path, output_path=destination, diagnostics_path=report,
                         faults=(Fault("transformation", "result_construction"),))
    _assert_process(process)
    trace = process.execution_trace
    failure = trace["transformation_failure"]
    assert failure["graph_size"] > 0
    assert failure["attempted_outcome"] == expected_attempted_outcome
    earlier = diagnostic_record_counts(failure["earlier_events"])
    assert any(severity == "WARNING" and code == "PLACEHOLDER_BASE" and "placeholder" in message.casefold()
               for severity, code, message, _, _, _ in earlier)
    if expect_prior_error:
        assert any(severity == "ERROR" and code != "INTERNAL_TRANSFORMATION_FAILURE"
                   for severity, code, _, _, _, _ in earlier)
    assert not destination.exists() and not (tmp_path / "out.provenance.ttl").exists()
    assert process.returncode == (4 if reporting == "report-failure" else 3), process.stderr

    converted, after = invoke.cli_report_content(process)
    assert converted.outcome == after.outcome == "aborted"
    actual = diagnostic_record_counts(after.events)
    assert earlier <= diagnostic_record_counts(converted.events) <= actual
    assert any(code == "INTERNAL_TRANSFORMATION_FAILURE"
               and transformation_failure_diagnostic(
                   severity, message, effect, failure["cause"], stage="result_construction")
               for severity, code, message, effect, _, _ in actual - earlier)
    internal_errors = [event for event in process.console
                       if transformation_failure_diagnostic(
                           event.severity, event.message, "", failure["cause"], stage="result_construction")]
    assert internal_errors
    assert all(event.code is None or event.code == "INTERNAL_TRANSFORMATION_FAILURE" for event in internal_errors)
    assert console_covers_diagnostic_records(process.console, failure["earlier_events"])

    if report is None:
        assert trace["diagnostics_exports"] == trace["report_at_export"] == []
        assert set(tmp_path.iterdir()) == existing
        return
    assert trace["diagnostics_exports"] and set(trace["diagnostics_exports"]) == {str(report)}
    assert trace["report_at_export"]
    for attempt in trace["report_at_export"]:
        at_export = diagnostic_record_counts(attempt["events"])
        assert attempt["outcome"] == "aborted" and earlier <= at_export
        assert any(code == "INTERNAL_TRANSFORMATION_FAILURE"
                   and transformation_failure_diagnostic(
                       severity, message, effect, failure["cause"], stage="result_construction")
                   for severity, code, message, effect, _, _ in at_export - earlier)

    if reporting == "report-failure":
        failures = trace["report_io_errors"]
        assert any(diagnostics_report_write_error(event, report, error)
                   for event in process.console if all(event is not internal for internal in internal_errors)
                   for error in failures)
        assert not report.exists() and set(tmp_path.iterdir()) == existing
    else:
        assert trace["report_io_errors"] == []
        assert _cli_json_report_contract(json.loads(report.read_bytes())) == ("aborted", actual)
        assert set(tmp_path.iterdir()) == existing | {report}


@pytest.mark.parametrize("reporting", ["report-written", "report-omitted", "report-failure"])
@pytest.mark.parametrize("input_policy", POLICIES)
def test_cli_result_construction_failure_aborts_with_diagnostics(invoke, tmp_path, input_policy, reporting):
    """Rules: DK-DIAG-01, DK-DIAG-04, DK-DIAG-05; §15 exit 3 and precedence of 4."""
    _assert_cli_result_construction_abort(
        invoke, fixture_path("shared/binary_relation"), tmp_path, input_policy, reporting, "completed"
    )


@pytest.mark.parametrize("reporting", ["report-written", "report-failure"])
def test_cli_result_construction_failure_overrides_completed_with_errors(invoke, tmp_path, reporting):
    """Rules: DK-DIAG-01, DK-DIAG-04, DK-DIAG-05; §15 abort exit precedence over partial completion."""
    document = load_json("shared/binary_relation")
    document["model"]["contents"][-1]["properties"][0]["propertyType"] = None
    input_dir = tmp_path / "input"
    input_dir.mkdir()
    source = write_input(input_dir, document)
    _assert_cli_result_construction_abort(
        invoke, source, tmp_path, "best-effort", reporting, "completed-with-errors", expect_prior_error=True
    )


@pytest.mark.parametrize('mode',['embedded','sidecar'])
@pytest.mark.parametrize('policy',POLICIES)
@pytest.mark.parametrize('report_failure',[False,True],ids=['report_written','report_failure'])
def test_required_provenance_construction_failure_aborts_before_cli_ontology_delivery(invoke,tmp_path,mode,policy,report_failure):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05. Also §15 codes 3/4.

    RD-04 e62454b98933a6ba6cb5890084fa7353d671c5a5 stabilizes REQUIRED_PROVENANCE.
    A real non-directory report parent exercises the preserved delivery precedence.
    """
    report=tmp_path/'report.json';destination=tmp_path/'out.ttl'
    faults=(Fault('provenance','construct'),)
    if report_failure:
        blocker=tmp_path/'report-parent'
        blocker.write_bytes(b'Not a directory')
        report=blocker/report.name
    process=invoke.cli(fixture_path('shared/base_iri'),options={'base_iri':str(BASE),'provenance':mode,'input_policy':policy},workdir=tmp_path,output_path=destination,diagnostics_path=report,faults=faults)
    assert process.returncode==(4 if report_failure else 3)
    assert process.observation.outcome=='aborted' and process.observation.ontology is None
    assert not destination.exists() and not (tmp_path/'out.provenance.ttl').exists()
    assert any(d.kind=='required_provenance' and d.severity=='ERROR' and d.code=='REQUIRED_PROVENANCE'
               for d in process.observation.diagnostics)
    if not report_failure:_report(invoke,report,process.observation)


def test_stdout_sidecar_request_never_invents_an_automatic_sidecar_filename(invoke,tmp_path):
    """Rules: DK-GEN-10. Conditional stdout form; §15 invocation."""
    supported=invoke.inspect_controls().stdout_supported
    assert supported is not None, 'Inspect actual stream capability; do not invent CLI syntax'
    if not supported:return
    process=invoke.cli(fixture_path('shared/base_iri'),options={'base_iri':str(BASE),'provenance':'sidecar'},workdir=tmp_path)
    assert process.observation.sidecar_writes==()
    assert not list(tmp_path.glob('*.provenance.ttl'))
    if process.conversion_started:
        assert process.observation.outcome in {'completed','completed-with-errors','aborted'}
    else:assert process.returncode==2 and process.observation.outcome is None


@pytest.mark.parametrize('filename',['hospital.ttl','hospital.part.ttl','without_extension'])
def test_cli_sidecar_names_and_final_ontology_byte_digest_are_observed(invoke,tmp_path,filename):
    """Rules: DK-GEN-10. Also §3.3 serialization."""
    import hashlib
    spdx=Namespace('http://spdx.org/rdf/terms#')
    destination=tmp_path/filename
    metadata=fixture_path(METADATA,'metadata.yaml')
    source=fixture_path('shared/base_iri')
    process=invoke.cli(source,options={'base_iri':str(BASE),'provenance':'sidecar','metadata_file':metadata},workdir=tmp_path,output_path=destination,diagnostics_path=tmp_path/'report.json')
    assert process.returncode==0
    sidecar=destination.with_name(destination.stem+'.provenance.ttl')
    assert sidecar.is_file()
    graph=Graph().parse(sidecar,format='turtle');result=process.observation
    evidence=read_rdf_provenance(result.ontology,graph,'sidecar');roles=evidence['provenance_roles']
    assert result.provenance_roles is not None and result.provenance_roles.get('output')
    assert roles.get('output')
    output=roles['output'][0]
    assert (output,DCTERMS.isFormatOf,ONTOLOGY) in graph and (output,RDF.type,PROV.Entity) in graph
    assert list(graph.objects(output,PROV.wasGeneratedBy))
    assert result.output_filename and Path(result.output_filename).name==filename and result.output_format=='turtle'
    assert evidence['output_filename'] and Path(evidence['output_filename']).name==filename and evidence['output_format']=='turtle'
    assert result.output_artifact_evidence and evidence['output_artifact_evidence']
    assert all(triple in graph for triple in evidence['output_artifact_evidence'])
    checksums=[node for node in graph.objects(output,spdx.checksum) if (node,spdx.algorithm,spdx.checksumAlgorithm_sha256) in graph]
    assert checksums
    expected=hashlib.sha256(destination.read_bytes()).hexdigest()
    for node in checksums:assert {str(value).lower() for value in graph.objects(node,spdx.checksumValue)}=={expected}
    assert not list(result.ontology.objects(ONTOLOGY,PROV.wasGeneratedBy))
    assert (ONTOLOGY,DCTERMS.title,Literal('External Ontology Title')) in result.ontology
    for role,path in [('source',source),('metadata',metadata)]:
        assert result.provenance_roles.get(role) and roles.get(role)
        entity=roles[role][0]
        assert list(graph.subjects(PROV.used,entity))
        digests=[node for node in graph.objects(entity,spdx.checksum) if (node,spdx.algorithm,spdx.checksumAlgorithm_sha256) in graph]
        assert digests
        for node in digests:assert {str(value).lower() for value in graph.objects(node,spdx.checksumValue)}=={hashlib.sha256(path.read_bytes()).hexdigest()}
    assert not list(graph.triples((None,PROV.atLocation,None)))
    assert not list(result.ontology.triples((None,PROV.atLocation,None)))


@pytest.mark.parametrize('failure',['missing','permission','malformed','invalid_date','root_list'])
@pytest.mark.parametrize('policy',POLICIES)
@pytest.mark.parametrize('report_failure',[False,True],ids=['report_written','report_failure'])
def test_cli_metadata_file_failures_follow_policy_and_report_delivery_precedence(invoke,tmp_path,failure,policy,report_failure):
    """Rules: DK-GEN-04, DK-GEN-08, DK-GEN-09, DK-GEN-10, DK-DIAG-04, DK-DIAG-05. Also §15 codes 1/3/4."""
    metadata=tmp_path/'metadata.yaml';report=tmp_path/'report.json';destination=tmp_path/'out.ttl';faults=()
    if failure=='permission':metadata.write_text('title: NOT_INGESTED');faults=(Fault('metadata','read',metadata),)
    elif failure=='malformed':metadata.write_text('title: NOT_INGESTED\nlicense: [')
    elif failure=='invalid_date':metadata.write_text('title: 2026-02-30\nkeyword:\n  - NOT_INGESTED\n',encoding='utf-8')
    elif failure=='root_list':metadata.write_bytes(fixture_path(METADATA,'metadata/root_list/metadata.yaml').read_bytes())
    if report_failure:faults+=(Fault('diagnostics','write',report),)
    if failure=='invalid_date':
        document=load_json('shared/base_iri');document.update(name='Kept Project',description='Kept Description')
        source=write_input(tmp_path,document)
    else:
        source=fixture_path('shared/base_iri')
    process=invoke.cli(source,options={'base_iri':str(BASE),'provenance':'embedded','metadata_file':metadata,'input_policy':policy},workdir=tmp_path,output_path=destination,diagnostics_path=report,faults=faults)
    _assert_process(process)
    expected='completed-with-errors' if policy=='best-effort' else 'aborted'
    assert process.observation.outcome==expected
    assert process.returncode==(4 if report_failure else 1 if policy=='best-effort' else 3)
    assert any(d.kind=='metadata_input' and d.severity=='ERROR' and
               ('conversion_aborted' if policy!='best-effort' else 'external_metadata_omitted') in d.facts
               for d in process.observation.diagnostics)
    assert all(d.code!='INTERNAL_TRANSFORMATION_FAILURE' for d in process.observation.diagnostics)
    converted,native=invoke.cli_report_content(process)
    assert converted.outcome==native.outcome==expected
    assert all(record[1]!='INTERNAL_TRANSFORMATION_FAILURE' for record in native.events)
    assert console_covers_diagnostic_records(process.console,native.events)
    if failure=='permission':
        assert metadata.read_text(encoding='utf-8')=='title: NOT_INGESTED'
        probe=process.execution_trace['metadata_read_probe']
        assert probe['module']=='ontouml_directkg.metadata' and probe['name']=='read_metadata'
        assert any(call['path']==str(metadata) and call['operation']=='read'
                   and call['error_type']=='PermissionError' and call['errno']==errno.EACCES
                   for call in probe['calls'])
        assert any(metadata_file_failure_diagnostic(record,metadata,'unreadable',aborted=(policy!='best-effort'))
                   for record in native.events)
    elif failure=='invalid_date':
        assert any(metadata_file_failure_diagnostic(record,metadata,'malformed',aborted=(policy!='best-effort'))
                   for record in native.events)
    if report_failure:
        assert not report.exists()
        trace=process.execution_trace
        assert str(report) in trace['diagnostics_exports']
        assert any(attempt['outcome']==expected for attempt in trace['report_at_export'])
        io_errors=[err for err in trace['report_io_errors'] if err['destination']==str(report)]
        assert io_errors
        assert any(diagnostics_delivery_error(event,report,reason=err['reason'])
                   for event in process.console for err in io_errors)
    else:
        _report(invoke,report,process.observation)
        _assert_cli_json_and_console(invoke,process,report)
    if policy=='best-effort':
        delivered=Graph().parse(destination,format='turtle')
        assert_graph_equal(delivered,process.observation.ontology)
        assert (BASE.Person,RDF.type,OWL.Class) in delivered and (ONTOLOGY,RDF.type,OWL.Ontology) in delivered
        assert (ONTOLOGY,OWL.imports,DKGM_ONTOLOGY) in delivered
        if failure=='invalid_date':
            assert (ONTOLOGY,RDFS.label,Literal('Kept Project')) in delivered
            assert (ONTOLOGY,DCTERMS.description,Literal('Kept Description')) in delivered
            assert (ONTOLOGY,RDFS.comment,Literal('Kept Description')) not in delivered
            assert (DCTERMS.description,RDF.type,OWL.AnnotationProperty) in delivered
        assert not list(delivered.objects(ONTOLOGY,DCTERMS.title))
        assert not list(delivered.objects(ONTOLOGY,DCAT.keyword))
        assert not any('NOT_INGESTED' in str(term) or '2026-02-30' in str(term) for triple in delivered for term in triple)
        assert process.observation.external_metadata_output==()
        roles=process.observation.provenance_roles
        assert roles is not None
        assert roles.get('activity') and roles.get('software') and roles.get('source') and roles.get('configuration')
        assert process.observation.configuration_controls is not None
        assert process.observation.configuration_controls.get('metadata_file')==str(metadata)
        delivered_prov=read_rdf_provenance(delivered,None,'embedded')
        delivered_roles=delivered_prov['provenance_roles']
        assert delivered_roles.get('source') and delivered_roles.get('configuration')
        source_entity=delivered_roles['source'][0]
        checksums=[node for node in delivered.objects(source_entity,SPDX.checksum)
                   if (node,SPDX.algorithm,SPDX.checksumAlgorithm_sha256) in delivered]
        assert checksums
        expected_sha=sha256(source.read_bytes()).hexdigest()
        for node in checksums:
            assert {str(val).lower() for val in delivered.objects(node,SPDX.checksumValue)}=={expected_sha}
        assert not list(delivered.triples((None,PROV.atLocation,None)))
        if failure in {'missing','permission','malformed','invalid_date'}:
            assert not roles.get('metadata',()) and not delivered_roles.get('metadata',())
    else:
        assert process.observation.ontology is None
        assert not destination.exists() and not (tmp_path/'out.provenance.ttl').exists()


@pytest.mark.parametrize('policy', POLICIES)
@pytest.mark.parametrize('report_failure', [False, True], ids=['report_written', 'report_failure'])
def test_cli_metadata_invalid_date_preserves_sidecar_eligibility_and_delivery_precedence(
        invoke, tmp_path, policy, report_failure):
    """Rules: DK-GEN-01, DK-GEN-03, DK-GEN-04, DK-GEN-08, DK-GEN-09, DK-GEN-10, DK-DIAG-04, DK-DIAG-05; §15.

    C2 CLI sidecar counterpart: verifies actual YAML constructor ValueError
    handling, sidecar eligibility/prohibition, output digest and absence of
    metadata-use provenance, and diagnostics-delivery precedence.
    """
    document = load_json('shared/core_model')
    document.update(name='Kept Core Project', description='Kept Core Description')
    assert not fixture_issues(document)
    source = write_input(tmp_path, document)
    metadata = tmp_path / 'metadata.yaml'
    metadata.write_text('title: 2026-02-30\nkeyword:\n  - NOT_INGESTED\n', encoding='utf-8')
    destination = tmp_path / 'out.ttl'
    sidecar = destination.with_name(destination.stem + '.provenance.ttl')
    report = tmp_path / 'report.json'
    faults = (Fault('diagnostics', 'write', report),) if report_failure else ()

    process = invoke.cli(
        source,
        options={'base_iri': str(BASE), 'provenance': 'sidecar',
                 'metadata_file': metadata, 'input_policy': policy},
        workdir=tmp_path, output_path=destination, diagnostics_path=report, faults=faults,
    )
    _assert_process(process)
    expected = 'completed-with-errors' if policy == 'best-effort' else 'aborted'
    assert process.observation.outcome == expected
    assert process.returncode == (4 if report_failure else 1 if policy == 'best-effort' else 3)
    assert any(d.kind == 'metadata_input' and d.severity == 'ERROR' and
               ('conversion_aborted' if policy != 'best-effort' else 'external_metadata_omitted') in d.facts
               for d in process.observation.diagnostics)
    assert all(d.code != 'INTERNAL_TRANSFORMATION_FAILURE' for d in process.observation.diagnostics)
    converted, native = invoke.cli_report_content(process)
    assert converted.outcome == native.outcome == expected
    assert all(record[1] != 'INTERNAL_TRANSFORMATION_FAILURE' for record in native.events)
    assert any(metadata_file_failure_diagnostic(record, metadata, 'malformed', aborted=(policy != 'best-effort'))
               for record in native.events)
    assert console_covers_diagnostic_records(process.console, native.events)

    if report_failure:
        assert not report.exists()
        trace = process.execution_trace
        assert str(report) in trace['diagnostics_exports']
        assert any(attempt['outcome'] == expected for attempt in trace['report_at_export'])
        io_errors = [err for err in trace['report_io_errors'] if err['destination'] == str(report)]
        assert io_errors
        assert any(diagnostics_delivery_error(event, report, reason=err['reason'])
                   for event in process.console for err in io_errors)
    else:
        _report(invoke, report, process.observation)
        _assert_cli_json_and_console(invoke, process, report)

    if policy == 'best-effort':
        assert destination.is_file() and sidecar.is_file()
        delivered = Graph().parse(destination, format='turtle')
        assert_graph_equal(delivered, process.observation.ontology)
        for triple in (
            (ONTOLOGY, RDF.type, OWL.Ontology),
            (ONTOLOGY, OWL.imports, DKGM_ONTOLOGY),
            (ONTOLOGY, RDFS.label, Literal('Kept Core Project')),
            (ONTOLOGY, DCTERMS.description, Literal('Kept Core Description')),
            (DCTERMS.description, RDF.type, OWL.AnnotationProperty),
            (BASE.Person, RDF.type, OWL.Class),
            (BASE.Organization, RDF.type, OWL.Class),
            (BASE.Address, RDF.type, OWL.Class),
            (BASE.age, RDF.type, OWL.DatatypeProperty),
            (BASE.address, RDF.type, OWL.ObjectProperty),
            (BASE.worksFor, RDF.type, OWL.ObjectProperty),
        ):
            assert triple in delivered
        assert not list(delivered.objects(ONTOLOGY, DCTERMS.title))
        assert not list(delivered.objects(ONTOLOGY, DCAT.keyword))
        assert not any('NOT_INGESTED' in str(term) or '2026-02-30' in str(term)
                       for triple in delivered for term in triple)
        assert not list(delivered.objects(ONTOLOGY, PROV.wasGeneratedBy))
        assert process.observation.external_metadata_output == ()

        sidecar_graph = Graph().parse(sidecar, format='turtle')
        evidence = read_rdf_provenance(delivered, sidecar_graph, 'sidecar')
        roles = evidence['provenance_roles']
        assert roles.get('activity') and roles.get('software')
        assert roles.get('source') and roles.get('configuration') and roles.get('output')
        assert not roles.get('metadata', ())
        assert evidence['configuration_controls'] is not None
        assert evidence['configuration_controls'].get('metadata_file') == str(metadata)
        source_entity = roles['source'][0]
        source_checksums = [node for node in sidecar_graph.objects(source_entity, SPDX.checksum)
                            if (node, SPDX.algorithm, SPDX.checksumAlgorithm_sha256) in sidecar_graph]
        assert source_checksums
        for node in source_checksums:
            assert {str(val).lower() for val in sidecar_graph.objects(node, SPDX.checksumValue)} == {
                sha256(source.read_bytes()).hexdigest()}
        output_entity = roles['output'][0]
        assert (output_entity, DCTERMS.isFormatOf, ONTOLOGY) in sidecar_graph
        output_checksums = [node for node in sidecar_graph.objects(output_entity, SPDX.checksum)
                            if (node, SPDX.algorithm, SPDX.checksumAlgorithm_sha256) in sidecar_graph]
        assert output_checksums
        for node in output_checksums:
            assert {str(val).lower() for val in sidecar_graph.objects(node, SPDX.checksumValue)} == {
                sha256(destination.read_bytes()).hexdigest()}
        assert not list(delivered.triples((None, PROV.atLocation, None)))
        assert not list(sidecar_graph.triples((None, PROV.atLocation, None)))
    else:
        assert process.observation.ontology is None
        assert not destination.exists() and not sidecar.exists()


@pytest.mark.parametrize('report_failure', [False, True], ids=['report_written', 'report_failure'])
def test_cli_unrelated_value_error_during_transformation_aborts_with_internal_failure(
        invoke, tmp_path, report_failure):
    """Rules: DK-GEN-09, DK-DIAG-04, DK-DIAG-05; §15.

    C2 CLI recovery boundary: an unrelated ValueError during transformation
    (outside yaml.safe_load) remains INTERNAL_TRANSFORMATION_FAILURE under
    best-effort with exit code 3 (overridden by 4 on diagnostics delivery failure).
    """
    metadata = tmp_path / 'metadata.yaml'
    metadata.write_text('title: Valid External Title\n', encoding='utf-8')
    destination = tmp_path / 'out.ttl'
    sidecar = destination.with_name(destination.stem + '.provenance.ttl')
    report = tmp_path / 'report.json'
    faults = (Fault('transformation', 'emit_metadata'),)
    if report_failure:
        blocker = tmp_path / 'report-parent'
        blocker.write_bytes(b'Not a directory')
        report = blocker / report.name

    process = invoke.cli(
        fixture_path('shared/base_iri'),
        options={'base_iri': str(BASE), 'provenance': 'sidecar',
                 'metadata_file': metadata, 'input_policy': 'best-effort'},
        workdir=tmp_path, output_path=destination, diagnostics_path=report, faults=faults,
    )
    _assert_process(process)
    trace = process.execution_trace
    failure = trace['transformation_failure']
    assert process.returncode == (4 if report_failure else 3)
    assert not destination.exists() and not sidecar.exists()
    converted, native = invoke.cli_report_content(process)
    assert converted.outcome == native.outcome == 'aborted'
    actual = diagnostic_record_counts(native.events)
    assert not any(code in {'METADATA_INPUT', 'METADATA_FIELD'} for _, code, _, _, _, _ in native.events)
    assert any(code == 'INTERNAL_TRANSFORMATION_FAILURE'
               and transformation_failure_diagnostic(severity, message, effect, failure['cause'], stage='emit_metadata')
               for severity, code, message, effect, _, _ in native.events)
    internal_errors = [event for event in process.console
                       if transformation_failure_diagnostic(event.severity, event.message, '', failure['cause'], stage='emit_metadata')]
    assert internal_errors
    assert all(event.code is None or event.code == 'INTERNAL_TRANSFORMATION_FAILURE' for event in internal_errors)
    if report_failure:
        assert not report.exists()
        io_errors = [err for err in trace['report_io_errors'] if err['destination'] == str(report)]
        assert io_errors
        assert any(diagnostics_report_write_error(event, report, error)
                   for event in process.console if all(event is not internal for internal in internal_errors)
                   for error in io_errors)
    else:
        assert trace['report_io_errors'] == []
        assert _cli_json_report_contract(json.loads(report.read_bytes())) == ('aborted', actual)




def test_absent_base_uses_the_same_placeholder_and_nonfatal_notice_in_both_interfaces(invoke,tmp_path):
    """Rules: DK-IRI-01, DK-DIAG-01, DK-DIAG-04. Also §15 defaults/parity."""
    options={'provenance':'none'};source=fixture_path('shared/base_iri')
    python=invoke.convert(source,options=options,workdir=tmp_path)
    destination=tmp_path/'out.ttl'
    cli=invoke.cli(source,options=options,workdir=tmp_path,output_path=destination,diagnostics_path=tmp_path/'report.json')
    assert cli.returncode==0 and cli.observation.outcome==python.outcome=='completed'
    for result in (python,cli.observation):
        assert (URIRef('https://example.org/directkg'),RDF.type,OWL.Ontology) in result.ontology
        assert (URIRef('https://example.org/directkg#Person'),RDF.type,OWL.Class) in result.ontology
        notices=[d for d in result.diagnostics if d.kind=='placeholder_base']
        assert notices and all(d.severity=='WARNING' for d in notices)
        assert {'placeholder_namespace','not_recommended_for_publication'}<=set().union(*(d.facts for d in notices))


@pytest.mark.parametrize('inverse_mode',['all','none'])
@pytest.mark.parametrize('chain_mode',['omit-conflicting-constraints','preserve-conflicting-constraints'])
def test_cli_chain_order_stays_anonymous_backwards_independently_of_named_inverse_mode(invoke,tmp_path,inverse_mode,chain_mode):
    """Rules: DK-REL-07, DK-INV-01, DK-INV-04, DK-DIAG-07. Also §§3.3/15 parity."""
    destination=tmp_path/'chain.ttl'
    process=invoke.cli(fixture_path('shared/material_pattern'),options={'base_iri':str(BASE),'provenance':'none','iri_strategy':'id','inverse_properties':inverse_mode,'material_property_chains':chain_mode},workdir=tmp_path,output_path=destination,diagnostics_path=tmp_path/'report.json')
    assert process.returncode==0
    graph=Graph().parse(destination,format='turtle')
    assert property_chains(graph,BASE.tMaterial)=={(('inverse',BASE.tLeft),BASE.tRight)}
    assert ((BASE.sLeft,RDF.type,OWL.ObjectProperty) in graph)==(inverse_mode=='all')
    assert any(d.kind=='chain_compatibility' for d in process.observation.diagnostics)
    _report(invoke,tmp_path/'report.json',process.observation)


def test_cli_identifier_opt_out_is_an_accepted_noop_under_id_strategy(invoke,tmp_path):
    """Rules: DK-GEN-11, DK-IRI-02, DK-IRI-09. Also §15 parity."""
    graphs=[]
    for omit in (False,True):
        destination=tmp_path/('optout.ttl' if omit else 'default.ttl')
        process=invoke.cli(fixture_path('shared/base_iri'),options={'base_iri':str(BASE),'provenance':'none','iri_strategy':'id','omit_identifiers':omit},workdir=tmp_path,output_path=destination)
        assert process.returncode==0
        graph=Graph().parse(destination,format='turtle');graphs.append(graph)
        assert (BASE.C17,RDF.type,OWL.Class) in graph
        assert (BASE.C17,DCTERMS.identifier,Literal('C17')) not in graph
        assert (DCTERMS.identifier, RDF.type, OWL.AnnotationProperty) not in graph
    projection=lambda graph:rooted_graph(graph,{BASE.C17,ONTOLOGY},LOGICAL,type_objects={OWL.Class,OWL.Ontology})
    assert_graph_equal(projection(graphs[0]),projection(graphs[1]))


def test_cli_none_does_not_run_provenance_only_operations(invoke, tmp_path):
    """Rules: DK-GEN-10. Also §15 provenance control (C8)."""
    destination = tmp_path / 'none.ttl'
    process = invoke.cli(
        fixture_path('shared/base_iri'),
        options={'base_iri': str(BASE), 'provenance': 'none'},
        workdir=tmp_path,
        output_path=destination,
        faults=(Fault('provenance', 'construct'),),
    )
    _assert_process(process)
    assert process.returncode == 0, (process.stdout, process.stderr)
    assert process.observation.outcome == 'completed'
    probe = process.execution_trace['provenance_probe']
    assert probe['module'] == 'ontouml_directkg.provenance'
    assert probe['name'] == 'construct_provenance'
    assert probe['calls'] == []
    assert destination.is_file()
    assert not destination.with_name('none.provenance.ttl').exists()
    delivered = load_graph(destination)
    assert (BASE.Person, RDF.type, OWL.Class) in delivered
    evidence = read_rdf_provenance(delivered, None, 'none')
    assert evidence['transformation_provenance_output'] == ()
    assert all(nodes == () for nodes in evidence['provenance_roles'].values())


@pytest.mark.parametrize('policy',['strict','tolerant'])
def test_cli_invalid_selected_metadata_aborts_and_exports_the_error(invoke,tmp_path,policy):
    """Rules: DK-GEN-09, DK-DIAG-04, DK-DIAG-05. Also §15 metadata errors."""
    destination=tmp_path/'out.ttl';report=tmp_path/'report.json'
    process=invoke.cli(fixture_path('shared/base_iri'),options={'base_iri':str(BASE),'provenance':'none','metadata_file':fixture_path(METADATA,'metadata/partial_invalid/metadata.yaml'),'input_policy':policy},workdir=tmp_path,output_path=destination,diagnostics_path=report)
    assert process.returncode==3 and process.observation.outcome=='aborted' and process.observation.ontology is None
    assert not destination.exists()
    assert any(d.kind=='metadata_field' and d.severity=='ERROR' for d in process.observation.diagnostics)
    _report(invoke,report,process.observation)


@pytest.mark.parametrize('suffix',['json','ttl','ion'])
def test_cli_external_metadata_does_not_ingest_unaccepted_formats(invoke,tmp_path,suffix):
    """Rules: DK-GEN-09, DK-DIAG-04, DK-DIAG-05; §15 metadata-file control.

    RD-04 Decision 2 (Q3-A): --metadata-file with filename != metadata.yaml is
    rejected pre-conversion with exit code 2 and no diagnostics report.
    """
    metadata=tmp_path/('metadata.'+suffix);metadata.write_text('{"title":"UNSUPPORTED_FORMAT_TITLE"}')
    process=invoke.cli(fixture_path('shared/base_iri'),options={'base_iri':str(BASE),'provenance':'none','metadata_file':metadata,'input_policy':'best-effort'},workdir=tmp_path,output_path=tmp_path/'out.ttl',diagnostics_path=tmp_path/'report.json')
    assert process.returncode==2 and process.conversion_started is False
    assert process.observation is None
    assert not (tmp_path/'out.ttl').exists() and not (tmp_path/'report.json').exists()
    assert process.stdout or process.stderr

def test_cli_ontology_version_iri_sidecar_records_setting_and_final_byte_digest(invoke, tmp_path):
    """Rules: DK-IRI-01, DK-GEN-04, DK-GEN-10, DK-DIAG-04; RD-05 Option B replacement Rule 5; §15.

    Test-side options map to actual CLI controls at the replaceable boundary.
    Version/configuration evidence comes from delivered RDF, not the request.
    """
    import hashlib
    spdx = Namespace('http://spdx.org/rdf/terms#')
    source = fixture_path('shared/core_model')
    for index, version in enumerate(('https://example.test/versions/one', 'urn:directkg:test:version:two')):
        destination = tmp_path / f'versioned_{index}.ttl'
        process = invoke.cli(source, options={'base_iri': str(BASE), 'iri_strategy': 'id',
            'provenance': 'sidecar', 'ontology_version_iri': version}, workdir=tmp_path,
            output_path=destination, diagnostics_path=tmp_path / f'report_{index}.json')
        assert process.returncode == 0 and process.observation.outcome == 'completed'
        ontology = Graph().parse(destination, format='turtle')
        assert (ONTOLOGY, RDF.type, OWL.Ontology) in ontology
        assert (ONTOLOGY, OWL.versionIRI, URIRef(version)) in ontology
        assert (ONTOLOGY, OWL.imports, URIRef('https://w3id.org/directkg/vocab/dkgm')) in ontology
        sidecar = Graph().parse(destination.with_name(destination.stem + '.provenance.ttl'), format='turtle')
        observed = process.observation
        evidence = read_rdf_provenance(ontology, sidecar, 'sidecar')
        roles = evidence['provenance_roles']
        assert observed.provenance_roles is not None
        assert observed.provenance_roles.get('output') and observed.provenance_roles.get('configuration')
        assert roles.get('output') and roles.get('configuration')
        output = roles['output'][0]
        assert (output, DCTERMS.isFormatOf, ONTOLOGY) in sidecar
        checksums = [node for node in sidecar.objects(output, spdx.checksum)
                     if (node, spdx.algorithm, spdx.checksumAlgorithm_sha256) in sidecar]
        assert checksums
        for node in checksums:
            assert {str(value).lower() for value in sidecar.objects(node, spdx.checksumValue)} == {
                hashlib.sha256(destination.read_bytes()).hexdigest()}
        configuration = roles['configuration'][0]
        assert (configuration, PROV.value, evidence['configuration_literal']) in sidecar
        assert isinstance(observed.configuration_literal, Literal)
        assert isinstance(yaml.safe_load(str(observed.configuration_literal)), dict)
        assert observed.configuration_controls is not None
        assert observed.configuration_controls.get('ontology_version_iri') == version
        assert evidence['configuration_controls'].get('ontology_version_iri') == version
        assert not list(sidecar.triples((None, PROV.atLocation, None)))
        assert not list(ontology.triples((None, PROV.atLocation, None)))



@pytest.mark.parametrize('mode', ['none', 'embedded', 'sidecar'])
def test_cli_requires_source_file_and_hashes_exact_source_bytes(invoke, tmp_path, mode):
    """Rules: DK-GEN-10, DK-CLS-01, DK-DIAG-04; §3.2, §15. RD-05 file-only input rules 1–4."""
    import hashlib
    spdx = Namespace('http://spdx.org/rdf/terms#')
    document = load_json('shared/base_iri')
    source_element(document, 'C17')['name'] = 'Málaga'
    assert not fixture_issues(document)
    variants = (
        json.dumps(document, ensure_ascii=False, separators=(',', ':')).encode('utf-8') + b'\n',
        json.dumps(document, ensure_ascii=True, indent=2).replace('\n', '\r\n').encode('utf-8') + b'\r\n \t',
    )
    assert variants[0] != variants[1] and json.loads(variants[0]) == json.loads(variants[1]) == document
    for index, payload in enumerate(variants):
        source = tmp_path / f'source_{index}.json'
        source.write_bytes(payload)
        destination = tmp_path / f'ontology_{index}.ttl'
        report_path = tmp_path / f'diagnostics_{index}.json'
        process = invoke.cli(source, options={'base_iri': str(BASE), 'iri_strategy': 'id', 'provenance': mode},
                             workdir=tmp_path, output_path=destination, diagnostics_path=report_path)
        assert process.returncode == 0 and process.observation.outcome == 'completed'
        assert report_path.is_file()
        ontology = Graph().parse(destination, format='turtle')
        assert (BASE.C17, RDF.type, OWL.Class) in ontology
        assert (BASE.C17, RDFS.label, Literal('Málaga')) in ontology
        source.write_bytes(payload + b' \n')
        sidecar_path = destination.with_name(destination.stem + '.provenance.ttl')
        if mode == 'none':
            assert not list(ontology.subjects(RDF.type, PROV.Activity))
            assert not list(ontology.triples((None, PROV.used, None)))
            assert not invoke.read_source_artifacts(ontology)
            assert not sidecar_path.exists()
        else:
            graph = Graph().parse(sidecar_path, format='turtle') if mode == 'sidecar' else ontology
            artifacts = invoke.read_source_artifacts(graph)
            assert artifacts, 'Actual delivered provenance must identify the consumed source file'
            for artifact in artifacts:
                assert (artifact, RDF.type, PROV.Entity) in graph
                assert any((activity, RDF.type, PROV.Activity) in graph for activity in graph.subjects(PROV.used, artifact))
                checksums = [node for node in graph.objects(artifact, spdx.checksum)
                             if (node, spdx.algorithm, spdx.checksumAlgorithm_sha256) in graph]
                assert checksums
                for node in checksums:
                    values = list(graph.objects(node, spdx.checksumValue))
                    assert values and all(isinstance(value, Literal) and str(value).lower() == hashlib.sha256(payload).hexdigest()
                                          for value in values)
            if mode == 'embedded':
                assert not sidecar_path.exists()
            else:
                assert not list(ontology.subjects(RDF.type, PROV.Activity))


@pytest.mark.parametrize('mode', ['none', 'embedded', 'sidecar'])
def test_cli_missing_source_path_is_invalid_in_every_provenance_mode(invoke, tmp_path, mode):
    """Rules: DK-GEN-10; §3.2, §15 invalid invocation. RD-05 file-only input rules 1–2."""
    (tmp_path / 'input.json').write_bytes(fixture_path('shared/base_iri').read_bytes())
    destination = tmp_path / 'ontology.ttl'
    report_path = tmp_path / 'diagnostics.json'
    process = invoke.cli(None, options={'provenance': mode}, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report_path)
    assert process.returncode == 2
    assert process.stdout or process.stderr
    assert not destination.exists()
    assert not destination.with_name(destination.stem + '.provenance.ttl').exists()


@pytest.mark.parametrize("input_policy", [None, *POLICIES], ids=["default", *POLICIES])
@pytest.mark.parametrize("case", ["valid_class_targets", "dangling_target", "omitted_target_invalid_id"])
def test_class_valued_attribute_cli_parity_and_unresolved_target_recovery(
        invoke, tmp_path, case, input_policy):
    """Rules: DK-ATT-01, DK-ATT-02, DK-ATT-03, DK-GEN-03, DK-INV-02, DK-DIAG-01, DK-DIAG-04, DK-DIAG-05; §15.

    RD-23 / RD-02 Alternative A (4f9a9ccfa016a052a9b955afb0f9d863e3df8222):
    Python/CLI parity across default and all three input policies for valid
    class-valued attributes and unresolved/omitted target class boundaries.
    """
    document = load_json("shared/core_model")
    document["model"]["contents"] = [
        item for item in document["model"]["contents"] if item["id"] != "rWorks"
    ]
    relator = copy.deepcopy(source_element(document, "cOrg"))
    relator.update(id="cRelator", name="BondRelator", stereotype="relator")
    peer_cls = copy.deepcopy(source_element(document, "cOrg"))
    peer_cls.update(id="cPeer", name="PeerKind", stereotype="kind")
    document["model"]["contents"].extend([relator, peer_cls])

    base_attr = copy.deepcopy(source_element(document, "aAge"))
    employer = copy.deepcopy(base_attr)
    employer.update(id="pEmployer", name="employer", cardinality="1..*",
                    propertyType={"id": "cOrg", "type": "Class"})
    bond = copy.deepcopy(base_attr)
    bond.update(id="pBond", name="bond", cardinality="0..1",
                propertyType={"id": "cRelator", "type": "Class"})
    peer_attr = copy.deepcopy(base_attr)
    peer_attr.update(id="pPeer", name="peerRef", cardinality="1",
                     propertyType={"id": "cPeer", "type": "Class"})

    expected_issues = frozenset()
    if case == "valid_class_targets":
        source_element(document, "cPerson")["properties"] = [employer, bond]
    elif case == "dangling_target":
        employer["propertyType"] = {"id": "missingClass", "type": "Class"}
        source_element(document, "cPerson")["properties"] = [employer, peer_attr]
        expected_issues = frozenset({"unresolved_reference:missingClass"})
    else:
        source_element(document, "cOrg")["id"] = None
        source_element(document, "cPerson")["properties"] = [employer, peer_attr]
        expected_issues = frozenset({"invalid_id", "unresolved_reference:cOrg"})
    assert fixture_issues(document) == expected_issues

    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar"}
    if input_policy is not None:
        options["input_policy"] = input_policy

    if case == "valid_class_targets":
        outcome, expected_code, delivered_expected = "completed", 0, True
    elif input_policy == "best-effort":
        outcome, expected_code, delivered_expected = "completed-with-errors", 1, True
    else:
        outcome, expected_code, delivered_expected = "aborted", 3, False

    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    destination, report = cli_dir / "out.ttl", cli_dir / "cli.json"
    process = invoke.cli(source, options=options, workdir=cli_dir,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=python_dir)
    assert process.conversion_started is True
    assert process.returncode == expected_code, process.stderr
    assert invoke.read_outcome(python) == outcome
    assert (invoke.read_ontology(python) is not None) == delivered_expected
    assert (invoke.read_provenance(python) is not None) == delivered_expected
    assert destination.is_file() == delivered_expected
    assert destination.with_name("out.provenance.ttl").is_file() == delivered_expected
    assert not python.diagnostics_exports and not list(python_dir.iterdir())

    exported = _assert_native_json_mirror(invoke, python, python_dir / "python.json")
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert exported.outcome == delivered.outcome == outcome

    for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
        assert all(event.code != "INTERNAL_TRANSFORMATION_FAILURE" for event in events)
        if case == "valid_class_targets":
            assert not any(event.severity in {"WARNING", "ERROR"} for event in events), events
        else:
            if case == "omitted_target_invalid_id":
                assert any(event.severity == "ERROR" and event.kind == "invalid_id" for event in events), events
            if case == "dangling_target" or input_policy == "best-effort":
                assert any(event.severity == "ERROR" and event.kind == "unresolved_attribute_type"
                           and "pEmployer" in event.identified_sources
                           and "unresolved_attribute_type" in event.facts for event in events), events

    if delivered_expected:
        delivered_graph = load_graph(destination)
        assert_graph_equal(delivered_graph, invoke.read_ontology(python))
        assert not list(delivered_graph.subject_objects(OWL.inverseOf))
        if case == "valid_class_targets":
            for prop, target in ((BASE.pEmployer, BASE.cOrg), (BASE.pBond, BASE.cRelator)):
                assert (prop, RDF.type, OWL.ObjectProperty) in delivered_graph
                assert set(delivered_graph.objects(prop, RDFS.domain)) == {BASE.cPerson}
                assert set(delivered_graph.objects(prop, RDFS.range)) == {target}
                assert (prop, RDF.type, OWL.AsymmetricProperty) not in delivered_graph
                assert (prop, RDF.type, OWL.IrreflexiveProperty) not in delivered_graph
        else:
            assert not any(BASE.pEmployer in triple or BASE.missingClass in triple for triple in delivered_graph)
            assert (BASE.pPeer, RDF.type, OWL.ObjectProperty) in delivered_graph
            assert set(delivered_graph.objects(BASE.pPeer, RDFS.domain)) == {BASE.cPerson}
            assert set(delivered_graph.objects(BASE.pPeer, RDFS.range)) == {BASE.cPeer}


@pytest.mark.parametrize("input_policy", ["strict", "best-effort"])
def test_class_valued_attribute_unresolved_target_report_failure_takes_precedence(
        invoke, tmp_path, input_policy):
    """Rules: DK-ATT-01, DK-DIAG-04, DK-DIAG-05; §15 exit code 4 precedence.

    RD-23 / RD-02 Alternative A (4f9a9ccfa016a052a9b955afb0f9d863e3df8222).
    """
    document = load_json("shared/core_model")
    document["model"]["contents"] = [
        item for item in document["model"]["contents"] if item["id"] != "rWorks"
    ]
    employer = copy.deepcopy(source_element(document, "aAge"))
    employer.update(id="pEmployer", name="employer", cardinality="1",
                    propertyType={"id": "missingClass", "type": "Class"})
    source_element(document, "cPerson")["properties"] = [employer]
    assert fixture_issues(document) == {"unresolved_reference:missingClass"}
    source = write_input(tmp_path, document)
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "none", "input_policy": input_policy}
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    recover = input_policy == "best-effort"
    assert process.returncode == 4, process.stderr
    assert not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert process.observation.outcome == ("completed-with-errors" if recover else "aborted")
    assert destination.is_file() == recover
    assert any(event.severity == "ERROR" and event.kind == "unresolved_attribute_type"
               and "pEmployer" in event.identified_sources
               and "unresolved_attribute_type" in event.facts
               for event in process.observation.diagnostics)


def _rd02_cli_document(case):
    document = load_json("shared/binary_relation")
    d_int = copy.deepcopy(source_element(document, "cB"))
    d_int.update(id="dInt", name="int", stereotype="datatype")
    c_peer = copy.deepcopy(source_element(document, "cB"))
    c_peer.update(id="cPeer", name="PeerClass", stereotype="kind")
    document["model"]["contents"].extend([d_int, c_peer])

    source_element(document, "cB").update(name="int", stereotype="datatype")
    if case == "compatible_with_source_role_warning":
        source_element(document, "sFocus").update(name="workers", cardinality="*")
        source_element(document, "tFocus").update(name="score", cardinality="1..*")
        peer = copy.deepcopy(source_element(document, "rFocus"))
        peer.update(id="rPeer", name="peerRel")
        peer["properties"][0].update(id="sPeer", name=None, cardinality=None, propertyType={"id": "cA", "type": "Class"})
        peer["properties"][1].update(id="tPeer", name=None, cardinality=None, propertyType={"id": "cPeer", "type": "Class"})
        document["model"]["contents"].append(peer)
    elif case == "incompatible_source_multiplicity":
        source_element(document, "sFocus").update(name=None, cardinality="1")
        source_element(document, "tFocus").update(name="score", cardinality="2")
        peer = copy.deepcopy(source_element(document, "rFocus"))
        peer.update(id="rPeer", name="peerRel")
        peer["properties"][0].update(id="sPeer", name=None, cardinality=None, propertyType={"id": "cA", "type": "Class"})
        peer["properties"][1].update(id="tPeer", name=None, cardinality="1", propertyType={"id": "cPeer", "type": "Class"})
        document["model"]["contents"].append(peer)
    else:
        document = load_json("properties/references")
        source_element(document, "pThird").update(
            propertyType={"id": "dInt", "type": "Class"},
            subsettedProperties=[{"id": "pBase", "type": "Property"}],
        )
        source_element(document, "pChild")["subsettedProperties"] = [{"id": "pBase", "type": "Property"}]
    assert fixture_issues(document) == frozenset()
    return document


@pytest.mark.parametrize("input_policy", [None, *POLICIES], ids=["default", *POLICIES])
@pytest.mark.parametrize("case", [
    "compatible_with_source_role_warning",
    "incompatible_source_multiplicity",
    "mixed_kind_property_reference",
])
def test_datatype_valued_relation_and_mixed_kind_cli_parity(invoke, tmp_path, case, input_policy):
    """Rules: DK-REL-01, DK-REL-10, DK-REL-11, DK-REL-12, DK-PROP-03, DK-INV-01, DK-INV-02, DK-INV-05, DK-LBL-02, DK-DIAG-04, DK-DIAG-05; §15.

    RD-02 Alternative B + Q1-Q7 / Conflicts A-I & #67: Python/CLI parity across
    default and all three input policies for compatible datatype relations with
    source-role warning and qualified data cardinality, incompatible source
    multiplicity, and mixed-kind DK-PROP-03 inclusions.
    """
    document = _rd02_cli_document(case)
    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar"}
    if input_policy is not None:
        options["input_policy"] = input_policy

    if case == "compatible_with_source_role_warning":
        outcome, expected_code, delivered_expected = "completed", 0, True
    elif input_policy == "best-effort":
        outcome, expected_code, delivered_expected = "completed-with-errors", 1, True
    else:
        outcome, expected_code, delivered_expected = "aborted", 3, False

    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    destination, report = cli_dir / "out.ttl", cli_dir / "cli.json"
    process = invoke.cli(source, options=options, workdir=cli_dir,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=python_dir)
    assert process.conversion_started is True
    assert process.returncode == expected_code, process.stderr
    assert invoke.read_outcome(python) == outcome
    assert (invoke.read_ontology(python) is not None) == delivered_expected
    assert (invoke.read_provenance(python) is not None) == delivered_expected
    assert destination.is_file() == delivered_expected
    assert destination.with_name("out.provenance.ttl").is_file() == delivered_expected
    assert not python.diagnostics_exports and not list(python_dir.iterdir())

    exported = _assert_native_json_mirror(invoke, python, python_dir / "python.json")
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert exported.outcome == delivered.outcome == outcome

    expected_fact, expected_severity, expected_source = {
        "compatible_with_source_role_warning": ("unrepresentable_source_role", "WARNING", "sFocus"),
        "incompatible_source_multiplicity": ("incompatible_source_multiplicity", "ERROR", "rFocus"),
        "mixed_kind_property_reference": ("mixed_property_kind_inclusion", "ERROR", "pChild"),
    }[case]
    for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
        assert all(event.code != "INTERNAL_TRANSFORMATION_FAILURE" for event in events)
        assert any(
            event.severity == expected_severity
            and expected_fact in event.facts
            and expected_source in event.identified_sources
            and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
            for event in events
        ), events

    if delivered_expected:
        delivered_graph = load_graph(destination)
        assert_graph_equal(delivered_graph, invoke.read_ontology(python))
        if case == "compatible_with_source_role_warning":
            assert (BASE.tFocus, RDF.type, OWL.DatatypeProperty) in delivered_graph
            assert set(delivered_graph.objects(BASE.tFocus, RDFS.domain)) == {BASE.cA}
            assert set(delivered_graph.objects(BASE.tFocus, RDFS.range)) == {XSD.int}
            assert not any(BASE.sFocus in triple for triple in delivered_graph)
            t_facts = cardinality_facts(delivered_graph, BASE.cA, BASE.tFocus)
            assert [(kind, number) for kind, number, _, _ in t_facts] == [("min", 1)]
            assert_cardinality_qualifiers(delivered_graph, t_facts, XSD.int, predicate=OWL.onDataRange)
            assert (BASE.sPeer, OWL.inverseOf, BASE.tPeer) in delivered_graph
        elif case == "incompatible_source_multiplicity":
            assert not any(BASE.tFocus in triple or BASE.sFocus in triple for triple in delivered_graph)
            assert (BASE.tPeer, RDF.type, OWL.ObjectProperty) in delivered_graph
        else:
            assert (BASE.pThird, RDFS.subPropertyOf, BASE.pBase) in delivered_graph
            assert (BASE.pChild, RDFS.subPropertyOf, BASE.pBase) not in delivered_graph


@pytest.mark.parametrize("input_policy", ["strict", "best-effort"])
def test_datatype_valued_relation_report_failure_takes_precedence(invoke, tmp_path, input_policy):
    """Rules: DK-REL-01, DK-DIAG-04, DK-DIAG-05; §15 exit code 4 precedence.

    RD-02 Alternative B: real diagnostics-report write failure takes exit-4
    precedence over exit 3/1 while preserving console diagnostics, underlying
    outcome, output eligibility, and the compatibility ERROR.
    """
    document = load_json("shared/binary_relation")
    source_element(document, "cB").update(name="int", stereotype="datatype")
    source_element(document, "rFocus")["stereotype"] = "mediation"
    source_element(document, "sFocus").update(name=None, cardinality=None)
    source_element(document, "tFocus").update(name=None, cardinality="1")
    assert fixture_issues(document) == frozenset()
    source = write_input(tmp_path, document)
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "none", "input_policy": input_policy}
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    recover = input_policy == "best-effort"
    assert process.returncode == 4, process.stderr
    assert not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert process.observation.outcome == ("completed-with-errors" if recover else "aborted")
    assert destination.is_file() == recover
    assert any(event.severity == "ERROR" and "incompatible_datatype_relation_stereotype" in event.facts
               and "rFocus" in event.identified_sources for event in process.observation.diagnostics)


def _relation_container_cli_document(case):
    if case == "instantiation_n_ary_valid":
        document = load_json("shared/instantiation")
        third = copy.deepcopy(source_element(document, "tInstantiation"))
        third.update(id="eThird", name="DISCARDED_THIRD_ROLE_SENTINEL", cardinality="49..53")
        source_element(document, "rInstantiation")["properties"].append(third)
        return document
    if case == "instantiation_false":
        document = load_json("shared/instantiation")
        source_element(document, "rInstantiation")["properties"] = False
        return document
    document = load_json("shared/binary_relation")
    c_peer = copy.deepcopy(source_element(document, "cA"))
    c_peer.update(id="cPeer", name="PeerClass")
    peer_rel = copy.deepcopy(source_element(document, "rFocus"))
    peer_rel.update(id="rPeer", name="peerLink", stereotype="material")
    peer_rel["properties"][0].update(id="sPeer", name=None, propertyType={"id": "cA", "type": "Class"})
    peer_rel["properties"][1].update(id="tPeer", name=None, cardinality="1", propertyType={"id": "cPeer", "type": "Class"})
    document["model"]["contents"].extend([c_peer, peer_rel])

    focus = source_element(document, "rFocus")
    if case == "non_instantiation_absent":
        focus.pop("properties", None)
    elif case == "non_instantiation_empty_string":
        focus["properties"] = ""
    elif case == "non_instantiation_n_ary":
        third = copy.deepcopy(source_element(document, "tFocus"))
        third.update(id="eThird", propertyType={"id": "cPeer", "type": "Class"})
        focus["properties"].append(third)
    elif case == "non_instantiation_mixed_entry":
        focus["properties"] = [None, copy.deepcopy(source_element(document, "tFocus"))]
    else:
        raise AssertionError(f"Unlisted CLI relation-container case: {case}")
    return document


@pytest.mark.parametrize("input_policy", [None, *POLICIES], ids=["default", *POLICIES])
@pytest.mark.parametrize("case", [
    "non_instantiation_absent",
    "non_instantiation_empty_string",
    "non_instantiation_n_ary",
    "non_instantiation_mixed_entry",
    "instantiation_false",
    "instantiation_n_ary_valid",
])
def test_relation_properties_container_cli_python_parity(invoke, tmp_path, case, input_policy):
    """Rules: DK-DIAG-03, DK-DIAG-04, DK-DIAG-05, DK-INS-01, DK-INS-02; §3.2, §15. RD-02 Alternative A."""
    document = _relation_container_cli_document(case)
    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar"}
    if input_policy is not None:
        options["input_policy"] = input_policy

    valid = case == "instantiation_n_ary_valid"
    if valid:
        outcome, expected_code, delivered_expected = "completed", 0, True
    elif input_policy == "best-effort":
        outcome, expected_code, delivered_expected = "completed-with-errors", 1, True
    else:
        outcome, expected_code, delivered_expected = "aborted", 3, False

    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    destination, report = cli_dir / "out.ttl", cli_dir / "cli.json"
    process = invoke.cli(source, options=options, workdir=cli_dir,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=python_dir)
    assert process.conversion_started is True
    assert process.returncode == expected_code, process.stderr
    assert invoke.read_outcome(python) == outcome
    assert (invoke.read_ontology(python) is not None) == delivered_expected
    assert (invoke.read_provenance(python) is not None) == delivered_expected
    assert destination.is_file() == delivered_expected
    assert destination.with_name("out.provenance.ttl").is_file() == delivered_expected
    assert not python.diagnostics_exports and not list(python_dir.iterdir())

    exported = _assert_native_json_mirror(invoke, python, python_dir / "python.json")
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert exported.outcome == delivered.outcome == outcome

    if valid:
        for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
            assert not any(event.severity == "ERROR" for event in events), events
            warnings = [event for event in events if event.kind == "discarded_instantiation_data"]
            assert len(warnings) == 1 and warnings[0].severity == "WARNING"
            assert "rInstantiation" in warnings[0].source_ids
        discarded = ("DISCARDED_ASSOCIATION_SENTINEL", "DISCARDED_DESCRIPTION_SENTINEL",
                     "DISCARDED_SOURCE_ROLE_SENTINEL", "DISCARDED_TARGET_ROLE_SENTINEL",
                     "DISCARDED_THIRD_ROLE_SENTINEL", "37..41", "43..47", "49..53")
        assert not any(value in report.read_text(encoding="utf-8") for value in discarded)
    else:
        expected_fact, target_id = {
            "non_instantiation_absent": ("relation_properties_absent", "rFocus"),
            "non_instantiation_empty_string": ("relation_properties_non_array", "rFocus"),
            "non_instantiation_n_ary": ("relation_properties_non_binary", "rFocus"),
            "non_instantiation_mixed_entry": ("relation_properties_malformed_entry", "rFocus"),
            "instantiation_false": ("relation_properties_non_array", "rInstantiation"),
        }[case]
        for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
            assert all(event.code != "INTERNAL_TRANSFORMATION_FAILURE" for event in events)
            assert not any(event.kind == "discarded_instantiation_data" for event in events)
            assert any(
                event.severity == "ERROR"
                and expected_fact in event.facts
                and target_id in event.identified_sources
                and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
                for event in events
            ), events

    if delivered_expected:
        delivered_graph = load_graph(destination)
        assert_graph_equal(delivered_graph, invoke.read_ontology(python))
        if valid:
            assert not list(delivered_graph.subjects(RDF.type, OWL.ObjectProperty))
            assert (BASE.cCategorizer, RDF.type, OWL.Class) in delivered_graph
            assert (BASE.cSpecific, RDF.type, BASE.cCategorizer) in delivered_graph
        elif case == "instantiation_false":
            assert not list(delivered_graph.subjects(RDF.type, OWL.ObjectProperty))
            assert (BASE.cSpecific, RDF.type, BASE.cCategorizer) in delivered_graph
            assert not any(BASE.rInstantiation in triple for triple in delivered_graph)
        else:
            assert {s for s in delivered_graph.subjects(RDF.type, OWL.ObjectProperty)
                    if str(s).startswith(str(BASE))} == {BASE.tPeer, BASE.sPeer}
            for absent in (BASE.rFocus, BASE.sFocus, BASE.tFocus, BASE.eThird):
                assert not any(absent in triple for triple in delivered_graph)


@pytest.mark.parametrize("input_policy", ["strict", "best-effort"])
def test_relation_properties_container_report_failure_takes_precedence(invoke, tmp_path, input_policy):
    """Rules: DK-DIAG-03, DK-DIAG-04, DK-DIAG-05; §15 exit code 4 precedence. RD-02 Alternative A."""
    document = _relation_container_cli_document("non_instantiation_n_ary")
    source = write_input(tmp_path, document)
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "none", "input_policy": input_policy}
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    recover = input_policy == "best-effort"
    assert process.returncode == 4, process.stderr
    assert not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert process.observation.outcome == ("completed-with-errors" if recover else "aborted")
    assert destination.is_file() == recover
    assert any(
        event.severity == "ERROR"
        and "relation_properties_non_binary" in event.facts
        and "rFocus" in event.identified_sources
        and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
        for event in process.observation.diagnostics
    )


def test_relation_properties_container_adds_no_new_cli_or_python_controls(invoke):
    """Rules: DK-DIAG-03; §15 configuration surface boundary. RD-02 Alternative A."""
    surface = invoke.inspect_controls()
    assert set(surface.python) == set(DEFAULTS)
    assert set(surface.cli) == {
        flag for flag, *_ in CONTROLS
    } | {"--console-level", "--diagnostics-file", "-h", "--help", "-o", "--output", "--version"}


def _declaration_container_cli_document(case):
    document = load_json("shared/core_model")
    if case == "root_package_non_object_entry":
        document["model"]["contents"].insert(1, None)
    elif case == "nested_package_missing_type_entry":
        document["model"]["contents"].insert(1, {
            "id": "pNested", "name": "Nested", "description": None,
            "type": "Package", "propertyAssignments": None,
            "contents": [{"id": "uBad", "name": "Bad", "description": None, "propertyAssignments": None}],
        })
    elif case == "root_package_misplaced_property":
        misplaced = copy.deepcopy(source_element(document, "aAge"))
        misplaced.update(id="pMisplaced", name="misplacedAttr")
        document["model"]["contents"].append(misplaced)
    elif case == "root_package_misplaced_literal":
        document["model"]["contents"].append({
            "id": "vMisplaced", "name": "MisplacedLiteral", "description": None,
            "type": "Literal", "propertyAssignments": None,
        })
    elif case == "root_package_unknown_string_type":
        document["model"]["contents"].append({
            "id": "uDiagram", "name": "UNKNOWN_DIAGRAM_SENTINEL", "description": None,
            "type": "Diagram", "propertyAssignments": None,
        })
    elif case == "class_properties_non_array":
        source_element(document, "cOrg")["properties"] = {"id": "notList"}
    elif case == "class_properties_non_property_entry":
        source_element(document, "cPerson")["properties"].insert(
            1, {"id": "fakeProp", "name": "FakeProp", "description": None, "type": "Diagram", "propertyAssignments": None}
        )
    elif case == "non_enum_literals_valid_literal":
        source_element(document, "cOrg")["literals"] = [
            {"id": "vBadLit", "name": "BadLit", "description": None, "type": "Literal", "propertyAssignments": None}
        ]
    elif case == "non_enum_literals_non_array":
        source_element(document, "cOrg")["literals"] = "BAD_LITERALS_SENTINEL"
    else:
        raise AssertionError(f"Unlisted CLI declaration-container case: {case}")
    return document


@pytest.mark.parametrize("input_policy", [None, *POLICIES], ids=["default", *POLICIES])
@pytest.mark.parametrize("case", [
    "root_package_non_object_entry",
    "nested_package_missing_type_entry",
    "root_package_misplaced_property",
    "root_package_misplaced_literal",
    "root_package_unknown_string_type",
    "class_properties_non_array",
    "class_properties_non_property_entry",
    "non_enum_literals_valid_literal",
    "non_enum_literals_non_array",
])
def test_declaration_containers_and_misplaced_entries_cli_python_parity(invoke, tmp_path, case, input_policy):
    """Rules: DK-GEN-06, DK-ATT-01, DK-CLS-11, DK-DIAG-04, DK-DIAG-05; §3.2, §15. RD-02 Alts 1A+2A+3A+4A."""
    document = _declaration_container_cli_document(case)
    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar"}
    if input_policy is not None:
        options["input_policy"] = input_policy

    if case == "root_package_unknown_string_type":
        if input_policy == "strict":
            outcome, expected_code, delivered_expected = "aborted", 3, False
        else:
            outcome, expected_code, delivered_expected = "completed", 0, True
    elif input_policy == "best-effort":
        outcome, expected_code, delivered_expected = "completed-with-errors", 1, True
    else:
        outcome, expected_code, delivered_expected = "aborted", 3, False

    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    destination, report = cli_dir / "out.ttl", cli_dir / "cli.json"
    process = invoke.cli(source, options=options, workdir=cli_dir,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=python_dir)
    assert process.conversion_started is True
    assert process.returncode == expected_code, process.stderr
    assert invoke.read_outcome(python) == outcome
    assert (invoke.read_ontology(python) is not None) == delivered_expected
    assert (invoke.read_provenance(python) is not None) == delivered_expected
    assert destination.is_file() == delivered_expected
    assert destination.with_name("out.provenance.ttl").is_file() == delivered_expected
    assert not python.diagnostics_exports and not list(python_dir.iterdir())

    exported = _assert_native_json_mirror(invoke, python, python_dir / "python.json")
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert exported.outcome == delivered.outcome == outcome

    expected_fact = {
        "root_package_non_object_entry": "package_contents_non_object_entry",
        "nested_package_missing_type_entry": "package_contents_invalid_type",
        "root_package_misplaced_property": "package_contents_misplaced_declaration",
        "root_package_misplaced_literal": "package_contents_misplaced_declaration",
        "root_package_unknown_string_type": None,
        "class_properties_non_array": "class_properties_non_array",
        "class_properties_non_property_entry": "class_properties_invalid_entry",
        "non_enum_literals_valid_literal": "non_enum_literals_disallowed_literal",
        "non_enum_literals_non_array": "non_enum_literals_non_array",
    }[case]
    for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
        assert all(event.code != "INTERNAL_TRANSFORMATION_FAILURE" for event in events)
        if case == "root_package_unknown_string_type":
            expected_sev = "ERROR" if input_policy == "strict" else "WARNING"
            assert any(event.code == "UNKNOWN_INFORMATION" and event.severity == expected_sev for event in events), events
        else:
            assert not any(event.code == "UNKNOWN_INFORMATION" for event in events), events
            assert any(
                event.severity == "ERROR"
                and expected_fact in event.facts
                and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
                for event in events
            ), events

    if delivered_expected:
        delivered_graph = load_graph(destination)
        assert_graph_equal(delivered_graph, invoke.read_ontology(python))
        assert (BASE.cPerson, RDF.type, OWL.Class) in delivered_graph
        assert (BASE.cOrg, RDF.type, OWL.Class) in delivered_graph
        assert (BASE.aAge, RDF.type, OWL.DatatypeProperty) in delivered_graph
        assert (BASE.eTarget, RDF.type, OWL.ObjectProperty) in delivered_graph
        assert not list(delivered_graph.subjects(RDF.type, OWL.NamedIndividual))
        for absent in (BASE.uBad, BASE.pMisplaced, BASE.vMisplaced, BASE.uDiagram, BASE.fakeProp, BASE.vBadLit):
            assert not any(absent in triple for triple in delivered_graph)


@pytest.mark.parametrize("input_policy", ["strict", "best-effort"])
@pytest.mark.parametrize("case,expected_fact", [
    ("root_package_misplaced_property", "package_contents_misplaced_declaration"),
    ("class_properties_non_property_entry", "class_properties_invalid_entry"),
    ("non_enum_literals_valid_literal", "non_enum_literals_disallowed_literal"),
])
def test_declaration_containers_and_misplaced_entries_report_failure_takes_precedence(
        invoke, tmp_path, input_policy, case, expected_fact):
    """Rules: DK-GEN-06, DK-ATT-01, DK-CLS-11, DK-DIAG-04, DK-DIAG-05; §15 exit code 4 precedence. RD-02 Alts 1A+2A+3A+4A."""
    document = _declaration_container_cli_document(case)
    source = write_input(tmp_path, document)
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar", "input_policy": input_policy}
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    recover = input_policy == "best-effort"
    assert process.returncode == 4, process.stderr
    assert not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert process.observation.outcome == ("completed-with-errors" if recover else "aborted")
    assert destination.is_file() == recover
    assert destination.with_name("out.provenance.ttl").is_file() == recover
    assert any(
        event.severity == "ERROR"
        and expected_fact in event.facts
        and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
        for event in process.observation.diagnostics
    ), process.observation.diagnostics


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("bad_language", [
    "", "   ", "123", "en_US", "en--US", "-en", "en-", "en bad", "en@latn", "en\n", "en\r\n",
], ids=[
    "empty", "whitespace", "leading_digit", "underscore", "double_hyphen",
    "leading_hyphen", "trailing_hyphen", "interior_space", "at_sign", "trailing_newline", "trailing_crlf",
])
def test_invalid_language_override_rejected_before_conversion_in_cli_and_python(
        invoke, tmp_path, input_policy, bad_language):
    """Rules: DK-LBL-02, DK-DIAG-01, DK-DIAG-04, DK-DIAG-05; §§3.2, 15. RD-02 simplified lexical rule."""
    source = fixture_path("shared/base_iri")
    cli_dir, python_dir = tmp_path / "cli", tmp_path / "python"
    cli_dir.mkdir()
    python_dir.mkdir()
    destination, report = cli_dir / "out.ttl", cli_dir / "report.json"
    options = {"base_iri": str(BASE), "language": bad_language, "input_policy": input_policy}

    process = invoke.cli(source, options=options, workdir=cli_dir,
                         output_path=destination, diagnostics_path=report)
    assert process.returncode == 2
    assert process.conversion_started is False
    assert process.observation is None
    assert not destination.exists() and not report.exists()
    assert process.stdout or process.stderr

    python = invoke.convert(source, options=options, workdir=python_dir)
    assert python.configuration_error is not None
    assert python.conversion_started is False
    assert python.outcome is None
    assert python.ontology is None
    assert not python.diagnostics_exports and not list(python_dir.iterdir())


@pytest.mark.parametrize("tag", ["qqq", "en-123456789"])
def test_simplified_lexical_language_override_accepted_in_cli_and_python(invoke, tmp_path, tag):
    """Rules: DK-LBL-01, DK-LBL-02; §§3.2, 15. RD-02 simplified lexical rule."""
    source = fixture_path("shared/base_iri")
    cli_dir, python_dir = tmp_path / "cli", tmp_path / "python"
    cli_dir.mkdir()
    python_dir.mkdir()
    destination, report = cli_dir / "out.ttl", cli_dir / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "language": tag, "provenance": "none"}

    process = invoke.cli(source, options=options, workdir=cli_dir,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=python_dir)
    assert process.returncode == 0
    assert invoke.read_outcome(python) == "completed"
    delivered = load_graph(destination)
    assert_graph_equal(delivered, invoke.read_ontology(python))
    assert (BASE.C17, RDFS.label, Literal("Person", lang=tag)) in delivered


def _textual_carrier_cli_document(case):
    document = load_json("shared/source_text")
    for item in source_elements(document):
        for field in ("name", "description"):
            if item.get("id") not in {"cPerson", "rWorks", "projectOne"} and isinstance(item.get(field), str) and item[field]:
                item[field] = {"en": item[field]}
    if case == "project_name_wrong_type":
        document["name"] = 123
    elif case == "class_description_wrong_type":
        source_element(document, "cPerson")["description"] = ["bad"]
    elif case == "class_name_invalid_tag_with_language_override":
        source_element(document, "cPerson")["name"] = {"bad tag": "WrongName", "en": "Person"}
    elif case == "relation_name_invalid_value":
        source_element(document, "rWorks")["name"] = {"en": 42, "pt-BR": "trabalhaEm"}
    elif case == "project_languages_non_array":
        document["languages"] = "en"
    elif case == "project_languages_invalid_entry_with_language_override":
        document["languages"] = ["en", "bad tag"]
    elif case == "project_languages_multi_invalid_entry_no_dk_diag_19":
        document["languages"] = ["en", "pt-BR", 42]
    else:
        raise AssertionError(f"Unlisted CLI textual case: {case}")
    return document


@pytest.mark.parametrize("input_policy", [None, *POLICIES], ids=["default", *POLICIES])
@pytest.mark.parametrize("case", [
    "project_name_wrong_type",
    "class_description_wrong_type",
    "class_name_invalid_tag_with_language_override",
    "relation_name_invalid_value",
    "project_languages_non_array",
    "project_languages_invalid_entry_with_language_override",
    "project_languages_multi_invalid_entry_no_dk_diag_19",
])
def test_textual_and_project_languages_cli_python_parity(invoke, tmp_path, case, input_policy):
    """Rules: DK-LBL-01, DK-LBL-02, DK-GEN-08, DK-IRI-04, DK-IRI-10, DK-DIAG-01, DK-DIAG-04, DK-DIAG-05, DK-DIAG-19; §§3.2, 15. RD-02 Alts 1A+2A."""
    document = _textual_carrier_cli_document(case)
    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar"}
    if input_policy is not None:
        options["input_policy"] = input_policy
    if case in {"class_name_invalid_tag_with_language_override", "project_languages_invalid_entry_with_language_override"}:
        options["language"] = "nl"

    if input_policy == "best-effort":
        outcome, expected_code, delivered_expected = "completed-with-errors", 1, True
    else:
        outcome, expected_code, delivered_expected = "aborted", 3, False

    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    destination, report = cli_dir / "out.ttl", cli_dir / "cli.json"
    process = invoke.cli(source, options=options, workdir=cli_dir,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=python_dir)
    assert process.conversion_started is True
    assert process.returncode == expected_code, process.stderr
    assert invoke.read_outcome(python) == outcome
    assert (invoke.read_ontology(python) is not None) == delivered_expected
    assert (invoke.read_provenance(python) is not None) == delivered_expected
    assert destination.is_file() == delivered_expected
    assert destination.with_name("out.provenance.ttl").is_file() == delivered_expected
    assert not python.diagnostics_exports and not list(python_dir.iterdir())

    exported = _assert_native_json_mirror(invoke, python, python_dir / "python.json")
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert exported.outcome == delivered.outcome == outcome

    expected_fact = {
        "project_name_wrong_type": "malformed_textual_carrier",
        "class_description_wrong_type": "malformed_textual_carrier",
        "class_name_invalid_tag_with_language_override": "invalid_language_string_entry",
        "relation_name_invalid_value": "invalid_language_string_entry",
        "project_languages_non_array": "project_languages_non_array",
        "project_languages_invalid_entry_with_language_override": "project_languages_invalid_entry",
        "project_languages_multi_invalid_entry_no_dk_diag_19": "project_languages_invalid_entry",
    }[case]

    for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
        assert all(event.code != "INTERNAL_TRANSFORMATION_FAILURE" for event in events)
        assert not any(event.code == "UNKNOWN_INFORMATION" for event in events)
        assert not any(event.code == "AMBIGUOUS_PROJECT_LANGUAGE" or event.kind == "ambiguous_language" for event in events)
        assert any(
            event.severity == "ERROR"
            and expected_fact in event.facts
            and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
            for event in events
        ), events

    if delivered_expected:
        delivered_graph = load_graph(destination)
        assert_graph_equal(delivered_graph, invoke.read_ontology(python))
        assert (BASE.cPerson, RDF.type, OWL.Class) in delivered_graph
        if case == "project_name_wrong_type":
            assert not list(delivered_graph.objects(ONTOLOGY, RDFS.label))
        elif case == "class_name_invalid_tag_with_language_override":
            assert set(delivered_graph.objects(BASE.cPerson, RDFS.label)) == {Literal("Person", lang="nl")}
            assert not any("WrongName" in str(term) for triple in delivered_graph for term in triple)
        elif case == "relation_name_invalid_value":
            assert set(delivered_graph.objects(BASE.eTarget, RDFS.label)) == {Literal("trabalhaEm", lang="pt-BR")}
        elif case == "project_languages_invalid_entry_with_language_override":
            assert set(delivered_graph.objects(BASE.cPerson, RDFS.label)) == {Literal("Person", lang="nl")}
        elif case == "project_languages_multi_invalid_entry_no_dk_diag_19":
            assert set(delivered_graph.objects(BASE.cPerson, RDFS.label)) == {Literal("Person")}


@pytest.mark.parametrize("input_policy", ["strict", "best-effort"])
@pytest.mark.parametrize("case,expected_fact", [
    ("class_name_invalid_tag_with_language_override", "invalid_language_string_entry"),
    ("project_languages_non_array", "project_languages_non_array"),
])
def test_textual_and_project_languages_report_failure_takes_precedence(invoke, tmp_path, input_policy, case, expected_fact):
    """Rules: DK-LBL-02, DK-DIAG-04, DK-DIAG-05; §15 exit code 4 precedence. RD-02 Alts 1A+2A."""
    document = _textual_carrier_cli_document(case)
    source = write_input(tmp_path, document)
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar", "input_policy": input_policy}
    if case == "class_name_invalid_tag_with_language_override":
        options["language"] = "nl"

    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    recover = input_policy == "best-effort"
    assert process.returncode == 4, process.stderr
    assert not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert process.observation.outcome == ("completed-with-errors" if recover else "aborted")
    assert destination.is_file() == recover
    assert destination.with_name("out.provenance.ttl").is_file() == recover
    assert any(
        event.severity == "ERROR"
        and expected_fact in event.facts
        and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
        for event in process.observation.diagnostics
    ), process.observation.diagnostics


def _malformed_stereotype_cli_document(case):
    document = load_json("shared/core_model")
    if case == "class_bool":
        malformed = copy.deepcopy(source_element(document, "cOrg"))
        malformed.update(id="cMalformed", name="MalformedClass", stereotype=True)
        document["model"]["contents"].append(malformed)
        return document, "cMalformed"
    if case == "relation_empty":
        source_element(document, "rWorks")["stereotype"] = ""
        return document, "rWorks"
    if case == "attribute_whitespace":
        source_element(document, "aAge")["stereotype"] = " \t "
        return document, "aAge"
    if case == "relation_end_int":
        source_element(document, "eTarget")["stereotype"] = 42
        return document, "eTarget"
    raise AssertionError(f"Unlisted CLI malformed stereotype case: {case}")


@pytest.mark.parametrize("input_policy", [None, *POLICIES], ids=["default", *POLICIES])
@pytest.mark.parametrize("stereotype_policy", ["require-known", "allow-custom"])
@pytest.mark.parametrize("case", ["class_bool", "relation_empty", "attribute_whitespace", "relation_end_int"])
def test_malformed_stereotype_cli_python_parity(invoke, tmp_path, input_policy, stereotype_policy, case):
    """Rules: DK-DIAG-04, DK-DIAG-05, DK-DIAG-06, DK-PROP-06; §§3.2, 15. RD-02 Alt 1C + Sub-option 2A."""
    document, target_id = _malformed_stereotype_cli_document(case)
    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar",
               "stereotype_policy": stereotype_policy}
    if input_policy is not None:
        options["input_policy"] = input_policy

    if input_policy == "best-effort":
        outcome, expected_code, delivered_expected = "completed-with-errors", 1, True
    else:
        outcome, expected_code, delivered_expected = "aborted", 3, False

    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    destination, report = cli_dir / "out.ttl", cli_dir / "cli.json"
    process = invoke.cli(source, options=options, workdir=cli_dir,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=python_dir)
    assert process.conversion_started is True
    assert process.returncode == expected_code, process.stderr
    assert invoke.read_outcome(python) == outcome
    assert (invoke.read_ontology(python) is not None) == delivered_expected
    assert (invoke.read_provenance(python) is not None) == delivered_expected
    assert destination.is_file() == delivered_expected
    assert destination.with_name("out.provenance.ttl").is_file() == delivered_expected
    assert not python.diagnostics_exports and not list(python_dir.iterdir())

    exported = _assert_native_json_mirror(invoke, python, python_dir / "python.json")
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert exported.outcome == delivered.outcome == outcome

    for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
        assert all(event.code != "INTERNAL_TRANSFORMATION_FAILURE" for event in events)
        assert not any(
            event.code in {"MISSING_STEREOTYPE", "UNRECOGNIZED_STEREOTYPE", "UNKNOWN_INFORMATION"}
            for event in events
        )
        assert any(
            event.severity == "ERROR"
            and "malformed_stereotype" in event.facts
            and target_id in event.identified_sources
            and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
            for event in events
        ), events

    if delivered_expected:
        delivered_graph = load_graph(destination)
        assert_graph_equal(delivered_graph, invoke.read_ontology(python))
        assert (BASE.cPerson, RDF.type, OWL.Class) in delivered_graph
        assert (BASE.cOrg, RDF.type, OWL.Class) in delivered_graph
        if case == "class_bool":
            assert not any(BASE.cMalformed in triple for triple in delivered_graph)
        elif case == "relation_empty":
            for absent in (BASE.rWorks, BASE.eSource, BASE.eTarget):
                assert not any(absent in triple for triple in delivered_graph)
        elif case == "attribute_whitespace":
            assert (BASE.aAge, RDF.type, OWL.DatatypeProperty) in delivered_graph
            assert not any("Declared OntoUML property stereotype" in str(obj)
                           for obj in delivered_graph.objects(BASE.aAge, RDFS.comment))
        else:
            assert (BASE.eTarget, RDF.type, OWL.ObjectProperty) in delivered_graph
            assert (BASE.eSource, RDF.type, OWL.ObjectProperty) in delivered_graph
            assert not any("Declared OntoUML property stereotype" in str(obj)
                           for obj in delivered_graph.objects(BASE.eTarget, RDFS.comment))


@pytest.mark.parametrize("input_policy", ["strict", "best-effort"])
@pytest.mark.parametrize("case", ["class_bool", "attribute_whitespace"])
def test_malformed_stereotype_report_failure_takes_precedence(invoke, tmp_path, input_policy, case):
    """Rules: DK-DIAG-04, DK-DIAG-05; §15 exit code 4 precedence. RD-02 Alt 1C + Sub-option 2A."""
    document, target_id = _malformed_stereotype_cli_document(case)
    source = write_input(tmp_path, document)
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar", "input_policy": input_policy}
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    recover = input_policy == "best-effort"
    assert process.returncode == 4, process.stderr
    assert not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert process.observation.outcome == ("completed-with-errors" if recover else "aborted")
    assert destination.is_file() == recover
    assert destination.with_name("out.provenance.ttl").is_file() == recover
    assert any(
        event.severity == "ERROR"
        and "malformed_stereotype" in event.facts
        and target_id in event.identified_sources
        and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
        for event in process.observation.diagnostics
    ), process.observation.diagnostics


def test_malformed_stereotype_adds_no_new_cli_or_python_controls(invoke):
    """Rules: DK-DIAG-05, DK-DIAG-06; §15 configuration surface boundary. RD-02 Alt 1C + Sub-option 2A."""
    surface = invoke.inspect_controls()
    assert set(surface.python) == set(DEFAULTS)
    assert set(surface.cli) == {
        flag for flag, *_ in CONTROLS
    } | {"--console-level", "--diagnostics-file", "-h", "--help", "-o", "--output", "--version"}


def _malformed_boolean_flag_cli_document(case):
    if case == "class_is_abstract":
        document = load_json("shared/core_model")
        source_element(document, "cOrg").update(isAbstract="true", isDerived=True)
        return document, "cOrg"
    if case == "class_is_powertype":
        document = load_json("shared/categorizers")
        source_element(document, "cCategorizer")["isPowertype"] = 1
        source_element(document, "gsFirst")["isComplete"] = True
        return document, "cCategorizer"
    if case == "relation_is_derived":
        document = load_json("shared/core_model")
        source_element(document, "rWorks").update(isAbstract=True, isDerived=1)
        return document, "rWorks"
    if case == "attribute_is_ordered":
        document = load_json("shared/core_model")
        source_element(document, "aAge").update(isOrdered="true", isReadOnly=True)
        return document, "aAge"
    if case == "relation_end_is_read_only":
        document = load_json("shared/core_model")
        source_element(document, "eTarget").update(isReadOnly=0, isOrdered=True)
        return document, "eTarget"
    if case == "class_gs_is_complete":
        document = load_json("classes/generalization_sets")
        source_element(document, "gsMain").update(isComplete="true", isDisjoint=True)
        return document, "gsMain"
    if case == "relation_gs_is_disjoint":
        document = load_json("relations/hierarchy")
        source_element(document, "gsRelations").update(isDisjoint=1, isComplete=True)
        return document, "gsRelations"
    raise AssertionError(f"Unlisted CLI malformed boolean-flag case: {case}")


@pytest.mark.parametrize("input_policy", [None, *POLICIES], ids=["default", *POLICIES])
@pytest.mark.parametrize("case", [
    "class_is_abstract",
    "class_is_powertype",
    "relation_is_derived",
    "attribute_is_ordered",
    "relation_end_is_read_only",
    "class_gs_is_complete",
    "relation_gs_is_disjoint",
])
def test_malformed_boolean_flag_cli_python_parity(invoke, tmp_path, input_policy, case):
    """Rules: DK-DIAG-04, DK-DIAG-05, DK-GEN-05, DK-CLS-01, DK-CLS-06, DK-CLS-07, DK-HO-02, DK-HO-03, DK-PROP-04, DK-PROP-05, DK-REL-01, DK-REL-15, DK-REL-16; §§3.2, 15. RD-02 Alternative 1."""
    document, target_id = _malformed_boolean_flag_cli_document(case)
    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar"}
    if input_policy is not None:
        options["input_policy"] = input_policy

    if input_policy == "best-effort":
        outcome, expected_code, delivered_expected = "completed-with-errors", 1, True
    else:
        outcome, expected_code, delivered_expected = "aborted", 3, False

    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    destination, report = cli_dir / "out.ttl", cli_dir / "cli.json"
    process = invoke.cli(source, options=options, workdir=cli_dir,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=python_dir)
    assert process.conversion_started is True
    assert process.returncode == expected_code, process.stderr
    assert invoke.read_outcome(python) == outcome
    assert (invoke.read_ontology(python) is not None) == delivered_expected
    assert (invoke.read_provenance(python) is not None) == delivered_expected
    assert destination.is_file() == delivered_expected
    assert destination.with_name("out.provenance.ttl").is_file() == delivered_expected
    assert not python.diagnostics_exports and not list(python_dir.iterdir())

    exported = _assert_native_json_mirror(invoke, python, python_dir / "python.json")
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert exported.outcome == delivered.outcome == outcome

    for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
        assert all(event.code != "INTERNAL_TRANSFORMATION_FAILURE" for event in events)
        assert not any(event.code == "UNKNOWN_INFORMATION" for event in events)
        assert any(
            event.severity == "ERROR"
            and "malformed_boolean_flag" in event.facts
            and target_id in event.identified_sources
            and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
            for event in events
        ), events

    if delivered_expected:
        delivered_graph = load_graph(destination)
        assert_graph_equal(delivered_graph, invoke.read_ontology(python))
        if case == "class_is_abstract":
            assert (BASE.cOrg, RDF.type, OWL.Class) in delivered_graph
            assert any(d.kind == "derived_status" and "cOrg" in d.identified_sources
                       for d in process.observation.diagnostics)
            assert not any(d.kind == "abstractness" and "cOrg" in d.identified_sources
                           for d in process.observation.diagnostics)
        elif case == "class_is_powertype":
            assert set(delivered_graph.subjects(RDF.type, BASE.cCategorizer)) == {BASE.cOne, BASE.cTwo}
        elif case == "relation_is_derived":
            assert (BASE.eTarget, RDF.type, OWL.ObjectProperty) in delivered_graph
            assert any(d.kind == "abstractness" and "rWorks" in d.identified_sources
                       for d in process.observation.diagnostics)
            assert not any(d.kind == "derived_status" and "rWorks" in d.identified_sources
                           for d in process.observation.diagnostics)
        elif case == "attribute_is_ordered":
            assert (BASE.aAge, RDF.type, OWL.DatatypeProperty) in delivered_graph
            assert not any(d.kind == "ordering" and "aAge" in d.identified_sources
                           for d in process.observation.diagnostics)
        elif case == "relation_end_is_read_only":
            assert (BASE.eTarget, RDF.type, OWL.ObjectProperty) in delivered_graph
            assert any(d.kind == "ordering" and "eTarget" in d.identified_sources
                       for d in process.observation.diagnostics)
        elif case == "class_gs_is_complete":
            assert not list(delivered_graph.triples((None, OWL.unionOf, None)))
            assert (BASE.cB, OWL.disjointWith, BASE.cC) in delivered_graph or (BASE.cC, OWL.disjointWith, BASE.cB) in delivered_graph
        else:
            assert not list(delivered_graph.triples((None, OWL.propertyDisjointWith, None)))
            assert any(d.kind == "relation_set_completeness" and "gsRelations" in d.identified_sources
                       for d in process.observation.diagnostics)


@pytest.mark.parametrize("input_policy", ["strict", "best-effort"])
@pytest.mark.parametrize("case", ["class_is_powertype", "attribute_is_ordered"])
def test_malformed_boolean_flag_report_failure_takes_precedence(invoke, tmp_path, input_policy, case):
    """Rules: DK-DIAG-04, DK-DIAG-05; §15 exit code 4 precedence. RD-02 Alternative 1."""
    document, target_id = _malformed_boolean_flag_cli_document(case)
    source = write_input(tmp_path, document)
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar", "input_policy": input_policy}
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    recover = input_policy == "best-effort"
    assert process.returncode == 4, process.stderr
    assert not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert process.observation.outcome == ("completed-with-errors" if recover else "aborted")
    assert destination.is_file() == recover
    assert destination.with_name("out.provenance.ttl").is_file() == recover
    assert any(
        event.severity == "ERROR"
        and "malformed_boolean_flag" in event.facts
        and target_id in event.identified_sources
        and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
        for event in process.observation.diagnostics
    ), process.observation.diagnostics


def test_malformed_boolean_flag_adds_no_new_cli_or_python_controls(invoke):
    """Rules: DK-DIAG-05; §15 configuration surface boundary. RD-02 Alternative 1."""
    surface = invoke.inspect_controls()
    assert set(surface.python) == set(DEFAULTS)
    assert set(surface.cli) == {
        flag for flag, *_ in CONTROLS
    } | {"--console-level", "--diagnostics-file", "-h", "--help", "-o", "--output", "--version"}


def _malformed_class_order_cli_document(case):
    if case == "ordinary_class_int":
        document = load_json("shared/core_model")
        source_element(document, "cOrg").update(description="Org desc", isAbstract=True, order=2)
        return document, "cOrg"
    if case == "primitive_datatype_bool":
        document = load_json("classes/enumerations")
        owner = source_element(document, "cOwner")
        owner["properties"] = None
        target = source_element(document, "eStatus")
        target.update(stereotype="datatype", name="int", properties=None, literals=None, order=True)
        document["model"]["contents"] = [owner, target]
        return document, "eStatus"
    raise AssertionError(f"Unlisted CLI malformed Class.order case: {case}")


@pytest.mark.parametrize("input_policy", [None, *POLICIES], ids=["default", *POLICIES])
@pytest.mark.parametrize("case", ["ordinary_class_int", "primitive_datatype_bool"])
def test_malformed_class_order_cli_python_parity(invoke, tmp_path, input_policy, case):
    """Rules: DK-CLS-01, DK-CLS-05, DK-DIAG-04, DK-DIAG-05; §§3.2, 15. RD-02 V4 + R1."""
    document, target_id = _malformed_class_order_cli_document(case)
    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar"}
    if input_policy is not None:
        options["input_policy"] = input_policy

    if input_policy == "best-effort":
        outcome, expected_code, delivered_expected = "completed-with-errors", 1, True
    else:
        outcome, expected_code, delivered_expected = "aborted", 3, False

    python_dir, cli_dir = tmp_path / "python", tmp_path / "cli"
    python_dir.mkdir()
    cli_dir.mkdir()
    destination, report = cli_dir / "out.ttl", cli_dir / "cli.json"
    process = invoke.cli(source, options=options, workdir=cli_dir,
                         output_path=destination, diagnostics_path=report)
    python = invoke.convert(source, options=options, workdir=python_dir)
    assert process.conversion_started is True
    assert process.returncode == expected_code, process.stderr
    assert invoke.read_outcome(python) == outcome
    assert (invoke.read_ontology(python) is not None) == delivered_expected
    assert (invoke.read_provenance(python) is not None) == delivered_expected
    assert destination.is_file() == delivered_expected
    assert destination.with_name("out.provenance.ttl").is_file() == delivered_expected
    assert not python.diagnostics_exports and not list(python_dir.iterdir())

    exported = _assert_native_json_mirror(invoke, python, python_dir / "python.json")
    delivered = _assert_cli_json_and_console(invoke, process, report)
    assert exported.outcome == delivered.outcome == outcome

    for events in (invoke.read_diagnostics(python), process.observation.diagnostics):
        assert all(event.code != "INTERNAL_TRANSFORMATION_FAILURE" for event in events)
        assert not any(event.code == "UNKNOWN_INFORMATION" for event in events)
        assert any(
            event.severity == "ERROR"
            and "malformed_class_order" in event.facts
            and target_id in event.identified_sources
            and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
            for event in events
        ), events

    if delivered_expected:
        delivered_graph = load_graph(destination)
        assert_graph_equal(delivered_graph, invoke.read_ontology(python))
        if case == "ordinary_class_int":
            assert (BASE.cOrg, RDF.type, OWL.Class) in delivered_graph
            assert (BASE.cOrg, DCTERMS.description, Literal("Org desc")) in delivered_graph
            assert (BASE.cOrg, RDFS.comment, Literal("Org desc")) not in delivered_graph
            assert (DCTERMS.description, RDF.type, OWL.AnnotationProperty) in delivered_graph
            comments = set(delivered_graph.objects(BASE.cOrg, RDFS.comment))
            assert not any(str(comment).startswith("OntoUML classifier order:") for comment in comments)
            assert any(d.kind == "abstractness" and "cOrg" in d.identified_sources
                       for d in process.observation.diagnostics)
        else:
            assert (BASE.cOwner, RDF.type, OWL.Class) in delivered_graph
            assert not any(BASE.eStatus in triple for triple in delivered_graph)


@pytest.mark.parametrize("input_policy", ["strict", "best-effort"])
def test_malformed_class_order_report_failure_takes_precedence(invoke, tmp_path, input_policy):
    """Rules: DK-CLS-05, DK-DIAG-04, DK-DIAG-05; §15 exit code 4 precedence. RD-02 V4 + R1."""
    document, target_id = _malformed_class_order_cli_document("ordinary_class_int")
    source = write_input(tmp_path, document)
    blocker = tmp_path / "regular-file"
    blocker.write_bytes(b"Not a directory")
    destination, report = tmp_path / "out.ttl", blocker / "report.json"
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar", "input_policy": input_policy}
    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report)
    recover = input_policy == "best-effort"
    assert process.returncode == 4, process.stderr
    assert not report.exists()
    assert any(diagnostics_report_write_error(event, report, error)
               for error in process.execution_trace["report_io_errors"] for event in process.console)
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    assert console_covers_diagnostic_records(process.console, converted.events)
    assert process.observation.outcome == ("completed-with-errors" if recover else "aborted")
    assert destination.is_file() == recover
    assert destination.with_name("out.provenance.ttl").is_file() == recover
    assert any(
        event.severity == "ERROR"
        and "malformed_class_order" in event.facts
        and target_id in event.identified_sources
        and event.code and event.code not in STABLE_DIAGNOSTIC_CODES
        for event in process.observation.diagnostics
    ), process.observation.diagnostics


def test_malformed_class_order_adds_no_new_cli_or_python_controls(invoke):
    """Rules: DK-CLS-05, DK-DIAG-05; §15 configuration surface boundary. RD-02 V4 + R1."""
    surface = invoke.inspect_controls()
    assert set(surface.python) == set(DEFAULTS)
    assert set(surface.cli) == {
        flag for flag, *_ in CONTROLS
    } | {"--console-level", "--diagnostics-file", "-h", "--help", "-o", "--output", "--version"}


def _normalize_diagnostic_records_for_run(events, run_dir):
    token = str(run_dir)
    normalized = []
    for severity, code, message, effect, sources, iri in events:
        norm_sources = tuple((path.replace(token, "<RUN_DIR>"), identifier, element_type)
                             for path, identifier, element_type in sources)
        normalized.append((severity, code, message.replace(token, "<RUN_DIR>"),
                           effect.replace(token, "<RUN_DIR>"), norm_sources, iri))
    return tuple(normalized)


def _normalize_report_payload_for_run(payload, run_dir):
    token = str(run_dir)
    normalized = copy.deepcopy(payload)
    for event in normalized["diagnostics"]:
        event["message"] = event["message"].replace(token, "<RUN_DIR>")
        event["effect"] = event["effect"].replace(token, "<RUN_DIR>")
        for source in event["sources"]:
            source["path"] = source["path"].replace(token, "<RUN_DIR>")
    return normalized


def _normalize_sidecar_for_comparison(graph, ontology_path):
    spdx_hex = sha256(ontology_path.read_bytes()).hexdigest()
    activities = set(graph.subjects(RDF.type, PROV.Activity))
    assert len(activities) == 1, activities
    activity = next(iter(activities))
    timestamps = set(graph.objects(activity, PROV.endedAtTime))
    assert len(timestamps) == 1 and all(
        isinstance(ts, Literal) and ts.datatype == XSD.dateTime for ts in timestamps
    ), timestamps
    outputs = {
        entity for entity in graph.subjects(DCTERMS.isFormatOf, None)
        if (entity, RDF.type, PROV.Entity) in graph
        and (entity, DCTERMS.format, Literal("text/turtle")) in graph
    }
    assert len(outputs) == 1, outputs
    output = next(iter(outputs))
    assert not list(graph.triples((None, PROV.atLocation, None))), (
        list(graph.triples((None, PROV.atLocation, None)))
    )
    checksum_nodes = [
        node for node in graph.objects(output, SPDX.checksum)
        if (node, SPDX.algorithm, SPDX.checksumAlgorithm_sha256) in graph
    ]
    assert checksum_nodes
    for node in checksum_nodes:
        assert {str(value).lower() for value in graph.objects(node, SPDX.checksumValue)} == {spdx_hex}

    norm_activity = URIRef("urn:DirectKG:test:activity")
    norm_ts = Literal("1970-01-01T00:00:00Z", datatype=XSD.dateTime)
    norm_digest = Literal("0" * 64, datatype=XSD.hexBinary)
    checksum_set = set(checksum_nodes)
    normalized = Graph()
    for subject, predicate, obj in graph:
        if subject == activity and predicate == PROV.endedAtTime:
            obj = norm_ts
        if subject in checksum_set and predicate == SPDX.checksumValue:
            obj = norm_digest
        if subject == activity:
            subject = norm_activity
        if obj == activity:
            obj = norm_activity
        normalized.add((subject, predicate, obj))
    return normalized


def _configure_console_isolation_scenario(scenario, workdir, *, console_level="info"):
    document = load_json("shared/binary_relation" if scenario == "partial_recovered" else "shared/base_iri")
    options = {
        "base_iri": str(BASE),
        "iri_strategy": "id",
        "provenance": "sidecar",
        "console_level": console_level,
    }
    destination = workdir / "out.ttl"
    sidecar = workdir / "out.provenance.ttl"
    report_path = workdir / "report.json"
    extra_faults = ()

    if scenario == "warning_completed":
        options.pop("base_iri")
        source_element(document, "C17")["isAbstract"] = True
        expected = ("completed", 0, True, True)
    elif scenario == "partial_recovered":
        source_element(document, "tFocus")["propertyType"] = None
        options["input_policy"] = "best-effort"
        expected = ("completed-with-errors", 1, True, True)
    elif scenario == "duplicate_abort":
        document["model"]["contents"].append(copy.deepcopy(source_element(document, "C17")))
        expected = ("aborted", 3, False, False)
    elif scenario == "sidecar_failure":
        extra_faults = (Fault("sidecar", "unexpected", sidecar),)
        expected = ("completed", 5, True, False)
    elif scenario == "ontology_failure":
        extra_faults = (Fault("ontology", "serialize", destination),)
        expected = ("completed", 6, False, False)
    elif scenario == "diagnostics_failure":
        extra_faults = (Fault("diagnostics", "write", report_path),)
        expected = ("completed", 4, True, True)
    else:
        raise AssertionError(f"Unknown scenario: {scenario}")
    return document, options, destination, sidecar, report_path, extra_faults, expected


def _assert_cli_console_isolation_against_baseline(
        invoke, tmp_path, stream, operation, scenario, *, console_level="info", expect_fault_triggered=True):
    baseline_dir = tmp_path / "baseline"
    faulted_dir = tmp_path / "faulted"
    baseline_dir.mkdir()
    faulted_dir.mkdir()

    document, base_options, base_dest, base_sidecar, base_report, base_extra, expected = (
        _configure_console_isolation_scenario(scenario, baseline_dir, console_level=console_level)
    )
    _, fault_options, fault_dest, fault_sidecar, fault_report, fault_extra, _ = (
        _configure_console_isolation_scenario(scenario, faulted_dir, console_level=console_level)
    )
    expected_outcome, expected_code, expect_ontology, expect_sidecar = expected
    source = write_input(tmp_path, document)

    baseline = invoke.cli(source, options=base_options, workdir=baseline_dir,
                          output_path=base_dest, diagnostics_path=base_report, faults=base_extra)
    assert baseline.conversion_started is True
    assert baseline.execution_trace["console_io_errors"] == []
    assert baseline.returncode == expected_code, (baseline.stdout, baseline.stderr, baseline.execution_trace)

    faults = (Fault(stream, operation),) + fault_extra
    process = invoke.cli(source, options=fault_options, workdir=faulted_dir,
                         output_path=fault_dest, diagnostics_path=fault_report, faults=faults)
    assert process.conversion_started is True
    if expect_fault_triggered:
        expected_error_type = (
            "UnicodeEncodeError" if operation == "encode"
            else "RuntimeError" if operation.endswith("_unexpected")
            else "OSError"
        )
        assert any(
            item["stream"] == stream
            and item["operation"] == operation
            and item["error_type"] == expected_error_type
            for item in process.execution_trace["console_io_errors"]
        ), (stream, operation, process.execution_trace["console_io_errors"])
    else:
        assert process.execution_trace["console_io_errors"] == []

    if stream == "stdout" and not operation.endswith("_unexpected"):
        assert b"Traceback" not in process.stderr
    assert process.returncode == baseline.returncode == expected_code, (
        process.stdout, process.stderr, process.execution_trace
    )

    base_converted, base_native = invoke.cli_report_content(baseline)
    converted, native = invoke.cli_report_content(process)
    assert converted.outcome == native.outcome == base_converted.outcome == base_native.outcome == expected_outcome
    assert diagnostic_record_counts(converted.events) == diagnostic_record_counts(base_converted.events)
    assert diagnostic_record_counts(
        _normalize_diagnostic_records_for_run(native.events, faulted_dir)
    ) == diagnostic_record_counts(
        _normalize_diagnostic_records_for_run(base_native.events, baseline_dir)
    )

    assert fault_dest.is_file() == base_dest.is_file() == expect_ontology
    assert fault_sidecar.is_file() == base_sidecar.is_file() == expect_sidecar
    if expect_ontology:
        assert_graph_equal(load_graph(fault_dest), load_graph(base_dest))
    if expect_sidecar:
        assert_graph_equal(
            _normalize_sidecar_for_comparison(load_graph(fault_sidecar), fault_dest),
            _normalize_sidecar_for_comparison(load_graph(base_sidecar), base_dest),
        )

    assert str(base_report) in baseline.execution_trace["diagnostics_exports"]
    assert str(fault_report) in process.execution_trace["diagnostics_exports"]
    if scenario != "diagnostics_failure":
        assert base_report.is_file() and fault_report.is_file()
        base_payload = json.loads(base_report.read_bytes())
        fault_payload = json.loads(fault_report.read_bytes())
        assert _cli_json_report_contract(fault_payload) == (
            native.outcome, diagnostic_record_counts(native.events)
        )
        assert _normalize_report_payload_for_run(fault_payload, faulted_dir) == (
            _normalize_report_payload_for_run(base_payload, baseline_dir)
        )
    else:
        assert not base_report.exists() and not fault_report.exists()
        assert len(process.execution_trace["report_io_errors"]) == len(baseline.execution_trace["report_io_errors"]) > 0
        assert [
            (err["errno"], err["destination"].replace(str(faulted_dir), "<RUN_DIR>"))
            for err in process.execution_trace["report_io_errors"]
        ] == [
            (err["errno"], err["destination"].replace(str(baseline_dir), "<RUN_DIR>"))
            for err in baseline.execution_trace["report_io_errors"]
        ]


@pytest.mark.parametrize("stream", ["stderr", "stdout"])
@pytest.mark.parametrize("operation", ["write", "encode", "flush"])
@pytest.mark.parametrize("scenario", [
    "warning_completed",
    "partial_recovered",
    "duplicate_abort",
    "sidecar_failure",
    "ontology_failure",
    "diagnostics_failure",
])
def test_cli_console_only_failures_never_alter_outcome_export_files_or_exit_code(
        invoke, tmp_path, stream, operation, scenario):
    """Rules: DK-DIAG-01, DK-DIAG-04, DK-DIAG-05, DK-GEN-10; §15 console-only failure isolation.

    RD-04 Decision 2 (Q1-A, ade0de86886c9da316dfbcf2ea5e6d4a3a3447cc) and C8:
    stdout/stderr write, encode, or flush failures alone must genuinely exercise
    the target stream operation and preserve transformation outcome, collected
    diagnostics, delivered artifact semantics, requested --diagnostics-file
    export attempt, and CLI exit code relative to an equivalent no-fault run.
    """
    _assert_cli_console_isolation_against_baseline(invoke, tmp_path, stream, operation, scenario)


@pytest.mark.parametrize("stream", ["stderr", "stdout"])
@pytest.mark.parametrize("operation", ["write_unexpected", "flush_unexpected"])
@pytest.mark.parametrize("scenario", [
    "warning_completed",
    "partial_recovered",
    "duplicate_abort",
    "sidecar_failure",
    "ontology_failure",
    "diagnostics_failure",
])
def test_cli_console_unexpected_runtime_errors_never_alter_outcome_export_files_or_exit_code(
        invoke, tmp_path, stream, operation, scenario):
    """Rules: DK-DIAG-01, DK-DIAG-04, DK-DIAG-05, DK-GEN-10; §15 console-only failure isolation (C8).

    Representative unexpected RuntimeError exceptions arising solely from
    stdout/stderr write or flush operations must not alter the transformation
    outcome, collected diagnostics, delivered artifact semantics, requested
    --diagnostics-file export attempt, or CLI exit code (0-6).
    """
    _assert_cli_console_isolation_against_baseline(invoke, tmp_path, stream, operation, scenario)


@pytest.mark.parametrize("case_kind,stream,operation,exercised", [
    ("pre_conversion_reject", "stderr", "write", True),
    ("pre_conversion_reject", "stderr", "encode", True),
    ("pre_conversion_reject", "stderr", "flush", True),
    ("pre_conversion_reject", "stderr", "write_unexpected", True),
    ("pre_conversion_reject", "stderr", "flush_unexpected", True),
    ("pre_conversion_reject", "stdout", "write", False),
    ("filtered_clean_stderr", "stderr", "write", False),
    ("filtered_clean_stderr", "stdout", "write", True),
    ("filtered_clean_stderr", "stdout", "encode", True),
    ("filtered_clean_stderr", "stdout", "flush", True),
    ("filtered_clean_stderr", "stdout", "write_unexpected", True),
    ("filtered_clean_stderr", "stdout", "flush_unexpected", True),
], ids=[
    "pre_conversion_reject-stderr-write",
    "pre_conversion_reject-stderr-encode",
    "pre_conversion_reject-stderr-flush",
    "pre_conversion_reject-stderr-write_unexpected",
    "pre_conversion_reject-stderr-flush_unexpected",
    "pre_conversion_reject-stdout-write-unexercised",
    "filtered_clean_stderr-stderr-write-unexercised",
    "filtered_clean_stderr-stdout-write",
    "filtered_clean_stderr-stdout-encode",
    "filtered_clean_stderr-stdout-flush",
    "filtered_clean_stderr-stdout-write_unexpected",
    "filtered_clean_stderr-stdout-flush_unexpected",
])
def test_cli_console_failure_isolation_distinguishes_exercised_and_unexercised_streams(
        invoke, tmp_path, case_kind, stream, operation, exercised):
    """Rules: DK-DIAG-04, DK-DIAG-05; §15 console-only failure isolation and exit codes 0/2 (C8).

    Distinguishes streams that genuinely occur (stderr on exit-2 rejection;
    stdout on console-filtered completion) from unexercised streams (stdout on
    exit-2 rejection; stderr when --console-level error hides all warnings/info).
    """
    if case_kind == "filtered_clean_stderr":
        _assert_cli_console_isolation_against_baseline(
            invoke, tmp_path, stream, operation, "warning_completed",
            console_level="error", expect_fault_triggered=exercised,
        )
        return

    baseline_dir = tmp_path / "baseline"
    faulted_dir = tmp_path / "faulted"
    baseline_dir.mkdir()
    faulted_dir.mkdir()
    source = fixture_path("shared/base_iri")
    options = {"base_iri": "relative/base", "provenance": "none"}

    baseline = invoke.cli(source, options=options, workdir=baseline_dir,
                          output_path=baseline_dir / "out.ttl", diagnostics_path=baseline_dir / "report.json")
    assert baseline.returncode == 2
    assert baseline.conversion_started is False and baseline.observation is None
    assert baseline.execution_trace["console_io_errors"] == []

    process = invoke.cli(source, options=options, workdir=faulted_dir,
                         output_path=faulted_dir / "out.ttl", diagnostics_path=faulted_dir / "report.json",
                         faults=(Fault(stream, operation),))
    assert process.conversion_started is False and process.observation is None
    if exercised:
        expected_error_type = (
            "UnicodeEncodeError" if operation == "encode"
            else "RuntimeError" if operation.endswith("_unexpected")
            else "OSError"
        )
        assert any(
            item["stream"] == stream
            and item["operation"] == operation
            and item["error_type"] == expected_error_type
            for item in process.execution_trace["console_io_errors"]
        ), process.execution_trace["console_io_errors"]
    else:
        assert process.execution_trace["console_io_errors"] == []
        assert process.stderr == baseline.stderr
        assert process.stdout == baseline.stdout == b""

    assert process.returncode == baseline.returncode == 2, (
        process.stdout, process.stderr, process.execution_trace
    )
    assert not (faulted_dir / "out.ttl").exists() and not (faulted_dir / "report.json").exists()


@pytest.mark.parametrize("provenance", ["embedded", "none"])
@pytest.mark.parametrize("alias_kind", ["direct", "symlink", "pre_existing_symlink"])
def test_cli_diagnostics_file_allows_sidecar_name_when_sidecar_inactive(
        invoke, tmp_path, provenance, alias_kind):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05; §15. RD-04 Decision 2 (Q2-A)."""
    source = fixture_path("shared/core_model")
    destination = tmp_path / "model.ttl"
    sidecar_path = tmp_path / "model.provenance.ttl"
    if alias_kind == "direct":
        report_path = sidecar_path
    else:
        if alias_kind == "pre_existing_symlink":
            sidecar_path.write_bytes(b"PRE_EXISTING_UNRELATED_FILE\n")
        report_path = tmp_path / "diag.json"
        report_path.symlink_to(sidecar_path)
    process = invoke.cli(
        source, options={"base_iri": str(BASE), "iri_strategy": "id", "provenance": provenance},
        workdir=tmp_path, output_path=destination, diagnostics_path=report_path,
    )
    assert process.returncode == 0, process.stderr
    assert process.conversion_started is True
    assert process.observation.outcome == "completed"
    assert destination.is_file() and (BASE.cPerson, RDF.type, OWL.Class) in load_graph(destination)
    assert sidecar_path.is_file()
    payload = json.loads(sidecar_path.read_bytes())
    assert _cli_json_report_contract(payload)[0] == "completed"


@pytest.mark.parametrize("provenance,target_kind", [
    ("embedded", "output"),
    ("sidecar", "output"),
    ("sidecar", "sidecar"),
])
@pytest.mark.parametrize("carrier", ["direct", "dot_segment", "symlink"])
def test_cli_invocation_time_diagnostics_aliasing_rejected_before_conversion(
        invoke, tmp_path, provenance, target_kind, carrier):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05; §15 exit code 2. RD-04 Decision 2 (Q2-A)."""
    destination = tmp_path / "model.ttl"
    sidecar = tmp_path / "model.provenance.ttl"
    target = destination if target_kind == "output" else sidecar
    if carrier == "direct":
        report_path = target
    elif carrier == "dot_segment":
        sub = tmp_path / "sub"
        sub.mkdir()
        report_path = sub / ".." / target.name
    else:
        report_path = tmp_path / "diag_alias.json"
        report_path.symlink_to(target)

    process = invoke.cli(
        fixture_path("shared/base_iri"),
        options={"base_iri": str(BASE), "provenance": provenance},
        workdir=tmp_path, output_path=destination, diagnostics_path=report_path,
    )
    assert process.returncode == 2
    assert process.conversion_started is False
    assert process.observation is None
    assert not destination.exists() and not sidecar.exists()
    assert not target.exists()
    assert process.stdout or process.stderr


@pytest.mark.parametrize("target_kind", ["output", "sidecar"])
@pytest.mark.parametrize("scenario", ["aborted_conversion", "blocked_delivery"])
def test_cli_export_time_late_diagnostics_aliasing_falls_back_to_exit_four(
        invoke, tmp_path, target_kind, scenario):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05; §15. C13 Alternative B, persistent identity and T1."""
    _assert_cli_persistent_report_alias(invoke, tmp_path, target_kind, scenario, "symlink")


@pytest.mark.parametrize("target_kind", ["output", "sidecar"])
@pytest.mark.parametrize("scenario", ["aborted_conversion", "blocked_delivery"])
@pytest.mark.parametrize("carrier", ["hardlink", "nonexistent"])
def test_cli_export_time_persistent_report_alias(invoke, tmp_path, target_kind, scenario, carrier):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05; §15. C13 Alternative B, existing and absent protected destinations."""
    _assert_cli_persistent_report_alias(invoke, tmp_path, target_kind, scenario, carrier)


@pytest.mark.parametrize("provenance", ["none", "embedded"])
def test_cli_inactive_sidecar_name_does_not_exempt_main_protection(invoke, tmp_path, provenance):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05; §15. C13 Alternative B, inactive sidecar name independently aliasing main."""
    _assert_cli_persistent_report_alias(invoke, tmp_path, "output", "aborted_conversion", "hardlink",
                                        provenance=provenance, inactive_sidecar=True)


def _assert_retained_symlink_target(link, expected):
    """Check the intended absolute destination entry, even if it is absent."""
    assert link.is_symlink()
    observed = link.readlink()
    assert observed.is_absolute()
    # Windows readlink() may return an extended-length spelling for the
    # same path. Compare the existing parent directories' identity and the
    # final entry name, without requiring the nonexistent target to stat.
    assert observed.name == expected.name
    assert observed.parent.samefile(expected.parent)


def test_retained_symlink_target_requires_intended_absent_destination(tmp_path):
    """Rules: DK-DIAG-04; §15. C13 Alternative B; harness only, no CLI invocation."""
    expected = tmp_path / "report.json"
    other_parent = tmp_path / "other"
    other_parent.mkdir()
    for index, observed in enumerate((expected, tmp_path / "other.json", other_parent / expected.name)):
        link = tmp_path / f"alias-{index}.ttl"
        link.symlink_to(observed)
        assert link.is_symlink() and not link.exists() and not expected.exists()
        assert not observed.exists()
        if observed == expected:
            _assert_retained_symlink_target(link, expected)
        else:
            with pytest.raises(AssertionError):
                _assert_retained_symlink_target(link, expected)


def _assert_cli_persistent_report_alias(invoke, tmp_path, target_kind, scenario, carrier,
                                        *, provenance=None, inactive_sidecar=False):
    document = load_json("shared/base_iri")
    options = {"base_iri": str(BASE), "iri_strategy": "id",
               "provenance": provenance or ("sidecar" if target_kind == "sidecar" else "none"),
               "console_level": "info"}
    faults = ()
    if scenario == "aborted_conversion":
        document["model"]["contents"][0]["unknownStrictField"] = True
        options["input_policy"] = "strict"
        expected_outcome = "aborted"
    else:
        expected_outcome = "completed"
        faults = (Fault("sidecar", "encode") if target_kind == "sidecar" else Fault("ontology", "serialize"),)

    source = write_input(tmp_path, document)
    destination = tmp_path / "model.ttl"
    sidecar = tmp_path / "model.provenance.ttl"
    actual_report = sidecar if inactive_sidecar else tmp_path / "report.json"
    target = destination if target_kind == "output" else sidecar
    retained = b"RETAINED_EXISTING_CONTENT\n"
    if carrier != "nonexistent":
        actual_report.write_bytes(retained)
    if carrier == "hardlink":
        target.hardlink_to(actual_report)
    else:
        target.symlink_to(actual_report)
    if carrier == "nonexistent":
        assert not target.exists() and not actual_report.exists()
    else:
        assert target.samefile(actual_report)

    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=actual_report, faults=faults)
    assert process.conversion_started is True
    assert process.returncode == 4, (process.stdout, process.stderr)
    if carrier == "nonexistent":
        assert not actual_report.exists() and not target.exists()
        _assert_retained_symlink_target(target, actual_report)
    else:
        assert actual_report.read_bytes() == target.read_bytes() == retained
        assert target.samefile(actual_report)
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome == expected_outcome
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(delivered.events)
    expected_error = ("UNKNOWN_INFORMATION" if scenario == "aborted_conversion" else
                      "SIDECAR_DELIVERY" if target_kind == "sidecar" else "ONTOLOGY_DELIVERY")
    assert any(severity == "ERROR" and code == expected_error for severity, code, *_ in delivered.events)
    assert console_covers_diagnostic_records(process.console, delivered.events)
    assert any(diagnostics_delivery_error(event, actual_report, alias=True, artifact=target,
                                          artifact_kind=target_kind)
               for event in process.console)
    if target_kind == "sidecar" and scenario == "blocked_delivery":
        assert destination.is_file() and (BASE.C17, RDF.type, OWL.Class) in load_graph(destination)
    elif target_kind == "sidecar":
        assert not destination.exists()
    elif not inactive_sidecar:
        assert not sidecar.exists()


@pytest.mark.parametrize("target_kind", ["output", "sidecar"])
@pytest.mark.parametrize("carrier", ["hardlink", "symlink"])
def test_cli_replacement_separates_report_and_artifact_destinations(invoke, tmp_path, target_kind, carrier):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05; §15. C13 Alternative B, successful replacement separates identity."""
    destination = tmp_path / "model.ttl"
    sidecar = tmp_path / "model.provenance.ttl"
    report = tmp_path / "report.json"
    report.write_bytes(b"PREVIOUS_CONTENT\n")
    artifact = destination if target_kind == "output" else sidecar
    if carrier == "hardlink":
        artifact.hardlink_to(report)
    else:
        artifact.symlink_to(report)
    assert artifact.samefile(report)
    process = invoke.cli(fixture_path("shared/base_iri"),
                         options={"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar"},
                         workdir=tmp_path, output_path=destination, diagnostics_path=report)
    assert process.conversion_started is True
    assert process.returncode == 0, (process.stdout, process.stderr)
    assert not artifact.samefile(report)
    assert (BASE.C17, RDF.type, OWL.Class) in load_graph(destination)
    assert len(load_graph(sidecar)) > 0
    converted, delivered = invoke.cli_report_content(process)
    assert converted.outcome == delivered.outcome == "completed"
    assert _cli_json_report_contract(json.loads(report.read_bytes())) == (
        delivered.outcome, diagnostic_record_counts(delivered.events))


def test_diagnostics_delivery_error_reader_requires_distinct_failure_destination_and_reason(tmp_path):
    """Harness only: C13 T1 F1–F3 require affirmative, role- and code-consistent reporting."""
    destination = tmp_path / "alias-report.json"
    artifact = tmp_path / "protected artifact.ttl"
    reason = "injected export failure"
    def event(code, message, severity="ERROR"):
        return SimpleNamespace(code=code, message=message, severity=severity)

    correct = event("DIAGNOSTICS_DELIVERY", f"Cannot write diagnostics to {destination}: {reason}")
    for code in ("DIAGNOSTICS_DELIVERY", "REPORT_EXPORT_FAILURE", "CUSTOM_REPORT_ERROR", None):
        assert diagnostics_delivery_error(event(code, correct.message), destination, reason=reason)
        header = f"[ERROR] {code}: " if code else "ERROR: "
        assert diagnostics_delivery_error(event(code, header + correct.message), destination, reason=reason)
        assert diagnostics_delivery_error(
            event(code, f"JSON report export failed for {destination!s} because of {reason}."),
            destination, reason=reason)
        assert diagnostics_delivery_error(
            event(code, f"Diagnostics delivery failure for {str(destination)!r}: {reason}"),
            destination, reason=reason)
        for claim in ("same file", f"destination refers to the same file as {artifact}",
                      "diagnostics destination aliases the protected ontology file",
                      "pathname alias with the protected artifact"):
            assert diagnostics_delivery_error(event(code, f"Cannot write diagnostics to {destination}: {claim}"),
                                              destination, alias=True, artifact=artifact), claim
        # F1: the protected destination's actual role governs any explicit
        # artifact claim, not a file extension or a generic term in the text.
        for kind, path, valid_roles, wrong_roles in (
            ("output", artifact, ("ontology file", "main output destination"), ("sidecar", "provenance sidecar file")),
            ("sidecar", tmp_path / "model.provenance.ttl", ("sidecar", "provenance sidecar file"),
             ("ontology file", "main ontology", "output destination")),
            ("output", tmp_path / "main.provenance.ttl", ("main ontology",), ("sidecar",)),
        ):
            for role in (*valid_roles, "artifact", "destination"):
                for qualifier in ("", f" at {path}"):
                    for claim in (f"diagnostics destination aliases the protected {role}{qualifier}",
                                  f"destination refers to the same file as the protected {role}{qualifier}"):
                        assert diagnostics_delivery_error(
                            event(code, f"Cannot write diagnostics to {destination}: {claim}"),
                            destination, alias=True, artifact=path, artifact_kind=kind), claim
            for role in wrong_roles:
                for qualifier in ("", f" at {path}"):
                    for claim in (f"diagnostics destination aliases the protected {role}{qualifier}",
                                  f"destination refers to the same file as the protected {role}{qualifier}"):
                        assert not diagnostics_delivery_error(
                            event(code, f"Cannot write diagnostics to {destination}: {claim}"),
                            destination, alias=True, artifact=path, artifact_kind=kind), claim
                        if path.name != "main.provenance.ttl":
                            assert not diagnostics_delivery_error(
                                event(code, f"Cannot write diagnostics to {destination}: {claim}"),
                                destination, alias=True, artifact=path), claim
    # F3: every stabilized identifier means another condition, even if the
    # accompanying prose independently resembles a report-delivery error.
    for code in STABLE_DIAGNOSTIC_CODES:
        for header in ("", f"[ERROR] {code}: "):
            assert not diagnostics_delivery_error(event(code, header + correct.message), destination, reason=reason), code
            assert not diagnostics_delivery_error(
                event(code, header + f"Cannot write diagnostics to {destination}: same file"),
                destination, alias=True, artifact=artifact, artifact_kind="output"), code
    for other in (
        event("ONTOLOGY_DELIVERY", correct.message),
        event("SIDECAR_DELIVERY", correct.message),
        event("DIAGNOSTICS_DELIVERY", f"Cannot write diagnostics to {destination}.other: {reason}"),
        event("DIAGNOSTICS_DELIVERY", f"Cannot write diagnostics to {destination.with_name(destination.name.upper())}: {reason}"),
        event("DIAGNOSTICS_DELIVERY", f"Cannot write diagnostics to {destination}: unknown reason"),
        event("DIAGNOSTICS_DELIVERY", correct.message, "WARNING"),
        event("REPORT_EXPORT_FAILURE", f"Diagnostics export succeeded for {destination}: {reason}"),
        event("REPORT_EXPORT_FAILURE", f"Cannot write ontology to {destination}: {reason}"),
        event("REPORT_EXPORT_FAILURE", f"It is not true that {correct.message}"),
    ):
        assert not diagnostics_delivery_error(other, destination, reason=reason), other.message
    for code in ("DIAGNOSTICS_DELIVERY", "REPORT_EXPORT_FAILURE", None):
        for claim in (f"not {reason}", f"{reason} was ruled out", f"unrelated to {reason}",
                      f"possibly {reason}", f"{reason} did not occur",
                      f"permission denied; {reason} was unrelated"):
            other = event(code, f"Cannot write diagnostics to {destination}: {claim}")
            assert not diagnostics_delivery_error(other, destination, reason=reason), claim
        for claim in ("not the same file", "no alias detected", "alias was ruled out", "same file was ruled out",
                      "possibly the same file", "alias unrelated to this failure", "permission denied; alias was unrelated",
                      f"destination does not refer to the same file as {artifact}",
                      f"destination refers to the same file as {artifact} but that was not the cause",
                      f"destination refers to the same file as {artifact.with_suffix('.other')}"):
            other = event(code, f"Cannot write diagnostics to {destination}: {claim}")
            assert not diagnostics_delivery_error(other, destination, alias=True, artifact=artifact), claim
    assert not diagnostics_delivery_error(correct, destination, alias=True)


@pytest.mark.parametrize("policy,partial", [("strict", False), ("best-effort", True)],
                         ids=["strict_clean", "best_effort_partial"])
@pytest.mark.parametrize("old_files", [False, True], ids=["new_files", "old_files"])
@pytest.mark.parametrize("report_failure", [False, True], ids=["report_written", "report_failure"])
def test_cli_late_sidecar_output_provenance_failure_aborts_before_writing_and_preserves_old_files(
        invoke, tmp_path, policy, partial, old_files, report_failure):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05; §15 exit codes 3/4. RD-04 Decision 2 (Q1-A, Q4-A). Audit remediation C16."""
    document = load_json("shared/binary_relation")
    if partial:
        source_element(document, "tFocus")["propertyType"] = None
    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar", "input_policy": policy}
    destination = tmp_path / "out.ttl"
    sidecar = tmp_path / "out.provenance.ttl"
    old_ont = b"OLD_ONTOLOGY\n"
    old_sc = b"OLD_SIDECAR\n"
    if old_files:
        destination.write_bytes(old_ont)
        sidecar.write_bytes(old_sc)

    report_path = tmp_path / "report.json"
    if report_failure:
        blocker = tmp_path / "regular-file"
        blocker.write_bytes(b"Not a directory")
        report_path = blocker / "report.json"

    process = invoke.cli(
        source, options=options, workdir=tmp_path,
        output_path=destination, diagnostics_path=report_path,
        faults=(Fault("provenance", "output_construct"),),
    )
    assert process.conversion_started is True
    assert process.returncode == (4 if report_failure else 3), (process.stdout, process.stderr)
    assert process.observation.outcome == "aborted"
    assert any(d.kind == "required_provenance" and d.severity == "ERROR" and d.code == "REQUIRED_PROVENANCE"
               for d in process.observation.diagnostics)
    if partial:
        assert any(d.kind == "failed_relation" and d.severity == "ERROR" for d in process.observation.diagnostics)
    if old_files:
        assert destination.read_bytes() == old_ont and sidecar.read_bytes() == old_sc
    else:
        assert not destination.exists() and not sidecar.exists()

    if report_failure:
        assert not report_path.exists()
        assert any(diagnostics_report_write_error(event, report_path, error)
                   for error in process.execution_trace["report_io_errors"] for event in process.console)
    else:
        payload = json.loads(report_path.read_bytes())
        assert _cli_json_report_contract(payload)[0] == "aborted"
        assert any(item["code"] == "REQUIRED_PROVENANCE" and item["severity"] == "ERROR"
                   for item in payload["diagnostics"])


def test_cli_late_provenance_fault_observation_leaves_ontology_unbound(tmp_path):
    """Rules: DK-GEN-10, DK-DIAG-05 (harness only). Audit remediation C16."""
    from tests.support.invocation import ImplementationUnavailable, _LateProvenanceFaultCLIObservation

    report_path = tmp_path / "report.json"
    observed = _LateProvenanceFaultCLIObservation(
        None, "aborted", (), native={"outcome": "aborted", "events": []},
        diagnostics_exports=(report_path,),
    )
    assert observed.outcome == "aborted"
    assert observed.diagnostics == ()
    assert observed.native == {"outcome": "aborted", "events": []}
    assert observed.diagnostics_exports == (report_path,)
    with pytest.raises(ImplementationUnavailable):
        _ = observed.ontology


@pytest.mark.parametrize("case,scenario", [
    ("ontology_unexpected", "clean"),
    ("ontology_unexpected", "partial"),
    ("sidecar_encode", "clean"),
    ("sidecar_encode", "partial"),
    ("sidecar_unexpected", "clean"),
    ("sidecar_unexpected", "partial"),
    ("diagnostics_serialize", "clean"),
    ("diagnostics_serialize", "partial"),
    ("diagnostics_serialize", "aborted"),
    ("diagnostics_unexpected", "clean"),
    ("diagnostics_unexpected", "partial"),
    ("diagnostics_unexpected", "aborted"),
], ids=[
    "ontology_unexpected-clean", "ontology_unexpected-partial",
    "sidecar_encode-clean", "sidecar_encode-partial",
    "sidecar_unexpected-clean", "sidecar_unexpected-partial",
    "diagnostics_serialize-clean", "diagnostics_serialize-partial", "diagnostics_serialize-aborted",
    "diagnostics_unexpected-clean", "diagnostics_unexpected-partial", "diagnostics_unexpected-aborted",
])
def test_cli_delivery_unexpected_runtime_and_diagnostics_export_errors(
        invoke, tmp_path, case, scenario):
    """Rules: DK-DIAG-01, DK-DIAG-04, DK-DIAG-05, DK-GEN-10; §15 exit codes 4/5/6. RD-04 Decision 2 (Q1-A)."""
    document = load_json("shared/binary_relation")
    options = {"base_iri": str(BASE), "iri_strategy": "id", "provenance": "sidecar"}
    if scenario == "partial":
        source_element(document, "tFocus")["propertyType"] = None
        options["input_policy"] = "best-effort"
        expected_outcome = "completed-with-errors"
    elif scenario == "aborted":
        source_element(document, "tFocus")["propertyType"] = None
        options["input_policy"] = "strict"
        expected_outcome = "aborted"
    else:
        expected_outcome = "completed"

    source = write_input(tmp_path, document)
    destination = tmp_path / "out.ttl"
    sidecar = tmp_path / "out.provenance.ttl"
    report_path = tmp_path / "report.json"

    if case == "ontology_unexpected":
        faults = (Fault("ontology", "unexpected", destination),)
        expected_code, expected_diag_code = 6, "ONTOLOGY_DELIVERY"
    elif case == "sidecar_encode":
        faults = (Fault("sidecar", "encode", sidecar),)
        expected_code, expected_diag_code = 5, "SIDECAR_DELIVERY"
    elif case == "sidecar_unexpected":
        faults = (Fault("sidecar", "unexpected", sidecar),)
        expected_code, expected_diag_code = 5, "SIDECAR_DELIVERY"
    elif case == "diagnostics_serialize":
        faults = (Fault("diagnostics", "serialize", report_path),)
        expected_code, expected_diag_code = 4, None
    else:
        faults = (Fault("diagnostics", "unexpected", report_path),)
        expected_code, expected_diag_code = 4, None

    process = invoke.cli(source, options=options, workdir=tmp_path,
                         output_path=destination, diagnostics_path=report_path, faults=faults)
    assert process.conversion_started is True
    assert process.returncode == expected_code, (process.stdout, process.stderr)
    converted, native = invoke.cli_report_content(process)
    assert converted.outcome == native.outcome == expected_outcome
    if scenario in {"partial", "aborted"}:
        assert any(severity == "ERROR" for severity, *_ in converted.events), converted.events
    assert diagnostic_record_counts(converted.events) <= diagnostic_record_counts(native.events)
    assert console_covers_diagnostic_records(process.console, native.events)

    if expected_diag_code is not None:
        assert any(code == expected_diag_code and severity == "ERROR"
                   for severity, code, *_ in native.events), native.events
        assert report_path.is_file()
        payload = json.loads(report_path.read_bytes())
        assert _cli_json_report_contract(payload)[0] == expected_outcome
        assert any(item["code"] == expected_diag_code and item["severity"] == "ERROR"
                   for item in payload["diagnostics"])
        if case == "ontology_unexpected":
            assert not destination.exists() and not sidecar.exists()
        else:
            assert destination.is_file() and (BASE.cA, RDF.type, OWL.Class) in load_graph(destination)
            assert not sidecar.exists()
    else:
        assert not report_path.exists()
        failures = process.execution_trace["report_export_errors"]
        assert failures
        assert any(diagnostics_delivery_error(event, report_path, reason=failure["reason"])
                   for event in process.console for failure in failures)
        if expected_outcome == "aborted":
            assert not destination.exists() and not sidecar.exists()
        else:
            assert destination.is_file() and sidecar.is_file()


@pytest.mark.parametrize("stage", ["pre_conversion", "parser_setup", "post_delivery"])
@pytest.mark.parametrize("console_fault", [False, True], ids=["normal_console", "console_write_fails"])
def test_cli_residual_exit_code_seven_for_unclassifiable_unexpected_runtime_failures(
        invoke, tmp_path, stage, console_fault):
    """Rules: DK-DIAG-01, DK-DIAG-04, DK-DIAG-05; §15 exit code 7. RD-04 Decision 2 (Q1 Adjustment)."""
    source = fixture_path("shared/base_iri")
    destination = tmp_path / "out.ttl"
    report_path = tmp_path / "report.json"
    faults = (Fault("runtime", stage),) + ((Fault("stderr", "write"),) if console_fault else ())
    process = invoke.cli(
        source, options={"base_iri": str(BASE), "provenance": "none"},
        workdir=tmp_path, output_path=destination, diagnostics_path=report_path, faults=faults,
    )
    if console_fault:
        assert any(
            item["stream"] == "stderr" and item["operation"] == "write" and item["error_type"] == "OSError"
            for item in process.execution_trace["console_io_errors"]
        ), process.execution_trace["console_io_errors"]
    assert process.returncode == 7, (process.stdout, process.stderr, process.execution_trace)
    assert process.execution_trace["runtime_faults"]
    if stage in {"pre_conversion", "parser_setup"}:
        assert process.conversion_started is False
        assert process.observation is None
        assert not destination.exists() and not report_path.exists()
    else:
        assert process.conversion_started is True
        assert process.observation.outcome in {"completed", "completed-with-errors", "aborted"}
    if not console_fault:
        assert process.stdout or process.stderr
    assert STABLE_DIAGNOSTIC_CODES == frozenset({
        "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
        "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY",
    })


@pytest.mark.parametrize("stage", ["pre_conversion", "parser_setup", "post_delivery"])
@pytest.mark.parametrize("operation", ["flush", "write_unexpected", "flush_unexpected"])
def test_cli_residual_exit_code_seven_isolates_console_flush_and_unexpected_errors(
        invoke, tmp_path, stage, operation):
    """Rules: DK-DIAG-01, DK-DIAG-04, DK-DIAG-05; §15 exit code 7 and console-only isolation (C8)."""
    baseline_dir = tmp_path / "baseline"
    faulted_dir = tmp_path / "faulted"
    baseline_dir.mkdir()
    faulted_dir.mkdir()
    source = fixture_path("shared/base_iri")
    options = {"base_iri": str(BASE), "provenance": "none", "console_level": "error"}
    base_dest = baseline_dir / "out.ttl"
    base_report = baseline_dir / "report.json"
    fault_dest = faulted_dir / "out.ttl"
    fault_report = faulted_dir / "report.json"

    baseline = invoke.cli(source, options=options, workdir=baseline_dir,
                          output_path=base_dest, diagnostics_path=base_report,
                          faults=(Fault("runtime", stage),))
    assert baseline.returncode == 7

    process = invoke.cli(source, options=options, workdir=faulted_dir,
                         output_path=fault_dest, diagnostics_path=fault_report,
                         faults=(Fault("runtime", stage), Fault("stderr", operation)))
    expected_error_type = "RuntimeError" if operation.endswith("_unexpected") else "OSError"
    assert any(
        item["stream"] == "stderr"
        and item["operation"] == operation
        and item["error_type"] == expected_error_type
        for item in process.execution_trace["console_io_errors"]
    ), process.execution_trace["console_io_errors"]
    assert process.execution_trace["runtime_faults"]
    assert process.returncode == baseline.returncode == 7, (
        process.stdout, process.stderr, process.execution_trace
    )
    assert process.conversion_started is baseline.conversion_started
    if stage in {"pre_conversion", "parser_setup"}:
        assert process.observation is None
        assert not fault_dest.exists() and not fault_report.exists()
    else:
        assert base_dest.is_file() and fault_dest.is_file()
        assert_graph_equal(load_graph(fault_dest), load_graph(base_dest))
        assert base_report.is_file() and fault_report.is_file()
        assert json.loads(fault_report.read_bytes()) == json.loads(base_report.read_bytes())


def test_cli_residual_exit_code_seven_preserves_diagnostics_failure_precedence(invoke, tmp_path):
    """Rules: DK-DIAG-04, DK-DIAG-05; §15 exit code 4 over 7. RD-04 Decision 2 (Q1 Adjustment)."""
    destination = tmp_path / "out.ttl"
    report_path = tmp_path / "report.json"
    process = invoke.cli(
        fixture_path("shared/base_iri"),
        options={"base_iri": str(BASE), "provenance": "none"},
        workdir=tmp_path, output_path=destination, diagnostics_path=report_path,
        faults=(Fault("diagnostics", "write", report_path), Fault("runtime", "post_delivery")),
    )
    assert process.returncode == 4, (process.stdout, process.stderr)


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("bad_options", [
    {"base_iri": "relative/base"},
    {"ontology_version_iri": "relative/version"},
    {"language": "bad tag"},
    {"iri_strategy": "INVALID"},
    {"stereotype_policy": "INVALID"},
    {"inverse_properties": "INVALID"},
    {"relation_labels": "INVALID"},
    {"material_property_chains": "INVALID"},
    {"dkgm_vocabulary": "INVALID"},
    {"provenance": "INVALID"},
    {"metadata_file": "catalog.yaml"},
    {"metadata_file": "metadata.json"},
], ids=[
    "base_iri", "ontology_version_iri", "language", "iri_strategy", "stereotype_policy",
    "inverse_properties", "relation_labels", "material_property_chains", "dkgm_vocabulary",
    "provenance", "metadata_wrong_name", "metadata_wrong_extension",
])
def test_cli_uniform_pre_conversion_configuration_validation_rejects_all_invalid_controls(
        invoke, tmp_path, input_policy, bad_options):
    """Rules: DK-IRI-01, DK-LBL-02, DK-GEN-09, DK-DIAG-01, DK-DIAG-04, DK-DIAG-05; §§3.2, 15. RD-04 Decision 2 (Q3-A)."""
    options = {"base_iri": str(BASE), "input_policy": input_policy}
    if "metadata_file" in bad_options:
        bad_meta = tmp_path / bad_options["metadata_file"]
        bad_meta.write_text("title: Valid Title\n", encoding="utf-8")
        options["metadata_file"] = bad_meta
    else:
        options.update(bad_options)

    destination = tmp_path / "out.ttl"
    sidecar = tmp_path / "out.provenance.ttl"
    report_path = tmp_path / "report.json"
    process = invoke.cli(
        fixture_path("shared/base_iri"), options=options, workdir=tmp_path,
        output_path=destination, diagnostics_path=report_path,
    )
    assert process.returncode == 2
    assert process.conversion_started is False
    assert process.observation is None
    assert not destination.exists() and not sidecar.exists() and not report_path.exists()
    assert process.stdout or process.stderr


def test_cli_preserves_distinction_between_configuration_rejection_and_input_or_metadata_failures(
        invoke, tmp_path):
    """Rules: DK-GEN-09, DK-DIAG-04, DK-DIAG-05; §§3.2, 15. RD-04 Decision 2 (Q3-A)."""
    missing_source = tmp_path / "missing_source.json"
    p_src = invoke.cli(
        missing_source, options={"base_iri": str(BASE), "provenance": "none", "input_policy": "best-effort"},
        workdir=tmp_path, output_path=tmp_path / "src_out.ttl", diagnostics_path=tmp_path / "src_report.json",
    )
    assert p_src.conversion_started is True and p_src.returncode == 3
    assert any(d.code == "UNPROCESSABLE_DOCUMENT" and d.severity == "ERROR"
               for d in p_src.observation.diagnostics)

    missing_meta = tmp_path / "metadata.yaml"
    p_meta = invoke.cli(
        fixture_path("shared/base_iri"),
        options={"base_iri": str(BASE), "provenance": "none", "metadata_file": missing_meta, "input_policy": "strict"},
        workdir=tmp_path, output_path=tmp_path / "meta_out.ttl", diagnostics_path=tmp_path / "meta_report.json",
    )
    assert p_meta.conversion_started is True and p_meta.returncode == 3
    assert any(d.kind == "metadata_input" and d.severity == "ERROR" for d in p_meta.observation.diagnostics)


def test_cli_requires_concrete_output_path_and_excludes_stdout_streaming(invoke, tmp_path):
    """Rules: DK-GEN-10; §15 CLI output-path boundary. RD-04 Decision 2 (Q4-A)."""
    surface = invoke.inspect_controls()
    assert surface.stdout_supported is False
    report_path = tmp_path / "report.json"
    process = invoke.cli(
        fixture_path("shared/base_iri"),
        options={"base_iri": str(BASE), "provenance": "none"},
        workdir=tmp_path, output_path=None, diagnostics_path=report_path,
    )
    assert process.returncode == 2
    assert process.conversion_started is False
    assert process.observation is None
    assert not report_path.exists()
    assert process.stdout or process.stderr


@pytest.mark.parametrize("input_policy", POLICIES)
def test_cli_malformed_enumeration_value_type_report_and_recovery_parity(invoke, tmp_path, input_policy):
    """Rules: DK-CLS-10, DK-CLS-11, DK-DIAG-04, DK-DIAG-05, DK-DIAG-13; §15 CLI/Python parity. Audit remediation C9."""
    document = load_json("classes/enumerations")
    source_element(document, "vClosed")["type"] = 7
    assert fixture_issues(document) == {"wrong_container_type", "unknown_element"}
    source = write_input(tmp_path, document)
    options = {"base_iri": str(BASE), "iri_strategy": "id", "input_policy": input_policy, "provenance": "none"}

    cli_dir, python_dir = tmp_path / "cli", tmp_path / "python"
    cli_dir.mkdir()
    python_dir.mkdir()
    destination, cli_report = cli_dir / "out.ttl", cli_dir / "cli.json"
    process = invoke.cli(source, options=options, workdir=cli_dir,
                         output_path=destination, diagnostics_path=cli_report)
    python = invoke.convert(source, options=options, workdir=python_dir)

    recover = input_policy == "best-effort"
    expected_outcome = "completed-with-errors" if recover else "aborted"
    expected_code = 1 if recover else 3
    assert process.conversion_started is True
    assert process.returncode == expected_code, process.stderr
    assert invoke.read_outcome(python) == process.observation.outcome == expected_outcome
    assert (invoke.read_ontology(python) is not None) == recover
    assert destination.is_file() == recover
    assert not python.diagnostics_exports and not list(python_dir.iterdir())
    assert diagnostic_signatures(process.observation.diagnostics) == diagnostic_signatures(python.diagnostics)

    if recover:
        delivered_graph = load_graph(destination)
        assert_graph_equal(delivered_graph, invoke.read_ontology(python))
        assert (BASE.eStatus, RDF.type, OWL.Class) in delivered_graph
        assert set(delivered_graph.subjects(RDF.type, BASE.eStatus)) == {BASE.vPending, BASE.vApproved}
        for survivor in (BASE.vPending, BASE.vApproved):
            assert (survivor, RDF.type, OWL.NamedIndividual) in delivered_graph
        assert not list(delivered_graph.triples((BASE.eStatus, OWL.oneOf, None)))
        assert not any(BASE.vClosed in triple for triple in delivered_graph)
        assert not list(delivered_graph.subjects(DCTERMS.identifier, Literal("vClosed")))
        all_different_pairs = set()
        for axiom in delivered_graph.subjects(RDF.type, OWL.AllDifferent):
            for head in set(delivered_graph.objects(axiom, OWL.members)) | set(delivered_graph.objects(axiom, OWL.distinctMembers)):
                all_different_pairs.add(frozenset(rdf_list(delivered_graph, head)))
        assert all_different_pairs == {frozenset({BASE.vPending, BASE.vApproved})}
        assert (BASE.cOwner, RDF.type, OWL.Class) in delivered_graph
        assert (BASE.pLegacy, RDF.type, OWL.DatatypeProperty) in delivered_graph
        assert (BASE.pLegacy, RDFS.domain, BASE.eStatus) in delivered_graph
        assert (BASE.pStatus, RDF.type, OWL.ObjectProperty) in delivered_graph
        assert (BASE.pStatus, RDFS.domain, BASE.cOwner) in delivered_graph
        assert (BASE.pStatus, RDFS.range, BASE.eStatus) in delivered_graph

    delivered = _assert_cli_json_and_console(invoke, process, cli_report)
    python_report = python_dir / "python.json"
    exported = _assert_native_json_mirror(invoke, python, python_report)
    assert delivered.outcome == exported.outcome == expected_outcome
    report = invoke.read_report(cli_report)
    assert report.raw == json.loads(cli_report.read_bytes())
    assert diagnostic_signatures(report.diagnostics) == diagnostic_signatures(process.observation.diagnostics)
    produced, reported = invoke.diagnostic_mirror_records(process, report)
    assert reported == produced

    for payload in (report.raw, json.loads(python_report.read_bytes())):
        matching = [
            source_loc
            for event in payload["diagnostics"]
            if event["severity"] == "ERROR" and event["code"] not in STABLE_DIAGNOSTIC_CODES
            for source_loc in event["sources"]
            if source_loc["path"] == "$.model.contents[0].literals[2]" and source_loc["identifier"] == "vClosed"
        ]
        assert matching, payload["diagnostics"]
        assert all(source_loc["element_type"] is None for source_loc in matching)


_CLI_SCHEMA_NAME_PREDICATES = frozenset({URIRef("https://schema.org/name"), URIRef("http://schema.org/name")})
_CLI_FORBIDDEN_LOCATION_PREDICATES = frozenset({
    PROV.atLocation,
    URIRef("https://schema.org/url"), URIRef("http://schema.org/url"),
    URIRef("https://schema.org/contentUrl"), URIRef("http://schema.org/contentUrl"),
    RDFS.seeAlso, OWL.sameAs, DCTERMS.identifier, PROV.hadPrimarySource,
})


def _assert_cli_sha256(graph, entity, expected_bytes):
    checksums = [
        node for node in graph.objects(entity, SPDX.checksum)
        if (node, SPDX.algorithm, SPDX.checksumAlgorithm_sha256) in graph
    ]
    assert checksums, f"Missing SHA-256 SPDX checksum on {entity!r}"
    expected_hex = sha256(expected_bytes).hexdigest()
    for node in checksums:
        values = {str(val).lower() for val in graph.objects(node, SPDX.checksumValue)}
        assert values == {expected_hex}, (values, expected_hex)


def _assert_cli_no_generated_artifact_locations(
    graph,
    *,
    provenance_roles,
    configuration_literal,
    artifact_paths,
    sentinel_tokens,
    allowed_output_filename=None,
    expected_metadata_config=None,
    allowed_external_triples=(),
):
    assert not list(graph.triples((None, PROV.atLocation, None))), (
        f"Unexpected prov:atLocation triples: {list(graph.triples((None, PROV.atLocation, None)))!r}"
    )
    assert not list(graph.subjects(RDF.type, PROV.Location))
    assert not list(graph.subjects(RDF.type, DCTERMS.Location))

    for role in ("source", "metadata", "output"):
        for entity in provenance_roles.get(role, ()):
            for pred in _CLI_FORBIDDEN_LOCATION_PREDICATES:
                assert not list(graph.objects(entity, pred)), (role, pred, list(graph.objects(entity, pred)))

    config_entities = set(provenance_roles.get("configuration", ()))
    output_entities = set(provenance_roles.get("output", ()))
    allowed_external = set(allowed_external_triples)

    if allowed_output_filename is not None:
        assert "/" not in allowed_output_filename and "\\" not in allowed_output_filename
        assert output_entities
        found_names = [
            obj for entity in output_entities
            for pred in _CLI_SCHEMA_NAME_PREDICATES
            for obj in graph.objects(entity, pred)
        ]
        assert found_names == [Literal(allowed_output_filename)], found_names

    forbidden_tokens = {token.casefold() for token in sentinel_tokens if token}
    for raw_path, resolved_path in artifact_paths:
        for candidate in (
            str(raw_path),
            Path(raw_path).as_posix(),
            str(resolved_path),
            resolved_path.as_posix(),
            resolved_path.as_uri(),
            str(resolved_path.parent),
            resolved_path.parent.as_posix(),
            resolved_path.parent.as_uri(),
        ):
            if candidate:
                forbidden_tokens.add(candidate.casefold())

    for subject, predicate, obj in graph:
        if (subject, predicate, obj) in allowed_external:
            continue
        if subject in config_entities and predicate == PROV.value and obj == configuration_literal:
            continue
        if (
            allowed_output_filename is not None
            and subject in output_entities
            and predicate in _CLI_SCHEMA_NAME_PREDICATES
            and obj == Literal(allowed_output_filename)
        ):
            continue
        for term in (subject, predicate, obj):
            text = str(term).casefold()
            assert "file:" not in text, ("Unexpected file URI in CLI provenance triple", (subject, predicate, obj))
            for token in forbidden_tokens:
                assert token not in text, (
                    "Unexpected artifact location token in CLI provenance triple", token, (subject, predicate, obj)
                )

    if configuration_literal is not None:
        settings = yaml.safe_load(str(configuration_literal))
        assert isinstance(settings, dict)
        assert settings.get("metadata_file") == expected_metadata_config
        for key, value in settings.items():
            key_text = str(key).casefold()
            assert "file:" not in key_text
            if key == "metadata_file":
                if value is not None:
                    assert "file:" not in str(value).casefold()
                continue
            val_text = "" if value is None else str(value).casefold()
            assert "file:" not in val_text, (key, value)
            for token in forbidden_tokens:
                assert token not in key_text and token not in val_text, (key, value, token)


@pytest.mark.parametrize("mode", [None, "none", "embedded", "sidecar"], ids=["default_embedded", "none", "embedded", "sidecar"])
@pytest.mark.parametrize("path_form", ["relative", "absolute"])
@pytest.mark.parametrize("with_metadata", [False, True], ids=["without_metadata", "with_metadata"])
def test_cli_provenance_omits_local_filesystem_locations_and_keeps_required_records(
        invoke, tmp_path, mode, path_form, with_metadata):
    """Rules: DK-GEN-08, DK-GEN-09, DK-GEN-10, DK-GEN-11, DK-DIAG-04, DK-DIAG-05; §15.

    #54 (f115dbe04ace1bb5e9d550886fb564e52c234a4f): CLI embedded and sidecar
    provenance (parsed from delivered Turtle files) must omit automatically
    generated local filesystem prov:atLocation statements and substitute
    representations for source JSON, supplied metadata.yaml, and concrete
    ontology output artifacts across relative and absolute local paths, while
    preserving required provenance records, output filename, exact-byte
    checksums, effective configuration, caller metadata, and mode boundaries.
    #58 Problem C adds the exact local declaration sets across these graphs.
    """
    run_root = tmp_path / "run_root"
    src_dir = run_root / "src_loc_sentinel"
    meta_dir = run_root / "meta_loc_sentinel"
    out_dir = run_root / "out_loc_sentinel"
    for directory in (src_dir, meta_dir, out_dir):
        directory.mkdir(parents=True)

    document = load_json("shared/base_iri")
    document.update(name="CLI Caller Project", description="CLI Caller Description")
    assert not fixture_issues(document)
    abs_source = write_input(src_dir, document, "model_src_sentinel.json")
    source_bytes = abs_source.read_bytes()

    abs_metadata = None
    expected_external = load_graph(fixture_path("ontology/external_metadata", "expected.ttl"))
    if with_metadata:
        abs_metadata = meta_dir / "metadata.yaml"
        abs_metadata.write_bytes(fixture_path(METADATA, "metadata.yaml").read_bytes())

    abs_destination = out_dir / "result_out_sentinel.ttl"
    abs_report = out_dir / "report.json"
    if path_form == "relative":
        source_arg = Path("src_loc_sentinel") / "model_src_sentinel.json"
        metadata_arg = Path("meta_loc_sentinel") / "metadata.yaml" if with_metadata else None
        dest_arg = Path("out_loc_sentinel") / "result_out_sentinel.ttl"
        report_arg = Path("out_loc_sentinel") / "report.json"
    else:
        source_arg = abs_source
        metadata_arg = abs_metadata
        dest_arg = abs_destination
        report_arg = abs_report

    options = {"base_iri": str(BASE)}
    if mode is not None:
        options["provenance"] = mode
    if metadata_arg is not None:
        options["metadata_file"] = metadata_arg

    process = invoke.cli(
        source_arg, options=options, workdir=run_root,
        output_path=dest_arg, diagnostics_path=report_arg,
    )
    _assert_process(process)
    assert str(source_arg) in process.command
    assert str(dest_arg) in process.command
    if metadata_arg is not None:
        assert str(metadata_arg) in process.command
    if path_form == "relative":
        assert not Path(source_arg).is_absolute() and not Path(dest_arg).is_absolute()

    assert process.returncode == 0, (process.stdout, process.stderr)
    assert process.observation.outcome == "completed"
    assert not any(event.severity == "ERROR" for event in process.observation.diagnostics)
    assert abs_destination.is_file() and abs_report.is_file()
    _report(invoke, abs_report, process.observation)

    delivered_ontology = Graph().parse(abs_destination, format="turtle")
    assert_graph_equal(delivered_ontology, process.observation.ontology)
    assert (BASE.Person, RDF.type, OWL.Class) in delivered_ontology
    assert (ONTOLOGY, RDFS.label, Literal("CLI Caller Project")) in delivered_ontology
    assert (ONTOLOGY, DCTERMS.description, Literal("CLI Caller Description")) in delivered_ontology
    assert (ONTOLOGY, RDFS.comment, Literal("CLI Caller Description")) not in delivered_ontology
    if with_metadata:
        assert_contains(delivered_ontology, expected_external)

    sidecar_path = abs_destination.with_name(abs_destination.stem + ".provenance.ttl")
    artifact_paths = [(source_arg, abs_source.resolve()), (dest_arg, abs_destination.resolve())]
    sentinel_tokens = [
        "src_loc_sentinel", "model_src_sentinel", "out_loc_sentinel", "result_out_sentinel",
        "meta_loc_sentinel", "metadata.yaml",
    ]
    if metadata_arg is not None:
        artifact_paths.append((metadata_arg, abs_metadata.resolve()))

    actual_mode = mode or "embedded"
    main_declarations = {(BASE.Person, RDF.type, OWL.Class),
                         (DCTERMS.identifier, RDF.type, OWL.AnnotationProperty),
                         (DCTERMS.description, RDF.type, OWL.AnnotationProperty)}
    if with_metadata:
        main_declarations.update((predicate, RDF.type, OWL.AnnotationProperty)
                                 for predicate in METADATA_ANNOTATIONS)
    if actual_mode == "embedded":
        main_declarations.update(PROVENANCE_DECLARATIONS)
    assert entity_declarations(delivered_ontology) == main_declarations
    assert set(delivered_ontology.subject_objects(OWL.imports)) == {(ONTOLOGY, DKGM_ONTOLOGY)}
    if actual_mode == "none":
        assert not sidecar_path.exists()
        assert process.observation.transformation_provenance_output == ()
        assert not list(delivered_ontology.triples((None, PROV.atLocation, None)))
        assert not list(delivered_ontology.subjects(RDF.type, PROV.Activity))
        assert not list(delivered_ontology.triples((None, PROV.used, None)))
        assert not list(delivered_ontology.objects(ONTOLOGY, PROV.wasGeneratedBy))
        return

    expected_metadata_config = str(metadata_arg) if metadata_arg is not None else None
    software_version = invoke.inspect_controls().software_version
    assert software_version

    if actual_mode == "embedded":
        assert not sidecar_path.exists()
        evidence = read_rdf_provenance(delivered_ontology, None, "embedded")
        prov_graph = delivered_ontology
        assert evidence["output_artifact_output"] == ()
        assert evidence["embedded_output_configuration"] == ()
        assert evidence["provenance_roles"]["output"] == ()
        allowed_output_filename = None
        allowed_external_triples = process.observation.external_metadata_output
    else:
        assert sidecar_path.is_file()
        assert not list(delivered_ontology.objects(ONTOLOGY, PROV.wasGeneratedBy))
        assert not list(delivered_ontology.subjects(RDF.type, PROV.Activity))
        assert not list(delivered_ontology.triples((None, PROV.atLocation, None)))
        prov_graph = Graph().parse(sidecar_path, format="turtle")
        assert entity_declarations(prov_graph) == PROVENANCE_DECLARATIONS | {OUTPUT_DECLARATION}
        assert not list(prov_graph.subject_objects(OWL.imports))
        evidence = read_rdf_provenance(delivered_ontology, prov_graph, "sidecar")
        assert evidence["output_filename"] == abs_destination.name
        assert evidence["output_format"] == "turtle"
        assert evidence["provenance_roles"]["output"]
        output_entity = evidence["provenance_roles"]["output"][0]
        assert (output_entity, RDF.type, PROV.Entity) in prov_graph
        assert (output_entity, DCTERMS.isFormatOf, ONTOLOGY) in prov_graph
        assert (output_entity, PROV.wasGeneratedBy, evidence["provenance_roles"]["activity"][0]) in prov_graph
        _assert_cli_sha256(prov_graph, output_entity, abs_destination.read_bytes())
        allowed_output_filename = abs_destination.name
        allowed_external_triples = ()

    roles = evidence["provenance_roles"]
    assert evidence["directkg_metadata_predicates"] == ()
    assert evidence["software_version"] == software_version
    assert roles["activity"] and roles["software"] and roles["source"] and roles["configuration"]
    activity = roles["activity"][0]
    assert (ONTOLOGY, PROV.wasGeneratedBy, activity) in prov_graph
    assert (activity, RDF.type, PROV.Activity) in prov_graph
    timestamps = list(prov_graph.objects(activity, PROV.endedAtTime))
    assert timestamps and all(
        isinstance(ts, Literal) and datetime.fromisoformat(str(ts).replace("Z", "+00:00")).utcoffset().total_seconds() == 0
        for ts in timestamps
    )
    source_entity = roles["source"][0]
    config_entity = roles["configuration"][0]
    assert source_entity != config_entity
    assert (source_entity, RDF.type, PROV.Entity) in prov_graph and (activity, PROV.used, source_entity) in prov_graph
    assert (config_entity, RDF.type, PROV.Entity) in prov_graph and (activity, PROV.used, config_entity) in prov_graph
    assert evidence["configuration_format"] == "yaml"
    assert (config_entity, PROV.value, evidence["configuration_literal"]) in prov_graph
    assert evidence["configuration_controls"]["provenance"] == actual_mode
    assert evidence["configuration_controls"]["base_iri"] == str(BASE)
    _assert_cli_sha256(prov_graph, source_entity, source_bytes)
    if with_metadata:
        assert roles["metadata"]
        meta_entity = roles["metadata"][0]
        assert meta_entity not in {source_entity, config_entity}
        assert (meta_entity, RDF.type, PROV.Entity) in prov_graph and (activity, PROV.used, meta_entity) in prov_graph
        _assert_cli_sha256(prov_graph, meta_entity, abs_metadata.read_bytes())
    else:
        assert roles["metadata"] == ()

    _assert_cli_no_generated_artifact_locations(
        prov_graph,
        provenance_roles=roles,
        configuration_literal=evidence["configuration_literal"],
        artifact_paths=artifact_paths,
        sentinel_tokens=sentinel_tokens,
        allowed_output_filename=allowed_output_filename,
        expected_metadata_config=expected_metadata_config,
        allowed_external_triples=allowed_external_triples,
    )


@pytest.mark.parametrize("dkgm_mode", ["import", "embed", "none"])
@pytest.mark.parametrize("provenance_mode", ["none", "embedded", "sidecar"])
def test_cli_source_descriptions_and_generated_comments_match_python_across_modes(
        invoke, tmp_path, monkeypatch, dkgm_mode, provenance_mode):
    """Rules: DK-LBL-02, DK-GEN-04, DK-GEN-10, DK-GEN-11, DK-CLS-01, DK-DIAG-04, §15. #60."""
    document = load_json("shared/source_text")
    source_element(document, "eStatus")["description"] = "<p>Status enum & values.</p>"
    identical_text = "OntoUML class isAbstract: false."
    source_element(document, "cPerson")["description"] = {"en": identical_text}
    assert not fixture_issues(document)
    source = write_input(tmp_path, document)
    destination = tmp_path / "out.ttl"
    report_path = tmp_path / "report.json"
    options = {
        "base_iri": str(BASE),
        "iri_strategy": "id",
        "dkgm_vocabulary": dkgm_mode,
        "provenance": provenance_mode,
    }

    process = invoke.cli(
        source,
        options=options,
        workdir=tmp_path,
        output_path=destination,
        diagnostics_path=report_path,
        faults=(Fault("network", "unavailable"),),
    )
    assert process.execution_trace["network_probe"] == {"active": True, "attempts": []}
    assert process.returncode == 0, process.stderr.decode("utf-8", errors="replace")
    assert process.conversion_started is True

    python = _convert_without_network(invoke, monkeypatch, source, options, tmp_path)
    assert python.outcome == process.observation.outcome == "completed"
    assert diagnostic_signatures(process.observation.diagnostics) == diagnostic_signatures(python.diagnostics)
    _report(invoke, report_path, process.observation)

    delivered = Graph().parse(destination, format="turtle")
    assert_graph_equal(delivered, process.observation.ontology)

    identical_literal = Literal(identical_text, lang="en")
    expected_descriptions = {
        (ONTOLOGY, Literal(document["description"])),
        (BASE.cPerson, identical_literal),
        (BASE.cOrg, Literal(source_element(document, "cOrg")["description"])),
        (BASE.cAddress, Literal(source_element(document, "cAddress")["description"])),
        (BASE.eStatus, Literal(source_element(document, "eStatus")["description"])),
        (BASE.vPending, Literal(source_element(document, "vPending")["description"])),
        (BASE.vApproved, Literal(source_element(document, "vApproved")["description"])),
        (BASE.aAge, Literal(source_element(document, "aAge")["description"])),
        (BASE.aNote, Literal(source_element(document, "aNote")["description"])),
        (BASE.aAddress, Literal(source_element(document, "aAddress")["description"])),
        (BASE.eTarget, Literal(source_element(document, "rWorks")["description"])),
        (BASE.eTarget, Literal(source_element(document, "eTarget")["description"])),
        (BASE.eSource, Literal(source_element(document, "eSource")["description"])),
    }
    expected_imports = {(ONTOLOGY, DKGM_ONTOLOGY)} if dkgm_mode == "import" else set()
    for graph in (delivered, python.ontology):
        assert set(graph.subject_objects(DCTERMS.description)) == expected_descriptions
        assert (BASE.cPerson, DCTERMS.description, identical_literal) in graph
        assert (BASE.cPerson, RDFS.comment, identical_literal) in graph
        for subject, value in expected_descriptions:
            if (subject, value) != (BASE.cPerson, identical_literal):
                assert (subject, RDFS.comment, value) not in graph
        generated_comment_meanings(graph)
        assert set(graph.subjects(RDF.type, OWL.AnnotationProperty)) == {DCTERMS.description}
        assert (RDFS.comment, RDF.type, OWL.AnnotationProperty) not in graph
        assert (RDFS.label, RDF.type, OWL.AnnotationProperty) not in graph
        assert_dkgm_vocabulary(graph, ONTOLOGY, dkgm_mode)
        assert set(graph.subject_objects(OWL.imports)) == expected_imports

    if provenance_mode in {"none", "sidecar"}:
        assert_graph_equal(delivered, python.ontology)
    else:
        assert entity_declarations(delivered) == entity_declarations(python.ontology)
        assert PROVENANCE_DECLARATIONS <= entity_declarations(delivered)

    sidecar_path = destination.with_name(destination.stem + ".provenance.ttl")
    if provenance_mode == "sidecar":
        assert sidecar_path.is_file()
        sidecar = Graph().parse(sidecar_path, format="turtle")
        assert entity_declarations(sidecar) == PROVENANCE_DECLARATIONS | {OUTPUT_DECLARATION}
        assert not list(sidecar.subjects(RDF.type, OWL.AnnotationProperty))
        assert not list(sidecar.subject_objects(OWL.imports))
        assert python.provenance is not None
        assert not list(python.provenance.subjects(RDF.type, OWL.AnnotationProperty))
    else:
        assert not sidecar_path.exists()


@pytest.mark.parametrize("scenario", [
    "object_property_conflict",
    "data_property_conflict",
    "no_descriptions",
])
def test_cli_description_declaration_conflict_and_omission_match_python(
        invoke, tmp_path, monkeypatch, scenario):
    """Rules: DK-LBL-02, DK-GEN-04, DK-GEN-09, DK-GEN-11, DK-ATT-01, DK-IRI-01, DK-IRI-05, §15. #60."""
    if scenario == "no_descriptions":
        document = load_json("shared/base_iri")
        source = write_input(tmp_path, document)
        options = {
            "base_iri": str(BASE),
            "iri_strategy": "id",
            "dkgm_vocabulary": "import",
            "provenance": "none",
        }
    else:
        document = load_json("shared/core_model")
        source_id = "aAddress" if scenario == "object_property_conflict" else "aAge"
        source_element(document, source_id)["id"] = "description"
        document["description"] = "CLI conflict project description."
        source_element(document, "cPerson")["description"] = "CLI conflict class description."
        source_element(document, "rWorks")["description"] = "CLI conflict relation description."
        source_element(document, "eTarget")["description"] = "CLI conflict target description."
        source_element(document, "eSource")["description"] = "CLI conflict source description."
        assert not fixture_issues(document)
        source = write_input(tmp_path, document)
        metadata = tmp_path / "metadata.yaml"
        metadata.write_text(yaml.safe_dump({"license": "urn:directkg:test:license"}))
        options = {
            "base_iri": str(DCTERMS),
            "iri_strategy": "id",
            "dkgm_vocabulary": "none",
            "provenance": "none",
            "metadata_file": metadata,
        }

    destination = tmp_path / "out.ttl"
    process = invoke.cli(
        source,
        options=options,
        workdir=tmp_path,
        output_path=destination,
        faults=(Fault("network", "unavailable"),),
    )
    assert process.execution_trace["network_probe"] == {"active": True, "attempts": []}
    assert process.returncode == 0, process.stderr.decode("utf-8", errors="replace")
    python = _convert_without_network(invoke, monkeypatch, source, options, tmp_path)
    assert python.outcome == process.observation.outcome == "completed"
    assert diagnostic_signatures(process.observation.diagnostics) == diagnostic_signatures(python.diagnostics)

    delivered = Graph().parse(destination, format="turtle")
    assert_graph_equal(delivered, process.observation.ontology)
    assert_graph_equal(delivered, python.ontology)

    if scenario == "no_descriptions":
        assert not list(delivered.subject_objects(DCTERMS.description))
        assert (DCTERMS.description, RDF.type, OWL.AnnotationProperty) not in delivered
        assert set(delivered.subjects(RDF.type, OWL.AnnotationProperty)) == set()
        assert set(delivered.subject_objects(OWL.imports)) == {(ONTOLOGY, DKGM_ONTOLOGY)}
    else:
        expected_type = OWL.ObjectProperty if scenario == "object_property_conflict" else OWL.DatatypeProperty
        assert set(delivered.objects(DCTERMS.description, RDF.type)) == {expected_type}
        assert (DCTERMS.description, RDF.type, OWL.AnnotationProperty) not in delivered
        assert (DCTERMS.license, RDF.type, OWL.AnnotationProperty) in delivered
        ontology = URIRef(str(DCTERMS))
        for subject, text in (
            (ontology, "CLI conflict project description."),
            (URIRef(f"{DCTERMS}cPerson"), "CLI conflict class description."),
            (URIRef(f"{DCTERMS}eTarget"), "CLI conflict relation description."),
            (URIRef(f"{DCTERMS}eTarget"), "CLI conflict target description."),
            (URIRef(f"{DCTERMS}eSource"), "CLI conflict source description."),
        ):
            assert (subject, DCTERMS.description, Literal(text)) in delivered
            assert (subject, RDFS.comment, Literal(text)) not in delivered


# #67 — Qualified data cardinalities CLI/Python parity across all three encodings.
@pytest.mark.parametrize("iri_strategy", ["id", "name"])
@pytest.mark.parametrize("provenance_mode,dkgm_mode", [
    pytest.param("none", "import", id="none-import"),
    pytest.param("sidecar", "import", id="sidecar-import"),
    pytest.param("none", "embed", id="none-embed"),
    pytest.param("none", "none", id="none-none"),
])
def test_cli_qualified_and_unqualified_data_cardinalities_match_python(
        invoke, tmp_path, monkeypatch, iri_strategy, provenance_mode, dkgm_mode):
    """Rules: DK-ATT-01, DK-ATT-02, DK-ATT-03, DK-ATT-04, DK-DAT-01, DK-DAT-02, DK-DAT-03, DK-DAT-04, DK-DAT-05, DK-GEN-03, DK-GEN-04, DK-GEN-10, DK-REL-01, DK-REL-09, DK-REL-10, DK-REL-11, DK-REL-12, DK-INV-02, DK-DIAG-04, §15. #67."""
    document = load_json("shared/core_model")
    d_char = copy.deepcopy(source_element(document, "dInt"))
    d_char.update(id="dChar", name="char")
    d_double = copy.deepcopy(source_element(document, "dInt"))
    d_double.update(id="dDouble", name="double")
    d_void = copy.deepcopy(source_element(document, "dInt"))
    d_void.update(id="dVoid", name="void")
    document["model"]["contents"].extend([d_char, d_double, d_void])

    # Primitive attributes (exact 0 on xsd:int, bounded 2..5 on char->xsd:string),
    # rangeless exceptions (untyped 1..*, void exact 0), and custom object attribute (1).
    source_element(document, "aAge")["cardinality"] = "0"
    source_element(document, "aNote")["cardinality"] = "1..*"
    source_element(document, "aAddress")["cardinality"] = "1"
    a_code = copy.deepcopy(source_element(document, "aAge"))
    a_code.update(id="aCode", name="code", cardinality="2..5", propertyType={"id": "dChar", "type": "Class"})
    a_void = copy.deepcopy(source_element(document, "aAge"))
    a_void.update(id="aVoid", name="voidAttr", cardinality="0", propertyType={"id": "dVoid", "type": "Class"})
    source_element(document, "cPerson")["properties"].extend([a_code, a_void])

    # Ordinary class-to-class relation (forward min 1, reverse exact 0)
    # and compatible datatype-valued binary relation (source *, target max 1 on xsd:double).
    source_element(document, "eSource")["cardinality"] = "0"
    source_element(document, "eTarget")["cardinality"] = "1..*"
    r_rating = copy.deepcopy(source_element(document, "rWorks"))
    r_rating.update(id="rRating", name="hasRating")
    r_rating["properties"][0].update(
        id="sRating", name=None, cardinality="*", propertyType={"id": "cPerson", "type": "Class"}
    )
    r_rating["properties"][1].update(
        id="tRating", name="ratingValue", cardinality="0..1", propertyType={"id": "dDouble", "type": "Class"}
    )
    document["model"]["contents"].append(r_rating)
    assert not fixture_issues(document)

    source = write_input(tmp_path, document)
    destination = tmp_path / "out.ttl"
    report_path = tmp_path / "report.json"
    options = {
        "base_iri": str(BASE),
        "iri_strategy": iri_strategy,
        "dkgm_vocabulary": dkgm_mode,
        "provenance": provenance_mode,
    }
    process = invoke.cli(
        source,
        options=options,
        workdir=tmp_path,
        output_path=destination,
        diagnostics_path=report_path,
        faults=(Fault("network", "unavailable"),),
    )
    assert process.execution_trace["network_probe"] == {"active": True, "attempts": []}
    assert process.returncode == 0, process.stderr.decode("utf-8", errors="replace")
    assert process.conversion_started is True

    python = _convert_without_network(invoke, monkeypatch, source, options, tmp_path)
    assert python.outcome == process.observation.outcome == "completed"
    assert diagnostic_signatures(process.observation.diagnostics) == diagnostic_signatures(python.diagnostics)
    assert any(d.kind == "void_datatype" and d.severity == "WARNING" for d in python.diagnostics)
    assert not any(d.severity == "ERROR" for d in python.diagnostics)
    _report(invoke, report_path, process.observation)

    delivered = Graph().parse(destination, format="turtle")
    assert_graph_equal(delivered, process.observation.ontology)
    assert_graph_equal(delivered, python.ontology)

    expected_imports = {(ONTOLOGY, DKGM_ONTOLOGY)} if dkgm_mode == "import" else set()
    for graph in (delivered, python.ontology):
        assert_dkgm_vocabulary(graph, ONTOLOGY, dkgm_mode)
        assert set(graph.subject_objects(OWL.imports)) == expected_imports
        assert not list(graph.triples((None, OWL.allValuesFrom, None)))
        assert not list(graph.triples((None, OWL.withRestrictions, None)))

        def resolve(sid):
            return BASE[sid] if iri_strategy == "id" else one_subject(graph, DCTERMS.identifier, Literal(sid))

        c_person = resolve("cPerson")
        c_org = resolve("cOrg")
        c_address = resolve("cAddress")
        a_age = resolve("aAge")
        a_code_iri = resolve("aCode")
        a_note = resolve("aNote")
        a_void_iri = resolve("aVoid")
        a_address = resolve("aAddress")
        e_target = resolve("eTarget")
        e_source = resolve("eSource")
        t_rating = resolve("tRating")

        # 1. Qualified data cardinalities: primitive attributes & datatype-valued relation.
        for prop, expected_range, expected_counts in (
            (a_age, XSD.int, {("exact", 0)}),
            (a_code_iri, XSD.string, {("min", 2), ("max", 5)}),
            (t_rating, XSD.double, {("max", 1)}),
        ):
            assert (prop, RDF.type, OWL.DatatypeProperty) in graph
            assert set(graph.objects(prop, RDFS.domain)) == {c_person}
            assert set(graph.objects(prop, RDFS.range)) == {expected_range}
            facts = cardinality_facts(graph, c_person, prop)
            assert {(k, n) for k, n, _, _ in facts} == expected_counts
            assert_cardinality_qualifiers(graph, facts, expected_range, predicate=OWL.onDataRange)
            assert not any(prop in pair for pair in graph.subject_objects(OWL.inverseOf))

        # 2. Unqualified data cardinalities: untyped (null) and void attributes.
        for prop, expected_counts in (
            (a_note, {("min", 1)}),
            (a_void_iri, {("exact", 0)}),
        ):
            assert (prop, RDF.type, OWL.DatatypeProperty) in graph
            assert set(graph.objects(prop, RDFS.domain)) == {c_person}
            assert not list(graph.objects(prop, RDFS.range))
            facts = cardinality_facts(graph, c_person, prop)
            assert {(k, n) for k, n, _, _ in facts} == expected_counts
            assert_cardinality_qualifiers(graph, facts, None, predicate=OWL.onDataRange)

        # 3. Retained #59 qualified object cardinalities: custom attribute & class-to-class relation.
        for owner, prop, expected_cls, expected_counts in (
            (c_person, a_address, c_address, {("exact", 1)}),
            (c_person, e_target, c_org, {("min", 1)}),
            (c_org, e_source, c_person, {("exact", 0)}),
        ):
            assert (prop, RDF.type, OWL.ObjectProperty) in graph
            assert set(graph.objects(prop, RDFS.domain)) == {owner}
            assert set(graph.objects(prop, RDFS.range)) == {expected_cls}
            facts = cardinality_facts(graph, owner, prop)
            assert {(k, n) for k, n, _, _ in facts} == expected_counts
            assert_cardinality_qualifiers(graph, facts, expected_cls, predicate=OWL.onClass)

    # Sidecar checksum must be computed over the final ontology bytes containing #67 restrictions.
    sidecar_path = destination.with_name(destination.stem + ".provenance.ttl")
    if provenance_mode == "sidecar":
        assert sidecar_path.is_file()
        sidecar = Graph().parse(sidecar_path, format="turtle")
        evidence = read_rdf_provenance(delivered, sidecar, "sidecar")
        roles = evidence["provenance_roles"]
        assert roles.get("output") and roles.get("source"), roles
        _assert_cli_sha256(sidecar, roles["output"][0], destination.read_bytes())
        _assert_cli_sha256(sidecar, roles["source"][0], source.read_bytes())
    else:
        assert not sidecar_path.exists()
