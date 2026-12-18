# Internal verification records

This directory holds internal documentation verification and empirical evaluation evidence. It is outside the public documentation source tree. The records identify the scope, source and execution revisions, observed results, limitations and review evidence relevant to their respective assignments. They do not establish transformation requirements; the [current transformation specification](../specification/transformation-specification.md) governs those requirements.

## Record index

| Record | Purpose |
| --- | --- |
| [Published v1.0.0 example revalidation](v1.0.0-example-revalidation/README.md) | Published-package execution evidence, artifact inventory, profile checks and version-specific empirical coverage (#57). Consult this record for the released v1.0.0 example results. |
| [Pre-release example refresh](pre-release-example-refresh/README.md) | Intermediate development captures, comparison evidence and historical artifact references. |
| [Ordinary binary-relation example](binary-relation-example/verification-record.md) | Original #27 execution and follow-up verification; historical context for the later refresh and released-package revalidation. |
| [Real-world examples](real-world-examples/evaluation-record.md) | Original #36 model selection, empirical evaluation and coverage methodology; historical execution evidence. |
| [Local annotation-property declarations](annotation-property-declarations.md) | Issue-specific verification guidance for the accepted annotation declaration change (#58). |
| [Qualified object cardinalities](qualified-object-cardinalities.md) | Issue-specific comparison and example verification guidance for the accepted object cardinality change (#59). |
| [Qualified data cardinalities](qualified-data-cardinalities.md) | Issue-specific documentation traceability, comparison guidance and post-implementation example verification for the accepted data cardinality change (#67). |

Use the revision and execution context recorded in each document. Do not treat earlier results as observations of a later release or assume that a guidance record establishes a completed verification.

## Related resources and maintenance

- [Public Examples page](../site/examples/index.md): user-facing illustrations, downloadable examples and links to the real-world packages.
- [Real-world example packages](../../examples/README.md): canonical model inputs, delivered artifacts, reproduction instructions and license information.
- [Documentation structure specification](../specification/documentation-structure.md): placement, evidence ownership and public/internal documentation boundaries.

When a distinct verification record is added, link to its entry point here and briefly identify its scope. Keep detailed evidence, exact revisions, matrices and artifact inventories in their owning records rather than duplicating them in this index. Preserve historical evidence and distinguish it from later execution results.
