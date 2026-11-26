"""Fixed regime, banner, and footer readings for the Bar Frequency Curve."""
import itertools
import math

DEADBAND_UNITS = 3  # Three mean-reversion scales below the post's illustrated crossover.
DEFAULT_LOOKBACK = 100
BANNER_RULES = ("majority", "plurality", "weak-majority", "oscillating-mixed")
CROSS_RULES = tuple(f"X{i}" for i in range(9))


def scale_label(ticks):
    return f"{ticks} tick" if ticks < 1000 else f"{ticks / 1000:g}k tick"


def ordinary_labels(values, bound, inclusive=False):
    def label(value):
        if not math.isfinite(value):
            return "—"
        if value == 0 or abs(value) < bound or (inclusive and abs(value) == bound):
            return "Weak / Flat"
        return "Momentum" if value > 0 else "Mean Rev"
    return [label(value) for value in values]


def crossing(values, labels, rule):
    if rule == "X0" or not all(map(math.isfinite, values)):
        return None
    if rule in ("X1", "X2"):
        positives = [i for i, (value, label) in enumerate(zip(values, labels))
                     if (value > 0 if rule == "X1" else label == "Momentum")]
        negatives = [i for i, (value, label) in enumerate(zip(values, labels))
                     if (value < 0 if rule == "X1" else label == "Mean Rev")]
        if positives and negatives and negatives[-1] < positives[0]:
            return positives[0]
        return None
    for i in range(1, len(values) - 1):
        if rule == "X3":
            if values[i - 1] < 0 and all(value > 0 for value in values[i:]):
                return i
            continue
        if labels[i - 1] != "Mean Rev" or labels[i] != "Momentum":
            continue
        tail_is_momentum = all(label == "Momentum" for label in labels[i:])
        lower_majority = labels[:i].count("Mean Rev") * 2 > i
        if rule == "X4" and tail_is_momentum:
            return i
        if rule == "X5" and tail_is_momentum and lower_majority:
            return i
        if rule == "X6" and i >= 2 and labels[i - 2] == "Mean Rev" and labels[i + 1] == "Momentum":
            return i
        if rule == "X7" and lower_majority and labels[i:].count("Momentum") * 2 > len(labels) - i:
            return i
        if rule == "X8" and tail_is_momentum:
            return i - 1 if abs(values[i - 1]) < abs(values[i]) else i
    return None


def footer_counts(labels):
    return [labels.count("Mean Rev"), labels.count("Momentum"), labels.count("Weak / Flat")]


def banner(values, counts, ticks, crossover, dominance="majority", crossover_first=True):
    mean_rev, momentum, weak = counts
    total = len(ticks)
    if not all(map(math.isfinite, values)):
        return "WAITING FOR SCORES"
    cross_text = None
    if crossover is not None:
        cross_text = f"CROSSOVER AT {scale_label(ticks[crossover])} | mean rev below, momentum above"
        if crossover_first:
            return cross_text
    mixed = f"MIXED - PROCEED WITH CAUTION | MR:{mean_rev} MOM:{momentum} WEAK:{weak}"
    if dominance == "oscillating-mixed":
        signs = [value > 0 for value in values if value != 0]
        if sum(a != b for a, b in zip(signs, signs[1:])) > 1:
            return mixed
    if dominance == "plurality":
        mr_dominates = mean_rev > max(momentum, weak)
        momentum_dominates = momentum > max(mean_rev, weak)
    else:
        mr_dominates = mean_rev * 2 > total
        momentum_dominates = momentum * 2 > total
    if mr_dominates:
        return f"MEAN REVERSION DOMINATES | {mean_rev} of {total} scales"
    if momentum_dominates:
        return f"MOMENTUM DOMINATES | {momentum} of {total} scales"
    if dominance == "weak-majority" and weak * 2 > total:
        return f"WEAK / FLAT DOMINATES | {weak} of {total} scales"
    return cross_text or mixed


def table(values, ticks, default_lookback=DEFAULT_LOOKBACK):
    ordinary = ordinary_labels(values, DEADBAND_UNITS / default_lookback)
    counts = footer_counts(ordinary)
    crossover = crossing(values, ordinary, "X4")
    labels = ordinary.copy()
    if crossover is not None:
        labels[crossover] = "Crossover"
    return {
        "regimes": labels,
        "footer": counts,
        "chart": f"{ticks[0]} tick",
        "banner": banner(values, counts, ticks, crossover),
    }


def compare_rows(oracle, predicted):
    return sum(actual == expected for day, row in oracle.items()
               for actual, expected in zip(predicted[day], row["regimes"]))


def compare_counts(oracle, predicted):
    return sum(actual == expected for day, row in oracle.items()
               for actual, expected in zip(predicted[day], row["footer"]))


def score_display_readings(oracle, values, ticks, default_lookback, rendered):
    result = {}
    row_count = sum(len(row["scores"]) for row in oracle.values())
    footer_fields = 3 * len(oracle)
    ordinary = {day: ordinary_labels(scores, DEADBAND_UNITS / default_lookback)
                for day, scores in values.items()}
    crossovers = {day: crossing(scores, ordinary[day], "X4") for day, scores in values.items()}
    counts = {day: footer_counts(labels) for day, labels in ordinary.items()}
    for units, mode in itertools.product(range(5), ("raw-strict", "raw-inclusive", "display-strict")):
        labels = {}
        for day, scores in values.items():
            inputs = [float(rendered(score)) for score in scores] if mode == "display-strict" else scores
            labels[day] = ordinary_labels(inputs, units / default_lookback, mode == "raw-inclusive")
            if crossovers[day] is not None:
                labels[day][crossovers[day]] = "Crossover"
        result[f"W{units}/{mode}"] = {"exact_rows": compare_rows(oracle, labels), "rows": row_count}
    for rule in CROSS_RULES:
        labels = {day: entries.copy() for day, entries in ordinary.items()}
        matches = 0
        for day, scores in values.items():
            index = crossing(scores, labels[day], rule)
            if index is not None:
                labels[day][index] = "Crossover"
            matches += banner(scores, counts[day], ticks, index) == oracle[day]["banner"]
        result[rule] = {"exact_rows": compare_rows(oracle, labels), "rows": row_count,
                        "exact_banners": matches, "banners": len(oracle)}
    for grouping in ("ordinary", "weak", "omit"):
        predicted = {}
        for day, labels in ordinary.items():
            labels = labels.copy()
            if crossovers[day] is not None and grouping != "ordinary":
                labels[crossovers[day]] = "Weak / Flat" if grouping == "weak" else "—"
            predicted[day] = footer_counts(labels)
        result[f"count/{grouping}"] = {"exact_count_fields": compare_counts(oracle, predicted),
                                      "count_fields": footer_fields}
    for rule, crosses_first in itertools.product(BANNER_RULES, (True, False)):
        matches = sum(banner(values[day], counts[day], ticks, crossovers[day], rule, crosses_first)
                      == row["banner"] for day, row in oracle.items())
        ordering = "crossover-first" if crosses_first else "dominance-first"
        result[f"banner/{rule}/{ordering}"] = {"exact_banners": matches, "banners": len(oracle)}
    for name, report in (("primary", "5 minute"), ("first", f"{ticks[0]} tick"),
                         ("last", f"{ticks[-1]} tick")):
        result[f"chart/{name}"] = {"exact_round_2": sum(report == row["chart"] for row in oracle.values()),
                                  "round_2": len(oracle), "earlier_audit": report == "1500 tick"}
    return result
