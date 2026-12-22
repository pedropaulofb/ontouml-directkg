# Why DirectKG?

An OntoUML model captures how you understand a domain. When you need to use that knowledge in a graph or share it with another team, DirectKG gives you a way to turn a supported model into a separate RDF/OWL ontology with familiar domain classes and properties.

## The story behind DirectKG

The idea goes back to 2013, when [Pedro Paulo Favato Barcelos](index.md#authorship-and-independence) developed an [OntoUML-to-OWL transformation](https://ceur-ws.org/Vol-1041/ontobras-2013_paper44.pdf) as part of his research. The transformation was available in the Ontology Lightweight Editor (OLED). More than a decade later, people were still using it after OLED was no longer maintained. That continued use helped motivate DirectKG, a new, independent transformation inspired by the earlier work.

OntoUML builds on UML and lets modelers make precise distinctions about a domain. In industry and applied ontology engineering projects, the author found that a more elaborate graph could make familiar domain concepts harder to find and use. Sometimes the task called for a graph where the team could quickly recognize the classes and relationships they already worked with in the model.

[gUFO](https://nemo-ufes.github.io/gufo/overview.html) offers vocabulary for grounding domain ontologies in the Unified Foundational Ontology (UFO). A gUFO-based representation is valuable when an application needs those ontological distinctions. DirectKG serves a different need by organizing the graph around familiar domain concepts and relationships. Which approach fits depends on what the application needs to represent and reason about; see [DirectKG and gUFO](directkg-and-gufo.md) for a detailed comparison, examples, and selection guidance.

## The ideas behind the transformation

DirectKG aims to retain as much of the model's semantics as reasonably possible within its transformation scope while keeping the result simple enough to recognize and use. Domain classes, their hierarchies, and the properties that connect them give the graph its structure. The shape of the JSON export and the modeling language's own classes serve different purposes. The graph retains supported constraints, including applicable cardinalities. OntoUML stereotypes can guide how DirectKG maps an element even where they have no direct representation in the result.

Think of a model with a person, an organization, and a relation that says the person works for the organization. DirectKG maps the two classes to `Person` and `Organization` and the relation to the object property `worksFor`. The [binary relation example](examples/index.md#ordinary-binary-relation) shows how the graph expresses the cardinalities in both directions.

That balance between simplicity and preservation is a design choice for DirectKG's intended uses. Some source details carry over only in part or as annotations, and some are intentionally omitted. See [Semantics and limitations](concepts/semantics.md) for what carries over and how to interpret it.

For a more detailed account of the design rationale, transformation rules, evaluation and limitations of selected software releases, consult the available [technical reports](https://w3id.org/directkg/reports/).

## Designed for different needs

Some applications use ontologies to organize and connect knowledge. Others also rely on automated inference. You can tailor the domain representation to these needs by choosing, for example, whether to generate named inverse properties or eligible material property chains. The [transformation controls](reference/controls.md) describe how these choices affect the available properties and axioms.

One design goal was to make it possible to produce an OWL 2 DL ontology from a suitable source model with an appropriate configuration. Other configurations can serve applications that have no OWL 2 DL requirement. If your application relies on that profile, check the resulting ontology together with the axioms from its imports. A successful conversion leaves profile conformance unverified. See the [OWL 2 DL compatibility guidance](reference/output.md#owl-2-dl-compatibility-guidance) for settings to consider and limitations to check.

Computational efficiency fell outside the direct design goals. Reasoning performance depends on the resulting ontology, the data, and the tools you use.

## Designed with FAIRness in mind

DirectKG was designed to help people make ontologies easier to find, access, integrate, and reuse. It uses established Semantic Web standards such as RDF, OWL, and Turtle and reuses terms from established vocabularies. You can configure [identifiers for the ontology and its entities](reference/identifiers.md) and supply an [ontology version IRI](reference/output.md#optional-ontology-version-iri) to distinguish a particular version.

[Descriptive metadata and transformation provenance](guides/metadata-and-provenance.md) help others understand where the ontology came from. You can supply attribution and licensing information, carry over supported [multilingual labels and descriptions](reference/text.md), and record transformation details and SHA-256 checksums for applicable artifacts.

These features support the [FAIR principles](https://www.gofair.foundation/fair-principles) and [W3C Data on the Web Best Practices](https://www.w3.org/TR/dwbp/). How findable, accessible, interoperable, and reusable an ontology ultimately is also depends on how you configure, publish, and maintain it.

## Who is DirectKG for?

OntoUML modelers can give other teams a machine-readable representation of a model, and ontology engineers can use the generated ontology as a starting point for further development. Knowledge engineers can use it to represent domain knowledge in a knowledge-based system. Knowledge graph developers can use its classes and properties to organize data, while developers of ontology-based intelligent applications can use it as a semantic foundation for their applications.

Data and software engineers can bring ontology generation into their workflows. Domain experts can review a representation that still uses familiar concepts. Researchers and educators can use the transformation to explore and explain the connection between conceptual models and Semantic Web technologies.

These roles can overlap. In each case, DirectKG produces a separate RDF/OWL artifact and leaves the source conceptual model unchanged.

## What can you use DirectKG for?

- **Ontology generation.** Turn an existing OntoUML model into an RDF/OWL ontology and reuse the supported classes and properties from the model.
- **Knowledge graph development.** Use the generated ontology to define the vocabulary for domain data that you supply separately.
- **Semantic interoperability.** Use shared domain concepts and relationships when you map and integrate data from different sources.
- **Automated reasoning.** Apply a compatible reasoner to the generated ontology and associated data to derive inferences.
- **Ontology prototyping.** Regenerate the ontology as a conceptual model evolves to explore how its representation changes.
- **Automated transformation workflows.** Run conversions from scripts or pipelines through the CLI or Python library.
- **FAIR-oriented ontology publication.** Prepare an ontology with identifiers, metadata, and provenance for later publication and reuse.
- **Teaching and research.** Use paired source and output examples to explore how OntoUML constructs are represented in RDF and OWL.

[Getting started](getting-started.md) walks you through a conversion with a downloadable model. [Examples](examples/index.md) shows what DirectKG generates from small models and links to captured results from real-world models.
