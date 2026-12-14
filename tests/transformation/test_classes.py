"""Class mappings, set constraints, enumeration identity, and class flags."""

import copy
from itertools import combinations

import pytest
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, XSD

from tests.support.data import fixture_issues, source_element, write_input
from tests.support.invocation import diagnostic_record_counts, diagnostic_signatures, generated_comment_meanings
from tests.support.rdf import (assert_contains, assert_graph_equal, assert_selected_equal, load_graph,
                               one_object, one_subject, rdf_list)


BASE = Namespace("https://example.test/model#")
POLICIES = ["strict", "tolerant", "best-effort"]
ULTIMATE = {"collective", "kind", "mode", "quality", "quantity", "relator", "type"}
GROUPS = [
    {"abstract", "datatype", "enumeration"}, {"event"}, {"situation"},
    {"kind", "collective", "quantity", "relator", "mode", "quality", "subkind", "role",
     "phase", "category", "mixin", "roleMixin", "phaseMixin", "historicalRole",
     "historicalRoleMixin", "type"},
]
STABLE_DIAGNOSTIC_CODES = frozenset({
    "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
    "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY",
})


def _pairs(graph):
    return {frozenset((s, o)) for s, o in graph.subject_objects(OWL.disjointWith)}


def _pair_set(values):
    return {frozenset(pair) for pair in combinations(values, 2)}


def _assert_values(graph, enum, values, *, complete):
    """Inspect asserted membership, closure and inequality, never entailments.

    OWL permits equivalent anonymous enumeration expressions and either
    members/distinctMembers on AllDifferent. Collection order is immaterial.
    Several AllDifferent groups may establish the required pairs.
    """
    values = set(values)
    assert (enum, RDF.type, OWL.Class) in graph
    assert set(graph.subjects(RDF.type, enum)) == values
    for value in values:
        assert (value, RDF.type, OWL.NamedIndividual) in graph
    expressions = {enum} | set(graph.objects(enum, OWL.equivalentClass)) | set(graph.subjects(OWL.equivalentClass, enum))
    closures = [rdf_list(graph, head) for expr in expressions for head in graph.objects(expr, OWL.oneOf)]
    if complete:
        assert closures
        assert all(len(members) == len(values) and set(members) == values for members in closures)
    else:
        assert not closures
    difference_pairs = set()
    for axiom in graph.subjects(RDF.type, OWL.AllDifferent):
        heads = set(graph.objects(axiom, OWL.members)) | set(graph.objects(axiom, OWL.distinctMembers))
        assert heads
        for head in heads:
            members = rdf_list(graph, head)
            assert len(members) >= 2 and len(set(members)) == len(members)
            assert set(members) <= values
            difference_pairs |= _pair_set(members)
    assert difference_pairs == _pair_set(values)
    assert not (enum, OWL.equivalentClass, OWL.Nothing) in graph
    assert not (OWL.Nothing, OWL.equivalentClass, enum) in graph
    assert not (enum, RDFS.subClassOf, OWL.Nothing) in graph


def _assert_comment(result, target, field, value):
    meanings = [c for c in generated_comment_meanings(result.ontology, target) if c.field == field]
    assert {c.value for c in meanings} == {value}
    for meaning in meanings:
        assert isinstance(meaning.literal, Literal)
        assert (target, RDFS.comment, meaning.literal) in result.ontology
    return meanings


def _without_comments(graph, meanings):
    stripped = Graph() + graph
    for meaning in meanings:
        stripped.remove((meaning.subject, RDFS.comment, meaning.literal))
    return stripped


def _logic(graph):
    """For the flag-only single-class input, ignore only annotation/header data.

    Every other asserted triple participates, including unexpected properties,
    anonymous restrictions and auxiliary resources. This is not a reasoner.
    """
    output = Graph()
    for s, p, o in graph:
        if p == RDF.type and o == OWL.AnnotationProperty:
            continue  # annotation vocabulary declarations add no class constraint
        if s != URIRef("https://example.test/model") and p not in {RDFS.comment, RDFS.label, DCTERMS.identifier, DCTERMS.description}:
            output.add((s, p, o))
    return output


@pytest.mark.parametrize("members_predicate", ["members", "distinctMembers"])
@pytest.mark.parametrize("expression", ["direct", "equivalent_anonymous"])
def test_rdf_helper_enum_assertions_accept_unordered_owl_list_forms(members_predicate, expression):
    """Harness only: validate the assertion helper, not a simulated conversion."""
    closure = ":E owl:oneOf (:b :a)." if expression == "direct" else ":E owl:equivalentClass [a owl:Class; owl:oneOf (:b :a)]."
    graph = Graph().parse(data='''@prefix : <urn:helper:> .
        @prefix owl: <http://www.w3.org/2002/07/owl#> .
        :E a owl:Class . :a a owl:NamedIndividual, :E .
        :b a owl:NamedIndividual, :E .
        [] a owl:AllDifferent; owl:''' + members_predicate + ''' (:a :b).
        ''' + closure, format="turtle")
    _assert_values(graph, URIRef("urn:helper:E"), {URIRef("urn:helper:a"), URIRef("urn:helper:b")}, complete=True)
    with pytest.raises(AssertionError):
        _assert_values(graph, URIRef("urn:helper:E"), {URIRef("urn:helper:a"), URIRef("urn:helper:b")}, complete=False)
    graph.remove((URIRef("urn:helper:b"), RDF.type, URIRef("urn:helper:E")))
    with pytest.raises(AssertionError):
        _assert_values(graph, URIRef("urn:helper:E"), {URIRef("urn:helper:a"), URIRef("urn:helper:b")}, complete=True)


@pytest.mark.parametrize("input_policy", POLICIES)
def test_domain_classes_and_exact_stereotype_disjointness(run, source_json, input_policy):
    """Rules: DK-CLS-01, DK-CLS-03, DK-CLS-04, DK-DIAG-15, DK-GEN-02.

    No hierarchy exists here, so the permission to omit redundant inherited
    pairs cannot hide a missing pair. Every group member and same-stereotype
    ultimate pair is represented in this one bounded matrix.
    """
    source = source_json("classes/disjointness")
    classes = [c for c in source["model"]["contents"] if c["id"] not in {"dInt", "dVoid"}]
    result = run("classes/disjointness", iri_strategy="id", input_policy=input_policy)
    assert result.outcome == "completed"
    assert {s for s in result.ontology.subjects(RDF.type, OWL.Class) if isinstance(s, URIRef) and str(s).startswith(str(BASE))} == {BASE[c["id"]] for c in classes}
    required = set()
    for left, right in combinations(classes, 2):
        ls, rs = left["stereotype"], right["stereotype"]
        if (ls in ULTIMATE and rs in ULTIMATE) or next(i for i, g in enumerate(GROUPS) if ls in g) != next(i for i, g in enumerate(GROUPS) if rs in g):
            required.add(frozenset((BASE[left["id"]], BASE[right["id"]])))
    assert _pairs(result.ontology) == required
    assert not list(result.ontology.subjects(RDF.type, OWL.AllDisjointClasses))
    for omitted in (BASE.dInt, BASE.dVoid):
        assert not any(omitted in triple for triple in result.ontology)
    assert not any(XSD.int in pair for pair in _pairs(result.ontology))
    assert not any(d.severity in {"WARNING", "ERROR"} for d in result.diagnostics)
    abstract = [d for d in result.diagnostics if d.kind == "abstractness"]
    assert abstract and all(d.severity == "INFO" for d in abstract)
    assert not any("stereotype_disjointness_omitted" in d.facts for d in abstract)


@pytest.mark.parametrize("size", [2, 3], ids=["two_members", "three_members"])
@pytest.mark.parametrize("complete,disjoint", [(False, False), (False, True), (True, False), (True, True)], ids=["neither", "disjoint_only", "complete_only", "both"])
def test_generalization_set_flags_are_independent(run, source_json, source_path, tmp_path, size, complete, disjoint):
    """Rules: DK-CLS-02, DK-CLS-06, DK-CLS-07, DK-GEN-02."""
    document = source_json("classes/generalization_sets")
    gs = source_element(document, "gsMain")
    gs.update(isComplete=complete, isDisjoint=disjoint, generalizations=gs["generalizations"][:size])
    result = run(path=write_input(tmp_path, document), iri_strategy="id")
    assert result.outcome == "completed"
    assert_contains(result.ontology, load_graph(source_path("classes/generalization_sets", "expected.ttl")))
    specifics = [BASE.cB, BASE.cC, BASE.cD][:size]
    assert _pairs(result.ontology) == (_pair_set(specifics) if disjoint else set())
    unions = list(result.ontology.objects(BASE.cA, RDFS.subClassOf))
    unions = [node for node in unions if isinstance(node, BNode)]
    if complete:
        assert len(unions) == 1
        assert (unions[0], RDF.type, OWL.Class) in result.ontology
        members = rdf_list(result.ontology, one_object(result.ontology, unions[0], OWL.unionOf))
        assert len(members) == size and set(members) == set(specifics)
    else:
        assert not unions
        assert not list(result.ontology.triples((None, OWL.unionOf, None)))
    assert not list(result.ontology.triples((None, OWL.disjointUnionOf, None)))
    assert not any(d.kind == "semantic_validation" or d.severity in {"WARNING", "ERROR"} for d in result.diagnostics)


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("complete,disjoint", [(False, False), (False, True), (True, False), (True, True)], ids=["neither", "disjoint_only", "complete_only", "both"])
def test_singleton_completeness_has_reverse_edge_and_explanatory_info(run, source_json, tmp_path, input_policy, complete, disjoint):
    """Rules: DK-CLS-02, DK-CLS-06, DK-CLS-08, DK-DIAG-14, DK-DIAG-05."""
    document = source_json("classes/generalization_sets")
    gs = source_element(document, "gsMain")
    gs.update(isComplete=complete, isDisjoint=disjoint, generalizations=gs["generalizations"][:1])
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert result.outcome == "completed"
    assert (BASE.cB, RDFS.subClassOf, BASE.cA) in result.ontology
    assert ((BASE.cA, RDFS.subClassOf, BASE.cB) in result.ontology) == complete
    assert not _pairs(result.ontology)
    for predicate in (OWL.unionOf, OWL.equivalentClass, OWL.disjointUnionOf):
        assert not list(result.ontology.triples((None, predicate, None)))
    events = [d for d in result.diagnostics if d.kind == "singleton_completeness"]
    if complete:
        assert events
        assert any({"gsMain", "cA", "cB"} <= set(d.identified_sources) and
                   {"extensional_equivalence", "distinct_identifiers"} <= d.facts for d in events)
        assert all(d.severity == "INFO" for d in events)
    else:
        assert not events
    assert not any(d.severity in {"WARNING", "ERROR"} for d in result.diagnostics)


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("complete,disjoint", [(False, False), (False, True), (True, False), (True, True)], ids=["neither", "disjoint_only", "complete_only", "both"])
def test_explicit_empty_generalization_set_is_error_regardless_of_flags(run, source_json, source_path, tmp_path, input_policy, complete, disjoint):
    """Rules: DK-DIAG-12, DK-DIAG-05, DK-CLS-02, DK-CLS-06, DK-CLS-07."""
    document = source_json("classes/generalization_sets")
    source_element(document, "gsMain").update(generalizations=[], isComplete=complete, isDisjoint=disjoint)
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert any(d.kind == "empty_generalization_set" and d.severity == "ERROR" for d in result.diagnostics)
    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
    else:
        assert result.outcome == "completed-with-errors"
        assert_contains(result.ontology, load_graph(source_path("classes/generalization_sets", "expected.ttl")))
        assert not _pairs(result.ontology)
        assert not list(result.ontology.objects(BASE.cA, RDFS.subClassOf))
        for predicate in (OWL.unionOf, OWL.disjointUnionOf, OWL.equivalentClass):
            assert not list(result.ontology.triples((None, predicate, None)))
        assert not any(d.kind == "singleton_completeness" for d in result.diagnostics)


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("survivors", [2, 1, 0], ids=["two_survivors", "one_survivor", "no_survivors"])
@pytest.mark.parametrize("failure", ["unresolved_reference", "failed_generalization"])
def test_partial_set_retains_only_valid_disjoint_pairs_never_coverage(run, source_json, tmp_path, input_policy, survivors, failure):
    """Rules: DK-CLS-02, DK-CLS-06, DK-CLS-09, DK-DIAG-05, DK-DIAG-14.

    Categorizer is explicitly null; categorized recovery is covered in
    test_higher_order.py under the accepted RD-02 recovery decision.
    """
    document = source_json("classes/generalization_sets")
    gs = source_element(document, "gsMain")
    gs.update(isDisjoint=True, isComplete=True)
    for index in range(survivors, 3):
        member = gs["generalizations"][index]
        if failure == "unresolved_reference":
            member["id"] = "missingGen" + str(index)
        else:
            source_element(document, member["id"])["specific"] = None
    assert fixture_issues(document)
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert any(d.severity == "ERROR" for d in result.diagnostics)
    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
        return
    assert result.outcome == "completed-with-errors"
    specifics = [BASE.cB, BASE.cC, BASE.cD][:survivors]
    assert _pairs(result.ontology) == _pair_set(specifics)
    for name in ("cA", "cB", "cC", "cD", "cE", "cF"):
        assert (BASE[name], RDF.type, OWL.Class) in result.ontology
    for gen in document["model"]["contents"]:
        if gen["type"] == "Generalization" and gen["specific"] is not None:
            assert (BASE[gen["specific"]["id"]], RDFS.subClassOf, BASE[gen["general"]["id"]]) in result.ontology
    assert not list(result.ontology.objects(BASE.cA, RDFS.subClassOf))
    for predicate in (OWL.unionOf, OWL.equivalentClass, OWL.disjointUnionOf):
        assert not list(result.ontology.triples((None, predicate, None)))
    assert not any(d.kind == "singleton_completeness" for d in result.diagnostics)


def test_false_set_disjointness_does_not_cancel_stereotype_disjointness(run, source_json, tmp_path):
    """Rules: DK-CLS-03, DK-CLS-06, DK-CLS-07, DK-GEN-02."""
    document = source_json("classes/generalization_sets")
    for identifier in ("cB", "cC"):
        source_element(document, identifier)["stereotype"] = "kind"
    source_element(document, "gsMain")["isComplete"] = True
    result = run(path=write_input(tmp_path, document), iri_strategy="id")
    assert result.outcome == "completed"
    assert _pairs(result.ontology) == {frozenset((BASE.cB, BASE.cC))}
    head = one_object(result.ontology, BASE.cA, RDFS.subClassOf)
    assert set(rdf_list(result.ontology, one_object(result.ontology, head, OWL.unionOf))) == {BASE.cB, BASE.cC, BASE.cD}
    assert not any(d.severity == "ERROR" or d.kind == "semantic_validation" for d in result.diagnostics)


@pytest.mark.parametrize("failure", ["unresolved_reference", "failed_generalization"])
def test_partial_non_disjoint_set_does_not_invent_disjointness(run, source_json, tmp_path, failure):
    """Rules: DK-CLS-06, DK-CLS-09, DK-DIAG-05."""
    document = source_json("classes/generalization_sets")
    gs = source_element(document, "gsMain")
    gs.update(isComplete=True, isDisjoint=False)
    if failure == "unresolved_reference":
        gs["generalizations"][-1]["id"] = "missingGen"
    else:
        source_element(document, "gD")["specific"] = None
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy="best-effort")
    assert result.outcome == "completed-with-errors"
    assert any(d.severity == "ERROR" for d in result.diagnostics)
    assert not _pairs(result.ontology)
    assert not list(result.ontology.objects(BASE.cA, RDFS.subClassOf))
    assert (BASE.cB, RDFS.subClassOf, BASE.cA) in result.ontology
    assert (BASE.cC, RDFS.subClassOf, BASE.cA) in result.ontology


def _assert_failed_generalization_error(diagnostics, expected_ids, *, require_all=True):
    assert all(d.code != "INTERNAL_TRANSFORMATION_FAILURE" for d in diagnostics), diagnostics
    matched = [
        identifier for identifier in expected_ids
        if any(
            d.severity == "ERROR"
            and identifier in d.identified_sources
            and isinstance(d.code, str)
            and bool(d.code)
            and d.code not in STABLE_DIAGNOSTIC_CODES
            for d in diagnostics
        )
    ]
    if require_all:
        assert set(matched) == set(expected_ids), (expected_ids, diagnostics)
    else:
        assert matched, (expected_ids, diagnostics)


def _assert_no_coverage_or_singleton_completeness(result):
    graph = result.ontology
    assert not list(graph.objects(BASE.cA, RDFS.subClassOf))
    for predicate in (OWL.unionOf, OWL.equivalentClass, OWL.disjointUnionOf):
        assert not list(graph.triples((None, predicate, None)))
    assert not any(isinstance(s, BNode) for s in graph.subjects(RDF.type, OWL.Class))
    assert not list(graph.subjects(RDF.type, OWL.AllDisjointClasses))
    assert not any(
        d.kind == "singleton_completeness"
        or (
            d.severity == "INFO"
            and (
                {"extensional_equivalence", "distinct_identifiers"} & d.facts
                or {"gsMain", "cA", "cB"} <= set(d.identified_sources)
            )
        )
        for d in result.diagnostics
    ), result.diagnostics


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("scenario", [
    "null_general",
    "unresolved_general",
    "no_local_class_general",
    "both_generals_null",
    "three_members_one_general_null",
])
def test_partial_class_set_retains_disjointness_when_general_fails(
        run, source_json, tmp_path, input_policy, scenario):
    """Rules: DK-CLS-02, DK-CLS-06, DK-CLS-08, DK-CLS-09, DK-DIAG-05, DK-DIAG-14.

    Audit remediation C11: when a class generalization fails on its general
    classifier while its specific classifier remains resolved and generated,
    best-effort retains pairwise disjointness among available specific classes
    while omitting coverage and singleton completeness.
    """
    document = source_json("classes/generalization_sets")
    gs = source_element(document, "gsMain")
    gs.update(isDisjoint=True, isComplete=True, categorizer=None)
    if scenario != "three_members_one_general_null":
        gs["generalizations"] = [
            {"id": "gB", "type": "Generalization"},
            {"id": "gC", "type": "Generalization"},
        ]

    if scenario == "unresolved_general":
        source_element(document, "gC")["general"] = {"id": "missingGeneral", "type": "Class"}
        expected_defects = {"unresolved_reference:missingGeneral"}
        failed_ids = ("gC",)
    elif scenario == "no_local_class_general":
        primitive = copy.deepcopy(source_element(document, "cA"))
        primitive.update(id="dString", name="string", stereotype="datatype")
        document["model"]["contents"].append(primitive)
        source_element(document, "gC")["general"] = {"id": "dString", "type": "Class"}
        expected_defects = frozenset()
        failed_ids = ("gC",)
    elif scenario == "both_generals_null":
        source_element(document, "gB")["general"] = None
        source_element(document, "gC")["general"] = None
        expected_defects = {"malformed_reference"}
        failed_ids = ("gB", "gC")
    else:
        source_element(document, "gC")["general"] = None
        expected_defects = {"malformed_reference"}
        failed_ids = ("gC",)

    assert fixture_issues(document) == expected_defects
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    _assert_failed_generalization_error(result.diagnostics, failed_ids, require_all=(input_policy == "best-effort"))
    assert not any(
        d.kind == "singleton_completeness"
        or (d.severity == "INFO" and {"extensional_equivalence", "distinct_identifiers"} & d.facts)
        for d in result.diagnostics
    )

    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None and result.provenance is None
        return

    assert result.outcome == "completed-with-errors" and result.ontology is not None
    graph = result.ontology
    expected_classes = {BASE[name] for name in ("cA", "cB", "cC", "cD", "cE", "cF")}
    assert {s for s in graph.subjects(RDF.type, OWL.Class) if isinstance(s, URIRef)} == expected_classes
    for name, label in (("cA", "A"), ("cB", "B"), ("cC", "C"), ("cD", "D"), ("cE", "E"), ("cF", "F")):
        assert (BASE[name], RDFS.label, Literal(label)) in graph
    expected_edges = {(BASE.cD, BASE.cA), (BASE.cE, BASE.cB), (BASE.cF, BASE.cA)}
    if scenario != "both_generals_null":
        expected_edges.add((BASE.cB, BASE.cA))
    assert set(graph.subject_objects(RDFS.subClassOf)) == expected_edges
    assert not any(BASE.gC in triple for triple in graph)
    assert not any(BASE.gsMain in triple for triple in graph)
    if scenario == "both_generals_null":
        assert not any(BASE.gB in triple for triple in graph)
    elif scenario == "unresolved_general":
        assert not any(BASE.missingGeneral in triple for triple in graph)
    elif scenario == "no_local_class_general":
        assert not any(term in {BASE.dString, XSD.string} for triple in graph for term in triple)
    assert not list(graph.subjects(RDF.type, OWL.NamedIndividual))
    _assert_no_coverage_or_singleton_completeness(result)
    expected_specifics = (
        [BASE.cB, BASE.cC, BASE.cD]
        if scenario == "three_members_one_general_null"
        else [BASE.cB, BASE.cC]
    )
    assert _pairs(graph) == _pair_set(expected_specifics)


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("boundary", ["non_disjoint_general_null", "unavailable_specific_primitive"])
def test_partial_class_set_general_failure_preserves_non_disjoint_and_unusable_specific_boundaries(
        run, source_json, tmp_path, input_policy, boundary):
    """Rules: DK-CLS-01, DK-CLS-02, DK-CLS-06, DK-CLS-08, DK-CLS-09, DK-DAT-02, DK-DIAG-05, DK-DIAG-14.

    Audit remediation C11: neither a non-disjoint partial set nor a specific
    classifier without a generated local owl:Class emits pairwise disjointness.
    """
    document = source_json("classes/generalization_sets")
    gs = source_element(document, "gsMain")
    gs.update(
        isComplete=True,
        isDisjoint=(boundary == "unavailable_specific_primitive"),
        categorizer=None,
        generalizations=[
            {"id": "gB", "type": "Generalization"},
            {"id": "gC", "type": "Generalization"},
        ],
    )
    if boundary == "non_disjoint_general_null":
        source_element(document, "gC")["general"] = None
        expected_defects = {"malformed_reference"}
    else:
        source_element(document, "cC").update(stereotype="datatype", name="string")
        expected_defects = frozenset()

    assert fixture_issues(document) == expected_defects
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    _assert_failed_generalization_error(result.diagnostics, ("gC",))
    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None and result.provenance is None
        return

    assert result.outcome == "completed-with-errors" and result.ontology is not None
    graph = result.ontology
    expected_classes = {BASE[name] for name in ("cA", "cB", "cD", "cE", "cF")}
    if boundary == "non_disjoint_general_null":
        expected_classes.add(BASE.cC)
    else:
        assert not any(term in {BASE.cC, XSD.string} for triple in graph for term in triple)
    assert {s for s in graph.subjects(RDF.type, OWL.Class) if isinstance(s, URIRef)} == expected_classes
    assert set(graph.subject_objects(RDFS.subClassOf)) == {
        (BASE.cB, BASE.cA), (BASE.cD, BASE.cA), (BASE.cE, BASE.cB), (BASE.cF, BASE.cA),
    }
    assert not _pairs(graph)
    _assert_no_coverage_or_singleton_completeness(result)


@pytest.mark.parametrize("input_policy", POLICIES)
def test_repeated_membership_retains_disjointness_when_general_fails(run, source_json, tmp_path, input_policy):
    """Rules: DK-GEN-12, DK-CLS-02, DK-CLS-06, DK-CLS-08, DK-CLS-09, DK-DIAG-05, DK-DIAG-14.

    Audit remediation C11: deduplicating repeated gB references must not
    suppress cB/cC disjointness or trigger singleton completeness when gC fails
    on its general reference.
    """
    document = source_json("classes/generalization_sets")
    gs = source_element(document, "gsMain")
    gs.update(
        isComplete=True,
        isDisjoint=True,
        categorizer=None,
        generalizations=[
            {"id": "gB", "type": "Generalization"},
            {"id": "gC", "type": "Generalization"},
        ],
    )
    source_element(document, "gC")["general"] = None
    observations = []
    for repeated in (False, True):
        if repeated:
            gs["generalizations"].insert(1, copy.deepcopy(gs["generalizations"][0]))
        assert fixture_issues(document) == {"malformed_reference"}
        result = run(
            path=write_input(tmp_path, document, f"general_fail_{repeated}.json"),
            iri_strategy="id",
            input_policy=input_policy,
        )
        observations.append(result)
        _assert_failed_generalization_error(result.diagnostics, ("gC",))
        if input_policy != "best-effort":
            assert result.outcome == "aborted" and result.ontology is None and result.provenance is None
        else:
            assert result.outcome == "completed-with-errors" and result.ontology is not None
            graph = result.ontology
            assert {s for s in graph.subjects(RDF.type, OWL.Class) if isinstance(s, URIRef)} == {
                BASE[name] for name in ("cA", "cB", "cC", "cD", "cE", "cF")
            }
            assert set(graph.subject_objects(RDFS.subClassOf)) == {
                (BASE.cB, BASE.cA), (BASE.cD, BASE.cA), (BASE.cE, BASE.cB), (BASE.cF, BASE.cA),
            }
            assert _pairs(graph) == {frozenset((BASE.cB, BASE.cC))}
            _assert_no_coverage_or_singleton_completeness(result)
    assert diagnostic_signatures(observations[0].diagnostics) == diagnostic_signatures(observations[1].diagnostics)


def _class_set_membership_output(result, general, specifics, *, complete):
    """Read the promised set constraints without fixing OWL union-list order."""
    graph = result.ontology
    assert result.outcome == "completed"
    for classifier in [general, *specifics]:
        assert (classifier, RDF.type, OWL.Class) in graph
    for specific in specifics:
        assert (specific, RDFS.subClassOf, general) in graph
        assert ((general, RDFS.subClassOf, specific) in graph) == (complete and len(specifics) == 1)
    assert _pairs(graph) == _pair_set(specifics)
    unions = [node for node in graph.objects(general, RDFS.subClassOf) if isinstance(node, BNode)]
    if complete and len(specifics) > 1:
        assert len(unions) == 1 and (unions[0], RDF.type, OWL.Class) in graph
        members = rdf_list(graph, one_object(graph, unions[0], OWL.unionOf))
        assert len(members) == len(specifics) and set(members) == set(specifics)
    else:
        assert not unions
        assert not list(graph.triples((None, OWL.unionOf, None)))
    for predicate in (OWL.equivalentClass, OWL.disjointUnionOf):
        assert not list(graph.triples((None, predicate, None)))


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("iri_strategy", ["name", "id"])
@pytest.mark.parametrize("case", ["singleton_complete", "singleton_open", "multi_complete"])
def test_repeated_membership_preserves_class_set_mappings(run, source_json, tmp_path, input_policy, iri_strategy, case):
    """Rules: DK-GEN-12, DK-CLS-02, DK-CLS-06, DK-CLS-07, DK-CLS-08, DK-DIAG-14, DK-DIAG-05.

    RD-02 membership identity, reviewed registration 2b427908a7e29d546486a616a22495ea0424f294.
    Canonical and repeated inputs are checked independently before comparison.
    """
    document = source_json("classes/generalization_sets")
    size = 2 if case == "multi_complete" else 1
    complete = case != "singleton_open"
    gs = source_element(document, "gsMain")
    gs.update(isComplete=complete, isDisjoint=True, generalizations=gs["generalizations"][:size])
    general = BASE.cA if iri_strategy == "id" else BASE.A
    specifics = [BASE.cB, BASE.cC][:size] if iri_strategy == "id" else [BASE.B, BASE.C][:size]
    observations = []
    for repeated in (False, True):
        if repeated:
            gs["generalizations"].append(copy.deepcopy(gs["generalizations"][0]))
        assert not fixture_issues(document)
        result = run(path=write_input(tmp_path, document, f"class_set_{repeated}.json"), iri_strategy=iri_strategy, input_policy=input_policy)
        observations.append(result)
        _class_set_membership_output(result, general, specifics, complete=complete)
        notices = [event for event in result.diagnostics if event.kind == "singleton_completeness"]
        if complete and size == 1:
            assert any(event.severity == "INFO" and {"gsMain", "cA", "cB"} <= set(event.identified_sources)
                       and {"extensional_equivalence", "distinct_identifiers"} <= event.facts for event in notices)
        else:
            assert not notices
        assert not any(event.severity in {"WARNING", "ERROR"} for event in result.diagnostics)
    assert diagnostic_signatures(observations[0].diagnostics) == diagnostic_signatures(observations[1].diagnostics)


@pytest.mark.parametrize("input_policy", POLICIES)
def test_repeated_membership_is_counted_within_each_class_set(run, source_json, tmp_path, input_policy):
    """Rules: DK-GEN-12, DK-CLS-08, DK-DIAG-14, DK-DIAG-05.

    RD-02 at 2b427908a7e29d546486a616a22495ea0424f294; no conversion-wide deduplication.
    """
    document = source_json("classes/generalization_sets")
    first = source_element(document, "gsMain")
    first.update(isComplete=True, isDisjoint=True, generalizations=first["generalizations"][:1])
    second = copy.deepcopy(first)
    second.update(id="gsOther", name="Other set")
    document["model"]["contents"].append(second)
    first["generalizations"].append(copy.deepcopy(first["generalizations"][0]))
    assert not fixture_issues(document)
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    _class_set_membership_output(result, BASE.cA, [BASE.cB], complete=True)
    notices = [event for event in result.diagnostics if event.kind == "singleton_completeness"]
    for identifier in ("gsMain", "gsOther"):
        assert any(event.severity == "INFO" and {identifier, "cA", "cB"} <= set(event.identified_sources)
                   and {"extensional_equivalence", "distinct_identifiers"} <= event.facts for event in notices)
    assert not any(event.severity in {"WARNING", "ERROR"} for event in result.diagnostics)


@pytest.mark.parametrize("identity", ["case", "whitespace", "unicode", "same_endpoints"])
def test_repeated_membership_keeps_distinct_class_generalization_declarations(run, source_json, tmp_path, identity):
    """Rules: DK-GEN-12, DK-CLS-02, DK-CLS-07, DK-CLS-08, DK-DIAG-14; §3.4.

    RD-02 at 2b427908a7e29d546486a616a22495ea0424f294. Two declarations remain
    two members even with identical endpoints; no new coverage mapping is chosen
    for the same-endpoint case. Only singleton treatment is forbidden there.
    """
    document = source_json("classes/generalization_sets")
    first, second = source_element(document, "gB"), source_element(document, "gC")
    identifiers = {"case": ("gB", "gb"), "whitespace": ("gB", " gB "),
                   "unicode": ("g\u00e9", "ge\u0301"), "same_endpoints": ("gB", "otherDeclaration")}[identity]
    first["id"], second["id"] = identifiers
    if identity == "same_endpoints":
        second["specific"] = copy.deepcopy(first["specific"])
    gs = source_element(document, "gsMain")
    gs.update(isComplete=True, isDisjoint=False,
              generalizations=[{"id": identifier, "type": "Generalization"} for identifier in identifiers])
    for repeated in (False, True):
        if repeated:
            gs["generalizations"].append(copy.deepcopy(gs["generalizations"][0]))
        assert not fixture_issues(document)
        result = run(path=write_input(tmp_path, document, f"distinct_{repeated}.json"), iri_strategy="id")
        assert result.outcome == "completed"
        assert (BASE.cB, RDFS.subClassOf, BASE.cA) in result.ontology
        assert (BASE.cA, RDFS.subClassOf, BASE.cB) not in result.ontology
        assert not any(event.kind == "singleton_completeness" for event in result.diagnostics)
        assert not list(result.ontology.triples((None, OWL.equivalentClass, None)))
        if identity != "same_endpoints":
            assert (BASE.cC, RDFS.subClassOf, BASE.cA) in result.ontology
            expression = one_object(result.ontology, BASE.cA, RDFS.subClassOf)
            values = rdf_list(result.ontology, one_object(result.ontology, expression, OWL.unionOf))
            assert len(values) == 2 and set(values) == {BASE.cB, BASE.cC}


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("failure", ["unresolved_member", "invalid_reference", "failed_member"])
@pytest.mark.parametrize("survivors", [1, 2], ids=["one_survivor", "two_survivors"])
def test_repeated_membership_preserves_class_set_failure_boundaries(run, source_json, tmp_path, input_policy, failure, survivors):
    """Rules: DK-GEN-12, DK-CLS-02, DK-CLS-06, DK-CLS-09, DK-DIAG-05, DK-DIAG-14.

    RD-02 at 2b427908a7e29d546486a616a22495ea0424f294. Categorizer remains null;
    categorized recovery is exercised separately in test_higher_order.py.
    """
    document = source_json("classes/generalization_sets")
    gs = source_element(document, "gsMain")
    gs.update(isComplete=True, isDisjoint=True, generalizations=gs["generalizations"][:survivors + 1])
    failed_id = gs["generalizations"][-1]["id"]
    if failure == "unresolved_member":
        gs["generalizations"][-1]["id"] = "missingMember"
        expected_defects = {"unresolved_reference:missingMember"}
    elif failure == "invalid_reference":
        gs["generalizations"][-1] = {"id": "gB", "type": "Class"}
        expected_defects = {"reference_type_mismatch:gB"}
    else:
        source_element(document, failed_id)["specific"] = None
        expected_defects = {"malformed_reference"}
    observations = []
    for repeated in (False, True):
        if repeated:
            gs["generalizations"].insert(1, copy.deepcopy(gs["generalizations"][0]))
        assert fixture_issues(document) == expected_defects
        result = run(path=write_input(tmp_path, document, f"partial_{repeated}.json"), iri_strategy="id", input_policy=input_policy)
        observations.append(result)
        assert any(event.severity == "ERROR" for event in result.diagnostics)
        assert not any(event.kind == "singleton_completeness" for event in result.diagnostics)
        if input_policy != "best-effort":
            assert result.outcome == "aborted" and result.ontology is None
        else:
            assert result.outcome == "completed-with-errors"
            for specific in [BASE.cB, BASE.cC][:survivors]:
                assert (specific, RDFS.subClassOf, BASE.cA) in result.ontology
            assert _pairs(result.ontology) == _pair_set([BASE.cB, BASE.cC][:survivors])
            assert not list(result.ontology.objects(BASE.cA, RDFS.subClassOf))
            for predicate in (OWL.unionOf, OWL.equivalentClass, OWL.disjointUnionOf):
                assert not list(result.ontology.triples((None, predicate, None)))
            assert (BASE.cF, RDF.type, OWL.Class) in result.ontology
    assert diagnostic_signatures(observations[0].diagnostics) == diagnostic_signatures(observations[1].diagnostics)


@pytest.mark.parametrize("input_policy", POLICIES)
def test_repeated_membership_does_not_hide_duplicate_generalization_declarations(run, source_json, tmp_path, input_policy):
    """Rules: DK-GEN-12, DK-DIAG-05, DK-CONF-02; §3.4 duplicate declaration IDs.

    RD-02 at 2b427908a7e29d546486a616a22495ea0424f294.
    """
    document = source_json("classes/generalization_sets")
    document["model"]["contents"].append(copy.deepcopy(source_element(document, "gB")))
    source_element(document, "gsMain")["generalizations"] = [{"id": "gB", "type": "Generalization"}] * 2
    assert fixture_issues(document) == {"duplicate_id:gB"}
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert result.outcome == "aborted" and result.ontology is None
    assert any(event.kind == "duplicate_id" and event.severity == "ERROR"
               and "gB" in event.source_ids and "conversion_aborted" in event.facts for event in result.diagnostics)


@pytest.mark.parametrize("count", [1, 2, 3], ids=["one_value", "two_values", "three_values"])
@pytest.mark.parametrize("iri_strategy", ["name", "id"])
def test_complete_enumeration_membership_closure_and_difference(run, source_json, source_path, tmp_path, count, iri_strategy):
    """Rules: DK-CLS-10, DK-CLS-11, DK-IRI-08, DK-LBL-01, DK-GEN-03."""
    document = source_json("classes/enumerations")
    enum = source_element(document, "eStatus")
    enum["literals"] = enum["literals"][:count]
    result = run(path=write_input(tmp_path, document), iri_strategy=iri_strategy)
    assert result.outcome == "completed"
    target = BASE.eStatus if iri_strategy == "id" else BASE.Status
    values = [BASE[v["id"] if iri_strategy == "id" else "Status_" + v["name"]] for v in enum["literals"]]
    _assert_values(result.ontology, target, values, complete=True)
    for value, source in zip(values, enum["literals"]):
        assert (value, RDFS.label, Literal(source["name"])) in result.ontology
    attribute = BASE.pStatus if iri_strategy == "id" else one_subject(result.ontology, DCTERMS.identifier, Literal("pStatus"))
    assert (attribute, RDF.type, OWL.ObjectProperty) in result.ontology
    assert (attribute, RDFS.domain, BASE.cOwner if iri_strategy == "id" else BASE.Owner) in result.ontology
    assert (attribute, RDFS.range, target) in result.ontology
    assert (attribute, RDFS.label, Literal("status")) in result.ontology
    legacy = BASE.pLegacy if iri_strategy == "id" else one_subject(result.ontology, DCTERMS.identifier, Literal("pLegacy"))
    assert (legacy, RDF.type, OWL.DatatypeProperty) in result.ontology
    assert (legacy, RDFS.domain, target) in result.ontology
    assert (legacy, RDFS.label, Literal("Pending")) in result.ontology
    assert not list(result.ontology.objects(legacy, RDFS.range))
    assert (legacy, RDF.type, OWL.NamedIndividual) not in result.ontology
    if count == 3 and iri_strategy == "id":
        assert_contains(result.ontology, load_graph(source_path("classes/enumerations", "expected.ttl")))


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("condition", ["absent", "null", "empty"])
def test_unavailable_enum_values_warn_without_reinterpreting_owned_properties(run, source_json, tmp_path, input_policy, condition):
    """Rules: DK-CLS-10, DK-CLS-11, DK-DIAG-13, DK-DIAG-05. Audit remediation T3."""
    document = source_json("classes/enumerations")
    enum = source_element(document, "eStatus")
    if condition == "absent":
        del enum["literals"]
    else:
        enum["literals"] = None if condition == "null" else []
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert result.outcome == "completed"
    _assert_values(result.ontology, BASE.eStatus, set(), complete=False)
    assert (BASE.pLegacy, RDF.type, OWL.DatatypeProperty) in result.ontology
    assert (BASE.pLegacy, RDFS.domain, BASE.eStatus) in result.ontology
    assert (BASE.pLegacy, RDF.type, OWL.NamedIndividual) not in result.ontology
    assert (BASE.pStatus, RDFS.range, BASE.eStatus) in result.ontology
    notices = [d for d in result.diagnostics if d.kind == "enumeration_values_unavailable"]
    assert notices and all(d.severity == "WARNING" for d in notices)
    assert any({"no_values_available", "closure_omitted", "enumeration_subject:eStatus"} <= d.facts
               and any(s.path == "$.model.contents[0]" and s.identifier == "eStatus"
                       and s.element_type == "Class" for s in d.raw.sources) for d in notices)
    assert not any(d.severity == "ERROR" for d in result.diagnostics)
    # Clarification that owned Properties are not values is SHOULD, not MUST.


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("malformed", ["string", "object"], ids=["string_collection", "object_collection"])
def test_malformed_enumeration_collection_obeys_error_policy(run, source_json, tmp_path, input_policy, malformed):
    """Rules: DK-CLS-11, DK-DIAG-13, DK-DIAG-05. Audit remediation T3."""
    document = source_json("classes/enumerations")
    source_element(document, "eStatus")["literals"] = "Pending" if malformed == "string" else {"value": "Pending"}
    assert fixture_issues(document) == {"malformed_literals"}
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    notices = [d for d in result.diagnostics if d.kind == "malformed_enumeration_values"]
    assert notices and all(d.severity == "ERROR" for d in notices)
    attributed = [d for d in notices if "enumeration_subject:eStatus" in d.facts
                  and any(s.path == "$.model.contents[0]" and s.identifier == "eStatus"
                          and s.element_type == "Class" for s in d.raw.sources)]
    expected_effect = "conversion_continued" if input_policy == "best-effort" else "conversion_aborted"
    assert attributed and all({"malformed_enumeration_values", expected_effect} <= d.facts for d in attributed)
    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
    else:
        assert result.outcome == "completed-with-errors"
        _assert_values(result.ontology, BASE.eStatus, set(), complete=False)
        assert (BASE.pLegacy, RDF.type, OWL.DatatypeProperty) in result.ontology
        assert (BASE.pStatus, RDFS.range, BASE.eStatus) in result.ontology


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("survivors", [2, 1, 0], ids=["two_survivors", "one_survivor", "no_survivors"])
def test_incomplete_enumeration_never_closes_over_survivors(run, source_json, tmp_path, input_policy, survivors):
    """Rules: DK-CLS-10, DK-CLS-11, DK-DIAG-13, DK-DIAG-05."""
    document = source_json("classes/enumerations")
    for value in source_element(document, "eStatus")["literals"][survivors:]:
        value["id"] = None
    assert fixture_issues(document) == {"invalid_id"}
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert any(d.severity == "ERROR" for d in result.diagnostics)
    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
    else:
        assert result.outcome == "completed-with-errors"
        values = [BASE.vPending, BASE.vApproved, BASE.vClosed][:survivors]
        _assert_values(result.ontology, BASE.eStatus, values, complete=False)
        assert (BASE.pLegacy, RDF.type, OWL.DatatypeProperty) in result.ontology
        assert (BASE.pStatus, RDFS.range, BASE.eStatus) in result.ontology


@pytest.mark.parametrize("input_policy", POLICIES)
def test_malformed_enumeration_value_type_retains_recovery_and_source_location(run, source_json, tmp_path, input_policy):
    """Rules: DK-CLS-10, DK-CLS-11, DK-DIAG-04, DK-DIAG-05, DK-DIAG-13. Audit remediation C9."""
    document = source_json("classes/enumerations")
    source_element(document, "vClosed")["type"] = 7
    assert fixture_issues(document) == {"wrong_container_type", "unknown_element"}
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert result.configuration_error is None
    errors = [d for d in result.diagnostics if d.severity == "ERROR"]
    assert errors
    assert all(d.code != "INTERNAL_TRANSFORMATION_FAILURE" for d in result.diagnostics)
    stable_codes = {
        "PLACEHOLDER_BASE", "UNPROCESSABLE_DOCUMENT", "DUPLICATE_SOURCE_ID", "UNKNOWN_INFORMATION",
        "REQUIRED_PROVENANCE", "INTERNAL_TRANSFORMATION_FAILURE", "ONTOLOGY_DELIVERY", "SIDECAR_DELIVERY",
    }
    matching = [
        d for d in errors
        if d.kind == "invalid_enumeration_value"
        and isinstance(d.code, str) and bool(d.code) and d.code not in stable_codes
        and any(s.path == "$.model.contents[0].literals[2]" and s.identifier == "vClosed" for s in d.raw.sources)
    ]
    assert matching, result.diagnostics
    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
    else:
        assert result.outcome == "completed-with-errors" and result.ontology is not None
        _assert_values(result.ontology, BASE.eStatus, [BASE.vPending, BASE.vApproved], complete=False)
        assert (BASE.vPending, RDFS.label, Literal("Pending")) in result.ontology
        assert (BASE.vApproved, RDFS.label, Literal("Approved")) in result.ontology
        assert not any(BASE.vClosed in triple for triple in result.ontology)
        assert not list(result.ontology.subjects(DCTERMS.identifier, Literal("vClosed")))
        assert (BASE.cOwner, RDF.type, OWL.Class) in result.ontology
        assert (BASE.pLegacy, RDF.type, OWL.DatatypeProperty) in result.ontology
        assert (BASE.pLegacy, RDFS.domain, BASE.eStatus) in result.ontology
        assert (BASE.pLegacy, RDFS.label, Literal("Pending")) in result.ontology
        assert not list(result.ontology.objects(BASE.pLegacy, RDFS.range))
        assert (BASE.pStatus, RDF.type, OWL.ObjectProperty) in result.ontology
        assert (BASE.pStatus, RDFS.domain, BASE.cOwner) in result.ontology
        assert (BASE.pStatus, RDFS.range, BASE.eStatus) in result.ontology
        assert (BASE.pStatus, RDFS.label, Literal("status")) in result.ontology
    malformed_sources = [s for d in matching for s in d.raw.sources if s.path == "$.model.contents[0].literals[2]"]
    assert malformed_sources and all(s.identifier == "vClosed" and s.element_type is None for s in malformed_sources)
    assert all(s.element_type is None or isinstance(s.element_type, str)
               for d in result.diagnostics for s in d.raw.sources)


@pytest.mark.parametrize("names", [("Same", "Same"), ("a-b", "a b")], ids=["identical_names", "normalization_collision"])
def test_distinct_enum_values_survive_name_collisions(run, source_json, tmp_path, names):
    """Rules: DK-IRI-08, DK-IRI-07, DK-CLS-10, DK-LBL-01."""
    document = source_json("classes/enumerations")
    enum = source_element(document, "eStatus")
    enum["literals"] = enum["literals"][:2]
    for value, name in zip(enum["literals"], names):
        value["name"] = name
    result = run(path=write_input(tmp_path, document))
    assert result.outcome == "completed"
    stem = "Status_Same" if names[0] == "Same" else "Status_a_b"
    values = {BASE[stem + "_1"], BASE[stem + "_2"]}
    _assert_values(result.ontology, BASE.Status, values, complete=True)
    targets = []
    for source in enum["literals"]:
        target = one_subject(result.ontology, DCTERMS.identifier, Literal(source["id"]))
        assert target in values
        assert (target, RDFS.label, Literal(source["name"])) in result.ontology
        targets.append(target)
    assert len(set(targets)) == 2


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("case", ["named_values", "id_fallback"])
def test_c3_secondary_enum_collisions_preserve_value_identity_and_closure(run, source_json, tmp_path, input_policy, case):
    """Rules: DK-IRI-04, DK-IRI-07, DK-IRI-08, DK-IRI-09, DK-CLS-10, DK-CLS-11, DK-CONF-01, DK-CONF-02. C3 Alternative A."""
    document = source_json("classes/enumerations")
    enum = source_element(document, "eStatus")
    owner = source_element(document, "cOwner")
    if case == "named_values":
        for literal, name in zip(enum["literals"], ("Same", "Same", "Same 1")):
            literal["name"] = name
        stem = "Status_Same"
        collision_ids = ("vPending", "vApproved", "vClosed", "cClaim11")
        first_pair = ("vPending", "vApproved")
        intermediate = "vClosed"
    else:
        source_element(document, "vPending")["name"] = None
        owner["name"] = "vPending"
        stem = "vPending"
        claim = copy.deepcopy(owner)
        claim.update(id="cClaim1", name=stem + " 1", properties=None)
        document["model"]["contents"].append(claim)
        collision_ids = ("cOwner", "vPending", "cClaim1", "cClaim11")
        first_pair = ("cOwner", "vPending")
        intermediate = "cClaim1"
    claim = copy.deepcopy(owner)
    claim.update(id="cClaim11", name=stem.replace("_", " ") + " 1 1", properties=None)
    document["model"]["contents"].append(claim)
    assert not fixture_issues(document)
    source = write_input(tmp_path, document)
    mappings = []
    for _ in range(2):
        result = run(path=source, iri_strategy="name", input_policy=input_policy)
        assert result.outcome == "completed" and not any(event.severity == "ERROR" for event in result.diagnostics)
        graph = result.ontology
        ids = set(collision_ids) | {"eStatus", "cOwner", "pStatus", "pLegacy", "vPending", "vApproved", "vClosed"}
        mapped = {identifier: one_subject(graph, DCTERMS.identifier, Literal(identifier)) for identifier in ids}
        assert len(set(mapped.values())) == len(ids)
        deep = {BASE[stem + "_1_1_1"], BASE[stem + "_1_1_2"]}
        assert {mapped[i] for i in collision_ids} == deep | {BASE[stem + "_1_2"], BASE[stem + "_2"]}
        assert BASE[stem + "_2"] in {mapped[i] for i in first_pair}
        assert mapped[intermediate] != BASE[stem + "_2"] and mapped["cClaim11"] in deep
        vacated = {BASE[stem], BASE[stem + "_1"], BASE[stem + "_1_1"]}
        assert not any(term in vacated for triple in graph for term in triple)
        assert mapped["eStatus"] == BASE.Status
        values = {mapped[i] for i in ("vPending", "vApproved", "vClosed")}
        _assert_values(graph, BASE.Status, values, complete=True)
        assert not (values & set(graph.subjects(RDF.type, OWL.Class)))
        assert (mapped["cOwner"], RDF.type, OWL.Class) in graph
        assert (mapped["cClaim11"], RDF.type, OWL.Class) in graph
        assert (mapped["pStatus"], RDFS.domain, mapped["cOwner"]) in graph
        assert (mapped["pStatus"], RDFS.range, BASE.Status) in graph
        assert (mapped["pLegacy"], RDF.type, OWL.DatatypeProperty) in graph
        assert (mapped["pLegacy"], RDFS.domain, BASE.Status) in graph
        for identifier, resource in mapped.items():
            assert set(graph.objects(resource, DCTERMS.identifier)) == {Literal(identifier)}
        for literal in enum["literals"]:
            resource = mapped[literal["id"]]
            labels = set(graph.objects(resource, RDFS.label))
            assert labels == ({Literal(literal["name"])} if literal["name"] is not None else set())
        if case == "named_values":
            assert mapped["cOwner"] == BASE.Owner
        else:
            assert mapped["vApproved"] == BASE.Status_Approved and mapped["vClosed"] == BASE.Status_Closed
            assert (mapped["cClaim1"], RDF.type, OWL.Class) in graph
            assert any(event.severity == "WARNING" and "vPending" in event.identified_sources
                       and event.kind in {"missing_name", "generic_id_fallback"}
                       and str(mapped["vPending"]) in event.generated_iris for event in result.diagnostics)
        mappings.append(mapped)
    assert mappings[0] == mappings[1]


def test_value_prefix_uses_already_resolved_enum_class_name(run, source_json, tmp_path):
    """Rules: DK-IRI-08, DK-IRI-07, DK-CLS-10."""
    document = source_json("classes/enumerations")
    source_element(document, "cOwner")["name"] = "Status"
    result = run(path=write_input(tmp_path, document))
    assert result.outcome == "completed"
    # Unique property candidates may be qualified. Its own ID locates the
    # attribute; its domain and range independently identify the two classes.
    attribute = one_subject(result.ontology, DCTERMS.identifier, Literal("pStatus"))
    enum = one_object(result.ontology, attribute, RDFS.range)
    owner = one_object(result.ontology, attribute, RDFS.domain)
    assert {enum, owner} == {BASE.Status_1, BASE.Status_2}
    stem = str(enum).removeprefix(str(BASE))
    values = {BASE[stem + "_" + name] for name in ("Pending", "Approved", "Closed")}
    _assert_values(result.ontology, enum, values, complete=True)


def test_c3_enum_value_prefix_uses_final_secondary_classifier_name(run, source_json, tmp_path):
    """Rules: DK-IRI-07, DK-IRI-08, DK-IRI-09, DK-CLS-10, DK-CLS-11. C3 Alternative A, F1."""
    document = source_json("classes/enumerations")
    source_element(document, "eStatus")["name"] = "Status 1"
    owner = source_element(document, "cOwner")
    owner["name"] = "Status"
    peer = copy.deepcopy(owner)
    peer.update(id="cPeer", properties=None)
    document["model"]["contents"].append(peer)
    assert not fixture_issues(document)
    result = run(path=write_input(tmp_path, document), iri_strategy="name", input_policy="strict")
    assert result.outcome == "completed" and not any(event.severity == "ERROR" for event in result.diagnostics)
    graph = result.ontology
    ids = ("eStatus", "cOwner", "cPeer", "vPending", "vApproved", "vClosed", "pStatus", "pLegacy")
    resources = {identifier: one_subject(graph, DCTERMS.identifier, Literal(identifier)) for identifier in ids}
    assert len(set(resources.values())) == len(ids)
    enum = resources["eStatus"]
    # The initially unique Status_1 necessarily participates in round two,
    # whichever Status classifier received _1 during round one.
    assert enum in {BASE.Status_1_1, BASE.Status_1_2}
    assert {resources[i] for i in ("eStatus", "cOwner", "cPeer")} == {BASE.Status_1_1, BASE.Status_1_2, BASE.Status_2}
    assert set(graph.subjects(RDF.type, OWL.Class)) == {resources[i] for i in ("eStatus", "cOwner", "cPeer")}
    stem = str(enum).removeprefix(str(BASE))
    values = set()
    for literal in source_element(document, "eStatus")["literals"]:
        value = resources[literal["id"]]
        assert value == BASE[stem + "_" + literal["name"]]
        assert (value, RDFS.label, Literal(literal["name"])) in graph
        assert not any(graph.triples((BASE["Status_1_" + literal["name"]], None, None)))
        values.add(value)
    _assert_values(graph, enum, values, complete=True)
    assert (resources["pStatus"], RDFS.domain, resources["cOwner"]) in graph
    assert (resources["pStatus"], RDFS.range, enum) in graph
    assert (resources["pLegacy"], RDFS.domain, enum) in graph


@pytest.mark.parametrize("fallback", [False, True], ids=["named_literal", "generic_literal_fallback"])
def test_literal_collisions_with_other_source_resources_preserve_both(run, source_json, tmp_path, fallback):
    """Rules: DK-IRI-08, DK-IRI-04, DK-IRI-07, DK-CLS-10, DK-CLS-11."""
    document = source_json("classes/enumerations")
    stem = "vPending" if fallback else "Status_Pending"
    source_element(document, "cOwner")["name"] = stem
    if fallback:
        source_element(document, "vPending")["name"] = None
    result = run(path=write_input(tmp_path, document))
    assert result.outcome == "completed"
    attribute = one_subject(result.ontology, DCTERMS.identifier, Literal("pStatus"))
    owner = one_object(result.ontology, attribute, RDFS.domain)
    values = set(result.ontology.subjects(RDF.type, BASE.Status))
    pending_candidates = values - {BASE.Status_Approved, BASE.Status_Closed}
    assert len(pending_candidates) == 1
    pending = next(iter(pending_candidates))
    assert {pending, owner} == {BASE[stem + "_1"], BASE[stem + "_2"]}
    assert (owner, RDF.type, OWL.Class) in result.ontology
    assert (pending, RDF.type, OWL.Class) not in result.ontology
    _assert_values(result.ontology, BASE.Status, values, complete=True)
    assert len(values) == 3
    if fallback:
        assert any(d.severity == "WARNING" and "vPending" in d.identified_sources and str(pending) in d.generated_iris for d in result.diagnostics)


def test_literal_id_strategy_uses_own_escaped_id_without_enum_prefix(run, source_json, tmp_path):
    """Rules: DK-IRI-08, DK-IRI-05, DK-IRI-09, DK-CLS-10."""
    document = source_json("classes/enumerations")
    source_element(document, "vPending")["id"] = "9literal_é"
    result = run(path=write_input(tmp_path, document), iri_strategy="id")
    assert result.outcome == "completed"
    target = BASE.id_9literal_x5F_xC3_xA9
    _assert_values(result.ontology, BASE.eStatus, {target, BASE.vApproved, BASE.vClosed}, complete=True)
    assert (target, RDFS.label, Literal("Pending")) in result.ontology
    assert not list(result.ontology.subjects(DCTERMS.identifier, Literal("9literal_é")))


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("iri_strategy", ["name", "id"])
@pytest.mark.parametrize("identifier", [pytest.param(" \t", id="whitespace"), pytest.param("\ud800", id="non_utf8")])
def test_enumeration_opaque_identifier_processability(run, source_json, tmp_path, input_policy, iri_strategy, identifier):
    """Rules: DK-IRI-04, DK-IRI-05, DK-IRI-08, DK-IRI-09, DK-CLS-10, DK-CLS-11, DK-DIAG-05, DK-DIAG-13; §3.4. RD-02 Alternative A."""
    document = source_json("classes/enumerations")
    source_element(document, "vPending").update(id=identifier, name=None)
    valid = identifier == " \t"
    assert fixture_issues(document) == (frozenset() if valid else {"invalid_id"})
    result = run(path=write_input(tmp_path, document, ensure_ascii=True), iri_strategy=iri_strategy, input_policy=input_policy)
    if not valid and input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
        assert any(d.severity == "ERROR" for d in result.diagnostics)
        return
    enum = BASE.eStatus if iri_strategy == "id" else BASE.Status
    others = {BASE.vApproved, BASE.vClosed} if iri_strategy == "id" else {BASE.Status_Approved, BASE.Status_Closed}
    values = others | ({BASE._x20_x09} if valid else set())
    _assert_values(result.ontology, enum, values, complete=valid)
    assert result.outcome == ("completed" if valid else "completed-with-errors")
    if valid:
        assert not any(d.severity == "ERROR" for d in result.diagnostics)
        assert not list(result.ontology.objects(BASE._x20_x09, RDFS.label))
        expected_ids = {Literal(identifier)} if iri_strategy == "name" else set()
        assert set(result.ontology.objects(BASE._x20_x09, DCTERMS.identifier)) == expected_ids
    else:
        assert any(d.severity == "ERROR" for d in result.diagnostics)


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("iri_strategy", ["name", "id"])
@pytest.mark.parametrize("condition", ["absent", "null", "empty", "whitespace", "punctuation", "non_ascii", "localized_unusable"])
def test_literal_generic_fallback_is_nonfatal_and_counts_as_complete(run, source_json, tmp_path, input_policy, iri_strategy, condition):
    """Rules: DK-IRI-08, DK-IRI-04, DK-IRI-10, DK-CLS-10, DK-CLS-11, DK-DIAG-13, DK-LBL-01."""
    document = source_json("classes/enumerations")
    literal = source_element(document, "vPending")
    if condition == "absent":
        del literal["name"]
    else:
        literal["name"] = {"null": None, "empty": "", "whitespace": "  \t", "punctuation": "___", "non_ascii": "東京",
                           "localized_unusable": {"en": "___", "pt-BR": "東京"}}[condition]
    assert not fixture_issues(document)
    result = run(path=write_input(tmp_path, document), iri_strategy=iri_strategy, input_policy=input_policy)
    assert result.outcome == "completed"
    enum = BASE.eStatus if iri_strategy == "id" else BASE.Status
    others = {BASE.vApproved, BASE.vClosed} if iri_strategy == "id" else {BASE.Status_Approved, BASE.Status_Closed}
    _assert_values(result.ontology, enum, others | {BASE.vPending}, complete=True)
    assert not any("unnamedLiteral_" in str(term) for triple in result.ontology for term in triple)
    source_name = literal.get("name")
    labels = set(result.ontology.objects(BASE.vPending, RDFS.label))
    if isinstance(source_name, dict):
        assert labels == {Literal(text, lang=language) for language, text in source_name.items()}
    elif source_name is not None and source_name.strip():
        assert Literal(source_name) in labels
    elif source_name is not None:
        assert labels <= {Literal(source_name)}
    else:
        assert not labels
    events = [d for d in result.diagnostics if d.kind in {"missing_name", "generic_id_fallback"} and "vPending" in d.identified_sources]
    if iri_strategy == "name":
        assert events and all(d.severity == "WARNING" for d in events)
        assert any(str(BASE.vPending) in d.generated_iris for d in events)
    elif condition in {"absent", "null", "empty", "whitespace"}:
        assert events and all(d.severity == "INFO" for d in events)
        assert any("missing_name" in d.facts for d in events)
    else:
        assert not events
    assert not any(d.severity == "ERROR" or d.kind in {"ordinary_id_use", "enumeration_values_unavailable"} for d in result.diagnostics)


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("field,kind,condition", [
    pytest.param(field, kind, condition, id=label + "_" + condition)
    for field, kind, label in [("isAbstract", "abstractness", "abstract_flag"),
                               ("isDerived", "derived_status", "derived_flag"),
                               ("isExtensional", "extensionality", "extensional_flag")]
    for condition in (["true", "false", "absent"] if field == "isAbstract" else ["true", "false", "absent", "null"])
])
def test_class_flags_preserve_only_explicit_values_without_logical_approximation(run, source_json, tmp_path, input_policy, field, kind, condition):
    """Rules: DK-CLS-01, DK-GEN-05, DK-DIAG-15, DK-DIAG-16, DK-DIAG-17.

    Null isAbstract is not used: that input treatment is not established.
    Other explicit false exporter defaults remain real declarations.
    """
    document = source_json("classes/flags")
    focus = source_element(document, "cFocus")
    for flag in ("isAbstract", "isDerived", "isExtensional"):
        focus.pop(flag, None)
    baseline_doc = copy.deepcopy(document)
    if condition == "absent":
        focus.pop(field, None)
    else:
        focus[field] = {"true": True, "false": False, "null": None}[condition]
    baseline = run(path=write_input(tmp_path, baseline_doc, "baseline.json"), iri_strategy="id", input_policy=input_policy)
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert baseline.outcome == result.outcome == "completed"
    all_comments = generated_comment_meanings(result.ontology)
    supplied = field in focus and isinstance(focus[field], bool)
    if supplied:
        removed = _assert_comment(result, BASE.cFocus, field, focus[field])
        assert len(all_comments) == len(removed)
        assert_graph_equal(_without_comments(result.ontology, removed), baseline.ontology)
    else:
        assert not all_comments
        assert_graph_equal(result.ontology, baseline.ontology)
    expected = Graph()
    expected.add((BASE.cFocus, RDF.type, OWL.Class))
    assert_graph_equal(_logic(result.ontology), expected)
    events = [d for d in result.diagnostics if d.kind == kind]
    required = supplied and (field == "isAbstract" or focus[field] is True)
    if required:
        assert events and all(d.severity == "INFO" for d in events)
        facts = {"preserved_as_annotation", {"isAbstract": "not_logically_enforced", "isDerived": "no_derivation_rule_supplied", "isExtensional": "essential_parthood_not_enforced"}[field]}
        assert any(facts <= d.facts for d in events)
        if field != "isAbstract":
            assert any("cFocus" in d.identified_sources for d in events)
    else:
        assert not events
    assert not any(d.severity in {"WARNING", "ERROR"} for d in result.diagnostics)


@pytest.mark.parametrize("flag", [True, False, "absent"], ids=["explicit_true", "explicit_false", "no_flag"])
def test_abstract_stereotype_is_independent_of_abstract_flag(run, source_json, tmp_path, flag):
    """Rules: DK-CLS-01, DK-CLS-04, DK-DIAG-15."""
    document = source_json("classes/flags")
    focus = source_element(document, "cFocus")
    focus["stereotype"] = "abstract"
    del focus["isAbstract"]
    other = copy.deepcopy(focus)
    other.update(id="cEvent", name="Event", stereotype="event")
    other.pop("isAbstract", None)
    document["model"]["contents"].append(other)
    baseline_doc = copy.deepcopy(document)
    if flag != "absent":
        focus["isAbstract"] = flag
    baseline = run(path=write_input(tmp_path, baseline_doc, "baseline.json"), iri_strategy="id")
    result = run(path=write_input(tmp_path, document), iri_strategy="id")
    assert baseline.outcome == result.outcome == "completed"
    all_comments = generated_comment_meanings(result.ontology)
    _assert_comment(result, BASE.cFocus, "stereotype", "abstract")
    assert not [c for c in all_comments if c.subject == BASE.cEvent and c.field == "isAbstract"]
    if flag == "absent":
        assert not [c for c in all_comments if c.subject == BASE.cFocus and c.field == "isAbstract"]
        assert_graph_equal(result.ontology, baseline.ontology)
    else:
        removed = _assert_comment(result, BASE.cFocus, "isAbstract", flag)
        assert_graph_equal(_without_comments(result.ontology, removed), baseline.ontology)
    assert _pairs(result.ontology) == {frozenset((BASE.cFocus, BASE.cEvent))}
    actual = _logic(result.ontology)
    actual.remove((None, OWL.disjointWith, None))
    expected = Graph()
    expected.add((BASE.cFocus, RDF.type, OWL.Class))
    expected.add((BASE.cEvent, RDF.type, OWL.Class))
    assert_graph_equal(actual, expected)
    events = [d for d in result.diagnostics if d.kind == "abstractness"]
    assert events and all(d.severity == "INFO" for d in events)
    assert any({"preserved_as_annotation", "not_logically_enforced"} <= d.facts for d in events)
    assert not any("stereotype_disjointness_omitted" in d.facts for d in events)
    assert not any(d.severity in {"WARNING", "ERROR"} for d in result.diagnostics)


@pytest.mark.parametrize("kind", ["custom_datatype", "enumeration", "primitive", "void"])
@pytest.mark.parametrize("derived", [True, False], ids=["derived", "not_derived"])
def test_class_derived_status_uses_only_eligible_local_target(run, source_json, tmp_path, kind, derived):
    """Rules: DK-GEN-05, DK-CLS-01, DK-CLS-10, DK-DIAG-16."""
    document = source_json("classes/enumerations")
    focus = source_element(document, "eStatus")
    document["model"]["contents"] = [focus]
    focus["properties"] = None
    focus.update(isDerived=derived, stereotype="enumeration" if kind == "enumeration" else "datatype",
                 name={"custom_datatype": "Address", "enumeration": "Status", "primitive": "int", "void": "void"}[kind])
    if kind != "enumeration":
        focus["literals"] = None
    baseline_doc = copy.deepcopy(document)
    source_element(baseline_doc, "eStatus").pop("isDerived", None)
    baseline = run(path=write_input(tmp_path, baseline_doc, "baseline.json"), iri_strategy="id")
    result = run(path=write_input(tmp_path, document), iri_strategy="id")
    assert baseline.outcome == result.outcome == "completed"
    all_comments = generated_comment_meanings(result.ontology)
    events = [d for d in result.diagnostics if d.kind == "derived_status"]
    if kind in {"custom_datatype", "enumeration"}:
        assert (BASE.eStatus, RDF.type, OWL.Class) in result.ontology
        removed = _assert_comment(result, BASE.eStatus, "isDerived", derived)
        assert_graph_equal(_without_comments(result.ontology, removed), baseline.ontology)
        if derived:
            assert events and any(d.severity == "INFO" and "eStatus" in d.identified_sources and {"preserved_as_annotation", "no_derivation_rule_supplied"} <= d.facts for d in events)
        else:
            assert not events
        if kind == "enumeration":
            _assert_values(result.ontology, BASE.eStatus, {BASE.vPending, BASE.vApproved, BASE.vClosed}, complete=True)
            assert not [c for c in all_comments if c.field == "isDerived" and c.subject in {BASE.vPending, BASE.vApproved, BASE.vClosed}]
            for lit in (BASE.vPending, BASE.vApproved, BASE.vClosed):
                assert not list(result.ontology.objects(lit, RDFS.comment))
    else:
        assert not events
        assert_graph_equal(result.ontology, baseline.ontology)
        assert not any(BASE.eStatus in triple for triple in result.ontology)
        assert not [c for c in all_comments if c.field == "isDerived"]
        assert not list(result.ontology.objects(XSD.int, RDFS.comment))
        assert not set(result.ontology.subjects(RDF.type, OWL.Class))
    for predicate in (OWL.propertyChainAxiom, OWL.equivalentProperty):
        assert not list(result.ontology.triples((None, predicate, None)))


@pytest.mark.parametrize("value", ["0", "1", "12", "*", None, "absent"], ids=["zero", "one", "multi_digit", "orderless", "null", "absent"])
def test_order_is_only_the_fixed_english_comment(run, source_json, tmp_path, value):
    """Rules: DK-CLS-05, DK-LBL-02, DK-HO-04."""
    document = source_json("classes/flags")
    focus = source_element(document, "cFocus")
    if value == "absent":
        del focus["order"]
    else:
        focus["order"] = value
    result = run(path=write_input(tmp_path, document), iri_strategy="id", language="pt-BR")
    assert result.outcome == "completed"
    comments = {c for c in result.ontology.objects(BASE.cFocus, RDFS.comment) if str(c).startswith("OntoUML classifier order:")}
    if value is None or value == "absent":
        assert not comments
    else:
        text = "OntoUML classifier order: orderless (*)." if value == "*" else "OntoUML classifier order: " + value + "."
        assert comments == {Literal(text, lang="en")}
    assert not {p for p in result.ontology.predicates(BASE.cFocus) if p not in {RDF.type, RDFS.comment, RDFS.label, DCTERMS.identifier}}
    expected = Graph()
    expected.add((BASE.cFocus, RDF.type, OWL.Class))
    assert_graph_equal(_logic(result.ontology), expected)
    assert not any(d.kind == "semantic_validation" for d in result.diagnostics)


@pytest.mark.parametrize("input_policy", POLICIES)
def test_restricted_to_is_recognized_but_wholly_omitted(run, invoke, source_json, tmp_path, input_policy):
    """Rules: DK-CLS-01, DK-CLS-03, DK-CLS-04, DK-CLS-05, DK-DIAG-05, DK-GEN-02, DK-GEN-05."""
    document = source_json("classes/disjointness")
    baseline = run("classes/disjointness", iri_strategy="id", input_policy=input_policy)
    for item in document["model"]["contents"]:
        item["restrictedTo"] = ["event"]
        item["order"] = "12"
    with_order = copy.deepcopy(document)
    for item in with_order["model"]["contents"]:
        item["restrictedTo"] = None
    ordered = run(path=write_input(tmp_path, with_order, "ordered.json"), iri_strategy="id", input_policy=input_policy)
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert baseline.outcome == ordered.outcome == result.outcome == "completed"
    roots = {BASE[c["id"]] for c in document["model"]["contents"]} | {BASE.vGroup}
    logical_types = {OWL.Class, OWL.NamedIndividual} | roots
    # Compare the fixed named-class mapping, not freely oriented disjointness,
    # enum-expression presentation, optional metadata or flag-comment wording.
    assert_selected_equal(result.ontology, ordered.ontology,
                          {RDF.type, RDFS.subClassOf, RDFS.domain, RDFS.range,
                           OWL.disjointUnionOf, OWL.equivalentProperty},
                          {OWL.disjointWith}, subjects=roots, type_objects=logical_types)
    assert_graph_equal(result.ontology, ordered.ontology)
    observed_comments = []
    for observation in (ordered, result):
        _assert_values(observation.ontology, BASE.cEnumeration, {BASE.vGroup}, complete=True)
        comments = generated_comment_meanings(observation.ontology)
        observed_comments.append(comments)
        assert all((c.subject, RDFS.comment, c.literal) in observation.ontology for c in comments)
        assert not any(c.field == "restrictedTo" for c in comments)
        assert not list(observation.ontology.subjects(RDF.type, OWL.Restriction))
        assert not list(observation.ontology.triples((None, RDFS.subClassOf, None)))
        for ptype in (OWL.AnnotationProperty, OWL.ObjectProperty, OWL.DatatypeProperty):
            assert not list(observation.ontology.subjects(RDF.type, ptype))
        assert not any(BASE.dInt in triple or BASE.dVoid in triple for triple in observation.ontology)
        assert not any("restrictedto" in str(term).casefold()
                       for triple in observation.ontology for term in triple)
        for item in document["model"]["contents"]:
            if item["id"] not in {"dInt", "dVoid"}:
                assert (BASE[item["id"]], RDFS.comment, Literal("OntoUML classifier order: 12.", lang="en")) in observation.ontology
                _assert_comment(observation, BASE[item["id"]], "isAbstract", False)
                _assert_comment(observation, BASE[item["id"]], "isDerived", False)
        _assert_comment(observation, BASE.cAbstract, "stereotype", "abstract")
    assert {(c.subject, c.field, c.value) for c in observed_comments[1]} == {
        (c.subject, c.field, c.value) for c in observed_comments[0]
    }
    assert diagnostic_signatures(result.diagnostics) == diagnostic_signatures(ordered.diagnostics)
    assert diagnostic_record_counts(invoke.report_content(result).events) == diagnostic_record_counts(
        invoke.report_content(ordered).events
    )
    assert _pairs(result.ontology) == _pairs(baseline.ontology)
    assert not any(d.kind in {"restricted_to", "unknown_information", "semantic_validation"}
                   or d.severity in {"WARNING", "ERROR"} for d in result.diagnostics)


def _configure_non_enum_target(document, class_kind):
    target = copy.deepcopy(source_element(document, "cOwner"))
    target.update(id="cTarget", name="TargetClass", properties=None, isAbstract=False, isDerived=False)
    stereotype_policy = "allow-custom"
    if class_kind == "kind":
        target["stereotype"] = "kind"
    elif class_kind == "custom_datatype":
        target.update(name="CustomDatatype", stereotype="datatype")
    elif class_kind == "primitive_datatype":
        target.update(name="int", stereotype="datatype")
    elif class_kind == "abstract":
        target["stereotype"] = "abstract"
    elif class_kind == "null_stereotype":
        target["stereotype"] = None
    else:
        target["stereotype"] = "customNonEnum"
        stereotype_policy = "allow-custom"
    document["model"]["contents"].append(target)
    return target, stereotype_policy


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("class_kind", [
    "kind", "custom_datatype", "primitive_datatype", "abstract", "null_stereotype", "custom_stereotype",
])
@pytest.mark.parametrize("form", ["absent", "null", "empty"])
def test_empty_non_enumeration_class_literals_are_accepted_without_warning(
        run, invoke, source_json, tmp_path, input_policy, class_kind, form):
    """Rules: DK-CLS-01, DK-CLS-11, DK-DIAG-05, DK-DIAG-13; §3.2. RD-02 Alternative 4A."""
    control_doc = source_json("classes/enumerations")
    control_doc["model"]["contents"] = [source_element(control_doc, "cOwner")]
    source_element(control_doc, "cOwner")["properties"] = None
    control_target, stereotype_policy = _configure_non_enum_target(control_doc, class_kind)
    control_target["literals"] = None

    document = copy.deepcopy(control_doc)
    target = source_element(document, "cTarget")
    if form == "absent":
        target.pop("literals", None)
    else:
        target["literals"] = None if form == "null" else []

    baseline = run(path=write_input(tmp_path, control_doc, "control.json"),
                   iri_strategy="id", input_policy=input_policy, stereotype_policy=stereotype_policy)
    result = run(path=write_input(tmp_path, document),
                 iri_strategy="id", input_policy=input_policy, stereotype_policy=stereotype_policy)
    assert baseline.outcome == result.outcome == "completed"
    assert_graph_equal(baseline.ontology, result.ontology)
    assert diagnostic_record_counts(invoke.report_content(result).events) == diagnostic_record_counts(
        invoke.report_content(baseline).events)
    assert not any(d.severity == "ERROR" or d.kind == "enumeration_values_unavailable" for d in result.diagnostics)
    assert not list(result.ontology.subjects(RDF.type, OWL.NamedIndividual))
    assert not list(result.ontology.triples((None, OWL.oneOf, None)))
    assert not list(result.ontology.subjects(RDF.type, OWL.AllDifferent))


_NON_ENUM_LITERAL_CASES = [
    ("non_array_object", lambda lit: copy.deepcopy(lit), "non_enum_literals_non_array"),
    ("non_array_string", lambda _lit: "BAD_LITERALS_SENTINEL", "non_enum_literals_non_array"),
    ("non_array_zero", lambda _lit: 0, "non_enum_literals_non_array"),
    ("non_array_false", lambda _lit: False, "non_enum_literals_non_array"),
    ("non_object_null_entry", lambda _lit: [None], "non_enum_literals_invalid_entry"),
    ("non_object_string_entry", lambda _lit: ["BAD_LITERAL_ENTRY"], "non_enum_literals_invalid_entry"),
    ("non_literal_class_entry", lambda _lit: [{"id": "fakeLitClass", "name": "Fake", "description": None, "type": "Class", "propertyAssignments": None}], "non_enum_literals_invalid_entry"),
    ("unknown_type_entry", lambda _lit: [{"id": "fakeLitUnknown", "name": "Fake", "description": None, "type": "Diagram", "propertyAssignments": None}], "non_enum_literals_invalid_entry"),
    ("missing_type_entry", lambda _lit: [{"id": "fakeLitMissing", "name": "Fake", "description": None, "propertyAssignments": None}], "non_enum_literals_invalid_entry"),
    ("valid_literal_entry", lambda lit: [copy.deepcopy(lit)], "non_enum_literals_disallowed_literal"),
    ("mixed_valid_literal_and_invalid_entry", lambda lit: [None, copy.deepcopy(lit)], "non_enum_literals_invalid_entry"),
]


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("class_kind", [
    "kind", "custom_datatype", "primitive_datatype", "abstract", "null_stereotype", "custom_stereotype",
])
@pytest.mark.parametrize("case,builder,expected_fact", _NON_ENUM_LITERAL_CASES, ids=[item[0] for item in _NON_ENUM_LITERAL_CASES])
def test_non_enumeration_class_literals_rejects_non_array_and_entries(
        run, source_json, tmp_path, input_policy, class_kind, case, builder, expected_fact):
    """Rules: DK-CLS-01, DK-CLS-11, DK-DIAG-01, DK-DIAG-04, DK-DIAG-05, DK-DIAG-13; §3.2. RD-02 Alternative 4A."""
    document = source_json("classes/enumerations")
    valid_lit = copy.deepcopy(source_element(document, "vPending"))
    valid_lit.update(id="vDisallowed", name="DisallowedValue")
    # Keep only cOwner (as a clean independent survivor) plus cTarget.
    owner = source_element(document, "cOwner")
    owner["properties"][0].update(id="pSurviving", name="survivingAttr", propertyType=None)
    document["model"]["contents"] = [owner]
    target, stereotype_policy = _configure_non_enum_target(document, class_kind)
    target["literals"] = builder(valid_lit)

    result = run(path=write_input(tmp_path, document), iri_strategy="id",
                 input_policy=input_policy, stereotype_policy=stereotype_policy)
    assert all(d.code != "INTERNAL_TRANSFORMATION_FAILURE" for d in result.diagnostics), result.diagnostics
    assert not any(d.code in {"UNKNOWN_INFORMATION", "ENUMERATION_VALUES_UNAVAILABLE", "UNTRANSFORMABLE_ENUMERATION_VALUE"}
                   for d in result.diagnostics), result.diagnostics
    assert any(
        d.severity == "ERROR"
        and expected_fact in d.facts
        and (
            {"cTarget", "vDisallowed", "fakeLitClass", "fakeLitUnknown", "fakeLitMissing"} & set(d.identified_sources)
            or any(s.path.startswith("$.model.contents[1].literals") for s in d.raw.sources)
        )
        for d in result.diagnostics
    ), result.diagnostics

    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
        return

    assert result.outcome == "completed-with-errors"
    graph = result.ontology
    assert (BASE.cOwner, RDF.type, OWL.Class) in graph
    assert (BASE.pSurviving, RDF.type, OWL.DatatypeProperty) in graph
    if class_kind == "primitive_datatype":
        assert not any(BASE.cTarget in triple for triple in graph)
    else:
        assert (BASE.cTarget, RDF.type, OWL.Class) in graph
    assert not list(graph.subjects(RDF.type, OWL.NamedIndividual))
    assert not list(graph.triples((None, OWL.oneOf, None)))
    assert not list(graph.subjects(RDF.type, OWL.AllDifferent))
    for omitted in (BASE.vDisallowed, BASE.fakeLitClass, BASE.fakeLitUnknown, BASE.fakeLitMissing):
        assert not any(omitted in triple for triple in graph)
    for omitted_id in ("vDisallowed", "fakeLitClass", "fakeLitUnknown", "fakeLitMissing"):
        assert not list(graph.subjects(DCTERMS.identifier, Literal(omitted_id)))


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("condition", [
    "duplicate_valid_literal_id",
    "duplicate_valid_literal_after_null_entry",
    "rejected_owner_null_stereotype_with_valid_literal",
    "rejected_owner_custom_stereotype_with_valid_literal",
    "rejected_owner_stereotype_with_non_array_literals",
    "invalid_owner_id_with_valid_literal",
])
def test_non_enumeration_class_literals_respect_diagnostic_precedence(
        run, source_json, tmp_path, input_policy, condition):
    """Rules: DK-CLS-01, DK-CLS-11, DK-DIAG-05, DK-DIAG-06; §3.4 opaque source IDs and duplicate IDs. RD-02 Alternative 4A."""
    document = source_json("classes/enumerations")
    valid_lit = copy.deepcopy(source_element(document, "vPending"))
    valid_lit.update(id="vDisallowed", name="DisallowedValue")
    owner = source_element(document, "cOwner")
    owner["properties"] = None
    document["model"]["contents"] = [owner]
    target, _ = _configure_non_enum_target(document, "kind")
    options = {"iri_strategy": "id", "input_policy": input_policy}
    always_abort = True

    if condition == "duplicate_valid_literal_id":
        valid_lit["id"] = "cOwner"
        target["literals"] = [valid_lit]
        expected_kind = "duplicate_id"
    elif condition == "duplicate_valid_literal_after_null_entry":
        valid_lit["id"] = "cOwner"
        target["literals"] = [None, valid_lit]
        expected_kind = "duplicate_id"
    elif condition == "rejected_owner_null_stereotype_with_valid_literal":
        target["stereotype"] = None
        target["literals"] = [valid_lit]
        options["stereotype_policy"] = "require-known"
        expected_kind = "missing_stereotype"
    elif condition == "rejected_owner_custom_stereotype_with_valid_literal":
        target["stereotype"] = "customNonEnum"
        target["literals"] = [valid_lit]
        options["stereotype_policy"] = "allow-missing"
        expected_kind = "unrecognized_stereotype"
    elif condition == "rejected_owner_stereotype_with_non_array_literals":
        target["stereotype"] = None
        target["literals"] = "bad"
        options["stereotype_policy"] = "require-known"
        expected_kind = "missing_stereotype"
    else:
        target["id"] = ""
        target["literals"] = [valid_lit]
        expected_kind = "invalid_id"
        always_abort = False

    result = run(path=write_input(tmp_path, document), **options)
    assert all(d.code != "INTERNAL_TRANSFORMATION_FAILURE" for d in result.diagnostics), result.diagnostics
    assert any(d.severity == "ERROR" and d.kind == expected_kind for d in result.diagnostics), result.diagnostics
    if expected_kind == "duplicate_id":
        assert any(d.code == "DUPLICATE_SOURCE_ID" and {"competing_declarations", "conversion_aborted"} <= d.facts
                   for d in result.diagnostics if d.kind == "duplicate_id")

    if always_abort or input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
    else:
        assert result.outcome == "completed-with-errors"
        assert (BASE.cOwner, RDF.type, OWL.Class) in result.ontology
        assert not list(result.ontology.subjects(RDF.type, OWL.NamedIndividual))
        assert not any(BASE.vDisallowed in triple for triple in result.ontology)


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("scenario", [
    "ordinary_with_attrs_and_flags",
    "enumeration_with_literals_and_referencing_attr",
    "generalization_set_member",
    "nested_package_with_malformed_containers_and_textual_errors",
])
def test_class_malformed_stereotype_omits_element_and_descendants_while_retaining_unresolved_dependents(
        run, source_json, tmp_path, input_policy, scenario):
    """Rules: DK-CLS-01, DK-CLS-02, DK-CLS-06, DK-CLS-09, DK-CLS-10, DK-CLS-11, DK-ATT-01, DK-GEN-05, DK-GEN-06, DK-DIAG-05; §§3.2, 3.4. RD-02 Alt 1C + Sub-option 2A."""
    if scenario == "ordinary_with_attrs_and_flags":
        document = source_json("shared/core_model")
        bad_cls = copy.deepcopy(source_element(document, "cOrg"))
        bad_attr = copy.deepcopy(source_element(document, "aAge"))
        bad_attr.update(id="aBad", name="badAttr", description="OMITTED_ATTR_DESC", isDerived=True)
        bad_cls.update(
            id="cBad", name="Organization", description="OMITTED_CLS_DESC",
            stereotype=True, isAbstract=True, isDerived=True, isExtensional=True,
            properties=[bad_attr], literals="bad",
        )
        document["model"]["contents"].append(bad_cls)
        strategy, target_id = "name", "cBad"
    elif scenario == "enumeration_with_literals_and_referencing_attr":
        document = source_json("classes/enumerations")
        source_element(document, "eStatus")["stereotype"] = " \t "
        strategy, target_id = "id", "eStatus"
    elif scenario == "generalization_set_member":
        document = source_json("classes/generalization_sets")
        source_element(document, "gsMain").update(isComplete=True, isDisjoint=True)
        source_element(document, "cD")["stereotype"] = 42
        strategy, target_id = "id", "cD"
    else:
        document = source_json("shared/core_model")
        nested_valid = copy.deepcopy(source_element(document, "cOrg"))
        nested_valid.update(id="cNestedValid", name="NestedValid")
        nested_bad = copy.deepcopy(source_element(document, "cOrg"))
        nested_bad.update(
            id=None, name=123, description={"bad tag": "BadDesc"},
            stereotype=["kind"], properties="bad", literals="bad",
        )
        document["model"]["contents"].append({
            "id": "pNested", "name": "Nested", "description": None,
            "type": "Package", "propertyAssignments": None,
            "contents": [nested_valid, nested_bad],
        })
        strategy, target_id = "id", None

    result = run(path=write_input(tmp_path, document), iri_strategy=strategy, input_policy=input_policy)
    assert all(d.code != "INTERNAL_TRANSFORMATION_FAILURE" for d in result.diagnostics), result.diagnostics
    assert any(
        d.severity == "ERROR"
        and "malformed_stereotype" in d.facts
        and (target_id is None or target_id in d.identified_sources)
        for d in result.diagnostics
    ), result.diagnostics

    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
        return

    assert result.outcome == "completed-with-errors"
    graph = result.ontology

    if scenario == "ordinary_with_attrs_and_flags":
        assert (BASE.Organization, RDF.type, OWL.Class) in graph
        assert (BASE.Person, RDF.type, OWL.Class) in graph
        assert not any(
            d.kind in {"abstractness", "derived_status", "extensionality", "invalid_non_enumeration_literals"}
            and ({"cBad", "aBad"} & set(d.identified_sources) or "non_enum_literals_non_array" in d.facts)
            for d in result.diagnostics
        ), result.diagnostics
        for omitted in ("cBad", "aBad"):
            assert not list(graph.subjects(DCTERMS.identifier, Literal(omitted)))
        for text_val in ("OMITTED_CLS_DESC", "OMITTED_ATTR_DESC"):
            assert not list(graph.triples((None, DCTERMS.description, Literal(text_val))))
            assert not list(graph.triples((None, RDFS.comment, Literal(text_val))))
    elif scenario == "enumeration_with_literals_and_referencing_attr":
        assert (BASE.cOwner, RDF.type, OWL.Class) in graph
        assert any(
            d.severity == "ERROR" and d.kind == "unresolved_attribute_type" and "pStatus" in d.identified_sources
            for d in result.diagnostics
        ), result.diagnostics
        assert not list(graph.subjects(RDF.type, OWL.NamedIndividual))
        assert not list(graph.triples((None, OWL.oneOf, None)))
        assert not list(graph.subjects(RDF.type, OWL.AllDifferent))
        for absent in (BASE.eStatus, BASE.pLegacy, BASE.vPending, BASE.vApproved, BASE.vClosed, BASE.pStatus):
            assert not any(absent in triple for triple in graph)
    elif scenario == "generalization_set_member":
        assert any(
            d.severity == "ERROR" and d.kind == "failed_class_generalization" and "gD" in d.identified_sources
            for d in result.diagnostics
        ), result.diagnostics
        assert not any(BASE.cD in triple or BASE.gD in triple for triple in graph)
        assert not list(graph.triples((None, OWL.unionOf, None)))
        assert (BASE.cB, RDFS.subClassOf, BASE.cA) in graph
        assert (BASE.cC, RDFS.subClassOf, BASE.cA) in graph
        assert (BASE.cE, RDFS.subClassOf, BASE.cB) in graph
        assert (BASE.cF, RDFS.subClassOf, BASE.cA) in graph
        assert ((BASE.cB, OWL.disjointWith, BASE.cC) in graph or (BASE.cC, OWL.disjointWith, BASE.cB) in graph)
    else:
        assert (BASE.cNestedValid, RDF.type, OWL.Class) in graph
        assert (BASE.cPerson, RDF.type, OWL.Class) in graph
        assert not any(
            d.kind in {"invalid_id", "missing_id", "malformed_class_properties",
                       "invalid_non_enumeration_literals", "malformed_textual_carrier"}
            or "malformed_textual_carrier" in d.facts
            for d in result.diagnostics
        ), result.diagnostics


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("field,kind", [
    ("isAbstract", "abstractness"),
    ("isDerived", "derived_status"),
    ("isExtensional", "extensionality"),
], ids=["isAbstract", "isDerived", "isExtensional"])
@pytest.mark.parametrize("bad_value", [pytest.param("true", id="str_true"), pytest.param(1, id="int_one")])
def test_class_malformed_boolean_flag_omits_only_flag_and_preserves_siblings_and_class(
        run, source_json, tmp_path, input_policy, field, kind, bad_value):
    """Rules: DK-CLS-01, DK-CLS-05, DK-GEN-05, DK-LBL-02, DK-DIAG-05, DK-DIAG-15, DK-DIAG-16, DK-DIAG-17; §3.2. RD-02 Alternative 1."""
    document = source_json("classes/flags")
    focus = source_element(document, "cFocus")
    focus.update(description="Focus desc", order="2", isAbstract=True, isDerived=True, isExtensional=True)

    baseline_doc = copy.deepcopy(document)
    source_element(baseline_doc, "cFocus").pop(field, None)
    focus[field] = bad_value

    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert all(d.code != "INTERNAL_TRANSFORMATION_FAILURE" for d in result.diagnostics), result.diagnostics
    assert any(
        d.severity == "ERROR" and "malformed_boolean_flag" in d.facts and "cFocus" in d.identified_sources
        for d in result.diagnostics
    ), result.diagnostics

    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
        return

    assert result.outcome == "completed-with-errors"
    baseline = run(path=write_input(tmp_path, baseline_doc, "baseline.json"), iri_strategy="id", input_policy="tolerant")
    assert baseline.outcome == "completed"
    assert_graph_equal(result.ontology, baseline.ontology)
    assert (BASE.cFocus, RDF.type, OWL.Class) in result.ontology
    assert (BASE.cFocus, DCTERMS.description, Literal("Focus desc")) in result.ontology
    assert (BASE.cFocus, RDFS.comment, Literal("Focus desc")) not in result.ontology
    assert (DCTERMS.description, RDF.type, OWL.AnnotationProperty) in result.ontology
    comments = set(result.ontology.objects(BASE.cFocus, RDFS.comment))
    assert Literal("OntoUML classifier order: 2.", lang="en") in comments
    assert not any(d.kind == kind for d in result.diagnostics), result.diagnostics
    for sibling_field, sibling_kind in (("isAbstract", "abstractness"), ("isDerived", "derived_status"), ("isExtensional", "extensionality")):
        if sibling_field != field:
            assert any(d.kind == sibling_kind and d.severity == "INFO" for d in result.diagnostics)


@pytest.mark.parametrize("input_policy", POLICIES)
def test_class_malformed_is_abstract_preserves_abstract_stereotype_comment_info_and_disjointness(
        run, source_json, tmp_path, input_policy):
    """Rules: DK-CLS-01, DK-CLS-04, DK-DIAG-05, DK-DIAG-15. RD-02 Alternative 1."""
    document = source_json("classes/flags")
    focus = source_element(document, "cFocus")
    focus.update(stereotype="abstract", isAbstract=1)
    other = copy.deepcopy(focus)
    other.update(id="cEvent", name="Event", stereotype="event")
    other.pop("isAbstract", None)
    document["model"]["contents"].append(other)

    baseline_doc = copy.deepcopy(document)
    source_element(baseline_doc, "cFocus").pop("isAbstract", None)

    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert any(
        d.severity == "ERROR" and "malformed_boolean_flag" in d.facts and "cFocus" in d.identified_sources
        for d in result.diagnostics
    ), result.diagnostics
    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
        return

    assert result.outcome == "completed-with-errors"
    baseline = run(path=write_input(tmp_path, baseline_doc, "baseline.json"), iri_strategy="id", input_policy="tolerant")
    assert baseline.outcome == "completed"
    assert_graph_equal(result.ontology, baseline.ontology)
    assert _pairs(result.ontology) == {frozenset((BASE.cFocus, BASE.cEvent))}
    events = [d for d in result.diagnostics if d.kind == "abstractness"]
    assert events and all(d.severity == "INFO" for d in events)
    assert any({"preserved_as_annotation", "not_logically_enforced"} <= d.facts for d in events)
    assert not any("stereotype_disjointness_omitted" in d.facts for d in events)


@pytest.mark.parametrize("kind", ["primitive", "void"])
@pytest.mark.parametrize("flag", ["isAbstract", "isDerived", "isExtensional", "isPowertype"])
@pytest.mark.parametrize("state", [
    pytest.param("absent", id="valid_absent"),
    pytest.param(None, id="valid_null"),
    pytest.param(True, id="valid_true"),
    pytest.param(False, id="valid_false"),
    pytest.param("true", id="malformed_str_true"),
    pytest.param(1, id="malformed_int_one"),
])
@pytest.mark.parametrize("input_policy", POLICIES)
def test_surviving_primitive_and_void_class_boolean_flags_valid_and_malformed(
        run, source_json, tmp_path, kind, flag, state, input_policy):
    """Rules: DK-CLS-01, DK-GEN-05, DK-DAT-02, DK-DAT-04, DK-DIAG-05, DK-DIAG-15, DK-DIAG-16, DK-DIAG-17; §3.2. RD-02 Alternative 1."""
    document = source_json("classes/enumerations")
    owner = source_element(document, "cOwner")
    owner["properties"] = None
    target = source_element(document, "eStatus")
    for item in (owner, target):
        for existing_flag in ("isAbstract", "isDerived", "isExtensional", "isPowertype"):
            item.pop(existing_flag, None)
    target.update(stereotype="datatype", name="int" if kind == "primitive" else "void",
                  properties=None, literals=None)
    document["model"]["contents"] = [owner, target]
    if state == "absent":
        target.pop(flag, None)
    else:
        target[flag] = state

    malformed = state is not None and state != "absent" and type(state) is not bool
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert all(d.code != "INTERNAL_TRANSFORMATION_FAILURE" for d in result.diagnostics), result.diagnostics

    if not malformed:
        assert result.outcome == "completed"
        assert not any(d.severity in {"WARNING", "ERROR"} for d in result.diagnostics)
        assert not any(d.kind in {"abstractness", "derived_status", "extensionality"} for d in result.diagnostics)
        assert not any(BASE.eStatus in triple for triple in result.ontology)
        assert not list(result.ontology.objects(XSD.int, RDFS.comment))
        assert set(result.ontology.subjects(RDF.type, OWL.Class)) == {BASE.cOwner}
        return

    assert any(
        d.severity == "ERROR" and "malformed_boolean_flag" in d.facts and "eStatus" in d.identified_sources
        for d in result.diagnostics
    ), result.diagnostics
    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
        return

    assert result.outcome == "completed-with-errors"
    assert not any(d.kind in {"abstractness", "derived_status", "extensionality"} for d in result.diagnostics)
    assert not any(BASE.eStatus in triple for triple in result.ontology)
    assert not list(result.ontology.objects(XSD.int, RDFS.comment))
    assert set(result.ontology.subjects(RDF.type, OWL.Class)) == {BASE.cOwner}


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("scenario", [
    "multi_malformed_complete_keeps_disjoint",
    "multi_malformed_disjoint_keeps_complete_and_stereotype_disjointness",
    "multi_both_malformed",
    "singleton_malformed_complete_omits_reverse_and_info",
    "singleton_malformed_disjoint_keeps_reverse_and_info",
])
def test_class_generalization_set_malformed_boolean_flags_recover_only_malformed_flag(
        run, source_json, tmp_path, input_policy, scenario):
    """Rules: DK-CLS-02, DK-CLS-03, DK-CLS-06, DK-CLS-07, DK-CLS-08, DK-DIAG-05, DK-DIAG-14; §3.2. RD-02 Alternative 1."""
    document = source_json("classes/generalization_sets")
    gs = source_element(document, "gsMain")

    if scenario == "multi_malformed_complete_keeps_disjoint":
        gs.update(isComplete="true", isDisjoint=True)
        baseline_doc = copy.deepcopy(document)
        source_element(baseline_doc, "gsMain").pop("isComplete")
    elif scenario == "multi_malformed_disjoint_keeps_complete_and_stereotype_disjointness":
        for cid in ("cB", "cC"):
            source_element(document, cid)["stereotype"] = "kind"
        gs.update(isComplete=True, isDisjoint=0)
        baseline_doc = copy.deepcopy(document)
        source_element(baseline_doc, "gsMain").pop("isDisjoint")
    elif scenario == "multi_both_malformed":
        gs.update(isComplete="false", isDisjoint=[])
        baseline_doc = copy.deepcopy(document)
        source_element(baseline_doc, "gsMain").pop("isComplete")
        source_element(baseline_doc, "gsMain").pop("isDisjoint")
    elif scenario == "singleton_malformed_complete_omits_reverse_and_info":
        gs.update(isComplete=1, isDisjoint=True, generalizations=gs["generalizations"][:1])
        baseline_doc = copy.deepcopy(document)
        source_element(baseline_doc, "gsMain").pop("isComplete")
    else:
        gs.update(isComplete=True, isDisjoint="false", generalizations=gs["generalizations"][:1])
        baseline_doc = copy.deepcopy(document)
        source_element(baseline_doc, "gsMain").pop("isDisjoint")

    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert all(d.code != "INTERNAL_TRANSFORMATION_FAILURE" for d in result.diagnostics), result.diagnostics
    assert any(
        d.severity == "ERROR" and "malformed_boolean_flag" in d.facts and "gsMain" in d.identified_sources
        for d in result.diagnostics
    ), result.diagnostics

    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
        return

    assert result.outcome == "completed-with-errors"
    baseline = run(path=write_input(tmp_path, baseline_doc, "baseline.json"), iri_strategy="id", input_policy="tolerant")
    assert baseline.outcome == "completed"
    assert_graph_equal(result.ontology, baseline.ontology)
    assert (BASE.cB, RDFS.subClassOf, BASE.cA) in result.ontology
    assert (BASE.cC, RDFS.subClassOf, BASE.cA) in result.ontology
    assert (BASE.cD, RDFS.subClassOf, BASE.cA) in result.ontology

    if scenario == "multi_malformed_complete_keeps_disjoint":
        assert not list(result.ontology.triples((None, OWL.unionOf, None)))
        assert _pairs(result.ontology) == _pair_set([BASE.cB, BASE.cC, BASE.cD])
    elif scenario == "multi_malformed_disjoint_keeps_complete_and_stereotype_disjointness":
        assert _pairs(result.ontology) == {frozenset((BASE.cB, BASE.cC))}
        head = one_object(result.ontology, BASE.cA, RDFS.subClassOf)
        assert set(rdf_list(result.ontology, one_object(result.ontology, head, OWL.unionOf))) == {BASE.cB, BASE.cC, BASE.cD}
    elif scenario == "multi_both_malformed":
        assert not list(result.ontology.triples((None, OWL.unionOf, None)))
        assert not _pairs(result.ontology)
        assert len([d for d in result.diagnostics if d.severity == "ERROR" and "malformed_boolean_flag" in d.facts]) == 2
    elif scenario == "singleton_malformed_complete_omits_reverse_and_info":
        assert (BASE.cA, RDFS.subClassOf, BASE.cB) not in result.ontology
        assert not any(d.kind == "singleton_completeness" for d in result.diagnostics)
    else:
        assert (BASE.cA, RDFS.subClassOf, BASE.cB) in result.ontology
        events = [d for d in result.diagnostics if d.kind == "singleton_completeness"]
        assert events and all(d.severity == "INFO" for d in events)
        assert any({"gsMain", "cA", "cB"} <= set(d.identified_sources) for d in events)


_UNCONVENTIONAL_ORDER_STRINGS = [
    pytest.param("", "OntoUML classifier order: .", id="empty_string"),
    pytest.param("   ", "OntoUML classifier order:    .", id="whitespace_only"),
    pytest.param(" * ", "OntoUML classifier order:  * .", id="padded_asterisk"),
    pytest.param(" 12 ", "OntoUML classifier order:  12 .", id="padded_number"),
    pytest.param("abc", "OntoUML classifier order: abc.", id="non_numeric"),
    pytest.param("-1", "OntoUML classifier order: -1.", id="negative_string"),
    pytest.param("*", "OntoUML classifier order: orderless (*).", id="exact_orderless"),
]


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("value,expected_comment", _UNCONVENTIONAL_ORDER_STRINGS)
def test_unconventional_string_class_order_is_preserved_verbatim_without_diagnostic(
        run, source_json, tmp_path, input_policy, value, expected_comment):
    """Rules: DK-CLS-01, DK-CLS-05, DK-LBL-02, DK-DIAG-01, DK-DIAG-05; §3.2. RD-02 V4."""
    document = source_json("classes/flags")
    source_element(document, "cFocus")["order"] = value
    result = run(path=write_input(tmp_path, document), iri_strategy="id",
                 input_policy=input_policy, language="pt-BR")
    assert result.outcome == "completed"
    assert not any(
        d.severity in {"WARNING", "ERROR"} or d.kind in {"semantic_validation", "unknown_information", "malformed_class_order"}
        for d in result.diagnostics
    ), result.diagnostics
    comments = {c for c in result.ontology.objects(BASE.cFocus, RDFS.comment)
                if str(c).startswith("OntoUML classifier order:")}
    assert comments == {Literal(expected_comment, lang="en")}
    assert not {p for p in result.ontology.predicates(BASE.cFocus)
                if p not in {RDF.type, RDFS.comment, RDFS.label, DCTERMS.identifier}}
    expected = Graph()
    expected.add((BASE.cFocus, RDF.type, OWL.Class))
    assert_graph_equal(_logic(result.ontology), expected)


_PRIMITIVE_VOID_ORDER_STATES = [
    pytest.param("absent", id="valid_absent"),
    pytest.param(None, id="valid_null"),
    pytest.param("1", id="valid_one"),
    pytest.param("*", id="valid_orderless"),
    pytest.param("abc", id="valid_non_numeric"),
    pytest.param(2, id="malformed_int"),
    pytest.param(1.5, id="malformed_float"),
    pytest.param(True, id="malformed_bool"),
    pytest.param([], id="malformed_list"),
    pytest.param({}, id="malformed_dict"),
]


@pytest.mark.parametrize("kind", ["primitive", "void"])
@pytest.mark.parametrize("state", _PRIMITIVE_VOID_ORDER_STATES)
@pytest.mark.parametrize("input_policy", POLICIES)
def test_surviving_primitive_and_void_class_order_valid_and_malformed(
        run, source_json, tmp_path, kind, state, input_policy):
    """Rules: DK-CLS-01, DK-CLS-05, DK-DAT-02, DK-DAT-04, DK-DIAG-01, DK-DIAG-05; §3.2. RD-02 V4 + R1."""
    document = source_json("classes/enumerations")
    owner = source_element(document, "cOwner")
    owner["properties"] = None
    target = source_element(document, "eStatus")
    for item in (owner, target):
        for existing_flag in ("isAbstract", "isDerived", "isExtensional", "isPowertype"):
            item.pop(existing_flag, None)
    target.update(stereotype="datatype", name="int" if kind == "primitive" else "void",
                  properties=None, literals=None)
    document["model"]["contents"] = [owner, target]

    baseline_doc = copy.deepcopy(document)
    source_element(baseline_doc, "eStatus").pop("order", None)

    if state == "absent":
        target.pop("order", None)
    else:
        target["order"] = copy.deepcopy(state)

    malformed = state is not None and state != "absent" and not isinstance(state, str)
    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert all(d.code != "INTERNAL_TRANSFORMATION_FAILURE" for d in result.diagnostics), result.diagnostics
    assert not any(d.code == "UNKNOWN_INFORMATION" or d.kind == "unknown_information"
                   for d in result.diagnostics), result.diagnostics

    if not malformed:
        assert result.outcome == "completed"
        assert not any(d.severity in {"WARNING", "ERROR"} for d in result.diagnostics), result.diagnostics
        assert not any(BASE.eStatus in triple for triple in result.ontology)
        assert not list(result.ontology.objects(XSD.int, RDFS.comment))
        assert set(result.ontology.subjects(RDF.type, OWL.Class)) == {BASE.cOwner}
        return

    assert any(
        d.severity == "ERROR" and "malformed_class_order" in d.facts and "eStatus" in d.identified_sources
        for d in result.diagnostics
    ), result.diagnostics
    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None
        return

    assert result.outcome == "completed-with-errors"
    baseline = run(path=write_input(tmp_path, baseline_doc, "baseline.json"),
                   iri_strategy="id", input_policy="tolerant")
    assert baseline.outcome == "completed"
    assert_graph_equal(result.ontology, baseline.ontology)
    assert not any(BASE.eStatus in triple for triple in result.ontology)
    assert not list(result.ontology.objects(XSD.int, RDFS.comment))
    assert set(result.ontology.subjects(RDF.type, OWL.Class)) == {BASE.cOwner}


_MALFORMED_ORDER_VALUES = [
    pytest.param(2, id="int"),
    pytest.param(1.5, id="float"),
    pytest.param(True, id="bool_true"),
    pytest.param(False, id="bool_false"),
    pytest.param(["1"], id="list"),
    pytest.param({"order": "1"}, id="dict"),
]


@pytest.mark.parametrize("input_policy", POLICIES)
@pytest.mark.parametrize("bad_value", _MALFORMED_ORDER_VALUES)
def test_class_malformed_order_omits_only_order_and_preserves_class_and_siblings(
        run, source_json, tmp_path, input_policy, bad_value):
    """Rules: DK-CLS-01, DK-CLS-03, DK-CLS-04, DK-CLS-05, DK-GEN-05, DK-LBL-02, DK-ATT-01, DK-REL-01, DK-DIAG-01, DK-DIAG-05, DK-DIAG-15, DK-DIAG-16, DK-DIAG-17; §3.2. RD-02 V4 + R1. Audit remediation T6."""
    document = source_json("shared/core_model")
    org = source_element(document, "cOrg")
    org.update(description="Org desc", isAbstract=True, isDerived=True, isExtensional=True)

    baseline_doc = copy.deepcopy(document)
    source_element(baseline_doc, "cOrg").pop("order", None)
    org["order"] = copy.deepcopy(bad_value)

    result = run(path=write_input(tmp_path, document), iri_strategy="id", input_policy=input_policy)
    assert all(d.code != "INTERNAL_TRANSFORMATION_FAILURE" for d in result.diagnostics), result.diagnostics
    assert not any(d.code == "UNKNOWN_INFORMATION" or d.kind == "unknown_information"
                   for d in result.diagnostics), result.diagnostics
    assert any(
        d.severity == "ERROR" and "malformed_class_order" in d.facts and "cOrg" in d.identified_sources
        for d in result.diagnostics
    ), result.diagnostics

    if input_policy != "best-effort":
        assert result.outcome == "aborted" and result.ontology is None and result.provenance is None
        return

    assert result.outcome == "completed-with-errors"
    baseline = run(path=write_input(tmp_path, baseline_doc, "baseline.json"),
                   iri_strategy="id", input_policy="tolerant")
    assert baseline.outcome == "completed"
    assert_graph_equal(result.ontology, baseline.ontology)
    assert (BASE.cOrg, RDF.type, OWL.Class) in result.ontology
    assert (BASE.cPerson, RDF.type, OWL.Class) in result.ontology
    assert (BASE.aAge, RDF.type, OWL.DatatypeProperty) in result.ontology
    assert (BASE.eTarget, RDF.type, OWL.ObjectProperty) in result.ontology
    # DK-CLS-03/04: kind and category are in the same group, and only
    # cPerson is an ultimate sortal; the custom datatype is cross-group.
    assert _pairs(result.ontology) == {
        frozenset((BASE.cPerson, BASE.cAddress)),
        frozenset((BASE.cOrg, BASE.cAddress)),
    }
    assert (BASE.cOrg, DCTERMS.description, Literal("Org desc")) in result.ontology
    assert (BASE.cOrg, RDFS.comment, Literal("Org desc")) not in result.ontology
    assert (DCTERMS.description, RDF.type, OWL.AnnotationProperty) in result.ontology
    comments = set(result.ontology.objects(BASE.cOrg, RDFS.comment))
    assert not any(str(comment).startswith("OntoUML classifier order:") for comment in comments)
    for sibling_kind in ("abstractness", "derived_status", "extensionality"):
        assert any(d.kind == sibling_kind and d.severity == "INFO" and "cOrg" in d.identified_sources
                   for d in result.diagnostics), (sibling_kind, result.diagnostics)

