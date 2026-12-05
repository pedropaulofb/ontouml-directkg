"""WP04 / REL-02: synchronize and validate software release-source metadata.

Install scripts/requirements-release.txt in a separate Python environment.
Run from the candidate checkout (or pass --root):

    python scripts/release_metadata.py validate
    python scripts/release_metadata.py sync --tag v1.0.0 --routes PATH
    python scripts/release_metadata.py validate --tag v1.0.0 --routes PATH
    python scripts/release_metadata.py validate --tag v1.0.0 --routes PATH --tagged

The first command validates development metadata. For preparation, the owner
sets project.version in pyproject.toml first; sync never selects a version.
PATH is a retrieved copy of the registered W3ID ids/directkg/.htaccess.
Sync changes only designated shared fields, prints the changed paths and
leaves release wording, classifiers and badges to authorized preparation.
Validate is read-only and requires the complete release-source metadata.
Keep one explicit current-version declaration in each designated document:
README current-status and site index current-availability use "version `VERSION`"; getting-started uses
"**`VERSION`** as the development/release version" (not historical examples).
Review the diff, prose and provenance of the route evidence independently.
This tool neither authorizes release nor checks published destinations, builds
final distributions, creates tags, edits a tagged revision or publishes files.
"""

import argparse
import ast
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
import subprocess
import sys
import tomllib
from urllib.parse import unquote, urlsplit

from cffconvert import Citation
from jsonschema.exceptions import ValidationError
from packaging.utils import canonicalize_name
from packaging.version import InvalidVersion, Version
from ruamel.yaml import YAML
from ruamel.yaml.error import YAMLError


PACKAGE = "pyproject.toml"
CFF = "CITATION.cff"
PROVENANCE = "src/ontouml_directkg/provenance.py"
README = "README.md"
INDEX = "documentation/site/index.md"
START = "documentation/site/getting-started.md"
PID_REFERENCE = "documentation/site/reference/persistent-identifiers.md"

# Approved policy constraints (not another source of the software version).
PROJECT = "https://w3id.org/directkg/"
REPOSITORY = "https://github.com/pedropaulofb/ontouml-directkg"
SITE = "https://pedropaulofb.github.io/ontouml-directkg/"
TITLE = "OntoUML DirectKG"
AUTHOR = {"given-names": "Pedro Paulo", "family-names": "Favato Barcelos",
          "orcid": "https://orcid.org/0000-0003-2736-7817",
          "website": "https://w3id.org/pedropaulofb"}
KEYWORDS = {"OntoUML", "RDF", "OWL", "ontology engineering", "conceptual modeling",
            "knowledge graphs", "model transformation", "semantic web", "Python"}
DEPENDENCIES = {"rdflib==7.6.0", "PyYAML==6.0.4"}
URLS = {"Homepage": PROJECT, "Documentation": PROJECT + "docs",
        "Repository": PROJECT + "git", "Issues": PROJECT + "issues",
        "DKGM Vocabulary": PROJECT + "vocab/dkgm/docs"}
CLASSIFIERS = {"Environment :: Console", "Intended Audience :: Developers",
               "Intended Audience :: Science/Research", "Programming Language :: Python :: 3",
               "Topic :: Scientific/Engineering", "Topic :: Software Development :: Libraries :: Python Modules"}
RELEASE_CLASSIFIERS = CLASSIFIERS | {
    "Development Status :: 5 - Production/Stable", "Operating System :: MacOS :: MacOS X",
    "Operating System :: Microsoft :: Windows", "Operating System :: POSIX :: Linux",
    *("Programming Language :: Python :: " + v for v in ("3.12", "3.13", "3.14")),
}
DESCRIPTION = ("Independent Python library and CLI for transforming supported OntoUML "
               "models into domain-oriented RDF/OWL ontologies")
NUMERIC_VERSION = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")
RELEASE_ID = PROJECT + "releases/"
RELEASE_ID_DESCRIPTION = "Version-specific release identifier."
LICENSE_DIGEST = "c71d239df91726fc519c6eb72d318ec65820627232b2f796219e87dcf35d0ab4"

# Match only a designated current declaration, never an arbitrary version token.
VERSION_FIELDS = {
    PROVENANCE: r'(?m)^SOFTWARE_VERSION = "(?P<value>[^"\n]+)"$',
    README: r'(?m)^> \*\*Current status:[^\n]*?\bversion `(?P<value>[^`\n]+)`',
    INDEX: r'(?m)^## Current availability\n\n[^\n]*?\bversion `(?P<value>[^`\n]+)`',
    START: r'(?m)^The package declares[^\n]*?\*\*`(?P<value>[^`\n]+)`\*\* as the (?:development|release) version\b',
}
PACKAGE_AUTHOR = r'(?m)^authors = \[\n    \{ name = "(?P<value>[^"\n]+)" \},\n\]'
HISTORICAL_VERSION = r'(?m)^For the inspected revision, the version command prints `0\.0\.0\.dev1`\.'


class MetadataError(ValueError):
    """A missing or inconsistent required release-source field."""


def require(condition, message):
    if not condition:
        raise MetadataError(message)


def one_field(text, pattern, path):
    matches = list(re.finditer(pattern, text))
    require(len(matches) == 1, f"{path}: expected exactly one designated field, got {len(matches)}")
    return matches[0]


def replace_field(text, pattern, value, path):
    match = one_field(text, pattern, path)
    start, end = match.span("value")
    return text[:start] + value + text[end:]


def exact_members(values, expected, field):
    require(isinstance(values, list) and all(isinstance(v, str) for v in values)
            and len(values) == len(expected) and set(values) == expected,
            f"{field}: must contain exactly the approved values")


def read_text(root, path):
    return (root / path).read_text(encoding="utf-8")


def yaml_reader():
    reader = YAML()
    reader.preserve_quotes = True
    reader.indent(mapping=2, sequence=4, offset=2)
    return reader


def citation(text):
    data = yaml_reader().load(text)
    require(isinstance(data, dict) and data.get("cff-version") == "1.2.0",
            "CITATION.cff: CFF 1.2.0 is required")
    # cffconvert bundles and validates the real CFF 1.2.0 schema; no HTTP access.
    Citation(text).validate()
    require(data.get("type") == "software" and data.get("title") == TITLE,
            "CITATION.cff: software type/title mismatch")
    require(data.get("authors") == [AUTHOR], "CITATION.cff: approved author identity required")
    require(data.get("url") == URLS["Documentation"] and data.get("repository-code") == REPOSITORY,
            "CITATION.cff: documentation/direct repository URL mismatch")
    require(all(isinstance(data.get(k), str) and data[k].strip() for k in ("abstract", "message")),
            "CITATION.cff: preserve abstract and citation message")
    # No actual publication evidence exists at this gate. Do not silently remove
    # or manufacture a date, DOI or alternative citation for an unpublished release.
    require(set(data) == {"cff-version", "title", "type", "message", "authors", "version",
                          "license", "url", "repository-code", "identifiers", "abstract", "keywords"},
            "CITATION.cff: unexpected or missing field (no pre-publication date, DOI or alternative citation)")
    return data


def release_version(raw, tag):
    require(isinstance(raw, str), "project.version must be a string")
    version = Version(raw)
    require(str(version) == raw, "project.version must be canonical PEP 440")
    if tag is None:
        require(version.is_devrelease, "a release requires an explicit expected --tag")
        return None
    require(NUMERIC_VERSION.fullmatch(raw) and tag == "v" + raw,
            "release requires exact numeric X.Y.Z and matching vX.Y.Z tag (registered W3ID route)")
    return RELEASE_ID + tag


def check_routes(root, routes, tag):
    require(routes is not None, "release validation requires --routes with the registered W3ID configuration")
    # Reuse the repository's existing static route checker; no publication URL
    # need exist yet. Also require the exact rule that supports arbitrary numeric tags.
    result = subprocess.run([sys.executable, "-B", str(root / "vocabulary/scripts/tests/check_w3id_routes.py"),
                             str(routes.resolve())], capture_output=True, text=True)
    require(result.returncode == 0, "registered W3ID route check failed: " + result.stderr.strip())
    rule = (r"RewriteRule ^releases/(v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*))/?$ "
            + REPOSITORY + "/releases/tag/$1 [R=302,L]")
    require(rule in routes.read_text(encoding="utf-8").splitlines(),
            "registered numeric release rule is unavailable")
    print(f"Registered route evidence SHA-256: {sha256(routes.read_bytes()).hexdigest()}")
    print(f"Expected release destination (not an availability claim): {REPOSITORY}/releases/tag/{tag}")


def check_identifiers(data, expected, *, synchronize=False):
    identifiers = data.get("identifiers")
    require(isinstance(identifiers, list), "CITATION.cff: identifiers required")
    project = [i for i in identifiers if i.get("type") == "url" and i.get("value") == PROJECT]
    others = [i for i in identifiers if i not in project]
    require(len(project) == 1 and len(others) <= 1, "CITATION.cff: expected project and at most one release identifier")
    if others:
        old = others[0]
        # A previously synchronized numeric release may be advanced; reject a
        # mismatched, mutable, unregistered or speculative identifier instead.
        prior = data.get("version")
        allowed = {expected}
        if synchronize and isinstance(prior, str) and NUMERIC_VERSION.fullmatch(prior):
            allowed.add(RELEASE_ID + "v" + prior)
        allowed.discard(None)
        require(old.get("type") == "url" and old.get("value") in allowed
                and "version-specific release" in old.get("description", "").lower(),
                "CITATION.cff: unsupported or mismatched release identifier")
        require(expected is not None, "development source must not identify a release")
        if synchronize:
            old["value"] = expected
    elif expected is not None:
        require(synchronize, "CITATION.cff: missing version-specific release identifier")
        identifiers.append({"type": "url", "value": expected, "description": RELEASE_ID_DESCRIPTION})


def check_package(root, text, release, *, ready):
    config = tomllib.loads(text)
    p = config["project"]
    require(canonicalize_name(p["name"], validate=True) == "ontouml-directkg", "project.name mismatch")
    require(p.get("requires-python") == ">=3.12", "project.requires-python must be >=3.12")
    require(p.get("license") == "Apache-2.0" and p.get("license-files") == ["LICENSE"],
            "software licence or licence-file declaration mismatch")
    require(sha256(read_text(root, "LICENSE").encode("utf-8")).hexdigest() == LICENSE_DIGEST,
            "root LICENSE differs from the accepted complete licence text")
    exact_members(p.get("keywords"), KEYWORDS, "project.keywords")
    exact_members(p.get("dependencies"), DEPENDENCIES, "project.dependencies")
    lines = read_text(root, "tests/requirements.txt").splitlines()
    pins = [line.strip() for line in lines if line.lower().startswith(("rdflib", "pyyaml"))]
    exact_members(pins, DEPENDENCIES, "test runtime dependency pins")
    require(p.get("urls") == URLS, "package role-specific project URLs mismatch")
    require(p.get("scripts") == {"ontouml-directkg": "ontouml_directkg.cli:main"},
            "public CLI entry point mismatch")
    require(config["tool"]["setuptools"]["packages"]["find"] ==
            {"where": ["src"], "include": ["ontouml_directkg*"], "namespaces": False},
            "package discovery/import namespace mismatch")
    require(p.get("readme") == "README.md", "package long-description source mismatch")
    classifiers = p.get("classifiers")
    if ready or not release:
        exact_members(classifiers, RELEASE_CLASSIFIERS if release else CLASSIFIERS, "project.classifiers")
        require(p.get("description") == DESCRIPTION + ("." if release else " (under development)."),
                "project.description does not match the approved stage")
    else:
        require(isinstance(classifiers, list) and len(classifiers) == len(set(classifiers))
                and set(classifiers) in (CLASSIFIERS, RELEASE_CLASSIFIERS),
                "project.classifiers must match approved development or release set")
        require(p.get("description") in (DESCRIPTION + ".", DESCRIPTION + " (under development)."),
                "project.description mismatch")
    return p


def check_public(root, texts, cff, release, *, ready):
    title = cff["title"]
    name = cff["authors"][0]["given-names"] + " " + cff["authors"][0]["family-names"]
    site = tomllib.loads(read_text(root, "zensical.toml"))["project"]
    require(site["site_name"] == title and site["site_url"] == SITE and site["repo_url"] == REPOSITORY,
            "site title or deployment/repository URL mismatch")
    require(texts[README].splitlines()[0] == "# " + title, "README title mismatch")
    for path in (README, INDEX):
        require(title in texts[path] and f"[{name}]({AUTHOR['website']})" in texts[path]
                and AUTHOR["orcid"] in texts[path], f"{path}: title/author identity mismatch")
        require("[Apache License 2.0]" in texts[path] and REPOSITORY + "/blob/main/LICENSE" in texts[path],
                f"{path}: software licence declaration mismatch")
    for path in (README, START):
        require(all(fragment in texts[path] for fragment in
                    ('requires-python = ">=3.12"', "3.12, 3.13 and 3.14", "Ubuntu 24.04 x64",
                     "Windows Server 2025 x64", "macOS 15 ARM64"))
                and re.search(r"Python 3\.15 and later[^.\n]*(?:unverified|not (?:been )?verified)", texts[path]),
                f"{path}: approved compatibility boundaries missing")
        require(re.search(r"(?m)^(?:python -m )?pip install \.[ \t]*$", texts[path]),
                f"{path}: source installation command missing")
    require("Tested Python versions: 3.12, 3.13 and 3.14" in texts[README]
            and "Tested operating systems: Ubuntu 24.04 x64, Windows Server 2025 x64 and macOS 15 ARM64" in texts[README],
            "README: compatibility badge mismatch")
    badges = unquote(texts[README])
    require("badge/Python tested-3.12, 3.13, 3.14-" in badges
            and "badge/OS tested-Ubuntu 24.04 x64, Windows Server 2025 x64, macOS 15 ARM64-" in badges,
            "README: compatibility badge image value mismatch")
    require(REPOSITORY + "/blob/main/README.md#getting-started-with-the-current-repository" in texts[README]
            and "## Getting started with the current repository" in texts[README],
            "README: Python compatibility badge section anchor mismatch")
    require(not re.search(r"img\.shields\.io/(?:pypi/|github/v/release/)|zenodo\.org/badge/|DOI-[^\s)]+",
                          badges, re.I), "README: publication-dependent badge before publication")
    check_maturity_badge(texts[README], release, ready=ready)
    require(re.search(HISTORICAL_VERSION, texts[START]), "getting-started: historical version example changed")
    provenance = texts[PROVENANCE]
    require(f'software = URIRef("{REPOSITORY}")' in provenance
            and f'SCHEMA.name, Literal("{title}")' in provenance
            and "SCHEMA.softwareVersion, Literal(SOFTWARE_VERSION)" in provenance,
            "RDF software-agent identity, title or version derivation mismatch")
    require("from .provenance import SOFTWARE_VERSION as __version__" in
            read_text(root, "src/ontouml_directkg/__init__.py"), "Python version derivation mismatch")
    cli = read_text(root, "src/ontouml_directkg/cli.py")
    require("from .provenance import SOFTWARE_VERSION" in cli and
            'parser.add_argument("--version", action="version", version=SOFTWARE_VERSION)' in cli,
            "CLI version derivation mismatch")
    pid_doc = read_text(root, PID_REFERENCE)
    check_pid_inventory(pid_doc)
    # Candidate release references in these current public documents must not
    # advertise another version or an unsupported version-specific route.
    for path, content in ((README, texts[README]), (INDEX, texts[INDEX]),
                          (START, texts[START]), (PID_REFERENCE, pid_doc)):
        refs = re.findall(re.escape(RELEASE_ID) + r'([^\s`<>)\]"\x27]+)', content)
        require(all(ref in {"latest", "vX.Y.Z"} or (release is not None and RELEASE_ID + ref == release)
                    for ref in refs), f"{path}: unsupported or mismatched release PID")
    # Check explicit affirmative claims, not historical statements or the
    # qualification "does not assert that a distribution is published on PyPI".
    # A source check cannot certify arbitrary prose; G08 review remains required.
    for path, content in ((README, texts[README]), (INDEX, texts[INDEX]), (START, texts[START]),
                          (CFF, cff["abstract"] + "\n" + cff["message"])):
        require(not re.search(r"\b(?:now|already|currently) (?:published|available) on PyPI\b|"
                              r"(?m:^\s*(?:\*\*)?(?:OntoUML DirectKG|The (?:package|release|software)|"
                              r"Version [0-9.]+) (?:has been|is) (?:published|available) on PyPI\b)",
                              content, re.I), f"{path}: premature PyPI publication claim")
    if ready:
        if release:
            require("currently under development" not in cff["abstract"].lower(),
                    "CITATION.cff: stale development abstract")
            for path, stale in ((README, "Current status: development implementation"),
                                (INDEX, "A development Python library and CLI"),
                                (START, "as the development version")):
                require(stale not in texts[path], f"{path}: stale current-version development wording")
            for path in (README, INDEX):
                require("CITATION.cff" in texts[path] and release in texts[path],
                        f"{path}: release-specific software citation guidance missing")
            require(release in pid_doc, "PID reference: release-specific citation guidance missing")
            for path in (README, START):
                # The immutable package description must not promise a PyPI
                # installation before publication. Check the designated command
                # and the preceding conditional guidance; review prose at G08.
                commands = [match for match in re.finditer(
                    r'(?m)^(?:python -m )?pip install ["\x27]?(?P<name>[A-Za-z0-9._-]+)'
                    r'(?:==(?P<version>[0-9.]+))?["\x27]?[ \t]*$', texts[path]) if match["name"] != "."]
                require(commands, f"{path}: conditional PyPI installation command missing")
                for command in commands:
                    require(canonicalize_name(command["name"]) == "ontouml-directkg"
                            and command["version"] in (None, cff["version"]),
                            f"{path}: PyPI installation command does not match package/version")
                    preceding = texts[path][max(0, command.start() - 600):command.start()]
                    require(re.search(r"\b(?:once|after|when)\b[^.\n]{0,150}\b(?:published|publication|available)\b",
                                      preceding, re.I),
                            f"{path}: PyPI command requires conditional pre-publication guidance")


def check_maturity_badge(readme, release, *, ready):
    """Verify the designated linked static badge, not a detached text claim."""
    development = "development implementation"
    stable = "Production/Stable"
    stages = (development, stable)
    candidates = []
    # The current badge block follows the README title. A matching badge in
    # later prose or an example is not evidence for the designated badge.
    for line in readme.splitlines()[1:]:
        line = line.strip()
        if not line:
            continue
        if not line.startswith("[!["):
            break
        badge = re.fullmatch(r"\[!\[([^\]\n]+)\]\(([^)\n]+)\)\]\(https://[^)\n]+\)", line)
        if not badge:
            continue
        alt, image = badge.groups()
        url = urlsplit(image)
        if (re.search(r"project stage:|maturity:|development status:|^status:", alt, re.I)
                or any(stage in alt for stage in stages)
                or unquote(url.path).startswith("/badge/status-")):
            candidates.append((alt, url))
    require(len(candidates) == 1, "README: expected exactly one designated maturity badge")
    alt, url = candidates[0]
    claimed = [stage for stage in stages if stage in alt]
    # Validate the message of the same static Shields badge. Split the raw
    # path before decoding so an encoded slash in Production/Stable is data.
    badge_path = url.path.removeprefix("/badge/")
    parts = badge_path.split("-")
    require(url.scheme == "https" and url.netloc == "img.shields.io"
            and url.path.startswith("/badge/") and "/" not in badge_path and len(parts) == 3
            and all(parts) and len(claimed) == 1,
            "README: unsupported or ambiguous maturity badge")
    displayed = unquote(parts[1]).replace("_", " ")
    require(displayed == claimed[0], "README: maturity badge image value disagrees with alternative text")
    allowed = stages if release and not ready else (stable if release else development,)
    require(displayed in allowed, "README: maturity badge does not match the applicable preparation stage")


def check_pid_inventory(document):
    """Compare designated rows and abbreviation bindings to registered roles."""
    def section(heading):
        start = one_field(document, rf"(?m)^{re.escape(heading)}[ \t]*$",
                          "registered PID inventory").end()
        return re.split(r"(?m)^#{1,6} ", document[start:], maxsplit=1)[0]

    def table(heading, header):
        rows = [tuple(cell.strip().strip("`") for cell in line.strip()[1:-1].split("|"))
                for line in section(heading).splitlines()
                if line.strip().startswith("|") and line.strip().endswith("|")]
        require(len(rows) >= 2 and rows[0] == header
                and len(rows[1]) == len(header)
                and all(re.fullmatch(r":?-{3,}:?", cell) for cell in rows[1])
                and all(len(row) == len(header) for row in rows[2:]),
                "registered PID inventory mismatch: malformed designated table")
        return rows[2:]

    definitions = section("## Registered identifiers")
    for name, value in (("SITE", SITE.rstrip("/")), ("REPO", REPOSITORY)):
        binding = one_field(definitions, rf"(?m)^- \*\*{name}\*\*: `(?P<value>[^`\n]+)`\s*$",
                            "registered PID inventory")
        require(binding["value"] == value, f"registered PID inventory mismatch: {name} binding")

    rows = table("### Project and distribution identifiers",
                 ("PID path / pattern", "Resource or purpose", "Configured redirect destination",
                  "HTTP", "Qualification"))
    expected = {
        "/": SITE, "/docs": SITE, "/git": REPOSITORY, "/issues": REPOSITORY + "/issues",
        "/pypi": "https://pypi.org/project/ontouml-directkg/",
        "/releases/latest": REPOSITORY + "/releases/latest",
        "/releases/vX.Y.Z": REPOSITORY + "/releases/tag/vX.Y.Z",
    }
    for path, target in expected.items():
        matching = [row for row in rows if row[0] == path]
        require(len(matching) == 1, f"registered PID inventory mismatch: expected one row for {path}")
        destination, status = matching[0][2:4]
        for alias, base in (("SITE", SITE.rstrip("/")), ("REPO", REPOSITORY)):
            if destination == alias or destination.startswith(alias + "/"):
                destination = base + destination[len(alias):]
                break
        require(destination == target and status == "302",
                f"registered PID inventory mismatch: {path} must redirect to {target} with HTTP 302")

    purposes = table("## Which identifier should I use?", ("Purpose", "Persistent identifier"))
    for role, suffix in (("Project entry point", ""), ("Documentation website", "docs"),
                         ("Git repository", "git"), ("Project issue tracker", "issues"),
                         ("PyPI distribution page (when available)", "pypi"),
                         ("Latest GitHub release (when available)", "releases/latest")):
        require([row[1] for row in purposes if row[0] == role] == [PROJECT + suffix],
                f"registered PID inventory mismatch: {role} identifier")


def check_tagged(root, tag):
    require(tag is not None, "--tagged requires --tag")
    def git(*args):
        return subprocess.check_output(["git", "-C", str(root), *args], text=True).strip()
    require(Path(git("rev-parse", "--show-toplevel")).resolve() == root,
            "tagged source root must be the actual checkout root")
    require(git("rev-parse", "HEAD") == git("rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}"),
            "checked-out HEAD does not match the expected tag")
    require(not git("status", "--porcelain", "--untracked-files=normal"),
            "tagged source must be clean")
    print("Validated tagged source commit: " + git("rev-parse", "HEAD"))


def check_runtime_version(text, version):
    module = ast.parse(text)
    statements = [n for n in module.body if isinstance(n, (ast.Assign, ast.AnnAssign))
                  and any(isinstance(t, ast.Name) and t.id == "SOFTWARE_VERSION"
                          for t in (n.targets if isinstance(n, ast.Assign) else [n.target]))]
    require(len(statements) == 1 and isinstance(statements[0].value, ast.Constant)
            and statements[0].value.value == version,
            "provenance.py: expected one literal SOFTWARE_VERSION assignment matching project.version")


def run(root, command, tag=None, routes=None, tagged=False):
    sync = command == "sync"
    require(not (sync and tagged), "sync is prohibited on tagged source")
    if tagged:
        check_tagged(root, tag)
    if sync and tag:
        # A retrieved, already-existing release tag must never be treated as
        # an editable preparation candidate. No remote mutation or fetch here.
        existing = subprocess.run(["git", "-C", str(root), "show-ref", "--verify", "--quiet",
                                   f"refs/tags/{tag}"], capture_output=True)
        require(existing.returncode != 0, "sync is prohibited after the expected tag exists locally")
    paths = (PACKAGE, CFF, *VERSION_FIELDS)
    if sync:
        for path in paths:
            target = root / path
            require(target.resolve().is_relative_to(root) and not target.is_symlink(),
                    f"{path}: synchronization target must be a regular checkout path")
    original_bytes = {path: (root / path).read_bytes() for path in paths}
    original = {path: read_text(root, path) for path in paths}
    texts = dict(original)
    raw = tomllib.loads(texts[PACKAGE])["project"]["version"]
    release = release_version(raw, tag)
    if release:
        check_routes(root, routes, tag)
    p = check_package(root, texts[PACKAGE], release, ready=not sync)
    data = citation(texts[CFF])
    check_identifiers(data, release, synchronize=sync)
    name = data["authors"][0]["given-names"] + " " + data["authors"][0]["family-names"]
    if sync:
        # Only the single designated package author is derived from CFF.
        if p.get("authors") != [{"name": name}]:
            require(isinstance(p.get("authors"), list) and len(p["authors"]) == 1
                    and set(p["authors"][0]) == {"name"}, "unexpected package author structure")
            texts[PACKAGE] = replace_field(texts[PACKAGE], PACKAGE_AUTHOR, name, PACKAGE)
        data["version"] = raw
        data["license"] = p["license"]
        if data.get("keywords") != p["keywords"]:
            data["keywords"] = p["keywords"]
        buffer = StringIO()
        yaml_reader().dump(data, buffer)
        texts[CFF] = buffer.getvalue()
        for path, pattern in VERSION_FIELDS.items():
            texts[path] = replace_field(texts[path], pattern, raw, path)
        # Validate all planned content before any writes. Reparse after edits;
        # leave unrelated prose and file contents alone.
        p = check_package(root, texts[PACKAGE], release, ready=False)
        data = citation(texts[CFF])
    require(p.get("authors") == [{"name": name}], "package author differs from CFF full name")
    require(data.get("version") == raw and data.get("license") == p["license"],
            "CFF version/licence differs from pyproject.toml")
    exact_members(data.get("keywords"), set(p["keywords"]), "CFF keywords")
    check_identifiers(data, release)
    for path, pattern in VERSION_FIELDS.items():
        require(one_field(texts[path], pattern, path).group("value") == raw, f"{path}: current version mismatch")
    check_runtime_version(texts[PROVENANCE], raw)
    check_public(root, texts, data, release, ready=not sync)
    if sync:
        updates = {}
        for path in paths:
            require((root / path).read_bytes() == original_bytes[path], f"{path}: changed during preparation")
            if texts[path] != original[path]:
                content = texts[path]
                if b"\r\n" in original_bytes[path]:
                    require(b"\n" not in original_bytes[path].replace(b"\r\n", b""),
                            f"{path}: mixed line endings; normalize before synchronization")
                    content = content.replace("\n", "\r\n")
                updates[path] = content.encode("utf-8")
        for path, content in updates.items():
            (root / path).write_bytes(content)
            print("Synchronized " + path)
        print("Shared metadata synchronized; review the diff and run validate after authorized preparation.")
    else:
        print("Source metadata validated (read-only); no release or publication authorization implied.")
    print(f"Software version: {raw}; expected tag: {tag or 'none (development)'}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("sync", "validate"))
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--tag", help="expected release tag; not created by this command")
    parser.add_argument("--routes", type=Path, help="retrieved registered DirectKG W3ID .htaccess")
    parser.add_argument("--tagged", action="store_true", help="validate a clean checkout of the expected tag")
    args = parser.parse_args()
    try:
        run(args.root.resolve(), args.command, args.tag, args.routes, args.tagged)
    except (MetadataError, InvalidVersion, ValidationError, YAMLError, ValueError, KeyError,
            TypeError, OSError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"Metadata validation failed: {exc}\n")


if __name__ == "__main__":
    main()
