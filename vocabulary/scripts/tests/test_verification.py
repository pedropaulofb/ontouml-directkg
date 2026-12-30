"""HTTP verification-code tests with mocked responses, never a real deployment."""
import contextlib
import importlib.util
import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import requests

from test_publication import build


SPEC = importlib.util.spec_from_file_location("dkgm_verification", build.ROOT / "vocabulary/scripts/verify_deployment.py")
verification = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = verification
with patch.dict(sys.modules, {"build": build}):
    SPEC.loader.exec_module(verification)

PROVENANCE_SCRIPT = build.ROOT / "vocabulary/scripts/publication_provenance.py"
CANONICAL_REPO = "pedropaulofb/ontouml-directkg"
CANONICAL_ORIGIN = f"https://github.com/{CANONICAL_REPO}"
CALLER_WORKFLOW_REF = f"{CANONICAL_REPO}/.github/workflows/publish-vocabulary.yml@refs/heads/main"


def response(status=200, body=b"", *, location=None, media="text/html"):
    result = requests.Response()
    result.status_code = status
    result._content = body
    result.headers["Content-Type"] = media
    if location is not None:
        result.headers["Location"] = location
    return result


class FakeSession:
    def __init__(self, vocabulary_dir=None):
        self.calls = []
        self.responses = {}
        specs = verification.route_specs() if vocabulary_dir is None else verification.route_specs(vocabulary_dir=vocabulary_dir)
        for uri, accept, status, target, source in specs:
            self.responses[(uri, accept)] = response(status, location=target)
            self.responses[(target, accept)] = response(body=source.read_bytes(), media=accept)

    def get(self, url, *, headers, timeout, allow_redirects):
        self.calls.append((url, headers, timeout, allow_redirects))
        result = self.responses[(url, headers["Accept"])]
        if isinstance(result, list):
            result = result.pop(0)
        if isinstance(result, Exception):
            raise result
        return result


def copy_release_subset(target_vocab: Path, versions: tuple[str, ...]) -> None:
    """Copy a valid flat subset of real repository vocabulary artifacts."""
    latest = target_vocab / "latest"
    versioned = target_vocab / "versioned"
    latest.mkdir(parents=True, exist_ok=True)
    versioned.mkdir(parents=True, exist_ok=True)
    for version in versions:
        for suffix in ("ttl", "html"):
            src = build.ROOT / f"vocabulary/versioned/dkgm-vocabulary-v{version}.{suffix}"
            shutil.copyfile(src, versioned / src.name)
    highest = versions[-1]
    shutil.copyfile(
        build.ROOT / f"vocabulary/versioned/dkgm-vocabulary-v{highest}.ttl",
        latest / build.LATEST_NAME,
    )
    shutil.copyfile(
        build.ROOT / f"vocabulary/versioned/dkgm-vocabulary-v{highest}.html",
        latest / "index.html",
    )


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.session = FakeSession()
        self.sleeps = []
        self.verifier = verification.PublicVerifier(self.session, sleep=self.sleeps.append)
        self.spec = verification.route_specs()[0]

    def reject(self, kind):
        with self.assertRaises(verification.VerificationFailure) as error:
            self.verifier.check(self.spec)
        self.assertEqual(error.exception.kind, kind)
        return str(error.exception)

    def test_registered_current_and_versioned_routes(self):
        specs = verification.route_specs()
        current = specs[:4]
        self.assertEqual([(s[0], s[1], s[2]) for s in current], [
            (build.BASE, "text/html", 303), (build.BASE, "text/turtle", 303),
            (build.BASE + "/docs", "text/html", 302), (build.BASE + "/ttl", "text/turtle", 302)])
        for source in build.releases():
            version = build.version_of(source)
            rows = [s for s in specs if s[0] == build.BASE + "/" + version]
            self.assertEqual(len(rows), 2)
            self.assertTrue(all(s[2] == 303 and f"-v{version}." in s[3] for s in rows))

    def test_success_all_routes_bounded_requests_and_no_file_changes(self):
        before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in (build.ROOT / "vocabulary").rglob("*") if p.is_file()}
        with contextlib.redirect_stdout(io.StringIO()):
            verification.verify(self.session, sleep=self.sleeps.append)
        specs = verification.route_specs()
        targets = {(s[3], s[1]) for s in specs}
        self.assertEqual(len(self.session.calls), len(specs) + len(targets))
        self.assertTrue(all(call[2:] == (verification.TIMEOUT, False) for call in self.session.calls))
        self.assertEqual(self.sleeps, [])
        self.assertEqual({p: (p.read_bytes(), p.stat().st_mtime_ns) for p in before}, before)

    def test_wrong_pid_redirect_status_and_destination_are_not_retried(self):
        uri, accept, status, target, _ = self.spec
        for result in (response(301, location=target), response(status, location="https://example.org/wrong")):
            self.session.responses[(uri, accept)] = result
            self.reject("redirect")
        self.assertEqual(self.sleeps, [])
        self.assertEqual(len(self.session.calls), 2)

    def test_ordinary_https_canonicalization_is_accepted(self):
        _, accept, _, target, source = self.spec
        canonical = "https://example.org/canonical/vocabulary.html"
        self.session.responses[(target, accept)] = response(301, location=canonical)
        self.session.responses[(canonical, accept)] = response(body=source.read_bytes())
        self.assertEqual(self.verifier.check(self.spec), canonical)

    def test_cyclic_unsafe_and_excessive_redirects_fail(self):
        _, accept, _, target, _ = self.spec
        for destination in (target, "http://example.org/downgrade"):
            self.session.responses[(target, accept)] = response(302, location=destination)
            self.reject("redirect")
        for index in range(7):
            url = target if index == 0 else f"https://example.org/hop{index}"
            self.session.responses[(url, accept)] = response(302, location=f"https://example.org/hop{index + 1}")
        self.assertIn("five", self.reject("redirect"))

    def test_incorrect_html_or_turtle_bytes_fail_with_hash_diagnostics(self):
        for spec in verification.route_specs()[:2]:
            with self.subTest(accept=spec[1]):
                self.spec = spec
                self.session.responses[(spec[3], spec[1])] = response(body=b"wrong version", media=spec[1])
                message = self.reject("content")
                self.assertIn("SHA-256", message)
                self.assertIn(str(spec[4]), message)

    def test_bad_content_type_fails_and_turtle_static_fallback_is_allowed(self):
        _, accept, _, target, source = self.spec
        self.session.responses[(target, accept)] = response(body=source.read_bytes(), media="application/json")
        self.assertIn("Content-Type", self.reject("content"))
        self.spec = verification.route_specs()[1]
        self.session.responses[(self.spec[3], self.spec[1])] = response(body=self.spec[4].read_bytes(), media="text/plain")
        self.verifier.check(self.spec)

    def test_timeouts_and_external_statuses_are_bounded_and_distinct(self):
        uri, accept, *_ = self.spec
        for failure in (requests.Timeout("fixture timeout"), response(503), response(429)):
            with self.subTest(failure=failure):
                self.session.responses[(uri, accept)] = failure
                self.sleeps.clear()
                start = len(self.session.calls)
                self.reject("external")
                self.assertEqual(len(self.session.calls) - start, 3)
                self.assertEqual(self.sleeps, [1, 2])

    def test_transient_failure_and_propagating_content_can_recover(self):
        uri, accept, status, target, source = self.spec
        self.session.responses[(uri, accept)] = [response(503), response(status, location=target), response(status, location=target)]
        self.session.responses[(target, accept)] = [response(body=b"old cached content"), response(body=source.read_bytes())]
        self.verifier.check(self.spec)
        self.assertEqual(self.sleeps, [1, 2])

    def test_unavailable_representation_is_not_a_semantic_failure(self):
        self.session.responses[(self.spec[3], self.spec[1])] = response(404)
        message = self.reject("availability")
        self.assertIn("HTTP 404", message)
        self.assertNotIn("semantic", message)
        self.assertEqual(self.sleeps, [1, 2])

    def test_command_failure_classification(self):
        for kind, code in (("external", 2), ("availability", 1), ("content", 1), ("redirect", 1)):
            with self.subTest(kind=kind):
                failure = verification.VerificationFailure(kind, "fixture failure")
                output = io.StringIO()
                with patch.object(verification, "verify", side_effect=failure), \
                        patch.object(verification.requests, "Session", return_value=MagicMock()), \
                        contextlib.redirect_stdout(output):
                    self.assertEqual(verification.main(), code)
                self.assertIn("Postdeployment verification", output.getvalue())
                self.assertNotIn("RDF", output.getvalue())

    def test_route_specs_and_verify_with_staged_directory_never_leak_temp_paths(self):
        with tempfile.TemporaryDirectory() as temporary:
            temp_root = Path(temporary).resolve()
            staged = temp_root / "directkg-verify-abc" / "vocabulary"
            shutil.copytree(build.ROOT / "vocabulary/latest", staged / "latest")
            shutil.copytree(build.ROOT / "vocabulary/versioned", staged / "versioned")

            default_specs = verification.route_specs()
            staged_specs = verification.route_specs(vocabulary_dir=staged)
            self.assertEqual(len(staged_specs), len(default_specs))
            for default_row, staged_row in zip(default_specs, staged_specs):
                self.assertEqual(default_row[:4], staged_row[:4])
                self.assertNotIn(str(temp_root), staged_row[3])
                self.assertNotIn("directkg-verify-", staged_row[3])
                self.assertEqual(staged_row[4].read_bytes(), default_row[4].read_bytes())
                self.assertTrue(staged_row[4].is_relative_to(staged))

            staged_session = FakeSession(vocabulary_dir=staged)
            no_vocab_root = temp_root / "no-default-vocab-root"
            # build.check_artifacts validates current HTML branding against build.ROOT/branding;
            # omitting vocabulary/ ensures verify() cannot fall back to build.ROOT/vocabulary.
            shutil.copytree(build.ROOT / "branding", no_vocab_root / "branding")
            self.assertFalse((no_vocab_root / "vocabulary").exists())
            with patch.object(build, "ROOT", no_vocab_root), contextlib.redirect_stdout(io.StringIO()):
                verification.verify(staged_session, sleep=self.sleeps.append, vocabulary_dir=staged)
            self.assertTrue(all(str(temp_root) not in url for url, *_ in staged_session.calls))

    def test_call_time_default_root_and_distinct_staged_subset_are_respected(self):
        with tempfile.TemporaryDirectory() as temporary:
            temp_root = Path(temporary).resolve()
            alt_root = temp_root / "alt-repo"
            copy_release_subset(alt_root / "vocabulary", ("0.1.0",))
            with patch.object(build, "ROOT", alt_root):
                alt_specs = verification.route_specs()
                self.assertEqual(len(alt_specs), 8)  # 4 latest + 4 for v0.1.0
                self.assertTrue(all(spec[4].is_relative_to(alt_root / "vocabulary") for spec in alt_specs))
                alt_session = FakeSession()
                with contextlib.redirect_stdout(io.StringIO()):
                    verification.verify(alt_session, sleep=self.sleeps.append)
                self.assertTrue(all(str(temp_root) not in url for url, *_ in alt_session.calls))

            # Verify staged subset bytes are used instead of the full default root.
            subset_dir = temp_root / "subset-stage" / "vocabulary"
            copy_release_subset(subset_dir, ("0.1.0",))
            subset_session = FakeSession(vocabulary_dir=subset_dir)
            with contextlib.redirect_stdout(io.StringIO()):
                verification.verify(subset_session, sleep=self.sleeps.append, vocabulary_dir=subset_dir)
            called_urls = {url for url, *_ in subset_session.calls}
            self.assertIn(f"{build.BASE}/0.1.0", called_urls)
            self.assertNotIn(f"{build.BASE}/0.1.1", called_urls)

            # Serving default repo's newer latest/ bytes must fail content verification against staged v0.1.0.
            mismatch_session = FakeSession(vocabulary_dir=subset_dir)
            latest_spec = verification.route_specs(vocabulary_dir=subset_dir)[0]
            default_latest_bytes = (build.ROOT / "vocabulary/latest/index.html").read_bytes()
            self.assertNotEqual(default_latest_bytes, latest_spec[4].read_bytes())
            mismatch_session.responses[(latest_spec[3], latest_spec[1])] = response(body=default_latest_bytes, media="text/html")
            with self.assertRaises(verification.VerificationFailure) as error:
                verification.verify(mismatch_session, sleep=self.sleeps.append, vocabulary_dir=subset_dir)
            self.assertEqual(error.exception.kind, "content")

    def test_main_vocabulary_dir_argument_and_no_arg_compatibility(self):
        mock_session = MagicMock()
        mock_cm = MagicMock()
        mock_cm.__enter__.return_value = mock_session
        mock_cm.__exit__.return_value = False

        with patch.object(verification, "verify") as mock_verify, \
                patch.object(verification.requests, "Session", return_value=mock_cm), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(verification.main(), 0)
            mock_verify.assert_called_once_with(mock_session)

        with tempfile.TemporaryDirectory() as temporary:
            temp_root = Path(temporary).resolve()
            staged = temp_root / "vocabulary"
            copy_release_subset(staged, ("0.1.0",))
            with patch.object(verification, "verify") as mock_verify, \
                    patch.object(verification.requests, "Session", return_value=mock_cm), \
                    contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(verification.main(["--vocabulary-dir", str(staged)]), 0)
                mock_verify.assert_called_once_with(mock_session, vocabulary_dir=staged)

            # Empty argument must exit 3.
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                self.assertEqual(verification.main(["--vocabulary-dir", ""]), 3)

            # Missing, non-directory, extra-file, missing-pair, symlink dir, and symlink file must exit 3.
            missing = temp_root / "does-not-exist"
            regular_file = temp_root / "not-a-dir"
            regular_file.write_text("file", encoding="utf-8")

            extra_file = temp_root / "extra" / "vocabulary"
            copy_release_subset(extra_file, ("0.1.0",))
            (extra_file / "versioned" / "unexpected.txt").write_text("x", encoding="utf-8")

            missing_pair = temp_root / "missing-pair" / "vocabulary"
            copy_release_subset(missing_pair, ("0.1.0",))
            (missing_pair / "versioned" / "dkgm-vocabulary-v0.1.0.html").unlink()

            symlink_dir = temp_root / "symlink-vocab"
            symlink_dir.symlink_to(staged, target_is_directory=True)

            symlink_file_dir = temp_root / "symlink-file" / "vocabulary"
            copy_release_subset(symlink_file_dir, ("0.1.0",))
            target_html = symlink_file_dir / "versioned" / "dkgm-vocabulary-v0.1.0.html"
            outside_html = temp_root / "outside.html"
            outside_html.write_bytes(target_html.read_bytes())
            target_html.unlink()
            target_html.symlink_to(outside_html)

            for invalid in (missing, regular_file, extra_file, missing_pair, symlink_dir, symlink_file_dir):
                with self.subTest(invalid=invalid):
                    output = io.StringIO()
                    with contextlib.redirect_stdout(output):
                        self.assertEqual(verification.main(["--vocabulary-dir", str(invalid)]), 3)

    def test_stage_verify_feeds_verify_deployment_exact_older_bytes_without_temp_urls(self):
        self.assertTrue(PROVENANCE_SCRIPT.is_file(), f"Missing WP3 helper: {PROVENANCE_SCRIPT}")
        with tempfile.TemporaryDirectory() as temporary:
            temp_root = Path(temporary).resolve()
            bare = temp_root / "origin.git"
            work = temp_root / "work"
            runner_temp = temp_root / "runner-temp"
            runner_temp.mkdir()
            github_output = temp_root / "github_output"
            github_output.touch()

            git_env = {
                **os.environ,
                "GIT_CONFIG_COUNT": "1",
                "GIT_CONFIG_KEY_0": f"url.{bare}.insteadOf",
                "GIT_CONFIG_VALUE_0": CANONICAL_ORIGIN,
            }

            def git(cwd, *args):
                result = subprocess.run(
                    ["git", *args], cwd=cwd, env=git_env, capture_output=True, text=True, check=True,
                )
                return result.stdout.strip()

            subprocess.run(["git", "init", "--bare", "--initial-branch=main", str(bare)], check=True, capture_output=True)
            work.mkdir()
            git(work, "init", "--initial-branch=main")
            git(work, "config", "user.name", "WP3 Integration Fixture")
            git(work, "config", "user.email", "fixture@example.org")
            git(work, "remote", "add", "origin", CANONICAL_ORIGIN)

            # E: v0.1.0 complete + v0.1.1 TTL only, latest matches v0.1.0.
            copy_release_subset(work / "vocabulary", ("0.1.0",))
            shutil.copyfile(
                build.ROOT / "vocabulary/versioned/dkgm-vocabulary-v0.1.1.ttl",
                work / "vocabulary/versioned/dkgm-vocabulary-v0.1.1.ttl",
            )
            git(work, "add", "vocabulary")
            git(work, "commit", "-qm", "Event commit E")
            event_sha = git(work, "rev-parse", "HEAD")

            # D: promoted child adds v0.1.1 HTML and updates latest to v0.1.1.
            shutil.copyfile(
                build.ROOT / "vocabulary/versioned/dkgm-vocabulary-v0.1.1.html",
                work / "vocabulary/versioned/dkgm-vocabulary-v0.1.1.html",
            )
            shutil.copyfile(
                build.ROOT / "vocabulary/versioned/dkgm-vocabulary-v0.1.1.ttl",
                work / "vocabulary/latest/dkgm-vocabulary.ttl",
            )
            shutil.copyfile(
                build.ROOT / "vocabulary/versioned/dkgm-vocabulary-v0.1.1.html",
                work / "vocabulary/latest/index.html",
            )
            git(work, "add", "vocabulary")
            git(work, "commit", "-qm", "Promoted commit D")
            deployed_sha = git(work, "rev-parse", "HEAD")

            # M: newer commit advances origin/main past D with v0.1.2.
            copy_release_subset(work / "vocabulary", ("0.1.0", "0.1.1", "0.1.2"))
            git(work, "add", "vocabulary")
            git(work, "commit", "-qm", "Newer main commit M")
            git(work, "push", "-q", "origin", "HEAD:main")

            # Reset event checkout to detached E (as actions/checkout does for the event).
            git(work, "checkout", "-q", "--detach", event_sha)

            stage_env = {
                **git_env,
                "GITHUB_REPOSITORY": CANONICAL_REPO,
                "GITHUB_WORKFLOW_REF": CALLER_WORKFLOW_REF,
                "GITHUB_EVENT_NAME": "push",
                "GITHUB_REF": "refs/heads/main",
                "GITHUB_SHA": event_sha,
                "INPUT_SOURCE_REF": deployed_sha,
                "BUILD_SHA": deployed_sha,
                "DEPLOYED_SHA": deployed_sha,
                "RUNNER_TEMP": str(runner_temp),
                "GITHUB_OUTPUT": str(github_output),
            }
            staged_proc = subprocess.run(
                [sys.executable, str(PROVENANCE_SCRIPT), "stage-verify"],
                cwd=work, env=stage_env, capture_output=True, text=True,
            )
            self.assertEqual(staged_proc.returncode, 0, staged_proc.stderr or staged_proc.stdout)
            outputs = dict(
                line.split("=", 1) for line in github_output.read_text(encoding="utf-8").splitlines() if "=" in line
            )
            stage_root = Path(outputs["stage_root"])
            vocab_dir = Path(outputs["vocabulary_dir"])
            try:
                # Event checkout stays at E and clean.
                self.assertEqual(git(work, "rev-parse", "HEAD"), event_sha)
                self.assertEqual(git(work, "status", "--porcelain", "--untracked-files=all"), "")

                # Verify staged bytes match D (v0.1.0 + v0.1.1), NOT E (v0.1.0) or M (v0.1.2).
                self.assertEqual(
                    (vocab_dir / "latest/dkgm-vocabulary.ttl").read_bytes(),
                    (build.ROOT / "vocabulary/versioned/dkgm-vocabulary-v0.1.1.ttl").read_bytes(),
                )
                self.assertFalse((vocab_dir / "versioned/dkgm-vocabulary-v0.1.2.ttl").exists())

                session = FakeSession(vocabulary_dir=vocab_dir)
                with contextlib.redirect_stdout(io.StringIO()):
                    verification.verify(session, sleep=self.sleeps.append, vocabulary_dir=vocab_dir)
                self.assertTrue(all(str(runner_temp) not in url and str(stage_root) not in url for url, *_ in session.calls))
                called_urls = {url for url, *_ in session.calls}
                self.assertIn(f"{build.BASE}/0.1.1", called_urls)
                self.assertNotIn(f"{build.BASE}/0.1.2", called_urls)

                # Also confirm main(["--vocabulary-dir", ...]) invokes verify with staged path.
                mock_session = MagicMock()
                mock_cm = MagicMock()
                mock_cm.__enter__.return_value = mock_session
                mock_cm.__exit__.return_value = False
                with patch.object(verification, "verify") as mock_verify, \
                        patch.object(verification.requests, "Session", return_value=mock_cm), \
                        contextlib.redirect_stdout(io.StringIO()):
                    self.assertEqual(verification.main(["--vocabulary-dir", str(vocab_dir)]), 0)
                    mock_verify.assert_called_once_with(mock_session, vocabulary_dir=vocab_dir)
            finally:
                cleanup_proc = subprocess.run(
                    [sys.executable, str(PROVENANCE_SCRIPT), "cleanup-stage", "--stage-root", str(stage_root)],
                    cwd=work, env={**git_env, "RUNNER_TEMP": str(runner_temp)}, capture_output=True, text=True,
                )
                self.assertEqual(cleanup_proc.returncode, 0, cleanup_proc.stderr or cleanup_proc.stdout)


if __name__ == "__main__":
    unittest.main()
