"""Reader of NinjaTrader 8 Market Replay files (.nrd): the Level 1 records, and the same minute lines as AtsReplayReduce.cs.
The layout was worked out on the user's own files from the records that NinjaTrader's MarketReplay.DumpMarketData writes for them; check.py compares both.
  python3 -B nrd.py <file.nrd> <out.csv>"""
import datetime as dt, struct, sys
from zoneinfo import ZoneInfo
import numpy as np
from numba import njit

START = 0xdc0                      # the records begin here: 44 header entries of 0x50 bytes (one for each kind of record)
EPOCH = 621355968000000000         # .NET ticks of 1970-01-01
CT = ZoneInfo("America/Chicago")
TPS = 10_000_000


def header(b):
    """{kind: count, last, high, low, first, tick, t0, t1, volume}; kinds 0 ask, 1 bid, 2 last, 3 daily high, 4 daily low, 5 daily volume, 6 last close, 7 opening, 8 open interest"""
    out = {}
    for k in range(12):
        e = b[k * 0x50:(k + 1) * 0x50]
        last, n, high, low, first, mult, tick, ver, t0, t1, vol = struct.unpack("<diddddd" + "i" + "qqq", e[:0x50])
        out[k] = dict(last=last, n=n, high=high, low=low, first=first, tick=tick, t0=t0, t1=t1, vol=vol)
    return out


@njit(cache=True)
def _be(b, q, n):
    v = 0
    for z in range(n):
        v = v << 8 | np.int64(b[q + z])
    return v


@njit(cache=True)
def scan(b, pos, t, price, limit, K, T, P, V, offs):
    """Decode the records; returns (records, position, error). An unknown code stops the scan."""
    n = 0; N = len(b); nd = 0
    while pos + 3 <= N and n + nd < limit:
        f1, f2, f3 = np.int64(b[pos]), np.int64(b[pos + 1]), np.int64(b[pos + 2])
        q = pos + 3
        tc, pc, vc = f1 & 7, (f1 >> 3) & 3, f1 >> 5
        typ, low = f2 >> 5, f2 & 31
        depth = f3 < 0xc0
        if depth:                                  # a depth record: side in byte 2 (0x80 bid), operation and position in byte 3; the price change is always in bytes of its own
            if f2 & 0x7f:
                return n, pos, 13
        elif f3 != 0xc0:
            return n, pos, 10
        elif pc == 0 and low == 31:
            typ = np.int64(8)
        elif pc == 0 and low != 0:
            return n, pos, 11
        if tc == 0:
            d = np.int64(0)
        elif tc == 1:
            d = np.int64(b[q]); q += 1
        elif tc == 2:
            d = _be(b, q, 2); q += 2
        elif tc == 3:
            d = _be(b, q, 4); q += 4
        elif tc == 4:
            d = _be(b, q, 8); q += 8
        elif tc == 5:
            d = np.int64(b[q]) * 10_000_000; q += 1
        elif tc == 6:
            d = _be(b, q, 2) * 10_000_000; q += 2
        else:
            return n, pos, 1
        t += d
        if depth:
            q += 1 if pc == 1 else 2 if pc == 2 else 4 if pc == 3 else 0; dp = np.int64(0)
        elif pc == 0:
            dp = np.int64(0)
        elif pc == 1:
            dp = low - 15 if low < 15 else low - 14
        elif pc == 2:
            dp = np.int64(b[q]) - 128; q += 1
        else:
            dp = _be(b, q, 4) - 2147483648; q += 4
        if pc >= 2 and low != 0:
            return n, pos, 12
        if not depth:
            price[typ] += dp
        if vc == 0:
            v = np.int64(0)
        elif vc == 1:
            v = np.int64(b[q]); q += 1
        elif vc == 2:
            v = 100 * np.int64(b[q]); q += 1
        elif vc == 3:
            v = 500 * np.int64(b[q]); q += 1
        elif vc == 4:
            v = 1000 * np.int64(b[q]); q += 1
        elif vc == 5:
            v = _be(b, q, 2); q += 2
        elif vc == 6:
            v = _be(b, q, 4); q += 4
        else:
            return n, pos, 3
        pos = q
        if depth:
            nd += 1
            continue
        K[n] = typ; T[n] = t; P[n] = price[typ]; V[n] = v
        n += 1
    offs[0] = nd
    return n, pos, 0


def read(path, strict=True):
    """(kind, time, price in ticks, volume): time in 100 ns since 1970, Central"""
    raw = open(path, "rb").read(); h = header(raw); b = np.frombuffer(raw, np.uint8)
    L = sum(v["n"] for k, v in h.items() if k < 9 and v["n"] > 0) + 8; D = sum(v["n"] for k, v in h.items() if k >= 9 and v["n"] > 0)
    tick = h[2]["tick"] if h[2]["n"] > 0 else 0.25
    pr = np.array([round(h[k]["first"] / tick) if h[k]["n"] > 0 and k not in (5, 8) else 0 for k in range(9)], np.int64)
    t0 = min(v["t0"] for v in h.values() if v["n"] > 0) - EPOCH; offs = np.zeros(1, np.int64)
    K, T, P, V = np.zeros(L, np.int8), np.zeros(L, np.int64), np.zeros(L, np.int64), np.zeros(L, np.int64)
    n, pos, err = scan(b, START, t0, pr, L + D, K, T, P, V, offs)
    if err or n != L - 8 or offs[0] != D or pos != len(b):
        msg = f"{path}: {n} of {L - 8} records, position {pos} of {len(b)}, depth {offs[0]} of {D}, error {err}, bytes {raw[max(0, pos - 12):pos].hex(' ')} | {raw[pos:pos + 24].hex(' ')}"
        if strict:
            raise ValueError(msg)
        print(msg)
    K, T, P, V = K[:n], T[:n], P[:n], V[:n]
    # UTC -> Central: one offset for a file, two on a day the clocks change
    off = lambda x: int(dt.datetime.fromtimestamp(x / TPS, CT).utcoffset().total_seconds()) * TPS
    if n:
        o0, o1 = off(T[0]), off(T[-1])
        if o0 == o1:
            T += o0
        else:
            lo, hi = T[0] // (3600 * TPS), T[-1] // (3600 * TPS) + 1
            cut = next(x * 3600 * TPS for x in range(lo, hi + 1) if off(x * 3600 * TPS) == o1)
            T += np.where(T < cut, o0, o1)
    return K, T, P, V


FROM_TRADE = np.array([500000, 1000000, 2500000, 5000000, 10000000, 50000000], np.int64)
FROM_SECOND = np.array([0, 1000000, 10000000, 50000000], np.int64)


@njit(cache=True)
def lines(K, T, P, V, t0, t1, FT, FS, meta, snap):
    """The minute lines: meta rows (minute, lag, px, vol, o, h, l, c, v), snap rows 4 numbers a moment. Returns (records in the window, rows)."""
    MISS = np.int64(-2147483648)
    bid = MISS; bs = np.int64(0); ask = MISS; az = np.int64(0)
    nft, nfs = len(FT), len(FS)
    wT = np.zeros(4096, np.int64); wR = np.zeros(4096, np.int64); wA = np.zeros(4096, np.int64); nw = 0
    n = 0; r = -1; lastm = np.int64(-1)
    for i in range(len(K)):
        t = T[i]
        if t < t0 or t >= t1:
            continue
        n += 1
        if nw:
            keep = 0
            for q in range(nw):
                if wT[q] < t:
                    a = wA[q]; z = wR[q]
                    snap[z, a] = bid; snap[z, a + 1] = bs; snap[z, a + 2] = ask; snap[z, a + 3] = az
                else:
                    wT[keep] = wT[q]; wR[keep] = wR[q]; wA[keep] = wA[q]; keep += 1
            nw = keep
        k = K[i]
        if k == 0:
            ask = P[i]; az = V[i]
        elif k == 1:
            bid = P[i]; bs = V[i]
        elif k == 2:
            m = t // 600000000
            p = P[i]
            if m != lastm:
                lastm = m; r += 1
                meta[r, 0] = m; meta[r, 1] = t - m * 600000000; meta[r, 2] = p; meta[r, 3] = V[i]; meta[r, 4] = p; meta[r, 5] = p; meta[r, 6] = p; meta[r, 7] = p; meta[r, 8] = 0
                snap[r, 0] = bid; snap[r, 1] = bs; snap[r, 2] = ask; snap[r, 3] = az
                for q in range(nft):
                    wT[nw] = t + FT[q]; wR[nw] = r; wA[nw] = 4 * (1 + q); nw += 1
                sec = (t + 9999999) // 10000000 * 10000000
                for q in range(nfs):
                    wT[nw] = sec + FS[q]; wR[nw] = r; wA[nw] = 4 * (1 + nft + q); nw += 1
            if p > meta[r, 5]: meta[r, 5] = p
            if p < meta[r, 6]: meta[r, 6] = p
            meta[r, 7] = p; meta[r, 8] += V[i]
    for q in range(nw):
        a = wA[q]; z = wR[q]
        snap[z, a] = bid; snap[z, a + 1] = bs; snap[z, a + 2] = ask; snap[z, a + 3] = az
    return n, r + 1


def reduce(path, out):
    K, T, P, V = read(path)
    day = dt.datetime.strptime(str(path).split("/")[-1][:8], "%Y%m%d").replace(tzinfo=dt.timezone.utc)
    d0 = int(day.timestamp()) * TPS
    meta = np.zeros((1500, 9), np.int64); snap = np.zeros((1500, 4 * (1 + len(FROM_TRADE) + len(FROM_SECOND))), np.int64)
    n, r = lines(K, T, P, V, d0 - 3600 * TPS, d0 + 23 * 3600 * TPS, FROM_TRADE, FROM_SECOND, meta, snap)
    with open(out, "w", newline="") as f:
        for i in range(r):
            m = dt.datetime(1970, 1, 1) + dt.timedelta(minutes=int(meta[i, 0]))
            f.write(m.strftime("%Y%m%d%H%M") + ";" + ";".join(map(str, meta[i, 1:])) + ";" + ";".join(map(str, snap[i])) + "\r\n")
    return n, r


if __name__ == "__main__":
    print(sys.argv[1], *reduce(sys.argv[1], sys.argv[2]))
