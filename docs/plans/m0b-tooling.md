# M0b Tooling: work plan (v2, after the plan-gate review)

Status: gate P done (approve with changes, applied here); T0 and the render core committed; hardening, linters, spike and trial pending.

Spec: `ROADMAP.md` v3, section 4 (M0b); `spec/lint-rules.md` (L01 to L17), `spec/kb-bridge.md`, `spec/test-method.md`,
`tests/scenarios/m0b4-trial.md`. Branch `claude/m0b-tooling`. Gates: **P** (done), **I** (finished tools and findings), **R** (tag
`tools-v0.1.0`), then the coherence review, then the owner approves the merge. The main thread is Sonnet 5.5 and is the only agent that
commits; sub-agents hand back files or text. A fresh Opus reviews each gate.

Global constraints:
- **Public repository.** No client or engagement names, absolute local paths, KB internals or customer data in tracked files, file names,
  commit messages, PR text, tag annotations or release notes. Concrete detail goes to `docs/evidence-local/` (gitignored). The owner's
  rule (2026-12-09): this must not happen again, so T0 enforces it by hooks, not habit.
- No silent installs or downloads. Python 3.10 or later with PyYAML and jsonschema; tests use `unittest`. The interpreter comes from
  `LIBRARY_PYTHON` (default `python`); no path is committed. The owner's existing KB virtual environment is used read-only.
- Names come from `spec/vocabulary.yml`. A rule that proves wrong is reported and fixed in the spec first, never relaxed in code.
- Facts load as strings, never date objects. Output is LF only.
- Exit codes: 0 clean or warnings only; 1 at least one error; 2 usage or environment error (a check that could not run fails closed).
  A `release-only` rule is not run in daily mode and prints nothing there.
- Tag naming: library releases (the KB snapshot) are `vX.Y.Z`; the tooling release is `tools-vX.Y.Z`.
- Token budget by tier (assumptions; stop and re-plan at 25% over). Sonnet 1,300k (T0 80k, T1 150k, T2 and T3 650k, T4 250k with its agent
  dispatch, T6 and T7 90k, fix rounds 80k); Haiku 150k (scrub runs, word-count tables, fixture checks); Opus 600k (four reviews at 150k).
  The trial (T5) is budgeted separately once its tier is known (T5 step 0): about 500k Sonnet if Sonnet-tier, or about 700k Opus if
  Opus-tier, which would exceed the Opus line and goes to the owner before any run.

## Review Focus
1. A linter that passes a bad skill, or fails a real file: every rule has failing and passing fixtures, the same fixture run daily and with `--release`; the self-check asserts every rule checked at least one file (T3).
2. Render drift: a hand-edited `dist/` file, a renamed fact, a date-dependent suffix, a half-written `dist/` (T2).
3. Hygiene misses: a path, a listed term, a file name, an intermediate commit, a PR body or tag text (T0).
4. The spike changing KB state: lock, run, cache, published pages, main checkout, shared interpreter importing the wrong code (T4).
5. A trial that cannot show whether a pack helps: no grader variance, unblinded grading, different facts per condition, an unbudgeted tier (T5).
6. Plugin packaging that drops a field or a reference file, or persists into the owner's Claude configuration (T1).
7. Windows behaviour: CRLF checkouts, file locks during replace, path length.

## Files and owners
| File | Responsibility | Model |
|---|---|---|
| `tools/library/` (`cli.py`, `loaders.py`, `words.py`, `render.py`, `lint/*.py`), `tools/tests/`, fixtures built at run time | The tools and their tests (T2, T3) | Sonnet |
| `requirements.txt`, `scripts/run-tools.sh`, `scripts/hooks/`, `scripts/scrub-check.sh`, `scripts/install-hooks.sh` | Environment and hygiene automation (T0) | Sonnet |
| `docs/research/plugin-format.md`, plugin manifest template (T1) | Packaging findings | Sonnet |
| `docs/research/bridge-spike-findings.md` (generic); concrete findings in `docs/evidence-local/` (T4) | Spike results | Sonnet |
| `tests/results/m0b/summary.md`; raw runs and grades in `docs/evidence-local/trial/` (T5) | Trial summary | Sonnet; grader per scenario named in T5 |
| Wrappers in the owner's shared Scripts folder, and its index (T6) | Parameterised wrappers | Sonnet |
| `tracker.yml`, `matrix.yml`, `spec/budget.md`, spec corrections (T7) | Close-out | Sonnet; Haiku for mechanical tables |

## Specification fixes made at the gate (before T3)
- `spec/skill-format.md` section 6 states the word-count rule: frontmatter and HTML comments excluded, everything else split on whitespace, table pipes and separator rows counted as words. Regression figures: skeleton body 1,182; common file 896.
- `spec/lint-rules.md`: L01 tolerance is up to 10% over the stated size warns, beyond fails; a card is 150 to 250 words with the same 10% tolerance either way. L02's "says when to load" is checked as "begins with `Use when`". L10 compares `dist/` with a fresh render of the current source using the recorded `rendered_at`; `from_commit` is provenance and must be an ancestor of HEAD. L14 runs the scrub patterns (one source). `--today` fixes the date for L07. The wording that said "rendered at `from_commit`" changes accordingly.
- `spec/kb-bridge.md` gains the manifest schema (section 2): file `MANIFEST.yml` at the snapshot root; fields `release_tag`, `built_from_commit`, `rendered_at`, `skills[{id, path, size, description}]`, `files[{path, size}]` (paths relative to the snapshot root, sizes in bytes of the LF file, the manifest itself not listed), `hosts`, `earliest_recheck_by`. A host is the lower-case host name of a verified register fact's URL whose source type is `microsoft`, `official-issuer` or `standard`; illustrative facts are excluded; the list covers the whole register, not only cited facts. An empty list is allowed in a daily build and is an error at release. The KB-facing text names no KB folder or file.
- `spec/budget.md` gets the M0b row (this section's budget).

## Tasks
### T0 Scaffold and hygiene automation (committed; hardening pending)
- [x] Scaffold, `scripts/scrub-check.sh` with `--staged`, `--message`, `--history`, `pre-commit` and `commit-msg` hooks, tests.
- [ ] Remove the `tools/tests` and `scripts/hooks` exclusions (tests already build forbidden strings at run time).
- [ ] A failed `git grep` (exit above 1) exits 2. File names are checked as well as contents. UNC paths are detected.
- [ ] Mode `--added RANGE` checks the added lines of every commit in a range; a `pre-push` hook checks messages and added lines of every pushed commit.
- [ ] `docs/publishing.md` (short): PR titles and bodies, tag annotations and release notes pass through `scripts/scrub-check.sh --message FILE` before they are posted. Hooks exist only in checkouts that contain `scripts/hooks`: the main checkout has them after the merge, so until then the merge and push run `--history` and `--added` by hand.
- [ ] The local term list is expanded by reviewed category (KB code identifiers, KB tool names, folder and role names, local roots, client names); a local-only check (skipped when the list is absent) asserts each category is present. Comment lines in the list are ignored.
- Check: each class (term, path, UNC path, file name, intermediate commit, message) is refused by the matching hook; a clean commit and push pass.

### T1 Plugin format and packaging
- [ ] Verify from current Anthropic documentation, each claim with URL and access date (`docs/research/plugin-format.md`, bannered agent-reported until a second source or a local load test confirms): which `SKILL.md` frontmatter fields are accepted or ignored; whether a plugin manifest can sit in `dist/` and so ship only the rendered files; how a plugin ships `common/` and shared `references/` outside a skill folder; limits.
- [ ] Add a manifest template that render copies into `dist/`. A load test uses a session-only plugin directory or a temporary configuration; nothing persists into the owner's Claude configuration, and any persistent install needs the owner's approval.
- Check: a rendered skeleton skill is discoverable with only `name` and `description`, and its relative references resolve; otherwise recorded as "not load-tested".

### T2 Loaders and render build (core committed)
- [x] Loaders, word count, render, manifest, tests.
- [ ] Fixes from the gate: manifest paths relative to the snapshot root; `--tag` input; an empty hosts list is an error with `--release`; render writes to a staging folder and swaps it in with retries; YAML dump settings pinned; a test on a CRLF source tree.
- [ ] CLI `render [--tag vX.Y.Z] [--release]` refuses a dirty source tree unless `--allow-dirty`, and records the HEAD commit.

### T3 Linters L01 to L17 (test first; batches may run as fresh Sonnet sub-agents that hand back files)
- [ ] Batch A: L01, L02, L03, L05, L12, L17. Batch B: L04, L06, L07, L08, L10, L11. Batch C: L09, L13, L14, L15, L16.
- [ ] Each rule: failing and passing fixtures (built at run time), a fixture per severity branch and boundary (L01 at 10%, L02 at 40 and 41 words, L06 verified and unverified, L08 section and fact, L17 at 3, 4 and 5 decisions, L13 counts), the same fixture run daily and with `--release`. L07 takes `--today`. L08 works without the M1.1 inventory. L14 calls the scrub script.
- [ ] CLI `lint [--release] [--today D] [paths]`, `check` (render, then lint); text output only.
- Self-check: the skeleton (with the exclusions the rules name), `common/library-common.md` (at most 900 words) and `spec/skill-format.md` (at most 1,500 words) lint clean, and each rule reports a non-zero count of files checked; the three `invalid-*` fact examples fail as intended.
- Check: full `unittest` run green; each of the 17 rules has at least one failing and one passing test.

### T4 Bridge spike (M0b.3), sub-tasks a to f
- [ ] Guard: all work in a throwaway worktree of the KB repository placed where the write guard's worktree exemption applies; the main checkout is never edited, locked or run; `git worktree add` writing the main checkout's `.git` metadata is the one expected write there. No run is started, no lock is taken, no scheduled run, no publish; the lock is confirmed free first and the work stays outside the daily run window. Test S5 by calling the integrity check function directly. Print where the imported KB package comes from (an editable install could load main-checkout code) and set `PYTHONDONTWRITEBYTECODE`. The Flux indexer writes while it watches the folder (S8). The throwaway branch and worktree are removed when T4 closes, with the owner's OK.
- [ ] Sub-tasks and questions exactly as `spec/kb-bridge.md` section 6. Sub-tasks d and e use the manifest from T2, so T4 starts after T2's fixes. Sub-task a's agent dispatch is budgeted (about 40k); if it cannot be isolated as above, stop and ask the owner.
- [ ] Two result files: generic findings (tracked, no KB internals) and concrete findings (local). Each S-question ends with result, evidence and what it changes in K1 to K8. The folder name inside the snapshot (skill ID versus slug) is settled here.

### T5 Trial of the test method (M0b.4), TR-01 to TR-03
- [ ] Step 0: read which tier consumes each pack today (local config). Report the tier and the cost estimate; if Opus-tier, go to the owner before running (two scenarios, TR-01 and TR-03, is the fallback). Name the grader per scenario: a different model from the one that ran it, Opus for Opus-tier answers, Sonnet with a 25% Opus sample for Sonnet-tier answers (`spec/test-method.md` section 3).
- [ ] Freeze pack versions, token counts and scenario text; write the facts extracts (first-party sources, `unverified` unless checked); the same extract for both conditions.
- [ ] 3 runs per condition per scenario; blind, shuffled grading, each answer graded twice; the owner grades one with and one without answer per scenario at the end (about 30 minutes of owner time).
- [ ] Record load tokens, total tokens, cost per run, grader variance, owner-grader difference, standard error, and the win and not-worth-keeping rules applied to each pack; findings per rubric dimension.
- Check: summary in the `spec/test-method.md` section 8 format; raw material only in `docs/evidence-local/trial/`; method changes proposed, not applied silently.

### T6 Shared scripts
- [ ] Read the Scripts folder index first. Add wrappers for lint, render and check in the folder's own scripting language and conventions, taking the repository path as a parameter and using `LIBRARY_PYTHON`; update the index. No library logic in the wrappers.
- Check: each wrapper runs from a different working directory and returns the tool's exit code.

### T7 Close-out
- [ ] Update `tracker.yml`, `matrix.yml` if tools cover a requirement, and `spec/budget.md` with measured load and grade costs (replacing A-7 and A-9 where measured). Decide or list for M1 the open M0 items: the stale "60 to 90 days" comment, C1 and C2 in the stage-ID pattern, a `not-applicable` status.
- [ ] Tag `tools-v0.1.0` after gates I and R. Before the merge request, run the scrub script on the tree, the file names, every commit message and every added line in the branch.
- Exit (ROADMAP): tools tested, spike findings reported, gates I and R passed, coherence review passed, owner approves the merge.

## Order and parallelism
T0 hardening and the spec fixes first. Then T2 fixes, T3 and T1 (sequential or sub-agent batches). T4 starts after the T2 fixes; T5 step 0 can start any time and T5 runs once the tier and cost are settled. T6 after T3; T7 last. Stop and re-plan after two substantial batches or at 25% over budget.
