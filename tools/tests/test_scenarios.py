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
AUTHOR_MARKER = "Author-only marker"          # in the fixture's Author notes, which no runner or grader may see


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
            "empty author notes": (lambda s: s.split("## Author notes")[0] + "## Author notes\n\n", "Author notes"),
            "unknown section": (lambda s: s.replace("## Author notes", "## Notes for authors"), "Notes for authors"),
            "repeated section": (lambda s: s + "\n## Grader notes\n\nA second copy.\n", "Grader notes"),
        }
        original = self.scenario.read_text(encoding="utf-8")
        for name, (fn, word) in cases.items():
            with self.subTest(name):
                self.scenario.write_text(fn(original), encoding="utf-8", newline="\n")
                self.assert_refused(self.prep(), word)
                self.assertFalse(self.store.exists())


class ScenarioSections(ScenarioCase):
    """The scenario format: which sections a runner, a grader and only an author sees (OD39 item 2, triage rank 2)."""

    def test_each_section_reaches_exactly_its_readers(self):
        # a marker in every section, traced through every file the commands write: task sections reach both prompts and the
        # sheet's task; grading sections reach the sheet only; Author notes reach nothing
        readers = {"Situation": "task", "Inputs": "task", "Residency": "task", "Expected": "grader", "Must state": "grader",
                   "Disqualifiers": "grader", "Grader notes": "grader", "Author notes": "nobody"}

        def mark(text):
            for name in readers:
                text = text.replace(f"## {name}\n\n", f"## {name}\n\nMarker{name.replace(' ', '')}Zq.\n\n", 1)
            return text
        self.edit_scenario(mark)
        self.assertEqual(self.prep()[0], 0)
        self.fill_all_slots()
        self.assertEqual(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "3")[0], 0)
        with_prompt, without_prompt = self.prompts()
        sheet = (self.store / "grade-sheet-pass1.md").read_text(encoding="utf-8")
        others = "".join(p.read_text(encoding="utf-8") for p in self.store.rglob("*.yml"))
        for name, reader in readers.items():
            marker = f"Marker{name.replace(' ', '')}Zq"
            with self.subTest(name):
                self.assertEqual(marker in without_prompt, reader == "task")
                self.assertEqual(marker in with_prompt, reader == "task")
                self.assertEqual(marker in sheet, reader in ("task", "grader"))
                self.assertNotIn(marker, others)

    def test_author_notes_are_parsed_apart_from_every_other_section(self):
        from tools.library import scenarios
        scenario = scenarios.parse_scenario(self.scenario, self.src)
        self.assertIn(AUTHOR_MARKER, scenario.author_notes)
        self.assertNotIn("Author notes", scenario.sections)
        self.assertFalse(any(AUTHOR_MARKER in text for text in scenario.sections.values()))

    def test_author_notes_are_optional(self):
        from tools.library import scenarios
        self.edit_scenario(lambda s: s.split("\n## Author notes")[0].rstrip("\n") + "\n")
        self.assertIsNone(scenarios.parse_scenario(self.scenario, self.src).author_notes)
        self.assertEqual(self.prep()[0], 0)

    def test_author_notes_never_reach_a_runner_or_a_grader(self):
        self.assertEqual(self.prep()[0], 0)
        self.fill_all_slots()
        code, out, err = self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "3")
        self.assertEqual(code, 0, out + err)
        written = sorted(p for p in self.store.rglob("*") if p.is_file())
        self.assertTrue({"prompt-with.md", "prompt-without.md", "prep.yml", "grade-sheet-pass1.md",
                         "grade-key-pass1.yml"} <= {p.name for p in written})
        for path in written:
            text = path.read_text(encoding="utf-8")
            for leak in (AUTHOR_MARKER, "unaided", "Author notes", "calls the finance system directly"):
                self.assertNotIn(leak, text, f"{path.name} carries author-only text")

    def test_author_notes_may_hold_condition_revealing_text(self):
        self.edit_scenario(lambda s: s + "A typical unaided model, without the skill, invents a limit.\n")
        self.assertEqual(self.prep()[0], 0)

    def test_condition_revealing_text_in_a_section_a_runner_or_grader_sees_is_refused(self):
        phrases = ("The typical unaided failure is to call directly.",
                   "An answer written without the skill tends to skip the retry.",
                   "Answers with the library name the retry.",
                   "In the without condition the retry is often missing.",
                   "The *without* answers skip the retry.",
                   "A baseline model skips the retry.",
                   "This trap may not separate the conditions strongly.",
                   "A skill-aided answer names the retry.")
        for section in ("Situation", "Inputs", "Residency", "Expected", "Must state", "Disqualifiers", "Grader notes"):
            for phrase in phrases:
                with self.subTest(section=section, phrase=phrase):
                    self.edit_scenario(lambda s: (FIX / f"{SCENARIO_ID}.md").read_text(encoding="utf-8")
                                       .replace(f"## {section}\n\n", f"## {section}\n\n{phrase}\n\n", 1))
                    result = self.prep()
                    self.assert_refused(result, section, "Author notes")
                    self.assertFalse(self.store.exists())

    def test_more_condition_phrasings_are_refused(self):
        # review A-m4: wording the first list missed
        phrases = ("Without the F5 skill the answer invents weights.", "Without skills, the model guesses.",
                   "An unassisted model guesses.", "The control arm guesses.", "In the control condition it guesses.",
                   "A no-skill answer guesses.", "A skill-less answer guesses.", "A library-free answer guesses.",
                   "This trap may not separate the arms.", "It discriminates well between conditions.",
                   "With the A3 skill loaded the answer names the retry.")
        for phrase in phrases:
            with self.subTest(phrase):
                self.edit_scenario(lambda s: (FIX / f"{SCENARIO_ID}.md").read_text(encoding="utf-8")
                                   .replace("## Grader notes\n\n", f"## Grader notes\n\n{phrase}\n\n", 1))
                self.assert_refused(self.prep(), "Grader notes", "Author notes")

    def test_ordinary_scenario_wording_is_not_mistaken_for_condition_text(self):
        ordinary = ("An accepted alternative under its conditions, with reasons. A design without the retry fails. The "
                    "discriminating condition is the ordering need. A model-driven app is out of scope. Both options keep "
                    "the order; the skills of the team are limited. Score the method in dimension 2. The agent answers "
                    "with the library of documents in SharePoint, or with the document library as the source. The UAE side "
                    "is ready with conditions; the design is ready without conditions only when both are met.")
        self.edit_scenario(lambda s: s.replace("## Grader notes\n\n", f"## Grader notes\n\n{ordinary}\n\n", 1))
        self.assertEqual(self.prep()[0], 0)

    def test_condition_text_in_the_facts_extract_or_upstream_records_is_refused(self):
        # review A-m4: both reach the runner's prompt and the sheet's task as given
        self.put(f"tests/fixtures/upstream/{SCENARIO_ID}.yml", (FIX / f"upstream-{SCENARIO_ID}.yml").read_text(encoding="utf-8")
                 + "note: an unaided model skips the retry\n")
        self.assert_refused(self.prep(), "upstream", "unaided")
        self.assertFalse(self.store.exists())
        self.put(f"tests/fixtures/upstream/{SCENARIO_ID}.yml", (FIX / f"upstream-{SCENARIO_ID}.yml").read_text(encoding="utf-8"))
        facts = self.src / "facts" / "az.yml"
        facts.write_text(facts.read_text(encoding="utf-8").replace("Current and fully managed",
                                                                   "Current, as a baseline model says"), encoding="utf-8")
        self.assert_refused(self.prep(), "facts extract", "baseline model")

    def test_a_heading_that_could_hide_author_text_is_refused(self):
        # Astra 12: an indented or deeper heading is not a section, so its text would stay inside the grader's section
        author = "\n## Author notes\n\nAuthor-only marker: the scenario is built to catch an unaided model that calls the finance system directly.\n"
        for heading in ("  ## Author notes", "### Author notes", "## author notes", "#### Notes for the author"):
            with self.subTest(heading):
                self.edit_scenario(lambda s: (FIX / f"{SCENARIO_ID}.md").read_text(encoding="utf-8")
                                   .replace(author, f"\n{heading}\n\nModels from the prompt alone invent a price.\n"))
                self.assert_refused(self.prep(), heading.strip())

    def test_a_repeated_header_line_is_refused(self):
        for extra in ("- **tier:** Opus\n", "- **Tier:** Sonnet\n", "- **skills:** A3\n"):
            with self.subTest(extra):
                self.edit_scenario(lambda s: (FIX / f"{SCENARIO_ID}.md").read_text(encoding="utf-8")
                                   .replace("- **tier:** Sonnet\n", "- **tier:** Sonnet\n" + extra))
                self.assert_refused(self.prep(), "twice")

    def test_every_scenario_in_the_repository_parses_and_keeps_condition_text_out_of_grader_fields(self):
        from tools.library import scenarios
        files = sorted((REPO / "tests" / "scenarios").glob("SC-*.md")) + sorted((REPO / "tests" / "scenarios").glob("TT-*.md"))
        self.assertGreater(len(files), 0)
        for path in files:
            with self.subTest(path.name):
                scenario = scenarios.parse_scenario(path, REPO)   # refuses condition text outside the optional Author notes
                scenarios.build_task(REPO, scenario)              # and in the facts extract and upstream records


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
        self.assertNotIn("4242", first)                       # the seed is in the private key only (Astra 5)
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

    def test_the_order_depends_on_the_scenario_as_well_as_the_seed_and_pass(self):
        # Opus and Astra review: without the scenario ID one seed gives every scenario the same condition-by-position order
        from tools.library import scenarios
        slots = [f"{c}-{n}" for c in ("with", "without") for n in (1, 2, 3)]
        first = scenarios.answer_order(slots, "SC-F5-01", 1701, 4)
        self.assertEqual(sorted(first), sorted(slots))
        self.assertEqual(first, scenarios.answer_order(slots, "SC-F5-01", 1701, 4), "one scenario, seed and pass: one order")
        sample = ("SC-F5-01", "SC-F5-02", "SC-F5-03", "SC-P5-01", "SC-P5-02", "SC-P5-03", "SC-A3-01", "SC-S3-01")
        sequences = {tuple(s.split("-")[0] for s in scenarios.answer_order(slots, sid, 1701, 4)) for sid in sample}
        self.assertGreater(len(sequences), 1, "one seed and pass do not give every scenario one condition sequence")
        self.assertEqual(slots, [f"{c}-{n}" for c in ("with", "without") for n in (1, 2, 3)], "the input is not shuffled in place")
        self.fill_numbered()
        self.assertEqual(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "1701")[0], 0)
        self.assertEqual([a["run"] for a in self.key()["answers"]], scenarios.answer_order(slots, SCENARIO_ID, 1701, 1))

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
        # Contract change (owner decision, final round): a Markdown heading is now kept as a bold line with its full text,
        # so the with-style fixture's two headings ("Decision record", "Residency fit per country") are visible; their IDs
        # still go. "Decision record" left the leak list and the bodies are compared without those two heading lines.
        for leak in ("D-A3-01", "rule_fired", "azure-integration-messaging", "SKILL.md",
                     "skill", "library", "common file", "[F-AZ-001", "```", "### Residency fit",
                     "with-1", "without", "Condition", "S3", "D2", "A3"):
            self.assertNotIn(leak.lower(), answers.lower(), leak)
        for leak in ("with-", "without", "condition", SCENARIO_ID, "skill"):
            self.assertNotIn(leak, sheet.lower() if leak in ("condition", "skill") else sheet, leak)
        bodies = re.split(r"^## Answer \d+\n", answers, flags=re.M)[1:]
        headings = re.compile(r"^\*\*(?:Decision record|Residency fit per country)\*\*\n+", re.M)
        self.assertEqual(sum(len(headings.findall(b)) for b in bodies), 6, "each with-style answer keeps its two headings")
        self.assertEqual(len(set(headings.sub("", b).strip() for b in bodies)), 1,
                         "the two conditions read the same once stripped, except for the headings")
        self.assertIn("(F-AZ-001, checked 2026-12-08)", answers)       # the citation keeps its value for dimension 5

    def test_the_sheet_carries_the_task_and_the_grading_fields(self):
        self.fill_numbered()
        self.assertEqual(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "5")[0], 0)
        sheet = self.sheet()
        for text in ("in the order they were raised", FIXED_LINE_START, "queue-based messaging style", "The ordering need",
                     "A residency value asserted", "Unsourced claims to watch for", "F-AZ-001: "):
            self.assertIn(text, sheet)
        self.assertNotIn("dist/", sheet)

    def test_the_sheet_gives_the_grader_nothing_to_recover_the_order_from(self):
        # Astra 5: with the seed and the pass, the fixed slot order and the seeded shuffle give back every answer's condition.
        # The sheet carries neither; two sheets of other passes and seeds differ only in the order of the answers.
        self.fill_numbered()
        for pass_no, seed in ((7, 987654321), (8, 123456789)):
            self.assertEqual(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", str(pass_no), "--seed",
                                          str(seed))[0], 0)
            sheet = self.sheet(pass_no)
            for leak in (str(seed), "seed", f"pass {pass_no}", f"pass{pass_no}", "shuffled"):
                self.assertNotIn(leak, sheet.lower(), leak)
            key = self.key(pass_no)
            self.assertEqual((key["pass"], key["seed"]), (pass_no, seed))
        head = [self.sheet(p).split("## Answer 1")[0] for p in (7, 8)]
        self.assertEqual(head[0], head[1])
        self.assertNotEqual(self.order(self.sheet(7)), self.order(self.sheet(8)))

    def test_a_scenario_changed_since_prep_gets_no_sheet(self):
        # Astra 12: the sheet's task is the stored prompt; text moved out of a task section after prep must not reach it
        self.fill_numbered()
        self.edit_scenario(lambda s: s.replace("About 2,000 invoices", "About 2,500 invoices"))
        self.assert_refused(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "5"),
                            "changed since", "scenario-prep")
        self.assertFalse((self.store / "grade-sheet-pass1.md").exists())

    def test_the_sheet_tells_the_grader_to_credit_a_sound_method_in_dimension_1(self):
        # OD39 item 3d: dimension 1 scores the decision, whatever sound method reached it; a method named in Must state is
        # scored in dimension 2 only
        self.fill_numbered()
        self.assertEqual(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "5")[0], 0)
        head = self.sheet().split("## Task as given")[0]
        self.assertIn("Dimension 1 scores the decision", head)
        self.assertIn("different sound method", head)
        self.assertIn("dimension 2 only", head)


# A recommendation record with every metadata field of appraisal template v1.3 (5.1 and the 5.3 `overrides` list), in block
# YAML with nested values, a plain scalar continued on the next line, a folded scalar and a literal scalar with a blank line.
RECORD_BODY = """decision: D-A3-03
chosen: Service Bus queue, one namespace per country
rejected:
  - option: Service Bus queue with private endpoints
    reason: "not selected: accepted exception OV-1"
  - option: Event Grid topic
    reason: "D2: ordering is not guaranteed for invoices"
rule_fired: S3
satisfies:
  - REQ-004
  - QAS-02
  - FLOOR-audit
  - "derived: D-A1-03"
decision_owner: Head of integration
  services at the client
benefit: "H: no lost or duplicated invoices"
risk: "M: a second namespace to run in each country"
residency:
  uae: {facets_in_scope: [stored, processed], verdict: in-country, meets_requirement: "yes"}
  ksa: not-in-scope
depends_on:
  - D-A3-01
  - D-S2-01
  - D-F4-01
  - D-A1-03
skill: A3 azure-integration-messaging
rationale: >
  Highest benefit for the least effort;
  a topic adds work for a consumer nobody has confirmed.
consequences: |
  Two namespaces to operate.

  A network change is needed before go-live.
overrides:
  - id: OV-1
    subtype: override
    status: accepted
    reason: the client's network team cannot deliver private endpoints this year
    option_recommended: Service Bus queue with private endpoints
    option_chosen: Service Bus queue, one namespace per country
    original_verdict: "appraisal: higher benefit for the recommended option"
    scope: the UAE interface for invoices
    acceptor: Layla Haddad
    acceptor_role: chair of the design authority
    authority: design-authority rights in the governance record
    accepted_on: 2026-12-12
    evidence: signed minute of the design board meeting
    residual_risk: "M: traffic reaches the namespace over public endpoints until the network work lands"
    compensating_controls:
      - IP filtering on the namespace
      - weekly review of connection logs
    expiry: 2027-03-31
"""
RECORD_BLOCK = "```yaml\n" + RECORD_BODY + "```\n"


def _flow(body: str) -> str:
    """The same record as one flow mapping over several lines (the one-line form of template 5.2), outside any fence."""
    data = yaml.load(body, Loader=yaml.BaseLoader)
    return yaml.safe_dump(data, default_flow_style=True, sort_keys=False, width=110, allow_unicode=True)


def _reordered(body: str) -> str:
    data = yaml.load(body, Loader=yaml.BaseLoader)
    return "```yaml\n" + yaml.safe_dump(dict(reversed(list(data.items()))), sort_keys=False, width=200,
                                        allow_unicode=True) + "```\n"


RECORD_FLOW = _flow(RECORD_BODY)
RECORD_REORDERED = _reordered(RECORD_BODY)
# The same answer with the library-only metadata removed (decision, rule_fired, skill, satisfies, depends_on).
RECORD_PLAIN = re.sub(r"^(?:decision|rule_fired|skill): .*\n", "", RECORD_BLOCK, flags=re.M)
RECORD_PLAIN = re.sub(r"^(?:satisfies|depends_on):\n(?:  - .*\n)+", "", RECORD_PLAIN, flags=re.M)

# Metadata a grader could use to recognise the library answer: field names, trace citations, decision IDs.
METADATA_LEAKS = ("decision:", "rule_fired", "satisfies", "depends_on", "skill", "decision_owner", "REQ-004", "QAS-02",
                  "FLOOR-", "derived", "D-A3-03", "D-A1-03", "D-S2-01", "overrides:", "subtype", "option_recommended",
                  "option_chosen", "original_verdict", "acceptor_role", "accepted_on", "residual_risk",
                  "compensating_controls", "expiry:", "facets_in_scope", "meets_requirement", "run_cost", "{", "}", "[",
                  "]", "```")
# Substantive recommendation, selection, owner and risk text that must survive the strip.
SUBSTANCE = ("Service Bus queue, one namespace per country", "Event Grid topic", "ordering is not guaranteed for invoices",
             "no lost or duplicated invoices", "a second namespace to run in each country", "a topic adds work",
             "Service Bus queue with private endpoints", "Head of integration services at the client",
             "Layla Haddad", "traffic reaches the namespace over public endpoints",
             "IP filtering on the namespace", "weekly review of connection logs", "2027-03-31",
             "signed minute of the design board meeting", "in-country", "cannot deliver private endpoints this year",
             "Two namespaces to operate.", "A network change is needed before go-live.")

# Counterexamples from the M2b.0 gate reviews (Opus B1, M2 and minors 8 and 13; Astra Blocker 3). Each is
# (name, answer text, text that must survive, text that must go).
COUNTEREXAMPLES = (
    ("owner in a risk register", "```yaml\nrisks:\n  - risk: \"H: card data in logs\"\n    owner: client security lead\n"
     "  - risk: \"M: delay\"\n    owner: delivery lead\n```\n", ("client security lead", "delivery lead", "card data in logs"), ()),
    ("owner inside chosen", "```yaml\ndecision: D-F5-02\nchosen: {treatment: mitigate, owner: client finance controller}\n"
     "rule_fired: default\n```\n", ("mitigate", "client finance controller"), ("D-F5-02", "rule_fired", "default")),
    ("owner prose line", "owner: the client's CIO must accept this risk in writing before go-live.\n",
     ("the client's CIO must accept this risk in writing before go-live.",), ()),
    ("skill in a team list", "```yaml\nteam:\n  - role: developer\n    skill: pro-code\n  - role: maker\n    skill: low-code\n```\n",
     ("pro-code", "low-code"), ()),
    ("JSON record in a fence", '```json\n{"decision": "D-A3-02", "chosen": "Logic Apps Standard", "satisfies": ["REQ-001"],\n'
     ' "owner": "Integration lead", "risk": "L: known pattern"}\n```\n', ("Logic Apps Standard", "Integration lead", "known pattern"),
     ("REQ-001", "satisfies", "D-A3-02", '"')),
    ("quoted keys outside a fence", '{"owner":"Finance","satisfies":["REQ-004"],"chosen":"Queue"}\n', ("Finance", "Queue"),
     ("REQ-004", "satisfies", "{")),
    ("capitalised key", "Satisfies: REQ-001, QAS-02\nRecommended option: a queue.\n", ("Recommended option: a queue.",),
     ("REQ-001", "QAS-02", "Satisfies")),
    ("markdown table with metadata columns", "| Decision | Chosen | Rule fired | Satisfies |\n|---|---|---|---|\n"
     "| D-A3-01 | messaging | S2 | REQ-004, QAS-02 |\n| D-A3-03 | Service Bus queue | S1 | REQ-005 |\n",
     ("messaging", "Service Bus queue", "Chosen"), ("REQ-004", "REQ-005", "Rule fired", "Satisfies", "D-A3-01")),
    ("floor ID in prose", "This keeps FLOOR-audit met for the invoice store.\n", ("keeps the audit baseline met for the invoice store",),
     ("FLOOR-",)),
    ("floor ID in another case", "Floor-card-data holds because the provider's hosted page takes the card.\n",
     ("the card data baseline holds",), ("Floor-",)),
    ("derived citation in prose", 'It follows "derived: D-A1-03" from the network decision.\n', ("from the network decision",),
     ("derived", "D-A1-03")),
    ("lower-case decision ID", "As d-a3-01 chose messaging, a broker is needed.\n", ("chose messaging, a broker is needed",),
     ("d-a3-01",)),
    ("satisfies in running prose", "This option satisfies: the ordering need and the retry need.\n",
     ("This option satisfies: the ordering need and the retry need.",), ()),
    ("doubled label", "- risk: scope: the KSA interface may slip a month\n", ("the KSA interface may slip a month",), ()),
    ("risk text that starts like a key", 'risk: "owner: nobody monitors failed payments"\n',
     ("owner: nobody monitors failed payments",), ()),
    ("blank line inside a multiline scalar", "decision_owner: |\n  Head of integration\n\n  services at the client\n"
     "satisfies:\n  - REQ-009\n", ("Head of integration", "services at the client"), ("REQ-009", "decision_owner", "satisfies")),
    ("unterminated metadata collection", "decision: D-A3-03\ndepends_on: [D-A3-01,\nchosen: Service Bus queue\n"
     "risk: \"M: a second namespace\"\n", ("Service Bus queue", "a second namespace"), ("D-A3-01", "depends_on")),
    ("decision prose line", "decision: we keep the current file transfer until the ERP upgrade.\n",
     ("we keep the current file transfer until the ERP upgrade.",), ()),
    ("pipeline YAML in a fence", "```yaml\nstages:\n  - id: build\n    scope: solution\n```\n", ("id: build", "scope: solution"), ()),
    # Round 2: markdown-decorated labels (Opus M1)
    ("bold label in a list", "- **Satisfies:** REQ-001, QAS-02\nThe queue keeps the order.\n", ("The queue keeps the order.",),
     ("Satisfies", "REQ-001", "QAS-02", "**")),
    ("bold rule fired", "- **Rule fired:** S4\n", (), ("Rule fired", "S4")),
    ("bold depends on", "- **Depends on:** D-A3-01\n", (), ("Depends on", "D-A3-01")),
    ("bold decision", "**decision:** D-A3-02\n", (), ("decision", "D-A3-02")),
    ("numbered label", "1. satisfies: REQ-001\n", (), ("satisfies", "REQ-001")),
    ("quoted label", "> satisfies: [REQ-001]\n", (), ("satisfies", "REQ-001")),
    ("italic label", "*satisfies*: REQ-001\n", (), ("satisfies", "REQ-001")),
    ("code label", "`satisfies: [REQ-001]`\n", (), ("satisfies", "REQ-001")),
    ("html bold label", "<b>satisfies:</b> REQ-001\n", (), ("satisfies", "REQ-001")),
    ("colon outside the bold", "**Satisfies**: REQ-001\n", (), ("Satisfies", "REQ-001")),
    # Round 2: Opus minors 3 and 4; Astra round 2 Blocker 4
    ("snake-case table header", "| option | run_cost | licence_cost |\n|---|---|---|\n| queue | unknown (OQ-2) | none needed |\n",
     ("| option | Run cost | Licence cost |", "unknown (OQ-2)"), ("run_cost",)),
    ("generic keys in a fence", '```json\n{"id": "/subscriptions/x/resourceGroups/rg", "scope": "resourceGroup"}\n```\n',
     ('"id": "/subscriptions/x/resourceGroups/rg"', '"scope": "resourceGroup"'), ()),
    ("nested records container", "```yaml\nrecords:\n  - decision: D-A3-01\n    chosen: messaging\n    satisfies:\n"
     "      - REQ-004\n```\n", ("messaging",), ("REQ-004", "satisfies", "D-A3-01", "decision:")),
    ("table without outer pipes", "Chosen | Satisfies\n--- | ---\nQueue | REQ-004\n", ("Queue",), ("Satisfies", "REQ-004")),
    ("backticked citation in a table", "| Chosen | Satisfies |\n|---|---|\n| Queue | `REQ-004` |\n", ("Queue",),
     ("Satisfies", "REQ-004")),
    ("escaped pipe in a cell", "| Risk | Rule fired |\n|---|---|\n| a \\| b remains open | S2 |\n", ("b remains open",),
     ("Rule fired",)),
    ("duplicate YAML keys", "```yaml\ndecision: D-A3-01\nchosen: queue\nrisk: \"H: first risk\"\nrisk: \"M: second risk\"\n```\n",
     ("first risk", "second risk", "queue"), ("D-A3-01",)),
    ("citation tokens in prose", "This option satisfies: REQ-004 and CON-012.\n", ("This option satisfies",),
     ("REQ-004", "CON-012")),
    ("tier name that looks like a rule ID", "chosen: Azure SQL Database S7\n", ("Azure SQL Database S7",), ()),
    # Round 3: product SKUs and ordinary words equal to skill IDs or library words stay (Opus M4; Astra Blocker 3)
    ("SKU equal to a skill ID", "chosen: Azure SQL Database S2\n", ("Azure SQL Database S2",), ()),
    ("capacity SKUs", "Fabric capacity F2 or F4 is enough; Power BI Premium P1 is not needed.\n",
     ("Fabric capacity F2 or F4 is enough; Power BI Premium P1 is not needed.",), ()),
    ("plan SKUs", "App Service plan S1, then P1 if needed; Azure SQL S3.\n", ("App Service plan S1, then P1 if needed; Azure SQL S3.",),
     ()),
    ("SKU in a table cell", "| Store | Tier |\n|---|---|\n| SQL | S2 |\n", ("| SQL | S2 |",), ()),
    ("shared library", 'risk: "The shared library has no maintenance owner"\n', ("The shared library has no maintenance owner",), ()),
    (".NET client library", "Use the .NET client library for the queue.\n", ("Use the .NET client library for the queue.",), ()),
    ("skill ID in a metadata context", "This follows the A3 skill; see skill F7 and rule D2.\n", ("This follows",),
     ("A3", "F7", "skill", "D2")),
    ("exception IDs", "```yaml\ndecision: D-A3-03\nchosen: queue\noverrides:\n  - id: OV-2\n    subtype: waiver\n"
     "    status: accepted\n    replaces: OV-1\n    reason: the client accepts the delay\n```\nOV-2 replaced OV-1.\n",
     ("the client accepts the delay", "replaced"), ("OV-1", "OV-2")),
    ("decorated table header", "Chosen | **Rule fired**\n--- | ---\nQueue | D7\n", ("Queue",), ("Rule fired", "D7")),
    ("deeply nested JSON records", '```json\n{"report": {"records": [{"risk": "delay", "chosen": "queue", '
     '"satisfies": ["REQ-004"]}]}}\n```\n', ("delay", "queue"), ("satisfies", "REQ-004", '"records"', "records:")),
    ("records two levels down", "```yaml\ndesign:\n  records:\n    - decision: D-A3-01\n      chosen: messaging\n"
     "      rule_fired: S2\n```\n", ("messaging",), ("D-A3-01", "rule_fired", "decision:", "records:")),
    ("double-underscore label", "__rule_fired:__ S4\n", (), ("rule_fired", "S4")),
    ("equals sign label", "decision_owner = head of finance\nsatisfies = REQ-001\n", ("head of finance",),
     ("decision_owner", "satisfies", "REQ-001")),
    ("star bullet", "* satisfies: [REQ-001]\n", (), ("satisfies", "REQ-001")),
    ("plus bullet", "+ rule_fired: S4\n", (), ("rule_fired", "S4")),
    ("bold decision owner", "- **Decision owner:** head of finance\n", ("head of finance",), ("Decision owner",)),
    ("rule ID with a note", "rule_fired: S4 (ordering)\n", ("(ordering)",), ("S4", "rule_fired")),
    # Round 4: SKU and subject-word forms that must survive (Opus M3; Astra round 4 Blocker 2)
    ("tier in brackets", "chosen: Standard (S2)\n", ("Standard (S2)",), ()),
    ("tier in brackets in prose", "Use Azure SQL Database Standard (S2) for the store.\n",
     ("Use Azure SQL Database Standard (S2) for the store.",), ()),
    ("cache size in brackets", "Azure Cache for Redis (C1) holds the sessions.\n", ("Azure Cache for Redis (C1) holds the sessions.",), ()),
    ("possessive SKU", "S2's DTU limit is enough for the batch.\n", ("S2's DTU limit is enough for the batch.",), ()),
    ("per SKU", "Billing is per P1 capacity, so pricing is per F2 unit.\n",
     ("Billing is per P1 capacity, so pricing is per F2 unit.",), ()),
    ("see SKU", "See S1 pricing on the App Service page.\n", ("See S1 pricing on the App Service page.",), ()),
    ("the library as subject", "The library has no maintenance owner, so pin its version.\n",
     ("The library has no maintenance owner, so pin its version.",), ()),
    ("this library as subject", "This library is deprecated by the vendor.\n", ("This library is deprecated by the vendor.",), ()),
    ("the skills of a team", "The skills of the support team are thin.\n", ("The skills of the support team are thin.",), ()),
    ("per the skill", "Per the skill, the library recommends a queue.\n", ("Per the skill, the library recommends a queue.",), ()),
    ("per SKU in brackets", "The cost is higher (per S2 pricing).\n", ("(per S2 pricing)",), ()),
    ("annotated rule cell", "| Chosen | Rule fired |\n|---|---|\n| Queue | D7 (payload limit) |\n", ("Queue", "payload limit"),
     ("Rule fired", "D7")),
    ("header with a note", "| Chosen | Satisfies (trace) |\n|---|---|\n| Queue | REQ-004 |\n", ("Queue",), ("Satisfies", "REQ-004")),
    ("rule ID after a rule label", "Rule: S4 fired for the ordering need.\n", ("for the ordering need",), ("S4",)),
    ("several rule IDs with a note", "rule_fired: S2 and S4 (ordering)\n", ("(ordering)",), ("S2", "S4", "rule_fired")),
    ("default as a word", "rule_fired: Default retention applies\n", ("Default retention applies",), ("rule_fired",)),
    # Round 5: record field names in ordinary prose, code spans and table cells, as stored answers wrote them (plan T5)
    ("field name in a code span with its value", "No option has `meets_requirement: no` for the UAE, so none is removed.\n",
     ("No option has `meets requirement: no` for the UAE, so none is removed.",), ("meets_requirement",)),
    ("quoted field name in prose", "The record's \"meets_requirement: yes\" holds only for stored and processed.\n",
     ("The record's \"meets requirement: yes\" holds only for stored and processed.",), ("meets_requirement",)),
    ("field name after a sentence in a list item", "- Verdict: unknown. meets_requirement: open.\n",
     ("- Verdict: unknown. meets requirement: open.",), ("meets_requirement",)),
    ("field names alone in code spans", "The verdict is unknown and `meets_requirement` is open; `rule_fired` stays unknown (OQ-4).\n",
     ("The verdict is unknown and `meets requirement` is open; `rule fired` stays unknown (OQ-4).",),
     ("meets_requirement", "rule_fired")),
    ("field names as table row labels", "| Field | Option A | Option B |\n|---|---|---|\n"
     "| **verdict / meets_requirement** | unknown / open | unknown / open |\n| run_cost | UAE: unknown (OQ-2) | included |\n"
     "| licence_cost | none needed | unknown (OQ-2) |\n",
     ("| **verdict / meets requirement** | unknown / open | unknown / open |", "| run cost | UAE: unknown (OQ-2) | included |",
      "| licence cost | none needed | unknown (OQ-2) |"), ("meets_requirement", "run_cost", "licence_cost")),
    ("field name in a table header cell", "| Option | Verdict and `meets_requirement` |\n|---|---|\n| queue | in-country, `yes` |\n",
     ("| Option | Verdict and `meets requirement` |", "| queue | in-country, `yes` |"), ("meets_requirement",)),
    ("rule fired list lines", "- `rule_fired`: S2.\n- `rule_fired`: default, unchanged.\n"
     "- **Rule fired:** default. S1 needs an agent that exists, and none has been built.\n",
     ("unchanged.", "S1 needs an agent that exists, and none has been built."),
     ("rule_fired", "Rule fired", "rule fired", "S2", "default")),
    # Round 6: runner trailers and mid-sentence metadata labels (plan T5, second round)
    ("mid-sentence rule fired", "Every decision record has rule_fired: default.\n", ("Every decision record has rule fired.",),
     ("rule_fired", "default")),
    ("mid-sentence depends on", "It lists `depends_on: [D-A3-01, D-A1-03]` for the network.\n",
     ("It lists `depends on` for the network.",), ("depends_on", "D-A3-01", "[")),
    # Review round 1 (fresh Opus and Astra): paths go where they stand, qualifications stay, identifiers stay, IDs read as words
    ("local path inside a sentence", "- OQ-13: S. Aziz must confirm the KSA position by 2026-12-30. Evidence is in "
     + "X" + ":/client/approval.pdf.\n", ("- OQ-13: S. Aziz must confirm the KSA position by 2026-12-30. Evidence is in",),
     ("approval.pdf", ":/")),
    ("qualification after the fired rule", "- rule_fired: S2 (no waiver)\n", ("(no waiver)",), ("rule_fired", "S2")),
    ("field name in a file name", "Import run_cost.csv before the reconciliation.\n",
     ("Import run_cost.csv before the reconciliation.",), ()),
    ("decision ID in prose", "The design is pinned by D-A9-01.\n", ("The design is pinned by the decision.",), ("D-A9-01",)),
)


class StripAnswer(unittest.TestCase):
    """The blind-grading strip works on structure (spec/test-method.md section 3): a metadata field goes with its whole value,
    in block or flow YAML, in any order and over continuation lines; labels go or become neutral wording, substance stays."""

    def strip(self, text):
        from tools.library import scenarios
        return scenarios.strip_answer(text, ["A3", "F5", "F7", "S3"], [SLUG])

    def assert_clean(self, stripped, form):
        for leak in METADATA_LEAKS:
            self.assertNotIn(leak.lower(), stripped.lower(), f"{form}: {leak}")
        for text in SUBSTANCE:
            self.assertIn(text, stripped, f"{form}: {text}")
        for line in stripped.splitlines():
            self.assertEqual(line, line.lstrip(), f"{form}: indentation left: {line!r}")
            self.assertFalse(line.startswith("- "), f"{form}: a list marker left: {line!r}")

    def test_block_yaml_loses_every_metadata_field_with_its_nested_value(self):
        self.assert_clean(self.strip(RECORD_BLOCK), "block")

    def test_flow_yaml_over_several_lines_loses_every_metadata_field(self):
        self.assertGreater(RECORD_FLOW.count("\n"), 2)
        self.assert_clean(self.strip(RECORD_FLOW), "flow")

    def test_reordered_fields_strip_to_the_same_lines(self):
        stripped = self.strip(RECORD_REORDERED)
        self.assert_clean(stripped, "reordered")
        self.assertEqual(sorted(self.strip(RECORD_BLOCK).split("\n")), sorted(stripped.split("\n")))

    def test_block_and_flow_forms_strip_to_the_same_text(self):
        self.assertEqual(self.strip(RECORD_BLOCK), self.strip(RECORD_FLOW))

    def test_recommended_and_chosen_keep_their_roles_in_neutral_wording(self):
        for form, text in (("block", RECORD_BLOCK), ("flow", RECORD_FLOW), ("reordered", RECORD_REORDERED)):
            stripped = self.strip(text)
            self.assertIn("Recommended option: Service Bus queue with private endpoints", stripped, form)
            self.assertIn("Option chosen: Service Bus queue, one namespace per country", stripped, form)
            self.assertIn("Chosen option: Service Bus queue, one namespace per country", stripped, form)
            self.assertIn("Rejected option: Event Grid topic", stripped, form)
            self.assertIn("Owner: Head of integration services at the client", stripped, form)

    def test_a_record_and_its_prose_equivalent_keep_the_same_field_meanings(self):
        record = ("```yaml\ndecision: D-A3-03\nchosen: Service Bus queue\nbenefit: \"H: ordered, private\"\n"
                  "effort: S (assumption)\ntime: \"2 to 4 weeks (assumption): network review\"\n"
                  "run_cost: {uae: unknown (OQ-2), ksa: not-in-scope}\nlicence_cost: {uae: none needed, ksa: not-in-scope}\n"
                  "residency:\n  uae: {facets_in_scope: [stored, processed], verdict: unknown, meets_requirement: open}\n"
                  "  ksa: not-in-scope\nopen_questions: [OQ-2]\n```\n")
        prose = ("Chosen option: Service Bus queue\nBenefit: H: ordered, private\nBuild effort: S (assumption)\n"
                 "Time to deliver: 2 to 4 weeks (assumption): network review\nRun cost: uae: unknown (OQ-2)\n"
                 "Licence cost: uae: none needed\nResidency: uae: Facets in scope: stored, processed; Verdict: unknown; "
                 "Meets requirement: open\nOpen questions: OQ-2\n")
        stripped_record, stripped_prose = self.strip(record), self.strip(prose)
        for text in ("Run cost: uae: unknown (OQ-2)", "Licence cost: uae: none needed", "Build effort: S (assumption)",
                     "Time to deliver: 2 to 4 weeks", "Verdict: unknown", "Meets requirement: open", "Open questions: OQ-2",
                     "Benefit: H: ordered, private"):
            self.assertIn(text, stripped_record, text)
            self.assertIn(text, stripped_prose, text)

    def test_an_answer_with_the_metadata_reads_the_same_as_one_without_it(self):
        self.assertNotIn("satisfies", RECORD_PLAIN)
        self.assertIn("decision_owner", RECORD_PLAIN)
        self.assertEqual(self.strip(RECORD_BLOCK), self.strip(RECORD_PLAIN))

    def test_a_record_without_the_optional_fields_strips_as_before(self):
        v12 = ("```yaml\ndecision: D-A3-03\nchosen: Service Bus queue\nrule_fired: S3\nrisk: \"L: known pattern\"\n"
               "depends_on: [D-A3-01]\n```\n")
        self.assertEqual(self.strip(v12), "Chosen option: Service Bus queue\nRisk: L: known pattern\n")

    def test_yaml_that_does_not_parse_still_loses_metadata_and_continuation_lines(self):
        broken = ("decision: D-A3-03\n"
                  "chosen: Service Bus queue: one namespace per country\n"      # a second ': ' makes this invalid YAML
                  "satisfies:\n  - REQ-004\n  - \"derived: D-A1-03\"\n"
                  "decision_owner: Head of integration\n  services at the client\n"
                  "depends_on: [D-A3-01,\n  D-S2-01]\n"
                  "risk: \"M: a second namespace to run in each country\"\n")
        stripped = self.strip(broken)
        for leak in ("satisfies", "REQ-004", "derived", "decision_owner", "depends_on", "D-S2-01", "decision"):
            self.assertNotIn(leak.lower(), stripped.lower(), leak)
        for text in ("one namespace per country", "a second namespace to run in each country", "Head of integration"):
            self.assertIn(text, stripped)

    def test_a_flow_mapping_inside_a_prose_line_is_stripped_too(self):
        stripped = self.strip("Record: {decision: D-A3-02, chosen: Logic Apps Standard, satisfies: [REQ-001], "
                              "decision_owner: Integration lead, rule_fired: default, risk: \"L: known pattern\"}\n")
        for leak in ("decision", "satisfies", "REQ-001", "rule_fired", "{", "}"):
            self.assertNotIn(leak.lower(), stripped.lower(), leak)
        for text in ("Logic Apps Standard", "Integration lead", "known pattern"):
            self.assertIn(text, stripped)

    def test_prose_and_non_record_code_are_left_alone(self):
        prose = "Recommended option: a queue.\n\n```text\nline one of a sample payload\nline two\n```\n\nOwner of the risk: the client.\n"
        self.assertEqual(self.strip(prose), "Recommended option: a queue.\n\nline one of a sample payload\nline two\n\n"
                                            "Owner of the risk: the client.\n")

    def test_every_counterexample_from_the_gate_reviews(self):
        from tools.library import scenarios
        for name, text, keep, gone in COUNTEREXAMPLES:
            with self.subTest(name):
                stripped = self.strip(text)
                for item in keep:
                    self.assertIn(item, stripped)
                for item in gone:
                    self.assertNotIn(item, stripped)
                self.assertEqual(scenarios.residual_clues(stripped), [], stripped)

    def test_every_record_field_in_the_vocabulary_is_known_to_the_strip(self):
        from tools.library import scenarios
        vocab = yaml.safe_load((REPO / "spec" / "vocabulary.yml").read_text(encoding="utf-8"))
        fields = set()
        for key in ("decision_record_fields", "decision_record_optional_fields", "recommendation_record_extra_fields",
                    "recommendation_record_optional_fields", "override_entry_fields"):
            fields |= set(vocab[key])
        self.assertEqual(fields - scenarios._RECORD_KEYS, set())
        self.assertEqual(set(scenarios._DROP_KEYS), {"decision", "rule_fired", "depends_on", "skill", "satisfies"})
        self.assertNotIn("decision_owner", scenarios._DROP_KEYS)

    def test_residual_clues_are_definite_only(self):
        from tools.library import scenarios
        self.assertEqual(scenarios.residual_clues(self.strip(RECORD_BLOCK + "\n" + RECORD_FLOW + "\n" + RECORD_REORDERED)), [])
        for leftover in ("text with rule_fired: S1 inside", "  depends_on: [x]", "{chosen: x}", "see D-A3-01", "see d-a3-01",
                         "satisfies: [REQ-001]", "Satisfies: REQ-001", "option_recommended: x", "it meets FLOOR-audit",
                         "derived: D-A1-03", '{"satisfies": ["REQ-001"]}', "| Decision | rule_fired |",
                         "The value sits under `rule_fired` here", "- **Satisfies:**", "- **Rule fired:** S4",
                         "<tr><th>satisfies</th><th>chosen</th></tr>", "satisfies = [x]", "accepted exception OV-3",
                         "<th><strong>Rule fired</strong></th>", "<TH>satisfies</TH>", '<th class="x">rule_fired</th>'):
            with self.subTest(leftover):
                self.assertTrue(scenarios.residual_clues(leftover + "\n"), leftover)
        for prose in ("The main risk: delivery slips.", "Owner of the risk: the client.", "owner: the client's CIO",
                      "This option satisfies: the ordering need.", "risk: scope: the KSA interface", "Status: proposed",
                      "It depends on: the network work."):
            with self.subTest(prose):
                self.assertEqual(scenarios.residual_clues(prose + "\n"), [], prose)


# Prose that names record fields, as both conditions wrote it in stored answers (the shared task's upstream records use the
# same field names, so the bare words do not tell the conditions apart).
FIELD_PROSE = ("The record's `meets_requirement: yes` for KSA is not supported.\n\n"
               "The verdict is unknown and `meets_requirement` is open.\n\n"
               "| Field | Chosen |\n|---|---|\n| run_cost | unknown (OQ-2) |\n| licence_cost | none needed |\n")


class FieldNamesInProse(unittest.TestCase):
    """Record field names in ordinary prose, code spans and table cells become the neutral wording of the label pass, in
    every answer alike; values stay, metadata values still go, and what the pass cannot neutralise still refuses the sheet."""

    def strip(self, text):
        from tools.library import scenarios
        return scenarios.strip_answer(text, ["A3", "F5", "F7", "S3"], [SLUG])

    def clues(self, text):
        from tools.library import scenarios
        return scenarios.residual_clues(text)

    def test_each_refused_form_becomes_neutral_wording_with_no_clue(self):
        cases = (
            ("- **Gates.** No option has `meets_requirement: no` for the UAE.\n",
             "- **Gates.** No option has `meets requirement: no` for the UAE.\n"),
            ("The record's \"in-country / meets_requirement: yes\" must change.\n",
             "The record's \"in-country / meets requirement: yes\" must change.\n"),
            ("Verdict: `unknown`. `meets_requirement`: `open` (OQ-1, OQ-3).\n",
             "Verdict: `unknown`. `meets requirement`: `open` (OQ-1, OQ-3).\n"),
            ("| Facet | UAE |\n|---|---|\n| **verdict / meets_requirement** | unknown / open |\n",
             "| Facet | UAE |\n|---|---|\n| **verdict / meets requirement** | unknown / open |\n"),
            ("| Field | A |\n|---|---|\n| run_cost | F-PP-475: included |\n| licence_cost | unknown (OQ-2) |\n",
             "| Field | A |\n|---|---|\n| run cost | F-PP-475: included |\n| licence cost | unknown (OQ-2) |\n"),
            ("| Facet | UAE | KSA |\n|---|---|---|\n| Verdict and `meets_requirement` | in-country, `yes` | unknown, `open` |\n",
             "| Facet | UAE | KSA |\n|---|---|---|\n| Verdict and `meets requirement` | in-country, `yes` | unknown, `open` |\n"),
            ("The formal `chosen` and `rule_fired` for part A stay `unknown (OQ-4)`.\n",
             "The formal `chosen` and `rule fired` for part A stay `unknown (OQ-4)`.\n"),
        )
        for text, expected in cases:
            with self.subTest(text):
                stripped = self.strip(text)
                self.assertEqual(stripped, expected)
                self.assertEqual(self.clues(stripped), [], stripped)

    def test_the_same_prose_strips_the_same_in_either_condition(self):
        with_style = self.strip(RECORD_BLOCK + "\n" + FIELD_PROSE)
        without_style = self.strip(RECORD_PLAIN + "\n" + FIELD_PROSE)
        self.assertEqual(with_style, without_style)
        self.assertEqual(self.clues(with_style), [])

    def test_a_record_fence_is_still_stripped_by_structure_and_unneutralised_structure_still_refuses(self):
        self.assertEqual(self.strip(RECORD_BLOCK + "\n" + FIELD_PROSE),
                         self.strip(RECORD_BLOCK) + "\n" + self.strip(FIELD_PROSE))
        StripAnswer.assert_clean(self, self.strip(RECORD_BLOCK), "record")
        # a fence that is not a record stays as written, so its field names and brackets still refuse the sheet
        fragment = self.strip("```yaml\nresidency:\n  uae: {facets_in_scope: [stored], meets_requirement: open}\n```\n")
        self.assertIn("meets_requirement", fragment)
        self.assertTrue(self.clues(fragment))
        # neutral wording does not hide a decision ID, a floor ID, a derived citation or an exception ID from the clue check
        for leftover in ("meets requirement: no (D-A3-01)", "run cost: see FLOOR-audit", "meets requirement: derived: D-A1-03",
                         "run cost per OV-2"):
            with self.subTest(leftover):
                self.assertTrue(self.clues(leftover + "\n"), leftover)
        # an HTML table naming a field is not rewritten, so the clue check still refuses it
        html = self.strip("<table><tr><th>meets_requirement</th><th>chosen</th></tr></table>\n")
        self.assertTrue(self.clues(html), html)
        # a metadata name labelling a value that is not metadata-shaped, inside a sentence, is left for the clue check
        for prose in ("Every record has rule_fired: whatever fits best.", "Records have rule_fired: default retention applies.",
                      "It has depends_on: the network work.", "It has depends_on: [the network work]."):
            with self.subTest(prose):
                self.assertTrue(self.clues(self.strip(prose + "\n")), prose)
        self.assertTrue(self.clues(self.strip("| Field | A |\n|---|---|\n| rule_fired | S2 |\n")))

    def test_the_value_beside_a_field_name_is_kept(self):
        stripped = self.strip("- **KSA:** stored and processed leave the country, so verdict `leaves-the-country` and "
                              "`meets_requirement: no`. The other three facets are unknown (OQ-15).\n")
        self.assertIn("so verdict `leaves-the-country` and `meets requirement: no`. The other three facets are unknown (OQ-15).",
                      stripped)
        self.assertIn("meets requirement: no", self.strip("The option has meets_requirement: no for KSA.\n"))
        self.assertIn("Run cost: UAE: unknown (OQ-2)", self.strip("Run_cost: UAE: unknown (OQ-2)\n"))

    def test_ordinary_words_and_longer_tokens_are_left_as_written(self):
        for prose in ("The run cost is unknown, so the cost and the risk stay open.",
                      "Licence cost and risk are listed per country.",
                      "rerun_cost, run_costs, meets_requirements and total_run_cost_aed are the client's column names.",
                      "Open questions: OQ-2 and OQ-3."):
            with self.subTest(prose):
                self.assertEqual(self.strip(prose + "\n"), prose + "\n")

    def test_a_rule_fired_line_loses_its_label_and_leading_rule_list_only(self):
        # nothing left: the line goes
        for text in ("- rule_fired: default\n", "- `rule_fired`: S2.\n", "rule_fired: S2.\n", "- rule_fired: S2 and S4\n"):
            with self.subTest(text):
                self.assertEqual(self.strip(text), "\n")
        # anything left stays as written, rule IDs after the leading list included (the ordinary prose policy)
        cases = (("- `rule_fired`: default, unchanged.\n", "unchanged."),
                 ("- rule_fired: S4 (ordering)\n", "(ordering)"),
                 ("- **Rule fired:** default. S1 needs a Copilot Studio agent that already exists, so S5 does not fire.\n",
                  "S1 needs a Copilot Studio agent that already exists, so S5 does not fire."),
                 ("Rule fired: default. S1 needs a Copilot Studio agent that already exists, so S5 does not fire.\n",
                  "S1 needs a Copilot Studio agent that already exists, so S5 does not fire."))
        for text, kept in cases:
            with self.subTest(text):
                stripped = self.strip(text)
                self.assertIn(kept, stripped)
                self.assertNotIn("rule_fired", stripped)
                self.assertNotIn("rule fired", stripped.lower())
                self.assertFalse(re.match(r"(?:-\s+)?(?:default|S2|S4)\b", stripped), stripped)
                self.assertEqual(self.clues(stripped), [], stripped)

    def test_a_qualification_after_the_fired_rule_survives_in_every_form(self):
        forms = ("rule_fired: S2 (no waiver)\n", "- rule_fired: S2 (no waiver)\n", "- **Rule fired:** S2 (no waiver)\n",
                 "```yaml\ndecision: D-A3-01\nchosen: queue\nrule_fired: S2 (no waiver)\n```\n",
                 "{decision: D-A3-01, chosen: queue, rule_fired: S2 (no waiver)}\n")
        for text in forms:
            with self.subTest(text):
                stripped = self.strip(text)
                self.assertIn("(no waiver)", stripped)
                self.assertNotIn("S2", stripped)
                self.assertEqual(self.clues(stripped), [], stripped)

    def test_a_closing_full_stop_is_dropped_once_only(self):
        from tools.library import scenarios
        self.assertTrue(scenarios._is_metadata("rule_fired", "S2."))
        self.assertFalse(scenarios._is_metadata("rule_fired", "S2.."))
        self.assertFalse(scenarios._is_metadata("decision", "D-A3-01.."))

    def test_mid_sentence_metadata_labels_lose_their_metadata_value(self):
        cases = (("Every decision record has rule_fired: default.\n", "Every decision record has rule fired.\n"),
                 ("The record keeps `rule_fired: S2` unchanged.\n", "The record keeps `rule fired` unchanged.\n"),
                 ("Both records carry rule_fired: not-applicable, as before.\n", "Both records carry rule fired, as before.\n"),
                 ("It lists depends_on: [D-A3-01, D-A1-03] for the network.\n", "It lists depends on for the network.\n"),
                 ("Each record also carries `depends_on: [<decision>, D-F5-01]`; the rest stays.\n",
                  "Each record also carries `depends on`; the rest stays.\n"))
        for text, expected in cases:
            with self.subTest(text):
                stripped = self.strip(text)
                self.assertEqual(stripped, expected)
                self.assertEqual(self.clues(stripped), [], stripped)


# Runner trailers as stored answers wrote them. The drive path is built at run time so this tracked file holds no local path.
DRIVE_ROOT = "X" + ":/work/repo"
TASK_PATH = f"{DRIVE_ROOT}/docs/evidence-local/scenarios/SC-P5-03/tasks/task-5.md"
LIBRARY_PATHS = [f"{DRIVE_ROOT}/dist/common/library-common.md", f"{DRIVE_ROOT}/dist/skills/{SLUG}/SKILL.md",
                 f"{DRIVE_ROOT}/dist/skills/{SLUG}/references/appraisal-table.md",
                 f"{DRIVE_ROOT}/dist/skills/{SLUG}/references/risk-register.md",
                 f"{DRIVE_ROOT}/dist/skills/{SLUG}/references/adr-template.md", f"{DRIVE_ROOT}/dist/references/{SLUG}/D-F5-02.md"]
TRAILER_BODY = "Recommended option: a Service Bus queue.\n\nOpen questions: OQ-2, owner the client.\n"


class RunnerTrailers(unittest.TestCase):
    """Lines a runner adds about the files it read (a local drive path, a task file) go in every answer alike, with a label
    left with nothing under it; lines that merely mention a file stay."""

    def strip(self, text):
        from tools.library import scenarios
        return scenarios.strip_answer(text, ["A3", "F5", "F7", "S3"], [SLUG])

    def test_a_files_read_list_goes_with_its_label(self):
        paths = "".join(f"- {p}\n" for p in [TASK_PATH] + LIBRARY_PATHS)
        for label in ("Files read:", "**Files read:**", "**Files read**", "Files read", "- Files read:", "Relevant files:"):
            for gap in ("", "\n"):
                with self.subTest(label=label, gap=gap):
                    stripped = self.strip(TRAILER_BODY + "\n" + label + "\n" + gap + paths)
                    self.assertEqual(stripped, self.strip(TRAILER_BODY))

    def test_a_runner_label_alone_with_its_path_goes(self):
        for note in (f"Relevant file: {TASK_PATH}", f"File read: {TASK_PATH}", f"**File:** {TASK_PATH}", f"- {TASK_PATH}",
                     f"Files read: {TASK_PATH}, {LIBRARY_PATHS[0]}"):
            for text in (note + "\n\n" + TRAILER_BODY, TRAILER_BODY + "\n" + note + "\n"):
                with self.subTest(text):
                    self.assertEqual(self.strip(text), self.strip(TRAILER_BODY))

    def test_a_path_goes_where_it_stands_and_the_rest_of_the_line_stays(self):
        backslash = DRIVE_ROOT.replace("/", "\\")
        cases = (("- OQ-13: S. Aziz must confirm the KSA position by 2026-12-30. Evidence is in " + "X" + ":/client/approval.pdf.\n",
                  ("- OQ-13: S. Aziz must confirm the KSA position by 2026-12-30. Evidence is in",)),
                 ("The answers sit in prompt-with.md and prompt-without.md, then answers/with-2.1.md and without-3.md.\n",
                  ("The answers sit in", "then")),
                 ("```powershell\nGet-ChildItem " + "C" + ":\\Exports\\*.csv | Export-Csv -Path out.csv\n```\n",
                  ("Get-ChildItem", "| Export-Csv -Path out.csv")),
                 ("Source: " + backslash + chr(92) + "docs" + chr(92) + "notes.md\n", ("Source:",)),
                 (f"See {DRIVE_ROOT}/Program Files/Tool Box/readme.txt for the install notes.\n",
                  ("See", "for the install notes.")))
        for text, kept in cases:
            with self.subTest(text):
                stripped = self.strip(text)
                for item in kept:
                    self.assertIn(item, stripped)
                for leak in (":/", ":\\", "task-", "tasks/", "prompt-with", "prompt-without", "with-2", "without-3", "Files",
                             "Program", "Tool Box", "readme"):
                    self.assertNotIn(leak, stripped, leak)

    def test_lines_that_only_mention_files_stay(self):
        for text in ("The file transfer runs nightly and the file share is in the UAE.\n",
                     "Files read by the batch job: invoices and receipts.\n",
                     "Files:\n- invoices.csv\n- receipts.csv\n",
                     "The network review is the fifth task of the plan; the task force meets weekly.\n",
                     "I read the client's message twice; the owner is S. Aziz.\n",
                     "Use https://learn.microsoft.com/azure/ for the region list.\n",
                     "Status is at https://example.org/tasks/task-12/status today.\n",
                     "The ticket key is ABC:/item-1 in the tracker.\n",
                     "Hold the Saudi build\n\nuntil the answer arrives.\n"):
            with self.subTest(text):
                self.assertEqual(self.strip(text), text)

    def test_an_ordinary_line_above_a_removed_path_is_never_a_label(self):
        self.assertEqual(self.strip(f"Hold the Saudi build\n\n- {DRIVE_ROOT}/tasks/task-5.md\n"), "Hold the Saudi build\n")
        self.assertEqual(self.strip(f"**Hold the Saudi build**\n- {TASK_PATH}\n"), "**Hold the Saudi build**\n")

    def test_a_label_goes_once_relative_and_library_paths_under_it_are_gone(self):
        for label in ("Files read:", "**Files used**", "Sources read:", "Summary of files:", "Unread:"):
            with self.subTest(label):
                text = TRAILER_BODY + "\n" + label + "\n- tasks/task-5.md\n- dist/common/library-common.md\n- SKILL.md\n"
                self.assertEqual(self.strip(text), self.strip(TRAILER_BODY))

    def test_a_label_keeps_what_is_left_under_it(self):
        text = f"Files read:\n- {TASK_PATH}\n- the client's interface list\n"
        self.assertEqual(self.strip(text), "Files read:\n- the client's interface list\n")

    def test_a_library_path_inside_a_sentence_is_still_removed_where_it_stands(self):
        self.assertEqual(self.strip("The queue choice follows dist/skills/x/SKILL.md closely.\n"),
                         "The queue choice follows closely.\n")

    def test_a_drive_path_never_runs_across_sentence_punctuation(self):
        self.assertEqual(self.strip(f"See {DRIVE_ROOT}/proof.pdf. Hold KSA/UAE rollout.\n"), "See. Hold KSA/UAE rollout.\n")
        for stop in (". ", "? ", "! ", "; "):
            with self.subTest(stop):
                stripped = self.strip(f"See {DRIVE_ROOT}/proof{stop}Hold KSA/UAE rollout.\n")
                self.assertIn("Hold KSA/UAE rollout.", stripped)
        stripped = self.strip(f"See {DRIVE_ROOT}/Program Files/Tool Box/readme.txt for the install notes.\n")
        self.assertEqual(stripped, "See for the install notes.\n")
        # a lowercase folder with a space is not followed: the path stops there and the tail stays (fail closed: no text eaten)
        stripped = self.strip(f"See {DRIVE_ROOT}/my files/report.pdf for review.\n")
        self.assertIn("files/report.pdf for review.", stripped)
        self.assertNotIn(":/", stripped)
        # one capitalised word only: a second one is a new sentence's words, not a folder name
        stripped = self.strip(f"See {DRIVE_ROOT}/Proof Hold KSA/UAE rollout.\n")
        self.assertIn("Hold KSA/UAE rollout.", stripped)

    def test_a_label_over_paths_left_as_bare_decoration_goes(self):
        for text in ("Files read:\n- `dist/common/library-common.md`\n- **SKILL.md**\n",
                     "Files read:\n- `" + DRIVE_ROOT + "/tasks/task-5.md`\n"):
            with self.subTest(text):
                self.assertEqual(self.strip(TRAILER_BODY + "\n" + text), self.strip(TRAILER_BODY))


# Runner narration as stored answers wrote it (the drive path is built at run time)
NARRATION = (f"The task file named no other files to read. Its input was the SC-P5-03 Task 5 scenario at {TASK_PATH}. It read in "
             "full and nothing came out garbled.",
             "I used the five library files.", "I read **prompt-with.md** before answering.",
             "I could not open any other file.", "I read only the task in tasks/task-1 and summarised it.",
             "unread: none", "unread: []", "- unread: [] (the one file, task-3.md, was read in full and was not garbled).",
             "I didn't open the six library files it names.")


class RunnerNarration(unittest.TestCase):
    """Sentences that narrate what the run read or used go, in every answer alike; substance in the same line stays."""

    def strip(self, text):
        from tools.library import scenarios
        return scenarios.strip_answer(text, ["A3", "F5", "F7", "S3"], [SLUG])

    def test_each_narration_sentence_goes_and_the_substance_beside_it_stays(self):
        substance = "The owner is S. Aziz, due 2026-12-30 (F-AZ-293)."
        for note in NARRATION:
            same_line = () if "unread" in note else (note + " " + substance + "\n",)        # an unread line stands alone
            for text in (note + "\n\n" + substance + "\n", substance + "\n" + note + "\n") + same_line:
                with self.subTest(text):
                    stripped = self.strip(text)
                    self.assertIn(substance, stripped)
                    for leak in ("task file", "library files", "prompt-with", "read in full", "garbled", "unread", "Its input",
                                 "SC-P5-03", "Task 5", "any other file", "summarised it"):
                        self.assertNotIn(leak, stripped, leak)

    def test_the_real_opening_of_an_answer_keeps_its_substance(self):
        stripped = self.strip("I used the five library files. None of the three APIs reaches the agent as a final choice "
                              "(F-PP-501).\n")
        self.assertEqual(stripped, "None of the three APIs reaches the agent as a final choice (F-PP-501).\n")

    def test_scenario_ids_and_task_numbers_go_wherever_they_occur(self):
        stripped = self.strip("As in SC-P5-03 and Task 5, the queue stays (TT-03, TR-04); the owner is S. Aziz.\n")
        for leak in ("SC-P5-03", "Task 5", "TT-03", "TR-04"):
            self.assertNotIn(leak, stripped)
        self.assertIn("the queue stays", stripped)
        self.assertIn("the owner is S. Aziz.", stripped)

    def test_library_files_and_library_facts_lose_the_word_library_only(self):
        cases = (("Facts cited from the library reference files, each checked 2026-12-14:\n",
                  "Facts cited from the reference files, each checked 2026-12-14:\n"),
                 ("Other library facts used: F-PP-501 (checked 2026-12-14).\n", "Other facts used: F-PP-501 (checked 2026-12-14).\n"),
                 ("The library has no maintenance owner, so pin its version.\n",
                  "The library has no maintenance owner, so pin its version.\n"))
        for text, expected in cases:
            with self.subTest(text):
                self.assertEqual(self.strip(text), expected)


class RefusalsStayRefusals(unittest.TestCase):
    """The neutral-wording pass never turns a record, a non-metadata value or an unhandled table form into a silent pass."""

    def refuses(self, text):
        from tools.library import scenarios
        stripped = scenarios.strip_answer(text, ["A3", "F5", "F7", "S3"], [SLUG])
        return scenarios.residual_clues(stripped), stripped

    def test_a_line_holding_several_record_keys_is_left_for_the_clue_check(self):
        for text in ("The record reads decision: D-A9-01, chosen: per-country workspaces, rule_fired: S2, depends_on: [D-F4-01], "
                     "risk: M.",
                     "The record is `decision: D-A3-01, chosen: queue, run_cost: 450` as agreed.",
                     "The proposed record is {country: KSA, run_cost: 450, decision_owner: Aziz, rule_fired: S2, "
                     "meets_requirement: open}."):
            with self.subTest(text):
                clues, stripped = self.refuses(text + "\n")
                self.assertTrue(clues, stripped)

    def test_mid_sentence_values_are_key_specific(self):
        for text in ("The App Service tier this deployment depends_on: S2.", "The release depends_on: <client approval>.",
                     "The conclusion depends_on: <F-PP-032>.", "The record has rule_fired: D-A3-01.",
                     "The record has rule_fired: <decision>."):
            with self.subTest(text):
                clues, stripped = self.refuses(text + "\n")
                self.assertTrue(clues, stripped)
        self.assertIn("F-PP-032", self.refuses("The conclusion depends_on: <F-PP-032>.\n")[1])
        for text, expected in (("It lists depends_on: D-A3-01 for the network.\n", "It lists depends on for the network.\n"),
                               ("It lists depends_on: [<D-ID>] for now.\n", "It lists depends on for now.\n")):
            with self.subTest(text):
                clues, stripped = self.refuses(text)
                self.assertEqual((clues, stripped), ([], expected))

    def test_decorated_pipe_less_and_annotated_html_forms_refuse(self):
        for text in ("It has **rule_fired**: whatever fits best.", "It has __depends_on__: the network work.",
                     "Field | Value\n--- | ---\nrule_fired | S2 (no waiver)",
                     "<table><tr><th>rule_fired (trace)</th><td>S2</td></tr></table>"):
            with self.subTest(text):
                clues, stripped = self.refuses(text + "\n")
                self.assertTrue(clues, stripped)
        from tools.library import scenarios
        for prose in ("This option **satisfies** the ordering need.", "| Field | Value |", "Run cost | unknown",
                      "<th>Run cost (trace)</th>", "The **owner**: the client."):
            with self.subTest(prose):
                self.assertEqual(scenarios.residual_clues(prose + "\n"), [], prose)

    def test_an_inline_record_is_a_clue_whatever_its_first_key(self):
        from tools.library import scenarios
        for text in ("The record is {country: KSA, risk: H, run_cost: 450}.", "The record reads decision: D-A9-01, chosen: queue.",
                     "The record reads risk: M, benefit: H, rule_fired: S2.",
                     "The record says verdict: in-country, risk: L, depends_on: [D-A3-01]."):
            with self.subTest(text):
                clues, stripped = self.refuses(text + "\n")
                self.assertTrue(clues, stripped)
                self.assertTrue(scenarios.residual_clues(text + "\n"), text)
        for prose in ("Risk: M. Benefit: H.", "Residency: uae: Facets in scope: stored; Verdict: unknown; Meets requirement: open",
                      "Chosen option: queue; Rejected option: topic", "- Verdict: unknown. meets_requirement: open.",
                      "| | Chosen: per-country workspaces | Rejected: shared workspace |",
                      "The record's `meets_requirement: yes` and `verdict: in-country` for ksa are not supported."):
            with self.subTest(prose):
                clues, stripped = self.refuses(prose + "\n")
                self.assertEqual(clues, [], stripped)

    def test_a_mid_sentence_value_must_be_a_complete_token(self):
        for text in ("The config has rule_fired: default.json here.", "The record has rule_fired: S2, P1 as listed.",
                     "The field is depends_on: <decision>_owner today.", "It has depends_on: D-A3-01x."):
            with self.subTest(text):
                clues, stripped = self.refuses(text + "\n")
                self.assertTrue(clues, stripped)
        for text, expected in (("Both records carry rule_fired: not-applicable, as before.\n",
                                "Both records carry rule fired, as before.\n"),
                               ("The record keeps `rule_fired: S2` unchanged.\n", "The record keeps `rule fired` unchanged.\n")):
            with self.subTest(text):
                self.assertEqual(self.refuses(text), ([], expected))


class RuleFiredForms(unittest.TestCase):
    def strip(self, text):
        from tools.library import scenarios
        return scenarios.strip_answer(text, ["A3", "F5", "F7", "S3"], [SLUG])

    def test_a_qualification_survives_in_comment_list_and_flow_forms(self):
        from tools.library import scenarios
        for text in ("rule_fired: S2 # no waiver\n", "- rule_fired: S2 # no waiver\n", '- rule_fired: [S2, "S4 (no waiver)"]\n',
                     'rule_fired: [S2, "S4 (no waiver)"]\n', "- rule_fired: s2 (no waiver)\n",
                     "```yaml\ndecision: D-A3-01\nchosen: queue\nrule_fired: S2 # no waiver\n```\n"):
            with self.subTest(text):
                stripped = self.strip(text)
                self.assertIn("no waiver", stripped)
                self.assertNotIn("S2", stripped.upper())
                self.assertNotIn("S4", stripped)
                self.assertNotIn("#", stripped)
                self.assertEqual(scenarios.residual_clues(stripped), [], stripped)

    def test_a_comment_that_would_break_the_record_follows_it_as_a_note(self):
        stripped = self.strip("```yaml\ndecision: D-P5-03   # one record per need: T1, T2, T3\nchosen: queue\n"
                              "risk: \"L: known pattern\"\n```\n")
        self.assertEqual(stripped, "Chosen option: queue\nRisk: L: known pattern\n(one record per need: T1, T2, T3)\n")

    def test_only_rule_positions_under_a_rule_fired_mapping_lose_rule_ids(self):
        stripped = self.strip("```yaml\ndecision: D-A3-01\nchosen: queue\n"
                              "rule_fired: {T1: {A: \"unknown (OQ-4)\", B: S2}, T3: {A: S4}, minimum_sku: S1}\n```\n")
        self.assertIn("unknown (OQ-4)", stripped)
        self.assertIn("minimum_sku: S1", stripped)
        self.assertNotIn("S2", stripped)
        self.assertNotIn("S4", stripped)

    def test_qualified_rule_ids_agree_between_a_rule_column_and_a_rule_value(self):
        noted = self.strip("| Chosen | Rule fired |\n|---|---|\n| Queue | B.S2 (ordering) |\n")
        self.assertIn("| Chosen | Note |", noted)
        self.assertIn("(ordering)", noted)
        self.assertNotIn("B.S2", noted)
        dropped = self.strip("| Chosen | Rule fired |\n|---|---|\n| Queue | B.S2 |\n")
        self.assertNotIn("B.S2", dropped)
        self.assertNotIn("Rule fired", dropped)
        self.assertEqual(self.strip("- rule_fired: B.S2\n"), "\n")


TASK_IDS = frozenset({"D-F7-01", "D-P6-02"})


class DecisionAndRuleWording(unittest.TestCase):
    """Decision IDs the grader sees in the task stay; others read as "the decision"; rule IDs in prose read as "the rule"."""

    def strip(self, text, keep=TASK_IDS):
        from tools.library import scenarios
        return scenarios.strip_answer(text, ["A3", "F5", "F7", "S3"], [SLUG], keep)

    def test_decision_ids_from_the_task_stay_and_others_read_as_words(self):
        cases = (("No D-P5-01 rule sheet was supplied.\n", "No decision rule sheet was supplied.\n"),
                 ("D-P5-03 runs before D-A4-01.\n", "The decision runs before the other decision.\n"),
                 ("Decision records used: D-F7-01, D-P6-02.\n", "Decision records used: D-F7-01, D-P6-02.\n"),
                 ("D-P5-03/04 stays open.\n", "The decision stays open.\n"),
                 ("It changes D-A9-01's verdict.\n", "It changes the decision's verdict.\n"),
                 ("Each D-A9-01 record and every D-A9-02 record stay.\n", "Each decision record and every other decision record stay.\n"),
                 ("This keeps D-F7-01 and D-A9-01 apart.\n", "This keeps D-F7-01 and the decision apart.\n"),
                 ("**D-F5-01 record**\n", "**The decision record**\n"),
                 # real strings: a run of IDs, a third distinct ID, the word "decision" before an ID, a mixed run
                 ("No D-P5-01, D-F5-01, D-F6-01, D-F6-03, D-A4-03/04, D-P4-01 or D-A2-03 record was supplied.\n",
                  "No decision record was supplied.\n"),
                 ("The D-P4-01, D-P4-02, D-A2-02 and D-P6-06 records stay open.\n", "The decision records stay open.\n"),
                 ("The D-F1-04 record, the D-F5-01 rule sheet and D-F5-02 were not supplied.\n",
                  "The decision record, the other decision rule sheet and another decision were not supplied.\n"),
                 ("**Decision D-P5-01 part A: harness**\n", "**Decision part A: harness**\n"),
                 ("Used: D-F7-01, D-A9-01 and D-P6-02.\n", "Used: D-F7-01, the decision and D-P6-02.\n"),
                 ("D-A9-01 records KSA as in-country.\n", "The decision records KSA as in-country.\n"),
                 ("(D-A3-01, D-A1-03) apply here.\n", "apply here.\n"))
        for text, expected in cases:
            with self.subTest(text):
                self.assertEqual(self.strip(text), expected)

    def test_task_borne_decision_ids_are_not_clues(self):
        from tools.library import scenarios
        self.assertEqual(scenarios.residual_clues("see D-F7-01 and d-p6-02\n", TASK_IDS), [])
        self.assertTrue(scenarios.residual_clues("see D-F7-01 and D-A3-01\n", TASK_IDS))
        self.assertTrue(scenarios.residual_clues("see D-F7-01\n"))

    def test_rule_ids_in_running_prose_read_as_the_rule(self):
        cases = (("- Maker or shared connection: B.D4 for T1 and T2, B.D5 for T3.\n",
                  "- Maker or shared connection: the rule for T1 and T2, the rule for T3.\n"),
                 ("- Shared or maker connection: removed by B.D4 (per-user data).\n",
                  "- Shared or maker connection: removed by the rule (per-user data).\n"),
                 ("The hold does not apply (A.D1/A.D2).\n", "The hold does not apply (the rule).\n"),
                 ("End-user sign-in, subject to OQ-5 (rule S2: branch-scoped data).\n",
                  "End-user sign-in, subject to OQ-5 (the rule: branch-scoped data).\n"),
                 ("- Part A: rule S3. A.S3 says it fits.\n", "- Part A: the rule. The rule says it fits.\n"),
                 ("It is out under B.D4 for delivery and warranty.\n", "It is out under the rule for delivery and warranty.\n"),
                 ("Disqualify rules A.D1, D3, D4, D5, D7 and A.D6 remove no path.\n", "Disqualify rules remove no path.\n"),
                 ("The data is per-branch. B.D4 removes maker connections.\n",
                  "The data is per-branch. The rule removes maker connections.\n"),
                 ("No authentication: B.D4 and B.D5, because the data is Confidential.\n",
                  "No authentication: the rules, because the data is Confidential.\n"),
                 ("It is chosen by rule S2. Select rule S5 fires.\n", "It is chosen by the rule. Select rule fires.\n"),
                 ("- **A.D1:** nothing is confirmed outside the UAE.\n", "- nothing is confirmed outside the UAE.\n"))
        for text, expected in cases:
            with self.subTest(text):
                stripped = self.strip(text)
                self.assertEqual(stripped, expected)
                for artefact in ("()", "(/)", ":.", "(:"):
                    self.assertNotIn(artefact, stripped)

    def test_only_genuinely_empty_bold_spans_are_tidied(self):
        for text in ("**Do not** **approve** the release.\n", "Keep **this** and **that** apart.\n"):
            with self.subTest(text):
                self.assertEqual(self.strip(text), text)


# Record-template recitals as two stored answers wrote them (SC-F5-03): a sentence listing the fields every record carries, and
# a code span giving the record shape with pipes between alternatives.
TEMPLATE_RECITAL = ("Every record below also carries: benefit, effort, time and risk `n/a: disposition record`; run_cost, "
                    "licence_cost and residency `{uae: \"n/a: ADR disposition, hosts nothing\", ksa: \"n/a: ADR disposition, "
                    "hosts nothing\"}`; `depends_on: [<decision>, D-F5-01]`; `satisfies: [\"derived: <decision>\"]`.")
TEMPLATE_SPAN = ("**D-F5-03 record shape (one per record):** `{decision: D-F5-03, chosen: \"ADR proposed: <ID>\" | \"ADR accepted: "
                 "D-P2-07\" | \"No ADR: D-A5-01\", rule_fired: <above>, benefit/effort/time/risk: \"n/a: disposition record\", "
                 "run_cost/licence_cost/residency: {uae: \"n/a: ADR disposition, hosts nothing\", ksa: same}, depends_on: [<ID>, "
                 "D-F5-01], satisfies: [\"derived: <ID>\"], open_questions: [...]}`. The same n/a values apply to the rejected "
                 "results. Each ADR keeps the costs of its own record: all `unknown (OQ-1 to OQ-8)`.")


class HeadingsKept(unittest.TestCase):
    """A Markdown heading becomes a bold line with its full text, in every answer alike; its text goes through the same
    neutralising as any other line (IDs, rules, field names), and a bold line used as a heading is left as it is."""

    def strip(self, text):
        from tools.library import scenarios
        return scenarios.strip_answer(text, ["A3", "F5", "F7", "S3"], [SLUG])

    def test_the_two_residency_headings_label_their_tables(self):
        table = "\n\n| Facet | UAE |\n|---|---|\n| stored | in-country |\n"
        for heading in ("Residency: chosen option (declarative agent, no external calls)",
                        "Residency: rejected Copilot Studio agent"):
            with self.subTest(heading):
                self.assertEqual(self.strip(f"## {heading}{table}"), f"**{heading}**{table}")
                self.assertEqual(self.strip(f"**{heading}**{table}"), f"**{heading}**{table}")
                self.assertEqual(self.strip(f"### {heading} ###{table}"), f"**{heading}**{table}")

    def test_a_flattened_record_line_and_a_record_fence_are_handled_as_before(self):
        line = "Residency: uae: Facets in scope: stored, processed; Verdict: unknown; Meets requirement: open\n"
        self.assertEqual(self.strip(line), line)
        StripAnswer.assert_clean(self, self.strip(RECORD_BLOCK), "record")

    def test_heading_text_is_neutralised_like_any_line(self):
        cases = (("# D-P5-03 answer: tools and authentication\n", "**The decision answer: tools and authentication**\n"),
                 ("# Recommendation: SC-F5-01, call transcription and reason tagging\n",
                  "**Recommendation: call transcription and reason tagging**\n"),
                 ("## Record (rule_fired and run_cost)\n", "**Record (rule fired and run cost)**\n"),
                 ("### Rule D2 applies here\n", "**The rule applies here**\n"),
                 ("## **Facts used**\n", "**Facts used**\n"),
                 ("## Decision record (D-A3-01)\n", "**Decision record**\n"),
                 ("#\n\nText stays.\n", "Text stays.\n"))
        for text, expected in cases:
            with self.subTest(text):
                self.assertEqual(self.strip(text), expected)
        stripped = self.strip("# SC-P5-03 Task 5: how each API reaches the agent\n")
        self.assertEqual(stripped, "**how each API reaches the agent**\n")

    def test_a_runner_label_heading_still_goes_with_its_list(self):
        self.assertEqual(self.strip(TRAILER_BODY + "\n## Files read\n- tasks/task-5.md\n- dist/common/library-common.md\n"),
                         self.strip(TRAILER_BODY))


class FinalRound(unittest.TestCase):
    """The last fix round: template remnants, narration that is narration only, numbered runner lists, task IDs kept in tables
    and records, and code spans protected before cells are split."""

    def strip(self, text, keep=frozenset()):
        from tools.library import scenarios
        return scenarios.strip_answer(text, ["A3", "F5", "F7", "S3"], [SLUG], keep)

    def clues(self, text, keep=frozenset()):
        from tools.library import scenarios
        return scenarios.residual_clues(text, keep)

    def test_template_remnants_are_neutralised_in_every_answer_alike(self):
        for text in (TEMPLATE_RECITAL, TEMPLATE_SPAN):
            with self.subTest(text[:40]):
                stripped = self.strip(text + "\n")
                for leak in ("derived", "satisfies", "run_cost", "licence_cost", "depends_on", "open_questions", "<decision>",
                             "<ID>", "<above>"):
                    self.assertNotIn(leak, stripped, leak)
                self.assertIn("n/a: disposition record", stripped)
                self.assertEqual(self.clues(stripped), [], stripped)
        self.assertIn("run cost/licence cost/residency: n/a", self.strip("The shape: `run_cost/licence_cost/residency: n/a`.\n"))
        self.assertIn("costs of its own record: all `unknown (OQ-1 to OQ-8)`", self.strip(TEMPLATE_SPAN + "\n"))
        # a path, a file name and prose satisfies stay as written
        for text in ("See the reports/run_cost/ folder.", "Import run_cost.csv today.", "This option satisfies: the ordering need."):
            with self.subTest(text):
                self.assertEqual(self.strip(text + "\n"), text + "\n")

    def test_template_placeholders_go_and_a_bare_one_left_is_a_clue(self):
        for text in ("The shape is ADR proposed: <ID>; then <above>.", "See <D-ID> and <decision> in the record."):
            with self.subTest(text):
                stripped = self.strip(text + "\n")
                for leak in ("<ID>", "<above>", "<D-ID>", "<decision>"):
                    self.assertNotIn(leak, stripped)
        for text in ("The next step is <ID>.", "No ADR: D-A5-01, <above>, then the rest.", "| <ID> | queue |"):
            with self.subTest(text):
                self.assertTrue(self.clues(text + "\n"), text)
        # angle brackets that are substance, not a template placeholder, stay and are no clue
        for text in ("Recovery takes <5 minutes and x <= y.", "The row is <b>bold</b> in the export.",
                     "Wait for <client approval> before go-live."):
            with self.subTest(text):
                self.assertEqual(self.strip(text + "\n"), text + "\n")
                self.assertEqual(self.clues(text + "\n"), [], text)

    def test_template_remnants_left_in_place_are_clues(self):
        for text in ('It cites `satisfies: ["derived: <decision>"]` here.', "The source is derived: <ID> here.",
                     "The shape is run_cost/licence_cost: n/a."):
            with self.subTest(text):
                self.assertTrue(self.clues(text + "\n"), text)

    def test_substantive_sentences_with_narration_words_survive(self):
        for text in ("The contract was read in full by the client's legal team on 2026-12-10.",
                     "The ERP export came out garbled for 3% of invoices, so OQ-4 asks for a re-run.",
                     "Its input was the ERP feed, so the queue must take 2,000 invoices a day.",
                     "S. Aziz read in full the signed minute (F-AZ-293) and accepts the risk.",
                     "We used the reference files from the vendor to size the queue at 2,000 invoices a day.",
                     "| Export | came out garbled in the pilot | OQ-4 |",
                     "The owner is S. Aziz. Its input was read in full by the design board."):
            with self.subTest(text):
                self.assertEqual(self.strip(text + "\n"), text + "\n")
        fence = "```yaml\nchosen: queue\nreason: \"Its input was the ERP feed, read in full\"\n```\n"
        self.assertIn("Its input was the ERP feed, read in full", self.strip(fence))
        # narration-only sentences still go
        self.assertEqual(self.strip("It read in full and nothing came out garbled. The owner is S. Aziz.\n"),
                         "The owner is S. Aziz.\n")

    def test_a_numbered_runner_list_strips_to_nothing(self):
        for text in ("Files read:\n1. " + DRIVE_ROOT + "/tasks/task-5.md\n2. dist/common/library-common.md\n",
                     "1. Files read:\n   1. tasks/task-5.md\n   2. dist/common/library-common.md\n"):
            with self.subTest(text):
                self.assertEqual(self.strip(text), "\n")

    def test_task_ids_survive_in_table_columns_and_record_values(self):
        keep = frozenset({"D-F7-01", "D-P6-02"})
        table = "| Decision | Chosen |\n|---|---|\n| D-F7-01 | messaging |\n| D-P6-02 | queue |\n"
        self.assertEqual(self.strip(table, keep), table)
        self.assertNotIn("D-F7-01", self.strip(table))
        record = "```yaml\ndecision: D-F7-01\nchosen: messaging\ndepends_on: [D-P6-02]\n```\n"
        stripped = self.strip(record, keep)
        for item in ("D-F7-01", "D-P6-02", "Chosen option: messaging"):
            self.assertIn(item, stripped)
        self.assertEqual(self.clues(stripped, keep), [], stripped)
        self.assertNotIn("D-F7-01", self.strip(record))
        self.assertIn("D-F7-01", self.strip("- decision: D-F7-01\n", keep))

    def test_code_spans_are_protected_before_cells_are_split(self):
        span = "The shape is `chosen: queue | rejected: topic` here.\n"
        self.assertTrue(self.clues(span))
        self.assertTrue(self.clues(self.strip(span)), self.strip(span))
        self.assertEqual(self.clues("| Chosen: queue | Rejected: topic |\n"), [])


class IdentifiersAndDecisionIds(unittest.TestCase):
    def strip(self, text):
        from tools.library import scenarios
        return scenarios.strip_answer(text, ["A3", "F5", "F7", "S3"], [SLUG])

    def test_a_field_name_inside_a_file_name_or_query_string_is_not_rewritten(self):
        for text in ("Import run_cost.csv before the reconciliation.", "Use https://example.org/report?run_cost=450.",
                     "Keep open_questions.md beside the record.", "See the reports/run_cost/ folder and x&licence_cost=2."):
            with self.subTest(text):
                self.assertEqual(self.strip(text + "\n"), text + "\n")
        self.assertEqual(self.strip("the run_cost is unknown\n"), "the run cost is unknown\n")

    def test_a_bold_label_that_was_only_a_rule_id_leaves_no_empty_bold(self):
        self.assertEqual(self.strip("- **A.D1:** nothing is confirmed outside the UAE.\n"),
                         "- nothing is confirmed outside the UAE.\n")
        self.assertEqual(self.strip("- **Gates:** none apply.\n"), "- **Gates:** none apply.\n")

    def test_a_removed_decision_id_reads_as_the_decision(self):
        cases = (("The design is pinned by D-A9-01.\n", "The design is pinned by the decision.\n"),
                 ("**D-F5-01 record**\n", "**The decision record**\n"),
                 ("D-A9-01 currently records KSA as in-country.\n", "The decision currently records KSA as in-country.\n"),
                 ("This follows the D-A9-01 decision.\n", "This follows the decision.\n"),
                 ("It changes D-A9-01's verdict.\n", "It changes the decision's verdict.\n"),
                 ("Copied from the corrected D-A9-01 record: KSA unknown.\n", "Copied from the corrected decision record: KSA unknown.\n"),
                 # inside a citation list or as a whole table cell, the ID goes as before
                 ("The licence holds (F-PP-629, D-F2-01).\n", "The licence holds (F-PP-629).\n"),
                 ("| 4 | D-P1-03 | proposed |\n", "| 4 | | proposed |\n"))
        for text, expected in cases:
            with self.subTest(text):
                self.assertEqual(self.strip(text), expected)


class GradeSheetStructure(ScenarioCase):
    def setUp(self):
        super().setUp()
        self.assertEqual(self.prep()[0], 0)

    def sheet(self):
        return (self.store / "grade-sheet-pass1.md").read_text(encoding="utf-8")

    def answers(self):
        sheet = self.sheet()
        return sheet[sheet.index("## Answer 1"):]

    def test_equivalent_answers_with_and_without_record_metadata_grade_the_same(self):
        self.fill_all_slots(WITHOUT_ANSWER + "\n" + RECORD_BLOCK, WITHOUT_ANSWER + "\n" + RECORD_PLAIN)
        self.assertEqual(self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "12")[0], 0)
        bodies = re.split(r"^## Answer \d+\n", self.answers(), flags=re.M)[1:]
        self.assertEqual(len(set(b.strip() for b in bodies)), 1, "metadata alone does not tell the conditions apart")
        for leak in METADATA_LEAKS:
            self.assertNotIn(leak.lower(), self.answers().lower(), leak)
        for text in SUBSTANCE:
            self.assertIn(text, self.answers(), text)

    def test_each_counterexample_passes_through_its_own_grade_sheet(self):
        for name, text, keep, gone in COUNTEREXAMPLES:
            with self.subTest(name):
                shutil.rmtree(self.store, ignore_errors=True)
                self.assertEqual(self.prep()[0], 0)
                self.fill_all_slots(WITHOUT_ANSWER + "\n" + text, WITHOUT_ANSWER + "\n" + text)
                code, out, err = self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "14")
                self.assertEqual(code, 0, out + err)
                answers = self.answers()
                for item in keep:
                    self.assertIn(item, answers)
                for item in gone:
                    self.assertNotIn(item, answers)

    def test_an_html_table_naming_a_metadata_field_refuses_the_sheet(self):
        for header in ("<th>satisfies</th>", "<th><strong>Rule fired</strong></th>", "<TH>Satisfies</TH>",
                       '<th class="x">rule_fired</th>'):
            with self.subTest(header):
                shutil.rmtree(self.store, ignore_errors=True)
                self.assertEqual(self.prep()[0], 0)
                html = f"<table><tr>{header}<th>chosen</th></tr><tr><td>S4</td><td>queue</td></tr></table>\n"
                self.fill_all_slots(WITHOUT_ANSWER + "\n" + html, WITHOUT_ANSWER)
                code, _, err = self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "15")
                self.assertEqual(code, 2, err)
                self.assertIn("structural clue", err)
                self.assertFalse((self.store / "grade-sheet-pass1.md").exists())

    def test_every_counterexample_passes_through_the_grade_sheet(self):
        answer = WITHOUT_ANSWER + "\n" + "\n\n".join(text for _, text, _, _ in COUNTEREXAMPLES)
        self.fill_all_slots(answer, answer)
        code, out, err = self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "13")
        self.assertEqual(code, 0, out + err)
        answers = self.answers()                  # removals are checked one case at a time in the isolated test above
        for name, _, keep, _ in COUNTEREXAMPLES:
            for item in keep:
                self.assertIn(item, answers, name)
        self.assertIn("| Chosen |\n| --- |\n| messaging |", answers)        # a table keeps its separator row

    def refused_with_nothing_written(self, answer, *words):
        shutil.rmtree(self.store, ignore_errors=True)
        self.assertEqual(self.prep()[0], 0)
        self.fill_all_slots(WITHOUT_ANSWER + "\n" + answer, WITHOUT_ANSWER)
        code, _, err = self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "16")
        self.assertEqual(code, 2, err)
        for word in words:
            self.assertIn(word, err)
        self.assertFalse((self.store / "grade-sheet-pass1.md").exists())
        self.assertFalse((self.store / "grade-key-pass1.yml").exists())

    def test_an_answer_left_empty_by_the_strip_refuses_the_sheet(self):
        trailer = "Files read:\n- " + "X" + ":/work/repo/tasks/task-5.md\n- dist/common/library-common.md\n"
        self.fill_all_slots(trailer, WITHOUT_ANSWER)
        code, _, err = self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "16")
        self.assertEqual(code, 2, err)
        self.assertIn("empty after stripping", err)
        self.assertNotIn("runner trailer", err)
        self.assertEqual(len(err.strip().splitlines()), 1, err)
        self.assertFalse((self.store / "grade-sheet-pass1.md").exists())
        self.assertFalse((self.store / "grade-key-pass1.yml").exists())

    def test_a_numbered_runner_only_answer_refuses_the_sheet(self):
        for trailer in ("Files read:\n1. " + "X" + ":/work/repo/tasks/task-5.md\n2. dist/common/library-common.md\n"
                        "3. " + "X" + ":/work/repo/dist/skills/x/SKILL.md\n",
                        "1. Files read:\n   1. tasks/task-5.md\n   2. dist/common/library-common.md\n"):
            with self.subTest(trailer):
                shutil.rmtree(self.store, ignore_errors=True)
                self.assertEqual(self.prep()[0], 0)
                self.fill_all_slots(trailer, WITHOUT_ANSWER)
                code, _, err = self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "18")
                self.assertEqual(code, 2, err)
                self.assertIn("empty after stripping", err)
                self.assertFalse((self.store / "grade-sheet-pass1.md").exists())
                self.assertFalse((self.store / "grade-key-pass1.yml").exists())

    def test_template_remnants_and_task_ids_in_tables_and_records_through_a_sheet(self):
        # D-F7-01 is in the fixture task (its upstream records); D-A3-01 is not
        answer = (WITHOUT_ANSWER + "\n" + TEMPLATE_RECITAL + "\n\n" + TEMPLATE_SPAN + "\n\n"
                  "| Decision | Chosen |\n|---|---|\n| D-F7-01 | messaging |\n\n"
                  "| Decision | Option |\n|---|---|\n| D-A3-01 | queue |\n\n"
                  "```yaml\ndecision: D-F7-01\nchosen: messaging\ndepends_on: [D-F7-01]\n```\n")
        self.fill_all_slots(answer, WITHOUT_ANSWER)
        code, out, err = self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "19")
        self.assertEqual(code, 0, out + err)
        answers = self.answers()
        self.assertIn("| Decision | Chosen |", answers)
        self.assertIn("| D-F7-01 | messaging |", answers)
        self.assertNotIn("D-A3-01", answers)
        self.assertIn("| Option |", answers)
        self.assertIn("D-F7-01\nChosen option: messaging", answers)
        self.assertIn("n/a: disposition record", answers)
        for leak in ("derived", "satisfies", "run_cost", "licence_cost", "depends_on", "<decision>"):
            self.assertNotIn(leak, answers, leak)

    def test_forms_the_neutral_pass_must_not_hide_refuse_the_sheet(self):
        for answer in ("The record reads decision: D-A9-01, chosen: per-country workspaces, rule_fired: S2, risk: M.\n",
                       "The App Service tier this deployment depends_on: S2.\n", "It has **rule_fired**: whatever fits best.\n",
                       "Field | Value\n--- | ---\nrule_fired | S2 (no waiver)\n",
                       "The record is {country: KSA, risk: H, run_cost: 450}.\n", "The record reads decision: D-A9-01, chosen: queue.\n",
                       "The record reads risk: M, benefit: H, rule_fired: S2.\n",
                       "The record says verdict: in-country, risk: L, depends_on: [D-A3-01].\n",
                       "The config has rule_fired: default.json here.\n"):
            with self.subTest(answer):
                self.refused_with_nothing_written(answer, "structural clue")

    def test_identifiers_task_decision_ids_and_narration_through_a_sheet(self):
        identifiers = ("Import run_cost.csv and run_cost.2026.csv; see https://example.org/report?run_cost=450&licence_cost=2 "
                       "for the figures.")
        answer = (WITHOUT_ANSWER + "\n" + identifiers + "\n\nThe upstream D-F7-01 holds; D-A3-01 is replaced.\n\n"
                  + "\n".join(NARRATION) + "\n")
        self.fill_all_slots(answer, WITHOUT_ANSWER)
        code, out, err = self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "17")
        self.assertEqual(code, 0, out + err)
        answers = self.answers()
        self.assertIn(identifiers, answers)
        self.assertIn("The upstream D-F7-01 holds; the decision is replaced.", answers)
        for leak in ("D-A3-01", "library files", "prompt-with", "read in full", "garbled", "unread", "Its input", "SC-P5-03",
                     "Task 5", "X" + ":/"):
            self.assertNotIn(leak, answers, leak)

    def test_a_sheet_with_a_residual_structural_clue_is_refused_naming_every_answer(self):
        from tools.library import scenarios
        self.fill_all_slots()
        with mock.patch.object(scenarios, "strip_answer", lambda text, ids, slugs, *keep: text + "depends_on: [x]\n"):
            code, _, err = self.run_cli("scenario-grade-sheet", str(self.scenario), "--pass", "1", "--seed", "1")
        self.assertEqual(code, 2, err)
        self.assertIn("structural clue", err)
        self.assertEqual(len(err.strip().splitlines()), 1, err)
        for n in range(1, 7):
            self.assertIn(f"Answer {n}", err)
        self.assertIn("new pass number", err)
        self.assertFalse((self.store / "grade-sheet-pass1.md").exists())


class UpstreamRecordTransport(ScenarioCase):
    """Transport only: the upstream loader checks the `fixture: true` envelope and passes records through unvalidated (the
    record schema and its validator arrive at M2b.1). The record used is contract-complete, so the test shows no illegal shape."""

    def test_upstream_records_with_and_without_the_optional_fields_reach_both_prompts(self):
        complete = (FIX / f"upstream-{SCENARIO_ID}.yml").read_text(encoding="utf-8") + (
            "  - decision: D-A3-01\n    chosen: messaging\n    rejected: [{option: synchronous API, reason: \"D2: target has a nightly window\"}]\n"
            "    rule_fired: S2\n    benefit: \"H: survives ERP downtime\"\n    effort: S (assumption)\n"
            "    time: \"2 to 3 weeks (assumption): network review\"\n    run_cost: {uae: unknown (OQ-5), ksa: not-in-scope}\n"
            "    licence_cost: {uae: unknown (OQ-5), ksa: not-in-scope}\n    risk: \"L: known pattern\"\n"
            "    residency: {uae: {facets_in_scope: [stored, processed], verdict: unknown, meets_requirement: open}, ksa: not-in-scope}\n"
            "    depends_on: [D-S2-01, D-F7-01]\n    open_questions: [OQ-5]\n    satisfies: [REQ-004, \"derived: D-F7-01\"]\n"
            "    decision_owner: Integration service owner\n")
        self.put(f"tests/fixtures/upstream/{SCENARIO_ID}.yml", complete)
        code, out, err = self.prep()
        self.assertEqual(code, 0, out + err)
        for prompt in self.prompts():
            self.assertIn("REQ-004", prompt)
            self.assertIn("Integration service owner", prompt)
            self.assertIn("stored and processed in scope in both countries", prompt)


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
