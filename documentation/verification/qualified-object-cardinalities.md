# Verification guidance for qualified object cardinalities

See the [pre-release refresh record](pre-release-example-refresh/README.md) for the paired comparison of the eleven existing example configurations.

This record covers documentation evidence for the accepted [qualified object cardinality migration](https://github.com/pedropaulofb/ontouml-directkg/issues/59). The [transformation specification](../specification/transformation-specification.md) governs the expected graph under DK-GEN-03, DK-ATT-03–04, DK-REL-07, DK-REL-09–12, and §15.

## Baselines and candidate captures

- Preserve the original [ordinary binary-relation verification record](binary-relation-example/verification-record.md), including its input, captured graph, diagnostics, and execution evidence. Reuse its documented configuration to check the qualified excerpt, including the named inverse and its anonymous-inverse variant.
- Preserve the [real-world evaluation record](real-world-examples/evaluation-record.md) and its nine recorded executions. Rerun the affected configurations against the integrated converter in separate output directories. Include the completed and aborted cases so that the recorded delivery boundaries can be compared.
- Capture the exact candidate revision, reported version, runtime dependencies, input identities, effective configuration, and resolved DKGM resources. Record the observed exit code, outcome, and diagnostics for each run. Retain the actual Turtle and provenance artifacts where eligible. Check recorded input and output digests against the corresponding bytes and confirm that the candidate did not overwrite the historical artifacts or source files.
- Keep candidate evidence distinct from the original captures and from verification of an installed published release under [#57](https://github.com/pedropaulofb/ontouml-directkg/issues/57). The changed public excerpts are specification illustrations until verified against actual qualified converter output.

## Compare the graphs

For each delivered object restriction, verify the holder, property expression, bound, and literal datatype against the baseline. Verify the qualified predicate and exactly one `owl:onClass` that identifies the resolved target, inverse-facing source, or attribute value class. Include exact zero, and distinguish named inverse properties from anonymous inverse expressions. Check that data restrictions, domain and range axioms, and unrelated graph content are preserved. Compare RDF with blank-node relabeling and keep execution-specific provenance separate from the domain comparison. When the integrated candidate also includes local annotation-property declarations under #58, account for those triples separately from the cardinality changes. [Annotation declaration verification](annotation-property-declarations.md)

Check chain-mode omission and retention using the same affected expressions as before, including inverse and hierarchy propagation. Compare omission diagnostics and confirm cleanup of unused anonymous inverse expressions. Compare paired OWL 2 DL findings with explicitly resolved imports. The acceptance criterion is no migration-induced violations. Existing profile findings tracked in [#58](https://github.com/pedropaulofb/ontouml-directkg/issues/58) remain separate. Use the independent test and implementation evidence for reasoner checks of entailment, satisfiability, consistency, and equality.
