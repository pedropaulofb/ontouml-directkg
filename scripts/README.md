# Software release tooling

This directory contains maintainer tools for the coordinated Python package and GitHub software release. They are separate from the converter's public CLI and Python API, and from [DKGM vocabulary maintenance](../vocabulary/README.md).

## Tools and responsibilities

| File | Responsibility |
| --- | --- |
| [`release_metadata.py`](release_metadata.py) | Validate release-source metadata and, when explicitly authorized, synchronize designated version-related fields. |
| [`release_verify.py`](release_verify.py) | Build and verify a wheel and source distribution in isolation and produce the verified release bundle outside the checkout. |
| [`release_publish.py`](release_publish.py) | Check release gates, plan publication, verify published artifacts and coordinate GitHub Release publication or recovery. |
| [`requirements-release.txt`](requirements-release.txt) | Dependencies for release tooling, installed in a separate Python environment rather than added to the converter's runtime requirements. |

For local use, consult each script's module documentation and command-line help for its supported operations and arguments. The [release-tooling regression tests](../tests/README.md#run-from-the-repository-root) document isolated dependency setup and offline and end-to-end testing.

## Release boundaries

Metadata validation is read-only; metadata synchronization changes designated source files and requires an authorized preparation decision. Distribution verification builds and checks artifacts without publishing them or modifying the maintained checkout. The publication tool includes checks and planning as well as operations that can create or complete a release. Local validation or a successful build does not authorize publication.

Use the [software release workflow](../.github/workflows/publish-release.yml) for the approved release and recovery process, including its exact source, tag, artifact and publication checks. The workflow and script implementations remain the sources for operational details; [release notes](../.github/release-notes/) are kept separately. Publication requires explicit owner authorization of the release version and readiness. Do not modify a tagged source or replace published assets.

See the [coordinated release automation assignment (#16)](https://github.com/pedropaulofb/ontouml-directkg/issues/16), [first release assignment (#17)](https://github.com/pedropaulofb/ontouml-directkg/issues/17) and [release-tooling CI workflow](../.github/workflows/test-release-tooling.yml) for the accepted controls and regression checks.
