# Mereology and DKGM

OntoUML DirectKG maps supported part–whole relations to source-specific properties and links them to the DirectKG Mereology Vocabulary (DKGM Vocabulary). The selected delivery mode determines which vocabulary axioms are available. See [Persistent identifiers and redirects](../reference/persistent-identifiers.md) for registered vocabulary URLs.

## Import and vocabulary identity

The published DirectKG mereology vocabulary is authoritative for the four generic properties and three accepted chains. The same vocabulary and term IRIs apply in all three delivery modes.

The specification fixes `U = https://w3id.org/directkg/vocab/dkgm` as the stable ontology URI representing the vocabulary's latest version. `U` has no fragment component; append `#` for the property namespace `https://w3id.org/directkg/vocab/dkgm#`:

| Resource | Identity pattern |
| --- | --- |
| Vocabulary ontology and target in `import` mode | `U` |
| Generic properties | `U#memberOf`, `U#subCollectionOf`, `U#subQuantityOf`, `U#componentOf` |

In `import` mode, use the stable `U` without the namespace's appended `#` or a property name. A generated import uses this IRI regardless of the version or document address reached by a redirect. DKGM version IRIs use `U/X.Y.Z`. A [caller-supplied version IRI for the generated ontology](../reference/output.md#optional-ontology-version-iri) is independent of vocabulary delivery.

The generated ontology must retain an identity distinct from `U`: DirectKG rejects a derived ontology IRI exactly equal to `U` before conversion in every vocabulary mode, even when no covered relation is mapped. This does not reserve other namespaces or change vocabulary identifiers and source-specific bridges. See [Exact DKGM ontology identity restriction](../reference/identifiers.md#exact-dkgm-ontology-identity-restriction).

Resolving an unchanged generated ontology's import against a later vocabulary version can bring in changed imported axioms. Its import alone therefore does not record which version was current at conversion time.

### Canonical vocabulary and import

The [repository Turtle artifact](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/latest/dkgm-vocabulary.ttl) declares ontology URI `https://w3id.org/directkg/vocab/dkgm` and namespace `https://w3id.org/directkg/vocab/dkgm#`. This partial **specification illustration** shows the ontology declaration and import in default `import` mode for entity base `https://example.org/model#`.

```turtle
@prefix owl: <http://www.w3.org/2002/07/owl#> .
<https://example.org/model> a owl:Ontology ;
    owl:imports <https://w3id.org/directkg/vocab/dkgm> .
```

Cite the specific DKGM version used, independently of the converter software. The [version 0.1.4 vocabulary documentation](https://w3id.org/directkg/vocab/dkgm/0.1.4/docs) presents its bibliographic citation after publication, and the [vocabulary README](https://github.com/pedropaulofb/ontouml-directkg/blob/main/vocabulary/README.md#citing-dkgm) provides citation guidance.

The core vocabulary remains independent of gUFO. It neither imports gUFO nor adds equivalence, subproperty, or other alignment axioms between these generic terms and gUFO as part of this mapping. The generic terms are vocabulary resources, not JSON/metamodel mirrors or source-specific properties with a particular model's class domains/ranges.

### Vocabulary delivery modes

The specified CLI control is `--dkgm-vocabulary {import,embed,none}`. Python requires an equivalent control with the same choices, default and graph effects. See [Configuration options](../reference/controls.md#established-controls).

| Mode | Vocabulary contribution to the generated ontology |
| --- | --- |
| `import` (default) | Import the complete vocabulary at the stable `U`, even when no covered relation is mapped. All four generic object-property declarations and all three ordered chains come from the import closure. The generated graph omits local copies and the import always refers to the complete vocabulary. |
| `embed` | Supply the complete fixed core locally without network retrieval, even when no covered relation is mapped. The core consists of the four generic `owl:ObjectProperty` declarations and the three chains with their ordered RDF lists. Omit the DKGM import, the vocabulary's own ontology header, ontology annotations and term annotations. |
| `none` | Omit the DKGM import and generic chains. Add a local `owl:ObjectProperty` declaration for each generic property targeted by a bridge actually emitted. A graph without such a bridge receives no generic declarations. |

The embedded core uses the axioms from [DKGM Vocabulary 0.1.1](https://w3id.org/directkg/vocab/dkgm/0.1.1), with version IRI `https://w3id.org/directkg/vocab/dkgm/0.1.1`. Use `embed` to include the core without resolving an import. The generated ontology retains its own header and applicable mappings.

In `none`, consumers who need the generic entailments must supply the chain axioms or equivalent rules to their reasoner. An emitted bridge to `dkgm:memberOf`, `dkgm:subCollectionOf` or `dkgm:subQuantityOf` triggers a **nonfatal WARNING under every input policy, including `strict`**. The warning explains the absent chains and the need to supply them for those entailments. A `componentOf`-only graph gets its local declaration without this warning. With no emitted bridge, this warning does not apply. See [Diagnostics and recovery](../reference/diagnostics.md#structural-failures-sets-and-connectors) for the condition and reporting rules.

The default preserves the established domain axioms, stable import and diagnostic behavior. Enabled provenance records the effective vocabulary mode, including default `import`, so the configuration YAML can differ on a default run. [Effective configuration record](../guides/metadata-and-provenance.md#required-provenance-representation)

## Source-specific properties

In every vocabulary mode, an eligible ordinary class-to-class relation carrying one of the recognized stereotypes retains its distinct primary object property and gains the corresponding direct bridge:

| Source stereotype | Generic superproperty of the primary property |
| --- | --- |
| `memberOf` | `dkgm:memberOf` |
| `subCollectionOf` | `dkgm:subCollectionOf` |
| `subQuantityOf` | `dkgm:subQuantityOf` |
| `componentOf` | `dkgm:componentOf` |

Here `dkgm:` is the **`U#` namespace**, `https://w3id.org/directkg/vocab/dkgm#`. The bridge is `Primary rdfs:subPropertyOf Generic`, not replacement or merging of source relations. Each covered primary property is also explicitly an `owl:AsymmetricProperty`. Asymmetry entails irreflexivity, so no separate irreflexivity declaration is required. Do not additionally declare its generated named inverse asymmetric solely from this stereotype; the inverse relationship already entails the corresponding consequence. An ordinary relation carrying `memberOf`, `subCollectionOf`, `subQuantityOf`, or `componentOf` whose target resolves to a supported primitive `datatype` is rejected with a structural **ERROR** because this object-property-only mapping cannot be satisfied by an `owl:DatatypeProperty` ([Datatype-valued relations](relations.md#datatype-valued-relations-and-compatibility)).

!!! warning "Source orientation is retained even when unintended"

    The recognized stereotype alone selects the bridge. Use the already established **primary direction**, even when it fails to express the author's intended part–whole orientation. Do not use `aggregationKind` to determine eligibility/direction, repair or reverse the relation, substitute a named/anonymous inverse, or create an inverse solely for the bridge. Source-specific naming, identity, domains/ranges, inverses, multiplicities, and generalizations retain their independently applicable mappings.

`isExtensional` adds no mereological logical axioms beyond its [comment mapping](classes.md#class-declarations-preserved-as-comments). Read-only and aggregation declarations retain their [comment mappings](property-features.md#read-only-and-aggregation-comments). The separate [lexical naming use of a unique aggregation marker](relations.md#structural-evidence-for-semantic-naming) changes neither this bridge's eligibility nor its direction.

## Generic chains and direction

The reusable vocabulary defines the following **ordered compositions**. A reasoner can obtain them through the import closure in `import` or the local core in `embed`. In `none`, they require consumer-supplied axioms or equivalent rules.

| Chain body, first step then second | Generic conclusion |
| --- | --- |
| `subCollectionOf`, `subCollectionOf` | `subCollectionOf` |
| `subQuantityOf`, `subQuantityOf` | `subQuantityOf` |
| `memberOf`, `subCollectionOf` | `memberOf` |

There is no generic `componentOf` transitivity or `componentOf` chain solely from the stereotype. None of the four generic properties is asymmetric by default, and no additional generic asymmetric superproperty is introduced.

In a symbolic semantic illustration, distinct source properties `r1` and `r2` both specialize `dkgm:subQuantityOf`. With the generic chain available to the reasoner, `a r1 b` and `b r2 c` entail `a dkgm:subQuantityOf c`. Those facts alone do **not** entail `a r1 c` or `a r2 c`.

Do not construct arbitrary source-specific chains merely because their stereotypes appear compatible, or materialize source-specific assertions solely for these generic consequences. A wrongly oriented source relation can therefore produce unintended generic consequences; DirectKG does not validate or fix that orientation.

### Simplicity and controls

In an axiom closure containing the accepted generic chains (`import` or `embed`), `dkgm:memberOf`, `dkgm:subCollectionOf`, and `dkgm:subQuantityOf` are non-simple because they are chain conclusions. By contrast, `dkgm:componentOf` has no generic chain or transitivity axiom in the accepted core.

Distinguish two different property-hierarchy situations for a source-specific mereological property:

- **Being beneath a non-simple generic property:** A source-specific subproperty does **not** become non-simple merely by having an `rdfs:subPropertyOf` bridge to a non-simple generic DKGM property. Non-simplicity does not propagate downwards, so ordinary mereological bridges alone do not conflict with source-specific `owl:AsymmetricProperty` declarations or cardinality restrictions.
- **Becoming non-simple itself through upward or inverse propagation:** A source-specific mereological property *does* become non-simple if an emitted property chain concludes in it or in one of its subproperties or inverses.

For example, the following **schematic OWL illustration** shows how generated axioms can interact when a material relation with an emitted property chain specializes a source-specific `componentOf` relation. This partial Turtle fragment assumes standard `:`, `owl:`, `rdfs:`, and `dkgm:` prefix bindings; it is an illustration of generated OWL axiom interaction—**not** an endorsed OntoUML modeling pattern and **not** captured converter output (DirectKG transforms structurally processable source generalizations without acting as an OntoUML semantic validator):

```turtle
:materialRelation a owl:ObjectProperty ;
  rdfs:subPropertyOf :specificComponentOf ;
  owl:propertyChainAxiom ( :propertyA :propertyB ) .

:specificComponentOf a owl:ObjectProperty, owl:AsymmetricProperty ;
  rdfs:subPropertyOf dkgm:componentOf .
```

In this interaction:

- The emitted material chain makes `:materialRelation` non-simple (whereas properties used only in the chain body, `:propertyA` and `:propertyB`, do not become non-simple from body participation alone).
- The `rdfs:subPropertyOf` link propagates non-simplicity upwards, making `:specificComponentOf` non-simple as well.
- OWL 2 DL requires simple object property expressions for `owl:AsymmetricProperty` axioms ([OWL 2 Structural Specification §11](https://www.w3.org/TR/owl2-syntax/#Global_Restrictions_on_Axioms_in_OWL_2_DL)).
- DirectKG intentionally retains source-specific mereological primary-property asymmetry to preserve that established semantic commitment (prohibiting reciprocal and reflexive links on the property, subject to applicable semantics).
- Because source-specific mereological asymmetry is outside both [targeted material-chain omission](derivations-and-chains.md#targeted-constraint-treatment) (which covers only affected cardinality restrictions and relation-generalization-set disjointness) and the [five-addition per-axiom compatibility gate](relations.md#compatibility-of-each-addition), this axiom combination violates an OWL 2 DL global restriction in **both** material-chain-generating modes, including `omit-conflicting-constraints`.

The `--dkgm-vocabulary` and `--material-property-chains` controls are independent. Selecting a chain-generating mode creates this conflict only when an eligible source pattern actually emits a material chain whose non-simplicity propagates to a covered mereological property. Selecting `--material-property-chains none` disables only material chains, leaving DKGM delivery and source-specific mereological mappings unchanged. Conversely, selecting `--dkgm-vocabulary none` omits the DKGM import and generic chains while retaining source-specific bridges and primary-property asymmetry, so it does **not** independently resolve a non-simple mereological property caused by an emitted material chain and source-specific hierarchy. In the illustration above, `dkgm:componentOf` has no generic chain in the accepted core; non-simplicity comes from the emitted material chain below `:specificComponentOf`.

Available mitigations involve different semantic trade-offs:

- **Disable material chains (`--material-property-chains none`):** Avoids the material-chain cause of non-simplicity while retaining mereological asymmetry and other constraints, at the cost of losing material-chain entailments.
- **Review or revise the source model:** If the specialization or hierarchy relationship creating the propagation path is unintended, revising that source relationship removes the conflict while retaining both the material chain and mereological asymmetry.
- **Retain both axioms:** Preserves both the material-chain entailments and the mereological asymmetry's prohibition against reciprocal and reflexive links (subject to applicable semantics), while leaving the ontology outside OWL 2 DL.

Falling outside OWL 2 DL means an OWL 2 DL profile checker or DL-only reasoner may reject the ontology or disregard unsupported axioms. It does **not**, by itself, establish RDF invalidity, logical ontology inconsistency, class unsatisfiability, or undecidability of a particular reasoning task, nor does DirectKG select a fallback reasoning regime. The [per-axiom compatibility gate](relations.md#compatibility-of-each-addition) accounts for the selected vocabulary mode for its five covered additions, and the [OWL profile conformance contract](../reference/output.md#owl-profile-conformance) and [Known OWL 2 DL compatibility risks](../reference/output.md#known-incompatibilities) describe closure-level assessment across all modes.
