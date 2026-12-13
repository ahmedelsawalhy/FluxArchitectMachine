"""The linter framework: a rule that crashes or cannot run is reported (exit 2), release-only rules are skipped daily, and the shared
helpers behave the same for every rule."""
import re
import types
import unittest
from unittest import mock

from tools.library import catalogue, lint, render
from tools.library.findings import CouldNotRun
from tools.library.lint import l15
from tools.library.lint.util import blank_code_fences, fenced_lines, headings
from tools.library.loaders import load_vocabulary
from tools.tests.helpers import REPO, TreeCase


def rule(rule_id, check, release_only=False):
    return types.SimpleNamespace(ID=rule_id, RELEASE_ONLY=release_only, check=check)


def ok(_ctx):
    return lint.Result([], 3)


class Framework(TreeCase):
    def run_with(self, *mods, **kwargs):
        with mock.patch.object(lint, "rule_modules", lambda: list(mods)):
            return lint.run(self.src, **kwargs)

    def test_a_rule_that_raises_is_reported_and_the_others_still_run(self):
        def boom(_ctx):
            raise TypeError("'int' object is not iterable")
        rep = self.run_with(rule("L90", boom), rule("L91", ok))
        self.assertEqual(rep.errors, ["L90 could not run: TypeError: 'int' object is not iterable"])
        self.assertEqual(rep.checked, {"L91": 3})

    def test_a_rule_that_says_it_cannot_run_gives_its_reason_only(self):
        def cannot(_ctx):
            raise CouldNotRun("bash is not available")
        rep = self.run_with(rule("L90", cannot))
        self.assertEqual(rep.errors, ["L90 could not run: bash is not available"])
        self.assertEqual(rep.checked, {})

    def test_unloadable_sources_give_one_error_and_no_rule_runs(self):
        self.put("facts/az.yml", "- id: [unclosed\n")
        rep = self.run_with(rule("L90", ok))
        self.assertEqual(len(rep.errors), 1)
        self.assertIn("facts/az.yml", rep.errors[0])
        self.assertEqual((rep.findings, rep.checked), ([], {}))

    def test_a_release_only_rule_is_skipped_daily_and_run_at_release(self):
        rel = rule("L90", ok, release_only=True)
        daily = self.run_with(rel, rule("L91", ok))
        self.assertEqual((daily.skipped, sorted(daily.checked)), (["L90"], ["L91"]))
        release = self.run_with(rel, rule("L91", ok), release=True)
        self.assertEqual((release.skipped, sorted(release.checked)), ([], ["L90", "L91"]))


class CodeFences(unittest.TestCase):
    """One fence parser: backticks and tildes, the closing fence at least as long, no closing fence inside a longer block."""

    TEXT = "## A\n\n~~~\n## hidden\n~~~\n\n## B\n\n````\n```\n## hidden too\n```\n````\n\n## C\n"

    def test_tilde_and_long_fences_hide_headings(self):
        self.assertEqual([t for t, _ in headings(self.TEXT, 2)], ["A", "B", "C"])

    def test_fenced_lines_marks_fence_lines_and_content(self):
        lines = ["x", "~~~", "y", "~~~", "z"]
        self.assertEqual(fenced_lines(lines), [False, True, True, True, False])

    def test_blanking_keeps_length_and_line_numbers(self):
        out = blank_code_fences(self.TEXT)
        self.assertEqual(len(out), len(self.TEXT))
        self.assertEqual(out.count("\n"), self.TEXT.count("\n"))
        self.assertNotIn("hidden", out)

    def test_l15_ignores_rules_inside_a_tilde_fence(self):
        text = "### D-A3-01 T\n\n~~~\n- **D1.** in a fence\n~~~\n\n- **S1.** real.\n"
        found = l15._scan(text, 1)
        self.assertEqual(sorted(found["D-A3-01"].rules), [(None, "S1")])      # rules keyed by (part, rule); no part here


class VocabularyPatterns(unittest.TestCase):
    """The ID patterns the tools use come from, or are checked against, spec/vocabulary.yml."""

    @classmethod
    def setUpClass(cls):
        cls.vocab = load_vocabulary(REPO)

    def test_marker_format_is_built_from_the_vocabulary_fact_id_pattern(self):
        pattern = self.vocab["fact_ids"]["pattern"]
        for text in ("F-AZ-001", "F-FND-1234", "F-XX-001", "F-AZ-01", "f-az-001"):
            with self.subTest(fact=text):
                self.assertEqual(bool(render.MARKER_FORMAT.fullmatch("{{F:" + text + "}}")), bool(re.match(pattern, text)))

    def test_decision_id_is_built_from_the_vocabulary_pattern(self):
        pattern = self.vocab["decision_id"]["pattern"]
        for text in ("D-A3-01", "D-X1-12", "D-F8-01", "D-A3-1", "D-C1-01"):
            with self.subTest(decision=text):
                self.assertEqual(bool(re.fullmatch(catalogue.DECISION_ID, text)), bool(re.match(pattern, text)))

    def test_satisfies_item_pattern_takes_minimum_widths_and_the_vocabulary_decision_id(self):
        from tools.library.patterns import DECISION_ID, SATISFIES_ITEM
        pattern = self.vocab["satisfies_item"]["pattern"]
        derived = re.search(r"derived: (D-.*?)\)\$$", pattern).group(1)
        self.assertEqual("^" + derived + "$", self.vocab["decision_id"]["pattern"])     # the derived part stays in step
        for text, ok in (("REQ-004", True), ("REQ-1234", True), ("REQ-04", False), ("CON-001", True), ("CON-12", False),
                         ("QAS-02", True), ("QAS-120", True), ("QAS-2", False), ("FLOOR-audit", True), ("FLOOR-card-data", True),
                         ("FLOOR-Audit", False), ("derived: D-A1-03", True), ("derived:D-A1-03", False),
                         ("derived: D-C1-01", False), ("REQ-004 ", False)):
            with self.subTest(item=text):
                self.assertEqual(bool(re.fullmatch(SATISFIES_ITEM, text)), ok)
                self.assertEqual(bool(re.match(pattern, text)), ok)
        self.assertIn(DECISION_ID, SATISFIES_ITEM)

    def test_skill_id_pattern_matches_exactly_the_vocabulary_skill_ids(self):
        """The vocabulary lists skill IDs but gives no pattern for them, so the tools keep one; this keeps it in step."""
        candidates = {f"{letter}{n}" for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" for n in range(0, 12)}
        matched = {c for c in candidates if re.fullmatch(catalogue.SKILL_ID, c)}
        self.assertEqual(matched, {s["id"] for s in self.vocab["skills"]})


if __name__ == "__main__":
    unittest.main()
