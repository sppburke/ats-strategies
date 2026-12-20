# Prop Firm → Algorithm & Deployment Mapping (Canonical Reference)

**Last updated:** Saturday, December 19, 2026  
**Purpose:** Single unambiguous source of truth mapping every approved prop firm, account tier, execution feed, VPS host, NinjaTrader 8 strategy binary, C# namespace, state directory, Fleet v2 alias prefix, key parameter overrides, and qualification gate — **so accounts and strategies are NEVER mixed up.**

---

## 1. Master Prop-Firm → Algorithm Mapping Table

All four strategies trade **MNQ (`03-27` / active front-month)** on **1-minute `Last` bars (`CME US Index Futures ETH`, `MergeBackAdjusted`)**, daytime **`VORB` (`08:45–10:30 CT`, flat `11:15 CT`) + `VBreak2` (`11:30–14:15 CT`, flat `14:30 CT`)**, with **overnight Strategy 6 OFF**, **`SafetyFlat = 15:05 CT`**, shortened-day guard, and Stage-2 bounded unverified entry-debit exit allowance.

All four strategies compile cleanly together into a **single shared `NinjaTrader.Custom.dll`** with **zero class, namespace, state-folder, or log-banner collisions**.

| Prop Firm & Account Plan | Phase | Execution Feed & VPS Host | **EXACT NinjaTrader Strategy Class** | Build & Preset | Exact Source File & SHA-256 | C# Namespace & NT8 State Folder | Key Rule & Parameter Overrides | Fleet v2 Alias Prefix | Status |
|---|---|---|---|---|---|---|---|---|---|
| **Lucid Trading — LucidPro `$50K`** *(DLL OFF, up to 5 funded)* | **Eval** | Tradovate / ChartVPS `chi1` (Chicago) | **`FastEval50K`** | **`v46`** (`FundedVersion=10`) | `FastEval50K/v46/FastEval50K.cs`<br>`5b1eeadf99b771da44828f0d9e945f31c9588bd2c77bdc9becd233f556282a6c` | `FastEval`<br>`Documents\NinjaTrader 8\FastEval50K\` | `ProfitTarget=3025`, `MaxMicros=40` (`1` in Stage 2), `AbandonBelowRoom=300`, `EnableNight=false`, 1-day pass, 0% consistency, news OK | `lucid_e1`..`lucid_e5` | **DEPLOYED & ARMED** for Mon Dec 21 (`v46` single-account pipeline **FROZEN**) |
| **Lucid Trading — LucidPro `$50K`** *(DLL OFF, up to 5 funded)* | **Funded** | Tradovate / ChartVPS `chi1` (Chicago) | **`FastFunded50K`** | **`v7`** (`Preset 11`) | `FastFunded50K/v7/FastFunded50K.cs`<br>`86acbce5f91cd02e378b7a3e63e9a51ae24f9e2ebe20a55caaa89fec76f1f4ff` | `FastFunded`<br>`Documents\NinjaTrader 8\FastFunded50K\` | `MaxMicros=40`, `7.5%→10%` room risk, `fDayCap=$300` (40% consistency), `$2,100` buffer + `$2,000` reserve, 20%-room `fMin1` cap | `lucid_f1`..`lucid_f5` | **STAGED & REVIEWED** (install after Account #1 passes Eval) |
| **Boxcar Trading — BoxcarPrime `$50K`** *(DLL OFF, up to 5 funded, `$1.00/RT`)* | **Eval** | **Rithmic** / FREE Boxcar Chicago VPS `chi2` | **`FastEval50K`** *(same binary — 1-for-1 economic match!)* | **`v46`** (`FundedVersion=10`) | `FastEval50K/v46/FastEval50K.cs`<br>`5b1eeadf99b771da44828f0d9e945f31c9588bd2c77bdc9becd233f556282a6c` | `FastEval`<br>`Documents\NinjaTrader 8\FastEval50K\` | Exact same economic rules as LucidPro (`$3K` target, `$2K` EOD MLL, 1-day pass, 40 micros, `15:45 CT` cutoff). **Requires independent Rithmic Stage-2 fee/ID/OCO qualification** (`chi2` separate host!) | `boxcar_e1`..`boxcar_e5` | **READY FOR WAVE 2** (after Lucid Account #1 Gate 1) |
| **Boxcar Trading — BoxcarPrime `$50K`** *(DLL OFF, up to 5 funded, `$1.00/RT`)* | **Funded** | **Rithmic** / FREE Boxcar Chicago VPS `chi2` | **`FastFunded50K`** *(same binary — 1-for-1 economic match!)* | **`v7`** (`Preset 11`) | `FastFunded50K/v7/FastFunded50K.cs`<br>`86acbce5f91cd02e378b7a3e63e9a51ae24f9e2ebe20a55caaa89fec76f1f4ff` | `FastFunded`<br>`Documents\NinjaTrader 8\FastFunded50K\` | Exact same funded rules (`$2K` EOD MLL lock `+$100`, 40% consistency, `$52,100` buffer, 40 micros). Keep R\|Trader Pro kill switch ready (NT8 Rithmic OCO is local!) | `boxcar_f1`..`boxcar_f5` | **READY FOR WAVE 2** (after Boxcar Eval pass + Rithmic qualification) |
| **MyFundedFutures (`MFFU`) — Rapid EOD `$50K`** *(one-time fee, 30% eval cons, 4d min, 30 micros, up to 3 funded)* | **Eval** | Tradovate / dedicated `chi3` (or isolated NT8) | **`FastEval50K_MFFU`** *(MFFU-ONLY OPTIMIZED BOT)* | **`v1`** (`FundedVersion=10`) | `FastEval50K_MFFU/v1/FastEval50K_MFFU.cs`<br>`59a9a43d2e413b71938dd3080dca6797f538bb6602a0e4de7111a8edf154db28` | `FastEvalMffu`<br>`Documents\NinjaTrader 8\FastEval50K_MFFU\` | **`MaxMicros=30`** (hard-refused `>30`), **`EvalRiskFrac=0.25`**, **`DailyTargetCap=875`** (live `150–890`), **`DailyEntryStop=650`** (modeled & confirmed), **`MaxEntriesPerSlot=1`**, `ProfitTarget=3035`, `AbandonBelowRoom=300`, `SafetyFlat=15:05 CT` (clears `15:10 CT`), hard-refuses `Funded=true` | `mffu_e1`..`mffu_e3` | **BUILT, REVIEWED & VERIFIED OFFLINE** (Wave 3 after Gate 1) |
| **MyFundedFutures (`MFFU`) — Rapid EOD `$50K`** *(0% funded cons, uncapped daily payouts, 30 micros, Tier-1 news ban ±2 min)* | **Funded** | Tradovate / dedicated `chi3` (or isolated NT8) | **`FastFunded50K_MFFU`** *(MFFU-ONLY OPTIMIZED & COMPLIANT BOT)* | **`v1`** (`Preset 21`) | `FastFunded50K_MFFU/v1/FastFunded50K_MFFU.cs`<br>`6838974c59c3c5e052f36531a8c9803f41c43142d0d24c32f269a9c51baa020e` | `FastFundedMffu`<br>`Documents\NinjaTrader 8\FastFunded50K_MFFU\` | **`MaxMicros=30`** (hard-refused `>30`), **`fDayCap=$0` (UNCAPPED!)**, `7.5%→10%` room risk, `fReserve=$1,500` above `$2,100` buffer, **MANDATORY Tier-1 news blackout (`EnforceTier1NewsBlackout=true`, `Pad=5m`, 56 built-in 2026–2027 FOMC/CPI/NFP releases, flattens `12:55 CT`, fail-closed calendar expiry `2027-12-31`)** | `mffu_f1`..`mffu_f3` | **BUILT, REVIEWED & VERIFIED OFFLINE** (Wave 3; Stage 1 must confirm MFFU `$0` vs `$50K` CashValue) |
| **FundedNext — Rapid Pro `$50K`** *(up to 5 funded; conditional on written copy-trading/fast-pass ToS OK)* | **Eval / Funded** | Tradovate or CQG / `chi1` or `chi3` | **`FastEval50K`** (Eval)<br>**`FastFunded50K`** (Funded) | **`v46`** / **`v7`** | Same exact hashes as LucidPro (`5b1eeadf...` / `86acbce5...`) | `FastEval` / `FastFunded` | 1-day pass, `$3K` target, `$2K` EOD MLL, 40 micros, `15:10 CT` flat (`SafetyFlat=15:05 CT` clears), 40% funded consistency | `fundednext_e1`..`e5`<br>`fundednext_f1`..`f5` | **CONDITIONAL WAVE 2b** (requires written ToS approval first) |
| **Tradeify (`$300K` / `$150K`)** *(§6.6 exclusive algorithm ownership)* | **DO NOT RUN MNQ** | Dedicated isolated host (future `chi4`) | **NONE YET** *(MNQ & all four `Fast*` bots strictly forbidden!)* | — | — | — | **BANNED from running any `FastEval*` / `FastFunded*` MNQ bot.** Reserved solely for an exclusive non-MNQ strategy (e.g., `MGC` only if future sleeve passes all 6 promotion gates) | *(blocked in Fleet v2)* | **DEFERRED / RESEARCH ONLY (`$0` spent)** |

---

## 2. Why MFFU Has Dedicated Optimized Bots While BoxcarPrime Shares LucidPro's Binaries

### BoxcarPrime `$50K` → Reuses `FastEval50K v46` & `FastFunded50K v7` Directly
- **Economic rules are a 1-for-1 match** with LucidPro `$50K`: `$3,000` eval target, `$2,000` EOD MLL, `DLL OFF` option, 1-day pass (`0%` eval consistency), `40` max micros, `40%` funded consistency, `$52,100` funded buffer, `15:45 CT` cutoff, news allowed, `$1.00/RT` MNQ commissions, personal bots allowed.
- **Differences are strictly broker/feed operational (Rithmic on FREE Boxcar Chicago VPS `chi2`), NOT strategy-logic:**
  1. Run on a **separate host (`chi2`)** because NT8 allows only 1 Rithmic connection per desktop instance and Rithmic cannot share an account registry with Lucid Tradovate.
  2. Run independent **Stage-2 1-micro fee & order-ID calibration** (`VerifiedRoundTurn=-1`) — **never transplant Lucid's 4-component Tradovate cash-only assumption** to Rithmic (`FLEET_V2.md` §4.3).
  3. Keep **R\|Trader Pro kill switch** ready and test disconnect behavior before scaling because **NT8 simulates Rithmic OCO brackets locally** (unlike CQG/Tradovate server-side OCO).

### MyFundedFutures (`MFFU`) Rapid EOD `$50K` → Requires `FastEval50K_MFFU v1` & `FastFunded50K_MFFU v1`
Running unmodified `FastEval50K v46` or `FastFunded50K v7` on MFFU Rapid EOD `$50K` would **violate MFFU rules AND destroy expected value**:

1. **MFFU Eval Optimization (`FastEval50K_MFFU v1`, verified on exact 1-min MNQ `2019–2026` at `$2.90/RT`):**
   - MFFU Rapid EOD Eval enforces **30% consistency (`max_day <= $900` for `$3,000` target)**, **4-day minimum**, and **`30` max micros** (not 40!).
   - Unmodified `FastEval50K v46` aims for `$3,000` in 1 trade → `47.0%` of OOS runs overshoot `$900/day`, blowing up the required pass target and collapsing OOS pass rate to **`9.7%` (`$1,703/pass`)**.
   - **`FastEval50K_MFFU v1`** (`EvalRiskFrac=0.25`, `DailyTargetCap=875`, `DailyEntryStop=650`, `MaxEntriesPerSlot=1`, `ProfitTarget=3035`, `MaxMicros=30`) raises pass rate **6.4×** and cuts expected cost/pass by **84%**:

   | Strategy on MFFU Rapid EOD `$50K` Eval (`$2.90/RT`, `$165` fee) | IS Pass (`2019–2023`) | OOS Pass (`2024–2026`) | OOS Cost / Pass | OOS Med Days | OOS Days > `$900` |
   |---|---:|---:|---:|---:|---:|
   | Unmodified `FastEval50K v46` (no cap, `rf=1.0`) | `8.0%` | `9.7%` | `$1,703` | `7d` | `47.0%` |
   | **`FastEval50K_MFFU v1` (optimized defaults)** | **`55.6%`** | **`61.8%`** | **`$267`** | **`19d`** | **`0.0%`** |

   - Confirmed in standalone C# 2,670,437-bar replay (`2019–2026`, 2,666 trades): **43/74 accounts passed (58.1%)**, max `30` micros, **0 account-days over `$900`** (max single day `$882.0`).

2. **MFFU Funded Optimization & Compliance (`FastFunded50K_MFFU v1`, Preset 21):**
   - **Rule Compliance (CRITICAL):** MFFU Rapid Sim-Funded **strictly prohibits holding open positions or working orders within `±2 min` of Tier-1 news** (`FOMC Statements`, `FOMC Minutes` at `13:00 CT` — right inside `VBreak2`'s `11:30–14:30 CT` window! — plus `CPI` and `NFP` at `07:30 CT`).
     - `FastFunded50K_MFFU v1` ships with **56 official 2026–2027 Fed/BLS CT timestamps**, blocks entries `12:54–13:05 CT` / `07:24–07:35 CT`, shortens `liveExitDeadline` to **`12:55 CT`** (3 full minutes ahead of MFFU's `12:58 CT` restriction), and fails closed (`HOLD`) after `NewsScheduleValidThrough` (`2027-12-31`).
     - Verified on 2,670,437-bar C# replay: **48/48 prohibited FOMC holds eliminated → 0**.
   - **Removing Lucid's `$300` Consistency Choke (`fDayCap = 0`):** MFFU Rapid EOD Funded has **0% consistency** and **uncapped daily payouts** above the `$2,100` buffer (`$500` min, `$500` fresh net on repeats, 90% split). Removing Lucid's `$300` cap boosts mean kept payouts by **`+13.8%` IS (`$5,918 → $6,735`) / `+18.4%` OOS (`$4,524 → $5,357`)** at `$2,000` reserve (and `+16.8%` IS at `$1,500` reserve) while staying well below MFFU's `$10,000` single-day auto-Live threshold (largest OOS single day `< $2,500`).

---

## 3. Five-Layer Anti-Mixup Protection (How Zero Account/Algo Mixups Are Enforced)

1. **Separate Filenames, Classes & Namespaces:** `FastEval50K` (`FastEval`), `FastFunded50K` (`FastFunded`), `FastEval50K_MFFU` (`FastEvalMffu`), `FastFunded50K_MFFU` (`FastFundedMffu`). All four compile cleanly together without symbol collisions.
2. **Separate NinjaTrader State Directories & Record Presets:**
   - `Documents\NinjaTrader 8\FastEval50K\` (`mode=evaluation`, `FundedVersion=10`)
   - `Documents\NinjaTrader 8\FastFunded50K\` (`mode=funded`, `FundedVersion=11`)
   - `Documents\NinjaTrader 8\FastEval50K_MFFU\` (`mode=evaluation`, `FundedVersion=10`)
   - `Documents\NinjaTrader 8\FastFunded50K_MFFU\` (`mode=funded`, `FundedVersion=21`)
3. **Hard In-Strategy Startup Refusals:**
   - `FastEval50K_MFFU` refuses `Funded=true`, `MaxMicros > 30`, and live `DailyTargetCap` outside `$150–$890`.
   - `FastFunded50K_MFFU` refuses `MaxMicros > 30`, `EnforceTier1NewsBlackout=false`, `NewsBlackoutPadMinutes < 3`, malformed `ExtraNewsBlackouts`, and expired `NewsScheduleValidThrough`.
4. **Hard Fleet v2 Enforcement (`tools/impl_fleet/`, BOTH Windows & Linux):**
   - `lucid_e*` / `boxcar_e*` / `fundednext_e*` → **ONLY** `FastEval50K v46` (`FundedVersion=10`, `MaxMicros <= 40`).
   - `lucid_f*` / `boxcar_f*` / `fundednext_f*` → **ONLY** `FastFunded50K v7` (`FundedVersion=11`, `MaxMicros <= 40`).
   - `mffu_e*` → **ONLY** `FastEval50K_MFFU v1` (`FundedVersion=10`, `MaxMicros <= 30`).
   - `mffu_f*` → **ONLY** `FastFunded50K_MFFU v1` (`FundedVersion=21`, `MaxMicros <= 30`, 4-line `MFFU Tier-1 news:` startup check).
   - Any cross-firm, wrong-phase, wrong-preset, wrong-feed, or over-micros configuration fails closed immediately.
5. **Host & Pipeline Isolation:**
   - **Monday Dec 21 Account #1 (`chi1`, `LucidPro $50K`)** runs exclusively on the **frozen single-account `v46` pipeline** (`livewatch_ro`, `C:\ats-live\`, `tools/impl_livewatch/`, `tools/impl_vpskit/vps_bundle_v46/`).
   - Multi-account **Fleet v2** (`fleetwatch_ro`, `C:\ats-fleet\`, `tools/impl_fleet/`) is completely isolated and NEVER touches Monday's frozen pipeline; it activates only via an owner-controlled flat/stopped migration after Gate 1.

---

## 4. Pre-Live Qualification Gates Before Activating Each New Firm

| Firm | Mandatory Pre-Live Gates |
|---|---|
| **LucidPro `$50K` (Account #1 — LIVE READY)** | Sun Dec 20 `17:05 CT` Stage 1 dry check → Mon Dec 21 `08:20 CT` Stage 2 (1 micro, verify `<= $2.90/RT`) → Mon `11:20`/`14:35 CT` auto-Stage 3 (`MaxMicros=40`) → Wed Dec 23 `16:15 CT` holiday switch-off. |
| **BoxcarPrime `$50K` (Wave 2)** | 1. Separate free Boxcar Chicago VPS (`chi2`) + Fleet v2 (`fleetwatch_ro`).<br>2. Independent Stage-1 dry observation & Stage-2 1-micro Rithmic fee/order-ID calibration (`$1.00/RT` published).<br>3. Verify R\|Trader Pro manual kill switch & disconnect/rollover handling (local OCO). |
| **MFFU Rapid EOD `$50K` (Wave 3)** | 1. Dedicated host/NT8 (`chi3`) + Fleet v2 (`mffu_*` aliases).<br>2. Install **`FastEval50K_MFFU v1`** (Eval) and verify 30-micro limit & `15:05 CT` flat in Stage 1/2.<br>3. Before enabling **`FastFunded50K_MFFU v1`** live: confirm in Stage 1 whether MFFU Tradovate reports `$50,000` or `$0` `CashValue`, verify `12:55 CT` FOMC flatten timing, and maintain manual owner override rule if NT8 ever restarts with `recoveryRequired=1` on a Tier-1 news day. |
| **FundedNext Rapid Pro `$50K` (Wave 2b)** | Written ToS confirmation permitting daytime `VORB + VBreak2` automation and same-owner copying before purchase. |
