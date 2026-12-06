"""REL-02 / G01–G09: coordinated release gate checks, PyPI/GitHub publication and recovery.

Install scripts/requirements-release.txt in a separate Python environment.
Subcommands:
    fetch-routes            Retrieve registered W3ID DirectKG .htaccess evidence.
    check-source            Verify exact numeric tag, commit SHA and clean checkout.
    check-notes             Validate reviewed release notes without mutating source.
    check-g03               Verify all 9 compatibility jobs/steps on exact commit SHA.
    check-recovery-run      Verify a prior workflow run ID matches tag/commit/workflow.
    verify-retained         Cryptographically verify a retained verified release bundle.
    plan-pypi               Inventory PyPI and plan upload, partial resume or skip.
    verify-pypi             Verify live PyPI metadata and downloaded distribution hashes.
    publish-github-release  Verify PyPI live, then create/resume/verify GitHub Release.
    verify-published        Read-only end-to-end verification of PyPI, GitHub and PID.

All subcommands fail closed on mismatches, duplicates, missing prerequisites or
uncertain remote state. Never mutates tagged source or overwrites published assets.
"""

from __future__ import annotations

import argparse
import base64
from datetime import datetime, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import tomllib
from urllib.parse import urlsplit

from packaging.utils import canonicalize_name
import requests


PACKAGE_NAME = "ontouml-directkg"
REPOSITORY = "pedropaulofb/ontouml-directkg"
REPOSITORY_URL = f"https://github.com/{REPOSITORY}"
PROJECT_PID = "https://w3id.org/directkg/"
W3ID_REPO = "perma-id/w3id.org"
W3ID_PATH = "ids/directkg/.htaccess"
COMPAT_WORKFLOW = "test-compatibility.yml"
RELEASE_WORKFLOW_PATH = ".github/workflows/publish-release.yml"
NUMERIC_TAG = re.compile(r"^v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
TIMEOUT = (10, 30)

REQUIRED_G03_JOBS = {
    f"Python {py} on {os_name}"
    for os_name in ("ubuntu-24.04", "windows-2025", "macos-15")
    for py in ("3.12", "3.13", "3.14")
}
REQUIRED_G03_STEPS = {
    "Record Python and platform",
    "Install DirectKG and test dependencies",
    "Check installed dependencies",
    "List resolved dependencies",
    "Check the installed CLI entry point",
    "Run the development test suite",
}
PLACEHOLDER_PATTERNS = (
    re.compile(r"\b(?:TODO|TBD|FIXME)\b"),
    re.compile(r"<(?:COMMIT_SHA|VERSION|TAG|DATE|SHA256|RUN_URL)>"),
)


class ReleaseError(RuntimeError):
    """Fail-closed release gate, integrity, or publication error."""


class FatalMismatchError(ReleaseError):
    """Non-retryable integrity or remote-state conflict requiring owner investigation."""


def require(condition: bool, message: str, *, fatal: bool = False) -> None:
    if not condition:
        raise (FatalMismatchError if fatal else ReleaseError)(message)


def sha256_bytes(data: bytes) -> str:
    return sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def write_json(path: Path | None, payload: dict) -> None:
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_github_outputs(path: Path | None, values: dict[str, str]) -> None:
    if path is None:
        return
    with path.open("a", encoding="utf-8") as fh:
        for key, value in values.items():
            require("\n" not in key and "\n" not in value, f"Invalid multiline GitHub output for {key}")
            fh.write(f"{key}={value}\n")


def validate_tag(tag: str) -> str:
    require(bool(NUMERIC_TAG.fullmatch(tag)),
            f"Tag {tag!r} does not match approved numeric release pattern vX.Y.Z")
    return tag[1:]


def git_output(root: Path, *args: str) -> str:
    proc = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    require(proc.returncode == 0, f"git {' '.join(args)} failed: {proc.stderr.strip()}")
    return proc.stdout.strip()


def gh_headers(token: str | None = None, *, accept: str = "application/vnd.github+json") -> dict[str, str]:
    headers = {
        "Accept": accept,
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "ontouml-directkg-release-automation",
    }
    tok = token if token is not None else os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        headers["Authorization"] = f"Bearer {tok}"
    return headers


def paginated_get(session: requests.Session, url: str, headers: dict[str, str],
                  *, list_key: str | None = None) -> list[dict]:
    items: list[dict] = []
    next_url: str | None = url
    seen: set[str] = set()
    while next_url:
        require(next_url not in seen, f"Pagination cycle detected at {next_url}")
        seen.add(next_url)
        resp = session.get(next_url, headers=headers, timeout=TIMEOUT)
        require(resp.status_code == 200,
                f"GitHub API GET {next_url} failed with HTTP {resp.status_code}: {resp.text[:300]}")
        data = resp.json()
        if list_key is not None:
            require(isinstance(data, dict) and isinstance(data.get(list_key), list),
                    f"Unexpected paginated payload from {next_url}")
            items.extend(data[list_key])
        else:
            require(isinstance(data, list), f"Expected list payload from {next_url}")
            items.extend(data)
        next_url = resp.links.get("next", {}).get("url")
    return items


# ---------------------------------------------------------------------------
# Subcommand 1: fetch-routes
# ---------------------------------------------------------------------------
def cmd_fetch_routes(args: argparse.Namespace) -> None:
    api_base = args.github_api_url.rstrip("/")
    headers = gh_headers(args.github_token)
    with requests.Session() as session:
        commits_resp = session.get(
            f"{api_base}/repos/{W3ID_REPO}/commits",
            params={"path": W3ID_PATH, "per_page": 1},
            headers=headers,
            timeout=TIMEOUT,
        )
        require(commits_resp.status_code == 200,
                f"Failed to query {W3ID_REPO} commits (HTTP {commits_resp.status_code})")
        commits = commits_resp.json()
        require(isinstance(commits, list) and len(commits) == 1 and isinstance(commits[0].get("sha"), str),
                f"Unexpected commit response for {W3ID_REPO}/{W3ID_PATH}")
        w3id_sha = commits[0]["sha"]

        content_resp = session.get(
            f"{api_base}/repos/{W3ID_REPO}/contents/{W3ID_PATH}",
            params={"ref": w3id_sha},
            headers=headers,
            timeout=TIMEOUT,
        )
        require(content_resp.status_code == 200,
                f"Failed to retrieve {W3ID_REPO}/{W3ID_PATH} at {w3id_sha} (HTTP {content_resp.status_code})")
        payload = content_resp.json()
        require(payload.get("encoding") == "base64" and isinstance(payload.get("content"), str),
                "Unexpected W3ID contents API payload")
        raw_bytes = base64.b64decode(payload["content"])

    args.output_file.parent.mkdir(parents=True, exist_ok=True)
    args.output_file.write_bytes(raw_bytes)
    meta = {
        "repository": W3ID_REPO,
        "path": W3ID_PATH,
        "commit_sha": w3id_sha,
        "blob_sha": payload.get("sha"),
        "source_url": f"https://github.com/{W3ID_REPO}/blob/{w3id_sha}/{W3ID_PATH}",
        "sha256": sha256_bytes(raw_bytes),
        "size": len(raw_bytes),
        "retrieved_at_utc": utc_now(),
    }
    write_json(args.meta_output, meta)
    print(f"Retrieved W3ID routes from {W3ID_REPO}@{w3id_sha} (sha256={meta['sha256']})")


# ---------------------------------------------------------------------------
# Subcommand 2: check-source
# ---------------------------------------------------------------------------
def cmd_check_source(args: argparse.Namespace) -> None:
    root = args.root.resolve()
    version = validate_tag(args.tag)

    toplevel = Path(git_output(root, "rev-parse", "--show-toplevel")).resolve()
    require(toplevel == root, f"Checkout root mismatch: {root} != {toplevel}")
    head_sha = git_output(root, "rev-parse", "HEAD")
    tag_commit = git_output(root, "rev-parse", "--verify", f"refs/tags/{args.tag}^{{commit}}")
    require(head_sha == tag_commit,
            f"Checked-out HEAD ({head_sha}) does not match refs/tags/{args.tag} ({tag_commit})")
    tag_object_sha = git_output(root, "rev-parse", "--verify", f"refs/tags/{args.tag}")
    tag_object_type = git_output(root, "cat-file", "-t", f"refs/tags/{args.tag}")

    status = git_output(root, "status", "--porcelain", "--untracked-files=normal")
    require(not status, f"Tagged checkout must be clean:\n{status}")

    if args.require_main_ancestor:
        main_ref = args.main_ref
        proc = subprocess.run(
            ["git", "-C", str(root), "merge-base", "--is-ancestor", head_sha, main_ref],
            capture_output=True, text=True,
        )
        require(proc.returncode == 0,
                f"Tagged commit {head_sha} is not an ancestor of {main_ref}")

    pyproject = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    declared = pyproject["project"]["version"]
    require(declared == version,
            f"pyproject.toml project.version ({declared!r}) disagrees with tag {args.tag!r}")

    result = {
        "tag": args.tag,
        "version": version,
        "commit_sha": head_sha,
        "tag_object_sha": tag_object_sha,
        "tag_object_type": tag_object_type,
        "main_ancestor_verified": bool(args.require_main_ancestor),
    }
    write_json(args.output, result)
    write_github_outputs(args.github_output, {
        "tag": args.tag,
        "version": version,
        "commit_sha": head_sha,
        "tag_object_type": tag_object_type,
    })
    print(f"Verified source identity: tag={args.tag}, version={version}, commit={head_sha}")


# ---------------------------------------------------------------------------
# Subcommand 3: check-notes
# ---------------------------------------------------------------------------
def cmd_check_notes(args: argparse.Namespace) -> None:
    root = args.root.resolve()
    version = validate_tag(args.tag)
    rel_path = args.notes_path or Path(".github/release-notes") / f"{args.tag}.md"
    notes_file = (root / rel_path) if not rel_path.is_absolute() else rel_path
    require(notes_file.exists() and notes_file.is_file() and not notes_file.is_symlink(),
            f"Reviewed release notes file missing or not a regular file: {notes_file}")
    resolved = notes_file.resolve()
    if not rel_path.is_absolute():
        require(resolved.is_relative_to(root),
                f"Release notes path escapes repository root: {notes_file}")

    raw = resolved.read_bytes()
    text = raw.decode("utf-8")
    require(bool(text.strip()), f"Release notes file is empty: {notes_file}")
    require(version in text, f"Release notes must mention exact version {version!r}")
    require(args.tag in text, f"Release notes must mention exact tag {args.tag!r}")
    release_id_prefix = PROJECT_PID + "releases/"
    pid_refs = re.findall(re.escape(release_id_prefix) + r'([^\s`<>)\]"\x27]+)', text)
    require(all(ref in {"latest", "vX.Y.Z", args.tag} for ref in pid_refs),
            f"Release notes contain unsupported or mismatched release PID(s): {pid_refs}")
    for pat in PLACEHOLDER_PATTERNS:
        match = pat.search(text)
        if match is not None:
            raise ReleaseError(f"Release notes contain unresolved placeholder {match.group(0)!r}")

    if args.snapshot_output is not None:
        args.snapshot_output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(resolved, args.snapshot_output)

    meta = {
        "path": rel_path.as_posix(),
        "size": len(raw),
        "sha256": sha256_bytes(raw),
    }
    write_json(args.output, meta)
    print(f"Validated reviewed release notes: {meta['path']} ({meta['size']} bytes, sha256={meta['sha256']})")


# ---------------------------------------------------------------------------
# Subcommand 4: check-g03
# ---------------------------------------------------------------------------
def cmd_check_g03(args: argparse.Namespace) -> None:
    api_base = args.github_api_url.rstrip("/")
    repo = args.repo
    commit_sha = args.commit_sha
    require(bool(re.fullmatch(r"[0-9a-f]{40}", commit_sha)),
            f"Expected full 40-char commit SHA, got {commit_sha!r}")

    headers = gh_headers(args.github_token)
    with requests.Session() as session:
        runs = paginated_get(
            session,
            f"{api_base}/repos/{repo}/actions/workflows/{COMPAT_WORKFLOW}/runs?head_sha={commit_sha}&per_page=100",
            headers,
            list_key="workflow_runs",
        )
        candidates = [
            r for r in runs
            if r.get("head_sha") == commit_sha
            and r.get("event") in {"push", "workflow_dispatch"}
            and r.get("repository", {}).get("full_name") in (None, repo)
            and r.get("path") in (None, f".github/workflows/{COMPAT_WORKFLOW}")
            and r.get("status") == "completed"
            and r.get("conclusion") == "success"
        ]
        candidates.sort(key=lambda r: int(r["id"]), reverse=True)
        require(bool(candidates),
                f"No completed successful exact-source (push/workflow_dispatch) {COMPAT_WORKFLOW} "
                f"workflow run found for commit {commit_sha}")

        diagnostics: list[str] = []
        for run in candidates:
            run_id = run["id"]
            jobs = paginated_get(
                session,
                f"{api_base}/repos/{repo}/actions/runs/{run_id}/jobs?per_page=100",
                headers,
                list_key="jobs",
            )
            by_name: dict[str, dict] = {}
            duplicate_names = False
            for job in jobs:
                name = job.get("name", "")
                if name in REQUIRED_G03_JOBS:
                    if name in by_name:
                        duplicate_names = True
                    by_name[name] = job
            if duplicate_names:
                diagnostics.append(f"run {run_id}: duplicate required job names")
                continue
            missing_jobs = sorted(REQUIRED_G03_JOBS - set(by_name))
            if missing_jobs:
                diagnostics.append(f"run {run_id}: missing required jobs {missing_jobs}")
                continue

            bad_jobs = []
            verified_jobs = []
            for job_name in sorted(REQUIRED_G03_JOBS):
                job = by_name[job_name]
                if job.get("status") != "completed" or job.get("conclusion") != "success":
                    bad_jobs.append(f"{job_name}={job.get('status')}/{job.get('conclusion')}")
                    continue
                steps_by_name = {s.get("name"): s for s in (job.get("steps") or [])}
                missing_steps = sorted(REQUIRED_G03_STEPS - set(steps_by_name))
                failed_steps = [
                    f"{sn}={steps_by_name[sn].get('status')}/{steps_by_name[sn].get('conclusion')}"
                    for sn in sorted(REQUIRED_G03_STEPS & set(steps_by_name))
                    if steps_by_name[sn].get("status") != "completed"
                    or steps_by_name[sn].get("conclusion") != "success"
                ]
                if missing_steps or failed_steps:
                    bad_jobs.append(f"{job_name}(missing={missing_steps}, bad={failed_steps})")
                    continue
                verified_jobs.append({
                    "id": job["id"],
                    "name": job_name,
                    "conclusion": job["conclusion"],
                    "html_url": job.get("html_url"),
                })

            if bad_jobs:
                diagnostics.append(f"run {run_id}: failed/incomplete jobs/steps: {bad_jobs}")
                continue

            evidence = {
                "workflow": COMPAT_WORKFLOW,
                "repository": repo,
                "head_sha": commit_sha,
                "run_id": run_id,
                "run_number": run.get("run_number"),
                "event": run.get("event"),
                "html_url": run.get("html_url"),
                "verified_job_count": len(verified_jobs),
                "jobs": verified_jobs,
                "verified_at_utc": utc_now(),
            }
            write_json(args.output, evidence)
            print(f"Verified G03 compatibility run {run_id} ({run.get('html_url')}) for exact commit {commit_sha} "
                  f"({len(verified_jobs)}/9 jobs passed)")
            return

    raise ReleaseError(
        f"No {COMPAT_WORKFLOW} run for exact commit {commit_sha} satisfied all 9 required jobs and steps: "
        + "; ".join(diagnostics)
    )


# ---------------------------------------------------------------------------
# Subcommand 5: check-recovery-run
# ---------------------------------------------------------------------------
def cmd_check_recovery_run(args: argparse.Namespace) -> None:
    validate_tag(args.tag)
    require(bool(re.fullmatch(r"[1-9][0-9]*", str(args.artifact_run_id))),
            f"Invalid artifact_run_id: {args.artifact_run_id!r}")
    require(bool(re.fullmatch(r"[0-9a-f]{40}", args.commit_sha)),
            f"Expected full 40-char commit SHA, got {args.commit_sha!r}")

    api_base = args.github_api_url.rstrip("/")
    headers = gh_headers(args.github_token)
    with requests.Session() as session:
        resp = session.get(
            f"{api_base}/repos/{args.repo}/actions/runs/{args.artifact_run_id}",
            headers=headers,
            timeout=TIMEOUT,
        )
        require(resp.status_code == 200,
                f"Could not retrieve recovery source run {args.artifact_run_id} (HTTP {resp.status_code})")
        run = resp.json()
        run_jobs = paginated_get(
            session,
            f"{api_base}/repos/{args.repo}/actions/runs/{args.artifact_run_id}/jobs?per_page=100",
            headers,
            list_key="jobs",
        )

    require(run.get("repository", {}).get("full_name") == args.repo,
            f"Recovery run repository mismatch: {run.get('repository', {}).get('full_name')!r}")
    require(run.get("path") == RELEASE_WORKFLOW_PATH,
            f"Recovery run workflow mismatch: expected {RELEASE_WORKFLOW_PATH!r}, got {run.get('path')!r}")
    require(run.get("head_sha") == args.commit_sha,
            f"Recovery run commit SHA mismatch: {run.get('head_sha')!r} != {args.commit_sha!r}")
    require(run.get("head_branch") == args.tag,
            f"Recovery run ref mismatch: {run.get('head_branch')!r} != {args.tag!r}")
    require(run.get("status") == "completed",
            f"Recovery source run {args.artifact_run_id} must be completed (status={run.get('status')!r})")
    bundle_jobs = [
        j for j in run_jobs
        if j.get("name") in {"prepare-and-verify", "stage-recovery-bundle"}
        and j.get("status") == "completed"
        and j.get("conclusion") == "success"
    ]
    require(bool(bundle_jobs),
            f"Recovery source run {args.artifact_run_id} has no completed successful "
            "prepare-and-verify or stage-recovery-bundle job")

    print(f"Verified recovery source run {args.artifact_run_id} matches {args.repo} {args.tag} @ {args.commit_sha}")


# ---------------------------------------------------------------------------
# Shared retained-bundle cryptographic verification
# ---------------------------------------------------------------------------
def verify_retained_bundle(bundle_dir: Path, tag: str, commit_sha: str, *,
                           require_notes: bool = False) -> dict:
    version = validate_tag(tag)
    require(bool(re.fullmatch(r"[0-9a-f]{40}", commit_sha)),
            f"Expected full 40-char commit SHA, got {commit_sha!r}")
    manifest_path = bundle_dir / "release-manifest.json"
    require(manifest_path.is_file(), f"Missing release-manifest.json in {bundle_dir}", fatal=True)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    require(manifest.get("schema_version") == 1, "Unsupported release-manifest schema_version", fatal=True)
    require(manifest.get("package_name") == PACKAGE_NAME, "Manifest package_name mismatch", fatal=True)
    require(manifest.get("tag") == tag,
            f"Manifest tag ({manifest.get('tag')!r}) disagrees with expected {tag!r}", fatal=True)
    require(manifest.get("version") == version,
            f"Manifest version ({manifest.get('version')!r}) disagrees with expected {version!r}", fatal=True)
    require(manifest.get("commit_sha") == commit_sha,
            f"Manifest commit_sha ({manifest.get('commit_sha')!r}) disagrees with expected {commit_sha!r}", fatal=True)
    expected_pid = f"{PROJECT_PID}releases/{tag}"
    require(manifest.get("release_pid") == expected_pid,
            f"Manifest release_pid ({manifest.get('release_pid')!r}) disagrees with expected {expected_pid!r}",
            fatal=True)

    verification = manifest.get("verification") or {}
    require(verification.get("cross_distribution_isomorphic") is True
            and (verification.get("twine_and_markdown") or {}).get("twine_strict") == "passed",
            "Manifest does not record passing G05 distribution verification", fatal=True)

    g03 = manifest.get("compatibility_evidence")
    if g03 is not None:
        require(isinstance(g03, dict) and g03.get("head_sha") == commit_sha
                and g03.get("verified_job_count") == 9,
                "Manifest compatibility_evidence disagrees with expected commit or 9 verified jobs", fatal=True)

    artifacts = manifest["artifacts"]
    wheel_info = artifacts["wheel"]
    sdist_info = artifacts["sdist"]
    checksums_info = artifacts["checksums"]
    expected_wheel = f"ontouml_directkg-{version}-py3-none-any.whl"
    expected_sdist = f"ontouml_directkg-{version}.tar.gz"
    require(wheel_info["filename"] == expected_wheel and sdist_info["filename"] == expected_sdist,
            "Manifest artifact filenames disagree with expected package/version", fatal=True)
    require(checksums_info.get("filename") == "SHA256SUMS.txt",
            f"Unexpected checksums filename in manifest: {checksums_info.get('filename')!r}", fatal=True)

    dist_dir = bundle_dir / "dist"
    require(dist_dir.is_dir(), f"Missing dist/ directory in {bundle_dir}", fatal=True)
    actual_dist = sorted(p.name for p in dist_dir.iterdir())
    require(actual_dist == sorted([expected_wheel, expected_sdist]),
            f"Retained dist/ contents mismatch: {actual_dist}", fatal=True)

    for info in (wheel_info, sdist_info):
        fpath = dist_dir / info["filename"]
        require(fpath.is_file() and not fpath.is_symlink(),
                f"Retained distribution must be a regular file: {fpath}", fatal=True)
        data = fpath.read_bytes()
        require(len(data) == info["size"],
                f"Retained {info['filename']} size mismatch: {len(data)} != {info['size']}", fatal=True)
        actual_sha = sha256_bytes(data)
        require(actual_sha == info["sha256"],
                f"Retained {info['filename']} SHA-256 mismatch: {actual_sha} != {info['sha256']}", fatal=True)

    checksums_path = bundle_dir / checksums_info["filename"]
    require(checksums_path.is_file() and not checksums_path.is_symlink(),
            f"Missing {checksums_info['filename']} in {bundle_dir}", fatal=True)
    checksums_bytes = checksums_path.read_bytes()
    require(len(checksums_bytes) == checksums_info["size"]
            and sha256_bytes(checksums_bytes) == checksums_info["sha256"],
            "SHA256SUMS.txt differs from release-manifest.json", fatal=True)
    expected_lines = sorted([
        f"{wheel_info['sha256']}  {wheel_info['filename']}",
        f"{sdist_info['sha256']}  {sdist_info['filename']}",
    ])
    actual_lines = sorted(line.strip() for line in checksums_bytes.decode("utf-8").splitlines() if line.strip())
    require(actual_lines == expected_lines,
            f"SHA256SUMS.txt entries disagree with manifest: {actual_lines}", fatal=True)

    notes_info = manifest.get("release_notes")
    has_bundle_notes = isinstance(notes_info, dict) and bool(notes_info.get("bundle_path"))
    if require_notes:
        require(has_bundle_notes, "Retained release-notes.md missing from release-manifest.json", fatal=True)
    if has_bundle_notes:
        require(notes_info["bundle_path"] == "release-notes.md",
                f"Unexpected release_notes bundle_path: {notes_info['bundle_path']!r}", fatal=True)
        notes_path = bundle_dir / "release-notes.md"
        require(notes_path.is_file() and not notes_path.is_symlink(),
                f"Missing retained release notes {notes_path}", fatal=True)
        notes_bytes = notes_path.read_bytes()
        require(len(notes_bytes) == notes_info["size"]
                and sha256_bytes(notes_bytes) == notes_info["sha256"],
                "Retained release-notes.md differs from release-manifest.json", fatal=True)

    return manifest


def cmd_verify_retained(args: argparse.Namespace) -> None:
    manifest = verify_retained_bundle(
        args.bundle_dir.resolve(), args.tag, args.commit_sha, require_notes=args.require_notes
    )
    print(f"Verified retained bundle for {manifest['package_name']} {manifest['version']} "
          f"(tag={manifest['tag']}, commit={manifest['commit_sha']})")


# ---------------------------------------------------------------------------
# Subcommand 6 & 7: plan-pypi and verify-pypi
# ---------------------------------------------------------------------------
def _expected_pypi_map(manifest: dict) -> dict[str, dict]:
    arts = manifest["artifacts"]
    return {
        arts["wheel"]["filename"]: arts["wheel"],
        arts["sdist"]["filename"]: arts["sdist"],
    }


def _validate_pypi_payload(payload: dict, expected_version: str,
                           expected_files: dict[str, dict]) -> dict[str, dict]:
    """Validate PyPI JSON payload strictly; raises FatalMismatchError on any conflict."""
    info = payload.get("info")
    urls = payload.get("urls")
    require(isinstance(info, dict) and isinstance(urls, list),
            "Malformed PyPI JSON response", fatal=True)
    require(canonicalize_name(str(info.get("name", "")), validate=True) == PACKAGE_NAME,
            f"PyPI package name mismatch: {info.get('name')!r}", fatal=True)
    require(info.get("version") == expected_version,
            f"PyPI version mismatch: {info.get('version')!r} != {expected_version!r}", fatal=True)
    require(not info.get("yanked", False),
            f"PyPI release {expected_version} is marked yanked", fatal=True)

    remote_by_name: dict[str, dict] = {}
    for entry in urls:
        fname = entry.get("filename")
        require(isinstance(fname, str) and fname in expected_files,
                f"Unexpected remote file on PyPI for {expected_version}: {fname!r}", fatal=True)
        require(fname not in remote_by_name,
                f"Duplicate remote file entry on PyPI: {fname!r}", fatal=True)
        require(not entry.get("yanked", False),
                f"Remote PyPI file {fname!r} is marked yanked", fatal=True)
        exp = expected_files[fname]
        remote_sha = (entry.get("digests") or {}).get("sha256")
        remote_size = entry.get("size")
        require(remote_sha == exp["sha256"],
                f"Remote PyPI SHA-256 mismatch for {fname}: remote={remote_sha} != retained={exp['sha256']}. "
                "Do not rebuild or overwrite same-version artifacts; owner investigation required.",
                fatal=True)
        require(remote_size == exp["size"],
                f"Remote PyPI size mismatch for {fname}: remote={remote_size} != retained={exp['size']}",
                fatal=True)
        require(isinstance(entry.get("url"), str) and bool(entry["url"]),
                f"Missing download URL for remote PyPI file {fname}", fatal=True)
        remote_by_name[fname] = entry

    return remote_by_name


def _validate_download_url(url: str, base_url: str) -> None:
    parsed = urlsplit(url)
    base_parsed = urlsplit(base_url)
    is_local_sim = base_parsed.hostname in ("127.0.0.1", "localhost")
    allowed = ("https", "http") if is_local_sim else ("https",)
    require(parsed.scheme in allowed and bool(parsed.netloc),
            f"Refusing unsafe download URL: {url!r}", fatal=True)


def cmd_plan_pypi(args: argparse.Namespace) -> None:
    bundle_dir = args.bundle_dir.resolve()
    manifest = verify_retained_bundle(bundle_dir, args.tag, args.commit_sha)
    version = manifest["version"]
    expected_files = _expected_pypi_map(manifest)
    pypi_base = args.pypi_base_url.rstrip("/")
    api_url = f"{pypi_base}/pypi/{PACKAGE_NAME}/{version}/json"

    with requests.Session() as session:
        if args.verify_tag_ref:
            verify_github_tag_ref(
                session,
                args.github_api_url.rstrip("/"),
                args.repo,
                args.tag,
                args.commit_sha,
                gh_headers(args.github_token),
            )
        try:
            resp = session.get(api_url, headers={"Accept": "application/json"}, timeout=TIMEOUT)
        except requests.RequestException as exc:
            raise ReleaseError(f"Uncertain remote PyPI state (network error querying {api_url}): {exc}") from exc

    if resp.status_code == 404:
        present: dict[str, dict] = {}
        missing = sorted(expected_files)
        action = "upload"
    elif resp.status_code == 200:
        present = _validate_pypi_payload(resp.json(), version, expected_files)
        missing = sorted(set(expected_files) - set(present))
        if not missing:
            action = "already-complete"
        else:
            action = "resume-partial"
    else:
        raise ReleaseError(
            f"Uncertain remote PyPI state: HTTP {resp.status_code} from {api_url}: {resp.text[:300]}"
        )

    upload_dir = args.upload_dir.resolve()
    if upload_dir.exists():
        shutil.rmtree(upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)

    staged: list[str] = []
    for fname in missing:
        src = bundle_dir / "dist" / fname
        dst = upload_dir / fname
        shutil.copy2(src, dst)
        require(sha256_file(dst) == expected_files[fname]["sha256"],
                f"Staged upload file {fname} SHA-256 verification failed", fatal=True)
        staged.append(fname)

    plan = {
        "action": action,
        "package_name": PACKAGE_NAME,
        "version": version,
        "tag": args.tag,
        "commit_sha": args.commit_sha,
        "pypi_release_url": f"{pypi_base}/project/{PACKAGE_NAME}/{version}/",
        "already_present_files": sorted(present),
        "upload_files": staged,
        "planned_at_utc": utc_now(),
    }
    write_json(args.plan_output, plan)
    write_github_outputs(args.github_output, {
        "action": action,
        "upload_count": str(len(staged)),
        "pypi_release_url": plan["pypi_release_url"],
    })
    print(f"PyPI plan: action={action}; already_present={plan['already_present_files']}; to_upload={staged}")


def verify_pypi_live(bundle_dir: Path, tag: str, commit_sha: str, *,
                     pypi_base_url: str, max_attempts: int = 12,
                     retry_delay: float = 10.0) -> dict:
    manifest = verify_retained_bundle(bundle_dir, tag, commit_sha)
    version = manifest["version"]
    expected_files = _expected_pypi_map(manifest)
    pypi_base = pypi_base_url.rstrip("/")
    api_url = f"{pypi_base}/pypi/{PACKAGE_NAME}/{version}/json"

    last_error = "PyPI release not yet visible"
    with requests.Session() as session:
        for attempt in range(1, max_attempts + 1):
            try:
                resp = session.get(api_url, headers={"Accept": "application/json"}, timeout=TIMEOUT)
            except requests.RequestException as exc:
                last_error = f"network error: {exc}"
            else:
                if resp.status_code == 200:
                    remote_by_name = _validate_pypi_payload(resp.json(), version, expected_files)
                    if set(remote_by_name) == set(expected_files):
                        verified_files = {}
                        download_incomplete = False
                        for fname in sorted(expected_files):
                            dl_url = remote_by_name[fname]["url"]
                            _validate_download_url(dl_url, pypi_base)
                            try:
                                dl = session.get(dl_url, timeout=TIMEOUT)
                            except requests.RequestException as exc:
                                last_error = f"download network error for {fname}: {exc}"
                                download_incomplete = True
                                break
                            if dl.status_code in (404, 429) or dl.status_code >= 500:
                                last_error = f"transient HTTP {dl.status_code} downloading {fname}"
                                download_incomplete = True
                                break
                            require(dl.status_code == 200,
                                    f"Failed downloading {fname} from PyPI (HTTP {dl.status_code})", fatal=True)
                            actual_sha = sha256_bytes(dl.content)
                            actual_size = len(dl.content)
                            exp = expected_files[fname]
                            require(actual_sha == exp["sha256"] and actual_size == exp["size"],
                                    f"Downloaded PyPI file {fname} hash/size mismatch: "
                                    f"sha256={actual_sha} (expected {exp['sha256']}), "
                                    f"size={actual_size} (expected {exp['size']})",
                                    fatal=True)
                            verified_files[fname] = {
                                "url": dl_url,
                                "size": actual_size,
                                "sha256": actual_sha,
                            }
                        if not download_incomplete:
                            return {
                                "package_name": PACKAGE_NAME,
                                "version": version,
                                "tag": tag,
                                "commit_sha": commit_sha,
                                "pypi_json_url": api_url,
                                "pypi_release_url": f"{pypi_base}/project/{PACKAGE_NAME}/{version}/",
                                "files": verified_files,
                                "verified_at_utc": utc_now(),
                            }
                    else:
                        missing = sorted(set(expected_files) - set(remote_by_name))
                        last_error = f"incomplete PyPI file list; missing {missing}"
                elif resp.status_code in (404, 429) or resp.status_code >= 500:
                    last_error = f"HTTP {resp.status_code} from {api_url}"
                else:
                    raise FatalMismatchError(
                        f"Unexpected HTTP {resp.status_code} from PyPI {api_url}: {resp.text[:300]}"
                    )

            if attempt < max_attempts:
                time.sleep(retry_delay)

    raise ReleaseError(f"PyPI verification failed after {max_attempts} attempt(s): {last_error}")


def cmd_verify_pypi(args: argparse.Namespace) -> None:
    result = verify_pypi_live(
        args.bundle_dir.resolve(),
        args.tag,
        args.commit_sha,
        pypi_base_url=args.pypi_base_url,
        max_attempts=args.max_attempts,
        retry_delay=args.retry_delay,
    )
    write_json(args.output, result)
    print(f"Verified live PyPI publication: {result['pypi_release_url']} "
          f"(files={sorted(result['files'])})")


# ---------------------------------------------------------------------------
# Subcommand 8 & 9: publish-github-release and verify-published
# ---------------------------------------------------------------------------
def verify_github_tag_ref(session: requests.Session, api_base: str, repo: str,
                          tag: str, expected_commit_sha: str, headers: dict[str, str]) -> dict:
    resp = session.get(f"{api_base}/repos/{repo}/git/ref/tags/{tag}", headers=headers, timeout=TIMEOUT)
    require(resp.status_code == 200,
            f"GitHub tag ref refs/tags/{tag} not found (HTTP {resp.status_code})", fatal=True)
    ref_obj = resp.json().get("object") or {}
    obj_type = ref_obj.get("type")
    obj_sha = ref_obj.get("sha")
    if obj_type == "tag":
        tag_resp = session.get(f"{api_base}/repos/{repo}/git/tags/{obj_sha}", headers=headers, timeout=TIMEOUT)
        require(tag_resp.status_code == 200,
                f"Failed to dereference annotated tag {tag} ({obj_sha})", fatal=True)
        resolved = (tag_resp.json().get("object") or {}).get("sha")
    elif obj_type == "commit":
        resolved = obj_sha
    else:
        raise FatalMismatchError(f"Unsupported GitHub tag object type {obj_type!r} for {tag}")

    require(resolved == expected_commit_sha,
            f"GitHub tag refs/tags/{tag} resolves to {resolved!r}, expected {expected_commit_sha!r}",
            fatal=True)
    return {"tag": tag, "object_type": obj_type, "object_sha": obj_sha, "commit_sha": resolved}


def build_release_body(bundle_dir: Path, manifest: dict, pypi_verification: dict,
                       workflow_run_url: str | None) -> str:
    notes_info = manifest.get("release_notes") or {}
    bundle_notes = notes_info.get("bundle_path")
    require(bool(bundle_notes), "Retained release notes missing from manifest", fatal=True)
    reviewed_notes = (bundle_dir / bundle_notes).read_text(encoding="utf-8").rstrip()

    arts = manifest["artifacts"]
    wheel = arts["wheel"]
    sdist = arts["sdist"]
    checksums = arts["checksums"]
    g03 = manifest.get("compatibility_evidence") or {}
    g03_line = (
        f"- **Compatibility evidence (G03):** {g03.get('html_url')} "
        f"({g03.get('verified_job_count')}/9 jobs verified on `{g03.get('head_sha')}`)"
        if g03.get("html_url")
        else "- **Compatibility evidence (G03):** recorded in release manifest"
    )
    run_line = (
        f"- **Publication workflow run:** {workflow_run_url}"
        if workflow_run_url
        else "- **Publication workflow run:** local rehearsal"
    )
    appendix = "\n".join([
        "",
        "---",
        "",
        "## Release Verification and Traceability",
        "",
        f"- **Software version:** `{manifest['version']}`",
        f"- **Release tag:** `{manifest['tag']}`",
        f"- **Source commit:** `{manifest['commit_sha']}`",
        f"- **Version-specific PID:** `{manifest['release_pid']}`",
        f"- **Verified PyPI release:** {pypi_verification['pypi_release_url']}",
        f"- **PyPI verification timestamp (UTC):** `{pypi_verification['verified_at_utc']}`",
        g03_line,
        run_line,
        "",
        "| Asset | Size (bytes) | SHA-256 |",
        "| --- | ---: | --- |",
        f"| `{wheel['filename']}` | {wheel['size']} | `{wheel['sha256']}` |",
        f"| `{sdist['filename']}` | {sdist['size']} | `{sdist['sha256']}` |",
        f"| `{checksums['filename']}` | {checksums['size']} | `{checksums['sha256']}` |",
        "",
    ])
    return reviewed_notes + "\n" + appendix


def _expected_github_assets(bundle_dir: Path, manifest: dict) -> dict[str, tuple[Path, dict]]:
    arts = manifest["artifacts"]
    return {
        arts["wheel"]["filename"]: (bundle_dir / "dist" / arts["wheel"]["filename"], arts["wheel"]),
        arts["sdist"]["filename"]: (bundle_dir / "dist" / arts["sdist"]["filename"], arts["sdist"]),
        arts["checksums"]["filename"]: (bundle_dir / arts["checksums"]["filename"], arts["checksums"]),
    }


def _verify_existing_github_assets(session: requests.Session, api_base: str, repo: str,
                                   release: dict, expected_assets: dict[str, tuple[Path, dict]],
                                   token: str | None) -> dict[str, dict]:
    """Download and verify SHA-256 of every existing asset on the GitHub Release."""
    existing_by_name: dict[str, dict] = {}
    for asset in release.get("assets") or []:
        name = asset.get("name")
        require(isinstance(name, str) and name in expected_assets,
                f"Unexpected existing GitHub Release asset: {name!r}. Owner investigation required.",
                fatal=True)
        require(name not in existing_by_name,
                f"Duplicate GitHub Release asset name: {name!r}", fatal=True)
        asset_id = asset.get("id")
        require(asset_id is not None, f"Missing asset id for {name!r}", fatal=True)

        dl_headers = gh_headers(token, accept="application/octet-stream")
        dl = session.get(
            f"{api_base}/repos/{repo}/releases/assets/{asset_id}",
            headers=dl_headers,
            timeout=TIMEOUT,
            allow_redirects=True,
        )
        require(dl.status_code == 200,
                f"Failed to download GitHub Release asset {name!r} (HTTP {dl.status_code})")
        _, exp_meta = expected_assets[name]
        actual_sha = sha256_bytes(dl.content)
        actual_size = len(dl.content)
        require(actual_sha == exp_meta["sha256"] and actual_size == exp_meta["size"],
                f"Mismatched published GitHub Release asset {name!r}: "
                f"remote sha256={actual_sha} size={actual_size} != "
                f"retained sha256={exp_meta['sha256']} size={exp_meta['size']}. "
                "Do not replace published assets; owner investigation required.",
                fatal=True)
        existing_by_name[name] = {
            "id": asset_id,
            "name": name,
            "size": actual_size,
            "sha256": actual_sha,
            "browser_download_url": asset.get("browser_download_url"),
        }
    return existing_by_name


def _upload_github_asset(session: requests.Session, upload_url_template: str,
                         filename: str, filepath: Path, token: str | None) -> dict:
    base_upload = re.sub(r"\{[^}]*\}", "", upload_url_template)
    headers = gh_headers(token, accept="application/vnd.github+json")
    headers["Content-Type"] = "application/octet-stream"
    resp = session.post(
        base_upload,
        params={"name": filename},
        headers=headers,
        data=filepath.read_bytes(),
        timeout=(10, 60),
    )
    require(resp.status_code in (200, 201),
            f"Failed uploading GitHub Release asset {filename!r} (HTTP {resp.status_code}): {resp.text[:300]}")
    return resp.json()


def _verify_release_body_traceability(release: dict, manifest: dict) -> None:
    body = release.get("body") or ""
    arts = manifest["artifacts"]
    require(manifest["tag"] in body
            and arts["wheel"]["sha256"] in body
            and arts["sdist"]["sha256"] in body,
            f"GitHub Release {release.get('id')} body lacks required tag/artifact SHA-256 traceability",
            fatal=True)


def cmd_publish_github_release(args: argparse.Namespace) -> None:
    bundle_dir = args.bundle_dir.resolve()
    manifest = verify_retained_bundle(bundle_dir, args.tag, args.commit_sha, require_notes=True)

    # Mandatory precondition: live PyPI verification must succeed before touching GitHub Releases.
    pypi_verification = verify_pypi_live(
        bundle_dir,
        args.tag,
        args.commit_sha,
        pypi_base_url=args.pypi_base_url,
        max_attempts=args.pypi_max_attempts,
        retry_delay=args.pypi_retry_delay,
    )

    api_base = args.github_api_url.rstrip("/")
    repo = args.repo
    headers = gh_headers(args.github_token)
    expected_assets = _expected_github_assets(bundle_dir, manifest)

    with requests.Session() as session:
        tag_ref = verify_github_tag_ref(session, api_base, repo, args.tag, args.commit_sha, headers)

        releases = paginated_get(session, f"{api_base}/repos/{repo}/releases?per_page=100", headers)
        matching = [r for r in releases if r.get("tag_name") == args.tag]
        require(len(matching) <= 1,
                f"Duplicate GitHub Releases detected for tag {args.tag}: {[r.get('id') for r in matching]}",
                fatal=True)

        body = build_release_body(bundle_dir, manifest, pypi_verification, args.workflow_run_url)
        release_name = f"OntoUML DirectKG {args.tag}"

        if not matching:
            action = "created"
            create_resp = session.post(
                f"{api_base}/repos/{repo}/releases",
                headers=headers,
                json={
                    "tag_name": args.tag,
                    "target_commitish": args.commit_sha,
                    "name": release_name,
                    "body": body,
                    "draft": True,
                    "prerelease": False,
                },
                timeout=TIMEOUT,
            )
            require(create_resp.status_code == 201,
                    f"Failed to create draft GitHub Release (HTTP {create_resp.status_code}): {create_resp.text[:300]}")
            release = create_resp.json()
            missing_names = sorted(expected_assets)
            uploaded_names: list[str] = []
        else:
            release = matching[0]
            require(release.get("prerelease") is False,
                    f"Existing GitHub Release {release.get('id')} for {args.tag} is marked prerelease",
                    fatal=True)
            existing_verified = _verify_existing_github_assets(
                session, api_base, repo, release, expected_assets, args.github_token
            )
            missing_names = sorted(set(expected_assets) - set(existing_verified))
            uploaded_names = []
            if not missing_names and not release.get("draft", False):
                action = "already-complete"
            else:
                action = "resumed-partial"

        for fname in missing_names:
            fpath, _ = expected_assets[fname]
            _upload_github_asset(session, release["upload_url"], fname, fpath, args.github_token)
            uploaded_names.append(fname)

        # Re-fetch release and verify every asset BEFORE publishing a draft.
        refetch = session.get(
            f"{api_base}/repos/{repo}/releases/{release['id']}",
            headers=headers,
            timeout=TIMEOUT,
        )
        require(refetch.status_code == 200,
                f"Failed to re-fetch GitHub Release {release['id']} (HTTP {refetch.status_code})")
        release = refetch.json()
        verified_assets = _verify_existing_github_assets(
            session, api_base, repo, release, expected_assets, args.github_token
        )
        require(set(verified_assets) == set(expected_assets),
                f"GitHub Release assets still incomplete: {sorted(verified_assets)}", fatal=True)

        if release.get("draft", False):
            pub_resp = session.patch(
                f"{api_base}/repos/{repo}/releases/{release['id']}",
                headers=headers,
                json={
                    "target_commitish": args.commit_sha,
                    "draft": False,
                    "prerelease": False,
                    "name": release_name,
                    "body": body,
                    "make_latest": "true",
                },
                timeout=TIMEOUT,
            )
            require(pub_resp.status_code == 200,
                    f"Failed to publish GitHub Release {release['id']} (HTTP {pub_resp.status_code}): "
                    f"{pub_resp.text[:300]}")
            release = pub_resp.json()

        # Final post-publish read-back verification.
        final_resp = session.get(
            f"{api_base}/repos/{repo}/releases/{release['id']}",
            headers=headers,
            timeout=TIMEOUT,
        )
        require(final_resp.status_code == 200,
                f"Failed final GitHub Release read-back (HTTP {final_resp.status_code})")
        final_release = final_resp.json()
        require(final_release.get("draft") is False and final_release.get("prerelease") is False,
                "Final GitHub Release must be published (non-draft, non-prerelease)", fatal=True)
        require(final_release.get("tag_name") == args.tag,
                f"Final GitHub Release tag mismatch: {final_release.get('tag_name')!r}", fatal=True)
        _verify_release_body_traceability(final_release, manifest)
        final_assets = _verify_existing_github_assets(
            session, api_base, repo, final_release, expected_assets, args.github_token
        )
        require(set(final_assets) == set(expected_assets),
                "Final GitHub Release asset set mismatch", fatal=True)

        # Cross-verify wheel and sdist hashes match PyPI live verification.
        for pkg_key in ("wheel", "sdist"):
            fname = manifest["artifacts"][pkg_key]["filename"]
            require(final_assets[fname]["sha256"] == pypi_verification["files"][fname]["sha256"],
                    f"Cross-destination SHA-256 mismatch for {fname}", fatal=True)

    result = {
        "action": action,
        "uploaded_assets": uploaded_names,
        "release_id": final_release["id"],
        "html_url": final_release.get("html_url"),
        "tag_ref": tag_ref,
        "pypi_verification": pypi_verification,
        "assets": final_assets,
        "verified_at_utc": utc_now(),
    }
    write_json(args.output, result)
    print(f"GitHub Release {action}: {final_release.get('html_url')} "
          f"(uploaded={uploaded_names}, verified={sorted(final_assets)})")


def verify_release_pid(session: requests.Session, tag: str, pid_base: str, expected_target: str) -> dict:
    pid_url = f"{pid_base.rstrip('/')}/releases/{tag}"
    resp = session.get(pid_url, allow_redirects=False, timeout=TIMEOUT)
    require(resp.status_code == 302,
            f"Release PID {pid_url} returned HTTP {resp.status_code}, expected HTTP 302")
    location = resp.headers.get("Location", "")
    require(location == expected_target,
            f"Release PID {pid_url} redirected to {location!r}, expected {expected_target!r}")
    return {"pid_url": pid_url, "status": resp.status_code, "location": location}


def cmd_verify_published(args: argparse.Namespace) -> None:
    bundle_dir = args.bundle_dir.resolve()
    manifest = verify_retained_bundle(bundle_dir, args.tag, args.commit_sha)
    pypi_verification = verify_pypi_live(
        bundle_dir,
        args.tag,
        args.commit_sha,
        pypi_base_url=args.pypi_base_url,
        max_attempts=args.pypi_max_attempts,
        retry_delay=args.pypi_retry_delay,
    )

    api_base = args.github_api_url.rstrip("/")
    repo = args.repo
    headers = gh_headers(args.github_token)
    expected_assets = _expected_github_assets(bundle_dir, manifest)

    with requests.Session() as session:
        tag_ref = verify_github_tag_ref(session, api_base, repo, args.tag, args.commit_sha, headers)
        releases = paginated_get(session, f"{api_base}/repos/{repo}/releases?per_page=100", headers)
        matching = [r for r in releases if r.get("tag_name") == args.tag]
        require(len(matching) == 1,
                f"Expected exactly 1 GitHub Release for {args.tag}, found {len(matching)}", fatal=True)
        rel = matching[0]
        require(rel.get("draft") is False and rel.get("prerelease") is False,
                f"GitHub Release for {args.tag} is not published", fatal=True)
        _verify_release_body_traceability(rel, manifest)
        assets = _verify_existing_github_assets(session, api_base, repo, rel, expected_assets, args.github_token)
        require(set(assets) == set(expected_assets),
                f"GitHub Release assets incomplete: {sorted(assets)}", fatal=True)
        for pkg_key in ("wheel", "sdist"):
            fname = manifest["artifacts"][pkg_key]["filename"]
            require(assets[fname]["sha256"] == pypi_verification["files"][fname]["sha256"],
                    f"Cross-destination SHA-256 mismatch for {fname}", fatal=True)

        pid_result = None
        if args.check_pid:
            expected_target = f"https://github.com/{repo}/releases/tag/{args.tag}"
            pid_result = verify_release_pid(session, args.tag, args.pid_base_url, expected_target)

    summary = {
        "tag": args.tag,
        "version": manifest["version"],
        "commit_sha": args.commit_sha,
        "tag_ref": tag_ref,
        "pypi": pypi_verification,
        "github_release": {
            "id": rel["id"],
            "html_url": rel.get("html_url"),
            "assets": assets,
        },
        "pid": pid_result,
        "verified_at_utc": utc_now(),
    }
    write_json(args.output, summary)
    print(f"Verified published release {args.tag}: PyPI + GitHub Release assets match retained SHA-256 digests.")


# ---------------------------------------------------------------------------
# CLI wiring
# ---------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("fetch-routes")
    p.add_argument("--output-file", type=Path, required=True)
    p.add_argument("--meta-output", type=Path, required=True)
    p.add_argument("--github-api-url", default="https://api.github.com")
    p.add_argument("--github-token", default=None)
    p.set_defaults(func=cmd_fetch_routes)

    p = sub.add_parser("check-source")
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--tag", required=True)
    p.add_argument("--require-main-ancestor", action="store_true")
    p.add_argument("--main-ref", default="refs/remotes/origin/main")
    p.add_argument("--output", type=Path, default=None)
    p.add_argument("--github-output", type=Path, default=None)
    p.set_defaults(func=cmd_check_source)

    p = sub.add_parser("check-notes")
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--tag", required=True)
    p.add_argument("--notes-path", type=Path, default=None)
    p.add_argument("--snapshot-output", type=Path, default=None)
    p.add_argument("--output", type=Path, default=None)
    p.set_defaults(func=cmd_check_notes)

    p = sub.add_parser("check-g03")
    p.add_argument("--repo", default=REPOSITORY)
    p.add_argument("--commit-sha", required=True)
    p.add_argument("--github-api-url", default="https://api.github.com")
    p.add_argument("--github-token", default=None)
    p.add_argument("--output", type=Path, default=None)
    p.set_defaults(func=cmd_check_g03)

    p = sub.add_parser("check-recovery-run")
    p.add_argument("--repo", default=REPOSITORY)
    p.add_argument("--tag", required=True)
    p.add_argument("--commit-sha", required=True)
    p.add_argument("--artifact-run-id", required=True)
    p.add_argument("--github-api-url", default="https://api.github.com")
    p.add_argument("--github-token", default=None)
    p.set_defaults(func=cmd_check_recovery_run)

    p = sub.add_parser("verify-retained")
    p.add_argument("--bundle-dir", type=Path, required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--commit-sha", required=True)
    p.add_argument("--require-notes", action="store_true")
    p.set_defaults(func=cmd_verify_retained)

    p = sub.add_parser("plan-pypi")
    p.add_argument("--bundle-dir", type=Path, required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--commit-sha", required=True)
    p.add_argument("--upload-dir", type=Path, required=True)
    p.add_argument("--pypi-base-url", default="https://pypi.org")
    p.add_argument("--verify-tag-ref", action="store_true")
    p.add_argument("--repo", default=REPOSITORY)
    p.add_argument("--github-api-url", default="https://api.github.com")
    p.add_argument("--github-token", default=None)
    p.add_argument("--plan-output", type=Path, default=None)
    p.add_argument("--github-output", type=Path, default=None)
    p.set_defaults(func=cmd_plan_pypi)

    p = sub.add_parser("verify-pypi")
    p.add_argument("--bundle-dir", type=Path, required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--commit-sha", required=True)
    p.add_argument("--pypi-base-url", default="https://pypi.org")
    p.add_argument("--max-attempts", type=int, default=12)
    p.add_argument("--retry-delay", type=float, default=10.0)
    p.add_argument("--output", type=Path, default=None)
    p.set_defaults(func=cmd_verify_pypi)

    p = sub.add_parser("publish-github-release")
    p.add_argument("--bundle-dir", type=Path, required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--commit-sha", required=True)
    p.add_argument("--repo", default=REPOSITORY)
    p.add_argument("--github-api-url", default="https://api.github.com")
    p.add_argument("--github-token", default=None)
    p.add_argument("--pypi-base-url", default="https://pypi.org")
    p.add_argument("--pypi-max-attempts", type=int, default=6)
    p.add_argument("--pypi-retry-delay", type=float, default=5.0)
    p.add_argument("--workflow-run-url", default=None)
    p.add_argument("--output", type=Path, default=None)
    p.set_defaults(func=cmd_publish_github_release)

    p = sub.add_parser("verify-published")
    p.add_argument("--bundle-dir", type=Path, required=True)
    p.add_argument("--tag", required=True)
    p.add_argument("--commit-sha", required=True)
    p.add_argument("--repo", default=REPOSITORY)
    p.add_argument("--github-api-url", default="https://api.github.com")
    p.add_argument("--github-token", default=None)
    p.add_argument("--pypi-base-url", default="https://pypi.org")
    p.add_argument("--pypi-max-attempts", type=int, default=6)
    p.add_argument("--pypi-retry-delay", type=float, default=5.0)
    p.add_argument("--check-pid", action="store_true")
    p.add_argument("--pid-base-url", default=PROJECT_PID)
    p.add_argument("--output", type=Path, default=None)
    p.set_defaults(func=cmd_verify_published)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        args.func(args)
    except (ReleaseError, requests.RequestException, OSError, KeyError, ValueError, json.JSONDecodeError) as exc:
        parser.exit(1, f"Release step failed: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
