"""Volume-derived readings for the Minute feed, with no aggressor data."""

import csv
from collections import deque
from datetime import datetime, timedelta

from replay import DATA, FORCE_PERIOD, MACD_SLOW, baseline, ema, session_date, sign, window_date

MEASURES = ("body", "move", "position-weighted")


def proxies(feed, eligible):
    last_session = last_calendar = last_window = None
    names = ("CME session", "calendar day", "overnight window", "Force-period rolling")
    totals = {m: dict.fromkeys(names, 0.0) for m in MEASURES}
    rolling = {m: deque() for m in MEASURES}
    output = {m: {} for m in MEASURES}
    volume_average = feed.bars[feed.start].volume
    slow_price = feed.bars[feed.start].close
    averages = {}
    for i in range(feed.start, len(feed.bars)):
        b, row = feed.bars[i], feed.stats[i]
        day, window, session = b.stamp.date(), window_date(b.stamp), session_date(b.stamp)
        volume_average = ema(b.volume, volume_average, FORCE_PERIOD)
        slow_price = ema(b.close, slow_price, MACD_SLOW)
        g = {
            "body": sign(row.body) * b.volume,
            "move": sign(row.move) * b.volume,
            "position-weighted": row.location * b.volume / (b.high - b.low) if b.high > b.low else 0,
        }
        for m, value in g.items():
            total, trail = totals[m], rolling[m]
            if session != last_session:
                total["CME session"] = 0.0
            if day != last_calendar:
                total["calendar day"] = 0.0
            if window != last_window:
                total["overnight window"] = 0.0
            for k in names:
                total[k] += value
            trail.append(value)
            if len(trail) > FORCE_PERIOD:
                total["Force-period rolling"] -= trail.popleft()
            if i in eligible:
                output[m][i] = {"one bar": value, **total}
        if i in eligible:
            averages[i] = (volume_average, slow_price)
        last_session, last_calendar, last_window = session, day, window
    return output, averages


def minute_proxy(bars, requested):
    """Read one-minute OHLCV only for minutes belonging to requested native bars."""
    lookup = {}
    for i in requested:
        for minutes in range(5):
            lookup[bars[i].stamp - timedelta(minutes=minutes)] = i
    deltas = {}
    with (DATA / "NQ_1min.csv").open(newline="") as handle:
        reader = csv.reader(handle)
        next(reader)
        for stamp, o, _h, _l, c, v in reader:
            if (i := lookup.get(datetime.fromisoformat(stamp))) is not None:
                deltas[i] = deltas.get(i, 0) + sign(float(c) - float(o)) * int(v)
    return deltas


def readings(feed):
    base = [s for s in feed.signals if baseline(feed, s)]
    eligible = {s.submission - lag for s in base for lag in (0, 1, 2)}
    projected, averages = proxies(feed, eligible)
    minute = minute_proxy(feed.bars, eligible)
    for m, values in projected.items():
        for lag in (0, 1):
            for reset in ("CME session", "calendar day", "overnight window", "Force-period rolling"):
                for neutral in (False, True):
                    accepted = {s for s in base if (v := s.side * values[s.submission - lag][reset])
                                < 0 or (v == 0 and neutral)}
                    yield f"Opposite cumulative {m} [{lag}] / {reset} / neutral {'passes' if neutral else 'fails'}", accepted
        for lag in (0, 1):
            yield f"Opposite change in {m} volume [{lag}]", {
                s for s in base if s.side * (values[s.submission - lag]["one bar"]
                                             - values[s.submission - lag - 1]["one bar"]) < 0
            }
    for lag in (0, 1, 2):
        # For primary bars before local minute coverage this reading bypasses,
        # while covered keyed counts are reported separately in score_readings.
        for neutral in (False, True):
            yield f"Opposite one-minute body volume [{lag}] / neutral {'passes' if neutral else 'fails'} / bypass missing", {
                s for s in base if (i := s.submission - lag) not in minute
                or s.side * minute[i] < 0 or (neutral and minute[i] == 0)
            }
    for lag in (0, 1):
        yield f"Opposite Force input change [{lag}]", {
            s for s in base if s.side * (feed.stats[s.submission - lag].raw
                                        - feed.stats[s.submission - lag - 1].raw) < 0
        }
        for above in (True, False):
            yield f"Volume {'above' if above else 'below'} Force-period EMA [{lag}]", {
                s for s in base if (i := s.submission - lag) in averages and
                (1 if above else -1) * (feed.bars[i].volume - averages[i][0]) > 0
            }
        yield f"Price agrees with slow MACD EMA [{lag}]", {
            s for s in base if (i := s.submission - lag) in averages and
            s.side * (feed.bars[i].close - averages[i][1]) > 0
        }
