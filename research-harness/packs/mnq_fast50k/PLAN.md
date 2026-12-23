# V1 Execution Plan (`PLAN.md`)

**Version:** 2.1 (Finalized — All 6 Independent Reviewers + Main Agent Converged)  
**Date:** 2026-12-22  
**Target Budget:** ~3 engineering days (4 tight milestones, committed per milestone inside local `$WS` git repo; tracked on GitHub issue in `<owner-handle>/ats-strategies` while keeping all external directories strictly read-only).  
**Subagent Orchestration:** Parallelize disjoint implementation and review lanes across `claude-da2` Opus 5.6 max (primary), `multicodex` Astra 6.3 Ultra, and `agy` Neon XHigh; run all local builds/tests inside `scripts/sandbox.sh`.

---

## 1. Milestone Breakdown & Acceptance Criteria

### Milestone 1 — Sandbox, Vendor Pins, Data Normalization & Gate A/B/C Exact Parity (~0.9 Day)
1. **Kernel Sandbox & Pre-Extracts:**
   - Implement `scripts/sandbox.sh` (`--mode=quick` 10s, `--mode=build` 120s, `--mode=sweep` off-hours & `load <= 16` + `< 18 GiB` disk check, `CPUWeight=10`, `--unshare-pid`, `--tmpfs /run`, `--tmpfs $HOME/.{ssh,config,local/state}`, `--ro-bind /dev/null` quarantine masks, `DOTNET_EnableDiagnostics=0`).
   - Run one-time pre-extracts before engaging full quarantine masks:
     - Extract `ts < 2026-08-01T00:00:00Z` slice of `mnq_session_volume_2010_20261028.parquet` into `$WS/data/mnq_unadj_dev_2019_20260731.parquet` (assert `max_ts < 2026-08-01Z`, SHA-256 pinned).
     - Copy read-only `<telemetry-state>/drift_latest.json` into `$WS/inputs/drift_latest.json`.
   - Copy unmodified read-only vendor files (`Stub.cs`, `FastPass50K_v3.cs`, `FastFunded50K_v5.cs`, `FastEval50K_v48.cs`, `FastFunded50K_v9.cs`, `refs/{nt_chain_2,funded_chain_v11,funded_payouts_v11}.csv`) into `$WS/vendor/` and write `vendor/MANIFEST.sha256`.
2. **Data, Causal Signals & Ledger 1 (`data.py`, `signals.py`, `sim_core.py` Ledger 1):**
   - Implement `src/harness/data.py` with pinned 71-date CME half-day table (`2019–2026`), `+60s` UTC open→close normalization for Databento, `1 <= m <= 1380` filter, identical pre-state anomaly exclusion (`2020-02-28`, `2020-06-30` on `unadj_dev`; 11 verified corrupt sessions + `< 2026-08-01Z` cutoff on `nt_backadj` research mode), and `bars.bin` writer embedding calendar-derived `endpoint`.
   - Implement causal Numba `src/harness/signals.py` (`VORB`, `VBreak2`, `yardstick`, opt-in `S6` for `v3` anchor only; zero EOD peek, zero `m+1` peek, preserving shortened-day `yardstick`/`priorRanges` updates) + Ledger 1 Analyzer-mode & dual-book core in `src/harness/sim_core.py`.
3. **Gate A (Linux `.NET 8` Real-Bar Parity via `scripts/run_csharp_parity.sh` inside `--mode=build`):**
   - Adapt `impl_ff5/offline-ff4/Driver.cs` into `csharp/Driver.cs` (~180 lines, `-define:V3 / V5 / V48 / V9`), verifying 59m secondary playback, pending `X` session-end cancellation, and post-`Terminated` `fundedRunFailed == false` + exact `funded range COMPLETE` line (with negative test).
   - **PASS criteria (`0` diffs):**
     - `v3` on raw `MNQ_m1.parquet` == `nt_chain_2.csv` (`3,853/3,853`).
     - `v5` on raw `MNQ_m1.parquet` == `funded_chain_v11.csv` (`3,173` trades) + `funded_payouts_v11.csv` (`45` payouts, `$110,612.00`) + 4 exception markers + completion line.
     - `v48` (prod settings: `EnableNight=false, ProfitTarget=3025, AbandonBelowRoom=300`) & `v9` (Preset 11) == Python Ledger 1 on **both** `nt_backadj` (`through 2026-12-08`) and `unadj_dev` (`through 2026-07-31`, `FundedEndDate=2026-07-31`).
     - Deterministic live dual-book unit fixtures + future-bar perturbation invariance test PASS.
4. **Gate B (`a7-max` Windows NT8 Strategy Analyzer Parity via `scripts/gate_b_a7max.sh`):**
   - Copy `2026-12-03-regime-research/paper/box/tools/{run,put,job,get}.sh` into `$WS/scripts/a7tools/` so zero external temp files are written; write a `$WS`-local parameterized `meta.json`/Output 1 verifier.
   - Pre-flight & post-flight assert: `box/guard.sh` clear, 0 enabled real-time rows, 0 positions, 0 working orders, 0 live/plain-numeric accounts.
   - **Never compile, replace strategy files, close paper/forward charts, or modify `expected_dll_sha256.txt` from `gate_b_a7max.sh`.** Verify installed `FastEval50K.cs`, `FastFunded50K.cs`, and compiled `NinjaTrader.Custom.dll` build strings on `a7-max`. If not `v48` and `v9`, report `BLOCKED_AWAITING_NT8_EXPORT` (and optionally run a non-mutating Strategy Analyzer + `BarDump` check against whatever matching vendored build IS installed as supplementary NT8 bit-exact evidence).
   - When `v48`/`v9` are installed: clear stale `C:\ats\bardump\MNQ_Minute1_*.csv`; run `BarDump`, `v48`, and `v9` in one batch on identical pinned contract (`MNQ 12-26`, `05/05/2019..12/08/2026`, or `MNQ 03-27` matched-bar fallback), verify parameterized `meta.json` + cleared/readback Output 1 + `0` NT log errors + rollover offsets + bar-to-trade `[low, high]` linkage; run Linux `Driver.cs` on that exact exported bar CSV and assert **`0` diffs**.
5. **Gate C Report:** Emit `nt_backadj` vs `unadj_dev` signal divergence (`2019-11-25..2026-07-31`) and Jan–May 2026 median-aligned `SPD-031` cross-feed table (`23/87` open-gap disagreements, Feb 2 `09:00 → 09:15 CT` shift).
6. **Commit M1** & post progress update on GitHub issue.

### Milestone 2 — Ledger 2/3 Synchronized Fleet Engine & Statistical Suite (~0.8 Day)
1. **Firm Specs:** Author `configs/firms/{lucidpro_50k_dll_off,boxcarprime_50k}.json` (`$156.10` primary / `$127` sensitivity for LucidPro; `$145` provisional for BoxcarPrime; 5-payout cap, 2-day settlement lag, `5×$100` qualifying days toggle, `0`/`1` payout reconciliation downtime, 30-day inactivity).
2. **Precomputed Synchronized Fleet Engine (`sim_core.py` Ledgers 2 & 3):**
   - Implement two-stage precomputation (`eval_from_day` + precomputed funded trade paths) powering 1-slot, 5-slot Lucid, and 10-slot (5 Lucid + 5 Boxcar) synchronized fleets on identical session timelines (`252` sessions, `39%` tax escrow with fee-deductibility primary + gross sensitivity, `$50/mo` VPS, settled-cash solvency, canary scaling gate, `stagger ∈ {0, 3}` + Sync Law #3 leader pause, 3-session cooldown, 2-fail 5-session freeze, 3-fail stop).
   - **Baseline Check:** Verify R173 `$1.00/RT` (`$5,072 / $5,517`) and `$2.00/RT` (`$4,479 / $4,848`) compatibility figures + strict cash/tax conservation identity unit test.
3. **Statistical Engine (`src/harness/stats.py`):**
   - Causal half-edge (chronological prior-only `μ_prior`, warm-up excluded from both arms, **adverse entry price shift** re-walked on 1m bars, unclipped gap losses).
   - Paired circular block bootstrap (`L ∈ {21, 63}` primary/secondary + `{5, 126}` sensitivity, `B = 1,000` within-era complete cohorts) of expected annual `ΔCash`, **max-t / Romano-Wolf stepdown selection-adjusted p-values** across all tested arms, `N_eff` (lag `>= 252`), `N_years`, adjacent-grid robustness, volatility-tercile table, and three-way verdict logic (`CHANGE` / `KEEP` / `INSUFFICIENT_EVIDENCE`).
   - Seed hash-chained `ledger/trials.jsonl` with `36,288` (`DECISION.md`) + `92` (`R173`) prior trials.
4. **Benchmark & Parallel Tests (`tests/`):** Benchmark 1 representative fleet bootstrap batch inside `sandbox.sh` to confirm runtime; run all independent `unittest` suites concurrently inside a single `CPUQuota=400%` scope (including quarantine refusal tests).
5. **Commit M2** & post progress update on GitHub issue.

### Milestone 3 — One-Time Chunked Causal TBBO Extractor & Gate D (~0.5 Day)
1. **Chunked Extractor (`src/harness/tbbo.py`):**
   - Run one-time chunked (`count=500_000`) extraction via `/mnt/data/cme-futures-1s/.venv/bin/python` inside `sandbox.sh --mode=build` (~26 CPU-s), writing `$WS/data/mnq_tbbo_windows_202601_05.parquet` (`~15–20 MB`).
   - Implement `raw_ordinal` tie preservation, `ts_recv` vs synthetic `ts_event + feed_delay` clocks, **full contiguous frozen-snapshot same-`ts_event` burst depletion on both sides**, crossed/`side=='N'` guards, shared contemporaneous fleet demand accounting, and `unmodelable_without_MBP10` tagging.
2. **Gate D Fixtures & Telemetry Seam:**
   - Assert `SPD-032` (`bbo_1s` look-ahead on 96-date fixed-clock sample + 87-signal VORB residual L1 coverage by size `1/5/20/40` micros with exact `k/N` counts) and `SPD-011` (VORB close-limit 1s adverse-selection fixture).
   - Verify `$WS/inputs/drift_latest.json` reader counts distinct verified `v48` trades and emits `LIVE_CALIBRATION: UNCALIBRATED (N=0 < 30)`.
3. **Commit M3** & post progress update on GitHub issue.

### Milestone 4 — Pre-Registered Q1–Q3 Studies, Final Multi-Model Review & Handoff (~0.8 Day)
1. **Pre-Register & Execute Q1–Q3 (`src/harness/studies.py`, checkpointed inside `sandbox.sh --mode=sweep`):**
   - **Q1 (`21` policies):** `{fixed_$0, fixed_$1000, fixed_$2000 (baseline), dynamic_0_1k_0}` (all `$0` at P5) × `{$500 (baseline), $1000, $1500, $2000, max_cap}` + `fixed_$2000_no_p5_drain` comparator. **Pre-registered primary setup:** `1-slot` + `5-slot Lucid` synchronized fleet, `stagger = 3`, `payout_downtime = 1` session, `canary_gate = True`, `qualifying_days = OFF`, `$156.10` Lucid eval fee, post-P5 slot close with sibling closure ON, `$50/mo` VPS, fee-deductible `39%` tax escrow. **Sensitivities:** `10-slot` (5 Lucid + 5 Boxcar), `$127` promo fee, `5×$100` qualifying days ON, `0`-session downtime, `stagger = 0` (same-session failures = 1 attempt), `canary_gate = False`, post-P5 re-entry after 10 sessions, gross tax withholding.
   - **Q2 (`15` cells + exact `v9` diagnostic decomposition):** First emit exact `v9` era-by-era VORB/VBreak2 freeze, recovery, and retirement breakdown; then test `fMin1_max_room_frac ∈ {0.20 (baseline), 0.25, 0.33, 1.00, 0.00}` × `stuck_room_policy ∈ {$400 fixed (baseline), 5.0× current_vorb_1m_risk, $750 fixed}`.
   - **Q3 (Execution Sensitivity):** Separate Track-1 all-in (`$1.00–$3.30/RT`) and Track-2 (`$1.00/RT` + `0–12` tick ladder + `26`-tick VORB p90 tail rung + penetration vs touch) anchored to Jan–May 2026 causal TBBO latency quantiles (`0–2000 ms`), reporting exact break-even ticks and R173 `10/15`-tick operational thresholds.
   - *(Note: If host load remains `> 16.0` after `17:05 CT`, record `BLOCKED_HOST_LOAD` with checkpoint receipts rather than violating the load guardrail.)*
2. **Decision Report (`reports/V1_DECISION_REPORT.md`):** Crisp `KEEP / CHANGE (PROVISIONAL_RETROSPECTIVE) / INSUFFICIENT_EVIDENCE` verdicts, selection-adjusted 90% paired CIs, dual-era & individual-stress tables, ruin/outlay metrics, and Gate A–D scorecard.
3. **Phase 4 Multi-Model Code/Math Audit & `HANDOFF_TO_LIVE_OPS.md`:**
   - Run full parallel test suite + privacy sanitizer + scoped read-only code/math audit across Claude Opus 5.6 max, Codex Astra Ultra, and Antigravity Neon XHigh; fix verified realistic Blocking findings; record declined items.
   - Emit `$WS/HANDOFF_TO_LIVE_OPS.md` (proposal only — zero deployment authority): full SHA-256 manifest, Gate A–D scorecard, `N_trials` & quarantine audit log, resource receipt (`<= 20 GiB`, cgroup compliance), and zero-live-mutation attestation.
4. **Cleanup & Issue Closeout:** Delete temporary `$WS/.scratch/` files, commit cleanly in `$WS`, and post final summary & closeout (or remaining operator action) on the GitHub issue.

---

## 2. Operator Tasks & External Dependencies

| Task | Timing / Mechanism | Prod Downtime | Resumable? |
|---|---|---|---|
| **GitHub Issue Tracking** | Created on `<owner-handle>/ats-strategies` with finalized plan SHA-256 hashes; updated after every milestone (zero external repo files written). | `0` | Yes |
| **Install `v48`/`v9` on `a7-max` (if absent)** | If `gate_b_a7max.sh` read-only check finds older builds on `a7-max`, install & compile `FastEval50K v48` + `FastFunded50K v9` via a reviewed kit that also updates the paper-test `expected_dll_sha256.txt` pin cleanly (outside `box/guard.sh` windows). | `0` (`a7-max` DEMO only) | Yes |
| **Gate B `a7-max` Export** | Automated via `scripts/gate_b_a7max.sh` during M1 on `a7-max` DEMO box (owner-authorized; read-only to DLL/charts; outside `box/guard.sh` windows; 0 enabled real-time rows). | `0` (`a7-max` DEMO only) | Yes |
| **Sweep Execution Window** | Strictly outside `08:25–17:05 CT` Mon–Fri and `1-min load <= 16.0`; checkpointed per study with `BLOCKED_HOST_LOAD` fail-closed fallback. | `0` | Yes |
| **Future Live Calibration (`N >= 30`)** | Live Ops supplies frozen telemetry `.backup` + SHA-256 into `$WS/inputs/` once `>= 30` distinct `v48` fills accumulate; until then Gate D reports `UNCALIBRATED`. | `0` | Yes |
