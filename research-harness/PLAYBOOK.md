# Strategy playbook

How to create, verify, optimize and promote a trading strategy on any instrument with this harness. It's written for people and for coding agents, and you don't need to know any earlier project to follow it.

Futures run today. Intraday equities run on the same code once you supply bars. Overnight holds are refused, and [2.7](#27-intraday-only-for-now) lists what they need first.

Work through the phases in order. Each one ends at a gate, and only a file or a command's output passes a gate. Missing evidence is never a pass.

1. [Rules](#1-rules)
2. [Instruments](#2-instruments)
3. [Phases 0 to 5](#3-phases)
4. [Commands](#4-commands)
5. [Appendix: active Phase-1 worker launch workflow](#appendix-active-phase-1-worker-launch-workflow)

---

## 1. Rules

1. **Explain the mechanism first.** Before writing any strategy code, read the mounted `packs/DEV_TRAIN_PASS1_PRIORS.md`, query the read-only local paper library (`scripts/query_papers_ro.py`), and write down who takes the other side, why they keep paying after `1`-bar delay and costs, how your rule avoids displacing winning incumbent legs, and why closed dead ends do not already falsify it. If you can't, stop there.
2. **At most two monotonic free parameters for Phase 1 discovery** (at most three for generic direct-account studies). Predict the direction of each one's effect before you run it: a wider stop is hit less often and loses more when it is. Entry windows, filters and exit times count as parameters. Fix everything else.
3. **No look-ahead.** Decide on a bar's close and fill at the next bar's open. Take session ends from the pinned calendar, never from the last bar in the file (and never use pre-2019 `pre_nq` inferred shortened-session endpoints to inform an earlier decision).
4. **Score the money that reaches the owner.** That means after sizing, fees, slippage, margin, payout rules, drawdown limits and tax. Never optimize raw Sharpe or points. In the MNQ pack, payout policy alone moved the yearly estimate by over $2,000 on identical signals. That study still ended `INSUFFICIENT_EVIDENCE`, and a raw Sharpe would have shown no difference at all.
5. **Register every trial before it runs,** in a hash-chained ledger. Crashed runs and dropped ideas count too.
6. **Three-way data firewall (`configs/datasets.json`).** Keep **development (discovery through 2021, frozen validation through 2023)**, **lead-only unseen private examination (`private_exam: 2024-01-01..2026-07-31`)**, and the **sealed single-use holdout veto (`>= 2026-08-01`)** strictly separated. Discovery workers never see later bars or exam outcomes; the sealed holdout opens at most once only after `EXAM_PASS`, reproduction, candidate-specific Gates A/B/C, and written owner approval, and holdout outcomes never flow back to discovery workers.
7. **Research sandboxes can't deploy.** Every research run ends in a checksum-locked registration (`REGISTRATION.md` + `REGISTRATION.sha256`) or written proposal (`HANDOFF_TO_LIVE_OPS.md`). Verified promotion and live rollout proceed separately outside research sandboxes under `AGENTS.md` standing deployment authority (`2026-12-24`).

### What the code enforces, and what it leaves to you

| Rule | The harness | You |
|---|---|---|
| Look-ahead | `lucid_bridge.verify_causality_suite` (via `research_lab.verify_candidate_full` and `private_exam`) probes every distinct `(sleeve_id, side)` pair across chronological quantiles with both future-bar perturbation and NaN truncation; `run_generic_study` checks one arm at one minute | Add a deliberately peeking negative control and six hand-worked trades; for direct-account `run_generic_study`, probe every arm across multiple minutes and NaN-truncated futures |
| Trials | Registers every arm before the run and closes it after, even when the code raises | Register anything you try outside `run_generic_study` |
| Three-way firewall | `load_unadj_train` / `load_nt_backadj_train` check footer bounds through 2021 or 2023 before reading payloads; `load_instrument_bars` refuses `> 2026-07-31` (`data.RESEARCH`); `sandbox.sh` hides `/mnt/data` in `--worker-pack` and masks known post-cutoff files in general mode | Mask custom post-cutoff files via `HARNESS_QUARANTINE_FILES`; keep lead-only `--private-exam` and registered full-history sweeps strictly off discovery workers; open the holdout once |
| Selection | Corrects within-pack / cross-pack arms (Romano-Wolf or BH-FDR via `private_exam.grade_exam_batch`) | Correct across registered studies ([alpha spending](#spend-alpha-across-studies)) and freeze discovery batch membership |
| Costs | Runs all-in fees and fee-plus-slippage separately, so nothing is counted twice | Put honest numbers in the profile |
| Risk | Demands `max_ruin_prob` and `max_outlay` when the baseline is `no_trade` | Choose them before you see a result; check positive delayed `mean`/`delta` separately from `solvency_all_ok` |
| Overnight | Raises, in the engine and in the account | |
| Deployment | Study modes (`quick`/`build`/`sweep`) have no network and hide `~/.ssh` and `~/.config`; synthetic `--mode=agent` mounts zero real-bar parquets while `--mode=agent --dev-train` mounts only the checksummed active pass and hides `README.md` + `registry/private_exam/` | Never run a study outside `sandbox.sh` |
| Reproducibility | Hash-chains the ledger, stores the profile, and resolves/enforces committed `git_sha` (`optimizer.py` rejects unknown or dirty decision code versions) | Commit first and record `dataset_sha256` in `dataset_id` / `REGISTRATION.sha256` |

---

## 2. Instruments

### 2.1 The profile

One JSON file per instrument in [`configs/instruments/`](configs/instruments/), loaded with `load_instrument("ES")`. All 13 keys are required and unknown keys are refused. `schema_version`, `effective_date` and `symbol` identify the file. The rest set the terms:

| Key | Meaning | MNQ | ES | SPY |
|---|---|---:|---:|---:|
| `asset_class` | `futures` or `equities` | futures | futures | equities |
| `calendar_name` | A file in `configs/calendars/` | `cme_equity_index` | `cme_equity_index` | `us_equities_nyse` |
| `tick_size` | Smallest price step | 0.25 | 0.25 | 0.01 |
| `point_value` | Dollars per unit when the price moves 1.00 | 2 | 50 | 1 |
| `fee_per_unit_rt` | Dollars per contract or share, round trip | 1.00 | 4.36 | 0.01 |
| `fee_bps_notional_rt` | Basis points of notional, round trip, half on each side | 0 | 0 | 0.5 |
| `stress_fee_per_unit_rt` | Stressed per-unit round-trip fee for the `stress_fee` run (notional basis points still apply) | 3.30 | 8.00 | 0.02 |
| `default_slippage_ticks` | Whole ticks lost on each market or stop fill | 2 | 1 | 1 |
| `margin_per_unit` | Fixed dollars per contract | 2,200 | 15,000 | 0 |
| `margin_notional_frac` | Margin as a share of notional | 0 | 0 | 0.50 |

One round trip at those defaults, with slippage on both sides:

- **MNQ, 1 contract:** $1.00 fee + 2 ticks × 2 sides × $0.50 = **$3.00**
- **ES, 1 contract:** $4.36 fee + 1 tick × 2 sides × $12.50 = **$29.36**
- **SPY, 100 shares at $600:** $1.00 per-share fee + $3.00 (0.5 bp of $60,000) + $2.00 slippage = **$6.00**

### 2.2 The calendar

Each profile names one pinned calendar in [`configs/calendars/`](configs/calendars/). Minute `m` is the bar that closes `m` minutes after the open, so the first bar is `m = 1`.

| | `cme_equity_index` | `us_equities_nyse` |
|---|---|---|
| Opens | 17:00 CT the evening before | 09:30 ET the same day |
| Full session | 1,380 minutes, to 16:00 CT | 390 minutes, to 16:00 ET |
| First cash bar | `m = 931`, closing 08:31 CT | `m = 1`, closing 09:31 ET, the same instant |
| Early closes (`m`) | 915, 930, 1140 or 1155 | 210 |
| Covers | 2019-05-06 to 2027-12-31 *(2027 holiday/early-close hours provisional pending CME notices)* | 2019-01-02 to 2026-12-31 |

A date outside that range raises an error, so extend the calendar before you test later sessions.

**One calendar never fits every product group.** These are the last bars of three real sessions, Chicago time:

| Date | ES | CL | ZN |
|---|---|---|---|
| 2021-04-02, Good Friday with a payrolls release | 08:15 | closed | 10:15 |
| 2024-07-03, the day before Independence Day | 12:15 | 16:00 | 16:00 |
| 2024-11-29, the day after Thanksgiving | 12:15 | 13:45 | 12:15 |

Give CL the ES calendar and the loader refuses the file on 2024-07-03, because CL traded for another 3 hours 45 minutes. Pin separate calendars for equity indexes, energy and metals, interest rates, grains, and Eurex. Eurex also runs on Berlin time, and Europe and the US change their clocks on different dates.

### 2.3 Futures and equities side by side

| | Futures (CME, CBOT, NYMEX, COMEX, Eurex) | Equities (NYSE, Nasdaq) |
|---|---|---|
| Session | Overnight. The trading date is the day the session ends | Same day, regular hours only |
| Calendar | One per product group | One for both exchanges |
| Tick | Per product: ES 0.25, CL 0.01, ZN 1/64, GC 0.10, NG 0.001 | $0.01 for SPY. Pin it per symbol, with a date |
| Prices to trade on | The contract that really traded, unadjusted | Raw prices |
| Prices for long look-backs | Unadjusted, comparing within one contract | Split-adjusted by ratio, never by adding a constant |
| Survivorship | Contracts expire on schedule. The bias is in choosing products that did well | Low for a broad ETF. Single names need a point-in-time list that includes delisted companies |
| Size | Whole contracts | Whole shares |
| Margin | Fixed dollars per contract | A share of notional, so it moves with the price. A cash account pays 100% |
| Shorting | Same as buying | Margin accounts only. A cash account that allows shorts raises an error. Borrow cost, locates and the short-sale price test aren't modelled |
| Fees | Per contract | Per share, plus basis points of notional |
| US tax | 60% long-term and 40% short-term whatever the holding time (Section 1256) | Held a year or less: ordinary rates. Wash sales aren't modelled |
| Holding period | Intraday only | Intraday only |

### 2.4 Prices are whole ticks

The engine turns every price into a whole number of ticks before it compares anything, because most decimals aren't exact in binary. In Python, `600.18 - 20 * 0.01` is `599.9799999999999`. A bar with a low of exactly 599.98 would miss that stop. In ticks it's 59,998 against 59,998, and the stop is hit.

Ticks of 0.25 and 1/64 are exact in binary, so MNQ, ES and ZN hide this bug. SPY, CL, GC and NG don't.

`load_instrument_bars` refuses unadjusted prices that fall between ticks. Equity bars built from trades can contain sub-penny prints. For those, pass `require_on_tick=False` and the engine rounds to the nearest cent.

### 2.5 Adjusted prices

**Futures.** Back-adjustment shifts old prices by a constant at each roll. Point moves inside a contract survive. Price levels, percentages and notional don't: NinjaTrader's back-adjusted MNQ series sits 283.75 to 3,778.00 points above the contract that traded. The shift changes again at every roll, so the same date has a different price next quarter. Use back-adjusted bars only to match a platform that charts them, and record the file's hash.

**Equities.**

- **Fill on raw prices.** No intraday position crosses a split.
- **Never adjust by adding a constant.** It changes every percentage move and can push old prices below zero. Use split ratios.
- **Never charge an unscaled per-share fee on split-adjusted prices.** After a 10-for-1 split, one old share becomes ten adjusted shares, so a $0.01 fee turns into $0.10: ten times the real cost. The one-cent tick has the same problem. Divide both by the split factor, or price on raw bars and avoid it.

### 2.6 Size, margin and tax

`DirectAccountConfig` takes the smallest of three limits and rounds down to a whole unit: `max_units`, the risk budget divided by the stop's dollar risk, and equity divided by margin. With $50,000 and 1% risk:

| Trade | By risk | By margin | Result |
|---|---:|---:|---|
| ES, 10-point stop | 1 | 3 | 1 contract |
| SPY at $600, $1.00 stop, margin account | 500 | 166 | 100 shares, because `max_units` defaults to 100. Raise it for shares |
| SPY at $600, $1.00 stop, cash account | 500 | 83 | 83 shares |

**Tax** is taken once, on the year's net realized profit. A losing year pays none and earns no credit. Set `tax_rate` yourself, because the default of 0.30 fits nobody in particular. At a 37% ordinary rate and a 20% long-term rate:

- **Futures:** 0.6 × 20% + 0.4 × 37% = **26.8%**. Check that a non-US contract qualifies before you use this for Eurex.
- **Equities:** **37%** on anything held a year or less.
- **Prop-firm payouts:** income from the firm, not a gain on a contract you held. The MNQ pack uses 39%.

These are modelling assumptions. Confirm your own rates with a tax adviser.

### 2.7 Intraday only, for now

Every trade must open and close inside one session. The engine raises on an `exit_m` past `session_end`, and the account raises on any overnight path. Overnight strategies need all of this first:

| Need | Why |
|---|---|
| A dated exit, `exit_day` with `exit_m` | An event carries a single `day` today |
| Financing and borrow per calendar day | Friday to Monday is three days, and a long weekend is four |
| Dividends | Longs receive them, shorts pay them, and the price drops on the ex-date |
| Splits and futures rolls during a hold | Units, stops and targets have to be restated |
| Maintenance margin, marked to market daily | Today margin is checked only at entry, and a loss counts only when the trade closes |
| Overnight gaps | A stop fills at the next session's open, however far away that is |
| Bootstrap edges | Resampled blocks join sessions that never followed each other, so a hold across an edge would exit at a price from another month. Price each trade on real history and resample whole trades, or cut blocks only where the strategy is flat |

### 2.8 Add an instrument

1. Copy the closest profile. Take fees and margin from your own broker, and set `effective_date` to the day you checked them.
2. Reuse a calendar only if the product keeps the same hours on every holiday. Otherwise write a new one from the exchange's notices.
3. Check the calendar against the data. On every date in `early_closes`, the last bar has to match. Then derive the list a second way. `tests/test_data_signals.py` does both for the CME table.
4. Load a slice with `load_instrument_bars`. It raises on a bar after an early close, a bar on a holiday, two bars in one minute, and an unadjusted price off the tick. Fix the calendar or the data, never the check.

---

## 3. Phases

| Phase | You leave with |
|---|---|
| [0. Hypothesis](#phase-0-hypothesis-profile-and-holdout) | A one-page hypothesis, a pinned profile and calendar, a sealed holdout |
| [1. Signal](#phase-1-causal-implementation) | `strategy.py`, with causality and hand-worked trades tested |
| [2. Execution](#phase-2-execution-gates) | Gates A to D, each with a status and a receipt |
| [3. Wrapper](#phase-3-wrapper-and-baseline) | The account, the baseline and the stakes, fixed in writing |
| [4. Study](#phase-4-the-study) | A ledger, a report and a verdict |
| [5. Rollout](#phase-5-review-rollout-and-drift) | Independent reviews, a staged launch and a daily audit |

Every strategy gets its own pack:

```text
packs/<pack>/
├── HYPOTHESIS.md             committed before any backtest
├── strategy.py               generate_events and SLEEVES
├── run_study.py              the run_generic_study call
├── ledger/trials.jsonl       written by the harness, never by hand
├── reports/                  decision reports and gate receipts
└── HANDOFF_TO_LIVE_OPS.md    the proposal, if there is one
```

### Phase 0. Hypothesis, profile and holdout

**Enter with** an idea and no backtest.

**1. Write `HYPOTHESIS.md`.** One page:

| Field | What to write |
|---|---|
| Mechanism | Who pays you, and why they keep paying |
| Instrument | Profile, session window and holding time |
| Parameters | At most three, each with its grid values and the direction you expect |
| Falsifier | The result that would make you drop the idea |
| Already seen | Every dataset this idea or its ancestors were tested on |
| Stakes | `delta_min`, wrapper, baseline, `max_ruin_prob`, `max_outlay` |
| Holdout | The cutoff, and every file that holds bars after it |

**2. Pin the profile and calendar** ([2.8](#28-add-an-instrument)).

**3. Respect the three-way firewall (`configs/datasets.json`).**
- **Development** uses 2019 as warm-up and 2020–2021 for discovery with earlier NQ for comparison. Only a host-verified freeze opens 2022–2023 validation once. Follow the appendix for exact commands.
- **Private unseen examination (`private_exam`):** `2024-01-01 .. 2026-07-31` (`harness.private_exam.run_private_exam` inside lead-only `sandbox.sh --mode=sweep --phase phase1 --private-exam`). Never open `2024+` during Phase-1 discovery.
- **Sealed holdout veto:** `>= 2026-08-01T00:00:00Z` (`data.RESEARCH = ('2026-07-31', '2026-08-01T00:00:00Z')`), strictly quarantined until lead-approved single-use unlock.

**4. Cut a development slice, once (physically byte-bounded; check `>= 255 GiB` free on `/mnt/data` first).** Never load a full post-cutoff file into pandas and filter in memory (note `extract_nt_backadj_dev` loads full Parquet into pandas and is NOT byte-bounded for mixed-horizon raw files). Use `harness.data.extract_instrument_dev(...)`, which reads Parquet files via exact trailer/footer metadata plus wholly pre-cutoff row groups only (refusing mixed row groups without touching payload bytes) and reads ordered CSVs unbuffered by timestamp prefix only (stopping before a single post-cutoff OHLCV byte). Publish pre-staged Phase-3 slices (`MES`, `MGC`) strictly into isolated `$HARNESS_STATE/data/phase3/` with their own `MANIFEST.sha256` so active Phase-1 `$HARNESS_STATE/data/MANIFEST.sha256` and `Phase1Registry` provenance remain byte-identical:

```bash
# Exact executable staging recipe (run from research-harness/ with HARNESS_STATE set and >= 255 GiB free on /mnt/data):
# Sources MES canonically from `/mnt/data/market-data/local/` and dormant MGC from BACKTESTS_DIR legacy replication CSV.
(
set -euo pipefail
avail_bytes=$(df -B1 --output=avail /mnt/data | tail -n 1 | tr -dc '0-9')
(( avail_bytes >= 255 * 1024 * 1024 * 1024 )) || { echo "ERROR: /mnt/data free ${avail_bytes} B < 255 GiB hub floor" >&2; exit 2; }
export HARNESS_STATE="${HARNESS_STATE:?must set HARNESS_STATE}"
HUB_DIR="${MARKET_DATA_HUB:-${MARKET_DATA_ROOT:-/mnt/data/market-data}/local}"
BACKTESTS_DIR="${HARNESS_BACKTESTS_DIR:-/mnt/data/ats-strategies-backtests}"
ALLOW_MES_CSV="$HUB_DIR/futures/ninjatrader-1m/bars/MES_Minute1_20190505.csv"
ALLOW_MGC_CSV="$BACKTESTS_DIR/2026-11-24-replication/_data/MGC_1min.csv"
P1_MANIFEST="$HARNESS_STATE/data/MANIFEST.sha256"
[[ -r "$P1_MANIFEST" ]] || { echo "ERROR: required starting Phase 1 MANIFEST.sha256 not readable: $P1_MANIFEST" >&2; exit 2; }
P1_BEFORE=$(sha256sum "$P1_MANIFEST" | awk '{print $1}')

Q_LIST=()
EXCH_LIST=()
shopt -s nullglob
for f in \
  "$HUB_DIR"/futures/ninjatrader-1m/bars/*_m1.parquet \
  "$HUB_DIR"/futures/ninjatrader-1m/bars/*_Minute1_*.csv \
  "$BACKTESTS_DIR"/2026-11-24-replication/_data/*_1min.csv
do
  [[ "$f" == "$ALLOW_MES_CSV" || "$f" == "$ALLOW_MGC_CSV" ]] && continue
  Q_LIST+=("$f")
done
for ef in "$HUB_DIR"/futures/cme-1s/*/*2026-08-01*; do
  [[ -f "$ef" ]] && EXCH_LIST+=("$ef")
done
shopt -u nullglob
(( ${#Q_LIST[@]} == 41 )) || { echo "ERROR: expected 41 masked raw files, got ${#Q_LIST[@]}" >&2; exit 2; }
(( ${#EXCH_LIST[@]} > 0 )) || { echo "ERROR: expected host dated exchange files to verify" >&2; exit 2; }
export HARNESS_QUARANTINE_FILES EXCH_MASKED_FILES
HARNESS_QUARANTINE_FILES=$(IFS=:; echo "${Q_LIST[*]}")
EXCH_MASKED_FILES=$(IFS=:; echo "${EXCH_LIST[*]}")

stage=$(mktemp -d /tmp/phase3.XXXXXXXX)
trap 'rm -rf -- "$stage"' EXIT
HARNESS_STATE="$stage" scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B - <<'PY'
import os, stat
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.parquet as pq
from harness.data import BACKTESTS_ROOT, MARKET_DATA_HUB, RESEARCH, QUARANTINE_START, STATE_ROOT, _closed_local_trading_days, extract_instrument_dev, load_instrument_bars
from harness.instruments import load_calendar, load_instrument

masked_paths = [p for p in os.environ["HARNESS_QUARANTINE_FILES"].split(":") if p]
assert len(masked_paths) == 41, f"expected 41 masked raw files, got {len(masked_paths)}"
for p in masked_paths:
    assert stat.S_ISCHR(os.stat(p).st_mode), f"raw file not masked: {p}"
derived = MARKET_DATA_HUB / "futures" / "databento" / "derived"
for name in ("es_session_volume_2010_20261028.parquet", "mes_session_volume_2010_20261028.parquet",
             "mnq_session_volume_2010_20261028.parquet", "nq_session_volume_2010_20261028.parquet"):
    dp = derived / name
    assert stat.S_ISCHR(os.stat(dp).st_mode), f"derived file not masked: {dp}"
exch_paths = [p for p in os.environ["EXCH_MASKED_FILES"].split(":") if p]
assert len(exch_paths) > 0, "expected host-enumerated dated exchange paths"
for ep in exch_paths:
    assert stat.S_ISCHR(os.stat(ep).st_mode), f"dated exchange file not masked: {ep}"

p3 = STATE_ROOT / "data" / "phase3"
manifest = p3 / "MANIFEST.sha256"
specs = [
    (MARKET_DATA_HUB / "futures/ninjatrader-1m/bars/MES_Minute1_20190505.csv", "MES", p3 / "mes_nt_backadj_dev_2019_20260731.parquet", "time", "close", "back_adjusted", "time", 2536843, 1866),
    (MARKET_DATA_HUB / "futures/cme-1s/ohlcv_1m/MES_v0_ohlcv_1m_2025-05-20_to_2026-07-31.parquet", "MES", p3 / "mes_unadj_dev_2025_20260731.parquet", "ts_sec", "open", "unadjusted", "ts", 426243, 312),
    (BACKTESTS_ROOT / "2026-11-24-replication/_data/MGC_1min.csv", "MGC", p3 / "mgc_nt_backadj_dev_2023_20260731.parquet", "time", "close", "back_adjusted", "time", 1134031, 831),
]
cutoff_day = np.datetime64(RESEARCH[0]).astype(np.int64)
expected_names = set()
for src, sym, out, tcol, tmode, padj, out_tcol, exp_rows, exp_sess in specs:
    expected_names.add(out.name)
    res = extract_instrument_dev(src, sym, out, time_col=tcol, timestamp_mode=tmode, price_adjustment=padj, manifest_path=manifest)
    assert (res["rows"], res["sessions"]) == (exp_rows, exp_sess), (sym, res)
    inst = load_instrument(sym)
    cal = load_calendar(inst.calendar_name)
    # 1. Unfiltered persisted timestamp & trading-date proof across EVERY persisted row:
    raw_ts = pq.read_table(out, columns=[out_tcol]).to_pandas()[out_tcol]
    assert len(raw_ts) == exp_rows
    stamps = pd.DatetimeIndex(pd.to_datetime(raw_ts))
    stamps_tz = stamps.tz_localize(cal.zoneinfo(), ambiguous="NaT") if stamps.tz is None else stamps
    assert not stamps_tz.isna().any()
    assert stamps_tz.tz_convert("UTC").max() < QUARANTINE_START
    closed_local = (stamps_tz + pd.Timedelta(seconds=60 if tmode == "open" else 0)).tz_convert(cal.zoneinfo()).tz_localize(None)
    persisted_days = _closed_local_trading_days(closed_local, cal)
    assert int(persisted_days.max()) <= int(cutoff_day), f"{out.name}: persisted trading date exceeds {RESEARCH[0]}"
    # 2. Full research-horizon loader & calendar validation:
    grid = load_instrument_bars(out, inst, time_col=out_tcol, timestamp_mode=tmode, horizon="research", price_adjustment=padj)
    assert len(grid.dates) == exp_sess and max(grid.dates) <= RESEARCH[0]

lines = [ln.strip() for ln in manifest.read_text(encoding="utf-8").splitlines() if ln.strip()]
actual_names = {ln.split()[-1] for ln in lines}
assert len(lines) == 3 and actual_names == expected_names, f"unexpected manifest entries: {lines}"
PY

(cd "$stage/data/phase3" && sha256sum -c --strict MANIFEST.sha256)
P1_AFTER=$(sha256sum "$P1_MANIFEST" | awk '{print $1}')
[[ "$P1_AFTER" == "$P1_BEFORE" ]] || { echo "ERROR: Phase 1 MANIFEST.sha256 mutated!" >&2; exit 1; }
mkdir -p "$HARNESS_STATE/data/phase3"
mv "$stage/data/phase3/"*.parquet "$stage/data/phase3/MANIFEST.sha256" "$HARNESS_STATE/data/phase3/"
echo "PHASE3_STAGING_OK"
)
```

General quick and ordinary sweep runs hide the raw market roots, independent hubs, external equity and futures link targets, per-future files and legacy `MNQ_m1.parquet`. Only authorized build operations may use raw bars for extraction or `load_nt_backadj("parity")`. Research loaders require staged files and reject out-of-range or unverifiable Parquet footer bounds before reading payloads.

**5. Mask everything after the cutoff,** including the raw file you just cut from. Separate the paths with colons. A masked file shows up as a device, which is what `test -c` checks:

```bash
export HARNESS_QUARANTINE_FILES=/path/to/ES_m1.parquet:/path/to/ES_holdout.parquet
scripts/sandbox.sh --mode=quick -- test -c /path/to/ES_m1.parquet && echo masked
```

**6. Be honest about what's been seen.** Earlier studies used the whole 18-future archive, from May 2019 through 2026-12-08: ES, MES, NQ, MNQ, CL, NG, ZC, ZT, ZF, ZN, TN, ZB, UB, ZQ, FESX, FGBL, FGBM and FGBS. For any strategy that descends from them, all of it is retrospective development data, including the months after the cutoff. Masking a file stops your study from reading it. It doesn't undo a study that already did. For those strategies, only forward data is clean evidence.

**Exit gate**

- [ ] `HYPOTHESIS.md` is committed, with no result in it
- [ ] The slice loads through `load_instrument_bars` without an error, and its SHA-256 is recorded
- [ ] Every file that holds bars after the cutoff prints `masked`

### Phase 1. Causal implementation

**Enter with** a passed Phase 0.

**The generic callback** returns one `int64` row per decision, in the order of `optimizer.GENERIC_EVENT_COLUMNS`:

```python
import numpy as np
from harness.optimizer import GENERIC_EVENT_COLUMNS

SLEEVES = {1: "MY_SLEEVE"}

def generate_events(grid, instrument, params):
    events = []
    for day, session_end in enumerate(grid.session_end):
        ...  # read bars up to minute m and decide at its close
        events.append((day, m, 1, side, stop_ticks, target_ticks, exit_m))
    return np.asarray(events, dtype=np.int64).reshape(-1, len(GENERIC_EVENT_COLUMNS))
```

| Column | Meaning |
|---|---|
| `day` | Row of the grid, not a date |
| `dec_m` | The minute whose close made the decision |
| `sleeve` | A code from `SLEEVES`, 1 or higher |
| `side` | 1 for long, -1 for short |
| `stop_ticks` | Whole ticks from the slip-adjusted entry anchor (unshifted under `half_edge`). Generic direct accounts skip `0`; Phase-1 LucidPro requires `stop_ticks >= 1` (`>= 2` for generic evaluation entries, since `fleet_sim.py` skips `1`-tick eval stops) |
| `target_ticks` | Whole ticks from the slip-adjusted entry anchor (unshifted under `half_edge` for fixed strategy targets; prop-firm dynamic evaluation pass-line / daily-cap ceilings anchor to the shifted fill clamped by any finite `target_ticks`). 0 means no strategy target |
| `exit_m` | Scheduled close minute. Direct accounts allow `0` (session close); Phase-1 LucidPro requires explicit `1 <= dec_m < exit_m <= min(1365, session_end)`. On generic sleeves, a missing (`NaN`) bar at `exit_m < hard_cap` rolls causally forward to the first finite bar in `(exit_m, hard_cap]` |

Optional 10-column extended contract (`optimizer.EXTENDED_GENERIC_EVENT_COLUMNS`) appends three non-negative integer columns (7-column arrays default to `(0, 0, 10000)` with bit-exact identical behavior):

| Optional Column | Meaning |
|---|---|
| `be_trigger_ticks` | Whole ticks (`>= 0`, `0` = off). Once a completed bar closes at least `be_trigger_ticks` beyond the unshifted entry anchor, the stop ratchets to breakeven (`anchor`) strictly starting on bar `m + 1` (NinjaTrader 8 `Calculate.OnBarClose` `ChangeOrder` parity; never intrabar). |
| `trail_ticks` | Whole ticks (`>= 0`, `0` = off). Strictly bar-close trailing stop `trail_ticks` behind the favorable peak completed bar close since entry, taking effect on bar `m + 1` and never loosening (guaranteeing the updated stop stays strictly on the valid side of the closing price for NinjaTrader 8 `ChangeOrder` parity). When `be_trigger_ticks > 0`, trailing arms only once `be_trigger_ticks` is reached; when `be_trigger_ticks == 0`, trailing runs continuously from the first completed bar close. |
| `risk_scale_bps` | Integer in `1..10000` (`10000` = `1.00x`). Scales per-trade risk sizing strictly downward (`<= 1.0x`) for volatility-managed or conviction-weighted sizing without altering firm drawdown or payout policies. |

[`packs/example_orb/strategy.py`](packs/example_orb/strategy.py) (`generate_orb_events`) is a compact generic example that runs unchanged on ES, MNQ and SPY (when adapting it for Phase 1 `strategy-research`, export `generate_events`, `MODE`, `EVAL_MODE`, `PARAM_GRID`, positive `stop_ticks >= 1`, and explicit `exit_m <= min(1365, session_end)`).

### Native execution and account roles

For Phase 1, define both callbacks in the same checksum-locked `strategy.py` with `MODE = "composite"`. Use `generate_events` for generic additions, returning an empty `(0, 7)` integer array if there are none. The optional callback below changes one native bracket. For discovery pass `private_exam.load_strategy_bytes(pack, strategy_sha256).generate_events` to the research helpers so they also see the native callback and fixed fill settings.

```python
MAX_FILLS_PER_DAY = 1
FILL_SLEEVES = (2, 3)

def modify_native_events(grid, A, eo_inc, E_inc, params):
    return {tuple(row[:4]): {"target_ticks": params["target"]}
            for row in E_inc if row[2] == 2}
```

- Key decisions by `(day, dec_m, sleeve, side)`. Omit unchanged events. Drop with `{"keep": False}` alone. A kept event may override positive integer `stop_ticks`, `target_ticks`, a decision minute `dec_m < exit_m < min(1365, session_end)` and downward `risk_scale_bps` in `1..10000`. Never mutate inputs. Resolve VBreak2 defaults with `_native_ticks` first. Preserve column 6 raw risk, native yardstick sizing, the timed exit on the next available open, and fractional entry, timed and stop slippage by sleeve. Keep half-edge history causal and separate for each source.
- `max_fills_per_day=0` means unlimited. A positive cap with `FILL_SLEEVES=()` counts every actual positive-size fill on that account. A nonempty tuple shares one daily count among those final sleeve codes only. VORB and VBreak2 are 2 and 3. Composite generic codes add 3 to the submitted code. Standalone codes stay unchanged.
- Probe future price perturbations and truncated futures on both feeds for each sleeve and side, including dropped native decisions. Delay new entries one bar against unchanged stock. For retained native entries under a modifier or matched standalone entries, also delay both complete tapes one bar and require positive cash and improvement over delayed stock.
- `check_cross_account_hedging` checks signed intervals from actual account replay, including fresh and continuing evaluations and funded accounts. Even a common tape can produce different fills or exit times. Opposite signs on a shared entry or exit bar count as overlap. A confirmed overlap rejects the arm. An unverifiable interval stops scoring. Require `zero_cross_account_hedging` in the receipt and private exam marks.

| Role | `EVAL_MODE` | Evaluation | Funded |
|---|---|---|---|
| V00 | stock control | Stock | Stock |
| V10 | `challenger_eval_only` | Challenger | Stock |
| V01 | `incumbent_v48` | Stock | Challenger |
| V11 | `same` | Challenger | Challenger |

For a fixed challenger evaluation override, export `EVAL_RISK_SCALE_BPS = 5000` in `strategy.py` for half risk. The public `eval_risk_scale_bps` accepts an integer from 1 through 10000 or `None` to inherit event sizing. Zero is reserved for the compiled engine. V10 and V11 replace the event scale on all native and generic challenger evaluation trades before integer contract sizing, including cached first days and continuing evaluations. V00 and V01 preserve stock evaluations. Funded trades retain their own scale in every role. Check actual filled quantities and overlapping intervals after sizing. Measured replay uses the combined simultaneous total for the 1–5, 6–19 and 20–40 contract tiers.

Carry the exact `execution_config` through plateau tests, freeze, receipt, registration, private exam, reservation, ledger, report and deployment cost replay. Omitting the override preserves all 23 single-path and batch outputs. An explicit 10000 requests full evaluation risk even when a trade's event scale is lower.

Use `research_lab.role_attribution_report` only for diagnosis. Evaluation contributes V10 − V00, funded contributes V01 − V00 and interaction is V11 − V10 − V01 + V00. Score only the frozen role for admission. Inspect all 23 fleet means, passes divided by resolved evaluations (`None` if none resolved), passes per simulated slot-year, and joint ruin frequencies before and after first approval. Track bank settlement separately. Review the 21 paired starts with dates, cash, deltas and percentiles, plus rolling 252-session dispersion. Annual one-micro diagnostics use the complete challenger tape at base prices with its daily fill limits, even when only evaluations use the challenger. In `one_micro_report`, drawdown starts at zero and includes opening losses. Compare weighted returns to `unit_r_per_year`, `unit_sum_r` and `unit_mean_r`.

**How the engine fills**

- **Entry:** the open of the next bar after `dec_m`, plus slippage. Without a later bar there's no trade.
- **Stop and target:** measured from the slip-adjusted execution fill (`open + side * slippage`); during the `half_edge` stress test, stops and fixed strategy targets (direct accounts, funded accounts, and finite strategy native targets on evaluations) stay anchored to that unshifted price so `half_edge` deducts the full causal shift without shrinking stops or letting fixed targets escape, while dynamic prop-firm evaluation pass-line and daily-cap ceilings (`$3,025` / `$3,035` / `$875`) sit at the shifted entry plus the sized goal (clamped by any finite unshifted strategy target) so evaluations require the extra causal shift distance without stalling below the pass line. The entry bar itself can already hit them.
- **Stop:** fills at the stop price, or at the open if the bar opens beyond it, plus slippage. Gap losses are never capped.
- **Target:** a limit order. Price has to trade one tick through it. It gets no slippage and no price improvement.
- **Both in one bar:** generic brackets and changed native stops or targets count the stop first except in `target_first`. Unchanged Phase 1 native brackets retain the incumbent directional rule in every scenario.
- **Timed exit:** the bar's close, plus slippage.
- **Overlap:** the direct account holds one position at a time and skips decisions made while it's open.

**Loading bars.** The file needs a time column plus `open`, `high`, `low`, `close` and `volume`:

```python
spy = load_instrument("SPY")
grid = load_instrument_bars("spy_1m_dev.parquet", spy, time_col="ts", timestamp_mode="open", require_on_tick=False)
```

- `timestamp_mode="open"` is for vendors that stamp the start of a bar, such as Databento. `"close"` is for platforms that stamp the end, such as NinjaTrader. Read an open stamp as a close and you see every bar a minute early, which is look-ahead.
- A stamp without a time zone is read as the calendar's local time.
- Filter extended hours out of equity files first. On a half-day, after-hours bars fall inside the regular 390 minutes and the loader refuses the file.

**Test causality & Phase-1 verification.** For Phase-1 LucidPro MNQ strategies, use `scout_pass1` in a claimed worker and request the complete grid for host verification. For single-arm host diagnostics, run `harness.research_lab.verify_candidate_full` (which invokes `lucid_bridge.verify_causality_suite` across **both feeds**, probing every distinct `(sleeve_id, side)` pair at five chronological quantiles with BOTH future-bar perturbations and NaN future truncation, plus the two-part fair `+1`-bar delayed-entry check — `delay_base` and `delay_symmetric` — and 3-seed `L21`/`L63` solvency; always assert positive delayed `mean` and `delta` on both feeds separately from `solvency_all_ok`, which checks ruin and outlay only). For generic direct-account strategies, probe `assert_causal_strategy` across multiple days/minutes plus NaN future truncation:

```python
for day, m in probes:
    assert_causal_strategy(grid, spec, generate_events, params, probe_day=day, probe_m=m)
```

It moves later bars but doesn't remove them, so a strategy that checks whether a later bar exists gets through. This catches it:

```python
from copy import deepcopy

def prefix(events, day, m):
    return events[(events[:, 0] < day) | ((events[:, 0] == day) & (events[:, 1] <= m))]

cut = deepcopy(grid)
for bars in (cut.O, cut.H, cut.L, cut.C, cut.V):
    bars[day, m + 1:] = bars[day + 1:] = np.nan
np.testing.assert_array_equal(prefix(generate_events(cut, spec, params), day, m),
                              prefix(generate_events(grid, spec, params), day, m))
```

**Work six trades out by hand,** then assert the engine agrees: a target, a stop, a gap through the stop, a bar that touches both, a timed exit, and a half-day. For example, ES long with an 8-tick stop, a 16-tick target and one tick of slippage. The next bar opens at 5,000.00 and falls to 4,998.00. The fill is 5,000.25, the stop is 4,998.25 and the exit is 4,998.00. That's -2.25 points, or -$112.50, and -$116.86 after the $4.36 fee.

**Exit gate**

- [ ] Causality holds for every arm at five or more probes, and once with the later bars removed
- [ ] A deliberately peeking version of the strategy fails the same test
- [ ] The six hand-worked trades pass

### Phase 2. Execution gates

**Enter with** a passed Phase 1.

A backtest is only useful if production would have made the same trades at prices you could get. Four gates check that. Each reports `PASS`, `FAIL`, `BLOCKED_…` or `UNCALIBRATED`, and has a receipt in `reports/`.

| Gate | Question | `PASS` means |
|---|---|---|
| **A. Offline parity** | Does the Python engine match the production code on the same bars? | 0 differences in every field of every trade |
| **B. Platform parity** | Does the real platform match too? | 0 differences against its own export, with every fill inside its bar's `[low, high]` |
| **C. Bars and clocks** | Are the inputs right? | Clock changes, half-days and missing bars are tested, and a second feed is compared |
| **D. Costs** | What does a fill cost? | A cost ladder built from quotes known at the time, confirmed by 30 live fills |

**Gate A.** Copy the production source without changing a byte and record its hash. Replay it offline over the bars the Python engine used, and compare the two trade lists.

- **NinjaTrader 8:** compile the C# against a stub, as [`scripts/run_csharp_parity.sh`](scripts/run_csharp_parity.sh) does. Its targets are the MNQ pack's strategies, so a new strategy needs its own.
- **A broker API:** run the live order code against a stub broker that serves the same bars.
- **Comparing:** `gate_b_verify.compare_trade_csvs` checks 14 columns. Write a constant on both sides for any your strategy doesn't use.
- **A negative test:** include a run that has to fail, and check that it does.

The MNQ pack's Gate A found 0 differences in 373,760 fields.

**Gate B.** Export the platform's own trades and, in the same session, the exact bars it used. Replay the offline driver on those bars. `verify_bar_trade_linkage` checks that every fill sits inside its bar. Use a demo machine, and confirm before and after that it has no enabled strategies, open positions, working orders or live accounts. With a broker API, record a paper session instead: the bars the bot saw, its orders and its fills.

**Gate C.**

- Test both clock changes, every kind of half-day, and the first and last minute of a session.
- List incomplete sessions and drop them by date (`drop=`) before any indicator sees them.
- Run the strategy on a second feed and count how often minute and side agree. On MNQ, the sleeve that depends on one opening price agreed on 93.4% of shared signal days (1,380 of 1,477). The one that depends on the previous day's range agreed on 99.2% (1,173 of 1,182).

**Gate D.**

- Use only quotes that existed at your decision time plus latency. One-second quote bars fail this: in the MNQ check, the bucket held a later quote on 95 of 96 entries.
- Trades that share an exchange timestamp repeat one snapshot. Subtract the whole burst from the displayed size before you fill.
- If your order is bigger than what's left, tag it `unmodelable_without_MBP10`, meaning you'd need level-2 depth to price it. Never invent a price.
- Keep two cost tracks and never add them together. **Track 1** is one all-in dollar figure (`stress_fee`). **Track 2** is the real fee plus slippage ticks (`slippage_1x` and `slippage_2x`).
- For each deployment and mode separately, the status stays `UNCALIBRATED` until there are 30 distinct verified live fills (published strictly in 30-signal batches with pooled `entry`/`exit` slippage — preferring model-relative `exitVsExpectedTicks` when finite, falling back to `exitSlipTicks` — `>= 10` finite contributors per slot and size bucket with single-snapshot complementary suppression, and clock-bounded `<= 50 ms` fill latency; raw drift files are masked to `/dev/null` in sandboxes). Split fills of one order count once. Broker-simulated evaluation/funded fills and real-money live fills MUST NEVER be pooled together: the private daily and cumulative reports track two independent counters. Only matching post-freeze fills with verified provenance count.

`harness.tbbo` does this for MNQ from January to May 2026. `query_causal_quote` is reusable, but the file paths, dates and symbols aren't.

**Ambiguous bars.** A minute bar can touch both the stop and the target without showing which came first. For generic brackets and changed native stops or targets, the headline assumes stop first and `target_first` assumes the opposite. The runner checks that `target_first` still makes money and does not trail the baseline. The rest is yours: if the decision would change between the two, minute bars can't settle it. Record `INSUFFICIENT_EVIDENCE` and replay those bars on one-second data.

**Exit gate**

- [ ] Gates A and C are `PASS`
- [ ] Gate B is `PASS`, or blocked with the reason written down
- [ ] Gate D has a cost ladder, and its status is recorded

There's one exception. If no production version exists yet, Gate A is blocked, not passed. You can still go on through Phase 4 to find out whether the strategy is worth porting, but you can't unlock the Phase-1 holdout (`registry.unlock_holdout`) until candidate-specific Gates A, B, and C all pass.

### Phase 3. Wrapper and baseline

**Enter with** a passed Phase 2.

**Pick the wrapper that will really hold the money.**

| | Direct account | Prop firm |
|---|---|---|
| Code | `account.DirectAccountConfig` | `prop_bridge.run_prop_study` with `fleet_sim.FleetPolicy` or `mffu_sim.MffuPolicy` |
| Money in and out | Your capital, compounding within each year | Evaluation fees out, payouts in |
| Works for | Any profile | Approved MNQ, MES and MGC combinations |
| Settings | Capital, risk per trade, `max_units`, margin or cash, tax, drawdown limit | [`configs/firms/`](configs/firms/), slots, payout policy |

Active strategy research is locked exclusively to **Phase 1 LucidPro `$50K` (`DLL_OFF`) MNQ** (`2026-12-24`); Phase 2 and Phase 3 infrastructure below remains pre-staged and dormant in code until explicit owner pivot. Mission numbers are independent of the six steps in this playbook.

- **Phase 1 (active sole focus):** uses `lucid_bridge.run_phase1_lucid_study` on five LucidPro MNQ accounts (incumbent descendants under `mnq_incumbent`). **Phase 2 (pre-staged / dormant):** uses `prop_bridge.run_prop_study` on five BoxcarPrime, ten combined, or three MyFundedFutures MNQ accounts (including genuinely independent `s = 1` standalone MNQ families once independent ancestry is established before registration). Require the same arm to beat the unchanged incumbent and no trade.
- **Phase 3 (pre-staged / dormant):** uses standalone MES or MGC on one of those individual firms. Compare to no trade and report non-overlapping executed trades aligned with MNQ by trading date. Do not combine instruments into a portfolio.
- Use whole ticks for generic brackets and fills. Screen calendar endpoints and required minutes before indicators. Cap exits at the earliest schedule, session end, firm deadline or news flatten time. MyFundedFutures v3 uses minute 1325, with funded entries blocked six minutes before major releases and flattening five minutes before.
- Use absolute point shifts (`relative_half_edge=False`) and level-independent rules on back-adjusted feeds. Keep discovery through 2021 and frozen validation through 2023. The lead-only private examination scores `2024-01-01..2026-07-31` once locked (`harness.private_exam`). Downstream registered Phase-1/2/3 studies preregister two eras, 2020–2023 and 2024 through July 2026 for MNQ and MES, or May 14, 2023 through 2024 and 2025 through July 2026 for MGC. Screen and warm each feed independently before aligning MES confirmation dates.

Keep statistical verdicts separate from evidence coverage. Only `FULL_DUAL_FEED` can support an actionable `CHANGE`. MES has `PROVISIONAL_PARTIAL_CONFIRMATION` on common dates from 2025-05-21 through 2026-07-31. MGC has `PROVISIONAL_SINGLE_FEED`. Missing historical news (`PROVISIONAL_INCOMPLETE_NEWS`) and unverified transfers (`EXPLORATORY_TRANSFER`) also veto action. Report `KEEP` and `INSUFFICIENT_EVIDENCE` unchanged.

**Know what the direct account leaves out.**

- Drawdown and ruin are measured when trades close. An open loss doesn't count until then.
- Margin is checked at entry. There are no margin calls.
- When closed-trade drawdown reaches `max_drawdown_frac` (25% by default), that path is ruined and stops trading.

**Pick the baseline.**

| You're testing | `baseline_key` | It must beat |
|---|---|---|
| A new strategy | `"no_trade"` | Doing nothing, within absolute caps: `max_ruin_prob` and `max_outlay` |
| A change to a running strategy | Two runs: `"no_trade"` with the incumbent as one of the arms, then the incumbent's own key | Both, by the **same challenger arm**. Beating a losing incumbent isn't an edge, and two different winners don't combine |

**Set `delta_min`,** the smallest yearly after-tax gain that would pay for the work and the risk. The MNQ pack used $100 per account for a free, reversible setting and $250 for one that needed new code.

**Exit gate**

- [ ] Wrapper, baseline, `delta_min`, `max_ruin_prob` and `max_outlay` are in `HYPOTHESIS.md`, committed before the first run

### Phase 4. The study

**Enter with** a passed Phase 3.

#### Start a fresh ledger

Each pack has its own at `packs/<pack>/ledger/trials.jsonl`. `run_generic_study` creates it with `seed_prior_trials(prior_trials={})`.

Always pass a path to `TrialLedger` and an argument to `seed_prior_trials`. Both default to the MNQ pack, and its 36,380 earlier trials aren't yours.

If your own idea has been searched before, seed that count before the first run. The runner keeps an existing first row:

```python
TrialLedger("packs/mes_orb/ledger/trials.jsonl").seed_prior_trials(prior_trials={"earlier MES sweep": 240})
```

#### Run it

For prop studies use the [phase launch instructions](README.md#concurrent-prop-studies). Bind the full design and actual file hashes before scoring, including at most two monotonic parameters and four arms. Use 252 sessions, both 21- and 63-session blocks and `B >= max(1000, 10*s*(s+1))`. Check the one-gibibyte index limit before admission.

Save this illustrative direct-account example (for dormant Phase 3 / direct-account onboarding when authorized) as `packs/mes_orb/run_study.py` and commit it before running its worker.

```python
import os
from itertools import product

from harness.account import DirectAccountConfig
from harness.data import STATE_ROOT, load_instrument_bars
from harness.datasets import verified_dataset_hashes
from harness.instruments import load_instrument
from harness.optimizer import run_generic_study
from packs.example_orb.strategy import SLEEVES, generate_orb_events

mes = load_instrument("MES")
feed = "phase3/mes_nt_backadj_dev_2019_20260731.parquet"
digest = verified_dataset_hashes("phase3")[feed]
grid = load_instrument_bars(STATE_ROOT / "data" / feed, mes, time_col="time", timestamp_mode="close",
                            price_adjustment="back_adjusted", dataset_id=f"{feed}@{digest}")

ranges, targets = (15, 30), (1.0, 2.0, 3.0)
arms = {f"or{r}_t{t:g}": {"or_minutes": r, "target_mult": t} for r, t in product(ranges, targets)}
layout = [[f"or{r}_t{t:g}" for t in targets] for r in ranges]

result = run_generic_study(
    f"mes_orb-s1-{os.environ['HARNESS_CODE_VERSION']}", grid, mes, generate_orb_events, SLEEVES, arms, layout,
    baseline_key="no_trade", max_ruin_prob=0.02, max_outlay=15_000.0, delta_min=5_000.0,
    account_cfg=DirectAccountConfig(opening_capital=100_000.0, max_units=2, tax_rate=0.268),
    eras={"2020-2023": ("2020-05-26", "2023-12-31"), "2024-2026": ("2024-01-01", "2026-07-31")},
    warmup_end_date="2020-05-26", B=1000,
    relative_half_edge=False,  # percentages are wrong on back-adjusted prices
    ledger_path="packs/mes_orb/ledger/trials.jsonl", report_out="packs/mes_orb/reports/mes_orb-s1.md")
print(result["verdict"], result["lead"], result["ledger_head"])
```

```bash
scripts/sandbox.sh --mode=sweep --phase phase3 --worker-pack mes_orb --code-version "$(git rev-parse HEAD)" \
  -- env PYTHONPATH=src:. python3 -B packs/mes_orb/run_study.py
```

Then commit the ledger and the report together, with `ledger_head` in the commit message. The chain exposes edited rows, but only a hash stored elsewhere exposes rows cut from the end.

- `B` defaults to 200. Use 1,000 for a decision.
- Use at least two eras, each a year or longer. Every era has to pass on its own.
- Multi-arm layouts require neighbours in `grid_layout`. Only the [locked Phase 1 route](#reserve-the-locked-study) can substitute verified development evidence for a single cell.
- If you have a second feed, pass it as `secondary_grid`. Add `require_secondary=True` to rule out a `CHANGE` without it.
- To check that the plumbing works, use synthetic bars and a throwaway ledger. Every run on real bars counts.
- A run that's killed, by the time limit for example, leaves its trials open. Close each one with `complete(trial_id, {}, "FAILED", status="FAILED")` before you rerun.

#### What the runner does

1. Checks causality and the holdout, then registers every arm.
2. Prices each arm in six separate runs. All but `base` are stress tests:

   | Run | What changes |
   |---|---|
   | `base` | Nothing. The profile's fees, no slippage |
   | `half_edge` | Entries get worse by half the average gain per trade so far (rounded to whole ticks), using earlier sessions only, while stops and fixed strategy targets stay anchored to the unshifted opening price and prop-firm dynamic evaluation ceilings require the extra causal shift distance clamped by any unshifted strategy native target (leaving `slippage_1x`/`slippage_2x` fill-anchored). The report gives the realized haircut |
   | `stress_fee` | The all-in stress fee replaces the per-unit fee |
   | `slippage_1x`, `slippage_2x` | One and two times the profile's slippage |
   | `target_first` | A bar that touches both counts as a win |

   For MNQ prop-firm lifecycle studies, diagnostic Jan–May 2026 pre-holdout tick-archive per-leg slippage scenarios are reported alongside `base` without modifying preregistered stress gates (`stats.STRESSES` / `lucid_bridge.MANDATORY_STRESSES`) or live Gate D calibration: `studies.py` Q1/Q2 policy studies run `measured_1` and `measured_6`, Q3 adds the VORB-entry 95% CI sensitivity rungs (`measured_1_vorb_low`, `measured_1_vorb_high`), and `lucid_bridge.py` runs `measured_1` only (applying VBreak2 as a documented intraday proxy for non-VORB generic sleeves).

3. Draws one-year paths with a circular block bootstrap, in blocks of 21 and 63 sessions. The paths have the shape `(B, K, horizon)`: `B` redraws of the era, `K` years in each. The baseline and every arm run on the same paths, so the comparison is paired.
4. Applies the Romano-Wolf stepdown max-t test across all the arms, so trying more arms raises the bar.
5. Checks each arm's neighbours in the grid with `adjacent_grid_check`. A lone peak fails.

#### Read the verdict

| Verdict | When | Do |
|---|---|---|
| `KEEP` | In some era, the 90% interval ends below `delta_min`, a stress run loses money or trails the baseline, or ruin or outlay is over its limit | Keep the baseline. Against `no_trade`, that means don't trade it |
| `INSUFFICIENT_EVIDENCE` | Nothing failed, but the gain is below `delta_min` or not significant, a grid neighbour is negative, or a second feed disagrees or is required and missing | Keep the baseline and wait for more data. Don't add parameters |
| `CHANGE (PROVISIONAL_RETROSPECTIVE)` | Everything passed in every era | Apply your own checks below, then freeze |

The gain has to pass at both block lengths. The shared runner judges stress runs, risk, neighbours and the second feed at 21 sessions. Locked Phase 1 studies also check registered risk and outlay limits at 63 sessions. `KEEP` is decided first, so no gain can outweigh a failed safety check. The label says provisional because the history had been seen before.

A `CHANGE` counts only if all of these hold too:

- [ ] `p_adj` is at or below [`alpha_s`](#spend-alpha-across-studies) in all of the arm's primary `base` rows: every era, both block lengths
- [ ] The ambiguous-bar check doesn't change the decision
- [ ] For a change to a running strategy, the **same challenger arm** returned `CHANGE` (and passed adjusted significance and manual checks) in both runs

#### Spend alpha across studies

The direct runner corrects within a study at 10%. Prop workers also enforce the unrounded family threshold across phase registries. Run enough of them and one will pass by luck, so study number `s` in a family gets a smaller threshold:

`alpha_s = 0.10 / (s × (s + 1))`

| Study `s` | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| `alpha_s` | 0.0500 | 0.0167 | 0.0083 | 0.0050 | 0.0033 |
| Smallest `B` that can reach it | 19 | 59 | 119 | 199 | 299 |

However many studies you run, the thresholds never add up to more than 0.10.

A family is one idea. A new grid, another instrument, another sample, and a rerun after you've seen the result are each a new study in it. The two runs for a changed strategy share one number, because needing both to pass can't create extra false positives.

#### Report how much evidence there is

Give both numbers, and judge by the first:

- **`N_years`:** independent years, from `stats.non_overlapping_cohorts`.
- **`N_eff`:** effective sample size, from `stats.effective_sample_size_nw`. It reads high when yearly paths overlap.

The direct runner leaves these checks to you. The prop bridge reports yearly diagnostics. `studies.historical_evidence` shows how the MNQ pack does.

#### Open the holdout once (lead-only Phase-1 single-use veto)

Phases 2 and 3 have zero authorized holdout looks. The existing Phase-1 veto (`2026-08-01 .. 2026-10-28`, ~62 sessions) remains sealed.

The runner has no switch for this, on purpose. It refuses any session after the cutoff.

1. **Clear the full lead-owned admission checklist.** Confirm frozen commit, `EXAM_PASS` on lead-only `2024–2026-07-31` private examination + `0`-diff independent reproduction, registered statistical decision (and recorded development plateau evidence for single-arm registrations), and candidate-specific **Gates A, B, and C `PASS`** receipts.
2. **Register one trial** in the pack ledger with `preregister`, giving the real commit, the holdout file's hash, and the pass rule.
3. **Obtain written owner approval** and call `Phase1Registry.unlock_holdout(...)`, then unmask that one holdout file for one lead-only run.
4. **Score on the real target contract.** For Phase-1 LucidPro MNQ, evaluate the frozen arm on the exact contractual **LucidPro `$50,000` lifecycle model (`lucid_phase1_policy()` / `fleet_sim`)** with explicit `horizon=(last_date, cutoff_utc)` (use `simulate_direct_account` ONLY for personal direct-brokerage strategies, never for prop-firm accounts!).
5. **Close the trial** with `complete`, whether it passed or failed. Holdout outcomes NEVER return to `strategy-research` discovery workers.

A few months of holdout can kill a strategy. They can't prove one.

#### Collect qualified live calibration fills

Nothing advances to full size before **30 distinct qualified live fills** made after the freeze (with broker-simulated and real-money fills tracked under **separate** 30-fill counts and private deployment-provenance receipts — never pooled, and never substituted by shadow observations; see `AGENTS.md` and Phase 5 below). Any change to the code or parameters restarts the count.

**Exit gate**

- [ ] The ledger verifies, no trial is open, and its head hash is in a commit
- [ ] The verdict is `CHANGE`, and your own three checks passed
- [ ] The frozen arm passed its single holdout run
- [ ] `HANDOFF_TO_LIVE_OPS.md` is written: verdict, gates, ledger head, file hashes, and what wasn't checked

For `KEEP` or `INSUFFICIENT_EVIDENCE`, commit the report and stop. That's a finished study, not a failed one.

### Phase 5. Review, rollout and drift

**Enter with** a passed Phase 4 and Gate B at `PASS`.

**1. Independent review.** Use at least two independent model families. Give each reviewer the frozen commit, the hypothesis, the ledger and the reports, read-only, and don't show them each other's findings. Ask:

1. Can any decision see a later bar?
2. Is any cost counted twice, or missing?
3. Do the calendar, tick, point value and fees match the exchange and the broker?
4. Does the ledger hold every run the report mentions?
5. Do the report's numbers follow from the frozen code?
6. What's the simplest way this result could be an accident?

Fix verified blocking findings and review only the changes. When you decline a finding, record the evidence. [The MNQ handoff](packs/mnq_fast50k/HANDOFF_TO_LIVE_OPS.md) shows the format.

**2. Staged launch.** Under `AGENTS.md` standing deployment authority (`2026-12-24`), live-ops advances automatically across verified stages during flat `16:00–16:50 CT` CME maintenance breaks with resumable checkpoints, rollback, and Telegram confirmation (recording broker-sim vs. real-money deployment provenance independently; never pooling simulated and real-money fills).

| Stage | Size | Leave it when |
|---|---|---|
| 1. Dry | Live data, orders off | Every decision matched the backtest twin for 10 sessions |
| 2. Calibration | One contract or one share | 30 distinct qualified fills (separate broker-sim vs. real-money provenance), each matched or explained, with slippage inside the ladder you tested |
| 3. Full size | As designed | The daily audit never stops |

The twin is the frozen strategy, replayed each day on the bars the live platform saw. Ten sessions is a starting point. The 30 fills are fixed, and they're what turns Gate D from `UNCALIBRATED` to calibrated. After stage 2, put the measured cost in the profile (round measured slippage up to a whole tick) and score the frozen arm again as a new registered trial. If it no longer passes, stop there.

#### Deployment cost validation

Run independently for `broker_sim` and `real_money`. The telemetry host uses the external state root and a clean checkout. No private warehouse, source map or audit enters a research worker. Keep all three measurement files and `$HARNESS_STATE/deployment/` hidden from both development passes and the private exam. Pass any alternate publication paths to the sandbox launcher so it can mask those directories and their aliases before removing the settings from the child environment. Historical `execution_physics.v1`, raw diagnostics and the lead’s pre-exam archive check confer no deployment qualification.

Keep the original study commit in `candidate_commit`. Commit the completed study and veto records in the same pack’s `ledger/trials.jsonl`. Replay from the frozen commit if it already contains the evidence, or from a clean descendant. Each intervening commit may only add or append to that ledger, `HANDOFF_TO_LIVE_OPS.md`, or non-executable reports and evidence under the pack’s `reports/` and `evidence/` directories (`.md`, `.json`, `.jsonl`, `.csv`, `.txt`). Keep the strategy, registration, execution settings and harness revision unchanged. The deployment trial records the checkout used for replay alongside the original candidate commit.

1. Before the registered study, independently reproduce the discovery using `allow_reproduce=True` in the lead exam. Preserve its `EXAM_COMPLETE` hash. Check exact matches to the original start, marks, metrics and grades. Keep both pre-exam pins and the original study reservation. The chosen arm must have a closed `CHANGE` trial. Preserve the candidate-specific parity, written approval and single-use veto records. Identify that prior veto trial by the arm as hypothesis, the frozen commit and the terminal verdict `PASS`. The validation sweep reads these records only.
2. Checkpoint private evidence. Configure source modes before new ingestion. Install a private `deployment_<mode>.json` under `$HARNESS_STATE/deployment/`. Its exact bytes bind the candidate commit, pack, strategy and registration digests, strategy mode and account roles, arm parameters, execution settings, maximum requested units per slot, verified source builds, deployment mode, freeze and calibration start. See the [telemetry contract](../FastEval50K-FastFunded50K/tools/impl_telemetry/TELEMETRY_SPEC.md). Start at one unit. Changes require a fresh receipt and fresh calibration. Preserve prior receipts.
3. Stage a private `promotion_<mode>.json` in the same directory. Record `deployment_id` (the receipt’s SHA-256), `reservation_id`, `arm`, `reproduction_sha256` and `holdout_trial_id`. Record `checks` with `mode_verification`, `gate_d` (the candidate’s causal quote replay), `forward_test`, `local_checks` and `hosted_checks` all set to `PASS`. Map each independent family to `PASS` in `review_families` (at least two). Map at least ten distinct dry trading dates to `MATCHED` in `dry_sessions`, after freeze and veto passage and before calibration. These are private operator attestations. Retain the underlying records.
4. After reporting, the daily sync publishes `inputs/execution_physics_<mode>.json` only after refreshing every mapped deployment source and verifying bar coverage for the latest Chicago trading session. A session with no trades qualifies for this freshness check. Missing or stale evidence preserves the prior snapshot and skips dispatch. The private `ready_<mode>.json` pins the publication and `evidence_session` for less than a day and is invalidated at the next sync. The harness independently checks the session against the exchange calendar. The automatic hook submits only the following fixed command to the existing serialized sweep queue. The command is also the recovery path for a failed handoff with a current receipt. Supply the publication digest from the private handoff.

```bash
scripts/sandbox.sh --mode=sweep --phase phase1 --deployment-validation --allow-high-load -- \
  env PYTHONPATH=src python3 -B -m harness.studies deployment-cost \
  --deployment-mode "$MODE" --snapshot-sha256 "$SNAPSHOT_SHA256"
```

`studies.run_deployment_cost_rescore` spends one family study and one private trial in `deployment/trials.jsonl` per new qualified snapshot. It checks the original feeds and context, both controls, both eras, the bootstrap budget, stresses, paired comparisons, target sensitivity, exact zero base ruin and the registered stress limits. It never calls the exam scorer or opens holdout bars. Simultaneous orders sharing the session, sleeve and signal minute across evaluation and funded accounts determine the 1–5, 6–19 or 20–40 tier. Apply the verified round-trip fee and round adverse entry and pooled exit means up to whole ticks. Charge the pooled exit once. Missing required coverage or more than 40 simultaneous units stops pricing. Never increase calibration size to collect a missing tier.

Check the matching `deployment/decision_<snapshot_sha256>.json` against the private trial and current deployment. Only `CHANGE (PROVISIONAL_RETROSPECTIVE)` can validate a nonzero `validated_max_units_per_slot`. A one-unit result covers one unit. A queued job, stale receipt, missing decision, unsupported tier or failure blocks scaling. Repeated triggers reuse the closed decision. Reconcile interrupted trials before resuming. All live rollout controls remain in force.

**3. Audit every live trade, one for one, every day.**

| Status | Meaning |
|---|---|
| `MATCHED` | Live and twin took the same trade |
| `MISSED_BLOCKED` | Only the twin traded, and the live log says why |
| `MISSED_UNEXPLAINED` | Only the twin traded, and nothing explains it |
| `PHANTOM_SIGNAL` | Only live traded |
| `PENDING` | The bars or the log don't cover the session yet |

An unexplained miss, a phantom trade, or a different side, minute, size, stop or target is an alert that day.

Write the stopping rules before launch, in average adverse ticks per round trip. The MNQ pack pauses above 10 and stops above 15. Set yours from your own cost ladder: pause where yearly cash halves, and stop at break-even.

**Exit gate**

- [ ] Reviews are recorded, with no open blocking finding
- [ ] Each stage's evidence is on file before the next one starts
- [ ] The daily audit and the stopping rules are running

---

## 4. Commands

Run everything from `research-harness/`, through the sandbox:

```bash
scripts/sandbox.sh --mode=<quick|build|sweep> [--allow-high-load] -- <command>
```

| Mode | Wall cap | CPU / RAM / Numba | Use it for |
|---|---:|---|---|
| `quick` | `10s` | `400%` / `6–8G` / `4` | Hashes and file checks (no network) |
| `build` | `240s` | `400%` / `6–8G` / `4` | Tests, extraction, parity replays (no network) |
| `sweep` | `12h` (`43200s`), 24/7 | `400%` / `6–8G` / `4` | Lead private exams & registered studies (`HARNESS_SWEEP_SLOTS=1`, disk `>= 10 GiB`, `MemAvailable >= 8 GiB`, freeze/thaw supervision, no network) |
| `agent` (synthetic) | `30m` (`1800s`) | `400%` / `6–8G` / `4` | Stage-1 synthetic design (network on, zero real-bar parquets) |
| `agent --dev-train` (`N=1` / `N=2..5` / `N>=6`) | `90m` / `45m` / `30m` | `800%/12G/6` · `400%/8G/4` · `200%/6G/2` | Phase 1 discovery through 2021 or host-selected, network-isolated validation through 2023 |

All modes enforce `CPUWeight=10`, `MemorySwapMax=0`, `ionice 3`, and `nice 19` (`nice 16` for `agent`). `--mode=sweep` acquires a host-side `flock` admission slot (`HARNESS_SWEEP_SLOTS=1` strictly) before evaluating disk, memory, code-drift, and load checks, and supervises running sweeps with automatic in-place `systemctl --user freeze`/`thaw` if host memory or disk headroom tightens. `--allow-high-load` skips ONLY the 1-minute load check (never disk, memory, or code drift) and is authorized around the clock under the owner's `2026-12-23` directive.

| Exit code | Meaning |
|---|---|
| 2 | Wrong arguments or invalid slot/headroom configuration |
| 42 | The state folder is over 18 GiB or free disk headroom is below `HARNESS_MIN_DISK_FREE_GIB` |
| 44 | The machine 1-minute load is above 16 (manual runs without `--allow-high-load`) |
| 45 | Repository code changed while waiting for sweep admission |
| 46 | Host `MemAvailable` is below `HARNESS_MIN_MEM_AVAIL_GIB` (or meminfo unreadable) |

| Variable | Use |
|---|---|
| `HARNESS_STATE` | Folder for bars, vendored sources and build output, kept out of git |
| `HARNESS_QUARANTINE_FILES` | Extra files to mask, separated by colons |
| `HARNESS_MIN_DISK_FREE_GIB` | Minimum free GiB on the `HARNESS_STATE` filesystem for sweep admission/thaw (default `10`) |
| `HARNESS_MIN_MEM_AVAIL_GIB` | Minimum host `MemAvailable` GiB for sweep admission/thaw (default `8`) |
| `HARNESS_HEADROOM_POLL_SEC` | Polling interval in seconds for in-place sweep freeze/thaw supervision (default `5`) |

To verify a ledger, run this. It prints the head hash, or raises at the first broken row:

```bash
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B -c \
  'import sys; from harness.stats import TrialLedger; print(TrialLedger(sys.argv[1]).verify_chain())' \
  packs/mes_orb/ledger/trials.jsonl
```

---

## Appendix: active Phase-1 worker launch workflow

Phase 1 tests only LucidPro `$50,000` (`DLL_OFF`) MNQ trading decisions on the fixed `lucid_phase1_policy()`. Keep the two orthogonal worker limit, including nested agents. Registered Stage 2 studies use the separate `--study-script` workflow.

### Prepare the host before dispatch

Check measured headroom and the 255 GiB free-space floor. Set `HARNESS_STATE` outside git. Use the clean reviewed checkout and the existing verified full development slices. Run from `research-harness/`. The host builds the literature indexes and reconciles every historical `packs/sr_*` directory across the supplied roots. Pass the actual list of pack roots in the shell array `PACK_ROOTS`. Set `APPROVED_ARCHIVE` to the host-only measured archive and `ARCHIVE_SHA256` to its independently reviewed digest. Stage both outside the checkout before enabling measured pricing.

```bash
(
  set -eu
  mkdir -p "${HARNESS_STATE:?}/inputs"
  cd "$HARNESS_STATE/inputs"
  file=post2023_archive_fixtures.json
  install -m 400 "${APPROVED_ARCHIVE:?}" "$file"
  printf '%s  %s\n' "${ARCHIVE_SHA256:?}" "$file" > "$file.sha256"
  sha256sum --check --strict "$file.sha256"
)
```

Stop on any staging or checksum failure. Authorized pricing rechecks the file against `post2023_archive_fixtures.json.sha256` on every lookup. Both development passes conceal the file and its receipt.

```bash
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B -c \
  'from harness import data, context; data.extract_mnq_pass1(); context.extract_pass1_context()'
scripts/sandbox.sh --mode=build -- env PYTHONPATH=src python3 -B scripts/build_hub_context_extras.py
python3 -B scripts/build_pre2024_papers_db.py --output-dir "$HARNESS_STATE/inputs"
PYTHONPATH=src python3 -B -m harness.phase1_frontier seed "${PACK_ROOTS[@]}"
```

Verify checksums for both feeds in `data/dev_train_pass1/`, every layer in `data/context/dev_train_pass1/`, and both literature snapshots. For identical or exact-prefix copies of the same pack, keep the longest verified chain. Divergent copies block reconciliation. S01–S46 and F01–F14 are the minimum inventory. Include later packs at each reconciliation. Keep F02's post-hoc provenance and F11's `PARTIAL/OPEN_TRIALS` status (63 preregistered, 21 complete, 42 open).

| Development pass | Staged data under `$HARNESS_STATE/data` | Priors in `packs/` | Verified paper index under `inputs/` |
|---|---|---|---|
| Discovery through 2021-12-31 | `dev_train_pass1/`, `context/dev_train_pass1/` | `DEV_TRAIN_PASS1_PRIORS.md` | `academic_pre2022.db` |
| Frozen validation through 2023-12-31 | `dev_train/`, `dev_train/context/` | `DEV_TRAIN_PRIORS.md` | `academic_pre2024.db` |

Both passes hide the full library, raw market sources, live execution aggregates, published measurements, host phase ledgers and this harness's README. The lead exam writes `registry/private_exam/`. The dedicated deployment sweep verifies existing records read-only. A missing or mismatched paper checksum blocks dispatch. Query `../../scripts/query_papers_ro.py` before coding and record the source, page, document checksum and chunk index when available.

### Pass 1 screening

Use the audited functions in `harness.pass1_components` from the assigned pack. Record the exact settings in `HYPOTHESIS.md` and the tests in `RESULT.md`. Similar historical signals can have different conventions. Never reconstruct another pack from its name or mount sibling packs.

| Function | Decision convention |
|---|---|
| `cap_reference_events` | Zero-friction occupancy through closed bar `m`. A stop counts on touch and a target requires trade-through. Allow retries after a loss, up to `max_fills=2` entries per session by default. Actual account fills are limited separately by `MAX_FILLS_PER_DAY`. |
| `noise_band_events` | Use the cash open `O[d, 931]`, 15-minute slots and 14 prior valid observations per slot by default. Update history after deciding. Specify `stop_mode` (`skip_lt2` or `clamp_ge2`), `target_round` (`floor` or `nearest_even`), `short_target_r`, `sleeve`, `clock_offset`, `delay` and `allow_shortened_history`. |
| `crabel_stretch_events` | Average the smaller of regular-session high minus cash open and cash open minus low over prior eligible completed sessions (default 10). Never use today's final range. Stops round down to whole ticks. Targets round half up. |
| `rth_vwap_chop_masks` | H1 compares the last two completed cash ranges for an outside bar. H2 uses strict crossings of cumulative volume-weighted typical price from minute 931 through closed bar `m`, inclusive. By default the share of closes above it must lie strictly between 30% and 70%, with more than 10 crossings. Exclude pre-open column 930 and keep roll exclusions explicit. |

For earlier NQ set `ignore_shortened_for_decisions=True` on both event generators. End-of-day inferred session length cannot inform an intraday decision. Check mask prefixes and perturb and truncate future bars for every sleeve and side.

In the discovery sandbox, use the loaded strategy, both physical first-pass grids and the complete declared grid. The launcher supplies the claim and revision. Pass the earlier NQ grid as `nq_grid` for durability when applicable.

```python
from pathlib import Path
from harness import research_lab

results = research_lab.scout_pass1(
    grid_u, grid_n, strategy.generate_events, strategy.PARAM_GRID,
    pack_dir=Path.cwd(), mode=strategy.MODE, eval_mode=strategy.EVAL_MODE,
)
promoted = [arm for arm, row in results.items() if row["scout"]["promote_to_full"]]
```

1. Before callbacks or baseline pricing, enforce the physical 2021 cutoff. Seed the pack ledger explicitly with `registry.PRIOR_MNQ_TRIALS` (113,231) for incumbent descendants or `{}` for a verified independent family. Check the **returned** genesis count with `registry.check_prior_trials` before preregistering every arm. An incompatible genesis stops the run. Preserve failed and interrupted trials and close or reconcile them.
2. Stage 1A uses 200 paired resamples for `base` and `list_223`. Check causality, earlier NQ durability (2011–2018, `rescaled_yard_pts=195.0`), shifted clocks, one-bar delay, 21 chronological starts and cross-account exposure. Promotion requires all causality probes, zero opposing minutes, positive chronological cash and improvement on both feeds, zero base ruin and at least $750 annual base improvement for both block lengths on each feed. Promotion grants no development admission.
3. Host screening repeats the scout and fully verifies promoted arms with 2,000 resamples. Preserve every screened arm in the declared selection family, including applicable rejected arms in common-path Romano–Wolf comparisons. Keep the full grid when requesting a freeze. There are 84 historical cells per fully verified arm (7 scenarios × 2 feeds × 2 block lengths × 3 seeds), including 12 base cells. Count delay comparisons separately. Leave measured pricing to the lead.
4. `near_miss_autopsy` preserves every arm with zero ruin in all 12 base cells, mean annual base improvement of at least $750 on each feed and 1–12 excess-ruin cells out of 84. Inspect `reports/NEAR_MISS_AUTOPSY.json` for exact feed, scenario, block, seed and candidate versus stock ruin counts, separate delay denominators, remaining room after the first stop (median and fraction below $300), resolved pass rate, failure streaks, clock shifts, plateau and the suggested paper query. Missing observations stay `null`. This report cannot qualify an arm.

### Claim, screen and validate

The host binds an immutable version, design identifier, mechanism family and idea source. Let the host assign `design_id` or specify `--design-id` at discovery. Use `--idea-source` with `academic_paper`, `failure_autopsy`, `component_synthesis`, `orthogonal_exploration` or `prior_followup`. Repeat `--component` for each audited function used. List all structural components and inputs in the claim as well. Frozen validation inherits this identity.

Before starting any runner, the host checks available memory (`--min-mem-gib`, then `HARNESS_AGENT_MIN_MEM_GIB`, then 8 GiB), at least 255 GiB free disk, component names, checksummed active data and context, finite features, eligibility and unresolved recurring failures. A refusal must record an attempt and exit nonzero in under two seconds without invoking a model. Resolve the cause on the host before retrying.

```bash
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
```

1. The launcher defaults new development scouts to Pass 1. Start with an empty pack or just a verified prior-trial genesis in `ledger/trials.jsonl`. The host checks mechanisms and components against permanently closed registry families before admission. Even a custom `--prompt-file` follows the pass contract. Name all structural components and inputs. Market fields, daily context columns and qualified minute columns need verified schemas and finite observations. An empty column such as `eod_vixtlt` fails. The host serializes claims. Only completed work outside permanently closed families may reopen. A lead verifies the changed premise and stages `inputs/phase1_reopen/<sha256>.json` with normalized `mechanism`, sorted unique `components` and `inputs`, `previous` mapping each overlapping pack to its ledger head, and nonempty `reason` and `evidence`. Include the file digest as `reopen_sha256` in the claim.
2. Preregister trials in `ledger/trials.jsonl` with `HARNESS_CLAIM_ID` as the study identifier or its prefix followed by a hyphen. Use the exact arm name as `hypothesis_id` and its `param_grid` entry as `params`, including failed trials. Keep the same arm name on retries. Seed incumbent descendants with at least 113,231 historical trials. A scored dispatch must continue its starting chain, register and finish new trials, increase the terminal count and leave none open. Mark an explicitly non-scoring task `--unscored`. On interruption preserve the chain and reconcile open trials.
3. Follow [Pass 1 screening](#pass-1-screening) with a self-contained `strategy.py`. Request a freeze in `reports/FREEZE.json` with `mode`, `eval_mode`, full `param_grid`, selected `arms`, `settings` and `kill_rule` (`all_dev_gates`). Use `settings: {}` by default. Match any exported evaluation scale exactly, for example `{"eval_risk_scale_bps":5000}`, and include `hypothesis_family` for verified independent ancestry. Use at most two monotonic free parameters and four tested arms. Freeze at most two arms, or three for a multi-pillar wave. The host replays screening on the physical first pass. Every selected arm needs positive 21-start chronological improvement on both feeds. A completed negative chronological or stability screen records `REJECTED` with the verified terminal ledger head and creates no freeze.
4. The host records `FREEZE_TRANSITION.json` with the strategy checksum, exact evaluation request, claim, evidence and trial head. The revision comes from `git log -1 --format=%H -- src configs scripts` in `research-harness/`. Those paths must be clean and unchanged through registered scoring. The sandbox consumes it once, including on direct calls. Only the fixed workbench command runs. Strategy inputs remain read-only, with writes limited to evidence, reports and ledger. Do not retry a spent opening. If all arms fail, the host records `REJECTED` with `reports/DEV_REJECTED.json` and no valid receipt. An interrupted execution remains `INTERRUPTED`. Record null results in `RESULT.md` without a lock.
5. Require annual gain of at least $1,500 and paired `p <= 0.04` on both feeds at both block lengths (21 and 63), positive candidate cash and positive improvement in each chronological half on each feed, stable ±15% neighbors and clock shifts (keep minute 1 fixed on both feeds for stock and challenger), per-sleeve and side causality, future truncation, deliberate lookahead rejection, six worked trades and Romano-Wolf correction across development arms. Test three seeds, both feeds and both blocks for `base`, `all_in_3.30`, `track2_2tick`, `track2_4tick`, `list_223`, `half_edge` and `target_first`. Require positive cash and nonnegative improvement everywhere, strictly positive improvement on each applicable one-bar delay including symmetric incumbent delays, and `solvency_all_ok == True`. Require exactly zero base ruin and zero excess-ruin cells. Keep the absolute 0.0002 ceiling on delays and target-first and 0.001 on other stresses. Worst-5% outlay cannot exceed $5,000.

### Hand off to the lead

Lock the first one or two passing arms in the order frozen in `arms`. Record the rules, selection and trial counts in `REGISTRATION.md`. From the pack run `sha256sum REGISTRATION.md strategy.py DEV_ADMISSION_RECEIPT.json > REGISTRATION.sha256`. Pin the separate SHA-256 digests of the manifest and receipt in the lead's records. Keep the frozen inputs and harness revision unchanged.

Use `--mode=sweep --phase phase1 --private-exam`. Freeze the discovery batch with `private_exam.freeze_exam_batch({pack_id: registration_sha256})` before any exam. Call `run_private_exam(pack, registration_sha256=..., receipt_sha256=...)`. Independent development reproduction and the lead's `measured_1` check run before examination data loads or `EXAM_START`. Default context loaders on every callback thread use the strictest active development cutoff. Measured pricing must pass the same cash, relative gain and stress solvency tests across all 12 cells. Preserve individual results and call `grade_exam_batch(batch_id)` for the separate cross-pack grade. A confirmed opposing position records a failed arm in `EXAM_COMPLETE` with a probability of 1 for both comparisons. It stays in the batch correction. Execution errors record `EXAM_FAILED` and prevent grading. Explicit reproductions never add discoveries.

### Reserve the locked study

Only a single admitted arm in exactly one layout cell can substitute `plateau_evidence` for grid adjacency. `stats.verify_dev_plateau_evidence` reconstructs the completed discovery trial from the frozen ledger prefix. The receipt binds the strategy digest, arm, center, modes, execution settings, input hashes, numeric axes, rounding, trial reference and exact scoring dates **2020-01-01 through 2021-12-31**. Change one axis at a time by ±15% of its absolute value. Round integer steps to nearest, ties to even, with a minimum of one. Both neighbours must be distinct and show finite nonnegative gains against stock and no trade on both feeds. Initial screening still requires positive improvement over stock. Missing, duplicate, mixed-window or untested evidence fails. Multi-arm studies retain `adjacent_grid_check`.

After individual and batch passage, the lead builds the design on the host using the independently recorded pins and registered controls. Match the threshold flags to this design. Use the actual study number `s` to budget `B >= max(1000, ceil(10 * s * (s + 1)))`.

```python
import json
from harness.lucid_bridge import build_phase1_reservation_payload

design = build_phase1_reservation_payload(
    param_grid, grid_layout, mode=mode, eval_mode=eval_mode, pack_dir=pack,
    registration_sha256=registration_sha256, receipt_sha256=receipt_sha256,
    mechanism_key=key, delta_min=500, max_ruin_prob=0.05, max_outlay=5000, B=B,
)
print(json.dumps(design))
```

```bash
scripts/run_phase1_worker.sh --phase phase1 --slot 1 --pack "$PACK" --min-mem-gib 10 \
  --study-script registered --mechanism "$KEY" --params-json "$DESIGN"
```

The host checks the registered design on both dry and real launches before creating a pack. Before allocating a number, it matches the passing discovery to its original `EXAM_START`, verifies both bar and context hashes, and checks the frozen harness revision and pack ledger. A pack-only commit can advance the checkout. Scoring rechecks the input hashes and harness revision as well as the reserved checkout. The worker rechecks the manifest, receipt, strategy, role, native and fill settings, seed, resampling controls and unused reservation before scoring. Keep both 2020–2023 and 2024–2026-07-31, each at 21 and 63 sessions with a 252-session horizon. Preserve at least 113,231 prior incumbent-family trials and use `alpha_s = 0.10 / (s * (s + 1))`. Require the same arm to pass both stock and no trade, exact zero base ruin, outlay and stress gates, and consistent target-first decisions. Verify all four unrounded primary comparisons and provenance against `reports/study_report.md`, the trial chain and zero open trials. Even `CHANGE (PROVISIONAL_RETROSPECTIVE)` leaves all forward, parity and sealed-veto gates in force.

On failure pause affected dispatch and admission, preserve append-only histories and private grades, and restore verified isolation before resuming. Any rollback must retain private-registry concealment. The sealed holdout, parity gates, deployment checks and zero sandbox deployment authority remain unchanged.
