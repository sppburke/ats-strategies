#!/usr/bin/env bash
# deploy_ff4.sh (16 Dec): after R145 approves FastFunded50K v4 and the install_ff v4 delta, deploy the reviewed tools over B/install_ff
# (the current folder kept whole as install_ff.before_v4_<MMDD_HHMM>) and pin V4 = the approved v4 file. With R145 patches: apply them
# first (code: PATCHED=<sha256>; tools: TOOLS_FIXED=1 after applying them to review_ff4/tools/install_ff and impl_ff4/tools/install_ff).
set -euo pipefail
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot; I=$B/install_ff; R=$B/review_ff4; T=$R/tools/install_ff
r=/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/R145_ff4_tools.md
code=$(tail -c 900 $r | grep -o -E 'RESULT CODE: [A-Z0-9 ]*' | head -1 | sed 's/ *$//')
tools=$(tail -c 900 $r | grep -o -E 'RESULT TOOLS: [A-Z0-9 ]*' | head -1 | sed 's/ *$//')
echo "R145: $code | $tools"
case "$code" in
  "RESULT CODE: V4 FOR THE ANALYZER CHECK") want=80ef8d5129e6ec200828a12bee700a17a1b1e223d12e708ba92cd84adc132c4f ;;
  "RESULT CODE: V4 AFTER FIXES") want=${PATCHED:?"R145 requires code patches: apply them, then PATCHED=<sha256>"} ;;
  *) echo "R145 does not approve v4: Thursday's check stays on v3"; exit 2 ;;
esac
case "$tools" in
  "RESULT TOOLS: DELTA READY") ;;
  "RESULT TOOLS: DELTA READY AFTER FIXES") [ "${TOOLS_FIXED:-0}" = 1 ] || { echo "apply the tools fixes first, then TOOLS_FIXED=1"; exit 2; } ;;
  *) echo "tools not ready: Thursday's check stays on v3"; exit 2 ;;
esac
v=$(sha256sum $B/impl_ff4/FastFunded50K.cs | cut -c1-64)
[ "$v" = "$want" ] || { echo "impl_ff4/FastFunded50K.cs ($v) is not the approved file ($want)"; exit 2; }
[ "$(sha256sum $R/FastFunded50K_v4.cs | cut -c1-64)" = "$v" ] || { echo "review_ff4/FastFunded50K_v4.cs differs"; exit 2; }
# the deployed tools must still be the R142-approved ones (+ the v3 pin), and the reviewed v4 copy must equal impl_ff4's
[ "$(cd $B/review_ff3/tools/install_ff && find . -type f ! -name pins_ff.env -exec sha256sum {} + | sort -k2)" = \
  "$(cd $I && find . -type f ! -name pins_ff.env -exec sha256sum {} + | sort -k2)" ] \
  || { echo "B/install_ff is no longer exactly the R142-approved tool set (changed or extra files): check by hand"; exit 2; }
[ "$(cat $I/pins_ff.env)" = "V3=d26e1c52fb624b498a9b3279fdf1fb7c89be3f6d6b54401ea02151c6cd08716c" ] || { echo "pins_ff.env is not exactly the v3 pin"; exit 2; }
diff -r -q $T $B/impl_ff4/tools/install_ff > /dev/null || { echo "review_ff4 and impl_ff4 tool copies differ"; exit 2; }
grep -qx 'V4=' $T/pins_ff.env || { echo "the reviewed pins_ff.env has no empty V4= line"; exit 2; }
bk=$B/install_ff.before_v4_$(TZ=America/Chicago date +%m%d_%H%M); cp -rp $I $bk
for f in $(cd $T && find . -type f ! -name pins_ff.env | sed 's#^\./##'); do mkdir -p "$I/$(dirname "$f")"; cp -p "$T/$f" "$I/$f"; done
grep -v '^V4=' $T/pins_ff.env > $I/pins_ff.env; printf 'V4=%s\n' "$v" >> $I/pins_ff.env
bash -n $I/stage_ff.sh && bash -n $I/install_ff.sh && python3 -m py_compile $I/check_funded.py $I/outclear/output_read.py $I/outclear/output_clear.py \
  && rm -rf $I/__pycache__ $I/outclear/__pycache__ && echo "install_ff v4 delta deployed (old set in ${bk##*/}); pins:" && cat $I/pins_ff.env
