---
name: strategy-research
description: >-
  Plan or run an authorized offline strategy-alpha research round for
  ats-strategies (currently locked to LucidPro $50,000 DLL_OFF MNQ) directly on
  physical discovery data through 2021 and one frozen validation through 2023, with checksum
  lock for the lead's private 2024-2026-07-31 unseen exam. Focuses 100% on
  trading strategy alpha (signals, entries, stop-loss/take-profit structures,
  exits, and regime filters) with zero fleet-staggering grinding, zero unseen
  exam access, and zero live deployment authority.
---

# Strategy Research (Alpha Discovery)

Discover genuinely superior trading strategies for **Phase 1 LucidPro `$50,000` (`DLL_OFF`) MNQ** (until explicit owner pivot) by testing real strategy ideas directly on the physically separated **MNQ feeds through 2021**, validating a frozen shortlist once through 2023, then locking only verified winners for the lead's **private `2024–2026-07-31` unseen exam**. `AGENTS.md` and `.agents/skills/research-harness/SKILL.md` apply without restatement.

Use `strategy-portfolio` for private exam execution, independent reproduction, portfolio sizing/staggering, NinjaTrader 8 parity, sealed holdout veto, and live promotion. Use `feature-spec`, `plan-review`, and `dev-cycle` for shared repository code changes.

## 1. Non-negotiable mission & data boundaries

1. **100% strategy alpha — ZERO account-staggering or payout-policy grinding.**
   - Every hypothesis must test **trading-strategy alpha itself**: genuinely new entry rules, stop-loss and take-profit geometry, trailing or volatility-scaled stops/targets, time exits, intraday/overnight session windows, or causal regime filters (either standalone replacements or additive overlays to `FastEval50K v48` + `FastFunded50K v9`).
   - Keep the LucidPro `$50,000` account policy strictly fixed to the standardized contractual baseline (`lucid_phase1_policy()`) throughout discovery so every dollar of improvement comes strictly from superior trading decisions, never from fleet staggering, rebuy-cooldown, or payout-cap manipulation. Account/fleet optimization lives downstream in `strategy-portfolio`.
2. **Physical separation.** Follow the [two-pass launch workflow](../../../research-harness/PLAYBOOK.md#appendix-active-phase-1-worker-launch-workflow). Claim a unique mechanism and all components and required inputs with the host frontier. Empty inputs such as `eod_vixtlt` fail. Reopening a dead end requires verified changed-premise evidence. Use `--pass1-only` with verified `dev_train_pass1/` and `context/dev_train_pass1/` through 2021-12-31, 2019 warm-up and 2020–2021 scoring. Read `DEV_TRAIN_PASS1_PRIORS.md` and query only `academic_pre2022.db`. Only the host's `--validate-frozen` command can continue the same claim through 2023 with `dev_train/`, `dev_train/context/`, `DEV_TRAIN_PRIORS.md` and `academic_pre2024.db`. Keep full literature, raw markets, private records, later outcomes, measured costs, live aggregates and the sealed holdout out of both passes.

Claim `vix_1m.price` at its Eastern observation time and `daily_breadth_vol_context.<field>` only when finite in the active pass. Read both with `context.load_minute_context`. Daily reports first apply at minute 931 of the next regular session. Never broadcast them to overnight bars or backfill missing data. Test each sleeve and side with perturbed and truncated futures. Deployment snapshots and receipts are off limits in both passes and private exams.

## 1b. Concurrency-adaptive potency operating modes (`--concurrency N`)

Adapt worker compute budget, mission structure, and freezing discipline to the active concurrency **`N`** so every authorized subagent produces maximum strategy-upgrade impact:

| Active workers `N` | Sandbox budget (`--concurrency N`) | Research topology & potency rules |
|---|---|---|
| **`N = 1` (Flagship Deep-Cycle)** | `90m` (`5400s`), `8` cores (`800%`), `12G` RAM, `6` Numba threads | Select orthogonal components from Pass 1 evidence only. Test on earlier NQ and 2020–2021 MNQ. Request a freeze of at most two arms. The host runs the single continuation and updates each pass's priors within its cutoff. |
| **`N = 2..5` (Orthogonal Multi-Pillar Wave — active default `N = 2`)** | `45m` (`2700s`), `4` cores (`400%`), `8G` RAM, `4` Numba threads | **Strictly zero hypothesis overlap across slots.** Pair or partition slots across distinct structural dimensions: Mechanism-Surgery / Deeper (upgrading the best eligible first-pass lead), Orthogonal Institutional-Context (distinct data layers), and 14-Year Standalone / Untested-Literature (`pre_nq` discovery -> frozen -> untouched `MNQ`) — at `N = 2`, pair two non-overlapping dimensions per wave and rotate the third across waves. Whenever `>= 2` orthogonal mechanisms survive holdback, dedicate one slot to clean low-parameter synthesis. |
| **`N >= 6` (Parallel Funnel + Verifiers + Auditors)** | `30m` (`1800s`), `2` cores (`200%`), `6G` RAM, `2` Numba threads | Split the swarm into **~70% Fast Falsifier Scouts** (screen sharply defined mechanisms on `2011–2018` `pre_nq` or `2020–2021` `MNQ` ONLY; leave `2022–2023` unopened unless `t >= 3.0`, clock-invariant, and `+1`-bar delay-positive), **~20% Deep Verifiers / Mechanism Surgeons** (take only top scout survivors through solvency/exit engineering, untouched holdback, and `REGISTRATION.sha256`), and **~10% Red-Team Auditors** (attack candidates for roll-gap bugs, clock artifacts, `VBreak2` displacement, and multiple-testing shrinkage before spending any private exam). |

## 2. Explain the Mechanism First, Anti-Amnesia Priors & Literature Search (Pass 1 priors and snapshot)

1. Read `research-harness/packs/DEV_TRAIN_PASS1_PRIORS.md` first. Use a fresh pack for discovery. Leave `reports/` empty and `ledger/` empty except for an optional `trials.jsonl` genesis from `TrialLedger.seed_prior_trials`. The host rejects permanently closed registry families as mechanisms or components, even with a changed premise. Preregister scored trials under `HARNESS_CLAIM_ID` or that prefix followed by a hyphen and label. Finish at least one newly registered terminal trial per scored dispatch and leave none open. Use `--unscored` only for non-scoring work.
2. **Mandatory "Explain the Mechanism First" gate (BEFORE writing strategy code):** Query the local read-only quantitative library first, then write a concise mechanism section in `HYPOTHESIS.md` / `RESULT.md` answering four concrete questions before running any strategy search:
   - **How live alpha works in this window:** Explain how `VORB` and/or `VBreak2` generate or leak edge in your target window, and prove by construction how your rule avoids displacing winning legs or explicitly earns well above the displaced leg budget.
   - **Economic mechanism & counterparty:** State who takes the other side (e.g., forced hedging, benchmark rebalancing, institutional execution flow) and why that flow creates persistent price impact after `1`-bar entry delay and costs.
   - **Regime-shift survival (`<= 2` parameters):** Explain why the mechanism should survive both low-volatility (`2011–2018`) and high-volatility (`2020–2021`) regimes without clock-phase fragility or multi-threshold stacking.
   - **Non-overlap with closed dead ends:** Confirm why the closed families in `DEV_TRAIN_PASS1_PRIORS.md` do not already falsify this mechanism.
3. Follow [Pass 1 screening](../../../research-harness/PLAYBOOK.md#pass-1-screening) using `harness.pass1_components` and `harness.research_lab`. Declare each shared function with `--component`. Record its exact parameters. On earlier NQ ignore inferred shortened-session metadata when making decisions. Keep reference occupancy separate from executed fills.
4. Query the local read-only quantitative library inside the worker sandbox (workers start inside `packs/<pack>/`, so use `../../scripts/query_papers_ro.py` or the launcher's absolute `$WS/scripts/query_papers_ro.py` path):

```bash
python3 -B ../../scripts/query_papers_ro.py stats
python3 -B ../../scripts/query_papers_ro.py query --query "<mechanism, stop/target, microstructure, or regime query>" --top-k 8
python3 -B ../../scripts/query_papers_ro.py research-brief --query "<hypothesis topic>" --top-k 12
```

Record the economic mechanism, who takes the other side, retrieved citations (`title`, `topic`, `file`, page, chunk and checksum where available), and falsifier in `RESULT.md` / `HYPOTHESIS.md`. Never re-grind closed dead-ends (`VORB`/`VBreak2` inner-rule micro-tweaks, account-setting grids, V1 `Q2`, `SPD-011` passive breakout limits, cross-instrument `ES`/`RTY` filters, or the `13` rejected MNQ fade/sweep rules).

## 3. Screen through 2021 and validate once through 2023

Start `RESULT.md` immediately and keep it truthful (recording failures and nulls so zero work is lost). Inside the assigned pack directory (`research-harness/packs/<pack>/`):

Call `research_lab.scout_pass1` with both first-pass feeds, the loaded strategy, complete grid and pack directory. Validate the returned genesis (explicit `registry.PRIOR_MNQ_TRIALS` for descendants or `{}` for verified independent families) before preregistering every arm. Preserve all applicable arms in the common-path Romano–Wolf comparison even after rejection. A 200-resample scout can advance an arm only to full verification. Inspect `reports/NEAR_MISS_AUTOPSY.json` for exact failures out of 84 historical cells, delay results and missing diagnostics. Neither a near miss nor a scout pass grants admission.

1. **Causal strategy contract (`strategy.py`):** Implement a self-contained `strategy.py` exporting `MODE` (`"standalone"` or `"composite"`), `EVAL_MODE` (`"same"`, `"incumbent_v48"` or `"challenger_eval_only"`), `PARAM_GRID` (`<= 2` monotonic free parameters / `<= 4` actable arms), and `generate_events(grid, instrument, params)` returning `GENERIC_EVENT_COLUMNS` (`int64` `(n, 7)`) or `EXTENDED_GENERIC_EVENT_COLUMNS` (`int64` `(n, 10)` appending `be_trigger_ticks`, `trail_ticks`, `risk_scale_bps` in `1..10000` for bar-close causal breakeven/trailing stops and downward conviction risk scaling) with whole-tick `stop_ticks >= 1` (`fleet_sim.py` requires `stop_ticks >= 2` for generic evaluation entries and skips `stop_ticks == 1` in evaluations while pricing funded paths), `1 <= dec_m < exit_m <= min(1365, session_end)`.
   - For native changes use the [composite callback](../../../research-harness/PLAYBOOK.md#native-execution-and-account-roles) `modify_native_events(grid, A, eo_inc, E_inc, params)` beside `generate_events`. Return overrides keyed by `(day, dec_m, sleeve, side)`. Preserve native identity, raw risk, timing and sizing. Use `MAX_FILLS_PER_DAY` (zero unlimited) and `FILL_SLEEVES` (empty for account-wide) for actual fills. Bind both callbacks and controls via `private_exam.load_strategy_bytes`.
   - Keep the stock control independent. Use `role_attribution_report` to diagnose evaluation-only V10, funded-only V01 and combined V11 against V00. Review all 21 paired starts and rolling 252-session dispersion. Never select an extra arm from this decomposition. Require zero opposing exposure across evaluation and funded accounts even under `same`.
   - If exporting `EVAL_RISK_SCALE_BPS` (integer 1–10000), copy it to `settings.eval_risk_scale_bps` in the freeze request. It replaces event risk for V10 and V11 evaluations only. Preserve funded sizing, V00 and V01 stock evaluations and actual fill checks.
2. **Mandatory checks on both feeds via `harness.research_lab`.** Run discovery through 2021 only. Reserve the full development feeds for the fixed validation command.
   - **14-year `pre_nq` ranking rule:** When screening on `2010–2018` `pre_nq` (`load_pre2019_nq_grid()`), ALWAYS pass `start_date="2011-01-01"` to exclude 2010 warm-up and rank by volatility-rescaled 1-micro `R`/yr (`research_lab.one_micro_report(..., rescaled_yard_pts=195.0)` — compare weighted returns with `unit_r_per_year`, `unit_sum_r` and `unit_mean_r`. Opening losses count in `max_dd_r`), Sharpe, profit factor, and positive years (`>= 6/8` across `2011–2018`) — NOT raw unscaled `2011–2018` fleet cash (where fixed fees and the 40-micro cap distort payout rates at old index prices).
   - **Per-`(sleeve, side)` causality suite** (`lucid_bridge.verify_causality_suite`, probing chronological quantiles AND `5` chronological points per distinct `(sleeve_id, side)` pair with future-bar perturbations + truncated-future `NaN` probes) plus a deliberately peeking negative test and six hand-worked trades.
   - Set `relative_half_edge=False` for all back-adjusted generic runs.
   - During frozen validation, report **chronological yearly performance (`2020`, `2021`, `2022`, `2023`)** on both standardized LucidPro `$50K` cash (`lucid_phase1_policy()`) AND raw 1-micro trade-level edge (profit factor, net `R`/trade, trade count, max drawdown, trade-day overlap & daily correlation with incumbent `VORB`/`VBreak2`, and **explicit `2021` chop-year survival**).
   - Check clock shifts and each numeric axis independently at ±15% on both discovery feeds over 2020-01-01 through 2021-12-31. Keep both control gains and the completed trial reference. A single frozen arm requires verified `plateau_evidence` in `DEV_ADMISSION_RECEIPT.json`. Missing axes or mixed scoring windows fail.
   - Probe effective decisions including dropped and modified native rows. Delay new entries one bar against undelayed stock. For retained native entries under a modifier or matched standalone keys also delay both tapes one bar. Require positive cash, positive gain and solvency in `delay_base` and every applicable `delay_symmetric`.
   - **Full friction stress survival & 3-seed `L21`/`L63` solvency:** verify positive after-tax cash and nonnegative gain over `incumbent_v9` under `base`, `half_edge`, `all_in_3.30`, `track2_2tick`, `track2_4tick`, `list_223`, `target_first`, with `measured_1` checked separately by the lead after freezing, with **solvency strictly no worse than unmodified `incumbent_v9` on every single `L21` and `L63` cell across all 3 independent seeds** (`p_ruin <= incumbent_p_ruin` everywhere — enforcing exact `0.0` whenever unmodified stock is `0.0`, capped at `<= 0.0002` on base runs and `<= 0.001` on stresses including `measured_1`) and worst-5% outlay `<= $5,000`. Also report chronological half averages across 21 consecutive start offsets.
   - **Honest development trial count, freeze bar & statistical power:** Freeze `<= 2` clean arms (max `3` for multi-pillar waves) plus kill rule in `reports/FREEZE.json` BEFORE opening internal holdback once, requiring positive `21`-start chronological `2020–2021` gain on BOTH feeds inside Pass 1. Log the exact count of distinct hypotheses and parameter arms evaluated during development (plus Romano-Wolf stepdown FWER across tested arms). Lock `REGISTRATION.sha256` ONLY when the frozen candidate clears **`>= +$1,500/yr` (paired `p <= 0.04` on BOTH feeds)** alongside every stress, delay, half-window, causality, and 3-seed solvency mark (recognizing that beating a `2.7`-Sharpe baseline over 4 years typically requires `+$1,800–$2,600/yr` or sharp variance/stopout compression).

## 4. Freeze and lock for one private exam

Submit only self-contained `strategy.py` and the exact freeze request specified in the playbook. Host replay must show positive first-pass chronological improvement on both feeds. The host spends `FREEZE_TRANSITION.json` once before mounting full development data. Keep code, modes, parameters, arms and kill rule immutable. Require `DEV_ADMISSION_RECEIPT.json` covering the seven historical scenarios, three seeds, both feeds and both blocks. Independent reproduction and measured-cost checks belong exclusively to the lead after lock.

Only when a candidate clears **every** development mark above (beating both `incumbent_v9` and `no_trade` across both `2019–2023` feeds, `21`-start chronological halves, plateau/clock-shift checks, delayed entry, and all mandatory stresses with `p_ruin <= incumbent_p_ruin` across 3 seeds):

1. Write `REGISTRATION.md` freezing exact strategy rules, `MODE` (`standalone` or `composite`), `EVAL_MODE` (`same`, `incumbent_v48` or `challenger_eval_only`), **exactly `1` primary arm (or at most `2` — never diluting private-exam BH-FDR power with exploratory ablations; keep ablations in `RESULT.md`)**, mechanism rationale, citations, development trial count, and `2019–2023` development metrics (matching the explicit `MODE`, `EVAL_MODE`, and `PARAM_GRID` constants exported in self-contained `strategy.py`).
2. Write `REGISTRATION.sha256` from inside the pack directory with `sha256sum REGISTRATION.md strategy.py DEV_ADMISSION_RECEIPT.json > REGISTRATION.sha256`.
3. **Stop immediately at lock.** Do not modify registered files after hashing, do not touch unseen `2024–2026-07-31` exam data, and hand off cleanly to the lead (`strategy-portfolio`).

If no candidate beats the development bar, leave no `REGISTRATION.sha256`, record all tested ideas and failure diagnostics cleanly in `RESULT.md`, and close out so the lead records each pass’s findings only within the applicable chronology.

## 5. Worker concurrency & resource rules

Launch Stage-1 `strategy-research` workers from `research-harness/` via `scripts/run_phase1_worker.sh --phase phase1 --slot 1 --dev-train --pass1-only --runner multicodex --concurrency 2 --pipeline-version v3_recursive --mechanism-family "$FAMILY" --idea-source "$SOURCE" --mechanism "$KEY" --params-json "$CLAIM" --min-mem-gib 10 --pack <pack>` (generic, unpinned `multicodex exec` running Codex Astra 6.3 Ultra via launcher defaults, nested subagents included; `--concurrency 2` assigns each worker's `45m` / `4` cores / `8G` RAM / `4` Numba threads sandbox tier while the host scheduler enforces the **`N <= 2` simultaneous orthogonal research agents** cap across slots and nested agents; `--runner claude` / `--runner claude-da` remain supported in code when needed), preserving `sandbox.sh` CPU/RAM/disk headroom limits and clean scratch hygiene.
