"""Strategy 132 on Market Replay days: the search of DESIGN.md.   python3 -B study132_design.py [folder of the reduced days]   -> result_132_design.json, sets_132_design.csv.gz"""
import json, os, sys
import numpy as np, pandas as pd
from numba import njit
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import sim132 as Z
BARS = [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 30]
STARTS = [510, 525, 585, 645]; ENDS = [645, 705, 765, 900]; DIFFS = [1, 2, 3, 5, 8]; DIRS = [0, 1, -1]


@njit(cache=True)
def loop(stamp, d, want0, diff, fa, fb, close_at, start, end, on, direction, mind, adverse, nd, tv, fee):
    """want0: sign of (ask - bid); diff: |ask - bid|; d: day number 0..nd-1 of each bar close; close_at[d]: last price of the session in ticks. Returns daily dollars, sides, trades."""
    pnl = np.zeros(nd); n = 0; trades = 0; pos = 0; day = -1
    for j in range(len(stamp)):
        if d[j] != day:
            if pos != 0:
                p = close_at[day] - pos * adverse
                pnl[day] += pos * p * tv - fee; n += 1; pos = 0
            day = d[j]
        inside = (not on) or (stamp[j] >= start and stamp[j] < end)
        if inside:
            w = want0[j] if diff[j] >= mind else 0
            if direction != 0 and w != direction:
                w = 0
            if w != 0 and w != pos:
                price = fa[j] + adverse if w > 0 else fb[j] - adverse
                q = w - pos
                pnl[day] += -q * price * tv - abs(q) * fee; n += abs(q); trades += 1; pos = w
        elif pos != 0:
            price = fb[j] - adverse if pos > 0 else fa[j] + adverse
            pnl[day] += pos * price * tv - fee; n += 1; pos = 0
    if pos != 0:
        p = close_at[day] - pos * adverse
        pnl[day] += pos * p * tv - fee; n += 1
    return pnl, n, trades


class Market:
    def __init__(self, root, folder, sessions=None):
        self.root = root; x = Z.load(root, folder); self.A = A = Z.arrays(x)
        ses = A["ses"]; self.days = np.unique(ses) if sessions is None else np.asarray(sessions)
        self.ix = {}; self.x = x
        self.idx = {int(v): k for k, v in enumerate(self.days)}
        self.close = np.zeros(len(self.days), np.int64)
        last = np.flatnonzero(np.r_[ses[1:] != ses[:-1], True])
        for k in last:
            if int(ses[k]) in self.idx:
                self.close[self.idx[int(ses[k])]] = A["c"][k]

    def bars(self, P, when, fill):
        key = (P, when, fill)
        if key not in self.ix:
            A = self.A; ses, mos = A["ses"], A["mos"]; bar = mos // P
            first = np.r_[True, (ses[1:] != ses[:-1]) | (bar[1:] != bar[:-1])]
            keep = np.array([int(s) in self.idx for s in ses])
            ix = np.flatnonzero(first & (bar > 0) & keep)
            stamp = (bar[ix] * P + 17 * 60) % 1440
            sig = "trade" if when == "trade" else "s0"; f = fill if when == "trade" else "s0.1"
            a, b = A[sig + "_as"][ix].astype(np.int64), A[sig + "_bs"][ix].astype(np.int64)
            self.ix[key] = (stamp.astype(np.int64), np.array([self.idx[int(s)] for s in ses[ix]], np.int64), np.sign(a - b).astype(np.int64), np.abs(a - b), A[f + "_a"][ix].astype(np.int64), A[f + "_b"][ix].astype(np.int64))
        return self.ix[key]

    def run(self, P, start, end, on, direction, mind, when="trade", fill="t0.1", adverse=1, feex=1.0, extra=0.0):
        st, d, w, df, fa, fb = self.bars(P, when, fill)
        if extra:
            h = (fa - fb) * extra / 2.0
            fa2, fb2 = fa + h, fb - h
        else:
            fa2, fb2 = fa.astype(np.float64), fb.astype(np.float64)
        return loop(st, d, w, df, fa2, fb2, self.close.astype(np.float64), start, end, on, direction, mind, float(adverse), len(self.days), Z.TICK[self.root], Z.FEE[self.root] * feex)


def sharpe(x):
    s = x.std()
    return float(x.mean() / s * np.sqrt(252)) if s > 0 else 0.0


def sets():
    out = []
    for P in BARS:
        for m in DIFFS:
            for dr in DIRS:
                for s in STARTS:
                    for e in ENDS:
                        if e > s:
                            out.append((P, s, e, 1, dr, m))
                out.append((P, 0, 0, 0, dr, m))
    return out


def main(folder):
    M = {r: Market(r, folder) for r in ("NQ", "ES")}
    lines = {r: dict(zip(*np.unique(M[r].A["ses"], return_counts=True))) for r in M}
    common = sorted(d for d in set(M["NQ"].days) & set(M["ES"].days) if min(lines["NQ"][d], lines["ES"][d]) >= 700)      # a session of which less than half is recorded is left out
    common = [d for d in common if d >= np.datetime64('2026-09-03').astype(np.asarray(common).dtype)]   # DESIGN.md: trading days from 2026-09-03 on (2026-12-01 21:35: the first run took 09-02 too)
    M = {r: Market(r, folder, common) for r in ("NQ", "ES")}
    n = len(common); half = 31                       # DESIGN.md: G = the smaller of the halves 'first 31 sessions, the rest'
    S = sets(); ref = S.index((5, 585, 705, 1, 0, 1))
    R = {r: np.zeros((len(S), n)) for r in M}; T = {r: np.zeros(len(S), int) for r in M}; N = {r: np.zeros(len(S), int) for r in M}
    for k, s in enumerate(S):
        for r in M:
            R[r][k], N[r][k], T[r][k] = M[r].run(*s)
    sh = lambda a, b: np.array([np.mean([sharpe(R[r][k][a:b]) for r in M]) for k in range(len(S))])
    F, F1, F2 = sh(0, n), sh(0, half), sh(half, n); G = np.minimum(F1, F2)
    index = {s: k for k, s in enumerate(S)}
    def neigh(s):
        P, a, b, on, dr, m = s; out = [index[s]]
        def add(t):
            if t in index: out.append(index[t])
        i = BARS.index(P)
        for j in (i - 1, i + 1):
            if 0 <= j < len(BARS): add((BARS[j], a, b, on, dr, m))
        i = DIFFS.index(m)
        for j in (i - 1, i + 1):
            if 0 <= j < len(DIFFS): add((P, a, b, on, dr, DIFFS[j]))
        if on:
            i = STARTS.index(a)
            for j in (i - 1, i + 1):
                if 0 <= j < len(STARTS): add((P, STARTS[j], b, on, dr, m))
            i = ENDS.index(b)
            for j in (i - 1, i + 1):
                if 0 <= j < len(ENDS): add((P, a, ENDS[j], on, dr, m))
        return out
    NB = [neigh(s) for s in S]
    nG, nF, nF1 = np.array([G[x].mean() for x in NB]), np.array([F[x].mean() for x in NB]), np.array([F1[x].mean() for x in NB])
    ok = T["NQ"] >= 30
    order = sorted(np.flatnonzero(ok), key=lambda k: (-nG[k], -G[k], -F[k], k)); best = order[0]
    beats = nG[best] > nG[ref] and G[best] > G[ref] and F[best] > F[ref]
    t1 = np.array([(R["NQ"][k][:half] != 0).sum() for k in range(len(S))])
    o1 = sorted(np.flatnonzero(T["NQ"] >= 15), key=lambda k: (-nF1[k], -F1[k], k)); b1 = o1[0]
    chosen = best if beats else ref
    def desc(k):
        P, a, b, on, dr, m = S[k]
        return {"BarMinutes": P, "EnableTimeFilter": bool(on), "StartTime": f"{a // 60:02d}:{a % 60:02d}", "EndTime": f"{b // 60:02d}:{b % 60:02d}", "Direction": {0: "Both", 1: "Long", -1: "Short"}[dr], "MinSizeDifference": m,
                "F": F[k], "F_first": F1[k], "F_second": F2[k], "G": G[k], "neighbourhood_F": nF[k], "neighbourhood_G": nG[k], "trades": {r: int(T[r][k]) for r in M}, "net": {r: float(R[r][k].sum()) for r in M}}
    res = {"sessions": n, "first": str(np.datetime64(int(common[0]), "D")), "last": str(np.datetime64(int(common[-1]), "D")), "half": half, "sets": len(S), "reference": desc(ref), "best": desc(best), "delivered": desc(chosen), "reference_stands": bool(not beats),
           "first_half_choice": {**desc(b1), "beats_reference_in_first_half": bool(nF1[b1] > nF1[ref] and F1[b1] > F1[ref])},
           "share_positive_F": float((F > 0).mean()), "share_positive_G": float((G > 0).mean())}
    s = S[chosen]
    def fig(r, mk, **kw):
        p, c, t = mk.run(*s, **kw); return {"net": float(p.sum()), "per_day": float(p.mean()), "sharpe": sharpe(p), "trades": int(t), "sides": int(c), "sessions": len(p), "max_drawdown": float((np.maximum.accumulate(np.r_[0, p.cumsum()]) - np.r_[0, p.cumsum()]).max()),
                "best5": float(np.sort(p)[-5:].sum())}
    res["figures"] = {r: fig(r, M[r]) for r in M}
    res["doubled"] = {r: fig(r, M[r], adverse=2, feex=2.0, extra=1.0) for r in M}
    res["no_costs"] = {r: fig(r, M[r], adverse=0, feex=0.0) for r in M}
    res["playback_handover"] = {r: fig(r, M[r], when="second") for r in M}
    for fl in ("t0.05", "t0.25", "t1", "t5"):
        res["fill_" + fl] = {r: fig(r, M[r], fill=fl) for r in M}
    i = BARS.index(s[0]); bl = []
    for P in range(max(1, s[0] - 3), s[0] + 4):
        v = np.mean([sharpe(M[r].run(P, *s[1:])[0]) for r in M]); bl.append((P, float(v)))
    res["bar_lengths"] = bl
    sref = S[ref]
    res["reference_figures"] = {r: dict(net=float(R[r][ref].sum()), per_day=float(R[r][ref].mean()), sharpe=sharpe(R[r][ref]), trades=int(T[r][ref])) for r in M}
    for r in ("MNQ", "MES"):
        try:
            mk = Market(r, folder); mk = Market(r, folder, [x for x in common if x in set(mk.days)])
            res["figures"][r] = fig(r, mk); res["figures"][r]["sessions"] = len(mk.days)
            p, c, t = mk.run(*sref); res["reference_figures"][r] = dict(net=float(p.sum()), per_day=float(p.mean()), sharpe=sharpe(p), trades=int(t))
        except Exception as err:
            res["figures"][r] = {"error": str(err)[:200]}
    json.dump(res, open(H + "/result_132_design.json", "w"), indent=1)
    pd.DataFrame([{**{k: v for k, v in zip(("P", "start", "end", "on", "dir", "diff"), s)}, "F": F[k], "F1": F1[k], "F2": F2[k], "G": G[k], "nG": nG[k], "trNQ": T["NQ"][k], "trES": T["ES"][k], "netNQ": R["NQ"][k].sum(), "netES": R["ES"][k].sum()} for k, s in enumerate(S)]).to_csv(H + "/sets_132_design.csv.gz", index=False)
    print(json.dumps({k: res[k] for k in ("sessions", "first", "last", "sets", "reference", "best", "reference_stands", "share_positive_F", "share_positive_G")}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else H + "/red")
