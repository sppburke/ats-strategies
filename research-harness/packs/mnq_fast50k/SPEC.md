# V1 Local Research & C# Parity Harness Specification (`SPEC.md`)

**Version:** 2.1 (Finalized — All 6 Independent Reviewers + Main Agent Converged)  
**Date:** 2026-12-22  
**Workspace:** `/mnt/data/ats-strategies-backtests/2026-12-22-research-harness` (`$WS`)  
**Language Policy:** Python 3.12 + Numba 0.65 (research core) + `.NET 8.0.428` Roslyn direct compile (unmodified C# parity gate). **No Rust in V1.**

---

## 1. Mission & Hard Scope Lock

Build a lean, reuse-first V1 harness (~3 engineering days) answering **strictly** the three highest-dollar 90-day questions for our MNQ `VORB + VBreak2` prop program (`FastEval50K v48` + `FastFunded50K v9` on LucidPro `$50K` DLL OFF and BoxcarPrime `$50K` DLL OFF):

1. **Q1 — Payout & Reserve Policy (`$0` C# deploy required):** Resolve retained reserve (`$0`, `$1,000`, `$2,000`, dynamic `P1=$0 / P2–P4=$1,000 / P5=$0`) and minimum request size (`$500`, `$1,000`, `$1,500`, `$2,000`, `max_cap`) under LucidPro's hard 5-payout cap, `39%` tax escrow, 2-business-day settlement lag, payout reconciliation downtime, optional `5×$100` qualifying days, and first-payout scaling gate.
2. **Q2 — Stuck Funded Account Trap (`<= 2` monotonic degrees of freedom):** First decompose exact `v9` era-by-era VORB/VBreak2 freeze, recovery, and `<$400` retirement behavior (correcting the prior `$1,125` premise: `v9` caps VORB risk at `$200`, making the 20% `fMin1` freeze threshold **`$1,000` max**, `$485–$840` in 2020–2023). Then evaluate scale-invariant `fMin1_max_room_frac` × `stuck_room_policy` across both eras at causal half-edge.
3. **Q3 — Execution Cost Sensitivity & Calibration Scaffold:** Quantify 12-month after-tax bank-settled cash sensitivity across separate Track-1 all-in friction (`$1.00–$3.30/RT`) and Track-2 (`$1.00/RT` + `0–12` tick ladder + `26`-tick VORB p90 tail rung) anchored to Jan–May 2026 causal nanosecond TBBO latency bands, adopting R173's operational thresholds (pause `> 10` ticks/RT, stop `> 15` ticks/RT) and marking live calibration `UNCALIBRATED` until `N >= 30` distinct verified `v48` fills arrive.

**Explicitly Out of Scope (V1):** Rust ports, `.ncd` decoder vendoring (`ncd_bars.py`), non-MNQ / multi-instrument engines (including disqualified `bars2/NQ_m1.parquet`), Sleeve #3, VORB limit-order trading strategies, 1-second early-fire triggers, overnight Strategy 6 (except legacy `v3` `nt_chain_2.csv` Gate A anchor), intraday `LucidScale` DLL ON, MFFU / FundedNext simulation logic, unused V2 schema keys, SQLite `.backup` parsing (deferred until `N >= 30`), and `fDayCap` / `CostPerMicro` micro-tweaks.

---

## 2. Minimal Architecture & Reuse Layout

Direct adaptation of battle-tested repo components (`impl_mffu_eval_v1/tests/Stub.cs` unmodified, trimmed `impl_ff5/offline-ff4/Driver.cs`, Numba kernels adapted from `sig_vorb.py`/`vbreak2_py.py`/`twin.py`/`funded.py`/`drift_audit.py`). Six clean Python modules, zero `.csproj`/NuGet bloat, everything inside `$WS`:

```text
$WS/
├── RULES.md                    # Verbatim Section 1 safety & isolation rules
├── DISCOVERY.md                # Phase 0 ground-truth receipts
├── SPEC.md / PLAN.md           # Frozen spec & execution plan (SHA-256 pinned)
├── HANDOFF_TO_LIVE_OPS.md      # Phase 4 research proposal (zero deploy authority)
├── scripts/
│   ├── sandbox.sh              # Kernel-enforced cgroup + bwrap + quarantine-mask wrapper
│   ├── run_csharp_parity.sh    # Offline Roslyn csc.dll compile + Gate A replay (v3, v5, v48, v9)
│   └── gate_b_a7max.sh         # Pre/post-flight checked a7-max NT8 Strategy Analyzer + BarDump wrapper
├── vendor/                     # Read-only copies + vendor/MANIFEST.sha256 (verified every run)
│   ├── Stub.cs                 # Verbatim copy of impl_mffu_eval_v1/tests/Stub.cs (unmodified)
│   ├── FastPass50K_v3.cs       # Legacy eval anchor -> nt_chain_2.csv
│   ├── FastFunded50K_v5.cs     # Legacy funded anchor -> funded_chain_v11.csv
│   ├── FastEval50K_v48.cs      # Production eval (unmodified, SHA ded1f951...)
│   ├── FastFunded50K_v9.cs     # Production funded (unmodified, SHA 73b31987...)
│   └── refs/                   # nt_chain_2.csv, funded_chain_v11.csv, funded_payouts_v11.csv
├── csharp/
│   └── Driver.cs               # Trimmed ~180-line real-bar replay adapter (#if V3 / V5 / V48 / V9)
├── configs/firms/              # Versioned, dated JSON firm specs (V1 active firms ONLY)
│   ├── lucidpro_50k_dll_off.json
│   └── boxcarprime_50k.json
├── src/harness/
│   ├── data.py                 # Pinned CME half-day table, bar loaders (+60s UTC shift, <2026-08-01Z, anomaly drop), bars.bin writer
│   ├── signals.py              # Causal Numba VORB + VBreak2 + yardstick (opt-in S6 for v3 anchor only)
│   ├── sim_core.py             # Three-ledger Numba engine (Ledger 1 parity + precomputed Ledger 2/3 synchronized fleet)
│   ├── stats.py                # Paired circular block bootstrap, max-t/Romano-Wolf selection control, causal half-edge, trial ledger
│   ├── tbbo.py                 # One-time chunked TBBO window slicer, burst L1 depletion, SPD-032/011 fixtures, drift_latest reader
│   └── studies.py              # Pre-registered Q1, Q2, Q3 runners + Gate A–D scorecard & decision report generator
├── tests/                      # Parallel unittest suite inside sandbox.sh
├── inputs/drift_latest.json    # Read-only snapshot copied before sandboxing
├── ledger/trials.jsonl         # Hash-chained append-only trial ledger (seeded with 36,288 + 92 prior trials)
└── reports/                    # Gate A–D scorecards & V1_DECISION_REPORT.md
```

---

## 3. Four Independently Reported Verification Gates

Every gate reports an explicit status (`PASS`, `FAIL`, `BLOCKED_AWAITING_NT8_EXPORT`, `BLOCKED_HOST_LOAD`, or `UNCALIBRATED`). Missing evidence NEVER reports `PASS`.

### Gate A — Algorithmic Equivalence (Unmodified C# ↔ Python/Numba on Identical Bars)
- **Compilation & Driver:** Direct offline Roslyn (`csc.dll -langversion:7.3 -warnaserror+ -deterministic+ -optimize+`) referencing unmodified `vendor/Stub.cs` and unmodified vendored strategies. `csharp/Driver.cs` (adapted from `impl_ff5/offline-ff4/Driver.cs`) compiles 4 thin `-define:` targets (`V3`, `V5`, `V48`, `V9`) without modifying a single byte of strategy source:
  - Reads `bars.bin` whose per-session `endpoint` (`915`, `930`, `1140`, `1155`, or `1380`) comes strictly from Python's pinned CME half-day table (`data.py`) — fed directly into `Bars.End` (which `Stub.SessionIterator.ActualSessionEnd => b.End` already returns; zero C# JSON parser duplication!).
  - Preserves 59-minute secondary series playback (`sec = Math.Min(end, 59 * ((m + 58) / 59))`) required for `v9`'s `secondaryClose == sessionEnd` completion check (`FastFunded50K.cs:2684`).
  - Cancels pending `X` (`exits != Exits`) as well as pending `E` (`entries != Enters`) on truncated-session rollover.
  - Explicitly inspects post-`Terminated` `fundedRunFailed == false`, `completedAnalyzerRange == true`, and the exact `FastFunded50K: funded range COMPLETE, ...` line (including a negative unit test proving incomplete settlement exits non-zero!). Omits MVIDs from written reports.
- **Exact Zero-Diff Assertions (Historical Anchors Separated from Live `v48`/`v9`):**
  1. **Driver Mechanical Anchors:**
     - `v3` (`FastPass50K_v3.cs`) on raw `MNQ_m1.parquet` (`through 2026-12-08`) matches `nt_chain_2.csv` on **`3,853 / 3,853` rows** (`0` field diffs).
     - `v5` (`FastFunded50K_v5.cs`, Preset 11, `FundedEndDate=2026-12-08`, `FundedDataExceptions=2020-09-10,2020-09-11,2020-10-23,2025-08-29`) on raw `MNQ_m1.parquet` matches `funded_chain_v11.csv` (`3,173` trades) + `funded_payouts_v11.csv` (`45` payouts, `$110,612.00`, `0` diffs across all 12 shared trade fields + 4 payout fields + 4 exception markers + exact completion line).
  2. **Production Bot C# ↔ Python Parity (`0` diffs):**
     - `v48` (`EnableNight=false, ProfitTarget=3025, AbandonBelowRoom=300, MaxMicros=40, CostPerMicro=2.0`) and `v9` (Preset 11) match Python/Numba `sim_core.py` Ledger 1 (`0` diffs across entry/exit timestamps, side, qty, fill price, stop/target ticks, exit reason, balance, floor, account ID, passes, payouts) on **BOTH**:
       - `nt_backadj` (`MNQ_m1.parquet`, `2019-11-25..2026-12-08`, `FundedEndDate=2026-12-08`, 4 exceptions), AND
       - `unadj_dev` (pre-extracted Databento DEV `2019-11-25..2026-07-31`, `FundedEndDate=2026-07-31`, after identically dropping `2020-02-28` and `2020-06-30` before `bars.bin` and Python!).
  3. **Live Dual-Book State-Transition Fixtures:** Because `BacktestChain` bypasses live dual-book accounting, deterministic unit tests directly verify `x = min(modelProfit, confirmedProfit)` sizing, modeled `dayPnl >= $300` gating, confirmed-cash `$3,000` eval pass (vs `$3,025` target aim), `<$400` STUCK / `<$300` REPLACE, next-session confirmed-cash reset, both fee directions (`$1.00` vs `$2.90`), and reconciled payout debits.

### Gate B — Genuine Windows NT8 Strategy Analyzer Equivalence (via `a7-max` Test Box ONLY)
- **Wrapper & Isolation:** `scripts/gate_b_a7max.sh` uses `$WS`-local copies of `2026-12-03-regime-research/paper/box/tools/{run,put,job,get}.sh` (never `box/a7/job.sh`, which writes temporary files outside `$WS`), wraps `box/guard.sh` and `BarDump` (`fwd_roll.sh:27-38`), and uses a `$WS`-local parameterized `meta.json`/Output 1 verifier (handling `BarDump`, `FastEval50K v48`, `FastFunded50K v9`, and `MNQ 03-27` fallback). LAN access is restricted strictly to `a7-max` during export only (live production server 100% off-limits).
- **Pre-Flight & Post-Flight Safety (Fail-Closed, Zero Mutation on `a7-max`):**
  1. Verify `box/guard.sh` is clear, **0 enabled real-time strategy rows**, **0 open positions**, **0 working orders**, and **0 live/plain-numeric accounts** on `a7-max` (repeated post-flight!). NEVER enable any real-time strategy row.
  2. **V1 NEVER compiles, replaces strategy files, closes paper/forward charts, or edits external `expected_dll_sha256.txt` on `a7-max`.** Verify `a7-max`'s installed `FastEval50K.cs` (`ded1f951...`), `FastFunded50K.cs` (`73b31987...`), and compiled `NinjaTrader.Custom.dll` build strings contain `FastEval50K v48` and `FastFunded50K v9`. If the installed source hashes or DLL build strings are not `v48` and `v9`, report `BLOCKED_AWAITING_NT8_EXPORT` (and optionally run a non-mutating Strategy Analyzer + `BarDump` check against whatever matching vendored build IS installed as supplementary NT8 verification, without ever marking `v48`/`v9` Gate B as `PASS`).
- **Pinned Analyzer Parameters & Matched-Bar Provenance:**
  1. Clear/archive stale `C:\ats\bardump\MNQ_Minute1_*.csv` to prevent filename collisions.
  2. Queue `BarDump`, `FastEval50K v48` (`BacktestChain=True, EnableNight=False, ProfitTarget=3025, AbandonBelowRoom=300, MaxMicros=40, CostPerMicro=2`), and `FastFunded50K v9` (`BacktestChain=True, FundedEndDate=2026-12-08, FundedDataExceptions=2020-09-10,2020-09-11,2020-10-23,2025-08-29`) in one batch on identical settings: `instrument="MNQ 12-26"` (or `MNQ 03-27` fallback if `MNQ 12-26` unavailable, always pinned in receipt), `from="05/05/2019"`, `to="12/08/2026"`, `Minute 1`, `Last`, `<Use instrument settings>`, `OrderFillResolution="Standard"`, `IsTickReplay=False`, `Slippage=0`, `IsFillLimitOnTouch=False`, `Calculate="OnBarClose"`.
  3. Capture rollover offsets before & after, cleared+readback Output 1 build/completion lines, `0` NT log errors, `meta.json` (`check_meta.py`), and SHA-256 of the exported `BarDump` CSV + both Analyzer trade/payout CSVs into `$WS/data/a7max_golden/manifest.json`.
  4. Verify bar-to-trade linkage (every NT8 trade `entry`/`exit` price falls within the exported bar's `[low, high]` at that timestamp), then run Linux `Driver.cs` on that exact exported bar CSV inside `--unshare-net` sandbox and assert **`0` diffs** on trade count, timestamps, side, qty, fill prices, PnL, floor, payouts, and completion line. Any missing/unlinked artifact reports `BLOCKED_AWAITING_NT8_EXPORT`, never `PASS`.

### Gate C — Dual-Series Signal Integrity & Strict Causality
- **Canonical Timestamp Normalization (`data.py`):**
  - Pre-extract `< 2026-08-01T00:00:00Z` from `<ret-repo>/data/market-data/derived/mnq_session_volume_2010_20261028.parquet` ONCE into `$WS/data/mnq_unadj_dev_2019_20260731.parquet` (SHA-256 pinned, asserting `max_ts < 2026-08-01Z`), then kernel-mask the raw mixed file in `sandbox.sh`.
  - Apply **`+60s` UTC open→close shift** to Databento timestamps BEFORE converting to `America/Chicago` (`17:01..16:00 CT`), and enforce **`1 <= m <= 1380`** + weekday trading sessions identically for both C# and Python (eliminating the stray `2020-03-31 m=1440` maintenance-window bar).
  - Verify IANA `America/Chicago` DST transitions (`ref` minute = `1` CST / `61` CDT) with explicit spring-forward / fall-back unit tests.
- **Identical Pre-State Session Exclusions:**
  - `unadj_dev` (primary research series, `2019-05-05..2026-07-31`): drop `2020-02-28` (`max_m=1019`) and `2020-06-30` (`max_m=971`, open VORB trade) BEFORE building `bars.bin` and BEFORE running `signals.py`.
  - `nt_backadj` (`MNQ_m1.parquet`): raw through `2026-12-08` ONLY for Gate A/B parity & R173 baseline reproduction. When used for bounded secondary directional confirmation in Q1/Q2 research, enforce the **exact same `< 2026-08-01Z` cutoff** AND drop all verified corrupt/incomplete sessions (`2019-12-12`, `2020-09-10/11`, `2020-10-19..23`, `2025-08-29`, `2025-11-28`, `2026-01-23`, `2026-06-11`) before state construction.
- **Zero-Look-Ahead Signal Semantics (`signals.py`):**
  - Replace `sig_vorb.py`'s EOD peek with pinned `cme_half_days` table (`71` verified 2019–2026 early-close dates including `2025-01-09` Day of Mourning `m=930`, Good Friday NFP `m=915`, Saturday-observed July 3 `m=1140` vs `1155`).
  - Remove `m + 1` next-bar peeking from both `sig_vorb.py` and `vbreak2_py.py`: emit causal decision bar `m`, fill on next available bar open inside the session (or cancel at session end).
  - Preserve valid CME shortened-session indicator updates identically to C# (`VBreak2` still updates `priorRanges`, `yardstick` still updates `cashRanges`, while `v48`/`v9` suppress VBreak2 entries on `shortened && date == vDate`; `VORB` `history` excludes shortened days because `minute == CashLast` is never reached).
  - **Mandatory Unit Test:** Future-bar perturbation invariance (mutating all bars strictly after bar `m` yields bit-identical decisions up through bar `m`).
- **Dual-Series & `SPD-031` Cross-Feed Diagnostic Table:** Report exact `nt_backadj` vs `unadj_dev` signal divergence (`2019-11-25..2026-07-31`, including back-adjustment ratio shift and Jan 15 `SHORT → LONG` flip) and isolate Jan–May 2026 `SPD-031` cross-feed drift after subtracting per-contract median offset (reproducing `23/87` open-gap disagreements and Feb 2 `09:00 → 09:15 CT` shift). *(Diagnostic table in Gate C only; NOT a 12-month Q1/Q2 promotion gate.)*

### Gate D — Causal Nanosecond TBBO & Slippage Calibration (`tbbo.py`)
- **One-Time Chunked Extraction:** Stream `glbx-mdp3-20260101-20260522.mnq-fut.tbbo.dbn` in `count=500_000` chunks via `/mnt/data/cme-futures-1s/.venv/bin/python` (`MNQH6 < 2026-03-17T21:00:00Z <= MNQM6`), writing `±60s` windows around all Jan–May 2026 `VORB`/`VBreak2` entry & scheduled-exit boundaries plus fixed-clock `10:01 CT` / `11:15 CT` windows into `$WS/data/mnq_tbbo_windows_202601_05.parquet` (`~15–20 MB`).
- **Strict Causality & Full Frozen-Snapshot Burst Depletion:**
  - Preserve `raw_ordinal` across all `(ts_event, sequence)` ties. Separate `ts_recv` (capture availability) from `ts_event` (exchange timestamp); report capture-causal (`ts_recv <= decision_ts`) and synthetic latency (`ts_event + feed_delay <= decision_ts`) explicitly, querying fills at `ts_event <= decision_ts + order_latency` with quote-age staleness and missing-window counts.
  - **Contiguous Same-`ts_event` Burst Depletion:** Aggregate cumulative trade `size` across the entire contiguous same-`ts_event` frozen L1 snapshot burst up to `raw_ordinal` on **BOTH** bid and ask sides (fixing single-record overstatement across `99.98%` of same-`ts_event` bursts!).
  - **Shared Fleet Demand & Hard `unmodelable_without_MBP10` Tagging:** Aggregate contemporaneous fleet `order_qty` across synchronized slots against shared residual L1 depth; tag `unmodelable_without_MBP10` whenever any burst trade swept through L1 (`price > ask_px` buy / `price < bid_px` sell), `aggregate_qty > residual_L1`, quote is crossed/non-finite (`bid_px >= ask_px`), or `side == 'N'`. Never fabricate depth sweep prices or extrapolate supported-only quantiles to unsupported sizes!
- **Pinned Regression Fixtures (Compact, ~50 Lines):**
  - `SPD-032`: (a) `bbo_1s` look-ahead audit against `cme-futures-1s/bbo_1s/MNQ_v0_bbo1s_2026-01-01_to_2026-05-22.parquet` on the 96-date fixed-clock sample (`10:01:00.671 CT` / `11:15:00.132 CT`, excluding March 16–18 roll; exact `k/N` future-bucket counts & linear-interpolated p95 absolute round-trip error); (b) 87-signal VORB residual L1 coverage by size (`1, 5, 20, 40` micros, reporting exact integer `k/87` and paired `k/87` counts!).
  - `SPD-011`: Compact VORB close-limit 1s adverse-selection fixture on cached TBBO windows confirming filled-vs-missed counterfactual P&L ratio (`~5.74×`).
- **Separated Cost Tracks (Zero Double-Counting!):**
  - **Track 1 (All-In Flat Friction):** `$1.00`, `$1.50`, `$2.00`, `$2.90`, `$3.30/RT` all-in (zero extra ticks added!).
  - **Track 2 (Commission + Sleeve/Order-Type Slippage Ladder):** `$1.00/RT` real fee + `{0, 1, 2, 4, 6, 8, 10, 12}` adverse ticks on market & stop orders + a `26`-tick VORB-entry tail stress rung (measured p90!), `0` slip on limit profit targets (`IsFillLimitOnTouch=false` penetration vs touch check). Re-anchor protective stop/target tick distances from the slipped entry fill and keep gap-through losses unclipped!
- **Live Telemetry Seam:** Read `$WS/inputs/drift_latest.json` (copied once before sandboxing), count distinct verified `v48` trades (not split fills), and report `LIVE_CALIBRATION: UNCALIBRATED (N=0 v48 fills < 30)`. Defer SQLite `.backup` parsing until `N >= 30` fills exist.

---

## 4. Three-Ledger Prop-Firm & Synchronized Fleet Contract (`sim_core.py`)

Use `funded.py`'s fast two-stage precomputation (`eval_from_day` + precomputed funded trade paths `P`) so all Q1/Q2/Q3 sweeps and `B = 1,000` paired bootstraps run in seconds inside cgroup caps!

1. **Ledger 1 — Strategy Model Ledger:** Exact `v48`/`v9` rules + dual-book mode (`CostPerMicro=$2.00` internal sizing/caps vs real cash commission + slippage; session-boundary confirmed-cash reset; `$3,025` eval target aim with `$3,000` live confirmed-cash pass rule in Ledger 2/3, `$3,025` in Gate A Analyzer parity).
2. **Ledger 2 — Contractual Firm Ledger (`configs/firms/{lucidpro_50k_dll_off,boxcarprime_50k}.json`):**
   - Versioned, dated JSON specs strictly for active V1 firms (no intraday DLL ON, no dead V2 fields):
     - **LucidPro `$50K` DLL OFF:** Eval fee `$156.10` primary (`$127.00` R173 promo sensitivity), `$3,000` pass, `$2,000` EOD MLL, `$100` lock, 1-day pass, `40` micros, `$1.00/RT` verified fee, `30`-calendar-day inactivity closure (`<$1` net P&L, eval & funded). Funded: `$2,100` buffer, `40%` consistency (on real-cash eligible daily net), `$500` cycle min, `$500` payout min, `$2,000` P1 / `$2,500` P2–P5 caps, `90%` split, **hard 5-payout cap** (`$12,000` gross / `$10,800` split-adjusted net) -> **after payout 5, the slot closes for the remainder of the 252-session horizon, Live is valued at `$0`, no new evaluation is bought at that firm, and sibling simulated-account closure is ON by default** (Sync Law #3 pauses the leader up to 10 sessions while unpaid siblings hold positive EV; run post-live re-entry after a 10-session cooldown as an explicit sensitivity); `5×$100` qualifying days switch (`OFF` primary / `ON` sensitivity); gross debit at approval (preserving locked `+$100` floor, resetting cycle profit/best day/qualifying days); `2`-trading-day bank settlement lag; payout reconciliation downtime (`1` skipped session primary, `0` sensitivity per `PAYOUT_PROCEDURE.md`); cleanly separated `min_request_size` and 5-element `retained_reserve[p1..p5]`.
     - **BoxcarPrime `$50K` DLL OFF:** Identical economic rules with independent payout cap/history, `$145.00` eval fee, `provisional_fee: true`, and `provisional_post_payout5_reentry: true`.
3. **Ledger 3 — Owner Bankroll & Synchronized Portfolio Ledger:**
   - **Horizon:** Strictly `252` trading sessions. Objective = **bank-settled after-tax distributions minus owner contributions** over 252 sessions (separately reporting `pending_receivables_at_252`, `unused_payout_tickets`, and `retained_account_equity`).
   - **Opening State & Budget:** Clean-start primary (`opening_wallet = $2,000` for 1-slot; `$5,000` for 5-slot Lucid & 10-slot 5 Lucid + 5 Boxcar fleets, with `$1,000 / $2,000 / $5,000` budget sensitivity and optional `--init-state` JSON override for current live state).
   - **Tax, VPS & Conservation Invariant:** `39%` non-reinvestable tax escrow withheld on positive cumulative net prop profit (`net_settled_payouts - deductible_eval_fees` primary, plus gross-withholding sensitivity without fee netting); `$50/mo` VPS hosting deducted every 21 sessions (`$0` and `$100/mo` sensitivity). Unit-tested conservation identity: `ending_wallet + tax_escrow + owner_withdrawals == opening_wallet + net_settled_payouts - total_eval_fees - total_vps_fees`.
   - **Hard Solvency & Operating Controls:** Re-buys spend bank-settled wallet cash only (competing re-buys prioritized by lowest slot index, Lucid before Boxcar); first-payout canary scaling gate (`canary_gate=True` primary starts 1 slot until Payout #1 settles, vs `False` immediate fleet launch sensitivity); `stagger = 3` sessions primary (`0` sensitivity); `3`-session re-buy cooldown per slot; **evaluations at the same firm that start in the same trading session count as ONE failure attempt** (preventing synchronized `stagger = 0` launches from tripping the firm stop on a single losing session); `2` consecutive failure attempts at same firm -> `5`-session freeze (released after audit cooldown); `3` consecutive failure attempts at same firm -> hard stop on new firm evals (`4`-attempt Phase-1 canary ceiling).
   - **Synchronized Market Paths:** All fleet slots run on the **exact same historical or circular-block-bootstrapped session timeline**. Report mean, median, P05, P10, P90 net after-tax cash; `P(zero payouts)`; `P(bankroll ruin)`; worst-5% personal outlay; peak 20-session re-buy draw; non-overlapping calendar-year cohorts (`N_years`).

---

## 5. Statistical Integrity, Causal Half-Edge & Verdict Rules (`stats.py`)

1. **Honest Taxonomy:** `2019–2026` MNQ is strictly **RETROSPECTIVE / DEVELOPMENT** (seeding `ledger/trials.jsonl` with `36,288` prior `DECISION.md` funded trials + `92` `R173` comparisons). Any `CHANGE` verdict is tagged `PROVISIONAL_RETROSPECTIVE` pending `>= 30` distinct forward post-freeze live/shadow trades. Zero virgin-`NQ` holdout claim; post-July bars kernel-masked.
2. **Causal Half-Edge (Zero Look-Ahead, Valid Eval Geometry):**
   - Before resampling, compute chronological expanding prior-only mean 1-micro points `μ_prior(sleeve, < d)` strictly from sessions `< d` on each dataset; exclude warm-up (`2019-11-25..2020-05-25`) from BOTH baseline and candidate scoring.
   - Apply `h = 0.5 * max(0, μ_prior)` as **adverse entry price shift** (`entry_adj = entry + side * h`), keeping stop and target at their exact tick distances from that filled entry and re-walking the 1-minute bars (NO target compensation, NO clipping gap-through losses, NO broken eval pass threshold!). Report realized average haircut % by sleeve and era.
3. **Post-Wrapper Paired Inference & Selection Control (Replaces Degenerate Pre-Wrapper SPA/PBO & Sobol):**
   - Primary statistic: **expected annual incremental cash** `E[ΔCash]`, evaluated via **paired circular block bootstrap of 252-session market paths** (resampling sessions in blocks of length `L` strictly within each era and re-running the full synchronized fleet on each identical resampled path for baseline and candidate — NEVER resampling overlapping start dates!; `B = 1,000` seeded resamples, `L = 21` primary, `L = 63` secondary, plus `L ∈ {5, 126}` sensitivity for single-slot & winning arms), alongside historical rolling-start cohorts (with `N_eff`, Newey-West lag `>= 252`) and non-overlapping calendar-year cohorts (`N_years`).
   - **Multiple-Testing Control:** Compute **max-t / Romano-Wolf stepdown selection-adjusted p-values** across ALL tested arms in each study directly on the post-wrapper paired `ΔCash` bootstrap matrix!
   - **Diagnostics:** Report `N_eff` (Newey-West lag `>= 252`), non-overlapping calendar-year cohorts (`N_years`), adjacent-grid neighbor robustness (for discrete Q1/Q2 parameters), and volatility-tercile (`yardstick`) breakdown table.
4. **Complete Three-Way Verdict Criteria (`CHANGE` / `KEEP` / `INSUFFICIENT_EVIDENCE`):**
   - Minimum actionable gain `δ_min`: **`+$100/slot/yr`** for Q1 (`$0` C# deploy, free & reversible); **`+$250/slot/yr`** for Q2 (requires C# deploy & review).
   - **`CHANGE` (tagged `PROVISIONAL_RETROSPECTIVE`):** (a) Selection-adjusted lower 90% paired CI of `E[ΔCash] > $0` AND point estimate `>= δ_min` in **BOTH** eras (`2019–2023` AND `2024–2026`) on `unadj_dev` at `L ∈ {21, 63}`; (b) directional agreement (`E[ΔCash] >= 0` in both eras) on `< 2026-08-01Z`-masked `nt_backadj`; (c) positive net after-tax cash AND `E[ΔCash] >= 0` under **each individual stress applied separately** (causal half-edge alone; `$3.30/RT` all-in alone; `2`-tick and `4`-tick Track-2 slippage rungs alone — zero double-counting!); (d) adjacent grid neighbors positive; (e) no increase in `P(bankroll ruin)` or worst-5% personal outlay beyond budget.
   - **`KEEP`:** Upper 90% paired CI `< δ_min` in at least one era OR candidate worsens ruin/outlay OR fails an individual stress test.
   - **`INSUFFICIENT_EVIDENCE`:** All remaining cases (neither `CHANGE` nor `KEEP` — e.g., positive point estimate or wide CI crossing both `$0` and `δ_min` without safety/ruin regression).
5. **Hash-Chained Append-Only Trial Ledger (`ledger/trials.jsonl`):** Every trial atomically appends a `PRE_REGISTERED` row before execution and a `COMPLETED` row after (including failed/discarded trials and `<= 2` DoF account settings; zero exemptions).

---

## 6. Kernel Sandbox, Resource Caps & Privacy Enforcement (`scripts/sandbox.sh`)

Every local command runs inside `scripts/sandbox.sh --mode=<quick|build|sweep>`:

```bash
systemd-run --user --scope -p CPUQuota=400% -p CPUWeight=10 -p RuntimeMaxSec="$LIMIT" \
  -p MemoryHigh=6G -p MemoryMax=8G -p MemorySwapMax=0 \
  nice -n 19 ionice -c 3 \
  bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --tmpfs /run \
  --tmpfs "$HOME/.ssh" --tmpfs "$HOME/.config" --tmpfs "$HOME/.local/state" \
  "${QUARANTINE_MASKS[@]}" --bind "$WS" "$WS" --unshare-net --unshare-pid --die-with-parent -- \
  env PYTHONDONTWRITEBYTECODE=1 NUMBA_NUM_THREADS=4 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
  DOTNET_ROOT="$HOME/.dotnet-sdk" DOTNET_CLI_HOME="$WS/.build/dotnet" DOTNET_PROCESSOR_COUNT=3 \
  DOTNET_EnableDiagnostics=0 COMPlus_EnableDiagnostics=0 \
  NUMBA_CACHE_DIR="$WS/.cache/numba" TMPDIR="$WS/.build/tmp" "$@"
```

- **Quarantine Masks (`QUARANTINE_MASKS`):** `--ro-bind /dev/null` over every `*2026-08-01*.parquet`, raw mixed `mnq_session_volume_2010_20261028.parquet` (after one-time DEV extraction), and `2026-12-03-regime-research/data/bars2/NQ_m1.parquet`!
- **Workload Modes & Runtime Ceilings:**
  - `--mode=quick`: `RuntimeMaxSec=10` (fast unit tests & lightweight checks; allowed anytime inside cgroup cap).
  - `--mode=build`: `RuntimeMaxSec=120` (Roslyn compiles, Gate A real-bar parity, one-time 26s chunked TBBO extraction; allowed inside cgroup cap).
  - `--mode=sweep`: Hard-gated strictly outside US trading/deploy hours (`08:25–17:05 CT` Mon–Fri) AND `1-min load <= 16.0` AND `$WS` disk `< 18 GiB` (checked before each checkpointed batch); `RuntimeMaxSec` set to exact seconds remaining before next `08:25 CT` (so a sweep can NEVER spill into trading hours!). If host load stays `> 16.0` during off-hours, fail closed with explicit `BLOCKED_HOST_LOAD` receipt and checkpoint progress.
- **Pre-Launch Prep:** Auto-create `$WS/.build/{tmp,dotnet}` and `$WS/.cache/numba`; keep aggregate CPU across concurrent `unittest` workers strictly within the single `CPUQuota=400%` scope.
- **Privacy Sanitizer:** Automated check enforces zero user home paths, raw VPS hostnames/IPs, account IDs, Telegram handles, GUIDs/MVIDs, or raw strategy log lines in `DISCOVERY.md`, `SPEC.md`, `PLAN.md`, `HANDOFF_TO_LIVE_OPS.md`, GitHub issues, and reports.
