# V1 Local Research & C# Parity Harness — Handoff to Live Operations

> **AUTHORITY & HISTORICAL-RECORD NOTICE:** This document is the **historical V1 (`2026-12-22`) research and verification handoff** with **ZERO production deployment authority**. For current operational rules, 3-way data firewalls, active live builds, and standing deployment/calibration contracts, follow root `AGENTS.md`, `PROP_FIRM_STRATEGY_MAP.md`, and `.agents/skills/strategy-portfolio/SKILL.md` (which supersede earlier V1 operational wording in `SPEC.md`). Note also that V1's historical `fixed_2000_r500` baseline drained the reserve on Payout 5, whereas the current unmodified research incumbent (`lucid_bridge.lucid_phase1_policy()`) retains its `$2,000` reserve. No live production files, strategy binaries on the live trading server, or live telemetry databases were modified.

**Date:** 2026-12-22 (UTC finalized `2026-12-23T01:53Z`)  
**Workspace (Allowlist-Only Local Git Repo):** `/mnt/data/ats-strategies-backtests/2026-12-22-research-harness`  
**Tracking Issue:** `https://github.com/<owner-handle>/ats-strategies/issues/1`  
**Core Harness Footprint:** `3,967` lines across 9 Python modules (`src/harness/`), `253` lines (`csharp/Driver.cs`), `1,004` lines of shell/gate scripts, **`127 / 127` unit tests passing** in `49.52s` inside `CPUQuota=400%`.

---

## 1. Executive Verdicts (`reports/V1_DECISION_REPORT.md`)

All three pre-registered studies ran at `B = 1,000` paired circular block bootstrap resamples (`L ∈ {21, 63}`, warm-up excluded, `< 2026-08-01T00:00:00Z` holdout quarantined) under owner-approved off-hours `--allow-high-load` inside `scripts/sandbox.sh` (`CPUQuota=400%`, `CPUWeight=10`, `MemoryMax=8G`, `MemorySwapMax=0`, `nice -n 19`, `ionice -c 3`, `--unshare-net`, `--unshare-pid`).

| Study | 10-Slot Combined Verdict | 5-Slot Lucid / Boxcar | Lead Alternative | Point Gain (2020–2023 / 2024–2026) | Key Reason |
|---|---|---|---|---|---|
| **Q1 — Payout & Reserve Policy** (`$0` C# deploy, `δ_min = $1,000/yr` combined) | **`INSUFFICIENT_EVIDENCE`** | `INSUFFICIENT_EVIDENCE` / `INSUFFICIENT_EVIDENCE` | `fixed_0_r2000` *(baseline `fixed_2000_r500` stays)* | `+$2,159 / +$2,398` (`fixed_0_rmax`: `+$2,221 / +$2,522`, excluded as lead by slight `P(ruin)` uptick `0.075% → 0.100%` and `0.100% → 0.133%`) | Positive across every friction world and both series, with lower worst-5% outlay (`$2,580–$2,809` vs `$3,032–$3,039`), but paired 90% CIs cross `$0` (`[-$1,118, +$6,896]` and `[-$1,629, +$8,985]`, Romano-Wolf `p = 0.579 / 0.604`) due to regime variance (`2021: -$12,937`, `2024: -$4,014`). |
| **Q2 — Stuck Funded Account Trap** (`<= 2` DoF, `δ_min = $2,500/yr` combined) | **`KEEP`** | `KEEP` / `KEEP` | `0.25/fixed_$400` *(keep `v9` `0.20/fixed_$400`)* | `+$22 / +$110` | `99.7%` (2020–2023) and `92.3%` (2024–2026) of 20%-blocked accounts already recover. Best relaxation adds `+$22` (upper 90% CI `+$812 < $2,500`). Raising retirement to `$750` or `5× VORB risk` loses `-$341` to `-$712/yr` and raises ruin (`0.1% → 0.4–0.9%`). **Zero C# change warranted.** |
| **Q3 — Execution Cost & Calibration** | **`INSUFFICIENT_EVIDENCE`** | `INSUFFICIENT_EVIDENCE` / `INSUFFICIENT_EVIDENCE` | None *(live `UNCALIBRATED` `0/30`)* | Break-even: `8.2 / 11.3` ticks/RT (`unadj_dev`) | 10-slot combined cash halves at `3.0 / 4.0` ticks/RT and runs out at `8.2 / 11.3` ticks/RT (`unadj_dev`; `10.6 / 12.5` on `nt_backadj`). Under causal half-edge, `$1.00/RT` stays positive (`+$234 / +$145`) while `$1.50–$2.00/RT` turns negative. At `20–40` micros, `98–100%` of fills exceed L1 depth (`unmodelable_without_MBP10`). |

---

## 2. Gate A–D Verification Scorecard

| Gate | Status | Verified Evidence | Receipt |
|---|---|---|---|
| **Gate A** — Unmodified C# ↔ Python Bit-Exact Parity | **`PASS`** | **`0` diffs across `373,760` fields (12 comparisons):** `v3` (`3,853` trades / `53,942` fields), `v5` (`3,173` trades, `45` payouts `$110,612.00`, `4` markers), `v48` (`3,542` `nt_backadj` / `3,340` `unadj_dev`), `v9` (`3,110` trades + `44` payouts `$108,156.00` `nt_backadj` / `3,057` trades + `39` payouts `$92,714.00` `unadj_dev`). Negative incomplete funded settlement fails cleanly in both. | `reports/gate_a_c_receipt.json` |
| **Gate B** — Live Windows NT8.1.9.1 Strategy Analyzer (`a7-max`) | **`PASS`** | With explicit owner authorization, `FastEval50K v48` (`ded1f951...`) and `FastFunded50K v9` (`73b31987...`) were installed & compiled on `a7-max` (`NinjaTrader.Custom.dll` SHA-256 `654bc367...`, paper & forward capture charts restored & verified Live, `expected_dll_sha256.txt` backed up & updated, build snapshot verified). Pre/post-flight safety passed (`0` enabled real-time rows, `0` positions, `0` working orders, `0` live accounts, `sim_accounts = 1`, DLL unchanged during Gate B). On fresh matched `BarDump` (`2,670,436` bars, `MNQ 12-26`, `05/05/2019..12/08/2026`), **`10 / 10` checks PASS with `0` diffs**: `v48` (`3,542` trades / `49,588` fields / `0` bar-linkage mismatches), `v9` (`3,110` trades / `43,540` fields / `44` payouts `$108,156.00` / `4/4` exception markers / `0` bar-linkage mismatches). *Note on NT8 final-day bar cutoff:* live NT8.1.9.1 Analyzer with `to=12/08/2026` stops at `15:59:00` (`m=1379`, omitting `16:00:00`), so BOTH live NT8 and Linux `Driver_V9` identically emitted `FastFunded50K: funded range FAILED, final settlement withheld, requested 2026-12-08, ...`; Gate A on full `MNQ_m1.parquet` (containing `16:00:00`) proves `funded range COMPLETE` with the exact same `3,110` trades and `44` payouts. | `reports/gate_b_manifest.json` |
| **Gate C** — Dual-Series Signal Integrity & Causality | **`PASS`** | `< 2026-08-01T00:00:00Z` `unadj_dev` pre-extracted (`+60s` UTC shift, `1 <= m <= 1380`, 71-date CME half-day table, future-bar perturbation invariance). `1,714` shared sessions (`1,380/1,477` VORB, `1,173/1,182` VBreak2). Jan–May 2026 `SPD-031` cross-feed drift reproduced (`23` aligned open-gap disagreements > 1 tick: `10/50` `MNQH6`, `13/51` `MNQM6`; `3` VORB diffs including Jan 15 flip & Feb 2 `09:00 → 09:15 CT` shift). | `reports/gate_a_c_receipt.json` |
| **Gate D** — Causal Nanosecond TBBO Cache & Live Calibration | **`PASS (Cache & Fixtures)` / `UNCALIBRATED (0 / 30)`** | Streamed `105,564,204` records -> `data/mnq_tbbo_windows_202601_05.parquet` (`42 MB`, `2,771,683` rows, `714` windows). Feed delay: median `0.28 ms`, p95 `2.26 ms`, p99 `7.66 ms`; `0` mis-mapped 26-tick rungs across `672` quantiles. Reproduced `SPD-032` (`95/96`, `96/96`, `p95 = 13.25` ticks; 5-micro raw `31/23/11`, causal burst `16/16/4`, `20/40`-micro `0/87`) and `SPD-011` (`48/90` filled, `5.38×` 1m-bracket ratio vs `5.74×` published). Live telemetry (`inputs/drift_latest.json`): `0 / 30` distinct verified `v48` fills -> locked `UNCALIBRATED`. | `reports/gate_d_tbbo_receipt.json` |

---

## 3. Multi-Model Adversarial Review Audit Trail & Declined Findings

Independent read-only reviews ran across **Claude Opus 5.6 max**, **Codex Astra 6.3 Ultra**, and **Antigravity Gemini Neon XHigh** at every phase:

- **Phase 2 Plan Review (`4f1f0e8`):** 6 independent reviewers + main agent converged on `SPEC.md` v2.1 & `PLAN.md` v2.1.
- **Phase 4 Round 1 (M1–M3, `c5dd669`) & Round 2 (M4, `12349ae`):** All realistic blocking findings fixed (`gate_b_verify.py` slimmed `-75.5%` to `430` lines; bracket penetration, 4-attempt canary ceiling, Sync Law #3 retirement order, permanent ruin latch, `ts_recv` + feed delay + 1m-bracket `SPD-011`, exact VORB-entry-only `round_trip_ticks` and `26`-tick rung mapping, open-only trial reuse, Q3 full+half-edge fee registration, terminal balances, `$2.90` fee rung). Unanimous **`VERDICT: GO`** across all 3 models on `c5dd669..12349ae`.
- **Final Gate B & Decision-Report Audit:** Claude Opus 5.6 max (`VERDICT: GO`) and Antigravity Neon XHigh (`VERDICT: GO`) independently confirmed report arithmetic, 102 verdicts, 103 ledger hashes, and 11 Gate B artifacts; Codex Astra Ultra + Antigravity Neon XHigh caught two tight boundary refinements on the 15:59 final-bar parity check (restricting `nt8_trunc_final` strictly to `last_bar_m == 1379 and session_end == 1380` and enforcing the canonical settlement-withheld regex + exact date/exception match in `verify_output`), both applied and verified (`10/10` `test_gate_b_verify.py`, `127/127` full parallel suite).
- **Formally Declined Findings (T1 Evidence):**
  1. *`sim_core.py` eval `goal` using `room_cost`:* Declined — matches unmodified `vendor/FastEval50K_v48.cs:3208-3209`.
  2. *`21` trading sessions vs `30` calendar days inactivity:* Declined — circular block bootstrap wraps non-contiguously across years; `21` trading sessions (`30.4` calendar days) is the stationary equivalent.

---

## 4. Trial Ledger, Holdout Quarantine & Safety Attestations

1. **Trial Ledger (`ledger/trials.jsonl`):** `103` rows (`1` genesis + `51` `PRE_REGISTERED` + `51` `COMPLETED`, `0` open). Prior `36,380` + `51` closed = **`36,431` total trials**. Verified chain head: `6f3ea970185c038144f059490c5b42a6d6c913268fc51e5adc41041bf8fe3c01`.
2. **Holdout Quarantine (`< 2026-08-01T00:00:00Z`):** All 51 Q1–Q3 trials ran strictly on sessions `<= 2026-07-31`; raw mixed files, post-July holdout files, and disqualified `bars2/NQ_m1.parquet` stay kernel-masked to `/dev/null` by `scripts/sandbox.sh`.
3. **Host Resource & Isolation Compliance:** Total workspace disk usage `<= 20 GiB` (~`640 MB`). Every build, compile, parity replay, extraction, test, and study sweep ran inside `scripts/sandbox.sh` (`CPUQuota=400%`, `CPUWeight=10`, `MemoryHigh=6G`, `MemoryMax=8G`, `MemorySwapMax=0`, `nice -n 19`, `ionice -c 3`, `--unshare-net`, `--unshare-pid`). The default `load1 <= 16.0` cap remains fail-closed in `scripts/sandbox.sh`; the completed sweep used explicit owner-approved off-hours `--allow-high-load` (`reports/sweep_status.json`).
4. **Live Server & Privacy Hygiene:** Zero access to the live production server or live telemetry SQLite database. `a7-max` DEMO test box had zero enabled real-time rows, zero positions, zero orders, and zero live accounts before and after every step, with paper/forward charts restored Live and `expected_dll_sha256.txt` backed up (`expected_dll_sha256.before_v48_v9_1222.txt`) and updated to `654bc367...`. Automated privacy scan across all tracked non-vendor files reports **`0` real leaks**.

---

## 5. Remaining Ongoing Operator Task (Zero Production Downtime)

| # | Operator Action | Preconditions / Command | Prod Downtime | Resumable? |
|---|---|---|---|---|
| **1** | **Unlock Gate D Live Slippage Calibration (`N >= 30` distinct verified `v48+` fills per independent deployment mode)** | Once `>= 30` distinct verified `v48+` live fills accumulate **within a single independently verified deployment mode** (broker-simulated `broker_sim` fills and real-money `real_money` live fills MUST maintain separate 30-fill counts, single-mode input datasets tagged via `ingest.py --trading-mode` or `sources.tsv`, separate mode-specific `$HARNESS_STATE` roots, and private deployment-provenance receipts — never pool them; mixed-mode drift documents fail closed even on pending or unsettled rows, and `--trading-mode` excludes opposite-mode and unclassified rows without reusing stale cross-mode snapshots), publish the outcome-blind `execution_physics.v1` snapshot (pooled `entry`/`exit` legs, 30-signal cadence, slice sufficiency, clock-uncertainty-bounded `<= 50 ms` fill latency — **never copy raw `drift_latest.json` into research inputs**) via `drift_audit.py --days all --trading-mode broker_sim --write-physics "$HARNESS_STATE/inputs/execution_physics.json"` (or `--trading-mode real_money` for a real-money warehouse), create `"$HARNESS_STATE/reports"`, and re-run Gate D into a unique mode-and-timestamped path under `$HARNESS_STATE/reports/` (never `/tmp`, which `sandbox.sh` mounts ephemeral, and never reusing an existing filename because `studies.write_json` replaces the target path) with required quarantine masks:<br>`mkdir -p "$HARNESS_STATE/reports" && HARNESS_QUARANTINE_FILES=<post_cutoff_files> scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B -m harness.studies gate-d --out "$HARNESS_STATE/reports/gate_d_refresh_<mode>_$(date -u +%Y%m%dT%H%M%SZ).json"`<br>Inspect the persisted receipt and follow with a separately registered measured-cost rescore before any sizing promotion.<br>**Checkpoint compatibility note (`FRICTION_VERSION = 4`):** `generate_decision_report` now requires all three saved `q1`/`q2`/`q3` receipts to match the same complete `design(B)` (including `friction_version: 4`, unshifted-anchor stops and fixed strategy targets with shifted-entry dynamic evaluation ceilings clamped by unshifted native targets, plus fill-anchored real slippage) and contain all `measured_1`/`measured_6` scenario & Q3 rung rows. Historical archived V1 checkpoints (`49862ad8...`, `bbcb0864...`, `24aa0792...`, `friction_version` absent), archived V1 specs/reports (`SPEC.md:146-148`, `DISCOVERY.md:57`, `V1_DECISION_REPORT.md:110`), and earlier merged pack tests remain preserved as revision-specific version-3-or-earlier historical evidence and are refused by `harness.studies report` until a separately authorized off-hours research-branch refresh regenerates `q1`/`q2`/`q3` together with preregistered trials, verified `< 2026-08-01Z` dev slices, and complete prior-trial accounting. | `0` | Yes |

---

## 6. Full SHA-256 Artifact Manifest

### Core Harness, Configs, Scripts, Tests, Ledger & Reports
```text
c2310d9b7014046a953994161261070405f1beb63ec83801a601d4fdbe62dac9  configs/firms/boxcarprime_50k.json
f370ae68315b29b705eb629c5f184bf14bd5beca40c412391a9b09efa6b9aa00  configs/firms/lucidpro_50k_dll_off.json
2beefacd320db8e3052565095c5fba2b240ce14e29bbfea1781d955d572813ca  csharp/Driver.cs
7a680e34fe7225a6b408404e07dad47ea068a6c0da408bf08a41ff7e324e5f76  DISCOVERY.md
e1741a8eb58fafdd05638ea215df30d6155847893a02b9c732d4f4f0a3bfabc6  .gitignore
9f3b19f286004017ed88b4e08fffc31139dfe652bba77ca296a52e30dd0564d8  inputs/drift_latest.json
2e37f3f025c901a58403faac231f4a0b8f9e782a2ab9537baf937416867db5f4  ledger/trials.jsonl
a1df2b9364bf39ff4d98162b3378bbc597303faa48457487a8276245815f21dd  PLAN.md
9ba3bd71fc63af3ef3eb0c84c4e2cfc329335f873c860973bb9e90803a651c58  reports/gate_a_c_receipt.json
ade1fe0faf2fb07a446851f2158a287600d166ffd038fafa64ef505907fc749c  reports/gate_b_manifest.json
b3a0a2002123255f4a32ee08fd712ca07cefbac14f4dafdc8e0167daffa23f2d  reports/gate_d_tbbo_receipt.json
49862ad8de897813a0d4f8879cf9b15cce32864949956cf14107d5a20a552275  reports/q1_results.json
bbcb0864a6be18f845c7034a27a238a98aa91d4f74c90e03ee53bebb3f17bc17  reports/q2_results.json
24aa07927f875b8d844fd22de7fe0fcb052308da268f01fad929303790d4d6ec  reports/q3_results.json
0734500de3169e9b3a7d91a684a88fe8c6f66c21c8531aecab530d8a4f4560e0  reports/sweep_status.json
28f658c6a5717150def73df0b4c67ca4614a078e570beb304f3e08c220ce4bfd  reports/V1_DECISION_REPORT.md
c4e82b4cc95270b9ebb5ea8aae788d18526a174d5dfcfd5d0df2ed2e0c050a2e  RULES.md
1bbe257ccf89149a5b2bf269a11164b7bdc27ade5501068106a0d129fa78bb20  scripts/a7tools/get.sh
4a775a9505a8058ea47f0fa09f73d2b6d56d417471d2a45616db1bcc431da6ff  scripts/a7tools/job.sh
14b36e33d590873a135c438d6f7c8558eb878250959b2271194d0a3c13bf0c85  scripts/a7tools/put.sh
9fb244cc80197e89d0769677476ccc705ee8a7f2a01212a4907e1c148bc348fe  scripts/a7tools/run.sh
3782d1bcbef0a1090a7a495c15049803d43a3e247c8754ff483e29672a130748  scripts/gate_b_a7max.sh
8fbf1ce07409690985be4501ae89596db7dda299a4ad4ba6e36993118ad26634  scripts/run_csharp_parity.sh
127dd50b04e49e91aa3cb17a89ad340bcaba374d83dc36db5d7018e86271a097  scripts/sandbox.sh
883eb982bbd6ed5a3af19095075c5187806eae8c447ab75813c037fb721cccba  scripts/verify_gate_a.py
3a537e6393f38d97eebc6bf29f08527c7bdb0333e268aeb6fd7cb7f66b097391  SPEC.md
0f4499d12d39530f474e4e95c4c9f3226236253abe72b353436038ceb2d9e5ff  src/harness/data.py
d03457decf149d5b567ef2d95e2b799de259a8c561a58b089271c89e9ffbea74  src/harness/fleet_sim.py
9c2eed47d8e3ae58142d2a97385a795594db85443dbf772ec2229e119f1b243f  src/harness/gate_b_verify.py
6ee63d533dcbbfdbf8c6838fff6268c141a4506cf40fd8cf61e9eb802c025af9  src/harness/__init__.py
c6ecc68b5577c465632146f9d262add70178518d157c049d9e2d73df6f3d5405  src/harness/signals.py
e18d9524fd9571a1ceb59c5b54ddc9194f725cf1b14f94d17823039dc7cc3d94  src/harness/sim_core.py
446e7f38c96374e3b102145abaf4ae83b9cb95b1b9c0f50e548a91cf0dfb255d  src/harness/stats.py
b6a92a7528b79fc144eccc6e6efc1f78575321c91a3efc7b85d2cb46fdc44c24  src/harness/studies.py
b611f3fc64834444bf2d1b6802457fc9e8a3086dc6d454484f52ef991673ad59  src/harness/tbbo.py
64c1c35c0990f351f82fac7ba8492e3d18a51bf5bb9d472c5d25e6483739e75f  tests/test_data_signals.py
3a4a50e0f3508f5ddc43269bb80109e06c5e225b3c1461cbc0ea8f7391cf4fc8  tests/test_fleet_sim.py
84f9cc125323be02c6d019f8fbfb9de620c13b4cb03d2e34c3107bba86d40482  tests/test_gate_b_verify.py
628ba35000041ff78fc1ccac51cbdc77df0d5bef4ee081bc4d7505eb05f41781  tests/test_ledger1_parity.py
a530266fe32ba85cdd00645ca24f3d392a62782517486dba0f38eedc1f468912  tests/test_stats.py
c0cf146d469d0aaa662b1a7ca54262b0a013fd75a7346f02385799f166ef3f3a  tests/test_studies.py
fab27a9fda3403843542f541a103929ec10dc942a977dcd3c8c75ca51680fc99  tests/test_tbbo.py
```

### Vendored Unmodified Reference Files (`vendor/MANIFEST.sha256` — verified `OK`)
```text
de451e3b675e6786783ba2ac791ff7c253554e8481abbba5b5282471ec687f38  vendor/Stub.cs
bf773e27bde14f9aa1ee930cd97888e266a1804226d1c2800428ca245f46925b  vendor/FastPass50K_v3.cs
ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376  vendor/FastFunded50K_v5.cs
ded1f9519b9795c679b5c1f9176dcd513b31622b69ec0a0c01319e051942bd89  vendor/FastEval50K_v48.cs
73b31987e23ed6ad9ca891d40e271a368dd4f0b0fcd5bfa98a81b097bc3d29de  vendor/FastFunded50K_v9.cs
6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a  vendor/FastEval50K_v45_a7ref.cs
f3398fb41c67fe1b764ce226615fef2712efe0011ccd62088df230093580e222  vendor/refs/funded_chain_v11.csv
11386760ae893a80858884b8773e8fe202afdacae8810eb9e38ce562d087e112  vendor/refs/funded_payouts_v11.csv
4171f99f261183e5f8c88e76acc6e262cf25c27b9c3957ff97333f0470dd4f71  vendor/refs/nt_chain_2.csv
```

### Pre-Extracted Local Datasets (`data/`, Gitignored)
```text
c700d17c569dff59d58c0599d3cc9d37c386faa493e197957bdd8f0b31f5ce8b  data/mnq_unadj_dev_2019_20260731.parquet
7dca65d581f6ade5f911d965a63aaeb83c557da02d4de1d5f7470893bf998e5c  data/mnq_tbbo_windows_202601_05.parquet
66363bd20ae356ca423e76f73b9c27fe4e20f43dcba35d92caca705abaa30139  data/mnq_tbbo_boundaries_202601_05.parquet
```
