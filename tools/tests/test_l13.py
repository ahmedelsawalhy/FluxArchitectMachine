"""L13 Trigger test file: tests/triggers/<skill id>.yml, 10 positive and 10 negative prompts, at least six negatives marked
near_miss_of. Warns daily; an error at release. Fixtures are built at run time."""
import shutil
import unittest
from datetime import date

import yaml

from tools.library.lint import run
from tools.tests.helpers import TreeCase

SKILL_FM = "---\nname: example-skill\ndescription: Use when you must choose an example thing for a test.\n---\n"


def triggers(positive=10, plain=4, near=6, near_of="A4", extra=None):
    """A well-formed file by default: 10 positives, 4 plain negatives and 6 near misses (10 negatives)."""
    data = {
        "positive": [f"Positive prompt number {i}" for i in range(positive)],
        "negative": [f"Plain negative number {i}" for i in range(plain)]
        + [{"prompt": f"Near miss number {i}", "near_miss_of": near_of} for i in range(near)],
    }
    data.update(extra or {})
    return yaml.safe_dump(data, sort_keys=False)


class L13(TreeCase):
    def setUp(self):
        super().setUp()
        self.put("skills/example-skill/skill.meta.yml", "id: A3\ntitle: Example\n")
        self.put("tests/triggers/A3.yml", triggers())

    def lint(self, release=False):
        return run(self.src, release=release, today=date(2026, 12, 9), only={"L13"})

    def severities(self, release):
        return {f.severity for f in self.lint(release).findings}

    def assert_findings(self, count, *contains):
        """Daily: `count` warnings. Release: the same findings as errors. Returns the daily findings."""
        daily, release = self.lint(False), self.lint(True)
        self.assertEqual(len(daily.findings), count, daily.findings)
        self.assertEqual({f.severity for f in daily.findings} | {"warn"}, {"warn"})
        self.assertEqual({f.severity for f in release.findings} | {"error"}, {"error"})
        self.assertEqual([(f.file, f.line, f.message) for f in daily.findings], [(f.file, f.line, f.message) for f in release.findings])
        for text in contains:
            self.assertTrue(any(text in f.message for f in daily.findings), (text, daily.findings))
        return daily.findings


class L13Counts(L13):
    def test_complete_file_is_clean_daily_and_at_release(self):
        self.assert_findings(0)
        self.assertEqual(self.lint(False).checked["L13"], 1)

    def test_missing_file_warns_daily_and_fails_at_release(self):
        (self.src / "tests" / "triggers" / "A3.yml").unlink()
        f = self.assert_findings(1, "tests/triggers/A3.yml")
        self.assertEqual(f[0].file, "tests/triggers/A3.yml")
        self.assertEqual(self.lint(False).checked["L13"], 1)   # the skill was examined

    def test_positive_count_boundaries(self):
        for n, bad in ((9, 1), (10, 0), (11, 1), (0, 1)):
            with self.subTest(positives=n):
                self.put("tests/triggers/A3.yml", triggers(positive=n))
                self.assert_findings(bad, *(["positive prompts"] if bad else []))

    def test_negative_count_boundaries(self):
        for plain, near, bad in ((4, 5, 2), (4, 6, 0), (5, 6, 1), (0, 6, 1)):
            with self.subTest(plain=plain, near=near):
                self.put("tests/triggers/A3.yml", triggers(plain=plain, near=near))
                self.assert_findings(bad, *(["negative prompts"] if bad else []))

    def test_near_miss_boundaries_with_ten_negatives(self):
        for near, bad in ((6, 0), (7, 0), (10, 0), (5, 1), (0, 1)):
            with self.subTest(near_misses=near):
                self.put("tests/triggers/A3.yml", triggers(plain=10 - near, near=near))
                self.assert_findings(bad, *(["near_miss_of"] if bad else []))

    def test_five_of_six_near_misses_names_the_shortfall(self):
        self.put("tests/triggers/A3.yml", triggers(plain=5, near=5))
        f = self.assert_findings(1, "5 negative prompts marked near_miss_of, needs at least 6")
        self.assertEqual(f[0].file, "tests/triggers/A3.yml")

    def test_two_shortfalls_give_two_findings(self):
        self.put("tests/triggers/A3.yml", triggers(positive=9, plain=3, near=6))
        self.assert_findings(2, "9 positive", "9 negative")


class L13Marks(L13):
    def test_near_miss_of_the_skill_itself_is_a_finding_and_does_not_count(self):
        self.put("tests/triggers/A3.yml", triggers(plain=4, near=6, near_of="A3"))
        self.assert_findings(7, "is the skill itself")  # six marks refused, and none left to count

    def test_near_miss_of_an_unknown_skill_is_a_finding(self):
        self.put("tests/triggers/A3.yml", triggers(plain=4, near=6, near_of="Z9"))
        self.assert_findings(7, "not a skill ID")

    def test_a_context_pack_is_not_a_neighbouring_skill(self):
        self.put("tests/triggers/A3.yml", triggers(plain=4, near=6, near_of="C1"))
        self.assert_findings(7, "not a skill ID")

    def test_one_bad_mark_among_six_leaves_five_valid(self):
        data = yaml.safe_load(triggers())
        data["negative"][-1]["near_miss_of"] = "A3"
        self.put("tests/triggers/A3.yml", yaml.safe_dump(data))
        self.assert_findings(2, "is the skill itself", "5 negative prompts marked near_miss_of")

    def test_near_miss_on_a_positive_prompt_is_a_finding(self):
        data = yaml.safe_load(triggers())
        data["positive"][0] = {"prompt": "A positive", "near_miss_of": "A4"}
        self.put("tests/triggers/A3.yml", yaml.safe_dump(data))
        self.assert_findings(1, "only a negative prompt")

    def test_mapping_form_without_near_miss_is_a_plain_prompt(self):
        data = yaml.safe_load(triggers())
        data["positive"] = [{"prompt": p} for p in data["positive"]]
        self.put("tests/triggers/A3.yml", yaml.safe_dump(data))
        self.assert_findings(0)


class L13Shape(L13):
    def test_blank_and_duplicate_prompts_are_findings(self):
        data = yaml.safe_load(triggers())
        data["positive"][1] = "   "
        data["positive"][2] = data["positive"][3].upper()
        self.put("tests/triggers/A3.yml", yaml.safe_dump(data))
        self.assert_findings(2, "blank prompt", "duplicates")

    def test_item_that_is_neither_text_nor_a_prompt_mapping_is_a_finding(self):
        data = yaml.safe_load(triggers())
        data["positive"][0] = {"text": "wrong key"}
        data["positive"][1] = 42
        self.put("tests/triggers/A3.yml", yaml.safe_dump(data))
        self.assert_findings(2, "must be text or a mapping with a prompt")

    def test_unknown_key_and_wrong_skill_key_are_findings(self):
        self.put("tests/triggers/A3.yml", triggers(extra={"notes": "x", "skill": "A4"}))
        self.assert_findings(2, "unknown key", "names skill A4")

    def test_matching_skill_key_is_allowed(self):
        self.put("tests/triggers/A3.yml", triggers(extra={"skill": "A3"}))
        self.assert_findings(0)

    def test_lists_missing_or_wrong_type(self):
        self.put("tests/triggers/A3.yml", "positive: just a string\n")
        self.assert_findings(2, "positive must be a list", "negative must be a list")

    def test_invalid_yaml_and_non_mapping_are_findings(self):
        for text in ("positive: [unclosed\n", "- a\n- b\n", ""):
            with self.subTest(text=text):
                self.put("tests/triggers/A3.yml", text)
                self.assert_findings(1, "cannot be read" if "unclosed" in text else "mapping")


class L13SkillId(L13):
    def test_each_skill_is_checked_by_its_own_id(self):
        self.put("skills/other/skill.meta.yml", "id: A4\ntitle: Other\n")
        f = self.assert_findings(1, "tests/triggers/A4.yml")
        self.assertEqual(self.lint(False).checked["L13"], 2)
        self.put("tests/triggers/A4.yml", triggers(near_of="A3"))
        self.assert_findings(0)

    def test_id_comes_from_the_vocabulary_when_the_sidecar_is_missing(self):
        shutil.rmtree(self.src / "skills" / "example-skill")
        self.put("skills/azure-integration-messaging/SKILL.md", SKILL_FM)      # slug of A3 in the vocabulary
        self.assert_findings(0)
        (self.src / "tests" / "triggers" / "A3.yml").unlink()
        self.assert_findings(1, "tests/triggers/A3.yml")

    def test_a_skill_whose_id_cannot_be_found_is_a_finding(self):
        self.put("skills/unlisted/SKILL.md", SKILL_FM)
        self.assert_findings(1, "cannot find the skill ID")

    def test_no_skills_checks_nothing(self):
        shutil.rmtree(self.src / "skills")
        rep = self.lint(False)
        self.assertEqual((rep.findings, rep.checked["L13"]), ([], 0))


if __name__ == "__main__":
    unittest.main()
