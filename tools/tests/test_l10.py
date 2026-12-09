import os
import shutil
import subprocess
import unittest
from datetime import date

from tools.library.lint import Context, l10, run
from tools.library.render import render_tree
from tools.tests.helpers import TreeCase, SKILL_FM

NOW = "2026-12-09T10:00:00+04:00"
SKILL = "skills/example-skill/SKILL.md"
DIST_SKILL = "dist/" + SKILL
SIDECAR = "skills/example-skill/skill.meta.yml"
RENDERED_SIDECAR = "render-meta/" + SIDECAR
MANIFEST = "dist/MANIFEST.yml"
UNKNOWN_COMMIT = "1234567890abcdef1234567890abcdef12345678"
CLEAN_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


class L10Case(TreeCase):
    """A throw-away git repository (one empty commit, no files added) with the library rendered into it."""

    def setUp(self):
        super().setUp()
        self.git("init", "-q")
        self.git("commit", "-q", "--allow-empty", "-m", "base")
        self.commit = self.git("rev-parse", "HEAD").strip()
        self.render()

    def git(self, *args):
        cmd = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", "-c", "commit.gpgsign=false",
               "-c", "core.autocrlf=false", "-C", str(self.src), *args]
        return subprocess.run(cmd, check=True, capture_output=True, text=True, env=CLEAN_ENV).stdout

    def render(self, now=NOW, commit=None):
        findings = render_tree(self.src, self.src, commit=commit or self.commit, now=now)
        self.assertEqual(findings, [])

    def dangling_commit(self):
        """A commit that exists in the repository but is not reachable from HEAD."""
        return self.git("commit-tree", "HEAD^{tree}", "-m", "elsewhere").strip()

    def edit(self, rel, old, new):
        text = self.read(self.src, rel)
        self.assertIn(old, text)
        self.put(rel, text.replace(old, new, 1))

    def lint(self, release=False):
        return l10.check(Context(self.src, release=release, today=date(2026, 12, 9)))

    def triples(self, release=False):
        return [(f.file, f.line, f.severity) for f in self.lint(release).findings]

    def same_both(self):
        daily, release = self.triples(False), self.triples(True)
        self.assertEqual(daily, release, "L10 is an error in both modes")
        return daily

    def without_manifest(self):
        """Findings other than the manifest's. A stale dist file usually makes the manifest (which lists sizes) stale too."""
        return [t for t in self.same_both() if t[0] != MANIFEST]


class Clean(L10Case):
    def test_module_contract(self):
        self.assertEqual((l10.ID, l10.RELEASE_ONLY), ("L10", False))

    def test_a_fresh_render_is_clean_in_both_modes_and_counts_files(self):
        for release in (False, True):
            res = self.lint(release)
            self.assertEqual(res.findings, [])
            self.assertGreater(res.checked, 0)

    def test_from_commit_may_be_a_parent_of_head(self):
        self.git("commit", "-q", "--allow-empty", "-m", "dist committed")
        self.assertEqual(self.same_both(), [])

    def test_a_tree_with_nothing_rendered_yet_is_clean(self):
        shutil.rmtree(self.src / "dist")
        shutil.rmtree(self.src / "render-meta")
        res = self.lint()
        self.assertEqual(res.findings, [])
        self.assertGreater(res.checked, 0)

    def test_the_lint_does_not_write_into_the_tree(self):
        before = sorted(p.relative_to(self.src).as_posix() for p in self.src.rglob("*") if ".git" not in p.parts)
        self.lint()
        self.assertEqual(sorted(p.relative_to(self.src).as_posix() for p in self.src.rglob("*") if ".git" not in p.parts), before)


class RecordedClock(L10Case):
    def test_the_recheck_note_is_judged_with_the_recorded_clock_not_the_lint_date(self):
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace("recheck_by: 2027-06-06", "recheck_by: 2026-12-20"))
        self.render()
        self.assertNotIn("re-check due", self.read(self.src, DIST_SKILL))
        later = Context(self.src, today=date(2027, 3, 1))           # a fresh render at this date would say "re-check due"
        self.assertEqual(l10.check(later).findings, [])

    def test_a_dist_file_that_ignores_its_own_recorded_clock_is_stale(self):
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace("recheck_by: 2027-06-06", "recheck_by: 2026-12-20"))
        self.render()
        self.edit(MANIFEST, "2026-12-09T10:00:00", "2027-01-15T10:00:00")        # the recorded clock now says the fact is due
        self.edit(RENDERED_SIDECAR, "2026-12-09T10:00:00", "2027-01-15T10:00:00")
        self.assertEqual(self.without_manifest(), [(DIST_SKILL, 7, "error")])

    def test_rendered_at_itself_is_ignored_in_the_manifest_and_the_sidecar(self):
        self.edit(MANIFEST, "T10:00:00+04:00", "T11:30:00+04:00")
        self.edit(RENDERED_SIDECAR, "T10:00:00+04:00", "T11:30:00+04:00")
        self.assertEqual(self.same_both(), [])


class DistDiffersFromFreshRender(L10Case):
    def test_a_source_edit_after_the_render_makes_dist_stale_and_names_the_line(self):
        self.edit(SKILL, "Broker status", "Queue status")
        self.assertEqual(self.without_manifest(), [(DIST_SKILL, 7, "error")])
        self.assertNotIn("Queue", self.lint().findings[0].message)        # never quotes file content

    def test_a_hand_edit_of_a_dist_file(self):
        self.edit(DIST_SKILL, "Current and fully managed", "Gone")
        self.assertEqual(self.same_both(), [(DIST_SKILL, 7, "error")])

    def test_a_changed_fact_value_makes_every_citing_file_stale(self):
        self.edit("facts/az.yml", "value: Current and fully managed", "value: Retired")
        self.assertEqual(self.without_manifest(), [(DIST_SKILL, 7, "error")])

    def test_a_manifest_field_derived_from_the_source_is_compared(self):
        self.edit(MANIFEST, "hosts:\n- learn.microsoft.com", "hosts:\n- example.invalid")
        (file, line, severity), = self.same_both()
        self.assertEqual((file, severity), (MANIFEST, "error"))
        self.assertGreater(line, 1)

    def test_crlf_in_a_dist_file_is_a_difference(self):
        path = self.src / DIST_SKILL
        path.write_bytes(path.read_bytes().replace(b"\n", b"\r\n"))
        self.assertEqual(self.same_both(), [(DIST_SKILL, 1, "error")])

    def test_a_truncated_dist_file_reports_the_first_missing_line(self):
        path = self.src / "dist/common/library-common.md"
        path.write_bytes(path.read_bytes()[:-8])
        self.assertEqual([t[:2] for t in self.same_both()], [("dist/common/library-common.md", 3)])

    def test_a_file_in_dist_that_the_render_does_not_produce(self):
        self.put("dist/skills/example-skill/extra.md", "stray\n")
        self.assertEqual(self.same_both(), [("dist/skills/example-skill/extra.md", 0, "error")])

    def test_a_file_the_render_produces_but_dist_lacks(self):
        (self.src / "dist/common/library-common.md").unlink()
        self.assertEqual(self.same_both(), [("dist/common/library-common.md", 0, "error")])

    def test_a_removed_skill_leaves_stale_dist_and_render_meta(self):
        shutil.rmtree(self.src / "skills" / "example-skill")
        self.assertEqual(self.without_manifest(), [
            (DIST_SKILL, 0, "error"), (RENDERED_SIDECAR, 0, "error")])

    def test_source_that_does_not_render_gives_one_finding_not_a_difference_per_file(self):
        self.put(SKILL, SKILL_FM + "{{F:F-AZ-999}}\n")
        self.assertEqual(self.same_both(), [("dist", 0, "error")])

    def test_missing_manifest_and_unreadable_manifest(self):
        (self.src / MANIFEST).unlink()
        self.assertEqual(self.same_both(), [(MANIFEST, 0, "error")])
        self.put(MANIFEST, "rendered_at: [unclosed\n")
        self.assertEqual(self.same_both(), [(MANIFEST, 0, "error")])

    def test_manifest_rendered_at_must_be_a_date_time(self):
        self.edit(MANIFEST, "T10:00:00+04:00", "T10:00:00+04:00 and more")
        self.assertEqual(self.same_both(), [(MANIFEST, 0, "error")])

    def test_render_meta_without_dist(self):
        shutil.rmtree(self.src / "dist")
        self.assertEqual(self.same_both(), [("dist", 0, "error")])


class FromCommit(L10Case):
    def test_a_commit_that_is_not_an_ancestor_of_head_is_an_error(self):
        other = self.dangling_commit()
        self.edit(MANIFEST, self.commit, other)
        self.assertEqual(self.same_both(), [(MANIFEST, 0, "error")])
        self.assertIn("not an ancestor", self.lint().findings[0].message)

    def test_a_sidecar_commit_that_is_not_an_ancestor(self):
        other = self.dangling_commit()
        self.edit(RENDERED_SIDECAR, self.commit, other)
        self.assertEqual(self.same_both(), [(RENDERED_SIDECAR, 0, "error")])

    def test_a_commit_missing_from_the_repository_cannot_be_verified(self):
        self.edit(MANIFEST, self.commit, UNKNOWN_COMMIT)
        self.assertEqual(self.same_both(), [(MANIFEST, 0, "error")])
        self.assertIn("cannot be verified", self.lint().findings[0].message)

    def test_a_value_that_is_not_a_commit_hash(self):
        self.edit(RENDERED_SIDECAR, self.commit, "--all")
        self.assertEqual(self.same_both(), [(RENDERED_SIDECAR, 0, "error")])
        self.assertIn("not a commit hash", self.lint().findings[0].message)

    def test_no_git_repository_means_the_provenance_cannot_be_verified(self):
        shutil.rmtree(self.src / ".git", ignore_errors=True)
        self.assertEqual(sorted(t[0] for t in self.same_both()), [MANIFEST, RENDERED_SIDECAR])

    def test_the_manifest_must_record_a_commit(self):
        self.edit(MANIFEST, f"built_from_commit: {self.commit}\n", "")
        self.assertEqual(self.same_both(), [(MANIFEST, 0, "error")])


class RenderedSidecars(L10Case):
    def test_a_changed_field_in_the_rendered_sidecar(self):
        self.edit(RENDERED_SIDECAR, "title: Example", "title: Edited")
        self.assertEqual(self.same_both(), [(RENDERED_SIDECAR, 0, "error")])
        self.assertIn("title", self.lint().findings[0].message)

    def test_a_source_sidecar_edit_after_the_render(self):
        self.put(SIDECAR, "id: A3\ntitle: Example\nfact_ids:\n  - F-AZ-001\ninputs: []\n")
        self.assertEqual(self.same_both(), [(RENDERED_SIDECAR, 0, "error")])
        self.assertIn("inputs", self.lint().findings[0].message)

    def test_missing_rendered_block(self):
        self.put(RENDERED_SIDECAR, self.read(self.src, SIDECAR))
        self.assertEqual(self.same_both(), [(RENDERED_SIDECAR, 0, "error")])

    def test_rendered_block_with_an_extra_key(self):
        self.edit(RENDERED_SIDECAR, "rendered:\n", "rendered:\n  note: x\n")
        self.assertEqual(self.same_both(), [(RENDERED_SIDECAR, 0, "error")])

    def test_rendered_at_that_differs_from_the_manifest_is_an_error(self):
        self.edit(RENDERED_SIDECAR, "T10:00:00+04:00", "T09:15:00+04:00")
        self.assertEqual(self.same_both(), [(RENDERED_SIDECAR, 0, "error")])
        self.assertIn("rendered_at", self.lint().findings[0].message)

    def test_from_commit_that_differs_from_the_manifest_is_an_error_even_when_both_are_ancestors(self):
        self.git("commit", "-q", "--allow-empty", "-m", "second")
        second = self.git("rev-parse", "HEAD").strip()
        self.edit(MANIFEST, self.commit, second)       # a real commit, an ancestor of HEAD, but not the one the sidecar records
        self.assertEqual(self.same_both(), [(RENDERED_SIDECAR, 0, "error")])
        self.assertIn("from_commit", self.lint().findings[0].message)

    def test_rendered_at_without_an_offset(self):
        self.edit(RENDERED_SIDECAR, "+04:00", "")
        self.assertEqual(self.same_both(), [(RENDERED_SIDECAR, 0, "error")])

    def test_missing_rendered_sidecar_and_orphan_rendered_sidecar(self):
        (self.src / RENDERED_SIDECAR).unlink()
        self.assertEqual(self.same_both(), [(RENDERED_SIDECAR, 0, "error")])
        self.put("render-meta/skills/ghost/skill.meta.yml", "id: A3\n")
        self.assertEqual(self.same_both(), [(RENDERED_SIDECAR, 0, "error"), ("render-meta/skills/ghost/skill.meta.yml", 0, "error")])

    def test_unreadable_rendered_sidecar(self):
        self.put(RENDERED_SIDECAR, "id: [unclosed\n")
        self.assertEqual(self.same_both(), [(RENDERED_SIDECAR, 0, "error")])


class SourceSidecarCarriesRendered(L10Case):
    def test_source_sidecar_with_a_rendered_key_fails_with_the_line(self):
        self.put(SIDECAR, "id: A3\ntitle: Example\nrendered:\n  from_commit: x\n  rendered_at: y\n")
        found = [t for t in self.same_both() if t[0] == SIDECAR]
        self.assertEqual(found, [(SIDECAR, 3, "error")])

    def test_it_fails_even_when_nothing_is_rendered_yet(self):
        shutil.rmtree(self.src / "dist")
        shutil.rmtree(self.src / "render-meta")
        self.put(SIDECAR, "id: A3\nrendered: {from_commit: x, rendered_at: y}\n")
        self.assertEqual(self.same_both(), [(SIDECAR, 2, "error")])


class ThroughTheFramework(L10Case):
    def test_run_in_both_modes(self):
        self.edit(DIST_SKILL, "Current and fully managed", "Gone")
        for release in (False, True):
            report = run(self.src, release=release, today=date(2026, 12, 9), only={"L10"})
            self.assertEqual([(f.rule, f.file, f.severity) for f in report.findings], [("L10", DIST_SKILL, "error")])
            self.assertGreater(report.checked["L10"], 0)
            self.assertNotIn("L10", report.skipped)


if __name__ == "__main__":
    unittest.main()
