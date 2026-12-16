#!/usr/bin/env bash
# row_setup.sh <tag> <START_BALANCE> <DRILL_TIME or - for none> <DRILL_SIDE 1|-1>: create the one-micro DrillOnly DEMO row (disabled).
# Runs fp_1_configure_v18.py then fp_2_press_ok_v18.py with the placeholders filled; evidence in rehearsal/<MMDD>_<tag>_*.txt (MMDD = the CT date).
# The enable step is separate and belongs to the supervisor during calibration.
set -uo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7; H=$(cd -- "$(dirname -- "$0")" && pwd)
OUT=${CAL_EVIDENCE:-$H}
DAY=$(TZ=America/Chicago date +%m%d)   # 16 Dec: evidence names carry the CT date (was a fixed 1215_ prefix; Wednesday must not overwrite Tuesday's)
tag="$1"; bal="$2"; dt="$3"; side="$4"; [ "$dt" = "-" ] && dt=""
[[ "$bal" =~ ^[0-9]+(\.[0-9]{1,2})?$ ]] || { echo "bad balance"; exit 2; }
[[ -z "$dt" || "$dt" =~ ^([01][0-9]|2[0-3]):[0-5][0-9]$ ]] || { echo "bad drill time"; exit 2; }
[[ "$side" = "1" || "$side" = "-1" ]] || { echo "bad side"; exit 2; }
. "$(dirname -- "$0")/guard_clear.sh" || exit 7
M() { python3 -I "${CAL_MASK:-/mnt/data/orderflox-research/playback/mask.py}" | sed -E 's/DEMO[0-9]+/DEMO/g'; }
job_ok() {   # R102 7.7: the box script's own result is the LAST non-empty line "[exit 0]"; a job.sh timeout line fails
  [ -s "$1" ] && ! grep -q '^\[job.sh\] still running' "$1" && [ "$(grep -v '^[[:space:]]*$' "$1" | tail -1)" = "[exit 0]" ]
}
[[ $bal == 50565.08 && $side == 1 && ( ( $tag == flat && -z $dt ) || ( $tag == cal && $dt == 18:30 ) ) ]] || exit 2
expires=${CAL_SETUP_EXPIRES:-$((EPOCHSECONDS+1450))}
[[ $expires =~ ^[0-9]{10}$ ]] || exit 2
d=$(mktemp -d) || exit 9
for f in fp_1_configure_v18 fp_2_press_ok_v18; do
  sed -e "s/^EXPIRES = 0$/EXPIRES = $expires/" -e "s/^START_BALANCE = '__START_BALANCE__'/START_BALANCE = '$bal'/" -e "s/^DRILL_TIME = '__DRILL_TIME__'/DRILL_TIME = '$dt'/" \
      -e "s/^DRILL_SIDE = '__DRILL_SIDE__'/DRILL_SIDE = '$side'/" $H/$f.py > $d/$f.py
  [ "$(grep -c "^START_BALANCE = '$bal'\|^DRILL_TIME = '$dt'\|^DRILL_SIDE = '$side'" $d/$f.py)" = "3" ] || { echo "placeholders not filled in $f"; rm -rf $d; exit 2; }
done
echo "$(TZ=America/Chicago date +%H:%M:%S) CT configure: balance $bal, drill time '${dt}', side $side"
guard_clear
timeout 1300 bash "${CAL_JOB:-$T/job.sh}" $d/fp_1_configure_v18.py 1200 2>&1 | tr -d '\r' | M > $OUT/${DAY}_${tag}_configure.txt; rc=$?   # whole pipeline (pipefail), R103 7.7
grep -E "^missing:|^mismatched:|^STOP" $OUT/${DAY}_${tag}_configure.txt | cut -c1-240
# R101 9.4: the job's own exit status and no STOP line, besides the clean readback.
# job.sh itself always exits 0; the box script's own exit code is its last line "[exit N]".
[ "$rc" = "0" ] && job_ok $OUT/${DAY}_${tag}_configure.txt && ! grep -q "^STOP" $OUT/${DAY}_${tag}_configure.txt || { echo "configure job failed: $(tail -1 $OUT/${DAY}_${tag}_configure.txt)"; rm -rf $d; exit 9; }
grep -q "^missing: \[\]" $OUT/${DAY}_${tag}_configure.txt && grep -q "^mismatched: \[\]" $OUT/${DAY}_${tag}_configure.txt || { echo "configure not clean"; rm -rf $d; exit 9; }
form=$(sed -n 's/^CONFIGURED FORM //p' "$OUT/${DAY}_${tag}_configure.txt")
[[ $form =~ ^([1-9][0-9]*)[[:blank:]]([1-9][0-9]*)$ ]] || exit 9
sed -i "s/^EXPECTED_FORM = (0, 0)/EXPECTED_FORM = (${BASH_REMATCH[1]}, ${BASH_REMATCH[2]})/" "$d/fp_2_press_ok_v18.py" || exit 9
guard_clear
timeout 300 bash "${CAL_JOB:-$T/job.sh}" $d/fp_2_press_ok_v18.py 180 2>&1 | tr -d '\r' | M > $OUT/${DAY}_${tag}_press_ok.txt; rc=$?   # whole pipeline (pipefail), R103 7.7
grep -E "^Saved:|^STOP" $OUT/${DAY}_${tag}_press_ok.txt | cut -c1-240
rm -rf $d
[ "$rc" = "0" ] && job_ok $OUT/${DAY}_${tag}_press_ok.txt && ! grep -q "^STOP" $OUT/${DAY}_${tag}_press_ok.txt || { echo "press-OK job failed: $(tail -1 $OUT/${DAY}_${tag}_press_ok.txt)"; exit 9; }
grep -q "^Saved: top row DEMO / FastEval50K / MNQ 03-27, disabled | total grid rows 271" $OUT/${DAY}_${tag}_press_ok.txt || { echo "row not saved as expected"; exit 9; }
echo "ROW READY (disabled): $tag"
