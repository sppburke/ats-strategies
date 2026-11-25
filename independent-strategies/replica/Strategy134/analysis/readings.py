"""Fixed readings of Swing(5), bounce/rejection names and Enhanced time wrapper."""

from common import SWING_STRENGTH

# Levels are described in the archived standard @Swing.cs, lines 129–202,
# 340–368. Wicks across/candle close back follows open WyckoffStrategy.cs:74–91.
# Volume filter uses that file's documented SMA(20) and default multiplier 1.5.
# A rejection may have begun on the inside (open or previous close), or may
# require candle direction. Equality tests distinguish a touch or failed close.
ENTRY = {
    'E01': 'Wick strictly through last confirmed swing, close strictly back inside',
    'E02': 'Wick touches or passes last confirmed swing, close strictly back inside',
    'E03': 'Wick strictly through last confirmed swing, close touches or returns inside',
    'E04': 'E01 plus bullish long / bearish short candle body',
    'E05': 'E01 plus candle open at or inside tested swing',
    'E06': 'E01 plus previous candle close at or inside tested swing',
    'E07': 'E01 plus open Wyckoff high-volume test (Volume > SMA(20) × 1.5)',
    'E08': 'E01 against swing as known one bar ago',
    'E09': 'E01 against previously unbroken swing plot level',
    'E10': 'Close crosses back inside current swing, using previous close',
    'E11': 'Trend breakout, close crosses beyond the opposite swing',
    'E12': 'Trend breakout, wick crosses beyond the opposite swing from inside',
    'E13': 'Buy at break below support / sell at break above resistance, wick from inside',
    'E14': 'E10 with strictly outside prior close',
    'E15': 'E14 compares prior close to the swing known on the prior close',
    'E16': 'E10 compares prior close to the swing known on the prior close',
    'E17': 'E14 allows the current close to land exactly at the swing',
}

# Market exits all carry the same side-specific names. The analogous open
# Enhanced window wrapper submits a market exit at the first out-of-window
# close. Within the window, test breakdown of support/resistance, a test of
# the other swing, or the two together as price-based risk/target rules.
EXIT = {
    'X01': 'Window flatten only',
    'X02': 'Close strictly through adverse current swing',
    'X03': 'Close at or through adverse current swing',
    'X04': 'Wick strictly through adverse current swing',
    'X05': 'Wick at or through adverse current swing',
    'X06': 'Close strictly through adverse swing frozen at entry signal',
    'X07': 'Wick strictly through adverse swing frozen at entry signal',
    'X08': 'Close strictly through adverse swing as known one bar ago',
    'X09': 'Opposite E01 bounce/rejection signal',
    'X10': 'Wick reaches opposite current swing',
    'X11': 'Close strictly through opposite current swing',
    'X12': 'Either X02 adverse break or X10 opposite touch',
    'X13': 'Either X02 adverse break or X11 opposite close through',
    'X14': 'Close strictly through adverse extreme of entry signal candle',
    'X15': 'Close strictly through adverse extreme of previous candle',
    'X16': 'X02 requires the previous close at or on the favorable side of the current swing',
    'X17': 'X02 requires the previous close strictly on the favorable side of the current swing',
    'X18': 'X02 requires the previous close at or on the favorable side of the previously known swing',
}


def nt_swing(bars):
    """At each close, return last confirmed and currently unbroken levels.

    NT's historical SwingLow/SwingHigh [0] values persist after a breach.
    Values[0/1][0] are the dots and reset after a breach. Earlier series
    values are rewritten on confirmation, so a point-in-time lag is explicit.
    """
    strength = SWING_STRENGTH
    low = high = low_plot = high_plot = None
    output = []
    for j, bar in enumerate(bars):
        if j >= 2 * strength:
            center = j - strength
            candidate = bars[center]
            left = bars[j - 2 * strength:center]
            right = bars[center + 1:j + 1]
            if all(b.l > candidate.l for b in left) and all(b.l >= candidate.l for b in right):
                low = low_plot = candidate.l
            elif low_plot is not None and bar.l < low_plot:
                low_plot = None
            if all(b.h < candidate.h for b in left) and all(b.h <= candidate.h for b in right):
                high = high_plot = candidate.h
            elif high_plot is not None and bar.h > high_plot:
                high_plot = None
        output.append((low, high, low_plot, high_plot))
    return output


def bar_signals(bars, swing):
    signals = {name: [0] * len(bars) for name in ENTRY}
    for j in range(1, len(bars)):
        bar, previous = bars[j], bars[j - 1]
        low, high = swing[j][:2]
        past_low, past_high, active_low, active_high = swing[j - 1]
        vol = j >= 19 and bar.volume > 1.5 * sum(b.volume for b in bars[j - 19:j + 1]) / 20
        current = low is not None and high is not None
        if not current:
            continue
        bounce = bar.l < low < bar.c
        rejection = bar.h > high > bar.c
        flags = {
            'E01': (bounce, rejection),
            'E02': (bar.l <= low < bar.c, bar.h >= high > bar.c),
            'E03': (bar.l < low <= bar.c, bar.h > high >= bar.c),
            'E04': (bounce and bar.c > bar.o, rejection and bar.c < bar.o),
            'E05': (bounce and bar.o >= low, rejection and bar.o <= high),
            'E06': (bounce and previous.c >= low, rejection and previous.c <= high),
            'E07': (bounce and vol, rejection and vol),
            'E08': (past_low is not None and bar.l < past_low < bar.c,
                    past_high is not None and bar.h > past_high > bar.c),
            'E09': (active_low is not None and bar.l < active_low < bar.c,
                    active_high is not None and bar.h > active_high > bar.c),
            'E10': (previous.c <= low < bar.c, previous.c >= high > bar.c),
            'E11': (previous.c <= high < bar.c, previous.c >= low > bar.c),
            'E12': (previous.c <= high < bar.h, previous.c >= low > bar.l),
            'E13': (previous.c >= low > bar.l, previous.c <= high < bar.h),
            'E14': (previous.c < low < bar.c, previous.c > high > bar.c),
            'E15': (past_low is not None and previous.c < past_low and bar.c > low,
                    past_high is not None and previous.c > past_high and bar.c < high),
            'E16': (past_low is not None and previous.c <= past_low and bar.c > low,
                    past_high is not None and previous.c >= past_high and bar.c < high),
            'E17': (previous.c < low <= bar.c, previous.c > high >= bar.c),
        }
        for name, (long, short) in flags.items():
            signals[name][j] = 1 if long else -1 if short else 0
    return signals


def should_exit(name, bars, swing, signals, j, s, side):
    bar = bars[j]
    low, high = swing[j][:2]
    frozen_low, frozen_high = swing[s][:2]
    past_low, past_high = swing[j - 1][:2]
    adverse = low if side == 1 else high
    opposite = high if side == 1 else low
    frozen = frozen_low if side == 1 else frozen_high
    previous = past_low if side == 1 else past_high
    wick = bar.l if side == 1 else bar.h
    far_wick = bar.h if side == 1 else bar.l

    def signed(price, level):
        return 0 if level is None else (price - level) * side

    close_adverse = adverse is not None and signed(bar.c, adverse) < 0
    wick_opposite = opposite is not None and signed(far_wick, opposite) >= 0
    close_opposite = opposite is not None and signed(bar.c, opposite) > 0
    return {
        'X01': False,
        'X02': close_adverse,
        'X03': adverse is not None and signed(bar.c, adverse) <= 0,
        'X04': signed(wick, adverse) < 0,
        'X05': adverse is not None and signed(wick, adverse) <= 0,
        'X06': signed(bar.c, frozen) < 0,
        'X07': signed(wick, frozen) < 0,
        'X08': signed(bar.c, previous) < 0,
        'X09': signals['E01'][j] == -side,
        'X10': wick_opposite,
        'X11': close_opposite,
        'X12': close_adverse or wick_opposite,
        'X13': close_adverse or close_opposite,
        'X14': signed(bar.c, bars[s].l if side == 1 else bars[s].h) < 0,
        'X15': signed(bar.c, bars[j - 1].l if side == 1 else bars[j - 1].h) < 0,
        'X16': close_adverse and signed(bars[j - 1].c, adverse) >= 0,
        'X17': close_adverse and signed(bars[j - 1].c, adverse) > 0,
        'X18': close_adverse and previous is not None and signed(bars[j - 1].c, previous) >= 0,
    }[name]
