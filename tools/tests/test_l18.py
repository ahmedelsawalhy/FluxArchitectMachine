"""L18 Facts register is valid, and the render build's refusal to export hosts from a register that fails validation."""
import unittest
from datetime import date

import yaml

from tools.library.lint import run
from tools.library.loaders import load_yaml_text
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
            self.assertEqual(([f for f in rep.findings if f.severity == "error"], rep.errors), ([], []), release)
            # F-AZ-101 is verified without a stored review key: one counted warning for the file, never an error
            self.assertEqual([(f.file, f.severity) for f in rep.findings], [("facts/az.yml", "warn")], release)
            self.assertEqual(rep.checked["L18"], 4, release)       # facts/az.yml and the three valid examples

    def test_the_failing_examples_are_not_examined(self):
        self.put("facts/examples/invalid-extra.yml", "id: nonsense\n")
        self.assertEqual(self.lint18().checked["L18"], 4)      # facts/az.yml (empty) and the three valid examples
        self.assertEqual(l18(self.lint18()), [])

    def test_a_record_missing_required_fields_fails_the_schema_with_file_and_line(self):
        self.put("facts/az.yml", ONE_FACT + "- id: F-AZ-009\n  kind: status\n")
        found = [f for f in l18(self.lint18()) if f.severity == "error"]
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

    def test_the_real_register_and_examples_have_no_errors(self):
        # Warnings (a subject named by an unverified alias entry) are reported but never fail; errors are real defects.
        rep = run(REPO, release=False, today=TODAY, only={"L18"})
        self.assertEqual(([f.text() for f in rep.findings if f.severity == "error"], rep.errors), ([], []))
        self.assertGreaterEqual(rep.checked["L18"], 3)


def fact(fid="F-AZ-101", **over) -> dict:
    """ONE_FACT as a mapping (dates kept as strings), with fields replaced."""
    rec = load_yaml_text(ONE_FACT)[0]
    rec["id"] = fid
    rec.update(over)
    return rec


UNKNOWN = {"value": "unknown", "note": "Open question: not established?"}


def residency(fid, status="verified", see=None, basis=None) -> dict:
    """A residency record whose UAE `stored` facet is in-country (resting on `see` when given) and whose other facets are unknown;
    `basis` puts a likelihood on UAE `logged`."""
    stored = {"value": "in-country", "note": "Held in the region."}
    if see:
        stored["see_fact"] = see
    logged = dict(UNKNOWN)
    if basis:
        logged["likelihood"] = {"outcome": "in-country", "level": "medium", "basis": basis, "judgement": True}
    uae = {"regions_available": ["UAE North"], "stored": stored, "processed": dict(UNKNOWN), "logged": logged,
           "backup-or-dr": dict(UNKNOWN), "support-access": dict(UNKNOWN), "cross_border_exceptions": [], "controlling_setting": "Region"}
    ksa = {"regions_available": "unknown", **{f: dict(UNKNOWN) for f in ("stored", "processed", "logged", "backup-or-dr", "support-access")},
           "cross_border_exceptions": [], "controlling_setting": "none"}
    extra = {"note": "Assumed from the service overview."} if status == "assumption" else {}
    return fact(fid, kind="residency", volatility="residency", recheck_by="2027-02-06", status=status, claim=f"Where the service holds data ({fid}).", **extra,
                residency={"configuration": "One region.", "uae": uae, "ksa": ksa, "evidence": {"confidence": "high", "note": "One page."}})


PRICE = {"amount": 0.979, "currency": "USD", "unit": "per messaging unit per hour, Premium tier", "region": "UAE North (uaenorth)", "as_of": "2026-12-08"}


def price(fid="F-AZ-110", value="0.979 USD per messaging unit per hour, Premium tier, UAE North (uaenorth), as of 2026-12-08.", **block) -> dict:
    return fact(fid, kind="list-price", volatility="volatile", recheck_by="2027-03-08", claim=f"List price ({fid}).", value=value,
                price={**PRICE, **block})


class L18RegisterRules(SkeletonCase):
    """OD39 item 4b: the checks spec/facts-schema.md ("Linter checks beyond the schema") says the linter runs, beyond the schema,
    the area and the unique-ID checks: the recheck_by window, see_fact and alias fact_id targets, illustrative records only under
    facts/examples/, current subject names, list-price agreement, and register records named in a likelihood basis."""

    def put_records(self, records, rel="facts/az.yml"):
        self.put(rel, yaml.safe_dump(records, sort_keys=False, allow_unicode=True, width=10000))

    def found(self, severity="error"):
        report = run(self.src, release=False, today=TODAY, only={"L18"})
        self.assertEqual(report.errors, [], "L18 must run")
        return [f for f in l18(report) if f.severity == severity]

    def messages(self, severity="error"):
        return [f.message for f in self.found(severity)]

    def assertOne(self, needle, severity="error"):
        got = self.messages(severity)
        self.assertEqual(len(got), 1, got)
        self.assertIn(needle, got[0])
        return got[0]

    def test_a_clean_register_of_every_kind_has_no_finding(self):
        self.put_records([self.keyed(r) for r in (fact(), residency("F-AZ-102"), residency("F-AZ-103", see="F-AZ-102", basis="The F-AZ-102 page says so."), price())])
        self.assertEqual(self.found("error") + self.found("warn"), [])

    # --- recheck_by window -------------------------------------------------------------------------------------------------------
    def test_recheck_by_later_than_accessed_plus_the_period_is_an_error(self):
        self.put_records([fact(recheck_by="2027-06-07")])                     # semi-stable: 2026-12-08 + 180 days is 2027-06-06
        message = self.assertOne("F-AZ-101: recheck_by 2027-06-07 is later than")
        self.assertIn("2027-06-06", message)
        self.assertIn("semi-stable", message)

    def test_an_earlier_recheck_by_is_allowed_and_one_before_accessed_is_an_error(self):
        self.put_records([fact(recheck_by="2026-12-20")])
        self.assertEqual(self.found(), [])
        self.put_records([fact(recheck_by="2026-12-07")])
        self.assertOne("F-AZ-101: recheck_by 2026-12-07 is before accessed 2026-12-08")

    def test_the_finding_has_the_record_line(self):
        self.put_records([fact("F-AZ-100"), fact(recheck_by="2030-01-01", claim="Other claim.")])
        second = self.read(self.src, "facts/az.yml").splitlines().index("- id: F-AZ-101") + 1
        self.assertEqual([(f.file, f.line) for f in self.found()], [("facts/az.yml", second)])

    # --- see_fact targets ----------------------------------------------------------------------------------------------------------
    def test_a_see_fact_target_that_is_not_in_the_register_is_an_error(self):
        self.put_records([residency("F-AZ-102", see="F-AZ-199")])
        self.assertOne("residency.uae.stored.see_fact points to F-AZ-199, which is not in the register")

    def test_a_see_fact_to_a_teaching_example_is_an_error(self):
        self.put_records([residency("F-AZ-102", see="F-AZ-001")])            # F-AZ-001 is the first teaching record
        self.assertOne("F-AZ-001, a teaching example")

    def test_a_verified_facet_resting_on_a_record_that_is_not_verified_is_an_error(self):
        for status in ("unverified", "rejected", "assumption"):
            with self.subTest(status=status):
                self.put_records([residency("F-AZ-102", status=status), residency("F-AZ-103", see="F-AZ-102")])
                self.assertOne(f"F-AZ-102, which is {status}")

    def test_an_unverified_record_may_rest_on_an_unverified_one(self):
        self.put_records([residency("F-AZ-102", status="unverified"), residency("F-AZ-103", status="unverified", see="F-AZ-102")])
        self.assertEqual(self.found(), [])

    def test_a_see_fact_to_the_record_itself_is_an_error(self):
        self.put_records([residency("F-AZ-102", see="F-AZ-102")])
        self.assertOne("points to the record itself")

    # --- alias fact_id targets -----------------------------------------------------------------------------------------------------
    def test_an_alias_fact_id_that_is_not_in_the_register_is_an_error_at_the_entry(self):
        self.put_records([fact()])
        self.put("facts/aliases.yml", "aliases:\n  - current: New Name\n    previous: [Old Name]\n    relation: renamed\n"
                                      "    status: verified\n    fact_id: F-AZ-199\n  - current: Other\n    previous: [Older]\n"
                                      "    relation: renamed\n    status: verified\n    fact_id: F-AZ-101\n")
        found = self.found()
        self.assertEqual([(f.file, f.line) for f in found], [("facts/aliases.yml", 2)], found)
        self.assertIn("New Name", found[0].message)
        self.assertIn("F-AZ-199 is not in the register", found[0].message)

    # --- illustrative records ------------------------------------------------------------------------------------------------------
    def test_an_illustrative_record_in_a_register_file_is_an_error(self):
        self.put_records([fact(status="unverified", illustrative=True)])
        self.assertOne("F-AZ-101 is an illustrative (teaching) record; it belongs in facts/examples/")

    # --- current subject names -----------------------------------------------------------------------------------------------------
    def aliases(self, relation, status="verified", fact_id="F-AZ-101"):
        self.put("facts/aliases.yml", f"aliases:\n  - current: Azure Message Hub\n    previous: [Azure Service Bus]\n"
                                      f"    relation: {relation}\n    status: {status}\n    fact_id: {fact_id}\n")

    def test_a_subject_named_by_a_verified_renamed_or_folded_into_entry_is_an_error(self):
        for relation in ("renamed", "folded-into"):
            with self.subTest(relation=relation):
                self.put_records([fact("F-AZ-100"), fact(claim="Second claim."), fact("F-AZ-102", claim="The proving fact.")])
                self.aliases(relation, fact_id="F-AZ-102")
                found = self.found()
                self.assertEqual(len(found), 2, found)
                self.assertIn("subject 'Azure Service Bus' is a previous name", found[0].message)
                self.assertIn("use Azure Message Hub", found[0].message)

    def test_an_unverified_entry_only_warns_and_replaced_by_and_unknown_are_not_reported(self):
        self.put_records([self.keyed(fact())])
        self.aliases("renamed", status="unverified", fact_id="null")
        self.assertEqual(self.found(), [])
        self.assertIn("warn only", self.assertOne("previous name", "warn"))
        for relation in ("replaced-by", "unknown"):
            with self.subTest(relation=relation):
                self.aliases(relation, fact_id="F-AZ-101")
                self.assertEqual(self.found() + self.found("warn"), [])

    # --- list-price agreement ------------------------------------------------------------------------------------------------------
    def test_a_list_price_value_that_states_another_amount_is_an_error(self):
        self.put_records([price(value="9.79 USD per messaging unit per hour, Premium tier, UAE North (uaenorth), as of 2026-12-08.")])
        self.assertOne("does not state the price amount 0.979 USD")

    def test_amounts_compare_as_numbers(self):
        for amount, text in ((200.0, "200"), (10.0, "10.00"), (0.000026, "0.000026"), (1000.0, "1,000"), (1.0, "1.0")):
            with self.subTest(text=text):
                self.put_records([price(value=f"{text} USD per messaging unit per hour, Premium tier, UAE North (uaenorth), as of 2026-12-08.",
                                        amount=amount)])
                self.assertEqual(self.found(), [])

    def test_the_amount_must_stand_next_to_the_currency(self):
        # The amount elsewhere in the text (a tier boundary, a unit) does not state the price.
        self.put_records([price(value="1.2 USD per messaging unit per hour, Premium tier, first 0.979 million free, UAE North (uaenorth), as of 2026-12-08.")])
        self.assertOne("amount 0.979 USD")

    def test_currency_unit_region_and_date_must_each_be_stated(self):
        base = "0.979 USD per messaging unit per hour, Premium tier, UAE North (uaenorth), as of 2026-12-08."
        for wrong, needle in ((base.replace("USD", "EUR"), "amount 0.979 USD"), (base.replace("per messaging unit per hour", "per hour"), "unit"),
                              (base.replace("UAE North (uaenorth)", "Saudi Arabia East"), "region"), (base.replace("2026-12-08", "2026-12-01"), "as_of")):
            with self.subTest(needle=needle):
                self.put_records([price(value=wrong)])
                self.assertOne(needle)

    def test_the_unit_and_region_are_matched_on_their_main_part(self):
        # The unit up to its first comma and the region before a bracket: the value may word the qualifiers its own way.
        self.put_records([price(value="0.979 USD per Messaging Unit per hour (the Premium meter), UAE North, as of 2026-12-08.")])
        self.assertEqual(self.found(), [])

    # --- likelihood basis ----------------------------------------------------------------------------------------------------------
    def test_a_likelihood_basis_naming_a_record_that_is_not_in_the_register_is_an_error(self):
        self.put_records([residency("F-AZ-102", basis="Inferred from F-AZ-999 and the overview page.")])
        self.assertOne("residency.uae.logged.likelihood.basis names F-AZ-999, which is not in the register")

    # --- fix round: stored review keys (M3 / Astra 3) -----------------------------------------------------------------------------
    def keyed(self, rec):
        from tools.library.factcheck import review_key
        return {**rec, "reviewed": {"key": review_key(rec), "reviewer": "checker", "date": "2026-12-08"}}

    def test_a_verified_record_edited_after_its_support_check_is_an_error(self):
        self.put_records([{**self.keyed(fact()), "value": "Something else"}])
        self.assertOne("F-AZ-101: the record changed after its support check")

    def test_a_record_whose_stored_key_matches_has_no_finding(self):
        self.put_records([self.keyed(fact()), self.keyed(residency("F-AZ-102")), self.keyed(price())])
        self.assertEqual(self.found() + self.found("warn"), [])

    def test_a_key_of_an_unknown_version_is_an_error(self):
        rec = self.keyed(fact())
        rec["reviewed"]["key"] = "v9:" + "0" * 32
        self.put_records([rec])
        self.assertOne("version")

    def test_verified_records_without_a_stored_key_give_one_counted_warning_per_file(self):
        self.put_records([self.keyed(fact("F-AZ-100", claim="First.")), fact(claim="Second."), price()])
        message = self.assertOne("2 verified records carry no review key", "warn")
        self.assertIn("support-sheet --facts", message)
        self.assertEqual(self.found(), [])

    # --- fix round: Opus minors 4, 5 and 9 ------------------------------------------------------------------------------------------
    def test_the_alias_proving_fact_may_carry_the_previous_name(self):
        self.put_records([fact("F-AZ-100"), fact(claim="Second claim.")])
        self.aliases("renamed", fact_id="F-AZ-100")
        found = self.found()
        self.assertEqual([m.split(":")[0] for m in self.messages()], ["F-AZ-101"], found)

    def test_an_impossible_date_is_an_error(self):
        for field_name, value in (("accessed", "2026-02-30"), ("recheck_by", "2027-02-29")):
            with self.subTest(field=field_name):
                self.put_records([fact(**{field_name: value})])
                self.assertIn(f"{field_name} {value} is not a real date", " ".join(self.messages()))
        self.put_records([price(as_of="2026-04-31")])
        self.assertIn("price.as_of 2026-04-31 is not a real date", " ".join(self.messages()))

    def test_an_excerpt_under_five_words_is_an_error(self):
        self.put_records([fact(excerpt="Only four words here.")])
        self.assertOne("excerpt has 4 words; at least 5")

    def test_any_record_resting_on_a_rejected_record_is_an_error(self):
        self.put_records([residency("F-AZ-102", status="rejected"), residency("F-AZ-103", status="unverified", see="F-AZ-102")])
        self.assertOne("F-AZ-102, which is rejected")

    # --- the render's gate is unchanged --------------------------------------------------------------------------------------------
    def test_the_structural_check_the_render_uses_does_not_run_the_register_rules(self):
        from tools.library.factcheck import register_findings
        self.put_records([fact(recheck_by="2030-01-01")])
        self.assertEqual(register_findings(self.src, "L18")[0], [])
        self.assertEqual(len([f for f in register_findings(self.src, "L18", rules=True)[0] if f.severity == "error"]), 1)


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
