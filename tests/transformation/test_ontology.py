"""General domain output and source-container omission checks."""

from urllib.parse import urlsplit
from pathlib import Path
from types import SimpleNamespace
import io
import json
import copy
import errno
import os
import re
from collections import Counter

import pytest
import rdflib
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, XSD

from tests.support.invocation import (Diagnostic, ImplementationUnavailable, Operation, diagnostic_signatures,
                                     metadata_file_failure_diagnostic, ontology_serialization_error,
                                     read_rdf_provenance, relabel_native_diagnostic_for_harness,
                                     reports_older_ontology_retained, reports_ontology_delivery_cause,
                                     transformation_failure_diagnostic)
from tests.support.data import write_input, fixture_issues, source_element
from tests.support.dkgm import assert_dkgm_vocabulary
from tests.support.provenance import OUTPUT_DECLARATION, PROVENANCE_DECLARATIONS, SCHEMA, entity_declarations
from tests.support.rdf import assert_contains, assert_graph_equal, assert_selected_equal, load_graph, property_chains


BASE = Namespace("https://example.test/model#")
DKGM_ONTOLOGY = URIRef("https://w3id.org/directkg/vocab/dkgm")
POLICIES = ["strict", "tolerant", "best-effort"]
FIXED_PREDICATES = {RDF.type, RDFS.domain, RDFS.range, RDFS.label, DCTERMS.identifier,
                    RDFS.subClassOf, RDFS.subPropertyOf, OWL.inverseOf,
                    OWL.equivalentClass, OWL.equivalentProperty, OWL.propertyChainAxiom,
                    OWL.propertyDisjointWith}


def _assert_project_description_omitted(graph, annotations):
    """Actual source-project/fallback annotations, not all ontology comments.

    The binding reads their meaning from actual output; this helper only checks
    its RDF evidence. Independent generated metadata is outside this selection.
    """
    assert all(triple in graph for triple in annotations), "Description evidence is absent from the actual graph"
    assert not annotations, "Unexpected source-project description or fabricated fallback annotation"


def test_rdf_helper_project_description_omission_allows_independent_metadata():
    """Harness only: actual converter/semantic-reader execution is not claimed."""
    ontology = URIRef("urn:helper:ontology")
    graph = Graph()
    metadata = (ontology, RDFS.comment, Literal("The ontology contains one modeled class."))
    graph.add(metadata)
    _assert_project_description_omitted(graph, ())
    assert metadata in graph  # permitted metadata remains in the observed graph
    for text in ("", "sentinel_filename", "Fabricated project description"):
        value = Literal(text)
        triple = (ontology, DCTERMS.description, value)
        graph.add(triple)
        observed = (triple,)
        with pytest.raises(AssertionError):
            _assert_project_description_omitted(graph, observed)
        graph.remove(triple)
    with pytest.raises(AssertionError):
        _assert_project_description_omitted(graph, observed)  # reject invented RDF evidence


def test_rdf_helper_checks_graph_identity_and_ordered_lists():
    """Harness check only; this is not coverage of a DirectKG obligation."""
    first = Graph().parse(data='@prefix : <urn:test:> . :s :p [ :q "same" ] .', format="turtle")
    second = Graph().parse(data='@prefix other: <urn:test:> . _:renamed other:q "same" . other:s other:p _:renamed .', format="turtle")
    assert_graph_equal(first, second)
    wrong_literal = Graph().parse(data='@prefix : <urn:test:> . :s :p [ :q "different" ] .', format="turtle")
    with pytest.raises(AssertionError):
        assert_graph_equal(first, wrong_literal)
    forward = Graph().parse(data='@prefix : <urn:test:> . :chain :steps (:a :b) .', format="turtle")
    backward = Graph().parse(data='@prefix : <urn:test:> . :chain :steps (:b :a) .', format="turtle")
    with pytest.raises(AssertionError):
        assert_graph_equal(forward, backward)
    with pytest.raises(ValueError):
        assert_contains(first, second)
    ground = Graph().parse(data='@prefix : <urn:test:> . :a :b :c .', format="turtle")
    with pytest.raises(AssertionError):
        assert_contains(first, ground)
    selected = URIRef("urn:test:fixed")
    flexible = URIRef("urn:test:optional")
    left = Graph().parse(data='<urn:test:s> <urn:test:fixed> "same"; <urn:test:optional> "one".', format="turtle")
    right = Graph().parse(data='<urn:test:s> <urn:test:fixed> "same"; <urn:test:optional> "two".', format="turtle")
    assert_selected_equal(left, right, {selected})
    with pytest.raises(AssertionError):
        assert_selected_equal(left, right, {selected, flexible})
    pair = Graph().parse(data='<urn:test:a> <urn:test:pair> <urn:test:b>.', format="turtle")
    reciprocal = Graph().parse(data='<urn:test:b> <urn:test:pair> <urn:test:a>.', format="turtle")
    assert_selected_equal(pair, reciprocal, set(), {URIRef("urn:test:pair")})
    # Optional descriptive resources/types and unfixed comment text may vary
    # while the selected named-resource mapping remains the same.
    left = Graph().parse(data='''@prefix : <urn:test:> .
        @prefix owl: <http://www.w3.org/2002/07/owl#> .
        @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
        :a a owl:Class; rdfs:comment "first wording"; owl:disjointWith :b.
        :b a owl:Class. :metadata1 a :FirstMetadataType.''', format="turtle")
    right = Graph().parse(data='''@prefix : <urn:test:> .
        @prefix owl: <http://www.w3.org/2002/07/owl#> .
        @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
        :a a owl:Class, :AdditionalMetadataType; rdfs:comment "second wording".
        :b a owl:Class; owl:disjointWith :a. :metadata2 a :SecondMetadataType.''', format="turtle")
    roots = {URIRef("urn:test:a"), URIRef("urn:test:b")}
    for predicates in ({RDF.type}, {RDF.type, RDFS.subClassOf}):
        assert_selected_equal(left, right, predicates, {OWL.disjointWith},
                              subjects=roots, type_objects={OWL.Class})
    right.add((URIRef("urn:test:a"), RDFS.subClassOf, URIRef("urn:test:b")))
    with pytest.raises(AssertionError):
        assert_selected_equal(left, right, {RDF.type, RDFS.subClassOf}, {OWL.disjointWith},
                              subjects=roots, type_objects={OWL.Class})
    right.remove((URIRef("urn:test:b"), RDF.type, OWL.Class))
    with pytest.raises(AssertionError):
        assert_selected_equal(left, right, {RDF.type}, {OWL.disjointWith},
                              subjects=roots, type_objects={OWL.Class})


def test_core_asserted_domain_graph(run, source_path):
    """Rules: DK-GEN-01, DK-GEN-03, DK-IRI-02, DK-IRI-06, DK-IRI-09.

    The stored graph is a partial set of fixed ground triples under ID mode,
    not a whole-graph equality claim. Required comments and the import remain
    present in the actual graph; they are not stripped for comparison.
    """
    result = run(iri_strategy="id")
    assert result.outcome == "completed"
    assert result.configuration_error is None
    assert_contains(result.ontology, load_graph(source_path("shared/core_model", "expected.ttl")))
    for property_iri in (BASE.aAge, BASE.aNote, BASE.aAddress, BASE.eTarget, BASE.eSource):
        assert len(set(result.ontology.objects(property_iri, RDFS.domain))) == 1
    assert not list(result.ontology.objects(BASE.aNote, RDFS.range))
    for omitted in (BASE.projectOne, BASE.projectOne_root, BASE.rWorks, BASE.dInt):
        assert not any(result.ontology.triples((omitted, None, None)))
    assert not list(result.ontology.objects(XSD.int, RDFS.comment))
    assert not list(result.ontology.objects(XSD.int, DCTERMS.description))
    assert (DCTERMS.description, RDF.type, OWL.AnnotationProperty) not in result.ontology
    assert not any(isinstance(t, URIRef) and (str(t).startswith("http://purl.org/nemo/gufo") or str(t).startswith("https://w3id.org/ontouml")) for triple in result.ontology for t in triple)


@pytest.mark.parametrize("input_policy", POLICIES)
def test_generated_ontology_has_import_even_without_mereology(run, input_policy):
    """Rules: DK-GEN-01, DK-GEN-04, DK-IRI-01.

    The 2026-10-24 identity decision fixes the exact unversioned DKGM target.
    """
    result = run("shared/base_iri", input_policy=input_policy)
    assert result.outcome == "completed"
    ontology = URIRef("https://example.test/model")
    assert (ontology, RDF.type, OWL.Ontology) in result.ontology
    imports = set(result.ontology.objects(ontology, OWL.imports))
    assert DKGM_ONTOLOGY in imports
    assert any(isinstance(target, URIRef) and urlsplit(str(target)).scheme and not urlsplit(str(target)).fragment and not str(target).endswith("#") for target in imports)


@pytest.mark.parametrize("filename", ["input.json", "duplicate_views.json"])
@pytest.mark.parametrize("input_policy", POLICIES)
def test_organization_and_views_do_not_change_domain_output(run, filename, input_policy):
    """Rules: DK-GEN-01, DK-GEN-06, DK-IRI-09, DK-DIAG-05; §3.4 duplicate-ID scope."""
    plain = run(input_policy=input_policy)
    decorated = run("ontology/organization", filename, input_policy=input_policy)
    assert plain.outcome == decorated.outcome == "completed"
    assert (BASE.Person, RDF.type, OWL.Class) in plain.ontology
    # Compare fixed domain output, not optional metadata or unspecified generated
    # comment text across executions. Disjointness permits either pair direction.
    assert_selected_equal(decorated.ontology, plain.ontology, FIXED_PREDICATES, {OWL.disjointWith})
    assert diagnostic_signatures(decorated.diagnostics) == diagnostic_signatures(plain.diagnostics)
    assert not any(d.kind in {"omitted_package", "omitted_diagram", "unknown_information", "duplicate_id"} for d in decorated.diagnostics)
    for triple in decorated.ontology:
        for term in triple:
            assert "sentinel" not in str(term).casefold()
    for identifier in ("pkgNested", "pkgInner", "diagramOne", "viewOne", "shapeOne", "viewTwo", "shapeTwo", "viewOrg", "shapeOrg", "viewRelation", "pathRelation"):
        assert not list(decorated.ontology.subjects(DCTERMS.identifier, Literal(identifier)))


@pytest.mark.parametrize("input_policy", POLICIES)
def test_custom_assignments_are_omitted_and_cannot_supply_language(run, source_json, tmp_path, input_policy):
    """Rules: DK-GEN-07, DK-LBL-02, DK-DIAG-05, DK-CLS-01, DK-DIAG-17.

    One integrated dedicated-flag case checks that ignoring custom assignments
    does not disable the separately exported field. Its full matrix is Wave 2.
    """
    no_flag = run(input_policy=input_policy)
    document = source_json("shared/core_model")
    document["model"]["contents"][0]["isExtensional"] = True
    plain = run(path=write_input(tmp_path, document), input_policy=input_policy)
    assigned = run("ontology/custom_assignments", input_policy=input_policy)
    assert no_flag.outcome == plain.outcome == assigned.outcome == "completed"
    assert_selected_equal(assigned.ontology, plain.ontology, FIXED_PREDICATES, {OWL.disjointWith})
    assert diagnostic_signatures(assigned.diagnostics) == diagnostic_signatures(plain.diagnostics)
    assert set(plain.ontology.objects(BASE.Person, RDFS.comment)) != set(no_flag.ontology.objects(BASE.Person, RDFS.comment))
    assert_selected_equal(plain.ontology, no_flag.ontology, FIXED_PREDICATES, {OWL.disjointWith})
    assert any(d.kind == "extensionality" and d.severity == "INFO" and "cPerson" in d.identified_sources for d in assigned.diagnostics)
    assert not any(d.kind in {"omitted_custom_assignments", "unknown_information", "ambiguous_language"} for d in assigned.diagnostics)
    assert Literal("Person") in set(assigned.ontology.objects(BASE.Person, RDFS.label))
    assert not any(isinstance(term, Literal) and "CUSTOM_" in str(term) for triple in assigned.ontology for term in triple)


@pytest.mark.parametrize("input_policy", POLICIES)
def test_explicit_structures_are_mapped_without_semantic_validation(run, source_path, input_policy):
    """Rules: DK-GEN-01, DK-GEN-02, DK-DIAG-02, DK-DIAG-05; §3.4.

    All three classes are kinds with explicit specialization edges. The
    semantic tension with ultimate-sortal disjointness must not cause rejection.
    Class transitive closure is not required or forbidden by this assertion.
    """
    result = run("ontology/explicit_structures", iri_strategy="id", input_policy=input_policy)
    assert result.outcome == "completed"
    assert_contains(result.ontology, load_graph(source_path("ontology/explicit_structures", "expected.ttl")))
    assert not any(d.severity == "ERROR" or d.kind == "semantic_validation" for d in result.diagnostics)
    for identifier in ("gAlphaBeta", "gBetaGamma"):
        assert not any(result.ontology.triples((BASE[identifier], None, None)))
        assert not list(result.ontology.subjects(DCTERMS.identifier, Literal(identifier)))


@pytest.mark.parametrize("field,predicate", [("name", RDFS.label), ("description", DCTERMS.description)], ids=["project_name", "project_description"])
@pytest.mark.parametrize("carrier", ["plain", "localized", "project_language", "override"])
def test_project_text_is_preserved_on_ontology_with_language_resolution(run, source_json, tmp_path, field, predicate, carrier):
    """Rules: DK-GEN-08, DK-GEN-11, DK-LBL-01, DK-LBL-02, DK-IRI-09."""
    document = source_json("shared/source_text")
    first, second = "  <p>Project & café</p>\nOriginal.\t ", "\n<p>Projeto & original</p>  "
    options = {}
    if carrier in {"plain", "project_language"}:
        document[field] = first
        if carrier == "project_language":
            document["languages"] = ["pt-BR"]
        expected = {Literal(first, lang="pt-BR" if carrier == "project_language" else None)}
    else:
        document[field] = {"en": first, "pt-BR": second}
        document["languages"] = ["fr", "de"]
        if carrier == "override":
            options["language"] = "nl"
        expected = {Literal(first, lang="nl" if options else "en"), Literal(second, lang="nl" if options else "pt-BR")}
    result = run(path=write_input(tmp_path, document), iri_strategy="id", **options)
    assert result.outcome == "completed"
    ontology = URIRef("https://example.test/model")
    assert (ontology, RDF.type, OWL.Ontology) in result.ontology
    lexical = {first, second}
    assert {v for v in result.ontology.objects(ontology, predicate) if str(v) in lexical} == expected
    for value in expected:
        assert set(result.ontology.subjects(predicate, value)) == {ontology}
    if field == "description":
        for value in expected:
            assert not list(result.ontology.subjects(RDFS.comment, value))
        assert (DCTERMS.description, RDF.type, OWL.AnnotationProperty) in result.ontology
        baseline = run(
            path=write_input(tmp_path, {**document, "description": None}, "no_description.json"),
            iri_strategy="id",
            **options,
        )
        assert baseline.outcome == "completed"
        assert set(result.ontology.objects(ontology, DCTERMS.description)) - set(baseline.ontology.objects(ontology, DCTERMS.description)) == expected
        for pred in (DCTERMS.description, RDFS.comment):
            assert not list(result.ontology.subjects(pred, Literal("<p>Project & documentation.\nSecond line.</p>")))
    assert not any(BASE.projectOne in triple for triple in result.ontology)
    assert not list(result.ontology.subjects(DCTERMS.identifier, Literal("projectOne")))


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("field,predicate", [("name", RDFS.label), ("description", DCTERMS.description)], ids=["project_name", "project_description"])
@pytest.mark.parametrize("condition", ["absent", "null", "empty"])
def test_missing_project_text_has_no_fallback_annotation_or_diagnostic(run, source_json, tmp_path, input_policy, field, predicate, condition):
    """Rules: DK-GEN-08, DK-GEN-11, DK-LBL-02, DK-DIAG-05."""
    document = source_json("shared/base_iri")
    # Shared single-class input isolates source-project text from domain mapping.
    for key in ("name", "description"):
        document.pop(key, None)
    baseline = run(path=write_input(tmp_path, document, "absent_project_text.json"), iri_strategy="id", input_policy=input_policy)
    if condition != "absent":
        document[field] = None if condition == "null" else ""
    result = run(path=write_input(tmp_path, document, "sentinel_filename.json"), iri_strategy="id", input_policy=input_policy)
    assert baseline.outcome == result.outcome == "completed"
    ontology = URIRef("https://example.test/model")
    if field == "description":
        descriptions = set(result.ontology.objects(ontology, DCTERMS.description))
        assert descriptions == set(baseline.ontology.objects(ontology, DCTERMS.description)) == set()
        assert (DCTERMS.description, RDF.type, OWL.AnnotationProperty) not in result.ontology
        described = run(
            path=write_input(tmp_path, {**document, "description": "Explicit project description"}, "described_project.json"),
            iri_strategy="id",
            input_policy=input_policy,
        )
        assert described.outcome == "completed"
        assert (ontology, DCTERMS.description, Literal("Explicit project description")) in described.ontology
        assert (ontology, RDFS.comment, Literal("Explicit project description")) not in described.ontology
        assert (DCTERMS.description, RDF.type, OWL.AnnotationProperty) in described.ontology
        comments = set(result.ontology.objects(ontology, RDFS.comment))
        assert comments == set(baseline.ontology.objects(ontology, RDFS.comment))
        assert Literal("") not in descriptions and Literal("") not in comments
        assert not any(
            token in str(text).casefold()
            for text in descriptions | comments
            for token in ("sentinel", "absent_project_text", "root_container_sentinel", str(ontology).casefold())
        )
        assert not any(d.kind == "omitted_description" for d in result.diagnostics)
    else:
        assert not list(result.ontology.objects(ontology, predicate))
    assert diagnostic_signatures(result.diagnostics) == diagnostic_signatures(baseline.diagnostics)
    assert_selected_equal(result.ontology, baseline.ontology,
                          {RDF.type, RDFS.subClassOf, OWL.equivalentClass},
                          {OWL.disjointWith}, subjects={BASE.C17},
                          type_objects={OWL.Class, OWL.NamedIndividual, BASE.C17})
    for observation in (baseline, result):
        assert (BASE.C17, RDF.type, OWL.Class) in observation.ontology
        assert (BASE.C17, RDFS.label, Literal("Person")) in observation.ontology


@pytest.mark.parametrize("iri_strategy", ["name", "id"])
def test_project_name_changes_only_ontology_label(run, source_json, tmp_path, iri_strategy):
    """Rules: DK-GEN-08, DK-IRI-01, DK-IRI-02, DK-IRI-09."""
    document = source_json("shared/base_iri")
    document["name"] = "Original project"
    first = run(path=write_input(tmp_path, document, "first.json"), iri_strategy=iri_strategy)
    document["name"] = "Completely different project"
    second = run(path=write_input(tmp_path, document, "renamed.json"), iri_strategy=iri_strategy)
    assert first.outcome == second.outcome == "completed"
    ontology = URIRef("https://example.test/model")
    for result, text in [(first, "Original project"), (second, "Completely different project")]:
        assert set(result.ontology.subjects(RDF.type, OWL.Ontology)) == {ontology}
        assert set(result.ontology.objects(ontology, RDFS.label)) == {Literal(text)}
        assert not list(result.ontology.subjects(DCTERMS.identifier, Literal(document["id"])))
    target = BASE.C17 if iri_strategy == "id" else BASE.Person
    for observation in (first, second):
        assert (target, RDF.type, OWL.Class) in observation.ontology
        assert (target, RDFS.label, Literal("Person")) in observation.ontology
        assert {s for s in observation.ontology.subjects(RDF.type, OWL.Class) if isinstance(s, URIRef) and str(s).startswith(str(BASE))} == {target}
        identifiers = set(observation.ontology.subjects(DCTERMS.identifier, Literal("C17")))
        assert identifiers == ({target} if iri_strategy == "name" else set())
    assert_selected_equal(first.ontology, second.ontology,
                          {RDF.type, RDFS.subClassOf, OWL.equivalentClass,
                           RDFS.domain, RDFS.range}, {OWL.disjointWith},
                          subjects={target}, type_objects={OWL.Class, OWL.NamedIndividual, target})
    assert diagnostic_signatures(first.diagnostics) == diagnostic_signatures(second.diagnostics)


@pytest.mark.parametrize('resource,archived_version', [('vocabulary/latest/dkgm-vocabulary.ttl', None),
                                     ('vocabulary/versioned/dkgm-vocabulary-v0.1.0.ttl', '0.1.0'),
                                     ('vocabulary/versioned/dkgm-vocabulary-v0.1.1.ttl', '0.1.1')],
                         ids=['latest_vocabulary','versioned_vocabulary','versioned_0_1_1_vocabulary'])
def test_existing_mereology_vocabulary_has_relative_identity_complete_generic_axioms_and_no_gufo_alignment(resource, archived_version):
    """Rules: DK-GEN-04.

    Read-only conformance of the actual resource to the accepted concrete URI,
    namespace and retained release versions, with latest selected by the
    vocabulary publication contract. No network resolution claim.
    """
    root = Path(__file__).resolve().parents[2]
    graph=load_graph(root/resource)
    ontologies=set(graph.subjects(RDF.type,OWL.Ontology));assert len(ontologies)==1
    ontology=next(iter(ontologies));assert isinstance(ontology,URIRef) and not urlsplit(str(ontology)).fragment
    assert ontology == DKGM_ONTOLOGY
    version = archived_version
    if version is None:
        # The publication validator selects the highest numeric X.Y.Z from
        # versioned Turtle filenames. Never derive the expected version from
        # the latest graph's own metadata (or from the fixed embedded core).
        releases = []
        for path in (root / 'vocabulary/versioned').glob('*.ttl'):
            match = re.fullmatch(r'dkgm-vocabulary-v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)\.ttl', path.name)
            assert match is not None and path.is_file() and not path.is_symlink(), path
            releases.append(tuple(map(int, match.groups())))
        assert releases, 'No versioned DKGM Turtle releases found'
        version = '.'.join(map(str, max(releases)))
    assert set(graph.objects(ontology,OWL.versionIRI)) == {URIRef(str(DKGM_ONTOLOGY)+'/'+version)}
    vann=Namespace('http://purl.org/vocab/vann/')
    assert set(graph.objects(ontology,vann.preferredNamespacePrefix)) == {Literal('dkgm')}
    assert set(graph.objects(ontology,vann.preferredNamespaceUri)) == {Literal(str(DKGM_ONTOLOGY)+'#')}
    terms={name:URIRef(str(ontology)+'#'+name) for name in ('memberOf','subCollectionOf','subQuantityOf','componentOf')}
    for term in terms.values():
        assert (term,RDF.type,OWL.ObjectProperty) in graph
        assert (term,RDF.type,OWL.AsymmetricProperty) not in graph
        assert not any((parent,RDF.type,OWL.AsymmetricProperty) in graph for parent in graph.transitive_objects(term,RDFS.subPropertyOf))
    assert property_chains(graph,terms['memberOf'])=={(terms['memberOf'],terms['subCollectionOf'])}
    assert property_chains(graph,terms['subCollectionOf'])=={(terms['subCollectionOf'],terms['subCollectionOf'])}
    assert property_chains(graph,terms['subQuantityOf'])=={(terms['subQuantityOf'],terms['subQuantityOf'])}
    assert not property_chains(graph,terms['componentOf'])
    assert (terms['componentOf'],RDF.type,OWL.TransitiveProperty) not in graph
    logical={OWL.imports,OWL.equivalentProperty,OWL.equivalentClass,RDFS.subPropertyOf,
             RDFS.subClassOf,RDFS.domain,RDFS.range,OWL.inverseOf,OWL.sameAs,RDF.type,RDF.first}
    for s,p,o in graph:
        if p in logical or str(p).startswith(str(OWL)) or 'purl.org/nemo/gufo' in str(p).lower():
            assert not any(isinstance(term,URIRef) and 'purl.org/nemo/gufo' in str(term).lower() for term in (s,p,o))


@pytest.mark.parametrize('key',['shared/base_iri','shared/binary_relation'],ids=['no_relations','ordinary_relation'])
def test_generated_ontology_uses_observed_core_import_without_copying_generic_axioms(run,key):
    """Rules: DK-GEN-04, DK-GEN-01, DK-IRI-01."""
    result=run(key,iri_strategy='id')
    assert result.outcome=='completed'
    ontology=URIRef('https://example.test/model')
    assert set(result.ontology.objects(ontology,OWL.imports))=={DKGM_ONTOLOGY}
    assert set(result.ontology.objects(None,OWL.imports))=={DKGM_ONTOLOGY}
    assert isinstance(DKGM_ONTOLOGY,URIRef) and not urlsplit(str(DKGM_ONTOLOGY)).fragment
    assert_dkgm_vocabulary(result.ontology,ontology,'import')
    for name in ('memberOf','subCollectionOf','subQuantityOf','componentOf'):
        term=URIRef(str(DKGM_ONTOLOGY)+'#'+name)
        assert (term,RDF.type,OWL.ObjectProperty) not in result.ontology
        assert (term,RDF.type,OWL.AsymmetricProperty) not in result.ontology
        assert not list(result.ontology.objects(term,OWL.propertyChainAxiom))
    assert not list(result.ontology.triples((None,OWL.propertyChainAxiom,None)))
    # Read actual import evidence; external redirect behavior is a separate check.


def test_rdf_helper_property_chains_keep_order_and_anonymous_direction():
    """Harness only: real RDF lists, not a simulated conversion."""
    graph=Graph().parse(data='''@prefix : <urn:chain:> .
        @prefix owl: <http://www.w3.org/2002/07/owl#> .
        :p owl:propertyChainAxiom ([owl:inverseOf :left] :right).''',format='turtle')
    assert property_chains(graph,URIRef('urn:chain:p'))=={(('inverse',URIRef('urn:chain:left')),URIRef('urn:chain:right'))}
    assert property_chains(graph,URIRef('urn:chain:p'))!={(URIRef('urn:chain:right'),('inverse',URIRef('urn:chain:left')))}


# Wave provenance is recorded in the inventory, not in case or module names.
import hashlib
from datetime import datetime, timedelta, timezone
import yaml
from tests.support.data import fixture_path, load_yaml, source_element
from tests.support.invocation import Fault
from tests.support.rdf import one_object, rooted_graph

PROV = Namespace('http://www.w3.org/ns/prov#')
SPDX = Namespace('http://spdx.org/rdf/terms#')
DCAT = Namespace('http://www.w3.org/ns/dcat#')
MOD = Namespace('https://w3id.org/mod#')
ONTOLOGY = URIRef('https://example.test/model')
METADATA = 'shared/external_metadata'
SELECTED_METADATA = {'title':DCTERMS.title,'acronym':MOD.acronym,'contributor':DCTERMS.contributor,
                     'keyword':DCAT.keyword,'source':DCTERMS.source,'landingPage':DCAT.landingPage,'license':DCTERMS.license}
PROVENANCE_DEFAULTS = {'iri_strategy':'name','input_policy':'tolerant','stereotype_policy':'allow-custom',
                       'inverse_properties':'all','material_property_chains':'none','relation_labels':'source-only',
                       'omit_identifiers':False,'stereotype_relation_naming':True,'provenance':'embedded'}


def _external_graph(result):
    assert result.external_metadata_output is not None, 'Bind actual external-annotation evidence'
    graph=Graph()
    for triple in result.external_metadata_output:
        assert triple in result.ontology
        graph.add(triple)
    return graph


def _checksum(graph, entity, data):
    checksums=[node for node in graph.objects(entity,SPDX.checksum)
               if (node,SPDX.algorithm,SPDX.checksumAlgorithm_sha256) in graph]
    assert checksums, 'Missing SHA-256 SPDX checksum structure'
    for node in checksums:
        value=one_object(graph,node,SPDX.checksumValue)
        assert isinstance(value,Literal)
        assert str(value).lower()==hashlib.sha256(data).hexdigest()


def _role(result, name):
    assert result.provenance_roles is not None, 'Read roles from actual provenance evidence'
    values=result.provenance_roles.get(name,())
    assert values, name
    return values[0]


def _provenance(result, mode, source_bytes=None, metadata=None, *, ontology=ONTOLOGY):
    graph=result.ontology if mode=='embedded' else result.provenance
    assert isinstance(graph,Graph) and len(graph)>0
    activity=_role(result,'activity')
    assert isinstance(activity,(URIRef,BNode))
    assert (ontology,PROV.wasGeneratedBy,activity) in graph
    assert (activity,RDF.type,PROV.Activity) in graph
    agents=set(graph.objects(activity,PROV.wasAssociatedWith))
    software=[_role(result,'software')]
    assert software[0] in agents and (software[0],RDF.type,PROV.SoftwareAgent) in graph
    assert any((agent,RDF.type,URIRef(namespace+'SoftwareApplication')) in graph
               for agent in software for namespace in ('http://schema.org/','https://schema.org/'))
    assert any('directkg' in str(term).lower() for agent in software
               for triple in graph.triples((agent,None,None)) for term in (agent,triple[2]))
    versions=[value for agent in software for namespace in ('http://schema.org/','https://schema.org/')
              for value in graph.objects(agent,URIRef(namespace+'softwareVersion'))]
    assert versions and all(isinstance(value,Literal) and str(value) for value in versions)
    timestamps=list(graph.objects(activity,PROV.endedAtTime))
    assert timestamps
    for timestamp in timestamps:
        assert isinstance(timestamp,Literal)
        assert datetime.fromisoformat(str(timestamp).replace('Z','+00:00')).utcoffset().total_seconds()==0
    source=_role(result,'source');configuration=_role(result,'configuration')
    assert source!=configuration
    for entity in (source,configuration):
        assert (entity,RDF.type,PROV.Entity) in graph and (activity,PROV.used,entity) in graph
    if source_bytes is not None:_checksum(graph,source,source_bytes)
    text=result.configuration_literal
    assert (configuration,PROV.value,text) in graph
    assert isinstance(text,Literal) and isinstance(yaml.safe_load(str(text)),dict)
    assert list(graph.objects(configuration,DCTERMS.format)) and result.configuration_format=='yaml'
    assert result.configuration_controls is not None
    if metadata is not None:
        entity=_role(result,'metadata')
        assert entity not in {source,configuration}
        assert (entity,RDF.type,PROV.Entity) in graph and (activity,PROV.used,entity) in graph
        _checksum(graph,entity,metadata.read_bytes())
    assert not list(graph.triples((None,PROV.atLocation,None))), (
        f'Unexpected prov:atLocation triples: {list(graph.triples((None, PROV.atLocation, None)))!r}'
    )
    return graph,activity,str(text)


SCHEMA_NAME_PREDICATES = frozenset({URIRef('https://schema.org/name'), URIRef('http://schema.org/name')})
FORBIDDEN_LOCATION_PREDICATES = frozenset({
    PROV.atLocation,
    URIRef('https://schema.org/url'), URIRef('http://schema.org/url'),
    URIRef('https://schema.org/contentUrl'), URIRef('http://schema.org/contentUrl'),
    RDFS.seeAlso, OWL.sameAs, DCTERMS.identifier, PROV.hadPrimarySource,
})


def _assert_no_generated_artifact_locations(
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
    """Assert DK-GEN-10/DK-GEN-11 omission of local filesystem artifact locations and substitutes."""
    assert not list(graph.triples((None, PROV.atLocation, None))), (
        f'Unexpected prov:atLocation triples: {list(graph.triples((None, PROV.atLocation, None)))!r}'
    )
    assert not list(graph.subjects(RDF.type, PROV.Location))
    assert not list(graph.subjects(RDF.type, DCTERMS.Location))

    for role in ('source', 'metadata', 'output'):
        for entity in provenance_roles.get(role, ()):
            for pred in FORBIDDEN_LOCATION_PREDICATES:
                assert not list(graph.objects(entity, pred)), (role, pred, list(graph.objects(entity, pred)))

    config_entities = set(provenance_roles.get('configuration', ()))
    output_entities = set(provenance_roles.get('output', ()))
    allowed_external = set(allowed_external_triples)

    if allowed_output_filename is not None:
        assert '/' not in allowed_output_filename and '\\' not in allowed_output_filename
        assert output_entities, 'Expected concrete output entity in sidecar provenance'
        found_names = [
            obj for entity in output_entities
            for pred in SCHEMA_NAME_PREDICATES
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
            and predicate in SCHEMA_NAME_PREDICATES
            and obj == Literal(allowed_output_filename)
        ):
            continue
        for term in (subject, predicate, obj):
            text = str(term).casefold()
            assert 'file:' not in text, ('Unexpected file URI in provenance triple', (subject, predicate, obj))
            for token in forbidden_tokens:
                assert token not in text, (
                    'Unexpected artifact location token in provenance triple', token, (subject, predicate, obj)
                )

    if configuration_literal is not None:
        settings = yaml.safe_load(str(configuration_literal))
        assert isinstance(settings, dict)
        assert settings.get('metadata_file') == expected_metadata_config
        for key, value in settings.items():
            key_text = str(key).casefold()
            assert 'file:' not in key_text
            if key == 'metadata_file':
                if value is not None:
                    assert 'file:' not in str(value).casefold()
                continue
            val_text = '' if value is None else str(value).casefold()
            assert 'file:' not in val_text, (key, value)
            for token in forbidden_tokens:
                assert token not in key_text and token not in val_text, (key, value, token)


@pytest.mark.parametrize('mode',['none','embedded','sidecar'])
@pytest.mark.parametrize('language',[None,'fr'],ids=['source_languages','override'])
def test_external_selected_metadata_is_untagged_separate_and_independent_of_provenance(
        run, source_json, tmp_path, mode, language):
    """Rules: DK-GEN-04, DK-GEN-08, DK-GEN-09, DK-GEN-10, DK-GEN-11, DK-IRI-09, DK-LBL-02; §15.

    #58 A F1/F2 cover the exact declaration and import sets for this fixture.
    """
    document=source_json('shared/base_iri');document.update(name='Source Project',description='Source description',languages=['nl'])
    options={'language':language} if language else {}
    version = URIRef('urn:directkg:test:metadata-version')
    options['ontology_version_iri'] = str(version)
    result=run(path=write_input(tmp_path,document),metadata_file=fixture_path(METADATA,'metadata.yaml'),provenance=mode,**options)
    assert result.outcome=='completed'
    expected=load_graph(fixture_path('ontology/external_metadata','expected.ttl'))
    graph = result.ontology
    assert_contains(graph,expected);assert_graph_equal(_external_graph(result),expected)
    assert (ONTOLOGY,RDFS.label,Literal('Source Project',lang=language or 'nl')) in graph
    assert (ONTOLOGY,DCTERMS.description,Literal('Source description',lang=language or 'nl')) in graph
    assert (ONTOLOGY,RDFS.comment,Literal('Source description',lang=language or 'nl')) not in graph
    assert not list(graph.triples((None,RDFS.label,Literal('External Ontology Title'))))
    assert (BASE.Person, RDF.type, OWL.Class) in graph
    assert list(graph.objects(BASE.Person, RDFS.comment))
    assert (BASE.Person, DCTERMS.identifier, Literal('C17')) in graph
    assert (ONTOLOGY, OWL.versionIRI, version) in graph
    assert_dkgm_vocabulary(graph, ONTOLOGY, 'import')
    assert set(graph.subject_objects(OWL.imports)) == {(ONTOLOGY, DKGM_ONTOLOGY)}
    eligible = {DCTERMS.identifier, DCTERMS.description, *SELECTED_METADATA.values()}
    assert set(graph.subjects(RDF.type, OWL.AnnotationProperty)) == eligible
    if mode == 'sidecar':
        assert not list(result.provenance.subjects(RDF.type, OWL.AnnotationProperty))
    for _,_,value in expected:
        if isinstance(value,Literal):assert value.language is None
    if mode=='none':assert result.transformation_provenance_output==()
    else:_provenance(result,mode,metadata=fixture_path(METADATA,'metadata.yaml'))


@pytest.mark.parametrize('field',list(SELECTED_METADATA))
@pytest.mark.parametrize('state',['absent','null','empty'])
def test_optional_metadata_values_have_no_fabricated_annotation(run,source_json,tmp_path,field,state):
    """Rules: DK-GEN-09, DK-GEN-11."""
    data=load_yaml(METADATA);data.pop(field)
    if state!='absent':data[field]=None if state=='null' else ([] if field in {'contributor','keyword','source','landingPage'} else '')
    path=tmp_path/'metadata.yaml';path.write_text(yaml.safe_dump(data,allow_unicode=True),encoding='utf-8')
    result=run('shared/base_iri',metadata_file=path)
    assert result.outcome=='completed'
    external=_external_graph(result)
    assert not list(external.objects(ONTOLOGY,SELECTED_METADATA[field]))
    assert (SELECTED_METADATA[field], RDF.type, OWL.AnnotationProperty) not in result.ontology
    assert all(subject==ONTOLOGY for subject,_,_ in external)
    assert (BASE.Person,RDF.type,OWL.Class) in result.ontology


@pytest.mark.parametrize('landing',['https://example.test/single',['https://example.test/one','https://example.test/two']],ids=['single_iri','list_iris'])
@pytest.mark.parametrize('project_name',[None,'Project Name'],ids=['no_project_name','project_name'])
def test_external_title_does_not_supply_project_label_and_landing_page_accepts_both_shapes(run,source_json,tmp_path,landing,project_name):
    """Rules: DK-GEN-08, DK-GEN-09."""
    document=source_json('shared/base_iri');document['name']=project_name
    path=tmp_path/'metadata.yaml';path.write_text(yaml.safe_dump({'title':'Title Only','landingPage':landing}))
    result=run(path=write_input(tmp_path,document),metadata_file=path)
    assert result.outcome=='completed'
    assert (ONTOLOGY,DCTERMS.title,Literal('Title Only')) in result.ontology
    assert not list(result.ontology.triples((None,RDFS.label,Literal('Title Only'))))
    if project_name:assert (ONTOLOGY,RDFS.label,Literal(project_name)) in result.ontology
    values=[landing] if isinstance(landing,str) else landing
    assert set(_external_graph(result).objects(ONTOLOGY,DCAT.landingPage))=={URIRef(value) for value in values}


@pytest.mark.parametrize('input_policy',['strict','tolerant','best-effort'])
def test_ignored_metadata_fields_do_not_affect_languages_settings_or_validation(run,source_json,tmp_path,input_policy):
    """Rules: DK-GEN-09, DK-GEN-11, DK-LBL-02, DK-DIAG-05."""
    document=source_json('shared/base_iri');document['name']='Project Text';document['languages']=['nl']
    result=run(path=write_input(tmp_path,document),metadata_file=fixture_path(METADATA,'metadata/ignored/metadata.yaml'),input_policy=input_policy,provenance='embedded')
    assert result.outcome=='completed'
    assert (ONTOLOGY,RDFS.label,Literal('Project Text',lang='nl')) in result.ontology
    assert set(_external_graph(result))=={(ONTOLOGY,DCTERMS.title,Literal('Selected Title'))}
    assert not any('IGNORED_' in str(term) for triple in result.ontology for term in triple)
    assert not any(d.kind=='metadata_field' for d in result.diagnostics)
    for key,value in {**PROVENANCE_DEFAULTS,'input_policy':input_policy,'language':None,'dkgm_vocabulary':'import'}.items():assert result.configuration_controls[key]==value
    assert (BASE.Person,RDF.type,OWL.Class) in result.ontology


@pytest.mark.parametrize('location',['source_parent','working_directory'])
def test_metadata_is_never_discovered_without_an_explicit_request(run,source_json,tmp_path,location):
    """Rules: DK-GEN-09, DK-GEN-11."""
    directory=tmp_path if location=='working_directory' else tmp_path/'input_folder';directory.mkdir(exist_ok=True)
    (directory/'metadata.yaml').write_bytes(fixture_path(METADATA,'metadata.yaml').read_bytes())
    result=run(path=write_input(directory,source_json('shared/base_iri')))
    assert result.outcome=='completed' and result.external_metadata_output==()
    assert set(result.ontology.subjects(RDF.type, OWL.AnnotationProperty)).isdisjoint(SELECTED_METADATA.values())


@pytest.mark.parametrize('field,invalid',[('title',['not a string']),('acronym',{'bad':'shape'}),('contributor','https://example.test/person'),('contributor',['ALICE_NAME_NOT_AN_IRI']),
                                        ('keyword',[17]),('source',['not an IRI']),('landingPage',17),('license','not an IRI')],ids=['title','acronym','contributor','contributor_name','keyword','source','landingPage','license'])
@pytest.mark.parametrize('input_policy',['strict','tolerant','best-effort'])
def test_invalid_selected_metadata_follows_policy_without_losing_independent_fields(run,tmp_path,field,invalid,input_policy):
    """Rules: DK-GEN-09, DK-GEN-11, DK-DIAG-04, DK-DIAG-05."""
    data={field:invalid,('acronym' if field=='title' else 'title'):'KEPT_VALID_TEXT'}
    path=tmp_path/'metadata.yaml';path.write_text(yaml.safe_dump(data))
    result=run('shared/base_iri',metadata_file=path,input_policy=input_policy)
    assert any(d.severity=='ERROR' and d.kind=='metadata_field' for d in result.diagnostics)
    if input_policy!='best-effort':assert result.outcome=='aborted' and result.ontology is None
    else:
        assert result.outcome=='completed-with-errors'
        assert not list(_external_graph(result).objects(ONTOLOGY,SELECTED_METADATA[field]))
        kept = MOD.acronym if field == 'title' else DCTERMS.title
        assert (ONTOLOGY, kept, Literal('KEPT_VALID_TEXT')) in result.ontology
        assert (kept, RDF.type, OWL.AnnotationProperty) in result.ontology
        assert (SELECTED_METADATA[field], RDF.type, OWL.AnnotationProperty) not in result.ontology
        assert (BASE.Person,RDF.type,OWL.Class) in result.ontology


@pytest.mark.parametrize('source_id,property_type,value_range', [
    pytest.param('aAddress', OWL.ObjectProperty, URIRef(f'{DCTERMS}cAddress'), id='object_property'),
    pytest.param('aAge', OWL.DatatypeProperty, XSD.int, id='data_property'),
])
def test_external_annotation_declaration_respects_logical_property_typing(
        run, source_json, tmp_path, source_id, property_type, value_range):
    """Rules: DK-GEN-09, DK-GEN-11, DK-ATT-01, DK-IRI-01, DK-IRI-05."""
    document = source_json('shared/core_model')
    source_element(document, source_id)['id'] = 'title'
    assert not fixture_issues(document)
    source = write_input(tmp_path, document)
    metadata = tmp_path / 'metadata.yaml'
    metadata.write_text(yaml.safe_dump({'title': 'Kept title', 'license': 'urn:directkg:test:license'}))
    options = {'base_iri': str(DCTERMS), 'iri_strategy': 'id', 'dkgm_vocabulary': 'none'}
    baseline = run(path=source, **options)
    selected = run(path=source, metadata_file=metadata, **options)
    assert baseline.outcome == selected.outcome == 'completed'
    assert diagnostic_signatures(baseline.diagnostics) == diagnostic_signatures(selected.diagnostics)

    graph = selected.ontology
    assert set(graph.objects(DCTERMS.title, RDF.type)) == {property_type}
    assert set(graph.objects(DCTERMS.title, RDFS.domain)) == {URIRef(f'{DCTERMS}cPerson')}
    assert set(graph.objects(DCTERMS.title, RDFS.range)) == {value_range}
    ontology = URIRef(str(DCTERMS))
    additions = {
        (ontology, DCTERMS.title, Literal('Kept title')),
        (ontology, DCTERMS.license, URIRef('urn:directkg:test:license')),
        (DCTERMS.license, RDF.type, OWL.AnnotationProperty),
    }
    expected = Graph() + baseline.ontology
    for triple in additions:
        expected.add(triple)
    assert_graph_equal(graph, expected)


@pytest.mark.parametrize('predicate,role_type,source_id,existing_type', [
    pytest.param(PROV.used, OWL.ObjectProperty, 'aAddress', OWL.ObjectProperty, id='compatible_object'),
    pytest.param(PROV.used, OWL.ObjectProperty, 'aAge', OWL.DatatypeProperty, id='conflicting_data'),
    pytest.param(SCHEMA.name, OWL.DatatypeProperty, 'aAge', OWL.DatatypeProperty, id='compatible_data'),
    pytest.param(SCHEMA.name, OWL.DatatypeProperty, 'aAddress', OWL.ObjectProperty, id='conflicting_object'),
])
def test_embedded_provenance_respects_existing_property_typing(
        run, invoke, source_json, tmp_path, predicate, role_type, source_id, existing_type):
    """Rules: DK-GEN-10, DK-ATT-01, DK-IRI-01, DK-IRI-05. #58 Problem C."""
    base, separator, identifier = str(predicate).rpartition('#' if predicate == PROV.used else '/')
    document = source_json('shared/core_model')
    source_element(document, source_id)['id'] = identifier
    assert not fixture_issues(document)
    source = write_input(tmp_path, document)
    options = {'base_iri': base + separator, 'iri_strategy': 'id', 'dkgm_vocabulary': 'none'}
    baseline = run(path=source, **options)
    result = run(path=source, provenance='embedded', **options)
    assert baseline.outcome == result.outcome == 'completed'
    assert diagnostic_signatures(baseline.diagnostics) == diagnostic_signatures(result.diagnostics)

    graph = result.ontology
    assert_contains(graph, baseline.ontology)
    assert set(graph.objects(predicate, RDF.type)) == {existing_type}
    assert entity_declarations(graph) == entity_declarations(baseline.ontology) | (
        PROVENANCE_DECLARATIONS - {(predicate, RDF.type, role_type)}
    )
    ontology = URIRef(base if separator == '#' else base + separator)
    _provenance(result, 'embedded', source.read_bytes(), ontology=ontology)
    software = _role(result, 'software')
    assert any(isinstance(name, Literal) and 'directkg' in str(name).casefold()
               for name in graph.objects(software, SCHEMA.name))
    version = invoke.inspect_controls().software_version
    assert version and result.software_version == version
    assert any(isinstance(value, Literal) and str(value) == version
               for value in graph.objects(software, SCHEMA.softwareVersion))
    for key, value in {**options, 'provenance': 'embedded'}.items():
        assert result.configuration_controls[key] == value


@pytest.mark.parametrize('mode', ['none', 'sidecar'])
@pytest.mark.parametrize('local_name,source_id,kind', [
    pytest.param('format', 'aAge', OWL.DatatypeProperty, id='format'),
    pytest.param('isFormatOf', 'aAddress', OWL.ObjectProperty, id='is_format_of'),
])
def test_model_owned_dcterms_declaration_stays_out_of_main_graph_provenance(
        run, source_json, tmp_path, mode, local_name, source_id, kind):
    """Rules: DK-GEN-10, DK-ATT-01, DK-IRI-01, DK-IRI-05. #58 Problem C F2."""
    document = source_json('shared/core_model')
    source_element(document, source_id)['id'] = local_name
    assert not fixture_issues(document)
    source = write_input(tmp_path, document)
    result = run(path=source, base_iri=str(DCTERMS), iri_strategy='id', provenance=mode)
    assert result.outcome == 'completed'
    assert (DCTERMS[local_name], RDF.type, kind) in result.ontology
    main_evidence = read_rdf_provenance(result.ontology, provenance_mode=mode)
    assert main_evidence['transformation_provenance_output'] == ()
    if mode == 'sidecar':
        _provenance(result, mode, source.read_bytes(), ontology=URIRef(str(DCTERMS)))
        assert Counter(result.transformation_provenance_output) == Counter(result.provenance)
    else:
        assert result.provenance is None and result.transformation_provenance_output == ()


@pytest.mark.parametrize('failure',['missing','permission','malformed','invalid_date','root_list','root_null','root_scalar'])
@pytest.mark.parametrize('input_policy',['strict','tolerant','best-effort'])
def test_metadata_file_failure_aborts_or_omits_every_external_contribution_without_salvage(invoke,source_json,tmp_path,failure,input_policy):
    """Rules: DK-GEN-04, DK-GEN-08, DK-GEN-09, DK-GEN-10, DK-DIAG-04, DK-DIAG-05."""
    document=source_json('shared/base_iri');document.update(name='Kept Project',description='Kept Description')
    metadata=tmp_path/'metadata.yaml';faults=()
    if failure=='permission':metadata.write_text('title: NOT_INGESTED');faults=(Fault('metadata','read',metadata),)
    elif failure=='malformed':metadata.write_text('title: NOT_INGESTED\nlicense: [')
    elif failure=='invalid_date':metadata.write_text('title: 2026-02-30\nkeyword:\n  - NOT_INGESTED\n',encoding='utf-8')
    elif failure=='root_list':metadata.write_bytes(fixture_path(METADATA,'metadata/root_list/metadata.yaml').read_bytes())
    elif failure=='root_null':metadata.write_text('null\n')
    elif failure=='root_scalar':metadata.write_text('42\n')
    source=write_input(tmp_path,document)
    result=invoke.convert(source,options={'base_iri':str(BASE),'metadata_file':metadata,'provenance':'embedded','input_policy':input_policy},workdir=tmp_path,faults=faults)
    assert any(d.kind=='metadata_input' and d.severity=='ERROR' and
               ('conversion_aborted' if input_policy!='best-effort' else 'external_metadata_omitted') in d.facts for d in result.diagnostics)
    assert all(d.code!='INTERNAL_TRANSFORMATION_FAILURE' for d in result.diagnostics)
    if failure in {'permission','invalid_date'}:
        if failure=='permission':assert metadata.read_text(encoding='utf-8')=='title: NOT_INGESTED'
        native=invoke.report_content(result)
        assert all(record[1]!='INTERNAL_TRANSFORMATION_FAILURE' for record in native.events)
        expected_kind='unreadable' if failure=='permission' else 'malformed'
        assert any(metadata_file_failure_diagnostic(record,metadata,expected_kind,aborted=(input_policy!='best-effort'))
                   for record in native.events)
    if input_policy!='best-effort':assert result.outcome=='aborted' and result.ontology is None
    else:
        assert result.outcome=='completed-with-errors' and result.external_metadata_output==()
        assert (ONTOLOGY,RDF.type,OWL.Ontology) in result.ontology
        assert (ONTOLOGY,OWL.imports,DKGM_ONTOLOGY) in result.ontology
        assert (BASE.Person,RDF.type,OWL.Class) in result.ontology
        assert not list(result.ontology.objects(ONTOLOGY,DCTERMS.title))
        assert not list(result.ontology.objects(ONTOLOGY,DCAT.keyword))
        assert not any('NOT_INGESTED' in str(term) or '2026-02-30' in str(term) for triple in result.ontology for term in triple)
        assert (ONTOLOGY,RDFS.label,Literal('Kept Project')) in result.ontology
        assert (ONTOLOGY,DCTERMS.description,Literal('Kept Description')) in result.ontology
        assert (ONTOLOGY,RDFS.comment,Literal('Kept Description')) not in result.ontology
        assert (DCTERMS.description,RDF.type,OWL.AnnotationProperty) in result.ontology
        _provenance(result,'embedded',source.read_bytes())
        # A parsed non-mapping root fails metadata validation; it does not
        # establish that the input artifact was never read or parsed.
        if failure in {'missing','permission','malformed','invalid_date'}:
            assert result.configuration_controls.get('metadata_file')==str(metadata)
            assert not result.provenance_roles.get('metadata',())
    if faults:
        assert any(op.kind=='metadata' and op.operation=='read' and op.path==metadata
                   and op.failed and op.raw is not None
                   and op.raw.get('error_type')=='PermissionError'
                   and op.raw.get('errno')==errno.EACCES
                   for op in result.operations or ())


def test_metadata_valid_yaml_date_uses_field_validation_while_invalid_date_is_whole_file_failure(
        invoke, source_json, tmp_path):
    """Rules: DK-GEN-01, DK-GEN-03, DK-GEN-04, DK-GEN-08, DK-GEN-09, DK-GEN-10, DK-DIAG-04, DK-DIAG-05.

    C2 boundary: a valid YAML date scalar parses into a mapping and stays
    field-level (METADATA_FIELD, sibling retained, metadata provenance recorded),
    whereas an unquoted invalid calendar date fails YAML value construction as
    a whole-file failure (METADATA_INPUT, sibling omitted, no metadata provenance).
    """
    document = source_json('shared/core_model')
    document.update(name='Kept Core Project', description='Kept Core Description')
    assert not fixture_issues(document)
    source = write_input(tmp_path, document)

    valid_yaml_dir = tmp_path / 'valid_yaml_date'
    valid_yaml_dir.mkdir()
    valid_yaml_meta = valid_yaml_dir / 'metadata.yaml'
    valid_yaml_meta.write_text('title: 2026-02-28\nkeyword:\n  - KEPT_SIBLING\n', encoding='utf-8')
    parsed_result = invoke.convert(
        source,
        options={'base_iri': str(BASE), 'metadata_file': valid_yaml_meta,
                 'provenance': 'embedded', 'input_policy': 'best-effort'},
        workdir=valid_yaml_dir,
    )
    assert parsed_result.outcome == 'completed-with-errors'
    assert any(d.kind == 'metadata_field' and d.severity == 'ERROR' for d in parsed_result.diagnostics)
    assert not any(d.kind == 'metadata_input' or d.code == 'INTERNAL_TRANSFORMATION_FAILURE'
                   for d in parsed_result.diagnostics)
    assert set(_external_graph(parsed_result)) == {(ONTOLOGY, DCAT.keyword, Literal('KEPT_SIBLING'))}
    assert not list(parsed_result.ontology.objects(ONTOLOGY, DCTERMS.title))
    _provenance(parsed_result, 'embedded', source.read_bytes(), metadata=valid_yaml_meta)

    invalid_date_dir = tmp_path / 'invalid_date'
    invalid_date_dir.mkdir()
    invalid_date_meta = invalid_date_dir / 'metadata.yaml'
    invalid_date_meta.write_text('title: 2026-02-30\nkeyword:\n  - NOT_INGESTED\n', encoding='utf-8')
    failed_result = invoke.convert(
        source,
        options={'base_iri': str(BASE), 'metadata_file': invalid_date_meta,
                 'provenance': 'embedded', 'input_policy': 'best-effort'},
        workdir=invalid_date_dir,
    )
    assert failed_result.outcome == 'completed-with-errors'
    assert failed_result.external_metadata_output == ()
    assert any(d.kind == 'metadata_input' and d.severity == 'ERROR' and 'external_metadata_omitted' in d.facts
               for d in failed_result.diagnostics)
    assert not any(d.kind == 'metadata_field' or d.code == 'INTERNAL_TRANSFORMATION_FAILURE'
                   for d in failed_result.diagnostics)
    native = invoke.report_content(failed_result)
    assert any(metadata_file_failure_diagnostic(record, invalid_date_meta, 'malformed', aborted=False)
               for record in native.events)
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
        assert triple in failed_result.ontology
    assert not list(failed_result.ontology.objects(ONTOLOGY, DCTERMS.title))
    assert not list(failed_result.ontology.objects(ONTOLOGY, DCAT.keyword))
    assert not any('NOT_INGESTED' in str(term) or '2026-02-30' in str(term)
                   for triple in failed_result.ontology for term in triple)
    _provenance(failed_result, 'embedded', source.read_bytes())
    assert failed_result.configuration_controls.get('metadata_file') == str(invalid_date_meta)
    assert not failed_result.provenance_roles.get('metadata', ())


@pytest.mark.parametrize('input_policy', POLICIES)
def test_unrelated_value_error_during_transformation_remains_internal_failure_with_metadata_file(
        invoke, source_path, tmp_path, input_policy):
    """Rules: DK-GEN-09, DK-DIAG-04, DK-DIAG-05; §15.

    C2 recovery boundary: translating yaml.safe_load() ValueError must not
    reclassify unrelated ValueError exceptions elsewhere in transformation.
    """
    metadata = tmp_path / 'metadata.yaml'
    metadata.write_text('title: Valid External Title\n', encoding='utf-8')
    result = invoke.convert(
        source_path('shared/base_iri'),
        options={'base_iri': str(BASE), 'metadata_file': metadata,
                 'provenance': 'embedded', 'input_policy': input_policy},
        workdir=tmp_path,
        faults=(Fault('transformation', 'emit_metadata'),),
    )
    assert result.conversion_started is True
    assert result.outcome == 'aborted'
    assert result.ontology is None and result.provenance is None
    assert not any(d.kind in {'metadata_input', 'metadata_field'} for d in result.diagnostics)
    failure = result.execution_trace['transformation_failure']
    native = invoke.report_content(result)
    assert native.outcome == 'aborted'
    assert any(code == 'INTERNAL_TRANSFORMATION_FAILURE'
               and transformation_failure_diagnostic(severity, message, effect, failure['cause'], stage='emit_metadata')
               for severity, code, message, effect, _, _ in native.events)


@pytest.mark.parametrize('suffix',['json','ttl','ion'])
def test_external_metadata_mechanism_does_not_accept_other_file_formats(run,tmp_path,suffix):
    """Rules: DK-GEN-09, DK-DIAG-04, DK-DIAG-05; §15. RD-04 Decision 2 (Q3-A)."""
    path=tmp_path/('metadata.'+suffix);path.write_text('{"title":"UNSUPPORTED_FORMAT_TITLE"}')
    result=run('shared/base_iri',metadata_file=path,input_policy='best-effort')
    assert result.configuration_error is not None
    assert result.conversion_started is False
    assert result.outcome is None and result.ontology is None and result.diagnostics==()


@pytest.mark.parametrize('mode',[None,'none','embedded','sidecar'],ids=['default_embedded','none','embedded','sidecar'])
def test_provenance_modes_keep_domain_output_and_expose_actual_execution_records(invoke,source_path,tmp_path,mode):
    """Rules: DK-GEN-09, DK-GEN-10, DK-GEN-11."""
    options={'base_iri':str(BASE),'metadata_file':fixture_path(METADATA,'metadata.yaml')}
    if mode is not None:options['provenance']=mode
    before=datetime.now(timezone.utc).replace(microsecond=0)
    result=invoke.convert(source_path('shared/base_iri'),options=options,workdir=tmp_path)
    after=datetime.now(timezone.utc).replace(microsecond=0)+timedelta(seconds=1)
    assert result.outcome=='completed'
    assert (BASE.Person,RDF.type,OWL.Class) in result.ontology
    assert_contains(result.ontology,load_graph(fixture_path('ontology/external_metadata','expected.ttl')))
    assert result.directkg_metadata_predicates==()
    if mode=='none':assert result.transformation_provenance_output==()
    else:
        actual=mode or 'embedded'
        graph,_,_=_provenance(result,actual,source_path('shared/base_iri').read_bytes(),fixture_path(METADATA,'metadata.yaml'))
        version=invoke.inspect_controls().software_version
        assert version and result.software_version==version
        completion=list(graph.objects(_role(result,'activity'),PROV.endedAtTime))
        assert any(before<=datetime.fromisoformat(str(t).replace('Z','+00:00'))<=after for t in completion)
        if actual=='sidecar':
            assert result.transformation_provenance_output is not None
            assert not list(result.ontology.objects(ONTOLOGY,PROV.wasGeneratedBy))
            assert result.sidecar_writes==()
            assert not list(tmp_path.glob('*.provenance.ttl'))
            serialized=invoke.serialize(result,target='provenance')
            assert serialized.failure is None and serialized.data is not None
            assert_graph_equal(Graph().parse(data=serialized.data,format='turtle'),graph)
        else:
            assert result.output_artifact_output==() and result.embedded_output_configuration==()


@pytest.mark.parametrize('mode',['embedded','sidecar'])
def test_input_digests_use_exact_bytes_and_configuration_is_deterministic_in_distinct_executions(invoke,source_json,tmp_path,mode):
    """Rules: DK-GEN-10, DK-CONF-01."""
    import json
    document=source_json('shared/base_iri')
    source=tmp_path/'input.json';source.write_bytes(json.dumps(document,ensure_ascii=False,separators=(',',':')).encode()+b'\r\n')
    options={'base_iri':str(BASE),'provenance':mode}
    results=[];records=[]
    for _ in range(2):
        result=invoke.convert(source,options=options,workdir=tmp_path)
        results.append(result);records.append(_provenance(result,mode,source.read_bytes()))
    # Named activities are globally comparable. Blank-node labels belong to
    # their own output graph scopes and must not be compared across executions.
    if all(isinstance(record[1],URIRef) for record in records):assert records[0][1]!=records[1][1]
    assert records[0][2]==records[1][2]  # only the configuration literal, not whole RDF/text
    for result in results:
        for key,value in {**PROVENANCE_DEFAULTS,'provenance':mode,'base_iri':str(BASE)}.items():assert result.configuration_controls[key]==value
    changed=source.read_bytes()+b' \n';source.write_bytes(changed)
    third=invoke.convert(source,options=options,workdir=tmp_path)
    _provenance(third,mode,changed)
    assert third.configuration_controls==results[0].configuration_controls
    configured={**options,'iri_strategy':'id','input_policy':'best-effort','stereotype_policy':'require-known',
                'inverse_properties':'none','stereotype_relation_naming':False,'relation_labels':'generated',
                'material_property_chains':'preserve-conflicting-constraints','language':'fr','omit_identifiers':True}
    fourth=invoke.convert(source,options=configured,workdir=tmp_path)
    assert fourth.outcome=='completed'
    _provenance(fourth,mode,changed)
    for key,value in configured.items():assert fourth.configuration_controls[key]==value


@pytest.mark.parametrize('mode', ['none', 'embedded', 'sidecar'])
@pytest.mark.parametrize('path_form', ['path_object', 'path_string'])
def test_file_source_preserves_exact_consumed_bytes_and_programmatic_graphs(invoke, source_json, tmp_path, mode, path_form):
    """Rules: DK-GEN-10, DK-CLS-01; §3.2, §15. RD-05 file-only input rules 1–4.

    Equivalent parsed JSON has different whitespace, escaping and byte digests.
    A later change to the file must not replace the bytes actually consumed.
    Provenance content is checked independently of whether a programmatic
    graph view is exposed alongside the ontology.
    """
    document = source_json('shared/base_iri')
    source_element(document, 'C17')['name'] = 'Málaga'
    assert not fixture_issues(document)
    variants = (
        json.dumps(document, ensure_ascii=False, separators=(',', ':')).encode('utf-8') + b'\n',
        json.dumps(document, ensure_ascii=True, indent=2).replace('\n', '\r\n').encode('utf-8') + b'\r\n \t',
    )
    assert variants[0] != variants[1] and json.loads(variants[0]) == json.loads(variants[1]) == document
    for index, payload in enumerate(variants):
        path = tmp_path / f'source_{index}.json'
        path.write_bytes(payload)
        source = str(path) if path_form == 'path_string' else path
        result = invoke.convert(source, options={'base_iri': str(BASE), 'iri_strategy': 'id', 'provenance': mode}, workdir=tmp_path)
        assert result.outcome == 'completed'
        assert (BASE.C17, RDF.type, OWL.Class) in result.ontology
        assert (BASE.C17, RDFS.label, Literal('Málaga')) in result.ontology
        assert not any(event.severity == 'ERROR' for event in result.diagnostics)
        path.write_bytes(payload + b' \n')  # change after completed conversion, before reading provenance
        if mode == 'none':
            for graph in (result.ontology, result.provenance):
                if graph is not None:
                    assert isinstance(graph, Graph)
                    assert not list(graph.subjects(RDF.type, PROV.Activity))
                    assert not list(graph.triples((None, PROV.used, None)))
                    assert not invoke.read_source_artifacts(graph)
        else:
            graph = result.ontology if mode == 'embedded' else result.provenance
            assert isinstance(graph, Graph)
            artifacts = invoke.read_source_artifacts(graph)
            assert artifacts, 'Actual provenance must identify the consumed source file'
            for artifact in artifacts:
                assert (artifact, RDF.type, PROV.Entity) in graph
                assert any((activity, RDF.type, PROV.Activity) in graph for activity in graph.subjects(PROV.used, artifact))
                _checksum(graph, artifact, payload)
            if mode == 'sidecar':
                assert not list(result.ontology.subjects(RDF.type, PROV.Activity))
        assert not list(tmp_path.glob('*.provenance.ttl'))  # programmatic output stays available without automatic delivery


@pytest.mark.parametrize('mode', ['none', 'embedded', 'sidecar'])
@pytest.mark.parametrize('representation', ['mapping', 'json_text', 'json_bytes', 'text_stream', 'byte_stream', 'missing'])
def test_fileless_source_substitutes_are_rejected_in_every_provenance_mode(invoke, source_json, tmp_path, mode, representation):
    """Rules: DK-GEN-10, DK-DIAG-01, DK-DIAG-04, DK-DIAG-05; §3.2, §15. RD-05 file-only rules and RD-04 Decision 2 (Q3-A).

    Non-path Python source arguments outside str | os.PathLike must be rejected
    pre-conversion as a configuration error (no conversion start, no outcome,
    and no conversion-diagnostics report).
    """
    document = source_json('shared/base_iri')
    assert not fixture_issues(document)
    payload = json.dumps(document, ensure_ascii=False).encode('utf-8')
    (tmp_path / 'input.json').write_bytes(payload)  # an unrelated file cannot substitute for the supplied input
    forms = {'mapping': document, 'json_text': payload.decode('utf-8'), 'json_bytes': payload,
             'text_stream': io.StringIO(payload.decode('utf-8')), 'byte_stream': io.BytesIO(payload), 'missing': None}
    attempt = invoke.attempt_source_input(forms[representation],
        options={'base_iri': str(BASE), 'provenance': mode}, workdir=tmp_path)
    if attempt.rejection is not None:
        assert isinstance(attempt.rejection, Exception) and attempt.observation is None
    else:
        result = attempt.observation
        assert result is not None and result.ontology is None
        if representation == 'json_text':
            # A str is inside str | os.PathLike, so it is treated as a source path and aborts as unreadable.
            assert result.configuration_error is None
            assert result.conversion_started is True
            assert result.outcome == 'aborted'
            assert any(event.code == 'UNPROCESSABLE_DOCUMENT' and event.severity == 'ERROR'
                       for event in result.diagnostics)
        else:
            assert result.configuration_error is not None
            assert result.conversion_started is False
            assert result.outcome is None and result.diagnostics == ()
    assert not list(tmp_path.glob('*.provenance.ttl'))


def test_source_input_surface_has_no_fileless_or_checksum_extension(invoke):
    """Rules: DK-GEN-10; §3.2, §15. RD-05 file-only input rules 2, 4."""
    surface = invoke.inspect_source_input_surface()
    assert surface.raw is not None
    assert surface.extensions == ()


@pytest.mark.parametrize('mode',['embedded','sidecar'])
@pytest.mark.parametrize('input_policy',['strict','tolerant','best-effort'])
def test_required_provenance_failure_aborts_independently_of_input_policy(invoke,source_path,tmp_path,mode,input_policy):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05.

    RD-04 e62454b98933a6ba6cb5890084fa7353d671c5a5 stabilizes REQUIRED_PROVENANCE.
    """
    fault=Fault('provenance','construct')
    result=invoke.convert(source_path('shared/base_iri'),options={'base_iri':str(BASE),'provenance':mode,'input_policy':input_policy},workdir=tmp_path,faults=(fault,))
    assert result.outcome=='aborted' and result.ontology is None
    assert any(d.kind=='required_provenance' and d.severity=='ERROR' and d.code=='REQUIRED_PROVENANCE'
               for d in result.diagnostics)
    assert any(op.kind=='provenance' and op.failed and op.raw is not None for op in result.operations or ())
    assert invoke.read_outcome(result)=='aborted'
    assert invoke.read_ontology(result) is None
    assert diagnostic_signatures(invoke.read_diagnostics(result))==diagnostic_signatures(result.diagnostics)


@pytest.mark.parametrize('fault_kind',['provenance'])
def test_none_avoids_provenance_only_operations_and_optional_enrichment_failure_is_nonfatal(invoke,source_path,tmp_path,fault_kind):
    """Rules: DK-GEN-10.

    The former optional_enrichment parameter row targeted the removed local
    filesystem location helper and is retired under #54; the provenance row
    preserves none-mode avoidance of provenance-only construction.
    """
    result=invoke.convert(source_path('shared/base_iri'),options={'base_iri':str(BASE),'provenance':'none'},workdir=tmp_path,faults=(Fault(fault_kind,'construct'),))
    assert result.outcome in {'completed','completed-with-errors'} and result.ontology is not None
    assert result.operations is not None
    assert not any(op.kind=='provenance' for op in result.operations)
    assert result.transformation_provenance_output==()


@pytest.mark.parametrize('mode',[None,'none','embedded','sidecar'],ids=['default_embedded','none','embedded','sidecar'])
@pytest.mark.parametrize('path_form',['relative','absolute'])
@pytest.mark.parametrize('with_metadata',[False,True],ids=['without_metadata','with_metadata'])
def test_provenance_omits_local_filesystem_locations_and_keeps_required_records(
        invoke, source_json, tmp_path, monkeypatch, mode, path_form, with_metadata):
    """Rules: DK-GEN-08, DK-GEN-09, DK-GEN-10, DK-GEN-11, DK-DIAG-04, DK-DIAG-05; §15.

    #54 (f115dbe04ace1bb5e9d550886fb564e52c234a4f): automatically generated
    local filesystem prov:atLocation statements and substitute representations
    must be omitted for source JSON, supplied metadata.yaml, and concrete
    sidecar output artifacts across relative and absolute paths, while
    retaining all required provenance records, sidecar filename, exact-byte
    digests, effective configuration, caller metadata, and mode boundaries.
    #58 Problem C adds the exact local declaration sets across these graphs.
    """
    run_root = tmp_path / 'run_root'
    src_dir = run_root / 'src_loc_sentinel'
    meta_dir = run_root / 'meta_loc_sentinel'
    out_dir = run_root / 'out_loc_sentinel'
    for directory in (src_dir, meta_dir, out_dir):
        directory.mkdir(parents=True)

    document = source_json('shared/base_iri')
    document.update(name='Caller Project Name', description='Caller Project Description')
    assert not fixture_issues(document)
    abs_source = write_input(src_dir, document, 'model_src_sentinel.json')
    source_bytes = abs_source.read_bytes()

    abs_metadata = None
    expected_external = load_graph(fixture_path('ontology/external_metadata', 'expected.ttl'))
    if with_metadata:
        abs_metadata = meta_dir / 'metadata.yaml'
        abs_metadata.write_bytes(fixture_path(METADATA, 'metadata.yaml').read_bytes())

    abs_destination = out_dir / 'result_out_sentinel.ttl'
    if path_form == 'relative':
        monkeypatch.chdir(run_root)
        source_arg = Path('src_loc_sentinel') / 'model_src_sentinel.json'
        metadata_arg = Path('meta_loc_sentinel') / 'metadata.yaml' if with_metadata else None
        dest_arg = Path('out_loc_sentinel') / 'result_out_sentinel.ttl'
        assert not source_arg.is_absolute() and not dest_arg.is_absolute()
        if metadata_arg is not None:
            assert not metadata_arg.is_absolute()
    else:
        source_arg = abs_source
        metadata_arg = abs_metadata
        dest_arg = abs_destination

    options = {'base_iri': str(BASE)}
    if mode is not None:
        options['provenance'] = mode
    if metadata_arg is not None:
        options['metadata_file'] = metadata_arg

    result = invoke.convert(source_arg, options=options, workdir=run_root)
    assert result.outcome == 'completed'
    assert not any(event.severity == 'ERROR' for event in result.diagnostics)
    assert result.directkg_metadata_predicates == ()
    assert (BASE.Person, RDF.type, OWL.Class) in result.ontology
    assert (ONTOLOGY, RDFS.label, Literal('Caller Project Name')) in result.ontology
    assert (ONTOLOGY, DCTERMS.description, Literal('Caller Project Description')) in result.ontology
    assert (ONTOLOGY, RDFS.comment, Literal('Caller Project Description')) not in result.ontology
    if with_metadata:
        assert_contains(result.ontology, expected_external)
        assert_graph_equal(_external_graph(result), expected_external)

    sidecar_path = abs_destination.with_name(abs_destination.stem + '.provenance.ttl')
    artifact_paths = [(source_arg, abs_source.resolve()), (dest_arg, abs_destination.resolve())]
    sentinel_tokens = [
        'src_loc_sentinel', 'model_src_sentinel', 'out_loc_sentinel', 'result_out_sentinel',
        'meta_loc_sentinel', 'metadata.yaml',
    ]
    if metadata_arg is not None:
        artifact_paths.append((metadata_arg, abs_metadata.resolve()))

    actual_mode = mode or 'embedded'
    main_declarations = {(BASE.Person, RDF.type, OWL.Class),
                         (DCTERMS.identifier, RDF.type, OWL.AnnotationProperty),
                         (DCTERMS.description, RDF.type, OWL.AnnotationProperty)}
    if with_metadata:
        main_declarations.update((predicate, RDF.type, OWL.AnnotationProperty)
                                 for predicate in SELECTED_METADATA.values())
    if actual_mode == 'embedded':
        main_declarations.update(PROVENANCE_DECLARATIONS)
    assert entity_declarations(result.ontology) == main_declarations
    assert set(result.ontology.subject_objects(OWL.imports)) == {(ONTOLOGY, DKGM_ONTOLOGY)}
    expected_metadata_config = str(metadata_arg) if metadata_arg is not None else None
    if actual_mode == 'sidecar':
        # Check pre-delivery programmatic provenance before explicit delivery adds the output artifact.
        pre_graph, _, _ = _provenance(result, 'sidecar', source_bytes, abs_metadata)
        assert entity_declarations(pre_graph) == PROVENANCE_DECLARATIONS
        assert not list(pre_graph.subject_objects(OWL.imports))
        serialized_pre = invoke.serialize(result, target='provenance')
        assert serialized_pre.failure is None and serialized_pre.data is not None
        parsed_pre = _parse_turtle_exact(monkeypatch, data=serialized_pre.data)
        assert_graph_equal(parsed_pre, pre_graph)
        pre_evidence = read_rdf_provenance(result.ontology, parsed_pre, 'sidecar')
        assert pre_evidence['provenance_roles']['output'] == ()
        _assert_no_generated_artifact_locations(
            parsed_pre,
            provenance_roles=pre_evidence['provenance_roles'],
            configuration_literal=pre_evidence['configuration_literal'],
            artifact_paths=artifact_paths,
            sentinel_tokens=sentinel_tokens,
            allowed_output_filename=None,
            expected_metadata_config=expected_metadata_config,
        )

    delivered = invoke.deliver(result, output_path=dest_arg)
    assert delivered.failure is None and not delivered.observation.delivery_failures
    assert abs_destination.is_file()
    parsed_ontology = _parse_turtle_exact(monkeypatch, abs_destination)
    assert_graph_equal(parsed_ontology, delivered.observation.ontology)
    assert entity_declarations(parsed_ontology) == main_declarations
    assert set(parsed_ontology.subject_objects(OWL.imports)) == {(ONTOLOGY, DKGM_ONTOLOGY)}
    assert (ONTOLOGY, RDFS.label, Literal('Caller Project Name')) in parsed_ontology
    assert (ONTOLOGY, DCTERMS.description, Literal('Caller Project Description')) in parsed_ontology
    assert (ONTOLOGY, RDFS.comment, Literal('Caller Project Description')) not in parsed_ontology
    if with_metadata:
        assert_contains(parsed_ontology, expected_external)

    if actual_mode == 'none':
        assert result.provenance is None
        assert result.transformation_provenance_output == ()
        assert not sidecar_path.exists()
        assert not list(parsed_ontology.triples((None, PROV.atLocation, None)))
        assert not list(parsed_ontology.subjects(RDF.type, PROV.Activity))
        assert not list(parsed_ontology.triples((None, PROV.used, None)))
        assert not list(parsed_ontology.objects(ONTOLOGY, PROV.wasGeneratedBy))
        return

    if actual_mode == 'embedded':
        assert not sidecar_path.exists()
        assert result.provenance is None
        assert (DCTERMS.format, RDF.type, OWL.DatatypeProperty) in result.transformation_provenance_output
        assert result.output_artifact_output == () and result.embedded_output_configuration == ()
        assert delivered.observation.output_artifact_output == ()
        assert delivered.observation.embedded_output_configuration == ()
        _provenance(result, 'embedded', source_bytes, abs_metadata)
        parsed_evidence = read_rdf_provenance(parsed_ontology, None, 'embedded')
        assert parsed_evidence['directkg_metadata_predicates'] == ()
        assert parsed_evidence['output_artifact_output'] == ()
        assert parsed_evidence['embedded_output_configuration'] == ()
        assert parsed_evidence['provenance_roles']['output'] == ()
        if not with_metadata:
            assert parsed_evidence['provenance_roles']['metadata'] == ()
        _assert_no_generated_artifact_locations(
            parsed_ontology,
            provenance_roles=parsed_evidence['provenance_roles'],
            configuration_literal=parsed_evidence['configuration_literal'],
            artifact_paths=artifact_paths,
            sentinel_tokens=sentinel_tokens,
            allowed_output_filename=None,
            expected_metadata_config=expected_metadata_config,
            allowed_external_triples=result.external_metadata_output,
        )
        return

    assert sidecar_path.is_file()
    assert not list(parsed_ontology.objects(ONTOLOGY, PROV.wasGeneratedBy))
    assert not list(parsed_ontology.subjects(RDF.type, PROV.Activity))
    assert not list(parsed_ontology.triples((None, PROV.atLocation, None)))
    parsed_sidecar = _parse_turtle_exact(monkeypatch, sidecar_path)
    assert delivered.observation.provenance is not None
    assert_graph_equal(parsed_sidecar, delivered.observation.provenance)
    assert entity_declarations(parsed_sidecar) == PROVENANCE_DECLARATIONS | {OUTPUT_DECLARATION}
    assert not list(parsed_sidecar.subject_objects(OWL.imports))
    assert OUTPUT_DECLARATION in delivered.observation.transformation_provenance_output
    _provenance(delivered.observation, 'sidecar', source_bytes, abs_metadata)
    post_evidence = read_rdf_provenance(parsed_ontology, parsed_sidecar, 'sidecar')
    assert post_evidence['directkg_metadata_predicates'] == ()
    assert post_evidence['output_filename'] == abs_destination.name
    assert post_evidence['output_format'] == 'turtle'
    assert post_evidence['provenance_roles']['output']
    output_entity = post_evidence['provenance_roles']['output'][0]
    activity = post_evidence['provenance_roles']['activity'][0]
    assert (output_entity, RDF.type, PROV.Entity) in parsed_sidecar
    assert (output_entity, DCTERMS.isFormatOf, ONTOLOGY) in parsed_sidecar
    assert (output_entity, PROV.wasGeneratedBy, activity) in parsed_sidecar
    _checksum(parsed_sidecar, output_entity, abs_destination.read_bytes())
    if not with_metadata:
        assert post_evidence['provenance_roles']['metadata'] == ()
    _assert_no_generated_artifact_locations(
        parsed_sidecar,
        provenance_roles=post_evidence['provenance_roles'],
        configuration_literal=post_evidence['configuration_literal'],
        artifact_paths=artifact_paths,
        sentinel_tokens=sentinel_tokens,
        allowed_output_filename=abs_destination.name,
        expected_metadata_config=expected_metadata_config,
    )


def test_rdf_helper_location_omission_rejects_at_location_and_substitutes(tmp_path):
    """Harness only: verifies _assert_no_generated_artifact_locations catches atLocation and substitutes."""
    ns = Namespace('urn:evidence:')
    schema = Namespace('https://schema.org/')
    src_path = tmp_path / 'src_loc_sentinel' / 'model_src_sentinel.json'
    meta_path = tmp_path / 'meta_loc_sentinel' / 'metadata.yaml'
    out_path = tmp_path / 'out_loc_sentinel' / 'result_out_sentinel.ttl'
    cfg_literal = Literal(f'base_iri: https://example.test/model#\nmetadata_file: {meta_path}\nprovenance: sidecar\n')

    def base_graph():
        g = Graph()
        g.add((ONTOLOGY, PROV.wasGeneratedBy, ns.run))
        g.add((ns.run, RDF.type, PROV.Activity))
        g.add((ns.run, PROV.used, ns.source))
        g.add((ns.run, PROV.used, ns.meta))
        g.add((ns.run, PROV.used, ns.cfg))
        g.add((ns.source, RDF.type, PROV.Entity))
        g.add((ns.source, DCTERMS.format, Literal('application/json')))
        g.add((ns.meta, RDF.type, PROV.Entity))
        g.add((ns.meta, DCTERMS.format, Literal('application/yaml')))
        g.add((ns.cfg, RDF.type, PROV.Entity))
        g.add((ns.cfg, DCTERMS.format, Literal('application/yaml')))
        g.add((ns.cfg, PROV.value, cfg_literal))
        g.add((ns.output, RDF.type, PROV.Entity))
        g.add((ns.output, DCTERMS.isFormatOf, ONTOLOGY))
        g.add((ns.output, PROV.wasGeneratedBy, ns.run))
        g.add((ns.output, schema.name, Literal('result_out_sentinel.ttl')))
        g.add((ns.output, DCTERMS.format, Literal('text/turtle')))
        return g

    roles = {'activity': (ns.run,), 'source': (ns.source,), 'metadata': (ns.meta,),
             'configuration': (ns.cfg,), 'output': (ns.output,)}
    paths = [(src_path, src_path), (meta_path, meta_path), (out_path, out_path)]
    tokens = ('src_loc_sentinel', 'model_src_sentinel', 'meta_loc_sentinel', 'metadata.yaml',
              'out_loc_sentinel', 'result_out_sentinel')

    clean = base_graph()
    _assert_no_generated_artifact_locations(
        clean, provenance_roles=roles, configuration_literal=cfg_literal,
        artifact_paths=paths, sentinel_tokens=tokens,
        allowed_output_filename='result_out_sentinel.ttl',
        expected_metadata_config=str(meta_path),
    )

    for bad_triple in (
        (ns.source, PROV.atLocation, URIRef(src_path.as_uri())),
        (ns.meta, PROV.atLocation, URIRef(meta_path.as_uri())),
        (ns.output, PROV.atLocation, URIRef(out_path.as_uri())),
        (ns.source, RDFS.seeAlso, Literal(str(src_path))),
        (ns.output, schema.url, URIRef(out_path.as_uri())),
        (ns.source, DCTERMS.spatial, BNode()),
        (ns.loc, RDF.type, PROV.Location),
        (ns.loc, RDF.type, DCTERMS.Location),
        (ns.output, schema.name, Literal('out_loc_sentinel/result_out_sentinel.ttl')),
    ):
        mutated = base_graph()
        if bad_triple[1] == DCTERMS.spatial:
            mutated.add((ns.source, DCTERMS.spatial, ns.loc))
            mutated.add((ns.loc, RDFS.label, Literal(str(src_path))))
        elif bad_triple[1] == schema.name:
            mutated.set(bad_triple)
        else:
            mutated.add(bad_triple)
        with pytest.raises(AssertionError):
            _assert_no_generated_artifact_locations(
                mutated, provenance_roles=roles, configuration_literal=cfg_literal,
                artifact_paths=paths, sentinel_tokens=tokens,
                allowed_output_filename='result_out_sentinel.ttl',
                expected_metadata_config=str(meta_path),
            )


def _parse_turtle_exact(monkeypatch, source=None, *, data=None):
    with monkeypatch.context() as parse_options:
        parse_options.setattr(rdflib, 'NORMALIZE_LITERALS', False)
        return Graph().parse(source=source, data=data, format='turtle')


@pytest.mark.parametrize('mode', ['embedded', 'sidecar'])
def test_python_turtle_serialization_preserves_the_entire_observed_graph_and_ordered_lists(
        invoke, source_path, tmp_path, mode, monkeypatch):
    """Rules: DK-GEN-10, DK-REL-07, DK-INV-04. Also §3.3 serialization.

    RD-04 general OWL profile claim, Alternative A, 5578cc009c70bcf94e23b4154c06d849363e1488.
    """
    options = {'base_iri': str(BASE), 'iri_strategy': 'id', 'provenance': mode,
               'material_property_chains': 'preserve-conflicting-constraints'}
    result = invoke.convert(source_path('shared/material_pattern'), options=options, workdir=tmp_path)
    assert result.outcome == 'completed'
    readers = {'ontology': invoke.read_ontology}
    if mode == 'sidecar':
        readers['provenance'] = invoke.read_provenance
    before = {}
    for name, read_graph in readers.items():
        graph = read_graph(result)
        assert graph is not None, f'{name} graph is unavailable before serialization'
        before[name] = Graph() + graph

    for target in readers:
        serialized = invoke.serialize(result, target=target)
        assert serialized.failure is None and serialized.data is not None
        for name, read_graph in readers.items():
            graph = read_graph(result)
            assert graph is not None, f'{name} graph is unavailable after {target} serialization'
            assert_graph_equal(graph, before[name])

        parsed = _parse_turtle_exact(monkeypatch, data=serialized.data)
        assert_graph_equal(parsed, before[target])
        if target == 'ontology':
            assert property_chains(parsed, BASE.tMaterial) == {(('inverse', BASE.tLeft), BASE.tRight)}


@pytest.mark.parametrize('filename',['hospital.ttl','hospital.part.ttl','no_extension'])
def test_python_explicit_delivery_places_sidecar_and_checks_final_ontology_bytes(invoke,source_path,tmp_path,filename,monkeypatch):
    """Rules: DK-GEN-10, DK-DIAG-04. Also §3.3 serialization."""
    result=invoke.convert(source_path('shared/base_iri'),options={'base_iri':str(BASE),'provenance':'sidecar'},workdir=tmp_path)
    destination=tmp_path/filename
    delivered=invoke.deliver(result,output_path=destination)
    assert delivered.failure is None and not delivered.observation.delivery_failures
    assert destination.is_file()
    sidecar=destination.with_name(destination.stem+'.provenance.ttl')
    assert sidecar.is_file()
    graph = delivered.observation.provenance
    assert graph is not None
    assert_graph_equal(_parse_turtle_exact(monkeypatch, sidecar), graph)
    assert_graph_equal(_parse_turtle_exact(monkeypatch, destination), delivered.observation.ontology)
    output=_role(delivered.observation,'output')
    assert (output,DCTERMS.isFormatOf,ONTOLOGY) in graph
    assert (output,RDF.type,PROV.Entity) in graph
    assert list(graph.objects(output,PROV.wasGeneratedBy))
    assert Path(delivered.observation.output_filename).name==destination.name
    assert delivered.observation.output_format=='turtle'
    assert delivered.observation.output_artifact_evidence
    assert all(triple in graph for triple in delivered.observation.output_artifact_evidence)
    assert not list(graph.triples((None, PROV.atLocation, None)))
    assert not list(delivered.observation.ontology.triples((None, PROV.atLocation, None)))
    _checksum(graph,output,destination.read_bytes())


@pytest.mark.parametrize('kind,operation',[('ontology','create'),('ontology','write'),('sidecar','serialize'),('sidecar','create'),('sidecar','write')],ids=['ontology_create','ontology_write','sidecar_serialize','sidecar_create','sidecar_write'])
@pytest.mark.parametrize('old_file',[False,True],ids=['new_destination','old_destination'])
def test_python_delivery_failure_is_explicit_without_graph_mode_or_outcome_substitution(
        invoke, source_path, tmp_path, kind, operation, old_file, monkeypatch):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05.

    RD-04 e62454b98933a6ba6cb5890084fa7353d671c5a5 stabilizes the delivery codes.
    """
    result=invoke.convert(source_path('shared/base_iri'),options={'base_iri':str(BASE),'provenance':'sidecar'},workdir=tmp_path)
    destination=tmp_path/'model.ttl';sidecar=tmp_path/'model.provenance.ttl'
    failed_path=destination if kind=='ontology' else sidecar
    if old_file:failed_path.write_bytes(b'OLD_ARTIFACT')
    delivered=invoke.deliver(result,output_path=destination,faults=(Fault(kind,operation,failed_path),))
    actual=delivered.observation
    assert delivered.failure is not None and actual.outcome=='completed'
    assert actual.pre_delivery_ontology is not None
    assert_graph_equal(actual.ontology,actual.pre_delivery_ontology)
    assert actual.provenance_mode == 'sidecar'
    assert actual.configuration_controls['provenance']=='sidecar'
    assert actual.valid_artifacts is not None and failed_path not in actual.valid_artifacts
    failures=[failure for failure in actual.delivery_failures if failure.kind==kind]
    assert failures and all(failure.destination==failed_path and failure.reason and failure.raw is not None for failure in failures)
    if old_file and failed_path.exists() and failed_path.read_bytes()==b'OLD_ARTIFACT':assert all(failure.old_file_not_updated for failure in failures)
    injected = [op for op in actual.operations or ()
                if (op.kind, op.operation, op.path) == (kind, operation, failed_path)
                and op.failed and op.raw is not None]
    assert injected
    if kind == 'ontology':
        assert not sidecar.exists()
    else:
        assert destination.is_file() and destination in actual.valid_artifacts
        assert_graph_equal(_parse_turtle_exact(monkeypatch, destination), actual.pre_delivery_ontology)

    errors = [event for event in actual.diagnostics if event.kind == kind + '_delivery' and event.severity == 'ERROR']
    assert errors
    assert all(event.code == ('ONTOLOGY_DELIVERY' if kind == 'ontology' else 'SIDECAR_DELIVERY') for event in errors)
    if kind == 'ontology':
        assert any(
            (str(failed_path) in event.message or any(source.path == str(failed_path) for source in event.raw.sources))
            and any(reports_ontology_delivery_cause(event, fault) for fault in injected)
            for event in errors
        ), 'The ontology delivery ERROR must identify the destination and known failure reason'


@pytest.mark.parametrize('policy,partial', [(policy, False) for policy in POLICIES] + [('best-effort', True)],
                         ids=['strict_completed', 'tolerant_completed', 'best_effort_completed', 'best_effort_partial'])
@pytest.mark.parametrize('operation', ['serialize', 'encode'])
@pytest.mark.parametrize('old_files', [False, True], ids=['new_files', 'old_files'])
def test_python_ontology_serialization_failure_keeps_result_graph_and_diagnostics(
        invoke, source_path, source_json, tmp_path, policy, partial, operation, old_files):
    """Rules: DK-DIAG-01, DK-DIAG-04, DK-DIAG-05, DK-GEN-10. Also §15 Python delivery.

    RD-04 Alternative A, reviewed correction 9cbad6c4ebb5c135e40bb17a275da2a049252fd1.
    Read diagnostics and the graph through the delivery result under the specific serialization/encoding rule.
    """
    _assert_python_ontology_serialization_failure(invoke, source_path, source_json, tmp_path, policy,
                                                  partial, operation, old_files, 'sidecar')


@pytest.mark.parametrize('operation,provenance', [('serialize', 'embedded'), ('encode', 'none')],
                         ids=['serialize-embedded', 'encode-none'])
def test_python_ontology_serialization_failure_preserves_non_sidecar_mode(
        invoke, source_path, source_json, tmp_path, operation, provenance):
    """Rules: DK-DIAG-01, DK-DIAG-04, DK-DIAG-05, DK-GEN-10. Also §15 Python delivery.

    RD-04 Alternative A, reviewed correction 9cbad6c4ebb5c135e40bb17a275da2a049252fd1.
    Exercise the no-artifact, accessible result contract with a live non-sidecar mode.
    """
    _assert_python_ontology_serialization_failure(invoke, source_path, source_json, tmp_path, 'strict',
                                                  False, operation, False, provenance)


def _assert_python_ontology_serialization_failure(invoke, source_path, source_json, tmp_path, policy,
                                                  partial, operation, old_files, provenance):
    source = source_path('shared/base_iri')
    if partial:
        document = source_json('shared/binary_relation')
        source_element(document, 'tFocus')['propertyType'] = None
        assert fixture_issues(document) == {'unresolved_endpoint'}
        source = write_input(tmp_path, document)
    options = {'base_iri': str(BASE), 'input_policy': policy, 'iri_strategy': 'id', 'provenance': provenance}
    result = invoke.convert(source, options=options, workdir=tmp_path)
    before = invoke.report_content(result)
    expected_outcome = 'completed-with-errors' if partial else 'completed'
    assert before.outcome == expected_outcome and len(invoke.read_ontology(result)) > 0

    destination = tmp_path / 'ontology.ttl'
    sidecar = tmp_path / 'ontology.provenance.ttl'
    old_ontology = b'<urn:old:ontology> a <http://www.w3.org/2002/07/owl#Ontology> .\n'
    old_sidecar = b'<urn:old:sidecar> <urn:evidence> <urn:old:ontology> .\n'
    if old_files:
        destination.write_bytes(old_ontology)
        sidecar.write_bytes(old_sidecar)
    existing = set(tmp_path.iterdir())

    delivered = invoke.deliver(result, output_path=destination, faults=(Fault('ontology', operation, destination),))
    assert delivered.failure is not None
    actual = delivered.observation
    after = invoke.report_content(actual)
    assert actual.outcome == after.outcome == expected_outcome
    assert actual.provenance_mode == provenance
    assert actual.pre_delivery_ontology is not None
    assert_graph_equal(invoke.read_ontology(actual), actual.pre_delivery_ontology)
    assert actual.valid_artifacts == ()
    injected = [op for op in actual.operations if (op.kind, op.operation, op.path) == ('ontology', operation, destination)]
    assert injected and all(op.failed and op.raw is not None for op in injected)
    before_events, after_events = Counter(before.events), Counter(after.events)
    assert before_events <= after_events
    errors = [event for event in after_events - before_events
              if ontology_serialization_error(event, operation, destination)]
    assert errors, after.events
    if old_files:
        assert destination.read_bytes() == old_ontology and sidecar.read_bytes() == old_sidecar
        assert any(reports_older_ontology_retained(event, destination) for event in errors)
    else:
        assert not destination.exists() and not sidecar.exists()
    assert set(tmp_path.iterdir()) == existing


def test_ontology_serialization_diagnostic_reader_checks_affirmative_claims(tmp_path):
    """Harness only: distinguish the RD-04 delivery claims and their denials."""
    destination = tmp_path / 'ontology.ttl'

    other_path = tmp_path / 'other.ttl'

    def record(message, effect='', *, structured=True):
        sources = ((str(destination), None, None),) if structured else ()
        return 'ERROR', 'ILLUSTRATIVE', message, effect, sources, None

    cases = (
        ('serialize', 'Turtle serialization failed because an RDF collection was cyclic.', True),
        ('serialize', 'Turtle serialization failed because of a circular RDF collection.', True),
        ('serialize', 'Turtle serialization could not be completed because of a cyclic RDF list.', True),
        ('serialize', 'Cannot serialize the ontology: a cycle in an RDF list.', True),
        ('serialize', f'Error serializing the ontology to {destination}: Cyclic RDF list.', True),
        ('serialize', 'Turtle serialization succeeded and file creation failed. A cyclic list was ruled out.', False),
        ('serialize', 'Turtle serialization succeeded and file creation failed. A cyclic list was encountered.', False),
        ('serialize', 'Turtle serialization failed. A cyclic RDF list was ruled out.', False),
        ('serialize', 'Serialization failed because memory was exhausted. The cyclic list found in another model was unrelated.', False),
        ('serialize', 'Serialization failed: memory exhausted. Cyclic RDF list.', False),
        ('serialize', 'Serialization failed. A cyclic RDF list was found in another model.', False),
        ('serialize', 'Serialization failed. The cause was a cyclic RDF list.', True),
        ('serialize', 'No serialization error occurred. File creation failed after finding a cyclic list.', False),
        ('encode', 'Turtle serialization or UTF-8 encoding failed: surrogates not allowed.', True),
        ('encode', r"Encoding failed: 'utf-8' codec can't encode character '\ud800' in position 2: surrogates not allowed.", True),
        ('encode', 'Unable to encode the ontology because of a surrogate code point.', True),
        ('encode', 'Encoding failed. A surrogate was not the cause.', False),
        ('encode', 'Encoding failed because it was not caused by a surrogate.', False),
    )
    for operation, message, expected in cases:
        assert ontology_serialization_error(record(message), operation, destination) is expected, message
    for message, effect, structured, expected in (
        (f'Serialization succeeded for {destination}. Serialization failed for {other_path}: Cyclic RDF list.',
         '', True, False),
        (f'Serialization succeeded for {destination}.', f'Error serializing to {other_path}: Cyclic RDF list.',
         False, False),
        ('Turtle serialization failed: Cyclic RDF list.', f'No ontology was delivered to {destination}.',
         False, True),
        (f'Turtle serialization failed for {other_path}: Cyclic RDF list.',
         f'No ontology was delivered to {destination}.', False, False),
        ('Turtle serialization failed: Cyclic RDF list.', f'No ontology was delivered to {other_path}.',
         False, False),
        ('Turtle serialization failed: Cyclic RDF list.', f'The requested ontology was delivered to {destination}.',
         False, False),
        (f'Turtle serialization failed: Cyclic RDF list. No ontology was delivered to {destination}.',
         '', False, True),
        (f'Serialization succeeded for {destination} but serialization failed for {other_path}: Cyclic RDF list.',
         '', True, False),
        (f'Error serializing to {destination}.backup: Cyclic RDF list.', '', True, False),
        (f'Error serializing the ontology to {destination}: Cyclic RDF list.', '', False, True),
        (f'At {destination}, ontology serialization failed: Cyclic RDF list.', '', False, True),
        (f'Ontology serialization failed: Cyclic RDF list. Sources: ontology at {destination}', '', False, True),
        (f'Error serializing to {other_path}: Cyclic RDF list. Sources: ontology at {destination}',
         '', False, False),
    ):
        event = record(message, effect, structured=structured)
        assert ontology_serialization_error(event, 'serialize', destination) is expected, (message, effect)
    for message, expected in (
        ('The older ontology file could not be preserved.', False),
        ('The older ontology file could not be preserved and the generated graph remains unchanged.', False),
        ('The older ontology was preserved in a backup. The destination was overwritten.', False),
        (f'The older ontology was preserved at {tmp_path / "other.ttl"}.', False),
        (f'The older ontology was preserved. The writer then overwrote {destination}.', False),
        ('The previous ontology at the destination stays exactly as it was.', True),
        (f'The previous ontology at {destination} stays exactly as it was.', True),
        ('An older file remains at the destination and was not updated for this execution.', True),
        ('The old file was left untouched.', True),
        ('The previous ontology file and its provenance sidecar were left untouched.', True),
        ('The previous ontology file and its provenance sidecar were not left untouched.', False),
        ('The previous ontology file was overwritten and its provenance sidecar was left untouched.', False),
    ):
        assert reports_older_ontology_retained(record('Serialization failed.', message), destination) is expected, message


def test_delivery_cause_reader_checks_cross_field_attribution(tmp_path):
    """Harness only: cause interpretation for the DK-DIAG-04 delivery assertions."""
    operation = Operation('ontology', 'write', tmp_path / 'model.ttl', failed=True)
    affirmative = 'An I/O failure was injected.'
    cases = (
        (affirmative, 'There was no I/O failure during writing.', False),
        (affirmative, 'During writing, there was no I/O failure.', False),
        (affirmative, 'There was no I/O failure.', False),
        ('An I/O failure was injected during ontology serialization.', '', False),
        (affirmative, 'The failure was during ontology serialization.', False),
        ('The test injected an ontology serialization error.', '', False),
        ('An I/O failure was injected during writing.', 'There was no I/O failure during serialization.', True),
        ('An I/O failure was injected during writing.', 'No I/O failure was injected during serialization.', True),
        ('Ontology serialization succeeded. An I/O failure was injected during writing.', '', True),
        (affirmative, 'The I/O failure occurred during file creation, before writing began.', False),
        (affirmative, 'The failure was during file creation.', False),
        ('There was no file creation error. An I/O failure was injected during writing.', '', True),
        (affirmative, 'The failure was during writing.', True),
        (affirmative, 'The failure was not during writing.', False),
        (affirmative, 'There was no write error.', False),
        (affirmative, 'The failed operation was not file creation.', True),
        ('No file creation error was injected. An I/O failure was injected during writing.', '', True),
        ('The ontology write failure was not caused by an injected I/O failure.', '', False),
        (affirmative + ' This happened during file creation.', '', False),
        ('It occurred while creating the ontology.', affirmative, False),
        (affirmative, 'The failed operation was file creation.', False),
        (affirmative, 'It was not the cause of the failed delivery.', False),
        (affirmative, 'It occurred during writing, not during file creation.', True),
        ('The test forced an I/O failure while writing the ontology.',
         'The temporary file was created before this failure.', True),
        ('Ontology artifact delivery failed.', 'There was a test-induced I/O error.', True),
    )
    for message, effect, expected in cases:
        raw = SimpleNamespace(message=message, effect=effect)
        diagnostic = Diagnostic('ERROR', 'ontology_delivery', message, raw=raw)
        assert reports_ontology_delivery_cause(diagnostic, operation) is expected, (message, effect)


def test_rdf_helper_rooted_projection_keeps_list_connections_without_freezing_metadata():
    """Harness only: RDF subgraph selection, not conversion."""
    a=Graph().parse(data='''@prefix : <urn:r:>. @prefix owl: <http://www.w3.org/2002/07/owl#>.
      @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#>.
      :p owl:propertyChainAxiom ([owl:inverseOf :left] :right); rdfs:comment "metadata".''',format='turtle')
    predicates={OWL.propertyChainAxiom,OWL.inverseOf,RDF.first,RDF.rest}
    result=rooted_graph(a,{URIRef('urn:r:p')},predicates)
    assert property_chains(result,URIRef('urn:r:p'))=={(('inverse',URIRef('urn:r:left')),URIRef('urn:r:right'))}
    assert not list(result.triples((None,RDFS.comment,None)))


def test_embedded_explicit_delivery_excludes_serialization_artifact_and_self_digest(invoke,source_path,tmp_path,monkeypatch):
    """Rules: DK-GEN-10."""
    result=invoke.convert(source_path('shared/base_iri'),options={'base_iri':str(BASE),'provenance':'embedded'},workdir=tmp_path)
    delivered=invoke.deliver(result,output_path=tmp_path/'embedded.ttl')
    assert delivered.failure is None
    actual=delivered.observation
    assert actual.output_artifact_output==() and actual.embedded_output_configuration==()
    assert not actual.provenance_roles.get('output',())
    assert not list(actual.ontology.objects(ONTOLOGY,SPDX.checksum))
    assert not (tmp_path/'embedded.provenance.ttl').exists()
    assert_graph_equal(_parse_turtle_exact(monkeypatch, tmp_path / 'embedded.ttl'), actual.ontology)


@pytest.mark.parametrize('variant',['nulls','empties','empty_mapping','partial_invalid'])
def test_external_metadata_companion_inputs_preserve_independent_enrichment_under_best_effort(run,variant):
    """Rules: DK-GEN-09, DK-DIAG-05."""
    result=run('shared/base_iri',metadata_file=fixture_path(METADATA,'metadata/'+variant+'/metadata.yaml'),input_policy='best-effort')
    assert (BASE.Person,RDF.type,OWL.Class) in result.ontology
    if variant=='partial_invalid':
        assert result.outcome=='completed-with-errors'
        expected={(ONTOLOGY,DCTERMS.title,Literal('Kept Valid Title')),
                  (ONTOLOGY,DCAT.keyword,Literal('kept keyword')),
                  (ONTOLOGY,DCTERMS.license,URIRef('https://example.test/kept-license'))}
        assert set(_external_graph(result))==expected
        assert any(d.kind=='metadata_field' and d.severity=='ERROR' for d in result.diagnostics)
    else:assert result.outcome=='completed' and result.external_metadata_output==()


def test_rdf_helper_provenance_accepts_additional_activity_and_agent_but_rejects_wrong_checksum():
    """Harness only: explicit RDF sample, no source transformation or simulated API."""
    from tests.support.invocation import Observation
    graph=Graph().parse(data='''
      @prefix : <urn:evidence:>. @prefix prov: <http://www.w3.org/ns/prov#>.
      @prefix schema: <https://schema.org/>. @prefix dct: <http://purl.org/dc/terms/>.
      @prefix spdx: <http://spdx.org/rdf/terms#>.
      <https://example.test/model> prov:wasGeneratedBy :run, :serialization.
      :run a prov:Activity; prov:wasAssociatedWith :directkg, :runtime;
        prov:endedAtTime "2026-10-23T10:00:00Z"; prov:used :source, :configuration.
      :serialization a prov:Activity. :runtime a prov:SoftwareAgent.
      :directkg a prov:SoftwareAgent, schema:SoftwareApplication; schema:softwareVersion "1.2.3".
      :source a prov:Entity; spdx:checksum :checksum.
      :checksum spdx:algorithm spdx:checksumAlgorithm_sha256.
      :configuration a prov:Entity; prov:value "iri_strategy: id"; dct:format "application/yaml".
    ''',format='turtle')
    ns=Namespace('urn:evidence:');artifact=b'harness byte artifact; not a source export'
    graph.add((ns.checksum,SPDX.checksumValue,Literal(hashlib.sha256(artifact).hexdigest())))
    sample=Observation(graph,'completed',(),provenance_roles={'activity':(ns.run,),'software':(ns.directkg,),
        'source':(ns.source,),'configuration':(ns.configuration,)},configuration_literal=Literal('iri_strategy: id'),
        configuration_controls={'iri_strategy':'id'},configuration_format='yaml')
    _provenance(sample,'embedded',artifact)
    graph.add((ns.source, PROV.atLocation, URIRef('file:///tmp/input.json')))
    with pytest.raises(AssertionError):_provenance(sample,'embedded',artifact)
    graph.remove((ns.source, PROV.atLocation, URIRef('file:///tmp/input.json')))
    graph.set((ns.checksum,SPDX.checksumValue,Literal('0'*64)))
    with pytest.raises(AssertionError):_provenance(sample,'embedded',artifact)


def test_rdf_helper_external_annotation_evidence_allows_independent_metadata():
    """Harness only: observation evidence, never a fabricated converter result."""
    from tests.support.invocation import Observation
    graph=Graph();graph.add((ONTOLOGY,DCTERMS.title,Literal('Independently generated title')))
    sample=Observation(graph,'completed',(),external_metadata_output=())
    assert len(_external_graph(sample))==0
    sample.external_metadata_output=((ONTOLOGY,DCTERMS.title,Literal('Unproduced external value')),)
    with pytest.raises(AssertionError):_external_graph(sample)


METADATA_LIST_CASES = [
    pytest.param('contributor', ['https://example.test/person/A%2fb#One', 'urn:example:contributor:Two'],
                 ['NOT_AN_IRI', 17], id='contributor'),
    pytest.param('keyword', ['valid keyword', '  café — keep text  '], [17, False], id='keyword'),
    pytest.param('source', ['https://example.test/citation/a%2Fb?x=1#One', 'urn:example:source:Second'],
                 ['NOT_AN_IRI', 17], id='source'),
    pytest.param('landingPage', ['https://example.test/Landing/One%2fTwo', 'urn:example:landing:Two'],
                 ['NOT_AN_IRI', 17], id='landing_page'),
]


def _metadata_list_entries(valid, invalid, scenario):
    return {'valid_only': [valid[0], valid[1], valid[0]],
            'mixed_valid_first': [valid[0], invalid[0], valid[1], invalid[1]],
            'mixed_invalid_first': [invalid[0], valid[0], invalid[1], valid[1]],
            'invalid_only': list(invalid)}[scenario]


@pytest.mark.parametrize('field,valid,invalid', METADATA_LIST_CASES)
@pytest.mark.parametrize('scenario', ['valid_only', 'mixed_valid_first', 'mixed_invalid_first', 'invalid_only'])
@pytest.mark.parametrize('mode', ['none', 'embedded', 'sidecar'])
def test_metadata_lists_retain_valid_members_and_independent_output(
        invoke, run, source_json, tmp_path, field, valid, invalid, scenario, mode):
    """Rules: DK-GEN-08, DK-GEN-09, DK-GEN-10, DK-GEN-11, DK-LBL-02, DK-DIAG-04, DK-DIAG-05. I1 Alternative A.

    Fixed emitted external RDF requires every valid sibling and no invalid
    contribution, while independently generated metadata remains permissible.
    """
    document = source_json('shared/base_iri')
    document.update(name='I1 source project', description='I1 source description', languages=['nl'])
    assert not fixture_issues(document)
    metadata = tmp_path / 'metadata.yaml'
    data = {'title': 'Independent valid title', field: _metadata_list_entries(valid, invalid, scenario),
            'license': 'https://example.test/independent-license',
            'language': {'ignored': 17}, 'editorialNote': 'I1_IGNORED_ANNOTATION'}
    metadata.write_text(yaml.safe_dump(data, allow_unicode=True), encoding='utf-8')
    result = run(path=write_input(tmp_path, document), metadata_file=metadata,
                 input_policy='best-effort', provenance=mode, language='fr')
    bad = scenario != 'valid_only'
    assert result.outcome == ('completed-with-errors' if bad else 'completed')
    assert result.native is not None
    assert all(event.raw is not None for event in result.diagnostics)
    assert invoke.read_outcome(result) == result.outcome
    assert_graph_equal(invoke.read_ontology(result), result.ontology)
    assert diagnostic_signatures(invoke.read_diagnostics(result)) == diagnostic_signatures(result.diagnostics)
    if bad:
        assert any(d.kind == 'metadata_field' and d.severity == 'ERROR' for d in result.diagnostics)
    else:
        assert not any(d.kind == 'metadata_field' for d in result.diagnostics)
    expected = Graph()
    expected.add((ONTOLOGY, DCTERMS.title, Literal('Independent valid title')))
    expected.add((ONTOLOGY, DCTERMS.license, URIRef('https://example.test/independent-license')))
    if scenario != 'invalid_only':
        for value in valid:
            expected.add((ONTOLOGY, SELECTED_METADATA[field], Literal(value) if field == 'keyword' else URIRef(value)))
    assert_graph_equal(_external_graph(result), expected)
    assert (ONTOLOGY, RDF.type, OWL.Ontology) in result.ontology
    assert (ONTOLOGY, OWL.imports, DKGM_ONTOLOGY) in result.ontology
    assert (BASE.Person, RDF.type, OWL.Class) in result.ontology
    assert (ONTOLOGY, RDFS.label, Literal('I1 source project', lang='fr')) in result.ontology
    assert (ONTOLOGY, DCTERMS.description, Literal('I1 source description', lang='fr')) in result.ontology
    assert (ONTOLOGY, RDFS.comment, Literal('I1 source description', lang='fr')) not in result.ontology
    assert (DCTERMS.description, RDF.type, OWL.AnnotationProperty) in result.ontology
    if mode != 'none':
        provenance = result.ontology if mode == 'embedded' else result.provenance
        assert isinstance(provenance, Graph)
        assert any((activity, RDF.type, PROV.Activity) in provenance
                   for activity in provenance.objects(ONTOLOGY, PROV.wasGeneratedBy))


@pytest.mark.parametrize('field,valid,invalid', METADATA_LIST_CASES)
@pytest.mark.parametrize('input_policy', ['strict', 'tolerant'])
def test_mixed_metadata_lists_still_abort_under_strict_and_tolerant(run, tmp_path, field, valid, invalid, input_policy):
    """Rules: DK-GEN-09, DK-DIAG-04, DK-DIAG-05. I1 unchanged policy boundary."""
    metadata = tmp_path / 'metadata.yaml'
    metadata.write_text(yaml.safe_dump({'title': 'Independent valid title', field: [valid[0], invalid[0], valid[1]]}))
    result = run('shared/base_iri', metadata_file=metadata, input_policy=input_policy, provenance='none')
    assert result.outcome == 'aborted' and result.ontology is None
    assert result.native is not None
    assert any(d.kind == 'metadata_field' and d.severity == 'ERROR' and d.raw is not None for d in result.diagnostics)


@pytest.mark.parametrize('reverse', [False, True], ids=['field_order', 'reversed_fields'])
def test_multiple_mixed_metadata_lists_recover_independently(run, tmp_path, reverse):
    """Rules: DK-GEN-09, DK-GEN-11, DK-DIAG-04, DK-DIAG-05. I1 Alternative A."""
    data = {'title': 'Independent valid title',
            'contributor': ['https://example.test/person', 17], 'keyword': [False, 'valid keyword'],
            'source': ['https://example.test/citation', 'NOT_AN_IRI'],
            'landingPage': [17, 'https://example.test/landing'], 'license': 'https://example.test/license'}
    if reverse: data = dict(reversed(list(data.items())))
    metadata = tmp_path / 'metadata.yaml'
    metadata.write_text(yaml.safe_dump(data, sort_keys=False))
    result = run('shared/base_iri', metadata_file=metadata, input_policy='best-effort', provenance='none')
    assert result.outcome == 'completed-with-errors'
    assert any(d.kind == 'metadata_field' and d.severity == 'ERROR' for d in result.diagnostics)
    expected = Graph()
    for predicate, value in [(DCTERMS.title, Literal('Independent valid title')),
            (DCTERMS.contributor, URIRef('https://example.test/person')), (DCAT.keyword, Literal('valid keyword')),
            (DCTERMS.source, URIRef('https://example.test/citation')), (DCAT.landingPage, URIRef('https://example.test/landing')),
            (DCTERMS.license, URIRef('https://example.test/license'))]:
        expected.add((ONTOLOGY, predicate, value))
    assert_graph_equal(_external_graph(result), expected)
    assert (BASE.Person, RDF.type, OWL.Class) in result.ontology


def test_metadata_keyword_audit_reproduction_retains_valid_sibling(invoke, source_path, tmp_path):
    """Rules: DK-GEN-09, DK-DIAG-04, DK-DIAG-05. I1 exact audit reproduction."""
    metadata = tmp_path / 'metadata.yaml'
    metadata.write_text('title: Independent valid title\nkeyword:\n  - valid keyword\n  - 17\n')
    result = invoke.convert(source_path('shared/base_iri'), options={'base_iri': str(BASE),
        'metadata_file': metadata, 'input_policy': 'best-effort', 'provenance': 'none'}, workdir=tmp_path)
    assert result.outcome == 'completed-with-errors'
    assert any(d.kind == 'metadata_field' and d.severity == 'ERROR' for d in result.diagnostics)
    expected = Graph()
    expected.add((ONTOLOGY, DCTERMS.title, Literal('Independent valid title')))
    expected.add((ONTOLOGY, DCAT.keyword, Literal('valid keyword')))
    assert_graph_equal(_external_graph(result), expected)
    assert (BASE.Person, RDF.type, OWL.Class) in result.ontology


def test_metadata_list_recovery_does_not_override_source_abort(run, source_json, tmp_path):
    """Rules: DK-GEN-09, DK-IRI-02, DK-DIAG-04, DK-DIAG-05. I1 independent-abort qualifier."""
    document = source_json('shared/base_iri')
    document['model']['contents'].append(copy.deepcopy(document['model']['contents'][0]))  # deliberate duplicate ID
    metadata = tmp_path / 'metadata.yaml'
    metadata.write_text('title: Independent valid title\nkeyword: [valid keyword, 17]\n')
    result = run(path=write_input(tmp_path, document), metadata_file=metadata,
                 input_policy='best-effort', provenance='none')
    assert result.outcome == 'aborted' and result.ontology is None
    assert any(d.kind == 'duplicate_id' and d.severity == 'ERROR' for d in result.diagnostics)

@pytest.mark.parametrize('version', [
    '', ' \t', 'relative/version', ' https://example.test/version',
    'https://example.test/ver sion', 'https://example.test/version%ZZ',
    'https://example.test/version\nnext',
], ids=['empty', 'whitespace', 'relative', 'leading-space', 'interior-space', 'invalid-escape', 'control-character'])
@pytest.mark.parametrize('input_policy', POLICIES)
def test_invalid_ontology_version_iri_rejected_before_conversion(invoke, source_path, tmp_path, version, input_policy):
    """Rules: DK-IRI-01, DK-DIAG-04, DK-DIAG-05; §15. T5 audit remediation.

    Retain the native programmatic rejection without prescribing its class.
    Actual input-reader/report-writer observations establish non-processing.
    """
    result = invoke.convert(source_path('shared/base_iri'),
        options={'base_iri': str(BASE), 'ontology_version_iri': version, 'input_policy': input_policy},
        workdir=tmp_path)
    assert result.configuration_error is not None
    assert result.conversion_started is False and result.execution_trace is not None
    assert result.native is None and result.ontology is None and result.outcome is None
    assert result.diagnostics_exports == ()


def _version_source_resources(result, strategy):
    """Read the fixture's source-backed resources, excluding execution metadata."""
    from tests.support.rdf import one_subject
    kinds = {key: OWL.Class for key in ('cPerson', 'cOrg', 'cAddress')}
    kinds.update(aAge=OWL.DatatypeProperty, aNote=OWL.DatatypeProperty,
                 aAddress=OWL.ObjectProperty, eTarget=OWL.ObjectProperty, eSource=OWL.ObjectProperty)
    resources = {}
    for identifier, kind in kinds.items():
        resource = (BASE[identifier] if strategy == 'id' else
                    one_subject(result.ontology, DCTERMS.identifier, Literal(identifier)))
        assert isinstance(resource, URIRef) and (resource, RDF.type, kind) in result.ontology
        resources[identifier] = resource
    assert len(set(resources.values())) == len(resources)
    return resources


@pytest.mark.parametrize('strategy', ['id', 'name'])
@pytest.mark.parametrize('mode', ['none', 'embedded', 'sidecar'])
def test_ontology_version_iri_preserves_identity_and_records_effective_setting(
        invoke, source_path, tmp_path, strategy, mode):
    """Rules: DK-IRI-01, DK-IRI-02, DK-IRI-06, DK-IRI-09, DK-GEN-04, DK-GEN-10, DK-CONF-01; RD-05 Option B replacement Rule 5; §15.

    Entity identity is compared through source resources, while execution
    records may change. The semantic version option does not prescribe a
    Python parameter or a YAML key in the production interface.
    """
    source = source_path('shared/core_model')
    identities = None
    observations = []
    for version in (None, 'https://example.test/versions/one', 'urn:directkg:test:version:two'):
        options = {'base_iri': str(BASE), 'iri_strategy': strategy, 'provenance': mode}
        if version is not None: options['ontology_version_iri'] = version
        result = invoke.convert(source, options=options, workdir=tmp_path)
        assert result.outcome == 'completed'
        assert (ONTOLOGY, RDF.type, OWL.Ontology) in result.ontology
        assert (ONTOLOGY, OWL.imports, DKGM_ONTOLOGY) in result.ontology
        assert set(result.ontology.objects(ONTOLOGY, OWL.versionIRI)) == (
            set() if version is None else {URIRef(version)})
        resources = _version_source_resources(result, strategy)
        if identities is None: identities = resources
        else: assert resources == identities
        observations.append(result)
        if version is not None and mode != 'none':
            _provenance(result, mode, source.read_bytes())
            assert result.configuration_controls.get('ontology_version_iri') == version
    if mode != 'none':
        _provenance(observations[0], mode, source.read_bytes())
        assert observations[0].configuration_controls.get('ontology_version_iri') is None
    else:
        for result in observations: assert result.transformation_provenance_output == ()


def test_ontology_version_iri_reuse_allows_changed_source_content(invoke, source_json, tmp_path):
    """Rules: DK-IRI-01, DK-LBL-01; RD-05 Option B replacement Rule 5; §15.

    Reusing a caller-assigned identifier does not establish content identity or
    authorize a cross-run registry that rejects a second valid transformation.
    """
    document = source_json('shared/core_model')
    version = 'https://example.test/versions/reused'
    options = {'base_iri': str(BASE), 'iri_strategy': 'id', 'provenance': 'none',
               'ontology_version_iri': version}
    for index, label in enumerate(('First source label', 'Changed source label')):
        source_element(document, 'cPerson')['name'] = label
        assert not fixture_issues(document)
        path = write_input(tmp_path, document, f'source_{index}.json')
        result = invoke.convert(path, options=options, workdir=tmp_path)
        assert result.outcome == 'completed'
        assert (ONTOLOGY, OWL.versionIRI, URIRef(version)) in result.ontology
        assert set(result.ontology.objects(BASE.cPerson, RDFS.label)) == {Literal(label)}


def test_ontology_version_iri_sidecar_hashes_final_delivered_bytes(invoke, source_path, tmp_path, monkeypatch):
    """Rules: DK-IRI-01, DK-GEN-04, DK-GEN-10, DK-DIAG-04; RD-05 Option B replacement Rule 5; §15.

    Parse the delivered ontology as RDF; hash its actual bytes, including the
    version statement. No invariant checksum or provenance graph is required.
    """
    source = source_path('shared/core_model')
    for index, version in enumerate(('https://example.test/versions/one', 'urn:directkg:test:version:two')):
        result = invoke.convert(source, options={'base_iri': str(BASE), 'iri_strategy': 'id',
            'provenance': 'sidecar', 'ontology_version_iri': version}, workdir=tmp_path)
        assert result.outcome == 'completed'
        destination = tmp_path / f'versioned_{index}.ttl'
        delivered = invoke.deliver(result, output_path=destination)
        assert delivered.failure is None and not delivered.observation.delivery_failures
        ontology = _parse_turtle_exact(monkeypatch, destination)
        assert (ONTOLOGY, OWL.versionIRI, URIRef(version)) in ontology
        assert (ONTOLOGY, OWL.imports, DKGM_ONTOLOGY) in ontology
        observed = delivered.observation
        sidecar = observed.provenance
        assert sidecar is not None
        delivered_sidecar = destination.with_name(destination.stem + '.provenance.ttl')
        assert_graph_equal(_parse_turtle_exact(monkeypatch, delivered_sidecar), sidecar)
        output = _role(observed, 'output')
        assert (output, DCTERMS.isFormatOf, ONTOLOGY) in sidecar
        _checksum(sidecar, output, destination.read_bytes())
        configuration = _role(observed, 'configuration')
        assert (configuration, PROV.value, observed.configuration_literal) in sidecar
        assert isinstance(observed.configuration_literal, Literal)
        assert isinstance(yaml.safe_load(str(observed.configuration_literal)), dict)
        assert observed.configuration_controls is not None
        assert observed.configuration_controls.get('ontology_version_iri') == version
        assert not list(sidecar.triples((None, PROV.atLocation, None)))
        assert not list(ontology.triples((None, PROV.atLocation, None)))


def test_os_pathlike_source_and_metadata_file_are_accepted(invoke, source_path, tmp_path):
    """Rules: DK-GEN-09, DK-GEN-10; §3.2, §15. RD-04 Decision 2 (Q3-A)."""
    class CustomPathLike:
        def __init__(self, target: Path):
            self._target = target

        def __fspath__(self) -> str:
            return str(self._target)

    meta = tmp_path / 'metadata.yaml'
    meta.write_bytes(fixture_path(METADATA, 'metadata.yaml').read_bytes())
    src = source_path('shared/base_iri')
    result = invoke.convert(
        CustomPathLike(src),
        options={'base_iri': str(BASE), 'metadata_file': CustomPathLike(meta), 'provenance': 'embedded'},
        workdir=tmp_path,
    )
    assert result.configuration_error is None
    assert result.outcome == 'completed'
    assert (ONTOLOGY, DCTERMS.title, Literal('External Ontology Title')) in result.ontology
    _provenance(result, 'embedded', src.read_bytes(), meta)


class _C13PathLike:
    """Custom filesystem representation, independent of pathlib coercion."""

    def __init__(self, value):
        self.value = value

    def __fspath__(self):
        return self.value


def _c13_path_form(path, form):
    if form == "string":
        return str(path)
    if form == "path":
        return path
    if form == "text_pathlike":
        return _C13PathLike(str(path))
    if form == "bytes":
        return os.fsencode(path)
    if form == "bytes_pathlike":
        return _C13PathLike(os.fsencode(path))
    if form == "invalid_fspath":
        return _C13PathLike(17)
    if form == "none":
        return None
    raise AssertionError(f"Unknown C13 fixture representation: {form}")


def _c13_input_files(source_path, tmp_path):
    """Use actual readable files so rejection cannot be caused by missing paths."""
    source = tmp_path / "source.json"
    source.write_bytes(source_path("shared/base_iri").read_bytes())
    metadata = tmp_path / "metadata.yaml"
    metadata.write_bytes(source_path(METADATA, "metadata.yaml").read_bytes())
    return source, metadata


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("source_form,metadata_form", [
    ("string", "path"), ("path", "string"), ("text_pathlike", "text_pathlike"),
    ("text_pathlike", "none"),
], ids=["string_source-path_metadata", "path_source-string_metadata",
        "custom_text_both", "explicit_none_metadata"])
def test_c13_python_text_path_inputs_accept_supported_representations(
        invoke, source_path, tmp_path, input_policy, source_form, metadata_form):
    """Rules: §3.2, DK-GEN-09, DK-DIAG-01/04/05, §15. C13 text-valued paths.

    Actual source and metadata content, not provenance observation fields,
    establish that the independently supplied representations are accepted.
    """
    source, metadata = _c13_input_files(source_path, tmp_path)
    result = invoke.convert(
        _c13_path_form(source, source_form),
        options={"base_iri": str(BASE), "provenance": "none", "input_policy": input_policy,
                 "metadata_file": _c13_path_form(metadata, metadata_form)},
        workdir=tmp_path,
    )
    assert result.configuration_error is None and result.conversion_started is True
    assert result.outcome == "completed" and isinstance(result.ontology, Graph)
    assert (BASE.Person, RDF.type, OWL.Class) in result.ontology
    assert not any(d.severity == "ERROR" for d in result.diagnostics)
    title = (ONTOLOGY, DCTERMS.title, Literal("External Ontology Title"))
    if metadata_form == "none":
        # A valid adjacent metadata.yaml is deliberately present: explicit
        # None means absence of a request, never automatic discovery.
        assert title not in result.ontology and result.external_metadata_output == ()
    else:
        assert title in result.ontology and title in result.external_metadata_output


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("argument,form", [
    ("source", "bytes"), ("source", "bytes_pathlike"), ("source", "invalid_fspath"),
    ("metadata", "bytes"), ("metadata", "bytes_pathlike"), ("metadata", "invalid_fspath"),
    ("metadata_wrong_filename", "string"), ("metadata_wrong_filename", "text_pathlike"),
], ids=["source_bytes", "source_bytes_pathlike", "source_invalid_fspath",
        "metadata_bytes", "metadata_bytes_pathlike", "metadata_invalid_fspath",
        "metadata_wrong_filename_string", "metadata_wrong_filename_pathlike"])
def test_c13_python_unsupported_path_values_reject_before_conversion(
        invoke, source_path, tmp_path, input_policy, argument, form):
    """Rules: §3.2, DK-GEN-09, DK-DIAG-01/04/05, §15. C13 configuration rejection."""
    source, metadata = _c13_input_files(source_path, tmp_path)
    if argument == "metadata_wrong_filename":
        wrong = tmp_path / "wrong.yaml"
        wrong.write_bytes(metadata.read_bytes())
        metadata = wrong
    supplied_source = _c13_path_form(source, form) if argument == "source" else source
    supplied_metadata = metadata if argument == "source" else _c13_path_form(metadata, form)
    before = set(tmp_path.rglob("*"))
    result = invoke.convert(
        supplied_source,
        options={"base_iri": str(BASE), "provenance": "sidecar", "input_policy": input_policy,
                 "metadata_file": supplied_metadata},
        workdir=tmp_path,
    )
    assert result.configuration_error is not None
    assert result.conversion_started is False and result.native is None
    assert result.outcome is None and result.ontology is None and result.provenance is None
    assert result.diagnostics == () and result.diagnostics_exports == ()
    assert set(tmp_path.rglob("*")) == before


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("argument", ["source", "metadata"])
@pytest.mark.parametrize("failure", ["missing", "unreadable", "malformed", "wrong_root"])
def test_c13_python_text_pathlike_preserves_file_processing_failure_boundary(
        invoke, source_path, tmp_path, input_policy, argument, failure):
    """Rules: §3.2, DK-GEN-09, DK-DIAG-04/05, §15. C13 preserves file-processing policy.

    A text-valued custom path-like object still identifies a file, even when
    the file itself cannot be read, parsed or accepted as a mapping.
    """
    failing_dir = tmp_path / "failure"
    failing_dir.mkdir()
    path = failing_dir / ("source.json" if argument == "source" else "metadata.yaml")
    if failure == "unreadable":
        path.mkdir()  # actual read failure, independent of effective uid
    elif failure == "malformed":
        path.write_text('{"type":' if argument == "source" else "title: [", encoding="utf-8")
    elif failure == "wrong_root":
        path.write_text("[]\n", encoding="utf-8")
    supplied = _C13PathLike(str(path))
    options = {"base_iri": str(BASE), "provenance": "none", "input_policy": input_policy}
    source = supplied if argument == "source" else source_path("shared/base_iri")
    if argument == "metadata":
        options["metadata_file"] = supplied
    result = invoke.convert(source, options=options, workdir=tmp_path,
                            native_diagnostics_only=argument == "metadata")
    assert result.configuration_error is None and result.conversion_started is True
    assert result.native is not None and result.diagnostics_exports == ()
    if argument == "source":
        assert result.outcome == "aborted" and result.ontology is None
        assert any(d.code == "UNPROCESSABLE_DOCUMENT" and d.severity == "ERROR"
                   for d in result.diagnostics)
    else:
        expected = "completed-with-errors" if input_policy == "best-effort" else "aborted"
        assert result.outcome == expected
        native = invoke.report_content(result)
        assert any(metadata_file_failure_diagnostic(record, path, failure, aborted=expected == "aborted")
                   for record in native.events), native.events
        if expected == "aborted":
            assert result.ontology is None
        else:
            assert (BASE.Person, RDF.type, OWL.Class) in result.ontology
            assert result.external_metadata_output == ()


def test_c13_python_metadata_file_failure_reader_requires_affirmative_condition_and_effect(tmp_path):
    """Harness only: C13 F1; same native record contract, no transformation credit."""
    path = tmp_path / "metadata.yaml"
    other_path = tmp_path / "other" / "metadata.yaml"
    abort = "Conversion aborted; no ontology is delivered."
    omit = "All external metadata omitted; source metadata and independent transformations retained."
    messages = {
        "missing": (f"Cannot read or parse metadata file {path}: [Errno 2] No such file or directory: {str(path)!r}.",
                    f"Metadata file {path} is missing.", f"Cannot read or parse metadata file {path}."),
        "unreadable": (f"Cannot read metadata file {path}: Is a directory.",
                       "The metadata file could not be read.", f"Cannot read or parse metadata file {path}."),
        "malformed": (f"Cannot read or parse metadata file {path}: Invalid YAML.",
                      f"YAML parsing failed for metadata file {path}.",
                      f"Cannot read or parse metadata file {path}.",
                      f"Cannot read or parse metadata file {path}: while parsing a block mapping\n"
                      "expected a mapping key, but found '<stream end>'\n"
                      '  in "<byte string>", line 2, column 1: other: [ ^.'),
        "wrong_root": (f"Metadata file {path} does not contain a top-level mapping.",
                       "The metadata file root is not a mapping."),
    }

    def record(code, message, effect, *, severity="ERROR", location=path):
        return severity, code, message, effect, ((str(location), None, "metadata file"),), None

    for code in ("METADATA_INPUT", "EXTERNAL_FILE_FAILURE", "CUSTOM_METADATA_ERROR"):
        for failure, variants in messages.items():
            for message in variants:
                for aborted, effect in ((True, abort), (False, omit), (True, "The transformation was aborted."),
                                        (False, "Omit all external metadata contributions; continue processing the source."),
                                        (False, "All external metadata was omitted and the conversion continued.")):
                    assert metadata_file_failure_diagnostic(record(code, message, effect), path, failure, aborted=aborted)
                assert not metadata_file_failure_diagnostic(record(code, message, omit), path, failure, aborted=True)
                assert not metadata_file_failure_diagnostic(record(code, message, abort), path, failure, aborted=False)
                for bad_effect in ("Conversion was not aborted.", "Conversion may be aborted.",
                                   "Conversion aborted; conversion continued.", "All external metadata not omitted.",
                                   "Only affected external metadata omitted.", "External metadata omission was ruled out.",
                                   "All external metadata omitted; external metadata retained."):
                    for aborted in (True, False):
                        assert not metadata_file_failure_diagnostic(record(code, message, bad_effect), path, failure, aborted=aborted)
            for wrong in ("Cannot serialize ontology.", "Selected metadata field title has an invalid value.",
                          f"Cannot read or parse metadata file {other_path}.",
                          f"Metadata file {path} was read and parsed successfully.",
                          f"It is not true that {variants[0]}", f"Possibly {variants[0]}",
                          f"{variants[0]} This failure was ruled out."):
                assert not metadata_file_failure_diagnostic(record(code, wrong, abort), path, failure, aborted=True)
    assert not metadata_file_failure_diagnostic(record("METADATA_INPUT", messages["missing"][1], abort),
                                                path, "wrong_root", aborted=True)
    assert not metadata_file_failure_diagnostic(record("METADATA_INPUT", f"Cannot read or parse metadata file {path}.", abort),
                                                path, "wrong_root", aborted=True)
    assert not metadata_file_failure_diagnostic(record("METADATA_INPUT", messages["wrong_root"][1], abort),
                                                path, "missing", aborted=True)
    assert not metadata_file_failure_diagnostic(record("METADATA_INPUT", messages["unreadable"][0], abort),
                                                path, "missing", aborted=True)
    assert not metadata_file_failure_diagnostic(record("METADATA_INPUT", messages["missing"][0], abort),
                                                path, "malformed", aborted=True)
    assert not metadata_file_failure_diagnostic(record("METADATA_INPUT", messages["unreadable"][1], abort, location=other_path),
                                                path, "unreadable", aborted=True)
    assert not metadata_file_failure_diagnostic(record("METADATA_INPUT", messages["missing"][0], abort, severity="WARNING"),
                                                path, "missing", aborted=True)
    for stable in ("PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
                   "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY"):
        assert not metadata_file_failure_diagnostic(record(stable, messages["missing"][0], abort),
                                                    path, "missing", aborted=True)


def test_c2_metadata_file_failure_reader_accepts_yaml_constructor_details(tmp_path):
    """Rules: DK-GEN-09, DK-DIAG-04, DK-DIAG-05.

    Harness only: C2/T1 YAML-constructor details and emit_metadata stage sensitivity.
    """
    path = tmp_path / "metadata.yaml"
    abort = "Conversion aborted; no ontology is delivered."
    omit = "All external metadata omitted; source metadata and independent transformations retained."

    def record(code, message, effect, *, severity="ERROR", location=path):
        return severity, code, message, effect, ((str(location), None, "metadata file"),), None

    # Native calendar-constructor wording from Python 3.12/3.13 and 3.14.
    # The detailed form must not depend on the fixture's particular date.
    for detail in ("day is out of range for month", "month must be in 1..12", "year 0 is out of range",
                   "YAML constructor error", "invalid date",
                   "day 30 must be in range 1..28 for month 2 in year 2026",
                   "day 30 must be in range 1..29 for month 2 in year 2024",
                   "day 31 must be in range 1..30 for month 4 in year 2026",
                   "day 0 must be in range 1..31 for month 1 in year 2026",
                   "month must be in 1..12, not 13", "year must be in 1..9999, not 0"):
        message = f"Cannot read or parse metadata file {path}: {detail}."
        assert metadata_file_failure_diagnostic(record("METADATA_INPUT", message, abort), path, "malformed", aborted=True)
        assert metadata_file_failure_diagnostic(record("METADATA_INPUT", message, omit), path, "malformed", aborted=False)
        assert metadata_file_failure_diagnostic(record("CUSTOM_METADATA_ERROR", message, abort),
                                                path, "malformed", aborted=True)
        assert not metadata_file_failure_diagnostic(record("INTERNAL_TRANSFORMATION_FAILURE", message, abort),
                                                    path, "malformed", aborted=True)
        assert not metadata_file_failure_diagnostic(record("METADATA_INPUT", message, abort),
                                                    path, "missing", aborted=True)
        assert not metadata_file_failure_diagnostic(record("METADATA_INPUT", message, omit),
                                                    path, "malformed", aborted=True)
        assert not metadata_file_failure_diagnostic(record("METADATA_INPUT", message, abort),
                                                    path, "malformed", aborted=False)
        assert not metadata_file_failure_diagnostic(record("METADATA_INPUT", message, abort, severity="WARNING"),
                                                    path, "malformed", aborted=True)
        assert not metadata_file_failure_diagnostic(record("METADATA_INPUT", f"It is not true that {message}", abort),
                                                    path, "malformed", aborted=True)
        assert not metadata_file_failure_diagnostic(
            record("METADATA_INPUT", f"Cannot read or parse metadata file {tmp_path / 'other' / 'metadata.yaml'}: {detail}.", abort),
            path, "malformed", aborted=True)
        assert not metadata_file_failure_diagnostic(
            record("METADATA_FIELD", f"Selected metadata field title has an invalid value: {detail}.", omit),
            path, "malformed", aborted=False)

    for detail in ("day 28 must be in range 1..28 for month 2 in year 2026",  # valid day
                   "day 30 must be in range 1..28 for month 2 in year 2024",  # false range
                   "day 30 must be in range 1..28 for month 13 in year 2026",
                   "month must be in 1..12, not 2", "year must be in 1..9999, not 2026",
                   "day 30 must be in range 1..28 for month 2 in year 2026; no date error occurred",
                   "ValueError: unexpected metadata operation"):
        message = f"Cannot read or parse metadata file {path}: {detail}."
        for effect, aborted in ((abort, True), (omit, False)):
            assert not metadata_file_failure_diagnostic(record("METADATA_INPUT", message, effect),
                                                        path, "malformed", aborted=aborted)

    cause = "RD04-EMIT-METADATA-VALUE-418"
    assert transformation_failure_diagnostic(
        "ERROR", f"Unexpected internal failure in stage 'emit_metadata': ValueError: {cause}.",
        "Conversion aborted; no ontology or provenance sidecar is delivered.", cause, stage="emit_metadata")
    assert not transformation_failure_diagnostic(
        "ERROR", f"Unexpected internal failure in stage 'read_metadata': ValueError: {cause}.",
        "Conversion aborted.", cause, stage="emit_metadata")
    assert not transformation_failure_diagnostic(
        "ERROR", f"Unexpected internal failure in stage 'emit_metadata': ValueError: {cause}.",
        f"The cause was not {cause}.", cause, stage="emit_metadata")



def test_c13_python_native_metadata_reader_receives_alternative_codes(invoke, source_path, tmp_path):
    """Rules: DK-GEN-09, DK-DIAG-04. Harness only; no transformation coverage credit.

    Relabel a real emitted diagnostic, then exercise the same observation and
    native-record reader used by the C13 behavioral cases. No outcome, wording,
    locator, artifact or policy effect is injected.
    """
    path = tmp_path / "metadata.yaml"  # absent
    source = source_path("shared/base_iri")
    for policy in ("strict", "best-effort"):
        aborted = policy == "strict"
        options = {"base_iri": str(BASE), "provenance": "none", "input_policy": policy,
                   "metadata_file": _C13PathLike(str(path))}
        baseline = invoke.convert(source, options=options, workdir=tmp_path, native_diagnostics_only=True)
        original = invoke.report_content(baseline)
        record = next(r for r in original.events
                      if metadata_file_failure_diagnostic(r, path, "missing", aborted=aborted))
        # An unknown identifier and one already used by an unrelated provisional
        # reader must both reach the native-record reader without classification.
        for code in ("CUSTOM_METADATA_ERROR", "MISSING_CLASS_NAME"):
            if code == record[1]:
                continue
            altered = (record[0], code, *record[2:])
            expected = Counter(original.events)
            expected[altered] += expected.pop(record)
            with relabel_native_diagnostic_for_harness(record, code):
                observed = invoke.convert(source, options=options, workdir=tmp_path, native_diagnostics_only=True)
            content = invoke.report_content(observed)
            assert Counter(content.events) == expected
            assert any(r == altered and metadata_file_failure_diagnostic(r, path, "missing", aborted=aborted)
                       for r in content.events)
            assert observed.configuration_error is None and observed.conversion_started is True
            assert observed.diagnostics_exports == () and observed.outcome == baseline.outcome == content.outcome
            assert observed.external_metadata_output == baseline.external_metadata_output
            if aborted:
                assert observed.ontology is None
            else:
                assert_graph_equal(observed.ontology, baseline.ontology)
            with pytest.raises(ImplementationUnavailable):
                _ = observed.diagnostics  # no simulated empty semantic snapshot


@pytest.mark.parametrize('mode', ['embedded', 'sidecar'])
def test_python_direct_serialization_errors_do_not_write_or_mutate_result(
        invoke, source_path, tmp_path, mode):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05; §15. RD-04 Decision 2 (Q4-A, Q1-A)."""
    result = invoke.convert(
        source_path('shared/core_model'),
        options={'base_iri': str(BASE), 'iri_strategy': 'id', 'provenance': mode},
        workdir=tmp_path,
    )
    assert result.outcome == 'completed'
    before_diag = diagnostic_signatures(invoke.read_diagnostics(result))
    before_ont = Graph() + invoke.read_ontology(result)
    before_prov = Graph() + invoke.read_provenance(result) if mode == 'sidecar' else None

    for fault in (Fault('ontology', 'serialize'), Fault('ontology', 'encode')):
        out = invoke.serialize(result, target='ontology', faults=(fault,))
        assert out.failure is not None and out.data is None
        assert not list(tmp_path.iterdir())
        assert invoke.read_outcome(result) == 'completed'
        assert diagnostic_signatures(invoke.read_diagnostics(result)) == before_diag
        assert_graph_equal(invoke.read_ontology(result), before_ont)

    if mode == 'sidecar':
        prov_out = invoke.serialize(result, target='provenance', faults=(Fault('provenance', 'serialize'),))
        assert prov_out.failure is not None and prov_out.data is None
        assert not list(tmp_path.iterdir())
        assert invoke.read_outcome(result) == 'completed'
        assert diagnostic_signatures(invoke.read_diagnostics(result)) == before_diag
        assert_graph_equal(invoke.read_ontology(result), before_ont)
        assert_graph_equal(invoke.read_provenance(result), before_prov)
    else:
        unavailable = invoke.serialize(result, target='provenance')
        assert unavailable.failure is not None and unavailable.data is None
        assert not list(tmp_path.iterdir())
        assert invoke.read_outcome(result) == 'completed'
        assert diagnostic_signatures(invoke.read_diagnostics(result)) == before_diag

    aborted = invoke.convert(
        tmp_path / 'missing_source.json',
        options={'base_iri': str(BASE), 'provenance': mode},
        workdir=tmp_path,
    )
    assert aborted.outcome == 'aborted'
    aborted_diag = diagnostic_signatures(invoke.read_diagnostics(aborted))
    aborted_ser = invoke.serialize(aborted, target='ontology')
    assert aborted_ser.failure is not None and aborted_ser.data is None
    assert invoke.read_outcome(aborted) == 'aborted'
    assert invoke.read_ontology(aborted) is None
    assert diagnostic_signatures(invoke.read_diagnostics(aborted)) == aborted_diag


@pytest.mark.parametrize('abort_cause', ['policy_abort', 'duplicate_abort', 'required_provenance', 'internal_failure'])
def test_python_deliver_on_aborted_result_is_noop_and_preserves_existing_files(
        invoke, source_json, tmp_path, abort_cause):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05; §15. RD-04 Decision 2 (Q4-A)."""
    document = source_json('shared/binary_relation')
    options = {'base_iri': str(BASE), 'iri_strategy': 'id', 'provenance': 'sidecar', 'input_policy': 'strict'}
    faults = ()
    if abort_cause == 'policy_abort':
        source_element(document, 'tFocus')['propertyType'] = None
    elif abort_cause == 'duplicate_abort':
        document['model']['contents'].append(copy.deepcopy(source_element(document, 'cA')))
    elif abort_cause == 'required_provenance':
        faults = (Fault('provenance', 'construct'),)
    else:
        faults = (Fault('transformation', 'emit_relations'),)

    source = write_input(tmp_path, document)
    result = invoke.convert(source, options=options, workdir=tmp_path, faults=faults)
    assert result.outcome == 'aborted'
    before_diag = diagnostic_signatures(invoke.read_diagnostics(result))

    destination = tmp_path / 'existing.ttl'
    sidecar = tmp_path / 'existing.provenance.ttl'
    destination.write_bytes(b'OLD_ONTOLOGY\n')
    sidecar.write_bytes(b'OLD_SIDECAR\n')

    delivered = invoke.deliver(result, output_path=destination)
    assert delivered.failure is None
    assert delivered.observation.outcome == 'aborted'
    assert delivered.observation.ontology is None
    assert delivered.observation.provenance is None
    assert delivered.observation.valid_artifacts == ()
    assert delivered.observation.delivery_failures == ()
    assert diagnostic_signatures(invoke.read_diagnostics(delivered.observation)) == before_diag
    assert destination.read_bytes() == b'OLD_ONTOLOGY\n'
    assert sidecar.read_bytes() == b'OLD_SIDECAR\n'


@pytest.mark.parametrize('policy,partial', [('strict', False), ('best-effort', True)],
                         ids=['strict_clean', 'best_effort_partial'])
@pytest.mark.parametrize('old_files', [False, True], ids=['new_files', 'old_files'])
def test_python_late_sidecar_output_provenance_failure_aborts_before_writing_files(
        invoke, source_json, tmp_path, policy, partial, old_files):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05; §15. RD-04 Decision 2 (Q1-A, Q4-A)."""
    document = source_json('shared/binary_relation')
    if partial:
        source_element(document, 'tFocus')['propertyType'] = None
    source = write_input(tmp_path, document)
    result = invoke.convert(
        source, options={'base_iri': str(BASE), 'iri_strategy': 'id', 'provenance': 'sidecar', 'input_policy': policy},
        workdir=tmp_path,
    )
    assert result.outcome == ('completed-with-errors' if partial else 'completed')
    before_count = len(result.diagnostics)

    destination = tmp_path / 'model.ttl'
    sidecar = tmp_path / 'model.provenance.ttl'
    if old_files:
        destination.write_bytes(b'OLD_ONTOLOGY\n')
        sidecar.write_bytes(b'OLD_SIDECAR\n')

    delivered = invoke.deliver(result, output_path=destination, faults=(Fault('provenance', 'output_construct'),))
    actual = delivered.observation
    assert actual.outcome == 'aborted'
    assert actual.ontology is None and actual.provenance is None
    assert actual.valid_artifacts == ()
    assert len(actual.diagnostics) > before_count
    assert any(d.kind == 'required_provenance' and d.severity == 'ERROR' and d.code == 'REQUIRED_PROVENANCE'
               for d in actual.diagnostics)
    if partial:
        assert any(d.kind == 'failed_relation' and d.severity == 'ERROR' for d in actual.diagnostics)
    if old_files:
        assert destination.read_bytes() == b'OLD_ONTOLOGY\n' and sidecar.read_bytes() == b'OLD_SIDECAR\n'
    else:
        assert not destination.exists() and not sidecar.exists()

    report_path = tmp_path / 'late_prov_abort.json'
    assert invoke.export_diagnostics(actual, report_path).failure is None
    report = invoke.read_report(report_path)
    assert report.outcomes == ('aborted',)
    assert any(d.code == 'REQUIRED_PROVENANCE' and d.severity == 'ERROR' for d in report.diagnostics)


@pytest.mark.parametrize('case', ['ontology_unexpected', 'sidecar_encode', 'sidecar_unexpected'])
@pytest.mark.parametrize('old_files', [False, True], ids=['new_files', 'old_files'])
def test_python_delivery_unexpected_runtime_and_sidecar_encode_failures(
        invoke, source_path, tmp_path, monkeypatch, case, old_files):
    """Rules: DK-GEN-10, DK-DIAG-04, DK-DIAG-05; §15. RD-04 Decision 2 (Q1-A)."""
    result = invoke.convert(
        source_path('shared/base_iri'),
        options={'base_iri': str(BASE), 'provenance': 'sidecar'},
        workdir=tmp_path,
    )
    destination = tmp_path / 'model.ttl'
    sidecar = tmp_path / 'model.provenance.ttl'
    if old_files:
        destination.write_bytes(b'OLD_ONTOLOGY\n')
        sidecar.write_bytes(b'OLD_SIDECAR\n')

    if case == 'ontology_unexpected':
        fault = Fault('ontology', 'unexpected', destination)
        kind, expected_code = 'ontology', 'ONTOLOGY_DELIVERY'
    elif case == 'sidecar_encode':
        fault = Fault('sidecar', 'encode', sidecar)
        kind, expected_code = 'sidecar', 'SIDECAR_DELIVERY'
    else:
        fault = Fault('sidecar', 'unexpected', sidecar)
        kind, expected_code = 'sidecar', 'SIDECAR_DELIVERY'

    delivered = invoke.deliver(result, output_path=destination, faults=(fault,))
    actual = delivered.observation
    assert delivered.failure is not None
    assert actual.outcome == 'completed'
    assert actual.pre_delivery_ontology is not None
    assert_graph_equal(actual.ontology, actual.pre_delivery_ontology)
    assert actual.provenance_mode == 'sidecar'
    assert any(d.kind == kind + '_delivery' and d.severity == 'ERROR' and d.code == expected_code
               for d in actual.diagnostics)
    if kind == 'ontology':
        assert actual.valid_artifacts == ()
        if old_files:
            assert destination.read_bytes() == b'OLD_ONTOLOGY\n' and sidecar.read_bytes() == b'OLD_SIDECAR\n'
        else:
            assert not destination.exists() and not sidecar.exists()
    else:
        assert destination in actual.valid_artifacts and sidecar not in actual.valid_artifacts
        assert_graph_equal(_parse_turtle_exact(monkeypatch, destination), actual.pre_delivery_ontology)
        if old_files:
            assert sidecar.read_bytes() == b'OLD_SIDECAR\n'
        else:
            assert not sidecar.exists()
