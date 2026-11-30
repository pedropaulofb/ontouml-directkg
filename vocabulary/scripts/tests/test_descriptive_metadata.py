"""DKGM 0.1.3 descriptive-metadata release regressions."""
import tempfile
import unittest
from pathlib import Path

from bs4 import BeautifulSoup
from rdflib import Literal, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import DCTERMS, OWL, RDFS

from test_publication import build


HISTORY = build.ROOT / "vocabulary/versioned"
OLD = HISTORY / "dkgm-vocabulary-v0.1.2.ttl"
NEW = HISTORY / "dkgm-vocabulary-v0.1.3.ttl"
VERSION = "0.1.3"
KEYWORDS = {
    Literal(keyword, lang="en") for keyword in (
        "mereology", "part-whole relations", "collective membership",
        "subcollection relations", "subquantity relations",
        "component-whole relations", "OntoUML",
    )
}
LANDING_PAGE = URIRef("https://w3id.org/directkg/vocab/dkgm/docs")


class DiscoverySourceTests(unittest.TestCase):
    def test_exact_metadata_and_no_unapproved_graph_changes(self):
        history = build.releases()
        build.validate_release(NEW, history)
        graph = build._source_graph(NEW)
        self.assertEqual(set(graph.objects(build.ONTOLOGY, build.DCAT.keyword)), KEYWORDS)
        self.assertEqual(set(graph.objects(build.ONTOLOGY, build.DCAT.landingPage)), {LANDING_PAGE})
        self.assertEqual(set(graph.objects(build.ONTOLOGY, RDFS.seeAlso)),
                         {build.PROJECT_DOCS, build.PROJECT_REPOSITORY})
        old = build._source_graph(OLD)
        changed = {
            build.DCAT.keyword, build.DCAT.landingPage, DCTERMS.bibliographicCitation,
            DCTERMS.modified, OWL.priorVersion, OWL.versionIRI, OWL.versionInfo,
        }
        for predicate in changed:
            old.remove((build.ONTOLOGY, predicate, None))
            graph.remove((build.ONTOLOGY, predicate, None))
        self.assertTrue(isomorphic(old, graph))

    def test_invalid_or_missing_discovery_metadata_is_rejected(self):
        cases = (
            (build.DCAT.keyword, set()),
            (build.DCAT.keyword, KEYWORDS - {Literal("mereology", lang="en")}),
            (build.DCAT.keyword, KEYWORDS | {Literal("OWL", lang="en")}),
            (build.DCAT.keyword, KEYWORDS - {Literal("mereology", lang="en")} | {Literal("mereology")}),
            (build.DCAT.keyword, KEYWORDS | {URIRef(build.BASE)}),
            (build.DCAT.landingPage, set()),
            (build.DCAT.landingPage, {Literal(str(LANDING_PAGE))}),
            (build.DCAT.landingPage, {URIRef(f"{build.BASE}/{VERSION}/docs")}),
            (build.DCAT.landingPage, {LANDING_PAGE, build.PROJECT_DOCS}),
        )
        with tempfile.TemporaryDirectory() as temporary:
            candidate = Path(temporary) / NEW.name
            for predicate, values in cases:
                with self.subTest(predicate=predicate, values=values):
                    graph = build._source_graph(NEW)
                    graph.remove((build.ONTOLOGY, predicate, None))
                    for value in values:
                        graph.add((build.ONTOLOGY, predicate, value))
                    graph.serialize(candidate, format="turtle")
                    with self.assertRaisesRegex(ValueError, str(predicate)):
                        build.validate_release(candidate, build.releases())

    def test_metadata_is_ontology_only_and_does_not_change_old_contracts(self):
        with tempfile.TemporaryDirectory() as temporary:
            for source in (NEW, *[HISTORY / f"dkgm-vocabulary-v{version}.ttl"
                                  for version in ("0.1.0", "0.1.1", "0.1.2")]):
                build.validate_release(source, build.releases())
                for predicate, value in (
                    (build.DCAT.keyword, Literal("mereology", lang="en")),
                    (build.DCAT.landingPage, LANDING_PAGE),
                ):
                    with self.subTest(source=source.name, predicate=predicate):
                        graph = build._source_graph(source)
                        subject = build.DKGM.memberOf if source == NEW else build.ONTOLOGY
                        graph.add((subject, predicate, value))
                        candidate = Path(temporary) / source.name
                        graph.serialize(candidate, format="turtle")
                        with self.assertRaisesRegex(ValueError, str(predicate)):
                            build.validate_release(candidate, build.releases())


class DiscoveryDocumentationTests(unittest.TestCase):
    def test_generated_discovery_metadata_and_negative_display_checks(self):
        # The production build generates the HTML before the vocabulary tests.
        page = NEW.with_suffix(".html")
        history = build.releases()
        build.check_documentation(page, VERSION, NEW, history)
        html = page.read_text(encoding="utf-8")
        soup = BeautifulSoup(html, "html.parser")
        field = build._metadata_field(soup, build.DCAT.keyword, page)
        self.assertEqual({Literal(p.get_text(), lang=p.get("lang")) for p in field.find_all("p")},
                         KEYWORDS)
        field = build._metadata_field(soup, build.DCAT.landingPage, page)
        self.assertEqual([(a.get("href"), a.get_text()) for a in field.find_all("a")],
                         [(str(LANDING_PAGE), str(LANDING_PAGE))])
        with tempfile.TemporaryDirectory() as temporary:
            candidate = Path(temporary) / "vocabulary.html"
            for predicate, mutation in (
                (build.DCAT.keyword, "missing"),
                (build.DCAT.keyword, "text"),
                (build.DCAT.keyword, "language"),
                (build.DCAT.landingPage, "missing"),
                (build.DCAT.landingPage, "href"),
                (build.DCAT.landingPage, "text"),
            ):
                with self.subTest(predicate=predicate, mutation=mutation):
                    soup = BeautifulSoup(html, "html.parser")
                    field = build._metadata_field(soup, predicate, page)
                    if mutation == "missing":
                        field.decompose()
                    elif predicate == build.DCAT.keyword:
                        if mutation == "language":
                            field.p["lang"] = "fr"
                        else:
                            field.p.string = "OWL"
                    elif mutation == "href":
                        field.a["href"] = str(build.PROJECT_DOCS)
                    else:
                        field.a.string = "Wrong landing page"
                    candidate.write_text(str(soup), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, str(predicate)):
                        build.check_documentation(candidate, VERSION, NEW, history)


if __name__ == "__main__":
    unittest.main()
