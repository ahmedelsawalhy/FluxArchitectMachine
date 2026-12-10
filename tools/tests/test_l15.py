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


# A decision written in parts (spec/skill-format.md section 5, OD22): rule IDs are scoped to the part, so D1, S1 and the
# default repeat across parts on purpose.
PARTS = {"A": ["D1", "D2", "S1", "S2", "default"], "B": ["D1", "S1", "default"]}
PARTED = "D-A3-03"


def parts_section(decision=PARTED, parts=None, level=3, stray=""):
    """A decision heading, a scope line (and `stray` text before the first part), then one sub-heading per part."""
    parts = PARTS if parts is None else parts
    lines = [f"{'#' * level} {decision} Choose two things", "", "Scope line: once per interface. Parts A and B are independent.", ""]
    if stray:
        lines += [stray, ""]
    for letter, rules in (parts.items() if isinstance(parts, dict) else parts):   # a list of pairs may repeat a letter
        lines += [decision_section(decision, rules, level + 1).replace(f"{'#' * (level + 1)} {decision} Choose something",
                                                                        f"{'#' * (level + 1)} Part {letter}: Question {letter}", 1)]
    return "\n".join(lines)


def parts_body(parts=None, stray=""):
    return ("# Example\n\n## Inputs\n\nNone.\n\n## Decisions\n\n" + decision_section("D-A3-02", RULES["D-A3-02"]) + "\n"
            + parts_section(parts=parts, stray=stray) + "\n## Residency check\n\nSee F7.\n")


def parts_triggers(parts=None):
    parts = PARTS if parts is None else parts
    return [e for e in triggers() if e["decision"] != PARTED] + [
        {"decision": PARTED, "part": letter, "rule": r, "trigger_input": f"An input that fires {letter}.{r} of {PARTED}."}
        for letter, rs in parts.items() for r in rs]


def without(entries, part, rule, decision=PARTED):
    return [e for e in entries if (e["decision"], e.get("part"), e["rule"]) != (decision, part, rule)]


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

    def assert_reported(self, *contains):
        """Like assert_findings, without a count: for layouts that also draw the knock-on findings of a broken scope."""
        return self.assert_findings(len(self.lint().findings), *contains)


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


class L15Parts(L15):
    """A decision with labelled parts keeps one record; L15 checks each part on its own (OD22, gate D change 10)."""

    def setUp(self):
        super().setUp()
        self.set_body(parts_body())
        self.set_entries(parts_triggers())

    def test_part_less_decision_behaves_as_before(self):
        # Regression guard (passes before the change): with no part heading anywhere, entries carry no part and findings name none.
        self.set_body(body())
        self.set_entries(without(triggers(), None, "S2", "D-A3-02"))
        f = self.assert_findings(1, "D-A3-02 rule S2 has no rule_triggers entry in the sidecar")
        self.assertNotIn("part", f[0].message)

    def test_decision_with_parts_passes_when_every_part_rule_and_default_has_an_entry(self):
        # D1, S1 and the default exist in both parts: each part has its own entry, which is not a duplicate.
        self.assert_findings(0)
        self.assertEqual(self.lint().checked["L15"], 2)

    def test_the_same_rule_id_in_two_parts_needs_one_entry_per_part(self):
        self.set_entries(without(parts_triggers(), "B", "S1"))
        self.assert_findings(1, "D-A3-03 part B rule S1 has no rule_triggers entry in the sidecar")

    def test_rule_without_entry_is_reported_with_its_part(self):
        self.set_entries(without(parts_triggers(), "A", "S2"))
        f = self.assert_findings(1, "D-A3-03 part A rule S2 has no rule_triggers entry")[0]
        lines = (self.src / f.file).read_text(encoding="utf-8").split("\n")
        self.assertTrue(lines[f.line - 1].startswith("- **S2.**"), lines[f.line - 1])
        self.assertTrue(any(l.startswith("#### Part A") for l in lines[:f.line]))
        self.assertFalse(any(l.startswith("#### Part B") for l in lines[:f.line]))

    def test_part_without_a_default_is_reported(self):
        self.set_body(parts_body({"A": PARTS["A"], "B": ["D1", "S1"]}))
        self.assert_findings(1, "D-A3-03 part B has no Default rule")

    def test_a_part_without_a_default_line_still_needs_a_default_entry(self):
        self.set_body(parts_body({"A": PARTS["A"], "B": ["D1", "S1"]}))
        self.set_entries(without(parts_triggers(), "B", "default"))
        self.assert_findings(2, "D-A3-03 part B has no Default rule", "D-A3-03 part B rule default has no rule_triggers entry")

    def test_entry_for_a_part_the_decision_does_not_have_is_reported(self):
        self.set_entries(parts_triggers() + [{"decision": PARTED, "part": "C", "rule": "S1", "trigger_input": "x"}])
        f = self.assert_findings(1, "rule_triggers has an entry for D-A3-03 part C, which the decision does not have")
        self.assertEqual(f[0].file, f"skills/{SLUG}/skill.meta.yml")

    def test_entry_for_a_rule_the_part_does_not_have_is_reported(self):
        self.set_entries(parts_triggers() + [{"decision": PARTED, "part": "B", "rule": "S2", "trigger_input": "x"}])
        self.assert_findings(1, "rule_triggers has an entry for D-A3-03 part B rule S2, which the decision does not have")

    def test_entry_without_part_for_a_decision_with_parts_is_reported(self):
        self.set_entries(parts_triggers() + [{"decision": PARTED, "rule": "D1", "trigger_input": "x"}])
        self.assert_findings(1, "entry for D-A3-03 rule D1 has no part, but the decision is written in parts")

    def test_entry_with_part_for_a_part_less_decision_is_reported(self):
        self.set_entries(parts_triggers() + [{"decision": "D-A3-02", "part": "A", "rule": "D1", "trigger_input": "x"}])
        self.assert_findings(1, "entry for D-A3-02 rule D1 names part A, but the decision has no parts")

    def test_duplicate_entry_inside_one_part_is_reported_but_not_across_parts(self):
        self.set_entries(parts_triggers() + [{"decision": PARTED, "part": "A", "rule": "D1", "trigger_input": "another"}])
        self.assert_findings(1, "more than one entry for D-A3-03 part A rule D1")

    def test_empty_trigger_input_in_a_part_is_reported(self):
        entries = parts_triggers()
        next(e for e in entries if (e.get("part"), e["rule"]) == ("B", "S1"))["trigger_input"] = "  "
        self.set_entries(entries)
        self.assert_findings(1, "entry for D-A3-03 part B rule S1 has an empty trigger_input")

    def test_parts_report_a_warning_daily_and_an_error_at_release(self):
        self.set_entries(without(parts_triggers(), "B", "default"))
        message = "D-A3-03 part B rule default has no rule_triggers entry in the sidecar"
        daily, release = self.lint(False), self.lint(True)
        self.assertEqual([(f.severity, f.message) for f in daily.findings], [("warn", message)])
        self.assertEqual([(f.severity, f.message) for f in release.findings], [("error", message)])

    def test_rule_line_between_the_decision_heading_and_the_first_part_is_reported(self):
        self.set_body(parts_body(stray="- **S3.** A rule written before any part."))
        f = self.assert_findings(1, "D-A3-03 rule S3 sits outside a part")[0]
        line = (self.src / f.file).read_text(encoding="utf-8").split("\n")[f.line - 1]
        self.assertTrue(line.startswith("- **S3.**"), line)

    def test_a_part_heading_ends_at_the_next_part_and_the_decision_at_the_next_decision(self):
        # Rules after part B's heading belong to B; a later level-3 decision heading ends the parts.
        text = parts_body().replace("\n## Residency check", "\n### D-A3-04 Choose more\n\n- **D1.** a\n- **Default.** b\n\n## Residency check")
        self.set_body(text)
        entries = parts_triggers() + [{"decision": "D-A3-04", "rule": r, "trigger_input": "x"} for r in ("D1", "default")]
        self.set_entries(entries, owned=["D-A3-02", "D-A3-03", "D-A3-04"])
        self.assert_findings(0)

    def test_part_headings_in_a_per_decision_reference_are_read(self):
        # Whole mode: the file is one decision; a `Part X` heading at any level starts a part, other headings are ignored.
        ref = ("# D-A3-04 Choose something else\n\nScope: parts A and B are independent.\n\n## Part A: First\n\n- **D1.** a\n"
               "- **S1.** b\n\n### Notes\n\n- **Default.** c\n\n# Part B: Second\n\n- **S1.** d\n- **Default.** e\n")
        self.put(f"references/{SLUG}/D-A3-04.md", ref)
        owned = ["D-A3-02", "D-A3-03", "D-A3-04"]
        entries = parts_triggers() + [{"decision": "D-A3-04", "part": p, "rule": r, "trigger_input": "x"}
                                      for p, rs in (("A", ("D1", "S1", "default")), ("B", ("S1", "default"))) for r in rs]
        self.set_entries(entries, owned=owned)
        self.assert_findings(0)
        self.set_entries(without(entries, "B", "S1", "D-A3-04"), owned=owned)
        f = self.assert_findings(1, "D-A3-04 part B rule S1 has no rule_triggers entry")
        self.assertEqual(f[0].file, f"references/{SLUG}/D-A3-04.md")


class L15PartScopes(L15):
    """Layouts that used to merge or drop rules without a finding (gate-od22 review S4)."""

    def setUp(self):
        super().setUp()
        self.set_body(parts_body())
        self.set_entries(parts_triggers())

    def test_a_part_letter_used_twice_is_reported(self):
        blocks = [("A", PARTS["A"]), ("B", PARTS["B"]), ("A", ["S3"])]
        self.set_body(parts_body(blocks))
        self.set_entries(parts_triggers() + [{"decision": PARTED, "part": "A", "rule": "S3", "trigger_input": "x"}])
        f = self.assert_findings(1, "D-A3-03 has part A twice")[0]
        lines = (self.src / f.file).read_text(encoding="utf-8").split("\n")
        self.assertEqual(lines[f.line - 1], "#### Part A: Question A")
        self.assertTrue(any(l.startswith("#### Part B") for l in lines[:f.line - 1]))

    def test_a_rule_id_written_twice_in_one_part_is_reported(self):
        self.set_body(parts_body({"A": ["D1", "D1", "S1", "default"], "B": PARTS["B"]}))
        self.set_entries(parts_triggers({"A": ["D1", "S1", "default"], "B": PARTS["B"]}))
        f = self.assert_findings(1, "D-A3-03 part A rule D1 is written more than once")[0]
        lines = (self.src / f.file).read_text(encoding="utf-8").split("\n")
        self.assertTrue(lines[f.line - 1].startswith("- **D1.**"))
        self.assertTrue(lines[f.line - 2].startswith("- **D1.**"), "the finding points at the second D1")

    def test_a_rule_id_written_twice_in_a_part_less_decision_is_reported(self):
        rules = {"D-A3-02": ["D1", "S1", "S1", "default"], "D-A3-03": RULES["D-A3-03"]}
        self.set_body(body(rules))
        self.set_entries(triggers({"D-A3-02": ["D1", "S1", "default"], "D-A3-03": RULES["D-A3-03"]}))
        f = self.assert_findings(1, "D-A3-02 rule S1 is written more than once")[0]
        self.assertNotIn("part", f.message.split(" is written")[0])

    def test_a_second_default_line_in_one_part_is_reported(self):
        text = parts_body()
        i = text.index("#### Part A")
        self.set_body(text[:i] + text[i:].replace("- **Default.** The default option.", "- **Default.** The default option.\n- **Default.** Again.", 1))
        self.assert_findings(1, "D-A3-03 part A rule default is written more than once")

    def test_a_part_heading_with_a_lowercase_word_or_letter_is_reported_and_starts_no_part(self):
        for heading in ("#### part b: Question B", "#### Part b: Question B"):
            with self.subTest(heading=heading):
                self.set_body(parts_body().replace("#### Part B: Question B", heading))
                found = self.assert_reported(f"'{heading[5:]}' looks like a part label")
                # Part B's rules are not merged into part A: they are reported as outside any part.
                self.assertTrue(any("D-A3-03 rule S1 sits outside a part" in f.message for f in found), found)
                self.assertFalse(any("part A rule S1 is written more than once" in f.message for f in found), found)

    def test_all_part_headings_lowercase_no_longer_pass_with_a_part_less_sidecar(self):
        # No valid part: the decision reads as part-less, so the repeated IDs of the two would-be parts are reported.
        text = parts_body().replace("#### Part A: Question A", "#### part a: Question A").replace("#### Part B: Question B", "#### part b: Question B")
        self.set_body(text)
        merged = {"D-A3-02": RULES["D-A3-02"], PARTED: PARTS["A"]}
        self.set_entries(triggers(merged))
        self.assert_findings(5, "'part a: Question A' looks like a part label", "'part b: Question B' looks like a part label",
                             "D-A3-03 rule D1 is written more than once", "D-A3-03 rule S1 is written more than once",
                             "D-A3-03 rule default is written more than once")

    def test_a_bold_part_label_instead_of_a_heading_is_reported(self):
        for label in ("**Part A: Question A**", "- **Part A.** Question A"):
            with self.subTest(label=label):
                text = parts_body().replace("#### Part A: Question A", label).replace("#### Part B: Question B", label.replace("A", "B"))
                self.set_body(text)
                self.set_entries(triggers({"D-A3-02": RULES["D-A3-02"], PARTED: PARTS["A"]}))
                self.assert_findings(5, f"'{label}' looks like a part label", f"'{label.replace('A', 'B')}' looks like a part label",
                                     "D-A3-03 rule D1 is written more than once")

    def test_rules_under_a_non_part_heading_at_part_level_sit_outside_a_part(self):
        self.set_body(parts_body().replace("\n## Residency check", "\n#### Shared rules\n\n- **S9.** Shared.\n\n## Residency check"))
        self.set_entries(parts_triggers() + [{"decision": PARTED, "part": "B", "rule": "S9", "trigger_input": "x"}])
        self.assert_findings(2, "D-A3-03 rule S9 sits outside a part",
                             "rule_triggers has an entry for D-A3-03 part B rule S9, which the decision does not have")

    def test_a_deeper_heading_inside_a_part_keeps_its_rules_in_the_part(self):
        # Regression guard (passes before the change): part B's default sits under a level-5 heading and stays in part B.
        old = "- **S1.** Select text for S1.\n- **Default.** The default option.\n\n**Options**"
        text = parts_body()
        self.assertEqual(text.count(old), 1)
        self.set_body(text.replace(old, "- **S1.** Select text for S1.\n\n##### Notes\n\n- **Default.** The default option.\n\n**Options**"))
        self.assert_findings(0)

    def test_a_part_heading_at_the_decision_level_is_reported(self):
        self.set_body(parts_body().replace("#### Part B: Question B", "### Part B: Question B"))
        self.assert_findings(4, "'Part B: Question B' is at or above the level of the D-A3-03 heading, so it ends D-A3-03",
                             "rule_triggers has an entry for D-A3-03 part B, which the decision does not have")

    def test_reference_rule_before_the_first_part_is_reported(self):
        ref = "# D-A3-04 Choose\n\nScope.\n\n- **S3.** Stray.\n\n## Part A: First\n\n- **D1.** a\n- **Default.** b\n"
        self.put(f"references/{SLUG}/D-A3-04.md", ref)
        owned = ["D-A3-02", "D-A3-03", "D-A3-04"]
        self.set_entries(parts_triggers() + [{"decision": "D-A3-04", "part": "A", "rule": r, "trigger_input": "x"} for r in ("D1", "default")], owned=owned)
        f = self.assert_findings(1, "D-A3-04 rule S3 sits outside a part")[0]
        self.assertEqual((f.file, f.line), (f"references/{SLUG}/D-A3-04.md", 5))

    def test_reference_part_scopes_follow_the_same_rules(self):
        ref = ("# D-A3-04 Choose\n\nScope.\n\n## Part A: First\n\n- **D1.** a\n- **D1.** again\n- **Default.** b\n\n"
               "## part b: Second\n\n- **S1.** c\n\n## Part A: Third\n\n- **S2.** d\n")
        self.put(f"references/{SLUG}/D-A3-04.md", ref)
        owned = ["D-A3-02", "D-A3-03", "D-A3-04"]
        self.set_entries(parts_triggers() + [{"decision": "D-A3-04", "part": "A", "rule": r, "trigger_input": "x"} for r in ("D1", "default", "S2")], owned=owned)
        self.assert_findings(4, "D-A3-04 part A rule D1 is written more than once", "'part b: Second' looks like a part label",
                             "D-A3-04 rule S1 sits outside a part", "D-A3-04 has part A twice")


class L15RealSkeleton(TreeCase):
    def test_the_skeleton_skill_has_an_entry_for_every_rule(self):
        self.put("skills/azure-integration-messaging/SKILL.md", (REPO / "spec/skeleton/SKILL.md").read_text(encoding="utf-8"))
        self.put("skills/azure-integration-messaging/skill.meta.yml", (REPO / "spec/skeleton/skill.meta.yml").read_text(encoding="utf-8"))
        for release in (False, True):
            rep = run(self.src, release=release, today=date(2026, 12, 9), only={"L15"})
            self.assertEqual((rep.findings, rep.checked["L15"]), ([], 2))


if __name__ == "__main__":
    unittest.main()
