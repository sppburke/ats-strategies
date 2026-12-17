# FastEval50K v44 Post-Calibration Stopped Record Recovery Procedure (DEMO)

> **Precedence Notice — 17–18 Dec 2026 DEMO Calibration (Owner Decisions 20–21):**
> For the **17–18 Dec 2026 simulated DEMO calibration on `a7-max`**, the owner's 16 Dec decisions 20–21 (`NOTES/FASTEVAL50K_STATE.md:227–234`) **supersede** the historical owner-only assignments, owner value sign-off, Path A (close NinjaTrader) default, and interactive PowerShell editing in §§2–5 and §9 below:
> - **Decision 20 (`"Keep NT open, locks held (Recommended)"` + `"i wnat you to do everything; i don't care when, whenever you want to do it"`):** Path B is selected. Keep NinjaTrader open on `a7-max` (preserving forward/paper charts, timers, and Thursday's loaded MVID in `bot/install_fe/10_loaded_mvid.txt`), hold both existing `.lock` and `.manual.gate` handles exclusively, and run M4 row removal (`bash "$B/session_off/session_remove_fe.sh" "$R" cal_m4`) and the post-calibration record swap as **session operations** via the reviewed wrapper `bash recswap/record_swap_fe.sh cal_recovery_20261218` from `bot/impl_recswap` (see [RUNBOOK_record_swap.md](../impl_recswap/recswap/RUNBOOK_record_swap.md)). The reviewed wrapper replaces manual owner sign-off and interactive §5.2 editing on the normal path.
> - **Decision 21 (`"Yes, session switches DEMO off (Recommended)"`):** Normal DEMO B6 switch-off is a **session operation** (`bash "$B/session_off/session_off_fe.sh" "$R" cal_b6`) after verifying zero positions and zero working orders.
> - **Unchanged rules (strictly preserved):**
>   - **Emergency paths remain separate stopped reconciliation under owner control.** Any watch `HOLD`/`HELD`/`ERROR`/`TIMEOUT`, B7 `RESULT: OWNER DECIDES`, emergency B6 resolution file (`cal_b6_emergency.txt` or `B6: recorded emergency resolution`), remaining `.manual` switch (§6.2), unresolved exposure, or swap `STOP` is refused by the normal swap wrapper (`STOP: separate reconciliation` for emergency B6) and follows `RECOVERY.md §§4–6` separately.
>   - **Live / VPS rules are unchanged.** Decisions 20–21 apply to the simulated DEMO account on `a7-max` only; on the live VPS (`bot/impl_vpskit/docs/RECOVERY.md`), closing NinjaTrader before replacing any durable record, live switch-offs, and `.manual` release remain owner-only.

**Scope:** Simulated DEMO account only on `a7-max` (NinjaTrader 8 `Simulation` connection, `MNQ 03-27` / `MNQ MAR27`). Every "account", "floor", "reserve", and "balance" below is a variable of `FastEval50K v44`'s own simulated model; nothing here touches real money or the live VPS.

**Window:** From the end of **B8** (and **M4** calibration row removal) on **Thursday 17 Dec 2026 night** through a verified clean format-9 durable record **before Sunday's ordinary setup (Sunday 20 Dec 2026 before ~16:45 CT)** (`bot/ord_fe/RUNBOOK_ord_fe.md`, targeting `17:02 CT` enable for Monday `2026-12-21`).

**Why this step is required (`I157_monday_preflight.md` §1.3):**
1. Thursday's calibration runs with `VerifiedRoundTurn=-1` and `CashOnlyEntryPerMicro=-1`, so after closing its 1-micro trade `FastEval50K v44` intentionally latches `HOLD: commission unverified, reconcile calibration trade and cash manually` (`FastEval50K_v44.cs:5018`) and retains the marked durable record (`status=RECOVERY`, `recoveryRequired=1`, `pendingSignal=FPL1_<32hex>`, `pendingDate=2026-12-18`, pre-trade `confirmedProfit=0`, `modelProfit=0`, `dayPnl=0`).
2. B7's CAL reconciliation explicitly **requires** that retained marker (`bot/cal_fe/tools/demo_reconcile2.py:324–326`), and neither B8 nor M4 (removing the calibration row) replaces the record.
3. On Sunday, if `recoveryRequired=1` remains in `DEMO<digits>.txt`, `FastEval50K_v44.cs:4496` immediately latches `HOLD("previous trade requires reconciliation: " + pendingSignal)` on startup and `bot/ord_fe/state_eval.py:105–108` fails `record or recovery`. `bot/ord_fe/RUNBOOK_ord_fe.md:9` therefore requires the owner's stopped record recovery **before** ordinary row setup.

**Paths used below** (same shell roots as `RUNBOOK_cal_fe.md` and `RUNBOOK_ord_fe.md`):
```bash
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
H="$B/rehearsal_fe"
C="$B/cal_fe"
CH="$C/tools"
O="$B/ord_fe"
RR="$B/impl_recrec"
RS="$B/impl_recswap/recswap"
R="$C/run_20261217"                 # Immutable B7/B8 calibration run folder (holds B6 cal_b6*_off_* and M4 cal_m4_remove_* receipts) — DO NOT overwrite or add morning_sr_*_final.txt here
REC_DIR="$RS/receipt-<id>"          # Private swap receipt directory created by record_swap_fe.sh (expected_replacement.json, m4_rows.txt, pre_tf.txt, pre_sr.txt, post_sr.txt, post_tf.txt, post_rows.txt)
```

---

## 1. Governing Lines (Quoted Verbatim)

### 1.1 `bot/cal_fe/tools/demo_reconcile2.py` (lines 324–326)
> ```python
> sig = rec.get("pendingSignal", "")
> ok("calibration marker retained", rec.get("status") == "RECOVERY" and rec.get("recoveryRequired") == "1" and rec.get("pendingDate") == DAY
>    and re.fullmatch(r"FPL\d+_[0-9a-f]{32}", sig or ""), (rec.get("status"), rec.get("recoveryRequired"), rec.get("pendingDate"), sig))
> ```

### 1.2 `bot/ord_fe/RUNBOOK_ord_fe.md` (lines 8–10)
> - Finish the stopped calibration reconciliation and the morning evidence review. Record the approved values of `VerifiedRoundTurn`, `CashOnlyEntryPerMicro` and `CostPerMicro`. All three are required, including an explicit `-1` for the entry debit if execution-reported fees were verified. Unknown round-turn fees cannot qualify. Never infer the debit or cost from a zero commission column.
> - Verify calibration is stopped and its row removed. A successful CAL measurement can still have an unresolved RECOVERY marker. Complete the owner's stopped reconciliation under v43 `RECOVERY.md` §§5–6, including any required record recovery and manual switch resolution, before ordinary setup. Preserve the original 50,565.08 baseline, prior history, gate and lock. This kit never edits those files.
> - Verify a complete flat DEMO view with zero working orders, current cash and record matching reviewed history, both services connected, active contract and Central clocks. Verify 270 existing rows, all disabled, no legacy or calibration strategy row, only the expected disabled VORB Open on DEMO. Keep settings, connection and account fixed. No other orders or enabled row.

### 1.3 `bot/review_live41/RECOVERY.md` §§5–6 (byte-identical to `bot/impl_v44/RECOVERY.md`)
- **Lines 290–293 (§5 stop proof & preservation):**
  > ```text
  > watchdog stopped, recovery required=<bool> <signal>, stateOk=<bool>, validated=<bool>, run=<id>
  > ```
  > Here validated records the value just before shutdown. Compare the stopped recovery flag and signal to the record, run and heartbeat. A clean stop requires an empty signal. A marked stop must identify the same reservation and date. A genuine fault can leave the instance stopped with reconciliation unresolved. A false recovery flag cannot certify a clean record, particularly when stateOk or validated is false. Preserve original files. Never edit an in-use record.
- **Lines 295–297 (§5 reconstruction & format-9 installation):**
  > - Verify terminal evidence and matched executions for entries, protective legs, FPX, platform and manual orders. Confirm flatness across instruments. Include outages, amendments, late fills and commissions.
  > - Reconstruct each Chicago trading date, actual gross proceeds, fees, final USD cash and modeled results using the configured cost. Verify the original baseline, confirmed profit, floor, daily results, funded cap if applicable and resulting status.
  > - If marked, install the independently reconciled format-9 record only while stopped. Retain all 17 keys and the correct account, mode, preset, baseline, dates and balances. A reconciled unmarked record has recoveryRequired=0, empty pendingSignal and pendingDate, and the proper resulting status. Never clear flags alone, delete history or reset the baseline. Missing state with prior lock, log or heartbeat evidence requires reconciliation. If any history is uncertain, keep the strategy disabled.
- **Line 303 (§5 calibration reconciliation):**
  > Preserve the original $50,565.08 baseline and the marked record with `status=RECOVERY`, `recoveryRequired=1`, the scheduled trading date and pendingSignal matching the current run’s `recovery marker installed for` line until stopped reconciliation.
- **Line 307 (§5 exception rule):**
  > If emergency actions or additional orders or executions break these assumptions, use separate stopped reconciliation and retain the marker.
- **Line 327 (§6 release guard):**
  > Verify that the exact row is disabled, the current run's `watchdog stopped` line is present, the account and durable record are reconciled, and the replacement configuration is ready. A stationary heartbeat alone can indicate a stalled dispatcher. For this rehearsal require exactly one DEMO record, switch, heartbeat, lock and log, all for the verified stem. Confirm the retained .manual.gate exists. Reject missing, duplicate or mismatched files. Open the matching existing .lock exclusively, verify that the matching .txt.heartbeat for the stopped run remains stationary for 20 seconds and remove **only** the verified .manual file while holding that lock. If any check fails, leave the switch in place. See [R103 §7.6](R103_twenty-third_review.md) for the release guard. Preserve the gate and lock files.
- **Line 329 (§6 restart verification):**
  > Verify the new startup account, contract, different run ID, stateOk=True, connected services, flat=True and recovery required=False. Check balances, floor, status, live-on message and the watchdog. Require the new run’s actual `watchdog started` line, absent switch and two recent advancing successful heartbeat samples with stateOk=True, validated=True, recoveryRequired=False, held=False and manualHold=False before relying on ordinary operation. A marker, terminal status or new HOLD calls for further review.

### 1.4 Live-Kit Corrections Applied in `bot/impl_vpskit/docs/RECOVERY.md` §§5–6
The reviewed live corrections tighten three requirements relative to `bot/review_live41/RECOVERY.md`:
- **Line 303 (§5 close NinjaTrader before record replacement):**
  > **Live handoff.** With NinjaTrader open, verify the disabled row, stopped run and stationary heartbeat and capture the stop with `-CheckStop` in the same PowerShell 7 console (`pwsh -NoProfile`) as described in §6. Then **close NinjaTrader before replacing any durable record** (`docs/INSTALL_LIVE.md` §6C). Keep the switch installed and the same PowerShell 7 console open through reconciliation.
- **Lines 313 & 321 (§5 calibration / fee discovery):**
  > Preserve the original `start=` baseline (`50000` on the fresh live VPS) and the marked record (`status=RECOVERY`, `recoveryRequired=1`, trading date, and `pendingSignal` matching the current run's `recovery marker installed for` line) until stopped reconciliation with NinjaTrader closed.
  >
  > Reconcile while NinjaTrader is closed.
- **Lines 337 & 341 (§6 dual-handle exclusive release guard & clean-record precondition):**
  > Leave the switch installed and **close NinjaTrader before replacing any durable record**. Complete stopped reconciliation under §5. Only then, with the replacement ready, run `.\manual_release_live.ps1 -Bot FastEval50K` in that same PowerShell 7 console.
  >
  > Open the matching existing `.lock` and `.manual.gate` exclusively, verify that the matching `.txt.heartbeat` for the stopped run remains stationary for 20 seconds and remove **only** the verified `.manual` file while holding both handles. If any check fails, leave the switch in place.

### 1.5 Strategy Load / Save / Rollover Contract (`bot/review_live41/FastEval50K_v44.cs`)
- `LoadState()` (`4608–4682`): `File.ReadAllLines(statePath)`; requires exactly 17 lines, each with one `=` (`i > 0 && i == line.LastIndexOf('=')`), no duplicate keys, `format=9`, `account == Account.Name`, `mode=evaluation`, `FundedVersion=10`, `Math.Abs(savedStart - AccountStartBalance) <= 0.005`, `-2000 - 1e-6 <= floor <= 100 + 1e-6`, `lastEod == confirmedDate == modelDate == dayPnlDate`, `date <= LatestTradingDate()`, `ValidCash(start + confirmedProfit)`, and when `recoveryRequired=0`: `pendingSignal == ""`, `pendingDate == ""`, `status` in `{"", "PASSED", "FAILED", "REPLACE"}`.
- `SaveState()` (`4696–4704`) & `InstallRecord()` (`4827–4832`): writes UTF-8 (no BOM) with LF (`\n`), flushes to disk (`Flush(true)`), and atomically replaces via `File.Replace(tmp, statePath, null)`.
- `NextStatus(double profit, bool newDay)` (`5219–5230`): for `Funded=false`: `"PASSED"` if `profit >= 3000 - 1e-6`; `"FAILED"` if `profit <= floorRel`; if `!newDay` returns `""`; on `newDay=true`, `"FAILED"` if `room < 60` (`DeadRoom`), `"REPLACE"` if `room < 1000` (`AbandonBelowRoom`), else `""`.
- `BeginDay(DateTime date, double real)` (`5232–5244`): on the first start of a later trading date (`2026-12-21 > 2026-12-18`), logs `prior confirmed close 2026-12-18 profit ...`, updates `floorRel = Math.Max(floorRel, Math.Min(confirmedProfit - 2000, 100))`, advances all 4 dates to `2026-12-21`, resets `dayPnl = 0`, sets `confirmedProfit = xi = real`, and evaluates `DecideStatus(true)`.
- `ReconcileCore(DateTime date)` (`5315–5348`): checks `Math.Abs((cash - startBalance) - confirmedProfit) <= 0.005`, runs `BeginDay(date, real)` when `date > lastEodDate`, writes the rolled record, and logs `session 2026-12-21, confirmed cash ..., model ..., floor ..., room ..., daily 0.00, status trading`.

---

## 2. Authority Split: Session Operations (17–18 Dec DEMO, Decisions 20–21) vs. Emergency / Live-VPS Owner-Only Rules

For the **17–18 Dec DEMO calibration on `a7-max`**, decisions 20–21 assign normal B6, M4, and the Path B record swap to the **session** using the reviewed tools below. Emergency reconciliation, `.manual` release, and **all live/VPS operations** remain **OWNER only**.

| Action | Who (17–18 Dec DEMO) | Tool / Route | Privacy & Safety Rule |
|---|---|---|---|
| Normal B6 switch off calibration row; normal M4 remove disabled calibration row | **Session** (decisions 20–21; live/VPS & emergencies stay **OWNER only**) | `bash "$B/session_off/session_off_fe.sh" "$R" cal_b6`; `bash "$B/session_off/session_remove_fe.sh" "$R" cal_m4` | Supervised session step only (never scheduled); writes `$R/cal_b6*_off_*` and `$R/cal_m4_remove_*`; flat + 0 working orders required |
| B7 stopped checks & CAL reconciliation | **Session (read-only)** | `bash "$C/cal_morning.sh" "$R/cal.env"` | Masked; `guard.sh` exit 1; never alters files |
| B8 independent evidence review | **Session / chain (offline)** | `chain_b8.sh` -> `reports/R149_cal_evidence.md` | Must end `RESULT: FEE MODEL VERIFIED: ...` |
| Compute plan, pre-write flat/grid/state checks, atomic Path B record swap (NT open, both locks held), and post-write verification | **Session** (decision 20; reviewed wrapper) | From `bot/impl_recswap`: `bash recswap/record_swap_fe.sh cal_recovery_20261218` | Runs `verify_record_recovery.py plan` + `verify`, fresh pre-write & post-write `tabs_full.py` (`pre_tf.txt`, `post_tf.txt`), dual exclusive locks (`.lock` + `.manual.gate`), real `DEMO<digits>` stays local on `a7-max`; writes private receipts under `bot/impl_recswap/recswap/receipt-*/` |
| Emergency reconciliation, non-normal calibration, Path A NT close/restart, or live/VPS record replacement | **OWNER only** | Separate stopped reconciliation (`RECOVERY.md §§4–6`), local PowerShell reference (§5.2) | Normal swap wrapper refuses emergencies (`STOP: separate reconciliation` on emergency B6); live/VPS always closes NT before replacement |
| Release `.manual` switch (ONLY on emergency branch `files.manual=1`) | **OWNER only** (or session wrapper **only** on owner's express request after verified replacement) | Local dual-lock PowerShell (§6.2) or `box_ps.sh manual_release.ps1` | Never delete `.manual` by hand; hold `.lock` (+ `.manual.gate`) exclusively across 20 s still check (`RECOVERY.md` §6) |
| Follow-up read-only verification before Sunday setup (if time elapsed since swap) | **Session (read-only)** | `box_ps.sh state_read.ps1`, `runs_check.py`, `verify_record_recovery.py verify --expected "$REC_DIR/expected_replacement.json"`, `tabs_full.py`, `fp_5_remove_old_check.py` | Outside guard windows; reference the successful `bot/impl_recswap/recswap/receipt-*/` directory (never overwrite `$R`); never print raw log lines or `DEMO<digits>` |
| Sunday ordinary setup, schedule, enable (`17:02 CT`) | **Session** (under owner supervision) | `ord_fe/row_setup.sh`, `schedule.sh`, `enable_row.sh` | Only after every check in §7 passes and `I157` §§1.1–1.4 prerequisites are resolved |

---

## 3. Whether NinjaTrader Must Be Closed — and When

### 3.1 The Document Conflict on `a7-max`
There is an explicit tension between the live-kit correction and `a7-max`'s shared DEMO setup (tracked as **Open Question Q1 & Q2** in §9):
1. **Literal live-kit rule (`bot/impl_vpskit/docs/RECOVERY.md:303, 313, 321, 337`):** *"close NinjaTrader before replacing any durable record"* and *"until stopped reconciliation with NinjaTrader closed"*.
2. **Original DEMO guide (`bot/review_live41/RECOVERY.md:293, 297, 327`) and `a7-max` drill/archive precedent (`bot/drills/RUNBOOK_drills_fe.md:153–160`, `bot/impl_archive/archive/RUNBOOK_archive.md:10`):** require the strategy instance to be verified stopped (row disabled/removed, `watchdog stopped`, stationary heartbeat, exclusive `.lock` acquired), keeping NinjaTrader open.
3. **Why closing NinjaTrader on `a7-max` is NOT free:**
   - **Forward & paper tests share that NinjaTrader process:** `Chart - ES MAR27` (5-min `AtsRangeForecastLabel(0815 CT)`) and 1-min `ES` & `NQ MAR27` (`AtsOwnResultCapture` Live) run inside `a7-max`'s NinjaTrader alongside active `ats-paper-*.timer` and `ats-fwd-*.timer` systemd timers (`bot/drills/charts_drill.sh:32, 54, 107`). Paper upkeep also tracks `verified_nt_start.txt` (`charts_drill.sh:132–141`), and Saturday **`09:55–10:20 CT`** is a guarded paper-reload window (`guard.sh:3, 8`).
   - **Loaded MVID risk (Open Question Q2):** NinjaTrader `8.1.9.1` performs in-memory NinjaScript compilation whose loaded `ModuleVersionId` (`install_fe/10_loaded_mvid.txt`) differs from the on-disk DLL MVID (`05_mvid.txt`) (`bot/install_fe/install_fe.sh:264–268`). `INSTALL_LIVE.md:96` explicitly caveats *"Every subsequent start **before a recompile/restart** must print that exact `<BUILD>`, `<loaded_guid>`"*. No project document proves that closing and reopening NinjaTrader `8.1.9.1` preserves Thursday's `10_loaded_mvid.txt`. If it changes, Sunday's `ord_fe/enable_row.sh` fails `build or preamble` **after** clicking Enable (`ord_fe/state_eval.py:180–182`), and Monday's `impl_readiness` rejects the run (`receipts.py:18–19, 47`).
   - **Note on stale text in `NOTES/PLAN_1217_thursday.md`:** Lines 33–36 defer Friday's `FastFunded50K v5` install to **Wed 23 Dec 16:00 CT** specifically to keep `NinjaTrader.Custom.dll` and Thursday's loaded MVID intact (leaving Friday's break free for this recovery). Lines 38–41 still carry superseded text referencing `install_ff/10_loaded_mvid.txt` — ignore lines 38–41 and keep Thursday's `install_fe/10_loaded_mvid.txt`.

### 3.2 Timing Window (Fri 18 Dec – Sun 20 Dec)
- **Market close:** **Friday 18 Dec 16:00 CT – Sunday 20 Dec 17:00 CT**.
- **Protected guard windows (`box/guard.sh`) — NEVER run box jobs or close NT during or overlapping these:**
  - Weekdays: `06:25–06:45 CT`, `07:25–07:45 CT`, `08:10–08:30 CT` (endpoints inclusive).
  - Saturday: `09:55–10:20 CT` (paper reload).
- **Recommended execution slot:** **Friday 18 Dec 16:05–16:55 CT** (immediately after market close, matching `PLAN_1217_thursday.md:36` *"The Friday break is free for the post-calibration record recovery"*), with **Saturday 19 Dec after 10:30 CT** or **Sunday 20 Dec before 15:30 CT** as backup — always completing well before Sunday's `~16:45 CT` ordinary row setup (`ord_fe/row_setup.sh` took ~7m40s on Wednesday).

### 3.3 Exact Pre-Replacement & Post-Replacement NT Handling
- **Path B — SELECTED for 17–18 Dec DEMO on `a7-max` (Owner Decision 20: `"Keep NT open, locks held (Recommended)"`, matching `review_live41/RECOVERY.md:297` & `drills/RUNBOOK_drills_fe.md:153`):**
  1. Require normal B6 (`$R/cal_b6*_off_result.txt` with `SESSION OFF OK` and matching receipts; no `cal_b6_emergency.txt`), B7 `RESULT: ALL CHECKS PASSED`, B8 `RESULT: FEE MODEL VERIFIED`, and M4 complete (`$R/cal_m4_remove_*` receipts; `record_swap_fe.sh` also takes a fresh grid scan confirming `DEMO FastEval50K rows: 0 | rows 270`, `enabled accounts: []`).
  2. Require a fresh complete account view (`pre_tf.txt`, strict `parse_tf(strict=True)`) before the final pre-write state read, confirming zero positions, zero working orders, unchanged order/execution IDs, and settled cash matching the accepted plan.
  3. Require `runs_check.py` `ALL RUNS STOPPED` and frozen heartbeat on the fresh pre-replacement `state_read.ps1` (`pre_sr.txt`).
  4. The reviewed wrapper (`bot/impl_recswap/recswap/record_swap_fe.sh` + `record_swap_fe.ps1`) acquires **both `DEMO<digits>.lock` and `DEMO<digits>.manual.gate` exclusively (`FileShare.None`)** before copying the marked archive and atomically replacing `DEMO<digits>.txt` (if any `FastEval50K` instance were alive, `.lock` acquisition fails immediately and aborts with nothing changed).
  5. Forward/paper charts, timers, `verified_nt_start.txt`, and Thursday's loaded MVID (`install_fe/10_loaded_mvid.txt`) remain completely untouched.
- **Path A — Close NinjaTrader (mandatory on the live VPS per `impl_vpskit/docs/RECOVERY.md:303, 313, 321, 337`; NOT used on 17–18 Dec `a7-max` DEMO unless an emergency requires separate owner recovery):**
  1. Confirm market is closed (`Fri >= 16:00 CT` or `Sat > 10:25 CT` / `Sun < 15:30 CT`), `guard.sh` exits `1`, `results/BOXCTL_OFF` is present, `ats-boxctl.timer` is inactive, and `runner_running=0`.
  2. Owner saves the NinjaTrader workspace (`Control Center > Workspaces > Save`) and verifies the three active charts (`Chart - ES MAR27` paper label + `ES` & `NQ MAR27` forward Live).
  3. Pause active `ats-paper-*.timer` and `ats-fwd-*.timer` (recording exact originally active names, never touching originally inactive timers) and verify no `ats-paper-*.service` or `ats-fwd-*.service` is active.
  4. Record `dll_sha256` and `labels_sha256` before exit (`drill_box_state.ps1` pattern).
  5. Owner closes NinjaTrader cleanly from Control Center (`File > Exit`; never force-kill) and verifies `ninjatrader_running=0`.
  6. Perform §5 (owner backs up & replaces `DEMO<digits>.txt`) and, if on the emergency switch branch, §6.2 (release `.manual`) **while NinjaTrader is closed**.
  7. Run the fresh offline masked `state_read.ps1` (§7.1) — works while NT is closed! — and verify `VERDICT RECORD_RECOVERY: PASS` (§7.3).
  8. Owner restarts NinjaTrader, completes any local login (`welcome_login`) and Simulation mode selection, dismisses any announcement, and reconnects `Simulation`.
  9. Verify `dll_sha256` is unchanged, `labels_sha256` is unchanged, forward & paper charts are intact and restored (updating `verified_nt_start.txt` per `charts_drill.sh:132–141`), re-start **only** the originally active `ats-paper-*`/`ats-fwd-*` timers, and run fresh `tabs_full.py` + `fp_5_remove_old_check.py` (§7.5).
  10. Confirm loaded MVID handling before enabling any strategy row (see Q2).

---

## 4. Deriving the 17 Replacement Record Values from B7/B8 Evidence

### 4.1 Prerequisites Before Computing the Replacement
Stop and follow `RECOVERY.md §§4–5` separately (do **not** use the normal post-B8 path below) unless **every** prerequisite holds:
1. **Normal B6 complete (decision 21 — session operation `session_off_fe.sh "$R" cal_b6`):**
   - `$R/cal_b6*_off_result.txt` for the latest attempt ends with `SESSION OFF OK: <tag>`, with complete matching `$R/cal_b6*_off_*` step receipts (`guard_*`, `before`, `disable`, `inspect`, `confirm`, `state` matching `R3`, `runs`, `after`).
   - **No emergency B6 resolution:** `$R/cal_b6_emergency.txt` must be absent and `$R/morning_summary.txt` must carry `B6: SESSION OFF OK: <tag>` (not `B6: recorded emergency resolution`). An emergency B6 resolution file sends the normal swap wrapper to `STOP: separate reconciliation`.
2. **B7 passed (`cal_morning.sh`):**
   - `$R/morning_summary.txt` ends with exact line `RESULT: ALL CHECKS PASSED` (not `RESULT: OWNER DECIDES`).
   - `$R/morning_summary.txt` confirms `watch end: NORMAL, hold: -`, `row off: INSPECTION OK`, `stopped: VERDICT stopped: PASS | run <R3>`, `ALL RUNS STOPPED`, `non-terminal 0 | DEMO positions 0 |`, `CAL reconciliation: RECONCILED`, and `B6: SESSION OFF OK: <tag>`.
   - `$R/morning_sr_*_final.txt` shows `files.manual=0`, `files.lock=1`, `files.manual.gate=1`, `records=1`, frozen heartbeat for `R3`, complete log ending in `watchdog stopped, recovery required=True <pendingSignal>, stateOk=True, validated=True, run=<R3>`, and marked pre-trade record (`start=50565.08`, `floor=-2000`, `confirmedProfit=0`, `modelProfit=0`, `dayPnl=0`, `status=RECOVERY`, `recoveryRequired=1`, `pendingDate=2026-12-18`).
   - Full CAL reconciliation receipt (`$R/<MMDD>_reconcile_CAL_<HHMMSS>_<pid>.txt`) ends with `RESULT: RECONCILED`, `failed 0`, `[exit 0]`, showing `new executions 2, new orders 3` (bracket exit) or `4` (FPX timed exit), all 5 baseline executions and 9 baseline orders unchanged, and stable `final cash` over two complete views 15 s apart.
3. **B8 affirmative verdict (`reports/R149_cal_evidence.md`):**
   - Ends with `RESULT: FEE MODEL VERIFIED: VerifiedRoundTurn=<RT> CashOnlyEntryPerMicro=<ENTRY> CostPerMicro=<COST>`.
   - Confirm `COST == 2` (or stop to resolve Q6 before ordinary/drill setup). On the 17–18 Dec DEMO path (decision 20), `verify_record_recovery.py plan` inside `record_swap_fe.sh` enforces these values automatically without separate owner sign-off.
4. **M4 complete (decision 20 — session operation `session_remove_fe.sh "$R" cal_m4`, `RUNBOOK_cal_fe.md:94`):**
   - The session removes the disabled calibration row via `bash "$B/session_off/session_remove_fe.sh" "$R" cal_m4` (preserving all files in `Documents\NinjaTrader 8\FastEval50K\`), requiring `ROW REMOVED OK: cal_m4` (or `cal_m4_r<n>` on a pre-dispatch retry).
   - Real M4 receipts are written under **`$R/cal_m4_remove_*`** (or `$R/cal_m4_r<n>_remove_*`): `cal_m4_remove_guard_*`, `cal_m4_remove_inspect.txt`, `cal_m4_remove_state.txt`, `cal_m4_remove_runs.txt`, `cal_m4_remove_before.txt`, `cal_m4_remove_remove.txt`, and `cal_m4_remove_check.txt` (`DEMO FastEval50K rows: 0 | rows 270`, `DEMO inventory: [(..., 'VORB Open', 'MNQ MAR27', False)]`, `enabled accounts: []`, `[exit 0]`). `record_swap_fe.sh` verifies these M4 receipts and also captures its own fresh pre-write grid scan (`m4_rows.txt`) inside `impl_recswap/recswap/receipt-*/`.

### 4.2 Exact Arithmetic (Using Exact Decimal — Never IEEE-754 Float Rounding)
From the B7 CAL reconciliation DB rows (`   exec [...] | time ...`), `$R/morning_tf_*.txt`, `$R/morning_sr_*_final.txt`, `$R/state.json`, and B8 (`RT`, `ENTRY`, `COST`):
- `start` = **`50565.08`** (preserved original baseline; **never** reset to post-trade cash).
- `P_in` = entry execution price (Buy 1 micro, `MNQ 03-27`, `0.25` tick grid, `Name == pendingSignal`).
- `P_out` = exit execution price (Sell 1 micro, `MNQ 03-27`, `0.25` tick grid, `Stop loss` / `Profit target` / `FPX1_<sig>` / `FPX2_<sig>`).
- `gross` = `(P_out - P_in) * 2` (signed long 1 micro, MNQ `$2/pt`; exact multiple of `$0.50`).
- `C_final` = settled USD `cash` from CAL reconciliation (`view:` & `calibration arithmetic:`) agreeing identically with `$R/morning_tf_*.txt`.
- `charges` = `50565.08 + gross - C_final` (must equal B8 `VerifiedRoundTurn`).
  - If `CashOnlyEntryPerMicro == -1` (execution-reported fees): DB `sum(Commission + Fee)` over the 2 new executions must equal `RT`.
  - If `CashOnlyEntryPerMicro >= 0` (cash-only fees): DB `sum(Commission + Fee)` must be `0`, `0 <= ENTRY <= RT`, `RT > 0`, and the entry debit **must be established** by observed B4 `entry_cash` (`50565.08 - entry_cash == ENTRY`) or by the strategy's timestamped `USD CashValue` events in the calibration log; if neither establishes `ENTRY`, `verify_record_recovery.py plan` fails.
- `confirmedProfit` = `C_final - 50565.08` (= `gross - charges`).
- `modelProfit` = `0 + (gross - 2)` (using calibration's configured `CostPerMicro = 2`; must match `closed long 1 micros, ... model <M>, daily <D> on 2026-12-18` in `$R/morning_sr_*_final.txt`!).
- `dayPnl` = `0 + (gross - 2)` (must also match `daily <D>` in the same log line!).
- `floor` = **`-2000`** (exact string `"-2000"`, NOT `"-2000.00"` — `floorRel` does **not** advance mid-day on `2026-12-18`; `FastEval50K v44` automatically rolls it in `BeginDay` on Sunday `2026-12-21`!).
- `status` = `NextStatus(confirmedProfit, newDay=false)`:
  - `"PASSED"` if `confirmedProfit >= 3000 - 1e-6`
  - `"FAILED"` if `confirmedProfit <= -2000`
  - `""` (empty string = `trading`) otherwise — required to proceed to Sunday's ordinary setup!

### 4.3 Canonical 17-Key Format-9 Replacement Record (`FastEval50K_v44.cs:4697–4703`)

| Line | Key | Replacement Value | Source / Invariant |
|---:|---|---|---|
| 1 | `format` | `9` | Literal format-9 (`LoadState:4631`) |
| 2 | `account` | `<exact local DEMO<digits>>` | Preserved verbatim from existing `DEMO<digits>.txt` on `a7-max`; never sent off-box |
| 3 | `mode` | `evaluation` | Literal (`LoadState:4634`) |
| 4 | `FundedVersion` | `10` | Literal (`LoadState:4635`, `state_eval.py:82`) |
| 5 | `start` | `50565.08` | **Preserved original baseline** — never reset (`RUNBOOK_ord_fe.md:9`) |
| 6 | `floor` | `-2000` | Exact string `"-2000"` (`rehearsal_fe/state_eval.py:82`); rolls on `2026-12-21` `BeginDay` |
| 7 | `status` | *(empty)* | `NextStatus(confirmedProfit, false)` -> `""` (`status=` with nothing after `=`) |
| 8 | `lastEod` | `2026-12-18` | Calibration trading date `DAY` — **never** prematurely `2026-12-21` |
| 9 | `confirmedProfit` | `<C_final - 50565.08>` | Exact decimal, no `$`/`,`/`+` (e.g. `38.12`, `-21.88`, `8.12`, `0`) |
| 10 | `confirmedDate` | `2026-12-18` | Equal to `lastEod` (`LoadState:4650`) |
| 11 | `modelProfit` | `<gross - 2>` | Exact decimal using calibration `CostPerMicro=2` (e.g. `38`, `-22`, `8`, `-2`) |
| 12 | `modelDate` | `2026-12-18` | Equal to `lastEod` (`LoadState:4650`) |
| 13 | `dayPnl` | `<gross - 2>` | Exact decimal using calibration `CostPerMicro=2` (e.g. `38`, `-22`, `8`, `-2`) |
| 14 | `dayPnlDate` | `2026-12-18` | Equal to `lastEod` (`LoadState:4650`) |
| 15 | `recoveryRequired` | `0` | Cleared (`LoadState:4680`, `ord_fe/state_eval.py:107`) |
| 16 | `pendingSignal` | *(empty)* | Empty (`pendingSignal=`) |
| 17 | `pendingDate` | *(empty)* | Empty (`pendingDate=`) |

**Encoding & line count:** UTF-8 **without BOM**, LF (`\n`) line endings, trailing newline after line 17, **zero** extra blank lines (exact 17 physical lines; a trailing blank line makes 18 lines and throws `FormatException` in `LoadState()`).

**Worked examples** (assuming cash-only `RT = $1.88`, `ENTRY = $0.94`, `CostPerMicro = 2`):

| Calibration Outcome | `gross` | `C_final` | Replacement (`2026-12-18`) `floor / conf / model / dayPnl` | Auto Rollover on Sun `17:02` (`2026-12-21` `BeginDay`) `floor / conf / model / dayPnl / room` |
|---|---|---|---|---|
| Target (+80 ticks = +20 pts) | `+40.00` | `50603.20` | `-2000 / 38.12 / 38 / 38` | `-1961.88 / 38.12 / 38.12 / 0 / 2000` |
| Stop (-40 ticks = -10 pts) | `-20.00` | `50543.20` | `-2000 / -21.88 / -22 / -22` | `-2000 / -21.88 / -21.88 / 0 / 1978.12` |
| Timed FPX (+20 ticks = +5 pts) | `+10.00` | `50573.20` | `-2000 / 8.12 / 8 / 8` | `-1991.88 / 8.12 / 8.12 / 0 / 2000` |
| Timed FPX (0 ticks = flat) | `0.00` | `50563.20` | `-2000 / -1.88 / -2 / -2` | `-2000 / -1.88 / -1.88 / 0 / 1998.12` |

### 4.4 Run the Offline Plan Checker (Automatically Invoked by `record_swap_fe.sh`)
On the 17–18 Dec DEMO path (decision 20), `bash recswap/record_swap_fe.sh cal_recovery_20261218` runs `verify_record_recovery.py plan` automatically and writes the verified plan to its private receipt directory `bot/impl_recswap/recswap/receipt-*/expected_replacement.json`. To run the offline plan check standalone (without touching `a7-max`), pass a private `--out-json` path outside `$R`:

```bash
python3 -I "$RR/verify_record_recovery.py" plan \
  --cal-run "$R" \
  --b8-report /mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/R149_cal_evidence.md \
  --next-day 2026-12-21 \
  --out-json "$REC_DIR/expected_replacement.json"
```

Require exit `0` and `VERDICT PLAN: PASS`, plus `NEXT_SESSION_PREVIEW (2026-12-18 -> 2026-12-21): ... status=trading`. No separate owner sign-off is required on the normal 17–18 Dec DEMO route (decision 20).

### 4.5 What Must Be Preserved Untouched
1. **Original baseline:** `start=50565.08` (never reset to `C_final`).
2. **Account DB & tab history (`NinjaTrader.sqlite` & Control Center):** All **5 baseline executions** (`747786120007_1..3`, `747786120048_1..2`), **9 baseline orders** (`747786120007..089`), plus the **2 calibration executions** and **3–4 calibration orders** (= 7 executions, 12–13 orders). `ord_fe/state_eval.py:447–459` pins this exact `prior_ex`/`prior_od` history on Sunday `START` (and Monday D1 requires it in `history.before.json`, `I157` §2.3).
3. **`Documents\NinjaTrader 8\FastEval50K\DEMO<digits>.log`:** Preserve **byte-identical**. `ord_fe/state_eval.py:137–160` and `impl_readiness` validate complete run continuity from line 1.
4. **`Documents\NinjaTrader 8\FastEval50K\DEMO<digits>.txt.heartbeat`:** Preserve **byte-identical**. It remains frozen at R3's stopped audit (with `hb1.recoveryRequired=True` from R3); do **not** hand-edit the heartbeat — Sunday's ordinary start overwrites it with R4's advancing heartbeats.
5. **`Documents\NinjaTrader 8\FastEval50K\DEMO<digits>.lock` and `DEMO<digits>.manual.gate`:** Preserve both files untouched (`RECOVERY.md:40, 43, 327, 341`; `RUNBOOK_ord_fe.md:9`).
6. **Original marked `DEMO<digits>.txt`:** Archive a verified copy **outside** `Documents\NinjaTrader 8\FastEval50K\` — specifically to `Documents\NinjaTrader 8\FastEval50K_archive\cal_recovery_20261218\DEMO<digits>.txt.marked` — leaving **zero** extra or backup files inside `FastEval50K\` (`ord_fe/state_eval.py:80–83`, `archive_state_fe.ps1:20`). Never reuse, overwrite, or rename an archive directory, with the **sole exception** of the independently verified guard-interruption rename (`cal_recovery_20261218` -> `cal_recovery_20261218_guard1`) documented in `RUNBOOK_record_swap.md` when the swap's own final guard fires after `GRID CLEAR` and a masked read confirms the archive copy's SHA-256 equals the unchanged active record's SHA-256.
7. **Immutable B7/B8 run folder `$R` (`bot/cal_fe/run_20261217/`):** Never modify or drop new `morning_sr_*_final.txt` files into `$R`; `impl_readiness/checks/receipts.py:105, 135` requires `$R`'s sole `morning_sr_*_final.txt` to retain the pre-recovery marked record!

---

## 5. Atomic Record Replacement on `a7-max`

### 5.1 Primary Route for 17–18 Dec DEMO (Session Wrapper — Decision 20)
For the 17–18 Dec DEMO calibration on `a7-max` (decision 20: Path B, NinjaTrader open, both locks held, session-operated), run **only** the reviewed wrapper from `bot/impl_recswap` (see [RUNBOOK_record_swap.md](../impl_recswap/recswap/RUNBOOK_record_swap.md)):

```bash
bash recswap/record_swap_fe.sh cal_recovery_20261218
```

The wrapper runs `verify_record_recovery.py plan`, verifies normal B6 (`$R/cal_b6*_off_result.txt` + receipts, excluding emergency B6 with `STOP: separate reconciliation`) and confirmed M4 (`$R/cal_m4_remove_*`), runs a fresh grid scan (`m4_rows.txt`), takes a fresh complete account view (`pre_tf.txt`, strict `parse_tf(strict=True)`) **before** the final pre-write state read (`pre_sr.txt`), performs the dual-lock archive + atomic replacement via `record_swap_fe.ps1`, and runs the complete §7 post-write verification (`post_sr.txt`, `post_tf.txt`, `post_rows.txt`, `verify_record_recovery.py verify`), saving all private receipts under `bot/impl_recswap/recswap/receipt-*/`.

### 5.2 Emergency / Owner-Only Local PowerShell Replacement Reference (Windows PowerShell 5.1 & PowerShell 7 Compatible)
**Not used on the normal 17–18 Dec DEMO route** (replaced by §5.1 above under decision 20). Retained as the owner-only local reference for separate emergency recovery or non-delegated / live-VPS (Path A, NinjaTrader closed) recovery. Run the entire block locally on the host in an interactive PowerShell console as the desktop user running NinjaTrader (never through an agent transport, never logged to chat). It reads the real `account=` line directly from the verified `DEMO<digits>.txt`, holds **both `.lock` and `.manual.gate` exclusively**, verifies the stopped log and marked record before changing anything, archives the original marked record **outside** `FastEval50K\`, writes UTF-8 (no BOM) LF `\n` to a `.tmp` file, flushes to disk, atomically replaces `DEMO<digits>.txt` via `File.Replace`, and reads back all 17 lines (printing only masked confirmation):

```powershell
& {
    $ErrorActionPreference = 'Stop'
    $day = Read-Host 'Calibration trading date YYYY-MM-DD (expected 2026-12-18)'
    $conf = Read-Host 'Verified confirmedProfit (exact decimal, e.g. 38.12 or -21.88; no $ or +)'
    $mod = Read-Host 'Verified modelProfit (exact decimal, e.g. 38 or -22; no $ or +)'
    $dpnl = Read-Host 'Verified dayPnl (exact decimal, e.g. 38 or -22; no $ or +)'

    if ($day -cnotmatch '^\d{4}-\d{2}-\d{2}$') { throw 'Invalid date format' }
    foreach ($v in @($conf, $mod, $dpnl)) {
        if ($v -cnotmatch '^-?(?:\d+(?:\.\d+)?|\.\d+)$') { throw "Invalid numeric format: $v" }
    }

    $ntDir = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8'
    $dir = Join-Path $ntDir 'FastEval50K'
    $archDir = Join-Path (Join-Path $ntDir 'FastEval50K_archive') ('cal_recovery_' + $day.Replace('-', ''))
    $recs = @(Get-ChildItem -LiteralPath $dir -Force | Where-Object { $_.Name -cmatch '^DEMO\d+\.txt$' })
    if ($recs.Count -ne 1) { throw ("Expected exactly 1 DEMO record, found " + $recs.Count) }

    $recPath = $recs[0].FullName
    $stem = [IO.Path]::GetFileNameWithoutExtension($recs[0].Name)
    $lockPath = Join-Path $dir ($stem + '.lock')
    $gatePath = Join-Path $dir ($stem + '.manual.gate')
    $logPath  = Join-Path $dir ($stem + '.log')
    $hbPath   = Join-Path $dir ($stem + '.txt.heartbeat')
    foreach ($req in @($lockPath, $gatePath, $logPath, $hbPath)) {
        if (-not (Test-Path -LiteralPath $req -PathType Leaf)) { throw ("Missing required file: " + [IO.Path]::GetExtension($req)) }
    }

    # Acquire both existing instance lock and manual gate exclusively (proves no strategy instance is active).
    $lockFs = [IO.FileStream]::new($lockPath, [IO.FileMode]::Open, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
    try {
        $gateFs = [IO.FileStream]::new($gatePath, [IO.FileMode]::Open, [IO.FileAccess]::ReadWrite, [IO.FileShare]::None)
        try {
            $oldLines = [IO.File]::ReadAllLines($recPath)
            if ($oldLines.Count -ne 17) { throw ("Expected 17 lines in existing record, found " + $oldLines.Count) }
            $d = @{}
            foreach ($l in $oldLines) {
                $idx = $l.IndexOf('=')
                if ($idx -le 0 -or $idx -ne $l.LastIndexOf('=')) { throw 'Malformed existing record line' }
                $k = $l.Substring(0, $idx)
                if ($d.ContainsKey($k)) { throw "Duplicate key: $k" }
                $d[$k] = $l.Substring($idx + 1)
            }
            if ($d['format'] -cne '9' -or $d['account'] -cne $stem -or $d['mode'] -cne 'evaluation' -or
                $d['FundedVersion'] -cne '10' -or $d['start'] -cne '50565.08' -or $d['floor'] -cne '-2000' -or
                $d['status'] -cne 'RECOVERY' -or $d['recoveryRequired'] -cne '1' -or
                $d['pendingDate'] -cne $day -or [string]::IsNullOrWhiteSpace($d['pendingSignal'])) {
                throw 'Existing record does not match expected marked calibration state; nothing changed'
            }

            # Verify log ends with the matching marked watchdog stopped line.
            $logLines = [IO.File]::ReadAllLines($logPath)
            if ($logLines.Count -lt 1 -or $logLines[-1] -cnotmatch ('^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} watchdog stopped, recovery required=True ' + [regex]::Escape($d['pendingSignal']) + ', stateOk=True, validated=True, run=([0-9a-f]{32})$')) {
                throw 'Last log line is not the expected marked watchdog stopped line; nothing changed'
            }
            $stopRun = $Matches[1]
            $hbLines = [IO.File]::ReadAllLines($hbPath)
            if (-not ($hbLines -contains ('run=' + $stopRun))) {
                throw 'Heartbeat run does not match stopped log run; nothing changed'
            }

            # Preserve original marked record outside FastEval50K\ (refuses overwrite).
            $null = [IO.Directory]::CreateDirectory($archDir)
            $archPath = Join-Path $archDir ($stem + '.txt.marked')
            if (Test-Path -LiteralPath $archPath) { throw 'Archive backup already exists; refuse to overwrite' }
            [IO.File]::Copy($recPath, $archPath, $false)
            $hOld = (Get-FileHash -LiteralPath $recPath -Algorithm SHA256).Hash
            $hArc = (Get-FileHash -LiteralPath $archPath -Algorithm SHA256).Hash
            if ($hOld -cne $hArc) { throw 'Archive copy hash mismatch; nothing replaced' }

            # Build exact canonical 17-line format-9 replacement (UTF-8 no BOM, LF).
            $newLines = @(
                'format=9',
                ('account=' + $d['account']),
                'mode=evaluation',
                'FundedVersion=10',
                'start=50565.08',
                'floor=-2000',
                'status=',
                ('lastEod=' + $day),
                ('confirmedProfit=' + $conf),
                ('confirmedDate=' + $day),
                ('modelProfit=' + $mod),
                ('modelDate=' + $day),
                ('dayPnl=' + $dpnl),
                ('dayPnlDate=' + $day),
                'recoveryRequired=0',
                'pendingSignal=',
                'pendingDate='
            )
            $utf8NoBom = [Text.UTF8Encoding]::new($false)
            $bytes = $utf8NoBom.GetBytes(($newLines -join "`n") + "`n")
            $tmpPath = $recPath + '.' + [Guid]::NewGuid().ToString('N') + '.tmp'
            try {
                $tf = [IO.FileStream]::new($tmpPath, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
                try {
                    $tf.Write($bytes, 0, $bytes.Length)
                    $tf.Flush($true)
                } finally { $tf.Dispose() }
                [IO.File]::Replace($tmpPath, $recPath, $null)
            } finally {
                if (Test-Path -LiteralPath $tmpPath) { Remove-Item -LiteralPath $tmpPath -Force }
            }

            # Readback verification.
            $check = [IO.File]::ReadAllLines($recPath)
            if ($check.Count -ne 17 -or $check[1] -cne ('account=' + $stem) -or
                $check[4] -cne 'start=50565.08' -or $check[5] -cne 'floor=-2000' -or
                $check[6] -cne 'status=' -or $check[14] -cne 'recoveryRequired=0' -or
                $check[15] -cne 'pendingSignal=' -or $check[16] -cne 'pendingDate=') {
                throw 'Post-replace readback mismatch'
            }
            Write-Output ("RECORD REPLACED OK | day={0} | start=50565.08 | floor=-2000 | confirmedProfit={1} | modelProfit={2} | dayPnl={3} | recoveryRequired=0 | backup_sha256={4}" -f $day, $conf, $mod, $dpnl, $hArc.ToLower().Substring(0, 16))
        } finally { $gateFs.Dispose() }
    } finally { $lockFs.Dispose() }
}
```

---

## 6. Manual Switch Resolution (`RECOVERY.md` §6)

### 6.1 Normal B7-PASS Path (`files.manual=0`)
On a normal successful calibration (`morning_summary.txt` = `RESULT: ALL CHECKS PASSED`), **no `.manual` switch was created** (`cal_morning.sh:77`, `cal_fe/tools/state_eval.py:240`, `rehearsal_fe/state_eval.py:217`).
- Confirm `files.manual=0`, `stem.manual=False`, `files.manual.gate=1`, `stem.manual.gate=True`, `files.lock=1`, `stem.lock=True` in the fresh post-recovery state read (§7.1).
- Do **not** create a `.manual` switch just to remove it. Proceed directly to §7.

### 6.2 Emergency / Manual-Switch Path (`files.manual=1`)
Only applicable if a `.manual` switch was installed during an emergency calibration handoff (where B7 printed `RESULT: OWNER DECIDES` and the owner completed separate manual §§4–5 reconciliation) or if the owner chose to install `.manual` during recovery:
1. Keep `.manual` in place until **all** positions and orders are flat/terminal, the row is disabled and removed, the replacement `DEMO<digits>.txt` is installed (§5), and an intermediate masked state read passes with `recoveryRequired=0`, empty `pendingSignal`/`pendingDate`, `status=""`, and unchanged log/heartbeat (`verify_record_recovery.py verify --allow-manual-present ...`).
2. Record the exact release proof `<log lines>:<log sha256>` from the accepted stopped state read (`A10 release argument` printed by `state_eval.py stopped`).
3. **Never delete `.manual` in Explorer or without the release guard.** Follow `impl_vpskit/docs/RECOVERY.md:341` (holding **both** existing `.lock` and `.manual.gate` exclusively across the 20-second stationary heartbeat & unchanged-log check, removing **only** `.manual`, preserving `.lock` and `.manual.gate`):
   - **Preferred (matches live-kit dual-handle guard in `impl_vpskit/docs/RECOVERY.md:341`):** Owner runs a local PowerShell release holding both `$stem.lock` and `$stem.manual.gate` with `FileShare.None`, verifying `recoveryRequired=0`, `status != RECOVERY`, empty pending fields, exact log count + SHA-256 + final `watchdog stopped`, sleeping 20 seconds, re-verifying heartbeat `LastWriteTimeUtc` and log SHA-256 unchanged, and removing **only** `$stem.manual`.
   - **Alternative (only on owner's express request, using the approved DEMO wrapper after verifying the replaced record is already clean):**
     ```bash
     bash "$H/box_ps.sh" "$H/manual_release.ps1" 90 "$REL" > "$REC_DIR/release_$(TZ=America/Chicago date +%H%M%S).txt"
     ```
     Require `removed: DEMO.manual while holding the instance lock | ... | gate kept: True | lock kept: True`. Note that `rehearsal_fe/manual_release.ps1:19–21` checks `.manual.gate` exists and holds `.lock` exclusively, whereas `impl_vpskit/docs/RECOVERY.md:341` holds both `.lock` and `.manual.gate` exclusively — see Open Question Q7.
4. After release, run a **fresh** masked state read (§7.1) and verify `files.manual=0` (§7.3 without `--allow-manual-present`).

---

## 7. Verification Before Sunday's Ordinary Setup & Enable

Run every check below **outside guard windows** (`bash /mnt/data/orderflox-research/box/guard.sh` must exit `1`). Never reuse a pre-replacement state read.

On the normal 17–18 Dec DEMO route, `record_swap_fe.sh` executes §§7.1–7.5 automatically and writes the real receipts into its private directory **`REC_DIR="$B/impl_recswap/recswap/receipt-<id>"`**:
- `$REC_DIR/expected_replacement.json`
- `$REC_DIR/m4_rows.txt` (fresh pre-write grid scan; original M4 receipts remain at `$R/cal_m4_remove_*`)
- `$REC_DIR/pre_tf.txt` (fresh pre-write complete account view)
- `$REC_DIR/pre_sr.txt` (fresh pre-write state read)
- `$REC_DIR/post_sr.txt` (fresh post-write state read)
- `$REC_DIR/post_tf.txt` (fresh post-write complete account view)
- `$REC_DIR/post_rows.txt` (fresh post-write grid scan)

Record the successful `impl_recswap/recswap/receipt-<id>/` directory path as `REC_DIR` for any follow-up verification before Sunday setup (preserving `$R` strictly untouched).

### 7.1 Fresh Masked State Read (`box_ps.sh` + `state_read.ps1`)
(`record_swap_fe.sh` saves this as `$REC_DIR/post_sr.txt`; for a later pre-Sunday re-check, write to a new private file inside `$REC_DIR` without overwriting `post_sr.txt` or anything in `$R`.)
```bash
bash /mnt/data/orderflox-research/box/guard.sh && { echo "GUARD ACTIVE - STOP"; exit 7; }
POST_SR="$REC_DIR/post_sr.txt"   # or a fresh timestamped file in $REC_DIR on re-check
bash "$H/box_ps.sh" "$H/state_read.ps1" 90 "" > "$POST_SR"
echo "exit=$?"
```
Require `exit=0`. Never print raw `log:` lines from `$POST_SR` into reports or chat.

### 7.2 Complete Run-Shutdown Check (`rehearsal_fe/runs_check.py`)
```bash
python3 -I "$H/runs_check.py" "$POST_SR"
```
Require exit `0` and `ALL RUNS STOPPED (<N> runs)` (normally `3 runs`: R1, R2, R3).

### 7.3 Offline Replacement & Evidence Check (`bot/impl_recrec/verify_record_recovery.py`)
```bash
python3 -I "$RR/verify_record_recovery.py" verify \
  --expected "$REC_DIR/expected_replacement.json" \
  --post-sr "$REC_DIR/post_sr.txt" \
  --post-tf "$REC_DIR/post_tf.txt" \
  --post-rows "$REC_DIR/post_rows.txt"
```
(When re-checking before Sunday setup after time has elapsed, pass the fresh `$POST_SR`, `$POST_TF`, and `$POST_ROWS` against the accepted `$REC_DIR/expected_replacement.json`.)
Require exit `0` and **`VERDICT RECORD_RECOVERY: PASS`**, which proves:
- Fresh box timestamps `>= 7 s` apart and strictly newer than B7's `morning_sr_*_final.txt`.
- Exact 5-file inventory on the same stem (`records=1`, `files.txt.heartbeat=1`, `files.log=1`, `files.lock=1`, `files.manual.gate=1`, `files.manual=0`).
- Exact 17-line format-9 record: `format=9`, `account` matches stem (`recmeta.accountMatchesStem=True`, `recmeta.accountLines=1`), `mode=evaluation`, `FundedVersion=10`, `start=50565.08`, `floor=-2000`, `status=`, all four dates `2026-12-18`, `recoveryRequired=0`, `pendingSignal=`, `pendingDate=`, and `confirmedProfit`, `modelProfit`, `dayPnl` matching B7/B8 exact decimal arithmetic with `start + confirmedProfit == final_cash`.
- Byte-identical `.log` (`log.count` and `log.sha256` unchanged from B7, `log.terminated=True`, `ALL RUNS STOPPED`, ending in R3's marked stop line).
- Unchanged frozen `.txt.heartbeat` (`hb1 == hb2`, identical to B7's stopped heartbeat for `R3`).
- Matching fresh flat account view (`--post-tf`) and M4/pre-setup row check (`--post-rows`: 270 rows, 0 FastEval50K rows, `enabled accounts: []`).

### 7.4 Exact Behavior of `rehearsal_fe/state_eval.py` / `cal_fe/tools/state_eval.py` on `$POST_SR`
Neither `rehearsal_fe/state_eval.py` nor `cal_fe/tools/state_eval.py` has a dedicated "post-replacement stopped" stage:
- `state_eval.py stopped` with `--expect-recovery True --route r3` hardcodes (`cal_fe/tools/state_eval.py:258–262`; `rehearsal_fe/state_eval.py:235–239`) that the record **still** holds `status=RECOVERY`, `recoveryRequired=1`, `pendingSignal=<sig>`, `pendingDate=2026-12-18`, and pre-trade `confirmedProfit=modelProfit=dayPnl=0`.
- Once the owner installs the cleaned replacement record, running:
  ```bash
  python3 -I "$CH/state_eval.py" stopped "$POST_SR" --day 2026-12-18 --run "$R3" --expect-recovery True --route r3
  ```
  **must exit `3` (`STOPPED, RECOVERY UNRESOLVED`)** — **NEVER exit `1`** (`FAIL` on any `core` authority/log/heartbeat check!) — and the **only** `FAIL` lines permitted in its output are the exact 2–4 pre-replacement record assertions:
  1. `FAIL record holds the same marked signal for 2026-12-18` (because `status=""`, `recoveryRequired=0`, pending fields empty), and
  2. `FAIL pre-trade confirmedProfit unchanged (0)`, `FAIL pre-trade modelProfit unchanged (0)`, `FAIL pre-trade dayPnl unchanged (0)` (for each of those three that is non-zero).
  - Every other check — `core` file inventory, `recmeta.lines=17`, `format=9`, `mode=evaluation`, `FundedVersion=10`, `start=50565.08`, `floor=-2000`, all 4 dates `2026-12-18`, full log grammar, connection history, frozen heartbeat chronology, and R3 stop line — **must print `PASS`**.
  - (Use `$CH/state_eval.py` rather than `$H/state_eval.py` if R3 logged the expected R139 E2 60-second overnight cash-confirmation timeout fault.)

### 7.5 Fresh Complete Account View & Row Absence Check Before Sunday Setup
Before starting `ord_fe/row_setup.sh` on Sunday 20 Dec (with NinjaTrader open and Simulation connected, outside guard windows), if time has elapsed since `record_swap_fe.sh` captured `$REC_DIR/post_tf.txt` and `$REC_DIR/post_rows.txt`, take a fresh view and row check into private files under `$REC_DIR` (never under `$R`):
```bash
POST_TF="$REC_DIR/pre_sun_tf_$(TZ=America/Chicago date +%H%M%S).txt"
timeout 330 bash /mnt/data/orderflox-research/box/a7/job.sh "$H/tabs_full.py" 300 2>&1 \
  | tr -d '\r' | python3 -I /mnt/data/orderflox-research/playback/mask.py \
  | sed -E 's/DEMO[0-9]+/DEMO/g' > "$POST_TF"
```
Require `RESULT: COMPLETE`, `[exit 0]`, `non-terminal 0 | DEMO positions 0 | DEMO executions 7 | cash <C_final>`, and re-run §7.3 passing `--expected "$REC_DIR/expected_replacement.json"`, `--post-sr`, `--post-tf "$POST_TF"`, and `--post-rows` (re-checking `fp_5_remove_old_check.py` if time elapsed since `$REC_DIR/post_rows.txt`).

### 7.6 Matching `ord_fe` Pre-Setup and Sunday `START` Checks (`bot/ord_fe/RUNBOOK_ord_fe.md`)
Before Sunday `~16:45 CT` ordinary setup (`ord_fe/row_setup.sh` + `schedule.sh` + `17:02 CT` `enable_row.sh`):
1. Confirm `VERDICT RECORD_RECOVERY: PASS` (§7.3) with `files.manual=0`.
2. Confirm `RT`, `ENTRY`, `COST` from B8's `RESULT: FEE MODEL VERIFIED` (`RUNBOOK_ord_fe.md:8`), `MVID` from `$B/install_fe/10_loaded_mvid.txt` (resolved per Q1/Q2), and the 7-day calendar starting `2026-12-19` (`19`, `20`, `25` closed; `21` first open date; verify `2026-12-24` early close — `I157` §1.4).
3. On Sunday `17:02 CT` (trading date **`2026-12-21`**), `ord_fe/enable_row.sh "$R_ORD" "$MVID"` automatically runs `ord_fe/demo_reconcile2.py` + `ord_fe/state_eval.py` (`MODE=START`) after enabling the row:
   - `FastEval50K v44` loads the `2026-12-18` replacement record, verifies `Math.Abs((cash - 50565.08) - confirmedProfit) <= 0.005`, runs `BeginDay(2026-12-21, real)` (advancing `floor` to `max(-2000, min(confirmedProfit - 2000, 100))`, setting `modelProfit = confirmedProfit`, `dayPnl = 0`, and all 4 dates to `2026-12-21`), and logs `session 2026-12-21, ... status trading`.
   - `ord_fe/state_eval.py` verifies the 5-file inventory (`files.manual=0`), all 17 keys (`recoveryRequired=0`, `status=""`, `lastEod=2026-12-21`, `start=50565.08`), all prior runs stopped, clean `v44` + `MVID` startup (`recovery required=False `), advancing heartbeats (`completed=True, held=False, manualHold=False, stateOk=True, validated=True, recoveryRequired=False`), `len(prior_ex) == 7 > 5`, zero `2026-12-21` orders/fills, and `session 2026-12-21` balances matching `NEXT_SESSION_PREVIEW` from §4.4!
   - Require `ROW ON DEMO, running state verified` (`RUNBOOK_ord_fe.md:28`), then save a full masked startup state read as `$R_ORD/startup.state` for Monday D1 P3 (`I157` §2.2).

---

## 8. STOP & Abort Conditions
Stop immediately, preserve all files, leave the strategy disabled/uninstalled, and refer to the owner if **any** of the following occurs:
- B7 `morning_summary.txt` is missing or ends in anything other than `RESULT: ALL CHECKS PASSED`.
- B8 `R149_cal_evidence.md` is missing, inconclusive, or ends in `RESULT: NOT VERIFIED`.
- `verify_record_recovery.py plan` fails any check or predicts a non-empty `status` (`PASSED`, `FAILED`, `REPLACE`) before or after `2026-12-21` rollover.
- Owner local PowerShell replacement fails lock/gate acquisition, archive hash check, or post-replace readback (check `FastEval50K\` and `FastEval50K_archive\` privately; never retry blindly or overwrite an existing backup).
- `verify_record_recovery.py verify` fails any check, `runs_check.py` fails, `$CH/state_eval.py stopped` exits `1` (core failure) or shows any unexpected `FAIL` line, or `tabs_full.py` shows any open position, working order, changed execution/order count, or cash disagreement.

---

## 9. Open Points & Resolved 17–18 Dec DEMO Decisions (Historical Record)

*(Note: Q1–Q5 and Q8 below are **RESOLVED** for the 17–18 Dec DEMO calibration by Owner Decisions 20–21 and the deployed `impl_recswap` / `session_off` tools; they remain documented here for auditability and for live/VPS or emergency reference.)*

| # | Open Point / Document Gap | Question for the Owner | Resolution (17–18 Dec DEMO) / Safest Default |
|---|---|---|---|
| **Q1** | **Close NinjaTrader vs. keep open on `a7-max`:** `impl_vpskit/docs/RECOVERY.md:303, 313, 321, 337` requires closing NinjaTrader before replacing any durable record, whereas `review_live41/RECOVERY.md:297`, `drills/RUNBOOK_drills_fe.md:153`, and `impl_archive/archive/RUNBOOK_archive.md:10` keep NinjaTrader open on `a7-max` (holding `.lock` exclusively) because forward/paper tests and Thursday's loaded MVID live in that same NinjaTrader process. | Resolved by Decision 20 (16 Dec ~21:00). | **RESOLVED — Path B (`"Keep NT open, locks held (Recommended)"`)** on `a7-max` DEMO; hold both `.lock` and `.manual.gate` exclusively via `record_swap_fe.sh`. Live/VPS retains Path A (NT closed). |
| **Q2** | **Loaded `ModuleVersionId` across an NT process restart:** `install_fe.sh:264–268` documents NinjaTrader `8.1.9.1` in-memory compilation (`10_loaded_mvid.txt` != `05_mvid.txt`) and `INSTALL_LIVE.md:96` scopes loaded MVID stability to *"before a recompile/restart"*. No document confirms whether closing and restarting NT without recompiling preserves `install_fe/10_loaded_mvid.txt`. | Avoided by Path B (Decision 20) for 17–18 Dec DEMO. | Avoided while NT stays open under Path B (`install_fe/10_loaded_mvid.txt` stays valid). If NT is ever restarted, treat loaded MVID as potentially changed until verified. |
| **Q3** | **Exact execution time in Thu night – Sun 16:45 CT window:** `PLAN_1217_thursday.md:36` suggests *"The Friday break"*, while markets close Fri `16:00` – Sun `17:00 CT` and Saturday `09:55–10:20 CT` is guarded for paper reload. | Resolved by Decision 20 (`"i wnat you to do everything; i don't care when, whenever you want to do it"`). | **RESOLVED — Session runs after B7/B8/M4 pass**, outside guard windows, before Sunday `~16:45 CT` ordinary setup (Thursday night after M4 or Friday `16:05` / Sat >10:30 / Sun <15:30 CT). |
| **Q4** | **Write method:** Reviewed session swap tool vs. interactive PowerShell. | Resolved by Decision 20 (`impl_recswap/recswap/record_swap_fe.sh` reviewed by R157). | **RESOLVED — Reviewed session wrapper `bash recswap/record_swap_fe.sh cal_recovery_20261218`** for 17–18 Dec DEMO; §5.2 local PowerShell block retained for emergency / live-VPS owner reference only. |
| **Q5** | **Backup archive location for the replaced marked `.txt`:** `RECOVERY.md:293` says *"Preserve original files"* and `drills/RUNBOOK_drills_fe.md:160` says *"Preserve the archived original"*, without naming the path; leaving any backup file inside `FastEval50K\` risks colliding with `^DEMO\d*\.` file-set checks (`archive_state_fe.ps1:20`). | Implemented by `record_swap_fe.ps1`. | Archive **outside** `FastEval50K\` in `FastEval50K_archive\cal_recovery_20261218\DEMO<digits>.txt.marked` so `FastEval50K\` retains only the exact 5 canonical files. Sole rename exception: verified guard-interrupted archive (`cal_recovery_20261218_guard1`). |
| **Q6** | **If B8 recommends `CostPerMicro != 2`:** Calibration ran with `CostPerMicro=2` (`RUNBOOK_cal_fe.md:24`), and Monday's drills hardcode `2.00` (`I157` §3.4). | If B8 selects a `CostPerMicro` other than `2.00`, should Sunday's ordinary setup pause for owner review? | Always compute the **calibration replacement record's** `modelProfit` and `dayPnl` using calibration's configured `2.00` (`RECOVERY.md:296`, matching R3's `closed` log line), and **STOP** before Sunday ordinary setup if B8's recommended `CostPerMicro != 2`. |
| **Q7** | **Emergency-branch `.manual` release handle parity (`rehearsal_fe/manual_release.ps1` vs. `impl_vpskit/docs/RECOVERY.md:341`):** `rehearsal_fe/manual_release.ps1` opens `.lock` exclusively and checks `.manual.gate` exists (and does not check `recoveryRequired=0`), whereas `impl_vpskit/docs/RECOVERY.md:341` holds **both** `.lock` and `.manual.gate` exclusively and requires the record reconciled first. | If an emergency `.manual` switch is present (`files.manual=1`), do you prefer releasing it locally holding both `.lock` and `.manual.gate` exclusively (§6.2 preferred) or via `box_ps.sh manual_release.ps1` after verifying the replaced record? | Default to **holding both `.lock` and `.manual.gate` exclusively** locally after verifying `recoveryRequired=0` and empty pending fields, and never release via any method without explicit owner direction. |
| **Q8** | **Real receipt locations & readiness check impact:** `impl_readiness/checks/receipts.py:105, 135` requires `$R` (`cal_fe/run_20261217/`) to contain only the **pre-recovery** `morning_sr_*_final.txt` with `status=RECOVERY`. | Real producer locations documented (I168 §10.2). | M4 writes **`$R/cal_m4_remove_*`** (`cal_m4_remove_check.txt`, `cal_m4_remove_remove.txt`, etc.); swap writes **`bot/impl_recswap/recswap/receipt-*/`** (`expected_replacement.json`, `m4_rows.txt`, `pre_tf.txt`, `pre_sr.txt`, `post_sr.txt`, `post_tf.txt`, `post_rows.txt`). Leave `$R`'s B7/B8 evidence strictly immutable. |
| **Q9** | **Stale MVID instruction in `NOTES/PLAN_1217_thursday.md:38–41`:** Lines 33–36 defer Friday's FF install to Wed 23 Dec, while lines 38–41 still tell Sunday to use `install_ff/10_loaded_mvid.txt` ("never Thursday's id"). | Confirm Sunday uses Thursday's `install_fe/10_loaded_mvid.txt` (subject to Q1/Q2) and update the stale lines in `PLAN_1217_thursday.md`? | Use Thursday's `install_fe/10_loaded_mvid.txt` (since no Friday FF compile runs) and never point Sunday at a non-existent/stale `install_ff` seed. |
| **Q10** | **Non-normal calibration outcome (`RESULT: OWNER DECIDES`, missed entry, zero-fill cancel, or emergency intervention):** `cal_morning.sh` withholds `ALL CHECKS PASSED` and `chain_b8.sh` withholds B8. | Should any non-normal calibration automatically halt progression to Sunday ordinary setup? | **Yes — hard STOP.** Retain the marked record and any `.manual` switch, perform separate manual stopped reconciliation under `RECOVERY.md §§4–5`, and do not proceed to `ord_fe` without verified fees (`RUNBOOK_ord_fe.md:8`). |

---

## 10. Offline Tool & Synthetic Verification (This Folder Only)

- Offline checker: [verify_record_recovery.py](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_recrec/verify_record_recovery.py) (`plan`, `verify`, `verify-file`; Python 3 stdlib only, exact `Decimal` arithmetic, masked output only).
- Offline synthetic test suite: [test_verify_record_recovery.py](file:///mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_recrec/test_verify_record_recovery.py).
- Run offline:
  ```bash
  python3 -IB /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_recrec/test_verify_record_recovery.py -v
  ```
