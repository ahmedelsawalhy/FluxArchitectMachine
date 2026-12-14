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


def verdict(value="supports", reviewer="support-check-agent", rec=None):
    """A support entry. Since OD24 every entry names its reviewer; a bare verdict is refused. Since OD39 item 4a it carries the
    review key of the record as the checker saw it (`rec`); without `rec` it is a legacy entry."""
    entry = {"verdict": value, "reviewer": reviewer}
    if rec is not None:
        entry["reviewed"] = research.review_key(rec)
    return entry


def reviewed(records, **verdicts):
    """A support file for batch records: each record's verdict (default `supports`) keyed to the text the checker saw."""
    return {r["local_id"]: verdict(verdicts.get(r["local_id"], "supports"), rec=r) for r in records}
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

    def test_an_excerpt_must_start_and_end_on_a_word_or_number_boundary(self):
        # Reply 08 finding 8 (triage rank 14): "100 requests" inside "1100 requests" is not the excerpt.
        page = research.normalise("The quota is 1100 requests per user per day, or 2,500.5 GB, and 7 GB more.")
        self.assertFalse(research.find_excerpt(page, "100 requests per user per day"))
        self.assertTrue(research.find_excerpt(page, "quota is 1100 requests per user per day"))
        self.assertFalse(research.find_excerpt(page, "quota is 1100 requests per user per da"))
        self.assertFalse(research.find_excerpt(page, "he quota is 1100 requests per user"))
        self.assertFalse(research.find_excerpt(page, "per day, or 2,500"), "a number that continues (2,500.5) is not this number")
        self.assertTrue(research.find_excerpt(page, "per day, or 2,500.5 GB"))
        self.assertFalse(research.find_excerpt(page, "500.5 GB, and 7 GB"))
        self.assertTrue(research.find_excerpt(page, "and 7 GB more."))

    def test_a_footnote_digit_glued_to_the_next_word_is_no_boundary(self):
        # Opus minor 1 (F-PP-169): the page text reads "Commitments 1Prompts and responses ..." after html_to_text.
        page = research.normalise("Commitments 1Prompts and responses from Microsoft 365 Copilot are not used.")
        self.assertTrue(research.find_excerpt(page, "Prompts and responses from Microsoft 365 Copilot"))
        self.assertTrue(research.find_excerpt(page, "Commitments 1"))
        self.assertFalse(research.find_excerpt(page, "rompts and responses from Microsoft"))

    def test_a_number_does_not_continue_across_punctuation_or_a_dash(self):
        # Astra 12 witnesses.
        page = research.normalise("The limit is now 100.5 requests. Pay 2.5 USD per unit per hour. Use -100 requests per user per day, or 50-100 items.")
        self.assertFalse(research.find_excerpt(page, "The limit is now 100."))
        self.assertFalse(research.find_excerpt(page, ".5 USD per unit per hour"))
        self.assertFalse(research.find_excerpt(page, "100 requests per user per day"))
        self.assertFalse(research.find_excerpt(page, "or 50-100 items."[6:]))       # "100 items." inside a range
        self.assertTrue(research.find_excerpt(page, "Pay 2.5 USD per unit per hour."))

    def test_a_valid_place_after_an_invalid_one_is_found(self):
        page = research.normalise("Up to 1100 requests per user per day. Up to 100 requests per user per day.")
        self.assertTrue(research.find_excerpt(page, "100 requests per user per day"))
        self.assertEqual(len(research.excerpt_places(page, "100 requests per user per day")), 1)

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

    def test_a_gzip_compressed_body_is_decompressed_before_it_is_read(self):
        import gzip
        net = FakeNet({URL: (200, "text/html; charset=utf-8", gzip.compress(PAGE_HTML.encode("utf-8")))})
        page = research.fetch_page(URL, self.cache, TODAY, opener=net)
        self.assertIn("stores customer data", page.text)
        self.assertEqual(page.warning, "")

    def test_a_body_that_looks_like_gzip_but_is_not_gives_no_text_and_a_warning(self):
        net = FakeNet({URL: (200, "text/html; charset=utf-8", b"\x1f\x8b not really gzip " + PAGE_HTML.encode("utf-8"))})
        page = research.fetch_page(URL, self.cache, TODAY, opener=net)
        self.assertEqual(page.status, 200)
        self.assertEqual(page.text, "")
        self.assertIn("could not be decompressed", page.warning)

    def test_a_truncated_gzip_body_gives_no_text_and_a_warning(self):
        import gzip
        whole = gzip.compress(PAGE_HTML.encode("utf-8"))
        net = FakeNet({URL: (200, "text/html; charset=utf-8", whole[: len(whole) // 2])})
        page = research.fetch_page(URL, self.cache, TODAY, opener=net)
        self.assertEqual(page.text, "")
        self.assertIn("could not be decompressed", page.warning)

    def test_an_ordinary_uncompressed_page_still_reads_text_and_links(self):
        net = good_net()
        page = research.fetch_page(URL, self.cache, TODAY, opener=net)
        self.assertIn("stores customer data", page.text)
        self.assertEqual(page.warning, "")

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


def fields(line: str) -> dict:
    """The labelled fields of one support sheet line (`id | label: text | ...`), with the ID under `id`."""
    parts = line.rstrip("\n").split(" | ")
    out = {"id": parts[0]}
    for part in parts[1:]:
        label, _, text = part.partition(": ")
        out[label] = text
    return out


def residency_record(local_id="r1", **facets):
    rec = checked(local_id, kind="residency", volatility="residency", claim="Where Azure Example Service holds customer data.",
                  value="Stored in the selected region")
    rec["residency"] = {"configuration": "One resource in UAE North.", "uae": country(**facets), "ksa": country(),
                        "evidence": {"confidence": "high", "note": "One page."}}
    rec["residency"]["uae"]["regions_available"] = ["UAE North"]
    return rec


class SupportSheetTests(unittest.TestCase):
    """OD39 item 4a: the checker sees what the skill will say (the value and its rendered text) beside the claim and excerpt, and
    each line carries the review key that the support entry records."""

    def test_sheet_lists_only_found_excerpts(self):
        sheet = research.support_sheet([checked("a"), checked("b", found=False)])
        self.assertIn("a |", sheet)
        self.assertNotIn("b |", sheet)
        self.assertNotIn("learn.microsoft.com", sheet, "the checker judges the excerpt, not the source")

    def test_each_line_shows_subject_claim_value_rendered_text_excerpt_and_key(self):
        line = fields(research.support_sheet([checked("a")], today=TODAY))
        self.assertEqual(line["id"], "a")
        self.assertEqual(line["subject"], "Azure Example Service")
        self.assertEqual(line["claim"], "Azure Example Service stores customer data at rest in the selected region.")
        self.assertEqual(line["value"], "Stored in the selected region")
        self.assertEqual(line["renders as"], f"Stored in the selected region [a, checked {TODAY}]")
        self.assertEqual(line["excerpt"], record()["excerpt"])
        self.assertEqual(line["key"], research.review_key(checked("a")))
        self.assertNotIn("residency", line)
        self.assertNotIn("context", line)

    def test_a_residency_line_shows_every_facet_that_has_a_value_regions_and_exceptions(self):
        rec = residency_record("a", stored={"value": "in-country", "note": "n"},
                               processed={"value": "in-country-with-exceptions", "note": "n", "see_fact": "local:b"})
        rec["residency"]["uae"]["cross_border_exceptions"] = [
            {"facet": "processed", "what": "Replicated data", "destination": "Paired region", "controlling_setting": "Geo-replication"}]
        summary = fields(research.support_sheet([rec]))["residency"]
        self.assertIn("configuration One resource in UAE North.", summary)
        self.assertIn("UAE regions UAE North", summary)
        self.assertIn("UAE stored in-country", summary)
        self.assertIn("UAE processed in-country-with-exceptions (see local:b)", summary)
        self.assertIn("UAE exception processed: Replicated data to Paired region (setting Geo-replication)", summary)
        self.assertNotIn("logged", summary, "unknown facets are not listed")
        self.assertIn("KSA regions unknown", summary)

    def test_the_review_key_follows_every_reviewed_field_and_nothing_else(self):
        base = checked("a")
        key = research.review_key(base)
        self.assertRegex(key, r"^v1:[0-9a-f]{32}$")
        self.assertEqual(research.review_key(checked("other-local-id")), key, "the key is the content, not the batch ID")
        self.assertEqual(research.review_key({**base, "claim": "  " + base["claim"].replace(" ", "\n  ") + " "}), key,
                         "spacing and line breaks are not content")
        self.assertEqual(research.review_key({**base, "check": {"excerpt_found": False}, "note": "x", "accessed": "2026-01-01"}), key)
        for name, change in (("claim", {"claim": "Azure Example Service stores customer data in any region."}),
                             ("value", {"value": "Stored in any region"}), ("excerpt", {"excerpt": "It is available in UAE North."}),
                             ("subject", {"subject": {"name": "Azure Other Service", "type": "service"}}),
                             ("source", {"source": {"type": "microsoft", "url": URL + "-2", "publisher": "Microsoft"}}),
                             ("kind", {"kind": "status"}),
                             ("source type", {"source": {"type": "vendor-documentation", "url": URL, "publisher": "Microsoft"}}),
                             ("publisher", {"source": {"type": "microsoft", "url": URL, "publisher": "Someone else"}}),
                             ("price", {"price": {"amount": 1, "currency": "USD", "unit": "per month, local number", "region": "UAE North", "as_of": TODAY}})):
            with self.subTest(field=name):
                self.assertNotEqual(research.review_key({**base, **change}), key)
        res = residency_record("a", stored={"value": "in-country", "note": "n"})
        changed = residency_record("a", stored={"value": "leaves-the-country", "note": "n"})
        self.assertNotEqual(research.review_key(res), research.review_key(changed), "a residency facet is reviewed text")

    def test_the_key_of_a_fixed_record_is_pinned(self):
        # An independent pin: any change to what the key covers or how it is computed shows here, and makes every stored key stale.
        rec = {"kind": "limit", "subject": {"name": "Pinned Service", "type": "service"}, "claim": "Pinned claim.", "value": "10 per second",
               "excerpt": "The pinned limit is ten per second.", "source": {"type": "microsoft", "url": "https://learn.microsoft.com/p", "publisher": "Microsoft"},
               "status": "verified", "accessed": "2026-01-01", "note": "ignored"}
        self.assertEqual(research.review_key(rec), PINNED_KEY)
        self.assertEqual(research.review_key({**rec, "price": {"amount": 1, "currency": "USD", "unit": "u", "region": "r", "as_of": "2026-01-01"}}),
                         PINNED_PRICE_KEY)

    def test_a_numeric_value_is_shown_and_keyed_as_text(self):
        line = fields(research.support_sheet([checked("a", value=100)]))
        self.assertEqual(line["value"], "100")
        self.assertEqual(research.review_key(checked("a", value=100)), research.review_key(checked("a", value="100")))


PINNED_KEY = "v1:7560ad9a7b3b1877cdaf68c641d072f7"
PINNED_PRICE_KEY = "v1:016320feb415c3f5c4c6bb434da20f16"


class ConfirmTests(TreeCase):
    """facts/az.yml holds F-AZ-010 (excerpt on the page) and F-AZ-011 (excerpt not on the page), both unverified after a support check that was unclear."""

    def setUp(self):
        super().setUp()
        self.cache = self.tmp / "cache"
        for local, fid, excerpt in (("a", "F-AZ-010", record()["excerpt"]), ("b", "F-AZ-011", "This sentence is not on the page at all, honestly")):
            rec = record(local, excerpt=excerpt, claim=f"Claim {local}.")
            rec.pop("local_id")
            rec.pop("area")
            rec.update({"id": fid, "status": "unverified", "note": "Reviewer remark. Not verified: the support check says unclear.",
                        "accessed": "2026-12-01", "recheck_by": "2027-05-30"})
            self._add(rec)

    def _add(self, rec):
        path = self.src / "facts" / "az.yml"
        records = yaml.safe_load(path.read_text(encoding="utf-8")) or []
        records.append(rec)
        path.write_text(yaml.safe_dump(records, sort_keys=False, allow_unicode=True, width=10000), encoding="utf-8", newline="\n")

    def facts(self):
        return {f["id"]: f for f in yaml.safe_load((self.src / "facts" / "az.yml").read_text(encoding="utf-8"))}

    def entry(self, fact_id, value="supports"):
        """A support entry keyed to the register record as it stands (what a support sheet made from the register shows)."""
        return verdict(value, rec=self.facts()[fact_id])

    def confirm(self, support):
        return research.confirm_facts(self.src, support, self.cache, TODAY, good_net())

    def test_a_supported_fact_whose_excerpt_is_still_on_the_page_becomes_verified(self):
        result = self.confirm({"F-AZ-010": self.entry("F-AZ-010")})
        fact = self.facts()["F-AZ-010"]
        self.assertEqual(result.confirmed, ["F-AZ-010"])
        self.assertEqual((fact["status"], fact["accessed"]), ("verified", TODAY))
        self.assertEqual(fact["recheck_by"], "2027-06-07")                    # accessed plus 180 days (semi-stable)
        # the automatic sentence is replaced by the trace of the second check (F-021); other text is kept
        self.assertEqual(fact["note"], f"Reviewer remark. Verified on a second check on {TODAY} (support verdict by support-check-agent).")

    def test_the_automatic_note_is_replaced_by_the_trace_when_it_was_the_only_text(self):
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace("Reviewer remark. ", ""))
        self.confirm({"F-AZ-010": self.entry("F-AZ-010")})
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

    def test_a_verdict_entry_with_a_missing_or_unknown_field_is_refused_before_anything_changes(self):
        before = self.read(self.src, "facts/az.yml")
        for bad in ({"verdict": "supports"}, {"verdict": "supports", "reviewer": ""}, {"reviewer": "x"},
                    {"verdict": "supports", "reviewer": "x", "when": "today"}, {"verdict": "maybe", "reviewer": "x"}, ["supports"],
                    {"verdict": "supports", "reviewer": "x", "reviewed": ""}, {"verdict": "supports", "reviewer": "x", "reviewed": 12}):
            with self.subTest(entry=bad):
                with self.assertRaises(research.MergeError):
                    self.confirm({"F-AZ-010": bad})
        self.assertEqual(self.read(self.src, "facts/az.yml"), before)

    # --- OD39 item 4a: the verdict is keyed to the text the checker saw ------------------------------------------------------------
    def test_a_verdict_for_a_record_that_changed_after_review_is_refused_and_nothing_changes(self):
        support = {"F-AZ-010": self.entry("F-AZ-010"), "F-AZ-011": self.entry("F-AZ-011")}
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace("value: Stored in the selected region", "value: Stored in any region", 1))
        before = self.read(self.src, "facts/az.yml")
        with self.assertRaises(research.MergeError) as cm:
            self.confirm(support)
        message = str(cm.exception)
        self.assertIn("F-AZ-010", message)
        self.assertIn("changed after review", message)
        self.assertIn("support-sheet", message)
        self.assertEqual(len(message.splitlines()), 1)
        self.assertEqual(self.read(self.src, "facts/az.yml"), before)

    def test_an_unkeyed_supports_entry_never_verifies_and_no_message_offers_a_bypass(self):
        # Fix round M4 / Astra 4: a legacy (unkeyed) entry can only leave a fact as it is or reject it.
        result = self.confirm({"F-AZ-010": verdict()})
        self.assertEqual(result.confirmed, [])
        self.assertIn("no review key", result.skipped["F-AZ-010"])
        self.assertNotIn("--allow", result.skipped["F-AZ-010"])
        self.assertEqual(self.facts()["F-AZ-010"]["status"], "unverified")

    def test_an_unkeyed_does_not_support_entry_still_rejects(self):
        self.assertEqual(self.confirm({"F-AZ-010": verdict("does-not-support")}).rejected, ["F-AZ-010"])
        self.assertNotIn("reviewed", self.facts()["F-AZ-010"], "no key is stored for text the checker may not have seen")

    def test_a_stale_key_is_refused(self):
        stale = dict(self.entry("F-AZ-010"), reviewed="v1:" + "0" * 32)
        with self.assertRaises(research.MergeError):
            self.confirm({"F-AZ-010": stale})

    # --- fix round M3 / Astra 3: the key is kept in the record, and verified facts can be re-reviewed ------------------------------
    def test_a_confirmed_fact_stores_its_review_key_reviewer_and_date(self):
        entry = self.entry("F-AZ-010")
        self.confirm({"F-AZ-010": entry})
        self.assertEqual(self.facts()["F-AZ-010"]["reviewed"], {"key": entry["reviewed"], "reviewer": "support-check-agent", "date": TODAY})

    def test_a_verified_fact_is_re_verified_on_a_keyed_supports_verdict(self):
        self.confirm({"F-AZ-010": self.entry("F-AZ-010")})
        result = self.confirm({"F-AZ-010": verdict("supports", reviewer="second-checker", rec=self.facts()["F-AZ-010"])})
        self.assertEqual(result.confirmed, ["F-AZ-010"])
        fact = self.facts()["F-AZ-010"]
        self.assertEqual(fact["reviewed"]["reviewer"], "second-checker")
        self.assertIn("second-checker", fact["note"])

    def test_a_verified_fact_is_rejected_or_demoted_on_re_review(self):
        for value, status in (("does-not-support", "rejected"), ("unclear", "unverified")):
            with self.subTest(verdict=value):
                self.setUp()
                self.confirm({"F-AZ-010": self.entry("F-AZ-010")})
                result = self.confirm({"F-AZ-010": self.entry("F-AZ-010", value)})
                fact = self.facts()["F-AZ-010"]
                self.assertEqual(fact["status"], status)
                self.assertIn(f"the support check says {value}", fact["note"])
                self.assertIn("Verified on a second check", fact["note"], "the history is kept")
                if status == "unverified":
                    self.assertNotIn("reviewed", fact)
                    self.assertEqual(result.demoted, ["F-AZ-010"])

    def test_an_edited_verified_fact_is_re_verified_against_its_new_text(self):
        # End to end: a hand edit after review fails L18; a sheet of the edited record gives the key confirm-facts accepts.
        from tools.library.factcheck import register_findings
        self.confirm({"F-AZ-010": self.entry("F-AZ-010")})
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace("value: Stored in the selected region", "value: Stored in the chosen region", 1))
        self.assertTrue(any("changed after its support check" in f.message for f in register_findings(self.src, "L18", rules=True)[0]))
        sheet = research.register_support_sheet(self.src, ["F-AZ-010"], today=TODAY)
        key = fields(sheet.splitlines()[0])["key"]
        self.assertEqual(self.confirm({"F-AZ-010": {"verdict": "supports", "reviewer": "checker", "reviewed": key}}).confirmed, ["F-AZ-010"])
        self.assertEqual([f for f in register_findings(self.src, "L18", rules=True)[0] if f.severity == "error"], [])

    def test_an_earlier_recheck_by_is_kept_on_confirmation(self):
        # Opus minor 3 / reply 08-7: a shortened deadline that has not passed survives a confirmation.
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace("recheck_by: '2027-05-30'", "recheck_by: '2026-12-20'", 1))
        self.confirm({"F-AZ-010": self.entry("F-AZ-010")})
        self.assertEqual(self.facts()["F-AZ-010"]["recheck_by"], "2026-12-20")

    # --- fix round Astra 2: historical rejections ------------------------------------------------------------------------------------
    def test_a_historical_rejection_keeps_its_note_and_needs_a_fresh_keyed_verdict(self):
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace(
            "Not verified: the support check says unclear.", "Not verified: the support check says does-not-support.", 1))
        self.assertEqual([r[0] for r in research.historical_rejections(self.src)], ["F-AZ-010"])
        self.assertEqual(self.confirm({"F-AZ-010": verdict()}).confirmed, [])
        self.confirm({"F-AZ-010": self.entry("F-AZ-010")})
        note = self.facts()["F-AZ-010"]["note"]
        self.assertIn("Not verified: the support check says does-not-support.", note)
        self.assertIn("Verified on a second check", note)

    # --- OD39 item 3a: a does-not-support verdict rejects the fact -----------------------------------------------------------------
    def test_a_does_not_support_verdict_makes_an_unverified_fact_rejected(self):
        result = self.confirm({"F-AZ-010": self.entry("F-AZ-010", "does-not-support")})
        fact = self.facts()["F-AZ-010"]
        self.assertEqual((result.confirmed, result.rejected), ([], ["F-AZ-010"]))
        self.assertEqual(fact["status"], "rejected")
        self.assertEqual(fact["note"], f"Reviewer remark. Rejected on a second check on {TODAY}: the support check says does-not-support (support verdict by support-check-agent).")
        self.assertEqual(fact["accessed"], "2026-12-01", "a rejection does not renew the access date")

    def test_a_confirmation_that_breaks_a_register_rule_is_refused_but_a_rejection_is_recorded(self):
        # F-AZ-012 is a verified residency record whose facet rests on F-AZ-010 (unverified: already an L18 error).
        rec = record("c", kind="residency", volatility="residency", claim="Where data is held.", recheck_by="2027-01-30")
        for drop in ("local_id", "area"):
            rec.pop(drop)
        rec.update({"id": "F-AZ-012", "status": "verified", "accessed": "2026-12-01", "residency": {
            "configuration": "One region.", "uae": country(stored={"value": "in-country", "see_fact": "F-AZ-010"}), "ksa": country(),
            "evidence": {"confidence": "high", "note": "n"}}})
        self._add(rec)
        result = self.confirm({"F-AZ-010": self.entry("F-AZ-010", "does-not-support")})
        self.assertEqual(result.rejected, ["F-AZ-010"])
        from tools.library.factcheck import register_findings
        self.assertTrue(any("F-AZ-010, which is rejected" in f.message for f in register_findings(self.src, "L18", rules=True)[0]))
        # a confirmation that would make a verified record rest on an unverified one is refused
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace("see_fact: F-AZ-010", "see_fact: F-AZ-011"))
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace("id: F-AZ-012\n", "id: F-AZ-012\n").replace(
            "status: verified\n  volatility: residency", "status: unverified\n  volatility: residency"))
        before = self.read(self.src, "facts/az.yml")
        with self.assertRaises(research.MergeError) as cm:
            self.confirm({"F-AZ-012": self.entry("F-AZ-012")})
        self.assertIn("F-AZ-012", str(cm.exception))
        self.assertEqual(self.read(self.src, "facts/az.yml"), before)

    def test_a_rejected_fact_is_never_confirmed(self):
        self.confirm({"F-AZ-010": self.entry("F-AZ-010", "does-not-support")})
        result = self.confirm({"F-AZ-010": self.entry("F-AZ-010")})
        self.assertEqual(result.confirmed, [])
        self.assertIn("status is rejected", result.skipped["F-AZ-010"])
        self.assertEqual(self.facts()["F-AZ-010"]["status"], "rejected")

    def test_the_excerpt_length_rule_is_applied_again(self):
        # F-021: confirm_facts re-applies the 5 to 25 word rule; an excerpt outside it proves nothing even when it is on the page.
        # (An excerpt over 25 words already fails the fact schema, so the register cannot hold one.)
        for excerpt, why in (("in UAE North", "at least 5"),):
            with self.subTest(excerpt=excerpt):
                self.setUp()
                self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace(record()["excerpt"], excerpt))
                result = self.confirm({"F-AZ-010": self.entry("F-AZ-010")})
                self.assertEqual(result.confirmed, [])
                self.assertIn(why, result.skipped["F-AZ-010"])
                self.assertEqual(self.facts()["F-AZ-010"]["status"], "unverified")

    def test_a_register_that_fails_its_checks_after_the_change_is_restored(self):
        # F-021 missing test: rollback after a failed post-write register check.
        self.put("facts/pp.yml", "- id: F-PP-001\n  kind: not-a-kind\n")
        before = self.read(self.src, "facts/az.yml")
        with self.assertRaises(research.MergeError) as cm:
            self.confirm({"F-AZ-010": self.entry("F-AZ-010")})
        self.assertIn("fails its own checks", str(cm.exception))
        self.assertEqual(self.read(self.src, "facts/az.yml"), before)

    def test_an_unclear_verdict_leaves_the_fact_alone(self):
        result = self.confirm({"F-AZ-010": self.entry("F-AZ-010", "unclear")})
        self.assertEqual((result.confirmed, result.rejected), ([], []))
        self.assertIn("unclear", result.skipped["F-AZ-010"])
        self.assertEqual(self.facts()["F-AZ-010"]["status"], "unverified")

    def test_an_excerpt_that_is_no_longer_on_the_page_stays_unverified(self):
        result = self.confirm({"F-AZ-011": self.entry("F-AZ-011")})
        self.assertEqual(result.skipped["F-AZ-011"], "the excerpt was not found on the page today")
        self.assertEqual(self.facts()["F-AZ-011"]["status"], "unverified")

    def test_an_assumption_is_not_touched(self):
        records = yaml.safe_load(self.read(self.src, "facts/az.yml"))
        for rec in records:
            if rec["id"] == "F-AZ-010":
                rec["status"] = "assumption"
        self.put("facts/az.yml", yaml.safe_dump(records, sort_keys=False, allow_unicode=True, width=10000))
        result = self.confirm({"F-AZ-010": self.entry("F-AZ-010")})
        self.assertIn("status is assumption", result.skipped["F-AZ-010"])

    def test_an_unknown_fact_or_verdict_is_refused_before_anything_changes(self):
        before = self.read(self.src, "facts/az.yml")
        with self.assertRaises(research.MergeError):
            self.confirm({"F-AZ-010": self.entry("F-AZ-010"), "F-AZ-099": verdict()})
        with self.assertRaises(research.MergeError):
            self.confirm({"F-AZ-010": "yes"})
        self.assertEqual(self.read(self.src, "facts/az.yml"), before)

    def test_the_command_prints_each_result(self):
        support = self.tmp / "s.yml"
        support.write_text(yaml.safe_dump({"F-AZ-010": self.entry("F-AZ-010"), "F-AZ-011": self.entry("F-AZ-011")}), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = cli.main(["confirm-facts", str(support), "--root", str(self.src), "--today", TODAY, "--cache", str(self.cache)], opener=good_net())
        self.assertEqual(rc, 0)
        self.assertIn("F-AZ-010 verified", out.getvalue())
        self.assertIn("F-AZ-011 left as it was", out.getvalue())
        self.assertIn("confirmed 1 of 2 facts", out.getvalue())

    def test_the_command_reports_a_rejection_and_has_no_bypass_flag(self):
        support = self.tmp / "s.yml"
        support.write_text("F-AZ-010: {verdict: does-not-support, reviewer: support-check-agent}\n", encoding="utf-8")
        args = ["confirm-facts", str(support), "--root", str(self.src), "--today", TODAY, "--cache", str(self.cache)]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cli.main(args, opener=good_net()), 0)
        self.assertIn("F-AZ-010 rejected", out.getvalue())
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                cli.main(args + ["--allow-legacy-support"], opener=good_net())

    def test_support_sheet_facts_output_is_accepted_by_confirm_facts_end_to_end(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli.main(["support-sheet", "--facts", "F-AZ-010", "--root", str(self.src), "--today", TODAY, "--cache", str(self.cache)], opener=good_net())
        key = fields(out.getvalue().splitlines()[0])["key"]
        support = self.tmp / "s.yml"
        support.write_text(f"F-AZ-010: {{verdict: supports, reviewer: checker, reviewed: '{key}'}}\n", encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            rc = cli.main(["confirm-facts", str(support), "--root", str(self.src), "--today", TODAY, "--cache", str(self.cache)], opener=good_net())
        self.assertEqual(rc, 0)
        self.assertIn("F-AZ-010 verified", out.getvalue())

    def test_the_historical_rejections_command_lists_the_records(self):
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace(
            "Not verified: the support check says unclear.", "Not verified: the support check says does-not-support.", 1))
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cli.main(["historical-rejections", "--root", str(self.src)]), 0)
        self.assertIn("F-AZ-010 facts/az.yml", out.getvalue())
        self.assertIn("1 unverified record", out.getvalue())


class SupportSheetContextTests(TreeCase):
    def setUp(self):
        super().setUp()
        self.cache = self.tmp / "cache"

    def context(self, rec, width, net=None):
        return fields(research.support_sheet([rec], context=width, cache_dir=self.cache, today=TODAY, opener=net or good_net()))["context"]

    def test_context_shows_the_page_text_around_the_excerpt_with_the_excerpt_marked(self):
        context = self.context(checked("a", excerpt="It’s “available” – generally."), 60)
        self.assertIn("[[It's \"available\" - generally.]]", context)
        self.assertTrue(context.index("[[") > 0, "text before the excerpt is included")
        self.assertLessEqual(len(context), 60 + 60 + len("[[It's \"available\" - generally.]]"))

    def test_the_context_is_the_last_field(self):
        line = research.support_sheet([checked("a")], context=40, cache_dir=self.cache, today=TODAY, opener=good_net()).rstrip("\n")
        self.assertEqual(line.split(" | ")[-1].split(": ")[0], "context")
        self.assertEqual(line.split(" | ")[-2].split(": ")[0], "key")

    def test_the_page_is_fetched_once_for_many_records(self):
        net = good_net()
        recs = [checked("a", excerpt="It is available in UAE North."), checked("b", excerpt="It is available in UAE North.")]
        research.support_sheet(recs, context=40, cache_dir=self.cache, today=TODAY, opener=net)
        self.assertEqual(len(net.calls), 1)

    def test_an_unreachable_page_says_so_instead_of_failing(self):
        self.assertEqual(self.context(checked("a"), 40, FakeNet(error=OSError("down"))), "(the page or the excerpt was not found)")

    def test_every_occurrence_of_the_excerpt_is_shown_with_its_own_context(self):
        # F-021: an excerpt found two or more times on its page is shown at each place, numbered, so the checker sees every reading.
        context = self.context(checked("a", excerpt="It is available in UAE North."), 20)
        self.assertEqual(context.count("[[It is available in UAE North.]]"), 6)       # LONG_TEXT repeats it six times
        self.assertTrue(context.startswith("(1 of 6) "), context)
        self.assertIn(" (6 of 6) ", context)

    def test_a_single_occurrence_is_not_numbered(self):
        context = self.context(checked("a", excerpt="It’s “available” – generally."), 20)
        self.assertEqual(context.count("[["), 1)
        self.assertNotIn("(1 of", context)

    def test_only_places_on_a_word_boundary_are_shown(self):
        page = "<html><body><p>" + "filler text " * 50 + "Up to 1100 requests per user per day. Up to 100 requests per user per day.</p></body></html>"
        net = FakeNet({URL: (200, "text/html", page)})
        context = self.context(checked("a", excerpt="100 requests per user per day."), 10, net)
        self.assertEqual(context.count("[["), 1)
        self.assertIn("Up to [[100", context)


class SupportSheetFromRegisterTests(TreeCase):
    """A sheet for register facts (for confirm-facts): the line ID is the fact ID and the key is the register record's."""

    def test_register_facts_are_listed_by_id_with_their_key(self):
        from tools.library.loaders import load_register
        sheet = research.register_support_sheet(self.src, ["F-AZ-004", "F-AZ-001"], today=TODAY)
        lines = [fields(line) for line in sheet.splitlines()]
        self.assertEqual([l["id"] for l in lines], ["F-AZ-004", "F-AZ-001"])
        record = load_register(self.src).get("F-AZ-004").data
        self.assertEqual(lines[0]["key"], research.review_key(record))
        self.assertEqual(lines[0]["renders as"], f"100 per second [F-AZ-004, checked {TODAY}]", "the text as it reads once verified")

    def test_an_unknown_fact_id_is_refused(self):
        with self.assertRaises(research.MergeError) as cm:
            research.register_support_sheet(self.src, ["F-AZ-001", "F-AZ-999"], today=TODAY)
        self.assertIn("F-AZ-999 is not in the register", str(cm.exception))


class MergeTests(TreeCase):
    def merge(self, records, support=None, today=TODAY):
        return research.merge_records(self.src, records, support or {}, today)

    def az(self):
        return yaml.safe_load((self.src / "facts" / "az.yml").read_text(encoding="utf-8"))

    def test_verified_needs_the_excerpt_found_and_a_supports_verdict(self):
        recs = [checked("a")]
        res = self.merge(recs, reviewed(recs))
        fact = self.az()[-1]
        self.assertEqual(fact["id"], res.ids["a"])
        self.assertEqual(fact["status"], "verified")
        self.assertEqual(fact["accessed"], TODAY)

    def test_no_support_verdict_leaves_the_fact_unverified_with_a_note(self):
        self.merge([checked("a")])
        fact = self.az()[-1]
        self.assertEqual(fact["status"], "unverified")
        self.assertIn("support check", fact["note"])

    def test_a_does_not_support_verdict_makes_the_fact_rejected(self):
        # OD39 item 3a: a checker's rejection is recorded as `rejected`, never confused with a fact nobody checked.
        recs = [checked("a"), checked("b", claim="Second claim.")]
        res = self.merge(recs, reviewed(recs, a="does-not-support", b="unclear"))
        facts = {f["id"]: f for f in self.az()}
        self.assertEqual(facts[res.ids["a"]]["status"], "rejected")
        self.assertEqual(facts[res.ids["a"]]["note"], "Rejected: the support check says does-not-support (support verdict by support-check-agent).")
        self.assertEqual(facts[res.ids["b"]]["status"], "unverified")
        self.assertIn("Not verified: the support check says unclear.", facts[res.ids["b"]]["note"])
        self.assertEqual((res.verified, res.unverified, res.rejected), (0, 1, 1))

    def test_a_rejection_stands_even_when_the_excerpt_is_not_found_today(self):
        recs = [checked("a", found=False)]
        self.merge(recs, reviewed(recs, a="does-not-support"))
        self.assertEqual(self.az()[-1]["status"], "rejected")

    def test_an_excerpt_not_found_leaves_it_unverified_with_the_reason(self):
        recs = [checked("a", found=False)]
        self.merge(recs, reviewed(recs))
        fact = self.az()[-1]
        self.assertEqual(fact["status"], "unverified")
        self.assertIn("excerpt not found", fact["note"])

    def test_a_record_without_a_check_is_unverified(self):
        recs = [record("a")]
        self.merge(recs, reviewed(recs))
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
        recs = [checked("a"), checked("b", claim="A second claim about the same service.")]
        res = self.merge(recs, reviewed(recs))
        self.assertEqual(res.ids, {"a": "F-AZ-010", "b": "F-AZ-011"})

    def test_a_new_area_file_is_created(self):
        recs = [checked("a", area="PP")]
        res = self.merge(recs, reviewed(recs))
        self.assertEqual(res.ids["a"], "F-PP-001")
        self.assertTrue((self.src / "facts" / "pp.yml").is_file())

    def test_recheck_by_is_the_accessed_date_plus_the_volatility_period(self):
        recs = [checked("a", volatility="residency", recheck_by="2030-01-01")]
        self.merge(recs, reviewed(recs))
        self.assertEqual(self.az()[-1]["recheck_by"], "2027-02-07")

    def test_an_earlier_explicit_recheck_by_is_kept(self):
        # Reply 08 finding 7 (triage rank 14): "accessed plus the class period, or earlier"; merge never extends a shorter deadline.
        recs = [checked("a", recheck_by="2026-12-20"), checked("b", claim="Second claim.")]
        recs[1].pop("recheck_by")
        res = self.merge(recs, reviewed(recs))
        facts = {f["id"]: f for f in self.az()}
        self.assertEqual(facts[res.ids["a"]]["recheck_by"], "2026-12-20")
        self.assertEqual(facts[res.ids["b"]]["recheck_by"], "2027-06-07")

    def test_an_explicit_recheck_by_that_is_not_a_date_or_before_accessed_is_refused(self):
        before = (self.src / "facts" / "az.yml").read_text(encoding="utf-8")
        for bad, needle in (("soon", "is not a date"), ("2026-12-01", "before accessed")):
            with self.subTest(recheck_by=bad):
                recs = [checked("a", recheck_by=bad)]
                with self.assertRaises(research.MergeError) as cm:
                    self.merge(recs, reviewed(recs))
                self.assertIn(needle, str(cm.exception))
                self.assertIn("record a", str(cm.exception))
        self.assertEqual((self.src / "facts" / "az.yml").read_text(encoding="utf-8"), before)

    def test_an_id_in_a_batch_record_is_refused(self):
        # Reply 08 finding 10 (triage rank 14): a batch `id` overrode the assigned ID, so see_fact links pointed at the wrong record.
        before = (self.src / "facts" / "az.yml").read_text(encoding="utf-8")
        recs = [checked("a", id="F-AZ-002"), checked("b", id="F-AZ-001", claim="Second claim.")]
        with self.assertRaises(research.MergeError) as cm:
            self.merge(recs, reviewed(recs))
        self.assertIn("record a", str(cm.exception))
        self.assertIn("id", str(cm.exception))
        self.assertEqual((self.src / "facts" / "az.yml").read_text(encoding="utf-8"), before)

    def test_batch_local_see_fact_links_are_rewritten(self):
        res_rec = checked("a", kind="residency", volatility="residency")
        res_rec["residency"] = {"configuration": "one region", "uae": country(logged={"value": "in-country", "see_fact": "local:b", "note": "x"}),
                                "ksa": country(), "evidence": {"confidence": "low", "note": "n"}}
        other = checked("b", claim="Logs are kept in the workspace region.")
        res = self.merge([res_rec, other], reviewed([res_rec, other]))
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

    def test_a_verified_facet_resting_on_a_record_that_is_not_verified_is_refused(self):
        # The register rule L18 now runs at merge: a verified record's see_fact target must be verified too.
        res_rec = checked("a", kind="residency", volatility="residency")
        res_rec["residency"] = {"configuration": "one region", "uae": country(logged={"value": "in-country", "see_fact": "local:b", "note": "x"}),
                                "ksa": country(), "evidence": {"confidence": "low", "note": "n"}}
        other = checked("b", claim="Logs are kept in the workspace region.")
        before = (self.src / "facts" / "az.yml").read_text(encoding="utf-8")
        with self.assertRaises(research.MergeError) as cm:
            self.merge([res_rec, other], reviewed([res_rec, other], b="unclear"))
        self.assertIn("which is unverified", str(cm.exception))
        self.assertEqual((self.src / "facts" / "az.yml").read_text(encoding="utf-8"), before)

    def test_a_register_rule_finding_that_was_there_before_does_not_block_a_merge(self):
        # Only a finding the merge itself causes refuses it; an existing one is the linter's to report.
        self.put("facts/az.yml", self.read(self.src, "facts/az.yml").replace("recheck_by: 2027-06-06", "recheck_by: 2027-12-31"))
        recs = [checked("a")]
        self.assertEqual(self.merge(recs, reviewed(recs)).verified, 1)

    def test_duplicate_subject_and_claim_is_refused(self):
        recs = [checked("a")]
        self.merge(recs, reviewed(recs))
        recs = [checked("b")]
        with self.assertRaises(research.MergeError) as cm:
            self.merge(recs, reviewed(recs))
        self.assertIn("already", str(cm.exception))

    def test_duplicate_inside_the_batch_is_refused(self):
        recs = [checked("a"), checked("b")]
        with self.assertRaises(research.MergeError):
            self.merge(recs, reviewed(recs))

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
        recs = [checked("a")]
        with self.assertRaises(research.MergeError):
            self.merge(recs, reviewed(recs, a="maybe"))

    def test_a_record_that_fails_the_schema_rolls_everything_back(self):
        before = (self.src / "facts" / "az.yml").read_text(encoding="utf-8")
        recs = [checked("a"), checked("b", claim="Second claim.", kind="not-a-kind")]
        with self.assertRaises(research.MergeError) as cm:
            self.merge(recs, reviewed(recs))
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
                self.merge([rec], reviewed([rec]))
                fact = self.az()[-1]
                self.assertEqual(fact["status"], "unverified")
                self.assertIn("Not verified: the batch check block is not valid", fact["note"])

    def test_an_excerpt_under_five_words_is_refused_at_merge(self):
        # Astra 12: the register holds 5 to 25 word excerpts only (L18), so merge refuses a shorter one with the reason.
        recs = [checked("a", excerpt="in UAE North")]
        with self.assertRaises(research.MergeError) as cm:
            self.merge(recs, reviewed(recs))
        self.assertIn("at least 5", str(cm.exception))

    def test_with_recheck_the_page_is_read_again_and_the_batch_check_is_ignored(self):
        cache = self.tmp / "cache"
        missing = "This sentence is not on the page at all, honestly"
        recs = [checked("a", excerpt=missing), checked("b", found=False, claim="Second claim.")]
        res = research.merge_records(self.src, recs, reviewed(recs), TODAY, recheck=True, cache_dir=cache, opener=good_net())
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
        recs = [checked("a")]
        self.merge(recs, {"a": {"verdict": "supports", "reviewer": "support-check-agent", "reviewed": research.review_key(recs[0])}})
        self.assertEqual(self.az()[-1]["status"], "verified")
        before = (self.src / "facts" / "az.yml").read_text(encoding="utf-8")
        with self.assertRaises(research.MergeError):
            self.merge([checked("b", claim="Second claim.")], {"b": {"verdict": "supports"}})
        self.assertEqual((self.src / "facts" / "az.yml").read_text(encoding="utf-8"), before)

    # --- OD39 item 4a: the verdict is keyed to the text the checker saw, not to the batch ID ----------------------------------------
    def test_a_claim_or_value_changed_after_review_is_refused_with_a_clear_message(self):
        # Reply 08 findings 1 and 2: the checker confirmed "100 requests"; the researcher then changed the value to 1,000.
        before = (self.src / "facts" / "az.yml").read_text(encoding="utf-8")
        for change in ({"value": "Stored in any region"}, {"claim": "Azure Example Service stores customer data in any region."}):
            with self.subTest(change=change):
                rec = checked("a")
                support = reviewed([rec])
                rec.update(change)
                with self.assertRaises(research.MergeError) as cm:
                    self.merge([rec], support)
                message = str(cm.exception)
                self.assertIn("support entry a", message)
                self.assertIn("changed after review", message)
                self.assertIn("run support-sheet again", message)
                self.assertEqual(len(message.splitlines()), 1)
        self.assertEqual((self.src / "facts" / "az.yml").read_text(encoding="utf-8"), before)

    def test_a_verdict_does_not_transfer_to_another_record_with_the_same_local_id(self):
        reviewed_rec = checked("a")
        support = reviewed([reviewed_rec])
        with self.assertRaises(research.MergeError):
            self.merge([checked("a", claim="A different claim on the same excerpt.", value="Something else")], support)

    def test_an_unkeyed_supports_entry_merges_as_unverified_with_a_note(self):
        # Fix round M4 / Astra 4: a legacy support file stays readable, but only for unverified or rejected.
        res = self.merge([checked("a")], {"a": verdict()})
        fact = self.az()[-1]
        self.assertEqual((fact["status"], res.verified, res.unkeyed), ("unverified", 0, ["a"]))
        self.assertIn("legacy support entry without a review key", fact["note"])
        self.assertNotIn("reviewed", fact)

    def test_an_unkeyed_does_not_support_entry_rejects(self):
        self.merge([checked("a")], {"a": verdict("does-not-support")})
        self.assertEqual(self.az()[-1]["status"], "rejected")

    def test_a_given_key_is_always_checked(self):
        rec = checked("a")
        support = reviewed([rec])
        rec["value"] = "Changed"
        with self.assertRaises(research.MergeError):
            self.merge([rec], support)

    def test_an_entry_for_a_record_not_in_the_batch_is_refused(self):
        # Astra 6: an unmatched entry is refused, and a renamed local ID is diagnosed from its content.
        recs = [checked("a")]
        with self.assertRaises(research.MergeError) as cm:
            self.merge(recs, {**reviewed(recs), "zz": verdict()})
        self.assertIn("support entry zz names no record in the batch", str(cm.exception))
        renamed = checked("b")
        with self.assertRaises(research.MergeError) as cm:
            self.merge([renamed], reviewed([checked("a")], a="does-not-support"))
        self.assertIn("matches the content of record b", str(cm.exception))

    # --- fix round M1 / Astra 1 --------------------------------------------------------------------------------------------------------
    def test_a_does_not_support_verdict_rejects_an_assumption_too(self):
        recs = [checked("a", status="assumption", note="Assumed from the overview.")]
        self.merge(recs, reviewed(recs, a="does-not-support"))
        fact = self.az()[-1]
        self.assertEqual(fact["status"], "rejected")
        self.assertTrue(fact["note"].startswith("Assumed from the overview. Rejected: the support check says does-not-support"))

    def test_a_batch_status_of_rejected_needs_a_does_not_support_verdict(self):
        for support in ("", "supports"):
            with self.subTest(support=support):
                recs = [checked("a", status="rejected")]
                with self.assertRaises(research.MergeError) as cm:
                    self.merge(recs, reviewed(recs, a=support) if support else {})
                self.assertIn("status rejected", str(cm.exception))
        recs = [checked("a", status="rejected")]
        self.merge(recs, reviewed(recs, a="does-not-support"))
        self.assertEqual(self.az()[-1]["status"], "rejected")

    # --- fix round M3: the review key is stored -----------------------------------------------------------------------------------------
    def test_a_keyed_verdict_stores_the_key_of_the_merged_record(self):
        res_rec = checked("a", kind="residency", volatility="residency")
        res_rec["residency"] = {"configuration": "one region", "uae": country(logged={"value": "in-country", "see_fact": "local:b", "note": "x"}),
                                "ksa": country(), "evidence": {"confidence": "low", "note": "n"}}
        other = checked("b", claim="Logs are kept in the workspace region.")
        res = self.merge([res_rec, other], reviewed([res_rec, other]))
        facts = {f["id"]: f for f in self.az()}
        for local in ("a", "b"):
            stored = facts[res.ids[local]]["reviewed"]
            self.assertEqual((stored["reviewer"], stored["date"]), ("support-check-agent", TODAY))
            self.assertEqual(stored["key"], research.review_key(facts[res.ids[local]]), "the key of the record as stored, links rewritten")

    def test_an_unverified_merge_stores_no_review(self):
        recs = [checked("a")]
        self.merge(recs, reviewed(recs, a="unclear"))
        self.assertNotIn("reviewed", self.az()[-1])

    def test_a_corrected_record_may_repeat_the_subject_and_claim_of_a_rejected_one(self):
        recs = [checked("a")]
        self.merge(recs, reviewed(recs, a="does-not-support"))
        recs = [checked("b", value="Stored in the selected region only")]
        self.assertEqual(self.merge(recs, reviewed(recs)).verified, 1)

    def test_a_failure_rolls_back_two_existing_area_files(self):
        # F-021 missing test: merge rollback across two area files.
        self.put("facts/pp.yml", "[]\n")
        before = {n: (self.src / "facts" / n).read_text(encoding="utf-8") for n in ("az.yml", "pp.yml")}
        recs = [checked("a"), checked("b", area="PP", claim="Second claim.", kind="not-a-kind")]
        with self.assertRaises(research.MergeError):
            self.merge(recs, reviewed(recs))
        self.assertEqual({n: (self.src / "facts" / n).read_text(encoding="utf-8") for n in before}, before)

    def test_a_failure_removes_an_area_file_the_merge_created(self):
        # F-021 missing test: merge rollback of a newly created file.
        before = (self.src / "facts" / "az.yml").read_text(encoding="utf-8")
        recs = [checked("a"), checked("b", area="PP", claim="Second claim.", kind="not-a-kind")]
        with self.assertRaises(research.MergeError):
            self.merge(recs, reviewed(recs))
        self.assertFalse((self.src / "facts" / "pp.yml").exists())
        self.assertEqual((self.src / "facts" / "az.yml").read_text(encoding="utf-8"), before)

    def test_the_register_still_passes_the_linter_check_after_a_merge(self):
        from tools.library.factcheck import register_findings
        recs = [checked("a")]
        self.merge(recs, reviewed(recs))
        findings, _ = register_findings(self.src, "L18", rules=True)
        self.assertEqual([f for f in findings if f.severity == "error"], [])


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

    def test_support_sheet_prints_one_line_per_record_with_page_context_by_default(self):
        batch = self.write_batch("b.yml", [checked("a")])
        rc, out, _ = self.run_cli("support-sheet", str(batch), "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 0)
        line = fields(out.splitlines()[0])
        self.assertEqual(line["id"], "a")
        self.assertIn("[[" + record()["excerpt"] + "]]", line["context"])
        self.assertEqual(line["key"], research.review_key(checked("a")))
        rc, out, _ = self.run_cli("support-sheet", str(batch), "--root", str(self.src), "--today", TODAY, "--context", "0")
        self.assertNotIn("context", fields(out.splitlines()[0]))

    def test_support_sheet_for_register_facts(self):
        rc, out, _ = self.run_cli("support-sheet", "--facts", "F-AZ-001", "F-AZ-004", "--context", "0", "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 0, out)
        self.assertEqual([fields(l)["id"] for l in out.splitlines()], ["F-AZ-001", "F-AZ-004"])

    def test_support_sheet_needs_a_batch_or_fact_ids_but_not_both(self):
        batch = self.write_batch("b.yml", [checked("a")])
        for argv in (("support-sheet",), ("support-sheet", str(batch), "--facts", "F-AZ-001"), ("support-sheet", "--facts", "F-AZ-999")):
            with self.subTest(argv=argv):
                rc, _, err = self.run_cli(*argv, "--root", str(self.src), "--today", TODAY)
                self.assertEqual(rc, 2)
                self.assertEqual(len(err.strip().splitlines()), 1, err)

    def test_output_is_utf8_even_when_the_console_code_page_cannot_hold_the_text(self):
        batch = self.write_batch("b.yml", [checked("a", claim="Status ✅ is shown as a tick.")])
        raw = io.BytesIO()
        console = io.TextIOWrapper(raw, encoding="cp1252", newline="")
        with contextlib.redirect_stdout(console):
            rc = cli.main(["support-sheet", str(batch), "--root", str(self.src), "--context", "0"])
        console.flush()
        self.assertEqual(rc, 0)
        self.assertIn("✅".encode("utf-8"), raw.getvalue())

    def test_merge_facts_reports_the_ids_and_writes_the_register(self):
        batch = self.write_batch("b.yml", [checked("a"), checked("b", claim="Second claim.")])
        support = self.tmp / "s.yml"
        support.write_text(yaml.safe_dump(reviewed([checked("a"), checked("b", claim="Second claim.")], b="does-not-support")), encoding="utf-8")
        rc, out, _ = self.run_cli("merge-facts", str(batch), "--support", str(support), "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 0)
        self.assertIn("a -> F-AZ-", out)
        self.assertIn("1 verified, 0 unverified, 1 rejected", out)
        self.assertIn("verified", (self.src / "facts" / "az.yml").read_text(encoding="utf-8"))

    def test_merge_facts_reads_a_legacy_support_file_but_never_verifies_from_it(self):
        batch = self.write_batch("b.yml", [checked("a")])
        support = self.tmp / "s.yml"
        support.write_text("a: {verdict: supports, reviewer: support-check-agent}\n", encoding="utf-8")
        rc, out, err = self.run_cli("merge-facts", str(batch), "--support", str(support), "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 0, err)
        self.assertIn("a: legacy support entry without a review key: merged as unverified", out)
        self.assertIn("0 verified, 1 unverified", out)
        self.assertNotIn("--allow", out + err)

    def test_merge_facts_refuses_a_record_changed_after_review(self):
        support = self.tmp / "s.yml"
        support.write_text(yaml.safe_dump(reviewed([checked("a")])), encoding="utf-8")
        batch = self.write_batch("b.yml", [checked("a", value="Stored anywhere")])
        rc, _, err = self.run_cli("merge-facts", str(batch), "--support", str(support), "--root", str(self.src), "--today", TODAY)
        self.assertEqual(rc, 2)
        self.assertIn("changed after review", err)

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
