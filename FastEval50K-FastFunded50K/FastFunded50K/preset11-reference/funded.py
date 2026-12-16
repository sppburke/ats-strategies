"""Funded mode for FastPass50K: LucidPro $50K funded account (no daily loss limit), simulated one year from every start day.

Same signals and the same NinjaTrader-verified fill rules as the twin (twin.py). Per trade: stop = min(share x 20-session median cash
range, the strategy's own stop); target = min(k x stop, the strategy's own target), or the own target only; exits at the slot ends.
Size: contracts = floor(risk / (stop x $2)), at most 40, and never more than the room above the floor allows.
Day rules: no new trade once the day's profit reaches a cap, or after the day's loss reaches a cap.
Account rules (Lucid help pages saved 14 Dec 2026): max loss $2,000 trailing the best closing balance, locked at start + $100 once a
close exceeds $52,100; payout when the cycle profit is at least $500, the best day is at most 40% of the cycle profit and the balance
stays at or above $52,100 after it; at most $2,000 the first time, $2,500 later; the trader keeps 90%. Blowout = the floor is reached.
"""
import sys, numpy as np, pandas as pd, itertools, time, json
from numba import njit, prange
sys.path.insert(0, '/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot')
import twin as TW

SLOT_X = np.array([0, 930, 1095, 1290])           # market-exit decision bar per type (S6, VORB, VBreak2)

@njit(cache=True)
def walk(O, H, L, C, d, mf, side, st, tg, xdec):
    """One trade from its fill bar: exit bar, exit price, reason (1 stop, 2 target, 3 market or session end)."""
    epx = O[d, mf]; stp = epx - side * st; tgp = epx + side * tg if tg > 0 else 0.
    last = mf; decided = False
    for m in range(mf, 1381):
        o = O[d, m]
        if not np.isfinite(o): continue
        if decided: return m, o, 3                       # the market exit decided at the previous bar's close fills at this open
        last = m
        if m >= xdec: decided = True                     # decided at this bar's close (the first bar at or after xdec), after its stop/target check
        h = H[d, m]; l = L[d, m]
        if side > 0:
            if m > mf and o <= stp: return m, o, 1
            if m > mf and tgp > 0 and o >= tgp + 0.25: return m, max(tgp, l), 2
            up = (h - o) < (o - l); hs = l <= stp; ht = tgp > 0 and h >= tgp + 0.25
            if up:
                if ht: return m, tgp, 2
                if hs: return m, stp, 1
            else:
                if hs: return m, stp, 1
                if ht: return m, tgp, 2
        else:
            if m > mf and o >= stp: return m, o, 1
            if m > mf and tgp > 0 and o <= tgp - 0.25: return m, min(tgp, h), 2
            up = (h - o) < (o - l); hs = h >= stp; ht = tgp > 0 and l <= tgp - 0.25
            if up:
                if hs: return m, stp, 1
                if ht: return m, tgp, 2
            else:
                if ht: return m, tgp, 2
                if hs: return m, stp, 1
    return last, C[d, last], 3

@njit(cache=True, parallel=True)
def paths(O, H, L, C, A, E, nxt, share_by_type, kk, native_tg):
    """For every signal: stop points, exit bar, points per contract, reason. kk = target multiple of the stop (0 = none);
    native_tg 1 = also cap at the strategy's own target."""
    n = E.shape[0]; out = np.zeros((n, 4))
    for i in prange(n):
        d = int(E[i, 0]); mf = int(E[i, 2]); et = int(E[i, 3]); s = int(E[i, 4])
        a = A[d]
        if not (a > 0): out[i, 0] = -1.; continue
        st = np.floor(share_by_type[et] * a / 0.25 + 1e-9) * 0.25
        nt = 0.
        if et == 2: st = min(st, E[i, 5] * 0.25); nt = E[i, 6] * 0.25
        elif et == 3:
            st = min(st, (177. if s > 0 else 390.) * 0.25); nt = (457. if s > 0 else 130.) * 0.25
        tg = kk * st if kk > 0 else 0.
        if native_tg > 0 and nt > 0: tg = min(tg, nt) if tg > 0 else nt
        if tg > 0: tg = np.ceil(tg / 0.25 - 1e-9) * 0.25
        xdec = SLOT_X[et] if et > 0 else 1350
        if et == 1 and nxt[i] >= 0: xdec = min(xdec, int(E[nxt[i], 1]))          # S6: the next change of position closes it
        xb, xp, why = walk(O, H, L, C, d, mf, s, st, tg, min(xdec, 1350))
        out[i, 0] = st; out[i, 1] = xb; out[i, 2] = s * (xp - O[d, mf]); out[i, 3] = why
    return out

@njit(cache=True)
def account(E, eo, P, d0, nd, risk, rfrac, pcap, lcap, slots, cost, maxn, margin, ncon, reserve=0., min1=0):
    """One funded account from day d0 for nd days. Returns blown (0/1), payouts kept (90%), number of payouts, first payout day,
    final balance above start."""
    x = 0.; f = -2000.; peak = 0.; cs = 0.; mx = 0.; npay = 0; kept = 0.; first = 0; late_taken = 0; late_skipped = 0
    for j in range(nd):
        d = d0 + j
        if d + 1 >= eo.shape[0]: break
        busy_day = -1; busy_bar = -1; dp = 0.
        for k in range(eo[d], eo[d + 1]):
            et = int(E[k, 3])
            if slots[et] == 0 or P[k, 0] <= 0: continue
            dec = int(E[k, 1]); mf = int(E[k, 2])
            if et == 1 and not (E[k, 5] + 1 < 900): continue                         # the slots' entry windows, as in the twin
            if et == 2 and not (945 <= mf < 1050): continue
            if et == 3 and not (1110 <= mf < 1275): continue
            if busy_day == d and dec < busy_bar: continue                       # still in a trade at this bar's close
            if pcap > 0 and dp >= pcap: continue
            if lcap > 0 and dp <= -lcap: continue
            st = P[k, 0]; room = x - f
            if ncon > 0: n = float(ncon)
            else:
                r = risk if risk > 0 else rfrac * room
                n = min(maxn, np.floor(r / (st * 2.)))
                if min1 > 0 and n < 1: n = 1.
            nroom = np.floor((room - margin) / (st * 2. + cost))
            if nroom < 1:
                if j >= nd - 20: late_skipped += 1
                continue
            n = min(n, nroom)
            if n < 1: continue
            if j >= nd - 20: late_taken += 1
            pnl = n * 2. * P[k, 2] - n * cost
            x += pnl; dp += pnl; busy_day = d; busy_bar = int(P[k, 1])
            if x <= f: return 1, kept, npay, first, x, f, 0
        # end of day: best day, trailing floor, payout
        if dp > mx: mx = dp
        if x > peak: peak = x
        f = max(f, min(peak - 2000., 100.))
        cp = x - cs
        if cp >= 500. and mx <= 0.4 * cp + 1e-9:
            amt = min(2000. if npay == 0 else 2500., x - 2100. - reserve)
            if amt >= 500.:
                x -= amt; kept += 0.9 * amt; npay += 1; cs = x; mx = 0.
                if first == 0: first = j + 1
    return 0, kept, npay, first, x, f, 1 if (late_taken == 0 and late_skipped > 0) else 0

@njit(cache=True, parallel=True)
def many(E, eo, P, starts, nd, risk, rfrac, pcap, lcap, slots, cost, maxn, margin, ncon=0, reserve=0., min1=0):
    R = np.zeros((len(starts), 7))
    for i in prange(len(starts)):
        b, kept, npay, first, x, f, stuck = account(E, eo, P, starts[i], nd, risk, rfrac, pcap, lcap, slots, cost, maxn, margin, ncon, reserve, min1)
        R[i, 0] = b; R[i, 1] = kept; R[i, 2] = npay; R[i, 3] = first; R[i, 4] = x; R[i, 5] = f; R[i, 6] = stuck
    return R

class Funded:
    def __init__(self):
        self.W = W = TW.Twin(); D = W.D; E = W.E; self.E = E; self.eo = W.eo
        n = len(E); nxt = np.full(n, -1, np.int64); last = {}
        for i in range(n - 1, -1, -1):                                       # the next S6 event of the same day
            if int(E[i, 3]) == 1:
                key = int(E[i, 0]); nxt[i] = last.get(key, -1); last[key] = i
        self.nxt = nxt; self.cache = {}
        dt = W.dt; self.dt = dt
        self.sel = np.arange(W.I0, int(np.searchsorted(dt, np.datetime64('2022-12-01'))))          # selection starts: year ends by Dec 2023
        self.test = np.arange(int(np.searchsorted(dt, np.datetime64('2024-01-02'))), len(dt) - 252)  # test starts: year inside 2024-2026
    def P(self, s6, sv, sb, kk, ntg):
        key = (s6, sv, sb, kk, ntg)
        if key not in self.cache:
            D = self.W.D; self.cache[key] = paths(D['O'], D['H'], D['L'], D['C'], self.W.A, self.E, self.nxt, np.array([0., s6, sv, sb]), kk, ntg)
        return self.cache[key]
    def run(self, starts, nd=252, s6=.2, sv=.3, sb=.2, kk=0., ntg=1, risk=0., rfrac=.25, pcap=0., lcap=0., slots=(1, 1, 1), cost=2., maxn=40, margin=100.):
        R = many(self.E, self.eo, self.P(s6, sv, sb, kk, ntg), starts, nd, risk, rfrac, pcap, lcap, np.array([0, *slots], np.int64), cost, maxn, margin, 0)
        return dict(blow=R[:, 0].mean(), kept=R[:, 1].mean(), med=float(np.median(R[:, 1])), pays=R[:, 2].mean(), anypay=(R[:, 2] > 0).mean(),
                    first=float(np.median(R[R[:, 3] > 0, 3])) if (R[:, 3] > 0).any() else 0., p10=float(np.percentile(R[:, 1], 10)))

if __name__ == '__main__':
    t = time.time(); F = Funded(); print('ready', round(time.time() - t, 1), 's | selection starts', len(F.sel), '| test starts', len(F.test), flush=True)
    for rf in (.05, .1, .2, .3):
        a = F.run(F.sel, rfrac=rf); b = F.run(F.test, rfrac=rf)
        print(f'risk {rf:.0%} of room, own targets: blowout {a["blow"]:.1%}/{b["blow"]:.1%}, kept per year ${a["kept"]:,.0f}/${b["kept"]:,.0f}, payouts {a["pays"]:.1f}/{b["pays"]:.1f}', flush=True)

@njit(cache=True)
def chain(E, eo, P, d0, d1, risk, rfrac, pcap, lcap, slots, cost, maxn, margin, ncon, reserve, min1, log, plog):
    """Funded accounts one after another from day d0 (reference for the NinjaTrader funded mode in the Analyzer). A new account
    starts at a day's start when the last one reached its floor or has less than $400 of room. Payouts are taken at the end of the
    day under the rules. Logs every trade (log) and payout (plog); returns the numbers of trades and payouts logged."""
    nl = 0; npl = 0; acc = 0; alive = False
    x = 0.; f = -2000.; peak = 0.; cs = 0.; mx = 0.; npay = 0
    for d in range(d0, d1):
        if d + 1 >= eo.shape[0]: break
        if (not alive) or (x - f) < 400.:
            acc += 1; alive = True; x = 0.; f = -2000.; peak = 0.; cs = 0.; mx = 0.; npay = 0
        busy_bar = -1; dp = 0.
        for k in range(eo[d], eo[d + 1]):
            if not alive: break
            et = int(E[k, 3])
            if slots[et] == 0 or P[k, 0] <= 0: continue
            dec = int(E[k, 1]); mf = int(E[k, 2])
            if et == 1 and not (E[k, 5] + 1 < 900): continue
            if et == 2 and not (945 <= mf < 1050): continue
            if et == 3 and not (1110 <= mf < 1275): continue
            if dec < busy_bar: continue
            if pcap > 0 and dp >= pcap: continue
            if lcap > 0 and dp <= -lcap: continue
            st = P[k, 0]; room = x - f
            if ncon > 0: n = float(ncon)
            else:
                r = risk if risk > 0 else rfrac * room
                n = min(maxn, np.floor(r / (st * 2.)))
                if min1 > 0 and n < 1: n = 1.
            nroom = np.floor((room - margin) / (st * 2. + cost))
            if nroom < 1: continue
            n = min(n, nroom)
            if n < 1: continue
            pnl = n * 2. * P[k, 2] - n * cost
            x += pnl; dp += pnl; busy_bar = int(P[k, 1])
            if nl < log.shape[0]:
                log[nl, 0] = d; log[nl, 1] = mf; log[nl, 2] = P[k, 1]; log[nl, 3] = E[k, 4]; log[nl, 4] = n; log[nl, 5] = P[k, 2]
                log[nl, 6] = et; log[nl, 7] = acc; log[nl, 8] = x; log[nl, 9] = P[k, 3]; log[nl, 10] = st; log[nl, 11] = f; nl += 1
            if x <= f: alive = False
        if not alive: continue
        if dp > mx: mx = dp
        if x > peak: peak = x
        f = max(f, min(peak - 2000., 100.))
        cp = x - cs
        if cp >= 500. and mx <= 0.4 * cp + 1e-9:
            amt = min(2000. if npay == 0 else 2500., x - 2100. - reserve)
            if amt >= 500.:
                x -= amt; npay += 1; cs = x; mx = 0.
                if npl < plog.shape[0]:
                    plog[npl, 0] = d; plog[npl, 1] = acc; plog[npl, 2] = amt; plog[npl, 3] = x; npl += 1
    return nl, npl

VERSIONS = {   # funded presets chosen by funded_select.py (see funded_versions.json); stop shares s6/sv/sb, target multiple kk (0 = own target)
}
