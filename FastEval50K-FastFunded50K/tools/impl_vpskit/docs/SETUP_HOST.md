# Live Host Setup Checklist (Chicago-Area Windows VPS)

> **Status:** Reconciled live-kit guide (`R146` & `R156` applied; owner decisions through 16 Dec ~19:55 CT applied; untouched upstream copy in `docs/orig/SETUP_HOST.md`).  
> **Scope:** Preparing the separate **Chicago-area Windows VPS** (provider-neutral) chosen by the owner on 16 Dec 2026 (`"Separate Windows host (Recommended)"`, `NOTES/FASTEVAL50K_STATE.md:139-143`; and 16 Dec ~11:03 Q1 decision `"Windows VPS (Chicago area)"`) to run **`FastEval50K v45`** (`6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a`) on a **LucidPro $50K Evaluation** account and later **`FastFunded50K v5`** (`ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376`) on the **LucidPro $50K Funded** account (earlier builds are superseded). `a7-max` remains the build and test machine (`NOTES/FASTEVAL50K_STATE.md:142`).
> **Governance & privacy rules kept in force (`NOTES/FASTEVAL50K_STATE.md:184-196`):**
> - The owner types every Windows, NinjaTrader, and Lucid/Tradovate credential directly; agents never see, ask for, or store credentials (`NOTES/FASTEVAL50K_STATE.md:142,191`; `NOTES/GOLIVE_1216.md` P4).
> - **Never** add or use the owner's personal account whose name is a plain number (`NOTES/FASTEVAL50K_STATE.md:190`; `NOTES/GOLIVE_1216.md` C3; hard-refused in code by `FastEval50K v45` / `FastFunded50K v5` per Q8).
> - Never share strategy/alpha details, personal names, e-mail addresses, account names/numbers, balances, or raw NinjaTrader log lines (`NOTES/FASTEVAL50K_STATE.md:186-189`).
> - Agents pay for nothing; every purchase and go-live step requires an explicit owner decision (`NOTES/FASTEVAL50K_STATE.md:28,190,194-196`).
> - All times are **US Central (CT)** (`NOTES/FASTEVAL50K_STATE.md:11`). Where project files do not establish a detail, this document marks it **`unknown`**.

---

## Preconditions Before Provisioning / Connecting a Live Lucid Account

1. **VPS / remote-host agreement check — REQUIRED BEFORE PROVISIONING (owner Q1 decision, 16 Dec 2026 ~11:03; `OPEN_QUESTIONS.md` Section 2 Item 1; `firm-rules/lucid-report.md:11,205`):**
   - Before provisioning the Chicago-area Windows VPS, the owner first checks Lucid's checkout and funded-account agreements for any clause about VPS or remote hosts.
   - Public documents state no explicit VPS ban (only banning circumvention of geo/technical restrictions, `firm-rules/lucid-report.md:11,205`), so authenticated checkout and funded agreement wording remains **`unknown`** until checked directly. Do **not** provision or run a live Lucid account on a VPS if any clause prohibits it.
2. **Purchase date, fee cap, and deferred go-live schedule (superseding earlier purchase-after-drills sequence):**
   - **Saturday 19 Dec VPS + purchase (owner decision, 16 Dec ~15:37):** `"let's do the VPS on saturday, we can also buy an account then as well"` — once Precondition 1 and all five STOP conditions (`SATURDAY_RUN.md` STOP 1–5) pass, the owner both provisions/configures the Chicago-area Windows VPS (Steps 1–11) AND purchases the LucidPro $50K Evaluation account on **Saturday 19 Dec 2026**.
   - **Fee cap & route exclusivity (owner decision, 16 Dec ~18:20, Q7):** `"Cap at 4 attempts (Recommended)"` (about `$625` at captured `$156.10` with `VAULT`; confirm actual 19 Dec checkout price; stop and re-examine after 4 failed attempts) and **one active MNQ/NQ/MES/ES prop account at a time** (anti-hedging compliance).
   - **Drills & go-live gates (owner decision, 16 Dec ~19:55):** `"Drills Mon, live Tue 22 (Recommended)"` — **NO strategy `.cs` file is installed, compiled, enabled, or traded on Saturday 19 Dec**. Current builds are **`FastEval50K v45`** (`6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a`, `v45/README_FINAL.md`) for evaluation and **`FastFunded50K v5`** (`ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376`, `R155: FF5 READY`) later for funded (earlier builds are superseded). Drills run **Monday 21 Dec evening** on `a7-max` (followed by Monday night readiness review); the first live 1-micro trade (Stage 2, `MaxMicros=1`) runs **Tuesday 22 Dec at the earliest**, only with the owner's explicit go; and multi-micro DEMO runs **Tuesday 22–Wednesday 23 Dec** on `a7-max` and is required before full size (Stage 3, `MaxMicros=40`). No Saturday flat tests. The earliest installation and compile are Tuesday 22 Dec, 16:00–16:50 CT, only after successful qualification and explicit owner authorization. The owner switches off before Wednesday 17:00 CT.
   - Automation consent: on 16 Dec ~10:40 CT the owner decided `"Existing reply is enough"` — proceed on Lucid's 14 Dec chat replies (`NOTES/FASTEVAL50K_STATE.md:144`). Keep offline copies of those chat replies (`prop-firm-plan-2026-12-02.md:171`).
3. **Purchase options when the owner buys LucidPro $50K (`NOTES/GOLIVE_1216.md` P3, C7.2; `2026-12-14-fast-pass/rules/16226068-lucidpro-customization.txt:18,26-29,49`; `firm-rules/lucid-report.md:213`):**
   - Account: **LucidPro $50K**.
   - **Daily Loss Limit (DLL): OFF** (mandatory — neither `FastEval50K` nor `FastFunded50K` enforces a DLL, and DLL selection cannot be changed after purchase; `NOTES/GOLIVE_1216.md` C7.2; `rules/16226068-lucidpro-customization.txt:49`).
   - **Platform: `TDV/NT` (CQG)** (`firm-rules/lucid-report.md:213`; `firm-rules/pages/lucid/notes/11404614-lucid-trading-supported-platforms.txt:10-12`).
   - Current checkout price, `VAULT` promo validity, exact Dec 2026 checkout/funded agreement text (including intraday vs. EOD breach wording and funded minimum-days rule) are **`unknown`** until the owner reads checkout (`NOTES/GOLIVE_1216.md` P3, C7.3, C7.6, U7, U8). Save the checkout agreement (and later the funded agreement) offline (`NOTES/GOLIVE_1216.md` P3).

---

## Owner Setup Checklist (In Order)

### Step 1 — Provision the Chicago-Area Windows VPS and Record the Windows Version

- **Action:**
  1. Only after **Precondition 1** (checking Lucid's checkout and funded-account agreements for any VPS or remote-host clause) passes, provision a **Windows VPS in the Chicago area** (provider-neutral; owner Q1 decision, 16 Dec 2026 ~11:03; `NOTES/FASTEVAL50K_STATE.md:141-142`).
  2. Exact Windows edition/build running on `a7-max` and NinjaTrader `8.1.9.1`'s official minimum Windows version requirement (including Windows Server vs. desktop editions) are **`unknown`** in the project files (`NOTES/GOLIVE_1216.md` I1, U4). Check NinjaTrader's published system requirements directly before installing.
  3. Confirm both agreement checks are complete before provisioning. If either agreement is unavailable, the VPS condition remains unresolved. Recheck the funded agreement upon upgrade.
  4. **Uptime, updates, and RDP session persistence (VPS adaptation):**
     - Physical power/UPS/hardware sleep-hibernate settings (local PC power-plan/UPS checks): **not applicable on a VPS** (datacenter power and network uptime are host-managed).
     - Because `FastEval50K` trades overnight (Strategy 6 slot `17:00–08:30 CT`, `bot/impl_v41/FastEval50K.cs:24,37-38`), configure Windows Update / active hours so the VPS does not auto-reboot during Sunday 17:00 CT through Friday 16:00 CT trading hours, disable any guest-OS sleep/idle timeout if exposed, and confirm that disconnecting RDP leaves the interactive Windows user session (running NinjaTrader Desktop) active rather than logging it off (exact Windows Update / RDP session-timeout steps are **`unknown`** until the VPS Windows edition is chosen).
  5. Live single-strategy RAM requirement is **`unknown`** in the project files (`a7-max` previously hit `15.8 GB` RAM under heavy multi-chart/Analyzer/playback workloads, `NOTES/GOLIVE_1216.md` I1 citing `LOG.md:1509`).
  6. **Install official PowerShell 7 (`pwsh`) on the VPS (mandatory for `"Live helpers (Recommended)"`, see `OPEN_FOR_SESSION.md` C5):** Use the tested PowerShell 7 success path for owner helpers. Install official PowerShell 7 (`pwsh`) on Saturday and always run the emergency handoff helpers in `pwsh -NoProfile`. Keep built-in Windows PowerShell 5.1 (`powershell.exe`) for `verify_live_install.ps1` (real on-disk MVID via `ReflectionOnlyLoad`) and `sshd_config`'s `ForceCommand` (`ssh_dispatch.ps1`).
- **How to confirm:**
  - Open PowerShell on the new VPS and run `winver` (or `[System.Environment]::OSVersion.VersionString`) and `pwsh --version`. Record the Windows edition/build and PowerShell 7 version in the owner's private local notes (never commit machine/account identifiers to shareable repos, `NOTES/FASTEVAL50K_STATE.md:186`).
  - Confirm Windows Update policy will not auto-reboot mid-session, guest OS sleep/idle timeout is disabled where present, and RDP disconnect preserves the logged-in desktop session (physical UPS/sleep-hardware checks: **not applicable on a VPS**). Lock and disconnect the trading desktop when leaving it unattended. Confirm the disconnected session continues running NinjaTrader without a session-expiry logoff. Sign out unused administrative sessions. Never sign out the trading user while NinjaTrader must remain running.

---

### Step 2 — Set Windows Time Zone to Central (US) and Verify Clock Sync

- **Action:**
  1. Set Windows time zone to **`Central Standard Time`** (`(UTC-06:00) Central Time (US & Canada)`, IANA `America/Chicago`) **before** installing NinjaTrader or downloading any market data (`NOTES/FASTEVAL50K_STATE.md:11`; `NOTES/GOLIVE_1216.md` G3; `bot/impl_v41/NOTES.md:6`; `NOTES/archive/memory_claude-da2_2026-12-15/times-in-central.md:11-18`).
  2. Why this matters in code:
     - `FastEval50K` / `FastFunded50K` convert NinjaTrader bar timestamps using `TimeZoneInfo.FindSystemTimeZoneById("Central Standard Time")` (`bot/impl_v41/FastEval50K.cs:1235-1236,1343`; `bot/impl_v42/FastEval50K.cs:1813-1814`; `bot/impl_ff3/FastFunded50K.cs:1234-1235`).
     - Strategy log lines (`Note()`) stamp host local time via `DateTime.Now` (`bot/impl_v41/FastEval50K.cs:6029`), which operational checks expect in Central time (`bot/rehearsal_fe/state_eval.py:14,62`).
     - Heartbeat and execution-time checks enforce a `2`-second clock tolerance against UTC (`bot/rehearsal_fe/state_eval.py:120`; `bot/impl_v41/RECOVERY.md:243`), so Windows NTP time synchronization must be enabled.
- **How to confirm:**
  - Run in PowerShell:
    - `(Get-TimeZone).Id` -> must print `Central Standard Time`.
    - `Get-Date` -> must match current US Central time within `<= 1` second.
    - `w32tm /query /status` -> verify clock sync is active (exact Windows Time service output format on the chosen OS is `unknown` in project files).

---

### Step 3 — Install NinjaTrader `8.1.9.1` Desktop and Configure Platform Options

- **Action:**
  1. Install **NinjaTrader Desktop `8.1.9.1`** — the exact version on which `FastEval50K` and `FastFunded50K` are compiled and tested on `a7-max` (`bot/impl_v41/NOTES.md:5`; `/mnt/data/orderflox-research/notes/NT8_BACKTEST_CONVENTIONS.md:3`; `NOTES/GOLIVE_1216.md` I2, R3).
     - Exact installer download URL, installer SHA-256, and whether NinjaTrader requires any paid license tier beyond Lucid's TDV/NT access are **`unknown`** in the project files (`firm-rules/lucid-report.md:213,217`; `firm-rules/pages/lucid/notes/tradovate-prop-guide.html.txt:30-31,116-117`).
     - **Important unknown (`NOTES/GOLIVE_1216.md` I2, U5; `firm-rules/lucid-report.md:260`):** Whether Lucid / Tradovate Prop accepts NinjaTrader `8.1.9.1` is **`unknown`** until Step 5 login succeeds (or Lucid support confirms). If Lucid forces a newer 8.1.x build, stop and test/verify compilation and behavior on that build before trading real money (`NOTES/GOLIVE_1216.md` I2, R3).
  2. Complete the first NinjaTrader login (Welcome window) **by hand** — the owner types every credential directly (`NOTES/FASTEVAL50K_STATE.md:142,191`).
  3. **Before downloading any historical bars**, open NinjaTrader `Tools > Settings` and configure:
     - **General -> Time zone:** US Central (`Central Time (US & Canada)`, `America/Chicago`) (`NOTES/GOLIVE_1216.md` G3; `NT8_BACKTEST_CONVENTIONS.md:3`).
       - *Critical pitfall (`NOTES/archive/memory_claude-da2_2026-12-15/ats-ninjatrader-backtests.md:23`):* Changing NinjaTrader's time zone requires restarting NinjaTrader, and **already-cached historical data is NOT converted**. If any bars were loaded under another time zone, close NinjaTrader and move `Documents\NinjaTrader 8\db\{minute,tick,day,cache}` aside before reloading!
     - **Market data -> Merge policy:** `MergeBackAdjusted` (`NOTES/GOLIVE_1216.md` G3; `2026-12-13-results/demo_trial/STATE.md:17`; `NT8_BACKTEST_CONVENTIONS.md:3`).
     - **Strategies -> On connection loss & disable order handling (`SPD-086` checklist):** Record all five `Tools > Settings > Strategies` settings during an eligible verified-flat `16:00–16:50 CT` CME maintenance break (target Mon Dec 28, strategy disabled & verified flat; do not change settings during trading hours or without an authorized demo test):
       - **On connection loss:** expected **`Recalculate`** (`NOTES/GOLIVE_1216.md` G3; `2026-12-13-results/demo_trial/STATE.md:17`).
       - **Disconnect delay:** expected **`10 s`** (observed on `a7-max` demo; confirm observed value on `chi1`).
       - **Restart attempts and retry interval:** observed **`4 restarts within 5 minutes`** on `a7-max` demo; record actual observed values on `chi1` separately from requirements (whether exact retry numbers are required beyond `Recalculate` remains unverified in local files — note `FastEval50K` latches HOLD on genuine connection loss per `bot/impl_v41/RECOVERY.md:38-40`).
       - **Cancel entry orders when a strategy is disabled:** record actual observed setting on `chi1`.
       - **Cancel exit orders when a strategy is disabled:** expected **`OFF`** (so protective brackets remain active if a strategy disables unexpectedly); record actual observed setting on `chi1` and leave unverified platform disconnect behavior for the separate `a7-max` demo test.
     - **Multi-Provider Mode:** Whether NinjaTrader Desktop requires Multi-Provider Mode ON or OFF to add a single Tradovate prop connection on a dedicated host is **`unknown`** in local files (`firm-rules/pages/lucid/notes/tradovate-prop-guide.html.txt:31,111` states Multi-Provider Mode is required when connecting to more than one provider). Verify in Step 5.
  4. Restart NinjaTrader after saving settings (`ats-ninjatrader-backtests.md:23`).
- **How to confirm:**
  - Control Center `Help > About` displays version `8.1.9.1` (or record the exact build if Lucid requires another version and pause for verification).
  - Control Center clock matches US Central time; `Tools > Settings` confirms Time zone = Central, Merge policy = `MergeBackAdjusted`, On connection loss = `Recalculate`.
  - Folder `Documents\NinjaTrader 8\bin\Custom\Strategies\` exists (`bot/install_fe/install_fe.sh:72`).

---

### Step 4 — Complete Tradovate First Login & Market Data Agreements (Owner Only)

- **Action:**
  1. Using credentials issued by Lucid after the owner's `TDV/NT` purchase, **sign into Tradovate web first** — Lucid requires new users to sign into Tradovate before connecting from NinjaTrader (`firm-rules/lucid-report.md:213`; `NOTES/GOLIVE_1216.md` I2, P4).
  2. Complete the **CME market data subscriber agreements** in Tradovate (`NOTES/GOLIVE_1216.md` I2, P4; `firm-rules/lucid-report.md:217,229`; `firm-rules/pages/lucid/notes/tradovate-prop-guide.html.txt:86-90`).
     - Lucid's setup page states non-professional traders do not pay for the exchange data feed in the Qualification Account, whereas professional traders pay `$112/month` per exchange (`firm-rules/lucid-report.md:217`). Select the status matching the owner's actual classification (`firm-rules/lucid-report.md:229`).
     - Exact current Tradovate web URL, button labels, and CME prompt layout are **`unknown`** in local files (`firm-rules/lucid-report.md:229`).
  3. **Independent emergency kill-switch check (`NOTES/GOLIVE_1216.md` M3; `bot/impl_v41/RECOVERY.md:5,74`):** Keep Tradovate web/mobile accessible on the owner's browser or phone so the owner has an out-of-band `Cancel All` / `Flatten` path if NinjaTrader freezes or RDP drops. Do **not** submit any test order.
- **How to confirm:**
  - Tradovate web portal shows market data agreements signed/active and displays the new LucidPro $50K Evaluation account with `$50,000.00` balance, flat position, and zero orders/executions (`NOTES/GOLIVE_1216.md` P4, M3).
  - Out-of-band Flatten / Cancel All controls are located and verified accessible on Tradovate web/mobile without placing any order (`NOTES/GOLIVE_1216.md` M3).

---

### Step 5 — Add the Lucid/Tradovate Connection in NinjaTrader Desktop (Owner Only)

- **Action:**
  1. In NinjaTrader Control Center, open `Connections > configure` (`firm-rules/pages/lucid/notes/tradovate-prop-guide.html.txt:51-61`; `firm-rules/lucid-report.md:229`).
  2. Add the Lucid/Tradovate connection and enter the Lucid-issued credentials **directly by hand** (`NOTES/FASTEVAL50K_STATE.md:142,191`; `NOTES/GOLIVE_1216.md` P4). Agents never see, read, or store these credentials.
     - Exact provider dropdown entry, gateway/environment name, and resulting `liveConnection.Options.Name` string inside NinjaTrader `8.1.9.1` for Lucid's `TDV/NT` credentials are **`unknown`** until the owner connects (`NOTES/GOLIVE_1216.md` I2; `firm-rules/lucid-report.md:229`).
  3. Connect to the new Lucid/Tradovate connection only. Do **not** configure or connect the owner's personal brokerage account (`NOTES/FASTEVAL50K_STATE.md:190`; `NOTES/GOLIVE_1216.md` C3).
- **How to confirm:**
  - Control Center `Connections` status indicator turns **green / Connected** (`firm-rules/pages/lucid/notes/tradovate-prop-guide.html.txt:66`).
  - This also tests `NOTES/GOLIVE_1216.md` U5 (whether NT `8.1.9.1` is accepted by Lucid/Tradovate Prop).
  - Control Center `Accounts` tab shows **only** the intended Lucid evaluation account with `$50,000.00` USD cash (`CashValue`), and **never** a plain-numeric personal account (`NOTES/FASTEVAL50K_STATE.md:190`; `NOTES/GOLIVE_1216.md` P5). Privately verify the issued Lucid account name is **not** plain-numeric (`^[0-9]+$`) AND note yes/no (without sharing the account name) whether it starts with `DEMO` or `Sim` (case-insensitive). Stop for numeric or local test accounts. Apply the matching reviewed C10 case before transfer per `SATURDAY_RUN.md` Step 15.
  - Control Center `Positions`, `Orders`, and `Executions` tabs are all empty (`0` rows) (`NOTES/GOLIVE_1216.md` P5 Stage 1).
  - Live `MNQ 03-27` bid/ask/last quotes tick normally (`firm-rules/pages/lucid/notes/tradovate-prop-guide.html.txt:69-70`) — on Saturday 19 Dec (weekend market close), defer this live-tick confirmation until after CME's expected Sunday 20 Dec `17:00 CT` reopen (`SATURDAY_RUN.md` Step 23).

---

### Step 6 — Load Sufficient `MNQ 03-27` One-Minute History for All Strategy Indicators

- **What the strategy code requires (exact figures from `bot/impl_v41/FastEval50K.cs`, `bot/impl_v42/FastEval50K.cs`, `bot/impl_ff3/FastFunded50K.cs`):**

  | Component | Data Series | Exact Code Requirement | Code Source | Effect if Short |
  |---|---|---|---|---|
  | **Primary & secondary series** | Primary `MNQ 03-27`, `1-minute`, `Last`; strategy adds secondary `59-minute`, `Last` in `State.Configure` | `BarsPeriodType.Minute`, `Value == 1`, `MarketDataType.Last`; `AddDataSeries(BarsPeriodType.Minute, 59)`; `BarsRequiredToTrade = 20`, `MaximumBarsLookBack = TwoHundredFiftySix` | `impl_v41:1177,1184,1228,1255,3712-3713`; `impl_v42:1755,1762,1806,1833,4437-4438`; `impl_ff3:1178,1185,1227,1254,3823-3824` | `ready = false` (nothing traded) or `Validate()` HOLD |
  | **VORB (`VorbBar`) — binding maximum** | Primary `1-minute` | **`HistoryLength = 120` complete valid cash sessions** (plus current session and `CurrentBar >= 15`). Each valid session must contain the `23:01 UTC` reference bar (`utc.Hour == 23 && utc.Minute == 1 && utc.Date.AddDays(1) == vDate`), **every single 1-minute bar from `08:31 CT` (`CashFirst = 511`) through `15:00 CT` (`CashLast = 900`) — all 390 consecutive cash minutes with zero gaps** (`minute != lastCashMinute + 1` blocks the session), and `openingHigh > openingLow`. Shortened/holiday sessions (`sessionEnd <= 15:00 CT`) and gapped sessions do **not** count toward the 120. | `impl_v41:1118,3396-3409,3418,3435-3447,3746`; `impl_v42:1696,4471`; `impl_ff3:1119,3857`; `prop-firm-plan-2026-12-02.md:102,130` | VORB suppresses all signals (`history.Count == HistoryLength` false) and startup logs `warning: VORB needs 120 full cash sessions` |
  | **Sizing Yardstick (`NewBotDay` / `cashRanges`)** | Primary `1-minute` (`08:31–15:00 CT` cash range) | **Minimum `10` prior sessions with cash bars** (`cashRanges.Count >= 10`) to produce a finite positive `yardstick`; **full steady-state window = last `20` cash sessions** (`Math.Min(20, cashRanges.Count)` median). | `impl_v41:53-57,1431,1440-1449,1798-1800,3747`; `impl_v42:2018-2027,4472`; `impl_ff3:1453-1461,3858` | Below 10 ranges: `yardstick = NaN`, **all** entries skipped (`entry skipped: account, time or yardstick unavailable`), startup logs `warning: no sizing until 10 cash ranges are loaded` |
  | **Strategy 6 (`OnStrategy6Bar`, Eval night slot only)** | Secondary `59-minute` | Hard gate `t >= 20` (**at least `21` 59-minute bars**, ~1 ETH session) before emitting signals; computes `PFE(Per=6, Smooth=12)`, `DStoch(14)` on PFE, and `DStoch(10)` on price (each using `EMA(3)` smoothing, which warms up well inside the 120+ sessions loaded for VORB). Exact minimum calendar days for floating-point EMA parity is `unknown` separately in code. | `impl_v41:1141-1168,1238-1239,3340-3365`; `impl_v42:1816-1817,4068`; `impl_ff3:1237-1238,3453` (S6 disabled in funded preset 11, `GOLIVE_1216.md` G1/G2) | Below 21 secondary bars: no Strategy 6 signals |
  | **VBreak2 (`VBreak2Bar`, midday slot)** | Primary `1-minute` | **At least `1` prior complete ETH session** starting cleanly at `17:01 CT` (`elapsed == 1`) with `vbHigh > vbLow` (`priorRanges.Count >= 1` for `vbAtr`), plus complete 30-minute intraday buckets (`VbBarMinutes = 30`). | `impl_v41:1130-1139,3506-3532`; `impl_v42:1708-1710,4239-4245`; `impl_ff3:3624-3630` | `vbAtr <= 0` or `!vbValid`: no VBreak2 signals |

- **Operational loading requirement:** Load **`300` calendar days or more** (`Load Data Based On = Days`, `Days to load = 300`, `bot/rehearsal_fe/fp_1_configure_v18.py:38-39`; `NOTES/GOLIVE_1216.md` G3; `prop-firm-plan-2026-12-02.md:102,130,201`). 300 calendar days (~200+ trading days) gives sufficient headroom above 120 full cash sessions to absorb weekends, holidays, early closes, and occasional 1-minute feed gaps.
- **Unknown on Tradovate/CQG historical depth:** Whether Lucid's Tradovate/CQG feed serves `>= 300` calendar days of back-adjusted `MNQ 03-27` 1-minute bars (yielding `>= 120` complete unblocked cash sessions) is **`unknown`** until tested on the live host (`NOTES/GOLIVE_1216.md` I1, G3).
- **Action:**
  1. Open a temporary chart of `MNQ 03-27`, `Minute 1`, `Last`, `Trading hours = <Use instrument settings>`, `Break at EOD = True`, `Load data based on = Days`, `Days to load = 300` (`bot/rehearsal_fe/fp_1_configure_v18.py:32-39`). Wait for historical download to complete.
  2. Close the temporary chart after inspecting data depth so no stray chart remains open.
- **How to confirm:**
  - Temporary chart loads bars back ~300 calendar days with Central session boundaries (`17:01–16:00 CT`, `NT8_BACKTEST_CONVENTIONS.md:10,14-15`) and smooth back-adjusted roll transitions (`MergeBackAdjusted`).
  - Definitive confirmation comes during the empty-schedule observation start (`INSTALL_LIVE.md`, Section 6): the strategy's `LogSettings()` line reports `cash sessions 120, ranges <N >= 20>` with **neither** `warning: VORB needs 120 full cash sessions` **nor** `warning: no sizing until 10 cash ranges are loaded`, and `live on` reports a positive finite `yardstick` (`bot/impl_v41/FastEval50K.cs:3698,3744-3747`; `bot/impl_v42/FastEval50K.cs:4423,4469-4472`). If `cash sessions < 120`, stop and resolve historical backfill before enabling real entries.

---

### Step 7 — Verify Session Template, Rollover Table, and `Calculate=OnBarClose`

- **Action:**
  1. Open `Tools > Trading Hours` and inspect **`CME US Index Futures ETH`**: confirm normal sessions run `17:00–16:00 CT` (Sunday–Friday, daily break `16:00–17:00 CT`, `NT8_BACKTEST_CONVENTIONS.md:14-15`) and verify upcoming holiday early closes (specifically **Dec 24, 2026**, `NOTES/GOLIVE_1216.md` C7.4, P6; `prop-firm-plan-2026-12-02.md:251`) are listed in the template.
     - *Why:* `Validate()` requires both series to use matching templates containing `"US Index Futures ETH"` (`bot/impl_v41/FastEval50K.cs:3731-3734`; `bot/impl_v42/FastEval50K.cs:4456-4459`). Also, Strategy 6 and VBreak2 do **not** suppress entries on shortened sessions — they rely solely on NinjaTrader's template `sessionEnd` (`NOTES/GOLIVE_1216.md` C7.4, P6).
  2. Open `Tools > Instruments` -> `MNQ`: confirm default Trading Hours is `CME US Index Futures ETH`, Tick size = `0.25`, Point value = `2`, and rollover table has **`MNQ 03-27`** active from `2026-12-14` (`bot/impl_v41/FastEval50K.cs:1255,3724,6017-6025`; `NOTES/GOLIVE_1216.md` G3; `prop-firm-plan-2026-12-02.md:99,255`).
  3. On every strategy row (configured in `INSTALL_LIVE.md`), keep **`Trading hours = <Use instrument settings>`**, **`Break at EOD = True`**, and **`Calculate = On bar close` (`Calculate.OnBarClose`)** (`bot/rehearsal_fe/fp_1_configure_v18.py:36-37,42`; `bot/impl_v41/FastEval50K.cs:1176,3710,3714`; `NOTES/GOLIVE_1216.md` G3).
- **How to confirm:**
  - `Tools > Instruments > MNQ` shows `CME US Index Futures ETH`, `0.25` tick, `2` point value, and active expiry `03-27`.
  - During the empty-schedule observation start (`INSTALL_LIVE.md`), strategy log confirms `Calculate=OnBarClose`, `trading hours CME US Index Futures ETH / CME US Index Futures ETH`, `tick=0.25, point value=2`, and `active contract True` (`bot/impl_v41/FastEval50K.cs:3672,3699,3742,3744`).

---

### Step 8 — Check NinjaTrader's Order Confirmation Setting

- **What the files show:**
  - When NinjaTrader's global **Order Confirmation** setting is enabled (as on `a7-max`), checking `Enabled` on a strategy opens a modal `"Order Confirmation"` dialog reading:  
    `"Although you have order confirmation enabled, orders generated by a strategy will be submitted without confirmation."` (`bot/rehearsal_fe/conf_ok.py:8,11`; `2026-12-13-results/demo_trial/STATE.md:23-24`).
  - **Critical operational behavior:**
    1. Strategy-generated orders submit **without confirmation** regardless of this setting (`bot/rehearsal_fe/conf_ok.py:8`).
    2. **While the modal `"Order Confirmation"` popup remains open, the strategy does NOT start** (`2026-12-14-fast-pass/HANDOVER_1215_evening.md:87`), and it blocks disabling the row until dismissed (`HANDOVER_1215_evening.md:132`).
    3. On `a7-max`, Order Confirmation was kept **ON** and `"Don't show again"` was left unchecked (`2026-12-13-results/demo_trial/STATE.md:24`), which preserves a confirmation guard on manual Control Center orders at the cost of clicking `OK` once at every strategy enable.
  - Exact menu label for toggling Order Confirmation inside NinjaTrader `8.1.9.1` `Tools > Settings` is **`unknown`** in local files until verified on the VPS.
  - **Owner decision in force (16 Dec ~19:55, Q5):** **`"Keep ON (Recommended)"`** — Order Confirmation stays **ON** (leave `"Don't show again"` unchecked); the owner clicks `OK` once whenever enabling the strategy row.
- **Action:**
  - Verify in NinjaTrader `Tools > Settings` that Order Confirmation is **ON** and `"Don't show again"` is unchecked per Q5 `"Keep ON (Recommended)"`. **Do NOT enable any strategy row on Saturday to test the popup.**
- **How to confirm:**
  - Confirm Order Confirmation is saved **ON** in `Tools > Settings` and `Strategies` tab remains at `0` rows on Saturday. Later, during the deferred Stage 1 empty-schedule observation start (`INSTALL_LIVE.md`), click `OK` on the `"Order Confirmation"` popup right after checking `Enabled`, confirm no modal dialog remains open, and confirm `DataLoaded` + `watchdog started` appear in Output/log (`demo_trial/STATE.md:24`; `HANDOVER_1215_evening.md:87`).

---

### Step 9 — Enforce Strict Host Isolation (No Other Strategies or Accounts)

- **Action:**
  1. **No other accounts:** Connect **only** the active LucidPro account (evaluation during eval; funded after upgrade). Never connect the owner's personal live brokerage account, never use any account whose name is a plain number (`NOTES/FASTEVAL50K_STATE.md:190`; `NOTES/GOLIVE_1216.md` C3), and never select or run `DEMO`, NinjaTrader's built-in `Sim101`, or Playback test rows on the live host (`NOTES/FASTEVAL50K_STATE.md:142` — `a7-max` stays the test machine; see also `OPEN_FOR_SESSION.md` C10).
  2. **No other strategies or competing accounts:**
     - Lucid strictly prohibits cross-account and cross-firm hedging on correlated instruments (MNQ/NQ/MES/ES) (`firm-rules/lucid-report.md:183`; `NOTES/GOLIVE_1216.md` P2). Run **one** MNQ/NQ/MES/ES prop bot at a time.
     - `FastEval50K` and `FastFunded50K` audit account-wide `Orders`, `Executions`, `Positions`, and `CashValue`; any other strategy or manual trade on the same account triggers `unexplained account history` or `unexplained cash difference` HOLD (`bot/impl_v41/RECOVERY.md:50,163`; `2026-12-13-results/demo_trial/STATE.md:27`; `prop-firm-plan-2026-12-02.md:136`).
  3. **No legacy or third-party strategy files:** Do **not** install legacy `FastPass50K.cs` (it acquires an independent lock from `FastEval50K`, `bot/impl_v41/RECOVERY.md:15`), `OpenVORB.cs`, ATS strategies, forward-capture charts, paper-test indicators, or vendor license keys (`C:\ats\secret\...`) on the live host (`NOTES/FASTEVAL50K_STATE.md:186-187`; `NOTES/GOLIVE_1216.md` I1).
- **How to confirm:**
  - Control Center `Connections`: only the single Lucid/Tradovate connection is configured and connected.
  - Control Center `Accounts` tab: lists only the active LucidPro account (no plain-numeric account).
  - Control Center `Strategies` tab: `0` rows before `INSTALL_LIVE.md`, and exactly `1` strategy row after setup (the single active bot on the active Lucid account).
  - `verify_live_install.ps1` (after install) reports `legacy_fastpass_source_present: no`, `matching_bot_source_count: 1`, `state_plain_numeric_stem_present: no`, and `state_demo_stem_present: no`.

---

### Step 10 — Configure Restricted Read-Only Access for an Agent (OpenSSH, Owner-Installed Key)

> **Owner decision in force (16 Dec 2026 ~11:03, `OPEN_QUESTIONS.md` Q2; 16 Dec ~18:20, Q3 `"Slot + morning checks (Recommended)"`; `NOTES/GOLIVE_1216.md` I4, M1):** `"Restricted read-only SSH (Recommended)"` — an owner-installed key on the VPS, with a read-only allowlist of commands (`ssh_dispatch.ps1`) for the agent. This is the chosen route (no longer optional); complete this step before live use.

- **Action (configure restricted read-only OpenSSH on the Chicago-area Windows VPS):**
  - Pattern reference on `a7-max`: Windows OpenSSH Server with key-only authentication (`ssh -o BatchMode=yes -i <key> -o UserKnownHostsFile=<known_hosts> <user>@<host>`, `/mnt/data/orderflox-research/scratch-009b0163-backup/a7/run.sh:7-8`; `NOTES/archive/memory_claude-da2_2026-12-15/overnight-ninjatrader-run.md:17`). Exact `sshd_config`, Windows firewall rules, and restricted-shell (`ForceCommand`) syntax for the chosen VPS Windows edition are **`unknown`** in the project files — verify against Microsoft's Windows OpenSSH documentation on the VPS.
  - **Required security controls:**
    1. Owner installs OpenSSH Server and installs the agent's public key directly on the VPS (key-only; disable password login).
    2. Use a dedicated non-administrator Windows user (standardized username: **`livewatch_ro`**, with no RDP/desktop logon) with the owner-controlled forced command `ssh_dispatch.ps1` placed in an admin-writable folder outside `Documents\NinjaTrader 8\` (standardized path: **`C:\ats-live\`**, holding only `verify_live_install.ps1`, `live_state_read.ps1`, and `ssh_dispatch.ps1`; keep the owner's emergency handoff tools in a separate folder **`C:\ats-owner-tools\`** inaccessible to `livewatch_ro`). Accept only the exact requests `verify`, `state FastEval50K [offset]`, and `state FastFunded50K [offset]` (where optional `offset` is a non-negative integer line offset `0` or `[1-9][0-9]{0,7}`). Configure `sshd_config`'s `ForceCommand` with `powershell.exe -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "C:\ats-live\ssh_dispatch.ps1"` and owner-fixed arguments substituting the real `<trading_user>` and pinned evaluation target `-VerifyBot "FastEval50K" -VerifyBuild "v45" -VerifySha256 "6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a"` (never leave literal `<BUILD>` or `<PIN_SHA256>`, which causes `ssh_dispatch.ps1` to exit `125` `REFUSED: dispatcher misconfigured`; this configures the verifier pin only and does **not** install v45 on Saturday). Reject all other requests, arguments, and interactive sessions. Never evaluate or echo client-supplied command text. Disable PTY, forwarding, and file-transfer access. Protect `C:\ats-live\` (`ssh_dispatch.ps1`, `verify_live_install.ps1`, `live_state_read.ps1`), key configuration, and parent directories against modification by `livewatch_ro`. Grant read-only NTFS access to `C:\Users\<trading_user>\Documents\NinjaTrader 8\bin\Custom\Strategies\`, `NinjaTrader.Custom.dll`, and strategy state folders (`FastEval50K\` and `FastFunded50K\` — shared read only; never open `.lock` or `.manual.gate`), and **no** access to `C:\ats-owner-tools\`, `db\NinjaTrader.sqlite`, NinjaTrader `log\`, credentials, desktop, or any NinjaTrader write permissions. *(Host-side NTFS check: verify on Saturday that `live_state_read.ps1`'s `Assert-UnlinkedPath` ancestor traversal works under `livewatch_ro`'s ACLs without `error=unexpected_failure`; see `OPEN_FOR_SESSION.md` C5.)* Use the verified script hashes from the selected C10 manifest.
    3. Restrict SSH port access via the VPS security group / firewall and Windows Firewall to the owner's management host (or VPN) only (exact firewall/security-group interface is **`unknown`** until the VPS is provisioned).
- **What restricted read-only access allows:**
  1. Running `verify_live_install.ps1` to confirm pinned source SHA-256, compiled DLL build text and namespace, DLL timestamp/hash/MVID, and masked state-folder inventory (`INSTALL_LIVE.md`, Section 8).
  2. Running `live_state_read.ps1` via `ssh_dispatch.ps1` (`state FastEval50K [offset]` / `state FastFunded50K [offset]`): performs non-blocking shared reads of the single live account record, advancing heartbeat samples, hashes, NinjaTrader process state, clock, and log since the given line offset, replacing the account stem, raw account name, and user/state paths with `LIVE` / safe tokens on the VPS so local `live_eval.py` evaluates privately and reports only one-line status (`LIVE OK` / `LIVE ATTENTION`) without printing account names or log lines (`NOTES/GOLIVE_1216.md` M1, I4; `NOTES/FASTEVAL50K_STATE.md:188-189`).
- **What restricted read-only access does NOT allow:**
  1. Reading, typing, or storing any NinjaTrader, Lucid, Tradovate, or Windows credentials (`NOTES/FASTEVAL50K_STATE.md:191`; `NOTES/GOLIVE_1216.md` P4).
  2. Viewing raw account names, account numbers, balances, statements, or raw NinjaTrader log lines (`NOTES/FASTEVAL50K_STATE.md:188-189`; `NOTES/GOLIVE_1216.md` I4).
  3. Placing, editing, deleting, or compiling strategy `.cs` files or `NinjaTrader.Custom.dll`, or editing `<stem>.txt`, `.lock`, `.manual.gate`, or `.manual` files (note: creating a `.manual` switch is a write action and is **excluded** from read-only access; `NOTES/GOLIVE_1216.md` M2).
  4. Running desktop UI automation (`job.sh`, `ntui`, `pywinauto`), enabling/disabling strategy rows, cancelling orders, closing positions, or purchasing/resetting accounts (`NOTES/FASTEVAL50K_STATE.md:190-191`; `NOTES/GOLIVE_1216.md` I4, M3).
- **How to confirm:**
  - On the VPS, confirm OpenSSH Server is running (`(Get-Service sshd).Status -eq 'Running'`) and password authentication is disabled.
  - **On Saturday 19 Dec (pre-install — before any strategy `.cs` is placed or compiled):**
    - `verify` must run `verify_live_install.ps1` and return sanitized **`RESULT: FAIL`** (exit `1`) with zero paths or account strings. Require `source_exists: no`, `failed_check: source_missing` and `unexpected_matching_source_count` in both cases. With no DLL expect `dll_missing`. With an existing unrelated NinjaTrader DLL expect `dll_missing_build_text`, `unexpected_matching_bot_build_texts_count` and `dll_missing_namespace`. Stop for other results. **Do NOT install a bot on Saturday to get `PASS`** (if exit `125` `REFUSED: dispatcher misconfigured` occurs, fix the `sshd_config` paths/arguments).
    - `state FastEval50K` and `state FastFunded50K` must run `live_state_read.ps1` under `powershell.exe` and return sanitized `protocol=live_state_read.v1`, `error=state_dir_missing` (exit `1`) with zero paths/usernames (if `error=unexpected_failure` occurs, check Windows PowerShell 5.1 / NTFS ancestor permissions before relying on `live_watch`; see `OPEN_FOR_SESSION.md` C5).
  - **Later, after authorized install & Stage 1 start (`INSTALL_LIVE.md`):** `verify` returns `RESULT: PASS` (exit `0`), and `state FastEval50K` (and valid numeric offset) returns `LIVE`-masked payload (exit `0`).
  - Confirm all other requests, invalid offsets, interactive sessions, file transfers, and forwarding are denied (`REFUSED: disallowed request`, exit `126`, or SSH refusal). Check effective NTFS permissions locally as owner without attempting writes to live directories. Keep agent access disabled until these restrictions are confirmed.

---

### Step 11 — Configure Private Backups

> **Owner decision in force (16 Dec ~19:55, Q6):** **`"Snapshots + local copy (Recommended)"`** — weekend VPS disk snapshots with NinjaTrader stopped, plus an encrypted local off-VPS copy of the `FastEval50K\` / `FastFunded50K\` state folders and the Lucid agreements.

- **Action:**
  1. Follow the stopped-NinjaTrader backup discipline used on `a7-max` (`/mnt/data/orderflox-research/scratch-009b0163-backup/a7/.backup_nt.ps1:1-7`): **never** copy or edit live NinjaTrader DB/state files while NinjaTrader is running (`docs/RECOVERY.md` §5); check `Get-Process NinjaTrader -ErrorAction SilentlyContinue` returns nothing first.
  2. **Apply Q6 `"Snapshots + local copy (Recommended)"`** (directly attaching a physical external drive to a VPS is N/A):
     - **Weekend VPS disk snapshots (with NinjaTrader stopped):** Take a baseline stopped-NT VPS disk snapshot on Saturday 19 Dec and repeat on a weekend stopped-NT cadence (covering the baseline `Documents\NinjaTrader 8\` tree and OS/tool state).
     - **Encrypted local off-VPS copy:** Keep an encrypted local copy on owner-controlled storage outside the VPS (and outside any git repository) of:
       - `Documents\NinjaTrader 8\FastEval50K\` and (later) `FastFunded50K\` state folders (`<stem>.txt`, `.log`, `.txt.heartbeat`, `.lock`, `.manual.gate`, `.v8` backups, and archived folders from completed/reset accounts — copied once created and after every eval end / payout).
       - Offline copies of Lucid's accepted checkout agreement, the reviewed/accepted LucidPro Funded Account Agreement, and Lucid's 14 Dec written automation chat replies (`NOTES/GOLIVE_1216.md` P1, P3; `prop-firm-plan-2026-12-02.md:171`).
       - Installed pinned `.cs` source files and each install's recorded SHA-256, DLL hash, and loaded module ID.
     - For any copied archive (e.g., `robocopy <src> <dst> /E /COPY:DAT`), verify source vs. backup file count and byte count match.
  3. **Privacy boundary (`NOTES/FASTEVAL50K_STATE.md:186-191`):** Keep all live-host backups in private owner-only storage — **never** commit `NinjaTrader.sqlite`, raw NinjaTrader logs, unmasked strategy state/log files, or credentials to any git repository or shared folder.
- **How to confirm:**
  - With NinjaTrader closed (`Get-Process NinjaTrader -ErrorAction SilentlyContinue` returns empty), take the baseline stopped-NT VPS disk snapshot and create the initial encrypted local off-VPS copy (Lucid checkout/funded agreements, 14 Dec chat replies, and later the `FastEval50K\` / `FastFunded50K\` state folders), verifying matching file count and total bytes for any copied archive (`.backup_nt.ps1:5-7`).
  - Confirm backup storage is outside any git repository and inaccessible to `livewatch_ro`.

### Weekday Fleet readiness

- **Mon–Fri, 08:00–08:25 CT**. Leave NT8 running between ordinary sessions with `EnableNight=False`. Verify that `\Microsoft\Windows\UpdateOrchestrator\Reboot_AC` is **Disabled**, confirm `connection confirmed` for each active alias and check for zero `HOLD` events. This checklist retires SPD-092. Continue to observe planned shutdowns and stopped backups.
- **Before enabling trading on Jan 4 (SPD-091)**, preserve all prior Fleet evidence, including saved cursors. While flat and stopped, [reconcile each account and its saved Fleet history (line 114)](../../impl_fleet/README.md#L114), accounting for missed closes and any changed `runTag`. For every active alias, verify the strategy build and source SHA-256 pins and confirm `history.tradeDate = "2027-01-04"`. The inclusive `off_until` setting only silences alerts. It leaves Fleet history unchanged.
- **At 08:31 CT**, verify `FLEET OK morning` before relying on pulse, including Jan 4. Investigate a missing or failing verdict even if Telegram is silent.
- **Any outage with actual or possible exposure** requires immediate independent Tradovate web verification of the position, every working order and protection. Follow [RECOVERY §4](RECOVERY.md#broker-or-server-outage-during-an-open-trade). Escalate at 60 seconds without recovery. Establish exclusive authority before any residual close and reconcile before restart. Do not wait for pulse.
