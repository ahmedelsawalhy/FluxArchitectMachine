#!/usr/bin/env bash
# One-time setup per clone: use the tracked hooks for this repository and all its worktrees.
set -eu
root="$(git rev-parse --show-toplevel)"
git -C "$root" config core.hooksPath scripts/hooks
chmod +x "$root"/scripts/hooks/* "$root"/scripts/*.sh 2>/dev/null || true
[ -s "$root/docs/evidence-local/scrub-terms.txt" ] || echo "warning: docs/evidence-local/scrub-terms.txt is missing; every commit will be refused until you create it" >&2
echo "hooks installed (core.hooksPath = scripts/hooks)"
