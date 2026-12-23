# R177 — V1 Local MNQ Research & C# Parity Harness Verification & Decision Report

**Date:** 2026-12-22 (finalized `2026-12-23T01:53Z`)  
**Scope:** Feature spec, 6-agent plan review, implementation, multi-model adversarial code/math audit, live Windows NinjaTrader 8.1.9.1 parity on `a7-max`, and full `B=1000` paired circular block bootstrap execution of Q1–Q3 for `FastEval50K v48` + `FastFunded50K v9` (LucidPro `$50K` DLL OFF & BoxcarPrime `$50K` DLL OFF).  
**Harness Package:** Top-level [`research-harness/`](../../research-harness/README.md) (promoted from `tools/impl_research_harness/` into a generic futures & equities research harness with [`PLAYBOOK.md`](../../research-harness/PLAYBOOK.md); MNQ pack in `research-harness/packs/mnq_fast50k/`, **`160 / 160` unit tests PASS** including all `127` MNQ tests + `33` cross-instrument optimizer tests inside `CPUQuota=400%`).  
**Full Report:** [`research-harness/packs/mnq_fast50k/reports/V1_DECISION_REPORT.md`](../../research-harness/packs/mnq_fast50k/reports/V1_DECISION_REPORT.md).

---

## 1. Independent Verification Gates (A–D)

| Gate | Verdict | Verified Result |
|---|---|---|
| **Gate A** (Offline C# ↔ Python Bit-Exact Parity) | **`PASS`** | **`0` diffs across `373,760` fields (12 comparisons):** `v3` (`3,853` trades), `v5` (`3,173` trades + `45` payouts `$110,612.00` + `4` markers), `v48` (`3,542` `nt_backadj` / `3,340` `unadj_dev`), `v9` (`3,110` / `3,057` trades + `44` / `39` payouts `$108,156` / `$92,714`). Negative incomplete funded settlement test fails cleanly in both engines. |
| **Gate B** (Live Windows NT8.1.9.1 on `a7-max`) | **`PASS`** | Owner-authorized installation & compilation of `FastEval50K v48` (`ded1f951...`) + `FastFunded50K v9` (`73b31987...`) on `a7-max` (`NinjaTrader.Custom.dll` SHA-256 `654bc367...`; paper & ES/NQ forward capture charts restored Live; `expected_dll_sha256.txt` backed up & updated; build snapshot verified; `0` enabled rows/positions/orders/live accounts pre & post-flight). Fresh matched `BarDump` (`2,670,436` bars, `MNQ 12-26`, `05/05/2019..12/08/2026`) + live NT8 Strategy Analyzer matched Linux `Driver_V48` & `Driver_V9` with **`0` diffs** across all `3,542` `v48` trades (`49,588` fields), all `3,110` `v9` trades (`43,540` fields), all `44` payouts (`$108,156.00`), all `4` exception markers, and `0` bar-to-trade linkage mismatches (`10/10` Gate B checks PASS). |
| **Gate C** (Dual-Series Integrity & Causality) | **`PASS`** | `< 2026-08-01T00:00:00Z` DEV slice pre-extracted; post-July holdout files kernel-masked to `/dev/null`; future-bar perturbation invariance verified; Jan–May 2026 `SPD-031` per-contract cross-feed drift reproduced (`23` aligned open-gap disagreements > 1 tick, `3` VORB diffs including Jan 15 flip & Feb 2 `09:00 → 09:15 CT` shift). |
| **Gate D** (Causal Nanosecond TBBO & Live Telemetry) | **`PASS (Cache & Fixtures)` / `UNCALIBRATED (0 / 30)`** | Streamed `105,564,204` Databento TBBO records into `42 MB` zstd window cache (`2,771,683` rows, `714` windows; feed delay median `0.28 ms`, p95 `2.26 ms`, p99 `7.66 ms`; `0` mis-mapped 26-tick rungs across `672` quantiles). Reproduced `SPD-032` (`95/96`, `96/96`, `p95 = 13.25` ticks; causal burst `16/16/4` at 5 micros, `0/87` at `20/40` micros) and `SPD-011` (`48/90` filled, `5.38×` 1m-bracket ratio vs `5.74×` published). Live calibration locked `UNCALIBRATED` (`0 / 30` distinct verified `v48` fills). |

### Live-Platform Discovery (Gate B — NT8.1.9.1 Strategy Analyzer Final-Day Cutoff)
Live Windows NT8.1.9.1 Strategy Analyzer with `to="12/08/2026"` delivers `MNQ 12-26` bars only through `2026-12-08 15:59:00 CT` (`m=1379`), omitting the `16:00:00 CT` (`m=1380`) closing bar on the final day (`2026-12-07` has all `1,380` bars). As a result, **both** live NT8.1.9.1 and Linux `Driver_V9` (replaying that exact BarDump) identically emit `FastFunded50K: funded range FAILED, final settlement withheld, requested 2026-12-08, ...` while matching `0` diffs across all `3,110` trades and `44` payouts; Gate A on full `MNQ_m1.parquet` (containing `2026-12-08 16:00:00`) confirms `funded range COMPLETE` with the exact same `3,110` trades and `44` payouts (`$108,156.00`).

---

## 2. Decision Summary (Q1–Q3, `B = 1,000`, `N_total = 36,431` Trials)

1. **Q1 — Payout & Reserve Policy (`$0` C# deploy): `INSUFFICIENT_EVIDENCE` (keep baseline `fixed_2000_r500`).**
   - Lead `fixed_0_r2000` shows `+$2,159 / +$2,398` point gain per 10-slot fleet (positive across every individual stress world and both feeds, with lower worst-5% outlay `$2,580–$2,809` vs `$3,032–$3,039`), while `fixed_0_rmax` (`+$2,221 / +$2,522`) is filtered by a slight `P(ruin)` uptick (`0.075% → 0.100%` / `0.100% → 0.133%`).
   - Paired 90% block-bootstrap CIs cross `$0` (`[-$1,118, +$6,896]` and `[-$1,629, +$8,985]`, Romano-Wolf `p = 0.579 / 0.604`) due to regime variance (`2021: -$12,937`, `2024: -$4,014`). Baseline stays.
2. **Q2 — Stuck Funded Account Trap (`<= 2` DoF): `KEEP` `v9` (`0.20/fixed_$400`) unmodified.**
   - `99.7%` (2020–2023) and `92.3%` (2024–2026) of 20%-blocked accounts already recover.
   - Best relaxation (`0.25/fixed_$400`) adds `+$22 / +$110` across 10 slots (2020–2023 90% CI upper bound `+$812 < $2,500` `δ_min`). Raising retirement to `$750` or `5× VORB risk` destroys `-$341` to `-$712/yr` and raises ruin (`0.1% → 0.4–0.9%`).
3. **Q3 — Execution Cost Sensitivity: `INSUFFICIENT_EVIDENCE` (`UNCALIBRATED` `0/30` live `v48` fills).**
   - 10-slot combined after-tax cash halves at **`3.0 / 4.0` ticks/RT** and breaks even at **`8.2 / 11.3` ticks/RT** on `unadj_dev` (`10.6 / 12.5` on `nt_backadj`).
   - Under causal half-edge (`unadj_dev`), `$1.00/RT` stays positive (`+$234 / +$145`) while `$1.50/RT` (`-$20 / -$56`) and `$2.00/RT` (`-$203 / -$232`) turn negative — underscoring the criticality of verified `$1.00/RT` fees and sub-100ms fill execution.
   - `98–100%` of `20–40`-micro orders exceed L1 top-of-book depth (`unmodelable_without_MBP10`); live calibration awaits `N >= 30` distinct verified `v48` fills.

---

## 3. Multi-Model Adversarial Review Sign-Off

All phases underwent independent read-only review across **Claude Opus 5.6 max**, **Codex Astra 6.3 Ultra**, and **Antigravity Gemini Neon XHigh**:
- **Phase 2 Plan Review:** 6-agent convergence on `SPEC.md` v2.1 & `PLAN.md` v2.1.
- **Phase 4 M1–M4 Code/Math Audits:** All verified blocking findings resolved (`gate_b_verify.py` slimmed `-75.5%`; bracket penetration, 4-attempt canary ceiling, Sync Law #3 retirement order, permanent ruin latch, `ts_recv` + feed delay + 1m-bracket `SPD-011`, exact VORB-entry-only `round_trip_ticks` and `26`-tick rung mapping, open-only trial reuse, Q3 full+half-edge fee registration, terminal balances, `$2.90` fee rung) -> unanimous **`VERDICT: GO`**.
- **Final Gate B & Decision-Report Audit:** Independent arithmetic verification of all `1,890` Q1 rows, `1,350` Q2 rows, `102` verdicts, `103` ledger hashes (`36,431` total trials, head `6f3ea970...`), and all `11` Gate B artifacts; final two boundary tightenings on the 15:59 final-bar parity check applied and verified (`127 / 127` unit tests PASS).
