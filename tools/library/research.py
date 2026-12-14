"""Research tooling for the facts register (M1): fetch a page as raw text, prove that an excerpt is on it, merge a batch of new facts.

A fact is `verified` only when (1) its excerpt is found in the raw text of the page, fetched by script on the access date, and
(2) a separate reviewer confirmed that the excerpt supports the claim (`spec/facts-schema.md`). A summarising fetch tool cannot give (1).

Batch file: a YAML list of fact records written by a researcher. Each record is a register record without `id`, plus `local_id`
(unique in the batch) and `area` (a vocabulary fact area). `verify_records` adds `check` (`excerpt_found`, `fetched`, `reason`);
`support_sheet` prints what the support checker reads, each line with a review key; `merge_records` assigns IDs, decides the
status and appends the records to `facts/<area>.yml`. A `see_fact` of the form `local:<id>` is rewritten to the assigned ID.
Batches and the page cache live under `docs/evidence-local/`, which Git ignores and neither the linter nor the render build reads.

Support file: a YAML mapping of local ID (or fact ID, for `confirm_facts`) to `{verdict, reviewer, reviewed}`. `reviewed` is the
review key printed on the record's support sheet line (`factcheck.review_key`), so a verdict holds only for the text the checker
saw (owner decision OD39 item 4a); the key is then kept in the record (`reviewed: {key, reviewer, date}`) and lint rule L18 fails a
record edited after its check. An entry without a key (a support file from before review keys) is read, but can only leave a
record unverified or reject it. A `does-not-support` verdict makes the fact `rejected` (OD39 item 3a)."""
from __future__ import annotations

import copy
import gzip
import hashlib
import html.parser
import json
import re
import unicodedata
import urllib.request
import zlib
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse

import yaml

from .factcheck import FACETS, register_findings, review_key
from .findings import ERROR
from .loaders import load_register, load_vocabulary, read_fact_files

TIMEOUT = 30
MAX_BYTES = 8 * 1024 * 1024
MIN_EXCERPT_WORDS = 5
MAX_EXCERPT_WORDS = 25
USER_AGENT = "Mozilla/5.0 (compatible; library-research-fetch)"
SUPPORT_VERDICTS = ("supports", "does-not-support", "unclear")
SUPPORT_FIELDS = ("verdict", "reviewer", "reviewed")
SHORT_PAGE = 400
SCRIPT_PAGE = 2000


class FetchError(Exception):
    """A page could not be fetched (network, scheme, size). One line, naming the host and the reason."""


class MergeError(Exception):
    """A batch cannot be merged. Nothing was written."""


# ---------------------------------------------------------------- text

_BLOCK = {"p", "div", "li", "tr", "br", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article", "table", "ul", "ol", "main", "header", "footer"}
_CELL = {"td", "th"}
_SKIP = {"script", "style", "noscript", "template"}
_QUOTES = str.maketrans({"‘": "'", "’": "'", "‚": "'", "“": '"', "”": '"', "„": '"',
                         "‐": "-", "‑": "-", "‒": "-", "–": "-", "—": "-", "−": "-"})
_INVISIBLE = dict.fromkeys(map(ord, "​‌‍⁠﻿­"))


class _Text(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in _SKIP:
            self.skip += 1
        elif tag in _BLOCK or tag in _CELL:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in _SKIP:
            self.skip = max(0, self.skip - 1)
        elif tag in _BLOCK or tag in _CELL:
            self.parts.append(" ")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


class _Links(html.parser.HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.hrefs: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.hrefs.append(href)


MAX_LINKS = 500


def extract_links(markup: str, base_url: str) -> list[str]:
    """Absolute https links of a page, without fragments, each once, in page order, not the page itself (at most MAX_LINKS)."""
    parser = _Links()
    parser.feed(markup)
    parser.close()
    out: list[str] = []
    for href in parser.hrefs:
        url = urldefrag(urljoin(base_url, href.strip()))[0]
        if urlparse(url).scheme == "https" and url not in out and url != urldefrag(base_url)[0]:
            out.append(url)
        if len(out) >= MAX_LINKS:
            break
    return out


def html_to_text(markup: str) -> str:
    parser = _Text()
    parser.feed(markup)
    parser.close()
    return normalise("".join(parser.parts))


def normalise(text: str) -> str:
    """Compare text, not typography: Unicode NFKC, curly quotes and dashes to plain ones, zero-width characters removed, spaces collapsed.
    Case is kept: an excerpt must match as written."""
    text = unicodedata.normalize("NFKC", text).translate(_INVISIBLE).translate(_QUOTES)
    return re.sub(r"\s+", " ", text).strip()


def excerpt_problem(excerpt: str) -> str | None:
    words = len(excerpt.split())
    if words < MIN_EXCERPT_WORDS:
        return f"the excerpt has {words} words; at least {MIN_EXCERPT_WORDS} are needed to prove anything"
    if words > MAX_EXCERPT_WORDS:
        return f"the excerpt has {words} words; the register allows at most {MAX_EXCERPT_WORDS}"
    return None


def _same_class(a: str, b: str) -> bool:
    return (a.isdigit() and b.isdigit()) or (a.isalpha() and b.isalpha())


def _starts_clean(text: str, at: int, needle: str) -> bool:
    """The excerpt does not begin inside a word or a number: a letter never follows a letter, nor a digit a digit ("100" is not
    found inside "1100"; a footnote digit glued to the next word, as in "1Prompts", is no obstacle). A number does not continue
    across a separator ("500 GB" inside "2,500 GB", ".5 USD" inside "2.5 USD") or a sign or range dash ("-100", "50-100")."""
    if at == 0:
        return True
    before, first = text[at - 1], needle[0]
    if _same_class(before, first):
        return False
    if first.isdigit() and (before == "-" or (before in ".," and at >= 2 and text[at - 2].isdigit())):
        return False
    if first in ".," and len(needle) > 1 and needle[1].isdigit() and before.isdigit():
        return False
    return True


def _ends_clean(text: str, end: int, needle: str) -> bool:
    if end >= len(text):
        return True
    after, last = text[end], needle[-1]
    if _same_class(last, after):
        return False
    if last.isdigit() and after in ".,-" and end + 1 < len(text) and text[end + 1].isdigit():
        return False
    if last in ".," and len(needle) > 1 and needle[-2].isdigit() and after.isdigit():
        return False
    return True


def excerpt_places(page_text: str, excerpt: str) -> list[int]:
    """Start of every place where the normalised excerpt stands on the page as whole words and whole numbers (reply 08 finding
    8): it neither begins nor ends inside a word, and a number at either end does not continue (2,500.5 is not 2,500)."""
    needle = normalise(excerpt)
    places: list[int] = []
    if not needle:
        return places
    at = page_text.find(needle)
    while at >= 0:
        if _starts_clean(page_text, at, needle) and _ends_clean(page_text, at + len(needle), needle):
            places.append(at)
            at = page_text.find(needle, at + len(needle))
        else:
            at = page_text.find(needle, at + 1)
    return places


def find_excerpt(page_text: str, excerpt: str) -> bool:
    return bool(excerpt_places(page_text, excerpt))


def page_warning(markup: str, text: str, content_type: str) -> str:
    if "pdf" in content_type.lower():
        return "PDF: no text was extracted, so an excerpt cannot be checked"
    if len(text) < SCRIPT_PAGE and re.search(r"enable javascript|requires javascript", markup, re.I):
        return "script-rendered page: the text needs JavaScript and was not read"
    if len(text) < SHORT_PAGE:
        return f"very short page text ({len(text)} characters): possibly truncated or script-rendered"
    return ""


# ---------------------------------------------------------------- fetch

@dataclass
class Page:
    url: str
    status: int
    content_type: str
    fetched: str
    text: str
    warning: str
    links: list[str] = field(default_factory=list)


def _urlopen(url: str, timeout: int):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read(MAX_BYTES + 1)
        return resp.status, resp.headers.get("Content-Type", ""), body, resp.geturl()


def _cache_file(cache_dir: Path, today: str, url: str) -> Path:
    return cache_dir / today / (hashlib.sha256(url.encode("utf-8")).hexdigest()[:20] + ".json")


def fetch_page(url: str, cache_dir: Path | None, today: str, opener=None, refresh: bool = False) -> Page:
    """Fetch `url` as raw text. Reads and writes a per-day cache (a page is fetched once a day); `opener(url, timeout)` returns
    (status, content type, body bytes, final URL) and exists so that tests never touch the network. Raises FetchError."""
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise FetchError(f"{url!r} is not an https URL")
    cached = _cache_file(cache_dir, today, url) if cache_dir else None
    if cached and cached.is_file() and not refresh:
        try:
            return Page(**json.loads(cached.read_text(encoding="utf-8")))
        except (OSError, ValueError, TypeError):
            pass                    # a damaged cache file is fetched again
    try:
        status, content_type, body, final = (opener or _urlopen)(url, TIMEOUT)
    except OSError as exc:
        raise FetchError(f"{parsed.hostname}: could not be fetched ({exc})") from exc
    if urlparse(final).scheme != "https":
        raise FetchError(f"{parsed.hostname}: redirected to a page that is not https")
    if len(body) > MAX_BYTES:
        raise FetchError(f"{parsed.hostname}: the response is over {MAX_BYTES // (1024 * 1024)} MB")
    if not 200 <= status < 300:
        page = Page(url, status, content_type, today, "", f"HTTP {status}")
    elif "pdf" in content_type.lower():
        page = Page(url, status, content_type, today, "", page_warning("", "", content_type))
    else:
        if body[:2] == b"\x1f\x8b":     # some servers send gzip although the request did not ask for it
            try:
                body = gzip.decompress(body)
            except (OSError, EOFError, zlib.error):
                # a damaged or truncated body is a failed read, never evidence: an empty text with a warning cannot support a claim
                body = None
        if body is None:
            page = Page(url, status, content_type, today, "", "compressed body could not be decompressed: no text was read, so an excerpt cannot be checked")
        else:
            markup = body.decode("utf-8", "replace")
            text = html_to_text(markup)
            page = Page(url, status, content_type, today, text, page_warning(markup, text, content_type), extract_links(markup, final))
    if cached:
        cached.parent.mkdir(parents=True, exist_ok=True)
        cached.write_text(json.dumps(page.__dict__, ensure_ascii=False), encoding="utf-8", newline="\n")
    return page


# ---------------------------------------------------------------- verify

def verify_records(records: list[dict], cache_dir: Path | None, today: str, opener=None) -> list[dict]:
    """Copies of `records` with `check` set: `excerpt_found`, `fetched` and, when not found, `reason`. One fetch serves every excerpt
    on the same page. An unreachable page is recorded as a reason, not raised."""
    pages: dict[str, Page | str] = {}
    out = []
    for rec in records:
        new = copy.deepcopy(rec)
        new.pop("check", None)
        url = (rec.get("source") or {}).get("url", "")
        excerpt = rec.get("excerpt", "")
        reason = excerpt_problem(excerpt) if isinstance(excerpt, str) else "the excerpt is missing"
        if reason is None:
            if url not in pages:
                try:
                    pages[url] = fetch_page(url, cache_dir, today, opener=opener)
                except FetchError as exc:
                    pages[url] = str(exc)
            page = pages[url]
            if isinstance(page, str):
                reason = page
            elif not page.text:
                reason = page.warning or "the page has no text"
            elif not find_excerpt(page.text, excerpt):
                reason = "excerpt not found in the page text" + (f" ({page.warning})" if page.warning else "")
        new["check"] = {"excerpt_found": reason is None, "fetched": today}
        if reason is not None:
            new["check"]["reason"] = reason
        out.append(new)
    return out


def _context(rec: dict, pages: dict, cache_dir: Path | None, today: str, opener, width: int) -> str:
    """The page text around the excerpt: `width` characters either side, the excerpt in [[double brackets]]. An excerpt found more
    than once is shown at every place, each numbered "(n of m)", so the checker can judge every reading. Empty when the page or
    the excerpt cannot be found."""
    url = str((rec.get("source") or {}).get("url", ""))
    if url not in pages:
        try:
            pages[url] = fetch_page(url, cache_dir, today, opener)
        except FetchError:
            pages[url] = None
    page = pages[url]
    needle = normalise(str(rec["excerpt"]))
    places = excerpt_places(page.text, needle) if page else []
    shown = [f"{page.text[max(0, at - width):at]}[[{needle}]]{page.text[at + len(needle):at + len(needle) + width]}" for at in places]
    if len(shown) == 1:
        return shown[0]
    return " ".join(f"({n} of {len(shown)}) {text}" for n, text in enumerate(shown, 1))


def _one_line(value) -> str:
    return " ".join(str(value).split())


def residency_summary(residency) -> str:
    """What a residency record asserts, for the checker: configuration, per country the regions, every facet that has a value
    (with its see_fact), the deployment type, the controlling setting and each cross-border exception. Unknown facets are not
    listed: they assert nothing."""
    if not isinstance(residency, dict):
        return ""
    parts = [f"configuration {_one_line(residency.get('configuration', ''))}"]
    for country in ("uae", "ksa"):
        block = residency.get(country) if isinstance(residency.get(country), dict) else {}
        label = country.upper()
        regions = block.get("regions_available")
        shown = (", ".join(_one_line(r) for r in regions) or "none") if isinstance(regions, list) else _one_line(regions)
        parts.append(f"{label} regions {shown}")
        if block.get("model_deployment_type"):
            parts.append(f"{label} deployment {block['model_deployment_type']}")
        for facet in FACETS:
            entry = block.get(facet) if isinstance(block.get(facet), dict) else {}
            value = entry.get("value")
            if value and value != "unknown":
                parts.append(f"{label} {facet} {value}" + (f" (see {entry['see_fact']})" if entry.get("see_fact") else ""))
        for exc in block.get("cross_border_exceptions") or []:
            if isinstance(exc, dict):
                parts.append(f"{label} exception {exc.get('facet')}: {_one_line(exc.get('what', ''))} to "
                             f"{_one_line(exc.get('destination', ''))} (setting {_one_line(exc.get('controlling_setting', ''))})")
        setting = _one_line(block.get("controlling_setting", ""))
        if setting and setting != "none":
            parts.append(f"{label} controlling setting {setting}")
    return "; ".join(parts)


NO_CONTEXT = "(the page or the excerpt was not found)"


def _sheet(items: list[tuple[str, dict, dict]], context: int, cache_dir: Path | None, today: str, opener) -> str:
    """One line per (line ID, record, record as rendered) item: `ID | subject: | claim: | value: | renders as: | excerpt: |
    residency: | key: | context:`. The residency field is there only for a residency record, the context only when asked for."""
    from .render import marker_text          # imported here: the render module reads the vocabulary when it is imported
    when = date.fromisoformat(today) if today else date.min
    pages: dict = {}
    lines = []
    for ident, rec, shown in items:
        subject = rec.get("subject") if isinstance(rec.get("subject"), dict) else {}
        fields = [ident, f"subject: {_one_line(subject.get('name', ''))}", f"claim: {_one_line(rec.get('claim', ''))}",
                  f"value: {_one_line(rec.get('value', ''))}", f"renders as: {_one_line(marker_text(shown, when))}",
                  f"excerpt: {_one_line(rec.get('excerpt', ''))}"]
        price = rec.get("price")
        if isinstance(price, dict):
            fields.append(f"price: {_one_line(price.get('amount'))} {_one_line(price.get('currency'))} {_one_line(price.get('unit'))}; "
                          f"region {_one_line(price.get('region'))}; as of {_one_line(price.get('as_of'))}")
        summary = residency_summary(rec.get("residency"))
        if summary:
            fields.append(f"residency: {summary}")
        fields.append(f"key: {review_key(rec)}")
        if context:
            fields.append(f"context: {_context(rec, pages, cache_dir, today, opener, context) or NO_CONTEXT}")
        lines.append(" | ".join(fields))
    return "\n".join(lines) + ("\n" if lines else "")


def support_sheet(records: list[dict], context: int = 0, cache_dir: Path | None = None, today: str = "", opener=None) -> str:
    """What the support checker reads, one line per batch record whose excerpt was found: local ID, subject, claim, the value and
    the text the marker renders to (as it will read once verified), the excerpt, for a residency record what it asserts, and
    the review key the support entry records (OD39 item 4a). With `context` (characters), the page text around the excerpt
    comes last, so a table row or a sentence that depends on its heading can be judged where it stands. The excerpt stays the
    proof that the text is on the page; the context only lets the checker read it as the page does."""
    items = []
    for rec in records:
        check = rec.get("check") or {}
        if check.get("excerpt_found"):
            shown = {**rec, "id": rec["local_id"], "accessed": check.get("fetched") or rec.get("accessed"), "status": "verified"}
            items.append((str(rec["local_id"]), rec, shown))
    return _sheet(items, context, cache_dir, today, opener)


def register_support_sheet(root: Path, fact_ids: list[str], context: int = 0, cache_dir: Path | None = None, today: str = "",
                           opener=None) -> str:
    """The support sheet for register facts (the input of `confirm_facts`), in the order given: the line ID is the fact ID and
    the rendered text is the record as it will read once verified today, as on a batch sheet. Raises MergeError for an ID that is
    not a register fact."""
    register = load_register(root)
    items = []
    for fact_id in fact_ids:
        fact = register.get(fact_id)
        if fact is None:
            raise MergeError(f"{fact_id} is not in the register")
        if fact.file.startswith("facts/examples/"):
            raise MergeError(f"{fact_id} is a teaching example, not a register fact")
        shown = {**fact.data, "status": "verified", "accessed": today or fact.data.get("accessed"), "recheck_by": ""}
        items.append((fact_id, fact.data, shown))
    return _sheet(items, context, cache_dir, today, opener)


# ---------------------------------------------------------------- merge

@dataclass
class MergeResult:
    ids: dict[str, str]
    files: list[str]
    verified: int
    unverified: int
    rejected: int = 0
    unkeyed: list[str] = field(default_factory=list)      # supports entries without a review key: merged as unverified


def support_entries(support: dict) -> dict[str, tuple[str, str, str | None]]:
    """Each key of a support file with its (verdict, reviewer, review key or None). Every entry is a mapping `{verdict: ...,
    reviewer: ..., reviewed: ...}` with a verdict of `supports`, `does-not-support` or `unclear`, a non-empty reviewer and, when
    given, a non-empty review key, and nothing else (F-021; owner decision OD24 item 5c: a bare verdict string is no longer
    accepted). Whether a missing key is allowed is `check_review`'s question. Raises MergeError, one line, on the first entry
    that is not valid, before anything is written."""
    out: dict[str, tuple[str, str, str | None]] = {}
    for key, entry in support.items():
        if isinstance(entry, str):
            raise MergeError(f"support entry {key}: a bare verdict is not accepted; give {{verdict: ..., reviewer: ..., reviewed: ...}}, naming who made the check")
        if not isinstance(entry, dict):
            raise MergeError(f"support entry {key}: give a mapping of verdict, reviewer and reviewed")
        extra = sorted(str(k) for k in set(entry) - set(SUPPORT_FIELDS))
        if extra:
            raise MergeError(f"support entry {key}: unknown field {extra[0]!r} (the fields are verdict, reviewer and reviewed)")
        reviewer = entry.get("reviewer")
        if not isinstance(reviewer, str) or not reviewer.strip():
            raise MergeError(f"support entry {key}: a verdict needs a reviewer (who made the check)")
        verdict = entry.get("verdict")
        if verdict not in SUPPORT_VERDICTS:
            raise MergeError(f"support entry {key}: verdict {verdict!r} is not one of {', '.join(SUPPORT_VERDICTS)}")
        reviewed = entry.get("reviewed")
        if "reviewed" in entry and (not isinstance(reviewed, str) or not reviewed.strip()):
            raise MergeError(f"support entry {key}: reviewed must be the review key printed on the record's support sheet line")
        out[key] = (verdict, " ".join(reviewer.split()), reviewed.strip() if isinstance(reviewed, str) else None)
    return out


def check_review(key: str, reviewed: str | None, record: dict) -> bool:
    """True when support entry `key` carries the review key of `record` as it stands, False when it carries none (a legacy entry,
    from before review keys: it can only leave a record unverified or reject it). Raises MergeError, one line, when the key no
    longer matches: the record changed after the checker saw it (OD39 item 4a)."""
    if reviewed is None:
        return False
    actual = review_key(record)
    if reviewed != actual:
        raise MergeError(f"support entry {key}: the record changed after review (review key {reviewed}, now {actual}: its subject, kind, "
                         "claim, value, excerpt, source, price or residency block is not what the checker saw); run support-sheet again "
                         "and have the changed record re-checked")
    return True


LEGACY_NOTE = "Not verified: legacy support entry without a review key."


def _rule_errors(root: Path) -> set[str]:
    """The messages of the register-rule errors (lint rule L18 beyond the structural checks) the register has now."""
    findings, _ = register_findings(root, "L18", rules=True)
    return {f.message for f in findings if f.severity == ERROR}


def _read_check(check, today: str) -> tuple[bool, str | None, str | None]:
    """(excerpt found, fetch date, why not) from a batch record's check block. The block is not trusted: only `excerpt_found: true`
    with a fetch date that is a date and not after today counts as found (F-021)."""
    if not check:
        return False, None, "the excerpt was not checked against the page"
    if not isinstance(check, dict):
        return False, None, "the batch check block is not valid (not a mapping)"
    found = check.get("excerpt_found")
    if found is False:
        return False, None, check.get("reason") or "the excerpt was not checked against the page"
    if found is not True:
        return False, None, "the batch check block is not valid (excerpt_found is not true or false)"
    fetched = str(check.get("fetched", ""))
    try:
        when = date.fromisoformat(fetched)
    except ValueError:
        return False, None, "the batch check block is not valid (fetched is not a date)"
    if when > date.fromisoformat(today):
        return False, None, "the batch check block is not valid (fetched is after today)"
    return True, fetched, None


def _key(rec: dict) -> tuple[str, str]:
    subject = rec.get("subject") or {}
    return (" ".join(str(subject.get("name", "")).split()).lower(), " ".join(str(rec.get("claim", "")).split()).lower())


def _rewrite_links(node, ids: dict[str, str], where: str) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "see_fact" and isinstance(value, str) and value.startswith("local:"):
                target = value[len("local:"):]
                if target not in ids:
                    raise MergeError(f"{where}: see_fact points to local:{target}, which is not in the batch")
                node[key] = ids[target]
            else:
                _rewrite_links(value, ids, where)
    elif isinstance(node, list):
        for item in node:
            _rewrite_links(item, ids, where)


def _next_numbers(root: Path, areas: set[str]) -> dict[str, int]:
    highest = {a: 0 for a in areas}
    pattern = re.compile(r"^F-([A-Z]+)-(\d+)$")
    for fact_file in read_fact_files(root):
        for item in fact_file.records or []:
            m = pattern.match(str(item.get("id", ""))) if isinstance(item, dict) else None
            if m and m.group(1) in highest:
                highest[m.group(1)] = max(highest[m.group(1)], int(m.group(2)))
    return {a: n + 1 for a, n in highest.items()}


def merge_records(root: Path, records: list[dict], support: dict, today: str, recheck: bool = False,
                  cache_dir: Path | None = None, opener=None) -> MergeResult:
    """Validate, assign IDs, decide the status and append to the register; all or nothing. Raises MergeError.

    A `does-not-support` verdict makes the record `rejected`, whatever its batch status (an assumption's note is kept before the
    rejection). Otherwise a record is verified only when its excerpt passes the 5 to 25 word rule, the excerpt was found, and a
    keyed support verdict says `supports`; an assumption stays one; anything else is `unverified`. Every support entry must name a
    batch record, and a given review key must match the record as it stands (`check_review`); an entry without a key is read, but
    a `supports` verdict in it gives at most `unverified`. A batch record may say `status: rejected` only with a `does-not-support`
    verdict. A keyed verdict that gives `verified` or `rejected` is kept in the record as `reviewed` (the key of the record as
    stored, links rewritten). The batch's check block is read strictly (`_read_check`); with `recheck` the pages are read again
    (through the per-day cache) and the batch's check blocks are ignored. `recheck_by` is accessed plus the class period, or the
    batch's earlier date. The merged register must pass lint rule L18 with no error it did not have before."""
    vocab = load_vocabulary(root)
    areas = list(vocab["fact_ids"]["areas"])
    periods = {c["class"]: c["recheck_days"] for c in vocab["volatility_classes"]["classes"]}
    entries = support_entries(support)
    local_ids: list[str] = []
    for n, rec in enumerate(records, 1):
        label = f"record {n}"
        if not isinstance(rec, dict):
            raise MergeError(f"{label} is not a mapping")
        local = rec.get("local_id")
        if not isinstance(local, str) or not local:
            raise MergeError(f"{label} has no local_id")
        label = f"record {local}"
        if local in local_ids:
            raise MergeError(f"local_id {local} appears twice in the batch")
        local_ids.append(local)
        if rec.get("area") not in areas:
            raise MergeError(f"{label}: area {rec.get('area')!r} is not one of {', '.join(areas)}")
        if rec.get("illustrative"):
            raise MergeError(f"{label}: illustrative records belong in facts/examples/, not in a batch")
        if "id" in rec:
            raise MergeError(f"{label}: a batch record has no id (merge assigns it); remove id {rec['id']!r}")
        length = excerpt_problem(rec["excerpt"]) if isinstance(rec.get("excerpt"), str) else "the excerpt is missing"
        if length:
            raise MergeError(f"{label}: {length}")
        if rec.get("status") == "rejected" and entries.get(local, ("",))[0] != "does-not-support":
            raise MergeError(f"{label}: status rejected needs a does-not-support verdict for it in the support file")
    by_content = {review_key(rec): rec["local_id"] for rec in records}
    for key, (_, _, reviewed) in entries.items():
        if key not in local_ids:
            match = by_content.get(reviewed) if reviewed else None
            hint = (f"; its review key matches the content of record {match} (was the local ID changed? give the entry that ID)"
                    if match else "")
            raise MergeError(f"support entry {key} names no record in the batch{hint}")
    keyed = {local: check_review(local, entries[local][2], rec) for local, rec in ((r["local_id"], r) for r in records) if local in entries}
    existing = {_key(item) for f in read_fact_files(root) for item in (f.records or [])
                if isinstance(item, dict) and item.get("status") != "rejected"}       # a corrected record may follow a rejected one
    seen: set[tuple[str, str]] = set()
    for rec in records:
        key = _key(rec)
        if key in existing or key in seen:
            raise MergeError(f"record {rec['local_id']}: a fact with the same subject and claim already exists")
        seen.add(key)

    numbers = _next_numbers(root, {r["area"] for r in records})
    ids: dict[str, str] = {}
    for rec in records:
        area = rec["area"]
        ids[rec["local_id"]] = f"F-{area}-{numbers[area]:03d}"
        numbers[area] += 1

    rechecked = {r["local_id"]: r["check"] for r in verify_records(records, cache_dir, today, opener)} if recheck else {}
    new_by_area: dict[str, list[dict]] = {}
    verified = rejected = 0
    unkeyed: list[str] = []
    for rec in records:
        local = rec["local_id"]
        verdict, reviewer, _ = entries.get(local, (None, "", None))
        body = copy.deepcopy(rec)
        check = body.pop("check", None)
        if recheck:
            check = rechecked[local]
        body.pop("local_id")
        body.pop("reviewed", None)          # a review is written by this tool only
        area = body.pop("area")
        _rewrite_links(body, ids, f"record {local}")
        found, fetched, why = _read_check(check, today)
        store_review = False
        if verdict == "does-not-support":
            # the checker judged the text unsupported: a rejection, whatever the batch status, found today or not
            body["status"] = "rejected"
            body["note"] = ((body["note"] + " ") if body.get("note") else "") + \
                f"Rejected: the support check says does-not-support (support verdict by {reviewer})."
            rejected += 1
            store_review = keyed.get(local, False)
        elif body.get("status") == "assumption":
            if not body.get("note"):
                raise MergeError(f"record {local}: an assumption needs a note saying what is assumed and why")
        elif found and verdict == "supports" and keyed.get(local):
            body["status"] = "verified"
            body["accessed"] = fetched
            verified += 1
            store_review = True
        else:
            body["status"] = "unverified"
            if found and verdict == "supports":
                unkeyed.append(local)
                note = LEGACY_NOTE
            else:
                if found:
                    why = f"the support check says {verdict or 'nothing: it was not run'}"
                note = f"Not verified: {why}."
            body["note"] = (body["note"] + " " if body.get("note") else "") + note
        if not body.get("accessed"):
            raise MergeError(f"record {local}: no accessed date")
        if body.get("volatility") not in periods:
            raise MergeError(f"record {local}: volatility {body.get('volatility')!r} is not one of {', '.join(periods)}")
        try:
            accessed = date.fromisoformat(body["accessed"])
        except (ValueError, TypeError):
            raise MergeError(f"record {local}: accessed {body.get('accessed')!r} is not a date (YYYY-MM-DD)") from None
        latest = accessed + timedelta(days=periods[body["volatility"]])
        if body.get("recheck_by") is not None:       # "accessed plus the class period, or earlier": an earlier date is kept
            try:
                explicit = date.fromisoformat(str(body["recheck_by"]))
            except ValueError:
                raise MergeError(f"record {local}: recheck_by {body['recheck_by']!r} is not a date (YYYY-MM-DD)") from None
            if explicit < accessed:
                raise MergeError(f"record {local}: recheck_by {explicit.isoformat()} is before accessed {accessed.isoformat()}")
            latest = min(latest, explicit)
        body["recheck_by"] = latest.isoformat()
        if store_review:
            body["reviewed"] = {"key": review_key(body), "reviewer": reviewer, "date": today}
        new_by_area.setdefault(area, []).append({"id": ids[local], **body})

    rule_errors_before = _rule_errors(root)
    originals: dict[Path, str | None] = {}
    written: list[str] = []
    try:
        for area, items in new_by_area.items():
            path = root / "facts" / f"{area.lower()}.yml"
            old = path.read_text(encoding="utf-8") if path.is_file() else None
            originals[path] = old
            text = "" if old is None or old.strip() in ("", "[]") else old.rstrip("\n") + "\n"
            text += yaml.safe_dump(items, sort_keys=False, allow_unicode=True, width=10000, default_flow_style=False)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
            written.append(path.relative_to(root).as_posix())
        findings, _ = register_findings(root, "L18")
        if findings:
            raise MergeError(f"the merged register fails the schema or the register rules: {findings[0].text()}")
        new_errors = sorted(_rule_errors(root) - rule_errors_before)
        if new_errors:
            raise MergeError(f"the merged register fails the register rules (lint L18): {new_errors[0]}")
    except BaseException:
        for path, old in originals.items():
            if old is None:
                path.unlink(missing_ok=True)
            else:
                path.write_text(old, encoding="utf-8", newline="\n")
        raise
    return MergeResult(ids, written, verified, len(records) - verified - rejected, rejected, unkeyed)


# ---------------------------------------------------------------- confirm

# Automatic "not verified" sentences a later verdict replaces. A historical "the support check says does-not-support" (written
# before the rejected status existed) is never removed: it is the audit trail of a rejection (fix round, Astra 2).
_NOT_VERIFIED = re.compile(r"\s*Not verified: (?:the support check says (?:unclear|nothing: it was not run)|legacy support entry without a review key)\.")
HISTORICAL_REJECTION = "the support check says does-not-support"


@dataclass
class ConfirmResult:
    confirmed: list[str]
    skipped: dict[str, str]          # fact ID -> why it stayed as it was
    rejected: list[str] = field(default_factory=list)
    demoted: list[str] = field(default_factory=list)       # verified facts a re-review found unclear: now unverified


def _with_trace(rec: dict, trace: str) -> None:
    note = _NOT_VERIFIED.sub("", str(rec.get("note", ""))).strip()
    rec["note"] = f"{note} {trace}" if note else trace


def confirm_facts(root: Path, support: dict, cache_dir: Path | None, today: str, opener=None) -> ConfirmResult:
    """Apply a later support check (with page context) to `unverified` and `verified` register facts.

    `supports` with the review key of the record as it stands, an excerpt that passes the 5 to 25 word rule and is still on the
    page today makes the fact `verified` (again); `does-not-support` makes it `rejected`; `unclear` demotes a verified fact to
    `unverified` and leaves an unverified one as it is. A rejected fact or an assumption is never changed: a corrected claim goes
    through a new batch. An entry without a review key cannot verify. A keyed verdict is kept in the record (`reviewed`). The note
    keeps a trace of each check, its date and the reviewer (F-021), and a historical rejection sentence is never removed. A
    shortened `recheck_by` that has not passed is kept. Every key is checked before anything changes. All or nothing: the
    register is restored if it fails its own checks or a confirmed fact brings a register-rule error. Raises MergeError."""
    vocab = load_vocabulary(root)
    periods = {c["class"]: c["recheck_days"] for c in vocab["volatility_classes"]["classes"]}
    entries = support_entries(support)
    files = [f for f in read_fact_files(root) if not f.example and isinstance(f.records, list)]
    index = {item["id"]: (f, item) for f in files for item in f.records if isinstance(item, dict) and isinstance(item.get("id"), str)}
    unknown = sorted(set(support) - set(index))
    if unknown:
        raise MergeError(f"{unknown[0]} is not in the register")
    keyed = {fact_id: check_review(fact_id, reviewed, index[fact_id][1]) for fact_id, (_, _, reviewed) in entries.items()}
    result = ConfirmResult([], {})
    pages: dict[str, Page | None] = {}
    touched: dict[str, object] = {}
    for fact_id, (verdict, reviewer, _) in entries.items():
        fact_file, rec = index[fact_id]
        status = rec.get("status")
        if status not in ("unverified", "verified"):
            result.skipped[fact_id] = f"status is {status}, not unverified or verified"
            continue
        review = {"key": review_key(rec), "reviewer": reviewer, "date": today}
        if verdict == "does-not-support":
            rec["status"] = "rejected"
            _with_trace(rec, f"Rejected on a second check on {today}: the support check says does-not-support (support verdict by {reviewer}).")
            if keyed[fact_id]:
                rec["reviewed"] = review
            else:
                rec.pop("reviewed", None)
            result.rejected.append(fact_id)
            touched.setdefault(fact_file.rel, fact_file)
            continue
        if verdict == "unclear":
            if status == "verified":
                rec["status"] = "unverified"
                rec.pop("reviewed", None)
                _with_trace(rec, f"Not verified since a re-check on {today}: the support check says unclear (support verdict by {reviewer}).")
                result.demoted.append(fact_id)
                touched.setdefault(fact_file.rel, fact_file)
            else:
                result.skipped[fact_id] = "the support check says unclear"
            continue
        if not keyed[fact_id]:
            result.skipped[fact_id] = ("no review key: a supports verdict counts only with the key of the record's support sheet line "
                                       "(run support-sheet --facts and have the record re-checked)")
            continue
        length = excerpt_problem(str(rec.get("excerpt", "")))
        if length:
            result.skipped[fact_id] = length
            continue
        url = str((rec.get("source") or {}).get("url", ""))
        if url not in pages:
            try:
                pages[url] = fetch_page(url, cache_dir, today, opener)
            except FetchError:
                pages[url] = None
        page = pages[url]
        if page is None or not find_excerpt(page.text, str(rec.get("excerpt", ""))):
            result.skipped[fact_id] = "the excerpt was not found on the page today"
            continue
        latest = date.fromisoformat(page.fetched) + timedelta(days=periods[rec["volatility"]])
        old_accessed, old_recheck = _parse_date(rec.get("accessed")), _parse_date(rec.get("recheck_by"))
        if (old_accessed and old_recheck and old_recheck < old_accessed + timedelta(days=periods[rec["volatility"]])
                and old_recheck >= date.fromisoformat(today)):
            latest = min(latest, old_recheck)           # a deliberately shortened deadline that has not passed is kept
        rec["status"] = "verified"
        rec["accessed"] = page.fetched
        rec["recheck_by"] = latest.isoformat()
        rec["reviewed"] = review
        _with_trace(rec, f"Verified on a second check on {page.fetched} (support verdict by {reviewer}).")
        result.confirmed.append(fact_id)
        touched.setdefault(fact_file.rel, fact_file)
    rule_errors_before = _rule_errors(root) if touched else set()
    originals = {root / rel: (root / rel).read_text(encoding="utf-8") for rel in touched}
    try:
        for rel, fact_file in touched.items():
            (root / rel).write_text(yaml.safe_dump(fact_file.records, sort_keys=False, allow_unicode=True, width=10000, default_flow_style=False),
                            encoding="utf-8", newline="\n")
        findings, _ = register_findings(root, "L18")
        if findings:
            raise MergeError(f"the register fails its own checks after the change: {findings[0].text()}")
        # A confirmed fact must not bring a register-rule error of its own. A rejection or demotion is recorded even when a record
        # that rests on the fact now fails L18: that record needs re-research, and the linter reports it.
        new_errors = sorted(m for m in _rule_errors(root) - rule_errors_before if m.split(":")[0] in result.confirmed) if touched else []
        if new_errors:
            raise MergeError(f"the register fails its own checks after the change (lint L18): {new_errors[0]}")
    except BaseException:
        for path, old in originals.items():
            path.write_text(old, encoding="utf-8", newline="\n")
        raise
    return result


def _parse_date(text) -> date | None:
    try:
        return date.fromisoformat(str(text))
    except ValueError:
        return None


def historical_rejections(root: Path) -> list[tuple[str, str]]:
    """(fact ID, register file) of every `unverified` register record whose note records a `does-not-support` verdict from before
    the `rejected` status existed. A report for the owner's migration to `rejected` with an audit note: this tool changes nothing.
    Such a record can be verified only by a fresh keyed `supports` verdict, and its note is kept."""
    out = []
    for fact_file in read_fact_files(root):
        if fact_file.example:
            continue
        for item in fact_file.records or []:
            if isinstance(item, dict) and item.get("status") == "unverified" and HISTORICAL_REJECTION in str(item.get("note", "")):
                out.append((str(item.get("id")), fact_file.rel))
    return out
