#!/usr/bin/env bash
# enable_row.sh <tag>: switch the one DEMO FastEval50K row on (R103 7.7).
# Flat tests only. A supervisor at the console may dismiss the informational notice during A.
set -uo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7; H=$(cd -- "$(dirname -- "$0")" && pwd)
DAY=$(TZ=America/Chicago date +%m%d)   # 16 Dec: evidence names carry the CT date (was a fixed 1215_ prefix; Wednesday must not overwrite Tuesday's)
tag="$1"
[[ $tag == flat || $tag == flat_a11 ]] || { echo "Flat tests only"; exit 2; }
M() { python3 -I "${CAL_MASK:-/mnt/data/orderflox-research/playback/mask.py}" | sed -E 's/DEMO[0-9]+/DEMO/g'; }
job_ok() { [ -s "$1" ] && ! grep -q '^\[job.sh\] still running' "$1" && [ "$(grep -v '^[[:space:]]*$' "$1" | tail -1)" = "[exit 0]" ]; }
. "$(dirname -- "$0")/guard_clear.sh" || exit 7
e=${CAL_EVIDENCE:-$H}/${DAY}_${tag}_enable.txt; c=${CAL_EVIDENCE:-$H}/${DAY}_${tag}_conf_ok.txt; i=${CAL_EVIDENCE:-$H}/${DAY}_${tag}_inspect_on.txt
guard_clear
if [[ $tag == flat ]]; then
  bash "$H/box_ps.sh" "${INSTALL_DIR:?}/old_excluded.ps1" 60 | grep -Fx 'old authority excluded' || exit 9
  bash "$H/box_ps.sh" "$H/install_next/empty.ps1" 60 | grep -Fx 'DEMO files now: 0' || exit 9
fi
job=$(mktemp --suffix=_enable.py) || exit 9
sed "s/^EXPIRES = 0$/EXPIRES = $((EPOCHSECONDS+550))/" "$H/fp_3_enable.py" > "$job" || exit 9
guard_clear
timeout 650 bash "${CAL_JOB:-$T/job.sh}" "$job" 570 2>&1 | tr -d '\r' | M > $e; rc=$?
[ $rc -eq 0 ] || { echo "STOP: enable job pipeline failed ($rc)"; exit 9; }
grep -E "^Before switch|^Dispatched|^Switch could not|^DEMO final|^enabled accounts|^STOP" $e | cut -c1-200
if job_ok "$e" && grep -Fxq "enabled accounts: ['DEMO']" "$e" && ! grep -Eq '^(STOP|Switch could not|Rollback)' "$e"; then
  echo "enable confirmed without the notice"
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
        r"^STOP: enable validation failed; see the observed states above$",
        r"^\[exit 1\]$"]
if len(L) != len(want) or not all(re.match(w, l) for w, l in zip(want, L)):   # R105 7.7: no assert (python -O would skip it)
    raise SystemExit("not the documented interruption")
PY
  echo "Documented informational notice left for supervised A. Dismiss it by hand within 45 s."
  sleep 45
fi
guard_clear
timeout 200 bash "${CAL_JOB:-$T/job.sh}" $H/conf_ok.py 100 2>&1 | tr -d '\r' | M > $c; rc=$?
grep -E "^windows|^acknowledged|NOT the expected" $c | cut -c1-160
  [ $rc -eq 0 ] && job_ok $c && grep -qx "windows 0" $c || { echo "STOP: unexpected window after a clean enable"; exit 9; }
guard_clear
timeout 650 bash "${CAL_JOB:-$T/job.sh}" $H/fp_3_inspect_on.py 570 2>&1 | tr -d '\r' | M > $i; rc=$?
grep -E "^Grid inspection|^INSPECTION OK|^STOP" $i | cut -c1-200
[ $rc -eq 0 ] && job_ok $i && grep -q "^INSPECTION OK" $i || { echo "STOP: inspection after enable failed"; exit 9; }
echo "ROW ON: $tag"
