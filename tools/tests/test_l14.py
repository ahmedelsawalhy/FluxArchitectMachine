"""L14 Public hygiene: the rule runs scripts/scrub-check.sh and maps its output to findings (file and line, never the text).

Failing fixtures are built at run time in a throw-away git repository with a throw-away term list, from string fragments,
so no forbidden term or absolute path sits in a tracked file of this repository."""
import os
import shutil
import subprocess
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from tools.library.lint import l14, run
from tools.tests.helpers import REPO

TERM = "zz" + "forbidden" + "zz"
WIN_PATH = "C" + ":" + "\\" + "work" + "\\" + "x"
HOME_PATH = "/Users" + "/someone/x"


def git(cwd, *args):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=True)


class L14(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="l14-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        (self.repo / "scripts").mkdir()
        shutil.copy(REPO / "scripts" / "scrub-check.sh", self.repo / "scripts" / "scrub-check.sh")
        git(self.repo, "add", "scripts/scrub-check.sh")                # tracked, as in the real repository
        self.terms = self.tmp / "terms.txt"                     # outside the repository, like the real untracked list
        self.terms.write_text(TERM + "\n", encoding="utf-8")
        env = mock.patch.dict(os.environ, {"SCRUB_TERMS": self.terms.as_posix()})
        env.start()
        self.addCleanup(env.stop)
        self.write("README.md", "clean text\nhttps://learn.microsoft.com/x and spec/test-method.md\n")

    def write(self, rel, text):
        p = self.repo / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
        git(self.repo, "add", rel)

    def lint(self, release=False):
        return run(self.repo, release=release, today=date(2026, 12, 9), only={"L14"})

    def both(self):
        """The rule does not depend on the mode: the same findings daily and at release."""
        daily, release = self.lint(False), self.lint(True)
        # the fixture tree holds no skill, so a release run also carries the library-wide RELEASE error: not this rule's finding
        release.findings = [f for f in release.findings if f.rule != "RELEASE"]
        self.assertEqual(daily.findings, release.findings)
        self.assertEqual(daily.checked, release.checked)
        for f in daily.findings:
            self.assertEqual((f.rule, f.severity), ("L14", "error"))
        return daily

    def test_clean_repository_passes_and_counts_the_tracked_files(self):
        rep = self.both()
        self.assertEqual(rep.findings, [])
        self.assertEqual(rep.checked["L14"], 2)       # scripts/scrub-check.sh and README.md

    def test_term_in_a_file_is_reported_by_file_and_line_without_the_text(self):
        self.write("notes/a.md", "line one\nhas " + TERM.upper() + " here\n")
        rep = self.both()
        self.assertEqual([(f.file, f.line) for f in rep.findings], [("notes/a.md", 2)])
        self.assertIn("term", rep.findings[0].message)
        for f in rep.findings:
            self.assertNotIn(TERM, f.text().lower())

    def test_absolute_paths_are_reported(self):
        self.write("a.md", "see " + WIN_PATH + "\n")
        self.write("b.md", "ok\nsee " + HOME_PATH + "\n")
        rep = self.both()
        self.assertEqual(sorted((f.file, f.line) for f in rep.findings), [("a.md", 1), ("b.md", 2)])
        self.assertTrue(all("absolute local path" in f.message for f in rep.findings))
        for f in rep.findings:
            self.assertNotIn("someone", f.text())

    def test_file_name_with_a_term_is_reported_with_line_zero(self):
        self.write("note-" + TERM + ".md", "clean\n")
        rep = self.both()
        self.assertEqual([(f.file, f.line) for f in rep.findings], [("note-" + TERM + ".md", 0)])
        self.assertIn("file name", rep.findings[0].message)

    def test_several_findings_in_one_run(self):
        self.write("a.md", TERM + "\nclean\n" + TERM + "\n")
        self.write("b.md", "see " + WIN_PATH + "\n")
        rep = self.both()
        self.assertEqual(sorted((f.file, f.line) for f in rep.findings), [("a.md", 1), ("a.md", 3), ("b.md", 1)])

    def test_the_term_list_comes_from_the_one_script_so_a_different_term_changes_the_result(self):
        self.write("a.md", "has qq" + "other" + "qq\n")
        self.assertEqual(self.both().findings, [])
        self.terms.write_text(TERM + "\nqq" + "other" + "qq\n", encoding="utf-8")
        self.assertEqual(len(self.both().findings), 1)

    def could_not_run(self):
        """The rule raised CouldNotRun: the report holds one error line, no finding, and the command would exit 2."""
        daily = self.lint(False)
        self.assertEqual(daily.findings, [])
        self.assertEqual(len(daily.errors), 1)
        self.assertIn("could not run", daily.errors[0])
        return daily.errors[0]

    def test_missing_term_list_is_a_could_not_run_error_never_a_pass(self):
        self.terms.unlink()
        self.assertIn("term list missing", self.could_not_run())

    def test_comment_only_term_list_is_a_could_not_run_error(self):
        self.terms.write_text("# only a comment\n", encoding="utf-8")
        self.could_not_run()

    def test_a_root_that_is_not_a_git_repository_could_not_run(self):
        shutil.rmtree(self.repo / ".git", onerror=lambda f, p, e: (os.chmod(p, 0o700), f(p)))
        self.could_not_run()

    def test_bash_unavailable_is_an_error_finding(self):
        with mock.patch.object(l14.shutil, "which", return_value=None):
            self.assertIn("bash is not available", self.could_not_run())

    def test_missing_script_is_an_error_finding(self):
        (self.repo / "scripts" / "scrub-check.sh").unlink()
        self.assertIn("scripts/scrub-check.sh not found", self.could_not_run())

    def fake_run(self, returncode, stdout="", stderr=""):
        real = subprocess.run

        def fake(cmd, *a, **kw):
            if cmd[0] == "git":
                return real(cmd, *a, **kw)
            return subprocess.CompletedProcess(cmd, returncode, stdout, stderr)
        return mock.patch.object(l14.subprocess, "run", side_effect=fake)

    def test_failure_exit_with_unreadable_output_is_an_error(self):
        with self.fake_run(1, "scrub-check: FAILED\nsomething odd\n"):
            rep = self.both()
        self.assertEqual(len(rep.findings), 1)
        self.assertIn("could not be read", rep.findings[0].message)

    def test_unexpected_exit_code_could_not_run_and_stderr_is_not_echoed_unless_from_the_script(self):
        with self.fake_run(7, "", "boom " + TERM):
            line = self.could_not_run()
        self.assertIn("exit code 7", line)
        self.assertNotIn(TERM, line)

    def test_timeout_could_not_run(self):
        with mock.patch.object(l14.subprocess, "run", side_effect=subprocess.TimeoutExpired("bash", 1)):
            self.assertIn("did not finish", self.could_not_run())


if __name__ == "__main__":
    unittest.main()
