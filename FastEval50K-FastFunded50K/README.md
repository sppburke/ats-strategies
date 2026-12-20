# FastEval50K + FastFunded50K (Multi-Firm Prop Trading Suite)

**Start here:** **[`PROP_FIRM_STRATEGY_MAP.md`](PROP_FIRM_STRATEGY_MAP.md)** — the canonical, unambiguous mapping from every approved prop firm & account phase to its exact NinjaTrader 8 strategy class, C# namespace, state directory, SHA-256 hash, parameter overrides, and Fleet v2 alias prefix.

## Quick Firm → Algorithm Summary

All four strategies trade **MNQ (1-minute `Last`, `CME US Index Futures ETH`)**, daytime **`VORB` (`08:45–10:30 CT`, flat `11:15 CT`) + `VBreak2` (`11:30–14:15 CT`, flat `14:30 CT`)**, overnight Strategy 6 **OFF**, **`SafetyFlat = 15:05 CT`**, shortened-day guard, and Stage-2 bounded unverified entry-debit exit allowance. All four compile together into a single `NinjaTrader.Custom.dll` with zero symbol or state-folder collisions.

| Prop Firm & Plan | Eval Strategy | Funded Strategy | Max Micros | Fleet v2 Aliases |
|---|---|---|---|---|
| **LucidPro `$50K`** (Tradovate, `chi1`) | **[`FastEval50K v46`](FastEval50K/v46/FastEval50K.cs)** (`5b1eeadf...`) | **[`FastFunded50K v7`](FastFunded50K/v7/FastFunded50K.cs)** (`86acbce5...`, Preset 11) | `40` | `lucid_e*` / `lucid_f*` |
| **BoxcarPrime `$50K`** (Rithmic, FREE Boxcar VPS `chi2`) | **[`FastEval50K v46`](FastEval50K/v46/FastEval50K.cs)** (`5b1eeadf...`) *(separate Rithmic qual)* | **[`FastFunded50K v7`](FastFunded50K/v7/FastFunded50K.cs)** (`86acbce5...`, Preset 11) | `40` | `boxcar_e*` / `boxcar_f*` |
| **FundedNext Rapid Pro `$50K`** *(conditional on written ToS OK)* | **[`FastEval50K v46`](FastEval50K/v46/FastEval50K.cs)** (`5b1eeadf...`) | **[`FastFunded50K v7`](FastFunded50K/v7/FastFunded50K.cs)** (`86acbce5...`, Preset 11) | `40` | `fundednext_e*` / `fundednext_f*` |
| **MFFU Rapid EOD `$50K`** (Tradovate, `chi3`) | **[`FastEval50K_MFFU v1`](FastEval50K_MFFU/v1/FastEval50K_MFFU.cs)** (`59a9a43d...`, 30% cons cap `875`/`650`, `rf=0.25`) | **[`FastFunded50K_MFFU v1`](FastFunded50K_MFFU/v1/FastFunded50K_MFFU.cs)** (`6838974c...`, Preset 21 uncapped + Tier-1 news blackout) | `30` | `mffu_e*` / `mffu_f*` |
| **Tradeify `$300K`/`$150K`** *(§6.6 exclusive algo)* | **BANNED from MNQ / `Fast*` bots** | **BANNED from MNQ / `Fast*` bots** | — | *(rejected)* |

## Status (19 Dec 2026)

- **Account #1 (`LucidPro $50K`, `DLL OFF`, Chicago VPS `chi1`):** Fully provisioned, hardened, optimized (`1 ms` to Tradovate), and armed for **Monday 21 Dec 2026** on the **frozen single-account `v46` pipeline** (`FastEval50K v46`, `livewatch_ro`, `tools/impl_vpskit/vps_bundle_v46/`). Stage 1 dry observation runs Sun 20 Dec `17:05 CT`; Stage 2 (1-micro fee calibration) launches Mon 21 Dec `08:20 CT`; auto-Stage 3 (`MaxMicros=40`) unlocks only if live all-in fees verify `<= $2.90/RT` with zero anomalies; holiday switch-off Wed 23 Dec `16:15 CT`.
- **Firm-Specific MFFU Bots (`FastEval50K_MFFU v1` & `FastFunded50K_MFFU v1`):** Optimized via walk-forward IS (`2019–2023`) / OOS (`2024–2026`) backtesting, compiled cleanly (0 errors, 0 warnings, including joint 4-strategy compilation), independently reviewed by Codex, fixed, and regression-tested offline (`15/15` Eval groups / `158` checks; `21/21` Funded groups / `391` checks; `48/48` prohibited FOMC holds eliminated).
- **Multi-Account / Multi-Firm Orchestrator (`tools/impl_fleet/` — Fleet v2):** Built completely offline in isolation from Monday's frozen pipeline with strict 4-firm / 4-bot anti-mixup enforcement across Windows PowerShell + Python VPS-local replay + Linux orchestrator + 4 systemd timers + alias-scoped owner recovery tools. Reviewed independently by Codex and fixed.

## Folder Layout

| Folder / File | What |
|---|---|
| [`PROP_FIRM_STRATEGY_MAP.md`](PROP_FIRM_STRATEGY_MAP.md) | **Start here:** Master table mapping every prop firm, plan, feed, host, exact strategy class/SHA-256/namespace/state folder, parameter overrides, anti-mixup rules, and qualification gates. |
| [`STATE.md`](STATE.md) | Current operational state, owner decisions, build history, and timeline. |
| [`FastEval50K/`](FastEval50K) | LucidPro / BoxcarPrime / FundedNext evaluation builds (`v31`–`v46`; **`v46`** is live-deployed and frozen for Monday Account #1). |
| [`FastFunded50K/`](FastFunded50K) | LucidPro / BoxcarPrime / FundedNext funded builds (`v1`–`v7`; **`v7`** Preset 11 is staged for after Account #1 passes Eval) + `preset11-reference/`. |
| [`FastEval50K_MFFU/`](FastEval50K_MFFU) | **MFFU Rapid EOD `$50K` Eval ONLY** (`v1`): `FastEval50K_MFFU.cs`, `CHANGES.md`, standalone C# 7.3 compile script & 15-group regression suite (`EvalRiskFrac=0.25`, `DailyTargetCap=875`, `DailyEntryStop=650`, `MaxMicros=30`). |
| [`FastFunded50K_MFFU/`](FastFunded50K_MFFU) | **MFFU Rapid EOD `$50K` Sim-Funded ONLY** (`v1`, Preset 21): `FastFunded50K_MFFU.cs`, `CHANGES.md`, standalone C# 7.3 compile script & 21-group regression suite (`fDayCap=0`, `MaxMicros=30`, built-in 2026–2027 FOMC/CPI/NFP Tier-1 news blackout). |
| [`tools/`](tools) | Operational & monitoring kits: **`impl_fleet/`** (Fleet v2 multi-firm/multi-account orchestrator, `FLEET_V2.md`, Windows/Linux/systemd/owner scripts & suites), frozen Monday v46 single-account tools (`impl_livewatch/`, `impl_vpskit/`, `impl_livehandoff/`), and DEMO install/rehearsal/drill/readiness kits. Scripts, runbooks, pins and tests only; zero secrets or box evidence. |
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
