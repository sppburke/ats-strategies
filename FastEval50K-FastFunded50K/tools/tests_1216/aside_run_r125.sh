#!/usr/bin/env bash
# aside_run_r125.sh: mock tests of install_1216/12_state_aside_v31.py after R125 I1 (verification again under the exclusive instance
# lock, after the second heartbeat sample; the lock moved last). The test copy differs from the script only in LOG_SHA (the mock log's
# hash), the 7 s sleep (replaced by an optional mutation MUT run at that moment, as R125 reproduced: files changed during the wait),
# the second heartbeat read (hb2.mock) and the lock (LOCKER: a mock that grants the lock, or refuses it for lock_held). Earlier cases
# keep their meaning. One line per case: rc, what the script printed, the files afterwards.
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot; TS=$B/tests_1216; T=$(mktemp -d)
cat > $T/rec_wait.py <<'M'
(d / (ACCOUNT + ".txt")).write_bytes(V31_REC.replace(b"recoveryRequired=0", b"recoveryRequired=1"))
M
cat > $T/log_wait.py <<'M'
with open(d / (ACCOUNT + ".log"), "ab") as f: f.write(b"2026-12-16 15:40:00.000 HOLD: appended during the wait\n")
M
cat > $T/manual_wait.py <<'M'
(d / (ACCOUNT + ".manual")).write_bytes(b"")
M
cat > $T/gate_wait.py <<'M'
(d / (ACCOUNT + ".manual.gate")).write_bytes(b"")
M
cat > $T/hb_wait.py <<'M'
(d / (ACCOUNT + ".txt.heartbeat")).write_bytes(V31_HB.replace(b"held=True", b"held=False"))
M
for c in good rec_blank_line rec_crlf rec_dup rec_recovery rec_bom hb_recovery hb_time hb_truncated hb_other_run hb_changes log_changed \
         no_lock manual dst_exists rec_wait log_wait manual_wait gate_wait hb_wait lock_held; do
  h=$T/$c; mkdir -p $h; sha=$(python3 $TS/aside_mk.py $h $c)
  lk='LOCKER = lambda p: (lambda: None)'; [ $c = lock_held ] && lk='LOCKER = lambda p: None'
  mut=""; [ -e $T/$c.py ] && mut=$T/$c.py
  sed -e "s/^LOG_SHA = \".*\"/LOG_SHA = \"$sha\"/" -e 's|time\.sleep(7)|(os.environ.get("MUT") and exec(open(os.environ["MUT"]).read()))|' \
      -e 's|hb2 = (d / (ACCOUNT + ".txt.heartbeat")).read_bytes()|hb2 = (d / "hb2.mock").read_bytes()|' \
      -e "s|^LOCKER = _lock_exclusive .*|$lk|" $B/install_1216/12_state_aside_v31.py > $T/s_$c.py
  out=$(HOME=$h MUT=$mut python3 $T/s_$c.py 2>&1); rc=$?
  left=$(ls "$h/Documents/NinjaTrader 8/FastPass50K" | grep -v hb2.mock | sed -E 's/DEMO[0-9]+/DEMO/g' | tr '\n' ' ')
  printf '%-15s rc=%s | %s | files after: %s\n' $c $rc "$(printf '%s' "$out" | grep -E '^(STOP|DEMO files now|v31 record|under the instance lock|Traceback)' | tr '\n' ';')" "$left"
done
rm -rf $T
