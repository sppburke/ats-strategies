---
name: strategy-portfolio
description: >-
  Lead-only lifecycle owner for ats-strategies: run private 2024-2026-07-31
  unseen exams on checksum-locked strategy-research packs, independently
  reproduce winners, govern downstream portfolio admission and account
  sizing/staggering, enforce candidate-specific NinjaTrader 8 parity (Gates
  A-D), control sealed holdout vetoes, and run staged live promotion and daily
  model-vs-fill monitoring. Never grants research sandboxes live authority.
---

# Strategy Portfolio (Private Exam, Admission, Parity & Live Lifecycle)

Lead-only governance for taking checksum-locked `strategy-research` candidates from unseen exam verification through portfolio admission, downstream account/fleet sizing, NinjaTrader 8 C# parity, staged live deployment, and live monitoring. `AGENTS.md` and `.agents/skills/research-harness/SKILL.md` apply without restatement.

## 1. Private unseen exam (`2024-01-01 .. 2026-07-31`)

Run strictly by the lead inside network-isolated `sandbox.sh --mode=sweep --phase phase1 --private-exam` (`HARNESS_SWEEP_SLOTS=1`, binding `$STATE/registry/private_exam` writable ONLY for lead exam runs) using `harness.private_exam.run_private_exam` (and `grade_exam_batch` across multi-pack batches) — **never** inside `--dev-train` research workers and **never** disclosing exam outcomes back into `strategy-research` prompts.

1. **Fail-closed lock verification:** `verify_registration_manifest(pack_dir)` verifies `REGISTRATION.sha256` byte-for-byte (rejecting symlinks, path traversal, missing `REGISTRATION.md` or `strategy.py`, or post-lock edits). Any modification after lock invalidates the submission.
2. **Standardized evaluation:** Score every registered arm plus `incumbent_v9` and `no_trade` on the **exact same standardized LucidPro `$50,000` contractual policy** (`lucid_phase1_policy()`) across `2024-01-01 .. 2026-07-31` (`2023` bars used strictly for causal warmup; zero `2023` trades scored).
3. **Mandatory exam marks (all required for `EXAM_PASS`):**
   - **Dual-feed confirmation:** Full causality + NaN-truncation suite and positive net cash beating `incumbent_v9` by at least `delta_min` (`$500/yr`) on BOTH `unadj_dev` (primary) and `nt_backadj_dev` (secondary).
   - **Split-half consistency:** Positive chronological net cash (mean across up to `21` equal-length consecutive chronological start offsets, zero resampling, reducing Week-1 `stop_after_fails=3` start-date sensitivity) beating `incumbent_v9` separately on BOTH halves of the unseen exam (`H1: 2024-01-01..2025-04-15` and `H2: 2025-04-16..2026-07-31`).
   - **Delayed-entry survival:** Positive net cash beating `incumbent_v9` under `+1` bar delayed execution (`shift_events_entry_delay(events, 1)`).
   - **Friction & tie-rule stress survival:** Positive net cash and nonnegative gain over `incumbent_v9` across `half_edge`, `all_in_3.30`, `track2_2tick`, `track2_4tick`, `list_223`, non-flip under `target_first` (`mean > 0` and `delta_vs_inc >= delta_min`), plus diagnostic `measured_1`. Any `EXAM_PASS` candidate then runs separate Gate D Jan–May `2026` TBBO quote-fill replay (`harness.tbbo`) before promotion.
   - **Calibrated solvency:** `p_ruin <= incumbent_p_ruin` on every scored cell (enforcing exact `p_ruin == 0.0` whenever unmodified stock is `0.0`, capped at `<= 0.0002` on base runs and `<= 0.001` on mandatory stresses plus `measured_1` so candidates can never be riskier than stock without getting trapped by stock `rebuy_cooldown=3` stress-fee tails) and worst-5% outlay `<= $5,000`.
   - **Batch false-discovery control:** Step-up Benjamini–Hochberg (`q <= 0.05`) across every registered arm in a pack (`run_private_exam`) and across all packs in a multi-pack batch (`grade_exam_batch`), across BOTH block lengths (`L ∈ {21, 63}`) against both `incumbent_v9` and `no_trade`.
4. **Tamper-evident recording & independent reproduction:** Every exam run appends `EXAM_START` before causality/scoring and `EXAM_COMPLETE` (or `EXAM_FAILED` on abort) to `$STATE/registry/private_exam/phase1_private_exam.jsonl` (invisible to all `--mode=agent` workers), refusing duplicate runs unless explicit `allow_reproduce=True` is passed. Before advancing any `EXAM_PASS` candidate, the lead independently reproduces its exact trades and exam metrics on a clean committed checkout (`0` diffs).

## 2. Downstream portfolio admission, replacement & account sizing/staggering

Only **after** a trading strategy clears the private unseen exam (or under explicit owner authorization for a signal-identical policy change):

- **Replacement vs. addition comparison:** Compare keeping the incumbent alone, replacing with the challenger, and combining both on identical aligned sessions, checking net cash, worst year, `2021`/`2025` drawdown overlap, correlation, and exact `0.0` ruin.
- **Downstream fleet/payout policy layer:** Account staggering, rebuy cooldowns, funded daily caps, withdrawal minimums, and reserve schedules (such as Study 13's synchronized five-slot policy) are evaluated strictly here as a secondary portfolio layer on top of verified trading alpha — never substituted for strategy alpha during discovery.
- **Prospective shadow forward tests:** Signal-identical fleet/payout candidates awaiting statistical confirmation run privately via host-only `harness.shadow_forward` (`~/.local/state/ats_telemetry/shadow_forward/`, zero trading authority, kernel-masked from all research sandboxes).

## 3. NinjaTrader 8 parity, sealed holdout veto, & staged live rollout

Before any verified strategy or policy touches live capital on `chi1`:

1. **Candidate-specific C# implementation & Gates A–D parity:** Implement the strategy cleanly in canonical `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/`, verify `0` diffs across Linux Roslyn parity (Gate A), live `a7-max` DEMO NinjaTrader 8 export (Gate B — using candidate-specific drivers, never assuming `v48`/`v9` receipts cover new signals), DST/early-close cross-feed checks (Gate C), and causal TBBO depth/slippage replay (Gate D).
2. **Sealed Phase-1 holdout single-use veto (`2026-08-01 .. 2026-10-28`):** Opened **at most once** via `registry.unlock_holdout` strictly after `EXAM_PASS`, candidate-specific Gates A/B/C `PASS`, frozen commit, and written owner approval. Holdout acts strictly as a veto, never proof of edge.
3. **Delivery & staged live rollout (`AGENTS.md` standing deployment authority):** Complete independent two-model-family adversarial review, full documentation updates (including all three copies of `PROP_FIRM_STRATEGY_MAP.md`), clean local and hosted `main` continuous integration, and staged rollout (`10` matching dry sessions → `1`-unit `30`-fill calibration with separate broker-sim vs. real-money provenance → registered measured-cost rescoring → full size), installing exclusively during verified-flat `16:00–16:50 CT` CME breaks with resumable checkpoints, rollback preserved, and Telegram confirmation.

## 4. Live monitoring, model-vs-fill drift, and auto-shelving

- **Slot 11 Forensic (`ats-forensic-opus.timer` / `ats-forensic-speed.timer`, off-hours outside `08:25–17:05 CT`):** Continuously compares live fills 1-for-1 against the backtest model, tracks progress toward `30` distinct verified fills per mode (broker-sim vs. real-money kept strictly separate), and publishes outcome-stripped `execution_physics.v1` strictly at multiples of `30` distinct eligible signals.
- **Outcome-blind firewall:** Raw live PnL, win/loss flags, trade sides, execution prices, and equity curves NEVER cross back into `strategy-research`.
- **Shelving & rollback:** Any verified parity break, unexplained `QTY_MISMATCH`, or live slippage exceeding registered break-even bounds halts scaling immediately and rolls back to the pinned baseline during the next flat window (or immediately if broker safety requires).
