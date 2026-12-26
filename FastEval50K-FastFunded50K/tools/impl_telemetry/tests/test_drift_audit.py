"""Offline tests for the bar decoder, the contract stitcher and the fill by fill model audit."""

import base64
import hashlib
import json
import os
import re
import site
import struct
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

import drift_audit
import ncd_bars
import schema
import store
from test_log_pull import SSH_OPTIONS, PullHarness, powershell, text_log
from test_telemetry import ROOT, Harness, private_tokens

HARNESS_DIR = os.environ.get("ATS_RESEARCH_HARNESS_DIR")


def setUpModule():
    global CACHE
    unittest.enterModuleContext(patch.dict(os.environ))
    for key in list(os.environ):
        if key.startswith(("ATS_EXECUTION_PHYSICS_", "ATS_DEPLOYMENT_")) or key == "HARNESS_DEPLOYMENT_VALIDATION":
            del os.environ[key]
    CACHE = Path(unittest.enterModuleContext(tempfile.TemporaryDirectory(prefix="audit_cache_")))
    os.environ["NUMBA_CACHE_DIR"] = str(CACHE)


DAY = "2026-12-21"
SAMPLE = "ATS_TELEMETRY_TEST_NCD"  # Optional folder of real .ncd files for a full parity run.
HAS_MODEL = (Path(drift_audit.MODEL) / "twin.py").is_file()
# The first 36 bars of a real NinjaTrader file, 7 December 2026, MNQ 12-26.
GOLDEN = base64.b64decode(
    "AQAAAAAAAAAAANA/AAAAACAT2kAARi4t9VPfCKFRABYFCQKcpFGFDiYfBiOkUXoyBR8E3aRRkikICgQ/pBGBPTAEXqRRrAE/"
    "DgXUpFFLawkiCCWkUZUqDCUD+aQRmEA3BOakUbZDEkkG86RRuC4OKAa7pBGbLQsEq6RRkhlnFgc+pFEwPgw0BEukUahjAz4G"
    "GKRRuyIUCAQGpFF0BD0SBFOkUVoFIgoCgaRBZ00sBnOkUV8TFhACx6RRdwNDCwWtpFFJFRkQA/mkUXsHOwoGA6RRTAMoJAW9"
    "pFF7IiMxBlykUY4JGBkCtaRRf1kFQwYVpFG5EBYLA7KkUXYlBA4Cf6RRiyYUEQM8pFF+KBENBQKkUXwcIQMDz6RRYwQgFAWD"
    "pFFyPgUwA2mkEa0jEANqpEGRVBwFmA=="
)


# ---------- synthetic .ncd files ----------


def packed(value, code, bias=0):
    size = (0, 1, 2, 4)[code]
    return (value + ((0, 0x80, 0x8000, 0x40000000)[code] if bias else 0)).to_bytes(size, "big")


def record(minutes=1, move=0, up=0, down=0, body=0, volume=0, codes=None):
    """One record. codes forces (time, open, high, low, close, volume) widths, else the smallest fit."""

    def least(value, limits):
        return next(i for i, limit in enumerate(limits) if value <= limit)

    wide = (0, 0xFF, 0xFFFF, 0xFFFFFFFF)
    t, o, h, low, c, v = codes or (
        0 if minutes == 1 else least(minutes, (-1, *wide[1:])),
        0 if not move else 1 if -0x80 <= move < 0x80 else 2 if -0x8000 <= move < 0x8000 else 3,
        least(up, wide),
        least(down, wide),
        least(body, wide),
        0 if not volume else 1 if volume < 256 else 5 if volume < 65536 else 6,
    )
    scale, size = (0, 1, 100, 500, 1000, 1, 1, 1)[v], (0, 1, 1, 1, 1, 2, 4, 8)[v]
    data = bytes([v << 5 | o << 2 | t, low << 6 | h << 4 | c])
    data += packed(minutes, t) if t else b""
    data += packed(move, o, True) + packed(up, h) + packed(down, low) + packed(body, c)
    return data + (volume // scale if scale else 0).to_bytes(size, "big")


def header(price=28000.0, start="2026-12-07 00:01", version=1, tick=0.25):
    ticks = (datetime.fromisoformat(start) - datetime.min) // timedelta(microseconds=1) * 10
    return struct.pack("<Iddq", version, tick, price, ticks)


def encode(frame):
    """A complete file for bars on a quarter-point grid."""
    out = [header(frame["open"].iloc[0], frame["time"].iloc[0].isoformat())]
    last_time, last_open = frame["time"].iloc[0], frame["open"].iloc[0]
    for i, b in enumerate(frame.itertuples()):
        minutes = int((b.time - last_time).total_seconds() // 60)
        steps = [
            int(x * 4) for x in (b.open - last_open, b.high - b.open, b.open - b.low, b.close - b.low)
        ]
        out.append(record(minutes, *steps, int(b.volume)) if i else record(0, *steps, int(b.volume)))
        last_time, last_open = b.time, b.open
    return b"".join(out)


def bars(start, count, price=28000.0, volume=100):
    """A short run of plausible bars with moving prices."""
    times = pd.date_range(start, periods=count, freq="min", unit="us")
    move = np.arange(count) % 7
    frame = pd.DataFrame({"time": times, "open": price + move * 0.25})
    frame["high"], frame["low"] = frame["open"] + 1.5, frame["open"] - 2.0
    frame["close"], frame["volume"] = frame["open"] - 0.5, volume + move
    return frame


class NcdFormat(unittest.TestCase):
    def test_every_width_round_trips(self):
        data, expected = header(), []
        now, price = datetime(2026, 12, 7, 0, 1), 28000.0
        moves = {0: (0,), 1: (-128, 127), 2: (-32768, 32767), 3: (-(2**20), 2**20)}
        volumes = {0: 0, 1: 255, 2: 25500, 3: 127500, 4: 255000, 5: 65535, 6: 2**32 - 1, 7: 2**40}
        for i in range(192):
            t, o, h, low, v = i % 4, i // 4 % 4, i // 16 % 4, (i // 16 + i) % 4, i % 8
            up, down = (0, 200, 60000, 70000)[h], (0, 255, 65535, 65536)[low]
            body = min(up + down, (0, 255, 65535, 2**20)[(i + 1) % 4])
            c = next(k for k, limit in enumerate((0, 255, 65535, 2**32)) if body <= limit)
            minutes, move = (1, 200, 300, 2)[t], moves[o][i // 64 % len(moves[o])]
            data += record(minutes, move, up, down, body, volumes[v], (t, o, h, low, c, v))
            now, price = now + timedelta(minutes=minutes), price + move / 4
            floor = price - down / 4
            expected.append((now, price, price + up / 4, floor, floor + body / 4, volumes[v]))
        frame = ncd_bars.decode_ncd_bytes(data)
        self.assertEqual(list(frame.itertuples(index=False, name=None)), expected)
        self.assertEqual(list(frame.columns), ["time", "open", "high", "low", "close", "volume"])

    def test_header_only_weekend_and_long_gap(self):
        empty = ncd_bars.decode_ncd_bytes(header())
        self.assertEqual((len(empty), str(empty["time"].dtype)), (0, "datetime64[us]"))
        # A weekend file is about 40 bytes, a header and one record.
        weekend = header(start="2026-12-05 12:00") + record(0, 0, 4, 4, 4, 70000)
        self.assertEqual(len(weekend), 38)
        self.assertEqual(ncd_bars.decode_ncd_bytes(weekend)["volume"].tolist(), [70000])

    def test_damage_is_refused(self):
        good = header() + record(0, 0, 8, 8, 8, 9) + record(1, 3, 2, 2, 1, 300)
        self.assertEqual(len(ncd_bars.decode_ncd_bytes(good)), 2)
        ends = {28, 28 + len(record(0, 0, 8, 8, 8, 9)), len(good)}
        for size in range(len(good)):
            if size not in ends:
                with self.assertRaises(ValueError, msg=size):
                    ncd_bars.decode_ncd_bytes(good[:size])
        flagged = bytearray(good)
        flagged[29] |= 0b0100
        wide = bytearray(good)
        wide[28] |= 4 << 2
        for bad in (
            b"",
            good + b"\0",
            bytes(flagged),
            bytes(wide),
            good + record(0, codes=(1, 0, 0, 0, 0, 0)),  # A second bar in the same minute.
            header() + record(0, 0, 1, 1, 3),  # A close above the high.
            header(version=2),
            header(tick=0.0),
            header(tick=float("nan")),
            header(price=float("inf")),
            struct.pack("<Iddq", 1, 0.25, 1.0, 2**62),
            struct.pack("<Iddq", 1, 0.25, 1.0, -1),
        ):
            with self.assertRaises(ValueError):
                ncd_bars.decode_ncd_bytes(bad)

    def test_real_file_excerpt(self):
        frame = ncd_bars.decode_ncd_bytes(GOLDEN)
        self.assertEqual(len(frame), 36)
        rows = [
            (str(t), *rest) for t, *rest in frame.iloc[[0, 17, 35]].itertuples(index=False, name=None)
        ]
        self.assertEqual(
            rows,
            [
                ("2026-12-07 00:01:00", 26700.5, 26706.0, 26699.25, 26701.5, 668),
                ("2026-12-07 00:18:00", 26745.0, 26746.25, 26736.5, 26739.0, 641),
                ("2026-12-07 00:36:00", 26720.0, 26720.0, 26699.0, 26706.0, 1432),
            ],
        )

    def test_parity_with_history(self):
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        source = directory / "history.parquet"
        expected = pd.concat([bars("2026-12-07 00:01", 960), bars("2026-12-07 17:01", 420)], ignore_index=True)
        expected.to_parquet(source, index=False)

        def history(first, last):
            limits = [("time", ">=", pd.Timestamp(first)), ("time", "<=", pd.Timestamp(last))]
            frame = pd.read_parquet(source, columns=list(ncd_bars.FIELDS), filters=limits)
            return frame.reset_index(drop=True)

        excerpt = ncd_bars.decode_ncd_bytes(encode(expected.iloc[:36]))
        pd.testing.assert_frame_equal(excerpt, history("2026-12-07 00:01", "2026-12-07 00:36"))
        whole = history("2026-12-07 00:01", "2026-12-08 00:00")
        self.assertEqual(len(whole), 1380)
        pd.testing.assert_frame_equal(ncd_bars.decode_ncd_bytes(encode(whole)), whole)

    @unittest.skipUnless(
        os.environ.get(SAMPLE) and Path(ncd_bars.HIST).is_file(), f"set {SAMPLE} to a folder of real files"
    )
    def test_every_real_file(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "bars.parquet"
            result = ncd_bars.build_stitched_bars(Path(ncd_bars.HIST), Path(os.environ[SAMPLE]), out)
        self.assertGreater(result["overlap_checked"], 1380)
        self.assertEqual(result["overlap_ohlc_exact"], result["overlap_checked"])
        self.assertEqual(result["refused_files"], 0)


class Stitching(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.hist, self.cache, self.out = (
            self.root / n for n in ("hist.parquet", "ncd", "out/bars.parquet")
        )

    def history(self, *frames):
        joined = pd.concat(frames, ignore_index=True)
        joined.assign(day=(joined["time"] + pd.Timedelta(hours=7)).dt.date).to_parquet(self.hist)

    def store(self, contract, frame):
        for stamp, part in frame.groupby(
            (frame["time"] - pd.Timedelta(minutes=1)).dt.strftime("%Y%m%d")
        ):
            path = self.cache / contract / f"{stamp}.Last.ncd"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(encode(part.reset_index(drop=True)))

    def stitch(self, **options):
        summary = ncd_bars.build_stitched_bars(self.hist, self.cache, self.out, **options)
        frame = pd.read_parquet(self.out)
        self.assertEqual(list(frame.columns), ["time", "open", "high", "low", "close", "volume", "day"])
        self.assertTrue(frame["time"].is_monotonic_increasing and frame["time"].is_unique)
        return summary, frame

    def test_quarterly_calendar(self):
        for day, contract in (
            ("2026-01-05", "03-26"),
            ("2026-09-11", "09-26"),
            ("2026-09-14", "12-26"),
            ("2026-12-11", "12-26"),
            ("2026-12-14", "03-27"),
            ("2027-03-12", "03-27"),
            ("2027-03-15", "06-27"),
        ):
            self.assertEqual(ncd_bars.front_month(date.fromisoformat(day)), contract, day)

    def test_december_roll_uses_one_contract_per_session(self):
        overlap = bars("2026-12-08 17:01", 60, 26000)
        self.history(bars("2026-12-07 17:01", 60, 25900), overlap)
        # Both contracts trade through the roll, the new one 250 points higher.
        for day, price in ((8, 26000), (9, 26100), (10, 26200), (13, 26300)):
            self.store("MNQ_12-26", bars(f"2026-12-{day:02d} 17:01", 60, price))
            self.store("MNQ 03-27", bars(f"2026-12-{day:02d} 17:01", 50, price + 250))
        self.store("MNQ_12-26", bars("2026-12-14 17:01", 60, 26400))
        self.store("MNQ_12-26", bars("2026-12-12 10:00", 5, 1))  # Saturday
        (self.cache / "ES 03-27").mkdir()
        summary, frame = self.stitch()
        opens = frame.groupby(frame["day"].astype(str))["open"].agg(["first", "size"])
        self.assertEqual(
            {d: tuple(r) for d, r in opens.iterrows()},
            {
                "2026-12-08": (25900, 60),
                "2026-12-09": (26000, 60),
                "2026-12-10": (26100, 60),
                "2026-12-11": (26200, 60),
                "2026-12-14": (26550, 50),  # Rolled, and never topped up from the old contract.
                "2026-12-15": (26400, 60),  # Only the old contract exists.
            },
        )
        self.assertEqual((summary["overlap_checked"], summary["overlap_ohlc_exact"]), (60, 60))
        self.assertEqual((summary["bars"], summary["trading_days"], summary["ok"]), (350, 6, True))
        self.assertEqual(
            (summary["from"], summary["through"]), ("2026-12-07T17:01", "2026-12-14T18:00")
        )
        self.assertEqual(self.out.stat().st_mode & 0o777, 0o600)
        self.assertEqual([p.name for p in self.out.parent.iterdir()], [self.out.name])

    def test_overlap_must_match_exactly(self):
        base = bars("2026-12-08 17:01", 60, 26000, 1000)
        self.history(base)
        self.store("MNQ_12-26", base.assign(volume=base["volume"] + (base.index == 7) * 9))
        summary, _ = self.stitch()
        self.assertEqual((summary["overlap_ohlc_exact"], summary["overlap_volume_diffs"]), (60, 1))
        before = self.out.read_bytes()
        shifted = base.copy()
        shifted.loc[5, "high"] += 0.25
        for bad, exact in ((shifted, 59), (base.assign(volume=base["volume"] * 2), 60)):
            self.store("MNQ_12-26", bad)
            with self.assertRaises(ncd_bars.BarError) as caught:
                self.stitch()
            self.assertEqual(caught.exception.stats["overlap_ohlc_exact"], exact)
            self.assertEqual(self.out.read_bytes(), before)
        self.assertIsNone(self.stitch(verify_overlap=False)[0]["overlap_checked"])

    def test_lookback_damage_and_empty_cache(self):
        self.history(bars("2026-02-02 17:01", 30), bars("2026-12-07 17:01", 30))
        self.cache.mkdir()
        self.assertEqual(self.stitch()[0]["trading_days"], 1)
        self.assertEqual(self.stitch(lookback_days=400)[0]["trading_days"], 2)
        self.store("MNQ_12-26", bars("2026-12-08 17:01", 30))
        folder = self.cache / "MNQ_12-26"
        (folder / "20261209.Last.ncd").write_bytes(b"\1" * 40)
        (folder / "20261210.Last.ncd").write_bytes(
            (folder / "20261208.Last.ncd").read_bytes()
        )  # Wrong day.
        (folder / "20261211.Last.ncd").write_bytes(header(tick=0.5))
        summary, _ = self.stitch()
        self.assertEqual((summary["refused_files"], summary["trading_days"]), (3, 2))

    def test_pull_window_covers_an_outage(self):
        today = date(2026, 12, 22)
        self.cache.mkdir()
        self.assertEqual(ncd_bars.pull_since(self.cache, today), date(2026, 12, 8))
        self.store("MNQ_12-26", bars("2026-12-07 17:01", 5))
        self.assertEqual(ncd_bars.pull_since(self.cache, today), date(2026, 12, 4))
        self.store("MNQ_03-27", bars("2026-12-21 17:01", 5))
        self.assertEqual(ncd_bars.pull_since(self.cache, today), date(2026, 12, 8))

    def test_command_line(self):
        def run(*argv):
            res = subprocess.run(
                [sys.executable, "-B", "ncd_bars.py", *map(str, argv)],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            return res.returncode, res.stdout + res.stderr

        self.history(bars("2026-12-08 17:01", 30))
        self.store("MNQ_12-26", bars("2026-12-08 17:01", 40))
        paths = ("--hist", self.hist, "--ncd-dir", self.cache, "--out", self.out)
        code, out = run("stitch", *paths, "--json")
        self.assertEqual((code, json.loads(out)["bars"]), (0, 40))
        self.assertTrue(run("stitch", *paths)[1].startswith("ok=True bars=40 "))
        code, out = run("decode", self.cache / "MNQ_12-26" / "20261208.Last.ncd")
        self.assertEqual(
            (code, out.splitlines()[:2]),
            (
                0,
                [
                    "time,open,high,low,close,volume",
                    "2026-12-08 17:01:00,28000.0,28001.5,27998.0,27999.5,100",
                ],
            ),
        )
        # Failures never repeat a path.
        code, out = run(
            "stitch", "--hist", self.root / "none", "--ncd-dir", self.cache, "--out", self.out, "--json"
        )
        self.assertEqual((code, json.loads(out)), (1, {"ok": False, "error": "unavailable"}))
        code, out = run("decode", self.hist)
        self.assertEqual((code, json.loads(out)["ok"]), (1, False))
        self.assertEqual(run("stitch", "--unknown"), (2, '{"error":"invalid arguments; see --help"}\n'))


# ---------- synthetic market ----------


def session(day, number, path=None, spikes=None, last=1380):
    """A flat session at 28000 with a scripted close path. Minutes count from 17:00 the day before.

    Each cash session spans 555.50 or 555.75 points in turn, so the yardstick is 555.625.
    """
    close = np.full(1381, 28000.0)
    for minute, price in sorted((path or {}).items()):
        close[minute:] = price
    opened = np.concatenate((close[:1], close[:-1]))
    high, low = np.maximum(opened, close), np.minimum(opened, close)
    extra = number % 2 * 0.25
    for minute, (top, bottom) in {
        935: (28005, 27995),
        1300: (28277.75 + extra, 27722.25),
        **(spikes or {}),
    }.items():
        high[minute], low[minute] = max(high[minute], top), min(low[minute], bottom)
    start = pd.Timestamp(day) - pd.Timedelta(hours=7)
    frame = pd.DataFrame(
        dict(open=opened, high=high, low=low, close=close, volume=100), index=range(1381)
    )
    frame.insert(0, "time", start + pd.to_timedelta(frame.index, unit="min"))
    return frame.iloc[1 : last + 1]


# A short breaks 32 points below a 100-point opening range at 09:00 and fills at 28028. Its stop is
# 100 points, and the wide range halves the target to 125.
RANGE = {935: (28160, 28060)}
BREAK = {0: 28050, 930: 28100, 946: 28080, 958: 28060, 959: 28040, 960: 28028}
SCRIPTS = {
    # Stopped at 28128 in the bar that closes at 09:50. The shape of the first live trade.
    "2026-12-21": (
        {**BREAK, 962: 28020, 1009: 28120, 1011: 28110, 1020: 28050},
        {**RANGE, 1010: (28135, 28105)},
    ),
    # A spike to 28115 misses the model stop, then the target at 27903 trades.
    "2026-12-22": ({**BREAK, 1040: 27900, 1060: 28050}, {**RANGE, 980: (28115, 28020)}),
    # VBreak2 buys at 11:30 and reaches its own target, 114.25 points higher.
    "2026-12-23": ({1110: 28260, 1150: 28380, 1160: 28000}, {}),
    # The day before spans 658 points, so the next breakouts need a larger move.
    "2026-12-24": ({1110: 28310}, {}),
    "2026-12-28": ({}, {}),
    # A VORB short that only ends with its slot, then VBreak2 the same day.
    "2026-12-29": ({**BREAK, 1090: 28000, 1110: 28310, 1200: 28380, 1210: 28050}, RANGE),
    "2026-12-30": ({1110: 28310, 1150: 28430, 1160: 28000}, {}),
}


@lru_cache(maxsize=None)
def market(first="2026-06-26", last_minute=1380, skip=()):
    days = [
        d
        for d in pd.bdate_range(first, "2026-12-30")
        if d.date().isoformat() not in (*skip, "2026-12-25")
    ]
    frames = []
    for number, day in enumerate(days):
        name = day.date().isoformat()
        path, spikes = SCRIPTS.get(name, ({}, {}))
        end = 1155 if name == "2026-12-24" else last_minute if name == "2026-12-30" else 1380
        frames.append(session(day, number, path, spikes, end))
    return pd.concat(frames, ignore_index=True)


@lru_cache(maxsize=None)
def twin(**options):
    return drift_audit.Twin(market(**options))


def utc(day, stamp):
    """Chicago wall time on a trading day, in UTC. All scripted days are in winter."""
    return (
        datetime.fromisoformat(f"{day}T{stamp}")
        .replace(tzinfo=schema.CT)
        .astimezone(schema.timezone.utc)
    )


def event(name, day, stamp, bot="FastEval50K", build="v47", **fields):
    when = utc(day, stamp).strftime("%Y-%m-%dT%H:%M:%SZ")
    head = {"v": 1, "event": name, "ts": when, "tradingDate": day, "bot": bot, "build": build}
    return "TELEMETRY_V1 " + json.dumps({**head, **fields})


def trade(day, enter, leave, slot, side, entry, out, qty, stop, target, *, reason="StopLoss", fee=1.0, room=2000.0, bot="FastEval50K", **changes):  # fmt: skip
    """A trade_complete line with consistent money, emitted when the exit filled."""
    sign = 1 if side == "LONG" else -1
    gross = sign * (out - entry) * 2 * qty
    held = (utc(day, leave) - utc(day, enter)).total_seconds()
    known = fee is not None
    fields = dict(
        slot=slot, side=side, entrySignal=f"FP{side[0]}1", qtyRequested=qty, qtyFilled=qty, fillCount=1, entrySpanMs=0,
        signalPrice=entry, avgEntryPrice=entry, entrySlipTicks=0, exitReason=reason, expectedExitPrice=out,
        avgExitPrice=out, exitSlipTicks=0, mfeTicks=1, maeTicks=1, grossUSD=gross, actualFeeUSD=fee * qty if known else -1,
        modeledFeeUSD=2 * qty, netActualUSD=gross - fee * qty if known else None, netModeledUSD=gross - 2 * qty,
        driftUSD=(2 - fee) * qty if known else None, holdSeconds=held, yardstick=555.625, roomBefore=room, stopTicks=stop,
        targetTicks=target,
    )  # fmt: skip
    return event("trade_complete", day, leave, bot, **{**fields, **changes})


def blocked(day, stamp, slot, side, reason, *, qty=0, bot="FastEval50K", price=28260):
    fields = dict(
        signalPrice=price, yardstick=555.625, room=2000, dayPnl=0, intendedQty=8, cappedQty=qty
    )
    return event("signal_blocked", day, stamp, bot, slot=slot, side=side, reason=reason, **fields)


def closed(day, x=0.0, today=0.0, floor=-2000.0, bot="FastEval50K", yard=555.625):
    """The end of day record. It proves the log covers the session and fixes its starting balance."""
    return event(
        "session_eod", day, "17:00:05", bot, yardstick=yard, orWidthPts=10, roomStart=None, roomEnd=x + today - floor,
        floorRel=floor, confirmedProfit=x + today, modelProfit=x + today, driftUSD=0, dayPnl=today, tradesCount=1,
        blockedCount=0, holdCount=0,
    )  # fmt: skip


GUID, ORDER = "ab" * 16, "7431" + "2718"
# How v47 reported the failed commit of 22 December, and how a trade ends when its commit succeeds.
FAILED = "HOLD: state write failed: recovery changed during final commit (no new entries until restart)"
CLEARED = f"retired FPS1_{GUID}, flat and cleaned up, recovery marker cleared, status trading"


def start_lines(
    day, stamp, micros=40, build="v47", bot="FastEval50K", extra="", x=0.0, floor=-2000.0, yard=555.63
):
    """The lines a strategy prints when it starts, as the masked log keeps them."""
    lines = [
        f"session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=1{extra}",
        f"trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 120, ranges 214, MaxMicros {micros}, quantity Strategy, brackets PerEntryExecution",
        f"{bot} {build}, module [ID], Calculate=OnBarClose",
        f"startup LIVE MNQ 03-27, run={GUID}, stateOk=True, flat=True, recovery required=False ",
        "no entry: CT session awaiting validation, extra settings: DrillOnly=False, EnableNight=False, ProfitTarget=3025, AbandonBelowRoom=300, CashOnlyEntryPerMicro=0.5",
        f"session {day}, confirmed cash {50000 + x:.2f}, model {x:.2f}, floor {floor:.2f}, room {x - floor:.2f}, daily 0.00, status trading",
        f"live on MNQ 03-27, start 50000.00, yardstick {yard:.2f}, active contract True, mode evaluation, status trading",
    ]
    return "".join(f"{stamp} {text}\r\n" for text in lines)


def first_trade(build="v46", cash=True):
    """The log of the first live trade, 21 December, with synthetic order numbers."""
    name, day = f"FPS1_{GUID}", DAY
    rows = [
        ("09:00:00.141", f"submitting open entry {name} side -1 qty 1 stop 400 target 500 ticks, CT deadline {day}T11:15:00, cash 50000.00, model 0.00, room 2000.00"),
        ("09:00:01.125", f"execution {ORDER}_1 order {ORDER} {name} SellShort qty 1 price 28032 signal  at {day}T09:00:00.6210000 commission 0"),
        ("09:00:01.277", f"order {ORDER}5 Stop loss ({name}) BuyToCover Submitted qty 1 filled 0 stop 28132 limit 0 error NoError  OCO {ORDER}_1 at {day}T09:00:01.1380000"),
        ("09:00:01.285", f"USD CashValue #1 49999.5 UTC {day}T15:00:01.1657664Z"),
        ("09:00:01.316", f"order {ORDER}8 Profit target ({name}) BuyToCover Submitted qty 1 filled 0 stop 0 limit 27907 error NoError  OCO {ORDER}_1 at {day}T09:00:01.1550000"),
        ("09:49:08.630", f"execution {ORDER}5_1 order {ORDER}5 Stop loss BuyToCover qty 1 price 28132 signal {name} at {day}T09:49:08.5590000 commission 0"),
        ("09:49:08.636", "cash expected NaN from 50000.00, gross -200.00, modeled net -202.00, execution fees 0, execution sequence 1"),
        ("09:49:08.640", f"realized model {day} -202.00"),
        ("09:49:08.640", f"closed short 1 micros, 28032 -> 28132 (Stop loss), model -202.00, daily -202.00 on {day}"),
    ]  # fmt: skip
    if cash:
        rows += [
            ("09:49:08.669", f"USD CashValue #2 49999 UTC {day}T15:49:08.6410414Z"),
            ("09:49:08.669", f"USD CashValue #3 49799 UTC {day}T15:49:08.6430399Z"),
        ]
    body = "".join(f"{day} {stamp} {text}\r\n" for stamp, text in rows)
    return start_lines(day, f"{day} 08:25:47.788", 1, build) + body


class AuditHarness(Harness):
    """Scripted sessions through the real signal generators and exit walk."""

    maxDiff = None

    def setUp(self):
        super().setUp()
        self.snapshots = self.state / "snapshots"
        self.snapshots.mkdir(parents=True)
        self.bars = self.root / "bars.parquet"
        self.bars.touch()  # Only its presence matters while Twin is replaced below.
        self.enterContext(
            patch.dict(os.environ, {**self.env, "NUMBA_CACHE_DIR": str(CACHE)}, clear=True)
        )

    def snapshot(self, text, name="lane-a_v46.log", seen=None):
        path = self.snapshots / name
        path.write_text(text)
        if seen:
            os.utime(path, (utc(*seen).timestamp(),) * 2)
        return path

    def fresh(self):
        """Continue with an empty warehouse and no logs."""
        self.state = Path(tempfile.mkdtemp(dir=self.root))
        os.environ["ATS_TELEMETRY_DIR"] = self.env["ATS_TELEMETRY_DIR"] = str(self.state)
        self.snapshots = self.state / "snapshots"
        self.snapshots.mkdir()

    def audit(self, *lines, model=None, legacy=(), firm="lucid", through="2026-12-30", **options):
        with closing(store.connect()) as db, db:
            for text in lines:
                store.insert(db, schema.parse_line(text, {"firm": firm, "alias": "lane-a"}))
        model = model or twin()
        with (
            closing(store.connect(readonly=True)) as db,
            patch.object(drift_audit, "Twin", lambda frame: model),
            patch.object(pd, "read_parquet", lambda *_, **__: market()),
        ):
            doc = drift_audit.audit(
                db, bars=self.bars, through=date.fromisoformat(through), legacy=legacy, **options
            )
        self.assertTrue(drift_audit.section(doc))
        return doc

    def only(self, doc):
        """The single trade row of a document with one session."""
        (one,) = doc["sessions"]
        (row,) = one["trades"]
        return row

    def outcome(self, doc):
        return [(t["status"], t.get("reason")) for s in doc["sessions"] for t in s["trades"]]


@unittest.skipUnless(HAS_MODEL, "backtest model not present")
class FirstTrade(AuditHarness):
    def test_scripted_market_has_the_expected_signals(self):
        model = twin()
        rows = {}
        for day in SCRIPTS:
            d = model.index[date.fromisoformat(day)]
            events = model.signals[model.first[d] : model.first[d + 1]]
            rows[day] = [tuple(map(int, r[1:7])) for r in events if r[3] != 1]  # Night is switched off.
            self.assertAlmostEqual(model.yard[d], 555.625, delta=0.25)
        short = (960, 961, 2, -1, 400, 500)
        self.assertEqual(rows["2026-12-21"], [short])
        self.assertIn(short, rows["2026-12-22"])
        self.assertIn((1110, 1111, 3, 1, 0, 0), rows["2026-12-23"])
        self.assertEqual(rows["2026-12-28"], [])
        self.assertEqual(model.yard[model.index[date(2026, 12, 21)]], 555.625)

    def test_first_live_trade_from_its_plain_log(self):
        self.snapshot(first_trade())
        doc = self.audit()
        (one,), row = doc["sessions"], self.only(doc)
        self.assertEqual(
            (one["bar_status"], one["twin_audited"], one["yardstickDiffPts"]), ("COMPLETE", True, 0.005)
        )
        self.assertEqual(
            (one["alias"], one["bot"], one["settings"]["MaxMicros"]), ("lane-a", "FastEval50K", 1)
        )
        expected = dict(
            status="MATCHED", slot="VORB", side="SHORT", source="legacy_log", liveQty=1, twinQty=1,
            liveAvgEntry=28032, twinEntryOpen=28028, signalBarClose=28028, liveAvgExit=28132, twinExitPrice=28128,
            entryVsNextOpenTicks=-16, entryVsSignalCloseTicks=-16, exitVsExpectedTicks=0, exitVsTwinTicks=16,
            totalSlipTicks=-16, entrySlipUSD=-8, exitSlipUSD=0, feeDriftUSD=1, totalModelDriftUSD=1, pathResidualUSD=-8,
            pathDivergence=False, liveActualFeeUSD=1, liveNetActualUSD=-201, liveNetModeledUSD=-202, twinNetModeledUSD=-202,
            liveStopTicks=400, twinStopTicks=400, liveTargetTicks=500, twinTargetTicks=500, liveRoom=2000, twinRoom=2000,
            submitToFillMs=480, barCloseToFillMs=621, twinEntryBar="09:01", twinExitBar="09:50", flags=[],
        )  # fmt: skip
        self.assertEqual({k: row[k] for k in expected}, expected)
        for key in ("side", "bar", "qty", "stopTicks", "targetTicks", "exitReason", "exitBar"):
            self.assertIs(row[key + "Match"], True, key)
        s = doc["summary"]
        self.assertEqual((s["parity_status"], s["flags"], s["counts"]["MATCHED"]), ("OK", [], 1))
        self.assertEqual((s["vorb_entry_regime"], s["overall_slip_regime"]), ("TOO_FEW", "TOO_FEW"))
        self.assertEqual((s["vorb_entry_measured"], s["vbreak2_entry_measured"], s["total_slip_measured"]), (1, 0, 1))
        self.assertEqual((s["total_model_drift_usd"], s["fee_drift_usd"]), (1, 1))

    def test_a_trade_in_both_sources_counts_once(self):
        self.snapshot(first_trade())
        path = self.snapshot(first_trade("v47"), "lane-a_FastEval50K.log")
        lines = [
            trade(DAY, "09:00:00.621", "09:49:08.559", "VORB", "SHORT", 28032, 28132, 1, 400, 500),
            closed(DAY, today=-202),
        ]
        for legacy in ((), [path, path]):
            doc = self.audit(*lines, legacy=legacy)
            row = self.only(doc)
            self.assertEqual(
                (row["source"], row["status"], row["totalModelDriftUSD"]), ("telemetry", "MATCHED", 1)
            )
            # The plain log adds what the wire does not carry.
            self.assertEqual(
                (row["submitToFillMs"], row["liveEntryTime"][11:23]), (480, "09:00:00.621")
            )
        self.assertEqual(self.only(self.audit(firm=None))["status"], "MATCHED")

    def test_wire_times_stay_inside_their_bars(self):
        """The wire cuts its time to whole seconds and never states the entry time."""
        for enter, leave in (("09:00:00.050", "09:49:08.990"), ("09:00:00.900", "09:49:08.010")):
            text = trade(DAY, enter, leave, "VORB", "SHORT", 28028, 28128, 1, 400, 500)
            event_ = schema.parse_line(text, {"firm": "lucid", "alias": "lane-a"})
            moment = datetime.fromisoformat(event_["ts"]) + timedelta(seconds=1 - event_["holdSeconds"])
            self.assertEqual(drift_audit.minute_of(moment, date.fromisoformat(DAY)), 961)

    def test_unsettled_cash_leaves_the_fee_unknown(self):
        self.snapshot(first_trade(cash=False))
        doc = self.audit()
        row = self.only(doc)
        self.assertEqual(
            (row["liveActualFeeUSD"], row["feeDriftUSD"], row["totalModelDriftUSD"]), (None, None, None)
        )
        self.assertEqual(
            (row["status"], row["entryVsNextOpenTicks"], doc["summary"]["total_model_drift_usd"]),
            ("MATCHED", -16, None),
        )
        wire = trade(
            "2026-12-22",
            "09:00:00.5",
            "10:20:30",
            "VORB",
            "SHORT",
            28028,
            27903,
            1,
            400,
            500,
            reason="ProfitTarget",
            fee=None,
        )
        self.snapshot(start_lines("2026-12-22", "2026-12-21 17:02:32.256", 1), "lane-a_FastEval50K.log")
        self.assertIsNone(self.audit(wire)["sessions"][1]["trades"][0]["feeDriftUSD"])


@unittest.skipUnless(HAS_MODEL, "backtest model not present")
class Drift(AuditHarness):
    def test_adverse_entry_flips_the_outcome(self):
        """72 ticks of slippage pull the stop into a spike that the model survives on its way to target."""
        self.snapshot(start_lines("2026-12-22", "2026-12-21 17:02:32.256", 1), "lane-a_FastEval50K.log")
        doc = self.audit(
            trade("2026-12-22", "09:00:01.2", "09:19:30", "VORB", "SHORT", 28010, 28110, 1, 400, 500),
            closed("2026-12-22", today=-202),
        )
        row = self.only(doc)
        self.assertEqual(
            (row["entryVsNextOpenTicks"], row["exitVsExpectedTicks"], row["entrySlipUSD"]), (72, 0, 36)
        )
        self.assertEqual(
            (row["liveExitReason"], row["twinExitReason"], row["twinExitPrice"]),
            ("StopLoss", "ProfitTarget", 27903),
        )
        self.assertEqual(
            (row["pathDivergence"], row["exitReasonMatch"], row["exitBarMatch"], row["flags"]),
            (True, False, False, []),
        )
        self.assertEqual(
            (row["liveNetActualUSD"], row["twinNetModeledUSD"], row["totalModelDriftUSD"]),
            (-201, 248, -449),
        )
        parts = -row["entrySlipUSD"] - row["exitSlipUSD"] + row["feeDriftUSD"] + row["pathResidualUSD"]
        self.assertEqual((parts, row["pathResidualUSD"]), (row["totalModelDriftUSD"], -414))
        s = doc["summary"]
        # The model agreed on every decision, so this is drift and not a parity break; 1 fill stays TOO_FEW.
        self.assertEqual(
            (s["parity_status"], s["path_divergences"], s["overall_slip_regime"]), ("OK", 1, "TOO_FEW")
        )

    def test_second_trade_is_sized_from_the_live_balance(self):
        """One point of exit slippage moves the next target by four ticks. That is not a mismatch."""
        day = "2026-12-29"
        self.snapshot(
            start_lines(day, "2026-12-28 17:02:32.256", 2, x=2700, floor=100), "lane-a_FastEval50K.log"
        )
        lines = [
            trade(
                day,
                "09:00:00.4",
                "11:15:00.5",
                "VORB",
                "SHORT",
                28028,
                28001,
                2,
                400,
                329,
                reason="FPX",
                room=2600,
            ),
            trade(
                day,
                "11:30:00.4",
                "13:00:10",
                "VBreak2",
                "LONG",
                28310,
                28366.25,
                2,
                177,
                225,
                reason="ProfitTarget",
                room=2704,
            ),
            closed(day, 2700, 325, 100),
        ]
        doc = self.audit(*lines)
        first, second = doc["sessions"][0]["trades"]
        self.assertEqual(
            (first["twinExitPrice"], first["twinExitBar"], first["exitVsTwinTicks"]),
            (28000, "11:16", 4),
        )
        self.assertEqual(
            (first["exitSlipTicks"], first["exitVsExpectedTicks"], first["exitSlipUSD"], first["pathResidualUSD"]),
            (0, 4, 4, 0),
        )
        self.assertEqual(
            (second["twinRoom"], second["twinTargetTicks"], second["targetTicksMatch"]),
            (2704, 225, True),
        )
        self.assertEqual(
            (doc["summary"]["parity_status"], doc["summary"]["counts"]["MATCHED"]), ("OK", 2)
        )
        cfg = {**drift_audit.COMMON, **drift_audit.PRESETS["FastEval50K"], "MaxMicros": 2}
        alone = twin().replay(date.fromisoformat(day), cfg, 2700, 100)
        self.assertEqual([t["target"] for t in alone], [329, 221])

    def test_parameter_mismatches_raise_the_alert(self):
        base = ("2026-12-23", "11:30:00.4", "12:10:20", "VBreak2", "LONG", 28260, 28374.25)
        good = trade(*base, 8, 177, 457, reason="ProfitTarget")
        self.assertEqual(self.audit(good, closed("2026-12-23"))["summary"]["parity_status"], "OK")
        row = drift_audit.matched  # Compare one altered live trade at a time.
        model = twin().replay(
            date(2026, 12, 23), {**drift_audit.COMMON, **drift_audit.PRESETS["FastEval50K"]}, 0, -2000
        )[0]
        with closing(store.connect(readonly=True)) as db:
            live = drift_audit.Evidence(db).trades[0]
        self.assertEqual(row(live, model)["flags"], [])
        for change, flag in (
            ({"qtyRequested": 7}, "QTY_MISMATCH"),
            ({"stopTicks": 176}, "STOP_MISMATCH"),
            ({"targetTicks": 456}, "TARGET_MISMATCH"),
            ({"side": "SHORT"}, "SIDE_MISMATCH"),
            ({"entryBar": 1113}, "ENTRY_BAR_MISMATCH"),
        ):
            self.assertEqual(row({**live, **change}, model)["flags"], [flag])
        for change in ({"stopTicks": None}, {"entryBar": 1112}, {"entryBar": None}, {"qtyFilled": 3}):
            self.assertEqual(row({**live, **change}, model)["flags"], [])

    def test_yardstick_tolerance(self):
        for live, agrees in (
            (555.63, True),
            (555.875, True),
            (555.375, True),
            (555.88, False),
            (300.0, False),
        ):
            self.fresh()
            entry = trade(
                DAY,
                "09:00:00.4",
                "09:49:20",
                "VORB",
                "SHORT",
                28028,
                28128,
                5,
                400,
                500,
                yardstick=live,
            )
            doc = self.audit(entry, closed(DAY, yard=None))
            self.assertEqual(doc["sessions"][0]["yardstickMatch"], agrees, live)
            self.assertEqual(doc["summary"]["flags"], [] if agrees else ["YARDSTICK_MISMATCH"])
            self.assertEqual(doc["summary"]["parity_status"], "OK" if agrees else "ALERT")
        self.assertIn("yardstick live 300.00, model 555.62", "\n".join(drift_audit.section(doc)))


@unittest.skipUnless(HAS_MODEL, "backtest model not present")
class Unmatched(AuditHarness):
    """Trades that only one side took."""

    DAY = "2026-12-23"  # The model buys VBreak2 at 11:30.
    BUY = ("11:30:00.4", "12:10:20", "VBreak2", "LONG", 28260, 28374.25, 8, 177, 457)

    def test_blocked_signal_prices_and_shortened_sessions_are_informational(self):
        day, short = self.DAY, "2026-12-24"
        doc = self.audit(
            blocked(day, "11:29:00", "VBreak2", "LONG", "DailyCap", price=28259.50),
            blocked(day, "11:31:00", "VBreak2", "LONG", "Reserved"),
            blocked(day, "11:32:00", "VBreak2", "LONG", "Reserved"),
            blocked(day, "11:30:00", "VORB", "LONG", "DailyCap"),
            blocked(day, "11:30:00", "VBreak2", "SHORT", "Reserved"),
            blocked(short, "11:30:00", "VBreak2", "LONG", "ShortenedSession"),
            closed(day), closed(short),
        )
        s = doc["summary"]
        self.assertEqual((s["parity_status"], s["flags"]), ("OK", []))
        # Both slots signal at 11:30, though the VORB entry window has already closed.
        self.assertEqual((s["blocked_checked"], s["blocked_in_model"], s["blocked_not_in_model"]), (5, 3, 2))
        self.assertEqual((s["blocked_price_differs"], s["blocked_max_price_diff_ticks"]), (1, 2.0))
        self.assertEqual(s["blocked_shortened_skipped"], 1)
        short_only = drift_audit.select(doc, start=date.fromisoformat(short))
        self.assertEqual(short_only["summary"]["blocked_checked"], 0)
        self.assertEqual(short_only["summary"]["blocked_not_in_model"], 0)
        notes = [line for line in drift_audit.section(short_only) if "Blocked signals" in line]
        self.assertEqual(len(notes), 1)
        self.assertIn("1 skipped for expected shortened-session differences", notes[0])

    def test_blocked_signals_explain_only_their_own_miss(self):
        end = closed(self.DAY)
        for lines, expected in (
            (
                [blocked(self.DAY, "11:30:00", "VBreak2", "LONG", "DailyCap")],
                ("MISSED_BLOCKED", "DailyCap"),
            ),
            ([], ("MISSED_UNEXPLAINED", None)),
            # Another time, another slot, and a size cut that still trades.
            (
                [blocked(self.DAY, "10:00:00", "VBreak2", "LONG", "EntryCutoff")],
                ("MISSED_UNEXPLAINED", None),
            ),
            ([blocked(self.DAY, "11:30:00", "VORB", "LONG", "DailyCap")], ("MISSED_UNEXPLAINED", None)),
            (
                [blocked(self.DAY, "11:30:00", "VBreak2", "LONG", "MaxMicrosCap", qty=4)],
                ("MISSED_UNEXPLAINED", None),
            ),
        ):
            self.fresh()
            doc = self.audit(*lines, end)
            self.assertEqual(self.outcome(doc), [expected])
            row, s = self.only(doc), doc["summary"]
            self.assertEqual((row["twinEntryOpen"], row["twinQty"], row["side"]), (28260, 8, "LONG"))
            alert = expected[0] == "MISSED_UNEXPLAINED"
            self.assertEqual(
                (s["parity_status"], s["flags"]),
                ("ALERT", ["MISSED_UNEXPLAINED"]) if alert else ("OK", []),
            )
            self.assertEqual((s["fills"], s["overall_slip_regime"]), (0, "NO_DATA"))

    def plain(self, *lines):
        """Store plain log lines. Unlike wire events they do not name their bot."""
        label = {"firm": "lucid", "alias": "lane-a", "bot": "FastEval50K"}
        with closing(store.connect()) as db, db:
            for text in lines:
                store.insert(db, schema.parse_line(text, label))

    def test_a_block_on_the_other_side_explains_nothing(self):
        """The model buys at 11:30. A short that was blocked there is another signal."""
        day = self.DAY
        short = blocked(day, "11:30:00", "VBreak2", "SHORT", "Reserved")
        for lines, expected in (
            ([short], ("MISSED_UNEXPLAINED", None)),
            (
                [short, blocked(day, "11:30:00", "VBreak2", "LONG", "DailyCap")],
                ("MISSED_BLOCKED", "DailyCap"),
            ),
            # The strategy stood still on both sides, and that is the reason.
            (
                [event("safety_event", day, "11:15:00", kind="HOLD", detail="SafetyFault"), short],
                ("MISSED_BLOCKED", "HOLD"),
            ),
        ):
            self.fresh()
            doc = self.audit(*lines, closed(day))
            self.assertEqual(self.outcome(doc), [expected])
            alert = expected[0] == "MISSED_UNEXPLAINED"
            self.assertEqual(doc["summary"]["blocked_not_in_model"], 1)
            self.assertEqual(doc["summary"]["flags"], ["MISSED_UNEXPLAINED"] if alert else [])
        # A plain line names no side, so it can explain either one.
        self.fresh()
        self.plain(f"{day} 11:30:00.100 signal skipped, reserved or unreconciled date, status trading")
        self.assertEqual(self.outcome(self.audit(closed(day))), [("MISSED_BLOCKED", "Reserved")])

    def test_only_an_open_recovery_explains_a_miss(self):
        day = self.DAY
        waiting = f"{day} 11:15:00.223 exit (scheduled CT deadline) waiting for platform recovery"
        for lines, expected in (
            ([waiting], ("MISSED_BLOCKED", "RECOVERY")),
            ([waiting, f"{day} 11:15:00.340 {FAILED}"], ("MISSED_BLOCKED", "HOLD")),
            ([f"{day} 11:15:00.340 recovery marker cleared"], ("MISSED_UNEXPLAINED", None)),
        ):
            self.fresh()
            self.plain(*lines)
            self.assertEqual(self.outcome(self.audit(closed(day))), [expected])

    def test_safety_events_explain_until_the_restart(self):
        day = self.DAY

        def safety(stamp, kind):
            return event("safety_event", day, stamp, kind=kind, detail="Cash")

        def runs(*stamps):
            return "".join(start_lines(day, f"{when}:00.000") for when in stamps)

        evening, restart = "2026-12-22 17:02", f"{day} 10:30"
        for lines, log, expected in (
            ([safety("09:00:25", "HOLD")], "", ("MISSED_BLOCKED", "HOLD")),
            ([safety("09:00:25", "HOLD")], runs(evening), ("MISSED_BLOCKED", "HOLD")),
            ([safety("09:00:25", "HOLD")], runs(evening, restart), ("MISSED_UNEXPLAINED", None)),
            ([safety("12:00:00", "HOLD")], "", ("MISSED_UNEXPLAINED", None)),
            ([safety("11:20:00", "DISCONNECT")], "", ("MISSED_BLOCKED", "DISCONNECT")),
            (
                [safety("11:20:00", "DISCONNECT"), safety("11:25:00", "RECONNECT")],
                "",
                ("MISSED_UNEXPLAINED", None),
            ),
            # Plain logs print a connection line at every start. It says nothing about 11:30.
            (
                [f"{day} 11:29:00.000 connection update PreviousStatus=Disconnected"],
                "",
                ("MISSED_UNEXPLAINED", None),
            ),
            ([], runs(f"{day} 12:00"), ("MISSED_BLOCKED", "NotRunning")),
            (
                [],
                runs(evening) + f"{day} 11:00:00.000 watchdog stopped, run={GUID}\r\n",
                ("MISSED_BLOCKED", "NotRunning"),
            ),
        ):
            self.fresh()
            if log:
                self.snapshot(log, "lane-a_FastEval50K.log")
            self.assertEqual(self.outcome(self.audit(*lines, closed(day))), [expected])

    def test_an_early_log_cannot_prove_a_miss(self):
        """The position may still be open. Only a log that reaches the end of the slot counts."""
        log = start_lines(self.DAY, "2026-12-22 17:02:32.256")
        for seen, status in (("13:00:00", "PENDING_LIVE_LOG"), ("15:15:00", "MISSED_UNEXPLAINED")):
            self.snapshot(log, "lane-a_FastEval50K.log", (self.DAY, seen))
            doc = self.audit()
            self.assertEqual(self.only(doc)["status"], status)
            if status == "PENDING_LIVE_LOG":
                self.assertNotIn("build", self.only(doc))
                self.assertEqual(
                    doc["summary"]["gate_d"]["broker_sim"]["excluded_rows"],
                    {"before_v48": 0, "uncalibrated_build": 0, "pending": 1, "not_settled": 0,
                     "unclassified_trading_mode": 0, "wrong_trading_mode": 0},
                )
        self.assertEqual(doc["summary"]["flags"], ["MISSED_UNEXPLAINED"])

    def test_short_session_is_skipped_on_purpose(self):
        doc = self.audit(closed("2026-12-24"))
        self.assertEqual(self.outcome(doc), [("MISSED_BLOCKED", "ShortenedSession")])
        self.assertEqual(doc["summary"]["parity_status"], "OK")

    def test_phantom_signal(self):
        day = "2026-12-28"
        doc = self.audit(
            trade(day, "11:30:00.4", "12:10:20", "VBreak2", "SHORT", 28000, 27990, 8, 390, 130),
            closed(day),
        )
        row, s = self.only(doc), doc["summary"]
        self.assertEqual(
            (row["status"], row["liveAvgEntry"], row.get("twinEntryOpen")),
            ("PHANTOM_SIGNAL", 28000, None),
        )
        self.assertEqual(
            (s["parity_status"], s["flags"], s["counts"]["PHANTOM_SIGNAL"]),
            ("ALERT", ["PHANTOM_SIGNAL"], 1),
        )
        self.assertIn("**PHANTOM**", "\n".join(drift_audit.section(doc)))

    def test_late_entry_is_the_same_trade_on_the_wrong_bar(self):
        day = self.DAY
        doc = self.audit(
            trade(day, "11:36:00.4", "12:10:20", *self.BUY[2:], reason="ProfitTarget"), closed(day)
        )
        self.assertEqual(
            (self.only(doc)["status"], doc["summary"]["flags"]), ("MATCHED", ["ENTRY_BAR_MISMATCH"])
        )

    def test_equal_price_trades_thirty_minutes_apart_are_distinct(self):
        """R174 B1 regression: two equal-price trades in the same slot 30+ min apart must not merge."""
        day = self.DAY
        first = {
            "tradingDate": day, "alias": "lucid_f1", "bot": "FastFunded50K", "slot": "VBreak2",
            "side": "LONG", "qtyFilled": 2, "avgEntryPrice": 28100.0, "avgExitPrice": 28200.0,
            "entryBar": 1111,
        }
        second = {**first, "entryBar": 1201}
        self.assertFalse(drift_audit.same_trade(first, second))
        self.assertTrue(drift_audit.same_trade(first, {**first, "entryBar": 1112}))
        self.assertEqual(
            ncd_bars.pull_since(self.root / "empty_cache_r174", date(2026, 12, 24), hist_end=date(2026, 12, 8)),
            date(2026, 12, 8),
        )

    def test_drill_is_listed_without_alarm(self):
        day = "2026-12-28"
        doc = self.audit(
            trade(
                day, "09:15:00.4", "09:25:00", "Drill", "LONG", 28000, 28001, 1, 40, 80, reason="FPX"
            ),
            closed(day),
        )
        self.assertEqual((self.outcome(doc), doc["summary"]["flags"]), ([("DRILL", None)], []))

    # ---------- incomplete evidence ----------

    def test_bars_that_have_not_flushed_never_raise_a_phantom(self):
        day = "2026-12-30"
        buy = trade(
            day,
            *self.BUY[:4],
            28310,
            28424.25,
            *self.BUY[6:],
            reason="ProfitTarget",
            signalPrice=28309.5,
            entrySlipTicks=2,
        )
        partial = twin(last_minute=1120)
        doc = self.audit(buy, closed(day), model=partial)
        (one,), row, s = doc["sessions"], self.only(doc), doc["summary"]
        self.assertEqual(
            (one["bar_status"], one["twin_audited"], row["status"]),
            ("PENDING_BAR_FLUSH", False, "PENDING"),
        )
        # The live side alone still reports its slippage, fees and result.
        self.assertEqual(
            (row["entrySlipTicks"], row["exitSlipTicks"], row["feeDriftUSD"], row["netVsOwnModelUSD"]),
            (2, 0, 8, 8),
        )
        self.assertEqual(
            (s["parity_status"], s["audited_sessions"], s["counts"]["PENDING"]), ("OK", 0, 1)
        )
        self.assertIn("waiting for bars", "\n".join(drift_audit.section(doc)))
        # The same evidence is judged as soon as the bars arrive.
        self.assertEqual(self.outcome(self.audit()), [("MATCHED", None)])
        with closing(store.connect(readonly=True)) as db:
            doc = drift_audit.audit(db, bars=self.root / "none", through=date(2026, 12, 30))
        self.assertEqual(
            (self.only(doc)["status"], doc["bars"], doc["problem"]), ("PENDING", None, None)
        )

    def test_early_close_counts_only_once_a_later_session_exists(self):
        full, days = market(), twin().index
        cut = drift_audit.Twin(full[full["time"] <= "2026-12-24 12:15"])
        self.assertEqual(cut.coverage(date(2026, 12, 24)), "PENDING_BAR_FLUSH")
        self.assertEqual(twin().coverage(date(2026, 12, 24)), "COMPLETE")
        self.assertEqual(twin().coverage(date(2026, 12, 31)), "PENDING_BAR_FLUSH")
        self.assertNotIn(date(2026, 12, 25), days)
        self.assertEqual(twin().coverage(date(2026, 12, 28)), "COMPLETE")  # Christmas is no gap.

    def test_history_must_be_long_and_unbroken(self):
        buy = trade(self.DAY, *self.BUY, reason="ProfitTarget")
        young = twin(first="2026-08-03")
        doc = self.audit(buy, closed(self.DAY), model=young)
        self.assertEqual(
            (doc["sessions"][0]["bar_status"], self.only(doc)["status"]),
            ("INSUFFICIENT_HISTORY", "PENDING"),
        )
        # An older hole is harmless while live confirms the yardstick. The session before is not.
        hole, last = twin(skip=("2026-12-09",)), twin(skip=("2026-12-22",))
        d = date.fromisoformat(self.DAY)
        self.assertEqual(hole.coverage(d, yards=(555.63,)), "COMPLETE")
        self.assertEqual(hole.coverage(d, yards=(540.0,)), "INSUFFICIENT_HISTORY")
        self.assertEqual(hole.coverage(d), "INSUFFICIENT_HISTORY")
        self.assertEqual(last.coverage(d, yards=(555.63,)), "INSUFFICIENT_HISTORY")

    def test_unknown_bot_and_unreadable_model(self):
        doc = self.audit(trade(self.DAY, *self.BUY, bot="Other"), closed(self.DAY, bot="Other"))
        self.assertEqual(
            (doc["sessions"][0]["bar_status"], doc["summary"]["flags"]), ("UNSUPPORTED_BOT", [])
        )
        self.fresh()
        self.audit(trade(self.DAY, *self.BUY), closed(self.DAY))
        with closing(store.connect(readonly=True)) as db:
            doc = drift_audit.audit(db, bars=self.bars, through=date(2026, 12, 30))  # An empty file.
        self.assertEqual((doc["sessions"][0]["bar_status"], doc["problem"]), ("MODEL_UNAVAILABLE",) * 2)
        self.assertIn("could not be read", "\n".join(drift_audit.section(doc)))

    def test_evening_lines_belong_to_the_next_session(self):
        for stamp, day in (
            ("2026-12-20 18:00:00", "2026-12-21"),  # Sunday evening
            ("2026-12-21 16:59:59", "2026-12-21"),
            ("2026-12-21 17:00:00", "2026-12-22"),
            ("2026-12-18 17:30:00", "2026-12-21"),  # Friday after the close
            ("2026-12-19 12:00:00", "2026-12-21"),
        ):
            moment = datetime.fromisoformat(stamp).replace(tzinfo=schema.CT)
            self.assertEqual(drift_audit.session_of(moment).isoformat(), day, stamp)
        doc = self.audit(
            "2026-12-20 18:00:00.000 signal skipped, reserved or unreconciled date, status trading"
        )
        self.assertEqual([s["tradingDate"] for s in doc["sessions"]], [DAY])

    def test_unusable_sources_are_counted(self):
        self.snapshot(first_trade())
        (self.state / "sources.tsv").write_text(
            f"{self.snapshot('x', 'odd.log')}\tlucid\tbad|label\tFastEval50K\n"
        )
        partial = "2026-12-21 09:00:00 TRADE COMPLETE VORB LONG StopLoss qty=2 net=-15 modeledNet=-14"
        doc = self.audit(partial)
        self.assertEqual((doc["incomplete_trades"], doc["unread_logs"]), (1, 1))
        self.assertIn(
            "1 live trades without prices and 1 unreadable logs", "\n".join(drift_audit.section(doc))
        )
        self.assertEqual(doc["summary"]["counts"]["MATCHED"], 1)

    def test_window_and_restart_settings(self):
        day = self.DAY
        log = start_lines(day, "2026-12-22 17:02:00.000", 3) + start_lines(
            day, f"{day} 12:30:00.000", 40
        )
        self.snapshot(log, "lane-a_FastEval50K.log")
        buy = trade(day, *self.BUY[:6], 3, 177, 457, reason="ProfitTarget")
        old = trade(
            "2026-12-22",
            "09:00:00.4",
            "10:20:30",
            "VORB",
            "SHORT",
            28028,
            27903,
            5,
            400,
            500,
            reason="ProfitTarget",
        )
        # The entry is judged with the settings in force at 11:30, not the later ones.
        doc = self.audit(buy, old, closed("2026-12-22"), closed(day), days="1", through=day)
        self.assertEqual((self.only(doc)["twinQty"], doc["summary"]["parity_status"]), (3, "OK"))
        self.assertEqual(doc["scope"], {"from": day, "through": day})
        self.assertEqual(len(self.audit(days="2", through=day)["sessions"]), 2)
        self.assertEqual(self.audit(days="all", through="2026-12-01")["sessions"], [])


@unittest.skipUnless(HAS_MODEL, "backtest model not present")
class Settlement(AuditHarness):
    """A completed trade is booked. It is settled once the durable account record holds it."""

    def check(self, doc, state, day=DAY):
        (one,) = (s for s in doc["sessions"] if s["tradingDate"] == day)
        (row,) = (t for t in one["trades"] if "settlement" in t)
        s = doc["summary"]
        self.assertEqual(row["settlement"], state)
        self.assertEqual(one["unsettled_trades"], int(state == "UNSETTLED"))
        self.assertEqual(
            (s["booked_trades"], s["settlement_confirmed_trades"], s["unsettled_trades"]),
            (1, int(state == "CONFIRMED"), int(state == "UNSETTLED")),
        )
        text = "\n".join(drift_audit.section(doc))
        self.assertEqual("unsettled 1, a HOLD followed" in text, state == "UNSETTLED")
        self.assertNotIn(schema.MASK, schema.sanitize_text(text))

    def test_plain_log_evidence(self):
        restart = start_lines(DAY, f"{DAY} 12:30:00.000", build="v48")
        pending = restart.replace("recovery required=False", f"recovery required=True FPS1_{GUID} {DAY}")
        fault = "additional safety fault: trade cash or cleanup unconfirmed for 60 seconds"

        def at(stamp, text):
            return f"{DAY} {stamp} {text}\r\n"

        for lines, state in (
            ("", "UNPROVEN"),
            (at("09:49:08.700", FAILED), "UNSETTLED"),
            (at("09:50:09.073", fault), "UNSETTLED"),
            (at("09:49:08.700", CLEARED), "CONFIRMED"),
            # The marker decides. An earlier or a later HOLD is another matter.
            (at("09:49:08.700", CLEARED.replace("trading", "HOLD: feed lost")), "CONFIRMED"),
            (at("09:49:08.700", CLEARED) + at("10:30:00.000", "HOLD: feed lost"), "CONFIRMED"),
            # After a failed commit only a start that reads a clean record counts.
            (at("09:49:08.700", FAILED) + restart, "CONFIRMED"),
            (at("09:49:08.700", FAILED) + pending, "UNSETTLED"),
            (at("09:49:08.700", FAILED) + restart.replace("stateOk=True", "stateOk=False"), "UNSETTLED"),
        ):
            self.fresh()
            self.snapshot(first_trade("v47") + lines)
            self.check(self.audit(), state)

    def test_wire_events_alone(self):
        sold = trade(DAY, "09:00:00.4", "09:49:20", "VORB", "SHORT", 28028, 28128, 5, 400, 500)
        for day, stamp, state in (
            (DAY, "09:49:20", "UNSETTLED"),  # Whole seconds hide which came first.
            (DAY, "09:50:30", "UNSETTLED"),
            (DAY, "09:30:00", "UNPROVEN"),
            ("2026-12-22", "09:50:30", "UNPROVEN"),
        ):
            self.fresh()
            hold = event("safety_event", day, stamp, kind="HOLD", detail="SafetyFault")
            # The day's closing record says nothing about the marker of one trade.
            self.check(self.audit(sold, hold, closed(DAY)), state)

    def test_the_failed_commit_of_22_december(self):
        """That exit from the log to the report, with synthetic order numbers and prices."""
        day, log = "2026-12-22", self.snapshots / "lane-a_FastEval50K.log"
        rows = [
            ("09:00:00.208", f"recovery marker installed for FPS1_{GUID}, entry cutoff CT {day}T10:30:00"),
            ("11:15:00.223", f"exit (scheduled CT deadline {day}T11:15:00) waiting for ownership or platform recovery"),
            ("11:15:00.272", "waiting: " + trade(day, "09:00:00.4", "11:15:00", "VORB", "SHORT", 28028, 28050, 5, 400, 500, reason="FPX")),
            ("11:15:00.340", FAILED),
            ("11:15:00.341", "waiting: " + event("safety_event", day, "11:15:00", kind="HOLD", detail="SafetyFault")),
            ("11:16:02.745", "additional safety fault: trade cash or cleanup unconfirmed for 60 seconds"),
            ("11:16:02.746", "waiting: " + event("safety_event", day, "11:16:02", kind="HOLD", detail="Cash")),
            *((f"{at}:00.120", "waiting: " + blocked(day, f"{at}:00", "VBreak2", "SHORT", "Reserved")) for at in ("11:30", "12:00", "12:30", "13:00")),
        ]  # fmt: skip
        log.write_text(
            start_lines(day, "2026-12-21 17:02:32.257")
            + "".join(f"{day} {stamp} {text}\r\n" for stamp, text in rows)
        )
        source = ("--strategy-log", log, "--firm", "lucid", "--alias", "lane-a", "--bot", "FastEval50K")
        self.assertEqual(self.ingest(*source)["rejected"], 0)
        doc = self.audit()
        self.check(doc, "UNSETTLED", day)
        store.write_private(self.state / "drift_latest.json", json.dumps(doc).encode())
        report = self.report()
        self.assertEqual((report["counts"]["trades"], report["drift"]["summary"]["unsettled_trades"]), (1, 1))
        self.assertEqual(report["ops"]["safety"], {"HOLD": 3, "RECOVERY": 1})
        self.assertEqual(report["ops"]["unresolved_recoveries"], 1)
        self.assertEqual(report["blocked"]["by_reason"], {"Reserved": 4})
        text = self.report(md=True)
        for part in (
            "Booked trades 1 · durable settlement confirmed 0 · unsettled 1 · unproven 0",
            f"- {day} lane-a unsettled 1, a HOLD followed and no line cleared the recovery marker",
        ):
            self.assertIn(part, text)
        self.assertNotIn(schema.MASK, text)
        for private in (GUID, ORDER, str(self.root)):
            self.assertNotIn(private, text + json.dumps(report) + self.mirror.read_text())
        # The next start reads a clean record, so the trade has settled after all.
        with log.open("a") as out:
            out.write(start_lines(day, f"{day} 16:05:00.000", build="v48"))
        self.assertEqual(self.ingest(*source)["rejected"], 0)
        self.check(self.audit(), "CONFIRMED", day)


class Sizing(unittest.TestCase):
    """Order sizes against values worked out by hand from the strategy sources."""

    YARD = 555.625

    def size(
        self,
        bot,
        kind=2,
        side=-1,
        stop=400,
        target=500,
        x=0.0,
        floor=-2000.0,
        today=0.0,
        entries=0,
        **settings,
    ):
        cfg = {**drift_audit.COMMON, **drift_audit.PRESETS[bot], **settings}
        return drift_audit.size(cfg, kind, side, self.YARD, stop, target, x, floor, today, entries)

    def test_eval(self):
        # Room 2000 over 166.6875 points at $2 allows 5, and VBreak2 over 111.125 points allows 8.
        self.assertEqual(self.size("FastEval50K"), (5, 400, 500))
        self.assertEqual(self.size("FastEval50K", MaxMicros=1), (1, 400, 500))
        self.assertEqual(self.size("FastEval50K", 3, 1), (8, 177, 457))
        self.assertEqual(self.size("FastEval50K", 3, -1), (8, 390, 130))
        # Today's live order: room 1799 at a yardstick of 529.75 sells 5 with 400 and 1200 ticks.
        with patch.object(self, "YARD", 529.75, create=True):
            self.assertEqual(self.size("FastEval50K", target=1200, x=-201.0), (5, 400, 1200))
        # Close to the goal the target is what is missing: (3025 - 2900 + 4) / 4 points.
        self.assertEqual(self.size("FastEval50K", x=2900.0, floor=100.0, MaxMicros=2), (2, 400, 129))
        self.assertIsNone(self.size("FastEval50K", x=-1700.0))

    def test_mffu_eval(self):
        bot = "FastEval50K_MFFU"
        # A quarter of the room is $500 at risk: 2 at $200, 5 at $88.50. The $875 daily cap allows 6 and 15.
        self.assertEqual(self.size(bot), (2, 400, 500))
        self.assertEqual(self.size(bot, 3, 1), (5, 177, 354))
        self.assertEqual(self.size(bot, 3, 1, today=600.0), (4, 177, 142))
        self.assertIsNone(self.size(bot, 3, 1, today=650.0))  # DailyEntryStop
        self.assertIsNone(self.size(bot, 3, 1, today=649.0, entries=1))  # One entry per slot
        with patch.dict(drift_audit.MFFU, stop=900.0):
            self.assertIsNone(self.size(bot, 3, 1, today=730.0))  # Less than $150 below the cap
        self.assertEqual(self.size(bot, x=3040.0, floor=100.0), (1, 400, 54))
        # One micro is allowed up to 35% of the room.
        self.assertEqual(self.size(bot, x=-1400.0), (1, 400, 500))
        self.assertIsNone(self.size(bot, x=-1450.0))

    def test_funded_presets(self):
        for bot in ("FastFunded50K", "FastFunded50K_MFFU"):
            # 7.5% of 2000 buys no VORB contract at $200. One is allowed because $200 is within 20%.
            self.assertEqual(self.size(bot), (1, 400, 500))
            self.assertEqual(self.size(bot, target=1200), (1, 400, 800))
            self.assertIsNone(self.size(bot, x=-1100.0))
            # VBreak2 risks $88.50. The share rises from 7.5% to 10% once the floor locks at +100.
            self.assertEqual(self.size(bot, 3, 1, x=2600.0, floor=99.0), (2, 177, 354))
            self.assertEqual(self.size(bot, 3, 1, x=3000.0, floor=100.0), (3, 177, 354))
            self.assertEqual(self.size(bot, 3, 1, x=3000.0, floor=99.0), (2, 177, 354))
            self.assertIsNone(self.size(bot, 3, 1, x=-1820.0))
        self.assertIsNone(self.size("FastFunded50K", 3, 1, today=300.0))
        self.assertEqual(self.size("FastFunded50K", 3, 1, today=299.0), (1, 177, 354))
        self.assertEqual(self.size("FastFunded50K_MFFU", 3, 1, today=900.0), (1, 177, 354))
        self.assertEqual(self.size("FastFunded50K", 3, 1, x=9000.0, floor=100.0), (10, 177, 354))

    def test_regime_limits(self):
        # Missing values, zero fills, and < 3 fills never trip calibrated regimes.
        self.assertEqual(drift_audit.regime(None, 0), "NO_DATA")
        self.assertEqual(drift_audit.regime(None, 30), "NO_DATA")
        self.assertEqual(drift_audit.regime(50.0, 0), "NO_DATA")
        for n in (1, 2):
            for val in (-16.0, 0.0, 72.0):
                self.assertEqual(drift_audit.regime(val, n, kind="overall"), "TOO_FEW")
                self.assertEqual(drift_audit.regime(val, n, kind="vorb_entry"), "TOO_FEW")

        # Invalid kinds and invalid/negative/bool fill counts fail closed.
        for bad_n in (-1, True, False, 3.0):
            with self.assertRaises(ValueError):
                drift_audit.regime(5.0, bad_n)
        for bad_n in (-1, 0, 2, True, 5.0):
            with self.assertRaises(ValueError):
                drift_audit.slippage_limits(bad_n)
        with self.assertRaises(ValueError):
            drift_audit.slippage_limits(10, kind="vbreak2")
        with self.assertRaises(ValueError):
            drift_audit.regime(5.0, 1, kind="vbreak2")

        # Exact anchor rows, linear interpolation, and 30+ clamping for both kinds.
        self.assertEqual(drift_audit.slippage_limits(3, kind="overall"), (21.0, 47.0))
        self.assertEqual(drift_audit.slippage_limits(4, kind="overall"), (18.5, 39.0))
        self.assertEqual(drift_audit.slippage_limits(15, kind="overall"), (11.5, 16.0))
        self.assertEqual(drift_audit.slippage_limits(29, kind="overall"), (9.1, 11.2))
        self.assertEqual(drift_audit.slippage_limits(30, kind="overall"), (9.0, 11.0))
        self.assertEqual(drift_audit.slippage_limits(60, kind="overall"), (9.0, 11.0))
        self.assertEqual(drift_audit.slippage_limits(3, kind="vorb_entry"), (27.0, 49.0))
        self.assertEqual(drift_audit.slippage_limits(4, kind="vorb_entry"), (26.0, 42.5))
        self.assertEqual(drift_audit.slippage_limits(30, kind="vorb_entry"), (14.0, 17.0))
        self.assertEqual(drift_audit.slippage_limits(50, kind="vorb_entry"), (14.0, 17.0))

        # Exact p95 / p99 boundary classification and favorable negative/zero slippage.
        for kind, n, p95, p99 in (
            ("overall", 3, 21.0, 47.0),
            ("overall", 10, 13.0, 19.0),
            ("overall", 30, 9.0, 11.0),
            ("vorb_entry", 3, 27.0, 49.0),
            ("vorb_entry", 30, 14.0, 17.0),
        ):
            self.assertEqual(drift_audit.regime(-16.0, n, kind=kind), "NORMAL")
            self.assertEqual(drift_audit.regime(0.0, n, kind=kind), "NORMAL")
            self.assertEqual(drift_audit.regime(p95, n, kind=kind), "NORMAL")
            self.assertEqual(drift_audit.regime(p95 + 0.01, n, kind=kind), "WATCH")
            self.assertEqual(drift_audit.regime(p99, n, kind=kind), "WATCH")
            self.assertEqual(drift_audit.regime(p99 + 0.01, n, kind=kind), "ACT")

    def test_summary_regimes_and_trailing_window(self):
        def fill(slot, entry, leave):
            keys = (
                "feeDriftUSD",
                "totalModelDriftUSD",
                "entrySlipUSD",
                "exitSlipUSD",
                "pathResidualUSD",
            )
            total = (entry or 0) + (leave or 0) if entry is not None else None
            return {"slot": slot, "status": "MATCHED", "flags": [], "pathDivergence": False, "entryVsNextOpenTicks": entry,
                    "exitVsExpectedTicks": leave, "totalSlipTicks": total, **dict.fromkeys(keys, 1.0)}  # fmt: skip

        old, new = (
            [fill("VORB", 0.0, 0.0)] * 30,
            [fill("VORB", 12.0, None)] * 10 + [fill("VBreak2", 30.0, 2.0)] * 20,
        )
        s = drift_audit.summarize([{"flags": [], "twin_audited": True, "trades": old + new}])
        self.assertEqual(
            (s["fills"], s["vorb_fills"], s["vbreak2_fills"], s["vorb_entry_measured"], s["vbreak2_entry_measured"], s["total_slip_measured"]),
            (60, 40, 20, 40, 20, 50),
        )
        self.assertAlmostEqual(s["mean_vorb_entry_ticks"], 3.0)
        self.assertAlmostEqual(s["mean_vbreak2_entry_ticks"], 30.0)
        self.assertEqual((s["vorb_entry_regime"], s["overall_slip_regime"]), ("NORMAL", "ACT"))
        # Complete round trips exclude the 10 rows with missing exitVsExpectedTicks (640 / 50 = 12.8).
        self.assertAlmostEqual(s["mean_total_ticks"], 640 / 50)
        self.assertAlmostEqual(s["mean_exit_ticks"], 0.8)
        tail = s["trailing_30"]
        self.assertEqual(
            (tail["fills"], tail["vorb_entry_measured"], tail["total_slip_measured"], tail["vorb_entry_regime"], tail["overall_slip_regime"]),
            (30, 10, 20, "NORMAL", "ACT"),
        )
        self.assertEqual(drift_audit.summarize([])["parity_status"], "OK")

        # B1 guard: 29 complete round trips at +10.5 plus 1 missing-exit fill stays at total_slip_measured=29
        # (WATCH under n=29 p99=11.2) and MUST NOT activate the >=30 economic DRIFT_PAUSE gate, even after select() on legacy docs!
        incomplete_30 = [fill("VBreak2", 10.5, 0.0)] * 29 + [fill("VBreak2", 10.5, None)]
        legacy_doc = {
            "schema": drift_audit.DOCUMENT,
            "scope": {"from": "2026-12-22", "through": "2026-12-22"},
            "bars": {},
            "problem": None,
            "incomplete_trades": 0,
            "unread_logs": 0,
            "summary": {"fills": 30, "mean_total_ticks": 10.5, "overall_slip_regime": "PAUSE"},
            "sessions": [{"tradingDate": "2026-12-22", "firm": "lucid", "bot": "FastEval50K", "flags": [], "twin_audited": True, "trades": incomplete_30}],
        }
        recomputed = drift_audit.select(legacy_doc)
        rs = recomputed["summary"]
        self.assertEqual((rs["fills"], rs["total_slip_measured"], rs["overall_slip_regime"]), (30, 29, "WATCH"))
        self.assertAlmostEqual(rs["mean_total_ticks"], 10.5)
        import report as rep_mod
        recs = rep_mod.recommendations(
            rep_mod.execution([], 0.5),
            rep_mod.performance([], [], 0, 0.5),
            rep_mod.blocked_attribution([]),
            rep_mod.operations([], [], []),
            {},
            0.4,
            recomputed,
        )
        self.assertFalse({"DRIFT_PAUSE", "DRIFT_STOP", "VORB_SLIP_WARN"} & {r["flag"] for r in recs})


@unittest.skipUnless(HAS_MODEL, "backtest model not present")
class OtherBots(AuditHarness):
    """The funded and MFFU strategies through the same scripted sessions."""

    def test_each_bot_matches_its_own_sizing(self):
        day, vbreak = "2026-12-23", ("11:30:00.4", "12:10:20", "VBreak2", "LONG", 28260, 28348.5)
        for bot, qty, target, out in (
            ("FastFunded50K", 1, 354, 28348.5),
            ("FastFunded50K_MFFU", 1, 354, 28348.5),
            ("FastEval50K_MFFU", 5, 354, 28348.5),
        ):
            self.fresh()
            entry = trade(day, *vbreak[:5], out, qty, 177, target, reason="ProfitTarget", bot=bot)
            doc = self.audit(entry, closed(day, bot=bot))
            row = self.only(doc)
            self.assertEqual(
                (row["status"], row["flags"], doc["summary"]["parity_status"]),
                ("MATCHED", [], "OK"),
                bot,
            )
            self.assertEqual(
                (row["twinQty"], row["twinTargetTicks"], row["twinExitPrice"]), (qty, target, out)
            )
            self.assertEqual((row["totalModelDriftUSD"], row["pathResidualUSD"]), (qty, 0))

    def test_locked_floor_and_logged_preset(self):
        """A funded balance above the lock risks 10%, and the log can name another preset."""
        day, bot = "2026-12-23", "FastFunded50K"
        log = start_lines(day, "2026-12-22 17:02:32.256", 40, "v8", bot, x=3000, floor=100)
        entry = trade(
            day,
            "11:30:00.4",
            "12:10:20",
            "VBreak2",
            "LONG",
            28260,
            28348.5,
            3,
            177,
            354,
            reason="ProfitTarget",
            bot=bot,
            room=2900,
        )
        for version, status in ((11, "OK"), (10, "OK"), (7, None)):
            self.fresh()
            self.snapshot(
                log.replace(
                    "CashOnlyEntryPerMicro=0.5",
                    f"CashOnlyEntryPerMicro=0.5, FundedVersion={version}, FundedMargin=100",
                ),
                f"lane-a_{bot}.log",
            )
            doc = self.audit(entry)
            one = doc["sessions"][0]
            self.assertEqual((one["settings"]["FundedVersion"], one["start"]["room"]), (version, 2900))
            self.assertEqual(one["bar_status"], "COMPLETE" if status else "UNSUPPORTED_BOT")
            self.assertEqual(self.only(doc).get("twinQty"), 3 if status else None)

    def test_starting_balance_sources(self):
        """The session log, then the day's own closing record, then the previous one, then the first trade."""
        day, who = "2026-12-23", ("lane-a", "FastEval50K")

        def start(*lines, log=None):
            self.fresh()
            if log:
                self.snapshot(log, "lane-a_FastEval50K.log")
            with closing(store.connect()) as db, db:
                for text in lines:
                    store.insert(db, schema.parse_line(text, {"firm": "lucid", "alias": "lane-a"}))
            with closing(store.connect(readonly=True)) as db:
                evidence = drift_audit.Evidence(db)
            return evidence.start(day, who, evidence.trades)

        buy = trade(
            day, "11:30:00.4", "12:10:20", "VBreak2", "LONG", 28260, 28374.25, 8, 177, 457, room=1799
        )
        log = start_lines(day, "2026-12-22 17:02:32.256", x=-201)
        self.assertEqual(start(buy, closed(day, x=5), log=log), (-201, -2000, "session_log"))
        self.assertEqual(start(closed(day, x=-201, today=55)), (-201, -2000, "session_eod"))
        self.assertEqual(start(closed("2026-12-22", x=500, today=400)), (900, -1100, "previous_eod"))
        self.assertEqual(start(closed("2026-12-22", x=2500, today=100)), (2600, 100, "previous_eod"))
        self.assertEqual(start(buy), (-201, -2000, "first_trade_room"))
        self.assertEqual(start(), (0, -2000, "default"))


@unittest.skipUnless(HAS_MODEL, "backtest model not present")
class ModelParity(unittest.TestCase):
    """Compare 200 generated sessions with both reference simulators and their own bar loader."""

    @classmethod
    def setUpClass(cls):
        cls.root = Path(cls.enterClassContext(tempfile.TemporaryDirectory()))
        (cls.root / "ctx").mkdir()
        patterns = [SCRIPTS[f"2026-12-{day}"] for day in (29, 21, 22, 29, 23)]
        frame = pd.concat(
            [session(day, i, *patterns[i % len(patterns)]) for i, day in enumerate(pd.bdate_range("2025-06-02", periods=330))],
            ignore_index=True,
        )
        frame.to_parquet(cls.root / "MNQ.parquet", index=False)
        cls.twin = drift_audit.Twin(frame)
        cls.model, cls.funded = drift_audit.load_model()
        d = cls.twin.data
        cls.arrays = [d[k] for k in "OHLC"]
        cls.yard, cls.first, cls.signals = (
            np.array(cls.twin.yard),
            np.array(cls.twin.first),
            np.array(cls.twin.signals),
        )
        cls.last = len(cls.twin.days)
        cls.start = cls.last - 200

    def by_day(self, log, column=0):
        days = {}
        for row in log:
            days.setdefault(int(row[column]), []).append(row)
        return days

    def test_loads_the_right_files_and_writes_nothing_beside_them(self):
        for module, name in ((self.model, "twin"), (self.funded, "funded")):
            self.assertEqual(Path(module.__file__), Path(drift_audit.MODEL) / f"{name}.py")
        self.assertTrue(any(CACHE.rglob("*.nbi")))
        self.assertNotIn(drift_audit.MODEL, sys.path)

    def test_matrix_equals_the_model_cache(self):
        with patch.multiple(self.model.SV, FP=self.root, BARS=str(self.root / "%s.parquet")):
            known = self.model.SV.raw("MNQ")
        for key in ("O", "H", "L", "C", "V", "ref", "days"):
            np.testing.assert_array_equal(self.twin.data[key], known[key], key)

    def test_eval_replay_equals_twin_run(self):
        log = np.zeros((20000, 15))
        goal = 3025.0
        *_, rows = self.model.run(
            *self.arrays, self.yard, self.first, self.signals, self.start, self.last, 10**9, False, self.model.params(T=goal), log
        )  # fmt: skip
        cfg = {
            **drift_audit.COMMON,
            **drift_audit.PRESETS["FastEval50K"],
            "PassProfit": goal,
            "EnableNight": True,
        }
        days, kinds = self.by_day(log[:rows]), {v: k for k, v in drift_audit.SLOT.items()}
        reasons = {v: k for k, v in drift_audit.REASON.items()}
        number, alive, x, floor, compared = 0, False, 0.0, -2000.0, 0
        for d in range(self.start, self.last):
            if not alive or x - floor < 1000:
                number, alive, x, floor = number + 1, True, 0.0, -2000.0
            # A second account opened the same day is outside a one-session replay.
            known = [
                (int(r[8]), int(r[4]), int(r[5]), *r[[12, 13, 1, 3, 6, 7, 11]])
                for r in days.get(d, [])
                if r[9] == number
            ]
            mine = [
                (kinds[t["slot"]], t["side"], t["qty"], t["stop"], t["target"], t["fill"], t["exitBar"], t["entry"], t["exit"], reasons[t["reason"]])
                for t in self.twin.replay(self.twin.days[d], cfg, x, floor)
            ]  # fmt: skip
            self.assertEqual(mine, known, self.twin.days[d])
            compared += len(known)
            for r in days.get(d, []):
                if int(r[9]) != number:
                    number, floor = int(r[9]), -2000.0
                x = r[10]
                alive = not (x >= goal - 1e-6 or x <= floor + 1)
            if alive:
                floor = max(floor, min(x - 2000, 100.0))
                alive = x - floor >= 60
        self.assertGreater(compared, 150)

    def test_funded_replay_equals_funded_chain(self):
        paths = self.funded.paths(
            *self.arrays, self.yard, self.signals, np.full(len(self.signals), -1, np.int64), np.array([0, 0.2, 0.3, 0.2]), 2.0, 1
        )  # fmt: skip
        log, payouts = np.zeros((20000, 12)), np.zeros((500, 4))
        rows, paid = self.funded.chain(
            self.signals, self.first, paths, self.start, self.last, 0.0, 0.10, 300.0, 0.0, np.array([0, 0, 1, 1], np.int64),
            2.0, 40.0, 100.0, 0, 2000.0, 1, log, payouts,
        )  # fmt: skip
        days, after = self.by_day(log[:rows]), {int(r[0]): r[3] for r in payouts[:paid]}
        cfg = {**drift_audit.COMMON, **drift_audit.PRESETS["FastFunded50K"], "FundedVersion": 10}
        reasons = {v: k for k, v in drift_audit.REASON.items()}
        alive, x, floor, peak, compared = False, 0.0, -2000.0, 0.0, 0
        # funded.py has no limit on the last micro's share of the room. The live strategies do.
        with patch.object(drift_audit, "FUNDED_SINGLE", float("inf")):
            for d in range(self.start, self.last):
                if not alive or x - floor < 400:
                    alive, x, floor, peak = True, 0.0, -2000.0, 0.0
                known = [
                    (int(r[3]), int(r[4]), r[10] * 4, int(r[1]), int(r[2]), r[5], int(r[9]))
                    for r in days.get(d, [])
                ]
                mine = [
                    (t["side"], t["qty"], t["stop"], t["fill"], t["exitBar"], t["side"] * (t["exit"] - t["entry"]), reasons[t["reason"]])
                    for t in self.twin.replay(self.twin.days[d], cfg, x, floor)
                ]  # fmt: skip
                self.assertEqual(mine, known, self.twin.days[d])
                compared += len(known)
                for r in days.get(d, []):
                    x, alive = r[8], r[8] > floor
                if alive:
                    peak = max(peak, x)
                    floor, x = max(floor, min(peak - 2000, 100.0)), after.get(d, x)
        self.assertGreater(compared, 200)


# ---------- report ----------


@unittest.skipUnless(HAS_MODEL, "backtest model not present")
class Report(AuditHarness):
    TITLE = "## Model Drift & Backtest Parity (1-for-1 Fill Audit)"

    def stored(self, *lines, **options):
        doc = self.audit(*lines, **options)
        store.write_private(self.state / "drift_latest.json", json.dumps(doc).encode())
        return doc

    def flags(self, *args):
        return {a["flag"]: a["priority"] for a in self.report(*args)["recommendations"]}

    def test_section_table_and_quiet_flags(self):
        self.assertIn("No readable audit", self.report(md=True))
        self.snapshot(first_trade())
        self.stored(through=DAY)
        text = self.report("--days", "7", "--through", DAY, md=True)
        self.assertLess(text.index("## Live vs model"), text.index(self.TITLE))
        self.assertLess(text.index(self.TITLE), text.index("## Blocked signals"))
        for part in (
            "**Parity OK** · 1 of 1 sessions audited through 2026-12-21 · bars through 2026-12-30T16:00",
            "VORB entry **TOO_FEW** · mean -16.00 ticks (normal +6.9) on 1 measured of 1 fills · last 30 fills TOO_FEW",
            "VBreak2 entry **NO_DATA** · mean — ticks (normal +1.9) on 0 measured of 0 fills · last 30 fills NO_DATA",
            "Round trip **TOO_FEW** · mean -16.00 ticks (normal +3.8) on 1 complete of 1 fills",
            "Live less model +$1.00 · fees +$1.00 · entry slippage +$8.00 · exit slippage +$0.00 · path -$8.00",
            "| 2026-12-21 | lane-a | VORB | SHORT | 1 / 1 | 28,032.00 / 28,028.00 / -16.00 | 28,132.00 / 28,128.00 / +0.00 / StopLoss | 1.00 / 2.00 | -201.00 / -202.00 | +$1.00 | OK |",
        ):
            self.assertIn(part, text)
        self.assertFalse(
            {"MODEL_PARITY_MISMATCH", "DRIFT_STOP", "DRIFT_PAUSE", "VORB_SLIP_WARN"} & set(self.flags())
        )
        # The privacy patterns also match inside ordinary words. None of the fixed text may trip them.
        self.assertNotIn(schema.MASK, text)

    def test_priorities(self):
        self.stored(closed("2026-12-23"))
        self.assertEqual(self.flags()["MODEL_PARITY_MISMATCH"], 1)
        self.assertIn("MISSED_UNEXPLAINED", self.report(md=True))
        # Single-fill sessions stay TOO_FEW regardless of slippage magnitude and emit no slippage alarms.
        for slip in (2, 6, 11, 16):
            self.fresh()
            price = 28028 - slip / 4
            self.stored(
                trade(DAY, "09:00:00.4", "09:49:20", "VORB", "SHORT", price, price + 100, 5, 400, 500),
                closed(DAY),
            )
            flags = self.flags()
            names = ("MODEL_PARITY_MISMATCH", "DRIFT_STOP", "DRIFT_PAUSE", "VORB_SLIP_WARN")
            self.assertEqual({k: flags[k] for k in names if k in flags}, {}, slip)
            self.assertNotIn(schema.MASK, self.report(md=True))

        # Calibrated multi-fill CLI E2E cases through persisted drift JSON -> report.py JSON & Markdown.
        def store_synthetic_drift(trades_spec, trading_day=DAY):
            trades = []
            for idx, (slot, entry_t, exit_t) in enumerate(trades_spec):
                total_t = None if (entry_t is None or exit_t is None) else entry_t + exit_t
                trades.append({
                    "slot": slot, "side": "LONG", "status": "MATCHED", "flags": [], "pathDivergence": False,
                    "source": "telemetry", "settlement": "CONFIRMED", "bot": "FastEval50K", "build": "v48",
                    "liveQty": 5, "twinQty": 5, "liveAvgEntry": 28000.0, "twinEntryOpen": 28000.0,
                    "liveAvgExit": 28050.0, "twinExitPrice": 28050.0, "liveExitReason": "FPX",
                    "entryVsNextOpenTicks": entry_t, "exitVsExpectedTicks": exit_t, "totalSlipTicks": total_t,
                    "liveActualFeeUSD": 5.0, "liveNetActualUSD": 100.0, "twinNetModeledUSD": 100.0,
                    "feeDriftUSD": 0.0, "entrySlipUSD": 0.0, "exitSlipUSD": 0.0, "pathResidualUSD": 0.0,
                    "totalModelDriftUSD": 0.0, "signalBar": f"09:{idx % 60:02d}",
                })
            sess = {
                "tradingDate": trading_day, "firm": "lucid", "alias": "lane-a", "bot": "FastEval50K",
                "bar_status": "COMPLETE", "twin_audited": True, "yardstickMatch": True, "flags": [], "trades": trades,
                "unsettled_trades": 0, "settings": {"MaxMicros": 5},
            }
            doc = drift_audit.rounded({
                "schema": drift_audit.DOCUMENT,
                "scope": {"from": trading_day, "through": trading_day},
                "bars": {"through": f"{trading_day}T16:00"},
                "problem": None, "incomplete_trades": 0, "unread_logs": 0,
                "summary": drift_audit.summarize([sess]),
                "sessions": [sess],
            })
            store.write_private(self.state / "drift_latest.json", json.dumps(doc).encode())
            return doc

        # Exact SPD-081 scenarios and boundary cases (selected window only).
        e2e_cases = [
            # 2 fills -> TOO_FEW, zero alarms
            ([("VORB", 18.0, 2.0)] * 2, "TOO_FEW", "TOO_FEW", {}),
            # 3 fills averaging +12 -> NORMAL (<= 21), zero alarms
            ([("VBreak2", 10.0, 2.0)] * 3, "NO_DATA", "NORMAL", {}),
            # 10 fills averaging +21 -> ACT (> 19), P1 DRIFT_PAUSE
            ([("VBreak2", 19.0, 2.0)] * 10, "NO_DATA", "ACT", {"DRIFT_PAUSE": 1}),
            # 30 fills exact boundaries: +10.0 WATCH (no pause), +10.01 WATCH + economic P1 DRIFT_PAUSE,
            # +12.0 ACT + economic P1 DRIFT_PAUSE, +15.0 economic P1 DRIFT_PAUSE, +15.01 / +16.0 exclusive P1 DRIFT_STOP
            ([("VBreak2", 10.0, 0.0)] * 30, "NO_DATA", "WATCH", {}),
            ([("VBreak2", 10.01, 0.0)] * 30, "NO_DATA", "WATCH", {"DRIFT_PAUSE": 1}),
            ([("VBreak2", 12.0, 0.0)] * 30, "NO_DATA", "ACT", {"DRIFT_PAUSE": 1}),
            ([("VBreak2", 15.0, 0.0)] * 30, "NO_DATA", "ACT", {"DRIFT_PAUSE": 1}),
            ([("VBreak2", 15.01, 0.0)] * 30, "NO_DATA", "ACT", {"DRIFT_STOP": 1}),
            ([("VBreak2", 16.0, 0.0)] * 30, "NO_DATA", "ACT", {"DRIFT_STOP": 1}),
            # Independent VORB entry WATCH (P2 on later fills) and ACT (P1) while overall stays NORMAL
            ([("VORB", 8.5, -5.0)] * 30, "NORMAL", "NORMAL", {"VORB_SLIP_WARN": 2}),
            ([("VORB", 15.0, -10.0)] * 30, "WATCH", "NORMAL", {"VORB_SLIP_WARN": 1}),
            ([("VORB", 18.0, -13.0)] * 30, "ACT", "NORMAL", {"VORB_SLIP_WARN": 1}),
            # Both VORB ACT (P1) and 30+ >15 DRIFT_STOP (P1) independently
            ([("VORB", 18.0, 0.0)] * 30, "ACT", "ACT", {"DRIFT_STOP": 1, "VORB_SLIP_WARN": 1}),
            # B2 floating-point boundary regressions:
            # 1) 6 fills averaging exact 28.6 (6-fill p99=28.6) stays WATCH across fresh audit, JSON round-trip, and select().
            ([("VBreak2", x, 0.0) for x in (68.4, 45.2, 36.0, 16.0, 4.0, 2.0)], "NO_DATA", "WATCH", {}),
            ([("VBreak2", x, 0.0) for x in (68.4, 45.2, 36.0, 16.0, 4.0, 2.06)], "NO_DATA", "ACT", {"DRIFT_PAUSE": 1}),
            # 2) Split-fill thirds (35 2/3, 36 2/3, 36 2/3 entry + 10 2/3 exit -> exact 47.0 == 3-fill p99):
            #    must stay WATCH after drift_audit.rounded() serialization and select() reload (no double-leg rounding drift).
            ([("VBreak2", 35 + 2 / 3, 10 + 2 / 3), ("VBreak2", 36 + 2 / 3, 10 + 2 / 3), ("VBreak2", 36 + 2 / 3, 10 + 2 / 3)], "NO_DATA", "WATCH", {}),
            ([("VBreak2", 35 + 2 / 3, 10 + 2 / 3), ("VBreak2", 36 + 2 / 3, 10 + 2 / 3), ("VBreak2", 37 + 2 / 3, 10 + 2 / 3)], "NO_DATA", "ACT", {"DRIFT_PAUSE": 1}),
        ]
        slip_names = ("DRIFT_STOP", "DRIFT_PAUSE", "VORB_SLIP_WARN")
        for spec, exp_vorb_reg, exp_ov_reg, exp_flags in e2e_cases:
            fresh_doc = store_synthetic_drift(spec)
            self.assertEqual(
                (fresh_doc["summary"]["vorb_entry_regime"], fresh_doc["summary"]["overall_slip_regime"]),
                (exp_vorb_reg, exp_ov_reg),
            )
            rep_json = self.report("--days", "7", "--through", DAY)
            summary = rep_json["drift"]["summary"]
            self.assertEqual((summary["vorb_entry_regime"], summary["overall_slip_regime"]), (exp_vorb_reg, exp_ov_reg))
            got = {r["flag"]: r["priority"] for r in rep_json["recommendations"] if r["flag"] in slip_names}
            self.assertEqual(got, exp_flags, (len(spec), spec[0]))
            if "VORB_SLIP_WARN" in got:
                vorb_rec = next(r for r in rep_json["recommendations"] if r["flag"] == "VORB_SLIP_WARN")
                self.assertEqual(
                    vorb_rec["action"],
                    "VORB entries are outside the normal range, check fill timing and order type.",
                )
            md_text = self.report("--days", "7", "--through", DAY, md=True)
            self.assertIn("(normal +6.9)", md_text)
            self.assertIn("(normal +1.9)", md_text)
            self.assertIn("(normal +3.8)", md_text)
            self.assertNotIn(schema.MASK, md_text)

    def test_filters_recompute_the_totals(self):
        doc = self.stored(
            trade(DAY, "09:00:00.4", "09:49:20", "VORB", "SHORT", 28028, 28128, 5, 400, 500),
            closed(DAY),
            closed("2026-12-23"),
        )
        self.assertEqual(doc["summary"]["parity_status"], "ALERT")
        day = self.report("--days", "7", "--through", DAY)["drift"]
        self.assertEqual(
            (day["summary"]["parity_status"], day["summary"]["fills"], len(day["sessions"])),
            ("OK", 1, 1),
        )
        for args in (("--firm", "mffu"), ("--bot", "FastFunded50K")):
            self.assertEqual(self.report(*args)["drift"]["sessions"], [])
            self.assertNotIn("MODEL_PARITY_MISMATCH", self.flags(*args))

    def test_settlement_follows_the_filters_and_older_documents(self):
        self.assertIn("none is confirmed as settled", self.report(md=True))
        self.snapshot(first_trade() + f"{DAY} 09:49:08.700 {FAILED}\r\n")
        doc = self.stored(closed("2026-12-23"), through="2026-12-30")
        keys = ("booked_trades", "settlement_confirmed_trades", "unsettled_trades")

        def counts(*args):
            return [self.report(*args)["drift"]["summary"][k] for k in keys]

        self.assertEqual(counts(), [1, 0, 1])
        self.assertEqual(counts("--days", "7", "--through", "2026-12-30"), [0, 0, 0])
        self.assertEqual(counts("--firm", "mffu"), [0, 0, 0])
        # An audit stored before settlement was tracked proves nothing about it.
        for one in doc["sessions"]:
            del one["unsettled_trades"]
            for row in one["trades"]:
                row.pop("settlement", None)
        doc["summary"] = {k: v for k, v in doc["summary"].items() if k not in keys}
        store.write_private(self.state / "drift_latest.json", json.dumps(doc).encode())
        self.assertIn("Booked trades 1 · durable settlement confirmed 0 · unsettled 0 · unproven 1", self.report(md=True))
        tokens = private_tokens()
        doc["sessions"][0]["unsettled_trades"] = " ".join(tokens)
        doc["sessions"][0]["trades"][0]["settlement"] = tokens[0]
        store.write_private(self.state / "drift_latest.json", json.dumps(doc).encode())
        for out in (self.report(md=True), json.dumps(self.report())):
            self.assertFalse(any(token in out for token in tokens))

    def test_unreadable_or_hostile_file_never_stops_the_report(self):
        path = self.state / "drift_latest.json"
        doc = self.stored(closed("2026-12-23"))
        for bad in (
            "",
            "{",
            "[]",
            '{"schema":"telemetry.drift.v1"}',
            json.dumps({**doc, "schema": "other"}),
            json.dumps({**doc, "sessions": 5}),
        ):
            path.write_text(bad)
            self.assertIn("No readable audit", self.report(md=True))
        tokens = private_tokens()
        doc["sessions"][0]["alias"] = tokens[0]
        doc["sessions"][0]["trades"][0].update(
            status="MISSED_BLOCKED", reason=" ".join(tokens), flags=[tokens[1]]
        )
        other = self.root / "other.json"
        other.write_text(json.dumps(doc))
        for out in (
            self.report("--drift-json", other, md=True),
            json.dumps(self.report("--drift-json", other)),
        ):
            self.assertFalse(any(token in out for token in tokens))
            self.assertIn(schema.MASK, out)

    def test_long_tables_name_what_they_leave_out(self):
        doc = self.stored(closed("2026-12-23"))
        doc["sessions"][0]["trades"] *= drift_audit.TABLE_ROWS + 7
        text = "\n".join(drift_audit.section(drift_audit.select(doc)))
        self.assertIn("The JSON holds 7 older rows.", text)
        self.assertEqual(text.count("| 2026-12-23 |"), drift_audit.TABLE_ROWS)


# ---------- command line, bar pull and daily sync ----------

FAKE_SSH = """#!/usr/bin/python3
import base64, json, sys
from pathlib import Path
here = Path(__file__).parent
with (here / "calls").open("a") as log:
    log.write(json.dumps(sys.argv[1:]) + "\\n")
script = base64.b64decode(sys.argv[-1].split()[-1]).decode("utf-16le")
name = "bars" if "db\\\\minute" in script else "reply"
if (here / name).exists():
    sys.stdout.buffer.write((here / name).read_bytes())
status = here / (name + ".status")
sys.exit(int(status.read_text()) if status.exists() else 0)
"""


class BarHarness(PullHarness):
    ROW = ("chi1", "lucid", "lane-a", "FastEval50K")

    def setUp(self):
        super().setUp()
        (self.remote / "ssh").write_text(FAKE_SSH)
        self.hist = self.root / "hist.parquet"
        frame = bars("2026-12-07 17:01", 120, 26000, 1000)
        frame.assign(day=date(2026, 12, 8)).to_parquet(self.hist)
        self.env.update(ATS_TELEMETRY_HIST_PARQUET=str(self.hist), NUMBA_CACHE_DIR=str(CACHE))
        self.env["PYTHONUSERBASE"] = (
            site.getuserbase()
        )  # HOME is private here, installed packages are not.
        self.cache = self.state / "bars" / "ncd"
        self.live = self.state / "bars" / "MNQ_live_1m.parquet"

    def send(self, files, **extra):
        coded = {
            k: base64.b64encode(v).decode() if isinstance(v, bytes) else v for k, v in files.items()
        }
        (self.remote / "bars").write_text(json.dumps({"files": coded, **extra}))

    def pull_bars(self, code=0):
        lines = self.invoke("bash", "bars_pull.sh", code=code).splitlines()
        self.assertEqual(len(lines), 1)
        return json.loads(lines[0])


class BarsPull(BarHarness):
    EVENING = "MNQ 12-26/20261207.Last.ncd"
    NEXT = "MNQ 12-26/20261208.Last.ncd"

    def files(self, count=100):
        return {
            self.EVENING: encode(bars("2026-12-07 17:01", 120, 26000, 1000)),
            self.NEXT: encode(bars("2026-12-08 17:01", count, 26000)),
        }

    def test_pull_validate_stitch_and_repeat(self):
        self.rows(
            ("# ssh_alias", "firm", "alias", "bot"), self.ROW, ("chi2", *self.ROW[1:3], "FastFunded50K")
        )
        self.send(self.files())
        first = self.pull_bars()
        self.assertEqual(
            first,
            {"ok": True, "pulled": 2, "skipped": 0, "errors": 0, "bars_through": "2026-12-08T18:40"},
        )
        self.assertEqual(len(pd.read_parquet(self.live)), 220)
        for path in (self.live, self.cache / "MNQ_12-26" / "20261207.Last.ncd"):
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.pull_bars(), {**first, "pulled": 0, "skipped": 2})
        # Only the first mapped host is asked, with the same hardened options as the log pull.
        for argv in self.calls():
            self.assertEqual(argv[:-1], [*SSH_OPTIONS, "chi1"])
            command, encoded = argv[-1].rsplit(" ", 1)
            self.assertEqual(
                command, "powershell.exe -NoLogo -NoProfile -NonInteractive -EncodedCommand"
            )
            self.assertLess(len(argv[-1]), 8000)
            script = base64.b64decode(encoded, validate=True).decode("utf-16le")
            self.assertRegex(script, r"\A& \{\nparam\([\s\S]*\n\} -SinceDate '\d{8}'\Z")

    def test_bad_files_never_replace_good_ones(self):
        self.rows(self.ROW)
        evenings = {d: f"MNQ 12-26/202612{d:02d}.Last.ncd" for d in (7, 8, 9, 10)}
        evenings |= {d: f"MNQ 03-27/202612{d:02d}.Last.ncd" for d in (14, 15, 16)}

        def file(day, count=100):
            old = day == 7
            return encode(
                bars(f"2026-12-{day:02d} 17:01", 120 if old else count, 26000, 1000 if old else 100)
            )

        good = {name: file(day) for day, name in evenings.items()}
        self.send(good)
        self.assertEqual((self.pull_bars()["pulled"], self.pull_bars()["skipped"]), (7, 7))
        bad = {
            8: good[evenings[8]][:-1],  # Cut in transit.
            9: b"\1" * 40,
            10: file(9, 200),  # Another day.
            14: "not base64!",
            15: None,
            16: file(16, 60),  # Valid but less complete.
        }
        self.send({evenings[d]: data for d, data in bad.items()})
        result = self.pull_bars(code=1)
        self.assertEqual((result["pulled"], result["skipped"], result["errors"]), (0, 1, 5))
        self.assertEqual(result["bars_through"], "2026-12-16T18:40")
        paths = {name: self.cache / name.replace(" ", "_") for name in good}
        self.assertEqual({name: path.read_bytes() for name, path in paths.items()}, good)
        # A longer file replaces the cached one, and a good one replaces a copy that went bad.
        paths[evenings[9]].write_bytes(b"\1" * 40)
        self.send({evenings[9]: good[evenings[9]], evenings[16]: file(16, 150)})
        self.assertEqual(
            self.pull_bars(),
            {"ok": True, "pulled": 2, "skipped": 0, "errors": 0, "bars_through": "2026-12-16T19:30"},
        )

    def test_names_cannot_leave_the_cache(self):
        self.rows(self.ROW)
        data = self.files()[self.NEXT]
        names = ["MNQ 12-26/../../x.Last.ncd", "../MNQ 12-26/20261208.Last.ncd", "ES 12-26/20261208.Last.ncd", "MNQ 01-27/20261208.Last.ncd",
                 "MNQ 12-26/20261208.Last.ncd/x", "MNQ 12-26/20261208.Last.ncd\n", "/MNQ 12-26/20261208.Last.ncd", "MNQ 12-26/20261399.Last.ncd"]  # fmt: skip
        self.send(
            {**dict.fromkeys(names, data), "MNQ 12-26/20261212.Last.ncd": b"weekend", self.NEXT: data},
            unread=2,
        )
        result = self.pull_bars(code=1)
        self.assertEqual(
            (result["pulled"], result["skipped"], result["errors"]), (1, 1, len(names) + 2)
        )
        self.assertEqual([p.name for p in self.cache.rglob("*") if p.is_file()], ["20261208.Last.ncd"])

    def test_failed_replies_keep_the_cached_bars(self):
        self.rows(self.ROW)
        self.send(self.files())
        self.pull_bars()
        before = self.live.read_bytes()
        clean = (
            self.remote / "bars"
        ).read_text()  # A dropped connection can still deliver a clean reply.
        for reply, status in ((clean, 255), ("[]", 0), ('{"files":[]}', 0), (clean + " " * 2**24, 0)):
            (self.remote / "bars").write_text(reply)
            (self.remote / "bars.status").write_text(str(status))
            result = self.pull_bars(code=1)
            self.assertEqual((result["ok"], result["pulled"], result["errors"]), (False, 0, 1))
            self.assertEqual(result["bars_through"], "2026-12-08T18:40")
        self.assertEqual(len(self.live.read_bytes()), len(before))

    def test_overlap_failure_keeps_the_previous_series(self):
        self.rows(self.ROW)
        self.send(self.files())
        self.pull_bars()
        before = self.live.read_bytes()
        frame = bars("2026-12-07 17:01", 121, 26001, 1000)
        self.send({self.EVENING: encode(frame)})
        result = self.pull_bars(code=1)
        self.assertEqual((result["pulled"], result["errors"], result["bars_through"]), (1, 1, None))
        self.assertEqual(self.live.read_bytes(), before)

    def test_target_selection(self):
        self.assertEqual(self.invoke("bash", "bars_pull.sh", code=2), "")
        self.rows(("-oProxyCommand=true", *self.ROW[1:]))
        self.assertEqual(self.invoke("bash", "bars_pull.sh", code=2), "")
        self.assertEqual(self.calls(), [])
        self.env["ATS_TELEMETRY_SSH_HOST"] = "named"
        self.send(self.files())
        self.pull_bars()
        self.assertEqual([argv[-2] for argv in self.calls()], ["named"])

    def test_missing_package_is_reported(self):
        self.rows(self.ROW)
        (self.root / "pandas.py").write_text("raise ImportError('private')")
        self.env["PYTHONPATH"] = str(self.root)
        self.assertEqual(self.pull_bars(code=1), {"ok": False, "error": "unavailable"})
        self.assertEqual(self.calls(), [])


@unittest.skipUnless(HAS_MODEL, "backtest model not present")
class Commands(BarHarness):
    """The installed scripts in their own processes, from the pull to the daily report."""

    @classmethod
    def setUpClass(cls):
        # Compile the model once here, so no child process spends its time limit on that.
        cfg = {**drift_audit.COMMON, **drift_audit.PRESETS["FastEval50K"]}
        twin().replay(date.fromisoformat(DAY), cfg, 0, -2000)

    def setUp(self):
        super().setUp()
        self.today = datetime.now(schema.CT).date().isoformat()
        self.snapshots.mkdir()

    def test_audit_command_line(self):
        self.live.parent.mkdir()
        market().to_parquet(self.live)
        log = self.root / "lane-a_v46.log"
        log.write_text(first_trade())
        out = self.root / "out" / "drift.json"
        base = [sys.executable, "-B", "drift_audit.py", "--through", DAY, "--legacy-log", log]
        doc = json.loads(self.invoke(*base, "--days", "all", "--json", "--write-json", out))
        self.assertEqual(json.loads(out.read_text()), doc)
        self.assertEqual(out.stat().st_mode & 0o777, 0o600)
        self.assertEqual(
            (doc["summary"]["parity_status"], doc["summary"]["total_model_drift_usd"]), ("OK", 1)
        )
        self.assertEqual(doc["bars"]["last_complete_session"], "2026-12-30")
        # The audit reads the warehouse and never creates one.
        self.assertFalse(self.db.exists())
        self.assertIn("| 2026-12-21 | lane-a | VORB | SHORT |", self.invoke(*base, "--markdown"))
        for bad in (("--days", "0"), ("--days", "x"), ("--through", "today"), ("--json", "--markdown")):
            self.assertIn(
                "invalid arguments", self.invoke(sys.executable, "-B", "drift_audit.py", *bad, code=2)
            )
        for text in (json.dumps(doc), out.read_text()):
            for private in (GUID, ORDER, str(self.root), "NT8_STATE", "module"):
                self.assertNotIn(private, text)

    def sync(self, code=0):
        self.invoke("bash", "telemetry_sync.sh", code=code)
        self.assertFalse(list(self.state.glob(".sync.*")))
        return (self.state / "reports" / f"{self.today}.md").read_text()

    def test_daily_sync_pulls_bars_then_audits(self):
        self.rows(self.ROW)
        private, public = self.root / "deployment", self.root / "inputs"
        private.mkdir()
        for mode in schema.TRADING_MODES:
            (private / f"deployment_{mode}.json").write_text(json.dumps(deployment_fixture(mode, ["lane-a"])))
        self.env.update(ATS_DEPLOYMENT_DIR=str(private), ATS_EXECUTION_PHYSICS_DIR=str(public))
        (self.remote / "reply").write_text(text_log("HOLD: one"))
        self.send({"MNQ 12-26/20261208.Last.ncd": encode(bars("2026-12-08 17:01", 30, 26000))})
        (self.snapshots / "lane-a_v46.log").write_text(first_trade().replace(DAY, self.today))
        output = self.invoke("bash", "telemetry_sync.sh")
        self.assertIn("skipped_stale_bars", output)
        report = (self.state / "reports" / f"{self.today}.md").read_text()
        self.assertTrue(self.live.is_file())
        doc = json.loads((self.state / "drift_latest.json").read_text())
        self.assertEqual(
            (doc["scope"]["through"], doc["bars"]["through"]), (self.today, "2026-12-08T17:30")
        )
        self.assertEqual([t["status"] for s in doc["sessions"] for t in s["trades"]], ["PENDING"])
        self.assertIn("**Parity OK** · 0 of", report)
        self.assertIn("bars through 2026-12-08T17:30", report)
        for mode in schema.TRADING_MODES:
            self.assertIn(f"{mode} · 0/30", report)
            self.assertFalse((public / f"execution_physics_{mode}.json").exists())
            self.assertFalse((private / f"ready_{mode}.json").exists())
        self.assertNotIn("Incomplete evidence", report)
        self.assertEqual(len(self.calls()), 2)

    def test_daily_sync_without_bars(self):
        self.rows(self.ROW)
        (self.remote / "reply").write_text(text_log("HOLD: one"))
        self.env["ATS_TELEMETRY_BARS_PULL"] = "0"
        self.assertIn("No readable audit", self.sync())
        self.assertEqual(len(self.calls()), 1)
        # A failed bar pull leaves the report and its exit code alone.
        del self.env["ATS_TELEMETRY_BARS_PULL"]
        (self.remote / "bars.status").write_text("255")
        self.assertNotIn("Incomplete evidence", self.sync())
        self.assertEqual(len(self.calls()), 3)
        # A host that just refused the log pull is not asked again, unless it was named.
        (self.remote / "reply.status").write_text("255")
        self.assertIn("Incomplete evidence", self.sync(code=1))
        self.assertEqual(len(self.calls()), 4)
        self.env["ATS_TELEMETRY_SSH_HOST"] = "named"
        self.sync(code=1)
        self.assertIn("named", [argv[-2] for argv in self.calls()[4:]])


# ---------- VPS script and shipped files ----------


class VpsBarsScript(BarHarness):
    SCRIPT = ROOT / "vps_bars_pull.ps1"

    def setUp(self):
        super().setUp()
        self.pwsh, self.shell = powershell(self.root)
        self.shell.update(USERPROFILE=str(self.root / "profile"))
        self.minute = self.root / "profile/Documents/NinjaTrader 8/db/minute"

    def add(self, name, data=b"x" * 40):
        path = self.minute / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return path

    def run_script(self, *cases):
        """Run every case in one PowerShell process. Return (exit code, stdout) pairs."""
        driver = self.root / "driver.ps1"
        driver.write_text(
            """param($Script, $Cases)
            $stdout = [Console]::OpenStandardOutput()
            foreach ($case in ([IO.File]::ReadAllText($Cases) | ConvertFrom-Json -AsHashtable)) {
                & $Script @case
                $mark = [Text.Encoding]::UTF8.GetBytes("@@$LASTEXITCODE@@")
                $stdout.Write($mark, 0, $mark.Length)
            }"""
        )
        command = [
            self.pwsh,
            "-NoProfile",
            "-NonInteractive",
            "-File",
            driver,
            self.SCRIPT,
            self.write_json("cases.json", cases),
        ]
        res = subprocess.run(list(map(str, command)), env=self.shell, capture_output=True, timeout=60)
        self.assertEqual((res.returncode, res.stderr), (0, b""))
        return [(int(code), out) for out, code in re.findall(rb"(?s)(.*?)@@(\d+)@@", res.stdout)]

    def test_selects_only_dated_quarterly_mnq_files(self):
        wanted = {f"MNQ 03-27/2026122{i}.Last.ncd": bytes([i]) * (28 + i) for i in range(3)}
        wanted["MNQ 12-26/20261220.Last.ncd"] = b"old contract" * 3
        for name, data in wanted.items():
            self.add(name, data)
        for name in ("MNQ 01-27", "MNQ 03-27 copy", "ES 03-27", "NQ 03-27", "mnq 06-27"):
            self.add(name + "/20261221.Last.ncd")
        for name in (
            "20261221.Bid.ncd",
            "20261221.Last.ncd.bak",
            "x20261221.Last.ncd",
            "2026122.Last.ncd",
            "20261219.Last.ncd",
        ):
            self.add("MNQ 03-27/" + name)
        self.add("MNQ 06-27/20261221.Last.ncd", b"x" * 27)
        self.add("MNQ 09-27/20261221.Last.ncd", b"x" * (512 * 1024 + 1))
        before = {
            p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.minute.rglob("*") if p.is_file()
        }
        since = {"SinceDate": "20261220"}
        with (self.minute / "MNQ 03-27/20261222.Last.ncd").open("r+b"):  # NinjaTrader holds it open.
            results = self.run_script(
                since,
                {**since, "MaxFiles": 1},
                {**since, "MaxTotalBytes": 60},
                {"SinceDate": "20270101"},
                {"SinceDate": "2026-12-20"},
                {"SinceDate": "20261220' -MaxFiles 9 '"},
                {**since, "MaxFiles": 0},
                {**since, "NtDir": str(self.root / "none")},
            )
        self.assertEqual([code for code, _ in results], [0, 0, 0, 0, 2, 2, 2, 1])
        replies = [json.loads(out) if out else None for _, out in results]
        self.assertEqual({k: base64.b64decode(v) for k, v in replies[0]["files"].items()}, wanted)
        self.assertEqual([list(r) for r in replies[:4]], [["files"]] * 4)
        newest = ["MNQ 03-27/20261222.Last.ncd"]
        self.assertEqual(
            [list(r["files"]) for r in replies[1:4]],
            [newest, [*newest, "MNQ 03-27/20261221.Last.ncd"], []],
        )
        self.assertEqual(replies[4:], [None] * 4)
        self.assertEqual(
            before,
            {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in self.minute.rglob("*") if p.is_file()},
        )

    def test_parses_and_survives_the_wrapper(self):
        self.rows(self.ROW)
        self.send({})
        self.pull_bars()
        sent = self.root / "sent.ps1"
        sent.write_bytes(
            base64.b64decode(self.calls()[0][-1].rsplit(" ", 1)[1]).decode("utf-16le").encode()
        )
        driver = self.root / "parse.ps1"
        driver.write_text(
            """param($Source, $Sent)
            function Read-Code($Path) {
                $tokens = $errors = $null
                [void][Management.Automation.Language.Parser]::ParseFile($Path, [ref]$tokens, [ref]$errors)
                @{ errors = @($errors).Count; tokens = @($tokens | Where-Object Kind -NotIn Comment, NewLine, EndOfInput) }
            }
            $full = Read-Code $Source
            $wire = Read-Code $Sent
            # Windows PowerShell 5.1 cannot parse these operators.
            $newer = 'QuestionMark', 'QuestionQuestion', 'QuestionQuestionEquals', 'QuestionDot', 'QuestionLBracket', 'AndAnd', 'OrOr'
            @{
                errors = $full.errors + $wire.errors
                newer = @($full.tokens | Where-Object { "$($_.Kind)" -in $newer }).Count
                full = @($full.tokens | ForEach-Object Text)
                sent = @($wire.tokens | ForEach-Object Text)
            } | ConvertTo-Json -Compress"""
        )
        command = [self.pwsh, "-NoProfile", "-NonInteractive", "-File", driver, self.SCRIPT, sent]
        res = subprocess.run(list(map(str, command)), env=self.shell, capture_output=True, timeout=60)
        result = json.loads(res.stdout)
        self.assertEqual((result["errors"], result["newer"]), (0, 0))
        self.assertEqual(result["sent"][:-2], ["&", "{", *result["full"], "}"])
        self.assertEqual(result["sent"][-2], "-SinceDate")


class ShippedFiles(unittest.TestCase):
    def test_vps_script_is_read_only(self):
        source = (ROOT / "vps_bars_pull.ps1").read_text(encoding="ascii")
        for part in (
            "[IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete",
            "[IO.FileMode]::Open, [IO.FileAccess]::Read, $share",
            "finally { if ($stream) { $stream.Dispose() } }",
            "'^MNQ (03|06|09|12)-\\d\\d$'",
            "'^\\d{8}\\.Last\\.ncd$'",
            "Join-Path $NtDir 'db\\minute'",
        ):
            self.assertIn(part, source)
        code = re.sub(r"(?s)<#.*?#>", "", source)
        self.assertNotRegex(
            code,
            r"(?i)\b(Set|Add|Out|New|Remove|Move|Copy|Rename|Clear|Start|Stop|Invoke)-\w+|WriteAll|FileMode\]::(?!Open\b)|FileAccess\]::(?!Read\b)|\bReadAll",
        )

    def test_no_private_values_in_shipped_files(self):
        """User folders, addresses, account names, GUIDs, hashes and mail names stay out of the code."""
        private = re.compile(
            r"/(?:home|Users)/\w|Users\\+\w|(?:\d{1,3}\.){3}\d{1,3}|\b(?:LTE|LTTWB|DEMO|Sim)-?\d|[\w.+-]+@\w+\.\w"
            r"|[0-9a-f]{8}-[0-9a-f]{4}-|[0-9a-f]{32}"
        )
        for name in (
            "macro_calendar.py",
            "ncd_bars.py",
            "drift_audit.py",
            "report.py",
            "bars_pull.sh",
            "vps_bars_pull.ps1",
            "telemetry_sync.sh",
            "tests/test_drift_audit.py",
        ):
            self.assertEqual(private.findall((ROOT / name).read_text()), [], name)


class BuildAndPhysicsTests(unittest.TestCase):
    def test_fpx_exit_requires_original_reason_and_matching_bar(self):
        day = "2026-12-29"
        line = trade(day, "09:00:00", "11:15:00", "VORB", "LONG", 28000, 28009.5, 2, 400, 500, reason="FPX")
        live = schema.parse_line(line, {"firm": "lucid", "alias": "lane-a"})
        live.update(source="telemetry", entry=utc(day, "09:00:00"), exit=utc(day, "11:15:00"), entryBar=961)
        model = dict(
            slot="VORB", side=1, qty=2, stop=400, target=500, room=2000, decided=960, fill=961,
            signal=28000, entry=28000, exitBar=1096, exit=28010, reason="FPX", fee=4, net=36,
        )
        for reason, other, bar, expected in (
            ("FPX", "FPX", 1095, 2),
            ("FPX", "FPX", 1097, 2),
            ("FPX", "FPX", 1098, 0),
            ("FPX", "StopLoss", 1096, 0),
            ("SessionClose", "FPX", 1096, 0),
            ("ProfitTarget", "ProfitTarget", 1096, 0),
        ):
            with self.subTest(reason=reason, other=other, bar=bar):
                row = drift_audit.matched(dict(live, exitReason=reason, exitBar=bar), dict(model, reason=other))
                self.assertEqual((row["exitSlipTicks"], row["exitVsExpectedTicks"]), (0, expected))
                self.assertEqual((row["exitSlipUSD"], row["pathResidualUSD"]), (expected, expected - 2))

    def test_fpx_comparison_enters_the_published_batch_when_window_shifts(self):
        trade = dict(status="MATCHED", build="v48", settlement="CONFIRMED", slot="VORB",
                     signalBar="09:00", liveQty=5, liveExitReason="FPX", twinExitReason="FPX",
                     exitVsExpectedTicks=0, exitSlipTicks=0)
        sessions = [{"tradingDate": f"2027-01-{day:02}", "trades": [dict(trade)]} for day in range(1, 32)]
        sessions[-1]["trades"][0]["exitVsExpectedTicks"] = 2
        for start, mean in ((0, 0), (1, 2 / 30)):
            with self.subTest(start=start):
                physics = drift_audit.build_execution_physics({"sessions": sessions[start:]})
                exits = physics["leg_slippage_ticks"]["exit"]
                self.assertEqual((exits["n"], exits["mean"]), (30, mean))
                self.assertEqual(physics["slot_strata"]["VORB"]["exit_slip_ticks"], exits)

    def test_physics_prefers_finite_exit_comparison_including_zero(self):
        sessions = []
        for i, value in enumerate((0.0, 2.0, None, float("nan"), float("inf"))):
            row = dict(status="MATCHED", build="v48", settlement="CONFIRMED", slot="VORB",
                       signalBar="09:00", liveQty=2, exitVsExpectedTicks=value, exitSlipTicks=10)
            sessions.append({"tradingDate": f"2027-01-0{i + 1}", "trades": [row]})
        physics = drift_audit.build_execution_physics(
            {"sessions": sessions}, batch_size=5, min_required=5, min_slot_required=2,
        )
        exits = physics["leg_slippage_ticks"]["exit"]
        self.assertEqual((exits["n"], exits["mean"], exits["p50"]), (3, 4.0, 2.0))
        self.assertEqual(physics["slot_strata"]["VORB"]["exit_slip_ticks"], exits)

    def test_live_fields_emits_build_and_physics_is_outcome_blind(self):
        base_trade = {
            "slot": "VORB", "side": "SHORT", "source": "telemetry", "build": "v48",
            "entrySignal": "FPS1", "settlement": "CONFIRMED",
            "entry": datetime(2026, 12, 28, 9, 0, 1, tzinfo=schema.CT),
            "exit": datetime(2026, 12, 28, 11, 15, 0, tzinfo=schema.CT),
            "qtyFilled": 5, "qtyRequested": 5, "fillCount": 1, "stopTicks": 400.0,
            "targetTicks": 1200.0, "roomBefore": 2000.0, "avgEntryPrice": 27000.0,
            "expectedExitPrice": 26950.0, "avgExitPrice": 26950.25, "exitReason": "FPX",
            "actualFeeUSD": 5.0, "modeledFeeUSD": 10.0, "netActualUSD": 495.0,
            "netModeledUSD": 490.0, "signalPrice": 26999.5, "entrySlipTicks": 2.0,
            "exitSlipTicks": 1.0,
        }
        lf = drift_audit.live_fields(base_trade)
        self.assertEqual(lf["build"], "v48")

        def make_doc(n_signals, add_synced_dup=False):
            sessions = []
            for i in range(n_signals):
                day_str = (date(2026, 12, 28) + timedelta(days=i)).isoformat()
                slot = "VORB" if i < 15 else "VBreak2"
                qty = 5 if i < 15 else 10
                tr = {
                    "status": "MATCHED", "settlement": "CONFIRMED", "build": "v48",
                    "slot": slot, "signalBar": "09:00" if slot == "VORB" else "11:30", "liveQty": qty,
                    "entryVsNextOpenTicks": 2.0, "exitSlipTicks": 1.0,
                    "liveExitReason": "FPX", "liveActualFeeUSD": float(qty),
                    "liveNetActualUSD": 500.0, "side": "LONG",
                    "entryDispatchMs": {"barToSub": 12.0, "total": 7.0},
                    "submitToFillMs": 450.0, "barCloseToFillMs": 530.0,
                    "clockOffsetMinMs": -25.0, "clockOffsetMaxMs": 20.0, "clockOffsetBoundMs": 25.0,
                }
                sessions.append({"alias": "lane-a", "tradingDate": day_str, "trades": [tr]})
                if add_synced_dup and i == 0:
                    sessions.append({"alias": "lane-b", "tradingDate": day_str, "trades": [dict(tr)]})
            return {"sessions": sessions}

        p29 = drift_audit.build_execution_physics(make_doc(29, add_synced_dup=True))
        self.assertEqual(p29["schema_version"], "execution_physics.v1")
        self.assertEqual(p29["v48_distinct_trades"], 0)
        self.assertEqual(p29["status"], "UNCALIBRATED")
        self.assertEqual(p29["latency_ms"], {})
        self.assertEqual(p29["size_strata"]["6-19"]["total_contracts"], 0)
        self.assertIsNone(p29["mean_verified_rt_fee_usd"])

        p30 = drift_audit.build_execution_physics(make_doc(30, add_synced_dup=True))
        self.assertEqual(p30["v48_distinct_trades"], 30)
        self.assertEqual(p30["status"], "CALIBRATED")
        self.assertEqual(set(p30["leg_slippage_ticks"].keys()), {"entry", "exit"})
        self.assertNotIn("barLag", p30["latency_ms"].get("entry_dispatch", {}))
        self.assertEqual(p30["size_strata"]["6-19"]["distinct_signals"], 16)
        self.assertEqual(p30["size_strata"]["6-19"]["total_contracts"], 160)
        self.assertAlmostEqual(p30["mean_verified_rt_fee_usd"], 1.0)
        for private in ("fillToStopMs", "exitToFillMs", "missingWorkingStops"):
            with self.subTest(field=private), self.assertRaises(ValueError):
                drift_audit._validate_execution_physics({**p30, private: 1})
            latency = p30["latency_ms"]
            extra = {**latency, "fill_latency": {**latency["fill_latency"], private: 1}}
            with self.subTest(field=private), self.assertRaises(ValueError):
                drift_audit._validate_execution_physics({**p30, "latency_ms": extra})
        flat = json.dumps(p30)
        for banned in ("liveNetActualUSD", "netActualUSD", "pnl", "profit", "win_rate", "side", '"stop"', '"target"', '"timed"'):
            self.assertNotIn(banned, flat)

        # Mixed v48+ builds qualify across all four strategy families while pre-v48/v9/v2 are excluded (diagnostic batch_size=4).
        mixed = {"sessions": [
            {"alias": "e1", "tradingDate": "2026-12-28", "bot": "FastEval50K", "trades": [
                {"status": "MATCHED", "settlement": "CONFIRMED", "bot": "FastEval50K", "build": "v48",
                 "slot": "VORB", "signalBar": "09:00", "liveQty": 5, "entryVsNextOpenTicks": 1.0,
                 "exitSlipTicks": 0.5, "liveExitReason": "FPX", "liveActualFeeUSD": 5.0}]},
            {"alias": "e1", "tradingDate": "2026-12-29", "bot": "FastEval50K", "trades": [
                {"status": "MATCHED", "settlement": "CONFIRMED", "bot": "FastEval50K", "build": "v49",
                 "slot": "VORB", "signalBar": "09:00", "liveQty": 5, "entryVsNextOpenTicks": 1.0,
                 "exitSlipTicks": 0.5, "liveExitReason": "FPX", "liveActualFeeUSD": 5.0}]},
            {"alias": "f1", "tradingDate": "2026-12-30", "bot": "FastFunded50K", "trades": [
                {"status": "MATCHED", "settlement": "CONFIRMED", "bot": "FastFunded50K", "build": "v10",
                 "slot": "VORB", "signalBar": "09:00", "liveQty": 3, "entryVsNextOpenTicks": 1.0,
                 "exitSlipTicks": 0.5, "liveExitReason": "FPX", "liveActualFeeUSD": 3.0}]},
            {"alias": "m1", "tradingDate": "2026-12-31", "bot": "FastEval50K_MFFU", "trades": [
                {"status": "MATCHED", "settlement": "CONFIRMED", "bot": "FastEval50K_MFFU", "build": "v3",
                 "slot": "VORB", "signalBar": "09:00", "liveQty": 4, "entryVsNextOpenTicks": 1.0,
                 "exitSlipTicks": 0.5, "liveExitReason": "FPX", "liveActualFeeUSD": 4.0}]},
            {"alias": "old", "tradingDate": "2027-01-04", "bot": "FastEval50K", "trades": [
                {"status": "MATCHED", "settlement": "CONFIRMED", "bot": "FastEval50K", "build": "v47",
                 "slot": "VORB", "signalBar": "09:00", "liveQty": 5, "entryVsNextOpenTicks": 1.0,
                 "exitSlipTicks": 0.5, "liveExitReason": "FPX", "liveActualFeeUSD": 5.0}]},
        ]}
        pmix = drift_audit.build_execution_physics(mixed, min_required=4, min_slot_required=2, min_bucket_required=2, batch_size=4)
        self.assertEqual(pmix["v48_distinct_trades"], 4)
        self.assertEqual(pmix["status"], "CALIBRATED")


def deployment_fixture(deployment_mode, aliases, **changes):
    return {
        "candidate_commit": "a" * 40,
        "registration_sha256": "b" * 64,
        "mode": "incumbent", "locked_params": {},
        "execution_config": {"modify_native_events": False, "max_fills_per_day": 0, "fill_sleeves": []},
        "max_units_per_slot": 1,
        "deployment_mode": deployment_mode,
        "frozen_utc": "2026-12-23T13:00:00Z",
        "calibration_start_utc": "2026-12-28T15:00:00Z",
        "sources": [
            {"firm": "lucid", "alias": alias, "bot": "FastEval50K", "build": "v48"}
            for alias in aliases
        ],
        **changes,
    }


class Spd074And075Tests(unittest.TestCase):
    def test_blocked_signal_filters_and_finite_prices(self):
        day = date(2026, 12, 29)
        moment = drift_audit.moment_of(day, 960)
        base = dict(slot="VORB", side="SHORT", reason="Reserved", cappedQty=0, signalPrice=28028.0)
        skipped = [
            (moment, dict(base, legacy=True)), (moment, dict(base, cappedQty=1)),
            (moment, dict(base, reason="BarGap")), (moment, dict(base, slot="Drill")),
        ]
        self.assertEqual(
            drift_audit.blocked_beside_model(None, day, skipped),
            {"checked": 0, "inModel": 0, "notInModel": 0, "priceDiffTicks": [], "shortenedSkipped": 0},
        )
        model = drift_audit.Twin.__new__(drift_audit.Twin)
        model.index, model.first = {day: 1}, [0, 1, 2, 3]
        model.signals = [(d, 960, 961, 2, side, 400, 500, 0) for d, side in enumerate((1, -1, 1))]
        model.data = {"C": np.full((3, 961), np.nan)}
        rows = [(moment, base), (moment, dict(base, side="LONG")), (moment, dict(base, slot="Night"))]
        self.assertEqual(
            drift_audit.blocked_beside_model(model, day, rows),
            {"checked": 3, "inModel": 1, "notInModel": 2, "priceDiffTicks": [], "shortenedSkipped": 0},
        )
        model.data["C"][1, 960] = 28028
        unknown = [(moment, dict(base, signalPrice=p)) for p in (None, float("inf"))]
        self.assertEqual(drift_audit.blocked_beside_model(model, day, unknown)["priceDiffTicks"], [])

    def test_bargap_side_independent_vorb_and_bucket_scoped_vbreak2(self):
        ev = drift_audit.Evidence.__new__(drift_audit.Evidence)
        ev.blocked = {
            ("2026-12-28", "lucid_e1", "FastEval50K"): [
                # VORB BarGap at 08:35 CT (clock 515) emitted with side LONG must still explain 09:00 SHORT trade.
                (datetime(2026, 12, 28, 8, 35, 1, tzinfo=schema.CT),
                 {"reason": "BarGap", "slot": "VORB", "side": "LONG", "cappedQty": 0, "barMinute": 515}),
                # VBreak2 BarGap on 11:30 bucket (clock 690) must explain 11:30 SHORT, NOT 12:00 SHORT!
                (datetime(2026, 12, 28, 11, 31, 1, tzinfo=schema.CT),
                 {"reason": "BarGap", "slot": "VBreak2", "side": "LONG", "cappedQty": 0, "barMinute": 690}),
            ],
            ("2026-12-29", "lucid_e1", "FastEval50K"): [
                # Session-wide invalid VBreak2 start (barMinute=0) explains any VBreak2 bucket on that session.
                (datetime(2026, 12, 29, 10, 0, 1, tzinfo=schema.CT),
                 {"reason": "BarGap", "slot": "VBreak2", "side": "LONG", "cappedQty": 0, "barMinute": 0}),
            ],
        }
        ev.runs = {}
        ev.safety = {}
        who = ("lucid_e1", "FastEval50K")
        # dec_m 960 = 09:00 CT, 1110 = 11:30 CT, 1140 = 12:00 CT
        self.assertEqual(ev.why_missed("2026-12-28", who, {"slot": "VORB", "side": -1, "decided": 960}), "BarGap")
        self.assertEqual(ev.why_missed("2026-12-28", who, {"slot": "VBreak2", "side": -1, "decided": 1110}), "BarGap")
        self.assertIsNone(ev.why_missed("2026-12-28", who, {"slot": "VBreak2", "side": -1, "decided": 1140}))
        # Session-wide invalid VBreak2 start (barMinute=0) explains any VBreak2 bucket on that session.
        self.assertEqual(ev.why_missed("2026-12-29", who, {"slot": "VBreak2", "side": 1, "decided": 1140}), "BarGap")

        # Fallback without barMinute: stored UTC timestamp (17:35 UTC = 11:35 CT) converts to CT and normalizes to 11:30 bucket (690).
        ev.blocked[("2026-12-30", *who)] = [
            (datetime(2026, 12, 30, 17, 35, 0, tzinfo=timezone.utc),
             {"reason": "BarGap", "slot": "VBreak2", "side": "LONG", "cappedQty": 0, "barMinute": None}),
            (datetime(2026, 12, 30, 14, 40, 0, tzinfo=timezone.utc),
             {"reason": "BarGap", "slot": "VORB", "side": "LONG", "cappedQty": 0, "barMinute": None}),
        ]
        self.assertEqual(ev.why_missed("2026-12-30", who, {"slot": "VBreak2", "side": -1, "decided": 1110}), "BarGap")
        self.assertIsNone(ev.why_missed("2026-12-30", who, {"slot": "VBreak2", "side": -1, "decided": 1140}))
        self.assertEqual(ev.why_missed("2026-12-30", who, {"slot": "VORB", "side": -1, "decided": 960}), "BarGap")

    def test_spd075_future_expired_settings_and_pending_live_log_exclusion(self):
        # Finding 4: future startups & expired runs must NEVER satisfy settings_provenance; minute-0 init must not taint conditional flag.
        ev = drift_audit.Evidence.__new__(drift_audit.Evidence)
        who = ("lucid_e1", "FastEval50K")
        ev.runs = {who: [
            {"from": datetime(2026, 12, 22, 8, 0, 0, tzinfo=schema.CT),
             "until": datetime(2026, 12, 22, 10, 0, 0, tzinfo=schema.CT),
             "settings": {"MaxMicros": 10}},
            {"from": datetime(2026, 12, 22, 11, 0, 0, tzinfo=schema.CT),
             "until": None,
             "settings": {"MaxMicros": 40}},
        ]}
        # At 07:30 CT (before first startup): must NOT borrow future runs[0]!
        cfg_pre, _, logged_pre = ev.settings_provenance(who, datetime(2026, 12, 22, 7, 30, 0, tzinfo=schema.CT))
        self.assertFalse(logged_pre)
        self.assertEqual(cfg_pre["MaxMicros"], drift_audit.PRESETS["FastEval50K"]["MaxMicros"])
        # At 10:30 CT (between expired run and next run): must NOT borrow expired run!
        cfg_gap, _, logged_gap = ev.settings_provenance(who, datetime(2026, 12, 22, 10, 30, 0, tzinfo=schema.CT))
        self.assertFalse(logged_gap)
        self.assertEqual(cfg_gap["MaxMicros"], drift_audit.PRESETS["FastEval50K"]["MaxMicros"])
        # At 11:30 CT (inside active run): logged=True, MaxMicros=40!
        cfg_act, _, logged_act = ev.settings_provenance(who, datetime(2026, 12, 22, 11, 30, 0, tzinfo=schema.CT))
        self.assertTrue(logged_act)
        self.assertEqual(cfg_act["MaxMicros"], 40)
        # Consecutive startups where run 1 never logged a stop (until=None) and run 2 stopped cleanly at 11:00:
        # at 11:30, run 1 MUST NOT resurrect!
        ev_restart = drift_audit.Evidence.__new__(drift_audit.Evidence)
        ev_restart.runs = {who: [
            {"from": datetime(2026, 12, 22, 8, 0, 0, tzinfo=schema.CT), "until": None, "settings": {"MaxMicros": 10}},
            {"from": datetime(2026, 12, 22, 10, 0, 0, tzinfo=schema.CT),
             "until": datetime(2026, 12, 22, 11, 0, 0, tzinfo=schema.CT), "settings": {"MaxMicros": 5}},
        ]}
        cfg_post, running_post, logged_post = ev_restart.settings_provenance(
            who, datetime(2026, 12, 22, 11, 30, 0, tzinfo=schema.CT)
        )
        self.assertFalse(running_post)
        self.assertFalse(logged_post)
        self.assertEqual(cfg_post["MaxMicros"], drift_audit.PRESETS["FastEval50K"]["MaxMicros"])

        # Finding 5: PENDING_LIVE_LOG session (incomplete log with 0 recorded trades) & PENDING_BAR_FLUSH must be non-comparable and counted in excluded.
        class PendingTwin:
            index = {date(2026, 12, 22): 0}
            yard = [529.75]
            def coverage(self, session, trades, yards):
                return "COMPLETE"
            def short(self, session):
                return False
            def replay(self, session, cfg_fn, x, floor, live=None):
                cfg_fn(0)  # minute-0 setup must NOT taint model_path_conditional
                cfg_fn(960)
                return [{
                    "slot": "VORB", "side": -1, "qty": 5, "stop": 400.0, "target": 500.0,
                    "decided": 960, "fill": 961, "exitBar": 1095, "flat": 1095,
                    "signal": 28028.0, "entry": 28028.0, "exit": 28038.0, "reason": "FPX",
                    "fee": 10.0, "net": -100.0, "room": 1900.0, "live": None,
                }]

        ev.trades = []
        ev.yards = {("2026-12-22", *who): [529.75]}
        ev.eod = {}
        ev.starts = {who: {"2026-12-22": {"x": 0.0, "floor": -2000.0}}}
        ev.settled = {who: []}
        ev.holds = {who: []}
        ev.blocked = {}
        ev.safety = {}
        # Log ends at 09:30 CT, before VORB flat time 11:15 CT -> PENDING_LIVE_LOG!
        ev.seen = {who: datetime(2026, 12, 22, 9, 30, 0, tzinfo=schema.CT)}
        res_pending_log = drift_audit.audit_session(ev, PendingTwin(), "2026-12-22", "lucid", "lucid_e1", "FastEval50K")
        self.assertEqual(res_pending_log["trades"][0]["status"], "PENDING_LIVE_LOG")
        self.assertFalse(res_pending_log["model_path_comparable"])
        self.assertFalse(res_pending_log["model_path_conditional"])  # minute-0 did NOT taint 09:00 verified run!
        # Missing bars (twin=None) -> PENDING_BAR_FLUSH -> model_path_comparable=False and counted in excluded!
        res_pending_bars = drift_audit.audit_session(ev, None, "2026-12-22", "lucid", "lucid_e1", "FastEval50K")
        self.assertFalse(res_pending_bars["model_path_comparable"])
        summ = drift_audit.summarize([res_pending_log, res_pending_bars])
        self.assertEqual(summ["model_path_comparable_sessions"], 0)
        self.assertEqual(summ["model_path_excluded_sessions"], 2)
        self.assertEqual(summ["model_path_conditional_sessions"], 0)

    def test_spd075_sequential_model_path_provenance_zero_net_and_legacy_doc(self):
        # 1. Exact sequential accounting & funded vs eval threshold + zero actual net preserved.
        class StubTwin:
            def __init__(self, seq_trades, is_short=False):
                self._seq = seq_trades
                self._short = is_short
                self.index = {date(2026, 12, 22): 0}
                self.yard = [529.75]

            def coverage(self, session, trades, yards):
                return "COMPLETE"

            def short(self, session):
                return self._short

            def replay(self, session, cfg_fn, x, floor, live=None):
                cfg = cfg_fn(960)
                if live is None:
                    if cfg["MaxMicros"] == 40:
                        return [
                            {"slot": "VORB", "side": -1, "qty": 5, "net": 842.50, "room": 1799.0, "decided": 960, "fill": 961, "exitBar": 1095, "flat": 1095, "live": None},
                            {"slot": "VBreak2", "side": -1, "qty": 12, "net": -2364.00, "room": 2641.50, "decided": 1110, "fill": 1111, "exitBar": 1140, "flat": 1290, "live": None},
                            {"slot": "VBreak2", "side": -1, "qty": 1, "net": -69.00, "room": 277.50, "decided": 1170, "fill": 1171, "exitBar": 1200, "flat": 1290, "live": None},
                        ]
                    return [
                        {"slot": "VORB", "side": -1, "qty": 1, "net": 168.50, "room": 1799.0, "decided": 960, "fill": 961, "exitBar": 1095, "flat": 1095, "live": None},
                        {"slot": "VBreak2", "side": -1, "qty": 1, "net": -197.00, "room": 1967.50, "decided": 1110, "fill": 1111, "exitBar": 1140, "flat": 1290, "live": None},
                        {"slot": "VBreak2", "side": -1, "qty": 1, "net": -69.00, "room": 1770.50, "decided": 1170, "fill": 1171, "exitBar": 1200, "flat": 1290, "live": None},
                    ]
                return []

        def make_ev(settings_dict, live_actual_net):
            ev = drift_audit.Evidence.__new__(drift_audit.Evidence)
            who = ("lucid_e1", "FastEval50K")
            ev.trades = [{
                "tradingDate": "2026-12-22", "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K",
                "build": "v48", "slot": "VORB", "side": "SHORT", "source": "telemetry",
                "entrySignal": "FPS1", "entry": datetime(2026, 12, 22, 9, 1, 0, tzinfo=schema.CT),
                "exit": datetime(2026, 12, 22, 11, 15, 0, tzinfo=schema.CT),
                "entryBar": 961, "exitBar": 1095, "qtyFilled": 5, "qtyRequested": 5, "fillCount": 1,
                "stopTicks": 400.0, "targetTicks": 1200.0, "roomBefore": 1799.0, "avgEntryPrice": 27729.8,
                "expectedExitPrice": 27645.75, "avgExitPrice": 27645.75, "exitReason": "FPX",
                "actualFeeUSD": 5.0, "modeledFeeUSD": 10.0,
                "netActualUSD": live_actual_net, "netModeledUSD": 842.50,
                "signalPrice": 27729.0, "entrySlipTicks": 2.8, "exitSlipTicks": 0.2,
            }]
            ev.yards = {("2026-12-22", *who): [529.75]}
            ev.eod = {}
            ev.starts = {who: {"2026-12-22": {"x": -201.0, "floor": -2000.0}}}
            ev.runs = {who: [{
                "from": datetime(2026, 12, 22, 8, 0, 0, tzinfo=schema.CT),
                "until": None,
                "settings": dict(settings_dict),
            }]}
            ev.settled = {who: [datetime(2026, 12, 22, 11, 16, 0, tzinfo=schema.CT)]}
            ev.holds = {who: []}
            ev.blocked = {}
            ev.safety = {}
            ev.seen = {who: datetime(2026, 12, 22, 16, 0, 0, tzinfo=schema.CT)}
            return ev

        # Dec 22 MaxMicros=40 fixture: model_path_net = 842.50 - 2364.00 - 69.00 = -1590.50, end room = 208.50 < 300!
        res40 = drift_audit.audit_session(make_ev({"MaxMicros": 40}, 835.0), StubTwin([]), "2026-12-22", "lucid", "lucid_e1", "FastEval50K")
        self.assertAlmostEqual(res40["model_path_net"], -1590.50)
        self.assertAlmostEqual(res40["model_end_room"], 208.50)
        self.assertTrue(res40["model_below_abandon_threshold"])
        self.assertFalse(res40["model_path_conditional"])
        self.assertAlmostEqual(res40["live_minus_model_path"], 835.0 - (-1590.50))

        # Dec 22 MaxMicros=1 fixture: +168.50 - 197.00 - 69.00 = -97.50, AND exact 0.0 actual net preserved!
        res1 = drift_audit.audit_session(make_ev({"MaxMicros": 1}, 0.0), StubTwin([]), "2026-12-22", "lucid", "lucid_e1", "FastEval50K")
        self.assertAlmostEqual(res1["model_path_net"], -97.50)
        self.assertFalse(res1["model_path_conditional"])
        self.assertAlmostEqual(res1["live_session_net"], 0.0)
        self.assertAlmostEqual(res1["live_minus_model_path"], 97.50)

        # Missing MaxMicros in startup log -> flagged model_path_conditional=True!
        res_cond = drift_audit.audit_session(make_ev({}, 835.0), StubTwin([]), "2026-12-22", "lucid", "lucid_e1", "FastEval50K")
        self.assertTrue(res_cond["model_path_conditional"])

        # Shortened session excluded from cumulative comparable totals, and old pre-SPD-075 JSON still loads cleanly!
        res_short = drift_audit.audit_session(make_ev({"MaxMicros": 40}, 100.0), StubTwin([], is_short=True), "2026-12-22", "lucid", "lucid_e1", "FastEval50K")
        self.assertFalse(res_short["model_path_comparable"])
        summ = drift_audit.summarize([res40, res_short])
        self.assertEqual(summ["model_path_comparable_sessions"], 1)
        self.assertEqual(summ["model_path_excluded_sessions"], 1)
        self.assertAlmostEqual(summ["total_model_path_net_usd"], -1590.50)
        doc_rendered = "\n".join(drift_audit.section({
            "schema": drift_audit.DOCUMENT, "scope": {"from": "2026-12-22", "through": "2026-12-22"},
            "bars": {}, "problem": None, "incomplete_trades": 0, "unread_logs": 0,
            "summary": summ, "sessions": [res40, res_short],
        }))
        self.assertIn("not execution outperformance", doc_rendered)

        # Older stored audit JSON without SPD-075 keys must still pass select() & section() cleanly.
        legacy_sess = {k: v for k, v in res40.items() if not k.startswith(("model_path_", "model_end_", "model_below_", "live_session_", "live_minus_"))}
        legacy_doc = {
            "schema": drift_audit.DOCUMENT, "scope": {"from": "2026-12-22", "through": "2026-12-22"},
            "bars": {}, "problem": None, "incomplete_trades": 0, "unread_logs": 0,
            "summary": drift_audit.summarize([legacy_sess]), "sessions": [legacy_sess],
        }
        sel = drift_audit.select(legacy_doc)
        self.assertEqual(sel["summary"]["model_path_comparable_sessions"], 0)
        self.assertTrue(drift_audit.section(sel))

    @unittest.skipUnless(HAS_MODEL, "backtest model not present")
    def test_e2e_v49_pipeline(self):
        import sqlite3
        import ingest
        import report

        fleet_root = ROOT.parent / "impl_fleet"
        self.assertTrue((fleet_root / "windows/fleet_replay.py").is_file())
        sys.path.insert(0, str(fleet_root / "tests"))
        try:
            import test_fleet as fleet_fixture
        finally:
            if str(fleet_root / "tests") in sys.path:
                sys.path.remove(str(fleet_root / "tests"))

        # Post-cutoff trading date (2026-12-29) matching SCRIPTS/twin():
        # Model takes VORB SHORT 5 (09:01 -> 11:15 FPX, 28028 -> 28000, +$270 modeled / +$275 actual)
        # then VBreak2 LONG 5 (11:31 -> 13:10 StopLoss, -$452.50).
        # Build ONE completely coherent Fleet + TELEMETRY_V1 log describing that exact single VORB SHORT 5 trade + 11:30 BarGap!
        cfg = fleet_fixture.profile("lucid_e1")
        cfg.update(build="v49", maxMicros=5, turn=1.0, cash=0.5)
        req_base = fleet_fixture.request(cfg, trade=False)
        req_29 = json.loads(json.dumps(req_base).replace("2026-12-21", "2026-12-29"))
        req_29["record"] = (
            req_29["record"]
            .replace("confirmedProfit=0\n", "confirmedProfit=275\n")
            .replace("modelProfit=0\n", "modelProfit=270\n")
            .replace("dayPnl=0\n", "dayPnl=270\n")
        )
        sig = "FPS1_" + "1" * 32
        trade_lines = [
            f"2026-12-29 09:01:00.000 recovery marker installed for {sig}, entry cutoff CT 2026-12-29T10:30:00\n",
            f"2026-12-29 09:01:00.000 submitting open entry {sig} side -1 qty 5 stop 400 target 500 ticks, CT deadline 2026-12-29T11:15:00, cash 50000.00, model 0.00, room 2000.00\n",
            f"2026-12-29 09:01:00.000 entry return {sig} SYNTHORDER\n",
            f"2026-12-29 09:01:00.000 order SYNTHORDER {sig} () SellShort Filled qty 5 filled 5 stop 0 limit 0 error NoError provider OCO  at 2026-12-29T15:01:00.0000000Z\n",
            f"2026-12-29 09:01:00.000 execution EXE01 order SYNTHORDER {sig} SellShort qty 5 price 28028 signal  at 2026-12-29T15:01:00.0000000Z commission 0\n",
            "2026-12-29 09:01:00.000 signed strategy -5, PositionAccount -5, account row -5, ledger -5, other exposure False: agree\n",
            f"2026-12-29 09:01:00.000 order STOP01 Stop loss ({sig}) BuyToCover Working qty 5 filled 0 stop 28128 limit 0 error NoError  OCO EXE01 at 2026-12-29T15:01:00.0000000Z\n",
            f"2026-12-29 09:01:00.000 order TARGET01 Profit target ({sig}) BuyToCover Working qty 5 filled 0 stop 0 limit 27903 error NoError  OCO EXE01 at 2026-12-29T15:01:00.0000000Z\n",
            "2026-12-29 09:01:01.000 USD CashValue #1 49997.50 UTC 2026-12-29T15:01:01.0000000Z\n",
            f"2026-12-29 11:15:00.000 exit (scheduled CT deadline 2026-12-29T11:15:00) qty 5 for {sig}\n",
            f"2026-12-29 11:15:00.000 order STOP01 Stop loss ({sig}) BuyToCover Cancelled qty 5 filled 0 stop 28128 limit 0 error NoError  OCO EXE01 at 2026-12-29T17:15:00.0000000Z\n",
            f"2026-12-29 11:15:00.000 order TARGET01 Profit target ({sig}) BuyToCover Cancelled qty 5 filled 0 stop 0 limit 27903 error NoError  OCO EXE01 at 2026-12-29T17:15:00.0000000Z\n",
            f"2026-12-29 11:15:00.000 order EXIT01 FPX1_{sig} ({sig}) BuyToCover Filled qty 5 filled 5 stop 0 limit 0 error NoError  OCO  at 2026-12-29T17:15:00.0000000Z\n",
            f"2026-12-29 11:15:00.000 execution EXE02 order EXIT01 FPX1_{sig} BuyToCover qty 5 price 28000 signal {sig} at 2026-12-29T17:15:00.0000000Z commission 0\n",
            "2026-12-29 11:15:00.000 applied EXE02 on 2026-12-29, entry qty 5, closed 5, remaining 0\n",
            "2026-12-29 11:15:00.000 signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure False: agree\n",
            "2026-12-29 11:15:00.000 cash expected 50275.00 from 50000.00, gross 280.00, modeled net 270.00, execution fees 0, execution sequence 1\n",
            f"2026-12-29 11:15:00.000 closed short 5 micros, 28028 -> 28000 (FPX1_{sig}), model 270.00, daily 270.00 on 2026-12-29\n",
            "2026-12-29 11:15:00.500 USD CashValue #2 49995.00 UTC 2026-12-29T17:15:00.5000000Z\n",
            "2026-12-29 11:15:01.000 USD CashValue #3 50275.00 UTC 2026-12-29T17:15:01.0000000Z\n",
            "2026-12-29 11:15:01.000 cash observed 50275.00, update 50275.00 sequence 3, pre-trade sequence 0\n",
            "2026-12-29 11:15:01.000 cash confirmed 50275.00, real profit 275.00, model 270.00, sizing 270.00\n",
            f"2026-12-29 11:15:01.000 retired {sig}, flat and cleaned up, recovery marker cleared, status trading\n",
        ]
        base_log = req_29["log"] + "".join(trade_lines)

        def tel(ts_prefix, payload):
            return f"{ts_prefix} waiting: TELEMETRY_V1 " + json.dumps(payload, separators=(",", ":")) + "\n"

        v49_tel_lines = [
            tel("2026-12-29 11:15:00.800", {
                "v": 1, "event": "trade_complete", "ts": "2026-12-29T11:15:00.800-06:00",
                "bot": "FastEval50K", "build": "v49", "tradingDate": "2026-12-29",
                "slot": "VORB", "side": "SHORT", "entrySignal": "FPS1",
                "qtyRequested": 5, "qtyFilled": 5, "fillCount": 1, "entrySpanMs": 12,
                "signalPrice": 28028.0, "avgEntryPrice": 28028.0, "entrySlipTicks": 0.0,
                "exitReason": "FPX", "expectedExitPrice": 28000.0, "avgExitPrice": 28000.0,
                "exitSlipTicks": 0.0, "mfeTicks": 120.0, "maeTicks": 10.0,
                "grossUSD": 280.0, "actualFeeUSD": 5.0, "modeledFeeUSD": 10.0,
                "netActualUSD": 275.0, "netModeledUSD": 270.0, "driftUSD": 5.0,
                "holdSeconds": 8040.0, "yardstick": 555.625, "roomBefore": 2000.0,
                "stopTicks": 400.0, "targetTicks": 500.0,
            }),
            tel("2026-12-29 11:30:01.000", {
                "v": 1, "event": "signal_blocked", "ts": "2026-12-29T11:30:01.000-06:00",
                "bot": "FastEval50K", "build": "v49", "tradingDate": "2026-12-29",
                "slot": "VBreak2", "side": "LONG", "reason": "BarGap",
                "signalPrice": None, "yardstick": 555.625, "room": 2270.0, "dayPnl": 270.0,
                "intendedQty": None, "cappedQty": 0, "barMinute": 690,
            }),
            # Duplicate same-bucket BarGap (e.g. after mid-session restart) must dedup in report.blocked_attribution.
            tel("2026-12-29 11:35:01.000", {
                "v": 1, "event": "signal_blocked", "ts": "2026-12-29T11:35:01.000-06:00",
                "bot": "FastEval50K", "build": "v49", "tradingDate": "2026-12-29",
                "slot": "VBreak2", "side": "LONG", "reason": "BarGap",
                "signalPrice": None, "yardstick": 555.625, "room": 2270.0, "dayPnl": 270.0,
                "intendedQty": None, "cappedQty": 0, "barMinute": 690,
            }),
            tel("2026-12-29 15:05:00.000", {
                "v": 1, "event": "safety_event", "ts": "2026-12-29T15:05:00.000-06:00",
                "bot": "FastEval50K", "build": "v49", "tradingDate": "2026-12-29",
                "kind": "HOLD", "detail": "EvidenceContention",
            }),
        ]
        # Replace synthetic fixture's 225.50 yardstick with scripted market's 555.625 so real Twin yardstick matches!
        shared_log = base_log.replace("yardstick 225.50", "yardstick 555.625") + "".join(v49_tel_lines)

        # 1. Feed the exact shared v49 log into Fleet's unmodified fleet_replay.py.
        replay = subprocess.run(
            [sys.executable, "-I", "-B", "-W", "error", str(fleet_root / "windows/fleet_replay.py")],
            input=json.dumps({**req_29, "log": shared_log}, allow_nan=False),
            text=True, capture_output=True,
        )
        self.assertEqual(replay.returncode, 0, replay.stderr)
        self.assertEqual(replay.stderr, "")
        self.assertEqual(json.loads(replay.stdout)["issues"], [])

        # 2. Migrate pre-v49 warehouse_2026-12-22.sql, ingest the EXACT same v49 log + 2 chi1 ops probes.
        with tempfile.TemporaryDirectory() as tmp:
            tdir = Path(tmp)
            state_dir = tdir / "state"
            snaps_dir = state_dir / "snapshots"
            snaps_dir.mkdir(parents=True)
            db_path = state_dir / "telemetry.db"
            # Place the exact shared log in snapshots/ + pull_map.tsv matching production telemetry_sync layout.
            (state_dir / "pull_map.tsv").write_text("chi1\tlucid\tlucid_e1\tFastEval50K\n", encoding="utf-8")
            log_path = snaps_dir / "lucid_e1_FastEval50K.log"
            log_path.write_text(shared_log, encoding="utf-8")
            bars_path = tdir / "bars.parquet"
            bars_path.touch()

            with patch.dict(os.environ, {"ATS_TELEMETRY_DIR": str(state_dir), "NUMBA_CACHE_DIR": str(CACHE)}, clear=False):
                with closing(sqlite3.connect(db_path)) as db:
                    db.row_factory = sqlite3.Row
                    db.executescript((ROOT / "tests/warehouse_2026-12-22.sql").read_text(encoding="utf-8"))
                    db.execute("INSERT INTO export_cursor VALUES(1,0,0)")
                    db.commit()
                    store.initialize(db)
                    res = dict(files=0, inserted=0, duplicates=0, ignored=0, rejected=0, unchanged=0, errors=0)
                    ingest.ingest_file(
                        db, log_path, "strategy",
                        dict(firm="lucid", alias="lucid_e1", bot="FastEval50K", build="v49", tradingDate="2026-12-29"),
                        res,
                    )
                    self.assertEqual(res["rejected"], 0, res)
                    ops_samples = [
                        {
                            "ts": "2026-12-29T08:05:00-06:00", "ntPid": 2476,
                            "ntPriorityClass": "High", "ntStartTimeUtc": "2026-12-29T13:00:00.0000000Z",
                            "logicalProcessorCount": 4, "ntWorkingSetMB": 900, "diskFreeGB": 40.0,
                        },
                        {
                            "ts": "2026-12-29T10:05:00-06:00", "ntPid": 3100,
                            "ntPriorityClass": "High", "ntStartTimeUtc": "2026-12-29T15:50:00.0000000Z",
                            "logicalProcessorCount": 4, "ntWorkingSetMB": 920, "diskFreeGB": 40.0,
                        },
                    ]
                    for idx, s in enumerate(ops_samples):
                        ops_p = tdir / f"ops_{idx}.json"
                        ops_p.write_text(json.dumps(s), encoding="utf-8")
                        ingest.ingest_file(
                            db, ops_p, "ops",
                            dict(firm=None, alias="chi1", bot=None, build=None, tradingDate=None),
                            res,
                        )
                    self.assertEqual(res["rejected"], 0, res)
                    db.commit()

                # 3. Run REAL drift_audit.audit() via Evidence.load() and real Twin() on the migrated DB!
                model = twin()
                with (
                    closing(store.connect(readonly=True)) as ro_db,
                    patch.object(drift_audit, "Twin", lambda frame: model),
                    patch.object(pd, "read_parquet", lambda *_, **__: market()),
                ):
                    audit_doc = drift_audit.audit(ro_db, bars=bars_path, through=date(2026, 12, 29), days="all")
                    self.assertEqual(len(audit_doc["sessions"]), 1)
                    sess = audit_doc["sessions"][0]
                    self.assertEqual(sess["bar_status"], "COMPLETE")
                    self.assertTrue(sess["twin_audited"])
                    self.assertTrue(sess["model_path_comparable"])
                    self.assertFalse(sess["model_path_conditional"])
                    # Real Twin sequential model on 2026-12-29: VORB +270.0 + VBreak2 -452.5 = -182.50.
                    self.assertAlmostEqual(sess["model_path_net"], -182.5)
                    self.assertAlmostEqual(sess["live_session_net"], 275.0)
                    self.assertAlmostEqual(sess["live_minus_model_path"], 457.5)
                    by_slot = {t["slot"]: t for t in sess["trades"]}
                    self.assertEqual(by_slot["VORB"]["status"], "MATCHED")
                    self.assertEqual(by_slot["VORB"]["settlement"], "CONFIRMED")
                    self.assertEqual(by_slot["VBreak2"]["status"], "MISSED_BLOCKED")
                    self.assertEqual(by_slot["VBreak2"]["reason"], "BarGap")
                    # Filtered report.scorecard with real drift_doc + unfiltered ops scorecard.
                    filt = report.scorecard(
                        ro_db, days="all", end=date(2026, 12, 29),
                        firm="lucid", bot="FastEval50K", drift=audit_doc,
                    )
                    self.assertEqual(filt["blocked"]["by_reason"].get("BarGap"), 1)
                    self.assertEqual(filt["drift"]["summary"]["model_path_comparable_sessions"], 1)
                    self.assertAlmostEqual(filt["drift"]["summary"]["total_model_path_net_usd"], -182.5)
                    unfilt = report.scorecard(ro_db, days="all", end=date(2026, 12, 29), drift=audit_doc)
                    self.assertEqual(unfilt["ops"]["nt_restarts"], 1)
                    self.assertEqual(unfilt["ops"]["logical_processors"], [4])
                    self.assertEqual(unfilt["ops"]["nt_priority_classes"], {"High": 2})
                    self.assertIn("NT_PROCESS_RESTART", [r["flag"] for r in unfilt["recommendations"]])

        # 4. Use THAT EXACT real audited post-cutoff v49 session as the 30th qualifying calibration trade!
        mix_builds = [
            ("FastEval50K", "v48"), ("FastEval50K", "v49"),
            ("FastFunded50K", "v9"), ("FastFunded50K", "v10"),
            ("FastEval50K_MFFU", "v2"), ("FastEval50K_MFFU", "v3"),
            ("FastFunded50K_MFFU", "v2"), ("FastFunded50K_MFFU", "v3"),
        ]
        sessions_29 = []
        d0 = date(2027, 1, 4)
        for i in range(29):
            bot_name, build_name = mix_builds[i % len(mix_builds)]
            sessions_29.append({
                "alias": f"acct_{i % 4}", "tradingDate": (d0 + timedelta(days=i)).isoformat(),
                "bot": bot_name,
                "trades": [{
                    "status": "MATCHED", "settlement": "CONFIRMED", "bot": bot_name, "build": build_name,
                    "slot": "VORB", "signalBar": "09:00", "liveQty": 4,
                    "entryVsNextOpenTicks": 1.0, "exitSlipTicks": 0.5,
                    "liveExitReason": "FPX", "liveActualFeeUSD": 4.0,
                }],
            })
        # Pre-v48 trade must be excluded.
        excluded_v47 = {
            "alias": "old_e1", "tradingDate": "2027-03-01", "bot": "FastEval50K",
            "trades": [{
                "status": "MATCHED", "settlement": "CONFIRMED", "bot": "FastEval50K", "build": "v47",
                "slot": "VORB", "signalBar": "09:00", "liveQty": 4,
                "entryVsNextOpenTicks": 1.0, "exitSlipTicks": 0.5,
                "liveExitReason": "FPX", "liveActualFeeUSD": 4.0,
            }],
        }
        p29 = drift_audit.build_execution_physics({"sessions": sessions_29 + [excluded_v47]}, min_required=30)
        p30 = drift_audit.build_execution_physics({"sessions": sessions_29 + [excluded_v47, sess]}, min_required=30)
        self.assertEqual((p29["v48_distinct_trades"], p29["status"]), (0, "UNCALIBRATED"))
        self.assertEqual((p30["v48_distinct_trades"], p30["status"]), (30, "CALIBRATED"))

    @unittest.skipUnless(HAS_MODEL, "backtest model not present")
    def test_cycle16_end_to_end(self):
        import sqlite3

        with tempfile.TemporaryDirectory(prefix="cycle16_e2e_") as td:
            tdir = Path(td)
            state_dir = tdir / "telemetry_state"
            state_dir.mkdir(mode=0o700)
            snaps = state_dir / "snapshots"
            snaps.mkdir(mode=0o700)
            fleet_dir = tdir / "fleet_checks" / "20270210T143100Z"
            fleet_dir.mkdir(parents=True)

            holidays = {"2026-12-25", "2027-01-01"}
            all_days = [
                d for d in pd.bdate_range("2026-06-26", "2027-02-15")
                if d.date().isoformat() not in holidays
            ]
            post_days = [d.date().isoformat() for d in all_days if d.date().isoformat() >= "2026-12-28"][:31]
            self.assertEqual(len(post_days), 31)
            last_day = post_days[-1]
            frames = []
            for idx, d in enumerate(all_days):
                ds = d.date().isoformat()
                if ds > last_day:
                    break
                if ds in post_days:
                    path, spikes = ({**BREAK, 1090: 27999.50 if ds == post_days[0] else 28000}, RANGE)
                else:
                    path, spikes = ({}, {})
                frames.append(session(d, idx, path, spikes, 1380))
            bars_path = tdir / "synthetic_mnq_1m.parquet"
            pd.concat(frames, ignore_index=True).to_parquet(bars_path, index=False)

            log_lines = [
                f"{post_days[0]} 08:25:00.000 session close enabled=True, fees per micro=2.0\n",
                f"{post_days[0]} 08:25:00.010 trading hours 08:30-15:00 MaxMicros=5 ProfitTarget=3000 EnableNight=False AbandonBelowRoom=300\n",
                f"{post_days[0]} 08:25:00.020 FastEval50K v48, module cycle16_e2e\n",
            ]
            for i, ds in enumerate(post_days):
                sig = f"FPS1_{i:032d}"
                # Each session resets starting cash to 50000 so sizing stays cleanly at 5 micros (MaxMicros=5).
                log_lines += [
                    f"{ds} 08:29:00.000 session {ds}, confirmed cash 50000.00, model 0.00, floor -2000.00, room 2000.00, daily 0.00, status trading\n",
                    f"{ds} 08:30:00.000 live on MNQ 03-27, start 28050.00, yardstick 555.625, room 2000.00\n",
                    f"{ds} 09:00:00.140 submitting open entry {sig} side -1 qty 5 stop 400 target 500 ticks, CT deadline {ds}T11:15:00, cash 50000.00, model 0.00, room 2000.00\n",
                    f"{ds} 09:00:00.155 waiting: dispatch timing ms barToSub=1.4 watch=0.2 recon=0.3 total=18.0 save=4.7 brackets=8.8 check=3.1 enter=1.4 barLag=155.0\n",
                    f"{ds} 09:00:00.460 order ORD{i} {sig} () SellShort Filled qty 5 filled 5 stop 0 limit 0 error NoError provider OCO  at {ds}T09:00:00.4400000-06:00\n",
                    f"{ds} 09:00:00.462 execution EXE{i}A order ORD{i} {sig} SellShort qty 5 price 28028 signal  at {ds}T09:00:00.4400000-06:00 commission 0\n",
                    f"{ds} 09:00:00.475 order STP{i} Stop loss ({sig}) BuyToCover Submitted qty 5 filled 0 stop 28128 limit 0 error NoError  OCO EXE{i}A at {ds}T09:00:00.4650000-06:00\n",
                    f"{ds} 09:00:00.480 order TGT{i} Profit target ({sig}) BuyToCover Submitted qty 5 filled 0 stop 0 limit 27903 error NoError  OCO EXE{i}A at {ds}T09:00:00.4700000-06:00\n",
                    f"{ds} 09:00:00.485 order STP{i} Stop loss ({sig}) BuyToCover Working qty 5 filled 0 stop 28128 limit 0 error NoError  OCO EXE{i}A at {ds}T09:00:00.4750000-06:00\n",
                    f"{ds} 11:15:00.010 exit (scheduled CT deadline {ds}T11:15:00) qty 5 for {sig}\n",
                    f"{ds} 11:15:00.045 order TGT{i} Profit target ({sig}) BuyToCover CancelPending qty 5 filled 0 stop 0 limit 27903 error NoError  OCO EXE{i}A at {ds}T11:15:00.0450000-06:00\n",
                    f"{ds} 11:15:00.080 order TGT{i} Profit target ({sig}) BuyToCover CancelSubmitted qty 5 filled 0 stop 0 limit 27903 error NoError  OCO EXE{i}A at {ds}T11:15:00.0600000-06:00\n",
                    f"{ds} 11:15:00.095 execution EXE{i}B order EXT{i} FPX1_{sig} BuyToCover qty 5 price 28000 signal {sig} at {ds}T11:15:00.0750000-06:00 commission 0\n",
                    f"{ds} 11:15:00.100 cash expected 50275.00 from 50000.00, gross 280.00, modeled net 270.00, execution fees 0, execution sequence 1\n",
                    f"{ds} 11:15:00.105 closed short 5 micros, 28028 -> 28000 (FPX1_{sig}), model 270.00, daily 270.00 on {ds}\n",
                    f"{ds} 11:15:00.200 cash confirmed 11111.00, real profit 275.00, model 270.00, sizing 270.00\n",
                    f"{ds} 11:15:00.210 retired {sig}, flat and cleaned up, recovery marker cleared, status trading\n",
                    f"{ds} 11:15:00.220 waiting: TELEMETRY_V1 " + json.dumps({
                        "v": 1, "event": "trade_complete", "ts": f"{ds}T11:15:00.220-06:00",
                        "bot": "FastEval50K", "build": "v48", "tradingDate": ds,
                        "slot": "VORB", "side": "SHORT", "entrySignal": "FPS1",
                        "qtyRequested": 5, "qtyFilled": 5, "fillCount": 1, "entrySpanMs": 0,
                        "signalPrice": 28028.0, "avgEntryPrice": 28028.0, "entrySlipTicks": 0.0,
                        "exitReason": "FPX", "expectedExitPrice": 28000.0, "avgExitPrice": 28000.0,
                        "exitSlipTicks": 0.0, "mfeTicks": 120.0, "maeTicks": 10.0,
                        "grossUSD": 280.0, "actualFeeUSD": 5.0, "modeledFeeUSD": 10.0,
                        "netActualUSD": 275.0, "netModeledUSD": 270.0, "driftUSD": 5.0,
                        "holdSeconds": 8099.0, "yardstick": 555.625, "roomBefore": 2000.0,
                        "stopTicks": 400.0, "targetTicks": 500.0,
                    }, separators=(",", ":")) + "\n",
                ]
            log_path = snaps / "lucid_e1_FastEval50K.log"
            log_path.write_text("".join(log_lines), encoding="utf-8")

            # Real fleet.v2 summary shape (integer since/count, identityOk, heartbeat timestamps) proving maxMicros=5, build=v48 before 09:00 CT.
            (fleet_dir / "summary.json").write_text(json.dumps({
                "slot": "morning",
                "checkedUtc": f"{last_day}T14:31:12.621095+00:00",
                "healthy": True,
                "accounts": {"lucid_e1": {"dayPnl": 0.0}},
                "evidence": {
                    "lucid_e1": {
                        "alias": "lucid_e1", "firm": "lucid", "bot": "FastEval50K", "build": "v48",
                        "tradeDate": last_day, "since": 0, "count": 15, "identityOk": True, "issues": [],
                        "settings": {"maxMicros": 5, "verifiedRoundTurn": 1.0},
                        "heartbeat": [
                            {
                                "sampleUtc": f"{last_day}T14:31:04.8119708Z",
                                "dispatchUtc": f"{last_day}T14:31:04.1278268Z",
                                "auditUtc": f"{last_day}T14:31:04.1278268Z",
                            }
                        ],
                    }
                },
            }), encoding="utf-8")

            env = {
                k: v for k, v in os.environ.items()
                if not k.startswith(("ATS_TELEMETRY_", "ATS_EXECUTION_PHYSICS_", "ATS_DEPLOYMENT_"))
            }
            user_site = site.getusersitepackages()
            py_path = os.pathsep.join(p for p in (env.get("PYTHONPATH", ""), user_site) if p)
            env.update(
                ATS_TELEMETRY_DIR=str(state_dir),
                HOME=str(tdir),
                TMPDIR=str(tdir),
                NUMBA_CACHE_DIR=str(CACHE),
                PYTHONPATH=py_path,
            )

            db_path = state_dir / "telemetry.db"
            with closing(sqlite3.connect(db_path)) as db:
                db.executescript((ROOT / "tests/warehouse_2026-12-22.sql").read_text())
                db.execute("INSERT INTO export_cursor VALUES(1,0,0)")
                db.commit()

            def run_cli(*argv):
                r = subprocess.run([sys.executable, "-B", *argv], cwd=ROOT, env=env, capture_output=True, text=True, timeout=60)
                self.assertEqual(r.returncode, 0, f"{argv}\nstdout={r.stdout}\nstderr={r.stderr}")
                return r.stdout

            private = tdir / "deployment"
            private.mkdir()
            receipt = private / "deployment_broker_sim.json"
            receipt.write_text(json.dumps(deployment_fixture("broker_sim", ["lucid_e1"], max_units_per_slot=5)))
            env["ATS_DEPLOYMENT_DIR"] = str(private)
            command = [
                "ingest.py", "--strategy-log", str(log_path), "--firm", "lucid", "--alias", "lucid_e1",
                "--bot", "FastEval50K", "--trading-mode", "broker_sim", "--json",
            ]
            r_log1 = json.loads(run_cli(*command))
            self.assertEqual((r_log1["errors"], r_log1["rejected"]), (0, 0))
            r_log2 = json.loads(run_cli(*command))
            self.assertEqual(r_log2["inserted"], 0)
            r_fl1 = json.loads(run_cli("ingest.py", "--fleet-dir", str(tdir / "fleet_checks"), "--json"))
            self.assertEqual((r_fl1["errors"], r_fl1["rejected"], r_fl1["inserted"]), (0, 0, 1))
            r_fl2 = json.loads(run_cli("ingest.py", "--fleet-dir", str(tdir / "fleet_checks"), "--json"))
            self.assertEqual(r_fl2["inserted"], 0)

            self.assertNotIn("11111", (state_dir / "events.jsonl").read_text())
            with closing(sqlite3.connect(db_path)) as db:
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchall(), [("ok",)])
                self.assertEqual(db.execute("PRAGMA foreign_key_check").fetchall(), [])
                self.assertEqual(db.execute("SELECT count(*) FROM legacy_observations WHERE abs(coalesce(confirmed_profit,0)) > 10000").fetchone()[0], 0)
                self.assertEqual(db.execute("SELECT count(*) FROM exec_timings WHERE kind='entry_dispatch' AND build='v48'").fetchone()[0], 31)
                self.assertEqual(db.execute(
                    "SELECT fill_to_stop_ms, exit_to_fill_ms, missing_working_stops, count(*) "
                    "FROM exec_timings WHERE kind='fill_latency' AND build='v48' GROUP BY 1, 2, 3"
                ).fetchall(), [(35, 75, None, 31)])
                self.assertEqual(db.execute("SELECT max_micros, build FROM ops_health WHERE source='fleet'").fetchall(), [(5, "v48")])

            priv_drift = tdir / "private_drift.json"
            pub_physics = tdir / "execution_physics.json"
            run_cli(
                "drift_audit.py", "--bars", str(bars_path), "--days", "all",
                "--through", last_day, "--write-json", str(priv_drift), "--write-physics", str(pub_physics), "--json",
            )
            drift_doc = json.loads(priv_drift.read_text())
            eligible = [
                t
                for s in drift_doc["sessions"]
                for t in s["trades"]
                if t.get("status") == "MATCHED" and t.get("settlement") == "CONFIRMED"
            ]
            self.assertEqual(len(eligible), 31)
            self.assertEqual(drift_doc["summary"]["gate_d"]["broker_sim"]["qualified"], 31)
            self.assertEqual(drift_doc["summary"]["gate_d"]["real_money"]["qualified"], 0)
            with patch.dict(os.environ, {"ATS_DEPLOYMENT_DIR": str(private)}):
                physics_v2 = drift_audit.build_execution_physics(
                    drift_doc, trading_mode="broker_sim", deployment=drift_audit._deployment("broker_sim")
                )
            self.assertEqual(physics_v2["verified_rt_fee_n"], 30)
            self.assertEqual(physics_v2["latency_ms"]["fill_latency"]["submit_to_fill"]["n"], 30)
            self.assertEqual(physics_v2["size_strata"]["1-5"]["total_contracts"], 150)
            self.assertEqual(physics_v2["deployment_id"], hashlib.sha256(receipt.read_bytes()).hexdigest())
            first_trade = eligible[0]
            self.assertEqual((first_trade["liveExitReason"], first_trade["twinExitReason"]), ("FPX", "FPX"))
            self.assertEqual((first_trade["exitSlipTicks"], first_trade["exitVsExpectedTicks"]), (0, 2))
            self.assertEqual((first_trade["exitSlipUSD"], first_trade["pathResidualUSD"]), (5, 0))

            phys_doc = json.loads(pub_physics.read_text())
            self.assertEqual(phys_doc["v48_distinct_trades"], 30)
            self.assertEqual(phys_doc["status"], "CALIBRATED")
            self.assertEqual(set(phys_doc["leg_slippage_ticks"].keys()), {"entry", "exit"})
            exits = phys_doc["leg_slippage_ticks"]["exit"]
            self.assertEqual((exits["n"], exits["mean"]), (30, 2 / 30))
            self.assertEqual(phys_doc["slot_strata"]["VORB"]["exit_slip_ticks"], exits)
            for private in ("fillToStopMs", "exitToFillMs", "missingWorkingStops"):
                self.assertNotIn(private, pub_physics.read_text())
            self.assertEqual(phys_doc["slot_strata"]["VORB"]["distinct_signals"], 30)
            self.assertEqual(phys_doc["slot_strata"]["VBreak2"]["distinct_signals"], 0)
            self.assertFalse(phys_doc["slot_strata"]["VBreak2"]["sufficient"])
            self.assertEqual(phys_doc["latency_ms"]["fill_latency"]["submit_to_fill"]["n"], 30)
            self.assertEqual(phys_doc["latency_ms"]["fill_latency"]["bar_close_to_fill"]["n"], 30)
            self.assertEqual(phys_doc["latency_ms"]["entry_dispatch"]["total"]["n"], 30)

            rep_doc = json.loads(run_cli("report.py", "--days", "all", "--through", last_day, "--drift-json", str(priv_drift), "--json"))
            timings = rep_doc["execution"]["latency_ms_by_build"]["v48"]
            self.assertEqual((timings["fill_latency_samples"], timings["missing_working_stops"]), (31, 0))
            self.assertEqual((timings["fill_to_stop_ms"]["max"], timings["exit_to_fill_ms"]["max"]), (35, 75))
            rep_sum = rep_doc["drift"]["summary"]
            self.assertEqual(rep_doc["gate_d_cumulative"]["by_mode"]["broker_sim"]["qualified"], 31)
            self.assertEqual(rep_sum["counts"]["MATCHED"], 31)
            self.assertEqual((rep_sum["exit_slip_usd"], rep_sum["path_residual_usd"]), (5, 0))
            self.assertEqual(
                (rep_sum["vorb_entry_measured"], rep_sum["vbreak2_entry_measured"], rep_sum["total_slip_measured"]),
                (31, 0, 31),
            )
            self.assertEqual((rep_sum["vorb_entry_regime"], rep_sum["overall_slip_regime"]), ("NORMAL", "NORMAL"))
            self.assertFalse({"DRIFT_PAUSE", "DRIFT_STOP", "VORB_SLIP_WARN"} & {r["flag"] for r in rep_doc["recommendations"]})
            rep_md = run_cli("report.py", "--days", "all", "--through", last_day, "--drift-json", str(priv_drift))
            self.assertIn("(normal +6.9) on 31 measured of 31 fills", rep_md)
            self.assertIn("(normal +1.9) on 0 measured of 0 fills", rep_md)
            self.assertIn("(normal +3.8) on 31 complete of 31 fills", rep_md)
            self.assertNotIn(schema.MASK, rep_md)

            log_path.unlink()
            priv_drift_nolog = tdir / "private_drift_nolog.json"
            run_cli("drift_audit.py", "--bars", str(bars_path), "--days", "all", "--through", last_day, "--write-json", str(priv_drift_nolog), "--json")
            nolog_doc = json.loads(priv_drift_nolog.read_text())
            last_sess = [s for s in nolog_doc["sessions"] if s["tradingDate"] == last_day][0]
            self.assertEqual(last_sess["settings"]["MaxMicros"], 5)
            self.assertFalse(last_sess["model_path_conditional"])
            self.assertEqual(last_sess["trades"][0]["submitToFillMs"], 300)
            self.assertEqual(last_sess["trades"][0]["barCloseToFillMs"], 440)

            env_harness = os.environ.get("ATS_RESEARCH_HARNESS_DIR")
            cands = (
                ([Path(env_harness)] if env_harness else [])
                + [
                    ROOT.parents[2] / "research-harness",
                    Path("/mnt/data/ats-strategies/research-harness"),
                ]
            )
            harness_ws = next((cand for cand in cands if cand.is_dir()), None)
            if env_harness:
                self.assertIsNotNone(harness_ws)
                self.assertEqual(harness_ws.resolve(), Path(env_harness).resolve())
            if harness_ws is not None:
                sys.path.insert(0, str(harness_ws / "src"))
                try:
                    from harness import tbbo as h_tbbo
                    if env_harness:
                        self.assertTrue(
                            Path(h_tbbo.__file__).resolve().is_relative_to(harness_ws.resolve()),
                            f"tbbo imported from {h_tbbo.__file__}, expected inside {harness_ws}",
                        )
                    h_doc = h_tbbo.build_execution_physics(priv_drift)
                    self.assertEqual(
                        {k: v for k, v in h_doc.items() if k != "generated_utc"},
                        {k: v for k, v in phys_doc.items() if k != "generated_utc"},
                    )
                    self.assertEqual(h_doc["source_sha256"], phys_doc["source_sha256"])
                finally:
                    if str(harness_ws / "src") in sys.path:
                        sys.path.remove(str(harness_ws / "src"))
                if os.environ.get("PHASE1_HOST_TEST") == "1":
                    sb_state = tdir / "sb_state"
                    (sb_state / "inputs").mkdir(parents=True)
                    (sb_state / "inputs" / "drift_latest.json").write_bytes(priv_drift.read_bytes())
                    (sb_state / "inputs" / "drift_cumulative.json").write_bytes(priv_drift.read_bytes())
                    (sb_state / "inputs" / "execution_physics.json").write_bytes(pub_physics.read_bytes())
                    sb_cmd = (
                        f"set -e; test -c '{sb_state}/inputs/drift_latest.json'; test ! -s '{sb_state}/inputs/drift_latest.json'; "
                        f"test -c '{sb_state}/inputs/drift_cumulative.json'; test ! -s '{sb_state}/inputs/drift_cumulative.json'; "
                        f"PYTHONPATH=src python3 -B -c \"from harness import tbbo; d=tbbo.read_execution_physics('{sb_state}/inputs/execution_physics.json'); "
                        f"assert d['status']=='CALIBRATED' and d['v48_distinct_trades']==30 and set(d['leg_slippage_ticks'])=={{'entry','exit'}}\"; "
                        f"echo CYCLE16_SANDBOX_E2E_OK"
                    )
                    sb_res = subprocess.run(
                        [str(harness_ws / "scripts/sandbox.sh"), "--mode=quick", "--", "bash", "-c", sb_cmd],
                        env={**os.environ, "HARNESS_STATE": str(sb_state)},
                        capture_output=True, text=True, timeout=60,
                    )
                    self.assertEqual(sb_res.returncode, 0, sb_res.stderr)
                    self.assertIn("CYCLE16_SANDBOX_E2E_OK", sb_res.stdout)

    @unittest.skipUnless(HAS_MODEL, "backtest model not present")
    def test_spd081_cli_producer_to_report_e2e(self):
        """Real CLI E2E proof (ingest.py -> drift_audit.py -> persisted JSON -> report.py JSON & Markdown)
        for all five required SPD-081 calibrated slippage cases."""
        import site

        with tempfile.TemporaryDirectory(prefix="spd081_cli_e2e_") as td:
            tdir = Path(td)
            holidays = {"2026-12-25", "2027-01-01"}
            all_days = [
                d for d in pd.bdate_range("2026-06-26", "2027-02-15")
                if d.date().isoformat() not in holidays
            ]
            post_days = [d.date().isoformat() for d in all_days if d.date().isoformat() > "2026-12-22"][:30]
            self.assertEqual(len(post_days), 30)
            last_day = post_days[-1]
            post_set = set(post_days)
            frames = []
            for idx, d in enumerate(all_days):
                ds = d.date().isoformat()
                if ds > last_day:
                    break
                path, spikes = ({**BREAK, 1090: 28000}, RANGE) if ds in post_set else ({}, {})
                frames.append(session(d, idx, path, spikes, 1380))
            bars_path = tdir / "synthetic_mnq_1m.parquet"
            pd.concat(frames, ignore_index=True).to_parquet(bars_path, index=False)

            user_site = site.getusersitepackages()
            base_env = {
                k: v for k, v in os.environ.items()
                if not k.startswith(("ATS_TELEMETRY_", "ATS_EXECUTION_PHYSICS_", "ATS_DEPLOYMENT_"))
            }
            base_env["PYTHONPATH"] = os.pathsep.join(p for p in (base_env.get("PYTHONPATH", ""), user_site) if p)
            base_env["NUMBA_CACHE_DIR"] = str(CACHE)

            # Five required cases through real ingest.py -> drift_audit.py -> persisted JSON -> report.py -> Markdown.
            # Synthetic bars fire VORB at 09:00 CT, so split 09:00 bands (10: 24/31, 30: 18/22) intentionally stay NORMAL at +21 / +16.
            cases = [
                (2, 12.0, "TOO_FEW", "TOO_FEW", {}),
                (3, 12.0, "NORMAL", "NORMAL", {}),
                (10, 21.0, "ACT", "WATCH", {"DRIFT_PAUSE": 1}),
                (30, 12.0, "ACT", "NORMAL", {"DRIFT_PAUSE": 1}),
                (30, 16.0, "ACT", "WATCH", {"DRIFT_STOP": 1}),
            ]
            slip_flags = ("DRIFT_STOP", "DRIFT_PAUSE", "VORB_SLIP_WARN")
            for n_fills, slip_t, exp_ov, exp_vorb, exp_flags in cases:
                with self.subTest(n_fills=n_fills, slip_t=slip_t):
                    case_dir = tdir / f"case_{n_fills}_{int(slip_t)}"
                    state_dir = case_dir / "state"
                    snaps = state_dir / "snapshots"
                    snaps.mkdir(parents=True, mode=0o700)
                    env = {**base_env, "ATS_TELEMETRY_DIR": str(state_dir), "HOME": str(case_dir), "TMPDIR": str(case_dir)}
                    days_used = post_days[:n_fills]
                    through_day = days_used[-1]
                    entry_px = 28028.0 - slip_t * 0.25  # SHORT fill worse by slip_t ticks vs 28028.0 next open
                    log_lines = [
                        f"{days_used[0]} 08:25:00.000 session close enabled=True, fees per micro=2.0\n",
                        f"{days_used[0]} 08:25:00.010 trading hours 08:30-15:00 MaxMicros=5 ProfitTarget=3000 EnableNight=False AbandonBelowRoom=300\n",
                        f"{days_used[0]} 08:25:00.020 FastEval50K v48, module spd081_e2e\n",
                    ]
                    for i, ds in enumerate(days_used):
                        sig = f"FPS1_{n_fills:02d}_{int(slip_t):02d}_{i:024d}"
                        gross = (entry_px - 28000.0) * 2.0 * 5
                        log_lines += [
                            f"{ds} 08:29:00.000 session {ds}, confirmed cash 50000.00, model 0.00, floor -2000.00, room 2000.00, daily 0.00, status trading\n",
                            f"{ds} 08:30:00.000 live on MNQ 03-27, start 28050.00, yardstick 555.625, room 2000.00\n",
                            f"{ds} 11:15:00.210 retired {sig}, flat and cleaned up, recovery marker cleared, status trading\n",
                            f"{ds} 11:15:00.220 waiting: TELEMETRY_V1 " + json.dumps({
                                "v": 1, "event": "trade_complete", "ts": f"{ds}T11:15:00.220-06:00",
                                "bot": "FastEval50K", "build": "v48", "tradingDate": ds,
                                "slot": "VORB", "side": "SHORT", "entrySignal": "FPS1",
                                "qtyRequested": 5, "qtyFilled": 5, "fillCount": 1, "entrySpanMs": 0,
                                "signalPrice": 28028.0, "avgEntryPrice": entry_px, "entrySlipTicks": slip_t,
                                "exitReason": "FPX", "expectedExitPrice": 28000.0, "avgExitPrice": 28000.0,
                                "exitSlipTicks": 0.0, "mfeTicks": 120.0, "maeTicks": 10.0,
                                "grossUSD": gross, "actualFeeUSD": 5.0, "modeledFeeUSD": 10.0,
                                "netActualUSD": gross - 5.0, "netModeledUSD": gross - 10.0, "driftUSD": 5.0,
                                "holdSeconds": 8099.0, "yardstick": 555.625, "roomBefore": 2000.0,
                                "stopTicks": 400.0, "targetTicks": 500.0,
                            }, separators=(",", ":")) + "\n",
                        ]
                    log_path = snaps / "lucid_e1_FastEval50K.log"
                    log_path.write_text("".join(log_lines), encoding="utf-8")

                    def run_cli(*argv):
                        r = subprocess.run([sys.executable, "-B", *argv], cwd=ROOT, env=env, capture_output=True, text=True, timeout=60)
                        self.assertEqual(r.returncode, 0, f"{argv}\nstdout={r.stdout}\nstderr={r.stderr}")
                        return r.stdout

                    ing = json.loads(run_cli("ingest.py", "--strategy-log", str(log_path), "--firm", "lucid", "--alias", "lucid_e1", "--bot", "FastEval50K", "--json"))
                    self.assertEqual((ing["errors"], ing["rejected"]), (0, 0))

                    drift_path = case_dir / "drift.json"
                    run_cli("drift_audit.py", "--bars", str(bars_path), "--days", "all", "--through", through_day, "--write-json", str(drift_path), "--json")
                    saved = json.loads(drift_path.read_text())
                    ss = saved["summary"]
                    self.assertEqual((ss["fills"], ss["total_slip_measured"], ss["vorb_entry_measured"]), (n_fills, n_fills, n_fills))
                    self.assertAlmostEqual(ss["mean_total_ticks"], slip_t, places=6)
                    self.assertAlmostEqual(ss["mean_vorb_entry_ticks"], slip_t, places=6)
                    self.assertEqual((ss["overall_slip_regime"], ss["vorb_entry_regime"]), (exp_ov, exp_vorb))

                    rep_json = json.loads(run_cli("report.py", "--days", "all", "--through", through_day, "--drift-json", str(drift_path), "--json"))
                    got_flags = {r["flag"]: r["priority"] for r in rep_json["recommendations"] if r["flag"] in slip_flags}
                    self.assertEqual(got_flags, exp_flags)
                    rep_md = run_cli("report.py", "--days", "all", "--through", through_day, "--drift-json", str(drift_path))
                    self.assertIn(f"Round trip **{exp_ov}** · mean {slip_t:+.2f} ticks (normal +3.8) on {n_fills} complete of {n_fills} fills", rep_md)
                    self.assertIn(f"VORB entry **{exp_vorb}** · mean {slip_t:+.2f} ticks (normal +6.9) on {n_fills} measured of {n_fills} fills", rep_md)
                    for fl, prio in exp_flags.items():
                        self.assertIn(f"**P{prio} {fl}**", rep_md)
                    self.assertNotIn(schema.MASK, rep_md)


class Cycle16HardeningTests(unittest.TestCase):
    def test_spd046_superseded_runs_archive_mtime_and_fleet_continuity(self):
        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            env = {**os.environ, "ATS_TELEMETRY_DIR": str(tdir)}
            snaps = tdir / "snapshots"
            arch = snaps / "archive"
            arch.mkdir(parents=True)

            # Fixture 1: v46 cap 1 (no stop, ends Dec 21) + v48 log (starts Dec 22 16:04) -> Dec 22 09:00 is conditional default 40!
            (snaps / "lucid_e1_v46.log").write_text(
                "2026-12-21 08:25:00.000 session close enabled=True\n"
                "2026-12-21 08:25:00.010 trading hours 08:30-15:00 MaxMicros=1\n"
                "2026-12-21 08:25:00.020 FastEval50K v46, module old\n"
                "2026-12-21 10:00:00.000 session end note\n"
            )
            (snaps / "lucid_e1_FastEval50K.log").write_text(
                "2026-12-22 16:04:00.000 session close enabled=True\n"
                "2026-12-22 16:04:00.010 trading hours 08:30-15:00 MaxMicros=40\n"
                "2026-12-22 16:04:00.020 FastEval50K v48, module new\n"
            )
            with patch.dict(os.environ, env), closing(store.connect()) as db:
                ev = drift_audit.Evidence(db)
            who = ("lucid_e1", "FastEval50K")
            cfg, running, proven = ev.settings_provenance(who, datetime(2026, 12, 22, 9, 0, 0, tzinfo=schema.CT))
            self.assertEqual(cfg["MaxMicros"], 40)
            self.assertTrue(running)      # EOF supersession is unknown coverage, NOT explicit NotRunning!
            self.assertFalse(proven)

            # Fixture 2: Archive file mtime today must NOT advance evidence.seen!
            arch_log = arch / "lucid_e1_FastEval50K_v48_2026-12-23.log"
            arch_log.write_text(
                "2026-12-23 08:25:00.000 session close enabled=True\n"
                "2026-12-23 08:25:00.010 trading hours 08:30-15:00 MaxMicros=40\n"
                "2026-12-23 08:25:00.020 FastEval50K v48, module arch\n"
                "2026-12-23 09:20:00.000 flat\n"
            )
            # Active log replaced with v49 on Dec 28!
            (snaps / "lucid_e1_FastEval50K.log").write_text(
                "2026-12-28 08:25:00.000 session close enabled=True\n"
                "2026-12-28 08:25:00.010 trading hours 08:30-15:00 MaxMicros=40\n"
                "2026-12-28 08:25:00.020 FastEval50K v49, module v49\n"
            )
            parsed_arch = drift_audit.read_log(arch_log, "lucid", "lucid_e1", "FastEval50K", is_archive=True)
            self.assertEqual(parsed_arch["seen"], datetime(2026, 12, 23, 9, 20, 0, tzinfo=schema.CT))
            with patch.dict(os.environ, env), closing(store.connect()) as db:
                ev2 = drift_audit.Evidence(db)
            cfg2, _, proven2 = ev2.settings_provenance(who, datetime(2026, 12, 23, 9, 15, 0, tzinfo=schema.CT), build="v48")
            self.assertEqual((cfg2["MaxMicros"], proven2), (40, True))

            # Fixture 3: Fleet-only cap proof requires continuous run_since + matching build (rejects same-build restart & build mismatch).
            arch_log.unlink()
            with patch.dict(os.environ, env), closing(store.connect()) as db:
                with db:
                    store.insert(db, schema.validate({
                        "event": "ops_health", "source": "fleet", "ts": "2026-12-23T14:31:00Z",
                        "tradingDate": "2026-12-23", "firm": "lucid", "alias": "lucid_e1",
                        "bot": "FastEval50K", "build": "v48", "maxMicros": 40,
                        "runSince": "2026-12-23T08:25:00-06:00", "status": "OK",
                    }))
                ev_fl = drift_audit.Evidence(db)
                # Matching build v48 after runSince 08:25 -> proven!
                self.assertEqual(
                    ev_fl.settings_provenance(who, datetime(2026, 12, 23, 9, 15, 0, tzinfo=schema.CT), build="v48", firm="lucid")[2],
                    True,
                )
                # Competing build v49 -> rejected (conditional)!
                self.assertEqual(
                    ev_fl.settings_provenance(who, datetime(2026, 12, 23, 9, 15, 0, tzinfo=schema.CT), build="v49", firm="lucid")[2],
                    False,
                )
                # Fixture 3b: Archive-only v46 cap 1 with rolling-tail active log (no startup) must NOT apply to v48!
                (snaps / "lucid_e1_FastEval50K.log").write_text("2026-12-23 09:00:00.000 rolling tail no banner\n")
                old_arch = arch / "lucid_e1_FastEval50K_v46_2026-12-21.log"
                old_arch.write_text(
                    "2026-12-21 08:25:00.000 session close enabled=True\n"
                    "2026-12-21 08:25:00.010 trading hours 08:30-15:00 MaxMicros=1\n"
                    "2026-12-21 08:25:00.020 FastEval50K v46, module old\n"
                    "2026-12-21 15:00:00.000 flat\n"
                )
                ev_arch_bound = drift_audit.Evidence(db)
                cfg_ab, _, proven_ab = ev_arch_bound.settings_provenance(
                    who, datetime(2026, 12, 23, 9, 15, 0, tzinfo=schema.CT), build="v48", firm="lucid"
                )
                self.assertEqual((cfg_ab["MaxMicros"], proven_ab), (40, True))  # Fleet v48 proves 40, not old v46 cap 1!
                old_arch.unlink()

                # Fixture 3c: Explicit standalone watchdog stop (rolling tail without startup header) blocks Fleet proof!
                (snaps / "lucid_e1_FastEval50K.log").write_text(
                    "2026-12-23 08:45:00.000 watchdog stopped\n"
                )
                ev_stopped = drift_audit.Evidence(db)
                _, run_st, prov_st = ev_stopped.settings_provenance(
                    who, datetime(2026, 12, 23, 9, 15, 0, tzinfo=schema.CT), build="v48", firm="lucid"
                )
                self.assertEqual((run_st, prov_st), (False, False))

                # Fixture 3c2: Same-session active v47 cap 1 must NOT certify or override MaxMicros for v48!
                (snaps / "lucid_e1_FastEval50K.log").write_text(
                    "2026-12-23 08:25:00.000 session close enabled=True\n"
                    "2026-12-23 08:25:00.010 trading hours 08:30-15:00 MaxMicros=1\n"
                    "2026-12-23 08:25:00.020 FastEval50K v47, module oldv47\n"
                )
                ev_mism = drift_audit.Evidence(db)
                cfg_m, _, prov_m = ev_mism.settings_provenance(
                    who, datetime(2026, 12, 23, 9, 15, 0, tzinfo=schema.CT), build="v48", firm="lucid"
                )
                self.assertEqual(cfg_m["MaxMicros"], 40)
                (snaps / "lucid_e1_FastEval50K.log").unlink()

                # Fixture 3d (B2): Real fleet_eval.py restart summary omits account from evidence and puts RESTART in problems[alias]!
                with db:
                    for ev_row in schema.snapshots(
                        {
                            "slot": "open",
                            "checkedUtc": "2026-12-23T15:05:14+00:00",
                            "healthy": False,
                            "accounts": {},
                            "problems": {"lucid_e1": ["RESTART"]},
                            "evidence": {},
                        },
                        "fleet",
                        {},
                        "2026-12-23T15:05:14+00:00",
                    ):
                        store.insert(db, ev_row)
                ev_restart = drift_audit.Evidence(db)
                self.assertEqual(
                    ev_restart.settings_provenance(who, datetime(2026, 12, 23, 9, 15, 0, tzinfo=schema.CT), build="v48", firm="lucid")[2],
                    False,
                )

    def test_spd052_and_spd078_trigger_bar_clock_bounds_and_parity(self):
        # 1. Six arithmetic offsets with independently proven triggerBar (-50..+120000 ms, 300 ms submit-to-fill).
        trig = datetime(2026, 12, 29, 9, 0, 0, tzinfo=schema.CT)
        cases = [(-50, 250), (50, 350), (59999, 60299), (60000, 60300), (60050, 60350), (120000, 120300)]
        for offset_ms, want_bar_ms in cases:
            sub = trig + timedelta(milliseconds=offset_ms)
            fill = sub + timedelta(milliseconds=300)
            exit_t = fill + timedelta(minutes=5)
            raw = dict(
                slot="VORB", signal="FPS1_abc", side=-1, qty=1, stop=400.0, target=500.0,
                before=50000.0, room=2000.0, submitted=sub, triggerBar=trig,
                entries=[(fill, 1, 28028.0, "O1")], exits=[(exit_t, 1, 28000.0, "O2")],
                brackets={}, ids=set(), gross=56.0, modeled=54.0, cash=50055.0, reason="FPX",
                day="2026-12-29", yardstick=555.625, lowers=[-20.0], uppers=[20.0],
            )
            t = drift_audit.close_trade(raw, "2026-12-29", {"firm": "lucid", "alias": "a", "bot": "FastEval50K", "build": "v48"})
            self.assertEqual((t["submitToFillMs"], t["barCloseToFillMs"]), (300, want_bar_ms))

            # Without explicit triggerBar: close_trade leaves barCloseToFillMs=None (never floors submitted!).
            raw_no_trig = {k: v for k, v in raw.items() if k != "triggerBar"}
            t_no = drift_audit.close_trade(raw_no_trig, "2026-12-29", {"firm": "lucid", "alias": "a", "bot": "FastEval50K", "build": "v48"})
            self.assertEqual(t_no["submitToFillMs"], 300)
            self.assertIsNone(t_no["barCloseToFillMs"])
            t_no["entryBar"] = drift_audit.minute_of(fill, date(2026, 12, 29))
            t_no["exitBar"] = drift_audit.minute_of(exit_t, date(2026, 12, 29))
            m_trade = dict(
                slot="VORB", side=-1, qty=1, stop=400.0, target=500.0, decided=960, triggerMinute=960,
                fill=961, exitBar=966, flat=1095, signal=28028.0, entry=28028.0, exit=28000.0,
                reason="FPX", fee=2.0, net=54.0, room=2000.0,
            )
            m_row = drift_audit.matched(t_no, m_trade)
            if offset_ms == 120000:
                self.assertFalse(m_row["barMatch"])
                self.assertIsNone(m_row["barCloseToFillMs"])
            else:
                self.assertTrue(m_row["barMatch"])
                self.assertEqual(m_row["barCloseToFillMs"], want_bar_ms)

        # 2. UTC offset conversion equivalence + Night 59-minute triggerMinute anchor.
        utc_ts = schema.parse_log_ts("2026-12-29T15:00:00.5000000Z")
        ct_ts = schema.parse_log_ts("2026-12-29T09:00:00.5000000-06:00")
        self.assertEqual(utc_ts, ct_ts)
        night_fill = datetime(2026, 12, 28, 22, 59, 0, 500000, tzinfo=schema.CT)  # 17:00 + 359 min
        t_night = {
            "slot": "Night", "side": "LONG", "source": "legacy_log", "build": "v48",
            "entrySignal": "FPN1", "settlement": "CONFIRMED", "tradingDate": "2026-12-29",
            "entry": night_fill, "exit": night_fill + timedelta(minutes=10), "exactEntryTime": True,
            "entryBar": 360, "exitBar": 370, "qtyFilled": 1, "qtyRequested": 1, "fillCount": 1,
            "stopTicks": 100.0, "targetTicks": 200.0, "roomBefore": 2000.0, "avgEntryPrice": 28000.0,
            "expectedExitPrice": 28010.0, "avgExitPrice": 28010.0, "exitReason": "FPX",
            "actualFeeUSD": 1.0, "modeledFeeUSD": 2.0, "netActualUSD": 19.0, "netModeledUSD": 18.0,
            "signalPrice": 28000.0, "entrySlipTicks": 0.0, "exitSlipTicks": 0.0,
        }
        m_night = dict(
            slot="Night", side=1, qty=1, stop=359, target=200.0, decided=355, triggerMinute=359,
            fill=360, exitBar=370, flat=930, signal=28000.0, entry=28000.0, exit=28010.0,
            reason="FPX", fee=2.0, net=18.0, room=2000.0,
        )
        self.assertEqual(drift_audit.matched(t_night, m_night)["barCloseToFillMs"], 500)

        # 3. Full-precision clock gate: 49.00+1.0=50.00 passes, 49.04+1.0=50.04 fails, 750ms fails, contradiction fails!
        self.assertEqual(schema.compute_clock_bounds([-20.0], [49.0])[2], 50.0)
        self.assertGreater(schema.compute_clock_bounds([-20.0], [49.04])[2], 50.0)
        self.assertGreater(schema.compute_clock_bounds([749.0], [779.0])[2], 50.0)
        self.assertIsNone(schema.compute_clock_bounds([25.0], [10.0])[2])

        # 4. Exact numerical parity on fractional 0.2 ticks and 0..45 -> 2 files via write_execution_physics.
        with tempfile.TemporaryDirectory() as td:
            tdp = Path(td)
            out = tdp / "phys.json"
            seen_bytes = set()
            sessions = []
            for k in range(1, 46):
                ds = (date(2026, 12, 28) + timedelta(days=k)).isoformat()
                sessions.append({
                    "alias": "a", "tradingDate": ds,
                    "trades": [{
                        "status": "MATCHED", "settlement": "CONFIRMED", "bot": "FastEval50K", "build": "v48",
                        "slot": "VORB" if k <= 15 else "VBreak2", "signalBar": "09:00" if k <= 15 else "11:30",
                        "liveQty": 5 if k <= 15 else 10, "entryVsNextOpenTicks": 0.2, "exitSlipTicks": 0.2,
                        "liveExitReason": "StopLoss" if k % 2 else "ProfitTarget", "liveActualFeeUSD": 5.0,
                        "submitToFillMs": 400.0, "barCloseToFillMs": 500.0,
                        "clockOffsetMinMs": -20.0, "clockOffsetMaxMs": 49.0 if k != 2 else 49.04,
                        "clockOffsetBoundMs": 50.0 if k != 2 else 50.04,
                    }],
                })
                drift_audit.write_execution_physics({"sessions": sessions}, out)
                seen_bytes.add(out.read_bytes())
            self.assertEqual(len(seen_bytes), 2)
            final_doc = json.loads(out.read_text())
            self.assertEqual(final_doc["v48_distinct_trades"], 30)
            self.assertEqual(final_doc["leg_slippage_ticks"]["entry"]["mean"], 0.2)
            self.assertEqual(final_doc["latency_ms"]["fill_latency"]["submit_to_fill"]["n"], 29)  # k=2 (50.04ms) rejected!
            with self.assertRaises(ValueError):
                drift_audit.write_execution_physics({"sessions": sessions}, tdp / "bad31.json", min_required=31)

        # 5. B10 (7th fractional digit 49.0001 + 1.0 = 50.0001 > 50.0), B11 (rejection comment 'at this time'),
        #    B12 (late callback after closure does not create ambiguous second fill_latency), B7/B8/B9 physics checks.
        _, t_seen = schema.parse_log_ts_100ns("2026-12-29T09:00:00.0490001-06:00")
        _, t_brok = schema.parse_log_ts_100ns("2026-12-29T09:00:00.0000000-06:00")
        self.assertGreater(schema.compute_clock_bounds([-20.0], [schema.delta_ms_100ns(t_seen, t_brok)])[2], 50.0)

        # B11 + B12 (updated for SPD-089): rejection comment containing 'at this time', post-close cancel
        # within [0, 5s) tightens bounds, callback at >= 5s or non-cancel post-close callback is ignored,
        # and read_ticks inside [-2s, 5s) holds the row back until >= 5s elapses.
        lines_b11_12 = [
            "2026-12-29 08:25:00.000 session close enabled=True\n",
            "2026-12-29 08:25:00.010 FastEval50K v48, module b11\n",
            "2026-12-29 09:00:00.100 submitting open entry FPS1_x side -1 qty 1 stop 400 target 500 ticks, CT deadline 2026-12-29T11:15:00, cash 50000.00, model 0.00, room 2000.00\n",
            "2026-12-29 09:00:00.120 order ORD1 FPS1_x () SellShort Rejected qty 1 filled 0 stop 0 limit 0 error OrderRejected Cannot submit at this time OCO  at 2026-12-29T09:00:00.1100000-06:00\n",
            "2026-12-29 09:00:00.400 execution E1 order ORD2 FPS1_x SellShort qty 1 price 28000 signal  at 2026-12-29T09:00:00.3800000-06:00 commission 0\n",
            "2026-12-29 11:15:00.100 execution E2 order ORD3 FPX1_FPS1_x BuyToCover qty 1 price 27990 signal FPS1_x at 2026-12-29T11:15:00.0800000-06:00 commission 0\n",
            "2026-12-29 11:15:00.105 closed short 1 micros, 28000 -> 27990 (FPX1_FPS1_x), model 18.00, daily 18.00 on 2026-12-29\n",
        ]
        _, closed_t = schema.parse_log_ts_100ns("2026-12-29T11:15:00.105-06:00")
        held = []
        fl_held = schema.extract_fill_latencies(
            lines_b11_12, context={"firm": "lucid", "alias": "a"},
            read_ticks=closed_t + 10_000_000, pending=held,
        )
        self.assertEqual(fl_held, [])
        self.assertEqual(held, ["FPS1_x"])
        lines_cancel_in_window = lines_b11_12 + [
            "2026-12-29 11:15:00.200 order TGT1 Profit target (FPS1_x) BuyToCover CancelPending qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at 2026-12-29T11:15:00.2000000-06:00\n",
            "2026-12-29 11:15:00.250 order TGT1 Profit target (FPS1_x) BuyToCover Cancelled qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at 2026-12-29T11:15:00.2400000-06:00\n",
        ]
        fl_tight = schema.extract_fill_latencies(
            lines_cancel_in_window, context={"firm": "lucid", "alias": "a"},
            read_ticks=closed_t + schema.POST_CLOSE_WINDOW_100NS,
        )
        self.assertEqual(len(fl_tight), 1)
        # Non-cancel post-close callback inside 5s AND cancel at exactly 5.0000000s must NOT alter the finalized row.
        lines_after_window = lines_cancel_in_window + [
            "2026-12-29 11:15:01.000 order TGT1 Profit target (FPS1_x) BuyToCover Working qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at 2026-12-29T11:15:00.9990000-06:00\n",
            "2026-12-29 11:15:05.105 order TGT1 Profit target (FPS1_x) BuyToCover Cancelled qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at 2026-12-29T11:15:05.1040000-06:00\n",
        ]
        fl_final = schema.extract_fill_latencies(
            lines_after_window, context={"firm": "lucid", "alias": "a"},
            read_ticks=closed_t + schema.POST_CLOSE_WINDOW_100NS,
        )
        self.assertEqual(fl_tight, fl_final)

        # B7 (sparse pooled exit singleton suppressed) & B9 (missing barCloseToFillMs drops BOTH submit & bar latency).
        s_b7_b9 = []
        for k in range(1, 31):
            ds = (date(2026, 12, 28) + timedelta(days=k)).isoformat()
            s_b7_b9.append({
                "alias": "a", "tradingDate": ds,
                "trades": [{
                    "status": "MATCHED", "settlement": "CONFIRMED", "bot": "FastEval50K", "build": "v48",
                    "slot": "VORB", "signalBar": "09:00", "liveQty": 5,
                    "entryVsNextOpenTicks": 1.0,
                    "exitSlipTicks": (2.5 if k == 1 else None),  # Single finite exit!
                    "liveExitReason": "FPX", "liveActualFeeUSD": 5.0,
                    "submitToFillMs": 400.0,
                    "barCloseToFillMs": (None if k == 2 else 500.0),  # k==2 lacks proven trigger bar!
                    "clockOffsetMinMs": -20.0, "clockOffsetMaxMs": 20.0, "clockOffsetBoundMs": 20.0,
                }],
            })
        p_b7_b9 = drift_audit.build_execution_physics({"sessions": s_b7_b9})
        self.assertEqual(p_b7_b9["leg_slippage_ticks"]["exit"]["n"], 0)
        self.assertEqual(p_b7_b9["slot_strata"]["VORB"]["exit_slip_ticks"]["n"], 0)
        self.assertEqual(p_b7_b9["latency_ms"]["fill_latency"]["submit_to_fill"]["n"], 29)
        self.assertEqual(p_b7_b9["latency_ms"]["fill_latency"]["bar_close_to_fill"]["n"], 29)
        # B8/B9: Validator rejects unequal [30, 29] paired fill_latency counts so legacy files are replaced!
        bad_pair = json.loads(json.dumps(p_b7_b9))
        bad_pair["latency_ms"]["fill_latency"]["submit_to_fill"]["n"] = 30
        with self.assertRaises(ValueError):
            drift_audit._validate_execution_physics(bad_pair)

        # B10/B12: Plain-log and persisted fill_latency agree on 7-digit 100-ns rounding (.100 -> .1445001 = 45 ms)!
        lines_100ns = [
            "2026-12-29 08:25:00.000 session close enabled=True\n",
            "2026-12-29 08:25:00.010 FastEval50K v48, module ns\n",
            "2026-12-29 09:00:00.100 submitting open entry FPS1_ns side -1 qty 1 stop 400 target 500 ticks, CT deadline 2026-12-29T11:15:00, cash 50000.00, model 0.00, room 2000.00\n",
            "2026-12-29 09:00:00.160 execution E1 order ORD2 FPS1_ns SellShort qty 1 price 28000 signal  at 2026-12-29T09:00:00.1445001-06:00 commission 0\n",
            "2026-12-29 11:15:00.100 execution E2 order ORD3 FPX1_FPS1_ns BuyToCover qty 1 price 27990 signal FPS1_ns at 2026-12-29T11:15:00.0800000-06:00 commission 0\n",
            "2026-12-29 11:15:00.102 cash expected 50018.00 from 50000.00, gross 20.00, modeled net 18.00, execution fees 0, execution sequence 1\n",
            "2026-12-29 11:15:00.105 closed short 1 micros, 28000 -> 27990 (FPX1_FPS1_ns), model 18.00, daily 18.00 on 2026-12-29\n",
        ]
        with tempfile.TemporaryDirectory() as td2:
            p_ns = Path(td2) / "ns.log"
            p_ns.write_text("".join(lines_100ns))
            fl_ns = schema.extract_fill_latencies(lines_100ns, context={"firm": "lucid", "alias": "a"})
            log_ns = drift_audit.read_log(p_ns, "lucid", "a", "FastEval50K")
            self.assertEqual(fl_ns[0]["submitToFillMs"], 45.0)
            self.assertEqual(log_ns["trades"][0]["submitToFillMs"], 45)


class Cycle20HardeningTests(unittest.TestCase):
    """Acceptance proofs for Issue #19 (SPD-089, SPD-090)."""

    def _base_trade_lines(self, day, build, sig, *, close_ms="105", cancel_at=None, extra_after=()):
        lines = [
            f"{day} 08:25:00.000 session close enabled=True\n",
            f"{day} 08:25:00.010 trading hours 08:30-15:00 MaxMicros=5 ProfitTarget=3025 EnableNight=False AbandonBelowRoom=300\n",
            f"{day} 08:25:00.020 FastEval50K {build}, module m_{build}\n",
            f"{day} 08:29:00.000 session {day}, confirmed cash 50000.00, model 0.00, floor -2000.00, room 2000.00, daily 0.00, status trading\n",
            f"{day} 08:30:00.000 live on MNQ 03-27, start 28050.00, yardstick 555.625, room 2000.00\n",
            f"{day} 09:00:00.100 submitting open entry {sig} side -1 qty 1 stop 400 target 500 ticks, CT deadline {day}T11:15:00, cash 50000.00, model 0.00, room 2000.00\n",
            f"{day} 09:00:00.180 order ORD1 {sig} () SellShort Filled qty 1 filled 1 stop 0 limit 0 error NoError  OCO  at {day}T09:00:00.1400000-06:00\n",
            f"{day} 09:00:00.182 execution E1 order ORD1 {sig} SellShort qty 1 price 28000 signal  at {day}T09:00:00.1400000-06:00 commission 0\n",
            f"{day} 11:15:00.100 execution E2 order ORD2 Stop loss BuyToCover qty 1 price 27990 signal {sig} at {day}T11:15:00.0800000-06:00 commission 0\n",
            f"{day} 11:15:00.102 cash expected 50018.00 from 50000.00, gross 20.00, modeled net 18.00, execution fees 0, execution sequence 1\n",
            f"{day} 11:15:00.{close_ms} closed short 1 micros, 28000 -> 27990 (Stop loss), model 18.00, daily 18.00 on {day}\n",
        ]
        if cancel_at:
            for line_text in cancel_at:
                lines.append(line_text)
        lines.extend(extra_after)
        return lines

    def test_spd089_post_close_boundaries_and_synthetic_live_bounds(self):
        # Exact half-open window [0, 50_000_000) ticks, negative skew [-20_000_000, 0), and synthetic 41 ms (Dec 21) / 31 ms (Dec 23) cases.
        day = "2026-12-23"
        sig = "FPS1_bound"
        _, closed_t = schema.parse_log_ts_100ns(f"{day}T11:15:00.105-06:00")
        base = self._base_trade_lines(day, "v48", sig)
        # Without post-close cancel: lower = 100 - 140 = -40 (adj -41), upper = 180 - 140 = +40 (adj +41) -> 41 ms.
        # Now test exact Dec 21 (80 -> 41.0 ms) and Dec 23 (78 -> 31.0 ms) sanitized fixtures!
        def make_fixture(fday, fbuild, fsig, entry_sub_ms, entry_seen_ms, entry_brok_ms, cancel_req_ms, cancel_seen_ms, cancel_brok_ms):
            return [
                f"{fday} 08:25:00.000 session close enabled=True\n",
                f"{fday} 08:25:00.020 FastEval50K {fbuild}, module f_{fbuild}\n",
                f"{fday} 09:00:00.{entry_sub_ms:03d} submitting open entry {fsig} side 1 qty 1 stop 400 target 500 ticks, CT deadline {fday}T11:15:00, cash 50000.00, model 0.00, room 2000.00\n",
                f"{fday} 09:00:00.{entry_seen_ms:03d} execution E1 order O1 {fsig} Buy qty 1 price 28000 signal  at {fday}T09:00:00.{entry_brok_ms:03d}0000-06:00 commission 0\n",
                f"{fday} 11:15:00.100 execution E2 order O2 Stop loss Sell qty 1 price 27990 signal {fsig} at {fday}T11:15:00.0700000-06:00 commission 0\n",
                f"{fday} 11:15:00.102 cash expected 49978.00 from 50000.00, gross -20.00, modeled net -22.00, execution fees 0, execution sequence 1\n",
                f"{fday} 11:15:00.105 closed long 1 micros, 28000 -> 27990 (Stop loss), model -22.00, daily -22.00 on {fday}\n",
                f"{fday} 11:15:00.{cancel_req_ms:03d} order T1 Profit target ({fsig}) Sell CancelPending qty 1 filled 0 stop 0 limit 28100 error NoError  OCO E1 at {fday}T11:15:00.{cancel_req_ms:03d}0000-06:00\n",
                f"{fday} 11:15:00.{cancel_seen_ms:03d} order T1 Profit target ({fsig}) Sell Cancelled qty 1 filled 0 stop 0 limit 28100 error NoError  OCO E1 at {fday}T11:15:00.{cancel_brok_ms:03d}0000-06:00\n",
                f"{fday} 11:15:06.000 flat\n",
            ]

        # Dec 21 v46: pre-close [-80, 42] -> post-close cancel tightens to [-41.0, 27.0] => 41.0 ms.
        dec21 = make_fixture("2026-12-21", "v46", "FPL1_dec21", 100, 220, 179, 200, 266, 240)
        # Dec 23 v48: pre-close [-78, 52] -> post-close cancel tightens to [-28.0, 31.0] => 31.0 ms.
        dec23 = make_fixture("2026-12-23", "v48", "FPL1_dec23", 100, 228, 177, 200, 257, 227)
        with tempfile.TemporaryDirectory() as td:
            for lines_fix, want_bound, fday, fbuild in (
                (dec21, 41.0, "2026-12-21", "v46"),
                (dec23, 31.0, "2026-12-23", "v48"),
            ):
                p = Path(td) / f"{fday}.log"
                p.write_text("".join(lines_fix))
                fl = schema.extract_fill_latencies(lines_fix, context={"firm": "lucid", "alias": "lucid_e1"})
                self.assertEqual(len(fl), 1)
                fl_bound = max(abs(fl[0]["clockOffsetMinMs"]), abs(fl[0]["clockOffsetMaxMs"]))
                log = drift_audit.read_log(p, "lucid", "lucid_e1", "FastEval50K")
                self.assertEqual(fl_bound, want_bound)
                self.assertEqual(log["trades"][0]["clockOffsetBoundMs"], want_bound)
                self.assertEqual(log["trades"][0]["clockOffsetMinMs"], fl[0]["clockOffsetMinMs"])
                self.assertEqual(log["trades"][0]["clockOffsetMaxMs"], fl[0]["clockOffsetMaxMs"])
                self.assertLessEqual(want_bound, schema.MAX_CLOCK_OFFSET_BOUND_MS)

        # Boundary tests: negative skew (-2s held, -2.001s emitted), 0 (held), 4.9999999s (accepted/held), exact 5.0000000s (excluded/emitted).
        for delta_ticks, want_held in (
            (-schema.POST_CLOSE_SKEW_100NS - 1, False),
            (-schema.POST_CLOSE_SKEW_100NS, True),
            (0, True),
            (schema.POST_CLOSE_WINDOW_100NS - 1, True),
            (schema.POST_CLOSE_WINDOW_100NS, False),
            (schema.POST_CLOSE_WINDOW_100NS + 10_000_000, False),
        ):
            pend = []
            res = schema.extract_fill_latencies(
                base, context={"firm": "lucid", "alias": "a"}, read_ticks=closed_t + delta_ticks, pending=pend
            )
            self.assertEqual((len(res) == 0, bool(pend)), (want_held, want_held), f"delta={delta_ticks}")

        # Exact half-open callback acceptance: 4.9999999s accepted vs exact 5.0000000s rejected (both schema.py and drift_audit.py).
        lines_just_below = self._base_trade_lines(
            day, "v48", sig,
            cancel_at=[
                f"{day} 11:15:05.1049999 order T1 Profit target ({sig}) BuyToCover CancelPending qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at {day}T11:15:05.1049999-06:00\n",
                f"{day} 11:15:05.1049999 order T1 Profit target ({sig}) BuyToCover Cancelled qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at {day}T11:15:05.1039999-06:00\n",
            ],
        )
        lines_exact_5s = self._base_trade_lines(
            day, "v48", sig,
            cancel_at=[
                f"{day} 11:15:05.1050000 order T1 Profit target ({sig}) BuyToCover CancelPending qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at {day}T11:15:05.1050000-06:00\n",
                f"{day} 11:15:05.1050000 order T1 Profit target ({sig}) BuyToCover Cancelled qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at {day}T11:15:05.1040000-06:00\n",
            ],
        )
        fl_below = schema.extract_fill_latencies(lines_just_below, context={"firm": "lucid", "alias": "a"})[0]
        fl_exact = schema.extract_fill_latencies(lines_exact_5s, context={"firm": "lucid", "alias": "a"})[0]
        fl_base = schema.extract_fill_latencies(base, context={"firm": "lucid", "alias": "a"})[0]
        self.assertLess(max(abs(fl_below["clockOffsetMinMs"]), abs(fl_below["clockOffsetMaxMs"])),
                        max(abs(fl_base["clockOffsetMinMs"]), abs(fl_base["clockOffsetMaxMs"])))
        self.assertEqual(fl_exact, fl_base)
        with tempfile.TemporaryDirectory() as td:
            p_ex = Path(td) / "ex.log"
            p_ex.write_text("".join(lines_exact_5s))
            p_bs = Path(td) / "bs.log"
            p_bs.write_text("".join(base))
            os.utime(p_ex, ns=(closed_t * 100 + 6_000_000_000, closed_t * 100 + 6_000_000_000))
            os.utime(p_bs, ns=(closed_t * 100 + 6_000_000_000, closed_t * 100 + 6_000_000_000))
            t_ex = drift_audit.read_log(p_ex, "lucid", "a", "FastEval50K")["trades"][0]
            t_bs = drift_audit.read_log(p_bs, "lucid", "a", "FastEval50K")["trades"][0]
            self.assertEqual(t_ex["clockOffsetBoundMs"], t_bs["clockOffsetBoundMs"])

    def test_spd089_ingest_deferral_checkpoint_archive_and_rolling_tails(self):
        import ingest

        day, sig = "2026-12-23", "FPS1_def"
        _, closed_t = schema.parse_log_ts_100ns(f"{day}T11:15:00.105-06:00")
        base_lines = self._base_trade_lines(day, "v48", sig)
        cancel_lines = [
            f"{day} 11:15:00.200 order T1 Profit target ({sig}) BuyToCover CancelPending qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at {day}T11:15:00.2000000-06:00\n",
            f"{day} 11:15:00.220 order T1 Profit target ({sig}) BuyToCover Cancelled qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at {day}T11:15:00.2100000-06:00\n",
        ]
        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            snaps = tdir / "snapshots"
            arch = snaps / "archive"
            arch.mkdir(parents=True)
            log_p = snaps / "lucid_e1_FastEval50K.log"
            env = {**os.environ, "ATS_TELEMETRY_DIR": str(tdir)}
            ctx = {"firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K"}

            with patch.dict(os.environ, env), closing(store.connect()) as db:
                # 1. Fresh pull 1s after close -> held back, checkpoint NOT written!
                log_p.write_text("".join(base_lines))
                t_1s = (closed_t + 10_000_000) * 100
                os.utime(log_p, ns=(t_1s, t_1s))
                r1 = {"inserted": 0, "duplicates": 0, "ignored": 0, "rejected": 0, "unchanged": 0}
                ingest.ingest_file(db, log_p, "strategy", ctx, r1)
                self.assertEqual(db.execute("SELECT count(*) FROM exec_timings WHERE kind='fill_latency'").fetchone()[0], 0)
                self.assertEqual(db.execute("SELECT count(*) FROM ingested_sources").fetchone()[0], 0)

                # 2. Failed repull (unrefreshed mtime still 1s) -> remains held back!
                r2 = {"inserted": 0, "duplicates": 0, "ignored": 0, "rejected": 0, "unchanged": 0}
                ingest.ingest_file(db, log_p, "strategy", ctx, r2)
                self.assertEqual(db.execute("SELECT count(*) FROM exec_timings WHERE kind='fill_latency'").fetchone()[0], 0)

                # 3. Active provisional read_log suppresses bounds while archived short log also suppresses bounds!
                provisional_active = drift_audit.read_log(log_p, "lucid", "lucid_e1", "FastEval50K")["trades"][0]
                self.assertIsNone(provisional_active["clockOffsetBoundMs"])
                arch_p = arch / "lucid_e1_FastEval50K_v48_2026-12-23.log"
                arch_p.write_text("".join(base_lines))
                t_10s = (closed_t + 100_000_000) * 100
                os.utime(arch_p, ns=(t_10s, t_10s))
                provisional_arch = drift_audit.read_log(arch_p, "lucid", "lucid_e1", "FastEval50K", is_archive=True)["trades"][0]
                self.assertIsNone(provisional_arch["clockOffsetBoundMs"])
                arch_p.unlink()

                # 4. Unchanged byte-size repull with refreshed mtime >= 5s (simulating slow transfer crossing 5s) -> emits 1st revision & checkpoints.
                os.utime(log_p, ns=(t_10s, t_10s))
                r3 = {"inserted": 0, "duplicates": 0, "ignored": 0, "rejected": 0, "unchanged": 0}
                ingest.ingest_file(db, log_p, "strategy", ctx, r3)
                self.assertEqual(db.execute("SELECT count(*) FROM exec_timings WHERE kind='fill_latency'").fetchone()[0], 1)
                self.assertEqual(db.execute("SELECT count(*) FROM ingested_sources").fetchone()[0], 1)

                # 5. Later pull appends post-close cancel callbacks -> emits 2nd tighter immutable revision; Evidence reconciles to 1 effective tighter bound!
                log_p.write_text("".join(base_lines + cancel_lines))
                os.utime(log_p, ns=(t_10s + 1_000_000_000, t_10s + 1_000_000_000))
                r4 = {"inserted": 0, "duplicates": 0, "ignored": 0, "rejected": 0, "unchanged": 0}
                ingest.ingest_file(db, log_p, "strategy", ctx, r4)
                self.assertEqual(db.execute("SELECT count(*) FROM exec_timings WHERE kind='fill_latency'").fetchone()[0], 2)
                ev = drift_audit.Evidence(db, extra=[log_p])
                self.assertEqual(len(ev.trades), 1)
                self.assertEqual(ev.trades[0]["clockOffsetBoundMs"], 11.0)

                # 6. Rolling tail losing submission emits 0 rows; rolling tail losing banner deduplicates against existing attributed row.
                lost_sub = tdir / "lost_sub.log"
                lost_sub.write_text("".join(base_lines[6:]))
                os.utime(lost_sub, ns=(t_10s, t_10s))
                self.assertEqual(schema.extract_fill_latencies(lost_sub.read_text().splitlines(), context=ctx), [])
                lost_banner = tdir / "lost_banner.log"
                lost_banner.write_text("".join(base_lines[3:] + cancel_lines))
                os.utime(lost_banner, ns=(t_10s, t_10s))
                before_cnt = db.execute("SELECT count(*) FROM exec_timings WHERE kind='fill_latency'").fetchone()[0]
                r5 = {"inserted": 0, "duplicates": 0, "ignored": 0, "rejected": 0, "unchanged": 0}
                ingest.ingest_file(db, lost_banner, "strategy", ctx, r5)
                self.assertEqual(db.execute("SELECT count(*) FROM exec_timings WHERE kind='fill_latency'").fetchone()[0], before_cnt)

    def test_spd089_reconcile_clock_bounds_contradictions_and_provenance_30_signal_parity(self):
        import itertools
        # 1. Pure order-independent intersection, missing pass-through, 3-revision contradiction, internally reversed contradiction.
        obs_contradict = [(0.0, 10.0, "v48"), (20.0, 30.0, "v48"), (5.0, 8.0, "v48")]
        for perm in itertools.permutations(obs_contradict):
            self.assertEqual(drift_audit._reconcile_clock_bounds(perm, trade_build="v48"), (None, None, None))
        for perm in itertools.permutations([(25.0, 10.0, "v48"), (5.0, 8.0, "v48")]):
            self.assertEqual(drift_audit._reconcile_clock_bounds(perm, trade_build="v48"), (None, None, None))
        self.assertEqual(
            drift_audit._reconcile_clock_bounds([(None, None, "v48"), (-80.0, 42.0, "v48"), (-28.0, 31.0, "v48")], trade_build="v48"),
            (-28.0, 31.0, 31.0),
        )
        # 2. Affirmative build provenance: bannerless-only keeps private (lo, hi) but sets bound=None; bannerless cannot tighten attributed; bannerless contradiction suppresses.
        self.assertEqual(
            drift_audit._reconcile_clock_bounds([(-28.0, 31.0, None)], trade_build="v48"),
            (-28.0, 31.0, None),
        )
        self.assertEqual(
            drift_audit._reconcile_clock_bounds([(-28.0, 31.0, None), (-80.0, 42.0, "v48")], trade_build="v48"),
            (-80.0, 42.0, 80.0),
        )
        self.assertEqual(
            drift_audit._reconcile_clock_bounds([(0.0, 10.0, None), (20.0, 30.0, "v48")], trade_build="v48"),
            (None, None, None),
        )

        # 3. 30-signal fixture proving bannerless fill_latency excluded from published fill_latency while entry_dispatch stays 30 across BOTH drift_audit and tbbo!
        env_harness = os.environ.get("ATS_RESEARCH_HARNESS_DIR")
        harness_ws = next(
            (Path(c) for c in ([env_harness] if env_harness else []) + [ROOT.parents[2] / "research-harness", Path("/mnt/data/ats-strategies/research-harness")] if c and Path(c).is_dir()),
            None,
        )
        self.assertIsNotNone(harness_ws)
        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            env = {**os.environ, "ATS_TELEMETRY_DIR": str(tdir)}
            with patch.dict(os.environ, env), closing(store.connect()) as db:
                with db:
                    for k in range(1, 31):
                        ds = (date(2026, 12, 28) + timedelta(days=k)).isoformat()
                        store.insert(db, schema.validate({
                            "event": "trade_complete", "ts": f"{ds}T11:15:00.000-06:00", "tradingDate": ds,
                            "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v48",
                            "slot": "VORB", "side": "SHORT", "entrySignal": "FPS1",
                            "qtyRequested": 5, "qtyFilled": 5, "fillCount": 1, "entrySpanMs": 0.0,
                            "signalPrice": 28028.0, "avgEntryPrice": 28028.0, "entrySlipTicks": 0.0,
                            "exitReason": "FPX", "expectedExitPrice": 28000.0, "avgExitPrice": 28000.0,
                            "exitSlipTicks": 0.0, "mfeTicks": 120.0, "maeTicks": 10.0,
                            "grossUSD": 280.0, "actualFeeUSD": 5.0, "modeledFeeUSD": 10.0,
                            "netActualUSD": 275.0, "netModeledUSD": 270.0, "driftUSD": 5.0,
                            "holdSeconds": 8099.0, "yardstick": 555.625, "roomBefore": 2000.0,
                            "stopTicks": 400.0, "targetTicks": 500.0,
                        }))
                        store.insert(db, schema.validate({
                            "event": "exec_timing", "kind": "fill_latency", "ts": f"{ds}T09:00:00.4000000-06:00",
                            "tradingDate": ds, "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K",
                            "build": None if k == 1 else "v48",
                            "slot": "VORB", "entrySignal": "FPS1", "submitToFillMs": 300.0,
                            "barCloseToFillMs": 440.0, "clockOffsetMinMs": -20.0, "clockOffsetMaxMs": 20.0,
                        }))
                        store.insert(db, schema.validate({
                            "event": "exec_timing", "kind": "entry_dispatch", "ts": f"{ds}T09:00:00.1500000-06:00",
                            "tradingDate": ds, "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K",
                            "build": "v48", "barToSubMs": 1.0, "totalMs": 10.0,
                        }))
                ev_before = drift_audit.Evidence(db)
                t0 = ev_before.trades[0]
                self.assertEqual((t0["submitToFillMs"], t0["clockOffsetMinMs"], t0["clockOffsetMaxMs"], t0["clockOffsetBoundMs"]), (300.0, -20.0, 20.0, None))

                def build_doc(ev_obj):
                    sessions = []
                    for tr in ev_obj.trades:
                        sessions.append({
                            "alias": tr["alias"], "tradingDate": tr["tradingDate"],
                            "trades": [{
                                "status": "MATCHED", "settlement": "CONFIRMED", "bot": tr["bot"], "build": tr["build"],
                                "slot": tr["slot"], "signalBar": "09:00", "liveQty": tr["qtyFilled"],
                                "entryVsNextOpenTicks": 0.5, "exitSlipTicks": 0.5, "liveExitReason": "FPX",
                                "liveActualFeeUSD": tr["actualFeeUSD"], "submitToFillMs": tr["submitToFillMs"],
                                "barCloseToFillMs": tr["barCloseToFillMs"], "clockOffsetMinMs": tr["clockOffsetMinMs"],
                                "clockOffsetMaxMs": tr["clockOffsetMaxMs"], "clockOffsetBoundMs": tr["clockOffsetBoundMs"],
                                "entryDispatchMs": tr.get("entryDispatchMs"),
                            }],
                        })
                    return {"sessions": sessions}

                doc_before = build_doc(ev_before)
                p_before = drift_audit.build_execution_physics(doc_before)
                self.assertEqual(p_before["latency_ms"]["fill_latency"]["submit_to_fill"]["n"], 29)
                self.assertEqual(p_before["latency_ms"]["entry_dispatch"]["total"]["n"], 30)

                # Verify identical output from research-harness tbbo.build_execution_physics!
                priv_p = tdir / "drift_before.json"
                priv_p.write_text(json.dumps(doc_before))
                sys.path.insert(0, str(harness_ws / "src"))
                try:
                    from harness import tbbo as h_tbbo
                    hb_before = h_tbbo.build_execution_physics(priv_p)
                    self.assertEqual(hb_before["latency_ms"]["fill_latency"]["submit_to_fill"]["n"], 29)
                    self.assertEqual(hb_before["latency_ms"]["entry_dispatch"]["total"]["n"], 30)
                    self.assertEqual(hb_before["source_sha256"], p_before["source_sha256"])

                    # Now add attributed v48 revision for k=1 -> BOTH publishers rise to 30!
                    with db:
                        ds1 = (date(2026, 12, 28) + timedelta(days=1)).isoformat()
                        store.insert(db, schema.validate({
                            "event": "exec_timing", "kind": "fill_latency", "ts": f"{ds1}T09:00:00.4000000-06:00",
                            "tradingDate": ds1, "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K",
                            "build": "v48", "slot": "VORB", "entrySignal": "FPS1", "submitToFillMs": 300.0,
                            "barCloseToFillMs": 440.0, "clockOffsetMinMs": -18.0, "clockOffsetMaxMs": 19.0,
                        }))
                    ev_after = drift_audit.Evidence(db)
                    self.assertEqual(ev_after.trades[0]["clockOffsetBoundMs"], 19.0)
                    doc_after = build_doc(ev_after)
                    p_after = drift_audit.build_execution_physics(doc_after)
                    priv_p2 = tdir / "drift_after.json"
                    priv_p2.write_text(json.dumps(doc_after))
                    hb_after = h_tbbo.build_execution_physics(priv_p2)
                    self.assertEqual(p_after["latency_ms"]["fill_latency"]["submit_to_fill"]["n"], 30)
                    self.assertEqual(hb_after["latency_ms"]["fill_latency"]["submit_to_fill"]["n"], 30)
                    self.assertEqual(hb_after["source_sha256"], p_after["source_sha256"])
                finally:
                    if str(harness_ws / "src") in sys.path:
                        sys.path.remove(str(harness_ws / "src"))

    def test_spd090_reader_side_session_eod_completion_and_immutability(self):
        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            snaps = tdir / "snapshots"
            snaps.mkdir(parents=True)
            env = {**os.environ, "ATS_TELEMETRY_DIR": str(tdir)}
            who = ("lucid_e1", "FastEval50K")

            with patch.dict(os.environ, env), closing(store.connect()) as db:
                with db:
                    # Dec 21 blank rollover written by v47 after v46 traded; Dec 22 blank rollover written by v48 after v47 traded;
                    # Dec 23 populated EOD row stays unchanged; Dec 24 no-trade Fleet + standalone stop returns build=None;
                    # Dec 25 structured session_start + evening legacy HOLD normalized to next trading session!
                    for ds, b_eod, y, rs, conf, mod, flr, re_val, dpnl, drft in (
                        ("2026-12-21", "v47", None, None, -201.0, -200.0, -2000.0, 1799.0, -201.0, -1.0),
                        ("2026-12-22", "v48", None, None, 634.0, 640.0, -1366.0, 2000.0, 835.0, -6.0),
                        ("2026-12-23", "v48", 550.0, 2000.0, -572.0, -578.0, -1366.0, 794.0, -1206.0, 6.0),
                        ("2026-12-24", "v49", None, None, -572.0, -578.0, -1366.0, 794.0, 0.0, 6.0),
                        ("2026-12-25", "v49", None, None, -572.0, -578.0, -1366.0, 794.0, 0.0, 6.0),
                    ):
                        store.insert(db, schema.validate({
                            "event": "session_eod", "ts": f"{ds}T17:01:00.000-06:00", "tradingDate": ds,
                            "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": b_eod,
                            "yardstick": y, "roomStart": rs, "roomEnd": re_val, "floorRel": flr,
                            "confirmedProfit": conf, "modelProfit": mod, "driftUSD": drft, "dayPnl": dpnl,
                            "tradesCount": 0 if y is None else 1, "blockedCount": 0, "holdCount": 0,
                        }))
                    # Dec 21 trade by v46 + Dec 22 trade by v47 + duplicate structured & legacy HOLD/blocked on Dec 22.
                    for ds, b_tr, rb, ys in (("2026-12-21", "v46", 2000.0, 510.0), ("2026-12-22", "v47", 1799.0, 520.0)):
                        store.insert(db, schema.validate({
                            "event": "trade_complete", "ts": f"{ds}T11:15:00.000-06:00", "tradingDate": ds,
                            "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": b_tr,
                            "slot": "VORB", "side": "SHORT", "entrySignal": "FPS1",
                            "qtyRequested": 1, "qtyFilled": 1, "fillCount": 1, "entrySpanMs": 0.0,
                            "signalPrice": 28000.0, "avgEntryPrice": 28000.0, "entrySlipTicks": 0.0,
                            "exitReason": "FPX", "expectedExitPrice": 27990.0, "avgExitPrice": 27990.0,
                            "exitSlipTicks": 0.0, "mfeTicks": 20.0, "maeTicks": 5.0,
                            "grossUSD": 20.0, "actualFeeUSD": 1.0, "modeledFeeUSD": 2.0,
                            "netActualUSD": 19.0, "netModeledUSD": 18.0, "driftUSD": 1.0,
                            "holdSeconds": 100.0, "yardstick": ys, "roomBefore": rb,
                            "stopTicks": 400.0, "targetTicks": 500.0,
                        }))
                    # Dec 22: 2 structured HOLDs + 1 legacy HOLD duplicate -> holdCount must be 2!
                    # Plus 2 BarGap barMinute=0 duplicates + 1 Reserved structured + 1 legacy duplicate -> blockedCount must be 2!
                    store.insert(db, schema.validate({"event": "safety_event", "ts": "2026-12-22T11:15:00-06:00", "tradingDate": "2026-12-22", "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v47", "kind": "HOLD", "detail": "SafetyFault"}))
                    store.insert(db, schema.validate({"event": "safety_event", "ts": "2026-12-22T11:16:02-06:00", "tradingDate": "2026-12-22", "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v47", "kind": "HOLD", "detail": "Cash"}))
                    store.insert(db, schema.validate({"event": "safety_event", "ts": "2026-12-22T11:15:00-06:00", "tradingDate": "2026-12-22", "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": None, "kind": "HOLD", "detail": "legacy dup"}, legacy=True))
                    for bm_ts in ("2026-12-22T11:30:00-06:00", "2026-12-22T11:31:00-06:00"):
                        store.insert(db, schema.validate({"event": "signal_blocked", "ts": bm_ts, "tradingDate": "2026-12-22", "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v47", "slot": "VBreak2", "side": "SHORT", "reason": "BarGap", "signalPrice": 28000.0, "yardstick": 520.0, "room": 1799.0, "dayPnl": 0.0, "intendedQty": 1, "cappedQty": 0, "barMinute": 0}))
                    store.insert(db, schema.validate({"event": "signal_blocked", "ts": "2026-12-22T12:00:00-06:00", "tradingDate": "2026-12-22", "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v47", "slot": "VBreak2", "side": "SHORT", "reason": "Reserved", "signalPrice": 28000.0, "yardstick": 520.0, "room": 1799.0, "dayPnl": 0.0, "intendedQty": 1, "cappedQty": 0}))
                    store.insert(db, schema.validate({"event": "signal_blocked", "ts": "2026-12-22T12:00:00-06:00", "tradingDate": "2026-12-22", "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": None, "slot": "VBreak2", "side": "SHORT", "reason": "Reserved", "signalPrice": None, "yardstick": None, "room": 0.0, "dayPnl": 0.0, "intendedQty": None, "cappedQty": 0}, legacy=True))

                    # Dec 24: Fleet ops_health build=v48 at 15:06, invalidated by standalone watchdog stopped at 15:30!
                    store.insert(db, schema.validate({
                        "event": "ops_health", "source": "fleet", "ts": "2026-12-24T15:06:00-06:00",
                        "tradingDate": "2026-12-24", "firm": "lucid", "alias": "lucid_e1",
                        "bot": "FastEval50K", "build": "v48", "maxMicros": 40,
                        "runSince": "2026-12-24T08:25:00-06:00", "status": "OK",
                    }))
                    # Dec 25: structured session_start + evening legacy HOLD at 2026-12-24T19:00:00-06:00 (normalized to tradingDate 2026-12-25!).
                    store.insert(db, schema.validate({
                        "event": "session_start", "ts": "2026-12-24T17:05:00-06:00", "tradingDate": "2026-12-25",
                        "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v48",
                        "yardstick": 533.25, "roomStart": 1450.0, "activeContract": True,
                    }))
                    store.insert(db, schema.validate({
                        "event": "safety_event", "ts": "2026-12-24T19:00:00-06:00", "tradingDate": "2026-12-24",
                        "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": None,
                        "kind": "HOLD", "detail": "evening legacy",
                    }, legacy=True))
                store.flush_jsonl(db)
                hashes_before = [r[0] for r in db.execute("SELECT event_hash FROM events ORDER BY id")]
                mirror_before = (tdir / "events.jsonl").read_bytes()

                (snaps / "lucid_e1_FastEval50K.log").write_text("2026-12-24 15:30:00.000 watchdog stopped\n")
                ev = drift_audit.Evidence(db)

                v21 = ev.session_eod_view("2026-12-21", who)
                self.assertEqual((v21["build"], v21["yardstick"], v21["roomStart"], v21["tradesCount"], v21["completedByReader"]), ("v46", 510.0, 2000.0, 1, True))
                self.assertEqual((v21["confirmedProfit"], v21["floorRel"], v21["roomEnd"]), (-201.0, -2000.0, 1799.0))

                v22 = ev.session_eod_view("2026-12-22", who)
                self.assertEqual((v22["build"], v22["yardstick"], v22["roomStart"], v22["tradesCount"], v22["blockedCount"], v22["holdCount"], v22["completedByReader"]),
                                 ("v47", 520.0, 1799.0, 1, 2, 2, True))

                v23 = ev.session_eod_view("2026-12-23", who)
                self.assertEqual((v23["build"], v23["yardstick"], v23["roomStart"], v23["completedByReader"]), ("v48", 550.0, 2000.0, False))

                # Dec 24 standalone stop at 15:30 invalidates Fleet build=v48 -> build is None (never rollover v49!).
                v24 = ev.session_eod_view("2026-12-24", who)
                self.assertIsNone(v24["build"])
                self.assertEqual((v24["tradesCount"], v24["holdCount"], v24["completedByReader"]), (0, 0, True))

                # Dec 25 structured session_start populates yardstick/roomStart AND evening Dec 24 19:00 legacy HOLD normalizes to Dec 25!
                v25 = ev.session_eod_view("2026-12-25", who)
                self.assertEqual((v25["yardstick"], v25["roomStart"], v25["holdCount"], v25["completedByReader"]), (533.25, 1450.0, 1, True))

                # audit_session exposes session_eod even on PENDING_BAR_FLUSH and UNSUPPORTED_BOT!
                s_pend = drift_audit.audit_session(ev, None, "2026-12-21", "lucid", "lucid_e1", "FastEval50K")
                self.assertEqual(s_pend["bar_status"], "PENDING_BAR_FLUSH")
                self.assertEqual(s_pend["session_eod"]["build"], "v46")
                s_unsup = drift_audit.audit_session(ev, None, "2026-12-21", "lucid", "lucid_e1", "UnknownBot")
                self.assertEqual(s_unsup["bar_status"], "UNSUPPORTED_BOT")
                self.assertIsNone(s_unsup["session_eod"])

                # Immutable warehouse & events.jsonl unchanged!
                self.assertEqual([r[0] for r in db.execute("SELECT event_hash FROM events ORDER BY id")], hashes_before)
                self.assertEqual((tdir / "events.jsonl").read_bytes(), mirror_before)

    def test_spd090_report_granular_capability_boundaries(self):
        import report

        def run_case(events):
            with tempfile.TemporaryDirectory() as td:
                env = {**os.environ, "ATS_TELEMETRY_DIR": td}
                with patch.dict(os.environ, env), closing(store.connect()) as db:
                    with db:
                        for ev, leg in events:
                            store.insert(db, schema.validate(ev, legacy=leg))
                    sc = report.scorecard(db, days="all")
                    md = report.markdown(sc)
                    return sc, md

        def eod_ev(bot, build, day="2026-12-23"):
            return ({
                "event": "session_eod", "ts": f"{day}T17:00:00-06:00", "tradingDate": day,
                "firm": "lucid", "alias": "lucid_e1", "bot": bot, "build": build,
                "yardstick": 500.0, "roomStart": 2000.0, "roomEnd": 2000.0, "floorRel": -2000.0,
                "confirmedProfit": 0.0, "modelProfit": 0.0, "driftUSD": 0.0, "dayPnl": 0.0,
                "tradesCount": 0, "blockedCount": 0, "holdCount": 0,
            }, False)

        # Known verified non-emitting builds (including session_starts-only + legacy null-build safety row) -> "not logged by this build".
        for label, evs in (
            ("FastEval50K v35..v49", [eod_ev("FastEval50K", "v35", "2026-12-21"), eod_ev("FastEval50K", "v49", "2026-12-22")]),
            ("FastFunded50K v1..v10", [eod_ev("FastFunded50K", "v1", "2026-12-21"), eod_ev("FastFunded50K", "v10", "2026-12-22")]),
            ("MFFU v1..v3", [eod_ev("FastEval50K_MFFU", "v3", "2026-12-21"), eod_ev("FastFunded50K_MFFU", "v1", "2026-12-22")]),
            ("session_starts only + legacy null safety", [
                ({"event": "session_start", "ts": "2026-12-23T08:30:00-06:00", "tradingDate": "2026-12-23", "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v48", "yardstick": 500.0, "roomStart": 2000.0, "activeContract": True}, False),
                ({"event": "safety_event", "ts": "2026-12-23T09:00:00-06:00", "tradingDate": "2026-12-23", "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": None, "kind": "HOLD", "detail": "legacy"}, True),
            ]),
        ):
            with self.subTest(non_emitting=label):
                sc, md = run_case(evs)
                self.assertFalse(sc["granular_events_logged"])
                self.assertEqual((sc["counts"]["signal_evals"], sc["counts"]["order_submits"], sc["counts"]["fills"]), (0, 0, 0))
                self.assertIn("Evaluations not logged by this build · orders submitted not logged by this build · fill executions not logged by this build", md)

        # Empty, below-range (v30), rename-boundary (FastEval50K v34, FastPass50K v34), future (v50/v11/v4), non-version (dev), mixed -> numeric output!
        for label, evs in (
            ("empty window", []),
            ("below range FastEval50K v30", [eod_ev("FastEval50K", "v30")]),
            ("rename boundary FastEval50K v34", [eod_ev("FastEval50K", "v34")]),
            ("rename boundary FastPass50K v34", [eod_ev("FastPass50K", "v34")]),
            ("future FastEval50K v50", [eod_ev("FastEval50K", "v50")]),
            ("future FastFunded50K v11", [eod_ev("FastFunded50K", "v11")]),
            ("future MFFU v4", [eod_ev("FastEval50K_MFFU", "v4")]),
            ("non-version dev", [eod_ev("FastEval50K", "dev")]),
            ("mixed v48 + v50", [eod_ev("FastEval50K", "v48", "2026-12-22"), eod_ev("FastEval50K", "v50", "2026-12-23")]),
            ("unknown bot", [eod_ev("OtherBot", "v1")]),
        ):
            with self.subTest(numeric=label):
                sc, md = run_case(evs)
                self.assertTrue(sc["granular_events_logged"])
                self.assertIn("Evaluations 0 · orders submitted 0 · fill executions 0", md)

    def test_code_review_regressions_b2_b3_s1_s2_s3_n1(self):
        """Targeted regressions for code review findings B2, B3, S1, S2, S3, and N1."""
        import ingest

        day, sig = "2026-12-21", "FPS1_rev"
        _, closed_t = schema.parse_log_ts_100ns(f"{day}T11:15:00.105-06:00")
        t_10s = (closed_t + 100_000_000) * 100
        base = self._base_trade_lines(day, "v46", sig, extra_after=[f"{day} 11:15:06.000 flat\n"])
        tight_cancel = [
            f"{day} 11:15:00.200 order T1 Profit target ({sig}) BuyToCover CancelPending qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at {day}T11:15:00.2000000-06:00\n",
            f"{day} 11:15:00.220 order T1 Profit target ({sig}) BuyToCover Cancelled qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at {day}T11:15:00.2100000-06:00\n",
            f"{day} 11:15:06.000 flat\n",
        ]
        # B2: Archive (rebuild=False, sorts alphabetically before lucid_e1_v46.log) must still enrich & contradict legacy trade!
        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            snaps = tdir / "snapshots"
            arch = snaps / "archive"
            arch.mkdir(parents=True)
            env = {**os.environ, "ATS_TELEMETRY_DIR": str(tdir)}
            (snaps / "lucid_e1_v46.log").write_text("".join(base))
            arch_p = arch / f"lucid_e1_FastEval50K_v46_{day}.log"
            arch_p.write_text("".join(base[:-1] + tight_cancel))
            with patch.dict(os.environ, env), closing(store.connect()) as db:
                ev = drift_audit.Evidence(db)
            self.assertEqual(len(ev.trades), 1)
            self.assertEqual(ev.trades[0]["clockOffsetBoundMs"], 11.0)
            # Archive alone (without _v46.log) must still NOT create trades.
            (snaps / "lucid_e1_v46.log").unlink()
            with patch.dict(os.environ, env), closing(store.connect()) as db:
                ev_only = drift_audit.Evidence(db)
            self.assertEqual(ev_only.trades, [])

        # B3: A new startup header without a banner must clear previous run's build so bannerless timing is NOT certified!
        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            snaps = tdir / "snapshots"
            snaps.mkdir(parents=True)
            env = {**os.environ, "ATS_TELEMETRY_DIR": str(tdir)}
            prev_run = [
                f"{day} 08:00:00.000 session close enabled=True\n",
                f"{day} 08:00:00.020 FastEval50K v48, module prev\n",
                f"{day} 08:10:00.000 watchdog stopped\n",
                f"{day} 08:25:00.000 session close enabled=True\n",
                f"{day} 08:25:00.010 trading hours 08:30-15:00 MaxMicros=5\n",
            ]
            # Follow with trade lines (no second banner!) + structured v48 trade in DB.
            log_p = snaps / "lucid_e1_FastEval50K.log"
            log_p.write_text("".join(prev_run + base[3:-1] + tight_cancel))
            os.utime(log_p, ns=(t_10s, t_10s))
            with patch.dict(os.environ, env), closing(store.connect()) as db:
                with db:
                    store.insert(db, schema.validate({
                        "event": "trade_complete", "ts": f"{day}T11:15:00.105-06:00", "tradingDate": day,
                        "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v48",
                        "slot": "VORB", "side": "SHORT", "entrySignal": "FPS1",
                        "qtyRequested": 1, "qtyFilled": 1, "fillCount": 1, "entrySpanMs": 0.0,
                        "signalPrice": 28000.0, "avgEntryPrice": 28000.0, "entrySlipTicks": 0.0,
                        "exitReason": "StopLoss", "expectedExitPrice": 27990.0, "avgExitPrice": 27990.0,
                        "exitSlipTicks": 0.0, "mfeTicks": 20.0, "maeTicks": 5.0,
                        "grossUSD": 20.0, "actualFeeUSD": 1.0, "modeledFeeUSD": 2.0,
                        "netActualUSD": 19.0, "netModeledUSD": 18.0, "driftUSD": 1.0,
                        "holdSeconds": 8099.0, "yardstick": 555.625, "roomBefore": 2000.0,
                        "stopTicks": 400.0, "targetTicks": 500.0,
                    }))
                ev_b3 = drift_audit.Evidence(db)
            self.assertEqual(len(ev_b3.trades), 1)
            self.assertIsNone(ev_b3.trades[0]["clockOffsetBoundMs"])

        # S1 + S2 + N1: Archive covering 08:00-16:20 sets build; prior-day stop doesn't suppress fresh Fleet;
        # structured 17:00:20 HOLD stays strictly on its structured tradingDate; session_eod_view doesn't mutate self.starts.
        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            snaps = tdir / "snapshots"
            arch = snaps / "archive"
            arch.mkdir(parents=True)
            env = {**os.environ, "ATS_TELEMETRY_DIR": str(tdir)}
            who = ("lucid_e1", "FastEval50K")
            # Archive covers Dec 22 08:00 through 16:20 -> valid active build at 16:00 CT!
            (arch / "lucid_e1_FastEval50K_v47_2026-12-22.log").write_text(
                "2026-12-22 08:00:00.000 session close enabled=True\n"
                "2026-12-22 08:00:00.020 FastEval50K v47, module arch22\n"
                "2026-12-22 16:20:00.000 flat\n"
            )
            # Standalone stop on prior session Dec 23 15:30 must NOT suppress fresh trusted Fleet on Dec 24;
            # same-session standalone stop on Dec 25 14:30 BEFORE a heartbeat-derived Fleet run_since (15:05:51) MUST suppress Fleet!
            (snaps / "lucid_e1_FastEval50K.log").write_text(
                "2026-12-23 15:30:00.000 watchdog stopped\n"
                "2026-12-25 14:30:00.000 watchdog stopped\n"
            )
            with patch.dict(os.environ, env), closing(store.connect()) as db:
                with db:
                    for ds in ("2026-12-22", "2026-12-23", "2026-12-24", "2026-12-25"):
                        store.insert(db, schema.validate({
                            "event": "session_eod", "ts": f"{ds}T17:01:00-06:00", "tradingDate": ds,
                            "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v49",
                            "yardstick": None, "roomStart": None, "roomEnd": 2000.0, "floorRel": -2000.0,
                            "confirmedProfit": 0.0, "modelProfit": 0.0, "driftUSD": 0.0, "dayPnl": 0.0,
                            "tradesCount": 0, "blockedCount": 0, "holdCount": 0,
                        }))
                    store.insert(db, schema.validate({
                        "event": "ops_health", "source": "fleet", "ts": "2026-12-24T15:06:00-06:00",
                        "tradingDate": "2026-12-24", "firm": "lucid", "alias": "lucid_e1",
                        "bot": "FastEval50K", "build": "v48", "maxMicros": 40,
                        "runSince": "2026-12-24T08:25:00-06:00", "status": "OK",
                    }))
                    store.insert(db, schema.validate({
                        "event": "ops_health", "source": "fleet", "ts": "2026-12-25T15:06:00-06:00",
                        "tradingDate": "2026-12-25", "firm": "lucid", "alias": "lucid_e1",
                        "bot": "FastEval50K", "build": "v48", "maxMicros": 40,
                        "runSince": "2026-12-25T15:05:51-06:00", "status": "OK",
                    }))
                    # S2: Structured HOLD at 2026-12-22 17:00:20 carrying tradingDate 2026-12-22 must NOT leak into 2026-12-23!
                    store.insert(db, schema.validate({
                        "event": "safety_event", "ts": "2026-12-22T17:00:20-06:00", "tradingDate": "2026-12-22",
                        "firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K", "build": "v47",
                        "kind": "HOLD", "detail": "SafetyFault",
                    }))
                ev_s = drift_audit.Evidence(db)
            starts_keys_before = set(ev_s.starts.keys())
            self.assertEqual(ev_s.session_eod_view("2026-12-22", who)["build"], "v47")
            self.assertEqual(ev_s.session_eod_view("2026-12-22", who)["holdCount"], 1)
            self.assertEqual(ev_s.session_eod_view("2026-12-23", who)["holdCount"], 0)
            self.assertEqual(ev_s.session_eod_view("2026-12-24", who)["build"], "v48")
            self.assertIsNone(ev_s.session_eod_view("2026-12-25", who)["build"])
            # N1: pure reader did not insert an empty key into self.starts!
            self.assertEqual(set(ev_s.starts.keys()), starts_keys_before)

        # S3: Unterminated truncated local cancel line without trailing newline is deferred until complete (no contradictory revision!).
        with tempfile.TemporaryDirectory() as td:
            tdir = Path(td)
            env = {**os.environ, "ATS_TELEMETRY_DIR": str(tdir)}
            ctx = {"firm": "lucid", "alias": "lucid_e1", "bot": "FastEval50K"}
            log_p = tdir / "local.log"
            trunc_cancel = (
                f"{day} 11:15:00.200 order T1 Profit target ({sig}) BuyToCover CancelPending qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at {day}T11:15:00.2000000-06:00\n"
                f"{day} 11:15:00.220 order T1 Profit target ({sig}) BuyToCover Cancelled qty 1 filled 0 stop 0 limit 27900 error NoError  OCO E1 at {day}T11:15:00"
            )
            log_p.write_text("".join(base[:-1]) + trunc_cancel)
            os.utime(log_p, ns=(t_10s, t_10s))
            with patch.dict(os.environ, env), closing(store.connect()) as db:
                r1 = {"inserted": 0, "duplicates": 0, "ignored": 0, "rejected": 0, "unchanged": 0}
                ingest.ingest_file(db, log_p, "strategy", ctx, r1)
                # Now finish writing the line + newline and re-ingest!
                log_p.write_text("".join(base[:-1] + tight_cancel))
                os.utime(log_p, ns=(t_10s + 1_000_000_000, t_10s + 1_000_000_000))
                r2 = {"inserted": 0, "duplicates": 0, "ignored": 0, "rejected": 0, "unchanged": 0}
                ingest.ingest_file(db, log_p, "strategy", ctx, r2)
                ev_s3 = drift_audit.Evidence(db, extra=[log_p])
            self.assertEqual(ev_s3.trades[0]["clockOffsetBoundMs"], 11.0)


class SyntheticAuditHarness(AuditHarness):
    def _synthetic_doc(self, trade_specs, *, scope_from=None, through="2027-01-31"):
        sessions = []
        base_day = date(2026, 12, 28)
        for idx, spec in enumerate(trade_specs):
            slot = spec["slot"]
            sig_bar = spec.get("signalBar")
            day_s = spec.get("day") or (base_day + timedelta(days=idx)).isoformat()
            tr = {
                "slot": slot,
                "side": "SHORT",
                "status": spec.get("status", "MATCHED"),
                "build": spec.get("build", "v48"),
                "settlement": spec.get("settlement", "CONFIRMED"),
                "liveQty": spec.get("qty", 2),
                "liveQtyRequested": spec.get("qty", 2),
                "entryVsNextOpenTicks": spec.get("entry"),
                "exitVsExpectedTicks": spec.get("exit", 0.0),
                "totalSlipTicks": None if spec.get("entry") is None else spec["entry"] + spec.get("exit", 0.0),
                "exitSlipTicks": spec.get("exit", 0.0),
                "pathDivergence": False,
                "flags": [],
            }
            if sig_bar is not None:
                tr["signalBar"] = sig_bar
            if spec.get("macro"):
                tr["macroReleases0900"] = list(spec["macro"])
            sessions.append({
                "tradingDate": day_s,
                "firm": "lucid",
                "alias": "lane-a",
                "bot": "FastEval50K",
                "bar_status": "COMPLETE",
                "twin_audited": True,
                "liveYardstick": 555.0,
                "twinYardstick": 555.0,
                "yardstickDiffPts": 0.0,
                "yardstickMatch": True,
                "unsettled_trades": 0,
                "flags": [],
                "trades": [tr],
            })
        return {
            "schema": drift_audit.DOCUMENT,
            "generatedUtc": "2027-01-31T21:00:00+00:00",
            "scope": {"from": scope_from, "through": through},
            "bars": {"from": "2026-06-01", "through": f"{through}T16:00", "last_complete_session": through},
            "problem": None,
            "incomplete_trades": 0,
            "unread_logs": 0,
            "summary": drift_audit.summarize(sessions),
            "sessions": sessions,
        }

class Issue30HardeningTests(SyntheticAuditHarness):
    """End-to-end synthetic coverage for split slippage alarms, idle sessions, Gate D progress, and macro calendar tagging."""

    def test_split_slippage_bands_legacy_fallback_and_vbreak2_alarms(self):
        # Interpolation check across split bands.
        self.assertEqual(drift_audit.slippage_limits(4, kind="vorb_0900_entry"), (34.5, 46.0))
        self.assertEqual(drift_audit.slippage_limits(7, kind="vorb_later_entry"), (11.2, 13.8))
        self.assertEqual(drift_audit.slippage_limits(15, kind="vbreak2_entry"), (5.5, 6.5))

        slip_flags = ("DRIFT_STOP", "DRIFT_PAUSE", "VORB_SLIP_WARN", "VBREAK2_SLIP_WARN")

        def run_flags(specs):
            doc = self._synthetic_doc(specs)
            p = self.state / "drift_latest.json"
            store.write_private(p, json.dumps(doc).encode("utf-8"))
            rep = self.report("--days", "all", "--through", "2027-03-01")
            slip_recs = [r for r in rep["recommendations"] if r["flag"] in slip_flags]
            return rep["drift"]["summary"], {r["flag"]: r["priority"] for r in slip_recs}, slip_recs

        # 10 later VORB fills averaging +13 -> ACT (VORB_SLIP_WARN P1) where pooled gives NORMAL.
        s1, f1, _ = run_flags([{"slot": "VORB", "signalBar": "09:30", "entry": 13.0, "exit": -10.0}] * 10)
        self.assertEqual((s1["vorb_entry_regime"], s1["vorb_later_entry_regime"]), ("NORMAL", "ACT"))
        self.assertEqual(f1, {"VORB_SLIP_WARN": 1})

        # 3 VORB 09:00 fills: +30 -> NORMAL (no warn), +40 -> WATCH (no warn), +55 -> ACT (P1).
        s2, f2, _ = run_flags([{"slot": "VORB", "signalBar": "09:00", "entry": 30.0, "exit": -25.0}] * 3)
        self.assertEqual(s2["vorb_0900_entry_regime"], "NORMAL")
        self.assertEqual(f2, {})
        s3, f3, _ = run_flags([{"slot": "VORB", "signalBar": "09:00", "entry": 40.0, "exit": -35.0}] * 3)
        self.assertEqual(s3["vorb_0900_entry_regime"], "WATCH")
        self.assertEqual(f3, {})
        s4, f4, _ = run_flags([{"slot": "VORB", "signalBar": "09:00", "entry": 55.0, "exit": -50.0}] * 3)
        self.assertEqual(s4["vorb_0900_entry_regime"], "ACT")
        self.assertEqual(f4, {"VORB_SLIP_WARN": 1})

        # Simultaneous 09:00 ACT + later WATCH deduplicates to exactly one P1 VORB_SLIP_WARN.
        s5, f5, raw5 = run_flags(
            [{"slot": "VORB", "signalBar": "09:00", "entry": 55.0, "exit": -50.0}] * 3
            + [{"slot": "VORB", "signalBar": "09:45", "entry": 16.0, "exit": -12.0}] * 3
        )
        self.assertEqual((s5["vorb_0900_entry_regime"], s5["vorb_later_entry_regime"]), ("ACT", "WATCH"))
        self.assertEqual(len(raw5), 1)
        self.assertEqual(f5, {"VORB_SLIP_WARN": 1})

        # Missing signalBar excluded from both split groups while retained in pooled VORB.
        # Legacy document lacking signalBar retains pooled VORB_SLIP_WARN even after load() + select().
        s6, f6, _ = run_flags([{"slot": "VORB", "signalBar": None, "entry": 22.0, "exit": -18.0}] * 10)
        self.assertEqual((s6["vorb_0900_entry_measured"], s6["vorb_later_entry_measured"], s6["vorb_entry_measured"]), (0, 0, 10))
        self.assertEqual(s6["vorb_entry_regime"], "WATCH")
        self.assertEqual(f6, {"VORB_SLIP_WARN": 2})

        # 10 VBreak2 fills averaging +8 -> ACT (VBREAK2_SLIP_WARN P1).
        s7, f7, _ = run_flags([{"slot": "VBreak2", "signalBar": "12:00", "entry": 8.0, "exit": -6.0}] * 10)
        self.assertEqual(s7["vbreak2_entry_regime"], "ACT")
        self.assertEqual(f7, {"VBREAK2_SLIP_WARN": 1})

    def test_gate_d_shared_counts_exclusion_precedence_and_cumulative_source_guard(self):
        # 29, 30, 31 qualifying distinct v48+ settled signals vs public batch-of-30 cadence (0, 30, 30).
        for n_qual, exp_pub in ((29, 0), (30, 30), (31, 30)):
            specs = [
                # Mutually exclusive exclusion precedence checks:
                {"slot": "VORB", "day": "2026-12-22", "build": None, "status": "PENDING_LIVE_LOG"},
                {"slot": "VORB", "day": "2026-12-22", "build": "v46", "status": "PENDING", "settlement": "UNSETTLED", "entry": 1.0},  # before_v48
                {"slot": "VORB", "day": "2026-12-23", "build": None, "status": "PENDING_LIVE_LOG"},
                {"slot": "VORB", "day": "2026-12-23", "build": "v47", "status": "PENDING", "settlement": "UNSETTLED", "entry": 1.0},  # uncalibrated_build
                {"slot": "VORB", "day": "2026-12-24", "build": "v48", "status": "PENDING", "settlement": "UNSETTLED", "entry": 1.0},  # pending
                {"slot": "VORB", "day": "2026-12-25", "build": "v48", "status": "MATCHED", "settlement": "UNSETTLED", "entry": 1.0},  # not_settled
            ] + [
                {"slot": "VORB", "signalBar": "09:00", "day": (date(2026, 12, 28) + timedelta(days=i)).isoformat(), "entry": 2.0, "macro": ["ISM Manufacturing PMI"]}
                for i in range(n_qual)
            ]
            doc = self._synthetic_doc(specs, scope_from=None, through="2027-02-15")
            gd = doc["summary"]["gate_d"]["broker_sim"]
            self.assertEqual((gd["qualified"], gd["required"], gd["published_batch"]), (0, 30, 0))
            self.assertEqual(
                gd["excluded_rows"],
                {"before_v48": 2, "uncalibrated_build": 1, "pending": 2, "not_settled": 1,
                 "unclassified_trading_mode": n_qual, "wrong_trading_mode": 0},
            )
            phys_path = self.state / f"physics_{n_qual}.json"
            phys = drift_audit.write_execution_physics(doc, phys_path)
            self.assertEqual(phys["v48_distinct_trades"], exp_pub)
            self.assertNotIn("macroReleases0900", phys_path.read_text(encoding="utf-8"))
            self.assertNotIn("gate_d", phys_path.read_text(encoding="utf-8"))

            # Verify real research-harness consumer reads the exported physics cleanly.
            rh_src = Path(HARNESS_DIR or "/mnt/data/ats-strategies/research-harness") / "src"
            if rh_src.is_dir():
                if str(rh_src) not in sys.path:
                    sys.path.insert(0, str(rh_src))
                from harness import tbbo as rh_tbbo  # noqa: E402

                loaded_phys = rh_tbbo.read_execution_physics(phys_path)
                self.assertEqual(loaded_phys["v48_distinct_trades"], exp_pub)

        # report.py --days all with a 30-day drift_latest.json (scope.from != None) MUST NOT report it as cumulative.
        doc_30 = self._synthetic_doc(
            [{"slot": "VORB", "signalBar": "09:00", "day": (date(2027, 1, 10) + timedelta(days=i)).isoformat(), "entry": 2.0} for i in range(21)],
            scope_from="2027-01-01",
            through="2027-01-30",
        )
        store.write_private(self.state / "drift_latest.json", json.dumps(doc_30).encode("utf-8"))
        cum_path = self.state / "drift_cumulative.json"
        if cum_path.exists():
            cum_path.unlink()
        rep_unavail = self.report("--days", "all", "--through", "2027-01-31")
        self.assertEqual(rep_unavail["gate_d_cumulative"]["status"], "unavailable")
        self.assertEqual(rep_unavail["gate_d_cumulative"]["by_mode"], {})

        # Missing explicit scope.from key must be rejected as unavailable rather than treated as None.
        doc_missing_from = self._synthetic_doc(
            [{"slot": "VORB", "signalBar": "09:00", "day": "2027-01-31", "entry": 2.0}],
            scope_from=None,
            through="2027-01-31",
        )
        del doc_missing_from["scope"]["from"]
        store.write_private(cum_path, json.dumps(doc_missing_from).encode("utf-8"))
        rep_missing = self.report("--days", "all", "--through", "2027-01-31")
        self.assertEqual(rep_missing["gate_d_cumulative"]["status"], "unavailable")

        # Yesterday's daily AND cumulative audits on today's --through MUST report status="stale".
        doc_cum = self._synthetic_doc(
            [{"slot": "VORB", "signalBar": "09:00", "day": (date(2026, 12, 28) + timedelta(days=i)).isoformat(), "entry": 2.0} for i in range(31)],
            scope_from=None,
            through="2027-01-30",
        )
        store.write_private(cum_path, json.dumps(doc_cum).encode("utf-8"))
        rep_cum = self.report("--days", "30", "--through", "2027-01-31")
        self.assertEqual(rep_cum["gate_d_cumulative"]["status"], "stale")
        self.assertEqual(rep_cum["gate_d_cumulative"]["through"], "2027-01-30")
        for mode in schema.TRADING_MODES:
            progress = rep_cum["gate_d_cumulative"]["by_mode"][mode]
            self.assertEqual((progress["qualified"], progress["published_batch"]), (0, 0))
            self.assertEqual(progress["excluded_rows"]["unclassified_trading_mode"], 31)
        md_cum = self.report("--days", "30", "--through", "2027-01-31", md=True)
        self.assertIn("Gate D cumulative calibration through 2027-01-30 [STALE] · broker_sim · 0/30", md_cum)

    def test_idle_sessions_evidence_exclusion_affirmative_stop_and_macro_tagging(self):
        # Build synthetic bars with 120 history days + 4 post-history weekdays (day0=2026-12-21..day3=2026-12-24 shortened..day4=2026-12-28).
        # AuditHarness already builds self.bars spanning 120+ sessions through 2026-12-30 with Dec 24 shortened!
        cal_path = self.state / "us_macro_calendar.json"
        store.write_private(
            cal_path,
            json.dumps({
                "schema": "us_macro_calendar.v1",
                "generatedUtc": "2026-12-24T12:00:00+00:00",
                "provider": "financecalendar",
                "windowFrom": "2026-12-01",
                "windowTo": "2027-01-15",
                "events": [{
                    "id": "cal_1",
                    "dateCt": "2026-12-21",
                    "timeCt": "09:00",
                    "releaseAtUtc": "2026-12-21T15:00:00+00:00",
                    "impact": "high",
                    "name": "Consumer Confidence",
                    "sourceName": "Conference Board",
                }],
            }).encode("utf-8"),
        )

        # Case 1: Active on Dec 21 (with explicit stop at 16:05) and Dec 28; Dec 22, Dec 23 (normal idle) & Dec 24 (shortened idle) have zero live evidence.
        log = self.snapshots / "lane-a_FastEval50K.log"
        log.write_text(
            start_lines("2026-12-21", "2026-12-20 17:02:00.000", build="v48")
            + "2026-12-21 09:00:00.400 waiting: " + trade("2026-12-21", "09:00:00.4", "09:49:20", "VORB", "SHORT", 28028, 28128, 1, 400, 500, build="v48") + "\n"
            + "2026-12-21 16:05:00.000 watchdog stopped, recovery required=False , stateOk=True, validated=True, run=r1\n"
            + start_lines("2026-12-28", "2026-12-27 17:02:00.000", build="v48")
            + "2026-12-28 16:00:00.000 waiting: " + closed("2026-12-28") + "\n",
            encoding="utf-8",
        )
        self.assertEqual(
            self.ingest("--strategy-log", log, "--firm", "lucid", "--alias", "lane-a", "--bot", "FastEval50K")["rejected"],
            0,
        )
        doc = self.audit(through="2026-12-30", calendar_path=cal_path)
        s = doc["summary"]
        # Dec 21 matched 09:00 VORB carries descriptive macroReleases0900 tag; active totals exclude idle sessions.
        s21 = [x for x in doc["sessions"] if x["tradingDate"] == "2026-12-21"][0]
        vorb21 = [t for t in s21["trades"] if t["slot"] == "VORB"][0]
        self.assertEqual(vorb21.get("macroReleases0900"), ["Consumer Confidence"])
        self.assertIn("Scheduled 09:00 CT US releases on matched VORB days (descriptive, not causal): 2026-12-21 (Consumer Confidence)", "\n".join(drift_audit.section(doc)))

        idle_map = {x["tradingDate"]: x for x in doc["sessions"] if x.get("idle")}
        self.assertIn("2026-12-22", idle_map)
        self.assertIn("2026-12-23", idle_map)
        self.assertIn("2026-12-24", idle_map)
        self.assertNotIn("2026-12-29", idle_map)  # after last observed session
        self.assertFalse(idle_map["2026-12-22"]["short_day"])
        self.assertTrue(idle_map["2026-12-24"]["short_day"])
        # Dec 22 has affirmative prior stop on Dec 21 16:05 -> NotRunning, zero MISSED_UNEXPLAINED.
        self.assertTrue(all(t["reason"] == "NotRunning" and t["status"] == "MISSED_BLOCKED" for t in idle_map["2026-12-22"]["trades"]))
        self.assertTrue(all(t["reason"] == "ShortenedSession" for t in idle_map["2026-12-24"]["trades"]))
        self.assertEqual(s["sessions"], 2)
        self.assertEqual(s["audited_sessions"], 2)
        self.assertEqual(s["counts"]["MISSED_UNEXPLAINED"], 0)
        self.assertEqual(s["idle_sessions"], 2)
        self.assertGreater(s["idle_model_trades"], 0)
        self.assertEqual(s["short_idle_sessions"], 1)

        # Entirely idle reporting window (no active sessions inside days="1" on Dec 22) must still load bars and emit Dec 22.
        doc_idle_win = self.audit(days="1", through="2026-12-22", calendar_path=cal_path)
        self.assertEqual([x["tradingDate"] for x in doc_idle_win["sessions"]], ["2026-12-22"])
        self.assertTrue(doc_idle_win["sessions"][0]["idle"])
        self.assertTrue(all(t["reason"] == "NotRunning" for t in doc_idle_win["sessions"][0]["trades"]))

        # Future-only startup run (actual evidence.runs entry on Dec 28, zero prior stop before Dec 22) MUST yield NoLiveLog.
        with closing(store.connect()) as db:
            with db:
                db.execute("DELETE FROM trades")
                db.execute("DELETE FROM sessions")
                db.execute("DELETE FROM session_starts")
                db.execute("DELETE FROM safety_events")
        log.write_text(
            start_lines("2026-12-28", "2026-12-28 08:25:00.000", build="v48"),
            encoding="utf-8",
        )
        with closing(store.connect()) as db:
            with db:
                for ds in ("2026-12-21", "2026-12-28"):
                    store.insert(db, schema.validate({
                        "event": "session_eod", "ts": f"{ds}T16:00:00-06:00", "tradingDate": ds,
                        "firm": "lucid", "alias": "lane-a", "bot": "FastEval50K", "build": "v48",
                        "yardstick": 555.0, "roomStart": 2000.0, "roomEnd": 2000.0, "floorRel": -2000.0,
                        "confirmedProfit": 0.0, "modelProfit": 0.0, "driftUSD": 0.0, "dayPnl": 0.0,
                        "tradesCount": 0, "blockedCount": 0, "holdCount": 0,
                    }))
            ev_future = drift_audit.Evidence(db)
            self.assertTrue(ev_future.runs[("lane-a", "FastEval50K")])
        doc_nolog = self.audit(through="2026-12-30", calendar_path=cal_path)
        idle22 = [x for x in doc_nolog["sessions"] if x["tradingDate"] == "2026-12-22" and x.get("idle")][0]
        self.assertTrue(idle22["trades"])
        self.assertTrue(all(t["reason"] == "NoLiveLog" for t in idle22["trades"]))
        base_summary = doc_nolog["summary"]

        # Standalone rolling-tail stop or settlement lines on Dec 22 must exclude Dec 22 from idle sessions.
        for tail_label, tail_line in (
            ("standalone_stop", "2026-12-22 16:05:00.000 watchdog stopped\n"),
            ("standalone_settled", "2026-12-22 15:30:00.000 recovery marker cleared\n"),
        ):
            with self.subTest(tail_case=tail_label):
                log.write_text(
                    tail_line + start_lines("2026-12-28", "2026-12-28 08:25:00.000", build="v48"),
                    encoding="utf-8",
                )
                doc_tail = self.audit(through="2026-12-30", calendar_path=cal_path)
                idle_tail_days = {x["tradingDate"] for x in doc_tail["sessions"] if x.get("idle")}
                self.assertNotIn("2026-12-22", idle_tail_days)
                self.assertIn("2026-12-23", idle_tail_days)
        log.write_text(start_lines("2026-12-28", "2026-12-28 08:25:00.000", build="v48"), encoding="utf-8")

        # Middle day (2026-12-22) with ANY live evidence across execution tables, legacy_observations,
        # verified ops_health fleet heartbeat, OR verified morning heartbeat followed by RESTART/STALE MUST NOT be idle.
        for label, setup_fn in (
            (
                "signal_eval_only",
                lambda db: store.insert(db, schema.validate({
                    "event": "signal_eval", "ts": "2026-12-22T09:00:00-06:00", "tradingDate": "2026-12-22",
                    "firm": "lucid", "alias": "lane-a", "bot": "FastEval50K", "build": "v48",
                    "slot": "VORB", "side": "LONG", "signalPrice": 28000.0, "yardstick": 555.0,
                    "room": 2000.0, "dayPnl": 0.0, "intendedQty": 2, "cappedQty": 2,
                })),
            ),
            (
                "order_submit_only",
                lambda db: store.insert(db, schema.validate({
                    "event": "order_submit", "ts": "2026-12-22T09:00:01-06:00", "tradingDate": "2026-12-22",
                    "firm": "lucid", "alias": "lane-a", "bot": "FastEval50K", "build": "v48",
                    "slot": "VORB", "side": "LONG", "entrySignal": "FPS1", "qtyRequested": 2, "signalPrice": 28000.0,
                })),
            ),
            (
                "fill_exec_only",
                lambda db: store.insert(db, schema.validate({
                    "event": "fill_exec", "ts": "2026-12-22T09:00:02-06:00", "tradingDate": "2026-12-22",
                    "firm": "lucid", "alias": "lane-a", "bot": "FastEval50K", "build": "v48",
                    "slot": "VORB", "side": "LONG", "entrySignal": "FPS1", "qtyFilled": 1,
                    "fillPrice": 28000.5, "actualFeeUSD": 0.5,
                })),
            ),
            (
                "exec_timing_only",
                lambda db: store.insert(db, schema.validate({
                    "event": "exec_timing", "ts": "2026-12-22T09:00:03-06:00", "tradingDate": "2026-12-22",
                    "firm": "lucid", "alias": "lane-a", "bot": "FastEval50K", "build": "v48",
                    "kind": "entry_dispatch", "totalMs": 12.0,
                })),
            ),
            (
                "legacy_realized_model",
                lambda db: store.insert(db, schema.validate({
                    "event": "legacy_observation", "ts": "2026-12-22T11:15:00-06:00", "tradingDate": "2026-12-22",
                    "firm": "lucid", "alias": "lane-a", "bot": "FastEval50K", "build": "v46",
                    "kind": "REALIZED_MODEL", "netModeledUSD": -202.0,
                }, legacy=True)),
            ),
            (
                "fleet_morning_only",
                lambda db: store.insert(db, schema.validate({
                    "event": "ops_health", "source": "fleet", "ts": "2026-12-22T08:31:00-06:00",
                    "tradingDate": "2026-12-22", "firm": "lucid", "alias": "lane-a",
                    "bot": "FastEval50K", "build": "v48", "maxMicros": 5,
                    "runSince": "2026-12-22T08:25:00-06:00", "status": "OK",
                })),
            ),
            (
                "fleet_morning_then_restart",
                lambda db: (
                    store.insert(db, schema.validate({
                        "event": "ops_health", "source": "fleet", "ts": "2026-12-22T08:31:01-06:00",
                        "tradingDate": "2026-12-22", "firm": "lucid", "alias": "lane-a",
                        "bot": "FastEval50K", "build": "v48", "maxMicros": 5,
                        "runSince": "2026-12-22T08:25:00-06:00", "status": "OK",
                    })),
                    store.insert(db, schema.validate({
                        "event": "ops_health", "source": "fleet", "ts": "2026-12-22T11:20:00-06:00",
                        "tradingDate": "2026-12-22", "firm": "lucid", "alias": "lane-a",
                        "bot": None, "build": None, "maxMicros": None, "status": "FAIL",
                    })),
                ),
            ),
            (
                "fleet_morning_then_stale",
                lambda db: (
                    store.insert(db, schema.validate({
                        "event": "ops_health", "source": "fleet", "ts": "2026-12-22T08:31:02-06:00",
                        "tradingDate": "2026-12-22", "firm": "lucid", "alias": "lane-a",
                        "bot": "FastEval50K", "build": "v48", "maxMicros": 5,
                        "runSince": "2026-12-22T08:25:00-06:00", "status": "OK",
                    })),
                    store.insert(db, schema.validate({
                        "event": "ops_health", "source": "fleet", "ts": "2026-12-22T14:35:00-06:00",
                        "tradingDate": "2026-12-22", "firm": "lucid", "alias": "lane-a",
                        "bot": None, "build": None, "maxMicros": None, "status": "STALE",
                    })),
                ),
            ),
        ):
            with self.subTest(evidence_case=label):
                with closing(store.connect()) as db:
                    with db:
                        for tbl in ("signal_evals", "order_submits", "fills", "exec_timings", "legacy_observations", "ops_health"):
                            db.execute(f"DELETE FROM {tbl}")
                        setup_fn(db)
                    ev_chk = drift_audit.Evidence(db)
                    if label.startswith("fleet_morning_then_"):
                        # Continuous settings proof MUST still fail closed on untrusted days!
                        self.assertFalse(
                            ev_chk.settings_provenance(
                                ("lane-a", "FastEval50K"),
                                datetime(2026, 12, 22, 9, 0, tzinfo=schema.CT),
                                build="v48",
                                firm="lucid",
                            )[2]
                        )
                doc_ev = self.audit(through="2026-12-30", calendar_path=cal_path)
                idle_days = {x["tradingDate"] for x in doc_ev["sessions"] if x.get("idle")}
                self.assertNotIn("2026-12-22", idle_days)
                self.assertIn("2026-12-23", idle_days)
                self.assertEqual(doc_ev["summary"]["sessions"], base_summary["sessions"])
                self.assertEqual(doc_ev["summary"]["audited_sessions"], base_summary["audited_sessions"])

    def test_spd176_future_startup_preserves_fleet_cap_and_missed_alert(self):
        """Future-session startups (or midday restarts after pre-decision Fleet proof) must not mask earlier misses or caps."""
        day = DAY  # 2026-12-21: model enters VORB at 09:00 CT.
        who = ("lane-a", "FastEval50K")
        dec_at = datetime.fromisoformat(f"{day}T09:00:00-06:00")
        fleet_row = schema.validate({
            "event": "ops_health", "source": "fleet", "ts": f"{day}T08:31:00-06:00",
            "tradingDate": day, "firm": "lucid", "alias": "lane-a",
            "bot": "FastEval50K", "build": "v48", "maxMicros": 5,
            "runSince": f"{day}T08:25:00-06:00", "status": "OK",
        })

        def run_case(log_text=None):
            self.fresh()
            if log_text:
                self.snapshot(log_text, "lane-a_FastEval50K.log")
            with closing(store.connect()) as db:
                with db:
                    store.insert(db, fleet_row)
                ev = drift_audit.Evidence(db)
                cfg, running, proven = ev.settings_provenance(who, dec_at, build="v48", firm="lucid")
            doc = self.audit(closed(day))
            sess = next(s for s in doc["sessions"] if s["tradingDate"] == day)
            return cfg["MaxMicros"], running, proven, doc, sess["trades"]

        # Baseline: no run headers at all -> Fleet cap 5 proven, active-session miss is MISSED_UNEXPLAINED + ALERT.
        base_cap, base_run, base_prov, base_doc, base_rows = run_case()
        self.assertEqual((base_cap, base_run, base_prov), (5, True, True))
        self.assertEqual(base_doc["summary"]["parity_status"], "ALERT")
        self.assertEqual(base_doc["summary"]["counts"]["MISSED_UNEXPLAINED"], 1)
        self.assertEqual(base_rows[0]["status"], "MISSED_UNEXPLAINED")

        # Appending a startup header 3 days later must preserve cap 5, MISSED_UNEXPLAINED, and ALERT.
        future_log = start_lines("2026-12-24", "2026-12-24 08:25:00.000")
        fut_cap, fut_run, fut_prov, fut_doc, fut_rows = run_case(future_log)
        self.assertEqual((fut_cap, fut_run, fut_prov), (5, True, True))
        self.assertEqual(fut_doc["summary"]["parity_status"], "ALERT")
        self.assertEqual(fut_doc["summary"]["counts"]["MISSED_UNEXPLAINED"], 1)
        self.assertEqual(fut_rows[0]["status"], "MISSED_UNEXPLAINED")

        # Even a same-day afternoon restart (12:00) after verified pre-decision Fleet heartbeat preserves cap 5 + ALERT.
        midday_restart = start_lines(day, f"{day} 12:00:00.000")
        mid_cap, mid_run, mid_prov, mid_doc, mid_rows = run_case(midday_restart)
        self.assertEqual((mid_cap, mid_run, mid_prov), (5, True, True))
        self.assertEqual(mid_doc["summary"]["parity_status"], "ALERT")
        self.assertEqual(mid_doc["summary"]["counts"]["MISSED_UNEXPLAINED"], 1)
        self.assertEqual(mid_rows[0]["status"], "MISSED_UNEXPLAINED")

        # Genuine pre-decision stop must still produce MISSED_BLOCKED (NotRunning) and block Fleet cap proof.
        stopped_log = (
            start_lines(day, "2026-12-20 17:02:00.000")
            + f"{day} 08:45:00.000 watchdog stopped, run={GUID}\r\n"
        )
        stop_cap, stop_run, stop_prov, stop_doc, stop_rows = run_case(stopped_log)
        self.assertEqual((stop_run, stop_prov), (False, False))
        self.assertEqual(stop_cap, 40)
        self.assertEqual(stop_doc["summary"]["parity_status"], "OK")
        self.assertEqual((stop_rows[0]["status"], stop_rows[0].get("reason")), ("MISSED_BLOCKED", "NotRunning"))

    def test_execution_physics_separates_broker_sim_and_real_money_modes(self):
        def _make_sessions(count, *, start_offset, mode=None):
            out = []
            for i in range(count):
                day = (date(2027, 1, 1) + timedelta(days=start_offset + i)).isoformat()
                sess = {
                    "tradingDate": day,
                    "bot": "FastEval50K",
                    "build": "v49",
                    "trades": [{
                        "slot": "VORB" if i % 2 == 0 else "VBreak2",
                        "status": "MATCHED",
                        "settlement": "CONFIRMED",
                        "signalBar": "09:00" if i % 2 == 0 else "11:30",
                        "liveEntryTime": f"{day} 09:00:00",
                        "liveQty": 1,
                        "entryVsNextOpenTicks": 1.0,
                        "exitVsExpectedTicks": 1.0,
                        "liveActualFeeUSD": 1.0,
                    }],
                }
                if mode is not None:
                    sess["tradingMode"] = mode
                out.append(sess)
            return out

        mixed = {
            "sessions": _make_sessions(15, start_offset=0, mode="broker_sim")
            + _make_sessions(15, start_offset=20, mode="real_money")
        }
        with self.assertRaises(ValueError):
            drift_audit.build_execution_physics(mixed)
        sim_only = drift_audit.build_execution_physics(mixed, trading_mode="broker_sim")
        real_only = drift_audit.build_execution_physics(mixed, trading_mode="real_money")
        self.assertEqual(sim_only["status"], "UNCALIBRATED")
        self.assertEqual(sim_only["v48_distinct_trades"], 0)
        self.assertEqual(real_only["status"], "UNCALIBRATED")
        self.assertEqual(real_only["v48_distinct_trades"], 0)

        unlabeled = {"sessions": _make_sessions(30, start_offset=0, mode=None)}
        strict_unlabeled = drift_audit.build_execution_physics(unlabeled, trading_mode="real_money")
        self.assertEqual(strict_unlabeled["status"], "UNCALIBRATED")
        self.assertEqual(strict_unlabeled["v48_distinct_trades"], 0)

        pure_sim = {"sessions": _make_sessions(30, start_offset=0, mode="broker_sim")}
        cal = drift_audit.build_execution_physics(pure_sim, trading_mode="broker_sim")
        self.assertEqual(cal["status"], "CALIBRATED")
        self.assertEqual(cal["v48_distinct_trades"], 30)

        # Finding 1: writer never reuses a prior broker_sim snapshot for real_money or unlabeled inputs.
        out = self.state / "mode_physics.json"
        written_sim = drift_audit.write_execution_physics(pure_sim, out, trading_mode="broker_sim")
        self.assertEqual((written_sim["status"], written_sim["v48_distinct_trades"]), ("CALIBRATED", 30))
        after_mixed = drift_audit.write_execution_physics(mixed, out, trading_mode="real_money")
        self.assertEqual((after_mixed["status"], after_mixed["v48_distinct_trades"]), ("UNCALIBRATED", 0))
        drift_audit.write_execution_physics(pure_sim, out, trading_mode="broker_sim")
        after_unlabeled = drift_audit.write_execution_physics(unlabeled, out, trading_mode="real_money")
        self.assertEqual((after_unlabeled["status"], after_unlabeled["v48_distinct_trades"]), ("UNCALIBRATED", 0))
        drift_audit.write_execution_physics(pure_sim, out, trading_mode="broker_sim")
        pure_real = {"sessions": _make_sessions(30, start_offset=0, mode="real_money")}
        written_real = drift_audit.write_execution_physics(pure_real, out, trading_mode="real_money")
        self.assertEqual((written_real["status"], written_real["v48_distinct_trades"]), ("CALIBRATED", 30))
        self.assertNotEqual(written_sim["source_sha256"], written_real["source_sha256"])

        # Finding 3: mixed-mode rejection runs before pending/unsettled filtering when trading_mode=None.
        for status, settlement, extra_mode in (
            ("PENDING", "CONFIRMED", "real_money"),
            ("MATCHED", "UNSETTLED", "real_money"),
            ("PENDING", "CONFIRMED", None),
        ):
            extra = _make_sessions(1, start_offset=50, mode=extra_mode)
            extra[0]["trades"][0]["status"] = status
            extra[0]["trades"][0]["settlement"] = settlement
            mixed_pending = {"sessions": _make_sessions(30, start_offset=0, mode="broker_sim") + extra}
            with self.assertRaises(ValueError):
                drift_audit.build_execution_physics(mixed_pending)
            filtered = drift_audit.build_execution_physics(mixed_pending, trading_mode="broker_sim")
            self.assertEqual((filtered["status"], filtered["v48_distinct_trades"]), ("CALIBRATED", 30))

        # Finding 2: end-to-end ingest --trading-mode -> audit/summarize -> write_execution_physics.
        import ingest

        def _wire_trade_line(day_str, slot, minute_str):
            payload = {
                "schema": "telemetry.v1",
                "v": 1,
                "event": "trade_complete",
                "ts": f"{day_str}T{minute_str}:00-06:00",
                "tradingDate": day_str,
                "bot": "FastEval50K",
                "build": "v49",
                "slot": slot,
                "side": "LONG",
                "entrySignal": f"{slot}_L",
                "qtyRequested": 1,
                "qtyFilled": 1,
                "fillCount": 1,
                "entrySpanMs": 10.0,
                "signalPrice": 20000.0,
                "avgEntryPrice": 20000.25,
                "entrySlipTicks": 1.0,
                "exitReason": "ProfitTarget",
                "expectedExitPrice": 20010.0,
                "avgExitPrice": 20010.0,
                "exitSlipTicks": 0.0,
                "mfeTicks": 40.0,
                "maeTicks": 0.0,
                "grossUSD": 20.0,
                "actualFeeUSD": 1.0,
                "modeledFeeUSD": 1.0,
                "netActualUSD": 19.0,
                "netModeledUSD": 19.0,
                "driftUSD": 0.0,
                "holdSeconds": 60.0,
                "yardstick": 100.0,
                "roomBefore": 2000.0,
                "stopTicks": 40,
                "targetTicks": 80,
            }
            return f"{day_str} {minute_str}:00.000 CT TELEMETRY_V1 " + json.dumps(payload, separators=(",", ":"))

        sim_log = self.state / "sim_mode.log"
        real_log = self.state / "real_mode.log"
        sim_log.write_text(_wire_trade_line("2027-01-04", "VORB", "09:05") + "\n", encoding="utf-8")
        real_log.write_text(_wire_trade_line("2027-01-05", "VBreak2", "11:35") + "\n", encoding="utf-8")
        old_env = os.environ.get("ATS_TELEMETRY_DIR")
        os.environ["ATS_TELEMETRY_DIR"] = str(self.state)
        try:
            self.assertEqual(
                ingest.main(["--strategy-log", str(sim_log), "--firm", "lucid", "--alias", "lucid_e1", "--bot", "FastEval50K", "--trading-mode", "broker_sim", "--json"]),
                0,
            )
            self.assertEqual(
                ingest.main(["--strategy-log", str(real_log), "--firm", "lucid", "--alias", "lucid_f1", "--bot", "FastEval50K", "--trading-mode", "real_money", "--json"]),
                0,
            )
            audit_json = self.state / "audit_sim.json"
            phys_out = self.state / "phys_sim.json"
            # Legacy v1 still refuses a mixed export. Private mixed monitoring remains available.
            self.assertEqual(
                drift_audit.main(["--days", "all", "--through", "2027-01-10", "--bars", str(self.state / "no_bars.parquet"), "--write-physics", str(phys_out), "--json"]),
                1,
            )
            self.assertEqual(
                drift_audit.main(["--days", "all", "--through", "2027-01-10", "--write-json", str(audit_json)]),
                0,
            )
            self.assertEqual(set(drift_audit.load(audit_json)["summary"]["gate_d"]), set(schema.TRADING_MODES))
            # With --trading-mode broker_sim, audit/summarize/write_execution_physics succeeds and preserves tradingMode.
            self.assertEqual(
                drift_audit.main(["--days", "all", "--through", "2027-01-10", "--bars", str(self.state / "no_bars.parquet"), "--trading-mode", "broker_sim", "--write-json", str(audit_json), "--write-physics", str(phys_out), "--json"]),
                0,
            )
            audited = json.loads(audit_json.read_text(encoding="utf-8"))
            modes = {tr.get("tradingMode") for s in audited["sessions"] for tr in s["trades"]}
            self.assertEqual(modes, {"broker_sim", "real_money"})
            # Saved mixed-mode audit reloads cleanly via drift_audit.load()/select().
            reloaded = drift_audit.load(audit_json)
            self.assertIsNotNone(reloaded)
            self.assertEqual(reloaded["scope"].get("trading_mode"), "broker_sim")
            # Re-ingesting the same trade under a conflicting mode fails closed without duplicating rows.
            self.assertEqual(
                ingest.main(["--strategy-log", str(sim_log), "--firm", "lucid", "--alias", "lucid_e1", "--bot", "FastEval50K", "--trading-mode", "real_money", "--json"]),
                1,
            )
            # Re-ingesting the same trade with the same mode is idempotent.
            self.assertEqual(
                ingest.main(["--strategy-log", str(sim_log), "--firm", "lucid", "--alias", "lucid_e1", "--bot", "FastEval50K", "--trading-mode", "broker_sim", "--json"]),
                0,
            )
        finally:
            if old_env is None:
                os.environ.pop("ATS_TELEMETRY_DIR", None)
            else:
                os.environ["ATS_TELEMETRY_DIR"] = old_env


class DeploymentTests(SyntheticAuditHarness):
    def setUp(self):
        super().setUp()
        self.private = self.root / "harness-state" / "deployment"
        self.public = self.private.parent / "inputs"
        self.private.mkdir(parents=True)
        self.public.mkdir()
        self.env.update(
            ATS_DEPLOYMENT_DIR=str(self.private),
            ATS_EXECUTION_PHYSICS_DIR=str(self.public),
            ATS_RESEARCH_HARNESS_DIR=str(self.root / "scratch-harness"),
        )
        Path(self.env["ATS_RESEARCH_HARNESS_DIR"]).mkdir()
        os.environ.update(self.env)
        self.sim = self.receipt("broker_sim")
        self.real = self.receipt("real_money")
        self.validators = [drift_audit._validate_execution_physics]
        if HARNESS_DIR:
            sys.path.insert(0, str(Path(HARNESS_DIR) / "src"))
            try:
                from harness import tbbo

                self.assertTrue(Path(tbbo.__file__).resolve().is_relative_to(Path(HARNESS_DIR).resolve()))
                self.validators.append(tbbo._validate_deployment_physics)
            finally:
                sys.path.pop(0)

    def receipt(self, deployment_mode, **changes):
        data = deployment_fixture(deployment_mode, (deployment_mode + "-a", deployment_mode + "-b"), **changes)
        path = self.private / f"deployment_{deployment_mode}.json"
        path.write_text(json.dumps(data))
        receipt = drift_audit._deployment(deployment_mode)
        self.assertEqual(receipt.digest, hashlib.sha256(path.read_bytes()).hexdigest())
        return receipt

    def signals(self, deployment, count, *, lane="a", qty=1, filled=None):
        specs = [{"slot": "VORB", "signalBar": "09:00", "qty": qty, "entry": 1.0}] * count
        rows = self._synthetic_doc(specs)["sessions"]
        for session in rows:
            session["alias"] = deployment.mode + "-" + lane
            trade = session["trades"][0]
            if filled is not None:
                trade["liveQty"] = filled
            trade.update(
                liveEntryTime=session["tradingDate"] + "T09:00:00.500-06:00",
                **dict.fromkeys(drift_audit.MISMATCHES, True),
                tradingMode=deployment.mode,
                deploymentId=[deployment.digest[:32], deployment.digest[32:]],
                liveActualFeeUSD=1.25 * trade["liveQty"],
                entryDispatchMs={"watch": 2, "total": 4, "barLag": 20},
                submitToFillMs=300, barCloseToFillMs=500,
                clockOffsetBoundMs=50, clockOffsetMinMs=-20, clockOffsetMaxMs=50,
            )
        return rows

    def profile(self, rows, deployment=None):
        active = deployment or self.sim
        physics = drift_audit.build_execution_physics(
            {"sessions": rows}, trading_mode=active.mode, deployment=active
        )
        for validate in self.validators:
            validate(physics)
        return physics

    def write_audit(self, rows, *, incomplete=0):
        doc = self._synthetic_doc([])
        doc["bars"].update(last_complete_session="2027-01-29", through="2027-01-29T16:00")
        doc.update(sessions=rows, summary=drift_audit.summarize(rows), incomplete_trades=incomplete)
        store.write_private(self.state / "drift_cumulative.json", store.canonical(doc).encode())

    def test_same_slot_pairing_requires_entry_parity_but_ignores_exit_outcome(self):
        rows = self.signals(self.sim, 30)
        last = rows[-1]["trades"][0]
        for field in drift_audit.MISMATCHES:
            for value in (False, None):
                with self.subTest(field=field, value=value), patch.dict(last, {field: value}):
                    self.assertEqual(drift_audit.summarize(rows)["gate_d"]["broker_sim"]["qualified"], 29)
                    self.assertEqual(self.profile(rows)["status"], "UNCALIBRATED")
        last.update(exitBarMatch=False, exitReasonMatch=False, pathDivergence=True)
        self.assertEqual(self.profile(rows)["status"], "CALIBRATED")

    def test_candidate_cannot_inherit_incumbent_matches(self):
        for change in ({"locked_params": {"target": 60}}, {"execution_config": {"max_fills_per_day": 1}},
                       {"mode": "composite"}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.receipt("broker_sim", **change)
        candidate = self.receipt("broker_sim", pack_id="fixture", strategy_sha256="c" * 64,
                                 mode="composite", eval_mode="same", locked_params={"target": 60})
        rows = self.signals(candidate, 30)
        self.assertEqual(self.profile(rows, candidate)["status"], "UNCALIBRATED")
        wire = trade("2026-12-29", "08:00:00", "08:10:00", "GEN_4", "LONG", 100, 110, 1, 40, 60, build="v48")
        event = schema.parse_wire(wire, dict(firm="lucid", bot="FastEval50K", alias="broker_sim-a"))
        self.assertEqual(event["slot"], "GEN_4")

    @unittest.skipUnless(HAS_MODEL and HARNESS_DIR, "requires the model and research harness")
    def test_missing_entry_on_booked_trade_stops_one_fill_candidate(self):
        from harness import studies

        pack = Path(self.env["ATS_RESEARCH_HARNESS_DIR"]) / "packs/fixture"
        pack.mkdir(parents=True)
        (pack / "strategy.py").write_text(
            'MODE = "standalone"\nEVAL_MODE = "same"\nPARAM_GRID = {"base": {}}\nMAX_FILLS_PER_DAY = 1\n'
            'def generate_events(grid, instrument, params):\n'
            '    d = grid.dates.index("2026-12-29")\n'
            '    return [[d, 945, 4, 1, 40, 60, 955], [d, 960, 4, 1, 40, 60, 990]]\n'
        )
        (pack / "REGISTRATION.md").write_text("One fill per day")
        (pack / "DEV_ADMISSION_RECEIPT.json").write_text(json.dumps(dict(pack=pack.name, code_version="a" * 40)))
        hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in pack.iterdir()}
        manifest = "".join(f"{digest}  {name}\n" for name, digest in sorted(hashes.items()))
        (pack / "REGISTRATION.sha256").write_text(manifest)
        candidate = self.receipt(
            "broker_sim", pack_id=pack.name, mode="standalone", eval_mode="same",
            registration_sha256=hashlib.sha256(manifest.encode()).hexdigest(), strategy_sha256=hashes["strategy.py"],
            execution_config=dict(modify_native_events=False, max_fills_per_day=1, fill_sleeves=[]),
        )
        day = "2026-12-29"
        first = trade(day, "08:45:00", "08:50:00", "GEN_4", "LONG", 28080, 28070, 1, 40, 60,
                      build="v48", holdSeconds=None)
        second = trade(day, "09:00:00", "09:05:00", "GEN_4", "LONG", 28028, 28018, 1, 40, 60, build="v48")
        log = self.snapshot(f"{first}\n{second}\n{day} 09:05:01.000 {CLEARED}\n", "broker_sim-a_FastEval50K.log")
        self.ingest("--strategy-log", log, "--firm", "lucid", "--alias", "broker_sim-a",
                    "--bot", "FastEval50K", "--trading-mode", "broker_sim")
        with patch.object(studies, "_deployment_checkout"), patch.object(studies, "code_version", return_value="a" * 40):
            doc = self.audit()
            self.assertEqual(doc["unavailable_candidates"], [])
            trades = doc["sessions"][0]["trades"]
            earlier, later = [t for t in trades if t["slot"] == "GEN_4"]
            self.assertEqual((earlier["settlement"], earlier["liveEntryTime"]), ("CONFIRMED", None))
            self.assertNotIn("candidateEntry", later)
            self.assertEqual(doc["summary"]["gate_d"]["broker_sim"]["qualified"], 0)
            trades.remove(earlier)
            drift_audit._candidate_entries(twin(), doc["sessions"], candidate)
            self.assertEqual(drift_audit.summarize(doc["sessions"])["gate_d"]["broker_sim"]["qualified"], 1)

    def test_submission_must_follow_decision_within_clock_bound(self):
        candidate = self.receipt("broker_sim", pack_id="fixture", strategy_sha256="c" * 64,
                                 mode="composite", eval_mode="same")
        rows = self.signals(candidate, 30)
        for row in rows:
            expected = dict(bot=row["bot"], slot="VORB", side="SHORT", signalBar="09:00", fill=961,
                            qty=1, stop=40, target=60, entryVsNextOpenTicks=1)
            row["trades"][0].update(candidateEntry=expected, liveStopTicks=40, liveTargetTicks=60)
        first = rows[0]["trades"][0]
        first.update(submitToFillMs=1300, clockOffsetBoundMs=5, clockOffsetMinMs=-5, clockOffsetMaxMs=5)
        self.assertEqual(self.profile(rows, candidate)["status"], "UNCALIBRATED")
        for latency, bound, eligible in ((505.0, 5, True), (506, 5, False), (501, None, False), (500, -1, True)):
            with self.subTest(latency=latency), patch.dict(first, submitToFillMs=latency, clockOffsetBoundMs=bound):
                self.assertEqual(candidate.matches(rows[0], first), eligible)

    def test_partial_fill_cannot_bypass_requested_quantity_cap(self):
        rows = self.signals(self.sim, 30)
        last = rows[-1]["trades"][0]
        for requested in (2, None, True, 1.0, 0):
            with self.subTest(requested=requested), patch.dict(last, liveQtyRequested=requested):
                self.assertEqual(drift_audit.summarize(rows)["gate_d"]["broker_sim"]["qualified"], 29)
                self.assertEqual(self.profile(rows)["status"], "UNCALIBRATED")

    def test_synchronized_tier_uses_requests_but_fee_uses_fills(self):
        deployment = self.receipt("broker_sim", max_units_per_slot=3)
        rows = self.signals(deployment, 30, qty=3) + self.signals(deployment, 30, lane="b", qty=3, filled=2)
        out = self.profile(rows, deployment)
        self.assertEqual(out["size_strata"]["1-5"]["distinct_signals"], 0)
        tier = out["size_strata"]["6-19"]
        self.assertEqual(
            (tier["distinct_signals"], tier["total_contracts"], tier["entry_slip_ticks"]["n"]), (30, 180, 30)
        )
        self.assertEqual((out["verified_rt_fee_n"], out["mean_verified_rt_fee_usd"]), (30, 1.25))

    @unittest.skipUnless(HAS_MODEL, "backtest model not present")
    def test_audited_partial_sibling_waits_for_durable_settlement(self):
        day = "2026-12-29"
        deployment = self.receipt("broker_sim", max_units_per_slot=3)
        for alias, filled, marker in (("broker_sim-a", 3, CLEARED), ("broker_sim-b", 2, FAILED)):
            wire = trade(
                day, "09:00:00.5", "11:15:00", "VORB", "SHORT", 28028, 28000, filled, 400, 500,
                build="v48", qtyRequested=3, reason="FPX",
            )
            log = self.snapshot(
                start_lines(day, f"{day} 08:25:00.000", 3, "v48")
                + f"{day} 11:15:00.100 waiting: {wire}\n{day} 11:15:00.200 {marker}\n",
                f"{alias}_FastEval50K.log",
            )
            result = self.ingest("--strategy-log", log, "--firm", "lucid", "--alias", alias,
                                 "--bot", "FastEval50K", "--trading-mode", "broker_sim")
            self.assertEqual(result["rejected"], 0)
        self.assertEqual(self.audit()["summary"]["gate_d"]["broker_sim"]["qualified"], 0)
        with log.open("a") as stream:
            stream.write(f"{day} 11:15:30.300 {CLEARED}\n")
        settled = self.audit()
        self.assertEqual(settled["summary"]["gate_d"]["broker_sim"]["qualified"], 1)
        groups, _ = drift_audit._qualify_gate_d_signals(settled, trading_mode="broker_sim", deployment=deployment)
        self.assertEqual([group["quantity"] for group in groups], [6])

    @unittest.skipUnless(HAS_MODEL, "backtest model not present")
    def test_plain_fill_without_completion_blocks_synchronized_signal(self):
        day = "2026-12-29"
        deployment = self.receipt("broker_sim", max_units_per_slot=3)
        (self.state / "pull_map.tsv").write_text(
            "".join(f"lane\t{firm}\t{alias}\t{bot}\tbroker_sim\n" for firm, alias, bot, _ in deployment.sources)
        )
        plain = (first_trade("v48", cash=False).replace(DAY, day).replace("MaxMicros 1", "MaxMicros 3")
                 .replace("qty 1", "qty 3").replace("short 1 micros", "short 3 micros")
                 .replace("-200.00", "-600.00").replace("-202.00", "-606.00"))
        wire = trade(day, "09:00:00.621", "09:49:08.559", "VORB", "SHORT", 28032, 28132, 3, 400, 500, build="v48")
        for alias, completion in (("broker_sim-a", wire), ("broker_sim-b", "")):
            log = self.snapshot(plain + f"{completion}\n{day} 11:20:00.000 {CLEARED}\n", f"{alias}_FastEval50K.log")
            self.assertEqual(drift_audit.read_log(log, "lucid", alias)["trades"][0]["qtyFilled"], 3)
            result = self.ingest("--strategy-log", log, "--firm", "lucid", "--alias", alias,
                                 "--bot", "FastEval50K", "--trading-mode", "broker_sim")
            self.assertEqual(result["rejected"], 0)
        doc = self.audit()
        self.assertEqual([t["status"] for s in doc["sessions"] for t in s["trades"] if t["slot"] == "VORB"],
                         ["MATCHED", "MISSED_UNEXPLAINED"])
        groups, excluded = drift_audit._qualify_gate_d_signals(doc, trading_mode="broker_sim", deployment=deployment)
        self.assertEqual((len(groups), excluded["incomplete_group"]), (0, 1))
        # A rolling snapshot can retain the fill after its session header has rotated away.
        log.write_text(plain[plain.index(f"{day} 09:00:00.141"):])
        groups, excluded = drift_audit._qualify_gate_d_signals(self.audit(), trading_mode="broker_sim", deployment=deployment)
        self.assertEqual((len(groups), excluded["incomplete_group"]), (0, 1))

    def test_unresolved_sibling_withholds_entire_signal(self):
        deployment = self.receipt("broker_sim", max_units_per_slot=3)
        rows = self.signals(deployment, 30, qty=3)
        siblings = self.signals(deployment, 30, lane="b", qty=3)
        for changes in (
            {"settlement": "UNSETTLED"}, {"settlement": "UNPROVEN"}, {"liveQtyRequested": None},
            {"build": "v47"}, {"tradingMode": None}, {"deploymentId": None}, {"qtyMatch": False},
            {"status": "PENDING_LIVE_LOG", "tradingMode": None}, {"status": "PENDING", "signalBar": None},
            {"status": "MISSED_BLOCKED", "source": "live_log", "signalBar": None, "tradingMode": None},
        ):
            with self.subTest(changes=changes), patch.dict(siblings[-1]["trades"][0], changes):
                data = siblings + rows
                self.assertEqual(drift_audit.summarize(data)["gate_d"]["broker_sim"]["qualified"], 29)
                self.assertEqual(self.profile(data, deployment)["status"], "UNCALIBRATED")

    def test_unsupported_synchronized_size_never_contributes(self):
        deployment = self.receipt("broker_sim", max_units_per_slot=25)
        rows = self.signals(deployment, 40, qty=25)
        siblings = self.signals(deployment, 30, lane="b", qty=20)[20:]
        for session in siblings:
            session["trades"][0].update(liveActualFeeUSD=99, exitVsExpectedTicks=99)
        data = rows[:30] + siblings
        self.assertEqual(drift_audit.summarize(data)["gate_d"]["broker_sim"]["qualified"], 20)
        out = self.profile(data, deployment)
        self.assertEqual((out["status"], out["verified_rt_fee_n"]), ("UNCALIBRATED", 0))
        self.assertEqual(out["leg_slippage_ticks"]["exit"]["n"], 0)
        self.assertEqual(self.profile(rows + siblings, deployment), self.profile(rows[:20] + rows[30:], deployment))
        for requested in (16, 15):
            with self.subTest(requested=requested):
                partial = self.signals(deployment, 30, lane="b", qty=requested, filled=15)
                out = self.profile(rows[:30] + partial, deployment)
                self.assertEqual(out["size_strata"]["20-40"]["total_contracts"], 1200 if requested == 15 else 0)

    def test_mixed_progress_freeze_boundary_and_candidate_reset(self):
        rows = self.signals(self.sim, 32)[1:]
        extras = self.signals(self.sim, 2, lane="b")[1:] + self.signals(self.real, 29)
        for field, value in (
            ("liveEntryTime", "2026-12-28T08:59:59-06:00"), ("signalBar", "08:59"),
            ("deploymentId", None), ("build", "v47"), ("liveQty", 2),
            ("settlement", "UNSETTLED"), ("tradingMode", None),
        ):
            bad = self.signals(self.sim, 1)[0]
            bad["trades"][0][field] = value
            extras.append(bad)
        for n, batch in ((29, 0), (30, 30), (31, 30)):
            with self.subTest(n=n):
                data = rows[:n] + extras
                self.write_audit(data)
                report = self.report("--days", "all", "--through", "2027-01-31")
                for gd in (report["gate_d_cumulative"]["by_mode"], report["drift"]["summary"]["gate_d"]):
                    self.assertEqual(gd["broker_sim"]["qualified"], n)
                    self.assertEqual(gd["broker_sim"]["published_batch"], batch)
                    self.assertEqual(gd["real_money"]["qualified"], 29)
                sim = self.profile(data)
                self.assertEqual(sim["v48_distinct_trades"], batch)
                self.assertEqual(sim["size_strata"]["1-5"]["total_contracts"], 31 if batch else 0)
                self.assertEqual(self.profile(data, self.real)["v48_distinct_trades"], 0)
                if n == 30:
                    frozen = sim
                if n == 31:
                    self.assertEqual(sim, frozen)
        for changes in (
            {"candidate_commit": "c" * 40}, {"registration_sha256": "d" * 64},
            {"max_units_per_slot": 2},
        ):
            replacement = self.receipt("broker_sim", **changes)
            self.assertEqual(self.profile(rows, replacement)["status"], "UNCALIBRATED")
            self.assertEqual(drift_audit.summarize(rows)["gate_d"]["broker_sim"]["qualified"], 0)

    def test_finite_distinct_disclosure_floors_and_closed_schemas(self):
        for n in (0, 1, 9, 10):
            rows = self.signals(self.sim, 30)
            for session in rows[n:]:
                session["trades"][0].update(
                    liveActualFeeUSD=float("nan"), entryDispatchMs={"watch": float("inf")},
                    clockOffsetMaxMs=50.001, clockOffsetBoundMs=50.001,
                )
            if n:
                rows.extend(self.signals(self.sim, 1, lane="b"))
            out = self.profile(rows)
            self.assertEqual(out["verified_rt_fee_n"], n if n >= 10 else 0)
            self.assertEqual(out["mean_verified_rt_fee_usd"], 1.25 if n >= 10 else None)
            if n < 10:
                self.assertEqual(out["latency_ms"], {})
            else:
                self.assertEqual(set(out["latency_ms"]["entry_dispatch"]), {"watch", "total"})
                for group in out["latency_ms"].values():
                    self.assertTrue(all(v["n"] == n for v in group.values()))
        for key in ("alias", "generated_utc", "source_sha256", "candidate_commit", "build", "liveNetActualUSD"):
            self.assertNotIn(key, json.dumps(out))
        bad_dispatch = {"entry_dispatch": {"watch": dict(out["latency_ms"]["entry_dispatch"]["watch"], n=9)}}
        bad_fill = {"fill_latency": {
            key: dict(stat, n=9) for key, stat in out["latency_ms"]["fill_latency"].items()
        }}
        for changes in (
            {"verified_rt_fee_n": 9}, {"verified_rt_fee_n": 0}, {"verified_rt_fee_n": 31},
            {"mean_verified_rt_fee_usd": None}, {"latency_ms": bad_dispatch}, {"latency_ms": bad_fill},
            {"generated_utc": None}, {"deployment_mode": "sim"}, {"deployment_id": None},
        ):
            for validate in self.validators:
                with self.assertRaises(ValueError):
                    validate({**out, **changes})

    def test_activity_and_complementary_suppression(self):
        deployment = self.receipt("broker_sim", max_units_per_slot=6)
        rows = self.signals(deployment, 30)
        rows[0]["trades"][0].update(liveQty=6, liveQtyRequested=6, slot="Night")
        profile = self.profile(rows, deployment)
        for group in profile["slot_strata"].values():
            self.assertEqual((group["distinct_signals"], group["sufficient"]), (0, False))
        for group in profile["size_strata"].values():
            self.assertEqual((group["distinct_signals"], group["total_contracts"]), (0, 0))
        for group, key, changes in (
            ("slot_strata", "Night", {"distinct_signals": 1}),
            ("slot_strata", "VORB", {"distinct_signals": 29, "sufficient": True}),
            ("size_strata", "6-19", {"total_contracts": 6}),
            ("size_strata", "1-5", {"distinct_signals": 29, "sufficient": True, "total_contracts": 29}),
        ):
            forged = json.loads(json.dumps(profile))
            forged[group][key].update(changes)
            for validate in self.validators:
                with self.assertRaises(ValueError):
                    validate(forged)

    def test_calendar_confirms_last_short_session_over_holiday_weekend(self):
        calendar = Path(self.env["ATS_RESEARCH_HARNESS_DIR"]) / "configs/calendars/cme_equity_index.json"
        calendar.parent.mkdir(parents=True)
        calendar.write_text(json.dumps({"full_holidays": ["2026-12-25"],
                                        "early_closes": {"2026-04-03": 915, "2026-12-24": 1155}}))
        bars = dict(last_complete_session="2026-12-24", through="2026-12-24T12:15")
        for day in range(24, 28):
            today = date(2026, 12, day)
            self.assertEqual(drift_audit._current_bar_session(bars, today), date(2026, 12, 24))
            self.assertIsNone(drift_audit._current_bar_session(dict(bars, through="2026-12-24T12:14"), today))
        self.assertIsNone(drift_audit._current_bar_session(bars, date(2026, 12, 28)))
        friday = date(2026, 4, 3)
        short = dict(last_complete_session="2026-04-03", through="2026-04-03T08:15")
        self.assertEqual(drift_audit._current_bar_session(short, friday), friday)
        self.assertIsNone(drift_audit._current_bar_session(dict(short, last_complete_session="2026-04-02"), friday))
        self.assertIsNone(drift_audit._current_bar_session(dict(last_complete_session="2026-04-02"), friday))

    @unittest.skipUnless(HAS_MODEL, "backtest model not present")
    def test_publication_requires_current_log_activity_and_complete_bars(self):
        class Clock(datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2027, 3, 9, 21, 15, tzinfo=timezone.utc).astimezone(tz)

        self.enterContext(patch.object(drift_audit, "datetime", Clock))
        started = int(Clock.now().timestamp()) - 60
        refresh = dict(ok=True, pulled=1, skipped=0, bars_through="2027-03-09T15:00")
        (self.state / "pull_map.tsv").write_text(
            "".join(f"lane\t{firm}\t{alias}\t{bot}\tbroker_sim\n" for firm, alias, bot, _ in self.sim.sources)
        )
        (self.private / "promotion_broker_sim.json").write_text(json.dumps({"deployment_id": self.sim.digest}))
        ready = self.private / "ready_broker_sim.json"

        def pull(day):
            for firm, alias, bot, _ in self.sim.sources:
                log = self.snapshot(f"{day} 15:05:00.000 status trading\n", f"{alias}_{bot}.log")
                os.utime(log, (started,) * 2)
                result = self.ingest("--strategy-log", log, "--firm", firm, "--alias", alias,
                                     "--bot", bot, "--trading-mode", "broker_sim")
                self.assertEqual(result["inserted"], 0)
            with closing(store.connect()) as db, db:
                db.execute("UPDATE ingested_sources SET updated_utc='2027-03-09T21:14:30+00:00'")

        history = pd.concat([session(d, i) for i, d in enumerate(pd.bdate_range(end="2027-03-08", periods=125))])
        today = session("2027-03-09", 125, last=1320)
        with closing(store.connect()) as db, db:
            store.insert(db, schema.parse_line(closed("2027-03-08"), {"firm": "lucid", "alias": "lane-a"}))

        def publish(frame, expected):
            pd.concat([history, frame]).to_parquet(self.bars, index=False)
            with closing(store.connect(readonly=True)) as db:
                doc = drift_audit.audit(db, bars=self.bars)
            self.assertIsNone(doc["problem"])
            doc["sessions"] = self.signals(self.sim, 30)
            store.write_private(self.state / "drift_cumulative.json", store.canonical(doc).encode())
            with patch("builtins.print") as output, patch.object(subprocess, "run") as dispatch:
                self.assertEqual(drift_audit.publish_current(started, refresh), 0)
            status = json.loads(output.call_args.args[0])["publication"]
            self.assertEqual(status["broker_sim"] if isinstance(status, dict) else status, expected)
            self.assertEqual(dispatch.called, expected == "published_validation_queued")
            self.assertEqual(ready.exists(), dispatch.called)

        pull("2027-02-16")
        pull("2027-02-16")
        publish(today, "skipped_stale_sources")
        pull("2027-03-09")
        for missing in (1, 931, 1100):
            with self.subTest(missing=missing):
                publish(today.drop(missing), "skipped_stale_bars")
        refresh["bars_through"] = "2027-03-09T17:01"
        publish(pd.concat([today.loc[:1155], session("2027-03-10", 126, last=1)]), "skipped_stale_bars")
        refresh["bars_through"] = "2027-03-09T15:00"
        publish(today, "published_validation_queued")
        self.assertEqual(json.loads(ready.read_bytes())["evidence_session"], "2027-03-09")

        # Pending bar coverage on any deployment session (such as an unconfirmed early close) withholds readiness.
        ready.unlink()
        with closing(store.connect(readonly=True)) as db:
            doc = drift_audit.audit(db, bars=self.bars)
        firm, alias, bot, _ = sorted(self.sim.sources)[0]
        doc["sessions"] = self.signals(self.sim, 30) + [
            {"firm": firm, "alias": alias, "bot": bot, "tradingDate": "2027-03-09",
             "bar_status": "PENDING_BAR_FLUSH", "trades": []}
        ]
        store.write_private(self.state / "drift_cumulative.json", store.canonical(doc).encode())
        with patch("builtins.print") as output, patch.object(subprocess, "run") as dispatch:
            self.assertEqual(drift_audit.publish_current(started, refresh), 0)
        self.assertEqual(json.loads(output.call_args.args[0])["publication"]["broker_sim"], "skipped_stale_bars")
        self.assertFalse(dispatch.called)
        self.assertFalse(ready.exists())

    def test_separate_publication_handoff_and_stale_or_failed_runs(self):
        class Clock(datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2027, 1, 31, 21, 1, tzinfo=timezone.utc).astimezone(tz)

        started = int(Clock.now().timestamp()) - 65
        refresh = dict(ok=True, pulled=0, skipped=2, bars_through="2027-01-29T16:00")
        fake = self.root / "systemd-run"
        invoked = self.root / "invoked"
        fake.write_text('#!/bin/sh\nprintf "%s\\n" "$@" > "$HOME/invoked"\n')
        fake.chmod(0o700)
        os.environ["PATH"] = self.env["PATH"] = str(self.root) + os.pathsep + os.environ["PATH"]
        self.enterContext(patch.object(drift_audit, "datetime", Clock))
        sim, real = (self.public / f"execution_physics_{mode}.json" for mode in schema.TRADING_MODES)
        promotion = self.private / "promotion_broker_sim.json"
        ready = self.private / "ready_broker_sim.json"
        self.write_audit(self.signals(self.sim, 31) + self.signals(self.real, 30), incomplete=1)
        mapping = self.root / "mapped.tsv"
        os.environ["ATS_TELEMETRY_SOURCES"] = str(mapping)
        sources = []
        for deployment in (self.sim, self.real):
            for firm, alias, bot, _ in sorted(deployment.sources):
                log = self.root / f"{alias}.log"
                log.write_text("2027-01-29 15:05:00.000 session ended\n")
                os.utime(log, (started,) * 2)
                self.ingest("--strategy-log", log, "--firm", firm, "--alias", alias,
                            "--bot", bot, "--trading-mode", deployment.mode)
                sources.append("\t".join((str(log), firm, alias, bot, deployment.mode)))
        with closing(store.connect()) as db, db:
            db.execute("UPDATE ingested_sources SET updated_utc='2027-01-31T20:59:59+00:00'")
        mapping.write_text("\n".join(sources))
        promotion.write_text(json.dumps({"deployment_id": self.real.digest}))
        self.assertEqual(drift_audit.publish_current(started, refresh), 0)
        self.assertFalse(invoked.exists())
        self.assertFalse(ready.exists())
        for deployment, target in ((self.sim, sim), (self.real, real)):
            self.assertEqual(target.stat().st_mode & 0o777, 0o600)
            self.assertEqual(json.loads(target.read_bytes()), self.profile(self.signals(deployment, 30), deployment))
        promotion.write_text(json.dumps({"deployment_id": self.sim.digest}))
        self.assertEqual(drift_audit.publish_current(started, refresh), 0)
        digest = hashlib.sha256(sim.read_bytes()).hexdigest()
        if HARNESS_DIR:
            from harness import tbbo

            receipt = (self.private / "deployment_broker_sim.json").read_bytes()
            with patch.dict(os.environ, {"HARNESS_DEPLOYMENT_VALIDATION": "1"}):
                profile = tbbo._read_deployment_profile(sim, digest, receipt)
            self.assertEqual(profile, {"rt_fee": 1.25, "entry_ticks": {"1-5": 1}, "exit_ticks": 0})
        self.assertEqual(json.loads(ready.read_bytes()), {
            "snapshot_sha256": digest, "deployment_id": self.sim.digest, "deployment_mode": "broker_sim",
            "published_utc": "2027-01-31T21:01:00+00:00", "evidence_session": "2027-01-29",
        })
        args = invoked.read_text().splitlines()
        self.assertIn("--no-block", args)
        self.assertIn(f"--setenv=HARNESS_STATE={self.private.parent}", args)
        self.assertEqual(args[args.index("--mode=sweep"):], [
            "--mode=sweep", "--phase", "phase1", "--deployment-validation", "--allow-high-load",
            "--", "env", "PYTHONPATH=src", "python3", "-B", "-m", "harness.studies", "deployment-cost",
            "--deployment-mode", "broker_sim", "--snapshot-sha256", digest,
        ])

        invoked.unlink()
        original = sim.read_bytes()
        # No fresh cumulative replay, even though a complete prior audit remains on disk.
        output = self.invoke("bash", "telemetry_sync.sh")
        self.assertIn("skipped_incomplete_or_timeout", output)
        self.assertFalse(ready.exists())
        self.assertEqual(drift_audit.publish_current(started + 15, refresh), 1)
        self.assertFalse(invoked.exists())
        self.assertEqual(sim.read_bytes(), original)

        # A new promotion cannot bless cached trades without both current source and bar evidence.
        def skipped(bar_refresh):
            self.assertEqual(drift_audit.publish_current(started, bar_refresh), 0)
            self.assertFalse(invoked.exists())
            self.assertFalse(ready.exists())
            self.assertEqual(sim.read_bytes(), original)

        skipped(None)
        skipped(dict(refresh, skipped=0))
        cumulative = self.state / "drift_cumulative.json"
        current = cumulative.read_bytes()
        stale = json.loads(current)
        stale["bars"].update(last_complete_session="2020-01-29", through="2020-01-29T16:00")
        cumulative.write_text(json.dumps(stale))
        skipped(dict(refresh, bars_through=stale["bars"]["through"]))
        cumulative.write_bytes(current)
        mapping.unlink()
        skipped(refresh)
        mapping.write_text("\n".join(sources[1:]))
        skipped(refresh)
        mapping.write_text("\n".join(sources).replace("broker_sim-a.log", "broker_sim-b.log"))
        skipped(refresh)
        mapping.write_text("\n".join(sources))
        local = self.root / "broker_sim-a.log"
        os.utime(local, (started - 7 * 86400,) * 2)
        skipped(refresh)
        os.utime(local, (started,) * 2)

        # A failed handoff cannot authorize a later run from a retained snapshot.
        fake.write_text("#!/bin/sh\nexit 1\n")
        self.assertEqual(drift_audit.publish_current(started, refresh), 1)
        self.assertFalse(ready.exists())
        self.assertEqual(sim.read_bytes(), original)

        # A failed atomic replacement for one mode leaves the other independent.
        self.write_audit(self.signals(self.sim, 2) + self.signals(self.real, 2))
        replace = os.replace

        def fail_sim(src, target):
            if target == sim:
                raise OSError("fixture")
            return replace(src, target)

        with patch.object(os, "replace", fail_sim):
            self.assertEqual(drift_audit.publish_current(started, refresh), 1)
        self.assertEqual(sim.read_bytes(), original)
        self.assertEqual(json.loads(real.read_bytes())["status"], "UNCALIBRATED")
        self.assertFalse(list(self.public.glob(".write.*")))

    def test_unconfigured_promotion_and_receipt_failure_are_monitoring_only(self):
        self.write_audit(self.signals(self.sim, 30))
        (self.private / "deployment_broker_sim.json").write_text('{"deployment_mode":"broker_sim"}')
        report = self.report("--days", "all", "--through", "2027-01-31")
        self.assertEqual(report["gate_d_cumulative"]["by_mode"]["broker_sim"]["status"], "invalid receipt")
        self.assertEqual(report["drift"]["summary"]["counts"]["MATCHED"], 30)
        legacy = self.root / "legacy.json"
        self.env["ATS_EXECUTION_PHYSICS_OUT"] = str(legacy)
        self.env.pop("ATS_EXECUTION_PHYSICS_DIR")
        self.assertIn("skipped_unconfigured", self.invoke("bash", "telemetry_sync.sh"))
        self.assertFalse(legacy.exists())
        self.assertFalse(list(self.public.iterdir()))


if __name__ == "__main__":
    unittest.main()
