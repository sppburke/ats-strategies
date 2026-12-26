"""Gate D. Causal TBBO windows, burst-depleted L1 quotes, latency bands and pinned fixtures.

A TBBO record pairs one trade with the top of book immediately before it. Trades that share an exchange
timestamp repeat one frozen snapshot, so what is left for the next order is that snapshot minus the whole
burst. Deeper levels are never visible: an order the residual cannot cover is tagged
`unmodelable_without_MBP10` instead of being given an invented sweep price.

Build the cache in two steps, with PYTHONPATH=src, because no one interpreter has both dependencies:

    python3 -m harness.tbbo boundaries                                                     # needs Numba
    /mnt/data/market-data/local/futures/cme-1s/.venv/bin/python -m harness.tbbo extract    # needs databento
"""
import argparse
import hashlib
import json
import math
import os
import re
import statistics
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from .data import (CHICAGO, STATE_ROOT, _resolve_hub_path, check_parquet_bounds, cme_session_end,
                   load_nt_backadj, load_unadj_dev, research_horizon)

BOUNDARIES = STATE_ROOT / "data" / "mnq_tbbo_boundaries_202601_05.parquet"
WINDOWS = STATE_ROOT / "data" / "mnq_tbbo_windows_202601_05.parquet"
ARCHIVE_NAME = "post2023_archive_fixtures.json"
DRIFT = STATE_ROOT / "inputs" / "drift_latest.json"
PHYSICS = STATE_ROOT / "inputs" / "execution_physics.json"
PHYSICS_SCHEMA = "execution_physics.v1"
DEPLOYMENT_SCHEMA = "execution_physics.v2"
PUBLIC_BATCH_SIZE = 30
MAX_CLOCK_OFFSET_BOUND_MS = 50.0
_ENTRY_DISPATCH_STAGES = ("barToSub", "watch", "recon", "total", "save", "brackets", "check", "enter")
_SIZE_BUCKETS = ("1-5", "6-19", "20-40")
_REQUIRED_SLOTS = ("VORB", "VBreak2")
_ALLOWED_SLOTS = ("VORB", "VBreak2", "Night")
_PHYSICS_TOP_KEYS = frozenset(
    (
        "schema_version",
        "generated_utc",
        "source_sha256",
        "status",
        "v48_distinct_trades",
        "total_booked_trades",
        "pre_v48_trades",
        "unverified_trades",
        "min_required",
        "min_slot_required",
        "min_bucket_required",
        "leg_slippage_ticks",
        "slot_strata",
        "size_strata",
        "mean_verified_rt_fee_usd",
        "latency_ms",
    )
)
_LEGACY_COUNTS = ("total_booked_trades", "pre_v48_trades", "unverified_trades")
_DEPLOYMENT_KEYS = (_PHYSICS_TOP_KEYS - {"generated_utc", "source_sha256", *_LEGACY_COUNTS}
                    | {"deployment_mode", "deployment_id", "verified_rt_fee_n"})
_STAT_KEYS = frozenset(("n", "mean", "p50", "p95"))
_FORBIDDEN_PHYSICS_KEYS = frozenset({
    "pnl", "net", "profit", "win", "loss", "side", "price", "room", "equity", "ev", "balance", "cash", "floor",
    "direction", "wins", "losses", "win_rate", "win_pct", "net_usd", "net_actual", "net_modeled",
    "liveAvgEntry", "liveAvgExit", "liveExpectedExit", "signalBarClose", "twinEntryOpen", "twinExitPrice",
    "liveNetActualUSD", "liveNetModeledUSD", "twinNetModeledUSD", "totalModelDriftUSD",
    "stop", "target", "timed", "stoploss", "stop_loss", "profittarget", "profit_target",
    "fpx", "exitreason", "exit_reason", "liveexitreason", "twinexitreason", "timedexit", "sessionclose",
})
BBO_1S = _resolve_hub_path(
    "futures/cme-1s/bbo_1s/MNQ_v0_bbo1s_2026-01-01_to_2026-05-22.parquet",
    Path("/mnt/data/cme-futures-1s/bbo_1s/MNQ_v0_bbo1s_2026-01-01_to_2026-05-22.parquet"),
)
RAW_TBBO = (
    Path(os.environ["MNQ_TBBO_DBN"])
    if os.environ.get("MNQ_TBBO_DBN")
    else _resolve_hub_path(
        "futures/databento/depth/glbx-mdp3-20260101-20260522.mnq-fut.tbbo.dbn",
        Path.home() / "git/reverse-engineered-trading/data/market-data/depth/glbx-mdp3-20260101-20260522.mnq-fut.tbbo.dbn",
    )
)

TICK = 0.25
MS = 1_000_000
NS = 1_000 * MS
WINDOW_NS = 60 * NS
ROLL_NS = 1_773_781_200 * NS  # 2026-03-17T21:00Z: MNQH6 leads before it, MNQM6 from it on
ROLL_DATES = ("2026-03-16", "2026-03-17", "2026-03-18")
FIRST_DATE, LAST_DATE = "2026-01-02", "2026-05-21"  # the archive stops at 2026-05-21T23:59:59Z
ENTRY_CLOCK, COVER_CLOCK = 1021, 1095  # 10:01 and 11:15 CT, in minutes after 17:00 CT
SLEEVES = {2: ("VORB", 1095), 3: ("VBreak2", 1290)}  # event type: name and scheduled exit minute
LATENCIES_MS = (0, 100, 200, 500, 650, 1000, 2000)
SIZES = (1, 5, 20, 40)  # micros, summed over the fleet

SCHEMA = pa.schema([
    ("raw_ordinal", pa.int64()), ("ts_event_ns", pa.int64()), ("ts_recv_ns", pa.int64()),
    ("sequence", pa.int64()), ("price", pa.float64()), ("size", pa.int64()), ("side", pa.string()),
    ("bid_px", pa.float64()), ("ask_px", pa.float64()), ("bid_sz", pa.int64()), ("ask_sz", pa.int64()),
    ("symbol", pa.string()),
])
DBN_NAMES = {"ts_event": "ts_event_ns", "ts_recv": "ts_recv_ns", "bid_px_00": "bid_px",
             "ask_px_00": "ask_px", "bid_sz_00": "bid_sz", "ask_sz_00": "ask_sz"}

LAST_PRE_V48_DATE = "2026-12-22"  # DISCOVERY.md section 3: v46, then v47, traded through this session
BOOKED = ("MATCHED", "PHANTOM_SIGNAL", "PENDING", "DRILL")  # the drift report's own booked statuses
FORWARD_OVERALL_RT_BANDS = (
    (3, 21.0, 47.0),
    (5, 16.0, 31.0),
    (10, 13.0, 19.0),
    (20, 10.0, 13.0),
    (30, 9.0, 11.0),
)
FORWARD_MIN_REGIME_FILLS = 3
FORWARD_MIN_PAUSE_STOP_FILLS = 30
FORWARD_PAUSE_LIMIT_TICKS = 10.0
FORWARD_STOP_LIMIT_TICKS = 15.0
_FORWARD_SUPPORTED_BOTS = frozenset(("FastEval50K", "FastFunded50K"))
_FORWARD_CALIBRATION_SLOTS = frozenset(("VORB", "VBreak2"))
_FORWARD_PENDING_STATUSES = frozenset(("PENDING", "PENDING_LIVE_LOG"))
_FORWARD_UNSETTLED_VALUES = frozenset(("UNPROVEN", "UNSETTLED"))
_FORWARD_PARITY_MISMATCH_STATUSES = frozenset(("MISSED_UNEXPLAINED", "PHANTOM_SIGNAL"))


def ct_ns(date, minute):
    """UTC nanoseconds of the bar close `minute` minutes after the prior evening's 17:00 CT open."""
    wall = datetime.fromisoformat(date) + timedelta(minutes=int(minute) - 420)
    return int(wall.replace(tzinfo=CHICAGO).timestamp()) * NS


def archive_fixtures():
    if os.getenv("HARNESS_DEV_TRAIN") == "1" or os.getenv("HARNESS_PASS1_ONLY") == "1":
        raise PermissionError("Measured archive unavailable during development")
    archive = Path(os.environ.get("HARNESS_STATE") or STATE_ROOT) / "inputs" / ARCHIVE_NAME
    checksum = archive.with_suffix(".json.sha256")
    if archive.parent.is_symlink() or any(path.is_symlink() or not path.is_file() for path in (archive, checksum)):
        raise ValueError("Missing or invalid measured archive or checksum")
    payload = archive.read_bytes()
    if checksum.read_text().split() != [hashlib.sha256(payload).hexdigest(), archive.name]:
        raise ValueError("Measured archive SHA-256 mismatch")
    return json.loads(payload)


def __getattr__(name):
    if name in ("SPD032_PUBLISHED", "SPD011_PUBLISHED"):
        return archive_fixtures()[name]
    raise AttributeError(name)


def fixed_clock_dates():
    """Sessions still trading at 11:15 CT before roll exclusions."""
    days = pd.bdate_range(FIRST_DATE, LAST_DATE).strftime("%Y-%m-%d")
    return [day for day in days if cme_session_end(day) > COVER_CLOCK]


def signal_boundaries(grid, events):
    """One row per VORB or VBreak2 signal on the tape, with its decision and scheduled-exit instants."""
    rows = []
    for day, minute, kind, side in events[:, :4].astype(np.int64):
        date = grid.dates[day]
        if kind in SLEEVES and FIRST_DATE <= date <= LAST_DATE:
            sleeve, exit_minute = SLEEVES[kind]
            rows.append((grid.dataset_id, sleeve, date, int(side), ct_ns(date, minute), ct_ns(date, exit_minute)))
    return pd.DataFrame(rows, columns=["dataset", "sleeve", "date", "side", "entry_ns", "exit_ns"])


def check_quote_bounds(path: Path, *, source: Path | None = None) -> None:
    columns = {
        WINDOWS.name: {"ts_event_ns": "ns", "ts_recv_ns": "ns"},
        BOUNDARIES.name: {"entry_ns": "ns", "exit_ns": "ns"},
        BBO_1S.name: {"ts_sec": "s"},
    }
    # An event in the 17:00 CT minute already belongs to the next trading session.
    check_parquet_bounds(path, research_horizon(dev_train=False), timestamp_mode="open",
                         epoch_columns=columns[(source or path).name])


def write_boundaries(out_path=BOUNDARIES):
    """Signals of both bar series: `unadj_dev` for research, `nt_backadj` for the published fixtures."""
    from .signals import build_events  # needs Numba, which the extraction interpreter lacks

    grids = (load_unadj_dev(), load_nt_backadj("research"))
    table = pd.concat([signal_boundaries(grid, build_events(grid)[1]) for grid in grids], ignore_index=True)
    pq.write_table(pa.Table.from_pandas(table, preserve_index=False), out_path)
    return {"/".join(key): int(n) for key, n in table.groupby(["dataset", "sleeve"]).size().items()}


def merge_windows(boundaries_ns):
    """Sorted, disjoint [start, end] intervals reaching 60s either side of every boundary."""
    at = np.unique(np.asarray(boundaries_ns, dtype=np.int64))
    if not at.size:
        raise ValueError("no boundaries to extract around")
    opens = np.r_[True, np.diff(at) > 2 * WINDOW_NS]
    closes = np.r_[opens[1:], True]
    return at[opens] - WINDOW_NS, at[closes] + WINDOW_NS


def in_windows(ts_ns, starts, ends):
    """Whether each timestamp falls inside one of the disjoint intervals, edges included."""
    slot = np.searchsorted(starts, ts_ns, side="right") - 1
    return (slot >= 0) & (ts_ns <= ends[slot])


def extract_tbbo_windows(boundaries_ns, source=RAW_TBBO, out_path=WINDOWS, count=500_000):
    """Stream the raw DBN once and cache every front-month record near a boundary."""
    import databento as db  # only the extraction interpreter has it

    starts, ends = merge_windows(boundaries_ns)
    store = db.DBNStore.from_file(source)
    # Avoiding map_symbols=True skips allocating 105M Python strings; fall back to chunk["symbol"] for unit-test mocks.
    mappings = getattr(store, "mappings", None)
    use_ids = isinstance(mappings, dict) and "MNQH6" in mappings and "MNQM6" in mappings
    if use_ids:
        h6_id = int(mappings["MNQH6"][0]["symbol"])
        m6_id = int(mappings["MNQM6"][0]["symbol"])
        stream = store.to_df(count=count, price_type="float", pretty_ts=False, map_symbols=False)
    else:
        stream = store.to_df(count=count, price_type="float", pretty_ts=False)

    tables, offset = [], 0
    for chunk in stream:
        ts = chunk["ts_event"].to_numpy(dtype=np.int64)
        rows = np.flatnonzero(in_windows(ts, starts, ends))
        if rows.size:
            if use_ids:
                want_id = np.where(ts[rows] < ROLL_NS, h6_id, m6_id)
                rows = rows[chunk["instrument_id"].to_numpy()[rows] == want_id]
            else:
                front = np.where(ts[rows] < ROLL_NS, "MNQH6", "MNQM6")
                rows = rows[chunk["symbol"].iloc[rows].astype(str).to_numpy() == front]
        if rows.size:
            kept = chunk.iloc[rows].reset_index().rename(columns=DBN_NAMES)
            if use_ids:
                kept["symbol"] = np.where(kept["ts_event_ns"].to_numpy(dtype=np.int64) < ROLL_NS, "MNQH6", "MNQM6")
            kept["raw_ordinal"] = offset + rows  # file position, the only order that survives ties
            tables.append(pa.table({field.name: kept[field.name].to_numpy(dtype=field.type.to_pandas_dtype())
                                    for field in SCHEMA}, schema=SCHEMA))
        offset += len(chunk)

    table = pa.concat_tables(tables) if tables else pa.Table.from_pylist([], schema=SCHEMA)
    partial = Path(out_path).with_suffix(".partial")
    pq.write_table(table, partial, compression="zstd")
    partial.replace(out_path)
    return {"records_streamed": offset, "rows_kept": table.num_rows, "windows": len(starts)}


class Tape:
    """Cached windows as arrays in raw file order, ready for causal lookups."""

    def __init__(self, windows):
        self.ts_event, ts_recv, self.price, self.size, self.bid_px, self.ask_px, self.bid_sz, self.ask_sz = (
            np.asarray(windows[name])
            for name in ("ts_event_ns", "ts_recv_ns", "price", "size", "bid_px", "ask_px", "bid_sz", "ask_sz"))
        self.side = np.array(list(windows["side"]), dtype="U1")
        if np.any(np.diff(np.asarray(windows["raw_ordinal"])) <= 0):
            raise ValueError("TBBO windows must stay in raw_ordinal order")

        # Exchange time can step back between records. A running minimum taken from the end keeps "last
        # record at or before t" a binary search without moving any record.
        self.clocks = {name: np.minimum.accumulate(ts[::-1])[::-1]
                       for name, ts in (("ts_event", self.ts_event), ("ts_recv", ts_recv))}

        opens = np.ones(self.side.size, dtype=bool)
        frozen = (self.ts_event, self.bid_px, self.ask_px, self.bid_sz, self.ask_sz)
        opens[1:] = np.any([column[1:] != column[:-1] for column in frozen], axis=0)
        self.burst_start = np.maximum.accumulate(np.where(opens, np.arange(opens.size), 0))

    def last_at(self, ts_ns, clock="ts_event"):
        """Index of the last record whose clock reads at or before `ts_ns`, else -1."""
        return int(np.searchsorted(self.clocks[clock], ts_ns, side="right")) - 1

    def first_print(self, ts_ns):
        """Price of the first trade at or after `ts_ns`, NaN when its window is missing."""
        i = int(np.searchsorted(self.clocks["ts_event"], ts_ns, side="left"))
        if i == self.price.size or self.ts_event[i] - ts_ns > WINDOW_NS:
            return np.nan
        return float(self.price[i])

    def deplete(self, first, last, order_side):
        """What prints `first..last` left at the touch an order would take, and why that cannot be trusted."""
        aggressor, touch, displayed = (
            ("B", self.ask_px, self.ask_sz) if order_side > 0 else ("A", self.bid_px, self.bid_sz))
        prints = slice(first, last + 1)
        ours = self.side[prints] == aggressor
        through = order_side * (self.price[prints][ours] - touch[last])
        if np.any(through > 0):
            return 0, "UNMODELABLE_SWEPT_L1"
        residual = max(0, int(displayed[last] - self.size[prints][ours][through == 0].sum()))
        return residual, "UNMODELABLE_AMBIGUOUS_PRINT" if np.any(through < 0) else None


def _tape(windows):
    return windows if isinstance(windows, Tape) else Tape(windows)


class CausalQuote(NamedTuple):
    """One look at L1. `executable_px` is set only when the residual touch covers the whole order."""

    status: str
    unmodelable_without_MBP10: bool = False
    executable_px: float | None = None
    bid_px: float | None = None
    ask_px: float | None = None
    bid_sz: int | None = None
    ask_sz: int | None = None
    residual_bid: int | None = None
    residual_ask: int | None = None
    age_ns: int | None = None

    @property
    def readable(self):
        """A fresh, uncrossed snapshot, whether or not it covers the order."""
        return self.residual_ask is not None

    def touch(self, order_side):
        return self.ask_px if order_side > 0 else self.bid_px


def query_causal_quote(windows, query_ts_ns, clock_mode, order_side, aggregate_order_qty,
                       feed_delay_ns=0, max_stale_ns=5 * NS):
    """The L1 price a fleet's simultaneous marketable demand could take at `query_ts_ns`.

    `ts_event` prices a fill at decision time plus order latency. `ts_recv` shows only what the capture had
    received, and `ts_event_plus_delay` what a feed running `feed_delay_ns` behind the exchange would show.
    Synchronized accounts share one book, so `aggregate_order_qty` is their combined quantity.
    """
    if order_side not in (1, -1) or aggregate_order_qty < 1:
        raise ValueError("order_side must be 1 or -1 and aggregate_order_qty at least 1")
    tape = _tape(windows)
    clock, cutoff = clock_mode, query_ts_ns
    if clock_mode == "ts_event_plus_delay":
        clock, cutoff = "ts_event", query_ts_ns - feed_delay_ns

    last = tape.last_at(cutoff, clock)
    if last < 0:
        return CausalQuote("MISSING_WINDOW")
    age = int(cutoff - tape.clocks[clock][last])
    if age > max_stale_ns:
        # Every boundary keeps 60s of tape before it, so a longer gap means nothing was cached here.
        return CausalQuote("MISSING_WINDOW" if age > WINDOW_NS else "STALE_QUOTE", age_ns=age)

    first = tape.burst_start[last]
    bid, ask = float(tape.bid_px[last]), float(tape.ask_px[last])
    book = {"bid_px": bid, "ask_px": ask, "bid_sz": int(tape.bid_sz[last]), "ask_sz": int(tape.ask_sz[last]),
            "age_ns": age}
    traded = set(tape.side[first:last + 1].tolist()) <= {"A", "B"}
    if not (traded and np.isfinite(bid) and np.isfinite(ask) and bid < ask):
        return CausalQuote("UNMODELABLE_CROSSED_OR_AUCTION", unmodelable_without_MBP10=True, **book)

    residual_bid, bid_flaw = tape.deplete(first, last, -1)
    residual_ask, ask_flaw = tape.deplete(first, last, 1)
    touch, residual, flaw = (ask, residual_ask, ask_flaw) if order_side > 0 else (bid, residual_bid, bid_flaw)
    if not flaw and aggregate_order_qty > residual:
        flaw = "UNMODELABLE_INSUFFICIENT_L1"
    return CausalQuote(flaw or "OK", unmodelable_without_MBP10=bool(flaw), executable_px=None if flaw else touch,
                       residual_bid=residual_bid, residual_ask=residual_ask, **book)


def _summary(label, ticks):
    mean, median, p90, p95 = [ticks.mean(), *np.percentile(ticks, [50, 90, 95])] if ticks.size else [np.nan] * 4
    return {f"{label}_mean_ticks": mean, f"{label}_median_ticks": median,
            f"{label}_p90_ticks": p90, f"{label}_p95_ticks": p95}


def feed_delay_summary(windows_df):
    """Quantiles of capture-vs-exchange feed delay (ts_recv_ns - ts_event_ns) in milliseconds."""
    delay_ms = (np.asarray(windows_df["ts_recv_ns"], dtype=np.int64)
                - np.asarray(windows_df["ts_event_ns"], dtype=np.int64)) / float(MS)
    if not delay_ms.size:
        return {"n": 0, "mean_ms": np.nan, "p50_ms": np.nan, "p90_ms": np.nan, "p95_ms": np.nan, "p99_ms": np.nan}
    p50, p90, p95, p99 = np.percentile(delay_ms, [50, 90, 95, 99])
    return {
        "n": int(delay_ms.size),
        "mean_ms": float(delay_ms.mean()),
        "p50_ms": float(p50),
        "p90_ms": float(p90),
        "p95_ms": float(p95),
        "p99_ms": float(p99),
    }


def calibrate_latency_bands(windows_df, boundaries, latencies_ms=LATENCIES_MS, sizes=SIZES,
                            clock_mode="ts_event"):
    """Coverage and adverse ticks, against the first print after each boundary of one dataset's signals.

    `supported_only_*` describes just the orders L1 can fill at that size, and is NaN when there are none.
    `unconditional_l1_move_*` tracks the touch over every readable quote. It is the same for all sizes and says
    nothing about filling them, so never quote it as the cost of an unsupported size.
    """
    tape = _tape(windows_df)
    signals = boundaries[~((boundaries["sleeve"] == "VORB") & boundaries["date"].isin(ROLL_DATES))]
    orders = pd.concat([
        signals.assign(leg="entry", at_ns=signals["entry_ns"], order_side=signals["side"]),
        signals.assign(leg="scheduled_exit", at_ns=signals["exit_ns"], order_side=-signals["side"]),
    ]).drop_duplicates(["sleeve", "leg", "at_ns", "order_side"])

    bands = []
    for (sleeve, leg), group in orders.groupby(["sleeve", "leg"], sort=False):
        legs = [(ns, side, tape.first_print(ns)) for ns, side in zip(group["at_ns"], group["order_side"])]
        for latency in latencies_ms:
            for size in sizes:
                quotes = [query_causal_quote(tape, ns + int(latency * MS), clock_mode, side, size)
                          for ns, side, _ in legs]
                move = np.array([side * (quote.touch(side) - benchmark) / TICK if quote.readable else np.nan
                                 for quote, (_, side, benchmark) in zip(quotes, legs)])
                measured = np.isfinite(move)
                supported = measured & [quote.status == "OK" for quote in quotes]
                supported_k = int(supported.sum())
                unmodelable_k = sum(quote.unmodelable_without_MBP10 for quote in quotes)
                stale_k = sum(quote.status == "STALE_QUOTE" for quote in quotes)
                bands.append({
                    "clock_mode": clock_mode, "sleeve": sleeve, "leg": leg, "latency_ms": latency,
                    "size": size, "total_N": len(quotes),
                    "supported_k": supported_k, "unmodelable_without_MBP10_k": unmodelable_k, "stale_k": stale_k,
                    "missing_k": len(quotes) - supported_k - unmodelable_k - stale_k,
                    **_summary("supported_only", move[supported]),
                    "unconditional_l1_move_n": int(measured.sum()),
                    **_summary("unconditional_l1_move", move[measured]),
                })
    return pd.DataFrame(bands)


def _touch_depth(tape, query_ts_ns, order_side):
    """Contracts at the touch as displayed, less the last print alone, and less its whole burst."""
    quote = query_causal_quote(tape, query_ts_ns, "ts_event", order_side, 1)
    if not quote.readable:
        return 0, 0, 0
    last = tape.last_at(query_ts_ns)
    left = [tape.deplete(first, last, order_side) for first in (last, tape.burst_start[last])]
    return quote.ask_sz if order_side > 0 else quote.bid_sz, *(0 if flaw else size for size, flaw in left)


def run_spd032_fixture(windows_df, bbo1s_path, vorb_boundaries):
    """A same-second BBO bucket sees the future, and displayed size may already be gone.

    The fixed-clock audit shorts at 10:01:00.671 CT and covers at 11:15:00.132 CT. The coverage audit counts
    VORB entries whose touch holds the whole order at 671 ms, at 529.5 ms, and at both (`k_paired`). Basis `raw`
    is the displayed size, `last_print` the published single-record depletion and `burst` the causal one.
    """
    published = archive_fixtures()["SPD032_PUBLISHED"]
    tape = _tape(windows_df)
    check_quote_bounds(Path(bbo1s_path), source=BBO_1S)
    bbo = pq.read_table(bbo1s_path, columns=["ts_sec", "bid_px", "ask_px"]).to_pandas()
    seconds = bbo["ts_sec"].to_numpy()
    future, round_trip = [], []
    for date in fixed_clock_dates():
        legs = ((ct_ns(date, ENTRY_CLOCK) + 671 * MS, -1), (ct_ns(date, COVER_CLOCK) + 132 * MS, 1))
        quotes = [query_causal_quote(tape, ns, "ts_event", side, 1) for ns, side in legs]
        if date in ROLL_DATES or not all(quote.readable for quote in quotes):
            continue
        idxs = [int(np.searchsorted(seconds, ns // NS, side="right")) - 1 for ns, _ in legs]
        if any(idx < 0 for idx in idxs):
            continue
        # The bucket holds the quote of its second's final print, which can come after the query.
        future.append([tape.ts_event[tape.last_at((ns // NS + 1) * NS - 1)] > ns for ns, _ in legs])
        buckets = [bbo.iloc[idx] for idx in idxs]
        round_trip.append(sum(side * (bucket["ask_px" if side > 0 else "bid_px"] - quote.touch(side)) / TICK
                              for (_, side), bucket, quote in zip(legs, buckets, quotes)))
    future_entry_k, future_cover_k = (int(k) for k in np.sum(future, axis=0))

    entries = vorb_boundaries[~vorb_boundaries["date"].isin(ROLL_DATES)]
    depth = np.array([[_touch_depth(tape, ns + int(ms * MS), side) for ms in (671, 529.5)]
                      for ns, side in zip(entries["entry_ns"], entries["side"])])  # signal, latency, basis
    coverage = []
    for i, basis in enumerate(("raw", "last_print", "burst")):
        for size in SIZES:
            covered = depth[:, :, i] >= size
            k_671, k_529 = (int(k) for k in covered.sum(axis=0))
            coverage.append({"basis": basis, "size": size, "k_671ms": k_671, "k_529_5ms": k_529,
                             "k_paired": int(covered.all(axis=1).sum()), "N": len(depth)})
    return {
        "fixed_clock": {"N": len(round_trip), "future_entry_k": future_entry_k, "future_cover_k": future_cover_k,
                        "p95_abs_round_trip_ticks": float(np.percentile(np.abs(round_trip), 95))},
        "vorb_l1_coverage": coverage,
        "published": published,
    }


def run_spd011_fixture(windows_df, vorb_boundaries, arrival_ms=500, chase_sec=1,
                       bracket_pnl_ticks_by_date=None):
    """A limit at the signal close fills on pullbacks and misses the breakouts that pay.

    Market P&L runs from the touch at arrival to the touch at the scheduled exit. When `bracket_pnl_ticks_by_date`
    is supplied (e.g. from 1-minute bar bracket walks), also computes the bracket-replayed missed/filled ratio.
    """
    published = archive_fixtures()["SPD011_PUBLISHED"]
    tape = _tape(windows_df)
    delay_ns, chase_ns = int(arrival_ms * MS), int(chase_sec * NS)
    filled, missed, f_brk, m_brk = [], [], [], []
    for signal in vorb_boundaries.itertuples():
        side, arrival = signal.side, signal.entry_ns + delay_ns
        entry = query_causal_quote(tape, arrival, "ts_event", side, 1)
        leave = query_causal_quote(tape, signal.exit_ns + delay_ns, "ts_event", -side, 1)
        if not (entry.readable and leave.readable):
            continue
        close = tape.price[tape.last_at(signal.entry_ns - 1)]
        touch = entry.touch(side)
        # A marketable limit takes the touch. A resting one needs a print a full tick through its price.
        prints = tape.price[tape.last_at(arrival) + 1:tape.last_at(arrival + chase_ns) + 1]
        fills = side * (touch - close) <= 0 or np.any(side * (close - prints) >= TICK)
        (filled if fills else missed).append(side * (leave.touch(-side) - touch) / TICK)
        if bracket_pnl_ticks_by_date is not None and signal.date in bracket_pnl_ticks_by_date:
            (f_brk if fills else m_brk).append(float(bracket_pnl_ticks_by_date[signal.date]))

    filled_mean, missed_mean = (float(np.mean(ticks)) if ticks else float("nan") for ticks in (filled, missed))
    out = {
        "N": len(filled) + len(missed), "filled_k": len(filled), "missed_k": len(missed),
        "filled_market_pnl_ticks": filled_mean, "missed_market_pnl_ticks": missed_mean,
        "missed_to_filled_ratio": missed_mean / filled_mean if filled_mean > 0 else None,
        "adverse_selection_confirmed": missed_mean > filled_mean,
        "published": published,
    }
    if bracket_pnl_ticks_by_date is not None:
        fm = float(np.mean(f_brk)) if f_brk else float("nan")
        mm = float(np.mean(m_brk)) if m_brk else float("nan")
        out["bracket_1m_pnl"] = {
            "filled_k": len(f_brk), "missed_k": len(m_brk),
            "filled_mean_ticks": fm, "missed_mean_ticks": mm,
            "missed_to_filled_ratio": mm / fm if fm > 0 else None,
        }
    return out


def _signal_dedup_key(session, trade):
    """Deduplicate synchronized sibling accounts & split fills into one distinct trading signal."""
    return (session["tradingDate"], trade["slot"], trade.get("signalBar") or trade.get("liveEntryTime"))


_CALIBRATED_MIN_BUILD = {
    "FastEval50K": 48,
    "FastFunded50K": 9,
    "FastEval50K_MFFU": 2,
    "FastFunded50K_MFFU": 2,
}


def is_calibrated_build(bot, build):
    """Bot-aware numeric qualification for v48+ execution-timing/settlement builds."""
    if not isinstance(build, str):
        return False
    m = re.fullmatch(r"v(\d+)", build.strip())
    if not m:
        return False
    num = int(m[1])
    min_ver = _CALIBRATED_MIN_BUILD.get(bot or "FastEval50K")
    return min_ver is not None and num >= min_ver


def _check_calibration_access(*, deployment=False):
    research_horizon(dev_train=False)
    if os.getenv("HARNESS_PRIVATE_EXAM") == "1":
        raise PermissionError("Live calibration is unavailable during private exams")
    if deployment != (os.getenv("HARNESS_DEPLOYMENT_VALIDATION") == "1"):
        raise PermissionError("Deployment validation and historical inspection require separate operations")


def read_live_calibration(path=None, min_required=30):
    """Legacy host diagnostic. It cannot qualify a deployment.

    Deduplicates across synchronized accounts by (tradingDate, slot, signalBar) so identical
    signals across sibling accounts count once. Only explicit bot-qualified v48+ MATCHED+CONFIRMED
    fills count toward v48_distinct_trades.
    """
    _check_calibration_access()
    path = DRIFT if path is None else path
    booked, v48, pre_v48 = set(), set(), set()
    for session in json.loads(Path(path).read_text(encoding="utf-8"))["sessions"]:
        sess_bot = session.get("bot")
        for trade in session["trades"]:
            if trade["status"] not in BOOKED:
                continue
            key = _signal_dedup_key(session, trade)
            booked.add(key)
            if session["tradingDate"] <= LAST_PRE_V48_DATE:
                pre_v48.add(key)
            elif (
                is_calibrated_build(trade.get("bot", sess_bot), trade.get("build", session.get("build")))
                and trade["status"] == "MATCHED"
                and trade.get("settlement") == "CONFIRMED"
            ):
                v48.add(key)
    return {
        "status": "CALIBRATED" if len(v48) >= min_required else "UNCALIBRATED",
        "total_booked_trades": len(booked), "v48_distinct_trades": len(v48), "pre_v48_trades": len(pre_v48),
        "unverified_trades": len(booked - v48 - pre_v48), "min_required": min_required,
    }


def _physics_percentile(ordered, q):
    if len(ordered) == 1:
        return float(ordered[0])
    pos = (len(ordered) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    return float(ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo))


def _slip_summary(values):
    clean = sorted(float(v) for v in values if v is not None and math.isfinite(float(v)))
    if not clean:
        return {"n": 0, "mean": None, "p50": None, "p95": None}
    return {
        "n": len(clean),
        "mean": float(math.fsum(clean) / len(clean)),
        "p50": _physics_percentile(clean, 0.50),
        "p95": _physics_percentile(clean, 0.95),
    }


def _assert_outcome_blind(obj, trail=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            key_s = str(k)
            low = key_s.lower()
            if (
                key_s in _FORBIDDEN_PHYSICS_KEYS
                or low in _FORBIDDEN_PHYSICS_KEYS
                or any(tok in low for tok in ("pnl", "profit", "win_rate", "winrate", "equity", "room", "balance", "price"))
                or low in ("net", "win", "loss", "side", "ev", "stop", "target", "timed", "fpx")
            ):
                raise ValueError(f"Forbidden outcome key in execution physics: {trail}{k}")
            _assert_outcome_blind(v, f"{trail}{k}.")
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            _assert_outcome_blind(item, f"{trail}[{i}].")


def _validate_stat_dict(stat, label_path):
    if not isinstance(stat, dict) or set(stat.keys()) != _STAT_KEYS:
        raise ValueError(f"Invalid stat keys at {label_path}")
    n = stat["n"]
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError(f"Invalid stat n at {label_path}")
    if n == 0:
        if any(stat[k] is not None for k in ("mean", "p50", "p95")):
            raise ValueError(f"Non-null stats with n=0 at {label_path}")
    else:
        for k in ("mean", "p50", "p95"):
            v = stat[k]
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)):
                raise ValueError(f"Non-finite stat {k} at {label_path}")


def _validate_execution_physics(doc, *, batch_size=PUBLIC_BATCH_SIZE):
    if not isinstance(doc, dict) or set(doc.keys()) != _PHYSICS_TOP_KEYS:
        raise ValueError("Invalid execution_physics.v1 top-level keys")
    if doc["schema_version"] != PHYSICS_SCHEMA:
        raise ValueError(f"Expected {PHYSICS_SCHEMA}, got {doc['schema_version']!r}")
    _validate_physics_statistics(doc, batch_size=batch_size, deployment=False)


def _validate_deployment_physics(doc):
    if not isinstance(doc, dict) or set(doc) != _DEPLOYMENT_KEYS or doc["schema_version"] != DEPLOYMENT_SCHEMA:
        raise ValueError("Deployment requires a closed execution_physics.v2 snapshot")
    if doc["deployment_mode"] not in ("broker_sim", "real_money"):
        raise ValueError("Invalid deployment mode")
    if not isinstance(doc["deployment_id"], str) or not re.fullmatch("[0-9a-f]{64}", doc["deployment_id"]):
        raise ValueError("Invalid deployment identifier")
    _validate_physics_statistics(doc, batch_size=PUBLIC_BATCH_SIZE, deployment=True)
    n = doc["v48_distinct_trades"]
    if (doc["min_required"], doc["min_slot_required"], doc["min_bucket_required"]) != (PUBLIC_BATCH_SIZE, 10, 10):
        raise ValueError("Invalid deployment disclosure thresholds")
    if set(doc["slot_strata"]) != set(_ALLOWED_SLOTS):
        raise ValueError("Deployment snapshots require fixed slot keys")
    for key in ("slot_strata", "size_strata"):
        released = 0
        for name, group in doc[key].items():
            count = group["distinct_signals"]
            if 0 < count < 10:
                raise ValueError(f"Undersupported activity in {key}")
            if key == "size_strata":
                low, high = map(int, name.split("-"))
                if not low * count <= group["total_contracts"] <= high * count:
                    raise ValueError("Invalid or unsuppressed contract total")
            released += count
        if released > n or 0 < n - released < 10:
            raise ValueError(f"Complementary suppression violated on {key} activity")
    contributors = doc["verified_rt_fee_n"]
    if contributors > n or 0 < contributors < 10 or (contributors == 0) != (doc["mean_verified_rt_fee_usd"] is None):
        raise ValueError("Invalid verified fee disclosure")
    for group in doc["latency_ms"].values():
        if not group or any(stat["n"] < 10 for stat in group.values()):
            raise ValueError("Undersupported latency disclosure")


def _validate_physics_statistics(doc, *, batch_size, deployment):
    _assert_outcome_blind(doc)
    if doc["status"] not in ("CALIBRATED", "UNCALIBRATED"):
        raise ValueError("Invalid calibration status")
    counts = ("verified_rt_fee_n",) if deployment else _LEGACY_COUNTS
    for k in ("v48_distinct_trades", "min_required", "min_slot_required", "min_bucket_required", *counts):
        v = doc[k]
        if isinstance(v, bool) or not isinstance(v, int) or v < 0:
            raise ValueError(f"Invalid integer field {k}")
    if doc["min_required"] < 1 or doc["min_slot_required"] < 1 or doc["min_bucket_required"] < 1:
        raise ValueError("Minimum thresholds must be >= 1")
    if batch_size == PUBLIC_BATCH_SIZE:
        if doc["min_required"] < PUBLIC_BATCH_SIZE or doc["min_required"] % PUBLIC_BATCH_SIZE != 0:
            raise ValueError(f"Public min_required must be a multiple of {PUBLIC_BATCH_SIZE}")
        if doc["min_slot_required"] < 10 or doc["min_bucket_required"] < 10:
            raise ValueError("Public min_slot_required and min_bucket_required must be >= 10")
    n_pub = doc["v48_distinct_trades"]
    if batch_size and n_pub % batch_size != 0:
        raise ValueError(f"v48_distinct_trades={n_pub} is not a multiple of batch_size={batch_size}")
    expected_status = "CALIBRATED" if n_pub >= doc["min_required"] else "UNCALIBRATED"
    if doc["status"] != expected_status:
        raise ValueError("Calibration status disagrees with v48_distinct_trades and min_required")
    legs = doc["leg_slippage_ticks"]
    if not isinstance(legs, dict) or set(legs.keys()) != {"entry", "exit"}:
        raise ValueError("leg_slippage_ticks must have exact keys {'entry', 'exit'}")
    min_slot = doc["min_slot_required"]
    for leg in ("entry", "exit"):
        _validate_stat_dict(legs[leg], f"leg_slippage_ticks.{leg}")
        if legs[leg]["n"] > n_pub:
            raise ValueError(f"leg_slippage_ticks.{leg}.n exceeds v48_distinct_trades")
        if 0 < legs[leg]["n"] < min_slot:
            raise ValueError(f"Undersupported pooled distribution leaked for leg_slippage_ticks.{leg}")
    slots = doc["slot_strata"]
    if not isinstance(slots, dict) or not set(_REQUIRED_SLOTS) <= set(slots.keys()) or not set(slots.keys()) <= set(_ALLOWED_SLOTS):
        raise ValueError("Invalid slot_strata keys")
    for sk, sv in slots.items():
        if not isinstance(sv, dict) or set(sv.keys()) != {"distinct_signals", "sufficient", "entry_slip_ticks", "exit_slip_ticks"}:
            raise ValueError(f"Invalid slot_strata entry {sk}")
        if isinstance(sv["distinct_signals"], bool) or not isinstance(sv["distinct_signals"], int) or sv["distinct_signals"] < 0:
            raise ValueError(f"Invalid distinct_signals for slot {sk}")
        if not isinstance(sv["sufficient"], bool) or sv["sufficient"] != (sv["distinct_signals"] >= min_slot):
            raise ValueError(f"Invalid sufficient flag for slot {sk}")
        _validate_stat_dict(sv["entry_slip_ticks"], f"slot_strata.{sk}.entry_slip_ticks")
        _validate_stat_dict(sv["exit_slip_ticks"], f"slot_strata.{sk}.exit_slip_ticks")
        if sv["entry_slip_ticks"]["n"] > sv["distinct_signals"] or sv["exit_slip_ticks"]["n"] > sv["distinct_signals"]:
            raise ValueError(f"Slot contributor count exceeds distinct_signals for {sk}")
        if 0 < sv["entry_slip_ticks"]["n"] < min_slot or 0 < sv["exit_slip_ticks"]["n"] < min_slot:
            raise ValueError(f"Undersupported slot distribution leaked for {sk}")
    if not deployment and sum(sv["distinct_signals"] for sv in slots.values()) != n_pub:
        raise ValueError("slot_strata distinct_signals sum disagrees with v48_distinct_trades")
    for metric in ("entry_slip_ticks", "exit_slip_ticks"):
        tot = legs["entry" if metric == "entry_slip_ticks" else "exit"]["n"]
        rel = sum(sv[metric]["n"] for sv in slots.values() if sv[metric]["n"] > 0)
        if rel > tot:
            raise ValueError(f"Released slot_strata.{metric} exceeds pooled total")
        if rel > 0 and 0 < (tot - rel) < min_slot:
            raise ValueError(f"Complementary suppression violated on slot_strata.{metric}")
    sizes = doc["size_strata"]
    if not isinstance(sizes, dict) or set(sizes.keys()) != set(_SIZE_BUCKETS):
        raise ValueError("Invalid size_strata keys")
    min_bkt = doc["min_bucket_required"]
    for bk, bv in sizes.items():
        if not isinstance(bv, dict) or set(bv.keys()) != {"distinct_signals", "total_contracts", "sufficient", "entry_slip_ticks"}:
            raise ValueError(f"Invalid size_strata entry {bk}")
        for ck in ("distinct_signals", "total_contracts"):
            if isinstance(bv[ck], bool) or not isinstance(bv[ck], int) or bv[ck] < 0:
                raise ValueError(f"Invalid {ck} for size bucket {bk}")
        if not isinstance(bv["sufficient"], bool) or bv["sufficient"] != (bv["distinct_signals"] >= min_bkt):
            raise ValueError(f"Invalid sufficient flag for size bucket {bk}")
        _validate_stat_dict(bv["entry_slip_ticks"], f"size_strata.{bk}.entry_slip_ticks")
        if bv["entry_slip_ticks"]["n"] > bv["distinct_signals"]:
            raise ValueError(f"Size contributor count exceeds distinct_signals for {bk}")
        if 0 < bv["entry_slip_ticks"]["n"] < min_bkt:
            raise ValueError(f"Undersupported size distribution leaked for {bk}")
    if sum(bv["distinct_signals"] for bv in sizes.values()) > n_pub:
        raise ValueError("size_strata distinct_signals sum exceeds v48_distinct_trades")
    rel_sz = sum(bv["entry_slip_ticks"]["n"] for bv in sizes.values() if bv["entry_slip_ticks"]["n"] > 0)
    if rel_sz > legs["entry"]["n"]:
        raise ValueError("Released size_strata.entry_slip_ticks exceeds pooled total")
    if rel_sz > 0 and 0 < (legs["entry"]["n"] - rel_sz) < min_bkt:
        raise ValueError("Complementary suppression violated on size_strata.entry_slip_ticks")
    fee = doc["mean_verified_rt_fee_usd"]
    if fee is not None and (isinstance(fee, bool) or not isinstance(fee, (int, float)) or not math.isfinite(float(fee)) or float(fee) < 0):
        raise ValueError("Invalid mean_verified_rt_fee_usd")
    lat = doc["latency_ms"]
    if not isinstance(lat, dict) or not set(lat.keys()) <= {"entry_dispatch", "fill_latency"}:
        raise ValueError("Invalid latency_ms kinds")
    if "entry_dispatch" in lat:
        ed = lat["entry_dispatch"]
        if not isinstance(ed, dict) or not set(ed.keys()) <= set(_ENTRY_DISPATCH_STAGES):
            raise ValueError("Invalid latency_ms.entry_dispatch stages")
        for st, sv in ed.items():
            _validate_stat_dict(sv, f"latency_ms.entry_dispatch.{st}")
            if sv["n"] > n_pub:
                raise ValueError(f"latency_ms.entry_dispatch.{st}.n exceeds v48_distinct_trades")
    if "fill_latency" in lat:
        fl = lat["fill_latency"]
        if not isinstance(fl, dict) or set(fl.keys()) != {"submit_to_fill", "bar_close_to_fill"}:
            raise ValueError("Invalid latency_ms.fill_latency keys")
        for fk in ("submit_to_fill", "bar_close_to_fill"):
            _validate_stat_dict(fl[fk], f"latency_ms.fill_latency.{fk}")
        if fl["submit_to_fill"]["n"] != fl["bar_close_to_fill"]["n"] or fl["submit_to_fill"]["n"] > n_pub:
            raise ValueError("Inconsistent fill_latency sample counts")
    if deployment:
        return
    if n_pub == 0:
        if (
            doc["generated_utc"] is not None
            or doc["source_sha256"] is not None
            or doc["total_booked_trades"] != 0
            or doc["pre_v48_trades"] != 0
            or doc["unverified_trades"] != 0
            or legs["entry"]["n"] != 0
            or legs["exit"]["n"] != 0
            or fee is not None
            or lat != {}
            or any(
                sv["distinct_signals"] != 0
                or sv["entry_slip_ticks"]["n"] != 0
                or sv["exit_slip_ticks"]["n"] != 0
                for sv in slots.values()
            )
            or any(
                bv["distinct_signals"] != 0
                or bv["total_contracts"] != 0
                or bv["entry_slip_ticks"]["n"] != 0
                for bv in sizes.values()
            )
        ):
            raise ValueError("Non-canonical empty execution_physics.v1 document")
    else:
        if not isinstance(doc["generated_utc"], str) or not re.fullmatch(
            r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:\d\d)", doc["generated_utc"]
        ):
            raise ValueError("Invalid generated_utc")
        if not isinstance(doc["source_sha256"], str) or not re.fullmatch(r"[0-9a-f]{64}", doc["source_sha256"]):
            raise ValueError("Invalid source_sha256")
        if doc["total_booked_trades"] < n_pub:
            raise ValueError("total_booked_trades < v48_distinct_trades")


def _session_minute_of_signal(day_str, signal_bar, live_entry_time):
    if isinstance(signal_bar, str) and re.fullmatch(r"\d\d:\d\d", signal_bar):
        hh, mm = int(signal_bar[:2]), int(signal_bar[3:])
        return ((hh * 60 + mm) - 1020) % 1440
    if isinstance(live_entry_time, str) and live_entry_time.strip():
        try:
            text = live_entry_time.strip()
            if text.endswith("Z"):
                text = text[:-1] + "+00:00"
            dt = datetime.fromisoformat(text)
            dt = dt.replace(tzinfo=CHICAGO) if dt.tzinfo is None else dt.astimezone(CHICAGO)
            start = datetime.combine(date.fromisoformat(day_str) - timedelta(days=1), time(17), CHICAGO)
            return int((dt - start).total_seconds() // 60) + 1
        except ValueError:
            pass
    return 0


def _complementary_releasable(counts_by_key, total_contributors, min_slice):
    cand = [k for k, n in counts_by_key.items() if n >= min_slice]
    while cand:
        released = sum(counts_by_key[k] for k in cand)
        residual = total_contributors - released
        if residual == 0 or residual >= min_slice:
            break
        drop = min(cand, key=lambda k: (counts_by_key[k], k))
        cand.remove(drop)
    return set(cand)


def _canonical_empty_physics(*, min_required=30, min_slot_required=10, min_bucket_required=10):
    empty = _slip_summary([])
    return {
        "schema_version": PHYSICS_SCHEMA,
        "generated_utc": None,
        "source_sha256": None,
        "status": "UNCALIBRATED",
        "v48_distinct_trades": 0,
        "total_booked_trades": 0,
        "pre_v48_trades": 0,
        "unverified_trades": 0,
        "min_required": int(min_required),
        "min_slot_required": int(min_slot_required),
        "min_bucket_required": int(min_bucket_required),
        "leg_slippage_ticks": {"entry": dict(empty), "exit": dict(empty)},
        "slot_strata": {
            s: {
                "distinct_signals": 0,
                "sufficient": False,
                "entry_slip_ticks": dict(empty),
                "exit_slip_ticks": dict(empty),
            }
            for s in _REQUIRED_SLOTS
        },
        "size_strata": {
            b: {
                "distinct_signals": 0,
                "total_contracts": 0,
                "sufficient": False,
                "entry_slip_ticks": dict(empty),
            }
            for b in _SIZE_BUCKETS
        },
        "mean_verified_rt_fee_usd": None,
        "latency_ms": {},
    }


_VALID_TRADING_MODES = frozenset(("broker_sim", "real_money"))
_GATE_D_ROW_STATUSES = ("MATCHED", "PENDING", "PHANTOM_SIGNAL", "PENDING_LIVE_LOG")
_TRADING_MODE_ALIASES = {
    "broker_sim": "broker_sim",
    "sim": "broker_sim",
    "simulated": "broker_sim",
    "demo": "broker_sim",
    "eval_sim": "broker_sim",
    "real_money": "real_money",
    "real": "real_money",
    "live_real": "real_money",
    "live_funded": "real_money",
}


def _normalize_trading_mode(raw):
    if raw is None:
        return None
    if not isinstance(raw, str):
        raise ValueError(f"Invalid tradingMode value: {raw!r}")
    token = raw.strip().lower()
    if not token:
        return None
    norm = _TRADING_MODE_ALIASES.get(token)
    if norm is None:
        raise ValueError(f"Unsupported tradingMode value: {raw!r}")
    return norm


def build_execution_physics(
    drift_path,
    *,
    min_required=30,
    min_slot_required=10,
    min_bucket_required=10,
    batch_size=None,
    trading_mode=None,
):
    """Host/Slot-11 ONLY: build strictly outcome-blind execution_physics.v1 from cumulative drift JSON."""
    _check_calibration_access()
    raw_bytes = Path(drift_path).read_bytes()
    payload = json.loads(raw_bytes.decode("utf-8"))

    req_mode = None
    if trading_mode is not None:
        req_mode = _normalize_trading_mode(trading_mode)
        if req_mode not in _VALID_TRADING_MODES:
            raise ValueError(f"trading_mode must be one of {sorted(_VALID_TRADING_MODES)}, got {trading_mode!r}")

    min_req = int(min_required)
    min_slot = int(min_slot_required)
    min_bkt = int(min_bucket_required)
    batch = max(1, int(PUBLIC_BATCH_SIZE if batch_size is None else batch_size))

    grouped = {}
    seen_modes = set()
    for session in payload.get("sessions", []):
        if session.get("idle"):
            continue
        day_str = session.get("tradingDate", "")
        if day_str <= LAST_PRE_V48_DATE:
            continue
        sess_bot = session.get("bot")
        sess_raw_mode = session.get("tradingMode") if "tradingMode" in session else session.get("trading_mode")
        sess_norm_mode = _normalize_trading_mode(sess_raw_mode)
        if sess_norm_mode is not None:
            seen_modes.add(sess_norm_mode)
        for tr in session.get("trades", []):
            slot = tr.get("slot")
            if slot == "Drill" or slot not in _ALLOWED_SLOTS:
                continue
            status = tr.get("status")
            if status not in _GATE_D_ROW_STATUSES:
                continue
            tr_raw_mode = (
                tr.get("tradingMode")
                if "tradingMode" in tr
                else (tr.get("trading_mode") if "trading_mode" in tr else sess_raw_mode)
            )
            row_mode = _normalize_trading_mode(tr_raw_mode)
            seen_modes.add(row_mode)
            if (
                tr.get("status") == "MATCHED"
                and tr.get("settlement") == "CONFIRMED"
                and is_calibrated_build(tr.get("bot", sess_bot), tr.get("build", session.get("build")))
            ):
                if req_mode is not None and row_mode != req_mode:
                    continue
                sig_ref = tr.get("signalBar") or tr.get("liveEntryTime")
                key = (row_mode, day_str, slot, sig_ref)
                sort_key = (
                    day_str,
                    _session_minute_of_signal(day_str, tr.get("signalBar"), tr.get("liveEntryTime")),
                    slot,
                    str(sig_ref or ""),
                )
                entry = grouped.setdefault(key, {"sort": sort_key, "slot": slot, "mode": row_mode, "trades": []})
                entry["trades"].append(tr)

    if req_mode is None and len(seen_modes) > 1:
        raise ValueError(
            "Cannot pool mixed deployment tradingMode rows into one execution_physics.v1 snapshot; "
            "pass explicit trading_mode"
        )

    ordered = sorted(grouped.values(), key=lambda g: g["sort"])
    published_n = (len(ordered) // batch) * batch
    if published_n == 0:
        out = _canonical_empty_physics(
            min_required=min_req, min_slot_required=min_slot, min_bucket_required=min_bkt
        )
        _validate_execution_physics(out, batch_size=batch)
        return out

    selected = ordered[:published_n]
    leg_entry, leg_exit = [], []
    slot_data = {s: {"distinct_signals": 0, "_entry": [], "_exit": []} for s in _REQUIRED_SLOTS}
    size_data = {b: {"distinct_signals": 0, "total_contracts": 0, "_entry": []} for b in _SIZE_BUCKETS}
    ed_vals = {st: [] for st in _ENTRY_DISPATCH_STAGES}
    fl_sub, fl_bar = [], []
    fee_contracts, fee_usd = 0.0, 0.0
    safe_digest_rows = []

    for grp in selected:
        slot = grp["slot"]
        trades = grp["trades"]
        srec = slot_data.setdefault(slot, {"distinct_signals": 0, "_entry": [], "_exit": []})
        srec["distinct_signals"] += 1

        total_qty = sum(int(t.get("liveQty") or 0) for t in trades)
        e_vals = [
            float(t["entryVsNextOpenTicks"]) if t.get("entryVsNextOpenTicks") is not None else float(t["entrySlipTicks"])
            for t in trades
            if (t.get("entryVsNextOpenTicks") is not None or t.get("entrySlipTicks") is not None)
            and math.isfinite(float(t["entryVsNextOpenTicks"] if t.get("entryVsNextOpenTicks") is not None else t["entrySlipTicks"]))
        ]
        e_mean = float(math.fsum(e_vals) / len(e_vals)) if e_vals else None
        if e_mean is not None:
            leg_entry.append(e_mean)
            srec["_entry"].append(e_mean)

        x_vals = []
        for t in trades:
            value = t.get("exitVsExpectedTicks")
            if value is None:
                value = t.get("exitSlipTicks")
            if value is not None and math.isfinite(float(value)):
                x_vals.append(float(value))
        x_mean = float(math.fsum(x_vals) / len(x_vals)) if x_vals else None
        if x_mean is not None:
            leg_exit.append(x_mean)
            srec["_exit"].append(x_mean)

        if 1 <= total_qty <= 40:
            bkt = "1-5" if total_qty <= 5 else ("6-19" if total_qty <= 19 else "20-40")
            size_data[bkt]["distinct_signals"] += 1
            size_data[bkt]["total_contracts"] += total_qty
            if e_mean is not None:
                size_data[bkt]["_entry"].append(e_mean)

        sig_ed = {}
        for st in _ENTRY_DISPATCH_STAGES:
            vals = [
                float(t["entryDispatchMs"][st])
                for t in trades
                if isinstance(t.get("entryDispatchMs"), dict)
                and t["entryDispatchMs"].get(st) is not None
                and math.isfinite(float(t["entryDispatchMs"][st]))
            ]
            if vals:
                v_mean = float(math.fsum(vals) / len(vals))
                ed_vals[st].append(v_mean)
                sig_ed[st] = v_mean

        sub_ok, bar_ok = [], []
        for t in trades:
            bound = t.get("clockOffsetBoundMs")
            lo = t.get("clockOffsetMinMs")
            hi = t.get("clockOffsetMaxMs")
            if bound is None or isinstance(bound, bool) or not math.isfinite(float(bound)):
                continue
            if lo is not None and hi is not None and float(lo) > float(hi):
                continue
            sub_v = t.get("submitToFillMs")
            bar_v = t.get("barCloseToFillMs")
            if (
                0.0 <= float(bound) <= MAX_CLOCK_OFFSET_BOUND_MS
                and sub_v is not None
                and bar_v is not None
                and not isinstance(sub_v, bool)
                and not isinstance(bar_v, bool)
                and math.isfinite(float(sub_v))
                and math.isfinite(float(bar_v))
            ):
                sub_ok.append(float(sub_v))
                bar_ok.append(float(bar_v))
        sig_sub = float(math.fsum(sub_ok) / len(sub_ok)) if sub_ok else None
        sig_bar = float(math.fsum(bar_ok) / len(bar_ok)) if bar_ok else None
        if sig_sub is not None:
            fl_sub.append(sig_sub)
        if sig_bar is not None:
            fl_bar.append(sig_bar)

        sig_fee_qty, sig_fee_usd = 0.0, 0.0
        for t in trades:
            qty = int(t.get("liveQty") or 0)
            fee = t.get("liveActualFeeUSD")
            if qty > 0 and fee is not None and math.isfinite(float(fee)):
                fee_contracts += qty
                fee_usd += float(fee)
                sig_fee_qty += qty
                sig_fee_usd += float(fee)

        digest_row = {
            "slot": slot,
            "qty": total_qty,
            "e": e_mean,
            "x": x_mean,
            "fee": (sig_fee_usd / sig_fee_qty) if sig_fee_qty > 0 else None,
            "ed": sig_ed,
            "sub": sig_sub,
            "bar": sig_bar,
        }
        if grp.get("mode") is not None:
            digest_row["mode"] = grp["mode"]
        safe_digest_rows.append(digest_row)

    pub_leg_entry = leg_entry if len(leg_entry) >= min_slot else []
    pub_leg_exit = leg_exit if len(leg_exit) >= min_slot else []
    rel_slot_e = (
        _complementary_releasable({k: len(v["_entry"]) for k, v in slot_data.items()}, len(pub_leg_entry), min_slot)
        if pub_leg_entry
        else set()
    )
    rel_slot_x = (
        _complementary_releasable({k: len(v["_exit"]) for k, v in slot_data.items()}, len(pub_leg_exit), min_slot)
        if pub_leg_exit
        else set()
    )
    rel_size_e = (
        _complementary_releasable({k: len(v["_entry"]) for k, v in size_data.items()}, len(pub_leg_entry), min_bkt)
        if pub_leg_entry
        else set()
    )

    empty = _slip_summary([])
    slot_strata = {
        k: {
            "distinct_signals": v["distinct_signals"],
            "sufficient": v["distinct_signals"] >= min_slot,
            "entry_slip_ticks": _slip_summary(v["_entry"]) if k in rel_slot_e else dict(empty),
            "exit_slip_ticks": _slip_summary(v["_exit"]) if k in rel_slot_x else dict(empty),
        }
        for k, v in slot_data.items()
    }
    size_strata = {
        k: {
            "distinct_signals": v["distinct_signals"],
            "total_contracts": v["total_contracts"],
            "sufficient": v["distinct_signals"] >= min_bkt,
            "entry_slip_ticks": _slip_summary(v["_entry"]) if k in rel_size_e else dict(empty),
        }
        for k, v in size_data.items()
    }
    latency_ms = {
        "fill_latency": {
            "submit_to_fill": _slip_summary(fl_sub),
            "bar_close_to_fill": _slip_summary(fl_bar),
        }
    }
    ed_clean = {st: _slip_summary(vals) for st, vals in ed_vals.items() if vals}
    if ed_clean:
        latency_ms["entry_dispatch"] = ed_clean

    source_sha = hashlib.sha256(
        json.dumps(safe_digest_rows, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    ).hexdigest()
    doc = {
        "schema_version": PHYSICS_SCHEMA,
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_sha256": source_sha,
        "status": "CALIBRATED" if published_n >= min_req else "UNCALIBRATED",
        "v48_distinct_trades": published_n,
        "total_booked_trades": published_n,
        "pre_v48_trades": 0,
        "unverified_trades": 0,
        "min_required": min_req,
        "min_slot_required": min_slot,
        "min_bucket_required": min_bkt,
        "leg_slippage_ticks": {
            "entry": _slip_summary(pub_leg_entry),
            "exit": _slip_summary(pub_leg_exit),
        },
        "slot_strata": slot_strata,
        "size_strata": size_strata,
        "mean_verified_rt_fee_usd": (float(fee_usd / fee_contracts) if fee_contracts > 0 else None),
        "latency_ms": latency_ms,
    }
    _validate_execution_physics(doc, batch_size=batch)
    return doc


def write_execution_physics(
    drift_path,
    out_path=None,
    *,
    min_required=PUBLIC_BATCH_SIZE,
    min_slot_required=10,
    min_bucket_required=10,
    trading_mode=None,
):
    """Atomically publish validated execution_physics.v1 (fixed 30-signal cadence, byte-preserving)."""
    min_req = int(min_required)
    min_slot = int(min_slot_required)
    min_bkt = int(min_bucket_required)
    if min_req < PUBLIC_BATCH_SIZE or min_req % PUBLIC_BATCH_SIZE != 0:
        raise ValueError(f"min_required must be a multiple of {PUBLIC_BATCH_SIZE}, got {min_req}")
    if min_slot < 10 or min_bkt < 10:
        raise ValueError("min_slot_required and min_bucket_required must be >= 10")
    target = PHYSICS if out_path is None else Path(out_path)
    doc = build_execution_physics(
        drift_path,
        min_required=min_req,
        min_slot_required=min_slot,
        min_bucket_required=min_bkt,
        batch_size=PUBLIC_BATCH_SIZE,
        trading_mode=trading_mode,
    )
    if target.is_file():
        try:
            existing = json.loads(target.read_text(encoding="utf-8"))
            _validate_execution_physics(existing, batch_size=PUBLIC_BATCH_SIZE)
            if (
                existing["min_required"] == min_req
                and existing["min_slot_required"] == min_slot
                and existing["min_bucket_required"] == min_bkt
                and existing["v48_distinct_trades"] == doc["v48_distinct_trades"]
                and existing["source_sha256"] == doc["source_sha256"]
            ):
                return existing
        except Exception:
            pass
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(target.suffix + f".tmp.{os.getpid()}")
    tmp.write_text(json.dumps(doc, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    os.replace(tmp, target)
    return doc


def read_execution_physics(path=None, min_required=30, min_slot_required=10, min_bucket_required=10):
    """Inspect a historical v1 aggregate. Only a deployment-bound v2 snapshot can price validation."""
    _check_calibration_access()
    target = PHYSICS if path is None else Path(path)
    min_req = max(PUBLIC_BATCH_SIZE, int(min_required))
    min_slot = max(10, int(min_slot_required))
    min_bkt = max(10, int(min_bucket_required))
    if not target.is_file():
        return _canonical_empty_physics(
            min_required=min_req, min_slot_required=min_slot, min_bucket_required=min_bkt
        )
    doc = json.loads(target.read_text(encoding="utf-8"), object_pairs_hook=_unique_json_fields)
    _validate_execution_physics(doc, batch_size=PUBLIC_BATCH_SIZE)
    v48_count = int(doc["v48_distinct_trades"])
    req = max(min_req, int(doc["min_required"]))
    slot_req = max(min_slot, int(doc["min_slot_required"]))
    bkt_req = max(min_bkt, int(doc["min_bucket_required"]))
    doc["min_required"] = req
    doc["min_slot_required"] = slot_req
    doc["min_bucket_required"] = bkt_req
    doc["status"] = "CALIBRATED" if v48_count >= req else "UNCALIBRATED"
    empty = _slip_summary([])
    legs = doc["leg_slippage_ticks"]
    for leg in ("entry", "exit"):
        if 0 < int(legs[leg]["n"]) < slot_req:
            legs[leg] = dict(empty)
    slot_e_counts = {k: int(v["entry_slip_ticks"]["n"]) for k, v in doc["slot_strata"].items()}
    slot_x_counts = {k: int(v["exit_slip_ticks"]["n"]) for k, v in doc["slot_strata"].items()}
    size_e_counts = {k: int(v["entry_slip_ticks"]["n"]) for k, v in doc["size_strata"].items()}
    rel_slot_e = _complementary_releasable(slot_e_counts, int(legs["entry"]["n"]), slot_req) if legs["entry"]["n"] > 0 else set()
    rel_slot_x = _complementary_releasable(slot_x_counts, int(legs["exit"]["n"]), slot_req) if legs["exit"]["n"] > 0 else set()
    rel_size_e = _complementary_releasable(size_e_counts, int(legs["entry"]["n"]), bkt_req) if legs["entry"]["n"] > 0 else set()
    for sk, sv in doc["slot_strata"].items():
        sv["sufficient"] = int(sv["distinct_signals"]) >= slot_req
        if sk not in rel_slot_e:
            sv["entry_slip_ticks"] = dict(empty)
        if sk not in rel_slot_x:
            sv["exit_slip_ticks"] = dict(empty)
    for bk, bv in doc["size_strata"].items():
        bv["sufficient"] = int(bv["distinct_signals"]) >= bkt_req
        if bk not in rel_size_e:
            bv["entry_slip_ticks"] = dict(empty)
    _validate_execution_physics(doc, batch_size=PUBLIC_BATCH_SIZE)
    return doc


def _unique_json_fields(pairs):
    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("Duplicate execution evidence field")
    return values


def _deployment_provenance(receipt: bytes):
    fields = {"candidate_commit", "registration_sha256", "locked_params", "execution_config", "max_units_per_slot",
              "deployment_mode", "frozen_utc", "calibration_start_utc", "sources", "mode"}
    doc = json.loads(receipt, object_pairs_hook=_unique_json_fields)
    incumbent = isinstance(doc, dict) and doc.get("mode") == "incumbent"
    if not incumbent:
        fields.update(("pack_id", "strategy_sha256", "eval_mode"))
    if not isinstance(doc, dict) or set(doc) != fields or doc["deployment_mode"] not in ("broker_sim", "real_money"):
        raise ValueError("Invalid deployment provenance")
    for key, length in (("candidate_commit", 40), ("registration_sha256", 64)):
        if not isinstance(doc[key], str) or not re.fullmatch(rf"[0-9a-f]{{{length}}}", doc[key]):
            raise ValueError(f"Invalid {key}")
    units = doc["max_units_per_slot"]
    if incumbent:
        if doc["locked_params"] or doc["execution_config"] != dict(modify_native_events=False, max_fills_per_day=0, fill_sleeves=[]):
            raise ValueError("Incumbent receipt cannot override strategy settings")
    elif (not isinstance(doc["pack_id"], str) or not re.fullmatch(r"[A-Za-z0-9_-]+", doc["pack_id"])
          or not isinstance(doc["strategy_sha256"], str) or not re.fullmatch("[0-9a-f]{64}", doc["strategy_sha256"])
          or doc["mode"] not in ("standalone", "composite")
          or doc["eval_mode"] not in ("same", "incumbent_v48", "challenger_eval_only")):
        raise ValueError("Invalid candidate binding")
    if (not isinstance(doc["locked_params"], dict) or not isinstance(doc["execution_config"], dict)
            or not doc["execution_config"] or type(units) is not int or not 1 <= units <= 40):
        raise ValueError("Invalid deployment settings")
    json.dumps(doc, allow_nan=False)
    for key in ("frozen_utc", "calibration_start_utc"):
        if not isinstance(doc[key], str) or not re.fullmatch(
            r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|\+00:00)", doc[key]
        ):
            raise ValueError(f"Invalid {key}")
    if datetime.fromisoformat(doc["calibration_start_utc"]) < datetime.fromisoformat(doc["frozen_utc"]):
        raise ValueError("Calibration predates the candidate freeze")
    if not isinstance(doc["sources"], list) or not doc["sources"]:
        raise ValueError("Missing deployment sources")
    sources = set()
    for source in doc["sources"]:
        if (not isinstance(source, dict) or set(source) != {"firm", "alias", "bot", "build"}
                or not all(isinstance(v, str) and v == v.strip() and re.fullmatch(r"[A-Za-z0-9_.+ /:@-]{1,96}", v)
                           for v in source.values())
                or not is_calibrated_build(source["bot"], source["build"])):
            raise ValueError("Invalid deployment source")
        sources.add(tuple(sorted(source.items())))
    if len(sources) != len(doc["sources"]):
        raise ValueError("Duplicate deployment source")
    return doc


def _read_deployment_profile(snapshot: Path, expected_sha256: str, receipt: bytes):
    """Read exactly the bytes pinned at publication, for the registered deployment rescore only."""
    _check_calibration_access(deployment=True)
    snapshot = Path(snapshot)
    if snapshot.is_symlink() or not snapshot.is_file():
        raise ValueError("Missing or invalid deployment snapshot")
    payload = snapshot.read_bytes()
    if hashlib.sha256(payload).hexdigest() != expected_sha256:
        raise ValueError("Deployment snapshot SHA-256 mismatch")
    doc = json.loads(payload, object_pairs_hook=_unique_json_fields)
    _validate_deployment_physics(doc)
    provenance = _deployment_provenance(receipt)
    if (doc["deployment_mode"] != provenance["deployment_mode"]
            or doc["deployment_id"] != hashlib.sha256(receipt).hexdigest()):
        raise ValueError("Deployment mode or provenance mismatch")
    if doc["status"] != "CALIBRATED" or not doc["verified_rt_fee_n"] or not doc["leg_slippage_ticks"]["exit"]["n"]:
        raise ValueError("Deployment requires 30 qualified signals, verified fees and pooled exit slippage")
    entries = {tier: max(0, math.ceil(group["entry_slip_ticks"]["mean"]))
               for tier, group in doc["size_strata"].items() if group["entry_slip_ticks"]["n"]}
    if not entries:
        raise ValueError("Missing verified deployment entry slippage")
    return {"rt_fee": float(doc["mean_verified_rt_fee_usd"]), "entry_ticks": entries,
            "exit_ticks": max(0, math.ceil(doc["leg_slippage_ticks"]["exit"]["mean"]))}


def _finite_float(value):
    if value is None or isinstance(value, bool):
        return None
    if not isinstance(value, (int, float)):
        return None
    val = float(value)
    return val if math.isfinite(val) else None


def _parse_chicago_timestamp(value):
    if isinstance(value, datetime):
        return value.replace(tzinfo=CHICAGO) if value.tzinfo is None else value.astimezone(CHICAGO)
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not text or ":" not in text:
        return None
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    return dt.replace(tzinfo=CHICAGO) if dt.tzinfo is None else dt.astimezone(CHICAGO)


def _forward_overall_slip_regime(mean_total_ticks, fills):
    if mean_total_ticks is None or fills == 0:
        return "NO_DATA"
    if fills < FORWARD_MIN_REGIME_FILLS:
        return "TOO_FEW"
    p95, p99 = FORWARD_OVERALL_RT_BANDS[-1][1], FORWARD_OVERALL_RT_BANDS[-1][2]
    for (n0, p95_0, p99_0), (n1, p95_1, p99_1) in zip(FORWARD_OVERALL_RT_BANDS, FORWARD_OVERALL_RT_BANDS[1:]):
        if fills <= n1:
            frac = (fills - n0) / (n1 - n0)
            p95 = round(p95_0 + frac * (p95_1 - p95_0), 6)
            p99 = round(p99_0 + frac * (p99_1 - p99_0), 6)
            break
    val = round(mean_total_ticks, 6)
    if val <= p95:
        return "NORMAL"
    if val <= p99:
        return "WATCH"
    return "ACT"


def empty_forward_drift_summary(*, firm="lucid", start_date, end_date, hold_reasons=()):
    """Canonical forward-drift summary when cumulative drift evidence is absent."""
    reasons = list(dict.fromkeys(hold_reasons))
    return {
        "firm": firm,
        "start_date": start_date,
        "end_date": end_date,
        "trading_mode": "unknown_from_masked_audit",
        "active_sessions": 0,
        "unaudited_sessions": 0,
        "parity_mismatches": 0,
        "pending_trade_count": 0,
        "unsettled_trade_count": 0,
        "path_divergence_count": 0,
        "forward_signals_verified": 0,
        "complete_rt_fills": 0,
        "mean_fill_total_ticks": None,
        "overall_slip_regime": "NO_DATA",
        "per_slot_measured_slip": {
            slot: {"signals": 0, "mean_entry_ticks": None, "mean_exit_ticks": None}
            for slot in sorted(_FORWARD_CALIBRATION_SLOTS)
        },
        "hold_reasons": reasons,
        "fail_reasons": [],
        "prefix_semantic_sha256": hashlib.sha256(
            json.dumps({"absent": True, "reasons": reasons}, sort_keys=True, separators=(",", ":")).encode("utf-8")
        ).hexdigest(),
        "bars_last_complete_session": None,
        "bars_through": None,
    }


def summarize_qualified_forward_drift(
    drift_doc,
    *,
    firm="lucid",
    start_date,
    end_date,
    expected_bar_end_ct=None,
):
    """Validate cumulative telemetry.drift.v1 for a forward window and compute qualification & alarm metrics."""
    if not isinstance(drift_doc, dict) or drift_doc.get("schema") != "telemetry.drift.v1":
        raise ValueError("Expected telemetry.drift.v1 cumulative drift document")
    scope = drift_doc.get("scope")
    if not isinstance(scope, dict) or "from" not in scope or scope["from"] is not None:
        raise ValueError("Cumulative drift audit must have explicit scope['from'] == None")
    sessions = drift_doc.get("sessions")
    if not isinstance(sessions, list):
        raise ValueError("telemetry.drift.v1 missing sessions list")

    hold_reasons = []
    fail_reasons = []

    def _add_hold(reason):
        if reason not in hold_reasons:
            hold_reasons.append(reason)

    if drift_doc.get("problem") is not None:
        _add_hold("DRIFT_AUDIT_PROBLEM")
    scope_through = scope.get("through")
    if not isinstance(scope_through, str) or scope_through < end_date:
        _add_hold("DRIFT_SCOPE_STALE")

    bars = drift_doc.get("bars")
    bars_last_complete = bars.get("last_complete_session") if isinstance(bars, dict) else None
    bars_through_raw = bars.get("through") if isinstance(bars, dict) else None
    if not isinstance(bars_last_complete, str) or bars_last_complete < end_date:
        _add_hold("DRIFT_BARS_STALE")
    if expected_bar_end_ct is not None:
        expected_dt = _parse_chicago_timestamp(expected_bar_end_ct)
        if expected_dt is None:
            raise ValueError(f"Invalid expected_bar_end_ct: {expected_bar_end_ct!r}")
        observed_dt = _parse_chicago_timestamp(bars_through_raw)
        if observed_dt is None or observed_dt < expected_dt:
            _add_hold("DRIFT_BARS_THROUGH_STALE")

    if drift_doc.get("unread_logs"):
        _add_hold("DRIFT_UNREAD_LOGS")
    if drift_doc.get("incomplete_trades"):
        _add_hold("DRIFT_INCOMPLETE_TRADES")

    parity_mismatches = 0
    unaudited_sessions = 0
    pending_trade_count = 0
    unsettled_trade_count = 0
    path_divergence_count = 0
    active_sessions = 0
    qualified_groups = {}
    complete_rt_totals = []
    canonical_sessions = []

    for session in sessions:
        if not isinstance(session, dict):
            continue
        day_str = session.get("tradingDate")
        if (
            session.get("firm") != firm
            or session.get("bot") not in _FORWARD_SUPPORTED_BOTS
            or session.get("idle")
            or not isinstance(day_str, str)
            or not (start_date <= day_str <= end_date)
        ):
            continue
        active_sessions += 1
        sess_bot = session.get("bot")
        sess_build = session.get("build")
        twin_audited = session.get("twin_audited") is True
        if not twin_audited:
            unaudited_sessions += 1
            _add_hold("DRIFT_SESSION_UNAUDITED")
        sess_flags = sorted(str(f) for f in (session.get("flags") or ()) if f)
        if sess_flags:
            parity_mismatches += 1

        canonical_trades = []
        for tr in session.get("trades") or ():
            if not isinstance(tr, dict):
                continue
            status = tr.get("status")
            slot = tr.get("slot")
            if status == "DRILL" or slot == "Drill":
                continue
            tr_flags = sorted(str(f) for f in (tr.get("flags") or ()) if f)
            if tr_flags or status in _FORWARD_PARITY_MISMATCH_STATUSES:
                parity_mismatches += 1
            if status in _FORWARD_PENDING_STATUSES:
                pending_trade_count += 1
                _add_hold("DRIFT_PENDING_TRADE_STATUS")
            settlement = tr.get("settlement")
            if settlement in _FORWARD_UNSETTLED_VALUES:
                unsettled_trade_count += 1
                _add_hold("DRIFT_UNSETTLED_TRADE")
            path_div = bool(tr.get("pathDivergence"))
            if path_div:
                path_divergence_count += 1
                _add_hold("DRIFT_PATH_DIVERGENCE")

            entry_t = _finite_float(tr.get("entryVsNextOpenTicks"))
            exit_t = _finite_float(tr.get("exitVsExpectedTicks"))
            total_t = _finite_float(tr.get("totalSlipTicks"))
            if status == "MATCHED" and entry_t is not None and exit_t is not None:
                complete_rt_totals.append(total_t if total_t is not None else entry_t + exit_t)
                if (
                    settlement == "CONFIRMED"
                    and slot in _FORWARD_CALIBRATION_SLOTS
                    and is_calibrated_build(tr.get("bot", sess_bot), tr.get("build", sess_build))
                ):
                    key = _signal_dedup_key(session, tr)
                    grp = qualified_groups.setdefault(key, {"slot": slot, "entry": [], "exit": []})
                    grp["entry"].append(entry_t)
                    grp["exit"].append(exit_t)

            canonical_trades.append(
                {
                    "slot": slot,
                    "signalBar": tr.get("signalBar"),
                    "liveEntryTime": tr.get("liveEntryTime"),
                    "status": status,
                    "settlement": settlement,
                    "flags": tr_flags,
                    "pathDivergence": path_div,
                    "bot": tr.get("bot", sess_bot),
                    "build": tr.get("build", sess_build),
                    "entryVsNextOpenTicks": entry_t,
                    "exitVsExpectedTicks": exit_t,
                    "totalSlipTicks": total_t,
                }
            )

        canonical_trades.sort(key=lambda r: json.dumps(r, sort_keys=True))
        canonical_sessions.append(
            {
                "tradingDate": day_str,
                "alias": session.get("alias"),
                "bot": sess_bot,
                "build": sess_build,
                "firm": session.get("firm"),
                "twin_audited": twin_audited,
                "flags": sess_flags,
                "trades": canonical_trades,
            }
        )

    canonical_sessions.sort(key=lambda r: (r["tradingDate"], str(r["alias"] or ""), str(r["bot"] or "")))
    prefix_semantic_sha256 = hashlib.sha256(
        json.dumps(canonical_sessions, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    ).hexdigest()

    slot_samples = {slot: {"entry": [], "exit": []} for slot in sorted(_FORWARD_CALIBRATION_SLOTS)}
    for grp in qualified_groups.values():
        slot_samples[grp["slot"]]["entry"].append(statistics.fmean(grp["entry"]))
        slot_samples[grp["slot"]]["exit"].append(statistics.fmean(grp["exit"]))
    per_slot_measured_slip = {
        slot: {
            "signals": len(vals["entry"]),
            "mean_entry_ticks": round(statistics.fmean(vals["entry"]), 6) if vals["entry"] else None,
            "mean_exit_ticks": round(statistics.fmean(vals["exit"]), 6) if vals["exit"] else None,
        }
        for slot, vals in slot_samples.items()
    }

    complete_rt_fills = len(complete_rt_totals)
    mean_fill_total_ticks = (
        round(statistics.fmean(complete_rt_totals), 6) if complete_rt_fills > 0 else None
    )
    overall_slip_regime = _forward_overall_slip_regime(mean_fill_total_ticks, complete_rt_fills)

    if parity_mismatches > 0:
        fail_reasons.append("PARITY_MISMATCH")
    if (
        complete_rt_fills >= FORWARD_MIN_PAUSE_STOP_FILLS
        and mean_fill_total_ticks is not None
        and mean_fill_total_ticks > FORWARD_STOP_LIMIT_TICKS
    ):
        fail_reasons.append("STOP_LIMIT")
    else:
        if (
            complete_rt_fills >= FORWARD_MIN_PAUSE_STOP_FILLS
            and mean_fill_total_ticks is not None
            and mean_fill_total_ticks > FORWARD_PAUSE_LIMIT_TICKS
        ):
            _add_hold("PAUSE_LIMIT")
        if complete_rt_fills >= FORWARD_MIN_REGIME_FILLS and overall_slip_regime == "ACT":
            _add_hold("SLIPPAGE_REGIME_ACT")

    return {
        "firm": firm,
        "start_date": start_date,
        "end_date": end_date,
        "trading_mode": "unknown_from_masked_audit",
        "active_sessions": active_sessions,
        "unaudited_sessions": unaudited_sessions,
        "parity_mismatches": parity_mismatches,
        "pending_trade_count": pending_trade_count,
        "unsettled_trade_count": unsettled_trade_count,
        "path_divergence_count": path_divergence_count,
        "forward_signals_verified": len(qualified_groups),
        "complete_rt_fills": complete_rt_fills,
        "mean_fill_total_ticks": mean_fill_total_ticks,
        "overall_slip_regime": overall_slip_regime,
        "per_slot_measured_slip": per_slot_measured_slip,
        "hold_reasons": hold_reasons,
        "fail_reasons": fail_reasons,
        "prefix_semantic_sha256": prefix_semantic_sha256,
        "bars_last_complete_session": bars_last_complete,
        "bars_through": bars_through_raw,
    }


def format_physics_slice_summary(doc):
    """Compact human-readable slice sufficiency summary (slots & size buckets)."""
    slots = doc.get("slot_strata") or {}
    sizes = doc.get("size_strata") or {}

    def _tag(item):
        if not item.get("sufficient"):
            return "insuff"
        e_n = int((item.get("entry_slip_ticks") or {}).get("n") or 0)
        return "ok" if e_n > 0 else "suppressed"

    slot_parts = [f"{k}={v.get('distinct_signals', 0)}({_tag(v)})" for k, v in sorted(slots.items())]
    size_parts = [f"{k}={v.get('distinct_signals', 0)}({_tag(v)})" for k, v in sizes.items()]
    return f"slots[{', '.join(slot_parts)}] sizes[{', '.join(size_parts)}]"


def main():
    parser = argparse.ArgumentParser(prog="harness.tbbo", description="Gate D TBBO window cache")
    commands = parser.add_subparsers(dest="command", required=True)
    boundaries = commands.add_parser("boundaries", help="list the Jan-May 2026 signal boundaries")
    boundaries.add_argument("--out", type=Path, default=BOUNDARIES)
    extract = commands.add_parser("extract", help="cache the TBBO around them and both fixed clocks")
    extract.add_argument("--boundaries", type=Path, default=BOUNDARIES)
    extract.add_argument("--source", type=Path, default=RAW_TBBO)
    extract.add_argument("--out", type=Path, default=WINDOWS)
    args = parser.parse_args()

    if args.command == "boundaries":
        receipt = write_boundaries(args.out)
    else:
        check_quote_bounds(args.boundaries, source=BOUNDARIES)
        table = pq.read_table(args.boundaries).to_pandas()
        clocks = [ct_ns(date, minute) for date in fixed_clock_dates() for minute in (ENTRY_CLOCK, COVER_CLOCK)]
        receipt = extract_tbbo_windows(np.concatenate([table["entry_ns"], table["exit_ns"], clocks]),
                                       args.source, args.out)
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
