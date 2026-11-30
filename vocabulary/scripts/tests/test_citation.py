"""DKGM 0.1.2 citation-only release regressions."""
import shutil
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from bs4 import BeautifulSoup
from rdflib import Graph, Literal, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import DCTERMS, OWL

from test_publication import build


HISTORY = build.ROOT / "vocabulary/versioned"
OLD = HISTORY / "dkgm-vocabulary-v0.1.1.ttl"
NEW = HISTORY / "dkgm-vocabulary-v0.1.2.ttl"
VERSION = "0.1.2"
PREDICATE = DCTERMS.bibliographicCitation
CITATION = Literal(
    "Barcelos, P. P. F. (2026). DirectKG Mereology Vocabulary, "
    "version 0.1.2. https://w3id.org/directkg/vocab/dkgm/0.1.2",
    lang="en",
)


class CitationSourceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.graph = build._source_graph(NEW)

    def test_release_has_exact_citation_and_only_approved_metadata_changes(self):
        history = build.releases()
        build.validate_release(NEW, history)
        self.assertEqual(set(self.graph.objects(build.ONTOLOGY, PREDICATE)), {CITATION})
        old = build._source_graph(OLD)
        changed = {PREDICATE, DCTERMS.modified, OWL.priorVersion, OWL.versionIRI, OWL.versionInfo}
        for predicate in changed:
            old.remove((build.ONTOLOGY, predicate, None))
            self.graph.remove((build.ONTOLOGY, predicate, None))
        self.assertTrue(isomorphic(old, self.graph))

    def test_invalid_citations_are_rejected(self):
        for values in (
            [],
            [Literal(str(CITATION))],
            [Literal(str(CITATION), lang="fr")],
            [Literal(" ", lang="en")],
            [Literal(str(CITATION).replace("0.1.2", "0.1.1"), lang="en")],
            [URIRef(build.BASE + "/0.1.2")],
            [CITATION, Literal("Conflicting citation", lang="en")],
        ):
            with self.subTest(values=values):
                self.graph.remove((build.ONTOLOGY, PREDICATE, None))
                for value in values:
                    self.graph.add((build.ONTOLOGY, PREDICATE, value))
                candidate = self.directory / NEW.name
                self.graph.serialize(candidate, format="turtle")
                with self.assertRaisesRegex(ValueError, "bibliographicCitation"):
                    build.validate_release(candidate, build.releases())

    def test_citation_is_not_allowed_on_terms_or_historical_releases(self):
        self.graph.add((build.DKGM.memberOf, PREDICATE, CITATION))
        candidate = self.directory / NEW.name
        self.graph.serialize(candidate, format="turtle")
        with self.assertRaisesRegex(ValueError, "bibliographicCitation"):
            build.validate_release(candidate, build.releases())
        for version in ("0.1.0", "0.1.1"):
            with self.subTest(version=version):
                source = HISTORY / f"dkgm-vocabulary-v{version}.ttl"
                build.validate_release(source, build.releases())
                graph = build._source_graph(source)
                graph.add((build.ONTOLOGY, PREDICATE, CITATION))
                candidate = self.directory / source.name
                graph.serialize(candidate, format="turtle")
                with self.assertRaisesRegex(ValueError, "bibliographicCitation"):
                    build.validate_release(candidate, build.releases())

    def test_prepare_patch_preserves_history_and_produces_the_new_source(self):
        versioned = self.directory / "vocabulary/versioned"
        versioned.mkdir(parents=True)
        for version in ("0.1.0", "0.1.1"):
            for suffix in ("ttl", "html"):
                source = HISTORY / f"dkgm-vocabulary-v{version}.{suffix}"
                shutil.copyfile(source, versioned / source.name)
        draft = self.directory / "draft.ttl"
        # No manually prepared citation is needed, even for the first
        # citation-bearing release.
        self.graph.remove((build.ONTOLOGY, PREDICATE, None))
        self.graph.serialize(draft, format="turtle")
        before = {path: path.read_bytes() for path in versioned.iterdir()}
        with patch.object(build, "ROOT", self.directory):
            target = build.prepare_release(draft, "patch")
            self.assertEqual(target.name, NEW.name)
            build.validate_release(target)
        self.assertTrue(isomorphic(build._source_graph(target), build._source_graph(NEW)))
        self.assertTrue(all(path.read_bytes() == original for path, original in before.items()))
        self.assertFalse(target.with_suffix(".html").exists())
        self.assertFalse((self.directory / "vocabulary/latest").exists())

    def _future_release_fixture(self, directory):
        versioned = directory / "vocabulary/versioned"
        versioned.mkdir(parents=True)
        for version in ("0.1.0", "0.1.1", "0.1.2"):
            source = HISTORY / f"dkgm-vocabulary-v{version}.ttl"
            shutil.copyfile(source, versioned / source.name)
        return versioned

    def test_future_patch_and_minor_citations_are_automatically_synchronized(self):
        policy = build.SOURCE_CONTRACTS[VERSION]
        for increment, version, year in (("patch", "0.1.3", 2026), ("minor", "0.2.0", 2027)):
            expected = Literal(
                f"Barcelos, P. P. F. ({year}). DirectKG Mereology Vocabulary, "
                f"version {version}. https://w3id.org/directkg/vocab/dkgm/{version}",
                lang="en",
            )
            next_policy = replace(policy, citation=replace(policy.citation, year=year))
            for draft_form in ("inherited", "absent", "prepared"):
                with self.subTest(increment=increment, draft_form=draft_form):
                    with tempfile.TemporaryDirectory() as temporary:
                        root = Path(temporary)
                        versioned = self._future_release_fixture(root)
                        graph = build._source_graph(NEW)
                        if draft_form == "absent":
                            graph.remove((build.ONTOLOGY, PREDICATE, None))
                        elif draft_form == "prepared":
                            graph.set((build.ONTOLOGY, PREDICATE, expected))
                        draft = root / "draft.ttl"
                        graph.serialize(draft, format="turtle")
                        original = draft.read_bytes()
                        before = {path: path.read_bytes() for path in versioned.iterdir()}
                        with patch.object(build, "ROOT", root), \
                                patch.dict(build.SOURCE_CONTRACTS, {version: next_policy}):
                            target = build.prepare_release(draft, increment)
                            build.validate_release(target)
                            result = build._source_graph(target)
                            self.assertEqual(set(result.objects(build.ONTOLOGY, PREDICATE)), {expected})
                            self.assertEqual(result.value(build.ONTOLOGY, OWL.versionInfo), Literal(version))
                            self.assertEqual(result.value(build.ONTOLOGY, OWL.versionIRI),
                                             URIRef(build.BASE + "/" + version))
                            self.assertEqual(result.value(build.ONTOLOGY, OWL.priorVersion),
                                             URIRef(build.BASE + "/" + VERSION))
                            # Ordinary validation must reject a stale citation,
                            # not silently repair it.
                            result.set((build.ONTOLOGY, PREDICATE, CITATION))
                            result.serialize(target, format="turtle")
                            stale = target.read_bytes()
                            with self.assertRaisesRegex(ValueError, "bibliographicCitation"):
                                build.validate_release(target)
                            self.assertEqual(target.read_bytes(), stale)
                        self.assertEqual(draft.read_bytes(), original)
                        self.assertTrue(all(path.read_bytes() == data for path, data in before.items()))

    def test_conflicting_draft_citations_and_missing_reviewed_metadata_are_rejected(self):
        policy = build.SOURCE_CONTRACTS[VERSION]
        for next_policy, values in (
            (policy, [Literal("Incorrect citation", lang="en")]),
            (policy, [CITATION, Literal("Conflicting citation", lang="en")]),
            (replace(policy, citation=None), [CITATION]),
        ):
            with self.subTest(values=values, citation_policy=next_policy.citation):
                with tempfile.TemporaryDirectory() as temporary:
                    root = Path(temporary)
                    versioned = self._future_release_fixture(root)
                    graph = build._source_graph(NEW)
                    graph.remove((build.ONTOLOGY, PREDICATE, None))
                    for value in values:
                        graph.add((build.ONTOLOGY, PREDICATE, value))
                    draft = root / "draft.ttl"
                    graph.serialize(draft, format="turtle")
                    before = {path: path.read_bytes() for path in versioned.iterdir()}
                    with patch.object(build, "ROOT", root), \
                            patch.dict(build.SOURCE_CONTRACTS, {"0.1.3": next_policy}):
                        with self.assertRaisesRegex(ValueError, "bibliographicCitation"):
                            build.prepare_release(draft, "patch")
                    self.assertEqual({path: path.read_bytes() for path in versioned.iterdir()}, before)

    def test_direct_source_validation_cannot_drop_citation_requirements(self):
        # A manually added source must not bypass the continuity requirement
        # enforced by explicit release preparation.
        versioned = self._future_release_fixture(self.directory)
        version = "0.1.3"
        target = versioned / f"dkgm-vocabulary-v{version}.ttl"
        self.graph.set((build.ONTOLOGY, OWL.versionInfo, Literal(version)))
        self.graph.set((build.ONTOLOGY, OWL.versionIRI, URIRef(build.BASE + "/" + version)))
        self.graph.set((build.ONTOLOGY, OWL.priorVersion, URIRef(build.BASE + "/" + VERSION)))
        self.graph.remove((build.ONTOLOGY, PREDICATE, None))
        self.graph.serialize(target, format="turtle")
        before = {path: path.read_bytes() for path in versioned.iterdir()}
        policy = replace(build.SOURCE_CONTRACTS[VERSION], citation=None)
        with patch.object(build, "ROOT", self.directory), \
                patch.dict(build.SOURCE_CONTRACTS, {version: policy}):
            with self.assertRaisesRegex(ValueError, "bibliographicCitation"):
                build.validate_release(target)
            with self.assertRaisesRegex(ValueError, "bibliographicCitation"):
                build.check_sources()
            with self.assertRaisesRegex(ValueError, "bibliographicCitation"):
                build.build()
        self.assertEqual({path: path.read_bytes() for path in versioned.iterdir()}, before)
        self.assertFalse(target.with_suffix(".html").exists())
        self.assertFalse((self.directory / "vocabulary/latest").exists())


class CitationDocumentationTests(unittest.TestCase):
    def test_generated_citation_matches_source_and_rejects_bad_display(self):
        # The production build generates the HTML before the vocabulary tests.
        page = NEW.with_suffix(".html")
        history = build.releases()
        build.check_documentation(page, VERSION, NEW, history)
        html = page.read_text(encoding="utf-8")
        soup = BeautifulSoup(html, "html.parser")
        field = build._metadata_field(soup, PREDICATE, page)
        self.assertEqual([(p.get_text(), p.get("lang")) for p in field.find_all("p")],
                         [(str(CITATION), "en")])
        with tempfile.TemporaryDirectory() as temporary:
            candidate = Path(temporary) / "vocabulary.html"
            for mutation in ("missing", "wrong text", "wrong language", "duplicate"):
                with self.subTest(mutation=mutation):
                    soup = BeautifulSoup(html, "html.parser")
                    field = build._metadata_field(soup, PREDICATE, page)
                    if mutation == "missing":
                        field.decompose()
                    elif mutation == "wrong text":
                        field.p.string = str(CITATION).replace("0.1.2", "0.1.1")
                    elif mutation == "wrong language":
                        field.p["lang"] = "fr"
                    else:
                        field.append(BeautifulSoup(str(field.p), "html.parser"))
                    candidate.write_text(str(soup), encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "bibliographicCitation"):
                        build.check_documentation(candidate, VERSION, NEW, history)


if __name__ == "__main__":
    unittest.main()
