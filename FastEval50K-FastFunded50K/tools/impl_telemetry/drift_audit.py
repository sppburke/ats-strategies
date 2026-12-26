#!/usr/bin/env python3
"""Compare every live fill with the NinjaTrader-verified backtest model on the same MNQ bars."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math
import os
import re
import statistics
import subprocess
import sys
from collections import defaultdict
from contextlib import closing
from datetime import date, datetime, time, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple

import macro_calendar
import schema
import store
from ingest import Parser, open_source, source_context, source_labels

DOCUMENT = "telemetry.drift.v1"
MODEL = "/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot"
TICK, POINT = 0.25, 2.0  # MNQ price step, and dollars per point for one micro
TICK_USD = TICK * POINT

# The rest of this block restates twin.py and the four strategy sources. Signal types keep twin.py's
# numbers, and minutes count from 17:00 CT, so 960 is the bar that closes at 09:00.
SLOT = {1: "Night", 2: "VORB", 3: "VBreak2"}
SIDE = {1: "LONG", -1: "SHORT"}
REASON = {1: "StopLoss", 2: "ProfitTarget", 3: "FPX"}
SHARE = {1: 0.20, 2: 0.30, 3: 0.20}
ENTRY = {1: (1, 900), 2: (945, 1050), 3: (1110, 1275)}
FLAT = {1: 930, 2: 1095, 3: 1290}
VBREAK2 = {1: (177.0, 457.0), -1: (390.0, 130.0)}
LAST_CASH, CLOSE = 1320, 1380
EARLY_CLOSE = (915, 1140, 1155)  # 08:15, 12:00 and 12:15 CT, every scheduled short session since 2019
HISTORY, RANGES = 120, 20
PRESETS = {
    "FastEval50K": dict(sizing="eval", ProfitTarget=3025.0, MaxMicros=40),
    "FastEval50K_MFFU": dict(sizing="mffu", ProfitTarget=3035.0, MaxMicros=30),
    "FastFunded50K": dict(sizing="funded", FundedVersion=11, MaxMicros=40),
    "FastFunded50K_MFFU": dict(sizing="funded", FundedVersion=21, MaxMicros=30),
}
COMMON = dict(EnableNight=False, CostPerMicro=2.0, VerifiedFee=0.0, AbandonBelowRoom=300.0)
FIRM_PASS, STUCK_ROOM = 3000.0, 400.0
MFFU = dict(risk=0.25, single=0.35, dead=60.0, cap=875.0, stop=650.0, least=150.0, fill=0.65)
# Risk share of the room before and after the floor locks, then the daily profit cap.
FUNDED = {10: (0.10, 0.10, 300.0), 11: (0.075, 0.10, 300.0), 21: (0.075, 0.10, 0.0)}
FUNDED_SINGLE, FUNDED_MARGIN, FLOOR_LOCK = 0.20, 100.0, 100.0

TABLE_ROWS = 100
MIN_REGIME_FILLS = 3
MIN_PAUSE_STOP_FILLS = 30
PAUSE_LIMIT = 10.0
STOP_LIMIT = 15.0
# Jan-May 2026 pre-holdout Databento tick-archive 95th and 99th percentiles by measured fill count.
VORB_ENTRY_BANDS = (
    (3, 27.0, 49.0),
    (5, 25.0, 36.0),
    (10, 20.0, 26.0),
    (20, 16.0, 20.0),
    (30, 14.0, 17.0),
)
# Split 09:00 CT vs later VORB and VBreak2 bands (531 ms, 1 micro, +1 tick L1 depletion).
VORB_0900_ENTRY_BANDS = (
    (3, 38.0, 52.0),
    (5, 31.0, 40.0),
    (10, 24.0, 31.0),
    (20, 20.0, 24.0),
    (30, 18.0, 22.0),
)
VORB_LATER_ENTRY_BANDS = (
    (3, 15.0, 18.0),
    (5, 12.0, 15.0),
    (10, 10.0, 12.0),
    (20, 9.0, 10.0),
    (30, 8.0, 9.0),
)
VBREAK2_ENTRY_BANDS = (
    (3, 9.0, 13.0),
    (5, 7.0, 10.0),
    (10, 6.0, 7.0),
    (20, 5.0, 6.0),
    (30, 4.0, 5.0),
)
OVERALL_RT_BANDS = (
    (3, 21.0, 47.0),
    (5, 16.0, 31.0),
    (10, 13.0, 19.0),
    (20, 10.0, 13.0),
    (30, 9.0, 11.0),
)
_SLIPPAGE_BANDS = {
    "overall": OVERALL_RT_BANDS,
    "vorb_entry": VORB_ENTRY_BANDS,
    "vorb_0900_entry": VORB_0900_ENTRY_BANDS,
    "vorb_later_entry": VORB_LATER_ENTRY_BANDS,
    "vbreak2_entry": VBREAK2_ENTRY_BANDS,
}
ARCHIVE_NORMAL_TICKS = {
    "vorb_entry": 6.9,
    "vorb_0900_entry": 8.6,
    "vorb_later_entry": 5.2,
    "vbreak2_entry": 1.9,
    "overall_rt": 3.8,
}
MISMATCHES = {
    "sideMatch": "SIDE_MISMATCH",
    "barMatch": "ENTRY_BAR_MISMATCH",
    "qtyMatch": "QTY_MISMATCH",
    "stopTicksMatch": "STOP_MISMATCH",
    "targetTicksMatch": "TARGET_MISMATCH",
}


# ---------- model ----------


@lru_cache(maxsize=1)
def load_model():
    """Import the frozen model by path. Write neither bytecode nor numba caches beside it.

    twin.py edits sys.path and the project root holds another funded.py, so a plain import can
    silently pick the wrong file.
    """
    folder = Path(os.environ.get("ATS_TELEMETRY_MODEL_DIR") or MODEL)
    os.environ.setdefault("NUMBA_CACHE_DIR", str(store.state_dir() / "cache" / "numba"))
    path, quiet = list(sys.path), sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    modules = []
    try:
        for name in ("twin", "funded"):
            spec = importlib.util.spec_from_file_location(name, folder / f"{name}.py")
            sys.modules[name] = module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            modules.append(module)
    finally:
        sys.path[:], sys.dont_write_bytecode = path, quiet
    return modules


def matrix(bars):
    """Session by minute arrays, the same mapping as sig_vorb.raw without its cache file."""
    import numpy as np
    import pandas as pd

    from ncd_bars import session_minutes

    day, minute = session_minutes(bars["time"])
    keep = (minute >= 1) & (minute <= CLOSE) & ((day + 3) % 7 < 5)
    bars, day, minute = bars[keep], day[keep], minute[keep]
    days = np.unique(day)
    row = np.searchsorted(days, day)
    data = {k: np.full((len(days), CLOSE + 1), np.nan) for k in "OHLC"}
    for key, column in zip("OHLC", ("open", "high", "low", "close")):
        data[key][row, minute] = bars[column].to_numpy()
    volume = np.zeros((len(days), CLOSE + 1))
    volume[row, minute] = bars["volume"].to_numpy()
    # VORB's reference bar opens at 23:00 UTC, the first bar in winter and the 61st in summer.
    evenings = pd.to_datetime(days, unit="D") - pd.Timedelta(hours=6)
    winter = np.array([t.tz_localize(schema.CT).utcoffset() == timedelta(hours=-6) for t in evenings])
    return dict(days=days, V=volume, ref=np.where(winter, 1, 61).astype(np.int64), **data)


def full_holiday(day):
    """Weekdays without any equity index session. Every other one should have bars."""
    from dateutil.easter import easter

    fixed = {("12-25", None), ("01-01", None), ("12-24", 4), ("12-26", 0), ("01-02", 0)}
    name = day.strftime("%m-%d")
    return bool({(name, None), (name, day.weekday())} & fixed) or day == easter(day.year) - timedelta(
        days=2
    )


def _bar_schedule():
    # Some Good Fridays have a short session. Use the same calendar as the registered replay.
    harness = os.environ.get("ATS_RESEARCH_HARNESS_DIR")
    calendar = Path(harness) / "configs/calendars/cme_equity_index.json" if harness else None
    return schema.strict_json(calendar.read_text()) if calendar and calendar.is_file() else None


def size(cfg, kind, side, yard, stop, target, x, floor, today, entries):
    """Contracts, stop ticks and target ticks the strategy submits, or None when it declines.

    x is the profit used for sizing, today the day's profit so far and entries the slot's trades so
    far. The arithmetic keeps the order of twin.run, funded.account and the MFFU source.
    """
    room, cost = x - floor, cfg["CostPerMicro"]
    held = max(cost, cfg["VerifiedFee"])  # Live reserves a verified fee above the modeled one.
    wide = SHARE[kind] * yard
    if kind == 3:
        stop, target = VBREAK2[side]
    elif kind == 1:
        stop = target = math.inf

    if cfg["sizing"] == "eval":
        n = min(cfg["MaxMicros"], math.floor(room / (wide * POINT)))
        if n < 1:
            return None
        fees = n * held
        goal = (cfg["ProfitTarget"] - x + fees) / (n * POINT)
        ticks = math.floor(min(wide, (room - fees) / (n * POINT)) / TICK + 1e-9)
        ticks, aim = min(ticks, stop), min(math.ceil(goal / TICK - 1e-9), target)
        return (int(n), ticks, aim) if ticks >= 2 and aim >= 1 else None

    if cfg["sizing"] == "mffu":
        ticks = math.floor(min(wide / TICK, stop) + 1e-9)
        if entries or today >= MFFU["stop"] - 1e-6 or ticks < 2:
            return None
        risk = ticks * TICK * POINT
        n = min(cfg["MaxMicros"], math.floor(MFFU["risk"] * room / risk))
        if n < 1 and risk <= MFFU["single"] * room:
            n = 1
        fit = math.floor((room - MFFU["dead"]) / (risk + held))
        if fit < 1:
            return None
        n, goal = min(n, fit), cfg["ProfitTarget"] - x
        if goal <= 0:
            n, goal = 1, 25.0
        elif MFFU["cap"] - today < goal:
            goal = MFFU["cap"] - today
            if goal < MFFU["least"]:
                return None
            n = min(n, max(1, math.floor(goal / (MFFU["fill"] * risk))))
        if n < 1:
            return None
        aim = min(math.ceil((goal + n * cost) / (n * POINT) / TICK - 1e-9), target)
        ticks = math.floor(min(ticks * TICK, (room - n * held) / (n * POINT)) / TICK + 1e-9)
        return (int(n), ticks, aim) if ticks >= 2 and aim >= 1 else None

    before, after, cap = FUNDED[cfg["FundedVersion"]]
    ticks = min(math.floor(wide / TICK + 1e-9), stop)
    if cap and today >= cap or ticks < 1:
        return None
    aim = math.ceil(min(2.0 * ticks * TICK, target * TICK) / TICK - 1e-9)
    risk = ticks * TICK * POINT
    n = min(cfg["MaxMicros"], math.floor((after if floor >= FLOOR_LOCK else before) * room / risk))
    # The strategies raise a zero to one micro only while its risk stays within 20% of the room.
    if n < 1 and risk <= FUNDED_SINGLE * room:
        n = 1
    n = min(n, math.floor((room - FUNDED_MARGIN) / (risk + held)))
    return (int(n), ticks, aim) if n >= 1 else None


class Twin:
    """The real signal generators and exit walk, one session at a time."""

    def __init__(self, bars):
        import numpy as np

        model, funded = load_model()
        self.data = data = matrix(bars)
        self.days = [date(1970, 1, 1) + timedelta(days=int(d)) for d in data["days"]]
        self.index = {d: i for i, d in enumerate(self.days)}
        self.yard = model.yard(data).tolist()
        try:
            first, signals = model.events(data)
            self.first, self.signals = first.tolist(), signals.tolist()
        except IndexError:  # twin.events cannot sort an empty table.
            self.first, self.signals = [0] * (len(self.days) + 1), []
        self.walk = funded.walk
        seen = np.isfinite(data["C"])
        rows = np.arange(len(self.days))
        self.last = (CLOSE - np.argmax(seen[:, ::-1], axis=1)).tolist()
        start = np.isfinite(data["O"][rows, data["ref"]])
        self.opened = (start & np.isfinite(data["O"][:, 1])).tolist()
        self.full = np.cumsum(start & seen[:, 931 : LAST_CASH + 1].all(axis=1)).tolist()
        schedule = _bar_schedule()
        early = schedule["early_closes"] if schedule else {}
        self.last_complete_session = None
        for i in reversed(range(len(self.days))):
            day = self.days[i].isoformat()
            end = early.get(day, LAST_CASH)
            # A session ending before the cash open has only the overnight bars to verify.
            first = 931 if end >= 931 else 1
            if self.opened[i] and seen[i, first : end + 1].all():
                self.last_complete_session = day
                break

    def _whole(self, d):
        """The cash session has ended. A short session counts once a later one proves it was final."""
        last = self.last[d]
        return last >= LAST_CASH or last in EARLY_CLOSE and d + 1 < len(self.days)

    def short(self, day):
        return self.last[self.index[day]] < LAST_CASH

    def _joined(self, d):
        """The session before this one is present and whole."""
        a, b = self.days[d - 1], self.days[d]
        skipped = (a + timedelta(days=n) for n in range(1, (b - a).days))
        return self._whole(d - 1) and all(x.weekday() > 4 or full_holiday(x) for x in skipped)

    def coverage(self, day, trades=(), yards=()):
        """Whether the bars can judge a session. Missing bars must never look like a wrong trade."""
        d = self.index.get(day)
        if d is None or not self.opened[d] or not self._whole(d):
            return "PENDING_BAR_FLUSH"
        if any(t["exitBar"] > self.last[d] for t in trades):
            return "PENDING_BAR_FLUSH"
        # VBreak2 needs the session before. An older gap only shifts the yardstick, so it does no
        # harm while the live yardstick confirms the model's.
        if d == 0 or self.full[d - 1] < HISTORY or not self._joined(d):
            return "INSUFFICIENT_HISTORY"
        sound = all(self._joined(i) for i in range(max(1, d - RANGES + 1), d))
        if not sound and not (yards and all(abs(y - self.yard[d]) <= TICK for y in yards)):
            return "INSUFFICIENT_HISTORY"
        return "COMPLETE"

    def replay(self, day, cfg, x, floor, live=None, on_size=None):
        """Model trades of one session from its starting balance, optionally beside the live trades.

        Alone, the model carries its own result and position through the day, exactly like twin.run
        and funded.chain. Beside live trades it follows the real account between signals: the cash
        booked so far and the minutes spent in the market. Every fill is then judged on its own
        decision, and one shifted stop cannot surface as a second, unrelated mismatch. The settings
        may be a function of the minute, for a strategy restarted during the session.
        """
        d = self.index[day]
        yard, data = self.yard[d], self.data
        settings = cfg if callable(cfg) else lambda minute: cfg
        cfg = settings(0)
        funded = cfg["sizing"] == "funded"
        rows = self.signals[self.first[d] : self.first[d + 1]]
        trades, busy, taken = [], 0, set()
        if not yard > 0 or x - floor < (STUCK_ROOM if funded else cfg["AbandonBelowRoom"]):
            return trades
        for i, (_, decided, fill, kind, side, stop, target, _) in enumerate(rows):
            decided, fill, kind, side = int(decided), int(fill), int(kind), int(side)
            cfg = settings(decided)
            slot, (opens, ends) = SLOT[kind], ENTRY[kind]
            # Strategy 6 rows carry the closing minute of their 59-minute bar in the stop column.
            if (
                kind == 1
                and not cfg["EnableNight"]
                or not opens <= (stop + 1 if kind == 1 else fill) < ends
            ):
                continue
            pair = None
            for t in live or ():
                if (
                    t["slot"] == slot
                    and id(t) not in taken
                    and t["entryBar"]
                    and abs(t["entryBar"] - fill) <= 1
                ):
                    pair = t
                    break
            if decided < busy and not pair:
                continue
            own = sum(t["slot"] == slot for t in trades)
            if live is None:
                booked = real = sum(t["net"] for t in trades)
            else:
                done = [t for t in live if t["exitBar"] <= decided]
                booked = math.fsum(t["netModeledUSD"] or 0.0 for t in done)
                real = math.fsum(
                    t["netModeledUSD"] or 0.0 if t["netActualUSD"] is None else t["netActualUSD"]
                    for t in done
                )
                there = sum(t["slot"] == slot and (t["entryBar"] or 0) <= decided for t in live)
                own = there if pair else max(own, there)
            now = x + min(booked, real)
            if now <= floor + 1.0 or not funded and x + real >= cfg.get("PassProfit", FIRM_PASS) - 1e-6:
                break
            today = booked if funded else max(booked, real)
            if on_size is not None:
                on_size(decided)
            order = size(cfg, kind, side, yard, stop, target, now, floor, today, own)
            if order is None:
                continue
            n, ticks, aim = order
            late = FLAT[kind]
            if kind == 1:  # The next change of side closes the position early.
                late = min([late, *(int(r[1]) for r in rows[i + 1 :] if r[3] == 1)])
            bar, price, why = self.walk(
                data["O"],
                data["H"],
                data["L"],
                data["C"],
                d,
                fill,
                side,
                ticks * TICK,
                aim * TICK,
                late,
            )
            entry = float(data["O"][d, fill])
            fee = n * cfg["CostPerMicro"]
            trades.append(
                dict(slot=slot, side=side, qty=n, stop=ticks, target=aim, decided=decided,
                     triggerMinute=(int(stop) if kind == 1 else decided), fill=fill, exitBar=int(bar),
                     flat=FLAT[kind], signal=float(data["C"][d, decided]), entry=entry, exit=float(price), reason=REASON[int(why)],
                     fee=fee, net=side * (price - entry) * n * POINT - fee, room=now - floor, live=pair)
            )  # fmt: skip
            busy = int(bar)
            if pair:
                taken.add(id(pair))
                busy = pair["exitBar"]
        return trades


# ---------- live evidence ----------

_N = r"(-?\d+(?:\.\d+)?|NaN)"
_LINE = re.compile(r"(\d{4}-\d\d-\d\d) (\d\d:\d\d:\d\d\.\d{1,7}) (.*)")
_BANNER = schema.BANNER
_SETTING = re.compile(
    r"\b(MaxMicros|ProfitTarget|EnableNight|AbandonBelowRoom|FundedVersion)[ =](True|False|\d+(?:\.\d+)?)"
)
_FEE = re.compile(r"\bfees per micro=(\d+(?:\.\d+)?)")
_SESSION = re.compile(
    rf"session (\d{{4}}-\d\d-\d\d), confirmed cash {_N}, model {_N}, floor {_N}, room {_N}, daily {_N},"
)
_LIVE = re.compile(rf"live on MNQ [\d-]+, start {_N}, yardstick {_N},")
_SUBMIT = re.compile(
    rf"submitting (night|open|midday|drill) entry (\S+) side (-?1) qty (\d+) stop {_N} target {_N} ticks,"
    rf".*? cash {_N}, model {_N}, room {_N}"
)
_FILL = re.compile(
    rf"execution (\S+) order (\S+) (.+?) (?:BuyToCover|SellShort|Buy|Sell) qty (\d+) price {_N}"
    rf" signal (\S*) +at (\S+) commission "
)
_ORDER = schema.PLAIN_ORDER
_EXIT_SCHED = re.compile(r"exit \(scheduled .*?\) qty \d+ for (\S+)")
_BRACKET = re.compile(rf"order (\S+) (Stop loss|Profit target) \(\S*\) .*? stop {_N} limit {_N} ")
_BOOKED = re.compile(rf"cash expected {_N} from {_N}, gross {_N}, modeled net {_N},")
_CLOSED = re.compile(r"closed (?:long|short) \d+ micros, .* on (\d{4}-\d\d-\d\d)$")
_CASH = re.compile(rf"(?:USD CashValue #\d+|cash confirmed) {_N}")
# The first HOLD of a run and every later reason for it.
_HELD = ("HOLD: ", "additional safety fault: ")
# The strategy cleared its marker, or a later start read an account record without a pending trade.
_SETTLED = re.compile(
    r"\brecovery marker cleared\b|^startup .*\bstateOk=True\b.*\brecovery required=False\b"
)
_NAME = re.compile(r"([A-Za-z][A-Za-z0-9_-]*?)_(v\d+|Fast(?:Eval|Funded)50K(?:_MFFU)?)\.log")
_WORDS = {"night": "Night", "open": "VORB", "midday": "VBreak2", "drill": "Drill"}
_EXITS = {
    "Stop loss": "StopLoss",
    "Profit target": "ProfitTarget",
    "Exit on session close": "SessionClose",
}
FIRMS = ("lucid", "boxcar", "mffu", "fundednext")
SETTLE = timedelta(minutes=2)


def minute_of(moment, day):
    """Bar that holds a fill, in minutes after 17:00 CT. A fill on the minute opens the next bar."""
    start = datetime.combine(day - timedelta(days=1), time(17), schema.CT)
    return int((moment.astimezone(schema.CT) - start).total_seconds() // 60) + 1


def moment_of(day, minute):
    return datetime.combine(day - timedelta(days=1), time(17), schema.CT) + timedelta(minutes=minute)


def session_of(moment):
    """Trading day that a moment belongs to. Each session starts at 17:00 CT the evening before."""
    day = (moment.astimezone(schema.CT) + timedelta(hours=7)).date()
    return day + timedelta(days=max(0, 7 - day.weekday()) if day.weekday() > 4 else 0)


def clock(minute):
    return None if minute is None else f"{(1020 + minute) // 60 % 24:02d}:{(1020 + minute) % 60:02d}"


def number(text):
    value = float(text)
    return int(value) if value.is_integer() else value


def average(fills):
    return math.fsum(q * p for _, q, p, _ in fills) / sum(q for _, q, _, _ in fills)


def close_trade(raw, day, label):
    """Turn the log lines of one finished round trip into a wire-shaped trade."""
    entries, exits = raw["entries"], raw["exits"]
    held = sum(q for _, q, _, _ in entries)
    if not held or held != sum(q for _, q, _, _ in exits):
        return None
    side = raw["side"]
    paid, got = average(entries), average(exits)
    prices = [raw["brackets"].get(order) for *_, order in exits]
    expected = None
    if None not in prices:
        expected = math.fsum(q * p for (_, q, _, _), p in zip(exits, prices)) / held
    gross, modeled = raw["gross"], raw["modeled"]
    fee = None
    if raw["cash"] is not None:
        fee = round(raw["before"] + gross - raw["cash"], 6)
        # Until all postings arrive the balance does not explain the trade. Leave the fee unknown.
        if not 0 <= fee <= 10 * held:
            fee = None
    first, last = min(entries)[0], max(entries)[0]
    submitted = raw["submitted"]
    trigger_bar = raw.get("triggerBar")
    entry_ticks = raw.get("entry_ticks")
    if entry_ticks and raw.get("submitted_ticks") is not None:
        first_ticks = min(entry_ticks)
        sub_ms = round(schema.delta_ms_100ns(first_ticks, raw["submitted_ticks"]))
    else:
        first_ticks = None
        sub_ms = round((first - submitted) / timedelta(milliseconds=1))
    if trigger_bar is None:
        bar_ms = None
    elif first_ticks is not None:
        _, trig_ticks = schema.parse_log_ts_100ns(trigger_bar.isoformat())
        bar_ms = round(schema.delta_ms_100ns(first_ticks, trig_ticks))
    else:
        bar_ms = round((first - trigger_bar) / timedelta(milliseconds=1))
    adj_lo, adj_hi, bound_ms = schema.compute_clock_bounds(
        raw.get("lowers", ()), raw.get("uppers", ())
    )
    return {
        **label, "tradingDate": day, "slot": raw["slot"], "side": SIDE[side],
        "entrySignal": raw["signal"].split("_")[0], "qtyRequested": raw["qty"], "qtyFilled": held,
        "fillCount": len(entries), "entrySpanMs": (last - first) / timedelta(milliseconds=1),
        "signalPrice": None, "avgEntryPrice": paid, "entrySlipTicks": None, "exitReason": raw["reason"],
        "expectedExitPrice": expected, "avgExitPrice": got,
        "exitSlipTicks": None if expected is None else side * (expected - got) / TICK,
        "grossUSD": gross, "actualFeeUSD": fee, "modeledFeeUSD": round(gross - modeled, 6),
        "netActualUSD": None if fee is None else gross - fee, "netModeledUSD": modeled,
        "holdSeconds": (max(exits)[0] - first).total_seconds(), "yardstick": raw["yardstick"],
        "roomBefore": raw["room"], "stopTicks": raw["stop"], "targetTicks": raw["target"],
        "submitToFillMs": sub_ms,
        "barCloseToFillMs": bar_ms,
        "clockOffsetMinMs": adj_lo, "clockOffsetMaxMs": adj_hi, "clockOffsetBoundMs": bound_ms,
        "exactEntryTime": True, "entryTicks": first_ticks,
        "entry": first, "exit": max(exits)[0], "source": "legacy_log",
    }  # fmt: skip


def _reconcile_clock_bounds(observations, *, trade_build=None):
    """Order-independent reconciliation of same-fill clock intervals with affirmative build provenance.

    Returns (lo, hi, bound):
      - Any half-null, non-finite, reversed, or mutually exclusive interval suppresses the bound to (None, None, None).
      - When affirmative compatible build observations exist (obs_build == trade_build, non-null), returns their
        intersection and bound so bannerless observations can never certify or tighten published fill_latency.
      - When only bannerless/unattributed observations exist, preserves private (lo, hi) diagnostics and returns
        bound=None so both drift_audit and research-harness tbbo exclude unattributed fill_latency from publication.
    """
    all_lo, all_hi = [], []
    proven_lo, proven_hi = [], []
    contradicted = False
    for lo, hi, obs_build in observations:
        if lo is None and hi is None:
            continue
        if (
            lo is None
            or hi is None
            or isinstance(lo, bool)
            or isinstance(hi, bool)
            or not (math.isfinite(float(lo)) and math.isfinite(float(hi)))
        ):
            contradicted = True
            continue
        flo, fhi = float(lo), float(hi)
        if flo > fhi:
            contradicted = True
            continue
        all_lo.append(flo)
        all_hi.append(fhi)
        if obs_build is not None and trade_build is not None and obs_build == trade_build:
            proven_lo.append(flo)
            proven_hi.append(fhi)
    if contradicted or not all_lo:
        return None, None, None
    eff_lo, eff_hi = max(all_lo), min(all_hi)
    if eff_lo > eff_hi:
        return None, None, None
    if proven_lo:
        p_lo, p_hi = max(proven_lo), min(proven_hi)
        if p_lo > p_hi:
            return None, None, None
        return p_lo, p_hi, max(abs(p_lo), abs(p_hi))
    return eff_lo, eff_hi, None


def read_log(path, firm, alias, bot=None, *, is_archive=False):
    """Runs with their settings, session balances and finished trades of one plain-text strategy log."""
    runs, sessions, trades, seen = [], {}, [], None
    holds, settled, stops = [], [], []
    build, session, raw = None, None, None
    source_str = str(Path(path).absolute())
    read_ticks = None

    def finish(at_eof=False):
        nonlocal raw
        if raw and raw["day"]:
            if at_eof and raw.get("closed_ticks") is not None and not raw.get("clock_final"):
                provisional = is_archive or (
                    read_ticks is not None
                    and -schema.POST_CLOSE_SKEW_100NS
                    <= (read_ticks - raw["closed_ticks"])
                    < schema.POST_CLOSE_WINDOW_100NS
                )
                if provisional:
                    raw["lowers"] = []
                    raw["uppers"] = []
            label = {"firm": firm, "alias": alias, "bot": bot, "build": build}
            trade = close_trade(raw, raw["day"], label)
            if trade:
                trades.append(trade)
        raw = None

    with open_source(path) as stream:
        st = os.fstat(stream.fileno())
        written = datetime.fromtimestamp(st.st_mtime, timezone.utc)
        read_ticks = st.st_mtime_ns // 100
        for line in stream:
            head = _LINE.match(line.decode("utf-8", "replace").rstrip())
            if not head:
                continue
            text = head[3]
            seen, seen_ticks = schema.parse_log_ts_100ns(f"{head[1]}T{head[2]}")
            if (
                raw is not None
                and raw["closed_ticks"] is not None
                and seen_ticks - raw["closed_ticks"] >= schema.POST_CLOSE_WINDOW_100NS
            ):
                raw["clock_final"] = True
            if text.startswith(_HELD):
                holds.append(seen)
            elif _SETTLED.search(text):
                settled.append(seen)
            if text.startswith("session close enabled="):
                finish()
                build = None
                runs.append(
                    {
                        "from": seen,
                        "until": None,
                        "settings": {},
                        "build": None,
                        "source": source_str,
                        "ended_by_log_eof": False,
                        "is_archive": bool(is_archive),
                    }
                )
                if m := _FEE.search(text):
                    runs[-1]["settings"]["VerifiedFee"] = float(m[1])
            elif text.startswith("trading hours ") or "extra settings: " in text:
                if runs:
                    runs[-1]["settings"].update(
                        (k, v == "True" if v in ("True", "False") else number(v))
                        for k, v in _SETTING.findall(text)
                    )
            elif m := _BANNER.match(text):
                bot, build = m.groups()
                if runs and runs[-1]["build"] is None:
                    runs[-1]["build"] = build
            elif text.startswith("watchdog stopped"):
                stops.append(seen)
                if runs:
                    runs[-1]["until"] = seen
                    runs[-1]["ended_by_log_eof"] = False
            elif m := _SESSION.match(text):
                finish()
                cash, model, floor, _, daily = map(float, m.groups()[1:])
                session = sessions.setdefault(
                    m[1], {"x": model - daily, "floor": floor, "yardstick": None}
                )
            elif (m := _LIVE.match(text)) and session:
                session["yardstick"] = session["yardstick"] or float(m[2])
            elif m := _SUBMIT.match(text):
                finish()
                numbers = [float(v) for v in m.groups()[4:]]
                raw = dict(slot=_WORDS[m[1]], signal=m[2], side=int(m[3]), qty=int(m[4]), stop=numbers[0], target=numbers[1],
                           before=numbers[2], room=numbers[4], submitted=seen, submitted_ticks=seen_ticks,
                           entries=[], entry_ticks=[], exits=[], brackets={}, ids=set(),
                           gross=None, modeled=None, cash=None, reason=None, day=None,
                           closed_ticks=None, clock_final=False,
                           yardstick=session and session["yardstick"],
                           uppers=[], lowers=[], order_init={}, order_cancel_req={},
                           first_entry_fill_seen=None, exit_sched_seen=None)  # fmt: skip
            elif raw is None:
                continue
            elif m := _EXIT_SCHED.search(text):
                if m[1] == raw["signal"] and raw["day"] is None:
                    raw["exit_sched_seen"] = seen_ticks
            elif m := _FILL.match(text):
                execution, order, name, qty, price, signal, at = m.groups()
                if execution in raw["ids"] or raw["signal"] not in (name, signal):
                    continue
                try:
                    b_ts, b_ticks = schema.record_fill_clock_evidence(raw, name, at, seen_ticks)
                except (ValueError, TypeError):
                    continue
                raw["ids"].add(execution)
                fill = (b_ts, int(qty), float(price), order)
                if name == raw["signal"]:
                    raw["entries"].append(fill)
                    raw["entry_ticks"].append(b_ticks)
                else:
                    raw["exits"].append(fill)
                    raw["reason"] = _EXITS.get(name, "FPX")
            elif m := _ORDER.match(text):
                oid, oname, osig, ostate, at = m.groups()
                try:
                    schema.record_order_clock_evidence(raw, oid, oname, osig, ostate, at, seen_ticks)
                except (ValueError, TypeError):
                    pass
                if bm := _BRACKET.match(text):
                    raw["brackets"][bm[1]] = float(bm[3] if bm[2] == "Stop loss" else bm[4])
            elif m := _BRACKET.match(text):
                raw["brackets"][m[1]] = float(m[3] if m[2] == "Stop loss" else m[4])
            elif m := _BOOKED.match(text):
                raw["gross"], raw["modeled"] = float(m[3]), float(m[4])
            elif (m := _CLOSED.match(text)) and raw["gross"] is not None:
                raw["day"] = m[1]
                raw["closed_ticks"] = seen_ticks
            elif (m := _CASH.match(text)) and raw["exits"] and seen <= max(raw["exits"])[0] + SETTLE:
                raw["cash"] = float(m[1])
        finish(at_eof=True)
    for r in runs:
        r["log_end"] = seen
    return {
        "bot": bot,
        "runs": runs,
        "sessions": sessions,
        "trades": trades,
        "holds": holds,
        "settled": settled,
        "stops": stops,
        "seen": (seen if is_archive else max(written, seen or written)),
    }


_ARCHIVE_NAME = re.compile(
    r"^([A-Za-z][A-Za-z0-9_-]*?)_(Fast(?:Eval|Funded)50K(?:_MFFU)?)_[^_]+_(?:\d{4}-\d\d-\d\d|unknown)(?:-\d+)?\.log$"
)


def _mapped_logs(mode=None):
    root = store.state_dir()
    pulled = source_labels(os.environ.get("ATS_TELEMETRY_PULL_MAP") or root / "pull_map.tsv", pull=True, mode=mode)
    for _, firm, alias, bot in pulled:
        path = (root / "snapshots" / f"{alias}_{bot}.log").absolute()
        yield path, (firm, alias, bot), True
    for file, firm, alias, bot in source_labels(
        os.environ.get("ATS_TELEMETRY_SOURCES") or root / "sources.tsv", mode=mode
    ):
        yield Path(file).expanduser().absolute(), (firm, alias, bot), False


def logs(extra):
    """Every strategy log on this host with its public labels, and whether to rebuild its trades."""
    root = store.state_dir()
    known = {}
    for path, labels, _ in _mapped_logs():
        known.setdefault(path, labels)
    extra = [Path(p).absolute() for p in extra]
    snap_dir = root / "snapshots"
    found = {p.absolute() for p in snap_dir.glob("*.log")}
    archive_dir = snap_dir / "archive"
    archived = {p.absolute() for p in archive_dir.glob("*.log")} if archive_dir.is_dir() else set()
    known_pairs = sorted(
        known.values(),
        key=lambda x: len(f"{x[1]}_{x[2]}_"),
        reverse=True,
    )
    for path in sorted(found | archived | {p for p in known if p.is_file()} | set(extra)):
        if path in known:
            firm, alias, bot = known[path]
        elif path in archived:
            matched_pair = next(
                (
                    (f, a, b)
                    for f, a, b in known_pairs
                    if path.name.startswith(f"{a}_{b}_")
                ),
                None,
            )
            if matched_pair is not None:
                firm, alias, bot = matched_pair
            elif am := _ARCHIVE_NAME.fullmatch(path.name):
                firm, alias, bot = None, am[1], am[2]
            else:
                name = _NAME.fullmatch(path.name)
                plain = name[1] if name else re.sub(r"[^A-Za-z0-9_.-]+", "-", path.stem)[:96] or "log"
                firm, alias, bot = None, plain, None
        else:
            name = _NAME.fullmatch(path.name)
            plain = name[1] if name else re.sub(r"[^A-Za-z0-9_.-]+", "-", path.stem)[:96] or "log"
            inferred_bot = name[2] if (name and name[2] in PRESETS) else None
            firm, alias, bot = None, plain, inferred_bot
        if firm is None:
            firm = next((f for f in FIRMS if alias.split("_")[0] == f), None)
        rebuild = path in extra or (path not in archived and path.name.endswith("_v46.log"))
        yield path, firm, alias, bot, rebuild


def table(db, kind):
    keys = store.COLUMNS[kind]
    tname = store.TABLES[kind]
    cols = {r[1] for r in db.execute(f"PRAGMA table_info({tname})")}
    for row in db.execute(f"SELECT * FROM {tname} ORDER BY ts"):
        event = {
            "legacy": row["legacy"],
            **{k: (row[store.snake(k)] if store.snake(k) in cols else None) for k in keys},
        }
        # Before source verification, a wire value alone could populate trading_mode.
        if kind == "trade_complete" and not event["sourceVerified"]:
            event["tradingMode"] = event["deploymentId"] = None
        yield event


def same_trade(a, b):
    """One round trip seen in two sources: the same entry minute, give or take one, or equal fills."""
    if any(a[k] != b[k] for k in ("tradingDate", "alias", "bot", "slot")):
        return False
    if a["entryBar"] and b["entryBar"]:
        gap = abs(a["entryBar"] - b["entryBar"])
        if gap <= 1 or gap >= 30:  # Slots re-enter on 30-minute bars.
            return gap <= 1
    prices = ("avgEntryPrice", "avgExitPrice")
    return (a["side"], a["qtyFilled"]) == (b["side"], b["qtyFilled"]) and all(
        abs(a[k] - b[k]) < 1e-6 for k in prices
    )


class Evidence:
    """Everything the live side recorded, from the warehouse first and plain logs second."""

    def __init__(self, db, extra=()):
        self.trades, self.incomplete, self.unread = [], 0, 0
        self.runs, self.starts = defaultdict(list), defaultdict(dict)
        self.structured_starts = defaultdict(list)
        self.blocked, self.safety, self.eod = defaultdict(list), defaultdict(list), {}
        self.yards, self.seen, self.sessions = defaultdict(list), {}, {}
        self.holds, self.settled, self.stops = defaultdict(list), defaultdict(list), defaultdict(list)
        self.plain_holds = defaultdict(list)
        self.hold_events = defaultdict(list)
        self.fleet_caps = defaultdict(list)
        self.fleet_untrusted = set()
        self.fill_latencies = defaultdict(list)
        self.entry_dispatches = defaultdict(list)
        self.evidence_days = defaultdict(set)
        self.unreconciled = defaultdict(set)
        with db:
            db.execute("BEGIN")
            for kind in (
                "trade_complete",
                "signal_blocked",
                "safety_event",
                "session_start",
                "session_eod",
            ):
                for row in table(db, kind):
                    self._row(kind, row)
            self._load_fleet_caps(db)
            self._load_exec_timings(db)
            self._load_evidence_days(db)
        archive_root = (store.state_dir() / "snapshots" / "archive").absolute()
        log_trades = []
        for path, firm, alias, bot, rebuild in logs(extra):
            is_archive = path.parent.absolute() == archive_root
            try:
                firm, alias = schema.label(firm), schema.label(alias)
                log = read_log(path, firm, alias, bot, is_archive=is_archive)
            except (OSError, ValueError):
                self.unread += 1
                continue
            who = alias, log["bot"]
            if log["seen"] is not None:
                self._saw(who, log["seen"])
            self.runs[who] += log["runs"]
            self.holds[who] += log["holds"]
            self.plain_holds[who] += log["holds"]
            self.settled[who] += log["settled"]
            self.stops[who] += log.get("stops", ())
            for r in log["runs"]:
                self.evidence_days[who].add(session_of(r["from"]).isoformat())
                if r.get("until") is not None:
                    self.evidence_days[who].add(session_of(r["until"]).isoformat())
            for h in log["holds"]:
                self.evidence_days[who].add(session_of(h).isoformat())
            for st in log.get("stops", ()):
                self.evidence_days[who].add(session_of(st).isoformat())
            for se in log["settled"]:
                self.evidence_days[who].add(session_of(se).isoformat())
            for day, start in log["sessions"].items():
                self._session(day, firm, who)
                self.evidence_days[who].add(day)
                self.starts[who].setdefault(day, start)
                if start["yardstick"]:
                    self.yards[day, *who].append(start["yardstick"])
            for trade in log["trades"]:
                if trade.get("tradingDate"):
                    self.evidence_days[who].add(trade["tradingDate"])
                log_trades.append((trade, rebuild))
        # Establish trade-creating logs before enrichment-only logs (archives) so pathname order never drops clock evidence.
        for trade, rebuild in log_trades:
            if rebuild:
                self._trade(trade, True)
        for trade, rebuild in log_trades:
            if not rebuild:
                self._trade(trade, False)
        for who, runs in self.runs.items():
            # Deduplicate overlapping archived/active runs before bounding cross-log open runs.
            dedup = {}
            for r in runs:
                key = (r["from"], r.get("build"), tuple(sorted(r.get("settings", {}).items())))
                prev = dedup.get(key)
                if prev is None:
                    dedup[key] = dict(r)
                else:
                    if prev.get("until") is None and r.get("until") is not None:
                        prev["until"] = r["until"]
                        prev["ended_by_log_eof"] = r.get("ended_by_log_eof", False)
                    if not r.get("is_archive"):
                        prev["is_archive"] = False
                    if r.get("log_end") is not None and (
                        prev.get("log_end") is None or r["log_end"] > prev["log_end"]
                    ):
                        prev["log_end"] = r["log_end"]
            ordered = sorted(dedup.values(), key=lambda r: (r["from"], r.get("log_end") or r["from"]))
            for idx, r in enumerate(ordered):
                if r.get("until") is None and r.get("log_end") is not None:
                    later_other = next(
                        (
                            o
                            for o in ordered[idx + 1 :]
                            if o["from"] > r["from"] and o.get("source") != r.get("source")
                        ),
                        None,
                    )
                    if later_other is not None:
                        r["until"] = min(r["log_end"], later_other["from"])
                        r["ended_by_log_eof"] = True
                    elif r.get("is_archive"):
                        # Superseded archive-only run never extends past its own last observation.
                        r["until"] = r["log_end"]
                        r["ended_by_log_eof"] = True
            self.runs[who] = ordered
        self._attach_persisted_timings()
        self.trades.sort(key=lambda t: (t["tradingDate"], t["entry"] or t["exit"]))

    def _load_fleet_caps(self, db):
        cols = {r[1] for r in db.execute("PRAGMA table_info(ops_health)")}
        if "max_micros" not in cols:
            return
        run_since_expr = "run_since" if "run_since" in cols else "NULL AS run_since"
        status_expr = "status" if "status" in cols else "NULL AS status"
        for row in db.execute(
            f"SELECT ts, trading_date, firm, alias, bot, build, max_micros, {run_since_expr}, {status_expr} "
            "FROM ops_health WHERE source='fleet' ORDER BY ts"
        ):
            if not (row["trading_date"] and row["alias"]):
                continue
            if row["max_micros"] is None and row["status"] in ("FAIL", "ERROR", "STALE", "DISCONNECTED"):
                self.fleet_untrusted.add((row["trading_date"], row["alias"]))
                continue
            if not row["bot"]:
                continue
            self.fleet_caps[(row["trading_date"], row["alias"], row["bot"])].append(
                {
                    "firm": row["firm"],
                    "build": row["build"],
                    "max_micros": int(row["max_micros"]) if row["max_micros"] is not None else None,
                    "ts": schema.parse_log_ts(row["ts"]),
                    "run_since": schema.parse_log_ts(row["run_since"]) if row["run_since"] else None,
                }
            )

    def _load_evidence_days(self, db):
        """Record every bot-attributed day with execution, legacy, or verified fleet activity."""
        for tname in ("signal_evals", "order_submits", "fills", "exec_timings", "legacy_observations"):
            cols = {r[1] for r in db.execute(f"PRAGMA table_info({tname})")}
            if not {"trading_date", "alias", "bot"} <= cols:
                continue
            for row in db.execute(
                f"SELECT DISTINCT trading_date, alias, bot FROM {tname} "
                "WHERE trading_date IS NOT NULL AND alias IS NOT NULL AND bot IS NOT NULL"
            ):
                self.evidence_days[(row["alias"], row["bot"])].add(row["trading_date"])
        for (day, alias, bot), obs_list in self.fleet_caps.items():
            # Keep affirmative morning heartbeat activity even if a later restart/stale fault marks the day untrusted for continuous settings proof.
            if (day, alias) not in self.fleet_untrusted or any(o["max_micros"] is not None for o in obs_list):
                self.evidence_days[(alias, bot)].add(day)
        ops_cols = {r[1] for r in db.execute("PRAGMA table_info(ops_health)")}
        if {"trading_date", "alias", "bot", "connected", "stale"} <= ops_cols:
            status_clause = (
                " AND (status IS NULL OR status NOT IN ('FAIL','ERROR','STALE','DISCONNECTED'))"
                if "status" in ops_cols
                else ""
            )
            for row in db.execute(
                "SELECT DISTINCT trading_date, alias, bot FROM ops_health "
                "WHERE trading_date IS NOT NULL AND alias IS NOT NULL AND bot IS NOT NULL "
                f"AND connected=1 AND stale=0{status_clause}"
            ):
                self.evidence_days[(row["alias"], row["bot"])].add(row["trading_date"])

    def _load_exec_timings(self, db):
        cols = {r[1] for r in db.execute("PRAGMA table_info(exec_timings)")}
        if not cols:
            return
        has_fl = {"slot", "entry_signal", "submit_to_fill_ms", "clock_offset_min_ms", "clock_offset_max_ms"} <= cols
        for row in db.execute("SELECT * FROM exec_timings ORDER BY ts"):
            kind = row["kind"]
            if kind == "fill_latency" and has_fl:
                if not (row["trading_date"] and row["alias"] and row["bot"] and row["slot"]):
                    continue
                lo = row["clock_offset_min_ms"]
                hi = row["clock_offset_max_ms"]
                bound = None
                if lo is not None and hi is not None and math.isfinite(lo) and math.isfinite(hi) and lo <= hi:
                    bound = max(abs(float(lo)), abs(float(hi)))
                fl_dt, fl_ticks = schema.parse_log_ts_100ns(row["ts"])
                self.fill_latencies[(row["trading_date"], row["alias"], row["bot"], row["slot"])].append(
                    {
                        "ts": fl_dt,
                        "ts_ticks": fl_ticks,
                        "build": row["build"],
                        "entrySignal": row["entry_signal"],
                        "submitToFillMs": row["submit_to_fill_ms"],
                        "barCloseToFillMs": row["bar_close_to_fill_ms"] if "bar_close_to_fill_ms" in cols else None,
                        "clockOffsetMinMs": lo,
                        "clockOffsetMaxMs": hi,
                        "clockOffsetBoundMs": bound,
                    }
                )
            elif kind == "entry_dispatch":
                if not (row["trading_date"] and row["alias"] and row["bot"]):
                    continue
                stages = {}
                for st in ("barToSub", "watch", "recon", "total", "save", "brackets", "check", "enter"):
                    c = store.snake(st + "Ms")
                    if c in cols and row[c] is not None and math.isfinite(float(row[c])):
                        stages[st] = float(row[c])
                if stages:
                    self.entry_dispatches[(row["trading_date"], row["alias"], row["bot"])].append(
                        {
                            "ts": schema.parse_log_ts(row["ts"]),
                            "build": row["build"],
                            "stages": stages,
                        }
                    )

    def _attach_persisted_timings(self):
        for t in self.trades:
            day = date.fromisoformat(t["tradingDate"])
            cands = self.fill_latencies.get((t["tradingDate"], t["alias"], t["bot"], t["slot"]), ())
            groups = defaultdict(list)
            for fl in cands:
                if t.get("entrySignal") and fl["entrySignal"] and t["entrySignal"] != fl["entrySignal"]:
                    continue
                if t.get("build") and fl["build"] and t["build"] != fl["build"]:
                    continue
                fl_bar = minute_of(fl["ts"], day)
                if t.get("entryBar") is not None and abs(fl_bar - t["entryBar"]) > 1:
                    continue
                if t.get("submitToFillMs") is not None:
                    if fl["submitToFillMs"] != t["submitToFillMs"]:
                        continue
                    if t.get("entryTicks") is not None and fl["ts_ticks"] != t["entryTicks"]:
                        continue
                    if t.get("entryTicks") is None and t.get("exactEntryTime") and t.get("entry") is not None and fl["ts"] != t["entry"]:
                        continue
                groups[(fl["ts_ticks"], fl["entrySignal"], fl["submitToFillMs"])].append((fl, fl_bar))
            obs = list(t.pop("_clock_obs", ()))
            if len(groups) == 1:
                (fl_list,) = groups.values()
                rep_fl, fl_bar = next(
                    ((fl, fb) for fl, fb in fl_list if fl["build"] is not None and fl["barCloseToFillMs"] is not None),
                    next(
                        ((fl, fb) for fl, fb in fl_list if fl["build"] is not None),
                        fl_list[0],
                    ),
                )
                if t.get("submitToFillMs") is None:
                    t["entry"] = rep_fl["ts"]
                    t["entryTicks"] = rep_fl.get("ts_ticks")
                    t["entryBar"] = fl_bar
                    t["exactEntryTime"] = True
                    t["submitToFillMs"] = rep_fl["submitToFillMs"]
                if t.get("barCloseToFillMs") is None:
                    bctf = next((fl["barCloseToFillMs"] for fl, _ in fl_list if fl["barCloseToFillMs"] is not None), None)
                    if bctf is not None:
                        t["barCloseToFillMs"] = bctf
                for fl, _ in fl_list:
                    obs.append((fl["clockOffsetMinMs"], fl["clockOffsetMaxMs"], fl["build"]))
            if obs:
                lo, hi, bound = _reconcile_clock_bounds(obs, trade_build=t.get("build"))
                t["clockOffsetMinMs"] = lo
                t["clockOffsetMaxMs"] = hi
                t["clockOffsetBoundMs"] = bound
            if t.get("entry") is not None and t.get("entryDispatchMs") is None:
                ed_cands = self.entry_dispatches.get((t["tradingDate"], t["alias"], t["bot"]), ())
                linked_rows = [
                    ed
                    for ed in ed_cands
                    if (not (t.get("build") and ed["build"]) or t["build"] == ed["build"])
                    and abs((ed["ts"] - t["entry"]).total_seconds()) <= 5.0
                ]
                if len(linked_rows) > 1:
                    # Prefer build-attributed rows when an identical bannerless copy also exists.
                    attributed = [ed for ed in linked_rows if ed.get("build") is not None]
                    if attributed:
                        linked_rows = attributed
                    dedup_ed = {
                        (ed["ts"], tuple(sorted(ed["stages"].items()))): ed["stages"]
                        for ed in linked_rows
                    }
                    linked = list(dedup_ed.values())
                else:
                    linked = [ed["stages"] for ed in linked_rows]
                if len(linked) == 1:
                    t["entryDispatchMs"] = dict(linked[0])

    def _saw(self, who, moment):
        self.seen[who] = max(moment, self.seen.get(who, moment))

    def _session(self, day, firm, who):
        self.sessions[day, *who] = self.sessions.get((day, *who)) or firm

    def _row(self, kind, row):
        who, day = (row["alias"], row["bot"]), row["tradingDate"]
        moment = datetime.fromisoformat(row["ts"])
        self._saw(who, moment)
        if day:
            self.evidence_days[who].add(day)
        if kind == "trade_complete":
            if any(
                row[k] is None for k in ("slot", "side", "qtyFilled", "avgEntryPrice", "avgExitPrice")
            ):
                self.incomplete += 1
                return
            hold = row["holdSeconds"]
            # The wire cuts its time to whole seconds. Rounding up keeps an entry that filled just
            # after a bar closed inside its own bar.
            entry = None if hold is None else moment + timedelta(seconds=1 - hold)
            self._trade({**row, "entry": entry, "exit": moment, "source": "telemetry"})
        elif kind == "safety_event":
            if row["kind"] == "HOLD":
                self.holds[who].append(moment)
                hold_day = session_of(moment).isoformat() if row["legacy"] else day
                if hold_day:
                    self.evidence_days[who].add(hold_day)
                self.hold_events[hold_day, *who].append((moment, bool(row["legacy"]), row["detail"]))
            elif row["detail"] == schema.MARKER_CLEARED:
                self.settled[who].append(moment)
            if not schema.recovered(row):  # A finished recovery explains no missed trade.
                self.safety[who].append((moment, row["kind"], row["legacy"]))
            return
        elif kind == "signal_blocked":
            if row["legacy"]:  # Plain lines carry the calendar day, which differs in the evening.
                day = session_of(moment).isoformat()
                self.evidence_days[who].add(day)
            self.blocked[day, *who].append((moment, row))
        elif kind == "session_start":
            self.structured_starts[day, *who].append(row)
        elif kind == "session_eod":
            self.eod[day, *who] = row
        self._session(day, row["firm"], who)
        if row["yardstick"]:
            self.yards[day, *who].append(row["yardstick"])

    def _trade(self, trade, add=True):
        """Count a round trip once. A plain log refines a wire trade and adds one only when told to."""
        day = date.fromisoformat(trade["tradingDate"])
        trade["entryBar"] = minute_of(trade["entry"], day) if trade["entry"] else None
        trade["exitBar"] = minute_of(trade["exit"], day)
        obs = None
        if trade["source"] == "legacy_log" and (
            trade.get("clockOffsetMinMs") is not None or trade.get("clockOffsetMaxMs") is not None
        ):
            obs = (trade.get("clockOffsetMinMs"), trade.get("clockOffsetMaxMs"), trade.get("build"))
        for known in self.trades:
            if same_trade(known, trade):
                if (
                    known.get("tradingMode") is not None
                    and trade.get("tradingMode") is not None
                    and known.get("tradingMode") != trade.get("tradingMode")
                ) or (
                    known["source"] == "telemetry"
                    and trade["source"] == "telemetry"
                    and known.get("tradingMode") != trade.get("tradingMode")
                ):
                    raise ValueError("conflicting tradingMode for same trade")
                if trade["source"] == "legacy_log":  # Execution times are exact, wire times derived.
                    known.update({k: trade[k] for k in ("entry", "exit", "entryBar", "exitBar")})
                    if trade.get("exactEntryTime"):
                        known["exactEntryTime"] = True
                    if trade.get("entryTicks") is not None:
                        known["entryTicks"] = trade["entryTicks"]
                    for k in ("submitToFillMs", "barCloseToFillMs"):
                        if trade.get(k) is not None:
                            known[k] = trade[k]
                    if obs is not None:
                        known.setdefault("_clock_obs", []).append(obs)
                known.update({k: v for k, v in trade.items() if known.get(k) is None})
                return
        if add:
            if obs is not None:
                trade.setdefault("_clock_obs", []).append(obs)
            self.trades.append(trade)
        elif trade["slot"] == "Drill":
            return
        else:
            # A rolling log may retain a fill but neither its session header nor its completion.
            self.unreconciled[trade["tradingDate"], trade["alias"], trade["bot"]].add(trade["slot"])
        self._session(trade["tradingDate"], trade["firm"], (trade["alias"], trade["bot"]))

    def _fleet_cap_proof(self, who, moment, *, expected_build=None, expected_firm=None):
        """Return Fleet-proven MaxMicros when firm, bot, build, cap, and pre-decision continuous observation agree."""
        day = session_of(moment).isoformat()
        if (day, who[0]) in getattr(self, "fleet_untrusted", ()):
            return None
        rows = getattr(self, "fleet_caps", {}).get((day, *who), ())
        if expected_firm:
            rows = [r for r in rows if not r.get("firm") or r["firm"] == expected_firm]
        if not rows or any(r["max_micros"] is None for r in rows):
            return None
        caps = {r["max_micros"] for r in rows}
        builds = {r["build"] for r in rows if r.get("build")}
        if len(caps) != 1 or len(builds) != 1 or any(not r.get("build") for r in rows):
            return None
        fleet_build = next(iter(builds))
        if expected_build and fleet_build != expected_build:
            return None
        # Require at least one Fleet observation at or before moment with no intervening logged restart or explicit stop.
        prior_obs = [
            obs
            for r in rows
            if (obs := (r.get("run_since") or r.get("ts"))) is not None and obs <= moment
        ]
        if not prior_obs:
            return None
        anchor = max(prior_obs)
        for r in self.runs.get(who, ()):
            if anchor < r["from"] <= moment:
                return None
            if r.get("until") is not None and not r.get("ended_by_log_eof") and anchor < r["until"] <= moment:
                return None
        return next(iter(caps))

    def _has_pre_decision_fleet_obs(self, who, moment, *, expected_firm=None):
        """True when trusted Fleet heartbeats place the strategy running at or before moment."""
        day = session_of(moment).isoformat()
        if (day, who[0]) in getattr(self, "fleet_untrusted", ()):
            return False
        rows = getattr(self, "fleet_caps", {}).get((day, *who), ())
        if expected_firm:
            rows = [r for r in rows if not r.get("firm") or r["firm"] == expected_firm]
        return any(
            (obs := (r.get("run_since") or r.get("ts"))) is not None and obs <= moment
            for r in rows
        )

    def _resolve_settings(self, who, moment, *, build=None, firm=None):
        """Single time-aware settings resolver returning (cfg, running, logged_max_micros)."""
        runs = self.runs.get(who, [])
        candidates = [r for r in runs if r["from"] <= moment]
        if candidates:
            max_from = candidates[-1]["from"]
            tied = [r for r in candidates if r["from"] == max_from]
            if build and len(tied) > 1:
                matching = [r for r in tied if not r.get("build") or r["build"] == build]
                latest = matching[-1] if matching else tied[-1]
            else:
                latest = tied[-1]
        else:
            latest = None
        active = latest if latest is not None and (latest["until"] is None or moment < latest["until"]) else None
        # Future-session startups never prove an earlier day was stopped; only a same-session late
        # first start with no earlier Fleet running evidence counts as not yet started.
        day_d = session_of(moment)
        same_day_late_start = (
            latest is None
            and any(session_of(r["from"]) == day_d and r["from"] > moment for r in runs)
            and not self._has_pre_decision_fleet_obs(who, moment, expected_firm=firm)
        )
        if latest is None:
            running = not same_day_late_start
        elif active is not None or latest.get("ended_by_log_eof"):
            running = True
        else:
            running = False
        # Standalone watchdog stopped lines in a rolling tail (without startup header) also mark stopped.
        run_floor = latest["from"] if latest is not None else datetime.min.replace(tzinfo=schema.CT)
        if any(run_floor <= st <= moment for st in getattr(self, "stops", {}).get(who, ())):
            running = False
            active = None
        build_mismatch = bool(active is not None and build and active.get("build") and active["build"] != build)
        if build_mismatch and (
            active.get("is_archive")
            or (active.get("log_end") is not None and session_of(active["log_end"]) < session_of(moment))
        ):
            active = None
            build_mismatch = False
        active_settings = active["settings"] if active is not None else {}
        if build_mismatch:
            active_settings = {k: v for k, v in active_settings.items() if k != "MaxMicros"}
        cfg = {
            **COMMON,
            **PRESETS[who[1]],
            **active_settings,
        }
        logged_max_micros = bool(active is not None and not build_mismatch and "MaxMicros" in active.get("settings", {}))
        if running and not logged_max_micros:
            fleet_cap = self._fleet_cap_proof(who, moment, expected_build=build, expected_firm=firm)
            if fleet_cap is not None:
                cfg["MaxMicros"] = fleet_cap
                logged_max_micros = True
        return cfg, running, logged_max_micros

    def has_affirmative_stop(self, who, moment):
        """True only when direct logged stop evidence is in effect at moment."""
        runs = self.runs.get(who, ())
        stop_times = [
            r["until"]
            for r in runs
            if r["from"] <= moment
            and r.get("until") is not None
            and not r.get("ended_by_log_eof")
            and r["until"] <= moment
        ]
        stop_times.extend(st for st in getattr(self, "stops", {}).get(who, ()) if st <= moment)
        if not stop_times:
            return False
        latest_stop = max(stop_times)
        return not any(latest_stop < r["from"] <= moment for r in runs)

    def settings(self, who, moment, *, build=None, firm=None):
        """Settings in force at one moment, and whether the strategy was running then."""
        cfg, running, _ = self._resolve_settings(who, moment, build=build, firm=firm)
        return cfg, running

    def settings_provenance(self, who, moment, *, build=None, firm=None):
        """Active settings strictly in force at moment (latest run <= moment, still active) and MaxMicros provenance."""
        return self._resolve_settings(who, moment, build=build, firm=firm)

    def start(self, day, who, trades):
        """Profit and floor at the start of a session, and where they came from."""
        eod, own = self.eod.get((day, *who)), self.starts[who].get(day)
        if own:
            return own["x"], own["floor"], "session_log"
        if eod and None not in (eod["modelProfit"], eod["dayPnl"], eod["floorRel"]):
            return eod["modelProfit"] - eod["dayPnl"], eod["floorRel"], "session_eod"
        past = max((k[0] for k in self.eod if k[1:] == who and k[0] < day), default=None)
        x, floor, source = 0.0, -2000.0, "default"
        if past:
            row = self.eod[past, *who]
            if None not in (row["confirmedProfit"], row["floorRel"]):
                x = row["confirmedProfit"]
                floor, source = max(row["floorRel"], min(x - 2000.0, FLOOR_LOCK)), "previous_eod"
        if (
            trades
            and trades[0]["roomBefore"] is not None
            and abs(x - floor - trades[0]["roomBefore"]) > 0.01
        ):
            x, source = trades[0]["roomBefore"] + floor, "first_trade_room"
        return x, floor, source

    def session_eod_view(self, day, who):
        """Pure reader-side completion for blank rollover session_eod rows (SPD-090).

        Leaves populated rows and immutable SQLite/JSONL storage untouched.
        """
        eod = self.eod.get((day, *who))
        if eod is None:
            return None
        if eod.get("yardstick") is not None or eod.get("roomStart") is not None:
            return {**eod, "completedByReader": False}

        session = date.fromisoformat(day)
        at_1600 = moment_of(session, CLOSE)
        firm = eod.get("firm") or self.sessions.get((day, *who))
        day_trades = [t for t in self.trades if (t["tradingDate"], t["alias"], t["bot"]) == (day, *who)]

        # 1. Build attribution: unique trading build -> proven active 16:00 CT run -> trusted continuous Fleet -> None.
        trade_builds = {t.get("build") for t in day_trades if t.get("build")}
        if len(trade_builds) == 1:
            build = next(iter(trade_builds))
        elif len(trade_builds) > 1:
            build = None
        else:
            build = None
            runs = self.runs.get(who, ())
            prior_runs = [r for r in runs if r["from"] <= at_1600]
            run_floor = prior_runs[-1]["from"] if prior_runs else datetime.min.replace(tzinfo=schema.CT)
            stopped_standalone = any(run_floor <= st <= at_1600 for st in getattr(self, "stops", {}).get(who, ()))
            if prior_runs and not stopped_standalone:
                max_from = prior_runs[-1]["from"]
                active_tied = [
                    r
                    for r in prior_runs
                    if r["from"] == max_from
                    and (r["until"] is None or at_1600 < r["until"])
                    and (r.get("log_end") is None or session_of(r["log_end"]) >= session)
                ]
                active_builds = {r.get("build") for r in active_tied if r.get("build")}
                if len(active_builds) == 1 and len(active_builds) == len({r.get("build") for r in active_tied}):
                    build = next(iter(active_builds))
            if build is None and (day, who[0]) not in getattr(self, "fleet_untrusted", ()):
                f_rows = getattr(self, "fleet_caps", {}).get((day, *who), ())
                if firm:
                    f_rows = [r for r in f_rows if not r.get("firm") or r["firm"] == firm]
                f_builds = {r["build"] for r in f_rows if r.get("build")}
                if f_rows and len(f_builds) == 1 and not any(not r.get("build") for r in f_rows):
                    prior_obs = [
                        obs
                        for r in f_rows
                        if (obs := (r.get("run_since") or r.get("ts"))) is not None and obs <= at_1600
                    ]
                    if prior_obs:
                        anchor = max(prior_obs)
                        broken = any(
                            (anchor < r["from"] <= at_1600)
                            or (
                                r.get("until") is not None
                                and not r.get("ended_by_log_eof")
                                and anchor < r["until"] <= at_1600
                            )
                            for r in runs
                        ) or any(
                            (anchor < st <= at_1600)
                            or (
                                session_of(st) == session
                                and st <= at_1600
                                and not any(st < r["from"] <= at_1600 for r in runs)
                            )
                            for st in getattr(self, "stops", {}).get(who, ())
                        )
                        if not broken:
                            build = next(iter(f_builds))

        # 2. Yardstick: same-session structured/plain start -> compatible trade yardstick -> None.
        start_yards = [
            float(r["yardstick"])
            for r in self.structured_starts.get((day, *who), ())
            if r.get("yardstick") is not None and math.isfinite(float(r["yardstick"]))
        ]
        own = self.starts.get(who, {}).get(day)
        if own and own.get("yardstick") is not None and math.isfinite(float(own["yardstick"])):
            start_yards.append(float(own["yardstick"]))
        if start_yards:
            yardstick = start_yards[0] if (max(start_yards) - min(start_yards)) <= TICK else None
        else:
            trade_yards = [
                float(t["yardstick"])
                for t in day_trades
                if t.get("yardstick") is not None and math.isfinite(float(t["yardstick"]))
            ]
            yardstick = (
                trade_yards[0]
                if trade_yards and (max(trade_yards) - min(trade_yards)) <= TICK
                else None
            )

        # 3. Starting room: first trade roomBefore -> structured session_start -> plain start -> EOD accounting identity -> None.
        room_start = None
        if day_trades and day_trades[0].get("roomBefore") is not None and math.isfinite(float(day_trades[0]["roomBefore"])):
            room_start = float(day_trades[0]["roomBefore"])
        else:
            struct_rooms = [
                float(r["roomStart"])
                for r in self.structured_starts.get((day, *who), ())
                if r.get("roomStart") is not None and math.isfinite(float(r["roomStart"]))
            ]
            if struct_rooms:
                room_start = struct_rooms[0]
            elif own and own.get("x") is not None and own.get("floor") is not None:
                room_start = float(own["x"]) - float(own["floor"])
            elif all(
                eod.get(k) is not None and math.isfinite(float(eod[k]))
                for k in ("modelProfit", "dayPnl", "floorRel")
            ):
                room_start = float(eod["modelProfit"]) - float(eod["dayPnl"]) - float(eod["floorRel"])

        # 4. Counts: structured-first with deduplicated legacy-only fallback.
        trades_count = len(day_trades)

        b_rows = self.blocked.get((day, *who), ())
        struct_b = [(m, r) for m, r in b_rows if not r.get("legacy")]
        seen_bg = set()
        if struct_b:
            blocked_count = 0
            for _, r in struct_b:
                if r.get("reason") == "BarGap" and r.get("barMinute") is not None:
                    sig = (day, who[0], who[1], r.get("slot"), r.get("barMinute"))
                    if sig in seen_bg:
                        continue
                    seen_bg.add(sig)
                blocked_count += 1
        else:
            blocked_count = 0
            seen_leg = set()
            for m, r in b_rows:
                bm = r.get("barMinute")
                if r.get("reason") == "BarGap" and bm is not None:
                    sig = (day, who[0], who[1], r.get("slot"), bm)
                    if sig in seen_bg:
                        continue
                    seen_bg.add(sig)
                leg_key = (m, r.get("reason"), r.get("slot"), bm)
                if leg_key in seen_leg:
                    continue
                seen_leg.add(leg_key)
                blocked_count += 1

        h_rows = self.hold_events.get((day, *who), ())
        struct_h = [item for item in h_rows if not item[1]]
        if struct_h:
            hold_count = len(struct_h)
        else:
            legacy_moments = {m for m, leg, _ in h_rows if leg} | {
                m for m in self.plain_holds.get(who, ()) if session_of(m).isoformat() == day
            }
            hold_count = len(legacy_moments)

        return {
            **eod,
            "build": build,
            "yardstick": yardstick,
            "roomStart": room_start,
            "tradesCount": trades_count,
            "blockedCount": blocked_count,
            "holdCount": hold_count,
            "completedByReader": True,
        }

    def settlement(self, day, who, trade):
        """Whether a booked trade also reached the durable account record, as far as the logs prove it."""
        done = trade["exit"].replace(microsecond=0)  # The wire cuts its times to whole seconds.
        if any(moment >= done for moment in self.settled[who]):
            return "CONFIRMED"
        if any(m >= done and session_of(m).isoformat() == day for m in self.holds[who]):
            return "UNSETTLED"
        return "UNPROVEN"

    def why_missed(self, day, who, trade):
        """Recorded reason why live did not take one model trade, or None."""
        session = date.fromisoformat(day)
        at = moment_of(session, trade["decided"])
        dec_clock_min = at.hour * 60 + at.minute
        blocked_rows = self.blocked.get((day, *who), ())
        # Dedicated side-independent BarGap matching (excluded from generic 2-minute proximity).
        for moment, row in blocked_rows:
            if row["reason"] != "BarGap" or row["cappedQty"] or row["slot"] != trade["slot"]:
                continue
            gap_min = row.get("barMinute")
            if gap_min is None:
                ct_moment = moment.astimezone(schema.CT)
                ct_min = ct_moment.hour * 60 + ct_moment.minute
                gap_min = (ct_min // 30) * 30 if trade["slot"] == "VBreak2" else ct_min
            if trade["slot"] == "VORB" and gap_min <= dec_clock_min:
                return "BarGap"
            if trade["slot"] == "VBreak2":
                if gap_min == 0 or gap_min == dec_clock_min:
                    return "BarGap"
        near = [
            row["reason"]
            for moment, row in blocked_rows
            if row["reason"] != "BarGap"
            and abs(moment - at) <= SETTLE
            and not row["cappedQty"]
            and row["slot"] in (None, trade["slot"])
            and row["side"] in (None, SIDE[trade["side"]])
        ]
        if near:
            return near[0]
        if self.has_affirmative_stop(who, at) or not self.settings(who, at)[1]:
            return "NotRunning"
        # A HOLD lasts until the strategy restarts. Plain-text connection lines also print at every
        # start, so only wire events count as a lost connection.
        started = [r["from"] for r in self.runs.get(who, ()) if r["from"] <= at]
        since = max([moment_of(date.fromisoformat(day), 0), *started])
        state = {}
        for moment, kind, legacy in self.safety.get(who, ()):
            if not since <= moment <= at:
                continue
            if kind == "RECONNECT":
                state.pop("DISCONNECT", None)
            elif kind in ("HOLD", "RECOVERY") or kind == "DISCONNECT" and not legacy:
                state[kind] = moment
        if "HOLD" in state:  # The line that asks for recovery often comes just before the HOLD itself.
            state.pop("RECOVERY", None)
        return next(iter(state), None)


# ---------- comparison ----------


def agree(a, b, tolerance=1e-6):
    return None if a is None or b is None else abs(a - b) <= tolerance


def live_fields(t):
    """What the live side alone can say about a trade, before any model is involved."""
    side = 1 if t["side"] == "LONG" else -1
    signal, slip = t["signalPrice"], t["entrySlipTicks"]
    if slip is None and signal is not None:
        slip = side * (t["avgEntryPrice"] - signal) / TICK
    fee, model = t["actualFeeUSD"], t["modeledFeeUSD"]
    actual, modeled = t["netActualUSD"], t["netModeledUSD"]
    out = {
        "slot": t["slot"], "side": t["side"], "source": t["source"], "build": t.get("build"),
        "entrySignal": t.get("entrySignal"), "settlement": t.get("settlement"),
        "liveEntryTime": t["entry"] and t["entry"].astimezone(schema.CT).isoformat(timespec="milliseconds"),
        "liveExitTime": t["exit"].astimezone(schema.CT).isoformat(timespec="milliseconds"),
        "liveQty": t["qtyFilled"], "liveQtyRequested": t["qtyRequested"], "liveFillCount": t["fillCount"],
        "liveStopTicks": t["stopTicks"], "liveTargetTicks": t["targetTicks"], "liveRoom": t["roomBefore"],
        "liveAvgEntry": t["avgEntryPrice"], "liveExpectedExit": t["expectedExitPrice"], "liveAvgExit": t["avgExitPrice"],
        "liveExitReason": t["exitReason"], "liveActualFeeUSD": fee, "liveNetActualUSD": actual, "liveNetModeledUSD": modeled,
        "submitToFillMs": t.get("submitToFillMs"), "barCloseToFillMs": t.get("barCloseToFillMs"),
        "clockOffsetMinMs": t.get("clockOffsetMinMs"), "clockOffsetMaxMs": t.get("clockOffsetMaxMs"),
        "clockOffsetBoundMs": t.get("clockOffsetBoundMs"),
        "entrySlipTicks": slip, "exitSlipTicks": t["exitSlipTicks"],
        "feeDriftUSD": None if None in (fee, model) else model - fee,
        "netVsOwnModelUSD": None if None in (actual, modeled) else actual - modeled,
    }  # fmt: skip
    if t.get("tradingMode") is not None:
        out["tradingMode"] = t["tradingMode"]
    if t.get("deploymentId"):
        # The private audit's general secret filter masks contiguous 64-character tokens.
        out["deploymentId"] = [t["deploymentId"][:32], t["deploymentId"][32:]]
    if t.get("entryDispatchMs"):
        out["entryDispatchMs"] = dict(t["entryDispatchMs"])
    return out


def twin_fields(t):
    return {
        "slot": t["slot"], "side": SIDE[t["side"]], "twinSide": SIDE[t["side"]], "twinQty": t["qty"],
        "twinStopTicks": t["stop"], "twinTargetTicks": t["target"], "twinRoom": t["room"],
        "signalBar": clock(t["decided"]), "signalBarClose": t["signal"], "twinEntryBar": clock(t["fill"]),
        "twinEntryOpen": t["entry"], "twinExitBar": clock(t["exitBar"]), "twinExitPrice": t["exit"],
        "twinExitReason": t["reason"], "twinModeledFeeUSD": t["fee"], "twinNetModeledUSD": t["net"],
    }  # fmt: skip


def matched(t, m):
    """One live trade beside its model trade. Adverse slippage is positive on every leg."""
    side = 1 if t["side"] == "LONG" else -1
    qty = t["qtyFilled"]
    reason = "FPX" if t["exitReason"] == "SessionClose" else t["exitReason"]
    entry = side * (t["avgEntryPrice"] - m["entry"]) / TICK
    leave = t["exitSlipTicks"]
    # Scheduled exits can report their own fill as expected. A matching model exit gives an independent price.
    if t["exitReason"] == "FPX" and m["reason"] == "FPX" and agree(t["exitBar"], m["exitBar"], 1):
        leave = side * (m["exit"] - t["avgExitPrice"]) / TICK
    elif t["expectedExitPrice"] is not None:
        leave = side * (t["expectedExitPrice"] - t["avgExitPrice"]) / TICK
    entry_usd, exit_usd = entry * TICK_USD * qty, (leave or 0.0) * TICK_USD * qty
    fee = drift = residual = None
    if t["actualFeeUSD"] is not None:
        fee = m["fee"] - t["actualFeeUSD"]
    if t["netActualUSD"] is not None:
        drift = t["netActualUSD"] - m["net"]
    if None not in (fee, drift):
        residual = drift - (-entry_usd - exit_usd + fee)
    requested = t["qtyFilled"] if t["qtyRequested"] is None else t["qtyRequested"]
    row = {
        **live_fields(t), **twin_fields(m), "status": "MATCHED", "side": t["side"],
        "sideMatch": side == m["side"], "barMatch": agree(t["entryBar"], m["fill"], 1),
        "qtyMatch": requested == m["qty"], "stopTicksMatch": agree(t["stopTicks"], m["stop"]),
        "targetTicksMatch": agree(t["targetTicks"], m["target"]),
        "exitReasonMatch": reason and reason == m["reason"], "exitBarMatch": agree(t["exitBar"], m["exitBar"], 1),
        "entryVsNextOpenTicks": entry, "entryVsSignalCloseTicks": side * (t["avgEntryPrice"] - m["signal"]) / TICK,
        "exitVsExpectedTicks": leave, "exitVsTwinTicks": side * (m["exit"] - t["avgExitPrice"]) / TICK,
        "totalSlipTicks": entry + (leave or 0.0), "entrySlipUSD": entry_usd, "exitSlipUSD": exit_usd,
        "feeDriftUSD": fee, "totalModelDriftUSD": drift, "pathResidualUSD": residual,
    }  # fmt: skip
    row["pathDivergence"] = row["exitReasonMatch"] is False or row["exitBarMatch"] is False
    if (
        row.get("barCloseToFillMs") is None
        and t.get("exactEntryTime")
        and t.get("entry") is not None
        and row["barMatch"] is True
    ):
        trig_min = m.get("triggerMinute", m["decided"])
        bar_close = moment_of(date.fromisoformat(t["tradingDate"]), trig_min)
        if t.get("entryTicks") is not None:
            _, bar_ticks = schema.parse_log_ts_100ns(bar_close.isoformat())
            row["barCloseToFillMs"] = round(schema.delta_ms_100ns(t["entryTicks"], bar_ticks))
        else:
            row["barCloseToFillMs"] = round((t["entry"] - bar_close) / timedelta(milliseconds=1))
    row["flags"] = [flag for key, flag in MISMATCHES.items() if row[key] is False]
    return row


def blocked_beside_model(twin, session, blocked):
    """Compare blocked signals with the raw model signals, before sizing and position limits."""
    result = {"checked": 0, "inModel": 0, "notInModel": 0, "priceDiffTicks": [], "shortenedSkipped": 0}
    eligible = []
    for moment, row in blocked:
        if row.get("legacy") or row["cappedQty"] or row["reason"] == "BarGap" or row["slot"] not in SLOT.values():
            continue
        if row["reason"] == "ShortenedSession":
            result["shortenedSkipped"] += 1
            continue
        eligible.append((moment, row))
    if not eligible:
        return result

    d = twin.index[session]
    signals = {
        (SLOT[kind], SIDE[side], int(decided))
        for _, decided, _, kind, side, *_ in twin.signals[twin.first[d] : twin.first[d + 1]]
    }
    result["checked"] = len(eligible)
    for moment, row in eligible:
        # minute_of identifies a fill bar. A block belongs to the decision at the preceding close.
        minute = minute_of(moment, session) - 1
        for decided in (minute, minute - 1, minute + 1):
            if (row["slot"], row["side"], decided) not in signals:
                continue
            result["inModel"] += 1
            price, close = row.get("signalPrice"), twin.data["C"][d, decided]
            if price is not None and close is not None and math.isfinite(price) and math.isfinite(close):
                result["priceDiffTicks"].append(abs(price - float(close)) / TICK)
            break
        else:
            result["notInModel"] += 1
    return result


def audit_session(evidence, twin, day, firm, alias, bot, *, idle=False, macro_lookup=None):
    """Every live trade and every model trade of one bot on one trading day."""
    who, session = (alias, bot), date.fromisoformat(day)
    trades = [] if idle else [t for t in evidence.trades if (t["tradingDate"], t["alias"], t["bot"]) == (day, *who)]
    known = bot in PRESETS
    for t in trades:
        t["settlement"] = evidence.settlement(day, who, t)
    yards = [] if idle else evidence.yards.get((day, *who), [])
    status = "PENDING_BAR_FLUSH" if twin is None else twin.coverage(session, trades, yards)
    result = {
        "tradingDate": day, "firm": firm, "alias": alias, "bot": bot, "bar_status": status, "twin_audited": False,
        "settings": None, "start": None, "session_eod": None if idle else evidence.session_eod_view(day, who),
        "liveYardstick": None, "twinYardstick": None, "yardstickDiffPts": None,
        "yardstickMatch": None, "flags": [], "trades": [],
        "unsettled_trades": sum(t["settlement"] == "UNSETTLED" for t in trades),
        "model_path_comparable": False,
    }  # fmt: skip
    if yards:
        result["liveYardstick"] = yards[0]
    sess_builds = {t.get("build") for t in trades if t.get("build")}
    sess_build = next(iter(sess_builds)) if len(sess_builds) == 1 else None
    if known:
        cfg, _ = evidence.settings(who, moment_of(session, CLOSE), build=sess_build, firm=firm)
        x, floor, source = evidence.start(day, who, trades)
        result["settings"] = {
            k: cfg[k]
            for k in ("MaxMicros", "ProfitTarget", "EnableNight", "CostPerMicro", "FundedVersion")
            if k in cfg
        }
        result["start"] = {"confirmedProfit": x, "floorRel": floor, "room": x - floor, "source": source}
        known = cfg["sizing"] != "funded" or cfg["FundedVersion"] in FUNDED
    if not known or status != "COMPLETE":
        if idle:
            return None
        result["trades"] = [{**live_fields(t), "status": "PENDING", "flags": []} for t in trades]
        if not known:
            result["bar_status"] = "UNSUPPORTED_BOT"
        return result

    if idle:
        short_day = bool(twin.short(session))
        result["idle"] = True
        result["short_day"] = short_day
        result["twinYardstick"] = twin.yard[twin.index[session]]

        def idle_settings(m):
            return evidence.settings_provenance(who, moment_of(session, m), build=sess_build, firm=firm)[0]

        seq_model = twin.replay(session, idle_settings, x, floor, live=None)
        result["model_path_trades"] = len(seq_model)
        idle_rows = []
        for m in seq_model:
            if short_day:
                reason = "ShortenedSession"
            elif evidence.has_affirmative_stop(who, moment_of(session, m["decided"])):
                reason = "NotRunning"
            else:
                reason = "NoLiveLog"
            idle_rows.append((m["fill"], {**twin_fields(m), "status": "MISSED_BLOCKED", "reason": reason, "flags": []}))
        result["trades"] = [row for _, row in sorted(idle_rows, key=lambda r: r[0])]
        return result

    result["twin_audited"] = True
    result["blocked_beside_model"] = blocked_beside_model(twin, session, evidence.blocked.get((day, *who), ()))
    result["twinYardstick"] = yard = twin.yard[twin.index[session]]
    if yards:
        gap = max((y - yard for y in yards), key=abs)
        result["yardstickDiffPts"], result["yardstickMatch"] = gap, abs(gap) <= TICK
        if not result["yardstickMatch"]:
            result["flags"].append("YARDSTICK_MISMATCH")

    model = twin.replay(
        session,
        lambda m: evidence.settings(who, moment_of(session, m), build=sess_build, firm=firm)[0],
        x,
        floor,
        trades,
    )
    # SPD-075: Independent sequential model account path (live=None) carrying its own profit & room.
    seq_logged = []

    def seq_settings(m):
        return evidence.settings_provenance(who, moment_of(session, m), build=sess_build, firm=firm)[0]

    def on_seq_size(decided_m):
        seq_logged.append(
            evidence.settings_provenance(who, moment_of(session, decided_m), build=sess_build, firm=firm)[2]
        )

    try:
        seq_model = twin.replay(session, seq_settings, x, floor, live=None, on_size=on_seq_size)
    except TypeError:
        seq_model = twin.replay(session, seq_settings, x, floor, live=None)
        for t in seq_model:
            on_seq_size(t["decided"])
    seq_cfg, _, _ = evidence.settings_provenance(who, moment_of(session, CLOSE), build=sess_build, firm=firm)
    seq_funded = seq_cfg["sizing"] == "funded"
    model_path_net = math.fsum(t["net"] for t in seq_model)
    model_end_room = x - floor + model_path_net
    non_drill = [t for t in trades if t["slot"] != "Drill"]
    live_nets = [
        t["netActualUSD"] if t["netActualUSD"] is not None else t["netModeledUSD"]
        for t in non_drill
    ]
    all_live_nets_known = all(v is not None for v in live_nets)
    live_session_net = math.fsum(live_nets) if all_live_nets_known else None
    live_minus_model_path = (
        live_session_net - model_path_net if live_session_net is not None else None
    )
    result.update(
        {
            "model_path_net": model_path_net,
            "model_end_room": model_end_room,
            "model_below_abandon_threshold": (
                not seq_funded and model_end_room < seq_cfg["AbandonBelowRoom"]
            ),
            "model_below_stuck_threshold": (seq_funded and model_end_room < STUCK_ROOM),
            "model_path_trades": len(seq_model),
            "model_path_conditional": bool(seq_logged) and not all(seq_logged),
            "model_path_comparable": False,
            "live_session_net": live_session_net,
            "live_minus_model_path": live_minus_model_path,
        }
    )
    left = [t for t in trades if t["slot"] != "Drill" and not any(m["live"] is t for m in model)]
    for m in model:
        if not m["live"]:
            # Every strategy sits out a short session, but only some of them say so on the wire.
            m["why"] = evidence.why_missed(day, who, m) or (
                "ShortenedSession" if twin.short(session) else None
            )
        if not m["live"] and m["why"] is None:
            # A late or early entry in the same slot is still that slot's trade, on the wrong bar.
            m["live"] = next((t for t in left if t["slot"] == m["slot"]), None)
            left = [t for t in left if t is not m["live"]]
    rows = []
    for m in model:
        if m["live"]:
            row = matched(m["live"], m)
            if macro_lookup and row.get("slot") == "VORB" and row.get("signalBar") == "09:00":
                rels = macro_lookup.get((day, "09:00"))
                if rels:
                    row["macroReleases0900"] = list(rels)
        else:
            # A position can stay open until its slot ends, so an earlier log cannot prove a miss.
            stale = (
                evidence.seen.get(who, moment_of(session, 0)) < moment_of(session, m["flat"]) + SETTLE
            )
            status = (
                "MISSED_BLOCKED" if m["why"] else "PENDING_LIVE_LOG" if stale else "MISSED_UNEXPLAINED"
            )
            row = {**twin_fields(m), "status": status, "reason": m["why"], "flags": []}
            if status == "MISSED_UNEXPLAINED":
                row["flags"] = [status]
        rows.append((m["fill"], row))
    has_pending_live = any(r["status"] == "PENDING_LIVE_LOG" for _, r in rows)
    result["model_path_comparable"] = bool(
        not twin.short(session)
        and result["unsettled_trades"] == 0
        and all_live_nets_known
        and not has_pending_live
    )
    for t in left:
        rows.append(
            (
                t["entryBar"] or t["exitBar"],
                {**live_fields(t), "status": "PHANTOM_SIGNAL", "flags": ["PHANTOM_SIGNAL"]},
            )
        )
    for t in trades:
        if t["slot"] == "Drill":  # A drill calibrates fees on purpose. No model signal belongs to it.
            rows.append(
                (t["entryBar"] or t["exitBar"], {**live_fields(t), "status": "DRILL", "flags": []})
            )
    result["trades"] = [row for _, row in sorted(rows, key=lambda r: r[0])]
    return result


# ---------- summary ----------


def total(rows, key):
    known = [r[key] for r in rows if r.get(key) is not None]
    return math.fsum(known) if known else None


def slippage_limits(fills: int, *, kind: str = "overall") -> tuple[float, float]:
    """Interpolated (p95, p99) archive tick bands for a measured fill count (clamped at 30+)."""
    if kind not in _SLIPPAGE_BANDS:
        raise ValueError(f"unsupported slippage regime kind: {kind!r}")
    if not isinstance(fills, int) or isinstance(fills, bool) or fills < MIN_REGIME_FILLS:
        raise ValueError(f"fills must be an integer >= {MIN_REGIME_FILLS}, got {fills!r}")
    bands = _SLIPPAGE_BANDS[kind]
    for (n0, p95_0, p99_0), (n1, p95_1, p99_1) in zip(bands, bands[1:]):
        if fills <= n1:
            frac = (fills - n0) / (n1 - n0)
            return (
                round(p95_0 + frac * (p95_1 - p95_0), 6),
                round(p99_0 + frac * (p99_1 - p99_0), 6),
            )
    return (bands[-1][1], bands[-1][2])


def regime(value, fills: int, *, kind: str = "overall") -> str:
    """Sample-size-calibrated slippage regime from the Jan-May 2026 Databento tick archive."""
    if kind not in _SLIPPAGE_BANDS:
        raise ValueError(f"unsupported slippage regime kind: {kind!r}")
    if not isinstance(fills, int) or isinstance(fills, bool) or fills < 0:
        raise ValueError(f"fills must be a non-negative integer, got {fills!r}")
    if value is None or fills == 0:
        return "NO_DATA"
    if fills < MIN_REGIME_FILLS:
        return "TOO_FEW"
    p95, p99 = slippage_limits(fills, kind=kind)
    val = round(value, 6)
    if val <= p95:
        return "NORMAL"
    if val <= p99:
        return "WATCH"
    return "ACT"


def slippage(rows):
    vorb = [r for r in rows if r["slot"] == "VORB"]
    vbreak2 = [r for r in rows if r["slot"] == "VBreak2"]
    vorb_e = [r["entryVsNextOpenTicks"] for r in vorb if r.get("entryVsNextOpenTicks") is not None]
    vorb_0900_e = [
        r["entryVsNextOpenTicks"]
        for r in vorb
        if r.get("signalBar") == "09:00" and r.get("entryVsNextOpenTicks") is not None
    ]
    vorb_later_e = [
        r["entryVsNextOpenTicks"]
        for r in vorb
        if r.get("signalBar") and r.get("signalBar") != "09:00" and r.get("entryVsNextOpenTicks") is not None
    ]
    vbreak2_e = [r["entryVsNextOpenTicks"] for r in vbreak2 if r.get("entryVsNextOpenTicks") is not None]
    all_e = [r["entryVsNextOpenTicks"] for r in rows if r.get("entryVsNextOpenTicks") is not None]
    all_x = [r["exitVsExpectedTicks"] for r in rows if r.get("exitVsExpectedTicks") is not None]
    complete_rt = [
        r["totalSlipTicks"]
        if r.get("totalSlipTicks") is not None
        else r["entryVsNextOpenTicks"] + r["exitVsExpectedTicks"]
        for r in rows
        if r.get("entryVsNextOpenTicks") is not None and r.get("exitVsExpectedTicks") is not None
    ]
    mean_vorb = round(statistics.fmean(vorb_e), 6) if vorb_e else None
    mean_vorb_0900 = round(statistics.fmean(vorb_0900_e), 6) if vorb_0900_e else None
    mean_vorb_later = round(statistics.fmean(vorb_later_e), 6) if vorb_later_e else None
    mean_vbreak2 = round(statistics.fmean(vbreak2_e), 6) if vbreak2_e else None
    mean_entry = round(statistics.fmean(all_e), 6) if all_e else None
    mean_exit = round(statistics.fmean(all_x), 6) if all_x else None
    mean_total = round(statistics.fmean(complete_rt), 6) if complete_rt else None
    return {
        "fills": len(rows),
        "vorb_fills": len(vorb),
        "vbreak2_fills": len(vbreak2),
        "vorb_entry_measured": len(vorb_e),
        "vorb_0900_entry_measured": len(vorb_0900_e),
        "vorb_later_entry_measured": len(vorb_later_e),
        "vbreak2_entry_measured": len(vbreak2_e),
        "total_slip_measured": len(complete_rt),
        "mean_vorb_entry_ticks": mean_vorb,
        "mean_vorb_0900_entry_ticks": mean_vorb_0900,
        "mean_vorb_later_entry_ticks": mean_vorb_later,
        "mean_vbreak2_entry_ticks": mean_vbreak2,
        "mean_entry_ticks": mean_entry,
        "mean_exit_ticks": mean_exit,
        "mean_total_ticks": mean_total,
        "vorb_entry_regime": regime(mean_vorb, len(vorb_e), kind="vorb_entry"),
        "vorb_0900_entry_regime": regime(mean_vorb_0900, len(vorb_0900_e), kind="vorb_0900_entry"),
        "vorb_later_entry_regime": regime(mean_vorb_later, len(vorb_later_e), kind="vorb_later_entry"),
        "vbreak2_entry_regime": regime(mean_vbreak2, len(vbreak2_e), kind="vbreak2_entry"),
        "overall_slip_regime": regime(mean_total, len(complete_rt), kind="overall"),
    }


def summarize(sessions, *, trading_mode=None):
    """Totals for any selection of audited sessions, oldest first."""
    active = [s for s in sessions if not s.get("idle")]
    idle = [s for s in sessions if s.get("idle")]
    non_short_idle = [s for s in idle if not s.get("short_day")]
    short_idle = [s for s in idle if s.get("short_day")]
    rows = [t for s in active for t in s["trades"]]
    pairs = [t for t in rows if t["status"] == "MATCHED"]
    blocked = [s["blocked_beside_model"] for s in active if "blocked_beside_model" in s]
    price_diffs = [diff for b in blocked for diff in b["priceDiffTicks"]]
    flags = sorted({f for part in (*active, *rows) for f in part["flags"]})
    count = {name: sum(t["status"] == name for t in rows) for name in STATUSES}
    slip = slippage(pairs)
    comp = [s for s in active if s.get("model_path_comparable") and s.get("live_minus_model_path") is not None]
    cond_n = sum(bool(s.get("model_path_conditional")) for s in comp)
    excl_n = sum(
        not bool(s.get("model_path_comparable"))
        for s in active
        if "model_path_comparable" in s
    )
    modes = (trading_mode,) if trading_mode is not None else schema.TRADING_MODES
    return {
        "parity_status": "ALERT" if flags else "OK",
        "flags": flags,
        "sessions": len(active),
        "audited_sessions": sum(s["twin_audited"] for s in active),
        "idle_sessions": len(non_short_idle),
        "idle_model_trades": sum(int(s.get("model_path_trades") or 0) for s in non_short_idle),
        "short_idle_sessions": len(short_idle),
        "blocked_checked": sum(b["checked"] for b in blocked),
        "blocked_in_model": sum(b["inModel"] for b in blocked),
        "blocked_price_differs": sum(diff > 0 for diff in price_diffs),
        "blocked_max_price_diff_ticks": max(price_diffs, default=0.0),
        "blocked_not_in_model": sum(b["notInModel"] for b in blocked),
        "blocked_shortened_skipped": sum(b["shortenedSkipped"] for b in blocked),
        "gate_d": {mode: _deployment_progress(active, mode) for mode in modes},
        "counts": count,
        "booked_trades": sum(count[name] for name in BOOKED),
        "settlement_confirmed_trades": sum(t.get("settlement") == "CONFIRMED" for t in rows),
        "unsettled_trades": sum(t.get("settlement") == "UNSETTLED" for t in rows),
        "path_divergences": sum(t["pathDivergence"] for t in pairs),
        **slip,
        "trailing_30": slippage(pairs[-30:]),
        "total_model_drift_usd": total(pairs, "totalModelDriftUSD"),
        "fee_drift_usd": total(pairs, "feeDriftUSD"),
        "entry_slip_usd": total(pairs, "entrySlipUSD"),
        "exit_slip_usd": total(pairs, "exitSlipUSD"),
        "path_residual_usd": total(pairs, "pathResidualUSD"),
        "model_path_comparable_sessions": len(comp),
        "model_path_conditional_sessions": cond_n,
        "model_path_excluded_sessions": excl_n,
        "total_model_path_net_usd": total(comp, "model_path_net"),
        "total_live_session_net_usd": total(comp, "live_session_net"),
        "total_live_minus_model_path_usd": total(comp, "live_minus_model_path"),
    }


STATUSES = (
    "MATCHED",
    "MISSED_BLOCKED",
    "MISSED_UNEXPLAINED",
    "PHANTOM_SIGNAL",
    "PENDING",
    "PENDING_LIVE_LOG",
    "DRILL",
)
BOOKED = ("MATCHED", "PHANTOM_SIGNAL", "PENDING", "DRILL")  # The live side closed these trades.


def rounded(value):
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list):
        return [rounded(v) for v in value]
    return round(value, 6) + 0.0 if isinstance(value, float) else value


def audit(db, *, bars=None, days="all", through=None, legacy=(), calendar_path=None, trading_mode=None):
    """The complete document. Bars or a model that cannot be read leave live measurements only."""
    evidence = Evidence(db, legacy)
    through = through or datetime.now(schema.CT).date()
    start = None if days == "all" else through - timedelta(days=int(days) - 1)
    macro_lookup = macro_calendar.load_lookup(
        store.state_dir() / "us_macro_calendar.json" if calendar_path is None else calendar_path
    )
    keys = sorted(
        (
            (day, firm, alias, bot)
            for (day, alias, bot), firm in evidence.sessions.items()
            if (start is None or day >= start.isoformat()) and day <= through.isoformat()
        ),
        key=lambda k: tuple(v or "" for v in k),
    )
    by_who = defaultdict(list)
    firm_by_who = {}
    for (day, alias, bot), firm in evidence.sessions.items():
        who = (alias, bot)
        by_who[who].append(day)
        if firm and who not in firm_by_who:
            firm_by_who[who] = firm
    has_idle_span = any(
        bot in PRESETS
        and min(obs_days) < max(obs_days)
        and min(obs_days) < through.isoformat()
        and (start is None or max(obs_days) > start.isoformat())
        for (_, bot), obs_days in by_who.items()
    )
    twin, coverage, problem = None, None, None
    if (keys or has_idle_span) and bars and Path(bars).is_file():
        try:
            import pandas as pd

            frame = pd.read_parquet(bars, columns=["time", "open", "high", "low", "close", "volume"])
            twin = Twin(frame)
            coverage = {
                "from": twin.days[0].isoformat(),
                "through": frame["time"].max().isoformat(timespec="minutes"),
                "last_complete_session": twin.last_complete_session,
            }
        except Exception:
            twin, problem = None, "MODEL_UNAVAILABLE"
    sessions = []
    for day, firm, alias, bot in keys:
        result = audit_session(evidence, twin, day, firm, alias, bot, macro_lookup=macro_lookup)
        if slots := evidence.unreconciled.get((day, alias, bot)):
            result["unreconciled_slots"] = sorted(slots)
        sessions.append(result)
    if twin is not None and not problem:
        for who, obs_days in sorted(by_who.items(), key=lambda kv: tuple(v or "" for v in kv[0])):
            alias, bot = who
            if bot not in PRESETS:
                continue
            first_day, last_day = min(obs_days), max(obs_days)
            if first_day >= last_day:
                continue
            firm = firm_by_who.get(who)
            for d in twin.days:
                d_iso = d.isoformat()
                if not (first_day < d_iso < last_day):
                    continue
                if start is not None and d_iso < start.isoformat():
                    continue
                if d_iso > through.isoformat():
                    continue
                if (d_iso, *who) in evidence.sessions or d_iso in evidence.evidence_days[who]:
                    continue
                if twin.coverage(d, [], []) != "COMPLETE":
                    continue
                idle_sess = audit_session(evidence, twin, d_iso, firm, alias, bot, idle=True)
                if idle_sess is not None:
                    sessions.append(idle_sess)
        sessions.sort(key=lambda s: (s["tradingDate"], s["firm"] or "", s["alias"] or "", s["bot"] or ""))
    if problem:
        for s in sessions:
            s["bar_status"] = problem
    unavailable = []
    for mode in schema.TRADING_MODES:
        try:
            deployment = _deployment(mode)
            if deployment and deployment.candidate:
                _candidate_entries(twin, sessions, deployment)
        except Exception:
            # A missing or invalid candidate cannot interrupt monitoring or authorize publication.
            unavailable.append(mode)
    return schema.sanitize_obj(
        rounded(
            {
                "schema": DOCUMENT,
                "unavailable_candidates": unavailable,
                "generatedUtc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "scope": {
                    "from": start and start.isoformat(),
                    "through": through.isoformat(),
                    **({"trading_mode": trading_mode} if trading_mode is not None else {}),
                },
                "bars": coverage,
                "problem": problem,
                "incomplete_trades": evidence.incomplete,
                "unread_logs": evidence.unread,
                "summary": summarize(sessions, trading_mode=trading_mode),
                "sessions": sessions,
            }
        )
    )


# ---------- reading and rendering ----------


def _single_doc_uncovered(scope, start, end):
    """Return uncovered intervals when [start, end] extends outside a single audit document's scope."""
    if start is None and end is None:
        return []
    req_start = start or date.min
    req_end = end or datetime.now(schema.CT).date()
    try:
        src_first = date.min if scope.get("from") is None else date.fromisoformat(scope["from"])
        src_last = date.fromisoformat(scope["through"])
    except (KeyError, TypeError, ValueError):
        return [{"from": start.isoformat() if start else None, "through": req_end.isoformat()}]
    if src_first > src_last or src_last < req_start or src_first > req_end:
        return [{"from": start.isoformat() if start else None, "through": req_end.isoformat()}]
    gaps = []
    if src_first > req_start:
        gaps.append(
            {"from": None if req_start == date.min else req_start.isoformat(), "through": (src_first - timedelta(days=1)).isoformat()}
        )
    if src_last < req_end:
        gaps.append({"from": (src_last + timedelta(days=1)).isoformat(), "through": req_end.isoformat()})
    return gaps


def select(
    doc,
    *,
    start=None,
    end=None,
    firm=None,
    bot=None,
    uncovered_intervals=None,
    effective_through=None,
):
    """The same document for a narrower report, with its totals and coverage metadata recomputed."""
    sessions = [
        s
        for s in doc["sessions"]
        if (start is None or s["tradingDate"] >= start.isoformat())
        and (end is None or s["tradingDate"] <= end.isoformat())
        and firm in (None, s["firm"])
        and bot in (None, s["bot"])
    ]
    orig_scope = doc.get("scope") or {}
    source_from = orig_scope.get("source_from", orig_scope.get("from"))
    source_through = orig_scope.get("source_through", orig_scope.get("through"))
    requested_from = start.isoformat() if start is not None else source_from
    requested_through = end.isoformat() if end is not None else source_through
    gaps = (
        list(uncovered_intervals)
        if uncovered_intervals is not None
        else _single_doc_uncovered(orig_scope, start, end)
    )
    if effective_through is not None:
        eff_through = effective_through
    elif isinstance(source_through, str) and source_through:
        disjoint = (
            (source_from is not None and requested_through is not None and requested_through < source_from)
            or (requested_from is not None and requested_from > source_through)
        )
        if disjoint:
            eff_through = None
        elif requested_through is not None:
            eff_through = min(requested_through, source_through)
        else:
            eff_through = source_through
    else:
        eff_through = None

    summary = summarize(sessions, trading_mode=orig_scope.get("trading_mode"))
    summary["coverage_complete"] = not gaps
    summary["coverage_uncovered"] = gaps
    if gaps and summary["parity_status"] == "OK" and summary["sessions"] == 0:
        summary["parity_status"] = "UNCOVERED"

    new_scope = {
        **orig_scope,
        "through": eff_through if eff_through is not None else source_through,
        "requested_from": requested_from,
        "requested_through": requested_through,
        "effective_through": eff_through,
        "source_from": source_from,
        "source_through": source_through,
        "source_generated_utc": orig_scope.get("source_generated_utc", doc.get("generatedUtc")),
        "coverage_uncovered": gaps,
    }
    return rounded({**doc, "scope": new_scope, "sessions": sessions, "summary": summary})


def load(path):
    """A stored audit, sanitized again. Anything unreadable counts as no audit."""
    try:
        doc = schema.sanitize_obj(schema.strict_json(Path(path).read_text(encoding="utf-8")))
        if doc["schema"] != DOCUMENT:
            return None
        section(select(doc))
        return doc
    except Exception:
        return None


def show(value, style="{:,.2f}"):
    return "—" if value is None else style.format(value)


def money(value):
    return "—" if value is None else f"{'-' if value < 0 else '+'}${abs(value):,.2f}"


def verdict(session, row):
    waiting = {
        "PENDING_BAR_FLUSH": "waiting for bars",
        "INSUFFICIENT_HISTORY": "too little bar history",
        "MODEL_UNAVAILABLE": "model unavailable",
        "UNSUPPORTED_BOT": "no model for this bot",
    }
    names = {
        "PENDING": waiting.get(session["bar_status"]),
        "PENDING_LIVE_LOG": "waiting for live log",
        "MISSED_BLOCKED": f"missed, {row.get('reason')}",
        "MISSED_UNEXPLAINED": "**MISSED**",
        "PHANTOM_SIGNAL": "**PHANTOM**",
        "DRILL": "drill",
    }
    if row["status"] != "MATCHED":
        return names[row["status"]]
    text = ", ".join(f"**{f.removesuffix('_MISMATCH')}**" for f in row["flags"]) or "OK"
    return text + (", path" if row["pathDivergence"] else "")


def section(doc):
    """Markdown lines shared by the daily report and --markdown."""
    s, bars = doc["summary"], doc["bars"] or {}
    scope = doc.get("scope") or {}
    n, tail = s["counts"], s["trailing_30"]
    ticks = "{:+.2f}"
    waiting = n["PENDING"] + n["PENDING_LIVE_LOG"]
    booked, settled = s["booked_trades"], s["settlement_confirmed_trades"]
    unsettled = s["unsettled_trades"]
    eff_through = scope["effective_through"] if "effective_through" in scope else scope.get("through")
    req_through = scope.get("requested_through")
    src_through = scope.get("source_through")
    cov_note = []
    if req_through and req_through != eff_through:
        cov_note.append(f"requested through {req_through}")
    if src_through and src_through != eff_through and src_through != req_through:
        cov_note.append(f"source through {src_through}")
    cov_suffix = f" ({'; '.join(cov_note)})" if cov_note else ""
    lines = [
        f"**Parity {s['parity_status']}** · {s['audited_sessions']} of {s['sessions']} sessions audited through {eff_through or '—'}{cov_suffix} · bars through {bars.get('through') or '—'}",
        "",
        *(
            [
                "- Incomplete historical audit coverage · uncovered intervals: "
                + ", ".join(f"{g.get('from') or 'start'}..{g['through']}" for g in scope["coverage_uncovered"])
            ]
            if scope.get("coverage_uncovered")
            else []
        ),
        f"- Matched {n['MATCHED']} · missed {n['MISSED_BLOCKED']} for a known reason, {n['MISSED_UNEXPLAINED']} unexplained · phantom {n['PHANTOM_SIGNAL']} · waiting for evidence {waiting}",
        f"- Booked trades {booked} · durable settlement confirmed {settled} · unsettled {unsettled} · unproven {booked - settled - unsettled}",
        *gate_d_lines(s["gate_d"], "window"),
        f"- VORB entry **{s['vorb_entry_regime']}** · mean {show(s['mean_vorb_entry_ticks'], ticks)} ticks (normal {ARCHIVE_NORMAL_TICKS['vorb_entry']:+.1f}) on {s['vorb_entry_measured']} measured of {s['vorb_fills']} fills · last 30 fills {tail['vorb_entry_regime']}",
        f"- VORB 09:00 entry **{s['vorb_0900_entry_regime']}** · mean {show(s['mean_vorb_0900_entry_ticks'], ticks)} ticks (normal {ARCHIVE_NORMAL_TICKS['vorb_0900_entry']:+.1f}) on {s['vorb_0900_entry_measured']} measured · last 30 fills {tail['vorb_0900_entry_regime']}",
        f"- VORB later entry **{s['vorb_later_entry_regime']}** · mean {show(s['mean_vorb_later_entry_ticks'], ticks)} ticks (normal {ARCHIVE_NORMAL_TICKS['vorb_later_entry']:+.1f}) on {s['vorb_later_entry_measured']} measured · last 30 fills {tail['vorb_later_entry_regime']}",
        f"- VBreak2 entry **{s['vbreak2_entry_regime']}** · mean {show(s['mean_vbreak2_entry_ticks'], ticks)} ticks (normal {ARCHIVE_NORMAL_TICKS['vbreak2_entry']:+.1f}) on {s['vbreak2_entry_measured']} measured of {s['vbreak2_fills']} fills · last 30 fills {tail['vbreak2_entry_regime']}",
        f"- Round trip **{s['overall_slip_regime']}** · mean {show(s['mean_total_ticks'], ticks)} ticks (normal {ARCHIVE_NORMAL_TICKS['overall_rt']:+.1f}) on {s['total_slip_measured']} complete of {s['fills']} fills · entry against next open {show(s['mean_entry_ticks'], ticks)} · exit against expected {show(s['mean_exit_ticks'], ticks)} · last 30 fills {tail['overall_slip_regime']}",
        f"- Live less model {money(s['total_model_drift_usd'])} · fees {money(s['fee_drift_usd'])} · entry slippage {money(s['entry_slip_usd'] and -s['entry_slip_usd'])} · exit slippage {money(s['exit_slip_usd'] and -s['exit_slip_usd'])} · path {money(s['path_residual_usd'])}",
    ]
    if s.get("blocked_checked") or s.get("blocked_shortened_skipped"):
        lines.append(
            f"- Blocked signals (informational) · {s['blocked_checked']} checked · {s['blocked_in_model']} in model "
            f"· {s['blocked_not_in_model']} absent from model · price differences {s['blocked_price_differs']} "
            f"(max {show(s['blocked_max_price_diff_ticks'])} ticks) "
            f"· {s['blocked_shortened_skipped']} skipped for expected shortened-session differences"
        )
    macro_notes = []
    seen_macro = set()
    for x in doc["sessions"]:
        if x.get("idle"):
            continue
        for t in x["trades"]:
            if t.get("status") == "MATCHED" and t.get("macroReleases0900"):
                key = (x["tradingDate"], tuple(t["macroReleases0900"]))
                if key not in seen_macro:
                    seen_macro.add(key)
                    macro_notes.append(f"{x['tradingDate']} ({', '.join(t['macroReleases0900'])})")
    if macro_notes:
        lines.append(
            f"- Scheduled 09:00 CT US releases on matched VORB days (descriptive, not causal): {'; '.join(macro_notes)}"
        )
    if s.get("idle_sessions"):
        non_short = [x for x in doc["sessions"] if x.get("idle") and not x.get("short_day")]
        idle_dates = ", ".join(sorted({x["tradingDate"] for x in non_short}))
        reasons = sorted({t.get("reason") for x in non_short for t in x["trades"] if t.get("reason")})
        reason_text = f" · {', '.join(reasons)}" if reasons else ""
        lines.append(
            f"- Sessions without the bot {s['idle_sessions']} ({idle_dates}) · independent model trades {s['idle_model_trades']}{reason_text}"
        )
    if s.get("short_idle_sessions"):
        short_dates = ", ".join(sorted({x["tradingDate"] for x in doc["sessions"] if x.get("idle") and x.get("short_day")}))
        lines.append(f"- Short days off by rule {s['short_idle_sessions']} ({short_dates})")
    if s.get("model_path_comparable_sessions"):
        cond_note = (
            f" ({s['model_path_conditional_sessions']} conditional on fallback MaxMicros)"
            if s.get("model_path_conditional_sessions")
            else ""
        )
        excl_note = (
            f" · {s['model_path_excluded_sessions']} shortened/incomplete excluded"
            if s.get("model_path_excluded_sessions")
            else ""
        )
        lines.append(
            f"- Sequential model path ({s['model_path_comparable_sessions']} comparable sessions{cond_note}{excl_note}): "
            f"live {money(s.get('total_live_session_net_usd'))} vs model path {money(s.get('total_model_path_net_usd'))} "
            f"(live less model path {money(s.get('total_live_minus_model_path_usd'))}). "
            "Missed trades caused by a HOLD are excluded from execution drift and are not execution outperformance."
        )
    if s["flags"]:
        lines.append(f"- Flags {', '.join(s['flags'])}")
    if doc["incomplete_trades"] or doc["unread_logs"]:
        lines.append(
            f"- Left out {doc['incomplete_trades']} live trades without prices and {doc['unread_logs']} unreadable logs"
        )
    if doc["problem"]:
        lines.append("- The bar file or the model could not be read. Rows show live measurements only.")
    for x in doc["sessions"]:
        if x["yardstickMatch"] is False:
            lines.append(
                f"- {x['tradingDate']} {x['alias']} yardstick live {show(x['liveYardstick'])}, model {show(x['twinYardstick'])}"
            )
        if x.get("unsettled_trades"):
            lines.append(
                f"- {x['tradingDate']} {x['alias']} unsettled {x['unsettled_trades']}, a HOLD followed and no line cleared the recovery marker"
            )
    rows = [(x, t) for x in doc["sessions"] if not x.get("idle") for t in x["trades"]]
    older = max(0, len(rows) - TABLE_ROWS)
    if rows:
        lines += [
            "",
            "Live / model. SlipT is ticks, positive when adverse."
            + f" The JSON holds {older} older rows." * bool(older),
            "",
            "| Date | Alias | Slot | Side | Qty (L/M) | Entry (Live / TwinOpen / SlipT) | Exit (Live / Twin / SlipT / Reason) | Fee (L/M) | Net (L/M) | Drift$ | Parity |",
            "|---|---|---|---|---:|---:|---:|---:|---:|---:|---|",
        ]
    for x, t in rows[older:]:
        g = t.get
        slip = g("entryVsNextOpenTicks", g("entrySlipTicks"))
        leave = g("exitVsExpectedTicks", g("exitSlipTicks"))
        reasons = (
            "/".join(dict.fromkeys(r for r in (g("liveExitReason"), g("twinExitReason")) if r)) or "—"
        )
        lines.append(
            f"| {x['tradingDate']} | {x['alias']} | {t['slot']} | {t['side']} | {g('liveQty') or '—'} / {g('twinQty') or '—'} "
            f"| {show(g('liveAvgEntry'))} / {show(g('twinEntryOpen'))} / {show(slip, ticks)} "
            f"| {show(g('liveAvgExit'))} / {show(g('twinExitPrice'))} / {show(leave, ticks)} / {reasons} "
            f"| {show(g('liveActualFeeUSD'))} / {show(g('twinModeledFeeUSD'))} "
            f"| {show(g('liveNetActualUSD'))} / {show(g('twinNetModeledUSD'))} "
            f"| {money(g('totalModelDriftUSD', g('netVsOwnModelUSD')))} | {verdict(x, t)} |"
        )
    return lines


PHYSICS_SCHEMA = "execution_physics.v1"
DEPLOYMENT_SCHEMA = "execution_physics.v2"
LAST_PRE_V48_DATE = "2026-12-22"
PUBLIC_BATCH_SIZE = 30
_BOOKED_STATUSES = ("MATCHED", "PHANTOM_SIGNAL", "PENDING", "DRILL")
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
_DEPLOYMENT_TOP_KEYS = (_PHYSICS_TOP_KEYS - {
    "generated_utc", "source_sha256", "total_booked_trades", "pre_v48_trades", "unverified_trades"
}) | {"deployment_mode", "deployment_id", "verified_rt_fee_n"}
_STAT_KEYS = frozenset(("n", "mean", "p50", "p95"))
_FORBIDDEN_PHYSICS_KEYS = frozenset(
    (
        "pnl", "profit", "net_usd", "net_actual", "net_modeled", "win_rate", "win_pct", "wins", "losses",
        "liveNetActualUSD", "liveNetModeledUSD", "twinNetModeledUSD", "totalModelDriftUSD",
        "liveAvgEntry", "liveAvgExit", "liveExpectedExit", "signalBarClose", "twinEntryOpen",
        "twinExitPrice", "equity", "room", "floor", "balance", "cash", "side", "direction",
        "stop", "target", "timed", "stoploss", "stop_loss", "profittarget", "profit_target",
        "fpx", "exitreason", "exit_reason", "liveexitreason", "twinexitreason", "timedexit", "sessionclose",
    )
)


def _physics_percentile(ordered, q):
    if len(ordered) == 1:
        return float(ordered[0])
    pos = (len(ordered) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    return float(ordered[lo] + (ordered[hi] - ordered[lo]) * (pos - lo))


def _physics_slip_stats(values):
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
    """Validate legacy inspection and deployment publication against separate closed schemas."""
    deployed = isinstance(doc, dict) and doc.get("schema_version") == DEPLOYMENT_SCHEMA
    if not isinstance(doc, dict) or set(doc) != (_DEPLOYMENT_TOP_KEYS if deployed else _PHYSICS_TOP_KEYS):
        raise ValueError("Invalid execution physics top-level keys")
    _assert_outcome_blind(doc)
    if not deployed and doc["schema_version"] != PHYSICS_SCHEMA:
        raise ValueError(f"Expected {PHYSICS_SCHEMA}, got {doc['schema_version']!r}")
    if doc["status"] not in ("CALIBRATED", "UNCALIBRATED"):
        raise ValueError("Invalid calibration status")
    if deployed:
        batch_size = PUBLIC_BATCH_SIZE
        if (
            doc["deployment_mode"] not in schema.TRADING_MODES
            or not isinstance(doc["deployment_id"], str)
            or not re.fullmatch("[0-9a-f]{64}", doc["deployment_id"])
            or (doc["min_required"], doc["min_slot_required"], doc["min_bucket_required"]) != (30, 10, 10)
        ):
            raise ValueError("Invalid deployment binding or thresholds")
    counters = ("verified_rt_fee_n",) if deployed else ("total_booked_trades", "pre_v48_trades", "unverified_trades")
    for k in ("v48_distinct_trades", "min_required", "min_slot_required", "min_bucket_required", *counters):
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
    if deployed and set(slots) != set(_ALLOWED_SLOTS):
        raise ValueError("Missing deployment slot")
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
    if not deployed and sum(sv["distinct_signals"] for sv in slots.values()) != n_pub:
        raise ValueError("slot_strata distinct_signals sum disagrees with v48_distinct_trades")
    # Verify single-snapshot complementary suppression invariant on slot_strata & size_strata.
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
        if deployed:
            lo, hi = map(int, bk.split("-"))
            if not lo * bv["distinct_signals"] <= bv["total_contracts"] <= hi * bv["distinct_signals"]:
                raise ValueError("Inconsistent contract count")
    if deployed:
        for groups in (slots, sizes):
            counts = [g["distinct_signals"] for g in groups.values()]
            residual = n_pub - sum(counts)
            if residual < 0 or any(0 < n < 10 for n in (*counts, residual)):
                raise ValueError("Insufficient or revealing activity count")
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
    if deployed:
        n = doc["verified_rt_fee_n"]
        if n > n_pub or 0 < n < 10 or (n == 0) != (fee is None):
            raise ValueError("Invalid fee contributor count")
    lat = doc["latency_ms"]
    if not isinstance(lat, dict) or not set(lat.keys()) <= {"entry_dispatch", "fill_latency"}:
        raise ValueError("Invalid latency_ms kinds")
    if "entry_dispatch" in lat:
        ed = lat["entry_dispatch"]
        if not isinstance(ed, dict) or not set(ed.keys()) <= set(_ENTRY_DISPATCH_STAGES) or (deployed and not ed):
            raise ValueError("Invalid latency_ms.entry_dispatch stages")
        for st, sv in ed.items():
            _validate_stat_dict(sv, f"latency_ms.entry_dispatch.{st}")
            if sv["n"] > n_pub or (deployed and sv["n"] < 10):
                raise ValueError(f"Invalid dispatch sample count for {st}")
    if "fill_latency" in lat:
        fl = lat["fill_latency"]
        if not isinstance(fl, dict) or set(fl.keys()) != {"submit_to_fill", "bar_close_to_fill"}:
            raise ValueError("Invalid latency_ms.fill_latency keys")
        for fk in ("submit_to_fill", "bar_close_to_fill"):
            _validate_stat_dict(fl[fk], f"latency_ms.fill_latency.{fk}")
        if fl["submit_to_fill"]["n"] != fl["bar_close_to_fill"]["n"] or fl["submit_to_fill"]["n"] > n_pub:
            raise ValueError("Inconsistent fill_latency sample counts")
        if deployed and fl["submit_to_fill"]["n"] < 10:
            raise ValueError("Insufficient fill latency samples")
    if deployed:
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
            return minute_of(schema.parse_log_ts(live_entry_time), date.fromisoformat(day_str))
        except ValueError:
            pass
    return 0


def _complementary_releasable(counts_by_key, total_contributors, min_slice):
    """Single-snapshot complementary suppression on actual finite contributor counts."""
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
    empty = _physics_slip_stats([])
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


_GATE_D_ROW_STATUSES = ("MATCHED", "PENDING", "PHANTOM_SIGNAL", "PENDING_LIVE_LOG")
_VALID_TRADING_MODES = frozenset(schema.TRADING_MODES)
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


_SOURCE_FIELDS = ("firm", "alias", "bot", "build")


class Deployment(NamedTuple):
    mode: str
    digest: str
    frozen: datetime
    start: datetime
    sources: frozenset[tuple[str, ...]]
    max_units_per_slot: int
    candidate: dict | None

    def matches(self, session, trade):
        if (
            trade.get("deploymentId") != [self.digest[:32], self.digest[32:]]
            or trade.get("tradingMode") != self.mode
            or (session.get("firm"), session.get("alias"), session.get("bot"), trade.get("build")) not in self.sources
            or type(trade.get("liveQty")) is not int
            or type(trade.get("liveQtyRequested")) is not int
            or not 1 <= trade["liveQty"] <= trade["liveQtyRequested"] <= self.max_units_per_slot
            or not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", trade.get("signalBar") or "")
            or not trade.get("liveEntryTime")
        ):
            return False
        day = session["tradingDate"]
        signal = moment_of(date.fromisoformat(day), _session_minute_of_signal(day, trade["signalBar"], None))
        entry = datetime.fromisoformat(schema.timestamp(trade["liveEntryTime"]))
        latency = trade.get("submitToFillMs")
        if type(latency) in (int, float) and latency >= 0:
            submit = entry - timedelta(milliseconds=latency)
            bound = trade.get("clockOffsetBoundMs")
            tolerance = timedelta(milliseconds=max(0, bound) if type(bound) in (int, float) else 0)
            latest = submit + tolerance
            if latest < signal or latest < self.start or latest <= self.frozen:
                return False
        if self.candidate:
            expected = trade.get("candidateEntry")
            if not expected or (
                session["bot"], trade["slot"], trade["side"], minute_of(entry, date.fromisoformat(day)),
                trade["liveQtyRequested"], trade.get("liveStopTicks"), trade.get("liveTargetTicks")
            ) != (
                expected["bot"], expected["slot"], expected["side"], expected["fill"],
                expected["qty"], expected["stop"], expected["target"]
            ):
                return False
        elif any(trade.get(field) is not True for field in MISMATCHES):
            return False
        return min(signal, entry) >= self.start and min(signal, entry) > self.frozen


def _utc(value):
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|\+00:00)", value
    ):
        raise ValueError("UTC timestamp required")
    return datetime.fromisoformat(value)


def _deployment(mode):
    directory = os.environ.get("ATS_DEPLOYMENT_DIR")
    if mode not in _VALID_TRADING_MODES or not directory:
        return None
    path = Path(directory) / f"deployment_{mode}.json"
    if not path.is_file():
        return None
    raw = path.read_bytes()
    d = schema.strict_json(raw.decode("utf-8"))
    store.canonical(d)  # Reject floating point overflow even inside the locked parameters.
    incumbent = isinstance(d, dict) and d.get("mode") == "incumbent"
    binding = set() if incumbent else {"pack_id", "strategy_sha256", "eval_mode"}
    if (
        not isinstance(d, dict)
        or set(d) != binding | {"candidate_commit", "registration_sha256", "locked_params", "execution_config", "mode",
                      "deployment_mode", "calibration_start_utc", "frozen_utc", "sources", "max_units_per_slot"}
        or d["deployment_mode"] != mode
        or not re.fullmatch("[0-9a-f]{40}", d["candidate_commit"])
        or not re.fullmatch("[0-9a-f]{64}", d["registration_sha256"])
        or not isinstance(d["locked_params"], dict)
        or not isinstance(d["execution_config"], dict) or not d["execution_config"]
        or type(d["max_units_per_slot"]) is not int or not 1 <= d["max_units_per_slot"] <= 40
        or not isinstance(d["sources"], list) or not d["sources"]
    ):
        raise ValueError("Invalid deployment receipt")
    if incumbent:
        settings = dict(modify_native_events=False, max_fills_per_day=0, fill_sleeves=[])
        if d["locked_params"] or d["execution_config"] != settings:
            raise ValueError("Incumbent receipt cannot override strategy settings")
    elif (not re.fullmatch(r"[A-Za-z0-9_-]+", d["pack_id"])
          or not re.fullmatch("[0-9a-f]{64}", d["strategy_sha256"])
          or d["mode"] not in ("standalone", "composite")
          or d["eval_mode"] not in ("same", "incumbent_v48", "challenger_eval_only")):
        raise ValueError("Invalid candidate binding")
    start, frozen = _utc(d["calibration_start_utc"]), _utc(d["frozen_utc"])
    if start < frozen:
        raise ValueError("Calibration predates freeze")
    sources = set()
    for source in d["sources"]:
        if (
            not isinstance(source, dict) or set(source) != set(_SOURCE_FIELDS)
            or any(not value or value == schema.MASK or schema.label(value) != value for value in source.values())
            or not is_calibrated_build(source["bot"], source["build"])
        ):
            raise ValueError("Invalid deployment source")
        sources.add(tuple(source[key] for key in _SOURCE_FIELDS))
    if len(sources) != len(d["sources"]):
        raise ValueError("Duplicate deployment source")
    return Deployment(mode, hashlib.sha256(raw).hexdigest(), frozen, start, frozenset(sources),
                      d["max_units_per_slot"], None if incumbent else d)


def deployment_for_trade(row):
    """Bind once at insertion. An unavailable receipt never interrupts private monitoring."""
    try:
        deployment = _deployment(row.get("tradingMode"))
    except (OSError, TypeError, ValueError):
        return None
    if deployment and tuple(row.get(key) for key in _SOURCE_FIELDS) in deployment.sources:
        return deployment.digest
    return None


def _candidate_entries(twin, sessions, deployment):
    """Reconstruct entry orders on the private host. Strategy callbacks receive only the bar grid."""
    import numpy as np

    root = Path(os.environ["ATS_RESEARCH_HARNESS_DIR"]).resolve(strict=True)
    sys.path.insert(0, str(root / "src"))
    try:
        from harness import data, fleet_sim, lucid_bridge, private_exam, studies
    finally:
        sys.path.pop(0)
    receipt = deployment.candidate
    pack = root / "packs" / receipt["pack_id"]
    studies._deployment_checkout(pack, receipt["candidate_commit"])
    manifest = private_exam.verify_registration_manifest(pack)
    admission = schema.strict_json((pack / "DEV_ADMISSION_RECEIPT.json").read_text())
    if (hashlib.sha256((pack / "REGISTRATION.sha256").read_bytes()).hexdigest() != receipt["registration_sha256"]
            or manifest["strategy.py"] != receipt["strategy_sha256"]
            or admission["pack"] != pack.name or admission["code_version"] != studies.code_version(harness_only=True)):
        raise ValueError("Candidate registration mismatch")
    mod = private_exam.load_strategy_bytes(pack, receipt["strategy_sha256"])
    strategy = mod.generate_events
    if (mod.MODE != receipt["mode"] or mod.EVAL_MODE != receipt["eval_mode"]
            or not any(store.canonical(p) == store.canonical(receipt["locked_params"]) for p in mod.PARAM_GRID.values())
            or store.canonical(lucid_bridge.execution_config(strategy)) != store.canonical(receipt["execution_config"])):
        raise ValueError("Candidate settings mismatch")

    ends = np.array([last if last in EARLY_CLOSE else CLOSE for last in twin.last])
    grid = data.BarGrid(**twin.data, dates=[d.isoformat() for d in twin.days], session_end=ends,
                        is_shortened=ends < CLOSE, dataset_id="deployment")
    yard = lucid_bridge.compute_yardstick(grid)
    stock = lucid_bridge.build_phase1_tape(grid, yard, None, mode="incumbent")
    challenger, _ = lucid_bridge.build_challenger_tape(
        grid, yard, strategy, receipt["locked_params"], mode=mod.MODE, instrument=lucid_bridge.load_instrument("MNQ")
    )
    # Zero slippage exposes the next open. Size and brackets come from the same pre-fill logic as validation.
    _, _, funded, evaluation, policy = lucid_bridge.price_roles(
        grid, yard, stock, challenger,
        dict(slip_ticks=0, tier_ticks=[0] * 4, rt_fee=1., max_units_per_slot=deployment.max_units_per_slot),
        lucid_bridge.lucid_phase1_policy(), eval_mode=mod.EVAL_MODE, strategy_fn=strategy, warmup_end_date=grid.dates[0],
    )
    matches = []
    for session in sessions:
        bot = session["bot"]
        if not session["twin_audited"] or bot not in ("FastEval50K", "FastFunded50K"):
            continue
        day = date.fromisoformat(session["tradingDate"])
        d, is_eval = twin.index[day], bot == "FastEval50K"
        tape = evaluation if is_eval else funded.funded
        start = session["start"]
        x, floor = start["confirmedProfit"], start["floorRel"]
        if x - floor < (COMMON["AbandonBelowRoom"] if is_eval else STUCK_ROOM):
            continue
        state = fleet_sim._NEW._replace(cash=x, floor=floor)
        book = fleet_sim._Book(x, x, 0., 0., -1, 0, 0)
        trades = sorted((t for t in session["trades"] if t["status"] in BOOKED and t["slot"] != "Drill"),
                        key=lambda t: t.get("liveEntryTime") or t.get("liveExitTime") or "")
        k = tape.eo[d]
        for trade in trades:
            if (not trade.get("liveEntryTime")
                    or trade.get("deploymentId") != [deployment.digest[:32], deployment.digest[32:]]):
                break
            fill = minute_of(datetime.fromisoformat(trade["liveEntryTime"]), day)
            while k < tape.eo[d + 1] and tape.fills[k, 0] < fill:
                k += 1
            order = fleet_sim._next_order(tape, d, k, yard[d], book, state, is_eval, policy)
            if not order.n or tape.fills[order.k, 0] != fill:
                break
            minute, generic, code = order.signal
            slot = f"GEN_{code}" if generic else SLOT[code]
            side = int(tape.E[order.k, 3])
            expected = dict(bot=bot, slot=slot, side=SIDE[side], signalBar=clock(minute), fill=fill,
                            qty=order.n, stop=order.st, target=order.tg,
                            entryVsNextOpenTicks=side * (trade["liveAvgEntry"] - tape.fills[order.k, 1]) / TICK)
            exit_price = trade.get("liveExpectedExit")
            exit_time = trade.get("liveExitTime")
            if trade.get("liveExitReason") == "FPX" and exit_time:
                # The incumbent can have a different timed exit, and the wire can echo the fill.
                row = tape.E[order.k]
                be, trail = (int(row[7]), int(row[8])) if generic and len(row) >= 10 else (0, 0)
                bar, price, why, _ = fleet_sim._walk_event(
                    tape, d, order.k, code, side, order.st, order.tg, order.nt, be, trail, order.changed
                )
                if REASON[why] == "FPX" and agree(minute_of(datetime.fromisoformat(exit_time), day), bar, 1):
                    exit_price = price
            if exit_price is not None:
                expected["exitVsExpectedTicks"] = side * (exit_price - trade["liveAvgExit"]) / TICK
            matches.append((trade, expected))
            k = order.k + 1
            net, actual = trade.get("liveNetModeledUSD"), trade.get("liveNetActualUSD")
            if net is None or not exit_time:
                break
            cash = book.cash + (net if actual is None else actual)
            busy = minute_of(datetime.fromisoformat(exit_time), day)
            book = fleet_sim._Book(cash, book.model + net, cash - x, book.modeled_day + net, busy,
                                   book.filled + int(order.scoped), int(cash <= floor or is_eval and cash >= FIRM_PASS))
    for trade, expected in matches:
        trade["candidateEntry"] = expected


def _deployment_progress(sessions, mode):
    try:
        deployment = _deployment(mode)
        status = "active" if deployment else "no receipt"
    except (OSError, TypeError, ValueError):
        deployment, status = None, "invalid receipt"
    signals, excluded = _qualify_gate_d_signals(
        {"sessions": sessions}, trading_mode=mode, deployment=deployment
    )
    qualified = len(signals) if deployment else 0
    return {
        "status": status,
        "qualified": qualified,
        "required": PUBLIC_BATCH_SIZE,
        "published_batch": qualified // PUBLIC_BATCH_SIZE * PUBLIC_BATCH_SIZE,
        "excluded_rows": excluded,
    }


def gate_d_lines(by_mode, period):
    for mode, progress in by_mode.items():
        ex = progress["excluded_rows"]
        yield (
            f"- Gate D {period} · {mode} · {progress['qualified']}/{progress['required']} distinct settled signals "
            f"({progress['status']} · completed batch {progress['published_batch']} · excluded rows "
            + ", ".join(f"{name} {value}" for name, value in ex.items()) + ")"
        )


def _qualify_gate_d_signals(doc, *, trading_mode=None, deployment=None):
    """Share one distinct-signal definition between private progress and both physics versions."""
    req_mode = None
    if trading_mode is not None:
        req_mode = _normalize_trading_mode(trading_mode)
        if req_mode not in _VALID_TRADING_MODES:
            raise ValueError(f"trading_mode must be one of {sorted(_VALID_TRADING_MODES)}, got {trading_mode!r}")
    grouped = defaultdict(list)
    seen_modes = set()
    excluded = {
        "before_v48": 0,
        "uncalibrated_build": 0,
        "pending": 0,
        "not_settled": 0,
    }
    if req_mode is not None:
        excluded["wrong_trading_mode"] = 0
        excluded["unclassified_trading_mode"] = 0
    if deployment is not None:
        if req_mode != deployment.mode:
            raise ValueError("Mismatched deployment mode")
        excluded.update(outside_deployment=0, incomplete_group=0, unsupported_size=0)
        accounts = {source[:3] for source in deployment.sources}
    for session in doc.get("sessions", []):
        if session.get("idle"):
            continue
        day_str = session.get("tradingDate", "")
        account = (session.get("firm"), session.get("alias"), session.get("bot"))
        if deployment and account in accounts:
            for slot in session.get("unreconciled_slots", ()):
                grouped.setdefault((req_mode, day_str, slot, None), [])
        sess_raw_mode = session.get("tradingMode") if "tradingMode" in session else session.get("trading_mode")
        sess_norm_mode = _normalize_trading_mode(sess_raw_mode)
        if day_str > LAST_PRE_V48_DATE and sess_norm_mode is not None:
            seen_modes.add(sess_norm_mode)
        for tr in session.get("trades", []):
            slot = tr.get("slot")
            if slot not in _ALLOWED_SLOTS and not (
                deployment and deployment.candidate and schema.GENERIC_SLOT.fullmatch(slot or "")
            ):
                continue
            if tr.get("status") not in _GATE_D_ROW_STATUSES:
                # A dropped completion can leave only the model's unexplained miss for a sibling fill.
                if not deployment or not (
                    tr.get("status") == "MISSED_UNEXPLAINED" or tr.get("source") == "live_log"
                    or tr.get("liveQty") or tr.get("liveEntryTime")
                ):
                    continue
            elif deployment and deployment.candidate and tr.get("candidateEntry"):
                expected = tr["candidateEntry"]
                tr = dict(tr, status="MATCHED", signalBar=expected["signalBar"],
                          entryVsNextOpenTicks=expected["entryVsNextOpenTicks"],
                          exitVsExpectedTicks=expected.get("exitVsExpectedTicks"))
            if day_str <= LAST_PRE_V48_DATE:
                excluded["before_v48"] += 1
                continue
            tr_raw_mode = (
                tr.get("tradingMode")
                if "tradingMode" in tr
                else (tr.get("trading_mode") if "trading_mode" in tr else sess_raw_mode)
            )
            row_mode = _normalize_trading_mode(tr_raw_mode)
            seen_modes.add(row_mode)
            # Missing provenance on a deployment account can block a group but can never qualify.
            group_mode = req_mode if deployment and row_mode is None and account in accounts else row_mode
            sig_ref = tr.get("signalBar") or (None if deployment else tr.get("liveEntryTime"))
            grouped[group_mode, day_str, slot, sig_ref].append((session, tr, row_mode))
    if req_mode is None and len(seen_modes) > 1:
        raise ValueError(
            "Cannot pool mixed deployment tradingMode rows into one execution_physics.v1 snapshot; "
            "pass explicit trading_mode"
        )

    qualified = []
    for (mode, day_str, slot, sig_ref), siblings in grouped.items():
        trades = []
        for session, tr, row_mode in siblings:
            status = tr.get("status")
            if status == "PENDING_LIVE_LOG":
                excluded["pending"] += 1
                continue
            if not is_calibrated_build(tr.get("bot", session.get("bot")), tr.get("build", session.get("build"))):
                excluded["uncalibrated_build"] += 1
                continue
            if status != "MATCHED":
                excluded["pending"] += 1
                continue
            if tr.get("settlement") != "CONFIRMED":
                excluded["not_settled"] += 1
                continue
            if req_mode is not None:
                if row_mode is None:
                    excluded["unclassified_trading_mode"] += 1
                    continue
                if row_mode != req_mode:
                    excluded["wrong_trading_mode"] += 1
                    continue
            if deployment is not None and not deployment.matches(session, tr):
                excluded["outside_deployment"] += 1
                continue
            trades.append(tr)
        if not trades:
            continue
        if deployment:
            # An order without a proven signal bar leaves every same-slot group that day unresolved.
            if len(trades) != len(siblings) or (mode, day_str, slot, None) in grouped:
                excluded["incomplete_group"] += len(trades)
                continue
            quantity = sum(t["liveQtyRequested"] for t in trades)
            if quantity > 40:
                excluded["unsupported_size"] += len(trades)
                continue
        else:
            quantity = sum(int(t.get("liveQty") or 0) for t in trades)
        sort_key = (
            day_str,
            _session_minute_of_signal(day_str, trades[0].get("signalBar"), trades[0].get("liveEntryTime")),
            slot,
            str(sig_ref or ""),
        )
        qualified.append({"sort": sort_key, "slot": slot, "mode": mode, "trades": trades, "quantity": quantity})
    return sorted(qualified, key=lambda g: g["sort"]), excluded


def build_execution_physics(
    doc,
    *,
    min_required=30,
    min_slot_required=10,
    min_bucket_required=10,
    batch_size=None,
    trading_mode=None,
    deployment=None,
):
    """Build v2 from receipt-bound trades, retaining v1 for historical inspection only."""
    min_req = int(min_required)
    min_slot = int(min_slot_required)
    min_bkt = int(min_bucket_required)
    batch = max(1, int(PUBLIC_BATCH_SIZE if batch_size is None else batch_size))

    if deployment is not None and (batch, min_req, min_slot, min_bkt) != (30, 30, 10, 10):
        raise ValueError("Deployment thresholds are fixed")
    ordered, _ = _qualify_gate_d_signals(doc, trading_mode=trading_mode, deployment=deployment)
    published_n = (len(ordered) // batch) * batch
    if published_n == 0 and deployment is None:
        out = _canonical_empty_physics(
            min_required=min_req, min_slot_required=min_slot, min_bucket_required=min_bkt
        )
        _validate_execution_physics(out, batch_size=batch)
        return out

    selected = ordered[:published_n]
    leg_entry, leg_exit = [], []
    slots = _ALLOWED_SLOTS if deployment else _REQUIRED_SLOTS
    slot_data = {s: {"distinct_signals": 0, "_entry": [], "_exit": []} for s in slots}
    size_data = {b: {"distinct_signals": 0, "total_contracts": 0, "_entry": []} for b in _SIZE_BUCKETS}
    ed_vals = {st: [] for st in _ENTRY_DISPATCH_STAGES}
    fl_sub, fl_bar = [], []
    fee_contracts, fee_usd = 0.0, 0.0
    fee_signals = 0
    safe_digest_rows = []

    for grp in selected:
        slot = grp["slot"]
        trades = grp["trades"]
        # Generic sleeve identities stay private and contribute only to pooled and size statistics.
        empty_slot = {"distinct_signals": 0, "_entry": [], "_exit": []}
        srec = slot_data.get(slot, empty_slot) if deployment else slot_data.setdefault(slot, empty_slot)
        srec["distinct_signals"] += 1

        total_qty = grp["quantity"]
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

        # Signal-linked entry_dispatch monotonic stages (excluding barLag), averaged across siblings.
        sig_ed = {}
        for st in _ENTRY_DISPATCH_STAGES:
            vals = [
                float(t["entryDispatchMs"][st])
                for t in trades
                if isinstance(t.get("entryDispatchMs"), dict)
                and t["entryDispatchMs"].get(st) is not None
                and not isinstance(t["entryDispatchMs"][st], bool)
                and math.isfinite(float(t["entryDispatchMs"][st]))
            ]
            if vals:
                v_mean = float(math.fsum(vals) / len(vals))
                ed_vals[st].append(v_mean)
                sig_ed[st] = v_mean

        # Clock-bounded fill_latency (require proven trigger bar + submission AND bound <= 50.0 ms).
        sub_ok, bar_ok = [], []
        for t in trades:
            bound = t.get("clockOffsetBoundMs")
            lo = t.get("clockOffsetMinMs")
            hi = t.get("clockOffsetMaxMs")
            if bound is None or isinstance(bound, bool) or not math.isfinite(float(bound)):
                continue
            if lo is not None and hi is not None and float(lo) > float(hi):
                continue
            if deployment and (
                not all(type(x) in (int, float) and math.isfinite(x) for x in (lo, hi))
                or max(abs(lo), abs(hi)) != bound
            ):
                continue
            sub_v = t.get("submitToFillMs")
            bar_v = t.get("barCloseToFillMs")
            if (
                0.0 <= float(bound) <= schema.MAX_CLOCK_OFFSET_BOUND_MS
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
            if qty > 0 and type(fee) in (float, int) and math.isfinite(fee) and fee >= 0:
                fee_contracts += qty
                fee_usd += float(fee)
                sig_fee_qty += qty
                sig_fee_usd += float(fee)

        if sig_fee_qty:
            fee_signals += 1
        if deployment:
            continue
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
    if deployment:
        # Suppress activity first, then release statistics only inside retained groups.
        for groups in (slot_data, size_data):
            visible = _complementary_releasable(
                {key: row["distinct_signals"] for key, row in groups.items()}, published_n, 10
            )
            for key, row in groups.items():
                if key not in visible:
                    row.update({field: [] if field.startswith("_") else 0 for field in row})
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

    empty = _physics_slip_stats([])
    slot_strata = {
        k: {
            "distinct_signals": v["distinct_signals"],
            "sufficient": v["distinct_signals"] >= min_slot,
            "entry_slip_ticks": _physics_slip_stats(v["_entry"]) if k in rel_slot_e else dict(empty),
            "exit_slip_ticks": _physics_slip_stats(v["_exit"]) if k in rel_slot_x else dict(empty),
        }
        for k, v in slot_data.items()
    }
    size_strata = {
        k: {
            "distinct_signals": v["distinct_signals"],
            "total_contracts": v["total_contracts"],
            "sufficient": v["distinct_signals"] >= min_bkt,
            "entry_slip_ticks": _physics_slip_stats(v["_entry"]) if k in rel_size_e else dict(empty),
        }
        for k, v in size_data.items()
    }
    latency_ms = {}
    if not deployment or len(fl_sub) >= 10:
        latency_ms["fill_latency"] = {
            "submit_to_fill": _physics_slip_stats(fl_sub),
            "bar_close_to_fill": _physics_slip_stats(fl_bar),
        }
    ed_clean = {st: _physics_slip_stats(vals) for st, vals in ed_vals.items() if len(vals) >= (10 if deployment else 1)}
    if ed_clean:
        latency_ms["entry_dispatch"] = ed_clean

    out = {
        "status": "CALIBRATED" if published_n >= min_req else "UNCALIBRATED",
        "v48_distinct_trades": published_n,
        "min_required": min_req,
        "min_slot_required": min_slot,
        "min_bucket_required": min_bkt,
        "leg_slippage_ticks": {
            "entry": _physics_slip_stats(pub_leg_entry),
            "exit": _physics_slip_stats(pub_leg_exit),
        },
        "slot_strata": slot_strata,
        "size_strata": size_strata,
        "mean_verified_rt_fee_usd": fee_usd / fee_contracts if fee_signals >= (10 if deployment else 1) else None,
        "latency_ms": latency_ms,
    }
    if deployment:
        out.update(
            schema_version=DEPLOYMENT_SCHEMA, deployment_mode=deployment.mode, deployment_id=deployment.digest,
            verified_rt_fee_n=fee_signals if fee_signals >= 10 else 0,
        )
    else:
        out.update(
            schema_version=PHYSICS_SCHEMA,
            generated_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            source_sha256=store.digest(store.canonical(safe_digest_rows)),
            total_booked_trades=published_n, pre_v48_trades=0, unverified_trades=0,
        )
    _validate_execution_physics(out, batch_size=batch)
    return out


def write_execution_physics(
    doc,
    out_path,
    *,
    min_required=PUBLIC_BATCH_SIZE,
    min_slot_required=10,
    min_bucket_required=10,
    trading_mode=None,
):
    """Public validated atomic physics writer enforcing fixed 30-signal cadence and byte preservation."""
    min_req = int(min_required)
    min_slot = int(min_slot_required)
    min_bkt = int(min_bucket_required)
    if min_req < PUBLIC_BATCH_SIZE or min_req % PUBLIC_BATCH_SIZE != 0:
        raise ValueError(f"min_required must be a multiple of {PUBLIC_BATCH_SIZE}, got {min_req}")
    if min_slot < 10 or min_bkt < 10:
        raise ValueError("min_slot_required and min_bucket_required must be >= 10")
    target = Path(out_path)
    candidate = build_execution_physics(
        doc,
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
                and existing["v48_distinct_trades"] == candidate["v48_distinct_trades"]
                and existing["source_sha256"] == candidate["source_sha256"]
            ):
                return existing
        except Exception:
            pass
    payload = (json.dumps(candidate, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")
    store.write_private(target, payload)
    return candidate


def _refreshed_sources(mode, session, since, generated):
    """Check the ingested log itself. A fresh download can contain only old sessions."""
    refreshed = set()
    opened = moment_of(session, 0)
    next_open = opened + timedelta(days=1)
    with closing(store.connect(readonly=True)) as db:
        for path, labels, pulled in _mapped_logs(mode):
            context = source_context(*labels, mode)
            checkpoint = db.execute(
                "SELECT updated_utc, last_offset, prefix_hash FROM ingested_sources "
                "WHERE source_path_hash=? AND context_hash=?",
                (store.digest(str(path)), store.digest(store.canonical(["strategy", context]))),
            ).fetchone()
            if not checkpoint or not path.is_file():
                continue
            updated = _utc(checkpoint["updated_utc"]).timestamp()
            earliest = since if pulled else opened.timestamp()
            with open_source(path) as stream:
                info = os.fstat(stream.fileno())
                if not (since <= int(updated) <= generated and earliest <= info.st_mtime <= updated
                        and info.st_size == checkpoint["last_offset"]):
                    continue
                digest = hashlib.sha256()
                active = False
                for raw in stream:
                    digest.update(raw)
                    if active:
                        continue
                    line = raw.decode("utf-8-sig", "replace")
                    if head := _LINE.match(line):
                        stamp = schema.parse_log_ts(f"{head[1]}T{head[2]}")
                    elif line.startswith(schema.MARKER):
                        stamp = schema.parse_log_ts(schema.parse_wire(line, context)["ts"])
                    else:
                        continue
                    active = opened <= stamp < next_open and stamp.timestamp() <= updated
            if active and digest.hexdigest() == checkpoint["prefix_hash"]:
                refreshed.add(labels)
    return refreshed


def _current_bar_session(bars, today):
    schedule = _bar_schedule()
    session = today
    while session.weekday() >= 5 or (
        session.isoformat() in schedule["full_holidays"] if schedule else full_holiday(session)
    ):
        session -= timedelta(days=1)
    day = session.isoformat()
    through = bars.get("through") or ""
    if bars.get("last_complete_session") != day:
        return None
    end = schedule and schedule["early_closes"].get(day)
    return session if through >= day + "T" + clock(end or LAST_CASH) else None


def _publish_mode(doc, directory, output, deployment, now, session):
    if deployment.mode in doc.get("unavailable_candidates", ()):
        return "skipped_unavailable_candidate"
    accounts = {source[:3] for source in deployment.sources}
    if any(
        s.get("bar_status") == "PENDING_BAR_FLUSH"
        and (s.get("firm"), s.get("alias"), s.get("bot")) in accounts
        for s in doc.get("sessions", ())
    ):
        return "skipped_stale_bars"
    mode = deployment.mode
    snapshot = build_execution_physics(doc, trading_mode=mode, deployment=deployment)
    target = output / f"execution_physics_{mode}.json"
    payload = (store.canonical(snapshot) + "\n").encode()
    store.write_private(target, payload)
    if snapshot["status"] != "CALIBRATED":
        return "published_collecting"
    if (
        not snapshot["verified_rt_fee_n"]
        or not snapshot["leg_slippage_ticks"]["exit"]["n"]
        or not any(tier["entry_slip_ticks"]["n"] for tier in snapshot["size_strata"].values())
    ):
        return "published_missing_measurements"
    promotion = directory / f"promotion_{mode}.json"
    if not promotion.is_file():
        return "published_no_promotion"
    if schema.strict_json(promotion.read_text(encoding="utf-8")).get("deployment_id") != deployment.digest:
        return "published_promotion_mismatch"
    harness = os.environ.get("ATS_RESEARCH_HARNESS_DIR")
    if not harness:
        return "published_no_harness"
    workspace = Path(harness).resolve(strict=True)
    digest = hashlib.sha256(payload).hexdigest()
    ready = directory / f"ready_{mode}.json"
    receipt = dict(snapshot_sha256=digest, deployment_id=deployment.digest, deployment_mode=mode,
                   evidence_session=session.isoformat(), published_utc=now.isoformat(timespec="seconds"))
    store.write_private(ready, store.canonical(receipt).encode())
    try:
        subprocess.run(
            ["systemd-run", "--user", "--collect", "--no-block", "--quiet",
             f"--working-directory={workspace}", f"--setenv=HARNESS_STATE={directory.parent}",
             str(workspace / "scripts" / "sandbox.sh"), "--mode=sweep", "--phase", "phase1",
             "--deployment-validation", "--allow-high-load", "--", "env", "PYTHONPATH=src",
             "python3", "-B", "-m", "harness.studies", "deployment-cost", "--deployment-mode", mode,
             "--snapshot-sha256", digest],
            timeout=5, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    except (OSError, subprocess.SubprocessError):
        ready.unlink(missing_ok=True)
        return "published_hook_failed"
    return "published_validation_queued"


def publish_current(since, bar_refresh=None):
    """Publish only the fresh all-history audit from this successful daily report."""
    now = datetime.now(timezone.utc)
    doc = schema.strict_json((store.state_dir() / "drift_cumulative.json").read_text(encoding="utf-8"))
    generated = _utc(doc["generatedUtc"]).timestamp()
    today = now.astimezone(schema.CT).date()
    if (
        doc["schema"] != DOCUMENT
        or doc["scope"] != {"from": None, "through": today.isoformat()}
        or not now.timestamp() - 600 <= since <= generated <= now.timestamp()
        # Price-less legacy completions stay in the private warning count and cannot enter a deployment.
        or doc["problem"] or doc["unread_logs"]
    ):
        print('{"publication":"skipped_incomplete_or_stale"}')
        return 1
    session = doc["bars"] and _current_bar_session(doc["bars"], today)
    if (not session or not bar_refresh or bar_refresh.get("ok") is not True
            or not (bar_refresh["pulled"] or bar_refresh["skipped"])
            or not bar_refresh["bars_through"] or bar_refresh["bars_through"] != doc["bars"]["through"]):
        print('{"publication":"skipped_stale_bars"}')
        return 0
    directory = Path(os.environ["ATS_DEPLOYMENT_DIR"])
    output = Path(os.environ["ATS_EXECUTION_PHYSICS_DIR"])
    if not directory.is_absolute() or directory.name != "deployment" or output != directory.parent / "inputs":
        raise ValueError("Publication requires explicit harness deployment and inputs directories")
    status = {}
    for mode in schema.TRADING_MODES:
        try:
            deployment = _deployment(mode)
            if deployment is None:
                status[mode] = "skipped_no_receipt"
            elif not {s[:3] for s in deployment.sources} <= _refreshed_sources(mode, session, since, generated):
                status[mode] = "skipped_stale_sources"
            else:
                status[mode] = _publish_mode(doc, directory, output, deployment, now, session)
        except (OSError, ValueError, TypeError, KeyError, AttributeError):
            status[mode] = "failed"
    print(store.canonical({"publication": status}))
    return int(any(result.endswith("failed") for result in status.values()))


def window(value):
    if value != "all" and not (value.isdecimal() and 0 < int(value) <= 36500):
        raise ValueError("invalid window")
    return value


def main(argv=None):
    os.umask(0o077)
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--days", type=window, default="30")
    parser.add_argument("--through", type=date.fromisoformat)
    parser.add_argument("--bars", type=Path, default=store.state_dir() / "bars" / "MNQ_live_1m.parquet")
    parser.add_argument(
        "--legacy-log", type=Path, nargs="+", action="extend", default=[], metavar="PATH"
    )
    parser.add_argument("--write-json", type=Path, metavar="PATH")
    parser.add_argument("--write-cumulative", type=Path, metavar="PATH")
    parser.add_argument("--publish-since", type=int, metavar="SYNC_START")
    parser.add_argument("--bar-refresh", type=schema.strict_json)
    parser.add_argument("--write-physics", type=Path, metavar="PATH")
    parser.add_argument("--trading-mode", choices=sorted(_VALID_TRADING_MODES), default=None)
    output = parser.add_mutually_exclusive_group()
    output.add_argument("--json", action="store_true")
    output.add_argument("--markdown", action="store_true", help="default")
    args = parser.parse_args(argv)
    try:
        if args.publish_since is not None:
            return publish_current(args.publish_since, args.bar_refresh)
        with closing(store.connect(readonly=True)) as db:
            doc = audit(
                db,
                bars=args.bars,
                days="all" if args.write_cumulative else args.days,
                through=args.through,
                legacy=args.legacy_log,
                trading_mode=args.trading_mode,
            )
        if args.write_cumulative:
            store.write_private(args.write_cumulative, (store.canonical(doc) + "\n").encode())
            if args.days != "all":
                end = date.fromisoformat(doc["scope"]["through"])
                start = end - timedelta(days=int(args.days) - 1)
                doc = select(doc, start=start, end=end)
                doc["scope"]["from"] = start.isoformat()
        text = json.dumps(doc, sort_keys=True, allow_nan=False)
        if args.write_json:
            store.write_private(args.write_json, text.encode() + b"\n")
        if args.write_physics:
            write_execution_physics(doc, args.write_physics, trading_mode=args.trading_mode)
        if args.json:
            print(text)
        else:
            print(schema.sanitize_text("\n".join(["# Model drift", "", *section(doc)])))
        return 0
    except Exception:
        # Library messages can contain private paths.
        print('{"error":"drift audit unavailable"}', file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
