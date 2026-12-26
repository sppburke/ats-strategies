---
name: research-harness
description: >-
  Operate and extend research-harness/ safely for offline strategy prototyping,
  causality verification, C# NinjaTrader 8 parity (Gates A-D), statistical
  evaluation, and trial-ledger management. Use whenever running tests,
  extracting data slices, implementing a strategy pack, running studies,
  verifying ledgers, or executing Gate A/B/C/D checks in research-harness/.
  Grants zero live trading or production deployment authority.
---

# Research Harness Operations

Authoritative method reference: [research-harness/PLAYBOOK.md](../../../research-harness/PLAYBOOK.md) and [research-harness/README.md](../../../research-harness/README.md). Read both before running any real-bar study. This skill records exact verified commands, operational hazards, and codebase boundaries without duplicating the playbook. `AGENTS.md` applies without restatement.

## 1. Authority, isolation, and host-only exceptions

- **Never trade, never touch `chi1` (live production VPS), live credentials, or live telemetry SQLite.** Research ends in a written proposal (`HANDOFF_TO_LIVE_OPS.md`).
- **Run harness commands from `research-harness/` inside `scripts/sandbox.sh`:**

```bash
cd research-harness
HARNESS_QUARANTINE_FILES=/path/a:/path/b \
  scripts/sandbox.sh --mode=<quick|build|sweep> [--allow-high-load] -- <command>
```

| Mode | Wall cap | Enforcement & limits | Use for |
|---|---:|---|---|
| `quick` | `10s` | Per-invocation `systemd-run --user --scope`: `CPUQuota=400%`, `CPUWeight=10`, `MemoryHigh=6G`, `MemoryMax=8G`, `MemorySwapMax=0`, `nice 19`, `ionice 3`, `bwrap --ro-bind / /` blocklist, `--unshare-net`, `--unshare-pid`, 18 GiB state cap | Hashes, quarantine `test -c`, ledger checks |
| `build` | `240s` | Same per-invocation caps | Unit tests, slice extraction, Gate A/C/D checks |
| `sweep` | `12h` (`43200s`, 24/7) | Same caps + strictly single-slot `flock` (`HARNESS_SWEEP_SLOTS=1`) + measured disk free (`>= 10 GiB`, exit `42`) & `MemAvailable` (`>= 8 GiB`, exit `46`) admission + in-place `systemctl --user freeze`/`thaw` on pressure + manual `load1 <= 16.0` (exit `44`, `--allow-high-load` authorized 24/7) | Real-bar studies and bootstrap sweeps |
| `agent` (`--dev-train`) | `90m` (1) / `45m` (2–5) / `30m` (6+) | Concurrency-scaled via `HARNESS_AGENT_CONCURRENCY` or `--concurrency N` (8c/12G, 4c/8G, 2c/6G respectively, nice 16, zero swap) | Pass 1 discovery through 2021 or single-use validation through 2023 |

- **Important isolation truths (verified in `scripts/sandbox.sh`):**
  - Default mode (without `--worker-pack`) uses a read-only-root (`--ro-bind / /`) blocklist. For isolated multi-worker runs, pass `--worker-pack <pack>` to enforce a **positive allowlist** (`--tmpfs /mnt/data`, `--tmpfs "$REAL_HOME"` concealing all host home credentials, `.claude.json*` persistent/temporary/backup/lock/late-created files, `~/.gemini`, and local telemetry/fleet roots while selectively RO-binding only verified runtime paths inside `$REAL_HOME` plus `PYTHONUSERBASE="$REAL_HOME/.local"`, `--tmpfs` over custom `INCOMING_CRED_ROOTS` including `CLAUDE_HOME`, `CLAUDE_DA_HOME`, `CLAUDE_DA3_HOME`, and `AGY_HOME` and `HIDE_DIRS` outside `$REAL_HOME`, `--tmpfs "$STATE/.build/workers"` with least-privilege cache-only binds for `$WORKER_BUILD/{tmp,dotnet,numba}`, read-only harness code, configs and pass-specific inputs). A synthetic agent receives zero real bars. Development uses verified pass-specific feeds and context. The launcher enforces memory and disk admission before dispatch. Optional `--agent-config-dir` / `--agent-home` expose staged credentials ONLY to the owning invocation; in `--mode=sweep`, approved pre-cutoff dev slices (plus optional verified `$STATE/data/context/` `<= 2026-07-31`) for the selected phase are mounted RO and `packs/<pack>/` is RO except `ledger/` and `reports/`.
  - `--mode=sweep` enforces `HARNESS_SWEEP_SLOTS=1` and acquires a crash-safe host-side `flock` admission slot **BEFORE** evaluating disk (`42`), memory (`46`), code drift (`45`), and host load (`44`), then supervises the running scope (`RuntimeMaxSec=43200`, preserving caller stdin via `<&0`) with automatic in-place `systemctl --user freeze`/`thaw` whenever free disk or `MemAvailable` drops below `HARNESS_MIN_DISK_FREE_GIB` (`10`) or `HARNESS_MIN_MEM_AVAIL_GIB` (`8`). Keep heavy C# parity builds serialized.
  - **Exit codes:** `2` = bad args or invalid headroom/slot config, `42` = `$HARNESS_STATE` > `18 GiB` or free disk `< HARNESS_MIN_DISK_FREE_GIB`, `44` = host 1-min load > `16.0` (manual runs without `--allow-high-load`), `45` = code drift while waiting for admission, `46` = host `MemAvailable` `< HARNESS_MIN_MEM_AVAIL_GIB` (or unreadable meminfo), `143` = `SIGTERM` on `RuntimeMaxSec` or termination. Never bypass `42`, `45`, or `46` (`--allow-high-load` skips ONLY `load1` and is authorized 24/7 under the owner's `2026-12-23` directive).
- **Exact host-only exceptions (outside `sandbox.sh`):**
  - [Phase 1 host bookkeeping](../../../research-harness/README.md#host-yield-review) includes claims, scorecard publication, allocation, failure dispositions, retrospectives and rollback checks. Conceal the private scorecard in every unauthorized mode, including alternate state roots. Test a real Pass 1 mount before activation. Keep the authorized exam sweep intact.
  1. `git` commits, branches, and merges (strategy packs live on `research/<pack>` and merge to `main` via `--merge`, NEVER `--squash`, so ledger commit hashes stay valid).
  2. Explicitly owner-authorized **Gate B on `a7-max` DEMO ONLY:** for the pinned `v48`/`v9` incumbents, run `scripts/gate_b_a7max.sh --mode=v48-v9` (NEVER bare default `--mode=non-mutating`, which overwrites `packs/mnq_fast50k/reports/gate_b_manifest.json` with `BLOCKED_AWAITING_NT8_EXPORT`). Requires pre-compiled `Driver_V48.dll` and `Driver_V9.dll` in `$HARNESS_STATE/.build/csharp/`; exits `3` inside `a7-max` protected schedule windows; fails closed unless `0` enabled strategy rows of ANY kind, `>= 1` simulation account, `0` live/plain-numeric accounts, `0` open positions, `0` working orders, unchanged `NinjaTrader.Custom.dll` SHA-256, and `0` trade/payout diffs. New strategy candidates are NOT tested by `--mode=v48-v9` and require their own candidate-specific Gate B driver and verification on `a7-max` DEMO.
  3. **Private preregistered LucidPro `$50K` shadow forward-test tracker (`PYTHONPATH=src python3 -B -m harness.shadow_forward {register,evaluate,verify,status} --study-id <id>` from `research-harness/` on a clean committed checkout — `register` also requires `--start-date` and either `--candidate-policy-json` or `--reservation-file` + `--arm`):** read-only on canonical private `~/.local/state/ats_telemetry/{bars/MNQ_live_1m.parquet,drift_cumulative.json}`, writing locked SHA-256 hash-chained ledgers and sibling `.head.json` receipts strictly under `~/.local/state/ats_telemetry/shadow_forward/` (already kernel-masked from all `sandbox.sh` modes). Subsequent `evaluate`/`verify`/`status` runs require the registered clean commit, and exit `0` still requires checking for verified `PASSED` status (`HOLD`, `RUNNING`, and `INSUFFICIENT_EVIDENCE` also exit `0`). Carries zero trading, live-mutation, or deployment authority; research sandboxes never read its outputs.
- **`HARNESS_STATE` and canonical `/mnt/data/market-data/local/` hub:** `HARNESS_STATE` resolution order in `data.py` and `sandbox.sh` is (1) explicit `$HARNESS_STATE` env var → (2) `/mnt/data/ats-strategies-backtests/2026-12-22-research-harness` ONLY when that directory exists and `research-harness/data/` does not exist → (3) `research-harness/` itself (`run_phase1_worker.sh` independently prefers the existing external state directory when `$HARNESS_STATE` is unset). Set `HARNESS_STATE` explicitly on new machines. Source all raw market data from `/mnt/data/market-data/local/` (see `.agents/skills/market-data-hub/SKILL.md` and `configs/datasets.json`; exposed via `harness.data.MARKET_DATA_HUB` and `harness.tbbo`), stage checksummed cutoff-bounded slices into `$HARNESS_STATE/data/`, **never create `research-harness/data/` inside git**, and **never execute stale code copies inside `$HARNESS_STATE`**.

### Phase selection & mode visibility

Before each Stage 1 dispatch, check 255 GiB free disk and `MemAvailable` against `--min-mem-gib`, then `HARNESS_AGENT_MIN_MEM_GIB`, then 8 GiB when neither is set. Verify the declared `--component` functions and active manifest checksums and features. Refusals must record the attempt without calling a runner. Leave `$WORKER_BUILD/numba` private to the pack and keyed by harness source, Python, Numba and thread count. Keep the sweep pause thresholds separate.

Follow the [host staging and dispatch instructions](../../../research-harness/PLAYBOOK.md#appendix-active-phase-1-worker-launch-workflow) before launching. Reconcile every historical `sr_*` pack in `harness.phase1_frontier`, including later arrivals, F02's historical provenance and F11's 42 open trials. Claim each design once using all components and required inputs. An overlap requires verified changed-premise evidence. Every scored dispatch must extend its starting ledger head with a newly registered terminal trial under `HARNESS_CLAIM_ID` and finish with zero open trials. Use `--unscored` only for non-scoring work.

`--dev-train` on the launcher defaults to `--pass1-only`. Read `DEV_TRAIN_PASS1_PRIORS.md` and query `academic_pre2022.db` in discovery. A custom prompt follows the same contract. Positive chronological improvement on both feeds permits a host freeze. Only `--validate-frozen` continues the same claim through 2023 with `DEV_TRAIN_PRIORS.md` and `academic_pre2024.db`. The sandbox spends `FREEZE_TRANSITION.json` once and mounts strategy code read-only. No development worker sees full literature, host phase chains, measured prices, live execution aggregates, raw market sources or private exam records. Pause affected runs after isolation failures and preserve the private registry masks during rollback.

Active research is locked exclusively to **Phase 1 LucidPro `$50K` (`DLL_OFF`) MNQ** (`2026-12-25`), launching new Stage-1 workers via `--phase phase1 --dev-train --pass1-only --runner multicodex --concurrency 2 --pipeline-version v3_recursive --mechanism-family "$FAMILY" --idea-source "$SOURCE" --mechanism "$KEY" --params-json "$CLAIM"` (generic, unpinned `multicodex exec` running Codex Astra 6.3 Ultra via launcher defaults; `--concurrency 2` sets each worker's `45m` / `4c` / `8G` RAM / `4` Numba threads tier while the host scheduler enforces `<= 2` simultaneous agents; `--runner claude` / `--runner claude-da` remain supported in code when needed; zero new `agy-neon-xhigh` launches; Phase 2/3 flags remain dormant in code ready for future owner-directed switches). Keep Stage-1 discovery, lead-only private exams, and Stage-2 registered studies strictly separate (combining `--dev-train` or a non-auto `--runner` with `--study-script` exits `2`):

```bash
# Stage 1 discovery after host staging and frontier reconciliation
KEY='morning continuation'
CLAIM='{"components":["early range expansion"],"inputs":["close","volume"]}'
scripts/run_phase1_worker.sh --phase phase1 --slot 1 --dev-train --pass1-only --runner multicodex --concurrency 2 --pipeline-version v3_recursive --mechanism-family morning_continuation --idea-source orthogonal_exploration --mechanism "$KEY" --params-json "$CLAIM" --min-mem-gib 10 --pack lucid_candidate

# Same claim, once, after host screening writes FREEZE_TRANSITION.json
scripts/run_phase1_worker.sh --phase phase1 --slot 1 --pack lucid_candidate --dev-train --validate-frozen --concurrency 2 --min-mem-gib 10

# Registered Stage-2 study (OMIT --dev-train and omit any non-auto --runner)
# Generate DESIGN on the host after the private batch grade with lucid_bridge.build_phase1_reservation_payload
scripts/run_phase1_worker.sh --phase phase1 --slot 1 --pack lucid_candidate --min-mem-gib 10 \
  --study-script registered --mechanism "$KEY" --params-json "$DESIGN"

PYTHONPATH=src python3 -B -m harness.registry --phase phase1 status
```

Use the [Phase 1 execution contract](../../../research-harness/PLAYBOOK.md#native-execution-and-account-roles) for `modify_native_events`, generic additions, fixed daily fill limits and V00/V10/V01/V11 roles. Verify zero opposing minutes on actual evaluation and funded intervals at every stage. A single arm in one layout cell needs both ±15% neighbours per axis, both controls and both feeds in the same 2020–2021 discovery window. Verify the completed trials through `stats.verify_dev_plateau_evidence`.

For a [locked study](../../../research-harness/PLAYBOOK.md#reserve-the-locked-study), supply the separate pre-exam manifest and receipt pins. The host checks private passage, identity and ledger before reserving. The worker rechecks the frozen design, runs `run_phase1_lucid_study` for both eras at 21 and 63 sessions with a 252-session horizon and writes `reports/study_report.md`. Match the unrounded comparisons to the closed ledger. Preserve historical payloads for older packs.

| Sandbox invocation | Market data visible | Registries & exam ledger |
|---|---|---|
| `--mode=agent --worker-pack <p>` (synthetic default) | Zero real-bar parquets (`--tmpfs /mnt/data`) | Phase registries RO; `registry/private_exam/` hidden |
| `--mode=agent --worker-pack <p> --pass1-only` | `dev_train_pass1/` and `context/dev_train_pass1/` through 2021 | Sanitized closures only |
| `--mode=agent --worker-pack <p> --dev-train` | Frozen workbench only, verified `dev_train/` and `dev_train/context/` through 2023 | Host freeze pin read-only, private records hidden |
| `--mode=sweep --worker-pack <p> --phase <phase>` | Approved `<= 2026-07-31` dev slices (Phases 1–2: MNQ bars + manifest + quotes/boundaries; Phase 3: adds `data/phase3/` MES/MGC bars + manifest) | Phase registries RO; `registry/private_exam/` hidden unless `--private-exam` |
| `--mode=sweep --phase phase1 --private-exam` (lead only) | Approved `<= 2026-07-31` MNQ dev slices | `registry/private_exam/` writable for `EXAM_START`/`EXAM_COMPLETE` |
| `--mode=sweep --phase phase1 --deployment-validation` | Verified registered feeds, context and one pinned mode snapshot | Reads only the required exam ledger from the private registry, spends a family study and records a private decision. No trading authority |
| General `quick` / `build` | Quick hides raw roots and aliases. Build permits extraction and parity. | Private records hidden under both state paths |

For a registered Stage-2 study, generate `$DESIGN` with `harness.prop_bridge.build_prop_reservation_payload` when calling `prop_bridge.run_prop_study(primary_grid=None)` (matching `mechanism_key`), or `harness.lucid_bridge.build_policy_reservation_payload` for existing Phase-1 packs calling `lucid_bridge.run_phase1_lucid_study` (never mix the two formats). Verify actual file hashes before spending a study number. Established families spend across registries, with at least 113,231 prior trials.

Keep statistical verdicts separate from evidence coverage. Only `FULL_DUAL_FEED` can support an actionable `CHANGE`. MES has `PROVISIONAL_PARTIAL_CONFIRMATION` on common dates from 2025-05-21 through 2026-07-31. MGC has `PROVISIONAL_SINGLE_FEED`. Missing historical news (`PROVISIONAL_INCOMPLETE_NEWS`) and unverified transfers (`EXPLORATORY_TRANSFER`) also veto action. Report `KEEP` and `INSUFFICIENT_EVIDENCE` unchanged.

## 2. Data, holdout quarantine, and retrospective honesty

- **Research cutoff:** `data.RESEARCH = ('2026-07-31', '2026-08-01T00:00:00Z')`. `load_instrument_bars` refuses any session after `2026-07-31`.
- **Quarantine masking discipline:** Prefix EVERY `sandbox.sh` command with `HARNESS_QUARANTINE_FILES` listing exact regular-file paths separated by `:` (no globs, no directories) and verify `test -c <file>` using that **exact same** `HARNESS_QUARANTINE_FILES` prefix. Quick and ordinary sweep commands hide the raw market roots, hub overrides, external alias targets and legacy `MNQ_m1.parquet`. Build preserves authorized extraction and parity with holdout masks. Research loaders check staged Parquet footer bounds first. All unauthorized modes conceal the private registry in both active and default state.
- **Timestamps, whole ticks, and back-adjusted bars:** Use `timestamp_mode="open"` for bar-start feeds (Databento) and `timestamp_mode="close"` for bar-end platforms (NinjaTrader). Convert prices to exact whole ticks (`require_on_tick=True` for unadjusted futures). **Always set `relative_half_edge=False` for any back-adjusted generic run** (`price_adjustment="back_adjusted"` distorts MNQ prices by `283.75–3,778.00` points).
- **Retrospective snooping truth (`>= 113,231` prior MNQ trials):** Prior MNQ studies (`2019–2026-12-08`) already ran `76,800` VORB/VBreak2 inner-rule variants + `36,288` account-setting trials + `92` + `51` V1 trials (`>= 113,231` total). Seed incumbent descendants honestly with these prior counts and label historical passes `PROVISIONAL_RETROSPECTIVE`.

## 3. Verified codebase boundaries and traps (`src/harness/`)

| Component | Verified behavior / trap | Required operational rule |
|---|---|---|
| `pass1_components.py` and `research_lab.scout_pass1` | Reference occupancy and actual daily fills count different events. A scout promotion or near miss carries no admission. | Follow [Pass 1 screening](../../../research-harness/PLAYBOOK.md#pass-1-screening). Verify the returned trial genesis, preregister all arms, preserve the selection family and inspect the per-arm autopsy. |
| `eval_risk_scale_bps` | An integer 1–10000 overrides event risk before sizing V10 and V11 evaluations. Omission inherits the original scale. | Keep stock evaluation and funded sizing intact. Verify the exact frozen setting, actual exposure intervals and simultaneous quantity tiers through measured replay. |
| `stats.TrialLedger(path=...)` vs `optimizer.run_generic_study(ledger_path=...)` | Different parameter names (`path` vs `ledger_path`). `TrialLedger()` defaults to MNQ's ledger + `PRIOR_TRIALS`, whereas `run_generic_study` requires `ledger_path`, takes no `prior_trials` argument, and initializes a new ledger with `{}` (`optimizer.py`). `verify_chain()` verifies hash links only and does **NOT** flag open/uncompleted trials. | Always pass an explicit pack ledger path. For MNQ incumbent descendants using `run_generic_study`, pre-seed the ledger explicitly via `TrialLedger(path=...).seed_prior_trials(prior_trials={...})` (`>= 113,231` breakdown) BEFORE calling `run_generic_study`. Always verify `0` open trials separately (§5); recover crashed trials via `ledger.complete(tid, {}, "FAILED", status="FAILED")`. |
| `fleet_sim.py` + `lucid_bridge.py` | Single contractual 5-slot LucidPro `$50K` lifecycle engine (`dual_book_payout_check=True` in Phase-1 studies, matching `FastFunded50K.cs:6383-6390`). `lucid_bridge.run_phase1_lucid_study` adapts standalone generic or composite (native decisions plus generic additions) tapes enforcing `stop_ticks >= 1` and `0 < exit_m <= min(1365, session_end)`. For generic sleeves, a missing (`NaN`) bar at `exit_m < hard_cap` (`min(session_end, max_exit_m, news_flatten_m)`) rolls causally forward to the first finite bar in `(exit_m, hard_cap]` (matching `optimizer.py`, checking stops/targets first and flattening on bar close minus timed slippage, updating `busy = xb`); missing bars at `hard_cap` or across `[exit_m, hard_cap]` still fail closed with `ValueError("Missing exit bar...")`. Diagnostic `measured_1` archive per-leg slippage reuses `studies.MEASURED_1` by sleeve name (generic sleeves use VBreak2 as a documented intraday proxy; never added to `MANDATORY_STRESSES`). Boxcar fee/re-entry flags and 21-session inactivity approximation remain provisional. | Use `lucid_bridge.run_phase1_lucid_study` for all Phase-1 LucidPro `$50K` studies; keep unmodified `v9` reserve `[2000]*5` as incumbent baseline and flag payout-5 drain separately. |
| `registry.py` (`Phase1Registry`) | Host-owned phase ledgers share one admission lock and family spending. | Select `--phase phase1`, `--phase phase2` or `--phase phase3` on the registry, sandbox and launcher. Reconcile abandoned reservations with their pack trials. |
| `prop_bridge.py` + `mffu_sim.py` | Whole-tick generic execution under firm caps, with v3 news entry and flatten limits on both funded tapes. | Phase 2 requires one MNQ arm to beat both baselines. Phase 3 requires standalone MES or MGC against no trade with date-aligned MNQ diagnostics. |
| `account.DirectAccountConfig` + `optimizer.run_generic_study` | Direct brokerage capital only; **silently skips any event with `stop_ticks == 0`**. | Never quote prop-firm payouts from `DirectAccountConfig`; ensure every scored event has `stop_ticks > 0`. |
| `studies.py` (`q1`, `q2`, `q3`, `all`, `gate-d`) | Appends directly to committed `packs/mnq_fast50k/ledger/trials.jsonl` and overwrites tracked receipts under `packs/mnq_fast50k/reports/`. `design(B)` includes `friction_version = 4` (unshifted-anchor stops and fixed strategy targets with shifted-entry dynamic evaluation pass-line / daily-cap ceilings clamped by any unshifted strategy native target, fill-anchored real slippage, plus diagnostic `measured_1`/`measured_6` in Q1/Q2 and 4 measured rungs in Q3; `stats.STRESSES` unchanged), and `generate_decision_report()` rejects legacy, stale-version, mixed-`B`, or incomplete receipts before writing output. | Never rerun `q1|q2|q3|all` casually. For `studies.py` Gate D dry runs or refreshes, pass a persistent path under `$HARNESS_STATE` (e.g., `--out "$HARNESS_STATE/reports/gate_d_refresh.json"`, not `/tmp` which `sandbox.sh` mounts ephemeral) so tracked receipts stay untouched while results persist (`scripts/verify_gate_a.py` has no `--out` flag and always overwrites its tracked receipt, so check `git diff` / restore after local verification). Any Q1–Q3 checkpoint refresh requires a separately authorized off-hours research branch. |
| `tbbo.py` and `studies.run_deployment_cost_rescore` | Historical `execution_physics.v1` and raw diagnostics have no deployment authority. Only the fixed `--deployment-validation` sweep can use a fresh mode-specific `execution_physics.v2` snapshot and matching private receipts. | Follow [deployment cost validation](../../../research-harness/PLAYBOOK.md#deployment-cost-validation). Keep `inputs/execution_physics*.json` and `deployment/` out of development and private examinations. Keep the independent archive check in the lead exam. |

## 4. Operational deltas over `PLAYBOOK.md` §3 (Phases 0–5)

Follow `PLAYBOOK.md` §3 for the full Phase 0–5 checklist; enforce these non-obvious operational deltas:
- **Phase 0–1 (Pack & Causality):** Use `packs/<pack>/` (template: `packs/example_orb/strategy.py`, `PYTHONPATH=src:.`). Test `assert_causal_strategy` across `>= 5` probes PLUS a truncated-future `NaN` probe PLUS a deliberately peeking negative test PLUS the six hand-worked trades. Keep `exit_m <= session_end` strictly intraday.
- **Phase 2 (Gates A–D):** Missing evidence is NEVER `PASS` (record `FAIL`, `BLOCKED_…`, or `UNCALIBRATED`). Gate A requires unmodified production source SHA-256 + `0` field diffs + failing negative test. Gate B runs host-only on `a7-max` DEMO (`scripts/gate_b_a7max.sh --mode=v48-v9` verifies ONLY the pinned `v48`/`v9` incumbents; new candidates require candidate-specific Gate B drivers and proof). Gate C verifies DST, early closes, incomplete-session drops, and cross-feed robustness. Gate D subtracts same-timestamp burst volume in `harness.tbbo.query_causal_quote`, marks depth-exceeding orders `unmodelable_without_MBP10`, and keeps Track 1 and Track 2 separate.
- **Phase 3–4 (Manual Statistical Checks):** Commit code first and embed `git_sha` in `study_id` and `dataset_sha256` in `dataset_id`. Use `<= 2` monotonic parameters (`<= 4` actable arms) so `adjacent_grid_check` stays valid. Require **`B >= max(1000, ceil(10 * s * (s + 1)))`** (since `B = 1000` hits an impossibility cliff at `s = 10` where `1/1001 > 0.10/110`), compare unrounded `p_adj <= alpha_s = 0.10 / (s * (s + 1))`, check `target_first` ambiguous-bar decision flips (`INSUFFICIENT_EVIDENCE`), verify both `N_years` (authoritative, via `studies.historical_evidence` / `stats.non_overlapping_cohorts`) and `N_eff`, and for incumbent comparisons require the **same challenger arm** to return `CHANGE` against both `"no_trade"` and the incumbent baseline.
- **Phase 5 (Holdout & Handoff):** Phases 2–3 have no holdout access. For Phase 1 only, after `CHANGE` + candidate-specific **Gates A, B, and C** `PASS` receipts + frozen commit + written owner approval (`registry.unlock_holdout`), open holdout **once** via direct `TrialLedger.preregister` / `complete` calls, then write `HANDOFF_TO_LIVE_OPS.md` so the live-ops delivery cycle can run independent two-model-family review, clean CI, and staged forward rollout under `AGENTS.md` standing deployment authority (`2026-12-24`). Research sandboxes (`sandbox.sh`) retain zero deployment authority.

## 5. Standard verification commands

```bash
# Parallel harness unit suite inside sandbox (from research-harness/)
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src:tests bash -c \
  'for t in tests/test_*.py; do basename "$t" .py; done | xargs -P 4 -n 1 python3 -B -m unittest'

# Verify trial ledger hash chain AND confirm 0 open/uncompleted trials
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B -c '
import json, sys
from pathlib import Path
from harness.stats import TrialLedger
p = Path(sys.argv[1])
print("chain:", TrialLedger(path=p).verify_chain())
recs = [json.loads(line) for line in p.read_text().splitlines() if line.strip()]
opened = {r["trial_id"] for r in recs if r.get("status") == "PRE_REGISTERED"}
closed = {r["trial_id"] for r in recs if r.get("status") in ("COMPLETED", "FAILED")}
open_ids = sorted(opened - closed)
print("open_trials:", len(open_ids), open_ids)
assert not open_ids, f"Unclosed trials: {open_ids}"
' packs/mnq_fast50k/ledger/trials.jsonl
```

For historical Gate D inspection, pass a unique `--out` path under `$HARNESS_STATE/reports/`. Never use the archived receipt for scaling. Daily publication after reporting queues the separate registered replay. Only measured tiers needed by the actual simultaneous account quantities may pass. No missing tier, quantity above 40 or unsuccessful decision permits scaling.
