#!/usr/bin/env python3
"""Score written-down 210 readings using the Central-time bars and trade exports."""
import csv
import json
import re
from array import array
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


HERE = Path(__file__).resolve().parent
DATA = HERE.parents[2] / "_data"
AUDITS = Path("/mnt/data/ats-strategies-backtests/2026-11-17/runs")
NATIVE = Path("/tmp/claude-1000/-mnt-data-ats-strategies/"
              "009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/results")
ORACLES = ("doc_Strategy210A_LIC", "doc_Strategy210B_LIC",
           "key_Strategy210A_LIC_key", "key_Strategy210B_LIC_key")
RUNS = tuple(f"rep_Strategy210{'AB'[i % 2]}Indep_Min1_v3_{i}" for i in range(4))
PANEL_FIELDS = frozenset(("Window", "MinFlowAtr", "MaxFlowAtr", "StopAtrMult", "TargetAtrMult",
                          "DailyLossLimit", "MaxTradesPerDay", "StartTime", "EndTime",
                          "BarsRequiredToTrade", "MaxPyramidContracts", "ReverseSignals",
                          "CalendarCells", "Slippage", "IsFillLimitOnTouch", "From", "To"))
FIELD = re.compile(r'^\s*"([^"\\]+)"\s*:\s*')
TICK = 0.25
POINT_VALUE = 20
ATR_PERIOD = 14
STOP = "Stop loss"
TARGET = "Profit target"
FLOW = "NS_FlowBreak"
SESSION = "Exit on session close"


@dataclass(frozen=True)
class Reading:
    name: str
    stop_floor: str = "tick"
    target_floor: str = "tick"
    conflict: str = "single"
    conflict_path: str = "stop-first"


# All price units are fixed independently from the export prices. "point" is one
# whole quoted price unit, "tick" is the NQ increment documented in the ATS post.
READINGS = (
    Reading("round1"),
    Reading("whole-point minimum stop", stop_floor="point"),
    Reading("whole-point minimum stop and target", stop_floor="point", target_floor="point"),
    Reading("minimum ATR of one point before multiplying", stop_floor="atr", target_floor="atr"),
    Reading("stop floor, remove target-conflict suppression", "point", conflict="none"),
    Reading("stop floor, suppress without counting", "point", conflict="uncounted"),
    Reading("stop floor, count both orders on any target collision", "point", conflict="double"),
    Reading("stop floor, count collision plus marketable target at exit-bar close", "point",
            conflict="marketable_close"),
    Reading("stop floor, count collision plus marketable target at next bar open", "point",
            conflict="marketable_next_open"),
    Reading("stop floor, count collision plus eligible reversal signal", "point",
            conflict="eligible_reversal"),
    Reading("round1 with target competition when both brackets are crossed",
            conflict_path="target-before-intrabar-stop"),
    Reading("stop floor and target competition when both brackets are crossed", "point",
            conflict_path="target-before-intrabar-stop"),
    Reading("stop floor and target competition even across an opening stop gap", "point",
            conflict_path="any-target-cross"),
    Reading("stop floor, target competition including dual hits, count both orders", "point",
            conflict="double", conflict_path="target-before-intrabar-stop"),
    Reading("stop floor, target competition including dual hits, extra slot for close through target", "point",
            conflict="marketable_close", conflict_path="target-before-intrabar-stop"),
    Reading("stop floor, target competition including dual hits, retry blocked at marketable next open", "point",
            conflict="marketable_next_open", conflict_path="target-before-intrabar-stop"),
    Reading("stop floor, target competition including dual hits, block marketable retry without counting it", "point",
            conflict="marketable_next_open_uncounted", conflict_path="target-before-intrabar-stop"),
    Reading("stop floor, target competition including dual hits, extra slot for eligible reversal", "point",
            conflict="eligible_reversal", conflict_path="target-before-intrabar-stop"),
)


def panel(run):
    result = {}
    with (AUDITS / run / "meta.json").open() as stream:
        for line in stream:
            match = FIELD.match(line)
            if match is None:
                continue
            field = match[1]
            if any(part in field.lower() for part in ("licen", "key", "fp")):
                continue
            name = field.rsplit("PDEX_", 1)[-1]
            if name in PANEL_FIELDS:
                result[name] = json.loads(line[match.end():].strip().rstrip(","))
    return result


def stamp_number(stamp):
    return int(stamp[:4] + stamp[5:7] + stamp[8:10] + stamp[11:13] + stamp[14:16])


def timestamp(number):
    stamp = str(number)
    return f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]} {stamp[8:10]}:{stamp[10:12]}"


class Bars:
    def __init__(self, window, start):
        self.time = array("Q")
        self.open, self.high, self.low, self.close, self.atr, self.drift, self.activity = (
            array("d") for _ in range(7)
        )
        self.last = set()
        self.by_date = defaultdict(list)
        self.overlap_bars = self.overlap_changed = 0
        prior_atr = 0.0
        last_nt = None
        for native, file in ((True, DATA / "bardump/NQ_Minute1_20190101.csv"),
                             (False, DATA / "NQ_1min.csv")):
            with file.open(newline="") as stream:
                reader = csv.reader(stream)
                next(reader)
                for number, row in enumerate(reader):
                    stamp, op, hi, lo, cl, _ = row[-6:]
                    time = stamp_number(stamp)
                    o, h, l, c = map(float, (op, hi, lo, cl))
                    if native:
                        assert number == int(row[0])
                    elif time <= last_nt:
                        if self.overlap_bars == 0:
                            self.overlap_start = bisect_left(self.time, time)
                        j = self.overlap_start + self.overlap_bars
                        self.overlap_changed += (time, o, h, l, c) != (
                            self.time[j], self.open[j], self.high[j], self.low[j], self.close[j])
                        self.overlap_bars += 1
                        continue
                    i = len(self.time)
                    if i:
                        prev = self.time[-1]
                        date_changed = time // 10000 != prev // 10000
                        if (prev % 10000 < 1700 and time % 10000 >= 1700
                                or date_changed and prev % 10000 < 1700):
                            self.last.add(i - 1)
                        assert time > prev
                    tr = max(h - l, h - self.close[-1], self.close[-1] - l) if i else h - l
                    n = min(i + 1, ATR_PERIOD)
                    prior_atr = ((n - 1) * prior_atr + tr) / n
                    self.atr.append(prior_atr)
                    self.time.append(time)
                    self.open.append(o)
                    self.high.append(h)
                    self.low.append(l)
                    self.close.append(c)
                    if i >= window:
                        self.drift.append(c - self.close[i - window])
                        path = sum(abs(self.close[j] - self.close[j - 1])
                                   for j in range(i, i - window, -1))
                        self.activity.append(path / (window * prior_atr) if prior_atr else 0.0)
                    else:
                        self.drift.append(0.0)
                        self.activity.append(0.0)
                    if start <= time % 10000 < 1700:
                        self.by_date[time // 10000].append(i)
            if native:
                last_nt = self.time[-1]
        self.last.add(len(self.time) - 1)


def rounded_distance(atr, multiple, floor):
    if floor == "atr":
        atr = max(1.0, atr)
    minimum = 1.0 if floor == "point" else TICK
    return max(minimum, int(multiple * atr / TICK + 0.5) * TICK)


def bracket(bars, i, side, stop, target):
    op = bars.open[i]
    adverse, favorable = (bars.low[i], bars.high[i]) if side > 0 else (bars.high[i], bars.low[i])
    if side * (op - stop) <= 0:
        return STOP, op
    if side * (op - target) > 0:
        return TARGET, op
    if side * (adverse - stop) <= 0:
        return STOP, stop
    if side * (favorable - target) > 0:
        return TARGET, target
    return None


def replay(bars, p, reading):
    low, high = float(p["MinFlowAtr"]), float(p["MaxFlowAtr"])
    start, end = int(p["StartTime"]) // 100, int(p["EndTime"]) // 100
    daily_limit, max_trades = float(p["DailyLossLimit"]), int(p["MaxTradesPerDay"])
    stop_mult, target_mult = float(p["StopAtrMult"]), float(p["TargetAtrMult"])
    warmup = max(int(p["Window"]), int(p["BarsRequiredToTrade"]))
    first_date, last_date = (int(datetime.strptime(p[key], "%m/%d/%Y").strftime("%Y%m%d"))
                             for key in ("From", "To"))
    assert int(p["Slippage"]) == 0 and not p["IsFillLimitOnTouch"]
    assert not p.get("ReverseSignals") and int(p.get("MaxPyramidContracts", 1)) == 1
    assert not p.get("CalendarCells") and end < 1700
    trades, events = {}, []
    for date, indices in bars.by_date.items():
        if not first_date <= date <= last_date:
            continue
        count, pnl, side = 0, 0.0, 0
        pending_entry, pending_exit = 0, False
        retained_target = None
        for i in indices:
            if i < warmup:
                continue
            gap_conflict = False
            if retained_target is not None:
                old_side, old_target = retained_target
                gap_conflict = old_side * (bars.open[i] - old_target) > 0
                retained_target = None
            if pending_entry:
                side, entry, ep = pending_entry, i, bars.open[i]
                stop = ep - side * rounded_distance(bars.atr[i - 1], stop_mult, reading.stop_floor)
                target = ep + side * rounded_distance(bars.atr[i - 1], target_mult, reading.target_floor)
                low_seen = high_seen = ep
                pending_entry = 0
            competitor = None
            if side:
                hit = bracket(bars, i, side, stop, target)
                if pending_exit:
                    action = FLOW, bars.open[i]
                    target_crossed = (bars.high[i] > target if side > 0 else bars.low[i] < target)
                    opens_before_stop = side * (bars.open[i] - stop) > 0
                    if (hit and hit[0] == TARGET
                            or target_crossed and (
                                reading.conflict_path == "any-target-cross"
                                or reading.conflict_path == "target-before-intrabar-stop" and opens_before_stop)):
                        competitor = side, target
                else:
                    action = hit or ((SESSION, bars.close[i]) if i in bars.last else None)
                if action:
                    label, xp = action
                    points = (xp - ep) * side
                    profit = points * POINT_VALUE
                    pnl += profit
                    if label == SESSION:
                        low_seen = min(low_seen, bars.low[i])
                        high_seen = max(high_seen, bars.high[i])
                    adverse = ep - min(low_seen, xp) if side > 0 else max(high_seen, xp) - ep
                    favorable = max(high_seen, xp) - ep if side > 0 else ep - min(low_seen, xp)
                    name = "Long" if side > 0 else "Short"
                    key = bars.time[entry], name
                    trades[key] = (ep, xp, bars.time[i], f"NS_Flow{name}", label, profit,
                                   adverse * POINT_VALUE, favorable * POINT_VALUE, points)
                    side, pending_exit = 0, False
            if side:
                low_seen = min(low_seen, bars.low[i])
                high_seen = max(high_seen, bars.high[i])
                pending_exit = side * bars.drift[i] < 0
                continue
            if i in bars.last:
                break
            clock = bars.time[i] % 10000
            if count >= max_trades or pnl <= -daily_limit:
                break
            if not (start <= clock <= end and bars.drift[i] and low <= bars.activity[i] <= high):
                continue
            count += 1
            if gap_conflict:
                if reading.conflict == "marketable_next_open_uncounted":
                    count -= 1
                events.append((timestamp(bars.time[i]), "marketable at next open", count))
                continue
            if competitor is not None and reading.conflict != "none":
                old_side, old_target = competitor
                if reading.conflict == "uncounted":
                    count -= 1
                if (reading.conflict == "double"
                        or reading.conflict == "marketable_close"
                        and old_side * (bars.close[i] - old_target) > 0
                        or reading.conflict == "eligible_reversal"
                        and low <= bars.activity[i - 1] <= high):
                    count += 1
                if reading.conflict in ("marketable_next_open", "marketable_next_open_uncounted"):
                    retained_target = competitor
                events.append((timestamp(bars.time[i]), "target competes with flow exit", count))
                continue
            pending_entry = 1 if bars.drift[i] > 0 else -1
        assert not side and not pending_entry and not pending_exit, (date, indices[-1])
    return trades, events


def csv_rows(path):
    with path.open(newline="") as stream:
        rows = list(csv.reader(stream))
    assert all(len(r) == 16 and r[1] == "NQ DEC26" and r[3] == "1" and r[11] == "0"
               and r[15] == "Backtest" for r in rows)
    return rows


def modeled(rows):
    result = {}
    for _, _, side, _, ep, xp, entry, exit_time, ename, xname, profit, _, mae, mfe, points, _ in rows:
        result[stamp_number(entry), side] = (float(ep), float(xp), stamp_number(exit_time), ename, xname,
                                             float(profit), float(mae), float(mfe), float(points))
    assert len(result) == len(rows)
    return result


def core(row):
    return row[:6] + row[8:]


def formatted_csv(trades):
    def number(value):
        return str(int(value)) if value.is_integer() else str(value)

    output = []
    for i, ((entry, side), values) in enumerate(sorted(trades.items())):
        ep, xp, exit_time, ename, xname, profit, mae, mfe, points = values
        entry_stamp = timestamp(entry) + ":00.000"
        exit_stamp = timestamp(exit_time) + ":00.000"
        output.append(f'{i},"NQ DEC26",{side},1,{number(ep)},{number(xp)},'
                      f'{entry_stamp},{exit_stamp},"{ename}","{xname}",{number(profit)},'
                      f'0,{number(mae)},{number(mfe)},{number(points)},"Backtest"\r\n')
    return "".join(output).encode("ascii")


def compare(actual, expected):
    shared = actual.keys() & expected.keys()
    return {
        "trades": len(actual), "reference_trades": len(expected), "shared_entries": len(shared),
        "exact_core": sum(core(actual[k]) == core(expected[k]) for k in shared),
        "exact_with_excursion_model": sum(actual[k] == expected[k] for k in shared),
        "recall": len(shared) / len(expected), "precision": len(shared) / len(actual),
    }


def differences(actual, expected, excursion=False):
    for key in sorted(actual.keys() | expected.keys()):
        a, e = actual.get(key), expected.get(key)
        if a != e and (excursion or a is None or e is None or core(a) != core(e)):
            yield {"entry": timestamp(key[0]), "side": key[1], "actual": a, "reference": e}


def main():
    settings = [panel(name) for name in ORACLES]
    assert all(p["Window"] == settings[0]["Window"] for p in settings)
    bars = Bars(int(settings[0]["Window"]), min(int(p["StartTime"]) // 100 for p in settings))
    result = {"bars": {"count": len(bars.time), "first": timestamp(bars.time[0]),
                       "last": timestamp(bars.time[-1]), "overlap": bars.overlap_bars,
                       "changed_overlap_rows": bars.overlap_changed}, "runs": {}}
    print(result["bars"], flush=True)
    for name, audit, p in zip(RUNS, ORACLES, settings):
        native_csv = NATIVE / name / "trades.csv"
        oracle_csv = AUDITS / audit / "trades.csv"
        native, expected = map(modeled, (csv_rows(native_csv), csv_rows(oracle_csv)))
        native_bytes, oracle_bytes = native_csv.read_bytes(), oracle_csv.read_bytes()
        assert formatted_csv(native) == native_bytes and formatted_csv(expected) == oracle_bytes
        record = {"oracle": audit, "native_byte_identical": native_bytes == oracle_bytes,
                  "native_vs_oracle": compare(native, expected),
                  "native_differences": list(differences(native, expected, excursion=True)),
                  "readings": {}}
        for reading in READINGS:
            sim, events = replay(bars, p, reading)
            score = compare(sim, expected)
            score["predicted_csv_bytes_identical"] = formatted_csv(sim) == oracle_bytes
            entry = {"score": score, "core_differences": list(differences(sim, expected)), "conflicts": events}
            if reading.name.startswith("round1"):
                entry["against_native_candidate"] = compare(sim, native)
                entry["against_native_candidate"]["predicted_csv_bytes_identical"] = (
                    formatted_csv(sim) == native_bytes
                )
                entry["core_differences_against_native"] = list(differences(sim, native))
            record["readings"][reading.name] = entry
            print(name, reading.name, score, flush=True)
        result["runs"][name] = record
    (HERE / "scores.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    main()
