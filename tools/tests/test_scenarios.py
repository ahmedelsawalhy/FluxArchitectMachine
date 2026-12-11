"""Scenario tools (spec/test-method.md sections 1 to 3; plan T1): scenario-prep, scenario-collect and scenario-grade-sheet."""
import contextlib
import io
import math
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

import yaml

from tools.library import cli
from tools.library.words import count_words
from tools.tests.helpers import REPO, TreeCase

FIX = Path(__file__).resolve().parent / "fixtures" / "scenarios"
SLUG = "azure-integration-messaging"
SCENARIO_ID = "SC-A3-99"
STORE = f"docs/evidence-local/scenarios/{SCENARIO_ID}"
BUILT_DESCRIPTION = "Use when choosing how two systems exchange messages, for a scenario-tool test."
SKILL_SOURCE = f"---\nname: {SLUG}\ndescription: {BUILT_DESCRIPTION}\n---\n# Integration\n\nService Bus: {{{{F:F-AZ-001}}}}.\n"
SKILL_RENDERED = (f"---\nname: {SLUG}\ndescription: {BUILT_DESCRIPTION}\n---\n# Integration\n\n"
                  "Service Bus: Current and fully managed [F-AZ-001, checked 2026-12-08].\n\nChoose the style per interface group.\n")
SIDECAR = "id: A3\ntitle: Azure integration and messaging\nreferences:\n  - messaging-comparison.md\n  - azure-services/service-bus.md\n"
FIELDS = ("recommended option", "rejected options", "residency values per country", "facts used", "open questions")
FIXED_LINE_START = "Answer must include: the recommended option;"


def stub_answer() -> str:
    return (FIX / "answer-stub.md").read_text(encoding="utf-8")


def drop_paragraph(text: str, index: int) -> str:
    parts = text.strip("\n").split("\n\n")
    del parts[index]
    return "\n\n".join(parts) + "\n"


class ScenarioCase(TreeCase):
    """A small library tree with one built skill (source and rendered copy), the real specs and test method, and the dry
    scenario fixture with its upstream records."""

    def setUp(self):
        super().setUp()
        shutil.rmtree(self.src / "skills" / "example-skill")
        self.put("spec/test-method.md", (REPO / "spec" / "test-method.md").read_text(encoding="utf-8"))
        for spec in (REPO / "spec" / "skills").glob("*.md"):
            self.put(f"spec/skills/{spec.name}", spec.read_text(encoding="utf-8"))
        self.put(f"skills/{SLUG}/SKILL.md", SKILL_SOURCE)
        self.put(f"skills/{SLUG}/skill.meta.yml", SIDECAR)
        self.put(f"skills/{SLUG}/references/messaging-comparison.md", "# Comparison\n\n" + " ".join(["word"] * 120) + "\n")
        self.put(f"references/{SLUG}/D-A3-01.md", "# D-A3-01\n\nRules.\n")
        self.put("dist/common/library-common.md", "# Library common\n\nShared rules for every task.\n")
        self.put(f"dist/skills/{SLUG}/SKILL.md", SKILL_RENDERED)
        self.put(f"dist/skills/{SLUG}/references/messaging-comparison.md", "# Comparison\n\n" + " ".join(["word"] * 120) + "\n")
        self.put("dist/references/azure-services/service-bus.md", "# Service Bus\n\n" + " ".join(["card"] * 40) + "\n")
        self.put(f"dist/references/{SLUG}/D-A3-01.md", "# D-A3-01\n\nRules in about ten words for the decision here.\n")
        self.scenario = self.put(f"tests/scenarios/{SCENARIO_ID}.md", (FIX / f"{SCENARIO_ID}.md").read_text(encoding="utf-8"))
        self.put(f"tests/fixtures/upstream/{SCENARIO_ID}.yml", (FIX / f"upstream-{SCENARIO_ID}.yml").read_text(encoding="utf-8"))
        self.store = self.src / STORE

    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try:
                code = cli.main([*argv, "--root", str(self.src)])
            except SystemExit as exc:          # argparse usage errors
                code = exc.code
        return code, out.getvalue(), err.getvalue()

    def assert_refused(self, result, *words):
        code, _, err = result
        self.assertEqual(code, 2, err)
        self.assertEqual(len(err.strip().splitlines()), 1, err)
        self.assertNotIn("Traceback", err)
        for word in words:
            self.assertIn(word, err)

    def edit_scenario(self, fn):
        self.scenario.write_text(fn(self.scenario.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")

    def prep(self, *extra):
        return self.run_cli("scenario-prep", str(self.scenario), *extra)

    def answer_file(self, text: str, name: str = "answer.md") -> Path:
        path = self.tmp / name
        path.write_bytes(text.encode("utf-8"))
        return path

    def collect(self, run_id: str, text: str | None = None, *extra):
        path = self.answer_file(stub_answer() if text is None else text)
        return self.run_cli("scenario-collect", str(self.scenario), run_id, str(path), *extra)

    def fill_all_slots(self, with_text=None, without_text=None):
        for n in (1, 2, 3):
            self.assertEqual(self.collect(f"with-{n}", with_text)[0], 0)
            self.assertEqual(self.collect(f"without-{n}", without_text)[0], 0)

    def prompts(self):
        return ((self.store / "prompt-with.md").read_text(encoding="utf-8"),
                (self.store / "prompt-without.md").read_text(encoding="utf-8"))

    def prep_record(self):
        return yaml.safe_load((self.store / "prep.yml").read_text(encoding="utf-8"))


class Prep(ScenarioCase):
    def test_both_prompts_carry_the_same_task_and_end_with_the_fixed_answer_line(self):
        code, out, err = self.prep()
        self.assertEqual(code, 0, out + err)
        with_prompt, without_prompt = self.prompts()
        self.assertTrue(with_prompt.endswith(without_prompt), "the with prompt is the library text followed by the same task")
        fixed = next(line for line in without_prompt.splitlines() if line.startswith(FIXED_LINE_START))
        self.assertIn("open questions with an owner.", fixed)
        self.assertEqual(without_prompt.rstrip("\n").splitlines()[-1], fixed)
        self.assertIn("in the order they were raised", without_prompt)          # situation
        self.assertIn("About 2,000 invoices a day", without_prompt)              # inputs
        self.assertIn("The client's in-country rule is not stated", without_prompt)   # residency
        for grader_only in ("queue-based messaging style", "The ordering need", "A residency value asserted",
                            "Unsourced claims to watch for", "decision under test", SCENARIO_ID):
            self.assertNotIn(grader_only, with_prompt)

    def test_the_without_prompt_holds_no_library_text(self):
        self.assertEqual(self.prep()[0], 0)
        with_prompt, without_prompt = self.prompts()
        for library_text in (BUILT_DESCRIPTION, "dist/", SLUG, "library-common", "skill"):
            self.assertIn(library_text, with_prompt)
            self.assertNotIn(library_text, without_prompt.lower() if library_text == "skill" else without_prompt)

    def test_the_facts_extract_gives_value_and_checked_date_in_both_prompts(self):
        self.assertEqual(self.prep()[0], 0)
        for prompt in self.prompts():
            self.assertRegex(prompt, r"F-AZ-001: .*Current and fully managed.*checked 2026-12-08")
            self.assertRegex(prompt, r"F-AZ-004: .*100 per second.*checked 2026-01-01.*unverified")

    def test_upstream_records_go_into_both_prompts(self):
        self.assertEqual(self.prep()[0], 0)
        for prompt in self.prompts():
            self.assertIn("stored and processed in scope in both countries", prompt)
        self.assertEqual(self.prep_record()["upstream"], f"tests/fixtures/upstream/{SCENARIO_ID}.yml")

    def test_the_catalogue_has_every_skill_and_pack_and_prefers_the_built_description(self):
        self.assertEqual(self.prep()[0], 0)
        with_prompt, _ = self.prompts()
        lines = [l for l in with_prompt.splitlines() if re.match(r"^- [a-z0-9-]+: Use when", l)]
        self.assertEqual(len(lines), 31)
        self.assertIn(f"- {SLUG}: {BUILT_DESCRIPTION}", lines)
        self.assertEqual(self.prep_record()["catalogue_entries"], 31)

    def test_the_load_list_and_its_token_estimate_are_recorded(self):
        self.assertEqual(self.prep()[0], 0)
        record = self.prep_record()
        files = [entry["path"] for entry in record["load_list"]]
        self.assertEqual(files, ["catalogue (in the prompt)", "dist/common/library-common.md", f"dist/skills/{SLUG}/SKILL.md",
                                 f"dist/skills/{SLUG}/references/messaging-comparison.md",
                                 "dist/references/azure-services/service-bus.md", f"dist/references/{SLUG}/D-A3-01.md"])
        self.assertEqual(record["tokens_per_word"], 1.5)
        for entry in record["load_list"][1:]:
            words = count_words((self.src / entry["path"]).read_text(encoding="utf-8"))
            self.assertEqual((entry["words"], entry["tokens"], entry["status"]), (words, math.ceil(words * 1.5), "present"))
        self.assertEqual(record["load_tokens_estimate"], sum(e["tokens"] for e in record["load_list"]))
        optional = {e["id"]: e for e in record["may_load"]}
        self.assertEqual((optional["F7"]["status"], optional["C1"]["status"]), ("not built", "not built"))
        with_prompt, _ = self.prompts()
        for path in files[1:]:
            self.assertIn(path, with_prompt)

    def test_the_estimate_uses_one_named_constant(self):
        from tools.library import scenarios
        self.assertEqual(self.prep()[0], 0)
        before = self.prep_record()["load_tokens_estimate"]
        shutil.rmtree(self.store)
        with mock.patch.object(scenarios, "TOKENS_PER_WORD", 3.0):
            self.assertEqual(self.prep()[0], 0)
        record = self.prep_record()
        self.assertEqual(record["tokens_per_word"], 3.0)
        self.assertGreater(record["load_tokens_estimate"], 1.9 * before)

    def test_a_missing_library_file_is_an_error_unless_the_prep_is_dry(self):
        (self.src / f"dist/skills/{SLUG}/SKILL.md").unlink()
        code, out, _ = self.prep()
        self.assertEqual(code, 1, out)
        self.assertIn(f"dist/skills/{SLUG}/SKILL.md", out)
        code, out, _ = self.prep("--dry")
        self.assertEqual(code, 0, out)
        self.assertIn("WARN", out)
        record = self.prep_record()
        self.assertTrue(record["dry"])
        self.assertEqual(record["load_list"][2]["status"], "missing")

    def test_a_scenario_without_a_facts_line_warns_and_has_an_empty_extract(self):
        self.edit_scenario(lambda s: s.replace("- **facts:** F-AZ-001, F-AZ-004\n", ""))
        code, out, _ = self.prep()
        self.assertEqual(code, 0, out)
        self.assertIn("WARN", out)
        self.assertIn("facts", out)
        self.assertNotIn("F-AZ-001", self.prompts()[1])

    def test_re_preparing_is_allowed_until_an_answer_is_stored(self):
        self.assertEqual(self.prep()[0], 0)
        self.edit_scenario(lambda s: s.replace("About 2,000", "About 3,000"))
        self.assertEqual(self.prep()[0], 0)
        self.assertIn("About 3,000", self.prompts()[1])
        self.assertEqual(self.collect("with-1")[0], 0)
        self.assertEqual(self.prep()[0], 0)                      # unchanged prompts: nothing to refuse
        self.edit_scenario(lambda s: s.replace("About 3,000", "About 4,000"))
        self.assert_refused(self.prep(), "already stored")
        self.assertIn("About 3,000", self.prompts()[1])


class PrepErrors(ScenarioCase):
    def test_a_missing_scenario_file(self):
        self.assert_refused(self.run_cli("scenario-prep", str(self.tmp / "nowhere.md")), "nowhere.md", "does not exist")

    def test_an_unreadable_scenario_path(self):
        self.assert_refused(self.run_cli("scenario-prep", str(self.tmp)), "not a file")

    def test_a_scenario_that_is_not_utf8(self):
        self.scenario.write_bytes(self.scenario.read_bytes().replace(b"operations", b"operati\xffons"))
        self.assert_refused(self.prep(), "not valid UTF-8")

    def test_malformed_upstream_yaml(self):
        self.put(f"tests/fixtures/upstream/{SCENARIO_ID}.yml", "fixture: true\nrecords: [unclosed\n")
        self.assert_refused(self.prep(), f"{SCENARIO_ID}.yml", "not valid YAML")

    def test_upstream_records_must_be_marked_as_a_fixture(self):
        self.put(f"tests/fixtures/upstream/{SCENARIO_ID}.yml", "records: []\n")
        self.assert_refused(self.prep(), "fixture: true")

    def test_a_fact_that_is_not_in_the_register(self):
        self.edit_scenario(lambda s: s.replace("F-AZ-004", "F-AZ-777"))
        self.assert_refused(self.prep(), "F-AZ-777", "not in the register")

    def test_malformed_scenario_fields(self):
        cases = {
            "no title": (lambda s: s.split("\n", 1)[1], "title"),
            "missing section": (lambda s: s.replace("## Grader notes", "## Notes"), "Grader notes"),
            "bad tier": (lambda s: s.replace("**tier:** Sonnet", "**tier:** Large"), "tier"),
            "haiku tier": (lambda s: s.replace("**tier:** Sonnet", "**tier:** Haiku"), "Haiku never runs or grades a scenario"),
            "bad kind": (lambda s: s.replace("**condition:** trade-off", "**condition:** tricky"), "condition"),
            "bad id": (lambda s: s.replace("**id:** SC-A3-99", "**id:** SCENARIO-1"), "id"),
            "unknown skill": (lambda s: s.replace("**skills:** A3", "**skills:** Q9"), "Q9"),
            "decision not owned": (lambda s: s.replace("D-A3-01 (integration style)", "D-F5-01"), "D-F5-01"),
            "no residency country": (lambda s: s.replace("- ksa: in scope. The client's in-country rule is not stated.\n", ""), "ksa"),
            "bad residency scope": (lambda s: s.replace("- uae: in scope.", "- uae: maybe."), "uae"),
            "missing header": (lambda s: s.replace("- **source:** synthetic\n", ""), "source"),
        }
        original = self.scenario.read_text(encoding="utf-8")
        for name, (fn, word) in cases.items():
            with self.subTest(name):
                self.scenario.write_text(fn(original), encoding="utf-8", newline="\n")
                self.assert_refused(self.prep(), word)
                self.assertFalse(self.store.exists())


class Collect(ScenarioCase):
    def setUp(self):
        super().setUp()
        self.assertEqual(self.prep()[0], 0)

    def runs(self):
        return yaml.safe_load((self.store / "runs.yml").read_text(encoding="utf-8"))

    def test_an_answer_is_stored_under_its_run_id_with_lf_line_endings_and_no_bom(self):
        code, out, err = self.collect("with-1", "\ufeff" + stub_answer().replace("\n", "\r\n"))
        self.assertEqual(code, 0, out + err)
        [entry] = self.runs()["attempts"]
        self.assertEqual((entry["run"], entry["condition"], entry["attempt"], entry["repeat"], entry["flags"]),
                         ("with-1", "with", 1, False, []))
        stored = (self.store / entry["file"]).read_bytes()
        self.assertNotIn(b"\r", stored)
        self.assertEqual(stored.decode("utf-8"), stub_answer())

    def test_a_stored_run_is_never_overwritten(self):
        self.assertEqual(self.collect("without-2")[0], 0)
        before = sorted(p.name for p in (self.store / "answers").iterdir())
        self.assert_refused(self.collect("without-2", "Another answer.\n"), "without-2", "already stored")
        self.assertEqual(sorted(p.name for p in (self.store / "answers").iterdir()), before)
        self.assertEqual(len(self.runs()["attempts"]), 1)

    def test_a_repeat_is_marked_and_capped_at_two_per_run_slot(self):
        self.assertEqual(self.collect("with-3")[0], 0)
        code, out, _ = self.collect("with-3", None, "--repeat", "the runner stopped mid-answer")
        self.assertEqual(code, 0, out)
        self.assertEqual(self.collect("with-3", None, "--repeat", "empty reply")[0], 0)
        self.assert_refused(self.collect("with-3", None, "--repeat", "third try"), "with-3", "two repeats")
        attempts = [a for a in self.runs()["attempts"] if a["run"] == "with-3"]
        self.assertEqual([(a["attempt"], a["repeat"]) for a in attempts], [(1, False), (2, True), (3, True)])
        self.assertEqual(attempts[1]["reason"], "the runner stopped mid-answer")

    def test_repeats_are_reported_per_condition(self):
        self.assertEqual(self.collect("with-1")[0], 0)
        self.assertEqual(self.collect("without-1")[0], 0)
        code, out, _ = self.collect("with-1", None, "--repeat", "runner error")
        self.assertEqual(code, 0)
        self.assertIn("with: 1 repeat in 2 attempts (50%)", out)
        self.assertIn("without: 0 repeats in 1 attempt (0%)", out)

    def test_a_repeat_needs_a_stored_run_and_a_reason(self):
        self.assert_refused(self.collect("with-1", None, "--repeat", "runner error"), "nothing to repeat")
        self.assertEqual(self.collect("with-1")[0], 0)
        self.assert_refused(self.collect("with-1", None, "--repeat", "  "), "reason")

    def test_an_unknown_run_id(self):
        for bad in ("with-4", "with-0", "both-1", "with", "WITH-1", "x"):
            with self.subTest(bad):
                self.assert_refused(self.collect(bad), "run ID")
        self.assertFalse((self.store / "runs.yml").exists())

    def test_answers_need_a_prepared_scenario(self):
        shutil.rmtree(self.store)
        self.assert_refused(self.collect("with-1"), "scenario-prep")

    def test_a_dry_prep_cannot_take_answers(self):
        self.assertEqual(self.prep("--dry")[0], 0)
        self.assert_refused(self.collect("with-1"), "--dry")

    def test_answer_files_that_cannot_be_stored(self):
        (self.tmp / "bad.md").write_bytes(b"Recommended option: caf\xe9\n")
        cases = {
            "missing": (str(self.tmp / "missing.md"), "does not exist"),
            "unreadable path": (str(self.tmp), "not a file"),
            "empty": (str(self.answer_file(" \n\n\t\n", "empty.md")), "empty"),
            "not UTF-8": (str(self.tmp / "bad.md"), "not valid UTF-8"),
        }
        for name, (path, word) in cases.items():
            with self.subTest(name):
                self.assert_refused(self.run_cli("scenario-collect", str(self.scenario), "with-1", path), word)
        self.assertFalse((self.store / "runs.yml").exists())

    def test_a_malformed_index_is_reported_not_overwritten(self):
        self.store.joinpath("runs.yml").write_text("attempts: [unclosed\n", encoding="utf-8")
        self.assert_refused(self.collect("with-1"), "runs.yml")
        self.assertEqual(self.store.joinpath("runs.yml").read_text(encoding="utf-8"), "attempts: [unclosed\n")

    def test_a_complete_answer_is_not_flagged(self):
        code, out, _ = self.collect("with-1")
        self.assertEqual(code, 0)
        self.assertNotIn("lacks", out)

    def test_an_answer_missing_one_required_field_is_stored_and_flagged(self):
        paragraphs = {"recommended option": 0, "rejected options": 1, "residency values per country": 2,
                      "facts used": 4, "open questions": 5}
        for n, (field, index) in enumerate(paragraphs.items(), start=1):
            with self.subTest(field):
                run_id = f"with-{n}" if n <= 3 else f"without-{n - 3}"
                code, out, err = self.collect(run_id, drop_paragraph(stub_answer(), index))
                self.assertEqual(code, 0, err)
                self.assertIn(f"WARN  {run_id} lacks: {field}", out)
                entry = [a for a in self.runs()["attempts"] if a["run"] == run_id][-1]
                self.assertEqual(entry["flags"], [field])

    def test_residency_values_are_needed_for_each_country_in_scope_only(self):
        no_ksa = "\n".join(l for l in stub_answer().splitlines() if not l.startswith("- KSA:")) + "\n"
        code, out, _ = self.collect("with-1", no_ksa)
        self.assertIn("lacks: residency values per country", out)
        self.edit_scenario(lambda s: s.replace("- ksa: in scope. The client's in-country rule is not stated.",
                                               "- ksa: not in scope."))
        self.assertEqual(self.prep()[0], 2)                   # answers stored: the prompts would change
        shutil.rmtree(self.store)
        self.assertEqual(self.prep()[0], 0)
        code, out, _ = self.collect("with-1", no_ksa)
        self.assertEqual(code, 0)
        self.assertNotIn("lacks", out)


WITH_ANSWER = """## Decision record (D-A3-01)

```yaml
decision: D-A3-01
rule_fired: S3
```

Recommended option: a Service Bus queue (A3 azure-integration-messaging, rule S3, D-A3-01), because it keeps the order.

Rejected options: Event Grid, as ordering is not guaranteed [F-AZ-001, checked 2026-12-08] (rule D2; skill A3).

### Residency fit per country

UAE: stored unknown (SKILL.md, library-common.md).

Condition: with
"""

WITHOUT_ANSWER = """Recommended option: a Service Bus queue, because it keeps the order.

Rejected options: Event Grid, as ordering is not guaranteed (F-AZ-001, checked 2026-12-08).

UAE: stored unknown.
"""


class GradeSheet(ScenarioCase):
    def setUp(self):
        super().setUp()
        self.assertEqual(self.prep()[0], 0)

    def sheet(self, pass_no=1):
        return (self.store / f"grade-sheet-pass{pass_no}.md").read_text(encoding="utf-8")

    def key(self, pass_no=1):
        return yaml.safe_load((self.store / f"grade-key-pass{pass_no}.yml").read_text(encoding="utf-8"))

    def numbered(self, prefix):
        return lambda n: f"{prefix} number {n}.\n" + stub_answer()

    def fill_numbered(self):
        for n in (1, 2, 3):
            self.assertEqual(self.collect(f"with-{n}", f"Answer text W{n}.\n\n" + stub_answer())[0], 0)
            self.assertEqual(self.collect(f"without-{n}", f"Answer text O{n}.\n\n" + stub_answer())[0], 0)

    def order(self, sheet):
        return re.findall(r"Answer text ([WO][123])", sheet)

    def test_the_seed_is_recorded_and_the_same_seed_gives_the_same_sheet(self):
        self.fill_numbered()
        code, out, err = self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "4242")
        self.assertEqual(code, 0, out + err)
        first = self.sheet()
        self.assertIn("seed: 4242", first.splitlines()[:6])
        self.assertEqual(sorted(self.order(first)), ["O1", "O2", "O3", "W1", "W2", "W3"])
        code, out, _ = self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "4242")
        self.assertEqual(code, 0)
        self.assertIn("unchanged", out)
        self.assertEqual(self.sheet(), first)
        key = self.key()
        self.assertEqual((key["scenario"], key["pass"], key["seed"]), (SCENARIO_ID, 1, 4242))
        by_label = {a["label"]: a["run"] for a in key["answers"]}
        for i, tag in enumerate(self.order(first), start=1):
            self.assertEqual(by_label[f"Answer {i}"], ("with-" if tag[0] == "W" else "without-") + tag[1])

    def test_passes_and_seeds_shuffle_differently(self):
        self.fill_numbered()
        orders = set()
        for pass_no, seed in ((1, 7), (2, 7), (3, 8), (4, 9)):
            self.assertEqual(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", str(pass_no), "--seed", str(seed))[0], 0)
            orders.add(tuple(self.order(self.sheet(pass_no))))
        self.assertGreater(len(orders), 1)
        self.assertNotEqual(self.order(self.sheet(1)), self.order(self.sheet(2)), "the same seed in another pass gives another order")

    def test_a_written_pass_is_not_overwritten_with_another_seed(self):
        self.fill_numbered()
        self.assertEqual(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "1")[0], 0)
        before = self.sheet()
        self.assert_refused(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "2"), "pass 1")
        self.assertEqual(self.sheet(), before)

    def test_every_run_slot_must_hold_an_answer(self):
        self.assertEqual(self.collect("with-1")[0], 0)
        self.assert_refused(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "1"),
                            "with-2", "without-1")

    def test_only_the_latest_attempt_of_a_slot_is_graded(self):
        self.fill_numbered()
        self.assertEqual(self.collect("with-2", "Answer text R2.\n\n" + stub_answer(), "--repeat", "runner error")[0], 0)
        self.assertEqual(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "3")[0], 0)
        self.assertEqual(sorted(self.order(self.sheet())), ["O1", "O2", "O3", "W1", "W3"])
        self.assertIn("Answer text R2", self.sheet())

    def test_bad_pass_and_seed_values(self):
        self.fill_numbered()
        for args, word in ((("--pass", "0", "--seed", "1"), "--pass"), (("--pass", "x", "--seed", "1"), "--pass"),
                           (("--pass", "1", "--seed", "-3"), "--seed"), (("--pass", "1", "--seed", "abc"), "--seed")):
            with self.subTest(args):
                self.assert_refused(self.run_cli("scenario-grade-sheet", str(self.scenario), *args), word)

    def test_the_sheet_does_not_leak_the_condition(self):
        self.fill_all_slots(WITH_ANSWER, WITHOUT_ANSWER)
        self.assertEqual(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "11")[0], 0)
        sheet = self.sheet()
        answers = sheet[sheet.index("## Answer 1"):]
        for leak in ("D-A3-01", "rule_fired", "azure-integration-messaging", "SKILL.md",
                     "skill", "library", "common file", "[F-AZ-001", "```", "### Residency fit", "Decision record",
                     "with-1", "without", "Condition", "S3", "D2", "A3"):
            self.assertNotIn(leak.lower(), answers.lower(), leak)
        for leak in ("with-", "without", "condition", SCENARIO_ID, "skill"):
            self.assertNotIn(leak, sheet.lower() if leak in ("condition", "skill") else sheet, leak)
        bodies = re.split(r"^## Answer \d+\n", answers, flags=re.M)[1:]
        self.assertEqual(len(set(b.strip() for b in bodies)), 1, "the two conditions read the same once stripped")
        self.assertIn("(F-AZ-001, checked 2026-12-08)", answers)       # the citation keeps its value for dimension 5

    def test_the_sheet_carries_the_task_and_the_grading_fields(self):
        self.fill_numbered()
        self.assertEqual(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "5")[0], 0)
        sheet = self.sheet()
        for text in ("in the order they were raised", FIXED_LINE_START, "queue-based messaging style", "The ordering need",
                     "A residency value asserted", "Unsourced claims to watch for", "F-AZ-001: "):
            self.assertIn(text, sheet)
        self.assertNotIn("dist/", sheet)


class EntryPoint(ScenarioCase):
    """Each command through `python -m tools.library.cli` in a subprocess, on the dry scenario with the stub answer."""

    def run_module(self, *args):
        env = dict(os.environ, PYTHONPATH=str(REPO), PYTHONDONTWRITEBYTECODE="1")
        return subprocess.run([sys.executable, "-m", "tools.library.cli", *args, "--root", str(self.src)],
                              cwd=REPO, capture_output=True, text=True, encoding="utf-8", env=env)

    def test_prep_collect_and_grade_sheet_run_end_to_end(self):
        r = self.run_module("scenario-prep", str(self.scenario))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"about [0-9,]+ load tokens")
        stub = str(FIX / "answer-stub.md")
        for run_id in ("with-1", "with-2", "with-3", "without-1", "without-2", "without-3"):
            r = self.run_module("scenario-collect", str(self.scenario), run_id, stub)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r = self.run_module("scenario-collect", str(self.scenario), "with-1", stub)
        self.assertEqual(r.returncode, 2)
        self.assertEqual(len(r.stderr.strip().splitlines()), 1, r.stderr)
        r = self.run_module("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "20261211")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue((self.store / "grade-sheet-pass1.md").is_file())
        self.assertTrue((self.store / "grade-key-pass1.yml").is_file())
        for path in self.store.rglob("*"):
            if path.is_file():
                self.assertNotIn(b"\r\n", path.read_bytes(), path.name)


if __name__ == "__main__":
    unittest.main()
