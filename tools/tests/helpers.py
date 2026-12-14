"""Shared test helpers: build a small throw-away library tree from the real spec files."""
from __future__ import annotations

import re
import shutil
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

FACT_A = """- id: F-AZ-001
  kind: status
  subject: {name: Azure Service Bus, type: service}
  claim: Azure Service Bus is a current, fully managed message broker.
  value: Current and fully managed
  source: {type: microsoft, url: "https://learn.microsoft.com/en-us/azure/service-bus-messaging/service-bus-messaging-overview", publisher: Microsoft}
  accessed: 2026-12-08
  excerpt: Azure Service Bus is a fully managed enterprise message broker with message queues and publish-subscribe topics.
  status: verified
  volatility: semi-stable
  recheck_by: 2027-06-06
- id: F-AZ-004
  kind: limit
  subject: {name: Example limit, type: feature}
  claim: Example limit claim.
  value: 100 per second
  source: {type: standard, url: "https://standards.example.org/doc", publisher: Example body}
  accessed: 2026-01-01
  excerpt: The limit is one hundred per second.
  status: unverified
  volatility: volatile
  recheck_by: 2026-04-01
"""

SKILL_FM = "---\nname: example-skill\ndescription: Use when you must choose an example thing for a test.\n---\n"
SKILL_BODY = "# Example\n\nBroker status: {{F:F-AZ-001}}.\n"
SIDECAR = "id: A3\ntitle: Example\nfact_ids:\n  - F-AZ-001\n"
COMMON = "# Library common\n\nShared rules.\n"


_VERIFIED_ALIAS = re.compile(r"^(\s+)status: verified\n(\s+)fact_id: F-[A-Z]+-\d+$", re.M)


def tree_aliases() -> str:
    """The real alias map for a test tree. A verified entry's `fact_id` names a record of the real register, which a test tree
    does not hold (lint rule L18 checks alias fact_id targets), so such entries become unverified with no fact_id. Fails loudly
    if an entry with a fact_id is written in a shape this does not catch."""
    import yaml
    text = _VERIFIED_ALIAS.sub(r"\1status: unverified\n\2fact_id: null", (REPO / "facts" / "aliases.yml").read_text(encoding="utf-8"))
    left = [e.get("current") for e in yaml.safe_load(text).get("aliases", []) if isinstance(e, dict) and e.get("fact_id")]
    if left:
        raise AssertionError(f"tests/helpers.tree_aliases: alias entries still name a register fact: {left}")
    return text


class TreeCase(unittest.TestCase):
    """Each test gets a fresh tree under a temp folder with the real vocabulary and schemas copied in, and the real alias map
    without register fact links (`tree_aliases`)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="lib-"))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.src = self.tmp / "src"
        for rel in ("spec/vocabulary.yml", "spec/skill-frontmatter.schema.json", "spec/skill-meta.schema.json",
                    "spec/inventory.schema.json", "facts/fact.schema.json"):
            self.put(rel, (REPO / rel).read_text(encoding="utf-8"))
        self.put("facts/aliases.yml", tree_aliases())
        self.put("facts/az.yml", FACT_A)
        self.put("common/library-common.md", COMMON)
        self.put("skills/example-skill/SKILL.md", SKILL_FM + SKILL_BODY)
        self.put("skills/example-skill/skill.meta.yml", SIDECAR)

    def put(self, rel: str, text: str) -> Path:
        p = self.src / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8", newline="\n")
        return p

    def read(self, base: Path, rel: str) -> str:
        return (base / rel).read_text(encoding="utf-8")


SKELETON_SLUG = "azure-integration-messaging"


class SkeletonCase(TreeCase):
    """A tree holding the real skeleton skill, the catalogue and the example facts: a known-good skill to mutate."""

    def setUp(self):
        super().setUp()
        shutil.rmtree(self.src / "skills" / "example-skill")
        self.put("facts/az.yml", "[]\n")
        for f in (REPO / "facts" / "examples").glob("*.yml"):
            text = f.read_text(encoding="utf-8")
            if not f.name.startswith("invalid-"):  # one-word values keep the rendered skeleton inside the body budget
                text = re.sub(r"^value:.*$", "value: v", text, count=1, flags=re.M)
            self.put(f"facts/examples/{f.name}", text)
        self.put("spec/decision-catalogue.md", (REPO / "spec" / "decision-catalogue.md").read_text(encoding="utf-8"))
        self.put(f"skills/{SKELETON_SLUG}/SKILL.md", (REPO / "spec/skeleton/SKILL.md").read_text(encoding="utf-8"))
        self.put(f"skills/{SKELETON_SLUG}/skill.meta.yml", (REPO / "spec/skeleton/skill.meta.yml").read_text(encoding="utf-8"))
        self.skill = self.src / "skills" / SKELETON_SLUG

    def edit(self, rel: str, fn):
        p = self.src / rel
        p.write_text(fn(p.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")

    def edit_skill(self, fn):
        self.edit(f"skills/{SKELETON_SLUG}/SKILL.md", fn)

    def edit_meta(self, fn):
        self.edit(f"skills/{SKELETON_SLUG}/skill.meta.yml", fn)

    def lint(self, rule: str, release: bool = False, today: str = "2026-12-09"):
        from datetime import date
        from tools.library.lint import run
        return run(self.src, release=release, today=date.fromisoformat(today), only={rule})

    def pad_body_to(self, words: int):
        """Append filler to the skill body so its rendered word count is exactly `words`."""
        from tools.library.lint.util import rendered_words
        from tools.library.lint import Context
        ctx = Context(self.src)
        sk = ctx.skills[0]
        have = rendered_words(ctx, sk.body, "x")
        self.edit_skill(lambda s: s.rstrip("\n") + "\n\n" + " ".join(["filler"] * (words - have)) + "\n")
