#!/usr/bin/env bash
# Run the library tools: scripts/run-tools.sh lint|render|check [options]
# The interpreter comes from LIBRARY_PYTHON (default: python). No interpreter path is stored in this repository.
set -eu
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root"
exec "${LIBRARY_PYTHON:-python}" -m tools.library.cli "$@"
