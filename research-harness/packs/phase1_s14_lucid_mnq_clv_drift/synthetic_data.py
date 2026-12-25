"""Synthetic one-minute MNQ tapes. All levels, flow and volatility are simulated."""
import numpy as np
from harness.data import BarGrid

WARMUP = 180
ERAS = (900, 668)
N = WARMUP + sum(ERAS)


def bars(seed, trend, drift):
    rng = np.random.default_rng(seed)
    shape = (N, 1381)
    # Volatility clustering, more active second era and U-shaped cash activity.
    z = rng.normal(size=N)
    for i in range(1, N):
        z[i] = .94*z[i-1] + .34*z[i]
    vol = np.clip(np.exp(.29*z), .5, 2.1)
    vol[WARMUP+ERAS[0]:] *= 1.18
    scale = np.interp(np.arange(1381), [0,500,900,930,931,960,1050,1160,1280,1320,1321,1380],
                      [1.8,1.2,2.5,3,12,8,5.7,4.5,6,8,3.3,2.4])
    sigma = vol[:, None] * scale
    change = rng.standard_normal(shape)
    # Independent latent opening and mid-session directional flow shocks.
    opening, mid = rng.standard_normal((2,N,1))
    trend = np.repeat(trend, [WARMUP+ERAS[0], ERAS[1]])[:,None]
    change[:,931:1052] += trend*opening
    change[:,1106:1291] += trend*mid
    wick_h = np.abs(rng.standard_normal(shape))*.39*sigma
    wick_l = np.abs(rng.standard_normal(shape))*.39*sigma
    change = np.rint(4*change*sigma)
    change[:,0] = 0
    prices = np.linspace(11500,21000,N) + 750*np.sin(np.arange(N)/110)
    start = np.rint(4*prices)[:,None]
    def make_bars():
        c = .25*(start+np.cumsum(change,axis=1))
        o = np.roll(c,1,axis=1)
        o[:,1] = .25*start[:,0]
        h = np.maximum(o,c) + .25*np.rint(4*wick_h)
        l = np.minimum(o,c) - .25*np.rint(4*wick_l)
        return o,h,l,c
    o,h,l,c = make_bars()
    if drift:
        # Smooth pressure response. No arm thresholds or trade outcomes enter the DGP.
        for m,end in ((1051,1105),(1292,1360)):
            idx = slice(m-29,m+1)
            pressure = ((2*c[:,idx]-h[:,idx]-l[:,idx])/np.maximum(h[:,idx]-l[:,idx],.25)).mean(axis=1)
            direction = np.sign(c[:,960]-o[:,931])
            flow = direction*np.clip(direction*pressure/.15,0,1)
            post = slice(m+1,end+1)
            change[:,post] += np.rint(4*drift*flow[:,None]*sigma[:,post])
            o,h,l,c = make_bars()
    v = np.maximum(1, np.rint(75*sigma*rng.lognormal(0,.55,shape)))
    early = rng.random(N)<.015
    end = np.where(early,1155,1380)
    for field in (o,h,l,c,v):
        field[:,0] = np.nan
        field[early,1156:] = np.nan
    days = np.busday_offset('2019-08-01',np.arange(N))
    return BarGrid(days.astype(int),days.astype(str).tolist(),o,h,l,c,v,
                   np.ones(N,dtype=np.int64),end,early,dataset_id=f'synthetic-{seed}')
