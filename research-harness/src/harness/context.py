"""Firewalled, causality-enforced multi-layer market context loader for research-harness.

Loads verified auxiliary market layers (US macro/FOMC calendar, prior-session volatility term structure,
Treasury yields, dealer QQQ gamma/vanna/charm exposure, CME open interest, 1-minute cross-asset bars,
1-minute top-of-book spreads/imbalance, 1-minute QQQ signed order flow, and 2010-2018 pre-MNQ NQ bars)
aligned 1-to-1 with `harness.data.BarGrid`.

Causality guarantees:
  1. Split firewall: refuses data after 2021 in Pass 1, after 2023 in full development, and after
     2026-07-31 unconditionally. Checks Parquet footers before loading rows.
  2. Daily causality guarantee: asserts every `prior_*_eod_date < date`, and enforces explicit
     `prior_*_pub_date < date` (with `prior_*_eod_date < prior_*_pub_date`) for next-morning
     publications (`rate_sofr`, `cme_*`) so bond holidays and exchange closures cannot leak.
  3. Exact bar-close alignment: bar-open ET feeds (`qqq_orderflow_1m`, `qqq_ohlcv_1m`) convert to
     America/Chicago and shift +1 minute so column `m` is closed at or before `grid.C[:, m]`.
  4. NaN-truncation propagation: masks context rows/cells where `grid.C` is non-finite so
     `lucid_bridge.verify_causality_suite` catches lookahead on external context layers too.
"""
from __future__ import annotations

from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from . import data, datasets

TZ_ET = ZoneInfo("America/New_York")
TZ_CT = data.CHICAGO

HUB_STOCKS = ("SPY", "QQQ", "XLK", "SMH", "SOXX", "IWM", "RSP", "HYG", "TLT")
HUB_SPREADS = (("QQQ", "SPY"), ("SMH", "QQQ"), ("XLK", "RSP"), ("HYG", "TLT"), ("IWM", "SPY"))
HUB_INDICES = ("VXTLT", "TYVIX", "COR1M", "COR3M", "TNX", "OVX", "GVZ", "RVX")
HUB_DAILY = datasets.HUB_DAILY
HUB_FIELDS = (
    *(f"ret_{s.lower()}" for s in HUB_STOCKS),
    *(f"spread_{a.lower()}_{b.lower()}" for a, b in HUB_SPREADS),
    *(f"{prefix}_{s.lower()}" for s in HUB_INDICES for prefix in ("eod", "diff")),
)

# Minute-context feed specifications: (filename, time_col, timezone, bar_open_shift_min, default_cols)
MINUTE_CONTEXT_SPECS: dict[str, tuple[str, str, str, int, tuple[str, ...]]] = {
    "cross_zn_1m": ("cross_zn_1m.parquet", "time", "CT", 0, ("open", "high", "low", "close", "volume")),
    "cross_zt_1m": ("cross_zt_1m.parquet", "time", "CT", 0, ("open", "high", "low", "close", "volume")),
    "cross_es_1m": ("cross_es_1m.parquet", "time", "CT", 0, ("open", "high", "low", "close", "volume")),
    "cross_nq_1m": ("cross_nq_1m.parquet", "time", "CT", 0, ("open", "high", "low", "close", "volume")),
    "bbo_mnq_1m": ("bbo_mnq_1m.parquet", "ts_ct", "CT", 0, ("mid", "spread_ticks", "bid_sz", "ask_sz", "quote_imb", "count_imb")),
    "bbo_nq_1m": ("bbo_nq_1m.parquet", "ts_ct", "CT", 0, ("mid", "spread_ticks", "bid_sz", "ask_sz", "quote_imb", "count_imb")),
    "bbo_es_1m": ("bbo_es_1m.parquet", "ts_ct", "CT", 0, ("mid", "spread_ticks", "bid_sz", "ask_sz", "quote_imb", "count_imb")),
    "bbo_mes_1m": ("bbo_mes_1m.parquet", "ts_ct", "CT", 0, ("mid", "spread_ticks", "bid_sz", "ask_sz", "quote_imb", "count_imb")),
    "qqq_orderflow_1m": (
        "qqq_orderflow_1m.parquet",
        "minute_et",
        "ET",
        1,
        ("buy_vol", "sell_vol", "signed_vol", "total_vol", "ofi", "vwap", "mean_spread_bps", "mean_quote_imb", "trades"),
    ),
    "qqq_ohlcv_1m": ("qqq_ohlcv_1m.parquet", "timestamp", "ET", 1, ("open", "high", "low", "close", "volume", "vwap")),
    "vxn_1m": ("vxn_1m.parquet", "timestamp", "ET", 0, ("price",)),
    "vvix_1m": ("vvix_1m.parquet", "timestamp", "ET", 0, ("price",)),
    "vix_1m": ("vix_1m.parquet", "timestamp", "ET", 0, ("price",)),
    # An evening publication misses the overnight open. Expose it only on the next cash session's bars.
    HUB_DAILY: (f"{HUB_DAILY}.parquet", "available_et", "ET", 1, HUB_FIELDS),
}


@contextmanager
def development_only(*, pass1_only: bool | None = None) -> Iterator[None]:
    """Pin all threads to staged development data without changing archive-friction permissions."""
    with data._horizon_lock:
        horizon = data.research_horizon(dev_train=True, pass1_only=pass1_only)
        data._development_horizons.append(horizon)
    try:
        yield
    finally:
        # Overlapping callbacks can exit in a different order than they entered.
        with data._horizon_lock:
            data._development_horizons.remove(horizon)


def context_root(*, dev_train: bool | None = None, dev_only: bool = False,
                 context_dir: str | Path | None = None) -> Path:
    horizon = data.research_horizon(dev_train=dev_train, dev_only=dev_only)
    root = datasets.context_dir(dev_train=horizon != data.RESEARCH)
    if context_dir is not None:
        if (dev_only or data._development_horizons) and Path(context_dir) != root:
            raise PermissionError("Cannot override staged development context directory")
        return Path(context_dir)
    return root


def _enforce_date_cutoff(dates: pd.Series, label: str, limit: str) -> None:
    if not len(dates):
        return
    max_d = str(dates.astype(str).str.slice(0, 10).max())
    if max_d > limit:
        raise data.QuarantineError(f"{label}: newest date {max_d} exceeds allowed cutoff {limit}")


# Next-morning / post-open published series must store their actual publication date (`prior_*_pub_date`)
# and guarantee `prior_*_pub_date < date` (and `prior_*_eod_date < prior_*_pub_date`) whenever any value
# column is non-null, so bond-market holidays (e.g., Veterans Day) and exchange closures cannot leak.
_PUB_DATE_GUARDS: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    ("prior_sofr_pub_date", "prior_sofr_eod_date", ("rate_sofr",)),
    ("prior_cme_pub_date", "prior_cme_eod_date", ("cme_",)),
)


def _check_daily_publication(df: pd.DataFrame, path: Path) -> None:
    for col in df.columns:
        if col.startswith("prior_") and (col.endswith("_eod_date") or col.endswith("_pub_date")):
            valid = df[col].notna()
            if not (df.loc[valid, col].astype(str) < df.loc[valid, "date"].astype(str)).all():
                raise ValueError(f"Lookahead detected in {path}: {col} >= date")

    for pub_col, eod_col, matchers in _PUB_DATE_GUARDS:
        val_cols = [
            c for c in df.columns
            if any((c.startswith(m) if m.endswith("_") else c == m) for m in matchers)
        ]
        if not val_cols:
            continue
        has_val = df[val_cols].notna().any(axis=1)
        if not has_val.any():
            continue
        if pub_col not in df.columns:
            raise ValueError(f"Overnight lookahead guard missing {pub_col} for {val_cols} in {path}")
        if not df.loc[has_val, pub_col].notna().all():
            raise ValueError(f"Overnight lookahead guard null {pub_col} where {val_cols} present in {path}")
        if not (df.loc[has_val, pub_col].astype(str) < df.loc[has_val, "date"].astype(str)).all():
            raise ValueError(f"Overnight lookahead detected in {path}: {pub_col} >= date")
        if eod_col in df.columns:
            both = has_val & df[eod_col].notna()
            if not (df.loc[both, eod_col].astype(str) < df.loc[both, pub_col].astype(str)).all():
                raise ValueError(f"Invalid publication ordering in {path}: {eod_col} >= {pub_col}")


def load_daily_context(
    grid: data.BarGrid,
    *,
    dev_train: bool | None = None,
    dev_only: bool = False,
    context_dir: str | Path | None = None,
) -> pd.DataFrame:
    """Load `daily_context.parquet` aligned 1-to-1 with `grid.dates`, enforcing causality and truncation masking."""
    root = context_root(dev_train=dev_train, dev_only=dev_only, context_dir=context_dir)
    path = root / "daily_context.parquet"
    if not path.is_file():
        raise FileNotFoundError(f"Missing daily context file: {path}")
    horizon = data.research_horizon(dev_train=dev_train, dev_only=dev_only)
    check_context_bounds(path, horizon)
    df = pd.read_parquet(path)
    _enforce_date_cutoff(df["date"], str(path), horizon[0])

    _check_daily_publication(df, path)
    df["date"] = df["date"].astype(str).str.slice(0, 10)
    df = df.drop_duplicates("date", keep="last").set_index("date")
    aligned = df.reindex(grid.dates).reset_index().rename(columns={"index": "date"})

    # Propagate NaN-truncation probes so peeking at future days is caught by verify_causality_suite.
    active_days = np.isfinite(grid.C).any(axis=1)
    if not active_days.all():
        mask_rows = ~active_days
        for col in aligned.columns:
            if col == "date":
                continue
            if pd.api.types.is_numeric_dtype(aligned[col]):
                aligned[col] = aligned[col].astype(np.float64)
                aligned.loc[mask_rows, col] = np.nan
            else:
                aligned.loc[mask_rows, col] = None
    return aligned


def _to_naive_ct_bar_close(ts: pd.Series, tz_name: str, shift_min: int) -> pd.Series:
    s = pd.to_datetime(ts)
    if tz_name == "ET":
        if s.dt.tz is None:
            s = s.dt.tz_localize(TZ_ET, nonexistent="shift_forward", ambiguous="NaT")
        s = s.dt.tz_convert(TZ_CT).dt.tz_localize(None)
    elif tz_name == "CT":
        if s.dt.tz is not None:
            s = s.dt.tz_convert(TZ_CT).dt.tz_localize(None)
    else:
        raise ValueError(f"Unsupported timezone tag: {tz_name!r}")
    if shift_min:
        s = s + pd.Timedelta(minutes=shift_min)
    return s


_PRE2019_FILE = "nq_pre2019_ohlcv_1m.parquet"
_PRE2019_LIMIT = ("2018-12-31", "2019-01-01T00:00:00Z")


def _minute_spec(path: Path) -> tuple[str, str, int]:
    if path.name == _PRE2019_FILE:
        return "ts_ct", "CT", 1
    spec = MINUTE_CONTEXT_SPECS.get(path.stem)
    if spec is None or spec[0] != path.name:
        raise ValueError(f"Unrecognized context file: {path.name}")
    return spec[1:4]


def check_context_bounds(path: Path, horizon: tuple[str, str]) -> None:
    """Check both supplied dates and the session implied by the actual bar-close timestamp."""
    if path.name == "daily_context.parquet":
        data.check_parquet_bounds(path, horizon, date_col="date")
        return
    time_col, zone, shift = _minute_spec(path)
    horizon = datasets.context_horizon(path.stem, horizon)
    pre2019 = path.name == _PRE2019_FILE
    data.check_parquet_bounds(
        path, _PRE2019_LIMIT if pre2019 else horizon, date_col="trade_date" if pre2019 else "date",
        time_col=time_col, source_zone=TZ_ET if zone == "ET" else TZ_CT, timestamp_mode="open" if shift else "close",
    )


def check_hub_clock(df: pd.DataFrame, name: str) -> None:
    """Verify exact Eastern snapshots and the single allowed publication date on the pinned cash calendar."""
    if name not in datasets.HUB_CONTEXT:
        return
    stamp = df[MINUTE_CONTEXT_SPECS[name][1]]
    if stamp.dt.tz is not None or stamp.isna().any() or stamp.duplicated().any():
        raise ValueError(f"{name}: expected unique naive Eastern timestamps")
    dates = stamp.dt.normalize()
    if not (dates.dt.strftime("%Y-%m-%d") == df["date"]).all():
        raise ValueError(f"{name}: timestamp and date disagree")
    cal = data.load_calendar("us_equities_nyse")
    opened = dates + pd.Timedelta(minutes=cal.open_minute_of_day())
    if name == "vix_1m":
        end = opened + pd.Timedelta(minutes=cal.regular_session_length_min)
        if not (stamp.between(opened, end) & (stamp == stamp.dt.floor("min"))).all():
            raise ValueError("VIX requires exact minute snapshots from 09:30 through 16:00 ET")
    else:
        prior = np.busday_offset(dates.to_numpy(dtype="datetime64[D]"), -1, holidays=sorted(cal.full_holidays))
        if not (stamp == opened).all() or not np.array_equal(df["prior_hub_eod_date"], prior.astype(str)):
            raise ValueError("Expected the previous cash session's report at the next regular open")


def extract_pass1_context() -> dict[str, str]:
    """Re-slice each verified layer by both its date and its actual session, retaining all warm-up rows."""
    sources = datasets.verified_context_hashes(dev_train=True, pass1_only=False)
    if not sources:
        raise ValueError("Missing verified development context")
    src = datasets.context_dir(dev_train=True, pass1_only=False)
    dst = datasets.context_dir(dev_train=True, pass1_only=True)
    limit = data.PASS1_CUTOFF[0]
    entries = []
    for name in sources:
        path = src / name
        df = pd.read_parquet(path)
        date_col = "trade_date" if name == _PRE2019_FILE else "date"
        keep = df[date_col].astype(str).str.slice(0, 10) <= limit
        if name == "daily_context.parquet":
            _check_daily_publication(df, path)
        else:
            column, zone, shift = _minute_spec(path)
            check_hub_clock(df, path.stem)
            closed = _to_naive_ct_bar_close(df[column], zone, shift)
            days = data._closed_local_trading_days(closed, data.load_calendar("cme_equity_index"))
            keep &= closed.notna() & (days <= np.datetime64(limit, "D").astype(np.int64))
        out = df.loc[keep].copy()
        # A sliced categorical column still carries the dictionary of discarded rows.
        for column in out.select_dtypes(include="category"):
            out[column] = out[column].cat.remove_unused_categories()
        digest = data._write_parquet_atomic(out, dst / name)
        entries.append(f"{digest}  {name}")
    data._publish_manifest(dst / "MANIFEST.sha256", entries)
    return datasets.verified_context_hashes(dev_train=True, pass1_only=True)


def load_minute_context(
    grid: data.BarGrid,
    name: str,
    columns: Sequence[str] | None = None,
    *,
    dev_train: bool | None = None,
    dev_only: bool = False,
    context_dir: str | Path | None = None,
) -> dict[str, np.ndarray]:
    """Load a 1-minute context feed aligned to `grid` (`[nd, 1381]`), masking non-finite `grid.C` cells."""
    if name not in MINUTE_CONTEXT_SPECS:
        raise ValueError(f"Unknown minute context {name!r}; expected one of {sorted(MINUTE_CONTEXT_SPECS)}")
    fname, time_col, tz_name, shift_min, default_cols = MINUTE_CONTEXT_SPECS[name]
    cols = tuple(default_cols) if columns is None else tuple(columns)
    if name in datasets.HUB_CONTEXT and not set(cols).issubset(default_cols):
        raise ValueError(f"Unknown {name} columns: {cols}")
    root = context_root(dev_train=dev_train, dev_only=dev_only, context_dir=context_dir)
    path = root / fname
    if not path.is_file():
        raise FileNotFoundError(f"Missing minute context file: {path}")

    horizon = data.research_horizon(dev_train=dev_train, dev_only=dev_only)
    check_context_bounds(path, horizon)
    read_cols = {time_col, "date", *cols}
    if name == HUB_DAILY:
        read_cols.add("prior_hub_eod_date")
    df = pd.read_parquet(path, columns=sorted(read_cols))
    _enforce_date_cutoff(df["date"], str(path), datasets.context_horizon(name, horizon)[0])
    check_hub_clock(df, name)

    closed_ct = _to_naive_ct_bar_close(df[time_col], tz_name, shift_min)
    valid_ts = closed_ct.notna().to_numpy()
    if not valid_ts.any():
        return {c: np.full(grid.C.shape, np.nan, dtype=np.float64) for c in cols}

    stamp = closed_ct[valid_ts].to_numpy().astype("datetime64[m]").astype(np.int64)
    day = (stamp - 1021) // 1440 + 1
    minute = stamp - 1020 - (day - 1) * 1440
    limit_day = np.datetime64(horizon[0], "D").astype(np.int64)
    if int(day.max()) > int(limit_day):
        bad_day = str(np.datetime64(int(day.max()), "D"))
        raise data.QuarantineError(f"{path}: timestamp CME session {bad_day} exceeds cutoff {horizon[0]}")

    day_idx = np.searchsorted(grid.days, day)
    in_bounds = (day_idx < len(grid.days)) & (minute >= 1) & (minute <= data.LAST_M)
    in_bounds[in_bounds] &= grid.days[day_idx[in_bounds]] == day[in_bounds]

    rows = day_idx[in_bounds]
    m_cols = minute[in_bounds]
    finite_mask = np.isfinite(grid.C)

    out: dict[str, np.ndarray] = {}
    src_valid = df.loc[valid_ts]
    for col in cols:
        arr = np.full(grid.C.shape, np.nan, dtype=np.float64)
        vals = src_valid[col].to_numpy(dtype=np.float64)[in_bounds]
        if name == HUB_DAILY:
            arr[rows, 931:] = vals[:, None]
        else:
            arr[rows, m_cols] = vals
        # Propagate BarGrid NaN-truncation so verify_causality_suite catches intraday context peeking.
        arr[~finite_mask] = np.nan
        out[col] = arr
    return out


def load_pre2019_nq_grid(*, dev_only: bool = False, context_dir: str | Path | None = None) -> data.BarGrid:
    """Load the 2010-2018 full-size NQ 1-minute BarGrid (strictly <= 2018-12-31) for extended validation."""
    root = context_root(dev_only=dev_only, context_dir=context_dir)
    path = root / _PRE2019_FILE
    if not path.is_file():
        raise FileNotFoundError(f"Missing pre-2019 NQ file: {path}")
    check_context_bounds(path, _PRE2019_LIMIT)
    df = pd.read_parquet(path, columns=["ts_ct", "open", "high", "low", "close", "volume", "trade_date"])
    max_d = str(pd.Series(df["trade_date"]).astype(str).max())
    if max_d > "2018-12-31":
        raise data.QuarantineError(f"Pre-2019 NQ file contains post-2018 date {max_d}")

    # Databento ohlcv-1m ts_ct is bar-open; +1 min converts strictly to bar-close matching BarGrid.
    closed_ct = _to_naive_ct_bar_close(df["ts_ct"], "CT", 1)
    stamp = closed_ct.to_numpy().astype("datetime64[m]").astype(np.int64)
    day = (stamp - 1021) // 1440 + 1
    minute = stamp - 1020 - (day - 1) * 1440
    pre_limit = np.datetime64("2018-12-31", "D").astype(np.int64)
    if len(day) and int(day.max()) > int(pre_limit):
        raise data.QuarantineError(f"Pre-2019 NQ timestamp exceeds 2018-12-31: {np.datetime64(int(day.max()), 'D')}")
    keep = (minute >= 1) & (minute <= data.LAST_M) & ((day + 3) % 7 < 5) & (day <= np.datetime64("2018-12-31").astype(np.int64))

    days, row = np.unique(day[keep], return_inverse=True)
    col = minute[keep]
    dates = days.astype("datetime64[D]").astype(str).tolist()
    # Deduplicate any overlapping roll minute deterministically by keeping last bar.
    grids = {}
    for name in data.OHLCV:
        arr = np.full((days.size, data.LAST_M + 1), np.nan, dtype=np.float64)
        arr[row, col] = df[name].to_numpy(dtype=np.float64)[keep]
        grids[name] = arr
    # Infer pre-2019 early closes from the last observed session bar (pinned CME table starts 2019-05-06).
    has_bar = np.isfinite(grids["close"])
    last_bar = data.LAST_M - np.argmax(has_bar[:, ::-1], axis=1)
    session_end = np.where(last_bar <= data.CASH_LAST_M, last_bar, data.LAST_M).astype(np.int64)
    ref = np.array([data._reference_minute(d) for d in days], dtype=np.int64)
    return data.BarGrid(
        days=days,
        dates=dates,
        O=grids["open"],
        H=grids["high"],
        L=grids["low"],
        C=grids["close"],
        V=grids["volume"],
        ref=ref,
        session_end=session_end,
        is_shortened=session_end <= data.CASH_LAST_M,
        dataset_id="nq_pre2019_unadj_1m",
        cutoff_utc="2019-01-01T00:00:00Z",
        symbol="NQ",
        price_adjustment="unadjusted",
    )
