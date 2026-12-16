#!/usr/bin/env bash
# reconcile.sh <FLAT|CAL|ACCOUNT> <trading date YYYY-MM-DD or -> [entry cash 12345.67 or -] [run id] [B6 count:sha256] [HH:mm]: run demo_reconcile2.py on a7-max
# (masked); CAL needs the calibration run id (R3, from the heartbeat; R105 7.9 A/B); ACCOUNT = account and database only (install
# step 12, R107 2.3). Evidence rehearsal/<MMDD>_reconcile_<mode>_<HHMMSS>_<pid>.txt (MMDD = the CT date) (unique per attempt, R107 2.12).
set -uo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7; H=$(cd -- "$(dirname -- "$0")" && pwd)
DAY=$(TZ=America/Chicago date +%m%d)   # 16 Dec: evidence names carry the CT date (was a fixed 1215_ prefix; Wednesday must not overwrite Tuesday's)
job_ok() {   # R102 7.7: the box script's own result is the LAST non-empty line "[exit 0]"; a job.sh timeout line fails
  [ -s "$1" ] && ! grep -q '^\[job.sh\] still running' "$1" && [ "$(grep -v '^[[:space:]]*$' "$1" | tail -1)" = "[exit 0]" ]
}
mode="$1"; day="$2"; [ "$day" = "-" ] && day=""; entry_cash="${3:-}"; [ "$entry_cash" = "-" ] && entry_cash=""; run="${4:-}"   # CAL: entry cash, run id R3
[[ -z "$entry_cash" || "$entry_cash" =~ ^[0-9]{4,6}\.[0-9]{2}$ ]] || { echo "entry cash as 12345.67"; exit 2; }
[[ -z "$run" || "$run" =~ ^[A-Za-z0-9_-]{4,64}$ ]] || { echo "run id: letters, digits, - or _"; exit 2; }
[ "$mode" != CAL ] || [ -n "$run" ] || { echo "CAL needs the run id (4th argument)"; exit 2; }
[[ "$mode" = FLAT || "$mode" = CAL || "$mode" = ACCOUNT ]] || { echo "mode FLAT, CAL or ACCOUNT"; exit 2; }
pin=${5:-}; drill=${6:-18:30}
if [[ $mode == FLAT && $drill == - && $# == 7 ]]; then drill=18:30; fi
[[ "$day" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ || ( "$mode" == ACCOUNT && -z "$day" ) ]] || exit 2
[[ "$drill" =~ ^([01][0-9]|2[0-3]):[0-5][0-9]$ ]] || exit 2
if [[ "$mode" == CAL || ( "$mode" == FLAT && -n "$pin$run" ) ]]; then
  [[ "$pin" =~ ^[1-9][0-9]*:[0-9a-f]{64}$ && "$run" =~ ^[0-9a-f]{32}$ ]] || { echo "CAL needs the stopped run and its accepted count:sha256"; exit 2; }
else
  pin=""
fi
. "$(dirname -- "$0")/guard_clear.sh" || exit 7
t=$(mktemp --suffix=.py) || exit 9; sed -e "s/^STOP_PIN = .*$/STOP_PIN = \"$pin\"/" -e "s/^DRILL = .*$/DRILL = \"$drill\"/" -e "s/^MODE = \"__MODE__\"$/MODE = \"$mode\"/" -e "s/^DAY = \"__DAY__\"$/DAY = \"$day\"/" -e "s/^ENTRY_CASH = \"__ENTRY_CASH__\"/ENTRY_CASH = \"$entry_cash\"/" -e "s/^RUN = \"__RUN__\"/RUN = \"$run\"/" $H/demo_reconcile2.py > $t || exit 9
if [[ $mode == FLAT && -n $pin ]]; then
  # Stopped A requires the accepted evidence. The scheduled service supplies its drill as argument six.
  if [[ $# == 7 && $6 == - && -s $7 ]]; then
    python3 "$H/flat_proof.py" bind "$t" "$7" "$day" "$run" "$pin" || exit 9
  elif [[ $# == 6 && $6 == 18:30 && ${CAL_HOME:-} == "$H" ]]; then
    sed -i 's/^FLAT_PROOF = None/FLAT_PROOF = "scheduled"/' "$t" || exit 9
  else
    exit 9
  fi
fi
if [[ $mode == CAL ]]; then
  [[ $# == 7 && -s $7 && -n $entry_cash ]] || exit 9
  python3 -I - "$t" "$7" <<'PYJOB' || exit 9
import json,sys
from pathlib import Path
job = Path(sys.argv[1])
body = job.read_text()
assert body.count('STOPPED = None')==1
body = body.replace('STOPPED = None','STOPPED = '+repr(json.loads(Path(sys.argv[2]).read_text())))
compile(body,str(job),'exec')
job.write_text(body)
PYJOB
fi
out=${CAL_EVIDENCE:-$H}/${DAY}_reconcile_${mode}_$(TZ=America/Chicago date +%H%M%S)_$$.txt
guard_clear
timeout 400 bash "${CAL_JOB:-$T/job.sh}" $t 300 2>&1 | tr -d '\r' | python3 -I "${CAL_MASK:-/mnt/data/orderflox-research/playback/mask.py}" | sed -E 's/DEMO[0-9]+/DEMO/g' > $out; rc=$?; rm -f $t
grep -E "^RESULT|^FAIL|calibration arithmetic|^new executions|^POSTING|^entry-side debit|^checks:" $out | cut -c1-240; echo "evidence: $out"
[ $rc -eq 0 ] && grep -qx "RESULT: RECONCILED" $out && job_ok $out   # R103 7.7: the pipeline status too
