#!/usr/bin/env bash
# DRILL COPY (drills/, 16 Dec 2026): rehearsal_fe/row_setup.sh with signed B8 fees and configurable box/evidence paths.
# Usage: row_setup_drill.sh <tag> <START_BALANCE> <DRILL_TIME or -> <DRILL_SIDE 1|-1> <HOLD_MIN> <VERIFIED_RT> <CASH_ONLY> <OUT_DIR>
# Creates the disabled one-micro DrillOnly DEMO row. Does not switch the row on. Checks guard.sh; masks all output.
set -uo pipefail
D="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
. "$D/transport.sh" || exit 78
DAY="$(TZ=America/Chicago date +%m%d)"
[ $# -ge 8 ] || { echo "usage: row_setup_drill.sh <tag> <START_BALANCE> <DRILL_TIME|-> <DRILL_SIDE> <HOLD_MIN> <VERIFIED_RT> <CASH_ONLY> <OUT_DIR>"; exit 2; }
tag="$1"; bal="$2"; dt="$3"; side="$4"; [ "$dt" = "-" ] && dt=""
hold="$5"; vrt="$6"; co="$7"; OUT="$8"
[[ "$tag" =~ ^[A-Za-z0-9_-]{1,40}$ ]] || { echo "bad tag"; exit 2; }
[[ "$bal" =~ ^[0-9]+(\.[0-9]{1,2})?$ ]] || { echo "bad balance"; exit 2; }
[[ -z "$dt" || "$dt" =~ ^([01][0-9]|2[0-3]):[0-5][0-9]$ ]] || { echo "bad drill time"; exit 2; }
[[ "$side" = "1" || "$side" = "-1" ]] || { echo "bad side"; exit 2; }
[[ "$hold" =~ ^[1-9][0-9]*$ ]] || { echo "bad hold minutes"; exit 2; }
[[ "$vrt" = "-1" || "$vrt" =~ ^[0-9]+(\.[0-9]{1,4})?$ ]] || { echo "bad verified round turn"; exit 2; }
[[ "$co" = "-1" || "$co" =~ ^[0-9]+(\.[0-9]{1,4})?$ ]] || { echo "bad cash-only entry debit"; exit 2; }
if [ "$co" != "-1" ]; then
  python3 -I -c 'import sys; v, c = float(sys.argv[1]), float(sys.argv[2]); sys.exit(0 if v > 0 and 0 <= c <= v else 1)' "$vrt" "$co" \
    || { echo "bad cash-only calibration: requires VerifiedRoundTurn > 0 and 0 <= CashOnly <= VerifiedRoundTurn"; exit 2; }
fi
if ! guard_clear; then echo "guard window: not run"; exit 7; fi
python3 -I "$D/baseline.py" "$OUT" setup "$bal" "$dt" "$side" "$hold" "$vrt" "$co" || { echo "check row settings, signed B8 fees and 2.00 model cost"; exit 2; }
python3 -I "$D/hold_request.py" "$OUT" "$(v DRILL_KIND)" "$(v EVENING)" || { echo "defer drill"; exit 2; }
env_digest="$(sha256sum < "$OUT/drill.env")" || exit 2
[ ! -e "$OUT/row.ready" ] || exit 2
d="$(mktemp -d)"
trap 'rm -rf "$d"' EXIT
for f in fp_1_configure_drill fp_2_press_ok_drill; do
  sed -e "s/^START_BALANCE = '__START_BALANCE__'/START_BALANCE = '$bal'/" \
      -e "s/^DRILL_TIME = '__DRILL_TIME__'/DRILL_TIME = '$dt'/" \
      -e "s/^DRILL_SIDE = '__DRILL_SIDE__'/DRILL_SIDE = '$side'/" \
      -e "s/^DRILL_HOLD = '__DRILL_HOLD__'/DRILL_HOLD = '$hold'/" \
      -e "s/^VERIFIED_RT = '__VERIFIED_RT__'/VERIFIED_RT = '$vrt'/" \
      -e "s/^CASH_ONLY = '__CASH_ONLY__'/CASH_ONLY = '$co'/" \
      "$D/$f.py" > "$d/$f.py"
  cnt="$(grep -c "^START_BALANCE = '$bal'\|^DRILL_TIME = '$dt'\|^DRILL_SIDE = '$side'\|^DRILL_HOLD = '$hold'\|^VERIFIED_RT = '$vrt'\|^CASH_ONLY = '$co'" "$d/$f.py")"
  [ "$cnt" = "6" ] || { echo "placeholders not filled in $f ($cnt)"; exit 2; }
done
echo "$(TZ=America/Chicago date +%H:%M:%S) CT configure: start $bal, drill time '${dt}', side $side, hold ${hold}m, vrt $vrt, cashOnly $co"
cfg_out="$OUT/${DAY}_${tag}_configure.txt"
ok_out="$OUT/${DAY}_${tag}_press_ok.txt"
job_run "$d/fp_1_configure_drill.py" 1200 > "$cfg_out"; rc=$?
[ "$rc" = "0" ] && job_ok "$cfg_out" && ! grep -q "^STOP" "$cfg_out" || { echo "configure job failed"; exit 9; }
grep -q "^missing: \[\]" "$cfg_out" && grep -q "^mismatched: \[\]" "$cfg_out" || { echo "configure not clean"; exit 9; }
job_run "$d/fp_2_press_ok_drill.py" 180 > "$ok_out"; rc=$?
[ "$rc" = "0" ] && job_ok "$ok_out" && ! grep -q "^STOP" "$ok_out" || { echo "press-OK job failed"; exit 9; }
grep -q "^Saved: top row DEMO / FastEval50K / MNQ 03-27, disabled | total grid rows 271" "$ok_out" || { echo "row not saved as expected"; exit 9; }
[ "$(sha256sum < "$OUT/drill.env")" = "$env_digest" ] &&
  (set -C; echo "$env_digest" > "$OUT/row.ready") || exit 9
echo "ROW READY (disabled): $tag"
