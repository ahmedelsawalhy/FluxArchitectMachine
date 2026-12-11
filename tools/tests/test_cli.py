"""The command line: exit codes and the render / lint / check flow through the normal entry point (a subprocess)."""
import contextlib
import io
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from tools.library import cli, render

from tools.tests.helpers import REPO, SkeletonCase


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)


class CliBase(SkeletonCase):
    def setUp(self):
        super().setUp()
        for rel in ("skills/azure-integration-messaging/references/messaging-comparison.md",
                    "references/azure-services/service-bus.md", "references/azure-services/logic-apps.md"):
            self.put(rel, " ".join(["word"] * 160) + "\n")
        self.put("spec/s3-flow.md", (REPO / "spec" / "s3-flow.md").read_text(encoding="utf-8"))
        git(self.src, "init", "-q")
        git(self.src, "config", "user.email", "t@example.org")
        git(self.src, "config", "user.name", "t")
        git(self.src, "config", "commit.gpgsign", "false")
        git(self.src, "add", "-A")
        git(self.src, "commit", "-q", "-m", "init")

    def run_cli(self, *args):
        env = dict(os.environ, PYTHONPATH=str(REPO), PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, "-m", "tools.library.cli", *args, "--root", str(self.src)],
                              cwd=REPO, capture_output=True, text=True, env=env)


class Cli(CliBase):
    def test_render_writes_dist_and_a_manifest_with_the_tag(self):
        r = self.run_cli("render", "--tag", "v0.0.1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        manifest = (self.src / "dist" / "MANIFEST.yml").read_text(encoding="utf-8")
        self.assertIn("release_tag: v0.0.1", manifest)
        self.assertTrue((self.src / "dist" / "skills" / "azure-integration-messaging" / "SKILL.md").is_file())

    def test_tag_must_look_like_a_release_tag_and_a_release_needs_one(self):
        for bad in ("1.2.3", "v1.2", "v1.2.3-rc1", "tools-v0.1.0", "latest", ""):
            with self.subTest(tag=bad):
                r = self.run_cli("render", "--tag", bad)
                self.assertEqual(r.returncode, 2, r.stderr)
                self.assertIn("--tag", r.stderr)
        r = self.run_cli("render", "--release")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertIn("--release needs --tag", r.stderr)
        self.assertFalse((self.src / "dist").exists())     # nothing was written

    def test_a_release_cannot_be_rendered_from_dirty_sources(self):
        for command in ("render", "check"):
            with self.subTest(command=command):
                r = self.run_cli(command, "--release", "--tag", "v0.0.1", "--allow-dirty")
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertEqual(len([l for l in r.stderr.splitlines() if l.strip()]), 1, r.stderr)
                self.assertIn("--allow-dirty", r.stderr)
                self.assertNotIn("Traceback", r.stderr)
                self.assertFalse((self.src / "dist").exists())

    def test_release_lint_fails_when_the_library_has_no_skill_and_daily_lint_does_not(self):
        shutil.rmtree(self.src / "skills")
        daily = self.run_cli("lint", "--today", "2026-12-09", "--rule", "L02")
        self.assertEqual(daily.returncode, 0, daily.stdout + daily.stderr)
        release = self.run_cli("lint", "--release", "--today", "2026-12-09", "--rule", "L02")
        self.assertEqual(release.returncode, 1, release.stdout + release.stderr)
        self.assertNotIn("Traceback", release.stderr)
        self.assertRegex(release.stdout, r"ERROR RELEASE skills .*no skill")

    def test_render_refuses_uncommitted_changes_in_the_plugin_template_too(self):
        self.put("plugin/plugin.json", '{"name": "example-plugin"}\n')
        git(self.src, "add", "-A")
        git(self.src, "commit", "-q", "-m", "plugin")
        self.put("plugin/plugin.json", '{"name": "changed"}\n')
        r = self.run_cli("render")
        self.assertEqual(r.returncode, 2)
        self.assertIn("uncommitted", r.stderr)

    def test_lint_paths_limit_the_report_to_those_files(self):
        self.edit_skill(lambda s: s.replace("Use when", "Use if", 1))        # an L02 finding in the skill
        self.put("references/azure-services/service-bus.md", "{{F:oops}}\n")  # an L05 finding in a card
        args = ("lint", "--today", "2026-12-09", "--rule", "L02", "--rule", "L05")
        everything = self.run_cli(*args)
        self.assertEqual(everything.returncode, 1)
        self.assertIn("ERROR L02", everything.stdout)
        self.assertIn("ERROR L05", everything.stdout)
        only_card = self.run_cli(*args, "references")
        self.assertEqual(only_card.returncode, 1)
        self.assertIn("ERROR L05", only_card.stdout)
        self.assertNotIn("ERROR L02", only_card.stdout)
        only_skill = self.run_cli(*args, "skills/azure-integration-messaging/SKILL.md")
        self.assertIn("ERROR L02", only_skill.stdout)
        self.assertNotIn("ERROR L05", only_skill.stdout)
        clean = self.run_cli(*args, "common")
        self.assertEqual(clean.returncode, 0, clean.stdout)
        self.assertEqual(self.run_cli(*args, "no-such-folder").returncode, 2)

    def test_render_refuses_uncommitted_source_changes(self):
        (self.skill / "SKILL.md").write_text("changed\n", encoding="utf-8")
        r = self.run_cli("render")
        self.assertEqual(r.returncode, 2)
        self.assertIn("uncommitted", r.stderr)
        self.assertEqual(self.run_cli("render", "--allow-dirty").returncode, 0)

    def test_lint_exit_codes_warnings_zero_errors_one_bad_usage_two(self):
        clean = self.run_cli("lint", "--today", "2026-12-09", "--rule", "L02")
        self.assertEqual(clean.returncode, 0, clean.stdout)
        self.assertIn("L02:1", clean.stdout)  # the per-rule checked count is printed
        self.pad_body_to(1250)  # inside the warn band
        warn = self.run_cli("lint", "--today", "2026-12-09", "--rule", "L01")
        self.assertEqual(warn.returncode, 0, warn.stdout)
        self.assertIn("WARN", warn.stdout)
        self.pad_body_to(1400)  # beyond the old 10% band: still only a warning (OD23 item (f))
        advisory = self.run_cli("lint", "--today", "2026-12-09", "--rule", "L01")
        self.assertEqual(advisory.returncode, 0, advisory.stdout)
        self.assertIn("WARN", advisory.stdout)
        self.assertNotIn("ERROR", advisory.stdout)
        self.edit_skill(lambda s: s.replace("## Capability switch", "## Something else"))  # a structural error still fails
        self.assertEqual(self.run_cli("lint", "--today", "2026-12-09", "--rule", "L01").returncode, 1)
        self.assertEqual(self.run_cli("lint", "--today", "not-a-date").returncode, 2)

    def test_a_trigger_file_gap_warns_daily_and_fails_at_release(self):
        daily = self.run_cli("lint", "--today", "2026-12-09", "--rule", "L13")
        self.assertEqual(daily.returncode, 0, daily.stdout)
        self.assertIn("WARN  L13", daily.stdout)
        release = self.run_cli("lint", "--today", "2026-12-09", "--rule", "L13", "--release")
        self.assertEqual(release.returncode, 1, release.stdout)
        self.assertIn("ERROR L13", release.stdout)


class CliCouldNotRun(CliBase):
    """Exit code 2 means the check could not run: one line on stderr, no traceback."""

    def assert_could_not_run(self, r):
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(len([l for l in r.stderr.splitlines() if l.strip()]), 1, r.stderr)

    def test_malformed_facts_yaml(self):
        self.put("facts/az.yml", "- id: [unclosed\n")
        for args in (("lint",), ("render", "--allow-dirty"), ("check", "--allow-dirty")):
            with self.subTest(args=args):
                self.assert_could_not_run(self.run_cli(*args))

    def test_unreadable_source_file_names_the_file(self):
        (self.skill / "SKILL.md").write_bytes(b"\xff\xfe not utf-8\n")
        for args in (("lint",), ("render", "--allow-dirty")):
            with self.subTest(args=args):
                r = self.run_cli(*args)
                self.assert_could_not_run(r)
                self.assertIn("SKILL.md", r.stderr)

    def test_bad_dates_and_unknown_options_are_usage_errors(self):
        for args in (("render", "--allow-dirty", "--now", "yesterday"),
                     ("render", "--allow-dirty", "--now", "2026-12-09T10:00:00"),   # no offset
                     ("check", "--allow-dirty", "--now", "yesterday"),
                     ("lint", "--today", "not-a-date"),
                     ("check", "--allow-dirty", "--today", "2026-13-45"),
                     ("lint", "--rule", "L99")):
            with self.subTest(args=args):
                self.assert_could_not_run(self.run_cli(*args))

    def test_a_locked_dist_exits_2_with_one_line_and_leaves_the_previous_render_whole(self):
        self.assertEqual(self.run_cli("render").returncode, 0)
        before = {p: p.read_bytes() for p in (self.src / "dist").rglob("*") if p.is_file()}
        self.edit_skill(lambda s: s + "\nA later change.\n")
        real = render._rename

        def locked(src, dst):
            if Path(src).parent.name == ".staging" and Path(dst).name == "dist":
                raise PermissionError(13, "The process cannot access the file because it is being used by another process")
            real(src, dst)
        stderr = io.StringIO()
        with mock.patch.multiple(render, RETRY_ATTEMPTS=1, RETRY_WAIT=0), mock.patch.object(render, "_rename", locked), \
                contextlib.redirect_stderr(stderr), contextlib.redirect_stdout(io.StringIO()):
            rc = cli.main(["render", "--allow-dirty", "--root", str(self.src)])
        self.assertEqual(rc, 2)
        self.assertEqual(len(stderr.getvalue().strip().splitlines()), 1, stderr.getvalue())
        self.assertEqual({p: p.read_bytes() for p in (self.src / "dist").rglob("*") if p.is_file()}, before)

    def run_with_vocabulary(self, vocabulary: bytes | None, *args):
        """Run the tools from a copy of the package whose own spec/vocabulary.yml (read at import) is the given bytes or absent."""
        pkg = self.tmp / "pkg"
        shutil.rmtree(pkg, ignore_errors=True)
        shutil.copytree(REPO / "tools", pkg / "tools", ignore=shutil.ignore_patterns("tests", "__pycache__"))
        (pkg / "spec").mkdir(parents=True)
        if vocabulary is not None:
            (pkg / "spec" / "vocabulary.yml").write_bytes(vocabulary)
        env = dict(os.environ, PYTHONPATH=str(pkg), PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, "-m", "tools.library.cli", *args, "--root", str(self.src)],
                              cwd=pkg, capture_output=True, text=True, env=env)

    def test_a_missing_or_bad_vocabulary_is_one_line_and_exit_2_never_a_traceback(self):
        bad = {"missing": None,
               "not YAML": b"fact_ids: [unclosed\n",
               "not UTF-8": b"\xff\xfe\x00 bad\n",
               "not a mapping": b"- a list\n",
               "no pattern": b"fact_ids: {}\ndecision_id: {}\n",
               "pattern not a string": b"fact_ids: {pattern: 5}\ndecision_id: {pattern: 6}\n",
               "pattern not a regular expression": b"fact_ids: {pattern: '^F-('}\ndecision_id: {pattern: '^D-'}\n"}
        for name, content in bad.items():
            for args in (("lint",), ("render", "--allow-dirty"), ("check", "--allow-dirty"), ("lint", "--rule", "L02")):
                with self.subTest(vocabulary=name, args=args):
                    r = self.run_with_vocabulary(content, *args)
                    self.assert_could_not_run(r)
                    self.assertIn("vocabulary.yml", r.stderr)

    def test_the_same_package_with_the_real_vocabulary_runs(self):         # control for the test above
        r = self.run_with_vocabulary((REPO / "spec" / "vocabulary.yml").read_bytes(), "lint", "--today", "2026-12-09", "--rule", "L02")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_missing_root_is_a_usage_error(self):
        env = dict(os.environ, PYTHONPATH=str(REPO), PYTHONDONTWRITEBYTECODE="1")
        r = subprocess.run([sys.executable, "-m", "tools.library.cli", "lint", "--root", str(self.tmp / "nowhere")],
                           cwd=REPO, capture_output=True, text=True, env=env)
        self.assert_could_not_run(r)

    def test_sidecar_that_is_a_list_is_a_finding_not_a_crash(self):
        self.put("skills/azure-integration-messaging/skill.meta.yml", "- id\n- title\n")
        render = self.run_cli("render", "--allow-dirty")
        self.assertEqual(render.returncode, 1, render.stdout + render.stderr)
        self.assertNotIn("Traceback", render.stderr)
        self.assertIn("skill.meta.yml", render.stdout)
        lint = self.run_cli("lint", "--today", "2026-12-09", "--rule", "L03", "--rule", "L12", "--rule", "L17")
        self.assertEqual(lint.returncode, 1, lint.stdout + lint.stderr)
        self.assertNotIn("Traceback", lint.stderr)

    def test_references_that_is_not_a_list_is_a_finding_not_a_crash(self):
        self.edit_meta(lambda s: re.sub(r"^references:\n(?:  - .*\n)+", "references: 5\n", s, flags=re.M))
        r = self.run_cli("lint", "--today", "2026-12-09", "--rule", "L03", "--rule", "L12")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr)


if __name__ == "__main__":
    unittest.main()
