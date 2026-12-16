#!/usr/bin/env bash
# DRILL COPY (drills/, 16 Dec 2026): cal_fe/tools/reconcile.sh extended with PRE (baseline capture) and POST (drill reconciliation)
# modes using drills/drill_reconcile.py. Guard-checked, masked (mask.py + DEMO mask), read-only on the box.
# Usage:
#   drill_reconcile.sh PRE  <run_dir>/drill.env [DAY or -]
#   drill_reconcile.sh POST <run_dir>/drill.env <RUN_ID> [ENTRY_CASH or -]
#   drill_reconcile.sh FLAT <DAY> [OUT_DIR]
set -uo pipefail
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$D/transport.sh" || exit 78
if ! guard_clear; then echo "guard window: not run"; exit 7; fi

MODE="${1:-}"
[[ "$MODE" = "PRE" || "$MODE" = "POST" || "$MODE" = "FLAT" ]] || { echo "usage: drill_reconcile.sh <PRE|POST|FLAT> ..."; exit 2; }
DAY_TAG="$(TZ=America/Chicago date +%m%d)"
ENTRY_CASH=""; RUN=""; DRILL="18:30"; DRILL_KIND=""; DRILL_SIDE="1"; VERIFIED_RT="-1"

if [ "$MODE" = "FLAT" ]; then
  DAY="${2:-}"; OUT="${3:-$D}"
  [[ "$DAY" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}$ ]] || { echo "FLAT requires DAY YYYY-MM-DD"; exit 2; }
else
  ENV="${2:-}"; [ -f "$ENV" ] || { echo "missing drill.env ($ENV)"; exit 2; }
  OUT="$(cd "$(dirname "$ENV")" && pwd)"; ENV="$OUT/$(basename "$ENV")"
  v() { sed -n "s/^$1=//p" "$ENV" | tail -1; }
  DAY="$(v DAY)"; DRILL="$(v DRILL)"; DRILL_KIND="$(v DRILL_KIND)"
  DRILL_SIDE="$(v DRILL_SIDE)"; [ -n "$DRILL_SIDE" ] || DRILL_SIDE="1"
  VERIFIED_RT="$(v VERIFIED_RT)"; [ -n "$VERIFIED_RT" ] || VERIFIED_RT="-1"
  if [ "$MODE" = "PRE" ]; then
    [ "${3:-}" = "-" ] && DAY=""
    [ -n "${3:-}" ] && [ "${3:-}" != "-" ] && DAY="$3"
  else
    RUN="${3:-}"; ENTRY_CASH="${4:-}"; [ "$ENTRY_CASH" = "-" ] && ENTRY_CASH=""
    [[ "$RUN" =~ ^[A-Za-z0-9_-]{4,64}$ ]] || { echo "POST requires RUN id"; exit 2; }
    [[ -z "$ENTRY_CASH" || "$ENTRY_CASH" =~ ^[0-9]{4,6}\.[0-9]{2}$ ]] || { echo "bad ENTRY_CASH"; exit 2; }
    [ -s "$OUT/pre_baseline.json" ] || { echo "missing $OUT/pre_baseline.json (run PRE first)"; exit 2; }
  fi
fi

mkdir -p "$OUT"
td="$(mktemp -d)" || exit 2
t="$td/drill_reconcile.py"
trap 'rm -rf "$td"' EXIT
co=-1; [ "$MODE" = FLAT ] || co="$(v CASH_ONLY)"
python3 -I "$D/baseline.py" "$OUT" render "$D/drill_reconcile.py" "$t" "$MODE" "$DAY" "$ENTRY_CASH" "$RUN" "$DRILL" "$DRILL_KIND" "$DRILL_SIDE" "$VERIFIED_RT" "$co" || exit 2
out="$(mktemp "$OUT/reconcile_${MODE}.XXXXXX")" || exit 2
job_capture "$t" 300 "$out" && grep -qx "RESULT: RECONCILED" "$out" || { echo "RESULT: UNRESOLVED"; exit 1; }
case "$MODE" in
 PRE) op=second; [ -z "$DAY" ] && op=first
      python3 -I "$D/baseline.py" "$OUT" "$op" "$out" || exit 1 ;;
 POST) python3 -I "$D/baseline.py" "$OUT" post "$out" || exit 1
       grep -E '^drill arithmetic: kind D[12] \| pre_cash [0-9.]+ \| gross [-0-9.]+ \| final_cash [0-9.]+ \| charges [0-9.]+ \| new_confirmedProfit [-0-9.]+ \| new_modelProfit [-0-9.]+ \| new_dayPnl [-0-9.]+$' "$out" || exit 1 ;;
esac
echo "RESULT: RECONCILED"
