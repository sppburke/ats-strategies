"""Full replica and primary/secondary comparisons with machine-readable ledgers."""
import csv
import datetime as dt
import hashlib
import json
from dataclasses import replace
from collections import Counter

from common import (INSTRUMENT, LONG, MINUTE_BARS, OUTPUT, POINT_VALUE,
                    PRIMARY, SECONDARY, SIGNALS, START, END, Bar, Trade, index_of, load_oracle,
                    load_tick_bars, profit_ticks, session_date)
from entry import (DailyPnL, EntryReading, Signals, conditional, first_readings,
                   followup_readings, gate_readings, score as entry_score)
from exits import (SESSION_CLOSE, STOP_NAME, ExitReading, comparisons, last_bars,
                   open_position, readings as exit_readings, score as exit_score, step)

MINUTE_FROM, MINUTE_TO = dt.date(2025, 11, 1), dt.date(2026, 11, 13)
ENTRY = EntryReading("zero cross with line", "sma", daily="gross loss with net ceiling")
EXIT = ExitReading()
EXCURSIONS = ("exclude", "include", "nearest", "farthest")
EXCURSION = "exclude"


def load_five_minute_bars():
    bars = []
    with MINUTE_BARS.open(newline="") as source:
        for row in csv.DictReader(source):
            time = dt.datetime.fromisoformat(row["time"])
            date = session_date(time)
            if date < MINUTE_FROM:
                continue
            if date > MINUTE_TO:
                break
            close_time = time + dt.timedelta(minutes=(-time.minute) % 5)
            minute = Bar(close_time, *(float(row[x]) for x in ("open", "high", "low", "close")))
            if bars and bars[-1].time == close_time:
                old = bars.pop()
                minute = Bar(close_time, old.open, max(old.high, minute.high),
                             min(old.low, minute.low), minute.close)
            bars.append(minute)
    return bars


def excursions(bars, side, entry, exit, fill, price, label, reading):
    extremes = [(bar.high, bar.low) if side == LONG else (bar.low, bar.high)
                for bar in bars[entry:exit]]
    final = bars[exit]
    hi, lo = (final.high, final.low) if side == LONG else (final.low, final.high)
    favor = [fill, price, final.open, *(high for high, _ in extremes)]
    against = [fill, price, final.open, *(low for _, low in extremes)]
    if label == SESSION_CLOSE:
        favor.append(hi)
        against.append(lo)
    elif label == STOP_NAME and price != final.open:
        closest_is_favorable = abs(hi - final.open) < abs(lo - final.open)
        if reading == "include" or (reading == "nearest" and closest_is_favorable) or (
                reading == "farthest" and not closest_is_favorable):
            favor.append(hi)
    return (max(-side * (p - fill) for p in against) * POINT_VALUE,
            max(side * (p - fill) for p in favor) * POINT_VALUE)


def simulate(signals, entry, exits, excursion_rule=EXCURSION):
    bars = signals.bars
    decisions = signals.decisions(entry.osc, entry.trend)
    session_last = last_bars(bars)
    trades, closed, entered = [], {}, set()
    pending, pos, entry_after = 0, None, 0
    for i, bar in enumerate(bars):
        if pending:
            pos = open_position(bars, i, pending, bar.open, exits)
            pending = 0
        if pos is not None:
            fill = step(bars, i, pos, exits, session_last)
            if fill is not None:
                points = pos.side * (fill.price - pos.fill)
                mae, mfe = excursions(bars, pos.side, pos.index, i, pos.fill, fill.price, fill.name,
                                      excursion_rule)
                trades.append(Trade(len(trades), INSTRUMENT, pos.side, 1, pos.fill, fill.price,
                                    bars[pos.index].time, bar.time, SIGNALS[pos.side], fill.name,
                                    points * POINT_VALUE, 0.0, mae, mfe, points, "Backtest"))
                closed.setdefault(signals.day(i, entry), DailyPnL()).record(
                    profit_ticks(pos.side, pos.fill, fill.price), fill.name)
                pos = None
                entry_after = i + entry.after_exit
        if (pos is None and decisions[i] and i not in session_last and i >= entry_after
                and signals.window_passes(i, entry.window) and signals.gate(i, entry, closed, entered)):
            pending = decisions[i]
            entered.add(signals.day(i, entry))
    return trades


FIELDS = ("instrument", "side", "qty", "ep", "xp", "et", "xt", "entry_name", "exit_name",
          "pnl", "commission", "points", "mode")


def comparison(oracle, sim):
    ko = {(t.et, t.side): t for t in oracle}
    ks = {(t.et, t.side): t for t in sim}
    shared = ko.keys() & ks.keys()
    matching = {k for k in shared if all(getattr(ko[k], a) == getattr(ks[k], a) for a in FIELDS)}
    full = {k for k in matching if ko[k] == ks[k]}
    return ko, ks, shared, matching, full


def summary(oracle, sim):
    _, _, shared, matching, full = comparison(oracle, sim)
    return {
        "oracle_trades": len(oracle), "simulated_trades": len(sim),
        "shared_entries": len(shared), "identical_trade_fields": len(matching),
        "all_columns_equal": len(full),
        "recall": round(100 * len(shared) / len(oracle), 6),
        "precision": round(100 * len(shared) / len(sim), 6) if sim else 0,
        "free_running_identical_pct": round(100 * len(matching) / len(oracle), 6),
        "net_sim": sum(trade.pnl for trade in sim), "net_oracle": sum(trade.pnl for trade in oracle),
    }


def ledger(label, oracle, sim):
    ko, ks, shared, matching, full = comparison(oracle, sim)
    with (OUTPUT / f"{label}_replay.csv").open("w", newline="") as target:
        out = csv.writer(target)
        out.writerow(("entry_time", "side", "status", "oracle_id", "sim_id", "oracle_entry_price",
                      "sim_entry_price", "oracle_exit_time", "sim_exit_time", "oracle_exit_name",
                      "sim_exit_name", "oracle_exit_price", "sim_exit_price", "oracle_pnl", "sim_pnl",
                      "oracle_mae", "sim_mae", "oracle_mfe", "sim_mfe"))
        for key in sorted(ko.keys() | ks.keys()):
            status = ("all columns" if key in full else "trade fields" if key in matching
                      else "entry only" if key in shared else "oracle only" if key in ko else "sim only")
            actual, predicted = ko.get(key), ks.get(key)
            out.writerow((*key, status, *(getattr(t, a, "") for a in (
                "n", "ep", "xt", "exit_name", "xp", "pnl", "mae", "mfe") for t in (actual, predicted))))


def export_rows(trades):
    def number(value):
        return "0" if value == 0 else format(value, ".15g")

    def stamp(value):
        return value.isoformat(sep=" ", timespec="milliseconds")

    def quoted(value):
        return '"' + value.replace('"', '""') + '"'

    for t in trades:
        yield ",".join((str(t.n), quoted(t.instrument), "Long" if t.side == LONG else "Short",
                        str(t.qty), number(t.ep), number(t.xp), stamp(t.et), stamp(t.xt),
                        quoted(t.entry_name), quoted(t.exit_name), number(t.pnl),
                        number(t.commission), number(t.mae), number(t.mfe), number(t.points),
                        quoted(t.mode))) + "\r\n"


def local_report(label, bars, run):
    trades = load_oracle(run)
    idx = index_of(bars)
    signals = Signals(bars)
    mapped = [trade for trade in trades if trade.et in idx and trade.xt in idx]
    print(f"\n{label}: {len(bars)} bars {bars[0].time} to {bars[-1].time}.")
    print(f"Aligned stamps: {len(mapped)}/{len(trades)}. "
          f"Mapped entry fills at open: {sum(t.ep == bars[idx[t.et]].open for t in mapped)}/{len(mapped)}")
    if len(mapped) != len(trades):
        print("Unmapped oracle ids:", [t.n for t in trades if t not in mapped])
    entry_tests, extras = conditional(signals, mapped, ENTRY)
    exact_entry = entry_score(entry_tests)
    exit_tests = comparisons(bars, mapped, EXIT)
    exact_exit = exit_score(exit_tests)
    selected = simulate(signals, ENTRY, EXIT)
    result = summary(trades, selected)
    result.update({
        "conditional_entry_exact": f"{exact_entry}/{len(entry_tests)}",
        "exit_model_exact": f"{exact_exit}/{len(exit_tests)}",
    })
    print("Selected:", result)
    sim_bytes = "".join(export_rows(selected)).encode("utf-8")
    oracle_bytes = (run / "trades.csv").read_bytes()
    (OUTPUT / f"{label}_sim_trades.csv").write_bytes(sim_bytes)
    hashes = dict(
        sim_sha256=hashlib.sha256(sim_bytes).hexdigest(),
        oracle_sha256=hashlib.sha256(oracle_bytes).hexdigest(),
        bytes_equal=sim_bytes == oracle_bytes,
    )
    print("Trade export:", hashes)
    excursion_variants = []
    for rule in EXCURSIONS:
        simulated = simulate(signals, ENTRY, EXIT, rule)
        ko, ks, _, matching, full = comparison(trades, simulated)
        mae = sum(ko[k].mae == ks[k].mae for k in matching)
        mfe = sum(ko[k].mfe == ks[k].mfe for k in matching)
        print(f"Excursions {rule}: all columns {len(full)}, "
              f"MAE {mae}/{len(matching)}, MFE {mfe}/{len(matching)}")
        excursion_variants.append((rule, len(full), mae, mfe, len(matching)))
    print(f"Extra eligible entry signals after final keyed exit: {len(extras)}")
    base = replace(ENTRY, daily="closed strict")
    variants = first_readings() + gate_readings(base) + followup_readings(base) + gate_readings(ENTRY)
    print("Entry alternatives (conditional exact compared with mapped oracle):")
    entry_variants = []
    for variant in dict.fromkeys(variants):
        tests, extras = conditional(signals, mapped, variant)
        hits = entry_score(tests)
        print(f"{variant.label():82} {hits:2}/{len(tests)}, {len(extras)} trailing false signals")
        entry_variants.append((variant.label(), hits, len(tests), len(extras)))
    print("Exit alternatives (conditional exact compared with mapped oracle):")
    exit_variants = []
    for variant in exit_readings():
        attempts = comparisons(bars, mapped, variant)
        hits = exit_score(attempts)
        print(f"{variant.label():114} {hits:2}/{len(attempts)}")
        exit_variants.append((variant.label(), hits, len(attempts)))
    for t, e, p in exit_tests:
        if e != p:
            print(f"Exit mismatch #{t.n}: keyed {bars[e.bar].time} {e.price} {e.name} "
                  f"vs local {bars[p.bar].time} {p.price} {p.name}")
    print("Conditional entry misses: id expected signal stamp -> local first qualifying stamp")
    for n, i, side, proposed, predicate in entry_tests:
        if proposed != (i, side):
            print(f"{n:3} {side:+} {bars[i].time} -> "
                  f"{str(bars[proposed[0]].time) if proposed else '-':26} "
                  f"{proposed[1] if proposed else '-'}")
    print("Free-running alternatives (shared entries, identical trade fields, simulated count, net):")
    full_variants = []
    pairs = (
        [(variant, EXIT) for variant in dict.fromkeys(variants)]
        + [(ENTRY, variant) for variant in exit_readings() if variant != EXIT]
    )
    for entry_variant, exit_variant in pairs:
        score = summary(trades, simulate(signals, entry_variant, exit_variant))
        name = f"{entry_variant.label()} / {exit_variant.label()}"
        print(f"{name} -> {score['shared_entries']}, {score['identical_trade_fields']}, "
              f"{score['simulated_trades']}, {score['net_sim']}")
        full_variants.append((name, score))
    print("At exact opening and closing boundary (5-minute only):",
          Counter(bars[idx[t.et] - 1].time.time().isoformat()
                  for t in mapped if bars[idx[t.et] - 1].time.time() in (START, END)))
    ledger(label, trades, selected)
    return dict(result=result, entry_variants=entry_variants, exit_variants=exit_variants,
                full_variants=full_variants, excursion_variants=excursion_variants, hashes=hashes)


def main():
    primary = local_report("primary", load_tick_bars(), PRIMARY)
    secondary = local_report("secondary", load_five_minute_bars(), SECONDARY)
    with (OUTPUT / "scores.json").open("w") as target:
        json.dump(dict(primary=primary, secondary=secondary), target, indent=2)
        target.write("\n")


if __name__ == "__main__":
    main()
