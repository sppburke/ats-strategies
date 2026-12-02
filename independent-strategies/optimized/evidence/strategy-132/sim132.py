"""Strategy 132 on reduced Market Replay days (AtsReplayReduce): one line a minute with the quotes at the first trade at or after the minute.

The rule (Strategy132Indep): at the close of every bar (bars of P minutes aligned to the session's start, 17:00 Central), inside the window, more contracts at the best ask than at the best bid: long; more at the bid: short; equal: nothing.
A bar closes with the first trade at or after its end. `when`: "trade" = the sizes just before that trade, the order meets the quotes `lag` later (as in real time); "second" = the sizes at the first whole second at or after it (as Playback hands
a strategy the bar) and the quotes 0.1 s later. Outside the window the position is closed at the first bar that closes there; at the session's end (last minute, 15:59 to 16:00) it is closed at the last quotes of the day's lines.
Fills: buy at the ask, sell at the bid, plus `adverse` ticks, and a fee a contract and side."""
import csv, glob, os, re
import numpy as np, pandas as pd
H = os.path.dirname(os.path.abspath(__file__))
SNAP = ["trade", "t0.05", "t0.1", "t0.25", "t0.5", "t1", "t5", "s0", "s0.1", "s1", "s5"]
TICK = {"NQ": 5.0, "MNQ": 0.5, "ES": 12.5, "MES": 1.25}
FEE = {"NQ": 2.5, "ES": 2.5, "MNQ": 0.85, "MES": 0.85}


def load(root, folder=None):
    """DataFrame of the minutes (index = minute, Central), sorted, duplicates removed (several files hold the same minutes)."""
    d = {}
    for p in sorted(glob.glob(f"{folder or H + '/red'}/{root}_*.csv")):
        for r in csv.reader(open(p), delimiter=";"):
            d[int(r[0])] = [int(x) for x in r[1:]]
    cols = ["lag", "px", "vol", "o", "h", "l", "c", "v"] + [f"{s}_{k}" for s in SNAP for k in ("b", "bs", "a", "as")]
    x = pd.DataFrame.from_dict(d, orient="index", columns=cols).sort_index()
    x.index = pd.to_datetime(x.index.astype(str), format="%Y%m%d%H%M")
    ok = (x["trade_b"] > -2 ** 30) & (x["trade_a"] > -2 ** 30) & (x["s5_b"] > -2 ** 30)
    return x[ok]


def arrays(x):
    t = x.index.values.astype("datetime64[m]").astype(np.int64)
    ses = (t + 7 * 60) // 1440                       # session day number (17:00 Central starts it)
    mos = (t + 7 * 60) % 1440                        # minutes since 17:00
    hm = t % 1440
    return dict(t=t, ses=ses, mos=mos, hm=hm, **{c: x[c].values for c in x.columns})


def run(A, root, P=5, start=585, end=705, direction=0, mindiff=1, when="trade", fill="t0.1", adverse=1, flatten=True, allsession=False, trades=False):
    """Daily results in dollars (Series by session day number) of one contract. start/end: minutes of the day; a bar counts inside when start <= its end stamp < end (as ToTime(Time[0])). direction: 0 both, 1 long, -1 short."""
    if when == "second":
        fill = "s0.1"
    sig = "trade" if when == "trade" else "s0"
    ses, mos, hm = A["ses"], A["mos"], A["hm"]
    n = len(ses)
    # the first line at or after every bar end: bar number of the line = (mos // P); the bar that ended is the one before; its end stamp = (mos // P) * P minutes after 17:00
    bar = mos // P
    first = np.r_[True, (ses[1:] != ses[:-1]) | (bar[1:] != bar[:-1])]
    ix = np.flatnonzero(first & (bar > 0))           # a session's first line closes nothing (the last bar of the session before closed at its end)
    stamp = (bar[ix] * P + 17 * 60) % 1440          # end stamp of the bar that closes, minutes of the day
    ask, bid = A[sig + "_as"][ix], A[sig + "_bs"][ix]
    want = np.where(ask - bid >= mindiff, 1, np.where(bid - ask >= mindiff, -1, 0))
    inside = np.ones(len(ix), bool) if allsession else ((stamp >= start) & (stamp < end) if start <= end else (stamp >= start) | (stamp < end))
    fa, fb = A[fill + "_a"][ix], A[fill + "_b"][ix]
    tv, fee = TICK[root], FEE[root]
    pnl = {}
    pos, ep = 0, 0
    day = None
    out = []
    last_line = {}
    ls = np.flatnonzero(np.r_[ses[1:] != ses[:-1], True])
    for k in ls:
        last_line[int(ses[k])] = k
    cnt = 0
    def trade(d, q, price):                          # q contracts signed at a price in ticks (adverse included by the caller)
        nonlocal cnt
        cnt += abs(q)
        pnl[d] = pnl.get(d, 0.0) - q * price * tv - abs(q) * fee
    for j in range(len(ix)):
        d = int(ses[ix[j]])
        if day is not None and d != day:
            if pos:
                k = last_line[day]
                p = A["c"][k]
                trade(day, -pos, p - pos * adverse)  # sold a tick below / bought a tick above the last trade
                if trades: out.append((day, pos, ep, p - pos * adverse))
                pos = 0
        day = d
        pnl.setdefault(d, 0.0)
        if inside[j]:
            w = want[j]
            if direction and w != direction:
                w = 0
            if w and w != pos:
                price = fa[j] + adverse if w > 0 else fb[j] - adverse
                q = w - pos
                if trades and pos: out.append((d, pos, ep, price))
                trade(d, q, price)
                pos, ep = w, price
        elif pos and flatten:
            price = fb[j] - adverse if pos > 0 else fa[j] + adverse
            if trades: out.append((d, pos, ep, price))
            trade(d, -pos, price)
            pos = 0
    if pos:
        k = last_line[day]; p = A["c"][k]
        trade(day, -pos, p - pos * adverse)
        if trades: out.append((day, pos, ep, p - pos * adverse))
    s = pd.Series(pnl).sort_index()
    return (s, cnt, out) if trades else (s, cnt)


if __name__ == "__main__":
    x = load("NQ"); A = arrays(x)
    print(len(x), "minutes", x.index[0], x.index[-1])
    for kw in (dict(), dict(when="second"), dict(adverse=0), dict(allsession=True), dict(P=1), dict(P=1, allsession=True, adverse=0)):
        s, c = run(A, "NQ", **kw)
        print(kw, "days", len(s), "contracts", c, "net", round(s.sum()), "by day", [round(v) for v in s.values])
