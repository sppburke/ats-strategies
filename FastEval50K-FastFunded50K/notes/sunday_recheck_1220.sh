#!/usr/bin/env bash
# NOT the authoritative Sunday procedure: that is ord_fe/RUNBOOK_ord_fe.md "Sunday re-verification before A2, 15:30-16:05", whose
# saved reads (ord_fe/sunday-verify-*) the post-flat packet and the one-micro setup need. This helper only rehearses or double-checks
# the recovery procedure (it adds 7.4) into its own private folder. See NOTES/HANDOVER_1219.md section 5.0.
# sunday_recheck_1220.sh <label>: impl_recrec/PROCEDURE_record_recovery.md §§7.1, 7.2, 7.5, 7.3, 7.4 (in that order, as §7.1 says)
# against the preserved swap receipt (record swap PASS 18 Dec 17:13). Sunday 20 Dec: the 15:30 gate, before A2 (label sun).
# Saturday 19 Dec: one rehearsal against the real post-swap state (label sat); its private folder is deleted after the verdicts.
# Fresh receipts go to a NEW private folder $RS/recheck-<label>-XXXXXXXX; $R and the original receipts are never touched.
# Prints only fixed verdict lines and counts: no log lines, no account names, no receipts.
set -uo pipefail
umask 077
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
H="$B/rehearsal_fe"; C="$B/cal_fe"; CH="$C/tools"; RR="$B/impl_recrec"; RS="$B/impl_recswap/recswap"
REC_DIR="$RS/receipt-xvz4axhd"
MASK=(python3 -I /mnt/data/orderflox-research/playback/mask.py)
label=${1:?label: sat or sun}
guard() { bash /mnt/data/orderflox-research/box/guard.sh; [ $? -eq 1 ] || { echo "STOP: guard active (or guard error)"; exit 7; }; }
lastline() { grep -v '^[[:space:]]*$' "$1" | tail -1; }
[ -s "$REC_DIR/expected_replacement.json" ] || { echo "STOP: swap receipt missing"; exit 2; }
# RUNBOOK_record_swap.md:45: the accepted plan must still say all four dates 2026-12-18, confirmed -22.38, model and daily -22.50,
# empty status and cleared recovery (read from the preserved plan; the account line is never read out).
python3 -I - "$REC_DIR/expected_replacement.json" <<'PY' || { echo "STOP: plan values"; exit 2; }
import json, sys
from decimal import Decimal as D
r = json.load(open(sys.argv[1]))["replacement"]
ok = (all(r[k] == "2026-12-18" for k in ("lastEod", "confirmedDate", "modelDate", "dayPnlDate"))
      and D(r["confirmedProfit"]) == D("-22.38") and D(r["modelProfit"]) == D("-22.50") and D(r["dayPnl"]) == D("-22.50")
      and r["status"] == "" and r["recoveryRequired"] == "0" and r["pendingSignal"] == "" and r["pendingDate"] == "")
print("PLAN VALUES: " + ("OK (dates 2026-12-18, confirmed -22.38, model/day -22.50, status empty, recovery cleared)" if ok else "MISMATCH"))
sys.exit(0 if ok else 1)
PY
RECHECK=$(mktemp -d "$RS/recheck-$label-XXXXXXXX") || exit 1
POST_SR="$RECHECK/state.txt"; POST_TF="$RECHECK/tabs.txt"; POST_ROWS="$RECHECK/rows.txt"
echo "RECHECK FOLDER: impl_recswap/recswap/$(basename "$RECHECK")"

# 7.1 fresh masked state read
guard
bash "$H/box_ps.sh" "$H/state_read.ps1" 90 "" > "$POST_SR"; rc=$?
echo "7.1 state read: exit=$rc"; [ $rc -eq 0 ] || { echo "STOP: 7.1"; exit 1; }

# 7.2 complete run-shutdown check
python3 -I "$H/runs_check.py" "$POST_SR" > "$RECHECK/runs.txt" 2>&1; rc=$?
echo "7.2 runs_check: exit=$rc | $(lastline "$RECHECK/runs.txt")"; [ $rc -eq 0 ] || { echo "STOP: 7.2"; exit 1; }

# 7.5 fresh account and grid views (UI jobs; a job passes only on its own final [exit 0] line)
sleep 10; guard
timeout 330 bash /mnt/data/orderflox-research/box/a7/job.sh "$H/tabs_full.py" 300 2>&1 \
  | tr -d '\r' | "${MASK[@]}" | sed -E 's/DEMO[0-9]+/DEMO/g' > "$POST_TF"; rc=$?
echo "7.5 account view: exit=$rc | final line: $(lastline "$POST_TF")"
[ $rc -eq 0 ] && [ "$(lastline "$POST_TF")" = "[exit 0]" ] || { echo "STOP: 7.5 account view"; exit 1; }
sleep 10; guard
timeout 330 bash /mnt/data/orderflox-research/box/a7/job.sh "$H/fp_5_remove_old_check.py" 300 2>&1 \
  | tr -d '\r' | "${MASK[@]}" | sed -E 's/DEMO[0-9]+/DEMO/g' > "$POST_ROWS"; rc=$?
echo "7.5 grid view: exit=$rc | final line: $(lastline "$POST_ROWS")"
[ $rc -eq 0 ] && [ "$(lastline "$POST_ROWS")" = "[exit 0]" ] || { echo "STOP: 7.5 grid view"; exit 1; }

# 7.3 offline replacement and evidence check
python3 -I "$RR/verify_record_recovery.py" verify --expected "$REC_DIR/expected_replacement.json" \
  --post-sr "$POST_SR" --post-tf "$POST_TF" --post-rows "$POST_ROWS" > "$RECHECK/verify.txt" 2>&1; rc=$?
echo "7.3 verify: exit=$rc | PASS lines $(grep -c '^PASS' "$RECHECK/verify.txt") | FAIL lines $(grep -c '^FAIL' "$RECHECK/verify.txt") | $(grep '^VERDICT' "$RECHECK/verify.txt" | tail -1)"

# 7.4 stopped check: must exit 3 with only the pre-replacement record assertions failing
R3=$(python3 -I -c 'import json,sys; print(json.load(open(sys.argv[1]))["run"])' "$REC_DIR/expected_replacement.json")
python3 -I "$CH/state_eval.py" stopped "$POST_SR" --day 2026-12-18 --run "$R3" --expect-recovery True --route r3 \
  > "$RECHECK/stopped.txt" 2>&1; rc=$?
echo "7.4 stopped: exit=$rc (required 3) | PASS lines $(grep -c '^PASS' "$RECHECK/stopped.txt") | FAIL: $(grep '^FAIL' "$RECHECK/stopped.txt" | sed -E 's/  -> .*//; s/^FAIL //' | paste -sd ';')"
echo "7.4 $(grep '^VERDICT' "$RECHECK/stopped.txt" | tail -1 | sed -E 's/\| run [0-9a-f]+/| run R3/')"
