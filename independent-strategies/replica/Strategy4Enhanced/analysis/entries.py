"""Score predeclared entry rules using the keyed runs' own exits."""

import datetime as dt
from collections import Counter
from dataclasses import dataclass

from inputs import (ADX_PERIOD, ADX_THRESHOLD, BARS_REQUIRED, MACD_FAST,
                    MACD_SLOW, MACD_SMOOTH, ORACLES, SESSION_CLOSE, STOP,
                    SLIPPAGE, WARMUP, load_bars, load_trades)


REVERSAL = "Close position"
ORIGINAL_START = dt.time(2)
ORIGINAL_END = dt.time(15)


@dataclass(frozen=True)
class EntryRule:
    cross: str = "one"
    adx: str = "two"
    original_hours: bool = False
    reverse: bool = True


RULES = {
    "E1": EntryRule(),
    "E2": EntryRule(cross="within-two"),
    "E3": EntryRule(cross="two-endpoints"),
    "E4": EntryRule(adx="one"),
    "E5": EntryRule(adx="consecutive"),
    "E6": EntryRule(adx="threshold"),
    "E7": EntryRule(original_hours=True),
    "E8": EntryRule(reverse=False),
    "E9": EntryRule(cross="one-with-tie"),
    "E10": EntryRule(cross="within-two", adx="one"),
}


def nt8_indicators(bars):
    fast_weight, slow_weight, avg_weight = (2.0 / (p + 1)
                                           for p in (MACD_FAST, MACD_SLOW, MACD_SMOOTH))
    fast = slow = bars[0].close
    avg = 0.0
    diff = [0.0]
    adx = [50.0]
    pos_dm = neg_dm = 0.0
    tr_sum = bars[0].high - bars[0].low
    for i, bar in enumerate(bars[1:], 1):
        prev = bars[i - 1]
        fast = fast_weight * bar.close + (1.0 - fast_weight) * fast
        slow = slow_weight * bar.close + (1.0 - slow_weight) * slow
        macd = fast - slow
        avg = avg_weight * macd + (1.0 - avg_weight) * avg
        diff.append(macd - avg)

        up = bar.high - prev.high
        down = prev.low - bar.low
        tr = max(bar.high - bar.low, abs(bar.high - prev.close), abs(bar.low - prev.close))
        if i >= ADX_PERIOD:
            tr_sum -= tr_sum / ADX_PERIOD
            pos_dm -= pos_dm / ADX_PERIOD
            neg_dm -= neg_dm / ADX_PERIOD
        tr_sum += tr
        pos_dm += up if up > down and up > 0 else 0
        neg_dm += down if down > up and down > 0 else 0
        plus = 100.0 * pos_dm / tr_sum if tr_sum else 0.0
        minus = 100.0 * neg_dm / tr_sum if tr_sum else 0.0
        dx_total = plus + minus
        adx.append(((ADX_PERIOD - 1) * adx[-1] + 100.0 * abs(plus - minus) / dx_total)
                   / ADX_PERIOD if dx_total else 50.0)
    return diff, adx


def signals(bars, diff, adx, rule):
    result = [0] * len(bars)
    for i in range(BARS_REQUIRED, len(bars)):
        if adx[i] <= ADX_THRESHOLD:
            continue
        if rule.original_hours and not ORIGINAL_START <= bars[i].time.time() < ORIGINAL_END:
            continue
        if rule.adx == "two" and adx[i] <= adx[i - 2]:
            continue
        if rule.adx == "one" and adx[i] <= adx[i - 1]:
            continue
        if rule.adx == "consecutive" and not adx[i] > adx[i - 1] > adx[i - 2]:
            continue
        for side in (1, -1):
            current, previous, two_ago = (side * diff[i - lag] for lag in (0, 1, 2))
            cross = current > 0 > previous
            if rule.cross == "within-two":
                cross = cross or previous > 0 > two_ago
            elif rule.cross == "two-endpoints":
                cross = current > 0 >= two_ago
            elif rule.cross == "one-with-tie":
                cross = current > 0 >= previous
            if cross:
                result[i] = side
                break
    return result


def market_fill(bar, side, price=None):
    if price is None:
        price = bar.open
    return min(bar.high, price + SLIPPAGE) if side == 1 else max(bar.low, price - SLIPPAGE)


def load_case(name):
    directory, period, first, last = ORACLES[name]
    bars = load_bars(period, first, last)
    index = {bar.time: i for i, bar in enumerate(bars)}
    assert len(index) == len(bars)
    return bars, index, load_trades(directory)


def entry_score(bars, index, trades, sig, reverse, reversal_gate="none"):
    score = Counter()
    examples = []
    reversal_stamps = {t.exit for t in trades if t.exit_name == REVERSAL}
    for t in trades:
        entry = index.get(t.entry, -1)
        if entry - 1 < WARMUP:
            continue
        score["raw n"] += 1
        score["raw hits"] += sig[entry - 1] == t.side
    for previous, expected in zip(trades, trades[1:]):
        entry = index.get(expected.entry)
        prior_entry = index.get(previous.entry)
        prior_exit = index.get(previous.exit)
        if (entry is None or prior_entry is None or prior_exit is None
                or prior_entry - 1 < WARMUP):
            score["skipped"] += 1
            continue
        start = prior_exit
        if previous.exit_name == REVERSAL and reverse:
            start -= 1
        if previous.exit_name == SESSION_CLOSE:
            start += 1
        if previous.entry == previous.exit and previous.entry in reversal_stamps:
            if reversal_gate in ("flat", "all") or (reversal_gate == "stop" and previous.exit_name == STOP):
                start += 1
        first = None
        for j in range(start, entry):
            if bars[j].session_last:
                continue
            if reversal_gate == "all" and j == prior_entry and previous.entry in reversal_stamps:
                continue
            if sig[j] and (j >= prior_exit or sig[j] == -previous.side):
                first = (j + 1, sig[j])
                break
        score["pairs"] += 1
        score["hits"] += first == (entry, expected.side)
        score["no signal"] += first is None
        score["early"] += first is not None and first[0] < entry
        score["wrong side"] += first is not None and first[0] == entry and first[1] != expected.side
        score["premature reverse"] += reverse and any(
            sig[j] == -previous.side and not bars[j].session_last
            and not (reversal_gate == "all" and j == prior_entry and previous.entry in reversal_stamps)
            for j in range(prior_entry, prior_exit - 1)
        )
        if first != (entry, expected.side) and len(examples) < 12:
            found = None if first is None else (str(bars[first[0]].time), first[1])
            examples.append((expected.number, str(expected.entry), expected.side, found,
                             sig[entry - 1], str(previous.exit), previous.exit_name))
    return score, examples


def main():
    for name in ("minute15", "minute5"):
        bars, index, trades = load_case(name)
        diff, adx = nt8_indicators(bars)
        print(f"\n=== {name} === bars={len(bars)} ({bars[0].time} to {bars[-1].time})")
        print("missing entry stamps", [(t.number, str(t.entry)) for t in trades if t.entry not in index])
        print("missing exit stamps", [(t.number, str(t.exit)) for t in trades if t.exit not in index])
        sample = [t for t in trades if index.get(t.entry, -1) - 1 >= WARMUP]
        print("market fill exact, normal/unclipped",
              sum(t.entry_price == market_fill(bars[index[t.entry]], t.side) for t in sample),
              sum(t.entry_price == bars[index[t.entry]].open + t.side * SLIPPAGE for t in sample),
              "/", len(sample))
        for rule_name, rule in RULES.items():
            sig = signals(bars, diff, adx, rule)
            score, misses = entry_score(bars, index, trades, sig, rule.reverse)
            print(f"{rule_name}: conditional {score['hits']}/{score['pairs']}, "
                  f"raw {score['raw hits']}/{score['raw n']}, skipped {score['skipped']}, "
                  f"early {score['early']}, none {score['no signal']}, wrong side {score['wrong side']}, "
                  f"prior trades with premature reversal signal {score['premature reverse']}")
            if rule_name == "E1":
                print("  first misses (number, oracle entry, side, predicted by oracle entry, "
                      "raw side, prior exit, reason)")
                for example in misses:
                    print(" ", example)


if __name__ == "__main__":
    main()
