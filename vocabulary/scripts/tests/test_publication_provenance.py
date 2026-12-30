"""Offline stdlib-only acceptance tests for publication_provenance.py (D89-02 B1-B4, R2-N2, R2-N3)."""
from __future__ import annotations

import ast
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "vocabulary/scripts/publication_provenance.py"
CANONICAL_REPO = "pedropaulofb/ontouml-directkg"
CANONICAL_HTTPS = f"https://github.com/{CANONICAL_REPO}"
CANONICAL_SSH = f"git@github.com:{CANONICAL_REPO}"
DOCS_WORKFLOW_ID = f"{CANONICAL_REPO}/.github/workflows/docs.yml"
CALLER_WORKFLOW_ID = f"{CANONICAL_REPO}/.github/workflows/publish-vocabulary.yml"


def _make_writable_tree(root: Path) -> None:
    """Restore owner write bits in test teardown so TemporaryDirectory can clean up."""
    if not root.exists():
        return
    for current, dirs, files in os.walk(root, topdown=True, followlinks=False):
        current_path = Path(current)
        if not current_path.is_symlink():
            try:
                os.chmod(current_path, stat.S_IRWXU)
            except OSError:
                pass
        for name in files:
            item = current_path / name
            if not item.is_symlink():
                try:
                    os.chmod(item, stat.S_IRUSR | stat.S_IWUSR)
                except OSError:
                    pass
        for name in dirs:
            item = current_path / name
            if not item.is_symlink():
                try:
                    os.chmod(item, stat.S_IRWXU)
                except OSError:
                    pass


def _parse_github_output(path: Path) -> dict[str, str]:
    result = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            result[key] = value
    return result


class GitFixture:
    """Isolated working repo + bare origin wired offline via git url.<bare>.insteadOf."""

    def __init__(self, base: Path, *, origin_url: str = CANONICAL_HTTPS, rewrite_from: str = CANONICAL_HTTPS):
        self.base = base.resolve()
        self.bare = self.base / "origin.git"
        self.work = self.base / "work"
        self.runner_temp = self.base / "runner-temp"
        self.runner_temp.mkdir()
        self.github_output = self.base / "github_output"
        self.github_output.touch()
        self.env = {
            **os.environ,
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": f"url.{self.bare}.insteadOf",
            "GIT_CONFIG_VALUE_0": rewrite_from,
            "GIT_AUTHOR_NAME": "WP3 Fixture",
            "GIT_AUTHOR_EMAIL": "fixture@example.org",
            "GIT_COMMITTER_NAME": "WP3 Fixture",
            "GIT_COMMITTER_EMAIL": "fixture@example.org",
        }
        subprocess.run(
            ["git", "init", "--bare", "--initial-branch=main", str(self.bare)],
            check=True, capture_output=True,
        )
        self.work.mkdir()
        self.git("init", "--initial-branch=main")
        self.git("config", "user.name", "WP3 Fixture")
        self.git("config", "user.email", "fixture@example.org")
        self.git("remote", "add", "origin", origin_url)

    def git(self, *args: str, cwd: Path | None = None, input_bytes: bytes | None = None) -> str:
        proc = subprocess.run(
            ["git", *args],
            cwd=self.work if cwd is None else cwd,
            env=self.env,
            input=input_bytes,
            capture_output=True,
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"git {' '.join(args)} failed ({proc.returncode}): "
                f"{proc.stderr.decode('utf-8', errors='replace')}"
            )
        return proc.stdout.decode("utf-8").strip()

    def write(self, relpath: str, content: bytes | str, *, executable: bool = False) -> Path:
        path = self.work / relpath
        path.parent.mkdir(parents=True, exist_ok=True)
        data = content.encode("utf-8") if isinstance(content, str) else content
        path.write_bytes(data)
        if executable:
            os.chmod(path, 0o755)
        return path

    def commit_all(self, message: str, *, allow_empty: bool = False) -> str:
        self.git("add", "-A")
        args = ["commit", "-qm", message]
        if allow_empty:
            args.append("--allow-empty")
        self.git(*args)
        return self.git("rev-parse", "HEAD")

    def seed_base_release(self) -> str:
        """Create baseline commit E with complete v0.1.0 + v0.1.1.ttl (HTML pending)."""
        self.write("vocabulary/versioned/dkgm-vocabulary-v0.1.0.ttl", b"ttl-0.1.0")
        self.write("vocabulary/versioned/dkgm-vocabulary-v0.1.0.html", b"html-0.1.0")
        self.write("vocabulary/versioned/dkgm-vocabulary-v0.1.1.ttl", b"ttl-0.1.1")
        self.write("vocabulary/latest/dkgm-vocabulary.ttl", b"ttl-0.1.0")
        self.write("vocabulary/latest/index.html", b"html-0.1.0")
        self.write("README.md", "fixture\n")
        return self.commit_all("Base event commit E")

    def commit_promoted_child(self) -> str:
        """Create valid single-parent child adding v0.1.1.html and updating latest/."""
        self.write("vocabulary/versioned/dkgm-vocabulary-v0.1.1.html", b"html-0.1.1")
        self.write("vocabulary/latest/dkgm-vocabulary.ttl", b"ttl-0.1.1")
        self.write("vocabulary/latest/index.html", b"html-0.1.1")
        return self.commit_all("Promoted child C")

    def commit_newer_main(self) -> str:
        """Advance main past C with v0.1.2."""
        self.write("vocabulary/versioned/dkgm-vocabulary-v0.1.2.ttl", b"ttl-0.1.2")
        self.write("vocabulary/versioned/dkgm-vocabulary-v0.1.2.html", b"html-0.1.2")
        self.write("vocabulary/latest/dkgm-vocabulary.ttl", b"ttl-0.1.2")
        self.write("vocabulary/latest/index.html", b"html-0.1.2")
        return self.commit_all("Newer main commit M")

    def push_main(self, ref: str = "HEAD") -> None:
        self.git("push", "-q", "-f", "origin", f"{ref}:refs/heads/main")

    def reset_github_output(self) -> None:
        self.github_output.write_text("", encoding="utf-8")

    def create_commit_with_tree(self, parent: str, message: str, mutator) -> str:
        """Build a commit from parent using an index mutation function."""
        idx_file = self.base / "tmp.index"
        env = {**self.env, "GIT_INDEX_FILE": str(idx_file)}
        subprocess.run(["git", "read-tree", parent], cwd=self.work, env=env, check=True, capture_output=True)
        mutator(env)
        tree = subprocess.check_output(["git", "write-tree"], cwd=self.work, env=env, text=True).strip()
        commit = subprocess.check_output(
            ["git", "commit-tree", tree, "-p", parent, "-m", message],
            cwd=self.work, env=self.env, text=True,
        ).strip()
        idx_file.unlink(missing_ok=True)
        return commit

    def hash_object(self, data: bytes) -> str:
        proc = subprocess.run(
            ["git", "hash-object", "-w", "--stdin"],
            cwd=self.work, env=self.env, input=data, capture_output=True, check=True,
        )
        return proc.stdout.decode("utf-8").strip()


class PublicationProvenanceTests(unittest.TestCase):
    def make_fixture(self, *, origin_url: str = CANONICAL_HTTPS, rewrite_from: str = CANONICAL_HTTPS) -> GitFixture:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(_make_writable_tree, Path(temp.name))
        return GitFixture(Path(temp.name), origin_url=origin_url, rewrite_from=rewrite_from)

    def run_helper(
        self,
        fixture: GitFixture,
        args: list[str],
        *,
        extra_env: dict[str, str] | None = None,
        cwd: Path | None = None,
        omit_env: tuple[str, ...] = (),
    ) -> subprocess.CompletedProcess[str]:
        self.assertTrue(SCRIPT.is_file(), f"Missing WP3 helper: {SCRIPT}")
        env = {**fixture.env}
        if extra_env:
            env.update(extra_env)
        for key in omit_env:
            env.pop(key, None)
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            cwd=fixture.work if cwd is None else cwd,
            env=env,
            capture_output=True,
            text=True,
        )

    def env_prepare(self, fixture: GitFixture, sha: str, **overrides: str) -> dict[str, str]:
        env = {
            "GITHUB_REPOSITORY": CANONICAL_REPO,
            "GITHUB_EVENT_NAME": "push",
            "GITHUB_REF": "refs/heads/main",
            "GITHUB_SHA": sha,
            "GITHUB_OUTPUT": str(fixture.github_output),
        }
        env.update(overrides)
        return env

    def env_build(self, fixture: GitFixture, event_sha: str, **overrides: str) -> dict[str, str]:
        env = {
            "GITHUB_REPOSITORY": CANONICAL_REPO,
            "GITHUB_WORKFLOW_REF": f"{DOCS_WORKFLOW_ID}@refs/heads/main",
            "GITHUB_EVENT_NAME": "workflow_dispatch",
            "GITHUB_REF": "refs/heads/main",
            "GITHUB_SHA": event_sha,
            "INPUT_SOURCE_REF": "",
            "GITHUB_OUTPUT": str(fixture.github_output),
        }
        env.update(overrides)
        return env

    def env_stage(self, fixture: GitFixture, event_sha: str, build_sha: str, deployed_sha: str, **overrides: str) -> dict[str, str]:
        env = {
            "GITHUB_REPOSITORY": CANONICAL_REPO,
            "GITHUB_WORKFLOW_REF": f"{CALLER_WORKFLOW_ID}@refs/heads/main",
            "GITHUB_EVENT_NAME": "push",
            "GITHUB_REF": "refs/heads/main",
            "GITHUB_SHA": event_sha,
            "INPUT_SOURCE_REF": deployed_sha,
            "BUILD_SHA": build_sha,
            "DEPLOYED_SHA": deployed_sha,
            "RUNNER_TEMP": str(fixture.runner_temp),
            "GITHUB_OUTPUT": str(fixture.github_output),
        }
        env.update(overrides)
        return env

    def test_helper_is_standard_library_only(self):
        self.assertTrue(SCRIPT.is_file(), f"Missing WP3 helper: {SCRIPT}")
        tree = ast.parse(SCRIPT.read_text(encoding="utf-8"), filename=str(SCRIPT))
        imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.add(alias.name.split(".", 1)[0])
            elif isinstance(node, ast.ImportFrom) and node.module is not None:
                imports.add(node.module.split(".", 1)[0])
        self.assertNotIn("build", imports, "publication_provenance.py must not import build.py")
        third_party = sorted(imports - sys.stdlib_module_names)
        self.assertEqual(third_party, [], f"Non-stdlib imports forbidden in publication_provenance.py: {third_party}")

    # --- B1: check-prepare ---

    def test_check_prepare_accepts_current_main_push_dispatch_and_ssh_origin(self):
        for origin_url in (
            CANONICAL_HTTPS,
            f"{CANONICAL_HTTPS}.git",
            CANONICAL_SSH,
            f"{CANONICAL_SSH}.git",
        ):
            for event in ("push", "workflow_dispatch"):
                with self.subTest(origin=origin_url, event=event):
                    fix = self.make_fixture(origin_url=origin_url, rewrite_from=origin_url)
                    head = fix.seed_base_release()
                    fix.push_main(head)
                    proc = self.run_helper(fix, ["check-prepare"], extra_env=self.env_prepare(fix, head, GITHUB_EVENT_NAME=event))
                    self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)

    def test_check_prepare_rejects_stale_main_even_when_tracking_ref_overwritten(self):
        fix = self.make_fixture()
        old_sha = fix.seed_base_release()
        new_sha = fix.commit_promoted_child()
        fix.push_main(new_sha)
        # Simulate checkout having overwritten refs/remotes/origin/main to stale event SHA.
        fix.git("checkout", "-q", "--detach", old_sha)
        fix.git("update-ref", "refs/remotes/origin/main", old_sha)
        self.assertEqual(fix.git("rev-parse", "refs/remotes/origin/main"), old_sha)
        proc = self.run_helper(fix, ["check-prepare"], extra_env=self.env_prepare(fix, old_sha))
        self.assertNotEqual(proc.returncode, 0)
        self.assertEqual(fix.git("rev-parse", "refs/remotes/origin/main"), new_sha)

    def test_check_prepare_rejects_invalid_env_and_repo_state(self):
        cases = (
            ("wrong repo", {"GITHUB_REPOSITORY": "attacker/fork"}),
            ("wrong event", {"GITHUB_EVENT_NAME": "pull_request"}),
            ("wrong ref", {"GITHUB_REF": "refs/heads/feature"}),
            ("empty sha", {"GITHUB_SHA": ""}),
            ("short sha", {"GITHUB_SHA": "0123456789"}),
            ("uppercase sha", {"GITHUB_SHA": "A" * 40}),
            ("non-hex sha", {"GITHUB_SHA": "z" * 40}),
        )
        for label, overrides in cases:
            with self.subTest(case=label):
                fix = self.make_fixture()
                head = fix.seed_base_release()
                fix.push_main(head)
                proc = self.run_helper(fix, ["check-prepare"], extra_env=self.env_prepare(fix, head, **overrides))
                self.assertNotEqual(proc.returncode, 0, f"Expected failure for {label}")

        with self.subTest(case="HEAD mismatch"):
            fix = self.make_fixture()
            first = fix.seed_base_release()
            second = fix.commit_promoted_child()
            fix.push_main(second)
            fix.git("checkout", "-q", "--detach", first)
            proc = self.run_helper(fix, ["check-prepare"], extra_env=self.env_prepare(fix, second))
            self.assertNotEqual(proc.returncode, 0)

        with self.subTest(case="dirty tracked file"):
            fix = self.make_fixture()
            head = fix.seed_base_release()
            fix.push_main(head)
            fix.write("README.md", "dirty\n")
            proc = self.run_helper(fix, ["check-prepare"], extra_env=self.env_prepare(fix, head))
            self.assertNotEqual(proc.returncode, 0)

        with self.subTest(case="untracked file"):
            fix = self.make_fixture()
            head = fix.seed_base_release()
            fix.push_main(head)
            fix.write("untracked.txt", "dirty\n")
            proc = self.run_helper(fix, ["check-prepare"], extra_env=self.env_prepare(fix, head))
            self.assertNotEqual(proc.returncode, 0)

        with self.subTest(case="untrusted origin"):
            fix = self.make_fixture(
                origin_url="https://github.com/attacker/ontouml-directkg",
                rewrite_from="https://github.com/attacker/ontouml-directkg",
            )
            head = fix.seed_base_release()
            fix.push_main(head)
            proc = self.run_helper(fix, ["check-prepare"], extra_env=self.env_prepare(fix, head))
            self.assertNotEqual(proc.returncode, 0)

        with self.subTest(case="shallow repo"):
            fix = self.make_fixture()
            fix.seed_base_release()
            head = fix.commit_promoted_child()
            fix.push_main(head)
            shallow = fix.base / "shallow"
            subprocess.run(
                ["git", "clone", "--depth=1", f"file://{fix.bare}", str(shallow)],
                check=True, capture_output=True,
            )
            fix.git("remote", "set-url", "origin", CANONICAL_HTTPS, cwd=shallow)
            proc = self.run_helper(fix, ["check-prepare"], extra_env=self.env_prepare(fix, head), cwd=shallow)
            self.assertNotEqual(proc.returncode, 0)

    # --- B1/B2/R2-N2: prepare-build ---

    def test_prepare_build_direct_dispatch_main_preview_and_at_in_ref(self):
        fix = self.make_fixture()
        main_sha = fix.seed_base_release()
        fix.push_main(main_sha)
        fix.git("checkout", "-q", "--detach", main_sha)

        # Direct dispatch on main.
        proc = self.run_helper(fix, ["prepare-build"], extra_env=self.env_build(fix, main_sha))
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        self.assertEqual(_parse_github_output(fix.github_output)["sha"], main_sha)
        self.assertEqual(fix.git("rev-parse", "HEAD"), main_sha)

        # Direct dispatch non-main preview (not on main's first-parent history).
        fix.reset_github_output()
        fix.git("checkout", "-q", "-b", "release@2026", main_sha)
        fix.write("README.md", "preview change\n")
        preview_sha = fix.commit_all("Preview commit")
        fix.git("checkout", "-q", "--detach", preview_sha)
        # Overwrite local refs/remotes/origin/main to stale commit to verify fresh fetch still runs.
        fix.git("update-ref", "refs/remotes/origin/main", preview_sha)

        proc = self.run_helper(
            fix,
            ["prepare-build"],
            extra_env=self.env_build(
                fix,
                preview_sha,
                GITHUB_REF="refs/heads/release@2026",
                GITHUB_WORKFLOW_REF=f"{DOCS_WORKFLOW_ID}@refs/heads/release@2026",
            ),
        )
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        self.assertEqual(_parse_github_output(fix.github_output)["sha"], preview_sha)
        self.assertEqual(fix.git("rev-parse", "HEAD"), preview_sha)
        self.assertEqual(fix.git("rev-parse", "refs/remotes/origin/main"), main_sha)

    def test_prepare_build_reusable_caller_same_commit_and_promoted_child(self):
        for event in ("push", "workflow_dispatch"):
            with self.subTest(event=event, mode="same-commit"):
                fix = self.make_fixture()
                event_sha = fix.seed_base_release()
                fix.push_main(event_sha)
                fix.git("checkout", "-q", "--detach", event_sha)
                proc = self.run_helper(
                    fix,
                    ["prepare-build"],
                    extra_env=self.env_build(
                        fix,
                        event_sha,
                        GITHUB_WORKFLOW_REF=f"{CALLER_WORKFLOW_ID}@refs/heads/release@2026",
                        GITHUB_EVENT_NAME=event,
                        INPUT_SOURCE_REF=event_sha,
                    ),
                )
                self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
                self.assertEqual(_parse_github_output(fix.github_output)["sha"], event_sha)
                self.assertEqual(fix.git("rev-parse", "HEAD"), event_sha)

            with self.subTest(event=event, mode="promoted-child-after-main-advance"):
                fix = self.make_fixture()
                event_sha = fix.seed_base_release()
                child_sha = fix.commit_promoted_child()
                fix.commit_newer_main()
                fix.push_main("HEAD")
                fix.git("checkout", "-q", "--detach", event_sha)
                proc = self.run_helper(
                    fix,
                    ["prepare-build"],
                    extra_env=self.env_build(
                        fix,
                        event_sha,
                        GITHUB_WORKFLOW_REF=f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                        GITHUB_EVENT_NAME=event,
                        INPUT_SOURCE_REF=child_sha,
                    ),
                )
                self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
                self.assertEqual(_parse_github_output(fix.github_output)["sha"], child_sha)
                self.assertEqual(fix.git("rev-parse", "HEAD"), child_sha)
                self.assertEqual(fix.git("status", "--porcelain", "--untracked-files=all"), "")

    def test_prepare_build_rejects_invalid_workflow_ref_and_mode_inputs(self):
        fix = self.make_fixture()
        event_sha = fix.seed_base_release()
        fix.push_main(event_sha)
        fix.git("checkout", "-q", "--detach", event_sha)

        cases = (
            ("missing @", {"GITHUB_WORKFLOW_REF": DOCS_WORKFLOW_ID}),
            ("empty ref suffix", {"GITHUB_WORKFLOW_REF": f"{DOCS_WORKFLOW_ID}@"}),
            ("space in ref suffix", {"GITHUB_WORKFLOW_REF": f"{DOCS_WORKFLOW_ID}@refs/heads/a b"}),
            ("newline in ref suffix", {"GITHUB_WORKFLOW_REF": f"{DOCS_WORKFLOW_ID}@refs/heads/a\nb"}),
            ("cr in ref suffix", {"GITHUB_WORKFLOW_REF": f"{DOCS_WORKFLOW_ID}@refs/heads/a\rb"}),
            ("unexpected workflow id", {"GITHUB_WORKFLOW_REF": f"{CANONICAL_REPO}/.github/workflows/other.yml@refs/heads/main"}),
            ("wrong repo in workflow_ref", {"GITHUB_WORKFLOW_REF": "attacker/fork/.github/workflows/docs.yml@refs/heads/main"}),
            ("wrong GITHUB_REPOSITORY", {"GITHUB_REPOSITORY": "attacker/fork"}),
            ("wrong event pull_request", {"GITHUB_EVENT_NAME": "pull_request"}),
            ("direct nonempty input_source_ref", {"INPUT_SOURCE_REF": event_sha}),
            ("reusable empty input_source_ref", {
                "GITHUB_WORKFLOW_REF": f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                "GITHUB_EVENT_NAME": "push",
                "INPUT_SOURCE_REF": "",
            }),
            ("reusable workflow_dispatch empty input_source_ref", {
                "GITHUB_WORKFLOW_REF": f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                "GITHUB_EVENT_NAME": "workflow_dispatch",
                "INPUT_SOURCE_REF": "",
            }),
            ("reusable short sha", {
                "GITHUB_WORKFLOW_REF": f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                "GITHUB_EVENT_NAME": "push",
                "INPUT_SOURCE_REF": event_sha[:12],
            }),
            ("reusable uppercase sha", {
                "GITHUB_WORKFLOW_REF": f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                "GITHUB_EVENT_NAME": "push",
                "INPUT_SOURCE_REF": event_sha.upper(),
            }),
            ("reusable non-hex sha", {
                "GITHUB_WORKFLOW_REF": f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                "GITHUB_EVENT_NAME": "push",
                "INPUT_SOURCE_REF": "g" * 40,
            }),
            ("reusable non-main ref", {
                "GITHUB_WORKFLOW_REF": f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                "GITHUB_EVENT_NAME": "push",
                "GITHUB_REF": "refs/heads/feature",
                "INPUT_SOURCE_REF": event_sha,
            }),
            ("reusable missing commit object", {
                "GITHUB_WORKFLOW_REF": f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                "GITHUB_EVENT_NAME": "push",
                "INPUT_SOURCE_REF": "f" * 40,
            }),
        )
        for label, overrides in cases:
            with self.subTest(case=label):
                fix.reset_github_output()
                proc = self.run_helper(fix, ["prepare-build"], extra_env=self.env_build(fix, event_sha, **overrides))
                self.assertNotEqual(proc.returncode, 0, f"Expected failure for {label}")
                self.assertEqual(fix.git("rev-parse", "HEAD"), event_sha)

        with self.subTest(case="dirty working tree before switch"):
            child_sha = fix.commit_promoted_child()
            fix.push_main(child_sha)
            fix.git("checkout", "-q", "--detach", event_sha)
            fix.write("untracked.tmp", "dirty\n")
            proc = self.run_helper(
                fix,
                ["prepare-build"],
                extra_env=self.env_build(
                    fix,
                    event_sha,
                    GITHUB_WORKFLOW_REF=f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="push",
                    INPUT_SOURCE_REF=child_sha,
                ),
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(fix.git("rev-parse", "HEAD"), event_sha)

        with self.subTest(case="HEAD mismatch"):
            fix2 = self.make_fixture()
            e1 = fix2.seed_base_release()
            e2 = fix2.commit_promoted_child()
            fix2.push_main(e2)
            fix2.git("checkout", "-q", "--detach", e1)
            proc = self.run_helper(fix2, ["prepare-build"], extra_env=self.env_build(fix2, e2))
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(fix2.git("rev-parse", "HEAD"), e1)

        with self.subTest(case="untrusted origin"):
            fix3 = self.make_fixture(
                origin_url="https://github.com/attacker/ontouml-directkg",
                rewrite_from="https://github.com/attacker/ontouml-directkg",
            )
            e3 = fix3.seed_base_release()
            fix3.push_main(e3)
            fix3.git("checkout", "-q", "--detach", e3)
            proc = self.run_helper(fix3, ["prepare-build"], extra_env=self.env_build(fix3, e3))
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(fix3.git("rev-parse", "HEAD"), e3)

        with self.subTest(case="shallow repo"):
            fix4 = self.make_fixture()
            fix4.seed_base_release()
            e4 = fix4.commit_promoted_child()
            fix4.push_main(e4)
            shallow = fix4.base / "shallow-build"
            subprocess.run(
                ["git", "clone", "--depth=1", f"file://{fix4.bare}", str(shallow)],
                check=True, capture_output=True,
            )
            fix4.git("remote", "set-url", "origin", CANONICAL_HTTPS, cwd=shallow)
            proc = self.run_helper(fix4, ["prepare-build"], extra_env=self.env_build(fix4, e4), cwd=shallow)
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(fix4.git("rev-parse", "HEAD", cwd=shallow), e4)

    def test_prepare_build_rejects_invalid_provenance_and_lineage(self):
        # 1. Unpromoted commit not on origin/main.
        with self.subTest(case="unpromoted commit"):
            fix = self.make_fixture()
            event_sha = fix.seed_base_release()
            fix.push_main(event_sha)
            child_sha = fix.commit_promoted_child()
            fix.git("checkout", "-q", "--detach", event_sha)
            proc = self.run_helper(
                fix, ["prepare-build"],
                extra_env=self.env_build(
                    fix, event_sha,
                    GITHUB_WORKFLOW_REF=f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="push",
                    INPUT_SOURCE_REF=child_sha,
                ),
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(fix.git("rev-parse", "HEAD"), event_sha)

        # 2. Non-first-parent ancestor (merged side branch commit).
        with self.subTest(case="side-branch commit"):
            fix = self.make_fixture()
            event_sha = fix.seed_base_release()
            fix.git("checkout", "-q", "-b", "side", event_sha)
            side_sha = fix.commit_promoted_child()
            fix.git("checkout", "-q", "main")
            fix.write("README.md", "main advance\n")
            fix.commit_all("Main advance")
            fix.git("merge", "--no-ff", "-qm", "Merge side", "side")
            fix.push_main("HEAD")
            fix.git("checkout", "-q", "--detach", event_sha)
            proc = self.run_helper(
                fix, ["prepare-build"],
                extra_env=self.env_build(
                    fix, event_sha,
                    GITHUB_WORKFLOW_REF=f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="push",
                    INPUT_SOURCE_REF=side_sha,
                ),
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(fix.git("rev-parse", "HEAD"), event_sha)

        # 3. Event E not on origin/main's first-parent history on refs/heads/main.
        with self.subTest(case="event E off main"):
            fix = self.make_fixture()
            base_sha = fix.seed_base_release()
            fix.push_main(base_sha)
            fix.git("checkout", "-q", "-b", "offmain", base_sha)
            fix.write("README.md", "offmain\n")
            off_sha = fix.commit_all("Off main")
            fix.git("checkout", "-q", "--detach", off_sha)
            proc = self.run_helper(fix, ["prepare-build"], extra_env=self.env_build(fix, off_sha))
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(fix.git("rev-parse", "HEAD"), off_sha)

        # 4. Multi-parent merge commit C (even if on main's first-parent history).
        with self.subTest(case="multi-parent merge child"):
            fix = self.make_fixture()
            event_sha = fix.seed_base_release()
            fix.git("checkout", "-q", "-b", "side", event_sha)
            fix.write("vocabulary/versioned/dkgm-vocabulary-v0.1.1.html", b"html-0.1.1")
            side_sha = fix.commit_all("Side html")
            fix.git("checkout", "-q", "main")
            fix.git("merge", "--no-ff", "-qm", "Merge html", side_sha)
            merge_sha = fix.git("rev-parse", "HEAD")
            fix.push_main(merge_sha)
            fix.git("checkout", "-q", "--detach", event_sha)
            proc = self.run_helper(
                fix, ["prepare-build"],
                extra_env=self.env_build(
                    fix, event_sha,
                    GITHUB_WORKFLOW_REF=f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="push",
                    INPUT_SOURCE_REF=merge_sha,
                ),
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(fix.git("rev-parse", "HEAD"), event_sha)

        # 5. Wrong parent (grandchild instead of direct child of E).
        with self.subTest(case="grandchild wrong parent"):
            fix = self.make_fixture()
            event_sha = fix.seed_base_release()
            fix.commit_promoted_child()
            grandchild_sha = fix.commit_newer_main()
            fix.push_main(grandchild_sha)
            fix.git("checkout", "-q", "--detach", event_sha)
            proc = self.run_helper(
                fix, ["prepare-build"],
                extra_env=self.env_build(
                    fix, event_sha,
                    GITHUB_WORKFLOW_REF=f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="push",
                    INPUT_SOURCE_REF=grandchild_sha,
                ),
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(fix.git("rev-parse", "HEAD"), event_sha)

        # 6. Empty-diff child commit.
        with self.subTest(case="empty diff child"):
            fix = self.make_fixture()
            event_sha = fix.seed_base_release()
            empty_sha = fix.commit_all("Empty child", allow_empty=True)
            fix.push_main(empty_sha)
            fix.git("checkout", "-q", "--detach", event_sha)
            proc = self.run_helper(
                fix, ["prepare-build"],
                extra_env=self.env_build(
                    fix, event_sha,
                    GITHUB_WORKFLOW_REF=f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="push",
                    INPUT_SOURCE_REF=empty_sha,
                ),
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(fix.git("rev-parse", "HEAD"), event_sha)

    def test_prepare_build_rejects_disallowed_tree_deltas(self):
        def make_bad_commit(name: str):
            fix = self.make_fixture()
            event_sha = fix.seed_base_release()
            if name == "modify versioned html":
                fix.write("vocabulary/versioned/dkgm-vocabulary-v0.1.0.html", b"tampered")
                bad = fix.commit_all(name)
            elif name == "delete versioned html":
                (fix.work / "vocabulary/versioned/dkgm-vocabulary-v0.1.0.html").unlink()
                bad = fix.commit_all(name)
            elif name == "add versioned html without ttl":
                fix.write("vocabulary/versioned/dkgm-vocabulary-v0.1.2.html", b"orphan")
                bad = fix.commit_all(name)
            elif name == "add versioned ttl":
                fix.write("vocabulary/versioned/dkgm-vocabulary-v0.1.2.ttl", b"new ttl")
                bad = fix.commit_all(name)
            elif name == "modify versioned ttl":
                fix.write("vocabulary/versioned/dkgm-vocabulary-v0.1.1.ttl", b"tampered")
                bad = fix.commit_all(name)
            elif name == "delete versioned ttl":
                (fix.work / "vocabulary/versioned/dkgm-vocabulary-v0.1.1.ttl").unlink()
                bad = fix.commit_all(name)
            elif name == "delete latest index":
                (fix.work / "vocabulary/latest/index.html").unlink()
                bad = fix.commit_all(name)
            elif name == "delete latest ttl":
                (fix.work / "vocabulary/latest/dkgm-vocabulary.ttl").unlink()
                bad = fix.commit_all(name)
            elif name == "modify script":
                fix.write("vocabulary/scripts/build.py", "# tampered\n")
                bad = fix.commit_all(name)
            elif name == "modify workflow":
                fix.write(".github/workflows/docs.yml", "name: tampered\n")
                bad = fix.commit_all(name)
            elif name == "modify readme":
                fix.write("README.md", "tampered\n")
                bad = fix.commit_all(name)
            elif name == "nested versioned subdir":
                fix.write("vocabulary/versioned/sub/dkgm-vocabulary-v0.1.1.html", b"nested")
                bad = fix.commit_all(name)
            elif name == "nested latest subdir":
                fix.write("vocabulary/latest/sub/index.html", b"nested")
                bad = fix.commit_all(name)
            elif name == "leading zero versioned html":
                fix.write("vocabulary/versioned/dkgm-vocabulary-v01.1.0.html", b"badver")
                bad = fix.commit_all(name)
            elif name == "extra file in versioned":
                fix.write("vocabulary/versioned/extra.html", b"extra")
                bad = fix.commit_all(name)
            elif name == "rename into versioned":
                fix.write("vocabulary/versioned/dkgm-vocabulary-v0.1.1.html", (fix.work / "README.md").read_bytes())
                (fix.work / "README.md").unlink()
                bad = fix.commit_all(name)
            elif name == "symlink in latest":
                p = fix.work / "vocabulary/latest/index.html"
                p.unlink()
                p.symlink_to("../versioned/dkgm-vocabulary-v0.1.0.html")
                bad = fix.commit_all(name)
            elif name == "executable in latest":
                fix.write("vocabulary/latest/index.html", b"html-exec", executable=True)
                bad = fix.commit_all(name)
            elif name == "submodule in latest":
                def add_submodule(env):
                    subprocess.run(
                        ["git", "update-index", "--add", "--cacheinfo", f"160000,{event_sha},vocabulary/latest/submod"],
                        cwd=fix.work, env=env, check=True, capture_output=True,
                    )
                bad = fix.create_commit_with_tree(event_sha, name, add_submodule)
            elif name == "directory file collision":
                def collide(env):
                    blob = fix.hash_object(b"file-at-dir")
                    subprocess.run(
                        ["git", "update-index", "--force-remove", "vocabulary/versioned/dkgm-vocabulary-v0.1.0.html"],
                        cwd=fix.work, env=env, check=True, capture_output=True,
                    )
                    subprocess.run(
                        ["git", "update-index", "--add", "--cacheinfo", f"100644,{blob},vocabulary/versioned/dkgm-vocabulary-v0.1.0.html/nested.html"],
                        cwd=fix.work, env=env, check=True, capture_output=True,
                    )
                bad = fix.create_commit_with_tree(event_sha, name, collide)
            else:
                raise AssertionError(f"Unknown mutation {name}")
            fix.push_main(bad)
            fix.git("checkout", "-q", "--detach", event_sha)
            return fix, event_sha, bad

        cases = (
            "modify versioned html",
            "delete versioned html",
            "add versioned html without ttl",
            "add versioned ttl",
            "modify versioned ttl",
            "delete versioned ttl",
            "delete latest index",
            "delete latest ttl",
            "modify script",
            "modify workflow",
            "modify readme",
            "nested versioned subdir",
            "nested latest subdir",
            "leading zero versioned html",
            "extra file in versioned",
            "rename into versioned",
            "symlink in latest",
            "executable in latest",
            "submodule in latest",
            "directory file collision",
        )
        for name in cases:
            with self.subTest(case=name):
                fix, event_sha, bad = make_bad_commit(name)
                proc = self.run_helper(
                    fix, ["prepare-build"],
                    extra_env=self.env_build(
                        fix, event_sha,
                        GITHUB_WORKFLOW_REF=f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                        GITHUB_EVENT_NAME="push",
                        INPUT_SOURCE_REF=bad,
                    ),
                )
                self.assertNotEqual(proc.returncode, 0, f"Expected failure for {name}")
                self.assertEqual(fix.git("rev-parse", "HEAD"), event_sha)

    # --- B3/B4: stage-verify ---

    def test_stage_verify_accepts_same_and_promoted_commits_and_survives_main_advance(self):
        # 1. Direct dispatch E == B == D == C (with complete pairs).
        with self.subTest(mode="direct-same-commit"):
            fix = self.make_fixture()
            fix.seed_base_release()
            event_sha = fix.commit_promoted_child()  # complete v0.1.0 + v0.1.1
            fix.commit_newer_main()  # advance main with v0.1.2
            fix.push_main("HEAD")
            fix.git("checkout", "-q", "--detach", event_sha)

            proc = self.run_helper(
                fix, ["stage-verify"],
                extra_env=self.env_stage(
                    fix, event_sha, event_sha, event_sha,
                    GITHUB_WORKFLOW_REF=f"{DOCS_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="workflow_dispatch",
                    INPUT_SOURCE_REF="",
                ),
            )
            self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
            outputs = _parse_github_output(fix.github_output)
            stage_root = Path(outputs["stage_root"])
            vocab_dir = Path(outputs["vocabulary_dir"])
            self.assertEqual(vocab_dir, stage_root / "vocabulary")
            self.assertEqual(stage_root.parent, fix.runner_temp.resolve())
            self.assertTrue(stage_root.name.startswith("directkg-verify-"))
            self.assertEqual((vocab_dir / "latest/dkgm-vocabulary.ttl").read_bytes(), b"ttl-0.1.1")
            self.assertFalse((vocab_dir / "versioned/dkgm-vocabulary-v0.1.2.ttl").exists())
            self.assertEqual(fix.git("rev-parse", "HEAD"), event_sha)
            self.assertEqual(fix.git("status", "--porcelain", "--untracked-files=all"), "")

        # 2. Reusable caller promoted child D != E after main advanced to M.
        with self.subTest(mode="reusable-promoted-child"):
            fix = self.make_fixture()
            event_sha = fix.seed_base_release()
            deployed_sha = fix.commit_promoted_child()
            fix.commit_newer_main()
            fix.push_main("HEAD")
            fix.git("checkout", "-q", "--detach", event_sha)

            proc = self.run_helper(fix, ["stage-verify"], extra_env=self.env_stage(fix, event_sha, deployed_sha, deployed_sha))
            self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
            outputs = _parse_github_output(fix.github_output)
            stage_root = Path(outputs["stage_root"])
            vocab_dir = Path(outputs["vocabulary_dir"])
            self.assertEqual(vocab_dir, stage_root / "vocabulary")

            # Verify read-only private permissions (0o500 dirs, 0o400 files).
            for directory in (stage_root, vocab_dir, vocab_dir / "latest", vocab_dir / "versioned"):
                self.assertEqual(stat.S_IMODE(directory.stat().st_mode), 0o500, f"Expected 0o500 on {directory}")
            for file_path in (
                vocab_dir / "latest/index.html",
                vocab_dir / "latest/dkgm-vocabulary.ttl",
                vocab_dir / "versioned/dkgm-vocabulary-v0.1.0.ttl",
                vocab_dir / "versioned/dkgm-vocabulary-v0.1.0.html",
                vocab_dir / "versioned/dkgm-vocabulary-v0.1.1.ttl",
                vocab_dir / "versioned/dkgm-vocabulary-v0.1.1.html",
            ):
                self.assertEqual(stat.S_IMODE(file_path.stat().st_mode), 0o400, f"Expected 0o400 on {file_path}")

            # Verify exact D bytes (NOT E or newer main M).
            self.assertEqual((vocab_dir / "latest/index.html").read_bytes(), b"html-0.1.1")
            self.assertEqual((vocab_dir / "latest/dkgm-vocabulary.ttl").read_bytes(), b"ttl-0.1.1")
            self.assertEqual((vocab_dir / "versioned/dkgm-vocabulary-v0.1.1.html").read_bytes(), b"html-0.1.1")
            self.assertEqual({p.name for p in (vocab_dir / "latest").iterdir()}, {"index.html", "dkgm-vocabulary.ttl"})
            self.assertEqual(
                {p.name for p in (vocab_dir / "versioned").iterdir()},
                {
                    "dkgm-vocabulary-v0.1.0.ttl", "dkgm-vocabulary-v0.1.0.html",
                    "dkgm-vocabulary-v0.1.1.ttl", "dkgm-vocabulary-v0.1.1.html",
                },
            )
            # Event checkout remains untouched at E.
            self.assertEqual(fix.git("rev-parse", "HEAD"), event_sha)
            self.assertEqual(fix.git("status", "--porcelain", "--untracked-files=all"), "")

    def test_stage_verify_rejects_invalid_shas_inventories_and_runner_temp(self):
        fix = self.make_fixture()
        event_sha = fix.seed_base_release()
        deployed_sha = fix.commit_promoted_child()
        fix.push_main(deployed_sha)
        fix.git("checkout", "-q", "--detach", event_sha)

        cases = (
            ("non-main ref", {"GITHUB_REF": "refs/heads/feature"}),
            ("missing BUILD_SHA", {"BUILD_SHA": ""}),
            ("malformed BUILD_SHA", {"BUILD_SHA": "abc123"}),
            ("missing DEPLOYED_SHA", {"DEPLOYED_SHA": ""}),
            ("malformed DEPLOYED_SHA", {"DEPLOYED_SHA": "Z" * 40}),
            ("BUILD != DEPLOYED", {"BUILD_SHA": event_sha, "DEPLOYED_SHA": deployed_sha}),
            ("DEPLOYED != caller SHA", {"INPUT_SOURCE_REF": event_sha}),
            ("reusable workflow_dispatch empty input_source_ref", {
                "GITHUB_WORKFLOW_REF": f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                "GITHUB_EVENT_NAME": "workflow_dispatch",
                "INPUT_SOURCE_REF": "",
            }),
            ("empty RUNNER_TEMP", {"RUNNER_TEMP": ""}),
            ("missing RUNNER_TEMP", {"RUNNER_TEMP": str(fix.base / "nonexistent-temp")}),
            ("relative RUNNER_TEMP", {"RUNNER_TEMP": "relative/tmp"}),
        )
        for label, overrides in cases:
            with self.subTest(case=label):
                proc = self.run_helper(
                    fix, ["stage-verify"],
                    extra_env=self.env_stage(fix, event_sha, deployed_sha, deployed_sha, **overrides),
                )
                self.assertNotEqual(proc.returncode, 0, f"Expected failure for {label}")
                self.assertEqual(fix.git("rev-parse", "HEAD"), event_sha)

        with self.subTest(case="reusable workflow_dispatch empty input_source_ref on complete commit"):
            fix_wd = self.make_fixture()
            fix_wd.seed_base_release()
            complete_sha = fix_wd.commit_promoted_child()
            fix_wd.push_main(complete_sha)
            fix_wd.git("checkout", "-q", "--detach", complete_sha)
            proc = self.run_helper(
                fix_wd, ["stage-verify"],
                extra_env=self.env_stage(
                    fix_wd, complete_sha, complete_sha, complete_sha,
                    GITHUB_WORKFLOW_REF=f"{CALLER_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="workflow_dispatch",
                    INPUT_SOURCE_REF="",
                ),
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertEqual(fix_wd.git("rev-parse", "HEAD"), complete_sha)

        with self.subTest(case="symlinked RUNNER_TEMP"):
            sym_temp = fix.base / "symlink-runner-temp"
            sym_temp.symlink_to(fix.runner_temp, target_is_directory=True)
            proc = self.run_helper(
                fix, ["stage-verify"],
                extra_env=self.env_stage(fix, event_sha, deployed_sha, deployed_sha, RUNNER_TEMP=str(sym_temp)),
            )
            self.assertNotEqual(proc.returncode, 0)

        with self.subTest(case="incomplete pair in D"):
            # E itself has v0.1.1.ttl without v0.1.1.html, so staging E == D must fail inventory check.
            proc = self.run_helper(
                fix, ["stage-verify"],
                extra_env=self.env_stage(
                    fix, event_sha, event_sha, event_sha,
                    GITHUB_WORKFLOW_REF=f"{DOCS_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="workflow_dispatch",
                    INPUT_SOURCE_REF="",
                ),
            )
            self.assertNotEqual(proc.returncode, 0)

        with self.subTest(case="unpromoted D"):
            fix2 = self.make_fixture()
            e2 = fix2.seed_base_release()
            fix2.push_main(e2)
            d2 = fix2.commit_promoted_child()  # not pushed
            fix2.git("checkout", "-q", "--detach", e2)
            proc = self.run_helper(fix2, ["stage-verify"], extra_env=self.env_stage(fix2, e2, d2, d2))
            self.assertNotEqual(proc.returncode, 0)

        with self.subTest(case="non-first-parent D"):
            fix_s = self.make_fixture()
            e_s = fix_s.seed_base_release()
            fix_s.git("checkout", "-q", "-b", "side", e_s)
            d_s = fix_s.commit_promoted_child()
            fix_s.git("checkout", "-q", "main")
            fix_s.write("README.md", "advance\n")
            fix_s.commit_all("Advance")
            fix_s.git("merge", "--no-ff", "-qm", "Merge side", "side")
            fix_s.push_main("HEAD")
            fix_s.git("checkout", "-q", "--detach", e_s)
            proc = self.run_helper(fix_s, ["stage-verify"], extra_env=self.env_stage(fix_s, e_s, d_s, d_s))
            self.assertNotEqual(proc.returncode, 0)

        with self.subTest(case="modified versioned ttl between E and D"):
            fix_t = self.make_fixture()
            e_t = fix_t.seed_base_release()
            fix_t.write("vocabulary/versioned/dkgm-vocabulary-v0.1.1.ttl", b"tampered-ttl")
            d_t = fix_t.commit_promoted_child()
            fix_t.push_main(d_t)
            fix_t.git("checkout", "-q", "--detach", e_t)
            proc = self.run_helper(fix_t, ["stage-verify"], extra_env=self.env_stage(fix_t, e_t, d_t, d_t))
            self.assertNotEqual(proc.returncode, 0)

        with self.subTest(case="extra file in D versioned"):
            fix3 = self.make_fixture()
            fix3.seed_base_release()
            fix3.write("vocabulary/versioned/extra.txt", b"extra")
            bad = fix3.commit_promoted_child()
            fix3.push_main(bad)
            fix3.git("checkout", "-q", "--detach", bad)
            proc = self.run_helper(
                fix3, ["stage-verify"],
                extra_env=self.env_stage(
                    fix3, bad, bad, bad,
                    GITHUB_WORKFLOW_REF=f"{DOCS_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="workflow_dispatch",
                    INPUT_SOURCE_REF="",
                ),
            )
            self.assertNotEqual(proc.returncode, 0)

        with self.subTest(case="nested subdir in D versioned"):
            fix_n = self.make_fixture()
            fix_n.seed_base_release()
            fix_n.write("vocabulary/versioned/sub/nested.html", b"nested")
            bad = fix_n.commit_promoted_child()
            fix_n.push_main(bad)
            fix_n.git("checkout", "-q", "--detach", bad)
            proc = self.run_helper(
                fix_n, ["stage-verify"],
                extra_env=self.env_stage(
                    fix_n, bad, bad, bad,
                    GITHUB_WORKFLOW_REF=f"{DOCS_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="workflow_dispatch",
                    INPUT_SOURCE_REF="",
                ),
            )
            self.assertNotEqual(proc.returncode, 0)

        with self.subTest(case="missing latest file in D"):
            fix_m = self.make_fixture()
            fix_m.seed_base_release()
            (fix_m.work / "vocabulary/latest/index.html").unlink()
            bad = fix_m.commit_all("missing latest")
            fix_m.push_main(bad)
            fix_m.git("checkout", "-q", "--detach", bad)
            proc = self.run_helper(
                fix_m, ["stage-verify"],
                extra_env=self.env_stage(
                    fix_m, bad, bad, bad,
                    GITHUB_WORKFLOW_REF=f"{DOCS_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="workflow_dispatch",
                    INPUT_SOURCE_REF="",
                ),
            )
            self.assertNotEqual(proc.returncode, 0)

        with self.subTest(case="symlink mode in D latest"):
            fix_sym = self.make_fixture()
            fix_sym.seed_base_release()
            fix_sym.write("vocabulary/versioned/dkgm-vocabulary-v0.1.1.html", b"html-0.1.1")
            fix_sym.write("vocabulary/latest/dkgm-vocabulary.ttl", b"ttl-0.1.1")
            p = fix_sym.work / "vocabulary/latest/index.html"
            p.unlink()
            p.symlink_to("../versioned/dkgm-vocabulary-v0.1.1.html")
            bad = fix_sym.commit_all("symlink latest")
            fix_sym.push_main(bad)
            fix_sym.git("checkout", "-q", "--detach", bad)
            proc = self.run_helper(
                fix_sym, ["stage-verify"],
                extra_env=self.env_stage(
                    fix_sym, bad, bad, bad,
                    GITHUB_WORKFLOW_REF=f"{DOCS_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="workflow_dispatch",
                    INPUT_SOURCE_REF="",
                ),
            )
            self.assertNotEqual(proc.returncode, 0)

        with self.subTest(case="executable mode in D latest"):
            fix4 = self.make_fixture()
            fix4.seed_base_release()
            fix4.write("vocabulary/versioned/dkgm-vocabulary-v0.1.1.html", b"html-0.1.1")
            fix4.write("vocabulary/latest/dkgm-vocabulary.ttl", b"ttl-0.1.1")
            fix4.write("vocabulary/latest/index.html", b"html-0.1.1", executable=True)
            bad = fix4.commit_all("exec latest")
            fix4.push_main(bad)
            fix4.git("checkout", "-q", "--detach", bad)
            proc = self.run_helper(
                fix4, ["stage-verify"],
                extra_env=self.env_stage(
                    fix4, bad, bad, bad,
                    GITHUB_WORKFLOW_REF=f"{DOCS_WORKFLOW_ID}@refs/heads/main",
                    GITHUB_EVENT_NAME="workflow_dispatch",
                    INPUT_SOURCE_REF="",
                ),
            )
            self.assertNotEqual(proc.returncode, 0)

    # --- R2-N3: cleanup-stage ---

    def test_cleanup_stage_removes_readonly_stage_and_is_idempotent(self):
        fix = self.make_fixture()
        event_sha = fix.seed_base_release()
        deployed_sha = fix.commit_promoted_child()
        fix.push_main(deployed_sha)
        fix.git("checkout", "-q", "--detach", event_sha)

        stage_proc = self.run_helper(fix, ["stage-verify"], extra_env=self.env_stage(fix, event_sha, deployed_sha, deployed_sha))
        self.assertEqual(stage_proc.returncode, 0, stage_proc.stderr or stage_proc.stdout)
        stage_root = Path(_parse_github_output(fix.github_output)["stage_root"])
        self.assertTrue(stage_root.is_dir())

        cleanup_proc = self.run_helper(
            fix, ["cleanup-stage", "--stage-root", str(stage_root)],
            extra_env={"RUNNER_TEMP": str(fix.runner_temp)},
        )
        self.assertEqual(cleanup_proc.returncode, 0, cleanup_proc.stderr or cleanup_proc.stdout)
        self.assertFalse(stage_root.exists())
        self.assertEqual(fix.git("rev-parse", "HEAD"), event_sha)
        self.assertEqual(fix.git("status", "--porcelain", "--untracked-files=all"), "")

        # Idempotent second run.
        second_proc = self.run_helper(
            fix, ["cleanup-stage", "--stage-root", str(stage_root)],
            extra_env={"RUNNER_TEMP": str(fix.runner_temp)},
        )
        self.assertEqual(second_proc.returncode, 0, second_proc.stderr or second_proc.stdout)

    def test_cleanup_stage_rejects_unsafe_targets(self):
        fix = self.make_fixture()
        fix.seed_base_release()

        outside_dir = fix.base / "directkg-verify-outside"
        outside_dir.mkdir()
        wrong_prefix = fix.runner_temp / "other-prefix-123"
        wrong_prefix.mkdir()
        real_stage = fix.runner_temp / "directkg-verify-real"
        real_stage.mkdir()
        nested = real_stage / "vocabulary"
        nested.mkdir()
        symlink_stage = fix.runner_temp / "directkg-verify-symlink"
        symlink_stage.symlink_to(outside_dir, target_is_directory=True)
        traversal = f"{real_stage}/../directkg-verify-outside"

        cases = (
            ("empty path", "", {"RUNNER_TEMP": str(fix.runner_temp)}),
            ("RUNNER_TEMP itself", str(fix.runner_temp), {"RUNNER_TEMP": str(fix.runner_temp)}),
            ("outside dir", str(outside_dir), {"RUNNER_TEMP": str(fix.runner_temp)}),
            ("wrong prefix", str(wrong_prefix), {"RUNNER_TEMP": str(fix.runner_temp)}),
            ("nested child", str(nested), {"RUNNER_TEMP": str(fix.runner_temp)}),
            ("path traversal", traversal, {"RUNNER_TEMP": str(fix.runner_temp)}),
            ("symlinked stage_root", str(symlink_stage), {"RUNNER_TEMP": str(fix.runner_temp)}),
            ("event checkout", str(fix.work), {"RUNNER_TEMP": str(fix.runner_temp)}),
        )
        for label, target, env in cases:
            with self.subTest(case=label):
                proc = self.run_helper(fix, ["cleanup-stage", "--stage-root", target], extra_env=env)
                self.assertNotEqual(proc.returncode, 0, f"Expected failure for {label}")

        self.assertTrue(outside_dir.is_dir(), "Outside directory must remain untouched")
        self.assertTrue(wrong_prefix.is_dir(), "Wrong-prefix directory must remain untouched")
        self.assertTrue(real_stage.is_dir(), "Real stage dir must remain untouched after rejected nested/traversal calls")
        self.assertTrue(symlink_stage.is_symlink(), "Rejected symlink must remain untouched")

        with self.subTest(case="symlinked RUNNER_TEMP"):
            sym_temp = fix.base / "sym-temp"
            sym_temp.symlink_to(fix.runner_temp, target_is_directory=True)
            proc = self.run_helper(
                fix, ["cleanup-stage", "--stage-root", str(real_stage)],
                extra_env={"RUNNER_TEMP": str(sym_temp)},
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertTrue(real_stage.is_dir())

        with self.subTest(case="missing RUNNER_TEMP"):
            proc = self.run_helper(
                fix, ["cleanup-stage", "--stage-root", str(real_stage)],
                omit_env=("RUNNER_TEMP",),
            )
            self.assertNotEqual(proc.returncode, 0)
            self.assertTrue(real_stage.is_dir())

    def test_cleanup_stage_does_not_follow_nested_symlink_inside_stage(self):
        fix = self.make_fixture()
        fix.seed_base_release()
        outside_file = fix.base / "outside-secret.txt"
        outside_file.write_text("keep-me", encoding="utf-8")
        stage = fix.runner_temp / "directkg-verify-nested-sym"
        stage.mkdir()
        (stage / "link").symlink_to(outside_file)
        os.chmod(stage, 0o500)

        proc = self.run_helper(
            fix, ["cleanup-stage", "--stage-root", str(stage)],
            extra_env={"RUNNER_TEMP": str(fix.runner_temp)},
        )
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        self.assertFalse(stage.exists())
        self.assertEqual(outside_file.read_text(encoding="utf-8"), "keep-me")


if __name__ == "__main__":
    unittest.main()
