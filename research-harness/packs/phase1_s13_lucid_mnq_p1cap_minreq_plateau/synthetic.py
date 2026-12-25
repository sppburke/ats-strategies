"""Artificial MNQ minute bars. No market loaders."""

from dataclasses import replace
import numpy as np
from harness.data import BarGrid, _reference_minute, cme_session_end

WARM, N1, N2 = 180, 900, 668
DATES = np.busday_offset("2019-09-03", np.arange(WARM + N1 + N2)).astype(str).tolist()
ERAS = {
    "early": (DATES[WARM], DATES[WARM + N1 - 1]),
    "late": (DATES[WARM + N1], DATES[-1]),
}
WARMUP = DATES[WARM]


def history(seed, trend, n=len(DATES)):
    rng = np.random.default_rng(seed)
    dates = DATES[:n]
    days = np.array(dates, dtype="datetime64[D]").astype(np.int64)
    ends = np.array([cme_session_end(d) for d in dates])
    ref = np.array([_reference_minute(d) for d in days])
    m = np.arange(1381)
    active = (m >= 931) & (m <= 1320)
    shape = np.where(
        active,
        5.5 + 4 * np.exp(-abs(m - 931) / 50) + 2 * np.exp(-abs(m - 1320) / 28),
        1.85,
    )
    vol = np.exp(rng.normal(-0.03, 0.23, (n, 1)))
    direction = rng.normal(size=(n, 1))
    increments = rng.normal(size=(n, len(m))) * shape
    increments[:, active] += direction * trend
    increments *= vol
    increments[m[None, :] > ends[:, None]] = 0
    increments[:, 0] = rng.normal(0, 25, n)
    c = np.rint((17000 + increments.cumsum().reshape(increments.shape)) * 4) / 4
    c += max(0.0, 4000.0 - c.min())
    o = np.roll(c, 1, axis=1)
    h = np.maximum(o, c) + np.rint(rng.exponential(0.45, c.shape) * shape * vol * 4) / 4
    low = (
        np.minimum(o, c) - np.rint(rng.exponential(0.45, c.shape) * shape * vol * 4) / 4
    )
    v = np.rint(rng.lognormal(3, 0.45, c.shape) * shape * vol)
    mask = (m == 0) | (m[None, :] > ends[:, None])
    for arr in o, h, low, c, v:
        arr[mask] = np.nan
    return BarGrid(
        days,
        dates,
        o,
        h,
        low,
        c,
        v,
        ref,
        ends,
        ends <= 1320,
        dataset_id=f"synthetic-mnq-{seed}",
    )


def confirmation(g, seed):
    """Same source history with quarterly back adjustments and volume noise."""
    rng = np.random.default_rng(seed + 91000)
    adj = np.repeat(rng.integers(-160, 161, size=(len(g.days) + 62) // 63), 63)[
        : len(g.days)
    ]
    shift = (adj - adj[-1])[:, None] / 4.0
    return replace(
        g,
        O=g.O + shift,
        H=g.H + shift,
        L=g.L + shift,
        C=g.C + shift,
        V=np.rint(g.V * rng.uniform(0.95, 1.05, g.V.shape)),
        dataset_id=g.dataset_id + "-adjusted",
        price_adjustment="backadjusted",
    )
