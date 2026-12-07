"""REL-02 / G05: build and verify one wheel and source distribution pair.

Install scripts/requirements-release.txt in a separate Python environment.
Run from the candidate checkout (or pass --root):

    python scripts/release_verify.py --tag v1.0.0 --tagged --output-dir /tmp/bundle
    python scripts/release_verify.py --allow-dev --output-dir /tmp/dev-bundle

This tool exports a clean source tree outside the checkout (never mutating or
dirtying the checkout), builds one wheel and one source distribution once,
inspects archive contents, RECORD integrity, licence, core metadata, strict
Twine validation and actual functioning Markdown rendering, independently
installs both archives into separate clean virtual environments outside the
checkout, executes representative Python API and CLI transformations across
all DKGM and provenance modes with RDF/provenance/isomorphism checks, and
writes immutable SHA256SUMS.txt and release-manifest.json outputs.

This tool never modifies repository files, creates tags or publishes artifacts.
"""

from __future__ import annotations

import argparse
import base64
import csv
from datetime import datetime, timezone
from email.parser import Parser
from hashlib import sha256
from html.parser import HTMLParser
from io import StringIO
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import venv
import zipfile

from packaging.utils import canonicalize_name
from packaging.version import InvalidVersion, Version
import readme_renderer.markdown


PACKAGE_NAME = "ontouml-directkg"
DIST_PREFIX = "ontouml_directkg"
PROJECT_URL = "https://w3id.org/directkg/"
REPOSITORY_URL = "https://github.com/pedropaulofb/ontouml-directkg"
SOFTWARE_TITLE = "OntoUML DirectKG"
AUTHOR_NAME = "Pedro Paulo Favato Barcelos"
LICENSE_EXPRESSION = "Apache-2.0"
LICENSE_FILE = "LICENSE"
LICENSE_DIGEST = "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"
REQUIRED_PYTHON = ">=3.12"
REQUIRED_DEPENDENCIES = {"rdflib==7.6.0", "PyYAML==6.0.4"}
NUMERIC_VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


class VerificationError(RuntimeError):
    """Raised when any G05 distribution-quality check fails."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise VerificationError(message)


def sha256_bytes(data: bytes) -> str:
    return sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def run_cmd(cmd: list[str], *, cwd: Path | None = None, env: dict[str, str] | None = None,
            label: str) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(cmd, cwd=str(cwd) if cwd else None, env=env,
                            capture_output=True, text=True)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout or "").strip()
        raise VerificationError(f"{label} failed (exit {result.returncode}): {detail}")
    return result


def git_output(root: Path, *args: str) -> str:
    return run_cmd(["git", "-C", str(root), *args], label=f"git {' '.join(args)}").stdout.strip()


def check_source_identity(root: Path, tag: str | None, *, tagged: bool, allow_dev: bool) -> dict:
    root = root.resolve()
    pyproject_path = root / "pyproject.toml"
    require(pyproject_path.is_file(), "pyproject.toml not found in source root")
    config = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    project = config["project"]
    require(canonicalize_name(project["name"], validate=True) == PACKAGE_NAME,
            f"Unexpected project.name: {project.get('name')!r}")
    raw_version = project["version"]
    require(isinstance(raw_version, str), "project.version must be a string")
    try:
        parsed = Version(raw_version)
    except InvalidVersion as exc:
        raise VerificationError(f"Invalid PEP 440 version {raw_version!r}: {exc}") from exc
    require(str(parsed) == raw_version, f"project.version must be canonical PEP 440, got {raw_version!r}")

    if tagged:
        require(tag is not None, "--tagged requires --tag")
        require(not allow_dev, "--allow-dev cannot be combined with --tagged")
    if tag is not None:
        require(not allow_dev, "--allow-dev cannot be combined with --tag")
        require(bool(NUMERIC_VERSION.fullmatch(raw_version)) and tag == "v" + raw_version,
                f"Release requires numeric X.Y.Z matching tag vX.Y.Z; got version={raw_version!r}, tag={tag!r}")
    else:
        require(allow_dev and parsed.is_devrelease,
                "Release verification requires --tag vX.Y.Z (use --allow-dev only for non-release dev rehearsals)")

    commit_sha = None
    tag_object_sha = None
    tag_object_type = None
    if tagged or (root / ".git").exists():
        toplevel = Path(git_output(root, "rev-parse", "--show-toplevel")).resolve()
        require(toplevel == root, f"Source root {root} is not git checkout root {toplevel}")
        commit_sha = git_output(root, "rev-parse", "HEAD")
        if tagged:
            require(tag is not None, "--tagged requires --tag")
            tag_commit = git_output(root, "rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}")
            require(commit_sha == tag_commit,
                    f"Checked-out HEAD ({commit_sha}) does not match refs/tags/{tag} ({tag_commit})")
            tag_object_sha = git_output(root, "rev-parse", "--verify", f"refs/tags/{tag}")
            tag_object_type = git_output(root, "cat-file", "-t", f"refs/tags/{tag}")
            status = git_output(root, "status", "--porcelain", "--untracked-files=normal")
            require(not status, f"Tagged source checkout must be clean:\n{status}")

    return {
        "project": project,
        "version": raw_version,
        "tag": tag,
        "commit_sha": commit_sha,
        "tag_object_sha": tag_object_sha,
        "tag_object_type": tag_object_type,
        "tagged": tagged,
    }


def export_clean_source(root: Path, dest: Path, *, tagged: bool) -> None:
    """Export an isolated build source tree without ever mutating the checkout."""
    dest.mkdir(parents=True, exist_ok=True)
    if tagged or (root / ".git").exists() and not git_output(root, "status", "--porcelain", "--untracked-files=normal"):
        archive = subprocess.run(
            ["git", "-C", str(root), "archive", "--format=tar", "HEAD"],
            capture_output=True,
        )
        require(archive.returncode == 0, f"git archive failed: {archive.stderr.decode('utf-8', 'replace')}")
        tar_path = dest.parent / "source-export.tar"
        tar_path.write_bytes(archive.stdout)
        try:
            with tarfile.open(tar_path, "r") as tf:
                tf.extractall(dest, filter="data")
        finally:
            tar_path.unlink(missing_ok=True)
        return

    # Non-tagged dirty dev rehearsal: copy only package build inputs.
    for rel in ("pyproject.toml", "README.md", "LICENSE"):
        shutil.copy2(root / rel, dest / rel)
    shutil.copytree(
        root / "src",
        dest / "src",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.egg-info"),
    )


def inventory_source_modules(source_root: Path) -> dict[str, bytes]:
    pkg_dir = source_root / "src" / DIST_PREFIX
    require(pkg_dir.is_dir(), f"Missing package directory {pkg_dir}")
    modules: dict[str, bytes] = {}
    for path in sorted(pkg_dir.rglob("*.py")):
        rel = path.relative_to(pkg_dir).as_posix()
        modules[rel] = path.read_bytes()
    require(bool(modules), "No production .py modules found under src/ontouml_directkg")
    return modules


def build_distributions(clean_source: Path, dist_dir: Path, version: str) -> tuple[Path, Path]:
    dist_dir.mkdir(parents=True, exist_ok=True)
    run_cmd(
        [sys.executable, "-m", "build", "--sdist", "--wheel", "--outdir", str(dist_dir), str(clean_source)],
        label="python -m build --sdist --wheel",
    )
    expected_wheel = f"{DIST_PREFIX}-{version}-py3-none-any.whl"
    expected_sdist = f"{DIST_PREFIX}-{version}.tar.gz"
    produced = sorted(p.name for p in dist_dir.iterdir())
    require(produced == sorted([expected_wheel, expected_sdist]),
            f"Expected exactly [{expected_sdist}, {expected_wheel}], built {produced}")
    return dist_dir / expected_wheel, dist_dir / expected_sdist


def verify_core_metadata(raw_metadata: str, project: dict, readme_bytes: bytes, label: str) -> str:
    msg = Parser().parsestr(raw_metadata)
    require(canonicalize_name(msg.get("Name", ""), validate=True) == PACKAGE_NAME,
            f"{label}: Name mismatch ({msg.get('Name')!r})")
    require(msg.get("Version") == project["version"],
            f"{label}: Version mismatch ({msg.get('Version')!r} != {project['version']!r})")
    require(msg.get("Summary") == project["description"],
            f"{label}: Summary mismatch")
    require(msg.get("Author") == AUTHOR_NAME,
            f"{label}: Author mismatch ({msg.get('Author')!r})")
    require(msg.get("License-Expression") == LICENSE_EXPRESSION,
            f"{label}: License-Expression mismatch ({msg.get('License-Expression')!r})")
    require(msg.get_all("License-File") == [LICENSE_FILE],
            f"{label}: License-File mismatch ({msg.get_all('License-File')!r})")
    require(msg.get("Requires-Python") == REQUIRED_PYTHON,
            f"{label}: Requires-Python mismatch ({msg.get('Requires-Python')!r})")

    requires_dist = set(msg.get_all("Requires-Dist") or [])
    require(requires_dist == REQUIRED_DEPENDENCIES,
            f"{label}: Requires-Dist mismatch ({requires_dist!r} != {REQUIRED_DEPENDENCIES!r})")

    keywords = {k.strip() for k in (msg.get("Keywords") or "").split(",") if k.strip()}
    require(keywords == set(project["keywords"]),
            f"{label}: Keywords mismatch ({keywords!r})")

    classifiers = msg.get_all("Classifier") or []
    require(len(classifiers) == len(project["classifiers"]) and set(classifiers) == set(project["classifiers"]),
            f"{label}: Classifiers mismatch")

    project_urls = {}
    for entry in msg.get_all("Project-URL") or []:
        key, sep, value = entry.partition(",")
        require(sep == ",", f"{label}: Malformed Project-URL header {entry!r}")
        project_urls[key.strip()] = value.strip()
    require(project_urls == project["urls"],
            f"{label}: Project-URL mismatch ({project_urls!r})")

    require((msg.get("Description-Content-Type") or "").strip().lower() == "text/markdown",
            f"{label}: Description-Content-Type must be text/markdown")

    description = msg.get_payload()
    require(isinstance(description, str) and bool(description.strip()),
            f"{label}: Empty long description")
    expected_readme = readme_bytes.decode("utf-8").replace("\r\n", "\n")
    require(description.replace("\r\n", "\n") == expected_readme,
            f"{label}: Archived long description differs from root README.md")
    return description


def inspect_wheel(wheel_path: Path, source_root: Path, source_modules: dict[str, bytes],
                  project: dict) -> tuple[bytes, str, dict]:
    version = project["version"]
    dist_info = f"{DIST_PREFIX}-{version}.dist-info"
    license_bytes = (source_root / LICENSE_FILE).read_bytes()
    require(sha256_bytes(license_bytes) == LICENSE_DIGEST,
            "Root LICENSE does not match accepted Apache-2.0 SHA-256")
    readme_bytes = (source_root / "README.md").read_bytes()

    expected_members = {f"{DIST_PREFIX}/{rel}" for rel in source_modules} | {
        f"{dist_info}/METADATA",
        f"{dist_info}/WHEEL",
        f"{dist_info}/RECORD",
        f"{dist_info}/entry_points.txt",
        f"{dist_info}/top_level.txt",
        f"{dist_info}/licenses/{LICENSE_FILE}",
    }

    with zipfile.ZipFile(wheel_path, "r") as zf:
        bad = zf.testzip()
        require(bad is None, f"Wheel zip integrity failure at {bad!r}")
        names = set(zf.namelist())
        require(len(names) == len(zf.namelist()), "Wheel contains duplicate archive entries")
        require(names == expected_members,
                f"Wheel entries mismatch.\nUnexpected: {sorted(names - expected_members)}\n"
                f"Missing: {sorted(expected_members - names)}")

        # Verify every production module is byte-identical to source.
        for rel, expected_bytes in source_modules.items():
            actual = zf.read(f"{DIST_PREFIX}/{rel}")
            require(actual == expected_bytes, f"Wheel module {rel} differs from source")

        # Verify complete licence byte-identity.
        wheel_license = zf.read(f"{dist_info}/licenses/{LICENSE_FILE}")
        require(wheel_license == license_bytes, "Wheel LICENSE differs from root LICENSE")

        # Verify WHEEL metadata declares pure-Python py3-none-any distribution.
        wheel_meta_text = zf.read(f"{dist_info}/WHEEL").decode("utf-8")
        wheel_msg = Parser().parsestr(wheel_meta_text)
        require((wheel_msg.get("Root-Is-Purelib") or "").strip().lower() == "true",
                f"Wheel Root-Is-Purelib must be true, got {wheel_msg.get('Root-Is-Purelib')!r}")
        require(wheel_msg.get_all("Tag") == ["py3-none-any"],
                f"Wheel Tag must be ['py3-none-any'], got {wheel_msg.get_all('Tag')!r}")

        # Verify console script entry point.
        entry_points = zf.read(f"{dist_info}/entry_points.txt").decode("utf-8")
        require("[console_scripts]" in entry_points
                and "ontouml-directkg = ontouml_directkg.cli:main" in entry_points,
                "Wheel entry_points.txt missing ontouml-directkg console script")

        # Verify RECORD covers every file with exact sha256 and byte size.
        record_text = zf.read(f"{dist_info}/RECORD").decode("utf-8")
        record_rows = list(csv.reader(StringIO(record_text)))
        recorded_names = set()
        for row in record_rows:
            require(len(row) == 3, f"Malformed RECORD row: {row!r}")
            member, digest_field, size_field = row
            require(member not in recorded_names, f"Duplicate RECORD entry: {member!r}")
            recorded_names.add(member)
            if member == f"{dist_info}/RECORD":
                require(digest_field == "" and size_field == "",
                        "RECORD self-entry must have empty hash and size")
                continue
            require(member in names, f"RECORD references missing wheel entry {member!r}")
            content = zf.read(member)
            expected_digest = "sha256=" + base64.urlsafe_b64encode(sha256(content).digest()).rstrip(b"=").decode("ascii")
            require(digest_field == expected_digest,
                    f"RECORD SHA-256 mismatch for {member}: {digest_field!r} != {expected_digest!r}")
            require(size_field == str(len(content)),
                    f"RECORD size mismatch for {member}: {size_field!r} != {len(content)}")
        require(recorded_names == names, "Wheel RECORD does not exactly match archive entries")

        metadata_bytes = zf.read(f"{dist_info}/METADATA")
        description = verify_core_metadata(
            metadata_bytes.decode("utf-8"), project, readme_bytes, "wheel METADATA"
        )

    return metadata_bytes, description, {"file_count": len(expected_members), "module_count": len(source_modules)}


def inspect_sdist(sdist_path: Path, source_root: Path, source_modules: dict[str, bytes],
                  project: dict, wheel_metadata_bytes: bytes) -> tuple[str, dict]:
    version = project["version"]
    prefix = f"{DIST_PREFIX}-{version}/"
    egg_info = f"src/{DIST_PREFIX}.egg-info"
    expected_files = (
        {"LICENSE", "PKG-INFO", "README.md", "pyproject.toml", "setup.cfg"}
        | {f"{egg_info}/{name}" for name in (
            "PKG-INFO", "SOURCES.txt", "dependency_links.txt",
            "entry_points.txt", "requires.txt", "top_level.txt",
        )}
        | {f"src/{DIST_PREFIX}/{rel}" for rel in source_modules}
    )

    found_files: dict[str, bytes] = {}
    with tarfile.open(sdist_path, "r:gz") as tf:
        for member in tf.getmembers():
            name = member.name
            require(not name.startswith("/") and ".." not in Path(name).parts,
                    f"Unsafe path in sdist: {name!r}")
            require(name == prefix.rstrip("/") or name.startswith(prefix),
                    f"Unexpected top-level member in sdist: {name!r}")
            if member.isdir():
                continue
            require(member.isfile(), f"Non-regular file member in sdist: {name!r}")
            rel = name.removeprefix(prefix)
            require(rel not in found_files, f"Duplicate sdist file entry: {rel!r}")
            extracted = tf.extractfile(member)
            require(extracted is not None, f"Could not read sdist member {name!r}")
            found_files[rel] = extracted.read()

    actual_set = set(found_files)
    require(actual_set == expected_files,
            f"Sdist file set mismatch.\nUnexpected: {sorted(actual_set - expected_files)}\n"
            f"Missing: {sorted(expected_files - actual_set)}")

    for rel, expected_bytes in source_modules.items():
        require(found_files[f"src/{DIST_PREFIX}/{rel}"] == expected_bytes,
                f"Sdist module {rel} differs from source")

    for root_file in ("LICENSE", "README.md", "pyproject.toml"):
        require(found_files[root_file] == (source_root / root_file).read_bytes(),
                f"Sdist {root_file} differs from source")

    require(found_files["PKG-INFO"] == wheel_metadata_bytes,
            "Sdist top-level PKG-INFO differs from wheel METADATA")
    require(found_files[f"{egg_info}/PKG-INFO"] == wheel_metadata_bytes,
            "Sdist egg-info PKG-INFO differs from wheel METADATA")

    description = verify_core_metadata(
        found_files["PKG-INFO"].decode("utf-8"),
        project,
        (source_root / "README.md").read_bytes(),
        "sdist PKG-INFO",
    )
    return description, {"file_count": len(found_files), "module_count": len(source_modules)}


class _RenderedLinkInspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.hrefs: list[str] = []
        self.srcs: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "a" and attr_map.get("href") is not None:
            self.hrefs.append(attr_map["href"] or "")
        if tag == "img" and attr_map.get("src") is not None:
            self.srcs.append(attr_map["src"] or "")


def verify_twine_and_markdown(wheel_path: Path, sdist_path: Path,
                              wheel_desc: str, sdist_desc: str) -> dict:
    # 1. Strict Twine validation.
    twine = run_cmd(
        [sys.executable, "-m", "twine", "check", "--strict", str(wheel_path), str(sdist_path)],
        label="twine check --strict",
    )
    combined_out = (twine.stdout + "\n" + twine.stderr).strip()
    require("FAILED" not in combined_out and "WARNING" not in combined_out,
            f"twine check --strict reported warnings or failures:\n{combined_out}")
    require(combined_out.count("PASSED") >= 2,
            f"Expected PASSED for both distributions in twine output:\n{combined_out}")

    # 2. Verify functioning Markdown backend (WP05 F2) — reject silent no-op fallback.
    try:
        import comrak  # noqa: F401
    except ImportError as exc:
        raise VerificationError("Functioning Markdown backend (comrak) is required for WP05 F2") from exc

    summary: dict[str, dict] = {}
    for label, desc in (("wheel", wheel_desc), ("sdist", sdist_desc)):
        stream = StringIO()
        rendered = readme_renderer.markdown.render(desc, stream=stream)
        warnings_text = stream.getvalue().strip()
        require(rendered is not None and bool(rendered.strip()),
                f"Markdown renderer returned empty output for {label} description: {warnings_text}")
        require(not warnings_text,
                f"Markdown renderer reported warnings for {label} description: {warnings_text}")
        require(SOFTWARE_TITLE in rendered,
                f"Rendered HTML for {label} description does not contain project title {SOFTWARE_TITLE!r}")
        inspector = _RenderedLinkInspector()
        inspector.feed(rendered)
        bad_hrefs = [h for h in inspector.hrefs if not h.startswith(("https://", "#"))]
        bad_srcs = [s for s in inspector.srcs if not s.startswith("https://")]
        require(not bad_hrefs,
                f"Rendered {label} description contains non-HTTPS/relative hyperlinks: {bad_hrefs}")
        require(not bad_srcs,
                f"Rendered {label} description contains non-HTTPS/relative image sources: {bad_srcs}")
        summary[label] = {
            "rendered_bytes": len(rendered.encode("utf-8")),
            "hyperlinks": len(inspector.hrefs),
            "images": len(inspector.srcs),
        }

    return {"twine_strict": "passed", "markdown_backend": "readme_renderer.markdown+comrak", "rendered": summary}


# Standalone probe executed INSIDE each clean installed venv (outside checkout).
_INSTALLED_PROBE = r"""
import importlib.metadata as md
import json
import os
from pathlib import Path
import subprocess
import sys

from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection
from rdflib.compare import isomorphic
from rdflib.namespace import DCTERMS, OWL, PROV, RDF, RDFS, XSD
import ontouml_directkg

expected_version = sys.argv[1]
venv_root = Path(sys.argv[2]).resolve()
source_root = Path(sys.argv[3]).resolve()
work_dir = Path(sys.argv[4]).resolve()
ref_ontology_out = Path(sys.argv[5]).resolve()

# 1. Verify import isolation (must come from clean venv site-packages, never checkout).
pkg_file = Path(ontouml_directkg.__file__).resolve()
assert pkg_file.is_relative_to(venv_root), f"Package imported outside clean venv: {pkg_file}"
assert not pkg_file.is_relative_to(source_root), f"Package leaked from source checkout: {pkg_file}"

# 2. Verify distribution metadata, runtime dependency pins, installed files & licence.
dist = md.distribution("ontouml-directkg")
assert dist.version == expected_version, f"dist.version={dist.version!r} != {expected_version!r}"
assert ontouml_directkg.__version__ == expected_version, f"__version__={ontouml_directkg.__version__!r}"
assert md.version("rdflib") == "7.6.0", f"rdflib version={md.version('rdflib')!r}"
assert md.version("PyYAML") == "6.0.4", f"PyYAML version={md.version('PyYAML')!r}"

src_pkg = source_root / "src" / "ontouml_directkg"
installed_pkg = pkg_file.parent
src_files = sorted(p.relative_to(src_pkg).as_posix() for p in src_pkg.rglob("*.py"))
inst_files = sorted(p.relative_to(installed_pkg).as_posix() for p in installed_pkg.rglob("*.py"))
assert src_files == inst_files, f"Installed module set mismatch: {inst_files} != {src_files}"
for rel in src_files:
    assert (installed_pkg / rel).read_bytes() == (src_pkg / rel).read_bytes(), f"Installed {rel} differs from source"

license_candidates = [f for f in (dist.files or []) if f.name == "LICENSE"]
assert len(license_candidates) == 1, f"Expected 1 installed LICENSE file, got {license_candidates}"
assert Path(dist.locate_file(license_candidates[0])).read_bytes() == (source_root / "LICENSE").read_bytes(), (
    "Installed LICENSE differs from root LICENSE"
)

# 3. Verify console script and python -m CLI entry points (--version and --help).
bin_dir = Path(sys.executable).parent
cli_exe = bin_dir / ("ontouml-directkg.exe" if os.name == "nt" else "ontouml-directkg")
assert cli_exe.is_file(), f"Installed console script missing: {cli_exe}"

for cmd in ([str(cli_exe), "--version"], [sys.executable, "-m", "ontouml_directkg", "--version"]):
    proc = subprocess.run(cmd, cwd=str(work_dir), capture_output=True, text=True)
    assert proc.returncode == 0 and proc.stdout.strip() == expected_version, (cmd, proc.returncode, proc.stdout, proc.stderr)

for cmd in ([str(cli_exe), "--help"], [sys.executable, "-m", "ontouml_directkg", "--help"]):
    proc = subprocess.run(cmd, cwd=str(work_dir), capture_output=True, text=True)
    assert proc.returncode == 0 and "Convert VP-plugin 0.5.3 OntoUML JSON to Turtle." in proc.stdout, (cmd, proc.returncode)

# 4. Self-contained representative OntoUML JSON model + Catalog metadata.yaml.
model = {
    "id": "relVerifyProject",
    "name": "ReleaseVerificationModel",
    "description": "Representative OntoUML model for release distribution verification.",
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
                        "cardinality": "1",
                        "propertyType": {"id": "dtString", "type": "Class"},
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
                        "subsettedProperties": None, "redefinedProperties": None, "aggregationKind": "NONE",
                    },
                    {
                        "id": "eMatTgt", "name": "employer", "description": None,
                        "type": "Property", "propertyAssignments": None, "stereotype": None,
                        "isDerived": False, "isReadOnly": False, "isOrdered": False,
                        "cardinality": "1..*", "propertyType": {"id": "cOrganization", "type": "Class"},
                        "subsettedProperties": None, "redefinedProperties": None, "aggregationKind": "NONE",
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
                        "subsettedProperties": None, "redefinedProperties": None, "aggregationKind": "NONE",
                    },
                    {
                        "id": "eMed1Tgt", "name": "employedPerson", "description": None,
                        "type": "Property", "propertyAssignments": None, "stereotype": None,
                        "isDerived": False, "isReadOnly": False, "isOrdered": False,
                        "cardinality": "1", "propertyType": {"id": "cPerson", "type": "Class"},
                        "subsettedProperties": None, "redefinedProperties": None, "aggregationKind": "NONE",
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
                        "subsettedProperties": None, "redefinedProperties": None, "aggregationKind": "NONE",
                    },
                    {
                        "id": "eMed2Tgt", "name": "employingOrg", "description": None,
                        "type": "Property", "propertyAssignments": None, "stereotype": None,
                        "isDerived": False, "isReadOnly": False, "isOrdered": False,
                        "cardinality": "1", "propertyType": {"id": "cOrganization", "type": "Class"},
                        "subsettedProperties": None, "redefinedProperties": None, "aggregationKind": "NONE",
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
                        "subsettedProperties": None, "redefinedProperties": None, "aggregationKind": "NONE",
                    },
                    {
                        "id": "eMemTgt", "name": "team", "description": None,
                        "type": "Property", "propertyAssignments": None, "stereotype": None,
                        "isDerived": False, "isReadOnly": False, "isOrdered": False,
                        "cardinality": "1", "propertyType": {"id": "cTeam", "type": "Class"},
                        "subsettedProperties": None, "redefinedProperties": None, "aggregationKind": "NONE",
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
                        "subsettedProperties": None, "redefinedProperties": None, "aggregationKind": "NONE",
                    },
                    {
                        "id": "eDerTgt", "name": None, "description": None,
                        "type": "Property", "propertyAssignments": None, "stereotype": None,
                        "isDerived": False, "isReadOnly": False, "isOrdered": False,
                        "cardinality": "1", "propertyType": {"id": "cEmployment", "type": "Class"},
                        "subsettedProperties": None, "redefinedProperties": None, "aggregationKind": "NONE",
                    },
                ],
            },
        ],
    },
}

input_path = work_dir / "model.json"
input_bytes = json.dumps(model, indent=2).encode("utf-8")
input_path.write_bytes(input_bytes)
import hashlib
input_sha = hashlib.sha256(input_bytes).hexdigest()

meta_path = work_dir / "metadata.yaml"
meta_bytes = (
    'title: "Release Verification Ontology"\n'
    'keyword:\n'
    '  - "OntoUML"\n'
    '  - "verification"\n'
    'license: https://www.apache.org/licenses/LICENSE-2.0\n'
).encode("utf-8")
meta_path.write_bytes(meta_bytes)
meta_sha = hashlib.sha256(meta_bytes).hexdigest()

BASE = Namespace("https://example.org/release-verify#")
ONT = URIRef("https://example.org/release-verify")
DKGM_ONT = URIRef("https://w3id.org/directkg/vocab/dkgm")
DKGM = Namespace("https://w3id.org/directkg/vocab/dkgm#")
SCHEMA = Namespace("https://schema.org/")
SPDX = Namespace("http://spdx.org/rdf/terms#")
SOFTWARE_AGENT = URIRef("https://github.com/pedropaulofb/ontouml-directkg")


def verify_provenance(graph: Graph, *, expected_output_sha: str | None = None,
                      expect_metadata: bool = False) -> None:
    activities = list(graph.objects(ONT, PROV.wasGeneratedBy))
    assert len(activities) == 1, f"Expected 1 provenance activity, got {activities}"
    act = activities[0]
    assert (act, RDF.type, PROV.Activity) in graph
    assert (act, PROV.wasAssociatedWith, SOFTWARE_AGENT) in graph
    assert (SOFTWARE_AGENT, RDF.type, PROV.SoftwareAgent) in graph
    assert (SOFTWARE_AGENT, RDF.type, SCHEMA.SoftwareApplication) in graph
    assert (SOFTWARE_AGENT, SCHEMA.name, Literal("OntoUML DirectKG")) in graph
    assert (SOFTWARE_AGENT, SCHEMA.softwareVersion, Literal(expected_version)) in graph

    checksums = {
        str(val) for _, _, node in graph.triples((None, SPDX.checksum, None))
        for val in graph.objects(node, SPDX.checksumValue)
    }
    assert input_sha in checksums, f"Input JSON SHA-256 missing from provenance: {checksums}"
    if expect_metadata:
        assert meta_sha in checksums, f"metadata.yaml SHA-256 missing from provenance: {checksums}"
    if expected_output_sha is not None:
        assert expected_output_sha in checksums, f"Output ontology SHA-256 missing from sidecar provenance"
    config_values = [
        str(val) for _, _, entity in graph.triples((act, PROV.used, None))
        for val in graph.objects(entity, PROV.value)
    ]
    assert len(config_values) == 1 and "dkgm_vocabulary:" in config_values[0], (
        f"Configuration YAML missing from provenance: {config_values}"
    )


def strip_provenance_for_compare(graph: Graph) -> Graph:
    # Remove transient activity UUID/timestamp/location triples for cross-interface comparison.
    cleaned = Graph()
    for p, ns in graph.namespaces():
        cleaned.bind(p, ns)
    acts = set(graph.objects(ONT, PROV.wasGeneratedBy))
    drop_nodes = set(acts)
    for act in acts:
        for obj in graph.objects(act, PROV.used):
            drop_nodes.add(obj)
            for chk in graph.objects(obj, SPDX.checksum):
                drop_nodes.add(chk)
    drop_nodes.add(SOFTWARE_AGENT)
    for s, p, o in graph:
        if s in drop_nodes or o in drop_nodes:
            continue
        cleaned.add((s, p, o))
    return cleaned


conversions_passed = 0

# Config 1: dkgm=import, provenance=embedded (API + CLI)
api1 = ontouml_directkg.convert(
    input_path, base_iri=str(BASE), dkgm_vocabulary="import", provenance="embedded"
)
assert api1.outcome == "completed" and not any(d.severity == "ERROR" for d in api1.diagnostics)
assert (ONT, OWL.imports, DKGM_ONT) in api1.ontology
assert (BASE.Person, RDF.type, OWL.Class) in api1.ontology
assert (BASE.fullName, RDF.type, OWL.DatatypeProperty) in api1.ontology
assert (BASE.employedBy, RDF.type, OWL.ObjectProperty) in api1.ontology
verify_provenance(api1.ontology)
conversions_passed += 1

cli1_out = work_dir / "cli1.ttl"
proc = subprocess.run(
    [str(cli_exe), str(input_path), "-o", str(cli1_out), "--base-iri", str(BASE),
     "--dkgm-vocabulary", "import", "--provenance", "embedded"],
    cwd=str(work_dir), capture_output=True, text=True,
)
assert proc.returncode == 0, proc.stderr
cli1_g = Graph().parse(cli1_out, format="turtle")
verify_provenance(cli1_g)
assert isomorphic(strip_provenance_for_compare(api1.ontology), strip_provenance_for_compare(cli1_g))
conversions_passed += 1

# Config 2: dkgm=embed, provenance=embedded (API + CLI)
api2 = ontouml_directkg.convert(
    input_path, base_iri=str(BASE), dkgm_vocabulary="embed", provenance="embedded"
)
assert api2.outcome == "completed" and not any(d.severity == "ERROR" for d in api2.diagnostics)
assert (ONT, OWL.imports, DKGM_ONT) not in api2.ontology
for prop in ("memberOf", "subCollectionOf", "subQuantityOf", "componentOf"):
    assert (DKGM[prop], RDF.type, OWL.ObjectProperty) in api2.ontology
chains_found = {
    s: tuple(Collection(api2.ontology, o))
    for s, _, o in api2.ontology.triples((None, OWL.propertyChainAxiom, None))
}
assert chains_found.get(DKGM.memberOf) == (DKGM.memberOf, DKGM.subCollectionOf)
verify_provenance(api2.ontology)
conversions_passed += 1

cli2_out = work_dir / "cli2.ttl"
proc = subprocess.run(
    [str(cli_exe), str(input_path), "-o", str(cli2_out), "--base-iri", str(BASE),
     "--dkgm-vocabulary", "embed", "--provenance", "embedded"],
    cwd=str(work_dir), capture_output=True, text=True,
)
assert proc.returncode == 0, proc.stderr
cli2_g = Graph().parse(cli2_out, format="turtle")
verify_provenance(cli2_g)
assert isomorphic(strip_provenance_for_compare(api2.ontology), strip_provenance_for_compare(cli2_g))
conversions_passed += 1

# Config 3: dkgm=none, provenance=sidecar, material_property_chains, metadata.yaml, diagnostics report (API + CLI)
api3_out = work_dir / "api3.ttl"
api3 = ontouml_directkg.convert(
    input_path, base_iri=str(BASE), dkgm_vocabulary="none", provenance="sidecar",
    material_property_chains="omit-conflicting-constraints", metadata_file=meta_path,
)
assert api3.outcome == "completed" and not any(d.severity == "ERROR" for d in api3.diagnostics)
assert any(d.code == "DKGM_CHAINS_OMITTED" and d.severity == "WARNING" for d in api3.diagnostics)
assert (ONT, OWL.imports, DKGM_ONT) not in api3.ontology
assert (DKGM.memberOf, RDF.type, OWL.ObjectProperty) in api3.ontology
assert (DKGM.subQuantityOf, RDF.type, OWL.ObjectProperty) not in api3.ontology
assert (ONT, PROV.wasGeneratedBy, None) not in api3.ontology
assert any(str(t) == "Release Verification Ontology" for t in api3.ontology.objects(ONT, DCTERMS.title))
mat_chains = list(api3.ontology.objects(BASE.employedBy, OWL.propertyChainAxiom))
assert len(mat_chains) == 1, f"Expected material property chain for employedBy, got {mat_chains}"
deliv3 = api3.deliver(api3_out)
assert not deliv3.failures
api3_sidecar = work_dir / "api3.provenance.ttl"
assert api3_sidecar.is_file()
verify_provenance(
    Graph().parse(api3_sidecar, format="turtle"),
    expected_output_sha=hashlib.sha256(api3_out.read_bytes()).hexdigest(),
    expect_metadata=True,
)
conversions_passed += 1

cli3_out = work_dir / "cli3.ttl"
cli3_diag = work_dir / "cli3.diagnostics.json"
proc = subprocess.run(
    [str(cli_exe), str(input_path), "-o", str(cli3_out), "--base-iri", str(BASE),
     "--dkgm-vocabulary", "none", "--provenance", "sidecar",
     "--material-property-chains", "omit-conflicting-constraints",
     "--metadata-file", str(meta_path), "--diagnostics-file", str(cli3_diag)],
    cwd=str(work_dir), capture_output=True, text=True,
)
assert proc.returncode == 0, proc.stderr
cli3_g = Graph().parse(cli3_out, format="turtle")
cli3_sidecar = work_dir / "cli3.provenance.ttl"
assert cli3_sidecar.is_file()
verify_provenance(
    Graph().parse(cli3_sidecar, format="turtle"),
    expected_output_sha=hashlib.sha256(cli3_out.read_bytes()).hexdigest(),
    expect_metadata=True,
)
diag_data = json.loads(cli3_diag.read_text(encoding="utf-8"))
assert diag_data.get("outcome") == "completed"
assert any(e.get("code") == "DKGM_CHAINS_OMITTED" for e in diag_data.get("diagnostics", []))
assert isomorphic(api3.ontology, cli3_g)
ref_ontology_out.write_bytes(cli3_out.read_bytes())
conversions_passed += 1

# Config 4: dkgm=import, provenance=none, iri_strategy=id (API + python -m CLI)
api4 = ontouml_directkg.convert(
    input_path, base_iri=str(BASE), dkgm_vocabulary="import", provenance="none", iri_strategy="id"
)
assert api4.outcome == "completed" and not any(d.severity == "ERROR" for d in api4.diagnostics)
assert (ONT, PROV.wasGeneratedBy, None) not in api4.ontology
assert (BASE.cPerson, RDF.type, OWL.Class) in api4.ontology
conversions_passed += 1

cli4_out = work_dir / "cli4.ttl"
proc = subprocess.run(
    [sys.executable, "-m", "ontouml_directkg", str(input_path), "-o", str(cli4_out),
     "--base-iri", str(BASE), "--dkgm-vocabulary", "import", "--provenance", "none",
     "--iri-strategy", "id"],
    cwd=str(work_dir), capture_output=True, text=True,
)
assert proc.returncode == 0, proc.stderr
assert isomorphic(api4.ontology, Graph().parse(cli4_out, format="turtle"))
conversions_passed += 1

print(json.dumps({
    "installed_from": str(pkg_file),
    "version": expected_version,
    "modules_verified": len(src_files),
    "conversions_passed": conversions_passed,
    "cross_interface_isomorphisms": 4,
}))
"""

_COMPARE_ISOMORPHIC = r"""
import sys
from rdflib import Graph
from rdflib.compare import isomorphic

left = Graph().parse(sys.argv[1], format="turtle")
right = Graph().parse(sys.argv[2], format="turtle")
assert isomorphic(left, right), "Wheel and sdist installed ontology outputs are not RDF-isomorphic"
print("Wheel and sdist ontology outputs are RDF-isomorphic.")
"""


def _venv_python(venv_dir: Path) -> Path:
    return venv_dir / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def verify_clean_install(archive: Path, kind: str, expected_version: str,
                         source_root: Path, work_parent: Path,
                         ref_ontology_out: Path) -> tuple[dict, Path]:
    venv_dir = work_parent / f"venv-{kind}"
    work_dir = work_parent / f"work-{kind}"
    work_dir.mkdir(parents=True, exist_ok=True)

    venv.create(venv_dir, with_pip=True, clear=True)
    vpy = _venv_python(venv_dir)
    require(vpy.is_file(), f"Failed to create clean venv python at {vpy}")

    clean_env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}
    install_cmd = [str(vpy), "-m", "pip", "install", "--no-cache-dir", "--disable-pip-version-check"]
    if kind == "sdist":
        install_cmd.extend(["--no-binary", PACKAGE_NAME])
    install_cmd.append(str(archive))
    run_cmd(install_cmd, cwd=work_dir, env=clean_env, label=f"clean {kind} install")
    run_cmd([str(vpy), "-m", "pip", "check"], cwd=work_dir, env=clean_env, label=f"pip check ({kind})")

    probe_script = work_parent / f"probe_{kind}.py"
    probe_script.write_text(_INSTALLED_PROBE, encoding="utf-8")
    proc = run_cmd(
        [str(vpy), str(probe_script), expected_version, str(venv_dir),
         str(source_root), str(work_dir), str(ref_ontology_out)],
        cwd=work_dir,
        env=clean_env,
        label=f"installed verification ({kind})",
    )
    return json.loads(proc.stdout.strip().splitlines()[-1]), vpy


def write_checksums(dist_dir: Path, wheel_name: str, sdist_name: str, out_path: Path) -> dict:
    lines = []
    for name in sorted([wheel_name, sdist_name]):
        digest = sha256_file(dist_dir / name)
        lines.append(f"{digest}  {name}\n")
    content = "".join(lines).encode("utf-8")
    out_path.write_bytes(content)
    return {"filename": out_path.name, "size": len(content), "sha256": sha256_bytes(content)}


def load_optional_json(path: Path | None, label: str) -> dict | None:
    if path is None:
        return None
    require(path.is_file(), f"{label} file not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def run(args: argparse.Namespace) -> None:
    root = args.root.resolve()
    identity = check_source_identity(root, args.tag, tagged=args.tagged, allow_dev=args.allow_dev)
    version = identity["version"]
    project = identity["project"]

    routes_evidence = load_optional_json(args.routes_evidence, "routes evidence")
    g03_evidence = load_optional_json(args.g03_evidence, "G03 evidence")
    notes_evidence = load_optional_json(args.notes_evidence, "release-notes evidence")

    with tempfile.TemporaryDirectory(prefix="directkg-release-verify-") as tmp:
        tmp_path = Path(tmp)
        clean_source = tmp_path / "source"
        build_dist = tmp_path / "dist"
        export_clean_source(root, clean_source, tagged=args.tagged)
        source_modules = inventory_source_modules(clean_source)

        wheel_path, sdist_path = build_distributions(clean_source, build_dist, version)

        # Confirm the source checkout itself was never dirtied by the build.
        if args.tagged:
            status = git_output(root, "status", "--porcelain", "--untracked-files=normal")
            require(not status, f"Tagged checkout became dirty during build:\n{status}")

        wheel_meta, wheel_desc, wheel_stats = inspect_wheel(wheel_path, clean_source, source_modules, project)
        sdist_desc, sdist_stats = inspect_sdist(sdist_path, clean_source, source_modules, project, wheel_meta)
        twine_md = verify_twine_and_markdown(wheel_path, sdist_path, wheel_desc, sdist_desc)

        wheel_ref = tmp_path / "wheel-ref.ttl"
        sdist_ref = tmp_path / "sdist-ref.ttl"
        wheel_install, wheel_vpy = verify_clean_install(
            wheel_path, "wheel", version, clean_source, tmp_path, wheel_ref
        )
        sdist_install, _ = verify_clean_install(
            sdist_path, "sdist", version, clean_source, tmp_path, sdist_ref
        )
        compare_script = tmp_path / "compare_iso.py"
        compare_script.write_text(_COMPARE_ISOMORPHIC, encoding="utf-8")
        clean_env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}
        run_cmd(
            [str(wheel_vpy), str(compare_script), str(wheel_ref), str(sdist_ref)],
            cwd=tmp_path,
            env=clean_env,
            label="wheel vs sdist RDF isomorphism",
        )

        # Retain exact verified distributions, SHA256SUMS.txt, and release-manifest.json.
        out_dir = args.output_dir.resolve()
        out_dist = out_dir / "dist"
        if out_dir.exists():
            require(not any(out_dir.iterdir()), f"Output directory must be empty: {out_dir}")
        out_dist.mkdir(parents=True, exist_ok=True)

        wheel_sha = sha256_file(wheel_path)
        sdist_sha = sha256_file(sdist_path)
        final_wheel = out_dist / wheel_path.name
        final_sdist = out_dist / sdist_path.name
        shutil.copy2(wheel_path, final_wheel)
        shutil.copy2(sdist_path, final_sdist)
        require(sha256_file(final_wheel) == wheel_sha, "Wheel SHA-256 changed while staging output")
        require(sha256_file(final_sdist) == sdist_sha, "Sdist SHA-256 changed while staging output")

        checksums_meta = write_checksums(out_dist, final_wheel.name, final_sdist.name, out_dir / "SHA256SUMS.txt")

        notes_snapshot_meta = None
        if notes_evidence is not None and args.notes_snapshot is not None:
            require(args.notes_snapshot.is_file(), f"Notes snapshot not found: {args.notes_snapshot}")
            dest_notes = out_dir / "release-notes.md"
            shutil.copy2(args.notes_snapshot, dest_notes)
            actual_notes_sha = sha256_file(dest_notes)
            require(actual_notes_sha == notes_evidence["sha256"],
                    "Release notes snapshot SHA-256 disagrees with notes evidence")
            notes_snapshot_meta = {
                "source_path": notes_evidence["path"],
                "bundle_path": dest_notes.name,
                "size": dest_notes.stat().st_size,
                "sha256": actual_notes_sha,
            }

        manifest = {
            "schema_version": 1,
            "package_name": PACKAGE_NAME,
            "version": version,
            "tag": identity["tag"],
            "commit_sha": identity["commit_sha"],
            "tag_object_sha": identity["tag_object_sha"],
            "tag_object_type": identity["tag_object_type"],
            "repository_url": REPOSITORY_URL,
            "project_pid": PROJECT_URL,
            "release_pid": f"{PROJECT_URL}releases/{identity['tag']}" if identity["tag"] else None,
            "built_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "routes_evidence": routes_evidence,
            "compatibility_evidence": g03_evidence,
            "release_notes": notes_snapshot_meta or notes_evidence,
            "artifacts": {
                "wheel": {
                    "filename": final_wheel.name,
                    "size": final_wheel.stat().st_size,
                    "sha256": wheel_sha,
                },
                "sdist": {
                    "filename": final_sdist.name,
                    "size": final_sdist.stat().st_size,
                    "sha256": sdist_sha,
                },
                "checksums": checksums_meta,
            },
            "verification": {
                "wheel_archive": wheel_stats,
                "sdist_archive": sdist_stats,
                "twine_and_markdown": twine_md,
                "wheel_clean_install": wheel_install,
                "sdist_clean_install": sdist_install,
                "cross_distribution_isomorphic": True,
            },
        }
        (out_dir / "release-manifest.json").write_text(
            json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )

    print(f"Verified single build pair for {PACKAGE_NAME} {version} (tag: {identity['tag'] or 'dev-rehearsal'})")
    print(f"  wheel: {final_wheel.name} ({final_wheel.stat().st_size} bytes, sha256={wheel_sha})")
    print(f"  sdist: {final_sdist.name} ({final_sdist.stat().st_size} bytes, sha256={sdist_sha})")
    print(f"  bundle: {out_dir}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--tag", help="Expected numeric release tag vX.Y.Z")
    parser.add_argument("--tagged", action="store_true", help="Require clean git checkout matching refs/tags/<tag>")
    parser.add_argument("--allow-dev", action="store_true", help="Allow non-release development rehearsal (0.0.0.dev1)")
    parser.add_argument("--output-dir", type=Path, required=True, help="Empty directory for verified release bundle")
    parser.add_argument("--routes-evidence", type=Path, help="Optional JSON metadata from W3ID route retrieval")
    parser.add_argument("--g03-evidence", type=Path, help="Optional JSON metadata from G03 compatibility check")
    parser.add_argument("--notes-evidence", type=Path, help="Optional JSON metadata from release-notes check")
    parser.add_argument("--notes-snapshot", type=Path, help="Optional reviewed release-notes Markdown to retain")
    args = parser.parse_args(argv)
    try:
        run(args)
    except (VerificationError, OSError, KeyError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(1, f"Distribution verification failed: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
