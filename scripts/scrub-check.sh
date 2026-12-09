#!/usr/bin/env bash
# Public-repository hygiene check. Fails if tracked or staged content, file names or commit text contain
#   (a) a term from the local, untracked list docs/evidence-local/scrub-terms.txt (lines starting with # are comments), or
#   (b) an absolute local path (Windows drive path, UNC path, MSYS or WSL drive path, a /Users/ or /home/ path), or
#   (c) any tracked or staged file under docs/evidence-local/ (that folder is local-only).
# Terms are matched on normalised text: lower case, camelCase split, every run of punctuation, '_', '-' and white space
# collapsed to one space, line ends joined for a second pass (a term wrapped over two lines), NUL bytes removed (UTF-16 text).
# A term-list line that starts with '=' is matched exactly (case-insensitive, raw text): use it for an identifier whose normal
# form is an ordinary phrase.
# Output is file and line (or commit) only: it never prints the matching text (a flagged file name is printed so it can be found).
#
# Usage:
#   scripts/scrub-check.sh                    every tracked file: content and file names (working tree)
#   scripts/scrub-check.sh --staged           staged content and staged file names (pre-commit hook)
#   scripts/scrub-check.sh --message FILE     a commit message, PR text, tag annotation or release notes
#   scripts/scrub-check.sh --history REVS...  commit messages of the commits rev-list REVS... selects
#   scripts/scrub-check.sh --added REVS...    added lines and added file names of those commits (catches text later removed)
# Exit: 0 clean, 1 findings, 2 the check could not run (missing term list, git failure): it never passes unchecked.
# Environment: SCRUB_TERMS overrides the term-list path and SCRUB_ROOT the repository root (tests only).
set -u
export LC_ALL=C
root="${SCRUB_ROOT:-$(git rev-parse --show-toplevel)}"
terms_src="${SCRUB_TERMS:-$root/docs/evidence-local/scrub-terms.txt}"
[ -s "$terms_src" ] || { echo "scrub-check: term list missing or empty: refusing to pass without it" >&2; exit 2; }

work=$(mktemp -d) || exit 2
trap 'rm -rf "$work"' EXIT

# norm: line-preserving normal form. camelCase is split before lower-casing; bytes above 0x7f (other scripts) are kept.
norm() {
  tr -d '\000\r' | sed -E -e 's/([a-z0-9])([A-Z])/\1 \2/g' -e 's/.*/\L&/' -e 's/[^a-z0-9\x80-\xff]+/ /g' -e 's/^ //; s/ $//'
}
bom=$'\xef\xbb\xbf'; bom16a=$'\xff\xfe'; bom16b=$'\xfe\xff'
terms="$work/terms"; exact="$work/exact"
# Byte-order marks, control characters, comments and blank lines removed. Exact terms ('=' lines) and normalised terms are split.
sed -e "1s/^$bom//" -e "1s/^$bom16a//" -e "1s/^$bom16b//" "$terms_src" | tr -d '\000' | sed -e 's/[[:cntrl:]]//g' -e '/^[[:space:]]*#/d' \
  -e '/^[[:space:]]*$/d' > "$work/clean"
grep '^=' "$work/clean" | sed -e 's/^=[[:space:]]*//' -e 's/[[:space:]]*$//' | tr 'A-Z' 'a-z' | sed -e '/^$/d' | sort -u > "$exact"
grep -v '^=' "$work/clean" | norm | sed -e '/^[[:space:]]*$/d' | sort -u > "$terms"
[ -s "$terms" ] || [ -s "$exact" ] || { echo "scrub-check: term list has no terms: refusing to pass" >&2; exit 2; }

# A single letter and colon only counts when it is not the end of a longer word (so https:// is not matched).
path_re='(^|[^A-Za-z0-9])[A-Za-z]:[\\/][^[:space:]]|(^|[^A-Za-z0-9_.-])/[a-zA-Z]/[A-Za-z0-9_$.-]|/mnt/[a-zA-Z]/|/cygdrive/[a-zA-Z]/|/Users/[A-Za-z0-9_.-]|/home/[A-Za-z0-9_.-]|(^|[^\\])\\\\[A-Za-z0-9_.$?-]+\\[A-Za-z0-9_.$-]|\\\\\\\\[A-Za-z0-9_.$?-]+\\\\\\\\[A-Za-z0-9_.$-]'
binary_ext='png|jpe?g|gif|ico|pdf|zip|woff2?|ttf|eot'
evidence='docs/evidence-local/'

status=0
fail_setup() { echo "scrub-check: $1" >&2; exit 2; }
note() { echo "$1: $2"; status=1; }

scan_text() { # scan_text FILE LOCATION: reports term, wrapped-term and path findings for one text; sets status
  local f="$1" loc="$2" lines
  tr -d '\000' < "$f" > "$work/raw"
  norm < "$work/raw" > "$work/norm"
  tr 'A-Z' 'a-z' < "$work/raw" > "$work/lower"
  lines=$({ grep -n -F -f "$terms" "$work/norm"; grep -n -F -f "$exact" "$work/lower"; } | cut -d: -f1 | sort -un)
  if [ -n "$lines" ]; then
    echo "$lines" | sed "s|^|term: $loc:|"; status=1
  elif tr '\n' ' ' < "$work/norm" | tr -s ' ' | grep -q -F -f "$terms"; then
    note "term-wrapped" "$loc:0"
  fi
  lines=$(grep -n -E -e "$path_re" "$work/raw" | cut -d: -f1)
  if [ -n "$lines" ]; then echo "$lines" | sed "s|^|local-path: $loc:|"; status=1; fi
}
scan_names() { # reads file names on stdin; reports those with a term or a path
  local n
  cat > "$work/names"; [ -s "$work/names" ] || return 0
  norm < "$work/names" > "$work/names.norm"
  tr 'A-Z' 'a-z' < "$work/names" > "$work/names.lower"
  { grep -n -F -f "$terms" "$work/names.norm" | cut -d: -f1; grep -n -F -f "$exact" "$work/names.lower" | cut -d: -f1
    grep -n -E -e "$path_re" "$work/names" | cut -d: -f1; } | sort -un | while read -r n; do
    echo "file-name: $(sed -n "${n}p" "$work/names"):0"
  done > "$work/names.out"
  if [ -s "$work/names.out" ]; then cat "$work/names.out"; status=1; fi
}
text_has_hit() { # FILE -> success when scan_text would report anything (silent)
  local before=$status hit
  status=0; scan_text "$1" x > "$work/quiet.out"; hit=$status; status=$before
  [ "$hit" -eq 1 ]
}

mode="${1:-}"
case "$mode" in
  ""|--staged)
    if [ "$mode" = "--staged" ]; then
      git -C "$root" diff --cached --name-only --diff-filter=ACMR > "$work/files" || fail_setup "git failed"
    else
      git -C "$root" ls-files > "$work/files" || fail_setup "git failed"
    fi
    tracked_evidence=$(git -C "$root" ls-files -- "$evidence")
    if [ -n "$tracked_evidence" ]; then note "local-evidence-tracked" "docs/evidence-local is local only but has tracked or staged files"; fi
    while IFS= read -r f; do
      case "$f" in "$evidence"*) continue ;; esac
      if printf '%s' "$f" | grep -q -i -E "\.($binary_ext)$"; then continue; fi
      if [ "$mode" = "--staged" ]; then git -C "$root" show ":$f" > "$work/blob" 2>/dev/null || fail_setup "cannot read staged $f"
      else [ -f "$root/$f" ] || continue; cp "$root/$f" "$work/blob"; fi
      scan_text "$work/blob" "$f"
    done < "$work/files"
    grep -v "^$evidence" "$work/files" > "$work/files.public"
    scan_names < "$work/files.public"   # not in a pipeline: it sets status
    ;;
  --message)
    f="${2:?usage: --message FILE}"
    [ -f "$f" ] || fail_setup "message file not found"
    scan_text "$f" "$f"
    ;;
  --history|--added)
    shift
    [ "$#" -gt 0 ] || fail_setup "usage: $mode REVS..."
    commits=$(git -C "$root" rev-list "$@") || fail_setup "rev-list failed"
    for c in $commits; do
      if [ "$mode" = "--history" ]; then
        git -C "$root" log -1 --format=%B "$c" > "$work/body"
      else
        # Every parent's diff for a merge (-m), the root commit included; only the two file-header lines are dropped.
        { git -C "$root" diff-tree -a -r -p -m --root --no-renames --no-color -U0 --format= "$c" | grep -a '^+' | grep -a -v -E '^\+\+\+ (b/|/dev/null)'
          git -C "$root" diff-tree -r -m --root --no-renames --diff-filter=ACMRT --name-only --no-commit-id "$c"; } > "$work/body"
        if git -C "$root" diff-tree -r -m --root --no-renames --diff-filter=ACMRT --name-only --no-commit-id "$c" | grep -q "^$evidence"; then
          echo "commit: $c (adds a file under docs/evidence-local)"; status=1
        fi
      fi
      if text_has_hit "$work/body"; then echo "commit: $c"; status=1; fi
    done
    ;;
  *) echo "usage: scrub-check.sh [--staged | --message FILE | --history REVS... | --added REVS...]" >&2; exit 2 ;;
esac

if [ "$status" -eq 0 ]; then echo "scrub-check: clean"; else echo "scrub-check: FAILED"; fi
exit "$status"
