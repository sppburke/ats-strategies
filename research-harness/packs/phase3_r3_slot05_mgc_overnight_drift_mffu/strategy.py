"""Buy the Asian and London liquidity windows after a weak start to the MGC session."""

import numpy as np

from harness.data import BarGrid
from harness.instruments import InstrumentSpec, load_calendar


# Session minutes from 17:00 Chicago. Decisions use the closed bar, fills use the next open.
WINDOWS = ((1, 180, 270), (2, 540, 630))
EARLY_END = WINDOWS[0][1]
CALENDAR = load_calendar("cme_comex_metals")
BUSINESS_DAYS = np.busdaycalendar(holidays=sorted(CALENDAR.full_holidays))


def _prior_mean(values, n):
    """Mean over the last n valid observations, strictly excluding today's observation."""
    valid = np.isfinite(values)
    total = np.r_[0., values[valid].cumsum()]
    before = valid.cumsum() - valid
    out = np.full(len(values), np.nan)
    idx = before[before >= n]
    out[before >= n] = (total[idx] - total[idx - n]) / n
    return out


def generate_events(grid: BarGrid, instrument: InstrumentSpec, params: dict) -> np.ndarray:
    """Freeze the overnight signal and stop at 20:00. No second bet on a missing London bar."""
    lookback = params["lookback"]
    floor, ceiling = params["stop_min"], params["stop_max"]
    if (not all(isinstance(x, int) for x in (floor, ceiling, lookback))
            or not (40 <= floor <= ceiling <= 85 and lookback > 0 and params["stop_frac"] > 0)):
        raise ValueError("Expected a positive lookback and stop fraction, with integer stops in [40, 85]")

    # A missing session must not turn a stale close into today's reference.
    days = grid.days.astype("datetime64[D]")
    previous = np.full(len(days), np.nan)
    consecutive = np.busday_count(days[:-1], days[1:], busdaycal=BUSINESS_DAYS) == 1
    end_close = grid.C[np.arange(len(days)), grid.session_end]
    previous[1:] = np.where(consecutive, end_close[:-1], np.nan)
    tick = instrument.tick_size
    move = np.rint((grid.C[:, EARLY_END] - previous) / tick)
    drift = _prior_mean(move, lookback)
    scale = _prior_mean(np.abs(move), lookback)

    # Use observed early highs and lows only. A partial session cannot set its own stop.
    high, low = grid.H[:, 1:EARLY_END + 1], grid.L[:, 1:EARLY_END + 1]
    span = np.full(len(days), np.nan)
    valid = np.isfinite(high).any(axis=1) & np.isfinite(low).any(axis=1) & np.isfinite(grid.C[:, EARLY_END])
    span[valid] = np.rint((np.nanmax(high[valid], axis=1) - np.nanmin(low[valid], axis=1)) / tick)
    typical = _prior_mean(span, lookback)
    stops = np.clip(np.rint(params["stop_frac"] * typical), floor, ceiling)
    admit = valid & (typical > 0) & (scale > 0) & (move <= drift - params["discount"] * scale)

    events = []
    for d in np.flatnonzero(admit):
        for sleeve, decision, exit_m in WINDOWS:
            if (exit_m <= grid.session_end[d] and np.isfinite(grid.O[d, decision])
                    and np.isfinite(grid.C[d, decision])):
                events.append((d, decision, sleeve, 1, int(stops[d]), 0, exit_m))
    # GENERIC_EVENT_COLUMNS order, including an empty tape shaped (0, 7).
    return np.asarray(events, dtype=np.int64).reshape(-1, 7)
