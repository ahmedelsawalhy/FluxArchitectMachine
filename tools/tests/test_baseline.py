"""The residency baseline generator: cells come from verified residency records, cells the register cannot fill say `unknown`, and the committed file matches the register."""
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from tools.library import baseline, cli
from tools.library.findings import CouldNotRun
from tools.tests.helpers import FACT_A, REPO, TreeCase

RESIDENCY = """- id: F-AZ-010
  kind: residency
  subject: {name: Azure Service Bus, type: service}
  claim: Where Azure Service Bus holds data.
  value: UAE stored in country
  source: {type: microsoft, url: "https://learn.microsoft.com/example/page", publisher: Microsoft}
  accessed: 2026-12-09
  excerpt: Messages are stored in the region of the namespace that you create.
  status: STATUS
  volatility: residency
  recheck_by: 2027-02-07
  residency:
    configuration: Premium namespace in one region.
    uae:
      regions_available: [UAE North]
      stored: {value: in-country, note: Held in the namespace region.}
      processed: {value: in-country-with-exceptions, note: Region unless geo-replication is on.}
      logged: {value: unknown, note: "Open question: where are logs held?"}
      backup-or-dr: {value: unknown, note: "Open question: which regions?"}
      support-access: {value: unknown, note: "Open question: from where?"}
      cross_border_exceptions:
        - {facet: processed, what: Replicated messages, destination: Chosen secondary region, controlling_setting: Geo-replication}
      controlling_setting: Namespace region
    ksa:
      regions_available: unknown
      stored: {value: unknown, note: "Open question: is a KSA region offered?"}
      processed: {value: unknown, note: "Open question: as for stored."}
      logged: {value: unknown, note: "Open question: as for stored."}
      backup-or-dr: {value: unknown, note: "Open question: as for stored."}
      support-access: {value: unknown, note: "Open question: as for stored."}
      cross_border_exceptions: []
      controlling_setting: none
    evidence: {confidence: medium, note: One page.}
"""
ITEMS = """items:
  - id: B-01
    group: Azure integration
    title: Service Bus
    roadmap: M1.2 region availability of each Azure service
    subjects: [Azure Service Bus]
  - id: B-02
    group: Azure integration
    title: Event Grid
    subjects: [Azure Event Grid]
"""


class BaselineCase(TreeCase):
    def setUp(self):
        super().setUp()
        self.put("inventory/baseline-items.yml", ITEMS)
        self.put("facts/az.yml", RESIDENCY.replace("STATUS", "verified"))

    def rows(self):
        text = baseline.build(self.src)
        return {line.split("|")[1].strip(): [c.strip() for c in line.strip().strip("|").split("|")] for line in text.split("\n") if line.startswith("| B-")}


class Cells(BaselineCase):
    def test_a_verified_residency_fact_fills_the_cells_it_gives_a_value_for(self):
        row = self.rows()["B-01"]
        self.assertEqual(row[6], "F-AZ-010 (in-country)")                       # UAE stored
        self.assertEqual(row[7], "F-AZ-010 (in-country-with-exceptions)")       # UAE processed
        self.assertEqual(row[8:11], ["unknown", "unknown", "unknown"])                   # UAE logged, backup, support
        self.assertEqual(row[11:16], ["unknown"] * 5)                              # KSA

    def test_an_item_with_no_fact_is_all_unknown_and_its_subject_is_listed(self):
        row = self.rows()["B-02"]
        self.assertEqual(row[4:], ["unknown"] * 12)
        self.assertIn("- B-02: Azure Event Grid", baseline.build(self.src))

    def test_an_empty_cell_is_the_vocabulary_value_for_not_established(self):
        # F-021: the baseline wrote `open`, which the vocabulary defines only for meets_requirement; a facet the register cannot
        # fill is `unknown` (spec/vocabulary.yml residency.values), and so is an availability cell with no fact.
        from tools.library.loaders import load_vocabulary
        values = [v["value"] for v in load_vocabulary(self.src)["residency"]["values"]]
        self.assertIn("unknown", values)
        cells = [c for row in self.rows().values() for c in row[4:]]
        self.assertNotIn("open", cells)
        self.assertIn("unknown", cells)
        self.assertIn("A cell the register cannot fill says `unknown`", baseline.build(self.src))

    def test_an_unverified_residency_fact_does_not_fill_a_cell(self):
        self.put("facts/az.yml", RESIDENCY.replace("STATUS", "unverified"))
        self.assertEqual(self.rows()["B-01"][4:], ["unknown"] * 12)

    def test_subject_matching_ignores_case_and_spacing(self):
        self.put("inventory/baseline-items.yml", ITEMS.replace("[Azure Service Bus]", "[azure   service bus]"))
        self.assertEqual(self.rows()["B-01"][6], "F-AZ-010 (in-country)")

    def test_other_facts_are_counted_by_status(self):
        self.put("facts/az.yml", FACT_A + RESIDENCY.replace("STATUS", "verified"))
        self.assertEqual(self.rows()["B-01"][3], "1 / 0")

    def test_a_rejected_fact_is_not_counted_as_a_fact_of_the_item(self):
        # OD39 item 3a: the support check found a rejected fact unsupported; it says nothing about the item, so it is neither
        # verified nor merely unverified.
        rejected = FACT_A.split("- id: F-AZ-004")[0].replace("F-AZ-001", "F-AZ-011").replace("status: verified", "status: rejected")
        rejected = rejected.replace("claim: Azure Service Bus is", "claim: Azure Service Bus was said to be")
        self.put("facts/az.yml", FACT_A + rejected + RESIDENCY.replace("STATUS", "verified"))
        self.assertEqual(self.rows()["B-01"][3], "1 / 0")


class Coverage(BaselineCase):
    def test_a_prefix_covers_every_subject_that_begins_with_it(self):
        self.put("inventory/baseline-items.yml", "items:"+chr(10)+"  - {id: B-01, group: g, title: t, prefixes: [azure service]}"+chr(10))
        row = self.rows()["B-01"]
        self.assertEqual(row[6], "F-AZ-010 (in-country)")
        self.assertNotIn("no item covers", baseline.build(self.src))

    def test_a_register_subject_no_item_covers_is_listed(self):
        self.put("inventory/baseline-items.yml", ITEMS.replace("[Azure Service Bus]", "[Azure Event Grid]"))
        text = baseline.build(self.src)
        self.assertIn("## Register subjects that no item covers", text)
        self.assertIn("- Azure Service Bus", text)

    def test_availability_cites_verified_facts_and_a_missing_or_unverified_one_cannot_run(self):
        self.put("inventory/baseline-items.yml", ITEMS.replace("    subjects: [Azure Service Bus]", "    subjects: [Azure Service Bus]"+chr(10)+"    availability: {uae: [F-AZ-010]}"))
        row = self.rows()["B-01"]
        self.assertEqual(row[4:6], ["F-AZ-010", "unknown"])
        self.put("facts/az.yml", RESIDENCY.replace("STATUS", "unverified"))
        with self.assertRaises(CouldNotRun):
            baseline.build(self.src)
        self.put("inventory/baseline-items.yml", ITEMS.replace("    subjects: [Azure Service Bus]", "    subjects: [Azure Service Bus]"+chr(10)+"    availability: {ksa: [F-AZ-999]}"))
        self.put("facts/az.yml", RESIDENCY.replace("STATUS", "verified"))
        with self.assertRaises(CouldNotRun):
            baseline.build(self.src)


class RecordsUsed(BaselineCase):
    def test_each_record_used_is_listed_with_the_configuration_its_values_assume(self):
        text = baseline.build(self.src)
        self.assertIn("## Residency records used", text)
        self.assertIn("| F-AZ-010 | Azure Service Bus | Premium namespace in one region. |", text)

    def test_no_record_no_section(self):
        self.put("facts/az.yml", RESIDENCY.replace("STATUS", "unverified"))
        self.assertNotIn("## Residency records used", baseline.build(self.src))


class Totals(BaselineCase):
    def test_totals_count_cells_records_and_page_fetches(self):
        text = baseline.build(self.src)
        self.assertIn("- Items: 2.", text)
        self.assertIn("- Verified residency records matched to an item: 1 (", text)
        self.assertIn("- UAE: 2 of 10 facet cells have a verified value; 8 are unknown.", text)
        self.assertIn("- KSA: 0 of 10 facet cells have a verified value; 10 are unknown.", text)
        self.assertIn("need 1 page fetches", text)
        self.assertIn("Earliest `recheck_by`: 2027-02-07.", text)

    def test_the_output_is_deterministic(self):
        self.assertEqual(baseline.build(self.src), baseline.build(self.src))


class Items(BaselineCase):
    def test_a_missing_items_file_cannot_run(self):
        (self.src / "inventory" / "baseline-items.yml").unlink()
        with self.assertRaises(CouldNotRun):
            baseline.build(self.src)

    def test_a_malformed_items_file_cannot_run(self):
        for text in ("items: []\n", "items:\n  - {id: X1, group: g, title: t, subjects: [a]}\n", "items:\n  - {id: B-01, group: g, title: t, subjects: []}\n"):
            self.put("inventory/baseline-items.yml", text)
            with self.assertRaises(CouldNotRun):
                baseline.build(self.src)

    def test_a_repeated_item_id_cannot_run(self):
        self.put("inventory/baseline-items.yml", ITEMS.replace("B-02", "B-01"))
        with self.assertRaises(CouldNotRun):
            baseline.build(self.src)


class Command(BaselineCase):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = cli.main(["baseline", "--root", str(self.src), *argv])
        return rc, out.getvalue(), err.getvalue()

    def test_write_then_check_then_drift(self):
        self.assertEqual(self.run_cli("--check")[0], 1)                  # nothing written yet
        self.assertEqual(self.run_cli()[0], 0)
        self.assertEqual(self.run_cli("--check")[0], 0)
        self.put("facts/az.yml", RESIDENCY.replace("STATUS", "unverified"))
        rc, _, err = self.run_cli("--check")
        self.assertEqual(rc, 1)
        self.assertIn("differs from the register", err)

    def test_a_missing_items_file_exits_two(self):
        (self.src / "inventory" / "baseline-items.yml").unlink()
        rc, _, err = self.run_cli()
        self.assertEqual(rc, 2)
        self.assertIn("baseline: could not run", err)


class RepositoryFile(unittest.TestCase):
    def test_the_committed_baseline_matches_the_register(self):
        self.assertTrue(baseline.is_current(REPO), "docs/residency-baseline.md is out of date: regenerate it with the baseline command of the library tool")


if __name__ == "__main__":
    unittest.main()
