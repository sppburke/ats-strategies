"""Compare fixed excursion window conventions to the oracle's MAE and MFE."""
from itertools import product
import csv

from market import HERE, POINT_VALUE, PRIMARY, TICK, load_bars, load_trades, position_path, ticks

SIM = HERE / "best_simulated_trades.csv"
DOLLARS_PER_TICK = POINT_VALUE * TICK


def excursions(bars, e, x, trade, first, last):
    side, ep, xp = trade.side, trade.entry_price, trade.exit_price
    if e == x:
        values = (ep, xp)
    else:
        values = [ep, xp]
        for b in bars[e+1:x]:
            values.extend((b.low,b.high))
        if first == "full":
            values.extend((bars[e].low,bars[e].high))
        if first == "from fill":
            values.extend(position_path(bars[e],side,ep,xp,"near"))
        if last == "full":
            values.extend((bars[x].low,bars[x].high))
        if last == "open":
            values.append(bars[x].open)
    moves = [side*(p-ep) for p in values]
    return -min(moves)*DOLLARS_PER_TICK, max(moves)*DOLLARS_PER_TICK


def main():
    from datetime import datetime
    from market import Trade

    bars = load_bars()
    obs = load_trades(PRIMARY)
    idx = {b.time:i for i,b in enumerate(bars)}
    scores = {}
    for first,last in product(("omit","full","from fill"),("omit","full","open")):
        predicted = [excursions(bars,idx[t.entry],idx[t.exit],t,first,last) for t in obs]
        adverse = sum(a==t.mae for (a,b),t in zip(predicted,obs))
        favorable = sum(b==t.mfe for (a,b),t in zip(predicted,obs))
        joint = sum((a,b)==(t.mae,t.mfe) for (a,b),t in zip(predicted,obs))
        print(f"{first=} {last=} both={joint}/{len(obs)} MAE={adverse}/{len(obs)} MFE={favorable}/{len(obs)}")
        scores[first,last] = (joint,adverse+favorable,predicted)
    opts = max(scores,key=lambda option:scores[option][:2])
    print(f"Best convention: {opts}")
    for t,(a,b) in zip(obs,scores[opts][2]):
        if (a,b)!=(t.mae,t.mfe):
            print(f"row {t.n}: computed {(a,b)}, observed {(t.mae,t.mfe)}")
    reference = {t.execution_key:t for t in obs}
    both = with_index = 0
    with SIM.open(newline="") as f:
        for r in csv.DictReader(f):
            sim = Trade(int(r["n"]),int(r["side"]),int(r["quantity"]),ticks(r["entry_price"]),
                        ticks(r["exit_price"]),datetime.fromisoformat(r["entry"]),
                        datetime.fromisoformat(r["exit"]),r["entry_name"],r["exit_name"],float(r["pnl"]))
            t = reference.get(sim.execution_key)
            if t is None:
                continue
            a,b = excursions(bars,idx[sim.entry],idx[sim.exit],sim,*opts)
            both += (a,b)==(t.mae,t.mfe)
            with_index += (a,b)==(t.mae,t.mfe) and sim.n==t.n
    print(f"Free-running execution and excursions matched {both}/{len(obs)}, including trade ordinal {with_index}/{len(obs)}")
    print("Instrument, commission, points and mode are fixed or derived. Native serialization remains untested.")


if __name__ == "__main__":
    main()
