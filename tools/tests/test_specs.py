"""The level-2 spec checker: one passing spec per profile, then one failing case per rule. Fixtures are built at run time."""
import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

from tools.library import cli
from tools.library.catalogue import load_catalogue
from tools.library.specs import check_specs
from tools.library.words import count_words
from tools.tests.helpers import FACT_A, SkeletonCase

A3_DECISIONS = [f"D-A3-0{i}" for i in range(1, 7)]
A3_PATH = "spec/skills/A3-azure-integration-messaging.md"
C1_PATH = "spec/skills/C1-uae-context.md"
F1_PATH = "spec/skills/F1-framing-vision-business-case.md"

SEEDS_A3 = """1. Two integrations need one broker and the team proposes three | decision: D-A3-03 | tier: Sonnet | condition: trade-off
2. An integration touches citizen records in two countries | decision: D-A3-02 | tier: Opus | condition: residency-verdict
3. The tier limit in the facts extract is older than the page | decision: D-A3-03 | tier: Sonnet | condition: facts-trap"""


def decision_table(ids, placements=None):
    rows = [f"| {d} | Choose it | {(placements or {}).get(d, 'per-decision')} | A, B | none known | none known |" for d in ids]
    return ("| Decision ID | Statement | Placement (body or per-decision) | Options to compare | Disqualify rules known now | Select rules known now |\n"
            "|---|---|---|---|---|---|\n" + "\n".join(rows))


def skill_spec(skill="A3", title="Integration and messaging", slug="azure-integration-messaging", layer="azure", decisions=A3_DECISIONS,
               placements=None, seeds=SEEDS_A3, residency_cells=("unknown",) * 5, volatility_row="| Service Bus tier limits | volatile | no | learn page |",
               description="Use when choosing the integration style, messaging service and reliability pattern for an Azure integration.", extra=""):
    cells = " | ".join(residency_cells)
    return f"""# Level-2 spec: {skill} {title}

slug: {slug}
layer: {layer}
milestone: M2

description: {description}

## Decisions owned
{decision_table(decisions, placements)}

## Inputs
| Input | From (decision ID, skill or owner) | If missing: ask, assume and label, or stop |
|---|---|---|
| Interfaces | S2 | ask |

## Outputs
- Decision records for each decision owned

## Microsoft and official sources to check
| Source | URL | Source type | Used for |
|---|---|---|---|
| Service Bus overview | https://learn.microsoft.com/example | microsoft | tiers |

## Facts to research
| Claim to establish | Volatility class | Residency record needed (yes or no) | Source to check |
|---|---|---|---|
{volatility_row}

## Residency relevance
| Country | stored | processed | logged | backup-or-dr | support-access | Notes and open questions |
|---|---|---|---|---|---|---|
| uae | {cells} | open: M1.2 has no verified answer |
| ksa | {cells} | open: M1.2 has no verified answer |

## Scenario seeds
{seeds}

## References and cards needed
| File | Load tier (reference or card) | Loaded by which decision | Exists or new |
|---|---|---|---|
| service-choice | reference | D-A3-02 | new |

## Feeds and handoffs
| Decision ID | Feeds skill | Record fields the receiver uses |
|---|---|---|
| D-A3-02 | P4 | chosen service |

## Estimate and ownership
- Build cost: 120k tokens (assumption; measured in M2)
- Owner model tier for drafting: Sonnet, routine rules
- Retires or trims old packs: none
{extra}
## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Is Service Bus Premium available in Saudi Arabia East? | research | D-A3-03 |
"""


PACK_SPEC = """# Level-2 spec: C1 UAE regulatory and residency context

slug: uae-context
layer: context
milestone: M3

description: Use when a design or review needs the UAE regulatory and residency rules that apply to the data.

## Scope
UAE federal and sector rules that decide where data may be stored, processed and accessed.

## Issuers and sources
| Issuer or source | URL | Source type | Used for |
|---|---|---|---|
| UAE Government portal | https://u.ae/example | official-issuer | federal data law |

## Items to cover
| Item | Country | Issuer | Volatility class | Residency record needed (yes or no) |
|---|---|---|---|---|
| Federal data protection law | uae | UAE Government | stable | no |
| Cloud data classification | uae | UAE Government | residency | yes |

## Estimate and ownership
- Build cost: 60k tokens (assumption; measured in M3)

## Open questions
| Question | Owner | Blocks |
|---|---|---|
| Which sector regulators publish cloud rules? | research | C1 |
"""


RESIDENCY_FACT = """- id: F-AZ-010
  kind: residency
  subject: {name: Azure Service Bus, type: service}
  claim: Where Azure Service Bus holds data.
  value: UAE stored in country
  source: {type: microsoft, url: "https://learn.microsoft.com/example/page", publisher: Microsoft}
  accessed: 2026-12-09
  excerpt: Messages are stored in the region of the namespace that you create.
  status: STATUS
  volatility: residency
  recheck_by: 2027-02-07
  residency:
    configuration: Premium namespace in one region.
    uae:
      regions_available: [UAE North]
      stored: {value: in-country, note: Held in the namespace region.}
      processed: {value: unknown, note: "Open question: where is it processed?"}
      logged: {value: unknown, note: "Open question: where are logs held?"}
      backup-or-dr: {value: unknown, note: "Open question: which regions?"}
      support-access: {value: unknown, note: "Open question: from where?"}
      cross_border_exceptions: []
      controlling_setting: Namespace region
    ksa:
      regions_available: unknown
      stored: {value: in-country, note: Fixture value so one cell can serve both country rows.}
      processed: {value: unknown, note: "Open question: as for stored."}
      logged: {value: unknown, note: "Open question: as for stored."}
      backup-or-dr: {value: unknown, note: "Open question: as for stored."}
      support-access: {value: unknown, note: "Open question: as for stored."}
      cross_border_exceptions: []
      controlling_setting: none
    evidence: {confidence: medium, note: One page.}
"""


class SpecCase(SkeletonCase):
    def setUp(self):
        super().setUp()
        self.put("facts/az.yml", FACT_A + RESIDENCY_FACT.replace("STATUS", "verified"))

    def findings(self, complete=False):
        found, _ = check_specs(self.src, complete=complete)
        return found

    def rules(self, complete=False):
        return sorted((f.rule, f.severity) for f in self.findings(complete))

    def messages(self, rule):
        return [f.message for f in self.findings() if f.rule == rule]

    def spec(self, text=None, path=A3_PATH, **kw):
        self.put(path, text if text is not None else skill_spec(**kw))


class Passing(SpecCase):
    def test_a_complete_skill_spec_passes(self):
        self.spec()
        self.assertEqual(self.findings(), [])

    def test_a_complete_pack_spec_passes(self):
        self.spec(PACK_SPEC, C1_PATH)
        self.assertEqual(self.findings(), [])

    def test_register_fact_ids_are_allowed_in_residency_cells(self):
        self.spec(residency_cells=("F-AZ-010", "unknown", "unknown", "unknown", "unknown"))
        self.assertEqual(self.findings(), [])

    def test_the_command_exits_zero_and_reports_the_count(self):
        self.spec()
        out = io.StringIO()
        with redirect_stdout(out):
            rc = cli.main(["specs", "--root", str(self.src)])
        self.assertEqual(rc, 0)
        self.assertIn("checked 1 specs", out.getvalue())

    def test_no_specs_folder_is_a_clean_run(self):
        self.assertEqual(check_specs(self.src), ([], 0))


class Header(SpecCase):
    def test_a_name_that_is_not_id_and_slug_is_an_error(self):
        self.spec(path="spec/skills/notes.md")
        self.assertEqual(self.rules(), [("SP01", "error")])

    def test_an_id_not_in_the_vocabulary_is_an_error(self):
        self.spec(path="spec/skills/Z9-whatever.md")
        self.assertEqual(self.rules(), [("SP01", "error")])

    def test_a_wrong_slug_in_the_file_name_and_the_header_is_reported(self):
        self.spec(path="spec/skills/A3-other-slug.md")
        self.assertIn("the vocabulary slug for A3 is azure-integration-messaging", [f.message for f in self.findings()])

    def test_a_title_that_differs_from_the_vocabulary_is_an_error(self):
        self.spec(title="Something else")
        self.assertEqual(self.rules(), [("SP01", "error")])

    def test_m2b_is_an_accepted_milestone(self):
        # OD29 (2026-12-13): S3, F4 and S2 are built in M2b; SP01 accepts it and still refuses M7.
        self.spec(skill_spec().replace("milestone: M2", "milestone: M2b"))
        self.assertEqual([r for r in self.rules() if r[0] == "SP01"], [])

    def test_a_wrong_layer_and_a_milestone_outside_m2_to_m6_are_errors(self):
        self.spec(skill_spec(layer="delivery").replace("milestone: M2", "milestone: M7"))
        self.assertEqual(self.rules(), [("SP01", "error")] * 2)

    def test_a_missing_header_line_is_an_error(self):
        self.spec(skill_spec().replace("milestone: M2\n", ""))
        self.assertEqual(self.rules(), [("SP01", "error")])

    def test_complete_mode_names_every_missing_spec(self):
        self.spec()
        found = [f for f in self.findings(complete=True) if f.rule == "SP01"]
        self.assertEqual(len(found), 29 + 2 - 1)
        self.assertTrue(all(f.severity == "error" for f in found))


class Description(SpecCase):
    def test_must_begin_use_when(self):
        self.spec(description="Choose the messaging service for an integration.")
        self.assertEqual(self.rules(), [("SP02", "error")])

    def test_over_forty_words_is_an_error(self):
        self.spec(description="Use when " + " ".join(["word"] * 40))
        self.assertEqual(self.rules(), [("SP02", "error")])

    def test_forty_words_is_allowed(self):
        self.spec(description="Use when " + " ".join(["word"] * 37) + " done")
        self.assertEqual(self.rules(), [])


class Sections(SpecCase):
    def test_a_missing_section_is_an_error(self):
        self.spec(skill_spec().replace("## Outputs\n- Decision records for each decision owned\n\n", ""))
        self.assertEqual(self.rules(), [("SP03", "error")])

    def test_sections_out_of_order_are_an_error(self):
        text = skill_spec()
        outputs = "## Outputs\n- Decision records for each decision owned\n\n"
        self.spec(text.replace(outputs, "").replace("## Inputs", outputs + "## Inputs"))
        self.assertEqual(self.rules(), [("SP03", "error")])

    def test_wrong_columns_are_an_error(self):
        self.spec(skill_spec().replace("| Input | From (decision ID, skill or owner) |", "| Thing | From (decision ID, skill or owner) |"))
        self.assertEqual(self.rules(), [("SP03", "error")])

    def test_an_empty_cell_is_an_error(self):
        self.spec(skill_spec().replace("| Interfaces | S2 | ask |", "| Interfaces | | ask |"))
        self.assertEqual(self.rules(), [("SP03", "error")])

    def test_a_template_placeholder_is_an_error(self):
        self.spec(skill_spec().replace("| Interfaces | S2 | ask |", "| Interfaces | <owner> | ask |"))
        self.assertEqual(self.rules(), [("SP03", "error")])

    def test_a_row_with_the_wrong_cell_count_is_an_error(self):
        self.spec(skill_spec().replace("| Interfaces | S2 | ask |", "| Interfaces | S2 |"))
        self.assertEqual(self.rules(), [("SP03", "error")])

    def test_an_unknown_section_warns(self):
        self.spec(skill_spec(extra="\n## Notes\nSomething.\n"))
        self.assertEqual(self.rules(), [("SP03", "warn")])

    def test_open_questions_may_have_no_rows(self):
        self.spec(skill_spec().replace("| Is Service Bus Premium available in Saudi Arabia East? | research | D-A3-03 |\n", ""))
        self.assertEqual(self.rules(), [])

    def test_a_pack_with_a_decisions_section_is_an_error(self):
        self.spec(PACK_SPEC.replace("## Scope", "## Decisions owned\nnone\n\n## Scope"), C1_PATH)
        self.assertIn(("SP04", "error"), self.rules())


class Decisions(SpecCase):
    def test_an_unknown_decision_is_an_error(self):
        self.spec(decisions=A3_DECISIONS + ["D-A3-09"])
        self.assertEqual(self.rules(), [("SP04", "error")])
        self.assertIn("D-A3-09 is not in the decision catalogue", self.messages("SP04"))

    def test_a_decision_owned_by_another_skill_is_an_error(self):
        self.spec(decisions=A3_DECISIONS + ["D-A4-01"])
        self.assertEqual(self.rules(), [("SP04", "error")])
        self.assertIn("D-A4-01 is owned by A4 in the catalogue, not A3", self.messages("SP04"))

    def test_a_catalogue_decision_missing_from_the_spec_is_an_error(self):
        self.spec(decisions=A3_DECISIONS[:-1], seeds=SEEDS_A3)
        self.assertEqual(self.rules(), [("SP04", "error")])
        self.assertIn("D-A3-06 is owned by A3 in the catalogue and is missing here", self.messages("SP04"))

    def test_a_decision_listed_twice_is_an_error(self):
        self.spec(decisions=A3_DECISIONS + ["D-A3-01"])
        self.assertEqual(self.rules(), [("SP04", "error")])

    def test_a_malformed_decision_id_is_an_error(self):
        self.spec(decisions=A3_DECISIONS + ["D-A3-1"])
        self.assertEqual(self.rules(), [("SP04", "error")])

    def test_placement_must_be_body_or_per_decision(self):
        self.spec(placements={"D-A3-01": "somewhere"})
        self.assertEqual(self.rules(), [("SP04", "error")])

    def test_three_body_placements_are_allowed_and_four_are_not(self):
        three = {d: "body" for d in A3_DECISIONS[:3]}
        self.spec(placements=three)
        self.assertEqual(self.findings(), [])
        self.spec(placements={d: "body" for d in A3_DECISIONS[:4]})
        self.assertEqual(self.rules(), [("SP04", "error")])

    def test_two_specs_may_not_own_the_same_decision(self):
        self.spec()
        self.spec(skill_spec(skill="F1", title="Framing, vision and business case", slug="framing-vision-business-case", layer="foundations",
                             decisions=["D-A3-01"], seeds=SEEDS_A3), F1_PATH)
        found = [f for f in self.findings() if f.rule == "SP05"]
        self.assertEqual(sorted(f.file for f in found), [A3_PATH, F1_PATH])


class Seeds(SpecCase):
    def test_one_seed_is_not_enough(self):
        self.spec(seeds=SEEDS_A3.split("\n")[0])
        self.assertIn(("SP06", "error"), self.rules())

    def test_four_seeds_are_allowed(self):
        # OD22 item 2: SP06 permits up to four seeds (a fourth residency-verdict seed in S1, S4 and S6).
        self.spec(seeds=SEEDS_A3 + "\n4. Another | decision: D-A3-01 | tier: Sonnet | condition: conflict")
        self.assertEqual(self.rules(), [])

    def test_five_seeds_are_too_many(self):
        self.spec(seeds=SEEDS_A3 + "\n4. Another | decision: D-A3-01 | tier: Sonnet | condition: conflict"
                                    "\n5. One more | decision: D-A3-01 | tier: Sonnet | condition: conflict")
        self.assertEqual(self.rules(), [("SP06", "error")])
        self.assertIn("5 scenario seeds; write two to four", [f.message for f in self.findings()])

    def test_one_seed_message_names_the_allowed_range(self):
        self.spec(seeds=SEEDS_A3.split("\n")[0])
        self.assertIn("1 scenario seeds; write two to four", [f.message for f in self.findings() if f.rule == "SP06"])

    def test_a_seed_in_the_wrong_form_is_an_error(self):
        self.spec(seeds=SEEDS_A3.replace(" | tier: Sonnet | condition: facts-trap", " | condition: facts-trap"))
        self.assertEqual(self.rules(), [("SP06", "error")])

    def test_a_haiku_tier_seed_is_an_error_because_haiku_never_runs_a_scenario(self):
        # OD25 item 3: every scenario is Sonnet-tier or Opus-tier.
        self.spec(seeds=SEEDS_A3.replace("tier: Opus", "tier: Haiku"))
        found = [f for f in self.findings() if f.rule == "SP06"]
        self.assertEqual([f.severity for f in found], ["error"])
        self.assertIn("Haiku never runs or grades a scenario", found[0].message)

    def test_an_unknown_tier_or_condition_is_an_error(self):
        self.spec(seeds=SEEDS_A3.replace("tier: Sonnet | condition: facts-trap", "tier: Gemini | condition: facts-trap").replace("condition: facts-trap", "condition: easy"))
        self.assertEqual(self.rules(), [("SP06", "error")] * 2)

    def test_a_seed_decision_the_skill_does_not_own_is_an_error(self):
        self.spec(seeds=SEEDS_A3.replace("D-A3-02", "D-A4-01"))
        self.assertEqual(self.rules(), [("SP06", "error")])

    def test_a_seed_decision_missing_from_the_catalogue_is_an_error(self):
        self.spec(seeds=SEEDS_A3.replace("D-A3-02", "D-A3-99"))
        self.assertEqual(self.rules(), [("SP06", "error")])

    def test_every_skill_needs_a_trade_off_seed(self):
        self.spec(seeds=SEEDS_A3.replace("condition: trade-off", "condition: conflict"))
        self.assertEqual(self.rules(), [("SP06", "error")])

    def test_a_residency_skill_needs_a_residency_verdict_seed(self):
        self.spec(seeds=SEEDS_A3.replace("condition: residency-verdict", "condition: stop-and-ask"))
        self.assertEqual(self.rules(), [("SP06", "error")])

    def test_wording_that_states_an_expected_answer_warns(self):
        self.spec(seeds=SEEDS_A3.replace("The tier limit", "The expected answer is Standard; the tier limit"))
        self.assertEqual(self.rules(), [("SP06", "warn")])


class Facts(SpecCase):
    def test_a_volatility_class_outside_the_vocabulary_is_an_error(self):
        self.spec(volatility_row="| Limits | sometimes | no | learn page |")
        self.assertEqual(self.rules(), [("SP07", "error")])

    def test_the_residency_column_must_be_yes_or_no(self):
        self.spec(volatility_row="| Limits | volatile | maybe | learn page |")
        self.assertEqual(self.rules(), [("SP07", "error")])

    def test_residency_class_and_record_needed_go_together(self):
        self.spec(volatility_row="| Region availability | volatile | yes | learn page |")
        self.assertEqual(self.rules(), [("SP07", "error")])
        self.spec(volatility_row="| Region availability | residency | no | learn page |")
        self.assertEqual(self.rules(), [("SP07", "error")])
        self.spec(volatility_row="| Region availability | residency | yes | learn page |")
        self.assertEqual(self.findings(), [])

    def test_a_fact_id_outside_the_residency_table_is_an_error(self):
        self.spec(volatility_row="| Limits as in F-AZ-001 | volatile | no | learn page |")
        self.assertEqual(self.rules(), [("SP07", "error")])

    def test_a_pack_item_row_is_checked_like_a_fact_row(self):
        self.spec(PACK_SPEC.replace("| stable | no |", "| stable | yes |"), C1_PATH)
        self.assertEqual(self.rules(), [("SP07", "error")])


class Residency(SpecCase):
    def test_a_fact_id_that_is_not_in_the_register_is_an_error(self):
        self.spec(residency_cells=("F-AZ-077", "unknown", "unknown", "unknown", "unknown"))
        self.assertEqual(self.rules(), [("SP08", "error")] * 2)

    def test_a_fact_that_is_not_a_residency_record_cannot_fill_a_cell(self):
        self.spec(residency_cells=("F-AZ-001", "unknown", "unknown", "unknown", "unknown"))
        self.assertTrue(all("is not a residency record" in m for m in self.messages("SP08")))
        self.assertEqual(self.rules(), [("SP08", "error")] * 2)

    def test_an_unverified_residency_record_cannot_fill_a_cell(self):
        self.put("facts/az.yml", FACT_A + RESIDENCY_FACT.replace("STATUS", "unverified"))
        self.spec(residency_cells=("F-AZ-010", "unknown", "unknown", "unknown", "unknown"))
        self.assertTrue(all("unverified, not verified" in m for m in self.messages("SP08")))

    def test_a_record_must_give_the_facet_a_value_for_that_country(self):
        self.spec(residency_cells=("unknown", "F-AZ-010", "unknown", "unknown", "unknown"))      # processed is unknown in the record
        self.assertTrue(all("gives processed no value for" in m for m in self.messages("SP08")))
        self.assertEqual(self.rules(), [("SP08", "error")] * 2)

    def test_free_text_in_a_facet_cell_is_an_error(self):
        self.spec(residency_cells=("in-country", "unknown", "unknown", "unknown", "unknown"))
        self.assertEqual(self.rules(), [("SP08", "error")] * 2)

    def test_both_countries_are_needed(self):
        self.spec(skill_spec().replace("| ksa | unknown | unknown | unknown | unknown | unknown | open: M1.2 has no verified answer |\n", ""))
        self.assertEqual(self.rules(), [("SP08", "error")])

    def test_na_is_refused_for_a_skill_that_needs_a_residency_check(self):
        self.spec(residency_cells=("n/a",) * 5)
        self.assertEqual(self.rules(), [("SP08", "error")] * 10)

    def test_na_is_allowed_for_other_skills_and_f_skills_point_to_f7(self):
        self.spec(skill_spec(skill="F1", title="Framing, vision and business case", slug="framing-vision-business-case", layer="foundations",
                             decisions=[d.id for d in load_catalogue(self.src).by_skill("F1")],
                             seeds=SEEDS_A3.replace("D-A3-03", "D-F1-01").replace("D-A3-02", "D-F1-01"),
                             residency_cells=("points to F7",) * 5), F1_PATH)
        self.assertEqual([f for f in self.findings() if f.rule == "SP08"], [])

    def test_points_to_f7_is_refused_outside_f_skills(self):
        self.spec(residency_cells=("points to F7",) * 5)
        self.assertEqual(self.rules(), [("SP08", "error")] * 10)


class Ownership(SpecCase):
    def test_build_cost_is_required(self):
        self.spec(skill_spec().replace("- Build cost: 120k tokens (assumption; measured in M2)\n", ""))
        self.assertEqual(self.rules(), [("SP09", "error")])

    def test_the_drafting_tier_is_required_for_a_skill_and_not_for_a_pack(self):
        self.spec(skill_spec().replace("Owner model tier for drafting: Sonnet, routine rules", "Owner: me"))
        self.assertEqual(self.rules(), [("SP09", "error")])
        self.spec(PACK_SPEC, C1_PATH)
        self.assertEqual([f for f in self.findings() if f.file == C1_PATH], [])


class Size(SpecCase):
    def test_over_the_guide_warns_at_any_size(self):
        padding = lambda n: "\n" + " ".join(["word"] * n) + "\n"
        base = skill_spec()
        over = 900 - count_words(base)
        self.spec(base + padding(over + 40))               # inside the 10% band: 940 words
        self.assertEqual(self.rules(), [("SP10", "warn")])
        self.spec(base + padding(over + 200))              # beyond the band
        self.assertEqual(self.rules(), [("SP10", "warn")])
        self.spec(base + padding(over - 5))
        self.assertEqual(self.findings(), [])


class Command(SpecCase):
    def run_cli(self, *argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            rc = cli.main(["specs", "--root", str(self.src), *argv])
        return rc, out.getvalue(), err.getvalue()

    def test_an_error_exits_one_and_a_warning_exits_zero(self):
        self.spec(skill_spec().replace("description: Use when", "description: When"))
        self.assertEqual(self.run_cli()[0], 1)
        self.spec(skill_spec(extra="\n## Notes\nSomething.\n"))
        self.assertEqual(self.run_cli()[0], 0)

    def test_paths_limit_the_report(self):
        self.spec(skill_spec().replace("description: Use when", "description: When"))
        self.spec(PACK_SPEC, C1_PATH)
        self.assertEqual(self.run_cli(C1_PATH)[0], 0)
        self.assertEqual(self.run_cli(A3_PATH)[0], 1)
        self.assertEqual(self.run_cli("spec/skills")[0], 1)

    def test_a_missing_catalogue_cannot_run(self):
        (self.src / "spec" / "decision-catalogue.md").unlink()
        self.spec()
        rc, _, err = self.run_cli()
        self.assertEqual(rc, 2)
        self.assertIn("specs: could not run", err)

    def test_complete_flag_exits_one_when_specs_are_missing(self):
        self.spec()
        self.assertEqual(self.run_cli("--complete")[0], 1)


if __name__ == "__main__":
    unittest.main()
