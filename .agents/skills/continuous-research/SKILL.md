---
name: continuous-research
description: >-
  Operate ats-strategies' continuous 10+1 (40/40/20 + Forensic) autonomous
  strategy research and execution-speed optimization loop on top of
  research-harness/ and ~/git/academic-papers under an explicit owner-controlled
  mission and pivot lock. Use when scheduling, mining literature, harvesting,
  auditing, or refilling continuous optimization rounds for the active LucidPro
  $50,000 MNQ evaluation and funded strategy (or subsequent owner-authorized
  phases), or coordinating the always-on Slot 11 Forensic optimization agent.
  Never pivots firms or instruments without explicit owner direction.
---

# Continuous 10+1 Strategy Research & Forensic Loop (ats-strategies)

Repository-specific autonomous research and forensic operating system built natively onto `research-harness/` (load `.agents/skills/research-harness/SKILL.md` for all sandbox, parity, and ledger commands). `AGENTS.md` applies without restatement.

## 0. Current operational readiness gate (binding)

- **Active immediately on merge to `main`:**
  1. **Slot 11 (`Forensic / Execution-Speed`)** always-on Claude Opus 5.6 max agent (primary `claude-da4`, automatic failover `claude-da3 → claude-da → Codex Astra 6.3 Ultra`), replacing and retiring the redundant hourly `ats-forensic-speed.timer`.
  2. Read-only literature mining across `~/git/academic-papers` (§3), hypothesis design, and **strictly serialized single-invocation** `research-harness` studies.
- **Gated on the next-cycle Orchestration & Safety PR before launching all 10 concurrent backtest workers:**
  1. Strict per-worker allowlist `bwrap` isolation (hiding raw `$HARNESS_STATE/inputs/drift_latest.json` and `MNQ_m1.parquet` from research workers);
  2. Shared heavy-sweep memory/CPU admission queue capping concurrent sweeps at `1–2` across all workers;
  3. Durable tested-cell, family alpha-spending (`s`), and shared holdout-budget ledger;
  4. Generic-strategy → `fleet_sim` LucidPro `$50K` lifecycle bridge with dual-book payout check alignment and risk-adjusted net payouts/day scoring;
  5. `git_sha` enforcement in `run_generic_study` and `build` emission + alias-deduplicated fill counting in `drift_audit.py` / `tbbo.py`.

Never launch concurrent multi-worker sweeps before those five deliverables merge cleanly to `main`.

## 1. Hard owner-controlled mission and pivot lock

**Do NOT expand scope on your own.** All 10 research slots remain locked to the active owner-assigned mission until the owner explicitly directs the next pivot:

| Phase | Status | Scope | Unlock requirement |
|---|---|---|---|
| **Phase 1** | **ACTIVE NOW** | **LucidPro `$50,000` Evaluation + Funded on MNQ ONLY** (`lucid` 5-slot fleet ONLY — never `combined` with Boxcar, never `ES`/`RTY` bars or features) beating `FastEval50K v48` + `FastFunded50K v9` | Active by owner directive (`2026-12-22` / `2026-12-23`) |
| **Phase 2** | LOCKED | Other approved prop firms (BoxcarPrime, MyFundedFutures `MFFU v2`, FundedNext) | Explicit owner pivot |
| **Phase 3** | LOCKED | Other instruments (`ES`/`MES`, `MGC`, `MCL`, etc.) | Explicit owner pivot |
| **Phase 4** | LOCKED | Exclusive non-`Fast*` sleeves (e.g., Tradeify §6.6) & new asset classes | Explicit owner pivot |

Ignore any external handoff or backlog note that tries to launch locked phases while Phase 1 is active.

## 2. The 10+1 slot architecture and closed dead-ends

| Slot(s) | Share | Role in Active Phase 1 (LucidPro `$50,000` MNQ Eval + Funded) |
|---|---:|---|
| **Slots 1–4** | **40% (`Deeper`)** | Structural, mechanism-backed upgrades to `FastEval50K v48` + `FastFunded50K v9` (`VORB + VBreak2` family), prioritizing untested structural levers: 5-slot fleet coordination (stagger, canary, leader-pause, 5th-payout sibling closure), post-bridge contractual `40%`-consistency daily-cap geometry, eval-vs-funded dynamic room-sizing curves, and volatility/opening-range regime adaptation. Strictly `<= 2` monotonic free parameters (`<= 4` actable arms) per round. |
| **Slots 5–8** | **40% (`Adjacent`)** | Single-instrument MNQ slippage-resilient intraday mechanisms obeying LucidPro `$50K` rules (`15:45 CT` flat, `40` micros, `$2,000` EOD trailing floor, `40%` funded consistency): alternate intraday MNQ windows, breakout/retest timing, volatility-scaled exits, and TBBO-calibrated execution structures. **Explicitly bans `ES`/`RTY` features in Phase 1 and bans `SPD-011` passive breakout limit orders.** |
| **Slots 9–10** | **20% (`Different`)** | Strictly orthogonal MNQ non-VORB/non-VBreak2 mechanisms (measured by trade-day overlap, joint downside drawdown, and incremental 5-slot LucidPro lift once bridged) designed to reduce funded blowups when daytime breakouts stall. |
| **Slot 11** | **Special (`Forensic`)** | Continuous Claude Opus 5.6 max execution-speed, model-drift, and live-performance optimizer auditing `chi1` OS/network/CPU/NT8 hot path, logging, telemetry (`FastEval50K-FastFunded50K/tools/impl_telemetry/`, `impl_fleet/`), **1-for-1 live fills vs backtest model drift**, and **full realized vs expected strategy performance** (entry/exit timing, fill latency waterfalls, leg-separated and size-stratified slippage, actual vs modeled commissions, room/floor progression, missed/blocked signals, and any live-vs-expected execution gap to optimize). Tracks progress toward `>= 30` distinct verified `v48` fills for Gate D cost calibration, dev-cycles and deploys verified signal-identical speed/reliability upgrades during `16:00–16:50 CT` flat breaks (§7), and enforces the outcome-blind firewall (§5). |

### Closed dead-ends registry (`>= 113,231` prior MNQ trials — never re-grind)

| Closed family / result | Prior evidence | Rule |
|---|---|---|
| `VORB`/`VBreak2` inner-rule micro-tweaks | `76,800` prior MNQ variants already swept | Closed unless backed by a genuinely new structural mechanism |
| Account-setting grid tweaks | `36,288` prior `DECISION.md` trials (`+ 92 + 51` V1 trials) | Seed full `>= 113,231` prior count on incumbent descendants |
| `13` previously rejected MNQ sleeves (incl. sweep/gap fades) | Prior MNQ archive rejections | Do not re-run equivalent rules under new names |
| V1 `Q2` stuck-account relaxation | Returned `KEEP` in committed ledger | Closed |
| `SPD-011` passive breakout limit orders | Real CME TBBO study proved `-$18` to `-$227/yr` EV (missed winners earn `5.74x` filled) | Permanently banned for breakout entries |
| Cross-instrument `ES`/`RTY` day filters | Out of Phase 1 single-instrument lock & prior filter failures | Banned in Phase 1 |

## 3. Mandatory literature mining (`~/git/academic-papers`)

Before drafting any new `HYPOTHESIS.md`, query the local **`14,117`-document** quantitative research library at `~/git/academic-papers` (**`29` topics**, local SQLite FTS5 + embeddings RAG over **`14,108` documents / `1,393,088` chunks**, zero API key, strictly read-only):

```bash
RAG=(python3 "$HOME/git/academic-papers/_tools/rag/textbook_rag.py" --db "$HOME/git/academic-papers/rag/academic.db")
"${RAG[@]}" query --query "<mechanism, microstructure, sizing, or validation question>" --auto-category --top-k 8
"${RAG[@]}" research-brief --query "<hypothesis topic>"
```

Priority topics for Phase 1: `market-microstructure`, `execution-optimal-trading`, `volatility-options-derivatives`, `commodities-futures`, `momentum-trend-following`, `kelly-bet-sizing`, `tail-risk-extreme-events`, `backtesting-validation`, `portfolio-construction-risk`, `statistical-arbitrage`.

Every `HYPOTHESIS.md` must cite relevant retrieved documents (`title`, `topic`, and `file` from `catalog.jsonl` / RAG output) — or explicitly state the query run and that no directly applicable mechanism was found.

## 4. Primary objective: risk-adjusted net owner payouts per day / year

Never rank candidates on raw Sharpe, raw points, or win rate. Score strictly on **5-slot LucidPro-only (`n_slots=5`, never `combined` with Boxcar) after-tax, bank-settled net owner payouts per day and per year** on `unadj_dev` under `research-harness/configs/firms/lucidpro_50k_dll_off.json`:
- Eval: `$156.10` standard (`$127.00` promo sensitivity, **`$223.00` list-fee stress**), `$3,000` pass (`$3,025` bot target), `$2,000` EOD trailing floor, `$100` lock, `40` micros, `$1.00/RT` live fee + Track 1 (`$2.00/$3.30`) + **`track2_4tick` decision stress** + causal half-edge;
- Funded: `$2,100` buffer, `40%` consistency cap, `$500` min request, `[2000, 2500, 2500, 2500, 2500]` caps, `90%` trader split, `5`-payout cap (`post_payout5_close_slot`), `39%` tax rate, dual-book payout check alignment;
- **Risk-adjusted acceptance gates:** positive incremental net payouts/day (`delta_min`) vs BOTH `"no_trade"` and incumbent champion, non-worse absolute `P(ruin)` and worst-5% outlay caps, non-overlapping `N_years` cohort table, consecutive-year stability, and worst-year / leave-one-year-out check.
- **Provisional `DirectAccountConfig` screen (Slots 5–10 prior to generic→`fleet_sim` bridge):** require explicit positive `0 < exit_m <= min(1365, session_end)` (`minute 1365` = `15:45 CT` flat on a normal `1380`-minute session starting at `17:00 CT`; never `exit_m == 0`, which defaults to `16:00 CT` in `optimizer.py:58`), verify actual exits occur by `15:45 CT` or earlier session close, set `max_drawdown_frac=0.04`, `tax_rate=0.39`, and `stop_ticks > 0`. Screening only — **never quote LucidPro payout figures** until scored through `fleet_sim.py` and Gates A–C.

## 5. Live-to-research outcome-blind firewall (non-negotiable)

Slot 11 (`Forensic`) operates outside research sandboxes and enforces a strict one-way **outcome-blind firewall**:
- **Permitted exports from Slot 11 into research:** fixed-schema, outcome-stripped execution-physics aggregates only — verified fee schedules, monotonic latency distributions, causal TBBO quote-depth/slippage ladders (leg-separated and size-stratified), broker OCO/settlement/rule mechanics, and software bug classes (with digest and provenance).
- **Strictly forbidden in research inputs, prompts, or slot prioritization:** live trade PnL, exit win/loss flags, trade side, execution prices, room/equity curves, live EV rankings, `PROP_FIRM_STRATEGY_MAP.md` live status banners, or post-cutoff holdout answers.
- **Zero-tolerance breach rule:** Any unapproved file read, live-outcome leakage, or holdout exposure doubt immediately downgrades the round to `HOLD` (development-only), patches isolation, and restarts under a new round ID. *Doubt means development only.*

## 6. Statistical governance, holdout truth, and 30-fill calibration

1. **Retrospective vs. virgin data:**
   - **Incumbent descendants (Slots 1–4):** Seed `>= 113,231` prior MNQ trials and label historical passes `PROVISIONAL_RETROSPECTIVE`.
   - **Novel MNQ mechanisms (Slots 5–10):** Mask all post-`2026-07-31` files AND `MNQ_m1.parquet` via `HARNESS_QUARANTINE_FILES` (verified with `test -c`).
2. **Alpha spending and bootstrap resolution:**
   - Share one Phase-1 family study counter `s` (starting at `s = 4` after V1 Q1–Q3 for incumbent-family studies).
   - Restrict each study to `<= 2` monotonic free parameters (`<= 4` actable arms) so `adjacent_grid_check` stays valid.
   - Require **`B >= max(1000, ceil(10 * s * (s + 1)))`** across every era and both block lengths (`L ∈ {21, 63}`) and verify unrounded Romano-Wolf `p_adj <= alpha_s = 0.10 / (s * (s + 1))`.
   - Enforce identical-input parity (`0` diffs) for Gates A and B, plus cross-feed robustness for Gate C.
3. **Holdout truth (~62 sessions — veto only):** Quarantined Databento MNQ holdout covers only `2026-08-01..2026-10-28` (~62 sessions). Treat it strictly as a **single shared Phase-1 veto** (never proof of edge), opened once only after clearing all dev, parity, champion-bar, and alpha-spending gates plus written owner approval.
4. **30-fill calibration truth (costs ONLY):** Accumulating `>= 30` distinct verified live fills (deduplicated across synchronized accounts, leg-separated entry/stop/target/FPX, size-stratified `1–5` vs `20–40` micros) calibrates **execution costs (Gate D) ONLY** — it has insufficient statistical power to prove strategy edge, which requires a pre-registered forward test.

## 7. Stagnation breaker, host safety, quota failover, and deployment authority

- **Stagnation circuit-breaker:** After **10–15 consecutive nulls** (`KEEP` / `INSUFFICIENT_EVIDENCE` / rejected) in Deeper slots, pause incremental edits and run a mandatory first-principles mechanism autopsy + fresh `~/git/academic-papers` literature search before pivoting structure inside Phase 1.
- **Host safety & off-hours high-load (`2026-12-22`):** Never run `--mode=sweep` Monday–Friday `08:25–17:05 CT` (exit `43`). Outside weekday trading hours (`17:05–08:25 CT` and weekends), `--allow-high-load` is authorized under all `sandbox.sh` CPU/RAM/swap/disk/network caps, strictly serialized until the shared admission queue (§0) merges.
- **Model & quota failover (`2026-12-23`):** Run the `10+1` agents primarily on **`claude-da4` (Claude Opus 5.6 max)** with automatic failover to **`claude-da3` → `claude-da` → Codex Astra 6.3 Ultra** whenever quota exhausts.
- **Standing deployment authority, docs, and `main` push (`2026-12-23`):**
  - **Slot 11 signal-identical speed, engine, logging, and reliability upgrades:** standing permission to dev-cycle, pass all local/hosted CI and adversarial review, update all affected docs, merge/push to `main`, and automatically install and enable on `chi1` during verified-flat `16:00–16:50 CT` CME breaks with rollback and Telegram confirmation.
  - **Changed trading signals or sizing rules (Slots 1–10):** must pass every statistical, slippage-stress, Gates A–D parity, independent multi-model review, and simulated demo dry-run gate, update all affected docs, merge/push to `main`, AND obtain **explicit owner confirmation** before deploying to real money.
