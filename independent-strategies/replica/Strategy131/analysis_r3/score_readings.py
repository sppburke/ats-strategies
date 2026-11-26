#!/usr/bin/env python3
"""Score the fixed Round 3 readings in READINGS.md on four native-bar runs."""

import csv
import hashlib
import json
import re
from collections import namedtuple
from datetime import datetime, timedelta
from replay import (ADX_THRESHOLD, BARS_REQUIRED, DATA, HERE, NATIVE, ORACLE_DIRS,
                    ORACLES, RUNS, STEP, Bar, Entry, Feed, agreement, baseline,
                    indicators, inside, load_bars, load_trades, position, score,
                    session_date, sign)

ORACLE_ROOT = DATA / "oracles_vol"
VOL_STEM = DATA / "bardump/VOL_NQ_Minute5_tpl1_20251121"
MINUTE_ONE = DATA / "bardump/NQ_Minute1_20190101.csv"
RUN_NAMES = ("ofctl_K131_M5_1926", "ofctl_K131_M5_2526",
             "vol_K131_2526", "vol_K131_2608")
CANDIDATE = "Opposite intrabar running delta [0]; Minute bypass"
PANEL_FIELDS = frozenset("""
instrument bar_type bar_value from to trading_hours vol_base_type vol_base_value
vol_delta_type EnableTimeFilter StartTime EndTime FlattenAtWindowEnd Quantity
Direction InitialStopTicks TrailTriggerTicks TrailDistanceTicks ForcePeriod MacdFast
MacdSlow MacdSignal AdxPeriod AdxThreshold RequireOppositeDelta MarketDataType
BaseBarsPeriodValue Value IncludeCommission BarsRequiredToTrade OrderFillResolution
IsFillLimitOnTouch Slippage EntriesPerDirection EntryHandling IsExitOnSessionCloseStrategy
""".split())
STRATEGY_PANEL = {
    "EnableTimeFilter": True, "StartTime": "213000", "EndTime": "13000",
    "FlattenAtWindowEnd": True, "Quantity": "1", "Direction": "Both",
    "InitialStopTicks": "200", "TrailTriggerTicks": "200", "TrailDistanceTicks": "200",
    "ForcePeriod": "14", "MacdFast": "12", "MacdSlow": "26", "MacdSignal": "9",
    "AdxPeriod": "14", "AdxThreshold": "30", "RequireOppositeDelta": True,
    "IncludeCommission": False, "BarsRequiredToTrade": "40",
    "OrderFillResolution": "Standard", "Slippage": "0",
    "IsExitOnSessionCloseStrategy": True,
}
FIELD = re.compile(r'^\s*"([\w ]+)"\s*:')
EXCLUDED = re.compile("licen|key|fp", re.IGNORECASE)
ONE_MINUTE = timedelta(minutes=1)
Delta = namedtuple("Delta", "buy sell bar_delta maximum minimum cumulative since_high since_low poc")
Reading = namedtuple("Reading", "name filter scope exit", defaults=("opening", None))


def read_panel(path):
    """Decode only allowlisted scalar values from a line-formatted panel."""
    panel = {}
    with path.open() as handle:
        for line in handle:
            match = FIELD.match(line)
            if not match or EXCLUDED.search(match[1]):
                continue
            name = match[1].rsplit("PDEX_", 1)[-1]
            if name in PANEL_FIELDS:
                panel[name] = json.loads(line[match.end():].strip().removesuffix(","))
    assert all(panel.get(k) == v for k, v in STRATEGY_PANEL.items()), path.parent.name
    return panel


def load_volumetric():
    bars, deltas = [], []
    with VOL_STEM.with_name(VOL_STEM.name + "_bars.csv").open(newline="") as handle:
        for row in csv.DictReader(handle):
            assert int(row["bar"]) == len(bars)
            bar = Bar(datetime.fromisoformat(row["time"]),
                      *(float(row[k]) for k in ("open", "high", "low", "close")),
                      int(row["volume"]))
            delta = Delta(*(int(row[k]) for k in ("buy", "sell", "delta", "maxdelta",
                                                  "mindelta", "cumdelta", "deltash", "deltasl")),
                          float(row["poc"]))
            assert delta.buy - delta.sell == delta.bar_delta
            assert delta.buy + delta.sell == bar.volume
            bars.append(bar)
            deltas.append(delta)
    assert all(a.stamp < b.stamp for a, b in zip(bars, bars[1:]))
    return bars, deltas


def load_levels(bars, deltas, wanted):
    """Read close and POC level deltas for the setup neighborhood of a signal."""
    result = {}
    path = VOL_STEM.with_name(VOL_STEM.name + "_levels.csv")
    with path.open(newline="") as handle:
        reader = csv.reader(handle)
        assert next(reader) == ["bar", "price", "bid", "ask"]
        for index, price, bid, ask in reader:
            i = int(index)
            if i not in wanted:
                continue
            price = float(price)
            if price in (bars[i].close, deltas[i].poc):
                result[i, price] = int(ask) - int(bid)
    return result


def load_one_minute(wanted):
    values = {}
    end_minute = 0
    total, count = 0, 0
    with MINUTE_ONE.open(newline="") as handle:
        reader = csv.reader(handle)
        assert next(reader) == ["bar", "time", "open", "high", "low", "close", "volume"]
        for _, stamp, o, _, _, c, v in reader:
            t = datetime.fromisoformat(stamp)
            minute_end = t + ((-t.minute) % int(STEP / ONE_MINUTE)) * ONE_MINUTE
            if minute_end != end_minute:
                total, count = 0, 0
                end_minute = minute_end
            if minute_end in wanted:
                total += sign(float(c) - float(o)) * int(v)
                count += 1
                if count == STEP / ONE_MINUTE:
                    values[minute_end] = total
    return values


def allow(*_):
    return True


def deny(*_):
    return False


def value(feed, i, feature):
    bar = feed.bars[i]
    if feature == "one-minute":
        return feed.one_minute.get(bar.stamp)
    if feature == "candle":
        return sign(feed.stats[i].body) * bar.volume
    if feature == "close-change":
        return sign(feed.stats[i].move) * bar.volume
    if feature == "close-location":
        return (feed.stats[i].location * bar.volume / (bar.high - bar.low)
                if bar.high > bar.low else 0)
    if feature == "raw-force":
        return feed.stats[i].raw
    d = feed.deltas[i]
    if feature == "stronger-extremum":
        return d.maximum + d.minimum
    if feature in ("close-price", "poc-price"):
        price = bar.close if feature == "close-price" else d.poc
        return feed.levels[i, price]
    return getattr(d, feature)


def qualifies_delta(feed, signal, feature, offset, relation, operation, fallback=None):
    if feature in NATIVE_FEATURES and feed.deltas is None:
        if fallback is None:
            return True
        feature = fallback
    i = signal.submission - offset
    current = value(feed, i, feature)
    if current is None:
        return True
    side = signal.side
    if operation == "sign":
        signed = side * current
        return {"opposite": signed < 0, "opposite-or-zero": signed <= 0,
                "same": signed > 0}[relation]
    previous = value(feed, i - 1, feature)
    if previous is None:
        return True
    return {
        "change": side * (current - previous) < 0,
        "sum": side * (current + previous) < 0,
        "any": min(side * current, side * previous) < 0,
        "all": max(side * current, side * previous) < 0,
        "flip": side * current < 0 < side * previous,
    }[operation]


def delta_filter(feature, offset, relation="opposite", operation="sign", fallback=None):
    return lambda f, s: qualifies_delta(f, s, feature, offset, relation, operation, fallback)


def price_filter(age, test):
    def check(feed, signal):
        i = signal.submission - age
        current, previous = feed.bars[i], feed.bars[i - 1]
        side = signal.side
        extreme = current.high if side > 0 else current.low
        old_extreme = previous.high if side > 0 else previous.low
        counter_extreme = current.low if side > 0 else current.high
        old_counter_extreme = previous.low if side > 0 else previous.high
        top_body = max(current.open, current.close)
        bottom_body = min(current.open, current.close)
        wick = (bottom_body - current.low) - (current.high - top_body)
        extends = side * (extreme - old_extreme) > 0
        through = side * (current.close - old_extreme) > 0
        return {
            "extends directional extreme": extends,
            "fails to extend directional extreme": not extends,
            "closes through directional extreme": through,
            "extends and closes back inside": extends and not through,
            "sweeps opposite extreme with directional body":
                side * (counter_extreme - old_counter_extreme) < 0
                and side * feed.stats[i].body > 0,
            "inside bar": current.high <= previous.high and current.low >= previous.low,
            "outside bar": current.high > previous.high and current.low < previous.low,
            "directional rejection wick dominates": side * wick > 0,
            "volume rises": current.volume > previous.volume,
            "volume falls": current.volume < previous.volume,
            "directional body increases": side * (feed.stats[i].body - feed.stats[i - 1].body) > 0,
            "directional body decreases": side * (feed.stats[i].body - feed.stats[i - 1].body) < 0,
        }[test]
    return check


def opposite_excursion(feed, signal, offset, fallback, native=True):
    i = signal.submission - offset
    side = signal.side
    if native and feed.deltas is not None:
        delta = feed.deltas[i]
        return delta.minimum < 0 if side > 0 else delta.maximum > 0
    if fallback is None:
        return True
    bar = feed.bars[i]
    anchor = bar.open if fallback == "bar open" else feed.bars[i - 1].close
    return bar.low < anchor if side > 0 else bar.high > anchor


def delta_against(feat, offset):
    def check(feed, signal):
        if feed.deltas is None:
            return True
        i = signal.submission - offset
        if feat == "counter-extreme" or feat == "directional-extreme":
            from_low = (signal.side > 0) == (feat == "counter-extreme")
            delta = feed.deltas[i].since_low if from_low else feed.deltas[i].since_high
            return signal.side * delta < 0
        return feed.deltas[i].bar_delta * getattr(feed.stats[i], feat) < 0
    return check


def replaced_setup(feed, signal, measures):
    i = signal.submission - 1
    base = feed.stats[i]
    if measures == "candle Force":
        chosen = feed.candle_force[i]
        return agreement(base._replace(force=chosen.force, force_slope=chosen.force_slope),
                         signal.side)
    local = feed.session_stats[i]
    fields = {
        "session Force": ("force", "force_slope"),
        "session MACD": ("macd", "macd_slope"),
        "session ADX": ("adx",),
        "session Force/MACD/ADX": ("force", "force_slope", "macd", "macd_slope", "adx"),
    }[measures]
    return agreement(base._replace(**{field: getattr(local, field) for field in fields}),
                     signal.side)


NATIVE_FEATURES = ("bar_delta", "cumulative", "since_high", "since_low",
                   "stronger-extremum", "close-price", "poc-price")
PROXIES = ("candle", "close-change", "close-location")


def readings():
    yield Reading("Round 2 class (Minute bypass, Vol whole window and delta [1])",
                  delta_filter("bar_delta", 1), "original")
    yield Reading("Opening/carry with delta bypass", allow)
    yield Reading("Whole window with delta bypass", allow, "whole")
    yield Reading("Strict opposite zero", deny)
    yield Reading("Inclusive opposite zero", allow)
    for offset in range(3):
        for relation in ("opposite", "opposite-or-zero", "same"):
            yield Reading(f"Native bar delta [{offset}] {relation}; Minute bypass",
                          delta_filter("bar_delta", offset, relation))
        for proxy in PROXIES:
            for relation in ("opposite", "opposite-or-zero"):
                yield Reading(f"{proxy} [{offset}] {relation}; both bar types",
                              delta_filter(proxy, offset, relation))
                yield Reading(f"Native bar delta / Minute {proxy} [{offset}] {relation}",
                              delta_filter("bar_delta", offset, relation, fallback=proxy))
    for offset in (0, 1):
        for feature in ("bar_delta", *PROXIES):
            for op in ("change", "sum", "any", "all", "flip"):
                yield Reading(f"{feature} [{offset}] {op}",
                              delta_filter(feature, offset, operation=op))
        for feature in NATIVE_FEATURES[1:]:
            yield Reading(f"{feature} [{offset}] opposite; Minute bypass",
                          delta_filter(feature, offset))
        for test in ("extends directional extreme", "fails to extend directional extreme",
                     "closes through directional extreme", "extends and closes back inside",
                     "sweeps opposite extreme with directional body", "inside bar", "outside bar",
                     "directional rejection wick dominates", "volume rises", "volume falls",
                     "directional body increases", "directional body decreases"):
            yield Reading(f"{test} [{offset}]; both bar types", price_filter(offset, test))
    for proxy in ("one-minute", "raw-force"):
        yield Reading(f"{proxy} [0] opposite; both bar types", delta_filter(proxy, 0))
    yield Reading("Same-side setup lost on submission",
                  lambda f, s: not baseline(f, s._replace(submission=s.submission + 1)))
    yield Reading("Opposite Force slope on submission",
                  lambda f, s: s.side * f.stats[s.submission].force_slope < 0)
    for proxy in PROXIES:
        yield Reading(f"Opposite Force slope or opposite native delta / Minute {proxy} [0]",
                      lambda f, s, p=proxy: (s.side * f.stats[s.submission].force_slope < 0
                                             or qualifies_delta(f, s, "bar_delta", 0, "opposite",
                                                                "sign", p)))
    for offset in (0, 1):
        for fallback in ("bar open", "previous close", None):
            yield Reading(f"Opposite intrabar running delta [{offset}]; Minute {fallback or 'bypass'}",
                          lambda f, s, age=offset, anchor=fallback:
                          opposite_excursion(f, s, age, anchor))
            if fallback is not None:
                yield Reading(f"Opposite price excursion from {fallback} [{offset}]; both bar types",
                              lambda f, s, age=offset, anchor=fallback:
                              opposite_excursion(f, s, age, anchor, native=False))
        for feat in ("counter-extreme", "directional-extreme", "body", "move"):
            yield Reading(f"Delta opposite on {feat} [{offset}]; Minute bypass",
                          delta_against(feat, offset))
    for measures in ("session Force", "session MACD", "session ADX",
                     "session Force/MACD/ADX", "candle Force"):
        yield Reading(f"{measures} substituted into setup; both bar types",
                      lambda f, s, use=measures: replaced_setup(f, s, use), "replacement")
    for exit_test in ("force", "either-slope", "setup-loss"):
        yield Reading(f"Forced reference entry; {exit_test} exit", allow, exit=exit_test)


def build_feed(bars, panel, deltas, one_minute, levels):
    start = datetime.strptime(panel["from"], "%m/%d/%Y")
    feed = Feed(bars, start)
    feed.deltas, feed.one_minute, feed.levels = deltas, one_minute, levels
    feed.all_slots = feed.signals
    feed.signals = [s for s in feed.signals if baseline(feed, s)]
    feed.whole_signals = [
        Entry(i, side, 0) for i in range(feed.start + BARS_REQUIRED, len(bars) - 1)
        if i not in feed.last and inside(bars[i].stamp)
        for side in (1, -1) if baseline(feed, Entry(i, side, 0))]
    return feed


def retained_indicators(feed, **options):
    rows = indicators(feed.bars, feed.start, **options)
    return {signal.submission - 1: rows[signal.submission - 1] for signal in feed.all_slots}


def evaluate(feed, reading, reference):
    if reading.exit is not None:
        predicted = [position(feed, feed.index[t.entry], t.side, reading.exit)[0]
                     for t in reference]
        return predicted, len(reference)
    whole = reading.scope == "whole" or reading.scope == "original" and feed.deltas is not None
    if reading.scope == "replacement":
        signals = feed.all_slots
    else:
        signals = feed.whole_signals if whole else feed.signals
    admitted = [s for s in signals if reading.filter(feed, s)]
    qualifying = {(feed.bars[s.submission + 1].stamp, s.side) for s in admitted}
    return (feed.simulate(admitted),
            sum(t.identity in qualifying for t in reference))


def write_csv(name, rows):
    with (HERE / name).open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def ledger(feed, reference, predictions, run_name):
    observed = {t.identity: t for t in reference}
    predicted = {t.identity: t for t in predictions}
    return [
        dict(run=run_name, time=str(t.entry), side="Long" if t.side > 0 else "Short",
             status=("exact" if t.comparable == predicted[t.identity].comparable else "row differs")
             if t.identity in observed and t.identity in predicted else
             ("missing" if t.identity in observed else "extra"),
             reference_exit=observed[t.identity].exit if t.identity in observed else "",
             replay_exit=predicted[t.identity].exit if t.identity in predicted else "",
             **{f"delta_{age}": (feed.deltas[feed.index[t.entry] - 1 - age].bar_delta
                                 if feed.deltas is not None else "") for age in range(3)})
        for t in sorted((observed | predicted).values(), key=lambda trade: trade.identity)
    ]


def profile_cross_feed(minute, vol, minute_reference, vol_reference):
    minute_index = {b.stamp: b for b in minute.bars}
    shared_bars = [b for b in vol.bars if b.stamp in minute_index]
    identical_bars = sum(b == minute_index[b.stamp] for b in shared_bars)
    print(f"Volumetric bars {len(vol.bars):,}; matching Minute stamps {len(shared_bars):,};"
          f" identical OHLCV {identical_bars:,}")
    print(f"Volumetric bounds CT {vol.bars[0].stamp} to {vol.bars[-1].stamp}")
    vol_entries = {t.identity: t for t in vol_reference}
    records = []
    for t in minute_reference:
        i = vol.index.get(t.entry)
        if i is None:
            print(f"Minute trade outside tick coverage: {t.entry} side {t.side}")
            continue
        print(f"{t.entry} side {t.side:+d} in Vol={t.identity in vol_entries}: "
              f"{[vol.deltas[i - 1 - age].bar_delta for age in range(3)]}")
        for age in range(3):
            j = i - 1 - age
            b, d = vol.bars[j], vol.deltas[j]
            minute_stats = minute.stats[minute.index[b.stamp]]
            records.append(dict(entry_CT=t.entry, side="Long" if t.side > 0 else "Short",
                                present_in_vol=t.identity in vol_entries, bars_ago=age,
                                close_CT=b.stamp, equal_ohlcv=b == minute_index.get(b.stamp),
                                open=b.open, high=b.high, low=b.low, close=b.close,
                                volume=b.volume, buying=d.buy, selling=d.sell, bar_delta=d.bar_delta,
                                min_seen_delta=d.minimum, max_seen_delta=d.maximum,
                                opposite=t.side * d.bar_delta < 0, force=vol.stats[j].force,
                                force_slope=vol.stats[j].force_slope, macd=vol.stats[j].macd,
                                macd_slope=vol.stats[j].macd_slope, minute_adx=minute_stats.adx,
                                volumetric_adx=vol.stats[j].adx))
    write_csv("observed_delta.csv", records)
    assert all(t.comparable == next(m.comparable for m in minute_reference
                                    if m.identity == t.identity) for t in vol_reference)
    for t in minute_reference:
        if t.entry in vol.index and t.identity not in vol_entries:
            profile_missing_trade(minute, vol, t)


def profile_missing_trade(minute, vol, trade):
    e_minute, e_vol = minute.index[trade.entry], vol.index[trade.entry]
    fill = vol.bars[e_vol]
    trade_date = session_date(fill.stamp)
    session = [b for b in vol.bars[:e_vol + 1] if session_date(b.stamp) == trade_date]
    a, b = minute.stats[e_minute - 2], vol.stats[e_vol - 2]
    side = "Long" if trade.side > 0 else "Short"
    print(f"\nMissing Volumetric fill {trade.entry} {side}")
    print(f"Setup ADX Minute={a.adx:.6f}, Volumetric={b.adx:.6f}, floor={ADX_THRESHOLD}")
    for label, result in (("Minute", a), ("Volumetric", b)):
        print(f"{label} setup force={result.force:.6f}, force slope={result.force_slope:.6f}, "
              f"macd={result.macd:.6f}, macd slope={result.macd_slope:.6f}, "
              f"close impulse={result.move:.2f}, qualifies={agreement(result, trade.side)}")

    changed = []
    paired = {}
    for vol_bar in session:
        ix = minute.index.get(vol_bar.stamp)
        minute_bar = minute.bars[ix] if ix is not None else None
        paired[vol_bar.stamp] = minute_bar
        if minute_bar != vol_bar:
            values = ("open", "high", "low", "close", "volume")
            changed.append(dict(close_CT=vol_bar.stamp, minute_exists=minute_bar is not None,
                                **{f"vol_{k}": getattr(vol_bar, k) for k in values},
                                **{f"minute_{k}": getattr(minute_bar, k, "") for k in values}))
    write_csv("missing_vol_trade_bar_history.csv", changed)

    # Compose a counterfactual data prefix, without changing any signal rule.
    # Recompute using actual Minute bars from the session, then check the same setup.
    prefix = vol.bars[:vol.index[session[0].stamp]]
    replacement = [paired[b.stamp] for b in session if paired[b.stamp] is not None]
    counterfactual = indicators(prefix + replacement, vol.start)[-3]
    print(f"Same Volumetric history with the entry session's Minute prefix: "
          f"ADX={counterfactual.adx:.6f}, qualifies={agreement(counterfactual, trade.side)}")


def main():
    minute = load_bars()
    vol, deltas = load_volumetric()
    panels = {name: read_panel(ORACLE_ROOT / name / "meta.json") for name in RUN_NAMES}
    for name in RUN_NAMES[:2]:
        assert panels[name]["bar_type"] == "Minute" and panels[name]["bar_value"] == 5
    for name in RUN_NAMES[2:]:
        assert panels[name]["bar_type"] == "Order Flow Volumetric"
        assert [panels[name][k] for k in ("vol_base_type", "vol_base_value",
                                          "vol_delta_type", "bar_value")] == ["Minute", 5, "BidAsk", 1]
    for name, directory in zip(RUN_NAMES, ORACLE_DIRS):
        control = (ORACLE_ROOT / name / "trades.csv").read_bytes()
        assert control == (ORACLES / directory / "trades.csv").read_bytes()
        print(f"{name} matches original audit trades, SHA256 {hashlib.sha256(control).hexdigest()}")
    (HERE / "panel_readback.json").write_text(json.dumps(panels, indent=2) + "\n")

    open_feeds = (build_feed(minute, panels[RUN_NAMES[0]], None, {}, {}),
                  build_feed(minute, panels[RUN_NAMES[1]], None, {}, {}),
                  build_feed(vol, panels[RUN_NAMES[2]], deltas, {}, {}),
                  build_feed(vol, panels[RUN_NAMES[3]], deltas, {}, {}))
    wanted_stamps = {f.bars[s.submission].stamp for f in open_feeds for s in f.signals}
    wanted_levels = {s.submission - age for f in open_feeds[2:] for s in f.signals
                     for age in (0, 1)}
    one_minute = load_one_minute(wanted_stamps)
    levels = load_levels(vol, deltas, wanted_levels)
    definitions = tuple(readings())
    assert len({r.name for r in definitions}) == len(definitions)
    references = [load_trades(ORACLE_ROOT / name / "trades.csv") for name in RUN_NAMES]
    profile_cross_feed(open_feeds[1], open_feeds[2], references[1], references[2])
    assert [t.comparable for t in references[3]] == [
        t.comparable for t in references[2] if t.entry >= datetime.strptime(
            panels[RUN_NAMES[3]]["from"], "%m/%d/%Y")]

    results, ledgers, candidate_rows = [], [], []
    for i, (name, feed, reference) in enumerate(zip(RUN_NAMES, open_feeds, references)):
        feed.one_minute, feed.levels = one_minute, levels
        feed.session_stats = retained_indicators(feed, reset_at_session=True)
        feed.candle_force = retained_indicators(feed, force_body=True)
        run_results = []
        for reading in definitions:
            predicted, qualified = evaluate(feed, reading, reference)
            result = dict(reading=reading.name, run=name, qualified=qualified, **score(predicted, reference))
            run_results.append(result)
            if i < len(RUNS) and reading is definitions[0]:
                native_path = NATIVE / RUNS[i] / "trades.csv"
                if native_path.is_file():
                    assert predicted == load_trades(native_path)
                    print(f"{name} Round 2 baseline matches all {len(predicted)} native replica rows")
            if reading.name in LEDGER_READINGS:
                ledgers.extend(dict(reading=reading.name, **row)
                               for row in ledger(feed, reference, predicted, name))
            if reading.name == CANDIDATE:
                candidate_rows.extend(dict(run=name, **trade._asdict()) for trade in predicted)
        results.extend(run_results)
        print(f"\n{name}: {len(reference)} reference rows, {len(feed.signals)} base eligible signals")
        entries = [r for r in run_results if not r["reading"].startswith("Forced")]
        for r in sorted(entries, key=lambda r: (-r["exact"], r["extras"]))[:10]:
            print(f"{r['exact']:3}/{r['reference']:2} rows, {r['predicted']:4} trades, "
                  f"{r['qualified']:2} isolated entries: {r['reading']}")
    exact_all = [r.name for r in definitions if r.exit is None
                 and all(row["exact"] == row["reference"] == row["predicted"]
                         for row in results if row["reading"] == r.name)]
    assert len(results) == len(definitions) * len(RUN_NAMES)
    print(f"\n{len(definitions)} fixed readings, {len(results)} per-run scores")
    print(f"Entry readings exactly reproducing all four exports: {exact_all}")
    write_csv("reading_scores.csv", results)
    write_csv("comparison_ledger.csv", ledgers)
    write_csv("candidate_trades.csv", candidate_rows)


LEDGER_READINGS = {
    CANDIDATE,
    "Opening/carry with delta bypass",
    "Native bar delta [0] opposite; Minute bypass",
    "Native bar delta [1] opposite; Minute bypass",
    "Native bar delta [2] opposite; Minute bypass",
}


if __name__ == "__main__":
    main()
