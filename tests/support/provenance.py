"""Asserted OWL declaration inventory shared by provenance tests."""

from rdflib import Namespace
from rdflib.namespace import DCTERMS, OWL, PROV, RDF, RDFS

SCHEMA = Namespace('https://schema.org/')
SPDX = Namespace('http://spdx.org/rdf/terms#')

PROVENANCE_DECLARATIONS = frozenset(
    (entity, RDF.type, kind)
    for kind, entities in (
        (OWL.Class, (PROV.Activity, PROV.Entity, PROV.SoftwareAgent, SCHEMA.SoftwareApplication, SPDX.Checksum)),
        (OWL.ObjectProperty, (PROV.used, PROV.wasAssociatedWith, PROV.wasGeneratedBy, SPDX.checksum, SPDX.algorithm)),
        (OWL.DatatypeProperty, (PROV.endedAtTime, PROV.value, SCHEMA.name, SCHEMA.softwareVersion,
                                DCTERMS.format, SPDX.checksumValue)),
    )
    for entity in entities
)
OUTPUT_DECLARATION = (DCTERMS.isFormatOf, RDF.type, OWL.ObjectProperty)


def entity_declarations(graph):
    """Read explicit OWL entity declarations without inferring any types."""
    kinds = {OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty,
             OWL.NamedIndividual, RDFS.Datatype}
    return {(entity, RDF.type, kind) for entity, kind in graph.subject_objects(RDF.type) if kind in kinds}
