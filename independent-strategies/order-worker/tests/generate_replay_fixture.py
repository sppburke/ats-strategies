"""Regenerate fixtures using worked_replay.replay, which calls the original _simulate.

From the project folder: OPENBLAS_NUM_THREADS=1 nice -n 10 python3 -B tests/generate_replay_fixture.py
An optional argument names a directory containing worked_replay.py. All inputs are synthetic.
"""
import csv
import os
import sys
import tempfile
from pathlib import Path

import numpy as np


PROJECT = Path(__file__).resolve().parent.parent
WORKED = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else PROJECT.parent / "worked"


def fixture(replay, name, n, horizon, direction, exit_minute, exit_kind, forecast, realized,
            worked_share=.05, instant_share=.05, slices=1):
    # One full expiry, stable quote and no competing instrument or fast adjustment.
    minutes = len(forecast)
    slots = np.arange(minutes, dtype=np.int64)
    prices = np.full(minutes, 100.)
    zeros = np.zeros(minutes)
    forecast = np.asarray(forecast, dtype=np.float64)
    realized = np.asarray(realized, dtype=np.float64)
    available = np.minimum(forecast, realized)
    data = dict(
        slot=slots, wall_minute=slots, day=np.zeros(minutes, dtype=np.int64), mark=[100.],
        open=prices, high=prices, low=prices, close=prices, wcap=worked_share * forecast,
        wreal=worked_share * available, cap=instant_share * forecast, ireal=instant_share * available,
        local_one=zeros, j1=zeros, half_spread=zeros, stop_buffer=zeros, supported=np.ones(minutes, dtype=bool),
        ek=[0], xk=[exit_minute], direction=[direction], xkind=[exit_kind], entry=[100.], exit=[100.],
        gross_ticks=[0.], passive_room=[0.], gross_day=[0], tick=.25, tick_value=12.5, fee=0.,
        anchored=False, end_slot=[minutes - 1], close_policy=(exit_kind == 1),
    )
    result = replay(data, n, horizon, trace=True)
    if result["unresolved"].any():
        raise ValueError(f"{name} has unresolved reference events")
    expected = np.zeros(minutes, dtype=np.int64)
    for row in result["children"].itertuples(index=False):
        expected[int(row.minute)] += int(row.qty) * direction * (1 if row.leg == "entry" else -1)
    for m in range(minutes):
        signal = direction if m < exit_minute else 0
        yield (name, n, horizon, worked_share, instant_share, minutes, m, signal,
               ["Signal", "Session", "Stop"][exit_kind] if m == exit_minute else "Signal",
               int(forecast[m]), int(realized[m]), int(expected[m]), slices)


def main():
    import worked_replay
    scenarios = [
        # Both forecast and realized volume bind on different minutes. Entry expires partially
        # filled. The market exit still has inventory at its deadline and must continue.
        ("deadline", 17, 3, 1, 5, 0, [200, 80, 100, 200, 200, 60, 200, 40, 200, 200, 200, 200],
         [180, 60, 400, 200, 200, 200, 25, 400, 200, 200, 200, 200]),
        ("stop", 12, 3, -1, 4, 2, [200, 200, 200, 200, 60, 40, 200, 200, 200, 200, 200, 200],
         [200, 200, 200, 200, 40, 80, 400, 200, 200, 200, 200, 200]),
        ("clock", 13, 4, 1, 11, 1, [200] * 12, [200] * 12),
        # Entries that have not yet been sent are invalidated by a reversal to flat.
        ("earlyexit", 19, 4, -1, 2, 0, [200] * 12, [200] * 12),
        # A base NQ case where the immediate cap never binds a scheduled minute.
        ("baseNQ", 13, 3, 1, 5, 0, [2000] * 12, [1800] * 12, .03, .0075),
        # At horizon=1 the source treats a request that fits forecast instant headroom
        # as immediate. A larger parent uses the whole minute's worked headroom.
        ("oneMinuteWorked", 20, 1, 1, 5, 0, [1000] * 12, [1000] * 12, .03, .0075, 6),
        ("oneMinuteImmediate", 5, 1, -1, 5, 0, [1000] * 12, [500] * 12, .03, .0075, 6),
    ]
    destination = PROJECT / "tests" / "replay_fixture.csv"
    with destination.open("w", newline="", encoding="ascii") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("case", "quantity", "horizon", "worked_share", "instant_share", "session_minutes",
                         "minute", "signal", "reason", "forecast", "realized", "expected_signed_child", "slices"))
        for case in scenarios:
            writer.writerows(fixture(worked_replay.replay, *case))
    print(f"Wrote {sum(len(c[6]) for c in scenarios)} minutes in {len(scenarios)} scenarios from {WORKED / 'worked_replay.py'}")


if __name__ == "__main__":
    sys.path.insert(0, str(WORKED))
    # The original module has @njit(cache=True). Keep third-party caches inside this folder.
    with tempfile.TemporaryDirectory(dir=PROJECT) as cache:
        os.environ["NUMBA_CACHE_DIR"] = cache
        os.environ["TMPDIR"] = cache
        tempfile.tempdir = cache
        main()
