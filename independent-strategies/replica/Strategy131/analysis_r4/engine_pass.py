"""Score the labeled engine readings as forward and forced-entry replays."""

import csv
from dataclasses import replace

from engine import EntryRule, ExitRule, Feed, TERMS, score
from inputs import load_runs
from market import HERE, load_bars, load_volumetric


def run_pass():
    runs = [r for r in load_runs() if r.config and not r.config.RequireOppositeDelta]
    volume, deltas = load_volumetric()
    feeds = {"M5": Feed(load_bars(), None, [r for r in runs if r.series == "M5"]),
             "OFV5": Feed(volume, deltas, [r for r in runs if r.series == "OFV5"])}
    e, x = EntryRule(), ExitRule()
    readings = [("engine default", e, x, False, False)]
    for i in TERMS:
        readings.append(("omit " + i, replace(e, terms=tuple(j for j in TERMS if j != i)), x, False, False))
    for source, terms in (("histogram", ("hist", "hist_slope")), ("signal", ("average", "average_slope"))):
        readings.append(("MACD " + source, replace(e, terms=TERMS[:2] + terms + TERMS[4:]), x, False, False))
    for setting, variants in (("offset", [0, 2]), ("adx_offset", [0, 2]), ("scope", ["opening"]),
                              ("window", ["inclusive-end", "strict-start"])):
        for value in variants:
            readings.append((f"{setting} {value}", replace(e, **{setting: value}), x, False, False))
    readings.append(("candle-body Force", e, x, True, False))
    readings.append(("forced exit default", e, x, False, True))
    for setting, variants in (
        ("reversal", ["current-force", "macd", "either", "setup-loss", "none"]),
        ("stop", ["signal"]), ("trail", ["close"]), ("excursion", ["full", "favorable-first"]),
        ("priority", ["reversal"]), ("trail_order", ["trailing-first"]),
    ):
        for value in variants:
            readings.append((f"forced {setting} {value}", e, replace(x, **{setting: value}), False, True))
    with (HERE / "engine_scores.csv").open("w", newline="") as handle, (
            HERE / "engine_differences.csv").open("w", newline="") as differences:
        writer = csv.writer(handle)
        ledger = csv.writer(differences)
        writer.writerow(("reading", "run", "forced", *score([], [])))
        ledger.writerow(("run", "mode", "kind", "side", "entry", "keyed exit",
                         "replay exit", "keyed prices/excursions", "replay prices/excursions"))
        for label, entry, exit_, body, forced in readings:
            scores = []
            for run in runs:
                model = feeds[run.series].simulate(run, entry, exit_, body=body, forced=forced)
                summary = score(model, run.trades)
                writer.writerow((label, run.name, forced, *summary.values()))
                scores.append(f"{summary['exact']}/{summary['entries']}/{summary['predicted']}")
                if label in ("engine default", "forced exit default"):
                    by_entry = {t.identity: t for t in model}
                    refs = {t.identity: t for t in run.trades}
                    for key in sorted(refs.keys() | by_entry.keys()):
                        a, b = refs.get(key), by_entry.get(key)
                        if a and b and a.comparable == b.comparable:
                            continue
                        if forced and not (a and b):
                            continue
                        ledger.writerow((run.name, label, "different" if a and b else "missing" if a else "extra",
                                         key[1], key[0], (a.exit, a.exit_name) if a else "",
                                         (b.exit, b.exit_name) if b else "",
                                         (a.entry_price, a.exit_price, a.mae, a.mfe) if a else "",
                                         (b.entry_price, b.exit_price, b.mae, b.mfe) if b else ""))
            print(label, " ".join(scores), flush=True)


if __name__ == "__main__":
    run_pass()
