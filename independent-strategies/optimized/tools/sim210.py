"""A rough off-box replay of the 210A / 210B flow rule on bars of any minute period, built from the local one-minute
bars. It is a pre-check used to lay out a second grid, not a result: fills are simplified (market orders at the next
one-minute open, stop before target inside one minute, session-close exit at the last minute's close), the class's
"target blocks entry" rule and daily loss limit are left out, and costs are one flat figure per round trip.

python3 sim210.py            the table for the settings of 210A's first-grid choice on each bar period
"""
import sys

import numpy as np
import pandas as pd

S = "/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad"
TICK = {"NQ": 0.25, "ES": 0.25}
POINT = {"NQ": 20.0, "ES": 50.0}
COST = {"NQ": 15.0, "ES": 18.75}          # flat dollars per round trip: a placeholder, not the delivery's cost model
_M1 = {}


def m1(inst):
    if inst not in _M1:
        d = pd.read_parquet(f"{S}/opt/bars/{inst}_m1.parquet")
        d = d[d["day"] <= pd.Timestamp("2026-11-13")].reset_index(drop=True)
        start = d["time"] - pd.Timedelta(minutes=1)
        d["since"] = ((start.dt.hour * 60 + start.dt.minute) - 17 * 60) % 1440
        _M1[inst] = d
    return _M1[inst]


def kbars(inst, k):
    d = m1(inst)
    key = d["day"].astype("int64") // 10**6 * 2000 + d["since"] // k
    g = d.groupby(key.values, sort=False)
    b = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(), "close": g["close"].last(),
                      "time": g["time"].last(), "day": g["day"].last(), "last1": g["close"].size().cumsum() - 1}).reset_index(drop=True)
    b["last_of_session"] = b["day"] != b["day"].shift(-1)
    return b


def atr(b, n):
    h, l, c = b["high"].values, b["low"].values, b["close"].values
    tr = np.empty(len(b))
    tr[0] = h[0] - l[0]
    tr[1:] = np.maximum(h[1:] - l[1:], np.maximum(np.abs(h[1:] - c[:-1]), np.abs(l[1:] - c[:-1])))
    out = np.empty(len(b))
    out[0] = tr[0]
    for i in range(1, len(b)):
        m = min(i + 1, n)
        out[i] = ((m - 1) * out[i - 1] + tr[i]) / m
    return out


def run(inst, k, stop_mult=1.5, target_mult=6.0, max_trades=2, start=93500, end=155500, atr_period=14, window=8,
        min_flow=0.55, max_flow=1.5):
    d = m1(inst)
    o1, h1, l1, c1 = d["open"].values, d["high"].values, d["low"].values, d["close"].values
    day1 = d["day"].values
    b = kbars(inst, k)
    c = b["close"].values
    a = atr(b, atr_period)
    disp = np.zeros(len(b))
    disp[window:] = c[window:] - c[:-window]
    ad = np.abs(np.diff(c, prepend=c[0]))
    path = pd.Series(ad).rolling(window).sum().values
    with np.errstate(divide="ignore", invalid="ignore"):
        flow = path / (window * a)
    t = b["time"]
    hms = (t.dt.hour * 10000 + t.dt.minute * 100 + t.dt.second).values
    date = t.dt.normalize().values
    last1 = b["last1"].values
    los = b["last_of_session"].values
    elig = (disp != 0) & ~los & (hms >= start) & (hms <= end) & (a > 0) & (flow >= min_flow) & (flow <= max_flow)
    elig[:max(window, 40)] = False
    idx = np.flatnonzero(elig)
    # last one-minute index of each trading day
    send = pd.Series(np.arange(len(d))).groupby(day1).transform("max").values
    tick, pv = TICK[inst], POINT[inst]
    trades = []
    count, cur_date = 0, None
    p = 0
    i_min = 0
    while p < len(idx):
        i = idx[p]
        if i < i_min:
            p = np.searchsorted(idx, i_min)
            continue
        if date[i] != cur_date:
            cur_date, count = date[i], 0
        if count >= max_trades:
            p += 1
            continue
        count += 1
        side = 1 if disp[i] > 0 else -1
        e1 = last1[i] + 1
        if e1 >= len(d) or day1[e1] != day1[last1[i]]:
            p += 1
            continue
        entry = o1[e1]
        st = max(1.0, round(max(1.0, stop_mult * a[i]) / tick))
        tg = max(1.0, round(target_mult * a[i] / tick))
        stop, target = entry - side * st * tick, entry + side * tg * tick
        s_end = send[e1]
        hh, ll = h1[e1:s_end + 1], l1[e1:s_end + 1]
        if side > 0:
            js = np.flatnonzero(ll <= stop)
            jt = np.flatnonzero(hh >= target)
        else:
            js = np.flatnonzero(hh >= stop)
            jt = np.flatnonzero(ll <= target)
        js = e1 + js[0] if len(js) else 10**12
        jt = e1 + jt[0] if len(jt) else 10**12
        # flow break: the first later bar whose displacement is against the position
        m = i + 1
        jf = 10**12
        while m < len(b) and last1[m] < s_end:
            if disp[m] * side < 0:
                jf = last1[m] + 1
                break
            m += 1
        j = min(js, jt, jf, s_end)
        if jf <= min(js, jt) and jf <= s_end:
            x, how, j = o1[jf], "flow", jf
        elif js <= jt and js <= s_end:
            x, how, j = (min(stop, o1[js]) if side > 0 else max(stop, o1[js])), "stop", js
        elif jt <= s_end:
            x, how, j = target, "target", jt
        else:
            x, how, j = c1[s_end], "close", s_end
        trades.append((d["time"].values[e1], d["time"].values[j], side, entry, x, side * (x - entry) * pv, how))
        i_min = max(i + 1, int(np.searchsorted(last1, j)))
        p += 1
    return pd.DataFrame(trades, columns=["t_in", "t_out", "side", "entry", "exit", "profit", "how"])


def stats(inst, tr):
    if not len(tr):
        return {"trades": 0}
    net = tr["profit"] - COST[inst]
    days = pd.bdate_range("2019-01-02", "2026-11-13")
    daily = net.groupby(pd.to_datetime(tr["t_out"]).dt.normalize()).sum().reindex(days, fill_value=0.0)
    rec = daily[daily.index >= "2024-01-01"]
    sh = lambda v: float(v.mean() / v.std() * np.sqrt(252)) if v.std() > 0 else 0.0
    hold = (pd.to_datetime(tr["t_out"]) - pd.to_datetime(tr["t_in"])).dt.total_seconds() / 60
    return {"trades": len(tr), "gross/trade $": float(tr["profit"].mean()), "gross total": float(tr["profit"].sum()),
            "net/day $": float(daily.mean()), "sharpe": sh(daily), "sharpe 2024-": sh(rec), "net/day 2024- $": float(rec.mean()),
            "median hold min": float(hold.median()), "exits": tr["how"].value_counts().to_dict()}


if __name__ == "__main__":
    ks = [int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else [1, 2, 3, 5, 10, 15, 30, 60]
    for inst in ("NQ", "ES"):
        for k in ks:
            s = stats(inst, run(inst, k))
            print(inst, f"{k:>3}m", {a: (round(v, 2) if isinstance(v, float) else v) for a, v in s.items()}, flush=True)
