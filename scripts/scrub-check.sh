#!/usr/bin/env bash
# Fails if any tracked or staged file contains a term from the local, untracked scrub list.
# Usage: scripts/scrub-check.sh   (run before every commit; the term list is docs/evidence-local/scrub-terms.txt)
set -u
root="$(git rev-parse --show-toplevel)"
terms="$root/docs/evidence-local/scrub-terms.txt"
[ -f "$terms" ] || { echo "scrub list missing: $terms"; exit 2; }
hits=$(git -C "$root" grep -n -i -F -f "$terms" -- . ':!docs/evidence-local' ':!scripts/scrub-check.sh' 2>/dev/null)
if [ -n "$hits" ]; then echo "$hits"; echo "scrub-check: FAILED"; exit 1; fi
echo "scrub-check: clean"
