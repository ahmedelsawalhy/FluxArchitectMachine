import json
import os
import unittest
from pathlib import Path
from unittest import mock

import yaml

from tools.library import render
from tools.library.loaders import LoadError, load_register
from tools.library.render import render_tree, trusted_hosts
from tools.tests.helpers import SIDECAR as SIDECAR_OK, TreeCase

NOW = "2026-12-09T10:00:00+04:00"
COMMIT = "0123456789abcdef0123456789abcdef01234567"
FM = "---\nname: example-skill\ndescription: Use when testing.\n---\n"


class Render(TreeCase):
    def render(self, now=NOW, ref="untagged", release=False):
        self.out = self.tmp / "out"
        return render_tree(self.src, self.out, commit=COMMIT, now=now, ref=ref, release=release)

    def test_marker_becomes_value_id_and_checked_date(self):
        self.assertEqual(self.render(), [])
        body = self.read(self.out, "dist/skills/example-skill/SKILL.md")
        self.assertIn("Broker status: Current and fully managed [F-AZ-001, checked 2026-12-08].", body)
        self.assertNotIn("{{F:", body)

    def test_frontmatter_is_copied_unchanged(self):
        self.render()
        self.assertTrue(self.read(self.out, "dist/skills/example-skill/SKILL.md").startswith(
            "---\nname: example-skill\ndescription: Use when you must choose an example thing for a test.\n---\n"))

    def test_unverified_and_expired_facts_are_annotated(self):
        self.put("skills/example-skill/SKILL.md", FM + "Limit {{F:F-AZ-004}}.\n")
        self.render()
        self.assertIn("100 per second [F-AZ-004, checked 2026-01-01, unverified, re-check due]",
                      self.read(self.out, "dist/skills/example-skill/SKILL.md"))

    def test_a_rejected_fact_carries_its_label_in_every_build(self):
        # Fix round M2: a rejected fact never renders like a verified one.
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace("  status: unverified\n", "  status: rejected\n"))
        self.put("skills/example-skill/SKILL.md", FM + "Limit {{F:F-AZ-004}}.\n")
        self.render()
        self.assertIn("100 per second [F-AZ-004, checked 2026-01-01, rejected, re-check due]",
                      self.read(self.out, "dist/skills/example-skill/SKILL.md"))
        self.assertEqual(render.marker_text({"id": "F-AZ-9", "value": "v", "accessed": "2026-12-01", "status": "rejected"},
                                            __import__("datetime").date(2026, 12, 9)), "v [F-AZ-9, checked 2026-12-01, rejected]")

    def test_unresolved_marker_is_a_render_error_with_file_and_line(self):
        self.put("skills/example-skill/SKILL.md", FM + "A\n\n{{F:F-AZ-999}}\n")
        findings = self.render()
        self.assertEqual([(f.rule, f.file, f.severity) for f in findings], [("RENDER", "skills/example-skill/SKILL.md", "error")])
        self.assertEqual(findings[0].line, 7)

    def test_malformed_marker_is_a_render_error(self):
        self.put("common/library-common.md", "Text {{F: F-AZ-001}} and {{F:F-AZ-001\n")
        self.assertEqual(len(self.render()), 2)

    def test_marker_in_frontmatter_is_refused(self):
        self.put("skills/example-skill/SKILL.md", "---\nname: example-skill\ndescription: Use when {{F:F-AZ-001}}.\n---\nBody\n")
        self.assertTrue(any("frontmatter" in f.message for f in self.render()))

    def test_sidecar_gets_rendered_block_and_source_with_rendered_is_an_error(self):
        self.render()
        meta = yaml.safe_load(self.read(self.out, "render-meta/skills/example-skill/skill.meta.yml"))
        self.assertEqual(meta["rendered"], {"from_commit": COMMIT, "rendered_at": NOW})
        self.assertEqual(meta["id"], "A3")
        self.put("skills/example-skill/skill.meta.yml", "id: A3\nrendered: {from_commit: x, rendered_at: y}\n")
        self.assertTrue(any("rendered key" in f.message for f in self.render()))

    def test_render_is_deterministic_and_lf_only(self):
        self.render()
        first = {p.relative_to(self.out).as_posix(): p.read_bytes() for p in self.out.rglob("*") if p.is_file()}
        self.render()
        second = {p.relative_to(self.out).as_posix(): p.read_bytes() for p in self.out.rglob("*") if p.is_file()}
        self.assertEqual(first, second)
        self.assertTrue(all(b"\r" not in v for v in first.values()))

    def test_stale_output_files_are_removed(self):
        self.render()
        (self.out / "dist" / "stale.md").write_text("old", encoding="utf-8")
        self.render()
        self.assertFalse((self.out / "dist" / "stale.md").exists())

    def test_manifest_lists_skills_files_sizes_hosts_and_earliest_recheck(self):
        self.render(ref="v0.1.0")
        m = yaml.safe_load(self.read(self.out, "dist/MANIFEST.yml"))
        self.assertEqual(m["release_tag"], "v0.1.0")
        self.assertEqual(m["built_from_commit"], COMMIT)
        self.assertEqual(m["skills"][0]["id"], "A3")
        self.assertEqual(m["skills"][0]["path"], "skills/example-skill/SKILL.md")
        self.assertTrue(m["skills"][0]["description"].startswith("Use when"))
        sizes = {f["path"]: f["size"] for f in m["files"]}
        self.assertEqual(sizes["common/library-common.md"], (self.out / "dist/common/library-common.md").stat().st_size)
        self.assertEqual(m["hosts"], ["learn.microsoft.com"])  # F-AZ-004 is unverified, so its host is not exported
        self.assertEqual(m["earliest_recheck_by"], "2027-06-06")  # only cited facts count

    def test_hosts_exclude_illustrative_records(self):
        reg = load_register(self.src)
        for fact in reg.facts.values():
            fact.illustrative = True
        self.assertEqual(trusted_hosts(reg), [])

    def test_empty_register_gives_an_empty_host_list(self):
        self.put("facts/az.yml", "[]\n")
        self.put("skills/example-skill/SKILL.md", FM + "No markers.\n")
        self.render()
        m = yaml.safe_load(self.read(self.out, "dist/MANIFEST.yml"))
        self.assertEqual((m["hosts"], m["earliest_recheck_by"]), ([], None))

    def test_manifest_paths_are_relative_to_the_snapshot_root_and_exclude_the_manifest(self):
        self.render()
        m = yaml.safe_load(self.read(self.out, "dist/MANIFEST.yml"))
        paths = [f["path"] for f in m["files"]]
        self.assertEqual(paths, ["common/library-common.md", "skills/example-skill/SKILL.md"])

    def test_release_with_no_trusted_hosts_is_an_error_but_a_daily_build_is_not(self):
        self.put("facts/az.yml", "[]\n")
        self.put("skills/example-skill/SKILL.md", FM + "No markers.\n")
        self.assertEqual(self.render(), [])
        findings = self.render(release=True)
        self.assertTrue(any("host list" in f.message for f in findings))

    def test_a_failed_build_leaves_the_previous_dist_untouched(self):
        self.render()
        before = self.read(self.out, "dist/skills/example-skill/SKILL.md")
        self.put("skills/example-skill/SKILL.md", FM + "{{F:F-AZ-999}}\n")
        self.assertTrue(self.render())
        self.assertEqual(self.read(self.out, "dist/skills/example-skill/SKILL.md"), before)
        self.assertFalse((self.out / ".staging").exists())

    def test_crlf_source_renders_to_lf(self):
        crlf = FM + "Status {{F:F-AZ-001}}.\n"
        (self.src / "skills/example-skill/SKILL.md").write_bytes(crlf.replace("\n", "\r\n").encode("utf-8"))
        self.assertEqual(self.render(), [])
        data = (self.out / "dist/skills/example-skill/SKILL.md").read_bytes()
        self.assertNotIn(b"\r", data)
        self.assertIn(b"[F-AZ-001, checked 2026-12-08]", data)

    def test_plugin_manifest_template_is_copied_into_dist_with_the_tag_version(self):
        self.put("plugin/plugin.json", '{"name": "example-plugin", "description": "d", "version": "0.0.0"}\n')
        self.render(ref="v1.2.3")
        data = json.loads(self.read(self.out, "dist/.claude-plugin/plugin.json"))
        self.assertEqual((data["name"], data["version"]), ("example-plugin", "1.2.3"))
        m = yaml.safe_load(self.read(self.out, "dist/MANIFEST.yml"))
        self.assertIn(".claude-plugin/plugin.json", [f["path"] for f in m["files"]])

    def test_untagged_build_keeps_the_template_version_and_no_template_means_no_manifest(self):
        self.put("plugin/plugin.json", '{"name": "example-plugin", "version": "0.0.0"}\n')
        self.render()
        self.assertEqual(json.loads(self.read(self.out, "dist/.claude-plugin/plugin.json"))["version"], "0.0.0")
        (self.src / "plugin" / "plugin.json").unlink()
        self.render()
        self.assertFalse((self.out / "dist" / ".claude-plugin").exists())


class RenderBadSources(TreeCase):
    """Malformed sources are findings (or a LoadError naming the file), never an AttributeError or a copy from outside the tree."""

    def render(self):
        self.out = self.tmp / "out"
        return render_tree(self.src, self.out, commit=COMMIT, now=NOW)

    def test_a_sidecar_that_is_a_list_is_a_finding(self):
        self.put("skills/example-skill/skill.meta.yml", "- id\n- title\n")
        findings = self.render()
        self.assertEqual([(f.file, f.severity) for f in findings], [("skills/example-skill/skill.meta.yml", "error")])
        self.assertIn("not a mapping", findings[0].message)
        self.assertFalse((self.out / "dist").exists())

    def test_invalid_yaml_in_a_sidecar_or_in_frontmatter_is_a_finding(self):
        self.put("skills/example-skill/skill.meta.yml", "id: [unclosed\n")
        self.assertIn("not valid YAML", self.render()[0].message)
        self.put("skills/example-skill/skill.meta.yml", SIDECAR_OK)
        self.put("skills/example-skill/SKILL.md", "---\nname: [unclosed\n---\nBody\n")
        self.assertIn("frontmatter is not valid YAML", self.render()[0].message)

    def test_an_unreadable_file_raises_a_load_error_that_names_it(self):
        (self.src / "common" / "library-common.md").write_bytes(b"\xff\xfe not utf-8\n")
        with self.assertRaises(LoadError) as caught:
            self.render()
        self.assertIn("common/library-common.md", str(caught.exception))

    def test_malformed_facts_yaml_raises_a_load_error_that_names_the_file(self):
        self.put("facts/az.yml", "- id: [unclosed\n")
        with self.assertRaises(LoadError) as caught:
            self.render()
        self.assertIn("facts/az.yml", str(caught.exception))

    def test_a_symlinked_markdown_file_is_refused_not_copied_into_dist(self):
        outside = self.tmp / "outside.md"
        outside.write_text("Outside content.\n", encoding="utf-8")
        link = self.src / "skills" / "example-skill" / "linked.md"
        try:
            os.symlink(outside, link)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"cannot create a symbolic link here: {exc}")
        findings = self.render()
        self.assertEqual([(f.file, f.severity) for f in findings], [("skills/example-skill/linked.md", "error")])
        self.assertFalse((self.out / "dist" / "skills" / "example-skill" / "linked.md").exists())

    def test_a_symlinked_folder_is_refused_too(self):
        outside = self.tmp / "outside"
        outside.mkdir()
        (outside / "card.md").write_text("Outside content.\n", encoding="utf-8")
        link = self.src / "references"
        try:
            os.symlink(outside, link, target_is_directory=True)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"cannot create a symbolic link here: {exc}")
        findings = self.render()
        self.assertTrue(findings and all(f.severity == "error" for f in findings), findings)


class RenderSwap(TreeCase):
    """The staged folders replace dist/ and render-meta/ as a pair: a failure at any step leaves the previous render as it was."""

    def setUp(self):
        super().setUp()
        self.out = self.tmp / "out"
        self.assertEqual(render_tree(self.src, self.out, commit=COMMIT, now=NOW), [])
        self.before = self.snapshot()
        self.put("skills/example-skill/SKILL.md", FM + "Changed {{F:F-AZ-001}}.\n")
        patcher = mock.patch.multiple(render, RETRY_ATTEMPTS=1, RETRY_WAIT=0)
        patcher.start()
        self.addCleanup(patcher.stop)

    def snapshot(self):
        return {p.relative_to(self.out).as_posix(): p.read_bytes()
                for name in ("dist", "render-meta") for p in (self.out / name).rglob("*") if p.is_file()}

    def render_again(self):
        return render_tree(self.src, self.out, commit=COMMIT, now=NOW)

    def fail_rename_when(self, predicate):
        real = render._rename

        def fake(src, dst):
            if predicate(Path(src), Path(dst)):
                raise PermissionError(13, "The process cannot access the file because it is being used by another process", str(src))
            real(src, dst)
        return mock.patch.object(render, "_rename", fake)

    def assert_recovers(self):
        """After the failure, an ordinary render works and replaces everything."""
        self.assertEqual(self.render_again(), [])
        self.assertIn(b"Changed", self.snapshot()["dist/skills/example-skill/SKILL.md"])
        self.assertFalse((self.out / ".staging").exists())

    def test_a_failure_putting_the_new_dist_in_place_restores_the_previous_render(self):
        with self.fail_rename_when(lambda src, dst: src.parent.name == ".staging" and dst.name == "dist"):
            with self.assertRaises(OSError):
                self.render_again()
        self.assertEqual(self.snapshot(), self.before)
        self.assertFalse((self.out / ".staging").exists())
        self.assert_recovers()

    def test_a_failure_after_dist_was_replaced_rolls_dist_back_too(self):
        with self.fail_rename_when(lambda src, dst: src.parent.name == ".staging" and dst.name == "render-meta"):
            with self.assertRaises(OSError):
                self.render_again()
        self.assertEqual(self.snapshot(), self.before)
        self.assertFalse((self.out / ".staging").exists())
        self.assert_recovers()

    def test_a_failure_setting_the_old_folder_aside_changes_nothing(self):
        with self.fail_rename_when(lambda src, dst: src == self.out / "render-meta"):
            with self.assertRaises(OSError):
                self.render_again()
        self.assertEqual(self.snapshot(), self.before)
        self.assert_recovers()

    def test_a_failure_deleting_the_old_copy_keeps_the_new_render(self):
        real = render._rmtree

        def fake(path):
            if ".staging" in Path(path).parts:
                raise PermissionError(13, "locked", str(path))
            real(path)
        with mock.patch.object(render, "_rmtree", fake):
            self.assertEqual(self.render_again(), [])
        self.assertIn(b"Changed", self.snapshot()["dist/skills/example-skill/SKILL.md"])
        self.assertEqual(sorted(p.name for p in (self.out / ".staging" / "old").iterdir()), ["dist", "render-meta"])
        self.assert_recovers()      # the next run clears the leftover

    def test_an_interrupted_swap_is_recovered_by_the_next_run_even_if_that_build_fails(self):
        old = self.out / ".staging" / "old"
        old.mkdir(parents=True)
        for name in ("dist", "render-meta"):
            os.replace(self.out / name, old / name)         # what a crash between the two renames leaves behind
        self.put("skills/example-skill/SKILL.md", FM + "{{F:F-AZ-999}}\n")
        self.assertTrue(self.render_again())                 # the unresolved marker fails the build
        self.assertEqual(self.snapshot(), self.before)
        self.assertFalse((self.out / ".staging").exists())

    def test_a_stale_old_copy_is_dropped_when_the_live_folder_exists(self):
        stale = self.out / ".staging" / "old" / "dist"
        stale.mkdir(parents=True)
        (stale / "x.md").write_text("old", encoding="utf-8")
        self.assert_recovers()
        self.assertFalse((self.out / "dist" / "x.md").exists())


if __name__ == "__main__":
    unittest.main()
