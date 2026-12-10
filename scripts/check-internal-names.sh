#!/usr/bin/env bash
# Scan tracked files for internal names listed in the INTERNAL_DENYLIST secret.
#
# INTERNAL_DENYLIST is newline-separated. Blank lines and lines starting
# with '#' (comments) are ignored. Each other line is matched as a fixed
# string, case-insensitively, against the tracked files. Only "file:line" is
# printed for each hit; the patterns themselves are never printed. If
# INTERNAL_DENYLIST is empty (for example on pull requests from forks, which
# don't get secrets), the scan is skipped with a warning.
set -uo pipefail

cd "$(git rev-parse --show-toplevel)"

if [ -z "$(printf '%s' "${INTERNAL_DENYLIST:-}" | tr -d '[:space:]')" ]; then
  echo "::warning::INTERNAL_DENYLIST is not set or empty; skipping the internal-name scan."
  exit 0
fi

patterns="$(mktemp)"
trap 'rm -f "$patterns"' EXIT
# Normalise CRLF, and drop blank lines and comment lines (lines whose first
# non-whitespace character is '#'). stderr is discarded so nothing about the
# pattern file's contents can leak through an error message.
printf '%s\n' "$INTERNAL_DENYLIST" | tr -d '\r' | grep -v '^[[:space:]]*$' | grep -v '^[[:space:]]*#' > "$patterns" 2>/dev/null

count="$(wc -l < "$patterns" | tr -d ' ')"
if [ "$count" = "0" ]; then
  echo "::warning::INTERNAL_DENYLIST has no patterns (only blank lines or comments); skipping the internal-name scan."
  exit 0
fi

# -I skip binary, -i ignore case, -F fixed strings, -n line numbers,
# -o print only the matched text (discarded below), -z NUL after the file name
# so paths containing ':' are still parsed correctly.
hits="$(git grep -I -i -F -n -o -z -f "$patterns" -- . 2>/dev/null \
  | tr '\0' ':' \
  | cut -d: -f1,2 \
  | sort -t: -k1,1 -k2,2n -u)"

if [ -n "$hits" ]; then
  n="$(printf '%s\n' "$hits" | wc -l | tr -d ' ')"
  echo "Internal-name scan failed: ${n} location(s) matched the internal denylist."
  printf '%s\n' "$hits" | while IFS= read -r loc; do
    echo "::error file=${loc%%:*},line=${loc##*:}::Internal name found at ${loc}"
  done
  exit 1
fi

echo "Internal-name scan passed (${count} denylist entries checked)."
