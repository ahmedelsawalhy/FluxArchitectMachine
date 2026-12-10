"""The S3 flow parser, on the real spec/s3-flow.md and on small hand-built flows."""
import re
import unittest
import warnings

from tools.library.catalogue import load_catalogue, parse_catalogue
from tools.library.s3flow import ParseError, load_s3flow, parse_s3flow
from tools.tests.helpers import REPO

FLOW = """# S3 flow

## Steps

Entry to S3: a requirements record from S2 (D-S2-01, D-S2-03) or, failing that, the brief. These two are
the only entry records.

| # | Step | Owning skill: decisions | Entry condition |
|---|---|---|---|
| 1 | Framing | F1: D-F1-01, D-F1-02; S3: D-S3-01 | Requirements record |
| 2 | Platform | P1: D-P1-01 to D-P1-03 (reads C1, C2); F2: D-F2-01 | Step 1 records |
| 3 | Network | A1: D-A1-01 | - |

A row is one sub-agent. Outside the table: D-S3-02 (loop-back) can be taken at any step, and F7 takes D-F7-03 whenever
a loop-back needs an exception; D-S2-02, D-F3-04 and the S1, S4 and S6 decisions belong to other phases. Needs in the
catalogue have no step.

### Step order rule
"""


def mini_catalogue():
    ids = ["D-F1-01", "D-F1-02", "D-S3-01", "D-P1-01", "D-P1-02", "D-P1-03", "D-F2-01", "D-A1-01", "D-S3-02", "D-F7-03",
           "D-S2-01", "D-S2-02", "D-S2-03", "D-F3-04", "D-S1-01", "D-S4-01", "D-S6-01", "D-S6-02"]
    rows = "\n".join(f"| {i} | x | - | - | - |" for i in ids)
    return parse_catalogue("## Foundations\n\n| ID | Decision | Key inputs | Feeds | Residency depends on |\n|---|---|---|---|---|\n" + rows + "\n")


class RealFlow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.flow = load_s3flow(REPO)
        cls.cat = load_catalogue(REPO)

    def test_sixteen_rows_in_file_order(self):
        self.assertEqual([s.label for s in self.flow.steps],
                         ["1a", "1b", "1c", "1d", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12", "13"])
        self.assertEqual([s.index for s in self.flow.steps], list(range(16)))

    def test_ranges_are_expanded_and_order_inside_a_row_is_kept(self):
        step2 = self.flow.steps[4]
        self.assertEqual(step2.decisions[:8], ("D-P1-01", "D-P1-02", "D-P1-03", "D-P1-04", "D-P1-05", "D-P1-06", "D-P1-07", "D-F2-01"))
        step1b = self.flow.steps[1]
        self.assertEqual(step1b.decisions, ("D-F6-01", "D-F6-02", "D-F6-03", "D-F7-06", "D-F7-01", "D-F7-05", "D-F7-02"))  # not numeric order
        self.assertEqual([g.skill for g in step2.groups], ["P1", "F2"])

    def test_position_is_row_index_and_place_in_row(self):
        self.assertEqual(self.flow.position("D-F1-01"), (0, 0))
        self.assertEqual(self.flow.position("D-F7-02"), (1, 6))
        self.assertEqual(self.flow.position("D-P1-06"), (4, 5))
        self.assertEqual(self.flow.position("D-F1-04"), (14, 4))
        self.assertLess(self.flow.position("D-F7-05"), self.flow.position("D-F7-02"))
        self.assertIsNone(self.flow.position("D-S1-01"))
        self.assertIsNone(self.flow.position("D-S2-01"))

    def test_split_decisions_keep_their_order_in_the_flow(self):
        pos = self.flow.position
        self.assertLess(pos("D-P2-08"), pos("D-P2-09"))
        self.assertLess(pos("D-P2-09"), pos("D-P2-05"))
        self.assertLess(pos("D-P4-05"), pos("D-P4-03"))
        self.assertGreater(pos("D-P5-07"), pos("D-P5-05"))
        self.assertLess(pos("D-P6-02"), pos("D-P6-06"))
        self.assertLess(pos("D-P6-06"), pos("D-P6-03"))
        self.assertLess(pos("D-F4-03"), pos("D-F4-04"))
        self.assertLess(pos("D-F4-04"), pos("D-S3-04"))

    def test_entry_records_are_the_two_s2_records(self):
        self.assertEqual(self.flow.entry, ("D-S2-01", "D-S2-03"))

    def test_outside_list(self):
        self.assertEqual(self.flow.outside_ids, ("D-S3-02", "D-S2-02", "D-F3-04"))
        self.assertEqual(self.flow.outside_skills, ("S1", "S4", "S5", "S6"))
        self.assertEqual(self.flow.loopback_takes, ("D-F7-03",))
        self.assertIsNotNone(self.flow.position("D-F7-03"))  # it also has its row (step 13)

    def test_every_decision_in_the_catalogue_is_placed_exactly_once(self):
        placed = self.flow.placements(self.cat)
        self.assertEqual(set(placed), set(self.cat.decisions))
        bad = {d: p for d, p in placed.items() if len(p) != 1}
        self.assertEqual(bad, {})

    def test_every_row_decision_is_in_the_catalogue_and_under_its_owner(self):
        for step in self.flow.steps:
            for g in step.groups:
                for d in g.decisions:
                    self.assertIn(d, self.cat.decisions)
                    self.assertEqual(self.cat.decisions[d].skill, g.skill, d)

    def test_row_and_outside_and_entry_account_for_all_131(self):
        in_rows = sum(len(s.decisions) for s in self.flow.steps)
        outside = [d for d, p in self.flow.placements(self.cat).items() if p == ["outside"]]
        entry = [d for d, p in self.flow.placements(self.cat).items() if p == ["entry"]]
        self.assertEqual((in_rows, len(entry), len(outside)), (113, 2, 16))
        self.assertEqual(in_rows + len(entry) + len(outside), len(self.cat.decisions))

    def run_table(self):
        """Per step: (label, decisions, records handed in, load, handed in tokens), by the rule of spec/budget.md section 3: 1,350
        + 420 per decision, 300 per distinct earlier record the row's key inputs name (plus the baseline records), at most 10;
        steps 12 and 13 count at the cap."""
        baseline = ("D-F5-01", "D-F7-01", "D-F7-02", "D-F2-03")
        rows = []
        for step in self.flow.steps:
            records = {k for d in step.decisions for k in self.cat.decisions[d].key_inputs
                       if self.flow.is_entry(k) or ((p := self.flow.position(k)) is not None and p[0] < step.index)}
            records |= {b for b in baseline if (p := self.flow.position(b)) is not None and p[0] < step.index}
            counted = 10 if step.label in ("12", "13") else min(len(records), 10)
            rows.append((step.label, len(step.decisions), counted, 1350 + 420 * len(step.decisions), 300 * counted))
        return rows

    def test_budget_section_3_table_matches_the_flow_and_the_catalogue(self):
        """The run ceiling is an estimate and the 8,000-token step figure a warning level (OD22): this test fails only when the
        budget's table and the real catalogue and flow disagree, never because a step is large."""
        text = (REPO / "spec" / "budget.md").read_text(encoding="utf-8")
        table = {}
        for line in text.split("\n"):
            m = re.match(r"\| (1[abcd]|\d{1,2}) \| (\d+) \| (\d+) \| ([\d,]+) \| ([\d,]+) \| ([\d,]+) \|", line)
            if m:
                table[m.group(1)] = tuple(int(v.replace(",", "")) for v in m.groups()[1:])
        rows = self.run_table()
        self.assertEqual(len(table), 16)
        for label, decisions, records, load, handed in rows:
            self.assertEqual(table[label], (decisions, records, load, handed, load + handed), f"step {label}")
        step_sum = sum(load + handed for _, _, _, load, handed in rows)
        self.assertEqual((sum(r[1] for r in rows), sum(r[2] for r in rows), step_sum), (113, 137, 110160))
        self.assertIn(f"**{4000 + step_sum:,}**", text)
        self.assertEqual(4000 + step_sum, 114160)
        for label, _, _, load, _ in rows:
            if load > 8000:
                warnings.warn(f"S3 step {label} loads {load} tokens, over the 8,000-token step figure (a warning level, OD22)")

    def test_a8_and_a9_reads_are_key_inputs_and_d_f2_04_stays_a_loop_back_feed(self):
        """OD22 item 4: the A8 and A9 reads are in the catalogue; D-F2-04 (step 12) is read by A9 (step 10) as a feed, not a key input."""
        decisions = self.cat.decisions
        self.assertTrue({"D-A8-04", "D-A1-02", "D-A2-03", "D-A2-04", "D-P4-05"} <= set(decisions["D-A8-02"].key_inputs))
        self.assertTrue({"D-A8-03", "D-A8-02", "D-A5-05", "D-P6-04"} <= set(decisions["D-A9-01"].key_inputs))
        self.assertTrue({"D-A9-01", "D-A3-03", "D-A7-02", "D-A7-03", "D-A6-01"} <= set(decisions["D-A9-02"].key_inputs))
        self.assertTrue({"D-A9-01", "D-A9-02", "D-A8-02", "D-A7-02", "D-A7-03"} <= set(decisions["D-A9-03"].key_inputs))
        self.assertTrue({"D-A9-03", "D-A8-03", "D-A3-04", "D-A5-05", "D-P2-06", "D-P4-03"} <= set(decisions["D-A9-04"].key_inputs))
        self.assertGreater(self.flow.position("D-F2-04"), self.flow.position("D-A9-04"))
        self.assertTrue(all("D-F2-04" not in decisions[d].key_inputs for d in ("D-A9-01", "D-A9-02", "D-A9-03", "D-A9-04")))
        self.assertIn("A9", decisions["D-F2-04"].feeds)

    def test_step_lines_point_at_the_table_rows(self):
        lines = (REPO / "spec" / "s3-flow.md").read_text(encoding="utf-8").split("\n")
        for s in self.flow.steps:
            self.assertTrue(lines[s.line - 1].startswith(f"| {s.label} |"))


class MiniFlow(unittest.TestCase):
    def test_parse_rows_ranges_and_parentheticals(self):
        flow = parse_s3flow(FLOW)
        self.assertEqual([s.label for s in flow.steps], ["1", "2", "3"])
        self.assertEqual(flow.steps[0].decisions, ("D-F1-01", "D-F1-02", "D-S3-01"))
        self.assertEqual(flow.steps[1].decisions, ("D-P1-01", "D-P1-02", "D-P1-03", "D-F2-01"))
        self.assertEqual(flow.steps[1].entry_condition, "Step 1 records")
        self.assertEqual(flow.position("D-F2-01"), (1, 3))
        self.assertEqual(flow.position("D-A1-01"), (2, 0))

    def test_entry_and_outside(self):
        flow = parse_s3flow(FLOW)
        self.assertEqual(flow.entry, ("D-S2-01", "D-S2-03"))
        self.assertEqual(flow.outside_ids, ("D-S3-02", "D-S2-02", "D-F3-04"))
        self.assertEqual(flow.outside_skills, ("S1", "S4", "S6"))
        self.assertEqual(flow.loopback_takes, ("D-F7-03",))

    def test_placements_expand_outside_skills_from_the_catalogue(self):
        placed = parse_s3flow(FLOW).placements(mini_catalogue())
        self.assertEqual(placed["D-S4-01"], ["outside"])
        self.assertEqual(placed["D-S6-02"], ["outside"])
        self.assertEqual(placed["D-S2-01"], ["entry"])
        self.assertEqual(placed["D-P1-02"], ["row 2"])
        self.assertEqual(placed["D-F7-03"], [])  # only mentioned as taken on a loop-back: it has no row here

    def test_a_decision_in_two_rows_or_a_row_and_outside_has_two_places(self):
        text = FLOW.replace("A1: D-A1-01", "A1: D-A1-01; F1: D-F1-01").replace("D-S2-02, D-F3-04", "D-S2-02, D-F3-04, D-F2-01")
        placed = parse_s3flow(text).placements(mini_catalogue())
        self.assertEqual(placed["D-F1-01"], ["row 1", "row 3"])
        self.assertEqual(placed["D-F2-01"], ["row 2", "outside"])
        self.assertEqual(parse_s3flow(text).position("D-F1-01"), (0, 0))  # the earliest place

    def test_bad_range_is_refused(self):
        for bad in ("D-P1-03 to D-P1-01", "D-P1-01 to D-P2-03"):
            with self.subTest(bad=bad), self.assertRaises(ParseError):
                parse_s3flow(FLOW.replace("D-P1-01 to D-P1-03", bad))

    def test_malformed_items_are_refused(self):
        for old, new in (("D-F1-02", "D-F1-2"), ("S3: D-S3-01", "S3 D-S3-01"), ("F2: D-F2-01", "F2: ")):
            with self.subTest(new=new), self.assertRaises(ParseError):
                parse_s3flow(FLOW.replace(old, new))

    def test_missing_pieces_are_refused(self):
        for old in ("| # | Step | Owning skill: decisions | Entry condition |", "Entry to S3:", "Outside the table:"):
            with self.subTest(old=old), self.assertRaises(ParseError):
                parse_s3flow(FLOW.replace(old, "gone"))

    def test_missing_file_is_a_parse_error(self):
        with self.assertRaises(ParseError):
            load_s3flow(REPO / "does-not-exist")


if __name__ == "__main__":
    unittest.main()
