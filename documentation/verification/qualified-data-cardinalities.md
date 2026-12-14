# Verification guidance for qualified data cardinalities

This internal record tracks documentation traceability and post-implementation example verification for the accepted [qualified data cardinality migration](https://github.com/pedropaulofb/ontouml-directkg/issues/67). The authoritative normative baseline is [`transformation-specification.md`](../specification/transformation-specification.md) registered at commit [`3f84d416b9332a4a0877a418498258aa09f3dbe7`](https://github.com/pedropaulofb/ontouml-directkg/commit/3f84d416b9332a4a0877a418498258aa09f3dbe7) (`DK-GEN-03`, `DK-ATT-03`, `DK-DAT-03`–`04`, `DK-REL-01`, `DK-REL-10`–`12`, and `§15`).

## Structure-specification baseline note

[`documentation-structure.md`](../specification/documentation-structure.md) currently records its adopted normative baseline at `[N3]` (`f115dbe04ace1bb5e9d550886fb564e52c234a4f`, Consolidated 2026-12-08, prior to `#59` and `#67`). Its §6.3 P10 and §7.2 summaries therefore still refer to unqualified cardinality forms and do not yet index the `#59`/`#67` documentation obligation in §7.1. Consistent with §1 of `documentation-structure.md`, `transformation-specification.md` governs transformation semantics and explicit documentation obligations while `documentation-structure.md` governs approved page destinations (`mapping/attributes-and-datatypes.md`, `mapping/relations.md`, `reference/output.md`, `reference/controls.md`, `examples/index.md`, and canonical `examples/` packages) and DC01–DC11 conventions without modifying either specification document during this assignment.

## Pre-implementation documentation state vs. post-implementation capture refresh

At the registration commit `3f84d416b9332a4a0877a418498258aa09f3dbe7`, `src/ontouml_directkg/multiplicity.py` still emits unqualified data cardinality restrictions (`owl:cardinality`, `owl:minCardinality`, `owl:maxCardinality`). Therefore:

- Inline specification illustrations in `mapping/attributes-and-datatypes.md` and `mapping/relations.md`, and the SPARQL migration query in `reference/output.md`, document the accepted v1.0.0 mapping and are explicitly labeled as specification illustrations rather than captured converter outputs.
- All committed `0.0.0.dev1` captured artifacts under `examples/`, `documentation/site/examples/files/`, and `documentation/verification/`—including the [pre-release example refresh](pre-release-example-refresh/README.md) from `938e014b35ed6775ace08ecbcace0968e758ea60`, the [binary-relation verification record](binary-relation-example/verification-record.md), and the [original #36 evaluation record](real-world-examples/evaluation-record.md)—are preserved unchanged.
- Public notes on `examples/index.md`, `examples/barcelos2026person-birth/README.md`, and `examples/barcelos2026sex-and-gender/README.md` distinguish the captured `0.0.0.dev1` outputs from the accepted v1.0.0 mapping.

## Candidate regeneration and graph-comparison checklist

After `#67` is implemented and independently accepted, refresh the affected current example captures against the integrated candidate in separate output directories (preserving all canonical inputs and historical captures in Git history) and verify:

1. **Person Birth (`examples/barcelos2026person-birth/baseline`):**
   - All **26** primitive-valued attribute restrictions (15 `xsd:string` and 11 `xsd:int`; 12 exact `1` and 14 bounded `0..1`) convert from `owl:cardinality` / `owl:maxCardinality` to `owl:qualifiedCardinality` / `owl:maxQualifiedCardinality`, each with exactly one `owl:onDataRange` equal to the property's retained global `rdfs:range` and no `owl:onClass` (+26 triples in the domain ontology: 1,005 → 1,031 triples, all else equal).
   - All 31 qualified object restrictions (including seven class-valued attribute restrictions), domains, ranges, annotations, and diagnostics (`0 / 10 / 44`) remain unchanged.
2. **Sex and Gender (`examples/barcelos2026sex-and-gender/baseline` and `no-dkgm-no-stereotype-naming`):**
   - In each of the two executions, the **4** primitive-valued attribute restrictions (`:birth_city_or_location` `xsd:string`, `:birth_country` `xsd:string`, `:birth_year` `xsd:int`, `:current_age` `xsd:int`) convert from `owl:cardinality` to `owl:qualifiedCardinality` with matching `owl:onDataRange` and no `owl:onClass` (+4 triples per ontology: 4,493 → 4,497 triples, all else equal).
   - The **3** untyped (`propertyType: null`) attribute restrictions (`:birth_date`, `:birth_date_time`, `:birth_place_address`) retain unqualified `owl:cardinality` with neither `rdfs:range` nor `owl:onDataRange` nor `owl:onClass`.
   - All 149 qualified object restrictions, `dcterms:description` annotations, and diagnostics remain unchanged.
3. **Unaffected examples:**
   - Confirm that the introductory classes-and-attributes example, the inline binary-relation example, ResiliOnt (`examples/barcelos2024resiliont/`), and ROSE (`examples/oliveira2022rose/`) contain zero datatype cardinality restrictions and retain isomorphic domain graphs and unchanged diagnostics.
4. **Provenance, digests, and profiles:**
   - Recompute and verify SHA-256 digests in regenerated sidecars over the final serialized ontology bytes, keep execution-specific provenance separate from domain-graph comparison (with blank-node relabeling), and compare paired OWL 2 DL profile findings with pinned DKGM imports (confirming zero migration-induced violations; existing DKGM v0.1.4 findings remain separate).
5. **Published-release revalidation:**
   - Keep [#57](https://github.com/pedropaulofb/ontouml-directkg/issues/57) open for independent revalidation against the installed published `ontouml-directkg==1.0.0` package after release publication under [#16](https://github.com/pedropaulofb/ontouml-directkg/issues/16) and [#17](https://github.com/pedropaulofb/ontouml-directkg/issues/17).
