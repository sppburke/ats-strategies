# FastEval50K + FastFunded50K (Multi-Firm Prop Trading Suite)

**Start here:** **[`PROP_FIRM_STRATEGY_MAP.md`](PROP_FIRM_STRATEGY_MAP.md)** — the canonical, unambiguous mapping from every approved prop firm & account phase to its exact NinjaTrader 8 strategy class, C# namespace, state directory, SHA-256 hash, parameter overrides, and Fleet v2 alias prefix.

## Quick Firm → Algorithm Summary

All four strategies trade **MNQ (1-minute `Last`, `CME US Index Futures ETH`)**, daytime **`VORB` (opening range `08:30–08:45 CT`, evaluations `09:00–10:15 CT`, flat `11:15 CT`) + `VBreak2` (`11:30–14:00 CT`, flat `14:30 CT`)**, overnight Strategy 6 **OFF**, **`SafetyFlat = 15:05 CT`**, shortened-day guard, and Stage-2 bounded unverified entry-debit exit allowance. All four compile together into a single `NinjaTrader.Custom.dll` with zero symbol or state-folder collisions.

| Prop Firm & Plan | Eval Strategy | Funded Strategy | Max Micros | Fleet v2 Aliases |
|---|---|---|---|---|
| **LucidPro `$50K`** (Tradovate, `chi1`) | **[`FastEval50K v46`](FastEval50K/v46/FastEval50K.cs)** (`5b1eeadf...`, Mon Stage 1/2 FROZEN) → **[`v47`](FastEval50K/v47/FastEval50K.cs)** (`ca6bc941...`, Stage 3 + `TELEMETRY_V1`) | **[`FastFunded50K v7`](FastFunded50K/v7/FastFunded50K.cs)** (`86acbce5...`) → **[`v8`](FastFunded50K/v8/FastFunded50K.cs)** (`ee8399a5...`, Preset 11 + `TELEMETRY_V1`) | `40` | `lucid_e*` / `lucid_f*` |
| **BoxcarPrime `$50K`** (Rithmic, FREE Boxcar VPS `chi2`) | **[`FastEval50K v47`](FastEval50K/v47/FastEval50K.cs)** (`ca6bc941...`) *(separate Rithmic qual)* | **[`FastFunded50K v8`](FastFunded50K/v8/FastFunded50K.cs)** (`ee8399a5...`, Preset 11) | `40` | `boxcar_e*` / `boxcar_f*` |
| **FundedNext Rapid Pro `$50K`** *(conditional on written ToS OK, dedicated host `chi5`)* | **[`FastEval50K v47`](FastEval50K/v47/FastEval50K.cs)** (`ca6bc941...`) | **[`FastFunded50K v8`](FastFunded50K/v8/FastFunded50K.cs)** (`ee8399a5...`, Preset 11) | `40` | `fundednext_e*` / `fundednext_f*` |
| **MFFU Rapid EOD `$50K`** (Tradovate, `chi4`) | **[`FastEval50K_MFFU v1`](FastEval50K_MFFU/v1/FastEval50K_MFFU.cs)** (`0fb779c7...`, 30% cons cap `875`/`650`, `rf=0.25`) | **[`FastFunded50K_MFFU v1`](FastFunded50K_MFFU/v1/FastFunded50K_MFFU.cs)** (`a341404d...`, Preset 21 uncapped + Tier-1 news blackout) | `30` | `mffu_e*` / `mffu_f*` |
| **Tradeify `$300K`/`$150K`** *(§6.6 exclusive algo)* | **BANNED from MNQ / `Fast*` bots** | **BANNED from MNQ / `Fast*` bots** | — | *(rejected)* |

## Status (20 Dec 2026 — Stage 1 LIVE PASS + 5-Lens E2E Hardening + Continuous Telemetry Suite)

- **Account #1 (`LucidPro $50K`, `DLL OFF`, Chicago VPS `chi1`):** **Stage 1 dry observation PASSED LIVE** after `17:00 CT` CME reopen (`ranges 214`, `cash sessions 120`, `yardstick 555.63`, `active contract True`, `$50,000.00` confirmed cash, exact `Order Confirmation` auto-acked, loaded MVID pinned privately, `livewatch_ro` `verify` = `RESULT: PASS` & `live_check.sh evidence FastEval50K` = `LIVE OK`, cleanly disabled with `watchdog stopped` & stationary heartbeats, `0` orders/positions). Windows Update midweek auto-reboots locked out (`wuauserv` disabled, `Reboot_AC`/`Reboot_Battery` disabled, OpenSSH 10.4 `Automatic`/`Running`). Stage 2 (`MaxMicros=1`) launches Mon 21 Dec `08:20 CT`; **Stage 3 (`MaxMicros=40`) is held until `FastEval50K v47` compiles during Monday's `16:00–16:50 CT` break** after stopped-NT Trade #1 fee reconciliation (`<= $2.90/RT`); Tuesday Dec 22 fallback wakes cover any 0-trade Monday; holiday switch-off Wed 23 Dec `16:15 CT`. **Monday's 41 frozen `v46` files remain 100% byte-identical.**
- **Multi-Fill Hardened + `TELEMETRY_V1` Builds (`v47`, `v8`, `FastEval50K_MFFU v1`, `FastFunded50K_MFFU v1`):** Fixed verified multi-fill partial entry debits blocking timed exits (Lens 4 B1 + R170 B1.1–B1.4), live `$2.90/RT` stop-room sizing with 100% Analyzer parity (B5), clean 60s Stage-2 calibration HOLD handling (B2), and added fail-open structured `TELEMETRY_V1` JSON logging (`trade_complete` slippage/MFE/MAE/fill-fragmentation/drift, `signal_blocked`, `session_eod`, `safety_event`). Offline verification: `v47` (`107/107` groups, `1,344` assertions), `v8` (`112/112` groups, `1,346` assertions), `MFFU Eval` (`73/73` groups, `974` checks), `MFFU Funded` (`105/105` groups, `1,538` checks), `1,920/1,920` Analyzer parity checks, `30/30` byte-identical CSVs, joint 4-strategy C# 7.3 compile **0 errors / 0 warnings**, `live_eval.py` & `fleet_replay.py` PASS.
- **Continuous-Improvement Telemetry Warehouse (`tools/impl_telemetry/`):** Offline, fail-open, privacy-sanitized SQLite + JSONL warehouse (`schema.py`, `store.py`, `ingest.py`, `report.py`, `ops_probe.sh`, `vps_ops_probe.ps1`, `telemetry_sync.sh`, weekday `15:15 CT` `ats-telemetry-daily.timer`). Ingests BOTH frozen `v46` logs AND `TELEMETRY_V1` wire events, Fleet v2 / `live_watch` snapshots, live VPS ops probes (`+0.10 ms` NTP, NT8 RAM, disk, `sshd`), and prop-firm cash/payout ledgers to generate actionable execution-quality, live-vs-model drift, blocked-signal, ROI, and ops scorecards (`25/25` tests PASS, live `chi1` E2E verified).
- **Multi-Account / Multi-Firm Orchestrator (`tools/impl_fleet/` — Fleet v2):** Hardened against all Lens 5 blockers — **`33/33` Python + `481/481` PowerShell tests PASS**.

## Folder Layout

| Folder / File | What |
|---|---|
| [`PROP_FIRM_STRATEGY_MAP.md`](PROP_FIRM_STRATEGY_MAP.md) | **Start here:** Master table mapping every prop firm, plan, feed, host, exact strategy class/SHA-256/namespace/state folder, parameter overrides, anti-mixup rules, and qualification gates. |
| [`STATE.md`](STATE.md) | Current operational state, owner decisions, build history, and timeline. |
| [`FastEval50K/`](FastEval50K) | LucidPro / BoxcarPrime / FundedNext evaluation builds (`v31`–`v47`; **`v46`** is frozen for Mon Stage 1/2; **`v47`** fixes multi-fill timed exits & stop-room sizing for Stage 3). |
| [`FastFunded50K/`](FastFunded50K) | LucidPro / BoxcarPrime / FundedNext funded builds (`v1`–`v8`; **`v8`** Preset 11 carries the multi-fill B1/B5/B2 hardening) + `preset11-reference/`. |
| [`FastEval50K_MFFU/`](FastEval50K_MFFU) | **MFFU Rapid EOD `$50K` Eval ONLY** (`v1`, B1/B5/B2 + `TELEMETRY_V1`): `FastEval50K_MFFU.cs`, `CHANGES.md`, standalone C# 7.3 compile script & 73-group / 974-check regression suite (`EvalRiskFrac=0.25`, `DailyTargetCap=875`, `DailyEntryStop=650`, `MaxMicros=30`). |
| [`FastFunded50K_MFFU/`](FastFunded50K_MFFU) | **MFFU Rapid EOD `$50K` Sim-Funded ONLY** (`v1`, B1/B5/B2 + `TELEMETRY_V1`, Preset 21): `FastFunded50K_MFFU.cs`, `CHANGES.md`, standalone C# 7.3 compile script & 105-group / 1,538-check regression suite (`fDayCap=0`, `MaxMicros=30`, built-in 2026–2027 FOMC/CPI/NFP Tier-1 news blackout). |
| [`tools/`](tools) | Operational, monitoring & telemetry kits: **`impl_telemetry/`** (continuous-improvement SQLite/JSONL telemetry warehouse, privacy sanitizer, quant/ops scorecard reports, VPS ops probe & daily `15:15 CT` timer), **`impl_fleet/`** (Fleet v2 multi-firm/multi-account orchestrator, `FLEET_V2.md`, Windows/Linux/systemd/owner scripts & suites), frozen Monday v46 single-account tools (`impl_livewatch/`, `impl_vpskit/`, `impl_livehandoff/`), and DEMO install/rehearsal/drill/readiness kits. Scripts, runbooks, pins and tests only; zero secrets or box evidence. |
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
