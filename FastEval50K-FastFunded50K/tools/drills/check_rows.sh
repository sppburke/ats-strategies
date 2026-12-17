#!/usr/bin/env bash
# Before setup and after the session removes the disabled row. Read-only CHECK modes only.
set -uo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
. "$D/transport.sh" || exit 78
OUT="$1"
H="$(v H)"
for f in fp_5_old_class_check fp_5_remove_old_check; do
  dest="$(mktemp "$OUT/$f.XXXXXX")" || exit 2
  job_capture "$H/$f.py" 300 "$dest" && grep -qx 'enabled accounts: \[\]' "$dest" &&
    grep -qxE 'DEMO (FastPass50K|FastEval50K) rows: 0 \| rows 270' "$dest" || exit 9
done
echo "No drill rows. All 270 rows off."
