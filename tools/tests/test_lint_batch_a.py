"""Rules L01, L02, L03, L05, L12, L17. The known-good skill is the real skeleton; each test mutates it."""
import re
import unittest

from tools.tests.helpers import SkeletonCase, SKELETON_SLUG


def messages(report, rule, severity=None):
    return [f.message for f in report.findings if f.rule == rule and (severity is None or f.severity == severity)]


class Both:
    """Run the same assertion daily and with --release (these rules do not depend on the mode)."""

    def assert_same(self, rule, expected_errors, expected_warns=0):
        for release in (False, True):
            rep = self.lint(rule, release=release)
            self.assertEqual(len(messages(rep, rule, "error")), expected_errors, (release, rep.findings))
            self.assertEqual(len(messages(rep, rule, "warn")), expected_warns, (release, rep.findings))
            self.assertGreater(rep.checked[rule], 0)


class L01(Both, SkeletonCase):
    def test_skeleton_is_clean(self):
        self.assert_same("L01", 0)

    def test_missing_section_is_an_error(self):
        self.edit_skill(lambda s: s.replace("## Capability switch", "## Something else"))
        self.assertTrue(any("Capability switch" in m for m in messages(self.lint("L01"), "L01", "error")))

    def test_out_of_order_sections_are_an_error(self):
        def swap(s):
            return s.replace("## Appraisal", "## @@").replace("## Output", "## Appraisal").replace("## @@", "## Output")
        self.edit_skill(swap)
        self.assertTrue(any("out of order" in m for m in messages(self.lint("L01"), "L01", "error")))

    def test_empty_section_is_an_error(self):
        self.edit_skill(lambda s: re.sub(r"## Appraisal\n.*?\n## Output", "## Appraisal\n\n## Output", s, flags=re.S))
        self.assertTrue(any("empty" in m for m in messages(self.lint("L01"), "L01", "error")))

    def test_body_size_limit_is_advisory(self):
        # OD23 item (f): over about 1,200 words the body warns at any size (1,321 words and beyond included), never fails, and
        # the warning reports the measured count and the guide.
        for words, errors, warns in ((1200, 0, 0), (1201, 0, 1), (1320, 0, 1), (1321, 0, 1), (3000, 0, 1)):
            with self.subTest(words=words):
                self.setUp()
                self.pad_body_to(words)
                self.assert_same("L01", errors, warns)
                if warns:
                    self.assertIn(f"skill body has {words} words, over the 1200", messages(self.lint("L01"), "L01", "warn")[0])

    def test_common_file_limit_is_advisory(self):
        # OD22 item 1: over 900 words warns at any size, never fails, and the warning reports the measured count.
        for words, errors, warns in ((900, 0, 0), (901, 0, 1), (990, 0, 1), (991, 0, 1), (2500, 0, 1)):
            with self.subTest(words=words):
                self.put("common/library-common.md", "# Common\n\n" + " ".join(["w"] * (words - 2)) + "\n")
                self.assert_same("L01", errors, warns)
                if warns:
                    self.assertIn(f"common file has {words} words", messages(self.lint("L01"), "L01", "warn")[0])

    def test_skill_format_limit_is_advisory(self):
        # OD22 item 1: spec/skill-format.md is measured against about 1,500 words and only ever warns.
        for words, errors, warns in ((1500, 0, 0), (1501, 0, 1), (1651, 0, 1), (4000, 0, 1)):
            with self.subTest(words=words):
                self.put("spec/skill-format.md", "# Skill format\n\n" + " ".join(["w"] * (words - 3)) + "\n")
                self.assert_same("L01", errors, warns)
                if warns:
                    self.assertIn(f"skill format has {words} words", messages(self.lint("L01"), "L01", "warn")[0])

    def test_no_skill_format_file_is_not_a_finding(self):
        self.assertFalse((self.src / "spec" / "skill-format.md").exists())
        self.assert_same("L01", 0)

    def test_card_range_is_advisory_in_both_directions(self):
        # OD24 item 1: the card range of 150 to 250 words warns at any size, below or above, and never fails.
        cases = ((150, 0), (250, 0), (149, 1), (135, 1), (134, 1), (1, 1), (251, 1), (276, 1), (3000, 1))
        for words, warns in cases:
            for release in (False, True):
                with self.subTest(words=words, release=release):
                    self.put("references/azure-services/x.md", " ".join(["w"] * words) + "\n")
                    self.assert_same("L01", 0, warns)
                    if warns:
                        msg = messages(self.lint("L01"), "L01", "warn")[0]
                        self.assertIn(f"service card has {words} words", msg)
                        self.assertRegex(msg, r"(below the 150 minimum|over the 250 budget)")

    def test_a_sidecar_size_waiver_is_no_longer_a_field(self):
        # OD24 item 1: with no size error left to waive, the schema refuses the field rather than ignoring it.
        self.edit_meta(lambda s: s.rstrip("\n") + "\nsize_waiver:\n  rule: L01\n  files:\n    - azure-services/x.md\n  reason: A reason.\n  owner_decision: OD14\n")
        found = [f for f in self.lint("L03").findings if "size_waiver" in f.message]
        self.assertEqual(len(found), 1, self.lint("L03").findings)

    def assert_advisory_size(self, rel, label, guide, cases):
        """Each (words, warns) case: no error at any size; a warning above the guide that gives the measured count."""
        for words, warns in cases:
            with self.subTest(file=rel, words=words):
                self.put(rel, " ".join(["w"] * words) + "\n")
                self.assert_same("L01", 0, warns)
                if warns:
                    self.assertIn(f"{label} has {words} words, over the {guide}", messages(self.lint("L01"), "L01", "warn")[0])
        self.put(rel, "ok\n")

    def test_reference_limit_is_advisory(self):
        # OD23 item (f): a reference over about 1,500 words (1,651 and beyond included) warns and never fails.
        cases = ((1500, 0), (1501, 1), (1650, 1), (1651, 1), (4000, 1))
        self.assert_advisory_size(f"skills/{SKELETON_SLUG}/references/messaging-comparison.md", "reference", 1500, cases)
        self.assert_advisory_size("references/x/shared-guide.md", "reference", 1500, cases)

    def test_per_decision_reference_limit_is_advisory(self):
        # OD23 item (f): a per-decision reference over about 450 words (496 and beyond included) warns and never fails.
        cases = ((450, 0), (451, 1), (495, 1), (496, 1), (2000, 1))
        self.assert_advisory_size("references/x/D-A3-01.md", "per-decision reference", 450, cases)
        self.assert_advisory_size(f"skills/{SKELETON_SLUG}/references/D-A3-02.md", "reference", 450, cases)


class L02(Both, SkeletonCase):
    def fm(self, **changes):
        def edit(s):
            head, body = s.split("\n---\n", 1)
            lines = head.split("\n")
            out = []
            for line in lines:
                key = line.split(":")[0]
                if key in changes:
                    if changes[key] is not None:
                        out.append(f"{key}: {changes[key]}")
                else:
                    out.append(line)
            for k, v in changes.items():
                if k not in ("name", "description") and v is not None:
                    out.append(f"{k}: {v}")
            return "\n".join(out) + "\n---\n" + body
        self.edit_skill(edit)

    def test_skeleton_is_clean(self):
        self.assert_same("L02", 0)

    def test_extra_frontmatter_field(self):
        self.fm(license="MIT")
        self.assertTrue(any("only name and description" in m for m in messages(self.lint("L02"), "L02")))

    def test_description_word_limit_boundary(self):
        base = "Use when " + " ".join(["x"] * 30)
        self.fm(description=base + " " + " ".join(["y"] * 0) + ".")
        self.assert_same("L02", 0)
        forty = "Use when " + " ".join(["x"] * 30)  # 32 words
        self.fm(description="Use when " + " ".join(["w"] * 30) + " end.")  # 33 words
        self.assert_same("L02", 0)
        self.fm(description="Use when " + " ".join(["w"] * 38) + ".")  # 40 words
        self.assert_same("L02", 0)
        self.fm(description="Use when " + " ".join(["w"] * 39) + ".")  # 41 words
        self.assertTrue(any("41 words" in m for m in messages(self.lint("L02"), "L02")))

    def test_abbreviations_do_not_end_the_sentence(self):
        for desc in ("Use when you choose a broker, e.g. a queue or a topic, for an interface.",
                     "Use when you compare a managed service vs. a self-hosted one for the integration layer.",
                     "Use when a limit applies, i.e. when volume is high, to a message route.",
                     "Use when the cost, cf. the pricing page, decides between two tiers."):
            with self.subTest(desc=desc):
                self.fm(description=desc)
                self.assert_same("L02", 0)

    def test_a_second_sentence_after_an_abbreviation_is_still_found(self):
        self.fm(description="Use when you choose a broker, e.g. a queue. Then do something else.")
        self.assertTrue(any("one sentence" in m for m in messages(self.lint("L02"), "L02")))

    def test_two_sentences(self):
        self.fm(description="Use when a thing happens. Then do something else.")
        self.assertTrue(any("one sentence" in m for m in messages(self.lint("L02"), "L02")))

    def test_must_begin_with_use_when(self):
        self.fm(description="Choose the integration service for a solution.")
        self.assertTrue(any("Use when" in m for m in messages(self.lint("L02"), "L02")))

    def test_name_must_equal_folder_and_be_in_the_vocabulary(self):
        self.fm(name="some-other-name")
        found = messages(self.lint("L02"), "L02")
        self.assertTrue(any("folder slug" in m for m in found) and any("vocabulary" in m for m in found))

    def test_missing_frontmatter(self):
        self.edit_skill(lambda s: s.split("\n---\n", 1)[1])
        self.assertTrue(any("no frontmatter" in m for m in messages(self.lint("L02"), "L02")))


class L03(Both, SkeletonCase):
    def test_skeleton_is_clean(self):
        self.assert_same("L03", 0)

    def test_missing_required_field_fails_the_schema(self):
        self.edit_meta(lambda s: re.sub(r"^owner:.*\n", "", s, flags=re.M))
        self.assertTrue(any("schema" in m for m in messages(self.lint("L03"), "L03")))

    def test_unparsable_sidecar(self):
        self.edit_meta(lambda s: "id: [unclosed\n" + s)
        self.assertTrue(any("not valid" in m for m in messages(self.lint("L03"), "L03")))

    def test_owned_decision_not_in_the_catalogue(self):
        self.edit_meta(lambda s: s.replace("  - D-A3-03\n", "  - D-A3-03\n  - D-A3-77\n", 1))
        self.assertTrue(any("D-A3-77" in m for m in messages(self.lint("L03"), "L03")))

    def test_owned_decision_belongs_to_another_skill(self):
        self.edit_meta(lambda s: s.replace("  - D-A3-03\n", "  - D-A3-03\n  - D-P1-01\n", 1))
        self.assertTrue(any("D-P1-01" in m and "not A3" in m for m in messages(self.lint("L03"), "L03")))

    def test_missing_sidecar(self):
        (self.skill / "skill.meta.yml").unlink()
        self.assertTrue(any("no skill.meta.yml" in m for m in messages(self.lint("L03"), "L03")))

    def test_schema_accepts_a_part_letter_and_refuses_lower_case(self):
        # A rule_triggers entry of a decision written in parts carries the part letter (spec/skill-format.md section 5, OD22).
        entry = "  - {decision: D-A3-02, rule: D1, trigger_input:"
        for part, errors in (("A", 0), ("Z", 0), ("a", 1), ("AB", 1), ("1", 1)):
            with self.subTest(part=part):
                self.setUp()
                self.edit_meta(lambda s: s.replace(entry, f"  - {{decision: D-A3-02, part: '{part}', rule: D1, trigger_input:", 1))
                self.assert_same("L03", errors)


class L05(Both, SkeletonCase):
    def test_skeleton_is_clean(self):
        self.assert_same("L05", 0)

    def test_malformed_markers(self):
        for bad in ("{{F: F-AZ-001}}", "{{F:F-AZ-001", "{{F:bad-id}}", "{{f:F-AZ-001}}", "{{F:F-AZ-1}}", "{{ F:F-AZ-001}}"):
            with self.subTest(marker=bad):
                self.setUp()
                self.edit_skill(lambda s: s + "\nExtra " + bad + " here.\n")
                rep = self.lint("L05")
                self.assertEqual(len(messages(rep, "L05", "error")), 1)

    def test_every_file_the_render_reads_is_scanned(self):
        """Any markdown file under skills/, references/ or common/ is rendered, so a malformed marker in it must be found."""
        for rel in (f"skills/{SKELETON_SLUG}/notes.md", f"skills/{SKELETON_SLUG}/references/deep/more.md",
                    "references/other/card.md"):
            with self.subTest(file=rel):
                self.put(rel, "A {{F:oops}} marker.\n")
                found = [f for f in self.lint("L05").findings if f.file == rel]
                self.assertEqual(len(found), 1, rel)

    def test_reported_line_is_the_file_line(self):
        self.edit_skill(lambda s: s + "\n{{F:oops}}\n")
        rep = self.lint("L05")
        total = len((self.skill / "SKILL.md").read_text(encoding="utf-8").split("\n"))
        self.assertEqual([f.line for f in rep.findings], [total - 1])


class L12(Both, SkeletonCase):
    def test_skeleton_is_clean(self):
        self.assert_same("L12", 0)

    def test_four_references_listed(self):
        self.edit_meta(lambda s: s.replace("  - azure-services/logic-apps.md\n", "  - azure-services/logic-apps.md\n  - azure-services/event-grid.md\n"))
        rep = self.lint("L12")
        self.assertTrue(any("4 references" in m for m in messages(rep, "L12", "warn")))
        self.assertEqual(messages(rep, "L12", "error"), [])

    FOURTH = "  - azure-services/logic-apps.md\n  - azure-services/event-grid.md\n"

    def lint_sidecar_rules(self, release):
        """L03 (schema) and L12 together, as a real run applies them to the references list."""
        from datetime import date
        from tools.library.lint import run
        return run(self.src, release=release, today=date(2026, 12, 9), only={"L03", "L12"})

    def test_exactly_three_references_is_clean(self):
        # OD15 decision 6: the limit is three; the skeleton lists exactly three (one reference and two cards).
        import yaml
        self.assertEqual(len(yaml.safe_load(self.read(self.src, f"skills/{SKELETON_SLUG}/skill.meta.yml"))["references"]), 3)
        for release in (False, True):
            rep = self.lint_sidecar_rules(release)
            self.assertEqual(rep.findings, [], release)

    def test_four_references_warn_and_never_error_in_either_mode(self):
        # OD15 decision 6: above three references is advisory. Neither L12 nor the sidecar schema (L03) may fail it, at release too.
        self.edit_meta(lambda s: s.replace("  - azure-services/logic-apps.md\n", self.FOURTH))
        for release in (False, True):
            with self.subTest(release=release):
                rep = self.lint_sidecar_rules(release)
                self.assertEqual([f.text() for f in rep.findings if f.severity == "error"], [])
                warns = messages(rep, "L12", "warn")
                self.assertEqual(len(warns), 1, rep.findings)
                self.assertIn("4 references listed", warns[0])
                self.assertIn("advisory limit of 3", warns[0])

    def test_body_names_a_file_the_sidecar_does_not_list(self):
        self.edit_skill(lambda s: s + "\nAlso read `azure-services/event-grid.md` when events are in scope.\n")
        self.assertTrue(any("event-grid.md" in m for m in messages(self.lint("L12"), "L12")))

    def test_three_other_skills_named(self):
        self.edit_skill(lambda s: s + "\nSee residency-sovereignty, cost-licensing-capacity and platform-app-selection.\n")
        found = messages(self.lint("L12"), "L12")
        self.assertTrue(any("3 other skills" in m for m in found), found)

    def test_two_other_skills_named_is_fine(self):
        self.edit_skill(lambda s: s + "\nSee cost-licensing-capacity and governance-operating-model-adoption.\n")
        self.assert_same("L12", 0)

    PER_DECISION = ("# {id} Another decision\n\nRun once.\n\n**Disqualify (apply all, in order)**\n\n- **D1.** x.\n\n"
                    "**Select (first match wins)**\n\n- **S1.** y.\n\n- **Default.** **A**: z.\n\n**Options**\n\n| a | b |\n|---|---|\n| A | B |\n")

    def own_by_reference(self, ids, body_slug=SKELETON_SLUG):
        """Each id moves into references/<slug>/<id>.md, listed in one body line, with its rule_triggers entries."""
        lines = "".join(f"Per-decision reference: references/{body_slug}/{i}.md ({i}).\n" for i in ids)
        triggers = "".join(f"  - {{decision: {i}, rule: {r}, trigger_input: \"An input that fires {r}.\"}}\n"
                           for i in ids for r in ("D1", "S1", "default"))
        for i in ids:
            self.put(f"references/{SKELETON_SLUG}/{i}.md", self.PER_DECISION.format(id=i))
        self.edit_skill(lambda s: s.replace("\n## Residency check", "\n" + lines + "\n## Residency check", 1))
        self.edit_meta(lambda s: s.replace("  - D-A3-03\n", "  - D-A3-03\n" + "".join(f"  - {i}\n" for i in ids), 1)
                       .replace("rule_triggers:\n", "rule_triggers:\n" + triggers, 1))

    def test_per_decision_references_are_not_counted_or_forbidden(self):
        self.own_by_reference(["D-A3-01", "D-A3-04", "D-A3-05"])
        for release in (False, True):
            rep = self.lint("L12", release=release)
            self.assertEqual(rep.findings, [], release)
            self.assertGreater(rep.checked["L12"], 0)

    def test_a_per_decision_reference_of_a_decision_the_skill_does_not_own_is_still_named_but_unlisted(self):
        self.own_by_reference(["D-A3-01"])
        self.edit_skill(lambda s: s + f"\nAlso references/{SKELETON_SLUG}/D-A3-04.md and references/other-skill/D-A3-01.md.\n")
        found = messages(self.lint("L12"), "L12", "error")
        self.assertEqual(len(found), 2, found)
        self.assertTrue(any("D-A3-04.md" in m for m in found) and any("other-skill" in m for m in found), found)

    def test_l12_l15_and_l17_agree_on_a_skill_with_more_than_three_decisions(self):
        """Five owned decisions: two in the body, three in per-decision references. Run together (as the real run does), clean."""
        from datetime import date
        from tools.library.lint import run
        self.own_by_reference(["D-A3-01", "D-A3-04", "D-A3-05"])
        for release in (False, True):
            rep = run(self.src, release=release, today=date(2026, 12, 9), only={"L03", "L12", "L15", "L17"})
            self.assertEqual(rep.errors, [])
            self.assertEqual([f.text() for f in rep.findings if f.rule in ("L12", "L15", "L17")], [], release)
            self.assertEqual(rep.checked["L17"], 1 + 3)         # the body, and each per-decision reference


class L17(Both, SkeletonCase):
    DECISION = ("\n### {id} Another decision\n\nRun once.\n\n**Disqualify (apply all, in order)**\n\n- **D1.** x.\n\n"
                "**Select (first match wins)**\n\n- **S1.** y.\n\n- **Default.** **A**: z.\n\n**Options**\n\n| a | b |\n|---|---|\n| A | B |\n")

    def add_decisions(self, ids):
        text = "".join(self.DECISION.format(id=i) for i in ids)
        self.edit_skill(lambda s: s.replace("\n## Residency check", text + "\n## Residency check", 1))
        self.edit_meta(lambda s: s.replace("  - D-A3-03\n", "  - D-A3-03\n" + "".join(f"  - {i}\n" for i in ids), 1))

    def test_skeleton_is_clean(self):
        self.assert_same("L17", 0)

    def test_three_ok_four_warns_five_errors(self):
        self.add_decisions(["D-A3-01"])
        self.assert_same("L17", 0)
        self.add_decisions(["D-A3-04"])
        self.assert_same("L17", 0, 1)
        self.add_decisions(["D-A3-05"])
        self.assert_same("L17", 1)

    def test_part_headings_do_not_break_the_completeness_check(self):
        # Regression guard: a decision written in parts (level-4 `Part X` headings, each part complete) passes L17.
        part = ("\n#### Part {p}: Question {p}\n\nOnce per interface.\n\n**Disqualify (apply all, in order)**\n\n- **D1.** x.\n\n"
                "**Select (first match wins)**\n\n- **S1.** y.\n\n- **Default.** **A**: z.\n\n**Options**\n\n| a | b |\n|---|---|\n| A | B |\n")
        text = "\n### D-A3-01 A decision in parts\n\nScope: parts A and B are independent.\n" + part.format(p="A") + part.format(p="B")
        self.edit_skill(lambda s: s.replace("\n## Residency check", text + "\n## Residency check", 1))
        self.edit_meta(lambda s: s.replace("  - D-A3-03\n", "  - D-A3-03\n  - D-A3-01\n", 1))
        self.assert_same("L17", 0)

    def test_incomplete_decision_section(self):
        self.edit_skill(lambda s: s.replace("**Options**", "**Choices**", 1))
        self.assertTrue(any("Options" in m for m in messages(self.lint("L17"), "L17", "error")))

    def test_markers_in_a_comment_or_a_code_fence_do_not_make_a_section_complete(self):
        """Each case removes a real part, leaving the marker only where a reader (and the agent) would not see it as part."""
        cases = {
            "comment": lambda s: s.replace("**Options**", "<!-- **Options** -->", 1),
            "fence": lambda s: s.replace("**Options**", "```\n**Options**\n```", 1),
            "tilde fence": lambda s: s.replace("**Select (first match wins)**", "~~~\n**Select (first match wins)**\n~~~", 1),
            "multi-line comment": lambda s: s.replace("- **Default.** ", "<!--\n- **Default.** ", 1).replace("\n\n**Options**", "\n-->\n\n**Options**", 1),
        }
        for name, change in cases.items():
            with self.subTest(case=name):
                self.setUp()
                self.edit_skill(change)
                found = messages(self.lint("L17"), "L17", "error")
                self.assertTrue(any("is incomplete: missing" in m for m in found), found)

    def test_a_comment_is_not_the_scope_line(self):
        self.edit_skill(lambda s: s.replace("Run once per interface whose style (D-A3-01) is synchronous API, batch or file, or a workflow between systems.",
                                            "<!-- Run once per interface. -->", 1))
        found = messages(self.lint("L17"), "L17", "error")
        self.assertTrue(any("no scope line" in m for m in found), found)

    def test_owned_decision_missing_from_the_body(self):
        self.edit_meta(lambda s: s.replace("  - D-A3-03\n", "  - D-A3-03\n  - D-A3-01\n", 1))
        self.assertTrue(any("D-A3-01" in m for m in messages(self.lint("L17"), "L17", "error")))

    REFERENCE = "# D-A3-01 Another decision\n\n" + DECISION.split("\n\n", 1)[1]

    def own_by_reference(self, text):
        """D-A3-01 moves out of the body into references/<slug>/D-A3-01.md with the given content, listed in one body line."""
        self.edit_meta(lambda s: s.replace("  - D-A3-03\n", "  - D-A3-03\n  - D-A3-01\n", 1))
        self.put(f"references/{SKELETON_SLUG}/D-A3-01.md", text)
        self.edit_skill(lambda s: s.replace("\n## Residency check", f"\nPer-decision reference: references/{SKELETON_SLUG}/D-A3-01.md (D-A3-01).\n\n## Residency check", 1))

    def test_decision_in_a_listed_per_decision_reference_counts(self):
        self.own_by_reference(self.REFERENCE)
        self.assert_same("L17", 0)

    def test_per_decision_reference_holding_only_a_scope_line_is_incomplete(self):
        self.own_by_reference("Scope. Rules.\n")
        for release in (False, True):
            found = messages(self.lint("L17", release=release), "L17", "error")
            self.assertTrue(any("D-A3-01" in m and "missing Disqualify" in m for m in found), found)
            self.assertTrue(any("missing Options" in m for m in found), found)

    def test_per_decision_reference_without_a_scope_line_is_an_error(self):
        self.own_by_reference("# D-A3-01 Another decision\n\n" + self.REFERENCE.split("\n\n", 2)[2])
        rep = self.lint("L17")
        self.assertTrue(any("no scope line" in m for m in messages(rep, "L17", "error")), rep.findings)
        self.assertEqual([f.file for f in rep.findings], [f"references/{SKELETON_SLUG}/D-A3-01.md"])

    def test_per_decision_reference_missing_a_part_is_reported_against_the_reference_file(self):
        self.own_by_reference(self.REFERENCE.replace("**Default.**", "**Fallback.**", 1))
        rep = self.lint("L17")
        self.assertEqual([(f.file, f.severity) for f in rep.findings], [(f"references/{SKELETON_SLUG}/D-A3-01.md", "error")])
        self.assertIn("missing Default", rep.findings[0].message)

    def test_decision_decided_in_the_body_but_not_owned(self):
        self.add_decisions(["D-A3-01"])
        self.edit_meta(lambda s: s.replace("  - D-A3-01\n", "", 1))
        self.assertTrue(any("does not list as owned" in m for m in messages(self.lint("L17"), "L17", "error")))


class LintSummary(unittest.TestCase):
    def test_the_summary_line_lists_files_checked_and_the_rules_not_run_in_daily_mode(self):
        from tools.library.lint import Report
        self.assertEqual(Report([], {"L01": 2, "L02": 1}, ["L10"], []).summary(), "checked L01:2, L02:1; not run in daily mode: L10")
        self.assertEqual(Report([], {"L01": 2}, [], []).summary(), "checked L01:2")


if __name__ == "__main__":
    unittest.main()
