# Prop Firm → Algorithm & Deployment Mapping (Canonical Reference)

**Last updated:** Thursday, December 24, 2026 (`v49`/`v10`/`MFFU v3` Live Reliability & Telemetry Upgrade — Issue #7 + Issue #30 + Issue #32 concurrent Phase 2 & 3 research unlock + Issue #33 telemetry fidelity, trading-hours Fleet pulse alerts `SPD-114`, `FPX` model-exit parity `SPD-116`, stop/exit latency & backfill `SPD-117`, plain-log reconciliation `SPD-107`, workstation disk `SPD-111`, blocked-signal parity `SPD-119`, separate sim/live Gate D provenance `SPD-105`, and morning-start / Jan 4 runbooks `SPD-094`/`SPD-113`)

**Issue #7, December 23, 2026.** `SPD-072` bounded lock retry + `EvidenceContention`, `SPD-074` structured `BarGap` telemetry with `barMinute`, `SPD-003` NT8 priority/start-time/logical-CPU telemetry, `SPD-075` exact sequential model path, and `v48+` live execution calibration.

**Purpose:** Single unambiguous source of truth mapping every approved prop firm, account tier, execution feed, VPS host, NinjaTrader 8 strategy binary, C# namespace, state directory, Fleet v2 alias prefix, key parameter overrides, and qualification gate — **so accounts and strategies are NEVER mixed up.**

---

## 1. Master Prop-Firm → Algorithm Mapping Table

All strategies trade **MNQ (`03-27` / active front-month)** on **1-minute `Last` bars (`CME US Index Futures ETH`, `MergeBackAdjusted`)**, daytime **`VORB` (opening range `08:30–08:45 CT`, signal evaluations `09:00–10:15 CT`, flat `11:15 CT`) + `VBreak2` (signal evaluations `11:30–14:00 CT`, flat `14:30 CT`)**, with **overnight Strategy 6 OFF**, **`SafetyFlat = 15:05 CT`**, shortened-day guard, and Stage-2 bounded unverified entry-debit exit allowance.

*(Paths in the table below are relative to `FastEval50K-FastFunded50K/` inside each mirrored repository.)*

All four strategy families compile cleanly together into a **single shared `NinjaTrader.Custom.dll`** with **zero class, namespace, state-folder, or log-banner collisions**.

| Prop Firm & Account Plan | Phase | Execution Feed & Dedicated VPS Host (1 Firm / Host) | **EXACT NinjaTrader Strategy Class** | Build & Preset | Exact Source File & SHA-256 | C# Namespace & NT8 State Folder | Key Rule & Parameter Overrides | Fleet v2 Alias Prefix | Status |
|---|---|---|---|---|---|---|---|---|---|
| **Lucid Trading — LucidPro `$50K`** *(DLL OFF, up to 5 funded)* | **Eval** | Tradovate / ChartVPS `chi1` (Chicago) | **`FastEval50K`** | **`v46`** (Mon Stage 1/2, FROZEN)<br>**`v48`** (live active Stage 3)<br>**`v49`** (`SPD-072` bounded `TryRead` + `SPD-074` `BarGap`, signal-identical, Issue #7) | `FastEval50K/v46/FastEval50K.cs`<br>`5b1eeadf99b771da44828f0d9e945f31c9588bd2c77bdc9becd233f556282a6c`<br>`FastEval50K/v48/FastEval50K.cs`<br>`ded1f9519b9795c679b5c1f9176dcd513b31622b69ec0a0c01319e051942bd89`<br>`FastEval50K/v49/FastEval50K.cs`<br>`19f303254050d648421d947725f1afb75aa24c0152e5c4f69fdf7fc02cd1e557` | `FastEval`<br>`Documents\NinjaTrader 8\FastEval50K\` | `ProfitTarget=3025`, `MaxMicros=40`, **`VerifiedRoundTurn=1.00`**, **`CashOnlyEntryPerMicro=0.50`** *(live-verified `$1.00/RT` across 5 micros!)*, `AbandonBelowRoom=300`, `EnableNight=false` | `lucid_e1`..`lucid_e5` | **STAGE 3 LIVE on `v48`**; **`v49` READY FOR POST-HOLIDAY BREAK** (`189` groups, `4,183` asserts, `0` diffs across `191,297`-bar parity; first eligible break `Mon Dec 28 16:00–16:50 CT`) |
| **Lucid Trading — LucidPro `$50K`** *(DLL OFF, up to 5 funded)* | **Funded** | Tradovate / ChartVPS `chi1` (Chicago) | **`FastFunded50K`** | **`v7`** (frozen baseline)<br>**`v9`** (archived)<br>**`v10`** (`SPD-072` + `SPD-074`, signal-identical, Preset 11, Issue #7) | `FastFunded50K/v7/FastFunded50K.cs`<br>`86acbce5f91cd02e378b7a3e63e9a51ae24f9e2ebe20a55caaa89fec76f1f4ff`<br>`FastFunded50K/v9/FastFunded50K.cs`<br>`73b31987e23ed6ad9ca891d40e271a368dd4f0b0fcd5bfa98a81b097bc3d29de`<br>`FastFunded50K/v10/FastFunded50K.cs`<br>`36717c41b2e26fbca647dfa76a8cf75c90bac2580b44ddfb85bfff57b56896a8` | `FastFunded`<br>`Documents\NinjaTrader 8\FastFunded50K\` | `MaxMicros=40`, `VerifiedRoundTurn=1.00`, `CashOnlyEntryPerMicro=0.50`, `7.5%→10%` room risk, `fDayCap=$300` (40% consistency), `$2,100` buffer + `$2,000` reserve, 20%-room `fMin1` cap | `lucid_f1`..`lucid_f5` | **`v10` VERIFIED** (`194` groups, `4,182` asserts, `0` diffs across `191,297`-bar parity; install via `impl_promote` after Eval pass) |
| **Boxcar Trading — BoxcarPrime `$50K`** *(DLL OFF, up to 5 funded, `$1.00/RT`)* | **Eval / Funded** | **Rithmic** / FREE Boxcar Chicago VPS `chi2` | **`FastEval50K`** (Eval)<br>**`FastFunded50K`** (Funded) | **`v49`** (Eval)<br>**`v10`** (Funded, Preset 11) | Same verified `v49` / `v10` binaries (`19f30325...` / `36717c41...`) | `FastEval` / `FastFunded` | 1-for-1 economic match with LucidPro (`$3K` target, `$2K` EOD MLL, 1-day pass, 40 micros, `15:45 CT` cutoff). **Requires independent Rithmic Stage-2 fee/ID/OCO qualification on `chi2`!** Keep R\|Trader Pro kill switch ready (local OCO) | `boxcar_e1`..`e5`<br>`boxcar_f1`..`f5` | **READY FOR WAVE 2** (after Lucid Account #1 Stage 3 clean run) |
| **MyFundedFutures (`MFFU`) — Rapid EOD `$50K`** *(one-time fee, 30% eval cons, 4d min, 30 micros, up to 3 funded)* | **Eval** | Tradovate / dedicated `chi4` | **`FastEval50K_MFFU`** *(MFFU-ONLY OPTIMIZED BOT)* | **`v2`** (archived)<br>**`v3`** (`SPD-072` + `SPD-074`, signal-identical, `FundedVersion=10`, Issue #7) | `FastEval50K_MFFU/v3/FastEval50K_MFFU.cs`<br>`64aac0e38b115e1216d6d12c434cfcafecd69c13d01e20e425596183cd04ea38` | `FastEvalMffu`<br>`Documents\NinjaTrader 8\FastEval50K_MFFU\` | **`MaxMicros=30`** (hard-refused `>30`), **`EvalRiskFrac=0.25`**, **`DailyTargetCap=875`** (live `150–890`), **`DailyEntryStop=650`** (modeled & confirmed), **`MaxEntriesPerSlot=1`**, `ProfitTarget=3035`, `SafetyFlat=15:05 CT`. Confirm 4-day min & 30% cons on MFFU dashboard before funded cutover | `mffu_e1`..`mffu_e3` | **`v3` VERIFIED** (`155` groups, `3,795` checks, `0` diffs across `191,297`-bar parity; Wave 3) |
| **MyFundedFutures (`MFFU`) — Rapid EOD `$50K`** *(0% funded cons, uncapped daily payouts, 30 micros, Tier-1 news ban ±2 min)* | **Funded** | Tradovate / dedicated `chi4` | **`FastFunded50K_MFFU`** *(MFFU-ONLY OPTIMIZED & COMPLIANT BOT)* | **`v2`** (archived)<br>**`v3`** (`SPD-072` + `SPD-074`, signal-identical, `Preset 21`, Issue #7) | `FastFunded50K_MFFU/v3/FastFunded50K_MFFU.cs`<br>`8df0641a48c8bf18d94925cc79533b122af7b2eef608119a9e40cc5302798a4b` | `FastFundedMffu`<br>`Documents\NinjaTrader 8\FastFunded50K_MFFU\` | **`MaxMicros=30`**, **`fDayCap=$0` (UNCAPPED!)**, `7.5%→10%` room risk, `fReserve=$1,500` above `$2,100` buffer, **MANDATORY Tier-1 news blackout (`Pad=5m`, 56 built-in 2026–2027 FOMC/CPI/NFP releases, live flatten `12:55 CT`, fail-closed expiry `2027-12-31`)**. Verify broker-side flatness & `$0` vs `$50K` CashValue before live | `mffu_f1`..`mffu_f3` | **`v3` VERIFIED** (`187` groups, `4,380` checks, `0` diffs across `191,297`-bar parity; Wave 3) |
| **FundedNext — Rapid Pro `$50K`** *(up to 5 funded; conditional on written ToS OK)* | **Eval / Funded** | Tradovate or CQG / dedicated unoccupied host (`chi5`) | **`FastEval50K`** (Eval)<br>**`FastFunded50K`** (Funded) | **`v49`** / **`v10`** | Same verified `v49` / `v10` binaries (`19f30325...` / `36717c41...`) | `FastEval` / `FastFunded` | Strategy rules match Lucid/Boxcar (`$3K` target, `$2K` EOD MLL, 40 micros, `15:10 CT` flat); payout cadence, caps & termination rules are governed separately by FundedNext Rapid Pro terms | `fundednext_e1`..`e5`<br>`fundednext_f1`..`f5` | **CONDITIONAL WAVE 2b** (requires written ToS approval + dedicated host first) |
| **Tradeify (`$300K` / `$150K`)** *(§6.6 exclusive algorithm ownership)* | **DO NOT RUN MNQ** | Dedicated isolated host (future `chi3`) | **NONE YET** *(MNQ & all `Fast*` bots strictly forbidden!)* | — | — | — | **BANNED from running any `FastEval*` / `FastFunded*` MNQ bot.** Reserved solely for an exclusive non-MNQ strategy only if future sleeve passes all 6 gates | *(blocked in Fleet v2)* | **DEFERRED / RESEARCH ONLY (`$0` spent)** |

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
   - **Removing Lucid's `$300` Consistency Choke (`fDayCap = 0`):** MFFU Rapid EOD Funded has **0% consistency** and **uncapped daily payouts** above the `$2,100` buffer (`$500` min, `$500` fresh net on repeats, 90% split). Removing Lucid's `$300` cap lifts mean kept payouts by **`+13.8%` IS (`$5,918 → $6,735`) / `+18.4%` OOS (`$4,524 → $5,357`)** at `$2,000` reserve (note: the deployed Preset 21 `$1,500` reserve trades `-2.9%` OOS vs the Lucid `$2,000` reference in exchange for `+16.8%` IS and faster initial payout unlocking; optimizer modeled `12:54 CT` exit vs live `12:55 CT` strategy flatten, still 3 full minutes before MFFU's `12:58 CT` restriction) while staying well below MFFU's `$10,000` single-day auto-Live threshold.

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
   - `lucid_e*` / `boxcar_e*` / `fundednext_e*` → **ONLY** `FastEval50K v49` (`FundedVersion=10`, `MaxMicros <= 40`; `v48` remains active on `chi1` until first eligible post-holiday break).
   - `lucid_f*` / `boxcar_f*` / `fundednext_f*` → **ONLY** `FastFunded50K v10` (`FundedVersion=11`, `MaxMicros <= 40`).
   - `mffu_e*` → **ONLY** `FastEval50K_MFFU v3` (`FundedVersion=10`, `MaxMicros <= 30`).
   - `mffu_f*` → **ONLY** `FastFunded50K_MFFU v3` (`FundedVersion=21`, `MaxMicros <= 30`, 4-line `MFFU Tier-1 news:` startup check).
   - Any cross-firm, wrong-phase, wrong-preset, wrong-feed, or over-micros configuration fails closed immediately.
5. **Host & Pipeline Isolation:**
   - Monday's 41 frozen `v46` single-account artifacts (`tools/impl_livewatch/`, `tools/impl_vpskit/vps_bundle_v46/`, `FastEval50K/v46/`, `FastFunded50K/v7/`) remain 100% byte-identical and untouched.
   - Stage 3 (`MaxMicros=40`, `v47` + `$1.00/RT` / `$0.50` single-debit cash-only) deploys on **Fleet v2** (`fleetwatch_ro`, `C:\ats-fleet\`, `tools/impl_fleet/`) starting in Monday's `16:00–16:50 CT` CME break.

---

## 4. Pre-Live Qualification Gates Before Activating Each New Firm

| Firm | Mandatory Pre-Live Gates |
|---|---|
| **LucidPro `$50K` (Account #1 — LIVE READY)** | Sun Dec 20 `17:05 CT` Stage 1 dry check (`v46`, verify `active contract True`, `ranges >= 20`, pin loaded MVID, apply `livewatch_ro` ACL) → Mon Dec 21 `08:20 CT` Stage 2 (`v46`, `MaxMicros=1`, Edit-existing-Row-0) → stopped-NT Trade #1 reconciliation (`vps_live_reconcile.py`, ceiling `<= $2.90/RT`) → **HOLD `MaxMicros=40` until `FastEval50K v47` (fixing Lens 4 B1 multi-fill timed exit + B5 stop-room fee sizing) is compiled during Mon `16:00–16:50 CT` break** → Stage 3 (`v47`) → Wed Dec 23 `16:15 CT` holiday switch-off. Tuesday Dec 22 fallback wakes (`08:25`, `11:20`, `14:35 CT`) cover any 0-trade Monday. |
| **BoxcarPrime `$50K` (Wave 2)** | 1. Separate free Boxcar Chicago VPS (`chi2`) + Fleet v2 (`fleetwatch_ro`).<br>2. Install **`FastEval50K v47`** / **`FastFunded50K v8`**, run independent Stage-1 dry observation & Stage-2 1-micro Rithmic fee/order-ID calibration (`$1.00/RT` published).<br>3. Verify R\|Trader Pro manual kill switch & disconnect/rollover handling (local OCO). |
| **MFFU Rapid EOD `$50K` (Wave 3)** | 1. Dedicated host/NT8 (`chi4`) + Fleet v2 (`mffu_*` aliases).<br>2. Install **`FastEval50K_MFFU v1`** (`050e3146...`) and verify 30-micro limit, `15:05 CT` flat, and `$1.90/RT` fee in Stage 1/2; confirm 4-day minimum & 30% consistency on MFFU dashboard before funded cutover.<br>3. Before enabling **`FastFunded50K_MFFU v1`** (`174a85bd...`) live: confirm in Stage 1 whether MFFU Tradovate reports `$50,000` or `$0` `CashValue`, verify `12:55 CT` FOMC flatten timing, and maintain attended broker-side flatness verification on Tier-1 news days. |
| **FundedNext Rapid Pro `$50K` (Wave 2b)** | Written ToS confirmation permitting daytime `VORB + VBreak2` automation and same-owner copying + dedicated unoccupied host (`chi5`) before purchase. |

---

## 5. Offline Research & Bit-Exact C# Parity Harness

**Active Phase-1 exclusive focus, alpha-first research architecture, & standing deployment authority (`2026-12-25`).** Active strategy research is locked exclusively to **Phase 1 LucidPro `$50,000` (`DLL_OFF`) MNQ** (beating `FastEval50K v48 + FastFunded50K v9`), prioritizing **trading-strategy alpha** (`strategy-research` on the physically separated `2019–2023` real MNQ development slice via `--dev-train`, freezing winners via `REGISTRATION.sha256` for the lead's private `2024–2026-07-31` unseen exam in `strategy-portfolio`, keeping fleet staggering and payout-policy tuning strictly secondary downstream). Launch new Stage-1 research workers via `--phase phase1 --dev-train --runner multicodex --concurrency 2` (generic, unpinned `multicodex exec` running Codex Astra 6.3 Ultra via launcher defaults, up to `2` simultaneous orthogonal research agents; `--runner claude` / `--runner claude-da` remain supported in code when needed; zero new `agy-neon-xhigh` launches; one serialized sweep slot `HARNESS_SWEEP_SLOTS=1`; Slot `11` reserved for off-hours Forensic). Pre-staged Phase 2 (`boxcar`, `combined`, `mffu`) and Phase 3 (standalone `MES`, `MGC`) infrastructure stays dormant in code ready for instant owner-directed switching; Phase 4 remains locked. Under `AGENTS.md` standing deployment authority (`2026-12-24`), verified engine/execution-speed/logging/reliability upgrades preserving bit-exact identical trading signals and financial risk auto-deploy after dev-cycle, review, and clean CI during verified-flat CME breaks, while objectively better verified trading strategies, sleeves, sizing rules, or fleet/payout policies auto-deploy during flat CME breaks strictly after clearing all statistical/forward, stress, exact-zero-ruin, candidate-specific Gates A–D parity, independent two-model-family review, clean CI, and staged rollout gates. Research sandboxes (`sandbox.sh`) retain zero deployment authority and the Phase-1 holdout veto stays sealed (`registry.unlock_holdout`).

All offline strategy research, optimization, and execution-parity verification runs in the top-level generic harness `research-harness/` (method & agent playbook `research-harness/PLAYBOOK.md`, usage guide `research-harness/README.md`). The `FastEval50K v48` + `FastFunded50K v9` suite is installed there as its first production pack (`research-harness/packs/mnq_fast50k/`, decision report `research-harness/packs/mnq_fast50k/reports/V1_DECISION_REPORT.md`, review `FastEval50K-FastFunded50K/reviews/R177_research_harness_v1.md`):
- **Bit-Exact Verification:** Gate A (`PASS`, `0` diffs across `373,760` fields), Gate B (`PASS`, live Windows NT8.1.9.1 `v48` + `v9` on `a7-max`, `0` diffs across `3,542` eval trades, `3,110` funded trades, `44` payouts, and `4` exception markers), Gate C (`PASS`), Gate D (`PASS` cache / `UNCALIBRATED` `0/30` live `v48` fills).
- **V1 Study Verdicts (`B=1000`, `36,431` hash-chained trials):** Keep `FastFunded50K v9` (`0.20/fixed_$400`) unmodified (**Q2: `KEEP`**), keep baseline payout/reserve policy `fixed_2000_r500` (**Q1: `INSUFFICIENT_EVIDENCE`**), and hold live execution calibration (`execution_physics.v1`: pooled `entry`/`exit` preferring model-relative `exitVsExpectedTicks` when finite, fixed 30-signal cadence, per-slot/per-size `>= 10` finite-contributor sufficiency, clock-bounded `<= 50 ms` fill latency; broker-simulated fills only — real-money live accounts require their own separate 30-fill count and independent provenance and are never pooled with simulated fills) at `UNCALIBRATED` until `>= 30` distinct verified `v48+` fills (`FastEval50K >= v48`, `FastFunded50K >= v9`, `MFFU >= v2`) accumulate (**Q3: `INSUFFICIENT_EVIDENCE`**, break-even `8.2 / 11.3` ticks/RT on `unadj_dev`).
