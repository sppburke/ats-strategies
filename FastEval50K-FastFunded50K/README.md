# FastEval50K + FastFunded50K (Multi-Firm Prop Trading Suite)

**Start here:** **[`PROP_FIRM_STRATEGY_MAP.md`](PROP_FIRM_STRATEGY_MAP.md)** — the canonical, unambiguous mapping from every approved prop firm & account phase to its exact NinjaTrader 8 strategy class, C# namespace, state directory, SHA-256 hash, parameter overrides, and Fleet v2 alias prefix.

## Quick Firm → Algorithm Summary

All four strategies trade **MNQ (1-minute `Last`, `CME US Index Futures ETH`)**, daytime **`VORB` (opening range `08:30–08:45 CT`, evaluations `09:00–10:15 CT`, flat `11:15 CT`) + `VBreak2` (`11:30–14:00 CT`, flat `14:30 CT`)**, overnight Strategy 6 **OFF**, **`SafetyFlat = 15:05 CT`**, shortened-day guard, and Stage-2 bounded unverified entry-debit exit allowance. All four compile together into a single `NinjaTrader.Custom.dll` with zero symbol or state-folder collisions.

| Prop Firm & Plan | Eval Strategy | Funded Strategy | Max Micros | Fleet v2 Aliases |
|---|---|---|---|---|
| **LucidPro `$50K`** (Tradovate, `chi1`) | **[`FastEval50K v46`](FastEval50K/v46/FastEval50K.cs)** (`5b1eeadf...`, FROZEN) → **[`v47`](FastEval50K/v47/FastEval50K.cs)** (`3eb0c124...`) → **[`v48`](FastEval50K/v48/FastEval50K.cs)** (`ded1f951...`, JIT pre-warm + latency speedup + multi-fill `CashProven` + `SPD-021`) | **[`FastFunded50K v7`](FastFunded50K/v7/FastFunded50K.cs)** (`86acbce5...`) → **[`v9`](FastFunded50K/v9/FastFunded50K.cs)** (`73b31987...`, Preset 11 + latency speedup + multi-fill `CashProven` + `SPD-021`) | `40` | `lucid_e*` / `lucid_f*` |
| **BoxcarPrime `$50K`** (Rithmic, FREE Boxcar VPS `chi2`) | **[`FastEval50K v48`](FastEval50K/v48/FastEval50K.cs)** (`ded1f951...`) *(separate Rithmic qual)* | **[`FastFunded50K v9`](FastFunded50K/v9/FastFunded50K.cs)** (`73b31987...`, Preset 11) | `40` | `boxcar_e*` / `boxcar_f*` |
| **FundedNext Rapid Pro `$50K`** *(conditional on written ToS OK, dedicated host `chi5`)* | **[`FastEval50K v48`](FastEval50K/v48/FastEval50K.cs)** (`ded1f951...`) | **[`FastFunded50K v9`](FastFunded50K/v9/FastFunded50K.cs)** (`73b31987...`, Preset 11) | `40` | `fundednext_e*` / `fundednext_f*` |
| **MFFU Rapid EOD `$50K`** (Tradovate, `chi4`) | **[`FastEval50K_MFFU v2`](FastEval50K_MFFU/v2/FastEval50K_MFFU.cs)** (`9b3a0e8f...`, 30% cons cap `875`/`650`, `rf=0.25`) | **[`FastFunded50K_MFFU v2`](FastFunded50K_MFFU/v2/FastFunded50K_MFFU.cs)** (`1d3555ee...`, Preset 21 uncapped + Tier-1 news blackout) | `30` | `mffu_e*` / `mffu_f*` |
| **Tradeify `$300K`/`$150K`** *(§6.6 exclusive algo)* | **BANNED from MNQ / `Fast*` bots** | **BANNED from MNQ / `Fast*` bots** | — | *(rejected)* |

## Status (22 Dec 2026 — Stage 3 Trade #2 Win `+$835` Net → `$50,634` Cash + `v48/v9/MFFU v2` + 1-for-1 Drift Auditor + Fleet/Telemetry Hardening)

- **Account #1 (`LucidPro $50K`, `DLL OFF`, Chicago VPS `chi1`):**
  - Day 1 (`2026-12-21`, Stage 2 `v46`, 1 micro): `-$201.00` net (`-$200` gross, `-$1.00` verified all-in fee). Audited 1-for-1 vs. backtest twin (`MATCHED / GREEN`, `+$1.00` total net drift).
  - Day 2 (`2026-12-22`, Stage 3 `v47`, 5 micros): **`+$835.00` net WIN** (`VORB SHORT 5`, `+$840` gross, `-$5.00` verified fees at `$1.00/RT` → **`$50,634.00`** settled cash, `+$634.00` cumulative Eval PnL, `$2,366.00` left to pass `$3,000`).
- **`v48 / v9 / MFFU v2` Execution-Speed & Multi-Fill Release (`R175 GO` + `SPD-021` + `R176`):** Adds startup `.NET` JIT pre-warming (`PrepareMethod`), deferred pre-submit `Note()`/`Print()`, monotonic microsecond timing (`dispatch timing ms` / `exit timing ms`), clean-state write skip, ordered multi-fill interleaved `CashProven` (`SPD-013`, 3.52M random trades verified), and combined-net cache-only evidence protection (`SPD-021`). Cold-start first-entry latency cut `12–17×` (`137–161 ms → 5.9–8.3 ms`), first exit `0.9–1.4 ms`. **All 4 strategy suites pass (`725/725` groups, `16,524/16,524` assertions, `480/480` Analyzer parity per family, `41/41` frozen Monday files byte-identical).**
- **Multi-Account / Multi-Firm Orchestrator (`tools/impl_fleet/` — Fleet v2):** Pinned to canonical `v48` / `v9` / `MFFU v2` hashes, with equal-time split-fill exposure intervals & interleaved cash proof (`SPD-022/023`, `52/52` Python + `481/481` PowerShell tests PASS).
- **Continuous-Improvement Telemetry & 1-for-1 Live Drift Auditor (`tools/impl_telemetry/`):** Offline, fail-open, privacy-sanitized SQLite + JSONL warehouse (`126/126` tests PASS, `R174` + `SPD-014/016` + `R176`), including NT8 `.ncd` binary bar decoder (`2,491/2,491` exact OHLC vs `MNQ_m1.parquet`), read-only `vps_bars_pull.ps1`/`vps_log_pull.ps1`, 1-for-1 backtest twin replay (`drift_audit.py`), `v48` millisecond timing ingestion (`exec_timings`), and always-on Astra 6.3 Ultra forensic speed sub-agent (`forensic_speed_agent.sh`).
- **Eval → Funded Rapid Promotion Kit (`tools/impl_promote/`):** Pinned to canonical `FastFunded50K v9` (`73b31987...`), fail-closed break-window cutover (`31/31` tests PASS).
- **Offline Research, Optimization & C# Parity Harness (top-level `research-harness/`, MNQ pack `research-harness/packs/mnq_fast50k/`, [`R177`](reviews/R177_research_harness_v1.md)):** Promoted from `tools/impl_research_harness/` to a top-level generic multi-instrument harness (futures today, equities ready; see `research-harness/PLAYBOOK.md` and `research-harness/README.md`) with `FastEval50K v48` + `FastFunded50K v9` as its first production pack (`160/160` unit tests PASS including all `127` MNQ parity/study tests + `33` cross-instrument tests, `0` diffs across `373,760` Gate A fields, `10/10` Gate B live Windows NT8.1.9.1 checks PASS on `a7-max` for `v48` + `v9` with `0` diffs, Gate C PASS, Gate D causal nanosecond TBBO cache PASS / live `UNCALIBRATED` `0/30` `v48` fills). Full `B=1000` paired block-bootstrap studies (`36,431` total hash-chained trials in `research-harness/packs/mnq_fast50k/ledger/trials.jsonl`) finalized in `research-harness/packs/mnq_fast50k/reports/V1_DECISION_REPORT.md`: **Q1 Payout/Reserve = `INSUFFICIENT_EVIDENCE`** (keep `fixed_2000_r500`), **Q2 Stuck Funded Account = `KEEP`** (`v9` `0.20/fixed_$400` unmodified), **Q3 Execution Cost = `INSUFFICIENT_EVIDENCE`** (`8.2/11.3` ticks/RT break-even on `unadj_dev`, awaiting `N >= 30` live `v48` fills).

## Folder Layout

| Folder / File | What |
|---|---|
| [`PROP_FIRM_STRATEGY_MAP.md`](PROP_FIRM_STRATEGY_MAP.md) | **Start here:** Master table mapping every prop firm, plan, feed, host, exact strategy class/SHA-256/namespace/state folder, parameter overrides, anti-mixup rules, and qualification gates. |
| [`STATE.md`](STATE.md) | Current operational state, owner decisions, build history, and timeline. |
| [`FastEval50K/`](FastEval50K) | LucidPro / BoxcarPrime / FundedNext evaluation builds (`v31`–`v48`; **`v46`** is frozen; **`v47`** archived; **`v48`** is active production). |
| [`FastFunded50K/`](FastFunded50K) | LucidPro / BoxcarPrime / FundedNext funded builds (`v1`–`v9`; **`v9`** Preset 11 is active production) + `preset11-reference/`. |
| [`FastEval50K_MFFU/`](FastEval50K_MFFU) | **MFFU Rapid EOD `$50K` Eval ONLY** (`v1` archived, **`v2`** active production: `155` groups, `3,791` checks; `EvalRiskFrac=0.25`, `DailyTargetCap=875`, `DailyEntryStop=650`, `MaxMicros=30`). |
| [`FastFunded50K_MFFU/`](FastFunded50K_MFFU) | **MFFU Rapid EOD `$50K` Sim-Funded ONLY** (`v1` archived, **`v2`** active production: `187` groups, `4,376` checks; Preset 21, `fDayCap=0`, `MaxMicros=30`, built-in 2026–2027 FOMC/CPI/NFP Tier-1 news blackout). |
| [`tools/`](tools) | Operational, monitoring & telemetry kits: **`impl_promote/`**, **`impl_telemetry/`**, **`impl_fleet/`**, frozen Monday v46 single-account tools (`impl_livewatch/`, `impl_vpskit/`, `impl_livehandoff/`), and DEMO install/rehearsal/drill/readiness kits. (The generic offline research & parity harness now lives at top-level `research-harness/`, with this suite in `research-harness/packs/mnq_fast50k/`.) Scripts, runbooks, pins and tests only; zero secrets or box evidence. |
| [`reviews/`](reviews) | Independent code reviews, tools reviews, and build reports. |
| [`briefs/`](briefs) | Review and implementation briefs. |
| [`log/`](log) | Study log (`LOG.md`) and historical handovers. |
| [`notes/`](notes) | Shared planning notes, checklists, and archived agent notes. |

## Updating Across All 3 Repositories

On the working machine:
```bash
bash /mnt/data/ats-strategies-backtests/NOTES/build_repo_folder.sh /tmp/repo_stage
bash /mnt/data/ats-strategies-backtests/NOTES/save_to_repos.sh /tmp/repo_stage/FastEval50K-FastFunded50K "<commit subject>"
```
The same `FastEval50K-FastFunded50K/` folder and top-level `PROP_FIRM_STRATEGY_MAP.md` are mirrored cleanly into all three private repositories (`ats-strategies`, `ninja-bot`, `orderflox-strategies`) until consolidated.

Private working material: do not publish.
