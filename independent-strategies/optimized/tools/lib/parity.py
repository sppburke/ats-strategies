"""Compare the trade lists of two ordinary runs: identical apart from nothing (same instrument, same fills).

A run counts only when its own record says it ran: status ok, the class the grid showed is the class asked for, and
the number of trades written equals the number the Analyzer's summary shows. (A run that failed before starting leaves
the previous run's trade file in its folder, so the file alone proves nothing.)"""
import csv
import json
import os
import sys

S = "/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad"


def meta(rid):
    p = f"{S}/results/{rid}/meta.json"
    return json.load(open(p)) if os.path.exists(p) else None


def valid(rid):
    """None when the run can be used, else the reason it cannot."""
    m = meta(rid)
    if m is None:
        return "no result"
    if m.get("status") != "ok":
        return f"status {m.get('status')}: {str(m.get('error'))[:90]}"
    cls = m.get("param_class") or []
    # A class without settings shows no setting editor to read its name from. Such a run is used only as one side of a
    # trade-list comparison, where a wrong class would show as a difference, never as a false match.
    bare = not cls and not m.get("params_required") and not m.get("params")
    if m.get("strategy_display") not in cls and not bare:
        return f"the grid showed {cls}, asked for {m.get('strategy_display')}"
    if m.get("trades_dumped") != m.get("summary_total_trades"):
        return f"trades written {m.get('trades_dumped')} != summary {m.get('summary_total_trades')}"
    if m.get("params_missing") or m.get("param_mismatch"):
        return f"settings not applied: {m.get('params_missing')} {m.get('param_mismatch')}"
    return None


def trades(rid):
    with open(f"{S}/results/{rid}/trades.csv", newline="", encoding="utf-8-sig") as fh:
        return [r[1:] for r in csv.reader(fh) if r]   # drop the running number


def compare(a, b, quiet=False):
    """(identical, trades of a, trades of b); identical is None when one of the runs cannot be used."""
    bad = [(r, valid(r)) for r in (a, b) if valid(r)]
    if bad:
        if not quiet:
            for r, why in bad:
                print(f"{r}: NOT USABLE ({why})")
        return None, None, None
    ma, mb = meta(a), meta(b)
    if ma.get("dump_files") == mb.get("dump_files"):
        if not quiet:
            print(f"{a} vs {b}: both records name the same trade files; NOT USABLE")
        return None, None, None
    for k in ("instrument", "bar_type", "bar_value", "from", "to", "fill_resolution"):
        if ma.get(k) != mb.get(k):
            if not quiet:
                print(f"{a} vs {b}: {k} differs ({ma.get(k)} / {mb.get(k)})")
            return None, None, None
    ta, tb = trades(a), trades(b)
    same = ta == tb
    first = next((i for i, (x, y) in enumerate(zip(ta, tb)) if x != y), None)
    if not quiet:
        print(f"{a} vs {b}: {len(ta)} / {len(tb)} trades, identical={same}" + ("" if same else f", first difference at trade {first}"))
        if not same and first is not None:
            print("   ", ta[first]); print("   ", tb[first])
    return same, len(ta), len(tb)


if __name__ == "__main__":
    compare(sys.argv[1], sys.argv[2])
