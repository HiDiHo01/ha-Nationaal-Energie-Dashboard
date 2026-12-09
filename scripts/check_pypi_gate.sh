#!/usr/bin/env bash
# Execute the actual inline workflow checks in the offline test harness.
set -euo pipefail
root="$(cd -- "$(dirname -- "$0")/.." && pwd)"
[[ $# -eq 1 ]] || exit 2
case "$1" in
    release_gate|name_check|owner_approval|artifact_check) ;;
    *) echo "Unknown publication check: $1" >&2; exit 2 ;;
esac
# Extract only the named indented run block. No YAML dependency in the tests.
script=$(awk -v anchor="      - &$1" '
    $0 == anchor { found = 1; next }
    found && /^        run: \|$/ { body = 1; next }
    body && /^          / { print substr($0, 11); next }
    body && /^$/ { print ""; next }
    body { exit }
    END { if (!body) exit 1 }
' "$root/.github/workflows/pypi-publish.yaml")
[[ -n "$script" ]]
bash -c "$script"
