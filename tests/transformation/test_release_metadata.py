"""Permanent regression tests for scripts/release_metadata.py (REL-02 / #16).

Covers WP04 metadata authority synchronization, development and release-candidate
validation, synchronization idempotence, preservation of historical and DKGM
metadata, CFF 1.2.0 schema/version/PID consistency, F1 maturity-badge and F2
PID-inventory regressions, publication-badge acceptance, fail-closed
zero-mutation rejections, and protection against modifying tagged releases.

All tests execute against disposable copies in pytest-managed temporary
directories and never mutate maintained repository metadata, create public tags,
or perform network publication.

Release-tooling dependencies (scripts/requirements-release.txt) remain isolated
from converter runtime and development-test dependencies (pyproject.toml and
tests/requirements.txt). When those isolated dependencies are absent—such as in
the converter-only nine-job compatibility matrix—this module collects all node
IDs deterministically and skips execution cleanly without affecting converter
tests.
"""

from __future__ import annotations

import hashlib
import importlib.util
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tomllib

import pytest
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import PROV

from tests.support.data import fixture_path


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "scripts" / "release_metadata.py"
ROUTES_FIXTURE_KEY = "release_metadata/registered_w3id_routes"
ROUTES_FIXTURE_NAME = "w3id_directkg.htaccess"
CORE_MODEL_KEY = "shared/core_model"
CORE_MODEL_NAME = "input.json"

SCHEMA = Namespace("https://schema.org/")

_RELEASE_DEP_MODULES = ("cffconvert", "jsonschema", "packaging", "ruamel.yaml")


def _missing_release_deps() -> tuple[str, ...]:
    missing: list[str] = []
    for mod in _RELEASE_DEP_MODULES:
        try:
            spec = importlib.util.find_spec(mod)
        except ModuleNotFoundError:
            spec = None
        if spec is None:
            missing.append(mod)
    return tuple(missing)


_MISSING_RELEASE_DEPS = _missing_release_deps()

pytestmark = pytest.mark.skipif(
    bool(_MISSING_RELEASE_DEPS),
    reason=(
        "Requires isolated release-tooling dependencies from scripts/requirements-release.txt; "
        f"missing: {', '.join(_MISSING_RELEASE_DEPS)}"
    ),
)

_RELEASE_METADATA_MODULE = None


def _load_release_metadata():
    """Import scripts/release_metadata.py lazily once release deps are verified."""
    global _RELEASE_METADATA_MODULE
    if _RELEASE_METADATA_MODULE is None:
        spec = importlib.util.spec_from_file_location("_directkg_release_metadata", SCRIPT_PATH)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _RELEASE_METADATA_MODULE = module
    return _RELEASE_METADATA_MODULE


# Files read or checked by scripts/release_metadata.py.
_CORE_FILES = (
    "pyproject.toml",
    "CITATION.cff",
    "LICENSE",
    "README.md",
    "zensical.toml",
    "tests/requirements.txt",
    "src/ontouml_directkg/__init__.py",
    "src/ontouml_directkg/cli.py",
    "src/ontouml_directkg/provenance.py",
    "documentation/site/index.md",
    "documentation/site/getting-started.md",
    "documentation/site/reference/persistent-identifiers.md",
    "vocabulary/scripts/tests/check_w3id_routes.py",
)

# Additional files used to verify preservation of independent DKGM metadata.
_DKGM_PRESERVATION_FILES = (
    "vocabulary/latest/dkgm-vocabulary.ttl",
    "vocabulary/versioned/dkgm-vocabulary-v0.1.4.ttl",
)

_ALL_SYNC_TARGETS = (
    "pyproject.toml",
    "CITATION.cff",
    "src/ontouml_directkg/provenance.py",
    "README.md",
    "documentation/site/index.md",
    "documentation/site/getting-started.md",
)

_STABLE_BADGE = (
    "[![Project stage: Production/Stable]"
    "(https://img.shields.io/badge/status-Production%2FStable-brightgreen?style=flat-square)]"
    "(https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/getting-started.md)"
)
_DEV_BADGE = (
    "[![Project stage: development implementation]"
    "(https://img.shields.io/badge/status-development%20implementation-blue?style=flat-square)]"
    "(https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/getting-started.md)"
)


# Immutable/runtime assets copied from REPO_ROOT into disposable test trees.
_IMMUTABLE_REPO_FILES = (
    "LICENSE",
    "zensical.toml",
    "tests/requirements.txt",
    "src/ontouml_directkg/__init__.py",
    "src/ontouml_directkg/cli.py",
    "src/ontouml_directkg/provenance.py",
    "vocabulary/scripts/tests/check_w3id_routes.py",
)

# Self-contained deterministic development-state templates for mutable metadata
# and documentation files, keeping tests independent of live REPO_ROOT version
# or prose evolution (e.g., v1.0.0 preparation or post-release dev versions).
_TEMPLATE_PYPROJECT = """[build-system]
requires = ["setuptools>=77"]
build-backend = "setuptools.build_meta"

[project]
name = "ontouml-directkg"
version = "0.0.0.dev1"
description = "Independent Python library and CLI for transforming supported OntoUML models into domain-oriented RDF/OWL ontologies (under development)."
readme = "README.md"
requires-python = ">=3.12"
license = "Apache-2.0"
license-files = ["LICENSE"]

authors = [
    { name = "Pedro Paulo Favato Barcelos" },
]

keywords = [
    "OntoUML",
    "RDF",
    "OWL",
    "ontology engineering",
    "conceptual modeling",
    "knowledge graphs",
    "model transformation",
    "semantic web",
    "Python",
]

classifiers = [
    "Environment :: Console",
    "Intended Audience :: Developers",
    "Intended Audience :: Science/Research",
    "Programming Language :: Python :: 3",
    "Topic :: Scientific/Engineering",
    "Topic :: Software Development :: Libraries :: Python Modules",
]

dependencies = ["rdflib==7.6.0", "PyYAML==6.0.4"]

[project.urls]
Homepage = "https://w3id.org/directkg/"
Documentation = "https://w3id.org/directkg/docs"
Repository = "https://w3id.org/directkg/git"
Issues = "https://w3id.org/directkg/issues"
"DKGM Vocabulary" = "https://w3id.org/directkg/vocab/dkgm/docs"

[project.scripts]
ontouml-directkg = "ontouml_directkg.cli:main"

[tool.setuptools.packages.find]
where = ["src"]
include = ["ontouml_directkg*"]
namespaces = false
"""

_TEMPLATE_CFF = """cff-version: "1.2.0"
title: "OntoUML DirectKG"
type: software
message: >-
  If you use OntoUML DirectKG in your research, please cite
  the software version you used. For development versions,
  also record the exact Git commit.

authors:
  - given-names: "Pedro Paulo"
    family-names: "Favato Barcelos"
    orcid: "https://orcid.org/0000-0003-2736-7817"
    website: "https://w3id.org/pedropaulofb"

version: "0.0.0.dev1"
license: Apache-2.0

url: "https://w3id.org/directkg/docs"
repository-code: "https://github.com/pedropaulofb/ontouml-directkg"

identifiers:
  - type: url
    value: "https://w3id.org/directkg/"
    description: "Persistent identifier for the software project."

abstract: >-
  OntoUML DirectKG is an independent open-source software
  project for transforming supported OntoUML conceptual models
  into domain-oriented RDF/OWL ontologies. The software
  provides a Python library and command-line interface
  currently under development.

keywords:
  - OntoUML
  - RDF
  - OWL
  - ontology engineering
  - conceptual modeling
  - knowledge graphs
  - model transformation
  - semantic web
  - Python
"""

_TEMPLATE_README = f"""# OntoUML DirectKG

[![License: Apache-2.0](https://img.shields.io/github/license/pedropaulofb/ontouml-directkg?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/blob/main/LICENSE)
{_DEV_BADGE}
[![Documentation: online](https://img.shields.io/badge/docs-online-blue?style=flat-square)](https://w3id.org/directkg/docs)
[![Tested Python versions: 3.12, 3.13 and 3.14](https://img.shields.io/badge/Python%20tested-3.12%2C%203.13%2C%203.14-blue?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/blob/main/README.md#getting-started-with-the-current-repository)
[![Tested operating systems: Ubuntu 24.04 x64, Windows Server 2025 x64 and macOS 15 ARM64](https://img.shields.io/badge/OS%20tested-Ubuntu%2024.04%20x64%2C%20Windows%20Server%202025%20x64%2C%20macOS%2015%20ARM64-blue?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/actions/runs/47452340998)
[![Converter tests: Python compatibility workflow on main](https://img.shields.io/github/actions/workflow/status/pedropaulofb/ontouml-directkg/test-compatibility.yml?branch=main&label=converter%20tests&style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/actions/workflows/test-compatibility.yml?query=branch%3Amain)
[![Last commit on main](https://img.shields.io/github/last-commit/pedropaulofb/ontouml-directkg/main?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/commits/main)

**OntoUML DirectKG** is an independent open-source Python library and CLI.

> **Current status: development implementation.** The repository provides a source-installable Python library and CLI, version `0.0.0.dev1`.

## Getting started with the current repository

OntoUML DirectKG requires Python 3.12 or later (`requires-python = ">=3.12"`). Compatibility has been verified with Python 3.12, 3.13 and 3.14 on Ubuntu 24.04 x64, Windows Server 2025 x64 and macOS 15 ARM64. Python 3.15 and later remain unverified.

```bash
python -m pip install .
```

## License

The repository includes the [Apache License 2.0](https://github.com/pedropaulofb/ontouml-directkg/blob/main/LICENSE).

## Authorship

**[Pedro Paulo Favato Barcelos](https://w3id.org/pedropaulofb)** ([ORCID](https://orcid.org/0000-0003-2736-7817)).
"""

_TEMPLATE_INDEX = """# Home

OntoUML DirectKG is an independent open-source project.

## Current availability

**A development Python library and CLI are available**, version `0.0.0.dev1`.

## License

The repository includes the [Apache License 2.0](https://github.com/pedropaulofb/ontouml-directkg/blob/main/LICENSE).

## Authorship

Designed by **[Pedro Paulo Favato Barcelos](https://w3id.org/pedropaulofb)** ([ORCID](https://orcid.org/0000-0003-2736-7817)).
"""

_INSTALLED_VERSION_GUIDANCE = "Run `ontouml-directkg --version` to check the installed version."
# Retain a control for the WP2 validator so unrelated regressions reach their own checks.
_OBSOLETE_VERSION_EXPLANATION = (
    "For the inspected revision, the version command prints `0.0.0.dev1`. "
    "This was the development snapshot used for the earlier example verification."
)

_TEMPLATE_START = f"""# Getting started

## Installation status

The package declares **Python 3.12 or later** (`requires-python = ">=3.12"`), and **`0.0.0.dev1`** as the development version. Compatibility has been verified with Python **3.12, 3.13 and 3.14** on Ubuntu 24.04 x64, Windows Server 2025 x64 and macOS 15 ARM64. Python 3.15 and later remain unverified.

```bash
python -m pip install .
```

{_INSTALLED_VERSION_GUIDANCE}

{_OBSOLETE_VERSION_EXPLANATION}
"""

_TEMPLATE_PID_REFERENCE = """# Persistent identifiers and redirects

## Which identifier should I use?

| Purpose | Persistent identifier |
| --- | --- |
| Project entry point | `https://w3id.org/directkg/` |
| Documentation website | `https://w3id.org/directkg/docs` |
| Git repository | `https://w3id.org/directkg/git` |
| Project issue tracker | `https://w3id.org/directkg/issues` |
| PyPI distribution page (when available) | `https://w3id.org/directkg/pypi` |
| Latest GitHub release (when available) | `https://w3id.org/directkg/releases/latest` |
| Current DKGM ontology identity | `https://w3id.org/directkg/vocab/dkgm` |

## Registered identifiers

Destination abbreviations expand to:

- **SITE**: `https://pedropaulofb.github.io/ontouml-directkg`
- **REPO**: `https://github.com/pedropaulofb/ontouml-directkg`

### Project and distribution identifiers

| PID path / pattern | Resource or purpose | Configured redirect destination | HTTP | Qualification |
| --- | --- | --- | --- | --- |
| `/` | Project homepage | `SITE/` | 302 | Same destination as `/docs` |
| `/docs` | Documentation website | `SITE/` | 302 | Documentation entry point |
| `/git` | Source repository | `REPO` | 302 | Project source |
| `/issues` | Project issue tracker | `REPO/issues` | 302 | GitHub issue tracker |
| `/pypi` | Python distribution page | `https://pypi.org/project/ontouml-directkg/` | 302 | Package availability not guaranteed |
| `/releases/latest` | Latest GitHub release | `REPO/releases/latest` | 302 | Requires a published release |
| `/releases/vX.Y.Z` | Specific GitHub release | `REPO/releases/tag/vX.Y.Z` | 302 | Matching tag may not exist |

### Vocabulary and representation identifiers

| PID path / pattern | Resource or purpose | Configured redirect destination | HTTP | Qualification |
| --- | --- | --- | --- | --- |
| `/vocab/dkgm` | Current DKGM ontology IRI | `SITE/vocabulary/latest/index.html` or `SITE/vocabulary/latest/dkgm-vocabulary.ttl` | 303 | HTML by default; Turtle when `Accept` contains `text/turtle` |
"""

_MUTABLE_TEMPLATES = {
    "pyproject.toml": _TEMPLATE_PYPROJECT,
    "CITATION.cff": _TEMPLATE_CFF,
    "README.md": _TEMPLATE_README,
    "documentation/site/index.md": _TEMPLATE_INDEX,
    "documentation/site/getting-started.md": _TEMPLATE_START,
    "documentation/site/reference/persistent-identifiers.md": _TEMPLATE_PID_REFERENCE,
}


def _routes_path() -> Path:
    return fixture_path(ROUTES_FIXTURE_KEY, ROUTES_FIXTURE_NAME)


def _copy_disposable_tree(
    dest: Path,
    *,
    include_full_src: bool = False,
    include_dkgm: bool = False,
) -> Path:
    """Create a self-contained deterministic disposable checkout subset under dest."""
    dest.mkdir(parents=True, exist_ok=True)
    for rel in _IMMUTABLE_REPO_FILES:
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / rel, target)
    if include_full_src:
        shutil.copytree(
            REPO_ROOT / "src" / "ontouml_directkg",
            dest / "src" / "ontouml_directkg",
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    # Normalize the disposable copy's SOFTWARE_VERSION to 0.0.0.dev1 so tests
    # stay independent of live REPO_ROOT version transitions.
    prov_path = dest / "src" / "ontouml_directkg" / "provenance.py"
    prov_text = prov_path.read_text(encoding="utf-8")
    normalized_prov, count = re.subn(
        r'(?m)^SOFTWARE_VERSION = "[^"\n]+"$',
        'SOFTWARE_VERSION = "0.0.0.dev1"',
        prov_text,
    )
    assert count == 1, f"Expected one SOFTWARE_VERSION literal in provenance.py, found {count}"
    prov_path.write_text(normalized_prov, encoding="utf-8")

    for rel, content in _MUTABLE_TEMPLATES.items():
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    if include_dkgm:
        for rel in _DKGM_PRESERVATION_FILES:
            target = dest / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(REPO_ROOT / rel, target)
    return dest


def _snapshot_files(root: Path, rel_paths: tuple[str, ...] = _CORE_FILES) -> dict[str, bytes]:
    """Capture exact file bytes to verify zero on-disk mutation."""
    return {
        rel: (root / rel).read_bytes()
        for rel in rel_paths
        if (root / rel).exists() and not (root / rel).is_symlink()
    }


def _read_utf8(root: Path, rel: str) -> str:
    return (root / rel).read_text(encoding="utf-8")


def _write_utf8(root: Path, rel: str, content: str) -> None:
    (root / rel).write_text(content, encoding="utf-8")


def _replace_once(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, f"Expected exactly 1 occurrence of {old!r}, found {text.count(old)}"
    return text.replace(old, new, 1)


def _run_cli(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-B", str(SCRIPT_PATH), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


def _set_package_version(root: Path, version: str) -> None:
    text = _read_utf8(root, "pyproject.toml")
    updated = _replace_once(text, 'version = "0.0.0.dev1"', f'version = "{version}"')
    _write_utf8(root, "pyproject.toml", updated)


def _prepare_release_candidate(root: Path, version: str = "1.0.0", *, sync_first: bool = True) -> Path:
    """Prepare a complete, release-ready disposable candidate without mutating main."""
    tag = f"v{version}"
    release_pid = f"https://w3id.org/directkg/releases/{tag}"
    _set_package_version(root, version)

    if sync_first:
        rm = _load_release_metadata()
        rm.run(root.resolve(), "sync", tag=tag, routes=_routes_path(), tagged=False)

    # 1. pyproject.toml: release description + 7 release-target classifiers.
    pyproject = _read_utf8(root, "pyproject.toml")
    pyproject = _replace_once(
        pyproject,
        'description = "Independent Python library and CLI for transforming supported OntoUML models into domain-oriented RDF/OWL ontologies (under development)."',
        'description = "Independent Python library and CLI for transforming supported OntoUML models into domain-oriented RDF/OWL ontologies."',
    )
    pyproject = _replace_once(
        pyproject,
        '    "Topic :: Software Development :: Libraries :: Python Modules",\n]',
        (
            '    "Topic :: Software Development :: Libraries :: Python Modules",\n'
            '    "Development Status :: 5 - Production/Stable",\n'
            '    "Operating System :: MacOS :: MacOS X",\n'
            '    "Operating System :: Microsoft :: Windows",\n'
            '    "Operating System :: POSIX :: Linux",\n'
            '    "Programming Language :: Python :: 3.12",\n'
            '    "Programming Language :: Python :: 3.13",\n'
            '    "Programming Language :: Python :: 3.14",\n'
            ']'
        ),
    )
    _write_utf8(root, "pyproject.toml", pyproject)

    # 2. CITATION.cff: remove stale development abstract wording.
    cff = _read_utf8(root, "CITATION.cff")
    cff = _replace_once(cff, "currently under development.", "for domain-oriented conversion.")
    _write_utf8(root, "CITATION.cff", cff)

    # 3. README.md: maturity badge, status wording, citation guidance, conditional PyPI install.
    readme = _read_utf8(root, "README.md")
    readme = _replace_once(readme, _DEV_BADGE, _STABLE_BADGE)
    readme = _replace_once(
        readme,
        f"> **Current status: development implementation.** The repository provides a source-installable Python library and CLI, version `{version}`",
        f"> **Current status: Production/Stable release candidate.** The repository provides the Python library and CLI, version `{version}`",
    )
    readme += (
        "\n## Citation and conditional PyPI installation\n\n"
        f"Cite release `{tag}` using `CITATION.cff` and `{release_pid}`.\n\n"
        "Once this release is published on PyPI, install it with:\n\n"
        "```bash\n"
        f"python -m pip install ontouml-directkg=={version}\n"
        "```\n"
    )
    _write_utf8(root, "README.md", readme)

    # 4. documentation/site/index.md: availability wording + release citation guidance.
    index_md = _read_utf8(root, "documentation/site/index.md")
    index_md = _replace_once(
        index_md,
        f"**A development Python library and CLI are available**, version `{version}`",
        f"**The Python library and CLI release candidate is prepared**, version `{version}`",
    )
    index_md += f"\nCite release `{tag}` via `CITATION.cff` and `{release_pid}`.\n"
    _write_utf8(root, "documentation/site/index.md", index_md)

    # 5. documentation/site/getting-started.md: release version wording + conditional PyPI install.
    start_md = _read_utf8(root, "documentation/site/getting-started.md")
    start_md = _replace_once(
        start_md,
        f"**`{version}`** as the development version.",
        f"**`{version}`** as the release version.",
    )
    start_md += (
        "\n## Conditional PyPI installation\n\n"
        "After this release is published on PyPI, install it with:\n\n"
        "```bash\n"
        f"python -m pip install ontouml-directkg=={version}\n"
        "```\n"
    )
    _write_utf8(root, "documentation/site/getting-started.md", start_md)

    # 6. documentation/site/reference/persistent-identifiers.md: release-specific citation guidance.
    pid_md = _read_utf8(root, "documentation/site/reference/persistent-identifiers.md")
    pid_md += f"\nPrepared release citation reference: `{release_pid}`.\n"
    _write_utf8(root, "documentation/site/reference/persistent-identifiers.md", pid_md)

    return root


def _init_git_repo(root: Path, *, tag: str | None = None) -> str:
    """Initialize a disposable git repository at root and optionally create an annotated tag."""
    def git(*args: str) -> str:
        proc = subprocess.run(
            ["git", "-C", str(root), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=True,
        )
        return proc.stdout.strip()

    git("init")
    git("config", "user.name", "DirectKG Test")
    git("config", "user.email", "test@example.invalid")
    git("add", ".")
    git("-c", "commit.gpgsign=false", "commit", "-m", "Disposable release candidate")
    head = git("rev-parse", "HEAD")
    if tag is not None:
        git("-c", "tag.gpgsign=false", "tag", "-a", tag, "-m", f"Release {tag}")
    return head


def _assert_run_fails_without_mutation(
    root: Path,
    command: str,
    *,
    tag: str | None,
    routes: Path | None,
    tagged: bool = False,
    match: str,
    expected_exc: type[BaseException] | tuple[type[BaseException], ...] | None = None,
    tracked: tuple[str, ...] = _CORE_FILES,
) -> None:
    """Invoke release_metadata.run and assert expected failure with zero on-disk mutation."""
    assert match, "Failure assertion requires a non-empty error message fragment"
    rm = _load_release_metadata()
    before = _snapshot_files(root, tracked)
    error_types = (
        expected_exc
        if expected_exc is not None
        else (
            rm.MetadataError,
            rm.InvalidVersion,
            rm.ValidationError,
            rm.YAMLError,
            ValueError,
            KeyError,
            TypeError,
            OSError,
            subprocess.CalledProcessError,
        )
    )
    with pytest.raises(error_types) as excinfo:
        rm.run(root.resolve(), command, tag=tag, routes=routes, tagged=tagged)
    assert match.lower() in str(excinfo.value).lower(), (
        f"Expected error matching {match!r}, got: {excinfo.value!r}"
    )
    assert _snapshot_files(root, tracked) == before


# ---------------------------------------------------------------------------
# 1. Fixture contract & development-state validation
# ---------------------------------------------------------------------------


def test_fixture_contract_release_metadata_w3id_routes():
    """Verify the stored W3ID .htaccess fixture passes all 1,672 static route checks.

    Rules: WP04 (PID compatibility), WP06 G07, REL-02 (#16).
    """
    checker = REPO_ROOT / "vocabulary" / "scripts" / "tests" / "check_w3id_routes.py"
    routes = _routes_path()
    proc = subprocess.run(
        [sys.executable, "-B", str(checker), str(routes)],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert proc.returncode == 0, proc.stderr
    assert "PASS: 1672 static route cases; all 19 rules exercised" in proc.stdout


def test_w3id_report_routes_preserve_previous_configuration(tmp_path):
    """The report family is additive and must not block existing software routes."""
    checker = REPO_ROOT / "vocabulary" / "scripts" / "tests" / "check_w3id_routes.py"
    routes = _routes_path()
    lines = routes.read_text(encoding="utf-8").splitlines(keepends=True)
    without_reports = tmp_path / "previous.htaccess"
    without_reports.write_text(
        "".join(line for line in lines if not line.startswith("RewriteRule ^reports")),
        encoding="utf-8",
    )
    without_pdfs = tmp_path / "package-only.htaccess"
    without_pdfs.write_text(
        "".join(line for line in lines if not (
            line.startswith("RewriteRule ^reports") and "/pdf/?$" in line
        )),
        encoding="utf-8",
    )
    for args, expected in (
        ([str(without_reports)], "all 15 rules exercised"),
        ([str(without_pdfs)], "all 18 rules exercised"),
        ([str(routes), "--baseline", str(without_reports)], "all 19 rules exercised"),
        ([str(routes), "--baseline", str(without_pdfs)], "all 19 rules exercised"),
    ):
        proc = subprocess.run(
            [sys.executable, "-B", str(checker), *args],
            capture_output=True, text=True, encoding="utf-8",
        )
        assert proc.returncode == 0, proc.stderr
        assert expected in proc.stdout

    partial = tmp_path / "partial.htaccess"
    partial.write_text(
        "".join(line for line in lines if not line.startswith("RewriteRule ^reports/?$")),
        encoding="utf-8",
    )
    proc = subprocess.run(
        [sys.executable, "-B", str(checker), str(partial)],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert proc.returncode != 0
    assert "AssertionError" in proc.stderr

    malformed_pdf = tmp_path / "malformed-pdf.htaccess"
    malformed_pdf.write_text(
        "".join(
            line.replace("/pdf/?$", "/pdf-broken/?$")
            if line.startswith("RewriteRule ^reports") and "/pdf/?$" in line
            else line
            for line in lines
        ),
        encoding="utf-8",
    )
    proc = subprocess.run(
        [sys.executable, "-B", str(checker), str(malformed_pdf)],
        capture_output=True, text=True, encoding="utf-8",
    )
    assert proc.returncode != 0
    assert "AssertionError" in proc.stderr


def test_release_metadata_development_state_cli_validate_is_read_only(tmp_path):
    """Validate self-contained development tree and live checkout read-only without assuming a fixed repo version.

    Rules: WP04 (field authority & pre-tag validation), WP06 G06, REL-02 (#16).
    """
    disposable = _copy_disposable_tree(tmp_path / "dev")
    before_disp = _snapshot_files(disposable, _CORE_FILES)
    disp_proc = _run_cli(["validate", "--root", str(disposable)])
    assert disp_proc.returncode == 0, disp_proc.stderr
    assert "Source metadata validated (read-only)" in disp_proc.stdout
    assert "Software version: 0.0.0.dev1; expected tag: none (development)" in disp_proc.stdout
    assert _snapshot_files(disposable, _CORE_FILES) == before_disp

    # Also validate REPO_ROOT read-only according to its own declared version
    # (development mode for dev releases; release mode with matching tag/routes otherwise).
    rm = _load_release_metadata()
    repo_version = tomllib.loads(_read_utf8(REPO_ROOT, "pyproject.toml"))["project"]["version"]
    before_repo = _snapshot_files(REPO_ROOT, _CORE_FILES)
    if rm.Version(repo_version).is_devrelease:
        repo_args = ["validate", "--root", str(REPO_ROOT)]
        expected_summary = f"Software version: {repo_version}; expected tag: none (development)"
    else:
        expected_tag = f"v{repo_version}"
        repo_args = ["validate", "--root", str(REPO_ROOT), "--tag", expected_tag, "--routes", str(_routes_path())]
        expected_summary = f"Software version: {repo_version}; expected tag: {expected_tag}"
    repo_proc = _run_cli(repo_args)
    assert repo_proc.returncode == 0, repo_proc.stderr
    assert "Source metadata validated (read-only)" in repo_proc.stdout
    assert expected_summary in repo_proc.stdout
    assert _snapshot_files(REPO_ROOT, _CORE_FILES) == before_repo


def test_release_metadata_development_mode_sync_without_release_identifier(tmp_path):
    """Synchronize a drifted development version without --tag/--routes and without adding a release PID.

    Rules: WP04 (field authority inventory, pre-tag sync, PID policy), WP06 G06, REL-02 (#16).
    """
    root = _copy_disposable_tree(tmp_path / "dev_sync")
    _set_package_version(root, "0.0.0.dev2")
    _write_utf8(
        root,
        "pyproject.toml",
        _replace_once(
            _read_utf8(root, "pyproject.toml"),
            '    { name = "Pedro Paulo Favato Barcelos" },',
            '    { name = "Outdated Dev Author" },',
        ),
    )
    _write_utf8(
        root,
        "CITATION.cff",
        _replace_once(_read_utf8(root, "CITATION.cff"), "license: Apache-2.0", "license: MIT"),
    )

    proc = _run_cli(["sync", "--root", str(root)])
    assert proc.returncode == 0, proc.stderr
    assert "Software version: 0.0.0.dev2; expected tag: none (development)" in proc.stdout
    for target in _ALL_SYNC_TARGETS:
        assert f"Synchronized {target}" in proc.stdout

    pkg = tomllib.loads(_read_utf8(root, "pyproject.toml"))["project"]
    assert pkg["version"] == "0.0.0.dev2"
    assert pkg["authors"] == [{"name": "Pedro Paulo Favato Barcelos"}]
    rm = _load_release_metadata()
    cff = rm.citation(_read_utf8(root, "CITATION.cff"))
    assert cff["version"] == "0.0.0.dev2"
    assert cff["license"] == "Apache-2.0"
    assert cff["identifiers"] == [
        {
            "type": "url",
            "value": "https://w3id.org/directkg/",
            "description": "Persistent identifier for the software project.",
        }
    ]
    assert 'SOFTWARE_VERSION = "0.0.0.dev2"' in _read_utf8(root, "src/ontouml_directkg/provenance.py")
    assert _INSTALLED_VERSION_GUIDANCE in _read_utf8(root, "documentation/site/getting-started.md")

    # Read-only validate passes and second sync is idempotent.
    after_sync = _snapshot_files(root)
    val = _run_cli(["validate", "--root", str(root)])
    assert val.returncode == 0, val.stderr
    assert _snapshot_files(root) == after_sync

    resync = _run_cli(["sync", "--root", str(root)])
    assert resync.returncode == 0, resync.stderr
    assert "Synchronized " not in resync.stdout
    assert _snapshot_files(root) == after_sync


@pytest.mark.parametrize(
    "case,match",
    [
        pytest.param("release_version_without_tag", "requires an explicit expected --tag", id="release_version_without_tag"),
        pytest.param("non_canonical_pep440_version", "canonical PEP 440", id="non_canonical_pep440_version"),
        pytest.param("invalid_pep440_version", "Invalid version", id="invalid_pep440_version"),
        pytest.param("dev_source_with_release_identifier", "unsupported or mismatched release identifier", id="dev_source_with_release_identifier"),
        pytest.param("dev_source_with_release_classifiers", "project.classifiers", id="dev_source_with_release_classifiers"),
        pytest.param("dev_source_with_release_description", "project.description", id="dev_source_with_release_description"),
        pytest.param("dev_source_with_stable_maturity_badge", "maturity badge does not match", id="dev_source_with_stable_maturity_badge"),
    ],
)
def test_release_metadata_development_state_negative_controls(tmp_path, case, match):
    """Reject invalid or premature release-stage metadata in development validation without mutation.

    Rules: WP04 (field authority, compatibility/maturity, PID policy), WP06 G06, REL-02 (#16).
    """
    root = _copy_disposable_tree(tmp_path / case)
    if case == "release_version_without_tag":
        _set_package_version(root, "1.0.0")
    elif case == "non_canonical_pep440_version":
        _set_package_version(root, "0.0.0-dev1")
    elif case == "invalid_pep440_version":
        _set_package_version(root, "not-a-version")
    elif case == "dev_source_with_release_identifier":
        cff = _read_utf8(root, "CITATION.cff")
        cff = _replace_once(
            cff,
            '    description: "Persistent identifier for the software project."',
            (
                '    description: "Persistent identifier for the software project."\n'
                '  - type: url\n'
                '    value: "https://w3id.org/directkg/releases/v1.0.0"\n'
                '    description: "Version-specific release identifier."'
            ),
        )
        _write_utf8(root, "CITATION.cff", cff)
    elif case == "dev_source_with_release_classifiers":
        pyproject = _read_utf8(root, "pyproject.toml")
        pyproject = _replace_once(
            pyproject,
            '    "Topic :: Software Development :: Libraries :: Python Modules",\n]',
            (
                '    "Topic :: Software Development :: Libraries :: Python Modules",\n'
                '    "Development Status :: 5 - Production/Stable",\n'
                ']'
            ),
        )
        _write_utf8(root, "pyproject.toml", pyproject)
    elif case == "dev_source_with_release_description":
        pyproject = _read_utf8(root, "pyproject.toml")
        pyproject = _replace_once(pyproject, " (under development).", ".")
        _write_utf8(root, "pyproject.toml", pyproject)
    elif case == "dev_source_with_stable_maturity_badge":
        readme = _read_utf8(root, "README.md")
        _write_utf8(root, "README.md", _replace_once(readme, _DEV_BADGE, _STABLE_BADGE))

    _assert_run_fails_without_mutation(root, "validate", tag=None, routes=None, match=match)


# ---------------------------------------------------------------------------
# 2. Synchronization from authorities, idempotence, preservation & runtime derivation
# ---------------------------------------------------------------------------


def test_release_metadata_sync_authorities_idempotence_and_preservation(tmp_path):
    """Synchronize designated fields from approved authorities, verify idempotence, preservation and runtime output.

    Rules: WP04 (field authority inventory, pre-tag sync steps 1-3 & 5, PID policy), WP06 G06-G07, REL-02 (#16).
    """
    root = _copy_disposable_tree(tmp_path / "cand", include_full_src=True, include_dkgm=True)
    routes = _routes_path()

    # Record independent files that sync MUST preserve byte-for-byte.
    preserved_paths = (
        "LICENSE",
        "zensical.toml",
        "tests/requirements.txt",
        "documentation/site/reference/persistent-identifiers.md",
        "src/ontouml_directkg/__init__.py",
        "src/ontouml_directkg/cli.py",
        *_DKGM_PRESERVATION_FILES,
    )
    before_preserved = _snapshot_files(root, preserved_paths)

    # Set owner-chosen release version in pyproject.toml and drift derived fields
    # in pyproject.toml (author from CFF) and CITATION.cff (license/keywords from pyproject).
    _set_package_version(root, "1.0.0")
    pyproject_drifted = _replace_once(
        _read_utf8(root, "pyproject.toml"),
        '    { name = "Pedro Paulo Favato Barcelos" },',
        '    { name = "Stale Package Author" },',
    )
    _write_utf8(root, "pyproject.toml", pyproject_drifted)

    cff_drifted = _read_utf8(root, "CITATION.cff")
    cff_drifted = _replace_once(cff_drifted, "license: Apache-2.0", "license: MIT")
    cff_drifted = _replace_once(cff_drifted, "  - Python\n", "")
    _write_utf8(root, "CITATION.cff", cff_drifted)

    # 1. Execute CLI sync.
    proc = _run_cli(["sync", "--root", str(root), "--tag", "v1.0.0", "--routes", str(routes)])
    assert proc.returncode == 0, proc.stderr
    expected_route_sha = hashlib.sha256(routes.read_bytes()).hexdigest()
    assert f"Registered route evidence SHA-256: {expected_route_sha}" in proc.stdout
    assert "Expected release destination (not an availability claim): https://github.com/pedropaulofb/ontouml-directkg/releases/tag/v1.0.0" in proc.stdout
    assert "Shared metadata synchronized;" in proc.stdout
    assert "Software version: 1.0.0; expected tag: v1.0.0" in proc.stdout
    for target in _ALL_SYNC_TARGETS:
        assert f"Synchronized {target}" in proc.stdout

    # 2. Verify every designated consumer synchronized from its authority.
    pkg = tomllib.loads(_read_utf8(root, "pyproject.toml"))["project"]
    assert pkg["version"] == "1.0.0"
    assert pkg["authors"] == [{"name": "Pedro Paulo Favato Barcelos"}]
    assert pkg["urls"]["DKGM Vocabulary"] == "https://w3id.org/directkg/vocab/dkgm/docs"
    # Sync leaves release wording, classifiers and badges to authorized preparation.
    assert pkg["description"].endswith("(under development).")
    assert "Development Status :: 5 - Production/Stable" not in pkg["classifiers"]

    rm = _load_release_metadata()
    cff_data = rm.citation(_read_utf8(root, "CITATION.cff"))
    assert cff_data["version"] == "1.0.0"
    assert cff_data["license"] == "Apache-2.0"
    assert set(cff_data["keywords"]) == set(pkg["keywords"])
    assert cff_data["authors"] == [rm.AUTHOR]
    assert cff_data["identifiers"] == [
        {
            "type": "url",
            "value": "https://w3id.org/directkg/",
            "description": "Persistent identifier for the software project.",
        },
        {
            "type": "url",
            "value": "https://w3id.org/directkg/releases/v1.0.0",
            "description": "Version-specific release identifier.",
        },
    ]
    assert "date-released" not in cff_data
    assert "doi" not in cff_data

    assert 'SOFTWARE_VERSION = "1.0.0"' in _read_utf8(root, "src/ontouml_directkg/provenance.py")
    assert "version `1.0.0`" in _read_utf8(root, "README.md")
    assert _DEV_BADGE in _read_utf8(root, "README.md")
    assert "version `1.0.0`" in _read_utf8(root, "documentation/site/index.md")
    start_text = _read_utf8(root, "documentation/site/getting-started.md")
    assert "**`1.0.0`** as the development version" in start_text
    assert _INSTALLED_VERSION_GUIDANCE in start_text

    # Unrelated files and independent DKGM metadata remain byte-for-byte identical.
    assert _snapshot_files(root, preserved_paths) == before_preserved

    # 3. Verify synchronization idempotence (second sync writes zero files).
    after_first_sync = _snapshot_files(root, _CORE_FILES + _DKGM_PRESERVATION_FILES)
    second = _run_cli(["sync", "--root", str(root), "--tag", "v1.0.0", "--routes", str(routes)])
    assert second.returncode == 0, second.stderr
    assert "Synchronized " not in second.stdout
    assert _snapshot_files(root, _CORE_FILES + _DKGM_PRESERVATION_FILES) == after_first_sync

    # 4. Verify derived runtime API, module CLI and RDF provenance software identity in disposable tree.
    runtime_env = os.environ.copy()
    runtime_env["PYTHONPATH"] = str(root / "src")

    cli_ver = subprocess.run(
        [sys.executable, "-B", "-m", "ontouml_directkg", "--version"],
        env=runtime_env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    assert cli_ver.stdout.strip() == "1.0.0"

    sample_input = fixture_path(CORE_MODEL_KEY, CORE_MODEL_NAME)
    out_ttl = tmp_path / "candidate_provenance.ttl"
    probe_code = (
        "import pathlib, sys, ontouml_directkg\n"
        "assert ontouml_directkg.__version__ == '1.0.0', ontouml_directkg.__version__\n"
        "res = ontouml_directkg.convert(pathlib.Path(sys.argv[1]), "
        "base_iri='https://example.test/release#', provenance='embedded')\n"
        "assert res.ontology is not None, res.diagnostics\n"
        "pathlib.Path(sys.argv[2]).write_text(res.to_turtle(), encoding='utf-8')\n"
    )
    probe = subprocess.run(
        [sys.executable, "-B", "-c", probe_code, str(sample_input), str(out_ttl)],
        env=runtime_env,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert probe.returncode == 0, probe.stderr
    graph = Graph().parse(out_ttl, format="turtle")
    agent = URIRef("https://github.com/pedropaulofb/ontouml-directkg")
    assert (agent, SCHEMA.name, Literal("OntoUML DirectKG")) in graph
    assert (agent, SCHEMA.softwareVersion, Literal("1.0.0")) in graph
    assert any(graph.triples((None, PROV.wasAssociatedWith, agent)))
    # Software agent IRI must NOT be replaced with version-specific release PID.
    release_uri = URIRef("https://w3id.org/directkg/releases/v1.0.0")
    assert not any(graph.triples((None, PROV.wasAssociatedWith, release_uri)))


def test_release_metadata_sync_advances_prior_numeric_release_and_handles_line_endings_and_symlinks(tmp_path):
    """Advance an existing numeric release PID cleanly, preserve CRLF, and reject mixed endings or symlinks.

    Rules: WP04 (pre-tag sync, PID policy), WP06 G06-G07, REL-02 (#16).
    """
    routes = _routes_path()
    rm = _load_release_metadata()

    # A. Advance from 1.0.0 -> 1.1.0 without duplicating CFF release identifiers.
    root = _copy_disposable_tree(tmp_path / "advance")
    _set_package_version(root, "1.0.0")
    rm.run(root.resolve(), "sync", tag="v1.0.0", routes=routes, tagged=False)
    _write_utf8(
        root,
        "pyproject.toml",
        _replace_once(_read_utf8(root, "pyproject.toml"), 'version = "1.0.0"', 'version = "1.1.0"'),
    )
    rm.run(root.resolve(), "sync", tag="v1.1.0", routes=routes, tagged=False)
    cff = rm.citation(_read_utf8(root, "CITATION.cff"))
    assert cff["version"] == "1.1.0"
    assert [i["value"] for i in cff["identifiers"]] == [
        "https://w3id.org/directkg/",
        "https://w3id.org/directkg/releases/v1.1.0",
    ]

    # B. Preserve pure CRLF line endings on synchronized targets.
    crlf_root = _copy_disposable_tree(tmp_path / "crlf")
    _set_package_version(crlf_root, "1.0.0")
    for rel in ("src/ontouml_directkg/provenance.py", "README.md"):
        lf_bytes = (crlf_root / rel).read_bytes().replace(b"\r\n", b"\n")
        (crlf_root / rel).write_bytes(lf_bytes.replace(b"\n", b"\r\n"))
    rm.run(crlf_root.resolve(), "sync", tag="v1.0.0", routes=routes, tagged=False)
    for rel in ("src/ontouml_directkg/provenance.py", "README.md"):
        raw = (crlf_root / rel).read_bytes()
        assert b"\r\n" in raw
        assert b"\n" not in raw.replace(b"\r\n", b"")

    # C. Reject mixed LF/CRLF line endings without mutating any file.
    mixed_root = _copy_disposable_tree(tmp_path / "mixed")
    _set_package_version(mixed_root, "1.0.0")
    prov_bytes = (mixed_root / "src/ontouml_directkg/provenance.py").read_bytes().replace(b"\r\n", b"\n")
    first_nl = prov_bytes.index(b"\n")
    (mixed_root / "src/ontouml_directkg/provenance.py").write_bytes(
        prov_bytes[:first_nl] + b"\r\n" + prov_bytes[first_nl + 1 :]
    )
    _assert_run_fails_without_mutation(
        mixed_root,
        "sync",
        tag="v1.0.0",
        routes=routes,
        match="mixed line endings",
    )

    # D. Reject symlinked synchronization targets without mutating any file.
    sym_root = _copy_disposable_tree(tmp_path / "symlink")
    _set_package_version(sym_root, "1.0.0")
    outside = tmp_path / "outside_readme.md"
    outside.write_bytes((sym_root / "README.md").read_bytes())
    (sym_root / "README.md").unlink()
    try:
        (sym_root / "README.md").symlink_to(outside)
    except OSError:
        pytest.skip("Platform does not permit creating test symlinks")
    before_outside = outside.read_bytes()
    before_others = _snapshot_files(sym_root, tuple(p for p in _CORE_FILES if p != "README.md"))
    with pytest.raises(rm.MetadataError, match="regular checkout path"):
        rm.run(sym_root.resolve(), "sync", tag="v1.0.0", routes=routes, tagged=False)
    assert outside.read_bytes() == before_outside
    assert _snapshot_files(sym_root, tuple(p for p in _CORE_FILES if p != "README.md")) == before_others


# ---------------------------------------------------------------------------
# 3. Release-candidate validation & pre-preparation fail-closed behavior
# ---------------------------------------------------------------------------


def test_release_metadata_release_candidate_validate_and_pre_preparation_rejection(tmp_path):
    """Reject synced-only candidates lacking release preparation and accept fully prepared candidates read-only.

    Rules: WP04 (pre-tag validation step 4), WP06 G06-G08, REL-02 (#16).
    """
    routes = _routes_path()

    # Synced-only candidate still has dev classifiers, description, badge and wording -> validate MUST fail.
    unprepared = _copy_disposable_tree(tmp_path / "unprepared")
    _set_package_version(unprepared, "1.0.0")
    sync_proc = _run_cli(["sync", "--root", str(unprepared), "--tag", "v1.0.0", "--routes", str(routes)])
    assert sync_proc.returncode == 0, sync_proc.stderr
    before_unprepared = _snapshot_files(unprepared)
    val_fail = _run_cli(["validate", "--root", str(unprepared), "--tag", "v1.0.0", "--routes", str(routes)])
    assert val_fail.returncode == 1
    assert "Metadata validation failed:" in val_fail.stderr
    assert _snapshot_files(unprepared) == before_unprepared

    # Fully prepared release candidate passes CLI validate read-only and stays idempotent on sync.
    prepared = _prepare_release_candidate(_copy_disposable_tree(tmp_path / "prepared"), "1.0.0")
    before_prepared = _snapshot_files(prepared)
    val_ok = _run_cli(["validate", "--root", str(prepared), "--tag", "v1.0.0", "--routes", str(routes)])
    assert val_ok.returncode == 0, val_ok.stderr
    assert "Source metadata validated (read-only)" in val_ok.stdout
    assert "Software version: 1.0.0; expected tag: v1.0.0" in val_ok.stdout
    assert _snapshot_files(prepared) == before_prepared

    resync = _run_cli(["sync", "--root", str(prepared), "--tag", "v1.0.0", "--routes", str(routes)])
    assert resync.returncode == 0, resync.stderr
    assert "Synchronized " not in resync.stdout
    assert _snapshot_files(prepared) == before_prepared


@pytest.mark.parametrize("command", ["validate", "sync"])
@pytest.mark.parametrize(
    "version,tag",
    [pytest.param("0.0.0.dev1", None, id="development"), pytest.param("1.1.0", "v1.1.0", id="release_candidate")],
)
def test_release_metadata_accepts_getting_started_without_obsolete_explanation(tmp_path, version, tag, command):
    """Validate and synchronize Getting started with the obsolete explanation absent.

    Rules: D75-01 (#75), DC12 (§8.9), WP04 (pre-tag synchronization and read-only
    validation), WP06 G06/G08, REL-02 (#16).
    """
    root = _copy_disposable_tree(tmp_path / "source")
    args = [command, "--root", str(root)]
    if tag is not None:
        _prepare_release_candidate(root, version)
        args += ["--tag", tag, "--routes", str(_routes_path())]

    path = "documentation/site/getting-started.md"
    current = _read_utf8(root, path)
    current_field = f"**`{version}`** as the "
    stale_field = "**`0.0.0.dev0`** as the "
    staged = current
    if command == "sync":
        # Drift only the designated current version so sync must write the guide.
        staged = _replace_once(current, current_field, stale_field)

    # Confirm the same metadata and version input is valid with the legacy prose.
    _write_utf8(root, path, staged)
    control = _run_cli(args)
    assert control.returncode == 0, control.stderr
    assert _read_utf8(root, path) == current

    paragraph = "\n" + _OBSOLETE_VERSION_EXPLANATION + "\n"
    _write_utf8(root, path, _replace_once(staged, paragraph, ""))
    expected = _snapshot_files(root)
    if command == "sync":
        expected[path] = expected[path].replace(stale_field.encode(), current_field.encode(), 1)

    proc = _run_cli(args)

    assert proc.returncode == 0, proc.stderr
    assert f"Software version: {version}; expected tag: {tag or 'none (development)'}" in proc.stdout
    if command == "sync":
        assert f"Synchronized {path}" in proc.stdout
    else:
        assert "Source metadata validated (read-only)" in proc.stdout
    assert _snapshot_files(root) == expected


def _use_direct_pypi_installation(root: Path, path: str, *, with_intro: bool) -> None:
    content = _read_utf8(root, path)
    if path == "README.md":
        content = _replace_once(content, "Citation and conditional PyPI installation", "Citation and PyPI installation")
        staged_intro = "Once this release is published on PyPI, install it with:"
    else:
        content = _replace_once(content, "Conditional PyPI installation", "PyPI installation")
        staged_intro = "After this release is published on PyPI, install it with:"
    direct_intro = "Install version 1.0.0 from PyPI:\n\n" if with_intro else ""
    _write_utf8(root, path, _replace_once(content, staged_intro + "\n\n", direct_intro))


@pytest.mark.parametrize(
    "direct_documents,tagged,with_intro",
    [
        pytest.param(("README.md",), False, True, id="pretag_readme"),
        pytest.param(("documentation/site/getting-started.md",), False, True, id="pretag_getting_started"),
        pytest.param(("README.md", "documentation/site/getting-started.md"), False, False, id="pretag_both"),
        pytest.param(("README.md", "documentation/site/getting-started.md"), True, True, id="tagged_both"),
    ],
)
def test_release_metadata_accepts_direct_pypi_installation_read_only(tmp_path, direct_documents, tagged, with_intro):
    """Accept version-correct instructions for the intended release artifact.

    Rules: DC12 (§8.9), WP04 (pre-tag and tagged validation), WP06 G02/G06/G08, REL-02 (#16).
    """
    root = _prepare_release_candidate(_copy_disposable_tree(tmp_path / "direct_install"), "1.0.0")
    for path in direct_documents:
        _use_direct_pypi_installation(root, path, with_intro=with_intro)

    head = _init_git_repo(root, tag="v1.0.0" if tagged else None)
    before = _snapshot_files(root)
    args = ["validate", "--root", str(root), "--tag", "v1.0.0", "--routes", str(_routes_path())]
    if tagged:
        args.append("--tagged")
    proc = _run_cli(args)

    assert _snapshot_files(root) == before
    assert not subprocess.check_output(
        ["git", "-C", str(root), "status", "--porcelain", "--untracked-files=all"], text=True
    ).strip()
    if tagged:
        assert f"Validated tagged source commit: {head}" in proc.stdout
    assert proc.returncode == 0, proc.stderr
    assert "Source metadata validated (read-only)" in proc.stdout
    assert "Software version: 1.0.0; expected tag: v1.0.0" in proc.stdout


@pytest.mark.parametrize(
    "path",
    [
        pytest.param("README.md", id="readme"),
        pytest.param("documentation/site/getting-started.md", id="getting_started"),
    ],
)
@pytest.mark.parametrize(
    "command,replacement,reason",
    [
        pytest.param(
            "python -m pip install ontouml-directkg==1.0.0", "", "PyPI installation command missing",
            id="missing_pypi_command",
        ),
        pytest.param(
            "python -m pip install ontouml-directkg==1.0.0", "python -m pip install other-package==1.0.0",
            "PyPI installation command does not match package/version", id="wrong_pypi_package",
        ),
        pytest.param(
            "python -m pip install ontouml-directkg==1.0.0", "python -m pip install ontouml-directkg==1.0.1",
            "PyPI installation command does not match package/version", id="wrong_pypi_version",
        ),
        pytest.param(
            "python -m pip install .", "", "source installation command missing", id="missing_source_command",
        ),
    ],
)
def test_release_metadata_invalid_installation_commands_rejected_without_mutation(
    tmp_path, path, command, replacement, reason
):
    """Reject missing commands or incorrect package/version in a direct-installation document.

    Rules: DC12 (§8.9), WP04 (pre-tag validation), WP06 G06/G08, REL-02 (#16).
    """
    root = _prepare_release_candidate(_copy_disposable_tree(tmp_path / "invalid_install"), "1.0.0")
    _use_direct_pypi_installation(root, path, with_intro=False)
    content = _read_utf8(root, path)
    _write_utf8(root, path, _replace_once(content, command + "\n", replacement + "\n" if replacement else ""))
    before = _snapshot_files(root)
    proc = _run_cli(["validate", "--root", str(root), "--tag", "v1.0.0", "--routes", str(_routes_path())])
    assert _snapshot_files(root) == before
    assert proc.returncode == 1, proc.stdout
    assert f"Metadata validation failed: {path}:" in proc.stderr, proc.stderr
    assert reason in proc.stderr, proc.stderr


# ---------------------------------------------------------------------------
# 4. CFF 1.2.0 schema, version, and PID consistency
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "case,match",
    [
        pytest.param("cff_malformed_yaml", "while parsing a flow sequence", id="cff_malformed_yaml"),
        pytest.param("cff_wrong_cff_version", "CFF 1.2.0 is required", id="cff_wrong_cff_version"),
        pytest.param("cff_schema_invalid_orcid", "orcid", id="cff_schema_invalid_orcid"),
        pytest.param("cff_prepublication_date_released", "unexpected or missing field", id="cff_prepublication_date_released"),
        pytest.param("cff_prepublication_doi", "unexpected or missing field", id="cff_prepublication_doi"),
        pytest.param("cff_unexpected_preferred_citation", "unexpected or missing field", id="cff_unexpected_preferred_citation"),
        pytest.param("cff_missing_project_identifier", "expected project and at most one release identifier", id="cff_missing_project_identifier"),
        pytest.param("cff_duplicate_project_identifier", "expected project and at most one release identifier", id="cff_duplicate_project_identifier"),
        pytest.param("cff_too_many_identifiers", "expected project and at most one release identifier", id="cff_too_many_identifiers"),
        pytest.param("cff_missing_release_identifier_on_validate", "missing version-specific release identifier", id="cff_missing_release_identifier_on_validate"),
        pytest.param("cff_mismatched_release_identifier", "unsupported or mismatched release identifier", id="cff_mismatched_release_identifier"),
        pytest.param("cff_mutable_latest_as_release_identifier", "unsupported or mismatched release identifier", id="cff_mutable_latest_as_release_identifier"),
        pytest.param("cff_pypi_as_release_identifier", "unsupported or mismatched release identifier", id="cff_pypi_as_release_identifier"),
        pytest.param("cff_wrong_release_identifier_type", "unsupported or mismatched release identifier", id="cff_wrong_release_identifier_type"),
        pytest.param("cff_missing_release_identifier_description", "unsupported or mismatched release identifier", id="cff_missing_release_identifier_description"),
        pytest.param("cff_version_mismatch_on_validate", "CFF version/licence differs", id="cff_version_mismatch_on_validate"),
        pytest.param("cff_license_mismatch_on_validate", "CFF version/licence differs", id="cff_license_mismatch_on_validate"),
        pytest.param("cff_keywords_mismatch_on_validate", "CFF keywords", id="cff_keywords_mismatch_on_validate"),
        pytest.param("cff_title_mismatch", "software type/title mismatch", id="cff_title_mismatch"),
        pytest.param("cff_author_mismatch", "approved author identity required", id="cff_author_mismatch"),
        pytest.param("cff_url_mismatch", "documentation/direct repository URL mismatch", id="cff_url_mismatch"),
        pytest.param("cff_empty_abstract", "preserve abstract and citation message", id="cff_empty_abstract"),
        pytest.param("cff_empty_message", "preserve abstract and citation message", id="cff_empty_message"),
        pytest.param("missing_routes_argument", "requires --routes", id="missing_routes_argument"),
        pytest.param("corrupted_routes_fails_static_checker", "registered W3ID route check failed", id="corrupted_routes_fails_static_checker"),
        pytest.param("public_doc_mismatched_release_pid", "unsupported or mismatched release PID", id="public_doc_mismatched_release_pid"),
        pytest.param("public_doc_unsupported_prerelease_pid", "unsupported or mismatched release PID", id="public_doc_unsupported_prerelease_pid"),
        pytest.param("missing_release_citation_guidance_readme", "release-specific software citation guidance missing", id="missing_release_citation_guidance_readme"),
        pytest.param("missing_release_citation_guidance_index", "release-specific software citation guidance missing", id="missing_release_citation_guidance_index"),
        pytest.param("missing_release_citation_guidance_pid_doc", "PID reference: release-specific citation guidance missing", id="missing_release_citation_guidance_pid_doc"),
    ],
)
def test_release_metadata_cff_schema_version_and_pid_consistency(tmp_path, case, match):
    """Reject CFF 1.2.0 schema, version, pre-publication date/DOI, route and PID inconsistencies without mutation.

    Rules: WP04 (CFF schema, release date, citation/PID policy, pre-tag validation), WP06 G06-G07, REL-02 (#16).
    """
    root = _prepare_release_candidate(_copy_disposable_tree(tmp_path / case), "1.0.0")
    routes: Path | None = _routes_path()

    if case == "cff_malformed_yaml":
        _write_utf8(root, "CITATION.cff", "cff-version: [unterminated\n")
    elif case == "cff_wrong_cff_version":
        _write_utf8(root, "CITATION.cff", _replace_once(_read_utf8(root, "CITATION.cff"), '"1.2.0"', '"1.1.0"'))
    elif case == "cff_schema_invalid_orcid":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                "https://orcid.org/0000-0003-2736-7817",
                "not-an-orcid",
            ),
        )
    elif case == "cff_prepublication_date_released":
        _write_utf8(root, "CITATION.cff", _read_utf8(root, "CITATION.cff") + 'date-released: "2026-12-06"\n')
    elif case == "cff_prepublication_doi":
        _write_utf8(root, "CITATION.cff", _read_utf8(root, "CITATION.cff") + 'doi: "10.5281/zenodo.1234567"\n')
    elif case == "cff_unexpected_preferred_citation":
        _write_utf8(
            root,
            "CITATION.cff",
            _read_utf8(root, "CITATION.cff")
            + 'preferred-citation:\n  type: software\n  title: "OntoUML DirectKG"\n  authors:\n    - family-names: "Favato Barcelos"\n      given-names: "Pedro Paulo"\n',
        )
    elif case == "cff_missing_project_identifier":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                'value: "https://w3id.org/directkg/"',
                'value: "https://example.org/other/"',
            ),
        )
    elif case == "cff_duplicate_project_identifier":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                "value: https://w3id.org/directkg/releases/v1.0.0",
                "value: https://w3id.org/directkg/",
            ),
        )
    elif case == "cff_too_many_identifiers":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                "description: Version-specific release identifier.",
                (
                    "description: Version-specific release identifier.\n"
                    "  - type: url\n"
                    "    value: https://w3id.org/directkg/releases/latest\n"
                    "    description: Extra identifier."
                ),
            ),
        )
    elif case == "cff_missing_release_identifier_on_validate":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                (
                    "  - type: url\n"
                    "    value: https://w3id.org/directkg/releases/v1.0.0\n"
                    "    description: Version-specific release identifier.\n"
                ),
                "",
            ),
        )
    elif case == "cff_mismatched_release_identifier":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                "https://w3id.org/directkg/releases/v1.0.0",
                "https://w3id.org/directkg/releases/v1.0.1",
            ),
        )
    elif case == "cff_mutable_latest_as_release_identifier":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                "https://w3id.org/directkg/releases/v1.0.0",
                "https://w3id.org/directkg/releases/latest",
            ),
        )
    elif case == "cff_pypi_as_release_identifier":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                "https://w3id.org/directkg/releases/v1.0.0",
                "https://w3id.org/directkg/pypi",
            ),
        )
    elif case == "cff_wrong_release_identifier_type":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                "  - type: url\n    value: https://w3id.org/directkg/releases/v1.0.0",
                "  - type: other\n    value: https://w3id.org/directkg/releases/v1.0.0",
            ),
        )
    elif case == "cff_missing_release_identifier_description":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                "Version-specific release identifier.",
                "Project URL.",
            ),
        )
    elif case == "cff_version_mismatch_on_validate":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(_read_utf8(root, "CITATION.cff"), 'version: "1.0.0"', 'version: "0.9.0"'),
        )
    elif case == "cff_license_mismatch_on_validate":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(_read_utf8(root, "CITATION.cff"), "license: Apache-2.0", "license: MIT"),
        )
    elif case == "cff_keywords_mismatch_on_validate":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(_read_utf8(root, "CITATION.cff"), "  - Python\n", "  - ExtraKeyword\n"),
        )
    elif case == "cff_title_mismatch":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(_read_utf8(root, "CITATION.cff"), 'title: "OntoUML DirectKG"', 'title: "DirectKG"'),
        )
    elif case == "cff_author_mismatch":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(_read_utf8(root, "CITATION.cff"), 'given-names: "Pedro Paulo"', 'given-names: "Someone Else"'),
        )
    elif case == "cff_url_mismatch":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                'url: "https://w3id.org/directkg/docs"',
                'url: "https://example.org/docs"',
            ),
        )
    elif case == "cff_empty_abstract":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                (
                    "abstract: >-\n"
                    "  OntoUML DirectKG is an independent open-source software\n"
                    "  project for transforming supported OntoUML conceptual models\n"
                    "  into domain-oriented RDF/OWL ontologies. The software\n"
                    "  provides a Python library and command-line interface\n"
                    "  for domain-oriented conversion."
                ),
                'abstract: "   "',
            ),
        )
    elif case == "cff_empty_message":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                (
                    "message: >-\n"
                    "  If you use OntoUML DirectKG in your research, please cite\n"
                    "  the software version you used. For development versions,\n"
                    "  also record the exact Git commit."
                ),
                'message: "   "',
            ),
        )
    elif case == "missing_routes_argument":
        routes = None
    elif case == "corrupted_routes_fails_static_checker":
        bad_routes = tmp_path / "bad.htaccess"
        bad_routes.write_text(
            _routes_path().read_text(encoding="utf-8").replace(
                "RewriteRule ^releases/(v(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*))/?$",
                "# removed release rule",
            ),
            encoding="utf-8",
        )
        routes = bad_routes
    elif case == "public_doc_mismatched_release_pid":
        _write_utf8(
            root,
            "README.md",
            _read_utf8(root, "README.md") + "\nSee `https://w3id.org/directkg/releases/v9.9.9`.\n",
        )
    elif case == "public_doc_unsupported_prerelease_pid":
        _write_utf8(
            root,
            "documentation/site/index.md",
            _read_utf8(root, "documentation/site/index.md")
            + "\nSee `https://w3id.org/directkg/releases/v1.0.0rc1`.\n",
        )
    elif case == "missing_release_citation_guidance_readme":
        _write_utf8(
            root,
            "README.md",
            _read_utf8(root, "README.md").replace("https://w3id.org/directkg/releases/v1.0.0", "release-page"),
        )
    elif case == "missing_release_citation_guidance_index":
        _write_utf8(
            root,
            "documentation/site/index.md",
            _read_utf8(root, "documentation/site/index.md").replace("CITATION.cff", "citation file"),
        )
    elif case == "missing_release_citation_guidance_pid_doc":
        _write_utf8(
            root,
            "documentation/site/reference/persistent-identifiers.md",
            _read_utf8(root, "documentation/site/reference/persistent-identifiers.md").replace(
                "https://w3id.org/directkg/releases/v1.0.0",
                "release-reference",
            ),
        )

    rm = _load_release_metadata()
    expected_exc = rm.YAMLError if case == "cff_malformed_yaml" else None
    _assert_run_fails_without_mutation(
        root, "validate", tag="v1.0.0", routes=routes, match=match, expected_exc=expected_exc
    )


# ---------------------------------------------------------------------------
# 5. F1 maturity-badge regression protection
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "case,mode,match",
    [
        pytest.param("detached_prose_badge_only", "release_validate", "expected exactly one designated maturity badge", id="detached_prose_badge_only"),
        pytest.param("missing_maturity_badge", "release_validate", "expected exactly one designated maturity badge", id="missing_maturity_badge"),
        pytest.param("duplicate_maturity_badge", "release_validate", "expected exactly one designated maturity badge", id="duplicate_maturity_badge"),
        pytest.param("release_alt_with_dev_image_message", "release_validate", "image value disagrees with alternative text", id="release_alt_with_dev_image_message"),
        pytest.param("dev_alt_with_release_image_message", "dev_validate", "image value disagrees with alternative text", id="dev_alt_with_release_image_message"),
        pytest.param("ambiguous_alt_containing_both_stages", "release_validate", "unsupported or ambiguous maturity badge", id="ambiguous_alt_containing_both_stages"),
        pytest.param("non_shields_image_host", "release_validate", "unsupported or ambiguous maturity badge", id="non_shields_image_host"),
        pytest.param("http_shields_scheme", "release_validate", "unsupported or ambiguous maturity badge", id="http_shields_scheme"),
        pytest.param("unencoded_slash_in_badge_path", "release_validate", "unsupported or ambiguous maturity badge", id="unencoded_slash_in_badge_path"),
        pytest.param("malformed_badge_path_segments", "release_validate", "unsupported or ambiguous maturity badge", id="malformed_badge_path_segments"),
        pytest.param("relative_badge_destination_link", "release_validate", "expected exactly one designated maturity badge", id="relative_badge_destination_link"),
        pytest.param("release_validate_retains_dev_badge", "release_validate", "maturity badge does not match", id="release_validate_retains_dev_badge"),
        pytest.param("sync_rejects_mismatched_alt_and_image", "release_sync", "image value disagrees with alternative text", id="sync_rejects_mismatched_alt_and_image"),
    ],
)
def test_release_metadata_f1_maturity_badge_regression(tmp_path, case, mode, match):
    """Reject invalid maturity badges without mutation.

    Rules: WP04 (compatibility/maturity badges), WP06 G06/G08, REL-02 (#16 F1 acceptance).
    """
    if mode == "dev_validate":
        root = _copy_disposable_tree(tmp_path / case)
        command, tag, routes = "validate", None, None
    elif mode == "release_sync":
        root = _copy_disposable_tree(tmp_path / case)
        _set_package_version(root, "1.0.0")
        command, tag, routes = "sync", "v1.0.0", _routes_path()
    else:
        root = _prepare_release_candidate(_copy_disposable_tree(tmp_path / case), "1.0.0")
        command, tag, routes = "validate", "v1.0.0", _routes_path()

    readme = _read_utf8(root, "README.md")
    if case == "detached_prose_badge_only":
        readme = _replace_once(readme, _STABLE_BADGE + "\n", "") + "\n" + _STABLE_BADGE + "\n"
    elif case == "missing_maturity_badge":
        readme = _replace_once(readme, _STABLE_BADGE + "\n", "")
    elif case == "duplicate_maturity_badge":
        readme = _replace_once(readme, _STABLE_BADGE, _STABLE_BADGE + "\n" + _DEV_BADGE)
    elif case == "release_alt_with_dev_image_message":
        readme = _replace_once(readme, "status-Production%2FStable-brightgreen", "status-development%20implementation-blue")
    elif case == "dev_alt_with_release_image_message":
        readme = _replace_once(readme, "status-development%20implementation-blue", "status-Production%2FStable-brightgreen")
    elif case == "ambiguous_alt_containing_both_stages":
        readme = _replace_once(
            readme,
            "Project stage: Production/Stable",
            "Project stage: Production/Stable (development implementation)",
        )
    elif case == "non_shields_image_host":
        readme = _replace_once(
            readme,
            "https://img.shields.io/badge/status-Production%2FStable-brightgreen?style=flat-square",
            "https://example.org/badge/status-Production%2FStable-brightgreen?style=flat-square",
        )
    elif case == "http_shields_scheme":
        readme = _replace_once(
            readme,
            "https://img.shields.io/badge/status-Production%2FStable-brightgreen?style=flat-square",
            "http://img.shields.io/badge/status-Production%2FStable-brightgreen?style=flat-square",
        )
    elif case == "unencoded_slash_in_badge_path":
        readme = _replace_once(readme, "status-Production%2FStable-brightgreen", "status-Production/Stable-brightgreen")
    elif case == "malformed_badge_path_segments":
        readme = _replace_once(readme, "status-Production%2FStable-brightgreen", "status-Production%2FStable")
    elif case == "relative_badge_destination_link":
        readme = _replace_once(
            readme,
            _STABLE_BADGE,
            _STABLE_BADGE.replace(
                "https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/getting-started.md",
                "documentation/site/getting-started.md",
            ),
        )
    elif case == "release_validate_retains_dev_badge":
        readme = _replace_once(readme, _STABLE_BADGE, _DEV_BADGE)
    elif case == "sync_rejects_mismatched_alt_and_image":
        readme = _replace_once(
            readme,
            _DEV_BADGE,
            _DEV_BADGE.replace("status-development%20implementation-blue", "status-Production%2FStable-brightgreen"),
        )

    _write_utf8(root, "README.md", readme)
    _assert_run_fails_without_mutation(root, command, tag=tag, routes=routes, match=match)


def test_release_metadata_f1_maturity_badge_valid_variants(tmp_path):
    """Accept valid underscore-encoded development badge and both valid stage badges during release sync.

    Rules: WP04 (compatibility/maturity badges), REL-02 (#16 F1 acceptance).
    """
    rm = _load_release_metadata()

    # Underscore-encoded space in Shields badge message is valid in development mode.
    dev_root = _copy_disposable_tree(tmp_path / "dev_underscore")
    _write_utf8(
        dev_root,
        "README.md",
        _replace_once(_read_utf8(dev_root, "README.md"), "development%20implementation", "development_implementation"),
    )
    rm.run(dev_root.resolve(), "validate")

    # Release sync accepts an already-updated valid Production/Stable badge.
    sync_root = _copy_disposable_tree(tmp_path / "sync_stable")
    _set_package_version(sync_root, "1.0.0")
    _write_utf8(sync_root, "README.md", _replace_once(_read_utf8(sync_root, "README.md"), _DEV_BADGE, _STABLE_BADGE))
    rm.run(sync_root.resolve(), "sync", tag="v1.0.0", routes=_routes_path(), tagged=False)
    assert _STABLE_BADGE in _read_utf8(sync_root, "README.md")


@pytest.mark.parametrize(
    "release_candidate",
    [pytest.param(False, id="development"), pytest.param(True, id="release_candidate")],
)
@pytest.mark.parametrize(
    "badge",
    [
        pytest.param(
            "[![PyPI: latest published version]"
            "(https://img.shields.io/pypi/v/ontouml-directkg?label=PyPI&style=flat-square)]"
            "(https://pypi.org/project/ontouml-directkg/)",
            id="pypi_pr70",
        ),
        pytest.param(
            "[![Release](https://img.shields.io/github/v/release/pedropaulofb/ontouml-directkg)]"
            "(https://w3id.org/directkg/releases/latest)",
            id="github_release",
        ),
        pytest.param(
            "[![Zenodo](https://zenodo.org/badge/DOI/10.5281/zenodo.25256682.svg)]"
            "(https://doi.org/10.5281/zenodo.25256682)",
            id="zenodo",
        ),
        pytest.param(
            "[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25256682-blue)]"
            "(https://doi.org/10.5281/zenodo.25256682)",
            id="shields_doi",
        ),
        pytest.param(
            "[![Zenodo Concept DOI: 10.5281/zenodo.25256682]"
            "(https://img.shields.io/static/v1?label=DOI&message=10.5281%2Fzenodo.25256682"
            "&color=blue&style=flat-square)](https://doi.org/10.5281/zenodo.25256682)",
            id="shields_doi_pr70",
        ),
    ],
)
def test_release_metadata_accepts_publication_badges_read_only(tmp_path, release_candidate, badge):
    """Accept publication badges during development and release-candidate validation.

    Rules: Owner decision under #44 / PR #70 superseding the first-publication badge
    prohibition, WP04 (read-only metadata validation), WP06 G06/G08, REL-02 (#16).
    """
    root = _copy_disposable_tree(tmp_path / "source")
    args = ["validate", "--root", str(root)]
    if release_candidate:
        _prepare_release_candidate(root, "1.1.0")
        args += ["--tag", "v1.1.0", "--routes", str(_routes_path())]
        maturity_badge = _STABLE_BADGE
        expected_summary = "Software version: 1.1.0; expected tag: v1.1.0"
    else:
        maturity_badge = _DEV_BADGE
        expected_summary = "Software version: 0.0.0.dev1; expected tag: none (development)"

    readme = _read_utf8(root, "README.md")
    _write_utf8(root, "README.md", _replace_once(readme, maturity_badge, f"{maturity_badge}\n{badge}"))
    before = _snapshot_files(root)

    proc = _run_cli(args)

    assert _snapshot_files(root) == before
    assert proc.returncode == 0, proc.stderr
    assert "Source metadata validated (read-only)" in proc.stdout
    assert expected_summary in proc.stdout


# ---------------------------------------------------------------------------
# 6. F2 registered PID inventory regression protection
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "case,match",
    [
        pytest.param("altered_site_binding", "SITE binding", id="altered_site_binding"),
        pytest.param("altered_repo_binding", "REPO binding", id="altered_repo_binding"),
        pytest.param("missing_designated_row_issues", "expected one row for /issues", id="missing_designated_row_issues"),
        pytest.param("missing_designated_row_releases_vxyz", "expected one row for /releases/vX.Y.Z", id="missing_designated_row_releases_vxyz"),
        pytest.param("duplicate_designated_row", "expected one row for /git", id="duplicate_designated_row"),
        pytest.param("wrong_redirect_destination_releases", "/releases/vX.Y.Z must redirect to", id="wrong_redirect_destination_releases"),
        pytest.param("wrong_redirect_destination_pypi", "/pypi must redirect to", id="wrong_redirect_destination_pypi"),
        pytest.param("wrong_http_status_code", "with HTTP 302", id="wrong_http_status_code"),
        pytest.param("malformed_table_header", "malformed designated table", id="malformed_table_header"),
        pytest.param("malformed_table_separator", "malformed designated table", id="malformed_table_separator"),
        pytest.param("swapped_role_purpose_urls", "Git repository identifier", id="swapped_role_purpose_urls"),
        pytest.param("missing_purpose_row", "PyPI distribution page (when available) identifier", id="missing_purpose_row"),
        pytest.param("missing_registered_identifiers_heading", "registered PID inventory: expected exactly one designated field", id="missing_registered_identifiers_heading"),
    ],
)
def test_release_metadata_f2_pid_inventory_regression(tmp_path, case, match):
    """Regression suite for F2: reject corrupted bindings, rows, destinations, status codes or roles without mutation.

    Rules: WP04 (project URLs and registered PID inventory), WP06 G07, REL-02 (#16 F2 acceptance).
    """
    root = _copy_disposable_tree(tmp_path / case)
    pid_path = "documentation/site/reference/persistent-identifiers.md"
    doc = _read_utf8(root, pid_path)

    if case == "altered_site_binding":
        doc = _replace_once(
            doc,
            "- **SITE**: `https://pedropaulofb.github.io/ontouml-directkg`",
            "- **SITE**: `https://example.org/ontouml-directkg`",
        )
    elif case == "altered_repo_binding":
        doc = _replace_once(
            doc,
            "- **REPO**: `https://github.com/pedropaulofb/ontouml-directkg`",
            "- **REPO**: `https://github.com/other/ontouml-directkg`",
        )
    elif case == "missing_designated_row_issues":
        doc = _replace_once(doc, "| `/issues` | Project issue tracker | `REPO/issues` | 302 | GitHub issue tracker |\n", "")
    elif case == "missing_designated_row_releases_vxyz":
        doc = _replace_once(
            doc,
            "| `/releases/vX.Y.Z` | Specific GitHub release | `REPO/releases/tag/vX.Y.Z` | 302 | Matching tag may not exist |\n",
            "",
        )
    elif case == "duplicate_designated_row":
        row = "| `/git` | Source repository | `REPO` | 302 | Project source |"
        doc = _replace_once(doc, row, row + "\n" + row)
    elif case == "wrong_redirect_destination_releases":
        doc = _replace_once(doc, "`REPO/releases/tag/vX.Y.Z`", "`REPO/releases/vX.Y.Z`")
    elif case == "wrong_redirect_destination_pypi":
        doc = _replace_once(doc, "`https://pypi.org/project/ontouml-directkg/`", "`https://pypi.org/project/other-pkg/`")
    elif case == "wrong_http_status_code":
        doc = _replace_once(
            doc,
            "| `/releases/vX.Y.Z` | Specific GitHub release | `REPO/releases/tag/vX.Y.Z` | 302 |",
            "| `/releases/vX.Y.Z` | Specific GitHub release | `REPO/releases/tag/vX.Y.Z` | 301 |",
        )
    elif case == "malformed_table_header":
        doc = _replace_once(
            doc,
            "### Project and distribution identifiers\n\n| PID path / pattern | Resource or purpose | Configured redirect destination | HTTP | Qualification |",
            "### Project and distribution identifiers\n\n| PID path | Resource | Destination | Code | Notes |",
        )
    elif case == "malformed_table_separator":
        doc = _replace_once(
            doc,
            "### Project and distribution identifiers\n\n| PID path / pattern | Resource or purpose | Configured redirect destination | HTTP | Qualification |\n| --- | --- | --- | --- | --- |",
            "### Project and distribution identifiers\n\n| PID path / pattern | Resource or purpose | Configured redirect destination | HTTP | Qualification |\n| -- | -- | -- | -- | -- |",
        )
    elif case == "swapped_role_purpose_urls":
        doc = _replace_once(
            doc,
            "| Git repository | `https://w3id.org/directkg/git` |\n| Project issue tracker | `https://w3id.org/directkg/issues` |",
            "| Git repository | `https://w3id.org/directkg/issues` |\n| Project issue tracker | `https://w3id.org/directkg/git` |",
        )
    elif case == "missing_purpose_row":
        doc = _replace_once(doc, "| PyPI distribution page (when available) | `https://w3id.org/directkg/pypi` |\n", "")
    elif case == "missing_registered_identifiers_heading":
        doc = _replace_once(doc, "## Registered identifiers", "## Identifier list")

    _write_utf8(root, pid_path, doc)
    _assert_run_fails_without_mutation(root, "validate", tag=None, routes=None, match=match)


def test_release_metadata_f2_pid_inventory_accepts_expanded_urls_and_release_rows(tmp_path):
    """Accept expanded full URLs and additional concrete release rows in the PID inventory table.

    Rules: WP04 (registered PID inventory), WP06 G07, REL-02 (#16 F2 acceptance).
    """
    rm = _load_release_metadata()
    root = _prepare_release_candidate(_copy_disposable_tree(tmp_path / "f2_valid"), "1.0.0")
    pid_path = "documentation/site/reference/persistent-identifiers.md"
    doc = _read_utf8(root, pid_path)
    doc = _replace_once(
        doc,
        "| `/releases/vX.Y.Z` | Specific GitHub release | `REPO/releases/tag/vX.Y.Z` | 302 | Matching tag may not exist |",
        (
            "| `/releases/vX.Y.Z` | Specific GitHub release | `https://github.com/pedropaulofb/ontouml-directkg/releases/tag/vX.Y.Z` | 302 | Matching tag may not exist |\n"
            "| `/releases/v1.0.0` | Prepared v1.0.0 release | `REPO/releases/tag/v1.0.0` | 302 | Prepared release row |"
        ),
    )
    _write_utf8(root, pid_path, doc)
    rm.run(root.resolve(), "validate", tag="v1.0.0", routes=_routes_path(), tagged=False)


# ---------------------------------------------------------------------------
# 7. Package, public, runtime, wording, and atomic-failure zero-mutation controls
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "case,command,tag,match",
    [
        pytest.param("tag_version_mismatch", "validate", "v1.0.1", "exact numeric X.Y.Z and matching vX.Y.Z tag", id="tag_version_mismatch"),
        pytest.param("prerelease_release_tag", "validate", "v1.0.0rc1", "exact numeric X.Y.Z and matching vX.Y.Z tag", id="prerelease_release_tag"),
        pytest.param("tag_without_v_prefix", "validate", "1.0.0", "exact numeric X.Y.Z and matching vX.Y.Z tag", id="tag_without_v_prefix"),
        pytest.param("wrong_package_name", "validate", "v1.0.0", "project.name mismatch", id="wrong_package_name"),
        pytest.param("wrong_requires_python", "validate", "v1.0.0", "requires-python must be >=3.12", id="wrong_requires_python"),
        pytest.param("modified_license_digest", "validate", "v1.0.0", "root LICENSE differs", id="modified_license_digest"),
        pytest.param("misaligned_test_requirements_pin", "validate", "v1.0.0", "test runtime dependency pins", id="misaligned_test_requirements_pin"),
        pytest.param("wrong_project_urls", "validate", "v1.0.0", "package role-specific project URLs mismatch", id="wrong_project_urls"),
        pytest.param("wrong_cli_entry_point", "validate", "v1.0.0", "public CLI entry point mismatch", id="wrong_cli_entry_point"),
        pytest.param("wrong_zensical_site_url", "validate", "v1.0.0", "site title or deployment/repository URL mismatch", id="wrong_zensical_site_url"),
        pytest.param("drifted_provenance_software_agent_iri", "validate", "v1.0.0", "RDF software-agent identity", id="drifted_provenance_software_agent_iri"),
        pytest.param("non_literal_runtime_software_version", "validate", "v1.0.0", "expected one literal SOFTWARE_VERSION assignment", id="non_literal_runtime_software_version"),
        pytest.param("drifted_init_version_derivation", "validate", "v1.0.0", "Python version derivation mismatch", id="drifted_init_version_derivation"),
        pytest.param("drifted_cli_version_derivation", "validate", "v1.0.0", "CLI version derivation mismatch", id="drifted_cli_version_derivation"),
        pytest.param("premature_pypi_claim_readme", "validate", "v1.0.0", "premature PyPI publication claim", id="premature_pypi_claim_readme"),
        pytest.param("premature_pypi_claim_cff", "validate", "v1.0.0", "premature PyPI publication claim", id="premature_pypi_claim_cff"),
        pytest.param("wrong_version_pypi_install_command", "validate", "v1.0.0", "does not match package/version", id="wrong_version_pypi_install_command"),
        pytest.param("stale_dev_abstract_cff", "validate", "v1.0.0", "stale development abstract", id="stale_dev_abstract_cff"),
        pytest.param("stale_dev_status_readme", "validate", "v1.0.0", "stale current-version development wording", id="stale_dev_status_readme"),
        pytest.param("stale_dev_availability_index", "validate", "v1.0.0", "stale current-version development wording", id="stale_dev_availability_index"),
        pytest.param("stale_dev_declaration_getting_started", "validate", "v1.0.0", "stale current-version development wording", id="stale_dev_declaration_getting_started"),
        pytest.param("sync_atomic_no_mutation_when_later_target_missing_field", "sync", "v1.0.0", "expected exactly one designated field", id="sync_atomic_no_mutation_when_later_target_missing_field"),
    ],
)
def test_release_metadata_invalid_package_public_and_wording_rejected_without_mutation(
    tmp_path, case, command, tag, match
):
    """Reject inconsistent package, public, runtime, wording, or atomic-sync defects without mutating any file.

    Rules: WP04 (field authority inventory, pre-tag sync/validation), WP06 G06/G08, REL-02 (#16).
    """
    if case == "sync_atomic_no_mutation_when_later_target_missing_field":
        root = _copy_disposable_tree(tmp_path / case)
        _set_package_version(root, "1.0.0")
        # Remove the designated field in the final sync target so sync fails AFTER preparing
        # in-memory edits to CITATION.cff, provenance.py, README.md and index.md.
        _write_utf8(
            root,
            "documentation/site/getting-started.md",
            _replace_once(
                _read_utf8(root, "documentation/site/getting-started.md"),
                "**`0.0.0.dev1`** as the development version.",
                "a version declaration without the designated token.",
            ),
        )
        before = _snapshot_files(root)
        proc = _run_cli(["sync", "--root", str(root), "--tag", tag, "--routes", str(_routes_path())])
        assert proc.returncode == 1
        assert match.lower() in proc.stderr.lower()
        assert _snapshot_files(root) == before
        return

    root = _prepare_release_candidate(_copy_disposable_tree(tmp_path / case), "1.0.0")
    if case == "tag_version_mismatch":
        pass  # tag="v1.0.1" mismatches version="1.0.0"
    elif case == "prerelease_release_tag":
        _write_utf8(
            root,
            "pyproject.toml",
            _replace_once(_read_utf8(root, "pyproject.toml"), 'version = "1.0.0"', 'version = "1.0.0rc1"'),
        )
    elif case == "tag_without_v_prefix":
        pass  # tag="1.0.0" lacks required v prefix
    elif case == "wrong_package_name":
        _write_utf8(
            root,
            "pyproject.toml",
            _replace_once(_read_utf8(root, "pyproject.toml"), 'name = "ontouml-directkg"', 'name = "directkg-other"'),
        )
    elif case == "wrong_requires_python":
        _write_utf8(
            root,
            "pyproject.toml",
            _replace_once(_read_utf8(root, "pyproject.toml"), 'requires-python = ">=3.12"', 'requires-python = ">=3.11"'),
        )
    elif case == "modified_license_digest":
        _write_utf8(root, "LICENSE", _read_utf8(root, "LICENSE") + "\nExtra modified line.\n")
    elif case == "misaligned_test_requirements_pin":
        _write_utf8(
            root,
            "tests/requirements.txt",
            _replace_once(_read_utf8(root, "tests/requirements.txt"), "PyYAML==6.0.4", "PyYAML==6.0.3"),
        )
    elif case == "wrong_project_urls":
        _write_utf8(
            root,
            "pyproject.toml",
            _replace_once(
                _read_utf8(root, "pyproject.toml"),
                'Issues = "https://w3id.org/directkg/issues"',
                'Issues = "https://example.org/issues"',
            ),
        )
    elif case == "wrong_cli_entry_point":
        _write_utf8(
            root,
            "pyproject.toml",
            _replace_once(
                _read_utf8(root, "pyproject.toml"),
                'ontouml-directkg = "ontouml_directkg.cli:main"',
                'directkg = "ontouml_directkg.cli:main"',
            ),
        )
    elif case == "wrong_zensical_site_url":
        _write_utf8(
            root,
            "zensical.toml",
            _replace_once(
                _read_utf8(root, "zensical.toml"),
                'site_url = "https://pedropaulofb.github.io/ontouml-directkg/"',
                'site_url = "https://example.org/site/"',
            ),
        )
    elif case == "drifted_provenance_software_agent_iri":
        _write_utf8(
            root,
            "src/ontouml_directkg/provenance.py",
            _replace_once(
                _read_utf8(root, "src/ontouml_directkg/provenance.py"),
                'software = URIRef("https://github.com/pedropaulofb/ontouml-directkg")',
                'software = URIRef("https://w3id.org/directkg/releases/v1.0.0")',
            ),
        )
    elif case == "non_literal_runtime_software_version":
        _write_utf8(
            root,
            "src/ontouml_directkg/provenance.py",
            _replace_once(
                _read_utf8(root, "src/ontouml_directkg/provenance.py"),
                'SOFTWARE_VERSION = "1.0.0"',
                'SOFTWARE_VERSION = "1.0.0"\nSOFTWARE_VERSION = str("1.0.0")',
            ),
        )
    elif case == "drifted_init_version_derivation":
        _write_utf8(
            root,
            "src/ontouml_directkg/__init__.py",
            _replace_once(
                _read_utf8(root, "src/ontouml_directkg/__init__.py"),
                "from .provenance import SOFTWARE_VERSION as __version__",
                '__version__ = "1.0.0"',
            ),
        )
    elif case == "drifted_cli_version_derivation":
        _write_utf8(
            root,
            "src/ontouml_directkg/cli.py",
            _replace_once(
                _read_utf8(root, "src/ontouml_directkg/cli.py"),
                'parser.add_argument("--version", action="version", version=SOFTWARE_VERSION)',
                'parser.add_argument("--version", action="version", version="1.0.0")',
            ),
        )
    elif case == "premature_pypi_claim_readme":
        _write_utf8(
            root,
            "README.md",
            _read_utf8(root, "README.md") + "\nOntoUML DirectKG is published on PyPI.\n",
        )
    elif case == "premature_pypi_claim_cff":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                "for domain-oriented conversion.",
                "currently available on PyPI.",
            ),
        )
    elif case == "wrong_version_pypi_install_command":
        _write_utf8(
            root,
            "README.md",
            _replace_once(
                _read_utf8(root, "README.md"),
                "python -m pip install ontouml-directkg==1.0.0",
                "python -m pip install ontouml-directkg==9.9.9",
            ),
        )
    elif case == "stale_dev_abstract_cff":
        _write_utf8(
            root,
            "CITATION.cff",
            _replace_once(
                _read_utf8(root, "CITATION.cff"),
                "for domain-oriented conversion.",
                "currently under development.",
            ),
        )
    elif case == "stale_dev_status_readme":
        _write_utf8(
            root,
            "README.md",
            _replace_once(
                _read_utf8(root, "README.md"),
                "> **Current status: Production/Stable release candidate.**",
                "> **Current status: development implementation.**",
            ),
        )
    elif case == "stale_dev_availability_index":
        _write_utf8(
            root,
            "documentation/site/index.md",
            _replace_once(
                _read_utf8(root, "documentation/site/index.md"),
                "**The Python library and CLI release candidate is prepared**",
                "**A development Python library and CLI are available**",
            ),
        )
    elif case == "stale_dev_declaration_getting_started":
        _write_utf8(
            root,
            "documentation/site/getting-started.md",
            _replace_once(
                _read_utf8(root, "documentation/site/getting-started.md"),
                "**`1.0.0`** as the release version.",
                "**`1.0.0`** as the development version.",
            ),
        )

    _assert_run_fails_without_mutation(root, command, tag=tag, routes=_routes_path(), match=match)


# ---------------------------------------------------------------------------
# 8. Protection against modifying tagged releases & tagged-source validation
# ---------------------------------------------------------------------------


def test_release_metadata_tagged_release_protection_and_validation(tmp_path):
    """Validate clean tagged checkout read-only and reject post-tag sync or dirty/mismatched tagged checkouts.

    Rules: WP04 (pre-tag step 5, no post-tag mutation), WP06 G02/G06 & recovery step 5, REL-02 (#16).
    """
    routes = _routes_path()
    repo = _prepare_release_candidate(_copy_disposable_tree(tmp_path / "tagged_repo"), "1.0.0")
    head_sha = _init_git_repo(repo, tag="v1.0.0")
    before = _snapshot_files(repo)

    # 1. Clean annotated-tag checkout validates cleanly via CLI without mutation.
    ok_proc = _run_cli(["validate", "--root", str(repo), "--tag", "v1.0.0", "--routes", str(routes), "--tagged"])
    assert ok_proc.returncode == 0, ok_proc.stderr
    assert f"Validated tagged source commit: {head_sha}" in ok_proc.stdout
    assert "Source metadata validated (read-only)" in ok_proc.stdout
    assert _snapshot_files(repo) == before

    # 2. sync with --tagged is prohibited via CLI without mutation.
    sync_tagged = _run_cli(["sync", "--root", str(repo), "--tag", "v1.0.0", "--routes", str(routes), "--tagged"])
    assert sync_tagged.returncode == 1
    assert "sync is prohibited on tagged source" in sync_tagged.stderr
    assert _snapshot_files(repo) == before

    # 3. sync without --tagged is ALSO prohibited once refs/tags/v1.0.0 exists locally.
    sync_existing = _run_cli(["sync", "--root", str(repo), "--tag", "v1.0.0", "--routes", str(routes)])
    assert sync_existing.returncode == 1
    assert "sync is prohibited after the expected tag exists locally" in sync_existing.stderr
    assert _snapshot_files(repo) == before

    # 4. --tagged without --tag is rejected.
    _assert_run_fails_without_mutation(repo, "validate", tag=None, routes=routes, tagged=True, match="--tagged requires --tag")

    # 5. Subdirectory --root is rejected in tagged mode.
    rm = _load_release_metadata()
    with pytest.raises(rm.MetadataError, match="actual checkout root"):
        rm.run((repo / "src").resolve(), "validate", tag="v1.0.0", routes=routes, tagged=True)

    # 6. Untracked file makes tagged checkout dirty -> rejected.
    untracked = repo / "stray.tmp"
    untracked.write_text("stray\n", encoding="utf-8")
    try:
        _assert_run_fails_without_mutation(
            repo, "validate", tag="v1.0.0", routes=routes, tagged=True, match="tagged source must be clean"
        )
    finally:
        untracked.unlink()

    # 7. Tracked modification makes tagged checkout dirty -> rejected without further mutation.
    readme_orig = _read_utf8(repo, "README.md")
    _write_utf8(repo, "README.md", readme_orig + "\n<!-- dirty -->\n")
    _assert_run_fails_without_mutation(
        repo, "validate", tag="v1.0.0", routes=routes, tagged=True, match="tagged source must be clean"
    )
    _write_utf8(repo, "README.md", readme_orig)

    # 8. Extra commit after tag (HEAD != refs/tags/v1.0.0^{commit}) -> rejected.
    (repo / "POST_TAG_NOTE.txt").write_text("after tag\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(repo), "add", "POST_TAG_NOTE.txt"], check=True, capture_output=True)
    subprocess.run(
        ["git", "-C", str(repo), "-c", "commit.gpgsign=false", "commit", "-m", "Commit past tag"],
        check=True,
        capture_output=True,
    )
    _assert_run_fails_without_mutation(
        repo,
        "validate",
        tag="v1.0.0",
        routes=routes,
        tagged=True,
        match="checked-out HEAD does not match the expected tag",
    )

    # 9. Untagging / missing tag -> rejected.
    untagged = _prepare_release_candidate(_copy_disposable_tree(tmp_path / "untagged_repo"), "1.0.0")
    _init_git_repo(untagged, tag=None)
    _assert_run_fails_without_mutation(
        untagged,
        "validate",
        tag="v1.0.0",
        routes=routes,
        tagged=True,
        match="rev-parse",
    )
