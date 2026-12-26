# Research harness

Local research, optimization and execution-parity checks for trading strategies, futures first and equities ready.

It answers one question: would this strategy, or this change to one, leave the owner with more money after fees, slippage, margin, payout rules and tax, and is the evidence strong enough to act on?

It never trades. Studies run in a sandbox without network access, and a study ends in a report, not a deployment.

**[PLAYBOOK.md](PLAYBOOK.md) is the method:** the rules, the instrument contract, the six phases with their gates, and the Phase 1 launch workflow. Read it before you run a study on real bars.

## Quick start

You need Linux with `systemd-run` and `bwrap`, and Python 3.12 with NumPy, Numba, pandas and PyArrow. Run everything from this folder.

**Run all the tests.** That's the 127 from the first production pack, plus the generic engine, account and optimizer tests. The files run in parallel:

```bash
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src:tests bash -c \
  'for t in tests/test_*.py; do basename "$t" .py; done | xargs -P 4 -n 1 python3 -B -m unittest'
```

**Run the example study.** An opening-range breakout goes through the whole pipeline on ES and then on SPY: causality check, trial ledger, six pricing runs, verdict and report. The bars are synthetic and the ledger is temporary:

```bash
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B tests/test_generic_optimizer.py -v \
  StudyTests.test_es_futures StudyTests.test_spy_equity
```

For the staged MES example, follow [Phase 0](PLAYBOOK.md#phase-0-hypothesis-profile-and-holdout) and [Phase 4](PLAYBOOK.md#phase-4-the-study) of the playbook. No equity bars are included, so bring your own for SPY.

**Verify a trial ledger.** This prints the head hash, or raises at the first broken row:

```bash
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B -c \
  'import sys; from harness.stats import TrialLedger; print(TrialLedger(sys.argv[1]).verify_chain())' \
  packs/mnq_fast50k/ledger/trials.jsonl
```

For the MNQ pack it prints `6f3ea970185c038144f059490c5b42a6d6c913268fc51e5adc41041bf8fe3c01`.

**Replay the first production pack.** This checks that the unmodified C# strategies and the Python engine make identical trades on the same bars:

```bash
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B scripts/verify_gate_a.py
```

It needs .NET SDK 8.0.428, the vendored C# sources and both MNQ bar files, none of which are in git. It also rewrites `packs/mnq_fast50k/reports/gate_a_c_receipt.json`.

Don't rerun `harness.studies q1`, `q2`, `q3` or `all` out of curiosity. Their saved results aren't in git, so a rerun adds new trials to the committed ledger. For an authorized `all` sweep, first run `harness.studies gate-d` in build mode with its default output. The sweep checks the receipt's schema, checksum, bar and quote digests, measured archive and execution physics before starting any study. Rebuild missing, legacy or stale receipts in build mode. Raw one-second quotes stay hidden during sweeps.

## How a study runs

```text
instrument profile + calendar ─┐
one-minute bars ───────────────┴─▶ data ─▶ session grid
session grid ─▶ your strategy.py ─▶ decisions
decisions ─▶ optimizer ─▶ fills in whole ticks, in six pricing runs
fills ─▶ account ─▶ after-tax dollars per year
dollars ─▶ stats ─▶ paired bootstrap, verdict, ledger, report
```

## Layout

```text
research-harness/
├── PLAYBOOK.md               the method, and the active Phase-1 worker launch workflow
├── configs/
│   ├── datasets.json         canonical /mnt/data/market-data/local/ hub manifest and 3-way split policy
│   ├── instruments/          MNQ, ES, SPY_EQUITY, MES, MGC: tick, point value, fees, slippage, margin
│   ├── calendars/            cme_equity_index, us_equities_nyse, cme_comex_metals: hours, holidays, early closes
│   └── firms/                LucidPro MNQ contract, boxcarprime_50k, myfundedfutures_50k
├── packs/
│   ├── DEV_TRAIN_PASS1_PRIORS.md   discovery evidence through 2021
│   ├── DEV_TRAIN_PRIORS.md   full development priors for frozen validation
│   ├── example_orb/          opening-range breakout, the template for a new strategy
│   └── mnq_fast50k/          first production pack: spec, C# driver, ledger, reports, handoff
├── src/harness/
│   ├── instruments.py        profiles, calendars, ticks, fees
│   ├── data.py               bar loaders, physically byte-bounded extract_instrument_dev, pre-cutoff dev slices, holdout refusal
│   ├── context.py            firewalled multi-layer context loader (macro/FOMC, vol term structure, dealer GEX, Treasury 1m, BBO 1m, QQQ signed OFI, 2010-2018 NQ)
│   ├── phase1_frontier.py    host claims, freezes, versioned attempts, allocation and private yield review
│   ├── pass1_components.py   reference occupancy, noise bands, prior stretch and regular-session masks
│   ├── research_lab.py       preregistered scout, full verification, near-miss diagnostics and development evidence
│   ├── private_exam.py       lead-only unseen 2024-2026-07-31 exam scorer (BH-FDR, fair two-part surgical-upgrade delay, solvency, hash-chained ledger)
│   ├── shadow_forward.py     private host-only 252-session prospective LucidPro shadow forward-test tracker
│   ├── optimizer.py          fills (7-col static & optional 10-col causal breakeven/trail/risk_scale), causality check, provenance, run_generic_study
│   ├── account.py            direct brokerage account: size, margin, fees, tax
│   ├── stats.py              bootstrap, selection control, verdict, trial ledger
│   ├── registry.py           host-owned phase registries, alpha-spending, and holdout lock ledger
│   ├── prop_bridge.py        multi-firm and multi-instrument studies, confirmation and evidence gates
│   ├── mffu_sim.py           MyFundedFutures Rapid EOD v3 lifecycle and dated news limits
│   ├── datasets.py           phase-specific files and digest verification
│   ├── lucid_bridge.py       generic/composite -> 5-slot LucidPro $50K lifecycle scorer
│   ├── gate_b_verify.py      trade-list and bar-linkage comparisons
│   ├── signals.py, sim_core.py, fleet_sim.py     MNQ signals and whole-tick prop-firm execution
│   └── studies.py, tbbo.py                       MNQ studies, TBBO replay, legacy inspection and deployment cost validation
├── scripts/                  sandbox.sh (--worker-pack, flock queue), query_papers_ro.py, run_phase1_worker.sh, parity gates
└── tests/
```

Start with these:

- [PLAYBOOK.md](PLAYBOOK.md): how to take a strategy from idea to proposal
- [research-harness skill](../.agents/skills/research-harness/SKILL.md) and [continuous-research skill](../.agents/skills/continuous-research/SKILL.md): repository-local operational and `10+1` loop rules
- `bash ../scripts/ci_local.sh --scope harness`: the same parallel test files and per-module cold caches as GitHub Actions. Local batches run in consecutive build sandboxes with the existing 240-second limit per batch
- [configs/instruments/](configs/instruments/): copy a profile to add an instrument
- [packs/example_orb/](packs/example_orb/): copy the strategy to start a new one
- [packs/mnq_fast50k/](packs/mnq_fast50k/): a finished pack, with its [decision report](packs/mnq_fast50k/reports/V1_DECISION_REPORT.md) and [handoff](packs/mnq_fast50k/HANDOFF_TO_LIVE_OPS.md)
- Phase-1 Round-1 LucidPro `$50K` MNQ studies (`s=4..9`, `B=1000`, all `KEEP`, zero holdout looks, trial-ledger SHAs preserved via `--no-ff` merges):
  - `s=4` [phase1_slot08_balanced_vwap_revert](packs/phase1_slot08_balanced_vwap_revert/reports/decision.md) (composite VWAP overshoot fade, `+$118` / `+$446/yr`, `KEEP`)
  - `s=5` [phase1_slot05_vwap_pullback_trend](packs/phase1_slot05_vwap_pullback_trend/reports/decision.md) (composite VWAP sigma pullback, `+$86` / `+$198/yr`, `KEEP`)
  - `s=6` [phase1_slot06_lunch_squeeze_expand](packs/phase1_slot06_lunch_squeeze_expand/reports/decision.md) (composite NY lunch squeeze breakout, `-$59` / `+$150/yr`, `KEEP`)
  - `s=7` [phase1_slot09_europe_open_drift](packs/phase1_slot09_europe_open_drift/reports/decision.md) (composite European cash-open repricing, negative, `KEEP`)
  - `s=8` [phase1_slot04_asym_vol_regime](packs/phase1_slot04_asym_vol_regime/reports/decision.md) (standalone HAR-RV asymmetric participation, negative standalone; revealed positive overnight down-day drift `NIGHT_LONG` and `CALM_DAY_LONG` across both eras, `KEEP`)
  - `s=9` [phase1_slot02_vol_scaled_hold](packs/phase1_slot02_vol_scaled_hold/reports/decision.md) (standalone opening noise-band trend with volatility-scaled hold, negative standalone, `KEEP`)
- Phase-1 Round-2 LucidPro `$50K` MNQ studies (`s=10..12`, `B=1100..1560`, all `KEEP`, zero holdout looks, trial-ledger SHAs preserved via `--no-ff` merges; 7 lower-power Stage-1 packs archived on branch `research/phase1-round2` preserving `alpha_s`):
  - `s=10` [phase1_r2_slot01_p1_cap_lift](packs/phase1_r2_slot01_p1_cap_lift/reports/decision.md) (policy-only Payout-1 daily cap lift `600/900/1200/off` on unmodified `VORB + VBreak2`, `B=1100`, `+$365` / `+$139/yr` at `L=21` and `-$84/yr` at `L=63` in 2024–2026; proved post-VORB-win `VBreak2` trades lose `-$8` to `-$21` per changed session and drop Payout-1 survival `68.6% -> 52.5%`, `KEEP`)
  - `s=11` [phase1_r2_slot03_boyarchenko_night_comp](packs/phase1_r2_slot03_boyarchenko_night_comp/reports/decision.md) (composite Boyarchenko `23:00–03:00 CT` overnight down-day drift + relaxed P1 cap, `B=1320`, `+$878` / `-$11/yr`, `KEEP`)
  - `s=12` [phase1_r2_slot10_bipower_jump_regime](packs/phase1_r2_slot10_bipower_jump_regime/reports/decision.md) (composite pre-US bipower-variation jump reversion + relaxed P1 cap, `B=1560`, `+$856` / `-$598/yr`, `KEEP`)
- Phase-1 Wave-7 LucidPro `$50K` MNQ studies (`s=13..17`, `B=6000`, `bootstrap_stride=21`, `outlay_budget=2500`, zero holdout looks, trial-ledger SHAs preserved via `--no-ff` merges):
  - `s=13` [phase1_s13_lucid_mnq_p1cap_minreq_plateau](packs/phase1_s13_lucid_mnq_p1cap_minreq_plateau/reports/study_report.md) (signal-identical synchronized five-slot fleet policy, `stagger=0`, no canary, `rebuy_cooldown=126`; real dual-feed lead `p1_1500_m1500` `$7,842 / $7,712/yr` primary base versus stock `$1,986 / $1,983/yr`, `$2,402 / $1,164/yr` under half-edge versus `$105 / $89/yr`, exact zero ruin on every arm, worst-5% outlay `$2,161`; adjusted p `0.03 / 0.09` versus `alpha_13 = 0.00055`, `INSUFFICIENT_EVIDENCE`)
  - `s=14` [phase1_s14_lucid_mnq_clv_drift](packs/phase1_s14_lucid_mnq_clv_drift/reports/study_report.md) (close-location value drift composite sleeve `clv_08`/`clv_16` vs `policy_only` on synchronized five-slot fleet, `B=6000`, `stride=21`; sleeve failed real-data ablation — `clv_08` lost `-$2,346 / -$1,905/yr` primary base vs `policy_only`, `clv_16` lost `-$1,234/yr` in 2020–2023 and `+$47/yr` in 2024–2026, `lead = policy_only`, exact zero ruin on every arm, `INSUFFICIENT_EVIDENCE`)
  - `s=15` [phase1_s15_lucid_mnq_ib60_nr4](packs/phase1_s15_lucid_mnq_ib60_nr4/reports/study_report.md) (narrow-range first-hour breakout composite sleeve `q40`/`nr4`/`nr7` vs `policy_only` on synchronized five-slot fleet, `B=6000`, `stride=21`; `q40` gained `+$302/yr` in 2020–2023 primary base / `+$216/yr` half-edge but lost `-$1,619/yr` base / `-$924/yr` half-edge / `-$1,255/yr` 4-tick in 2024–2026, `nr4`/`nr7` also trailed `policy_only` in both eras, `lead = policy_only`, exact zero ruin on every arm, `INSUFFICIENT_EVIDENCE`)
  - `s=16..17` [phase1_s16_lucid_mnq_powerhour_tsmom](packs/phase1_s16_lucid_mnq_powerhour_tsmom/reports/study_report.md) (funded-only afternoon power-hour TSMOM `pm_z06`/`pm_z10` vs `policy_only`, `eval_mode=incumbent_v48`; `s=16` failed cleanly in ledger due to missing `15:40 CT` after-hours exit bars; `s=17` at `15:00 CT` cash close `EXIT_M=1320` showed both `pm_z06` and `pm_z10` returned `KEEP` and lost `-$1,943` to `-$2,237/yr` in 2020–2023 and `-$3,580` to `-$4,208/yr` in 2024–2026 primary base vs `policy_only`, failing half-edge and 4-tick stresses negatively in 2024–2026, `lead = policy_only`, exact zero ruin on every arm, `INSUFFICIENT_EVIDENCE`)
- Phase-2 & Phase-3 Wave-1 real-bar studies (`s=1` per independent family, `alpha_1=0.05`, all `KEEP`, zero holdout looks, trial-ledger SHAs preserved via `--no-ff` merges):
  - Phase 2 Combined 10-slot MNQ [phase2_r1_slot10_combined_10slot_mnq](packs/phase2_r1_slot10_combined_10slot_mnq/reports/study_report.md) (session-relay trend `-$1,247` to `-$1,424/yr`, `KEEP`; established 10-slot LucidPro + BoxcarPrime `incumbent_v9` benchmark `+$3,693 / +$3,629/yr` base, `+$1,748 / +$2,490/yr` under `measured_1`)
  - Phase 2 MyFundedFutures 3-slot MNQ [phase2_r1_slot04_mffu_globex_rth_mnq](packs/phase2_r1_slot04_mffu_globex_rth_mnq/reports/study_report.md) (Globex+RTH regional handoff `-$2,054` to `-$2,533/yr`, `KEEP`; established uncapped `fDayCap=0` `incumbent_mffu_v3` benchmark **`+$7,539 / +$6,111/yr` base, `+$4,441 / +$3,696/yr` under `measured_1`**, `0.02–0.05%` ruin)
  - Phase 3 MyFundedFutures MES [phase3_r1_slot03_mes_open_trend_mffu](packs/phase3_r1_slot03_mes_open_trend_mffu/reports/study_report.md) (30-min opening-range trend `-$1,757` to `-$3,095/yr`, negative 6/7 years, `+0.30..+0.34` MNQ corr, `KEEP`)
  - Phase 3 BoxcarPrime MES [phase3_r1_slot06_mes_tsmom_boxcar](packs/phase3_r1_slot06_mes_tsmom_boxcar/reports/study_report.md) (last-half-hour TSMOM `-$919` to `-$1,076/yr`, negative 7/7 years, `+0.01..+0.02` MNQ corr, `KEEP`)
  - Phase 3 LucidPro MGC [phase3_r1_slot08_mgc_comex_open_trend_lucid](packs/phase3_r1_slot08_mgc_comex_open_trend_lucid/reports/study_report.md) (COMEX open breakout `-$1,020` to `-$1,178/yr`, `+0.03..+0.10` MNQ corr across 765 aligned days, `KEEP`)
  - Phase 3 MyFundedFutures MGC [phase3_r1_slot09_mgc_donchian_trend_mffu](packs/phase3_r1_slot09_mgc_donchian_trend_mffu/reports/study_report.md) (Asia/London + COMEX Donchian breakout `-$1,121` to `-$4,664/yr`, negative 4/4 years, `KEEP`)
- Phase-3 Wave-2 real-bar studies (`s=1` per independent family, `alpha_1=0.05`, all `KEEP`, zero holdout looks, trial-ledger SHAs preserved via `--no-ff` merges; 7 low-power micro-stop Stage-1 packs archived without spending study budget):
  - Phase 3 LucidPro MGC [phase3_r2_slot10_mgc_reversion_lucid](packs/phase3_r2_slot10_mgc_reversion_lucid/reports/study_report.md) (intraday VWAP stall-fade `-$1,144` / `-$1,144/yr` lead, negative 4/4 years, `+0.060..+0.078` MNQ corr across 772 aligned days, `KEEP`)
  - Phase 3 MyFundedFutures MES [phase3_r2_slot03_mes_gamma_reversion_mffu](packs/phase3_r2_slot03_mes_gamma_reversion_mffu/reports/study_report.md) (positive-gamma intraday VWAP fade `-$1,772` to `-$3,184/yr`, negative 7/7 years, `-0.086..-0.055` MNQ corr across 1,682 aligned days, `KEEP`)
  - Phase 3 LucidPro MES [phase3_r2_slot04_mes_orb_fade_lucid](packs/phase3_r2_slot04_mes_orb_fade_lucid/reports/study_report.md) (failed 15-min opening-range probe fade `-$1,066` to `-$1,148/yr`, negative 7/7 years, `-0.061..-0.023` MNQ corr across 1,659 aligned days with `+$0.99/micro` on MNQ losing days for `p20_c24`, `KEEP`)
- Phase-3 Wave-3 & Wave-4 real-bar studies (`s=1` per independent family, `alpha_1=0.05`, `B=2000`, trial-ledger SHAs preserved via `--no-ff` merges; low-power Stage-1 packs archived without spending study budget):
  - Phase 3 MyFundedFutures MGC [phase3_r3_slot05_mgc_overnight_drift_mffu](packs/phase3_r3_slot05_mgc_overnight_drift_mffu/reports/study_report.md) (two-window overnight Asia `20:00–21:30` + London `02:00–03:30 CT` weak-start drift, 50%–78% synthetic power, `-$1,442` to `-$2,343/yr` real bars, negative 4/4 years, `+0.006..+0.051` MNQ corr across 780 aligned days, `KEEP`)
  - Phase 3 MyFundedFutures MES [phase3_r4_slot10_mes_overnight_asia_london_mffu](packs/phase3_r4_slot10_mes_overnight_asia_london_mffu/reports/study_report.md) (Boyarchenko Eastern-Time-aligned two-window overnight Asia `19:00–20:30 CT` + Europe `01:00–02:30 CT` weak-start drift, 81% synthetic power, `-$1,582` to `-$2,016/yr` real bars, negative 7/7 years, `-0.023..+0.003` MNQ corr across 1,671 aligned days with `+$0.36/micro` on MNQ losing days for `below_average`, `KEEP`)

## Phase 1 execution and reporting

Use the [native execution contract](PLAYBOOK.md#native-execution-and-account-roles) in `strategy.py`. Composite packs can export `modify_native_events` beside `generate_events`. Native rows keep their raw risk, yardstick sizing, next-open exits and sleeve-specific costs. The fixed `MAX_FILLS_PER_DAY` and `FILL_SLEEVES` settings apply to actual fills on each challenger account. Every Phase 1 replay must establish zero opposing minutes across active accounts, even when evaluation and funded accounts share signals.

The optional `EVAL_RISK_SCALE_BPS` replaces the event scale for challenger evaluations only, before integer sizing. Omission preserves both books. Keep the same frozen setting through all replays, including measured pricing on simultaneous fleet quantities. Worker caches stay private under `$WORKER_BUILD/numba`. General runs use `$HARNESS_STATE/.cache/numba`. Both select a subdirectory by harness source, firm configuration, Python and Numba versions and thread count.

`research_lab.role_attribution_report` compares stock and challenger in all four combinations for diagnosis only. Reports include all 23 fleet means, resolved pass rate, passes per slot-year, ruin on either side of first approval, bank settlements, paired chronological starts and rolling dispersion. A six-entry, 512 MiB cache shares pricing across seeds and keeps independent copies of paired cash. The [synthetic promotion test](tests/test_private_exam.py) exercises the full single-arm path with local generated feeds and costs. Run `bash scripts/ci_local.sh --scope harness` from the repository root.

## Concurrent prop studies

**Active Phase-1 exclusive focus & runner direction (`2026-12-25`).** Active research is locked exclusively to **Phase 1 LucidPro `$50,000` (`DLL_OFF`) MNQ** (five-slot fleet beating `FastEval50K v48 + FastFunded50K v9`), launching new Stage-1 research workers via `--phase phase1 --dev-train --pass1-only --runner multicodex --concurrency 2 --pipeline-version v3_recursive` with a distinct mechanism, family, idea source and claim (generic, unpinned `multicodex exec` running Codex Astra 6.3 Ultra via launcher defaults, nested subagents included, up to `2` simultaneous orthogonal research agents; `--runner claude` and `--runner claude-da` remain supported in code when needed; zero new `agy-neon-xhigh` launches; Slot `11` reserved for off-hours Forensic; one serialized sweep slot `HARNESS_SWEEP_SLOTS=1`). Pre-staged Phase 2 (`boxcar`, `combined`, `mffu`) and Phase 3 (standalone `MES`, `MGC`) infrastructure and existing launcher runner flags remain dormant in code ready for instant owner-directed switching; Phase 4 remains locked. Research sandboxes (`sandbox.sh`) retain zero deployment authority, and the Phase-1 single-use holdout veto remains sealed (`registry.unlock_holdout`).

From `research-harness/`, keep Stage-1 `--dev-train` discovery and Stage-2 registered studies strictly separate (combining `--dev-train` or a non-auto `--runner` with `--study-script` exits `2` in `run_phase1_worker.sh`):

```bash
# Stage 1 discovery, after the host has reconciled the historical inventory
KEY='morning continuation'
CLAIM='{"components":["early range expansion"],"inputs":["close","volume"]}'
scripts/run_phase1_worker.sh --phase phase1 --slot 1 --dev-train --pass1-only \
  --runner multicodex --concurrency 2 --min-mem-gib 10 --pack lucid_candidate \
  --pipeline-version v3_recursive --mechanism-family morning_continuation \
  --idea-source orthogonal_exploration \
  --mechanism "$KEY" --params-json "$CLAIM"

# Only after a successful host freeze, for the same pack
scripts/run_phase1_worker.sh --phase phase1 --slot 1 --dev-train --validate-frozen \
  --concurrency 2 --min-mem-gib 10 --pack lucid_candidate

# Registered Stage-2 study (OMIT --dev-train and omit any non-auto --runner)
scripts/run_phase1_worker.sh --phase phase1 --slot 1 --pack lucid_candidate --min-mem-gib 10 \
  --study-script registered --mechanism "$KEY" --params-json "$DESIGN"

PYTHONPATH=src python3 -B -m harness.registry --phase phase1 status
```

For a locked Phase 1 pack, the lead builds `$DESIGN` with `harness.lucid_bridge.build_phase1_reservation_payload` after private batch grading. Supply both pre-exam pins, the exact admitted arms and layout, modes, mechanism and scoring controls. Serialize with `json.dumps` and match the launcher thresholds. Dry runs and real launches check the design before creating any pack. Reservation and scoring require the same bars and context as the passing exam, plus the development revision of `src/`, `configs/` and `scripts/`. Pack-only commits are allowed. The sweep calls `run_phase1_lucid_study` from the harness, verifies the manifest and receipt again, then records the design, input digests, reservation, ledger path digest and all four primary comparisons in the ledger and `reports/study_report.md`. See the [registered workflow](PLAYBOOK.md#reserve-the-locked-study).

Keep historical Phase 1 pack scripts on `build_policy_reservation_payload` and shared `prop_bridge.run_prop_study(primary_grid=None)` scripts on `build_prop_reservation_payload`. Use the host's `HARNESS_STUDY_S` and the pack's `ledger/trials.jsonl` for each route.

The host locks the registry directory during admission. A mechanism keeps its original family across phases, including exploratory transfers. Each family shares one study counter across registries. The `mnq_incumbent` family requires at least 113,231 prior trials. Independent families keep a zero starting count on retries. The host checks the pack ledger and the one-gibibyte index budget before allocating a study number. The study checks the complete design, code version and input digests before scoring.

A synthetic agent sees no market bars. Discovery requires a new pack with at most a verified prior-trial genesis. A development scout sees only the two staged feeds, verified context and chronology-checked literature through 2021. The sandbox checks the matching paper database against its `.db.sha256` sidecar. The host independently screens a freeze request, then permits a single validation of the same strategy, settings and arms through 2023. Both passes exclude live execution aggregates, measured fixtures, raw markets, full paper indexes, phase ledgers and private examination records. See the [playbook](PLAYBOOK.md#appendix-active-phase-1-worker-launch-workflow) for staging, ledger checks, registration and recovery.

General quick runs and ordinary sweeps hide market roots, hub overrides, external aliases and legacy raw bars. Build mode retains authorized extraction and parity access. Only the lead exam writes exam records. Deployment validation can read the required exam ledger only. Both development passes and the private exam conceal legacy and mode-specific deployment snapshots and receipts. Phase 1 and 2 registered sweeps see the two staged MNQ feeds through July 2026, their manifest and quote files. The host checks Parquet footer bounds for quote event, receipt, entry and exit times before hashing or mounting those quotes. Phase 3 adds isolated MES and MGC files. Use a worker pack for every reservation and all Phase 2 and 3 work.

Use `lucid_bridge.run_phase1_lucid_study` for existing Phase 1 packs. The shared runner uses whole-tick generic fills and the selected firm’s size limit. Run both incumbent and zero comparisons for MNQ, and only the zero comparison for standalone MES and MGC. Keep price-dependent evidence off back-adjusted feeds and set `relative_half_edge=False`. MyFundedFutures uses a provisional $165 promotional evaluation fee as of 2026-12-23, 30 micros, and a 15:05 Chicago deadline. Its funded entries stop six minutes before each covered release and positions close five minutes before.

Keep statistical verdicts separate from evidence coverage. Only `FULL_DUAL_FEED` can support an actionable `CHANGE`. MES has `PROVISIONAL_PARTIAL_CONFIRMATION` on common dates from 2025-05-21 through 2026-07-31. MGC has `PROVISIONAL_SINGLE_FEED`. Missing historical news (`PROVISIONAL_INCOMPLETE_NEWS`) and unverified transfers (`EXPLORATORY_TRANSFER`) also veto action. Report `KEEP` and `INSUFFICIENT_EVIDENCE` unchanged.

## Host yield review

Run these commands on the host from `research-harness/` with an explicit external `HARNESS_STATE`. Keep all output private. The review can change how the next group of ideas is generated. It cannot change any data cutoff, statistical test, solvency limit, execution rule or promotion gate.

Claimed workers use `scout_pass1` in the assigned pack. Host replay owns full verification and publishes all qualifying autopsies together. Retries preserve the strategy digest, role, execution settings and complete tested grid. A confirmed opposing trade disqualifies its arm. Keep every available paired base series in the joint correction and all 84 completed historical cells for autopsies even if delay or plateau checks fail. Unverifiable exposure stops scoring.

Verified independent standalone designs retain their zero-prior discovery ledger. The pinned receipt binds their discovery family. Every registered Phase 1 study still spends the `mnq_incumbent` study number and records at least 113,231 prior trials from the phase registry.

### Activate and allocate

After [staging and historical reconciliation](PLAYBOOK.md#prepare-the-host-before-dispatch), verify at least 255 GiB free and generate the baseline. Leave running workers on their original versions.

```bash
(
  set -eu
  free=$(df -B1 --output=avail "${HARNESS_STATE:?}" | tail -n 1)
  (( free >= 255 * 1024**3 ))
  PYTHONPATH=src python3 -B -m harness.phase1_frontier scorecard
  for ext in json md; do
    test -s "$HARNESS_STATE/registry/private_exam/RESEARCH_YIELD_SCORECARD.$ext"
  done
)
```

Verify both files are absent or unreadable inside a real `--pass1-only` sandbox before enabling new research. A dry run cannot check mounts. Use a fresh, unscored pack and unique mechanism for the probe. The host records the claim. The probe inside the sandbox checks access without printing file contents.

```bash
probe="isolation_$(date +%s)"
HARNESS_AGENT_CONCURRENCY=2 scripts/sandbox.sh --mode=agent --phase phase1 \
  --worker-pack "$probe" --dev-train --pass1-only --unscored --mechanism "$probe" \
  --params-json "{\"components\":[\"$probe\"],\"inputs\":[\"close\"]}" \
  --pipeline-version isolation_probe -- bash -ec '
    for ext in json md; do
      test ! -r "${HARNESS_STATE:?}/registry/private_exam/RESEARCH_YIELD_SCORECARD.$ext"
    done'
```

Stop if the probe fails. Explicitly unscored probes appear in overall accounting and stay out of decision groups and allocation. Check the default and alternate state roots in quick, build, both development passes and ordinary sweeps. The host tracks private roots in the owner-only file `${XDG_STATE_HOME:-$HOME/.local/state}/ats-harness/private_state_roots`. Keep this location consistent when changing `HARNESS_STATE`. The lead's `--private-exam` sweep exposes only the active private registry. Keep the scorecard out of deployment cost validation, worker prompts, priors, signals and reports.

Use `PYTHONPATH=src python3 -B -m harness.phase1_frontier allocate --slots 2` before a wave. Respect the two-agent limit across all slots and nested agents. Exclude permanently closed families and apply the following host restrictions before ranking.

| Restriction | Required action |
|---|---|
| At least 12 completed designs in a family with zero Pass 1 survivors and zero near misses | Supply `--unlock-cooled --changed-premise "$PREMISE"` citing a newly staged feature, component or execution capability. |
| At least two distinct finalized exam failures and no passes in a family | Keep `META_OVERFIT_FROZEN` private. Use `--unlock-frozen "$DIGEST"` only after verifying a fresh structural autopsy at `$HARNESS_STATE/registry/private_exam/phase1_reopen/<sha256>.json` with the normalized `mechanism_family` and nonempty `structural_autopsy` and `evidence` strings. The adjacent `.used` file links the single use to its claim. |
| Five or more instances of one eligible operational or Pass 1 failure in the rolling 20-completion window | The claim lock blocks new launches for each unresolved `FORCED_MUTATION_REQUIRED`. Record the concrete change and its evidence before retrying. |

The unlocks are distinct. Neither opens a permanent closure or waives the independent overlap proof. Recurring failures include wasted attempts and discovery failures in NQ durability, clock stability, base gain, chronology, base or stress ruin, delay, plateau or opposing exposure. Record each `FORCED_MUTATION_DISPOSED` with the requirement's entry hash and an evidence reference. Choose `preflight_guard`, `pass1_prior_rule`, `shared_harness_unlock` or `targeted_paper_query`. Never derive these changes from validation or exam results.

```bash
PYTHONPATH=src python3 -B -m harness.phase1_frontier dispose \
  --requirement "$ENTRY_HASH" --action "$ACTION" --evidence "$EVIDENCE"
```

Rank only fully verified Pass 1 designs. Choose one arm per design by highest unrounded mean of all 12 annual base gains over stock, then fewest excess-ruin cells, then ascending name. Use this same arm for all three family averages. The score is `3 × near_miss_rate + zero_base_ruin_rate + 1 − min(1, mean_excess_cells / 84)`. Break ties by fewer completed designs, then ascending family name. Reserve `max(1, ceil(0.20 × slots))` places for orthogonal paper ideas, new families or unranked families. Families without full verification can take only these places. Leave missing wildcard places `UNASSIGNED`.

### Assess a version

Bind `pipeline_version`, `design_id`, `mechanism_family` and `idea_source` at discovery. The launcher records elapsed seconds for each attempt, including refusals, duplicates, failures and timeouts. Supply `--token-count` only when measured. Count a completed design once across all arms, screening, freeze, validation and examination. Group completions by version into disjoint sets of 20 and charge failed attempts to the group active at dispatch. Rolling windows serve diagnostics and recurring failures only.

Refresh `scorecard` after grades arrive. The host atomically publishes the two files above. Count each verified frozen candidate once after original grading, including its required batch decision. Separate pending and aborted exams and exclude ungraded individuals and reproductions. Retention is unique finalized passes divided by unique finalized examinations. Report survivors, admissions and passes per 100 completions, 100 measured worker-hours and ten million measured tokens. Missing historical time and token counts stay unknown. Check `measured_wall_coverage`, `measured_token_coverage` and `pending_exam_coverage`. Waste includes `blocked_missing_spec`, `blocked_infra`, `timeout_wallclock` and `duplicate_claim`. Inspect both the share of attempts and the share of elapsed time wasted.

Compare `dev_admissions_per_100_worker_hours` for each complete group with the preceding instrumented version. The first fully measured group establishes the baseline.

| Generator verdict | Conditions |
|---|---|
| `INSUFFICIENT_EVIDENCE` | No comparable group, any missing attempt time, zero measured hours or fewer than two unique finalized examinations in either group. Token coverage is diagnostic only. |
| `KEEP` | With sufficient evidence, development admissions per 100 worker-hours strictly increase, retention holds or rises and wasted time share increases by less than five percentage points. |
| `REVERT_RECOMMENDED` | A sufficiently measured comparison misses any of those three criteria. |

Every 20 completions, the launcher refreshes the scorecard and runs one bounded review of the oldest outstanding group. Use the commands below to catch up after an interruption. The review reads only the private scorecard JSON, `registry/phase1_frontier.jsonl`, Pass 1 `reports/NEAR_MISS_AUTOPSY.json` files and the verified pre-2022 index. It leaves the evidence unchanged and writes a private `RETROSPECTIVE_<count>.json` receipt. The paper query targets the dominant discovery failure via `query_papers_ro.py --db "$HARNESS_STATE/inputs/academic_pre2022.db"`. Verify the exact query and citation provenance, including source, page, chunk and checksum when available. Propose at most one generator change per version through reviewed `dev-cycle` work. Bump the version for the next change.

```bash
PYTHONPATH=src python3 -B -m harness.phase1_frontier scorecard
PYTHONPATH=src python3 -B -m harness.phase1_frontier retrospective --packs packs
```

### Roll back safely

Stop new generator decisions. Preserve the frontier, trial ledgers, reservations, receipts, registered configurations, private grades and all private masks. Specify `--supported-execution-key` once per key the target reader supports. The previous reader accepts the following three fields.

```bash
PYTHONPATH=src python3 -B -m harness.phase1_frontier check-rollback --packs packs \
  --supported-execution-key modify_native_events \
  --supported-execution-key max_fills_per_day --supported-execution-key fill_sleeves
```

An unsupported `eval_risk_scale_bps` blocks rollback. Never remove a field to force compatibility. Verify the previous version can read all retained evidence and still enforces isolation before resuming compatible work. Route any code rollback through a reviewed revert pull request. No production operator action is required.

## Staging additional context

From this directory with external `HARNESS_STATE`, first stage the base context and its first-pass slice. Then run the following host build with at least 255 GiB free. The builder reads the three annual source families in [datasets.json](configs/datasets.json) from `MARKET_DATA_HUB` and records source and output hashes, coverage and settings in `$HARNESS_STATE/data/hub_context_extras.json`.

```bash
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B scripts/build_hub_context_extras.py
```

Verify each `MANIFEST.sha256` before admission. The two new files end by 2021-12-31 in `data/context/dev_train_pass1/` and by 2023-12-31 in both `data/dev_train/context/` and `data/context/`. Existing broader layers keep their independent cutoffs. Freeze these inputs before claiming or registering.

Use `context.load_minute_context(grid, "vix_1m", ["price"])` for [Eastern-time index observations](https://thetadata.net/docs/operations/index_history_price.html) at the stamped minute. The daily layer uses [end-of-day reports](https://thetadata.net/docs/Articles/Data-And-Requests/OHLC-EOD.html) whose creation can follow the evening futures open. Use `context.load_minute_context(grid, "daily_breadth_vol_context", ["ret_qqq", "spread_qqq_spy", "eod_vxtlt", "diff_vxtlt"])`. The prior regular session’s observations first appear at minute 931, the bar closing at 08:31 Chicago time. Never fill missing values or propagate them overnight.

Daily returns are natural logs of successive close ratios for SPY, QQQ, XLK, SMH, SOXX, IWM, RSP, HYG and TLT. Spreads subtract those returns for QQQ−SPY, SMH−QQQ, XLK−RSP, HYG−TLT and IWM−SPY. Index levels and first differences cover VXTLT, TYVIX, COR1M, COR3M, TNX, OVX, GVZ and RVX. VXTLT and VIXTLT are distinct. COR1M has no discovery observations. TYVIX ends in May 2020.

## State and limits

Bars, vendored sources and build output stay out of git, in the folder named by `HARNESS_STATE`. Set it on a new machine. Don't create a `data/` folder in this checkout: without `HARNESS_STATE`, the harness would switch to using the checkout as its state folder.

| | Today |
|---|---|
| Instruments | Any futures or equity symbol with a profile and a calendar (`cme_equity_index.json` covers `2019-05-06` through `2027-12-31`, with 2027 holiday/early-close hours provisional pending finalized CME Group notices; `data.RESEARCH`, `data.PARITY`, and `data.CME_HALF_DAYS` remain untouched) |
| Accounts | Direct brokerage for any profile. Prop-firm accounts for the combinations above |
| Holding period | Intraday only. Overnight trades raise an error |
| Research data | Canonical raw & derived source data lives in `/mnt/data/market-data/local/` (declared in `configs/datasets.json`; see `.agents/skills/market-data-hub/SKILL.md`, resolved via `harness.data.MARKET_DATA_HUB` and `harness.tbbo`). Sessions through 2026-07-31; later ones are refused as holdout. Shared MNQ slices live in `$HARNESS_STATE/data/` (`MANIFEST.sha256`); physically separated `2019–2023` MNQ training slices (`extract_mnq_dev_train`, refusing `> 2023-12-31`) live in `$HARNESS_STATE/data/dev_train/` (`dev_train/MANIFEST.sha256`) for sole-use frozen validation and lead reproduction while keeping `2024–2026-07-31` bars, Jan–May `2026` TBBO quotes, and `registry/private_exam/` strictly outside agent sandboxes for the lead's private exam (`harness.private_exam`); Phase 3 slices (`MES`, `MGC`) extracted via physically byte-bounded `extract_instrument_dev` live in isolated `$HARNESS_STATE/data/phase3/` (`phase3/MANIFEST.sha256`), visible only to Phase 3 sweep workers and excluded from Phase 1 and 2 bar hashes |
| Shadow forward-test tracker (`harness.shadow_forward`) | Private host-only exception (`PYTHONPATH=src python3 -B -m harness.shadow_forward {register,evaluate,verify,status} --study-id <id>` from `research-harness/` on a clean committed checkout — `register` also requires `--start-date` and either `--candidate-policy-json` or `--reservation-file` + `--arm`; subsequent evaluations require the registered commit, and exit `0` still requires checking for verified `PASSED` status since `HOLD`/`RUNNING`/`INSUFFICIENT_EVIDENCE` also exit `0`): prospectively preregisters and tracks admissible, materially distinct, signal-identical five-slot LucidPro `$50K` (`DLL_OFF`) MNQ fleet/payout policies over `252` completed forward sessions (`126`-session interim monitoring only, zero favorable early stopping) against the fixed contractual unmodified `FastEval50K v48 + FastFunded50K v9` incumbent (`lucid_phase1_policy()`). Reads exclusively canonical private `~/.local/state/ats_telemetry/{bars/MNQ_live_1m.parquet,drift_cumulative.json}` and writes locked, SHA-256 hash-chained ledgers and sibling `.head.json` receipts under `~/.local/state/ats_telemetry/shadow_forward/` (already kernel-masked from all `sandbox.sh` modes). Carries zero trading or deployment authority. |
| Funded & fleet hooks | `FleetPolicy` supports `f_day_cap_p1`, `f_day_cap_repeat`, `f_risk1`, `f_risk2`, and the seven 5-slot coordination controls (`canary_gate`, `stagger`, `rebuy_cooldown`, `freeze_after_fails`, `freeze_sessions`, `stop_after_fails`, `sync_law3_max_pause`); `lucid_bridge.run_phase1_lucid_study(..., arm_policies=..., eval_mode="same", bootstrap_stride=None, outlay_budget=0.0)` binds resolved per-arm policies, the evaluation role (`same`, `incumbent_v48` or `challenger_eval_only`), and optional scoring controls (`bootstrap_stride` defaulting to `horizon` while preserving `B` as replicate count, plus relative worst-5% `outlay_budget` distinct from absolute `max_outlay`) — including normalized `horizon` whenever either scoring control is active — to `Phase1Registry` via `build_policy_reservation_payload(...)` (symmetric digest and fleet-presence verification plus `MAX_BOOTSTRAP_INDEX_BYTES` = `1 GiB` per-index-matrix enforcement before causality, followed by existing-ledger descendant-genesis verification before preregistration and scoring). Host admission planning must independently verify `B * max(ceil(scored_sessions / effective_stride)) * horizon * 8 <= 2**30` across all eras and feeds before spending a `Phase1Registry` reservation, because a post-reservation rejection still consumes study counter `s`. Non-default `bootstrap_stride` decision studies require prior reproducible path-dependent fleet calibration across both block lengths. Existing `account_setting_grids` and `Q2` families remain closed. |
| Parity gates | The C# and quote-replay tools are wired to the pinned MNQ incumbent (`FastEval50K v48` / `FastFunded50K v9`). Existing Gates A/B parity evidence applies only to that pinned incumbent; any changed strategy, fleet/funded policy, or decoupled funded candidate requires its own independent parity verification before promotion |
| [Deployment costs](PLAYBOOK.md#deployment-cost-validation) | The daily telemetry sync publishes `execution_physics.v2` separately for broker simulation and real money. Each deployment needs 30 distinct qualified post-freeze signals and at least ten finite contributors per disclosed measurement. The fixed validation sweep verifies the original evidence and prices only measured simultaneous tiers. Historical `execution_physics.v1` remains inspection-only. No validation can increase calibration size or authorize a trade. |
| Measured archive slippage & half-edge anchoring (`SPD-082`) | `studies.py` (`FRICTION_VERSION = 4`) and `lucid_bridge.py` resolve the same concealed archive lazily from `$HARNESS_STATE/inputs/post2023_archive_fixtures.json` after verifying its sibling `.json.sha256` receipt. Q1/Q2 policy studies run `measured_1` and `measured_6`; Q3 adds `measured_1_vorb_low` and `measured_1_vorb_high` (95% CI on VORB entry mean); `lucid_bridge.py` runs `measured_1` only (applying the VBreak2 intraday profile as a documented proxy for non-VORB generic sleeves). The lead must separately verify `measured_1` before examination. In registered policy studies archive scenarios remain diagnostic (never added to `stats.STRESSES` or `lucid_bridge.MANDATORY_STRESSES`, and never establish live Gate D calibration). Under `FRICTION_VERSION = 4`, `half_edge` keeps all stops and all fixed strategy targets (funded, direct brokerage, and finite strategy native targets on evaluations) anchored to the unshifted slip-adjusted opening price, while account-level dynamic evaluation pass-line / daily-cap ceilings (`$3,025` / `$3,035` / `$875`) anchor to the shifted fill clamped by any unshifted strategy native target (leaving all real execution-slippage stresses `track2_*`, `slippage_*`, and `measured_*` strictly fill-anchored). |
| Sandbox admission & worker isolation | `scripts/sandbox.sh --mode=sweep` runs around the clock (`12h` wall cap, strictly `HARNESS_SWEEP_SLOTS=1`), gated on free disk (`>= 10 GiB`, exit `42`), `MemAvailable` (`>= 8 GiB`, exit `46`), code drift (`45`), and manual `load1 <= 16.0` (`44`, skipped by `--allow-high-load`, default in `run_phase1_worker.sh` with `--strict-load` override), and automatically pauses/resumes running sweeps in-place via `systemctl --user freeze`/`thaw` when memory or disk headroom tightens. General mode masks `/mnt/data/market-data/.env*`, `/mnt/data/market-data/bundles/*/year=2026/*`, `/mnt/data/market-data/local/derived/mnq-context/holdout/*`, `/mnt/data/market-data/local/derived/qqq-orderflow-1m/*2026*`, `/mnt/data/market-data/local/thetadata-gdrive/*/*/*/year=2026/*`, `/mnt/data/market-data/local/futures/cme-1s/*/*2026-08-01*`, `/mnt/data/market-data/local/futures/cme-1s/*/*20261028*`, `/mnt/data/market-data/local/futures/databento/*20261028*`, `/mnt/data/market-data/local/futures/databento/*/*20261028*`, and `GLBX-20261029-SPNFT74EBM/*` (two explicit depths plus that named bundle), legacy post-cutoff exchange and `{es,mes,mnq,nq}_session_volume_2010_20261028.parquet` files, raw drift files (replaced with `/dev/null` in general mode and hidden altogether in `--worker-pack` mode), and (in `--mode=sweep`) NinjaTrader 1m bars under `/mnt/data/market-data/local/futures/ninjatrader-1m/bars/` plus legacy per-future and `2026-11-24-replication/_data/*_1min.csv` raw files (including `MNQ_m1.parquet`). `--worker-pack` enforces a positive-allowlist worker-home boundary (`--tmpfs "$REAL_HOME"` concealing all host home credentials, persistent/temporary/backup/late-created `.claude.json*`, `~/.gemini`, and local telemetry/fleet directories while selectively RO-binding only verified runtime directories inside `$REAL_HOME` plus `PYTHONUSERBASE`), masks custom credential roots outside `$REAL_HOME` (including `CLAUDE_HOME`, `CLAUDE_DA_HOME`, `CLAUDE_DA3_HOME`, and `AGY_HOME`), mounts `--tmpfs "$STATE/.build/workers"` with cache-only binds (`tmp`, `dotnet`, `numba`), restricts `$HARNESS_STATE/data/phase3/` to Phase 3 sweeps, requires measured headroom before development launches (`--min-mem-gib`, `HARNESS_AGENT_MIN_MEM_GIB`, or 8 GiB by default) (preserving confirmed sandbox refusals `2/42/46` without failover), and dispatches `run_phase1_worker.sh` across Slots `1..10` and auxiliary `12..111` (Slot `11` reserved for Forensic) via `--runner auto` (`claude-da3` Opus 5.6 max with isolated effective-`HOME` `multicodex` failover), `claude` (Opus 5.6 max with isolated `CLAUDE_HOME` staging and zero failover), `claude-da3`, `claude-da` (Opus 5.6 max with isolated `CLAUDE_DA_HOME` staging and zero failover), `multicodex`, or `agy-neon-xhigh` (embedded-server `agy --no-server` over native `stream-json` stdin). `lucid_bridge.verify_causality_suite` samples perturbation and truncated-future `NaN` probes across every distinct `(sleeve_id, side)` pair, and `research_lab.verify_candidate_full` enforces both `L=21` and `L=63` block lengths across all verification seeds. For generic sleeves in `fleet_sim.py`, a missing (`NaN`) bar at `exit_m < hard_cap` (`min(session_end, max_exit_m, news_flatten_m)`) rolls causally forward to the first finite bar in `(exit_m, hard_cap]` (matching `optimizer.py`), while missing bars at or across `hard_cap` fail closed. |
