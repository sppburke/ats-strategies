# Strategy120bIndep and Strategy120cIndep

> **Status (2026-11-26): matches every trade the keyed builds record, and the bar where they stop, in all 188 windows (one on a repeat run); verified in NinjaTrader 8.1.9.1.** The keyed `Strategy120b_LIC` and `Strategy120c_LIC` stop with a NinjaTrader code error on the first bar at whose close a filled position is still open. Their exports therefore hold only the trades completed before that bar. The comparison used 94 windows per class, 188 in all, on NQ 12-26 60-minute bars. Each window starts on the first of a month, from January 2019 to October 2026, and runs 45 days, to the 15th–18th of the next month. In every window, the class's trades completed before the keyed stop bar match the keyed rows in every exported field: 25 rows for 120b and 42 for 120c. In each window the class's next fill is stamped on the bar where the keyed build stopped. That is a timing match: the keyed log does not show the side of the position it was opening there. The Analyzer summary counts zero trades for every keyed run, including the 46 window runs and the two July 2019 repeats whose exports hold completed rows; the exports are the record. For one window, 120c from July 1, 2019, the first keyed run recorded no trade and no error; repeated on 2026-11-26 with the same settings, the keyed build stopped on its error at the July 18 10:00 bar after one completed row, and the class matches that, as it does from three other start dates in the same summer. After the keyed stop bar there is no keyed output to compare, so the holding period, the five-bar time exit and every later trade are this implementation's own reading. [Native comparison ledger](../../ats-strategies-backtests/2026-11-24-replication/_provenance/round4/native_v120bc.json)

Independent NinjaTrader 8 classes for the June 2026 S120abc variants 120b and 120c. They decide each day with the slope of DoubleStochastics K on two **completed provider daily bars**. The research pass approximated those daily bars from intraday data and reproduced 184 of the 187 observed trade prefixes and stop bars that way. With NinjaTrader's own daily bars the class matches all 187, and natively it also matches the July 2019 window's repeat. [Findings](replica/Strategy120bc/FINDINGS.md) · [Per-window expectations](../../ats-strategies-backtests/2026-11-24-replication/round4/R1_120bc/RESULT.json)

## Rule

Use NQ 12-26, primary 60-minute bars, the instrument's CME equity-index ETH session, and the platform set to US Central. At the probes' settings the entry threshold is 08:30 CT. With ordinary hourly stamps, a 09:00 signal fills on the next bar and appears in the export at 10:00 CT. A qualifying Sunday 18:00 signal appears at 19:00 CT. The gate allows the first qualifying close on an unused calendar date while flat.

1. Let 12 primary ETH trading sessions complete with the default DoubleStochastics period of 10. The class derives the warmup from `DStochPeriod + 2` and reserves the calendar date on which it completes. That is a choice: a guard that starts on the last primary bar of session 12 and spends its calendar date is equivalent on these probes. The first live entry decision can occur on a Sunday evening or on the next eligible morning. [Warmup scores](../../ats-strategies-backtests/2026-11-24-replication/round4/R1_120bc/analysis/warmup_first_entry.csv)
2. At an eligible primary bar close, take K from the latest provider Day(1) bar with trading date earlier than the primary trading day. Compare it with K on the preceding provider daily bar. The native input is the price series, so the indicator uses daily High, Low and Close. The last completed daily K must be strictly higher for the default long direction to pass.
3. On a falling or tied K, **120b** consumes the calendar date and skips the order. **120c** consumes the date and sends `SellOpen` instead of the planned `BuyOpen`. `EnableShort = false` governs the starting direction. The reversal can still submit a short. A rising K produces `BuyOpen` in either strategy.
4. Use the 120a primary signal close as the ATR bracket basis. A long uses `Close - 4 × ATR(14)` for its stop and `Close + 1.5 × ATR(14)` for its target. A short mirrors the prices. Round each price to the tick. While `CurrentBar < AtrPeriod` (the first 14 primary bars at the defaults), use 640 stop and 240 target ticks from the fill. The 12-session warmup keeps the default runs from reaching this fallback. Standard fills, two ticks of slippage and exit on session close are the probe defaults.
5. An open position can continue past the fill bar. On the close of the fifth primary bar after the fill bar the independent strategy submits a managed market time exit, which fills historically at the next open. In January 2019 a Sunday 19:00 fill exits on the bar stamped 01:00. The signal-scoped `BarsSinceEntryExecution(0, signal, 0)` call supplies the primary BarsInProgress index. The keyed builds stop before this exit can be observed. Setting `MaxBarsInTrade = 0` disables it.

The Day(1) series and the tie rule are implementation choices. The completed daily slope is the best-supported reading of the window results. Strict and inclusive falling comparisons tie, and the exact provider daily bars are unavailable. The secondary series may yield a settlement close different from the last intraday print. [Open indicator](DoubleStochasticsinput.cs) · [Archived NT8 bar-type notes](../../ats-strategies-backtests/2026-11-17/data/diagnosis/ntdocs.md)

## Install

Copy both C# files to the NT8 custom Strategies folder. `Strategy120bIndep.cs` contains their shared base. Install the archive's open `DoubleStochasticsinput.cs` in the custom Indicators folder if that indicator is absent. Compile in NinjaScript Editor. Both strategy classes use C# 7.3 syntax and standard NT8 APIs plus the open indicator. NinjaTrader 8.1.9.1 compiled both files and ran them for the comparison below. [120b source](Strategy120bIndep.cs) · [120c source](Strategy120cIndep.cs) · [Indicator source](DoubleStochasticsinput.cs)

The keyed panels also show `EnableRegimeFilter` and `RegimeEmaPeriod`. The regime filter was off in every keyed run, and the classes leave it out. The 120b class names its switch `EnableDStochFilter` and the 120c class `EnableDStochFlip`. Both are on by default.

## Replay cases

| Case | Expected behavior at probe settings |
|---|---|
| January 2019, both | Long 2019-01-18 10:00 CT, 10447.00 → 10476.50 on the fill bar. Keyed 120b stops at bar 411 and keyed 120c at bar 300. Each independent continues. |
| August 2019, both | The first eligible fill is Sunday August 18 at 19:00 CT. Both keyed builds stop at bar 277 with zero completed rows. An independent may close that position on a later bar. |
| January 2021, both | Two longs hit their targets on the fill bar on January 20 and 21. The first fill that stays open is bar 334 on January 22. |
| June 2022 | 120b skips June 17. 120c shorts at 14946.00 and reaches 14834.75 on its fill bar. Both keyed builds stop at bar 300 on June 19. |
| July 2024 | 120c shorts on July 17, 18 and 19, with three same-bar targets before bar 339. 120b has zero completed rows and stops at bar 377. |
| An open position survives five primary bars | The independent submits `TimeExit`. An ATR or session close exit can end the position first. |
| Classifier switch off | Use the calendar-date 120a entry gate and the enabled base direction without daily warmup. |
| Both base directions disabled | No entry. |
| Short-only base | The class uses a falling K to confirm the short and mirrors 120c's flip. Both flags on give the original long precedence. These alternate settings were outside the probes. |

The original 120a clone omitted time exits because its keyed trades regularly ran longer than the panel value of five bars. The time exit here is a repair for b/c's failing holding-period path and a forecast beyond the keyed stop bar. [120a source and research](Strategy120aIndep.md)

## Evidence

The June post describes b disabling a bad day and c reversing the trade. The two respective switches and period 10 are panel values. The open indicator supplies the price-input K formula with two stochastic passes and EMA(3) smoothing. Open ATS Strategy 6 supplies a precedent for comparing price-based K with its previous value. The daily series, the warmup gate, and the timing of suppression come from the scored readings. [June 21 post](../content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md#L83) · [Strategy 6 open source](../downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Strategies/Strategy6.cs#L83) · [Scored readings and residuals](replica/Strategy120bc/FINDINGS.md)

## Native verification (NinjaTrader 8.1.9.1, 2026-11-25 and 2026-11-26)

Each window ran the keyed build with the reader's key, then the class, on 2026-11-25 after the 8.1.9.1 update; the July 2019 repeats below ran on 2026-11-26. Both used NQ 12-26, 60-minute bars, trading hours `<Use instrument settings>`, Tick Replay off and `IsStableSession` on, from the first of the month for 45 days, at the panel defaults: ATR 14, stop 4 × ATR, target 1.5 × ATR, five bars in trade, entry 08:30, long on and short off, fallback stop 640 and target 240 ticks, DoubleStochastics 10, filter or flip on. "Keyed rows" counts the trades the keyed build completed before it stopped. "Match" means the class's trades before the keyed stop bar equal those rows in every exported field and the class's next fill is stamped on the stop bar. [Native comparison ledger](../../ats-strategies-backtests/2026-11-24-replication/_provenance/round4/native_v120bc.json) · [Keyed probe exports](../../ats-strategies-backtests/2026-11-24-replication/_data/probes819/)

| Year | 120b windows | 120b keyed rows | 120b match | 120c windows | 120c keyed rows | 120c match |
|---|---:|---:|---:|---:|---:|---:|
| 2019 | 12 | 2 | 12 | 12 | 4 | 12 (July on the repeat) |
| 2020 | 12 | 2 | 12 | 12 | 2 | 12 |
| 2021 | 12 | 8 | 12 | 12 | 9 | 12 |
| 2022 | 12 | 4 | 12 | 12 | 6 | 12 |
| 2023 | 12 | 4 | 12 | 12 | 9 | 12 |
| 2024 | 12 | 1 | 12 | 12 | 4 | 12 |
| 2025 | 12 | 0 | 12 | 12 | 4 | 12 |
| 2026 (to October) | 10 | 4 | 10 | 10 | 4 | 10 |
| **Total** | **94** | **25** | **94** | **94** | **42** | **94** |

**120c, July 1 – August 15, 2019.** The first keyed run, on 2026-11-25, recorded zero trades and no error, and its key field read back as entered. It took 8.7 seconds, against 1.4 and 1.3 seconds for the neighbouring June and August windows, where it stopped. The class's first trade there is a short on July 17 that reaches its target on the fill bar, and the next, on July 18, stays open. Repeated on 2026-11-26 with the same settings, the keyed build exported the July 17 row, identical to the class's, and stopped on its error at bar 308, the July 18 10:00 bar, where the class's next fill is stamped. From three other start dates, June 17, July 8 and July 15 (each to August 15), it stopped at the July 4, July 24 and July 31 10:00 bars after 1, 0 and 0 completed rows; each time the class's rows before the stop bar are the same and its next fill is on it. Why the first run differed is not established. The keyed 120b in the same window stopped on its July 24 fill, as the class predicts. [Repeat ledger](../../ats-strategies-backtests/2026-11-24-replication/_provenance/round4/native_v120bc.json) · [Repeat export](../../ats-strategies-backtests/2026-11-24-replication/_data/probes819/pr819h_120c_w201907_rep/trades.csv)

Over the whole period from January 1, 2019 to November 13, 2026 at the same settings, the classes take 1,251 trades (120b, all long) and 2,430 trades (120c: the same 1,251 longs and 1,179 shorts). These are backtests with the classes' two ticks of slippage and commission off. In every window the keyed builds stopped within 45 days of the start (120c in July 2019 on its repeat), so they have no full-period counterpart.
