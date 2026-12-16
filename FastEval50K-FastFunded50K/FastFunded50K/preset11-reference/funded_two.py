"""Two-level funded preset (owner's choice 15 Dec 2026, "Two-level variant"): the chosen 10% version (funded.py chain, V10 settings)
except the share of the room risked per trade: 7.5% while the floor is below its lock (+$100, reached by a close above $52,100),
10% once it is locked. chain_two() is funded.chain() with that one line changed (lock test f >= 100, as in funded_phase.py)."""
import sys, numpy as np
from numba import njit
sys.path.insert(0, '/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot')

@njit(cache=True)
def chain_two(E, eo, P, d0, d1, risk, rfrac, pcap, lcap, slots, cost, maxn, margin, ncon, reserve, min1, log, plog, rfrac2):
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
                r = risk if risk > 0 else (rfrac2 if f >= 100. else rfrac) * room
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
