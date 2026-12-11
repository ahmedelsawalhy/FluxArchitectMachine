"""The lint false-positive log (plan T1; counted at T8): a tracked list with one table, one row per false positive."""
import unittest

from tools.tests.helpers import REPO

LOG = REPO / "docs" / "lint-false-positives.md"
HEADER = "| Date | Rule | File | Quoted line | Why it is a false positive | Rule change needed |"


class FalsePositiveLog(unittest.TestCase):
    def table(self):
        lines = LOG.read_text(encoding="utf-8").split("\n")
        start = lines.index(HEADER)
        rows = []
        for line in lines[start + 2:]:
            if not line.startswith("|"):
                break
            rows.append(line)
        return lines, start, rows

    def test_the_log_exists_with_its_table_header(self):
        self.assertTrue(LOG.is_file(), "docs/lint-false-positives.md is missing")
        lines, start, _ = self.table()
        self.assertEqual(lines[start + 1], "|---|---|---|---|---|---|")

    def test_every_row_has_six_cells_and_names_a_rule(self):
        _, _, rows = self.table()
        self.assertGreater(len(rows), 0)
        for row in rows:
            with self.subTest(row=row[:40]):
                cells = [c.strip() for c in row.strip().strip("|").split("|")]
                self.assertEqual(len(cells), 6)
                self.assertRegex(cells[1], r"^(L[0-9]{2}|SP[0-9]{2})$")
                self.assertTrue(all(cells), "no cell is empty")

    def test_the_log_is_lf_only(self):
        self.assertNotIn(b"\r", LOG.read_bytes())


if __name__ == "__main__":
    unittest.main()
