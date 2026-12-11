"""Research tooling: raw page fetch with a cache, excerpt verification, support sheet and fact merge. No test touches the network."""
import contextlib
import io
import json
import unittest
from pathlib import Path

import yaml

from tools.library import cli, research
from tools.tests.helpers import TreeCase

TODAY = "2026-12-09"


def verdict(value="supports", reviewer="support-check-agent"):
    """A support entry. Since OD24 every entry names its reviewer; a bare verdict is refused."""
    return {"verdict": value, "reviewer": reviewer}
URL = "https://learn.microsoft.com/en-us/example/page"
LONG_TEXT = ("Azure Example Service stores customer data at rest in the region that you select when you create the resource. "
             "It is available in UAE North. ") * 6
PAGE_HTML = (f"<html><head><title>t</title><style>.x{{color:red}}</style><script>var hidden = 'do not read';</script></head>"
             f"<body><nav>menu</nav><main><h1>Example</h1><p>{LONG_TEXT}</p>"
             "<table><tr><td>Region</td><td>UAE North</td></tr></table>"
             "<p>It’s “available” – generally.</p></main></body></html>")


LINK_HTML = ('<html><body><a href="/en-us/azure/other/page#top">Other</a> <a href="https://learn.microsoft.com/en-us/x/y?view=z">Y</a> '
             '<a href="mailto:a@example.org">m</a> <a href="javascript:void(0)">j</a> <a href="#frag">f</a> '
             '<a href="http://insecure.example.org/p">h</a> <a href="/en-us/azure/other/page">dup</a>'
             + "<p>" + "filler text " * 80 + "</p></body></html>")


class FakeNet:
    """An opener: maps a URL to (status, content type, body, final URL); counts calls."""

    def __init__(self, pages=None, error=None):
        self.pages = pages or {}
        self.error = error
        self.calls = []

    def __call__(self, url, timeout):
        self.calls.append(url)
        if self.error:
            raise self.error
        status, ctype, body, final = self.pages[url] if len(self.pages[url]) == 4 else (*self.pages[url], url)
        return status, ctype, body if isinstance(body, bytes) else body.encode("utf-8"), final


def good_net():
    return FakeNet({URL: (200, "text/html; charset=utf-8", PAGE_HTML)})


class TextTests(unittest.TestCase):
    def test_html_to_text_drops_scripts_styles_and_keeps_tables(self):
        text = research.html_to_text(PAGE_HTML)
        self.assertNotIn("do not read", text)
        self.assertNotIn("color:red", text)
        self.assertIn("Region UAE", text)
        self.assertIn("Azure Example Service stores customer data", text)

    def test_normalise_collapses_space_quotes_and_dashes(self):
        self.assertEqual(research.normalise("It’s  “fine” –\n ok now"), 'It\'s "fine" - ok now')

    def test_normalise_removes_zero_width_characters(self):
        self.assertEqual(research.normalise("UAE​ North"), "UAE North")

    def test_find_excerpt_matches_after_normalisation(self):
        page = research.normalise(research.html_to_text(PAGE_HTML))
        self.assertTrue(research.find_excerpt(page, "It's \"available\" - generally."))
        self.assertTrue(research.find_excerpt(page, "Region   UAE North"))

    def test_find_excerpt_is_case_sensitive_and_exact(self):
        page = research.normalise("Data is stored in UAE North only.")
        self.assertFalse(research.find_excerpt(page, "data is stored in uae north only."))
        self.assertFalse(research.find_excerpt(page, "Data is stored in UAE North and elsewhere."))

    def test_excerpt_shorter_than_five_words_proves_nothing(self):
        self.assertEqual(research.excerpt_problem("Preview"), "the excerpt has 1 words; at least 5 are needed to prove anything")
        self.assertIsNone(research.excerpt_problem("one two three four five"))
        self.assertIsNone(research.excerpt_problem(" ".join(["w"] * 25)))
        self.assertEqual(research.excerpt_problem(" ".join(["w"] * 26)), "the excerpt has 26 words; the register allows at most 25")

    def test_page_warning(self):
        self.assertIn("very short", research.page_warning("<html>hi</html>", "hi", "text/html"))
        js = "<html><noscript>Please enable JavaScript to view this page</noscript></html>"
        self.assertIn("script-rendered", research.page_warning(js, "Please enable JavaScript to view this page " * 3, "text/html"))
        self.assertIn("PDF", research.page_warning("", "", "application/pdf"))
        self.assertEqual(research.page_warning(PAGE_HTML, research.html_to_text(PAGE_HTML), "text/html"), "")


class LinkTests(unittest.TestCase):
    def test_links_are_absolute_https_without_fragments_and_unique(self):
        links = research.extract_links(LINK_HTML, "https://learn.microsoft.com/en-us/azure/start")
        self.assertEqual(links, ["https://learn.microsoft.com/en-us/azure/other/page", "https://learn.microsoft.com/en-us/x/y?view=z"])


class FetchTests(TreeCase):
    def setUp(self):
        super().setUp()
        self.cache = self.tmp / "cache"

    def test_fetch_returns_page_text_and_caches_it(self):
        net = good_net()
        page = research.fetch_page(URL, self.cache, TODAY, opener=net)
        self.assertEqual(page.status, 200)
        self.assertEqual(page.fetched, TODAY)
        self.assertIn("stores customer data", page.text)
        again = research.fetch_page(URL, self.cache, TODAY, opener=net)
        self.assertEqual(again.text, page.text)
        self.assertEqual(len(net.calls), 1, "the second read of the same URL on the same day comes from the cache")

    def test_refresh_bypasses_the_cache(self):
        net = good_net()
        research.fetch_page(URL, self.cache, TODAY, opener=net)
        research.fetch_page(URL, self.cache, TODAY, opener=net, refresh=True)
        self.assertEqual(len(net.calls), 2)

    def test_page_keeps_its_links(self):
        net = FakeNet({URL: (200, "text/html", LINK_HTML)})
        page = research.fetch_page(URL, self.cache, TODAY, opener=net)
        self.assertIn("https://learn.microsoft.com/en-us/x/y?view=z", page.links)
        again = research.fetch_page(URL, self.cache, TODAY, opener=net)
        self.assertEqual(again.links, page.links)

    def test_cache_is_per_day(self):
        net = good_net()
        research.fetch_page(URL, self.cache, TODAY, opener=net)
        research.fetch_page(URL, self.cache, "2026-12-10", opener=net)
        self.assertEqual(len(net.calls), 2)

    def test_http_error_gives_empty_text_and_a_warning(self):
        net = FakeNet({URL: (404, "text/html", "<html>gone</html>")})
        page = research.fetch_page(URL, self.cache, TODAY, opener=net)
        self.assertEqual((page.status, page.text), (404, ""))
        self.assertIn("HTTP 404", page.warning)

    def test_network_failure_is_a_fetch_error_naming_the_host_only(self):
        net = FakeNet(error=OSError("getaddrinfo failed"))
        with self.assertRaises(research.FetchError) as cm:
            research.fetch_page(URL, self.cache, TODAY, opener=net)
        self.assertIn("learn.microsoft.com", str(cm.exception))
        self.assertIn("getaddrinfo failed", str(cm.exception))

    def test_only_https_urls_are_fetched(self):
        net = good_net()
        with self.assertRaises(research.FetchError):
            research.fetch_page("http://learn.microsoft.com/x", self.cache, TODAY, opener=net)
        self.assertEqual(net.calls, [])

    def test_a_redirect_to_http_is_refused(self):
        net = FakeNet({URL: (200, "text/html", PAGE_HTML, "http://elsewhere.example/page")})
        with self.assertRaises(research.FetchError):
            research.fetch_page(URL, self.cache, TODAY, opener=net)

    def test_pdf_is_recorded_without_text(self):
        net = FakeNet({URL: (200, "application/pdf", b"%PDF-1.7 binary")})
        page = research.fetch_page(URL, self.cache, TODAY, opener=net)
        self.assertEqual(page.text, "")
        self.assertIn("PDF", page.warning)

    def test_oversized_response_is_refused(self):
        net = FakeNet({URL: (200, "text/html", b"x" * (research.MAX_BYTES + 1))})
        with self.assertRaises(research.FetchError):
            research.fetch_page(URL, self.cache, TODAY, opener=net)


def record(local_id="r1", **over):
    rec = {
        "local_id": local_id, "area": "AZ", "kind": "capability",
        "subject": {"name": "Azure Example Service", "type": "service"},
        "claim": "Azure Example Service stores customer data at rest in the selected region.",
        "value": "Stored in the selected region",
        "source": {"type": "microsoft", "url": URL, "publisher": "Microsoft"},
        "accessed": TODAY,
        "excerpt": "Azure Example Service stores customer data at rest in the region that you select",
        "status": "unverified", "volatility": "semi-stable", "recheck_by": "2027-06-07",
    }
    rec.update(over)
    return rec


class VerifyTests(TreeCase):
    def setUp(self):
        super().setUp()
        self.cache = self.tmp / "cache"

    def test_a_found_excerpt_is_recorded_with_the_fetch_date(self):
        out = research.verify_records([record()], self.cache, TODAY, opener=good_net())
        self.assertEqual(out[0]["check"], {"excerpt_found": True, "fetched": TODAY})

    def test_a_missing_excerpt_is_recorded_with_a_reason(self):
        out = research.verify_records([record(excerpt="This sentence is not on the page at all, honestly")], self.cache, TODAY, opener=good_net())
        self.assertFalse(out[0]["check"]["excerpt_found"])
        self.assertIn("not found", out[0]["check"]["reason"])

    def test_http_error_page_cannot_verify(self):
        net = FakeNet({URL: (404, "text/html", "<html>gone</html>")})
        out = research.verify_records([record()], self.cache, TODAY, opener=net)
        self.assertFalse(out[0]["check"]["excerpt_found"])
        self.assertIn("HTTP 404", out[0]["check"]["reason"])

    def test_unreachable_page_is_recorded_not_raised(self):
        out = research.verify_records([record()], self.cache, TODAY, opener=FakeNet(error=OSError("timed out")))
        self.assertFalse(out[0]["check"]["excerpt_found"])
        self.assertIn("timed out", out[0]["check"]["reason"])

    def test_one_fetch_serves_every_excerpt_on_a_page(self):
        net = good_net()
        research.verify_records([record("a"), record("b", excerpt="It is available in UAE North.")], self.cache, TODAY, opener=net)
        self.assertEqual(len(net.calls), 1)

    def test_a_short_excerpt_is_not_accepted_even_if_present(self):
        out = research.verify_records([record(excerpt="UAE North")], self.cache, TODAY, opener=good_net())
        self.assertFalse(out[0]["check"]["excerpt_found"])
        self.assertIn("at least 5", out[0]["check"]["reason"])

    def test_an_excerpt_over_25_words_is_not_accepted_even_if_present(self):
        long = " ".join(LONG_TEXT.split()[:26])
        out = research.verify_records([record(excerpt=long)], self.cache, TODAY, opener=good_net())
        self.assertFalse(out[0]["check"]["excerpt_found"])
        self.assertIn("at most 25", out[0]["check"]["reason"])

    def test_input_records_are_not_modified(self):
        rec = record()
        research.verify_records([rec], self.cache, TODAY, opener=good_net())
        self.assertNotIn("check", rec)


def country(**facets):
    """A full country block: every facet unknown unless given."""
    block = {"regions_available": "unknown", "cross_border_exceptions": [], "controlling_setting": "none"}
    for name in ("stored", "processed", "logged", "backup-or-dr", "support-access"):
        block[name] = facets.get(name, {"value": "unknown", "note": "Open question: not established."})
    return block


def checked(local_id="r1", found=True, **over):
    rec = record(local_id, **over)
    rec["check"] = {"excerpt_found": found, "fetched": TODAY} if found else {"excerpt_found": False, "fetched": TODAY, "reason": "excerpt not found in the page text"}
    return rec


class SupportSheetTests(unittest.TestCase):
    def test_sheet_lists_only_claim_and_excerpt_for_found_excerpts(self):
        sheet = research.support_sheet([checked("a"), checked("b", found=False)])
        self.assertIn("a |", sheet)
        self.assertNotIn("b |", sheet)
        self.assertIn("stores customer data at rest in the selected region", sheet)
        self.assertNotIn("learn.microsoft.com", sheet, "the checker judges the excerpt, not the source")


class ConfirmTests(TreeCase):
    """facts/az.yml holds F-AZ-010 (excerpt on the page) and F-AZ-011 (excerpt not on the page), both unverified after a support check that said no."""

    def setUp(self):
        super().setUp()
        self.cache = self.tmp / "cache"
        for local, fid, excerpt in (("a", "F-AZ-010", record()["excerpt"]), ("b", "F-AZ-011", "This sentence is not on the page at all, honestly")):
            rec = record(local, excerpt=excerpt, claim=f"Claim {local}.")
            rec.pop("local_id")
            rec.pop("area")
            rec.update({"id": fid, "status": "unverified", "note": "Reviewer remark. Not verified: the support check says does-not-support.",
                        "accessed": "2026-12-01", "recheck_by": "2027-05-30"})
            self._add(rec)

    def _add(self, rec):
        path = self.src / "facts" / "az.yml"
        records = yaml.safe_load(path.read_text(encoding="utf-8")) or []
        records.append(rec)
        path.write_text(yaml.safe_dump(records, sort_keys=False, allow_unicode=True, width=10000), encoding="utf-8", newline="\n")

    def facts(self):
        return {f["id"]: f for f in yaml.safe_load((self.src / "facts" / "az.yml").read_text(encoding="utf-8"))}

    def confirm(self, support):
        return research.confirm_facts(self.src, support, self.cache, TODAY, good_net())

    def test_a_supported_fact_whose_excerpt_is_still_on_the_page_becomes_verified(self):
        result = self.confirm({"F-AZ-010": verdict()})
        fact = self.facts()["F-AZ-010"]
        self.assertEqual(result.confirmed, ["F-AZ-010"])
        self.assertEqual((fact["status"], fact["accessed"]), ("verified", TODAY))
        self.assertEqual(fact["recheck_by"], "2027-06-07")                    # accessed plus 180 days (semi-stable)
        # the automatic sentence is replaced by the trace of the second check (F-021); other text is kept
        self.assertEqual(fact["note"], f"Reviewer remark. Verified on a second check on {TODAY} (support verdict by support-check-agent).")

    def test_the_automatic_note_is_replaced_by_the_trace_when_it_was_the_only_text(self):
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace("Reviewer remark. ", ""))
        self.confirm({"F-AZ-010": verdict()})
        self.assertEqual(self.facts()["F-AZ-010"]["note"], f"Verified on a second check on {TODAY} (support verdict by support-check-agent).")

    def test_a_bare_verdict_is_refused_with_a_one_line_reason_and_changes_nothing(self):
        # OD24 item 5c: every support entry is {verdict, reviewer}; a bare verdict string is a usage error.
        before = self.read(self.src, "facts/az.yml")
        for bare in ("supports", "does-not-support", "unclear"):
            with self.subTest(entry=bare):
                with self.assertRaises(research.MergeError) as cm:
                    self.confirm({"F-AZ-010": bare})
                self.assertIn("F-AZ-010", str(cm.exception))
                self.assertIn("reviewer", str(cm.exception))
                self.assertEqual(len(str(cm.exception).splitlines()), 1)
        self.assertEqual(self.read(self.src, "facts/az.yml"), before)

    def test_the_trace_names_the_reviewer_when_the_verdict_gives_one(self):
        result = self.confirm({"F-AZ-010": {"verdict": "supports", "reviewer": "support-check-agent"}})
        self.assertEqual(result.confirmed, ["F-AZ-010"])
        self.assertEqual(self.facts()["F-AZ-010"]["note"],
                         f"Reviewer remark. Verified on a second check on {TODAY} (support verdict by support-check-agent).")

    def test_a_verdict_entry_with_a_missing_or_unknown_field_is_refused_before_anything_changes(self):
        before = self.read(self.src, "facts/az.yml")
        for bad in ({"verdict": "supports"}, {"verdict": "supports", "reviewer": ""}, {"reviewer": "x"},
                    {"verdict": "supports", "reviewer": "x", "when": "today"}, {"verdict": "maybe", "reviewer": "x"}, ["supports"]):
            with self.subTest(entry=bad):
                with self.assertRaises(research.MergeError):
                    self.confirm({"F-AZ-010": bad})
        self.assertEqual(self.read(self.src, "facts/az.yml"), before)

    def test_the_excerpt_length_rule_is_applied_again(self):
        # F-021: confirm_facts re-applies the 5 to 25 word rule; an excerpt outside it proves nothing even when it is on the page.
        # (An excerpt over 25 words already fails the fact schema, so the register cannot hold one.)
        for excerpt, why in (("in UAE North", "at least 5"),):
            with self.subTest(excerpt=excerpt):
                self.setUp()
                self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace(record()["excerpt"], excerpt))
                result = self.confirm({"F-AZ-010": verdict()})
                self.assertEqual(result.confirmed, [])
                self.assertIn(why, result.skipped["F-AZ-010"])
                self.assertEqual(self.facts()["F-AZ-010"]["status"], "unverified")

    def test_a_register_that_fails_its_checks_after_the_change_is_restored(self):
        # F-021 missing test: rollback after a failed post-write register check.
        self.put("facts/pp.yml", "- id: F-PP-001\n  kind: not-a-kind\n")
        before = self.read(self.src, "facts/az.yml")
        with self.assertRaises(research.MergeError) as cm:
            self.confirm({"F-AZ-010": verdict()})
        self.assertIn("fails its own checks", str(cm.exception))
        self.assertEqual(self.read(self.src, "facts/az.yml"), before)

    def test_other_verdicts_leave_the_fact_alone(self):
        result = self.confirm({"F-AZ-010": verdict("unclear")})
        self.assertEqual(result.confirmed, [])
        self.assertIn("unclear", result.skipped["F-AZ-010"])
        self.assertEqual(self.facts()["F-AZ-010"]["status"], "unverified")

    def test_an_excerpt_that_is_no_longer_on_the_page_stays_unverified(self):
        result = self.confirm({"F-AZ-011": verdict()})
        self.assertEqual(result.skipped["F-AZ-011"], "the excerpt was not found on the page today")
        self.assertEqual(self.facts()["F-AZ-011"]["status"], "unverified")

    def test_an_already_verified_fact_is_not_touched(self):
        self.confirm({"F-AZ-010": verdict()})
        result = self.confirm({"F-AZ-010": verdict()})
        self.assertEqual(result.confirmed, [])
        self.assertIn("status is verified", result.skipped["F-AZ-010"])

    def test_an_unknown_fact_or_verdict_is_refused_before_anything_changes(self):
        before = self.read(self.src, "facts/az.yml")
        with self.assertRaises(research.MergeError):
            self.confirm({"F-AZ-010": verdict(), "F-AZ-099": verdict()})
        with self.assertRaises(research.MergeError):
            self.confirm({"F-AZ-010": "yes"})
        self.assertEqual(self.read(self.src, "facts/az.yml"), before)

    def test_the_command_prints_each_result(self):
        support = self.tmp / "s.yml"
        support.write_text("F-AZ-010: {verdict: supports, reviewer: support-check-agent}\nF-AZ-011: {verdict: supports, reviewer: support-check-agent}\n", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = cli.main(["confirm-facts", str(support), "--root", str(self.src), "--today", TODAY, "--cache", str(self.cache)], opener=good_net())
        self.assertEqual(rc, 0)
        self.assertIn("F-AZ-010 verified", out.getvalue())
        self.assertIn("F-AZ-011 left as it was", out.getvalue())
        self.assertIn("confirmed 1 of 2 facts", out.getvalue())


class SupportSheetContextTests(TreeCase):
    def setUp(self):
        super().setUp()
        self.cache = self.tmp / "cache"

    def test_context_shows_the_page_text_around_the_excerpt_with_the_excerpt_marked(self):
        rec = checked("a", excerpt="It is available in UAE North.", source={"type": "microsoft", "url": URL, "publisher": "Microsoft"})
        sheet = research.support_sheet([rec], context=60, cache_dir=self.cache, today=TODAY, opener=good_net())
        claim, excerpt, context = sheet.strip().split(" | ")[1:]
        self.assertIn("[[It is available in UAE North.]]", context)
        self.assertTrue(context.index("[[") > 0, "text before the excerpt is included")
        per_place = 60 + 60 + len("[[It is available in UAE North.]]") + len("(1 of 6) ")
        self.assertLessEqual(len(context), context.count("[[") * per_place)     # each place shows `width` characters either side

    def test_the_page_is_fetched_once_for_many_records(self):
        net = good_net()
        recs = [checked("a", excerpt="It is available in UAE North.", source={"type": "microsoft", "url": URL, "publisher": "Microsoft"}),
                checked("b", excerpt="It is available in UAE North.", source={"type": "microsoft", "url": URL, "publisher": "Microsoft"})]
        research.support_sheet(recs, context=40, cache_dir=self.cache, today=TODAY, opener=net)
        self.assertEqual(len(net.calls), 1)

    def test_an_unreachable_page_gives_an_empty_context_not_a_failure(self):
        rec = checked("a", source={"type": "microsoft", "url": URL, "publisher": "Microsoft"})
        sheet = research.support_sheet([rec], context=40, cache_dir=self.cache, today=TODAY, opener=FakeNet(error=OSError("down")))
        self.assertTrue(sheet.rstrip("\n").endswith(" | "))

    def test_every_occurrence_of_the_excerpt_is_shown_with_its_own_context(self):
        # F-021: an excerpt found two or more times on its page is shown at each place, numbered, so the checker sees every reading.
        rec = checked("a", excerpt="It is available in UAE North.", source={"type": "microsoft", "url": URL, "publisher": "Microsoft"})
        context = research.support_sheet([rec], context=20, cache_dir=self.cache, today=TODAY, opener=good_net()).strip().split(" | ")[3]
        self.assertEqual(context.count("[[It is available in UAE North.]]"), 6)       # LONG_TEXT repeats it six times
        self.assertTrue(context.startswith("(1 of 6) "), context)
        self.assertIn(" (6 of 6) ", context)

    def test_a_single_occurrence_is_not_numbered(self):
        rec = checked("a", excerpt="It’s “available” – generally.", source={"type": "microsoft", "url": URL, "publisher": "Microsoft"})
        context = research.support_sheet([rec], context=20, cache_dir=self.cache, today=TODAY, opener=good_net()).strip().split(" | ")[3]
        self.assertEqual(context.count("[["), 1)
        self.assertNotIn("(1 of", context)

    def test_without_context_the_sheet_has_three_columns(self):
        self.assertEqual(len(research.support_sheet([checked("a")]).strip().split(" | ")), 3)


class MergeTests(TreeCase):
    def merge(self, records, support=None, today=TODAY):
        return research.merge_records(self.src, records, support or {}, today)

    def az(self):
        return yaml.safe_load((self.src / "facts" / "az.yml").read_text(encoding="utf-8"))

    def test_verified_needs_the_excerpt_found_and_a_supports_verdict(self):
        res = self.merge([checked("a")], {"a": verdict()})
        fact = self.az()[-1]
        self.assertEqual(fact["id"], res.ids["a"])
        self.assertEqual(fact["status"], "verified")
        self.assertEqual(fact["accessed"], TODAY)

    def test_no_support_verdict_leaves_the_fact_unverified_with_a_note(self):
        self.merge([checked("a")])
        fact = self.az()[-1]
        self.assertEqual(fact["status"], "unverified")
        self.assertIn("support check", fact["note"])

    def test_a_does_not_support_verdict_leaves_it_unverified(self):
        self.merge([checked("a")], {"a": verdict("does-not-support")})
        self.assertEqual(self.az()[-1]["status"], "unverified")

    def test_an_excerpt_not_found_leaves_it_unverified_with_the_reason(self):
        self.merge([checked("a", found=False)], {"a": verdict()})
        fact = self.az()[-1]
        self.assertEqual(fact["status"], "unverified")
        self.assertIn("excerpt not found", fact["note"])

    def test_a_record_without_a_check_is_unverified(self):
        self.merge([record("a")], {"a": verdict()})
        self.assertEqual(self.az()[-1]["status"], "unverified")

    def test_assumption_is_kept_and_needs_a_note(self):
        self.merge([record("a", status="assumption", note="Assumed from the pricing page layout.")])
        self.assertEqual(self.az()[-1]["status"], "assumption")
        with self.assertRaises(research.MergeError):
            self.merge([record("b", status="assumption")])

    def test_ids_continue_after_the_highest_in_every_fact_file(self):
        self.put("facts/examples/F-AZ-009-x.yml", "\n".join([
            "id: F-AZ-009", "kind: capability", "illustrative: true", "subject: {name: Teaching example, type: service}",
            "claim: Teaching example claim.", "value: v", "source: {type: microsoft, url: 'https://learn.microsoft.com/x', publisher: Microsoft}",
            "accessed: 2026-12-08", "excerpt: Teaching example excerpt with enough words in it.", "status: unverified",
            "volatility: stable", "recheck_by: 2027-12-08", ""]))
        res = self.merge([checked("a"), checked("b", claim="A second claim about the same service.")], {"a": verdict(), "b": verdict()})
        self.assertEqual(res.ids, {"a": "F-AZ-010", "b": "F-AZ-011"})

    def test_a_new_area_file_is_created(self):
        res = self.merge([checked("a", area="PP")], {"a": verdict()})
        self.assertEqual(res.ids["a"], "F-PP-001")
        self.assertTrue((self.src / "facts" / "pp.yml").is_file())

    def test_recheck_by_is_the_accessed_date_plus_the_volatility_period(self):
        self.merge([checked("a", volatility="residency", recheck_by="2030-01-01")], {"a": verdict()})
        self.assertEqual(self.az()[-1]["recheck_by"], "2027-02-07")

    def test_batch_local_see_fact_links_are_rewritten(self):
        res_rec = checked("a", kind="residency", volatility="residency")
        res_rec["residency"] = {"configuration": "one region", "uae": country(logged={"value": "in-country", "see_fact": "local:b", "note": "x"}),
                                "ksa": country(), "evidence": {"confidence": "low", "note": "n"}}
        other = checked("b", claim="Logs are kept in the workspace region.")
        res = self.merge([res_rec, other], {"a": verdict(), "b": verdict()})
        links = [f for f in self.az() if f["id"] == res.ids["a"]][0]["residency"]["uae"]["logged"]["see_fact"]
        self.assertEqual(links, res.ids["b"])

    def test_a_link_to_an_unknown_local_id_is_refused_and_nothing_is_written(self):
        before = (self.src / "facts" / "az.yml").read_text(encoding="utf-8")
        bad = checked("a", kind="residency", volatility="residency")
        bad["residency"] = {"configuration": "c", "uae": country(logged={"value": "unknown", "see_fact": "local:zzz", "note": "q"}),
                            "ksa": country(), "evidence": {"confidence": "low", "note": "n"}}
        with self.assertRaises(research.MergeError) as cm:
            self.merge([bad])
        self.assertIn("zzz", str(cm.exception))
        self.assertEqual((self.src / "facts" / "az.yml").read_text(encoding="utf-8"), before)

    def test_duplicate_subject_and_claim_is_refused(self):
        self.merge([checked("a")], {"a": verdict()})
        with self.assertRaises(research.MergeError) as cm:
            self.merge([checked("b")], {"b": verdict()})
        self.assertIn("already", str(cm.exception))

    def test_duplicate_inside_the_batch_is_refused(self):
        with self.assertRaises(research.MergeError):
            self.merge([checked("a"), checked("b")], {"a": verdict(), "b": verdict()})

    def test_duplicate_local_ids_are_refused(self):
        with self.assertRaises(research.MergeError):
            self.merge([checked("a"), checked("a", claim="Another claim.")])

    def test_unknown_area_is_refused(self):
        with self.assertRaises(research.MergeError):
            self.merge([checked("a", area="XX")])

    def test_illustrative_records_are_refused(self):
        with self.assertRaises(research.MergeError):
            self.merge([checked("a", illustrative=True)])

    def test_unknown_support_verdict_is_refused(self):
        with self.assertRaises(research.MergeError):
            self.merge([checked("a")], {"a": verdict("maybe")})

    def test_a_record_that_fails_the_schema_rolls_everything_back(self):
        before = (self.src / "facts" / "az.yml").read_text(encoding="utf-8")
        with self.assertRaises(research.MergeError) as cm:
            self.merge([checked("a"), checked("b", claim="Second claim.", kind="not-a-kind")], {"a": verdict(), "b": verdict()})
        self.assertIn("schema", str(cm.exception))
        self.assertEqual((self.src / "facts" / "az.yml").read_text(encoding="utf-8"), before)

    def test_a_check_block_that_is_not_a_plain_true_does_not_verify(self):
        # F-021: merge does not trust the batch's check block: only excerpt_found: true with a fetch date not after today counts.
        for name, check in (("string", {"excerpt_found": "no", "fetched": TODAY}), ("number", {"excerpt_found": 1, "fetched": TODAY}),
                            ("no date", {"excerpt_found": True}), ("bad date", {"excerpt_found": True, "fetched": "yesterday"}),
                            ("future date", {"excerpt_found": True, "fetched": "2026-12-10"})):
            with self.subTest(case=name):
                self.setUp()
                rec = record("a")
                rec["check"] = check
                self.merge([rec], {"a": verdict()})
                fact = self.az()[-1]
                self.assertEqual(fact["status"], "unverified")
                self.assertIn("Not verified: the batch check block is not valid", fact["note"])

    def test_the_excerpt_length_rule_is_applied_again_at_merge(self):
        self.merge([checked("a", excerpt="in UAE North")], {"a": verdict()})
        fact = self.az()[-1]
        self.assertEqual(fact["status"], "unverified")
        self.assertIn("at least 5", fact["note"])

    def test_with_recheck_the_page_is_read_again_and_the_batch_check_is_ignored(self):
        cache = self.tmp / "cache"
        missing = "This sentence is not on the page at all, honestly"
        res = research.merge_records(self.src, [checked("a", excerpt=missing), checked("b", found=False, claim="Second claim.")],
                                     {"a": verdict(), "b": verdict()}, TODAY, recheck=True, cache_dir=cache, opener=good_net())
        facts = {f["id"]: f for f in self.az()}
        self.assertEqual(facts[res.ids["a"]]["status"], "unverified")      # the batch said found; the page says otherwise
        self.assertIn("excerpt not found in the page text", facts[res.ids["a"]]["note"])
        self.assertEqual(facts[res.ids["b"]]["status"], "verified")        # the batch said not found; the page has it today
        self.assertEqual(res.verified, 1)

    def test_a_bare_verdict_is_refused_by_merge_and_nothing_is_written(self):
        before = (self.src / "facts" / "az.yml").read_text(encoding="utf-8")
        with self.assertRaises(research.MergeError) as cm:
            self.merge([checked("a")], {"a": "supports"})
        self.assertIn("reviewer", str(cm.exception))
        self.assertEqual((self.src / "facts" / "az.yml").read_text(encoding="utf-8"), before)

    def test_a_verdict_with_a_reviewer_is_accepted_and_an_incomplete_one_refused(self):
        self.merge([checked("a")], {"a": {"verdict": "supports", "reviewer": "support-check-agent"}})
        self.assertEqual(self.az()[-1]["status"], "verified")
        before = (self.src / "facts" / "az.yml").read_text(encoding="utf-8")
        with self.assertRaises(research.MergeError):
            self.merge([checked("b", claim="Second claim.")], {"b": {"verdict": "supports"}})
        self.assertEqual((self.src / "facts" / "az.yml").read_text(encoding="utf-8"), before)

    def test_a_failure_rolls_back_two_existing_area_files(self):
        # F-021 missing test: merge rollback across two area files.
        self.put("facts/pp.yml", "[]\n")
        before = {n: (self.src / "facts" / n).read_text(encoding="utf-8") for n in ("az.yml", "pp.yml")}
        with self.assertRaises(research.MergeError):
            self.merge([checked("a"), checked("b", area="PP", claim="Second claim.", kind="not-a-kind")], {"a": verdict(), "b": verdict()})
        self.assertEqual({n: (self.src / "facts" / n).read_text(encoding="utf-8") for n in before}, before)

    def test_a_failure_removes_an_area_file_the_merge_created(self):
        # F-021 missing test: merge rollback of a newly created file.
        before = (self.src / "facts" / "az.yml").read_text(encoding="utf-8")
        with self.assertRaises(research.MergeError):
            self.merge([checked("a"), checked("b", area="PP", claim="Second claim.", kind="not-a-kind")], {"a": verdict(), "b": verdict()})
        self.assertFalse((self.src / "facts" / "pp.yml").exists())
        self.assertEqual((self.src / "facts" / "az.yml").read_text(encoding="utf-8"), before)

    def test_the_register_still_passes_the_linter_check_after_a_merge(self):
        from tools.library.factcheck import register_findings
        self.merge([checked("a")], {"a": verdict()})
        findings, _ = register_findings(self.src, "L18")
        self.assertEqual(findings, [])


class CliTests(TreeCase):
    def run_cli(self, *argv, net=None):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            rc = cli.main([*argv], opener=net or good_net())
        return rc, out.getvalue(), err.getvalue()

    def write_batch(self, name, records):
        path = self.tmp / name
        path.write_text(yaml.safe_dump(records, sort_keys=False, allow_unicode=True), encoding="utf-8")
        return path

    def test_fetch_prints_status_length_and_warning(self):
        rc, out, _ = self.run_cli("fetch", URL, "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 0)
        self.assertIn("200", out)
        self.assertIn("characters", out)

    def test_fetch_text_prints_the_page_text(self):
        rc, out, _ = self.run_cli("fetch", URL, "--text", "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 0)
        self.assertIn("stores customer data at rest", out)

    def test_fetch_find_prints_matches_with_context(self):
        rc, out, _ = self.run_cli("fetch", URL, "--find", "UAE.North", "--context", "20", "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 0)
        self.assertIn("UAE North", out)
        self.assertLess(len(out), 600, "matches show their surroundings, not the whole page")

    def test_fetch_find_with_no_match_says_so_and_exits_zero(self):
        rc, out, _ = self.run_cli("fetch", URL, "--find", "no-such-phrase-xyz", "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 0)
        self.assertIn("no match", out)

    def test_fetch_find_rejects_a_bad_pattern(self):
        rc, _, err = self.run_cli("fetch", URL, "--find", "(unclosed", "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 2)
        self.assertIn("--find", err)

    def test_fetch_links_prints_one_url_per_line(self):
        net = FakeNet({URL: (200, "text/html", LINK_HTML)})
        rc, out, _ = self.run_cli("fetch", URL, "--links", "--root", str(self.src), "--today", TODAY, net=net)
        self.assertEqual(rc, 0)
        self.assertIn("https://learn.microsoft.com/en-us/x/y?view=z", out.splitlines())

    def test_fetch_failure_is_one_line_and_exit_two(self):
        rc, _, err = self.run_cli("fetch", URL, "--root", str(self.src), "--today", TODAY, net=FakeNet(error=OSError("timed out")))
        self.assertEqual(rc, 2)
        self.assertEqual(len(err.strip().splitlines()), 1)

    def test_verify_excerpts_writes_checks_into_the_batch_and_exits_one_on_a_failure(self):
        batch = self.write_batch("b.yml", [record("a"), record("b", claim="Other.", excerpt="This sentence is not on the page at all, honestly")])
        rc, out, _ = self.run_cli("verify-excerpts", str(batch), "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 1)
        data = yaml.safe_load(batch.read_text(encoding="utf-8"))
        self.assertTrue(data[0]["check"]["excerpt_found"])
        self.assertFalse(data[1]["check"]["excerpt_found"])
        self.assertIn("1 of 2", out)

    def test_support_sheet_prints_local_id_claim_and_excerpt(self):
        batch = self.write_batch("b.yml", [checked("a")])
        rc, out, _ = self.run_cli("support-sheet", str(batch), "--root", str(self.src))
        self.assertEqual(rc, 0)
        self.assertIn("a |", out)

    def test_output_is_utf8_even_when_the_console_code_page_cannot_hold_the_text(self):
        batch = self.write_batch("b.yml", [checked("a", claim="Status ✅ is shown as a tick.")])
        raw = io.BytesIO()
        console = io.TextIOWrapper(raw, encoding="cp1252", newline="")
        with contextlib.redirect_stdout(console):
            rc = cli.main(["support-sheet", str(batch), "--root", str(self.src)])
        console.flush()
        self.assertEqual(rc, 0)
        self.assertIn("✅".encode("utf-8"), raw.getvalue())

    def test_merge_facts_reports_the_ids_and_writes_the_register(self):
        batch = self.write_batch("b.yml", [checked("a")])
        support = self.tmp / "s.yml"
        support.write_text("a: {verdict: supports, reviewer: support-check-agent}\n", encoding="utf-8")
        rc, out, _ = self.run_cli("merge-facts", str(batch), "--support", str(support), "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 0)
        self.assertIn("a -> F-AZ-", out)
        self.assertIn("verified", (self.src / "facts" / "az.yml").read_text(encoding="utf-8"))

    def test_a_support_file_with_a_bare_verdict_is_exit_two_with_a_one_line_reason(self):
        batch = self.write_batch("b.yml", [checked("a")])
        support = self.tmp / "s.yml"
        support.write_text("a: supports\n", encoding="utf-8")
        before = (self.src / "facts" / "az.yml").read_text(encoding="utf-8")
        rc, _, err = self.run_cli("merge-facts", str(batch), "--support", str(support), "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 2)
        self.assertEqual(len(err.strip().splitlines()), 1)
        self.assertIn("reviewer", err)
        self.assertEqual((self.src / "facts" / "az.yml").read_text(encoding="utf-8"), before)
        support.write_text("F-AZ-010: supports\n", encoding="utf-8")
        rc, _, err = self.run_cli("confirm-facts", str(support), "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 2)
        self.assertIn("reviewer", err)

    def test_merge_facts_refusal_is_one_line_and_exit_two(self):
        batch = self.write_batch("b.yml", [checked("a", area="XX")])
        rc, _, err = self.run_cli("merge-facts", str(batch), "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 2)
        self.assertEqual(len(err.strip().splitlines()), 1)

    def test_a_batch_that_is_not_a_list_of_mappings_is_refused(self):
        path = self.tmp / "bad.yml"
        path.write_text("just: a mapping\n", encoding="utf-8")
        rc, _, err = self.run_cli("verify-excerpts", str(path), "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 2)
        self.assertIn("list", err)

    def test_the_cache_folder_is_under_the_evidence_folder_by_default(self):
        self.run_cli("fetch", URL, "--root", str(self.src), "--today", TODAY)
        self.assertTrue(any((self.src / "docs" / "evidence-local" / "cache").rglob("*.json")))


if __name__ == "__main__":
    unittest.main()
