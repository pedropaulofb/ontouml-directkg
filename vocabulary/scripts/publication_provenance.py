"""Standard-library-only provenance verification and staging for D89-02 workflows.

Executed with the runner's system python3 before actions/setup-python or pip
install, so this module must never import third-party packages or build.py.
"""
from __future__ import annotations

import argparse
import os
import re
import stat
import subprocess
import sys
import tempfile
from pathlib import Path


CANONICAL_REPOSITORY = "pedropaulofb/ontouml-directkg"
CANONICAL_ORIGINS = frozenset({
    "https://github.com/pedropaulofb/ontouml-directkg",
    "git@github.com:pedropaulofb/ontouml-directkg",
})
TRUSTED_MAIN_REF = "refs/remotes/origin/main"
MAIN_REF = "refs/heads/main"
MAIN_FETCH_REFSPEC = "refs/heads/main:refs/remotes/origin/main"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
ZERO_SHA = "0" * 40
DOCS_WORKFLOW_PATH = ".github/workflows/docs.yml"
CALLER_WORKFLOW_PATH = ".github/workflows/publish-vocabulary.yml"
DOCS_WORKFLOW_ID = f"{CANONICAL_REPOSITORY}/{DOCS_WORKFLOW_PATH}"
CALLER_WORKFLOW_ID = f"{CANONICAL_REPOSITORY}/{CALLER_WORKFLOW_PATH}"
LATEST_ALLOWED_PATHS = frozenset({
    "vocabulary/latest/index.html",
    "vocabulary/latest/dkgm-vocabulary.ttl",
})
VERSIONED_HTML_RE = re.compile(
    r"^vocabulary/versioned/dkgm-vocabulary-v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.html$"
)
VERSIONED_TTL_RE = re.compile(
    r"^vocabulary/versioned/dkgm-vocabulary-v(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.ttl$"
)
STAGE_PREFIX = "directkg-verify-"
ARTIFACT_DIRS = ("vocabulary/latest", "vocabulary/versioned")


class ProvenanceError(RuntimeError):
    """Raised when publication provenance or staging invariants fail."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ProvenanceError(message)


def _has_control_or_space(value: str) -> bool:
    return any(ch.isspace() or ord(ch) < 32 or ord(ch) == 127 for ch in value)


def _validate_sha(value: str, label: str) -> str:
    _require(isinstance(value, str) and SHA_RE.fullmatch(value) is not None,
             f"{label}: expected a 40-character lowercase hexadecimal SHA")
    return value


def _validate_safe_repo_path(path: str) -> str:
    _require(bool(path), "Empty repository path in Git output")
    _require(not any(ord(ch) < 32 or ord(ch) == 127 or ch == "\\" for ch in path),
             f"Unsafe control character or backslash in path: {path!r}")
    _require(not path.startswith("/") and not path.endswith("/"),
             f"Path must be relative without leading/trailing slash: {path!r}")
    segments = path.split("/")
    _require(all(seg not in ("", ".", "..") for seg in segments),
             f"Unsafe segment in repository path: {path!r}")
    return path


def _git(*args: str) -> bytes:
    proc = subprocess.run(
        ["git", *args],
        shell=False,
        capture_output=True,
    )
    if proc.returncode != 0:
        detail = proc.stderr.decode("utf-8", errors="replace").strip()
        raise ProvenanceError(f"git {' '.join(args)} failed ({proc.returncode}): {detail}")
    return proc.stdout


def _validate_canonical_origin() -> None:
    raw = _git("config", "--get", "remote.origin.url").decode("utf-8", errors="strict").strip()
    origin = raw.removesuffix(".git")
    _require(origin in CANONICAL_ORIGINS,
             f"Untrusted origin URL: expected canonical DirectKG repository, observed {raw!r}")


def _validate_non_shallow() -> None:
    shallow = _git("rev-parse", "--is-shallow-repository").decode("utf-8", errors="strict").strip()
    _require(shallow == "false", "Repository checkout must be non-shallow")


def _validate_clean_worktree() -> None:
    status = _git("status", "--porcelain", "--untracked-files=all")
    _require(status == b"", "Working tree must be clean with no untracked files")


def _rev_parse_commit(ref: str) -> str:
    sha = _git("rev-parse", "--verify", f"{ref}^{{commit}}").decode("utf-8", errors="strict").strip()
    return _validate_sha(sha, f"commit {ref}")


def _fetch_trusted_main() -> str:
    _git("fetch", "--no-tags", "--force", "origin", MAIN_FETCH_REFSPEC)
    return _rev_parse_commit(TRUSTED_MAIN_REF)


def _first_parent_commits(tip_sha: str) -> set[str]:
    output = _git("rev-list", "--first-parent", tip_sha).decode("utf-8", errors="strict")
    return {line.strip() for line in output.splitlines() if line.strip()}


def _resolve_mode_and_target(
    *,
    repository: str,
    workflow_ref: str,
    event_name: str,
    github_ref: str,
    event_sha: str,
    input_source_ref: str,
) -> tuple[str, str]:
    _require(repository == CANONICAL_REPOSITORY,
             f"GITHUB_REPOSITORY must be {CANONICAL_REPOSITORY!r}, observed {repository!r}")
    workflow_id, sep, ref_suffix = workflow_ref.partition("@")
    _require(sep == "@", f"GITHUB_WORKFLOW_REF missing '@' separator: {workflow_ref!r}")
    _require(bool(ref_suffix), "GITHUB_WORKFLOW_REF has an empty ref suffix")
    _require(not _has_control_or_space(ref_suffix),
             "GITHUB_WORKFLOW_REF ref suffix contains whitespace or control characters")
    _validate_sha(event_sha, "GITHUB_SHA")

    if workflow_id == DOCS_WORKFLOW_ID:
        _require(event_name == "workflow_dispatch",
                 f"Direct docs workflow requires workflow_dispatch, observed {event_name!r}")
        _require(input_source_ref == "",
                 "Direct docs workflow must have an empty INPUT_SOURCE_REF")
        return "direct", event_sha

    if workflow_id == CALLER_WORKFLOW_ID:
        _require(event_name in {"push", "workflow_dispatch"},
                 f"Reusable caller requires push or workflow_dispatch, observed {event_name!r}")
        _require(github_ref == MAIN_REF,
                 f"Reusable caller requires {MAIN_REF!r}, observed {github_ref!r}")
        _require(bool(input_source_ref),
                 "Reusable caller requires a nonempty INPUT_SOURCE_REF commit SHA")
        target_sha = _validate_sha(input_source_ref, "INPUT_SOURCE_REF")
        return "reusable", target_sha

    raise ProvenanceError(f"Unauthorized GITHUB_WORKFLOW_REF workflow identity: {workflow_id!r}")


def _list_artifact_tree(commit_sha: str, *directories: str) -> dict[str, str]:
    raw = _git("ls-tree", "-r", "-z", commit_sha, "--", *directories)
    entries: dict[str, str] = {}
    if not raw:
        return entries
    _require(raw.endswith(b"\0"), "Malformed ls-tree -z output (missing trailing NUL)")
    for record in raw[:-1].split(b"\0"):
        _require(bool(record), "Empty record in ls-tree -z output")
        _require(b"\t" in record, f"Malformed ls-tree record: {record!r}")
        meta_bytes, path_bytes = record.split(b"\t", 1)
        meta = meta_bytes.decode("utf-8", errors="strict").split(" ")
        _require(len(meta) == 3, f"Malformed ls-tree metadata: {meta_bytes!r}")
        mode, kind, sha = meta
        path = _validate_safe_repo_path(path_bytes.decode("utf-8", errors="strict"))
        _require(path not in entries, f"Duplicate path in ls-tree output: {path!r}")
        _require(mode == "100644" and kind == "blob",
                 f"{path}: expected 100644 blob, observed {mode} {kind}")
        _validate_sha(sha, f"blob {path}")
        entries[path] = sha
    return entries


def _versioned_ttl_map(tree: dict[str, str]) -> dict[str, str]:
    return {path: sha for path, sha in tree.items() if VERSIONED_TTL_RE.fullmatch(path)}


def _validate_child_delta(event_sha: str, target_sha: str) -> None:
    resolved_target = _rev_parse_commit(target_sha)
    _require(resolved_target == target_sha, "Target commit SHA did not resolve to itself")

    parents_line = _git("rev-list", "--parents", "-n", "1", target_sha).decode("utf-8", errors="strict").strip()
    parts = parents_line.split()
    _require(len(parts) == 2 and parts[0] == target_sha and parts[1] == event_sha,
             f"Target commit {target_sha} must have exactly one parent equal to {event_sha}")

    raw_delta = _git(
        "diff-tree", "--no-commit-id", "--no-renames", "-r", "--raw", "-z", "--no-abbrev",
        event_sha, target_sha,
    )
    _require(bool(raw_delta), f"Delta between {event_sha} and {target_sha} must be nonempty")
    _require(raw_delta.endswith(b"\0"), "Malformed diff-tree -z output (missing trailing NUL)")
    tokens = raw_delta[:-1].split(b"\0")
    _require(len(tokens) >= 2 and len(tokens) % 2 == 0,
             "Malformed diff-tree -z record count")

    event_versioned = _list_artifact_tree(event_sha, "vocabulary/versioned")
    event_ttls = _versioned_ttl_map(event_versioned)

    seen_paths: set[str] = set()
    for index in range(0, len(tokens), 2):
        header = tokens[index].decode("utf-8", errors="strict")
        path = _validate_safe_repo_path(tokens[index + 1].decode("utf-8", errors="strict"))
        _require(header.startswith(":"), f"Malformed diff-tree header: {header!r}")
        fields = header[1:].split(" ")
        _require(len(fields) == 5, f"Malformed diff-tree metadata fields: {header!r}")
        old_mode, new_mode, old_sha, new_sha, status = fields
        _require(path not in seen_paths, f"Duplicate path in diff-tree output: {path!r}")
        seen_paths.add(path)

        if path in LATEST_ALLOWED_PATHS:
            _require(status in {"A", "M"},
                     f"{path}: only A or M allowed in latest/, observed {status!r}")
            _require(new_mode == "100644", f"{path}: expected new mode 100644, observed {new_mode}")
            _validate_sha(new_sha, f"new blob {path}")
            if status == "A":
                _require(old_mode == "000000" and old_sha == ZERO_SHA,
                         f"{path}: unexpected old metadata for added file")
            else:
                _require(old_mode == "100644", f"{path}: expected old mode 100644, observed {old_mode}")
                _validate_sha(old_sha, f"old blob {path}")
                _require(old_sha != new_sha, f"{path}: modified entry must change blob SHA")
        elif VERSIONED_HTML_RE.fullmatch(path):
            _require(status == "A", f"{path}: only A allowed for versioned HTML, observed {status!r}")
            _require(old_mode == "000000" and old_sha == ZERO_SHA,
                     f"{path}: unexpected old metadata for added versioned HTML")
            _require(new_mode == "100644", f"{path}: expected new mode 100644, observed {new_mode}")
            _validate_sha(new_sha, f"new blob {path}")
            ttl_path = path[:-5] + ".ttl"
            _require(ttl_path in event_ttls,
                     f"{path}: matching versioned TTL {ttl_path} must exist in event commit {event_sha}")
        else:
            raise ProvenanceError(f"Disallowed delta path between {event_sha} and {target_sha}: {path!r}")

    target_tree = _list_artifact_tree(target_sha, *ARTIFACT_DIRS)
    target_ttls = _versioned_ttl_map(target_tree)
    _require(target_ttls == event_ttls,
             "Versioned TTL blob inventory must be identical between event and target commits")


def _validate_complete_inventory(commit_sha: str, event_sha: str) -> dict[str, str]:
    target_tree = _list_artifact_tree(commit_sha, *ARTIFACT_DIRS)
    latest_paths = {p for p in target_tree if p.startswith("vocabulary/latest/")}
    _require(latest_paths == LATEST_ALLOWED_PATHS,
             f"vocabulary/latest/ must contain exactly {sorted(LATEST_ALLOWED_PATHS)}")

    versioned_paths = {p for p in target_tree if p.startswith("vocabulary/versioned/")}
    ttl_versions: set[tuple[str, str, str]] = set()
    html_versions: set[tuple[str, str, str]] = set()
    for path in versioned_paths:
        if match := VERSIONED_TTL_RE.fullmatch(path):
            ttl_versions.add(match.groups())
        elif match := VERSIONED_HTML_RE.fullmatch(path):
            html_versions.add(match.groups())
        else:
            raise ProvenanceError(f"Unexpected entry in vocabulary/versioned/: {path!r}")
    _require(bool(ttl_versions), "vocabulary/versioned/ must contain at least one release pair")
    _require(ttl_versions == html_versions,
             "vocabulary/versioned/ must contain complete (ttl, html) pairs")

    event_versioned = _list_artifact_tree(event_sha, "vocabulary/versioned")
    _require(_versioned_ttl_map(target_tree) == _versioned_ttl_map(event_versioned),
             "Versioned TTL blob SHAs in staged commit must match event commit")
    return target_tree


def _write_github_output(values: dict[str, str]) -> None:
    output_path = os.environ.get("GITHUB_OUTPUT", "")
    if not output_path:
        return
    lines: list[str] = []
    for key, value in values.items():
        _require(bool(key) and "=" not in key and not _has_control_or_space(key),
                 f"Invalid GITHUB_OUTPUT key: {key!r}")
        _require(not any(ch in value for ch in ("\r", "\n", "\0")),
                 f"Invalid control character in GITHUB_OUTPUT value for {key!r}")
        lines.append(f"{key}={value}\n")
    with open(output_path, "a", encoding="utf-8") as handle:
        handle.writelines(lines)


def _validate_runner_temp() -> Path:
    raw = os.environ.get("RUNNER_TEMP", "")
    _require(bool(raw), "RUNNER_TEMP must be set and nonempty")
    _require(not any(ord(ch) < 32 or ord(ch) == 127 for ch in raw),
             "RUNNER_TEMP contains control characters")
    _require(os.path.isabs(raw), f"RUNNER_TEMP must be an absolute path: {raw!r}")
    try:
        st = os.lstat(raw)
    except OSError as error:
        raise ProvenanceError(f"RUNNER_TEMP is not accessible: {raw!r}: {error}") from error
    _require(not stat.S_ISLNK(st.st_mode), f"RUNNER_TEMP must not be a symlink: {raw!r}")
    _require(stat.S_ISDIR(st.st_mode), f"RUNNER_TEMP must be a directory: {raw!r}")
    return Path(raw).resolve()


def _write_blob_file(path: Path, data: bytes) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    fd = os.open(path, flags, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(data)
    st = os.lstat(path)
    _require(stat.S_ISREG(st.st_mode) and not stat.S_ISLNK(st.st_mode),
             f"Staged file is not a regular non-symlink file: {path}")
    _require(path.read_bytes() == data, f"Staged file verification mismatch: {path}")


def _remove_tree_nofollow(target: Path) -> None:
    dir_flags = os.O_RDONLY | os.O_DIRECTORY
    if hasattr(os, "O_NOFOLLOW"):
        dir_flags |= os.O_NOFOLLOW

    def _clear_dir(dir_path: Path) -> None:
        fd = os.open(dir_path, dir_flags)
        try:
            os.fchmod(fd, 0o700)
            with os.scandir(fd) as entries:
                items = [(entry.name, entry.stat(follow_symlinks=False)) for entry in entries]
            for name, st in items:
                child = dir_path / name
                if stat.S_ISLNK(st.st_mode):
                    os.unlink(name, dir_fd=fd)
                elif stat.S_ISDIR(st.st_mode):
                    _clear_dir(child)
                    os.rmdir(name, dir_fd=fd)
                else:
                    if stat.S_ISREG(st.st_mode):
                        try:
                            file_fd = os.open(name, os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0), dir_fd=fd)
                        except OSError:
                            pass
                        else:
                            try:
                                os.fchmod(file_fd, 0o600)
                            finally:
                                os.close(file_fd)
                    os.unlink(name, dir_fd=fd)
        finally:
            os.close(fd)

    _clear_dir(target)
    os.rmdir(target)


def _validate_stage_root_path(stage_root_raw: str, runner_temp: Path) -> Path:
    _require(bool(stage_root_raw), "--stage-root must be nonempty")
    _require(not any(ord(ch) < 32 or ord(ch) == 127 for ch in stage_root_raw),
             "--stage-root contains control characters")
    _require(os.path.isabs(stage_root_raw), f"--stage-root must be absolute: {stage_root_raw!r}")
    raw_parts = stage_root_raw.split("/")
    _require(".." not in raw_parts and "." not in raw_parts,
             f"--stage-root must not contain traversal segments: {stage_root_raw!r}")
    normalized = stage_root_raw.rstrip("/")
    _require(bool(normalized), f"--stage-root must not be filesystem root: {stage_root_raw!r}")
    basename = os.path.basename(normalized)
    _require(basename.startswith(STAGE_PREFIX) and len(basename) > len(STAGE_PREFIX),
             f"--stage-root basename must start with {STAGE_PREFIX!r}: {basename!r}")
    parent_raw = os.path.dirname(normalized)
    try:
        parent_st = os.lstat(parent_raw)
    except OSError as error:
        raise ProvenanceError(f"--stage-root parent is not accessible: {parent_raw!r}: {error}") from error
    _require(not stat.S_ISLNK(parent_st.st_mode) and stat.S_ISDIR(parent_st.st_mode),
             f"--stage-root parent must be a non-symlink directory: {parent_raw!r}")
    _require(Path(parent_raw).resolve() == runner_temp,
             f"--stage-root must be a direct child of RUNNER_TEMP ({runner_temp})")
    candidate = Path(normalized)
    _require(candidate.resolve() != runner_temp, "--stage-root must not equal RUNNER_TEMP")
    return candidate


def cmd_check_prepare() -> int:
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    event_name = os.environ.get("GITHUB_EVENT_NAME", "")
    github_ref = os.environ.get("GITHUB_REF", "")
    event_sha = os.environ.get("GITHUB_SHA", "")

    _require(repository == CANONICAL_REPOSITORY,
             f"GITHUB_REPOSITORY must be {CANONICAL_REPOSITORY!r}, observed {repository!r}")
    _require(event_name in {"push", "workflow_dispatch"},
             f"Unsupported GITHUB_EVENT_NAME for prepare: {event_name!r}")
    _require(github_ref == MAIN_REF,
             f"GITHUB_REF must be {MAIN_REF!r}, observed {github_ref!r}")
    _validate_sha(event_sha, "GITHUB_SHA")
    _validate_canonical_origin()
    _validate_non_shallow()
    _validate_clean_worktree()
    head_sha = _rev_parse_commit("HEAD")
    _require(head_sha == event_sha, f"HEAD ({head_sha}) does not match GITHUB_SHA ({event_sha})")
    main_sha = _fetch_trusted_main()
    _require(event_sha == head_sha == main_sha,
             f"Event SHA ({event_sha}) is not current origin/main ({main_sha})")
    return 0


def cmd_prepare_build() -> int:
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    workflow_ref = os.environ.get("GITHUB_WORKFLOW_REF", "")
    event_name = os.environ.get("GITHUB_EVENT_NAME", "")
    github_ref = os.environ.get("GITHUB_REF", "")
    event_sha = os.environ.get("GITHUB_SHA", "")
    input_source_ref = os.environ.get("INPUT_SOURCE_REF", "")

    mode, target_sha = _resolve_mode_and_target(
        repository=repository,
        workflow_ref=workflow_ref,
        event_name=event_name,
        github_ref=github_ref,
        event_sha=event_sha,
        input_source_ref=input_source_ref,
    )
    _validate_canonical_origin()
    _validate_non_shallow()
    _validate_clean_worktree()
    head_sha = _rev_parse_commit("HEAD")
    _require(head_sha == event_sha, f"HEAD ({head_sha}) does not match GITHUB_SHA ({event_sha})")
    main_sha = _fetch_trusted_main()

    if mode == "reusable" or github_ref == MAIN_REF:
        first_parent = _first_parent_commits(main_sha)
        _require(event_sha in first_parent,
                 f"Event commit {event_sha} is not on origin/main first-parent history ({main_sha})")
        _require(target_sha in first_parent,
                 f"Target commit {target_sha} is not on origin/main first-parent history ({main_sha})")

    if target_sha != event_sha:
        _validate_child_delta(event_sha, target_sha)
        _validate_clean_worktree()
        _git("checkout", "--detach", target_sha)

    _require(_rev_parse_commit("HEAD") == target_sha,
             f"HEAD did not end at expected target commit {target_sha}")
    _validate_clean_worktree()
    _write_github_output({"sha": target_sha})
    return 0


def cmd_stage_verify() -> int:
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    workflow_ref = os.environ.get("GITHUB_WORKFLOW_REF", "")
    event_name = os.environ.get("GITHUB_EVENT_NAME", "")
    github_ref = os.environ.get("GITHUB_REF", "")
    event_sha = os.environ.get("GITHUB_SHA", "")
    input_source_ref = os.environ.get("INPUT_SOURCE_REF", "")
    build_sha = os.environ.get("BUILD_SHA", "")
    deployed_sha = os.environ.get("DEPLOYED_SHA", "")

    _require(github_ref == MAIN_REF,
             f"stage-verify requires {MAIN_REF!r}, observed {github_ref!r}")
    _mode, target_sha = _resolve_mode_and_target(
        repository=repository,
        workflow_ref=workflow_ref,
        event_name=event_name,
        github_ref=github_ref,
        event_sha=event_sha,
        input_source_ref=input_source_ref,
    )
    _validate_sha(build_sha, "BUILD_SHA")
    _validate_sha(deployed_sha, "DEPLOYED_SHA")
    _require(deployed_sha == build_sha == target_sha,
             f"SHA mismatch: DEPLOYED_SHA={deployed_sha}, BUILD_SHA={build_sha}, caller={target_sha}")

    _validate_canonical_origin()
    _validate_non_shallow()
    _validate_clean_worktree()
    head_sha = _rev_parse_commit("HEAD")
    _require(head_sha == event_sha, f"HEAD ({head_sha}) does not match GITHUB_SHA ({event_sha})")
    main_sha = _fetch_trusted_main()
    first_parent = _first_parent_commits(main_sha)
    _require(event_sha in first_parent,
             f"Event commit {event_sha} is not on origin/main first-parent history ({main_sha})")
    _require(deployed_sha in first_parent,
             f"Deployed commit {deployed_sha} is not on origin/main first-parent history ({main_sha})")

    if deployed_sha != event_sha:
        _validate_child_delta(event_sha, deployed_sha)

    inventory = _validate_complete_inventory(deployed_sha, event_sha)
    runner_temp = _validate_runner_temp()

    stage_root = Path(tempfile.mkdtemp(prefix=STAGE_PREFIX, dir=runner_temp))
    try:
        os.chmod(stage_root, 0o700)
        vocab_dir = stage_root / "vocabulary"
        latest_dir = vocab_dir / "latest"
        versioned_dir = vocab_dir / "versioned"
        for directory in (vocab_dir, latest_dir, versioned_dir):
            os.mkdir(directory, 0o700)

        for rel_path, blob_sha in sorted(inventory.items()):
            data = _git("cat-file", "blob", blob_sha)
            dest = stage_root / rel_path
            _write_blob_file(dest, data)

        expected_latest = {Path(p).name for p in inventory if p.startswith("vocabulary/latest/")}
        expected_versioned = {Path(p).name for p in inventory if p.startswith("vocabulary/versioned/")}
        actual_latest = {p.name for p in latest_dir.iterdir()}
        actual_versioned = {p.name for p in versioned_dir.iterdir()}
        _require(actual_latest == expected_latest, "Staged latest/ inventory mismatch")
        _require(actual_versioned == expected_versioned, "Staged versioned/ inventory mismatch")

        for rel_path in sorted(inventory):
            os.chmod(stage_root / rel_path, 0o400)
        for directory in (latest_dir, versioned_dir, vocab_dir, stage_root):
            os.chmod(directory, 0o500)
    except Exception:
        try:
            _remove_tree_nofollow(stage_root)
        except OSError:
            pass
        raise

    _require(_rev_parse_commit("HEAD") == event_sha,
             f"Event checkout HEAD changed during staging (expected {event_sha})")
    _validate_clean_worktree()
    _write_github_output({
        "stage_root": str(stage_root),
        "vocabulary_dir": str(vocab_dir),
    })
    return 0


def cmd_cleanup_stage(stage_root_raw: str) -> int:
    runner_temp = _validate_runner_temp()
    stage_root = _validate_stage_root_path(stage_root_raw, runner_temp)
    try:
        st = os.lstat(stage_root)
    except FileNotFoundError:
        return 0
    _require(not stat.S_ISLNK(st.st_mode), f"--stage-root must not be a symlink: {stage_root}")
    _require(stat.S_ISDIR(st.st_mode), f"--stage-root must be a directory: {stage_root}")
    _require(stage_root.resolve() == runner_temp / stage_root.name,
             f"--stage-root does not resolve to a direct child of RUNNER_TEMP: {stage_root}")
    _remove_tree_nofollow(stage_root)
    _require(not os.path.lexists(stage_root), f"Failed to remove staging directory: {stage_root}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="D89-02 publication provenance and staging helper.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("check-prepare")
    subparsers.add_parser("prepare-build")
    subparsers.add_parser("stage-verify")
    cleanup_parser = subparsers.add_parser("cleanup-stage")
    cleanup_parser.add_argument("--stage-root", required=True)

    args = parser.parse_args(argv)
    try:
        if args.command == "check-prepare":
            return cmd_check_prepare()
        if args.command == "prepare-build":
            return cmd_prepare_build()
        if args.command == "stage-verify":
            return cmd_stage_verify()
        if args.command == "cleanup-stage":
            return cmd_cleanup_stage(args.stage_root)
    except (ProvenanceError, OSError, UnicodeDecodeError) as error:
        print(f"publication_provenance error: {error}", file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
