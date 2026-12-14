"""Likelihood assessments on unknown residency facets (OD26 item 5): the field's shape, where it may appear, how the baseline reports it."""
import unittest
from datetime import date

from tools.library import baseline
from tools.library.lint import run
from tools.tests.helpers import SkeletonCase
from tools.tests.test_baseline import RESIDENCY, ITEMS, BaselineCase

TODAY = date(2026, 12, 12)
LOGGED = '      logged: {value: unknown, note: "Open question: where are logs held?"}\n'


def with_likelihood(text: str, likelihood: str, facet_line: str = LOGGED) -> str:
    assert facet_line in text
    return text.replace(facet_line, facet_line.rstrip("}\n") + ", likelihood: " + likelihood + "}\n", 1)


GOOD = "{outcome: leaves-the-country, level: high, basis: \"The page says logs go to a central cluster outside the region (F-AZ-010).\", judgement: true}"
NONE_ = "{level: none, basis: no evidence either way, judgement: true}"


REVIEW_KEY_COUNT = "no review key (verified before review keys"


def l18(report):
    """L18 findings, without the counted warning about verified records that carry no review key (not a likelihood rule)."""
    return [f for f in report.findings if f.rule == "L18" and REVIEW_KEY_COUNT not in f.message]


class Shape(SkeletonCase):
    def lint(self, likelihood: str, facet_line: str = LOGGED):
        self.put("facts/az.yml", with_likelihood(RESIDENCY.replace("STATUS", "verified"), likelihood, facet_line))
        return l18(run(self.src, release=False, today=TODAY, only={"L18"}))

    def test_a_complete_assessment_on_an_unknown_facet_is_valid(self):
        self.assertEqual(self.lint(GOOD), [])

    def test_none_with_a_basis_and_no_outcome_is_valid(self):
        self.assertEqual(self.lint(NONE_), [])

    def test_the_basis_must_not_be_empty_or_missing(self):
        self.assertTrue(self.lint(GOOD.replace('basis: "The page says logs go to a central cluster outside the region (F-AZ-010)."', 'basis: ""')))
        self.assertTrue(self.lint("{outcome: in-country, level: low, judgement: true}"))

    def test_judgement_must_be_true(self):
        self.assertTrue(self.lint(GOOD.replace("judgement: true", "judgement: false")))
        self.assertTrue(self.lint(GOOD.replace(", judgement: true", "")))

    def test_level_and_outcome_take_only_the_vocabulary_values(self):
        self.assertTrue(self.lint(GOOD.replace("level: high", "level: certain")))
        self.assertTrue(self.lint(GOOD.replace("leaves-the-country", "outside")))

    def test_mixed_is_an_outcome(self):
        self.assertEqual(self.lint(GOOD.replace("leaves-the-country", "mixed")), [])

    def test_a_level_above_none_needs_an_outcome_and_none_must_not_carry_one(self):
        self.assertTrue(self.lint(GOOD.replace("outcome: leaves-the-country, ", "")))
        self.assertTrue(self.lint("{outcome: in-country, level: none, basis: no evidence either way, judgement: true}"))

    def test_an_unknown_key_is_refused(self):
        self.assertTrue(self.lint(GOOD.replace("judgement: true", "judgement: true, verified: true")))

    def test_a_facet_with_a_value_cannot_carry_a_likelihood(self):
        line = "      stored: {value: in-country, note: Held in the namespace region.}\n"
        found = self.lint(GOOD, line)
        self.assertTrue(found and all(f.severity == "error" for f in found), found)

    def test_a_basis_above_none_must_cite_a_register_record_or_the_page(self):
        found = self.lint(GOOD.replace('The page says logs go to a central cluster outside the region (F-AZ-010).', 'It seems likely.'))
        self.assertTrue(any("basis" in f.message for f in found), found)
        self.assertEqual(self.lint(GOOD.replace('The page says logs go to a central cluster outside the region (F-AZ-010).', 'The record excerpt names the region only.')), [])


class Baseline(BaselineCase):
    def put_likelihood(self, likelihood: str):
        self.put("facts/az.yml", with_likelihood(RESIDENCY.replace("STATUS", "verified"), likelihood))

    def test_a_likelihood_never_fills_a_verified_cell(self):
        self.put_likelihood(GOOD)
        row = self.rows()["B-01"]
        self.assertEqual(row[8], "unknown")                              # UAE logged stays unknown
        text = baseline.build(self.src)
        self.assertIn("- UAE: 2 of 10 facet cells have a verified value; 8 are unknown.", text)

    def test_the_likelihoods_are_reported_in_their_own_section(self):
        self.put_likelihood(GOOD)
        text = baseline.build(self.src)
        self.assertIn("## Likelihood assessments (unconfirmed, judgement only)", text)
        self.assertIn("unconfirmed, likelihood only", text)
        self.assertIn("- UAE: 1 of 8 unknown facet cells carry a likelihood assessment above none (high 1, medium 0, low 0).", text)
        self.assertIn("F-AZ-010 leaves-the-country (high)", text)

    def test_none_is_counted_as_no_assessment(self):
        self.put_likelihood(NONE_)
        text = baseline.build(self.src)
        self.assertIn("- UAE: 0 of 8 unknown facet cells carry a likelihood assessment above none (high 0, medium 0, low 0).", text)
        self.assertNotIn("leaves-the-country (high)", text)

    def test_no_assessments_still_states_zero(self):
        text = baseline.build(self.src)
        self.assertIn("## Likelihood assessments (unconfirmed, judgement only)", text)
        self.assertIn("- UAE: 0 of 8 unknown facet cells carry a likelihood assessment above none (high 0, medium 0, low 0).", text)

    def test_an_unverified_record_is_not_reported(self):
        self.put("facts/az.yml", with_likelihood(RESIDENCY.replace("STATUS", "unverified"), GOOD))
        self.assertNotIn("leaves-the-country (high)", baseline.build(self.src))


if __name__ == "__main__":
    unittest.main()
