---
name: strategy-research
description: >-
  Plan or run an authorized offline strategy-alpha research round for
  ats-strategies (currently locked to LucidPro $50,000 DLL_OFF MNQ) directly on
  the physically separated 2019-2023 real development slice through checksum
  lock for the lead's private 2024-2026-07-31 unseen exam. Focuses 100% on
  trading strategy alpha (signals, entries, stop-loss/take-profit structures,
  exits, and regime filters) with zero fleet-staggering grinding, zero unseen
  exam access, and zero live deployment authority.
---

# Strategy Research (Alpha Discovery)

Discover genuinely superior trading strategies for **Phase 1 LucidPro `$50,000` (`DLL_OFF`) MNQ** (until explicit owner pivot) by testing real strategy ideas directly on the physically separated **`2019–2023` real MNQ dual-feed development slice**, then locking only verified winners for the lead's **private `2024–2026-07-31` unseen exam**. `AGENTS.md` and `.agents/skills/research-harness/SKILL.md` apply without restatement.

Use `strategy-portfolio` for private exam execution, independent reproduction, portfolio sizing/staggering, NinjaTrader 8 parity, sealed holdout veto, and live promotion. Use `feature-spec`, `plan-review`, and `dev-cycle` for shared repository code changes.

## 1. Non-negotiable mission & data boundaries

1. **100% strategy alpha — ZERO account-staggering or payout-policy grinding.**
   - Every hypothesis must test **trading-strategy alpha itself**: genuinely new entry rules, stop-loss and take-profit geometry, trailing or volatility-scaled stops/targets, time exits, intraday/overnight session windows, or causal regime filters (either standalone replacements or additive overlays to `FastEval50K v48` + `FastFunded50K v9`).
   - Keep the LucidPro `$50,000` account policy strictly fixed to the standardized contractual baseline (`lucid_phase1_policy()`) throughout discovery so every dollar of improvement comes strictly from superior trading decisions, never from fleet staggering, rebuy-cooldown, or payout-cap manipulation. Account/fleet optimization lives downstream in `strategy-portfolio`.
2. **Strict three-way physical data firewall (`sandbox.sh --mode=agent --phase phase1 --worker-pack <pack> --dev-train`):**
   - **Visible read-only to `strategy-research` workers:** physically separated `2019-05-06 .. 2023-12-31` MNQ dual feeds (`harness.data.load_unadj_train()` and `harness.data.load_nt_backadj_train()`, verified by `dev_train/MANIFEST.sha256`), firewalled `<= 2023-12-31` multi-layer market context (`harness.context`: official US macro/FOMC calendar, prior-session Volatility Index term structure, Treasury yields, dealer QQQ gamma/vanna/charm exposure, CME open interest, 1-minute `ZN`/`ZT`/`ES`/`NQ` cross-asset bars, 1-minute Databento `BBO` spreads/imbalance, 1-minute `QQQ` signed order flow, and `2010–2018` full-size `NQ` pre-history via `load_pre2019_nq_grid()`, verified by `dev_train/context/MANIFEST.sha256`), outcome-blind `execution_physics.json`, and the read-only `14,214`-paper library (`query_papers_ro.py`).
   - **Strictly hidden outside the sandbox (ZERO access):** `2024-01-01 .. 2026-07-31` private unseen exam bars (`mnq_*_dev_2019_20260731.parquet`), Jan–May `2026` TBBO quote archives (`mnq_tbbo_*_202601_05.parquet`), `registry/private_exam/` exam answers, Phase 3 `MES`/`MGC` data, live telemetry/drift files, and the `2026-08-01 .. 2026-10-28` sealed holdout.
   - Never widen mounts, never inspect private exam outputs, and never use unseen exam or holdout answers to design, tune, or rank a search.

## 2. Literature search first (`~/git/academic-papers`)

Before writing code, query the local read-only `14,214`-document quantitative library inside the worker sandbox:

```bash
python3 -B research-harness/scripts/query_papers_ro.py query --query "<mechanism, stop/target, microstructure, or regime query>" --top-k 8
python3 -B research-harness/scripts/query_papers_ro.py research-brief --query "<hypothesis topic>" --top-k 12
```

Record the economic mechanism, who takes the other side, retrieved citations (`title`, `topic`, `file`, page/chunk), and falsifier in `RESULT.md` / `HYPOTHESIS.md`. Never re-grind closed dead-ends (`VORB`/`VBreak2` inner-rule micro-tweaks, account-setting grids, V1 `Q2`, `SPD-011` passive breakout limits, cross-instrument `ES`/`RTY` filters, or the `13` rejected MNQ fade/sweep rules).

## 3. Screen honestly on real `2019–2023` development data

Start `RESULT.md` immediately and keep it truthful (recording failures and nulls so zero work is lost). Inside the assigned pack directory (`research-harness/packs/<pack>/`):

1. **Causal strategy contract (`strategy.py`):** Implement a self-contained `strategy.py` exporting `MODE` (`"standalone"` or `"composite"`), `EVAL_MODE` (`"same"` or `"incumbent_v48"`), `PARAM_GRID` (`<= 2` monotonic free parameters / `<= 4` actable arms), and `generate_events(grid, instrument, params)` returning `GENERIC_EVENT_COLUMNS` (`int64` `(n, 7)` with whole-tick `stop_ticks >= 1`, `0 < exit_m <= min(1365, session_end)`).
2. **Mandatory pre-registration checks on BOTH `2019–2023` feeds (`unadj_train` + `nt_backadj_train`):**
   - Full causality suite (`lucid_bridge.verify_causality_suite`: future-bar perturbations + truncated-future `NaN` probes) plus a deliberately peeking negative test and six hand-worked trades.
   - Set `relative_half_edge=False` for all back-adjusted generic runs.
   - Report **chronological yearly performance (`2020`, `2021`, `2022`, `2023`)** on both standardized LucidPro `$50K` cash (`lucid_phase1_policy()`) AND raw 1-micro trade-level edge (profit factor, net ticks/trade, trade count, max drawdown, trade-day overlap with incumbent `VORB`/`VBreak2`, and **explicit `2021` chop-year survival**).
   - **Parameter-plateau check:** verify `+-15%` neighboring parameter stability (reject spiky single-point optima).
   - **Delayed-entry check:** shift decisions `+1` bar via `harness.private_exam.shift_events_entry_delay(events, 1)` and confirm positive net edge survives delay.
   - **Full friction stress survival:** verify positive after-tax cash and nonnegative gain over `incumbent_v9` under `base`, `half_edge`, `all_in_3.30`, `track2_2tick`, `track2_4tick`, `list_223`, `target_first`, and diagnostic `measured_1`, with **solvency strictly no worse than unmodified `incumbent_v9` on every cell** (`p_ruin <= incumbent_p_ruin` everywhere — enforcing exact `0.0` whenever unmodified stock is `0.0`, capped at `<= 0.0002` on base runs and `<= 0.001` on stresses including `measured_1`) and worst-5% outlay `<= $5,000`. Also report chronological half averages across 21 consecutive start offsets (reducing Week-1 start-date sensitivity under stock `stop_after_fails=3`).
   - **Honest development trial count:** log the exact count of distinct hypotheses and parameter arms evaluated during development (no silent pruning).

## 4. Freeze and lock for one private exam (`REGISTRATION.md` + `REGISTRATION.sha256`)

Only when a candidate clears **every** development mark above (beating both `incumbent_v9` and `no_trade` across both `2019–2023` feeds, `21`-start chronological halves, plateau check, delayed entry, and all mandatory stresses with `p_ruin <= incumbent_p_ruin` everywhere):

1. Write `REGISTRATION.md` freezing exact strategy rules, `MODE` (`standalone` or `composite`), `EVAL_MODE` (`same` or `incumbent_v48`), exact `PARAM_GRID` arms (`<= 4`), mechanism rationale, citations, development trial count, and `2019–2023` development metrics (matching the explicit `MODE`, `EVAL_MODE`, and `PARAM_GRID` constants exported in self-contained `strategy.py`).
2. Write `REGISTRATION.sha256` from inside the pack directory covering `REGISTRATION.md` and self-contained `strategy.py` (`sha256sum REGISTRATION.md strategy.py > REGISTRATION.sha256`).
3. **Stop immediately at lock.** Do not modify registered files after hashing, do not touch unseen `2024–2026-07-31` exam data, and hand off cleanly to the lead (`strategy-portfolio`).

If no candidate beats the development bar, leave no `REGISTRATION.sha256`, record all tested ideas and failure diagnostics cleanly in `RESULT.md`, and close out so future rounds never repeat the same dead end.

## 5. Worker concurrency & resource rules

Launch Stage-1 `strategy-research` workers via `research-harness/scripts/run_phase1_worker.sh --phase phase1 --dev-train --runner claude-da` (strictly capped at **`1` simultaneous Opus 5.6 max research agent** going forward, maximizing mission depth and upgrade leverage on every loop) or `--runner multicodex` when quota is available, preserving `sandbox.sh` CPU/RAM/disk headroom limits (`--min-mem-gib 10`) and clean scratch hygiene.
