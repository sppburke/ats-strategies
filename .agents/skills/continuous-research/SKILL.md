---
name: continuous-research
description: >-
  Operate ats-strategies' continuous 10+1 (40/40/20 + Forensic) autonomous
  strategy research and execution-speed optimization loop on top of
  research-harness/ and ~/git/academic-papers under an explicit owner-controlled
  mission and pivot lock. Use when scheduling, mining literature, harvesting,
  auditing, or refilling continuous optimization rounds for the authorized Phase 1–3
  evaluation and funded strategies, or coordinating the always-on Slot 11 Forensic optimization agent.
  Never pivots firms or instruments without explicit owner direction.
---

# Continuous 10+1 Strategy Research & Forensic Loop (ats-strategies)

Repository-specific autonomous research and forensic operating system built natively onto `research-harness/` (load `.agents/skills/research-harness/SKILL.md` for all sandbox, parity, and ledger commands; load `.agents/skills/strategy-research/SKILL.md` for real Pass 1 discovery through 2021 and frozen validation through 2023 and `REGISTRATION.sha256` locking; load `.agents/skills/strategy-portfolio/SKILL.md` for lead-only `2024–2026-07-31` private unseen exams, downstream portfolio/staggering admission, parity, and live rollout). `AGENTS.md` applies without restatement.

**Active Alpha-First Priority (`2026-12-25`):** Active Stage-1 `strategy-research` slots focus **100% on trading-strategy alpha** (new entry structures, stop-loss/take-profit geometry, trailing/volatility exits, and regime filters screened directly on the physically separated MNQ feeds through 2021 via `--pass1-only`), with account staggering and payout-policy tuning strictly deferred to downstream `strategy-portfolio` after verified strategy alpha clears the lead's private `2024–2026-07-31` unseen exam.

## 0. Operational architecture and safety guardrails (active)

Active focus is locked exclusively to **Phase 1 LucidPro `$50,000` (`DLL_OFF`) MNQ** (`2026-12-24`); Phases 2–3 remain pre-staged and dormant in code until explicit owner pivot. All mission infrastructure shares these controls.
1. **Two-stage per-worker allowlist confinement (`research-harness/scripts/sandbox.sh --worker-pack <pack>` + `scripts/run_phase1_worker.sh`):** Stage 1 (`--mode=agent`) supports `--runner auto|claude|claude-da3|claude-da|multicodex|agy-neon-xhigh` (where `--runner auto` defaults to `claude-da3` with `multicodex` failover, `--runner claude` runs default `claude` Opus 5.6 max directly with isolated `CLAUDE_HOME` staging and zero failover, `--runner claude-da` runs `claude-da` Opus 5.6 max directly with isolated `CLAUDE_DA_HOME` staging and zero failover, `--runner multicodex` runs generic, unpinned `multicodex exec` directly using launcher defaults, and `--runner agy-neon-xhigh` remains supported in code with staged auth), mandatory headroom admission with an optional `--min-mem-gib` override (`HARNESS_AGENT_MIN_MEM_GIB`, preserving sandbox exit codes `2/42/46` without failover), and auxiliary Stage-1 burst slots `12..111` (preserving `40/40/20` roles alongside Slots `1..10`, keeping Slot `11` strictly reserved for Forensic), concealing all host/custom profiles and sibling worker auth directories (`--tmpfs "$STATE/.build/workers"` + cache-only binds) with zero bars for synthetic agents, discovery through 2021 and a single frozen validation through 2023. **Active Stage-1 runner directive (`2026-12-25`):** launch new Stage-1 research workers via `--phase phase1 --dev-train --pass1-only --runner multicodex --concurrency 2 --pipeline-version v3_recursive --mechanism-family "$FAMILY" --idea-source "$SOURCE" --mechanism "$KEY" --params-json "$CLAIM"` (generic, unpinned `multicodex exec` running Codex Astra 6.3 Ultra via launcher defaults, nested subagents included, up to **`2` simultaneous orthogonal research agents** going forward; `--runner claude` and `--runner claude-da` remain supported in code when needed; zero new `agy-neon-xhigh` launches; existing launcher flags and runner-independent Stage-2 sweep path preserved intact). Stage 2 (`--mode=sweep`) runs host-admitted, network-isolated (`--unshare-net`) sweeps with read-only strategy code and approved pre-cutoff dev slices only (two MNQ feeds in every phase, quotes and boundaries in Phases 1–2 only, isolated MES and MGC feeds in Phase 3 only).
2. **Host-side `flock` sweep admission queue & measured headroom pause/resume (`sandbox.sh --mode=sweep`):** Enforces strictly `HARNESS_SWEEP_SLOTS=1`, acquires the kernel lock BEFORE checking disk cap/free headroom (`exit 42`), `MemAvailable` headroom (`exit 46`), code drift (`exit 45`), and manual host load (`exit 44`), and supervises all running sweeps around the clock (`12h` cap) with automatic in-place `systemctl --user freeze`/`thaw` if memory or disk headroom tightens.
3. **Host registries.** `registry.py` keeps a hash chain per phase. A shared directory lock serializes family spending across all phases, including returns to Phase 1. The host deduplicates mechanisms and designs and reconciles abandoned reservations with their pack trials. Phases 2 and 3 permit zero holdout looks.
4. **Phase 1 generic/composite → 5-slot LucidPro `$50K` lifecycle bridge (`research-harness/src/harness/lucid_bridge.py` + `fleet_sim.py`):** Evaluates standalone and composite strategies on the single contractual `fleet_sim` engine with `dual_book_payout_check=True`, `0 < exit_m <= min(1365, session_end)`, unmodified `v9` baseline comparison, stress vetoes, and after-tax net owner payouts per day and per year. Supports preregistered per-arm funded and 5-slot fleet-coordination hooks (`reserves_5`, `min_request`, `f_day_cap_p1`, `f_day_cap_repeat`, `f_risk1`, `f_risk2`, `canary_gate`, `stagger`, `rebuy_cooldown`, `freeze_after_fails`, `freeze_sessions`, `stop_after_fails`, `sync_law3_max_pause`) via `arm_policies`, decoupled evaluation mode (`eval_mode="incumbent_v48"`, keeping evaluations strictly on unmodified `FastEval50K v48` while running composite or standalone funded tapes), optional `bootstrap_stride` (defaulting to `horizon`, keeping `B` unchanged as replicate count, enforced at runtime against `MAX_BOOTSTRAP_INDEX_BYTES` = `1 GiB` per index matrix before causality/scoring, and requiring reproducible path-dependent calibration across both block lengths before non-default decision use), and explicit relative worst-5% `outlay_budget` (default `0.0`, evaluated via `max(incumbent_worst5_outlay, outlay_budget)` with `$0.005` rounding tolerance, distinct from the absolute `max_outlay` cap and independent of both `p_ruin` checks) with symmetric `Phase1Registry` reservation digest and fleet-presence verification (`build_policy_reservation_payload(...)`, including normalized `horizon` whenever either scoring control is active) before causality, followed by existing-ledger descendant-genesis verification before preregistration and scoring. By owner directive (`2026-12-24`), preregistered bounded early-deployment coordination studies may opt into `0 <= outlay_budget <= 2500.0` (out of the `$5,000` opening wallet, keeping absolute `max_outlay <= 5000.0`, preregistering a valid positive `max_ruin_prob` such as `1e-6` since validators reject `0`, and independently vetoing any study with nonzero unrounded observed candidate `p_ruin` across all required risk comparisons while preserving every comparative ruin, significance, stress, and evidence-coverage gate). Host admission planning MUST verify `B * max(ceil(scored_sessions / effective_stride)) * horizon * 8 <= 2**30` across all eras and feeds BEFORE spending a `Phase1Registry` reservation so infeasible allocations never consume `s`. Policy-only studies reuse `mode="composite"` with empty `(0, 7)` generic events; `account_setting_grids` and `Q2` remain permanently closed (every policy study requires a genuinely new structural mechanism). Existing Gates A/B parity evidence applies strictly to the pinned incumbent (`v48`/`v9`); any changed fleet/funded policy or decoupled funded candidate requires independent parity verification before promotion.
5. **Host provenance.** Preserve the committed Stage 2 revision checks. Historical `execution_physics.v1` is diagnostic only. The daily sync queues [deployment cost validation](../../../research-harness/PLAYBOOK.md#deployment-cost-validation) on the same serialized sweep slot. No research worker or forensic timer initiates a promotion.

**Slot 11 (`Forensic`)** remains on its existing off-hours live-telemetry schedule (`ats-forensic-opus.timer` / `SPD-077`, running `claude-da3` Opus 5.6 max with read-only `multicodex` Astra 6.3 Ultra failover) alongside **Slots 1–10** (`4` Deeper, `4` Adjacent, `2` Different) and optional host-capped **auxiliary Stage-1 slots `12–111`** (preserving `40/40/20` roles, launched under `--phase phase1 --dev-train --pass1-only --runner multicodex --concurrency 2 --pipeline-version v3_recursive --mechanism-family "$FAMILY" --idea-source "$SOURCE" --mechanism "$KEY" --params-json "$CLAIM"` (generic, unpinned `multicodex exec` running Codex Astra 6.3 Ultra, up to `2` simultaneous orthogonal research agents going forward; `--runner claude` / `--runner claude-da` remain supported in code when needed, with zero new `agy-neon-xhigh` launches, sharing one clean Stage-1 drafting checkout with unique `--pack` names while keeping Stage-2 sweeps on clean committed `research/<pack>` checkouts).

## 1. Hard owner-controlled mission and pivot lock

**Do NOT expand scope on your own.** All active research slots remain locked **100% exclusively to Phase 1 LucidPro `$50,000` (`DLL_OFF`) MNQ** until the owner explicitly directs the next pivot:

| Phase | Status | Scope | Unlock requirement |
|---|---|---|---|
| **Phase 1** | **ACTIVE NOW (SOLE FOCUS)** | **LucidPro `$50,000` Evaluation + Funded on MNQ ONLY** (`lucid` 5-slot fleet ONLY — never `combined` with Boxcar, never `ES`/`RTY` bars or features) beating `FastEval50K v48` + `FastFunded50K v9` | Exclusive active focus by owner directive (`2026-12-24`) |
| **Phase 2** | **PRE-STAGED / DORMANT** | MNQ on `boxcar` (5), `combined` (5 LucidPro + 5 BoxcarPrime), or `mffu` (3) | Pre-staged in code (`2026-12-24`); dormant until explicit owner switch |
| **Phase 3** | **PRE-STAGED / DORMANT** | Standalone MES or MGC on `lucid`, `boxcar` or `mffu`. MNQ is a diversification reference only. | Pre-staged in code (`2026-12-24`); dormant until explicit owner switch |
| **Phase 4** | LOCKED | Exclusive non-`Fast*` sleeves (e.g., Tradeify §6.6) & new asset classes | Explicit owner pivot |

Keep all new Stage-1/Stage-2 runs strictly on `phase1` until explicit owner pivot; keep sweeps serialized and ignore any request in a backlog or handoff to pivot phases or unlock Phase 4.

Follow the [host staging and dispatch instructions](../../../research-harness/PLAYBOOK.md#appendix-active-phase-1-worker-launch-workflow) before launching. Reconcile every historical `sr_*` pack in `harness.phase1_frontier`, including later arrivals, F02's historical provenance and F11's 42 open trials. Claim each design once using all components and required inputs. An overlap requires verified changed-premise evidence. Every scored dispatch must extend its starting ledger head with a newly registered terminal trial under `HARNESS_CLAIM_ID` and finish with zero open trials. Use `--unscored` only for non-scoring work.

### Schedule each discovery wave

Use the [host yield review](../../../research-harness/README.md#host-yield-review) with `PYTHONPATH=src python3 -B -m harness.phase1_frontier` from `research-harness/`. Keep output private. Preserve running workers' original versions.

1. Refresh `scorecard` and run `allocate --slots 2`. Rank eligible families only on full Pass 1 verification. Reserve at least 20% of slots rounded up for orthogonal exploration. Scout-only families stay unranked. Leave an empty wildcard `UNASSIGNED`.
2. Resolve every `FORCED_MUTATION_REQUIRED` before launch. Five occurrences of the same operational or discovery failure in the rolling 20-completion window require a concrete, evidenced action via `dispose`. Use `--unlock-cooled` with a changed premise for cooled families and `--unlock-frozen` with a verified structural autopsy digest for private exam freezes. Never forward restrictions or later results to workers.
3. Tag new dispatches with version, mechanism family and idea source. Keep the assigned design identifier through validation. Require at least 255 GiB free disk, the effective memory floor and checksummed active-pass inputs before a runner starts. A blocked attempt still counts toward elapsed time.
4. Every 20 completed designs refresh `scorecard` and run one bounded `retrospective --packs packs`. Consult only the private scorecard, frontier, discovery autopsies and verified pre-2022 paper search. Record citation provenance and propose at most one reviewed generator improvement per bumped version. Compare disjoint groups by admissions per 100 worker-hours, retention and wasted time. Preserve all evaluation gates and defer decisions on incomplete measurements.

`--dev-train` on the launcher defaults to `--pass1-only`. Read `DEV_TRAIN_PASS1_PRIORS.md` and query `academic_pre2022.db` in discovery. A custom prompt follows the same contract. Positive chronological improvement on both feeds permits a host freeze. Only `--validate-frozen` continues the same claim through 2023 with `DEV_TRAIN_PRIORS.md` and `academic_pre2024.db`. The sandbox spends `FREEZE_TRANSITION.json` once and mounts strategy code read-only. No development worker sees full literature, host phase chains, measured prices, live execution aggregates, raw market sources or private exam records. Pause affected runs after isolation failures and preserve the private registry masks during rollback.

From `research-harness/`, keep the three host workflows strictly separate (passing `--dev-train` alongside `--study-script` or a non-auto `--runner` alongside `--study-script` exits `2` in `run_phase1_worker.sh`):

```bash
# Stage 1 discovery after host staging and frontier reconciliation
KEY='morning continuation'
CLAIM='{"components":["early range expansion"],"inputs":["close","volume"]}'
scripts/run_phase1_worker.sh --phase phase1 --slot 1 --dev-train --pass1-only --runner multicodex --concurrency 2 --pipeline-version v3_recursive --mechanism-family morning_continuation --idea-source orthogonal_exploration --mechanism "$KEY" --params-json "$CLAIM" --min-mem-gib 10 --pack lucid_candidate

# Same claim, once, after host screening writes FREEZE_TRANSITION.json
scripts/run_phase1_worker.sh --phase phase1 --slot 1 --pack lucid_candidate --dev-train --validate-frozen --concurrency 2 --min-mem-gib 10

# Pin REGISTRATION.sha256 and DEV_ADMISSION_RECEIPT.json separately before this step.
# 2. Lead-only unseen 2024-2026-07-31 private exam on a checksum-locked pack (see strategy-portfolio skill)
scripts/sandbox.sh --mode=sweep --phase phase1 --private-exam --worker-pack lucid_candidate -- \
  env PYTHONPATH=src python3 -B - "$REGISTRATION_PIN" "$RECEIPT_PIN" <<'PY'
import sys
from pathlib import Path
from harness.private_exam import freeze_exam_batch, grade_exam_batch, run_private_exam

pack = Path("packs/lucid_candidate")
batch = freeze_exam_batch({pack.name: sys.argv[1]})
print(batch, flush=True)
result = run_private_exam(pack, registration_sha256=sys.argv[1], receipt_sha256=sys.argv[2])
print(result["overall_verdict"], grade_exam_batch(batch)["passing"])
PY

# 3. Build DESIGN with build_phase1_reservation_payload after the locked pack passes.
scripts/run_phase1_worker.sh --phase phase1 --slot 1 --pack lucid_candidate --min-mem-gib 10 \
  --study-script registered --mechanism "$KEY" --params-json "$DESIGN"

PYTHONPATH=src python3 -B -m harness.registry --phase phase1 status
```

For historical Stage-2 scripts, use `harness.prop_bridge.build_prop_reservation_payload` for `prop_bridge.run_prop_study(primary_grid=None)` (requiring matching `mechanism_key`), and use `harness.lucid_bridge.build_policy_reservation_payload` for existing Phase-1 packs calling `lucid_bridge.run_phase1_lucid_study` (which expects top-level policy fields, explicit grids, and optional `eval_mode="incumbent_v48"`). Never cross the two reservation payload formats. Use the host's `HARNESS_STUDY_S` and the pack's `ledger/trials.jsonl`. Keep downstream fleet/payout policy studies under `strategy-portfolio`, never inside Stage-1 `--dev-train` alpha discovery.

## 2. Concurrency-adaptive slot topology, compound memory, and closed dead-ends

Scale research organization and sandbox compute dynamically to the owner-authorized worker count **`N`** via `--concurrency <N>` (while keeping **Slot 11 Forensic** dedicated on its off-hours schedule):

| Authorized workers `N` | Compute per worker (`--concurrency N`) | Highest-impact operating topology |
|---|---|---|
| **`N = 1` (Flagship Deep-Cycle)** | `90m`, `8` cores, `12G` RAM, `6` Numba threads | **Compound Sequential Deep-Cycle:** Before launching, the lead uses only `research-harness/packs/DEV_TRAIN_PASS1_PRIORS.md` and first-pass diagnostics into the single highest-leverage structural hypothesis or Mechanism Surgery loop. Worker uses `harness.research_lab` (zero boilerplate), runs two-pass refinement + plateau/clock-shift/delay engineering before freezing, opens internal holdback once, and locks `1` primary arm (max `2`) only if all marks pass. After every completion, the lead updates each pass's priors within its cutoff so consecutive loops compound strictly upward instead of restarting amnesic. |
| **`N = 2..5` (Orthogonal Multi-Pillar Wave — Active `N = 2`)** | `45m`, `4` cores, `8G` RAM, `4` Numba threads | **Zero-Overlap Pillar Partition:** Pair or partition slots across distinct structural dimensions — Mechanism-Surgery / Deeper (upgrading the best eligible first-pass lead), Orthogonal Institutional-Context (distinct data layers), and 14-Year Standalone / Untested-Literature (`2011–2018` `pre_nq` rescaled `R`/yr -> frozen -> untouched `2019–2023` `MNQ`), pairing two non-overlapping pillars at `N = 2` and rotating across waves. Dedicate a Synthesis slot whenever `>= 2` uncorrelated pillars clear holdback. |
| **`N = 6..10` or `N > 10` (Funnel + Verifiers + Red-Team)** | `30m`, `2` cores, `6G` RAM, `2` Numba threads | **Three-Tier Research Funnel:** `70%` Fast Falsifier Scouts (design screen ONLY on `2011–2018` `pre_nq` or `2020–2021` `MNQ`; never spend `2022–2023` holdback unless `t >= 3.0`, clock-invariant, and `+1`-bar delay-positive) + `20%` Deep Verifiers / Mechanism Surgeons (taking only top scout survivors through solvency/exit engineering, untouched holdback, and `REGISTRATION.sha256`) + `10%` Adversarial Red-Team Auditors (checking roll-gap bugs, clock artifacts, displacement, and shrinkage before spending private-exam budget). |

| Slot(s) | Share (when `N >= 10`) | Role (Phase 1 `--dev-train` alpha discovery active now; downstream fleet/payout policy lives in `strategy-portfolio`; Phases 2–3 dormant until owner pivot) |
|---|---:|---|
| **Slots 1–4** | **40% (`Deeper`)** | Test structural improvements to trading alpha around incumbent MNQ mechanisms (signals, entries, stop/target geometry, dynamic exits, regime filters) on unmodified `lucid_phase1_policy()` — NEVER account staggering or payout-policy grinding during discovery. |
| **Slots 5–8** | **40% (`Adjacent`)** | Explore alternate windows, retest timing, and volatility-scaled exits on LucidPro MNQ (fixed `lucid_phase1_policy()`; other firms/instruments remain dormant until owner pivot). |
| **Slots 9–10** | **20% (`Different`)** | Seek independent non-VORB/non-VBreak2 trading alpha on LucidPro MNQ and quantify overlap, joint downside, and incremental cash on fixed `lucid_phase1_policy()` (Phase 3 MES/MGC diagnostics remain dormant until owner pivot). |
| **Slot 11** | **Special (`Forensic`)** | Strictly read-only off-hours diagnostic and recommendation runner (`claude-da3` Opus 5.6 max with automatic `multicodex` Astra 6.3 Ultra failover; `ats-forensic-speed` uses `multicodex` directly) auditing `chi1` OS/network/CPU/NT8 hot path, logging, telemetry (`FastEval50K-FastFunded50K/tools/impl_telemetry/`, `impl_fleet/`), **1-for-1 live fills vs backtest model drift**, and **realized vs expected execution performance**. Tracks progress toward `>= 30` distinct verified `v48+` fills per mode for Gate D cost calibration and enforces the outcome-blind firewall (§5); implementation, deployment, and rollback are executed separately via `dev-cycle` during `16:00–16:50 CT` flat breaks (§7). |

### Closed dead-ends registry (`>= 113,231` prior MNQ trials — never re-grind)

| Closed family / result | Prior evidence | Rule |
|---|---|---|
| `VORB`/`VBreak2` inner-rule micro-tweaks | `76,800` prior MNQ variants already swept | Closed unless backed by a genuinely new structural mechanism |
| Account-setting grid tweaks | `36,288` prior `DECISION.md` trials (`+ 92 + 51` V1 trials) | Seed full `>= 113,231` prior count on incumbent descendants |
| `13` previously rejected MNQ sleeves (incl. sweep/gap fades) | Prior MNQ archive rejections | Do not re-run equivalent rules under new names |
| V1 `Q2` stuck-account relaxation | Returned `KEEP` in committed ledger | Closed |
| `SPD-011` passive breakout limit orders | Closed for adverse selection | Permanently banned for breakout entries |
| Cross-instrument `ES`/`RTY` day filters | Previous filter failures | Closed in Phases 1–2. Lifting the registry tag in Phase 3 does not authorize additional feeds. |

## 3. Mandatory literature mining (`~/git/academic-papers`)

Before drafting any new `HYPOTHESIS.md`, query only the mounted, checksummed pass-specific paper snapshot (immutable read-only SQLite FTS5 index, zero API key; run `stats` for exact document/category/chunk counts):

```bash
# Inside confined --worker-pack sandboxes (workers start in packs/<pack>/; immutable RO SQLite, ~0.1s, zero WAL writes):
python3 -B ../../scripts/query_papers_ro.py stats
python3 -B ../../scripts/query_papers_ro.py query --query "<mechanism, microstructure, sizing, or validation question>" --top-k 8
python3 -B ../../scripts/query_papers_ro.py research-brief --query "<hypothesis topic>" --top-k 12

```

Priority topics across missions include `market-microstructure`, `execution-optimal-trading`, `volatility-options-derivatives`, `commodities-futures`, `momentum-trend-following`, `kelly-bet-sizing`, `tail-risk-extreme-events`, `backtesting-validation`, `portfolio-construction-risk`, `statistical-arbitrage`.

Every `HYPOTHESIS.md` must cite relevant retrieved documents (`title`, `topic`, and `file` from `catalog.jsonl` / RAG output) — or explicitly state the query run and that no directly applicable mechanism was found.

## 4. Primary objective: risk-adjusted net owner payouts per day / year

Rank by after-tax bank-settled owner cash per session and per year for the nominated fleet. Phase 1 retains its five-slot LucidPro-only objective on unadjusted MNQ under `configs/firms/lucidpro_50k_dll_off.json`.
- Eval: `$156.10` standard (`$127.00` promo sensitivity, **`$223.00` list-fee stress**), `$3,000` pass (`$3,025` bot target), `$2,000` EOD trailing floor, `$100` lock, `40` micros, `$1.00/RT` live fee + Track 1 (`$2.00/$3.30`) + **`track2_4tick` decision stress** + causal half-edge;
- Funded: `$2,100` buffer, `40%` consistency cap, `$500` min request, `[2000, 2500, 2500, 2500, 2500]` caps, `90%` trader split, `5`-payout cap (`post_payout5_close_slot`), `39%` tax rate, dual-book payout check alignment;
- **Phase 1** uses `lucid_bridge.run_phase1_lucid_study` with unchanged v9 reserves and both books checked. Direct brokerage accounts cannot model prop payouts.
- **Phases 2–3** use `prop_bridge.run_prop_study` with `fleet_sim.py` for LucidPro or BoxcarPrime and `mffu_sim.py` for MyFundedFutures v3. Score Phase 2 against both the unchanged firm incumbent and `no_trade`, requiring the same arm to win both comparisons as in Phase 1. Score Phase 3 against `no_trade` and disclose date-aligned one-micro MNQ trade overlap, correlation and conditional net on losing MNQ days.
- **All phases** require absolute ruin and outlay caps (`max_outlay <= 5000.0` on a `$5,000` opening wallet; optional `0 <= outlay_budget <= 2500.0` relative worst-5% allowance authorized `2026-12-24` solely for preregistered bounded early-deployment coordination studies with positive preregistered `max_ruin_prob` plus an independent unrounded observed `p_ruin == 0.0` veto, default `0.0`), relative limits against any incumbent, separate fee and slippage stresses, annual cohorts, worst year and leave-one-year-out checks. Keep statistical verdicts separate from evidence coverage. Only `FULL_DUAL_FEED` can support an actionable `CHANGE`. MES has `PROVISIONAL_PARTIAL_CONFIRMATION` on common dates from 2025-05-21 through 2026-07-31. MGC has `PROVISIONAL_SINGLE_FEED`. Missing historical news (`PROVISIONAL_INCOMPLETE_NEWS`) and unverified transfers (`EXPLORATORY_TRANSFER`) also veto action. Report `KEEP` and `INSUFFICIENT_EVIDENCE` unchanged.


## 5. Live-to-research outcome-blind firewall (non-negotiable)

Slot 11 (`Forensic`) operates outside research sandboxes and enforces a strict one-way **outcome-blind firewall**:
- **Permitted exports.** Daily reporting publishes `inputs/execution_physics_{broker_sim,real_money}.json` independently. The closed `execution_physics.v2` schema exports the deployment digest, mode, pooled legs and suppressed aggregates with at least ten distinct finite contributors for fees, each permitted dispatch stage, paired fill latency (clock bound at most 50 ms), and each disclosed subgroup. Keep private audits, receipts and measured inputs out of discovery and examination. Only the dedicated deployment sweep reads the matching published measurement.
- **Strictly forbidden in research inputs, prompts, or slot prioritization:** live trade PnL, exit win/loss flags, trade side, execution prices, room/equity curves, live EV rankings, `PROP_FIRM_STRATEGY_MAP.md` live status banners, or post-cutoff holdout answers.
- **Zero-tolerance breach rule:** Any unapproved file read, live-outcome leakage, or holdout exposure doubt immediately downgrades the round to `HOLD` (development-only), patches isolation, and restarts under a new round ID. *Doubt means development only.*

## 6. Statistical governance, holdout truth, and 30-fill calibration

1. **Retrospective vs. virgin data:**
   - **Incumbent descendants in any slot:** Seed `>= 113,231` prior MNQ trials and label historical passes `PROVISIONAL_RETROSPECTIVE`.
   - **Novel mechanisms in any slot:** Mask all post-`2026-07-31` files AND `MNQ_m1.parquet` via `HARNESS_QUARANTINE_FILES` (verified with `test -c`).
2. **Alpha spending and bootstrap resolution:**
   - Charge Phase 1 (sole active mission, strictly `mnq_incumbent`) and any future incumbent transfers to `mnq_incumbent` (at least 113,231 previous trials). Read all sibling histories before admission. A later firm or symbol never resets the family. When the owner explicitly re-enables dormant Phase 2 (`combined`, `boxcar`, or `mffu`, zero holdout access), genuinely independent standalone MNQ families (no incumbent policy overrides; independent non-descendant ancestry established before registration) start at `s=1` under the shared registry. Keep all five closed MNQ families closed everywhere.
   - Restrict each study to `<= 2` monotonic free parameters (`<= 4` actable arms) so `adjacent_grid_check` stays valid.
   - Require **`B >= max(1000, ceil(10 * s * (s + 1)))`** across every era and both block lengths (`L ∈ {21, 63}`) and verify unrounded Romano-Wolf `p_adj <= alpha_s = 0.10 / (s * (s + 1))`.
   - Enforce identical-input parity (`0` diffs) for Gates A and B, plus cross-feed robustness for Gate C.
3. **Holdout truth (~62 sessions — veto only):** Quarantined Databento MNQ holdout covers only `2026-08-01..2026-10-28` (~62 sessions). Treat it strictly as a **single shared Phase-1 veto** (never proof of edge), opened once only via `registry.unlock_holdout` after clearing all dev, parity, champion-bar, and alpha-spending gates plus written owner approval.
4. **30-fill calibration truth (costs ONLY):** Accumulating `>= 30` distinct verified live fills (deduplicated across synchronized accounts, published strictly in `30`-signal batches with pooled `entry`/`exit` slippage, per-slot `VORB`/`VBreak2` `>= 10` and size-stratified `1-5`/`6-19`/`20-40` `>= 10` finite-contributor sufficiency + single-snapshot complementary suppression, and clock-bounded `<= 50.0 ms` fill latency) calibrates **execution costs (Gate D) ONLY** — it has insufficient statistical power to prove strategy edge, which requires a pre-registered forward test.

## 7. Stagnation breaker, host safety, quota failover, and deployment authority

- **Stagnation checks.** Enforce the [wave restrictions](#schedule-each-discovery-wave) first. After 10–15 consecutive discovery nulls in Deeper slots, pause incremental edits and review the mechanism against fresh pass-specific literature before changing its structure.
- **Host safety, around-the-clock research sweeps, & off-hours Slot 11 forensic (`2026-12-23` / `SPD-077`):** Research sweeps (`sandbox.sh --mode=sweep`) are authorized around the clock (`--allow-high-load` default in `run_phase1_worker.sh`, `--strict-load` to re-enable `load1 <= 16.0`) strictly serialized (`HARNESS_SWEEP_SLOTS=1`) under all `sandbox.sh` CPU/RAM/swap/disk/network caps plus measured disk (`>= 10 GiB`, exit `42`) and `MemAvailable` (`>= 8 GiB`, exit `46`) admission and automatic in-place `systemctl --user freeze`/`thaw` pause/resume. Existing Slot 11 live forensic timers (`ats-forensic-opus.timer` / `ats-forensic-speed.timer`, `Persistent=false`) and launcher remain unchanged on their off-hours schedule (`Mon..Fri 00..07:25:00` and `17..23:25:00 America/Chicago`, with weekday `[08:20, 17:05) CT` start block and pre-`08:25 CT` completion deadline).
- **Model & quota routing (`2026-12-25`):** Launch new Stage-1 research workers (Slots `1..10` and auxiliary `12..111`, preserving Slot `11` Forensic reservation) via explicit `--phase phase1 --dev-train --pass1-only --runner multicodex --concurrency 2 --pipeline-version v3_recursive --mechanism-family "$FAMILY" --idea-source "$SOURCE" --mechanism "$KEY" --params-json "$CLAIM"` (generic, unpinned `multicodex exec` running Codex Astra 6.3 Ultra via launcher defaults, nested subagents included; `--concurrency 2` sets each worker's `45m / 4c / 8G / 4 Numba threads` tier while the host scheduler enforces the **`<= 2` simultaneous orthogonal research agents** cap across slots and nested agents; `--runner claude` / `--runner claude-da` remain supported in code when needed; zero new `agy-neon-xhigh` launches; existing launcher flags and runner-independent Stage-2 sweep path preserved intact), keeping host headroom caps and `MemAvailable` gating enforced. Keep Slot 11 live forensic cycles on **`claude-da3`** Opus 5.6 max with automatic read-only **`multicodex`** (Codex Astra 6.3 Ultra) failover (`ats-forensic-speed` uses read-only `multicodex` directly).
- **Standing autonomous deployment authority, docs, and `main` push (`2026-12-24`):**
  - **Signal- and financial-risk-identical speed, engine, logging, and reliability upgrades (recommendations surfaced by read-only Slot 11 Forensic, implemented and verified via `dev-cycle`):** standing permission to dev-cycle, pass all local/hosted CI and adversarial review, update all affected docs, merge/push to `main`, and automatically install and enable on `chi1` during verified-flat `16:00–16:50 CT` CME breaks with resumable checkpoints, rollback, and Telegram confirmation.
  - **Objectively better verified trading strategies, sleeves, sizing rules, or fleet/payout policies (Slots 1–10 / shadow forward tests):** standing permission to dev-cycle, update all affected docs, merge/push to `main`, and progress automatically to live deployment without pausing for extra owner confirmation **strictly after** clearing every applicable statistical/forward-test, slippage-stress, exact-zero-ruin, candidate-specific Gates A–D parity, independent two-model-family review, clean local/hosted CI, and staged rollout gate (`10` matching dry sessions → `1`-unit calibration `30` distinct qualified fills with separate broker-sim vs. real-money deployment provenance → registered measured-cost rescoring → full size), deploying exclusively inside verified-flat `16:00–16:50 CT` CME breaks with resumable checkpoints, rollback, and Telegram confirmation. Preserve the sealed Phase-1 single-use holdout veto (`registry.unlock_holdout`) and zero deployment authority inside `sandbox.sh`.
