# FastEval50K + FastFunded50K (Multi-Firm Prop Trading Suite)

**Start here:** **[`PROP_FIRM_STRATEGY_MAP.md`](PROP_FIRM_STRATEGY_MAP.md)** — the canonical, unambiguous mapping from every approved prop firm & account phase to its exact NinjaTrader 8 strategy class, C# namespace, state directory, SHA-256 hash, parameter overrides, and Fleet v2 alias prefix.

## Quick Firm → Algorithm Summary

All four strategies trade **MNQ (1-minute `Last`, `CME US Index Futures ETH`)**, daytime **`VORB` (opening range `08:30–08:45 CT`, evaluations `09:00–10:15 CT`, flat `11:15 CT`) + `VBreak2` (`11:30–14:00 CT`, flat `14:30 CT`)**, overnight Strategy 6 **OFF**, **`SafetyFlat = 15:05 CT`**, shortened-day guard, and Stage-2 bounded unverified entry-debit exit allowance. All four compile together into a single `NinjaTrader.Custom.dll` with zero symbol or state-folder collisions.

| Prop Firm & Plan | Eval Strategy | Funded Strategy | Max Micros | Fleet v2 Aliases |
|---|---|---|---|---|
| **LucidPro `$50K`** (Tradovate, `chi1`) | **[`FastEval50K v46`](FastEval50K/v46/FastEval50K.cs)** (`5b1eeadf...`, Mon Stage 1/2 FROZEN) → **[`v47`](FastEval50K/v47/FastEval50K.cs)** (`3eb0c124...`, Stage 3 + `TELEMETRY_V1` + `R172 GO` BIP fix) | **[`FastFunded50K v7`](FastFunded50K/v7/FastFunded50K.cs)** (`86acbce5...`) → **[`v8`](FastFunded50K/v8/FastFunded50K.cs)** (`98c2efd4...`, Preset 11 + `TELEMETRY_V1` + `R172 GO` BIP fix) | `40` | `lucid_e*` / `lucid_f*` |
| **BoxcarPrime `$50K`** (Rithmic, FREE Boxcar VPS `chi2`) | **[`FastEval50K v47`](FastEval50K/v47/FastEval50K.cs)** (`3eb0c124...`) *(separate Rithmic qual)* | **[`FastFunded50K v8`](FastFunded50K/v8/FastFunded50K.cs)** (`98c2efd4...`, Preset 11) | `40` | `boxcar_e*` / `boxcar_f*` |
| **FundedNext Rapid Pro `$50K`** *(conditional on written ToS OK, dedicated host `chi5`)* | **[`FastEval50K v47`](FastEval50K/v47/FastEval50K.cs)** (`3eb0c124...`) | **[`FastFunded50K v8`](FastFunded50K/v8/FastFunded50K.cs)** (`98c2efd4...`, Preset 11) | `40` | `fundednext_e*` / `fundednext_f*` |
| **MFFU Rapid EOD `$50K`** (Tradovate, `chi4`) | **[`FastEval50K_MFFU v1`](FastEval50K_MFFU/v1/FastEval50K_MFFU.cs)** (`050e3146...`, 30% cons cap `875`/`650`, `rf=0.25`) | **[`FastFunded50K_MFFU v1`](FastFunded50K_MFFU/v1/FastFunded50K_MFFU.cs)** (`174a85bd...`, Preset 21 uncapped + Tier-1 news blackout) | `30` | `mffu_e*` / `mffu_f*` |
| **Tradeify `$300K`/`$150K`** *(§6.6 exclusive algo)* | **BANNED from MNQ / `Fast*` bots** | **BANNED from MNQ / `Fast*` bots** | — | *(rejected)* |

## Status (21 Dec 2026 — Stage 2 Trade #1 Reconciled + Live NT8.1.9.3 `BarsInProgress` Fix `R172 GO` + Fleet v2 `v47`/`v8`)

- **Account #1 (`LucidPro $50K`, `DLL OFF`, Chicago VPS `chi1`):** **Stage 2 Calibration Trade #1 (`09:00:00–09:49:08 CT`, `VORB SHORT 1 MNQ 03-27 @ 28032.00`, stopped `28132.00`, 0.0 ticks stop slippage) COMPLETED & RECONCILED.** Independently verified LucidPro's live MNQ fee route: **`VerifiedRoundTurn = $1.00/RT`** (**2× cheaper than `$2.00` model**), **`CashOnlyEntryPerMicro = $0.50`/side** (single cash-only debit per side, `Execution.Commission = $0.00`; settled cash `$49,799.00`, `$1,799` remaining eval room). Authoritative stopped-NT 17-key reconciliation applied & verified; headless NT8 `.wav` sound paths cleared.
- **Live-Only NT8.1.9.3 Multi-Series `PositionAccount` Fix (`R172 — VERDICT: GO`):** Stage 2 caught a live-only NT8.1.9.3 bug where `WatchTick()` (`TriggerCustomEvent` without `barsSeriesIndex=0`) and async callbacks ran with `BarsInProgress == 1` (59-min series), reading `PositionAccount = PositionsAccount[1] = Flat(0)` and latching false `HOLD` + `ownershipLost` 25s after entry. Fixed across all four next-gen strategies (`v47`, `v8`, `FastEval50K_MFFU v1`, `FastFunded50K_MFFU v1`) using explicit primary-series `Positions[0]` / `PositionsAccount[0]` / `Instruments[0]` + 3-argument `TriggerCustomEvent(..., 0, null)` + primary-series telemetry reads, plus realistic `BIP=1` stub & negative-control regressions (**409/409 test groups, 5,318 assertions, 480/480 Analyzer parity per suite, joint compile 0 errors/0 warnings, 41/41 frozen Monday files byte-identical**).
- **Multi-Account / Multi-Firm Orchestrator (`tools/impl_fleet/` — Fleet v2):** Pinned to canonical `v47` / `v8` / `MFFU v1` hashes and live-verified on LucidPro's exact single-debit `$1.00 / $0.50` + 2 ms gross + `TELEMETRY_V1` cadence (**34/34 Python + 481/481 PowerShell tests PASS**, `issues == []`, `measuredFeePerSideUSD == 0.50`). Deploys with `FastEval50K v47` during Monday's `16:05–16:50 CT` CME break, enabling Stage 3 (`MaxMicros=40`) cleanly after the `17:00 CT` reopen.
- **Continuous-Improvement Telemetry Warehouse (`tools/impl_telemetry/`):** Offline, fail-open, privacy-sanitized SQLite + JSONL warehouse (`42/42` tests PASS, `R173 GO`), including read-only VPS-masked live log pull (`vps_log_pull.ps1` + `log_pull.sh` wired into `telemetry_sync.sh`) + `ops_probe.sh` live-verified on `chi1` (`rejected=0`, `0` leaks, weekday `15:15 CT` `ats-telemetry-daily.timer`).
- **Eval → Funded Rapid Promotion Kit (`tools/impl_promote/`):** Fail-closed break-window cutover from `FastEval50K v47` to `FastFunded50K v8` (`promote_eval_to_funded_v8.ps1` + `fleet_promote_cutover.py` + runbook, `31/31` tests PASS, `R173 GO`) — enforces `16:00–16:48 CT` window, hash verification, atomic Fleet v2 retirement/enrollment, rollback, and `-PinLoadedMvid`.

## Folder Layout

| Folder / File | What |
|---|---|
| [`PROP_FIRM_STRATEGY_MAP.md`](PROP_FIRM_STRATEGY_MAP.md) | **Start here:** Master table mapping every prop firm, plan, feed, host, exact strategy class/SHA-256/namespace/state folder, parameter overrides, anti-mixup rules, and qualification gates. |
| [`STATE.md`](STATE.md) | Current operational state, owner decisions, build history, and timeline. |
| [`FastEval50K/`](FastEval50K) | LucidPro / BoxcarPrime / FundedNext evaluation builds (`v31`–`v47`; **`v46`** is frozen for Mon Stage 1/2; **`v47`** fixes multi-fill timed exits & stop-room sizing for Stage 3). |
| [`FastFunded50K/`](FastFunded50K) | LucidPro / BoxcarPrime / FundedNext funded builds (`v1`–`v8`; **`v8`** Preset 11 carries the multi-fill B1/B5/B2 hardening) + `preset11-reference/`. |
| [`FastEval50K_MFFU/`](FastEval50K_MFFU) | **MFFU Rapid EOD `$50K` Eval ONLY** (`v1`, B1/B5/B2 + `TELEMETRY_V1`): `FastEval50K_MFFU.cs`, `CHANGES.md`, standalone C# 7.3 compile script & 73-group / 974-check regression suite (`EvalRiskFrac=0.25`, `DailyTargetCap=875`, `DailyEntryStop=650`, `MaxMicros=30`). |
| [`FastFunded50K_MFFU/`](FastFunded50K_MFFU) | **MFFU Rapid EOD `$50K` Sim-Funded ONLY** (`v1`, B1/B5/B2 + `TELEMETRY_V1`, Preset 21): `FastFunded50K_MFFU.cs`, `CHANGES.md`, standalone C# 7.3 compile script & 105-group / 1,538-check regression suite (`fDayCap=0`, `MaxMicros=30`, built-in 2026–2027 FOMC/CPI/NFP Tier-1 news blackout). |
| [`tools/`](tools) | Operational, monitoring & telemetry kits: **`impl_promote/`** (Eval → Funded `FastFunded50K v8` rapid break-window promotion kit, `31/31` tests, `R173 GO`), **`impl_telemetry/`** (continuous-improvement SQLite/JSONL telemetry warehouse, read-only VPS-masked live log mirror, quant/ops scorecards & daily `15:15 CT` timer, `42/42` tests, `R173 GO`), **`impl_fleet/`** (Fleet v2 multi-firm/multi-account orchestrator, `FLEET_V2.md`, Windows/Linux/systemd/owner scripts & suites), frozen Monday v46 single-account tools (`impl_livewatch/`, `impl_vpskit/`, `impl_livehandoff/`), and DEMO install/rehearsal/drill/readiness kits. Scripts, runbooks, pins and tests only; zero secrets or box evidence. |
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
