# FluxArchitectMachine

A library of decision skills and specialist agents for architects of Power Platform, Dynamics 365 and Azure solutions,
built for work in the UAE and KSA where data residency is strict. Skills help an agent decide how to build a solution,
weighing benefit against effort, time and cost.

Status: tooling built (milestone M0b); the library itself is not written yet. The plan is in [ROADMAP.md](ROADMAP.md) and the
tracker is `tracker.yml`. Research notes are in `docs/research/` (agent-reported from vendor documentation and not independently
verified unless a file says so).

## Layout

| Path | What it holds |
|---|---|
| `spec/` | Specifications: skill format, facts register, decision catalogue, S3 flow, test method, lint rules, budget, KB bridge design |
| `spec/skeleton/` | A specimen skill that shows the format |
| `common/`, `skills/`, `references/`, `facts/` | Library source (shared rules, skills, service cards, the facts register) |
| `tools/library/` | The render build (`render.py`), the linter (`lint/`, one module per rule L01 to L18) and the research commands (`research.py`) |
| `tools/tests/` | Unit and integration tests |
| `plugin/plugin.json` | Plugin manifest template, copied into `dist/` by the render |
| `scripts/` | Hygiene check (`scrub-check.sh`), git hooks, installers, a tool runner |
| `dist/` | Rendered output for a release (written by the render; the tagged commit holds it) |

## Set up

Python 3.10 or later with the pinned packages in `requirements.txt`, and Git with its bash. Point the scripts at an interpreter
that has the packages:

```
export LIBRARY_PYTHON=<interpreter>        # PowerShell: $env:LIBRARY_PYTHON = '<interpreter>'
bash scripts/install-hooks.sh              # once per clone: hooks for commits and pushes
```

The hooks refuse forbidden terms and absolute local paths. They need a local term list that is never committed
(`docs/evidence-local/scrub-terms.txt`); without it every commit is refused. See [docs/publishing.md](docs/publishing.md).

## Everyday commands

```
bash scripts/run-tools.sh lint                 # all rules, daily mode (release-only rules stay silent)
bash scripts/run-tools.sh lint --rule L04      # one rule
bash scripts/run-tools.sh render               # build dist/ from source (refuses uncommitted source unless --allow-dirty)
python -m unittest discover -s tools/tests -t .   # tests (about 4 minutes); some need the local term list
```

Research commands (adding facts to the register; they need network access, so run them where the shell allows it):

```
python -m tools.library.cli fetch URL                   # raw page text, cached per day under docs/evidence-local/cache
python -m tools.library.cli verify-excerpts BATCH.yml   # prove each excerpt is on its page (writes `check` into the batch)
python -m tools.library.cli support-sheet BATCH.yml     # claim and excerpt lines for the separate support check
python -m tools.library.cli merge-facts BATCH.yml --support SUPPORT.yml   # assign IDs, set status, append to facts/<area>.yml
```

A fact is `verified` only when the excerpt was found in the raw page text and a separate reviewer said the excerpt supports the claim; anything else is
merged as `unverified` with the reason in its note. Batches and the page cache are local files that Git ignores.

Exit codes: 0 clean or warnings only, 1 at least one error, 2 the check could not run (a one-line reason on stderr).

## Releasing

1. Tests and `scripts/run-tools.sh lint --release` pass; the facts register is current (re-check dates).
2. `bash scripts/scrub-check.sh`, then `--added <base>..HEAD` and `--history <base>..HEAD`, are clean.
3. `scripts/run-tools.sh render --release --tag vX.Y.Z` (library snapshot tags are `vX.Y.Z`; tooling releases are `tools-vX.Y.Z`),
   commit `dist/`, then tag that commit. The manifest's tag must equal the git tag.
4. Pushing needs the owner's approval for anything the knowledge base runs in production.

A shared wrapper for the same commands lives in the owner's scripts folder (`Invoke-LibraryTool.ps1`).
