#!/usr/bin/env bash
# CALIBRATION COPY (bot/cal_fe/tools, 16 Dec 2026): rehearsal_fe/reconcile.sh using the calibration copy of demo_reconcile2.py (R139 E2).
# reconcile.sh <FLAT|CAL|ACCOUNT> <trading date YYYY-MM-DD or -> [entry cash 12345.67 or -] [run id]: run demo_reconcile2.py on a7-max
# (masked); CAL needs the calibration run id (R3, from the heartbeat; R105 7.9 A/B); ACCOUNT = account and database only (install
# step 12, R107 2.3). Evidence rehearsal_fe/<MMDD>_reconcile_<mode>_<HHMMSS>_<pid>.txt (MMDD = the CT date) (unique per attempt, R107 2.12).
set -uo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7; H=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe
DAY=$(TZ=America/Chicago date +%m%d)   # 16 Dec: evidence names carry the CT date (was a fixed 1215_ prefix; Wednesday must not overwrite Tuesday's)
job_ok() {   # R102 7.7: the box script's own result is the LAST non-empty line "[exit 0]"; a job.sh timeout line fails
  [ -s "$1" ] && ! grep -q '^\[job.sh\] still running' "$1" && [ "$(grep -v '^[[:space:]]*$' "$1" | tail -1)" = "[exit 0]" ]
}
mode="$1"; day="$2"; [ "$day" = "-" ] && day=""; entry_cash="${3:-}"; [ "$entry_cash" = "-" ] && entry_cash=""; run="${4:-}"   # CAL: entry cash, run id R3
[[ -z "$entry_cash" || "$entry_cash" =~ ^[0-9]{4,6}\.[0-9]{2}$ ]] || { echo "entry cash as 12345.67"; exit 2; }
[[ -z "$run" || "$run" =~ ^[A-Za-z0-9_-]{4,64}$ ]] || { echo "run id: letters, digits, - or _"; exit 2; }
[ "$mode" != CAL ] || [ -n "$run" ] || { echo "CAL needs the run id (4th argument)"; exit 2; }
[[ "$mode" = FLAT || "$mode" = CAL || "$mode" = ACCOUNT ]] || { echo "mode FLAT, CAL or ACCOUNT"; exit 2; }
if bash /mnt/data/orderflox-research/box/guard.sh; then echo "guard window: not run"; exit 7; fi
HS=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/cal_fe/tools   # R139 E2: the calibration copy of demo_reconcile2.py
t=$(mktemp --suffix=.py); sed -e "s/^MODE = \"__MODE__\"$/MODE = \"$mode\"/" -e "s/^DAY = \"__DAY__\"$/DAY = \"$day\"/" -e "s/^ENTRY_CASH = \"__ENTRY_CASH__\"/ENTRY_CASH = \"$entry_cash\"/" -e "s/^RUN = \"__RUN__\"/RUN = \"$run\"/" $HS/demo_reconcile2.py > $t
out=${CAL_EVIDENCE_DIR:-$H}/${DAY}_reconcile_${mode}_$(TZ=America/Chicago date +%H%M%S)_$$.txt
timeout 400 bash $T/job.sh $t 300 2>&1 | tr -d '\r' | python3 -I /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g' > $out; rc=$?; rm -f $t
grep -E "^RESULT|^FAIL|calibration arithmetic|^new executions|^POSTING|^entry-side debit|^checks:" $out | cut -c1-240; echo "evidence: $out"
[ $rc -eq 0 ] && grep -q "^RESULT: RECONCILED" $out && job_ok $out   # R103 7.7: the pipeline status too
