"""Control-flow and provenance-security regressions for the Pages publisher (D89-02)."""
import copy
import re
import unittest

import yaml

from test_publication import build


FETCH = "git fetch --no-tags origin refs/heads/main:refs/remotes/origin/main"
GATE = "python vocabulary/scripts/build.py --check-only --publication"
REQUIRED_SHELL = "bash --noprofile --norc -euo pipefail {0}"
PREPARE_BUILD = "python3 vocabulary/scripts/publication_provenance.py prepare-build"
CHECK_PREPARE = "python3 vocabulary/scripts/publication_provenance.py check-prepare"
STAGE_VERIFY = "python3 vocabulary/scripts/publication_provenance.py stage-verify"
CLEANUP_STAGE = 'python3 vocabulary/scripts/publication_provenance.py cleanup-stage --stage-root "$STAGE_ROOT"'
VERIFY_DEPLOY = 'python vocabulary/scripts/verify_deployment.py --vocabulary-dir "$STAGED_VOCABULARY_DIR"'
ALLOWED_SOURCE_REF_EXPRS = {
    "${{ inputs.source_ref }}",
    "${{ inputs.source_ref || '' }}",
}
DEPLOYED_SHA_RE = re.compile(
    r"^\$\{\{\s*\(?\s*steps\.current\.outputs\.publish\s*==\s*'true'\s*&&\s*"
    r"steps\.deployment\.outcome\s*==\s*'success'\s*&&\s*"
    r"steps\.current\.outputs\.sha\s*\)?\s*\|\|\s*''\s*\}\}$"
)
RAW_EXPRESSION_RE = re.compile(r"\$\{\{")


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        directory = build.ROOT / ".github/workflows"
        # BaseLoader preserves the YAML key 'on' rather than applying YAML 1.1's
        # boolean interpretation; GitHub treats it as a workflow trigger key.
        self.docs = yaml.load((directory / "docs.yml").read_text(), Loader=yaml.BaseLoader)
        self.vocabulary = yaml.load((directory / "publish-vocabulary.yml").read_text(), Loader=yaml.BaseLoader)

    def command(self, steps, text):
        found = [i for i, step in enumerate(steps) if step.get("run") == text]
        self.assertEqual(len(found), 1, f"Missing or ambiguous required workflow command: {text}")
        step = steps[found[0]]
        self.assertNotIn("if", step, "Required validation must not be conditionally bypassed")
        self.assertNotIn("continue-on-error", step)
        return found[0]

    def step_index(self, steps, predicate, description):
        found = [i for i, step in enumerate(steps) if predicate(step)]
        self.assertEqual(len(found), 1, f"Missing or ambiguous workflow step: {description}")
        return found[0]

    def assert_no_raw_interpolation(self, job, name):
        for i, step in enumerate(job.get("steps", [])):
            run = step.get("run", "")
            self.assertIsNone(
                RAW_EXPRESSION_RE.search(run),
                f"Job '{name}' step {i} must pass expressions via env:, not raw ${{{{ ... }}}} in run:",
            )

    def assert_event_checkout(self, step, *, persist_credentials_false):
        with_block = step.get("with", {})
        self.assertNotIn("ref", with_block, "Event checkout must not specify a caller/output-derived ref")
        self.assertEqual(with_block.get("fetch-depth"), "0", "Event checkout must be non-shallow")
        if persist_credentials_false:
            self.assertEqual(with_block.get("persist-credentials"), "false")
        else:
            self.assertNotEqual(with_block.get("persist-credentials"), "false")

    def assert_provenance_env(self, env, required):
        self.assertIsInstance(env, dict, "Provenance step must declare explicit env mappings")
        for key, expected in required.items():
            self.assertIn(key, env, f"Missing required provenance env var: {key}")
            if isinstance(expected, set):
                self.assertIn(env[key], expected, f"Unexpected expression for {key}: {env[key]!r}")
            else:
                self.assertEqual(env[key], expected, f"Unexpected expression for {key}: {env[key]!r}")

    def assert_documentation_gate(self, workflow):
        self.assertEqual(workflow.get("cache-mode"), "none", "docs.yml must set workflow-level cache-mode: none")
        self.assertEqual(
            workflow.get("defaults", {}).get("run", {}).get("shell"),
            REQUIRED_SHELL,
            "docs.yml must enforce fail-fast bash defaults.run.shell",
        )
        self.assertIn("workflow_call", workflow["on"])
        self.assertIn("workflow_dispatch", workflow["on"])

        build_job = workflow["jobs"]["build"]
        self.assertNotIn("defaults", build_job, "build job must not override workflow defaults.run.shell")
        self.assertEqual(build_job.get("outputs", {}).get("source_sha"), "${{ steps.source.outputs.sha }}")
        self.assert_no_raw_interpolation(build_job, "build")

        steps = build_job["steps"]
        checkout_i = self.step_index(steps, lambda s: s.get("uses", "").startswith("actions/checkout@"), "build checkout")
        self.assert_event_checkout(steps[checkout_i], persist_credentials_false=True)
        fetch_i = self.command(steps, FETCH)
        source_i = self.command(steps, PREPARE_BUILD)
        source_step = steps[source_i]
        self.assertEqual(source_step.get("id"), "source")
        self.assert_provenance_env(source_step.get("env"), {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_WORKFLOW_REF": "${{ github.workflow_ref }}",
            "GITHUB_EVENT_NAME": "${{ github.event_name }}",
            "GITHUB_REF": "${{ github.ref }}",
            "GITHUB_SHA": "${{ github.sha }}",
            "INPUT_SOURCE_REF": ALLOWED_SOURCE_REF_EXPRS,
        })
        setup_py_i = self.step_index(steps, lambda s: s.get("uses", "").startswith("actions/setup-python@"), "build setup-python")
        pip_i = self.step_index(steps, lambda s: "pip install" in s.get("run", ""), "build pip install")
        zensical_i = self.step_index(steps, lambda s: "zensical build --clean --strict" in s.get("run", ""), "zensical build")
        copy_i = self.step_index(
            steps,
            lambda s: "cp -R vocabulary/latest vocabulary/versioned site/vocabulary/" in s.get("run", ""),
            "copy vocabulary",
        )
        gate_i = self.command(steps, GATE + " --site site")
        upload_i = self.step_index(
            steps,
            lambda s: s.get("uses", "").startswith("actions/upload-pages-artifact@"),
            "upload-pages-artifact",
        )

        self.assertLess(checkout_i, fetch_i)
        self.assertLess(fetch_i, source_i)
        self.assertLess(source_i, setup_py_i, "prepare-build must execute before actions/setup-python")
        self.assertLess(source_i, pip_i, "prepare-build must execute before pip install")
        self.assertLess(setup_py_i, pip_i)
        self.assertLess(pip_i, zensical_i)
        self.assertLess(fetch_i, gate_i)
        self.assertLess(copy_i, gate_i)
        self.assertLess(gate_i, upload_i)
        self.assertEqual(steps[upload_i].get("with", {}).get("path"), "site/")
        self.assertNotIn("continue-on-error", steps[upload_i])
        self.assertNotIn("if", steps[upload_i], "Upload must retain normal success-only behavior")

        deploy = workflow["jobs"]["deploy"]
        self.assertNotIn("defaults", deploy, "deploy job must not override workflow defaults.run.shell")
        self.assertEqual(deploy["needs"], "build")
        self.assertEqual(deploy["if"], "github.ref == 'refs/heads/main'")
        self.assertEqual(deploy.get("permissions"), {"pages": "write", "id-token": "write"})
        self.assertIn("environment", deploy)
        self.assert_no_raw_interpolation(deploy, "deploy")
        self.assert_deploy_outputs_and_current_step(deploy)

        publishers = [
            step for job in workflow["jobs"].values() for step in job.get("steps", [])
            if step.get("uses", "").startswith("actions/deploy-pages@")
        ]
        self.assertEqual(len(publishers), 1)

    def assert_deploy_outputs_and_current_step(self, deploy):
        outputs = deploy.get("outputs", {})
        deployed = outputs.get("deployed", "")
        self.assertIn("steps.deployment.outcome == 'success'", deployed)
        self.assertIn("steps.current.outputs.publish == 'true'", deployed)

        # R2-N1: deployed_sha must emit empty string (never serialized boolean) on skip/failure.
        deployed_sha = outputs.get("deployed_sha", "")
        self.assertRegex(
            deployed_sha,
            DEPLOYED_SHA_RE,
            f"deploy.outputs.deployed_sha must guard with publish/outcome/sha and fallback to '': {deployed_sha!r}",
        )

        deploy_steps = deploy["steps"]
        current_i = self.step_index(deploy_steps, lambda s: s.get("id") == "current", "deploy current check")
        current = deploy_steps[current_i]
        self.assertNotIn("if", current)
        self.assertNotIn("continue-on-error", current)
        self.assertEqual(current.get("env", {}).get("EXPECTED_SHA"), "${{ needs.build.outputs.source_sha }}")
        run = current.get("run", "")
        self.assertIn('git ls-remote --heads "$GITHUB_SERVER_URL/$GITHUB_REPOSITORY.git" refs/heads/main', run)
        self.assertIn("^[0-9a-f]{40}$", run)
        self.assertIn("EXPECTED_SHA", run)
        self.assertIn("REMOTE_MAIN", run)
        self.assertIn("publish=true", run)
        self.assertIn("sha=$EXPECTED_SHA", run)
        self.assertIn("publish=false", run)
        self.assertRegex(run, r'sha=(?:"|\s|$)')

        configure = self.step_index(deploy_steps, lambda s: s.get("uses", "").startswith("actions/configure-pages@"), "configure-pages")
        deploy_pages = self.step_index(deploy_steps, lambda s: s.get("uses", "").startswith("actions/deploy-pages@"), "deploy-pages")
        self.assertEqual(deploy_steps[configure].get("if"), "steps.current.outputs.publish == 'true'")
        self.assertEqual(deploy_steps[deploy_pages].get("if"), "steps.current.outputs.publish == 'true'")
        self.assertEqual(deploy_steps[deploy_pages].get("id"), "deployment")

    def assert_verify_publication(self, workflow):
        verify = workflow["jobs"]["verify-publication"]
        self.assertNotIn("defaults", verify, "verify-publication job must not override workflow defaults.run.shell")
        self.assertEqual(verify["needs"], ["build", "deploy"])
        self.assertEqual(verify["if"], "needs.deploy.outputs.deployed == 'true'")
        self.assertEqual(verify.get("timeout-minutes"), "10")
        self.assertEqual(verify["permissions"], {"contents": "read"})
        self.assert_no_raw_interpolation(verify, "verify-publication")

        steps = verify["steps"]
        checkout_i = self.step_index(steps, lambda s: s.get("uses", "").startswith("actions/checkout@"), "verify checkout")
        self.assert_event_checkout(steps[checkout_i], persist_credentials_false=True)
        fetch_i = self.command(steps, FETCH)
        stage_i = self.command(steps, STAGE_VERIFY)
        stage_step = steps[stage_i]
        self.assertEqual(stage_step.get("id"), "stage")
        self.assert_provenance_env(stage_step.get("env"), {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_WORKFLOW_REF": "${{ github.workflow_ref }}",
            "GITHUB_EVENT_NAME": "${{ github.event_name }}",
            "GITHUB_REF": "${{ github.ref }}",
            "GITHUB_SHA": "${{ github.sha }}",
            "INPUT_SOURCE_REF": ALLOWED_SOURCE_REF_EXPRS,
            "BUILD_SHA": "${{ needs.build.outputs.source_sha }}",
            "DEPLOYED_SHA": "${{ needs.deploy.outputs.deployed_sha }}",
        })
        setup_py_i = self.step_index(steps, lambda s: s.get("uses", "").startswith("actions/setup-python@"), "verify setup-python")
        pip_i = self.step_index(steps, lambda s: "pip install" in s.get("run", ""), "verify pip install")
        verify_i = self.command(steps, VERIFY_DEPLOY)
        self.assertEqual(
            steps[verify_i].get("env", {}).get("STAGED_VOCABULARY_DIR"),
            "${{ steps.stage.outputs.vocabulary_dir }}",
        )
        cleanup_i = self.step_index(steps, lambda s: s.get("run") == CLEANUP_STAGE, "verify cleanup")
        cleanup = steps[cleanup_i]
        self.assertEqual(cleanup.get("if"), "always() && steps.stage.outputs.stage_root != ''")
        self.assertEqual(cleanup.get("env", {}).get("STAGE_ROOT"), "${{ steps.stage.outputs.stage_root }}")
        self.assertNotIn("continue-on-error", cleanup)

        self.assertLess(checkout_i, fetch_i)
        self.assertLess(fetch_i, stage_i)
        self.assertLess(stage_i, setup_py_i, "stage-verify must execute before actions/setup-python")
        self.assertLess(stage_i, pip_i, "stage-verify must execute before pip install")
        self.assertLess(setup_py_i, pip_i)
        self.assertLess(pip_i, verify_i)
        self.assertLess(verify_i, cleanup_i)

    def assert_vocabulary_workflow(self, workflow):
        self.assertEqual(workflow["on"]["push"]["branches"], ["main"])
        jobs = workflow["jobs"]

        validate_job = jobs["validate"]
        validate = validate_job["steps"]
        validate_checkout_i = self.step_index(validate, lambda s: s.get("uses", "").startswith("actions/checkout@"), "validate checkout")
        self.assert_event_checkout(validate[validate_checkout_i], persist_credentials_false=True)
        self.command(validate, FETCH)
        validate_setup_i = self.step_index(validate, lambda s: s.get("uses", "").startswith("actions/setup-python@"), "validate setup-python")
        validate_setup_with = validate[validate_setup_i].get("with", {})
        self.assertEqual(validate_setup_with.get("cache"), "pip", "validate job must retain cache: pip")
        self.assertEqual(
            validate_setup_with.get("cache-dependency-path"),
            "vocabulary/scripts/requirements.txt",
            "validate job must retain cache-dependency-path",
        )
        validate_gen = next(step for step in validate if "build.py" in step.get("run", ""))
        self.assertEqual(validate_gen["run"], 'python vocabulary/scripts/build.py --publication --base "$BASE_SHA"')
        self.assertNotIn("continue-on-error", validate_gen)

        prepare = jobs["prepare"]
        self.assertEqual(prepare.get("cache-mode"), "none", "prepare job must set cache-mode: none")
        self.assertEqual(prepare["needs"], "validate")
        self.assertIn("github.ref == 'refs/heads/main'", prepare["if"])
        self.assertEqual(prepare.get("permissions"), {"contents": "write"})
        self.assert_no_raw_interpolation(prepare, "prepare")

        steps = prepare["steps"]
        checkout_i = self.step_index(steps, lambda s: s.get("uses", "").startswith("actions/checkout@"), "prepare checkout")
        self.assert_event_checkout(steps[checkout_i], persist_credentials_false=False)
        fetch_i = self.command(steps, FETCH)
        guard_i = self.command(steps, CHECK_PREPARE)
        self.assert_provenance_env(steps[guard_i].get("env"), {
            "GITHUB_REPOSITORY": "${{ github.repository }}",
            "GITHUB_EVENT_NAME": "${{ github.event_name }}",
            "GITHUB_REF": "${{ github.ref }}",
            "GITHUB_SHA": "${{ github.sha }}",
        })
        setup_py_i = self.step_index(steps, lambda s: s.get("uses", "").startswith("actions/setup-python@"), "prepare setup-python")
        prepare_setup_with = steps[setup_py_i].get("with", {})
        self.assertNotIn("cache", prepare_setup_with, "prepare job must not enable pip caching")
        self.assertNotIn("cache-dependency-path", prepare_setup_with, "prepare job must not set cache-dependency-path")
        pip_i = self.step_index(steps, lambda s: "pip install" in s.get("run", ""), "prepare pip install")
        generation_i = self.command(steps, "python vocabulary/scripts/build.py --publication")
        commit_i = self.step_index(steps, lambda s: "git commit" in s.get("run", ""), "prepare commit")
        gate_i = self.command(steps, GATE)
        push_i = self.command(steps, "git push origin HEAD:main")
        source_i = self.step_index(steps, lambda s: s.get("id") == "source", "prepare source output")
        self.assertIn("sha=$(git rev-parse HEAD)", steps[source_i].get("run", ""))

        self.assertLess(checkout_i, fetch_i)
        self.assertLess(fetch_i, guard_i)
        self.assertLess(guard_i, setup_py_i, "check-prepare must execute before actions/setup-python")
        self.assertLess(guard_i, pip_i, "check-prepare must execute before pip install")
        self.assertLess(setup_py_i, pip_i)
        self.assertLess(fetch_i, generation_i)
        self.assertLess(guard_i, generation_i)
        self.assertLess(generation_i, commit_i)
        self.assertLess(commit_i, gate_i)
        self.assertLess(gate_i, push_i)
        self.assertEqual(sum("git push" in step.get("run", "") for step in steps), 1)
        self.assertEqual(prepare.get("outputs", {}).get("source_sha"), "${{ steps.source.outputs.sha }}")

        publish_site = jobs["publish-site"]
        self.assertEqual(publish_site.get("cache-mode"), "none", "publish-site job must set cache-mode: none")
        self.assertEqual(publish_site["needs"], "prepare")
        self.assertEqual(publish_site["uses"], "./.github/workflows/docs.yml")
        self.assertEqual(publish_site.get("with", {}).get("source_ref"), "${{ needs.prepare.outputs.source_sha }}")
        self.assertEqual(
            publish_site.get("permissions"),
            {"contents": "read", "pages": "write", "id-token": "write"},
        )

    def test_manual_and_reusable_documentation_paths_have_blocking_gates(self):
        self.assert_documentation_gate(self.docs)

    def test_validation_bypass_workflow_mutations_are_rejected(self):
        mutations = (
            "missing",
            "skippable",
            "ignored failure",
            "early upload",
            "missing history",
            "unrestricted deployment",
            "missing cache-mode",
            "wrong cache-mode",
            "missing shell default",
            "output-derived ref in build",
            "shallow checkout in build",
            "missing persist-credentials false in build",
            "missing prepare-build",
            "late prepare-build after setup-python",
            "raw interpolation in build",
            "missing deployed_sha",
            "deployed_sha without empty fallback",
            "raw interpolation in deploy",
            "missing ls-remote heads check",
            "missing sha output on deploy",
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                workflow = copy.deepcopy(self.docs)
                steps = workflow["jobs"]["build"]["steps"]
                gate = next(step for step in steps if step.get("run") == GATE + " --site site")
                if mutation == "missing":
                    steps.remove(gate)
                elif mutation == "skippable":
                    gate["if"] = "false"
                elif mutation == "ignored failure":
                    gate["continue-on-error"] = "true"
                elif mutation == "early upload":
                    steps.remove(gate)
                    steps.append(gate)
                elif mutation == "missing history":
                    steps[:] = [step for step in steps if step.get("run") != FETCH]
                elif mutation == "unrestricted deployment":
                    workflow["jobs"]["deploy"]["if"] = "true"
                elif mutation == "missing cache-mode":
                    workflow.pop("cache-mode", None)
                elif mutation == "wrong cache-mode":
                    workflow["cache-mode"] = "read-write"
                elif mutation == "missing shell default":
                    workflow.pop("defaults", None)
                elif mutation == "output-derived ref in build":
                    checkout = next(s for s in steps if s.get("uses", "").startswith("actions/checkout@"))
                    checkout.setdefault("with", {})["ref"] = "${{ inputs.source_ref || github.sha }}"
                elif mutation == "shallow checkout in build":
                    checkout = next(s for s in steps if s.get("uses", "").startswith("actions/checkout@"))
                    checkout["with"]["fetch-depth"] = "1"
                elif mutation == "missing persist-credentials false in build":
                    checkout = next(s for s in steps if s.get("uses", "").startswith("actions/checkout@"))
                    checkout["with"].pop("persist-credentials", None)
                elif mutation == "missing prepare-build":
                    steps[:] = [s for s in steps if s.get("run") != PREPARE_BUILD]
                elif mutation == "late prepare-build after setup-python":
                    source_steps = [s for s in steps if s.get("run") == PREPARE_BUILD]
                    steps[:] = [s for s in steps if s.get("run") != PREPARE_BUILD]
                    setup_i = next(i for i, s in enumerate(steps) if s.get("uses", "").startswith("actions/setup-python@"))
                    steps.insert(setup_i + 1, source_steps[0] if source_steps else {"id": "source", "run": PREPARE_BUILD})
                elif mutation == "raw interpolation in build":
                    steps.append({"run": "echo ${{ inputs.source_ref }}"})
                elif mutation == "missing deployed_sha":
                    workflow["jobs"]["deploy"].get("outputs", {}).pop("deployed_sha", None)
                elif mutation == "deployed_sha without empty fallback":
                    workflow["jobs"]["deploy"].setdefault("outputs", {})["deployed_sha"] = (
                        "${{ steps.current.outputs.publish == 'true' && steps.deployment.outcome == 'success' && steps.current.outputs.sha }}"
                    )
                elif mutation == "raw interpolation in deploy":
                    workflow["jobs"]["deploy"]["steps"].append({"run": "echo ${{ needs.build.outputs.source_sha }}"})
                elif mutation == "missing ls-remote heads check":
                    current = next((s for s in workflow["jobs"]["deploy"]["steps"] if s.get("id") == "current"), None)
                    if current is not None:
                        current["run"] = current.get("run", "").replace("git ls-remote --heads", "git ls-remote")
                elif mutation == "missing sha output on deploy":
                    current = next((s for s in workflow["jobs"]["deploy"]["steps"] if s.get("id") == "current"), None)
                    if current is not None:
                        current["run"] = current.get("run", "").replace("sha=$EXPECTED_SHA", "ok=true")
                with self.assertRaises(AssertionError):
                    self.assert_documentation_gate(workflow)

    def test_vocabulary_generation_and_promotion_are_gated(self):
        self.assert_vocabulary_workflow(self.vocabulary)

    def test_vocabulary_workflow_mutations_are_rejected(self):
        mutations = (
            "missing prepare cache-mode",
            "missing publish-site cache-mode",
            "pip cache reintroduced in prepare",
            "validate pip cache removed",
            "validate cache path altered",
            "output-derived ref in prepare",
            "shallow checkout in prepare",
            "missing check-prepare",
            "late check-prepare after setup-python",
            "missing fetch in prepare",
            "raw interpolation in prepare",
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                workflow = copy.deepcopy(self.vocabulary)
                prepare = workflow["jobs"]["prepare"]
                steps = prepare["steps"]
                if mutation == "missing prepare cache-mode":
                    prepare.pop("cache-mode", None)
                elif mutation == "missing publish-site cache-mode":
                    workflow["jobs"]["publish-site"].pop("cache-mode", None)
                elif mutation == "pip cache reintroduced in prepare":
                    setup = next(s for s in steps if s.get("uses", "").startswith("actions/setup-python@"))
                    setup.setdefault("with", {})["cache"] = "pip"
                elif mutation == "validate pip cache removed":
                    setup = next(s for s in workflow["jobs"]["validate"]["steps"] if s.get("uses", "").startswith("actions/setup-python@"))
                    setup.get("with", {}).pop("cache", None)
                elif mutation == "validate cache path altered":
                    setup = next(s for s in workflow["jobs"]["validate"]["steps"] if s.get("uses", "").startswith("actions/setup-python@"))
                    setup.setdefault("with", {})["cache-dependency-path"] = "requirements-docs.txt"
                elif mutation == "output-derived ref in prepare":
                    checkout = next(s for s in steps if s.get("uses", "").startswith("actions/checkout@"))
                    checkout.setdefault("with", {})["ref"] = "main"
                elif mutation == "shallow checkout in prepare":
                    checkout = next(s for s in steps if s.get("uses", "").startswith("actions/checkout@"))
                    checkout["with"]["fetch-depth"] = "1"
                elif mutation == "missing check-prepare":
                    steps[:] = [s for s in steps if s.get("run") != CHECK_PREPARE]
                elif mutation == "late check-prepare after setup-python":
                    guard = [s for s in steps if s.get("run") == CHECK_PREPARE]
                    steps[:] = [s for s in steps if s.get("run") != CHECK_PREPARE]
                    setup_i = next(i for i, s in enumerate(steps) if s.get("uses", "").startswith("actions/setup-python@"))
                    steps.insert(setup_i + 1, guard[0] if guard else {"run": CHECK_PREPARE})
                elif mutation == "missing fetch in prepare":
                    steps[:] = [s for s in steps if s.get("run") != FETCH]
                elif mutation == "raw interpolation in prepare":
                    steps.append({"run": "echo ${{ github.sha }}"})
                with self.assertRaises(AssertionError):
                    self.assert_vocabulary_workflow(workflow)

    def test_verification_runs_only_after_successful_actual_deployment(self):
        self.assert_verify_publication(self.docs)

    def test_verification_workflow_mutations_are_rejected(self):
        mutations = (
            "output-derived ref in verify",
            "shallow checkout in verify",
            "missing fetch in verify",
            "missing stage-verify",
            "late stage-verify after setup-python",
            "missing STAGED_VOCABULARY_DIR env",
            "no-arg verify_deployment.py",
            "missing cleanup step",
            "cleanup without always()",
            "missing STAGE_ROOT env",
            "raw interpolation in verify",
        )
        for mutation in mutations:
            with self.subTest(mutation=mutation):
                workflow = copy.deepcopy(self.docs)
                verify = workflow["jobs"]["verify-publication"]
                steps = verify["steps"]
                if mutation == "output-derived ref in verify":
                    checkout = next(s for s in steps if s.get("uses", "").startswith("actions/checkout@"))
                    checkout.setdefault("with", {})["ref"] = "${{ needs.build.outputs.source_sha }}"
                elif mutation == "shallow checkout in verify":
                    checkout = next(s for s in steps if s.get("uses", "").startswith("actions/checkout@"))
                    checkout["with"]["fetch-depth"] = "1"
                elif mutation == "missing fetch in verify":
                    steps[:] = [s for s in steps if s.get("run") != FETCH]
                elif mutation == "missing stage-verify":
                    steps[:] = [s for s in steps if s.get("run") != STAGE_VERIFY]
                elif mutation == "late stage-verify after setup-python":
                    stage = [s for s in steps if s.get("run") == STAGE_VERIFY]
                    steps[:] = [s for s in steps if s.get("run") != STAGE_VERIFY]
                    setup_i = next(i for i, s in enumerate(steps) if s.get("uses", "").startswith("actions/setup-python@"))
                    steps.insert(setup_i + 1, stage[0] if stage else {"id": "stage", "run": STAGE_VERIFY})
                elif mutation == "missing STAGED_VOCABULARY_DIR env":
                    run_step = next((s for s in steps if s.get("run") == VERIFY_DEPLOY), None)
                    if run_step is not None:
                        run_step.pop("env", None)
                elif mutation == "no-arg verify_deployment.py":
                    run_step = next((s for s in steps if s.get("run") == VERIFY_DEPLOY), None)
                    if run_step is not None:
                        run_step["run"] = "python vocabulary/scripts/verify_deployment.py"
                elif mutation == "missing cleanup step":
                    steps[:] = [s for s in steps if s.get("run") != CLEANUP_STAGE]
                elif mutation == "cleanup without always()":
                    cleanup = next((s for s in steps if s.get("run") == CLEANUP_STAGE), None)
                    if cleanup is not None:
                        cleanup["if"] = "success() && steps.stage.outputs.stage_root != ''"
                elif mutation == "missing STAGE_ROOT env":
                    cleanup = next((s for s in steps if s.get("run") == CLEANUP_STAGE), None)
                    if cleanup is not None:
                        cleanup.pop("env", None)
                elif mutation == "raw interpolation in verify":
                    steps.append({"run": "echo ${{ steps.stage.outputs.stage_root }}"})
                with self.assertRaises(AssertionError):
                    self.assert_verify_publication(workflow)


if __name__ == "__main__":
    unittest.main()
