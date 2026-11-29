"""Optimizer grids for the NinjaBot replicas, in the box's clock (US Central). build(name) -> list of specs."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import mkqueue  # noqa: E402

NB = "/mnt/data/ninja-bot/Open Source Strategies/NinjaBotAI"
SRC = {b: f"{NB}/{b}/Open{b}.cs" for b in ("Trend", "Momentum", "Range", "Volatility", "TS4", "Impulse")}
BAR = {"Trend": 15, "Momentum": 15, "Range": 5, "Volatility": 5, "TS4": 1, "Impulse": 5}

# Volatility, stage 1: no tick distances at all (exits are ATR multiples), so one grid serves every instrument.
# Window: the course's 09:30-10:10 New York = 08:30-09:10 Central, with later ends. MaxDrawdown 100 switches the
# never-reset percent drawdown rule off (its effect depends on when the strategy was started).
VOL_S1 = {"SessionStartHour": 8, "SessionStartMinute": 30, "SessionStartSecond": 0,
          "SessionEndHour": [9, 10, 11], "SessionEndMinute": [10, 40], "SessionEndSecond": 0,
          "TrailStopMultiplier": [1.5, 2.5, 3.5, 4.5], "BreakEvenMultiplier": [0.4, 0.8, 1.2, 1.6, 2.0, 2.4, 2.8],
          "TimeExitBars": [6, 12, 18, 24], "MaxTradesPerDay": [0, 1], "MaxDrawdown": 100}


OPT = mkqueue.props.__file__.replace("/lib/props.py", "/cs/optimized")
BASE = f"{OPT}/OpenOptimizedBase.cs"
# the Optimized classes: settings of the shared base first (Volatility has no base of its own)
OSRC = {b: ([BASE] if b != "Volatility" else []) + [f"{OPT}/Open{b}Optimized.cs"] for b in SRC}
# the vendor's default windows on the box's clock (US Central = the course's Eastern hours minus one)
VENDOR_CT = {
    "Trend": {"StartHour": 8, "StartMinute": 30, "EndHour": 13, "EndMinute": 30},
    "Momentum": {"StartHour": 8, "StartMinute": 0, "EndHour": 10, "EndMinute": 0},
    "Range": {"StartHour": 0, "StartMinute": 0, "EndHour": 11, "EndMinute": 45},   # the course's 00:00-12:45 ET starts at 23:00 CT; the replica cannot cross midnight
    "Volatility": {"SessionStartHour": 8, "SessionStartMinute": 30, "SessionEndHour": 9, "SessionEndMinute": 10},
    "TS4": {"EntryHour1": 7, "EntryMinute1": 56, "EntryHour2": 8, "EntryMinute2": 22, "EntryHour3": 8, "EntryMinute3": 30, "EntryHour4": 9, "EntryMinute4": 48},
    "Impulse": {"StartHour": 2, "StartMinute": 45, "EndHour": 10, "EndMinute": 0},
}


def build(tag, bot, instrument, grid, cls=None, source=None, extra=None, optimized=False, date_from=None, date_to=None):
    cls = cls or ("Open" + bot + ("Optimized" if optimized else ""))
    source = source or (OSRC[bot] if optimized else SRC[bot])
    return mkqueue.specs(f"opt_{tag}_{bot}_{instrument}", cls, source, instrument, BAR[bot], grid, extra=extra,
                         date_from=date_from, date_to=date_to)


def backtest(run_id, bot, instrument, values=None, optimized=False, date_from=None, date_to=None, extra=None):
    cls = "Open" + bot + ("Optimized" if optimized else "")
    return mkqueue.backtest(run_id, cls, OSRC[bot] if optimized else SRC[bot], instrument, BAR[bot], values,
                            date_from=date_from, date_to=date_to, extra=extra)


# ------------------------------------------------------------------------------------------------ stage 1 (2026-11-28)
# Optimized classes, Range Scaled on: every tick distance below is per 1000 ticks of average daily range (the vendor's
# NQ defaults divided by about 2, the NQ range of 2025-2026 in thousands of ticks). Windows: the vendor's, Central time.
SCALED = {"RangeScaled": True, "RangeLookback": 20, "Contracts": 1}

TREND_S1 = dict(SCALED, **VENDOR_CT["Trend"], Periods=[7, 10, 13], Multiplier=[1.5, 2.0, 2.5, 3.0], ChangeATR=True,
                StopTicks=[60, 100, 140, 180], TargetTicks=[80, 140, 200, 260, 320], MaxTradesPerDay=0,
                UseBreakEven=[True, False], BreakEvenTriggerTicks=30, BreakEvenPlusTicks=3,
                UseTrailing=True, TrailTriggerTicks=40, TrailDistanceTicks=50)

MOMENTUM_S1 = dict(SCALED, **VENDOR_CT["Momentum"], Lb=[10, 14, 18], MacdFast=9, MacdSlow=[36, 48, 60], MacdSignal=11,
                   StopTicks=[60, 100, 140, 180, 220], TargetTicks=[80, 140, 200, 260, 320], MaxTradesPerDay=[0, 1],
                   EnableBreakeven=False, EnableTrailing=False)

# Range: the course's 00:00-12:45 New York is 23:00-11:45 Central (through midnight: possible in the Optimized class).
# Stop and target are ATR multiples already. Filter ATR off (1000 = one whole daily range).
RANGE_S1 = dict(SCALED, StartHour=23, StartMinute=0, EndHour=[5, 8, 11], EndMinute=45, SwingPeriod=[10, 15, 20],
                SwingMultiplier=[3, 4, 5], FilteATR=1000, MaxTradesPerDay=[0, 2], ATRPeriod=12,
                ATRMultiplierTP=[2, 3, 4, 5], ATRMultiplierSL=[2.5, 3.5, 4.5], EnableBreakeven=False, EnableTrailing=False,
                BeTrailUpdateMode="OnBar")

IMPULSE_S1 = dict(SCALED, **VENDOR_CT["Impulse"], Length=[60, 115, 170], EMAPeriod=[100, 190, 280],
                  StopLossTicks=[40, 70, 100, 130, 160], TargetFactor=[0.25, 0.5, 0.75, 1.0, 1.25, 1.5],
                  MaxTradesPerDay=[0, 1], EnableBreakeven=False, EnableTrailing=False)


def ts4_slot(k, hour, minute):
    """TS4, one slot alone (the slots do not interact while flat): its stop, the target factor, the EMA and both sides
    (Reverse on adds the longs above the EMA; the longs alone are the difference of the two runs)."""
    g = dict(SCALED, UseTime1=False, UseTime2=False, UseTime3=False, UseTime4=False, **VENDOR_CT["TS4"],
             TargetFactor=[0.25, 0.5, 0.75, 1.0, 1.25, 1.5], UseEMAFilter=True, EMAPeriod=[200, 500, 800], Reverse=[False, True],
             UseProgressiveStop=False, EnableBreakeven=False, EnableTrailing=False)
    g[f"UseTime{k}"] = True
    g[f"EntryHour{k}"], g[f"EntryMinute{k}"] = hour, minute
    g[f"StopLossTicksTime{k}"] = [40, 70, 100, 130, 160]
    return g


STAGE1 = {"Trend": TREND_S1, "Momentum": MOMENTUM_S1, "Range": RANGE_S1, "Impulse": IMPULSE_S1}

# Volatility, stage 2 (Optimized class; drawdown rule off): stage 1 put the best scores at the largest target, the
# longest hold and the widest stop of its grid, so this one reaches further out, and adds the window and EMA2.
VOL_S2 = {"Contracts": 1, "ResetDrawdownEachTrade": True, "MaxDrawdown": 100,
          "SessionStartHour": 8, "SessionStartMinute": [30, 45], "SessionStartSecond": 0,
          "SessionEndHour": [9, 11, 13], "SessionEndMinute": 10, "SessionEndSecond": 0,
          "EMA2Period": [21, 34], "TrailStopMultiplier": [2.5, 4.5, 6.5], "BreakEvenMultiplier": [2, 4, 6, 8],
          "TimeExitBars": [12, 24, 36, 48], "MaxTradesPerDay": [0, 2]}

# Trend at High order-fill resolution (1-minute bars for the fills): a part of TREND_S1, to measure what the Standard
# resolution's assumed path inside a 15-minute bar is worth.
TREND_S1H = dict(TREND_S1, Periods=10, Multiplier=[2.0, 2.5], TargetTicks=[80, 200, 320])
HIGH_1MIN = {"fill_resolution": "High", "base_settings": {"OrderFillResolutionType": "Minute", "OrderFillResolutionValue": 1}}
TS4_SLOTS = ((1, 7, 56), (2, 8, 22), (3, 8, 30), (4, 9, 48))


# ------------------------------------------------------------------------------------------------ stage 2 (2026-11-28)
# Stage 1 put the best plateau of Trend and Momentum at the widest stop and the largest target of its grid, with
# break-even off: stage 2 reaches further out and adds the window (the window's end is the time exit of both).
TREND_S2 = dict(SCALED, StartHour=[7, 8, 9], StartMinute=30, EndHour=[10, 12, 14], EndMinute=30, Periods=[7, 10],
                Multiplier=[1.5, 2.0, 2.5], ChangeATR=True, StopTicks=[140, 220, 300], TargetTicks=[260, 430, 600],
                MaxTradesPerDay=[0, 1, 2], UseBreakEven=False, UseTrailing=False)
MOMENTUM_S2 = dict(SCALED, StartHour=[7, 8], StartMinute=[0, 30], EndHour=[10, 11, 12, 13, 14], EndMinute=0, Lb=[8, 10, 12],
                   MacdFast=9, MacdSlow=[36, 48, 60], MacdSignal=11, StopTicks=[180, 260, 340], TargetTicks=[260, 380, 500],
                   MaxTradesPerDay=0, EnableBreakeven=False, EnableTrailing=False)

# The vendor's own settings (defaults of the replica, in ticks, one contract, the vendor's hours on the Central clock):
# the reference every optimized version is compared with.
VENDOR = {
    "Trend": dict(VENDOR_CT["Trend"], Contracts=1, RangeScaled=False),
    "Momentum": dict(VENDOR_CT["Momentum"], Contracts=1, RangeScaled=False),
    "Range": dict(VENDOR_CT["Range"], StartHour=23, Contracts=1, RangeScaled=False, BeTrailUpdateMode="OnBar"),
    "Volatility": dict(VENDOR_CT["Volatility"], Contracts=1, ResetDrawdownEachTrade=False),
    "TS4": dict(VENDOR_CT["TS4"], Contracts=1, RangeScaled=False),
    "Impulse": dict(VENDOR_CT["Impulse"], Contracts=1, RangeScaled=False),
}

# Range, stage 2: stage 1's best scores were at the widest stop, the longest swing period and the latest end of its
# grid; this one goes further on those, adds the start of the window (17:00 = the whole evening session before it)
# and the ATR filter (ticks of 5-minute ATR per 1000 ticks of daily range; 1000 = off).
RANGE_S2 = dict(SCALED, StartHour=[17, 23], StartMinute=0, EndHour=[11, 13], EndMinute=45, SwingPeriod=[15, 20, 25],
                SwingMultiplier=[4, 5], FilteATR=[40, 70, 1000], MaxTradesPerDay=0, ATRPeriod=12,
                ATRMultiplierTP=[2, 3, 4], ATRMultiplierSL=[3.5, 4.5, 5.5], EnableBreakeven=False, EnableTrailing=False,
                BeTrailUpdateMode="OnBar")
# Impulse, stage 2: wider stops and larger targets than stage 1's edge values, the window, two entries a day.
IMPULSE_S2 = dict(SCALED, StartHour=[2, 7], StartMinute=45, EndHour=[10, 12, 14], EndMinute=0, Length=[115, 170, 225],
                  EMAPeriod=[190, 280], StopLossTicks=[160, 240, 320], TargetFactor=[1, 2, 3], MaxTradesPerDay=[1, 2],
                  EnableBreakeven=False, EnableTrailing=False)


# ------------------------------------------------------------------------------------------------ stage 3 (2026-11-28)
# Plain ticks around the vendor's own values (Range Scaled off): at High fill resolution with per-fill costs the vendor's
# Trend settings on NQ did better over 2019-2026 than stage 1's range-scaled choice, so its neighbourhood is searched
# in its own units. ES and MES: the NQ distances times 0.2 (ES's daily range in ticks is 0.17-0.2 of NQ's), matched
# to the NQ grid by lattice position.
PLAIN = {"RangeScaled": False, "Contracts": 1}
TREND_V3 = {
    "NQ": dict(PLAIN, StartHour=8, StartMinute=30, EndHour=[11, 13, 15], EndMinute=30, Periods=10, Multiplier=[2.0, 2.5],
               ChangeATR=True, StopTicks=[150, 250, 350], TargetTicks=[205, 305, 405, 505], MaxTradesPerDay=0,
               UseBreakEven=[True, False], BreakEvenTriggerTicks=60, BreakEvenPlusTicks=5,
               UseTrailing=[True, False], TrailTriggerTicks=80, TrailDistanceTicks=100),
    "ES": dict(PLAIN, StartHour=8, StartMinute=30, EndHour=[11, 13, 15], EndMinute=30, Periods=10, Multiplier=[2.0, 2.5],
               ChangeATR=True, StopTicks=[30, 50, 70], TargetTicks=[41, 61, 81, 101], MaxTradesPerDay=0,
               UseBreakEven=[True, False], BreakEvenTriggerTicks=12, BreakEvenPlusTicks=1,
               UseTrailing=[True, False], TrailTriggerTicks=16, TrailDistanceTicks=20),
}
MOMENTUM_V3 = {
    "NQ": dict(PLAIN, StartHour=8, StartMinute=0, EndHour=[10, 12, 14], EndMinute=0, Lb=[10, 14], MacdFast=9,
               MacdSlow=[36, 48, 60], MacdSignal=11, StopTicks=[195, 295, 395], TargetTicks=[220, 320, 420, 520],
               MaxTradesPerDay=0, EnableBreakeven=False, EnableTrailing=False),
    "ES": dict(PLAIN, StartHour=8, StartMinute=0, EndHour=[10, 12, 14], EndMinute=0, Lb=[10, 14], MacdFast=9,
               MacdSlow=[36, 48, 60], MacdSignal=11, StopTicks=[39, 59, 79], TargetTicks=[44, 64, 84, 104],
               MaxTradesPerDay=0, EnableBreakeven=False, EnableTrailing=False),
}
STAGE3 = {"Trend": TREND_V3, "Momentum": MOMENTUM_V3}


# ------------------------------------------------------------------------------------------------ TS4 stage 2
# Stage 1 (NQ + ES together) put the best plateau at the widest stop of its grid (160), a target factor of 0.5, the
# 500-bar EMA and the shorts only, with slot 2 negative everywhere. Stage 2 reaches further out with the stop, looks
# between the neighbouring target factors and EMA periods, and moves the entry minute a few minutes either way (an
# edge that exists at one exact minute only is not an edge). Slot 2 is left out.
TS4_S2_MINUTES = {1: [53, 56, 59], 3: [26, 30, 34], 4: [44, 48, 52]}


def ts4_slot2(k):
    hour = {s[0]: s[1] for s in TS4_SLOTS}[k]
    g = dict(SCALED, UseTime1=False, UseTime2=False, UseTime3=False, UseTime4=False, **VENDOR_CT["TS4"],
             TargetFactor=[0.3, 0.5, 0.7], UseEMAFilter=True, EMAPeriod=[350, 500, 650], Reverse=False,
             UseProgressiveStop=False, EnableBreakeven=False, EnableTrailing=False)
    g[f"UseTime{k}"] = True
    g[f"EntryHour{k}"], g[f"EntryMinute{k}"] = hour, TS4_S2_MINUTES[k]
    g[f"StopLossTicksTime{k}"] = [130, 190, 250, 310]
    return g


# ------------------------------------------------------------------------------------------------ Trend stage 3
# Stage 2 chose the window 08:30-10:30 with the widest stop of its grid (300) and the earliest end (10): stage 3 looks
# on both sides of that window's edges and further out with the stop (with a two-hour window most trades leave at the
# window's end, so stop and target mostly act as protection).
TREND_S3 = dict(SCALED, StartHour=8, StartMinute=[15, 30, 45], EndHour=[9, 10, 11], EndMinute=[0, 30], Periods=[7, 10],
                Multiplier=[2.0, 2.5], ChangeATR=True, StopTicks=[300, 400, 500], TargetTicks=[260, 430, 600],
                MaxTradesPerDay=0, UseBreakEven=False, UseTrailing=False)

# Momentum stage 3: stage 2 chose the latest start (08:30) and the earliest end (10:00) of its grid; stage 3 looks on
# both sides of those edges.
MOMENTUM_S3 = dict(SCALED, StartHour=8, StartMinute=[15, 30, 45], EndHour=[9, 10], EndMinute=[0, 30], Lb=[10, 12],
                   MacdFast=9, MacdSlow=[36, 48, 60], MacdSignal=11, StopTicks=[200, 260, 320], TargetTicks=[260, 380, 500],
                   MaxTradesPerDay=0, EnableBreakeven=False, EnableTrailing=False)

# Impulse stage 3: stage 2 chose the widest stop (320), the largest target factor (3: a target of about one whole
# daily range, so the trade leaves at the window's end or at the stop) and the earliest end (10:00) of its grid.
# Stage 3 moves the end of the window both ways, widens the stop and looks around the two periods.
IMPULSE_S3 = dict(SCALED, StartHour=[2, 7], StartMinute=45, EndHour=[8, 9, 10, 11], EndMinute=[0, 30], Length=[140, 170, 200],
                  EMAPeriod=[280, 370], StopLossTicks=[320, 480], TargetFactor=3, MaxTradesPerDay=[1, 2],
                  EnableBreakeven=False, EnableTrailing=False)

# Range stage 3: stage 2 kept the largest swing multiplier of its grid (5) and the filter off; stage 3 goes further on
# the swing multiplier (fewer, larger swings) with the exits around the stage-2 choice.
RANGE_S3 = dict(SCALED, StartHour=[17, 23], StartMinute=0, EndHour=11, EndMinute=45, SwingPeriod=[15, 20, 25],
                SwingMultiplier=[5, 6, 7], FilteATR=1000, MaxTradesPerDay=0, ATRPeriod=12,
                ATRMultiplierTP=[3, 4, 5], ATRMultiplierSL=[4.5, 5.5], EnableBreakeven=False, EnableTrailing=False,
                BeTrailUpdateMode="OnBar")

# Volatility stage 3: stage 2's choice sat on the edge of four settings (latest start, latest end, widest break-even,
# tightest trail). Stage 3 goes past each edge.
VOL_S3 = {"Contracts": 1, "ResetDrawdownEachTrade": True, "MaxDrawdown": 100,
          "SessionStartHour": [8, 9], "SessionStartMinute": [15, 45], "SessionStartSecond": 0,
          "SessionEndHour": [13, 15], "SessionEndMinute": 10, "SessionEndSecond": 0,
          "EMA2Period": 21, "TrailStopMultiplier": [1.5, 2.5, 3.5], "BreakEvenMultiplier": [8, 12],
          "TimeExitBars": [24, 36, 48], "MaxTradesPerDay": [0, 2]}


# ------------------------------------------------------------------------------------------------ TS4 stage 3
# Stage 2: the vendor's own entry minutes were the best of the three tried for every slot (three to four minutes
# either side is clearly worse), so the minutes stay the vendor's. With them the best scores sat at the smallest target
# factor (0.3) and the widest stop (310) of the grid for slots 1 and 4; slot 3 had no plateau worth following. Stage 3
# looks past those two edges for slots 1 and 4 (EMA 500: the EMA period made no consistent difference).
def ts4_slot3(k):
    hour, minute = {s[0]: (s[1], s[2]) for s in TS4_SLOTS}[k]
    g = dict(SCALED, UseTime1=False, UseTime2=False, UseTime3=False, UseTime4=False, **VENDOR_CT["TS4"],
             TargetFactor=[0.1, 0.2, 0.3, 0.4], UseEMAFilter=True, EMAPeriod=500, Reverse=False,
             UseProgressiveStop=False, EnableBreakeven=False, EnableTrailing=False)
    g[f"UseTime{k}"] = True
    g[f"EntryHour{k}"], g[f"EntryMinute{k}"] = hour, minute
    g[f"StopLossTicksTime{k}"] = [250, 340, 430, 520]   # equal steps: one optimizer run per grid
    return g
