import unittest
from datetime import date

from tools.library.lint import Context, l06, run
from tools.tests.helpers import TreeCase, SKILL_FM

ALIASES = """version: 0.1.0
aliases:
  - current: Microsoft Foundry
    previous: [Azure AI Foundry, Azure AI Studio]
    relation: renamed
    changed: unknown
    status: verified
    fact_id: F-AZ-001
  - current: Foundry Tools
    previous: [Azure AI Services]
    relation: renamed
    changed: unknown
    status: unverified
    fact_id: null
  - current: Foundry IQ
    previous: [Azure AI Search]
    relation: unknown
    changed: unknown
    status: verified
    fact_id: F-AZ-001
  - current: Microsoft Entra External ID
    previous: [Azure AD B2C]
    relation: replaced-by
    changed: unknown
    status: verified
    fact_id: F-AZ-001
  - current: Microsoft 365 Copilot in model-driven apps
    previous: [Copilot chat in model-driven apps]
    relation: replaced-by
    changed: unknown
    status: unverified
    fact_id: null
  - current: Azure AI Foundry Agent Service
    previous: [Azure AI Agent Service]
    relation: renamed
    changed: unknown
    status: verified
    fact_id: F-AZ-001
"""

VERIFIED_WITHOUT_FACT_ID = """  - current: workload landing zone
    previous: [application landing zone]
    relation: folded-into
    changed: unknown
    status: verified
    fact_id: null
"""

SKILL = "skills/example-skill/SKILL.md"
ALIAS_FILE = "facts/aliases.yml"


class L06Case(TreeCase):
    def setUp(self):
        super().setUp()
        self.put(ALIAS_FILE, ALIASES)

    def body(self, text):
        self.put(SKILL, SKILL_FM + text)

    def lint(self, release=False):
        return l06.check(Context(self.src, release=release, today=date(2026, 12, 9)))

    def both(self):
        daily, release = self.lint(False), self.lint(True)
        self.assertEqual(daily.findings, release.findings, "L06 does not depend on the mode")
        return daily

    def triples(self):
        return [(f.file, f.line, f.severity) for f in self.both().findings]


class Passing(L06Case):
    def test_module_contract(self):
        self.assertEqual((l06.ID, l06.RELEASE_ONLY), ("L06", False))

    def test_current_names_pass_and_files_are_counted(self):
        self.body("# T\n\nUse Microsoft Foundry and Foundry Tools with Microsoft Entra External ID.\n")
        res = self.both()
        self.assertEqual(res.findings, [])
        self.assertGreater(res.checked, 0)

    def test_replaced_by_name_may_sit_beside_the_current_name(self):
        self.body("# T\n\nNew tenants use Microsoft Entra External ID.\nExisting tenants may still run Azure AD B2C.\n")
        self.assertEqual(self.triples(), [])

    def test_replaced_by_beside_check_is_case_insensitive_and_covers_a_table_row(self):
        self.body("# T\n\n| Option | Use |\n|---|---|\n| azure ad b2c | existing tenants |\n| microsoft entra external id | new |\n")
        self.assertEqual(self.triples(), [])

    def test_a_previous_name_inside_a_longer_current_name_is_not_reported(self):
        self.body("# T\n\nThe Azure AI Foundry Agent Service runs the agent.\n")
        self.assertEqual(self.triples(), [])

    def test_code_fences_and_link_targets_are_ignored(self):
        self.body("# T\n\n```\nAzure AI Studio\n```\n\nSee [the guide](<https://example.org/Azure AI Studio>).\n\n"
                  "[ref]: <https://example.org/Azure AI Studio>\n")
        self.assertEqual(self.triples(), [])

    def test_partial_words_do_not_match(self):
        self.body("# T\n\nAzure AI Studios and MyAzure AI Studio are not the old name.\n")
        self.assertEqual(self.triples(), [])


class SeverityBranches(L06Case):
    def test_verified_entry_is_an_error_in_both_modes(self):
        self.body("# T\n\nBuild it in Azure AI Studio.\n")
        self.assertEqual(self.triples(), [(SKILL, 7, "error")])
        message = self.both().findings[0].message
        self.assertIn("Azure AI Studio", message)
        self.assertIn("Microsoft Foundry", message)

    def test_unverified_entry_only_warns(self):
        self.body("# T\n\nCall Azure AI Services.\n")
        self.assertEqual(self.triples(), [(SKILL, 7, "warn")])

    def test_relation_unknown_only_warns_even_when_verified(self):
        self.body("# T\n\nSearch with Azure AI Search.\n")
        self.assertEqual(self.triples(), [(SKILL, 7, "warn")])
        self.assertIn("relation unknown", self.both().findings[0].message)

    def test_verified_without_a_fact_id_is_not_enforced_and_the_entry_is_reported(self):
        self.put(ALIAS_FILE, ALIASES + VERIFIED_WITHOUT_FACT_ID)
        self.body("# T\n\nPlan the application landing zone.\n")
        self.assertEqual(self.triples(), [(ALIAS_FILE, 39, "warn"), (SKILL, 7, "warn")])

    def test_replaced_by_name_alone_is_reported_with_the_entry_severity(self):
        self.body("# T\n\nMigrate away from Azure AD B2C.\n\nOther paragraph names Microsoft Entra External ID.\n")
        self.assertEqual(self.triples(), [(SKILL, 7, "error")])
        self.assertIn("beside", self.both().findings[0].message)

    def test_unverified_replaced_by_name_alone_warns(self):
        self.body("# T\n\nCopilot chat in model-driven apps helps.\n")
        self.assertEqual(self.triples(), [(SKILL, 7, "warn")])

    def test_one_finding_per_occurrence_with_its_own_line(self):
        self.body("# T\n\nAzure AI Studio here.\nAnd azure ai studio there; AZURE AI FOUNDRY too.\n")
        self.assertEqual(self.triples(), [(SKILL, 7, "error"), (SKILL, 8, "error"), (SKILL, 8, "error")])

    def test_a_name_wrapped_over_two_lines_is_found(self):
        self.body("# T\n\nBuilt in Azure AI\nStudio today.\n")
        self.assertEqual(self.triples(), [(SKILL, 7, "error")])

    def test_a_phrase_does_not_run_across_a_blank_line(self):
        self.body("# T\n\nBuilt in Azure AI\n\nStudio today.\n")
        self.assertEqual(self.triples(), [])

    def test_line_numbers_are_right_after_a_code_fence(self):
        self.body("# T\n\n```\nlong code line one\nlong code line two\n```\n\nBuilt in Azure AI Studio.\n")
        self.assertEqual(self.triples(), [(SKILL, 12, "error")])

    def test_inline_code_is_not_exempt(self):
        self.body("# T\n\nThe `Azure AI Studio` portal.\n")
        self.assertEqual(self.triples(), [(SKILL, 7, "error")])


class WhereItLooks(L06Case):
    def test_description_references_cards_per_decision_references_and_common_file(self):
        self.put(SKILL, "---\nname: example-skill\ndescription: Use when Azure AI Studio is in play.\n---\nBody\n")
        self.put("skills/example-skill/references/t.md", "x\nAzure AI Studio\n")
        self.put("references/azure-services/c.md", "Azure AI Studio\n")
        self.put("references/example-skill/D-A3-01.md", "\nAzure AI Studio\n")
        self.put("common/library-common.md", "Azure AI Studio\n")
        self.assertEqual(sorted((f.file, f.line) for f in self.both().findings), [
            ("common/library-common.md", 1), ("references/azure-services/c.md", 1), ("references/example-skill/D-A3-01.md", 2),
            (SKILL, 3), ("skills/example-skill/references/t.md", 2)])

    def test_text_outside_the_library_is_not_scanned(self):
        self.put("docs/note.md", "Azure AI Studio\n")
        self.put("spec/other.md", "Azure AI Studio\n")
        self.assertEqual(self.triples(), [])


class AliasMapProblems(L06Case):
    def test_missing_alias_map_is_an_error_not_a_pass(self):
        (self.src / ALIAS_FILE).unlink()
        res = self.both()
        self.assertEqual([(f.file, f.line, f.severity) for f in res.findings], [(ALIAS_FILE, 0, "error")])
        self.assertEqual(res.checked, 0)

    def test_unreadable_or_shapeless_alias_map_is_an_error(self):
        for text in ("aliases: [unclosed\n", "version: 1\n", "- a\n- b\n"):
            self.put(ALIAS_FILE, text)
            self.assertEqual([(f.file, f.severity) for f in self.both().findings], [(ALIAS_FILE, "error")], text)

    def test_malformed_entries_are_skipped(self):
        self.put(ALIAS_FILE, "aliases:\n  - not a mapping\n  - {current: 5, previous: [Five]}\n  - {current: Good}\n  - {current: Fine, previous: 7}\n")
        self.body("# T\n\nFive and Good and Fine and 7.\n")
        self.assertEqual(self.triples(), [])

    def test_a_single_previous_name_written_as_a_scalar_is_accepted(self):
        self.put(ALIAS_FILE, "aliases:\n  - {current: Good, previous: Old name, status: verified, fact_id: F-AZ-001, relation: renamed}\n")
        self.body("# T\n\nOld name.\n")
        self.assertEqual(self.triples(), [(SKILL, 7, "error")])


class ThroughTheFramework(L06Case):
    def test_run_reports_the_rule_in_both_modes(self):
        self.body("# T\n\nAzure AI Studio.\n")
        for release in (False, True):
            report = run(self.src, release=release, today=date(2026, 12, 9), only={"L06"})
            self.assertEqual([(f.rule, f.severity) for f in report.findings], [("L06", "error")])
            self.assertGreater(report.checked["L06"], 0)


if __name__ == "__main__":
    unittest.main()
