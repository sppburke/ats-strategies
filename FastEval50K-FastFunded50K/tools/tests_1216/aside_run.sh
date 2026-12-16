#!/usr/bin/env bash
# aside_run.sh: mock tests of install_1216/12_state_aside_v31.py (R123 I1: exact bytes). The test copy differs from the script only in
# LOG_SHA (the mock log's hash; the real log is on the box), the 7 s sleep (0 s) and the second heartbeat read (hb2.mock, which a case
# may change). One line per case: rc, what the script printed, the files afterwards.
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot; TS=$B/tests_1216; T=$(mktemp -d)
for c in good rec_blank_line rec_crlf rec_dup rec_recovery rec_bom hb_recovery hb_time hb_truncated hb_other_run hb_changes log_changed no_lock manual dst_exists; do
  h=$T/$c; mkdir -p $h; sha=$(python3 $TS/aside_mk.py $h $c)
  sed -e "s/^LOG_SHA = \".*\"/LOG_SHA = \"$sha\"/" -e 's/time\.sleep(7)/time.sleep(0)/' \
      -e 's|hb2 = (d / (ACCOUNT + ".txt.heartbeat")).read_bytes()|hb2 = (d / "hb2.mock").read_bytes()|' $B/install_1216/12_state_aside_v31.py > $T/s_$c.py
  out=$(HOME=$h python3 $T/s_$c.py 2>&1); rc=$?
  left=$(ls "$h/Documents/NinjaTrader 8/FastPass50K" | grep -v hb2.mock | sed -E 's/DEMO[0-9]+/DEMO/g' | tr '\n' ' ')
  printf '%-15s rc=%s | %s | files after: %s\n' $c $rc "$(printf '%s' "$out" | grep -E '^(STOP|DEMO files now|v31 record)' | tr '\n' ';')" "$left"
done
rm -rf $T
