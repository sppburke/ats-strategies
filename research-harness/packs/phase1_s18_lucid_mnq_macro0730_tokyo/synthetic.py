"""Seeded synthetic MNQ history construction."""
import os
import tempfile
if not os.access(os.environ.get("NUMBA_CACHE_DIR", ""), os.W_OK):
    os.environ["NUMBA_CACHE_DIR"] = tempfile.mkdtemp(prefix="mnq108-")

import numpy as np
from harness.data import BarGrid

WARM = 180
ERAS = (900, 668)
N = WARM + sum(ERAS)
STRIDE = 21
B = 6000


def history(seed, trend, sleeve, spread=0.):
    rng = np.random.default_rng(seed)
    dates = np.busday_offset("2018-01-02", np.arange(N))
    day = dates.astype(np.int64)
    short = rng.random(N) < .022
    end = np.where(short, 1140, 1380)
    m = np.arange(1381)
    # Intraday U profile, changing level, persistent shocks to volatility.
    vol = rng.normal(0, .105, N)
    for d in range(1, N):
        vol[d] += .91 * vol[d-1]
    scale = np.exp(vol) * np.where(np.arange(N) < WARM+ERAS[0], .91, 1.09)
    sigma = np.interp(m, [0,120,180,410,650,870,925,931,975,1120,1270,1320,1380],
                      [1.8,1.45,1.25,.85,1.9,2,2.7,9,7,4.9,5.4,7.5,2])
    shock = rng.standard_normal((N, len(m))) * sigma
    direction = rng.choice([-1.,1.], (N, 1))
    regime = np.random.default_rng(seed+341).choice([-1.,1.],size=(N//63+1,1)).repeat(63,axis=0)[:N]
    regime -= regime.mean()
    shock[:,931:1321] += (trend + spread * regime) * direction
    news = rng.random((N,1)) < .25
    surprise = rng.choice([-1.,1.], (N,1)) * news
    shock[:,871:877] *= 1 + news
    shock[:,871:877] += surprise * np.array([12,3,2,1,0,0])
    shock[:,877:926] += sleeve * .24 * surprise
    flow = rng.choice([-1.,1.], (N,1)) * (rng.random((N,1)) < .55)
    shock[:,121:301] += sleeve * .12 * flow
    shock *= scale[:,None]
    shock[:,0] = 0
    origin = 15500 + 2500 * np.sin(np.arange(N) / 400) + np.arange(N)*2
    close = np.rint((origin[:,None] + np.cumsum(shock, axis=1))*4)/4
    op = np.roll(close, 1, axis=1)
    hi = np.maximum(op,close) + np.rint(1.6*sigma*rng.exponential(size=close.shape))/4
    lo = np.minimum(op,close) - np.rint(1.6*sigma*rng.exponential(size=close.shape))/4
    volume = np.ceil(75 * sigma * rng.lognormal(0,.45,close.shape))
    volume[:,871:877] *= 1 + 3*news
    omit = (m[None,:] > end[:,None]) | (m[None,:] == 0)
    for arr in (op,hi,lo,close,volume):
        arr[omit] = np.nan
    ref = np.where((day % 365 >= 70) & (day % 365 < 310),61,1)
    return BarGrid(day, dates.astype(str).tolist(), op,hi,lo,close,volume,ref,end,short)
