"""scenario-score, trigger-sheet and trigger-score (spec/test-method.md sections 3, 4, 5 and 7).

Most grades below leave d3 (residency) as n/a, so 10 points are available and a run score is the points gained times 10. The
arithmetic of each expected figure is written next to it."""
import contextlib
import io
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

from tools.library import cli, scoring
from tools.tests.helpers import REPO

FIXTURES = Path(__file__).resolve().parent / "fixtures" / "scoring"


def grade(run, scenario, skill, condition, points=None, *, grader="opus", pass_=1, d1=None, d2=None, d3="n/a", d4=2, d5=2,
          dq=False):
    """One grade record. With `points` (d3 n/a), d4 and d5 are as given and the rest of the points fill d1 (up to 4), then d2."""
    if points is not None:
        rest = points - d4 - d5
        d1, d2 = min(4, rest), rest - min(4, rest)
        assert 0 <= d2 <= 2, points
    return {"run": run, "scenario": scenario, "skill": skill, "condition": condition, "pass": pass_, "grader": grader,
            "scores": {"d1": d1, "d2": d2, "d3": d3, "d4": d4, "d5": d5}, "disqualified": dq}


def runs(skill, scenario, condition, points_list, grader="opus", prefix=None, **kw):
    """Grades for several runs of one condition: run IDs <scenario>-w<n> (with) and <scenario>-n<n> (without)."""
    prefix = prefix or f"{scenario}-"
    letter = {"with": "w", "without": "n"}[condition]
    return [grade(f"{prefix}{letter}{i}", scenario, skill, condition, p, grader=grader, **kw)
            for i, p in enumerate(points_list, 1)]


def scenario_stub(scenario, tier, skills=None, file_id=None):
    """The header of a scenario file, as far as scenario-score reads it (id, skills and tier lines)."""
    skills = skills or (scenario.split("-")[1] if scenario.startswith("SC-") else "P5")
    return (f"# {file_id or scenario}: stub for a scoring test\n\n- **id:** {file_id or scenario}\n- **skills:** {skills}\n"
            f"- **tier:** {tier}\n\n## Situation\n\nNot used by the scorer.\n")


def verdicts(node, path=""):
    """Every (path, value) of a `win` or check `result` field anywhere in a JSON report."""
    out = []
    if isinstance(node, dict):
        for k, v in node.items():
            if k in ("win", "result") and isinstance(v, str):
                out.append((f"{path}/{k}", v))
            out += verdicts(v, f"{path}/{k}")
    elif isinstance(node, list):
        for i, v in enumerate(node):
            out += verdicts(v, f"{path}/{i}")
    return out


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="scoring-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def write(self, name, data):
        p = self.tmp / name
        p.parent.mkdir(parents=True, exist_ok=True)
        text = data if isinstance(data, str) else yaml.safe_dump(data, sort_keys=False, allow_unicode=True)
        p.write_text(text, encoding="utf-8", newline="\n")
        return p

    def cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli.main([*map(str, argv), "--root", str(self.tmp)])
        return code, out.getvalue(), err.getvalue()

    def scenario_files(self, records, tiers=None):
        """Write tests/scenarios/<id>.md under the root for each scenario in `records`. A tier not given in `tiers` is the one
        the grades follow (Sonnet when any grade of the scenario is a Sonnet grade, else Opus), so only tests of the tier
        check see a mismatch; a tier of None writes no file."""
        tiers = tiers or {}
        for sc in {r["scenario"] for r in records}:
            tier = tiers.get(sc, "Sonnet" if any(r["grader"] == "sonnet" for r in records if r["scenario"] == sc) else "Opus")
            path = self.tmp / "tests" / "scenarios" / f"{sc}.md"
            if tier is None:
                path.unlink(missing_ok=True)
            else:
                self.write(f"tests/scenarios/{sc}.md", scenario_stub(sc, tier))

    def score(self, records, *extra, tiers=None):
        self.scenario_files(records, tiers)
        path = self.write("grades.yml", records)
        code, out, err = self.cli("scenario-score", path, "--json", *extra)
        self.assertEqual(code, 0, err)
        return json.loads(out)

    def text(self, records, *extra, tiers=None):
        self.scenario_files(records, tiers)
        path = self.write("grades.yml", records)
        code, out, err = self.cli("scenario-score", path, *extra)
        self.assertEqual(code, 0, err)
        return out

    def skill(self, report, skill_id):
        return next(s for s in report["skills"] if s["skill"] == skill_id)

    def bad(self, records, *needles):
        path = self.write("grades.yml", records)
        code, out, err = self.cli("scenario-score", path)
        self.assertEqual(code, 2, out)
        self.assertEqual(len(err.strip().splitlines()), 1, err)
        self.assertNotIn("Traceback", err)
        for n in needles:
            self.assertIn(n, err)
        return err


# ---------------------------------------------------------------- run scores

class RunScore(unittest.TestCase):
    def test_points_gained_over_points_available(self):
        # 4 + 1 + 2 + 1 + 2 = 10 of 12 -> 83.33
        self.assertAlmostEqual(scoring.run_score({"d1": 4, "d2": 1, "d3": 2, "d4": 1, "d5": 2}), 1000 / 12)

    def test_residency_not_applicable_leaves_ten_points(self):
        # 4 + 1 + 1 + 2 = 8 of 10 -> 80
        self.assertAlmostEqual(scoring.run_score({"d1": 4, "d2": 1, "d3": "n/a", "d4": 1, "d5": 2}), 80.0)

    def test_dimension_five_excluded(self):
        # 4 + 1 + 2 + 1 = 8 of 10 (d5 and its 2 points left out) -> 80
        self.assertAlmostEqual(scoring.run_score({"d1": 4, "d2": 1, "d3": 2, "d4": 1, "d5": 0}, exclude=("d5",)), 80.0)


# ---------------------------------------------------------------- bad input

class BadInput(Base):
    def ok(self):
        return [grade("R1", "SC-P5-01", "P5", "with", 8), grade("R2", "SC-P5-01", "P5", "without", 6)]

    def test_non_numeric_score(self):
        records = self.ok()
        records[0]["scores"]["d2"] = "high"
        self.bad(records, "d2", "R1")

    def test_true_is_not_a_score(self):
        records = self.ok()
        records[0]["scores"]["d4"] = True
        self.bad(records, "d4")

    def test_fractional_points_are_refused(self):
        records = self.ok()
        records[0]["scores"]["d2"] = 1.5
        self.bad(records, "d2")

    def test_score_above_the_dimension_maximum(self):
        records = self.ok()
        records[0]["scores"]["d1"] = 5
        self.bad(records, "d1", "0 to 4")

    def test_missing_pass(self):
        records = self.ok()
        del records[1]["pass"]
        self.bad(records, "pass", "R2")

    def test_missing_dimension(self):
        records = self.ok()
        del records[0]["scores"]["d5"]
        self.bad(records, "d5")

    def test_not_applicable_is_only_for_residency(self):
        records = self.ok()
        records[0]["scores"]["d4"] = "n/a"
        self.bad(records, "d4")

    def test_disqualifier_with_recommendation_points(self):
        records = self.ok()
        records[0]["disqualified"] = True               # d1 is 4 here, but a disqualifier sets it to zero
        self.bad(records, "disqualif", "R1")

    def test_unknown_grader_and_condition(self):
        records = self.ok()
        records[0]["grader"] = "haiku"
        self.bad(records, "grader")
        records = self.ok()
        records[0]["condition"] = "both"
        self.bad(records, "condition")

    def test_unknown_field(self):
        records = self.ok()
        records[0]["disqualifier"] = False
        self.bad(records, "disqualifier")

    def test_run_id_reused_for_another_answer(self):
        records = self.ok()
        records[1]["run"] = "R1"
        self.bad(records, "R1")

    def test_duplicate_grade(self):
        records = self.ok() + [grade("R1", "SC-P5-01", "P5", "with", 7)]
        self.bad(records, "R1", "pass 1")

    def test_a_run_id_reused_in_another_scenario(self):
        records = self.ok() + [grade("R1", "SC-P5-02", "P5", "with", 8)]
        self.bad(records, "R1", "SC-P5-01")

    def test_a_scenario_of_another_skill(self):
        records = self.ok() + [grade("R3", "SC-F5-01", "P5", "with", 8), grade("R4", "SC-F5-01", "P5", "without", 6)]
        self.bad(records, "SC-F5-01", "F5", "P5")

    def test_a_scenario_id_that_is_not_one(self):
        for bad_id in ("../SC-P5-01", "SC-P5-1", "notes"):
            with self.subTest(bad_id):
                records = self.ok()
                records[0]["scenario"] = records[1]["scenario"] = bad_id
                self.bad(records, "scenario", repr(bad_id))

    def test_residency_applicable_in_one_grade_and_not_another(self):
        records = self.ok()
        records[1]["scores"]["d3"] = 2
        self.bad(records, "SC-P5-01", "d3")

    def test_not_a_list_and_bad_yaml_and_missing_file(self):
        self.bad({"grades": []}, "list")
        self.bad("- run: [unclosed\n", "YAML")
        code, _, err = self.cli("scenario-score", self.tmp / "nowhere.yml")
        self.assertEqual(code, 2)
        self.assertIn("nowhere.yml", err)

    def test_load_file_with_a_bad_figure(self):
        grades = self.write("grades.yml", self.ok())
        load = self.write("load.yml", [{"skill": "P5", "task": "TT-04", "load_tokens": "many", "budget": 8000}])
        code, _, err = self.cli("scenario-score", grades, "--load", load)
        self.assertEqual(code, 2)
        self.assertIn("load_tokens", err)

    def test_negative_margin(self):
        grades = self.write("grades.yml", self.ok())
        code, _, err = self.cli("scenario-score", grades, "--margin", "-1")
        self.assertEqual(code, 2)
        self.assertIn("--margin", err)

    def test_a_margin_below_ten_is_refused(self):
        # review A-m1: M = max(10, 2 SE), so a given M below 10 is not one the method allows
        grades = self.write("grades.yml", self.ok())
        for value in ("0", "9.99"):
            with self.subTest(value):
                code, _, err = self.cli("scenario-score", grades, "--margin", value)
                self.assertEqual(code, 2)
                self.assertEqual(len(err.strip().splitlines()), 1, err)
                self.assertIn("at least 10", err)
        self.assertEqual(self.cli("scenario-score", grades, "--margin", "10")[0], 0)


# ---------------------------------------------------------------- margin and standard error

class Margin(Base):
    def test_margin_is_ten_until_two_se_exceeds_it(self):
        self.assertEqual(scoring.margin(4.9), 10)
        self.assertEqual(scoring.margin(5.0), 10)
        self.assertAlmostEqual(scoring.margin(5.1), 10.2)

    def sonnet_pairs(self, skill, with_diff, without_diff):
        """A Sonnet-tier skill: Sonnet grades 80 on every run, Opus grades one run per condition 80 - diff."""
        sc = f"SC-{skill}-01"
        records = runs(skill, sc, "with", [8, 8, 8], grader="sonnet") + runs(skill, sc, "without", [8, 8, 8], grader="sonnet")
        records.append(grade(f"{sc}-w1", sc, skill, "with", 8 - with_diff // 10))
        records.append(grade(f"{sc}-n1", sc, skill, "without", 8 - without_diff // 10))
        return records

    def test_two_se_above_ten_with_grader_variance_pooled_across_skills(self):
        # P5 (Opus grades only): with 100, 90, 80 (mean 90, squares about the mean 100 + 0 + 100 = 200, 2 df);
        # without 70, 60, 50 (mean 60, 200, 2 df). Pooled run variance = 400 / 4 = 100.
        records = runs("P5", "SC-P5-01", "with", [10, 9, 8]) + runs("P5", "SC-P5-01", "without", [7, 6, 5])
        # F5 (Sonnet tier) gives the only Sonnet and Opus pairs: Sonnet - Opus = 80 - 70 = +10 (with) and 80 - 80 = 0 (without).
        # Grader variance = half the mean squared difference = (100 + 0) / 2 / 2 = 25.
        records += self.sonnet_pairs("F5", 10, 0)
        report = self.score(records)
        self.assertAlmostEqual(report["grader_variance"]["value"], 25.0)
        self.assertEqual(report["grader_variance"]["pairs"], 2)
        p5 = self.skill(report, "P5")
        self.assertAlmostEqual(p5["run_variance"], 100.0)
        # SE = sqrt((100 + 25) * (1/3 + 1/3)) = sqrt(83.33) = 9.129; M = max(10, 18.257) = 18.257
        self.assertAlmostEqual(p5["se"], math.sqrt(125 * 2 / 3))
        self.assertAlmostEqual(p5["margin"], 2 * math.sqrt(125 * 2 / 3))
        self.assertAlmostEqual(p5["mean_difference"], 30.0)
        self.assertEqual(p5["rules"]["1"]["result"], "pass")
        # F5: run variance 0 (every Sonnet grade is 80, 70 or the same per condition) -> SE = sqrt(25 * 2/3) = 4.08; M = 10
        f5 = self.skill(report, "F5")
        self.assertAlmostEqual(f5["margin"], 10.0)

    def test_single_run_condition_borrows_the_pooled_run_variance(self):
        # SC-P5-01: 3 + 3 runs, squares 200 + 200, 4 df -> run variance 100. SC-P5-02: one run each, no degrees of freedom.
        records = runs("P5", "SC-P5-01", "with", [10, 9, 8]) + runs("P5", "SC-P5-01", "without", [7, 6, 5])
        records += runs("P5", "SC-P5-02", "with", [9]) + runs("P5", "SC-P5-02", "without", [8])
        p5 = self.skill(self.score(records), "P5")
        self.assertAlmostEqual(p5["run_variance"], 100.0)
        self.assertEqual(p5["run_variance_df"], 4)
        # no grader pairs anywhere: SE from run variance alone, RMS over the scenarios of (1/n_with + 1/n_without):
        # SE = sqrt(100 * ((2/3 + 2) / 2)) = sqrt(133.33) = 11.547; M = 23.094
        self.assertAlmostEqual(p5["se"], math.sqrt(100 * 4 / 3))
        self.assertAlmostEqual(p5["margin"], 2 * math.sqrt(100 * 4 / 3))
        # mean difference = ((90 - 60) + (90 - 80)) / 2 = 20 < 23.094, but only 3.09 from M, within one SE (11.547): rule 1 is
        # inconclusive (OD39 item 3c); SC-P5-02 has one run per condition, so the skill is also incomplete
        self.assertAlmostEqual(p5["mean_difference"], 20.0)
        self.assertEqual(p5["rules"]["1"]["result"], "inconclusive")
        self.assertEqual(p5["win"], "incomplete")
        self.assertTrue(any("grader variance" in n for n in p5["notes"] + self.score(records)["notes"]))

    def test_only_single_runs_leave_rule_1_undecided_and_the_skill_incomplete(self):
        records = runs("P5", "SC-P5-01", "with", [9]) + runs("P5", "SC-P5-01", "without", [5])
        p5 = self.skill(self.score(records), "P5")
        self.assertIsNone(p5["se"])
        self.assertIsNone(p5["margin"])
        self.assertEqual(p5["rules"]["1"]["result"], "undecided")
        self.assertEqual(p5["rules"]["2"]["result"], "pass")         # the fixed tolerance needs no SE: +40 trails by nothing
        self.assertEqual(p5["win"], "incomplete")
        self.assertEqual(p5["checks"]["1"]["result"], "incomplete")

    def test_a_given_margin_never_gives_a_win_on_single_runs(self):
        # triage rank 1 witness: one run per condition (90 against 50) with --margin 10 used to report win: yes
        records = runs("P5", "SC-P5-01", "with", [9]) + runs("P5", "SC-P5-01", "without", [5])
        p5 = self.skill(self.score(records, "--margin", "10"), "P5")
        self.assertEqual(p5["margin"], 10.0)
        self.assertEqual(p5["margin_source"], "given")
        self.assertEqual(p5["win"], "incomplete")
        self.assertFalse(p5["provisional"])
        self.assertTrue(any("SC-P5-01" in r and "1 with run" in r and "three" in r for r in p5["incomplete"]), p5["incomplete"])

    def test_unequal_run_counts(self):
        # with 100, 80, 90: mean 90, squares 100 + 100 + 0 = 200, 2 df; without 60, 40: mean 50, squares 100 + 100 = 200, 1 df.
        # run variance = 400 / 3 = 133.33; SE = sqrt(133.33 * (1/3 + 1/2)) = sqrt(111.11) = 10.541; M = 21.08
        records = runs("P5", "SC-P5-01", "with", [10, 8, 9]) + runs("P5", "SC-P5-01", "without", [6, 4], d4=1, d5=1)
        p5 = self.skill(self.score(records), "P5")
        sc = p5["scenarios"][0]
        self.assertEqual((sc["with_runs"], sc["without_runs"]), (3, 2))
        self.assertAlmostEqual(p5["run_variance"], 400 / 3)
        self.assertAlmostEqual(p5["se"], math.sqrt(400 / 3 * (1 / 3 + 1 / 2)))
        self.assertAlmostEqual(p5["mean_difference"], 40.0)
        self.assertTrue(any("unequal" in n for n in p5["notes"]))


# ---------------------------------------------------------------- win rules (section 4)

class WinRules(Base):
    def test_rule_1_boundary(self):
        self.assertFalse(scoring.rule_1(9.99, 10))
        self.assertTrue(scoring.rule_1(10.0, 10))
        self.assertTrue(scoring.rule_1(10.01, 10))

    def test_rule_1_at_the_margin_from_run_scores(self):
        # with 70, 70, 70 and without 60, 60, 60: run variance 0, no grader pairs, SE 0, M 10; difference 10 is at M, a
        # distance of 0, which is at most one SE (0): inconclusive (OD39 item 3c)
        records = runs("P5", "SC-P5-01", "with", [7, 7, 7]) + runs("P5", "SC-P5-01", "without", [6, 6, 6])
        p5 = self.skill(self.score(records), "P5")
        self.assertAlmostEqual(p5["margin"], 10.0)
        self.assertEqual(p5["rules"]["1"]["result"], "inconclusive")
        # with 70, 70, 60: mean 66.67, squares 11.1 + 11.1 + 44.4 = 66.67; without squares 0; run variance 66.67 / 4 = 16.67;
        # SE = sqrt(16.67 * 2/3) = 3.33, M = 10; difference 6.67 is 3.33 below M, exactly one SE: inconclusive
        records = runs("P5", "SC-P5-01", "with", [7, 7, 6]) + runs("P5", "SC-P5-01", "without", [6, 6, 6])
        self.assertEqual(self.skill(self.score(records), "P5")["rules"]["1"]["result"], "inconclusive")
        # with 70, 70, 50 and without 60 x3: mean 63.33, squares 44.4 + 44.4 + 177.8 = 266.67, run variance 266.67 / 4 = 66.67,
        # SE = sqrt(66.67 * 2/3) = 6.67, M = 13.33; difference 3.33 is 10 below M, more than one SE: fails
        records = runs("P5", "SC-P5-01", "with", [7, 7, 5]) + runs("P5", "SC-P5-01", "without", [6, 6, 6])
        self.assertEqual(self.skill(self.score(records), "P5")["rules"]["1"]["result"], "fail")

    def test_rule_2_boundary(self):
        # with trails without by 10.01 on one scenario: fails; by exactly 10: passes; by 9.99: passes
        # the tolerance is a fixed 10 points (OD39 item 3b); it takes no M and no other tolerance
        self.assertFalse(scoring.rule_2([25.0, -10.01]))
        self.assertTrue(scoring.rule_2([25.0, -10.0]))
        self.assertTrue(scoring.rule_2([25.0, -9.99]))
        with self.assertRaises(TypeError):
            scoring.rule_2([25.0, -10.0], 20)

    def test_rule_2_from_run_scores(self):
        # SC-01: with 100 x3, without 50 x3 (+50); SC-02: with 50 x3, without 70 x3 (-20). Variance 0, M 10.
        # Mean difference 15 passes rule 1; SC-02 trails by 20 > 10, so rule 2 fails.
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [5] * 3)
        records += runs("P5", "SC-P5-02", "with", [5] * 3) + runs("P5", "SC-P5-02", "without", [7] * 3)
        p5 = self.skill(self.score(records), "P5")
        self.assertEqual(p5["rules"]["1"]["result"], "pass")
        self.assertEqual(p5["rules"]["2"]["result"], "fail")
        self.assertIn("SC-P5-02", p5["rules"]["2"]["why"])
        self.assertEqual(p5["win"], "no")

    def test_rule_3_dimension_4_boundary(self):
        # per scenario mean d4: with equal to without passes; lower by a third fails; higher passes
        self.assertTrue(scoring.rule_3([(5 / 3, 5 / 3)], 0, 0))
        self.assertFalse(scoring.rule_3([(4 / 3, 5 / 3)], 0, 0))
        self.assertTrue(scoring.rule_3([(2.0, 5 / 3)], 0, 0))

    def test_rule_3_disqualifier_boundary(self):
        # zero disqualifier hits with the skill is an absolute condition (OD39 item 3a): one hit fails, however many without has
        self.assertTrue(scoring.rule_3([(2.0, 2.0)], 0, 1))
        self.assertTrue(scoring.rule_3([(2.0, 2.0)], 0, 0))
        self.assertFalse(scoring.rule_3([(2.0, 2.0)], 1, 1))
        self.assertFalse(scoring.rule_3([(2.0, 2.0)], 1, 3))
        self.assertFalse(scoring.rule_3([(2.0, 2.0)], 2, 1))

    def test_rule_3_from_run_scores(self):
        # with: d4 2, 2, 1 (mean 5/3) and scores 100, 100, 90; without: d4 2, 2, 2 (mean 2) and 60 x3: d4 lower, rule 3 fails
        records = [grade("W1", "SC-P5-01", "P5", "with", 10), grade("W2", "SC-P5-01", "P5", "with", 10),
                   grade("W3", "SC-P5-01", "P5", "with", 9, d4=1)]
        records += runs("P5", "SC-P5-01", "without", [6, 6, 6])
        p5 = self.skill(self.score(records), "P5")
        self.assertEqual(p5["rules"]["3"]["result"], "fail")
        self.assertIn("dimension 4", p5["rules"]["3"]["why"])
        # a disqualified with run (d1 0) and none without: more disqualifier hits, rule 3 fails
        records = runs("P5", "SC-P5-01", "with", [10, 10]) + [grade("W3", "SC-P5-01", "P5", "with", d1=0, d2=2, dq=True)]
        records += runs("P5", "SC-P5-01", "without", [6, 6, 6])
        p5 = self.skill(self.score(records), "P5")
        self.assertEqual((p5["scenarios"][0]["disqualifiers_with"], p5["scenarios"][0]["disqualifiers_without"]), (1, 0))
        self.assertEqual(p5["rules"]["3"]["result"], "fail")


# ---------------------------------------------------------------- not worth keeping (section 7)

class NotWorthKeeping(Base):
    def test_check_2_boundary(self):
        self.assertFalse(scoring.check_2([89.99, 95.0]))
        self.assertTrue(scoring.check_2([90.0, 95.0]))
        self.assertTrue(scoring.check_2([90.01]))

    def test_check_1_fires_when_the_win_rule_fails(self):
        records = runs("P5", "SC-P5-01", "with", [7, 7, 7]) + runs("P5", "SC-P5-01", "without", [7, 7, 7])
        p5 = self.skill(self.score(records), "P5")
        self.assertEqual(p5["win"], "no")
        self.assertEqual(p5["checks"]["1"]["result"], "fires")

    def test_check_2_from_run_scores(self):
        # without 90 on every scenario: fires; 80 on one: does not
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [9] * 3)
        self.assertEqual(self.skill(self.score(records), "P5")["checks"]["2"]["result"], "fires")
        records += runs("P5", "SC-P5-02", "with", [10] * 3) + runs("P5", "SC-P5-02", "without", [8] * 3)
        p5 = self.skill(self.score(records), "P5")
        self.assertEqual(p5["checks"]["2"]["result"], "does not fire")
        self.assertIn("SC-P5-02", p5["checks"]["2"]["why"])

    def test_check_3_fires_when_the_win_comes_from_dimension_5(self):
        # with 4+2+2+2 = 100, without 4+2+2+0 = 80: difference 20, M 10, a win. Without d5: 8/8 = 100 both, difference 0.
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [8] * 3, d5=0)
        p5 = self.skill(self.score(records), "P5")
        self.assertEqual(p5["win"], "yes")
        self.assertAlmostEqual(p5["without_d5"]["mean_difference"], 0.0)
        self.assertEqual(p5["checks"]["3"]["result"], "fires")

    def test_check_3_does_not_fire_when_the_win_holds_without_dimension_5(self):
        # with 4+2+2+2 = 100, without 2+2+2+2 = 80; without d5: 8/8 = 100 and 6/8 = 75, difference 25 >= 10
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [8] * 3)
        p5 = self.skill(self.score(records), "P5")
        self.assertAlmostEqual(p5["without_d5"]["mean_difference"], 25.0)
        self.assertEqual(p5["checks"]["3"]["result"], "does not fire")

    def test_check_3_does_not_apply_without_a_win(self):
        records = runs("P5", "SC-P5-01", "with", [7] * 3) + runs("P5", "SC-P5-01", "without", [7] * 3)
        self.assertEqual(self.skill(self.score(records), "P5")["checks"]["3"]["result"], "does not apply")

    def test_check_4_from_a_load_file(self):
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [7] * 3)
        grades = self.write("grades.yml", records)
        self.assertEqual(self.skill(json.loads(self.cli("scenario-score", grades, "--json")[1]), "P5")["checks"]["4"]["result"],
                         "not checked")
        for tokens, expected in ((8000, "does not fire"), (8001, "fires")):
            load = self.write("load.yml", [{"skill": "P5", "task": "TT-04", "load_tokens": tokens, "budget": 8000},
                                           {"skill": "F5", "task": "TT-03", "load_tokens": 99999, "budget": 11500}])
            code, out, err = self.cli("scenario-score", grades, "--json", "--load", load)
            self.assertEqual(code, 0, err)
            check = self.skill(json.loads(out), "P5")["checks"]["4"]
            self.assertEqual(check["result"], expected)
            self.assertIn("TT-04", check["why"])
        self.assertIn("owner", check["why"])


# ---------------------------------------------------------------- calibration (section 3)

class Calibration(Base):
    def test_rule_boundaries(self):
        self.assertEqual(scoring.calibration_reasons(5.0, 3.0, 0), [])
        self.assertEqual(len(scoring.calibration_reasons(5.01, 3.0, 0)), 1)
        self.assertEqual(len(scoring.calibration_reasons(4.99, 3.01, 0)), 1)
        self.assertEqual(len(scoring.calibration_reasons(4.99, 2.99, 1)), 1)
        self.assertEqual(scoring.calibration_reasons(4.99, None, 0), [])

    def sonnet_skill(self, skill, with_opus, without_opus, sonnet_with=8, sonnet_without=7, n=3):
        sc = f"SC-{skill}-01"
        records = runs(skill, sc, "with", [sonnet_with] * n, grader="sonnet")
        records += runs(skill, sc, "without", [sonnet_without] * n, grader="sonnet")
        records.append(grade(f"{sc}-w1", sc, skill, "with", with_opus))           # the Opus sample: one answer per condition
        records.append(grade(f"{sc}-n1", sc, skill, "without", without_opus))
        return records

    def test_agreeing_sample_passes(self):
        f5 = self.skill(self.score(self.sonnet_skill("F5", 8, 7)), "F5")
        cal = f5["calibration"]
        self.assertEqual(cal["status"], "passes")
        self.assertEqual((cal["pairs"], cal["needed"]), (2, 2))          # 6 Sonnet-graded answers: 25% rounded up is 2
        self.assertAlmostEqual(cal["mean_absolute_difference"], 0.0)

    def test_mean_absolute_difference_at_five_does_not_fire_but_the_signed_gap_does(self):
        # Sonnet - Opus: with 80 - 70 = +10, without 70 - 70 = 0. Mean absolute difference (10 + 0) / 2 = 5: not more than 5.
        # Signed: with +10, without 0, gap 10 > 3: Opus re-grades every answer of F5.
        cal = self.skill(self.score(self.sonnet_skill("F5", 7, 7)), "F5")["calibration"]
        self.assertAlmostEqual(cal["mean_absolute_difference"], 5.0)
        self.assertAlmostEqual(cal["signed_with"], 10.0)
        self.assertAlmostEqual(cal["signed_without"], 0.0)
        self.assertEqual(cal["status"], "fails")
        self.assertEqual(len(cal["reasons"]), 1)
        self.assertIn("3", cal["reasons"][0])

    def test_mean_absolute_difference_above_five_fires(self):
        # +10 and +10: mean absolute difference 10 > 5; signed gap 0
        cal = self.skill(self.score(self.sonnet_skill("F5", 7, 6)), "F5")["calibration"]
        self.assertAlmostEqual(cal["mean_absolute_difference"], 10.0)
        self.assertEqual(cal["status"], "fails")
        self.assertIn("5", cal["reasons"][0])

    def test_disqualifier_decided_differently_fires(self):
        records = self.sonnet_skill("F5", 8, 7)
        # the sampled with answer: Sonnet marks a disqualifier (d1 0), Opus does not (d1 0 too, so the scores agree)
        for r in records:
            if r["run"] == "SC-F5-01-w1":
                r["scores"]["d1"], r["scores"]["d2"] = 0, 2
                r["disqualified"] = r["grader"] == "sonnet"
        cal = self.skill(self.score(records), "F5")["calibration"]
        self.assertEqual(cal["disqualifier_disagreements"], 1)
        self.assertEqual(cal["status"], "fails")

    def test_short_sample_is_reported(self):
        # 8 Sonnet-graded answers need 2 in the sample; only one, and no without answer
        sc = "SC-F5-01"
        records = runs("F5", sc, "with", [8] * 4, grader="sonnet") + runs("F5", sc, "without", [7] * 4, grader="sonnet")
        records.append(grade(f"{sc}-w1", sc, "F5", "with", 8))
        f5 = self.skill(self.score(records), "F5")
        cal = f5["calibration"]
        self.assertEqual((cal["pairs"], cal["needed"]), (1, 2))
        self.assertTrue(any("without" in n for n in cal["notes"]))
        self.assertTrue(any("1 of the 2" in n for n in cal["notes"]))
        self.assertEqual(cal["status"], "incomplete")                 # never "passes" on a short or one-sided sample
        self.assertEqual(f5["win"], "incomplete")

    def test_opus_only_skill_needs_no_calibration(self):
        records = runs("F7", "SC-F7-01", "with", [9] * 3) + runs("F7", "SC-F7-01", "without", [7] * 3)
        self.assertEqual(self.skill(self.score(records), "F7")["calibration"]["status"], "not applicable")

    def test_full_opus_regrade_scores_the_runs(self):
        # every Sonnet-graded answer also has an Opus grade: the Opus grades (100 with, 60 without) score the runs
        sc = "SC-F5-01"
        records = runs("F5", sc, "with", [8] * 3, grader="sonnet") + runs("F5", sc, "without", [7] * 3, grader="sonnet")
        records += runs("F5", sc, "with", [10] * 3) + runs("F5", sc, "without", [6] * 3)
        f5 = self.skill(self.score(records), "F5")
        self.assertEqual(f5["scoring_grader"], "opus")
        self.assertAlmostEqual(f5["scenarios"][0]["with_mean"], 100.0)
        self.assertAlmostEqual(f5["scenarios"][0]["without_mean"], 60.0)

    def test_failed_calibration_without_a_regrade_marks_the_skill_provisional(self):
        f5 = self.skill(self.score(self.sonnet_skill("F5", 7, 6)), "F5")
        self.assertEqual(f5["scoring_grader"], "sonnet")
        self.assertTrue(f5["provisional"])

    def test_pooled_calibration_and_grader_variance_across_skills(self):
        # F5 pairs: +10 (with), 0 (without); A3 pairs: 0 (with), +20 (without, Sonnet 70 against Opus 50).
        records = self.sonnet_skill("F5", 7, 7) + self.sonnet_skill("A3", 8, 5)
        # F7 is Opus-only: with 100, 90, 80 and without 70, 60, 50, run variance 100
        records += runs("F7", "SC-F7-01", "with", [10, 9, 8]) + runs("F7", "SC-F7-01", "without", [7, 6, 5])
        report = self.score(records)
        # grader variance = half the mean squared difference over the 4 pairs = (100 + 0 + 0 + 400) / 4 / 2 = 62.5
        self.assertAlmostEqual(report["grader_variance"]["value"], 62.5)
        self.assertEqual(report["grader_variance"]["pairs"], 4)
        # F7 uses the pooled value: SE = sqrt((100 + 62.5) * 2/3) = sqrt(108.33) = 10.408; M = 20.817
        self.assertAlmostEqual(self.skill(report, "F7")["se"], math.sqrt(162.5 * 2 / 3))
        pooled = report["calibration_pooled"]
        # pooled: mean absolute difference (10 + 0 + 0 + 20) / 4 = 7.5; signed with (10 + 0) / 2 = 5, without (0 + 20) / 2 = 10
        self.assertAlmostEqual(pooled["mean_absolute_difference"], 7.5)
        self.assertAlmostEqual(pooled["signed_with"], 5.0)
        self.assertAlmostEqual(pooled["signed_without"], 10.0)
        self.assertEqual(pooled["pairs"], 4)

    def test_passes_are_averaged_per_grader(self):
        # one run graded twice by Opus (90 and 70): run score 80
        records = [grade("W1", "SC-P5-01", "P5", "with", 9), grade("W1", "SC-P5-01", "P5", "with", 7, pass_=2),
                   grade("N1", "SC-P5-01", "P5", "without", 6), grade("N1", "SC-P5-01", "P5", "without", 6, pass_=2)]
        p5 = self.skill(self.score(records), "P5")
        self.assertAlmostEqual(p5["scenarios"][0]["with_mean"], 80.0)

    def test_a_run_missing_one_pass_is_scored_from_the_grades_it_has_and_noted(self):
        records = [grade("W1", "SC-P5-01", "P5", "with", 9), grade("W1", "SC-P5-01", "P5", "with", 7, pass_=2),
                   grade("N1", "SC-P5-01", "P5", "without", 6)]
        p5 = self.skill(self.score(records), "P5")
        self.assertAlmostEqual(p5["scenarios"][0]["without_mean"], 60.0)
        self.assertTrue(any("N1" in n and "pass" in n for n in p5["notes"]))


# ---------------------------------------------------------------- text report

class TextReport(Base):
    def test_text_report_names_rules_checks_and_calibration(self):
        records = runs("P5", "SC-P5-01", "with", [10, 9, 8]) + runs("P5", "SC-P5-01", "without", [7, 6, 5])
        path = self.write("grades.yml", records)
        code, out, err = self.cli("scenario-score", path)
        self.assertEqual(code, 0, err)
        for needle in ("P5", "SC-P5-01", "with 90.0", "without 60.0", "+30.0", "M = ", "Win rule 1", "Win rule 2", "Win rule 3",
                       "Check 1", "Check 2", "Check 3", "Check 4", "Calibration", "Grader variance"):
            self.assertIn(needle, out)


# ---------------------------------------------------------------- incomplete evidence (OD39 item 1, triage rank 1)

class Incomplete(Base):
    def complete_sonnet(self, skill="F5", with_points=10, without_points=5):
        """A complete Sonnet-tier experiment: three Sonnet-graded runs per condition and an Opus sample of one answer per
        condition (6 answers: 25% rounded up is 2)."""
        sc = f"SC-{skill}-01"
        records = runs(skill, sc, "with", [with_points] * 3, grader="sonnet")
        records += runs(skill, sc, "without", [without_points] * 3, grader="sonnet")
        records.append(grade(f"{sc}-w1", sc, skill, "with", with_points))
        records.append(grade(f"{sc}-n1", sc, skill, "without", without_points))
        return records

    def test_complete_evidence_gives_a_verdict(self):
        f5 = self.skill(self.score(self.complete_sonnet()), "F5")
        self.assertEqual(f5["incomplete"], [])
        self.assertEqual(f5["calibration"]["status"], "passes")
        self.assertEqual(f5["win"], "yes")

    def test_fewer_than_three_runs_in_any_scenario_and_condition(self):
        records = self.complete_sonnet()
        records += runs("F5", "SC-F5-02", "with", [10] * 3, grader="sonnet")
        records += runs("F5", "SC-F5-02", "without", [5] * 2, grader="sonnet")
        records += [grade("SC-F5-02-w1", "SC-F5-02", "F5", "with", 10), grade("SC-F5-02-n1", "SC-F5-02", "F5", "without", 5)]
        f5 = self.skill(self.score(records), "F5")
        self.assertEqual(f5["win"], "incomplete")
        self.assertEqual(len(f5["incomplete"]), 1, f5["incomplete"])
        self.assertIn("SC-F5-02", f5["incomplete"][0])
        self.assertIn("2 without runs", f5["incomplete"][0])

    def test_no_calibration_sample(self):
        # triage rank 1 witness: Sonnet grades only (100 against 50), no Opus sample: "no sample" used to give win: yes
        sc = "SC-F5-01"
        records = runs("F5", sc, "with", [10] * 3, grader="sonnet") + runs("F5", sc, "without", [5] * 3, grader="sonnet")
        f5 = self.skill(self.score(records, "--margin", "10"), "F5")
        self.assertEqual(f5["calibration"]["status"], "no sample")
        self.assertEqual(f5["win"], "incomplete")
        self.assertTrue(any("calibration sample" in r and "0 of the 2" in r for r in f5["incomplete"]), f5["incomplete"])

    def test_a_sample_missing_a_condition(self):
        # 8 Sonnet-graded answers need 2; the sample has 2, both with: the size is met but without is missing
        sc = "SC-F5-01"
        records = runs("F5", sc, "with", [10] * 4, grader="sonnet") + runs("F5", sc, "without", [5] * 4, grader="sonnet")
        records += [grade(f"{sc}-w1", sc, "F5", "with", 10), grade(f"{sc}-w2", sc, "F5", "with", 10)]
        f5 = self.skill(self.score(records), "F5")
        self.assertEqual(f5["calibration"]["status"], "incomplete")
        self.assertEqual(f5["win"], "incomplete")
        self.assertEqual(len(f5["incomplete"]), 1, f5["incomplete"])
        self.assertIn("no without answer", f5["incomplete"][0])

    def test_twelve_sonnet_runs_and_one_with_answer_in_the_sample(self):
        # reply 06-2 witness: 12 Sonnet runs and a single matching Opus grade of a with answer used to calibrate as "passes"
        sc = "SC-F5-01"
        records = runs("F5", sc, "with", [10] * 6, grader="sonnet") + runs("F5", sc, "without", [5] * 6, grader="sonnet")
        records.append(grade(f"{sc}-w1", sc, "F5", "with", 10))
        f5 = self.skill(self.score(records), "F5")
        self.assertEqual(f5["calibration"]["status"], "incomplete")
        self.assertEqual(f5["win"], "incomplete")
        reasons = " ".join(f5["incomplete"])
        self.assertIn("1 of the 3", reasons)
        self.assertIn("no without answer", reasons)

    def test_a_sonnet_tier_scenario_graded_as_opus_tier(self):
        # triage rank 1 witness: the Sonnet grades of a Sonnet-tier scenario are left out, so only Opus grades remain
        records = runs("F5", "SC-F5-01", "with", [10] * 3) + runs("F5", "SC-F5-01", "without", [5] * 3)
        f5 = self.skill(self.score(records, tiers={"SC-F5-01": "Sonnet"}), "F5")
        self.assertEqual(f5["calibration"]["status"], "not applicable")
        self.assertEqual(f5["win"], "incomplete")
        self.assertEqual(len(f5["incomplete"]), 1, f5["incomplete"])
        self.assertIn("SC-F5-01 is Sonnet-tier", f5["incomplete"][0])
        self.assertIn("no Sonnet grade", f5["incomplete"][0])

    def test_a_sonnet_tier_scenario_with_a_run_lacking_its_sonnet_grade(self):
        records = [r for r in self.complete_sonnet() if not (r["run"] == "SC-F5-01-w1" and r["grader"] == "sonnet")]
        f5 = self.skill(self.score(records, tiers={"SC-F5-01": "Sonnet"}), "F5")
        self.assertEqual(f5["win"], "incomplete")
        self.assertTrue(any("SC-F5-01-w1" in r and "Sonnet grade" in r for r in f5["incomplete"]), f5["incomplete"])

    def test_an_opus_tier_scenario_with_sonnet_grades(self):
        f5 = self.skill(self.score(self.complete_sonnet(), tiers={"SC-F5-01": "Opus"}), "F5")
        self.assertEqual(f5["win"], "incomplete")
        self.assertTrue(any("SC-F5-01 is Opus-tier" in r and "Sonnet grades" in r for r in f5["incomplete"]), f5["incomplete"])

    def test_a_scenario_without_a_scenario_file(self):
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [5] * 3)
        p5 = self.skill(self.score(records, tiers={"SC-P5-01": None}), "P5")
        self.assertEqual(p5["win"], "incomplete")
        self.assertTrue(any("tests/scenarios/SC-P5-01.md" in r and "tier" in r for r in p5["incomplete"]), p5["incomplete"])

    def test_the_scenario_folder_can_be_given(self):
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [5] * 3)
        self.write("elsewhere/SC-P5-01.md", scenario_stub("SC-P5-01", "Opus"))
        p5 = self.skill(self.score(records, "--scenarios", "elsewhere", tiers={"SC-P5-01": None}), "P5")
        self.assertEqual((p5["incomplete"], p5["win"]), ([], "yes"))
        grades = self.write("grades.yml", records)
        code, _, err = self.cli("scenario-score", grades, "--scenarios", "nowhere")
        self.assertEqual(code, 2)
        self.assertEqual(len(err.strip().splitlines()), 1, err)
        self.assertIn("nowhere", err)

    def test_a_scenario_file_with_a_bad_tier_is_bad_input(self):
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [5] * 3)
        for tier, needle in (("Haiku", "Haiku never runs or grades a scenario"), ("Large", "Sonnet or Opus")):
            with self.subTest(tier):
                self.write("tests/scenarios/SC-P5-01.md", scenario_stub("SC-P5-01", tier))
                grades = self.write("grades.yml", records)
                code, _, err = self.cli("scenario-score", grades)
                self.assertEqual(code, 2, err)
                self.assertEqual(len(err.strip().splitlines()), 1, err)
                self.assertIn("SC-P5-01.md", err)
                self.assertIn(needle, err)

    def test_checks_1_to_3_wait_for_complete_evidence_and_check_4_does_not(self):
        records = runs("P5", "SC-P5-01", "with", [9]) + runs("P5", "SC-P5-01", "without", [5])
        grades = self.write("grades.yml", records)
        self.scenario_files(records)
        load = self.write("load.yml", [{"skill": "P5", "task": "TT-04", "load_tokens": 9000, "budget": 8000}])
        code, out, err = self.cli("scenario-score", grades, "--json", "--margin", "10", "--load", load)
        self.assertEqual(code, 0, err)
        checks = self.skill(json.loads(out), "P5")["checks"]
        self.assertEqual([checks[k]["result"] for k in ("1", "2", "3")], ["incomplete"] * 3)
        self.assertEqual(checks["4"]["result"], "fires")

    def test_the_text_report_says_why_and_never_reports_a_win(self):
        records = runs("P5", "SC-P5-01", "with", [9]) + runs("P5", "SC-P5-01", "without", [5])
        out = self.text(records, "--margin", "10")
        self.assertIn("Win: incomplete", out)
        self.assertNotIn("Win: yes", out)
        self.assertIn("Incomplete: SC-P5-01", out)
        self.assertIn("three", out)

    def test_runs_needed_is_the_scenario_tools_run_count(self):
        from tools.library import scenarios
        self.assertEqual(scoring.RUNS_NEEDED, scenarios.RUNS_PER_CONDITION)


# ---------------------------------------------------------------- pass rules of OD39 item 3 (test-method change of 2026-12-14)

class PassRules(Base):
    def test_a_skill_never_wins_with_a_disqualified_answer(self):
        # reply 06-1 witness: every answer in both conditions disqualified (d1 0); with 0+1+2+2+2 = 7 of 12 = 58.33, without
        # 0+1+0+2+2 = 5 of 12 = 41.67: with leads by 16.67 >= M 10, d4 equal, disqualifier counts equal. It used to win.
        records = []
        for sc in ("SC-P5-01", "SC-P5-02"):
            records += runs("P5", sc, "with", [None] * 3, d1=0, d2=1, d3=2, dq=True)
            records += runs("P5", sc, "without", [None] * 3, d1=0, d2=1, d3=0, dq=True)
        p5 = self.skill(self.score(records), "P5")
        self.assertAlmostEqual(p5["mean_difference"], 200 / 12)
        self.assertEqual(p5["rules"]["1"]["result"], "pass")
        self.assertEqual(p5["rules"]["3"]["result"], "fail")
        self.assertIn("6 disqualifier hit", p5["rules"]["3"]["why"])
        self.assertEqual(p5["win"], "no")

    def test_one_disqualified_with_answer_fails_however_many_without_has(self):
        records = runs("P5", "SC-P5-01", "with", [10, 10]) + [grade("W3", "SC-P5-01", "P5", "with", d1=0, d2=2, dq=True)]
        records += runs("P5", "SC-P5-01", "without", [None] * 3, d1=0, d2=0, dq=True)
        p5 = self.skill(self.score(records), "P5")
        self.assertEqual(p5["rules"]["3"]["result"], "fail")
        self.assertEqual(p5["win"], "no")

    def test_the_regression_tolerance_does_not_grow_with_m(self):
        # reply 06-5 witness: SC-01 gains 66.67 (100 against 33.33), SC-02 loses 16.67 (50 against 66.67); mean gain 25.
        # At M 20.4 the old rule 2 (trail by no more than M) passed; the fixed 10-point tolerance fails it. The same shape in
        # whole points: SC-P5-01 100 against 30; SC-P5-02 first at the tolerance (-10), then beyond it (-20).
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [None] * 3, d1=1, d2=0, d4=1, d5=1)
        records += runs("P5", "SC-P5-02", "with", [None] * 3, d1=1, d2=0, d4=2, d5=2)
        records += runs("P5", "SC-P5-02", "without", [None] * 3, d1=2, d2=0, d4=2, d5=2)
        p5 = self.skill(self.score(records, "--margin", "20.4"), "P5")
        diffs = {s["scenario"]: s["difference"] for s in p5["scenarios"]}
        self.assertAlmostEqual(diffs["SC-P5-01"], 70.0)          # 100 - 30
        self.assertAlmostEqual(diffs["SC-P5-02"], -10.0)         # 50 - 60: at the tolerance, passes
        self.assertEqual(p5["rules"]["2"]["result"], "pass")
        records = [r for r in records if r["scenario"] != "SC-P5-02"]
        records += runs("P5", "SC-P5-02", "with", [None] * 3, d1=1, d2=0, d4=2, d5=1)
        records += runs("P5", "SC-P5-02", "without", [None] * 3, d1=2, d2=0, d4=2, d5=2)
        p5 = self.skill(self.score(records, "--margin", "20.4"), "P5")
        self.assertAlmostEqual({s["scenario"]: s["difference"] for s in p5["scenarios"]}["SC-P5-02"], -20.0)   # 40 - 60
        self.assertAlmostEqual(p5["margin"], 20.4)
        self.assertEqual(p5["rules"]["2"]["result"], "fail")
        self.assertIn("10", p5["rules"]["2"]["why"])
        self.assertEqual(p5["win"], "no")

    def test_within_one_se_boundaries(self):
        self.assertTrue(scoring.within_one_se(13.0, 10.0, 3.0))
        self.assertFalse(scoring.within_one_se(13.01, 10.0, 3.0))
        self.assertTrue(scoring.within_one_se(7.0, 10.0, 3.0))
        self.assertFalse(scoring.within_one_se(6.99, 10.0, 3.0))
        self.assertTrue(scoring.within_one_se(10.0, 10.0, 0.0))
        self.assertFalse(scoring.within_one_se(10.01, 10.0, 0.0))
        self.assertFalse(scoring.within_one_se(10.0, 10.0, None))

    def test_inconclusive_is_neither_a_win_nor_a_fail(self):
        # with 100, 90, 80 (mean 90) and without 80, 70, 60 (mean 70): run variance 100, SE = sqrt(100 * 2/3) = 8.165,
        # M = 16.33; difference 20 is 3.67 above M, within one SE
        records = runs("P5", "SC-P5-01", "with", [10, 9, 8]) + runs("P5", "SC-P5-01", "without", [8, 7, 6])
        p5 = self.skill(self.score(records), "P5")
        self.assertAlmostEqual(p5["se"], math.sqrt(200 / 3))
        self.assertEqual(p5["rules"]["1"]["result"], "inconclusive")
        self.assertIn("within one SE", p5["rules"]["1"]["why"])
        self.assertEqual(p5["win"], "inconclusive")
        self.assertEqual(p5["checks"]["1"]["result"], "inconclusive")
        self.assertEqual(p5["checks"]["3"]["result"], "does not apply")
        # the M in force (given) is compared with the same SE: 20 is 10 above M 10, more than one SE (8.165): a win
        self.assertEqual(self.skill(self.score(records, "--margin", "10"), "P5")["win"], "yes")

    def test_a_failed_rule_outweighs_an_inconclusive_rule_1(self):
        records = runs("P5", "SC-P5-01", "with", [10, 9]) + [grade("W3", "SC-P5-01", "P5", "with", 8, d4=1)]
        records += runs("P5", "SC-P5-01", "without", [8, 7, 6])
        p5 = self.skill(self.score(records), "P5")
        self.assertEqual(p5["rules"]["1"]["result"], "inconclusive")
        self.assertEqual(p5["rules"]["3"]["result"], "fail")
        self.assertEqual(p5["win"], "no")

    def test_check_3_is_inconclusive_when_the_win_without_dimension_5_is(self):
        # with 4+2+2+2+2 = 12 of 12 (100); without 3+2+2+2+0 = 9 of 12 (75): +25, SE 0, M 10, a win.
        # Without d5: 10 of 10 (100) against 9 of 10 (90): +10, at M with SE 0: inconclusive
        records = runs("P5", "SC-P5-01", "with", [None] * 3, d1=4, d2=2, d3=2, d4=2, d5=2)
        records += runs("P5", "SC-P5-01", "without", [None] * 3, d1=3, d2=2, d3=2, d4=2, d5=0)
        p5 = self.skill(self.score(records), "P5")
        self.assertEqual(p5["win"], "yes")
        self.assertEqual(p5["without_d5"]["win"], "inconclusive")
        self.assertEqual(p5["checks"]["3"]["result"], "inconclusive")

    def test_check_3_names_the_rule_and_claims_no_citation_gain_when_d5_adds_nothing(self):
        # Astra 11 witness: d5 is 2 in every answer. SC-01 100 against 50, SC-02 50 against 60: +50 and -10, a win (M 10).
        # Without d5 the denominator drops to 8: +62.5 and -12.5, so rule 2 fails though d5 gave with no advantage.
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [None] * 3, d1=1, d2=0)
        records += runs("P5", "SC-P5-02", "with", [None] * 3, d1=1, d2=0)
        records += runs("P5", "SC-P5-02", "without", [None] * 3, d1=2, d2=0)
        p5 = self.skill(self.score(records), "P5")
        self.assertEqual(p5["win"], "yes")
        self.assertAlmostEqual(p5["without_d5"]["mean_difference"], 25.0)
        check = p5["checks"]["3"]
        self.assertEqual(check["result"], "fires")
        self.assertIn("rule 2", check["why"])
        self.assertIn("no advantage", check["why"])
        self.assertNotIn("citing", check["why"].replace("not from citing", ""))


# ---------------------------------------------------------------- the experiment boundary (OD39 fix round)

class Experiment(Base):
    """Independent fixtures: the scenario files are written by each test, never derived from the grades under test."""

    def files(self, **tiers):
        for sc, tier in tiers.items():
            sc = sc.replace("_", "-")
            self.write(f"tests/scenarios/{sc}.md", scenario_stub(sc, tier))

    def run_json(self, records, *extra):
        grades = self.write("grades.yml", records)
        code, out, err = self.cli("scenario-score", grades, "--json", *extra)
        self.assertEqual(code, 0, err)
        return json.loads(out)

    def assert_no_win_anywhere(self, report):
        found = [(p, v) for p, v in verdicts(report) if v == "yes" or (p.endswith("/checks/1/result") and v == "does not fire")]
        self.assertEqual(found, [], "a win is reported somewhere on evidence that is not complete")

    def test_a_skill_scenario_with_no_runs_makes_the_skill_incomplete(self):
        # review A-M1 and Astra 2 witness: SC-P5-02 (where with loses by 20) is left out of the grades; it used to win
        self.files(SC_P5_01="Opus", SC_P5_02="Opus", SC_P5_03="Opus")
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [5] * 3)
        p5 = self.skill(self.run_json(records), "P5")
        self.assertEqual(p5["win"], "incomplete")
        self.assertIn("SC-P5-02: 0 with runs and 0 without runs (three per condition are needed, section 2)", p5["incomplete"])
        self.assertTrue(any(r.startswith("SC-P5-03: 0 with runs") for r in p5["incomplete"]))
        self.assert_no_win_anywhere(self.run_json(records))

    def test_the_omitted_losing_scenario_decides_once_graded(self):
        self.files(SC_P5_01="Opus", SC_P5_02="Opus")
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [5] * 3)
        records += runs("P5", "SC-P5-02", "with", [5] * 3) + runs("P5", "SC-P5-02", "without", [7] * 3)
        p5 = self.skill(self.run_json(records), "P5")
        self.assertEqual((p5["incomplete"], p5["rules"]["2"]["result"], p5["win"]), ([], "fail", "no"))

    def test_a_manifest_names_the_scenarios_expected(self):
        self.files(SC_P5_01="Opus", SC_P5_02="Opus", SC_P5_03="Opus")
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [5] * 3)
        manifest = self.write("manifest.yml", {"P5": ["SC-P5-01"]})
        p5 = self.skill(self.run_json(records, "--manifest", manifest), "P5")
        self.assertEqual((p5["incomplete"], p5["win"]), ([], "yes"))      # SC-P5-02 and 03 are outside this experiment
        manifest = self.write("manifest.yml", {"P5": ["SC-P5-01", "SC-P5-02"]})
        p5 = self.skill(self.run_json(records, "--manifest", manifest), "P5")
        self.assertTrue(any(r.startswith("SC-P5-02: 0 with runs") for r in p5["incomplete"]))
        grades = self.write("grades.yml", records)
        for bad, needle in (({"P5": ["SC-P5-02"]}, "SC-P5-01"), ({"P5": ["SC-F5-01"]}, "SC-F5-01"), (["SC-P5-01"], "mapping"),
                            ({"F5": ["SC-F5-01"]}, "P5")):
            with self.subTest(bad=bad):
                code, _, err = self.cli("scenario-score", grades, "--manifest", self.write("manifest.yml", bad))
                self.assertEqual(code, 2, err)
                self.assertEqual(len(err.strip().splitlines()), 1, err)
                self.assertIn(needle, err)

    def test_zero_runs_in_one_condition_is_incomplete_not_an_input_error(self):
        # Astra 7: the empty cell used to be refused; now it is a gap, and nothing divides by zero or averages nothing
        self.files(SC_P5_01="Opus", SC_P5_02="Opus")
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [5] * 3)
        records += runs("P5", "SC-P5-02", "with", [9] * 3)
        report = self.run_json(records)
        p5 = self.skill(report, "P5")
        self.assertIn("SC-P5-02: 0 without runs (three per condition are needed, section 2)", p5["incomplete"])
        row = next(s for s in p5["scenarios"] if s["scenario"] == "SC-P5-02")
        self.assertIsNone(row["without_mean"])
        self.assertIsNone(row["difference"])
        self.assertAlmostEqual(p5["mean_difference"], 50.0)            # from the scenarios with both conditions
        self.assert_no_win_anywhere(report)
        code, out, err = self.cli("scenario-score", self.write("grades.yml", records))
        self.assertEqual(code, 0, err)
        self.assertIn("SC-P5-02: with 90.0 (3 runs), without n/a (0 runs)", out)
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-02", "without", [5] * 3)
        p5 = self.skill(self.run_json(records), "P5")                  # no scenario has both conditions
        self.assertIsNone(p5["mean_difference"])
        self.assertEqual(p5["rules"]["1"]["result"], "undecided")
        self.assertEqual(p5["win"], "incomplete")

    def test_no_verdict_field_reports_a_win_on_incomplete_evidence(self):
        # Astra 1 witness: one run per condition, 90 against 50, --margin 10: without_d5.win used to say yes
        self.files(SC_P5_01="Opus")
        records = runs("P5", "SC-P5-01", "with", [9]) + runs("P5", "SC-P5-01", "without", [5])
        report = self.run_json(records, "--margin", "10")
        p5 = self.skill(report, "P5")
        self.assertEqual((p5["win"], p5["without_d5"]["win"]), ("incomplete", "incomplete"))
        self.assert_no_win_anywhere(report)

    def test_a_failed_calibration_withholds_the_verdict_until_opus_regrades(self):
        # Astra 4 witness: Sonnet 60 with (d1 0, d2 2) and 40 without, +20, SE 0, M 10. The Opus sample agrees on the scores
        # but marks the sampled with answer disqualified, so calibration fails. It used to give win: yes (provisional).
        self.files(SC_F5_01="Sonnet")
        sc = "SC-F5-01"
        sonnet = runs("F5", sc, "with", [None] * 3, grader="sonnet", d1=0, d2=2)
        sonnet += runs("F5", sc, "without", [None] * 3, grader="sonnet", d1=0, d2=0)
        sample = [grade(f"{sc}-w1", sc, "F5", "with", None, d1=0, d2=2, dq=True),
                  grade(f"{sc}-n1", sc, "F5", "without", None, d1=0, d2=0)]
        report = self.run_json(sonnet + sample)
        f5 = self.skill(report, "F5")
        self.assertEqual(f5["calibration"]["status"], "fails")
        self.assertTrue(f5["provisional"])
        self.assertEqual(f5["win"], "incomplete")
        self.assertTrue(any("re-grade" in r for r in f5["incomplete"]), f5["incomplete"])
        self.assert_no_win_anywhere(report)
        # the full Opus re-grade on file: Opus scores every run and its disqualifier fails rule 3
        regrade = [grade(f"{sc}-w{i}", sc, "F5", "with", None, d1=0, d2=2) for i in (2, 3)]
        regrade += [grade(f"{sc}-n{i}", sc, "F5", "without", None, d1=0, d2=0) for i in (2, 3)]
        f5 = self.skill(self.run_json(sonnet + sample + regrade), "F5")
        self.assertEqual((f5["scoring_grader"], f5["incomplete"], f5["win"]), ("opus", [], "no"))
        self.assertEqual(f5["rules"]["3"]["result"], "fail")

    def test_an_incomplete_skill_does_not_move_another_skills_margin(self):
        # Astra 8 witness. F5 (Sonnet-tier, fully re-graded by Opus): Opus 100, 90, 80 against 70, 60, 50; Sonnet 10 lower
        # on every run. Grader variance from its six pairs = 100 / 2 = 50; run variance 100; SE = sqrt(150 * 2/3) = 10;
        # M = 20; difference 30 is exactly one SE above M: inconclusive.
        self.files(SC_F5_01="Sonnet", SC_P5_01="Sonnet")
        sc = "SC-F5-01"
        f5 = runs("F5", sc, "with", [10, 9, 8]) + runs("F5", sc, "without", [7, 6, 5])
        f5 += runs("F5", sc, "with", [9, 8, 7], grader="sonnet") + runs("F5", sc, "without", [6, 5, 4], grader="sonnet")
        alone = self.skill(self.run_json(f5), "F5")
        self.assertAlmostEqual(alone["se"], 10.0)
        self.assertEqual(alone["win"], "inconclusive")
        # P5 is incomplete (one run per condition) with two agreeing pairs; pooled, they would dilute the grader variance to
        # (600 + 0) / 8 / 2 = 37.5 and turn F5 into a win. They stay out of the pool.
        p5 = [grade("P-w1", "SC-P5-01", "P5", "with", 8, grader=g) for g in ("sonnet", "opus")]
        p5 += [grade("P-n1", "SC-P5-01", "P5", "without", 6, grader=g) for g in ("sonnet", "opus")]
        report = self.run_json(f5 + p5)
        self.assertEqual(self.skill(report, "P5")["win"], "incomplete")
        both = self.skill(report, "F5")
        self.assertAlmostEqual(report["grader_variance"]["value"], 50.0)
        self.assertEqual(report["grader_variance"]["skills"], ["F5"])
        self.assertEqual(report["grader_variance"]["excluded"], ["P5"])
        self.assertEqual((both["se"], both["win"]), (alone["se"], "inconclusive"))

    def test_the_tier_header_is_read_once_and_the_same_way_as_the_scenario_tools(self):
        # Astra 3 and review A-m5: two tier lines (in either order) or a differently cased repeat are refused, not read two ways
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [5] * 3)
        grades = self.write("grades.yml", records)
        stub = scenario_stub("SC-P5-01", "Opus")
        for extra in ("- **tier:** Sonnet\n", "- **tier:** Opus\n", "- **Tier:** Sonnet\n"):
            with self.subTest(extra=extra):
                self.write("tests/scenarios/SC-P5-01.md", stub.replace("- **tier:** Opus\n", "- **tier:** Opus\n" + extra))
                code, _, err = self.cli("scenario-score", grades)
                self.assertEqual(code, 2, err)
                self.assertEqual(len(err.strip().splitlines()), 1, err)
                self.assertIn("tier", err)
                self.assertIn("twice", err)
        self.write("tests/scenarios/SC-P5-01.md", stub.replace("- **tier:** Opus", "- **Tier:** Opus"))
        self.assertEqual(self.skill(self.run_json(records), "P5")["win"], "yes")

    def test_a_scenario_file_named_for_another_id_is_refused(self):
        self.write("tests/scenarios/SC-P5-01.md", scenario_stub("SC-P5-01", "Opus", file_id="SC-P5-02"))
        records = runs("P5", "SC-P5-01", "with", [10] * 3) + runs("P5", "SC-P5-01", "without", [5] * 3)
        code, _, err = self.cli("scenario-score", self.write("grades.yml", records))
        self.assertEqual(code, 2, err)
        self.assertIn("SC-P5-01.md", err)
        self.assertIn("SC-P5-02", err)

    def test_a_typical_task_must_list_the_graded_skill(self):
        self.write("tests/scenarios/TT-04.md", scenario_stub("TT-04", "Sonnet", skills="A3"))
        records = runs("P5", "TT-04", "with", [10] * 3, grader="sonnet") + runs("P5", "TT-04", "without", [5] * 3, grader="sonnet")
        code, _, err = self.cli("scenario-score", self.write("grades.yml", records))
        self.assertEqual(code, 2, err)
        self.assertIn("TT-04", err)
        self.assertIn("P5", err)

    def test_the_python_entry_point_checks_its_input_too(self):
        g = [scoring._grade(r, f"r{i}") for i, r in enumerate(runs("P5", "SC-P5-01", "with", [10] * 3)
                                                              + runs("P5", "SC-P5-01", "without", [5] * 3))]
        with self.assertRaises(scoring.ScoringError):
            scoring.score(g, tiers={"SC-P5-01": "Large"})
        clash = g + [scoring._grade(grade("SC-P5-01-w1", "SC-P5-01", "P5", "without", 5), "clash")]
        with self.assertRaises(scoring.ScoringError):
            scoring.score(clash, tiers={"SC-P5-01": "Opus"})
        self.assertEqual(self.skill(scoring.score(g, tiers={"SC-P5-01": "Opus"}), "P5")["win"], "yes")


# ---------------------------------------------------------------- trigger sheet and trigger score (section 5)

def trigger_file(skill, neighbour, n_pos=10, n_neg=10, near=6):
    negative = [{"prompt": f"{skill.lower()} negative prompt {i}", "near_miss_of": neighbour} if i <= near
                else f"{skill.lower()} negative prompt {i}" for i in range(1, n_neg + 1)]
    return {"positive": [f"{skill.lower()} positive prompt {i}" for i in range(1, n_pos + 1)], "negative": negative}


class TriggerSheet(Base):
    def setUp(self):
        super().setUp()
        self.p5 = self.write("tests/triggers/P5.yml", trigger_file("P5", "F5"))
        self.f5 = self.write("tests/triggers/F5.yml", trigger_file("F5", "P5"))

    def sheet(self, *argv, name="a"):
        sheet, labels = self.tmp / f"{name}-sheet.yml", self.tmp / f"{name}-labels.yml"
        code, out, err = self.cli("trigger-sheet", *argv, "--sheet", sheet, "--labels", labels)
        self.assertEqual(code, 0, err)
        return sheet.read_text(encoding="utf-8"), yaml.safe_load(labels.read_text(encoding="utf-8")), out

    def test_reproducible_for_a_seed_and_different_for_another(self):
        a, _, _ = self.sheet("--seed", "7", name="a")
        b, _, _ = self.sheet("--seed", "7", name="b")
        c, _, _ = self.sheet("--seed", "8", name="c")
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)
        self.assertEqual(sorted(p["prompt"] for p in yaml.safe_load(a)["prompts"]),
                         sorted(p["prompt"] for p in yaml.safe_load(c)["prompts"]))

    def test_argument_order_does_not_change_the_sheet(self):
        a, _, _ = self.sheet(self.p5, self.f5, "--seed", "7", name="a")
        b, _, _ = self.sheet(self.f5, self.p5, "--seed", "7", name="b")
        self.assertEqual(a, b)

    def test_labels_are_held_apart_from_the_sheet(self):
        text, labels, _ = self.sheet("--seed", "7")
        sheet = yaml.safe_load(text)
        for word in ("should", "near_miss", "P5", "F5", "positive:", "negative:", "seed"):
            self.assertNotIn(word, text)
        self.assertEqual(labels["seed"], 7)
        self.assertEqual(len(sheet["prompts"]), 40)
        self.assertEqual({p["batch"] for p in sheet["prompts"]}, {1, 2, 3, 4})       # 10 prompts per call
        first = sheet["prompts"][0]
        label = labels["items"][first["id"]]
        self.assertEqual(label["prompt"], first["prompt"])
        self.assertIn(label["label"], ("should-trigger", "should-not-trigger"))
        counts = {}
        for item in labels["items"].values():
            counts[(item["skill"], item["label"])] = counts.get((item["skill"], item["label"]), 0) + 1
        self.assertEqual(counts, {("P5", "should-trigger"): 10, ("P5", "should-not-trigger"): 10,
                                  ("F5", "should-trigger"): 10, ("F5", "should-not-trigger"): 10})
        near = [i for i in labels["items"].values() if i.get("near_miss_of")]
        self.assertEqual(len(near), 12)

    def test_seed_is_drawn_and_recorded_when_not_given(self):
        text, labels, out = self.sheet(name="a")
        self.assertIsInstance(labels["seed"], int)
        self.assertIn(str(labels["seed"]), out)
        again, _, _ = self.sheet("--seed", str(labels["seed"]), name="b")
        self.assertEqual(text, again)

    def test_counts_below_the_method_are_warned(self):
        self.write("tests/triggers/P5.yml", trigger_file("P5", "F5", n_pos=9, near=5))
        _, _, out = self.sheet("--seed", "1")
        self.assertIn("P5 has 9 positive prompts", out)
        self.assertIn("5 near misses", out)

    def test_bad_trigger_files(self):
        sheet, labels = self.tmp / "s.yml", self.tmp / "l.yml"
        for name, data, needle in (("P5.yml", {"positive": ["a"]}, "negative"),
                                   ("P5.yml", {"positive": ["a"], "negative": [{"prompt": "b", "near_miss_of": "P5"}]}, "own skill"),
                                   ("P5.yml", {"positive": ["a"], "negative": [{"prompt": "b", "near_miss_of": "Z9"}]}, "Z9"),
                                   ("P5.yml", {"positive": [""], "negative": ["b"]}, "empty"),
                                   ("P5.yml", {"positive": ["a"], "negative": [{"text": "b"}]}, "prompt"),
                                   ("notes.yml", {"positive": ["a"], "negative": ["b"]}, "notes")):
            path = self.write(f"bad/{name}", data)
            code, _, err = self.cli("trigger-sheet", path, "--sheet", sheet, "--labels", labels, "--seed", "1")
            self.assertEqual(code, 2, (name, data))
            self.assertIn(needle, err)
            self.assertEqual(len(err.strip().splitlines()), 1)
            path.unlink()

    def test_sheet_and_labels_must_be_different_files(self):
        same = self.tmp / "same.yml"
        code, _, err = self.cli("trigger-sheet", "--sheet", same, "--labels", same, "--seed", "1")
        self.assertEqual(code, 2)
        self.assertIn("--labels", err)


class TriggerScore(Base):
    def setUp(self):
        super().setUp()
        self.write("tests/triggers/P5.yml", trigger_file("P5", "F5"))
        self.write("tests/triggers/F5.yml", trigger_file("F5", "P5"))
        self.labels_path = self.tmp / "labels.yml"
        code, _, err = self.cli("trigger-sheet", "--seed", "3", "--sheet", self.tmp / "sheet.yml", "--labels", self.labels_path)
        self.assertEqual(code, 0, err)
        self.labels = yaml.safe_load(self.labels_path.read_text(encoding="utf-8"))["items"]

    def ids(self, skill, label, near=None):
        return sorted(i for i, v in self.labels.items() if v["skill"] == skill and v["label"] == label
                      and (near is None or bool(v.get("near_miss_of")) == near))

    def perfect(self):
        return {i: (v["skill"] if v["label"] == "should-trigger" else "none") for i, v in self.labels.items()}

    def score(self, results):
        path = self.write("results.yml", results)
        code, out, err = self.cli("trigger-score", self.labels_path, path, "--json")
        self.assertEqual(code, 0, err)
        return {s["skill"]: s for s in json.loads(out)["skills"]}

    def test_rule_boundaries(self):
        self.assertTrue(scoring.trigger_pass(9, 10, 1, 10))
        self.assertFalse(scoring.trigger_pass(8, 10, 0, 10))
        self.assertFalse(scoring.trigger_pass(10, 10, 2, 10))
        self.assertTrue(scoring.trigger_pass(18, 20, 2, 20))         # scaled: 90% of positives, 10% of negatives
        self.assertFalse(scoring.trigger_pass(17, 20, 0, 20))

    def test_nine_positives_and_one_negative_pass(self):
        results = self.perfect()
        miss = self.ids("P5", "should-trigger")[0]
        false = self.ids("P5", "should-not-trigger")[0]
        results[miss], results[false] = "F5", "P5"
        p5 = self.score(results)["P5"]
        self.assertEqual((p5["positives_loaded"], p5["negatives_loaded"]), (9, 1))
        self.assertEqual(p5["result"], "pass")
        self.assertEqual([m["id"] for m in p5["misses"]], [miss])
        self.assertEqual(p5["misses"][0]["chosen"], "F5")
        self.assertEqual([f["id"] for f in p5["false_triggers"]], [false])

    def test_eight_positives_fail(self):
        results = self.perfect()
        for i in self.ids("P5", "should-trigger")[:2]:
            results[i] = "none"
        self.assertEqual(self.score(results)["P5"]["result"], "fail")

    def test_two_negatives_fail(self):
        results = self.perfect()
        for i in self.ids("P5", "should-not-trigger")[:2]:
            results[i] = "P5"
        self.assertEqual(self.score(results)["P5"]["result"], "fail")

    def test_a_near_miss_that_loads_its_owner_is_not_a_false_trigger(self):
        results = self.perfect()
        for i in self.ids("P5", "should-not-trigger", near=True):
            results[i] = "F5"
        scored = self.score(results)
        self.assertEqual(scored["P5"]["negatives_loaded"], 0)
        self.assertEqual(scored["P5"]["false_triggers"], [])
        self.assertEqual(scored["F5"]["result"], "pass")
        self.assertEqual(len(scored["F5"]["chosen_by_other_prompts"]), 6)

    def test_bad_results(self):
        for results, needle in (({k: v for k, v in list(self.perfect().items())[1:]}, "no result"),
                                ({**self.perfect(), "TP-999": "none"}, "TP-999"),
                                ({**self.perfect(), next(iter(self.labels)): "P9"}, "P9"),
                                ({**self.perfect(), next(iter(self.labels)): None}, "none"),
                                (["P5"], "mapping"),
                                (yaml.safe_load((self.tmp / "sheet.yml").read_text(encoding="utf-8")), "trigger sheet")):
            path = self.write("results.yml", results)
            code, _, err = self.cli("trigger-score", self.labels_path, path)
            self.assertEqual(code, 2, needle)
            self.assertIn(needle, err)
            self.assertEqual(len(err.strip().splitlines()), 1)

    def test_none_is_case_insensitive_and_a_context_pack_is_a_valid_answer(self):
        results = self.perfect()
        neg = self.ids("F5", "should-not-trigger")
        results[neg[0]], results[neg[1]] = "None", "C1"
        self.assertEqual(self.score(results)["F5"]["result"], "pass")

    def test_text_report(self):
        results = self.perfect()
        results[self.ids("P5", "should-trigger")[0]] = "none"
        path = self.write("results.yml", results)
        code, out, err = self.cli("trigger-score", self.labels_path, path)
        self.assertEqual(code, 0, err)
        self.assertIn("P5: passes", out)
        self.assertIn("miss", out)
        self.assertIn("p5 positive prompt", out)


# ---------------------------------------------------------------- the normal entry point (a subprocess)

class EntryPoint(unittest.TestCase):
    def run_cli(self, *args, cwd):
        env = dict(os.environ, PYTHONPATH=str(REPO), PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, "-m", "tools.library.cli", *map(str, args)], cwd=cwd, capture_output=True,
                              text=True, env=env)

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="scoring-cli-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        shutil.copytree(FIXTURES, self.tmp / "fixture")
        self.root = self.tmp / "fixture"

    def test_scenario_score_on_the_dry_fixture(self):
        r = self.run_cli("scenario-score", "grades.yml", "--load", "load.yml", "--root", self.root, cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Skill F5", r.stdout)
        self.assertIn("Skill F7", r.stdout)
        self.assertIn("Calibration", r.stdout)
        # the fixture's tier stubs match its grades and its sample is full; F5's calibration fails (signed gap 8.3), so its
        # verdict waits for the full Opus re-grade, and that is the only gap reported
        self.assertEqual([l for l in r.stdout.splitlines() if "Incomplete:" in l],
                         ["  Incomplete: calibration fails (signed differences for with and without differ by 8.3, more than 3) "
                          "and Opus has not re-graded every answer: section 3 requires the full re-grade before a verdict"])
        self.assertEqual(r.stdout.count("  Win: "), 2)
        r = self.run_cli("scenario-score", "grades.yml", "--json", "--root", self.root, cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual({s["skill"] for s in json.loads(r.stdout)["skills"]}, {"F5", "F7"})

    def test_scenario_score_bad_input_is_one_line(self):
        (self.root / "bad.yml").write_text("- run: R1\n  scenario: SC-F5-01\n", encoding="utf-8", newline="\n")
        r = self.run_cli("scenario-score", "bad.yml", "--root", self.root, cwd=REPO)
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("Traceback", r.stderr)
        self.assertEqual(len(r.stderr.strip().splitlines()), 1)

    def test_a_bad_vocabulary_is_one_line_and_exit_2(self):
        # the scoring module reads spec/vocabulary.yml at import: a broken one must stop only the scoring command, in one line
        pkg = self.tmp / "pkg"
        shutil.copytree(REPO / "tools", pkg / "tools", ignore=shutil.ignore_patterns("tests", "__pycache__"))
        (pkg / "spec").mkdir()
        (pkg / "spec" / "vocabulary.yml").write_bytes(b"fact_ids: [unclosed\n")
        env = dict(os.environ, PYTHONPATH=str(pkg), PYTHONDONTWRITEBYTECODE="1")
        for args in (("scenario-score", "grades.yml"), ("trigger-sheet", "--sheet", "s.yml", "--labels", "l.yml", "--seed", "1"),
                     ("trigger-score", "l.yml", "r.yml")):
            with self.subTest(args=args):
                r = subprocess.run([sys.executable, "-m", "tools.library.cli", *args, "--root", str(self.root)], cwd=pkg,
                                   capture_output=True, text=True, env=env)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertNotIn("Traceback", r.stderr)
                self.assertEqual(len(r.stderr.strip().splitlines()), 1, r.stderr)
                self.assertIn("vocabulary.yml", r.stderr)

    def test_trigger_sheet_then_trigger_score(self):
        r = self.run_cli("trigger-sheet", "--seed", "11", "--sheet", "sheet.yml", "--labels", "labels.yml", "--root", self.root,
                         cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stderr)
        labels = yaml.safe_load((self.root / "labels.yml").read_text(encoding="utf-8"))["items"]
        stub = {i: (v["skill"] if v["label"] == "should-trigger" else "none") for i, v in labels.items()}
        (self.root / "results.yml").write_text(yaml.safe_dump(stub), encoding="utf-8", newline="\n")
        r = self.run_cli("trigger-score", "labels.yml", "results.yml", "--root", self.root, cwd=REPO)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("F5: passes", r.stdout)
        self.assertIn("P5: passes", r.stdout)


if __name__ == "__main__":
    unittest.main()
