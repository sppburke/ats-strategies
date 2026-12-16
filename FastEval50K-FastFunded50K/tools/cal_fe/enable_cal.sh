#!/usr/bin/env bash
# CALIBRATION COPY (bot/cal_fe, 16 Dec 2026): rehearsal_fe/enable_row.sh with the no-switch-off enable job fp_3_enable_cal.py (R139 note 5).
# enable_row.sh <tag>: switch the one DEMO FastEval50K row on (R103 7.7). fp_3_enable.py is expected to stop on NinjaTrader's
# "Order Confirmation" notice (14 Dec: the notice opens, validation and rollback are blocked, the row stays on). Only that exact
# interruption is accepted: then conf_ok.py must acknowledge the notice, and fp_3_inspect_on.py must pass. Anything else: STOP.
set -uo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7; H=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe
DAY=$(TZ=America/Chicago date +%m%d)   # 16 Dec: evidence names carry the CT date (was a fixed 1215_ prefix; Wednesday must not overwrite Tuesday's)
tag="$1"
M() { python3 -I /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'; }
job_ok() { [ -s "$1" ] && ! grep -q '^\[job.sh\] still running' "$1" && [ "$(grep -v '^[[:space:]]*$' "$1" | tail -1)" = "[exit 0]" ]; }
if bash /mnt/data/orderflox-research/box/guard.sh; then echo "guard window: not run"; exit 7; fi
e=$H/${DAY}_${tag}_enable.txt; c=$H/${DAY}_${tag}_conf_ok.txt; i=$H/${DAY}_${tag}_inspect_on.txt
timeout 650 bash $T/job.sh /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/cal_fe/fp_3_enable_cal.py 570 2>&1 | tr -d '\r' | M > $e; rc=$?
[ $rc -eq 0 ] || { echo "STOP: enable job pipeline failed ($rc)"; exit 9; }
grep -E "^Before switch|^Dispatched|^Switch could not|^DEMO final|^enabled accounts|^STOP" $e | cut -c1-200
branch=""
if job_ok $e && grep -q "^enabled accounts: \['DEMO'\]" $e; then
  branch=clean; echo "enable confirmed without the notice"
else
  # R104 7.7: the COMPLETE documented interruption (14 Dec 03_enable_b.txt), in this order, and nothing else failing.
  python3 - "$e" <<'PY' || { echo "STOP: unexpected enable outcome; inspect before anything else"; exit 9; }
import sys, re
L = [l.rstrip() for l in open(sys.argv[1]) if l.strip()]
want = [r"^Before switch \| rows read 271 of 271 \| DEMO rows observed \[\(1, False\), \(2, False\)\] \| enabled \[\] \| unreadable \[\] \| scan complete$",
        r"^Checking click point for one DEMO enable attempt$",
        r"^Dispatched one DEMO enable click$",
        r"^Switch could not be confirmed: new NinjaTrader window\(s\) left open: \['Order Confirmation'\]$",
        r"^After switch \| rows read 271 of 271 \| DEMO rows observed \[\(1, True\), \(2, False\)\] \| enabled \[\(1, 'DEMO'\)\] \| unreadable \[\] \| scan complete$",
        r"^DEMO final observed state: True$",
        # 15 Dec (A3 17:03 and D2 20:36, reproducible since the 16:00 install restored the charts): while the notice is open, one
        # restored 'Chart - ES MAR27' window reports itself modal, so fp_3_enable.py's blockers() (sorted) lists it before the notice.
        # Accept only these known forward/paper chart titles (MAR27 until NinjaTrader's next rollover date) in front of the notice.
        r"^Rollback could not be confirmed: NinjaTrader dialog blocks the switch: \[(?:'Chart - ES MAR27', ){0,2}(?:'Chart - NQ MAR27', )?'Order Confirmation'\]$",
        r"^After rollback \| rows read 271 of 271 \| DEMO rows observed \[\(1, True\), \(2, False\)\] \| enabled \[\(1, 'DEMO'\)\] \| unreadable \[\] \| scan complete$",
        r"^DEMO after rollback: True$",
        r"^STOP: enable validation failed; see the observed states above$",
        r"^\[exit 1\]$"]
if len(L) != len(want) or not all(re.match(w, l) for w, l in zip(want, L)):   # R105 7.7: no assert (python -O would skip it)
    raise SystemExit("not the documented interruption")
PY
  branch=notice; echo "documented Order Confirmation interruption (row on); acknowledging the notice"
fi
timeout 200 bash $T/job.sh $H/conf_ok.py 100 2>&1 | tr -d '\r' | M > $c; rc=$?
grep -E "^windows|^acknowledged|NOT the expected" $c | cut -c1-160
if [ "$branch" = notice ]; then
  [ $rc -eq 0 ] && job_ok $c && grep -qx "windows 1" $c && grep -qx "acknowledged; still open: False" $c && ! grep -q "NOT the expected notice" $c || { echo "STOP: the notice was not acknowledged as expected"; exit 9; }
else
  [ $rc -eq 0 ] && job_ok $c && grep -qx "windows 0" $c || { echo "STOP: unexpected window after a clean enable"; exit 9; }
fi
timeout 650 bash $T/job.sh $H/fp_3_inspect_on.py 570 2>&1 | tr -d '\r' | M > $i; rc=$?
grep -E "^Grid inspection|^INSPECTION OK|^STOP" $i | cut -c1-200
[ $rc -eq 0 ] && job_ok $i && grep -q "^INSPECTION OK" $i || { echo "STOP: inspection after enable failed"; exit 9; }
echo "ROW ON: $tag"
