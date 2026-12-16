#!/usr/bin/env bash
# DRILL COPY (drills/, 16 Dec 2026): cal_fe/enable_cal.sh using drills/fp_3_enable_drill.py (refuses rollback switch-off, R139 note 5)
# and configurable box/evidence paths. Checks guard.sh; masks all output; never switches a row off.
# Usage: enable_drill.sh <tag> [OUT_DIR]
set -uo pipefail
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$D/transport.sh" || exit 78
H="${DRILL_TEST_H:-/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe}"
DAY="$(TZ=America/Chicago date +%m%d)"
tag="${1:-}"; OUT="${2:-$D}"
[[ "$tag" =~ ^[A-Za-z0-9_-]{1,40}$ ]] || { echo "usage: enable_drill.sh <tag> [OUT_DIR]"; exit 2; }
if ! guard_clear; then echo "guard window: not run"; exit 7; fi
mkdir -p "$OUT"
e="$OUT/${DAY}_${tag}_enable.txt"; c="$OUT/${DAY}_${tag}_conf_ok.txt"; i="$OUT/${DAY}_${tag}_inspect_on.txt"
today="$(TZ=America/Chicago date +%F)"
[ "$(v EVENING)" = "$today" ] && watch_live && [ "$(date +%s)" -lt "$(TZ=America/Chicago date -d "$today $(v START_BY)" +%s)" ] || exit 3
(set -C; utc_stamp > "$OUT/enable.attempt") || exit 3
job_run "$D/fp_3_enable_drill.py" 570 > "$e"; rc=$?
[ $rc -eq 0 ] || { echo "STOP: enable job pipeline failed ($rc)"; exit 9; }
branch=""
if job_ok "$e" && grep -q "^enabled accounts: \['DEMO'\]" "$e"; then
  branch=clean; echo "enable confirmed without the notice"
else
  # Accept ONLY the documented Order Confirmation interruption (and no rollback switch-off, since fp_3_enable_drill.py refuses desired=False).
  python3 -I - "$e" <<'PY' || { echo "STOP: unexpected enable outcome; inspect before anything else"; exit 9; }
import sys, re
L = [l.rstrip() for l in open(sys.argv[1]) if l.strip()]
want = [r"^Before switch \| rows read 271 of 271 \| DEMO rows observed \[\(1, False\), \(2, False\)\] \| enabled \[\] \| unreadable \[\] \| scan complete$",
        r"^Checking click point for one DEMO enable attempt$",
        r"^Dispatched one DEMO enable click$",
        r"^Switch could not be confirmed: new NinjaTrader window\(s\) left open: \['Order Confirmation'\]$",
        r"^After switch \| rows read 271 of 271 \| DEMO rows observed \[\(1, True\), \(2, False\)\] \| enabled \[\(1, 'DEMO'\)\] \| unreadable \[\] \| scan complete$",
        r"^DEMO final observed state: True$",
        r"^Rollback could not be confirmed: (?:NinjaTrader dialog blocks the switch: \[(?:'Chart - ES MAR27', ){0,2}(?:'Chart - NQ MAR27', )?'Order Confirmation'\]|drill copy: no automated switch-off)$",
        r"^After rollback \| rows read 271 of 271 \| DEMO rows observed \[\(1, True\), \(2, False\)\] \| enabled \[\(1, 'DEMO'\)\] \| unreadable \[\] \| scan complete$",
        r"^DEMO after rollback: True$",
        r"^STOP: enable validation failed; see the observed states above$",
        r"^\[exit 1\]$"]
if len(L) != len(want) or not all(re.match(w, l) for w, l in zip(want, L)):
    raise SystemExit("not the documented interruption")
PY
  branch=notice; echo "documented Order Confirmation interruption (row on); acknowledging the notice"
fi
if [ "$branch" = notice ]; then
  job_run "$D/conf_ok_drill.py" 100 > "$c"; rc=$?
  [ $rc -eq 0 ] && job_ok "$c" && grep -qx "windows 1" "$c" && grep -qx "acknowledged; still open: False" "$c" && ! grep -q "NOT the expected notice" "$c" || { echo "STOP: the notice was not acknowledged as expected"; exit 9; }
fi
job_run "$H/fp_3_inspect_on.py" 570 > "$i"; rc=$?
[ $rc -eq 0 ] && job_ok "$i" && grep -q "^INSPECTION OK" "$i" || { echo "STOP: inspection after enable failed"; exit 9; }
echo "ROW ON: $tag"
