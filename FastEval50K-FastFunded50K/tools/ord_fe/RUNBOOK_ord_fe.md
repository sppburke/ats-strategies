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
- Finish the stopped calibration reconciliation and the morning evidence review. Record the approved values of `VerifiedRoundTurn`, `CashOnlyEntryPerMicro` and `CostPerMicro`. All three are required, including an explicit `-1` for the entry debit if execution-reported fees were verified. Unknown round-turn fees cannot qualify. Never infer the debit or cost from a zero commission column.
- Verify calibration is stopped and its row removed at M4. A successful CAL measurement can still have an unresolved RECOVERY marker. Complete the post-M4 calibration procedure and stopped reconciliation under v44 `RECOVERY.md` §§5–6, including any required record recovery and manual switch resolution, before ordinary setup. Preserve the original 50,565.08 baseline, prior history, gate and lock. This kit never edits those files.
- Verify a complete flat DEMO view with zero working orders, current cash and record matching reviewed history, both services connected, active contract and Central clocks. Verify 270 existing rows, all disabled, no legacy or calibration strategy row, only the expected disabled VORB Open on DEMO. Keep settings, connection and account fixed. No other orders or enabled row.
- Use the user manager that runs the watcher. Verify its timers persist while logged out and the session has the usual `box/watch/wait_finding.sh` waiter armed. The watcher consumes files named `FINDING_*`. Re-arm the waiter after handling each batch.

## One-micro start

Use a fresh run directory for each switch-on. In the commands below `O` is the absolute path of this kit after deployment. Set `RT`, `ENTRY`, `COST` from the signed-off B8 calibration evidence. Set `WEEK` to the absolute path of the checked 19–25 Dec calendar below. No settings come from key files. On Sunday 20 Dec allow at least the measured 7m40s for setup plus time for verification. Complete disabled-row setup and scheduling before the 17:00 reopen. Reserve 17:02 for supervised enable.

```bash
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
O="$B/ord_fe"
R="$O/run_$(TZ=America/Chicago date +%Y%m%d)_one"
ONE="$R"
MVID=$(cat "$B/install_fe/10_loaded_mvid.txt")
bash "$O/row_setup.sh" "$R" 50565.08 1 "${RT:?}" "${ENTRY:?}" "${COST:?}"
```

1. Check for `ROW READY (disabled) DEMO`. Both property readbacks must pass. Verify the top row is disabled and review `settings.json` against the evidence. Check the empty drill fields, DrillOnly false, AccountStartBalance, size and fees. Keep the row unchanged. On failure stop and check the actual row and dialogs with the owner. Never blindly rerun setup.
2. Before scheduling, save the owner's independently verified manual closing IDs as `$ONE/manual_ids.json` (private mode 0600). Use a JSON object mapping each closing order ID string to its execution ID string. Use `{}` only after verifying no manual fills against the prior settlement. The cancelled baseline limit has no fill. This file requests the D1 archive at final ORD. Leave it in place. Run `bash "$O/schedule.sh" "$R" "$WEEK"`. Record the exact printed unit name in `timer`, including `.timer` and omitting the word `active`. Check the displayed schedule and `systemctl --user list-timers 'ats-ord-*'`. Monday 21 Dec must be the first scheduled date. The timer cannot submit a job without a successful startup pin.
3. Start in the first scheduled evening session, after the 17:00 reopen and the first new trading-date bar, with time for the full enable scan before the first night signal. Aim for 17:02. No activity on that trading date may precede the startup baseline. Run `bash "$O/enable_row.sh" "$R" "$MVID"` once under supervision. It makes one enable attempt. Only the complete approved Order Confirmation interruption permits acknowledging that exact notice. The calibration refusal blocks any rollback switch-off. A fresh full inspection requires row 1 enabled and all other rows disabled.
4. Require `ROW ON DEMO, running state verified`. Immediately save the complete masked startup read below. Startup also reads the account, database, full strategy history, record and advancing heartbeat. It saves the initial cash and floor and digests of the run ID, prior inventory and startup history. Compare the opening evidence with the reviewed prior settlement. The startup log prints only part of the configuration. Both setup readbacks remain necessary for cost, entry debit and DrillOnly.
5. Any uncertain enable, startup failure, missing pin or failed capture means the row may already be on. Follow the stop rule immediately. Preserve the run folder and establish actual exposure, orders and the enabled state. Never repeat the click or acknowledge a different dialog. Do not advance to the next size.

### Sunday startup read for D1 P3

Use the drill wrapper with empty SINCE. Keep the read and full run ID private. The readiness adapter calls the ordinary evaluator's existing `digest()` on the full `hb2.run` before passing it to the connection diagnostic.

```bash
umask 077
(set -C; bash "$B/drills/box_ps.sh" "$B/rehearsal_fe/state_read.ps1" 90 "" > "$ONE/startup.state") || exit 3
PRIOR_STARTUP="$ONE/startup.state"
PREV_RUN=$(python3 -IB - "$B/impl_readiness/checks" "$ONE" "$MVID" <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
from kits import banner, data, evaluator, need, segment, state
root = Path(sys.argv[2])
kv, logs = state(root / "startup.state")
rid = kv["hb2.run"]
pin = data(root / "pin.json")
api = evaluator(data(root / "settings.json"), pin["day"], data(root / "calendar.json"))
need(api.digest(rid) == pin["run"])
segment(logs, rid, banner("v44", sys.argv[3]), False)
print(rid)
PY
) || exit 3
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

## Findings and evidence

Each check leaves `$R/YYYY-MM-DD_slot/due.json`, a single-line `summary.txt` and a matching `FINDING_ats-ord-*` in `/mnt/data/orderflox-research/box/watch/findings`. A completed read also leaves `evidence.json`. Missing or interrupted reads may have only timing and failure evidence. The date comes from the file name. Check the timer and watcher if a due finding is missing. A silent timer cannot report its own outage until it resumes.

- **ORD OK slot** means the current run passed the checks at sampling time. Report the date, slot, counts and status in the session. Zero entries can be normal. Leave the row on until the scheduled session shutdown below.
- **ORD ATTENTION slot** includes a reason. Report it promptly, including available position and working-order counts. Missing evidence means unknown exposure. Apply the stop rule and consult `RECOVERY.md` §§1–6 for the condition. A later OK never clears an unresolved finding. Switching off alone cannot establish protection, flatness or exclusive authority.
- After reporting, follow the session's normal procedure for moving handled findings to `findings/handled/` and re-arm the waiter. Never include account identifiers, raw output, log excerpts or key material in a report.

Each check requires the full history of the current run with the pinned startup, no stop, no manual or drill transition, no HOLD or other safety fault and no adverse connection history. Only the documented Connecting/Connecting startup pair may be deferred, with both live services Connected and one clearance. The calibration exception for an overnight timeout never applies. Two heartbeat samples at least seven seconds apart must advance, be fresh within 60 seconds with two seconds of forward tolerance, and show completed, stateOk and validated true with held, manualHold and recoveryRequired false. Check the 17 record fields, all four dates and the successful trading session. The complete account scan checks both reads of material fields, terminal orders, no open position and the connected Simulation row.

The ledger covers every reservation through retirement, including multiple signals, individual fills, protection by entry execution ID, FPX outcomes, final cash postings, configured fees and the model result. The daily ORD check repeats the complete view and database read and independently calculates signed MNQ proceeds at two dollars per point. Cash deducts the verified round turn per filled micro. Model and daily profit deduct CostPerMicro. Cash-only mode requires zero execution charges and evidence for the configured entry debit. Ambiguous evidence needs owner review. At rollover model profit starts at confirmed profit, daily profit resets and the floor advances under v44 BeginDay.

## Monday 21 Dec shutdown and D1 handoff

This shutdown also applies on a zero-trade day. No size increase on Monday.

1. Wait for all four `$ONE/2026-12-21_<slot>/summary.txt` receipts to say `ORD OK` for morning, night, open and midday respectively. The 14:35 check **starts** then and includes another complete read after 15 seconds. Require `$ONE/2026-12-21_midday/summary.txt` to say `ORD OK midday` and its `evidence.json` to show `reconciled=true`. The earlier three checks are CHECK mode.
2. Report in the session and require all outstanding findings resolved. After the 14:35 check passes and before the next 17:00 session, the session runs `bash "$B/session_off/session_off_fe.sh" "$ONE" ord_one`. Require a fresh complete view with no position or working order before disable, confirmed row off, every run stopped and a second complete flat view with zero working orders. Require `SESSION OFF OK: ord_one`.
3. Verify the disabled row and take a fresh complete masked read with the same drill wrapper and empty SINCE. Require `runs_check.py` from `rehearsal_fe` to exit 0 with `ALL RUNS STOPPED`. Verify the last stop and both heartbeat run IDs equal the pinned full `PREV_RUN`, a stationary heartbeat (dispatch, audit and flags unchanged), clean record and reconciled cash, orders and executions. Keep the read private. Stop the handoff on any discrepancy.
4. Retire only the ordinary timer using `systemctl --user disable --now "$timer"`. Use the exact saved unit name with its existing `.timer` suffix. Verify it is disabled and inactive.
5. The session runs `bash "$B/session_off/session_remove_fe.sh" "$ONE" ord_one` before the drills. It independently verifies row off, all runs stopped and DEMO flat with no working orders before removing the disabled row. Require `ROW REMOVED OK: ord_one` and preserve strategy state, history, gate and lock. Require P6 with `bash "$B/drills/check_rows.sh" "$D1"` in the prepared D1 folder with its `drill.env`. Require 270 rows, all off, zero FastEval or legacy rows and only the expected disabled VORB Open / MNQ MAR27 on DEMO before drill setup.

Before D1 PRE, verify `$ONE/2026-12-21_midday/history.before.json` against the independent settlement, including `manual_ids`. ORD exports the masked terms from its two matching database reads even without new fills. Preserve the original. With `D1` set to the fresh private drill directory, copy once with `(umask 077; set -C; cat "$ONE/2026-12-21_midday/history.before.json" > "$D1/history.before.json") || exit 3`. Missing or inconsistent evidence blocks the drill. Never construct the archive from the PRE under test. For D2 use D1's verified `history.json` as D2's `history.before.json` and `PREV_ROUTE=post_drill`.

## Change from 1 to 40

Report the result in the session. Require a clean one-micro trading day with an actual completed one-micro trade, every scheduled OK, successful daily ORD, no unresolved findings and the complete Monday shutdown and D1 handoff above before increasing size. A zero-trade day still requires shutdown and cannot qualify a size increase.

The session repeats the preconditions, creates a fresh run folder ending in `_multi`, sets up the disabled row with `40` in place of `1`, supplies all three reviewed arguments again, installs a fresh calendar and enables at the next fresh session. Save the new folder as `MULTI="$R"` and the new exact timer name as `multi_timer`. Keep the original baseline and history. No drills are part of this kit.

## Wednesday 23 Dec multi-micro switch-off

1. Wait for the 14:35 check to finish, even with zero trades. Require all four 23 Dec summaries to be `ORD OK`, `$MULTI/2026-12-23_midday/summary.txt` to say `ORD OK midday`, its `evidence.json` to show `reconciled=true` and no unresolved findings. Report in the session.
2. The session runs `bash "$B/session_off/session_off_fe.sh" "$MULTI" ord_multi`. Require a fresh complete flat view with zero working orders before disable, confirmed row off, `ALL RUNS STOPPED` and a second complete flat view with no working order. Require `SESSION OFF OK: ord_multi`. Apply the stop rule on any discrepancy.
3. Verify the stopped instance against the multi-micro startup pin, stationary heartbeat and reconciled account and record. Retire only its timer with `systemctl --user disable --now "$multi_timer"` and verify disabled and inactive. Keep the disabled multi-micro row and all evidence. Wednesday authorizes switch-off only.

## Box rules and offline verification

Use only `/mnt/data/orderflox-research/box/a7/job.sh` for UI work in the a7-max session. Keep `# timeout=N` first on every desktop job. All streams go through `/mnt/data/orderflox-research/playback/mask.py` and `sed -E 's/DEMO[0-9]+/DEMO/g'`. Refer to the account as DEMO only. Never expose NinjaTrader log lines. Report counts, times and flags only. Never inspect `C:\ats\secret\*` or key files. Keep encoded PowerShell below 8,100 base64 characters. The kit adds no PowerShell payload. Never use `pkill -f` with a pattern in the invoking command line.

The controller respects `/mnt/data/orderflox-research/box/guard.sh` with zero meaning blocked. Weekday guards cover 06:25–06:45, 07:25–07:45 and 08:10–08:30 inclusive. Start supervised work well clear of these windows. Checks make no click on any dialog, switch, close, cancel or HOLD request.

Run `python3 -B "$O/tests/test_ord.py"` and `bash "$O/tests/approved.sh" "$B"` offline. The latter needs the local approved test trees. The tests use disposable directories under the kit. They never operate the machine, install real timers or use production masking keys.
