# Pre-release example refresh

**Historical record.** The captures, digests, and graph counts below record the pre-#67 refresh executed at `938e014b35ed6775ace08ecbcace0968e758ea60` and published at [`b7e298e49a3ded64f3132b76c22fb96371fab72b`](https://github.com/pedropaulofb/ontouml-directkg/tree/b7e298e49a3ded64f3132b76c22fb96371fab72b/examples). The subsequent post-#67 development captures (executed at `fa0331f6646eb87c826fb7c00f6edb5476a8a99d`) are recorded in [`qualified-data-cardinalities.md`](../qualified-data-cardinalities.md). The [v1.0.0 revalidation](../v1.0.0-example-revalidation/README.md) identifies the current canonical captures. Relative artifact paths below refer to their contents at this historical publication revision.

The captures use [revision `938e014b35ed6775ace08ecbcace0968e758ea60`](https://github.com/pedropaulofb/ontouml-directkg/commit/938e014b35ed6775ace08ecbcace0968e758ea60) of `ontouml-directkg 0.0.0.dev1`. The eleven configurations ran on 14 December 2026. Five completed, two completed with errors and delivered best-effort results, and four aborted as expected. The publication reuses the captured bytes and execution timestamps.

- The [comparative investigation report](comparison-report.md) records the empirical method, before-and-after graphs, diagnostics, provenance checks, and OWL 2 DL profile findings.
- The [artifact inventory](artifact-inventory.json) records canonical paths, exact-byte SHA-256 digests, effective configuration, timestamps, outcomes, and the historical capture associated with each execution.
- The complete introductory [ontology](../../site/examples/files/classes-and-attributes-output.ttl) and [diagnostics](../../site/examples/files/classes-and-attributes-diagnostics.json) accompany the existing [focused illustration](../../site/examples/files/classes-and-attributes.ttl). The complete binary-relation [ontology](../binary-relation-example/output.ttl) and [diagnostics](../binary-relation-example/diagnostics.json) accompany the inline excerpt.
- The four [real-world result packages](../../../examples/README.md) keep their established paths. Five configurations delivered ontologies and sidecars. All nine delivered diagnostics. The diagnostics were byte-identical to their historical captures, so the existing files already match the refreshed executions.

The investigation verified 512 qualified object cardinality restrictions, 40 preserved datatype restrictions, and 316 source descriptions using `dcterms:description`. Each delivered sidecar declares 17 execution-provenance entities. In the six import-enabled ontologies the resolved DKGM v0.1.4 closures each retain 32 profile findings attributable to the vocabulary. The 81-of-131 empirical coverage figure belongs to the [original #36 evaluation](https://github.com/pedropaulofb/ontouml-directkg/blob/f29af98b8c9049061b1c2a6ef35ffe0488625034/documentation/verification/real-world-examples/evaluation-record.md). This refresh reused the same cases without repeating the full coverage audit.

## Reproducing the investigation

Check out the execution revision above in an isolated tree. Install it with `python -m pip install .` in a fresh Python 3.12 virtual environment. The captured execution used Python 3.12.16, RDFlib 7.6.0, and PyYAML 6.0.4. Use new output paths outside the checkout for each command.

- Run the introductory command in [Getting started](https://pedropaulofb.github.io/ontouml-directkg/getting-started/#first-conversion).
- For the primary binary-relation capture, run the command below from the pinned checkout.
- For the nine real-world captures, use the commands in the four [model package READMEs](../../../examples/README.md). Their inputs and configuration switches match the original evaluation.

```bash
output_dir="$(mktemp -d)"
python -m ontouml_directkg \
  documentation/verification/binary-relation-example/input.json \
  --output "$output_dir/output.ttl" \
  --base-iri https://example.org/employment# \
  --provenance none \
  --diagnostics-file "$output_dir/diagnostics.json"
```

Compare raw SHA-256 digests to identify the exact published bytes. Compare Turtle structurally with RDFLib, accounting for blank-node identity and serialization, and compare diagnostics event by event. When comparing sidecars, expect a fresh activity UUID, execution timestamp, and possibly a different SHA-256 digest for reserialized ontology output. Recompute that digest over the newly delivered bytes. The [report](comparison-report.md) specifies how restrictions were paired, how descriptions were traced to their source, and the exact offline DKGM input for profile comparisons.

The [historical binary capture](https://github.com/pedropaulofb/ontouml-directkg/tree/916857900279956abebc956995d8aa3eac2bd8af/documentation/verification/binary-relation-example) and [historical real-world captures](https://github.com/pedropaulofb/ontouml-directkg/tree/f29af98b8c9049061b1c2a6ef35ffe0488625034/examples) remain retrievable at their publication revisions. The introductory comparison uses the dependency-matched historical-revision rerun described in the report. The execution and publication revisions identify different events. Published-version revalidation remains tracked by [#57](https://github.com/pedropaulofb/ontouml-directkg/issues/57).
