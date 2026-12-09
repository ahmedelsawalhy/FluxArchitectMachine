# Publishing to the public repository

This repository is public. Everything that leaves the machine goes through `scripts/scrub-check.sh`, which refuses forbidden terms
and absolute local paths and never prints the text it matched. The term list is local and untracked (`docs/evidence-local/`,
which must never be committed: the check fails if anything under that folder is tracked).

## What is checked, and when

| What | How | When |
|---|---|---|
| Staged files and file names | `scripts/scrub-check.sh --staged` | pre-commit hook |
| Commit message | `scripts/scrub-check.sh --message FILE` | commit-msg hook |
| Commits being pushed (messages, added lines, added file names) and annotated tag messages | `--history` and `--added`, and `--message` for a tag | pre-push hook |
| Whole tree | `scripts/scrub-check.sh` | lint rule L14, and before every release |

The hooks are installed with `scripts/install-hooks.sh` (it sets `core.hooksPath`). A checkout that lacks `scripts/hooks` (an older
branch) has no hooks: run the checks by hand.

## Text that does not pass through a hook

Write the text to a file and check it before posting:

```
bash scripts/scrub-check.sh --message pr-body.txt
```

Do this for pull request titles and bodies, release notes, issue text and tag annotations created outside `git tag -a`. A tag
annotation is also checked when the tag is pushed.

## Before a merge or a release

1. `bash scripts/scrub-check.sh` (tree).
2. `bash scripts/scrub-check.sh --added <base>..HEAD` and `--history <base>..HEAD`: these find text that a later commit removed.
3. If either fails, rebuild the branch history before it is pushed. Pushed history is public history.

## Term list

Categories: client names, local roots, code identifiers, tool names, folders and files, roles. Matching is on normalised text (case,
`_`, `-`, punctuation, white space and camelCase variants, also across a line wrap). A line that starts with `=` is matched exactly:
use it for an identifier whose normal form is an ordinary phrase. A missing or empty list fails the check; it never passes unchecked.
