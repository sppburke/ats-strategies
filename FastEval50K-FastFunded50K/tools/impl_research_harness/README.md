# V1 Local MNQ Research & C# Parity Harness (`impl_research_harness`)

A lean, kernel-sandboxed local research and bit-exact verification harness for the `MNQ VORB + VBreak2` prop-firm suite (`FastEval50K v48` + `FastFunded50K v9` on LucidPro `$50K` DLL OFF and BoxcarPrime `$50K` DLL OFF).

> **Zero Production Deploy Authority:** This harness is strictly a local offline research and verification tool. It never touches the live trading server, live broker accounts, or the live telemetry SQLite database.

---

## 1. Quick Start & Prerequisites

### Working Directory
On the research workstation, the active isolated workspace with pre-extracted market-data caches (`data/*.parquet`) and vendored reference strategy binaries (`vendor/*.cs`, `vendor/refs/*.csv`) lives at:
```bash
WS=/mnt/data/ats-strategies-backtests/2026-12-22-research-harness
cd "$WS"
```
This repository folder (`FastEval50K-FastFunded50K/tools/impl_research_harness/`) mirrors all source code, scripts, firm specs, tests, documentation, verification receipts, the hash-chained trial ledger, and the finalized decision report without large `.parquet` or build caches.

### Runtime Requirements
- **Python 3.12** with `numpy`, `pandas`, `pyarrow`, `numba >= 0.65` (and `databento` in `/mnt/data/cme-futures-1s/.venv/bin/python` only if regenerating the one-time TBBO cache).
- **`.NET 8` SDK** at `$HOME/.dotnet-sdk` (offline Roslyn `csc.dll`, zero NuGet/network access) for Gate A and Gate B C# replay parity.
- **`bubblewrap` (`bwrap`)** + **`systemd-run --user`** for kernel-enforced isolation (`scripts/sandbox.sh`).
- **Optional (Gate B only):** SSH access to the local `a7-max` Windows NinjaTrader 8.1.9.1 test machine (simulated DEMO accounts only).

### Populate `vendor/` and `data/` on a Fresh Checkout
If setting up a fresh `$WS` outside the pre-populated research directory:
1. Copy `Stub.cs`, `FastPass50K_v3.cs`, `FastFunded50K_v5.cs`, `FastEval50K_v48.cs`, `FastFunded50K_v9.cs`, and `refs/{nt_chain_2,funded_chain_v11,funded_payouts_v11}.csv` from `FastEval50K-FastFunded50K/` into `$WS/vendor/` and verify:
   ```bash
   (cd "$WS/vendor" && sha256sum -c MANIFEST.sha256)
   ```
2. Pre-extract the `< 2026-08-01T00:00:00Z` unadjusted development bar slice into `$WS/data/mnq_unadj_dev_2019_20260731.parquet` (`data.py` enforces `max_ts < 2026-08-01Z` and `sandbox.sh` kernel-masks all post-July holdout files).
3. Copy a read-only snapshot of `drift_latest.json` into `$WS/inputs/drift_latest.json`.

---

## 2. Running Inside the Kernel Sandbox (`scripts/sandbox.sh`)

**Always** run compiles, tests, parity checks, and sweeps through `scripts/sandbox.sh`:

```bash
scripts/sandbox.sh --mode=<quick|build|sweep> [--allow-high-load] [--] <command...>
```

| Mode | Runtime Ceiling | Safety Gates | Use For |
|---|---|---|---|
| `--mode=quick` | `10s` | `< 18 GiB` disk cap, cgroup (`CPUQuota=400%`, `CPUWeight=10`, `MemoryHigh=6G`, `MemoryMax=8G`, `MemorySwapMax=0`), `--unshare-net`, `--unshare-pid`, `/dev/null` holdout masks | Fast checks, ledger chain verification |
| `--mode=build` | `120s` | Same cgroup, network, and quarantine isolation | Roslyn compiles, Gate A parity, unit test suites, TBBO extraction, report rendering |
| `--mode=sweep` | Exact seconds until next weekday `08:25 CT` | **Fail-closed** during weekday US trading/deploy hours (`08:25–17:05 CT` Mon–Fri, exit `43`) AND when 1-minute host load `> 16.0` (exit `44`). Pass `--allow-high-load` only with explicit operator authorization during off-hours. | Full Q1–Q3 `B=1000` fleet bootstrap sweeps |

### Run the Full Parallel Unit Test Suite (`127` tests)
```bash
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B -m unittest discover -s tests -v
```
Or run all 7 suites in parallel inside the single `CPUQuota=400%` scope (~40–50s wall-clock):
```bash
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B - <<'PY'
import concurrent.futures, subprocess, sys
suites = [
    "tests/test_data_signals.py", "tests/test_ledger1_parity.py",
    "tests/test_fleet_sim.py", "tests/test_stats.py", "tests/test_tbbo.py",
    "tests/test_gate_b_verify.py", "tests/test_studies.py",
]
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
    rcs = [r.returncode for r in ex.map(lambda s: subprocess.run([sys.executable, "-B", "-m", "unittest", s]), suites)]
sys.exit(int(any(rcs)))
PY
```

---

## 3. Running Verification Gates A–D

### Gate A & Gate C — Offline Unmodified C# ↔ Python Parity + Dual-Series Signal Integrity
Compiles unmodified vendored `FastPass50K v3`, `FastFunded50K v5`, `FastEval50K v48`, and `FastFunded50K v9` with `csharp/Driver.cs` via offline Roslyn (`-langversion:7.3 -warnaserror+ -deterministic+`), verifies `0` diffs across all `373,760` trade/payout fields against both golden reference CSVs and Python Ledger 1, tests negative incomplete funded settlement refusal, and emits Gate C dual-series & `SPD-031` cross-feed drift tables into `reports/gate_a_c_receipt.json`:
```bash
scripts/sandbox.sh --mode=build -- scripts/run_csharp_parity.sh --compile-only
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B scripts/verify_gate_a.py
```

### Gate B — Live Windows NinjaTrader 8.1.9.1 Parity on `a7-max` (Simulated DEMO Only)
Verifies pre/post-flight safety (`0` enabled real-time rows, `0` positions, `0` working orders, `0` live accounts, `sim_accounts >= 1`, `NinjaTrader.Custom.dll` unchanged during Gate B), runs fresh matched `BarDump` + `FastEval50K v48` + `FastFunded50K v9` in Windows NinjaTrader 8 Strategy Analyzer (`MNQ 12-26`, `05/05/2019..12/08/2026`), compares every trade, payout, exception marker, and bar-to-trade `[low, high]` linkage against Linux `Driver_V48` / `Driver_V9` on the exact same exported bars, and writes sanitized `reports/gate_b_manifest.json`:
```bash
scripts/gate_b_a7max.sh --mode=v48-v9
# Re-verify locally without re-running NT8 Analyzer exports:
scripts/gate_b_a7max.sh --mode=v48-v9 --reuse-export
```
*Note:* Live NinjaTrader 8.1.9.1 Strategy Analyzer with `to="12/08/2026"` stops at `15:59:00 CT` (`m=1379`), omitting `16:00:00 CT` (`m=1380`). Both live NT8 and Linux `Driver_V9` identically emit `funded range FAILED, final settlement withheld` on that BarDump series while matching `0` diffs across all `3,110` trades (`43,540` fields), `44` payouts (`$108,156.00`), and `4` exception markers; Gate A on full `MNQ_m1.parquet` (containing `16:00:00`) proves `funded range COMPLETE` with the identical trades and payouts.

### Gate D — Causal Nanosecond TBBO Cache & Live Slippage Calibration
Streams Jan–May 2026 Databento CME TBBO into `data/mnq_tbbo_windows_202601_05.parquet` (one-time) or re-scores the cached windows, `SPD-032`/`SPD-011` fixtures, latency bands, and live `inputs/drift_latest.json` fill count (`UNCALIBRATED` until `N >= 30` distinct verified `v48` live fills):
```bash
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B -m harness.studies gate-d
```

---

## 4. Running Pre-Registered Studies (Q1–Q3) & Generating Reports

Every study automatically pre-registers trials into hash-chained `ledger/trials.jsonl` before running, records outcomes on completion, enforces `< 2026-08-01T00:00:00Z` holdout quarantine, and checkpoints JSON results under `reports/`.

```bash
# Run all three studies (Q1, Q2, Q3) + Gate D + V1_DECISION_REPORT.md (B=1000 paired block bootstrap):
scripts/sandbox.sh --mode=sweep -- env PYTHONPATH=src python3 -B -m harness.studies all --B 1000

# Or run individual stages:
scripts/sandbox.sh --mode=sweep -- env PYTHONPATH=src python3 -B -m harness.studies q1 --B 1000
scripts/sandbox.sh --mode=sweep -- env PYTHONPATH=src python3 -B -m harness.studies q2 --B 1000
scripts/sandbox.sh --mode=sweep -- env PYTHONPATH=src python3 -B -m harness.studies q3 --B 1000
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B -m harness.studies report
```

### Verify the Append-Only Trial Ledger Hash Chain
```bash
scripts/sandbox.sh --mode=quick -- env PYTHONPATH=src python3 -B -c \
  "from harness.stats import TrialLedger; print(TrialLedger('ledger/trials.jsonl').verify_chain())"
```

### Adding New Firm Rules or Policy Experiments
- **Firm specs:** Add or edit dated JSON profiles under `configs/firms/` (see `lucidpro_50k_dll_off.json` and `boxcarprime_50k.json` for schema: eval fee, drawdown, floor lock, buffer, consistency, payout caps, split, payout limit, settlement lag, downtime, inactivity).
- **Custom policy / friction tests:** Import `harness.fleet_sim` (`run_fleet`, `FleetConfig`, `PayoutPolicy`, `ExecutionFriction`) and `harness.stats` (`paired_block_bootstrap`, `romano_wolf_stepdown`, `TrialLedger`). Always pre-register every hypothesis in `ledger/trials.jsonl` before execution and keep post-July 2026 holdout bars masked until formal out-of-sample lock.

---

## 5. V1 Results Summary (`reports/V1_DECISION_REPORT.md`)

- **Gates:** **Gate A `PASS`** (`0` diffs / `373,760` fields), **Gate B `PASS`** (`10/10` live NT8.1.9.1 checks, `0` diffs on `v48` & `v9`), **Gate C `PASS`**, **Gate D `PASS (Cache & Fixtures)` / `UNCALIBRATED` (`0 / 30` live `v48` fills)**.
- **Trial Ledger:** `36,380` prior + `51` new = **`36,431` total trials**, `0` open (`head = 6f3ea970185c038144f059490c5b42a6d6c913268fc51e5adc41041bf8fe3c01`).
- **Q1 (Payout & Reserve Policy):** **`INSUFFICIENT_EVIDENCE`** — keep baseline `fixed_2000_r500`. Lead `fixed_0_r2000` shows `+$2,159 / +$2,398` point gain across 10 slots and stays positive in all friction worlds, but paired 90% CIs cross `$0` (`[-$1,118, +$6,896]` / `[-$1,629, +$8,985]`, Romano-Wolf `p = 0.579 / 0.604`).
- **Q2 (Stuck Funded Account Trap):** **`KEEP`** — keep `v9` (`0.20/fixed_$400`) unmodified. `99.7%` (2020–2023) and `92.3%` (2024–2026) of blocked accounts already recover; best relaxation (`0.25/fixed_$400`) adds `+$22 / +$110` (upper 90% CI `+$812 < $2,500` threshold), and raising retirement to `$750` or `5× VORB risk` loses `-$341` to `-$712/yr` and increases ruin.
- **Q3 (Execution Cost Sensitivity):** **`INSUFFICIENT_EVIDENCE` (`UNCALIBRATED` `0/30`)** — 10-slot combined cash halves at `3.0 / 4.0` ticks/RT and breaks even at `8.2 / 11.3` ticks/RT on `unadj_dev` (`10.6 / 12.5` on `nt_backadj`). Under causal half-edge, `$1.00/RT` stays positive (`+$234 / +$145`) while `$1.50–$2.00/RT` turns negative; `98–100%` of `20–40`-micro orders exceed top-of-book depth (`unmodelable_without_MBP10`).

---

## 6. Directory Layout

```text
impl_research_harness/
├── README.md                       # This usage & operator guide
├── SPEC.md / PLAN.md / DISCOVERY.md # Frozen v2.1 specification, plan & ground-truth discovery
├── HANDOFF_TO_LIVE_OPS.md          # Final proposal-only handoff with 54 verified SHA-256 hashes
├── configs/firms/                  # LucidPro $50K DLL OFF & BoxcarPrime $50K JSON specs
├── csharp/Driver.cs                # Offline Roslyn real-bar replay adapter (V3/V5/V45/V48/V9)
├── scripts/
│   ├── sandbox.sh                  # Kernel cgroup + bwrap + quarantine mask wrapper
│   ├── run_csharp_parity.sh        # Offline Roslyn compiler & Gate A runner
│   ├── verify_gate_a.py            # Gate A & Gate C verifier (0 diffs + SPD-031)
│   ├── gate_b_a7max.sh             # Live Windows NT8.1.9.1 Gate B verifier (non-mutating & v48-v9)
│   └── a7tools/{get,job,put,run}.sh # Workspace-local a7-max SSH/SFTP helpers
├── src/harness/
│   ├── data.py                     # CME half-day table, +60s UTC normalization, holdout guard, bars.bin
│   ├── signals.py                  # Causal Numba VORB + VBreak2 + yardstick (zero look-ahead)
│   ├── sim_core.py                 # Ledger 1 bit-exact C# parity + dual-book execution engine
│   ├── fleet_sim.py                # Ledger 2/3 synchronized multi-firm fleet + 39% tax + solvency
│   ├── stats.py                    # Paired block bootstrap, Romano-Wolf max-t, causal half-edge, ledger
│   ├── tbbo.py                     # Causal nanosecond TBBO burst depletion, SPD-032/011, drift reader
│   ├── gate_b_verify.py            # Fail-closed meta/output/bar-linkage/CSV/manifest verifier
│   └── studies.py                  # Pre-registered Q1/Q2/Q3 runner + V1_DECISION_REPORT.md generator
├── tests/                          # 7 parallel unittest suites (127 tests)
├── ledger/trials.jsonl             # Hash-chained append-only trial ledger (36,431 total trials)
├── vendor/MANIFEST.sha256          # SHA-256 pins for unmodified vendored C# strategies & refs
└── reports/                        # V1_DECISION_REPORT.md, Gate A–D receipts, sweep_status.json
```
