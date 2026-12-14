"""Generic RDF assertions; no DirectKG transformation/expectation logic."""

from pathlib import Path

from rdflib import BNode, Graph, Literal
from rdflib.namespace import RDF, RDFS, OWL, XSD
from rdflib.compare import graph_diff, isomorphic, to_isomorphic


def load_graph(path: Path) -> Graph:
    return Graph().parse(path, format="turtle")


def assert_graph_equal(actual: Graph, expected: Graph) -> None:
    """RDF graph equality modulo blank-node identifiers, not OWL entailment."""
    if not isomorphic(actual, expected):
        _, extra, missing = graph_diff(to_isomorphic(actual), to_isomorphic(expected))
        raise AssertionError(
            "RDF graphs differ\nUnexpected:\n"
            + extra.serialize(format="turtle")
            + "\nMissing:\n"
            + missing.serialize(format="turtle")
        )


def assert_contains(actual: Graph, expected: Graph) -> None:
    """An explicitly partial expectation of ground triples.

    Blank-node subgraph matching is not supplied by simple RDF membership.
    Reject that misuse instead of accidentally comparing blank-node labels.
    """
    if any(isinstance(term, BNode) for triple in expected for term in triple):
        raise ValueError("Use an isomorphic graph comparison for blank-node expectations")
    missing = set(expected) - set(actual)
    assert not missing, "Missing asserted triples: " + repr(sorted(missing, key=str))


def one_subject(graph: Graph, predicate, obj):
    values = set(graph.subjects(predicate, obj))
    assert len(values) == 1, (predicate, obj, values)
    return next(iter(values))


def one_object(graph: Graph, subject, predicate):
    values = set(graph.objects(subject, predicate))
    assert len(values) == 1, (subject, predicate, values)
    return next(iter(values))


def rdf_list(graph: Graph, head):
    """Read a well-formed finite RDF collection, retaining its actual order.

    Callers decide whether order is meaningful. Reject broken, branching and
    cyclic lists instead of silently returning a convenient partial result.
    """
    values, seen = [], set()
    while head != RDF.nil:
        assert head not in seen, "Cyclic RDF collection"
        seen.add(head)
        values.append(one_object(graph, head, RDF.first))
        head = one_object(graph, head, RDF.rest)
    return tuple(values)


def property_expression(graph: Graph, node):
    """Read a named property or explicit anonymous inverse, without entailment."""
    if not isinstance(node, BNode):
        return node
    inverse = one_object(graph, node, OWL.inverseOf)
    assert not isinstance(inverse, BNode), "Expected an inverse of a named property"
    return ("inverse", inverse)


def property_chains(graph: Graph, conclusion):
    """Read asserted, ordered property-expression lists without entailment."""
    return {tuple(property_expression(graph, node) for node in rdf_list(graph, head))
            for head in graph.objects(conclusion, OWL.propertyChainAxiom)}


def necessary_restrictions(graph: Graph, owner):
    """Read asserted subclass restrictions, including explicit intersections.

    No equivalentClass, inherited closure, or inferred restriction is read.
    Return actual nodes; callers decide which restrictions their rule requires.
    """
    found, seen = set(), set()
    def visit(node):
        if node in seen:
            return
        seen.add(node)
        if (node, RDF.type, OWL.Restriction) in graph:
            found.add(node)
        for head in graph.objects(node, OWL.intersectionOf):
            for member in rdf_list(graph, head):
                visit(member)
    for node in graph.objects(owner, RDFS.subClassOf):
        visit(node)
    return found


def cardinality_facts(graph: Graph, owner, expression):
    """Read asserted OWL cardinalities, retaining qualifiers and real nodes.

    This does not select a DirectKG mapping or equate alternative count forms.
    """
    predicates = {OWL.minCardinality: "min", OWL.maxCardinality: "max", OWL.cardinality: "exact",
                  OWL.minQualifiedCardinality: "min", OWL.maxQualifiedCardinality: "max",
                  OWL.qualifiedCardinality: "exact"}
    qualified = {OWL.minQualifiedCardinality, OWL.maxQualifiedCardinality, OWL.qualifiedCardinality}
    facts = []
    for node in necessary_restrictions(graph, owner):
        actual = property_expression(graph, one_object(graph, node, OWL.onProperty))
        if actual != expression:
            continue
        qualifiers = set(graph.objects(node, OWL.onClass)) | set(graph.objects(node, OWL.onDataRange))
        for predicate, kind in predicates.items():
            for value in graph.objects(node, predicate):
                assert isinstance(value, Literal) and value.datatype == XSD.nonNegativeInteger
                number = value.toPython()
                assert isinstance(number, int) and not isinstance(number, bool) and number >= 0
                if predicate in qualified:
                    assert len(qualifiers) == 1
                    qualifier = next(iter(qualifiers))
                else:
                    assert not qualifiers
                    qualifier = None
                facts.append((kind, number, qualifier, node))
    return facts


def assert_cardinality_qualifiers(graph, facts, expected_qualifier, *, predicate=OWL.onClass):
    """Check exact cardinality qualification and predicate exclusivity.

    When expected_qualifier is None, each restriction must use an unqualified
    cardinality predicate with neither owl:onClass nor owl:onDataRange.
    Otherwise, predicate must be OWL.onClass or OWL.onDataRange, and each
    restriction must use a qualified cardinality predicate with exactly one
    triple on that predicate and zero triples on the opposite qualifier.
    """
    if predicate not in {OWL.onClass, OWL.onDataRange}:
        raise ValueError(f"Unsupported qualifier predicate: {predicate!r}")
    other = OWL.onDataRange if predicate == OWL.onClass else OWL.onClass
    qualified_preds = {
        OWL.minQualifiedCardinality, OWL.maxQualifiedCardinality, OWL.qualifiedCardinality,
    }
    unqualified_preds = {OWL.minCardinality, OWL.maxCardinality, OWL.cardinality}
    for _, _, qualifier, node in facts:
        assert qualifier == expected_qualifier, (node, qualifier, expected_qualifier)
        if expected_qualifier is None:
            assert not list(graph.objects(node, OWL.onClass)), (
                node, list(graph.objects(node, OWL.onClass))
            )
            assert not list(graph.objects(node, OWL.onDataRange)), (
                node, list(graph.objects(node, OWL.onDataRange))
            )
            assert any((node, p, None) in graph for p in unqualified_preds), node
            assert not any((node, p, None) in graph for p in qualified_preds), node
        else:
            assert set(graph.objects(node, predicate)) == {expected_qualifier}, (
                node, predicate, set(graph.objects(node, predicate)), expected_qualifier
            )
            assert not list(graph.objects(node, other)), (
                node, other, list(graph.objects(node, other))
            )
            assert any((node, p, None) in graph for p in qualified_preds), node
            assert not any((node, p, None) in graph for p in unqualified_preds), node


def assert_selected_equal(actual: Graph, expected: Graph, predicates, unordered_predicates=(),
                          *, subjects=None, type_objects=None) -> None:
    """Compare explicitly selected graph predicates, allowing named-node pairs.

    Callers own the selection and must justify any unordered pair treatment.
    Optional subject/type-object selections limit a comparison to the promised
    mapping, leaving unrelated metadata resources and their types unconstrained.
    These selections do not follow blank-node edges or infer missing triples.
    This helper has no vocabulary-specific defaults or transformation rules.
    It is not a reasoner or a replacement for whole-graph isomorphism.
    """
    def selected(graph):
        projected = Graph()
        for subject, predicate, obj in graph:
            if subjects is not None and subject not in subjects:
                continue
            if predicate == RDF.type and type_objects is not None and obj not in type_objects:
                continue
            if predicate in unordered_predicates:
                if isinstance(subject, BNode) or isinstance(obj, BNode):
                    raise ValueError("Unordered pair projection requires named endpoints")
                first, second = sorted((subject, obj), key=str)
                projected.add((first, predicate, second))
            elif predicate in predicates:
                projected.add((subject, predicate, obj))
        return projected
    assert_graph_equal(selected(actual), selected(expected))


def rooted_graph(graph: Graph, roots, predicates, *, type_objects=None, unordered_predicates=()):
    """Select explicit roots and their selected blank-node connections.

    Caller supplies every predicate/type and any unordered named-pair rule.
    No entailment, domain selection, metadata classification or source mapping
    is embedded here. Filtering also applies inside blank-node structures.
    """
    result, pending, seen = Graph(), list(roots), set()
    while pending:
        subject = pending.pop()
        if subject in seen:
            continue
        seen.add(subject)
        for _, predicate, obj in graph.triples((subject, None, None)):
            if predicate not in predicates:
                continue
            if predicate == RDF.type and type_objects is not None and obj not in type_objects:
                continue
            if predicate in unordered_predicates:
                if isinstance(subject, BNode) or isinstance(obj, BNode):
                    raise ValueError("Unordered pair requires named endpoints")
                a, b = sorted((subject, obj), key=str)
                result.add((a, predicate, b))
            else:
                result.add((subject, predicate, obj))
            if isinstance(obj, BNode):
                pending.append(obj)
    return result
