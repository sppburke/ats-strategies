#!/usr/bin/env python3
"""Build the replay matrix and RESULT.json from the scored local artifacts."""
import calendar
import json
import re
from pathlib import Path

from census import LIST, read_trades, safe_ui

HERE = Path(__file__).resolve().parent
RESULT = HERE.parent / "RESULT.json"
END = "11/13/2026"
START_LONG = "01/01/2019"
START_SHORT = "11/01/2025"
DEFAULT_HOURS = "<Use instrument settings>"
READING_NAMES = {
    "body": "Bar momentum, close vs open",
    "close-step": "Bar momentum, close vs previous close",
    "session": "Session trend, close vs ETH open",
    "momentum14": "Sign of close minus close 14 bars ago",
    "pfe-rise": "Open Strategy 3: PFE(14, 10) rises for long, otherwise short",
    "pfe-zero": "PFE(14, 10) sign",
    "dsto6-open": "Open Strategy 6: PFE DoubleStochastics 90/10 and price DoubleStochastics slope",
    "dsto6-latch": "Retain last non-neutral open Strategy 6 signal",
    "dsto-pfe-mid": "PFE DoubleStochastics(10) vs 50",
    "dsto-price-mid": "Price DoubleStochastics(10) vs 50",
    "lin-cross": "Open Strategy 1: LinReg(14) crosses VWMA(14)",
    "lin-state": "LinReg(14) above or below VWMA(14)",
    "lin-slope": "Price LinReg(14) slope sign",
}
SCORE = re.compile(
    r"^  (\S+) +entry (\d+/\d+) (\d+/\d+) (\d+/\d+) \d+ \d+;"
    r" next entry (\d+/\d+); conditional exit (\d+/\d+); sim (\d+) (\d+) (\d+) (-?\d+\.\d+)$"
)


def analyzer_instrument(directory):
    ui = dict(safe_ui(json.loads((directory / "meta.json").read_text())))
    selector = ui["settings_actual.textBox"]
    if selector != "<ATSFIT>":
        return selector
    display = read_trades(directory / "trades.csv")[0][1]
    root, contract = display.rsplit(" ", 1)
    month = [name.upper() for name in calendar.month_abbr].index(contract[:3])
    return f"{root} {month:02}-{contract[3:]}"


def main():
    main_block = (HERE / "model.txt").read_text().split("\nES:", 1)[0]
    verification = (HERE / "verify.txt").read_text()
    readings = []
    stats = {}
    for line in main_block.splitlines():
        match = SCORE.match(line)
        if match is None:
            continue
        key, first, reverse, hold, next_entry, exits, count, shared, exact, net = match.groups()
        stats[key] = dict(count=int(count), shared=int(shared), exact=int(exact),
                          net=float(net), exits=exits)
        readings.append({
            "reading": READING_NAMES[key],
            "score": (f"{first} first entries, {reverse} reversals, {hold} holds, {next_entry} next entries, "
                      f"{exits} conditional exits. Free run: {shared} signed entry matches "
                      f"and {exact} identical executions out of {count} simulated, net USD {net}."),
        })
    assert set(stats) == READING_NAMES.keys()
    all_oracle = int(re.search(r"(\d+)/(\d+) rows matched both stamps", main_block)[2])
    net_oracle = float(re.search(r"oracle net (-?\d+\.\d+)", main_block)[1])
    best = stats["pfe-rise"]
    consecutive = re.search(r"NQ: consecutive next entry (\d+/\d+)", verification)[1]
    price_readings = [
        ("12:30 inclusive, 16:00 exclusive on signal close", r"Signal-clock gate (\d+/\d+)", "eligible entries"),
        ("Apply window to the fill timestamp", r"fill-clock gate (\d+/\d+)", "eligible entries"),
        ("Market entry fills at next bar's open", r"Entry open (\d+/\d+)", "entry prices"),
        ("Market entry fills at prior bar's close", r"prior close (\d+/\d+)", "entry prices"),
        ("Hold every oracle position until native session close", r"hold-to-close (\d+/\d+)", "conditional exits"),
    ]
    for name, pattern, units in price_readings:
        readings.append({"reading": name, "score": f"{re.search(pattern, main_block)[1]} {units}"})
    readings.append({
        "reading": "Native managed reversal at next open and native session exit at last close",
        "score": f"{best['exits']} conditional exits with PFE-rise",
    })
    for name in ("held-bars", "held-bars-and-exit-open", "include-reversal-fill-bar"):
        value = re.search(name + r": all comparable numeric and execution fields (\d+/\d+)", verification)[1]
        readings.append({"reading": f"MAE/MFE exposure: {name}", "score": f"{value} full comparable rows"})
    readings += [
        {"reading": "May guide and July correction table: lifetime cumulative P&L latch",
         "score": "0/2259 primary exits activate the default caps, selected from the documents"},
        {"reading": "Literal daily reset reading of July post's daily-cap wording",
         "score": "0/2259 primary exits activate the default caps, equivalent at these defaults"},
    ]

    result = {
        "base": "Strategy115",
        "classes": ["Strategy115Indep"],
        "verdict": "exact-candidate",
        "primary_oracle": LIST[0].name,
        "local": {
            "window": ("2023-01-04 12:28:00 through 2026-11-13 16:00:00 US Central "
                       "(local 1-minute data ends at 15:59 on the last day)"),
            "conditional_entry_exact": consecutive,
            "exit_model_exact": best["exits"],
            "free_running_identical_pct": round(100 * best["exact"] / all_oracle, 4),
            "recall": best["shared"] / all_oracle,
            "precision": best["shared"] / best["count"],
            "net_sim": best["net"],
            "net_oracle": net_oracle,
        },
        "box_runs": [
            {
                "class": "Strategy115Indep",
                "instrument": analyzer_instrument(directory),
                "bar_type": "Minute",
                "bar_value": 73,
                "from": START_SHORT if directory == LIST[1] else START_LONG,
                "to": END,
                "trading_hours": DEFAULT_HOURS,
                "params": {},
                "compare_with": str(directory),
            }
            for directory in LIST
        ],
        "unresolved": [
            "Native NinjaTrader 8.1.7.2 compile and full export SHA-256 comparison are pending.",
            "The local NQ data ends at 15:59. One price and excursion discrepancy occurs at the oracle's "
            "final 16:00 exit. The other 1082 measured NQ trade tuples and comparable fields are exact.",
            "Defaults make the caps nonbinding in all supplied runs. Binding caps, nondefault direction "
            "and time-window settings are not verified against alternate keyed runs.",
            "Only NQ, ES, YM and RTY fit instruments have local minute data. Other instruments are "
            "queued for native replay through the requested audit run matrix.",
            "An early unrelated archive excerpt printed a truncated fingerprint in the tool transcript. "
            "This invalidates compliance under the task's hard rule. The verdict records technical fidelity.",
        ],
        "readings_tried": readings,
    }
    assert len(result["box_runs"]) == 20
    RESULT.write_text(json.dumps(result, indent=2) + "\n")
    print(f"Wrote {RESULT.name}. {len(result['box_runs'])} native replay entries, {len(readings)} scored readings.")
    for run in result["box_runs"]:
        print(f"{Path(run['compare_with']).name}: {run['instrument']}, "
              f"{run['bar_value']} {run['bar_type']}, {run['from']} through {run['to']}")


if __name__ == "__main__":
    main()
