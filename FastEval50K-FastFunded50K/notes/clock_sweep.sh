#!/bin/bash
# Clock sweep (17 Dec): every deployed kit's offline suite (24 suites, on copies) under libfaketime at a future CT time, to find
# test fixtures that expire before their day. Relative offset (FAKETIME=+seconds): the clock keeps running; file times shift too.
# A failure is a lead, not proof: read each one. KNOWN ARTEFACT: impl_livewatch test_10/test_13 (heartbeat updater thread)
# fail under libfaketime even at offset +0 (checked 17 Dec 10:2x); FAKETIME_DONT_FAKE_MONOTONIC=1 breaks far more (EINVAL).
# Usage: bash NOTES/clock_sweep.sh "<YYYY-MM-DD HH:MM:SS>" <label> ; read $RR/<label>/summary.txt ; then rm -rf $RR.
# libfaketime is fetched once with apt-get download + dpkg-deb -x (no install, no sudo) into $RR/ft.
S=/mnt/data/ats-strategies-backtests/NOTES   # bw.sh lives here
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
N=/mnt/data/ats-strategies-backtests/NOTES
RR=/mnt/data/ats-strategies-backtests/scratch_verify_clock
when="$1"; label="$2"
R=$RR/$label
rm -rf "$R" && mkdir -p "$R/bot/tmp" "$R/logs" "$RR/ft" || exit 9
if [ ! -s "$RR/ft/libfaketime.so.1" ]; then
  rm -rf "$RR/ft_deb" "$RR/ft_x" && mkdir -p "$RR/ft_deb" && (cd "$RR/ft_deb" && apt-get download libfaketime >/dev/null) &&
  dpkg-deb -x "$RR"/ft_deb/libfaketime_*.deb "$RR/ft_x" && cp -p "$RR/ft_x/usr/lib/x86_64-linux-gnu/faketime/libfaketime.so.1" "$RR/ft/" &&
  rm -rf "$RR/ft_deb" "$RR/ft_x" || { echo "libfaketime not available"; exit 9; }
fi
cd "$B" || exit 9
cp -a cal_fe rehearsal_fe ord_fe ord_ff impl_readiness session_off drills impl_drillrec impl_recswap impl_recrec \
      impl_ps51check impl_vpskit impl_ffready impl_livewatch impl_livehandoff impl_archive install_fe "$R/bot/" || exit 9
cp -p "$N/PLAN_1217_thursday.md" "$R/bot/"
find "$R" -name __pycache__ -prune -exec rm -rf {} +
find "$R" -type d \( -name 'receipt-*' -o -name 'before_*' -o -name 'prev_*' \) -prune -exec rm -rf {} +
off=$(( $(TZ=America/Chicago date -d "$when" +%s) - $(date +%s) ))
echo "label=$label when=$when offset=$off" > "$R/logs/_clock.txt"
A7=(--ro-bind /mnt/data/orderflox-research/box/a7 /mnt/data/orderflox-research/box/a7)
FT=(--setenv LD_PRELOAD "$RR/ft/libfaketime.so.1" --setenv FAKETIME "+$off")
PW=(--dir /tmp/h --dir /tmp/h/.local --symlink /home/<user>/.local/pwsh /tmp/h/.local/pwsh --symlink /home/<user>/.dotnet-sdk /tmp/h/.dotnet-sdk
    --setenv HOME /tmp/h --setenv DOTNET_ROOT /home/<user>/.dotnet-sdk --setenv PATH /tmp/h/.local/pwsh:/home/<user>/.dotnet-sdk:/usr/local/bin:/usr/bin:/bin)
run() {  # run <name> <dir under bot or .> <pwsh 0|1> cmd...
  local name=$1 dir=$2 pw=$3; shift 3
  local extra=(); [ "$pw" = 1 ] && extra=("${PW[@]}")
  ( timeout 1800 bash $S/bw.sh --bind $R $R --ro-bind "$RR/ft" "$RR/ft" "${A7[@]}" "${extra[@]}" "${FT[@]}" --setenv PYTHONDONTWRITEBYTECODE 1 \
      --chdir "$R/bot/$dir" -- "$@" > "$R/logs/$name.log" 2>&1; echo "rc=$?" >> "$R/logs/$name.log" ) &
}
run cal_eval    .  0 python3 -B cal_fe/tests/test_cal_eval.py
run cal_thu     .  0 python3 -B cal_fe/tests/test_thursday.py
run cal_morn    .  0 bash cal_fe/tests/test_morning.sh
run cal_watch   .  0 bash cal_fe/tests/test_watch_e2e.sh
run cal_rec     .  0 bash cal_fe/tests/test_reconcile.sh
run drills      .  0 env TMPDIR=$R/bot/tmp bash drills/tests/run_all.sh
run ord         .  0 python3 -B ord_fe/tests/test_ord.py
run ord_sunmon  .  0 python3 -B ord_fe/tests/test_sunmon.py
run sess        .  0 python3 -B session_off/tests/test_session.py
run sess_sunmon .  0 python3 -B session_off/tests/test_sunmon.py
run sess_cal    .  0 python3 -B session_off/tests/test_calibration.py
run readiness   .  0 python3 -IB impl_readiness/checks/test_review.py
run flat_env    .  0 python3 -IB install_fe/tests/test_flat_env.py
run thu_flat    .  0 python3 -IB rehearsal_fe/tests/test_thursday.py
run recrec      impl_recrec 0 python3 -IB test_verify_record_recovery.py
run ord_ff      .  0 env TMPDIR=$R/bot/tmp python3 -B ord_ff/tests/test_ord.py
run ffready     impl_ffready 0 python3 -B test_payout_check.py
wait
run recswap     impl_recswap 1 python3 -IB recswap/test_record_swap.py
run drillrec    impl_drillrec 1 python3 -IB drillrec/test_record_install_drill.py
run ps51        impl_ps51check 1 python3 -IB ps51check/test_ps51check.py
run c10         impl_vpskit/contingency_c10 1 python3 -B tests/test_matrix.py
run livewatch   impl_livewatch 1 python3 -B live_watch/tests/test_live_watch.py
run handoff     impl_livehandoff 1 bash ./test_offline.sh /tmp/h/.local/pwsh/pwsh
run archive     impl_archive 1 python3 -B archive/test_archive.py
wait
for f in $(ls "$R"/logs/*.log | sort); do
  printf '%-12s ' "$(basename "$f" .log)"
  grep -E "SUITE|^(Ran|OK|FAILED)|^synthetic|^rc=|rows, |passed|wrapper cases" "$f" | tail -3 | tr '\n' ' ' | cut -c1-150; echo
done > "$R/summary.txt"
echo "SWEEP $label DONE $(TZ=America/Chicago date '+%T CT')"
