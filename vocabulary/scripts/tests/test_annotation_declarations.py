"""DKGM 0.1.5 annotation-property declaration release regressions."""
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup
from rdflib import Graph, Literal, Namespace, RDF, RDFS, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import DCTERMS, OWL, SKOS

from test_publication import build


HISTORY = build.ROOT / "vocabulary/versioned"
OLD = HISTORY / "dkgm-vocabulary-v0.1.4.ttl"
NEW = HISTORY / "dkgm-vocabulary-v0.1.5.ttl"
VERSION = "0.1.5"
EX = Namespace("https://example.org/")

APPROVED_ANNOTATION_PROPERTIES = frozenset({
    build.DCAT.keyword,
    build.DCAT.landingPage,
    DCTERMS.bibliographicCitation,
    DCTERMS.created,
    DCTERMS.creator,
    DCTERMS.description,
    DCTERMS.license,
    DCTERMS.modified,
    DCTERMS.title,
    SKOS.definition,
    SKOS.example,
    SKOS.scopeNote,
    build.VANN.preferredNamespacePrefix,
    build.VANN.preferredNamespaceUri,
})


class AnnotationDeclarationSourceTests(unittest.TestCase):
    """Source-validation and graph-comparison regressions for DKGM 0.1.5."""

    def test_exact_declarations_and_no_other_graph_changes(self):
        history = build.releases()
        build.validate_release(NEW, history)
        self.assertEqual(len(APPROVED_ANNOTATION_PROPERTIES), 14)
        self.assertEqual(set(build.SOURCE_CONTRACTS[VERSION].annotation_properties),
                         APPROVED_ANNOTATION_PROPERTIES)
        graph = build._source_graph(NEW)
        old = build._source_graph(OLD)
        self.assertEqual(set(graph.subjects(RDF.type, OWL.AnnotationProperty)),
                         APPROVED_ANNOTATION_PROPERTIES)
        self.assertEqual(set(old.subjects(RDF.type, OWL.AnnotationProperty)), set())
        self.assertEqual(graph.value(build.ONTOLOGY, OWL.versionInfo), Literal(VERSION))
        self.assertEqual(graph.value(build.ONTOLOGY, OWL.versionIRI),
                         URIRef(f"{build.BASE}/{VERSION}"))
        self.assertEqual(graph.value(build.ONTOLOGY, OWL.priorVersion),
                         URIRef(f"{build.BASE}/0.1.4"))
        self.assertEqual(graph.value(build.ONTOLOGY, DCTERMS.bibliographicCitation),
                         build.SOURCE_CONTRACTS[VERSION].citation.literal(VERSION))
        self.assertEqual(graph.value(build.ONTOLOGY, DCTERMS.created),
                         old.value(build.ONTOLOGY, DCTERMS.created))
        for prop in APPROVED_ANNOTATION_PROPERTIES:
            self.assertEqual(set(graph.objects(prop, RDF.type)), {OWL.AnnotationProperty})
            graph.remove((prop, RDF.type, OWL.AnnotationProperty))
        for predicate in (DCTERMS.bibliographicCitation, DCTERMS.modified,
                          OWL.priorVersion, OWL.versionIRI, OWL.versionInfo):
            old.remove((build.ONTOLOGY, predicate, None))
            graph.remove((build.ONTOLOGY, predicate, None))
        self.assertTrue(isomorphic(old, graph))

    def test_logical_core_is_preserved(self):
        old = build._source_graph(OLD)
        new = build._source_graph(NEW)
        logical_predicates = {RDF.type, OWL.propertyChainAxiom, RDF.first, RDF.rest}

        def logical_core(source_graph):
            result = Graph()
            for subject, predicate, value in source_graph:
                if predicate in logical_predicates and value != OWL.AnnotationProperty:
                    result.add((subject, predicate, value))
            return result

        self.assertTrue(isomorphic(logical_core(old), logical_core(new)))
        expected_properties = {
            build.DKGM.memberOf,
            build.DKGM.subCollectionOf,
            build.DKGM.subQuantityOf,
            build.DKGM.componentOf,
        }
        self.assertEqual(set(new.subjects(RDF.type, OWL.ObjectProperty)), expected_properties)
        self.assertEqual(build._chains(NEW, new, build.DKGM.memberOf),
                         [(build.DKGM.memberOf, build.DKGM.subCollectionOf)])
        self.assertEqual(build._chains(NEW, new, build.DKGM.subCollectionOf),
                         [(build.DKGM.subCollectionOf, build.DKGM.subCollectionOf)])
        self.assertEqual(build._chains(NEW, new, build.DKGM.subQuantityOf),
                         [(build.DKGM.subQuantityOf, build.DKGM.subQuantityOf)])
        self.assertEqual(build._chains(NEW, new, build.DKGM.componentOf), [])
        for prop in expected_properties:
            self.assertEqual(set(new.objects(prop, RDF.type)), {OWL.ObjectProperty})

    def test_missing_annotation_property_declaration_is_rejected(self):
        history = build.releases()
        with tempfile.TemporaryDirectory() as temporary:
            candidate = Path(temporary) / NEW.name
            for prop in sorted(APPROVED_ANNOTATION_PROPERTIES, key=str):
                with self.subTest(predicate=prop):
                    graph = build._source_graph(NEW)
                    graph.remove((prop, RDF.type, OWL.AnnotationProperty))
                    graph.serialize(candidate, format="turtle")
                    with self.assertRaisesRegex(ValueError, str(prop)):
                        build.validate_release(candidate, history)

    def test_unrelated_annotation_property_declarations_are_rejected(self):
        history = build.releases()
        unrelated = (
            EX.unrelatedAnnotation,
            RDFS.label,
            RDFS.comment,
            OWL.versionInfo,
            DCTERMS.identifier,
            DCTERMS.contributor,
            build.DKGM.extraAnnotation,
        )
        with tempfile.TemporaryDirectory() as temporary:
            candidate = Path(temporary) / NEW.name
            for prop in unrelated:
                with self.subTest(predicate=prop):
                    graph = build._source_graph(NEW)
                    graph.add((prop, RDF.type, OWL.AnnotationProperty))
                    graph.serialize(candidate, format="turtle")
                    with self.assertRaisesRegex(ValueError, f"{OWL.AnnotationProperty}|{prop}"):
                        build.validate_release(candidate, history)

    def test_incompatible_entity_typing_and_extra_assertions_are_rejected(self):
        history = build.releases()
        incompatible_types = (
            OWL.ObjectProperty,
            OWL.DatatypeProperty,
            OWL.Class,
            RDF.Property,
        )
        with tempfile.TemporaryDirectory() as temporary:
            candidate = Path(temporary) / NEW.name
            for prop in (build.DCAT.keyword, DCTERMS.title, SKOS.definition,
                         build.VANN.preferredNamespacePrefix):
                for bad_type in incompatible_types:
                    for replace_existing in (True, False):
                        with self.subTest(prop=prop, bad_type=bad_type, replace_existing=replace_existing):
                            graph = build._source_graph(NEW)
                            if replace_existing:
                                graph.remove((prop, RDF.type, OWL.AnnotationProperty))
                            graph.add((prop, RDF.type, bad_type))
                            graph.serialize(candidate, format="turtle")
                            with self.assertRaisesRegex(ValueError, str(prop)):
                                build.validate_release(candidate, history)

            # DKGM object properties must not be typed as annotation properties.
            for term in (build.DKGM.memberOf, build.DKGM.componentOf):
                for replace_existing in (True, False):
                    with self.subTest(term=term, replace_existing=replace_existing):
                        graph = build._source_graph(NEW)
                        if replace_existing:
                            graph.remove((term, RDF.type, OWL.ObjectProperty))
                        graph.add((term, RDF.type, OWL.AnnotationProperty))
                        graph.serialize(candidate, format="turtle")
                        with self.assertRaisesRegex(ValueError, f"{OWL.ObjectProperty}|{OWL.AnnotationProperty}"):
                            build.validate_release(candidate, history)

            # Extra statements about declared external annotation properties are rejected.
            for triple in (
                (build.DCAT.keyword, RDFS.label, Literal("keyword", lang="en")),
                (build.DCAT.keyword, RDFS.subPropertyOf, EX.other),
                (DCTERMS.title, RDFS.comment, Literal("Extra comment", lang="en")),
            ):
                with self.subTest(triple=triple):
                    graph = build._source_graph(NEW)
                    graph.add(triple)
                    graph.serialize(candidate, format="turtle")
                    with self.assertRaisesRegex(ValueError, str(triple[0])):
                        build.validate_release(candidate, history)

    def test_historical_contracts_are_preserved_and_reject_annotation_declarations(self):
        history = build.releases()
        with tempfile.TemporaryDirectory() as temporary:
            for version in ("0.1.0", "0.1.1", "0.1.2", "0.1.3", "0.1.4"):
                with self.subTest(version=version):
                    self.assertEqual(build.SOURCE_CONTRACTS[version].annotation_properties, ())
                    historical = HISTORY / f"dkgm-vocabulary-v{version}.ttl"
                    before = historical.read_bytes()
                    build.validate_release(historical, history)
                    self.assertEqual(historical.read_bytes(), before)
                    for prop in (DCTERMS.title, SKOS.definition):
                        graph = build._source_graph(historical)
                        graph.add((prop, RDF.type, OWL.AnnotationProperty))
                        candidate = Path(temporary) / historical.name
                        graph.serialize(candidate, format="turtle")
                        with self.assertRaisesRegex(ValueError, str(OWL.AnnotationProperty)):
                            build.validate_release(candidate, history)

    def test_prepare_patch_from_0_1_4_produces_valid_0_1_5(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            versioned = root / "vocabulary/versioned"
            versioned.mkdir(parents=True)
            for version in ("0.1.0", "0.1.1", "0.1.2", "0.1.3", "0.1.4"):
                for suffix in ("ttl", "html"):
                    source = HISTORY / f"dkgm-vocabulary-v{version}.{suffix}"
                    shutil.copyfile(source, versioned / source.name)
            draft_graph = build._source_graph(OLD)
            modified = build._source_graph(NEW).value(build.ONTOLOGY, DCTERMS.modified)
            draft_graph.set((build.ONTOLOGY, DCTERMS.modified, modified))
            for prop in APPROVED_ANNOTATION_PROPERTIES:
                draft_graph.add((prop, RDF.type, OWL.AnnotationProperty))
            draft = root / "draft.ttl"
            draft_graph.serialize(draft, format="turtle", encoding="utf-8")
            before = {path: path.read_bytes() for path in versioned.iterdir()}
            with patch.object(build, "ROOT", root):
                target = build.prepare_release(draft, "patch")
                self.assertEqual(target.name, NEW.name)
                build.validate_release(target)
            self.assertTrue(isomorphic(build._source_graph(target), build._source_graph(NEW)))
            self.assertTrue(all(path.read_bytes() == original for path, original in before.items()))
            self.assertFalse(target.with_suffix(".html").exists())
            self.assertFalse((root / "vocabulary/latest").exists())


class AnnotationDeclarationDocumentationTests(unittest.TestCase):
    """HTML representation and negative display regressions for DKGM 0.1.5."""

    def test_generated_html_and_latest_match_source_and_reject_mutations(self):
        page = NEW.with_suffix(".html")
        history = build.releases()
        build.check_documentation(page, VERSION, NEW, history)
        build.check_latest(NEW)
        html = page.read_text(encoding="utf-8")
        soup = BeautifulSoup(html, "html.parser")

        obj_entities = soup.select("#objectproperties .property.entity")
        ann_entities = soup.select("#annotationproperties .property.entity")
        self.assertEqual(len(obj_entities), 4)
        self.assertEqual(len(ann_entities), 14)
        self.assertEqual({e.select_one("tr td code").get_text(strip=True) for e in obj_entities},
                         set(map(str, build.SOURCE_CONTRACTS[VERSION].properties)))
        self.assertEqual({e.select_one("tr td code").get_text(strip=True) for e in ann_entities},
                         set(map(str, APPROVED_ANNOTATION_PROPERTIES)))
        self.assertTrue(all(e.get("id") for e in ann_entities))
        self.assertEqual([a.get_text() for a in soup.select("#dkgm-versions a")],
                         ["0.1.0", "0.1.1", "0.1.2", "0.1.3", "0.1.4", "0.1.5"])
        self.assertFalse(build._orphaned_list_separators(soup))

        with tempfile.TemporaryDirectory() as temporary:
            candidate = Path(temporary) / "vocabulary.html"
            for mutation in (
                "missing_annotation",
                "wrong_annotation_iri",
                "extra_annotation",
                "duplicate_annotation",
                "missing_annotation_anchor",
                "stray_outside_container",
                "missing_object",
            ):
                with self.subTest(mutation=mutation):
                    mutated = BeautifulSoup(html, "html.parser")
                    ann_section = mutated.select_one("#annotationproperties")
                    first_ann = ann_section.select_one(".property.entity")
                    if mutation == "missing_annotation":
                        first_ann.decompose()
                    elif mutation == "wrong_annotation_iri":
                        first_ann.select_one("tr td code").string = str(EX.wrong)
                    elif mutation == "extra_annotation":
                        extra = BeautifulSoup(
                            '<div class="property entity" id="extraAnn">'
                            '<table><tr><th>IRI</th><td><code>https://example.org/extra</code></td></tr></table>'
                            '</div>',
                            "html.parser",
                        )
                        ann_section.append(extra)
                    elif mutation == "duplicate_annotation":
                        clone = BeautifulSoup(str(first_ann), "html.parser")
                        clone.div["id"] = "duplicateAnn"
                        ann_section.append(clone)
                    elif mutation == "missing_annotation_anchor":
                        del first_ann["id"]
                    elif mutation == "stray_outside_container":
                        stray = BeautifulSoup(
                            '<div class="property entity" id="strayProp">'
                            '<table><tr><th>IRI</th><td><code>https://example.org/stray</code></td></tr></table>'
                            '</div>',
                            "html.parser",
                        )
                        mutated.body.append(stray)
                    else:
                        mutated.select_one("#objectproperties .property.entity").decompose()
                    candidate.write_text(str(mutated), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "property"):
                        build.check_documentation(candidate, VERSION, NEW, history)

    def test_historical_html_rejects_injected_annotation_property_section(self):
        source = OLD
        page = source.with_suffix(".html")
        history = build.releases()
        build.check_documentation(page, "0.1.4", source, history)
        soup = BeautifulSoup(page.read_text(encoding="utf-8"), "html.parser")
        injected = BeautifulSoup(
            '<div class="section" id="annotationproperties">'
            '<div class="property entity" id="title">'
            '<table><tr><th>IRI</th><td><code>http://purl.org/dc/terms/title</code></td></tr></table>'
            '</div></div>',
            "html.parser",
        )
        soup.select_one("#objectproperties").insert_after(injected)
        with tempfile.TemporaryDirectory() as temporary:
            candidate = Path(temporary) / "vocabulary.html"
            candidate.write_text(str(soup), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "annotation property"):
                build.check_documentation(candidate, "0.1.4", source, history)


if __name__ == "__main__":
    unittest.main()
