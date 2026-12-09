"""L18 Facts register is valid, and the render build's refusal to export hosts from a register that fails validation."""
import unittest
from datetime import date

from tools.library.lint import run
from tools.tests.helpers import FACT_A, REPO, SkeletonCase
from tools.tests.test_cli import CliBase

TODAY = date(2026, 12, 9)
ONE_FACT = FACT_A.split("- id: F-AZ-004")[0].replace("F-AZ-001", "F-AZ-101")     # a record valid against the schema, with an ID no example uses


def l18(report):
    return [f for f in report.findings if f.rule == "L18"]


class L18(SkeletonCase):
    def lint18(self, release=False):
        return run(self.src, release=release, today=TODAY, only={"L18"})

    def test_a_valid_register_is_clean_in_both_modes_and_counts_the_files_examined(self):
        self.put("facts/az.yml", FACT_A.replace("F-AZ-001", "F-AZ-101"))
        for release in (False, True):
            rep = self.lint18(release)
            self.assertEqual((rep.findings, rep.errors), ([], []), release)
            self.assertEqual(rep.checked["L18"], 4, release)       # facts/az.yml and the three valid examples

    def test_the_failing_examples_are_not_examined(self):
        self.put("facts/examples/invalid-extra.yml", "id: nonsense\n")
        self.assertEqual(self.lint18().checked["L18"], 4)      # facts/az.yml (empty) and the three valid examples
        self.assertEqual(l18(self.lint18()), [])

    def test_a_record_missing_required_fields_fails_the_schema_with_file_and_line(self):
        self.put("facts/az.yml", ONE_FACT + "- id: F-AZ-009\n  kind: status\n")
        found = l18(self.lint18())
        self.assertTrue(found and all(f.severity == "error" and f.file == "facts/az.yml" for f in found), found)
        self.assertEqual({f.line for f in found}, {len(ONE_FACT.splitlines()) + 1})
        self.assertTrue(any("subject" in f.message for f in found), found)

    def test_a_non_mapping_item_and_a_non_list_file_are_findings(self):
        self.put("facts/az.yml", ONE_FACT + "- just text\n")
        self.put("facts/pp.yml", "id: F-PP-001\n")
        found = l18(self.lint18())
        self.assertTrue(any(f.file == "facts/az.yml" and "must be a mapping" in f.message for f in found), found)
        self.assertTrue(any(f.file == "facts/pp.yml" and "YAML list" in f.message for f in found), found)

    def test_a_second_record_with_the_same_id_in_one_file_is_a_duplicate(self):
        self.put("facts/az.yml", ONE_FACT + ONE_FACT)
        found = [f for f in l18(self.lint18()) if "already defined" in f.message]
        self.assertEqual([(f.file, f.line) for f in found], [("facts/az.yml", len(ONE_FACT.splitlines()) + 1)], found)

    def test_an_id_that_repeats_an_example_is_a_duplicate(self):
        self.put("facts/az.yml", ONE_FACT.replace("F-AZ-101", "F-AZ-001"))     # also the first teaching record
        found = [f for f in l18(self.lint18()) if "already defined" in f.message]
        self.assertEqual([(f.file, f.line) for f in found], [("facts/examples/F-AZ-001-service-bus-status.yml", 1)], found)
        self.assertIn("facts/az.yml", found[0].message)

    def test_an_id_whose_area_is_not_the_register_file_is_reported(self):
        self.put("facts/pp.yml", ONE_FACT.replace("F-AZ-101", "F-AZ-009"))
        found = [f for f in l18(self.lint18()) if "does not belong" in f.message]
        self.assertEqual([f.file for f in found], ["facts/pp.yml"], found)
        self.assertIn("F-AZ-009", found[0].message)

    def test_an_id_that_breaks_the_pattern_is_a_schema_error(self):
        self.put("facts/az.yml", ONE_FACT.replace("F-AZ-101", "F-AZ-1"))
        self.assertTrue(any("record fails the schema at id" in f.message for f in l18(self.lint18())))

    def test_no_records_and_no_schema_is_not_an_error(self):
        (self.src / "facts" / "fact.schema.json").unlink()
        for rel in list((self.src / "facts" / "examples").glob("*")):
            rel.unlink()
        rep = self.lint18()
        self.assertEqual((rep.findings, rep.errors), ([], []))

    def test_records_but_no_schema_could_not_run(self):
        (self.src / "facts" / "fact.schema.json").unlink()
        rep = self.lint18()
        self.assertEqual(len(rep.errors), 1, rep.errors)
        self.assertIn("fact.schema.json", rep.errors[0])
        self.assertNotIn("L18", rep.checked)

    def test_the_real_examples_pass(self):
        rep = run(REPO, release=False, today=TODAY, only={"L18"})
        self.assertEqual((rep.findings, rep.errors), ([], []))
        self.assertGreaterEqual(rep.checked["L18"], 3)


class L18Cli(CliBase):
    """Through the command line: lint reports a bad register, and render refuses to put its hosts in the manifest."""

    BAD_REGISTER = ONE_FACT.replace("F-AZ-101", "F-PP-001").replace("  excerpt: ", "  excerpt_typo: ", 1)

    def test_lint_fails_on_a_schema_invalid_register_file(self):
        self.put("facts/pp.yml", self.BAD_REGISTER)
        r = self.run_cli("lint", "--today", "2026-12-09", "--rule", "L18")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"ERROR L18 facts/pp\.yml:1 ")
        self.assertIn("L18:", r.stdout.splitlines()[-1])

    def test_render_refuses_an_invalid_register_even_with_allow_dirty_and_writes_nothing(self):
        self.put("facts/pp.yml", self.BAD_REGISTER)         # untracked, so only --allow-dirty lets render look at it
        for args in (("render", "--allow-dirty"), ("render", "--allow-dirty", "--tag", "v0.0.1"), ("check", "--allow-dirty")):
            with self.subTest(args=args):
                r = self.run_cli(*args)
                self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
                self.assertNotIn("Traceback", r.stderr)
                self.assertEqual(len([l for l in r.stderr.splitlines() if l.strip()]), 1, r.stderr)
                self.assertIn("facts register fails validation", r.stderr)
                self.assertFalse((self.src / "dist").exists())

    def test_the_invalid_register_host_never_reaches_the_manifest(self):
        text = self.BAD_REGISTER.replace("learn.microsoft.com", "register-host.example.org")
        self.put("facts/pp.yml", text)
        self.assertEqual(self.run_cli("render", "--allow-dirty").returncode, 2)
        self.assertFalse((self.src / "dist" / "MANIFEST.yml").exists())
        self.put("facts/pp.yml", text.replace("excerpt_typo: ", "excerpt: "))     # the same host in a valid record is exported
        self.assertEqual(self.run_cli("render", "--allow-dirty").returncode, 0)
        self.assertIn("register-host.example.org", (self.src / "dist" / "MANIFEST.yml").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
