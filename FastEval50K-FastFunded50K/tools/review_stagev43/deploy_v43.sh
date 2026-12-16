#!/usr/bin/env bash
# deploy_v43.sh (16 Dec): after R144 approves v43 and the stager's v43 arm, deploy the arm (old stager kept as .before_v43) and pin
# V43 = the approved file. With R144 code patches: apply them to impl_v43 and review_live40 first, recompile clean, run the harness,
# then PATCHED=<new sha256> bash deploy_v43.sh. Owner 16 Dec 11:14: "v43 if approved, else v41 (Recommended)".
set -euo pipefail
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot; I=$B/install_fe; S=$B/review_stagev43
r=/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/R144_fasteval_live40.md
code=$(tail -c 900 $r | grep -o -E 'RESULT: [A-Z0-9 ]*' | head -1 | sed 's/ *$//')
stg=$(tail -c 900 $r | grep -o -E 'RESULT STAGER: [A-Z0-9 ]*' | head -1 | sed 's/ *$//')
echo "R144: $code | $stg"
case "$code" in
  "RESULT: V43 READY FOR ORDINARY DEMO OBSERVATIONS") want=77744951f71c1ec1b475ea1eecf03e2496b48354c84a5a8497fac9ee8bd2d0f4 ;;
  "RESULT: V43 READY FOR ORDINARY DEMO OBSERVATIONS AFTER FIXES") want=${PATCHED:?"R144 requires patches: apply them, then PATCHED=<sha256>"} ;;
  *) echo "R144 does not approve v43: stage v41"; exit 2 ;;
esac
[ "$stg" = "RESULT STAGER: DELTA READY" ] || [ "${STAGER_FIXED:-0}" = 1 ] || { echo "stager arm not DELTA READY: apply its fixes, then STAGER_FIXED=1"; exit 2; }
v=$(sha256sum $B/impl_v43/FastEval50K.cs | cut -c1-64)
[ "$v" = "$want" ] || { echo "impl_v43/FastEval50K.cs ($v) is not the approved file ($want)"; exit 2; }
[ "$(sha256sum $B/review_live40/FastEval50K_v43.cs | cut -c1-64)" = "$v" ] || { echo "review_live40/FastEval50K_v43.cs differs"; exit 2; }
cmp -s $I/stage_fe.sh $S/stage_fe.sh.approved_r141 || { echo "the deployed stager is not the R141-approved one"; exit 2; }
grep -q '^V43=' $I/pins.env && { echo "V43 already pinned"; exit 2; }
cp -p $I/stage_fe.sh $I/stage_fe.sh.before_v43; cp -p $I/pins.env $I/pins.env.before_v43
cp -p $S/stage_fe.sh.proposed $I/stage_fe.sh; printf 'V43=%s\n' "$v" >> $I/pins.env
bash -n $I/stage_fe.sh && echo "stager v43 arm deployed; pins:" && cat $I/pins.env
