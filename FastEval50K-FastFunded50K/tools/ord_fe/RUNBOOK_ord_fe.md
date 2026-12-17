# FastEval50K v44 ordinary DEMO sessions

All dates and times are Chicago (CT). This kit is for the owner's simulated DEMO on the NinjaTrader Simulation connection, a7-max, MNQ 03-27. The 20–21 Dec one-micro run ends Monday after the final check, even on a zero-trade day. The multi-micro run ends Wednesday 23 Dec after its final check. Only continuous runs stay enabled across sessions. The strategy has its own safety holds. The checks only observe and report. A check can miss an intratrade problem, and an ordinary HOLD can still allow strategy exits.

Under the 16 Dec ~21:00 decision, the session switches off both DEMO rows and removes the disabled one-micro row before the drills. These are deliberate session steps. Watchers and timers never invoke the tools. Live and VPS actions stay with the owner. Report only in the session, with no desktop or push notifications.

**Stop rule for every step.** On exposure, a working order, an unresolved finding, a tool STOP or any doubt, do not switch off or remove. Keep everything as it is, preserve the evidence and report immediately in the session. Ask the owner with options to continue observing, intervene personally or authorize a specific applicable recovery action. Take actions under `RECOVERY.md` sections 3-5 only on the owner's answer. If a click may have landed, leave the actual state intact. Never repeat it blindly. Require exit 0 and the exact final success line from each session tool.

**Session shutdown and removal attempts.** Use the sibling `session_off`, `cal_fe`, `ord_fe` and `rehearsal_fe`
directories together. Require a silent guard exit 1 and enough time outside the protected windows for each bounded
step. Keep the complete masked receipts private. Only for a confirmed STOP **before any dispatch** of the change,
and only after the owner has resolved the cause, repeat the prerequisites and the entire supervised check sequence
in the same folder with a fresh attempt tag. Use `<tag>_r2`, then `<tag>_r3`, in increasing order. For example, use
`ord_one_r2` for Monday's switch-off or removal, or `ord_multi_r2` for Wednesday's switch-off. Require the exact
`SESSION OFF OK: <tag>` or `ROW REMOVED OK: <tag>` with that attempt's tag. Keep every attempt, never reuse or overwrite
receipts and make no blind retries. If a change may have been dispatched, stop and establish the actual state with
the owner before any recovery. Do not repeat a change to obtain evidence.

## Before creating a row

- Confirm the installed source SHA-256 (reviewed `V44` from `install_fe/pins.env`), the installed Analyzer comparisons, the loaded module ID and the approved flat tests. Use Thursday 17 Dec's v44 and one loaded MVID for flat, calibration, ordinary, both drills and review. Preserve the first Analyzer seed. No recompile before the FastFunded install on Wed 23 Dec. Keep other jobs off the desktop during setup, enable and the checks.
- Finish the stopped calibration reconciliation and the morning evidence review. Record the approved values of `VerifiedRoundTurn`, `CashOnlyEntryPerMicro` and `CostPerMicro`. Cash-only posting is the supported normal path. DEMO charged fees through cash on 15 Dec. Require a positive verified RT, an independently observed pre-exit entry debit between zero and RT, zero execution commissions and fees, and the B8 cost of 2.00. **STOP** on execution-reported charges (`ENTRY=-1`), unknown fees or a missing measurement. Setup refuses the reported-fee route before creating a folder or sending a job. Never infer the debit or cost from a zero commission column.
- Verify calibration is stopped and its row removed at M4. A successful CAL measurement can still have an unresolved RECOVERY marker. Complete the post-M4 calibration procedure and stopped reconciliation under v44 `RECOVERY.md` §§5–6, including any required record recovery and manual switch resolution, before ordinary setup. Preserve the original 50,565.08 baseline, prior history, gate and lock. This kit never edits those files.
- Verify a complete flat DEMO view with zero working orders, current cash and record matching reviewed history, both services connected, active contract and Central clocks. Verify 270 existing rows, all disabled, no legacy or calibration strategy row, only the expected disabled VORB Open on DEMO. Keep settings, connection and account fixed. No other orders or enabled row.
- Use the user manager that runs the watcher. Verify its timers persist while logged out and the session has the usual `box/watch/wait_finding.sh` waiter armed. The watcher consumes files named `FINDING_*`. Re-arm the waiter after handling each batch.

## Sunday re-verification before setup

Keep the platform open under decision 20. From the original session record identify the one `bot/impl_recswap/recswap/receipt-*/` created by the successful swap. Require its exit 0 and all four lines ending in `VERDICT RECORD_RECOVERY: PASS`. The wrapper prints that verdict to the session. File presence or directory order cannot establish success. Set `SWAP_RECEIPT` to that exact directory basename including `receipt-`. Stop on ambiguity. Never rerun the swap for this check.

Run in Bash with tracing off and keep the shell for setup. Allow time for three fresh, guarded reads before row setup. Use the complete row inventory from the ordinary transport. The drill job filter drops the inventory line. Save all new evidence outside the immutable swap folder.

```bash
set +x
set -euo pipefail
umask 077
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
O="$B/ord_fe"
H="$B/rehearsal_fe"
[[ ${SWAP_RECEIPT:?} =~ ^receipt-[A-Za-z0-9_-]+$ ]] || exit 3
SWAP="$B/impl_recswap/recswap/$SWAP_RECEIPT"
[[ -d $SWAP && ! -L $SWAP ]] || exit 3
for name in expected_replacement.json m4_rows.txt pre_sr.txt post_sr.txt post_tf.txt post_rows.txt; do
    [[ -f $SWAP/$name && ! -L $SWAP/$name && -s $SWAP/$name ]] || exit 3
done
EXPECTED="$SWAP/expected_replacement.json"
FRESH=$(mktemp -d "$O/sunday-verify-XXXXXXXX")
POST_SR="$FRESH/sunday_sr.txt"
POST_TF="$FRESH/sunday_tf.txt"
POST_ROWS="$FRESH/sunday_rows.txt"
sha256sum "$EXPECTED" > "$FRESH/approved.sha256"
bash "$B/drills/box_ps.sh" "$H/state_read.ps1" 90 "" > "$POST_SR"
bash "$O/box.sh" "$H/tabs_full.py" > "$POST_TF"
bash "$O/box.sh" "$H/fp_5_remove_old_check.py" > "$POST_ROWS"
python3 -IB "$H/runs_check.py" "$POST_SR" > "$FRESH/stops.txt"
grep -Eq '^ALL RUNS STOPPED \([1-9][0-9]* runs\)$' "$FRESH/stops.txt" || exit 3
python3 -IB "$B/impl_recrec/verify_record_recovery.py" verify \
    --expected "$EXPECTED" --post-sr "$POST_SR" --post-tf "$POST_TF" --post-rows "$POST_ROWS" \
    > "$FRESH/verification.txt"
[[ $(tail -1 "$FRESH/verification.txt") == 'VERDICT RECORD_RECOVERY: PASS' ]] || exit 3
sha256sum --check --status "$FRESH/approved.sha256"
CAL="$B/cal_fe/run_20261217"
details=("$CAL"/*_reconcile_CAL_*.txt)
[[ ${#details[@]} == 1 && -f ${details[0]} && ! -L ${details[0]} ]] || exit 3
DETAIL=${details[0]}
grep -Fxq "CAL reconciliation: RECONCILED (evidence: $DETAIL)" "$CAL/morning_summary.txt" || exit 3
tail -1 "$FRESH/verification.txt"
```

Require the new exit 0 and exact `VERDICT RECORD_RECOVERY: PASS`. Verify Sunday timestamps, all runs stopped, no manual switch, settled cash, full order and execution terms against B7, and the complete 270-row disabled inventory including the single DEMO VORB Open. Any missing receipt, conflict or unresolved posting blocks setup.

## One-micro start

Use a fresh run directory for each switch-on. In the commands below `O` is the absolute path of this kit after deployment. Set `RT`, `ENTRY`, `COST` from the signed-off B8 calibration evidence. Set `WEEK` to the absolute path of the checked 19–25 Dec calendar below. No settings come from key files. On Sunday 20 Dec allow at least the measured 7m40s for setup plus time for verification. Complete disabled-row setup and scheduling before the 17:00 reopen. Reserve 17:02 for supervised enable.

```bash
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
O="$B/ord_fe"
R="$O/run_20261220_one"
ONE="$R"
MVID=$(cat "$B/install_fe/10_loaded_mvid.txt")
sha256sum --check --status "$FRESH/approved.sha256"
bash "$O/row_setup.sh" "$R" 50565.08 1 "${RT:?}" "${ENTRY:?}" "${COST:?}"
(set -C; cat "$EXPECTED" > "$ONE/expected_replacement.json")
(set -C; cat "$DETAIL" > "$ONE/cal_reconcile.txt")
cmp "$EXPECTED" "$ONE/expected_replacement.json"
cmp "$DETAIL" "$ONE/cal_reconcile.txt"
```

1. Check for `ROW READY (disabled) DEMO`. Both property readbacks must pass. Verify the top row is disabled and review `settings.json` against the evidence. Check the empty drill fields, DrillOnly false, AccountStartBalance, size and fees. Keep the row unchanged. On failure stop and check the actual row and dialogs with the owner. Never blindly rerun setup.
2. Before scheduling, save the owner's independently verified manual closing IDs as `$ONE/manual_ids.json` (private mode 0600). Use a JSON object mapping each closing order ID string to its execution ID string. Use `{}` only after independently confirming no manual fills against the prior settlement. The cancelled baseline limit has no fill. It is mandatory before scheduling and again before final ORD. Keep it unchanged. Scheduling binds the plan, CAL detail and manual IDs in `sunday.json`. Verify that binding before enable. Run `bash "$O/schedule.sh" "$R" "$WEEK"`. Record the exact printed unit name in `timer`, including `.timer` and omitting the word `active`. Check the displayed schedule and `systemctl --user list-timers 'ats-ord-*'`. Monday 21 Dec must be the first scheduled date. The timer cannot submit a job without a successful startup pin.
3. Start in the first scheduled evening session, after the 17:00 reopen and the first new trading-date bar, with time for the full enable scan before the first night signal. Aim for 17:02. No activity on that trading date may precede the startup baseline. Run `bash "$O/enable_row.sh" "$R" "$MVID"` once under supervision. It makes one enable attempt. Only the complete approved Order Confirmation interruption permits acknowledging that exact notice. The calibration refusal blocks any rollback switch-off. A fresh full inspection requires row 1 enabled and all other rows disabled.
4. Require `ROW ON DEMO, running state verified`. Immediately save the complete masked startup read below. Startup also reads the account, database, full strategy history, record and advancing heartbeat. Before accepting the pin, require the exact prior marked stop, v44, the plan’s inventory (7 executions and 12 or 13 orders, all IDs and preserved CAL terms), settled cash and 21 Dec rollover. Confirm rolled floor, confirmed and model profit, zero daily P&L, trading status and no new orders or fills. It saves the initial cash and floor and digests of the run ID, prior inventory and startup history. Compare the opening evidence with the reviewed prior settlement. The startup log prints only part of the configuration. Both setup readbacks remain necessary for cost, entry debit and DrillOnly.
5. Any uncertain enable, startup failure, missing pin or failed capture means the row may already be on. Follow the stop rule immediately. Preserve the run folder and establish actual exposure, orders and the enabled state. Never repeat the click or acknowledge a different dialog. Do not advance to the next size.

### Sunday startup read for D1 P3

Use the drill wrapper with empty SINCE. Keep the read and full run ID private. The readiness adapter calls the ordinary evaluator's existing `digest()` on the full `hb2.run` before passing it to the connection diagnostic.

```bash
umask 077
(set -C; bash "$B/drills/box_ps.sh" "$B/rehearsal_fe/state_read.ps1" 90 "" > "$ONE/startup.state") || exit 3
PRIOR_STARTUP="$ONE/startup.state"
PREV_RUN=$(python3 -IB "$O/startup_pin.py" "$ONE" "$MVID") || exit 3
PREV_ROUTE=ordinary
python3 -I "$B/cal_fe/diag_conn.py" "$PRIOR_STARTUP" "$PREV_RUN" || exit 3
```

Require exit 0 throughout. Retain this `PRIOR_STARTUP` and full `PREV_RUN` for D1 P3 and `PREV_ROUTE=ordinary`. The stopped read serves a separate purpose. For D2 P3 use D1's pre-fault `sr_*.txt` with the successful `clean_restart` verdict and D1's full run ID.

## Calendar and user timer

Supply exactly seven consecutive calendar dates in ascending order, one space-separated date and session end per line. Use the verified NinjaTrader CME US Index Futures ETH calendar for that week. Use `closed` for Saturday, Sunday and every full holiday. Use the actual CT close for shortened sessions. Do not infer a holiday or normal hours from an empty trade history. For Sunday use this file from the outset. Verify the holidays and the 24 Dec early close shown as 12:15 CT against the installed template before scheduling. Resolve any discrepancy first.

```text
2026-12-19 closed
2026-12-20 closed
2026-12-21 16:00
2026-12-22 16:00
2026-12-23 16:00
2026-12-24 12:15
2026-12-25 closed
```

The trading date begins the prior evening at 17:00 CT, including Sunday night for Monday. A closed date suppresses all four jobs. For a continuous run, append the next seven dates with the same schedule command and run folder before the current calendar expires. Mark the full holiday on the next sheet as well. Identical installation is safe to repeat. Conflicting dates and gaps are refused. A new week uses the same timer, row and run pin. No checks are inferred beyond the supplied dates.

| Check | Normal entry window, CT | Normal flat deadline | Check, CT |
|---|---|---|---|
| morning | Daily running-state check | After the night boundary | 08:31 |
| night · Strategy 6 | Prior evening through before 08:00 | 08:30 | 08:35 |
| open · VORB | 08:45 through before 10:30 | 11:15 | 11:20 |
| midday · VBreak2 | 11:30 through before 14:15 | 14:30 | 14:35 |

The v44 minute offsets are relative to 17:00. See `FastEval50K.cs` lines 33–44, 2605–2614, 2870–2874, 4193, 4305 and 4353. Signal bars use `m + 1`. The entry cutoff is the earlier of the slot cutoff and session end minus 30 minutes. The deadline is the earlier of slot flat and session end minus one minute. Skip a slot with no eligible bar. Check five minutes after each effective deadline. Morning at the night boundary defers through the inclusive guard. The last check of each open date runs ORD even with zero trades. For example, a 12:15 close yields a midday cutoff at 11:45, flat at 12:14 and check at 12:19.

The persistent systemd user timer in `~/.config/systemd/user` runs an absolute-path local poll each minute. No desktop traffic while waiting. The poll takes a lock, claims one directory per trading date and slot, and runs each due job once. A start three minutes or more after the guard-adjusted due time reports a missed check with no late box read. An interrupted claim reports attention on the next poll. If the manager was down, the next activation also reports missed slots. Old claims and failures never trigger repeat box attempts. A manual `bash "$O/reconcile.sh" ORD "$R" YYYY-MM-DD` uses the same final-check claim and runs only when due. Verify the dated summary and finding. An already handled or future check is a no-op.

### Monday monitoring

Start the Monday initialization below by 08:30 CT. In that shell run `python3 -IB "$O/monitor.py" "$ONE" night` and watch both completions. The monitor reads local claims and receipts without taking the controller lock. Require both OK lines and exit 0. Check the watcher again for open at 11:20. Monitor any ATTENTION immediately, including a missed or interrupted claim. Never replace a missed claim with a late sample or delete a claim.

Morning admission is 08:31 through just before 08:34. Night admission is 08:35 through just before 08:38. The controller checks the cutoff again after guards and at sampling. It reduces the 300-second desktop cap as needed, reserving 115 seconds for the launcher and controller. Morning must finish before 08:37 to leave a minute to claim night in the same poll. Night must finish before 08:44. A timeout, missing completion or late start blocks a clean handoff. At the 14:40 wake wait for actual final ORD receipts using the monitor below.

## Findings and evidence

Each check leaves `$R/YYYY-MM-DD_slot/due.json`, a single-line `summary.txt` and a matching `FINDING_ats-ord-*` in `/mnt/data/orderflox-research/box/watch/findings`. A completed read also leaves `evidence.json`. Missing or interrupted reads may have only timing and failure evidence. The date comes from the file name. Check the timer and watcher if a due finding is missing. A silent timer cannot report its own outage until it resumes.

- **ORD OK slot** means the current run passed the checks at sampling time. Report the date, slot, counts and status in the session. Zero entries can be normal. Leave the row on until the scheduled session shutdown below.
- **ORD ATTENTION slot** includes a reason. Report it promptly, including available position and working-order counts. Missing evidence means unknown exposure. Apply the stop rule and consult `RECOVERY.md` §§1–6 for the condition. A later OK never clears an unresolved finding. Switching off alone cannot establish protection, flatness or exclusive authority.
- After reporting, follow the session's normal procedure for moving handled findings to `findings/handled/` and re-arm the waiter. Never include account identifiers, raw output, log excerpts or key material in a report.

Each check requires the full history of the current run with the pinned startup, no stop, no manual or drill transition, no HOLD or other safety fault and no adverse connection history. Only the documented Connecting/Connecting startup pair may be deferred, with both live services Connected and one clearance. The calibration exception for an overnight timeout never applies. Two heartbeat samples at least seven seconds apart must advance, be fresh within 60 seconds with two seconds of forward tolerance, and show completed, stateOk and validated true with held, manualHold and recoveryRequired false. Check the 17 record fields, all four dates and the successful trading session. The complete account scan checks both reads of material fields, terminal orders, no open position and the connected Simulation row.

The ledger covers every reservation through retirement, including multiple signals, individual fills, protection by entry execution ID, FPX outcomes, final cash postings, configured fees and the model result. The daily ORD check repeats the complete view and database read and independently calculates signed MNQ proceeds at two dollars per point. Cash deducts the verified round turn per filled micro. Model and daily profit deduct CostPerMicro. Cash-only mode requires zero execution charges and evidence for the configured entry debit. Ambiguous evidence needs owner review. At rollover model profit starts at confirmed profit, daily profit resets and the floor advances under v44 BeginDay.

## Monday 21 Dec shutdown and D1 handoff

This shutdown also applies on a zero-trade day. No size increase on Monday.

### Monday initialization in each fresh shell

Repeat this offline startup comparison before morning monitoring and at the 14:40 wake. Always use Sunday’s saved `startup.state`. Never recapture startup on Monday. Require the exact timer, active and enabled, and the verified v44 MVID and full run ID. Keep the ID private.

```bash
set +x
set -euo pipefail
umask 077
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
O="$B/ord_fe"
ONE="$B/ord_fe/run_20261220_one"
MVID=$(cat "$B/install_fe/10_loaded_mvid.txt")
hash=$(printf %s "$ONE" | sha256sum)
timer="ats-ord-${hash:0:12}.timer"
[[ $timer == ats-ord-c0be648cacc1.timer ]] || exit 3
systemctl --user is-enabled --quiet "$timer"
systemctl --user is-active --quiet "$timer"
PRIOR_STARTUP="$ONE/startup.state"
PREV_RUN=$(python3 -IB "$O/startup_pin.py" "$ONE" "$MVID") || exit 3
PREV_ROUTE=ordinary
python3 -IB "$B/cal_fe/diag_conn.py" "$PRIOR_STARTUP" "$PREV_RUN" || exit 3
```

### After the final scheduled claim

1. Wait at the 14:40 wake with `python3 -IB "$O/monitor.py" "$ONE" midday`. Require exit 0, all four completions and the matching archive digest. Monitor until completion or STOP. Never start shutdown on the clock or poll exit code alone. Require all four `$ONE/2026-12-21_<slot>/summary.txt` receipts to say `ORD OK` for morning, night, open and midday respectively. The 14:35 check **starts** then and includes another complete read after 15 seconds. Require `$ONE/2026-12-21_midday/summary.txt` to say `ORD OK midday` and its `evidence.json` to show `reconciled=true`. The earlier three checks are CHECK mode.
2. Report in the session and require all outstanding findings resolved. After the 14:35 check passes and before the next 17:00 session, the session runs `bash "$B/session_off/session_off_fe.sh" "$ONE" ord_one "$PREV_RUN"`. Require a fresh complete view with no position or working order before disable, confirmed row off, every run stopped and a second complete flat view with zero working orders. Require `SESSION OFF OK: ord_one`.
3. Verify the disabled row and take a fresh complete masked read with the same drill wrapper and empty SINCE. Require `runs_check.py` from `rehearsal_fe` to exit 0 with `ALL RUNS STOPPED`. Verify the last stop and both heartbeat run IDs equal the pinned full `PREV_RUN`, a stationary heartbeat (dispatch, audit and flags unchanged), clean record and reconciled cash, orders and executions. Keep the read private. Stop the handoff on any discrepancy.
4. Retire only the ordinary timer using `systemctl --user disable --now "$timer"`. Use the exact saved unit name with its existing `.timer` suffix. Verify it is disabled and inactive.
5. The session runs `bash "$B/session_off/session_remove_fe.sh" "$ONE" ord_one "$PREV_RUN"` before the drills. It independently verifies row off, all runs stopped and DEMO flat with no working orders before removing the disabled row. Require `ROW REMOVED OK: ord_one` and preserve strategy state, history, gate and lock. Verify its full inventory shows 270 rows, all off and only the expected disabled VORB Open on DEMO.
6. Verify `$ONE/2026-12-21_midday/history.before.json` and its `manual_ids` against the independent settlement and the private `ord_one_off_history.json` and `ord_one_remove_history.json` in `$ONE`. Use the actual attempt tags. Compare settled cash, every order and execution ID and all available terms. The separate history comparisons retain transaction IDs with accounts masked. The regular receipts still redact long numbers. Preserve the original archive even on zero fills. Missing or inconsistent evidence blocks handoff.

End the ordinary procedure here. The drill runbook’s **D1-0** owns directory preparation, the one-time archive copy, P6 and PRE. Never build the archive from the PRE being checked.

## Change from 1 to 40

Report the result in the session. Require a clean one-micro trading day with an actual completed one-micro trade, every scheduled OK, successful daily ORD, no unresolved findings and the complete Monday shutdown and D1 handoff above before increasing size. A zero-trade day still requires shutdown and cannot qualify a size increase.

The session repeats the preconditions, creates a fresh run folder ending in `_multi`, sets up the disabled row with `40` in place of `1`, supplies all three reviewed arguments again, installs a fresh calendar and enables at the next fresh session. Save the new folder as `MULTI="$R"` and the new exact timer name as `multi_timer`. Keep the original baseline and history. Immediately after the verified multi-micro enable, capture its own startup once with `(umask 077; set -C; bash "$B/drills/box_ps.sh" "$B/rehearsal_fe/state_read.ps1" 90 "" > "$MULTI/startup.state") || exit 3`. No drills are part of this kit.

## Wednesday 23 Dec multi-micro switch-off

1. Wait for the 14:35 check to finish, even with zero trades. Require all four 23 Dec summaries to be `ORD OK`, `$MULTI/2026-12-23_midday/summary.txt` to say `ORD OK midday`, its `evidence.json` to show `reconciled=true` and no unresolved findings. Report in the session.
2. Reload the loaded MVID from `$B/install_fe/10_loaded_mvid.txt`. Set `MULTI_RUN=$(python3 -IB "$B/ord_fe/startup_pin.py" "$MULTI" "$MVID") || exit 3`. The session runs `bash "$B/session_off/session_off_fe.sh" "$MULTI" ord_multi "$MULTI_RUN"`. Require a fresh complete flat view with zero working orders before disable, confirmed row off, `ALL RUNS STOPPED` and a second complete flat view with no working order. Require `SESSION OFF OK: ord_multi`. Apply the stop rule on any discrepancy.
3. Verify the stopped instance against the multi-micro startup pin, stationary heartbeat and reconciled account and record. Retire only its timer with `systemctl --user disable --now "$multi_timer"` and verify disabled and inactive. Keep the disabled multi-micro row and all evidence. Wednesday authorizes switch-off only.

## Box rules and offline verification

Use only `/mnt/data/orderflox-research/box/a7/job.sh` for UI work in the a7-max session. Keep `# timeout=N` first on every desktop job. All streams go through `/mnt/data/orderflox-research/playback/mask.py` and `sed -E 's/DEMO[0-9]+/DEMO/g'`. Refer to the account as DEMO only. Never expose NinjaTrader log lines. Report counts, times and flags only. Never inspect `C:\ats\secret\*` or key files. Keep encoded PowerShell below 8,100 base64 characters. The kit adds no PowerShell payload. Never use `pkill -f` with a pattern in the invoking command line.

The controller respects `/mnt/data/orderflox-research/box/guard.sh` with zero meaning blocked. Both ordinary guards require exit 1 and completely empty stdout and stderr to proceed. Weekday guards cover 06:25–06:45, 07:25–07:45 and 08:10–08:30 inclusive. Start supervised work well clear of these windows. Checks make no click on any dialog, switch, close, cancel or HOLD request.

Run `python3 -B "$O/tests/test_ord.py"` and `bash "$O/tests/approved.sh" "$B"` offline. The latter needs the local approved test trees. The tests use disposable directories under the kit. They never operate the machine, install real timers or use production masking keys.
