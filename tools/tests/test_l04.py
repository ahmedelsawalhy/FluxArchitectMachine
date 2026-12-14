import unittest
from datetime import date

from tools.library.lint import Context, l04, run
from tools.tests.helpers import TreeCase, SKILL_FM

ILLUSTRATIVE = """id: F-AZ-002
kind: status
illustrative: true
subject: {name: Illustrative thing, type: service}
claim: Example only.
value: EXAMPLE
status: unverified
volatility: stable
recheck_by: 2027-12-01
"""

SKILL = "skills/example-skill/SKILL.md"
META = "skills/example-skill/skill.meta.yml"


def sidecar(*ids):
    return "id: A3\ntitle: Example\nfact_ids:\n" + "".join(f"  - {i}\n" for i in ids)


class L04Case(TreeCase):
    def lint(self, release=False):
        return l04.check(Context(self.src, release=release, today=date(2026, 12, 9)))

    def assertSame(self, expected):
        """The same fixture, run daily and at release, gives the same (file, line, severity) findings."""
        for release in (False, True):
            got = [(f.file, f.line, f.severity) for f in self.lint(release).findings]
            self.assertEqual(got, expected, f"release={release}")


class Passing(L04Case):
    def test_module_contract(self):
        self.assertEqual((l04.ID, l04.RELEASE_ONLY), ("L04", False))

    def test_default_fixture_is_clean_and_counts_files(self):
        for release in (False, True):
            res = self.lint(release)
            self.assertEqual(res.findings, [])
            self.assertGreater(res.checked, 0)

    def test_reference_and_per_decision_reference_count_for_their_skill(self):
        self.put("facts/extra.yml", "- {id: F-AZ-005, kind: status, status: unverified}\n")
        self.put("skills/example-skill/references/table.md", "Limit {{F:F-AZ-004}}.\n")
        self.put("references/example-skill/D-A3-01.md", "Other {{F:F-AZ-005}}.\n")
        self.put(META, sidecar("F-AZ-001", "F-AZ-004", "F-AZ-005"))
        self.assertSame([])

    def test_shared_card_marker_needs_resolution_but_no_listing(self):
        self.put("references/azure-services/service-bus.md", "Status {{F:F-AZ-004}}.\n")
        self.assertSame([])

    def test_common_file_marker_needs_resolution_only(self):
        self.put("common/library-common.md", "Shared {{F:F-AZ-004}}.\n")
        self.assertSame([])

    def test_malformed_markers_are_left_to_l05(self):
        self.put(SKILL, SKILL_FM + "# T\n\n{{F: F-AZ-001}} and {{F:F-AZ-001 and {{F:F-AZ-001}}\n")
        self.assertSame([])

    def test_a_skill_without_a_sidecar_is_checked_for_resolution_only(self):
        (self.src / META).unlink()
        self.assertSame([])


class Failing(L04Case):
    def test_unresolved_marker_is_an_error_with_file_and_line_in_both_modes(self):
        self.put(SKILL, SKILL_FM + "# Example\n\nBroker status: {{F:F-AZ-001}}.\n\nMissing {{F:F-AZ-999}}.\n")
        self.assertSame([(SKILL, 9, "error")])
        self.assertIn("F-AZ-999", self.lint().findings[0].message)

    def test_unresolved_marker_in_a_shared_card_and_in_the_common_file(self):
        self.put("references/azure-services/x.md", "A\n{{F:F-AZ-998}}\n")
        self.put("common/library-common.md", "{{F:F-AZ-997}}\n")
        self.assertSame([("common/library-common.md", 1, "error"), ("references/azure-services/x.md", 2, "error")])

    def test_marker_not_listed_in_fact_ids(self):
        self.put(META, "id: A3\ntitle: Example\nfact_ids: []\n")
        self.assertSame([(SKILL, 7, "error")])
        self.assertIn(META, self.lint().findings[0].message)

    def test_used_id_listed_once_is_reported_once_at_its_first_use(self):
        self.put("skills/example-skill/skill.meta.yml", "id: A3\nfact_ids: []\n")
        self.put(SKILL, SKILL_FM + "# T\n{{F:F-AZ-001}} {{F:F-AZ-001}}\n{{F:F-AZ-001}}\n")
        self.assertSame([(SKILL, 6, "error")])

    def test_listed_id_never_used(self):
        self.put(META, sidecar("F-AZ-001", "F-AZ-004"))
        self.assertSame([(META, 5, "error")])
        self.assertIn("never cites", self.lint().findings[0].message)

    def test_listed_id_missing_from_the_register_says_so(self):
        self.put(META, sidecar("F-AZ-001", "F-AZ-123"))
        findings = self.lint().findings
        self.assertEqual([(f.file, f.line) for f in findings], [(META, 5)])
        self.assertIn("not in the register", findings[0].message)

    def test_a_fact_cited_only_by_another_skill_does_not_count(self):
        self.put("skills/other/SKILL.md", SKILL_FM.replace("example-skill", "other") + "{{F:F-AZ-004}}\n")
        self.put("skills/other/skill.meta.yml", sidecar("F-AZ-004"))
        self.put(META, sidecar("F-AZ-001", "F-AZ-004"))
        self.assertSame([(META, 5, "error")])

    def test_marker_in_frontmatter_is_not_a_body_citation(self):
        self.put(SKILL, "---\nname: example-skill\ndescription: Use when {{F:F-AZ-004}}.\n---\n{{F:F-AZ-001}}\n")
        self.assertSame([])


class IllustrativeRecords(L04Case):
    def setUp(self):
        super().setUp()
        self.put("facts/examples/F-AZ-002-illustrative.yml", ILLUSTRATIVE)
        self.put(SKILL, SKILL_FM + "# T\n\n{{F:F-AZ-001}} and {{F:F-AZ-002}}.\n")
        self.put(META, sidecar("F-AZ-001", "F-AZ-002"))

    def test_daily_run_is_silent_about_an_illustrative_citation(self):
        self.assertEqual(self.lint(release=False).findings, [])

    def test_release_run_fails_an_illustrative_citation(self):
        findings = self.lint(release=True).findings
        self.assertEqual([(f.file, f.line, f.severity) for f in findings], [(SKILL, 7, "error")])
        self.assertIn("illustrative", findings[0].message)

    def test_illustrative_flag_in_the_register_file_counts_too(self):
        (self.src / "facts/examples/F-AZ-002-illustrative.yml").unlink()
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml") + "- {id: F-AZ-002, illustrative: true, kind: status}\n")
        self.assertEqual([f.line for f in self.lint(release=True).findings], [7])

    def test_a_citation_in_a_shared_card_is_also_caught_at_release(self):
        self.put(SKILL, SKILL_FM + "# T\n\n{{F:F-AZ-001}}.\n")
        self.put(META, sidecar("F-AZ-001"))
        self.put("references/azure-services/x.md", "{{F:F-AZ-002}}\n")
        self.assertEqual(self.lint(release=False).findings, [])
        self.assertEqual([f.file for f in self.lint(release=True).findings], ["references/azure-services/x.md"])


class RejectedRecords(L04Case):
    """OD39 item 3b: a fact the support check rejected (`status: rejected`) is never cited by a released skill. Daily runs warn,
    so the author sees it before the release build fails."""

    def setUp(self):
        super().setUp()
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace(
            "  status: unverified\n", "  status: rejected\n  note: \"Rejected: the support check says does-not-support (by checker).\"\n"))
        self.put(SKILL, SKILL_FM + "# T\n\n{{F:F-AZ-001}} and {{F:F-AZ-004}}.\n")
        self.put(META, sidecar("F-AZ-001", "F-AZ-004"))

    def test_a_rejected_citation_warns_daily_and_fails_at_release(self):
        for release, severity in ((False, "warn"), (True, "error")):
            findings = self.lint(release).findings
            self.assertEqual([(f.file, f.line, f.severity) for f in findings], [(SKILL, 7, severity)], release)
            self.assertIn("F-AZ-004", findings[0].message)
            self.assertIn("rejected", findings[0].message)
            self.assertIn("never cites", findings[0].message)

    def test_a_rejected_citation_in_a_shared_card_is_reported_too(self):
        self.put(SKILL, SKILL_FM + "# T\n\n{{F:F-AZ-001}}.\n")
        self.put(META, sidecar("F-AZ-001"))
        self.put("references/azure-services/x.md", "{{F:F-AZ-004}}\n")
        self.assertEqual([(f.file, f.severity) for f in self.lint(release=True).findings], [("references/azure-services/x.md", "error")])

    def test_an_unverified_citation_is_not_a_rejected_one(self):
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace("  status: rejected\n", "  status: unverified\n"))
        self.assertSame([])


class ThroughTheFramework(L04Case):
    def test_run_reports_the_rule_with_a_count_and_never_skips_it(self):
        self.put(SKILL, SKILL_FM + "{{F:F-AZ-999}}\n")
        for release in (False, True):
            report = run(self.src, release=release, today=date(2026, 12, 9), only={"L04"})
            self.assertNotIn("L04", report.skipped)
            self.assertGreater(report.checked["L04"], 0)
            self.assertEqual([f.rule for f in report.findings], ["L04", "L04"])


if __name__ == "__main__":
    unittest.main()
