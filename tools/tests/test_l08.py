import shutil
import unittest
from datetime import date

from tools.library.lint import Context, l08, run
from tools.tests.helpers import TreeCase

REQUIRED = "azure-integration-messaging"        # A3, in residency_check_required
OPTIONAL = "framing-vision-business-case"       # F1, not in residency_check_required
SECTION_OK = "## Residency check\n\nJudge the UAE and the KSA in separate rows.\n"
RESIDENCY_FACT = """- id: F-AZ-010
  kind: residency
  subject: {name: Azure Service Bus, type: service}
"""


def skill_text(slug, body):
    return f"---\nname: {slug}\ndescription: Use when you test.\n---\n{body}"


class L08Case(TreeCase):
    def setUp(self):
        super().setUp()
        shutil.rmtree(self.src / "skills" / "example-skill")      # the shared fixture skill is not part of these tests

    def skill(self, slug=REQUIRED, body="# T\n\n" + SECTION_OK, sid="A3"):
        self.put(f"skills/{slug}/SKILL.md", skill_text(slug, body))
        self.put(f"skills/{slug}/skill.meta.yml", f"id: {sid}\ntitle: T\nfact_ids: []\n")
        return f"skills/{slug}/SKILL.md"

    def lint(self, release=False):
        return l08.check(Context(self.src, release=release, today=date(2026, 12, 9)))

    def triples(self, release=False):
        return [(f.file, f.line, f.severity) for f in self.lint(release).findings]

    def same_both(self):
        daily, release = self.triples(False), self.triples(True)
        self.assertEqual(daily, release)
        return daily


class Contract(L08Case):
    def test_module_contract_and_a_passing_tree(self):
        self.assertEqual((l08.ID, l08.RELEASE_ONLY), ("L08", False))
        self.skill()
        for release in (False, True):
            res = self.lint(release)
            self.assertEqual(res.findings, [])
            self.assertGreater(res.checked, 0)


class SectionBranch(L08Case):
    """The section is an error in both modes."""

    def test_required_skill_without_the_section_fails(self):
        path = self.skill(body="# T\n\n## Inputs\n\nNothing.\n")
        self.assertEqual(self.same_both(), [(path, 0, "error")])

    def test_skill_not_in_the_required_list_needs_no_section(self):
        self.skill(OPTIONAL, "# T\n\nNothing.\n", sid="F1")
        self.assertEqual(self.same_both(), [])

    def test_a_skill_outside_the_vocabulary_is_judged_by_the_id_in_its_sidecar(self):
        path = self.skill("made-up-skill", "# T\n", sid="P2")
        self.assertEqual(self.same_both(), [(path, 0, "error")])
        self.skill("made-up-skill", "# T\n", sid="F3")
        self.assertEqual(self.same_both(), [])

    def test_naming_both_countries_passes(self):
        self.skill(body="# T\n\n## Residency check\n\n- UAE: namespace region.\n- KSA: open question.\n")
        self.assertEqual(self.same_both(), [])

    def test_a_pointer_to_the_common_file_does_not_replace_naming_both_countries(self):
        """The spec asks for both countries in the section; there is no shortcut for pointing at library-common."""
        for text in ("Follow library-common, section 2. Residency facts per option:",
                     "See library-common; section 2 of the Azure docs."):
            with self.subTest(text=text):
                path = self.skill(body=f"# T\n\n## Residency check\n\n{text}\n")
                self.assertEqual(self.same_both(), [(path, 7, "error")])
                self.assertIn("no mention of UAE and KSA)", self.lint().findings[0].message)

    def test_the_pointer_with_both_countries_named_passes(self):
        self.skill(body="# T\n\n## Residency check\n\nUAE and KSA separately, per library-common section 2:\n")
        self.assertEqual(self.same_both(), [])

    def test_one_country_only_fails_and_names_the_gap(self):
        path = self.skill(body="# T\n\n## Residency check\n\nThe UAE namespace region decides it.\n")
        self.assertEqual(self.same_both(), [(path, 7, "error")])
        self.assertIn("no mention of KSA)", self.lint().findings[0].message)

    def test_empty_section_fails(self):
        path = self.skill(body="# T\n\n## Residency check\n\n## Appraisal\n\nUAE and KSA here do not count.\n")
        self.assertEqual(self.same_both(), [(path, 7, "error")])

    def test_countries_named_in_another_section_do_not_count(self):
        path = self.skill(body="# T\n\n## Residency check\n\nSee below.\n\n## Appraisal\n\nUAE and KSA.\n")
        self.assertEqual(self.same_both(), [(path, 7, "error")])

    def test_subsections_belong_to_the_section(self):
        self.skill(body="# T\n\n## Residency check\n\n### UAE\n\nRegion.\n\n### KSA\n\nOpen.\n\n## Appraisal\n")
        self.assertEqual(self.same_both(), [])

    def test_numbered_heading_and_case_are_accepted(self):
        self.skill(body="# T\n\n## 3. residency CHECK\n\nUAE and KSA.\n")
        self.assertEqual(self.same_both(), [])

    def test_a_heading_inside_a_code_fence_is_not_a_section(self):
        path = self.skill(body="# T\n\n```\n## Residency check\n\nUAE and KSA.\n```\n")
        self.assertEqual(self.same_both(), [(path, 0, "error")])


class MissingFactBranch(L08Case):
    """A missing residency fact warns daily and fails at release."""

    def setUp(self):
        super().setUp()
        self.path = self.skill(body="# T\n\nQueue work through Azure Service Bus.\n\n" + SECTION_OK)

    def test_name_without_a_residency_fact_warns_daily_and_errors_at_release(self):
        self.assertEqual(self.triples(False), [(self.path, 7, "warn")])
        self.assertEqual(self.triples(True), [(self.path, 7, "error")])
        self.assertIn("Azure Service Bus", self.lint().findings[0].message)

    def test_a_residency_fact_with_that_subject_clears_it(self):
        self.put("facts/res.yml", RESIDENCY_FACT)
        self.assertEqual(self.same_both(), [])

    def test_matching_is_case_insensitive_and_ignores_spacing(self):
        self.put("facts/res.yml", RESIDENCY_FACT.replace("Azure Service Bus", "azure  SERVICE bus"))
        self.assertEqual(self.same_both(), [])

    def test_a_fact_of_another_kind_or_another_subject_does_not_clear_it(self):
        self.put("facts/res.yml", RESIDENCY_FACT.replace("kind: residency", "kind: status"))
        self.assertEqual(len(self.triples()), 1)
        self.put("facts/res.yml", RESIDENCY_FACT.replace("Azure Service Bus", "Azure Event Grid"))
        self.assertEqual(len(self.triples()), 1)

    def test_an_illustrative_residency_record_does_not_clear_it(self):
        self.put("facts/examples/F-AZ-010.yml", "id: F-AZ-010\nkind: residency\nsubject: {name: Azure Service Bus, type: service}\n")
        self.assertEqual(self.triples(False), [(self.path, 7, "warn")])
        self.put("facts/res.yml", RESIDENCY_FACT.replace("F-AZ-010", "F-AZ-011") + "  illustrative: true\n")
        self.assertEqual(self.triples(False), [(self.path, 7, "warn")])

    def test_a_rejected_residency_record_does_not_clear_it(self):
        # Opus minor 6: a record the support check rejected is no residency evidence.
        self.put("facts/res.yml", RESIDENCY_FACT + "  status: rejected\n" if "status:" not in RESIDENCY_FACT
                 else RESIDENCY_FACT.replace("status: verified", "status: rejected"))
        self.assertEqual(self.triples(False), [(self.path, 7, "warn")])

    def test_each_name_is_reported_once_per_file_at_its_first_line(self):
        self.skill(body="# T\n\nAzure Service Bus, again azure service bus.\n\nOnce more: Azure Service Bus.\n\n" + SECTION_OK)
        self.assertEqual(self.triples(False), [(self.path, 7, "warn")])

    def test_two_names_give_two_findings(self):
        self.skill(body="# T\n\nAzure Service Bus.\n\nExample limit applies.\n\n" + SECTION_OK)
        self.assertEqual(self.triples(False), [(self.path, 7, "warn"), (self.path, 9, "warn")])

    def test_the_section_error_and_the_fact_warning_are_independent(self):
        self.skill(body="# T\n\nAzure Service Bus.\n")
        self.assertEqual(self.triples(False), [(self.path, 0, "error"), (self.path, 7, "warn")])
        self.assertEqual(self.triples(True), [(self.path, 0, "error"), (self.path, 7, "error")])


class HowNamesAreFound(L08Case):
    def body(self, text, with_fact=False):
        self.skill(body="# T\n\n" + text + "\n\n" + SECTION_OK)
        if with_fact:
            self.put("facts/res.yml", RESIDENCY_FACT)

    def test_code_fences_and_link_targets_are_ignored(self):
        self.body("```\nAzure Service Bus\n```\n\nSee [the docs](<https://example.org/Azure Service Bus>).\n")
        self.assertEqual(self.same_both(), [])

    def test_inline_code_and_link_text_are_not_ignored(self):
        self.body("Use `Azure Service Bus` and [Azure Service Bus](https://example.org/x).\n")
        self.assertEqual(len(self.triples()), 1)

    def test_whole_phrases_only(self):
        self.body("Azure Service Buses and MyAzure Service Bus are other things.\n")
        self.assertEqual(self.same_both(), [])

    def test_the_description_and_the_common_file_are_not_scanned(self):
        self.put("skills/%s/SKILL.md" % REQUIRED,
                 "---\nname: %s\ndescription: Use when Azure Service Bus.\n---\n# T\n\n%s" % (REQUIRED, SECTION_OK))
        self.put("common/library-common.md", "Azure Service Bus\n")
        self.assertEqual(self.same_both(), [])

    def test_references_and_cards_are_scanned(self):
        self.body("Nothing named.\n")
        self.put("skills/%s/references/table.md" % REQUIRED, "x\nAzure Service Bus\n")
        self.put("references/azure-services/service-bus.md", "---\ntitle: x\n---\nAzure Service Bus\n")
        self.put("references/%s/D-A3-01.md" % REQUIRED, "Azure Service Bus\n")
        self.assertEqual(sorted(self.triples(False)), [
            ("references/azure-integration-messaging/D-A3-01.md", 1, "warn"),
            ("references/azure-services/service-bus.md", 4, "warn"),
            (f"skills/{REQUIRED}/references/table.md", 2, "warn")])

    def test_longest_phrase_wins_over_a_shorter_name_inside_it(self):
        self.put("facts/more.yml", "- {id: F-AZ-020, kind: status, subject: {name: Microsoft Foundry, type: product}}\n"
                                   "- {id: F-AZ-021, kind: residency, subject: {name: Azure OpenAI in Microsoft Foundry Models, type: model}}\n")
        self.body("Deploy Azure OpenAI in Microsoft Foundry Models today.\n")
        self.assertEqual(self.same_both(), [])           # the long name has its fact; the short one inside it is not named
        self.body("Deploy Microsoft Foundry today.\n")
        self.assertEqual(len(self.triples()), 1)

    def test_every_subject_type_in_the_list_counts_and_others_do_not(self):
        rows = "".join(f"- {{id: F-AZ-0{i}, kind: status, subject: {{name: Thing {t}, type: {t}}}}}\n"
                       for i, t in zip(range(30, 36), ("product", "service", "feature", "model", "regulation", "guidance")))
        self.put("facts/types.yml", rows)
        self.body("Thing product, Thing service, Thing feature, Thing model, Thing regulation, Thing guidance.\n")
        self.assertEqual(len(self.triples()), 4)

    def test_alias_map_current_names_are_in_the_subject_list(self):
        self.put("facts/aliases.yml", "aliases:\n  - {current: Contoso Platform, previous: [Old Platform], relation: renamed, status: unverified}\n")
        self.body("Build it on contoso platform.\n")
        findings = self.lint().findings
        self.assertEqual(len(findings), 1)
        self.assertIn("Contoso Platform", findings[0].message)

    def test_a_name_that_is_in_no_source_is_not_detected(self):
        self.body("Build it on Some Unlisted Product.\n")
        self.assertEqual(self.same_both(), [])


class Inventory(L08Case):
    def body(self, text):
        return self.skill(body="# T\n\n" + text + "\n\n" + SECTION_OK)

    def test_a_missing_inventory_is_tolerated(self):
        self.body("Nothing.\n")
        self.assertFalse((self.src / "inventory" / "names.yml").exists())
        self.assertEqual(self.same_both(), [])

    def inventory(self, *records):
        self.put("inventory/names.yml", "".join(records))

    @staticmethod
    def record(name, required=True, match="phrase", status="unverified", extra=""):
        return (f"- name: {name}\n  kind: service\n  skill: A3\n  status: {status}\n  source: https://learn.microsoft.com/example\n"
                f"  accessed: 2026-12-09\n  match: {match}\n  residency_required: {str(required).lower()}\n{extra}")

    def test_inventory_names_that_need_a_residency_fact_join_the_subject_list(self):
        self.inventory(self.record("Fabric Pipelines"), self.record("Data Factory"))
        path = self.body("Use Fabric pipelines or Data Factory.\n")
        self.assertEqual(self.triples(False), [(path, 7, "warn")] * 2)
        self.assertEqual(self.triples(True), [(path, 7, "error")] * 2)

    def test_a_names_only_entry_is_not_detected(self):
        self.inventory(self.record("Fabric Pipelines", required=False))
        self.body("Use Fabric pipelines.\n")
        self.assertEqual(self.same_both(), [])

    def test_a_case_sensitive_entry_matches_only_in_the_case_given(self):
        self.inventory(self.record("Pages", match="case-sensitive-phrase"))
        path = self.body("Use Pages for the portal, not the pages of a book.\n")
        self.assertEqual(self.triples(False), [(path, 7, "warn")])

    def test_a_case_sensitive_entry_does_not_match_other_case(self):
        self.inventory(self.record("Pages", match="case-sensitive-phrase"))
        self.body("Read the pages of the book.\n")
        self.assertEqual(self.same_both(), [])

    def test_a_valid_status_entry_with_a_verified_fact(self):
        self.inventory(self.record("Azure Service Bus", status="current", extra="  fact_id: F-AZ-001\n"))
        self.body("Nothing.\n")
        self.assertEqual(self.same_both(), [])

    def test_an_unreadable_inventory_is_an_error_in_both_modes(self):
        self.put("inventory/names.yml", "names: [unclosed\n")
        self.body("Nothing.\n")
        self.assertEqual(self.same_both(), [("inventory/names.yml", 0, "error")])

    def test_an_inventory_that_is_not_a_list_is_an_error(self):
        self.put("inventory/names.yml", "names: [Fabric Pipelines]\n")
        self.body("Nothing.\n")
        self.assertEqual(self.same_both(), [("inventory/names.yml", 0, "error")])

    def test_a_record_that_fails_the_schema_is_an_error_at_its_line_and_is_not_trusted(self):
        self.inventory(self.record("Data Factory"), "- name: Fabric Pipelines\n  kind: service\n")
        self.body("Use Fabric Pipelines.\n")
        self.assertEqual(self.same_both(), [("inventory/names.yml", 9, "error")])

    def test_a_status_without_a_fact_fails_the_schema(self):
        self.inventory(self.record("Data Factory", status="current"))
        self.body("Nothing.\n")
        self.assertEqual(self.same_both(), [("inventory/names.yml", 1, "error")])

    def test_a_renamed_entry_needs_the_current_name(self):
        self.inventory(self.record("Azure AD", status="renamed", extra="  fact_id: F-AZ-001\n"))
        self.body("Nothing.\n")
        self.assertEqual(self.same_both(), [("inventory/names.yml", 1, "error")])

    def test_a_duplicate_name_is_an_error_ignoring_case(self):
        self.inventory(self.record("Data Factory"), self.record("data factory"))
        self.body("Nothing.\n")
        self.assertEqual(self.same_both(), [("inventory/names.yml", 9, "error")])

    def test_a_fact_id_missing_from_the_register_is_an_error(self):
        self.inventory(self.record("Data Factory", status="current", extra="  fact_id: F-AZ-099\n"))
        self.body("Nothing.\n")
        self.assertEqual(self.same_both(), [("inventory/names.yml", 1, "error")])

    def test_a_verified_status_needs_a_verified_fact(self):
        self.inventory(self.record("Example limit", status="current", extra="  fact_id: F-AZ-004\n"))      # F-AZ-004 is unverified
        self.body("Nothing.\n")
        self.assertEqual(self.same_both(), [("inventory/names.yml", 1, "error")])

    def test_a_missing_schema_file_is_an_error_when_an_inventory_exists(self):
        self.inventory(self.record("Data Factory"))
        (self.src / "spec" / "inventory.schema.json").unlink()
        self.body("Nothing.\n")
        self.assertEqual(self.same_both(), [("inventory/names.yml", 0, "error")])


class ThroughTheFramework(L08Case):
    def test_run_reports_both_branches_with_a_count(self):
        self.skill(body="# T\n\nAzure Service Bus.\n")
        for release, severity in ((False, "warn"), (True, "error")):
            report = run(self.src, release=release, today=date(2026, 12, 9), only={"L08"})
            self.assertEqual([(f.rule, f.severity) for f in report.findings], [("L08", "error"), ("L08", severity)])
            self.assertGreater(report.checked["L08"], 0)


if __name__ == "__main__":
    unittest.main()
