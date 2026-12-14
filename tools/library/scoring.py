"""Scenario scores, the win rule, the not-worth-keeping checks, grader calibration and the trigger test (`spec/test-method.md`
sections 3, 4, 5 and 7). Commands: `scenario-score`, `trigger-sheet` and `trigger-score` (`tools/library/commands/scoring_cmd.py`).

Graded scores file (input of `scenario-score`): a YAML list of grade records, one per grade of one answer. A folder argument
reads every `*.yml` file in it. Fields, all required except `notes`:

    - run: R-P5-01-w1            # run ID: one answer; every grade of that answer uses the same ID
      scenario: SC-P5-01
      skill: P5                  # the skill under test
      condition: with            # with | without
      pass: 1                    # grading pass, a whole number from 1
      grader: sonnet             # sonnet | opus
      scores: {d1: 4, d2: 2, d3: n/a, d4: 1, d5: 2}   # rubric points (d1 0-4, d2 to d5 0-2); only d3 may be n/a
      disqualified: false        # a disqualifier needs d1 = 0
      notes: free text

Load file (`--load`, for check 4): a YAML list of `{skill, task, load_tokens, budget}`, for example
`{skill: P5, task: TT-04, load_tokens: 8450, budget: 8000}`; `task` is a typical task or an S3 step, as measured (section 6).

Trigger files (input of `trigger-sheet`): `tests/triggers/<skill id>.yml` as section 5 lays out (`positive:` and `negative:`
lists of a prompt string or `{prompt, near_miss_of: <skill id>}`). `trigger-sheet` writes two files. The sheet, which the
tester sees, is `{batch_size, prompts: [{id, batch, prompt}]}` in shuffled order, with no skill, label or seed in it. The labels
file, held apart, is `{seed, batch_size, sources, items: {<id>: {skill, label, prompt, near_miss_of?}}}`, where `label` is
`should-trigger` or `should-not-trigger`. The tester's results file (input of `trigger-score`) maps each sheet ID to the one
skill or context pack ID the tester would load, or `none`: `{TP-001: P5, TP-002: none}`.

Scenario files (`--scenarios`, default `tests/scenarios` under the root): `<scenario ID>.md` is read for its `id`, `skills`
and `tier` header lines with the scenario tools' own reader (`scenarios.read_header`; a repeated line is refused). A tier
other than Sonnet or Opus, a file whose `id` names another scenario, or a graded typical task whose `skills` line does not list
the grade's skill is bad input; a missing file leaves the tier unchecked, which makes the skill incomplete. A grade's
`scenario` must be a scenario ID (checked before it names a file), and an `SC-<skill>-<nn>` scenario belongs to its skill.

The experiment (which scenarios each scored skill's verdict needs): with `--manifest FILE`, a YAML mapping of skill ID to the
scenario IDs it holds (every graded skill and scenario must be listed); otherwise every `SC-<skill>-<nn>.md` in the scenario
folder. A listed scenario with no runs makes the skill incomplete, so leaving out a losing scenario cannot give a win.

Verdicts (the test-method change of 2026-12-14, owner decision OD39 items 1 and 3, section 4 of the method). A skill's `win` is
one of:

- `incomplete` when the evidence is thin, whatever the figures say: fewer than three runs (`RUNS_NEEDED`) in any scenario and
  condition of the experiment, none included; a calibration sample with fewer answers than it needs or without both
  conditions (Sonnet-graded skills only; no sample at all counts); a scenario whose grades do not follow its file's tier (a
  Sonnet-tier scenario needs a Sonnet grade on every run; an Opus-tier scenario takes no Sonnet grade; a scenario with no file
  cannot be checked); or a calibration that fails while Opus has not re-graded every answer (section 3 requires that
  re-grade before a verdict). The report lists every reason. The rules are still computed and shown, for investigation, but no
  win and no fail is reported: `win` and `without_d5.win` are `incomplete`, and checks 1 to 3 are `incomplete` (check 4 does
  not depend on grades and is reported as usual). A cell with no runs has no mean; the rules use the scenarios that have both
  conditions, and with none rule 1 is undecided.
- `no` when any rule fails; `inconclusive` when no rule fails and rule 1 is within one SE of M; `undecided` when rule 1 has no
  M (no SE and no `--margin`); otherwise `yes`.

Rule 1: the mean difference is at least M, except that a mean difference whose distance from M is at most one SE (|difference
- M| <= SE, the skill's SE as below, also when `--margin` gives M) is `inconclusive`, neither a pass nor a fail. That SE is the
per-scenario SE that M is built from (the root mean square of the scenario SEs), not the SE of the mean over k scenarios
(about SE / sqrt(k)); the band is a conservative decision convention, not a confidence interval. With SE 0 only a difference
exactly at M is inconclusive; a given M (`--margin`) below 10 is refused. Rule 2: on no scenario does with trail without by more than `REGRESSION_TOLERANCE`
(10 points, fixed, independent of M). Rule 3: dimension 4 is never lower with than without (per scenario), and the with
condition has no disqualifier hit at all (an absolute condition: one hit fails, however many without has).

Behaviour chosen where the method is silent (each is the smallest reading consistent with sections 3 to 7):

- Run score. Points gained / points available x 100; d3 n/a leaves 10 points. When one grader graded a run in several passes,
  the run score is the mean of those grades. Every grade of one scenario must agree on whether d3 is n/a.
- Scoring grader, per skill. A run is scored by its Sonnet grades; a run with no Sonnet grade (an Opus-tier scenario; in a
  Sonnet-tier scenario that makes the skill incomplete) by its Opus grades. When every Sonnet-graded run of the skill also has an Opus grade (the full Opus re-grade of section 3), the
  Opus grades score every run. A run is a disqualifier hit when any of its scoring grades records one.
- Grader variance is pooled across skills (plan T1): half the mean of (Sonnet run score - Opus run score) squared over every
  run that has both grades, of any skill whose evidence is complete. The pairs of a skill with an evidence gap (runs,
  scenarios, sample, tiers) stay out, so they cannot move another skill's SE and M; a skill awaiting its full re-grade stays in
  (its disagreement is grader noise, and leaving it out would narrow other margins). The report names the skills used and left
  out. With no such run it is not available, and SE uses run-to-run variance alone.
- Run-to-run variance, per skill: the within-condition sample variance pooled over every scenario and condition of the skill,
  weighted by degrees of freedom (n - 1 per scenario and condition). A single-run condition adds nothing and borrows the pooled
  value. With no degrees of freedom at all SE cannot be computed and rule 1 is undecided, unless `--margin` is given (rule 2
  needs no SE).
- SE. For one scenario, SE^2 = (run variance + grader variance) x (1/n_with + 1/n_without), the standard error of the
  difference between two run means whose single-run variance has both parts. The skill's SE is the root mean square of its
  scenario SEs (with three runs per condition everywhere it is the SE of the difference between two three-run means). One
  M = max(10, 2 SE) per skill is used in rule 1 (rule 2 has its own fixed tolerance). Adding the run-to-run variance and the pooled grader variance may
  count grader noise twice, because the run-to-run variance already contains whatever the grader contributes, and so it gives
  a wider margin than the M0b trial (20.4 against 18.8 on that trial's figures). That is the owner's deliberate choice (owner
  decision OD24 item 3), recorded as a test-method change in `spec/test-method.md` section 4; it is not to be corrected
  without a new owner decision. `--margin` applies a given M (the M in force) and still reports the
  computed one.
- Win rule 1 compares the unweighted mean over scenarios of (with mean - without mean) with M. Rule 3 is applied per scenario
  for dimension 4 (the with mean of d4 is never below the without mean) and over the skill for disqualifier hits.
- Check 3 re-scores every run without d5 (points available drop by 2), recomputes the grader variance, SE and M the same way
  (or keeps a given M) and re-applies the win rule; it applies only when the skill wins with d5, and is `inconclusive` when
  the win without d5 is. When it fires it names the rules that changed and the mean d5 advantage of with; where d5 gave with no
  advantage (the change comes from the smaller points available, for example a rule 2 regression growing from -10 to -12.5)
  it says so and claims no citation-driven gain, for the owner to judge.
- Calibration status: `not applicable` (no Sonnet-graded answer), `no sample`, `fails` (a limit is broken, even on a short
  sample: Opus re-grades every answer either way), `incomplete` (no limit broken, but the sample is short or lacks a
  condition), or `passes`. Per-dimension calibration (on d1 and d4) is deferred to the M2 coherence review (OD39).
- Check 4 compares each `--load` row for the skill with its budget (above the budget fires). It is reported for the owner to
  decide and is never by itself a reason to trim or withhold (OD14). Without `--load` it is "not checked".
- Calibration, per skill, on the runs that have both grades. The sample needs 25% of the skill's Sonnet-graded runs, rounded
  up, with both conditions present; a shortfall is noted. Signed differences are Sonnet minus Opus. A grader's disqualifier
  decision for a run is "any of its grades records one". A failed calibration without the full Opus re-grade marks the skill
  provisional and withholds its verdict (`incomplete`) until the re-grade is on file. Every paired run counts as the sample:
  the grades carry no record of which answers were drawn, so a later partial re-grade can change the outcome (a known limit
  until the drawn sample is recorded). The same figures pooled across skills are reported, and decide nothing.
- Trigger pass rule for a skill with other than 10 and 10 prompts: at least 90% of positives (rounded up) and at most 10% of
  negatives (rounded down) load the skill; a count other than 10, or fewer than 6 near misses, is warned by `trigger-sheet`.
  A negative that loads its `near_miss_of` owner, or none, is correct. A prompt of another skill that chose this skill is
  listed but does not count in its pass rule.
- Input order never changes a trigger sheet: files are read in skill ID order, positives before negatives, before the
  seeded shuffle. Without `--seed` a seed is drawn and printed, and recorded in the labels file.
- Exit codes: 0 when a report is produced, whatever it says; 2 for bad input, with a one-line reason."""
from __future__ import annotations

import math
import random
import re
import statistics
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .loaders import LoadError, load_yaml_text, read_text
from .patterns import SKILL_ID, VOCABULARY
from .scenarios import RUNS_PER_CONDITION, SCENARIO_ID, ScenarioError, read_header
from .specs import HAIKU_MESSAGE, TIERS

EPS = 1e-9
START_MARGIN = 10.0
REGRESSION_TOLERANCE = 10.0                # rule 2, fixed and independent of M (OD39 item 3b)
RUNS_NEEDED = RUNS_PER_CONDITION           # per scenario and condition (section 2)
SCENARIO_FOLDER = "tests/scenarios"
MAX_POINTS = {"d1": 4, "d2": 2, "d3": 2, "d4": 2, "d5": 2}
DIMENSIONS = tuple(MAX_POINTS)
CONDITIONS = ("with", "without")
GRADERS = ("sonnet", "opus")
GRADE_FIELDS = {"run", "scenario", "skill", "condition", "pass", "grader", "scores", "disqualified"}
OPTIONAL_FIELDS = {"notes"}
NOT_APPLICABLE = "n/a"
WITHOUT_HIGH = 90.0                        # check 2
CAL_MAD, CAL_GAP = 5.0, 3.0                # section 3 calibration limits (assumptions)
SAMPLE_SHARE = 0.25
TRIGGER_POSITIVES, TRIGGER_NEGATIVES, TRIGGER_NEAR = 10, 10, 6
SKILL_RE = re.compile(rf"^{SKILL_ID}$")


class ScoringError(ValueError):
    """Bad input: one line naming the file or record and what is wrong. The command prints it and exits 2."""


# ---------------------------------------------------------------- reading

def read_yaml(path: Path):
    if not path.is_file():
        raise ScoringError(f"{path.name}: file does not exist")
    text = read_text(path)
    try:
        return load_yaml_text(text)
    except yaml.YAMLError as exc:
        raise ScoringError(f"{path.name}: not valid YAML ({str(exc).splitlines()[0]})") from None


def yaml_files(paths: list[Path]) -> list[Path]:
    out = []
    for p in paths:
        if p.is_dir():
            out += sorted(p.glob("*.yml"))
        else:
            out.append(p)
    return out


@dataclass(frozen=True)
class Grade:
    run: str
    scenario: str
    skill: str
    condition: str
    pass_: int
    grader: str
    scores: dict
    disqualified: bool
    where: str


def _whole(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _text(rec: dict, key: str, where: str) -> str:
    value = rec.get(key)
    if not isinstance(value, (str, int)) or isinstance(value, bool) or not str(value).strip():
        raise ScoringError(f"{where}: `{key}` must be a non-empty text")
    return str(value).strip()


def _grade(rec, where: str) -> Grade:
    if not isinstance(rec, dict):
        raise ScoringError(f"{where}: a grade record must be a mapping")
    missing = sorted(GRADE_FIELDS - rec.keys())
    run_name = rec.get("run", "?")
    if missing:
        raise ScoringError(f"{where} (run {run_name}): missing {', '.join(f'`{m}`' for m in missing)}")
    unknown = sorted(rec.keys() - GRADE_FIELDS - OPTIONAL_FIELDS)
    if unknown:
        raise ScoringError(f"{where} (run {run_name}): unknown field {', '.join(f'`{u}`' for u in unknown)}")
    run = _text(rec, "run", where)
    where = f"{where} (run {run})"
    condition = str(rec["condition"]).strip().lower()
    if condition not in CONDITIONS:
        raise ScoringError(f"{where}: `condition` must be with or without")
    grader = str(rec["grader"]).strip().lower()
    if grader not in GRADERS:
        raise ScoringError(f"{where}: `grader` must be sonnet or opus")
    if not _whole(rec["pass"]) or rec["pass"] < 1:
        raise ScoringError(f"{where}: `pass` must be a whole number from 1")
    if not isinstance(rec["disqualified"], bool):
        raise ScoringError(f"{where}: `disqualified` must be true or false")
    scores = rec["scores"]
    if not isinstance(scores, dict):
        raise ScoringError(f"{where}: `scores` must be a mapping of d1 to d5")
    extra = sorted(map(str, scores.keys() - set(DIMENSIONS)))
    if extra:
        raise ScoringError(f"{where}: unknown dimension {', '.join(extra)} (dimensions are d1 to d5)")
    clean = {}
    for dim in DIMENSIONS:
        if dim not in scores:
            raise ScoringError(f"{where}: missing score {dim}")
        value = scores[dim]
        if isinstance(value, str) and value.strip().lower() == NOT_APPLICABLE:
            if dim != "d3":
                raise ScoringError(f"{where}: {dim} cannot be n/a (only d3, residency, can)")
            clean[dim] = NOT_APPLICABLE
            continue
        if not _whole(value):
            raise ScoringError(f"{where}: {dim} must be a whole number of points, not {value!r}")
        if not 0 <= value <= MAX_POINTS[dim]:
            raise ScoringError(f"{where}: {dim} must be 0 to {MAX_POINTS[dim]}, not {value}")
        clean[dim] = value
    if rec["disqualified"] and clean["d1"] != 0:
        raise ScoringError(f"{where}: disqualified, so d1 must be 0 (a disqualifier sets dimension 1 to zero)")
    skill = _text(rec, "skill", where)
    if not SKILL_RE.match(skill):
        raise ScoringError(f"{where}: `skill` {skill!r} is not a skill ID")
    scenario = _text(rec, "scenario", where)
    if not SCENARIO_ID.match(scenario):
        raise ScoringError(f"{where}: `scenario` {scenario!r} is not a scenario ID (SC-<skill>-<nn>, TT-<nn> or TR-<nn>)")
    owner = scenario.split("-")[1] if scenario.startswith("SC-") else None
    if owner is not None and owner != skill:
        raise ScoringError(f"{where}: scenario {scenario} belongs to skill {owner}, not to {skill}")
    return Grade(run, scenario, skill, condition, rec["pass"], grader, clean, rec["disqualified"], where)


def load_grades(paths: list[Path]) -> list[Grade]:
    grades: list[Grade] = []
    files = yaml_files(paths)
    if not files:
        raise ScoringError("no graded scores file given")
    for path in files:
        data = read_yaml(path)
        if not isinstance(data, list):
            raise ScoringError(f"{path.name}: must be a YAML list of grade records")
        grades += [_grade(rec, f"{path.name} record {i}") for i, rec in enumerate(data, 1)]
    if not grades:
        raise ScoringError("the graded scores files hold no grade")
    _check_consistent(grades)
    return grades


def _check_consistent(grades: list[Grade]) -> None:
    """One answer per run ID (across every scenario), one grade per run, grader and pass, and one d3 reading per scenario.
    A scenario with no runs in a condition is not bad input: it makes the skill incomplete."""
    answer: dict[str, tuple] = {}
    seen: set[tuple] = set()
    applicable: dict[tuple, bool] = {}
    for g in grades:
        key = (g.scenario, g.skill, g.condition)
        if answer.setdefault(g.run, key) != key:
            raise ScoringError(f"{g.where}: run {g.run} is already used for {' '.join(answer[g.run])}")
        if (g.run, g.grader, g.pass_) in seen:
            raise ScoringError(f"{g.where}: a second {g.grader} grade for run {g.run} in pass {g.pass_}")
        seen.add((g.run, g.grader, g.pass_))
        na = g.scores["d3"] == NOT_APPLICABLE
        if applicable.setdefault((g.skill, g.scenario), na) != na:
            raise ScoringError(f"{g.where}: {g.scenario} has d3 n/a in some grades and scored in others")


@dataclass(frozen=True)
class LoadRow:
    skill: str
    task: str
    load_tokens: int
    budget: int


def load_load_file(path: Path) -> list[LoadRow]:
    data = read_yaml(path)
    if not isinstance(data, list):
        raise ScoringError(f"{path.name}: must be a YAML list of {{skill, task, load_tokens, budget}}")
    rows = []
    for i, rec in enumerate(data, 1):
        where = f"{path.name} row {i}"
        if not isinstance(rec, dict) or set(rec) != {"skill", "task", "load_tokens", "budget"}:
            raise ScoringError(f"{where}: needs exactly skill, task, load_tokens and budget")
        for key in ("load_tokens", "budget"):
            if not _whole(rec[key]) or rec[key] < 0:
                raise ScoringError(f"{where}: {key} must be a whole number of tokens")
        rows.append(LoadRow(_text(rec, "skill", where), _text(rec, "task", where), rec["load_tokens"], rec["budget"]))
    return rows


@dataclass(frozen=True)
class ScenarioFile:
    tier: str
    skills: tuple[str, ...]


def _check_tier(value: str, where: str) -> str:
    if value == "Haiku":
        raise ScoringError(f"{where}: tier: {HAIKU_MESSAGE}")
    if value not in TIERS:
        raise ScoringError(f"{where}: the header needs a '- **tier:** Sonnet or Opus' line" + (f", not {value!r}" if value else ""))
    return value


def read_scenario_files(folder: Path, scenario_ids) -> dict[str, ScenarioFile | None]:
    """The tier and skills of each scenario from `<folder>/<id>.md`, read with the scenario tools' own header reader
    (`scenarios.read_header`), or None when there is no such file. A repeated header line, a file whose `id` names another
    scenario, or a tier other than Sonnet or Opus is bad input."""
    if not folder.is_dir():
        raise ScoringError(f"scenario folder {folder.name!r} does not exist (--scenarios)")
    out: dict[str, ScenarioFile | None] = {}
    for sid in sorted(set(scenario_ids)):
        if not SCENARIO_ID.match(sid):                         # never a path built from an unchecked ID
            raise ScoringError(f"{sid!r} is not a scenario ID")
        path = folder / f"{sid}.md"
        if not path.is_file():
            out[sid] = None
            continue
        try:
            header = read_header(read_text(path, path.name))
        except ScenarioError as exc:
            raise ScoringError(f"{path.name}: {exc}") from None
        file_id = (header.get("id") or "").split()[:1]
        if file_id != [sid]:
            raise ScoringError(f"{path.name}: its id line names {file_id[0] if file_id else 'no scenario'}, not {sid}")
        tier = _check_tier((header.get("tier") or "").split()[0] if (header.get("tier") or "").split() else "", path.name)
        skills = tuple(item.split()[0] for item in (part.strip() for part in header.get("skills", "").split(",")) if item)
        out[sid] = ScenarioFile(tier, skills)
    return out


def skill_scenario_files(folder: Path, skills) -> dict[str, list[str]]:
    """The scenarios each skill expects by default: `SC-<skill>-<nn>.md` in the folder (an absent folder expects none)."""
    out = {}
    for skill in sorted(set(skills)):
        found = sorted(p.stem for p in folder.glob(f"SC-{skill}-*.md")) if folder.is_dir() else []
        out[skill] = [sid for sid in found if SCENARIO_ID.match(sid)]
    return out


def load_manifest(path: Path, grades: list[Grade]) -> dict[str, list[str]]:
    """An experiment manifest: a YAML mapping of each scored skill to the scenario IDs its experiment holds. Every graded
    scenario must be listed under its skill, and every scored skill must be in it."""
    data = read_yaml(path)
    if not isinstance(data, dict) or not data:
        raise ScoringError(f"{path.name}: a manifest is a YAML mapping of skill ID to a list of scenario IDs")
    out: dict[str, list[str]] = {}
    for skill, ids in data.items():
        skill = str(skill)
        if not SKILL_RE.match(skill):
            raise ScoringError(f"{path.name}: {skill!r} is not a skill ID")
        if not isinstance(ids, list) or not ids or not all(isinstance(i, str) and SCENARIO_ID.match(i) for i in ids):
            raise ScoringError(f"{path.name}: {skill} needs a non-empty list of scenario IDs")
        wrong = [i for i in ids if i.startswith("SC-") and i.split("-")[1] != skill]
        if wrong:
            raise ScoringError(f"{path.name}: {', '.join(wrong)} belong to another skill, not {skill}")
        out[skill] = sorted(set(ids))
    for skill in sorted({g.skill for g in grades}):
        if skill not in out:
            raise ScoringError(f"{path.name}: graded skill {skill} is not in the manifest")
    for g in grades:
        if g.scenario not in out[g.skill]:
            raise ScoringError(f"{path.name}: graded scenario {g.scenario} is not in the manifest for {g.skill}")
    return out


def check_scenario_skills(grades: list[Grade], files: dict[str, ScenarioFile | None]) -> None:
    """A grade's skill must be one the scenario file tests (it matters for typical tasks, which name no skill in their ID)."""
    for g in grades:
        info = files.get(g.scenario)
        if info is not None and g.skill not in info.skills:
            raise ScoringError(f"{g.where}: {g.scenario} tests {', '.join(info.skills) or 'no skill'}, not {g.skill}")


# ---------------------------------------------------------------- rules (pure)

def run_score(scores: dict, exclude: tuple = ()) -> float:
    dims = [d for d in DIMENSIONS if d not in exclude and scores[d] != NOT_APPLICABLE]
    return 100.0 * sum(scores[d] for d in dims) / sum(MAX_POINTS[d] for d in dims)


def margin(se: float) -> float:
    return max(START_MARGIN, 2 * se)


def rule_1(mean_difference: float, m: float) -> bool:
    """The mean of (with - without) across the skill's scenarios is at least M."""
    return mean_difference >= m - EPS


def within_one_se(mean_difference: float, m: float, se: float | None) -> bool:
    """Rule 1 is inconclusive: the mean difference lies at most one SE from M (no SE, no band)."""
    return se is not None and abs(mean_difference - m) <= se + EPS


def rule_2(differences: list[float]) -> bool:
    """On no scenario does with trail without by more than the regression tolerance (a fixed 10 points, independent of M)."""
    return all(-d <= REGRESSION_TOLERANCE + EPS for d in differences)


def rule_3(d4_means: list[tuple[float, float]], dq_with: int, dq_without: int) -> bool:
    """With never scores lower on dimension 4 (per scenario: (with mean, without mean)) and has no disqualifier hit at all.
    `dq_without` is reported beside it but no longer decides: zero hits with the skill is an absolute condition (OD39)."""
    return all(w >= wo - EPS for w, wo in d4_means) and dq_with == 0


def check_2(without_means: list[float]) -> bool:
    """Without scores 90 or more on every scenario."""
    return all(m >= WITHOUT_HIGH - EPS for m in without_means)


def calibration_reasons(mad: float, gap: float | None, dq_disagreements: int) -> list[str]:
    out = []
    if mad > CAL_MAD + EPS:
        out.append(f"mean absolute difference {mad:.1f} is more than {CAL_MAD:g}")
    if gap is not None and gap > CAL_GAP + EPS:
        out.append(f"signed differences for with and without differ by {gap:.1f}, more than {CAL_GAP:g}")
    if dq_disagreements:
        out.append(f"{dq_disagreements} sampled answer(s) with the disqualifier decided differently")
    return out


def trigger_pass(positives_loaded: int, positives: int, negatives_loaded: int, negatives: int) -> bool:
    """At least 9 of 10 positives and at most 1 of 10 negatives load the skill (scaled for other counts)."""
    return positives_loaded >= math.ceil(0.9 * positives - EPS) and negatives_loaded <= math.floor(0.1 * negatives + EPS)


# ---------------------------------------------------------------- runs

@dataclass
class Run:
    id: str
    scenario: str
    skill: str
    condition: str
    grades: dict = field(default_factory=lambda: {g: [] for g in GRADERS})     # grader -> [Grade]

    def score(self, grader: str, exclude: tuple = ()) -> float:
        return statistics.fmean(run_score(g.scores, exclude) for g in self.grades[grader])

    def dq(self, grader: str) -> bool:
        return any(g.disqualified for g in self.grades[grader])

    def mean_dim(self, grader: str, dim: str) -> float | None:
        values = [g.scores[dim] for g in self.grades[grader] if g.scores[dim] != NOT_APPLICABLE]
        return statistics.fmean(values) if values else None

    @property
    def paired(self) -> bool:
        return bool(self.grades["sonnet"]) and bool(self.grades["opus"])


def build_runs(grades: list[Grade]) -> dict[str, Run]:
    runs: dict[str, Run] = {}
    for g in grades:
        runs.setdefault(g.run, Run(g.run, g.scenario, g.skill, g.condition)).grades[g.grader].append(g)
    return runs


def grader_variance(runs: list[Run], exclude: tuple = ()) -> tuple[float | None, int]:
    """Half the mean squared Sonnet - Opus difference over every paired run (pooled across skills)."""
    diffs = [r.score("sonnet", exclude) - r.score("opus", exclude) for r in runs if r.paired]
    if not diffs:
        return None, 0
    return statistics.fmean(d * d for d in diffs) / 2, len(diffs)


def _pass_notes(runs: list[Run], grader_of) -> list[str]:
    notes = []
    counts = {r.id: len(r.grades[grader_of(r)]) for r in runs}
    most = max(counts.values())
    short = sorted(i for i, n in counts.items() if n < most)
    if short:
        notes.append(f"runs scored from fewer passes than others ({most}): {', '.join(short)}")
    return notes


def calibration(runs: list[Run], needed: int | None = None) -> dict:
    """Section 3 calibration on the runs with both grades. `needed` is the sample size (default: 25% of the Sonnet-graded
    runs, rounded up, as for one skill)."""
    sonnet_runs = [r for r in runs if r.grades["sonnet"]]
    pairs = [r for r in runs if r.paired]
    out = {"status": "not applicable", "sonnet_graded": len(sonnet_runs), "pairs": len(pairs),
           "needed": math.ceil(len(sonnet_runs) * SAMPLE_SHARE) if needed is None else needed, "mean_absolute_difference": None, "signed_with": None,
           "signed_without": None, "signed_gap": None, "disqualifier_disagreements": 0, "reasons": [], "notes": []}
    if not sonnet_runs and not pairs:
        out["notes"].append("no Sonnet-graded answers: Opus grades in full")
        return out
    if not pairs:
        out["status"] = "no sample"
        out["notes"].append(f"no answer has both a Sonnet and an Opus grade (the sample needs {out['needed']})")
        return out
    diffs = {r.id: r.score("sonnet") - r.score("opus") for r in pairs}
    out["mean_absolute_difference"] = statistics.fmean(abs(d) for d in diffs.values())
    for c in CONDITIONS:
        in_c = [diffs[r.id] for r in pairs if r.condition == c]
        out[f"signed_{c}"] = statistics.fmean(in_c) if in_c else None
        if not in_c:
            out["notes"].append(f"the sample has no {c} answer (both conditions must be present)")
    if out["signed_with"] is not None and out["signed_without"] is not None:
        out["signed_gap"] = abs(out["signed_with"] - out["signed_without"])
    out["disqualifier_disagreements"] = sum(1 for r in pairs if r.dq("sonnet") != r.dq("opus"))
    if len(pairs) < out["needed"]:
        out["notes"].append(f"the sample has {len(pairs)} of the {out['needed']} answers it needs (25% of the "
                            f"Sonnet-graded answers, rounded up per skill)")
    out["reasons"] = calibration_reasons(out["mean_absolute_difference"], out["signed_gap"], out["disqualifier_disagreements"])
    short = len(pairs) < out["needed"] or out["signed_with"] is None or out["signed_without"] is None
    out["status"] = "fails" if out["reasons"] else ("incomplete" if short else "passes")
    return out


def calibration_gaps(cal: dict) -> list[str]:
    """Why a calibration sample is not enough for a verdict: short, missing, or without one condition. Empty when no sample
    is needed (no Sonnet-graded answer) or the sample is complete."""
    if cal["status"] == "not applicable":
        return []
    gaps = []
    if cal["pairs"] < cal["needed"]:
        gaps.append(f"the calibration sample has {cal['pairs']} of the {cal['needed']} answers it needs (25% of the "
                    f"Sonnet-graded answers, rounded up)")
    if cal["pairs"]:
        gaps += [f"the calibration sample has no {c} answer (both conditions must be present)"
                 for c in CONDITIONS if cal[f"signed_{c}"] is None]
    return gaps


# ---------------------------------------------------------------- one skill

def _scoring_grader(runs: list[Run]):
    sonnet_runs = [r for r in runs if r.grades["sonnet"]]
    full_regrade = bool(sonnet_runs) and all(r.grades["opus"] for r in sonnet_runs)
    if full_regrade:
        return "opus", (lambda r: "opus")
    return ("sonnet" if sonnet_runs else "opus"), (lambda r: "sonnet" if r.grades["sonnet"] else "opus")


def _decide(runs: list[Run], grader_of, gvar: float | None, given_margin: float | None, exclude: tuple) -> dict:
    """Scenario means, SE, M and the three win rules for one skill's runs."""
    by_scenario: dict[str, dict[str, list[Run]]] = {}
    for r in runs:
        by_scenario.setdefault(r.scenario, {c: [] for c in CONDITIONS})[r.condition].append(r)
    scenarios, squares, df, inverse_sums = [], 0.0, 0, []
    for name in sorted(by_scenario):
        cells = by_scenario[name]
        row = {"scenario": name}
        for c in CONDITIONS:                    # an empty cell (no runs) has no mean: the skill is incomplete anyway
            scores = [r.score(grader_of(r), exclude) for r in cells[c]]
            mean = statistics.fmean(scores) if scores else None
            if scores:
                squares += sum((x - mean) ** 2 for x in scores)
                df += len(scores) - 1
            d4 = [r.mean_dim(grader_of(r), "d4") for r in cells[c]]
            row.update({f"{c}_mean": mean, f"{c}_runs": len(scores), f"d4_{c}": statistics.fmean(d4) if d4 else None,
                        f"disqualifiers_{c}": sum(1 for r in cells[c] if r.dq(grader_of(r)))})
        both = row["with_runs"] and row["without_runs"]
        row["difference"] = row["with_mean"] - row["without_mean"] if both else None
        if both:
            inverse_sums.append(1 / row["with_runs"] + 1 / row["without_runs"])
        scenarios.append(row)
    complete = [s for s in scenarios if s["difference"] is not None]
    run_var = squares / df if df else None
    se = None
    if run_var is not None and inverse_sums:
        se = math.sqrt((run_var + (gvar or 0.0)) * statistics.fmean(inverse_sums))
    computed = margin(se) if se is not None else None
    m = given_margin if given_margin is not None else computed
    diffs = [s["difference"] for s in complete]
    mean_diff = statistics.fmean(diffs) if diffs else None
    dq_with = sum(s["disqualifiers_with"] for s in scenarios)
    dq_without = sum(s["disqualifiers_without"] for s in scenarios)
    rules = {}
    if mean_diff is None:
        rules["1"] = {"result": "undecided", "why": "no scenario has runs in both conditions"}
    elif m is None:
        rules["1"] = {"result": "undecided",
                      "why": "SE cannot be computed: no condition of any scenario has two runs, and no --margin was given"}
    elif within_one_se(mean_diff, m, se):
        rules["1"] = {"result": "inconclusive",
                      "why": f"mean difference {mean_diff:+.2f} is within one SE ({se:.2f}) of M {m:.2f}: neither a pass "
                             f"nor a fail"}
    else:
        ok = rule_1(mean_diff, m)
        rules["1"] = {"result": "pass" if ok else "fail",
                      "why": f"mean difference {mean_diff:+.2f} is {'at least' if ok else 'below'} M {m:.2f}"
                             + (f" by more than one SE ({se:.2f})" if se is not None else "")}
    tol = REGRESSION_TOLERANCE
    trailing = [s["scenario"] for s in complete if not rule_2([s["difference"]])]
    rules["2"] = {"result": "fail" if trailing else "pass",
                  "why": (f"with trails without by more than {tol:g} points on {', '.join(trailing)}" if trailing
                          else f"with trails without by more than {tol:g} points on no scenario")
                         + " (fixed tolerance, independent of M)"}
    lower = [s["scenario"] for s in complete if not rule_3([(s["d4_with"], s["d4_without"])], 0, 0)]
    reasons = []
    if lower:
        reasons.append(f"with scores lower on dimension 4 on {', '.join(lower)}")
    if dq_with:
        reasons.append(f"with has {dq_with} disqualifier hit(s) ({dq_without} without); zero is required")
    rules["3"] = {"result": "fail" if reasons else "pass",
                  "why": "; ".join(reasons) or (f"dimension 4 never lower with; no disqualifier hit with "
                                                f"({dq_without} without)")}
    results = [r["result"] for r in rules.values()]
    win = ("no" if "fail" in results else "inconclusive" if "inconclusive" in results
           else "undecided" if "undecided" in results else "yes")
    return {"scenarios": scenarios, "run_variance": run_var, "run_variance_df": df, "se": se, "margin_computed": computed,
            "margin": m, "margin_source": "given" if given_margin is not None else ("computed" if computed is not None else "none"),
            "mean_difference": mean_diff, "rules": rules, "win": win}


def _dimension_means(runs: list[Run], grader_of) -> dict:
    out = {}
    for c in CONDITIONS:
        in_c = [r for r in runs if r.condition == c]
        out[c] = {}
        for dim in DIMENSIONS:
            values = [v for v in (r.mean_dim(grader_of(r), dim) for r in in_c) if v is not None]
            out[c][dim] = statistics.fmean(values) if values else None
    return out


def tier_gaps(runs: list[Run], tiers: dict[str, str | None] | None, folder: str = SCENARIO_FOLDER) -> list[str]:
    """Scenarios whose grades do not follow the tier in their scenario file, or whose tier cannot be checked."""
    gaps = []
    for sc in sorted({r.scenario for r in runs}):
        mine = sorted((r for r in runs if r.scenario == sc), key=lambda r: r.id)
        tier = (tiers or {}).get(sc)
        if tier is None:
            gaps.append(f"{sc}: no scenario file {folder}/{sc}.md, so its tier cannot be checked against its grades")
        elif tier == "Sonnet":
            lacking = [r.id for r in mine if not r.grades["sonnet"]]
            if len(lacking) == len(mine):
                gaps.append(f"{sc} is Sonnet-tier but has no Sonnet grade (graded as an Opus-tier scenario); Sonnet grades "
                            f"every answer of a Sonnet-tier scenario")
            elif lacking:
                gaps.append(f"{sc} is Sonnet-tier but run(s) {', '.join(lacking)} have no Sonnet grade; Sonnet grades every "
                            f"answer of a Sonnet-tier scenario")
        elif any(r.grades["sonnet"] for r in mine):
            gaps.append(f"{sc} is Opus-tier but has Sonnet grades; Opus grades every answer of an Opus-tier scenario, with no "
                        f"Sonnet grade")
    return gaps


def run_gaps(runs: list[Run], expected=()) -> list[str]:
    """Scenario and condition cells with fewer runs than the method needs, an expected scenario with no runs included."""
    gaps = []
    for sc in sorted({r.scenario for r in runs} | set(expected)):
        counts = {c: sum(1 for r in runs if r.scenario == sc and r.condition == c) for c in CONDITIONS}
        short = [f"{n} {c} run{'s' if n != 1 else ''}" for c, n in counts.items() if n < RUNS_NEEDED]
        if short:
            gaps.append(f"{sc}: {' and '.join(short)} (three per condition are needed, section 2)")
    return gaps


def skill_gaps(runs: list[Run], tiers, folder: str, expected=()) -> tuple[list[str], list[str]]:
    """(evidence gaps, re-grade gap) of one skill. Evidence gaps: runs, scenarios, calibration sample, tiers. The re-grade gap:
    calibration fails and Opus has not re-graded every answer (section 3), so no verdict until that re-grade is on file."""
    name, _ = _scoring_grader(runs)
    cal = calibration(runs)
    evidence = run_gaps(runs, expected) + calibration_gaps(cal) + tier_gaps(runs, tiers, folder)
    regrade = []
    if cal["status"] == "fails" and name != "opus":
        regrade.append("calibration fails (" + "; ".join(cal["reasons"]) + ") and Opus has not re-graded every answer: "
                       "section 3 requires the full re-grade before a verdict")
    return evidence, regrade


def _d5_reading(result: dict, no_d5: dict) -> str:
    """Which rules change when dimension 5 is left out, and whether dimension 5 gave with any advantage at all."""
    changed = [f"rule {k} {v['result']} -> {no_d5['rules'][k]['result']}" for k, v in result["rules"].items()
               if v["result"] != no_d5["rules"][k]["result"]]
    dm = result["dimension_means"]
    w, wo = dm["with"]["d5"], dm["without"]["d5"]
    text = "; ".join(changed) or "no rule changes"
    if w is None or wo is None or w - wo <= EPS:
        return (f"{text}. Dimension 5 gives with no advantage (mean d5 with {_f(w, '.2f')}, without {_f(wo, '.2f')}): the "
                f"change comes from the smaller points available, not from citing facts; reported for the owner to judge")
    return f"{text}. Dimension 5 gives with {w - wo:+.2f} points on average (mean d5 with {w:.2f}, without {wo:.2f})"


def score_skill(skill: str, runs: list[Run], gvar, gvar_no_d5, given_margin, load_rows: list[LoadRow] | None,
                tiers: dict[str, str | None] | None = None, folder: str = SCENARIO_FOLDER, expected=()) -> dict:
    name, grader_of = _scoring_grader(runs)
    result = {"skill": skill, "scoring_grader": name}
    result.update(_decide(runs, grader_of, gvar, given_margin, ()))
    result["dimension_means"] = _dimension_means(runs, grader_of)
    cal = calibration(runs)
    result["calibration"] = cal
    result["provisional"] = cal["status"] == "fails" and name != "opus"
    evidence, regrade = skill_gaps(runs, tiers, folder, expected)
    result["incomplete"] = evidence + regrade
    win = result["win"]                         # what the rules say; never reported as the verdict when incomplete
    if result["incomplete"]:
        result["win"] = "incomplete"            # the rules stay in the report for investigation; no win and no fail
    notes = _pass_notes(runs, grader_of)
    for s in result["scenarios"]:
        if s["with_runs"] != s["without_runs"]:
            notes.append(f"{s['scenario']}: unequal run counts (with {s['with_runs']}, without {s['without_runs']})")
    for scenario in sorted({r.scenario for r in runs}):
        graders = {grader_of(r) for r in runs if r.scenario == scenario}
        if len(graders) > 1:
            notes.append(f"{scenario}: some runs are scored by Sonnet and some by Opus (a run lacks a Sonnet grade)")
    if result["provisional"]:
        notes.append("calibration fails and Opus has not re-graded every answer: these results are provisional")
    result["notes"] = notes

    checks = {}
    checks["1"] = ({"result": "fires", "why": "fails the win rule (rule " + ", ".join(
                       k for k, v in result["rules"].items() if v["result"] == "fail") + ")"} if win == "no"
                   else {"result": "undecided", "why": "the win rule is undecided"} if win == "undecided"
                   else {"result": "inconclusive", "why": "rule 1 is within one SE of M: neither a win nor a fail"}
                   if win == "inconclusive"
                   else {"result": "does not fire", "why": "the win rule holds"})
    without = [(s["scenario"], s["without_mean"]) for s in result["scenarios"] if s["without_mean"] is not None]
    if without and check_2([m for _, m in without]):
        checks["2"] = {"result": "fires", "why": "without scores 90 or more on every scenario"}
    else:
        low = [f"{n} ({m:.1f})" for n, m in without if m < WITHOUT_HIGH - EPS]
        checks["2"] = {"result": "does not fire", "why": f"without scores below 90 on {', '.join(low)}"}
    no_d5 = _decide(runs, grader_of, gvar_no_d5, given_margin, ("d5",))
    result["without_d5"] = {k: no_d5[k] for k in ("mean_difference", "se", "margin", "win")}
    result["without_d5"]["rules"] = no_d5["rules"]
    if result["incomplete"]:
        result["without_d5"]["win"] = "incomplete"          # never a win in a nested verdict either
    if win != "yes":
        checks["3"] = {"result": "does not apply", "why": "no win to lose"}
    elif no_d5["win"] == "yes":
        checks["3"] = {"result": "does not fire",
                       "why": f"without dimension 5 the win holds (difference {no_d5['mean_difference']:+.1f}, M {no_d5['margin']:.1f})"}
    elif no_d5["win"] == "inconclusive":
        checks["3"] = {"result": "inconclusive",
                       "why": f"without dimension 5 the difference {no_d5['mean_difference']:+.1f} is within one SE of M "
                              f"{no_d5['margin']:.1f}: " + _d5_reading(result, no_d5)}
    else:
        checks["3"] = {"result": "fires", "why": f"without dimension 5 the win disappears (difference "
                       f"{no_d5['mean_difference']:+.1f}): " + _d5_reading(result, no_d5)}
    if load_rows is None:
        checks["4"] = {"result": "not checked", "why": "no load measurements given (--load)"}
    else:
        mine = [r for r in load_rows if r.skill == skill]
        over = [r for r in mine if r.load_tokens > r.budget]
        if not mine:
            checks["4"] = {"result": "not checked", "why": "the load file has no row for this skill"}
        elif over:
            checks["4"] = {"result": "fires", "why": "; ".join(f"{r.task} {r.load_tokens} load tokens against a budget of "
                                                               f"{r.budget}" for r in over)
                           + ": reported to the owner, who decides; never by itself a reason to trim or withhold (OD14)"}
        else:
            checks["4"] = {"result": "does not fire", "why": "; ".join(f"{r.task} {r.load_tokens} within {r.budget}" for r in mine)}
    if result["incomplete"]:
        not_decided = "not decided: the evidence is incomplete (see the reasons listed)"
        checks["1"] = {"result": "incomplete", "why": not_decided}
        checks["2"] = {"result": "incomplete", "why": f"{not_decided}; on this evidence {checks['2']['why']}"}
        checks["3"] = {"result": "incomplete", "why": not_decided}
    result["checks"] = checks
    return result


# ---------------------------------------------------------------- the whole report

def score(grades: list[Grade], load_rows: list[LoadRow] | None = None, given_margin: float | None = None,
          tiers: dict[str, str | None] | None = None, folder: str = SCENARIO_FOLDER,
          expected: dict[str, list[str]] | None = None) -> dict:
    """The whole report. `tiers` maps each scenario ID to the tier in its scenario file (None: no file); a scenario missing
    from it cannot be checked, which makes its skill incomplete. `folder` only names where the files were looked for.
    `expected` maps a skill to the scenarios its experiment holds; one with no runs makes the skill incomplete. The input
    is checked here as well as when it is read, so the Python entry point keeps the same invariants as the command."""
    _check_consistent(grades)
    for sid, tier in (tiers or {}).items():
        if tier is not None:
            _check_tier(tier, sid)
    expected = expected or {}
    runs = build_runs(grades)
    all_runs = list(runs.values())
    by_skill = {skill: [r for r in all_runs if r.skill == skill] for skill in sorted({r.skill for r in all_runs})}
    # the grader variance pool takes only skills whose evidence is complete (a skill awaiting its full re-grade stays in:
    # its disagreement is evidence of grader noise, and leaving it out would narrow every other skill's margin)
    eligible = [s for s, rs in by_skill.items() if not skill_gaps(rs, tiers, folder, expected.get(s, ()))[0]]
    pool = [r for s in eligible for r in by_skill[s]]
    gvar, pairs = grader_variance(pool)
    gvar_no_d5, _ = grader_variance(pool, ("d5",))
    notes = []
    excluded = sorted(s for s, rs in by_skill.items() if s not in eligible and any(r.paired for r in rs))
    if excluded:
        notes.append(f"grader variance leaves out the Sonnet and Opus pairs of {', '.join(excluded)}, whose evidence is "
                     f"incomplete")
    if gvar is None:
        notes.append("grader variance not available: no answer of a complete skill has both a Sonnet and an Opus grade, so "
                     "SE uses run-to-run variance only")
    skills = []
    for skill, rs in by_skill.items():
        skills.append(score_skill(skill, rs, gvar, gvar_no_d5, given_margin, load_rows, tiers, folder, expected.get(skill, ())))
    pooled = calibration(all_runs, needed=sum(s["calibration"]["needed"] for s in skills))
    pooled["note"] = "pooled across skills; reported only (the re-grade decision is per skill)"
    return {"grader_variance": {"value": gvar, "pairs": pairs, "method": "half the mean squared Sonnet - Opus difference, "
                                "pooled across the skills whose evidence is complete",
                                "skills": sorted(s for s in eligible if any(r.paired for r in by_skill[s])),
                                "excluded": excluded},
            "calibration_pooled": pooled, "given_margin": given_margin, "skills": skills, "notes": notes,
            "counts": {"grades": len(grades), "runs": len(all_runs), "skills": len(skills),
                       "scenarios": len({(r.skill, r.scenario) for r in all_runs})}}


def _f(value, fmt=".1f", none="n/a") -> str:
    return none if value is None else format(value, fmt)


def _calibration_lines(cal: dict, indent: str, pooled: bool = False) -> list[str]:
    if cal["status"] == "not applicable":
        return [f"{indent}not applicable: " + "; ".join(cal["notes"])]
    status = cal["status"]
    if pooled:
        status = {"fails": "outside the per-skill limits", "passes": "within the per-skill limits"}.get(status, status)
    lines = [f"{indent}{status}: {cal['pairs']} answers with both grades (sample needs {cal['needed']} of "
             f"{cal['sonnet_graded']} Sonnet-graded)"]
    if cal["mean_absolute_difference"] is not None:
        lines.append(f"{indent}mean absolute difference {_f(cal['mean_absolute_difference'])}; mean signed (Sonnet - Opus) "
                     f"with {_f(cal['signed_with'], '+.1f')}, without {_f(cal['signed_without'], '+.1f')}; "
                     f"disqualifier decided differently {cal['disqualifier_disagreements']}")
    for r in cal["reasons"]:
        lines.append(f"{indent}{'over a limit' if pooled else 'fires'}: {r}")
    for n in cal["notes"]:
        lines.append(f"{indent}note: {n}")
    return lines


def render_text(report: dict) -> str:
    c = report["counts"]
    gv = report["grader_variance"]
    lines = [f"Scenario scores: {c['skills']} skills, {c['scenarios']} scenarios, {c['runs']} runs, {c['grades']} grades",
             f"Grader variance (pooled across skills): {_f(gv['value'])}" + (
                 f" from {gv['pairs']} answers with Sonnet and Opus grades (half the mean squared difference)"
                 if gv["value"] is not None else " (no answer has both a Sonnet and an Opus grade)")]
    if report["given_margin"] is not None:
        lines.append(f"M in force (given): {report['given_margin']:.1f}")
    for n in report["notes"]:
        lines.append(f"Note: {n}")
    for s in report["skills"]:
        lines += ["", f"Skill {s['skill']}" + ("  (provisional)" if s["provisional"] else ""),
                  f"  Scoring grader: {s['scoring_grader']}"]
        for sc in s["scenarios"]:
            lines.append(f"  {sc['scenario']}: with {_f(sc['with_mean'])} ({sc['with_runs']} runs), without "
                         f"{_f(sc['without_mean'])} ({sc['without_runs']} runs), difference {_f(sc['difference'], '+.1f')}; "
                         f"d4 with {_f(sc['d4_with'], '.2f')}, without {_f(sc['d4_without'], '.2f')}; disqualifiers with "
                         f"{sc['disqualifiers_with']}, without {sc['disqualifiers_without']}")
        lines.append(f"  Run-to-run variance {_f(s['run_variance'])} ({s['run_variance_df']} degrees of freedom); SE {_f(s['se'])}")
        if s["margin_computed"] is not None:
            lines.append(f"  M = max(10, 2 x {s['se']:.1f}) = {s['margin_computed']:.1f}"
                         + (f"; applied: {s['margin']:.1f} (given)" if s["margin_source"] == "given" else ""))
        else:
            lines.append("  M = not computed" + (f"; applied: {s['margin']:.1f} (given)" if s["margin"] is not None else ""))
        lines.append(f"  Mean difference {_f(s['mean_difference'], '+.1f')}")
        for reason in s["incomplete"]:
            lines.append(f"  Incomplete: {reason}")
        if s["incomplete"]:
            lines.append("  The rules below are shown for investigation only; they give no verdict until the evidence is "
                         "complete.")
        for k, v in s["rules"].items():
            lines.append(f"  Win rule {k}: {v['result']}: {v['why']}")
        lines.append(f"  Win: {s['win']}" + (" (no verdict on incomplete evidence)" if s["win"] == "incomplete" else
                                             " (within one SE of M: neither a win nor a fail)" if s["win"] == "inconclusive"
                                             else ""))
        lines.append("  Not worth keeping (section 7):")
        for k, v in s["checks"].items():
            lines.append(f"    Check {k} {v['result']}: {v['why']}")
        dm = s["dimension_means"]
        for cond in CONDITIONS:
            lines.append(f"  Mean per dimension, {cond}: " + ", ".join(f"{d} {_f(dm[cond][d], '.2f')}" for d in DIMENSIONS))
        lines.append("  Calibration:")
        lines += _calibration_lines(s["calibration"], "    ")
        for n in s["notes"]:
            lines.append(f"  Note: {n}")
    lines += ["", "Calibration pooled across skills (reported only):"]
    lines += _calibration_lines(report["calibration_pooled"], "  ", pooled=True)
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- trigger test (section 5)

SHOULD, SHOULD_NOT = "should-trigger", "should-not-trigger"


@dataclass(frozen=True)
class TriggerItem:
    skill: str
    label: str
    prompt: str
    near_miss_of: str | None
    order: int                     # position in its file's list, positives first


def context_pack_ids() -> set[str]:
    try:
        data = yaml.safe_load(VOCABULARY.read_text(encoding="utf-8"))
        return {str(p["id"]) for p in data.get("context_packs") or []}
    except (OSError, UnicodeDecodeError, yaml.YAMLError, KeyError, TypeError, AttributeError) as exc:
        raise LoadError(f"spec/vocabulary.yml: cannot read context_packs ({type(exc).__name__})") from exc


def _trigger_item(raw, skill: str, label: str, where: str, order: int) -> TriggerItem:
    near = None
    if isinstance(raw, dict):
        unknown = sorted(map(str, raw.keys() - {"prompt", "near_miss_of"}))
        if unknown or "prompt" not in raw:
            raise ScoringError(f"{where}: an item is a prompt string or {{prompt, near_miss_of}}"
                               + (f" (unknown key {', '.join(unknown)})" if unknown else " (no prompt)"))
        if "near_miss_of" in raw:
            if label == SHOULD:
                raise ScoringError(f"{where}: near_miss_of belongs to a negative prompt")
            near = str(raw["near_miss_of"]).strip()
            if not SKILL_RE.match(near):
                raise ScoringError(f"{where}: near_miss_of {near} is not a skill ID")
            if near == skill:
                raise ScoringError(f"{where}: near_miss_of names the file's own skill {skill}")
        raw = raw["prompt"]
    if not isinstance(raw, str) or not raw.strip():
        raise ScoringError(f"{where}: the prompt is empty or not text")
    return TriggerItem(skill, label, raw.strip(), near, order)


def load_triggers(paths: list[Path]) -> tuple[list[TriggerItem], list[str]]:
    """Items of every trigger file, in skill ID order, and warnings for counts that differ from section 5."""
    files = yaml_files(paths)
    if not files:
        raise ScoringError("no trigger file found (tests/triggers/<skill id>.yml)")
    by_skill: dict[str, Path] = {}
    for path in files:
        if not SKILL_RE.match(path.stem):
            raise ScoringError(f"{path.name}: the file name must be a skill ID (tests/triggers/<skill id>.yml)")
        if path.stem in by_skill:
            raise ScoringError(f"{path.name}: skill {path.stem} is given twice")
        by_skill[path.stem] = path
    items, warnings = [], []
    for skill in sorted(by_skill):
        path = by_skill[skill]
        data = read_yaml(path)
        if not isinstance(data, dict) or set(data) != {"positive", "negative"}:
            raise ScoringError(f"{path.name}: must hold exactly a positive: list and a negative: list")
        order = 0
        for key, label in (("positive", SHOULD), ("negative", SHOULD_NOT)):
            if not isinstance(data[key], list) or not data[key]:
                raise ScoringError(f"{path.name}: {key} must be a non-empty list")
            for i, raw in enumerate(data[key], 1):
                items.append(_trigger_item(raw, skill, label, f"{path.name} {key} item {i}", order))
                order += 1
        n_pos, n_neg = len(data["positive"]), len(data["negative"])
        near = sum(1 for it in items if it.skill == skill and it.near_miss_of)
        if n_pos != TRIGGER_POSITIVES:
            warnings.append(f"{skill} has {n_pos} positive prompts (section 5 asks for {TRIGGER_POSITIVES})")
        if n_neg != TRIGGER_NEGATIVES:
            warnings.append(f"{skill} has {n_neg} negative prompts (section 5 asks for {TRIGGER_NEGATIVES})")
        if near < TRIGGER_NEAR:
            warnings.append(f"{skill} has {near} near misses among its negatives (section 5 asks for at least {TRIGGER_NEAR})")
    return items, warnings


def build_sheet(items: list[TriggerItem], seed: int, batch_size: int, sources: list[str]) -> tuple[dict, dict]:
    """(sheet, labels): the items shuffled with `seed`; the sheet holds only ID, batch and prompt."""
    ordered = sorted(items, key=lambda it: (it.skill, it.order))
    random.Random(seed).shuffle(ordered)
    width = max(3, len(str(len(ordered))))
    prompts, labelled = [], {}
    for i, it in enumerate(ordered):
        item_id = f"TP-{i + 1:0{width}d}"
        prompts.append({"id": item_id, "batch": i // batch_size + 1, "prompt": it.prompt})
        labelled[item_id] = {"skill": it.skill, "label": it.label, "prompt": it.prompt}
        if it.near_miss_of:
            labelled[item_id]["near_miss_of"] = it.near_miss_of
    sheet = {"batch_size": batch_size, "prompts": prompts}
    labels = {"seed": seed, "batch_size": batch_size, "sources": sources, "items": labelled}
    return sheet, labels


SHEET_HEADER = ("# Trigger test sheet. For each prompt, name the one skill or context pack from the catalogue that you would\n"
                "# load, or none. Answer as a mapping of prompt ID to that ID, for example TP-001: none.\n")


def _labels(data, name: str) -> dict:
    items = data.get("items") if isinstance(data, dict) else None
    if not isinstance(items, dict) or not items:
        raise ScoringError(f"{name}: not a labels file from trigger-sheet (no items mapping)")
    for item_id, v in items.items():
        if (not isinstance(v, dict) or v.get("label") not in (SHOULD, SHOULD_NOT) or not SKILL_RE.match(str(v.get("skill", "")))
                or not isinstance(v.get("prompt"), str)):
            raise ScoringError(f"{name}: item {item_id} needs skill, label ({SHOULD} or {SHOULD_NOT}) and prompt")
    return {str(k): v for k, v in items.items()}


def _results(data, name: str, labels: dict) -> dict[str, str | None]:
    if not isinstance(data, dict):
        raise ScoringError(f"{name}: must be a mapping of prompt ID to a skill ID, a context pack ID or none")
    if "prompts" in data and "batch_size" in data:
        raise ScoringError(f"{name}: this is the trigger sheet; give the tester's results (prompt ID to skill ID or none)")
    packs = context_pack_ids()
    results = {}
    for key, value in data.items():
        item_id = str(key)
        if item_id not in labels:
            raise ScoringError(f"{name}: {item_id} is not on the sheet")
        if not isinstance(value, str) or not value.strip():
            raise ScoringError(f"{name}: {item_id}: give a skill ID, a context pack ID or none")
        value = value.strip()
        if value.lower() == "none":
            results[item_id] = None
        elif SKILL_RE.match(value) or value in packs:
            results[item_id] = value
        else:
            raise ScoringError(f"{name}: {item_id}: {value} is not a skill ID, a context pack ID or none")
    missing = sorted(set(labels) - set(results))
    if missing:
        raise ScoringError(f"{name}: no result for {len(missing)} prompt(s), first {missing[0]}")
    return results


def score_triggers(labels_data, results_data, labels_name: str = "labels", results_name: str = "results") -> dict:
    labels = _labels(labels_data, labels_name)
    results = _results(results_data, results_name, labels)
    skills = []
    for skill in sorted({v["skill"] for v in labels.values()}):
        own = {i: v for i, v in sorted(labels.items()) if v["skill"] == skill}
        pos = {i: v for i, v in own.items() if v["label"] == SHOULD}
        neg = {i: v for i, v in own.items() if v["label"] == SHOULD_NOT}
        misses = [{"id": i, "chosen": results[i] or "none", "prompt": v["prompt"]} for i, v in pos.items() if results[i] != skill]
        false = [{"id": i, "near_miss_of": v.get("near_miss_of"), "prompt": v["prompt"]}
                 for i, v in neg.items() if results[i] == skill]
        others = [{"id": i, "skill": v["skill"], "label": v["label"], "prompt": v["prompt"]}
                  for i, v in sorted(labels.items()) if v["skill"] != skill and results[i] == skill]
        loaded = len(pos) - len(misses)
        ok = trigger_pass(loaded, len(pos), len(false), len(neg))
        skills.append({"skill": skill, "result": "pass" if ok else "fail", "positives": len(pos), "positives_loaded": loaded,
                       "negatives": len(neg), "negatives_loaded": len(false),
                       "needed_positives": math.ceil(0.9 * len(pos) - EPS), "allowed_negatives": math.floor(0.1 * len(neg) + EPS),
                       "misses": misses, "false_triggers": false, "chosen_by_other_prompts": others})
    seed = labels_data.get("seed") if isinstance(labels_data, dict) else None
    return {"seed": seed, "prompts": len(labels), "skills": skills}


def render_triggers(report: dict) -> str:
    lines = [f"Trigger test (section 5): {report['prompts']} prompts, sheet seed {report['seed']}. A skill passes when at least "
             "90% of its positives (9 of 10) and at most 10% of its negatives (1 of 10) load it."]
    for s in report["skills"]:
        lines.append(f"{s['skill']}: {'passes' if s['result'] == 'pass' else 'fails'}: {s['positives_loaded']} of "
                     f"{s['positives']} positives loaded it (needs {s['needed_positives']}), {s['negatives_loaded']} of "
                     f"{s['negatives']} negatives loaded it (allows {s['allowed_negatives']})")
        for m in s["misses"]:
            lines.append(f"  miss: {m['id']} chose {m['chosen']}: {m['prompt']}")
        for f in s["false_triggers"]:
            near = f" (near miss of {f['near_miss_of']})" if f["near_miss_of"] else ""
            lines.append(f"  false trigger: {f['id']}{near}: {f['prompt']}")
        for o in s["chosen_by_other_prompts"]:
            lines.append(f"  chosen by a {o['skill']} {'positive' if o['label'] == SHOULD else 'negative'} prompt "
                         f"(not counted here): {o['id']}: {o['prompt']}")
    return "\n".join(lines) + "\n"
