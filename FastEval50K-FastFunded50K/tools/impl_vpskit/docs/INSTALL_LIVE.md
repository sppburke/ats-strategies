# Installing and Starting a Pinned Build on the Live Host

> **Status:** Reconciled live-kit guide (18 Dec v45 refresh, `R146`, `R155`, `R156` applied; owner decisions through 16 Dec ~19:55 CT applied; untouched upstream copy in `docs/orig/INSTALL_LIVE.md`).
> **Scope:** Manual owner installation, compilation, build verification, strategy-row configuration, empty-schedule observation start, switch-off, and evaluation-end procedure on the separate Chicago-area Windows VPS (`NOTES/FASTEVAL50K_STATE.md:139-143`; owner Q1 decision, 16 Dec 2026 ~11:03; `NOTES/GOLIVE_1216.md` I3, G1–G3, P5, P7).  
> **Why `install_fe` / `install_ff` are NOT run on the live host:** `bot/install_fe/install_fe.sh` and `bot/install_ff/install_ff.sh` hardcode `a7-max`, check `FastPass50K.cs`, and run `DEMO\d+` SQLite / Strategy Analyzer queues (`NOTES/GOLIVE_1216.md` I3; `bot/install_fe/install_fe.sh:9,73-78,285-291`). On the separate live host, the owner installs manually and verifies with `verify_live_install.ps1` (`NOTES/GOLIVE_1216.md` I3:231).  
> **Rules kept in force (`NOTES/FASTEVAL50K_STATE.md:184-196`):** Never use an account whose name is a plain number; owner types all credentials; never print account names, numbers, balances, or raw NinjaTrader log lines; compile during the `16:00–16:50 CT` weekday break (`NOTES/FASTEVAL50K_STATE.md:193`); where files do not establish a fact, write **`unknown`**.

---

## 1. Which Files to Install (Exact Reviewed Sources & SHA-256 Pins)

> **CRITICAL REAL-MONEY GATE (owner 16 Dec ~19:55 decision: `"Drills Mon, live Tue 22 (Recommended)"`):**  
> **NO strategy `.cs` file is installed, compiled, enabled, flat-tested or traded on Saturday 19 Dec 2026.** Even though the VPS setup and LucidPro $50K Evaluation purchase happen on Saturday 19 Dec (`"let's do the VPS on saturday, we can also buy an account then as well"`, 16 Dec ~15:37), live installation and trading wait for:
> - **Monday 21 Dec evening:** D1/D2 drills on `a7-max` + Monday night readiness review.
> - **Tuesday 22 Dec (earliest):** Only with explicit owner install authorization, place and compile v45 during the 16:00–16:50 CT break. During active hours complete Stage 1, clean stop and evidence checks. First live 1-micro trade (Stage 2, `MaxMicros = 1`) **only** after Stage 1 observation passes and the owner gives explicit go.
> - **Tuesday 22–Wednesday 23 Dec:** Multi-micro DEMO session on `a7-max`, **required before Stage 3 full size (`MaxMicros = 40`)**. Require separate approval for full size. The owner switches off before Wednesday 23 Dec 17:00 CT for the shortened session.
> - **Current builds:** **`FastEval50K v45`** (`6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a`, `v45/README_FINAL.md`) for evaluation, and **`FastFunded50K v5`** (`ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376`, `R155: FF5 READY`) later for funded. Earlier builds **`FastEval50K v43`** and **`FastFunded50K v4`** (plus `v41`, `v40`, `v3`) are **superseded** and must never be installed on the live VPS.

### Current Pin Register (18 Dec 2026 — Current Builds vs. Superseded)

| Bot & Build | Bundled File & Reviewed Source | Pinned SHA-256 | Review & Pin Source | Permitted Scope |
|---|---|---|---|---|
| **`FastEval50K v45`** *(current evaluation build)* | `vps_bundle/FastEval50K.cs` (byte-identical to `v45/FastEval50K_v45.cs`) | `6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a` | `v45/README_FINAL.md` (R161 → R162 → final fixes). A placeholder is never a pin. | Live LucidPro $50K Evaluation **only after** Monday 21 Dec drills, readiness review, and explicit owner go (earliest Stage 2 1-micro trade: Tue 22 Dec; multi-micro DEMO Tue 22–Wed 23 before Stage 3 full size). |
| **`FastFunded50K v5`** *(current funded build — later)* | `vps_bundle/later_funded/FastFunded50K.cs` (byte-identical to `bot/review_ff5/FastFunded50K_v5.cs` & `bot/impl_ff5/FastFunded50K.cs`) | `ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376` | `R155: FF5 READY`; `bot/install_ff/pins_ff.env` (`V5`) | Later LucidPro $50K Funded **only after** passing evaluation, funded qualification/approval, and explicit owner go. |
| `FastEval50K v43` *(superseded)* | `bot/impl_v43/FastEval50K.cs` | `f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b` | Superseded. Use the v45 FINAL source above. | **Superseded — do NOT install on live VPS.** |
| `FastFunded50K v4` *(superseded)* | `bot/impl_ff4/FastFunded50K.cs` | `1ffa8c4fccdccfaa95380b8a6bdb6905e99aabd4b258ca1b78c6921a77e64849` | Superseded by `v5` (C4 startup deferral) | **Superseded — do NOT install on live VPS.** |
| `FastEval50K v41` / `v40`, `FastFunded50K v3` *(superseded)* | `bot/impl_v41/`, `bot/impl_v40/`, `bot/impl_ff3/` | `0cee994c...` / `bb0f4b29...` / `d26e1c52...` | Historical DEMO fallbacks | **Superseded — never for real money.** |

In all steps below, use **`v45`** / **`6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a`** for `FastEval50K` (evaluation) and **`v5`** / **`ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376`** later for `FastFunded50K` (funded).

---

## 2. Where to Place the Source File

1. **Prerequisites before touching `bin\Custom\Strategies\`:**
   - Complete `SETUP_HOST.md` Precondition 1 and Steps 1–11 (including Step 10 restricted read-only OpenSSH and Step 11 baseline backup).
   - Confirm **zero enabled strategy rows**, flat positions, and zero working orders (`bot/install_fe/install_fe.sh:35-41`; `NOTES/GOLIVE_1216.md` I1).
   - Perform installs/compiles during the **weekday `16:00–16:50 CT` break** (earliest Tuesday 22 Dec with explicit authorization) (`NOTES/FASTEVAL50K_STATE.md:193`; `bot/install_fe/install_fe.sh:32-33`).
2. **Destination path (`bot/install_fe/install_fe.sh:72,76`; `bot/install_ff/install_ff.sh:78,85`; `NOTES/GOLIVE_1216.md` I3:231):**
   - Evaluation bot (`vps_bundle/FastEval50K.cs`, already named as NinjaTrader requires): `Documents\NinjaTrader 8\bin\Custom\Strategies\FastEval50K.cs`
   - Funded bot (`vps_bundle/later_funded/FastFunded50K.cs`, only when preparing the funded account after passing): `Documents\NinjaTrader 8\bin\Custom\Strategies\FastFunded50K.cs`
3. **Transfer and placement rules:**
   - Transfer method from `quantum` to the Chicago-area Windows VPS is **`unknown`** until the owner chooses a private transfer channel. Verify `sha256sum -c SHA256SUMS` before transfer and `Get-FileHash ... -Algorithm SHA256` on the VPS after transfer.
   - **Never** leave a second copy of `FastEval50K*.cs` (or legacy `FastPass50K.cs`) inside `Documents\NinjaTrader 8\bin\Custom\Strategies\` (`docs/RECOVERY.md` §1; duplicate class files break compilation). If replacing an earlier installed version on the live host, first verify its old SHA-256, move the old `.cs` file to a private archive folder **outside** `Documents\NinjaTrader 8\bin\Custom\`, then copy the new pinned file into `Strategies\`.
   - Place the three read-only SSH agent scripts (`verify_live_install.ps1`, `live_state_read.ps1`, `ssh_dispatch.ps1`) in the standardized admin-writable folder **`C:\ats-live\`** (outside `Documents\NinjaTrader 8\`; `livewatch_ro` gets Read & Execute only). Place the owner-only emergency handoff files (`manual_on_live.ps1`, `manual_release_live.ps1`, `HANDOFF_LIVE.md`) in a **separate** private owner-only folder **`C:\ats-owner-tools\`** (inaccessible to `livewatch_ro`).

---

## 3. Compile in NinjaTrader Desktop

1. Confirm the placed source file matches `<PIN_SHA256>` before compiling (`bot/install_fe/install_fe.sh:82,86`).
2. In NinjaTrader Control Center, open `New > NinjaScript Editor` and press **`F5`** (Compile) (`prop-firm-plan-2026-12-02.md:196`; `NOTES/archive/memory_claude-da2_2026-12-15/ats-ninjatrader-backtests.md:28` notes saved `.cs` edits do not reliably auto-compile without F5).
3. Confirm NinjaScript Editor completes with **0 errors** (and 0 warnings in the bot source; `bot/impl_v42/CHANGES.md:7`). If any compile error occurs, stop — do not enable any strategy.
4. Wait **60 seconds** after compile completes before reading the DLL (`bot/install_fe/install_fe.sh:93`: *"NinjaTrader may write the DLL a second time; let it settle"*; `/mnt/data/orderflox-research/scratch-009b0163-backup/ofx/dll.ps1:3-7`).

---

## 4. Confirm the Compiled DLL and Loaded Build

Confirmation requires **two distinct checks**, because NinjaTrader `8.1.9.1` performs its own in-memory compilation whose **loaded `ModuleVersionId` differs from the on-disk `NinjaTrader.Custom.dll` file's MVID** (`bot/install_fe/install_fe.sh:240-245`; `bot/rehearsal_fe/RUNBOOK_fe.md:15`; `2026-12-14-fast-pass/HANDOVER_1215_evening.md:79-83`).

### 4A. On-Disk Source, DLL Text, and Namespace Checks (Exact `a7-max` Installer Checks)

Run the read-only PowerShell checker on the live host in **Windows PowerShell 5.1 (`powershell.exe`)** so `[System.Reflection.Assembly]::ReflectionOnlyLoad` reports the real on-disk `dll_file_mvid` (see `OPEN_FOR_SESSION.md` C5):

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File C:\ats-live\verify_live_install.ps1 `
  -Bot FastEval50K -Build v45 -ExpectedSha256 6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a
```

*(For funded later, pass `-Bot FastFunded50K -Build v5 -ExpectedSha256 ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376`. Over restricted read-only SSH per 16 Dec ~18:20 `"Slot + morning checks (Recommended)"`, `ssh_dispatch.ps1` accepts exact `verify`, `state FastEval50K [offset]`, and `state FastFunded50K [offset]`; for installation verification, request `verify`, and the owner-controlled `sshd_config` wrapper supplies `-Bot`, `-Build`, `-ExpectedSha256`, and `-NinjaTraderDir`.)*

Verify every check passes (`RESULT: PASS`, exit code `0`):
- **`source_exists: yes`** and **`source_sha256_match: yes`** (`source_sha256` equals `<PIN_SHA256>`, matching `bot/install_fe/install_fe.sh:82,86`).
- **`legacy_fastpass_source_present: no`** and **`matching_bot_source_count: 1`** (isolation check; `bot/impl_v41/RECOVERY.md:15`).
- **`dll_exists: yes`** and **`dll_newer_than_source: yes`** (`Documents\NinjaTrader 8\bin\Custom\NinjaTrader.Custom.dll` was rewritten after source placement; `bot/install_fe/install_fe.sh:92,100`; `2026-12-08-per-future/LOG.md:339`).
- **DLL build text (`dll_has_build_text: yes`):** UTF-16LE scan at offsets 0 and 1 of `NinjaTrader.Custom.dll` contains the exact literal (`bot/install_fe/install_fe.sh:97-101,106`; `bot/install_ff/install_ff.sh:108-112,117`):
  - Eval: `FastEval50K <BUILD>, module `
  - Funded: `FastFunded50K <BUILD>, module `
- **DLL namespace (`dll_has_namespace: yes`):** UTF-8 scan of `NinjaTrader.Custom.dll` contains (`bot/install_fe/install_fe.sh:102,107`; `bot/install_ff/install_ff.sh:113,118`):
  - Eval: `NinjaTrader.NinjaScript.Strategies.FastEval`
  - Funded: `NinjaTrader.NinjaScript.Strategies.FastFunded`
- Record `dll_sha256` and `dll_file_mvid` (on-disk reflection-only MVID, matching `bot/install_1216/mvid.ps1:4-7`) in private install notes, and confirm `dll_newer_than_source: yes`, `dll_matching_bot_build_texts_count: 1`, and `dll_has_legacy_fastpass_namespace: no`. Use the VPS’s own verified identities throughout. Never import the test machine’s DLL hash or MVID.
- **State folder check:** Before first enable on a brand-new host, `state_folder_exists: no` is expected (`PreparePaths()` creates `Documents\NinjaTrader 8\FastEval50K` on first live startup, `vps_bundle/FastEval50K.cs:4592-4600`). On a fresh account after prior use or upgrade, confirm `state_plain_numeric_stem_present: no` and the selected C10 flags (case 1 both `state_demo_stem_present: no` and `state_sim_stem_present: no`, case 2 `state_local_stem_present: no`), and verify no stale files from an older/reset account remain (`NOTES/GOLIVE_1216.md` P7).
- Confirm `FastEval50K` (or `FastFunded50K`) appears in NinjaTrader's strategy picker (`Control Center > Strategies > New Strategy`, `bot/install_fe/install_fe.sh:169`; `bot/rehearsal_fe/fp_1_configure_v18.py:148-162`).

### 4B. Loaded Build Line Check (At First Enable — Section 6 Below)

- Open `New > NinjaScript Output` and clear it before enabling (`bot/install_fe/install_fe.sh:205-208`).
- When the strategy loads (`State.DataLoaded`), NinjaScript Output must print **exactly one** build line (`bot/impl_v41/FastEval50K.cs:1232-1234`; `bot/impl_v42/FastEval50K.cs:1810-1812`; `bot/impl_ff3/FastFunded50K.cs:1231-1233`; `bot/install_fe/check_meta.py:53-54`):
  ```text
  FastEval50K <BUILD>, module <loaded_guid>, Calculate=OnBarClose
  ```
  *(Or `FastFunded50K <BUILD>, module <loaded_guid>, Calculate=OnBarClose` for funded.)*
- Immediately before the `startup` line in `<stem>.log` (and echoed with timestamp to Output), the exact same line must appear once with the **same `<loaded_guid>`** (`bot/impl_v41/FastEval50K.cs:3670-3673`; `bot/impl_v41/RECOVERY.md:30`; `bot/rehearsal_fe/state_eval.py:304-309`).
- Record `<loaded_guid>` (a 36-character lowercase GUID) as this compile's **loaded module ID**. Every subsequent start before a recompile/restart must print that exact `<BUILD>`, `<loaded_guid>`, and `Calculate=OnBarClose`; any mismatch or missing line fails verification (`bot/rehearsal_fe/RUNBOOK_fe.md:15`; `bot/impl_v41/RECOVERY.md:30`).

---

## 5. Strategy Row Settings for the Evaluation Start (`GOLIVE_1216.md` G1, G2, G3)

Configure one strategy row by hand in `Control Center > Strategies > right-click > New Strategy` (`bot/rehearsal_fe/fp_1_configure_v18.py:137-143`; `NOTES/GOLIVE_1216.md` I4, G1–G3). **Leave `Enabled` UNCHECKED until every setting below is read back and verified.**

### 5A. Data Series & Platform Row Settings (`NOTES/GOLIVE_1216.md` G3)

| Setting | Required Value (Eval & Funded) | Source |
|---|---|---|
| Instrument | `MNQ 03-27` *(roll on NT rollover date while flat; rolled 2026-12-14)* | `NOTES/GOLIVE_1216.md` G3; `bot/rehearsal_fe/fp_1_configure_v18.py:32`; `prop-firm-plan-2026-12-02.md:99,255` |
| Bars Type / Value / Market Data | `Minute` / `1` / `Last` *(secondary 59-min `Last` added in `Configure`)* | `NOTES/GOLIVE_1216.md` G3; `bot/impl_v41/FastEval50K.cs:1228,3712-3713`; `bot/impl_v42/FastEval50K.cs:1806,4437-4438` |
| Trading Hours | `<Use instrument settings>` *(must resolve to `CME US Index Futures ETH` on both series)* | `NOTES/GOLIVE_1216.md` G3; `bot/impl_v41/FastEval50K.cs:3731-3734`; `bot/rehearsal_fe/fp_1_configure_v18.py:36` |
| Break at EOD (`IsStableSession`) | `True` | `NOTES/GOLIVE_1216.md` G3; `bot/rehearsal_fe/fp_1_configure_v18.py:37` |
| Load Data Based On / Days to load | `Days` / **`300`** *(minimum; needed for >=120 full VORB cash sessions & >=10/20 cash ranges)* | `NOTES/GOLIVE_1216.md` G3; `bot/rehearsal_fe/fp_1_configure_v18.py:38-39`; `prop-firm-plan-2026-12-02.md:102,130` |
| Account | Exact LucidPro Evaluation account *(or Funded account for `FastFunded50K`)* — **never** `DEMO`, **never** `Sim101`, **never** plain-numeric *(any digits-only name `\A[0-9]+\z` is hard-refused in code by `v45`/`v5` with `HOLD: plain numeric account refused`, Q8)* | `NOTES/GOLIVE_1216.md` G3, C3; `NOTES/FASTEVAL50K_STATE.md:190`; `vps_bundle/FastEval50K.cs:4673-4677`; `vps_bundle/later_funded/FastFunded50K.cs:4555-4559` |
| Calculate | `On bar close` (`OnBarClose`) | `NOTES/GOLIVE_1216.md` G3; `bot/impl_v41/FastEval50K.cs:1176,3710`; `bot/impl_v42/FastEval50K.cs:1754,4435` |
| Start behavior | `Wait until flat` (`WaitUntilFlat`) | `NOTES/GOLIVE_1216.md` G3; `bot/impl_v41/FastEval50K.cs:1188,3710` |
| Realtime error handling | `StopCancelClose` | `NOTES/GOLIVE_1216.md` G3; `bot/impl_v41/FastEval50K.cs:1191,3711` |
| Time in force | `GTC` | `NOTES/GOLIVE_1216.md` G3; `bot/impl_v41/FastEval50K.cs:1189,3711` |
| Exit on session close / Seconds | `True` / `30` *(validated `1..59`)* | `NOTES/GOLIVE_1216.md` G3; `bot/impl_v41/FastEval50K.cs:1180-1181,3715-3716` |
| Stop & target submission | `Per entry execution` (`PerEntryExecution`) | `NOTES/GOLIVE_1216.md` G3; `bot/impl_v41/FastEval50K.cs:1190,3735` |
| Order quantity | `Strategy` (`SetOrderQuantity.Strategy`) | `NOTES/GOLIVE_1216.md` G3; `bot/impl_v41/FastEval50K.cs:1186,3735` |
| Entries per direction / Entry handling | `1` / `Unique entries` | `NOTES/GOLIVE_1216.md` G3; `bot/impl_v41/FastEval50K.cs:1178-1179` |
| Bars required to trade / Max lookback | `20` / `TwoHundredFiftySix` (`256`) | `NOTES/GOLIVE_1216.md` G3; `bot/impl_v41/FastEval50K.cs:1177,1184` |
| Fill limit on touch / Include commission / Slippage | `False` / `False` / `0` *(backtest fields; `TraceOrders` forced `True` in live)* | `NOTES/GOLIVE_1216.md` G3; `bot/impl_v41/FastEval50K.cs:1182-1183,1187,1227` |

### 5B. All 29 Strategy Properties for `FastEval50K` Eval Start (`G1`) and `FastFunded50K` Funded Start (`G2`)

Staged rollout across three live phases follows `NOTES/GOLIVE_1216.md` P5, owner Q10 (`"1 micro first, then full size (Recommended)"`, 16 Dec ~11:03), and owner 16 Dec ~19:55 decision **`"Drills Mon, live Tue 22 (Recommended)"`**:
- **Stage 1 (Empty-schedule flat observation — only after Monday 21 Dec drills + readiness review pass):** `DrillOnly = True`, `DrillTimes = ""`, `VerifiedRoundTurn = -1`, `CashOnlyEntryPerMicro = -1`, `MaxMicros = 1` (zero order authority).
- **Stage 2 (First live trade — Lucid fee discovery; earliest Tuesday 22 Dec, ONLY with the owner's explicit go):** `DrillOnly = False`, `VerifiedRoundTurn = -1`, `CashOnlyEntryPerMicro = -1`, **`MaxMicros = 1` (required for trade 1 per owner Q10 decision; bot intentionally HOLDS after trade 1 for manual fee reconciliation)**.
- **Stage 3 (Verified live run — full size ONLY after BOTH Stage 2 stopped fee reconciliation AND the Tue 22–Wed 23 multi-micro DEMO session on `a7-max` pass):** `DrillOnly = False`, **`MaxMicros = 40`**, `VerifiedRoundTurn = <verified>`, `CashOnlyEntryPerMicro = <verified or -1>`.

Bold entries differ from the code default or from `a7-max` DEMO calibration (`NOTES/GOLIVE_1216.md` G1/G2):

| # | Property | Code Default | `FastEval50K` Eval Start (`G1`) | `FastFunded50K` Funded Start (`G2`) | Source |
|---:|---|---|---|---|---|
| 1 | `BacktestChain` | `False` | `False` | `False` | `bot/impl_v41/FastEval50K.cs:1195`; `bot/impl_v42/FastEval50K.cs:1773`; `NOTES/GOLIVE_1216.md` G1/G2 |
| 2 | `ChainStart` | `2019-11-25` | `2019-11-25` *(unused)* | `2019-11-25` *(unused)* | `bot/impl_v41/FastEval50K.cs:1196`; `NOTES/GOLIVE_1216.md` G1/G2 |
| 3 | `TradeLogPath` | `""` | `""` *(unused)* | `""` *(unused)* | `bot/impl_v41/FastEval50K.cs:1210`; `NOTES/GOLIVE_1216.md` G1/G2 |
| 4 | `AccountStartBalance` | `50000` | **`50000`** | **`50000`** *(mandatory non-zero; must match cash within `$0.005`)* | `bot/impl_v41/NOTES.md:17`; `bot/impl_ff3/RECOVERY.md:14`; `NOTES/GOLIVE_1216.md` G1/G2 |
| 5 | `FloorOverride` | `0` | `0` | `0` *(mandatory `0` on fresh funded start)* | `bot/impl_v41/FastEval50K.cs:1198`; `bot/impl_ff3/RECOVERY.md:14`; `NOTES/GOLIVE_1216.md` G1/G2 |
| 6 | `ProfitTarget` | `3000` | **`3025`** *(MUST override default `3000`)* | `3000` *(unused)* | Owner decision `"Yes, $3,025"` (`NOTES/FASTEVAL50K_STATE.md:24`; `bot/impl_v41/NOTES.md:17`; `NOTES/GOLIVE_1216.md` C7.1, G1) |
| 7 | `TrailingDrawdown` | `2000` | `2000` | `2000` | LucidPro $50K EOD MLL (`2026-12-14-fast-pass/rules/12890136-lucidpro-drawdown.txt:29`; `NOTES/GOLIVE_1216.md` G1/G2) |
| 8 | `FloorLock` | `100` | `100` | `100` | Locks at `$50,100` (`rules/12890136-lucidpro-drawdown.txt:30-32`; `NOTES/GOLIVE_1216.md` G1/G2) |
| 9 | `AbandonBelowRoom` | `1000` | `1000` | `1000` *(unused)* | Eval `REPLACE` threshold at EOD (`bot/impl_v41/FastEval50K.cs:1202,4344`; `NOTES/GOLIVE_1216.md` G1/G2) |
| 10 | `DeadRoom` | `60` | `60` | `60` *(unused; funded uses internal `StuckRoom = 400`)* | `bot/impl_v41/FastEval50K.cs:1203,4342-4343`; `NOTES/GOLIVE_1216.md` G1/G2 |
| 11 | `NewAccountDelayMinutes` | `30` | `30` *(unused)* | `30` *(unused)* | Analyzer only (`bot/impl_v41/FastEval50K.cs:1204`; `NOTES/GOLIVE_1216.md` G1/G2) |
| 12 | `Funded` | `False` | `False` | *(private fixed `true`; not in property grid)* | `bot/impl_v41/FastEval50K.cs:1211`; `NOTES/GOLIVE_1216.md` G1/G2 (`impl_ff3:6221`) |
| 13 | `FundedVersion` | `10` | `10` *(unused)* | *(private fixed `11`; not in property grid)* | Preset 11: owner decision `"Two-level variant"` (`NOTES/FASTEVAL50K_STATE.md:27`; `NOTES/GOLIVE_1216.md` G2) |
| 14 | `MaxMicros` *(Properties -> `Size` -> `MaxMicros`)* | `40` | **Stage 1–2: `1`** *(required for first live trade, Q10)* / **Stage 3: `40`** *(only after trade-1 fee reconciliation AND Tue 22–Wed 23 multi-micro DEMO)* | **Stage 1–2: `1`** *(first funded trade fee check, Q10)* / **Stage 3: `40`** *(only after funded trade-1 fee reconciliation)* | Owner Q10 decision (16 Dec ~11:03) & `"Drills Mon, live Tue 22 (Recommended)"` (16 Dec ~19:55); `vps_bundle/FastEval50K.cs:7335-7336`; `vps_bundle/later_funded/FastFunded50K.cs:7187-7188`; LucidPro $50K allows 40 micros (`rules/12890029-lucidpro-evaluation-account.txt:32`; `NOTES/GOLIVE_1216.md` G1/G2, P5) |
| 15 | `CostPerMicro` | `2.0` | `2.0` | `2.0` | Modeled RT fee + slippage (`NOTES/GOLIVE_1216.md` G1/G2 citing `prop-firm-redo4-2026-12-14.md:45`; `bot/impl_v41/NOTES.md:14-15`) |
| 16 | `ShareNight` | `0.20` | `0.20` | `0.20` *(unused; S6 off in preset 11)* | `bot/impl_v41/FastEval50K.cs:1207`; `NOTES/GOLIVE_1216.md` G1/G2 |
| 17 | `ShareOpen` | `0.30` | `0.30` | `0.30` *(unused; hardcoded `0.30` in preset 11)* | `bot/impl_v41/FastEval50K.cs:1208`; `NOTES/GOLIVE_1216.md` G1/G2, C8 |
| 18 | `ShareMidday` | `0.20` | `0.20` | `0.20` *(unused; hardcoded `0.20` in preset 11)* | `bot/impl_v41/FastEval50K.cs:1209`; `NOTES/GOLIVE_1216.md` G1/G2, C8 |
| 19 | `DrillTimes` | `""` | `""` | `""` | Empty disables scheduled drills (`bot/impl_v41/FastEval50K.cs:1213`; `NOTES/GOLIVE_1216.md` G1/G2) |
| 20 | `DrillSide` | `0` | `0` *(unused)* | `0` *(unused)* | `bot/impl_v41/FastEval50K.cs:1214`; `NOTES/GOLIVE_1216.md` G1/G2 |
| 21 | `DrillStopTicks` | `40` | `40` *(unused)* | `40` *(unused)* | `bot/impl_v41/FastEval50K.cs:1215`; `NOTES/GOLIVE_1216.md` G1/G2 |
| 22 | `DrillTargetTicks` | `80` | `80` *(unused)* | `80` *(unused)* | `bot/impl_v41/FastEval50K.cs:1216`; `NOTES/GOLIVE_1216.md` G1/G2 |
| 23 | `DrillHoldMinutes` | `10` | `10` *(unused)* | `10` *(unused)* | `bot/impl_v41/FastEval50K.cs:1217`; `NOTES/GOLIVE_1216.md` G1/G2 |
| 24 | `DrillAccount` | `""` | **`""`** *(must be empty; never `DEMO`)* | **`""`** | `bot/impl_v41/FastEval50K.cs:1218`; `NOTES/GOLIVE_1216.md` G1/G2 |
| 25 | `DrillOnly` | `False` | **Stage 1: `True`** / **Stage 2–3: `False`** | **Stage 1: `True`** / **Stage 2–3: `False`** | `NOTES/GOLIVE_1216.md` G1/G2, P5 |
| 26 | `VerifiedRoundTurn` | `-1` | **Stage 1–2: `-1`** / **Stage 3: `unknown`** *(set verified USD/micro RT after trade 1)* | **Stage 1–2: `-1`** / **Stage 3: `unknown`** *(verify parity on funded trade 1)* | `NOTES/GOLIVE_1216.md` C2, G1/G2, U1 (published `$1.00` RT simulated in `firm-rules/lucid-report.md:219`; actual all-in USD debit is `unknown`) |
| 27 | `FundedEndDate` | `""` | `""` *(unused)* | `""` *(unused)* | Analyzer only (`bot/impl_v41/FastEval50K.cs:1221`; `NOTES/GOLIVE_1216.md` G1/G2) |
| 28 | `FundedDataExceptions` | `""` | `""` *(unused)* | `""` *(unused)* | Analyzer only (`bot/impl_v41/FastEval50K.cs:1222`; `NOTES/GOLIVE_1216.md` G1/G2) |
| 29 | `CashOnlyEntryPerMicro` | `-1` | **Stage 1–2: `-1`** / **Stage 3: `unknown`** *(`-1` if Tradovate populates `Execution.Commission`; else independently verified live entry debit)* | **Stage 1–2: `-1`** / **Stage 3: `unknown`** *(same)* | `NOTES/GOLIVE_1216.md` C2, G1/G2, U2 (`unknown` whether Tradovate/CQG reports fees in `Execution.Commission` or cash-only) |

*(Account refusal — owner Q8 decision, 16 Dec 2026 ~11:03, `"Numeric refusal only (Recommended)"`: `FastEval50K v45` and `FastFunded50K v5` enforce numeric refusal only, rejecting any account whose name is all ASCII digits (`\A[0-9]+\z` -> `HOLD: plain numeric account refused`, `vps_bundle/FastEval50K.cs:4673-4677`; `vps_bundle/later_funded/FastFunded50K.cs:4555-4559`; go-live item C3) before binding, file creation, or trading. There are no extra account-name properties beyond the 29 properties above.)*

---

## 6. First Start — Empty-Schedule Observation (`DrillOnly=True`, `DrillTimes=""`)

Perform this **Stage 1** check on the live Lucid account with zero order authority before ever setting `DrillOnly=False` (`NOTES/GOLIVE_1216.md` I2, P5 Stage 1; `bot/rehearsal_fe/RUNBOOK_fe.md` A3–A4; `bot/impl_v41/RECOVERY.md:28-46`).

### 6A. Procedure
1. Choose an active market window (e.g., after the `17:00 CT` session reopen; not during the `16:00–17:00 CT` daily break; `bot/rehearsal_fe/RUNBOOK_fe.md` A3; `NT8_BACKTEST_CONVENTIONS.md:14-15`).
2. Confirm `Control Center > Connections` is green, `Accounts` shows `$50,000.00` USD on the Lucid account, and `Positions`, `Orders`, and `Executions` each show `0` rows (`NOTES/GOLIVE_1216.md` P5 Stage 1).
3. Open `New > NinjaScript Output` and clear it (`bot/install_fe/install_fe.sh:205-208`).
4. Confirm the strategy row has **Stage 1 settings** (`DrillOnly=True`, `DrillTimes=""`, `DrillAccount=""`, `AccountStartBalance=50000`, `FloorOverride=0`, `ProfitTarget=3025` for evaluation or `ProfitTarget=3000` for funded (unused), `MaxMicros=1`, `VerifiedRoundTurn=-1`, `CashOnlyEntryPerMicro=-1`).
5. Check the `Enabled` box on the strategy row. Under Q5 **`"Keep ON (Recommended)"`** (16 Dec ~19:55), expect the `"Order Confirmation"` popup (`"Although you have order confirmation enabled, orders generated by a strategy will be submitted without confirmation."`) and click `OK` (`2026-12-13-results/demo_trial/STATE.md:23-24`; `bot/rehearsal_fe/conf_ok.py:8`).
6. Wait at least **15–20 seconds** so the first 5-second `WatchTick` connection check completes and at least two heartbeat writes occur >= `7` seconds apart (`bot/impl_v41/FastEval50K.cs:3704,5763-5794`; `bot/impl_v41/RECOVERY.md:34,122`; `bot/rehearsal_fe/state_eval.py:106,121`).

### 6B. Exact Messages and State to Verify Locally

For funded, substitute `FastFunded50K` for `FastEval50K` throughout these checks, including the state directory and both build lines. Check 8 must report `mode funded 11`. Check 11 must contain `mode=funded` and `FundedVersion=11`. All other fresh-account checks still apply.

Inspect NinjaScript Output, `Documents\NinjaTrader 8\FastEval50K\<stem>.log`, `<stem>.txt`, and `<stem>.txt.heartbeat` directly on the live host (never paste raw account names, numbers, balances, or NinjaTrader log lines into agent chats; `NOTES/FASTEVAL50K_STATE.md:188-189`):

| # | Check | Expected Exact Message / Value | Source |
|---:|---|---|---|
| 1 | **DataLoaded build line** (Output) | Exactly one line: `FastEval50K <BUILD>, module <loaded_guid>, Calculate=OnBarClose` | `bot/impl_v41/FastEval50K.cs:1232-1234`; `bot/impl_v42/FastEval50K.cs:1810-1812`; `bot/impl_v41/RECOVERY.md:30` |
| 2 | **Zero drill lines** (`<stem>.log`) | No `Simulation drills enabled on ...` line | `bot/impl_v41/FastEval50K.cs:3659-3660`; `bot/rehearsal_fe/state_eval.py:315` |
| 3 | **Settings line 1** (`<stem>.log`) | `session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=unknown, first fill requires reconciliation` | `bot/impl_v41/FastEval50K.cs:3741-3743`; `bot/rehearsal_fe/state_eval.py:319-320` |
| 4 | **Settings line 2 & history depth** (`<stem>.log`) | `trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 120, ranges <N >= 20>, MaxMicros 1, quantity Strategy, brackets PerEntryExecution` — with **NO** `warning: VORB needs 120 full cash sessions` and **NO** `warning: no sizing until 10 cash ranges are loaded` | `bot/impl_v41/FastEval50K.cs:3744-3747`; `bot/impl_v42/FastEval50K.cs:4469-4472`; `bot/rehearsal_fe/state_eval.py:321-322` |
| 5 | **Log build line** (`<stem>.log`) | Immediately before `startup`: `FastEval50K <BUILD>, module <loaded_guid>, Calculate=OnBarClose` with the **same** `<loaded_guid>` as Check 1 | `bot/impl_v41/FastEval50K.cs:3670-3672`; `bot/rehearsal_fe/state_eval.py:306-309` |
| 6 | **`startup` line** (`<stem>.log`) | `startup <account> MNQ 03-27, run=<32-hex>, stateOk=True, orders and prices connected=True, flat=True, recovery required=False` *(instrument may display `MNQ 03-27` or `MNQ MAR27`)* | `bot/impl_v41/FastEval50K.cs:3673-3676`; `bot/rehearsal_fe/state_eval.py:324-327` |
| 7 | **`session` reconciliation line** (`<stem>.log`) | `session <YYYY-MM-DD>, confirmed cash 50000.00, model 0.00, floor -2000.00, room 2000.00, daily 0.00, status trading` *(proves USD `CashValue` read succeeded and matches `$50,000.00`)* | `bot/impl_v41/FastEval50K.cs:4456-4457`; `bot/impl_v41/RECOVERY.md:28`; `NOTES/GOLIVE_1216.md` I2, P5 |
| 8 | **`live on` line** (`<stem>.log`) | `live on MNQ 03-27, start 50000.00, yardstick <positive>, active contract True, mode evaluation, status trading` | `bot/impl_v41/FastEval50K.cs:3698-3700`; `bot/rehearsal_fe/state_eval.py:327-330` |
| 9 | **`watchdog started` line** (`<stem>.log`) | `watchdog started, heartbeat <path>\<stem>.txt.heartbeat, run=<same 32-hex>` | `bot/impl_v41/FastEval50K.cs:3705`; `bot/rehearsal_fe/state_eval.py:149,155` |
| 10 | **Connection diagnostics (`C4` check)** (`<stem>.log`) | For FastEval50K v45 and FastFunded50K v5, expect both services `Connected`. The only exception is a startup `Status=Connecting, PriceStatus=Connecting` report before the first timer check with `live Status=Connected, live PriceStatus=Connected, deferred=True`. Repeated qualifying reports may share one deferral. If deferred, require exactly one `connection confirmed, deferred update cleared` from that first check. This cleared pair is no reason to stop, including on ordinary starts. **STOP** for any other non-Connected status, a missing clearance, a renewed deferral or any disconnect. | `vps_bundle/FastEval50K.cs:6958-6989,7070-7089` and `bot/impl_ff5/FastFunded50K.cs:6815-6846,6927-6946` |
| 11 | **Format-9 state record** (`<stem>.txt`) | Exactly **17 lines/keys**: `format=9`, `account=<exact>`, `mode=evaluation`, `FundedVersion=10`, `start=50000`, `floor=-2000`, `status=`, `confirmedProfit=0`, `modelProfit=0`, `dayPnl=0`, `recoveryRequired=0`, `pendingSignal=`, `pendingDate=`, and all four dates (`lastEod`, `confirmedDate`, `modelDate`, `dayPnlDate`) equal to the current Chicago trading date `YYYY-MM-DD` | `bot/rehearsal_fe/state_eval.py:27-28,34,79-83,332`; `bot/impl_v41/RECOVERY.md:28` |
| 12 | **Heartbeat** (`<stem>.txt.heartbeat`) | Two reads >= `7` s apart: all 9 keys present, advancing UTC timestamps (`d1 <= c1 < d2 <= c2`), same `run`, and flags `completed=True`, `held=False`, `manualHold=False`, `stateOk=True`, `validated=True`, `recoveryRequired=False` | `bot/impl_v41/FastEval50K.cs:5805-5809`; `bot/rehearsal_fe/state_eval.py:19,98-124` |
| 13 | **Cleanliness** | Zero `HOLD:` lines, zero `additional safety fault:` lines, `0` orders/executions/positions in Control Center, and `0` relevant error lines in `Documents\NinjaTrader 8\log\log.<YYYYMMDD>*.txt` | `bot/rehearsal_fe/state_eval.py:168,293`; `bot/install_1216/ntlog_count.ps1:28,41` |

### 6C. Proceeding From Stage 1 to Stage 2 & Stage 3 (`NOTES/GOLIVE_1216.md` P5, U1, U2, C2, C9; Owner Q10 Decision)

- After Stage 1 passes and is cleanly switched off (Section 7A):
  Before each Stage 2 or Stage 3 enable, reopen the saved disabled row and verify the exact intended account and bot, `BacktestChain=False`, `DrillOnly=False`, empty `DrillTimes` and `DrillAccount`, the stage's `MaxMicros` and both fee settings. Enabling authorizes ordinary entries without another order confirmation. Do not enable unless the owner intends trading to begin.
  1. **Stage 2 (First live trade — `MaxMicros = 1`, Lucid fee discovery; owner Q10 `"1 micro first, then full size (Recommended)"` & 16 Dec ~19:55 `"Drills Mon, live Tue 22 (Recommended)"` — Tuesday 22 Dec at the earliest, ONLY with the owner's explicit go):**
     - **Where `MaxMicros` is set/changed (row disabled):** In NinjaTrader Control Center -> **`Strategies` tab** -> open the disabled strategy row's **`Properties`** dialog -> **`Size` -> `MaxMicros`** (`[Display(Name = "MaxMicros", GroupName = "Size", Order = 1)]`, `vps_bundle/FastEval50K.cs:7335-7336`; `vps_bundle/later_funded/FastFunded50K.cs:7187-7188`; `bot/rehearsal_fe/fp_1_configure_v18.py:62`). Confirm **`MaxMicros = 1`**, set `DrillOnly = False`, `ProfitTarget=3025` for evaluation or `ProfitTarget=3000` for funded (unused), `VerifiedRoundTurn = -1`, `CashOnlyEntryPerMicro = -1`, click `OK`, and check `Enabled` (click `OK` on `"Order Confirmation"` per Q5 `"Keep ON (Recommended)"`).
     - **Where `MaxMicros = 1` is checked (immediately on enable):**
       1. In **`Documents\NinjaTrader 8\FastEval50K\<stem>.log`** (or `FastFunded50K\<stem>.log` for funded) and echoed in **`New > NinjaScript Output`**, verify the startup `LogSettings()` line prints **`MaxMicros 1`** (`trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 120, ranges <N >= 20>, MaxMicros 1, quantity Strategy, brackets PerEntryExecution`, `vps_bundle/FastEval50K.cs:4789-4791`; `vps_bundle/later_funded/FastFunded50K.cs:4671-4673`) and Settings line 1 prints `fees per micro=unknown, first fill requires reconciliation`. If `MaxMicros` is not `1`, disable immediately (Section 7A).
       2. In Control Center **`Strategies` tab** (`Properties` / row parameters) and **`Orders` / `Executions` tabs**, confirm trade 1 submits and fills at quantity **`1`** micro.
     - Complete `SATURDAY_RUN.md` Step 34 for Stage 2 before enabling. The owner must supervise trade 1 continuously with both independent emergency controls available. With `VerifiedRoundTurn=-1`, an entry-side cash movement can prevent a strategy-requested exit before the reconciliation HOLD. Do not assume the strategy will close the trade. Verify flatness and zero working orders independently.
     - Allow one ordinary trade to open and close. Because `VerifiedRoundTurn = -1`, the bot intentionally HOLDS after closing (`HOLD: commission unverified, reconcile calibration trade and cash manually`; `vps_bundle/FastEval50K.cs:5245`; `vps_bundle/later_funded/FastFunded50K.cs:5127`). Switch off (Section 7A), inspect Control Center + Tradovate statement to measure exact per-MNQ round-turn fees (`U1`) and whether `Execution.Commission` is non-zero or cash-only (`U2`), verify order/execution IDs and `e.Order != null` (`C9`), and close NinjaTrader before reconciling or replacing the durable record `<stem>.txt` (`docs/RECOVERY.md` §5). Keep the watcher fee pin unset until independent stopped reconciliation. Never use DEMO fees for the VPS.
  2. **Stage 3 (Verified live run — full size `MaxMicros = 40` ONLY after Stage 2 stopped fee reconciliation AND Tue 22–Wed 23 multi-micro DEMO on `a7-max`):**
     - **Precondition:** Do **not** raise `MaxMicros` above `1` until **both** (a) Stage 2 trade 1's fee reconciliation and stopped `<stem>.txt` update are complete (with NinjaTrader stopped: verify `recoveryRequired=0`, cleared pending fields, reconciled cash, model and daily balances, correct dates and floor, and no terminal status), **and** (b) the **Tuesday 22–Wednesday 23 Dec multi-micro DEMO session on `a7-max`** passes (`"Drills Mon, live Tue 22 (Recommended)"`, 16 Dec ~19:55). Remember also `"Off for shortened days (Recommended)"`: for Thu 24 Dec 2026, switch off before `17:00 CT` Wed 23 Dec. Obtain the owner’s separate full-size go and observe decision 16 before enabling.
     - **Where `MaxMicros` is changed (row disabled):** In NinjaTrader Control Center -> **`Strategies` tab** -> open the disabled strategy row's **`Properties`** dialog -> **`Size` -> `MaxMicros`**, change `1` -> **`40`** (alongside setting `VerifiedRoundTurn = <verified>` and `CashOnlyEntryPerMicro = <verified or -1>`), click `OK`, and check `Enabled` (click `OK` on `"Order Confirmation"` per Q5).
     - **Where `MaxMicros = 40` is checked (immediately on enable):** Verify **`MaxMicros 40`** in the startup `LogSettings()` line of **`<stem>.log`** and **`New > NinjaScript Output`** (`..., MaxMicros 40, quantity Strategy, brackets PerEntryExecution`), confirm Settings line 1 prints `fees per micro=<verified>` (not `unknown`), confirm clean startup and advancing heartbeats, and observe the next eligible full-session `17:00 CT` rollover to confirm Tradovate/CQG does not trip `IdleHistory` (`NOTES/GOLIVE_1216.md` C9, P5).
  3. **Daily & holiday checks (`NOTES/GOLIVE_1216.md` P6):** Check flat & zero working orders after slot flats (`08:35`, `11:20`, `14:35`, and **`15:35 CT`** — 10 min before Lucid's `15:45 CT` cutoff; funded has no `08:35` slot), roll contract on NinjaTrader's rollover date while flat, and ensure at least one trade with `>= $1` net P&L every 30 calendar days (`firm-rules/lucid-report.md:91,96`; `NOTES/GOLIVE_1216.md` P6).
     - **Off for shortened days (Recommended)** (owner decision, 16 Dec 2026). The owner must switch the live row off before each shortened session (§7A) and leave it off for that session. Agents remind the owner in the session the day before. For Thu 24 Dec 2026, switch off **before 17:00 CT Wed 23 Dec**. Check CME's holiday calendar before enabling monitoring, especially if starting after the 08:31 CT reminder on Wed 23 Dec.

---

## 7. Switch-Off and Evaluation End (`NOTES/GOLIVE_1216.md` P7; `bot/impl_v41/RECOVERY.md` §§2–6)

### Owner emergency helpers on the live VPS (`"Live helpers (Recommended)"`, 16 Dec ~18:20)

Review `R156` (`LIVE TOOLS READY AFTER FIXES`) and its R156 fixes are complete (85/85 offline handoff calls passed; host-side Windows/NTFS sharing, junctions, installed PowerShell 7 execution, and NinjaTrader `MANUAL ON` acknowledgment still require verification on the VPS before live reliance). Keep the bundled `manual_on_live.ps1`, `manual_release_live.ps1`, and `HANDOFF_LIVE.md` (all in `vps_bundle/`) together in the owner-only local tools directory **`C:\ats-owner-tools\`** (outside `Documents\NinjaTrader 8\` AND outside `C:\ats-live\`, with NO access for `livewatch_ro`). Verify local Documents, the single account (including `OPEN_FOR_SESSION.md` C10 prefix check), the loaded bot, and independent emergency access. Open ONE clean **PowerShell 7 console (`pwsh -NoProfile`)** as `<trading_user>` in `C:\ats-owner-tools\` — **never** built-in Windows PowerShell 5.1 (`powershell.exe`), see the C5 correction in `OPEN_FOR_SESSION.md`. Use the same `pwsh` console for both release steps. Substitute `FastFunded50K` throughout for the funded row.

- Keep NinjaTrader open for the emergency request and stopped-row checks. Verify the exact running row, stem and run locally. Run `.\manual_on_live.ps1 -Bot FastEval50K` once. A successful request still requires the current run's acknowledgment and both heartbeat checks in `docs/RECOVERY.md` §3. Manual HOLD suppresses strategy exits too.
- Keep the switch through shutdown and reconciliation. After verifying the disabled row and its final stop, run `.\manual_release_live.ps1 -Bot FastEval50K -CheckStop`. This keeps the switch and captures the stopped evidence in memory. Then close NinjaTrader before replacing any durable record (§6C). Keep the PowerShell 7 console open.
- Only after independent reconciliation under `docs/RECOVERY.md` §5 and replacement setup, run `.\manual_release_live.ps1 -Bot FastEval50K` in that same PowerShell 7 console. Allow the full 20 seconds. Follow `docs/RECOVERY.md` §6 before any restart.

Expect one masked LIVE line per call and `$LASTEXITCODE` zero on success. Treat failure or missing evidence as unresolved. Preserve files and follow `C:\ats-owner-tools\HANDOFF_LIVE.md`. Never use the DEMO scripts on this host.

### 7A. Normal Switch-Off Procedure

1. **Before disabling:** Check Control Center `Positions` and `Orders` tabs (and Tradovate web/mobile if anything is uncertain) (`bot/cal_fe/RUNBOOK_cal_fe.md:61`; `NOTES/GOLIVE_1216.md` P7).
   - **If an open position or working order exists and you are intervening in an emergency:** Do **not** rely on disabling alone (disabling does not reliably cancel/flatten all exposure, `bot/impl_v41/RECOVERY.md:3,126`). First install `<stem>.manual` under the exclusive `<stem>.manual.gate` (`bot/impl_v41/RECOVERY.md` §2), confirm `MANUAL ON UTC` and two advancing heartbeats with `manualHold=True` (§3), resolve exposure and working orders via independent controls — Control Center Cancel/Close or Tradovate web/mobile Flatten (§4; `NOTES/GOLIVE_1216.md` M3) — and **keep `.manual` in place** through shutdown and stopped reconciliation (§§5–6).
   Proceed to normal disable only when independently confirmed flat with zero working orders. If exposure exists, use the emergency handoff above. A manual HOLD suppresses authored exits. If the platform or heartbeat is unavailable, do not delay independent emergency action while waiting for acknowledgment.
2. **Disable the row:** In Control Center `Strategies` tab, uncheck `Enabled` on the strategy row (confirm if NinjaTrader prompts; `bot/cal_fe/RUNBOOK_cal_fe.md:61`).
3. **Confirm clean shutdown in strategy files:**
   - Last line of `<stem>.log` for the active run is (`bot/impl_v41/FastEval50K.cs:1330-1331`; `bot/impl_v41/RECOVERY.md:268`):
     ```text
     <timestamp> watchdog stopped, recovery required=<False|True> <signal>, stateOk=True, validated=True, run=<run>
     ```
     *(A clean stop has `recovery required=False ` with empty `<signal>`; a marked stop carries the pending signal and requires stopped reconciliation before restart, `bot/impl_v41/RECOVERY.md:271`.)*
   - `<stem>.txt.heartbeat` is frozen (two reads >= `7` seconds apart are identical, with timestamps at or before the stop line; `bot/rehearsal_fe/state_eval.py:111-115,179`).
4. **Independently re-confirm flatness:** Recheck Control Center `Positions` and `Orders` tabs (and Tradovate) after disabling to verify zero position and zero working orders (`NOTES/GOLIVE_1216.md` P7; `bot/impl_v41/RECOVERY.md:265`).

### 7B. Evaluation End (`PASSED`, `FAILED`, `REPLACE`) and Funded Transition

The strategy evaluates terminal evaluation states in `NextStatus()` (`bot/impl_v41/FastEval50K.cs:4322-4346`; `bot/impl_v42/FastEval50K.cs:5130-5136`) and logs `<STATUS>: no further entries on this account`:

- **On `PASSED`** (`confirmedProfit >= 3000.0`, `FirmPassProfit = 3000.0`; note the owner's `ProfitTarget = 3025` cushion, `NOTES/GOLIVE_1216.md` C7.1):
  1. Follow Section 7A to disable `FastEval50K` and confirm flat with zero working orders.
  2. **Confirm pass on Lucid's dashboard** — do not rely solely on NinjaTrader `CashValue >= $53,000.00` in case delayed fees settle (`NOTES/GOLIVE_1216.md` C7.1, P7).
  3. Wait for Lucid's funded upgrade (published 5–30 minutes, `rules/12890029-lucidpro-evaluation-account.txt:46`), complete KYC if prompted, and read and save the **LucidPro Funded Agreement** locally (`firm-rules/lucid-report.md:106,203`; `NOTES/GOLIVE_1216.md` P3, P7).
  4. Archive `Documents\NinjaTrader 8\FastEval50K\<stem>.*` to private backup and remove the disabled `FastEval50K` row (`NOTES/GOLIVE_1216.md` P7).
  5. **Before starting funded:** Confirm `FastFunded50K v5` (`ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376`, `R155: FF5 READY`) has completed its funded qualification and explicit owner approval, copy `vps_bundle/later_funded/FastFunded50K.cs` directly to `Documents\NinjaTrader 8\bin\Custom\Strategies\FastFunded50K.cs`, compile and verify via Sections 2–4, update `sshd_config` to `-VerifyBot "FastFunded50K" -VerifyBuild "v5" -VerifySha256 "ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376"`, confirm the **new funded account** appears in NinjaTrader (re-checking non-numeric and `OPEN_FOR_SESSION.md` C10 prefix), and start with Stage 1 empty-schedule observation (`DrillOnly=True`, `MaxMicros=1`, `AccountStartBalance=50000`, `FloorOverride=0`), followed by Stage 2 trade 1 at `MaxMicros=1` before switching to `MaxMicros=40` in Stage 3 after fee reconciliation (Section 6C, Q10), enabling only the 4 funded `live-watch` timers (`morning`, `open`, `midday`, `close` — never `night`). **Never** copy or reuse `FastEval50K` state files in `FastFunded50K\` (`bot/impl_ff3/RECOVERY.md:10`; `NOTES/GOLIVE_1216.md` P7).
- **On `FAILED`** (`confirmedProfit <= floorRel`, or EOD room `< DeadRoom` = `$60`) **or `REPLACE`** (EOD room `< AbandonBelowRoom` = `$1,000`):
  1. Follow Section 7A to disable the row and verify flat with zero working orders (`NOTES/GOLIVE_1216.md` P7).
  2. Review cumulative fees against the owner's Q7 **`"Cap at 4 attempts (Recommended)"`** fee budget before deciding to purchase or reset a new evaluation (stop and re-examine after 4 failed attempts; `NOTES/GOLIVE_1216.md` P2, P7; `NOTES/FASTEVAL50K_STATE.md:28,190,197`).
  3. Archive `Documents\NinjaTrader 8\FastEval50K\<stem>.*` to private backup and remove the old strategy row.
  4. **If Lucid resets an existing account ID in-place:** Old `FastEval50K\<stem>.*` files **must** be moved out to backup first so stale floor/balance state is never loaded, and confirm `Orders` and `Executions` are empty (`0` rows) before starting Stage 1 (`NOTES/GOLIVE_1216.md` P7; `bot/impl_v42/CHANGES.md:31`).

---

## 8. Checks a Remote Agent With Restricted Read-Only SSH Can Run

Runs over the owner's chosen restricted read-only OpenSSH access on the Chicago-area Windows VPS (owner Q2 decision `"Restricted read-only SSH (Recommended)"`, 16 Dec ~11:03; Q3 decision **`"Slot + morning checks (Recommended)"`**, 16 Dec ~18:20; `docs/SETUP_HOST.md` Step 10). `ssh_dispatch.ps1` accepts **exactly** `verify`, `state FastEval50K [offset]`, and `state FastFunded50K [offset]`. All outputs must obey `NOTES/FASTEVAL50K_STATE.md:188-189` (no account names, account numbers, balances, credentials, personal names, or raw NinjaTrader log lines):

| Check | Current Status | What It Checks | Strictly Excluded |
|---|---|---|---|
| **1. Installed build & state inventory (`verify_live_install.ps1` via `verify`)** | **Reviewed & bundled** (`R146` fixes applied; verified read-only on `a7-max` Windows PS 5.1; byte-identical in `vps_bundle/verify_live_install.ps1`; host-side VPS verification on Saturday Step 20) | Source file exists & SHA-256 matches given pin (`v45` / `v5`); no legacy `FastPass50K.cs`; single matching bot source; `NinjaTrader.Custom.dll` exists, newer than source, contains exact UTF-16LE build text (single distinct build text for that bot) and UTF-8 namespace (no legacy `FastPass` namespace), DLL SHA-256 & on-disk MVID; state folder exists, stem/role counts, plain-numeric and selected C10 stem flags (`yes`/`no`; see `OPEN_FOR_SESSION.md` C10), and **masked** filenames only (`<ACCT_1>.txt`, etc.) | Never reads state/log/heartbeat contents, `NinjaTrader.sqlite`, credentials, or user home path; never prints account names, numbers, or balances |
| **2. Masked read-only live watcher (`ssh_dispatch.ps1` + `live_state_read.ps1` + `live_watch` via `state FastEval50K [offset]` / `state FastFunded50K [offset]`)** | **Built, reviewed & bundled** (`R156: LIVE TOOLS READY AFTER FIXES`, fixes applied, 26/26 offline tests passed; byte-identical scripts in `vps_bundle/`; host-side Windows PS 5.1 / NTFS / OpenSSH verification required on Saturday Step 20) | Shared-read (`ReadWrite \| Delete`) single-stem state record, two 7-second advancing heartbeats and flags (`completed`, `held`, `manualHold`, `stateOk`, `validated`, `recoveryRequired`, run ID), startup vs. later connection pairs, incremental append-only log grammar/HOLD/FPX/terminal-status/flatness/record consistency checks, source/DLL hashes, and day-before `shortened.txt` reminders via `wake.sh live` (zero desktop popups) | No raw log lines, no account names/numbers/balances, no `NinjaTrader.sqlite` or platform `log\` access, no `.lock`/`.manual.gate` opens, no write access, no `.manual` creation, no UI automation, no row enable/disable, no cancel/close |

**Summary of what a remote read-only agent can NEVER run on the live host:**
- Cannot copy/replace/compile `.cs` files, edit state records, create/remove `.manual` switches, touch NinjaTrader Control Center UI, enable/disable rows, cancel orders, close positions, read credentials, or buy/reset accounts (`SETUP_HOST.md`, Step 10; `NOTES/FASTEVAL50K_STATE.md:188-191`; `NOTES/GOLIVE_1216.md` I4, M2, M3).
