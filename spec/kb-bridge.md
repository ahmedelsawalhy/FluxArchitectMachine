# KB bridge design

Status: M0 design. Proven in M0b.3 (spike), built in M2.5a. Code-level detail is kept locally.

## 1. Purpose

The owner's knowledge-base pipeline (the KB) runs agents unattended each day, and they read knowledge packs held in the KB. The library
replaces those packs with decision skills. The bridge is the smallest set of KB changes that lets the KB read a tagged library release
without weakening its safeguards. Library work never edits the KB directly.

## 2. Snapshot flow

1. The library publishes a tag: the manifest tag is chosen first and written by the render (`--tag`), the tag is then created on that commit, and sync checks that
   the two agree. The render build produces a **built snapshot**: skills, references and a manifest (tag, skill list, files with
   sizes, citation hosts).
2. The KB pins that tag in its configuration. A sync command, run by a person in a KB worktree, copies the snapshot into a guarded
   library folder (a sibling of the old pack folder) and refreshes the generated skills block in each role file.
3. The change is committed and merged by review. Scheduled runs never fetch anything and never write the folder.
4. **Rollback:** sync the previous tag, commit, merge (or revert the merge commit).

Rules: the folder is replaced wholesale and holds nothing KB-owned; a failed sync leaves the old folder untouched; verification uses the tag,
file names and sizes, never content hashing (a KB rule); files use LF line endings; no snapshot path may match a pattern the KB's version
control ignores, because the integrity check would then stop every run.

**No content comparison (OD39 item 12, 2026-12-14).** Sync and the release steps stay strictly within the KB no-hashing rule: no byte
comparison of files anywhere, so a same-size edit stays invisible (section 7). Recording the tag's commit in release evidence:
**technically possible without comparing content; whether the KB rule allows it is not settled.**
- *Technical feasibility.* Git resolves a tag to its commit identifier from its own metadata: the tag reference, and for an annotated tag
  the tag object it points to. This compares no snapshot content, and neither the library nor sync computes a verification digest for it.
- *What exists.* Spike S10 archived a tag's snapshot offline from a local copy of the library repository; K7 (sync) is a planned change
  designed on that result, not built code (M2.5a). No commit resolution has been built or run.
- *The condition.* A git commit identifier is itself a digest that git computed when the commit was made. The KB rule's own wording is
  kept locally, not in this repository, so whether the rule allows relying on that identifier is not verified here; the KB review decides
  it before K7 is built. If it allows it, the pin approval (section 8) records the tag and its resolved commit identifier. If it does not,
  the approval records the tag name and the date only, with the reason the identifier was left out.
- Refusing at sync a tag that resolves to a different commit from the recorded one is not part of this design: K7 pins the tag only, and
  where sync would read a recorded identifier is not settled. The KB review may propose it as a separate K change with its own test.
- The identifier is not compared with the manifest's `built_from_commit`, which is the commit the render ran from and need not be the
  tagged commit.

**Manifest.** `MANIFEST.yml` at the snapshot root. Fields: `release_tag`, `built_from_commit`, `rendered_at`, `skills` (`id`, `path`, `size`, `description`),
`files` (`path`, `size`), `hosts`, `earliest_recheck_by`. Paths are relative to the snapshot root and sizes are bytes of the LF file; the manifest is
not listed in `files`. A host is the lower-case host name of the URL of a verified register fact whose source type is `microsoft`, `official-issuer` or
`standard`; illustrative facts are excluded, and the list covers the whole register, not only cited facts. An empty list is allowed in a daily
build and is an error at release. Library release tags are `vX.Y.Z`.

## 3. Role-to-skill map

A KB-owned file beside the role files (it survives a sync) replaces the pack `roles` and `load` fields. The library owns skill IDs and
descriptions; the KB owns who loads what, and edits the map only by reviewed merge.

| Field | Meaning |
|---|---|
| role | An existing KB role. Unknown roles are a lint error. |
| skill | A skill ID present in the snapshot manifest. Unknown skills are a lint error. |
| load | `always` (read at the start of the task) or `on-demand` (listed with its catalogue line, read when a step needs it). Per role. |
| replaces | Optional: an old pack this skill supersedes for that role. The pack is then not loaded for that role, so the role never pays for both. |

References load only when a skill's step names them.

## 4. Citation-host allow-list

Agent pages may link outside the KB only to trusted hosts. Today that list is every host in the old packs' text. The library's render build
will export the hosts of every verified register fact whose source type is `microsoft`, `official-issuer` or `standard` into the manifest.
The KB reads that list only (never skill text), unions it with the old packs' hosts while both exist, and still removes hosts anyone can
publish on. A pinned library with an empty list is a lint error, because an empty list switches the host check off.

## 5. KB change list

Every change needs KB tests, review in a worktree, and the owner's approval. **Built in** is the work package that merges it; M0b.3 supplies
evidence from a throwaway prototype that is never merged.

| ID | Change | Reason | Test to add | Rollback | Built in |
|---|---|---|---|---|---|
| K1 | Pack lint gains a library pass: manifest present, pinned tag matches, listed files exist with listed sizes, no stray files, no ignored paths. Dormant when no tag is pinned. Required by OD39 item 11 (2026-12-14): the manifest field `earliest_recheck_by` must be present; its value is an ISO date, or null when no cited fact has a re-check date (the render writes null then); a missing field or a value that is not a date is a manifest error, like any other. The run date is a calendar date passed in to the check (as library lint's `--today`), never read from the clock inside it. Once the run date is later than `earliest_recheck_by` (equal is not passed, as in library lint L07), the pass warns, naming the pinned tag and the date; it never errors on this, because an error stops every run, and the warning never hides another error. The warning appears where the KB reports its lint and integrity results for an unattended run; the KB review names that place. Whether the KB lint has a warning level today is not recorded here; if it has none, K1 adds one. | Old format rules reject native skills; a bad snapshot must fail loudly. A pin must not run past its re-check dates unseen. | `library_snapshot_matches_manifest`; `library_size_mismatch_fails`; `library_pass_dormant_without_pin`; with run date 2026-12-14: `library_recheck_date_before_run_date_warns_and_run_continues` (2026-12-13), `library_recheck_date_equal_to_run_date_no_warning` (2026-12-14), `library_recheck_date_after_run_date_no_warning` (2026-12-15), `library_recheck_date_null_no_warning`, `library_recheck_field_missing_or_malformed_fails`, `library_overdue_warning_does_not_hide_size_mismatch`, `library_recheck_warning_reaches_run_report` | Revert; unset the pin | M2.5a |
| K2 | Map loader; skills-for-role returns library rows; role blocks print library paths; `replaces` rule. | Load levels need a home outside the skill. | `map_adds_library_rows`; `unknown_role_or_skill_fails`; `replaced_pack_dropped_for_that_role` | Revert; regenerate role blocks first | M2.5a |
| K3 | Work packets carry library rows with a kind field; comments-only packets stay empty. | Agents read the paths in their packet. | `packet_carries_library_skills`; `comments_only_packet_has_none` | Revert | M2.5a |
| K4 | Citation-host allow-list reads the manifest hosts, unions with old packs; empty list with a pin is an error. | Retiring packs shrinks the list silently; empty disables the check. | `register_host_passes_without_pack`; `retiring_all_packs_keeps_register_hosts`; `open_publishing_hosts_stay_blocked`; `pinned_library_without_hosts_fails` | Revert; re-run page validation first | M2.5a |
| K5 | Prove the integrity check covers the library folder (it already covers the parent): modified, untracked, ignored and lint-failed states each stop a run; a clean committed snapshot does not. | The roadmap assumed a path must be added. | `uncommitted_library_file_stops_run`; `ignored_library_file_stops_run`; `clean_library_passes` | Tests only | M0b.3 (evidence), M2.5a (merge) |
| K6 | Prove the write guard blocks the folder in the scheduled checkout and allows it in a worktree. | Agents must not edit instructions. | `guard_blocks_library_in_scheduled_checkout`; `worktree_may_write_library` | Tests only | M0b.3, M2.5a |
| K7 | Sync command with check and status modes: tag-only pin, snapshot taken by archive from a local copy of the library repository (not a clone: line endings), staged copy, verify, swap by renaming the old folder aside and the staged folder into place (delete the old one last, rename back on failure: a delete cannot be undone), write the pin, refresh role blocks, print the diff (file names and sizes added, removed or changed, never a content diff: section 2). Status mode prints the commit identifier the pinned tag resolves to only if the KB review allows relying on it (section 2); otherwise the tag name alone. Started as a module from the worktree, or it refuses the scheduled checkout. | One reproducible, reversible way in. | `sync_pins_and_copies`; `sync_removes_deleted_skills`; `bad_manifest_leaves_old_folder`; `sync_previous_tag_restores`; `unknown_tag_fails_cleanly` | Sync previous tag, or revert | M2.5a |
| K9 | A line-ending attribute (`text eol=lf`) for the library folder and a decision on long paths, because a fresh clone under the system default writes CRLF and every size check fails. | Spike S3, S10. | `library_files_are_lf_in_a_fresh_clone` | Revert | M2.5a |
| K8 | Reference check extended to the shared role rules and the run playbook, and to library paths. | Retiring a pack must not leave unchecked dangling names. An empty-roles pack fails lint, so retirement means deletion. | `shared_rules_naming_missing_pack_fails`; `playbook_naming_missing_pack_fails`; `missing_library_skill_fails` | Revert | M2.5a (first merge) |

## 6. Open spike questions (M0b.3)

Sub-tasks, each in a throwaway KB worktree: **a** read test; **b** write-guard and integrity matrix; **c** lint interaction and timing;
**d** allow-list diff; **e** snapshot mechanics on the owner's machine; **f** packet size and coexistence.

| ID | Question | Sub-task |
|---|---|---|
| S1 (moved to M2.6: the unattended configuration cannot be started from a worktree) | Can a dispatched agent in the unattended configuration read the copied folder and a relative reference path? | a |
| S2 | Which write routes to the folder succeed in the scheduled configuration (write tools, shell, scripts), and is a worktree sync unaffected? | b |
| S3 | Which version-control states of the folder stop a run, and does a snapshot stay clean here (line endings, ignored names, path length)? | b |
| S4 | Does the existing lint ignore the library folder, and how does it treat a role-file reference to a library path? | c |
| S5 | What does a library lint error do at run start, and how long does the pass take on a full-size snapshot? | c |
| S6 | Which hosts does the allow-list lose when packs retire, and does an empty list disable the check? | d |
| S7 (re-run in M2 with the pilot skills and the first register; until then the union with old packs is mandatory) | Does the register export cover the hosts the pilot skills' links need? | d |
| S8 | Does replacing the folder work with a file indexer running, and what are the snapshot's file count, size and longest path? | e |
| S9 | Does the map keep each role's packet inside the token budget, and does `replaces` prevent double loading? | f |
| S10 | How does sync get a snapshot at a pinned tag with no network at run time, and verify it without hashing? | e |

## 7. Failure modes and safe staging

A lint error, a stale generated role block, an uncommitted or ignored file in the instruction folders, or a dangling pack name stops every
agent run. Stage the work so none of these can happen unseen:

1. Merge K8, then the K5 and K6 tests (no behaviour change).
2. Merge K1 to K4, K7 and K9 with no tag pinned: all dormant, full suite green, lint output unchanged on the real folder.
3. In a worktree (sync is started as a module from the worktree: the installed command line acts on the scheduled checkout): sync the pilot tag, lint, commit,
   check that a fresh clone of that commit with the machine's default settings gives LF library files whose sizes match the manifest (K9), confirm the integrity check is clean, validate real pages, run one real agent dispatch
   (M2.6). Only then ask for merge approval.
4. Merge with the run lock held, outside the daily run window. Move forward by tag only.

The integrity check, not the write guard, is the control for shell and script writes. A packet states the library root and carries library-relative paths. The library's token budget holds only as old packs retire; coexistence is the expensive period.

Other modes: a lost host refuses pages (S6 diff, closed host by host); partial copy (staged swap); double loading (`replaces`); transient file
locks (retries); a same-size edit to a snapshot file is invisible to the KB, so the library tag is the trust anchor.

## 8. Owner approval needed

- Each K merge into the scheduled checkout (K1 to K9).
- The first tag pin, and every later pin change, because it changes what agents read.
- Before the M7 cutover approval and before every later pin (a change back to an older tag included), the release to be pinned passes
  library release-mode lint (no expired fact), run at the tagged commit with `--today` set to the approval date; a release that passed
  when it was tagged does not count. The K1 re-check warning above is in place (OD39 item 11, 2026-12-14). Acceptance: the approval keeps
  that lint output, and an expired fact leaves the prerequisite unmet (library test `test_l07.py`,
  `test_expired_fact_warns_daily_and_fails_at_release`). The approval records the tag, and its resolved commit identifier only if the KB
  review allows it; otherwise the tag name and the date, with the reason (section 2). The M7 and M8 order stays.
- Moving any role from packs to library skills, and deleting any pack.
- Whether to extend the integrity check to the KB's own tooling folder (the sync code sits outside it today).
- Any production run, restart or cutover; the merge timing.
