#!/usr/bin/env python3
"""Run the Round 2 native export audit and NG bar counterfactuals with Python 3."""

import argparse
import csv
import io
import json
import sys
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import product
from pathlib import Path


# Reuse the first-round Python models without writing to their directories.
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
REPLICATION = ROOT.parents[1]
sys.path[:0] = [str(REPLICATION / name / "analysis")
                for name in ("Strategy115", "Strategy120aEnh")]
import model as pfe  # noqa: E402
import replay as atr  # noqa: E402
from verify import excursions  # noqa: E402


ORACLES = REPLICATION.parent / "2026-11-17" / "runs"
NATIVE = (Path("/tmp/claude-1000/-mnt-data-ats-strategies")
          / "009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/results")
DUMPS = REPLICATION / "_data" / "bardump"
INSTRUMENTS = ("6B", "6E", "6J", "CL", "ES", "GC", "HG", "NG", "NQ", "RTY",
               "SI", "YM", "ZB", "ZC", "ZN", "ZS", "ZW")
AFFECTED = date(2026, 1, 23)
FOLLOWING = datetime(2026, 1, 26, 9)
LAST_COMPLETE = date(2026, 11, 12)
SESSION_END = pfe.SESSION_CLOSE
POINT_VALUE = 10_000  # NG contract dollars per point.
PRICE_TICK = Decimal("0.001")  # NG tick size.
TICK = float(PRICE_TICK)
FIELD_NAMES = ("index", "instrument", "side", "quantity", "entry price", "exit price",
               "entry time", "exit time", "entry name", "exit name", "P&L", "commission",
               "MAE", "MFE", "points", "mode")
READINGS = ("Current", "Gap veto", "Short close", "No session", "No daytime",
            "Terminal OHLC", "Terminal print")


@dataclass(frozen=True)
class Bar:
    stamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: int

    @property
    def session(self):
        return atr.session_day(self.stamp)


def load_bars(minutes, instrument="NG"):
    path = DUMPS / f"{instrument}_Minute{minutes}_20190101.csv"
    with path.open(newline="") as stream:
        bars = []
        for index, row in enumerate(csv.DictReader(stream)):
            assert int(row["bar"]) == index
            bars.append(Bar(datetime.fromisoformat(row["time"]),
                            *(float(row[col]) for col in ("open", "high", "low", "close")),
                            int(row["volume"])))
        return bars


def csv_rows(data):
    with io.StringIO(data.decode("utf-8-sig"), newline="") as stream:
        rows = list(csv.reader(stream))
    assert all(len(row) == 16 and int(row[0]) == i for i, row in enumerate(rows))
    return rows


def entry_id(row):
    return datetime.fromisoformat(row[6]), row[2]


def by_entry(rows):
    index = {entry_id(row): row for row in rows}
    assert len(index) == len(rows)
    return index


def row_diff(candidate, oracle):
    left, right = by_entry(candidate), by_entry(oracle)
    diffs = []
    for key in sorted(left.keys() | right.keys()):
        a, b = left.get(key), right.get(key)
        if a == b or (a and b and a[1:] == b[1:]):
            continue
        diffs.append({"entry": str(key[0]), "side": key[1],
                      "candidate": a[1:] if a else None, "oracle": b[1:] if b else None,
                      "different_fields": [FIELD_NAMES[i] for i in range(1, 16)
                                           if a and b and a[i] != b[i]]})
    return diffs


def native_matrix():
    result, ng = {}, {}
    for base, run_prefix in (("115", "rep_Strategy115Indep_Min73_v3"),
                             ("120a", "rep_Strategy120aEnhIndep_Min60_v2")):
        oracle_class = f"Strategy{base}_Enhanced_LIC"
        names = [f"doc_{oracle_class}", f"key_{oracle_class}_key", f"fit_{oracle_class}"]
        names += [f"fit_{oracle_class}__{instrument}" for instrument in INSTRUMENTS]
        for i, name in enumerate(names):
            run = f"{run_prefix}_{i}"
            left = (NATIVE / run / "trades.csv").read_bytes()
            right = (ORACLES / name / "trades.csv").read_bytes()
            lrows, rrows = csv_rows(left), csv_rows(right)
            diffs = row_diff(lrows, rrows)
            result[run] = {"oracle": name, "candidate_rows": len(lrows), "oracle_rows": len(rrows),
                           "byte_identical": left == right, "candidate_sha256": sha256(left).hexdigest(),
                           "oracle_sha256": sha256(right).hexdigest(), "differences": diffs}
            if name.endswith("__NG"):
                ng[base] = (left, right)
    return result, ng


def transform(bars, reading):
    """Keep the evening bars and apply the specified daytime counterfactual."""
    result = []
    for bar in bars:
        if bar.session != AFFECTED:
            result.append(bar)
        elif reading != "No session" and bar.stamp.date() != AFFECTED:
            result.append(bar)
        elif reading in ("Terminal OHLC", "Terminal print") and bar.stamp.time() == SESSION_END:
            if reading == "Terminal print":
                bar = replace(bar, open=bar.close, high=bar.close, low=bar.close)
            result.append(bar)
        elif reading in ("Current", "Gap veto", "Short close"):
            result.append(bar)
    return result


def session_ends(bars):
    return {i for i, bar in enumerate(bars)
            if i + 1 == len(bars) or bar.session != bars[i + 1].session}


def blocked_signals(bars, reading, minutes):
    if reading == "Short close":
        early = {bars[i].session for i in session_ends(bars)
                 if bars[i].stamp.date() == bars[i].session and bars[i].stamp.time() < SESSION_END}
        return {i for i, bar in enumerate(bars) if bar.session in early}
    if reading == "Gap veto":
        gaps = {}
        for prev, bar in zip(bars, bars[1:]):
            if (prev.session == bar.session and bar.stamp.time() != SESSION_END
                    and bar.stamp - prev.stamp > timedelta(minutes=minutes)):
                gaps.setdefault(bar.session, bar.stamp)
        return {i for i, bar in enumerate(bars)
                if bar.session in gaps and bar.stamp >= gaps[bar.session]}
    return set()


def simulate_115(bars, blocked):
    ends = session_ends(bars)
    model_bars = [pfe.Bar(b.stamp, b.session, b.open, b.high, b.low, b.close, b.volume, i in ends)
                  for i, b in enumerate(bars)]
    efficiency = pfe.ema(pfe.raw_pfe([bar.close for bar in bars]), pfe.PFE_SMOOTH)
    directions = [-1] + [1 if curr > prev else -1 for prev, curr in zip(efficiency, efficiency[1:])]
    for i in blocked:
        directions[i] = 0
    pfe.POINT_VALUE["NG"] = POINT_VALUE
    trades = pfe.simulate(model_bars, directions, "NG")
    indices = {b.stamp: i for i, b in enumerate(bars)}
    result = {}
    for t in trades:
        mae, mfe = excursions(model_bars, indices, t, "held-bars-and-exit-open", POINT_VALUE)
        side = "Long" if t.side == 1 else "Short"
        result[t.entry, side] = {"e": t.entry, "side": side, "quantity": t.qty, "ep": t.entry_price,
                                 "xp": t.exit_price, "x": t.exit, "entry_name": t.entry_name,
                                 "exit_name": t.exit_name, "pnl": t.pnl, "commission": 0.0,
                                 "points": (t.exit_price - t.entry_price) * t.side,
                                 "mae": mae, "mfe": mfe, "mode": "Backtest"}
    return result, efficiency


class GatedReplay(atr.Replay):
    def __init__(self, bars, blocked):
        super().__init__(bars, TICK, POINT_VALUE, atr.CASH_OPEN)
        self.blocked = blocked

    def entry_gate(self, reading, index):
        return index not in self.blocked and super().entry_gate(reading, index)


def simulate_120(bars, blocked):
    model = GatedReplay(bars, blocked)
    trades = {(t["e"], t["side"]): t for t in model.run(atr.BEST_ENTRY, atr.EXITS[atr.BEST_EXIT])}
    return trades, model.atr


def model_record(row, excursions_available):
    result = {"e": datetime.fromisoformat(row[6]), "side": row[2], "quantity": int(row[3]),
              "ep": float(row[4]), "xp": float(row[5]), "x": datetime.fromisoformat(row[7]),
              "entry_name": row[8], "exit_name": row[9], "pnl": float(row[10]),
              "commission": float(row[11]), "points": float(row[14]), "mode": row[15]}
    if excursions_available:
        result.update(mae=float(row[12]), mfe=float(row[13]))
    return result


def differences(left, right):
    return {k for k in left.keys() | right.keys()
            if k not in left or k not in right or comparable(left[k]) != comparable(right[k])}


def comparable(record):
    return {k: round(v, 8) if isinstance(v, float) else v for k, v in record.items()}


def complete_only(trades):
    return {k: v for k, v in trades.items() if k[0].date() <= LAST_COMPLETE}


def measure(predicted, actual):
    shared = predicted.keys() & actual.keys()
    failures = differences(predicted, actual)
    return {"predicted": len(predicted), "oracle": len(actual), "signed_matches": len(shared),
            "exact_comparable": len(shared - failures),
            "candidate_only": sorted(str(k[0]) for k in predicted.keys() - actual.keys()),
            "oracle_only": sorted(str(k[0]) for k in actual.keys() - predicted.keys()),
            "shared_differences": [{"entry": str(k[0]), "side": k[1], "candidate": predicted[k],
                                    "oracle": actual[k]} for k in sorted(shared & failures)]}


def project_trade_deltas(native, baseline, sparse):
    """Apply only modeled deltas to the native baseline, with no oracle inputs."""
    rows = by_entry(csv_rows(native))
    removed = baseline.keys() - sparse.keys()
    new = sparse.keys() - baseline.keys()
    assert not new and removed <= rows.keys()
    for key in removed:
        assert comparable(model_record(rows[key], "mae" in baseline[key])) == comparable(baseline[key])
        del rows[key]
    for key in differences(baseline, sparse) - removed:
        before, after, row = baseline[key], sparse[key], rows[key]
        # The only supported changed fill is a target on the same bar. Its native MFE
        # was exactly the target gain, so the new MFE is recomputed from that target.
        assert comparable(model_record(row, False)) == comparable(before)
        assert {k for k in before if before[k] != after[k]} == {"xp", "pnl", "points"}
        assert before["exit_name"] == after["exit_name"] == atr.TARGET
        assert float(row[13]) == float(row[10])
        # Form the decimal tick first, then convert once as with the native price.
        exit_price = float(round(after["xp"] / TICK) * PRICE_TICK)
        points = exit_price - float(row[4])
        row[5] = repr(exit_price)
        row[10] = row[13] = repr(points * POINT_VALUE)
        row[14] = repr(points)

    # Preserve native quoting and formatting for rows unaffected by modeled changes.
    assert not native.startswith(b"\xef\xbb\xbf")
    projected = []
    for old, line in zip(csv_rows(native), native.splitlines(keepends=True), strict=True):
        key = entry_id(old)
        if key not in rows:
            continue
        raw = line.split(b",")
        assert len(raw) == len(old)
        raw[0] = str(len(projected)).encode()
        for i, (old_field, new_field) in enumerate(zip(old[1:], rows[key][1:]), start=1):
            if old_field != new_field:
                assert i in (5, 10, 13, 14)
                raw[i] = new_field.encode()
        projected.append(b",".join(raw))
    return b"".join(projected)


def run_counterfactuals(ng):
    results = {reading: {} for reading in READINGS}
    baselines = {}
    projections = {}
    for base, minutes, simulate in (("115", 73, simulate_115), ("120a", 60, simulate_120)):
        bars = load_bars(minutes)
        candidate, oracle = ng[base]
        actual = complete_only({entry_id(r): model_record(r, base == "115") for r in csv_rows(oracle)})
        native = complete_only({entry_id(r): model_record(r, base == "115") for r in csv_rows(candidate)})
        for reading in READINGS:
            changed = transform(bars, reading)
            simulated, indicator = simulate(changed, blocked_signals(changed, reading, minutes))
            measured = complete_only(simulated)
            result = measure(measured, actual)
            result["bars_in_affected_session"] = [bar.stamp for bar in changed if bar.session == AFFECTED]
            if base == "120a":
                i = next(i for i, bar in enumerate(changed) if bar.stamp == FOLLOWING)
                result["jan26_signal_atr"] = indicator[i]
                result["jan26_signal_close"] = changed[i].close
                result["jan26_target"] = round(changed[i].close + atr.TARGET_MULT * indicator[i], 3)
            results[reading][base] = result
            if reading == "Current":
                baselines[base] = simulated
                result["against_native_candidate"] = measure(measured, native)
            if reading in ("Terminal OHLC", "Terminal print"):
                # Preserve the native endpoint and other rows when the model shows no change.
                projected = project_trade_deltas(candidate, baselines[base], simulated)
                projections.setdefault(reading, {})[base] = {
                    "byte_identical": projected == oracle, "projected_rows": len(csv_rows(projected)),
                    "oracle_rows": len(csv_rows(oracle)), "projected_sha256": sha256(projected).hexdigest(),
                    "oracle_sha256": sha256(oracle).hexdigest(),
                    "differences": row_diff(csv_rows(projected), csv_rows(oracle)),
                    "modeled_changes": sorted(str(k[0]) for k in differences(baselines[base], simulated)),
                }
            if reading in ("Current", "Terminal print") and base == "115":
                result["pfe_near_gap"] = {str(b.stamp): indicator[i] for i, b in enumerate(changed)
                                          if b.stamp.date() == AFFECTED}
    return results, projections


def atr_sensitivity():
    bars = load_bars(60)
    end = next(i + 1 for i, bar in enumerate(bars) if bar.stamp == FOLLOWING)
    bars = bars[:end]
    eve = [bar for bar in bars if bar.session == AFFECTED and bar.stamp.date() != AFFECTED]
    daytime = [bar for bar in bars if bar.stamp.date() == AFFECTED]
    assert len(eve) == 2 and daytime[-1].stamp.time() == SESSION_END
    closing = daytime[-1]
    flat_close = replace(closing, open=closing.close, high=closing.close, low=closing.close)
    prefix = {"both": eve, "neither": [], "first": eve[:1], "last": eve[1:]}
    suffix = {"all": daytime, "none": [], "print": [flat_close], "OHLC": [closing],
              "from 14:00": daytime[-3:], "from 15:00": daytime[-2:], "from 13:00": daytime[-4:]}
    interpretations = [(p, q, x + y) for (p, x), (q, y) in product(prefix.items(), suffix.items())]
    trigger = time(FOLLOWING.hour)  # Supplied 60-minute bar crossing the 08:30 panel clock.
    for label, cut in (("before trigger", trigger), ("through trigger", time(trigger.hour + 1))):
        interpretations.append(("both", label, eve + [b for b in daytime if b.stamp.time() < cut]))
    before = [bar for bar in bars if bar.session < AFFECTED]
    after = [bar for bar in bars if bar.session > AFFECTED]
    results = []
    for prefix_label, suffix_label, subset in interpretations:
        value = atr.atr_series(before + subset + after)[-1]
        results.append({"evening": prefix_label, "daytime": suffix_label, "jan26_atr": value,
                        "jan26_target": round(after[-1].close + value * atr.TARGET_MULT, 3)})
    return results


def provenance():
    sessions = {}
    for instrument in ("6E", "6J", "CL", "ES", "GC", "HG", "NG", "RTY", "SI", "YM"):
        bars = [b for b in load_bars(88, instrument) if b.session == AFFECTED]
        sessions[instrument] = [vars(b) for b in bars]
    adjacent = {}
    for name in ("fit_Strategy3__NG", "fit_AutoStrategy97__NG", "fit_Strategy120a_LIC__NG"):
        rows = csv_rows((ORACLES / name / "trades.csv").read_bytes())
        adjacent[name] = [r for r in rows if "2026-01-22" <= r[6][:10] <= "2026-01-26"
                          and r[6][:10] <= AFFECTED.isoformat() <= r[7][:10]]
    return {"native_88_minute_sessions": sessions, "older_trade_rows_touching_gap": adjacent,
            "open_strategy3_close_probes": open_strategy3_close_probes(adjacent["fit_Strategy3__NG"])}


def open_strategy3_close_probes(observed):
    assert len(observed) == 1
    actual = observed[0]
    results = {}
    for reading in ("Terminal OHLC", "Terminal print"):
        bars = transform(load_bars(88), reading)
        efficiency = pfe.ema(pfe.raw_pfe([b.close for b in bars]), pfe.PFE_SMOOTH)
        fill = next(i for i, b in enumerate(bars) if b.stamp.date() == AFFECTED)
        assert bars[fill].stamp.time() == SESSION_END and bars[fill - 1].session == AFFECTED
        bar = bars[fill]
        side = 1 if efficiency[fill - 1] > efficiency[fill - 2] else -1
        mae = (bar.open - (bar.low if side == 1 else bar.high)) * side * POINT_VALUE
        mfe = ((bar.high if side == 1 else bar.low) - bar.open) * side * POINT_VALUE
        predicted = {"side": "Long" if side == 1 else "Short", "ep": bar.open, "xp": bar.close,
                     "mae": mae, "mfe": mfe}
        expected = dict(side=actual[2], ep=float(actual[4]), xp=float(actual[5]),
                        mae=float(actual[12]), mfe=float(actual[13]))
        results[reading] = {"predicted": predicted, "oracle": expected,
                            "exact_comparable": comparable(predicted) == comparable(expected)}
    return results


def print_summary(result):
    runs = result["native_runs"]
    print(f"Native exports byte-identical: {sum(r['byte_identical'] for r in runs.values())}/{len(runs)}")
    for name, run in runs.items():
        print(name, run["oracle"], run["candidate_rows"], run["oracle_rows"],
              "identical" if run["byte_identical"] else "diverges")
    print("\nFree-running NG scores through the last complete dump date. Each cell shows"
          " comparable matches / oracle rows / predicted rows.")
    for reading, cases in result["replays"].items():
        print(reading, *[f"{case['exact_comparable']}/{case['oracle']}/{case['predicted']}"
                         for case in cases.values()], f"Monday target {cases['120a']['jan26_target']:.3f}")
    print("\nNative-baseline projections from the replay deltas")
    for reading, cases in result["projections"].items():
        for base, projection in cases.items():
            print(reading, base, projection["byte_identical"], projection["modeled_changes"])
    print("\nOpen Strategy 3, 88-minute terminal-bar probe")
    for reading, case in result["provenance"]["open_strategy3_close_probes"].items():
        print(reading, case["exact_comparable"], case["predicted"])
    print("\nMonday ATR sensitivity. See the JSON for full precision.")
    for case in result["sensitivity"]:
        print(case["evening"], case["daytime"], f"{case['jan26_atr']:.9f}", f"{case['jan26_target']:.3f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="print machine-readable details")
    args = parser.parse_args()
    native, ng = native_matrix()
    replays, projections = run_counterfactuals(ng)
    result = {"native_runs": native, "replays": replays, "projections": projections,
              "sensitivity": atr_sensitivity(), "provenance": provenance()}
    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        print_summary(result)


if __name__ == "__main__":
    main()
