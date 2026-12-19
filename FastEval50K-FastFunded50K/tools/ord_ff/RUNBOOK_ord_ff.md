# FastFunded50K v6 ordinary DEMO sessions

All dates and times are Chicago (CT). This kit is for the owner's simulated DEMO account on the NinjaTrader Simulation connection, a7-max, MNQ 03-27. Every "payout", "account", "floor" and "reserve" is a variable of the strategy's own model; no real account or money is involved. Real-money funded deployment remains unapproved (R145 §6).

Owner's operating decision (16 Dec, verbatim: "Bot + morning checks (Recommended)"): leave the row enabled across sessions. The strategy has its own safety holds that stop new entries on any anomaly. Automated read-only checks after each funded slot and each morning read the state, the account and a reconciliation, and report to the agent session. Tools never switch anything off. A check can miss an intratrade problem, and an ordinary HOLD can still allow strategy exits. The owner alone switches the row off. Run one micro first (`MaxMicros=1`), then several (`MaxMicros=40`).

## Before creating a row

Owner decision 36 requires one scoped v6 review before the Wednesday 23 Dec installation. The session must replace the blocked V6 pin after review. Require completed FastEval shutdown and the reviewed v45 predecessor. FastFunded has its own source, Analyzer and loaded MVID. Sunday 27 Dec after the reopen is the earliest conditional one-micro candidate for the Dec 28 trading date. Keep supervised ordinary qualification open after the Analyzer comparison.

- **Build and Analyzer qualification (R145 §6):** Confirm the installed `FastFunded50K v6` source SHA-256 matches the reviewed, nonempty `V6` in `$B/install_ff/pins_ff.env` and `NEW` in `$B/install_ff/target.env`. Require `BUILD=v6`, the installed single diagnostic Strategy Analyzer comparison (3,173 trades, 45 payouts, $110,612.00, 0 differences), and the loaded module ID in `$B/install_ff/10_loaded_mvid.txt`. Keep other jobs off the desktop during setup, enable and the checks.
- **Account selection.** The owner chooses the simulated account. Pass only `DEMO` when exactly one DEMO account exists on the Simulation connection, or a precomputed `sha256:<64 lowercase hex digits>` selector. Multiple DEMO accounts require the hash. Never put raw account identifiers in commands.
- **History.** Set `HISTORY=dec15` for the original 15 December archive account or `HISTORY=other` for any different account, including a fresh one. Choose from known account history independently of what the current tabs or database show. Setup requires `ORD_FF_HISTORY` and records the choice as `dec15` in `preflight.json`. The original account must retain all five frozen executions and nine frozen orders even if every archive ID disappears. Any matching archive ID also triggers the full check on an account classified as `other`.
- **Keep the account dedicated for the whole run.** Setup and switch-on check the Strategies grid for other enabled rows on the selected account. Setup also refuses an existing `FastFunded50K` row there. Ordinary polls do not continuously check the grid. **Never run `FastEval50K` and `FastFunded50K` together on the same account.** Even with separate accounts, the approved evaluation kit requires a single DEMO account for its database lookup, and both timers can compete for the same desktop. Check compatibility and avoid overlapping jobs before relying on either monitor.
- **First initialization (R145 §6, `FastFunded50K.cs:5618–5684`):**
  - On a brand-new unused DEMO account (zero prior orders and executions), `AccountStartBalance` must be strictly positive and match account cash within `$0.005`, with `FloorOverride=0`. `FastFunded50K` initializes `Documents\NinjaTrader 8\FastFunded50K\<stem>.txt` (format 9, `mode=funded`, `FundedVersion=11`, `floor=-2000`).
  - On any previously used DEMO account (any visible prior order or execution in `Account.Orders` or `Account.Executions`), an ordinary fresh start latches `HOLD: prior activity requires reconciliation`. Do **not** use an empty-schedule `DrillOnly=true` start as a shortcut (R145 §6). Independently reconcile any previously used DEMO account while stopped under `FastFunded50K` `RECOVERY.md` §§5–6 (establishing format 9, `mode=funded`, `FundedVersion=11`, positive `start`, `floor`, `confirmedProfit`, `modelProfit`, `dayPnl`, dates and clean recovery fields) before even its first flat or ordinary observation. This kit never edits state, lock, gate or manual switch files.
- **Reviewed fee inputs.** R149 measured `VerifiedRoundTurn=1.88`, `CashOnlyEntryPerMicro=0.94` and `CostPerMicro=2` for this Simulation feed. Each side posted 0.35 + 0.19 + 0.01 + 0.39 in cash with zero reported execution fees. Record the approved values of `VerifiedRoundTurn`, `CashOnlyEntryPerMicro` and `CostPerMicro` from the reviewed Simulation feed calibration evidence. All three are required, including an explicit `-1` for `CashOnlyEntryPerMicro` when execution-reported commissions are verified. A positive cash-only entry debit requires independent posting evidence. A net-only posting can still trigger attention. Never infer the entry debit or cost from a zero commission column.
- **Account and host readiness:** Verify a complete flat DEMO view on the selected account with zero working orders, current cash and record matching reviewed history, both services connected, active `MNQ 03-27` contract and Central clocks. Verify the systemd user manager persists while logged out and `box/watch/wait_finding.sh` is armed (re-arm after handling each batch of `FINDING_*` files).

## One-micro start

Use a fresh run directory for each switch-on. In the commands below `O` is the absolute path of this kit after deployment (while staged it is `$B/impl_ordff/ord_ff`). Set `ACCT` to the chosen DEMO account selector (`DEMO` or `sha256:<hex>`), `START_BALANCE` to its reconciled positive baseline, `RT`/`ENTRY`/`COST` from the reviewed fee evidence, and `WEEK` to an absolute path to a checked local calendar. No settings come from key files.

```bash
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
O="$B/ord_ff"
R="$O/run_$(TZ=America/Chicago date +%Y%m%d)_one"
MVID=$(cat "$B/install_ff/10_loaded_mvid.txt")
ORD_FF_HISTORY="${HISTORY:?}" bash "$O/row_setup.sh" "$R" "${ACCT:?}" "${START_BALANCE:?}" 1 "${RT:?}" "${ENTRY:?}" "${COST:?}"
```

1. `row_setup.sh` runs a read-only grid preflight before opening New Strategy. It checks inventory without printing strategy or instrument labels. It then configures 44 editors covering 21 platform settings and 23 of the 27 strategy properties and saves one disabled top row. With `BacktestChain=False`, ordinary operation omits `ChainStart`, `TradeLogPath`, `FundedEndDate` and `FundedDataExceptions`. Code fixes funded mode and preset 11. `DrillTimes` and `DrillAccount` are empty, `DrillSide=0`, `DrillOnly=False` and `FloorOverride=0`.
2. Check for `ROW READY (disabled) DEMO`. Both property readbacks must pass, and the saved row count must equal `preflight + 1`. Verify the selector in `settings.json` and the row counts and `dec15` flag in `preflight.json`. On failure stop and check the actual row and dialogs with the owner. Never blindly rerun setup.
3. Before switch-on run `bash "$O/schedule.sh" "$R" "$WEEK"`. Record the printed timer name (`ats-ord-ff-*.timer`) and check the displayed schedule and `systemctl --user list-timers 'ats-ord-*'`. Verify only funded checks (`morning`, `open`, `midday` — no `night` check) are scheduled and the first trading date matches the session to be enabled. The timer cannot submit a job without a successful startup pin.
4. Start in the first scheduled evening session after the 17:00 CT reopen (or before the 08:31 CT morning check on the first scheduled trading date, well clear of weekday guard windows) after the first new trading-date bar, with zero prior activity on that trading date. Run `bash "$O/enable_row.sh" "$R" "$MVID"` once under supervision. It makes one enable attempt, re-verifies exclusivity, refuses any rollback switch-off and inspects the enabled row. Only the exact approved `Order Confirmation` interruption qualifies. Both post-click grid reads must preserve the index and identity of each other enabled account. Identity comparisons stay inside the job.
5. Require `ROW ON DEMO, running state verified`. Startup reads the selected DEMO account, database, `Documents\NinjaTrader 8\FastFunded50K\<stem>.*`, full current-run log, format-9 record (`mode=funded`, `FundedVersion=11`) and advancing heartbeat. It checks `FastFunded50K v6, module <id>, Calculate=OnBarClose` and `live on MNQ ..., mode funded 11, status trading`, and pins opening cash, floor and digests of the run ID, prior inventory and startup history.
6. Any uncertain enable, startup failure or missing pin means the row may already be on. Report immediately. Preserve the run folder and have the owner inspect actual exposure, orders and the enabled state. Never repeat the click or acknowledge a different dialog. Do not advance to multi-micro sizing.

## Calendar and user timer

For the conditional Dec 27 start, check this proposed calendar against the installed holiday template, especially Dec 31 and Jan 1. Resolve any discrepancy before scheduling. Supply exactly seven consecutive calendar dates in ascending order, one space-separated date and session end per line, using the verified NinjaTrader CME US Index Futures ETH calendar (`closed` for Saturday, Sunday and every full holiday; actual CT close for shortened sessions). Do not infer a holiday or normal hours from an empty trade history.

```text
2026-12-26 closed
2026-12-27 closed
2026-12-28 16:00
2026-12-29 16:00
2026-12-30 16:00
2026-12-31 16:00
2027-01-01 closed
```

`SetFundedPreset()` (`FastFunded50K.cs:2677–2689`) sets `fUseS6 = false`, `fUseOpen = true`, `fUseMid = true`: Strategy 6 at night is disabled in funded mode. Only the morning check and the VORB (`open`) and VBreak2 (`midday`) slots run. A closed date suppresses all checks. Extend a continuous run by appending the next seven contiguous dates with the same `schedule.sh` command and run folder before the current calendar expires.

| Check | Eligible signal bars, CT | Normal flat deadline | Check, CT |
|---|---|---|---|
| morning | Daily running-state & rollover check | Overnight flat boundary | 08:31 |
| open · VORB | 09:00–10:15 every 15 minutes, one signal per date | 11:15 | 11:20 |
| midday · VBreak2 | 11:30–14:00 every 30 minutes, once per completed bar | 14:30 | 14:35 |

VORB allows a one- or two-minute signal delay and requires a session close after 15:00. The monitor can still check the open slot on a shortened date. For each eligible signal the evaluator allows submission from two seconds before to two minutes after its signal time, subject to the entry cutoff. Normal entry cutoffs are 10:30 for VORB and 14:15 for VBreak2.

Minute offsets are relative to 17:00 CT (`FastFunded50K.cs:29–37, 2677–2697, 2914–2924, 3180–3183, 4639–4643, 4687–4691`). Signal bars use `m + 1`. Entry cutoff is `min(slot cutoff, session end - 30m)`. Flat deadline is `min(slot flat, session end - 1m)`. The scheduler skips a slot if its cutoff falls at or before the start of its monitoring window. Checks run five minutes after each effective deadline. The inclusive 08:10–08:30 guard moves the morning check to 08:31. The last check of each open date runs `ORD` even with zero trades. A 12:15 close yields midday cutoff 11:45, flat 12:14 and `ORD` at 12:19. An 11:55 close skips midday and runs `ORD` at 11:20.

The persistent systemd user timer (`ats-ord-ff-*.timer` in `~/.config/systemd/user`) runs a local poll each minute with no desktop traffic while waiting, holds a run lock, claims one directory per trading date and slot, reports `missed check` (with no box read) if started 3+ minutes past the guard-adjusted due time, and reports `interrupted check` on an incomplete prior claim. A manual `bash "$O/reconcile.sh" ORD "$R" YYYY-MM-DD` shares the same final-check claim and runs only when due.

## Findings, funded accounting, floor and payout rules

Each check writes `$R/YYYY-MM-DD_slot/due.json`, a one-line `summary.txt` and a matching `FINDING_ats-ord-ff-*` in `/mnt/data/orderflox-research/box/watch/findings` (plus `evidence.json` on completed reads).

- **ORD OK slot** means the running instance passed all checks at sampling time. Report the date, slot, counts and status to the owner. Zero entries can be normal. Leave the row on.
- **ORD ATTENTION slot** includes a reason. Report promptly with available position and working-order counts. Missing evidence means unknown exposure. Preserve evidence and defer all interventions to the owner. A later OK never clears an unresolved finding. Before switching off, the owner checks actual positions and orders and follows `FastFunded50K` `RECOVERY.md` §§1–6.
- Move handled findings to `findings/handled/` and re-arm the waiter. Never include raw account identifiers, raw output, NinjaTrader log lines or key material in reports.

### Funded qualification and reconciliation rules (`FastFunded50K.cs`, R145 §6)

- **Supervised DEMO qualification remains outstanding (R145 §6).** Start with one micro. After the size change, observe ordinary VORB and VBreak2 trades, multi-fill brackets, residual exits (`FPX`), same-day accounting, rollover and recovery. Scheduled type 4 drills are unavailable in funded mode.
- **No night slot:** Any night-slot submission (`submitting night entry`) or execution before the earliest active funded slot fails with `night slot entry`.
- **Running state and record:** Requires `Documents\NinjaTrader 8\FastFunded50K\<stem>.*`, format 9, `mode=funded`, `FundedVersion=11`, `status=""`, all four dates equal to `DAY`, `recoveryRequired=0`, `FastFunded50K v6, module <id>, Calculate=OnBarClose`, `live on ... mode funded 11, status trading`, advancing fresh heartbeats (7+ seconds apart, <= 60s old), zero HOLDs, zero safety faults, no adverse connection or prior `ConnectionLost` (the checker permits only the deferred Connecting/Connecting startup pair with both live services Connected and one clearance), and no manual/drill transition.
- **Same-day accounting, daily cap and sizing (`FastFunded50K.cs:1976, 2684–2717, 5312–5691`):**
  - Preserve all cash events and their order. The strategy bounds each burst at 5 ms inclusive from its first debit. An incomplete split entry blocks dispatch. The evaluator checks the recorded timestamps. Check the final cash event, cache and record together.
  - For an Initialized stop or target, retain the temporary ID, the provider callback and the matching unfilled terms, parent and OCO. A return to the temporary ID after binding is a discrepancy. Only provider IDs identify executions. An isolated PositionAccount drop can clear after two fully agreeing watchdog samples. A target touch during recovery keeps the close veto pending execution evidence. Polls alone cannot prove those samples or continuous protection.
  - Signed MNQ proceeds at `$2/point`; cash deducts `VerifiedRoundTurn` per filled micro; `modelProfit` and `dayPnl` deduct `CostPerMicro`. Same-day `Reconcile()` calls before entries log `session ...` without resetting `dayPnl`, `modelProfit` or ratcheting `floor`.
  - Each reservation needs a fresh reconciliation within two minutes, allowing two seconds of clock tolerance. Preset 11 blocks new entries when `dayPnl >= 300`. Submitted size must match the preset calculation within the displayed room's half-cent rounding tolerance. It uses 7.5% room risk below the +$100 lock and 10% at or above it, subject to `MaxMicros` and the $100 margin. Partial fills are allowed.
  - VORB stops are at most 400 ticks and targets at most twice the stop. VBreak2 uses a maximum stop of 177 ticks long or 390 short. Its target is twice the stop capped at 457 ticks long or 130 short.
  - A blank initial entry or FPX return ID needs a later matching terminal callback and database order. Each FPX request must match the signed remaining position, and the returned order must match the requested quantity. A filled trade requires exactly one realized-model record with the correct trading date and modeled net.
- **Floor ratchet and funded status (`FastFunded50K.cs:5549–5580`):**
  - Each trading-date change during a run requires exactly one matching prior close. On a startup rollover the prior date must precede the first scheduled trading date, profit must match opening cash less the baseline, and the floor must already be at least `min(confirmedProfit - 2000, 100)` within display rounding.
  - At rollover (`BeginDay`), `FastFunded50K` logs `prior confirmed close`, ratchets `floorRel = max(floorRel, min(confirmedProfit - 2000, 100))`, sets `modelProfit = confirmedProfit`, resets `dayPnl = 0`, and evaluates `DecideStatus(true)`: `confirmedProfit <= floorRel` sets `FAILED` and `room < 400` (`StuckRoom`) sets `STUCK` (also evaluated on first start). Intraday `ConfirmTrade` checks `confirmedProfit <= floorRel` (`FAILED`). `PASSED` and `REPLACE` do not exist in funded mode. Any `STUCK` or `FAILED` status triggers `ORD ATTENTION`.
- **Payout-related cash rules (R145 §6, `FastFunded50K.cs:1976, 2660–2675, 5685–5691`, `RECOVERY.md` §5):**
  - `FundedDayEnd()` is Analyzer-only. Live mode never simulates or deducts payouts. Format 9 does not persist payout-cycle eligibility or deductions.
  - When sizing profit `min(modelProfit, confirmedProfit)` reaches at least `$4,600` (`$500` `PayoutMin` above `$2,100` `Buffer` + `$2,000` `fReserve`), `ReconcileCore` logs `funded: <amt> above buffer and reserve, verify cycle profit >= 500 and best day <= 40% before payout` immediately after `session ...`. This reminder is informational only; cash, `confirmedProfit`, `modelProfit` and `floor` must remain unchanged. The evaluator validates the reminder amount and counts reminders in `evidence.json` (`payoutReminders`).
  - Any cash withdrawal/payout deduction outside a trade triggers `cash changed outside a trade` and `HOLD: unexplained cash difference, reconcile account history` (preserved!). Per C6/P8 and R145 §6, complete the owner's stopped reconciliation procedure (`RECOVERY.md` §§5–6) before any payout deduction.

## Change from 1 to 40

Only after a clean one-micro trading day with an actual completed one-micro funded trade (VORB or VBreak2), every scheduled `ORD OK`, successful daily `ORD` reconciliation and no unresolved findings, report the result and arrange the change with the owner. The owner manually switches off while flat after checking orders. Verify the previous instance stopped, its heartbeat is stationary and the account and `FastFunded50K` record are reconciled. Retire only the old monitoring timer with `systemctl --user disable --now <printed-name>.timer` after the last check, and remove the old disabled `FastFunded50K` row under the approved supervised procedure.

Repeat the preconditions and create a fresh run folder ending in `_multi`. Repeat the setup command with the same `ACCT` and the same `ORD_FF_HISTORY="${HISTORY:?}"` classification, reconciled `START_BALANCE`, `40` in place of `1`, and the three reviewed fee inputs. Install a fresh calendar and enable at the next fresh session.

## Box rules and offline verification

Use only `/mnt/data/orderflox-research/box/a7/job.sh` for UI work in the a7-max session. Keep `# timeout=N` on line 1 of every desktop job. All streams go through `/mnt/data/orderflox-research/playback/mask.py` and `sed -E 's/DEMO[0-9]+/DEMO/g'`. Refer to the account as `DEMO` only; never expose account names or numbers, NinjaTrader log lines, `C:\ats\secret\*` or key files. Report counts, times and flags only. Keep encoded PowerShell below 8,100 base64 characters (this kit adds no PowerShell payload). Never use `pkill -f` with a pattern in the invoking command line.

The controller respects `/mnt/data/orderflox-research/box/guard.sh` (exit 0 = blocked; weekday guards cover 06:25–06:45, 07:25–07:45 and 08:10–08:30 CT inclusive). Start supervised work well clear of these windows. Monitoring checks never click a dialog, switch, close, cancel or HOLD request.

Run `python3 -B "$O/tests/test_ord.py"` and `bash "$O/tests/approved.sh" "$B"` offline. Tests use disposable directories inside the kit and never operate the machine, install real timers or load masking keys.

Verify the deployed guard, transport, masker, installed module, provider behavior and persistent user manager separately during supervised operation.
