import os
import subprocess
import unittest
from datetime import date

from tools.library.lint import Context, l11, run
from tools.tests.helpers import TreeCase

CLEAN_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
SKILL = "skills/example-skill/SKILL.md"


class L11Case(TreeCase):
    def lint(self, release=False):
        return l11.check(Context(self.src, release=release, today=date(2026, 12, 9)))

    def triples(self):
        """(file, line) of the findings; the same fixture is run daily and at release and must agree."""
        daily, release = self.lint(False), self.lint(True)
        self.assertEqual(daily.findings, release.findings, "L11 does not depend on the mode")
        self.assertTrue(all(f.severity == "error" for f in daily.findings))
        return [(f.file, f.line) for f in daily.findings]

    def doc(self, text, rel="docs/page.md"):
        self.put(rel, text)
        return rel


class RelativeLinks(L11Case):
    def test_module_contract_and_a_clean_tree(self):
        self.assertEqual((l11.ID, l11.RELEASE_ONLY), ("L11", False))
        res = self.lint()
        self.assertEqual(res.findings, [])
        self.assertGreater(res.checked, 0)

    def test_links_that_resolve_pass(self):
        self.put("docs/other.md", "# Other\n")
        self.put("docs/My File.md", "# Spaced\n")
        self.put("docs/img/a.png", "x")
        self.doc("[a](other.md) [b](./other.md) [c](../common/library-common.md) [d](other.md#section) [e](other.md?plain=1)\n"
                 "![img](img/a.png) [dir](img) [dir2](img/) [sp](My%20File.md) [sp2](<My File.md>) [t](other.md \"Title\")\n"
                 "[abs](/common/library-common.md)\n\n[ref]: other.md\n[ref2]: <My File.md>\n")
        self.assertEqual(self.triples(), [])

    def test_links_that_are_not_repository_paths_are_not_checked(self):
        self.doc("[w](https://example.org/x.md) [m](mailto:someone@example.org) [f](#anchor) [p](//example.org/x) "
                 "[t](tools/{name}.md) [d](" + "C" + ":/somewhere.md)\n")
        self.assertEqual(self.triples(), [])

    def test_code_fences_inline_code_and_comments_are_ignored(self):
        self.doc("```\n[a](missing.md)\n```\n\n`[b](missing.md)` and <!-- [c](missing.md) -->\n\n<!--\n[d](missing.md)\n-->\n")
        self.assertEqual(self.triples(), [])

    def test_skeleton_and_examples_are_excluded(self):
        self.put("spec/skeleton/extra.md", "[a](missing.md)\n")
        self.put("facts/examples/note.md", "[a](missing.md)\n")
        self.assertEqual(self.triples(), [])
        self.put("spec/other.md", "[a](missing.md)\n")
        self.assertEqual(self.triples(), [("spec/other.md", 1)])

    def test_broken_link_gives_file_line_and_target(self):
        self.doc("# T\n\nText with [a broken one](nowhere.md) here.\n\nAnd [fine](../common/library-common.md).\n")
        self.assertEqual(self.triples(), [("docs/page.md", 3)])
        message = self.lint().findings[0].message
        self.assertIn("nowhere.md", message)

    def test_every_link_form_is_checked(self):
        self.doc("[a](one.md)\n![b](two.png)\n[c](<three four.md>)\n\n[ref]: five.md\n")
        self.assertEqual(self.triples(), [("docs/page.md", 1), ("docs/page.md", 2), ("docs/page.md", 3), ("docs/page.md", 5)])

    def test_a_fragment_does_not_hide_a_missing_file(self):
        self.doc("[a](missing.md#heading)\n")
        self.assertEqual(self.triples(), [("docs/page.md", 1)])

    def test_the_letter_case_must_match_the_real_path(self):
        self.put("docs/Guide.md", "# G\n")
        self.doc("[a](guide.md) [b](Guide.md) [c](../DOCS/Guide.md)\n")
        self.assertEqual(self.triples(), [("docs/page.md", 1), ("docs/page.md", 1)])

    def test_a_link_out_of_the_repository_is_an_error(self):
        self.doc("[a](../../outside.md)\n")
        self.assertEqual(self.triples(), [("docs/page.md", 1)])
        self.assertIn("outside", self.lint().findings[0].message)

    def test_a_very_long_target_is_shortened_in_the_message(self):
        self.doc("[a](" + "x" * 200 + ".md)\n")
        self.assertLess(len(self.lint().findings[0].message), 200)

    def test_hidden_folders_are_not_walked_outside_git(self):
        self.put(".hidden/note.md", "[a](missing.md)\n")
        self.assertEqual(self.triples(), [])


class ReferencePaths(L11Case):
    def body(self, text, rel=SKILL):
        self.put(rel, "---\nname: example-skill\ndescription: Use when you test.\n---\n" + text)

    def test_names_that_resolve_pass(self):
        self.put("skills/example-skill/references/table.md", "# Table\n")
        self.put("references/azure-services/service-bus.md", "# Card\n")
        self.put("references/example-skill/D-A3-01.md", "# D\n")
        self.body("Load `table.md` when asked, `azure-services/service-bus.md` for the card, `common/library-common.md` first,\n"
                  "`references/example-skill/D-A3-01.md`, `references/<slug>/<decision-id>.md` and `SKILL.md`.\n")
        self.assertEqual(self.triples(), [])

    def test_missing_names_are_reported_at_their_line(self):
        self.body("# T\n\nLoad `table.md` or `azure-services/missing.md`.\n\nAlso `references/example-skill/D-A3-09.md`.\n")
        self.assertEqual(self.triples(), [(SKILL, 7), (SKILL, 7), (SKILL, 9)])
        self.assertTrue(any("`table.md`" not in f.message and "table.md" in f.message for f in self.lint().findings))

    def test_a_card_resolves_a_sibling_by_its_own_folder(self):
        self.put("references/azure-services/a.md", "See `b.md`, not `c.md`.\n")
        self.put("references/azure-services/b.md", "# B\n")
        self.assertEqual(self.triples(), [("references/azure-services/a.md", 1)])

    def test_the_common_file_and_references_are_library_content_too(self):
        self.put("common/library-common.md", "# C\n\nSee `nothing.md`.\n")
        self.put("skills/example-skill/references/t.md", "See `nothing-either.md`.\n")
        self.assertEqual(self.triples(), [("common/library-common.md", 3), ("skills/example-skill/references/t.md", 1)])

    def test_code_fences_and_comments_do_not_name_files(self):
        self.body("```\n`ghost.md`\n```\n\n<!-- `ghost.md` -->\n")
        self.assertEqual(self.triples(), [])

    def test_prose_outside_the_library_may_mention_files_freely(self):
        self.doc("The file `ghost.md` and `spec/ghost.md` are examples.\n")
        self.assertEqual(self.triples(), [])

    def test_text_that_is_not_a_bare_path_is_not_a_reference(self):
        self.body("Run `load table.md` or `<name>.md` or `*.md` or `a b.md`.\n")
        self.assertEqual(self.triples(), [])

    def test_the_rendered_copy_is_checked_against_dist(self):
        self.put("dist/references/azure-services/x.md", "# X\n")
        self.put("dist/skills/example-skill/SKILL.md", "Load `azure-services/x.md` and `azure-services/y.md`.\n")
        self.assertEqual(self.triples(), [("dist/skills/example-skill/SKILL.md", 1)])


class TrackedFilesOnly(L11Case):
    def git(self, *args):
        cmd = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
               "-c", "core.autocrlf=false", "-C", str(self.src), *args]
        subprocess.run(cmd, check=True, capture_output=True, env=CLEAN_ENV)

    def test_inside_a_repository_only_tracked_and_staged_markdown_is_checked(self):
        self.put("docs/tracked.md", "[a](gone.md)\n")
        self.put("docs/untracked.md", "[a](gone.md)\n")
        self.put("docs/staged.md", "[a](gone.md)\n")
        self.git("init", "-q")
        self.git("add", "docs/tracked.md")
        self.git("commit", "-q", "-m", "one")
        self.git("add", "docs/staged.md")
        res = self.lint()
        self.assertEqual([(f.file, f.line) for f in res.findings], [("docs/staged.md", 1), ("docs/tracked.md", 1)])
        self.assertEqual(res.checked, 2)

    def test_a_tracked_file_deleted_from_the_working_tree_is_skipped(self):
        self.put("docs/tracked.md", "[a](gone.md)\n")
        self.git("init", "-q")
        self.git("add", "docs/tracked.md")
        (self.src / "docs/tracked.md").unlink()
        self.assertEqual(self.lint().findings, [])

    def test_a_link_to_an_untracked_file_still_resolves_on_disk(self):
        self.put("docs/untracked.md", "# U\n")
        self.put("docs/tracked.md", "[a](untracked.md)\n")
        self.git("init", "-q")
        self.git("add", "docs/tracked.md")
        self.assertEqual(self.lint().findings, [])


class ThroughTheFramework(L11Case):
    def test_run_in_both_modes(self):
        self.doc("[a](gone.md)\n")
        for release in (False, True):
            report = run(self.src, release=release, today=date(2026, 12, 9), only={"L11"})
            self.assertEqual([(f.rule, f.file, f.line, f.severity) for f in report.findings], [("L11", "docs/page.md", 1, "error")])
            self.assertGreater(report.checked["L11"], 0)
            self.assertNotIn("L11", report.skipped)


if __name__ == "__main__":
    unittest.main()
