"""L16 Dependencies run forward. `depends_on` is read from the sidecar; fixtures are built at run time."""
import unittest
from datetime import date

from tools.library.lint import run
from tools.tests.helpers import REPO, TreeCase
from tools.tests.test_l09 import DEFAULT_ROWS, flow_text


def sidecar(skill_id, owned, depends=None, raw_depends=None):
    text = f"id: {skill_id}\ntitle: Example\ndecisions_owned:\n" + "".join(f"  - {d}\n" for d in owned)
    if raw_depends is not None:
        text += raw_depends
    elif depends is not None:
        text += "depends_on:\n" + "".join(f"  - {d}\n" for d in depends)
    return text


class L16(TreeCase):
    def setUp(self):
        super().setUp()
        self.put("spec/s3-flow.md", flow_text())
        self.put("skills/example-skill/skill.meta.yml", sidecar("F1", ["D-F1-01", "D-F1-02"]))

    def lint(self, release=False):
        return run(self.src, release=release, today=date(2026, 12, 9), only={"L16"})

    def both(self):
        daily, release = self.lint(False), self.lint(True)
        self.assertEqual(daily.findings, release.findings)
        self.assertEqual(daily.checked, release.checked)
        return daily

    def skill(self, name, skill_id, owned, depends=None, raw_depends=None):
        self.put(f"skills/{name}/skill.meta.yml", sidecar(skill_id, owned, depends, raw_depends))

    def errors(self):
        rep = self.both()
        for f in rep.findings:
            self.assertEqual((f.rule, f.severity), ("L16", "error"))
        return rep.findings

    def test_no_depends_on_is_clean_and_the_sidecar_is_counted(self):
        rep = self.both()
        self.assertEqual((rep.findings, rep.checked["L16"]), ([], 1))

    def test_dependency_in_an_earlier_row_passes(self):
        self.skill("p1", "P1", ["D-P1-01", "D-P1-02"], ["D-F1-02"])
        self.assertEqual(self.errors(), [])

    def test_entry_record_passes(self):
        self.skill("p1", "P1", ["D-P1-01"], ["D-S2-01"])
        self.assertEqual(self.errors(), [])

    def test_dependency_earlier_in_the_same_row_passes(self):
        self.skill("f1", "F1", ["D-F1-02"], ["D-F1-01"])
        self.assertEqual(self.errors(), [])

    def test_dependency_later_in_the_same_row_fails(self):
        self.skill("f1", "F1", ["D-F1-01"], ["D-F1-02"])
        f = self.errors()
        self.assertEqual(len(f), 1)
        self.assertIn("D-F1-02 (step 1) does not come before D-F1-01", f[0].message)

    def test_dependency_in_a_later_row_fails(self):
        self.skill("f1", "F1", ["D-F1-01", "D-F1-02"], ["D-A1-01"])
        f = self.errors()
        self.assertEqual(len(f), 1)
        self.assertIn("D-A1-01 (step 3)", f[0].message)

    def test_a_skill_cannot_depend_on_its_own_first_decision(self):
        self.skill("p1", "P1", ["D-P1-01", "D-P1-02"], ["D-P1-01"])
        self.assertEqual(len(self.errors()), 1)

    def test_the_first_owned_decision_in_the_order_is_the_reference_not_the_first_listed(self):
        self.skill("p1", "P1", ["D-P1-02", "D-P1-01"], ["D-P1-01"])  # D-P1-01 runs first, so D-P1-01 is not earlier than itself
        self.assertEqual(len(self.errors()), 1)

    def test_decision_in_no_row_and_not_an_entry_record_fails(self):
        self.skill("p1", "P1", ["D-P1-01"], ["D-S2-02"])
        f = self.errors()
        self.assertEqual(len(f), 1)
        self.assertIn("D-S2-02 is not an entry record and is in no S3 row", f[0].message)

    def test_a_value_that_is_not_a_decision_id_fails(self):
        self.skill("p1", "P1", ["D-P1-01"], ["F1", "D-F1-1"])
        self.assertEqual(len(self.errors()), 2)

    def test_depends_on_that_is_not_a_list_fails(self):
        self.skill("p1", "P1", ["D-P1-01"], raw_depends="depends_on: D-F1-01\n")
        f = self.errors()
        self.assertEqual(len(f), 1)
        self.assertIn("must be a list", f[0].message)

    def test_skill_with_no_decision_in_a_row_only_has_its_ids_checked(self):
        self.skill("s2", "S2", ["D-S2-02"], ["D-A1-01"])
        self.assertEqual(self.errors(), [])
        self.skill("s2", "S2", ["D-S2-02"], ["D-A1-01", "D-S2-02", "nonsense"])
        self.assertEqual(len(self.errors()), 2)

    def test_the_finding_names_the_sidecar_and_the_line_of_the_id(self):
        self.skill("f1", "F1", ["D-F1-01"], ["D-S2-01", "D-F1-02"])
        f = self.errors()[0]
        self.assertEqual(f.file, "skills/f1/skill.meta.yml")
        self.assertEqual((self.src / f.file).read_text(encoding="utf-8").split("\n")[f.line - 1].strip(), "- D-F1-02")

    def test_one_bad_skill_among_good_ones(self):
        self.skill("p1", "P1", ["D-P1-01"], ["D-F1-01"])
        self.skill("a1", "A1", ["D-A1-01"], ["D-P1-02"])
        self.skill("bad", "F1", ["D-F1-01"], ["D-P1-01"])
        f = self.errors()
        self.assertEqual([x.file for x in f], ["skills/bad/skill.meta.yml"])
        self.assertEqual(self.both().checked["L16"], 4)

    def test_skill_without_a_readable_sidecar_is_skipped_not_counted(self):
        self.put("skills/broken/skill.meta.yml", "id: [unclosed\n")
        self.put("skills/nometa/SKILL.md", "---\nname: nometa\ndescription: Use when x.\n---\nbody\n")
        self.assertEqual(self.both().checked["L16"], 1)

    def test_missing_or_unreadable_flow_is_an_error_finding(self):
        (self.src / "spec" / "s3-flow.md").unlink()
        rep = self.both()
        self.assertEqual([f.severity for f in rep.findings], ["error"])
        self.assertEqual(rep.checked["L16"], 0)

    def test_against_the_real_flow(self):
        self.put("spec/s3-flow.md", (REPO / "spec" / "s3-flow.md").read_text(encoding="utf-8"))
        self.skill("a3", "A3", ["D-A3-02", "D-A3-03"], ["D-A1-03", "D-F7-02", "D-S2-03"])   # steps 5, 1b, entry
        self.assertEqual(self.errors(), [])
        self.skill("a3", "A3", ["D-A3-02", "D-A3-03"], ["D-A1-03", "D-A5-01"])                # D-A5-01 is step 7, after step 6
        f = self.errors()
        self.assertEqual(len(f), 1)
        self.assertIn("D-A5-01 (step 7)", f[0].message)
        self.assertIn("D-A3-02", f[0].message)


if __name__ == "__main__":
    unittest.main()
