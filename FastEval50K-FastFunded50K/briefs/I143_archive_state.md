Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K and the owner's own test machine (a7-max); simulated
DEMO account only; no real account or money. You write a small tool and its tests in your current folder (`bot/impl_archive`); you run
nothing on any machine except offline tests with stubs. Do not start other agents. Do not use the network.

Why: tonight v43's flat tests passed on the test machine and left FastEval50K's DEMO state files (record `<account>.txt`, log
`<account>.log`, heartbeat, lock, manual-switch leftovers) in `Documents\NinjaTrader 8\FastEval50K\`. Thursday's upgrade install of
v44 and its flat tests need a FRESH state folder: `bot/install_fe/12_state_check.py` (step 12) stops unless "DEMO files now: 0" (it
counts top-level files matching `DEMO\d*\.`), and `bot/rehearsal_fe/state_eval.py` `flat_start` requires the first run of a new log.
On 15 Dec the predecessor's files were set aside by hand. Build the reviewed, repeatable way to do it.

Deliver in `archive/`:
1. `archive_state_fe.ps1` (run through the approved masked wrapper `bot/rehearsal_fe/box_ps.sh`, under ~8,100 base64 characters):
   moves every top-level file of `Documents\NinjaTrader 8\FastEval50K\` whose name matches `DEMO\d*\.` into a NEW folder
   `Documents\NinjaTrader 8\FastEval50K_archive\<tag>\` (`<tag>` an argument like `v43_1216`; refuse if that folder exists), only
   when: the instance lock file is not held (open it exclusively, then release), no FastEval50K strategy row is enabled (read the
   NinjaTrader database read-only as `bot/rehearsal_fe/fp_5_*_check.py` and `12_state_check.py` do, or require an argument with the
   result of a fresh state read that shows every run stopped), and it is outside the guard windows. It never deletes, never touches
   NinjaTrader settings, rows, orders or any other folder, and prints only counts and file extensions (never a file name: names
   contain the account number), ending with `ARCHIVED <n> files to FastEval50K_archive\<tag>` and `DEMO files now: 0`, or a STOP line.
2. `archive_state_fe.sh`: the local wrapper (guard check fail-closed, masked output through the key mask plus
   `sed -E 's/DEMO[0-9]+/DEMO/g'`, a fresh `bot/rehearsal_fe/state_read.ps1` read with `runs_check.py` ALL RUNS STOPPED before the move,
   then the box job, then the read-only `bot/install_fe/12_state_check.py` through `job.sh` confirming "DEMO files now: 0").
3. `RUNBOOK_archive.md`: when it runs (before an upgrade install's step 12, after every run is stopped and every FastEval50K row is off
   or removed; Thursday 17 Dec before 16:00, tag `v43_1216`), what it proves, and how to undo it (move the files back by hand).
4. Offline tests with stubs (lock held -> STOP; an enabled row -> STOP; archive folder exists -> STOP; normal move -> counts only; a
   file name never printed; guard window -> refused; runs not all stopped -> refused).
Box and privacy rules: masked box output; never account names or numbers; never NinjaTrader log lines; never key files; `# timeout=N`
on line 1 of any Python box job; never `pkill -f` a pattern in your own command line.
End your final message with "IMPLEMENTED" or "NOT COMPLETE".
