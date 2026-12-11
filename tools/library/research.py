"""Research tooling for the facts register (M1): fetch a page as raw text, prove that an excerpt is on it, merge a batch of new facts.

A fact is `verified` only when (1) its excerpt is found in the raw text of the page, fetched by script on the access date, and
(2) a separate reviewer confirmed that the excerpt supports the claim (`spec/facts-schema.md`). A summarising fetch tool cannot give (1).

Batch file: a YAML list of fact records written by a researcher. Each record is a register record without `id`, plus `local_id`
(unique in the batch) and `area` (a vocabulary fact area). `verify_records` adds `check` (`excerpt_found`, `fetched`, `reason`);
`merge_records` assigns IDs, decides the status and appends the records to `facts/<area>.yml`. A `see_fact` of the form `local:<id>`
is rewritten to the assigned ID. Batches and the page cache live under `docs/evidence-local/`, which Git ignores and neither the
linter nor the render build reads."""
from __future__ import annotations

import copy
import hashlib
import html.parser
import json
import re
import unicodedata
import urllib.request
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse

import yaml

from .factcheck import register_findings
from .loaders import load_vocabulary, read_fact_files

TIMEOUT = 30
MAX_BYTES = 8 * 1024 * 1024
MIN_EXCERPT_WORDS = 5
MAX_EXCERPT_WORDS = 25
USER_AGENT = "Mozilla/5.0 (compatible; library-research-fetch)"
SUPPORT_VERDICTS = ("supports", "does-not-support", "unclear")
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


def find_excerpt(page_text: str, excerpt: str) -> bool:
    needle = normalise(excerpt)
    return bool(needle) and needle in page_text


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
    places: list[int] = []
    at = page.text.find(needle) if page and needle else -1
    while at >= 0:
        places.append(at)
        at = page.text.find(needle, at + len(needle))
    shown = [f"{page.text[max(0, at - width):at]}[[{needle}]]{page.text[at + len(needle):at + len(needle) + width]}" for at in places]
    if len(shown) == 1:
        return shown[0]
    return " ".join(f"({n} of {len(shown)}) {text}" for n, text in enumerate(shown, 1))


def support_sheet(records: list[dict], context: int = 0, cache_dir: Path | None = None, today: str = "", opener=None) -> str:
    """What the support checker reads, one line per record whose excerpt was found: local ID, claim and excerpt. With `context`
    (characters), a fourth column holds the page text around the excerpt, so a table row or a sentence that depends on its
    heading can be judged where it stands. The excerpt stays the proof that the text is on the page; the context only lets the
    checker read it as the page does."""
    lines = []
    pages: dict = {}
    for rec in records:
        if (rec.get("check") or {}).get("excerpt_found"):
            line = f"{rec['local_id']} | {' '.join(str(rec['claim']).split())} | {' '.join(str(rec['excerpt']).split())}"
            if context:
                line += f" | {_context(rec, pages, cache_dir, today, opener, context)}"
            lines.append(line)
    return "\n".join(lines) + ("\n" if lines else "")


# ---------------------------------------------------------------- merge

@dataclass
class MergeResult:
    ids: dict[str, str]
    files: list[str]
    verified: int
    unverified: int


def support_entries(support: dict) -> dict[str, tuple[str, str]]:
    """Each key of a support file with its (verdict, reviewer). Every entry is a mapping `{verdict: ..., reviewer: ...}` with
    a verdict of `supports`, `does-not-support` or `unclear` and a non-empty reviewer, and nothing else (F-021; owner decision
    OD24 item 5c: a bare verdict string is no longer accepted). Raises MergeError, one line, on the first entry that is not valid,
    before anything is written."""
    out: dict[str, tuple[str, str]] = {}
    for key, entry in support.items():
        if isinstance(entry, str):
            raise MergeError(f"support entry {key}: a bare verdict is not accepted; give {{verdict: ..., reviewer: ...}}, naming who made the check")
        if not isinstance(entry, dict):
            raise MergeError(f"support entry {key}: give a mapping of verdict and reviewer")
        extra = sorted(str(k) for k in set(entry) - {"verdict", "reviewer"})
        if extra:
            raise MergeError(f"support entry {key}: unknown field {extra[0]!r} (the fields are verdict and reviewer)")
        reviewer = entry.get("reviewer")
        if not isinstance(reviewer, str) or not reviewer.strip():
            raise MergeError(f"support entry {key}: a verdict needs a reviewer (who made the check)")
        verdict = entry.get("verdict")
        if verdict not in SUPPORT_VERDICTS:
            raise MergeError(f"support entry {key}: verdict {verdict!r} is not one of {', '.join(SUPPORT_VERDICTS)}")
        out[key] = (verdict, " ".join(reviewer.split()))
    return out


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

    A record is verified only when its excerpt passes the 5 to 25 word rule, the excerpt was found, and the support verdict says
    `supports`. The batch's check block is read strictly (`_read_check`); with `recheck` the pages are read again (through the
    per-day cache) and the batch's check blocks are ignored."""
    vocab = load_vocabulary(root)
    areas = list(vocab["fact_ids"]["areas"])
    periods = {c["class"]: c["recheck_days"] for c in vocab["volatility_classes"]["classes"]}
    verdicts = {key: verdict for key, (verdict, _) in support_entries(support).items()}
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
    existing = {_key(item) for f in read_fact_files(root) for item in (f.records or []) if isinstance(item, dict)}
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
    verified = 0
    for rec in records:
        local = rec["local_id"]
        body = copy.deepcopy(rec)
        check = body.pop("check", None)
        if recheck:
            check = rechecked[local]
        body.pop("local_id")
        area = body.pop("area")
        _rewrite_links(body, ids, f"record {local}")
        found, fetched, why = _read_check(check, today)
        excerpt = body.get("excerpt")
        length = excerpt_problem(excerpt) if isinstance(excerpt, str) else "the excerpt is missing"
        if found and length:
            found, why = False, length
        if body.get("status") == "assumption":
            if not body.get("note"):
                raise MergeError(f"record {local}: an assumption needs a note saying what is assumed and why")
        elif found and verdicts.get(local) == "supports":
            body["status"] = "verified"
            body["accessed"] = fetched
            verified += 1
        else:
            body["status"] = "unverified"
            if found:
                why = f"the support check says {verdicts.get(local, 'nothing: it was not run')}"
            body["note"] = (body["note"] + " " if body.get("note") else "") + f"Not verified: {why}."
        if not body.get("accessed"):
            raise MergeError(f"record {local}: no accessed date")
        if body.get("volatility") not in periods:
            raise MergeError(f"record {local}: volatility {body.get('volatility')!r} is not one of {', '.join(periods)}")
        try:
            body["recheck_by"] = (date.fromisoformat(body["accessed"]) + timedelta(days=periods[body["volatility"]])).isoformat()
        except (ValueError, TypeError):
            raise MergeError(f"record {local}: accessed {body.get('accessed')!r} is not a date (YYYY-MM-DD)") from None
        new_by_area.setdefault(area, []).append({"id": ids[local], **body})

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
    except BaseException:
        for path, old in originals.items():
            if old is None:
                path.unlink(missing_ok=True)
            else:
                path.write_text(old, encoding="utf-8", newline="\n")
        raise
    return MergeResult(ids, written, verified, len(records) - verified)


# ---------------------------------------------------------------- confirm

_NOT_VERIFIED = re.compile(r"\s*Not verified: the support check says (?:does-not-support|unclear|nothing: it was not run)\.")


@dataclass
class ConfirmResult:
    confirmed: list[str]
    skipped: dict[str, str]          # fact ID -> why it stayed as it was


def confirm_facts(root: Path, support: dict, cache_dir: Path | None, today: str, opener=None) -> ConfirmResult:
    """Make `unverified` facts `verified` when a later support check (with page context) says `supports`, the excerpt passes the
    5 to 25 word rule and it is still on the page today. The note keeps a trace of the second check: its date and the reviewer
    (F-021). All or nothing: the register is restored if it fails its own checks. Raises MergeError."""
    vocab = load_vocabulary(root)
    periods = {c["class"]: c["recheck_days"] for c in vocab["volatility_classes"]["classes"]}
    entries = support_entries(support)
    files = [f for f in read_fact_files(root) if not f.example and isinstance(f.records, list)]
    index = {item["id"]: (f, item) for f in files for item in f.records if isinstance(item, dict) and isinstance(item.get("id"), str)}
    unknown = sorted(set(support) - set(index))
    if unknown:
        raise MergeError(f"{unknown[0]} is not in the register")
    confirmed: list[str] = []
    skipped: dict[str, str] = {}
    pages: dict[str, Page | None] = {}
    touched: dict[str, object] = {}
    for fact_id, (verdict, reviewer) in entries.items():
        fact_file, rec = index[fact_id]
        if rec.get("status") != "unverified":
            skipped[fact_id] = f"status is {rec.get('status')}, not unverified"
            continue
        if verdict != "supports":
            skipped[fact_id] = f"the support check says {verdict}"
            continue
        length = excerpt_problem(str(rec.get("excerpt", "")))
        if length:
            skipped[fact_id] = length
            continue
        url = str((rec.get("source") or {}).get("url", ""))
        if url not in pages:
            try:
                pages[url] = fetch_page(url, cache_dir, today, opener)
            except FetchError:
                pages[url] = None
        page = pages[url]
        if page is None or not find_excerpt(page.text, str(rec.get("excerpt", ""))):
            skipped[fact_id] = "the excerpt was not found on the page today"
            continue
        rec["status"] = "verified"
        rec["accessed"] = page.fetched
        rec["recheck_by"] = (date.fromisoformat(page.fetched) + timedelta(days=periods[rec["volatility"]])).isoformat()
        note = _NOT_VERIFIED.sub("", str(rec.get("note", ""))).strip()
        trace = f"Verified on a second check on {page.fetched}" + f" (support verdict by {reviewer})" + "."
        rec["note"] = f"{note} {trace}" if note else trace
        confirmed.append(fact_id)
        touched.setdefault(fact_file.rel, fact_file)
    originals = {root / rel: (root / rel).read_text(encoding="utf-8") for rel in touched}
    try:
        for rel, fact_file in touched.items():
            (root / rel).write_text(yaml.safe_dump(fact_file.records, sort_keys=False, allow_unicode=True, width=10000, default_flow_style=False),
                            encoding="utf-8", newline="\n")
        findings, _ = register_findings(root, "L18")
        if findings:
            raise MergeError(f"the register fails its own checks after the change: {findings[0].text()}")
    except BaseException:
        for path, old in originals.items():
            path.write_text(old, encoding="utf-8", newline="\n")
        raise
    return ConfirmResult(confirmed, skipped)
