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
| `tools/library/` | The render build (`render.py`) and the linter (`lint/`, one module per rule L01 to L18) |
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

Exit codes: 0 clean or warnings only, 1 at least one error, 2 the check could not run (a one-line reason on stderr).

## Releasing

1. Tests and `scripts/run-tools.sh lint --release` pass; the facts register is current (re-check dates).
2. `bash scripts/scrub-check.sh`, then `--added <base>..HEAD` and `--history <base>..HEAD`, are clean.
3. `scripts/run-tools.sh render --release --tag vX.Y.Z` (library snapshot tags are `vX.Y.Z`; tooling releases are `tools-vX.Y.Z`),
   commit `dist/`, then tag that commit. The manifest's tag must equal the git tag.
4. Pushing needs the owner's approval for anything the knowledge base runs in production.

A shared wrapper for the same commands lives in the owner's scripts folder (`Invoke-LibraryTool.ps1`).
