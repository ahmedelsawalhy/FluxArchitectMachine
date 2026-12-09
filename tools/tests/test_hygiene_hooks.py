"""T0: the hygiene hooks refuse forbidden terms and absolute local paths, in files and in commit messages.

Fixtures are built at run time in a throw-away repository from fragments, so this file never holds a literal
forbidden term or path (the check excludes tools/tests, and the public tree should still stay clean)."""
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TERM = "zz" + "forbidden" + "zz"


def git(cwd, *args, check=True):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=check)


class HygieneHooks(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="hyg-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        git(self.tmp, "init", "-q")
        git(self.tmp, "config", "user.email", "t@example.org")
        git(self.tmp, "config", "user.name", "t")
        git(self.tmp, "config", "commit.gpgsign", "false")
        shutil.copytree(ROOT / "scripts", self.tmp / "scripts")
        (self.tmp / "docs" / "evidence-local").mkdir(parents=True)
        (self.tmp / "docs" / "evidence-local" / "scrub-terms.txt").write_text(TERM + "\n", encoding="utf-8")
        (self.tmp / ".gitignore").write_text("docs/evidence-local/\n", encoding="utf-8")
        git(self.tmp, "config", "core.hooksPath", "scripts/hooks")

    def commit(self, name, text, message="clean message"):
        (self.tmp / name).write_text(text, encoding="utf-8")
        git(self.tmp, "add", ".gitignore", name)
        return git(self.tmp, "commit", "-q", "-m", message, check=False)

    def test_clean_commit_passes(self):
        self.assertEqual(self.commit("a.md", "plain text\nhttps://learn.microsoft.com/x\n").returncode, 0)

    def test_listed_term_in_a_file_is_refused(self):
        r = self.commit("a.md", "line one\nhas " + TERM.upper() + " here\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("a.md:2", r.stdout + r.stderr)
        self.assertNotIn(TERM, (r.stdout + r.stderr).lower())  # file and line only, never the text

    def test_windows_drive_path_is_refused(self):
        self.assertNotEqual(self.commit("a.md", "see " + "C" + ":" + "\\" + "work" + "\\" + "x\n").returncode, 0)

    def test_msys_drive_path_is_refused(self):
        self.assertNotEqual(self.commit("a.md", "see " + "/" + "e" + "/work/x\n").returncode, 0)

    def test_home_path_is_refused(self):
        self.assertNotEqual(self.commit("a.md", "see " + "/Users" + "/someone/x\n").returncode, 0)

    def test_urls_and_relative_paths_are_not_false_positives(self):
        text = "https://example.org/a/b and spec/test-method.md and a/b/c and s/e/x/ and and/or\n"
        self.assertEqual(self.commit("a.md", text).returncode, 0)

    def test_term_in_commit_message_is_refused(self):
        self.assertNotEqual(self.commit("a.md", "ok\n", message="work for " + TERM).returncode, 0)

    def test_path_in_commit_message_is_refused(self):
        self.assertNotEqual(self.commit("a.md", "ok\n", message="from " + "D" + ":" + "/dir/file").returncode, 0)

    def test_missing_term_list_refuses_everything(self):
        (self.tmp / "docs" / "evidence-local" / "scrub-terms.txt").unlink()
        self.assertNotEqual(self.commit("a.md", "ok\n").returncode, 0)

    def test_staged_blob_is_checked_not_the_working_tree(self):
        (self.tmp / "a.md").write_text("bad " + TERM + "\n", encoding="utf-8")
        git(self.tmp, "add", "a.md")
        (self.tmp / "a.md").write_text("clean again\n", encoding="utf-8")  # unstaged edit hides it from the working tree
        r = git(self.tmp, "commit", "-q", "-m", "x", check=False)
        self.assertNotEqual(r.returncode, 0)

    def test_history_mode_flags_a_bad_message_already_committed(self):
        self.assertEqual(self.commit("a.md", "ok\n").returncode, 0)
        git(self.tmp, "config", "core.hooksPath", "none")  # simulate a commit made without the hook
        self.assertEqual(self.commit("b.md", "ok\n", message="mentions " + TERM).returncode, 0)
        r = subprocess.run(["bash", "scripts/scrub-check.sh", "--history", "HEAD~1..HEAD"], cwd=self.tmp, capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        self.assertIn("commit:", r.stdout)

    def run_check(self, *args):
        return subprocess.run(["bash", "scripts/scrub-check.sh", *args], cwd=self.tmp, capture_output=True, text=True)

    def test_unc_path_is_refused(self):
        unc = "\\" * 2 + "server" + "\\" + "share"
        self.assertNotEqual(self.commit("a.md", "see " + unc + "\n").returncode, 0)

    def test_file_name_with_a_term_is_refused(self):
        r = self.commit("note-" + TERM + ".md", "ok\n")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("file-name:", r.stdout + r.stderr)

    def test_comment_lines_in_the_term_list_are_ignored_and_a_comment_only_list_fails_closed(self):
        terms = self.tmp / "docs" / "evidence-local" / "scrub-terms.txt"
        terms.write_text("# category: example\n" + TERM + "\n\n", encoding="utf-8")
        self.assertNotEqual(self.commit("a.md", TERM + "\n").returncode, 0)
        terms.write_text("# only comments\n", encoding="utf-8")
        self.assertEqual(self.run_check().returncode, 2)

    def test_added_mode_finds_text_that_a_later_commit_removed(self):
        git(self.tmp, "config", "core.hooksPath", "none")
        self.assertEqual(self.commit("a.md", "ok\n").returncode, 0)
        self.assertEqual(self.commit("b.md", "leak " + TERM + "\n").returncode, 0)
        self.assertEqual(self.commit("b.md", "clean now\n").returncode, 0)
        self.assertEqual(self.run_check().returncode, 0)  # the tip is clean
        r = self.run_check("--added", "HEAD~2..HEAD")
        self.assertEqual(r.returncode, 1)
        self.assertEqual(r.stdout.count("commit:"), 1)

    def _remote_and_branch(self):
        remote = self.tmp / "remote.git"
        git(self.tmp, "init", "-q", "--bare", str(remote))
        git(self.tmp, "remote", "add", "origin", str(remote))
        return remote

    def test_pre_push_hook_refuses_a_push_containing_a_bad_commit(self):
        git(self.tmp, "config", "core.hooksPath", "none")
        self.assertEqual(self.commit("a.md", "ok\n").returncode, 0)
        self.assertEqual(self.commit("b.md", "leak " + TERM + "\n").returncode, 0)
        self.assertEqual(self.commit("b.md", "clean now\n").returncode, 0)
        git(self.tmp, "config", "core.hooksPath", "scripts/hooks")
        remote = self._remote_and_branch()
        branch = git(self.tmp, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        r = git(self.tmp, "push", "origin", branch, check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((remote / "refs" / "heads" / branch).exists())

    def test_pre_push_hook_allows_a_clean_push(self):
        self.assertEqual(self.commit("a.md", "ok\n").returncode, 0)
        self._remote_and_branch()
        branch = git(self.tmp, "rev-parse", "--abbrev-ref", "HEAD").stdout.strip()
        self.assertEqual(git(self.tmp, "push", "origin", branch, check=False).returncode, 0)

    def terms(self, *lines, raw=None):
        path = self.tmp / "docs" / "evidence-local" / "scrub-terms.txt"
        if raw is not None:
            path.write_bytes(raw)
        else:
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    def refused(self, text, name="a.md"):
        (self.tmp / name).write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
        git(self.tmp, "add", ".gitignore", name)
        refused = git(self.tmp, "commit", "-q", "-m", "x", check=False).returncode != 0
        if refused:
            git(self.tmp, "reset", "-q")  # leave nothing staged for the next case
        return refused

    def test_separator_case_and_camel_case_variants_of_a_term_are_refused(self):
        self.terms("zz_secret-name")
        for i, variant in enumerate(["ZZ SECRET NAME", "zzSecretName", "zz-secret_name", "zz secret.name", "ZZ__Secret--Name"]):
            with self.subTest(variant=variant):
                self.assertTrue(self.refused("note " + variant + " end\n", name=f"v{i}.md"))
        self.assertFalse(self.refused("zz secrets named\n", name="ok.md"))  # a different word is not the term

    def test_a_term_wrapped_over_two_lines_is_refused(self):
        self.terms("zz_secret-name")
        self.assertTrue(self.refused("text zz secret\nname more\n"))

    def test_utf16_files_are_scanned(self):
        self.terms(TERM)
        self.assertTrue(self.refused(("﻿note " + TERM + "\n").encode("utf-16-le")))
        self.assertFalse(self.refused(b"\xff\xfe" + "plain\n".encode("utf-16-le"), name="ok.md"))

    def test_wsl_style_drive_paths_are_refused(self):
        self.assertTrue(self.refused("see " + "/mnt" + "/e" + "/work/x\n"))

    def test_a_term_list_with_a_byte_order_mark_and_trailing_spaces_still_works(self):
        self.terms(raw=b"\xef\xbb\xbf# category: example\r\n" + TERM.encode() + b"  \r\n")
        self.assertTrue(self.refused("has " + TERM + "\n"))

    def test_exact_terms_do_not_match_their_loose_forms(self):
        self.terms("=zz_exact")
        self.assertTrue(self.refused("uses ZZ_EXACT here\n"))
        self.assertFalse(self.refused("the zz exact phrase\n", name="ok.md"))

    def test_added_lines_that_start_with_plus_signs_are_scanned(self):
        git(self.tmp, "config", "core.hooksPath", "none")
        self.assertEqual(self.commit("a.md", "ok\n").returncode, 0)
        self.assertEqual(self.commit("b.md", "++ leak " + TERM + "\n").returncode, 0)
        self.assertEqual(self.commit("b.md", "clean now\n").returncode, 0)
        self.assertEqual(self.run_check("--added", "HEAD~2..HEAD").returncode, 1)

    def test_cygwin_and_json_escaped_unc_paths_are_refused(self):
        self.assertTrue(self.refused("see " + "/cyg" + "drive" + "/e" + "/work\n"))
        self.assertTrue(self.refused("see " + "\\\\\\\\" + "server" + "\\\\\\\\" + "share\n", name="b.md"))

    def test_added_mode_reads_utf16_text_that_git_treats_as_binary(self):
        git(self.tmp, "config", "core.hooksPath", "none")
        self.assertEqual(self.commit("a.md", "ok\n").returncode, 0)
        (self.tmp / "u.md").write_bytes(("﻿leak " + TERM + "\n").encode("utf-16-le"))
        git(self.tmp, "add", "u.md")
        self.assertEqual(git(self.tmp, "commit", "-q", "-m", "x", check=False).returncode, 0)
        self.assertEqual(self.run_check("--added", "HEAD~1..HEAD").returncode, 1)

    def test_deleting_a_file_whose_name_has_a_term_is_not_flagged_as_an_addition(self):
        git(self.tmp, "config", "core.hooksPath", "none")
        self.assertEqual(self.commit("note-" + TERM + ".md", "ok\n").returncode, 0)
        git(self.tmp, "rm", "-q", "note-" + TERM + ".md")
        git(self.tmp, "commit", "-q", "-m", "remove it")
        self.assertEqual(self.run_check("--added", "HEAD~1..HEAD").returncode, 0)

    def test_a_tracked_file_under_the_local_evidence_folder_is_refused(self):
        self.assertEqual(self.commit("a.md", "ok\n").returncode, 0)
        (self.tmp / "docs" / "evidence-local" / "note.md").write_text("harmless\n", encoding="utf-8")
        git(self.tmp, "add", "-f", "docs/evidence-local/note.md")
        r = git(self.tmp, "commit", "-q", "-m", "x", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("local-evidence-tracked", r.stdout + r.stderr)

    def test_pre_push_refuses_an_annotated_tag_whose_message_has_a_term(self):
        self.assertEqual(self.commit("a.md", "ok\n").returncode, 0)
        remote = self._remote_and_branch()
        git(self.tmp, "tag", "-a", "v1.0.0", "-m", "release for " + TERM)
        r = git(self.tmp, "push", "origin", "v1.0.0", check=False)
        self.assertNotEqual(r.returncode, 0)
        self.assertFalse((remote / "refs" / "tags" / "v1.0.0").exists())

    def test_pre_push_allows_a_clean_annotated_tag(self):
        self.assertEqual(self.commit("a.md", "ok\n").returncode, 0)
        self._remote_and_branch()
        git(self.tmp, "tag", "-a", "v1.0.0", "-m", "release notes")
        self.assertEqual(git(self.tmp, "push", "origin", "v1.0.0", check=False).returncode, 0)


class RealTermList(unittest.TestCase):
    """Local-only: the real list (absent in a fresh public clone) must keep every category."""
    CATEGORIES = ("client names", "local roots", "KB code identifiers", "KB tool names", "KB folders and files", "KB roles")

    def test_every_category_heading_is_present_and_not_empty(self):
        path = ROOT / "docs" / "evidence-local" / "scrub-terms.txt"
        if not path.is_file():
            self.skipTest("the local term list is not present in this checkout")
        sections, current = {}, None
        for line in path.read_text(encoding="utf-8-sig").splitlines():
            line = line.strip()
            if line.lower().startswith("# category:"):
                current = line.split(":", 1)[1].strip()
                sections[current] = 0
            elif line and not line.startswith("#") and current:
                sections[current] += 1
        for category in self.CATEGORIES:
            with self.subTest(category=category):
                self.assertGreater(sections.get(category, 0), 0)


if __name__ == "__main__":
    unittest.main()
