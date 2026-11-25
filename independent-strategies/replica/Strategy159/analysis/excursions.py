"""Score fixed bar-excursion conventions for the selected rule's exact fills."""
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from replay import KEY, MARKET_NAMES, POINT_VALUE, parse_bars

HERE = Path(__file__).resolve().parent
FINAL_PREFIX = "BO "
INSTRUMENT = "NQ DEC26"
SCOPES = ("before exit bar", "including exit bar", "protective exit includes exit bar",
          "entry close then before exit bar", "close prices before exit bar")


def cash_range(bar_list, entry, exit_, side, qty, prices):
    if prices == "highlow":
        highest = max([entry, exit_] + [b[2] for b in bar_list])
        lowest = min([entry, exit_] + [b[3] for b in bar_list])
    else:
        highest = max([entry, exit_] + [b[4] for b in bar_list])
        lowest = min([entry, exit_] + [b[4] for b in bar_list])
    mae, mfe = ((entry - lowest, highest - entry) if side == 1
                else (highest - entry, entry - lowest))
    return mae * qty * POINT_VALUE, mfe * qty * POINT_VALUE


if __name__ == "__main__":
    data = json.loads((HERE / "replay_details.json").read_text())
    sim = next(result["simulated"] for name, result in data.items() if name.startswith(FINAL_PREFIX))
    bars = parse_bars()
    index = {str(bar[0]): j for j, bar in enumerate(bars)}
    with (KEY / "trades.csv").open() as source:
        original = list(csv.reader(source))
    assert len(sim) == len(original)
    counts = {scope: Counter() for scope in SCOPES}
    rest = 0
    export = []
    for row, matched in zip(original, sim):
        s, x = index[matched["e"]], index[matched["x"]]
        side, qty = matched["side"], matched["qty"]
        entry, exit_ = matched["ep"], matched["xp"]
        want = float(row[12]), float(row[13])
        market = matched["xs"] in MARKET_NAMES.values()
        known = (int(row[0]) == rest and row[2] == ("Long" if side == 1 else "Short")
                 and int(row[3]) == qty and float(row[4]) == entry and float(row[5]) == exit_
                 and row[6][:-4] == matched["e"] and row[7][:-4] == matched["x"]
                 and row[8] == matched["es"] and row[9] == matched["xs"]
                 and float(row[10]) == matched["pnl"] and float(row[11]) == 0
                 and float(row[14]) == side * (exit_ - entry) and row[15] == "Backtest")
        assert known, row[0]
        rest += 1
        first = bars[s]
        entry_close = (first[0], first[1], first[4], first[4], first[4])
        readings = (bars[s:x], bars[s:x + 1], bars[s:x + (not market)],
                    [entry_close] + bars[s + 1:x], bars[s:x])
        for scope, candidates in zip(SCOPES, readings):
            prices = "close" if scope.startswith("close") else "highlow"
            mae, mfe = cash_range(candidates, entry, exit_, side, qty, prices)
            c = counts[scope]
            c["MAE"] += mae == want[0]
            c["MFE"] += mfe == want[1]
            c["both"] += (mae, mfe) == want
            c["market both"] += market and (mae, mfe) == want
            c["protective both"] += not market and (mae, mfe) == want
            if scope == SCOPES[0]:
                if (mae, mfe) != want:
                    print(f"Trade {row[0]:>2} {matched['es']:10s} {matched['xs']:<14s}"
                          f" before-exit MAE/MFE {(mae, mfe)}, export {want}")
                label = "Long" if side == 1 else "Short"
                points = side * (exit_ - entry)
                export.append(f'{rest - 1},"{INSTRUMENT}",{label},{qty},{entry:.15g},{exit_:.15g},'
                              f'{matched["e"]}.000,{matched["x"]}.000,"{matched["es"]}",'
                              f'"{matched["xs"]}",{matched["pnl"]:.15g},0,{mae:.15g},{mfe:.15g},'
                              f'{points:.15g},"Backtest"\r\n')
    print(f"Selected free replay matches {rest} rows on the executable fields and derived "
          "index, P&L, commission, points and Backtest mode.")
    print("Instrument is the reported canonical NQ DEC26 series.")
    for scope in SCOPES:
        c = counts[scope]
        print(f"{scope}: MAE {c['MAE']}/{rest}, MFE {c['MFE']}/{rest}, both {c['both']}/{rest}; "
              f"market {c['market both']}/75, protective {c['protective both']}/3")
    emitted = "".join(export).encode("ascii")
    observed_bytes = (KEY / "trades.csv").read_bytes()
    (HERE / "secondary_replay.csv").write_bytes(emitted)
    print("Secondary simulation SHA-256:", hashlib.sha256(emitted).hexdigest())
    print("Secondary oracle SHA-256:    ", hashlib.sha256(observed_bytes).hexdigest())
    print("Byte equality:", emitted == observed_bytes)
