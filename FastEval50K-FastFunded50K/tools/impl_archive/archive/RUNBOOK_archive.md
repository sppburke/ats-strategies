# Archive FastEval50K DEMO state

Use this once on **Thursday 17 December 2026 before 16:00 Chicago time**,
before starting the v44 upgrade and its step 12. The old state belongs to
v43. Use tag `v43_1216`. The command is manual and does not schedule anything.

1. On a7-max, finish the DEMO rehearsal and verify shutdown. Every run must
   have stopped. Disable or remove every FastEval50K row first. The archive
   check accepts either state. The install's own step 1 expects removal.
   Keep NinjaTrader open with the Strategies grid available and no other
   operator, automation or install changing state.
2. Allow time outside the guard windows. Weekdays protect 06:25–06:45,
   07:25–07:45 and 08:10–08:30 CT. Saturday protects 09:55–10:20 CT.
   The endpoints are included. The wrapper checks the local guard and
   allows time for each call. A guard error also stops the operation.
3. From `bot/impl_archive` run the following command once.

   ```bash
   bash archive/archive_state_fe.sh v43_1216
   ```

   Tags are `v`, one to six version digits, an underscore and four date
   digits. Use only the wrapper. Do not supply a saved read or hand-build
   the PowerShell argument. Keep shell tracing off.
4. Proceed only on exit zero with these final two lines, where `<n>` is
   the total count. The preceding counts cover recognized extensions.

   ```text
   ARCHIVED <n> files to FastEval50K_archive\v43_1216
   DEMO files now: 0
   ```

## What success proves

* A read-only job uses the account lookup and grid reader from
  `rehearsal_fe/fp_5_remove_old_check.py`. SQLite is opened read-only.
  The reader can select the Strategies tab and scroll it. It requires
  a complete scan with every Enabled box readable. Any enabled FastEval50K
  row on any account or unidentified enabled strategy stops the archive.
  It never switches, selects or removes a row.
* A fresh full `rehearsal_fe/state_read.ps1` through `box_ps.sh` produced
  one numbered record with its log and lock. `runs_check.py` exited zero
  with `ALL RUNS STOPPED`. The mover requires this result and the grid
  check, rechecks Chicago time and rejects a read over 120 seconds old.
  While holding every matching instance lock exclusively it verifies the
  SHA-256 of the same log. The grid check is a snapshot. Keep the machine
  idle through the final check.
* Under `Documents\NinjaTrader 8`, each top-level file in `FastEval50K\`
  matching `^DEMO\d*\.` (case-insensitive) moves into a new
  `FastEval50K_archive\v43_1216\`. This includes hidden files, heartbeats,
  manual-switch leftovers and unknown suffixes. The locks move last,
  after release. Matching directories and reparse points cause a stop.
  Nothing is overwritten or deleted. The total is checked at the destination.
* The wrapper requires both a local recount on the box and a successful
  read-only `install_fe/12_state_check.py` via `job.sh` with a final
  `[exit 0]` and zero matches. Masked state, run details and predecessor
  inventory stay out of the terminal. This checks the starting folder
  only. The upgrade still needs its own step 12, reconciliation and
  `flat_start` checks.

## STOP or undo

Pause the upgrade on any STOP, timeout or missing confirmation. A multi-file
move is not atomic. A failure can leave a partial archive or a complete
archive with an unconfirmed post-check. Wait for any outstanding job to
finish. Inspect both folders privately on the machine before deciding what
to do. Never retry with a different tag to get past a refusal.

To undo before new runs, stay outside the guard windows, confirm all
FastEval50K rows off and all runs stopped again, and make sure the instance
locks are free.
With hidden items visible, manually move the archived files from
`FastEval50K_archive\v43_1216\` back into `FastEval50K\` under the same
NinjaTrader 8 directory. Keep the original names and the empty archive
folder. If new state exists or any name collides, stop and consult the
owner. Never merge or overwrite. Verify the original count and stopped
state before reuse. Keep names and log contents private.

## Offline tests

From `bot/impl_archive` run `python3 -IB archive/test_archive.py -v` with
Bash, GNU date, Python 3 and PowerShell 7 available locally. The tests use
a temporary home, synthetic state and SQLite data, and stub the grid,
clock, guard, mask and both box transports. No connection is needed.
