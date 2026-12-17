# Published v1.0.0 example revalidation

[Issue #57](https://github.com/pedropaulofb/ontouml-directkg/issues/57) revalidates the existing examples with the published package. The documentation and canonical input baseline was [`9f05780919e6786c0d34f8fa59dc8497abec0a35`](https://github.com/pedropaulofb/ontouml-directkg/commit/9f05780919e6786c0d34f8fa59dc8497abec0a35). The transformation and documentation-structure specifications at that revision govern interpretation and presentation. The [D05 methodology](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7487559510) governs the representative checks and disposition of coverage cases. See the accepted [#27 example](https://github.com/pedropaulofb/ontouml-directkg/issues/27#issuecomment-7486324347), [#36 evaluation](https://github.com/pedropaulofb/ontouml-directkg/issues/36#issuecomment-7549756648), and [#67 cardinality migration](https://github.com/pedropaulofb/ontouml-directkg/issues/67#issuecomment-7715874965).

## Distribution and execution

On 2026-12-17, a clean Python 3.12.16 environment on Linux x86-64 installed the downloaded PyPI `ontouml_directkg-1.0.0-py3-none-any.whl`, 70,420 bytes, SHA-256 `4b286e8fe3729c711fbc32134457cb50472e5d3efb3f981ec857b55ec96f29c1`. Its size and digest match PyPI, the GitHub release asset metadata, and the accepted #16/#17 publication record. The PyPI sdist also matched the published size and digest, recorded in the inventory. The release tag `v1.0.0` points to [`2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5`](https://github.com/pedropaulofb/ontouml-directkg/commit/2ad9933b9cbd98e1e5c520d62635aa41bdf39bc5). [PyPI distribution](https://pypi.org/project/ontouml-directkg/1.0.0/) · [Release PID](https://w3id.org/directkg/releases/v1.0.0) · [#16 distribution acceptance](https://github.com/pedropaulofb/ontouml-directkg/issues/16#issuecomment-7766068140) · [#17 release acceptance](https://github.com/pedropaulofb/ontouml-directkg/issues/17#issuecomment-7766076929)

The CLI reported `1.0.0`. Resolved runtime dependencies were RDFlib 7.6.0, PyYAML 6.0.4, and pyparsing 3.3.4. `pip check` passed. The CLI and the Python guide control ran outside the checkout with user-site imports disabled and source-path environment variables unset. The installed Python module resolved inside the isolated environment.

All seven inputs matched the accepted SHA-256 values, the release source, and both development snapshots. The selected model exports and ROSE metadata also matched the original #36 archive, and the binary-relation input matched the original #27 archive. Each run used its existing source-input shape and accepted options, with separate destinations under a new working directory. The strict input-compatibility limits in the original records still apply, including unverified exporter versions for the four catalog exports. The two intentionally malformed examples exercise the documented default abort and best-effort recovery boundaries. See the [original compatibility assessments](../real-world-examples/evaluation-record.md#2-selected-models-source-verification-licensing-and-input-compatibility).

To reproduce the runs, download and verify the wheel above, install it in a fresh virtual environment with `python -m pip --isolated install --index-url https://pypi.org/simple <verified-wheel>`, and run `python -m pip check` and `ontouml-directkg --version`. For each configuration, copy the files identified as `canonical_source` and `canonical_metadata` in the [inventory](artifact-inventory.json) to their relative command paths in a separate working directory. Create `out/` there and execute the recorded `command` array with the virtual environment active. Use another clean working directory for a repeat. The inventory includes both sets of execution times and digests, the exact PyPI dependency files, effective controls, outputs, and triggering errors. The authoritative captures reside at the recorded canonical paths.

## Observed outcomes

| Example and configuration | Exit | Outcome | Ontology triples | Sidecar triples | ERROR / WARNING / INFO |
| --- | ---: | --- | ---: | ---: | --- |
| Introductory classes and attributes | 0 | completed | 20 | — | 0 / 0 / 2 |
| Ordinary binary relation | 0 | completed | 39 | — | 0 / 0 / 3 |
| ResiliOnt, baseline | 3 | aborted | — | — | 1 / 16 / 56 |
| ResiliOnt, best effort and named inverses | 1 | completed-with-errors | 2,181 | 45 | 1 / 73 / 156 |
| ResiliOnt, allow-missing stereotypes | 3 | aborted | — | — | 1 / 0 / 0 |
| ROSE, baseline | 3 | aborted | — | — | 1 / 29 / 66 |
| ROSE, best effort, informed inverses, IDs, metadata, generated labels | 1 | completed-with-errors | 2,973 | 52 | 1 / 88 / 144 |
| ROSE, require-known stereotypes | 3 | aborted | — | — | 1 / 0 / 0 |
| Person Birth, baseline | 0 | completed | 1,031 | 45 | 0 / 10 / 44 |
| Sex and Gender, baseline | 0 | completed | 4,497 | 45 | 0 / 136 / 243 |
| Sex and Gender, no DKGM import or stereotype-based naming | 0 | completed | 4,497 | 45 | 0 / 148 / 243 |

ResiliOnt reports `UNUSABLE_GENERALIZATION_SET_MEMBERSHIP` on `8hEeYPGGAqAECCpY`; ROSE reports `INVALID_CARDINALITY` on `CHvhne6GAqAC6goV`. Both default runs carry the error and abort. The best-effort runs retain the same errors and deliver the remaining valid graph. ResiliOnt's custom stereotype on `SSNcuYmGAqAECBtq` triggers `UNRECOGNIZED_STEREOTYPE` under allow-missing, and ROSE's missing stereotype on `MN6.ne6GAqAC6glL` triggers `MISSING_STEREOTYPE` under require-known. Each aborted run delivered its complete diagnostics report without an ontology or sidecar. Diagnostic event comparisons included severity, code, message, effect, source references, and generated IRI.

## RDF, provenance, and reproduction

RDFlib parsed all seven ontologies and all five sidecars. A repetition of all eleven CLI runs reproduced the exit codes, outcomes, and complete diagnostic events, along with RDF-isomorphic ontologies. The introductory Python guide control produced an isomorphic 20-triple ontology and the same two diagnostic events. All ten introductory illustration triples are present in the complete ontology. The 28-triple binary-relation excerpt matches the captured projection after excluding the header and generated comments, allowing for blank-node relabeling.

All five sidecars trace the ontology and concrete file to the execution activity, activity time in UTC, software agent and version, and effective configuration. Each contains the 17 declared provenance entities and no `prov:atLocation` or substitute machine-local location. The 11 SHA-256 assertions match the exact bytes of the input JSONs, the additional ROSE metadata, and all five delivered ontologies. Repeat and comparison checks normalized execution UUIDs, timestamps, software version, and output-byte digests after checking the actual values. The repeat sidecars matched the first captures under this normalization.

The [restriction evidence](cardinality-witnesses.csv) records 512 qualified object restrictions and 34 qualified data restrictions, checking the bound datatype, qualifying class or data range, and property typing and range. For anonymous inverses, the forward property domain determines the inverse range. Person Birth has 26 qualified data restrictions. Sex and Gender has four qualified data restrictions in each graph. Three unqualified restrictions in each Sex and Gender graph use source attributes with explicit null typing and no inferred range or qualifier. All 316 emitted source descriptions match source values under `dcterms:description`. The output checks also confirm use-dependent local declarations for the applicable identifier, description, and ROSE metadata annotation properties. The tested cases establish representative mappings within the accepted specification.

### Comparison baselines

- The [original #27 capture](https://github.com/pedropaulofb/ontouml-directkg/tree/916857900279956abebc956995d8aa3eac2bd8af/documentation/verification/binary-relation-example) has 36 triples. Its graph is recovered by reversing the two object-cardinality qualifiers and the local identifier declaration. The three diagnostics match. The original complete introductory output was unavailable in tracked history. Its ten-triple illustration and recorded result are verified here, and the [pre-release comparison](../pre-release-example-refresh/comparison-report.md) records the dependency-matched historical introductory rerun.
- The [original #36 captures](https://github.com/pedropaulofb/ontouml-directkg/tree/f29af98b8c9049061b1c2a6ef35ffe0488625034/examples) have 2,097, 2,868, 972, 4,342, and 4,342 triples. For each delivered ontology, reversing the accepted qualification changes, the local annotation declarations, and the description predicate change produces an isomorphic original graph. The original sidecars match after normalizing execution fields and accounting for the 17 declaration triples. Diagnostics match at the event level. The original artifact hashes were checked against the 21 archived references in the pre-release inventory.
- Reversing only the typed-data qualification changes produces graphs isomorphic to the [pre-#67 refresh](https://github.com/pedropaulofb/ontouml-directkg/tree/b7e298e49a3ded64f3132b76c22fb96371fab72b). All seven domain ontologies are already isomorphic to the [post-#67 captures](https://github.com/pedropaulofb/ontouml-directkg/tree/4567ccd69b4e0e591b9c23023ee79031e06a23fc). Normalized sidecars match both development baselines. All eleven JSON diagnostic files and both control ontologies from the release run match the preceding canonical bytes. The five real-world Turtle files differ in serialization and are paired with sidecars for the exact released-package bytes.

### OWL 2 DL profile checks

The stable DKGM import resolved with `Accept: text/turtle` to version IRI `https://w3id.org/directkg/vocab/dkgm/0.1.5`, SHA-256 `56510626ce6946e30918ebf503d2967df17542257654be1a203dffacb6fbfb3c`, matching the checked-in versioned bytes. OWL API 4.5.29 assessed the asserted graphs and then the six import-enabled closures with the verified bytes mapped locally to their stable import. All six 0.1.5 closures, the import-disabled Sex and Gender graph, and all five separate sidecars returned zero profile findings. Without resolving the import, Sex and Gender baseline reports eight references to `dkgm:componentOf` with undeclared property typing. The other asserted graphs returned zero findings.

The same six import-enabled graphs evaluated against the archived DKGM 0.1.4 bytes each reproduced all 32 vocabulary-only findings. The 0.1.5 vocabulary alone returned zero. These results explain the profile difference without changing the domain graph, stable import IRI, or converter semantics. The [profile inventory](profile-results.json) preserves both import identities and the reported findings. Logical consistency, entailment, and configurations beyond these examples were outside the profile check.

## Version-specific empirical coverage

The [v1.0.0 coverage matrix](coverage-matrix.csv) uses the same 131 D05 case identifiers, four inputs, and nine real-world configurations as #36. Each verified row has a fresh graph or diagnostic witness in the associated released-package capture, supported by the graph and diagnostic comparisons above. The two control examples and the additional cardinality, declaration, and provenance checks provide supplemental evidence outside this denominator.

| Disposition | Cases |
| --- | ---: |
| Verified | 81, comprising 60 baseline and 21 supplementary witnesses |
| Failed | 0 |
| Not exercised | 0 within the selected evaluation plan |
| Unavailable | 50 under the original eligibility and input scope |

H05 verifies the omission and diagnostic required by DK-INS-01–03. In isolated copies of the Sex and Gender baseline input, the published wheel produced an isomorphic graph after removal of declaration `MwLMwjmGAqAEHDlg` and dropped the declaration’s discard warning. With the declaration retained and the categorizer unset on generalization set `KNiBg.mGAqAEHA.y`, the warning persisted and `:Sex rdf:type :Sex_Axis` was absent. The categorizer supplies that classification. Separately, removing all explicit instantiation declarations from each Sex and Gender configuration and the ResiliOnt best-effort configuration left each captured graph isomorphic and removed the corresponding seven or four warnings. These controls support the existing H05 verified disposition and coverage total.

The unavailable rows preserve the original gap rationale. This assignment reused the accepted selection, with no new catalog screening. The 81 verified cases include expected omissions, recovery, and rejected inputs where the actual behavior matched the specification. This count concerns the sampled cases and configurations. No substantive transformation defect was observed in the revalidation.

## Reviewer evidence

- [Artifact inventory](artifact-inventory.json) identifies the release, dependencies, eleven configurations and repetitions, canonical paths, exact digests, artifacts, and diagnostic outcomes.
- [Coverage matrix](coverage-matrix.csv), [restriction witnesses](cardinality-witnesses.csv), and [OWL profile results](profile-results.json) identify the checked observations and their limits.
- The public Examples page, Getting started, Python guide, and canonical package READMEs identify the verified version and retain the established input paths, commands, attribution, and licenses.
- Independent Documentation Reviewer acceptance is pending. [Issue #57](https://github.com/pedropaulofb/ontouml-directkg/issues/57) tracks that decision.
