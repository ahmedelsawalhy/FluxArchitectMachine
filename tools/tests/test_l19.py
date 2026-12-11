"""L19 Path length (KB bridge K9; OD16, OD22 item 8; docs/m2/entry-decisions.md section 2). Every path the render build writes
(dist/, the plugin root, and render-meta/) is at most 120 characters from the repository root, and every skill slug at most 42
characters; both limits are the proposals the owner agreed in principle. Warns daily, fails at release."""
import unittest
from datetime import date

from tools.library.lint import run
from tools.library.lint import l19
from tools.tests.helpers import REPO, SkeletonCase, SKELETON_SLUG

TODAY = date(2026, 12, 9)
REF_DIR = f"skills/{SKELETON_SLUG}/references/"


def l19_findings(report):
    return [f for f in report.findings if f.rule == "L19"]


class L19(SkeletonCase):
    def lint(self, release=False):
        return run(self.src, release=release, today=TODAY, only={"L19"})

    def reference_with_rendered_length(self, length):
        """A skill reference whose rendered path (dist/<source path>) is exactly `length` characters."""
        stem = "x" * (length - len("dist/" + REF_DIR) - len(".md"))
        rel = REF_DIR + stem + ".md"
        self.put(rel, "A reference.\n")
        self.assertEqual(len("dist/" + rel), length)
        return rel

    def test_the_limits_are_the_k9_proposals(self):
        self.assertEqual((l19.PATH_LIMIT, l19.SLUG_LIMIT), (120, 42))

    def test_the_skeleton_is_clean_and_every_rendered_path_is_counted(self):
        for release in (False, True):
            rep = self.lint(release)
            self.assertEqual((rep.findings, rep.errors), ([], []), release)
            # common file, SKILL.md, the rendered sidecar under render-meta/
            self.assertEqual(rep.checked["L19"], 3, release)

    def test_a_path_at_the_limit_is_clean_and_one_character_over_warns_daily_and_fails_at_release(self):
        self.reference_with_rendered_length(120)
        self.assertEqual(l19_findings(self.lint()), [])
        self.setUp()
        rel = self.reference_with_rendered_length(121)
        for release, severity in ((False, "warn"), (True, "error")):
            found = l19_findings(self.lint(release))
            self.assertEqual([(f.file, f.severity) for f in found], [(rel, severity)], release)
            self.assertIn("rendered path dist/", found[0].message)
            self.assertIn("121 characters, over the 120-character limit", found[0].message)

    def test_shared_references_and_cards_are_checked_at_their_rendered_place(self):
        rel = "references/azure-services/" + "c" * (121 - len("dist/references/azure-services/.md")) + ".md"
        self.put(rel, " ".join(["w"] * 160) + "\n")
        self.assertEqual([f.file for f in l19_findings(self.lint())], [rel])

    def test_the_rendered_sidecar_under_render_meta_is_checked(self):
        # render-meta/skills/<slug>/skill.meta.yml is 34 characters plus the slug: an 87-character slug puts it at 121.
        slug = "s" * 87
        self.put(f"skills/{slug}/skill.meta.yml", "id: A3\n")
        found = l19_findings(self.lint())
        self.assertTrue(any(f.file == f"skills/{slug}/skill.meta.yml" and f"rendered path render-meta/skills/{slug}/skill.meta.yml is 121"
                            in f.message for f in found), found)

    def test_a_slug_at_42_characters_is_clean_and_43_warns(self):
        for length, found in ((42, 0), (43, 1)):
            with self.subTest(length=length):
                self.setUp()
                slug = "a" * length
                self.put(f"skills/{slug}/skill.meta.yml", "id: A3\n")
                hits = [f for f in l19_findings(self.lint()) if "slug" in f.message]
                self.assertEqual(len(hits), found)
                if found:
                    self.assertEqual(hits[0].file, f"skills/{slug}")
                    self.assertIn("43 characters, over the 42-character limit", hits[0].message)
                    self.assertEqual(l19_findings(self.lint(release=True))[0].severity, "error")

    def test_the_paths_checked_are_the_paths_the_render_build_writes(self):
        from tools.library.render import render_tree
        self.put(REF_DIR + "messaging-comparison.md", "A reference.\n")
        self.put("references/azure-services/service-bus.md", " ".join(["w"] * 160) + "\n")
        self.put("plugin/plugin.json", '{"name": "example"}\n')
        out = self.tmp / "out"
        findings = render_tree(self.src, out, commit="0" * 40, now="2026-12-09T00:00:00+00:00")
        self.assertEqual([f for f in findings if f.severity == "error"], [])
        written = sorted(p.relative_to(out).as_posix() for p in out.rglob("*") if p.is_file())
        written.remove("dist/MANIFEST.yml")        # a fixed name, not derived from any source path
        self.assertEqual(sorted(r for _, r in l19.rendered_paths(self.src)), written)


class L19RealRepository(unittest.TestCase):
    def test_the_repository_has_no_path_over_the_limits(self):
        rep = run(REPO, release=True, today=TODAY, only={"L19"})
        self.assertEqual((l19_findings(rep), rep.errors), ([], []))
        self.assertGreater(rep.checked["L19"], 0)


if __name__ == "__main__":
    unittest.main()
