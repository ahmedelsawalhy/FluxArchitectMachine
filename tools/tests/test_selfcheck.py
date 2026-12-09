"""T3 self-check: the repository's own specimen and shared files lint clean, and every rule really looked at something."""
import json
import unittest
from datetime import date

import jsonschema
import yaml

from tools.library.lint import run, rule_modules
from tools.library.loaders import load_yaml
from tools.library.words import count_words
from tools.tests.helpers import REPO, SkeletonCase

TODAY = date(2026, 12, 9)


class RealRepository(unittest.TestCase):
    def test_all_seventeen_rules_exist(self):
        self.assertEqual([m.ID for m in rule_modules()], [f"L{n:02d}" for n in range(1, 18)])

    def test_repository_has_no_lint_errors_daily(self):
        report = run(REPO, release=False, today=TODAY)
        self.assertEqual([f for f in report.findings if f.severity == "error"], [])

    def test_shared_files_are_inside_their_word_budgets(self):
        self.assertLessEqual(count_words((REPO / "common" / "library-common.md").read_text(encoding="utf-8")), 900)
        self.assertLessEqual(count_words((REPO / "spec" / "skill-format.md").read_text(encoding="utf-8")), 1500)

    def test_regression_figures_for_the_word_count_rule(self):
        self.assertEqual(count_words((REPO / "common" / "library-common.md").read_text(encoding="utf-8")), 896)
        skeleton = (REPO / "spec" / "skeleton" / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(count_words(skeleton), 1182)

    # The repository holds no skill yet (the skeleton sits under spec/) and nothing rendered, so the skill-bound rules and L10 have
    # nothing to examine at the root. The skeleton test below covers them.
    BOUND_TO_SKILLS = {"L02", "L03", "L08", "L10", "L12", "L13", "L15", "L16", "L17"}

    def test_every_rule_that_applies_to_the_repository_root_checked_something(self):
        report = run(REPO, release=False, today=TODAY)
        self.assertEqual(report.errors, [])
        applies = {f"L{n:02d}" for n in range(1, 18)} - self.BOUND_TO_SKILLS
        for rule in sorted(applies):
            with self.subTest(rule=rule):
                self.assertGreater(report.checked[rule], 0)
        self.assertEqual(sorted(report.checked), [f"L{n:02d}" for n in range(1, 18)])       # every rule ran, even if on nothing

    def test_invalid_fact_examples_fail_the_fact_schema_as_intended(self):
        schema = json.loads((REPO / "facts" / "fact.schema.json").read_text(encoding="utf-8"))
        for path in sorted((REPO / "facts" / "examples").glob("invalid-*.yml")):
            with self.subTest(example=path.name):
                with self.assertRaises(jsonschema.ValidationError):
                    jsonschema.validate(load_yaml(path), schema)

    def test_valid_fact_examples_pass_the_fact_schema(self):
        schema = json.loads((REPO / "facts" / "fact.schema.json").read_text(encoding="utf-8"))
        for path in sorted((REPO / "facts" / "examples").glob("F-*.yml")):
            with self.subTest(example=path.name):
                jsonschema.validate(load_yaml(path), schema)


class SkeletonAsASkill(SkeletonCase):
    """Install the real skeleton as a skill: it must lint without errors daily and each applicable rule must examine it."""

    RULES_WITHOUT_L14 = {f"L{n:02d}" for n in range(1, 18)} - {"L14"}  # L14 needs a git repository and the scrub script

    def setUp(self):
        super().setUp()
        # the specimen's references are named but not written in the repository: write minimal ones so link checks can run
        for rel in ("skills/azure-integration-messaging/references/messaging-comparison.md",
                    "references/azure-services/service-bus.md", "references/azure-services/logic-apps.md"):
            self.put(rel, " ".join(["word"] * 160) + "\n")
        self.put("spec/s3-flow.md", (REPO / "spec" / "s3-flow.md").read_text(encoding="utf-8"))

    def test_skeleton_has_no_errors_daily_and_every_rule_ran(self):
        report = run(self.src, release=False, today=TODAY, only=self.RULES_WITHOUT_L14)
        errors = [f for f in report.findings if f.severity == "error"]
        self.assertEqual(errors, [], errors)
        self.assertEqual(report.errors, [])
        for rule in sorted(self.RULES_WITHOUT_L14):         # L14 cannot apply to a temporary tree: the real repository covers it
            with self.subTest(rule=rule):
                self.assertGreater(report.checked[rule], 0)

    def test_skeleton_cannot_be_released_because_it_cites_illustrative_facts(self):
        report = run(self.src, release=True, today=TODAY, only=self.RULES_WITHOUT_L14)
        self.assertTrue(any(f.rule == "L04" and f.severity == "error" for f in report.findings))


if __name__ == "__main__":
    unittest.main()
