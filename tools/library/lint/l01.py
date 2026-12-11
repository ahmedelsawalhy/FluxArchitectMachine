"""L01 Structure and size: body sections in order; size budgets. The common file (about 900 words) and `spec/skill-format.md`
(about 1,500 words) are advisory (owner decision OD22), and so are the skill body (about 1,200 words), a reference (about
1,500) and a per-decision reference (about 450) (owner decision OD23 item (f)): above their guide they warn at any size, with
the measured count and the guide, and never fail; nothing is shortened to fit. The service card range (150 to 250 words) keeps
its 10% warn band and fails beyond it. A skill's sidecar `size_waiver` (set only by an owner decision recorded in tracker.yml) turns
that card error into a warning that gives the waiver's reason, for the cards it names; an incomplete waiver changes nothing and
the error says why. The waivers used are returned for the lint summary."""
from __future__ import annotations

import re

import yaml

from . import Result
from ..findings import Finding, ERROR, WARN
from ..loaders import load_yaml_text
from ..words import count_words
from .util import headings, rendered_words, size_finding

ID = "L01"
RELEASE_ONLY = False

SECTIONS = ["Inputs", "Decisions", "Residency check", "Appraisal", "Output", "Done check", "Escalate when", "Capability switch"]
DECISION_REF = re.compile(r"^D-[A-Z0-9]+-[0-9]{2}\.md$")
COMMON_WORDS = 900               # advisory (OD22)
SKILL_FORMAT_REL, SKILL_FORMAT_WORDS = "spec/skill-format.md", 1500     # advisory (OD22)
BODY_WORDS, REFERENCE_WORDS, DECISION_REF_WORDS = 1200, 1500, 450      # advisory (OD23 item (f))
CARD_LOW, CARD_HIGH = 150, 250                                         # an error beyond 10%, unless a size waiver covers the card
OWNER_DECISION = re.compile(r"^OD[0-9]+$")
TRACKER = "tracker.yml"


def _advisory(f: Finding | None) -> Finding | None:
    """An advisory size finding is a warning at any size: measured and reported, never a reason to cut text."""
    return f and Finding(f.rule, f.file, f.line, WARN, f.message)


def _recorded_decisions(ctx) -> tuple[set[str] | None, str]:
    """The owner decision IDs in tracker.yml, or (None, why they cannot be read)."""
    path = ctx.root / TRACKER
    if not path.is_file():
        return None, f"{TRACKER} is missing, so its owner decision cannot be confirmed"
    try:
        data = load_yaml_text(ctx.read(path))
    except yaml.YAMLError:
        return None, f"{TRACKER} is not valid YAML, so its owner decision cannot be confirmed"
    entries = data.get("owner_decisions") if isinstance(data, dict) else None
    if not isinstance(entries, list):
        return None, f"{TRACKER} has no owner_decisions list, so its owner decision cannot be confirmed"
    return {str(e["id"]) for e in entries if isinstance(e, dict) and "id" in e}, ""


def _waiver_problem(waiver: dict, ctx, decisions: tuple[set[str] | None, str]) -> str | None:
    """Why a size waiver cannot be used, or None when it is complete and its owner decision is recorded."""
    if waiver.get("rule") != ID:
        return f"its rule is {waiver.get('rule')!r}, not {ID}"
    reason = waiver.get("reason")
    if not isinstance(reason, str) or not reason.strip() or "\n" in reason.strip():
        return "it gives no one-line reason"
    od = waiver.get("owner_decision")
    if not isinstance(od, str) or not OWNER_DECISION.match(od):
        return "it cites no owner decision (ODnn)"
    recorded, why = decisions
    if recorded is None:
        return why
    if od not in recorded:
        return f"{od} is not an owner decision recorded in {TRACKER}"
    return None


def _card_waivers(ctx) -> dict[str, list[tuple[str, dict, str | None]]]:
    """Card path (references/azure-services/<service>.md) -> [(skill slug, waiver, problem or None)] for each sidecar waiver naming it."""
    out: dict[str, list[tuple[str, dict, str | None]]] = {}
    decisions = None
    for sk in ctx.skills:
        waiver = (sk.meta or {}).get("size_waiver")
        if not isinstance(waiver, dict) or not isinstance(waiver.get("files"), list):
            continue
        if decisions is None:
            decisions = _recorded_decisions(ctx)
        problem = _waiver_problem(waiver, ctx, decisions)
        for name in waiver["files"]:
            if isinstance(name, str):
                out.setdefault(f"references/{name}", []).append((sk.slug, waiver, problem))
    return out


def _card_finding(f: Finding | None, rel: str, waivers: dict, used: dict[str, list[str]]) -> Finding | None:
    """A card error becomes a warning under the first usable waiver naming the card; an unusable one is named in the error."""
    if f is None or f.severity != ERROR or rel not in waivers:
        return f
    for slug, waiver, problem in sorted(waivers[rel], key=lambda w: (w[2] is not None, w[0])):
        if problem is None:
            used.setdefault(slug, []).append(rel)
            return Finding(f.rule, f.file, f.line, WARN, f"{f.message}; size waiver ({waiver['owner_decision']}): {waiver['reason'].strip()}")
    notes = "; ".join(f"the size waiver of {slug} does not apply: {problem}" for slug, _, problem in sorted(waivers[rel], key=lambda w: w[0]))
    return Finding(f.rule, f.file, f.line, ERROR, f"{f.message}; {notes}")


def _section_bodies(body: str) -> dict[str, str]:
    marks = headings(body, 2)
    lines = body.split("\n")
    out = {}
    for n, (title, line) in enumerate(marks):
        end = marks[n + 1][1] - 1 if n + 1 < len(marks) else len(lines)
        out[title] = "\n".join(lines[line:end]).strip()
    return out


def check(ctx) -> Result:
    res = Result()
    for sk in ctx.skills:
        rel = f"{sk.rel}/SKILL.md"
        if not sk.skill_text:
            res.findings.append(Finding(ID, sk.rel, 0, ERROR, "skill folder has no SKILL.md"))
            continue
        res.checked += 1
        titles = [t for t, _ in headings(sk.body, 2)]
        positions = []
        for name in SECTIONS:
            if name not in titles:
                res.findings.append(Finding(ID, rel, 0, ERROR, f"missing section '{name}'"))
            else:
                positions.append(titles.index(name))
        if positions != sorted(positions):
            res.findings.append(Finding(ID, rel, 0, ERROR, "body sections are out of order"))
        for name, text in _section_bodies(sk.body).items():
            if name in SECTIONS and not text:
                res.findings.append(Finding(ID, rel, 0, ERROR, f"section '{name}' is empty: give a line pointing to the common file"))
        f = _advisory(size_finding(ID, rel, rendered_words(ctx, sk.body, rel), "skill body", BODY_WORDS))
        if f:
            res.findings.append(f)
        for ref in sk.reference_files:
            rrel = ctx.rel(ref)
            res.checked += 1
            budget = DECISION_REF_WORDS if DECISION_REF.match(ref.name) else REFERENCE_WORDS
            f = _advisory(size_finding(ID, rrel, rendered_words(ctx, ctx.read(ref), rrel), "reference", budget))
            if f:
                res.findings.append(f)
    common = ctx.common_path()
    if common.is_file():
        res.checked += 1
        f = _advisory(size_finding(ID, ctx.rel(common), rendered_words(ctx, ctx.read(common), ctx.rel(common)), "common file", COMMON_WORDS))
        if f:
            res.findings.append(f)
    skill_format = ctx.root / SKILL_FORMAT_REL
    if skill_format.is_file():
        res.checked += 1
        f = _advisory(size_finding(ID, SKILL_FORMAT_REL, count_words(ctx.read(skill_format)), "skill format", SKILL_FORMAT_WORDS))
        if f:
            res.findings.append(f)
    waivers = _card_waivers(ctx)
    for ref in ctx.shared_reference_files():
        rrel = ctx.rel(ref)
        res.checked += 1
        words = rendered_words(ctx, ctx.read(ref), rrel)
        if "azure-services" in ref.parts:
            f = _card_finding(size_finding(ID, rrel, words, "service card", CARD_HIGH, low=CARD_LOW), rrel, waivers, res.waivers)
        elif DECISION_REF.match(ref.name):
            f = _advisory(size_finding(ID, rrel, words, "per-decision reference", DECISION_REF_WORDS))
        else:
            f = _advisory(size_finding(ID, rrel, words, "reference", REFERENCE_WORDS))
        if f:
            res.findings.append(f)
    return res
