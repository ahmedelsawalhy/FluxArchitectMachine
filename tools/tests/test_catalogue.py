"""The decision catalogue parser, on the real spec/decision-catalogue.md and on small hand-built tables."""
import re
import unittest
from collections import Counter

import yaml

from tools.library import patterns
from tools.library.catalogue import ParseError, load_catalogue, parse_catalogue
from tools.tests.helpers import REPO

SKILL_ID = re.compile(r"^(F[1-7]|P[1-6]|A[1-9]|X1|S[1-6])$")

MINI = """# Decision catalogue

The catalogue holds **3 decisions** owned by the 2 skills: Foundations 2, Azure 1.

## Foundations

| ID | Decision | Key inputs | Feeds | Residency depends on |
|---|---|---|---|---|
| D-F1-01 | Choose the scope | Sponsor brief, S2 requirements | S1, S3, F5 | - |
| D-F1-02 | Choose the measures | D-F1-01, D-F5-02 risks and D-F1-01 again | Every design skill, F2 | Rule: per country |

## Azure

| ID | Decision | Key inputs | Feeds | Residency depends on |
|---|---|---|---|---|
| D-A1-01 | Choose the landing zone | Client estate, D-F3-01 | A7 | Regions |

## Cross-skill handoffs

| From | Record | To | Why it matters |
|---|---|---|---|
| S2 | D-S2-01, D-S2-03 | S3, P1, F1 | not a decision row |
"""


class RealCatalogue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = load_catalogue(REPO)

    def test_holds_131_decisions_as_the_prose_says(self):
        self.assertEqual(len(self.cat.decisions), 131)
        self.assertEqual(self.cat.declared_total, 131)

    def test_new_decisions_start_with_choose_and_are_owned_once(self):
        new = {"D-F4-04": "F4", "D-F7-06": "F7", "D-P2-08": "P2", "D-P2-09": "P2", "D-P4-05": "P4", "D-P5-07": "P5", "D-P6-06": "P6"}
        for did, skill in new.items():
            self.assertIn(did, self.cat.decisions)
            d = self.cat.decisions[did]
            self.assertEqual(d.skill, skill, did)
            self.assertTrue(d.text.startswith("Choose "), did)
        self.assertEqual(len([d for d in self.cat.decisions.values() if d.id in new]), 7)

    def test_section_counts_match_the_prose(self):
        counts = Counter(d.section for d in self.cat.decisions.values())
        self.assertEqual(dict(counts), {"Foundations": 29, "Power Platform": 38, "Azure": 39, "Cross-cutting": 5, "Delivery": 20})
        self.assertEqual(self.cat.declared_by_section, dict(counts))

    def test_every_id_matches_the_pattern_and_its_owner_is_the_id_prefix(self):
        for d in self.cat.decisions.values():
            self.assertRegex(d.id, r"^D-(F[1-7]|P[1-6]|A[1-9]|X1|S[1-6])-[0-9]{2}$")
            self.assertEqual(d.id.split("-")[1], d.skill)

    def test_all_29_skills_own_at_least_one_decision(self):
        self.assertEqual(len({d.skill for d in self.cat.decisions.values()}), 29)

    def test_every_decision_has_text_and_a_line(self):
        for d in self.cat.decisions.values():
            self.assertTrue(d.text.startswith("Choose"), d.id)
            self.assertGreater(d.line, 0)

    def test_key_inputs_are_decision_ids_that_exist(self):
        for d in self.cat.decisions.values():
            for k in d.key_inputs:
                self.assertIn(k, self.cat.decisions, f"{d.id} reads unknown {k}")
        self.assertIn("D-F2-05", self.cat.decisions["D-F1-04"].key_inputs)

    def test_known_row_is_parsed_in_full(self):
        d = self.cat.decisions["D-A3-02"]
        self.assertEqual(d.skill, "A3")
        # M2b.0 (OD29): volume and peak figures come from the workload record (D-S2-01) with D-P2-06 for Dataverse throttling;
        # D-F4-01 is read for performance targets only, never for a volume
        self.assertEqual(d.key_inputs, ("D-A3-01", "D-F3-02", "D-A1-03", "D-S2-01", "D-P2-06", "D-F4-01"))
        self.assertIn("D-F4-01 for performance targets only", d.key_inputs_text)
        self.assertEqual(d.feeds, ("P4", "A7", "X1"))
        self.assertIn("Power Automate, Logic Apps", d.text)
        self.assertTrue(d.residency.startswith("Where each service"))
        # D-F4-01 is read by D-A3-03 for availability and recovery targets only, never for volume
        self.assertEqual(self.cat.decisions["D-A3-03"].key_inputs, ("D-A3-01", "D-S2-01", "D-P2-06", "D-F4-01"))
        self.assertIn("D-F4-01 for availability and recovery targets only", self.cat.decisions["D-A3-03"].key_inputs_text)

    def test_feeds_are_skill_ids(self):
        for d in self.cat.decisions.values():
            for f in d.feeds:
                self.assertRegex(f, SKILL_ID)


class SkillIdPattern(unittest.TestCase):
    def test_the_vocabulary_pattern_matches_exactly_the_listed_skills(self):
        vocab = yaml.safe_load((REPO / "spec" / "vocabulary.yml").read_text(encoding="utf-8"))
        listed = {s["id"] for s in vocab["skills"]}
        candidates = listed | {p["id"] for p in vocab["context_packs"]} | {"F0", "F8", "P7", "A0", "X2", "S7", "C1", "C2"}
        matched = {c for c in candidates if re.fullmatch(patterns.SKILL_ID, c)}
        self.assertEqual(matched, listed)
        self.assertEqual(len(listed), 29)


class MiniCatalogue(unittest.TestCase):
    def test_parses_rows_sections_and_ignores_other_tables(self):
        cat = parse_catalogue(MINI)
        self.assertEqual(list(cat.decisions), ["D-F1-01", "D-F1-02", "D-A1-01"])
        d = cat.decisions["D-F1-02"]
        self.assertEqual(d.section, "Foundations")
        self.assertEqual(d.key_inputs, ("D-F1-01", "D-F5-02"))  # in order, without repeats
        self.assertEqual(d.feeds, ("F2",))
        self.assertEqual(d.feeds_text, "Every design skill, F2")
        self.assertEqual(cat.decisions["D-A1-01"].section, "Azure")
        self.assertEqual(cat.decisions["D-F1-01"].key_inputs, ())
        self.assertEqual(cat.declared_total, 3)

    def test_line_numbers_are_one_based_file_lines(self):
        cat = parse_catalogue(MINI)
        lines = MINI.split("\n")
        for d in cat.decisions.values():
            self.assertTrue(lines[d.line - 1].startswith(f"| {d.id} |"))

    def test_duplicate_id_is_refused(self):
        with self.assertRaises(ParseError) as cm:
            parse_catalogue(MINI.replace("| D-A1-01 |", "| D-F1-01 |"))
        self.assertIn("twice", str(cm.exception))

    def test_malformed_id_is_refused(self):
        with self.assertRaises(ParseError):
            parse_catalogue(MINI.replace("| D-A1-01 |", "| D-Z9-01 |"))

    def test_short_row_is_refused(self):
        with self.assertRaises(ParseError):
            parse_catalogue(MINI.replace("| D-A1-01 | Choose the landing zone | Client estate, D-F3-01 | A7 | Regions |", "| D-A1-01 | Choose the landing zone |"))

    def test_no_decision_table_is_refused(self):
        with self.assertRaises(ParseError):
            parse_catalogue("# Nothing here\n")

    def test_missing_file_is_a_parse_error(self):
        with self.assertRaises(ParseError):
            load_catalogue(REPO / "does-not-exist")


if __name__ == "__main__":
    unittest.main()
