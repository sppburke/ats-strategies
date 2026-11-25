"""Fixed readings of the Strategy 159 post and the publisher's open Strategy 90 source.

The oracle supplies scoring and, in separate conditional passes, the imposed trade history.
A free replay uses no oracle decisions, prices, dates of individual trades, or allocations.
"""
import csv
import json
from bisect import bisect_left
from collections import Counter, defaultdict, deque
from dataclasses import dataclass, replace
from datetime import datetime, time, timedelta
from math import ceil, floor, sqrt
from pathlib import Path

from census import DOC, KEY, oracle

DATA = Path("/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data/NQ_1min.csv")
HERE = Path(__file__).resolve().parent
WINDOW_START = datetime(2025, 11, 1)
WINDOW_END = datetime(2026, 11, 14)
START = time(2)
END = time(5)
TICK = 0.25
POINT_VALUE = 20
FAST, SLOW, ATR_PERIOD, RSI_PERIOD, BB_PERIOD = 20, 50, 14, 14, 73
BREAKOUT = 9
BB_MULT = 20.0
SLOPE = 0.2
VOLATILITY = 18.0
OVERSOLD, OVERBOUGHT = 20, 80
PREDICTIVE = 13.0
STOP_TREND, STOP_RANGE = 5.0, 5.0
BASE_SIZE, MAX_SIZE, MIXED_SIZE, PERF_LOOKBACK = 1, 3, 0.5, 36
RANGE_SIZE, TIGHT_STOP, SHORT_TARGET, DEAD_ZONE = 0.5, 3.0, 0.5, 0.3
TREND_WEIGHT, CONFIRM, BULL_RSI, BEAR_RSI = 0.60, 5, 65, 35
MARKET_NAMES = {1: "Sell", -1: "Buy to cover"}
BULL, BEAR, RANGE, MIXED = 1, -1, 0, 2


@dataclass(frozen=True)
class Reading:
    name: str
    regime: str = "weighted"
    lag: str = "archive"
    confirmation_bars: int = CONFIRM
    state_hours: str = "all"
    end_inclusive: bool = False
    band: float = BB_MULT
    breakout_prior: bool = False
    stop: str = "archive"
    target: str = "archive"
    refresh: bool = True
    exit_signal: str = "any"
    reversals: bool = True
    history: str = "closed"
    filing: str = "archive"
    weight_context: str = "current"
    predictive_zone: str = "archive"
    reactive_band: float = 0.0
    seed_at_from: bool = True
    mixed_gate: str = "bounded"
    range_method: str = "archive"
    market_exit: str = "archive"


# Initial alternatives defined by open-source versus post wording. Variants retain the
# other open-source details so the effect of each change can be seen independently.
ARCHIVE = Reading("A Archive + 02:00 <= t < 05:00")
READINGS = [
    ARCHIVE,
    replace(ARCHIVE, name="B Regime state updates only inside entry window", state_hours="window"),
    replace(ARCHIVE, name="C 05:00 eligible for new orders", end_inclusive=True),
    replace(ARCHIVE, name="D Breakout excludes current bar", breakout_prior=True),
    replace(ARCHIVE, name="E Raw classifier slopes as written in Strategy 90", regime="raw"),
    replace(ARCHIVE, name="F Post classifier with price-point slopes and prior breakout",
            regime="post", breakout_prior=True),
    replace(ARCHIVE, name="G BBStdDev in tenths (2 standard deviations)", band=BB_MULT / 10.0),
    replace(ARCHIVE, name="H Consecutive confirmation of tentative regime", lag="consecutive"),
    replace(ARCHIVE, name="I Immediate tentative regime", lag="none"),
    replace(ARCHIVE, name="J Signal-close range stop uses panel ATR multiplier", stop="signal"),
    replace(ARCHIVE, name="K Signal orders retain initial stop and target", refresh=False),
    replace(ARCHIVE, name="L Exit only on allocated opposite order", exit_signal="allocated"),
    replace(ARCHIVE, name="M Wait for flat before placing opposite entry", reversals=False),
    replace(ARCHIVE, name="N No closed-trade history updates", history="none"),
    replace(ARCHIVE, name="O Preserve pre-window indicator warm-up", seed_at_from=False),
    replace(ARCHIVE, name="P Range target at middle band", target="middle"),
    replace(ARCHIVE, name="Q Raw classifier, prior breakout, bands in tenths",
            regime="raw", breakout_prior=True, band=BB_MULT / 10.0),
    replace(ARCHIVE, name="R Archive history recorded one trade late", history="prior"),
    replace(ARCHIVE, name="S Post classifier with ranges allowed and bands in tenths",
            regime="post", breakout_prior=True, band=BB_MULT / 10.0),
    replace(ARCHIVE, name="T Stop anchored to fill at initial ATR", stop="fill"),
    replace(ARCHIVE, name="U Bands in tenths, Mixed permits RSI extremes, middle target",
            band=BB_MULT / 10, mixed_gate="all", target="middle"),
    replace(ARCHIVE, name="V U with window-only state updates",
            band=BB_MULT / 10, mixed_gate="all", target="middle", state_hours="window"),
    replace(ARCHIVE, name="W Bands in tenths and middle target",
            band=BB_MULT / 10, target="middle"),
    replace(ARCHIVE, name="X U uses band and RSI for extremes; predictive tail inside 20..80",
            band=BB_MULT / 10, mixed_gate="all", target="middle", range_method="split"),
    replace(ARCHIVE, name="Y X with window-only state updates",
            band=BB_MULT / 10, mixed_gate="all", target="middle", range_method="split",
            state_hours="window"),
    replace(ARCHIVE, name="Z X with fixed initial levels and panel range stop",
            band=BB_MULT / 10, mixed_gate="all", target="middle", range_method="split",
            stop="signal", refresh=False),
    replace(ARCHIVE, name="AA X with unweighted history",
            band=BB_MULT / 10, mixed_gate="all", target="middle", range_method="split",
            history="none"),
    replace(ARCHIVE, name="AB X with regime changes also flattening positions",
            band=BB_MULT / 10, mixed_gate="all", target="middle", range_method="split",
            market_exit="regime"),
    replace(ARCHIVE, name="AC U without refreshing levels",
            band=BB_MULT / 10, mixed_gate="all", target="middle", refresh=False),
    replace(ARCHIVE, name="AD U with panel range stop",
            band=BB_MULT / 10, mixed_gate="all", target="middle", stop="signal"),
    replace(ARCHIVE, name="AE X with range signals in Range and Mixed",
            band=BB_MULT / 10, mixed_gate="all", target="middle", range_method="parallel"),
    replace(ARCHIVE, name="AF U with extreme RSI assigned Range, normal RSI assigned Mixed",
            band=BB_MULT / 10, mixed_gate="all", target="middle", regime="inverted"),
]

FIXED = replace(ARCHIVE, name="AG V with fixed middle target and signal-close stops",
                band=BB_MULT / 10, mixed_gate="all", target="middle", state_hours="window",
                refresh=False, stop="signal")
THREE = replace(FIXED, name="AH AG with the source's previous three-bar confirmation",
                confirmation_bars=3)
READINGS.extend([
    FIXED,
    THREE,
    replace(THREE, name="AI AH with state updated outside the window", state_hours="all"),
    replace(THREE, name="AJ AH with only allocated signals closing trades", exit_signal="allocated"),
    replace(THREE, name="AK AH with continuously refreshed levels", refresh=True),
    replace(FIXED, name="AL AG with levels refreshed on repeated signals", refresh=True),
    replace(FIXED, name="AM AG with all-hours state", state_hours="all"),
    replace(FIXED, name="AN AG uses source band-anchored stop with the literal width",
            stop="wide_archive"),
    replace(THREE, name="AO AH with both signals permitted in Range and Mixed", range_method="parallel"),
    replace(THREE, name="AP AH needs the band test at outright RSI extremes", range_method="split"),
    replace(THREE, name="AQ AH with fixed 50/50 weights", history="none"),
    replace(THREE, name="AR AH records the previous closed result", history="prior"),
    replace(THREE, name="AS AH uses strictly consecutive confirmation", lag="consecutive"),
    replace(FIXED, name="AT AG with strictly consecutive confirmation", lag="consecutive"),
    replace(THREE, name="AU AH with 05:00 as an eligible bar", end_inclusive=True),
    replace(FIXED, name="AV AG uses prior highs and lows for breakouts", breakout_prior=True),
    replace(THREE, name="AW AH with regime changes also flattening positions", market_exit="regime"),
    replace(THREE, name="AX AH allows entries only once flat", reversals=False),
    replace(THREE, name="AY AH anchors the ATR stop to the entry fill", stop="fill"),
    replace(THREE, name="AZ AH with paired signals required for a market exit", exit_signal="both"),
])

REFRESH = replace(THREE, name="AK AH with continuously refreshed levels", refresh=True)
READINGS.extend([
    replace(REFRESH, name="BA AK performance uses the last 36 trades across all four buckets",
            history="global"),
    replace(REFRESH, name="BB AK files Mixed trades under Range in both playbooks", filing="mixed_range"),
    replace(REFRESH, name="BC AK files Mixed trades under Trending in both playbooks",
            filing="mixed_trending"),
    replace(REFRESH, name="BD AK files both playbooks by signal family", filing="family"),
    replace(REFRESH, name="BE AK files by regime at market exit", filing="exit"),
    replace(REFRESH, name="BF AK uses one profit factor per playbook across all regimes",
            weight_context="all"),
    replace(REFRESH, name="BG AK files a same-bar reversal under the new order",
            filing="reversal"),
    replace(REFRESH, name="BH AK only files exits with a flat interval before the next entry",
            history="flat_only"),
    replace(REFRESH, name="BI AK uses a raw-regime context for weights", weight_context="raw"),
    replace(REFRESH, name="BJ AK uses a raw-regime context for filing", filing="raw"),
    replace(REFRESH, name="BK AK uses raw-regime contexts for weights and filing",
            weight_context="raw", filing="raw"),
    replace(REFRESH, name="BL AK uses the literal source band width for the stop",
            stop="wide_archive"),
])

REVERSAL = replace(REFRESH, filing="reversal")
LITERAL = replace(REVERSAL, band=BB_MULT, predictive_zone="none")
READINGS.extend([
    replace(REVERSAL, name="BM BG uses literal bands for reactive range alerts",
            reactive_band=BB_MULT),
    replace(LITERAL, name="BN BG uses literal bands and bypasses the zone for predictive range"),
    replace(LITERAL, name="BO BN files P&L under the latest entry submission", filing="latest"),
    replace(REVERSAL, name="BP BG files P&L under the latest entry submission", filing="latest"),
    replace(LITERAL, name="BQ BN uses per-playbook profit factors", weight_context="all"),
    replace(LITERAL, name="BR BN uses the prior nine highs and lows for trend breakouts",
            breakout_prior=True),
    replace(LITERAL, name="BS BN uses the band midpoint as the only predictive price filter",
            predictive_zone="middle"),
    replace(LITERAL, name="BT BN preserves actual entry attribution", filing="archive"),
    replace(LITERAL, name="BU BN files P&L under the latest submission and uses band-edge range stops",
            filing="latest", stop="wide_archive"),
    replace(REVERSAL, name="BV BG divides the dead zone by ten for predictive alerts only",
            band=BB_MULT, predictive_zone="tenths"),
    replace(LITERAL, name="BW BN uses alternative filing under latest submission and global window",
            filing="latest", history="global"),
    replace(LITERAL, name="BX BN uses latest submission with raw regime selected for weighting",
            filing="latest", weight_context="raw"),
])


def parse_bars():
    """Five-minute end labels. Typical sessions end at 16:00, early closes at last bar."""
    rows = []
    with DATA.open() as source:
        reader = csv.reader(source)
        next(reader)
        for stamp, op, hi, lo, close, _ in reader:
            t = datetime.fromisoformat(stamp)
            if t >= WINDOW_END:
                break
            bucket = t + timedelta(minutes=(-t.minute) % 5)
            op, hi, lo, close = map(float, (op, hi, lo, close))
            if rows and rows[-1][0] == bucket:
                bar = rows[-1]
                bar[2], bar[3], bar[4] = max(bar[2], hi), min(bar[3], lo), close
                bar[5] = t
            else:
                rows.append([bucket, op, hi, lo, close, t])
    # End-labeled exchange sessions run 17:00 to 16:00 Central. Any capped bar
    # uses the final observed minute on early-close days. Standard 16:00 already fits.
    for j, row in enumerate(rows[:-1]):
        if row[0].hour < 16 and rows[j + 1][0].hour >= 17 and row[0] < rows[j + 1][0]:
            row[0] = row[5]
    return [tuple(row[:5]) for row in rows]


def indicators(bars):
    """NT EMA, ATR, default RSI (RSI.Avg is unused), MACD/Avg and population StdDev."""
    fast = slow = atr = rising = falling = mac_fast = mac_slow = mac_avg = 0.0
    total = squares = 0.0
    series = []
    for i, (_, o, h, low, close) in enumerate(bars):
        prev_close = bars[i - 1][4] if i else close
        prev_fast, prev_slow = fast, slow
        fast = 2 / (1 + FAST) * close + (1 - 2 / (1 + FAST)) * fast if i else close
        slow = 2 / (1 + SLOW) * close + (1 - 2 / (1 + SLOW)) * slow if i else close
        tr = max(h - low, abs(h - prev_close), abs(low - prev_close))
        n = min(i + 1, ATR_PERIOD)
        atr = ((n - 1) * atr + tr) / n
        gain, loss = max(0.0, close - prev_close), max(0.0, prev_close - close)
        n = min(i + 1, RSI_PERIOD)
        rising = ((n - 1) * rising + gain) / n
        falling = ((n - 1) * falling + loss) / n
        rsi = 100 - 100 / (1 + rising / falling) if falling else 100
        mac_fast = 2 / 13 * close + (1 - 2 / 13) * mac_fast if i else close
        mac_slow = 2 / 27 * close + (1 - 2 / 27) * mac_slow if i else close
        macd = mac_fast - mac_slow
        mac_avg = 2 / 10 * macd + (1 - 2 / 10) * mac_avg
        total += close
        squares += close * close
        if i >= BB_PERIOD:
            leaving = bars[i - BB_PERIOD][4]
            total -= leaving
            squares -= leaving * leaving
        n = min(i + 1, BB_PERIOD)
        mid = total / n
        stdev = sqrt(max(0, squares / n - mid * mid))
        hi, lo = -float("inf"), float("inf")
        for k in range(max(0, i - BREAKOUT), i):
            hi = max(hi, bars[k][2])
            lo = min(lo, bars[k][3])
        series.append((close, fast, slow, fast - prev_fast, slow - prev_slow,
                       atr, rsi, macd, mac_avg, mid, stdev, hi, lo, max(hi, h), min(lo, low)))
    return series


def profit_factor(ledger):
    if not ledger:
        return 1.0
    gains = sum(x for x in ledger if x > 0)
    losses = -sum(x for x in ledger if x < 0)
    return gains / losses if losses else (10.0 if gains else 1.0)


class Rule:
    def __init__(self, readings):
        self.cfg = readings
        self.regime = BULL             # C# default for the first member of the enum
        self.confirmed = MIXED
        self.challenger = MIXED
        self.confirmation = 0
        self.weight = 0.5
        self.ledger = defaultdict(lambda: deque(maxlen=PERF_LOOKBACK))
        self.prior_trade = None
        self.factors = defaultdict(lambda: 1.0)
        self.outcomes = deque(maxlen=PERF_LOOKBACK)
        self.playbook_factors = {True: 1.0, False: 1.0}
        self.raw = MIXED
        self.latest = None

    def filing_context(self):
        return self.raw if self.cfg.filing == "raw" else self.regime

    def record(self, signal, regime, pnl, next_signal=None, next_regime=None):
        if self.cfg.history == "none" or (self.cfg.history == "flat_only" and next_signal):
            return
        if self.cfg.history == "prior":
            previous, self.prior_trade = self.prior_trade, (pnl,)
            if previous is None:
                return
            pnl = previous[0]
        if self.cfg.filing == "latest" and self.latest is not None:
            signal, regime = self.latest
        if self.cfg.filing == "reversal" and next_signal:
            signal, regime = next_signal, next_regime
        if self.cfg.filing == "exit":
            regime = self.regime
        trend = signal.startswith("Trend")
        context = regime in (BULL, BEAR) if trend else regime != RANGE
        if regime == MIXED and self.cfg.filing in ("mixed_trending", "mixed_range"):
            context = self.cfg.filing == "mixed_trending"
        elif self.cfg.filing == "family":
            context = trend
        self.outcomes.append((trend, context, pnl))
        self.ledger[trend, context].append(pnl)
        if self.cfg.history == "global":
            for group in self.ledger:
                self.factors[group] = profit_factor([profit for t, c, profit in self.outcomes if (t, c) == group])
        else:
            self.factors[trend, context] = profit_factor(self.ledger[trend, context])
        if self.cfg.weight_context == "all":
            self.playbook_factors[trend] = profit_factor(
                [profit for t, _, profit in self.outcomes if t == trend])

    def raw_regime(self, feature, normalized):
        c, fast, slow, df, ds, atr, rsi, _, _, mid, sd, *_ = feature
        if normalized:
            df, ds = df / POINT_VALUE, ds / POINT_VALUE
        if fast > slow and df > SLOPE and ds > 0:
            return BULL
        if fast < slow and df < -SLOPE and ds < 0:
            return BEAR
        if (abs(ds) < SLOPE / 2 and abs(df) < SLOPE and atr < VOLATILITY
                and abs(c - mid) < self.cfg.band * sd and OVERSOLD < rsi < OVERBOUGHT):
            return RANGE
        return MIXED

    def update_regime(self, feature):
        rsi = feature[6]
        if self.cfg.weight_context == "raw" or self.cfg.filing == "raw":
            self.raw = self.raw_regime(feature, normalized=True)
        context = self.raw if self.cfg.weight_context == "raw" else self.regime
        if self.cfg.weight_context == "all":
            tpf, rpf = (self.playbook_factors[trend] for trend in (True, False))
        elif context in (BULL, BEAR, RANGE):
            tpf, rpf = (self.factors[trend, context != RANGE] for trend in (True, False))
        else:
            tpf, rpf = ((self.factors[trend, True] +
                         self.factors[trend, False]) / 2 for trend in (True, False))
        tpf, rpf = tpf or 0.1, rpf or 0.1
        self.weight = tpf / (tpf + rpf)

        if self.cfg.regime in ("raw", "post"):
            self.regime = self.raw_regime(feature, normalized=self.cfg.regime == "raw")
            return

        tentative = (BULL if self.weight > TREND_WEIGHT and rsi > BULL_RSI else
                     BEAR if self.weight > TREND_WEIGHT and rsi < BEAR_RSI else
                     RANGE if OVERSOLD < rsi < OVERBOUGHT else MIXED)
        if self.cfg.regime == "inverted" and tentative in (RANGE, MIXED):
            tentative = MIXED if tentative == RANGE else RANGE
        if self.cfg.lag == "none":
            self.regime = tentative
            return
        if self.cfg.lag == "consecutive":
            if tentative != self.challenger:
                self.challenger, self.confirmation = tentative, 0
            self.confirmation += 1
            if self.confirmation >= self.cfg.confirmation_bars:
                self.confirmed = tentative
        elif tentative == self.confirmed:
            self.confirmation += 1
        elif self.confirmation >= self.cfg.confirmation_bars:
            self.confirmed, self.confirmation = tentative, 1
        else:
            self.confirmation += 1
        self.regime = self.confirmed

    def process(self, stamp, feature):
        eligible = START <= stamp.time() < END or self.cfg.end_inclusive and stamp.time() == END
        old_regime = self.regime
        if eligible or self.cfg.state_hours == "all":
            self.update_regime(feature)
        if not eligible:
            return (), (), stamp.time() >= END

        c, fast, slow, _, _, atr, rsi, macd, mac_avg, mid, sd, ph, pl, h, low = feature
        width = (self.cfg.reactive_band or self.cfg.band) * sd
        upper, lower = mid + width, mid - width
        outside_zone = abs(c - mid) > DEAD_ZONE * self.cfg.band * sd
        mac_bull = macd > 0 and macd > mac_avg
        mac_bear = macd < 0 and macd < mac_avg
        extreme_long, extreme_short = rsi < OVERSOLD, rsi > OVERBOUGHT
        trend = range_side = 0
        if self.regime == BULL and rsi < 90 and c > (ph if self.cfg.breakout_prior else h) and mac_bull:
            trend = 1
        elif self.regime == BEAR and rsi > 10 and c < (pl if self.cfg.breakout_prior else low) and mac_bear:
            trend = -1
        elif self.regime == RANGE and outside_zone:
            if extreme_long and c <= lower:
                range_side = 1
            elif extreme_short and c >= upper:
                range_side = -1
        elif (self.regime == MIXED and PREDICTIVE > 10 and
              (self.cfg.mixed_gate == "all" or OVERSOLD < rsi < OVERBOUGHT)):
            if fast > slow and c > fast and mac_bull:
                trend = 1
            elif fast < slow and c < fast and mac_bear:
                trend = -1
            zone = outside_zone or self.cfg.predictive_zone in ("none", "middle")
            if self.cfg.predictive_zone == "tenths":
                zone = abs(c - mid) > DEAD_ZONE * self.cfg.band * sd / 10
            if zone:
                if ((extreme_long and (self.cfg.range_method == "archive" or c <= lower))
                    or (not extreme_long and c < mid and rsi < OVERSOLD + 10)):
                    range_side = 1
                elif ((extreme_short and (self.cfg.range_method == "archive" or c >= upper))
                      or (not extreme_short and c > mid and rsi > OVERBOUGHT - 10)):
                    range_side = -1
            if self.cfg.predictive_zone == "middle" and (c - mid) * range_side >= 0:
                range_side = 0

        if self.cfg.range_method == "parallel":
            if extreme_long and c <= lower:
                range_side = 1
            elif extreme_short and c >= upper:
                range_side = -1
        scale = (0.5 if atr > VOLATILITY else 1.0) * (0.5 if rsi > 90 or rsi < 10 else 1.0)
        regime_scale = MIXED_SIZE if self.regime == MIXED else RANGE_SIZE if self.regime == RANGE else 1.0
        size = min(MAX_SIZE, max(1, int(ceil(BASE_SIZE * regime_scale) * scale)))
        trend_size = round(size * self.weight) if trend and range_side else size if trend else 0
        approved = []
        if trend and trend_size:
            approved.append((("TrendLong" if trend == 1 else "TrendShort"), trend, trend_size))
        if range_side and size > trend_size:
            approved.append((("RangeLong" if range_side == 1 else "RangeShort"), range_side, size - trend_size))
        alerts = tuple(x for x in (trend, range_side) if x)
        if approved:
            self.latest = approved[-1][0], self.filing_context()
        changed = self.cfg.market_exit == "regime" and old_regime != self.regime
        return alerts, tuple(approved), changed


def round_tick(price):
    return floor(price / TICK + 0.5) * TICK


def levels(cfg, signal, side, feat, price=None):
    close, _, _, _, _, atr, _, _, _, mid, sd, *_ = feat
    if signal.startswith("Trend"):
        base = price if cfg.stop == "fill" and price is not None else close
        return round_tick(base - side * STOP_TREND * atr), None
    if cfg.stop in ("archive", "wide_archive"):
        width = BB_MULT if cfg.stop == "wide_archive" else cfg.band
        stop = mid - side * (width * sd + TIGHT_STOP * atr)
    else:
        base = price if cfg.stop == "fill" and price is not None else close
        stop = base - side * STOP_RANGE * atr
    target = mid if cfg.target == "middle" else mid + side * SHORT_TARGET * cfg.band * sd
    return round_tick(stop), round_tick(target)


def protective_fill(side, stop, target, bar):
    _, op, hi, lo, _ = bar
    if side == 1:
        if lo <= stop:
            return min(op, stop), "Stop loss"
        if target is not None and hi > target:  # IsFillLimitOnTouch = false
            return max(op, target), "Profit target"
    else:
        if hi >= stop:
            return max(op, stop), "Stop loss"
        if target is not None and lo < target:
            return min(op, target), "Profit target"
    return None


def actions(cfg, pos, schedule):
    alerts, approved, flatten = schedule
    current_side = pos["side"] if pos else 0
    if cfg.exit_signal == "allocated":
        alerts = tuple(order[1] for order in approved)
    exit_alert = -current_side in alerts
    if cfg.exit_signal == "both":
        exit_alert = exit_alert and current_side in alerts
    exit_market = bool(current_side and (flatten or exit_alert))
    # Managed order submission allows an opposite entry when simultaneously issuing Exit*.
    # It ignores same-side entries at the per-direction limit, without ignoring Set* calls.
    fresh = next((order for order in approved
                  if order[1] != current_side and (not pos or cfg.reversals)), None)
    revise = next((order for order in approved if pos and order[0] == pos["es"]), None)
    return exit_market, fresh, revise


def session_ends(bars, j):
    return j + 1 == len(bars) or (
        bars[j][0].hour < 17 <= bars[j + 1][0].hour
        and bars[j + 1][0] - bars[j][0] > timedelta(minutes=5)
    )


def simulate(cfg, bars, feats, start, rule=None):
    rule = rule if rule is not None else Rule(cfg)
    pos = pending = None
    exit_market = False
    rows = []

    def close(j, price, label, reversal=None):
        rows.append(dict(pos, x=bars[j][0], xp=price, xs=label,
                         pnl=pos["side"] * (price - pos["ep"]) * pos["qty"] * POINT_VALUE))
        next_signal, next_regime = (reversal[0][0], reversal[1]) if reversal else (None, None)
        rule.record(pos["es"], pos["regime"], rows[-1]["pnl"], next_signal, next_regime)

    for j in range(max(start, SLOW, BB_PERIOD, BREAKOUT), len(bars)):
        stamp, op, _, _, close_price = bars[j]
        if pos and exit_market:
            close(j, op, MARKET_NAMES[pos["side"]], pending)
            pos = None
        if pending:
            order, regime = pending
            signal, side, size = order
            if pos:
                close(j, op, MARKET_NAMES[pos["side"]], pending)
            stop, target = levels(cfg, signal, side, feats[j - 1], op)
            pos = dict(e=stamp, ep=op, side=side, es=signal, qty=size,
                       regime=regime, stop=stop, target=target)
            pending = None
        if pos:
            fill = protective_fill(pos["side"], pos["stop"], pos["target"], bars[j])
            if fill:
                close(j, *fill)
                pos = None
        exit_market, fresh, revise = actions(cfg, pos, rule.process(stamp, feats[j]))
        if revise and cfg.refresh:
            pos["stop"], pos["target"] = levels(cfg, pos["es"], pos["side"], feats[j], pos["ep"])
        if session_ends(bars, j):
            if pos:
                close(j, close_price, "Exit on session close")
                pos = None
            exit_market = False
        elif fresh:
            pending = fresh, rule.filing_context()
    return rows


def conditioned_schedule(cfg, bars, feats, indexes, observed, start):
    """File actual closed results within the hypothesized source's regime and callback timing."""
    exits = defaultdict(list)
    for trade, following in zip(observed, observed[1:] + [None]):
        reversal = following if following and following["e"] == trade["x"] else None
        exits[indexes[trade["x"]]].append((trade, reversal))
    rule, schedules, contexts = Rule(cfg), [None] * len(bars), [None] * len(bars)
    for j in range(max(start, SLOW, BB_PERIOD, BREAKOUT), len(bars)):
        for trade, reversal in exits[j]:
            signal = indexes[trade["e"]] - 1
            if contexts[signal] is not None:
                rule.record(trade["es"], contexts[signal], trade["pnl"],
                            reversal["es"] if reversal else None, contexts[j - 1])
        schedules[j] = rule.process(bars[j][0], feats[j])
        contexts[j] = rule.filing_context()
    return schedules


def entry_tests(cfg, bars, idx, trades, schedule, start):
    """Next entry after each exit, with the old position available on a reversal-signal bar."""
    hits, hits_signal = 0, 0
    details = []
    for old, expected in zip([None] + trades[:-1], trades):
        goal = idx[expected["e"]]
        j = idx[old["x"]] if old else max(start, SLOW, BB_PERIOD, BREAKOUT)
        if old and old["xs"] in MARKET_NAMES.values():
            j -= 1
        predicted = None
        while j < goal:
            old_pos = old if old and j < idx[old["x"]] else None
            _, order, _ = actions(cfg, old_pos, schedule[j])
            if order:
                predicted = bars[j + 1][0], order[1], order[0], order[2]
                break
            j += 1
        wanted = expected["e"], expected["side"], expected["es"], expected["qty"]
        hits += predicted is not None and predicted[:2] == wanted[:2]
        hits_signal += predicted == wanted
        details.append((expected["n"], wanted, predicted))
    return hits, hits_signal, details


def exit_tests(cfg, bars, feats, idx, trades, schedule):
    """Start from each observed entry and require the first model exit, not a fit at its stamp."""
    details = []
    for trade in trades:
        signal_idx = idx[trade["e"]] - 1
        stop, target = levels(cfg, trade["es"], trade["side"], feats[signal_idx], trade["ep"])
        pending, predicted = False, None
        goal = idx[trade["x"]]
        for j in range(signal_idx + 1, goal + 1):
            bar = bars[j]
            if pending:
                predicted = bar[0], bar[1], MARKET_NAMES[trade["side"]]
                break
            fill = protective_fill(trade["side"], stop, target, bar)
            if fill:
                predicted = (bar[0], *fill)
                break
            if session_ends(bars, j):
                predicted = bar[0], bar[4], "Exit on session close"
                break
            market, new, revise = actions(cfg, trade, schedule[j])
            pending = market or new is not None
            if revise and cfg.refresh:
                stop, target = levels(cfg, trade["es"], trade["side"], feats[j], trade["ep"])
        wanted = trade["x"], trade["xp"], trade["xs"]
        details.append((trade["n"], wanted, predicted))
    exact = sum(w == p for _, w, p in details)
    stamps = sum(p is not None and (w[0], w[2]) == (p[0], p[2]) for _, w, p in details)
    return exact, stamps, details


def free_metrics(sim, observed):
    lookup = lambda rows: {(t["e"], t["side"]): t for t in rows}
    ref, cand = lookup(observed), lookup(sim)
    shared = set(ref) & set(cand)
    fields = ("es", "qty", "ep", "x", "xp", "xs")
    matched = {e for e in shared if all(ref[e][k] == cand[e][k] for k in fields)}
    return dict(n=len(sim), shared=len(shared), identical=len(matched),
                pnl=sum(r["pnl"] for r in sim),
                missing=sorted(set(ref) - set(cand)), extra=sorted(set(cand) - set(ref)),
                mismatched=sorted(shared - matched))


def main():
    bars = parse_bars()
    start = bisect_left([b[0] for b in bars], WINDOW_START)
    # Test both indicator histories. Trading and performance memory start at requested From.
    full_features = indicators(bars)
    features = [None] * start + indicators(bars[start:])
    idx = {row[0]: k for k, row in enumerate(bars)}
    print(f"Local bar coverage: {bars[0][0]} through {bars[-1][0]} ({len(bars)} bars)")
    print(f"Primary oracle entries in local file: {sum(t['e'] in idx for t in oracle(DOC))}/{len(oracle(DOC))}")
    observed = oracle(KEY)
    n = len(observed)
    print(f"Secondary observed: {n} trades, cash before costs ${sum(t['pnl'] for t in observed):,.2f}")
    print("Exact entry/exit timestamp bars:", sum(t["e"] in idx and t["x"] in idx for t in observed), "/", n)
    market = [t for t in observed if t["xs"] in MARKET_NAMES.values()]
    print("Market entry open delta in ticks:",
          dict(sorted(Counter(round((t["ep"] - bars[idx[t["e"]]][1]) / TICK) for t in observed).items())))
    print("Market exit open delta in ticks:",
          dict(sorted(Counter(round((t["xp"] - bars[idx[t["x"]]][1]) / TICK) for t in market).items())))
    print("Reading | Conditional entries stamp+side / also signal+qty | Conditional exits exact / stamp+name |"
          " Free trades, shared, identical, P&L")
    results, detail = [], {}
    for cfg in READINGS:
        feat = features if cfg.seed_at_from else full_features
        # A clean From-date series requires the same 73-bar guard as Strategy 90.
        first = start + max(SLOW, BB_PERIOD, BREAKOUT)
        schedule = conditioned_schedule(cfg, bars, feat, idx, observed, first)
        eh, es, e_details = entry_tests(cfg, bars, idx, observed, schedule, first)
        xh, xs, x_details = exit_tests(cfg, bars, feat, idx, observed, schedule)
        sim = simulate(cfg, bars, feat, first)
        score = free_metrics(sim, observed)
        print(f"{cfg.name} | {eh}/{n}, {es}/{n} | {xh}/{n}, {xs}/{n} | "
              f"{score['n']}, {score['shared']}, {score['identical']}, ${score['pnl']:,.2f}")
        results.append(dict(reading=cfg.name, config=vars(cfg), entry=eh, entry_full=es, exit=xh,
                            exit_stamp_name=xs, free={k: score[k] for k in ("n", "shared", "identical", "pnl")}))
        detail[cfg.name] = dict(entry=e_details, exit=x_details, free=score, simulated=sim)
    (HERE / "scores.json").write_text(json.dumps(results, indent=2) + "\n")
    (HERE / "replay_details.json").write_text(json.dumps(detail, default=str, indent=1) + "\n")


if __name__ == "__main__":
    main()
