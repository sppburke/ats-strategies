"""Synthetic MNQ paths, with paired world shocks and distinct seeds per history."""

import numpy as np
from strategy import generate_events, PARAM_GRID
from harness.data import BarGrid
from harness import lucid_bridge as lb, stats
from numba import njit

N = 1748
ERAS = ((180, 900), (1080, 668))
MNQ = lb.load_instrument("MNQ")


@njit(cache=True)
def _bars(seed, win, continuation, n):
    np.random.seed(seed)
    bars = np.empty((5, n, 1381))
    bars[:, :, 0] = np.nan
    scale = 0.0
    for d in range(n):
        scale = 0.8 * scale + 0.10 * np.random.randn()
        vol = (1.0 if d < 1080 else 1.16) * np.exp(scale + 0.18 * np.random.randn())
        # VORB, afternoon VBreak2, or a quieter opening auction.
        u = np.random.random()
        opening = u < 0.61
        late = 0.61 <= u < 0.79
        sign = 1 if np.random.random() < 0.5 else -1
        x = np.random.random()
        # Vary the post-signal excursion independently of the opening range.
        good = x < (win if d >= 180 else min(1.0, win - 0.02))
        impulse = np.random.uniform(0.75, 1.25)
        ib = np.random.uniform(15.0, 33.0)
        base = 12500 + d * 4.0 + 400 * np.sin(d / 93.0)
        raw = 0.0
        residual = 0.0
        prev = round(base * 4) / 4
        breakout = np.random.randint(1041, 1064)
        noise = 0.0
        for m in range(1, 1381):
            z = np.random.randn()
            wick1 = abs(np.random.randn())
            wick2 = abs(np.random.randn())
            v = np.exp(0.42 * np.random.randn())
            if m <= 930:
                center = 30 * np.sin(m * 0.009) * sign
                sd = 1.3
            elif m <= 945:
                center = sign * ib * np.sin((m - 930) * 0.417)
                sd = 3.0
            elif win < 0.0 and (opening or late) and 960 < m <= 1291:
                noise += 4.2 * z
                center = (sign * (ib + 16) if opening else 0.0) + noise
                sd = 0.0
            elif opening:
                if m <= 960:
                    center = sign * (ib + 16) * (m - 945) / 15
                elif m <= 1096:
                    center = sign * (
                        ib + 16 + (116 if good else -98) * impulse * min(1.0, (m - 960) / 78)
                    )
                else:
                    center = (
                        sign * (ib + 16 + (116 if good else -98) * impulse) * max(0.0, (1110 - m) / 14)
                    )
                sd = 2.8
            elif late:
                center = sign * (
                    125 * min(1.0, max(0.0, (m - 1095) / 15))
                    + (100 if good else -90) * impulse * min(1.0, max(0.0, (m - 1110) / 88))
                )
                sd = 1.3 if m <= 1095 else 2.8
            else:
                # A late break of a balanced auction. Under zero continuation,
                # increments after the break are a driftless walk until the exit.
                center = sign * (ib + 15) if m >= breakout else 0.0
                sd = 1.6
                if breakout < m <= 1105:
                    noise += 3.3 * z + sign * continuation
                    center += noise
                    sd = 0.0
                elif m > 1105:
                    center = 0.0
            if m >= 1292 and (win >= 0 or not (opening or late)):
                center = 82.0 * np.sin((m - 1292) * 0.082)
                sd = 3.8
            elif win < 0 and m >= 1292:
                center = noise
                sd = 3.8
            if sd:
                residual = 0.87 * residual + sd * z
            if not opening and 946 <= m <= (1095 if late else breakout - 1):
                residual = min(10.0, max(-10.0, residual))
            if opening and m == 960:
                residual = sign * 3
            if not opening and not late and m == breakout:
                residual = 0.0
            raw = base + vol * (center + residual)
            close = round(raw * 4) / 4
            bars[0, d, m] = prev
            bars[1, d, m] = max(prev, close) + round(4 * vol * wick1) / 4
            bars[2, d, m] = min(prev, close) - round(4 * vol * wick2) / 4
            bars[3, d, m] = close
            bars[4, d, m] = round(v * (90 if m <= 930 else 1150 if m <= 960 else 850))
            prev = close
    return bars


def history(seed, win, continuation):
    dates = np.busday_offset("2019-05-06", np.arange(N))
    return BarGrid(
        dates.astype(int),
        dates.astype(str).tolist(),
        *_bars(seed, win, continuation, N),
        np.where(np.arange(N) % 252 < 150, 61, 1),
        np.full(N, 1380),
        np.zeros(N, bool),
    )


def pilot(seed, win):
    import time

    start = time.monotonic()
    g = history(seed, win, 0)
    a = lb.compute_yardstick(g)
    t = lb.build_phase1_tape(g, a, None, mode="incumbent")
    counts = np.bincount(t[1][:, 2].astype(int))
    print(
        "pilot",
        seed,
        win,
        counts,
        [len(generate_events(g, MNQ, p)) for p in PARAM_GRID.values()],
        flush=True,
    )
    for scenario in ("base", "half_edge"):
        p, e, _ = lb.price_phase1_tape(g, a, *t, lb.SCENARIOS[scenario], warmup_end_date=g.dates[180])
        vals = []
        for offset, n in ERAS:
            y = stats.era_bootstrap_paths(n, 21, stride=21, B=100) + offset
            vals.append(
                round(lb._simulate_fleet_matrix(y, a, *t[:2], p, e, lb.lucid_phase1_policy())[1]["mean"])
            )
        print(scenario, vals, p[:, 2].mean(), time.monotonic() - start, flush=True)
