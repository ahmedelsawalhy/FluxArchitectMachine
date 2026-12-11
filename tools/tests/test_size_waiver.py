"""The sidecar `size_waiver` (plan T1; OD14 and OD15 decision 5). After OD22 and OD23 item (f) every L01 size limit is advisory
except the service card range (150 to 250 words, warn within 10%, error beyond), so a waiver can only change that one error: with a
complete waiver, set by an owner decision recorded in tracker.yml, the card error becomes a warning that gives the waiver's reason.
A waiver that is incomplete, cites an owner decision the tracker does not record, or names another file changes nothing. The lint
summary lists the waivers used."""
import unittest
from datetime import date

from tools.library.lint import run
from tools.tests.helpers import SkeletonCase, SKELETON_SLUG

TODAY = date(2026, 12, 9)
CARD = "references/azure-services/service-bus.md"
TRACKER = "owner_decisions:\n  - {id: OD14, decision: \"Over-budget skills are reported.\", date: \"2026-12-10\", status: received}\n"
WAIVER = ("size_waiver:\n  rule: L01\n  files:\n    - azure-services/service-bus.md\n"
          "  reason: The card holds the tier table the decision needs.\n  owner_decision: OD14\n")


class SizeWaiver(SkeletonCase):
    def setUp(self):
        super().setUp()
        self.put("tracker.yml", TRACKER)
        self.put(CARD, " ".join(["w"] * 300) + "\n")         # beyond the 10% band above 250: an error without a waiver

    def waive(self, text=WAIVER):
        self.edit_meta(lambda s: s.rstrip("\n") + "\n" + text)

    def lint(self, release=False, only=frozenset({"L01"})):
        return run(self.src, release=release, today=TODAY, only=set(only))

    def card_findings(self, rep):
        return [f for f in rep.findings if f.rule == "L01" and f.file == CARD]

    def test_without_a_waiver_the_card_range_is_an_error(self):
        for release in (False, True):
            found = self.card_findings(self.lint(release))
            self.assertEqual([f.severity for f in found], ["error"], release)
            self.assertEqual(self.lint(release).waivers, {})

    def test_a_complete_waiver_turns_the_card_error_into_a_warning_with_its_reason(self):
        self.waive()
        for release in (False, True):
            with self.subTest(release=release):
                rep = self.lint(release)
                found = self.card_findings(rep)
                self.assertEqual([f.severity for f in found], ["warn"])
                self.assertIn("service card has 300 words, over the 250 budget", found[0].message)
                self.assertIn("size waiver (OD14): The card holds the tier table the decision needs.", found[0].message)
                self.assertEqual(rep.waivers, {SKELETON_SLUG: [CARD]})

    def test_the_waiver_also_covers_a_card_far_below_the_range(self):
        self.put(CARD, " ".join(["w"] * 100) + "\n")
        self.waive()
        self.assertEqual([f.severity for f in self.card_findings(self.lint())], ["warn"])

    def test_inside_the_10_percent_band_the_waiver_is_not_used(self):
        self.put(CARD, " ".join(["w"] * 260) + "\n")
        self.waive()
        rep = self.lint()
        self.assertEqual([f.severity for f in self.card_findings(rep)], ["warn"])
        self.assertNotIn("size waiver", self.card_findings(rep)[0].message)
        self.assertEqual(rep.waivers, {})

    def test_an_incomplete_waiver_changes_nothing_and_says_why(self):
        cases = {
            "no reason": WAIVER.replace("  reason: The card holds the tier table the decision needs.\n", ""),
            "empty reason": WAIVER.replace("The card holds the tier table the decision needs.", "''"),
            "no owner decision": WAIVER.replace("  owner_decision: OD14\n", ""),
            "not an owner decision ID": WAIVER.replace("owner_decision: OD14", "owner_decision: the architect"),
            "another rule": WAIVER.replace("rule: L01", "rule: L12"),
            "no files": WAIVER.replace("  files:\n    - azure-services/service-bus.md\n", ""),
        }
        for name, text in cases.items():
            with self.subTest(case=name):
                self.setUp()
                self.waive(text)
                rep = self.lint()
                found = self.card_findings(rep)
                self.assertEqual([f.severity for f in found], ["error"])
                if name != "no files":          # a waiver that names no file covers nothing, so the card's finding cannot name it
                    self.assertIn(f"the size waiver of {SKELETON_SLUG} does not apply", found[0].message)
                self.assertEqual(rep.waivers, {})

    def test_an_owner_decision_the_tracker_does_not_record_changes_nothing(self):
        self.waive(WAIVER.replace("OD14", "OD99"))
        found = self.card_findings(self.lint())
        self.assertEqual([f.severity for f in found], ["error"])
        self.assertIn("OD99", found[0].message)
        self.assertIn("tracker.yml", found[0].message)

    def test_without_a_tracker_no_waiver_can_be_confirmed(self):
        (self.src / "tracker.yml").unlink()
        self.waive()
        found = self.card_findings(self.lint())
        self.assertEqual([f.severity for f in found], ["error"])
        self.assertIn("tracker.yml", found[0].message)

    def test_a_waiver_for_another_card_does_not_cover_this_one(self):
        self.waive(WAIVER.replace("azure-services/service-bus.md", "azure-services/logic-apps.md"))
        rep = self.lint()
        found = self.card_findings(rep)
        self.assertEqual([f.severity for f in found], ["error"])
        self.assertNotIn("size waiver", found[0].message)
        self.assertEqual(rep.waivers, {})

    def test_the_waiver_does_not_touch_advisory_sizes_or_section_errors(self):
        self.waive()
        self.edit_skill(lambda s: s.replace("## Capability switch", "## Something else"))
        rep = self.lint()
        self.assertTrue(any("Capability switch" in f.message and f.severity == "error" for f in rep.findings))

    def test_the_schema_accepts_a_complete_waiver_and_refuses_an_incomplete_one(self):
        self.put(CARD, " ".join(["w"] * 200) + "\n")
        self.waive()
        self.assertEqual(self.lint(only={"L03"}).findings, [])
        for name, text in (("no reason", WAIVER.replace("  reason: The card holds the tier table the decision needs.\n", "")),
                           ("extra key", WAIVER + "  accepted: yes\n"),
                           ("bad decision ID", WAIVER.replace("OD14", "owner")),
                           ("a file that is not a card", WAIVER.replace("azure-services/service-bus.md", "messaging-comparison.md"))):
            with self.subTest(case=name):
                self.setUp()
                self.waive(text)
                found = [f for f in self.lint(only={"L03"}).findings if "size_waiver" in f.message]
                self.assertEqual(len(found), 1, self.lint(only={"L03"}).findings)

    def test_the_summary_line_lists_the_waivers_used(self):
        rep = self.lint()
        self.assertNotIn("size waiver", rep.summary())
        self.waive()
        rep = self.lint()
        self.assertTrue(rep.summary().startswith("checked L01:"))
        self.assertTrue(rep.summary().endswith(f"; size waivers used: 1 ({SKELETON_SLUG})"), rep.summary())

    def test_the_summary_line_keeps_the_rules_not_run_in_daily_mode(self):
        from tools.library.lint import Report
        rep = Report([], {"L01": 2, "L02": 1}, ["L10"], [], {"b-skill": ["x"], "a-skill": ["y", "z"]})
        self.assertEqual(rep.summary(), "checked L01:2, L02:1; not run in daily mode: L10; size waivers used: 2 (a-skill, b-skill)")


if __name__ == "__main__":
    unittest.main()
