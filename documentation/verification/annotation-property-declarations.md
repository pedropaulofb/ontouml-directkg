# Verification guidance for local annotation-property declarations

This guidance covers [#58, Problem A](https://github.com/pedropaulofb/ontouml-directkg/issues/58) and [DK-GEN-11](../specification/transformation-specification.md). Record the baseline and candidate revisions, input and metadata bytes, effective controls, tool versions, and any resolved vocabulary artifacts.

## RDF graph comparison

- Compare the generated ontology through the CLI and Python API. For each eligible predicate actually used for a local annotation, check for one compatible declaration in the ontology or the declaration guaranteed under the selected import contract. Cover `dcterms:identifier` and the seven descriptive metadata predicates, using literal and IRI values and cases with repeated values or subjects.
- Check suppression under `id` and identifier opt-out, absent or rejected metadata, OWL built-ins, and pre-existing compatible declarations. Where object or data property typing prevents the new declaration, verify that the annotation and logical property mapping both remain. Check that the existing diagnostics and delivery outcomes are preserved.
- Compare the ontology and any separate provenance artifact in their respective scopes. With provenance enabled, account for execution-specific identifiers, times, and the sidecar digest of the final ontology bytes. Embedded execution-record statements and annotations from imports alone do not trigger the local rule. Preserve the existing DKGM behavior in each delivery mode.

## Profile comparison and example evidence

Run paired OWL 2 DL checks separately from the asserted RDF comparison. In `import` mode, explicitly map the stable DKGM import to the same pinned artifact for both graphs and inspect that artifact independently to attribute residual findings. Check embedded provenance and a separately delivered sidecar in their respective graphs. Record findings by origin and distinguish affected property IRIs from counts of reported uses. The check addresses local annotation typing. Other profile findings, including #58 Problem B, remain separate.

Treat the revised metadata and employment Turtle blocks as specification illustrations. Preserve the original [ordinary binary-relation artifacts](binary-relation-example/verification-record.md) and [real-world evaluation artifacts](real-world-examples/evaluation-record.md). For the later development captures and paired findings, see the [pre-release refresh record](pre-release-example-refresh/README.md). Published-version verification is tracked under [#57](https://github.com/pedropaulofb/ontouml-directkg/issues/57).
