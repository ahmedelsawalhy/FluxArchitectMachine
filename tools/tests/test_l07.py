import unittest
from datetime import date, timedelta

from tools.library.lint import Context, l07, run
from tools.library.render import render_tree
from tools.tests.helpers import TreeCase, SKILL_FM

SKILL = "skills/example-skill/SKILL.md"
FACT_EXPIRING = "2027-06-06"        # F-AZ-001 in the shared fixture register
FACT_EXPIRED = "2026-04-01"         # F-AZ-004


class L07Case(TreeCase):
    def lint(self, today, release=False):
        return l07.check(Context(self.src, release=release, today=today))

    def cite_both(self):
        self.put(SKILL, SKILL_FM + "# T\n\nStatus {{F:F-AZ-001}}.\n\nLimit {{F:F-AZ-004}}.\n")


class Severity(L07Case):
    def test_module_contract(self):
        self.assertEqual((l07.ID, l07.RELEASE_ONLY), ("L07", False))

    def test_expired_fact_warns_daily_and_fails_at_release(self):
        self.cite_both()
        today = date(2026, 12, 9)
        daily = self.lint(today).findings
        release = self.lint(today, release=True).findings
        self.assertEqual([(f.file, f.line, f.severity) for f in daily], [(SKILL, 9, "warn")])
        self.assertEqual([(f.file, f.line, f.severity) for f in release], [(SKILL, 9, "error")])
        self.assertIn("F-AZ-004", daily[0].message)
        self.assertIn(FACT_EXPIRED, daily[0].message)

    def test_nothing_expired_is_clean_in_both_modes(self):
        self.cite_both()
        today = date(2026, 4, 1)         # the day F-AZ-004 is due: not yet past
        for release in (False, True):
            res = self.lint(today, release)
            self.assertEqual(res.findings, [])
            self.assertGreater(res.checked, 0)

    def test_boundary_the_day_after_recheck_by_is_expired(self):
        self.cite_both()
        for release, severity in ((False, "warn"), (True, "error")):
            findings = self.lint(date(2026, 4, 2), release).findings
            self.assertEqual([f.severity for f in findings], [severity])

    def test_the_injected_date_decides_not_the_clock(self):
        self.cite_both()
        self.assertEqual(self.lint(date(2020, 1, 1)).findings, [])
        far = date.today() + timedelta(days=36500)
        self.assertEqual(len(self.lint(far).findings), 2)


class Scope(L07Case):
    def test_an_uncited_expired_fact_is_not_reported(self):
        self.assertEqual(self.lint(date(2026, 12, 9)).findings, [])     # only F-AZ-001 is cited and it is current

    def test_citations_in_references_cards_and_the_common_file_count(self):
        self.put("skills/example-skill/references/t.md", "Limit {{F:F-AZ-004}}.\n")
        self.put("references/azure-services/x.md", "\n{{F:F-AZ-004}}\n")
        self.put("common/library-common.md", "{{F:F-AZ-004}}\n")
        files = sorted(f.file for f in self.lint(date(2026, 12, 9)).findings)
        self.assertEqual(files, ["common/library-common.md", "references/azure-services/x.md", "skills/example-skill/references/t.md"])

    def test_a_fact_cited_twice_in_one_file_is_reported_once_at_the_first_citation(self):
        self.put(SKILL, SKILL_FM + "# T\n{{F:F-AZ-004}}\n{{F:F-AZ-004}}\n")
        self.assertEqual([f.line for f in self.lint(date(2026, 12, 9)).findings], [6])

    def test_an_unresolved_marker_is_left_to_l04(self):
        self.put(SKILL, SKILL_FM + "{{F:F-AZ-999}}\n")
        self.assertEqual(self.lint(date(2026, 12, 9)).findings, [])

    def test_missing_or_invalid_recheck_by_cannot_be_judged(self):
        self.put("facts/extra.yml", "- {id: F-AZ-006, kind: status, status: unverified}\n- {id: F-AZ-007, recheck_by: soon}\n")
        self.put(SKILL, SKILL_FM + "# T\n{{F:F-AZ-006}}\n{{F:F-AZ-007}}\n")
        for release, severity in ((False, "warn"), (True, "error")):
            findings = self.lint(date(2026, 12, 9), release).findings
            self.assertEqual([(f.line, f.severity) for f in findings], [(6, severity), (7, severity)])


class BuildAgreement(L07Case):
    def test_the_render_note_and_the_lint_agree_on_the_same_day(self):
        self.cite_both()
        out = self.tmp / "out"
        for today, due in ((date(2026, 4, 1), False), (date(2026, 4, 2), True)):
            render_tree(self.src, out, commit="0" * 40, now=f"{today.isoformat()}T10:00:00+04:00")
            rendered = self.read(out, "dist/skills/example-skill/SKILL.md")
            self.assertEqual("re-check due" in rendered, due)
            self.assertEqual(bool(self.lint(today).findings), due)


class ThroughTheFramework(L07Case):
    def test_run_passes_today_and_release_through(self):
        self.cite_both()
        daily = run(self.src, today=date(2026, 12, 9), only={"L07"})
        release = run(self.src, release=True, today=date(2026, 12, 9), only={"L07"})
        self.assertEqual([f.severity for f in daily.findings], ["warn"])
        self.assertEqual([f.severity for f in release.findings], ["error"])
        self.assertGreater(release.checked["L07"], 0)
        self.assertEqual(daily.skipped, [])


if __name__ == "__main__":
    unittest.main()
