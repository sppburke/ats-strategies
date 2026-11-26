"""Scoring ledger for fixed readings. The replay never consumes oracle fields."""
import json
import sys
from collections import Counter
from itertools import product
from pathlib import Path

from reference import TICK, captures, load_oracle, sign, tape


def stack_lengths(levels, ratio, comparison, zeros, inclusive):
    buy, sell = [], []
    current_buy = current_sell = 0
    for n, (_, bid, ask) in enumerate(levels):
        if comparison == "diagonal":
            if n == 0:
                continue
            bid = levels[n - 1][1]
        buy_ok = ask > 0 and (bid > 0 or zeros) and (
            ask >= bid * ratio if inclusive else ask > bid * ratio)
        sell_ok = bid > 0 and (ask > 0 or zeros) and (
            bid >= ask * ratio if inclusive else bid > ask * ratio)
        if buy_ok:
            current_buy += 1
        elif current_buy:
            buy.append(current_buy)
            current_buy = 0
        if sell_ok:
            current_sell += 1
        elif current_sell:
            sell.append(current_sell)
            current_sell = 0
    if current_buy:
        buy.append(current_buy)
    if current_sell:
        sell.append(current_sell)
    return buy, sell


def stack_count(lengths, minimum, count):
    qualified = [length for length in lengths if length >= minimum]
    return {
        "longest": max(lengths, default=0),
        "qualified-longest": max(qualified, default=0),
        "runs": len(qualified),
        "levels": sum(qualified),
        "overlaps": sum(length - minimum + 1 for length in qualified),
        "nonoverlaps": sum(length // minimum for length in qualified),
    }[count]


def main(destination):
    results = {}
    totals = {}
    runs = captures()
    data = tape(runs)
    for run in runs:
        bars, ladders = data[run.name]
        rows = load_oracle(run)
        cfg = run.settings
        counts = Counter()
        for row in rows:
            i = int(row["barIdx"]) - 1
            b, p, following = bars[i], bars[i - 1], bars[i + 1]

            def check(column, reading, value):
                key = (column, reading)
                counts[key] += row[column] == str(value)

            for name, value in {"logged close": b.close - p.close,
                                "next close": following.close - b.close,
                                "candle body": b.close - b.open}.items():
                check("outcomeTicks", name, f"{value / TICK:.2f}")
            for name, value in {"candle body": b.close - b.open,
                                "close change": b.close - p.close,
                                "close midpoint": b.location - 0.5}.items():
                check("diverge", name, sign(value) if sign(value) == -sign(b.delta) else 0)
            for comparison, zeros, inclusive in product(("diagonal", "same"), (False, True), (False, True)):
                buy, sell = stack_lengths(ladders[b.id], cfg.imbalance_ratio, comparison, zeros, inclusive)
                for method in ("longest", "qualified-longest", "runs", "levels", "overlaps", "nonoverlaps"):
                    name = f"{comparison}, zeros {'admitted' if zeros else 'excluded'}, {'>=' if inclusive else '>'}, {method}"
                    for column, lengths in (("stackBuy", buy), ("stackSell", sell)):
                        check(column, name, stack_count(lengths, cfg.stack_min, method))

            # One synthetic letter per completed historical bar. StepTicks and
            # StepDelta are panel measurements. Score the display letter here.
            for source, amount in {"body": (b.close - b.open) / TICK,
                                   "close change": (b.close - p.close) / TICK}.items():
                for name_of_multiple, multiple in (("one", 1), ("two", 2), ("StackMin", cfg.stack_min)):
                    for inclusive in (False, True):
                        active_x = abs(amount) >= cfg.step_ticks if inclusive else abs(amount) > cfg.step_ticks
                        strong_x = abs(amount) >= multiple * cfg.step_ticks if inclusive else abs(amount) > multiple * cfg.step_ticks
                        active_d = abs(b.delta) >= cfg.step_delta if inclusive else abs(b.delta) > cfg.step_delta
                        for policy in ("price only", "price first", "delta first", "conflict balance"):
                            direction = sign(amount) if active_x else 0
                            strong = strong_x
                            balanced = False
                            if active_d and (policy == "delta first" or (policy == "price first" and not direction)):
                                direction, strong = sign(b.delta), True
                            if active_d and policy == "conflict balance":
                                if direction == -sign(b.delta):
                                    balanced = True
                                else:
                                    direction, strong = sign(b.delta), True
                            letter = "^" if balanced else ("B" if direction > 0 else "S") if strong and direction else ("b" if direction > 0 else "s") if direction else ""
                            name = f"{source}, strong at {name_of_multiple} steps, {'inclusive' if inclusive else 'strict'}, {policy}"
                            check("barString", name, letter)

        results[run.name] = {f"{column} | {name}": n for (column, name), n in sorted(counts.items())}
        totals[run.name] = len(rows)
    ledger = {"rows": totals, "readings": results}
    Path(destination).write_text(json.dumps(ledger, indent=2) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
