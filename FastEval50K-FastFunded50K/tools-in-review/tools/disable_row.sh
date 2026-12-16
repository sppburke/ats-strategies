#!/usr/bin/env bash
# disable_row.sh <tag>: switch the one DEMO FastEval50K row off and enforce the inspection (R103 7.7).
set -uCo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7; H=$(cd -- "$(dirname -- "$0")" && pwd)
DAY=$(TZ=America/Chicago date +%m%d)   # 16 Dec: evidence names carry the CT date (was a fixed 1215_ prefix; Wednesday must not overwrite Tuesday's)
tag="$1"
M() { python3 -I "${CAL_MASK:-/mnt/data/orderflox-research/playback/mask.py}" | sed -E 's/DEMO[0-9]+/DEMO/g'; }
job_ok() { [ -s "$1" ] && ! grep -q '^\[job.sh\] still running' "$1" && [ "$(grep -v '^[[:space:]]*$' "$1" | tail -1)" = "[exit 0]" ]; }
. "$(dirname -- "$0")/guard_clear.sh" || exit 7
d=${CAL_EVIDENCE:-$H}/${DAY}_${tag}_disable.txt; i=${CAL_EVIDENCE:-$H}/${DAY}_${tag}_inspect_off.txt
[[ $tag == flat_a8 || $tag == flat_a12 ]] || exit 2
guard_clear
[[ $# == 8 ]] || exit 2
out=${CAL_EVIDENCE:?}/$tag
mkdir "$out" || exit 9
bash "$H/flat_job.sh" tabs_full > "$out/view" || exit 9
if [[ $tag == flat_a8 ]]; then active=A7; else active=A11; fi
python3 "$H/flat_proof.py" read "$out/read.ps1" "$CAL_EVIDENCE/$active.sr" || exit 9
bash "$H/box_ps.sh" "$out/read.ps1" 30 > "$out/sr" || exit 9
python3 "$H/cal_check.py" flat_off "$out" "$EPOCHSECONDS" "$@" || exit 9
guard_clear
timeout 650 bash "${CAL_JOB:-$T/job.sh}" "$out/disable.py" 570 2>&1 | tr -d '\r' | M > $d; rc=$?
grep -E "^Before switch|^DEMO |^enabled accounts|^STOP" $d | cut -c1-200
[ $rc -eq 0 ] && job_ok "$d" && ! grep -Eq '^(STOP|Switch could not)' "$d" || exit 9
sed -n 's/^OFF heartbeat //p' "$d" > "$out/heartbeat" || exit 9
[[ $(wc -l < "$out/heartbeat") == 1 ]] || exit 9
case $(cat "$CAL_EVIDENCE/off_mode") in
  interlocked)
    grep -Fxq 'Dispatched one DEMO disable click' "$d" && grep -Fxq 'enabled accounts: []' "$d" || exit 9 ;;
  owner)
    expiry=$(sed -n 's/^OWNER inspection required before //p' "$d")
    [[ $expiry =~ ^([0-9]{10})(\.0)?$ ]] || exit 9
    deadline=${BASH_REMATCH[1]}
    guard_clear
    remaining=$(( deadline - EPOCHSECONDS - 2 ))
    (( remaining > 0 && remaining <= 50 )) || exit 9
    echo "Owner only. Verify current idle account, evidence and exact row on the console."
    echo "If still authorized, switch it OFF by hand and type OFF here within $remaining seconds."
    read -r -t "$remaining" reply < /dev/tty && [[ $reply == OFF ]] && (( EPOCHSECONDS < deadline - 2 )) || exit 9 ;;
  *) exit 9 ;;
esac
sed -n 's/^OFF audit //p' "$d" > "$out/latest" || exit 9
[[ $(wc -l < "$out/latest") == 1 ]] || exit 9
guard_clear
timeout 650 bash "${CAL_JOB:-$T/job.sh}" $H/fp_3_inspect_off.py 570 2>&1 | tr -d '\r' | M > $i; rc=$?
grep -E "^INSPECTION OK|^STOP" $i | cut -c1-200
[ $rc -eq 0 ] && job_ok $i && grep -Fxq 'INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off' "$i" || { echo "STOP: inspection after disable failed"; exit 9; }
echo "ROW OFF: $tag"
