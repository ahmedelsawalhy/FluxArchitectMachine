"""L15 Rules reachable: every disqualify rule, select rule and default of each owned decision has a rule_triggers entry in the
sidecar, and no entry names a rule that does not exist. Warns daily; an error at release. Fixtures are built at run time."""
import unittest
from datetime import date

import yaml

from tools.library.lint import run
from tools.tests.helpers import REPO, TreeCase

SLUG = "example-skill"
RULES = {"D-A3-02": ["D1", "D2", "S1", "S2", "default"], "D-A3-03": ["D1", "S1", "default"]}


def decision_section(decision, rules, level=3):
    lines = [f"{'#' * level} {decision} Choose something", "", "Run once per interface.", "", "**Disqualify (apply all, in order)**", ""]
    lines += [f"- **{r}.** Disqualifier text for {r}." for r in rules if r.startswith("D")] + ["", "**Select (first match wins)**", ""]
    lines += [f"- **{r}.** Select text for {r}." for r in rules if r.startswith("S")]
    if "default" in rules:
        lines.append("- **Default.** The default option.")
    lines += ["", "**Options**", "", "| Option | Fit criteria | Disqualifiers |", "|---|---|---|", "| One | fits | D1; D2 |", ""]
    return "\n".join(lines)


def body(rules=None):
    rules = RULES if rules is None else rules
    return "# Example\n\n## Inputs\n\nNone.\n\n## Decisions\n\n" + "\n".join(decision_section(d, r) for d, r in rules.items()) + "\n## Residency check\n\nSee F7.\n"


def triggers(rules=None):
    rules = RULES if rules is None else rules
    return [{"decision": d, "rule": r, "trigger_input": f"An input that fires {r} of {d}."} for d, rs in rules.items() for r in rs]


def sidecar(owned=None, entries=None):
    owned = list(RULES) if owned is None else owned
    data = {"id": "A3", "title": "Example", "decisions_owned": owned}
    if entries is not False:
        data["rule_triggers"] = triggers() if entries is None else entries
    return yaml.safe_dump(data, sort_keys=False)


class L15(TreeCase):
    def setUp(self):
        super().setUp()
        self.put(f"skills/{SLUG}/SKILL.md", "---\nname: example-skill\ndescription: Use when you must choose.\n---\n" + body())
        self.put(f"skills/{SLUG}/skill.meta.yml", sidecar())

    def set_body(self, text):
        self.put(f"skills/{SLUG}/SKILL.md", "---\nname: example-skill\ndescription: Use when you must choose.\n---\n" + text)

    def set_entries(self, entries, owned=None):
        self.put(f"skills/{SLUG}/skill.meta.yml", sidecar(owned, entries))

    def lint(self, release=False):
        return run(self.src, release=release, today=date(2026, 12, 9), only={"L15"})

    def assert_findings(self, count, *contains):
        """Daily: `count` warnings. Release: the same findings as errors. Returns the daily findings."""
        daily, release = self.lint(False), self.lint(True)
        self.assertEqual(len(daily.findings), count, daily.findings)
        self.assertEqual({f.severity for f in daily.findings} | {"warn"}, {"warn"})
        self.assertEqual({f.severity for f in release.findings} | {"error"}, {"error"})
        self.assertEqual([(f.file, f.line, f.message) for f in daily.findings], [(f.file, f.line, f.message) for f in release.findings])
        self.assertEqual(daily.checked, release.checked)
        for text in contains:
            self.assertTrue(any(text in f.message for f in daily.findings), (text, daily.findings))
        return daily.findings


class L15Coverage(L15):
    def test_every_rule_has_an_entry_passes_and_counts_the_decisions(self):
        self.assert_findings(0)
        self.assertEqual(self.lint().checked["L15"], 2)

    def test_missing_disqualify_select_and_default_entries_each_fail(self):
        for decision, rule in (("D-A3-02", "D2"), ("D-A3-02", "S2"), ("D-A3-02", "default"), ("D-A3-03", "D1")):
            with self.subTest(rule=f"{decision} {rule}"):
                entries = [e for e in triggers() if (e["decision"], e["rule"]) != (decision, rule)]
                self.set_entries(entries)
                f = self.assert_findings(1, f"{decision} rule {rule} has no rule_triggers entry")
                self.assertEqual(f[0].file, f"skills/{SLUG}/SKILL.md")

    def test_finding_points_at_the_rule_line_in_the_body(self):
        self.set_entries([e for e in triggers() if (e["decision"], e["rule"]) != ("D-A3-02", "S2")])
        f = self.assert_findings(1)[0]
        text = (self.src / f.file).read_text(encoding="utf-8").split("\n")[f.line - 1]
        self.assertTrue(text.startswith("- **S2.**"), text)

    def test_no_rule_triggers_key_fails_for_every_rule(self):
        self.set_entries(False)
        self.assert_findings(8)   # 5 + 3 rules

    def test_default_needs_an_entry_even_when_the_body_has_no_default_line(self):
        self.set_body(body({"D-A3-02": ["D1", "S1"], "D-A3-03": ["D1", "S1", "default"]}))
        self.set_entries([e for e in triggers() if (e["decision"], e["rule"]) not in {("D-A3-02", "D2"), ("D-A3-02", "S2"), ("D-A3-02", "default")}])
        self.assert_findings(1, "D-A3-02 rule default has no rule_triggers entry")

    def test_an_option_table_mentioning_a_rule_does_not_create_one(self):
        # The options table in every fixture says "D1; D2": D2 of D-A3-03 is not a rule of that decision.
        self.assert_findings(0)

    def test_rules_inside_a_code_fence_or_after_the_decision_are_ignored(self):
        text = body() + "\n```\n### D-A3-02 Fenced example\n- **S9.** inside a fence\n```\n\n## Appraisal\n\n- **S8.** after the decision\n"
        self.set_body(text)
        self.assert_findings(0)

    def test_decisions_are_kept_apart(self):
        # S1 exists for both decisions; remove only D-A3-03's entry.
        self.set_entries([e for e in triggers() if (e["decision"], e["rule"]) != ("D-A3-03", "S1")])
        self.assert_findings(1, "D-A3-03 rule S1")


class L15Surplus(L15):
    def test_entry_for_a_rule_that_does_not_exist_fails(self):
        for rule in ("D3", "S5"):
            with self.subTest(rule=rule):
                self.set_entries(triggers() + [{"decision": "D-A3-03", "rule": rule, "trigger_input": "x"}])
                f = self.assert_findings(1, f"entry for D-A3-03 rule {rule}, which the decision does not have")
                self.assertEqual(f[0].file, f"skills/{SLUG}/skill.meta.yml")

    def test_surplus_entry_is_reported_on_its_own_line_in_the_sidecar(self):
        self.set_entries(triggers() + [{"decision": "D-A3-03", "rule": "S5", "trigger_input": "x"}])
        f = self.assert_findings(1)[0]
        lines = (self.src / f.file).read_text(encoding="utf-8").split("\n")
        self.assertIn("S5", "\n".join(lines[max(0, f.line - 3):f.line + 2]))

    def test_entry_for_a_decision_the_skill_does_not_own_fails(self):
        self.set_entries(triggers() + [{"decision": "D-A3-09", "rule": "D1", "trigger_input": "x"}])
        self.assert_findings(1, "D-A3-09, which the skill does not own")

    def test_duplicate_entry_fails(self):
        self.set_entries(triggers() + [{"decision": "D-A3-03", "rule": "D1", "trigger_input": "another"}])
        self.assert_findings(1, "more than one entry for D-A3-03 rule D1")

    def test_blank_trigger_input_fails(self):
        entries = triggers()
        entries[0]["trigger_input"] = "   "
        self.set_entries(entries)
        self.assert_findings(1, "empty trigger_input")


class L15Sections(L15):
    def test_owned_decision_with_no_section_fails_once(self):
        self.set_entries(triggers() + [{"decision": "D-A3-04", "rule": "D1", "trigger_input": "x"}], owned=["D-A3-02", "D-A3-03", "D-A3-04"])
        self.assert_findings(1, "no section for D-A3-04 in the body or references")
        self.assertEqual(self.lint().checked["L15"], 3)

    def test_rules_of_a_per_decision_reference_are_checked_too(self):
        self.put(f"references/{SLUG}/D-A3-04.md", "# D-A3-04 Choose something else\n\nScope.\n\n- **D1.** One.\n- **S1.** Two.\n- **Default.** Three.\n")
        owned = ["D-A3-02", "D-A3-03", "D-A3-04"]
        entries = triggers() + [{"decision": "D-A3-04", "rule": r, "trigger_input": "x"} for r in ("D1", "S1", "default")]
        self.set_entries(entries, owned=owned)
        self.assert_findings(0)
        self.set_entries([e for e in entries if (e["decision"], e["rule"]) != ("D-A3-04", "S1")], owned=owned)
        f = self.assert_findings(1, "D-A3-04 rule S1 has no rule_triggers entry")
        self.assertEqual(f[0].file, f"references/{SLUG}/D-A3-04.md")

    def test_heading_levels_are_respected(self):
        # A level-2 decision heading ends at the next level-2 heading, a level-3 one at the next level-3 or level-2.
        text = ("# Example\n\n## D-A3-02 Choose\n\n- **D1.** a\n- **Default.** b\n\n### Notes\n\n- **S1.** inside the decision\n\n"
                "## D-A3-03 Choose\n\n- **D1.** a\n- **Default.** b\n")
        self.set_body(text)
        entries = [{"decision": "D-A3-02", "rule": r, "trigger_input": "x"} for r in ("D1", "S1", "default")] \
            + [{"decision": "D-A3-03", "rule": r, "trigger_input": "x"} for r in ("D1", "default")]
        self.set_entries(entries)
        self.assert_findings(0)

    def test_skills_without_a_readable_sidecar_or_owned_decisions_are_skipped(self):
        self.put("skills/broken/skill.meta.yml", "id: [unclosed\n")
        self.put("skills/nodecisions/skill.meta.yml", "id: A4\ntitle: x\n")
        self.assert_findings(0)
        self.assertEqual(self.lint().checked["L15"], 2)


class L15RealSkeleton(TreeCase):
    def test_the_skeleton_skill_has_an_entry_for_every_rule(self):
        self.put("skills/azure-integration-messaging/SKILL.md", (REPO / "spec/skeleton/SKILL.md").read_text(encoding="utf-8"))
        self.put("skills/azure-integration-messaging/skill.meta.yml", (REPO / "spec/skeleton/skill.meta.yml").read_text(encoding="utf-8"))
        for release in (False, True):
            rep = run(self.src, release=release, today=date(2026, 12, 9), only={"L15"})
            self.assertEqual((rep.findings, rep.checked["L15"]), ([], 2))


if __name__ == "__main__":
    unittest.main()
