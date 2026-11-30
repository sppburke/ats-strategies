# Strategy 91: the author's open-source classes

Written 2026-11-30 15:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-91.md`](../../strategies/strategy-91.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy91`

*Version:* the author's release.

Strategy 91 trades in the direction of price relative to a moving average when its fractal-dimension estimate is below a threshold. A fixed tick stop protects each position, and a sufficiently volatile bar with an extreme fractal-dimension reading can reverse it.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy checks the current weekday, hour and ADX. From flat it submits a market entry tagged SOCLong when Close[0] is strictly above SMA(20)[0] and FD is strictly below FdCriticalLower. It submits SOCShort when Close[0] is strictly below the SMA and the same FD test passes. Equality to either entry boundary produces no entry.
- **Exits:** SetStopLoss uses CalculationMode.Ticks and StopLossTicks=20. When already long or short, FD at or below FdCriticalLower or at or above FdCriticalUpper, together with ATR(14)[0] divided by the current high/low midpoint strictly greater than AtrMult × 0.01, submits a market exit and then a market entry in the opposite direction. A nonpositive midpoint is replaced by Close[0]. Otherwise, FD strictly above FdCriticalLower + 0.1 and strictly below FdCriticalUpper − 0.1 submits a market exit for the held side. The exit calls target the original SOCLong or SOCShort signal, including after entries named FlipToLongSOC or FlipToShortSOC. IsExitOnSessionCloseStrategy=false. An outside-window bar leaves the configured stop in place and issues no signal exit.
- **Filters and limits:** BarsRequiredToTrade=64. The handler also requires CurrentBar at least the maximum of FdLookback, 20 and AdxPeriod. Defaults are FdLookback=25, FdCriticalLower=1.2, FdCriticalUpper=1.8, AtrMult=1.5, AdxPeriod=14 and AdxThreshold=20. When the ADX threshold is positive, ADX[0] strictly below it blocks both entries and signal exits. TradeOnSunday=true, TradeOnMonday=true, TradeOnTuesday=true, TradeOnWednesday=true, TradeOnThursday=true, TradeOnFriday=true and TradeOnSaturday=true. StartHour=0 is inclusive and EndHour=24 is exclusive. The hour check reads Time[0] on the platform clock.
- **Size:** Market entries use the strategy default quantity, with EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The release tested one contract and separately suggested larger allocations for selected time slots.
- **Documented set-up:** The January 27, 2025 release tested one contract on minute bars from September 1, 2024 through January 26, 2025. Its genetic search covered 1–90 minutes. The visible results include 34, 37, 52, 53, 61 and 69 minutes. The selected broad-sample row uses NQ 03-25 Last on 37-minute bars, the instrument’s trading hours, 01:00 inclusive to 24:00 exclusive, and every day except Saturday. That run used a 66-bar FD lookback, lower and upper FD thresholds of 48 and 100, an ATR multiplier of 18.7, a 20-tick stop, a 14-bar ADX with a threshold of 21, and Standard historical fills. The later day/hour example discusses Wednesday 20:00–21:00, Tuesday 19:00–20:00, Wednesday/Friday 21:00–22:00 and Tuesday 10:00–11:00. The post does not state a time zone.
- **Needs:** Uses NinjaTrader ATR(14), SMA(20) and ADX(AdxPeriod) on the primary series, plus an internal log-range regression. The class adds no instrument or secondary series and does not request tick data.
- **Limits:** The release reports a data issue before September 1, 2024. For each of the segment lengths 2, 4, 8, 16 and 32 strictly smaller than the lookback, the helper uses whole segments. It averages their high–low ranges and subtracts the slope of log mean range against log segment length from 2.0. The indices supplied to High[i] and Low[i] include CurrentBar and are read as bars ago, so once warmed up the helper repeatedly samples the first lookback bars of loaded history. Changing the history start can change the FD throughout the run. With fixed settings and history, FD is constant after warm-up. Once the strategy enters from flat below the lower bound, that value cannot later move into the normal exit band.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-91.md:7-13`, `strategies/strategy-91.md:22-33`, `content/strategy-descriptions/2025-01-27-from-sand-piles-to-trading-piles/index.md:45-53`, `content/strategy-descriptions/2025-01-27-from-sand-piles-to-trading-piles/index.md:97-112`, `content/strategy-descriptions/2025-01-27-from-sand-piles-to-trading-piles/index.md:116-128`, `content/strategy-descriptions/2025-01-27-from-sand-piles-to-trading-piles/index.md:133-156`, `content/strategy-descriptions/2025-01-27-from-sand-piles-to-trading-piles/index.md:158-164`, `content/strategy-descriptions/2025-01-27-from-sand-piles-to-trading-piles/index.md:174-182`, `content/podcast/2025-01-29-ai-and-agentic-workflows-in-algorithmic/index.md:29-36`, `data/ocr/9dc9802a5c8e8492f984cb64317ca635c2d195aaa827d8b72e7d3e96afc8e35b.txt:32-36`, `data/ocr/bebe72ff09d03a27a4768578b93b124158704b014e3a42375bef68abef75af62.txt:2-13`, `data/ocr/bebe72ff09d03a27a4768578b93b124158704b014e3a42375bef68abef75af62.txt:14-27`, `data/ocr/bebe72ff09d03a27a4768578b93b124158704b014e3a42375bef68abef75af62.txt:31-52`, `data/ocr/f1aa8219832a52a9d58b319f0b0791bfe6e0162bb90114920ceddb6db3c6a9c2.txt:2-9`, `downloads/gdrive/strategy91__1f9zJX87ZN0jfM9TRzTLiSB_7rT19J2ix/src/Strategies/Strategy91.cs:15-56`, `downloads/gdrive/strategy91__1f9zJX87ZN0jfM9TRzTLiSB_7rT19J2ix/src/Strategies/Strategy91.cs:61-107`, `downloads/gdrive/strategy91__1f9zJX87ZN0jfM9TRzTLiSB_7rT19J2ix/src/Strategies/Strategy91.cs:119-166`, `downloads/gdrive/strategy91__1f9zJX87ZN0jfM9TRzTLiSB_7rT19J2ix/src/Strategies/Strategy91.cs:178-231`, `downloads/gdrive/strategy91__1f9zJX87ZN0jfM9TRzTLiSB_7rT19J2ix/src/Strategies/Strategy91.cs:236-270`, `downloads/gdrive/strategy91__1f9zJX87ZN0jfM9TRzTLiSB_7rT19J2ix/src/Strategies/Strategy91.cs:276-330`, `downloads/gdrive/strategy91__1f9zJX87ZN0jfM9TRzTLiSB_7rT19J2ix/src/Strategies/Strategy91.cs:336-352`, `downloads/gdrive/strategy-90-txt__1vSeF-eJvRG5eeK8VNv6auur8nsQz2sHn/Strategy 90_txt.txt:15-17`, `downloads/gdrive/strategy-90-txt__1vSeF-eJvRG5eeK8VNv6auur8nsQz2sHn/Strategy 90_txt.txt:119-141`, `forwardtest/README.md:9-13`, `forwardtest/book.csv:1-257`.

**Files.** [`Strategy91.cs`](../../downloads/gdrive/strategy91__1f9zJX87ZN0jfM9TRzTLiSB_7rT19J2ix/src/Strategies/Strategy91.cs), [`Strategy 90_txt.txt`](../../downloads/gdrive/strategy-90-txt__1vSeF-eJvRG5eeK8VNv6auur8nsQz2sHn/Strategy%2090_txt.txt).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 61 | 2019-01-01 to 2026-11-13 |  |  |  | no_trades |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 37-minute bars; `FdLookback=66`, `FdCriticalLower=48`, `FdCriticalUpper=100`, `AtrMult=18.7`, `StopLossTicks=20`, `AdxPeriod=14`, `AdxThreshold=21`, `TradeOnSunday=true`, `TradeOnMonday=true`, `TradeOnTuesday=true`, `TradeOnWednesday=true`, `TradeOnThursday=true`, `TradeOnFriday=true`, `TradeOnSaturday=false`, `StartHour=1`, `EndHour=24`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `AtrPeriod=14`, `SmaPeriod=20`, `FdExitMargin=0.1`, `FirstSegmentBars=2`, `SecondSegmentBars=4`, `ThirdSegmentBars=8`, `FourthSegmentBars=16`, `FifthSegmentBars=32`, `ZeroRangeFallback=1e-05`.
- **To know before running it:** Published clock zone unspecified; parity uses 01:00–24:00 Central as displayed, with the Eastern interpretation also in the grid. Author used Standard fills; study uses High with one-minute fills. FD range indexing repeatedly samples bars at the beginning of the loaded history. Signal exits name the initial entry tags even after a flip.
- **State:** installed; the trade-list comparison with the author's class is queued.
