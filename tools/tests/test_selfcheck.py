"""T3 self-check: the repository's own specimen and shared files lint clean, and every rule really looked at something."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

import jsonschema
import yaml

from tools.library.lint import run, rule_modules
from tools.library.loaders import load_yaml
from tools.library.words import count_words
from tools.tests.helpers import REPO, SkeletonCase

TODAY = date(2026, 12, 9)
ALL_RULES = [f"L{n:02d}" for n in range(1, 20)]
HYGIENE = "L14"


def term_list_present() -> bool:
    """The public hygiene rule needs the local, untracked term list (a fresh public clone does not have it)."""
    path = Path(os.environ.get("SCRUB_TERMS") or REPO / "docs" / "evidence-local" / "scrub-terms.txt")
    return path.is_file() and path.stat().st_size > 0


needs_term_list = unittest.skipUnless(term_list_present(), "the local term list is not present in this checkout, so the public hygiene rule (L14) cannot run on the real repository")


class RealRepository(unittest.TestCase):
    def test_all_nineteen_rules_exist(self):
        self.assertEqual([m.ID for m in rule_modules()], ALL_RULES)

    def test_repository_has_no_lint_errors_daily_apart_from_the_hygiene_rule(self):
        report = run(REPO, release=False, today=TODAY, only=set(ALL_RULES) - {HYGIENE})
        self.assertEqual(report.errors, [])
        self.assertEqual([f for f in report.findings if f.severity == "error"], [])

    @needs_term_list
    def test_repository_has_no_lint_errors_daily(self):
        report = run(REPO, release=False, today=TODAY)
        self.assertEqual(report.errors, [])
        self.assertEqual([f for f in report.findings if f.severity == "error"], [])
        self.assertGreater(report.checked[HYGIENE], 0)

    def test_the_hygiene_rule_fails_closed_on_the_real_repository_without_a_term_list(self):
        with tempfile.TemporaryDirectory(prefix="no-terms-") as tmp:
            env = dict(os.environ, PYTHONPATH=str(REPO), PYTHONDONTWRITEBYTECODE="1", SCRUB_TERMS=str(Path(tmp) / "absent.txt"))
            r = subprocess.run([sys.executable, "-m", "tools.library.cli", "lint", "--rule", HYGIENE],
                               cwd=REPO, capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(len([l for l in r.stderr.splitlines() if l.strip()]), 1, r.stderr)
        self.assertIn("term list", r.stderr)

    def test_shared_file_word_limits_are_advisory_and_the_counts_are_reported(self):
        # OD22 item 1: the common file (about 900 words) and spec/skill-format.md (about 1,500) are measured and reported; above
        # the limit L01 warns with the measured count and never fails, and nothing is shortened to fit.
        report = run(REPO, release=False, today=TODAY, only={"L01"})
        for rel, label, limit in (("common/library-common.md", "common file", 900), ("spec/skill-format.md", "skill format", 1500)):
            with self.subTest(file=rel):
                words = count_words((REPO / rel).read_text(encoding="utf-8"))
                self.assertGreater(words, 0)
                found = [f for f in report.findings if f.file == rel]
                self.assertEqual([f.severity for f in found], ["warn"] if words > limit else [])
                if words > limit:
                    self.assertIn(f"{label} has {words} words, over the {limit}", found[0].message)

    def test_regression_figures_for_the_word_count_rule(self):
        skeleton = (REPO / "spec" / "skeleton" / "SKILL.md").read_text(encoding="utf-8")
        self.assertEqual(count_words(skeleton), 1182)

    # The repository holds no skill yet (the skeleton sits under spec/) and nothing rendered, so the skill-bound rules and L10 have
    # nothing to examine at the root. The skeleton test below covers them.
    BOUND_TO_SKILLS = {"L02", "L03", "L08", "L10", "L12", "L13", "L15", "L16", "L17"}

    def test_every_rule_that_applies_to_the_repository_root_checked_something(self):
        report = run(REPO, release=False, today=TODAY, only=set(ALL_RULES) - {HYGIENE})     # L14: see the hygiene tests above
        self.assertEqual(report.errors, [])
        applies = set(ALL_RULES) - {HYGIENE} - self.BOUND_TO_SKILLS
        for rule in sorted(applies):
            with self.subTest(rule=rule):
                self.assertGreater(report.checked[rule], 0)
        self.assertEqual(sorted(report.checked), sorted(set(ALL_RULES) - {HYGIENE}))        # every rule ran, even if on nothing

    def test_residency_check_required_names_21_skills_and_the_matrix_and_tracker_agree(self):
        # OD19, OD21 and OD22 item 2 (change list rows 68 to 71): S1, S4 and S6 join the list.
        required = load_yaml(REPO / "spec" / "vocabulary.yml")["residency_check_required"]
        self.assertEqual(len(required), len(set(required)))
        self.assertEqual(len(required), 21)
        self.assertTrue({"S1", "S4", "S6"} <= set(required))
        r11 = next(r for r in load_yaml(REPO / "matrix.yml")["requirements"] if r["id"] == "R11")
        self.assertTrue(set(required) <= set(r11["evidence"]["skills"]), set(required) - set(r11["evidence"]["skills"]))
        self.assertIn(f"mandatory in the {len(required)} skills listed in residency_check_required", r11["note"])
        flags = {s["id"]: s["residency_check_required"] for s in load_yaml(REPO / "tracker.yml")["skills"]}
        self.assertEqual({k for k, v in flags.items() if v}, set(required))

    def test_tracker_stage_ids_scope_and_milestones_agree_with_the_vocabulary(self):
        # OD29: M2b is a milestone; every stage ID prefix equals its skill's built_in and matches stage_id_pattern;
        # every scope entry is a vocabulary skill or context pack.
        import re
        vocab = load_yaml(REPO / "spec" / "vocabulary.yml")
        tracker = load_yaml(REPO / "tracker.yml")
        pattern = re.compile(vocab["pipeline"]["stage_id_pattern"])
        self.assertEqual([m["id"] for m in tracker["milestones"]], vocab["milestones"])
        known = {s["id"] for s in tracker["skills"]} | {p["id"] for p in tracker.get("context_packs", [])}
        for m in tracker["milestones"]:
            for s in m.get("scope") or []:
                self.assertIn(s, known, f"{m['id']} scope names an unknown skill or pack: {s}")
        for skill in tracker["skills"]:
            for stage in skill["stages"]:
                self.assertRegex(stage["id"], pattern)
                self.assertEqual(stage["id"].split(".")[0], skill["built_in"], stage["id"])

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

    RULES_WITHOUT_L14 = set(ALL_RULES) - {HYGIENE}  # L14 needs a git repository and the scrub script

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
