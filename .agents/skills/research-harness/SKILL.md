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
| `agent` (`--dev-train`) | `90m` (`1x`) / `45m` (`2–5x`) / `30m` (`6+x`) | Concurrency-scaled via `HARNESS_AGENT_CONCURRENCY` / `--concurrency N` (`8c/12G` at `1x`, `4c/8G` at `2–5x`, `2c/6G` at `6+x`; `nice 16`, `ionice 3`, `0` swap) + RO verified `dev_train/` + `dev_train/context/` + `packs/DEV_TRAIN_PRIORS.md` + `harness.research_lab` + academic DB + RW pack dir | Stage-1 `strategy-research` alpha discovery on real `<= 2023-12-31` slice |

- **Important isolation truths (verified in `scripts/sandbox.sh`):**
  - Default mode (without `--worker-pack`) uses a read-only-root (`--ro-bind / /`) blocklist. For isolated multi-worker runs, pass `--worker-pack <pack>` to enforce a **positive allowlist** (`--tmpfs /mnt/data`, `--tmpfs "$REAL_HOME"` concealing all host home credentials, `.claude.json*` persistent/temporary/backup/lock/late-created files, `~/.gemini`, and local telemetry/fleet roots while selectively RO-binding only verified runtime paths inside `$REAL_HOME` plus `PYTHONUSERBASE="$REAL_HOME/.local"`, `--tmpfs` over custom `INCOMING_CRED_ROOTS` including `CLAUDE_HOME`, `CLAUDE_DA_HOME`, `CLAUDE_DA3_HOME`, and `AGY_HOME` and `HIDE_DIRS` outside `$REAL_HOME`, `--tmpfs "$STATE/.build/workers"` with least-privilege cache-only binds for `$WORKER_BUILD/{tmp,dotnet,numba}`, RO harness code/configs/academic DB/`execution_physics.json` and phase registries — never `registry/private_exam/`). In `--mode=agent`, zero real-bar parquets are mounted by default; passing `--dev-train` (Phase 1 only) RO-binds **only** the verified physically separated `2019–2023` training slice (`$STATE/data/dev_train/`, verified by `datasets.verified_train_hashes()`, plus optional verified `$STATE/data/dev_train/context/` `<= 2023-12-31` context layers via `datasets.verified_context_hashes(dev_train=True)`, zero `2024–2026` exam bars, zero `2026` TBBO quotes, zero holdout files). Optional `HARNESS_AGENT_MIN_MEM_GIB` (via `run_phase1_worker.sh --min-mem-gib`) enforces measured memory/disk admission before launch, and optional `--agent-config-dir` / `--agent-home` expose staged credentials ONLY to the owning invocation; in `--mode=sweep`, approved pre-cutoff dev slices (plus optional verified `$STATE/data/context/` `<= 2026-07-31`) for the selected phase are mounted RO and `packs/<pack>/` is RO except `ledger/` and `reports/`.
  - `--mode=sweep` enforces `HARNESS_SWEEP_SLOTS=1` and acquires a crash-safe host-side `flock` admission slot **BEFORE** evaluating disk (`42`), memory (`46`), code drift (`45`), and host load (`44`), then supervises the running scope (`RuntimeMaxSec=43200`, preserving caller stdin via `<&0`) with automatic in-place `systemctl --user freeze`/`thaw` whenever free disk or `MemAvailable` drops below `HARNESS_MIN_DISK_FREE_GIB` (`10`) or `HARNESS_MIN_MEM_AVAIL_GIB` (`8`). Keep heavy C# parity builds serialized.
  - **Exit codes:** `2` = bad args or invalid headroom/slot config, `42` = `$HARNESS_STATE` > `18 GiB` or free disk `< HARNESS_MIN_DISK_FREE_GIB`, `44` = host 1-min load > `16.0` (manual runs without `--allow-high-load`), `45` = code drift while waiting for admission, `46` = host `MemAvailable` `< HARNESS_MIN_MEM_AVAIL_GIB` (or unreadable meminfo), `143` = `SIGTERM` on `RuntimeMaxSec` or termination. Never bypass `42`, `45`, or `46` (`--allow-high-load` skips ONLY `load1` and is authorized 24/7 under the owner's `2026-12-23` directive).
- **Exact host-only exceptions (outside `sandbox.sh`):**
  1. `git` commits, branches, and merges (strategy packs live on `research/<pack>` and merge to `main` via `--merge`, NEVER `--squash`, so ledger commit hashes stay valid).
  2. Explicitly owner-authorized **Gate B on `a7-max` DEMO ONLY:** for the pinned `v48`/`v9` incumbents, run `scripts/gate_b_a7max.sh --mode=v48-v9` (NEVER bare default `--mode=non-mutating`, which overwrites `packs/mnq_fast50k/reports/gate_b_manifest.json` with `BLOCKED_AWAITING_NT8_EXPORT`). Requires pre-compiled `Driver_V48.dll` and `Driver_V9.dll` in `$HARNESS_STATE/.build/csharp/`; exits `3` inside `a7-max` protected schedule windows; fails closed unless `0` enabled strategy rows of ANY kind, `>= 1` simulation account, `0` live/plain-numeric accounts, `0` open positions, `0` working orders, unchanged `NinjaTrader.Custom.dll` SHA-256, and `0` trade/payout diffs. New strategy candidates are NOT tested by `--mode=v48-v9` and require their own candidate-specific Gate B driver and verification on `a7-max` DEMO.
  3. **Private preregistered LucidPro `$50K` shadow forward-test tracker (`PYTHONPATH=src python3 -B -m harness.shadow_forward {register,evaluate,verify,status} --study-id <id>` from `research-harness/` on a clean committed checkout — `register` also requires `--start-date` and either `--candidate-policy-json` or `--reservation-file` + `--arm`):** read-only on canonical private `~/.local/state/ats_telemetry/{bars/MNQ_live_1m.parquet,drift_cumulative.json}`, writing locked SHA-256 hash-chained ledgers and sibling `.head.json` receipts strictly under `~/.local/state/ats_telemetry/shadow_forward/` (already kernel-masked from all `sandbox.sh` modes). Subsequent `evaluate`/`verify`/`status` runs require the registered clean commit, and exit `0` still requires checking for verified `PASSED` status (`HOLD`, `RUNNING`, and `INSUFFICIENT_EVIDENCE` also exit `0`). Carries zero trading, live-mutation, or deployment authority; research sandboxes never read its outputs.
- **`HARNESS_STATE` and canonical `/mnt/data/market-data/local/` hub:** `HARNESS_STATE` resolution order in `data.py` and `sandbox.sh` is (1) explicit `$HARNESS_STATE` env var → (2) `/mnt/data/ats-strategies-backtests/2026-12-22-research-harness` ONLY when that directory exists and `research-harness/data/` does not exist → (3) `research-harness/` itself (`run_phase1_worker.sh` independently prefers the existing external state directory when `$HARNESS_STATE` is unset). Set `HARNESS_STATE` explicitly on new machines. Source all raw market data from `/mnt/data/market-data/local/` (see `.agents/skills/market-data-hub/SKILL.md` and `configs/datasets.json`; exposed via `harness.data.MARKET_DATA_HUB` and `harness.tbbo`), stage checksummed cutoff-bounded slices into `$HARNESS_STATE/data/`, **never create `research-harness/data/` inside git**, and **never execute stale code copies inside `$HARNESS_STATE`**.

### Phase selection & mode visibility

Active research is locked exclusively to **Phase 1 LucidPro `$50K` (`DLL_OFF`) MNQ** (`2026-12-25`), launching new Stage-1 workers via `--phase phase1 --dev-train --runner multicodex --concurrency 2` (generic, unpinned `multicodex exec` running Codex Astra 6.3 Ultra via launcher defaults; `--concurrency 2` sets each worker's `45m` / `4c` / `8G` RAM / `4` Numba threads tier while the host scheduler enforces `<= 2` simultaneous agents; `--runner claude` / `--runner claude-da` remain supported in code when needed; zero new `agy-neon-xhigh` launches; Phase 2/3 flags remain dormant in code ready for future owner-directed switches). Keep Stage-1 discovery, lead-only private exams, and Stage-2 registered studies strictly separate (combining `--dev-train` or a non-auto `--runner` with `--study-script` exits `2`):

```bash
# Stage-1 alpha discovery (--dev-train: physically separated 2019-2023 MNQ + context only)
scripts/run_phase1_worker.sh --phase phase1 --slot 1 --dev-train --runner multicodex --concurrency 2 --min-mem-gib 10 --pack lucid_candidate

# Registered Stage-2 study (OMIT --dev-train and omit any non-auto --runner)
scripts/run_phase1_worker.sh --phase phase1 --slot 1 --pack lucid_candidate --min-mem-gib 10 \
  --study-script run_study.py --mechanism "$KEY" --params-json "$DESIGN"

PYTHONPATH=src python3 -B -m harness.registry --phase phase1 status
```

| Sandbox invocation | Market data visible | Registries & exam ledger |
|---|---|---|
| `--mode=agent --worker-pack <p>` (synthetic default) | Zero real-bar parquets (`--tmpfs /mnt/data`) | Phase registries RO; `registry/private_exam/` hidden |
| `--mode=agent --worker-pack <p> --dev-train` (Phase 1) | Checksummed `dev_train/` (`<= 2023-12-31` MNQ + optional `dev_train/context/` + `2010–2018` NQ); `research-harness/README.md` unmounted | Phase registries RO; `registry/private_exam/` hidden |
| `--mode=sweep --worker-pack <p> --phase <phase>` | Approved `<= 2026-07-31` dev slices (Phases 1–2: MNQ bars + manifest + quotes/boundaries; Phase 3: adds `data/phase3/` MES/MGC bars + manifest) | Phase registries RO; `registry/private_exam/` hidden unless `--private-exam` |
| `--mode=sweep --phase phase1 --private-exam` (lead only) | Approved `<= 2026-07-31` MNQ dev slices | `registry/private_exam/` writable for `EXAM_START`/`EXAM_COMPLETE` |
| General `quick` / `build` (no `--worker-pack`) | Existing `$HARNESS_STATE/data/` slices (no digest re-hash on mount); raw holdout/drift paths masked to `/dev/null`; `data/phase3/` hidden | Phase & existing private-exam registries RO |

For a registered Stage-2 study, generate `$DESIGN` with `harness.prop_bridge.build_prop_reservation_payload` when calling `prop_bridge.run_prop_study(primary_grid=None)` (matching `mechanism_key`), or `harness.lucid_bridge.build_policy_reservation_payload` for existing Phase-1 packs calling `lucid_bridge.run_phase1_lucid_study` (never mix the two formats). Verify actual file hashes before spending a study number. Established families spend across registries, with at least 113,231 prior trials.

Keep statistical verdicts separate from evidence coverage. Only `FULL_DUAL_FEED` can support an actionable `CHANGE`. MES has `PROVISIONAL_PARTIAL_CONFIRMATION` on common dates from 2025-05-21 through 2026-07-31. MGC has `PROVISIONAL_SINGLE_FEED`. Missing historical news (`PROVISIONAL_INCOMPLETE_NEWS`) and unverified transfers (`EXPLORATORY_TRANSFER`) also veto action. Report `KEEP` and `INSUFFICIENT_EVIDENCE` unchanged.

## 2. Data, holdout quarantine, and retrospective honesty

- **Research cutoff:** `data.RESEARCH = ('2026-07-31', '2026-08-01T00:00:00Z')`. `load_instrument_bars` refuses any session after `2026-07-31`.
- **Quarantine masking discipline:** Prefix EVERY `sandbox.sh` command with `HARNESS_QUARANTINE_FILES` listing exact regular-file paths separated by `:` (no globs, no directories) and verify `test -c <file>` using that **exact same** `HARNESS_QUARANTINE_FILES` prefix. General mode replaces matched files with `/dev/null`: `/mnt/data/market-data/.env*`, `/mnt/data/market-data/bundles/*/year=2026/*`, `/mnt/data/market-data/local/derived/mnq-context/holdout/*`, `/mnt/data/market-data/local/derived/qqq-orderflow-1m/*2026*`, `/mnt/data/market-data/local/thetadata-gdrive/*/*/*/year=2026/*`, `/mnt/data/market-data/local/futures/cme-1s/*/*2026-08-01*`, `/mnt/data/market-data/local/futures/cme-1s/*/*20261028*`, `/mnt/data/market-data/local/futures/databento/*20261028*`, `/mnt/data/market-data/local/futures/databento/*/*20261028*`, `/mnt/data/market-data/local/futures/databento/GLBX-20261029-SPNFT74EBM/*` (two explicit depths plus that named bundle), raw drift files (hidden altogether in `--worker-pack` mode), and (in `--mode=sweep`) NinjaTrader 1m bars under both `/mnt/data/market-data/local/futures/ninjatrader-1m/bars/` and legacy backtest folders — exempting `MNQ_m1.parquet` (so mask it explicitly for novel MNQ sleeves!). `--worker-pack` hides all of `/mnt/data` via `--tmpfs /mnt/data`.
- **Timestamps, whole ticks, and back-adjusted bars:** Use `timestamp_mode="open"` for bar-start feeds (Databento) and `timestamp_mode="close"` for bar-end platforms (NinjaTrader). Convert prices to exact whole ticks (`require_on_tick=True` for unadjusted futures). **Always set `relative_half_edge=False` for any back-adjusted generic run** (`price_adjustment="back_adjusted"` distorts MNQ prices by `283.75–3,778.00` points).
- **Retrospective snooping truth (`>= 113,231` prior MNQ trials):** Prior MNQ studies (`2019–2026-12-08`) already ran `76,800` VORB/VBreak2 inner-rule variants + `36,288` account-setting trials + `92` + `51` V1 trials (`>= 113,231` total). Seed incumbent descendants honestly with these prior counts and label historical passes `PROVISIONAL_RETROSPECTIVE`.

## 3. Verified codebase boundaries and traps (`src/harness/`)

| Component | Verified behavior / trap | Required operational rule |
|---|---|---|
| `stats.TrialLedger(path=...)` vs `optimizer.run_generic_study(ledger_path=...)` | Different parameter names (`path` vs `ledger_path`). `TrialLedger()` defaults to MNQ's ledger + `PRIOR_TRIALS`, whereas `run_generic_study` requires `ledger_path`, takes no `prior_trials` argument, and initializes a new ledger with `{}` (`optimizer.py`). `verify_chain()` verifies hash links only and does **NOT** flag open/uncompleted trials. | Always pass an explicit pack ledger path. For MNQ incumbent descendants using `run_generic_study`, pre-seed the ledger explicitly via `TrialLedger(path=...).seed_prior_trials(prior_trials={...})` (`>= 113,231` breakdown) BEFORE calling `run_generic_study`. Always verify `0` open trials separately (§5); recover crashed trials via `ledger.complete(tid, {}, "FAILED", status="FAILED")`. |
| `fleet_sim.py` + `lucid_bridge.py` | Single contractual 5-slot LucidPro `$50K` lifecycle engine (`dual_book_payout_check=True` in Phase-1 studies, matching `FastFunded50K.cs:6383-6390`). `lucid_bridge.run_phase1_lucid_study` adapts standalone generic or composite (`incumbent + generic`) tapes enforcing `stop_ticks >= 1` and `0 < exit_m <= min(1365, session_end)`. For generic sleeves, a missing (`NaN`) bar at `exit_m < hard_cap` (`min(session_end, max_exit_m, news_flatten_m)`) rolls causally forward to the first finite bar in `(exit_m, hard_cap]` (matching `optimizer.py`, checking stops/targets first and flattening on bar close minus timed slippage, updating `busy = xb`); missing bars at `hard_cap` or across `[exit_m, hard_cap]` still fail closed with `ValueError("Missing exit bar...")`. Diagnostic `measured_1` archive per-leg slippage reuses `studies.MEASURED_1` by sleeve name (generic sleeves use VBreak2 as a documented intraday proxy; never added to `MANDATORY_STRESSES`). Boxcar fee/re-entry flags and 21-session inactivity approximation remain provisional. | Use `lucid_bridge.run_phase1_lucid_study` for all Phase-1 LucidPro `$50K` studies; keep unmodified `v9` reserve `[2000]*5` as incumbent baseline and flag payout-5 drain separately. |
| `registry.py` (`Phase1Registry`) | Host-owned phase ledgers share one admission lock and family spending. | Select `--phase phase1`, `--phase phase2` or `--phase phase3` on the registry, sandbox and launcher. Reconcile abandoned reservations with their pack trials. |
| `prop_bridge.py` + `mffu_sim.py` | Whole-tick generic execution under firm caps, with v3 news entry and flatten limits on both funded tapes. | Phase 2 requires one MNQ arm to beat both baselines. Phase 3 requires standalone MES or MGC against no trade with date-aligned MNQ diagnostics. |
| `account.DirectAccountConfig` + `optimizer.run_generic_study` | Direct brokerage capital only; **silently skips any event with `stop_ticks == 0`**. | Never quote prop-firm payouts from `DirectAccountConfig`; ensure every scored event has `stop_ticks > 0`. |
| `studies.py` (`q1`, `q2`, `q3`, `all`, `gate-d`) | Appends directly to committed `packs/mnq_fast50k/ledger/trials.jsonl` and overwrites tracked receipts under `packs/mnq_fast50k/reports/`. `design(B)` includes `friction_version = 4` (unshifted-anchor stops and fixed strategy targets with shifted-entry dynamic evaluation pass-line / daily-cap ceilings clamped by any unshifted strategy native target, fill-anchored real slippage, plus diagnostic `measured_1`/`measured_6` in Q1/Q2 and 4 measured rungs in Q3; `stats.STRESSES` unchanged), and `generate_decision_report()` rejects legacy, stale-version, mixed-`B`, or incomplete receipts before writing output. | Never rerun `q1|q2|q3|all` casually. For `studies.py` Gate D dry runs or refreshes, pass a persistent path under `$HARNESS_STATE` (e.g., `--out "$HARNESS_STATE/reports/gate_d_refresh.json"`, not `/tmp` which `sandbox.sh` mounts ephemeral) so tracked receipts stay untouched while results persist (`scripts/verify_gate_a.py` has no `--out` flag and always overwrites its tracked receipt, so check `git diff` / restore after local verification). Any Q1–Q3 checkpoint refresh requires a separately authorized off-hours research branch. |
| `tbbo.py` / `execution_physics.v1` | `read_execution_physics()` reads closed-schema, outcome-blind `$HARNESS_STATE/inputs/execution_physics.json` (used by `run_q3_study`, `run_gate_d`, and `lucid_bridge`): pooled `entry`/`exit` legs only (rejecting `stop`/`target`/`timed`), fixed `30`-signal publication cadence, per-slot/per-size (`>= 10` finite contributors) complementary suppression, and clock-bounded (`<= 50.0 ms`) fill latency. `read_live_calibration()` remains a host/private diagnostic only. | Research workers read ONLY `execution_physics.json` (raw `drift_latest.json` and `drift_cumulative.json` are kernel-masked in both worker and general sandboxes). Keep calibration `UNCALIBRATED` below `30` distinct verified `v48+` signals and check slice sufficiency separately from global status. |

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

*Note on Gate D calibration refreshes:* `run_gate_d()` reads the outcome-blind `$HARNESS_STATE/inputs/execution_physics.json` file (never raw `drift_latest.json`), and still overwrites the tracked receipt by default unless a persistent non-tracked path such as `--out "$HARNESS_STATE/reports/gate_d_refresh.json"` is passed (avoid `/tmp`, which disappears when `sandbox.sh` exits). Publishing refreshed `execution_physics.json` snapshots from private drift audits remains restricted to Slot 11 Forensic / Live Ops at multiples of `30` distinct eligible signals per independent deployment mode.
