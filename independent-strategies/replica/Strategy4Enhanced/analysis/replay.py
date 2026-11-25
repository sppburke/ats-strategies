"""Model the fixed bracket readings and replay the strategy without oracle state."""

from collections import Counter
from dataclasses import dataclass, replace

from entries import REVERSAL, RULES, entry_score, load_case, market_fill, nt8_indicators, signals
from inputs import DOLLARS_PER_TICK, SESSION_CLOSE, SLIPPAGE, STOP, STOP_TICKS, TARGET, TARGET_TICKS, WARMUP


@dataclass(frozen=True)
class ExitRule:
    base: str = "fill"
    order: str = "near"
    clip_stop: bool = True
    limit_touch: bool = False
    clip_close: bool = False
    reverse_clip: bool = True
    reversal_gap_priority: bool = False
    reenter_exit_bar: bool = True
    reversal_gate: str = "none"


@dataclass(frozen=True)
class Position:
    entry: int
    side: int
    price: int
    base: int


@dataclass(frozen=True)
class Fill:
    price: int
    name: str


@dataclass(frozen=True)
class Completed:
    position: Position
    exit: int
    fill: Fill

    @property
    def pnl(self):
        return (self.fill.price - self.position.price) * self.position.side * DOLLARS_PER_TICK


BASELINE = ExitRule()
EXIT_RULES = {
    "X1": BASELINE,
    "X2": replace(BASELINE, base="signal-close"),
    "X3": replace(BASELINE, order="stop"),
    "X4": replace(BASELINE, order="target"),
    "X5": replace(BASELINE, order="candle"),
    "X6": replace(BASELINE, clip_stop=False),
    "X7": replace(BASELINE, limit_touch=True),
    "X8": replace(BASELINE, clip_close=True),
    "X9": replace(BASELINE, reverse_clip=False),
    "X10": replace(BASELINE, reversal_gap_priority=True),
    "X11": replace(BASELINE, reenter_exit_bar=False),
    "X12": replace(BASELINE, clip_close=True, reversal_gate="flat"),
    "X13": replace(BASELINE, clip_close=True, reversal_gate="all"),
    "X14": replace(BASELINE, clip_close=True, reversal_gate="stop"),
}


def new_position(bars, i, side, price, rule):
    return Position(i, side, price, price if rule.base == "fill" else bars[i - 1].close)


def bracket_fill(bar, i, position, rule, open_only=False):
    side = position.side
    stop = side * position.base - STOP_TICKS
    target = side * position.base + TARGET_TICKS
    open_ = side * bar.open
    adverse = bar.low if side == 1 else -bar.high
    favorable = bar.high if side == 1 else -bar.low

    def hits_target(price):
        return price >= target if rule.limit_touch else price > target

    stop_hit = adverse <= stop
    target_hit = hits_target(favorable)
    if i > position.entry and open_ <= stop:
        target_hit = False
        stop = open_
    elif i > position.entry and hits_target(open_):
        stop_hit = False
        target = open_
    elif open_only:
        return None
    elif stop_hit and target_hit:
        if rule.order == "near":
            stop_hit = open_ - adverse <= favorable - open_
        elif rule.order == "candle":
            stop_hit = side * (bar.close - bar.open) >= 0
        else:
            stop_hit = rule.order == "stop"
        target_hit = not stop_hit

    if stop_hit:
        stop -= SLIPPAGE
        return Fill(side * (max(adverse, stop) if rule.clip_stop else stop), STOP)
    if target_hit:
        return Fill(side * target, TARGET)
    return None


def exit_on_bar(bar, i, position, opposite_pending, rule):
    if opposite_pending:
        if rule.reversal_gap_priority:
            bracket = bracket_fill(bar, i, position, rule, open_only=True)
            if bracket is not None:
                return bracket
        side = -position.side
        price = market_fill(bar, side) if rule.reverse_clip else bar.open + side * SLIPPAGE
        return Fill(price, REVERSAL)
    bracket = bracket_fill(bar, i, position, rule)
    if bracket is not None:
        return bracket
    if bar.session_last:
        side = -position.side
        price = market_fill(bar, side, bar.close) if rule.clip_close else bar.close + side * SLIPPAGE
        return Fill(price, SESSION_CLOSE)
    return None


def exit_score(bars, index, trades, sig, rule, warmup=WARMUP):
    score = Counter()
    misses = []
    reversals = {t.exit for t in trades if t.exit_name == REVERSAL}
    for t in trades:
        entry = index.get(t.entry, -1)
        exit_ = index.get(t.exit, -1)
        if entry - 1 < warmup or exit_ < 0:
            continue
        position = new_position(bars, entry, t.side, t.entry_price, rule)
        predicted = None
        for i in range(entry, len(bars)):
            opposite = i > entry and sig[i - 1] == -t.side and not bars[i - 1].session_last
            if rule.reversal_gate == "all" and i - 1 == entry and t.entry in reversals:
                opposite = False
            fill = exit_on_bar(bars[i], i, position, opposite, rule)
            if fill is not None:
                predicted = (i, fill)
                break
        exact = predicted == (exit_, Fill(t.exit_price, t.exit_name))
        score["n"] += 1
        score[(t.exit_name, "n")] += 1
        score["exact"] += exact
        score[(t.exit_name, "exact")] += exact
        if predicted is not None:
            i, fill = predicted
            score["time"] += i == exit_
            score["name"] += fill.name == t.exit_name
            score["price"] += fill.price == t.exit_price
        if not exact:
            misses.append((t, predicted))
    return score, misses


def simulate(bars, sig, rule, reverse=True):
    completed = []
    position = None
    pending = 0
    for i, bar in enumerate(bars):
        exited = False
        reversed_here = False
        if pending:
            if position is not None:
                fill = exit_on_bar(bar, i, position, True, rule)
                completed.append(Completed(position, i, fill))
                reversed_here = fill.name == REVERSAL
            position = new_position(bars, i, pending, market_fill(bar, pending), rule)
        if position is not None:
            fill = exit_on_bar(bar, i, position, False, rule)
            if fill is not None:
                completed.append(Completed(position, i, fill))
                position = None
                exited = True
        pending = 0
        blocked_reversal_bar = reversed_here and (
            rule.reversal_gate == "all"
            or (exited and rule.reversal_gate == "flat")
            or (exited and rule.reversal_gate == "stop" and fill.name == STOP)
        )
        if (not bar.session_last and not blocked_reversal_bar and (rule.reenter_exit_bar or not exited)
                and (position is None or (reverse and sig[i] == -position.side))):
            pending = sig[i]
    return completed


def replay_score(bars, trades, completed):
    keyed = {(t.entry, t.side): t for t in trades}
    shared = 0
    exact = 0
    differences = []
    simulated_only = []
    for row in completed:
        position = row.position
        stamp = bars[position.entry].time
        oracle = keyed.pop((stamp, position.side), None)
        if oracle is None:
            simulated_only.append(row)
            continue
        shared += 1
        signal = "Long" if position.side == 1 else "Short"
        same = (oracle.qty == 1 and oracle.signal == signal and oracle.entry_price == position.price
                and oracle.exit == bars[row.exit].time and oracle.exit_price == row.fill.price
                and oracle.exit_name == row.fill.name and oracle.pnl == row.pnl)
        exact += same
        if not same:
            differences.append((oracle, row))
    return {
        "oracle": len(trades),
        "sim": len(completed),
        "shared": shared,
        "exact": exact,
        "net oracle": sum(t.pnl for t in trades),
        "net sim": sum(t.pnl for t in completed),
    }, (differences, simulated_only, list(keyed.values()))


def describe_exit_miss(bars, record):
    t, predicted = record
    want = (str(t.exit), t.exit_name, t.exit_price)
    got = None if predicted is None else (str(bars[predicted[0]].time), predicted[1].name, predicted[1].price)
    return t.number, str(t.entry), t.side, t.entry_price, want, got


def main():
    for name in ("minute15", "minute5"):
        bars, index, trades = load_case(name)
        diff, adx = nt8_indicators(bars)
        sig = signals(bars, diff, adx, RULES["E1"])
        print(f"\n=== {name} ===")
        for rule_name, rule in EXIT_RULES.items():
            score, misses = exit_score(bars, index, trades, sig, rule)
            full, differences = replay_score(bars, trades, simulate(bars, sig, rule))
            print(f"{rule_name}: exit {score['exact']}/{score['n']} "
                  f"(time {score['time']}, name {score['name']}, price {score['price']}); {full}")
            print(" ", ", ".join(f"{n} {score[(n, 'exact')]}/{score[(n, 'n')]}"
                                   for n in (STOP, TARGET, REVERSAL, SESSION_CLOSE)))
            if rule.reversal_gate != "none":
                conditional, _ = entry_score(bars, index, trades, sig, True, rule.reversal_gate)
                print(f"  conditional entry {conditional['hits']}/{conditional['pairs']}")
            if rule_name == "X1":
                print("  first exit misses (prices in ticks)")
                for record in misses[:10]:
                    print("   ", describe_exit_miss(bars, record))
                changed, extra, missing = differences
                print("  first shared entry discrepancies (prices in ticks)")
                for t, row in changed[:10]:
                    print("   ", describe_exit_miss(bars, (t, (row.exit, row.fill))))
                print("  first simulated-only entries",
                      [(str(bars[r.position.entry].time), r.position.side) for r in extra[:12]])
                print("  first oracle-only entries", [(r.number, str(r.entry), r.side) for r in missing[:12]])
        for rule_name, rule in RULES.items():
            alt = signals(bars, diff, adx, rule)
            full, _ = replay_score(bars, trades, simulate(bars, alt, BASELINE, rule.reverse))
            print(f"{rule_name}+X1: {full}")


if __name__ == "__main__":
    main()
