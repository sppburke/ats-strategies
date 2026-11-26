"""Check base identities, entry fill prices, and exits independently of signal hypotheses."""
from collections import Counter
import hashlib
from data import load, RECORDS
from market import CLOSE
from replay import entry_fill, full_key, trade_from_entry

def main():
    runs = load()
    for frame in RECORDS:
        home = runs[frame, "base"]
        original = runs[frame, "recorded"]
        raw = (home.path / "trades.csv").read_bytes()
        assert raw == (original.path / "trades.csv").read_bytes()
        assert home.panel == original.panel
        print(frame, "base export matches recorded bytes; SHA-256", hashlib.sha256(raw).hexdigest())
        print(frame, len(home.history.bars), "bars")
    total_exits = Counter()
    for (frame, variant), run in runs.items():
        if run.status == "error":
            print(run.name, "refused")
            continue
        at = run.history.at
        expected_panel = runs[frame,"base"].panel
        changed = {k:v for k,v in run.panel.items() if v != expected_panel[k]}
        assert run.analyzer == runs[frame,"base"].analyzer, (frame, variant)
        miss = Counter()
        examples = {}
        for t in run.trades:
            i = at[t.entry]
            if entry_fill(run, i-1, t.side) != t.entry_price:
                miss["entry_price"] += 1
                examples.setdefault("entry_price", (t.n, t.entry_price, entry_fill(run,i-1,t.side)))
            for mode in ("open", "level"):
                reference = trade_from_entry(run, i, t.side, t.entry_price, t.n, stop_gap=mode)
                total_exits[mode, "rows"] += 1
                total_exits[mode, "exact execution"] += bool(reference and reference[1].execution_key == t.execution_key)
                total_exits[mode, "exact with excursions"] += bool(reference and full_key(reference[1]) == full_key(t))
            result = trade_from_entry(run, i, t.side, t.entry_price, t.n)
            predicted = result[1] if result else None
            if not predicted or predicted.execution_key != t.execution_key:
                miss["execution"] += 1
                examples.setdefault("execution", (t.n, t.exit_key, predicted.exit_key if predicted else None))
            elif full_key(predicted) != full_key(t):
                miss["excursion"] += 1
                examples.setdefault("excursion", (t.n, (t.mae,t.mfe), (predicted.mae,predicted.mfe)))
        closes = [t for t in run.trades if t.exit_name == CLOSE]
        assert closes == run.trades[-1:], run.name
        print(run.name, len(run.trades), dict(Counter(t.side for t in run.trades)),
              "first", at[run.trades[0].entry]-1, "last", closes[0].exit,
              "settings", changed, "miss", dict(miss), examples)

    for mode in ("open", "level"):
        print("given-entry bracket gap reading", mode, {k:v for (m,k),v in total_exits.items() if m==mode})

if __name__ == "__main__":
    main()
