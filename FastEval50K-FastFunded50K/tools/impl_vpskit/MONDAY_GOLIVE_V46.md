# Monday 21 Dec 2026 — FastEval50K v46 Go-Live Runbook (Chicago VPS + LucidPro $50K)

**Build:** `FastEval50K v46` (eval) + `FastFunded50K v7` (staged for later funded)  
**Bundle path:** `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/impl_vpskit/vps_bundle_v46/`  
**All times:** US Central (`America/Chicago`).  
**Standing rules:** Owner types all credentials, makes all purchases, and enables/disables live rows. Agents remain strictly read-only over restricted SSH (`livewatch_ro`), pay for nothing, and never see account names or credentials.

---

## Verified Hashes (`vps_bundle_v46`)

| File | Build | Exact SHA-256 |
|---|---|---|
| `FastEval50K.cs` | **v46** | `5b1eeadf99b771da44828f0d9e945f31c9588bd2c77bdc9becd233f556282a6c` |
| `later_funded/FastFunded50K.cs` | **v7** | `86acbce5f91cd02e378b7a3e63e9a51ae24f9e2ebe20a55caaa89fec76f1f4ff` |
| `SHA256SUMS` (pre-C10 base) | — | `eab50a3e38d1c69bb6c62a549825cc73289cec11fdd3917dbed403f4926edccf` |

*(After you report `yes`/`no` on the C10 account-prefix question below, the session runs `apply_c10_v46.sh` once and gives you the final post-C10 `SHA256SUMS` hash to verify before copying `vps_bundle_v46/` to the VPS.)*

### What `v46` / `v7` Upgraded Over `v45` / `v6`
1. **Stage-2 Exit-Blocking Bug Fixed:** Bounded entry-side fee debits (including pre-fill and Tradovate's 4-item cash-only bursts within 2000 ms, plus stale `Account.Get` cache protection) no longer block `TrySubmitExit` when `VerifiedRoundTurn = -1`. Late exit commissions (> 2000 ms), credits, bounces, and over-cap drops still latch `closeHint` immediately to prevent reversing an unreported bracket fill, and post-close `HOLD: commission unverified` remains intact.
2. **Overnight Strategy 6 Disabled by Default (`EnableNight = False`):** Runs daytime `VORB` (`08:45–10:30 CT`, flat `11:15 CT`) + `VBreak2` (`11:30–14:15 CT`, flat `14:30 CT`) only — cutting eval cost/pass by 13–16% (`$409 → $355`), eliminating overnight exposure, and making Monday `08:45 CT` the first trading slot.
3. **`AbandonBelowRoom = 300` Default (was `1000`):** Stops throwing away viable evaluations with `$300–$999` room remaining.
4. **`SafetyFlat = 15:05 CT` (was `15:30 CT`):** 40-minute buffer before Lucid's `15:45 CT` cutoff (and compatible with `15:10 CT` firms).
5. **`VBreak2` Shortened-Session Guard:** Suppresses `VBreak2` entries automatically on CME early-close sessions (matching `VORB`).
6. **`FastFunded50K v7` 20%-Room-Risk Cap:** Caps forced 1-micro sizing (`fMin1`) so a single micro is never entered if its stop exceeds 20% of remaining room.

---

## Phase A — Purchase & VPS Setup (Saturday 19 Dec / Sunday 20 Dec Morning)

Follow **Steps 1–14** of [SATURDAY_RUN.md](SATURDAY_RUN.md) with these exact essentials:
1. **Purchase 1× LucidPro `$50K` Evaluation:**
   - **Daily Loss Limit (DLL): `OFF`** *(mandatory — cannot be changed after checkout)*
   - **Platform / Feed: `TDV/NT` (CQG — Tradovate / NinjaTrader)** *(never Rithmic)*
   - One-time fee, no monthly add-ons, save checkout + funded agreements privately offline.
2. **Provision Lean Month-to-Month Chicago Windows VPS (`~$30–$50/mo`, `4 vCPU / 8 GB RAM`):**
   - Set Windows time zone to **`Central Standard Time`** + verify NTP sync (`w32tm /query /status`) **BEFORE** installing NinjaTrader.
   - Install **PowerShell 7 (`pwsh`)** (`pwsh --version` → `7.x`).
   - Disable Windows Update auto-reboots during Sun `17:00` – Fri `16:00 CT` and disable idle sleep/logoff on RDP disconnect.
3. **Install NinjaTrader Desktop `8.1.9.1`:**
   - Configure `Tools > Settings` **before loading bars**: Time zone = **US Central**, Merge policy = **`MergeBackAdjusted`**, On connection loss = **`Recalculate`**, Order Confirmation = **`ON`** (`"Don't show again"` unchecked). Restart NinjaTrader.
   - **Maintenance-break `Strategies` settings audit (`SPD-086`, Mon Dec 28 `16:00–16:50 CT` break, strategy disabled & verified flat):** Record actual observed values on `chi1` (separating requirements from observed demo/host values; no setting changes without demo authorization): `On connection loss` (expected `Recalculate`), `Disconnect delay` (expected `10 s`), `Restart attempts` and retry interval (observed `4` within `5 min` on demo), `Cancel entry orders when a strategy is disabled` (record observed), and `Cancel exit orders when a strategy is disabled` (expected `OFF`).
   - **Broker or server outage during an open trade:** Follow `docs/RECOVERY.md` §4 (*Broker or server outage during an open trade*) — immediately verify live exposure, protection, and working orders on Tradovate web, treat 60 seconds without recovery as an escalation checkpoint (establishing exclusive authority before any residual close and respecting Tradovate's account-wide `Exit All Positions & Cancel All` scope), confirm `0` position and `0` working orders plus stopped reconciliation before restarting, and check for zero leftover working orders after any self-recovered drop.
   - Sign into **Tradovate web first**, complete CME subscriber agreements, locate out-of-band `Cancel All` / `Flatten`.
   - Connect **ONLY** the Lucid/Tradovate account in NinjaTrader (`0` rows, `0` test orders, never connect plain-numeric or `Sim101`).
   - Open temporary `MNQ 03-27` 1-min chart (`Days = 300`, `<Use instrument settings>`, `Break at EOD = True`), confirm ~300 days loaded and `CME US Index Futures ETH`, then close the chart.
4. **Private C10 Check (STOP BEFORE TRANSFERRING BUNDLE):**
   - Check privately whether your Lucid account name is plain digits (STOP if so) and whether it starts with `DEMO` or `Sim` (case-insensitive).
   - Tell the session **ONLY `yes` or `no`** (never share the account name). The session applies C10 to `vps_bundle_v46/` and gives you the final `SHA256SUMS` hash.

---

## Phase B — Bundle Transfer, Restricted SSH & Compile (Saturday / Sunday Before `17:00 CT`)

5. **Transfer & Verify `vps_bundle_v46/`:**
   - Verify `SHA256SUMS` hash on Linux and on the VPS (`Get-FileHash` matches all 9 entries).
   - Copy `verify_live_install.ps1`, `live_state_read.ps1`, `ssh_dispatch.ps1` → **`C:\ats-live\`** (`livewatch_ro` Read & Execute ONLY).
   - Copy `manual_on_live.ps1`, `manual_release_live.ps1`, `HANDOFF_LIVE.md` → **`C:\ats-owner-tools\`** (NO access for `livewatch_ro`).
   - Keep `later_funded\FastFunded50K.cs` staged **OUTSIDE** `Documents\NinjaTrader 8\`.
6. **Configure Restricted Read-Only OpenSSH (`livewatch_ro`) & Local `live.env`:**
   - Follow Steps 17–19 of [SATURDAY_RUN.md](SATURDAY_RUN.md), copying the pre-filled **`v46`** template `bot/impl_livewatch/live_watch/live.env.v46.example` to `~/.config/live_watch/live.env` (`chmod 600`), and using the **`v46`** pins in `sshd_config`:
     ```text
     ForceCommand powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "C:\ats-live\ssh_dispatch.ps1" -NinjaTraderDir "C:\Users\<trading_user>\Documents\NinjaTrader 8" -VerifyScript "C:\ats-live\verify_live_install.ps1" -StateScript "C:\ats-live\live_state_read.ps1" -VerifyBot "FastEval50K" -VerifyBuild "v46" -VerifySha256 "5b1eeadf99b771da44828f0d9e945f31c9588bd2c77bdc9becd233f556282a6c"
     ```
   - Authorize the session to run the **Step 20 SSH Control Test** (positive `verify`/`state` + negative `whoami`/`sftp`/forwarding refusals).
7. **Install & Compile `FastEval50K.cs` (`v46`) While Markets Are Closed (`0` Rows):**
   - Copy `FastEval50K.cs` (`5b1eeadf99b771da44828f0d9e945f31c9588bd2c77bdc9becd233f556282a6c`) to `Documents\NinjaTrader 8\bin\Custom\Strategies\FastEval50K.cs`.
   - Open `New > NinjaScript Editor`, press **`F5`** (Compile) — require **0 errors, 0 warnings** — and wait **60 seconds**.
   - Run local verification in **Windows PowerShell 5.1 (`powershell.exe`)**:
     ```powershell
     powershell.exe -NoProfile -ExecutionPolicy Bypass -File C:\ats-live\verify_live_install.ps1 `
       -Bot FastEval50K -Build v46 -ExpectedSha256 5b1eeadf99b771da44828f0d9e945f31c9588bd2c77bdc9becd233f556282a6c
     ```
   - Require `RESULT: PASS` (exit `0`). Record `dll_sha256` and `dll_file_mvid`. Have the session confirm remote SSH `verify` returns `RESULT: PASS`.
   - Take your baseline stopped-NT VPS disk snapshot + encrypted local off-VPS backup of Lucid agreements.

---

## Phase C — Sunday Evening Quote & Stage 1 Check (Sun 20 Dec After `17:00 CT`)

8. **Verify Live Quotes (`17:00+ CT`):** Reopen NinjaTrader, connect ONLY Lucid, verify `MNQ 03-27` bid/ask/last ticking and `$50,000.00` flat with `0` rows.
9. **Configure the Single `FastEval50K` Row (Disabled First):**
   - **Data Series / Platform:** `MNQ 03-27`, `Minute` / `1` / `Last`, `<Use instrument settings>`, `Break at EOD = True`, `Days = 300`, Account = exact LucidPro eval account, `Calculate = On bar close`, `Start behavior = Wait until flat`, `Realtime error handling = StopCancelClose`, `Time in force = GTC`, `Exit on session close = True / 30 s`, `Stop & target submission = Per entry execution`, `Order quantity = Strategy`, `Entries per direction = 1`, `Entry handling = Unique entries`, `Bars required to trade = 20`, `Max lookback = TwoHundredFiftySix`, `Fill limit on touch = False`, `Include commission = False`, `Slippage = 0`.
   - **Strategy Properties (Stage 1 — Zero Order Authority):**
     - `BacktestChain = False`, `AccountStartBalance = 50000`, `FloorOverride = 0`, **`ProfitTarget = 3025`**, `TrailingDrawdown = 2000`, `FloorLock = 100`, **`AbandonBelowRoom = 300`**, `DeadRoom = 60`, `NewAccountDelayMinutes = 30`, `Funded = False`, `FundedVersion = 10`
     - **`MaxMicros = 1`**, `CostPerMicro = 2.0`, `ShareNight = 0.20`, `ShareOpen = 0.30`, `ShareMidday = 0.20`, **`EnableNight = False`**
     - `DrillTimes = ""`, `DrillSide = 0`, `DrillAccount = ""`, **`DrillOnly = True`**
     - **`VerifiedRoundTurn = -1`**, **`CashOnlyEntryPerMicro = -1`**
10. **Run Stage 1 Observation (15–20 s):**
    - Enable the row (click `OK` on Order Confirmation), wait 20 seconds, verify in NinjaScript Output:
      - `FastEval50K v46, module <loaded_guid>, Calculate=OnBarClose`
      - `cash sessions 120, ranges >= 20, MaxMicros 1`, `fees per micro=unknown`
      - Clean `startup`, `session 2026-12-21`, `watchdog started`, two advancing heartbeats, zero HOLDs, zero orders.
    - Grant `livewatch_ro` Read-Only NTFS permission on `Documents\NinjaTrader 8\FastEval50K\`.
    - Have the session run SSH `state FastEval50K` and pin `LIVE_EXPECTED_BUILD=v46`, `LIVE_EXPECTED_SOURCE_SHA256=5b1eeadf99b771da44828f0d9e945f31c9588bd2c77bdc9becd233f556282a6c`, `LIVE_EXPECTED_DLL_SHA256`, `LIVE_EXPECTED_MVID`, `LIVE_EXPECTED_START_BALANCE=50000`, `LIVE_EXPECTED_MAX_MICROS=1`, `LIVE_EXPECTED_VERIFIED_FEE=-1`, and `LIVE_STAGE2_REOPEN_CT=2026-12-20T17:00` in `~/.config/live_watch/live.env`.
    - Disable Stage 1 row and confirm clean `watchdog stopped` + stationary heartbeat.

---

## Weekday morning checklist for Fleet

1. **Mon–Fri, 08:00–08:25 CT**. Leave NT8 running between ordinary sessions with `EnableNight=False`. Check that Windows UpdateOrchestrator shows `Reboot_AC` as **Disabled**. Confirm `connection confirmed` and zero `HOLD` events for each active alias. This routine retires SPD-092. Keep the shortened-session shutdown and stopped maintenance procedures in force.
2. **Before enabling trading on Jan 4 (SPD-091)**, preserve all prior Fleet evidence, including saved cursors. While flat and stopped, [reconcile each account and its saved Fleet history (line 114)](../impl_fleet/README.md#L114), accounting for missed closes and any changed `runTag`. For every active alias, verify the strategy build and source SHA-256 pins and confirm `history.tradeDate = "2027-01-04"`. The inclusive `off_until` date silences alerts only. It cannot advance history or clear a failed check.
3. **At 08:31 CT**, verify `FLEET OK morning` before relying on pulse, including on Jan 4. Investigate any missing or failing check directly. A healthy morning check sends no Telegram.

If an outage occurs with actual or possible exposure, **immediately** verify positions, working orders and protection independently on Tradovate web. Follow [RECOVERY §4](docs/RECOVERY.md#broker-or-server-outage-during-an-open-trade). Escalate at 60 seconds without recovery and establish exclusive authority before closing any verified residual position. Never wait for pulse.

## Phase D — Monday 21 Dec Live Launch (Stage 2 → Stage 3)

11. **Stage 2 — First Live Trade (`MaxMicros = 1`, Fee Calibration, Mon 21 Dec before `08:40 CT`):**
    - Confirm `EnableNight = False` (no overnight trade), **`DrillOnly = False`**, **`MaxMicros = 1`**, **`ProfitTarget = 3025`**, **`AbandonBelowRoom = 300`**, **`VerifiedRoundTurn = -1`**, **`CashOnlyEntryPerMicro = -1`**.
    - Enable row before `08:40 CT` (first signal window `VORB 08:45–10:30 CT`, exit `11:15 CT`; backup `VBreak2 11:30–14:15 CT`, exit `14:30 CT`).
    - Supervise Trade #1 with Control Center & Tradovate web/mobile open. After Trade #1 closes, the bot automatically latches `HOLD: commission unverified, reconcile calibration trade and cash manually` (blocking any 2nd trade).
    - Session can run `bash live_watch/live_check.sh evidence FastEval50K` (read-only) to capture `measuredFeePerSideUSD`.
    - Confirm flat & `0` working orders, disable the row, **close NinjaTrader completely**, verify exact per-MNQ round-turn fee (`U1`) and whether commissions post in `Execution.Commission` or cash-only (`U2`), and reconcile `<stem>.txt` cleanly (`docs/RECOVERY.md` §5).
12. **Stage 3 — Full Size (`MaxMicros = 40`, Verified Fees):**
    - Once Stage 2 fees are reconciled and verified `<= $2.90/RT`, update `live.env` (`LIVE_EXPECTED_VERIFIED_FEE=<verified>`, `LIVE_EXPECTED_MAX_MICROS=40`), archive the Stage 2 `live_watch` cache, enable the **4 daytime** `live-watch` systemd timers (`morning`, `open`, `midday`, `close` — no `night` timer needed with `EnableNight=False`), set `MaxMicros = 40`, `VerifiedRoundTurn = <verified>`, and `CashOnlyEntryPerMicro = <verified or -1>` in NT8, and enable!
13. **Holiday Reminder (Verified CME Calendar):**
    - Switch live row **OFF before `17:00 CT` Wed 23 Dec** (Thu 24 Dec early close `12:15 CT`; Fri 25 Dec closed; reopens Sun 27 Dec `17:00 CT`).
    - Switch live row **OFF before `16:00 CT` Thu 31 Dec** (no evening session; Fri 1 Jan closed; reopens Sun 3 Jan `17:00 CT`).

---

## Rapid Risk-Adjusted Deployment of Your `$5,000` Budget
- **Week 1 (Mon Dec 21):** `1× LucidPro $50K` (`~$157`) + lean Chicago VPS (`~$40–$50/mo`). Resolves in ~1.6 trading days; measures real live Tradovate `$/RT` cost immediately.
- **Unlock Step 1 (as soon as live `$/RT <= $2.90` & Account #1 passes / clean funded fills confirmed):** Stagger-add Accounts #2–#3 (`3` trading days apart: 2nd `LucidPro $50K` + 1st `BoxcarPrime $50K`, `~$315` total) on the **same VPS** — dropping hosting cost per account to `~$15/mo`.
- **Unlock Step 2 (as soon as Bank Payout #1 settles):** Deploy the full `$5,000` war chest across **5–8 clean accounts** (`Lucid` + `Boxcar` + ToS-cleared `FundedNext`), retaining `~$2,000–$2,500` liquid as staggered reload ammo, while we build modular `PropCore` + research orthogonal `MGC` (Tradeify `$300K`) in parallel on `a7-max`.
