"""Compare execution readings independently of entry-signal choice."""
from audit import RUNS, load_market
from market import OFFSET, TICK, entry_origins, load_trades, session_ends, replay_exit


def main():
    for label, oracle, native in RUNS:
        bars = load_market(label)
        index = {b.time: i for i,b in enumerate(bars)}
        ends = session_ends(bars)
        for cohort, path in (("oracle", oracle), ("native candidate", native)):
            trades = load_trades(path)
            print(label, cohort, len(trades))
            for name, improve, bound in (
                ("strict limit", False, False),
                ("strict limit, improve to open", True, False),
                ("strict limit, clamp to OHLC range", False, True),
            ):
                misses = []
                for trade in trades:
                    entry = index[trade.entry]
                    if not entry_origins(bars,entry,trade,improve=improve,lifetime=1,clamp_to_bar=bound):
                        misses.append(trade.n)
                print(f"  {name}: {len(trades)-len(misses)}/{len(trades)}, mismatches {misses}")
            correct = 0
            for t in trades:
                expected = index[t.exit], t.exit_name, t.exit_price
                correct += replay_exit(bars,ends,index[t.entry],t.side,t.entry_price) == expected
            print(f"  fill-relative exits with bounded stop slippage: {correct}/{len(trades)}")
        trade = load_trades(oracle)[67 if label=="Sec90" else 38]
        e = index[trade.entry]
        bar = bars[e]
        quote = bars[e-1].close - trade.side*OFFSET[trade.side]
        print(f"  oracle row {trade.n}, {bar.time}, predecessor close {bars[e-1].close*TICK}, "
              f"limit {quote*TICK}, open {bar.open*TICK}, low {bar.low*TICK}, "
              f"high {bar.high*TICK}, export {trade.entry_price*TICK}")


if __name__ == "__main__":
    main()
