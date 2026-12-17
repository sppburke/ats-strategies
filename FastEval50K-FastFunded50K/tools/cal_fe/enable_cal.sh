#!/usr/bin/env bash
# B2 only, after the watch START. A missing completion is never permission to retry.
set -uo pipefail
umask 077
C=$(cd -- "$(dirname -- "$0")" && pwd) || exit 1
H="$C/../rehearsal_fe"
tag=${1:-}
ENV=${2:-"$C/run_20261217/cal.env"}
[[ $# -le 2 && $tag == cal ]] || { echo "usage: enable_cal.sh cal [<run>/cal.env]"; exit 2; }
python3 -IB "$C/check_env.py" "$ENV" || exit 2
R=$(dirname -- "$ENV")
evening=$(sed -n 's/^EVENING=//p' "$ENV")
start=$(sed -n 's/^START_BY=//p' "$ENV")
export TZ=America/Chicago
DAY=$(date +%m%d) || exit 2
startsec=$(date -d "$evening $start" +%s) || exit 2
deadline=$((startsec - 180))   # B3 gets at least three minutes
[[ $(date +%F) == "$evening" && $(date +%H%M) =~ ^18(0[6-9]|1[0-2])$ ]] || { echo "STOP: outside B2"; exit 2; }
M() { timeout -k 5 "$1" python3 -IB /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'; }
job_ok() {
  [[ $(grep -oF '[exit ' "$1" | wc -l) == 1 && $(grep -v '^[[:space:]]*$' "$1" | tail -1) == "[exit 0]" ]] &&
    ! grep -Eq '^(STOP:|DEMO click returned|Switch could not|\[job.sh\] still running)' "$1"
}
e=$H/${DAY}_${tag}_enable.txt; c=$H/${DAY}_${tag}_conf_ok.txt; i=$H/${DAY}_${tag}_inspect_on.txt
for file in "$e" "$c" "$i" "$R/enable.started" "$R/enable.ok" "$R/enable.failed"; do
  if [[ -e $file || -L $file ]]; then echo "STOP: existing enable attempt, possibly in flight or uncertain. Never retry."; exit 9; fi
done
tmp=$(mktemp -d) || exit 2
attempted=no
finish() {
  if [[ $attempted == yes ]]; then
    echo "STOP: enable may be in flight or its outcome uncertain. Signal failure, report immediately and never retry."
  fi
  rm -rf -- "$tmp"
}
trap finish EXIT
trap 'exit 9' INT TERM HUP
# Preserve the transport status even after an apparent success marker.
python3 -IB - "$C" > "$tmp/job.sh" <<'PYJOB' || exit 2
import sys
from pathlib import Path
sys.path.insert(0, str(Path(sys.argv[1]).parent))
from session_off.session_fe import private_launcher
print(private_launcher())
PYJOB
dispatch() {
  local source=$1 seconds=$2 limit=$3 receipt=$4 guard now rc
  local job="$tmp/${source##*/}"
  [[ $(head -1 "$source") == "# timeout=$seconds" ]] || exit 2
  # A queued job must still fit its full desktop timeout when it actually starts.
  # The desktop agent reads the timeout from line one. Never change the originals.
  {
    echo "# timeout=$seconds"
    echo "import time"
    echo "if time.time() + $seconds + 5 >= $deadline: raise SystemExit('STOP: B2 deadline')"
    tail -n +2 "$source"
  } > "$job" || exit 2
  timeout -k 2 10 bash /mnt/data/orderflox-research/box/guard.sh > "$tmp/guard" 2>&1; guard=$?
  [[ $guard == 1 && ! -s "$tmp/guard" ]] || { echo "STOP: guard"; exit 7; }
  now=$(date +%s) || exit 2
  # Include kill grace and launch/clock headroom, even on the last inspection.
  (( now + limit + 10 < deadline )) || { echo "STOP: insufficient time before B3 reserve"; exit 9; }
  if [[ $attempted == no ]]; then
    (set -C; echo "$now" > "$R/enable.started") || { echo "STOP: possible enable in flight. Never retry."; exit 9; }
    attempted=yes
  fi
  timeout -k 5 "$limit" bash "$tmp/job.sh" "$job" "$seconds" 2>&1 | tr -d '\r' | M "$limit" > "$receipt"; rc=$?
  (( rc == 0 )) || { echo "STOP: job pipeline failed ($rc)"; exit 9; }
  now=$(date +%s) || exit 2
  (( now < deadline )) || { echo "STOP: B2 deadline"; exit 9; }
}
dispatch "$C/fp_3_enable_cal.py" 570 650 "$e"
grep -E "^Before switch|^Dispatched|^Switch could not|^DEMO final|^enabled accounts|^STOP" "$e" | cut -c1-200
branch=""
if job_ok "$e" && [[ $(grep '^Dispatched' "$e") == "Dispatched one DEMO enable click" &&
                      $(grep '^DEMO final observed state:' "$e") == "DEMO final observed state: True" &&
                      $(grep '^enabled accounts:' "$e") == "enabled accounts: ['DEMO']" ]]; then
  branch=clean; echo "enable confirmed without the notice"
else
  # R104 7.7: the COMPLETE documented interruption (14 Dec 03_enable_b.txt), in this order, and nothing else failing.
  python3 -IB - "$e" <<'PY' || { echo "STOP: unexpected enable outcome; inspect before anything else"; exit 9; }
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
dispatch "$H/conf_ok.py" 100 200 "$c"
grep -E "^windows|^acknowledged|NOT the expected" "$c" | cut -c1-160
if ! job_ok "$c" || grep -q 'NOT the expected notice' "$c"; then
  echo "STOP: confirmation failed"; exit 9
elif [[ $branch == notice ]]; then
  [[ $(grep '^windows' "$c") == "windows 1" && $(grep '^acknowledged' "$c") == "acknowledged; still open: False" ]] ||
    { echo "STOP: the notice was not acknowledged as expected"; exit 9; }
elif [[ $(grep '^windows' "$c") != "windows 0" ]]; then
  echo "STOP: unexpected window after a clean enable"; exit 9
fi
dispatch "$H/fp_3_inspect_on.py" 570 650 "$i"
if ! job_ok "$i" || [[ $(grep '^INSPECTION OK' "$i") != 'INSPECTION OK: 271 rows, FastEval50K row 1 on, every other row off' ]]; then
  echo "STOP: inspection after enable failed"; exit 9
fi
attempted=confirmed
echo "ROW ON: $tag"
