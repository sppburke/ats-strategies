"""Classes whose order size cannot be held at one contract (2026-11-30): their own sizing is part of the rule. One trade of q contracts counts as q trades of one
contract, in the grids' logs (normalize) and in the trade lists (read_trades). Nothing changes for any other class."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
TAGS = {"oStrategy106", "oStrategy106AEnh", "oStrategy106BEnh", "oStrategy85v3", "oStrategy94v3", "oStrategy732023to2024v3", "oStrategy103TheDog", "oStrategy105TheCat"}


def tag_of(run_id):
    p = str(run_id).split("_")
    return p[1] if len(p) > 1 else ""


def normalize_log(run_id):
    """opt/runs/<run_id>/iterations.csv with day records of one contract a trade; the log as written stays in iterations_raw.csv."""
    d = f"{S}/opt/runs/{run_id}"
    src, raw = f"{d}/iterations.csv", f"{d}/iterations_raw.csv"
    if not os.path.exists(src) or os.path.exists(raw):
        return False
    out = []
    with open(src, encoding="utf-8-sig", newline="") as fh:
        for line in fh:
            f = line.rstrip("\r\n").split("|")
            if len(f) >= 8 and f[7]:
                z = []
                for r in f[7].rstrip(";").split(";"):
                    day, ticks, qty, fills, n = r.split(",")
                    q, k = float(qty), float(n)
                    z.append(f"{day},{ticks},{qty},{float(fills) * (q / k if k else 1.0):.6g},{qty}")
                f[7] = ";".join(z)
            out.append("|".join(f))
    os.rename(src, raw)
    with open(src, "w", encoding="utf-8", newline="") as fh:
        fh.write("\r\n".join(out) + "\r\n")
    return True


def normalize(tag):
    import glob
    n = 0
    for p in glob.glob(f"{S}/opt/runs/ats[12]_{tag}_*"):
        if tag_of(os.path.basename(p)) == tag:
            n += bool(normalize_log(os.path.basename(p)))
    return n


def install():
    """sel.read_trades repeats a trade of q contracts q times, for these classes."""
    import sel
    if getattr(sel.read_trades, "_multi", False):
        return
    old = sel.read_trades

    def read_trades(run_id):
        p = f"{S}/results/{run_id}"
        if not os.path.exists(p + "/trades.csv") and os.path.exists(p + "/meta.json"):
            import json
            if json.load(open(p + "/meta.json")).get("status") == "no_trades":      # a run that ended properly without a trade has no list: an empty one
                open(p + "/trades.csv", "w").close()
        t = old(run_id)
        if tag_of(run_id) == "oStrategy85v3" and len(t):                    # a mini against ten micros: ten micros are one mini in money a tick (review b16; until 2026-12-01 05:28 they counted as ten minis)
            mic = t["instrument"].astype(str).str.startswith("M") & (t["qty"] % 10 == 0)
            t.loc[mic, "qty"] = (t.loc[mic, "qty"] // 10).astype(t["qty"].dtype)
        if tag_of(run_id) in TAGS and len(t) and (t["qty"] != 1).any():
            a = dict(t.attrs)
            t = t.loc[t.index.repeat(t["qty"].astype(int))].reset_index(drop=True)
            t["profit"] = t["profit"] / t["qty"]
            t["commission"] = t["commission"] / t["qty"]
            t["mae"] = t["mae"] / t["qty"]
            t["mfe"] = t["mfe"] / t["qty"]
            t["qty"] = 1
            t.attrs.update(a)
        return t
    read_trades._multi = True
    sel.read_trades = read_trades
