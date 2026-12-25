# Strategy playbook

How to create, verify, optimize and promote a trading strategy on any instrument with this harness. It's written for people and for coding agents, and you don't need to know any earlier project to follow it.

Futures run today. Intraday equities run on the same code once you supply bars. Overnight holds are refused, and [2.7](#27-intraday-only-for-now) lists what they need first.

Work through the phases in order. Each one ends at a gate, and only a file or a command's output passes a gate. Missing evidence is never a pass.

1. [Rules](#1-rules)
2. [Instruments](#2-instruments)
3. [Phases 0 to 5](#3-phases)
4. [Commands](#4-commands)
5. [Appendix: agent launch prompt](#appendix-agent-launch-prompt)

---

## 1. Rules

1. **Mechanism before parameters.** Write down who takes the other side of this trade and why they'll keep doing it. If you can't, stop there.
2. **Two or three free parameters at most, each monotonic.** Predict the direction of each one's effect before you run it: a wider stop is hit less often and loses more when it is. Entry windows, filters and exit times count as parameters. Fix everything else.
3. **No look-ahead.** Decide on a bar's close and fill at the next bar's open. Take session ends from the pinned calendar, never from the last bar in the file.
4. **Score the money that reaches the owner.** That means after sizing, fees, slippage, margin, payout rules, drawdown limits and tax. Never optimize raw Sharpe or points. In the MNQ pack, payout policy alone moved the yearly estimate by over $2,000 on identical signals. That study still ended `INSUFFICIENT_EVIDENCE`, and a raw Sharpe would have shown no difference at all.
5. **Register every trial before it runs,** in a hash-chained ledger. Crashed runs and dropped ideas count too.
6. **The holdout stays sealed** until code and parameters are frozen, and it's opened once. Data that an earlier study used is development data.
7. **Research sandboxes can't deploy.** Every research run ends in a written proposal (`HANDOFF_TO_LIVE_OPS.md`). Verified promotion and live rollout proceed separately outside research sandboxes under `AGENTS.md` standing deployment authority (`2026-12-24`).

### What the code enforces, and what it leaves to you

| Rule | The harness | You |
|---|---|---|
| Look-ahead | `run_generic_study` starts with `assert_causal_strategy`, on one arm at one minute | Probe every arm at several minutes, and once with the later bars removed |
| Trials | Registers every arm before the run and closes it after, even when the code raises | Register anything you try outside `run_generic_study` |
| Holdout | Refuses any session after 2026-07-31 (`data.RESEARCH`). `sandbox.sh` masks the known files after it | Mask your own files. Open the holdout once |
| Selection | Corrects for all the arms inside one study | Correct across studies ([alpha spending](#spend-alpha-across-studies)) |
| Costs | Runs all-in fees and fee-plus-slippage separately, so nothing is counted twice | Put honest numbers in the profile |
| Risk | Demands `max_ruin_prob` and `max_outlay` when the baseline is `no_trade` | Choose them before you see a result |
| Overnight | Raises, in the engine and in the account | |
| Deployment | Study modes (`quick`/`build`/`sweep`) have no network and hide `~/.ssh` and `~/.config`; `--mode=agent` keeps network for CLI calls with zero real-bar parquets and credential-only isolation | Never run a study outside it |
| Reproducibility | Hash-chains the ledger and stores the whole profile with each trial, but not the code version (`git_sha` is `"unknown"`) or the data file's hash | Commit first. Put the commit in `study_id` and the file hash in `dataset_id` |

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

**3. Set the cutoff.** Research uses only bars before it. The harness fixes it at `2026-08-01T00:00:00Z`, so the last research session is 2026-07-31. Your sample can end earlier, but not later.

**4. Cut a development slice, once (physically byte-bounded).** Never load a full post-cutoff file into pandas and filter in memory. Use `harness.data.extract_instrument_dev(...)`, which reads Parquet files via exact trailer/footer metadata plus wholly pre-cutoff row groups only (refusing mixed row groups without touching payload bytes) and reads ordered CSVs unbuffered by timestamp prefix only (stopping before a single post-cutoff OHLCV byte). Publish pre-staged Phase-3 slices (`MES`, `MGC`) strictly into isolated `$HARNESS_STATE/data/phase3/` with their own `MANIFEST.sha256` so active Phase-1 `$HARNESS_STATE/data/MANIFEST.sha256` and `Phase1Registry` provenance remain byte-identical:

```bash
# Exact executable staging recipe (run from research-harness/ with HARNESS_STATE set):
# Sources raw bars canonically from `/mnt/data/market-data/local/` (with `MGC_1min.csv` fallback under BACKTESTS_DIR).
(
set -euo pipefail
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

Don't skip this for futures. In general `--mode=sweep`, `sandbox.sh` masks every per-future `*_m1.parquet`, `*_Minute1_*.csv`, and `2026-11-24-replication/_data/*_1min.csv` raw file (preserving `MNQ_m1.parquet` unless added to `HARNESS_QUARANTINE_FILES`), so a sweep can't open raw full-horizon files directly.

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

**The contract** is one function. It returns one `int64` row per decision, in the order of `optimizer.GENERIC_EVENT_COLUMNS`:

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
| `stop_ticks` | Whole ticks from the slip-adjusted entry anchor (unshifted under `half_edge`). 0 means no stop, and the direct account skips those trades because it sizes from the stop |
| `target_ticks` | Whole ticks from the slip-adjusted entry anchor (unshifted under `half_edge` for fixed strategy targets; prop-firm dynamic evaluation pass-line / daily-cap ceilings anchor to the shifted fill clamped by any finite `target_ticks`). 0 means no strategy target |
| `exit_m` | Close the trade at this minute's close, at the latest. 0 means the session close |

Optional 10-column extended contract (`optimizer.EXTENDED_GENERIC_EVENT_COLUMNS`) appends three non-negative integer columns (7-column arrays default to `(0, 0, 10000)` with bit-exact identical behavior):

| Optional Column | Meaning |
|---|---|
| `be_trigger_ticks` | Whole ticks (`>= 0`, `0` = off). Once a completed bar closes at least `be_trigger_ticks` beyond the unshifted entry anchor, the stop ratchets to breakeven (`anchor`) strictly starting on bar `m + 1` (NinjaTrader 8 `Calculate.OnBarClose` `ChangeOrder` parity; never intrabar). |
| `trail_ticks` | Whole ticks (`>= 0`, `0` = off). Strictly bar-close trailing stop `trail_ticks` behind the favorable peak completed bar close since entry, taking effect on bar `m + 1` and never loosening (guaranteeing the updated stop stays strictly on the valid side of the closing price for NinjaTrader 8 `ChangeOrder` parity). When `be_trigger_ticks > 0`, trailing arms only once `be_trigger_ticks` is reached; when `be_trigger_ticks == 0`, trailing runs continuously from the first completed bar close. |
| `risk_scale_bps` | Integer in `1..10000` (`10000` = `1.00x`). Scales per-trade risk sizing strictly downward (`<= 1.0x`) for volatility-managed or conviction-weighted sizing without altering firm drawdown or payout policies. |

[`packs/example_orb/strategy.py`](packs/example_orb/strategy.py) is a complete example in under 60 lines, and it runs unchanged on ES, MNQ and SPY.

**How the engine fills**

- **Entry:** the open of the next bar after `dec_m`, plus slippage. Without a later bar there's no trade.
- **Stop and target:** measured from the slip-adjusted execution fill (`open + side * slippage`); during the `half_edge` stress test, stops and fixed strategy targets (direct accounts, funded accounts, and finite strategy native targets on evaluations) stay anchored to that unshifted price so `half_edge` deducts the full causal shift without shrinking stops or letting fixed targets escape, while dynamic prop-firm evaluation pass-line and daily-cap ceilings (`$3,025` / `$3,035` / `$875`) sit at the shifted entry plus the sized goal (clamped by any finite unshifted strategy target) so evaluations require the extra causal shift distance without stalling below the pass line. The entry bar itself can already hit them.
- **Stop:** fills at the stop price, or at the open if the bar opens beyond it, plus slippage. Gap losses are never capped.
- **Target:** a limit order. Price has to trade one tick through it. It gets no slippage and no price improvement.
- **Both in one bar:** the stop counts first.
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

**Test causality.** `assert_causal_strategy` moves every later bar to unrelated prices and checks that the earlier decisions are byte-identical. By default it probes one decision, so choose more yourself: the first and last session, a half-day, and the minute before, at and after a decision.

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
- The status stays `UNCALIBRATED` until there are 30 distinct verified live fills (published strictly in 30-signal batches with pooled `entry`/`exit` slippage — preferring model-relative `exitVsExpectedTicks` when finite, falling back to `exitSlipTicks` — `>= 10` finite contributors per slot and size bucket with single-snapshot complementary suppression, and clock-bounded `<= 50 ms` fill latency; raw drift files are masked to `/dev/null` in sandboxes). Split fills of one order count once. Broker-simulated evaluation/funded fills and real-money live fills MUST NEVER be pooled together: the current 30-signal counter covers broker-simulated fills only, and real-money accounts require their own separate count of 30 distinct verified fills with independent provenance.

`harness.tbbo` does this for MNQ from January to May 2026. `query_causal_quote` is reusable, but the file paths, dates and symbols aren't.

**Ambiguous bars.** A minute bar can touch both the stop and the target without showing which came first. The study report counts these bars for each arm and prices them both ways: the headline assumes stop first, and the `target_first` run assumes the opposite. The runner checks that `target_first` still makes money and does not trail the baseline. The rest is yours: if the decision would change between the two, minute bars can't settle it. Record `INSUFFICIENT_EVIDENCE` and replay those bars on one-second data.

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
- Use absolute point shifts (`relative_half_edge=False`) and level-independent rules on back-adjusted feeds. Preregister two eras, 2020–2023 and 2024 through July 2026 for MNQ and MES, or May 14, 2023 through 2024 and 2025 through July 2026 for MGC. Screen and warm each feed independently before aligning MES confirmation dates.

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
- Every arm needs a neighbour in `grid_layout`. An arm without one can't reach `CHANGE`.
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

The gain has to pass at both block lengths. Stress runs, risk, neighbours and the second feed are judged at the first one, 21 sessions. `KEEP` is decided first, so no gain can outweigh a failed safety check. The label says provisional because the history had been seen before.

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

#### Open the holdout once

Phases 2 and 3 have zero authorized looks. The existing Phase 1 veto remains sealed.

The runner has no switch for this, on purpose. It refuses any session after the cutoff.

1. Freeze. Candidate-specific Gates A, B, and C must all be `PASS` by now (enforced by `registry.unlock_holdout`). Commit the code, the profile, the calendar and the one chosen arm.
2. Register one trial in the same ledger with `preregister`, giving the real commit, the holdout file's hash and the pass rule.
3. Get the owner's written approval (`registry.unlock_holdout`), then unmask that one file for one run.
4. Load it with an explicit `horizon=(last_date, cutoff_utc)`. Score the frozen arm with `simulate_generic_trades` and `simulate_direct_account`.
5. Close the trial with `complete`, whether it passed or failed. From then on it's development data.

A few months of holdout can kill a strategy. They can't prove one.

#### Collect forward trades

Nothing goes to full size before 30 distinct live or shadow trades made after the freeze. Shadow trades are decisions made by the frozen code in real time, without orders. A change to the code or the parameters restarts the count.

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

| Mode | Time limit | Use it for |
|---|---|---|
| `quick` | 10 seconds | Hashes and file checks |
| `build` | 240 seconds | Tests, extraction, parity replays |
| `sweep` | 12 hours (`43200` seconds), 24/7 | Studies. Strictly serialized (`HARNESS_SWEEP_SLOTS=1`), gated on free disk (`>= 10 GiB`) and `MemAvailable` (`>= 8 GiB`) with in-place scope freeze/thaw on pressure, plus manual 1-minute load `<= 16` unless `--allow-high-load` is passed |

Every mode is limited to 4 CPUs and 8 GB of memory (`MemorySwapMax=0`, `ionice 3`, `nice 19` for `quick`/`build`/`sweep` and `nice 16` for `agent`). `quick`, `build`, and `sweep` have no network; `--mode=agent` (Stage-1 worker design) keeps network access for CLI calls with zero real-bar parquets mounted and strict host/custom/sibling credential isolation. `--mode=sweep` acquires a host-side `flock` admission slot (`HARNESS_SWEEP_SLOTS=1` strictly) before evaluating disk, memory, code-drift, and load checks, and supervises running sweeps with automatic in-place `systemctl --user freeze`/`thaw` if host memory or disk headroom tightens. `--allow-high-load` skips ONLY the 1-minute load check (never disk, memory, or code drift) and is authorized around the clock under the owner's `2026-12-23` directive.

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

## Appendix: agent launch prompt

Replace the seven placeholders and paste the rest unchanged.

```text
You are a quantitative research agent working in research-harness/. Read PLAYBOOK.md in full before you do anything.
It is binding. If these instructions and the playbook disagree, follow the stricter one and say so.

TASK
  Instrument:      <INSTRUMENT>            a profile name in configs/instruments/, such as ES or SPY
  Asset class:     <ASSET_CLASS>           futures or equities
  Hypothesis:      <STRATEGY_HYPOTHESIS>   who pays, and why they keep paying
  Wrapper:         <WRAPPER>               direct margin account, direct cash account, or prop firm
  Parameter grid:  <PARAM_GRID>            at most 3 parameters, each with the direction you expect
  Minimum gain:    <DELTA_MIN>             after-tax USD per year
  Holdout cutoff:  <HOLDOUT_CUTOFF>        UTC, no later than 2026-08-01T00:00:00Z

AUTHORITY
- You have no authority to deploy inside research sandboxes. Never place an order, enable a strategy, or touch a live
  account, a live server, credentials or live telemetry. Your output is a proposal (`HANDOFF_TO_LIVE_OPS.md`) for the
  verified live-ops dev-cycle and staged rollout under `AGENTS.md` standing deployment authority (`2026-12-24`).
- Work in one new folder, packs/<a short lowercase name>/, called PACK below. You may also add a new profile, calendar or
  test file. Change nothing else. If shared code needs a fix, report it.
- Run every harness command (tests, extraction, parity checks, studies) through scripts/sandbox.sh: --mode=build for
  tests and extraction, --mode=sweep (network-isolated) for studies; Stage-1 design workers run inside --mode=agent
  (network-enabled for CLI calls, zero real-bar parquets mounted). Git commits run on the host outside the sandbox.
  Exit codes 42, 44, 45, and 46 mean blocked (disk cap/headroom, manual load, code drift, or memory headroom). Stop and
  report. Never bypass 42, 45, or 46; --allow-high-load skips ONLY the 1-minute load check and is authorized around the
  clock under the owner's 2026-12-23 directive while sweeps stay serialized (HARNESS_SWEEP_SLOTS=1) with automatic
  in-place pause/resume on tight memory or disk headroom.
- Never open, summarize or plot data at or after the holdout cutoff. Opening the holdout is the owner's decision.

PHASE 0. HYPOTHESIS
- Write PACK/HYPOTHESIS.md: mechanism, instrument, parameters with expected directions, falsifier, data already seen,
  minimum gain, wrapper, baseline, max_ruin_prob, max_outlay, holdout files. Commit it before any backtest.
- If you can't name who pays and why, stop and say so.
- Check the profile and calendar against the data. Never borrow a calendar from another product group.
- Cut a development slice before the cutoff and record its SHA-256. Put every later file in HARNESS_QUARANTINE_FILES and
  show that each one is masked.
- Treat the 18-future archive (2019 to 2026-12-08) as already seen for any strategy that descends from earlier work.

PHASE 1. SIGNAL
- Write PACK/strategy.py with generate_events(grid, instrument, params). Return int64 rows in GENERIC_EVENT_COLUMNS
  order: day, dec_m, sleeve, side, stop_ticks, target_ticks, exit_m. Decide on the close. The engine fills at the next
  open. No trade may be held past session_end.
- Run assert_causal_strategy for every arm at 5 or more probes, and repeat once with all later bars set to NaN,
  checking that the event prefix at or before each probe matches the full-grid prefix. Show that a deliberately peeking
  version fails.
- Test six trades worked out by hand: target, stop, gap through the stop, a bar that touches both, timed exit, half-day.

PHASE 2. EXECUTION
- Report gates A, B, C and D separately, each with a status and a receipt. Missing evidence is BLOCKED or UNCALIBRATED,
  never PASS. Never add slippage on top of an all-in fee. Never invent a fill price beyond the displayed size.

PHASE 3. WRAPPER
- New strategy: baseline_key="no_trade" with explicit max_ruin_prob and max_outlay.
- Change to a running strategy: run against no_trade and against the incumbent. The same challenger arm must pass both.
- Use prop_bridge.run_prop_study for approved prop firms on MNQ, MES or MGC. Use mffu_sim.py for MyFundedFutures v3.
  Keep Phase 3 standalone and align its diagnostics to MNQ dates. DirectAccountConfig is for direct brokerage only.
  Respect the coverage restrictions in the wrapper table. Never act on single-feed, partial or incomplete-news evidence.

PHASE 4. STUDY
- Commit first. Put the commit in study_id and the data file's hash in dataset_id.
- Use a new ledger at PACK/ledger/trials.jsonl. Keep the MNQ pack ledger separate. Seed `mnq_incumbent` with at least 113,231 prior trials. Independent prop families retain a zero seed across retries and transfers.
- The ledger is append-only. Never edit, delete or replace a row, and never start a second ledger to get a cleaner count.
  Every run on real bars counts, including crashes and ideas you dropped.
- Use run_generic_study for direct accounts. For prop studies use the registered runner and phase, at most two
  monotonic parameters, four arms, two eras and B >= max(1000, 10*s*(s+1)).
- Report the verdict exactly as returned. Then state the study number s, alpha_s = 0.10 / (s * (s + 1)), and whether
  p_adj is at or below it in every primary base row. Check whether target-first pricing would change the decision. If it
  would, the verdict is INSUFFICIENT_EVIDENCE.
- After KEEP or INSUFFICIENT_EVIDENCE, stop. Don't change the grid and try again.
- After CHANGE, freeze the code and parameters, write PACK/HANDOFF_TO_LIVE_OPS.md, and keep Phase 2 and 3 holdouts locked.

PHASE 5 belongs to the live-ops delivery cycle (`AGENTS.md` standing deployment authority `2026-12-24`): independent
two-model-family review, candidate-specific Gate B, clean CI, a dry run, one unit (30 matched qualified fills with
independent provenance + measured-cost rescore), then full size during verified-flat CME breaks with rollback and
Telegram confirmation. Research sandboxes retain zero deployment authority.

REPORT
Lead with the verdict and what it means in dollars. Then give the gain and 90% interval per era, p_adj against alpha_s,
every stress run, ruin and worst-5% outlay, the ambiguous-bar check, N_years, all four gate statuses, the ledger head and
the commit. End with what you did not check. Report a negative result as plainly as a positive one. Leave out names, home
paths, hostnames, IP addresses and account numbers.
```
