# Getting started

Install OntoUML DirectKG and transform the downloadable [classes-and-attributes example](examples/index.md#downloadable-pairs).

## Installation status

The package declares **Python 3.12 or later** (`requires-python = ">=3.12"`), with no upper installation bound, and **`1.0.0`** as the release version. Development verification covers Python **3.12, 3.13 and 3.14** on Ubuntu 24.04 x64, Windows Server 2025 x64 and macOS 15 ARM64. Python 3.15 and later and other OS versions or architectures remain unverified. Successful installation depends on dependency and environment compatibility. See [Verified development checks](development/contributing.md#verified-development-checks) for the compatibility evidence and its limits, and the [compatibility test instructions](https://github.com/pedropaulofb/ontouml-directkg/blob/main/tests/README.md#compatibility-testing-in-github-actions) for the workflow.

Activate a virtual environment, then install OntoUML DirectKG from [PyPI](https://w3id.org/directkg/pypi). The unpinned installation lets pip select a release subject to the declared environment and dependency constraints; it does not promise a specific version.

```bash
python -m pip install ontouml-directkg
ontouml-directkg --version
```

To install a published release from source, choose its tag on [GitHub releases](https://github.com/pedropaulofb/ontouml-directkg/releases). Replace `RELEASE_TAG` below with the selected tag, including its `v` prefix. Installing from a development checkout instead of a release tag can select unreleased code.

```bash
git clone https://github.com/pedropaulofb/ontouml-directkg.git
cd ontouml-directkg
git checkout RELEASE_TAG
python -m pip install .
ontouml-directkg --version
```

Check and record the actual installed version using the version command before running the example. Keep the same environment active when moving outside the checkout.

For the inspected revision, the version command prints `0.0.0.dev1`. This was the development snapshot used for the earlier example verification.

A successful example does not establish complete conformance. See [Semantics and limitations](concepts/semantics.md) for the accepted semantic boundaries.

## First conversion

!!! warning "Keep source and output destinations separate"

    Before running a conversion, ensure that the ontology, any automatically derived active provenance sidecar, and any diagnostics export cannot damage your source JSON or supplied metadata file. Choosing safe destinations is your responsibility in the CLI and Python API; unsafe destinations can cause irreversible data loss, including during diagnostics export after abortion. See [Preserve your input files](reference/output.md#preserve-your-input-files).

With the installation environment still active, create or choose a separate working directory outside the repository checkout. Download [classes-and-attributes.json](examples/files/classes-and-attributes.json) and save it in that directory with the filename `classes-and-attributes.json`. Open a terminal in that directory and run the following command using the illustration's documented configuration:

```bash
ontouml-directkg classes-and-attributes.json --output example.ttl --base-iri https://example.org/directkg-example# --iri-strategy id --language pt-BR --provenance none --diagnostics-file example-diagnostics.json
```

The command requires the concrete input file. It writes the ontology as Turtle and explicitly requests a JSON diagnostic report. Provenance is disabled for this example; other conversions default to embedded provenance. The [input requirements](reference/input.md) and [control catalog](reference/controls.md) describe the wider accepted scope and defaults.

## Inspecting the result

The captured results below were produced by OntoUML DirectKG `1.0.0` using the documented configuration. To reproduce them, use the exact version and configuration. Find that version on [GitHub releases](https://github.com/pedropaulofb/ontouml-directkg/releases) and follow the pinned installation instructions in its release notes, or select its published source tag. If you use another version, treat these results as historical evidence rather than a guarantee of matching output.

- The conversion completed with exit code `0` and outcome `completed`.
- `example.ttl` contained **20 triples**. All **10 triples** in the downloadable illustrative excerpt were present.
- Two INFO diagnostics reported preservation of explicit `isAbstract: false` declarations through comments. The requested JSON report retained both events.

Compare your results with the [complete captured ontology](examples/files/classes-and-attributes-output.ttl) and [diagnostics report](examples/files/classes-and-attributes-diagnostics.json). The [focused Turtle illustration](examples/files/classes-and-attributes.ttl) shows the class and attribute mapping. The complete capture also includes the ontology header and generated comments. Turtle formatting, prefix spelling, and statement order may vary.

Use the [Command-line interface](guides/cli.md#exit-codes-and-delivery-failures) to interpret other outcomes and delivery failures. For a verified library call, continue with the [Python library](guides/python.md#conversion-and-configuration); the [generated API reference](reference/api/index.md) describes the actual public objects.
