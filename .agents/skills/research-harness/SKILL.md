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
| `build` | `120s` | Same per-invocation caps | Unit tests, slice extraction, Gate A/C/D checks |
| `sweep` | Up to `12h` (ends 30s before next weekday `08:25 CT`) | Same caps + blocks Mon–Fri `08:25–17:05 CT` inclusive or `< 90s` before `08:25 CT` (exit `43`) and `load1 > 16.0` (exit `44`) | Real-bar studies and bootstrap sweeps |

- **Important isolation truths (verified in `scripts/sandbox.sh`):**
  - `sandbox.sh` uses a **read-only-root (`--ro-bind / /`) blocklist**, NOT a strict allowlist, and mounts both the checkout and `$HARNESS_STATE` read-write.
  - Each `sandbox.sh` call spawns its own `CPUQuota=400%` / `MemoryMax=8G` systemd user scope — **limits are NOT shared across concurrent processes.** Serialize heavy sweeps and C# parity builds until a shared admission queue lands.
  - **Exit codes:** `2` = bad args, `42` = `$HARNESS_STATE` > `18 GiB` (startup check), `43` = weekday trading window (`08:25–17:05 CT` inclusive or `< 90s` before `08:25 CT`), `44` = host 1-min load > `16.0` (startup check), `143` = `SIGTERM` on `RuntimeMaxSec`. Never bypass `42` or `43`. Pass `--allow-high-load` ONLY outside weekday trading hours (`17:05–08:25 CT` and weekends) under standing owner authorization (`2026-12-22`), serialized one sweep at a time.
- **Exact host-only exceptions (outside `sandbox.sh`):**
  1. `git` commits, branches, and merges (strategy packs live on `research/<pack>` and merge to `main` via `--merge`, NEVER `--squash`, so ledger commit hashes stay valid).
  2. Explicitly owner-authorized **Gate B on `a7-max` DEMO ONLY:** for the pinned `v48`/`v9` incumbents, run `scripts/gate_b_a7max.sh --mode=v48-v9` (NEVER bare default `--mode=non-mutating`, which overwrites `packs/mnq_fast50k/reports/gate_b_manifest.json` with `BLOCKED_AWAITING_NT8_EXPORT`). Requires pre-compiled `Driver_V48.dll` and `Driver_V9.dll` in `$HARNESS_STATE/.build/csharp/`; exits `3` inside `a7-max` protected schedule windows; fails closed unless `0` enabled strategy rows of ANY kind, `>= 1` simulation account, `0` live/plain-numeric accounts, `0` open positions, `0` working orders, unchanged `NinjaTrader.Custom.dll` SHA-256, and `0` trade/payout diffs. New strategy candidates are NOT tested by `--mode=v48-v9` and require their own candidate-specific Gate B driver and verification on `a7-max` DEMO.
- **`HARNESS_STATE` resolution order:** (1) explicit `$HARNESS_STATE` env var → (2) `/mnt/data/ats-strategies-backtests/2026-12-22-research-harness` when `research-harness/data/` does not exist → (3) `research-harness/` itself. **Never create `research-harness/data/` inside git**, and **never execute stale code copies inside `$HARNESS_STATE`**.

## 2. Data, holdout quarantine, and retrospective honesty

- **Research cutoff:** `data.RESEARCH = ('2026-07-31', '2026-08-01T00:00:00Z')`. `load_instrument_bars` refuses any session after `2026-07-31`.
- **Quarantine masking discipline:** Prefix EVERY `sandbox.sh` command with `HARNESS_QUARANTINE_FILES` listing exact regular-file paths separated by `:` (no globs, no directories) and verify `test -c <file>` using that **exact same** `HARNESS_QUARANTINE_FILES` prefix. Note that `sandbox.sh --mode=sweep` exempts `MNQ_m1.parquet` (so mask it explicitly for novel MNQ sleeves!) and mounts `$HARNESS_STATE` RW (including `$HARNESS_STATE/.build/gate_{a,b}/` and `$HARNESS_STATE/inputs/drift_latest.json` — do not read live PnL or post-cutoff artifacts from `$HARNESS_STATE`).
- **Timestamps, whole ticks, and back-adjusted bars:** Use `timestamp_mode="open"` for bar-start feeds (Databento) and `timestamp_mode="close"` for bar-end platforms (NinjaTrader). Convert prices to exact whole ticks (`require_on_tick=True` for unadjusted futures). **Always set `relative_half_edge=False` for any back-adjusted generic run** (`price_adjustment="back_adjusted"` distorts MNQ prices by `283.75–3,778.00` points).
- **Retrospective snooping truth (`>= 113,231` prior MNQ trials):** Prior MNQ studies (`2019–2026-12-08`) already ran `76,800` VORB/VBreak2 inner-rule variants + `36,288` account-setting trials + `92` + `51` V1 trials (`>= 113,231` total). Seed incumbent descendants honestly with these prior counts and label historical passes `PROVISIONAL_RETROSPECTIVE`.

## 3. Verified codebase boundaries and traps (`src/harness/`)

| Component | Verified behavior / trap | Required operational rule |
|---|---|---|
| `stats.TrialLedger(path=...)` vs `optimizer.run_generic_study(ledger_path=...)` | Different parameter names (`path` vs `ledger_path`). `TrialLedger()` defaults to MNQ's ledger + `PRIOR_TRIALS`, whereas `run_generic_study` requires `ledger_path`, takes no `prior_trials` argument, and initializes a new ledger with `{}` (`optimizer.py:238–239`). `verify_chain()` verifies hash links only and does **NOT** flag open/uncompleted trials. | Always pass an explicit pack ledger path. For MNQ incumbent descendants using `run_generic_study`, pre-seed the ledger explicitly via `TrialLedger(path=...).seed_prior_trials(prior_trials={...})` (`>= 113,231` breakdown) BEFORE calling `run_generic_study`. Always verify `0` open trials separately (§5); recover crashed trials via `ledger.complete(tid, {}, "FAILED", status="FAILED")`. |
| `fleet_sim.py` (`load_firm_spec`, `FleetPolicy`, `simulate_fleet_batch`) | Exact LucidPro `$50K` lifecycle for `MNQ` `VORB + VBreak2`, currently hardcoded to `sim_core.py`/`signals.py` entry/exit/VBreak2-bracket format. Boxcar fee/re-entry flags and 21-session inactivity approximation are provisional (`configs/firms/boxcar_50k.json`). | Do not quote LucidPro payouts for non-VORB/VBreak2 sleeves until a reviewed `dev-cycle` bridges generic events into `fleet_sim.py`. |
| `account.DirectAccountConfig` + `optimizer.run_generic_study` | Direct brokerage capital only; **silently skips any event with `stop_ticks == 0`**. | Never quote prop-firm payouts from `DirectAccountConfig`; ensure every scored event has `stop_ticks > 0`. |
| `studies.py` (`q1`, `q2`, `q3`, `all`, `gate-d`) | Appends directly to committed `packs/mnq_fast50k/ledger/trials.jsonl` and overwrites tracked receipts under `packs/mnq_fast50k/reports/`. | Never rerun `q1|q2|q3|all` casually. For Gate A/C/D dry runs, judge by exit code and pass `--out <tmp>` (or inspect `git diff` on tracked receipts) before committing. |
| `tbbo.py` / `drift_latest.json` | `read_live_calibration` keys by `alias` and requires `build == "v48"` (`tbbo.py:455`), while `drift_audit.py` parses `build` internally without yet emitting it into `drift_latest.json`. | Keep Gate D `UNCALIBRATED` until `drift_audit.py` emits `build` and `>= 30` distinct verified `v48` fills accumulate via the outcome-stripped schema. |

## 4. Operational deltas over `PLAYBOOK.md` §3 (Phases 0–5)

Follow `PLAYBOOK.md` §3 for the full Phase 0–5 checklist; enforce these non-obvious operational deltas:
- **Phase 0–1 (Pack & Causality):** Use `packs/<pack>/` (template: `packs/example_orb/strategy.py`, `PYTHONPATH=src:.`). Test `assert_causal_strategy` across `>= 5` probes PLUS a truncated-future `NaN` probe PLUS a deliberately peeking negative test PLUS the six hand-worked trades. Keep `exit_m <= session_end` strictly intraday.
- **Phase 2 (Gates A–D):** Missing evidence is NEVER `PASS` (record `FAIL`, `BLOCKED_…`, or `UNCALIBRATED`). Gate A requires unmodified production source SHA-256 + `0` field diffs + failing negative test. Gate B runs host-only on `a7-max` DEMO (`scripts/gate_b_a7max.sh --mode=v48-v9` verifies ONLY the pinned `v48`/`v9` incumbents; new candidates require candidate-specific Gate B drivers and proof). Gate C verifies DST, early closes, incomplete-session drops, and cross-feed robustness. Gate D subtracts same-timestamp burst volume in `harness.tbbo.query_causal_quote`, marks depth-exceeding orders `unmodelable_without_MBP10`, and keeps Track 1 and Track 2 separate.
- **Phase 3–4 (Manual Statistical Checks):** Commit code first and embed `git_sha` in `study_id` and `dataset_sha256` in `dataset_id`. Use `<= 2` monotonic parameters (`<= 4` actable arms) so `adjacent_grid_check` stays valid. Require **`B >= max(1000, ceil(10 * s * (s + 1)))`** (since `B = 1000` hits an impossibility cliff at `s = 10` where `1/1001 > 0.10/110`), compare unrounded `p_adj <= alpha_s = 0.10 / (s * (s + 1))`, check `target_first` ambiguous-bar decision flips (`INSUFFICIENT_EVIDENCE`), verify both `N_years` (authoritative, via `studies.historical_evidence` / `stats.non_overlapping_cohorts`) and `N_eff`, and require the **same challenger arm** to return `CHANGE` against both `"no_trade"` and the incumbent baseline.
- **Phase 5 (Holdout & Handoff):** Only after `CHANGE` + Gate A `PASS` + frozen commit + written owner approval, open holdout **once** via direct `TrialLedger.preregister` / `complete` calls, then require independent multi-model review + Gate B `PASS` + staged forward rollout (`HANDOFF_TO_LIVE_OPS.md`).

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

*Note on Gate D calibration refreshes:* Do **not** invoke `python3 -B -m harness.studies gate-d` from research workers — it reads individual live trades from `$HARNESS_STATE/inputs/drift_latest.json` and overwrites the tracked receipt by default. Gate D live calibration refreshes are restricted to Slot 11 Forensic / Live Ops (or after outcome-stripped `execution_physics.json` lands), passing `--out /tmp/...` for any dry run.
