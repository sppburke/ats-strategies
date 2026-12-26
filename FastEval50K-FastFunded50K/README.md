# FastEval50K + FastFunded50K (Multi-Firm Prop Trading Suite)

**Start here:** **[`PROP_FIRM_STRATEGY_MAP.md`](PROP_FIRM_STRATEGY_MAP.md)** — the canonical, unambiguous mapping from every approved prop firm & account phase to its exact NinjaTrader 8 strategy class, C# namespace, state directory, SHA-256 hash, parameter overrides, and Fleet v2 alias prefix.

## Quick Firm → Algorithm Summary

All four strategies trade **MNQ (1-minute `Last`, `CME US Index Futures ETH`)**, daytime **`VORB` (opening range `08:30–08:45 CT`, evaluations `09:00–10:15 CT`, flat `11:15 CT`) + `VBreak2` (`11:30–14:00 CT`, flat `14:30 CT`)**, overnight Strategy 6 **OFF**, **`SafetyFlat = 15:05 CT`**, shortened-day guard, and Stage-2 bounded unverified entry-debit exit allowance. All four compile together into a single `NinjaTrader.Custom.dll` with zero symbol or state-folder collisions.

| Prop Firm & Plan | Eval Strategy | Funded Strategy | Max Micros | Fleet v2 Aliases |
|---|---|---|---|---|
| **LucidPro `$50K`** (Tradovate, `chi1`) | **[`FastEval50K v46`](FastEval50K/v46/FastEval50K.cs)** (`5b1eeadf...`, FROZEN) → **[`v48`](FastEval50K/v48/FastEval50K.cs)** (`ded1f951...`, active live on `chi1`) → **[`v49`](FastEval50K/v49/FastEval50K.cs)** (`19f30325...`, `SPD-072` + `SPD-074`, signal-identical, Issue #7) | **[`FastFunded50K v7`](FastFunded50K/v7/FastFunded50K.cs)** (`86acbce5...`) → **[`v9`](FastFunded50K/v9/FastFunded50K.cs)** (`73b31987...`) → **[`v10`](FastFunded50K/v10/FastFunded50K.cs)** (`36717c41...`, Preset 11 + `SPD-072` + `SPD-074`, Issue #7) | `40` | `lucid_e*` / `lucid_f*` |
| **BoxcarPrime `$50K`** (Rithmic, FREE Boxcar VPS `chi2`) | **[`FastEval50K v49`](FastEval50K/v49/FastEval50K.cs)** (`19f30325...`) *(separate Rithmic qual)* | **[`FastFunded50K v10`](FastFunded50K/v10/FastFunded50K.cs)** (`36717c41...`, Preset 11) | `40` | `boxcar_e*` / `boxcar_f*` |
| **FundedNext Rapid Pro `$50K`** *(conditional on written ToS OK, dedicated host `chi5`)* | **[`FastEval50K v49`](FastEval50K/v49/FastEval50K.cs)** (`19f30325...`) | **[`FastFunded50K v10`](FastFunded50K/v10/FastFunded50K.cs)** (`36717c41...`, Preset 11) | `40` | `fundednext_e*` / `fundednext_f*` |
| **MFFU Rapid EOD `$50K`** (Tradovate, `chi4`) | **[`FastEval50K_MFFU v3`](FastEval50K_MFFU/v3/FastEval50K_MFFU.cs)** (`64aac0e3...`, 30% cons cap `875`/`650`, `rf=0.25`, `SPD-072/074`) | **[`FastFunded50K_MFFU v3`](FastFunded50K_MFFU/v3/FastFunded50K_MFFU.cs)** (`8df0641a...`, Preset 21 uncapped + Tier-1 news blackout + `SPD-072/074`) | `30` | `mffu_e*` / `mffu_f*` |
| **Tradeify `$300K`/`$150K`** *(§6.6 exclusive algo)* | **BANNED from MNQ / `Fast*` bots** | **BANNED from MNQ / `Fast*` bots** | — | *(rejected)* |

## Status (23 Dec 2026 — `v49`/`v10`/`MFFU v3` Live Reliability & Telemetry Upgrade, Issue #7)

- **`v49 / v10 / MFFU v3` Live Reliability & Telemetry Upgrade (Issue #7 — Signal-Identical):**
  - **`SPD-072`:** Bounded `15 ms` read-lock retry (`TryRead`) across all 26 zero-wait lock sites per build (preserving zero-wait `holdLock`/`ledgerLock` and lock ordering) with acquisition-specific `EvidenceContention` safety detail (`500` forced-hold + `800` natural multicore/CPU-0 races with `0` latches and `100%` scheduled-exit delivery).
  - **`SPD-074`:** Structured fail-open `TELEMETRY_V1` `signal_blocked` `reason="BarGap"` with optional `barMinute` (`0` = session-wide VBreak2 invalidity, `1..1440` = CT minute) and bucket-scoped `drift_audit.py` attribution (`144` live/preload + `4` failed-write tests).
  - **`SPD-003`:** Added `ntPriorityClass`, `ntStartTimeUtc`, and `logicalProcessorCount` to `vps_ops_probe.ps1`, `schema.py`, `store.py` (non-destructive 4-column migration), and `report.py` (same-host chronological restart detection + `NT_PRIORITY_DRIFT` / `NT_PROCESS_RESTART`).
  - **`SPD-075` & `v48+` Calibration:** Added exact unconditioned sequential model path accounting (`model_path_net`, `model_end_room`, `live_minus_model_path`) to `drift_audit.py` and bot-aware numeric `v48+` live execution calibration across `drift_audit.py` and `research-harness/src/harness/tbbo.py`.
  - **Verification:** All 4 strategy builds pass (`725` groups, `16,540` assertions, `0` diffs across `191,297`-bar old-vs-new parity), Fleet (`53` Python + `481` PowerShell), Promote (`31`), and masked Telemetry (including shared-log `v49` E2E pipeline test). All `v48/v9/v2` archives and `41/41` frozen Monday files remain byte-identical. Live `chi1` rollout waits for the first eligible verified-flat post-holiday maintenance break (`Mon Dec 28 16:00–16:50 CT`) per `AGENTS.md`.
- **Account #1 (`LucidPro $50K`, `DLL OFF`, Chicago VPS `chi1`):** Live on `FastEval50K v48` (Stage 3 active, `PriorityClass=High`, `4` logical processors). Mandatory pre-Christmas switch-off armed for Wed Dec 23 `16:15 CT`.
- **Previous Release (`22 Dec 2026` — `v48 / v9 / MFFU v2`, `R175/R176`):** Added startup `.NET` JIT pre-warming (`PrepareMethod`), deferred pre-submit `Note()`/`Print()`, monotonic microsecond timing (`dispatch timing ms` / `exit timing ms`), clean-state write skip, ordered multi-fill interleaved `CashProven` (`SPD-013`, 3.52M random trades verified), and combined-net cache-only evidence protection (`SPD-021`). Cold-start first-entry latency cut `12–17×` (`137–161 ms → 5.9–8.3 ms`), first exit `0.9–1.4 ms`.
- **Multi-Account / Multi-Firm Orchestrator (`tools/impl_fleet/` — Fleet v2):** Pinned to canonical `v49` / `v10` / `MFFU v3` hashes (`72/72` Python + `481/481` PowerShell tests PASS), including provisional 2027 CME shortened-session calendar, `_next_weekday` Monday-holiday morning reminders (`SPD-101`, Issue #30), optional `off_until` pause window, sibling private pulse state (`fleet_pulse.py`, `fleet-watch-pulse.{service,timer}`), strict Windows `fleet_accounts.json` heartbeat identity, and 2-of-2 trading-hours outage Telegram alerts (`SPD-114`, Issue #33).
- **Continuous-Improvement Telemetry & 1-for-1 Live Drift Auditor (`tools/impl_telemetry/`):** Offline, fail-open, privacy-sanitized SQLite + JSONL warehouse (`SPD-003/074/075`, Cycle 16 hardening `SPD-046/050/052/076/077/078/079`, Issue #30 `SPD-095/098/099/102` + `macro_calendar.py`, and Issue #33 `SPD-105/107/111/116/117/119`: model-relative `FPX` exit slippage across both `drift_audit.py` and `harness.tbbo` `execution_physics.v1` producers, separate simulated vs. real-money 30-fill provenance, `fill_to_stop_ms`/`exit_to_fill_ms`/`missing_working_stops` timing + `--backfill-fill-latencies`, partial-identity-safe plain-log scorecard reconciliation with combined cumulative+rolling `generatedUtc` freshness, blocked-signal model parity, tri-state `pendingReboot` with future-trigger checks, and unrounded workstation free-disk alarms).
- **Eval → Funded Rapid Promotion Kit (`tools/impl_promote/`):** Pinned to canonical `FastFunded50K v10` (`36717c41...`), fail-closed break-window cutover (`31/31` tests PASS).
- **Offline Research, Optimization & C# Parity Harness (top-level `research-harness/`, MNQ pack `research-harness/packs/mnq_fast50k/`, [`R177`](reviews/R177_research_harness_v1.md)):** Promoted from `tools/impl_research_harness/` to a top-level generic multi-instrument harness (futures today, equities ready; see `research-harness/PLAYBOOK.md` and `research-harness/README.md`) with `FastEval50K v48` + `FastFunded50K v9` as its first production pack (`160/160` unit tests PASS including all `127` MNQ parity/study tests + `33` cross-instrument tests, `0` diffs across `373,760` Gate A fields, `10/10` Gate B live Windows NT8.1.9.1 checks PASS on `a7-max` for `v48` + `v9` with `0` diffs, Gate C PASS, Gate D causal nanosecond TBBO cache PASS / live `UNCALIBRATED` `0/30` `v48` fills). Full `B=1000` paired block-bootstrap studies (`36,431` total hash-chained trials in `research-harness/packs/mnq_fast50k/ledger/trials.jsonl`) finalized in `research-harness/packs/mnq_fast50k/reports/V1_DECISION_REPORT.md`: **Q1 Payout/Reserve = `INSUFFICIENT_EVIDENCE`** (keep `fixed_2000_r500`), **Q2 Stuck Funded Account = `KEEP`** (`v9` `0.20/fixed_$400` unmodified), **Q3 Execution Cost = `INSUFFICIENT_EVIDENCE`** (`8.2/11.3` ticks/RT break-even on `unadj_dev`, awaiting `N >= 30` live `v48` fills).

## Folder Layout

| Folder / File | What |
|---|---|
| [`PROP_FIRM_STRATEGY_MAP.md`](PROP_FIRM_STRATEGY_MAP.md) | **Start here:** Master table mapping every prop firm, plan, feed, host, exact strategy class/SHA-256/namespace/state folder, parameter overrides, anti-mixup rules, and qualification gates. |
| [`STATE.md`](STATE.md) | Current operational state, owner decisions, build history, and timeline. |
| [`FastEval50K/`](FastEval50K) | LucidPro / BoxcarPrime / FundedNext evaluation builds (`v31`–`v49`; **`v46`** is frozen; **`v48`** active live on `chi1`; **`v49`** verified for post-holiday rollout). |
| [`FastFunded50K/`](FastFunded50K) | LucidPro / BoxcarPrime / FundedNext funded builds (`v1`–`v10`; **`v9`** archived; **`v10`** Preset 11 verified) + `preset11-reference/`. |
| [`FastEval50K_MFFU/`](FastEval50K_MFFU) | **MFFU Rapid EOD `$50K` Eval ONLY** (`v1`–`v2` archived, **`v3`** verified: `155` groups, `3,795` checks; `EvalRiskFrac=0.25`, `DailyTargetCap=875`, `DailyEntryStop=650`, `MaxMicros=30`). |
| [`FastFunded50K_MFFU/`](FastFunded50K_MFFU) | **MFFU Rapid EOD `$50K` Sim-Funded ONLY** (`v1`–`v2` archived, **`v3`** verified: `187` groups, `4,380` checks; Preset 21, `fDayCap=0`, `MaxMicros=30`, built-in 2026–2027 FOMC/CPI/NFP Tier-1 news blackout). |
| [`tools/`](tools) | Operational, monitoring & telemetry kits: **`impl_promote/`**, **`impl_telemetry/`**, **`impl_fleet/`**, frozen Monday v46 single-account tools (`impl_livewatch/`, `impl_vpskit/`, `impl_livehandoff/`), and DEMO install/rehearsal/drill/readiness kits. (The generic offline research & parity harness now lives at top-level `research-harness/`, with this suite in `research-harness/packs/mnq_fast50k/`.) Scripts, runbooks, pins and tests only; zero secrets or box evidence. |
| [`reviews/`](reviews) | Independent code reviews, tools reviews, and build reports. |
| [`briefs/`](briefs) | Review and implementation briefs. |
| [`log/`](log) | Study log (`LOG.md`) and historical handovers. |
| [`notes/`](notes) | Shared planning notes, checklists, and archived agent notes. |

## Updating Across Repositories

On the working machine, build the mirror and export it into a reviewed feature-branch worktree (never push directly to `main`):
```bash
bash ../ats-strategies-backtests/NOTES/build_repo_folder.sh /tmp/repo_stage
bash ../ats-strategies-backtests/NOTES/save_to_repos.sh --export-to <feature-worktree> /tmp/repo_stage/FastEval50K-FastFunded50K
```
Then verify all 41 frozen Monday baseline files remain unchanged, run local continuous integration and adversarial review, and publish via pull request (`dev-cycle`). Note: sibling private repositories (`ninja-bot`, `orderflox-strategies`) are mirrored on their own release cadence; check each repository's `FastEval50K-FastFunded50K/` pins independently.

Private working material: do not publish.
