"""sel.pbo_rule from block sums: the same cross-validation with the same rule, computed from sums of the daily results (and of their squares and the
trades) over the cells (block, year) instead of from copies of the matrices. 252 splits of 4,000 sets take a second instead of two minutes
(2026-11-29; sel.py itself stays as it is, its time stamp is part of the keys of every cached evaluation)."""
import itertools
import math

import numpy as np

import sel


def _cells(x, y, tr, blk, blocks):
    """(sums, sums of squares, trades [sets, cells]; days, block, year of each cell)."""
    key = blk.astype(np.int64) * 10000 + y.astype(np.int64)
    cells = np.unique(key)
    idx = np.searchsorted(cells, key)
    n, k = x.shape[0], len(cells)
    order = np.argsort(idx, kind="stable")
    bounds = np.searchsorted(idx[order], np.arange(k))
    s1, s2, t1 = np.empty((n, k)), np.empty((n, k)), np.empty((n, k))
    for c in range(k):
        cols = order[bounds[c]:(bounds[c + 1] if c + 1 < k else len(order))]
        lo, hi = cols.min(), cols.max() + 1
        part = np.asarray(x[:, lo:hi] if hi - lo == len(cols) else x[:, cols], np.float64)        # a cell is a run of days: no copy of the whole matrix
        s1[:, c] = part.sum(1)
        s2[:, c] = np.einsum("ij,ij->i", part, part)
        t1[:, c] = np.asarray(tr[:, lo:hi] if hi - lo == len(cols) else tr[:, cols], np.float64).sum(1)
    cnt = np.bincount(idx, minlength=k).astype(np.float64)
    return s1, s2, t1, cnt, cells // 10000, cells % 10000


def _sr(s1, s2, cnt, w):
    c = cnt[w].sum()
    m = s1[:, w].sum(1) / c
    v = (s2[:, w].sum(1) - c * m * m) / (c - 1) if c > 1 else np.zeros(len(m))
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(v > 0, m / np.sqrt(np.where(v > 0, v, 1.0)) * math.sqrt(sel.ANN), 0.0)


def _smoother(nb):
    """A function that does what sel.smooth does, with the neighbour lists flattened once."""
    if nb is None:
        return None
    lens = np.array([len(m) for m in nb])
    flat = np.array([j for m in nb for j in m], dtype=np.int64)
    owner = np.repeat(np.arange(len(nb)), lens)

    def f(score):
        add = np.bincount(owner, weights=score[flat], minlength=len(nb)) if len(flat) else np.zeros(len(nb))
        return (score + add) / (1 + lens)
    return f


def pbo_rule(xs, yrs, trs, cals, nb=None, blocks=10, min_trades_per_year=20):
    if blocks % 2:
        raise ValueError("CSCV needs an even number of blocks")
    all_days = cals[0]
    for c in cals[1:]:
        all_days = all_days.union(c)
    cuts = all_days[np.linspace(0, len(all_days), blocks + 1).astype(int)[1:-1]]
    blk = [np.searchsorted(cuts.values, c.values, side="right") for c in cals]
    data = [_cells(x, np.asarray(y), t, b, blocks) for x, y, t, b in zip(xs, yrs, trs, blk)]
    sm = _smoother(nb)
    below, pct, oos_sr, is_sr, used = 0.0, [], [], [], 0
    for c in itertools.combinations(range(blocks), blocks // 2):
        masks = [np.isin(d[4], c) for d in data]
        if any(d[3][m].sum() < 2 or d[3][~m].sum() < 2 for d, m in zip(data, masks)):
            continue
        raws, ok = [], np.ones(xs[0].shape[0], bool)
        for (s1, s2, t1, cnt, _b, yr), m in zip(data, masks):
            rec = m & (yr > yr[m].max() - sel.RECENT_YEARS)
            raws.append(0.5 * _sr(s1, s2, cnt, m) + 0.5 * _sr(s1, s2, cnt, rec))
            ok &= t1[:, m].sum(1) >= min_trades_per_year * cnt[m].sum() / sel.ANN
        raw = np.mean(raws, axis=0)
        score = sm(raw) if sm is not None else raw
        if not ok.any():
            continue
        i = int(np.argmax(np.where(ok, score, -np.inf)))
        b = np.mean([_sr(d[0], d[1], d[3], ~m) for d, m in zip(data, masks)], axis=0)
        w = sel._midrank(b, i)
        used += 1
        pct.append(w)
        below += (w < 0.5) + 0.5 * (w == 0.5)
        oos_sr.append(b[i])
        is_sr.append(raw[i])
    if not used:
        return float("nan"), float("nan"), float("nan"), float("nan"), 0
    return below / used, float(np.median(pct)), float(np.mean(oos_sr)), float(np.mean(is_sr)), used
