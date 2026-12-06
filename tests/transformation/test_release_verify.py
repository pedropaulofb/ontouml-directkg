"""Permanent regression tests for scripts/release_verify.py (REL-02 / #16 T-REL-VER).

Covers deterministic unit/contract verification and isolated end-to-end
distribution verification under accepted WP04, WP05 (including F1/F2),
WP06 (G02/G05/G06/G07/G08/G09), WP07, and Issue #16 requirements:

- Exact source identity and clean source export without mutating the checkout.
- Wheel and source distribution construction contract and artifact identity.
- Archive inventory, path safety, contents, and byte-level integrity.
- Distribution core metadata consistency and runtime/tooling dependency isolation.
- Apache-2.0 licence inclusion and SHA-256 integrity.
- Wheel WHEEL, entry_points.txt, and RECORD cryptographic/size validation.
- Source distribution PKG-INFO parity and buildability (`--no-binary`) checks.
- Strict Twine validation and actual functioning Markdown rendering (`comrak`
  backend, WP05 F2) with rendered hyperlink/image validation (WP05 F1).
- Release manifest, optional evidence retention, GNU SHA256SUMS.txt generation,
  fail-closed rejection of invalid/corrupted artifacts, and CLI exit contracts.
- Single isolated end-to-end build, archive inspection, dual clean-venv
  installation, Python API/CLI version & RDF/provenance/DKGM execution,
  cross-interface and cross-distribution RDF isomorphism, and bundle retention.

Deterministic unit/contract tests (`-k 'not e2e'`) run strictly offline against
disposable repositories and synthetic archives with zero network access or
redundant distribution builds. The single end-to-end test (`-k 'e2e'`) performs
one full distribution build and clean virtual environment installations (which
acquire build/runtime packages via pip unless a local wheelhouse is provided via
pip environment variables, without contacting any publication service).

Release-tooling dependencies (scripts/requirements-release.txt) remain isolated
from converter runtime and development-test dependencies (pyproject.toml and
tests/requirements.txt). When those isolated dependencies are absent—such as in
the converter-only nine-job compatibility matrix—this module collects all node
IDs deterministically and skips execution cleanly without affecting converter
tests.
"""

from __future__ import annotations

import base64
import csv
from email.parser import Parser
from hashlib import sha256
import importlib.util
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import textwrap
import venv
import warnings
import zipfile

import pytest
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.compare import isomorphic
from rdflib.namespace import DCTERMS, OWL, PROV, RDF


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "scripts" / "release_verify.py"
PUBLISH_SCRIPT_PATH = REPO_ROOT / "scripts" / "release_publish.py"

_RELEASE_VERIFY_DEP_MODULES = (
    "build",
    "comrak",
    "packaging",
    "readme_renderer",
    "twine",
)


def _missing_release_verify_deps() -> tuple[str, ...]:
    missing: list[str] = []
    for mod in _RELEASE_VERIFY_DEP_MODULES:
        try:
            spec = importlib.util.find_spec(mod)
        except ModuleNotFoundError:
            spec = None
        if spec is None:
            missing.append(mod)
    return tuple(missing)


_MISSING_RELEASE_VERIFY_DEPS = _missing_release_verify_deps()

pytestmark = pytest.mark.skipif(
    bool(_MISSING_RELEASE_VERIFY_DEPS),
    reason=(
        "Requires isolated release-tooling dependencies from scripts/requirements-release.txt; "
        f"missing: {', '.join(_MISSING_RELEASE_VERIFY_DEPS)}"
    ),
)

_RELEASE_VERIFY_MODULE = None


def _load_release_verify():
    """Import scripts/release_verify.py lazily once release deps are verified."""
    global _RELEASE_VERIFY_MODULE
    if _RELEASE_VERIFY_MODULE is None:
        spec = importlib.util.spec_from_file_location("_directkg_release_verify", SCRIPT_PATH)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _RELEASE_VERIFY_MODULE = module
    return _RELEASE_VERIFY_MODULE


_APACHE_LICENSE_BYTES = (REPO_ROOT / "LICENSE").read_bytes()
_APACHE_LICENSE_SHA256 = "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"

_DEFAULT_SUMMARY = (
    "Independent Python library and CLI for transforming supported OntoUML "
    "models into domain-oriented RDF/OWL ontologies."
)

_DEFAULT_KEYWORDS = [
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

_DEFAULT_CLASSIFIERS = [
    "Development Status :: 5 - Production/Stable",
    "Environment :: Console",
    "Intended Audience :: Developers",
    "Intended Audience :: Science/Research",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
    "Programming Language :: Python :: 3.14",
    "Topic :: Scientific/Engineering",
    "Topic :: Software Development :: Libraries :: Python Modules",
]

_DEFAULT_URLS = {
    "Homepage": "https://w3id.org/directkg/",
    "Documentation": "https://w3id.org/directkg/docs",
    "Repository": "https://w3id.org/directkg/git",
    "Issues": "https://w3id.org/directkg/issues",
    "DKGM Vocabulary": "https://w3id.org/directkg/vocab/dkgm/docs",
}

_TEMPLATE_README = textwrap.dedent(
    """\
    # OntoUML DirectKG

    [![License: Apache-2.0](https://img.shields.io/github/license/pedropaulofb/ontouml-directkg?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/blob/main/LICENSE)
    [![Project stage: Production/Stable](https://img.shields.io/badge/status-Production%2FStable-brightgreen?style=flat-square)](https://github.com/pedropaulofb/ontouml-directkg/blob/main/documentation/site/getting-started.md)

    <p align="center"><img src="https://raw.githubusercontent.com/pedropaulofb/ontouml-directkg/f4fa4cb58ed87469dddc2e73930ed9772e3545c9/branding/ontouml-directkg-logo-transparent.png" alt="OntoUML DirectKG logo" width="480"></p>

    **OntoUML DirectKG** transforms supported OntoUML JSON models into domain-oriented RDF/OWL ontologies.

    See [Getting started](#getting-started) and the [documentation](https://w3id.org/directkg/docs).

    ## Getting started

    Install from a verified distribution archive and run `ontouml-directkg --version`.
    """
)


def _sha256_bytes(data: bytes) -> str:
    return sha256(data).hexdigest()


def _record_hash(data: bytes) -> str:
    return "sha256=" + base64.urlsafe_b64encode(sha256(data).digest()).rstrip(b"=").decode("ascii")


def _tree_digests(root: Path) -> dict[str, str]:
    """Snapshot relative paths (excluding .git) to SHA-256 digests to verify zero mutation."""
    digests: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if ".git" in rel.parts:
            continue
        if path.is_symlink():
            digests[rel.as_posix()] = f"symlink->{os.readlink(path)}"
        elif path.is_file():
            digests[rel.as_posix()] = _sha256_bytes(path.read_bytes())
    return digests


def _git(repo: Path, *args: str) -> str:
    proc = subprocess.run(
        [
            "git",
            "-C",
            str(repo),
            "-c",
            "commit.gpgsign=false",
            "-c",
            "tag.gpgsign=false",
            *args,
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, f"git {' '.join(args)} failed: {proc.stderr}"
    return proc.stdout.strip()


def _render_pyproject_toml(
    *,
    name: str = "ontouml-directkg",
    version: str = "1.0.0",
    raw_version_literal: str | None = None,
    summary: str = _DEFAULT_SUMMARY,
    requires_python: str = ">=3.12",
    dependencies: list[str] | None = None,
) -> str:
    deps = ["rdflib==7.6.0", "PyYAML==6.0.4"] if dependencies is None else dependencies
    version_expr = raw_version_literal if raw_version_literal is not None else json.dumps(version)
    kw_lines = "\n".join(f"    {json.dumps(k)}," for k in _DEFAULT_KEYWORDS)
    cl_lines = "\n".join(f"    {json.dumps(c)}," for c in _DEFAULT_CLASSIFIERS)
    deps_expr = ", ".join(json.dumps(d) for d in deps)
    return textwrap.dedent(
        f"""\
        [build-system]
        requires = ["setuptools>=77"]
        build-backend = "setuptools.build_meta"

        [project]
        name = {json.dumps(name)}
        version = {version_expr}
        description = {json.dumps(summary)}
        readme = "README.md"
        requires-python = {json.dumps(requires_python)}
        license = "Apache-2.0"
        license-files = ["LICENSE"]

        authors = [
            {{ name = "Pedro Paulo Favato Barcelos" }},
        ]

        keywords = [
        {kw_lines}
        ]

        classifiers = [
        {cl_lines}
        ]

        dependencies = [{deps_expr}]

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
    )


def _sample_project_dict(version: str = "1.0.0") -> dict:
    return {
        "name": "ontouml-directkg",
        "version": version,
        "description": _DEFAULT_SUMMARY,
        "keywords": list(_DEFAULT_KEYWORDS),
        "classifiers": list(_DEFAULT_CLASSIFIERS),
        "urls": dict(_DEFAULT_URLS),
    }


def _render_core_metadata(
    *,
    name: str = "ontouml-directkg",
    version: str = "1.0.0",
    summary: str = _DEFAULT_SUMMARY,
    author: str = "Pedro Paulo Favato Barcelos",
    license_expression: str = "Apache-2.0",
    license_files: list[str] | None = None,
    requires_python: str = ">=3.12",
    requires_dist: list[str] | None = None,
    keywords: list[str] | None = None,
    classifiers: list[str] | None = None,
    project_urls: list[str] | None = None,
    content_type: str = "text/markdown",
    description: str = _TEMPLATE_README,
) -> str:
    lic_files = ["LICENSE"] if license_files is None else license_files
    reqs = ["rdflib==7.6.0", "PyYAML==6.0.4"] if requires_dist is None else requires_dist
    kws = list(_DEFAULT_KEYWORDS) if keywords is None else keywords
    cls = list(_DEFAULT_CLASSIFIERS) if classifiers is None else classifiers
    urls = (
        [f"{k}, {v}" for k, v in _DEFAULT_URLS.items()]
        if project_urls is None
        else project_urls
    )
    lines = [
        "Metadata-Version: 2.4",
        f"Name: {name}",
        f"Version: {version}",
        f"Summary: {summary}",
        f"Author: {author}",
        f"License-Expression: {license_expression}",
    ]
    for lf in lic_files:
        lines.append(f"License-File: {lf}")
    lines.append(f"Requires-Python: {requires_python}")
    for req in reqs:
        lines.append(f"Requires-Dist: {req}")
    if kws:
        lines.append(f"Keywords: {','.join(kws)}")
    for cl in cls:
        lines.append(f"Classifier: {cl}")
    for url in urls:
        lines.append(f"Project-URL: {url}")
    lines.append(f"Description-Content-Type: {content_type}")
    return "\n".join(lines) + "\n\n" + description


def _make_disposable_source_tree(
    root: Path,
    *,
    version: str = "1.0.0",
    raw_version_literal: str | None = None,
    name: str = "ontouml-directkg",
    readme_text: str = _TEMPLATE_README,
    license_bytes: bytes = _APACHE_LICENSE_BYTES,
    modules: dict[str, bytes] | None = None,
    copy_real_src: bool = False,
) -> dict[str, bytes]:
    root.mkdir(parents=True, exist_ok=True)
    (root / "pyproject.toml").write_text(
        _render_pyproject_toml(
            name=name,
            version=version,
            raw_version_literal=raw_version_literal,
        ),
        encoding="utf-8",
    )
    (root / "README.md").write_text(readme_text, encoding="utf-8")
    (root / "LICENSE").write_bytes(license_bytes)
    pkg_dir = root / "src" / "ontouml_directkg"
    if copy_real_src:
        shutil.copytree(
            REPO_ROOT / "src" / "ontouml_directkg",
            pkg_dir,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info"),
        )
        # Decouple disposable candidate version from live REPO_ROOT version.
        prov_path = pkg_dir / "provenance.py"
        prov_text = prov_path.read_text(encoding="utf-8")
        updated_prov, count = re.subn(
            r'^SOFTWARE_VERSION\s*=\s*"[^"]*"$',
            f'SOFTWARE_VERSION = "{version}"',
            prov_text,
            flags=re.MULTILINE,
        )
        assert count == 1, "Expected single SOFTWARE_VERSION declaration in provenance.py"
        prov_path.write_text(updated_prov, encoding="utf-8")
        return {
            p.relative_to(pkg_dir).as_posix(): p.read_bytes()
            for p in sorted(pkg_dir.rglob("*.py"))
        }

    pkg_dir.mkdir(parents=True, exist_ok=True)
    mods = (
        {
            "__init__.py": f'__version__ = "{version}"\n'.encode("utf-8"),
            "cli.py": b"def main() -> int:\n    return 0\n",
        }
        if modules is None
        else modules
    )
    for rel, content in mods.items():
        target = pkg_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    return mods


def _init_git_repo(
    repo: Path,
    *,
    tag: str | None = "v1.0.0",
    annotated: bool = True,
) -> tuple[str, str | None]:
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.name", "DirectKG Test")
    _git(repo, "config", "user.email", "directkg-test@example.invalid")
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", f"Initial commit ({tag or 'untagged'})")
    commit_sha = _git(repo, "rev-parse", "HEAD")
    tag_sha: str | None = None
    if tag is not None:
        if annotated:
            _git(repo, "tag", "-a", tag, "-m", f"Release {tag}")
        else:
            _git(repo, "tag", tag)
        tag_sha = _git(repo, "rev-parse", "--verify", f"refs/tags/{tag}")
    return commit_sha, tag_sha


def _build_synthetic_wheel(
    wheel_path: Path,
    *,
    version: str = "1.0.0",
    source_modules: dict[str, bytes],
    metadata_bytes: bytes,
    license_bytes: bytes = _APACHE_LICENSE_BYTES,
    wheel_text: str | None = None,
    entry_points_text: str | None = None,
    top_level_text: str = "ontouml_directkg\n",
    extra_files: dict[str, bytes] | None = None,
    omit_files: set[str] | None = None,
    duplicate_entry: tuple[str, bytes] | None = None,
    record_override: str | None = None,
    record_mutator=None,
    compression: int = zipfile.ZIP_DEFLATED,
) -> None:
    dist_info = f"ontouml_directkg-{version}.dist-info"
    default_wheel = (
        "Wheel-Version: 1.0\n"
        "Generator: synthetic-test\n"
        "Root-Is-Purelib: true\n"
        "Tag: py3-none-any\n"
    )
    default_ep = "[console_scripts]\nontouml-directkg = ontouml_directkg.cli:main\n"

    members: dict[str, bytes] = {
        f"ontouml_directkg/{rel}": data for rel, data in source_modules.items()
    }
    members[f"{dist_info}/METADATA"] = metadata_bytes
    members[f"{dist_info}/WHEEL"] = (default_wheel if wheel_text is None else wheel_text).encode("utf-8")
    members[f"{dist_info}/entry_points.txt"] = (
        default_ep if entry_points_text is None else entry_points_text
    ).encode("utf-8")
    members[f"{dist_info}/top_level.txt"] = top_level_text.encode("utf-8")
    members[f"{dist_info}/licenses/LICENSE"] = license_bytes
    if extra_files:
        members.update(extra_files)
    if omit_files:
        for key in omit_files:
            members.pop(key, None)

    record_name = f"{dist_info}/RECORD"
    if record_override is not None:
        record_bytes = record_override.encode("utf-8")
    else:
        rows = [
            [name, _record_hash(data), str(len(data))]
            for name, data in sorted(members.items())
        ]
        rows.append([record_name, "", ""])
        if record_mutator is not None:
            rows = record_mutator(rows)
        buf = StringIO()
        csv.writer(buf, lineterminator="\n").writerows(rows)
        record_bytes = buf.getvalue().encode("utf-8")

    wheel_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(wheel_path, "w", compression=compression) as zf:
        for name, data in sorted(members.items()):
            zf.writestr(name, data)
        if duplicate_entry is not None:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", UserWarning)
                zf.writestr(duplicate_entry[0], duplicate_entry[1])
        zf.writestr(record_name, record_bytes)


def _build_synthetic_sdist(
    sdist_path: Path,
    *,
    version: str = "1.0.0",
    source_root: Path,
    source_modules: dict[str, bytes],
    pkg_info_bytes: bytes,
    egg_pkg_info_bytes: bytes | None = None,
    prefix: str | None = None,
    override_files: dict[str, bytes] | None = None,
    extra_files: dict[str, bytes] | None = None,
    omit_files: set[str] | None = None,
    raw_members: list[tuple[str, bytes, int, str | None]] | None = None,
    duplicate_entry: tuple[str, bytes] | None = None,
) -> None:
    top_prefix = f"ontouml_directkg-{version}/" if prefix is None else prefix
    egg_info = "src/ontouml_directkg.egg-info"
    files: dict[str, bytes] = {
        "LICENSE": (source_root / "LICENSE").read_bytes(),
        "PKG-INFO": pkg_info_bytes,
        "README.md": (source_root / "README.md").read_bytes(),
        "pyproject.toml": (source_root / "pyproject.toml").read_bytes(),
        "setup.cfg": b"[egg_info]\ntag_build = \ntag_date = 0\n",
        f"{egg_info}/PKG-INFO": pkg_info_bytes if egg_pkg_info_bytes is None else egg_pkg_info_bytes,
        f"{egg_info}/SOURCES.txt": b"LICENSE\nREADME.md\npyproject.toml\n",
        f"{egg_info}/dependency_links.txt": b"\n",
        f"{egg_info}/entry_points.txt": b"[console_scripts]\nontouml-directkg = ontouml_directkg.cli:main\n",
        f"{egg_info}/requires.txt": b"rdflib==7.6.0\nPyYAML==6.0.4\n",
        f"{egg_info}/top_level.txt": b"ontouml_directkg\n",
    }
    for rel, data in source_modules.items():
        files[f"src/ontouml_directkg/{rel}"] = data
    if override_files:
        files.update(override_files)
    if extra_files:
        files.update(extra_files)
    if omit_files:
        for key in omit_files:
            files.pop(key, None)

    sdist_path.parent.mkdir(parents=True, exist_ok=True)
    with tarfile.open(sdist_path, "w:gz") as tf:
        if top_prefix.endswith("/"):
            dir_info = tarfile.TarInfo(name=top_prefix.rstrip("/"))
            dir_info.type = tarfile.DIRTYPE
            dir_info.mode = 0o755
            tf.addfile(dir_info)
        for rel, data in sorted(files.items()):
            info = tarfile.TarInfo(name=f"{top_prefix}{rel}")
            info.size = len(data)
            info.mode = 0o644
            tf.addfile(info, BytesIO(data))
        if duplicate_entry is not None:
            info = tarfile.TarInfo(name=f"{top_prefix}{duplicate_entry[0]}")
            info.size = len(duplicate_entry[1])
            info.mode = 0o644
            tf.addfile(info, BytesIO(duplicate_entry[1]))
        if raw_members:
            for raw_name, raw_data, raw_type, linkname in raw_members:
                info = tarfile.TarInfo(name=raw_name)
                info.type = raw_type
                if linkname is not None:
                    info.linkname = linkname
                info.size = len(raw_data) if raw_type == tarfile.REGTYPE else 0
                info.mode = 0o644
                tf.addfile(info, BytesIO(raw_data) if raw_type == tarfile.REGTYPE else None)


def _clean_subprocess_env(extra: dict[str, str] | None = None) -> dict[str, str]:
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"PYTHONPATH", "PYTHONHOME"}
    }
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if extra:
        env.update(extra)
    return env


def _run_verify_cli(*cli_args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), *cli_args],
        capture_output=True,
        text=True,
        env=_clean_subprocess_env(env),
        check=False,
    )


# ============================================================================
# 1. Exact source identity and clean source export
# ============================================================================


@pytest.mark.parametrize(
    ("case_id", "version", "tag", "tagged", "allow_dev", "use_git", "annotated", "expected_tag_type"),
    [
        pytest.param("tagged_annotated_release_1_0_0", "1.0.0", "v1.0.0", True, False, True, True, "tag", id="tagged_annotated_release_1_0_0"),
        pytest.param("tagged_lightweight_release_2_3_4", "2.3.4", "v2.3.4", True, False, True, False, "commit", id="tagged_lightweight_release_2_3_4"),
        pytest.param("untagged_numeric_release_without_tagged_flag", "1.0.0", "v1.0.0", False, False, True, False, None, id="untagged_numeric_release_without_tagged_flag"),
        pytest.param("allow_dev_in_git_repo", "0.0.0.dev1", None, False, True, True, False, None, id="allow_dev_in_git_repo"),
        pytest.param("allow_dev_in_non_git_directory", "1.0.1.dev0", None, False, True, False, False, None, id="allow_dev_in_non_git_directory"),
    ],
)
def test_release_verify_check_source_identity_valid_modes(
    tmp_path: Path,
    case_id: str,
    version: str,
    tag: str | None,
    tagged: bool,
    allow_dev: bool,
    use_git: bool,
    annotated: bool,
    expected_tag_type: str | None,
) -> None:
    """Rules: WP04 (version/tag identity), WP06 G02, REL-02 (#16)."""
    rv = _load_release_verify()
    root = tmp_path / case_id
    _make_disposable_source_tree(root, version=version)

    commit_sha: str | None = None
    tag_sha: str | None = None
    if use_git:
        commit_sha, tag_sha = _init_git_repo(root, tag=tag if tagged else None, annotated=annotated)

    before = _tree_digests(root)
    identity = rv.check_source_identity(root.resolve(), tag, tagged=tagged, allow_dev=allow_dev)

    assert identity["version"] == version
    assert identity["tag"] == tag
    assert identity["tagged"] is tagged
    assert identity["commit_sha"] == commit_sha
    assert identity["tag_object_sha"] == (tag_sha if tagged else None)
    assert identity["tag_object_type"] == expected_tag_type
    assert _tree_digests(root) == before


@pytest.mark.parametrize(
    "case_id",
    [
        "missing_pyproject_toml",
        "wrong_project_name",
        "non_string_version",
        "invalid_pep440_version",
        "non_canonical_pep440_version",
        "tagged_without_tag",
        "allow_dev_combined_with_tagged",
        "allow_dev_combined_with_tag",
        "tag_missing_v_prefix",
        "tag_version_mismatch",
        "prerelease_version_rejected_for_release_tag",
        "dev_version_rejected_for_release_tag",
        "leading_zero_version_rejected",
        "missing_tag_without_allow_dev",
        "numeric_version_rejected_with_allow_dev",
        "tagged_missing_git_tag",
        "tagged_head_differs_from_tag_commit",
        "tagged_dirty_tracked_file",
        "tagged_dirty_untracked_file",
        "tagged_non_git_directory",
        "tagged_git_subdirectory",
    ],
)
def test_release_verify_check_source_identity_rejects_invalid_and_mismatched(
    tmp_path: Path,
    case_id: str,
) -> None:
    """Rules: WP04 (version/tag identity), WP06 G02 & recovery step 5, REL-02 (#16)."""
    rv = _load_release_verify()
    root = tmp_path / case_id
    tag: str | None = "v1.0.0"
    tagged = False
    allow_dev = False
    expected_match = ""

    if case_id == "missing_pyproject_toml":
        root.mkdir()
        expected_match = r"pyproject\.toml not found"
    elif case_id == "wrong_project_name":
        _make_disposable_source_tree(root, name="other-package", version="1.0.0")
        expected_match = r"Unexpected project\.name"
    elif case_id == "non_string_version":
        _make_disposable_source_tree(root, version="1.0.0", raw_version_literal="100")
        expected_match = r"project\.version must be a string"
    elif case_id == "invalid_pep440_version":
        _make_disposable_source_tree(root, version="not-a-version")
        expected_match = r"Invalid PEP 440 version"
    elif case_id == "non_canonical_pep440_version":
        _make_disposable_source_tree(root, version="1.0.0-dev1")
        tag = None
        allow_dev = True
        expected_match = r"canonical PEP 440"
    elif case_id == "tagged_without_tag":
        _make_disposable_source_tree(root, version="1.0.0")
        tag = None
        tagged = True
        expected_match = r"--tagged requires --tag"
    elif case_id == "allow_dev_combined_with_tagged":
        _make_disposable_source_tree(root, version="1.0.0")
        tagged = True
        allow_dev = True
        expected_match = r"--allow-dev cannot be combined with --tagged"
    elif case_id == "allow_dev_combined_with_tag":
        _make_disposable_source_tree(root, version="1.0.0")
        allow_dev = True
        expected_match = r"--allow-dev cannot be combined with --tag"
    elif case_id == "tag_missing_v_prefix":
        _make_disposable_source_tree(root, version="1.0.0")
        tag = "1.0.0"
        expected_match = r"numeric X\.Y\.Z matching tag vX\.Y\.Z"
    elif case_id == "tag_version_mismatch":
        _make_disposable_source_tree(root, version="1.0.0")
        tag = "v1.0.1"
        expected_match = r"numeric X\.Y\.Z matching tag vX\.Y\.Z"
    elif case_id == "prerelease_version_rejected_for_release_tag":
        _make_disposable_source_tree(root, version="1.0.0rc1")
        tag = "v1.0.0rc1"
        expected_match = r"numeric X\.Y\.Z matching tag vX\.Y\.Z"
    elif case_id == "dev_version_rejected_for_release_tag":
        _make_disposable_source_tree(root, version="0.0.0.dev1")
        tag = "v0.0.0.dev1"
        expected_match = r"numeric X\.Y\.Z matching tag vX\.Y\.Z"
    elif case_id == "leading_zero_version_rejected":
        _make_disposable_source_tree(root, version="01.0.0")
        tag = "v01.0.0"
        expected_match = r"canonical PEP 440|numeric X\.Y\.Z"
    elif case_id == "missing_tag_without_allow_dev":
        _make_disposable_source_tree(root, version="0.0.0.dev1")
        tag = None
        allow_dev = False
        expected_match = r"requires --tag vX\.Y\.Z"
    elif case_id == "numeric_version_rejected_with_allow_dev":
        _make_disposable_source_tree(root, version="1.0.0")
        tag = None
        allow_dev = True
        expected_match = r"requires --tag vX\.Y\.Z"
    elif case_id == "tagged_missing_git_tag":
        _make_disposable_source_tree(root, version="1.0.0")
        _init_git_repo(root, tag=None)
        tagged = True
        expected_match = r"refs/tags/v1\.0\.0"
    elif case_id == "tagged_head_differs_from_tag_commit":
        _make_disposable_source_tree(root, version="1.0.0")
        _init_git_repo(root, tag="v1.0.0", annotated=True)
        (root / "README.md").write_text(_TEMPLATE_README + "\nExtra commit.\n", encoding="utf-8")
        _git(root, "add", "README.md")
        _git(root, "commit", "-m", "Post-tag commit")
        tagged = True
        expected_match = r"does not match refs/tags/v1\.0\.0"
    elif case_id == "tagged_dirty_tracked_file":
        _make_disposable_source_tree(root, version="1.0.0")
        _init_git_repo(root, tag="v1.0.0", annotated=True)
        (root / "README.md").write_text(_TEMPLATE_README + "\nDirty edit.\n", encoding="utf-8")
        tagged = True
        expected_match = r"Tagged source checkout must be clean"
    elif case_id == "tagged_dirty_untracked_file":
        _make_disposable_source_tree(root, version="1.0.0")
        _init_git_repo(root, tag="v1.0.0", annotated=True)
        (root / "untracked.tmp").write_text("scratch\n", encoding="utf-8")
        tagged = True
        expected_match = r"Tagged source checkout must be clean"
    elif case_id == "tagged_non_git_directory":
        # G02: --tagged requires an actual git checkout matching refs/tags/<tag>.
        _make_disposable_source_tree(root, version="1.0.0")
        tagged = True
        expected_match = r"(?i)git|repository|checkout|tagged"
    elif case_id == "tagged_git_subdirectory":
        # G02: --tagged must reject a subdirectory inside a git repo rather than bypassing tag checks.
        parent_repo = tmp_path / "parent_repo"
        sub = parent_repo / "sub"
        _make_disposable_source_tree(sub, version="1.0.0")
        _init_git_repo(parent_repo, tag=None)
        root = sub
        tagged = True
        expected_match = r"(?i)git checkout root|toplevel|git|tagged"
    else:
        raise AssertionError(f"Unhandled case_id: {case_id}")

    before = _tree_digests(root)
    with pytest.raises(rv.VerificationError, match=expected_match):
        rv.check_source_identity(root.resolve(), tag, tagged=tagged, allow_dev=allow_dev)
    assert _tree_digests(root) == before


@pytest.mark.parametrize(
    "case_id",
    [
        "clean_git_repo_uses_git_archive_and_omits_ignored_files",
        "dirty_dev_git_repo_copies_only_build_inputs_without_mutation",
        "non_git_dev_directory_copies_only_build_inputs",
        "tagged_export_fails_closed_outside_git_repo",
    ],
)
def test_release_verify_export_clean_source_preserves_checkout_and_isolates_inputs(
    tmp_path: Path,
    case_id: str,
) -> None:
    """Rules: WP05 (clean source export), WP06 G05, REL-02 (#16)."""
    rv = _load_release_verify()
    root = tmp_path / "src_repo"
    dest = tmp_path / "exported" / "source"

    if case_id == "clean_git_repo_uses_git_archive_and_omits_ignored_files":
        _make_disposable_source_tree(root, version="1.0.0")
        (root / ".gitignore").write_text("*.ignored\n", encoding="utf-8")
        _init_git_repo(root, tag="v1.0.0", annotated=True)
        (root / "local.ignored").write_text("do not export\n", encoding="utf-8")
        before = _tree_digests(root)

        rv.export_clean_source(root, dest, tagged=True)

        assert (dest / "pyproject.toml").is_file()
        assert (dest / "LICENSE").is_file()
        assert (dest / "src" / "ontouml_directkg" / "__init__.py").is_file()
        assert not (dest / "local.ignored").exists()
        assert not (dest.parent / "source-export.tar").exists()
        assert _tree_digests(root) == before

    elif case_id == "dirty_dev_git_repo_copies_only_build_inputs_without_mutation":
        _make_disposable_source_tree(root, version="0.0.0.dev1")
        _init_git_repo(root, tag=None)
        (root / "README.md").write_text(_TEMPLATE_README + "\nUncommitted dev edit.\n", encoding="utf-8")
        (root / "tests").mkdir()
        (root / "tests" / "test_dummy.py").write_text("def test_x(): pass\n", encoding="utf-8")
        pycache = root / "src" / "ontouml_directkg" / "__pycache__"
        pycache.mkdir()
        (pycache / "mod.pyc").write_bytes(b"\x00\x01")
        egg_info = root / "src" / "ontouml_directkg.egg-info"
        egg_info.mkdir()
        (egg_info / "PKG-INFO").write_text("stale\n", encoding="utf-8")
        before = _tree_digests(root)

        rv.export_clean_source(root, dest, tagged=False)

        exported_files = sorted(p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file())
        assert exported_files == [
            "LICENSE",
            "README.md",
            "pyproject.toml",
            "src/ontouml_directkg/__init__.py",
            "src/ontouml_directkg/cli.py",
        ]
        assert "Uncommitted dev edit." in (dest / "README.md").read_text(encoding="utf-8")
        assert _tree_digests(root) == before

    elif case_id == "non_git_dev_directory_copies_only_build_inputs":
        _make_disposable_source_tree(root, version="0.0.0.dev1")
        (root / "notes.txt").write_text("unrelated\n", encoding="utf-8")
        pycache = root / "src" / "ontouml_directkg" / "__pycache__"
        pycache.mkdir()
        (pycache / "mod.pyc").write_bytes(b"\x00\x01")
        before = _tree_digests(root)

        rv.export_clean_source(root, dest, tagged=False)

        exported_files = sorted(p.relative_to(dest).as_posix() for p in dest.rglob("*") if p.is_file())
        assert exported_files == [
            "LICENSE",
            "README.md",
            "pyproject.toml",
            "src/ontouml_directkg/__init__.py",
            "src/ontouml_directkg/cli.py",
        ]
        assert _tree_digests(root) == before

    elif case_id == "tagged_export_fails_closed_outside_git_repo":
        _make_disposable_source_tree(root, version="1.0.0")
        before = _tree_digests(root)
        with pytest.raises(rv.VerificationError, match=r"git archive failed"):
            rv.export_clean_source(root, dest, tagged=True)
        assert _tree_digests(root) == before
    else:
        raise AssertionError(f"Unhandled case_id: {case_id}")


@pytest.mark.parametrize(
    "case_id",
    [
        "discovers_nested_py_modules_and_ignores_non_py",
        "missing_package_directory_fails_closed",
        "empty_package_directory_without_py_files_fails_closed",
    ],
)
def test_release_verify_inventory_source_modules_valid_and_failure_cases(
    tmp_path: Path,
    case_id: str,
) -> None:
    """Rules: WP05 (archive inventory baseline), WP06 G05, REL-02 (#16)."""
    rv = _load_release_verify()
    root = tmp_path / case_id

    if case_id == "discovers_nested_py_modules_and_ignores_non_py":
        mods = _make_disposable_source_tree(
            root,
            modules={
                "__init__.py": b"__version__ = '1.0.0'\n",
                "sub/helper.py": b"VALUE = 1\n",
            },
        )
        (root / "src" / "ontouml_directkg" / "README.md").write_text("docs\n", encoding="utf-8")
        found = rv.inventory_source_modules(root)
        assert found == mods
        assert "README.md" not in found
    elif case_id == "missing_package_directory_fails_closed":
        root.mkdir()
        with pytest.raises(rv.VerificationError, match=r"Missing package directory"):
            rv.inventory_source_modules(root)
    elif case_id == "empty_package_directory_without_py_files_fails_closed":
        (root / "src" / "ontouml_directkg").mkdir(parents=True)
        (root / "src" / "ontouml_directkg" / "README.md").write_text("not py\n", encoding="utf-8")
        with pytest.raises(rv.VerificationError, match=r"No production \.py modules found"):
            rv.inventory_source_modules(root)
    else:
        raise AssertionError(f"Unhandled case_id: {case_id}")


# ============================================================================
# 2. Wheel and source distribution construction contract
# ============================================================================


@pytest.mark.parametrize(
    "case_id",
    [
        "accepts_exact_expected_wheel_and_sdist_names",
        "rejects_missing_sdist",
        "rejects_missing_wheel",
        "rejects_unexpected_extra_artifact_in_dist_dir",
        "rejects_wrong_version_artifact_name",
        "propagates_build_command_failure",
    ],
)
def test_release_verify_build_distributions_contract_and_rejections(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    case_id: str,
) -> None:
    """Rules: WP05 (single wheel/sdist build identity), WP06 G05, REL-02 (#16)."""
    rv = _load_release_verify()
    clean_source = tmp_path / "source"
    clean_source.mkdir()
    dist_dir = tmp_path / "dist"
    version = "1.0.0"
    recorded_cmds: list[list[str]] = []

    def fake_run_cmd(cmd: list[str], *, cwd=None, env=None, label: str):
        recorded_cmds.append(list(cmd))
        if case_id == "propagates_build_command_failure":
            raise rv.VerificationError(f"{label} failed (exit 1): build backend error")
        if case_id == "accepts_exact_expected_wheel_and_sdist_names":
            (dist_dir / f"ontouml_directkg-{version}-py3-none-any.whl").write_bytes(b"whl")
            (dist_dir / f"ontouml_directkg-{version}.tar.gz").write_bytes(b"sdist")
        elif case_id == "rejects_missing_sdist":
            (dist_dir / f"ontouml_directkg-{version}-py3-none-any.whl").write_bytes(b"whl")
        elif case_id == "rejects_missing_wheel":
            (dist_dir / f"ontouml_directkg-{version}.tar.gz").write_bytes(b"sdist")
        elif case_id == "rejects_unexpected_extra_artifact_in_dist_dir":
            (dist_dir / f"ontouml_directkg-{version}-py3-none-any.whl").write_bytes(b"whl")
            (dist_dir / f"ontouml_directkg-{version}.tar.gz").write_bytes(b"sdist")
            (dist_dir / "extra.txt").write_bytes(b"rogue")
        elif case_id == "rejects_wrong_version_artifact_name":
            (dist_dir / "ontouml_directkg-1.0.1-py3-none-any.whl").write_bytes(b"whl")
            (dist_dir / f"ontouml_directkg-{version}.tar.gz").write_bytes(b"sdist")
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(rv, "run_cmd", fake_run_cmd)

    if case_id == "accepts_exact_expected_wheel_and_sdist_names":
        wheel_path, sdist_path = rv.build_distributions(clean_source, dist_dir, version)
        assert wheel_path == dist_dir / "ontouml_directkg-1.0.0-py3-none-any.whl"
        assert sdist_path == dist_dir / "ontouml_directkg-1.0.0.tar.gz"
        assert recorded_cmds == [
            [sys.executable, "-m", "build", "--sdist", "--wheel", "--outdir", str(dist_dir), str(clean_source)]
        ]
    elif case_id == "propagates_build_command_failure":
        with pytest.raises(rv.VerificationError, match=r"python -m build --sdist --wheel failed"):
            rv.build_distributions(clean_source, dist_dir, version)
    else:
        with pytest.raises(rv.VerificationError, match=r"Expected exactly"):
            rv.build_distributions(clean_source, dist_dir, version)


# ============================================================================
# 3. Distribution core metadata consistency
# ============================================================================


@pytest.mark.parametrize(
    "case_id",
    [
        "exact_lf_metadata_matches_project_and_readme",
        "crlf_readme_normalized_cleanly_against_lf_description",
    ],
)
def test_release_verify_core_metadata_valid_lf_and_crlf(case_id: str) -> None:
    """Rules: WP04 (metadata consistency), WP05, WP06 G05/G06, REL-02 (#16)."""
    rv = _load_release_verify()
    project = _sample_project_dict("1.0.0")
    raw_metadata = _render_core_metadata(version="1.0.0", description=_TEMPLATE_README)
    readme_bytes = (
        _TEMPLATE_README.replace("\n", "\r\n").encode("utf-8")
        if case_id == "crlf_readme_normalized_cleanly_against_lf_description"
        else _TEMPLATE_README.encode("utf-8")
    )

    desc = rv.verify_core_metadata(raw_metadata, project, readme_bytes, "wheel METADATA")
    assert desc == _TEMPLATE_README


@pytest.mark.parametrize(
    ("case_id", "overrides", "expected_match"),
    [
        pytest.param("wrong_package_name", {"name": "other-pkg"}, r"Name mismatch", id="wrong_package_name"),
        pytest.param("version_mismatch", {"version": "1.0.1"}, r"Version mismatch", id="version_mismatch"),
        pytest.param("summary_mismatch", {"summary": "Altered summary"}, r"Summary mismatch", id="summary_mismatch"),
        pytest.param("author_mismatch", {"author": "Someone Else"}, r"Author mismatch", id="author_mismatch"),
        pytest.param("license_expression_mismatch", {"license_expression": "MIT"}, r"License-Expression mismatch", id="license_expression_mismatch"),
        pytest.param("missing_license_file_header", {"license_files": []}, r"License-File mismatch", id="missing_license_file_header"),
        pytest.param("extra_license_file_header", {"license_files": ["LICENSE", "NOTICE"]}, r"License-File mismatch", id="extra_license_file_header"),
        pytest.param("requires_python_mismatch", {"requires_python": ">=3.11"}, r"Requires-Python mismatch", id="requires_python_mismatch"),
        pytest.param("missing_runtime_dependency", {"requires_dist": ["rdflib==7.6.0"]}, r"Requires-Dist mismatch", id="missing_runtime_dependency"),
        pytest.param(
            "wrong_runtime_dependency_pin",
            {"requires_dist": ["rdflib>=7.6.0", "PyYAML==6.0.4"]},
            r"Requires-Dist mismatch",
            id="wrong_runtime_dependency_pin",
        ),
        pytest.param(
            "leaked_release_tooling_dependency",
            {"requires_dist": ["rdflib==7.6.0", "PyYAML==6.0.4", "twine==7.0.0"]},
            r"Requires-Dist mismatch",
            id="leaked_release_tooling_dependency",
        ),
        pytest.param("keywords_mismatch", {"keywords": ["OntoUML", "RDF"]}, r"Keywords mismatch", id="keywords_mismatch"),
        pytest.param(
            "classifiers_missing_entry",
            {"classifiers": _DEFAULT_CLASSIFIERS[:-1]},
            r"Classifiers mismatch",
            id="classifiers_missing_entry",
        ),
        pytest.param(
            "classifiers_duplicate_entry",
            {"classifiers": _DEFAULT_CLASSIFIERS + [_DEFAULT_CLASSIFIERS[0]]},
            r"Classifiers mismatch",
            id="classifiers_duplicate_entry",
        ),
        pytest.param(
            "malformed_project_url_missing_comma",
            {"project_urls": ["Homepage https://w3id.org/directkg/"]},
            r"Malformed Project-URL header",
            id="malformed_project_url_missing_comma",
        ),
        pytest.param(
            "project_urls_mismatch",
            {"project_urls": ["Homepage, https://example.org/wrong"]},
            r"Project-URL mismatch",
            id="project_urls_mismatch",
        ),
        pytest.param(
            "wrong_description_content_type",
            {"content_type": "text/x-rst"},
            r"Description-Content-Type must be text/markdown",
            id="wrong_description_content_type",
        ),
        pytest.param("empty_long_description", {"description": "   \n"}, r"Empty long description", id="empty_long_description"),
        pytest.param(
            "long_description_differs_from_readme",
            {"description": _TEMPLATE_README + "\nDrifted text.\n"},
            r"Archived long description differs from root README\.md",
            id="long_description_differs_from_readme",
        ),
    ],
)
def test_release_verify_core_metadata_rejects_inconsistencies(
    case_id: str,
    overrides: dict,
    expected_match: str,
) -> None:
    """Rules: WP04 (metadata/dependency policy), WP05, WP06 G05/G06, REL-02 (#16)."""
    rv = _load_release_verify()
    project = _sample_project_dict("1.0.0")
    raw_metadata = _render_core_metadata(**overrides)
    with pytest.raises(rv.VerificationError, match=expected_match):
        rv.verify_core_metadata(raw_metadata, project, _TEMPLATE_README.encode("utf-8"), f"case:{case_id}")


# ============================================================================
# 4. Wheel archive inventory, licence, WHEEL, entry_points.txt, and RECORD
# ============================================================================


def test_release_verify_inspect_wheel_accepts_valid_synthetic_wheel(tmp_path: Path) -> None:
    """Rules: WP05 (wheel inventory/RECORD/licence), WP06 G05/G06, REL-02 (#16)."""
    rv = _load_release_verify()
    source_root = tmp_path / "source"
    source_modules = _make_disposable_source_tree(source_root, version="1.0.0")
    project = _sample_project_dict("1.0.0")
    metadata_bytes = _render_core_metadata(version="1.0.0").encode("utf-8")
    wheel_path = tmp_path / "ontouml_directkg-1.0.0-py3-none-any.whl"
    _build_synthetic_wheel(
        wheel_path,
        version="1.0.0",
        source_modules=source_modules,
        metadata_bytes=metadata_bytes,
    )

    out_meta, out_desc, stats = rv.inspect_wheel(wheel_path, source_root, source_modules, project)
    assert out_meta == metadata_bytes
    assert out_desc == _TEMPLATE_README
    assert stats == {"file_count": len(source_modules) + 6, "module_count": len(source_modules)}


@pytest.mark.parametrize(
    "case_id",
    [
        "root_license_digest_mismatch",
        "corrupted_zip_crc_payload",
        "duplicate_zip_archive_entries",
        "unexpected_extra_file_in_wheel",
        "missing_source_module_in_wheel",
        "missing_license_in_wheel",
        "module_bytes_differ_from_source",
        "wheel_license_bytes_differ_from_root",
        "wheel_root_is_purelib_false",
        "wheel_tag_platform_specific",
        "wheel_multiple_tags",
        "entry_points_missing_console_scripts_section",
        "entry_points_wrong_target_callable",
        "record_malformed_row_column_count",
        "record_duplicate_entry",
        "record_self_entry_non_empty_hash_or_size",
        "record_references_nonexistent_member",
        "record_sha256_digest_mismatch",
        "record_byte_size_mismatch",
        "record_missing_archive_member",
        "wheel_metadata_version_mismatch",
    ],
)
def test_release_verify_inspect_wheel_rejects_invalid_or_corrupted_archives(
    tmp_path: Path,
    case_id: str,
) -> None:
    """Rules: WP05 (wheel integrity/licence/RECORD/WHEEL), WP06 G05/G06, REL-02 (#16)."""
    rv = _load_release_verify()
    source_root = tmp_path / "source"
    source_modules = _make_disposable_source_tree(source_root, version="1.0.0")
    project = _sample_project_dict("1.0.0")
    metadata_bytes = _render_core_metadata(version="1.0.0").encode("utf-8")
    wheel_path = tmp_path / "ontouml_directkg-1.0.0-py3-none-any.whl"
    dist_info = "ontouml_directkg-1.0.0.dist-info"

    kwargs: dict = {
        "version": "1.0.0",
        "source_modules": dict(source_modules),
        "metadata_bytes": metadata_bytes,
    }
    expected_match = ""

    if case_id == "root_license_digest_mismatch":
        (source_root / "LICENSE").write_text("Tampered license text\n", encoding="utf-8")
        expected_match = r"Root LICENSE does not match accepted Apache-2\.0 SHA-256"
    elif case_id == "corrupted_zip_crc_payload":
        kwargs["compression"] = zipfile.ZIP_STORED
        expected_match = r"Wheel zip integrity failure"
    elif case_id == "duplicate_zip_archive_entries":
        kwargs["duplicate_entry"] = ("ontouml_directkg/cli.py", source_modules["cli.py"])
        expected_match = r"duplicate archive entries"
    elif case_id == "unexpected_extra_file_in_wheel":
        kwargs["extra_files"] = {"tests/test_leaked.py": b"assert True\n"}
        expected_match = r"Wheel entries mismatch"
    elif case_id == "missing_source_module_in_wheel":
        kwargs["omit_files"] = {"ontouml_directkg/cli.py"}
        expected_match = r"Wheel entries mismatch"
    elif case_id == "missing_license_in_wheel":
        kwargs["omit_files"] = {f"{dist_info}/licenses/LICENSE"}
        expected_match = r"Wheel entries mismatch"
    elif case_id == "module_bytes_differ_from_source":
        kwargs["source_modules"] = dict(source_modules, **{"cli.py": b"def main() -> int:\n    return 99\n"})
        expected_match = r"Wheel module cli\.py differs from source"
    elif case_id == "wheel_license_bytes_differ_from_root":
        kwargs["license_bytes"] = b"Different license inside wheel\n"
        expected_match = r"Wheel LICENSE differs from root LICENSE"
    elif case_id == "wheel_root_is_purelib_false":
        kwargs["wheel_text"] = "Wheel-Version: 1.0\nGenerator: test\nRoot-Is-Purelib: false\nTag: py3-none-any\n"
        expected_match = r"Wheel Root-Is-Purelib must be true"
    elif case_id == "wheel_tag_platform_specific":
        kwargs["wheel_text"] = (
            "Wheel-Version: 1.0\nGenerator: test\nRoot-Is-Purelib: true\n"
            "Tag: cp312-cp312-manylinux_2_17_x86_64\n"
        )
        expected_match = r"Wheel Tag must be \['py3-none-any'\]"
    elif case_id == "wheel_multiple_tags":
        kwargs["wheel_text"] = (
            "Wheel-Version: 1.0\nGenerator: test\nRoot-Is-Purelib: true\n"
            "Tag: py3-none-any\nTag: py312-none-any\n"
        )
        expected_match = r"Wheel Tag must be \['py3-none-any'\]"
    elif case_id == "entry_points_missing_console_scripts_section":
        kwargs["entry_points_text"] = "ontouml-directkg = ontouml_directkg.cli:main\n"
        expected_match = r"missing ontouml-directkg console script"
    elif case_id == "entry_points_wrong_target_callable":
        kwargs["entry_points_text"] = "[console_scripts]\nontouml-directkg = ontouml_directkg.cli:other\n"
        expected_match = r"missing ontouml-directkg console script"
    elif case_id == "record_malformed_row_column_count":
        kwargs["record_mutator"] = lambda rows: rows + [["bad_row_only_two_cols", ""]]
        expected_match = r"Malformed RECORD row"
    elif case_id == "record_duplicate_entry":
        kwargs["record_mutator"] = lambda rows: rows + [rows[0]]
        expected_match = r"Duplicate RECORD entry"
    elif case_id == "record_self_entry_non_empty_hash_or_size":
        def _mut_self(rows):
            return [
                [r[0], "sha256=abc", "10"] if r[0].endswith("/RECORD") else r
                for r in rows
            ]
        kwargs["record_mutator"] = _mut_self
        expected_match = r"RECORD self-entry must have empty hash and size"
    elif case_id == "record_references_nonexistent_member":
        kwargs["record_mutator"] = lambda rows: rows + [["ontouml_directkg/ghost.py", "sha256=abc", "3"]]
        expected_match = r"RECORD references missing wheel entry"
    elif case_id == "record_sha256_digest_mismatch":
        def _mut_hash(rows):
            return [
                [r[0], "sha256=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA", r[2]]
                if r[0] == "ontouml_directkg/cli.py"
                else r
                for r in rows
            ]
        kwargs["record_mutator"] = _mut_hash
        expected_match = r"RECORD SHA-256 mismatch"
    elif case_id == "record_byte_size_mismatch":
        def _mut_size(rows):
            return [
                [r[0], r[1], "99999"] if r[0] == "ontouml_directkg/cli.py" else r
                for r in rows
            ]
        kwargs["record_mutator"] = _mut_size
        expected_match = r"RECORD size mismatch"
    elif case_id == "record_missing_archive_member":
        kwargs["record_mutator"] = lambda rows: [r for r in rows if r[0] != "ontouml_directkg/cli.py"]
        expected_match = r"Wheel RECORD does not exactly match archive entries"
    elif case_id == "wheel_metadata_version_mismatch":
        kwargs["metadata_bytes"] = _render_core_metadata(version="9.9.9").encode("utf-8")
        expected_match = r"wheel METADATA: Version mismatch"
    else:
        raise AssertionError(f"Unhandled case_id: {case_id}")

    _build_synthetic_wheel(wheel_path, **kwargs)

    if case_id == "corrupted_zip_crc_payload":
        # Flip one byte inside the stored payload of ontouml_directkg/cli.py so CRC fails.
        with zipfile.ZipFile(wheel_path, "r") as zf:
            info = zf.getinfo("ontouml_directkg/cli.py")
            header_offset = info.header_offset
            compress_size = info.compress_size
        raw = bytearray(wheel_path.read_bytes())
        fname_len = int.from_bytes(raw[header_offset + 26 : header_offset + 28], "little")
        extra_len = int.from_bytes(raw[header_offset + 28 : header_offset + 30], "little")
        payload_start = header_offset + 30 + fname_len + extra_len
        assert compress_size > 0
        raw[payload_start] ^= 0xFF
        wheel_path.write_bytes(bytes(raw))

    with pytest.raises(rv.VerificationError, match=expected_match):
        rv.inspect_wheel(wheel_path, source_root, source_modules, project)


# ============================================================================
# 5. Source distribution archive inventory, safety, and metadata parity
# ============================================================================


def test_release_verify_inspect_sdist_accepts_valid_synthetic_sdist(tmp_path: Path) -> None:
    """Rules: WP05 (sdist inventory/metadata parity), WP06 G05/G06, REL-02 (#16)."""
    rv = _load_release_verify()
    source_root = tmp_path / "source"
    source_modules = _make_disposable_source_tree(source_root, version="1.0.0")
    project = _sample_project_dict("1.0.0")
    metadata_bytes = _render_core_metadata(version="1.0.0").encode("utf-8")
    sdist_path = tmp_path / "ontouml_directkg-1.0.0.tar.gz"
    _build_synthetic_sdist(
        sdist_path,
        version="1.0.0",
        source_root=source_root,
        source_modules=source_modules,
        pkg_info_bytes=metadata_bytes,
    )

    desc, stats = rv.inspect_sdist(sdist_path, source_root, source_modules, project, metadata_bytes)
    assert desc == _TEMPLATE_README
    assert stats == {"file_count": len(source_modules) + 11, "module_count": len(source_modules)}


@pytest.mark.parametrize(
    "case_id",
    [
        "unsafe_absolute_path_member",
        "unsafe_parent_traversal_member",
        "unexpected_top_level_prefix",
        "non_regular_symlink_member",
        "duplicate_file_entry_in_tar",
        "unexpected_extra_file_in_sdist",
        "missing_required_file_license",
        "missing_required_file_pyproject_toml",
        "missing_egg_info_requires_txt",
        "source_module_differs_from_source",
        "sdist_license_differs_from_source",
        "sdist_readme_differs_from_source",
        "sdist_pyproject_differs_from_source",
        "top_level_pkg_info_differs_from_wheel_metadata",
        "egg_info_pkg_info_differs_from_wheel_metadata",
        "pkg_info_metadata_inconsistent_with_project",
    ],
)
def test_release_verify_inspect_sdist_rejects_invalid_unsafe_or_drifted_archives(
    tmp_path: Path,
    case_id: str,
) -> None:
    """Rules: WP05 (sdist integrity/metadata/licence), WP06 G05/G06, REL-02 (#16)."""
    rv = _load_release_verify()
    source_root = tmp_path / "source"
    source_modules = _make_disposable_source_tree(source_root, version="1.0.0")
    project = _sample_project_dict("1.0.0")
    metadata_bytes = _render_core_metadata(version="1.0.0").encode("utf-8")
    wheel_metadata_bytes = metadata_bytes
    sdist_path = tmp_path / "ontouml_directkg-1.0.0.tar.gz"

    kwargs: dict = {
        "version": "1.0.0",
        "source_root": source_root,
        "source_modules": dict(source_modules),
        "pkg_info_bytes": metadata_bytes,
    }
    expected_match = ""

    if case_id == "unsafe_absolute_path_member":
        kwargs["raw_members"] = [("/etc/passwd", b"root\n", tarfile.REGTYPE, None)]
        expected_match = r"Unsafe path in sdist"
    elif case_id == "unsafe_parent_traversal_member":
        kwargs["raw_members"] = [("ontouml_directkg-1.0.0/../../escape.txt", b"x", tarfile.REGTYPE, None)]
        expected_match = r"Unsafe path in sdist"
    elif case_id == "unexpected_top_level_prefix":
        kwargs["prefix"] = "wrong_pkg-1.0.0/"
        expected_match = r"Unexpected top-level member in sdist"
    elif case_id == "non_regular_symlink_member":
        kwargs["raw_members"] = [("ontouml_directkg-1.0.0/link", b"", tarfile.SYMTYPE, "LICENSE")]
        expected_match = r"Non-regular file member in sdist"
    elif case_id == "duplicate_file_entry_in_tar":
        kwargs["duplicate_entry"] = ("LICENSE", _APACHE_LICENSE_BYTES)
        expected_match = r"Duplicate sdist file entry"
    elif case_id == "unexpected_extra_file_in_sdist":
        kwargs["extra_files"] = {"tests/test_leaked.py": b"assert True\n"}
        expected_match = r"Sdist file set mismatch"
    elif case_id == "missing_required_file_license":
        kwargs["omit_files"] = {"LICENSE"}
        expected_match = r"Sdist file set mismatch"
    elif case_id == "missing_required_file_pyproject_toml":
        kwargs["omit_files"] = {"pyproject.toml"}
        expected_match = r"Sdist file set mismatch"
    elif case_id == "missing_egg_info_requires_txt":
        kwargs["omit_files"] = {"src/ontouml_directkg.egg-info/requires.txt"}
        expected_match = r"Sdist file set mismatch"
    elif case_id == "source_module_differs_from_source":
        kwargs["override_files"] = {"src/ontouml_directkg/cli.py": b"def main() -> int:\n    return 2\n"}
        expected_match = r"Sdist module cli\.py differs from source"
    elif case_id == "sdist_license_differs_from_source":
        kwargs["override_files"] = {"LICENSE": b"Modified license\n"}
        expected_match = r"Sdist LICENSE differs from source"
    elif case_id == "sdist_readme_differs_from_source":
        kwargs["override_files"] = {"README.md": b"# Drifted\n"}
        expected_match = r"Sdist README\.md differs from source"
    elif case_id == "sdist_pyproject_differs_from_source":
        kwargs["override_files"] = {"pyproject.toml": b"[project]\nname='other'\n"}
        expected_match = r"Sdist pyproject\.toml differs from source"
    elif case_id == "top_level_pkg_info_differs_from_wheel_metadata":
        kwargs["pkg_info_bytes"] = _render_core_metadata(version="1.0.1").encode("utf-8")
        kwargs["egg_pkg_info_bytes"] = wheel_metadata_bytes
        expected_match = r"Sdist top-level PKG-INFO differs from wheel METADATA"
    elif case_id == "egg_info_pkg_info_differs_from_wheel_metadata":
        kwargs["egg_pkg_info_bytes"] = _render_core_metadata(version="1.0.1").encode("utf-8")
        expected_match = r"Sdist egg-info PKG-INFO differs from wheel METADATA"
    elif case_id == "pkg_info_metadata_inconsistent_with_project":
        bad_meta = _render_core_metadata(version="1.0.0", author="Wrong Author").encode("utf-8")
        kwargs["pkg_info_bytes"] = bad_meta
        kwargs["egg_pkg_info_bytes"] = bad_meta
        wheel_metadata_bytes = bad_meta
        expected_match = r"sdist PKG-INFO: Author mismatch"
    else:
        raise AssertionError(f"Unhandled case_id: {case_id}")

    _build_synthetic_sdist(sdist_path, **kwargs)

    with pytest.raises(rv.VerificationError, match=expected_match):
        rv.inspect_sdist(sdist_path, source_root, source_modules, project, wheel_metadata_bytes)


# ============================================================================
# 6. Strict Twine validation & actual Markdown rendering (WP05 F1 / F2)
# ============================================================================


def _make_valid_synthetic_pair(
    tmp_path: Path,
    *,
    readme_text: str = _TEMPLATE_README,
    content_type: str = "text/markdown",
) -> tuple[Path, Path, str]:
    source_root = tmp_path / "source"
    source_modules = _make_disposable_source_tree(source_root, version="1.0.0", readme_text=readme_text)
    metadata_bytes = _render_core_metadata(
        version="1.0.0",
        content_type=content_type,
        description=readme_text,
    ).encode("utf-8")
    wheel_path = tmp_path / "ontouml_directkg-1.0.0-py3-none-any.whl"
    sdist_path = tmp_path / "ontouml_directkg-1.0.0.tar.gz"
    _build_synthetic_wheel(
        wheel_path,
        version="1.0.0",
        source_modules=source_modules,
        metadata_bytes=metadata_bytes,
    )
    _build_synthetic_sdist(
        sdist_path,
        version="1.0.0",
        source_root=source_root,
        source_modules=source_modules,
        pkg_info_bytes=metadata_bytes,
    )
    return wheel_path, sdist_path, readme_text


def test_release_verify_twine_and_markdown_accepts_valid_synthetic_archives(tmp_path: Path) -> None:
    """Rules: WP05 F1/F2, WP06 G05/G08, REL-02 (#16)."""
    rv = _load_release_verify()
    wheel_path, sdist_path, desc = _make_valid_synthetic_pair(tmp_path)

    result = rv.verify_twine_and_markdown(wheel_path, sdist_path, desc, desc)
    assert result["twine_strict"] == "passed"
    assert result["markdown_backend"] == "readme_renderer.markdown+comrak"
    for kind in ("wheel", "sdist"):
        info = result["rendered"][kind]
        assert info["rendered_bytes"] > 100
        # 2 badge HTTPS links + 1 #getting-started + 1 docs HTTPS link + 2 heading anchors = 6.
        assert info["hyperlinks"] >= 4
        # 2 badge SVGs + 1 logo PNG = 3 images.
        assert info["images"] == 3


@pytest.mark.parametrize(
    ("case_id", "bad_snippet", "sdist_only", "expected_match"),
    [
        pytest.param(
            "wp05_f1_relative_license_badge_link",
            "[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)\n",
            False,
            r"non-HTTPS/relative hyperlinks.*LICENSE",
            id="wp05_f1_relative_license_badge_link",
        ),
        pytest.param(
            "wp05_f1_relative_getting_started_badge_link",
            "[![Stage](https://img.shields.io/badge/status-stable-brightgreen)](documentation/site/getting-started.md)\n",
            False,
            r"non-HTTPS/relative hyperlinks.*documentation/site/getting-started\.md",
            id="wp05_f1_relative_getting_started_badge_link",
        ),
        pytest.param(
            "relative_dot_slash_hyperlink",
            "See [Guide](./docs/guide.md).\n",
            False,
            r"non-HTTPS/relative hyperlinks.*\./docs/guide\.md",
            id="relative_dot_slash_hyperlink",
        ),
        pytest.param(
            "relative_parent_hyperlink",
            "See [Parent](../README.md).\n",
            False,
            r"non-HTTPS/relative hyperlinks.*\.\./README\.md",
            id="relative_parent_hyperlink",
        ),
        pytest.param(
            "insecure_http_hyperlink",
            "See [Insecure](http://example.org/directkg).\n",
            False,
            r"non-HTTPS/relative hyperlinks.*http://example\.org/directkg",
            id="insecure_http_hyperlink",
        ),
        pytest.param(
            "protocol_relative_hyperlink",
            "See [Proto](//example.org/directkg).\n",
            False,
            r"non-HTTPS/relative hyperlinks.*//example\.org/directkg",
            id="protocol_relative_hyperlink",
        ),
        pytest.param(
            "mailto_hyperlink",
            "Contact [Maintainer](mailto:test@example.invalid).\n",
            False,
            r"non-HTTPS/relative hyperlinks.*mailto:test@example\.invalid",
            id="mailto_hyperlink",
        ),
        pytest.param(
            "relative_markdown_image_src",
            "![Logo](branding/ontouml-directkg-logo-transparent.png)\n",
            False,
            r"non-HTTPS/relative image sources.*branding/ontouml-directkg-logo-transparent\.png",
            id="relative_markdown_image_src",
        ),
        pytest.param(
            "relative_html_img_src",
            '<img src="branding/logo.png" alt="Logo">\n',
            False,
            r"non-HTTPS/relative image sources.*branding/logo\.png",
            id="relative_html_img_src",
        ),
        pytest.param(
            "insecure_http_image_src",
            '<img src="http://example.org/logo.png" alt="Logo">\n',
            False,
            r"non-HTTPS/relative image sources.*http://example\.org/logo\.png",
            id="insecure_http_image_src",
        ),
        pytest.param(
            "fragment_image_src_rejected",
            '<img src="#logo-anchor" alt="Logo">\n',
            False,
            r"non-HTTPS/relative image sources.*#logo-anchor",
            id="fragment_image_src_rejected",
        ),
        pytest.param(
            "sdist_only_relative_link_asymmetry",
            "[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)\n",
            True,
            r"Rendered sdist description contains non-HTTPS/relative hyperlinks.*LICENSE",
            id="sdist_only_relative_link_asymmetry",
        ),
    ],
)
def test_release_verify_twine_and_markdown_rejects_wp05_f1_links_and_images(
    tmp_path: Path,
    case_id: str,
    bad_snippet: str,
    sdist_only: bool,
    expected_match: str,
) -> None:
    """Rules: WP05 F1 (relative badge/link/image regression), WP06 G05/G08, REL-02 (#16)."""
    rv = _load_release_verify()
    bad_readme = _TEMPLATE_README + "\n" + bad_snippet
    wheel_path, sdist_path, clean_desc = _make_valid_synthetic_pair(
        tmp_path,
        readme_text=_TEMPLATE_README if sdist_only else bad_readme,
    )
    wheel_desc = clean_desc if sdist_only else bad_readme
    sdist_desc = bad_readme

    with pytest.raises(rv.VerificationError, match=expected_match):
        rv.verify_twine_and_markdown(wheel_path, sdist_path, wheel_desc, sdist_desc)


@pytest.mark.parametrize(
    "case_id",
    [
        "wp05_f2_missing_comrak_backend_rejected_even_when_twine_passes",
        "markdown_renderer_returns_none_or_empty",
        "markdown_renderer_emits_warning_on_stream",
        "rendered_html_missing_software_title",
        "real_twine_check_strict_rejects_invalid_rst_description",
        "twine_output_contains_warning_rejected",
        "twine_output_fewer_than_two_passed_rejected",
    ],
)
def test_release_verify_twine_and_markdown_rejects_wp05_f2_backend_and_twine_failures(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    case_id: str,
) -> None:
    """Rules: WP05 F2 (functioning Markdown backend & strict Twine), WP06 G05/G08, REL-02 (#16)."""
    rv = _load_release_verify()

    if case_id == "real_twine_check_strict_rejects_invalid_rst_description":
        broken_rst = "OntoUML DirectKG\n===\n\n.. code-block::\n   :unknown-directive-option: x\n\n`unterminated\n"
        wheel_path, sdist_path, desc = _make_valid_synthetic_pair(
            tmp_path,
            readme_text=broken_rst,
            content_type="text/x-rst",
        )
        with pytest.raises(rv.VerificationError, match=r"twine check --strict failed"):
            rv.verify_twine_and_markdown(wheel_path, sdist_path, desc, desc)
        return

    wheel_path, sdist_path, desc = _make_valid_synthetic_pair(tmp_path)

    if case_id == "wp05_f2_missing_comrak_backend_rejected_even_when_twine_passes":
        # Real twine check --strict runs in a subprocess and passes, then comrak import fails closed.
        monkeypatch.setitem(sys.modules, "comrak", None)
        with pytest.raises(rv.VerificationError, match=r"Functioning Markdown backend \(comrak\) is required for WP05 F2"):
            rv.verify_twine_and_markdown(wheel_path, sdist_path, desc, desc)
    elif case_id == "markdown_renderer_returns_none_or_empty":
        monkeypatch.setattr(rv.readme_renderer.markdown, "render", lambda _d, stream=None: None)
        with pytest.raises(rv.VerificationError, match=r"Markdown renderer returned empty output"):
            rv.verify_twine_and_markdown(wheel_path, sdist_path, desc, desc)
    elif case_id == "markdown_renderer_emits_warning_on_stream":
        def _warn_render(_d, stream=None):
            if stream is not None:
                stream.write("syntax warning in markdown\n")
            return "<h1>OntoUML DirectKG</h1>"

        monkeypatch.setattr(rv.readme_renderer.markdown, "render", _warn_render)
        with pytest.raises(rv.VerificationError, match=r"Markdown renderer reported warnings"):
            rv.verify_twine_and_markdown(wheel_path, sdist_path, desc, desc)
    elif case_id == "rendered_html_missing_software_title":
        no_title_md = "# Unrelated Package\n\nSee [docs](https://w3id.org/directkg/docs).\n"
        with pytest.raises(rv.VerificationError, match=r"does not contain project title 'OntoUML DirectKG'"):
            rv.verify_twine_and_markdown(wheel_path, sdist_path, no_title_md, no_title_md)
    elif case_id == "twine_output_contains_warning_rejected":
        monkeypatch.setattr(
            rv,
            "run_cmd",
            lambda cmd, **kw: subprocess.CompletedProcess(
                cmd, 0, "Checking a.whl: PASSED\nChecking b.tar.gz: WARNING\n", ""
            ),
        )
        with pytest.raises(rv.VerificationError, match=r"reported warnings or failures"):
            rv.verify_twine_and_markdown(wheel_path, sdist_path, desc, desc)
    elif case_id == "twine_output_fewer_than_two_passed_rejected":
        monkeypatch.setattr(
            rv,
            "run_cmd",
            lambda cmd, **kw: subprocess.CompletedProcess(cmd, 0, "Checking a.whl: PASSED\n", ""),
        )
        with pytest.raises(rv.VerificationError, match=r"Expected PASSED for both distributions"):
            rv.verify_twine_and_markdown(wheel_path, sdist_path, desc, desc)
    else:
        raise AssertionError(f"Unhandled case_id: {case_id}")


# ============================================================================
# 7. Clean virtual environment install & sdist buildability contract
# ============================================================================


@pytest.mark.parametrize(
    "case_id",
    [
        "wheel_install_strips_pythonpath_runs_pip_check_and_probe",
        "sdist_install_enforces_no_binary_build_from_source",
        "pip_check_failure_propagates_verification_error",
    ],
)
def test_release_verify_clean_install_command_isolation_and_sdist_buildability(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    case_id: str,
) -> None:
    """Rules: WP05 (clean install & sdist buildability), WP06 G05, REL-02 (#16)."""
    rv = _load_release_verify()
    archive = tmp_path / (
        "ontouml_directkg-1.0.0.tar.gz"
        if case_id == "sdist_install_enforces_no_binary_build_from_source"
        else "ontouml_directkg-1.0.0-py3-none-any.whl"
    )
    archive.write_bytes(b"synthetic")
    source_root = tmp_path / "source"
    source_root.mkdir()
    work_parent = tmp_path / "work"
    work_parent.mkdir()
    ref_out = tmp_path / "ref.ttl"

    def fake_venv_create(venv_dir: Path, *, with_pip: bool = False, clear: bool = False):
        assert with_pip is True and clear is True
        vpy = rv._venv_python(venv_dir)
        vpy.parent.mkdir(parents=True, exist_ok=True)
        vpy.write_text("#!/bin/sh\n", encoding="utf-8")

    monkeypatch.setattr(rv.venv, "create", fake_venv_create)
    monkeypatch.setenv("PYTHONPATH", "/should/be/stripped")
    monkeypatch.setenv("PYTHONHOME", "/should/be/stripped")

    calls: list[tuple[list[str], dict[str, str] | None, str]] = []

    def fake_run_cmd(cmd: list[str], *, cwd=None, env=None, label: str):
        calls.append((list(cmd), env, label))
        if case_id == "pip_check_failure_propagates_verification_error" and "pip check" in label:
            raise rv.VerificationError(f"{label} failed (exit 1): broken requirement")
        if label.startswith("installed verification"):
            payload = {
                "installed_from": str(work_parent / "venv-wheel/site-packages/ontouml_directkg/__init__.py"),
                "version": "1.0.0",
                "modules_verified": 2,
                "conversions_passed": 8,
                "cross_interface_isomorphisms": 4,
            }
            return subprocess.CompletedProcess(cmd, 0, json.dumps(payload) + "\n", "")
        return subprocess.CompletedProcess(cmd, 0, "", "")

    monkeypatch.setattr(rv, "run_cmd", fake_run_cmd)

    kind = "sdist" if case_id == "sdist_install_enforces_no_binary_build_from_source" else "wheel"
    if case_id == "pip_check_failure_propagates_verification_error":
        with pytest.raises(rv.VerificationError, match=r"pip check \(wheel\) failed"):
            rv.verify_clean_install(archive, kind, "1.0.0", source_root, work_parent, ref_out)
        return

    report, vpy = rv.verify_clean_install(archive, kind, "1.0.0", source_root, work_parent, ref_out)
    assert report["conversions_passed"] == 8
    assert vpy == rv._venv_python(work_parent / f"venv-{kind}")
    assert len(calls) == 3

    for _cmd, env, _label in calls:
        assert env is not None
        assert "PYTHONPATH" not in env
        assert "PYTHONHOME" not in env

    install_cmd = calls[0][0]
    assert "--no-cache-dir" in install_cmd
    assert str(archive) == install_cmd[-1]
    if kind == "sdist":
        idx = install_cmd.index("--no-binary")
        assert install_cmd[idx + 1] == "ontouml-directkg"
    else:
        assert "--no-binary" not in install_cmd

    assert calls[1][0][-3:] == ["-m", "pip", "check"]
    assert calls[2][0][2:7] == [
        "1.0.0",
        str(work_parent / f"venv-{kind}"),
        str(source_root),
        str(work_parent / f"work-{kind}"),
        str(ref_out),
    ]


# ============================================================================
# 8. Checksums, optional evidence, bundle retention, and CLI exit contract
# ============================================================================


def test_release_verify_write_checksums_format_and_ordering(tmp_path: Path) -> None:
    """Rules: WP06 G05/G09 (retained SHA256SUMS.txt), REL-02 (#16)."""
    rv = _load_release_verify()
    dist_dir = tmp_path / "dist"
    dist_dir.mkdir()
    wheel_name = "ontouml_directkg-1.0.0-py3-none-any.whl"
    sdist_name = "ontouml_directkg-1.0.0.tar.gz"
    wheel_bytes = b"wheel-bytes-1.0.0"
    sdist_bytes = b"sdist-bytes-1.0.0"
    (dist_dir / wheel_name).write_bytes(wheel_bytes)
    (dist_dir / sdist_name).write_bytes(sdist_bytes)
    out_path = tmp_path / "SHA256SUMS.txt"

    meta = rv.write_checksums(dist_dir, wheel_name, sdist_name, out_path)
    content = out_path.read_bytes()
    expected = (
        f"{_sha256_bytes(wheel_bytes)}  {wheel_name}\n"
        f"{_sha256_bytes(sdist_bytes)}  {sdist_name}\n"
    ).encode("utf-8")
    assert content == expected
    assert meta == {
        "filename": "SHA256SUMS.txt",
        "size": len(expected),
        "sha256": _sha256_bytes(expected),
    }


@pytest.mark.parametrize(
    "case_id",
    [
        "none_returns_none",
        "valid_json_file_loaded",
        "missing_file_raises_verification_error",
        "malformed_json_raises_json_decode_error",
    ],
)
def test_release_verify_load_optional_json_valid_and_failures(tmp_path: Path, case_id: str) -> None:
    """Rules: WP06 G03/G07/G08 evidence loading, REL-02 (#16)."""
    rv = _load_release_verify()
    if case_id == "none_returns_none":
        assert rv.load_optional_json(None, "routes evidence") is None
    elif case_id == "valid_json_file_loaded":
        p = tmp_path / "ev.json"
        p.write_text('{"ok": true, "count": 9}\n', encoding="utf-8")
        assert rv.load_optional_json(p, "G03 evidence") == {"ok": True, "count": 9}
    elif case_id == "missing_file_raises_verification_error":
        with pytest.raises(rv.VerificationError, match=r"G03 evidence file not found"):
            rv.load_optional_json(tmp_path / "missing.json", "G03 evidence")
    elif case_id == "malformed_json_raises_json_decode_error":
        p = tmp_path / "bad.json"
        p.write_text("{not valid json", encoding="utf-8")
        with pytest.raises(json.JSONDecodeError):
            rv.load_optional_json(p, "routes evidence")
    else:
        raise AssertionError(f"Unhandled case_id: {case_id}")


@pytest.mark.parametrize(
    "case_id",
    [
        "tagged_run_writes_complete_manifest_checksums_and_notes_snapshot",
        "dev_rehearsal_run_sets_release_pid_none_and_preserves_checkout",
        "rejects_non_empty_output_dir_without_overwriting_existing_file",
        "rejects_missing_notes_snapshot_file",
        "rejects_mismatched_notes_snapshot_sha256",
        "detects_checkout_dirtied_during_build_on_tagged_run",
    ],
)
def test_release_verify_run_manifest_evidence_and_fail_closed_guards(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    case_id: str,
) -> None:
    """Rules: WP05, WP06 G02/G05/G07/G08/G09, REL-02 (#16)."""
    rv = _load_release_verify()
    is_dev = case_id == "dev_rehearsal_run_sets_release_pid_none_and_preserves_checkout"
    version = "0.0.0.dev1" if is_dev else "1.0.0"
    tag = None if is_dev else "v1.0.0"
    tagged = not is_dev

    repo = tmp_path / "repo"
    source_modules = _make_disposable_source_tree(repo, version=version)
    commit_sha, tag_sha = _init_git_repo(repo, tag=tag, annotated=True)
    out_dir = tmp_path / "bundle"

    def fake_build(clean_source: Path, dist_dir: Path, ver: str) -> tuple[Path, Path]:
        dist_dir.mkdir(parents=True, exist_ok=True)
        if case_id == "detects_checkout_dirtied_during_build_on_tagged_run":
            (repo / "dirty_side_effect.txt").write_text("oops\n", encoding="utf-8")
        meta = _render_core_metadata(version=ver).encode("utf-8")
        whl = dist_dir / f"ontouml_directkg-{ver}-py3-none-any.whl"
        sdist = dist_dir / f"ontouml_directkg-{ver}.tar.gz"
        _build_synthetic_wheel(whl, version=ver, source_modules=source_modules, metadata_bytes=meta)
        _build_synthetic_sdist(
            sdist,
            version=ver,
            source_root=clean_source,
            source_modules=source_modules,
            pkg_info_bytes=meta,
        )
        return whl, sdist

    def fake_clean_install(archive: Path, kind: str, expected_version: str,
                           source_root: Path, work_parent: Path, ref_out: Path):
        ref_out.write_text("@prefix ex: <https://example.org/> .\nex:A a ex:B .\n", encoding="utf-8")
        return {
            "installed_from": f"/fake/venv-{kind}/ontouml_directkg/__init__.py",
            "version": expected_version,
            "modules_verified": len(source_modules),
            "conversions_passed": 8,
            "cross_interface_isomorphisms": 4,
        }, Path(sys.executable)

    real_run_cmd = rv.run_cmd

    def patched_run_cmd(cmd: list[str], *, cwd=None, env=None, label: str):
        if label == "wheel vs sdist RDF isomorphism":
            return subprocess.CompletedProcess(cmd, 0, "Wheel and sdist ontology outputs are RDF-isomorphic.\n", "")
        return real_run_cmd(cmd, cwd=cwd, env=env, label=label)

    monkeypatch.setattr(rv, "build_distributions", fake_build)
    monkeypatch.setattr(rv, "verify_clean_install", fake_clean_install)
    monkeypatch.setattr(rv, "run_cmd", patched_run_cmd)

    routes_ev_path: Path | None = None
    g03_ev_path: Path | None = None
    notes_ev_path: Path | None = None
    notes_snap_path: Path | None = None

    if case_id in (
        "tagged_run_writes_complete_manifest_checksums_and_notes_snapshot",
        "rejects_missing_notes_snapshot_file",
        "rejects_mismatched_notes_snapshot_sha256",
    ):
        routes_ev_path = tmp_path / "routes.json"
        routes_ev_path.write_text('{"commit_sha": "a"}\n', encoding="utf-8")
        g03_ev_path = tmp_path / "g03.json"
        g03_ev_path.write_text('{"run_id": 12345}\n', encoding="utf-8")
        notes_text = "# OntoUML DirectKG v1.0.0\n\nVerified release notes.\n"
        notes_snap_path = tmp_path / "notes.md"
        if case_id != "rejects_missing_notes_snapshot_file":
            notes_snap_path.write_text(notes_text, encoding="utf-8")
        notes_sha = (
            "0" * 64
            if case_id == "rejects_mismatched_notes_snapshot_sha256"
            else _sha256_bytes(notes_text.encode("utf-8"))
        )
        notes_ev_path = tmp_path / "notes-ev.json"
        notes_ev_path.write_text(
            json.dumps({"path": ".github/release-notes/v1.0.0.md", "sha256": notes_sha}),
            encoding="utf-8",
        )

    existing_sentinel: Path | None = None
    if case_id == "rejects_non_empty_output_dir_without_overwriting_existing_file":
        out_dir.mkdir(parents=True)
        existing_sentinel = out_dir / "keep.txt"
        existing_sentinel.write_text("immutable\n", encoding="utf-8")

    ns = rv.argparse.Namespace(
        root=repo,
        tag=tag,
        tagged=tagged,
        allow_dev=is_dev,
        output_dir=out_dir,
        routes_evidence=routes_ev_path,
        g03_evidence=g03_ev_path,
        notes_evidence=notes_ev_path,
        notes_snapshot=notes_snap_path,
    )

    before_repo = _tree_digests(repo)

    if case_id == "rejects_non_empty_output_dir_without_overwriting_existing_file":
        with pytest.raises(rv.VerificationError, match=r"Output directory must be empty"):
            rv.run(ns)
        assert existing_sentinel is not None and existing_sentinel.read_text(encoding="utf-8") == "immutable\n"
        assert _tree_digests(repo) == before_repo
        return

    if case_id == "rejects_missing_notes_snapshot_file":
        with pytest.raises(rv.VerificationError, match=r"Notes snapshot not found"):
            rv.run(ns)
        assert _tree_digests(repo) == before_repo
        return

    if case_id == "rejects_mismatched_notes_snapshot_sha256":
        with pytest.raises(rv.VerificationError, match=r"Release notes snapshot SHA-256 disagrees"):
            rv.run(ns)
        assert _tree_digests(repo) == before_repo
        return

    if case_id == "detects_checkout_dirtied_during_build_on_tagged_run":
        with pytest.raises(rv.VerificationError, match=r"Tagged checkout became dirty during build"):
            rv.run(ns)
        return

    rv.run(ns)
    assert _tree_digests(repo) == before_repo

    manifest = json.loads((out_dir / "release-manifest.json").read_text(encoding="utf-8"))
    assert manifest["schema_version"] == 1
    assert manifest["package_name"] == "ontouml-directkg"
    assert manifest["version"] == version
    assert manifest["tag"] == tag
    assert manifest["commit_sha"] == commit_sha
    assert manifest["project_pid"] == "https://w3id.org/directkg/"
    assert manifest["verification"]["cross_distribution_isomorphic"] is True
    assert manifest["verification"]["twine_and_markdown"]["twine_strict"] == "passed"
    assert manifest["verification"]["twine_and_markdown"]["markdown_backend"] == "readme_renderer.markdown+comrak"

    wheel_file = out_dir / "dist" / f"ontouml_directkg-{version}-py3-none-any.whl"
    sdist_file = out_dir / "dist" / f"ontouml_directkg-{version}.tar.gz"
    assert manifest["artifacts"]["wheel"]["sha256"] == _sha256_bytes(wheel_file.read_bytes())
    assert manifest["artifacts"]["sdist"]["sha256"] == _sha256_bytes(sdist_file.read_bytes())
    checksums_text = (out_dir / "SHA256SUMS.txt").read_text(encoding="utf-8")
    assert manifest["artifacts"]["wheel"]["sha256"] in checksums_text
    assert manifest["artifacts"]["sdist"]["sha256"] in checksums_text

    if is_dev:
        assert manifest["release_pid"] is None
        assert manifest["tag_object_sha"] is None
        assert manifest["tag_object_type"] is None
        assert not (out_dir / "release-notes.md").exists()
    else:
        assert manifest["release_pid"] == "https://w3id.org/directkg/releases/v1.0.0"
        assert manifest["tag_object_sha"] == tag_sha
        assert manifest["tag_object_type"] == "tag"
        assert manifest["routes_evidence"] == {"commit_sha": "a"}
        assert manifest["compatibility_evidence"] == {"run_id": 12345}
        assert (out_dir / "release-notes.md").is_file()
        assert manifest["release_notes"]["bundle_path"] == "release-notes.md"
        assert manifest["release_notes"]["sha256"] == _sha256_bytes((out_dir / "release-notes.md").read_bytes())


@pytest.mark.parametrize(
    "case_id",
    [
        "missing_tag_without_allow_dev_exits_1",
        "missing_routes_evidence_file_exits_1",
        "malformed_routes_evidence_json_exits_1",
    ],
)
def test_release_verify_cli_failure_exits_nonzero_with_diagnostic(
    tmp_path: Path,
    case_id: str,
) -> None:
    """Rules: WP06 G02/G05 fail-closed CLI exit contract, REL-02 (#16)."""
    root = tmp_path / "repo"
    _make_disposable_source_tree(root, version="0.0.0.dev1")
    out_dir = tmp_path / "out"

    if case_id == "missing_tag_without_allow_dev_exits_1":
        args = ["--root", str(root), "--output-dir", str(out_dir)]
        expected_err = "requires --tag vX.Y.Z"
    elif case_id == "missing_routes_evidence_file_exits_1":
        args = [
            "--root", str(root), "--allow-dev", "--output-dir", str(out_dir),
            "--routes-evidence", str(tmp_path / "missing.json"),
        ]
        expected_err = "routes evidence file not found"
    elif case_id == "malformed_routes_evidence_json_exits_1":
        bad = tmp_path / "bad.json"
        bad.write_text("{broken", encoding="utf-8")
        args = [
            "--root", str(root), "--allow-dev", "--output-dir", str(out_dir),
            "--routes-evidence", str(bad),
        ]
        expected_err = "Distribution verification failed:"
    else:
        raise AssertionError(f"Unhandled case_id: {case_id}")

    before = _tree_digests(root)
    proc = _run_verify_cli(*args)
    assert proc.returncode == 1
    assert "Distribution verification failed:" in proc.stderr
    assert expected_err in proc.stderr
    assert not out_dir.exists()
    assert _tree_digests(root) == before


# ============================================================================
# 9. Isolated end-to-end distribution build, install, transform & retention
# ============================================================================

# Independent clean-venv runner invoked on the retained wheel and sdist archives
# to verify installed behavior and emit real RDF/provenance/diagnostics artifacts
# for pytest-level rdflib assertions and cross-distribution isomorphism checks.
_INDEPENDENT_E2E_RUNNER = textwrap.dedent(
    """\
    import hashlib
    import importlib.metadata as md
    import json
    import os
    from pathlib import Path
    import subprocess
    import sys

    import ontouml_directkg

    expected_version = sys.argv[1]
    venv_root = Path(sys.argv[2]).resolve()
    disposable_repo = Path(sys.argv[3]).resolve()
    main_repo = Path(sys.argv[4]).resolve()
    input_path = Path(sys.argv[5]).resolve()
    meta_path = Path(sys.argv[6]).resolve()
    out_dir = Path(sys.argv[7]).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    pkg_file = Path(ontouml_directkg.__file__).resolve()
    assert pkg_file.is_relative_to(venv_root), f"Package not imported from clean venv: {pkg_file}"
    assert not pkg_file.is_relative_to(disposable_repo), f"Package leaked from disposable repo: {pkg_file}"
    assert not pkg_file.is_relative_to(main_repo), f"Package leaked from maintained repo: {pkg_file}"

    dist = md.distribution("ontouml-directkg")
    assert dist.version == expected_version
    assert ontouml_directkg.__version__ == expected_version
    assert md.version("rdflib") == "7.6.0"
    assert md.version("PyYAML") == "6.0.4"

    bin_dir = Path(sys.executable).parent
    cli_exe = bin_dir / ("ontouml-directkg.exe" if os.name == "nt" else "ontouml-directkg")
    assert cli_exe.is_file(), f"Console script missing: {cli_exe}"

    cli_ver = subprocess.run([str(cli_exe), "--version"], cwd=str(out_dir), capture_output=True, text=True)
    assert cli_ver.returncode == 0 and cli_ver.stdout.strip() == expected_version
    mod_ver = subprocess.run(
        [sys.executable, "-m", "ontouml_directkg", "--version"],
        cwd=str(out_dir), capture_output=True, text=True,
    )
    assert mod_ver.returncode == 0 and mod_ver.stdout.strip() == expected_version

    base_iri = "https://example.org/t-rel-ver#"

    # Mode 1: dkgm=import, provenance=embedded (API + console CLI)
    r1 = ontouml_directkg.convert(
        input_path, base_iri=base_iri, dkgm_vocabulary="import", provenance="embedded"
    )
    assert r1.outcome == "completed" and not any(d.severity == "ERROR" for d in r1.diagnostics)
    assert not r1.deliver(out_dir / "api_import.ttl").failures
    p1 = subprocess.run(
        [str(cli_exe), str(input_path), "-o", str(out_dir / "cli_import.ttl"),
         "--base-iri", base_iri, "--dkgm-vocabulary", "import", "--provenance", "embedded"],
        cwd=str(out_dir), capture_output=True, text=True,
    )
    assert p1.returncode == 0, p1.stderr

    # Mode 2: dkgm=embed, provenance=embedded (API + console CLI)
    r2 = ontouml_directkg.convert(
        input_path, base_iri=base_iri, dkgm_vocabulary="embed", provenance="embedded"
    )
    assert r2.outcome == "completed" and not any(d.severity == "ERROR" for d in r2.diagnostics)
    assert not r2.deliver(out_dir / "api_embed.ttl").failures
    p2 = subprocess.run(
        [str(cli_exe), str(input_path), "-o", str(out_dir / "cli_embed.ttl"),
         "--base-iri", base_iri, "--dkgm-vocabulary", "embed", "--provenance", "embedded"],
        cwd=str(out_dir), capture_output=True, text=True,
    )
    assert p2.returncode == 0, p2.stderr

    # Mode 3: dkgm=none, provenance=sidecar, material chains, metadata.yaml, diagnostics (API + console CLI)
    r3 = ontouml_directkg.convert(
        input_path, base_iri=base_iri, dkgm_vocabulary="none", provenance="sidecar",
        material_property_chains="omit-conflicting-constraints", metadata_file=meta_path,
    )
    assert r3.outcome == "completed" and not any(d.severity == "ERROR" for d in r3.diagnostics)
    assert not r3.deliver(out_dir / "api_none.ttl").failures
    p3 = subprocess.run(
        [str(cli_exe), str(input_path), "-o", str(out_dir / "cli_none.ttl"),
         "--base-iri", base_iri, "--dkgm-vocabulary", "none", "--provenance", "sidecar",
         "--material-property-chains", "omit-conflicting-constraints",
         "--metadata-file", str(meta_path), "--diagnostics-file", str(out_dir / "cli_none.diagnostics.json")],
        cwd=str(out_dir), capture_output=True, text=True,
    )
    assert p3.returncode == 0, p3.stderr

    # Mode 4: dkgm=import, provenance=none, iri_strategy=id (API + python -m CLI)
    r4 = ontouml_directkg.convert(
        input_path, base_iri=base_iri, dkgm_vocabulary="import", provenance="none", iri_strategy="id"
    )
    assert r4.outcome == "completed" and not any(d.severity == "ERROR" for d in r4.diagnostics)
    assert not r4.deliver(out_dir / "api_id.ttl").failures
    p4 = subprocess.run(
        [sys.executable, "-m", "ontouml_directkg", str(input_path), "-o", str(out_dir / "cli_id.ttl"),
         "--base-iri", base_iri, "--dkgm-vocabulary", "import", "--provenance", "none",
         "--iri-strategy", "id"],
        cwd=str(out_dir), capture_output=True, text=True,
    )
    assert p4.returncode == 0, p4.stderr

    print(json.dumps({
        "pkg_file": str(pkg_file),
        "dist_version": dist.version,
        "module_version": ontouml_directkg.__version__,
        "rdflib": md.version("rdflib"),
        "pyyaml": md.version("PyYAML"),
        "cli_version": cli_ver.stdout.strip(),
        "module_cli_version": mod_ver.stdout.strip(),
    }))
    """
)


def _representative_ontouml_model() -> dict:
    return {
        "id": "e2eRelVerProj",
        "name": "E2EReleaseVerification",
        "description": "Representative OntoUML model for T-REL-VER end-to-end verification.",
        "type": "Project",
        "model": {
            "id": "pkgRoot",
            "name": "Domain",
            "description": None,
            "type": "Package",
            "propertyAssignments": None,
            "contents": [
                {
                    "id": "cPerson", "name": "Person", "description": "A human person.",
                    "type": "Class", "propertyAssignments": None, "stereotype": "kind",
                    "isAbstract": False, "isDerived": False, "properties": [
                        {
                            "id": "aFullName", "name": "fullName", "description": None,
                            "type": "Property", "propertyAssignments": None, "stereotype": None,
                            "isDerived": False, "isReadOnly": False, "isOrdered": False,
                            "cardinality": "1", "propertyType": {"id": "dtString", "type": "Class"},
                            "subsettedProperties": None, "redefinedProperties": None,
                            "aggregationKind": "NONE",
                        }
                    ],
                    "isExtensional": None, "isPowertype": None, "order": None,
                    "literals": None, "restrictedTo": None,
                },
                {
                    "id": "dtString", "name": "string", "description": None,
                    "type": "Class", "propertyAssignments": None, "stereotype": "datatype",
                    "isAbstract": False, "isDerived": False, "properties": [],
                    "isExtensional": None, "isPowertype": None, "order": None,
                    "literals": None, "restrictedTo": None,
                },
                {
                    "id": "cOrganization", "name": "Organization", "description": None,
                    "type": "Class", "propertyAssignments": None, "stereotype": "kind",
                    "isAbstract": False, "isDerived": False, "properties": [],
                    "isExtensional": None, "isPowertype": None, "order": None,
                    "literals": None, "restrictedTo": None,
                },
                {
                    "id": "cTeam", "name": "Team", "description": None,
                    "type": "Class", "propertyAssignments": None, "stereotype": "collective",
                    "isAbstract": False, "isDerived": False, "properties": [],
                    "isExtensional": None, "isPowertype": None, "order": None,
                    "literals": None, "restrictedTo": None,
                },
                {
                    "id": "cEmployment", "name": "Employment", "description": None,
                    "type": "Class", "propertyAssignments": None, "stereotype": "relator",
                    "isAbstract": False, "isDerived": False, "properties": [],
                    "isExtensional": None, "isPowertype": None, "order": None,
                    "literals": None, "restrictedTo": None,
                },
                {
                    "id": "rEmployedBy", "name": "employedBy", "description": None,
                    "type": "Relation", "propertyAssignments": None, "stereotype": "material",
                    "isAbstract": False, "isDerived": False,
                    "properties": [
                        {
                            "id": "eMatSrc", "name": "employee", "description": None,
                            "type": "Property", "propertyAssignments": None, "stereotype": None,
                            "isDerived": False, "isReadOnly": False, "isOrdered": False,
                            "cardinality": "0..*", "propertyType": {"id": "cPerson", "type": "Class"},
                            "subsettedProperties": None, "redefinedProperties": None,
                            "aggregationKind": "NONE",
                        },
                        {
                            "id": "eMatTgt", "name": "employer", "description": None,
                            "type": "Property", "propertyAssignments": None, "stereotype": None,
                            "isDerived": False, "isReadOnly": False, "isOrdered": False,
                            "cardinality": "1..*", "propertyType": {"id": "cOrganization", "type": "Class"},
                            "subsettedProperties": None, "redefinedProperties": None,
                            "aggregationKind": "NONE",
                        },
                    ],
                },
                {
                    "id": "rMedEmployee", "name": "involvesEmployee", "description": None,
                    "type": "Relation", "propertyAssignments": None, "stereotype": "mediation",
                    "isAbstract": False, "isDerived": False,
                    "properties": [
                        {
                            "id": "eMed1Src", "name": "employmentRecord", "description": None,
                            "type": "Property", "propertyAssignments": None, "stereotype": None,
                            "isDerived": False, "isReadOnly": False, "isOrdered": False,
                            "cardinality": "1", "propertyType": {"id": "cEmployment", "type": "Class"},
                            "subsettedProperties": None, "redefinedProperties": None,
                            "aggregationKind": "NONE",
                        },
                        {
                            "id": "eMed1Tgt", "name": "employedPerson", "description": None,
                            "type": "Property", "propertyAssignments": None, "stereotype": None,
                            "isDerived": False, "isReadOnly": False, "isOrdered": False,
                            "cardinality": "1", "propertyType": {"id": "cPerson", "type": "Class"},
                            "subsettedProperties": None, "redefinedProperties": None,
                            "aggregationKind": "NONE",
                        },
                    ],
                },
                {
                    "id": "rMedEmployer", "name": "involvesEmployer", "description": None,
                    "type": "Relation", "propertyAssignments": None, "stereotype": "mediation",
                    "isAbstract": False, "isDerived": False,
                    "properties": [
                        {
                            "id": "eMed2Src", "name": "employmentAgreement", "description": None,
                            "type": "Property", "propertyAssignments": None, "stereotype": None,
                            "isDerived": False, "isReadOnly": False, "isOrdered": False,
                            "cardinality": "1", "propertyType": {"id": "cEmployment", "type": "Class"},
                            "subsettedProperties": None, "redefinedProperties": None,
                            "aggregationKind": "NONE",
                        },
                        {
                            "id": "eMed2Tgt", "name": "employingOrg", "description": None,
                            "type": "Property", "propertyAssignments": None, "stereotype": None,
                            "isDerived": False, "isReadOnly": False, "isOrdered": False,
                            "cardinality": "1", "propertyType": {"id": "cOrganization", "type": "Class"},
                            "subsettedProperties": None, "redefinedProperties": None,
                            "aggregationKind": "NONE",
                        },
                    ],
                },
                {
                    "id": "rTeamMember", "name": "belongsToTeam", "description": None,
                    "type": "Relation", "propertyAssignments": None, "stereotype": "memberOf",
                    "isAbstract": False, "isDerived": False,
                    "properties": [
                        {
                            "id": "eMemSrc", "name": "member", "description": None,
                            "type": "Property", "propertyAssignments": None, "stereotype": None,
                            "isDerived": False, "isReadOnly": False, "isOrdered": False,
                            "cardinality": "1..*", "propertyType": {"id": "cPerson", "type": "Class"},
                            "subsettedProperties": None, "redefinedProperties": None,
                            "aggregationKind": "NONE",
                        },
                        {
                            "id": "eMemTgt", "name": "team", "description": None,
                            "type": "Property", "propertyAssignments": None, "stereotype": None,
                            "isDerived": False, "isReadOnly": False, "isOrdered": False,
                            "cardinality": "1", "propertyType": {"id": "cTeam", "type": "Class"},
                            "subsettedProperties": None, "redefinedProperties": None,
                            "aggregationKind": "NONE",
                        },
                    ],
                },
                {
                    "id": "rDerivation", "name": None, "description": None,
                    "type": "Relation", "propertyAssignments": None, "stereotype": "derivation",
                    "isAbstract": False, "isDerived": False,
                    "properties": [
                        {
                            "id": "eDerSrc", "name": None, "description": None,
                            "type": "Property", "propertyAssignments": None, "stereotype": None,
                            "isDerived": False, "isReadOnly": False, "isOrdered": False,
                            "cardinality": "1", "propertyType": {"id": "rEmployedBy", "type": "Relation"},
                            "subsettedProperties": None, "redefinedProperties": None,
                            "aggregationKind": "NONE",
                        },
                        {
                            "id": "eDerTgt", "name": None, "description": None,
                            "type": "Property", "propertyAssignments": None, "stereotype": None,
                            "isDerived": False, "isReadOnly": False, "isOrdered": False,
                            "cardinality": "1", "propertyType": {"id": "cEmployment", "type": "Class"},
                            "subsettedProperties": None, "redefinedProperties": None,
                            "aggregationKind": "NONE",
                        },
                    ],
                },
            ],
        },
    }


def _strip_transient_provenance(graph: Graph, ont_iri: URIRef) -> Graph:
    """Strip transient activity UUID/timestamp/location provenance for RDF isomorphism."""
    spdx = Namespace("http://spdx.org/rdf/terms#")
    software_agent = URIRef("https://github.com/pedropaulofb/ontouml-directkg")
    cleaned = Graph()
    acts = set(graph.objects(ont_iri, PROV.wasGeneratedBy))
    drop_nodes = set(acts)
    for act in acts:
        for obj in graph.objects(act, PROV.used):
            drop_nodes.add(obj)
            for chk in graph.objects(obj, spdx.checksum):
                drop_nodes.add(chk)
    drop_nodes.add(software_agent)
    for s, p, o in graph:
        if s in drop_nodes or o in drop_nodes:
            continue
        cleaned.add((s, p, o))
    return cleaned


def _assert_rdf_provenance(
    graph: Graph,
    *,
    ont_iri: URIRef,
    expected_version: str,
    input_sha: str,
    meta_sha: str | None = None,
    output_sha: str | None = None,
) -> None:
    schema = Namespace("https://schema.org/")
    spdx = Namespace("http://spdx.org/rdf/terms#")
    software_agent = URIRef("https://github.com/pedropaulofb/ontouml-directkg")

    activities = list(graph.objects(ont_iri, PROV.wasGeneratedBy))
    assert len(activities) == 1
    act = activities[0]
    assert (act, RDF.type, PROV.Activity) in graph
    assert (act, PROV.wasAssociatedWith, software_agent) in graph
    assert (software_agent, RDF.type, PROV.SoftwareAgent) in graph
    assert (software_agent, RDF.type, schema.SoftwareApplication) in graph
    assert (software_agent, schema.name, Literal("OntoUML DirectKG")) in graph
    assert (software_agent, schema.softwareVersion, Literal(expected_version)) in graph

    checksums = {
        str(val)
        for _, _, node in graph.triples((None, spdx.checksum, None))
        for val in graph.objects(node, spdx.checksumValue)
    }
    assert input_sha in checksums
    if meta_sha is not None:
        assert meta_sha in checksums
    if output_sha is not None:
        assert output_sha in checksums


def test_release_verify_e2e_tagged_build_install_transform_and_bundle_retention(tmp_path: Path) -> None:
    """Rules: WP04 (tagged validation/runtime/provenance), WP05 (build/install/F1/F2), WP06 G02/G05/G06/G07/G08/G09, REL-02 (#16)."""
    rv = _load_release_verify()
    version = "1.0.0"
    tag = "v1.0.0"

    # 1. Construct a self-contained disposable tagged release candidate repo
    #    using the real production package tree and Apache-2.0 LICENSE.
    repo = tmp_path / "candidate_repo"
    source_modules = _make_disposable_source_tree(repo, version=version, copy_real_src=True)
    commit_sha, tag_sha = _init_git_repo(repo, tag=tag, annotated=True)
    before_repo = _tree_digests(repo)

    # Optional release evidence files matching publish-release.yml inputs.
    routes_ev = tmp_path / "routes-evidence.json"
    routes_ev.write_text(
        json.dumps({"repository": "perma-id/w3id.org", "path": "ids/directkg/.htaccess", "commit_sha": "a" * 40}),
        encoding="utf-8",
    )
    g03_ev = tmp_path / "g03-evidence.json"
    g03_ev.write_text(
        json.dumps({"run_id": 99001, "head_sha": commit_sha, "verified_job_count": 9}),
        encoding="utf-8",
    )
    notes_text = (
        f"# OntoUML DirectKG {tag}\n\n"
        f"Release `{version}` (`{tag}`), PID `https://w3id.org/directkg/releases/{tag}`.\n"
    )
    notes_snap = tmp_path / "release-notes-source.md"
    notes_snap.write_text(notes_text, encoding="utf-8")
    notes_ev = tmp_path / "notes-evidence.json"
    notes_ev.write_text(
        json.dumps({
            "path": f".github/release-notes/{tag}.md",
            "size": len(notes_text.encode("utf-8")),
            "sha256": _sha256_bytes(notes_text.encode("utf-8")),
        }),
        encoding="utf-8",
    )

    bundle_dir = tmp_path / "release_bundle"

    # 2. Execute the real scripts/release_verify.py CLI on the disposable tagged checkout.
    proc = _run_verify_cli(
        "--root", str(repo),
        "--tag", tag,
        "--tagged",
        "--output-dir", str(bundle_dir),
        "--routes-evidence", str(routes_ev),
        "--g03-evidence", str(g03_ev),
        "--notes-evidence", str(notes_ev),
        "--notes-snapshot", str(notes_snap),
    )
    assert proc.returncode == 0, f"release_verify.py failed:\nSTDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    assert f"Verified single build pair for ontouml-directkg {version} (tag: {tag})" in proc.stdout

    # 3. Verify zero mutation of the disposable tagged checkout.
    assert _tree_digests(repo) == before_repo
    assert _git(repo, "status", "--porcelain", "--untracked-files=normal") == ""

    # 4. Independently verify retained release bundle, SHA256SUMS.txt, and manifest.
    dist_dir = bundle_dir / "dist"
    wheel_path = dist_dir / f"ontouml_directkg-{version}-py3-none-any.whl"
    sdist_path = dist_dir / f"ontouml_directkg-{version}.tar.gz"
    assert sorted(p.name for p in dist_dir.iterdir()) == sorted([wheel_path.name, sdist_path.name])

    actual_wheel_sha = _sha256_bytes(wheel_path.read_bytes())
    actual_sdist_sha = _sha256_bytes(sdist_path.read_bytes())
    expected_checksums = (
        f"{actual_wheel_sha}  {wheel_path.name}\n"
        f"{actual_sdist_sha}  {sdist_path.name}\n"
    )
    assert (bundle_dir / "SHA256SUMS.txt").read_text(encoding="utf-8") == expected_checksums
    assert (bundle_dir / "release-notes.md").read_text(encoding="utf-8") == notes_text

    manifest = json.loads((bundle_dir / "release-manifest.json").read_text(encoding="utf-8"))
    assert manifest["schema_version"] == 1
    assert manifest["package_name"] == "ontouml-directkg"
    assert manifest["version"] == version
    assert manifest["tag"] == tag
    assert manifest["commit_sha"] == commit_sha
    assert manifest["tag_object_sha"] == tag_sha
    assert manifest["tag_object_type"] == "tag"
    assert manifest["project_pid"] == "https://w3id.org/directkg/"
    assert manifest["release_pid"] == f"https://w3id.org/directkg/releases/{tag}"
    assert manifest["artifacts"]["wheel"]["sha256"] == actual_wheel_sha
    assert manifest["artifacts"]["sdist"]["sha256"] == actual_sdist_sha
    assert manifest["artifacts"]["wheel"]["size"] == wheel_path.stat().st_size
    assert manifest["artifacts"]["sdist"]["size"] == sdist_path.stat().st_size
    assert manifest["verification"]["twine_and_markdown"]["twine_strict"] == "passed"
    assert manifest["verification"]["twine_and_markdown"]["markdown_backend"] == "readme_renderer.markdown+comrak"
    assert manifest["verification"]["wheel_clean_install"]["conversions_passed"] == 8
    assert manifest["verification"]["sdist_clean_install"]["conversions_passed"] == 8
    assert manifest["verification"]["wheel_clean_install"]["cross_interface_isomorphisms"] == 4
    assert manifest["verification"]["sdist_clean_install"]["cross_interface_isomorphisms"] == 4
    assert manifest["verification"]["cross_distribution_isomorphic"] is True

    # Cross-check retained bundle compatibility with release_publish.py verify-retained.
    verify_retained = subprocess.run(
        [
            sys.executable,
            str(PUBLISH_SCRIPT_PATH),
            "verify-retained",
            "--bundle-dir", str(bundle_dir),
            "--tag", tag,
            "--commit-sha", commit_sha,
            "--require-notes",
        ],
        capture_output=True,
        text=True,
        env=_clean_subprocess_env(),
        check=False,
    )
    assert verify_retained.returncode == 0, verify_retained.stderr

    # 5. Independently inspect both actual resulting archives (wheel and sdist).
    dist_info = f"ontouml_directkg-{version}.dist-info"
    with zipfile.ZipFile(wheel_path, "r") as zf:
        assert zf.testzip() is None
        wheel_names = set(zf.namelist())
        for rel, expected_bytes in source_modules.items():
            assert zf.read(f"ontouml_directkg/{rel}") == expected_bytes
        assert _sha256_bytes(zf.read(f"{dist_info}/licenses/LICENSE")) == _APACHE_LICENSE_SHA256
        wheel_meta_bytes = zf.read(f"{dist_info}/METADATA")
        meta_msg = Parser().parsestr(wheel_meta_bytes.decode("utf-8"))
        assert meta_msg.get("Version") == version
        assert meta_msg.get("Requires-Python") == ">=3.12"
        assert set(meta_msg.get_all("Requires-Dist") or []) == {"rdflib==7.6.0", "PyYAML==6.0.4"}
        wheel_hdr = Parser().parsestr(zf.read(f"{dist_info}/WHEEL").decode("utf-8"))
        assert (wheel_hdr.get("Root-Is-Purelib") or "").lower() == "true"
        assert wheel_hdr.get_all("Tag") == ["py3-none-any"]
        record_rows = list(csv.reader(StringIO(zf.read(f"{dist_info}/RECORD").decode("utf-8"))))
        assert {row[0] for row in record_rows} == wheel_names
        for member, digest_field, size_field in record_rows:
            if member == f"{dist_info}/RECORD":
                assert digest_field == "" and size_field == ""
            else:
                member_bytes = zf.read(member)
                assert digest_field == _record_hash(member_bytes)
                assert size_field == str(len(member_bytes))

    with tarfile.open(sdist_path, "r:gz") as tf:
        prefix = f"ontouml_directkg-{version}/"
        sdist_members = {
            m.name.removeprefix(prefix): tf.extractfile(m).read()
            for m in tf.getmembers()
            if m.isfile()
        }
    assert sdist_members["PKG-INFO"] == wheel_meta_bytes
    assert sdist_members["src/ontouml_directkg.egg-info/PKG-INFO"] == wheel_meta_bytes
    assert _sha256_bytes(sdist_members["LICENSE"]) == _APACHE_LICENSE_SHA256
    for rel, expected_bytes in source_modules.items():
        assert sdist_members[f"src/ontouml_directkg/{rel}"] == expected_bytes

    # 6. Independently install both retained archives into separate clean virtual
    #    environments outside the source checkout and verify installed execution,
    #    RDF outputs, provenance, DKGM modes, and cross-interface/cross-dist isomorphism.
    input_json_path = tmp_path / "e2e_input.json"
    input_bytes = json.dumps(_representative_ontouml_model(), indent=2).encode("utf-8")
    input_json_path.write_bytes(input_bytes)
    input_sha = _sha256_bytes(input_bytes)

    meta_yaml_path = tmp_path / "metadata.yaml"
    meta_bytes = (
        'title: "T-REL-VER Verification Ontology"\n'
        'keyword:\n'
        '  - "OntoUML"\n'
        '  - "release-verification"\n'
        'license: https://www.apache.org/licenses/LICENSE-2.0\n'
    ).encode("utf-8")
    meta_yaml_path.write_bytes(meta_bytes)
    meta_sha = _sha256_bytes(meta_bytes)

    runner_script = tmp_path / "independent_e2e_runner.py"
    runner_script.write_text(_INDEPENDENT_E2E_RUNNER, encoding="utf-8")

    clean_env = _clean_subprocess_env()
    dist_outputs: dict[str, Path] = {}
    for kind, archive in (("wheel", wheel_path), ("sdist", sdist_path)):
        venv_dir = tmp_path / f"indep-venv-{kind}"
        out_subdir = tmp_path / f"indep-out-{kind}"
        venv.create(venv_dir, with_pip=True, clear=True)
        vpy = rv._venv_python(venv_dir)

        install_cmd = [str(vpy), "-m", "pip", "install", "--no-cache-dir", "--disable-pip-version-check"]
        if kind == "sdist":
            install_cmd.extend(["--no-binary", "ontouml-directkg"])
        install_cmd.append(str(archive))
        inst = subprocess.run(install_cmd, cwd=str(tmp_path), env=clean_env, capture_output=True, text=True)
        assert inst.returncode == 0, f"Independent {kind} install failed:\n{inst.stderr}"

        chk = subprocess.run([str(vpy), "-m", "pip", "check"], cwd=str(tmp_path), env=clean_env, capture_output=True, text=True)
        assert chk.returncode == 0, f"pip check failed ({kind}):\n{chk.stdout}\n{chk.stderr}"

        run_probe = subprocess.run(
            [
                str(vpy),
                str(runner_script),
                version,
                str(venv_dir),
                str(repo),
                str(REPO_ROOT),
                str(input_json_path),
                str(meta_yaml_path),
                str(out_subdir),
            ],
            cwd=str(tmp_path),
            env=clean_env,
            capture_output=True,
            text=True,
        )
        assert run_probe.returncode == 0, f"Independent {kind} probe failed:\n{run_probe.stderr}"
        probe_info = json.loads(run_probe.stdout.strip().splitlines()[-1])
        assert probe_info["dist_version"] == version
        assert probe_info["module_version"] == version
        assert probe_info["cli_version"] == version
        assert probe_info["module_cli_version"] == version
        assert probe_info["rdflib"] == "7.6.0"
        assert probe_info["pyyaml"] == "6.0.4"
        dist_outputs[kind] = out_subdir

    # 7. Perform pytest-level rdflib assertions on RDF outputs, provenance,
    #    all three DKGM modes, cross-interface equivalence, and cross-dist equivalence.
    base = Namespace("https://example.org/t-rel-ver#")
    ont_iri = URIRef("https://example.org/t-rel-ver")
    dkgm_ont = URIRef("https://w3id.org/directkg/vocab/dkgm")
    dkgm = Namespace("https://w3id.org/directkg/vocab/dkgm#")

    parsed_by_dist: dict[str, dict[str, Graph]] = {}
    for kind, out_subdir in dist_outputs.items():
        api_import = Graph().parse(out_subdir / "api_import.ttl", format="turtle")
        cli_import = Graph().parse(out_subdir / "cli_import.ttl", format="turtle")
        assert (ont_iri, OWL.imports, dkgm_ont) in api_import
        assert (base.Person, RDF.type, OWL.Class) in api_import
        assert (base.fullName, RDF.type, OWL.DatatypeProperty) in api_import
        assert (base.employedBy, RDF.type, OWL.ObjectProperty) in api_import
        _assert_rdf_provenance(api_import, ont_iri=ont_iri, expected_version=version, input_sha=input_sha)
        _assert_rdf_provenance(cli_import, ont_iri=ont_iri, expected_version=version, input_sha=input_sha)
        assert isomorphic(
            _strip_transient_provenance(api_import, ont_iri),
            _strip_transient_provenance(cli_import, ont_iri),
        )

        api_embed = Graph().parse(out_subdir / "api_embed.ttl", format="turtle")
        cli_embed = Graph().parse(out_subdir / "cli_embed.ttl", format="turtle")
        assert (ont_iri, OWL.imports, dkgm_ont) not in api_embed
        for prop in ("memberOf", "subCollectionOf", "subQuantityOf", "componentOf"):
            assert (dkgm[prop], RDF.type, OWL.ObjectProperty) in api_embed
        chains = {
            s: tuple(Collection(api_embed, o))
            for s, _, o in api_embed.triples((None, OWL.propertyChainAxiom, None))
        }
        assert chains.get(dkgm.memberOf) == (dkgm.memberOf, dkgm.subCollectionOf)
        _assert_rdf_provenance(api_embed, ont_iri=ont_iri, expected_version=version, input_sha=input_sha)
        _assert_rdf_provenance(cli_embed, ont_iri=ont_iri, expected_version=version, input_sha=input_sha)
        assert isomorphic(
            _strip_transient_provenance(api_embed, ont_iri),
            _strip_transient_provenance(cli_embed, ont_iri),
        )

        api_none = Graph().parse(out_subdir / "api_none.ttl", format="turtle")
        cli_none = Graph().parse(out_subdir / "cli_none.ttl", format="turtle")
        assert (ont_iri, OWL.imports, dkgm_ont) not in api_none
        assert (dkgm.memberOf, RDF.type, OWL.ObjectProperty) in api_none
        assert (dkgm.subQuantityOf, RDF.type, OWL.ObjectProperty) not in api_none
        assert (ont_iri, PROV.wasGeneratedBy, None) not in api_none
        assert any(str(t) == "T-REL-VER Verification Ontology" for t in api_none.objects(ont_iri, DCTERMS.title))
        assert len(list(api_none.objects(base.employedBy, OWL.propertyChainAxiom))) == 1
        assert isomorphic(api_none, cli_none)

        api_none_sidecar = Graph().parse(out_subdir / "api_none.provenance.ttl", format="turtle")
        cli_none_sidecar = Graph().parse(out_subdir / "cli_none.provenance.ttl", format="turtle")
        _assert_rdf_provenance(
            api_none_sidecar,
            ont_iri=ont_iri,
            expected_version=version,
            input_sha=input_sha,
            meta_sha=meta_sha,
            output_sha=_sha256_bytes((out_subdir / "api_none.ttl").read_bytes()),
        )
        _assert_rdf_provenance(
            cli_none_sidecar,
            ont_iri=ont_iri,
            expected_version=version,
            input_sha=input_sha,
            meta_sha=meta_sha,
            output_sha=_sha256_bytes((out_subdir / "cli_none.ttl").read_bytes()),
        )
        diag_report = json.loads((out_subdir / "cli_none.diagnostics.json").read_text(encoding="utf-8"))
        assert diag_report.get("outcome") == "completed"
        assert any(e.get("code") == "DKGM_CHAINS_OMITTED" for e in diag_report.get("diagnostics", []))

        api_id = Graph().parse(out_subdir / "api_id.ttl", format="turtle")
        cli_id = Graph().parse(out_subdir / "cli_id.ttl", format="turtle")
        assert (base.cPerson, RDF.type, OWL.Class) in api_id
        assert (ont_iri, PROV.wasGeneratedBy, None) not in api_id
        assert isomorphic(api_id, cli_id)

        parsed_by_dist[kind] = {
            "import": _strip_transient_provenance(cli_import, ont_iri),
            "embed": _strip_transient_provenance(cli_embed, ont_iri),
            "none": cli_none,
            "id": cli_id,
        }

    # Cross-distribution RDF isomorphism across every mode (wheel vs sdist).
    for mode in ("import", "embed", "none", "id"):
        assert isomorphic(parsed_by_dist["wheel"][mode], parsed_by_dist["sdist"][mode]), (
            f"Wheel and sdist RDF outputs diverged for mode {mode!r}"
        )
