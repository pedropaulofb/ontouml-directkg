"""Permanent regression tests for scripts/release_publish.py and .github/workflows/publish-release.yml (REL-02 / #16).

Covers coordinated publication gate checks, retained artifact verification,
fresh publication, partial PyPI and GitHub Release recovery, idempotent
verification of already-completed publications, PyPI-before-GitHub ordering,
fail-closed handling of missing/inconsistent/corrupted/uncertain state,
protection against unauthorized mutation or duplication of published artifacts,
and static workflow contract invariants for .github/workflows/publish-release.yml.
Also covers Issue #89 WP2 / D89-01 workflow cache-access restrictions, early
executable-source provenance guards, and downstream single-producer identity
verification contracts (including isolated local Git fixture execution).

All tests execute against deterministic disposable repositories, synthetic
artifacts, and controlled local loopback HTTP simulations. They never mutate
maintained repository metadata, create public tags, or perform external network
or publication operations.

Release-tooling dependencies (scripts/requirements-release.txt) remain isolated
from converter runtime and development-test dependencies (pyproject.toml and
tests/requirements.txt). When those isolated dependencies are absent—such as in
the converter-only nine-job compatibility matrix—this module collects all node
IDs deterministically and skips execution cleanly without affecting converter
tests.
"""

from __future__ import annotations

import base64
from contextlib import contextmanager
from dataclasses import dataclass
from hashlib import sha256
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import importlib.util
import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import threading
from typing import Any
from urllib.parse import parse_qs, urlsplit

import pytest
import yaml


REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "scripts" / "release_publish.py"
WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "publish-release.yml"
COMPAT_WORKFLOW_PATH = REPO_ROOT / ".github" / "workflows" / "test-compatibility.yml"

_RELEASE_PUBLISH_DEP_MODULES = ("packaging", "requests")


def _missing_release_publish_deps() -> tuple[str, ...]:
    missing: list[str] = []
    for mod in _RELEASE_PUBLISH_DEP_MODULES:
        try:
            spec = importlib.util.find_spec(mod)
        except ModuleNotFoundError:
            spec = None
        if spec is None:
            missing.append(mod)
    return tuple(missing)


_MISSING_RELEASE_PUBLISH_DEPS = _missing_release_publish_deps()

pytestmark = pytest.mark.skipif(
    bool(_MISSING_RELEASE_PUBLISH_DEPS),
    reason=(
        "Requires isolated release-tooling dependencies from scripts/requirements-release.txt; "
        f"missing: {', '.join(_MISSING_RELEASE_PUBLISH_DEPS)}"
    ),
)

_RELEASE_PUBLISH_MODULE = None


def _load_release_publish():
    """Import scripts/release_publish.py lazily once release deps are verified."""
    global _RELEASE_PUBLISH_MODULE
    if _RELEASE_PUBLISH_MODULE is None:
        spec = importlib.util.spec_from_file_location("_directkg_release_publish", SCRIPT_PATH)
        assert spec is not None and spec.loader is not None
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _RELEASE_PUBLISH_MODULE = module
    return _RELEASE_PUBLISH_MODULE


def _sha256_bytes(data: bytes) -> str:
    return sha256(data).hexdigest()


def _clean_subprocess_env(extra: dict[str, str] | None = None) -> dict[str, str]:
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in {"GITHUB_TOKEN", "GH_TOKEN"}
    }
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if extra:
        env.update(extra)
    return env


def _run_cli(*cli_args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), *cli_args],
        capture_output=True,
        text=True,
        env=_clean_subprocess_env(env),
        check=False,
    )


def _invoke_subcommand(argv: list[str]) -> None:
    """Invoke a parsed subcommand directly so tests can assert exact exception types."""
    rp = _load_release_publish()
    args = rp.build_parser().parse_args(argv)
    args.func(args)


def _assert_subcommand_fails(
    argv: list[str],
    *,
    expected_exc: type[BaseException] | tuple[type[BaseException], ...],
    match: str,
) -> BaseException:
    assert match, "Negative controls must assert a specific non-empty error pattern"
    with pytest.raises(expected_exc, match=match) as exc_info:
        _invoke_subcommand(argv)
    return exc_info.value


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


def _create_symlink_or_skip(link_path: Path, target_path: Path) -> None:
    try:
        link_path.symlink_to(target_path)
    except OSError:
        pytest.skip("Platform does not permit creating test symlinks")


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


def _valid_release_notes_text(tag: str = "v1.0.0") -> str:
    version = tag[1:]
    return (
        f"# OntoUML DirectKG {tag}\n\n"
        f"Software version `{version}` released as tag `{tag}`.\n\n"
        "- Project identifier: `https://w3id.org/directkg/`\n"
        f"- Version-specific release identifier: `https://w3id.org/directkg/releases/{tag}`\n"
        "- Mutable latest alias: `https://w3id.org/directkg/releases/latest`\n"
        "- Pattern reference: `https://w3id.org/directkg/releases/vX.Y.Z`\n"
        "- PyPI distribution: `https://w3id.org/directkg/pypi`\n"
    )


def _make_disposable_git_repo(
    tmp_path: Path,
    *,
    tag: str = "v1.0.0",
    pyproject_version: str = "1.0.0",
    annotated: bool = True,
    create_tag: bool = True,
    notes_text: str | None = None,
    subdir_name: str = "repo",
) -> tuple[Path, str, str | None]:
    repo = tmp_path / subdir_name
    repo.mkdir(parents=True, exist_ok=True)
    _git(repo, "init", "-b", "main")
    _git(repo, "config", "user.name", "DirectKG Test")
    _git(repo, "config", "user.email", "directkg-test@example.invalid")

    (repo / "pyproject.toml").write_text(
        f'[project]\nname = "ontouml-directkg"\nversion = "{pyproject_version}"\n',
        encoding="utf-8",
    )
    notes_file = repo / ".github" / "release-notes" / f"{tag}.md"
    notes_file.parent.mkdir(parents=True, exist_ok=True)
    notes_file.write_text(
        _valid_release_notes_text(tag) if notes_text is None else notes_text,
        encoding="utf-8",
    )
    _git(repo, "add", ".")
    _git(repo, "commit", "-m", f"Prepare {tag}")
    commit_sha = _git(repo, "rev-parse", "HEAD")
    _git(repo, "update-ref", "refs/remotes/origin/main", commit_sha)

    tag_sha: str | None = None
    if create_tag:
        if annotated:
            _git(repo, "tag", "-a", tag, "-m", f"Release {tag}")
        else:
            _git(repo, "tag", tag)
        tag_sha = _git(repo, "rev-parse", f"refs/tags/{tag}")
    return repo, commit_sha, tag_sha


@dataclass
class BundleSpec:
    bundle_dir: Path
    tag: str
    version: str
    commit_sha: str
    wheel_name: str
    sdist_name: str
    wheel_bytes: bytes
    sdist_bytes: bytes
    wheel_sha: str
    sdist_sha: str
    checksums_bytes: bytes
    checksums_sha: str
    notes_bytes: bytes | None
    notes_sha: str | None
    manifest: dict[str, Any]


def _make_retained_bundle(
    tmp_path: Path,
    *,
    tag: str = "v1.0.0",
    commit_sha: str = "a" * 40,
    include_notes: bool = True,
    include_g03: bool = True,
    subdir_name: str = "release-bundle",
) -> BundleSpec:
    version = tag[1:]
    bundle_dir = tmp_path / subdir_name
    dist_dir = bundle_dir / "dist"
    dist_dir.mkdir(parents=True, exist_ok=True)

    wheel_name = f"ontouml_directkg-{version}-py3-none-any.whl"
    sdist_name = f"ontouml_directkg-{version}.tar.gz"
    wheel_bytes = f"synthetic-wheel-binary-{version}-{commit_sha[:8]}".encode("utf-8")
    sdist_bytes = f"synthetic-sdist-archive-{version}-{commit_sha[:8]}".encode("utf-8")
    wheel_sha = _sha256_bytes(wheel_bytes)
    sdist_sha = _sha256_bytes(sdist_bytes)

    (dist_dir / wheel_name).write_bytes(wheel_bytes)
    (dist_dir / sdist_name).write_bytes(sdist_bytes)

    checksums_lines = sorted(
        [
            f"{wheel_sha}  {wheel_name}\n",
            f"{sdist_sha}  {sdist_name}\n",
        ]
    )
    checksums_bytes = "".join(checksums_lines).encode("utf-8")
    checksums_sha = _sha256_bytes(checksums_bytes)
    (bundle_dir / "SHA256SUMS.txt").write_bytes(checksums_bytes)

    notes_bytes: bytes | None = None
    notes_sha: str | None = None
    notes_meta: dict[str, Any] | None = None
    if include_notes:
        notes_bytes = _valid_release_notes_text(tag).encode("utf-8")
        notes_sha = _sha256_bytes(notes_bytes)
        (bundle_dir / "release-notes.md").write_bytes(notes_bytes)
        notes_meta = {
            "source_path": f".github/release-notes/{tag}.md",
            "bundle_path": "release-notes.md",
            "size": len(notes_bytes),
            "sha256": notes_sha,
        }

    g03_meta: dict[str, Any] | None = None
    if include_g03:
        g03_meta = {
            "workflow": "test-compatibility.yml",
            "repository": "pedropaulofb/ontouml-directkg",
            "head_sha": commit_sha,
            "run_id": 9001,
            "run_number": 42,
            "event": "push",
            "html_url": "https://github.com/pedropaulofb/ontouml-directkg/actions/runs/9001",
            "verified_job_count": 9,
            "verified_at_utc": "2026-12-06T12:00:00Z",
        }

    manifest: dict[str, Any] = {
        "schema_version": 1,
        "package_name": "ontouml-directkg",
        "version": version,
        "tag": tag,
        "commit_sha": commit_sha,
        "tag_object_sha": "b" * 40,
        "tag_object_type": "tag",
        "repository_url": "https://github.com/pedropaulofb/ontouml-directkg",
        "project_pid": "https://w3id.org/directkg/",
        "release_pid": f"https://w3id.org/directkg/releases/{tag}",
        "built_at_utc": "2026-12-06T12:00:00Z",
        "routes_evidence": None,
        "compatibility_evidence": g03_meta,
        "release_notes": notes_meta,
        "artifacts": {
            "wheel": {
                "filename": wheel_name,
                "size": len(wheel_bytes),
                "sha256": wheel_sha,
            },
            "sdist": {
                "filename": sdist_name,
                "size": len(sdist_bytes),
                "sha256": sdist_sha,
            },
            "checksums": {
                "filename": "SHA256SUMS.txt",
                "size": len(checksums_bytes),
                "sha256": checksums_sha,
            },
        },
        "verification": {
            "twine_and_markdown": {"twine_strict": "passed"},
            "cross_distribution_isomorphic": True,
        },
    }
    (bundle_dir / "release-manifest.json").write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return BundleSpec(
        bundle_dir=bundle_dir,
        tag=tag,
        version=version,
        commit_sha=commit_sha,
        wheel_name=wheel_name,
        sdist_name=sdist_name,
        wheel_bytes=wheel_bytes,
        sdist_bytes=sdist_bytes,
        wheel_sha=wheel_sha,
        sdist_sha=sdist_sha,
        checksums_bytes=checksums_bytes,
        checksums_sha=checksums_sha,
        notes_bytes=notes_bytes,
        notes_sha=notes_sha,
        manifest=manifest,
    )


def _make_g03_jobs(
    *,
    drop_job: str | None = None,
    duplicate_job: str | None = None,
    fail_job: str | None = None,
    drop_step_in_job: tuple[str, str] | None = None,
    bad_step_in_job: tuple[str, str, str] | None = None,
) -> list[dict[str, Any]]:
    rp = _load_release_publish()
    jobs: list[dict[str, Any]] = []
    for idx, job_name in enumerate(sorted(rp.REQUIRED_G03_JOBS), start=101):
        if job_name == drop_job:
            continue
        steps = [
            {"name": "Set up job", "status": "completed", "conclusion": "success"},
        ]
        for step_name in sorted(rp.REQUIRED_G03_STEPS):
            if drop_step_in_job == (job_name, step_name):
                continue
            status = "completed"
            conclusion = "success"
            if bad_step_in_job and bad_step_in_job[:2] == (job_name, step_name):
                conclusion = bad_step_in_job[2]
            steps.append({"name": step_name, "status": status, "conclusion": conclusion})
        job_entry = {
            "id": idx,
            "name": job_name,
            "status": "completed",
            "conclusion": "failure" if job_name == fail_job else "success",
            "html_url": f"https://github.com/pedropaulofb/ontouml-directkg/actions/runs/9001/job/{idx}",
            "steps": steps,
        }
        jobs.append(job_entry)
        if job_name == duplicate_job:
            dup = dict(job_entry)
            dup["id"] = idx + 1000
            jobs.append(dup)
    return jobs


def _make_g03_run(
    *,
    run_id: int,
    commit_sha: str,
    event: str = "push",
    status: str = "completed",
    conclusion: str = "success",
    repo: str = "pedropaulofb/ontouml-directkg",
    path: str = ".github/workflows/test-compatibility.yml",
) -> dict[str, Any]:
    return {
        "id": run_id,
        "run_number": run_id % 1000,
        "head_sha": commit_sha,
        "event": event,
        "status": status,
        "conclusion": conclusion,
        "repository": {"full_name": repo},
        "path": path,
        "html_url": f"https://github.com/{repo}/actions/runs/{run_id}",
    }


class _MockReleaseHub:
    """Controlled loopback HTTP simulation of GitHub API, PyPI, and W3ID PID endpoints."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.requests: list[dict[str, Any]] = []

        # W3ID routes state
        self.w3id_commits_response: tuple[int, Any] = (200, [])
        self.w3id_contents_response: tuple[int, Any] = (200, {})

        # G03 runs and jobs (list of pages for runs; dict[run_id, list[pages]] for jobs)
        self.g03_run_pages: list[tuple[int, dict[str, Any], dict[str, str]]] = []
        self.run_job_pages: dict[int, list[tuple[int, dict[str, Any], dict[str, str]]]] = {}
        self.runs_by_id: dict[int, tuple[int, dict[str, Any]]] = {}

        # GitHub tag ref & tag objects
        self.tag_refs: dict[str, tuple[int, dict[str, Any]]] = {}
        self.tag_objects: dict[str, tuple[int, dict[str, Any]]] = {}

        # GitHub Releases state
        self.releases: list[dict[str, Any]] = []
        self.releases_page_size: int = 100
        self.assets_data: dict[int, bytes] = {}
        self._next_release_id = 500
        self._next_asset_id = 800
        self.fail_asset_upload_status: int | None = None
        self.corrupt_asset_after_upload: str | None = None
        self.keep_draft_on_patch: bool = False

        # PyPI state
        self.pypi_files: dict[str, tuple[bytes, dict[str, Any]]] = {}
        self.pypi_version: str | None = None
        self.pypi_package_name: str = "ontouml-directkg"
        self.pypi_yanked: bool = False
        self.pypi_json_queue: list[tuple[int, Any]] = []
        self.pypi_download_queue: dict[str, list[tuple[int, bytes]]] = {}
        self.pypi_custom_payload: Any | None = None

        # W3ID PID redirect state
        self.pid_responses: dict[str, tuple[int, dict[str, str], bytes]] = {}

        self.server: ThreadingHTTPServer | None = None
        self._thread: threading.Thread | None = None

    @property
    def base_url(self) -> str:
        assert self.server is not None
        host, port = self.server.server_address
        return f"http://{host}:{port}"

    @property
    def github_api_url(self) -> str:
        return f"{self.base_url}/gh"

    @property
    def pypi_base_url(self) -> str:
        return f"{self.base_url}/pypi-host"

    @property
    def pid_base_url(self) -> str:
        return f"{self.base_url}/pid"

    def set_tag_ref(self, tag: str, commit_sha: str, *, annotated: bool = True, tag_sha: str = "b" * 40) -> None:
        if annotated:
            self.tag_refs[tag] = (200, {"ref": f"refs/tags/{tag}", "object": {"type": "tag", "sha": tag_sha}})
            self.tag_objects[tag_sha] = (200, {"sha": tag_sha, "object": {"type": "commit", "sha": commit_sha}})
        else:
            self.tag_refs[tag] = (200, {"ref": f"refs/tags/{tag}", "object": {"type": "commit", "sha": commit_sha}})

    def publish_pypi_file(
        self,
        version: str,
        filename: str,
        content: bytes,
        *,
        reported_sha: str | None = None,
        reported_size: int | None = None,
        yanked: bool = False,
        download_url: str | None = None,
    ) -> None:
        self.pypi_version = version
        meta = {
            "filename": filename,
            "size": len(content) if reported_size is None else reported_size,
            "digests": {"sha256": _sha256_bytes(content) if reported_sha is None else reported_sha},
            "yanked": yanked,
            "url": f"{self.pypi_base_url}/packages/{filename}" if download_url is None else download_url,
        }
        self.pypi_files[filename] = (content, meta)

    def add_github_release(
        self,
        *,
        tag: str,
        commit_sha: str,
        body: str,
        draft: bool = False,
        prerelease: bool = False,
        assets: list[tuple[str, bytes]] | None = None,
        repo: str = "pedropaulofb/ontouml-directkg",
    ) -> dict[str, Any]:
        rel_id = self._next_release_id
        self._next_release_id += 1
        asset_entries: list[dict[str, Any]] = []
        for fname, data in assets or []:
            aid = self._next_asset_id
            self._next_asset_id += 1
            self.assets_data[aid] = data
            asset_entries.append(
                {
                    "id": aid,
                    "name": fname,
                    "size": len(data),
                    "browser_download_url": f"https://github.com/{repo}/releases/download/{tag}/{fname}",
                }
            )
        rel = {
            "id": rel_id,
            "tag_name": tag,
            "target_commitish": commit_sha,
            "name": f"OntoUML DirectKG {tag}",
            "body": body,
            "draft": draft,
            "prerelease": prerelease,
            "html_url": f"https://github.com/{repo}/releases/tag/{tag}",
            "upload_url": f"{self.base_url}/uploads/repos/{repo}/releases/{rel_id}/assets{{?name,label}}",
            "assets": asset_entries,
        }
        self.releases.append(rel)
        return rel

    def set_pid_redirect(self, tag: str, *, status: int = 302, location: str | None = None) -> None:
        headers: dict[str, str] = {}
        if location is not None:
            headers["Location"] = location
        self.pid_responses[tag] = (status, headers, b"")

    def start(self) -> None:
        hub = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
                return

            def _send(self, status: int, body: bytes, content_type: str, extra_headers: dict[str, str] | None = None) -> None:
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                for k, v in (extra_headers or {}).items():
                    self.send_header(k, v)
                self.end_headers()
                if body:
                    self.wfile.write(body)

            def _send_json(self, status: int, payload: Any, extra_headers: dict[str, str] | None = None) -> None:
                data = json.dumps(payload).encode("utf-8")
                self._send(status, data, "application/json", extra_headers)

            def _read_body(self) -> bytes:
                length = int(self.headers.get("Content-Length", "0"))
                return self.rfile.read(length) if length > 0 else b""

            def _record(self, method: str, parsed, body: bytes) -> None:
                with hub._lock:
                    hub.requests.append(
                        {
                            "method": method,
                            "path": parsed.path,
                            "query": parsed.query,
                            "headers": {k.lower(): v for k, v in self.headers.items()},
                            "body_len": len(body),
                        }
                    )

            def do_GET(self) -> None:  # noqa: N802
                parsed = urlsplit(self.path)
                self._record("GET", parsed, b"")
                qs = parse_qs(parsed.query)
                path = parsed.path

                # W3ID routes endpoints
                if path == "/gh/repos/perma-id/w3id.org/commits":
                    status, payload = hub.w3id_commits_response
                    self._send_json(status, payload)
                    return
                if path == "/gh/repos/perma-id/w3id.org/contents/ids/directkg/.htaccess":
                    status, payload = hub.w3id_contents_response
                    self._send_json(status, payload)
                    return

                # G03 workflow runs
                m = re.fullmatch(r"/gh/repos/([^/]+/[^/]+)/actions/workflows/([^/]+)/runs", path)
                if m:
                    page = int(qs.get("page", ["1"])[0])
                    if 1 <= page <= len(hub.g03_run_pages):
                        status, payload, hdrs = hub.g03_run_pages[page - 1]
                        self._send_json(status, payload, hdrs)
                    else:
                        self._send_json(200, {"workflow_runs": []})
                    return

                # Run jobs
                m = re.fullmatch(r"/gh/repos/([^/]+/[^/]+)/actions/runs/(\d+)/jobs", path)
                if m:
                    run_id = int(m.group(2))
                    page = int(qs.get("page", ["1"])[0])
                    pages = hub.run_job_pages.get(run_id, [])
                    if 1 <= page <= len(pages):
                        status, payload, hdrs = pages[page - 1]
                        self._send_json(status, payload, hdrs)
                    else:
                        self._send_json(200, {"jobs": []})
                    return

                # Single workflow run
                m = re.fullmatch(r"/gh/repos/([^/]+/[^/]+)/actions/runs/(\d+)", path)
                if m:
                    run_id = int(m.group(2))
                    if run_id in hub.runs_by_id:
                        status, payload = hub.runs_by_id[run_id]
                        self._send_json(status, payload)
                    else:
                        self._send_json(404, {"message": "Not Found"})
                    return

                # Git tag ref
                m = re.fullmatch(r"/gh/repos/([^/]+/[^/]+)/git/ref/tags/(.+)", path)
                if m:
                    tag = m.group(2)
                    if tag in hub.tag_refs:
                        status, payload = hub.tag_refs[tag]
                        self._send_json(status, payload)
                    else:
                        self._send_json(404, {"message": "Not Found"})
                    return

                # Annotated tag object
                m = re.fullmatch(r"/gh/repos/([^/]+/[^/]+)/git/tags/([0-9a-f]+)", path)
                if m:
                    sha = m.group(2)
                    if sha in hub.tag_objects:
                        status, payload = hub.tag_objects[sha]
                        self._send_json(status, payload)
                    else:
                        self._send_json(404, {"message": "Not Found"})
                    return

                # List GitHub Releases (paginated)
                m = re.fullmatch(r"/gh/repos/([^/]+/[^/]+)/releases", path)
                if m:
                    page = int(qs.get("page", ["1"])[0])
                    size = hub.releases_page_size
                    start = (page - 1) * size
                    chunk = hub.releases[start : start + size]
                    hdrs: dict[str, str] = {}
                    if start + size < len(hub.releases):
                        next_url = f"{hub.base_url}{path}?per_page={size}&page={page + 1}"
                        hdrs["Link"] = f'<{next_url}>; rel="next"'
                    self._send_json(200, chunk, hdrs)
                    return

                # Get single GitHub Release
                m = re.fullmatch(r"/gh/repos/([^/]+/[^/]+)/releases/(\d+)", path)
                if m:
                    rel_id = int(m.group(2))
                    for rel in hub.releases:
                        if rel["id"] == rel_id:
                            self._send_json(200, rel)
                            return
                    self._send_json(404, {"message": "Not Found"})
                    return

                # Download GitHub Release asset
                m = re.fullmatch(r"/gh/repos/([^/]+/[^/]+)/releases/assets/(\d+)", path)
                if m:
                    asset_id = int(m.group(2))
                    if asset_id in hub.assets_data:
                        self._send(200, hub.assets_data[asset_id], "application/octet-stream")
                    else:
                        self._send_json(404, {"message": "Not Found"})
                    return

                # PyPI JSON endpoint
                m = re.fullmatch(r"/pypi-host/pypi/([^/]+)/([^/]+)/json", path)
                if m:
                    with hub._lock:
                        if hub.pypi_json_queue:
                            status, payload = hub.pypi_json_queue.pop(0)
                            self._send_json(status, payload)
                            return
                    if hub.pypi_custom_payload is not None:
                        self._send_json(200, hub.pypi_custom_payload)
                        return
                    if not hub.pypi_files or hub.pypi_version != m.group(2):
                        self._send_json(404, {"message": "Not Found"})
                        return
                    payload = {
                        "info": {
                            "name": hub.pypi_package_name,
                            "version": hub.pypi_version,
                            "yanked": hub.pypi_yanked,
                        },
                        "urls": [meta for _, meta in hub.pypi_files.values()],
                    }
                    self._send_json(200, payload)
                    return

                # PyPI package download
                m = re.fullmatch(r"/pypi-host/packages/(.+)", path)
                if m:
                    fname = m.group(1)
                    with hub._lock:
                        q = hub.pypi_download_queue.get(fname)
                        if q:
                            status, body = q.pop(0)
                            self._send(status, body, "application/octet-stream")
                            return
                    if fname in hub.pypi_files:
                        content, _ = hub.pypi_files[fname]
                        self._send(200, content, "application/octet-stream")
                    else:
                        self._send(404, b"Not Found", "text/plain")
                    return

                # W3ID PID endpoint
                m = re.fullmatch(r"/pid/releases/(.+)", path)
                if m:
                    tag = m.group(1)
                    if tag in hub.pid_responses:
                        status, hdrs, body = hub.pid_responses[tag]
                        self._send(status, body, "text/plain", hdrs)
                    else:
                        self._send(404, b"Not Found", "text/plain")
                    return

                self._send_json(404, {"message": f"Unhandled GET {path}"})

            def do_POST(self) -> None:  # noqa: N802
                parsed = urlsplit(self.path)
                body = self._read_body()
                self._record("POST", parsed, body)
                qs = parse_qs(parsed.query)
                path = parsed.path

                # Create GitHub Release
                m = re.fullmatch(r"/gh/repos/([^/]+/[^/]+)/releases", path)
                if m:
                    repo = m.group(1)
                    req = json.loads(body.decode("utf-8"))
                    rel = hub.add_github_release(
                        tag=req["tag_name"],
                        commit_sha=req["target_commitish"],
                        body=req.get("body", ""),
                        draft=bool(req.get("draft", False)),
                        prerelease=bool(req.get("prerelease", False)),
                        repo=repo,
                    )
                    rel["name"] = req.get("name", rel["name"])
                    self._send_json(201, rel)
                    return

                # Upload GitHub Release asset
                m = re.fullmatch(r"/uploads/repos/([^/]+/[^/]+)/releases/(\d+)/assets", path)
                if m:
                    if hub.fail_asset_upload_status is not None:
                        self._send_json(hub.fail_asset_upload_status, {"message": "Simulated upload error"})
                        return
                    repo = m.group(1)
                    rel_id = int(m.group(2))
                    fname = qs.get("name", [""])[0]
                    for rel in hub.releases:
                        if rel["id"] == rel_id:
                            aid = hub._next_asset_id
                            hub._next_asset_id += 1
                            stored = body
                            if hub.corrupt_asset_after_upload == fname:
                                stored = b"CORRUPTED-" + body
                            hub.assets_data[aid] = stored
                            entry = {
                                "id": aid,
                                "name": fname,
                                "size": len(stored),
                                "browser_download_url": (
                                    f"https://github.com/{repo}/releases/download/{rel['tag_name']}/{fname}"
                                ),
                            }
                            rel["assets"].append(entry)
                            self._send_json(201, entry)
                            return
                    self._send_json(404, {"message": "Release not found"})
                    return

                self._send_json(404, {"message": f"Unhandled POST {path}"})

            def do_PATCH(self) -> None:  # noqa: N802
                parsed = urlsplit(self.path)
                body = self._read_body()
                self._record("PATCH", parsed, body)
                path = parsed.path

                m = re.fullmatch(r"/gh/repos/([^/]+/[^/]+)/releases/(\d+)", path)
                if m:
                    rel_id = int(m.group(2))
                    req = json.loads(body.decode("utf-8"))
                    for rel in hub.releases:
                        if rel["id"] == rel_id:
                            for key in ("target_commitish", "draft", "prerelease", "name", "body"):
                                if key in req:
                                    rel[key] = req[key]
                            if hub.keep_draft_on_patch:
                                rel["draft"] = True
                            self._send_json(200, rel)
                            return
                    self._send_json(404, {"message": "Not Found"})
                    return

                self._send_json(404, {"message": f"Unhandled PATCH {path}"})

            def do_DELETE(self) -> None:  # noqa: N802
                parsed = urlsplit(self.path)
                body = self._read_body()
                self._record("DELETE", parsed, body)
                self._send_json(403, {"message": "DELETE is forbidden in release publication"})

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self._thread = threading.Thread(
            target=self.server.serve_forever,
            kwargs={"poll_interval": 0.01},
            daemon=True,
        )
        self._thread.start()

    def stop(self) -> None:
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
        if self._thread is not None:
            self._thread.join(timeout=5)
            self._thread = None


@contextmanager
def _mock_release_hub():
    hub = _MockReleaseHub()
    hub.start()
    try:
        yield hub
    finally:
        hub.stop()


# ===========================================================================
# 1. check-source (G02 Source identity)
# ===========================================================================
@pytest.mark.parametrize(
    ("tag", "version", "annotated", "advance_main", "require_ancestor"),
    [
        pytest.param("v1.0.0", "1.0.0", True, False, True, id="annotated_tag_at_main"),
        pytest.param("v1.2.3", "1.2.3", True, True, True, id="annotated_tag_strict_ancestor_of_main"),
        pytest.param("v0.9.0", "0.9.0", False, False, False, id="lightweight_tag_without_ancestor_check"),
    ],
)
def test_release_publish_check_source_valid_annotated_and_lightweight_tags(
    tmp_path: Path,
    tag: str,
    version: str,
    annotated: bool,
    advance_main: bool,
    require_ancestor: bool,
) -> None:
    """Rules: WP04 (version/tag identity), WP06 G02, REL-02 (#16)."""
    repo, commit_sha, tag_sha = _make_disposable_git_repo(
        tmp_path, tag=tag, pyproject_version=version, annotated=annotated
    )
    if advance_main:
        (repo / "README.md").write_text("Later commit on main\n", encoding="utf-8")
        _git(repo, "add", "README.md")
        _git(repo, "commit", "-m", "Post-tag commit on main")
        new_main = _git(repo, "rev-parse", "HEAD")
        _git(repo, "update-ref", "refs/remotes/origin/main", new_main)
        _git(repo, "checkout", "--detach", f"refs/tags/{tag}")

    before = _tree_digests(repo)
    out_json = tmp_path / "out" / "source.json"
    gh_out = tmp_path / "github_output.txt"
    gh_out.write_text("existing_key=preserved\n", encoding="utf-8")

    cmd = [
        "check-source",
        "--root",
        str(repo),
        "--tag",
        tag,
        "--output",
        str(out_json),
        "--github-output",
        str(gh_out),
    ]
    if require_ancestor:
        cmd.append("--require-main-ancestor")

    proc = _run_cli(*cmd)
    assert proc.returncode == 0, proc.stderr
    assert f"tag={tag}" in proc.stdout

    payload = json.loads(out_json.read_text(encoding="utf-8"))
    assert payload == {
        "tag": tag,
        "version": version,
        "commit_sha": commit_sha,
        "tag_object_sha": tag_sha,
        "tag_object_type": "tag" if annotated else "commit",
        "main_ancestor_verified": require_ancestor,
    }
    gh_lines = gh_out.read_text(encoding="utf-8").splitlines()
    assert "existing_key=preserved" in gh_lines
    assert f"tag={tag}" in gh_lines
    assert f"version={version}" in gh_lines
    assert f"commit_sha={commit_sha}" in gh_lines
    assert f"tag_object_type={'tag' if annotated else 'commit'}" in gh_lines
    assert _tree_digests(repo) == before


@pytest.mark.parametrize(
    ("case", "match"),
    [
        pytest.param("tag_missing_v_prefix", r"does not match approved numeric release pattern", id="tag_missing_v_prefix"),
        pytest.param("tag_prerelease", r"does not match approved numeric release pattern", id="tag_prerelease"),
        pytest.param("tag_leading_zero", r"does not match approved numeric release pattern", id="tag_leading_zero"),
        pytest.param("tag_two_segments", r"does not match approved numeric release pattern", id="tag_two_segments"),
        pytest.param("tag_dev_version", r"does not match approved numeric release pattern", id="tag_dev_version"),
        pytest.param("root_is_subdirectory", r"Checkout root mismatch", id="root_is_subdirectory"),
        pytest.param("missing_git_tag", r"git rev-parse --verify refs/tags/v1\.0\.0\^\{commit\} failed", id="missing_git_tag"),
        pytest.param("head_differs_from_tag_commit", r"does not match refs/tags/v1\.0\.0", id="head_differs_from_tag_commit"),
        pytest.param("dirty_tracked_file", r"Tagged checkout must be clean", id="dirty_tracked_file"),
        pytest.param("dirty_untracked_file", r"Tagged checkout must be clean", id="dirty_untracked_file"),
        pytest.param("not_ancestor_of_main", r"is not an ancestor of refs/remotes/origin/main", id="not_ancestor_of_main"),
        pytest.param("pyproject_version_mismatch", r"pyproject\.toml project\.version .* disagrees with tag", id="pyproject_version_mismatch"),
        pytest.param("missing_pyproject_toml", r"pyproject\.toml", id="missing_pyproject_toml"),
    ],
)
def test_release_publish_check_source_rejects_invalid_or_mismatched_source(
    tmp_path: Path, case: str, match: str
) -> None:
    """Rules: WP04 (version/tag identity), WP06 G02 & recovery step 5, REL-02 (#16)."""
    rp = _load_release_publish()
    tag = "v1.0.0"
    version = "1.0.0"
    create_tag = True
    require_ancestor = False

    if case == "tag_missing_v_prefix":
        tag = "1.0.0"
        create_tag = False
    elif case == "tag_prerelease":
        tag = "v1.0.0rc1"
        create_tag = False
    elif case == "tag_leading_zero":
        tag = "v01.0.0"
        create_tag = False
    elif case == "tag_two_segments":
        tag = "v1.0"
        create_tag = False
    elif case == "tag_dev_version":
        tag = "v0.0.0.dev1"
        create_tag = False
    elif case == "missing_git_tag":
        create_tag = False
    elif case == "pyproject_version_mismatch":
        version = "0.0.0.dev1"

    repo, _, _ = _make_disposable_git_repo(
        tmp_path, tag="v1.0.0" if not create_tag else tag, pyproject_version=version, create_tag=create_tag
    )
    root_arg = repo

    if case == "root_is_subdirectory":
        root_arg = repo / ".github"
    elif case == "head_differs_from_tag_commit":
        (repo / "extra.txt").write_text("untagged commit\n", encoding="utf-8")
        _git(repo, "add", "extra.txt")
        _git(repo, "commit", "-m", "Commit after tag")
    elif case == "dirty_tracked_file":
        (repo / "pyproject.toml").write_text(
            '[project]\nname = "ontouml-directkg"\nversion = "1.0.0"\n# dirty\n',
            encoding="utf-8",
        )
    elif case == "dirty_untracked_file":
        (repo / "stray.tmp").write_text("untracked\n", encoding="utf-8")
    elif case == "not_ancestor_of_main":
        _git(repo, "checkout", "-b", "side-branch")
        (repo / "side.txt").write_text("side commit\n", encoding="utf-8")
        _git(repo, "add", "side.txt")
        _git(repo, "commit", "-m", "Unmerged side commit")
        _git(repo, "tag", "-f", "-a", "v1.0.0", "-m", "Side tag")
        require_ancestor = True
    elif case == "missing_pyproject_toml":
        (repo / "pyproject.toml").unlink()
        _git(repo, "add", "-A")
        _git(repo, "commit", "-m", "Remove pyproject")
        _git(repo, "tag", "-f", "-a", "v1.0.0", "-m", "Retag without pyproject")

    before = _tree_digests(repo)
    out_json = tmp_path / "should-not-exist.json"
    argv = ["check-source", "--root", str(root_arg), "--tag", tag, "--output", str(out_json)]
    if require_ancestor:
        argv.append("--require-main-ancestor")

    expected_exc: tuple[type[BaseException], ...] = (FileNotFoundError,) if case == "missing_pyproject_toml" else (rp.ReleaseError,)
    _assert_subcommand_fails(argv, expected_exc=expected_exc, match=match)
    assert not out_json.exists()
    assert _tree_digests(repo) == before


# ===========================================================================
# 2. check-notes (G07 PID compatibility, G08 Documentation / release notes)
# ===========================================================================
@pytest.mark.parametrize(
    "mode",
    [
        pytest.param("default_repo_notes_path", id="default_repo_notes_path"),
        pytest.param("custom_relative_notes_path", id="custom_relative_notes_path"),
        pytest.param("custom_absolute_notes_path", id="custom_absolute_notes_path"),
    ],
)
def test_release_publish_check_notes_valid_default_and_custom_paths(tmp_path: Path, mode: str) -> None:
    """Rules: WP04 (PID policy), WP06 G07/G08, REL-02 (#16)."""
    repo, _, _ = _make_disposable_git_repo(tmp_path, tag="v1.0.0", pyproject_version="1.0.0")
    notes_content = _valid_release_notes_text("v1.0.0")
    argv = ["check-notes", "--root", str(repo), "--tag", "v1.0.0"]
    expected_rel = ".github/release-notes/v1.0.0.md"

    if mode == "custom_relative_notes_path":
        custom = repo / "notes" / "reviewed-v1.0.0.md"
        custom.parent.mkdir(parents=True, exist_ok=True)
        custom.write_text(notes_content, encoding="utf-8")
        argv.extend(["--notes-path", "notes/reviewed-v1.0.0.md"])
        expected_rel = "notes/reviewed-v1.0.0.md"
    elif mode == "custom_absolute_notes_path":
        ext = tmp_path / "external-notes.md"
        ext.write_text(notes_content, encoding="utf-8")
        argv.extend(["--notes-path", str(ext)])
        expected_rel = ext.as_posix()

    before = _tree_digests(repo)
    snap = tmp_path / "snapshot" / "release-notes.md"
    meta_out = tmp_path / "meta" / "notes.json"
    argv.extend(["--snapshot-output", str(snap), "--output", str(meta_out)])

    proc = _run_cli(*argv)
    assert proc.returncode == 0, proc.stderr
    assert snap.read_bytes() == notes_content.encode("utf-8")
    meta = json.loads(meta_out.read_text(encoding="utf-8"))
    assert meta == {
        "path": expected_rel,
        "size": len(notes_content.encode("utf-8")),
        "sha256": _sha256_bytes(notes_content.encode("utf-8")),
    }
    assert _tree_digests(repo) == before


@pytest.mark.parametrize(
    ("case", "match"),
    [
        pytest.param("invalid_tag_prerelease", r"does not match approved numeric release pattern", id="invalid_tag_prerelease"),
        pytest.param("missing_notes_file", r"Reviewed release notes file missing or not a regular file", id="missing_notes_file"),
        pytest.param("symlink_notes_file", r"Reviewed release notes file missing or not a regular file", id="symlink_notes_file"),
        pytest.param("directory_instead_of_file", r"Reviewed release notes file missing or not a regular file", id="directory_instead_of_file"),
        pytest.param("relative_path_escapes_root", r"Release notes path escapes repository root", id="relative_path_escapes_root"),
        pytest.param("empty_whitespace_only", r"Release notes file is empty", id="empty_whitespace_only"),
        pytest.param("missing_exact_version", r"Release notes must mention exact version '1\.0\.0'", id="missing_exact_version"),
        pytest.param("missing_exact_tag", r"Release notes must mention exact tag 'v1\.0\.0'", id="missing_exact_tag"),
        pytest.param("mismatched_release_pid_version", r"unsupported or mismatched release PID", id="mismatched_release_pid_version"),
        pytest.param("unsupported_prerelease_pid", r"unsupported or mismatched release PID", id="unsupported_prerelease_pid"),
        pytest.param("placeholder_todo", r"unresolved placeholder 'TODO'", id="placeholder_todo"),
        pytest.param("placeholder_tbd", r"unresolved placeholder 'TBD'", id="placeholder_tbd"),
        pytest.param("placeholder_fixme", r"unresolved placeholder 'FIXME'", id="placeholder_fixme"),
        pytest.param("placeholder_angle_commit_sha", r"unresolved placeholder '<COMMIT_SHA>'", id="placeholder_angle_commit_sha"),
        pytest.param("placeholder_angle_version", r"unresolved placeholder '<VERSION>'", id="placeholder_angle_version"),
        pytest.param("placeholder_angle_tag", r"unresolved placeholder '<TAG>'", id="placeholder_angle_tag"),
        pytest.param("placeholder_angle_date", r"unresolved placeholder '<DATE>'", id="placeholder_angle_date"),
        pytest.param("placeholder_angle_sha256", r"unresolved placeholder '<SHA256>'", id="placeholder_angle_sha256"),
        pytest.param("placeholder_angle_run_url", r"unresolved placeholder '<RUN_URL>'", id="placeholder_angle_run_url"),
        pytest.param("invalid_utf8_bytes", r"codec can't decode", id="invalid_utf8_bytes"),
    ],
)
def test_release_publish_check_notes_rejects_invalid_notes_and_pids(
    tmp_path: Path, case: str, match: str
) -> None:
    """Rules: WP04 (PID policy), WP06 G07/G08, REL-02 (#16)."""
    rp = _load_release_publish()
    repo = tmp_path / "repo"
    notes_dir = repo / ".github" / "release-notes"
    notes_dir.mkdir(parents=True, exist_ok=True)
    notes_file = notes_dir / "v1.0.0.md"
    notes_file.write_text(_valid_release_notes_text("v1.0.0"), encoding="utf-8")

    tag = "v1.0.0"
    notes_arg: str | None = None
    expected_exc: tuple[type[BaseException], ...] = (rp.ReleaseError,)

    if case == "invalid_tag_prerelease":
        tag = "v1.0.0rc1"
    elif case == "missing_notes_file":
        notes_file.unlink()
    elif case == "symlink_notes_file":
        real_target = tmp_path / "real.md"
        real_target.write_text(_valid_release_notes_text("v1.0.0"), encoding="utf-8")
        notes_file.unlink()
        _create_symlink_or_skip(notes_file, real_target)
    elif case == "directory_instead_of_file":
        notes_file.unlink()
        notes_file.mkdir()
    elif case == "relative_path_escapes_root":
        outside = tmp_path / "outside.md"
        outside.write_text(_valid_release_notes_text("v1.0.0"), encoding="utf-8")
        notes_arg = "../outside.md"
    elif case == "empty_whitespace_only":
        notes_file.write_text("   \n\t\n", encoding="utf-8")
    elif case == "missing_exact_version":
        notes_file.write_text("# OntoUML DirectKG release without version number\n", encoding="utf-8")
    elif case == "missing_exact_tag":
        notes_file.write_text("# OntoUML DirectKG 1.0.0\nVersion 1.0.0 without v-prefixed tag.\n", encoding="utf-8")
    elif case == "mismatched_release_pid_version":
        notes_file.write_text(
            _valid_release_notes_text("v1.0.0") + "\nWrong PID: `https://w3id.org/directkg/releases/v0.9.0`\n",
            encoding="utf-8",
        )
    elif case == "unsupported_prerelease_pid":
        notes_file.write_text(
            _valid_release_notes_text("v1.0.0") + "\nBad PID: `https://w3id.org/directkg/releases/v1.0.0rc1`\n",
            encoding="utf-8",
        )
    elif case.startswith("placeholder_"):
        token = {
            "placeholder_todo": "TODO",
            "placeholder_tbd": "TBD",
            "placeholder_fixme": "FIXME",
            "placeholder_angle_commit_sha": "<COMMIT_SHA>",
            "placeholder_angle_version": "<VERSION>",
            "placeholder_angle_tag": "<TAG>",
            "placeholder_angle_date": "<DATE>",
            "placeholder_angle_sha256": "<SHA256>",
            "placeholder_angle_run_url": "<RUN_URL>",
        }[case]
        notes_file.write_text(_valid_release_notes_text("v1.0.0") + f"\nPending: {token}\n", encoding="utf-8")
    elif case == "invalid_utf8_bytes":
        notes_file.write_bytes(b"\xff\xfe\xfd")
        expected_exc = (UnicodeDecodeError,)

    snap = tmp_path / "snap.md"
    meta_out = tmp_path / "meta.json"
    argv = [
        "check-notes",
        "--root",
        str(repo),
        "--tag",
        tag,
        "--snapshot-output",
        str(snap),
        "--output",
        str(meta_out),
    ]
    if notes_arg is not None:
        argv.extend(["--notes-path", notes_arg])

    _assert_subcommand_fails(argv, expected_exc=expected_exc, match=match)
    assert not snap.exists()
    assert not meta_out.exists()


# ===========================================================================
# 3. fetch-routes (G07 Registered PID compatibility)
# ===========================================================================
def test_release_publish_fetch_routes_retrieves_exact_htaccess_and_metadata(tmp_path: Path) -> None:
    """Rules: WP04 (registered W3ID routes), WP06 G07, REL-02 (#16)."""
    htaccess_bytes = (
        b"RewriteEngine on\n"
        b"RewriteRule ^releases/(v(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*))/?$ "
        b"https://github.com/pedropaulofb/ontouml-directkg/releases/tag/$1 [R=302,L]\n"
    )
    w3id_sha = "1" * 40
    blob_sha = "2" * 40

    with _mock_release_hub() as hub:
        hub.w3id_commits_response = (200, [{"sha": w3id_sha}])
        hub.w3id_contents_response = (
            200,
            {
                "sha": blob_sha,
                "encoding": "base64",
                "content": base64.b64encode(htaccess_bytes).decode("ascii"),
            },
        )

        out_file = tmp_path / "routes" / "w3id.htaccess"
        meta_file = tmp_path / "routes" / "meta.json"
        proc = _run_cli(
            "fetch-routes",
            "--output-file",
            str(out_file),
            "--meta-output",
            str(meta_file),
            "--github-api-url",
            hub.github_api_url,
            "--github-token",
            "test-secret-token",
        )
        assert proc.returncode == 0, proc.stderr
        assert out_file.read_bytes() == htaccess_bytes

        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        assert meta["repository"] == "perma-id/w3id.org"
        assert meta["path"] == "ids/directkg/.htaccess"
        assert meta["commit_sha"] == w3id_sha
        assert meta["blob_sha"] == blob_sha
        assert meta["source_url"] == f"https://github.com/perma-id/w3id.org/blob/{w3id_sha}/ids/directkg/.htaccess"
        assert meta["sha256"] == _sha256_bytes(htaccess_bytes)
        assert meta["size"] == len(htaccess_bytes)
        assert meta["retrieved_at_utc"].endswith("Z")

        assert len(hub.requests) == 2
        assert hub.requests[0]["headers"]["authorization"] == "Bearer test-secret-token"
        assert hub.requests[0]["headers"]["x-github-api-version"] == "2022-11-28"
        assert f"ref={w3id_sha}" in hub.requests[1]["query"]

        # Without a token, Authorization header is omitted cleanly.
        hub.requests.clear()
        out_file_no_tok = tmp_path / "routes" / "w3id-notok.htaccess"
        meta_file_no_tok = tmp_path / "routes" / "meta-notok.json"
        proc2 = _run_cli(
            "fetch-routes",
            "--output-file",
            str(out_file_no_tok),
            "--meta-output",
            str(meta_file_no_tok),
            "--github-api-url",
            hub.github_api_url,
        )
        assert proc2.returncode == 0, proc2.stderr
        assert "authorization" not in hub.requests[0]["headers"]


@pytest.mark.parametrize(
    ("case", "match"),
    [
        pytest.param("commits_http_500", r"Failed to query perma-id/w3id\.org commits \(HTTP 500\)", id="commits_http_500"),
        pytest.param("commits_empty_list", r"Unexpected commit response for perma-id/w3id\.org/ids/directkg/\.htaccess", id="commits_empty_list"),
        pytest.param("commits_missing_sha", r"Unexpected commit response for perma-id/w3id\.org/ids/directkg/\.htaccess", id="commits_missing_sha"),
        pytest.param("contents_http_404", r"Failed to retrieve perma-id/w3id\.org/ids/directkg/\.htaccess .* \(HTTP 404\)", id="contents_http_404"),
        pytest.param("contents_non_base64_encoding", r"Unexpected W3ID contents API payload", id="contents_non_base64_encoding"),
        pytest.param("contents_missing_content_field", r"Unexpected W3ID contents API payload", id="contents_missing_content_field"),
    ],
)
def test_release_publish_fetch_routes_rejects_api_and_payload_failures(
    tmp_path: Path, case: str, match: str
) -> None:
    """Rules: WP04 (registered W3ID routes), WP06 G07, REL-02 (#16)."""
    rp = _load_release_publish()
    w3id_sha = "1" * 40
    with _mock_release_hub() as hub:
        hub.w3id_commits_response = (200, [{"sha": w3id_sha}])
        hub.w3id_contents_response = (200, {"sha": "2" * 40, "encoding": "base64", "content": "QQ=="})

        if case == "commits_http_500":
            hub.w3id_commits_response = (500, {"message": "Internal error"})
        elif case == "commits_empty_list":
            hub.w3id_commits_response = (200, [])
        elif case == "commits_missing_sha":
            hub.w3id_commits_response = (200, [{"commit": {}}])
        elif case == "contents_http_404":
            hub.w3id_contents_response = (404, {"message": "Not Found"})
        elif case == "contents_non_base64_encoding":
            hub.w3id_contents_response = (200, {"encoding": "utf-8", "content": "plain"})
        elif case == "contents_missing_content_field":
            hub.w3id_contents_response = (200, {"encoding": "base64"})

        out_file = tmp_path / "w3id.htaccess"
        meta_file = tmp_path / "meta.json"
        _assert_subcommand_fails(
            [
                "fetch-routes",
                "--output-file",
                str(out_file),
                "--meta-output",
                str(meta_file),
                "--github-api-url",
                hub.github_api_url,
            ],
            expected_exc=rp.ReleaseError,
            match=match,
        )
        assert not out_file.exists()
        assert not meta_file.exists()


# ===========================================================================
# 4. check-g03 (G03 Compatibility — exact-source 9-job matrix)
# ===========================================================================
@pytest.mark.parametrize(
    "case",
    [
        pytest.param("push_run_all_9_jobs_6_steps", id="push_run_all_9_jobs_6_steps"),
        pytest.param("workflow_dispatch_exact_source_run", id="workflow_dispatch_exact_source_run"),
        pytest.param("selects_newest_valid_run_when_multiple_pass", id="selects_newest_valid_run_when_multiple_pass"),
        pytest.param("falls_back_to_earlier_passing_run_on_same_commit", id="falls_back_to_earlier_passing_run_on_same_commit"),
        pytest.param("paginated_runs_and_paginated_jobs", id="paginated_runs_and_paginated_jobs"),
    ],
)
def test_release_publish_check_g03_accepts_valid_exact_source_runs_and_pagination(
    tmp_path: Path, case: str
) -> None:
    """Rules: WP06 G03, REL-02 (#16)."""
    commit_sha = "c" * 40
    repo = "pedropaulofb/ontouml-directkg"
    out_json = tmp_path / "g03.json"

    with _mock_release_hub() as hub:
        if case == "push_run_all_9_jobs_6_steps":
            hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=501, commit_sha=commit_sha)]}, {})]
            hub.run_job_pages[501] = [(200, {"jobs": _make_g03_jobs()}, {})]
            expected_run_id = 501
            expected_event = "push"
        elif case == "workflow_dispatch_exact_source_run":
            hub.g03_run_pages = [
                (200, {"workflow_runs": [_make_g03_run(run_id=502, commit_sha=commit_sha, event="workflow_dispatch")]}, {})
            ]
            hub.run_job_pages[502] = [(200, {"jobs": _make_g03_jobs()}, {})]
            expected_run_id = 502
            expected_event = "workflow_dispatch"
        elif case == "selects_newest_valid_run_when_multiple_pass":
            hub.g03_run_pages = [
                (
                    200,
                    {
                        "workflow_runs": [
                            _make_g03_run(run_id=400, commit_sha=commit_sha),
                            _make_g03_run(run_id=600, commit_sha=commit_sha, event="workflow_dispatch"),
                        ]
                    },
                    {},
                )
            ]
            hub.run_job_pages[400] = [(200, {"jobs": _make_g03_jobs()}, {})]
            hub.run_job_pages[600] = [(200, {"jobs": _make_g03_jobs()}, {})]
            expected_run_id = 600
            expected_event = "workflow_dispatch"
        elif case == "falls_back_to_earlier_passing_run_on_same_commit":
            hub.g03_run_pages = [
                (
                    200,
                    {
                        "workflow_runs": [
                            _make_g03_run(run_id=700, commit_sha=commit_sha),
                            _make_g03_run(run_id=650, commit_sha=commit_sha),
                        ]
                    },
                    {},
                )
            ]
            # Newer run 700 is missing one matrix job; older run 650 on the exact same commit passes all 9.
            hub.run_job_pages[700] = [(200, {"jobs": _make_g03_jobs(drop_job="Python 3.14 on macos-15")}, {})]
            hub.run_job_pages[650] = [(200, {"jobs": _make_g03_jobs()}, {})]
            expected_run_id = 650
            expected_event = "push"
        else:  # paginated_runs_and_paginated_jobs
            next_runs = f"{hub.github_api_url}/repos/{repo}/actions/workflows/test-compatibility.yml/runs?head_sha={commit_sha}&page=2"
            hub.g03_run_pages = [
                (200, {"workflow_runs": [_make_g03_run(run_id=800, commit_sha=commit_sha, event="pull_request")]}, {"Link": f'<{next_runs}>; rel="next"'}),
                (200, {"workflow_runs": [_make_g03_run(run_id=801, commit_sha=commit_sha, event="push")]}, {}),
            ]
            all_jobs = _make_g03_jobs()
            next_jobs = f"{hub.github_api_url}/repos/{repo}/actions/runs/801/jobs?page=2"
            hub.run_job_pages[801] = [
                (200, {"jobs": all_jobs[:4]}, {"Link": f'<{next_jobs}>; rel="next"'}),
                (200, {"jobs": all_jobs[4:]}, {}),
            ]
            expected_run_id = 801
            expected_event = "push"

        proc = _run_cli(
            "check-g03",
            "--repo",
            repo,
            "--commit-sha",
            commit_sha,
            "--github-api-url",
            hub.github_api_url,
            "--output",
            str(out_json),
        )
        assert proc.returncode == 0, proc.stderr
        evidence = json.loads(out_json.read_text(encoding="utf-8"))
        assert evidence["workflow"] == "test-compatibility.yml"
        assert evidence["repository"] == repo
        assert evidence["head_sha"] == commit_sha
        assert evidence["run_id"] == expected_run_id
        assert evidence["event"] == expected_event
        assert evidence["verified_job_count"] == 9
        assert len(evidence["jobs"]) == 9
        assert all(j["conclusion"] == "success" for j in evidence["jobs"])


@pytest.mark.parametrize(
    ("case", "match"),
    [
        pytest.param("invalid_short_commit_sha", r"Expected full 40-char commit SHA", id="invalid_short_commit_sha"),
        pytest.param("no_workflow_runs", r"No completed successful exact-source .* workflow run found", id="no_workflow_runs"),
        pytest.param("pull_request_event_only", r"No completed successful exact-source .* workflow run found", id="pull_request_event_only"),
        pytest.param("wrong_commit_head_sha", r"No completed successful exact-source .* workflow run found", id="wrong_commit_head_sha"),
        pytest.param("wrong_repository_full_name", r"No completed successful exact-source .* workflow run found", id="wrong_repository_full_name"),
        pytest.param("wrong_workflow_path", r"No completed successful exact-source .* workflow run found", id="wrong_workflow_path"),
        pytest.param("run_in_progress", r"No completed successful exact-source .* workflow run found", id="run_in_progress"),
        pytest.param("run_conclusion_failure", r"No completed successful exact-source .* workflow run found", id="run_conclusion_failure"),
        pytest.param("missing_one_matrix_job", r"missing required jobs \['Python 3\.14 on macos-15'\]", id="missing_one_matrix_job"),
        pytest.param("duplicate_required_job_name", r"duplicate required job names", id="duplicate_required_job_name"),
        pytest.param("one_job_failed", r"Python 3\.13 on windows-2025=completed/failure", id="one_job_failed"),
        pytest.param("one_job_missing_required_step", r"missing=\['Run the development test suite'\]", id="one_job_missing_required_step"),
        pytest.param("one_step_skipped", r"Check the installed CLI entry point=completed/skipped", id="one_step_skipped"),
        pytest.param("one_step_failed", r"Check installed dependencies=completed/failure", id="one_step_failed"),
        pytest.param("pagination_cycle_detected", r"Pagination cycle detected", id="pagination_cycle_detected"),
        pytest.param("github_api_http_500", r"GitHub API GET .* failed with HTTP 500", id="github_api_http_500"),
    ],
)
def test_release_publish_check_g03_rejects_incomplete_wrong_commit_or_invalid_evidence(
    tmp_path: Path, case: str, match: str
) -> None:
    """Rules: WP06 G03, REL-02 (#16)."""
    rp = _load_release_publish()
    commit_sha = "c" * 40
    repo = "pedropaulofb/ontouml-directkg"
    out_json = tmp_path / "g03.json"

    with _mock_release_hub() as hub:
        sha_arg = "deadbeef" if case == "invalid_short_commit_sha" else commit_sha

        if case == "no_workflow_runs":
            hub.g03_run_pages = [(200, {"workflow_runs": []}, {})]
        elif case == "pull_request_event_only":
            hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=1, commit_sha=commit_sha, event="pull_request")]}, {})]
        elif case == "wrong_commit_head_sha":
            hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=2, commit_sha="1" * 40)]}, {})]
        elif case == "wrong_repository_full_name":
            hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=3, commit_sha=commit_sha, repo="other/repo")]}, {})]
        elif case == "wrong_workflow_path":
            hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=4, commit_sha=commit_sha, path=".github/workflows/other.yml")]}, {})]
        elif case == "run_in_progress":
            hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=5, commit_sha=commit_sha, status="in_progress")]}, {})]
        elif case == "run_conclusion_failure":
            hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=6, commit_sha=commit_sha, conclusion="failure")]}, {})]
        elif case == "missing_one_matrix_job":
            hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=7, commit_sha=commit_sha)]}, {})]
            hub.run_job_pages[7] = [(200, {"jobs": _make_g03_jobs(drop_job="Python 3.14 on macos-15")}, {})]
        elif case == "duplicate_required_job_name":
            hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=8, commit_sha=commit_sha)]}, {})]
            hub.run_job_pages[8] = [(200, {"jobs": _make_g03_jobs(duplicate_job="Python 3.12 on ubuntu-24.04")}, {})]
        elif case == "one_job_failed":
            hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=9, commit_sha=commit_sha)]}, {})]
            hub.run_job_pages[9] = [(200, {"jobs": _make_g03_jobs(fail_job="Python 3.13 on windows-2025")}, {})]
        elif case == "one_job_missing_required_step":
            hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=10, commit_sha=commit_sha)]}, {})]
            hub.run_job_pages[10] = [
                (200, {"jobs": _make_g03_jobs(drop_step_in_job=("Python 3.12 on ubuntu-24.04", "Run the development test suite"))}, {})
            ]
        elif case == "one_step_skipped":
            hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=11, commit_sha=commit_sha)]}, {})]
            hub.run_job_pages[11] = [
                (200, {"jobs": _make_g03_jobs(bad_step_in_job=("Python 3.12 on ubuntu-24.04", "Check the installed CLI entry point", "skipped"))}, {})
            ]
        elif case == "one_step_failed":
            hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=12, commit_sha=commit_sha)]}, {})]
            hub.run_job_pages[12] = [
                (200, {"jobs": _make_g03_jobs(bad_step_in_job=("Python 3.14 on ubuntu-24.04", "Check installed dependencies", "failure"))}, {})
            ]
        elif case == "pagination_cycle_detected":
            same_url = f"{hub.github_api_url}/repos/{repo}/actions/workflows/test-compatibility.yml/runs?head_sha={commit_sha}&per_page=100"
            hub.g03_run_pages = [(200, {"workflow_runs": []}, {"Link": f'<{same_url}>; rel="next"'})]
        elif case == "github_api_http_500":
            hub.g03_run_pages = [(500, {"message": "Server error"}, {})]

        _assert_subcommand_fails(
            [
                "check-g03",
                "--repo",
                repo,
                "--commit-sha",
                sha_arg,
                "--github-api-url",
                hub.github_api_url,
                "--output",
                str(out_json),
            ],
            expected_exc=rp.ReleaseError,
            match=match,
        )
        assert not out_json.exists()


# ===========================================================================
# 5. check-recovery-run (WP06 Recovery source run binding)
# ===========================================================================
@pytest.mark.parametrize(
    "case",
    [
        pytest.param("prior_prepare_and_verify_succeeded_even_when_publish_failed", id="prior_prepare_and_verify_succeeded_even_when_publish_failed"),
        pytest.param("prior_stage_recovery_bundle_succeeded_chained_recovery", id="prior_stage_recovery_bundle_succeeded_chained_recovery"),
        pytest.param("prior_bundle_job_on_second_paginated_page", id="prior_bundle_job_on_second_paginated_page"),
    ],
)
def test_release_publish_check_recovery_run_accepts_verified_prior_bundle_jobs(case: str) -> None:
    """Rules: WP06 G02/G09 & recovery step 6, REL-02 (#16)."""
    repo = "pedropaulofb/ontouml-directkg"
    tag = "v1.0.0"
    commit_sha = "d" * 40
    run_id = 123456

    with _mock_release_hub() as hub:
        hub.runs_by_id[run_id] = (
            200,
            {
                "id": run_id,
                "repository": {"full_name": repo},
                "path": ".github/workflows/publish-release.yml",
                "head_sha": commit_sha,
                "head_branch": tag,
                "status": "completed",
                "conclusion": "failure",
            },
        )
        if case == "prior_prepare_and_verify_succeeded_even_when_publish_failed":
            hub.run_job_pages[run_id] = [
                (
                    200,
                    {
                        "jobs": [
                            {"name": "prepare-and-verify", "status": "completed", "conclusion": "success"},
                            {"name": "publish-pypi", "status": "completed", "conclusion": "failure"},
                        ]
                    },
                    {},
                )
            ]
        elif case == "prior_stage_recovery_bundle_succeeded_chained_recovery":
            hub.run_job_pages[run_id] = [
                (
                    200,
                    {
                        "jobs": [
                            {"name": "stage-recovery-bundle", "status": "completed", "conclusion": "success"},
                            {"name": "publish-github-release", "status": "completed", "conclusion": "failure"},
                        ]
                    },
                    {},
                )
            ]
        else:  # prior_bundle_job_on_second_paginated_page
            next_url = f"{hub.github_api_url}/repos/{repo}/actions/runs/{run_id}/jobs?page=2"
            hub.run_job_pages[run_id] = [
                (200, {"jobs": [{"name": "publish-pypi", "status": "completed", "conclusion": "failure"}]}, {"Link": f'<{next_url}>; rel="next"'}),
                (200, {"jobs": [{"name": "prepare-and-verify", "status": "completed", "conclusion": "success"}]}, {}),
            ]

        proc = _run_cli(
            "check-recovery-run",
            "--repo",
            repo,
            "--tag",
            tag,
            "--commit-sha",
            commit_sha,
            "--artifact-run-id",
            str(run_id),
            "--github-api-url",
            hub.github_api_url,
        )
        assert proc.returncode == 0, proc.stderr
        assert f"Verified recovery source run {run_id}" in proc.stdout


@pytest.mark.parametrize(
    ("case", "match"),
    [
        pytest.param("invalid_tag_pattern", r"does not match approved numeric release pattern", id="invalid_tag_pattern"),
        pytest.param("invalid_run_id_zero", r"Invalid artifact_run_id", id="invalid_run_id_zero"),
        pytest.param("invalid_run_id_non_numeric", r"Invalid artifact_run_id", id="invalid_run_id_non_numeric"),
        pytest.param("invalid_commit_sha", r"Expected full 40-char commit SHA", id="invalid_commit_sha"),
        pytest.param("run_not_found_http_404", r"Could not retrieve recovery source run .* \(HTTP 404\)", id="run_not_found_http_404"),
        pytest.param("repository_mismatch", r"Recovery run repository mismatch", id="repository_mismatch"),
        pytest.param("wrong_workflow_path", r"Recovery run workflow mismatch", id="wrong_workflow_path"),
        pytest.param("head_sha_mismatch", r"Recovery run commit SHA mismatch", id="head_sha_mismatch"),
        pytest.param("head_branch_tag_mismatch", r"Recovery run ref mismatch", id="head_branch_tag_mismatch"),
        pytest.param("run_not_completed", r"must be completed", id="run_not_completed"),
        pytest.param("prepare_and_verify_failed", r"has no completed successful prepare-and-verify or stage-recovery-bundle job", id="prepare_and_verify_failed"),
        pytest.param("no_bundle_staging_job_present", r"has no completed successful prepare-and-verify or stage-recovery-bundle job", id="no_bundle_staging_job_present"),
    ],
)
def test_release_publish_check_recovery_run_rejects_mismatched_or_incomplete_runs(
    case: str, match: str
) -> None:
    """Rules: WP06 G02/G09 & recovery step 6, REL-02 (#16)."""
    rp = _load_release_publish()
    repo = "pedropaulofb/ontouml-directkg"
    tag = "v1.0.0"
    commit_sha = "d" * 40
    run_id = "123456"

    with _mock_release_hub() as hub:
        run_payload = {
            "id": 123456,
            "repository": {"full_name": repo},
            "path": ".github/workflows/publish-release.yml",
            "head_sha": commit_sha,
            "head_branch": tag,
            "status": "completed",
        }
        jobs = [{"name": "prepare-and-verify", "status": "completed", "conclusion": "success"}]

        if case == "invalid_tag_pattern":
            tag = "v1.0.0-alpha"
        elif case == "invalid_run_id_zero":
            run_id = "0"
        elif case == "invalid_run_id_non_numeric":
            run_id = "abc123"
        elif case == "invalid_commit_sha":
            commit_sha = "short"
        elif case == "run_not_found_http_404":
            pass  # leave runs_by_id empty
        elif case == "repository_mismatch":
            run_payload["repository"] = {"full_name": "other/fork"}
        elif case == "wrong_workflow_path":
            run_payload["path"] = ".github/workflows/test-compatibility.yml"
        elif case == "head_sha_mismatch":
            run_payload["head_sha"] = "e" * 40
        elif case == "head_branch_tag_mismatch":
            run_payload["head_branch"] = "v1.0.1"
        elif case == "run_not_completed":
            run_payload["status"] = "in_progress"
        elif case == "prepare_and_verify_failed":
            jobs = [{"name": "prepare-and-verify", "status": "completed", "conclusion": "failure"}]
        elif case == "no_bundle_staging_job_present":
            jobs = [{"name": "publish-pypi", "status": "completed", "conclusion": "success"}]

        if case != "run_not_found_http_404":
            hub.runs_by_id[123456] = (200, run_payload)
            hub.run_job_pages[123456] = [(200, {"jobs": jobs}, {})]

        _assert_subcommand_fails(
            [
                "check-recovery-run",
                "--repo",
                repo,
                "--tag",
                tag,
                "--commit-sha",
                commit_sha,
                "--artifact-run-id",
                run_id,
                "--github-api-url",
                hub.github_api_url,
            ],
            expected_exc=rp.ReleaseError,
            match=match,
        )


# ===========================================================================
# 6. verify-retained (G05/G09 Retained artifact integrity & traceability)
# ===========================================================================
@pytest.mark.parametrize(
    ("include_notes", "include_g03", "require_notes"),
    [
        pytest.param(True, True, True, id="complete_bundle_with_notes_and_g03"),
        pytest.param(False, True, False, id="bundle_without_notes_allowed_when_not_required"),
        pytest.param(True, False, True, id="bundle_without_g03_allowed_when_absent"),
    ],
)
def test_release_publish_verify_retained_accepts_valid_bundles_and_notes_option(
    tmp_path: Path, include_notes: bool, include_g03: bool, require_notes: bool
) -> None:
    """Rules: WP06 G05/G09, REL-02 (#16)."""
    bundle = _make_retained_bundle(
        tmp_path, include_notes=include_notes, include_g03=include_g03
    )
    cmd = [
        "verify-retained",
        "--bundle-dir",
        str(bundle.bundle_dir),
        "--tag",
        bundle.tag,
        "--commit-sha",
        bundle.commit_sha,
    ]
    if require_notes:
        cmd.append("--require-notes")
    proc = _run_cli(*cmd)
    assert proc.returncode == 0, proc.stderr
    assert f"Verified retained bundle for ontouml-directkg {bundle.version}" in proc.stdout


@pytest.mark.parametrize(
    ("case", "match"),
    [
        pytest.param("invalid_tag", r"does not match approved numeric release pattern", id="invalid_tag"),
        pytest.param("invalid_commit_sha", r"Expected full 40-char commit SHA", id="invalid_commit_sha"),
        pytest.param("missing_manifest", r"Missing release-manifest\.json", id="missing_manifest"),
        pytest.param("unsupported_schema_version", r"Unsupported release-manifest schema_version", id="unsupported_schema_version"),
        pytest.param("wrong_package_name", r"Manifest package_name mismatch", id="wrong_package_name"),
        pytest.param("manifest_tag_mismatch", r"Manifest tag .* disagrees with expected", id="manifest_tag_mismatch"),
        pytest.param("manifest_version_mismatch", r"Manifest version .* disagrees with expected", id="manifest_version_mismatch"),
        pytest.param("manifest_commit_sha_mismatch", r"Manifest commit_sha .* disagrees with expected", id="manifest_commit_sha_mismatch"),
        pytest.param("manifest_release_pid_mismatch", r"Manifest release_pid .* disagrees with expected", id="manifest_release_pid_mismatch"),
        pytest.param("missing_g05_isomorphism_pass", r"Manifest does not record passing G05 distribution verification", id="missing_g05_isomorphism_pass"),
        pytest.param("missing_g05_twine_strict_pass", r"Manifest does not record passing G05 distribution verification", id="missing_g05_twine_strict_pass"),
        pytest.param("g03_evidence_wrong_commit_sha", r"Manifest compatibility_evidence disagrees", id="g03_evidence_wrong_commit_sha"),
        pytest.param("g03_evidence_incomplete_job_count", r"Manifest compatibility_evidence disagrees", id="g03_evidence_incomplete_job_count"),
        pytest.param("wrong_wheel_filename_in_manifest", r"Manifest artifact filenames disagree", id="wrong_wheel_filename_in_manifest"),
        pytest.param("wrong_checksums_filename_in_manifest", r"Unexpected checksums filename in manifest", id="wrong_checksums_filename_in_manifest"),
        pytest.param("missing_dist_directory", r"Missing dist/ directory", id="missing_dist_directory"),
        pytest.param("extra_unexpected_file_in_dist", r"Retained dist/ contents mismatch", id="extra_unexpected_file_in_dist"),
        pytest.param("symlink_wheel_in_dist", r"Retained distribution must be a regular file", id="symlink_wheel_in_dist"),
        pytest.param("corrupted_wheel_sha256_same_size", r"SHA-256 mismatch", id="corrupted_wheel_sha256_same_size"),
        pytest.param("corrupted_sdist_size_mismatch", r"size mismatch", id="corrupted_sdist_size_mismatch"),
        pytest.param("missing_checksums_file", r"Missing SHA256SUMS\.txt", id="missing_checksums_file"),
        pytest.param("symlink_checksums_file", r"Missing SHA256SUMS\.txt", id="symlink_checksums_file"),
        pytest.param("tampered_checksums_file_manifest_mismatch", r"SHA256SUMS\.txt differs from release-manifest\.json", id="tampered_checksums_file_manifest_mismatch"),
        pytest.param("checksums_entries_disagree_with_dist_hashes", r"SHA256SUMS\.txt entries disagree with manifest", id="checksums_entries_disagree_with_dist_hashes"),
        pytest.param("require_notes_missing_from_manifest", r"Retained release-notes\.md missing from release-manifest\.json", id="require_notes_missing_from_manifest"),
        pytest.param("notes_bundle_path_escape", r"Unexpected release_notes bundle_path", id="notes_bundle_path_escape"),
        pytest.param("missing_retained_notes_file", r"Missing retained release notes", id="missing_retained_notes_file"),
        pytest.param("symlink_retained_notes_file", r"Missing retained release notes", id="symlink_retained_notes_file"),
        pytest.param("tampered_retained_notes_bytes", r"Retained release-notes\.md differs from release-manifest\.json", id="tampered_retained_notes_bytes"),
    ],
)
def test_release_publish_verify_retained_rejects_corrupted_or_mismatched_bundles(
    tmp_path: Path, case: str, match: str
) -> None:
    """Rules: WP06 G05/G09 & recovery step 6, REL-02 (#16)."""
    rp = _load_release_publish()
    bundle = _make_retained_bundle(
        tmp_path, include_notes=(case != "require_notes_missing_from_manifest")
    )
    manifest_path = bundle.bundle_dir / "release-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    tag_arg = bundle.tag
    sha_arg = bundle.commit_sha
    require_notes = case == "require_notes_missing_from_manifest"
    expected_exc: type[BaseException] = rp.FatalMismatchError

    def save_manifest() -> None:
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    if case == "invalid_tag":
        tag_arg = "1.0.0"
        expected_exc = rp.ReleaseError
    elif case == "invalid_commit_sha":
        sha_arg = "1234"
        expected_exc = rp.ReleaseError
    elif case == "missing_manifest":
        manifest_path.unlink()
    elif case == "unsupported_schema_version":
        manifest["schema_version"] = 2
        save_manifest()
    elif case == "wrong_package_name":
        manifest["package_name"] = "other-pkg"
        save_manifest()
    elif case == "manifest_tag_mismatch":
        manifest["tag"] = "v1.0.1"
        save_manifest()
    elif case == "manifest_version_mismatch":
        manifest["version"] = "1.0.1"
        save_manifest()
    elif case == "manifest_commit_sha_mismatch":
        manifest["commit_sha"] = "f" * 40
        save_manifest()
    elif case == "manifest_release_pid_mismatch":
        manifest["release_pid"] = "https://w3id.org/directkg/releases/v0.9.0"
        save_manifest()
    elif case == "missing_g05_isomorphism_pass":
        manifest["verification"]["cross_distribution_isomorphic"] = False
        save_manifest()
    elif case == "missing_g05_twine_strict_pass":
        manifest["verification"]["twine_and_markdown"]["twine_strict"] = "failed"
        save_manifest()
    elif case == "g03_evidence_wrong_commit_sha":
        manifest["compatibility_evidence"]["head_sha"] = "f" * 40
        save_manifest()
    elif case == "g03_evidence_incomplete_job_count":
        manifest["compatibility_evidence"]["verified_job_count"] = 8
        save_manifest()
    elif case == "wrong_wheel_filename_in_manifest":
        manifest["artifacts"]["wheel"]["filename"] = "ontouml_directkg-2.0.0-py3-none-any.whl"
        save_manifest()
    elif case == "wrong_checksums_filename_in_manifest":
        manifest["artifacts"]["checksums"]["filename"] = "OTHER.txt"
        save_manifest()
    elif case == "missing_dist_directory":
        for child in (bundle.bundle_dir / "dist").iterdir():
            child.unlink()
        (bundle.bundle_dir / "dist").rmdir()
    elif case == "extra_unexpected_file_in_dist":
        (bundle.bundle_dir / "dist" / "stray.whl").write_bytes(b"stray")
    elif case == "symlink_wheel_in_dist":
        external = tmp_path / "external.whl"
        external.write_bytes(bundle.wheel_bytes)
        wheel_path = bundle.bundle_dir / "dist" / bundle.wheel_name
        wheel_path.unlink()
        _create_symlink_or_skip(wheel_path, external)
    elif case == "corrupted_wheel_sha256_same_size":
        tampered = bytearray(bundle.wheel_bytes)
        tampered[0] ^= 0xFF
        (bundle.bundle_dir / "dist" / bundle.wheel_name).write_bytes(bytes(tampered))
    elif case == "corrupted_sdist_size_mismatch":
        (bundle.bundle_dir / "dist" / bundle.sdist_name).write_bytes(bundle.sdist_bytes + b"!")
    elif case == "missing_checksums_file":
        (bundle.bundle_dir / "SHA256SUMS.txt").unlink()
    elif case == "symlink_checksums_file":
        external = tmp_path / "external-sums.txt"
        external.write_bytes(bundle.checksums_bytes)
        sums = bundle.bundle_dir / "SHA256SUMS.txt"
        sums.unlink()
        _create_symlink_or_skip(sums, external)
    elif case == "tampered_checksums_file_manifest_mismatch":
        (bundle.bundle_dir / "SHA256SUMS.txt").write_text("0" * 64 + "  bad\n", encoding="utf-8")
    elif case == "checksums_entries_disagree_with_dist_hashes":
        bogus = f"{'0' * 64}  {bundle.wheel_name}\n{'1' * 64}  {bundle.sdist_name}\n".encode("utf-8")
        (bundle.bundle_dir / "SHA256SUMS.txt").write_bytes(bogus)
        manifest["artifacts"]["checksums"]["size"] = len(bogus)
        manifest["artifacts"]["checksums"]["sha256"] = _sha256_bytes(bogus)
        save_manifest()
    elif case == "notes_bundle_path_escape":
        manifest["release_notes"]["bundle_path"] = "../outside.md"
        save_manifest()
    elif case == "missing_retained_notes_file":
        (bundle.bundle_dir / "release-notes.md").unlink()
    elif case == "symlink_retained_notes_file":
        ext = tmp_path / "ext-notes.md"
        assert bundle.notes_bytes is not None
        ext.write_bytes(bundle.notes_bytes)
        np = bundle.bundle_dir / "release-notes.md"
        np.unlink()
        _create_symlink_or_skip(np, ext)
    elif case == "tampered_retained_notes_bytes":
        (bundle.bundle_dir / "release-notes.md").write_text("tampered notes\n", encoding="utf-8")

    argv = [
        "verify-retained",
        "--bundle-dir",
        str(bundle.bundle_dir),
        "--tag",
        tag_arg,
        "--commit-sha",
        sha_arg,
    ]
    if require_notes:
        argv.append("--require-notes")
    _assert_subcommand_fails(argv, expected_exc=expected_exc, match=match)


# ===========================================================================
# 7. plan-pypi (G09 Fresh upload, partial PyPI recovery, idempotence)
# ===========================================================================
@pytest.mark.parametrize(
    "case",
    [
        pytest.param("fresh_upload_from_404_clears_stale_upload_dir", id="fresh_upload_from_404_clears_stale_upload_dir"),
        pytest.param("partial_recovery_wheel_present_stages_only_sdist", id="partial_recovery_wheel_present_stages_only_sdist"),
        pytest.param("partial_recovery_sdist_present_stages_only_wheel", id="partial_recovery_sdist_present_stages_only_wheel"),
        pytest.param("already_complete_both_present_stages_nothing", id="already_complete_both_present_stages_nothing"),
        pytest.param("verify_tag_ref_annotated_and_canonicalized_package_name", id="verify_tag_ref_annotated_and_canonicalized_package_name"),
        pytest.param("verify_tag_ref_lightweight_commit_tag", id="verify_tag_ref_lightweight_commit_tag"),
    ],
)
def test_release_publish_plan_pypi_fresh_partial_and_idempotent_plans(
    tmp_path: Path, case: str
) -> None:
    """Rules: WP06 G02/G09 & recovery step 6, REL-02 (#16)."""
    bundle = _make_retained_bundle(tmp_path)
    upload_dir = tmp_path / "upload"
    upload_dir.mkdir()
    (upload_dir / "stale-old-file.whl").write_bytes(b"stale")
    plan_out = tmp_path / "plan.json"
    gh_out = tmp_path / "gh_output.txt"

    with _mock_release_hub() as hub:
        verify_tag = False
        if case == "fresh_upload_from_404_clears_stale_upload_dir":
            expected_action = "upload"
            expected_present: list[str] = []
            expected_upload = sorted([bundle.wheel_name, bundle.sdist_name])
        elif case == "partial_recovery_wheel_present_stages_only_sdist":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
            expected_action = "resume-partial"
            expected_present = [bundle.wheel_name]
            expected_upload = [bundle.sdist_name]
        elif case == "partial_recovery_sdist_present_stages_only_wheel":
            hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)
            expected_action = "resume-partial"
            expected_present = [bundle.sdist_name]
            expected_upload = [bundle.wheel_name]
        elif case == "already_complete_both_present_stages_nothing":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
            hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)
            expected_action = "already-complete"
            expected_present = sorted([bundle.wheel_name, bundle.sdist_name])
            expected_upload = []
        elif case == "verify_tag_ref_annotated_and_canonicalized_package_name":
            hub.pypi_package_name = "OntoUML_DirectKG"
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
            hub.set_tag_ref(bundle.tag, bundle.commit_sha, annotated=True)
            verify_tag = True
            expected_action = "resume-partial"
            expected_present = [bundle.wheel_name]
            expected_upload = [bundle.sdist_name]
        else:  # verify_tag_ref_lightweight_commit_tag
            hub.set_tag_ref(bundle.tag, bundle.commit_sha, annotated=False)
            verify_tag = True
            expected_action = "upload"
            expected_present = []
            expected_upload = sorted([bundle.wheel_name, bundle.sdist_name])

        cmd = [
            "plan-pypi",
            "--bundle-dir",
            str(bundle.bundle_dir),
            "--tag",
            bundle.tag,
            "--commit-sha",
            bundle.commit_sha,
            "--upload-dir",
            str(upload_dir),
            "--pypi-base-url",
            hub.pypi_base_url,
            "--plan-output",
            str(plan_out),
            "--github-output",
            str(gh_out),
        ]
        if verify_tag:
            cmd.extend(["--verify-tag-ref", "--github-api-url", hub.github_api_url])

        proc = _run_cli(*cmd)
        assert proc.returncode == 0, proc.stderr

        plan = json.loads(plan_out.read_text(encoding="utf-8"))
        assert plan["action"] == expected_action
        assert plan["already_present_files"] == expected_present
        assert plan["upload_files"] == expected_upload
        assert sorted(p.name for p in upload_dir.iterdir()) == expected_upload

        expected_bytes_map = {
            bundle.wheel_name: bundle.wheel_bytes,
            bundle.sdist_name: bundle.sdist_bytes,
        }
        for fname in expected_upload:
            assert (upload_dir / fname).read_bytes() == expected_bytes_map[fname]

        gh_lines = gh_out.read_text(encoding="utf-8").splitlines()
        assert f"action={expected_action}" in gh_lines
        assert f"upload_count={len(expected_upload)}" in gh_lines


@pytest.mark.parametrize(
    ("case", "match", "is_fatal"),
    [
        pytest.param("corrupted_bundle_before_network", r"SHA-256 mismatch", True, id="corrupted_bundle_before_network"),
        pytest.param("verify_tag_ref_missing_404", r"GitHub tag ref refs/tags/v1\.0\.0 not found \(HTTP 404\)", True, id="verify_tag_ref_missing_404"),
        pytest.param("verify_tag_ref_wrong_commit_sha", r"resolves to .*, expected", True, id="verify_tag_ref_wrong_commit_sha"),
        pytest.param("verify_tag_ref_annotated_deref_failure", r"Failed to dereference annotated tag", True, id="verify_tag_ref_annotated_deref_failure"),
        pytest.param("verify_tag_ref_unsupported_object_type", r"Unsupported GitHub tag object type 'tree'", True, id="verify_tag_ref_unsupported_object_type"),
        pytest.param("remote_sha256_mismatch_blocks_overwrite", r"Remote PyPI SHA-256 mismatch", True, id="remote_sha256_mismatch_blocks_overwrite"),
        pytest.param("remote_size_mismatch", r"Remote PyPI size mismatch", True, id="remote_size_mismatch"),
        pytest.param("unexpected_extra_remote_file", r"Unexpected remote file on PyPI", True, id="unexpected_extra_remote_file"),
        pytest.param("duplicate_remote_file_entry", r"Duplicate remote file entry on PyPI", True, id="duplicate_remote_file_entry"),
        pytest.param("release_marked_yanked", r"PyPI release 1\.0\.0 is marked yanked", True, id="release_marked_yanked"),
        pytest.param("file_marked_yanked", r"Remote PyPI file .* is marked yanked", True, id="file_marked_yanked"),
        pytest.param("pypi_version_mismatch", r"PyPI version mismatch", True, id="pypi_version_mismatch"),
        pytest.param("pypi_package_name_mismatch", r"PyPI package name mismatch", True, id="pypi_package_name_mismatch"),
        pytest.param("missing_remote_download_url", r"Missing download URL for remote PyPI file", True, id="missing_remote_download_url"),
        pytest.param("malformed_pypi_json_payload", r"Malformed PyPI JSON response", True, id="malformed_pypi_json_payload"),
        pytest.param("uncertain_remote_http_500", r"Uncertain remote PyPI state: HTTP 500", False, id="uncertain_remote_http_500"),
        pytest.param("uncertain_remote_http_429", r"Uncertain remote PyPI state: HTTP 429", False, id="uncertain_remote_http_429"),
        pytest.param("uncertain_remote_http_403", r"Uncertain remote PyPI state: HTTP 403", False, id="uncertain_remote_http_403"),
        pytest.param("uncertain_remote_network_error", r"Uncertain remote PyPI state \(network error", False, id="uncertain_remote_network_error"),
    ],
)
def test_release_publish_plan_pypi_fails_closed_on_conflict_or_uncertain_state(
    tmp_path: Path, case: str, match: str, is_fatal: bool
) -> None:
    """Rules: WP06 G09 & recovery step 6, REL-02 (#16)."""
    rp = _load_release_publish()
    bundle = _make_retained_bundle(tmp_path)
    upload_dir = tmp_path / "upload"
    plan_out = tmp_path / "plan.json"

    with _mock_release_hub() as hub:
        verify_tag = False
        pypi_base = hub.pypi_base_url

        if case == "corrupted_bundle_before_network":
            tampered = bytearray(bundle.wheel_bytes)
            tampered[0] ^= 0xAA
            (bundle.bundle_dir / "dist" / bundle.wheel_name).write_bytes(bytes(tampered))
        elif case == "verify_tag_ref_missing_404":
            verify_tag = True
        elif case == "verify_tag_ref_wrong_commit_sha":
            verify_tag = True
            hub.set_tag_ref(bundle.tag, "9" * 40, annotated=True)
        elif case == "verify_tag_ref_annotated_deref_failure":
            verify_tag = True
            hub.tag_refs[bundle.tag] = (200, {"object": {"type": "tag", "sha": "e" * 40}})
        elif case == "verify_tag_ref_unsupported_object_type":
            verify_tag = True
            hub.tag_refs[bundle.tag] = (200, {"object": {"type": "tree", "sha": "e" * 40}})
        elif case == "remote_sha256_mismatch_blocks_overwrite":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes, reported_sha="0" * 64)
        elif case == "remote_size_mismatch":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes, reported_size=999999)
        elif case == "unexpected_extra_remote_file":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
            hub.publish_pypi_file(bundle.version, "ontouml_directkg-1.0.0-extra.whl", b"extra")
        elif case == "duplicate_remote_file_entry":
            entry = {
                "filename": bundle.wheel_name,
                "size": len(bundle.wheel_bytes),
                "digests": {"sha256": bundle.wheel_sha},
                "yanked": False,
                "url": f"{hub.pypi_base_url}/packages/{bundle.wheel_name}",
            }
            hub.pypi_custom_payload = {
                "info": {"name": "ontouml-directkg", "version": bundle.version, "yanked": False},
                "urls": [entry, dict(entry)],
            }
        elif case == "release_marked_yanked":
            hub.pypi_yanked = True
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
        elif case == "file_marked_yanked":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes, yanked=True)
        elif case == "pypi_version_mismatch":
            hub.pypi_custom_payload = {
                "info": {"name": "ontouml-directkg", "version": "1.0.1", "yanked": False},
                "urls": [],
            }
        elif case == "pypi_package_name_mismatch":
            hub.pypi_package_name = "other-package"
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
        elif case == "missing_remote_download_url":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes, download_url="")
        elif case == "malformed_pypi_json_payload":
            hub.pypi_custom_payload = {"info": "not-a-dict", "urls": "not-a-list"}
        elif case == "uncertain_remote_http_500":
            hub.pypi_json_queue.append((500, {"message": "Internal error"}))
        elif case == "uncertain_remote_http_429":
            hub.pypi_json_queue.append((429, {"message": "Rate limited"}))
        elif case == "uncertain_remote_http_403":
            hub.pypi_json_queue.append((403, {"message": "Forbidden"}))
        elif case == "uncertain_remote_network_error":
            # Stop the server first so the port immediately refuses connections.
            dead_url = hub.pypi_base_url
            hub.stop()
            pypi_base = dead_url

        argv = [
            "plan-pypi",
            "--bundle-dir",
            str(bundle.bundle_dir),
            "--tag",
            bundle.tag,
            "--commit-sha",
            bundle.commit_sha,
            "--upload-dir",
            str(upload_dir),
            "--pypi-base-url",
            pypi_base,
            "--plan-output",
            str(plan_out),
        ]
        if verify_tag:
            argv.extend(["--verify-tag-ref", "--github-api-url", hub.github_api_url])

        expected_exc = rp.FatalMismatchError if is_fatal else rp.ReleaseError
        err = _assert_subcommand_fails(argv, expected_exc=expected_exc, match=match)
        if not is_fatal:
            assert not isinstance(err, rp.FatalMismatchError)
        assert not upload_dir.exists()
        assert not plan_out.exists()
        if case == "corrupted_bundle_before_network":
            assert hub.requests == []


# ===========================================================================
# 8. verify-pypi (G09 Live PyPI metadata & downloaded distribution hashes)
# ===========================================================================
@pytest.mark.parametrize(
    "case",
    [
        pytest.param("immediate_success_verifies_downloaded_bytes", id="immediate_success_verifies_downloaded_bytes"),
        pytest.param("recovers_after_404_incomplete_list_and_transient_download_503", id="recovers_after_404_incomplete_list_and_transient_download_503"),
    ],
)
def test_release_publish_verify_pypi_immediate_and_transient_retry_success(
    tmp_path: Path, case: str
) -> None:
    """Rules: WP06 G09, REL-02 (#16)."""
    bundle = _make_retained_bundle(tmp_path)
    out_json = tmp_path / "pypi-verified.json"

    with _mock_release_hub() as hub:
        hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
        hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)

        if case == "recovers_after_404_incomplete_list_and_transient_download_503":
            wheel_only = {
                "info": {"name": "ontouml-directkg", "version": bundle.version, "yanked": False},
                "urls": [hub.pypi_files[bundle.wheel_name][1]],
            }
            # Attempt 1: 404; Attempt 2: only wheel listed; Attempt 3: 200 JSON + 503 on sdist download; Attempt 4: success.
            hub.pypi_json_queue.extend([(404, {"message": "Not Found"}), (200, wheel_only)])
            hub.pypi_download_queue[bundle.sdist_name] = [(503, b"Temporarily Unavailable")]

        proc = _run_cli(
            "verify-pypi",
            "--bundle-dir",
            str(bundle.bundle_dir),
            "--tag",
            bundle.tag,
            "--commit-sha",
            bundle.commit_sha,
            "--pypi-base-url",
            hub.pypi_base_url,
            "--max-attempts",
            "5",
            "--retry-delay",
            "0",
            "--output",
            str(out_json),
        )
        assert proc.returncode == 0, proc.stderr
        result = json.loads(out_json.read_text(encoding="utf-8"))
        assert result["package_name"] == "ontouml-directkg"
        assert result["version"] == bundle.version
        assert result["tag"] == bundle.tag
        assert result["commit_sha"] == bundle.commit_sha
        assert set(result["files"]) == {bundle.wheel_name, bundle.sdist_name}
        assert result["files"][bundle.wheel_name]["sha256"] == bundle.wheel_sha
        assert result["files"][bundle.sdist_name]["sha256"] == bundle.sdist_sha
        json_gets = [r for r in hub.requests if r["path"].endswith("/json")]
        if case == "immediate_success_verifies_downloaded_bytes":
            assert len(json_gets) == 1
        else:
            assert len(json_gets) == 4


@pytest.mark.parametrize(
    ("case", "match", "is_fatal", "expected_json_gets"),
    [
        pytest.param("fatal_downloaded_wheel_bytes_tampered_no_retry", r"Downloaded PyPI file .* hash/size mismatch", True, 1, id="fatal_downloaded_wheel_bytes_tampered_no_retry"),
        pytest.param("fatal_downloaded_sdist_size_mismatch_no_retry", r"Downloaded PyPI file .* hash/size mismatch", True, 1, id="fatal_downloaded_sdist_size_mismatch_no_retry"),
        pytest.param("fatal_metadata_sha256_mismatch_no_retry", r"Remote PyPI SHA-256 mismatch", True, 1, id="fatal_metadata_sha256_mismatch_no_retry"),
        pytest.param("fatal_unexpected_remote_file_no_retry", r"Unexpected remote file on PyPI", True, 1, id="fatal_unexpected_remote_file_no_retry"),
        pytest.param("fatal_non_transient_json_http_403_no_retry", r"Unexpected HTTP 403 from PyPI", True, 1, id="fatal_non_transient_json_http_403_no_retry"),
        pytest.param("fatal_non_transient_download_http_403_no_retry", r"Failed downloading .* from PyPI \(HTTP 403\)", True, 1, id="fatal_non_transient_download_http_403_no_retry"),
        pytest.param("fatal_unsafe_download_url_scheme_no_retry", r"Refusing unsafe download URL", True, 1, id="fatal_unsafe_download_url_scheme_no_retry"),
        pytest.param("fatal_non_https_download_url_for_production_pypi", r"Refusing unsafe download URL", True, 0, id="fatal_non_https_download_url_for_production_pypi"),
        pytest.param("transient_404_exhausts_max_attempts", r"PyPI verification failed after 3 attempt\(s\): HTTP 404", False, 3, id="transient_404_exhausts_max_attempts"),
        pytest.param("transient_incomplete_file_list_exhausts_max_attempts", r"incomplete PyPI file list; missing", False, 3, id="transient_incomplete_file_list_exhausts_max_attempts"),
        pytest.param("transient_download_503_exhausts_max_attempts", r"transient HTTP 503 downloading", False, 3, id="transient_download_503_exhausts_max_attempts"),
    ],
)
def test_release_publish_verify_pypi_fails_closed_on_tampering_or_exhausted_retries(
    tmp_path: Path, case: str, match: str, is_fatal: bool, expected_json_gets: int
) -> None:
    """Rules: WP06 G09, REL-02 (#16)."""
    rp = _load_release_publish()
    if case == "fatal_non_https_download_url_for_production_pypi":
        with pytest.raises(rp.FatalMismatchError, match=match):
            rp._validate_download_url("http://files.pythonhosted.org/pkg.whl", "https://pypi.org")
        return

    bundle = _make_retained_bundle(tmp_path)
    out_json = tmp_path / "pypi-verified.json"

    with _mock_release_hub() as hub:
        if case == "fatal_downloaded_wheel_bytes_tampered_no_retry":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
            hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)
            tampered = bytearray(bundle.wheel_bytes)
            tampered[0] ^= 0x55
            hub.pypi_download_queue[bundle.wheel_name] = [(200, bytes(tampered))]
        elif case == "fatal_downloaded_sdist_size_mismatch_no_retry":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
            hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)
            hub.pypi_download_queue[bundle.sdist_name] = [(200, bundle.sdist_bytes + b"extra")]
        elif case == "fatal_metadata_sha256_mismatch_no_retry":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes, reported_sha="f" * 64)
            hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)
        elif case == "fatal_unexpected_remote_file_no_retry":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
            hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)
            hub.publish_pypi_file(bundle.version, "rogue.whl", b"rogue")
        elif case == "fatal_non_transient_json_http_403_no_retry":
            hub.pypi_json_queue.append((403, {"message": "Forbidden"}))
        elif case == "fatal_non_transient_download_http_403_no_retry":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
            hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)
            hub.pypi_download_queue[bundle.wheel_name] = [(403, b"Forbidden")]
        elif case == "fatal_unsafe_download_url_scheme_no_retry":
            hub.publish_pypi_file(
                bundle.version, bundle.wheel_name, bundle.wheel_bytes, download_url="file:///etc/passwd"
            )
            hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)
        elif case == "transient_404_exhausts_max_attempts":
            pass  # empty pypi_files -> 404 every attempt
        elif case == "transient_incomplete_file_list_exhausts_max_attempts":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
        elif case == "transient_download_503_exhausts_max_attempts":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
            hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)
            hub.pypi_download_queue[bundle.wheel_name] = [(503, b"err")] * 3

        expected_exc = rp.FatalMismatchError if is_fatal else rp.ReleaseError
        err = _assert_subcommand_fails(
            [
                "verify-pypi",
                "--bundle-dir",
                str(bundle.bundle_dir),
                "--tag",
                bundle.tag,
                "--commit-sha",
                bundle.commit_sha,
                "--pypi-base-url",
                hub.pypi_base_url,
                "--max-attempts",
                "3",
                "--retry-delay",
                "0",
                "--output",
                str(out_json),
            ],
            expected_exc=expected_exc,
            match=match,
        )
        if not is_fatal:
            assert not isinstance(err, rp.FatalMismatchError)
        assert not out_json.exists()
        json_gets = [r for r in hub.requests if r["path"].endswith("/json")]
        assert len(json_gets) == expected_json_gets


# ===========================================================================
# 9. publish-github-release (G09 PyPI-before-GitHub, recovery, idempotence)
# ===========================================================================
def _traceable_body(bundle: BundleSpec) -> str:
    return (
        f"# OntoUML DirectKG {bundle.tag}\n\n"
        f"- Tag: `{bundle.tag}`\n"
        f"- Wheel: `{bundle.wheel_sha}`\n"
        f"- Sdist: `{bundle.sdist_sha}`\n"
    )


@pytest.mark.parametrize(
    "case",
    [
        pytest.param("fresh_coordinated_draft_upload_verify_publish", id="fresh_coordinated_draft_upload_verify_publish"),
        pytest.param("resume_draft_with_one_matching_asset_uploads_only_missing", id="resume_draft_with_one_matching_asset_uploads_only_missing"),
        pytest.param("resume_draft_with_all_matching_assets_publishes_without_reupload", id="resume_draft_with_all_matching_assets_publishes_without_reupload"),
        pytest.param("resume_published_release_missing_checksums_without_patch", id="resume_published_release_missing_checksums_without_patch"),
        pytest.param("idempotent_already_complete_performs_zero_writes", id="idempotent_already_complete_performs_zero_writes"),
        pytest.param("finds_existing_release_on_second_paginated_page_without_duplicate", id="finds_existing_release_on_second_paginated_page_without_duplicate"),
    ],
)
def test_release_publish_github_release_fresh_partial_and_idempotent_flows(
    tmp_path: Path, case: str
) -> None:
    """Rules: WP06 G09 & recovery step 6, REL-02 (#16)."""
    bundle = _make_retained_bundle(tmp_path)
    out_json = tmp_path / "gh-release.json"
    all_assets = [
        (bundle.wheel_name, bundle.wheel_bytes),
        (bundle.sdist_name, bundle.sdist_bytes),
        ("SHA256SUMS.txt", bundle.checksums_bytes),
    ]

    with _mock_release_hub() as hub:
        hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
        hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)
        hub.set_tag_ref(bundle.tag, bundle.commit_sha, annotated=True)

        if case == "fresh_coordinated_draft_upload_verify_publish":
            expected_action = "created"
            expected_uploaded = sorted([bundle.wheel_name, bundle.sdist_name, "SHA256SUMS.txt"])
            expected_posts_create = 1
            expected_patches = 1
        elif case == "resume_draft_with_one_matching_asset_uploads_only_missing":
            hub.add_github_release(
                tag=bundle.tag,
                commit_sha=bundle.commit_sha,
                body=_traceable_body(bundle),
                draft=True,
                assets=[(bundle.wheel_name, bundle.wheel_bytes)],
            )
            expected_action = "resumed-partial"
            expected_uploaded = sorted([bundle.sdist_name, "SHA256SUMS.txt"])
            expected_posts_create = 0
            expected_patches = 1
        elif case == "resume_draft_with_all_matching_assets_publishes_without_reupload":
            hub.add_github_release(
                tag=bundle.tag,
                commit_sha=bundle.commit_sha,
                body=_traceable_body(bundle),
                draft=True,
                assets=all_assets,
            )
            expected_action = "resumed-partial"
            expected_uploaded = []
            expected_posts_create = 0
            expected_patches = 1
        elif case == "resume_published_release_missing_checksums_without_patch":
            hub.add_github_release(
                tag=bundle.tag,
                commit_sha=bundle.commit_sha,
                body=_traceable_body(bundle),
                draft=False,
                assets=[
                    (bundle.wheel_name, bundle.wheel_bytes),
                    (bundle.sdist_name, bundle.sdist_bytes),
                ],
            )
            expected_action = "resumed-partial"
            expected_uploaded = ["SHA256SUMS.txt"]
            expected_posts_create = 0
            expected_patches = 0
        elif case == "idempotent_already_complete_performs_zero_writes":
            hub.add_github_release(
                tag=bundle.tag,
                commit_sha=bundle.commit_sha,
                body=_traceable_body(bundle),
                draft=False,
                assets=all_assets,
            )
            expected_action = "already-complete"
            expected_uploaded = []
            expected_posts_create = 0
            expected_patches = 0
        else:  # finds_existing_release_on_second_paginated_page_without_duplicate
            hub.releases_page_size = 1
            hub.add_github_release(
                tag="v0.9.0",
                commit_sha="1" * 40,
                body="Old release",
                draft=False,
                assets=[],
            )
            hub.add_github_release(
                tag=bundle.tag,
                commit_sha=bundle.commit_sha,
                body=_traceable_body(bundle),
                draft=False,
                assets=all_assets,
            )
            expected_action = "already-complete"
            expected_uploaded = []
            expected_posts_create = 0
            expected_patches = 0

        proc = _run_cli(
            "publish-github-release",
            "--bundle-dir",
            str(bundle.bundle_dir),
            "--tag",
            bundle.tag,
            "--commit-sha",
            bundle.commit_sha,
            "--github-api-url",
            hub.github_api_url,
            "--github-token",
            "gh-test-token",
            "--pypi-base-url",
            hub.pypi_base_url,
            "--pypi-max-attempts",
            "2",
            "--pypi-retry-delay",
            "0",
            "--workflow-run-url",
            "https://github.com/pedropaulofb/ontouml-directkg/actions/runs/777",
            "--output",
            str(out_json),
        )
        assert proc.returncode == 0, proc.stderr
        result = json.loads(out_json.read_text(encoding="utf-8"))
        assert result["action"] == expected_action
        assert result["uploaded_assets"] == expected_uploaded
        assert set(result["assets"]) == {bundle.wheel_name, bundle.sdist_name, "SHA256SUMS.txt"}

        # Never delete any published asset or release.
        assert [r for r in hub.requests if r["method"] == "DELETE"] == []

        create_posts = [r for r in hub.requests if r["method"] == "POST" and r["path"].endswith("/releases")]
        upload_posts = [r for r in hub.requests if r["method"] == "POST" and "/uploads/" in r["path"]]
        patches = [r for r in hub.requests if r["method"] == "PATCH"]
        assert len(create_posts) == expected_posts_create
        assert len(upload_posts) == len(expected_uploaded)
        assert len(patches) == expected_patches

        # Verify strict ordering: all PyPI checks finish before any GitHub API request.
        pypi_indices = [i for i, r in enumerate(hub.requests) if r["path"].startswith("/pypi-host/")]
        gh_indices = [i for i, r in enumerate(hub.requests) if r["path"].startswith(("/gh/", "/uploads/"))]
        assert pypi_indices and gh_indices
        assert max(pypi_indices) < min(gh_indices)

        # For fresh or resumed-draft publication, all asset uploads precede draft->published PATCH.
        if upload_posts and patches:
            last_upload_idx = max(i for i, r in enumerate(hub.requests) if r["method"] == "POST" and "/uploads/" in r["path"])
            first_patch_idx = min(i for i, r in enumerate(hub.requests) if r["method"] == "PATCH")
            assert last_upload_idx < first_patch_idx

        # Confirm final release state is published, non-draft, non-prerelease, and traceable.
        matching = [r for r in hub.releases if r["tag_name"] == bundle.tag]
        assert len(matching) == 1
        final_rel = matching[0]
        assert final_rel["draft"] is False
        assert final_rel["prerelease"] is False
        assert bundle.tag in final_rel["body"]
        assert bundle.wheel_sha in final_rel["body"]
        assert bundle.sdist_sha in final_rel["body"]
        if case == "fresh_coordinated_draft_upload_verify_publish":
            assert "https://github.com/pedropaulofb/ontouml-directkg/actions/runs/777" in final_rel["body"]
            assert f"https://w3id.org/directkg/releases/{bundle.tag}" in final_rel["body"]
            assert "9/9 jobs verified" in final_rel["body"]


@pytest.mark.parametrize(
    ("case", "match", "is_fatal", "expect_zero_gh_requests", "expect_zero_gh_writes"),
    [
        pytest.param("blocks_before_github_when_pypi_missing_404", r"PyPI verification failed", False, True, True, id="blocks_before_github_when_pypi_missing_404"),
        pytest.param("blocks_before_github_when_pypi_incomplete", r"incomplete PyPI file list", False, True, True, id="blocks_before_github_when_pypi_incomplete"),
        pytest.param("blocks_before_github_when_pypi_hash_mismatched", r"Remote PyPI SHA-256 mismatch", True, True, True, id="blocks_before_github_when_pypi_hash_mismatched"),
        pytest.param("blocks_when_retained_notes_missing", r"Retained release-notes\.md missing", True, True, True, id="blocks_when_retained_notes_missing"),
        pytest.param("blocks_when_github_tag_ref_missing", r"GitHub tag ref refs/tags/v1\.0\.0 not found", True, False, True, id="blocks_when_github_tag_ref_missing"),
        pytest.param("blocks_when_github_tag_ref_points_to_wrong_commit", r"resolves to .*, expected", True, False, True, id="blocks_when_github_tag_ref_points_to_wrong_commit"),
        pytest.param("blocks_on_duplicate_existing_github_releases", r"Duplicate GitHub Releases detected", True, False, True, id="blocks_on_duplicate_existing_github_releases"),
        pytest.param("blocks_when_existing_release_is_prerelease", r"is marked prerelease", True, False, True, id="blocks_when_existing_release_is_prerelease"),
        pytest.param("blocks_without_replacing_mismatched_existing_asset", r"Mismatched published GitHub Release asset", True, False, True, id="blocks_without_replacing_mismatched_existing_asset"),
        pytest.param("blocks_on_unexpected_extra_existing_asset", r"Unexpected existing GitHub Release asset", True, False, True, id="blocks_on_unexpected_extra_existing_asset"),
        pytest.param("blocks_on_duplicate_existing_asset_names", r"Duplicate GitHub Release asset name", True, False, True, id="blocks_on_duplicate_existing_asset_names"),
        pytest.param("blocks_when_published_release_body_lacks_traceability", r"body lacks required tag/artifact SHA-256 traceability", True, False, True, id="blocks_when_published_release_body_lacks_traceability"),
        pytest.param("does_not_publish_draft_when_post_upload_asset_corrupted", r"Mismatched published GitHub Release asset", True, False, False, id="does_not_publish_draft_when_post_upload_asset_corrupted"),
        pytest.param("does_not_publish_draft_when_asset_upload_returns_500", r"Failed uploading GitHub Release asset .* \(HTTP 500\)", False, False, False, id="does_not_publish_draft_when_asset_upload_returns_500"),
        pytest.param("blocks_when_final_readback_still_draft", r"Final GitHub Release must be published", True, False, False, id="blocks_when_final_readback_still_draft"),
    ],
)
def test_release_publish_github_release_fails_closed_without_unauthorized_mutation(
    tmp_path: Path,
    case: str,
    match: str,
    is_fatal: bool,
    expect_zero_gh_requests: bool,
    expect_zero_gh_writes: bool,
) -> None:
    """Rules: WP06 G09 & recovery steps 5–6, REL-02 (#16)."""
    rp = _load_release_publish()
    bundle = _make_retained_bundle(
        tmp_path, include_notes=(case != "blocks_when_retained_notes_missing")
    )
    out_json = tmp_path / "gh-release.json"
    all_assets = [
        (bundle.wheel_name, bundle.wheel_bytes),
        (bundle.sdist_name, bundle.sdist_bytes),
        ("SHA256SUMS.txt", bundle.checksums_bytes),
    ]

    with _mock_release_hub() as hub:
        # Default valid PyPI + tag ref unless overridden by the negative case.
        if case not in {
            "blocks_before_github_when_pypi_missing_404",
            "blocks_before_github_when_pypi_incomplete",
            "blocks_before_github_when_pypi_hash_mismatched",
        }:
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
            hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)

        if case not in {
            "blocks_when_github_tag_ref_missing",
            "blocks_when_github_tag_ref_points_to_wrong_commit",
        }:
            hub.set_tag_ref(bundle.tag, bundle.commit_sha, annotated=True)

        if case == "blocks_before_github_when_pypi_incomplete":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
        elif case == "blocks_before_github_when_pypi_hash_mismatched":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes, reported_sha="0" * 64)
            hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)
        elif case == "blocks_when_github_tag_ref_points_to_wrong_commit":
            hub.set_tag_ref(bundle.tag, "9" * 40, annotated=True)
        elif case == "blocks_on_duplicate_existing_github_releases":
            hub.add_github_release(tag=bundle.tag, commit_sha=bundle.commit_sha, body=_traceable_body(bundle), draft=True)
            hub.add_github_release(tag=bundle.tag, commit_sha=bundle.commit_sha, body=_traceable_body(bundle), draft=False)
        elif case == "blocks_when_existing_release_is_prerelease":
            hub.add_github_release(
                tag=bundle.tag, commit_sha=bundle.commit_sha, body=_traceable_body(bundle), draft=False, prerelease=True
            )
        elif case == "blocks_without_replacing_mismatched_existing_asset":
            hub.add_github_release(
                tag=bundle.tag,
                commit_sha=bundle.commit_sha,
                body=_traceable_body(bundle),
                draft=False,
                assets=[(bundle.wheel_name, b"TAMPERED-PUBLISHED-WHEEL")],
            )
        elif case == "blocks_on_unexpected_extra_existing_asset":
            hub.add_github_release(
                tag=bundle.tag,
                commit_sha=bundle.commit_sha,
                body=_traceable_body(bundle),
                draft=False,
                assets=[("unexpected-extra.zip", b"extra")],
            )
        elif case == "blocks_on_duplicate_existing_asset_names":
            hub.add_github_release(
                tag=bundle.tag,
                commit_sha=bundle.commit_sha,
                body=_traceable_body(bundle),
                draft=False,
                assets=[
                    (bundle.wheel_name, bundle.wheel_bytes),
                    (bundle.wheel_name, bundle.wheel_bytes),
                ],
            )
        elif case == "blocks_when_published_release_body_lacks_traceability":
            hub.add_github_release(
                tag=bundle.tag,
                commit_sha=bundle.commit_sha,
                body="Minimal release body without hashes",
                draft=False,
                assets=all_assets,
            )
        elif case == "does_not_publish_draft_when_post_upload_asset_corrupted":
            hub.corrupt_asset_after_upload = bundle.wheel_name
        elif case == "does_not_publish_draft_when_asset_upload_returns_500":
            hub.fail_asset_upload_status = 500
        elif case == "blocks_when_final_readback_still_draft":
            hub.keep_draft_on_patch = True

        expected_exc = rp.FatalMismatchError if is_fatal else rp.ReleaseError
        err = _assert_subcommand_fails(
            [
                "publish-github-release",
                "--bundle-dir",
                str(bundle.bundle_dir),
                "--tag",
                bundle.tag,
                "--commit-sha",
                bundle.commit_sha,
                "--github-api-url",
                hub.github_api_url,
                "--github-token",
                "gh-test-token",
                "--pypi-base-url",
                hub.pypi_base_url,
                "--pypi-max-attempts",
                "1",
                "--pypi-retry-delay",
                "0",
                "--output",
                str(out_json),
            ],
            expected_exc=expected_exc,
            match=match,
        )
        if not is_fatal:
            assert not isinstance(err, rp.FatalMismatchError)
        assert not out_json.exists()
        assert [r for r in hub.requests if r["method"] == "DELETE"] == []

        gh_reqs = [r for r in hub.requests if r["path"].startswith(("/gh/", "/uploads/"))]
        gh_writes = [r for r in gh_reqs if r["method"] in {"POST", "PATCH", "PUT", "DELETE"}]
        if expect_zero_gh_requests:
            assert gh_reqs == []
        if expect_zero_gh_writes:
            assert gh_writes == []
        if case in {
            "does_not_publish_draft_when_post_upload_asset_corrupted",
            "does_not_publish_draft_when_asset_upload_returns_500",
        }:
            # Draft must remain unpublished when upload or post-upload verification fails.
            assert [r for r in gh_reqs if r["method"] == "PATCH"] == []
            assert len(hub.releases) == 1 and hub.releases[0]["draft"] is True


# ===========================================================================
# 10. verify-published (G07/G09 Read-only end-to-end verification)
# ===========================================================================
@pytest.mark.parametrize(
    "check_pid",
    [
        pytest.param(True, id="with_check_pid_302_exact_target"),
        pytest.param(False, id="without_check_pid_skips_pid_query"),
    ],
)
def test_release_publish_verify_published_read_only_with_and_without_pid(
    tmp_path: Path, check_pid: bool
) -> None:
    """Rules: WP04 (post-publication PID verification), WP06 G07/G09, REL-02 (#16)."""
    bundle = _make_retained_bundle(tmp_path)
    out_json = tmp_path / "published-verification.json"

    with _mock_release_hub() as hub:
        hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
        hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)
        hub.set_tag_ref(bundle.tag, bundle.commit_sha, annotated=True)
        hub.add_github_release(
            tag=bundle.tag,
            commit_sha=bundle.commit_sha,
            body=_traceable_body(bundle),
            draft=False,
            assets=[
                (bundle.wheel_name, bundle.wheel_bytes),
                (bundle.sdist_name, bundle.sdist_bytes),
                ("SHA256SUMS.txt", bundle.checksums_bytes),
            ],
        )
        expected_target = f"https://github.com/pedropaulofb/ontouml-directkg/releases/tag/{bundle.tag}"
        hub.set_pid_redirect(bundle.tag, status=302, location=expected_target)

        cmd = [
            "verify-published",
            "--bundle-dir",
            str(bundle.bundle_dir),
            "--tag",
            bundle.tag,
            "--commit-sha",
            bundle.commit_sha,
            "--github-api-url",
            hub.github_api_url,
            "--pypi-base-url",
            hub.pypi_base_url,
            "--pypi-max-attempts",
            "1",
            "--pypi-retry-delay",
            "0",
            "--pid-base-url",
            hub.pid_base_url,
            "--output",
            str(out_json),
        ]
        if check_pid:
            cmd.append("--check-pid")

        proc = _run_cli(*cmd)
        assert proc.returncode == 0, proc.stderr

        # verify-published must be strictly read-only (GET-only).
        assert all(r["method"] == "GET" for r in hub.requests)
        summary = json.loads(out_json.read_text(encoding="utf-8"))
        assert summary["tag"] == bundle.tag
        assert summary["version"] == bundle.version
        assert summary["commit_sha"] == bundle.commit_sha
        assert set(summary["github_release"]["assets"]) == {
            bundle.wheel_name,
            bundle.sdist_name,
            "SHA256SUMS.txt",
        }
        pid_reqs = [r for r in hub.requests if r["path"].startswith("/pid/")]
        if check_pid:
            assert len(pid_reqs) == 1
            assert summary["pid"] == {
                "pid_url": f"{hub.pid_base_url}/releases/{bundle.tag}",
                "status": 302,
                "location": expected_target,
            }
        else:
            assert pid_reqs == []
            assert summary["pid"] is None


@pytest.mark.parametrize(
    ("case", "match", "is_fatal"),
    [
        pytest.param("missing_github_release", r"Expected exactly 1 GitHub Release for v1\.0\.0, found 0", True, id="missing_github_release"),
        pytest.param("duplicate_github_releases", r"Expected exactly 1 GitHub Release for v1\.0\.0, found 2", True, id="duplicate_github_releases"),
        pytest.param("github_release_still_draft", r"GitHub Release for v1\.0\.0 is not published", True, id="github_release_still_draft"),
        pytest.param("github_release_is_prerelease", r"GitHub Release for v1\.0\.0 is not published", True, id="github_release_is_prerelease"),
        pytest.param("github_release_missing_asset", r"GitHub Release assets incomplete", True, id="github_release_missing_asset"),
        pytest.param("github_release_corrupted_asset", r"Mismatched published GitHub Release asset", True, id="github_release_corrupted_asset"),
        pytest.param("github_release_body_missing_traceability", r"body lacks required tag/artifact SHA-256 traceability", True, id="github_release_body_missing_traceability"),
        pytest.param("github_tag_ref_wrong_commit", r"resolves to .*, expected", True, id="github_tag_ref_wrong_commit"),
        pytest.param("pypi_missing_404", r"PyPI verification failed", False, id="pypi_missing_404"),
        pytest.param("pid_non_302_status_404", r"returned HTTP 404, expected HTTP 302", False, id="pid_non_302_status_404"),
        pytest.param("pid_301_permanent_instead_of_302", r"returned HTTP 301, expected HTTP 302", False, id="pid_301_permanent_instead_of_302"),
        pytest.param("pid_302_wrong_location_tag", r"redirected to .*, expected", False, id="pid_302_wrong_location_tag"),
        pytest.param("pid_302_wrong_location_latest", r"redirected to .*, expected", False, id="pid_302_wrong_location_latest"),
    ],
)
def test_release_publish_verify_published_fails_closed_on_remote_inconsistency(
    tmp_path: Path, case: str, match: str, is_fatal: bool
) -> None:
    """Rules: WP04 (post-publication PID verification), WP06 G07/G09, REL-02 (#16)."""
    rp = _load_release_publish()
    bundle = _make_retained_bundle(tmp_path)
    out_json = tmp_path / "published-verification.json"
    all_assets = [
        (bundle.wheel_name, bundle.wheel_bytes),
        (bundle.sdist_name, bundle.sdist_bytes),
        ("SHA256SUMS.txt", bundle.checksums_bytes),
    ]

    with _mock_release_hub() as hub:
        if case != "pypi_missing_404":
            hub.publish_pypi_file(bundle.version, bundle.wheel_name, bundle.wheel_bytes)
            hub.publish_pypi_file(bundle.version, bundle.sdist_name, bundle.sdist_bytes)

        tag_sha = "9" * 40 if case == "github_tag_ref_wrong_commit" else bundle.commit_sha
        hub.set_tag_ref(bundle.tag, tag_sha, annotated=True)

        if case == "missing_github_release":
            pass
        elif case == "duplicate_github_releases":
            hub.add_github_release(tag=bundle.tag, commit_sha=bundle.commit_sha, body=_traceable_body(bundle), draft=False, assets=all_assets)
            hub.add_github_release(tag=bundle.tag, commit_sha=bundle.commit_sha, body=_traceable_body(bundle), draft=False, assets=all_assets)
        elif case == "github_release_still_draft":
            hub.add_github_release(tag=bundle.tag, commit_sha=bundle.commit_sha, body=_traceable_body(bundle), draft=True, assets=all_assets)
        elif case == "github_release_is_prerelease":
            hub.add_github_release(tag=bundle.tag, commit_sha=bundle.commit_sha, body=_traceable_body(bundle), draft=False, prerelease=True, assets=all_assets)
        elif case == "github_release_missing_asset":
            hub.add_github_release(tag=bundle.tag, commit_sha=bundle.commit_sha, body=_traceable_body(bundle), draft=False, assets=all_assets[:2])
        elif case == "github_release_corrupted_asset":
            hub.add_github_release(
                tag=bundle.tag,
                commit_sha=bundle.commit_sha,
                body=_traceable_body(bundle),
                draft=False,
                assets=[(bundle.wheel_name, b"CORRUPT"), all_assets[1], all_assets[2]],
            )
        elif case == "github_release_body_missing_traceability":
            hub.add_github_release(tag=bundle.tag, commit_sha=bundle.commit_sha, body="No hashes here", draft=False, assets=all_assets)
        else:
            hub.add_github_release(tag=bundle.tag, commit_sha=bundle.commit_sha, body=_traceable_body(bundle), draft=False, assets=all_assets)

        expected_target = f"https://github.com/pedropaulofb/ontouml-directkg/releases/tag/{bundle.tag}"
        if case == "pid_non_302_status_404":
            hub.set_pid_redirect(bundle.tag, status=404)
        elif case == "pid_301_permanent_instead_of_302":
            hub.set_pid_redirect(bundle.tag, status=301, location=expected_target)
        elif case == "pid_302_wrong_location_tag":
            hub.set_pid_redirect(bundle.tag, status=302, location="https://github.com/pedropaulofb/ontouml-directkg/releases/tag/v0.9.0")
        elif case == "pid_302_wrong_location_latest":
            hub.set_pid_redirect(bundle.tag, status=302, location="https://github.com/pedropaulofb/ontouml-directkg/releases/latest")
        else:
            hub.set_pid_redirect(bundle.tag, status=302, location=expected_target)

        expected_exc = rp.FatalMismatchError if is_fatal else rp.ReleaseError
        err = _assert_subcommand_fails(
            [
                "verify-published",
                "--bundle-dir",
                str(bundle.bundle_dir),
                "--tag",
                bundle.tag,
                "--commit-sha",
                bundle.commit_sha,
                "--github-api-url",
                hub.github_api_url,
                "--pypi-base-url",
                hub.pypi_base_url,
                "--pypi-max-attempts",
                "1",
                "--pypi-retry-delay",
                "0",
                "--check-pid",
                "--pid-base-url",
                hub.pid_base_url,
                "--output",
                str(out_json),
            ],
            expected_exc=expected_exc,
            match=match,
        )
        if not is_fatal:
            assert not isinstance(err, rp.FatalMismatchError)
        assert not out_json.exists()
        assert all(r["method"] == "GET" for r in hub.requests)


# ===========================================================================
# 11. End-to-end coordinated fresh publication, recovery & idempotent reruns
# ===========================================================================
@pytest.mark.parametrize(
    "scenario",
    [
        pytest.param("fresh_end_to_end_coordinated_publication_and_idempotent_rerun", id="fresh_end_to_end_coordinated_publication_and_idempotent_rerun"),
        pytest.param("partial_pypi_recovery_then_github_release_and_verify_published", id="partial_pypi_recovery_then_github_release_and_verify_published"),
        pytest.param("pypi_succeeded_github_draft_partial_recovery_and_verify_published", id="pypi_succeeded_github_draft_partial_recovery_and_verify_published"),
    ],
)
def test_release_publish_end_to_end_fresh_and_partial_recovery_scenarios(
    tmp_path: Path, scenario: str
) -> None:
    """Rules: WP06 G02/G03/G05/G07/G08/G09 & recovery steps 2–6, REL-02 (#16)."""
    tag = "v1.0.0"
    version = "1.0.0"
    repo, commit_sha, _ = _make_disposable_git_repo(tmp_path, tag=tag, pyproject_version=version)
    bundle = _make_retained_bundle(tmp_path, tag=tag, commit_sha=commit_sha)
    upload_dir = tmp_path / "pypi-upload"
    plan_json = tmp_path / "pypi-plan.json"
    pypi_ver_json = tmp_path / "pypi-ver.json"
    gh_ver_json = tmp_path / "gh-ver.json"
    pub_ver_json = tmp_path / "pub-ver.json"

    with _mock_release_hub() as hub:
        hub.set_tag_ref(tag, commit_sha, annotated=True)
        hub.set_pid_redirect(
            tag,
            status=302,
            location=f"https://github.com/pedropaulofb/ontouml-directkg/releases/tag/{tag}",
        )
        hub.g03_run_pages = [(200, {"workflow_runs": [_make_g03_run(run_id=9001, commit_sha=commit_sha)]}, {})]
        hub.run_job_pages[9001] = [(200, {"jobs": _make_g03_jobs()}, {})]
        hub.runs_by_id[7001] = (
            200,
            {
                "id": 7001,
                "repository": {"full_name": "pedropaulofb/ontouml-directkg"},
                "path": ".github/workflows/publish-release.yml",
                "head_sha": commit_sha,
                "head_branch": tag,
                "status": "completed",
                "conclusion": "failure",
            },
        )
        hub.run_job_pages[7001] = [
            (200, {"jobs": [{"name": "prepare-and-verify", "status": "completed", "conclusion": "success"}]}, {})
        ]

        # Step A: Source verification (common to fresh and recovery paths).
        assert _run_cli("check-source", "--root", str(repo), "--tag", tag, "--require-main-ancestor").returncode == 0

        if scenario == "fresh_end_to_end_coordinated_publication_and_idempotent_rerun":
            assert _run_cli("check-notes", "--root", str(repo), "--tag", tag).returncode == 0
            assert _run_cli(
                "check-g03", "--commit-sha", commit_sha, "--github-api-url", hub.github_api_url
            ).returncode == 0
            assert _run_cli(
                "verify-retained", "--bundle-dir", str(bundle.bundle_dir), "--tag", tag, "--commit-sha", commit_sha, "--require-notes"
            ).returncode == 0
        elif scenario == "partial_pypi_recovery_then_github_release_and_verify_published":
            # Pre-seed partial PyPI state: wheel already uploaded, sdist missing.
            hub.publish_pypi_file(version, bundle.wheel_name, bundle.wheel_bytes)
            assert _run_cli(
                "check-recovery-run",
                "--tag",
                tag,
                "--commit-sha",
                commit_sha,
                "--artifact-run-id",
                "7001",
                "--github-api-url",
                hub.github_api_url,
            ).returncode == 0
            assert _run_cli(
                "verify-retained", "--bundle-dir", str(bundle.bundle_dir), "--tag", tag, "--commit-sha", commit_sha, "--require-notes"
            ).returncode == 0
        else:  # pypi_succeeded_github_draft_partial_recovery_and_verify_published
            # Pre-seed PyPI complete + GitHub draft release with 1 of 3 matching assets.
            hub.publish_pypi_file(version, bundle.wheel_name, bundle.wheel_bytes)
            hub.publish_pypi_file(version, bundle.sdist_name, bundle.sdist_bytes)
            hub.add_github_release(
                tag=tag,
                commit_sha=commit_sha,
                body=_traceable_body(bundle),
                draft=True,
                assets=[(bundle.wheel_name, bundle.wheel_bytes)],
            )
            assert _run_cli(
                "check-recovery-run",
                "--tag",
                tag,
                "--commit-sha",
                commit_sha,
                "--artifact-run-id",
                "7001",
                "--github-api-url",
                hub.github_api_url,
            ).returncode == 0
            assert _run_cli(
                "verify-retained", "--bundle-dir", str(bundle.bundle_dir), "--tag", tag, "--commit-sha", commit_sha, "--require-notes"
            ).returncode == 0

        # Step B: plan-pypi and simulate OIDC upload of ONLY the staged files.
        assert _run_cli(
            "plan-pypi",
            "--bundle-dir",
            str(bundle.bundle_dir),
            "--tag",
            tag,
            "--commit-sha",
            commit_sha,
            "--verify-tag-ref",
            "--github-api-url",
            hub.github_api_url,
            "--upload-dir",
            str(upload_dir),
            "--pypi-base-url",
            hub.pypi_base_url,
            "--plan-output",
            str(plan_json),
        ).returncode == 0
        plan = json.loads(plan_json.read_text(encoding="utf-8"))
        if scenario == "fresh_end_to_end_coordinated_publication_and_idempotent_rerun":
            assert plan["action"] == "upload"
            assert plan["upload_files"] == sorted([bundle.wheel_name, bundle.sdist_name])
        elif scenario == "partial_pypi_recovery_then_github_release_and_verify_published":
            assert plan["action"] == "resume-partial"
            assert plan["upload_files"] == [bundle.sdist_name]
        else:
            assert plan["action"] == "already-complete"
            assert plan["upload_files"] == []

        for fname in plan["upload_files"]:
            hub.publish_pypi_file(version, fname, (upload_dir / fname).read_bytes())

        # Step C: verify-pypi.
        assert _run_cli(
            "verify-pypi",
            "--bundle-dir",
            str(bundle.bundle_dir),
            "--tag",
            tag,
            "--commit-sha",
            commit_sha,
            "--pypi-base-url",
            hub.pypi_base_url,
            "--max-attempts",
            "1",
            "--retry-delay",
            "0",
            "--output",
            str(pypi_ver_json),
        ).returncode == 0

        # Step D: publish-github-release.
        assert _run_cli(
            "publish-github-release",
            "--bundle-dir",
            str(bundle.bundle_dir),
            "--tag",
            tag,
            "--commit-sha",
            commit_sha,
            "--github-api-url",
            hub.github_api_url,
            "--pypi-base-url",
            hub.pypi_base_url,
            "--pypi-max-attempts",
            "1",
            "--pypi-retry-delay",
            "0",
            "--output",
            str(gh_ver_json),
        ).returncode == 0
        gh_res = json.loads(gh_ver_json.read_text(encoding="utf-8"))
        if scenario == "pypi_succeeded_github_draft_partial_recovery_and_verify_published":
            assert gh_res["action"] == "resumed-partial"
            assert gh_res["uploaded_assets"] == sorted([bundle.sdist_name, "SHA256SUMS.txt"])
        else:
            assert gh_res["action"] == "created"
            assert gh_res["uploaded_assets"] == sorted([bundle.wheel_name, bundle.sdist_name, "SHA256SUMS.txt"])

        # Step E: verify-published --check-pid.
        assert _run_cli(
            "verify-published",
            "--bundle-dir",
            str(bundle.bundle_dir),
            "--tag",
            tag,
            "--commit-sha",
            commit_sha,
            "--github-api-url",
            hub.github_api_url,
            "--pypi-base-url",
            hub.pypi_base_url,
            "--pypi-max-attempts",
            "1",
            "--pypi-retry-delay",
            "0",
            "--check-pid",
            "--pid-base-url",
            hub.pid_base_url,
            "--output",
            str(pub_ver_json),
        ).returncode == 0

        # Step F: Idempotent rerun after completion performs zero uploads and zero GitHub writes.
        hub.requests.clear()
        rerun_plan = tmp_path / "rerun-plan.json"
        rerun_gh = tmp_path / "rerun-gh.json"
        assert _run_cli(
            "plan-pypi",
            "--bundle-dir",
            str(bundle.bundle_dir),
            "--tag",
            tag,
            "--commit-sha",
            commit_sha,
            "--verify-tag-ref",
            "--github-api-url",
            hub.github_api_url,
            "--upload-dir",
            str(upload_dir),
            "--pypi-base-url",
            hub.pypi_base_url,
            "--plan-output",
            str(rerun_plan),
        ).returncode == 0
        assert json.loads(rerun_plan.read_text(encoding="utf-8"))["action"] == "already-complete"
        assert list(upload_dir.iterdir()) == []

        assert _run_cli(
            "publish-github-release",
            "--bundle-dir",
            str(bundle.bundle_dir),
            "--tag",
            tag,
            "--commit-sha",
            commit_sha,
            "--github-api-url",
            hub.github_api_url,
            "--pypi-base-url",
            hub.pypi_base_url,
            "--pypi-max-attempts",
            "1",
            "--pypi-retry-delay",
            "0",
            "--output",
            str(rerun_gh),
        ).returncode == 0
        assert json.loads(rerun_gh.read_text(encoding="utf-8"))["action"] == "already-complete"
        assert all(r["method"] == "GET" for r in hub.requests)


@pytest.mark.parametrize(
    "case",
    [
        pytest.param("release_error_check_source_exits_1", id="release_error_check_source_exits_1"),
        pytest.param("fatal_mismatch_verify_retained_exits_1", id="fatal_mismatch_verify_retained_exits_1"),
    ],
)
def test_release_publish_cli_failure_exits_nonzero_with_diagnostic(tmp_path: Path, case: str) -> None:
    """Rules: WP06 G02/G09 & recovery step 5, REL-02 (#16)."""
    if case == "release_error_check_source_exits_1":
        repo, _, _ = _make_disposable_git_repo(tmp_path, tag="v1.0.0", pyproject_version="1.0.0")
        proc = _run_cli("check-source", "--root", str(repo), "--tag", "v1.0.0rc1")
        assert proc.returncode == 1
        assert "Release step failed:" in proc.stderr
        assert "does not match approved numeric release pattern" in proc.stderr
    else:
        bundle = _make_retained_bundle(tmp_path)
        (bundle.bundle_dir / "dist" / bundle.wheel_name).write_bytes(b"corrupted")
        proc = _run_cli(
            "verify-retained",
            "--bundle-dir",
            str(bundle.bundle_dir),
            "--tag",
            bundle.tag,
            "--commit-sha",
            bundle.commit_sha,
        )
        assert proc.returncode == 1
        assert "Release step failed:" in proc.stderr
        assert "size mismatch" in proc.stderr


# ===========================================================================
# 12. Static workflow contract tests (.github/workflows/publish-release.yml)
# ===========================================================================
def _load_workflow(path: Path) -> tuple[str, dict[str, Any]]:
    raw = path.read_text(encoding="utf-8")
    parsed = yaml.safe_load(raw)
    assert isinstance(parsed, dict)
    return raw, parsed


def test_publish_release_workflow_triggers_authorization_and_isolation_contract() -> None:
    """Rules: Issue #16 (tag-only trigger, OIDC no long-lived secrets, workflow isolation), WP06 G01/G02."""
    raw, wf = _load_workflow(WORKFLOW_PATH)
    triggers = wf.get("on", wf.get(True))
    assert isinstance(triggers, dict)
    assert set(triggers) == {"push", "workflow_dispatch"}

    # Push trigger strictly limited to numeric version tag patterns (no branch/PR triggers).
    assert set(triggers["push"]) == {"tags"}
    assert triggers["push"]["tags"] == ["v[0-9]*.[0-9]*.[0-9]*"]

    # Manual workflow_dispatch defaults to non-publishing verify-only and supports only verify-only/recover.
    inputs = triggers["workflow_dispatch"]["inputs"]
    assert set(inputs) == {"mode", "artifact_run_id"}
    assert inputs["mode"]["type"] == "choice"
    assert inputs["mode"]["required"] is True
    assert inputs["mode"]["default"] == "verify-only"
    assert inputs["mode"]["options"] == ["verify-only", "recover"]
    assert inputs["artifact_run_id"]["required"] is False
    assert inputs["artifact_run_id"]["default"] == ""

    # Deny-by-default top-level permissions, non-cancelling per-ref concurrency, strict bash defaults.
    assert wf["permissions"] == {}
    assert wf["concurrency"]["group"] == "directkg-release-${{ github.ref }}"
    assert wf["concurrency"]["cancel-in-progress"] is False
    assert "-euo pipefail" in wf["defaults"]["run"]["shell"]

    # No long-lived PyPI credentials or tokens anywhere in the workflow.
    for forbidden in ("PYPI_API_TOKEN", "TWINE_PASSWORD", "TWINE_USERNAME", "secrets.PYPI"):
        assert forbidden not in raw

    # Distinct from DKGM vocabulary and documentation workflows.
    assert (REPO_ROOT / ".github" / "workflows" / "publish-vocabulary.yml").is_file()
    assert (REPO_ROOT / ".github" / "workflows" / "docs.yml").is_file()
    assert "publish-vocabulary" not in raw
    assert "zensical" not in raw


def test_publish_release_workflow_jobs_ordering_permissions_oidc_and_artifact_reuse_contract() -> None:
    """Rules: Issue #16 (OIDC, protected environment, artifact reuse, ordering), WP06 G01–G09 & recovery step 6, D89-01 / #89."""
    _, wf = _load_workflow(WORKFLOW_PATH)
    jobs = wf["jobs"]
    assert list(jobs) == [
        "prepare-and-verify",
        "stage-recovery-bundle",
        "publish-pypi",
        "publish-github-release",
        "verify-published-release",
    ]

    prep = jobs["prepare-and-verify"]
    stage = jobs["stage-recovery-bundle"]
    pypi = jobs["publish-pypi"]
    gh_rel = jobs["publish-github-release"]
    verify_pub = jobs["verify-published-release"]

    # Least-privilege per-job permissions.
    assert prep["permissions"] == {"contents": "read", "actions": "read"}
    assert stage["permissions"] == {"contents": "read", "actions": "read"}
    assert pypi["permissions"] == {"contents": "read", "id-token": "write"}
    assert gh_rel["permissions"] == {"contents": "write"}
    assert verify_pub["permissions"] == {"contents": "read"}

    # Strict dependency graph and authorization guards (verify-only never publishes; PyPI before GitHub).
    assert "github.event_name == 'push'" in prep["if"]
    assert "inputs.mode == 'verify-only'" in prep["if"]
    assert stage["if"] == "github.event_name == 'workflow_dispatch' && inputs.mode == 'recover'"

    assert pypi["needs"] == ["prepare-and-verify", "stage-recovery-bundle"]
    assert "!cancelled()" in pypi["if"]
    assert "github.ref_type == 'tag'" in pypi["if"]
    assert "needs.prepare-and-verify.result == 'success'" in pypi["if"]
    assert "inputs.mode == 'recover'" in pypi["if"]
    assert "needs.stage-recovery-bundle.result == 'success'" in pypi["if"]
    assert "verify-only" not in pypi["if"]

    assert gh_rel["needs"] == ["prepare-and-verify", "stage-recovery-bundle", "publish-pypi"]
    assert "github.ref_type == 'tag'" in gh_rel["if"]
    assert "needs.publish-pypi.result == 'success'" in gh_rel["if"]

    assert verify_pub["needs"] == [
        "prepare-and-verify",
        "stage-recovery-bundle",
        "publish-pypi",
        "publish-github-release",
    ]
    assert "github.ref_type == 'tag'" in verify_pub["if"]
    assert "needs.publish-github-release.result == 'success'" in verify_pub["if"]

    # Protected PyPI environment and OIDC Trusted Publishing action configuration.
    assert pypi["environment"]["name"] == "pypi"
    assert "https://pypi.org/project/ontouml-directkg/" in pypi["environment"]["url"]

    pypi_publish_steps = [
        s for s in pypi["steps"] if str(s.get("uses", "")).startswith("pypa/gh-action-pypi-publish@")
    ]
    assert len(pypi_publish_steps) == 1
    pub_step = pypi_publish_steps[0]
    assert pub_step["if"] == "steps.plan.outputs.action != 'already-complete'"
    assert pub_step["with"]["packages-dir"] == "_pypi-upload"
    assert pub_step["with"]["skip-existing"] is False
    assert pub_step["with"]["verify-metadata"] is True
    assert pub_step["with"]["attestations"] is True
    assert "password" not in pub_step["with"]
    assert "user" not in pub_step["with"]

    # Single build in prepare-and-verify with strict gate ordering, clean-tree check, and 90-day retention.
    def _step_index(job_dict: dict[str, Any], needle: str) -> int:
        for idx, step in enumerate(job_dict["steps"]):
            blob = f"{step.get('uses', '')}\n{step.get('run', '')}"
            if needle in blob:
                return idx
        raise AssertionError(f"Expected step containing {needle!r}")

    prep_order = [
        _step_index(prep, 'test "$REF_TYPE" = "tag"'),
        _step_index(prep, "scripts/release_publish.py check-source"),
        _step_index(prep, "scripts/release_publish.py fetch-routes"),
        _step_index(prep, "scripts/release_metadata.py validate"),
        _step_index(prep, "scripts/release_publish.py check-notes"),
        _step_index(prep, "scripts/release_publish.py check-g03"),
        _step_index(prep, "scripts/release_verify.py"),
        _step_index(prep, "actions/upload-artifact@"),
    ]
    assert prep_order == sorted(prep_order)
    prep_runs = "\n".join(s.get("run", "") for s in prep["steps"])
    assert "--tagged" in prep_runs
    assert "git status --porcelain --untracked-files=normal" in prep_runs
    prep_uploads = [s for s in prep["steps"] if str(s.get("uses", "")).startswith("actions/upload-artifact@")]
    assert len(prep_uploads) == 1
    assert prep_uploads[0]["with"]["if-no-files-found"] == "error"
    assert prep_uploads[0]["with"]["retention-days"] == 90

    # Recovery path NEVER rebuilds; enforces tag/run-id guard, verifies prior run, downloads, verifies retained, re-stages.
    stage_order = [
        _step_index(stage, 'ARTIFACT_RUN_ID'),
        _step_index(stage, "scripts/release_publish.py check-recovery-run"),
        _step_index(stage, "actions/download-artifact@"),
        _step_index(stage, "scripts/release_publish.py verify-retained"),
        _step_index(stage, "actions/upload-artifact@"),
    ]
    assert stage_order == sorted(stage_order)
    stage_runs = "\n".join(s.get("run", "") for s in stage["steps"])
    assert "release_verify.py" not in stage_runs
    assert "python -m build" not in stage_runs
    stage_downloads = [s for s in stage["steps"] if str(s.get("uses", "")).startswith("actions/download-artifact@")]
    assert len(stage_downloads) == 1
    assert stage_downloads[0]["with"]["run-id"] == "${{ inputs.artifact_run_id }}"

    # publish-pypi enforces plan -> OIDC upload -> live verify ordering.
    pypi_order = [
        _step_index(pypi, "scripts/release_publish.py plan-pypi"),
        _step_index(pypi, "pypa/gh-action-pypi-publish@"),
        _step_index(pypi, "scripts/release_publish.py verify-pypi"),
    ]
    assert pypi_order == sorted(pypi_order)

    # Downstream jobs use triggering-event checkout (no output-derived ref), preserve isolation/credentials,
    # verify HEAD, and reuse downloaded bundle without rebuilding (D89-01 / #89).
    for job_name, job in (("publish-pypi", pypi), ("publish-github-release", gh_rel), ("verify-published-release", verify_pub)):
        checkouts = [s for s in job["steps"] if str(s.get("uses", "")).startswith("actions/checkout@")]
        assert len(checkouts) == 1, job_name
        checkout_with = checkouts[0].get("with", {})
        assert "ref" not in checkout_with, job_name
        assert checkout_with.get("persist-credentials") is False, job_name
        if job_name == "publish-pypi":
            assert checkout_with.get("path") == "_source", job_name
        else:
            assert "path" not in checkout_with, job_name
        job_runs = "\n".join(s.get("run", "") for s in job["steps"])
        assert "rev-parse" in job_runs and "HEAD" in job_runs, job_name
        assert "release_verify.py" not in job_runs, job_name
        downloads = [s for s in job["steps"] if str(s.get("uses", "")).startswith("actions/download-artifact@")]
        assert len(downloads) == 1, job_name

    # Post-publish clean-venv live PyPI installation verification.
    verify_runs = "\n".join(s.get("run", "") for s in verify_pub["steps"])
    assert "unset PYTHONPATH" in verify_runs
    assert 'ontouml-directkg==${RELEASE_VERSION}' in verify_runs
    assert "-m pip check" in verify_runs
    assert "--version" in verify_runs


def test_publish_release_workflow_pinned_actions_and_cli_integration_contract() -> None:
    """Rules: Issue #16 (pinned actions, isolated release tooling CLI integration), WP06 G03/G06/G09."""
    rp = _load_release_publish()
    _, wf = _load_workflow(WORKFLOW_PATH)
    jobs = wf["jobs"]

    sha_pin_re = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+@[0-9a-f]{40}$")
    invoked_subcommands: set[str] = set()
    parser = rp.build_parser()

    var_substitutions = {
        "$RELEASE_TAG": "v1.0.0",
        "$COMMIT_SHA": "a" * 40,
        "$REPO": "pedropaulofb/ontouml-directkg",
        "$ARTIFACT_RUN_ID": "123456",
        "$RUNNER_TEMP": "/tmp/runner-temp",
        "$GITHUB_OUTPUT": "/tmp/github-output",
        "$GITHUB_WORKSPACE": "/tmp/workspace",
        "$WORKFLOW_RUN_URL": "https://github.com/pedropaulofb/ontouml-directkg/actions/runs/999",
    }

    metadata_invocations: list[str] = []

    for job_name, job in jobs.items():
        assert isinstance(job.get("timeout-minutes"), int) and job["timeout-minutes"] > 0, job_name
        for step in job["steps"]:
            uses = step.get("uses")
            if uses is not None:
                assert sha_pin_re.fullmatch(uses), f"Unpinned action in {job_name}: {uses!r}"
                if uses.startswith("actions/checkout@"):
                    assert step.get("with", {}).get("persist-credentials") is False, job_name
                if uses.startswith("actions/setup-python@"):
                    assert step["with"]["python-version"] == "3.12", job_name
                    assert "cache" not in step["with"], job_name
                    assert "cache-dependency-path" not in step["with"], job_name

            run_block = step.get("run")
            if not run_block:
                continue
            joined = re.sub(r"\\\n\s*", " ", run_block)
            for line in joined.splitlines():
                stripped = line.strip()
                m = re.match(r"^python\s+(?:_source/)?scripts/release_publish\.py\s+(.+)$", stripped)
                if m:
                    arg_str = m.group(1)
                    for var, val in var_substitutions.items():
                        arg_str = arg_str.replace(var, val)
                    tokens = shlex.split(arg_str)
                    parsed = parser.parse_args(tokens)
                    invoked_subcommands.add(parsed.command)
                if "scripts/release_metadata.py" in stripped:
                    metadata_invocations.append(stripped)

    # Every one of the 10 release_publish.py subcommands must be wired and parse cleanly.
    expected_subcommands = {
        "check-source",
        "check-notes",
        "verify-retained",
        "fetch-routes",
        "check-g03",
        "check-recovery-run",
        "plan-pypi",
        "verify-pypi",
        "publish-github-release",
        "verify-published",
    }
    assert invoked_subcommands == expected_subcommands

    # release_metadata.py must only be invoked read-only (validate --tagged), never sync.
    assert len(metadata_invocations) == 1
    assert "scripts/release_metadata.py validate" in metadata_invocations[0]
    assert "--tagged" in metadata_invocations[0]
    assert " sync " not in f" {metadata_invocations[0]} "

    # Cross-check G03 required jobs and steps against live .github/workflows/test-compatibility.yml.
    _, compat_wf = _load_workflow(COMPAT_WORKFLOW_PATH)
    compat_job = compat_wf["jobs"]["pytest"]
    matrix = compat_job["strategy"]["matrix"]
    expected_jobs = {
        f"Python {py} on {os_name}"
        for os_name in matrix["os"]
        for py in matrix["python-version"]
    }
    assert rp.REQUIRED_G03_JOBS == expected_jobs
    compat_step_names = {s["name"] for s in compat_job["steps"] if "name" in s}
    assert rp.REQUIRED_G03_STEPS.issubset(compat_step_names)


# ===========================================================================
# 13. D89-01 release workflow security & provenance regressions (WP2 / #89)
# ===========================================================================
_D89_INITIAL_JOBS = ("prepare-and-verify", "stage-recovery-bundle")
_D89_DOWNSTREAM_JOBS = ("publish-pypi", "publish-github-release", "verify-published-release")
_D89_DOWNSTREAM_UPLOAD_PREFIX = {
    "publish-pypi": "pypi-verification-",
    "publish-github-release": "github-release-verification-",
    "verify-published-release": "published-verification-",
}
_D89_PRODUCER_OUTPUT_FIELDS = ("tag", "version", "commit_sha", "artifact_name")
_D89_PRODUCER_FAILURE_CASES = (
    "producer_commit_sha_missing",
    "producer_commit_sha_malformed_short",
    "producer_commit_sha_malformed_ref_syntax",
    "producer_commit_sha_shell_injection",
    "producer_commit_sha_mismatches_head",
    "producer_tag_missing",
    "producer_tag_mismatches_event_tag",
    "producer_version_missing",
    "producer_version_mismatches_tag",
    "producer_version_has_v_prefix",
    "producer_artifact_name_missing",
    "producer_artifact_name_mismatches_tag",
    "neither_producer_succeeded",
    "producer_failed_with_stale_outputs",
    "both_producers_succeeded_ambiguous",
    "mixed_producer_missing_artifact_filled_by_other",
    "mixed_producer_missing_sha_filled_by_other",
    "mixed_producer_missing_tag_filled_by_other",
    "mixed_producer_missing_version_filled_by_other",
)
_D89_CANONICAL_REPO = "pedropaulofb/ontouml-directkg"
_D89_DEFAULT_TAG = "v1.0.0"
_D89_DEFAULT_VERSION = "1.0.0"


def _non_comment_shell_text(run_text: str) -> str:
    return "\n".join(line for line in run_text.splitlines() if not line.lstrip().startswith("#"))


def _gha_str(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        if value != value:
            return "NaN"
        if value.is_integer():
            return str(int(value))
    return str(value)


def _gha_to_number(value: Any) -> float:
    if value is None or value is False:
        return 0.0
    if value is True:
        return 1.0
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return 0.0
        try:
            return float(stripped)
        except ValueError:
            return float("nan")
    return float("nan")


def _gha_truthy(value: Any) -> bool:
    if value is None or value is False:
        return False
    if isinstance(value, (int, float)):
        return value != 0 and value == value
    if isinstance(value, str):
        return value != ""
    return True


def _gha_eq(left: Any, right: Any) -> bool:
    if left is None and right is None:
        return True
    if isinstance(left, bool) and isinstance(right, bool):
        return left == right
    if isinstance(left, str) and isinstance(right, str):
        return left.lower() == right.lower()
    if (left is None and isinstance(right, str)) or (right is None and isinstance(left, str)):
        return _gha_str(left).lower() == _gha_str(right).lower()
    if type(left) is type(right):
        return left == right
    ln = _gha_to_number(left)
    rn = _gha_to_number(right)
    if ln != ln or rn != rn:
        return False
    return ln == rn


def _gha_cmp(left: Any, right: Any, op: str) -> bool:
    if op == "==":
        return _gha_eq(left, right)
    if op == "!=":
        return not _gha_eq(left, right)
    ln = _gha_to_number(left)
    rn = _gha_to_number(right)
    if ln != ln or rn != rn:
        return False
    if op == "<":
        return ln < rn
    if op == "<=":
        return ln <= rn
    if op == ">":
        return ln > rn
    if op == ">=":
        return ln >= rn
    raise AssertionError(f"Unsupported GHA comparison operator: {op!r}")


def _gha_ci_get(container: Any, key: Any) -> Any:
    if isinstance(container, dict):
        target = _gha_str(key).lower()
        for k, v in container.items():
            if str(k).lower() == target:
                return v
        return None
    if isinstance(container, list):
        try:
            idx = int(_gha_to_number(key))
        except (ValueError, TypeError):
            return None
        if 0 <= idx < len(container):
            return container[idx]
    return None


def _gha_tokenize(expr: str) -> list[tuple[str, Any]]:
    tokens: list[tuple[str, Any]] = []
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
            continue
        two = expr[i : i + 2]
        if two in {"&&", "||", "==", "!=", "<=", ">="}:
            tokens.append(("OP", two))
            i += 2
            continue
        if ch in {"(", ")", "[", "]", ".", ",", "!", "<", ">"}:
            tokens.append(("SYM", ch))
            i += 1
            continue
        if ch == "'":
            i += 1
            chars: list[str] = []
            while i < n:
                if expr[i] == "'":
                    if i + 1 < n and expr[i + 1] == "'":
                        chars.append("'")
                        i += 2
                        continue
                    i += 1
                    break
                chars.append(expr[i])
                i += 1
            else:
                raise AssertionError(f"Unterminated string literal in GHA expression: {expr!r}")
            tokens.append(("STR", "".join(chars)))
            continue
        if ch.isdigit() or (ch == "-" and i + 1 < n and expr[i + 1].isdigit()):
            start = i
            if ch == "-":
                i += 1
            while i < n and expr[i].isdigit():
                i += 1
            if i < n and expr[i] == ".":
                i += 1
                while i < n and expr[i].isdigit():
                    i += 1
                tokens.append(("NUM", float(expr[start:i])))
            else:
                tokens.append(("NUM", int(expr[start:i])))
            continue
        if ch.isalpha() or ch == "_":
            start = i
            while i < n and (expr[i].isalnum() or expr[i] in {"_", "-"}):
                i += 1
            word = expr[start:i]
            lower = word.lower()
            if lower == "true":
                tokens.append(("BOOL", True))
            elif lower == "false":
                tokens.append(("BOOL", False))
            elif lower == "null":
                tokens.append(("NULL", None))
            else:
                tokens.append(("IDENT", word))
            continue
        raise AssertionError(f"Unexpected character {ch!r} in GHA expression: {expr!r}")
    return tokens


class _GhaExprParser:
    """Minimal deterministic evaluator for GitHub Actions expressions used in release workflows."""

    def __init__(self, expr: str, ctx: dict[str, Any]) -> None:
        self._expr = expr
        self._tokens = _gha_tokenize(expr)
        self._pos = 0
        self._ctx = ctx

    def _peek(self) -> tuple[str, Any] | None:
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return None

    def _next(self) -> tuple[str, Any]:
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    def _match(self, kind: str, value: Any = None) -> bool:
        tok = self._peek()
        if tok is None or tok[0] != kind:
            return False
        if value is not None and tok[1] != value:
            return False
        self._pos += 1
        return True

    def parse(self) -> Any:
        if not self._tokens:
            return None
        val = self._parse_or(active=True)
        if self._pos != len(self._tokens):
            raise AssertionError(
                f"Trailing tokens in GHA expression {self._expr!r}: {self._tokens[self._pos:]!r}"
            )
        return val

    def _parse_or(self, *, active: bool) -> Any:
        val = self._parse_and(active=active)
        while self._match("OP", "||"):
            rhs_active = active and not _gha_truthy(val)
            rhs = self._parse_and(active=rhs_active)
            if rhs_active:
                val = rhs
        return val

    def _parse_and(self, *, active: bool) -> Any:
        val = self._parse_eq(active=active)
        while self._match("OP", "&&"):
            rhs_active = active and _gha_truthy(val)
            rhs = self._parse_eq(active=rhs_active)
            if rhs_active:
                val = rhs
        return val

    def _parse_eq(self, *, active: bool) -> Any:
        val = self._parse_rel(active=active)
        while True:
            tok = self._peek()
            if tok and tok[0] == "OP" and tok[1] in {"==", "!="}:
                op = self._next()[1]
                rhs = self._parse_rel(active=active)
                if active:
                    val = _gha_cmp(val, rhs, op)
            else:
                break
        return val

    def _parse_rel(self, *, active: bool) -> Any:
        val = self._parse_unary(active=active)
        while True:
            tok = self._peek()
            if tok and ((tok[0] == "OP" and tok[1] in {"<=", ">="}) or (tok[0] == "SYM" and tok[1] in {"<", ">"})):
                op = self._next()[1]
                rhs = self._parse_unary(active=active)
                if active:
                    val = _gha_cmp(val, rhs, op)
            else:
                break
        return val

    def _parse_unary(self, *, active: bool) -> Any:
        if self._match("SYM", "!"):
            inner = self._parse_unary(active=active)
            return (not _gha_truthy(inner)) if active else False
        return self._parse_postfix(active=active)

    def _parse_postfix(self, *, active: bool) -> Any:
        tok = self._peek()
        if tok is None:
            raise AssertionError(f"Unexpected end of GHA expression: {self._expr!r}")
        if tok[0] == "SYM" and tok[1] == "(":
            self._next()
            val = self._parse_or(active=active)
            assert self._match("SYM", ")"), f"Missing ')' in GHA expression: {self._expr!r}"
        elif tok[0] in {"STR", "NUM", "BOOL", "NULL"}:
            val = self._next()[1]
        elif tok[0] == "IDENT":
            ident = self._next()[1]
            if self._match("SYM", "("):
                args: list[Any] = []
                if not self._match("SYM", ")"):
                    while True:
                        args.append(self._parse_or(active=active))
                        if self._match("SYM", ","):
                            continue
                        assert self._match("SYM", ")"), f"Missing ')' in call {ident}(): {self._expr!r}"
                        break
                val = self._call_func(ident, args) if active else None
            else:
                val = _gha_ci_get(self._ctx, ident) if active else None
        else:
            raise AssertionError(f"Unexpected token {tok!r} in GHA expression: {self._expr!r}")

        while True:
            if self._match("SYM", "."):
                prop = self._next()
                assert prop[0] == "IDENT", f"Expected property name after '.' in {self._expr!r}"
                if active:
                    val = _gha_ci_get(val, prop[1])
            elif self._match("SYM", "["):
                key = self._parse_or(active=active)
                assert self._match("SYM", "]"), f"Missing ']' in GHA expression: {self._expr!r}"
                if active:
                    val = _gha_ci_get(val, key)
            else:
                break
        return val

    def _call_func(self, name: str, args: list[Any]) -> Any:
        fn = name.lower()
        if fn == "cancelled":
            return bool(self._ctx.get("_cancelled", False))
        if fn == "success":
            return not bool(self._ctx.get("_failed_or_cancelled", False))
        if fn == "always":
            return True
        if fn == "failure":
            return bool(self._ctx.get("_failed", False))
        if fn == "tojson":
            return json.dumps(args[0], indent=2)
        if fn == "fromjson":
            return json.loads(_gha_str(args[0]))
        if fn == "startswith":
            return _gha_str(args[0]).lower().startswith(_gha_str(args[1]).lower())
        if fn == "endswith":
            return _gha_str(args[0]).lower().endswith(_gha_str(args[1]).lower())
        if fn == "contains":
            container, item = args[0], args[1]
            if isinstance(container, list):
                return any(_gha_eq(elem, item) for elem in container)
            return _gha_str(item).lower() in _gha_str(container).lower()
        if fn == "format":
            template = _gha_str(args[0])
            rest = args[1:]
            out: list[str] = []
            idx = 0
            while idx < len(template):
                ch = template[idx]
                if ch == "{" and idx + 1 < len(template) and template[idx + 1] == "{":
                    out.append("{")
                    idx += 2
                    continue
                if ch == "}" and idx + 1 < len(template) and template[idx + 1] == "}":
                    out.append("}")
                    idx += 2
                    continue
                if ch == "{":
                    end = template.find("}", idx + 1)
                    if end != -1 and template[idx + 1 : end].isdigit():
                        out.append(_gha_str(rest[int(template[idx + 1 : end])]))
                        idx = end + 1
                        continue
                out.append(ch)
                idx += 1
            return "".join(out)
        if fn == "join":
            sep = _gha_str(args[1]) if len(args) > 1 else ","
            val = args[0]
            if isinstance(val, list):
                return sep.join(_gha_str(x) for x in val)
            return _gha_str(val)
        raise AssertionError(f"Unsupported GHA function {name!r} in expression: {self._expr!r}")


def _eval_gha_expr(expr: str, ctx: dict[str, Any]) -> Any:
    return _GhaExprParser(expr, ctx).parse()


def _find_gha_expr_spans(text: str) -> list[tuple[int, int, str]]:
    spans: list[tuple[int, int, str]] = []
    i = 0
    n = len(text)
    while i < n:
        start = text.find("${{", i)
        if start == -1:
            break
        j = start + 3
        in_str = False
        while j < n:
            if in_str:
                if text[j] == "'":
                    if j + 1 < n and text[j + 1] == "'":
                        j += 2
                        continue
                    in_str = False
                j += 1
            else:
                if text[j] == "'":
                    in_str = True
                    j += 1
                elif text[j : j + 2] == "}}":
                    spans.append((start, j + 2, text[start + 3 : j]))
                    i = j + 2
                    break
                else:
                    j += 1
        else:
            raise AssertionError(f"Unterminated '${{{{' expression in template: {text!r}")
    return spans


def _render_gha_template(value: Any, ctx: dict[str, Any]) -> Any:
    if not isinstance(value, str):
        return value
    spans = _find_gha_expr_spans(value)
    if not spans:
        return value
    if len(spans) == 1 and value[: spans[0][0]].strip() == "" and value[spans[0][1] :].strip() == "":
        return _eval_gha_expr(spans[0][2], ctx)
    parts: list[str] = []
    cursor = 0
    for start, end, inner in spans:
        parts.append(value[cursor:start])
        parts.append(_gha_str(_eval_gha_expr(inner, ctx)))
        cursor = end
    parts.append(value[cursor:])
    return "".join(parts)


def _eval_job_if(job: dict[str, Any], ctx: dict[str, Any]) -> bool:
    cond = job.get("if")
    if cond is None:
        return True
    cond_str = str(cond)
    spans = _find_gha_expr_spans(cond_str)
    if spans:
        return _gha_truthy(_render_gha_template(cond_str, ctx))
    return _gha_truthy(_eval_gha_expr(cond_str, ctx))


def _parse_github_output(path: Path) -> dict[str, str]:
    outputs: dict[str, str] = {}
    if not path.is_file():
        return outputs
    lines = path.read_text(encoding="utf-8").splitlines()
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        if not line:
            idx += 1
            continue
        if "<<" in line:
            eq_pos = line.find("=")
            hd_pos = line.find("<<")
            if eq_pos == -1 or hd_pos < eq_pos:
                key, delim = line.split("<<", 1)
                idx += 1
                buf: list[str] = []
                while idx < len(lines) and lines[idx] != delim:
                    buf.append(lines[idx])
                    idx += 1
                outputs[key] = "\n".join(buf)
                idx += 1
                continue
        if "=" in line:
            key, val = line.split("=", 1)
            outputs[key] = val
        idx += 1
    return outputs


def _run_workflow_pre_setup_steps(
    job_name: str,
    *,
    ctx: dict[str, Any],
    workspace_dir: Path,
    tmp_path: Path,
) -> tuple[subprocess.CompletedProcess[str], dict[str, Any]]:
    """Execute every workflow run step strictly before actions/setup-python@ using exact runner shell flags."""
    bash_bin = shutil.which("bash")
    git_bin = shutil.which("git")
    assert bash_bin is not None, "bash is required to execute release workflow pre-setup steps"
    assert git_bin is not None, "git is required to execute release workflow pre-setup steps"

    _, wf = _load_workflow(WORKFLOW_PATH)
    job = wf["jobs"][job_name]
    steps = job["steps"]
    setup_indices = [
        i for i, s in enumerate(steps) if str(s.get("uses", "")).startswith("actions/setup-python@")
    ]
    assert len(setup_indices) == 1, f"{job_name}: expected exactly one actions/setup-python@ step"
    setup_idx = setup_indices[0]

    runner_temp = tmp_path / "runner-temp"
    runner_temp.mkdir(parents=True, exist_ok=True)
    fake_home = tmp_path / "fake-home"
    fake_home.mkdir(parents=True, exist_ok=True)
    summary_file = tmp_path / "github-step-summary.md"
    summary_file.write_text("", encoding="utf-8")

    local_ctx: dict[str, Any] = {
        **ctx,
        "steps": dict(ctx.get("steps", {})),
        "runner": {
            "temp": str(runner_temp),
            "os": "Linux",
            "arch": "X64",
            **ctx.get("runner", {}),
        },
    }
    gh = local_ctx.get("github", {})
    base_env: dict[str, str] = {
        "PATH": os.environ.get("PATH", ""),
        "HOME": str(fake_home),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_TERMINAL_PROMPT": "0",
        "PYTHONDONTWRITEBYTECODE": "1",
        "GITHUB_EVENT_NAME": _gha_str(gh.get("event_name")),
        "GITHUB_REF_TYPE": _gha_str(gh.get("ref_type")),
        "GITHUB_REF_NAME": _gha_str(gh.get("ref_name")),
        "GITHUB_REF": _gha_str(gh.get("ref")),
        "GITHUB_SHA": _gha_str(gh.get("sha")),
        "GITHUB_REPOSITORY": _gha_str(gh.get("repository")),
        "GITHUB_SERVER_URL": _gha_str(gh.get("server_url", "https://github.com")),
        "GITHUB_RUN_ID": _gha_str(gh.get("run_id", "1")),
        "GITHUB_WORKSPACE": str(workspace_dir),
        "RUNNER_TEMP": str(runner_temp),
        "GITHUB_STEP_SUMMARY": str(summary_file),
    }

    last_proc: subprocess.CompletedProcess[str] | None = None
    accumulated_github_env: dict[str, str] = {}
    for idx, step in enumerate(steps[:setup_idx]):
        uses = step.get("uses")
        if uses is not None:
            assert str(uses).startswith("actions/checkout@"), (
                f"{job_name}: unexpected action before setup-python: {uses!r}"
            )
            continue
        if "if" in step and not _eval_job_if(step, local_ctx):
            continue
        run_block = step.get("run")
        if not run_block:
            continue
        step_shell = step.get("shell")
        if step_shell is not None:
            assert "bash" in str(step_shell), (
                f"{job_name}: unsupported pre-setup shell override {step_shell!r}"
            )

        step_output = tmp_path / f"github-output-{job_name}-{idx}.txt"
        step_output.write_text("", encoding="utf-8")
        step_env_file = tmp_path / f"github-env-{job_name}-{idx}.txt"
        step_env_file.write_text("", encoding="utf-8")

        step_env = dict(base_env)
        step_env.update(accumulated_github_env)
        step_env["GITHUB_OUTPUT"] = str(step_output)
        step_env["GITHUB_ENV"] = str(step_env_file)
        for env_src in (wf.get("env"), job.get("env"), step.get("env")):
            if isinstance(env_src, dict):
                for k, v in env_src.items():
                    step_env[str(k)] = _gha_str(_render_gha_template(v, local_ctx))

        workdir_raw = (
            step.get("working-directory")
            or job.get("defaults", {}).get("run", {}).get("working-directory")
            or wf.get("defaults", {}).get("run", {}).get("working-directory")
        )
        if workdir_raw:
            wd = Path(_gha_str(_render_gha_template(workdir_raw, local_ctx)))
            cwd = wd if wd.is_absolute() else (workspace_dir / wd)
        else:
            cwd = workspace_dir

        script_file = tmp_path / f"step-{job_name}-{idx}.sh"
        script_file.write_text(run_block, encoding="utf-8")
        proc = subprocess.run(
            [bash_bin, "--noprofile", "--norc", "-euo", "pipefail", str(script_file)],
            cwd=cwd,
            env=step_env,
            capture_output=True,
            text=True,
            check=False,
        )
        last_proc = proc
        if proc.returncode != 0:
            return proc, local_ctx
        step_id = step.get("id")
        if step_id:
            local_ctx["steps"][step_id] = {"outputs": _parse_github_output(step_output)}
        accumulated_github_env.update(_parse_github_output(step_env_file))

    assert last_proc is not None, f"{job_name}: expected at least one run step before actions/setup-python@"
    return last_proc, local_ctx


@dataclass
class _OriginCheckoutFixture:
    workspace_dir: Path
    checkout_dir: Path
    origin_dir: Path
    commit_sha: str
    tag_object_sha: str | None
    other_commit_sha: str
    main_head_sha: str


def _make_origin_and_checkout(
    tmp_path: Path,
    *,
    tag: str = _D89_DEFAULT_TAG,
    annotated: bool = True,
    create_tag: bool = True,
    extra_main_commit_after_tag: bool = False,
    tag_on_side_branch: bool = False,
    shallow: bool = False,
    checkout_subdir: str | None = None,
) -> _OriginCheckoutFixture:
    """Create an offline bare origin + working checkout fixture with at least two commits."""
    origin_dir = tmp_path / "origin.git"
    seed_dir = tmp_path / "seed"
    workspace_dir = tmp_path / "workspace"
    workspace_dir.mkdir(parents=True, exist_ok=True)
    checkout_dir = workspace_dir / checkout_subdir if checkout_subdir else workspace_dir

    origin_dir.mkdir(parents=True, exist_ok=True)
    _git(origin_dir, "init", "--bare", "-b", "main")

    seed_dir.mkdir(parents=True, exist_ok=True)
    _git(seed_dir, "init", "-b", "main")
    _git(seed_dir, "config", "user.name", "DirectKG Test")
    _git(seed_dir, "config", "user.email", "directkg-test@example.invalid")
    _git(seed_dir, "remote", "add", "origin", origin_dir.as_uri())

    version = tag[1:] if tag.startswith("v") else "1.0.0"
    (seed_dir / "README.md").write_text("# DirectKG test fixture\n", encoding="utf-8")
    _git(seed_dir, "add", "README.md")
    _git(seed_dir, "commit", "-m", "Base commit")
    base_commit = _git(seed_dir, "rev-parse", "HEAD")

    (seed_dir / "pyproject.toml").write_text(
        f'[project]\nname = "ontouml-directkg"\nversion = "{version}"\n',
        encoding="utf-8",
    )
    _git(seed_dir, "add", "pyproject.toml")
    _git(seed_dir, "commit", "-m", f"Release candidate {tag}")
    main_release_commit = _git(seed_dir, "rev-parse", "HEAD")
    _git(seed_dir, "push", "origin", "main")
    main_head_sha = main_release_commit

    tag_object_sha: str | None = None
    if tag_on_side_branch:
        _git(seed_dir, "checkout", "-b", "side-branch", base_commit)
        (seed_dir / "side.txt").write_text("Unmerged side commit\n", encoding="utf-8")
        _git(seed_dir, "add", "side.txt")
        _git(seed_dir, "commit", "-m", "Side branch commit")
        target_commit = _git(seed_dir, "rev-parse", "HEAD")
        other_commit_sha = main_release_commit
    else:
        target_commit = main_release_commit
        other_commit_sha = base_commit

    if create_tag:
        if annotated:
            _git(seed_dir, "tag", "-a", tag, target_commit, "-m", f"Release {tag}")
        else:
            _git(seed_dir, "tag", tag, target_commit)
        tag_object_sha = _git(seed_dir, "rev-parse", f"refs/tags/{tag}")
        _git(seed_dir, "push", "origin", f"refs/tags/{tag}")

    if extra_main_commit_after_tag and not tag_on_side_branch:
        _git(seed_dir, "checkout", "main")
        (seed_dir / "POST_TAG.md").write_text("Post-tag advancement on main\n", encoding="utf-8")
        _git(seed_dir, "add", "POST_TAG.md")
        _git(seed_dir, "commit", "-m", "Post-tag commit on main")
        main_head_sha = _git(seed_dir, "rev-parse", "HEAD")
        _git(seed_dir, "push", "origin", "main")

    if shallow:
        checkout_dir.parent.mkdir(parents=True, exist_ok=True)
        clone_cmd = ["git", "clone", "--depth=1", "--no-tags", "--branch", "main", origin_dir.as_uri(), str(checkout_dir)]
        proc = subprocess.run(clone_cmd, capture_output=True, text=True, check=False)
        assert proc.returncode == 0, f"shallow clone failed: {proc.stderr}"
        if create_tag:
            _git(checkout_dir, "fetch", "--depth=1", "origin", f"refs/tags/{tag}:refs/tags/{tag}")
        else:
            _git(checkout_dir, "fetch", "--depth=1", "origin", target_commit)
        _git(checkout_dir, "checkout", "--detach", target_commit)
        _git(checkout_dir, "branch", "-D", "main")
        assert _git(checkout_dir, "rev-parse", "--is-shallow-repository") == "true"
    else:
        checkout_dir.parent.mkdir(parents=True, exist_ok=True)
        clone_cmd = ["git", "clone", "--no-tags", "--branch", "main", origin_dir.as_uri(), str(checkout_dir)]
        proc = subprocess.run(clone_cmd, capture_output=True, text=True, check=False)
        assert proc.returncode == 0, f"clone failed: {proc.stderr}"
        if create_tag:
            _git(checkout_dir, "fetch", "origin", f"refs/tags/{tag}:refs/tags/{tag}")
        elif tag_on_side_branch:
            _git(checkout_dir, "fetch", "origin", target_commit)
        _git(checkout_dir, "checkout", "--detach", target_commit)
        _git(checkout_dir, "branch", "-D", "main")

    _git(checkout_dir, "config", "user.name", "DirectKG Test")
    _git(checkout_dir, "config", "user.email", "directkg-test@example.invalid")
    assert _git(checkout_dir, "status", "--porcelain", "--untracked-files=all") == ""
    assert _git(checkout_dir, "rev-parse", "HEAD") == target_commit

    return _OriginCheckoutFixture(
        workspace_dir=workspace_dir,
        checkout_dir=checkout_dir,
        origin_dir=origin_dir,
        commit_sha=target_commit,
        tag_object_sha=tag_object_sha,
        other_commit_sha=other_commit_sha,
        main_head_sha=main_head_sha,
    )


def _make_initial_job_ctx(
    *,
    event_name: str = "push",
    ref_type: str = "tag",
    ref_name: str = _D89_DEFAULT_TAG,
    sha: str,
    mode: str = "",
    artifact_run_id: str = "",
) -> dict[str, Any]:
    ref_prefix = "refs/tags/" if ref_type == "tag" else "refs/heads/"
    return {
        "github": {
            "event_name": event_name,
            "ref_type": ref_type,
            "ref_name": ref_name,
            "ref": f"{ref_prefix}{ref_name}",
            "sha": sha,
            "repository": _D89_CANONICAL_REPO,
            "server_url": "https://github.com",
            "run_id": "424242",
        },
        "inputs": {
            "mode": mode,
            "artifact_run_id": artifact_run_id,
        },
        "needs": {},
        "steps": {},
    }


def _make_producer_outputs(
    *,
    tag: str = _D89_DEFAULT_TAG,
    version: str = _D89_DEFAULT_VERSION,
    commit_sha: str,
    artifact_name: str | None = None,
) -> dict[str, str]:
    return {
        "tag": tag,
        "version": version,
        "commit_sha": commit_sha,
        "artifact_name": f"release-bundle-{tag}" if artifact_name is None else artifact_name,
    }


def _make_downstream_job_ctx(
    *,
    event_name: str,
    mode: str,
    ref_type: str = "tag",
    ref_name: str = _D89_DEFAULT_TAG,
    sha: str,
    prep_result: str | None = None,
    prep_outputs: dict[str, str] | None = None,
    stage_result: str | None = None,
    stage_outputs: dict[str, str] | None = None,
    pypi_result: str = "success",
    gh_rel_result: str = "success",
) -> dict[str, Any]:
    if prep_result is None:
        prep_result = "success" if event_name == "push" else "skipped"
    if stage_result is None:
        stage_result = "success" if (event_name == "workflow_dispatch" and mode == "recover") else "skipped"
    if prep_outputs is None:
        prep_outputs = _make_producer_outputs(commit_sha=sha) if prep_result == "success" else {}
    if stage_outputs is None:
        stage_outputs = _make_producer_outputs(commit_sha=sha) if stage_result == "success" else {}

    ref_prefix = "refs/tags/" if ref_type == "tag" else "refs/heads/"
    return {
        "github": {
            "event_name": event_name,
            "ref_type": ref_type,
            "ref_name": ref_name,
            "ref": f"{ref_prefix}{ref_name}",
            "sha": sha,
            "repository": _D89_CANONICAL_REPO,
            "server_url": "https://github.com",
            "run_id": "424242",
        },
        "inputs": {
            "mode": mode,
            "artifact_run_id": "123456" if mode == "recover" else "",
        },
        "needs": {
            "prepare-and-verify": {"result": prep_result, "outputs": prep_outputs},
            "stage-recovery-bundle": {"result": stage_result, "outputs": stage_outputs},
            "publish-pypi": {"result": pypi_result, "outputs": {}},
            "publish-github-release": {"result": gh_rel_result, "outputs": {}},
        },
        "steps": {},
    }


def _collect_all_strings(obj: Any) -> list[str]:
    found: list[str] = []
    if isinstance(obj, str):
        found.append(obj)
    elif isinstance(obj, dict):
        for v in obj.values():
            found.extend(_collect_all_strings(v))
    elif isinstance(obj, list):
        for item in obj:
            found.extend(_collect_all_strings(item))
    return found


def _step_index_in_job(job: dict[str, Any], needle: str) -> int:
    for idx, step in enumerate(job["steps"]):
        blob = f"{step.get('uses', '')}\n{step.get('run', '')}"
        if needle in blob:
            return idx
    raise AssertionError(f"Expected step containing {needle!r}")


# --- 13.1 Cache-access controls (D89-01 / #89) ---

def test_publish_release_workflow_cache_mode_disabled_without_job_overrides() -> None:
    """Rules: D89-01 / #89 (workflow-level cache-mode: none, no job-level overrides)."""
    _, wf = _load_workflow(WORKFLOW_PATH)
    assert wf.get("cache-mode") == "none"
    for job_name, job in wf["jobs"].items():
        assert "cache-mode" not in job, f"{job_name} must not override workflow-level cache-mode"


def test_publish_release_workflow_preserves_pr86_dependency_cache_removals() -> None:
    """Rules: PR #86, D89-01 / #89 (no actions/cache or setup-python pip caching)."""
    _, wf = _load_workflow(WORKFLOW_PATH)
    for job_name, job in wf["jobs"].items():
        for step in job["steps"]:
            uses = str(step.get("uses", ""))
            assert not uses.startswith("actions/cache@"), f"{job_name} must not use actions/cache"
            if uses.startswith("actions/setup-python@"):
                step_with = step.get("with", {})
                assert "cache" not in step_with, job_name
                assert "cache-dependency-path" not in step_with, job_name


# --- 13.2 Initial executable-source verification (prepare-and-verify & stage-recovery-bundle) ---

def test_publish_release_workflow_initial_jobs_early_guard_ordering_and_g02_preservation() -> None:
    """Rules: D89-01 / #89 (early pre-setup provenance guard supplementing G02 and later checks)."""
    _, wf = _load_workflow(WORKFLOW_PATH)
    sha_pin_re = re.compile(r"^actions/checkout@[0-9a-f]{40}$")

    for job_name in _D89_INITIAL_JOBS:
        job = wf["jobs"][job_name]
        steps = job["steps"]

        checkouts = [
            (idx, s) for idx, s in enumerate(steps) if str(s.get("uses", "")).startswith("actions/checkout@")
        ]
        assert len(checkouts) == 1, job_name
        checkout_idx, checkout_step = checkouts[0]
        assert sha_pin_re.fullmatch(checkout_step["uses"]), job_name
        checkout_with = checkout_step.get("with", {})
        assert "ref" not in checkout_with, job_name
        assert checkout_with.get("fetch-depth") == 0, job_name
        assert checkout_with.get("persist-credentials") is False, job_name

        setup_idx = _step_index_in_job(job, "actions/setup-python@")
        pip_idx = _step_index_in_job(job, "pip install")
        check_source_idx = _step_index_in_job(job, "scripts/release_publish.py check-source")
        assert checkout_idx < setup_idx < pip_idx < check_source_idx, job_name

        post_checkout_pre_setup_runs = [
            s for s in steps[checkout_idx + 1 : setup_idx] if s.get("run")
        ]
        assert post_checkout_pre_setup_runs, (
            f"{job_name} must execute a post-checkout provenance guard before actions/setup-python@"
        )

        for pre_step in steps[:setup_idx]:
            assert "if" not in pre_step, f"{job_name}: pre-setup step must not be skippable"
            assert not pre_step.get("continue-on-error"), f"{job_name}: pre-setup step must fail closed"
            non_comment = _non_comment_shell_text(str(pre_step.get("run", "")))
            assert "scripts/" not in non_comment, f"{job_name}: pre-setup step must not execute tagged scripts"
            assert "-m pip" not in non_comment and not re.search(r"(^|[;&|\s])pip\d*(\s|$)", non_comment), (
                f"{job_name}: pre-setup step must not install packages"
            )

        for step in steps:
            run_text = str(step.get("run", ""))
            assert "${{" not in run_text, f"{job_name}: shell run block must not interpolate expressions"

        check_source_step = steps[check_source_idx]
        assert "--require-main-ancestor" in check_source_step["run"], job_name

        if job_name == "prepare-and-verify":
            for marker in (
                "scripts/release_publish.py fetch-routes",
                "scripts/release_metadata.py validate",
                "scripts/release_publish.py check-notes",
                "scripts/release_publish.py check-g03",
                "scripts/release_verify.py",
            ):
                assert check_source_idx < _step_index_in_job(job, marker), marker
        else:
            for marker in (
                "scripts/release_publish.py check-recovery-run",
                "actions/download-artifact@",
                "scripts/release_publish.py verify-retained",
            ):
                marker_idx = _step_index_in_job(job, marker)
                if marker == "scripts/release_publish.py check-recovery-run" and marker_idx == check_source_idx:
                    step_run = str(steps[check_source_idx].get("run", ""))
                    assert step_run.index("scripts/release_publish.py check-source") < step_run.index(marker), marker
                else:
                    assert check_source_idx < marker_idx, marker


@pytest.mark.parametrize(
    ("job_name", "event_name", "mode", "case"),
    [
        pytest.param("prepare-and-verify", "push", "", "annotated_tag_at_main_head", id="prepare_push_annotated_at_main"),
        pytest.param("prepare-and-verify", "push", "", "lightweight_tag_at_main_head", id="prepare_push_lightweight_at_main"),
        pytest.param("prepare-and-verify", "push", "", "annotated_tag_strict_ancestor_of_main", id="prepare_push_annotated_ancestor"),
        pytest.param("prepare-and-verify", "push", "", "lightweight_tag_refreshes_stale_local_origin_main", id="prepare_push_lightweight_stale_origin_main"),
        pytest.param("prepare-and-verify", "workflow_dispatch", "verify-only", "annotated_tag_at_main_head", id="prepare_verify_only_annotated"),
        pytest.param("stage-recovery-bundle", "workflow_dispatch", "recover", "annotated_tag_at_main_head", id="stage_recover_annotated_at_main"),
        pytest.param("stage-recovery-bundle", "workflow_dispatch", "recover", "lightweight_tag_at_main_head", id="stage_recover_lightweight_at_main"),
        pytest.param("stage-recovery-bundle", "workflow_dispatch", "recover", "annotated_tag_strict_ancestor_of_main", id="stage_recover_annotated_ancestor"),
        pytest.param("stage-recovery-bundle", "workflow_dispatch", "recover", "lightweight_tag_refreshes_stale_local_origin_main", id="stage_recover_lightweight_stale_origin_main"),
    ],
)
def test_publish_release_workflow_initial_jobs_accept_valid_tagged_sources(
    tmp_path: Path, job_name: str, event_name: str, mode: str, case: str
) -> None:
    """Rules: D89-01 / #89 (positive early-guard cases for lightweight/annotated tags and canonical main fetch)."""
    annotated = "annotated" in case
    extra_main = case == "annotated_tag_strict_ancestor_of_main"
    fixture = _make_origin_and_checkout(
        tmp_path,
        tag=_D89_DEFAULT_TAG,
        annotated=annotated,
        extra_main_commit_after_tag=extra_main,
    )
    if case == "lightweight_tag_refreshes_stale_local_origin_main":
        _git(fixture.checkout_dir, "update-ref", "refs/remotes/origin/main", fixture.other_commit_sha)

    ctx = _make_initial_job_ctx(
        event_name=event_name,
        ref_type="tag",
        ref_name=_D89_DEFAULT_TAG,
        sha=fixture.commit_sha,
        mode=mode,
        artifact_run_id="123456" if job_name == "stage-recovery-bundle" else "",
    )
    proc, _ = _run_workflow_pre_setup_steps(
        job_name, ctx=ctx, workspace_dir=fixture.workspace_dir, tmp_path=tmp_path
    )
    assert proc.returncode == 0, f"{job_name}/{case} failed:\nstdout={proc.stdout}\nstderr={proc.stderr}"
    if case == "lightweight_tag_refreshes_stale_local_origin_main":
        assert _git(fixture.checkout_dir, "rev-parse", "refs/remotes/origin/main") == fixture.main_head_sha


@pytest.mark.parametrize("job_name", _D89_INITIAL_JOBS)
@pytest.mark.parametrize(
    "case",
    [
        "non_tag_branch_dispatch",
        "non_tag_branch_named_like_version_tag",
        "malformed_tag_missing_v",
        "malformed_tag_prerelease",
        "malformed_tag_leading_zero",
        "malformed_tag_two_segments",
        "malformed_tag_shell_injection",
        "missing_deleted_local_tag",
        "moved_local_tag",
        "event_sha_missing",
        "event_sha_malformed_short",
        "event_sha_malformed_uppercase",
        "event_sha_shell_injection",
        "event_sha_differs_from_head",
        "head_differs_from_event_sha_and_tag",
        "annotated_tag_object_sha_as_event_sha",
        "shallow_repository",
        "dirty_worktree_modified_tracked_file",
        "dirty_worktree_untracked_file",
        "tag_outside_authorized_main_history",
        "stale_local_origin_main_hiding_unmerged_tag",
        "missing_canonical_origin_main_ref",
    ],
)
def test_publish_release_workflow_initial_jobs_reject_invalid_untrusted_sources(
    tmp_path: Path, job_name: str, case: str
) -> None:
    """Rules: D89-01 / #89 (negative early-guard cases fail closed before setup-python/pip/scripts)."""
    sentinel = tmp_path / "injection-sentinel"
    create_tag = case != "missing_deleted_local_tag"
    tag_on_side_branch = case in {"tag_outside_authorized_main_history", "stale_local_origin_main_hiding_unmerged_tag"}
    shallow = case == "shallow_repository"
    fixture = _make_origin_and_checkout(
        tmp_path,
        tag=_D89_DEFAULT_TAG,
        annotated=True,
        create_tag=create_tag,
        tag_on_side_branch=tag_on_side_branch,
        shallow=shallow,
    )

    event_name = "push" if job_name == "prepare-and-verify" else "workflow_dispatch"
    mode = "" if job_name == "prepare-and-verify" else "recover"
    artifact_run_id = "" if job_name == "prepare-and-verify" else "123456"
    ref_type = "tag"
    ref_name = _D89_DEFAULT_TAG
    sha = fixture.commit_sha

    if case == "non_tag_branch_dispatch":
        event_name = "workflow_dispatch"
        mode = "verify-only" if job_name == "prepare-and-verify" else "recover"
        ref_type = "branch"
        ref_name = "main"
    elif case == "non_tag_branch_named_like_version_tag":
        event_name = "workflow_dispatch"
        mode = "verify-only" if job_name == "prepare-and-verify" else "recover"
        ref_type = "branch"
        ref_name = _D89_DEFAULT_TAG
    elif case == "malformed_tag_missing_v":
        ref_name = "1.0.0"
    elif case == "malformed_tag_prerelease":
        ref_name = "v1.0.0rc1"
    elif case == "malformed_tag_leading_zero":
        ref_name = "v01.0.0"
    elif case == "malformed_tag_two_segments":
        ref_name = "v1.0"
    elif case == "malformed_tag_shell_injection":
        ref_name = f"v1.0.0; touch {sentinel}"
    elif case == "moved_local_tag":
        _git(fixture.checkout_dir, "tag", "-f", _D89_DEFAULT_TAG, fixture.other_commit_sha)
    elif case == "event_sha_missing":
        sha = ""
    elif case == "event_sha_malformed_short":
        sha = fixture.commit_sha[:12]
    elif case == "event_sha_malformed_uppercase":
        sha = fixture.commit_sha.upper()
    elif case == "event_sha_shell_injection":
        sha = f"{fixture.commit_sha}; touch {sentinel}"
    elif case == "event_sha_differs_from_head":
        sha = fixture.other_commit_sha
    elif case == "head_differs_from_event_sha_and_tag":
        _git(fixture.checkout_dir, "checkout", "--detach", fixture.other_commit_sha)
    elif case == "annotated_tag_object_sha_as_event_sha":
        assert fixture.tag_object_sha is not None and fixture.tag_object_sha != fixture.commit_sha
        sha = fixture.tag_object_sha
    elif case == "dirty_worktree_modified_tracked_file":
        (fixture.checkout_dir / "pyproject.toml").write_text(
            '[project]\nname = "ontouml-directkg"\nversion = "1.0.0"\n# dirty\n',
            encoding="utf-8",
        )
    elif case == "dirty_worktree_untracked_file":
        (fixture.checkout_dir / "stray.tmp").write_text("untracked\n", encoding="utf-8")
    elif case == "stale_local_origin_main_hiding_unmerged_tag":
        _git(fixture.checkout_dir, "update-ref", "refs/remotes/origin/main", fixture.commit_sha)
    elif case == "missing_canonical_origin_main_ref":
        _git(fixture.origin_dir, "symbolic-ref", "HEAD", "refs/heads/nonexistent")
        _git(fixture.origin_dir, "update-ref", "-d", "refs/heads/main")

    ctx = _make_initial_job_ctx(
        event_name=event_name,
        ref_type=ref_type,
        ref_name=ref_name,
        sha=sha,
        mode=mode,
        artifact_run_id=artifact_run_id,
    )
    proc, _ = _run_workflow_pre_setup_steps(
        job_name, ctx=ctx, workspace_dir=fixture.workspace_dir, tmp_path=tmp_path
    )
    assert not sentinel.exists(), f"{job_name}/{case}: shell injection executed sentinel command"
    assert proc.returncode != 0, (
        f"{job_name}/{case} unexpectedly passed early pre-setup checks:\n"
        f"stdout={proc.stdout}\nstderr={proc.stderr}"
    )


@pytest.mark.parametrize(
    "bad_run_id",
    [
        pytest.param("", id="empty"),
        pytest.param("0", id="zero"),
        pytest.param("0123", id="leading_zero"),
        pytest.param("-5", id="negative"),
        pytest.param("abc123", id="alphanumeric"),
        pytest.param("123 456", id="whitespace"),
        pytest.param("shell_injection", id="shell_injection"),
    ],
)
def test_publish_release_workflow_stage_recovery_bundle_rejects_invalid_artifact_run_id(
    tmp_path: Path, bad_run_id: str
) -> None:
    """Rules: WP06 recovery input validation, D89-01 / #89."""
    sentinel = tmp_path / "run-id-sentinel"
    fixture = _make_origin_and_checkout(tmp_path, tag=_D89_DEFAULT_TAG, annotated=True)
    run_id_val = f"123; touch {sentinel}" if bad_run_id == "shell_injection" else bad_run_id
    ctx = _make_initial_job_ctx(
        event_name="workflow_dispatch",
        ref_type="tag",
        ref_name=_D89_DEFAULT_TAG,
        sha=fixture.commit_sha,
        mode="recover",
        artifact_run_id=run_id_val,
    )
    proc, _ = _run_workflow_pre_setup_steps(
        "stage-recovery-bundle", ctx=ctx, workspace_dir=fixture.workspace_dir, tmp_path=tmp_path
    )
    assert not sentinel.exists(), "Shell injection executed via artifact_run_id"
    assert proc.returncode != 0


# --- 13.3 Downstream executable-source and single-producer identity ---

def test_publish_release_workflow_downstream_checkout_ordering_and_expression_safety() -> None:
    """Rules: D89-01 / #89 (triggering-event checkout, pre-setup identity guard, no shell interpolation, no naive fallback)."""
    _, wf = _load_workflow(WORKFLOW_PATH)
    jobs = wf["jobs"]
    sha_pin_re = re.compile(r"^actions/checkout@[0-9a-f]{40}$")

    # Enforce zero expression interpolation in run blocks across all five jobs.
    for job_name, job in jobs.items():
        for step in job["steps"]:
            run_text = str(step.get("run", ""))
            assert "${{" not in run_text, f"{job_name}: expression interpolated into shell run block"

    for job_name in _D89_DOWNSTREAM_JOBS:
        job = jobs[job_name]
        steps = job["steps"]

        checkouts = [
            (idx, s) for idx, s in enumerate(steps) if str(s.get("uses", "")).startswith("actions/checkout@")
        ]
        assert len(checkouts) == 1, job_name
        checkout_idx, checkout_step = checkouts[0]
        assert sha_pin_re.fullmatch(checkout_step["uses"]), job_name
        checkout_with = checkout_step.get("with", {})
        assert "ref" not in checkout_with, job_name
        assert checkout_with.get("persist-credentials") is False, job_name
        if job_name == "publish-pypi":
            assert checkout_with.get("path") == "_source", job_name
        else:
            assert "path" not in checkout_with, job_name

        setup_idx = _step_index_in_job(job, "actions/setup-python@")
        pip_idx = _step_index_in_job(job, "pip install")
        download_idx = _step_index_in_job(job, "actions/download-artifact@")
        post_checkout_pre_setup_runs = [
            s for s in steps[checkout_idx + 1 : setup_idx] if s.get("run")
        ]
        assert post_checkout_pre_setup_runs, (
            f"{job_name} must validate source and producer identity before actions/setup-python@"
        )
        last_guard_idx = max(
            i for i in range(checkout_idx + 1, setup_idx) if steps[i].get("run")
        )
        assert last_guard_idx < setup_idx < pip_idx, job_name
        assert last_guard_idx < download_idx, job_name

        for idx, step in enumerate(steps):
            uses = str(step.get("uses", ""))
            run_text = str(step.get("run", ""))
            non_comment = _non_comment_shell_text(run_text)
            if idx < setup_idx:
                assert "if" not in step, f"{job_name}: pre-setup step must not be skippable"
                assert not step.get("continue-on-error"), f"{job_name}: pre-setup step must fail closed"
                assert "scripts/" not in non_comment, f"{job_name}: pre-setup step must not execute scripts"
                assert "-m pip" not in non_comment and not re.search(r"(^|[;&|\s])pip\d*(\s|$)", non_comment), (
                    f"{job_name}: pre-setup step must not install packages"
                )
            if uses.startswith("actions/upload-artifact@") or uses.startswith("pypa/gh-action-pypi-publish@"):
                assert last_guard_idx < idx, f"{job_name}: {uses} must follow provenance guard"
            if "scripts/" in non_comment:
                assert last_guard_idx < idx, f"{job_name}: script execution must follow provenance guard"

            # Prohibit naive field-by-field cross-producer fallback in env/with expressions.
            for expr_str in _collect_all_strings(step.get("env", {})) + _collect_all_strings(step.get("with", {})):
                for field in _D89_PRODUCER_OUTPUT_FIELDS:
                    p_ref = f"needs.prepare-and-verify.outputs.{field}"
                    s_ref = f"needs.stage-recovery-bundle.outputs.{field}"
                    if p_ref in expr_str and s_ref in expr_str and "||" in expr_str:
                        raise AssertionError(
                            f"{job_name}: prohibited naive cross-producer fallback for {field!r}: {expr_str!r}"
                        )


@pytest.mark.parametrize("job_name", _D89_DOWNSTREAM_JOBS)
@pytest.mark.parametrize(
    ("event_name", "mode", "annotated"),
    [
        pytest.param("push", "", True, id="push_prepare_annotated_tag"),
        pytest.param("push", "", False, id="push_prepare_lightweight_tag"),
        pytest.param("workflow_dispatch", "recover", True, id="recover_stage_annotated_tag"),
        pytest.param("workflow_dispatch", "recover", False, id="recover_stage_lightweight_tag"),
    ],
)
def test_publish_release_workflow_downstream_accepts_coherent_single_producer_and_propagates_identity(
    tmp_path: Path, job_name: str, event_name: str, mode: str, annotated: bool
) -> None:
    """Rules: D89-01 / #89 (coherent single-producer identity verified and propagated to subsequent steps)."""
    _, wf = _load_workflow(WORKFLOW_PATH)
    job = wf["jobs"][job_name]
    subdir = "_source" if job_name == "publish-pypi" else None
    fixture = _make_origin_and_checkout(
        tmp_path, tag=_D89_DEFAULT_TAG, annotated=annotated, checkout_subdir=subdir
    )
    ctx = _make_downstream_job_ctx(
        event_name=event_name,
        mode=mode,
        ref_type="tag",
        ref_name=_D89_DEFAULT_TAG,
        sha=fixture.commit_sha,
    )
    assert _eval_job_if(job, ctx) is True, f"{job_name} unexpectedly skipped valid authorized producer"
    proc, post_ctx = _run_workflow_pre_setup_steps(
        job_name, ctx=ctx, workspace_dir=fixture.workspace_dir, tmp_path=tmp_path
    )
    assert proc.returncode == 0, f"{job_name} failed:\nstdout={proc.stdout}\nstderr={proc.stderr}"

    expected_artifact = f"release-bundle-{_D89_DEFAULT_TAG}"
    expected_upload = f"{_D89_DOWNSTREAM_UPLOAD_PREFIX[job_name]}{_D89_DEFAULT_TAG}"
    if job_name == "publish-pypi":
        env_url = _gha_str(_render_gha_template(job["environment"]["url"], post_ctx))
        assert env_url == f"https://pypi.org/project/ontouml-directkg/{_D89_DEFAULT_VERSION}/", job_name
    setup_idx = _step_index_in_job(job, "actions/setup-python@")
    download_verified = False
    upload_verified = False
    for step in job["steps"][setup_idx:]:
        rendered_with = {k: _render_gha_template(v, post_ctx) for k, v in step.get("with", {}).items()}
        rendered_env = {k: _gha_str(_render_gha_template(v, post_ctx)) for k, v in step.get("env", {}).items()}
        uses = str(step.get("uses", ""))
        if uses.startswith("actions/download-artifact@"):
            assert rendered_with.get("name") == expected_artifact, job_name
            download_verified = True
        if uses.startswith("actions/upload-artifact@"):
            assert rendered_with.get("name") == expected_upload, job_name
            upload_verified = True
        if "RELEASE_TAG" in rendered_env:
            assert rendered_env["RELEASE_TAG"] == _D89_DEFAULT_TAG, job_name
        if "COMMIT_SHA" in rendered_env:
            assert rendered_env["COMMIT_SHA"] == fixture.commit_sha, job_name
        if "RELEASE_VERSION" in rendered_env:
            assert rendered_env["RELEASE_VERSION"] == _D89_DEFAULT_VERSION, job_name
    assert download_verified, job_name
    assert upload_verified, job_name


@pytest.mark.parametrize("job_name", _D89_DOWNSTREAM_JOBS)
@pytest.mark.parametrize(
    "case",
    [
        "non_tag_branch_ref",
        "non_tag_branch_named_like_tag",
        "malformed_tag_prerelease",
        "malformed_tag_leading_zero",
        "malformed_tag_shell_injection",
        "missing_deleted_local_tag",
        "moved_local_tag",
        "head_differs_from_event_and_producer",
        "event_sha_missing",
        "event_sha_malformed_short",
        "event_sha_malformed_uppercase",
        "event_sha_shell_injection",
        "event_sha_differs_from_head_and_producer",
        "annotated_tag_object_sha_instead_of_commit_sha",
        "producer_commit_sha_missing",
        "producer_commit_sha_malformed_short",
        "producer_commit_sha_malformed_ref_syntax",
        "producer_commit_sha_shell_injection",
        "producer_commit_sha_mismatches_head",
        "producer_tag_missing",
        "producer_tag_mismatches_event_tag",
        "producer_version_missing",
        "producer_version_mismatches_tag",
        "producer_version_has_v_prefix",
        "producer_artifact_name_missing",
        "producer_artifact_name_mismatches_tag",
        "neither_producer_succeeded",
        "producer_failed_with_stale_outputs",
        "both_producers_succeeded_ambiguous",
        "mixed_producer_missing_artifact_filled_by_other",
        "mixed_producer_missing_sha_filled_by_other",
        "mixed_producer_missing_tag_filled_by_other",
        "mixed_producer_missing_version_filled_by_other",
    ],
)
def test_publish_release_workflow_downstream_rejects_mismatched_malformed_or_mixed_producer(
    tmp_path: Path, job_name: str, case: str
) -> None:
    """Rules: D89-01 / #89 (downstream jobs fail closed on mismatched, malformed, or mixed producer metadata)."""
    _, wf = _load_workflow(WORKFLOW_PATH)
    job = wf["jobs"][job_name]
    sentinel = tmp_path / "downstream-sentinel"
    subdir = "_source" if job_name == "publish-pypi" else None
    fixture = _make_origin_and_checkout(
        tmp_path,
        tag=_D89_DEFAULT_TAG,
        annotated=True,
        create_tag=(case != "missing_deleted_local_tag"),
        checkout_subdir=subdir,
    )

    ref_type = "tag"
    ref_name = _D89_DEFAULT_TAG
    event_sha = fixture.commit_sha
    prep_result = "success"
    stage_result = "skipped"
    prep_outputs = _make_producer_outputs(commit_sha=fixture.commit_sha)
    stage_outputs: dict[str, str] = {}

    if case == "non_tag_branch_ref":
        ref_type = "branch"
        ref_name = "main"
    elif case == "non_tag_branch_named_like_tag":
        ref_type = "branch"
        ref_name = _D89_DEFAULT_TAG
    elif case == "malformed_tag_prerelease":
        ref_name = "v1.0.0rc1"
    elif case == "malformed_tag_leading_zero":
        ref_name = "v01.0.0"
    elif case == "malformed_tag_shell_injection":
        ref_name = f"v1.0.0; touch {sentinel}"
    elif case == "moved_local_tag":
        _git(fixture.checkout_dir, "tag", "-f", _D89_DEFAULT_TAG, fixture.other_commit_sha)
    elif case == "head_differs_from_event_and_producer":
        _git(fixture.checkout_dir, "checkout", "--detach", fixture.other_commit_sha)
    elif case == "event_sha_missing":
        event_sha = ""
    elif case == "event_sha_malformed_short":
        event_sha = fixture.commit_sha[:12]
    elif case == "event_sha_malformed_uppercase":
        event_sha = fixture.commit_sha.upper()
    elif case == "event_sha_shell_injection":
        event_sha = f"{fixture.commit_sha}; touch {sentinel}"
    elif case == "event_sha_differs_from_head_and_producer":
        event_sha = fixture.other_commit_sha
    elif case == "annotated_tag_object_sha_instead_of_commit_sha":
        assert fixture.tag_object_sha is not None and fixture.tag_object_sha != fixture.commit_sha
        event_sha = fixture.tag_object_sha
        prep_outputs["commit_sha"] = fixture.tag_object_sha
    elif case == "producer_commit_sha_missing":
        prep_outputs.pop("commit_sha")
    elif case == "producer_commit_sha_malformed_short":
        prep_outputs["commit_sha"] = fixture.commit_sha[:12]
    elif case == "producer_commit_sha_malformed_ref_syntax":
        prep_outputs["commit_sha"] = "refs/heads/main"
    elif case == "producer_commit_sha_shell_injection":
        prep_outputs["commit_sha"] = f"{fixture.commit_sha}; touch {sentinel}"
    elif case == "producer_commit_sha_mismatches_head":
        prep_outputs["commit_sha"] = fixture.other_commit_sha
    elif case == "producer_tag_missing":
        prep_outputs.pop("tag")
    elif case == "producer_tag_mismatches_event_tag":
        prep_outputs["tag"] = "v1.0.1"
    elif case == "producer_version_missing":
        prep_outputs.pop("version")
    elif case == "producer_version_mismatches_tag":
        prep_outputs["version"] = "1.0.1"
    elif case == "producer_version_has_v_prefix":
        prep_outputs["version"] = "v1.0.0"
    elif case == "producer_artifact_name_missing":
        prep_outputs.pop("artifact_name")
    elif case == "producer_artifact_name_mismatches_tag":
        prep_outputs["artifact_name"] = "release-bundle-v1.0.1"
    elif case == "neither_producer_succeeded":
        prep_result = "skipped"
        stage_result = "skipped"
        prep_outputs = {}
        stage_outputs = {}
    elif case == "producer_failed_with_stale_outputs":
        prep_result = "failure"
        stage_result = "skipped"
    elif case == "both_producers_succeeded_ambiguous":
        prep_result = "success"
        stage_result = "success"
        stage_outputs = _make_producer_outputs(commit_sha=fixture.commit_sha)
    elif case == "mixed_producer_missing_artifact_filled_by_other":
        prep_outputs.pop("artifact_name")
        stage_outputs = _make_producer_outputs(commit_sha=fixture.commit_sha)
    elif case == "mixed_producer_missing_sha_filled_by_other":
        prep_outputs.pop("commit_sha")
        stage_outputs = _make_producer_outputs(commit_sha=fixture.commit_sha)
    elif case == "mixed_producer_missing_tag_filled_by_other":
        prep_outputs.pop("tag")
        stage_outputs = _make_producer_outputs(commit_sha=fixture.commit_sha)
    elif case == "mixed_producer_missing_version_filled_by_other":
        prep_outputs.pop("version")
        stage_outputs = _make_producer_outputs(commit_sha=fixture.commit_sha)

    ctx = _make_downstream_job_ctx(
        event_name="push",
        mode="",
        ref_type=ref_type,
        ref_name=ref_name,
        sha=event_sha,
        prep_result=prep_result,
        prep_outputs=prep_outputs,
        stage_result=stage_result,
        stage_outputs=stage_outputs,
    )
    if case in {
        "neither_producer_succeeded",
        "producer_failed_with_stale_outputs",
        "both_producers_succeeded_ambiguous",
    }:
        if not _eval_job_if(job, ctx):
            return
    proc, _ = _run_workflow_pre_setup_steps(
        job_name, ctx=ctx, workspace_dir=fixture.workspace_dir, tmp_path=tmp_path
    )
    assert not sentinel.exists(), f"{job_name}/{case}: shell injection executed sentinel command"
    assert proc.returncode != 0, (
        f"{job_name}/{case} unexpectedly passed downstream pre-setup verification:\n"
        f"stdout={proc.stdout}\nstderr={proc.stderr}"
    )


@pytest.mark.parametrize("job_name", _D89_DOWNSTREAM_JOBS)
@pytest.mark.parametrize("case", _D89_PRODUCER_FAILURE_CASES)
def test_publish_release_workflow_downstream_recover_rejects_mismatched_malformed_or_mixed_producer(
    tmp_path: Path, job_name: str, case: str
) -> None:
    """Rules: D89-01 / #89 (downstream jobs fail closed in recover mode on mismatched, malformed, failed, or mixed stage-recovery-bundle producer metadata)."""
    _, wf = _load_workflow(WORKFLOW_PATH)
    job = wf["jobs"][job_name]
    sentinel = tmp_path / "downstream-recover-sentinel"
    subdir = "_source" if job_name == "publish-pypi" else None
    fixture = _make_origin_and_checkout(
        tmp_path,
        tag=_D89_DEFAULT_TAG,
        annotated=True,
        checkout_subdir=subdir,
    )

    prep_result = "skipped"
    stage_result = "success"
    prep_outputs: dict[str, str] = {}
    stage_outputs = _make_producer_outputs(commit_sha=fixture.commit_sha)

    if case == "producer_commit_sha_missing":
        stage_outputs.pop("commit_sha")
    elif case == "producer_commit_sha_malformed_short":
        stage_outputs["commit_sha"] = fixture.commit_sha[:12]
    elif case == "producer_commit_sha_malformed_ref_syntax":
        stage_outputs["commit_sha"] = "refs/heads/main"
    elif case == "producer_commit_sha_shell_injection":
        stage_outputs["commit_sha"] = f"{fixture.commit_sha}; touch {sentinel}"
    elif case == "producer_commit_sha_mismatches_head":
        stage_outputs["commit_sha"] = fixture.other_commit_sha
    elif case == "producer_tag_missing":
        stage_outputs.pop("tag")
    elif case == "producer_tag_mismatches_event_tag":
        stage_outputs["tag"] = "v1.0.1"
    elif case == "producer_version_missing":
        stage_outputs.pop("version")
    elif case == "producer_version_mismatches_tag":
        stage_outputs["version"] = "1.0.1"
    elif case == "producer_version_has_v_prefix":
        stage_outputs["version"] = "v1.0.0"
    elif case == "producer_artifact_name_missing":
        stage_outputs.pop("artifact_name")
    elif case == "producer_artifact_name_mismatches_tag":
        stage_outputs["artifact_name"] = "release-bundle-v1.0.1"
    elif case == "neither_producer_succeeded":
        prep_result = "skipped"
        stage_result = "skipped"
        prep_outputs = {}
        stage_outputs = {}
    elif case == "producer_failed_with_stale_outputs":
        prep_result = "skipped"
        stage_result = "failure"
    elif case == "both_producers_succeeded_ambiguous":
        prep_result = "success"
        stage_result = "success"
        prep_outputs = _make_producer_outputs(commit_sha=fixture.commit_sha)
    elif case == "mixed_producer_missing_artifact_filled_by_other":
        stage_outputs.pop("artifact_name")
        prep_outputs = _make_producer_outputs(commit_sha=fixture.commit_sha)
    elif case == "mixed_producer_missing_sha_filled_by_other":
        stage_outputs.pop("commit_sha")
        prep_outputs = _make_producer_outputs(commit_sha=fixture.commit_sha)
    elif case == "mixed_producer_missing_tag_filled_by_other":
        stage_outputs.pop("tag")
        prep_outputs = _make_producer_outputs(commit_sha=fixture.commit_sha)
    elif case == "mixed_producer_missing_version_filled_by_other":
        stage_outputs.pop("version")
        prep_outputs = _make_producer_outputs(commit_sha=fixture.commit_sha)

    ctx = _make_downstream_job_ctx(
        event_name="workflow_dispatch",
        mode="recover",
        ref_type="tag",
        ref_name=_D89_DEFAULT_TAG,
        sha=fixture.commit_sha,
        prep_result=prep_result,
        prep_outputs=prep_outputs,
        stage_result=stage_result,
        stage_outputs=stage_outputs,
    )
    if case in {
        "neither_producer_succeeded",
        "producer_failed_with_stale_outputs",
        "both_producers_succeeded_ambiguous",
    }:
        if not _eval_job_if(job, ctx):
            return
    proc, _ = _run_workflow_pre_setup_steps(
        job_name, ctx=ctx, workspace_dir=fixture.workspace_dir, tmp_path=tmp_path
    )
    assert not sentinel.exists(), f"{job_name}/recover/{case}: shell injection executed sentinel command"
    assert proc.returncode != 0, (
        f"{job_name}/recover/{case} unexpectedly passed downstream pre-setup verification:\n"
        f"stdout={proc.stdout}\nstderr={proc.stderr}"
    )


@pytest.mark.parametrize("job_name", _D89_DOWNSTREAM_JOBS)
@pytest.mark.parametrize(
    "case",
    [
        "push_with_stage_recovery_instead_of_prepare",
        "recover_with_prepare_instead_of_stage_recovery",
        "verify_only_never_authorizes_downstream",
    ],
)
def test_publish_release_workflow_downstream_enforces_event_mode_producer_authorization(
    tmp_path: Path, job_name: str, case: str
) -> None:
    """Rules: D89-01 / #89, WP06 (verify-only non-publishing; producer must match event/mode)."""
    _, wf = _load_workflow(WORKFLOW_PATH)
    job = wf["jobs"][job_name]
    subdir = "_source" if job_name == "publish-pypi" else None
    fixture = _make_origin_and_checkout(
        tmp_path, tag=_D89_DEFAULT_TAG, annotated=True, checkout_subdir=subdir
    )

    if case == "push_with_stage_recovery_instead_of_prepare":
        ctx = _make_downstream_job_ctx(
            event_name="push",
            mode="",
            sha=fixture.commit_sha,
            prep_result="skipped",
            prep_outputs={},
            stage_result="success",
            stage_outputs=_make_producer_outputs(commit_sha=fixture.commit_sha),
            pypi_result="success",
            gh_rel_result="success",
        )
    elif case == "recover_with_prepare_instead_of_stage_recovery":
        ctx = _make_downstream_job_ctx(
            event_name="workflow_dispatch",
            mode="recover",
            sha=fixture.commit_sha,
            prep_result="success",
            prep_outputs=_make_producer_outputs(commit_sha=fixture.commit_sha),
            stage_result="skipped",
            stage_outputs={},
            pypi_result="success",
            gh_rel_result="success",
        )
    else:  # verify_only_never_authorizes_downstream
        ctx = _make_downstream_job_ctx(
            event_name="workflow_dispatch",
            mode="verify-only",
            sha=fixture.commit_sha,
            prep_result="success",
            prep_outputs=_make_producer_outputs(commit_sha=fixture.commit_sha),
            stage_result="skipped",
            stage_outputs={},
            pypi_result="skipped",
            gh_rel_result="skipped",
        )

    if job_name == "publish-pypi":
        assert _eval_job_if(job, ctx) is False, f"publish-pypi must not run for {case}"
        return

    if not _eval_job_if(job, ctx):
        return
    proc, _ = _run_workflow_pre_setup_steps(
        job_name, ctx=ctx, workspace_dir=fixture.workspace_dir, tmp_path=tmp_path
    )
    assert proc.returncode != 0, f"{job_name} unexpectedly authorized {case}"


@pytest.mark.parametrize("job_name", _D89_DOWNSTREAM_JOBS)
@pytest.mark.parametrize("active_mode", ["push", "recover"])
@pytest.mark.parametrize("poison_variant", ["all_fields_poisoned", "matching_sha_poisoned_metadata"])
def test_publish_release_workflow_downstream_subsequent_steps_cannot_leak_inactive_producer_outputs(
    tmp_path: Path, job_name: str, active_mode: str, poison_variant: str
) -> None:
    """Rules: D89-01 / #89 (inactive producer outputs must never leak into downstream steps)."""
    _, wf = _load_workflow(WORKFLOW_PATH)
    job = wf["jobs"][job_name]
    subdir = "_source" if job_name == "publish-pypi" else None
    fixture = _make_origin_and_checkout(
        tmp_path, tag=_D89_DEFAULT_TAG, annotated=True, checkout_subdir=subdir
    )

    poison_sha = "9" * 40 if poison_variant == "all_fields_poisoned" else fixture.commit_sha
    poisoned = _make_producer_outputs(
        tag="v9.9.9",
        version="9.9.9",
        commit_sha=poison_sha,
        artifact_name="release-bundle-v9.9.9",
    )
    active = _make_producer_outputs(commit_sha=fixture.commit_sha)

    if active_mode == "push":
        ctx = _make_downstream_job_ctx(
            event_name="push",
            mode="",
            sha=fixture.commit_sha,
            prep_result="success",
            prep_outputs=active,
            stage_result="skipped",
            stage_outputs=poisoned,
        )
    else:
        ctx = _make_downstream_job_ctx(
            event_name="workflow_dispatch",
            mode="recover",
            sha=fixture.commit_sha,
            prep_result="skipped",
            prep_outputs=poisoned,
            stage_result="success",
            stage_outputs=active,
        )

    proc, post_ctx = _run_workflow_pre_setup_steps(
        job_name, ctx=ctx, workspace_dir=fixture.workspace_dir, tmp_path=tmp_path
    )
    assert proc.returncode == 0, (
        f"{job_name}/{active_mode}/{poison_variant}: valid authorized producer must succeed "
        f"without reading inactive producer outputs:\nstdout={proc.stdout}\nstderr={proc.stderr}"
    )

    poison_values = {"v9.9.9", "9.9.9", "release-bundle-v9.9.9"}
    if poison_variant == "all_fields_poisoned":
        poison_values.add("9" * 40)

    if job_name == "publish-pypi":
        env_url = _gha_str(_render_gha_template(job["environment"]["url"], post_ctx))
        for poison in poison_values:
            assert poison not in env_url, (
                f"{job_name}: leaked inactive producer value {poison!r} into environment.url {env_url!r}"
            )
        assert env_url == f"https://pypi.org/project/ontouml-directkg/{_D89_DEFAULT_VERSION}/", job_name

    expected_upload = f"{_D89_DOWNSTREAM_UPLOAD_PREFIX[job_name]}{_D89_DEFAULT_TAG}"
    setup_idx = _step_index_in_job(job, "actions/setup-python@")
    download_verified = False
    upload_verified = False
    for step in job["steps"][setup_idx:]:
        rendered_with = {k: _render_gha_template(v, post_ctx) for k, v in step.get("with", {}).items()}
        rendered_env = {k: _gha_str(_render_gha_template(v, post_ctx)) for k, v in step.get("env", {}).items()}
        for text in _collect_all_strings(rendered_with) + _collect_all_strings(rendered_env):
            for poison in poison_values:
                assert poison not in text, f"{job_name}: leaked inactive producer value {poison!r} into {text!r}"
        uses = str(step.get("uses", ""))
        if uses.startswith("actions/download-artifact@"):
            assert rendered_with.get("name") == f"release-bundle-{_D89_DEFAULT_TAG}", job_name
            download_verified = True
        if uses.startswith("actions/upload-artifact@"):
            assert rendered_with.get("name") == expected_upload, job_name
            upload_verified = True
        if "RELEASE_TAG" in rendered_env:
            assert rendered_env["RELEASE_TAG"] == _D89_DEFAULT_TAG, job_name
        if "COMMIT_SHA" in rendered_env:
            assert rendered_env["COMMIT_SHA"] == fixture.commit_sha, job_name
        if "RELEASE_VERSION" in rendered_env:
            assert rendered_env["RELEASE_VERSION"] == _D89_DEFAULT_VERSION, job_name
    assert download_verified, job_name
    assert upload_verified, job_name
