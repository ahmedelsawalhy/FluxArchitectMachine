"""L09 Inputs come from earlier steps. Fixtures are small catalogues and flows built at run time; one test runs the rule
on the repository's real spec files."""
import unittest
from datetime import date

import yaml

from tools.library.lint import run
from tools.tests.helpers import REPO, TreeCase

DEFAULT_INPUTS = {
    "D-F1-01": "Sponsor brief, D-S2-01",
    "D-F1-02": "D-F1-01",
    "D-P1-01": "D-F1-02",
    "D-P1-02": "D-P1-01, D-F1-01",
    "D-A1-01": "D-P1-02",
    "D-S2-01": "Notes",
    "D-S2-02": "D-F1-01",
    "D-S1-01": "D-A1-01",
}
DEFAULT_ROWS = [("1", "F1: D-F1-01, D-F1-02"), ("2", "P1: D-P1-01 to D-P1-02"), ("3", "A1: D-A1-01")]


def catalogue_text(inputs=None, extra=()):
    rows = dict(DEFAULT_INPUTS if inputs is None else inputs)
    lines = [f"| {d} | Choose {d} | {keys} | S3 | - |" for d, keys in rows.items()] + list(extra)
    return ("# Decision catalogue\n\n## Foundations\n\n| ID | Decision | Key inputs | Feeds | Residency depends on |\n"
            "|---|---|---|---|---|\n" + "\n".join(lines) + "\n")


def flow_text(rows=None, entry="D-S2-01", outside="D-S2-02 and the S1 decisions belong to other phases"):
    rows = DEFAULT_ROWS if rows is None else rows
    table = "\n".join(f"| {label} | Step {label} | {cell} | - |" for label, cell in rows)
    return ("# S3 flow\n\nEntry to S3: a record (" + entry + "). These are the only entry records.\n\n"
            "| # | Step | Owning skill: decisions | Entry condition |\n|---|---|---|---|\n" + table + "\n\n"
            "A row is one sub-agent. Outside the table: " + outside + ". Other text.\n")


class Case(TreeCase):
    RULE = "L09"

    def build(self, inputs=None, rows=None, entry="D-S2-01", outside="D-S2-02 and the S1 decisions belong to other phases", extra=()):
        self.put("spec/decision-catalogue.md", catalogue_text(inputs, extra))
        self.put("spec/s3-flow.md", flow_text(rows, entry, outside))

    def lint(self, release=False):
        return run(self.src, release=release, today=date(2026, 12, 9), only={self.RULE})

    def messages(self, release=False):
        return [f for f in self.lint(release).findings]

    def both(self):
        """The same findings daily and at release: the rule does not depend on the mode."""
        daily, release = self.lint(False), self.lint(True)
        self.assertEqual(daily.findings, release.findings)
        self.assertEqual(daily.checked, release.checked)
        return daily


class L09Order(Case):
    def test_clean_flow_passes_daily_and_at_release(self):
        self.build()
        rep = self.both()
        self.assertEqual(rep.findings, [])
        self.assertEqual(rep.checked["L09"], len(DEFAULT_INPUTS))

    def test_an_entry_record_is_an_allowed_input(self):
        self.build()  # D-F1-01 reads D-S2-01, which is not in any row
        self.assertEqual(self.both().findings, [])

    def test_input_earlier_in_the_same_row_is_allowed(self):
        self.build(rows=[("1", "F1: D-F1-01, D-F1-02"), ("2", "P1: D-P1-01, D-P1-02"), ("3", "A1: D-A1-01")])
        self.assertEqual(self.both().findings, [])

    def test_input_later_in_the_same_row_is_an_error(self):
        self.build(rows=[("1", "F1: D-F1-02, D-F1-01"), ("2", "P1: D-P1-01 to D-P1-02"), ("3", "A1: D-A1-01")])
        f = self.both().findings
        self.assertEqual(len(f), 1)
        self.assertEqual((f[0].rule, f[0].severity, f[0].file), ("L09", "error", "spec/decision-catalogue.md"))
        self.assertIn("D-F1-02 reads D-F1-01, which comes later, in the same step", f[0].message)

    def test_input_in_a_later_row_is_an_error_and_names_the_step(self):
        self.build(inputs={**DEFAULT_INPUTS, "D-F1-02": "D-A1-01"})
        f = self.both().findings
        self.assertEqual(len(f), 1)
        self.assertIn("D-F1-02 reads D-A1-01, which comes later, in step 3", f[0].message)

    def test_finding_points_at_the_catalogue_row(self):
        self.build(inputs={**DEFAULT_INPUTS, "D-F1-02": "D-A1-01"})
        f = self.both().findings[0]
        line = (self.src / "spec/decision-catalogue.md").read_text(encoding="utf-8").split("\n")[f.line - 1]
        self.assertTrue(line.startswith("| D-F1-02 |"))

    def test_a_decision_that_reads_itself_is_an_error(self):
        self.build(inputs={**DEFAULT_INPUTS, "D-P1-01": "D-P1-01"})
        self.assertEqual([f.message for f in self.both().findings], ["D-P1-01 reads itself"])

    def test_input_that_is_an_outside_decision_is_an_error(self):
        self.build(inputs={**DEFAULT_INPUTS, "D-A1-01": "D-S2-02"})
        f = self.both().findings
        self.assertEqual(len(f), 1)
        self.assertIn("D-S2-02, which is in no S3 step", f[0].message)

    def test_input_that_is_not_in_the_catalogue_is_an_error(self):
        self.build(inputs={**DEFAULT_INPUTS, "D-A1-01": "D-P1-02, D-X1-09"})
        self.assertIn("D-X1-09, which is not in the decision catalogue", self.both().findings[0].message)

    def test_free_text_inputs_are_not_decision_ids(self):
        self.build(inputs={**DEFAULT_INPUTS, "D-A1-01": "Client estate, S2 requirements, volumes from P2"})
        self.assertEqual(self.both().findings, [])

    def test_decisions_outside_the_table_have_no_order_to_test(self):
        self.build(inputs={**DEFAULT_INPUTS, "D-S1-01": "D-A1-01, D-P1-02", "D-S2-02": "D-A1-01"})
        self.assertEqual(self.both().findings, [])

    def test_a_loop_of_two_decisions_is_reported_once_for_the_later_reader(self):
        self.build(inputs={**DEFAULT_INPUTS, "D-F1-01": "D-F1-02", "D-F1-02": "D-F1-01"})
        self.assertEqual(len(self.both().findings), 1)


class L09Placement(Case):
    def test_decision_in_no_row_is_an_error(self):
        self.build(rows=[("1", "F1: D-F1-01, D-F1-02"), ("2", "P1: D-P1-01"), ("3", "A1: D-A1-01")])
        f = self.both().findings
        self.assertTrue(any("D-P1-02 is in no S3 row" in x.message for x in f), f)

    def test_decision_in_two_rows_is_an_error(self):
        self.build(rows=[("1", "F1: D-F1-01, D-F1-02"), ("2", "P1: D-P1-01 to D-P1-02"), ("3", "A1: D-A1-01; F1: D-F1-02")])
        self.assertTrue(any("D-F1-02 is placed more than once" in x.message and "row 1" in x.message for x in self.both().findings))

    def test_decision_in_a_row_and_the_outside_list_is_an_error(self):
        self.build(outside="D-S2-02, D-A1-01 and the S1 decisions belong to other phases")
        self.assertTrue(any("D-A1-01 is placed more than once" in x.message and "outside" in x.message for x in self.both().findings))

    def test_a_loop_back_mention_does_not_count_as_outside(self):
        self.build(outside="D-S2-02 and the S1 decisions belong to other phases, and F1 takes D-F1-01 on a loop-back")
        self.assertEqual(self.both().findings, [])

    def test_row_decision_not_in_the_catalogue_is_an_error(self):
        self.build(rows=[("1", "F1: D-F1-01, D-F1-02"), ("2", "P1: D-P1-01 to D-P1-02"), ("3", "A1: D-A1-01, D-A1-02")])
        self.assertTrue(any("D-A1-02, which is not in the decision catalogue" in x.message for x in self.both().findings))

    def test_decision_under_the_wrong_skill_is_an_error(self):
        self.build(rows=[("1", "F1: D-F1-01, D-F1-02"), ("2", "P1: D-P1-01 to D-P1-02"), ("3", "A2: D-A1-01")])
        self.assertTrue(any("D-A1-01 under A2, but A1 owns it" in x.message for x in self.both().findings))

    def drop_from_vocabulary(self, skill_id):
        vocab = yaml.safe_load((self.src / "spec/vocabulary.yml").read_text(encoding="utf-8"))
        vocab["skills"] = [s for s in vocab["skills"] if s["id"] != skill_id]
        self.put("spec/vocabulary.yml", yaml.safe_dump(vocab))

    def test_skill_absent_from_the_vocabulary_is_an_error(self):
        self.build(rows=[("1", "F1: D-F1-01, D-F1-02"), ("2", "P1: D-P1-01 to D-P1-02"), ("3", "A1: D-A1-01; A9: D-A9-01")],
                   extra=["| D-A9-01 | Choose | - | S3 | - |"])
        self.assertEqual(self.both().findings, [])
        self.drop_from_vocabulary("A9")
        self.assertTrue(any("skill A9, which is not in the vocabulary" in x.message for x in self.both().findings))

    def test_outside_skill_absent_from_the_vocabulary_is_an_error(self):
        self.build(outside="D-S2-02 and the S1, S6 decisions belong to other phases")
        self.assertEqual(self.both().findings, [])
        self.drop_from_vocabulary("S6")
        self.assertTrue(any("outside list names skill S6" in x.message for x in self.both().findings))


class L09Unreadable(Case):
    def test_missing_catalogue_is_an_error_finding_with_zero_checked(self):
        self.put("spec/s3-flow.md", flow_text())
        rep = self.both()
        self.assertEqual([f.severity for f in rep.findings], ["error"])
        self.assertEqual(rep.checked["L09"], 0)

    def test_malformed_flow_is_an_error_finding_with_zero_checked(self):
        self.build()
        self.put("spec/s3-flow.md", flow_text().replace("D-P1-01 to D-P1-02", "D-P1-02 to D-P1-01"))
        rep = self.both()
        self.assertEqual(len(rep.findings), 1)
        self.assertIn("cannot be read", rep.findings[0].message)
        self.assertEqual(rep.checked["L09"], 0)


class L09RealSpecs(Case):
    def test_the_repository_spec_files_pass(self):
        for rel in ("spec/decision-catalogue.md", "spec/s3-flow.md"):
            self.put(rel, (REPO / rel).read_text(encoding="utf-8"))
        rep = self.both()
        self.assertEqual(rep.findings, [])
        self.assertEqual(rep.checked["L09"], 124)


if __name__ == "__main__":
    unittest.main()
