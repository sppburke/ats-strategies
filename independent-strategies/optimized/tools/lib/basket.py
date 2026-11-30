"""Runs of one class over several instruments as one Strategy Analyzer run over an instrument list (2026-11-30): one set-up instead of four.

    merge(specs)       specs that differ only in run id, instrument and first day become one spec over a list ("bk_" + the common part of
                       their ids); a group no list fits stays as it is
    python3 -B basket.py      take apart the finished list runs in results/ into the single runs they stand for (called by sync_results.sh)

A list run starts at the earliest first day of its members; in the parts, trades entered before the part's own first day are dropped
(MNQ before 2019-05-06, MES before 2021-12-01: these are the days the single runs of the same instruments start). The runner accepts a
list run only when the exported trades of the instruments add up to the Summary's count and profit."""
import csv
import fcntl
import io
import json
import os
import shutil
import sys

S = "/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad"
LISTS = {("NQ", "ES", "MNQ", "MES"): "ATS4", ("NQ", "ES"): "ATSMINI", ("MNQ", "MES"): "ATSMICRO", ("NQ", "MNQ"): "ATSNQ", ("ES", "MES"): "ATSES"}
ORDER = ("NQ", "ES", "MNQ", "MES")
OWN = ("run_id", "instrument", "from", "identity_of")
SWITCH = S + "/opt/BASKET_ON"


def on():
    return os.path.exists(SWITCH)


def root(s):
    return str(s["instrument"]).split()[0]


def day(x):
    m, d, y = str(x).split("/")
    return (int(y), int(m), int(d))


def merge(specs):
    groups, order = {}, []
    for s in specs:
        r = root(s)
        stem = s["run_id"][:-len(r) - 1] if s["run_id"].endswith("_" + r) else None
        if stem is None or s.get("backtest_type") == "Optimize" or s.get("license") or s.get("instrument_list") or s.get("tick_replay") or r not in ORDER:
            order.append(("one", s))
            continue
        key = (stem, json.dumps({k: v for k, v in s.items() if k not in OWN}, sort_keys=True, default=str))
        if key not in groups:
            groups[key] = []
            order.append(("group", key))
        groups[key].append(s)
    out = []
    for kind, x in order:
        if kind == "one":
            out.append(x)
            continue
        g = sorted(groups[x], key=lambda s: ORDER.index(root(s)))
        roots = tuple(root(s) for s in g)
        name = LISTS.get(roots)
        if name is None or len(set(roots)) != len(roots):
            out += g
            continue
        b = dict(g[0])
        b["run_id"] = "bk_" + x[0]
        if any(o["run_id"] == b["run_id"] for o in out):             # two groups with one stem (NQ and ES with different settings)
            b["run_id"] += "_" + name
        b["from"] = min((s["from"] for s in g), key=day)
        b["instrument_list"] = name
        b["basket"] = {root(s): {"id" if k == "run_id" else k: s[k] for k in OWN if k in s} for s in g}       # "id": the queue counts "run_id" texts
        b.pop("identity_of", None)
        out.append(b)
    return out


def split_one(d):
    meta = json.load(open(d + "/meta.json"))
    parts = meta["basket"]
    made = []
    for r, own in parts.items():
        rid = own["id"]
        dest = f"{S}/results/{rid}"
        if os.path.exists(dest + "/meta.json"):
            made.append(rid + " (there)")
            continue
        src = None
        n_dump = 0
        for i, n in (meta.get("instruments_in_dump") or {}).items():
            if i.split(" ")[0] == r:
                src = f"{d}/by_instrument/{i.replace(' ', '_')}.csv"
                n_dump = n
        tmp = dest + ".part"
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp)
        rows, dropped, profit = [], 0, 0.0
        if src:
            raw = open(src, "rb").read()
            y, m, dd = day(own["from"])
            first = f"{y:04d}-{m:02d}-{dd:02d} 00:00:00"
            rows = list(csv.reader(io.StringIO(raw.decode("utf-8", "replace"), newline="")))
            if len(rows) != n_dump:
                raise ValueError(f"{d}: {src} has {len(rows)} rows, the run says {n_dump}")
            keep = [x for x in rows if x[6] >= first]
            dropped = len(rows) - len(keep)
            if dropped:
                # number the rest as a run of their own
                text = []
                k0 = int(keep[0][0]) if keep else 0
                for line, x in zip(raw.decode("utf-8").split("\r\n"), rows):
                    if x[6] >= first:
                        head, rest = line.split(",", 1)
                        text.append(f"{int(head) - k0},{rest}")
                raw = ("\r\n".join(text) + ("\r\n" if text else "")).encode("utf-8")
                rows = keep
            profit = round(sum(float(x[10]) for x in rows), 2)
            if rows:
                open(tmp + "/trades.csv", "wb").write(raw)
        m = {k: v for k, v in meta.items() if k not in ("basket", "instrument_list", "instruments_in_dump", "dump_files")}
        m.update({k: v for k, v in own.items() if k != "id"})
        m["run_id"] = rid
        m["instrument_applied"] = f"{r} DEC26"
        m["from_applied"] = own["from"]
        m["trades_dumped"] = m["summary_total_trades"] = len(rows)
        m["dump_profit_sum"] = profit
        m["status"] = "ok" if rows else "no_trades"
        m["part_of"] = {"run": meta["run_id"], "list": meta["instrument_list"], "from": meta["from"], "trades_before_first_day": dropped}
        json.dump({"Total # of trades": [str(len(rows))], "Total net profit": [f"{profit:.2f}"], "part_of": meta["run_id"]}, open(tmp + "/summary.json", "w"), indent=1)
        json.dump(m, open(tmp + "/meta.json", "w"), indent=1, default=str)
        shutil.rmtree(dest, ignore_errors=True)
        os.replace(tmp, dest)
        made.append(rid)
    open(d + "/_split", "w").write("\n".join(made) + "\n")
    return made


def split_all():
    with open(S + "/a7/.splitlock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        for name in sorted(os.listdir(S + "/results")):
            d = f"{S}/results/{name}"
            if not name.startswith("bk_") or name.endswith((".part", ".partial")) or os.path.exists(d + "/_split") or not os.path.exists(d + "/meta.json"):
                continue
            try:
                m = json.load(open(d + "/meta.json"))
                if m.get("status") not in ("ok", "no_trades") or "basket" not in m:
                    continue
                if m.get("status") == "ok" and sum((m.get("instruments_in_dump") or {}).values()) != m.get("summary_total_trades"):
                    print(f"{name}: the instruments' trades do not add up to the Summary's; left alone")
                    continue
                print(f"{name}: " + " ".join(split_one(d)))
            except Exception as e:
                print(f"{name}: NOT split: {type(e).__name__}: {e}")


if __name__ == "__main__":
    split_all()
