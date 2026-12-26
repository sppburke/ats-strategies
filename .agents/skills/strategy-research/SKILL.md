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
   - **Visible read-only to `strategy-research` workers:** physically separated `2019-05-06 .. 2023-12-31` MNQ dual feeds (`harness.data.load_unadj_train()` and `harness.data.load_nt_backadj_train()`, verified by `dev_train/MANIFEST.sha256`), firewalled `<= 2023-12-31` multi-layer market context (`harness.context`: official US macro/FOMC calendar, prior-session Volatility Index term structure, Treasury yields, dealer QQQ gamma/vanna/charm exposure, CME open interest, 1-minute `ZN`/`ZT`/`ES`/`NQ` cross-asset bars, 1-minute Databento `BBO` spreads/imbalance, 1-minute `QQQ` signed order flow, and `2010–2018` full-size `NQ` pre-history via `load_pre2019_nq_grid()`, verified by `dev_train/context/MANIFEST.sha256`), shared strictly-`<= 2023-12-31` cumulative priors (`research-harness/packs/DEV_TRAIN_PRIORS.md`), shared vectorized workbench (`harness.research_lab`), outcome-blind `execution_physics.json`, and the read-only `14,214`-paper library (`query_papers_ro.py`).
   - **Strictly hidden outside the sandbox (ZERO access):** `/mnt/data/market-data/` (canonical raw/derived market-data hub — workers never read raw hub files directly; see `.agents/skills/market-data-hub/SKILL.md`), `2024-01-01 .. 2026-07-31` private unseen exam bars (`mnq_*_dev_2019_20260731.parquet`), Jan–May `2026` TBBO quote archives (`mnq_tbbo_*_202601_05.parquet`), `registry/private_exam/` exam answers, `research-harness/README.md` (physically unmounted in `--dev-train` so post-2023 summary tables stay outside the sandbox), Phase 3 `MES`/`MGC` data, live telemetry/drift files, and the `2026-08-01 .. 2026-10-28` sealed holdout.
   - Never widen mounts, never inspect private exam outputs, and never use unseen exam or holdout answers to design, tune, or rank a search.

## 1b. Concurrency-adaptive potency operating modes (`--concurrency N`)

Adapt worker compute budget, mission structure, and freezing discipline to the active concurrency **`N`** so every authorized subagent produces maximum strategy-upgrade impact:

| Active workers `N` | Sandbox budget (`--concurrency N`) | Research topology & potency rules |
|---|---|---|
| **`N = 1` (Flagship Deep-Cycle)** | `90m` (`5400s`), `8` cores (`800%`), `12G` RAM, `6` Numba threads | **Never spend `N = 1` on random darts or blind wide grids.** Lead applies the **Component Bank -> Clean Synthesis** workflow using `DEV_TRAIN_PRIORS.md`: bank orthogonal cross-decade (`2011–2018` + `2020–2023`) zero-extra-ruin building blocks even when solo gain is `+$350–$900/yr`, and synthesize `2–3` strictly orthogonal components into ONE low-parameter strategy (orthogonal expected gains add linearly while noise grows as `sqrt(k)`). Inside the 90-minute budget, run a **4-phase deep cycle**: (1) read `DEV_TRAIN_PRIORS.md` + query academic papers, (2) two-pass mechanism decomposition + plateau/clock-shift/delay engineering on `2011–2018` `pre_nq` (rescaled `R`/yr) and/or `2020–2021` `MNQ` via `harness.research_lab`, (3) freeze `<= 2` clean arms in `ledger/FREEZE.json` and open untouched internal holdback ONCE, (4) if holdback passes, run full `B=2000` 3-seed verification (`research_lab.verify_candidate_full`) and lock **exactly `1` primary arm** (max `2`). After completion, lead immediately distills all `<= 2023-12-31` findings & surviving components back into `DEV_TRAIN_PRIORS.md` so every sequential cycle compounds. |
| **`N = 2..5` (Orthogonal Multi-Pillar Wave — active default `N = 2`)** | `45m` (`2700s`), `4` cores (`400%`), `8G` RAM, `4` Numba threads | **Strictly zero hypothesis overlap across slots.** Pair or partition slots across distinct structural dimensions: Mechanism-Surgery / Deeper (upgrading the best live or prior OOS lead), Orthogonal Institutional-Context (distinct data layers), and 14-Year Standalone / Untested-Literature (`pre_nq` discovery -> frozen -> untouched `MNQ`) — at `N = 2`, pair two non-overlapping dimensions per wave and rotate the third across waves. Whenever `>= 2` orthogonal mechanisms survive holdback, dedicate one slot to clean low-parameter synthesis. |
| **`N >= 6` (Parallel Funnel + Verifiers + Auditors)** | `30m` (`1800s`), `2` cores (`200%`), `6G` RAM, `2` Numba threads | Split the swarm into **~70% Fast Falsifier Scouts** (screen sharply defined mechanisms on `2011–2018` `pre_nq` or `2020–2021` `MNQ` ONLY; leave `2022–2023` unopened unless `t >= 3.0`, clock-invariant, and `+1`-bar delay-positive), **~20% Deep Verifiers / Mechanism Surgeons** (take only top scout survivors through solvency/exit engineering, untouched holdback, and `REGISTRATION.sha256`), and **~10% Red-Team Auditors** (attack candidates for roll-gap bugs, clock artifacts, `VBreak2` displacement, and multiple-testing shrinkage before spending any private exam). |

## 2. Explain the Mechanism First, Anti-Amnesia Priors & Literature Search (`DEV_TRAIN_PRIORS.md` + `~/git/academic-papers`)

1. **Read `research-harness/packs/DEV_TRAIN_PRIORS.md` FIRST** (strictly `<= 2023-12-31`, starting with Section 0 "How Our Live Alpha Works") so you inherit every verified live-alpha mechanism, payoff rule, data-hygiene rule, closed dead-end, and open structural clue without burning minutes rediscovering solved facts.
2. **Mandatory "Explain the Mechanism First" gate (BEFORE writing strategy code):** Query the local read-only `14,214`-document quantitative library first, then write a concise mechanism section in `HYPOTHESIS.md` / `RESULT.md` answering four concrete questions before running any strategy search:
   - **How live alpha works in this window:** Explain how `VORB` and/or `VBreak2` generate or leak edge in your target window, and prove by construction how your rule avoids displacing winning legs (`VORB` `+27 R/yr`, `VBreak2` long `+34.4 R/yr` in `2020–2023`) or explicitly earns well above the displaced leg budget.
   - **Economic mechanism & counterparty:** State who takes the other side (e.g., forced hedging, benchmark rebalancing, institutional execution flow) and why that flow creates persistent price impact after `1`-bar entry delay and costs.
   - **Regime-shift survival (`<= 2` parameters):** Explain why the mechanism should survive both low-volatility (`2011–2018`) and high-volatility (`2020–2023`) regimes without clock-phase fragility or multi-threshold stacking.
   - **Non-overlap with closed dead ends:** Confirm why the closed families in `DEV_TRAIN_PRIORS.md` do not already falsify this mechanism.
3. **Reuse `harness.research_lab` immediately** (`one_micro_report`, `screen_dev_train`, `verify_candidate_full`) instead of writing 300 lines of custom baseline/bootstrap/solvency boilerplate.
4. Query the local read-only `14,214`-document quantitative library inside the worker sandbox:

```bash
python3 -B research-harness/scripts/query_papers_ro.py query --query "<mechanism, stop/target, microstructure, or regime query>" --top-k 8
python3 -B research-harness/scripts/query_papers_ro.py research-brief --query "<hypothesis topic>" --top-k 12
```

Record the economic mechanism, who takes the other side, retrieved citations (`title`, `topic`, `file`, page/chunk), and falsifier in `RESULT.md` / `HYPOTHESIS.md`. Never re-grind closed dead-ends (`VORB`/`VBreak2` inner-rule micro-tweaks, account-setting grids, V1 `Q2`, `SPD-011` passive breakout limits, cross-instrument `ES`/`RTY` filters, or the `13` rejected MNQ fade/sweep rules).

## 3. Screen honestly on real `2019–2023` development data

Start `RESULT.md` immediately and keep it truthful (recording failures and nulls so zero work is lost). Inside the assigned pack directory (`research-harness/packs/<pack>/`):

1. **Causal strategy contract (`strategy.py`):** Implement a self-contained `strategy.py` exporting `MODE` (`"standalone"` or `"composite"`), `EVAL_MODE` (`"same"` or `"incumbent_v48"`), `PARAM_GRID` (`<= 2` monotonic free parameters / `<= 4` actable arms), and `generate_events(grid, instrument, params)` returning `GENERIC_EVENT_COLUMNS` (`int64` `(n, 7)`) or `EXTENDED_GENERIC_EVENT_COLUMNS` (`int64` `(n, 10)` appending `be_trigger_ticks`, `trail_ticks`, `risk_scale_bps` in `1..10000` for bar-close causal breakeven/trailing stops and downward conviction risk scaling) with whole-tick `stop_ticks >= 1`, `0 < exit_m <= min(1365, session_end)`.
2. **Mandatory pre-registration checks on BOTH `2019–2023` feeds (`unadj_train` + `nt_backadj_train`) via `harness.research_lab`:**
   - **14-year `pre_nq` ranking rule:** When screening on `2010–2018` `pre_nq` (`load_pre2019_nq_grid()`), ALWAYS rank by volatility-rescaled 1-micro `R`/yr (`research_lab.one_micro_report(..., rescaled_yard_pts=195.0)`), Sharpe, profit factor, and positive years (`>= 6/8` across `2011–2018`) — NOT raw unscaled `2011–2018` fleet cash (where fixed fees and the 40-micro cap distort payout rates at old index prices).
   - **Per-`(sleeve, side)` causality suite** (`lucid_bridge.verify_causality_suite`, probing chronological quantiles AND `5` chronological points per distinct `(sleeve_id, side)` pair with future-bar perturbations + truncated-future `NaN` probes) plus a deliberately peeking negative test and six hand-worked trades.
   - Set `relative_half_edge=False` for all back-adjusted generic runs.
   - Report **chronological yearly performance (`2020`, `2021`, `2022`, `2023`)** on both standardized LucidPro `$50K` cash (`lucid_phase1_policy()`) AND raw 1-micro trade-level edge (profit factor, net `R`/trade, trade count, max drawdown, trade-day overlap & daily correlation with incumbent `VORB`/`VBreak2`, and **explicit `2021` chop-year survival**).
   - **Parameter-plateau & clock-shift checks:** verify `+-15%` neighboring parameter stability and clock-shift invariance (reject spiky single-point optima and clock-phase artifacts).
   - **Delayed-entry check (two-part fair surgical-upgrade rule):** For `MODE = "composite"` and brand-new `MODE = "standalone"` entries, shift decisions `+1` bar via `harness.private_exam.shift_events_entry_delay(events, 1)` and confirm positive net gain over undelayed stock. When a `standalone` arm surgically preserves exact unmodified incumbent `(day, dec_m, sleeve, side)` entry keys, `private_exam` and `research_lab.verify_candidate_full` apply BOTH: (a) shift every brand-new / non-incumbent-matched entry `+1` bar (`shift_new_events_entry_delay`) against undelayed stock, AND (b) shift every entry `+1` bar on both candidate and stock (`shift_tape_entry_delay`) and require `delayed_cand > $0`, `delayed_cand > delayed_stock`, and `p_ruin <= delayed_stock_p_ruin`. Note that `verify_candidate_full`'s `solvency_all_ok` checks ruin and outlay only (including `delay_base` and `delay_symmetric`); always verify positive `mean` and `delta` in both `delay_base` and `delay_symmetric` directly.
   - **Full friction stress survival & 3-seed `L21`/`L63` solvency:** verify positive after-tax cash and nonnegative gain over `incumbent_v9` under `base`, `half_edge`, `all_in_3.30`, `track2_2tick`, `track2_4tick`, `list_223`, `target_first`, and diagnostic `measured_1`, with **solvency strictly no worse than unmodified `incumbent_v9` on every single `L21` and `L63` cell across all 3 independent seeds** (`p_ruin <= incumbent_p_ruin` everywhere — enforcing exact `0.0` whenever unmodified stock is `0.0`, capped at `<= 0.0002` on base runs and `<= 0.001` on stresses including `measured_1`) and worst-5% outlay `<= $5,000`. Also report chronological half averages across 21 consecutive start offsets.
   - **Honest development trial count & statistical power:** log the exact count of distinct hypotheses and parameter arms evaluated during development (plus Romano-Wolf stepdown FWER across tested arms). Target **`>= +$1,500/yr` (`p <= 0.04` on both feeds)**; recognize that beating a `2.7`-Sharpe baseline over 4 years typically requires `+$1,800–$2,600/yr` or sharp variance/stopout compression.

## 4. Freeze and lock for one private exam (`REGISTRATION.md` + `REGISTRATION.sha256`)

Only when a candidate clears **every** development mark above (beating both `incumbent_v9` and `no_trade` across both `2019–2023` feeds, `21`-start chronological halves, plateau/clock-shift checks, delayed entry, and all mandatory stresses with `p_ruin <= incumbent_p_ruin` across 3 seeds):

1. Write `REGISTRATION.md` freezing exact strategy rules, `MODE` (`standalone` or `composite`), `EVAL_MODE` (`same` or `incumbent_v48`), **exactly `1` primary arm (or at most `2` — never diluting private-exam BH-FDR power with exploratory ablations; keep ablations in `RESULT.md`)**, mechanism rationale, citations, development trial count, and `2019–2023` development metrics (matching the explicit `MODE`, `EVAL_MODE`, and `PARAM_GRID` constants exported in self-contained `strategy.py`).
2. Write `REGISTRATION.sha256` from inside the pack directory covering `REGISTRATION.md` and self-contained `strategy.py` (`sha256sum REGISTRATION.md strategy.py > REGISTRATION.sha256`).
3. **Stop immediately at lock.** Do not modify registered files after hashing, do not touch unseen `2024–2026-07-31` exam data, and hand off cleanly to the lead (`strategy-portfolio`).

If no candidate beats the development bar, leave no `REGISTRATION.sha256`, record all tested ideas and failure diagnostics cleanly in `RESULT.md`, and close out so the lead immediately distills those `<= 2023-12-31` lessons into `DEV_TRAIN_PRIORS.md`.

## 5. Worker concurrency & resource rules

Launch Stage-1 `strategy-research` workers via `research-harness/scripts/run_phase1_worker.sh --phase phase1 --dev-train --runner multicodex --concurrency 2` (generic, unpinned `multicodex exec` running Codex Astra 6.3 Ultra via launcher defaults, nested subagents included, authorized up to **`N = 2` simultaneous orthogonal research agents** per owner directive, giving `45m` / `4` cores / `8G` RAM / `4` Numba threads per worker; `--runner claude` / `--runner claude-da` remain supported in code when needed), preserving `sandbox.sh` CPU/RAM/disk headroom limits (`--min-mem-gib 10`) and clean scratch hygiene.
