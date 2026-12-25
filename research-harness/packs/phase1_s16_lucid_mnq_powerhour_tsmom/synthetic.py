"""Independent MNQ-like minute histories. Inputs are seeds and scenario labels only."""

from __future__ import annotations

import numpy as np
from harness.data import BarGrid, _reference_minute

WARMUP, LENGTHS = 180, (900, 668)
# Each pair is pre-signal persistent trend and post-signal continuation,
# in multiples of the day's latent cash noise sigma.
REGIMES = {"Main": (1.30, 0.145), "Strong": (1.60, 0.24), "Null": (0.0, 0.0), "SleeveNull": (1.30, 0.0)}


def history(regime, index):
    drift, continuation = REGIMES[regime]
    rng = np.random.default_rng([70513, list(REGIMES).index(regime), index])
    n = WARMUP + sum(LENGTHS)
    dates = np.busday_offset("2018-01-02", np.arange(n))
    days = dates.astype(np.int64)
    m = np.arange(1380) + 1
    vol = np.empty(n)
    x = 0.0
    for i, z in enumerate(rng.standard_normal(n)):
        x = 0.94 * x + 0.09 * z
        vol[i] = (106 if i < WARMUP + LENGTHS[0] else 145) * np.exp(x)
    short = rng.random(n) < 0.025
    end = np.where(short, 1155, 1380)
    profile = np.select(
        [m <= 930, m <= 960, m <= 1020, m <= 1260, m <= 1320], [0.33, 1.65, 1.17, 0.82, 1.22], 0.64
    )
    sigma = (vol / np.linalg.norm(profile[930:1320]))[:, None] * profile
    # Standardized t innovations with a persistent direction independent of magnitude.
    diff = rng.standard_t(7, sigma.shape) * np.sqrt(5 / 7) * sigma
    direction = rng.choice([-1.0, 1.0], n)
    diff[:, 930:1291] += (vol * direction * drift / 361)[:, None]
    observed = np.sign(diff[:, 930:1291].sum(axis=1))
    diff[:, 1291:1360] += (observed * vol * continuation / 69)[:, None]
    diff[m > end[:, None]] = 0
    diff[:, 0] += rng.normal(0, 18, n)
    # Synthetic continuous path. The first column is a dummy.
    c = np.rint((18000 + np.cumsum(diff).reshape(diff.shape)) * 4) * 0.25
    o = np.roll(c, 1)
    o[0, 0] = 18000.0
    h = np.maximum(o, c) + np.rint(sigma * rng.exponential(1.6, sigma.shape)) * 0.25
    low = np.minimum(o, c) - np.rint(sigma * rng.exponential(1.6, sigma.shape)) * 0.25
    # Rebase the entire generated path if an additive stress history crosses
    # zero. Preserve its increments and do not discard adverse innovations.
    if low.min() <= 0:
        for prices in (o, h, low, c):
            prices += 18000.0
    v = np.ceil(rng.lognormal(5.0, 0.6, sigma.shape) * profile**2)

    def pad(a):
        a[m > end[:, None]] = np.nan
        return np.column_stack((np.full(n, np.nan), a))

    return BarGrid(
        days,
        dates.astype(str).tolist(),
        *map(pad, (o, h, low, c, v)),
        np.array([_reference_minute(d) for d in days]),
        end,
        short,
        dataset_id=f"synthetic-{regime}-{index}",
    )
