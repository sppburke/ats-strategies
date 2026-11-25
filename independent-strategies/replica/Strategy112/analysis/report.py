"""Package the measured results and the two Analyzer replay recipes."""
import csv
from hashlib import sha256
import json
import re

from market import HERE, PRIMARY, SECONDARY, load_trades
from verify import ui_settings

OUTPUT = HERE.parent / "RESULT.json"
EXECUTION = HERE / "execution.txt"
ES = HERE / "entry_scores.json"
EXCURSIONS = HERE / "excursions.txt"
COORDINATES = HERE / "coordinates.txt"
CONDITIONAL = HERE / "best_conditional.csv"
NATIVE_CLASS = "Strategy112Indep"


def report():
    scored = json.loads(ES.read_text())
    winner = scored["best"]
    all_trades = load_trades(PRIMARY)
    n = len(all_trades)
    exec_log = EXECUTION.read_text()
    excursions = EXCURSIONS.read_text()
    full = re.search(r"execution and excursions matched (\d+/\d+), including trade ordinal (\d+/\d+)",excursions)
    assert full
    n_full = int(full[1].split("/")[0])
    assert n_full <= winner["identical"]
    exit_exact = re.search(r"^fill, near path, clamp, no max hold: (\d+/\d+)", exec_log,re.M)[1]
    with CONDITIONAL.open(newline="") as fobj:
        check = list(csv.DictReader(fobj))
    assert sum(r["exact"]=="True" for r in check[1:]) == winner["conditional_exact"]
    print("Conditional misses by type, excluding first trade",
          {"no fill by expected bar": sum(not r["predicted_fill_bar"] for r in check[1:]),
           "different first fill": sum(bool(r["predicted_fill_bar"]) and r["exact"]=="False" for r in check[1:])})
    readings = []
    for row in scored["rows"]:
        readings.append({"reading":row["reading"],
                         "score":f'{row["conditional_exact"]}/{n-1} conditional, '
                         f'{row["source_coverage"]}/{n} qualifying source bars, '
                         f'{row["shared"]}/{n} shared fills, {row["identical"]}/{n} exact executions, '
                         f'{row["trades"]} simulated trades, USD {row["net"]:+.0f}'})
    for line in exec_log.splitlines():
        if line.startswith(("touch=", "signal open base", "fill,", "submission close,")):
            if line.startswith("touch="):
                reading,score = line.split(" next_only=",1)
                only, remainder = score.split(" ",1)
                reading += f" next_only={only}"
                score = remainder
            else:
                reading,score = line.split(": ",1)
            readings.append({"reading":reading,"score":score})
    for line in COORDINATES.read_text().splitlines():
        if re.search(r": \d+/72$",line):
            reading,score = line.split(": ",1)
        elif " pass/rise/both " in line:
            reading,score = line.split(" pass/rise/both ",1)
            score = "gate/rising/both at recovered bars: " + score.replace(" ","/") + " of 72 each"
        elif " raw/smooth " in line:
            reading,score = line.split(" raw/smooth ",1)
            score = "raw/smoothed at recovered bars: " + score.replace(" ","/") + " of 72 each"
        else:
            continue
        readings.append({"reading":reading,"score":score})
    for line in excursions.splitlines():
        if line.startswith("first="):
            reading,score = line.split(" both=",1)
            readings.append({"reading":"excursion windows "+reading,"score":"both="+score})
    box = []
    for run in (PRIMARY,SECONDARY):
        _,ui = ui_settings(run)
        box.append({"class":NATIVE_CLASS,"instrument":ui["textBox"],"bar_type":ui["PART_editor"],
                    "bar_value":int(ui["Value"]),"from":ui["From"],"to":ui["To"],"trading_hours":ui["TradingHoursInstance"],
                    "params":{},"compare_with":str(run)})
        print(f"{run.name} oracle SHA-256 {sha256((run/'trades.csv').read_bytes()).hexdigest()}")
    result = {
        "base":"Strategy112",
        "classes":[NATIVE_CLASS],
        "verdict":"partial",
        "primary_oracle":str(PRIMARY),
        "local":{
            "window":"NQ DEC26 Second 90, Analyzer 08/13/2026 to 11/13/2026, US Central, 61,479 dumped bars",
            "conditional_entry_exact":f'{winner["conditional_exact"]}/{n-1}',
            "exit_model_exact":exit_exact,
            "free_running_identical_pct":round(100*n_full/n,6),
            "recall":winner["shared"]/n,
            "precision":winner["shared"]/winner["trades"],
            "net_sim":winner["net"],
            "net_oracle":sum(t.pnl for t in all_trades),
            "oracle_trades":n,
            "simulated_trades":winner["trades"],
            "fully_matched_trades_excluding_ordinal":full[1],
            "fully_matched_trades_including_ordinal":full[2],
            "best_conditional_alternative":f'{scored["conditional_best"]["conditional_exact"]}/{n-1}',
        },
        "box_runs":box,
        "unresolved":[
            "The proprietary magnitude and direction normalization, component weights, smoothing, and positive-energy predicate are unspecified. The best full-window reading predicts 32/71 next entries and recovers 39 of 72 primary trades.",
            "The primary fills all have a preceding-bar limit-price explanation, but the source trade list cannot reveal the lifetime of unfilled orders or distinguish every persisted-order case.",
            "Both oracles end at their only session-close exit. The historical latch reproduces the primary cutoff timestamp with a different final entry. The original state mechanism and live behavior are unknown.",
            "The panel's MaxHoldMinutes=240 is not an unconditional timeout: three trades exceed it in each oracle. The selected reading leaves the duration exit inactive. Adaptive, rotation, error correction and MFE-breakeven rules are unspecified at their disabled defaults.",
            "Native NinjaTrader 8.1.7.2 compilation, order lifecycle, and byte-level export equality remain unverified. The secondary run has census only and a native replay recipe.",
        ],
        "readings_tried":readings,
    }
    with OUTPUT.open("w") as fobj:
        json.dump(result,fobj,indent=2,ensure_ascii=False)
        fobj.write("\n")
    print(f"Wrote RESULT.json with {len(readings)} scored readings and {len(box)} native recipes")


if __name__ == "__main__":
    report()
