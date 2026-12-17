#!/usr/bin/env bash
# DRILL COPY (drills/, 16 Dec 2026): cal_fe/cal_morning.sh adapted for post-drill stopped verification and reconciliation
# (D1 and D2). The session verifies the bracket exit, flatness and no working orders before switching the row off.
# This script only checks the result. NEVER switch a row off, cancel/close/submit orders, release switches, remove rows,
# send desktop or push notifications, or print NinjaTrader log lines.
# Usage:
#   drill_post.sh <run_dir>/drill.env [poll]
set -uo pipefail
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ENV="${1:-}"; MODE="${2:-}"
[ -f "$ENV" ] || { echo "usage: drill_post.sh <run_dir>/drill.env [poll]"; exit 2; }
OUT="$(cd "$(dirname "$ENV")" && pwd)"; ENV="$OUT/$(basename "$ENV")"
. "$D/transport.sh" || exit 78
FIND="${DRILL_TEST_FIND:-/mnt/data/orderflox-research/box/watch/findings}"
v() { sed -n "s/^$1=//p" "$ENV" | tail -1; }
H="$(v H)"; DH="$(v DH)"; DAY="$(v DAY)"; KIND="$(v DRILL_KIND)"; SIDE="$(v DRILL_SIDE)"; [ -n "$SIDE" ] || SIDE="1"
START_BAL="$(v START_BALANCE)"; FLOOR="$(v PRE_FLOOR)"; [ -n "$FLOOR" ] || FLOOR="-2000"
CONF="$(v PRE_CONFIRMED_PROFIT)"; [ -n "$CONF" ] || CONF="0"
MOD="$(v PRE_MODEL_PROFIT)"; [ -n "$MOD" ] || MOD="0"
DPNL="$(v PRE_DAY_PNL)"; [ -n "$DPNL" ] || DPNL="0"
VRT="$(v VERIFIED_RT)"; [ -n "$VRT" ] || VRT="-1"
ST="$OUT/state.json"; LOG="$OUT/post.log"; DONE="$OUT/post_done"
say() { echo "$(TZ=America/Chicago date '+%F %T') $*" >> "$LOG"; }
finding() { local k="$1"; shift; mkdir -p "$FIND"; printf '%s CT drill post (%s): %s\n' "$(TZ=America/Chicago date '+%F %T')" "$KIND" "$*" > "$FIND/FINDING_drillp_$(TZ=America/Chicago date +%H%M%S_%N)_$k"; }
[ "$MODE" = poll ] && [ -e "$DONE" ] && exit 0
exec 8> "$OUT/.post.lock"; flock -n 8 || exit 0
[ -s "$ST" ] || { say "no state.json: the drill watch did not run"; exit 2; }
if ! guard_clear; then [ "$MODE" = poll ] && exit 0 || { echo "guard window: not run"; exit 7; }; fi

read -r RUN ENTRY HOLD ENTRY_CASH END < <(python3 -I - "$ST" <<'PY'
import json, sys
s = json.load(open(sys.argv[1]))
run = s.get("run") or s.get("run_seen") or "-"
print(run, "yes" if s.get("entry") else "no", (s.get("hold") or {}).get("code", "-"), "%.2f" % s["entry_cash"] if s.get("entry_cash") else "-",
      (s.get("end") or "-").split(":")[0].replace(" ", "_"))
PY
)
[ "$RUN" != "-" ] || { say "no drill run id in state.json"; finding NO_RUN "STOP. No drill run id. Keep everything, report in the session and ask the owner."; touch "$DONE"; exit 2; }

if [ "$MODE" = poll ]; then
  f="$OUT/post_sr_$(TZ=America/Chicago date +%H%M%S_%N).txt"
  bash "$D/box_ps.sh" "$H/state_read.ps1" 90 "" > "$f" 2>&1 || { say "poll: state read failed"; exit 0; }
  frozen="$(python3 -I - "$f" "$RUN" <<'PY'
import sys
kv = {}
for l in open(sys.argv[1], encoding="utf-8", errors="replace"):
    l = l.rstrip("\n")
    if "=" in l and not l.startswith("log: "):
        k, _, v = l.partition("="); kv.setdefault(k, v)
same = all(kv.get("hb1." + k) == kv.get("hb2." + k) for k in ("dispatchUtc", "lastCompletedAuditUtc", "run"))
print("yes" if kv.get("hb2.run") == sys.argv[2] and same and kv.get("hb1.dispatchUtc") else "no")
PY
)"
  if [ "$frozen" = yes ] && python3 -I "$H/runs_check.py" "$f" > /dev/null 2>&1; then
    say "poll: all runs stopped and heartbeat frozen: post-drill checks follow"
  else
    exit 0
  fi
fi

ok=1; out=()
case "$KIND/$END" in
  D1/D1_FLAT|D1/D1_OPEN_HELD|D1/D1_OPEN_UNHELD|D1/D1_OPEN_HANDOFF|D2/D2_FLAT_BRACKET|D2/D2_OPEN_PROTECTED) ;;
  *) ok=0 ;;
esac
[ "$ENTRY" = yes ] && python3 -I "$D/baseline.py" "$OUT" gate || { ok=0; out+=("fault or handoff unresolved"); }
i="$OUT/post_inspect_$(TZ=America/Chicago date +%H%M%S_%N).txt"
job_run "$H/fp_3_inspect_off.py" 570 > "$i"; rc=$?
if [ $rc -eq 0 ] && job_ok "$i" && grep -q '^INSPECTION OK' "$i"; then out+=("row off: INSPECTION OK"); else ok=0; out+=("row inspection FAILED ($i)"); fi

s="$OUT/post_sr_$(TZ=America/Chicago date +%H%M%S_%N)_final.txt"
bash "$D/box_ps.sh" "$H/state_read.ps1" 90 "" > "$s" 2>&1; rc=$?
route="d1"; [ "$KIND" = "D2" ] && route="d2"
if [ "$HOLD" != "-" ] && [ "$HOLD" != "D1_OPEN_HANDOFF" ] && [ "$HOLD" != "D2_OPEN_HANDOFF" ]; then
  route="emergency"
fi
exp="False"; [ "$ENTRY" = yes ] && exp="True"
if [ $rc -eq 0 ]; then
  python3 -I "$DH/drill_state_eval.py" stopped "$s" --day "$DAY" --run "$RUN" --evidence "$OUT" --expect-recovery "$exp" --route "$route" \
    --start "$START_BAL" --floor "$FLOOR" --confirmed-profit "$CONF" --model-profit "$MOD" --day-pnl "$DPNL" \
    --verified-rt "$VRT" --drill-side "$SIDE" > "$s.stopped.txt" 2>&1; se=$?
  if [ "$se" = 0 ] && grep -qxF "VERDICT stopped: PASS | run $RUN" "$s.stopped.txt"; then
    out+=("stopped check passed")
  else
    ok=0; out+=("stopped check unresolved")
  fi
  if [[ "$END" = *OPEN* ]]; then grep -qx files.manual=1 "$s" || ok=0; fi
  python3 -I "$H/runs_check.py" "$s" > /dev/null 2>&1 && out+=("ALL RUNS STOPPED") || { ok=0; out+=("runs_check FAILED"); }
  grep -qx 'files.manual=0' "$s" || out+=("manual switch present (release only after stopped reconciliation and format-9 update; RECOVERY.md 6)")
else
  ok=0; out+=("final state read FAILED")
fi

vf="$OUT/post_tf_$(TZ=America/Chicago date +%H%M%S_%N).txt"
tabs > "$vf"; rc=$?
if [ $rc -eq 0 ] && job_ok "$vf" && grep -q '^RESULT: COMPLETE' "$vf"; then
  sm="$(grep -xE 'SUMMARY: DEMO orders [0-9]+, non-terminal [0-9]+ \| DEMO positions [0-9]+ \| DEMO executions [0-9]+ \| cash -?[0-9]+\.[0-9]{2}' "$vf")"; out+=("account: $sm")
  echo "$sm" | grep -q 'non-terminal 0 | DEMO positions 0 |' || { ok=0; out+=("NOT FLAT or working orders. Keep the switch. No further action."); }
else
  ok=0; out+=("account view FAILED ($vf)")
fi

if [ "$ENTRY" = yes ]; then
  rf="$OUT/post_reconcile_$(TZ=America/Chicago date +%H%M%S_%N).txt"
  bash "$DH/drill_reconcile.sh" POST "$ENV" "$RUN" "$ENTRY_CASH" > "$rf" 2>&1; rc=$?
  if [ $rc -eq 0 ] && grep -qx 'RESULT: RECONCILED' "$rf"; then
    arith="$(grep -m1 '^drill arithmetic:' "$rf" || true)"
    out+=("POST reconciliation: RECONCILED")
    [ -n "$arith" ] && out+=("$arith")
  else
    ok=0; out+=("POST reconciliation FAILED or unresolved (exit $rc)")
  fi
else
  out+=("no entry: no POST drill trade reconciliation (missed or held before entry)")
fi

if [ "$ok" = 1 ]; then
  rel="$(sed -n 's/^log.count=//p' "$s"):$(sed -n 's/^log.sha256=//p' "$s")"
  if [[ "$rel" =~ ^[1-9][0-9]*:[0-9a-f]{64}$ ]]; then out+=("A10 release argument (log lines:digest): $rel"); else ok=0; fi
fi
{
  echo "drill post checks ($KIND) $(TZ=America/Chicago date '+%F %T') CT, run $RUN, watch end: $END, hold: $HOLD"
  printf '%s\n' "${out[@]}"
  echo "RESULT: $([ $ok = 1 ] && echo ALL CHECKS PASSED || echo 'STOP. Keep everything, report in the session and ask the owner.')"
} > "$OUT/post_summary.txt"
say "$(tail -1 "$OUT/post_summary.txt")"
finding POST "$(tail -1 "$OUT/post_summary.txt") (summary $OUT/post_summary.txt)"
touch "$DONE"
[ "$ok" = 1 ]
