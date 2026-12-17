# FastEval50K v43 and v44 ordinary DEMO sessions

All dates and times are Chicago (CT). This kit is for the owner's simulated DEMO on the NinjaTrader Simulation connection, a7-max, MNQ 03-27. Leave the row enabled across sessions. The strategy has its own safety holds. The checks only observe and report. A check can miss an intratrade problem, and an ordinary HOLD can still allow strategy exits. The owner alone switches the row off.

## Before creating a row

- Confirm the installed source SHA-256 (reviewed `V44` from `install_fe/pins.env` for v44, or corrected v43 `f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b`), the installed Analyzer comparisons, the loaded module ID and the approved flat tests. Finish the FastFunded50K Analyzer check first if sharing the day. Keep other jobs off the desktop during setup, enable and the checks.
- Finish the stopped calibration reconciliation and the morning evidence review. Record the approved values of `VerifiedRoundTurn`, `CashOnlyEntryPerMicro` and `CostPerMicro`. All three are required, including an explicit `-1` for the entry debit if execution-reported fees were verified. Unknown round-turn fees cannot qualify. Never infer the debit or cost from a zero commission column.
- Verify calibration is stopped and its row removed. A successful CAL measurement can still have an unresolved RECOVERY marker. Complete the owner's stopped reconciliation under v43 `RECOVERY.md` §§5–6, including any required record recovery and manual switch resolution, before ordinary setup. Preserve the original 50,565.08 baseline, prior history, gate and lock. This kit never edits those files.
- Verify a complete flat DEMO view with zero working orders, current cash and record matching reviewed history, both services connected, active contract and Central clocks. Verify 270 existing rows, all disabled, no legacy or calibration strategy row, only the expected disabled VORB Open on DEMO. Keep settings, connection and account fixed. No other orders or enabled row.
- Use the user manager that runs the watcher. Verify its timers persist while logged out and the session has the usual `box/watch/wait_finding.sh` waiter armed. The watcher consumes files named `FINDING_*`. Re-arm the waiter after handling each batch.

## One-micro start

Use a fresh run directory for each switch-on. In the commands below `O` is the absolute path of this kit after deployment. While staged it is `$B/impl_ordfe/ord_fe`. Set `RT`, `ENTRY`, `COST` from the signed-off calibration evidence. Set `WEEK` to an absolute path to a checked local calendar as described below. No settings come from key files.

```bash
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
O="$B/ord_fe"
R="$O/run_$(TZ=America/Chicago date +%Y%m%d)_one"
MVID=$(cat "$B/install_fe/10_loaded_mvid.txt")
bash "$O/row_setup.sh" "$R" 50565.08 1 "${RT:?}" "${ENTRY:?}" "${COST:?}"
```

1. Check for `ROW READY (disabled) DEMO`. Both property readbacks must pass. Verify the top row is disabled and review `settings.json` against the evidence. Check the empty drill fields, DrillOnly false, AccountStartBalance, size and fees. Keep the row unchanged. On failure stop and check the actual row and dialogs with the owner. Never blindly rerun setup.
2. Before switch-on run `bash "$O/schedule.sh" "$R" "$WEEK"`. Record the printed timer name and check the displayed schedule and `systemctl --user list-timers 'ats-ord-*'`. Verify the first scheduled trading date matches the session to be enabled. The timer cannot submit a job without a successful startup pin.
3. Start in the first scheduled evening session, after the 17:00 reopen and the first new trading-date bar, with time for the full enable scan before the first night signal. Aim for 17:02. No activity on that trading date may precede the startup baseline. Run `bash "$O/enable_row.sh" "$R" "$MVID"` once under supervision. It makes one enable attempt. Only the complete approved Order Confirmation interruption permits acknowledging that exact notice. The calibration refusal blocks any rollback switch-off. A fresh full inspection requires row 1 enabled and all other rows disabled.
4. Require `ROW ON DEMO, running state verified`. Startup also reads the account, database, full strategy history, record and advancing heartbeat. It saves the initial cash and floor and digests of the run ID, prior inventory and startup history. Compare the opening evidence with the reviewed prior settlement. The startup log prints only part of the configuration. Both setup readbacks remain necessary for cost, entry debit and DrillOnly.
5. Any uncertain enable, startup failure or missing pin means the row may already be on. Report immediately. Preserve the run folder and have the owner inspect actual exposure, orders and the enabled state. Never repeat the click or acknowledge a different dialog. Do not advance to the next size.

## Calendar and user timer

Supply exactly seven consecutive calendar dates in ascending order, one space-separated date and session end per line. Use the verified NinjaTrader CME US Index Futures ETH calendar for that week. Use `closed` for Saturday, Sunday and every full holiday. Use the actual CT close for shortened sessions. Do not infer a holiday or normal hours from an empty trade history. The following is an example of the file format. Verify the holiday and early close against the installed template before using any dates.

```text
2026-12-18 16:00
2026-12-19 closed
2026-12-20 closed
2026-12-21 16:00
2026-12-22 16:00
2026-12-23 16:00
2026-12-24 12:15
```

The trading date begins the prior evening at 17:00 CT, including Sunday night for Monday. A closed date suppresses all four jobs. For a continuous run, append the next seven dates with the same schedule command and run folder before the current calendar expires. Mark the full holiday on the next sheet as well. Identical installation is safe to repeat. Conflicting dates and gaps are refused. A new week uses the same timer, row and run pin. No checks are inferred beyond the supplied dates.

| Check | Normal entry window, CT | Normal flat deadline | Check, CT |
|---|---|---|---|
| morning | Daily running-state check | After the night boundary | 08:31 |
| night · Strategy 6 | Prior evening through before 08:00 | 08:30 | 08:35 |
| open · VORB | 08:45 through before 10:30 | 11:15 | 11:20 |
| midday · VBreak2 | 11:30 through before 14:15 | 14:30 | 14:35 |

The v43 minute offsets are relative to 17:00. See `FastEval50K.cs` lines 35–44, 2605–2614, 2870–2874, 4195, 4307 and 4355. Signal bars use `m + 1`. The entry cutoff is the earlier of the slot cutoff and session end minus 30 minutes. The deadline is the earlier of slot flat and session end minus one minute. Skip a slot with no eligible bar. Check five minutes after each effective deadline. Morning at the night boundary defers through the inclusive guard. The last check of each open date runs ORD even with zero trades. For example, a 12:15 close yields a midday cutoff at 11:45, flat at 12:14 and check at 12:19.

The persistent systemd user timer in `~/.config/systemd/user` runs an absolute-path local poll each minute. No desktop traffic while waiting. The poll takes a lock, claims one directory per trading date and slot, and runs each due job once. A start three minutes or more after the guard-adjusted due time reports a missed check with no late box read. An interrupted claim reports attention on the next poll. If the manager was down, the next activation also reports missed slots. Old claims and failures never trigger repeat box attempts. A manual `bash "$O/reconcile.sh" ORD "$R" YYYY-MM-DD` uses the same final-check claim and runs only when due. Verify the dated summary and finding. An already handled or future check is a no-op.

## Findings and evidence

Each check leaves `$R/YYYY-MM-DD_slot/due.json`, a single-line `summary.txt` and a matching `FINDING_ats-ord-*` in `/mnt/data/orderflox-research/box/watch/findings`. A completed read also leaves `evidence.json`. Missing or interrupted reads may have only timing and failure evidence. The date comes from the file name. Check the timer and watcher if a due finding is missing. A silent timer cannot report its own outage until it resumes.

- **ORD OK slot** means the current run passed the checks at sampling time. Report the date, slot, counts and status to the owner. Zero entries can be normal. Leave the row on.
- **ORD ATTENTION slot** includes a reason. Report it promptly, including available position and working-order counts. Missing evidence means unknown exposure. Preserve evidence and defer all interventions to the owner. A later OK never clears an unresolved finding. Before switching off, the owner checks actual positions and orders and follows `RECOVERY.md` §§1–6 for the condition. Switching off alone cannot establish protection, flatness or exclusive authority.
- After reporting, follow the session's normal procedure for moving handled findings to `findings/handled/` and re-arm the waiter. Never include account identifiers, raw output, log excerpts or key material in a report.

Each check requires the full history of the current run with the pinned startup, no stop, no manual or drill transition, no HOLD or other safety fault and no adverse connection history. Only the documented Connecting/Connecting startup pair may be deferred, with both live services Connected and one clearance. The calibration exception for an overnight timeout never applies. Two heartbeat samples at least seven seconds apart must advance, be fresh within 60 seconds with two seconds of forward tolerance, and show completed, stateOk and validated true with held, manualHold and recoveryRequired false. Check the 17 record fields, all four dates and the successful trading session. The complete account scan checks both reads of material fields, terminal orders, no open position and the connected Simulation row.

The ledger covers every reservation through retirement, including multiple signals, individual fills, protection by entry execution ID, FPX outcomes, final cash postings, configured fees and the model result. The daily ORD check repeats the complete view and database read and independently calculates signed MNQ proceeds at two dollars per point. Cash deducts the verified round turn per filled micro. Model and daily profit deduct CostPerMicro. Cash-only mode requires zero execution charges and evidence for the configured entry debit. Ambiguous evidence needs owner review. At rollover model profit starts at confirmed profit, daily profit resets and the floor advances under v43 BeginDay.

## Change from 1 to 40

Only after a clean one-micro trading day with an actual completed one-micro trade, every scheduled OK, successful daily ORD and no unresolved findings, report the result and arrange the change with the owner. The owner manually switches off while flat after checking orders. Verify the previous instance stopped, its heartbeat is stationary and the account and record are reconciled. Retire only the old monitoring timer with `systemctl --user disable --now <printed-name>.timer` after the last check. Have the old disabled row removed under the approved supervised procedure. This kit has no row removal tool.

The agent repeats the preconditions, creates a fresh run folder name ending in `_multi`, sets up the disabled row with `40` in place of `1`, supplies all three reviewed arguments again, and installs a fresh calendar and enables at the next fresh session. Keep the original baseline and history. No drills are part of this kit.

## Box rules and offline verification

Use only `/mnt/data/orderflox-research/box/a7/job.sh` for UI work in the a7-max session. Keep `# timeout=N` first on every desktop job. All streams go through `/mnt/data/orderflox-research/playback/mask.py` and `sed -E 's/DEMO[0-9]+/DEMO/g'`. Refer to the account as DEMO only. Never expose NinjaTrader log lines. Report counts, times and flags only. Never inspect `C:\ats\secret\*` or key files. Keep encoded PowerShell below 8,100 base64 characters. The kit adds no PowerShell payload. Never use `pkill -f` with a pattern in the invoking command line.

The controller respects `/mnt/data/orderflox-research/box/guard.sh` with zero meaning blocked. Weekday guards cover 06:25–06:45, 07:25–07:45 and 08:10–08:30 inclusive. Start supervised work well clear of these windows. Checks make no click on any dialog, switch, close, cancel or HOLD request.

Run `python3 -B "$O/tests/test_ord.py"` and `bash "$O/tests/approved.sh" "$B"` offline. The latter needs the local approved test trees. The tests use disposable directories under the kit. They never operate the machine, install real timers or use production masking keys.
