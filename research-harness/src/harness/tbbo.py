"""Gate D. Causal TBBO windows, burst-depleted L1 quotes, latency bands and pinned fixtures.

A TBBO record pairs one trade with the top of book immediately before it. Trades that share an exchange
timestamp repeat one frozen snapshot, so what is left for the next order is that snapshot minus the whole
burst. Deeper levels are never visible: an order the residual cannot cover is tagged
`unmodelable_without_MBP10` instead of being given an invented sweep price.

Build the cache in two steps, with PYTHONPATH=src, because no one interpreter has both dependencies:

    python3 -m harness.tbbo boundaries                                   # needs Numba
    /mnt/data/cme-futures-1s/.venv/bin/python -m harness.tbbo extract    # needs databento
"""
import argparse
import hashlib
import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import NamedTuple

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from .data import CHICAGO, ROOT, STATE_ROOT, cme_session_end, load_nt_backadj, load_unadj_dev

BOUNDARIES = STATE_ROOT / "data" / "mnq_tbbo_boundaries_202601_05.parquet"
WINDOWS = STATE_ROOT / "data" / "mnq_tbbo_windows_202601_05.parquet"
DRIFT = STATE_ROOT / "inputs" / "drift_latest.json"
PHYSICS = STATE_ROOT / "inputs" / "execution_physics.json"
PHYSICS_SCHEMA = "execution_physics.v1"
_FORBIDDEN_PHYSICS_KEYS = frozenset({
    "pnl", "net", "profit", "win", "loss", "side", "price", "room", "equity", "ev", "balance",
    "liveAvgEntry", "liveAvgExit", "liveNetActualUSD", "liveNetModeledUSD", "twinNetModeledUSD",
})
BBO_1S = Path("/mnt/data/cme-futures-1s/bbo_1s/MNQ_v0_bbo1s_2026-01-01_to_2026-05-22.parquet")
RAW_TBBO = Path(os.environ.get("MNQ_TBBO_DBN") or Path.home() / "git/reverse-engineered-trading/data"
                "/market-data/depth/glbx-mdp3-20260101-20260522.mnq-fut.tbbo.dbn")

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

# Forensic results the fixtures are read against, in the fixtures' own shape. Both studies used the VORB
# signals of `nt_backadj`. Burst depletion postdates them, so it has no published count.
SPD032_PUBLISHED = {
    "fixed_clock": {"N": 96, "future_entry_k": 95, "future_cover_k": 96, "p95_abs_round_trip_ticks": 13.25},
    "vorb_l1_coverage": [
        {"basis": "raw", "size": 5, "k_671ms": 31, "k_529_5ms": 23, "k_paired": 11, "N": 87},
        {"basis": "last_print", "size": 5, "k_671ms": 16, "k_529_5ms": 16, "k_paired": 4, "N": 87},
    ],
}
SPD011_PUBLISHED = {"N": 90, "filled_k": 48, "filled_market_pnl_ticks": 19.67,
                    "missed_market_pnl_ticks": 112.88, "missed_to_filled_ratio": 5.74}

LAST_PRE_V48_DATE = "2026-12-22"  # DISCOVERY.md section 3: v46, then v47, traded through this session
BOOKED = ("MATCHED", "PHANTOM_SIGNAL", "PENDING", "DRILL")  # the drift report's own booked statuses


def ct_ns(date, minute):
    """UTC nanoseconds of the bar close `minute` minutes after the prior evening's 17:00 CT open."""
    wall = datetime.fromisoformat(date) + timedelta(minutes=int(minute) - 420)
    return int(wall.replace(tzinfo=CHICAGO).timestamp()) * NS


def fixed_clock_dates():
    """Sessions still trading at 11:15 CT: 99 of them, the pinned 96 once `ROLL_DATES` are out."""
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
    """SPD-032: a same-second BBO bucket sees the future, and displayed size may already be gone.

    The fixed-clock audit shorts at 10:01:00.671 CT and covers at 11:15:00.132 CT. The coverage audit counts
    VORB entries whose touch holds the whole order at 671 ms, at 529.5 ms, and at both (`k_paired`). Basis `raw`
    is the displayed size, `last_print` the published single-record depletion and `burst` the causal one.
    """
    tape = _tape(windows_df)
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
        "published": SPD032_PUBLISHED,
    }


def run_spd011_fixture(windows_df, vorb_boundaries, arrival_ms=500, chase_sec=1,
                       bracket_pnl_ticks_by_date=None):
    """SPD-011: a limit at the signal close fills on pullbacks and misses the breakouts that pay.

    Market P&L runs from the touch at arrival to the touch at the scheduled exit. When `bracket_pnl_ticks_by_date`
    is supplied (e.g. from 1-minute bar bracket walks), also computes the bracket-replayed missed/filled ratio.
    """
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
        "published": SPD011_PUBLISHED,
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


def read_live_calibration(path=None, min_required=30):
    """Whether enough distinct, settled v48+ trades exist to calibrate slippage on live fills.

    Deduplicates across synchronized accounts by (tradingDate, slot, signalBar) so identical
    signals across sibling accounts count once. Only explicit bot-qualified v48+ MATCHED+CONFIRMED
    fills count toward v48_distinct_trades.
    """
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


def _slip_summary(values):
    clean = [float(v) for v in values if v is not None and np.isfinite(v)]
    if not clean:
        return {"n": 0, "mean": None, "p50": None, "p95": None}
    arr = np.asarray(clean, dtype=np.float64)
    return {
        "n": int(len(arr)),
        "mean": float(arr.mean()),
        "p50": float(np.percentile(arr, 50)),
        "p95": float(np.percentile(arr, 95)),
    }


def _strip_wall_clock_latency(latency_ms):
    """Keep monotonic execution timing stages only; drop wall-clock barLag."""
    if not isinstance(latency_ms, dict):
        return {}
    out = {}
    for kind, stages in latency_ms.items():
        if not isinstance(stages, dict):
            continue
        out[str(kind)] = {
            str(stage): dict(vals) if isinstance(vals, dict) else vals
            for stage, vals in stages.items()
            if str(stage) != "barLag"
        }
    return out


def _assert_outcome_blind(obj, trail=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            low = str(k).lower()
            if str(k) in _FORBIDDEN_PHYSICS_KEYS or any(
                tok in low for tok in ("pnl", "profit", "win_rate", "winrate", "equity", "room", "balance", "price")
            ) or low in ("net", "win", "loss", "side", "ev"):
                raise ValueError(f"Forbidden outcome key in execution_physics.v1: {trail}{k}")
            _assert_outcome_blind(v, f"{trail}{k}.")
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            _assert_outcome_blind(item, f"{trail}[{i}].")


def build_execution_physics(drift_path, *, latency_ms=None, min_required=30):
    """Host/Slot-11 ONLY: build strictly outcome-blind execution_physics.v1 from cumulative drift JSON."""
    raw_bytes = Path(drift_path).read_bytes()
    source_sha = hashlib.sha256(raw_bytes).hexdigest()
    payload = json.loads(raw_bytes.decode("utf-8"))
    summary = read_live_calibration(drift_path, min_required=min_required)

    # Group verified v48+ MATCHED+CONFIRMED rows across synchronized accounts by distinct signal.
    grouped = {}
    for session in payload.get("sessions", []):
        if session.get("tradingDate", "") <= LAST_PRE_V48_DATE:
            continue
        sess_bot = session.get("bot")
        for trade in session.get("trades", []):
            if (trade.get("status") == "MATCHED"
                    and trade.get("settlement") == "CONFIRMED"
                    and is_calibrated_build(trade.get("bot", sess_bot), trade.get("build", session.get("build")))):
                key = _signal_dedup_key(session, trade)
                grouped.setdefault(key, []).append(trade)

    leg_vals = {"entry": [], "stop": [], "target": [], "timed": []}
    strata = {
        "1-5": {"distinct_signals": 0, "total_contracts": 0, "_entry_slips": []},
        "6-19": {"distinct_signals": 0, "total_contracts": 0, "_entry_slips": []},
        "20-40": {"distinct_signals": 0, "total_contracts": 0, "_entry_slips": []},
    }
    fee_contracts = 0.0
    fee_usd_total = 0.0

    for trades in grouped.values():
        total_qty = sum(int(t.get("liveQty") or 0) for t in trades)
        entry_slips = [
            float(t["entryVsNextOpenTicks"]) if t.get("entryVsNextOpenTicks") is not None
            else float(t["entrySlipTicks"])
            for t in trades
            if (t.get("entryVsNextOpenTicks") is not None or t.get("entrySlipTicks") is not None)
        ]
        if entry_slips:
            mean_e = float(np.mean(entry_slips))
            leg_vals["entry"].append(mean_e)
        else:
            mean_e = None

        bucket = "1-5" if total_qty <= 5 else ("6-19" if total_qty <= 19 else "20-40")
        strata[bucket]["distinct_signals"] += 1
        strata[bucket]["total_contracts"] += total_qty
        if mean_e is not None:
            strata[bucket]["_entry_slips"].append(mean_e)

        for t in trades:
            es = t.get("exitSlipTicks")
            reason = str(t.get("liveExitReason") or "")
            if es is not None:
                if reason == "StopLoss":
                    leg_vals["stop"].append(float(es))
                elif reason in ("ProfitTarget", "Target"):
                    leg_vals["target"].append(float(es))
                elif reason in ("FPX", "SessionClose", "TimedExit"):
                    leg_vals["timed"].append(float(es))
            qty = int(t.get("liveQty") or 0)
            fee = t.get("liveActualFeeUSD")
            if qty > 0 and fee is not None:
                fee_contracts += qty
                fee_usd_total += float(fee)

    strata_clean = {
        k: {
            "distinct_signals": v["distinct_signals"],
            "total_contracts": v["total_contracts"],
            "entry_slip_ticks": _slip_summary(v["_entry_slips"]),
        }
        for k, v in strata.items()
    }
    doc = {
        "schema_version": PHYSICS_SCHEMA,
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_sha256": source_sha,
        "status": summary["status"],
        "v48_distinct_trades": summary["v48_distinct_trades"],
        "total_booked_trades": summary["total_booked_trades"],
        "pre_v48_trades": summary["pre_v48_trades"],
        "unverified_trades": summary["unverified_trades"],
        "min_required": summary["min_required"],
        "leg_slippage_ticks": {leg: _slip_summary(vals) for leg, vals in leg_vals.items()},
        "size_strata": strata_clean,
        "mean_verified_rt_fee_usd": (fee_usd_total / fee_contracts) if fee_contracts > 0 else None,
        "latency_ms": _strip_wall_clock_latency(latency_ms),
    }
    _assert_outcome_blind(doc)
    return doc


def write_execution_physics(drift_path, out_path=None, *, latency_ms=None, min_required=30):
    """Atomically publish validated execution_physics.v1 (tmp -> os.replace)."""
    target = PHYSICS if out_path is None else Path(out_path)
    doc = build_execution_physics(drift_path, latency_ms=latency_ms, min_required=min_required)
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(target.suffix + f".tmp.{os.getpid()}")
    tmp.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, target)
    return doc


def read_execution_physics(path=None, min_required=30):
    """Read validated outcome-blind execution_physics.v1 (research consumer entry point)."""
    target = PHYSICS if path is None else Path(path)
    if not target.is_file():
        return {
            "schema_version": PHYSICS_SCHEMA,
            "generated_utc": None,
            "source_sha256": None,
            "status": "UNCALIBRATED",
            "v48_distinct_trades": 0,
            "total_booked_trades": 0,
            "pre_v48_trades": 0,
            "unverified_trades": 0,
            "min_required": min_required,
            "leg_slippage_ticks": {k: _slip_summary([]) for k in ("entry", "stop", "target", "timed")},
            "size_strata": {},
            "mean_verified_rt_fee_usd": None,
            "latency_ms": {},
        }
    doc = json.loads(target.read_text(encoding="utf-8"))
    if doc.get("schema_version") != PHYSICS_SCHEMA:
        raise ValueError(f"Expected {PHYSICS_SCHEMA}, got {doc.get('schema_version')!r}")
    _assert_outcome_blind(doc)
    v48_count = int(doc.get("v48_distinct_trades", 0))
    req = max(int(min_required), int(doc.get("min_required", min_required)))
    doc["min_required"] = req
    doc["status"] = "CALIBRATED" if v48_count >= req else "UNCALIBRATED"
    return doc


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
        table = pq.read_table(args.boundaries).to_pandas()
        clocks = [ct_ns(date, minute) for date in fixed_clock_dates() for minute in (ENTRY_CLOCK, COVER_CLOCK)]
        receipt = extract_tbbo_windows(np.concatenate([table["entry_ns"], table["exit_ns"], clocks]),
                                       args.source, args.out)
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
