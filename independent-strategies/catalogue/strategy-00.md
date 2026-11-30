# Strategy 00: the author's open-source classes

Written 2026-11-30 05:07 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-00.md`](../../strategies/strategy-00.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy3v2`

*Version:* version 2.

On enabled weekdays, the strategy trades the direction of Polarized Fractal Efficiency within a same-day time window. Each entry has a tick stop and target, and realized cumulative profit determines how many contracts the next order requests.

- **Entry rule:** At each primary bar close with CurrentBars[0] ≥ 1, test the calendar weekday and time of Times[0][0]. When that day is enabled and Start_Time.TimeOfDay < Times[0][0].TimeOfDay < End_Time.TimeOfDay, compare the current PFE(Close, 14, 10) with its preceding bar value. A strict rise calls EnterLong for a market entry. An equal or lower value calls EnterShort for a market entry. Each call uses OrderQuantity and an empty signal name. The code tests neither the current position nor a crossover. EntriesPerDirection=1 caps accepted same-direction entries.
- **Exits:** At State.DataLoaded the class registers a managed stop-market order and a profit-target limit for all entries using the current SL and TP settings. The source defaults are SL=500 and TP=20, both in ticks. On an entry execution the stop goes SL ticks below a long fill or above a short fill. The target goes TP ticks above a long fill or below a short fill. The stop is submitted with the simulated-stop argument false. StopTargetHandling=StopTargetHandling.PerEntryExecution applies to the two exits. IsFillLimitOnTouch=false disables historical fill-on-touch for the target. An accepted opposite market entry can reverse a position. Crossing End_Time blocks entries and leaves existing protection active. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the platform session-close exit.
- **Filters and limits:** The source sets TradeonSunday=false, TradeonMonday=false, TradeonTuesday=false, TradeonWednesday=false, TradeonThursday=false and TradeonFriday=false. Saturday has no branch. Start_Time=18:15 and End_Time=16:10 use the platform clock. Both boundaries are exclusive and the two comparisons must hold on the same calendar day. BarsRequiredToTrade=20 and EntriesPerDirection=1 apply with EntryHandling=EntryHandling.AllEntries.
- **Size:** OrderQuantity=1 initially. At each primary close four independent comparisons test cumulative realized strategy profit in currency, even before the CurrentBars[0] guard. In order, strict profit above Two_Contract_Minimum=1500 sets two contracts, above Three_Contract_Minimum=2000 sets three, above Four_Contract_Minimum=4000 sets four, and above Five_Contract_Minimum=8000 sets five. The last satisfied comparison wins, so a decline can select a lower qualifying tier. If none qualifies, the previous size persists, including at or below the first threshold.
- **Documented set-up:** The June 29, 2023 release shows NQ 09-23 on 58-minute Last bars from June 24, 2022 through June 23, 2023 using instrument trading hours, Standard fills and Slippage=0. The optimizer panel fixes the four currency thresholds at their source defaults, the stop at 2 ticks and the target at 52 ticks. It shows a 06:15–13:10 window without a timezone label. If this panel follows the Eastern clock the author documented for other backtests, the window is 05:15–12:10 Central. The panel marks each of the six weekday switches for optimization. The source does not say which combination produced the illustrated result.
- **Needs:** The single primary series supplies Close and bar timestamps. NinjaTrader PFE uses its EMA smoothing internally. The download includes the platform PFE and EMA source files. The executable strategy declares Calculate=Calculate.OnBarClose and adds no secondary or tick series.
- **Limits:** All six day switches default to false. Even enabling a day cannot produce an entry with the default 18:15 start and 16:10 end because the code has no midnight-wrap branch. A day must be enabled and the start must precede the end. The source stop and target defaults of 500 and 20 ticks differ from the 2 and 52 ticks used in the release’s optimizer.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-00.md:20-33`, `content/strategy-descriptions/2023-06-29-automated-trading-strategy-00-the/index.md:2-5`, `content/strategy-descriptions/2023-06-29-automated-trading-strategy-00-the/index.md:82-86`, `content/strategy-descriptions/2023-06-29-automated-trading-strategy-00-the/index.md:116-128`, `content/strategy-descriptions/2023-06-29-automated-trading-strategy-00-the/index.md:184-186`, `content/strategy-descriptions/2023-06-29-automated-trading-strategy-00-the/index.md:209-213`, `content/strategy-descriptions/2023-06-29-automated-trading-strategy-00-the/index.md:223-229`, `data/ocr/a96c39c3f0b765d82dd9942555d826e80b1c4bcd784d57cf81c28a9e16143412.txt:3-37`, `data/ocr/a96c39c3f0b765d82dd9942555d826e80b1c4bcd784d57cf81c28a9e16143412.txt:44-50`, `content/strategy-descriptions/2023-06-15-automated-trading-strategy-68/index.md:188-193`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:103-105`, `strategies/strategy-3.md:64-67`, `strategies/strategy-3.md:87-96`, `downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/src/Strategies/Strategy3v2.cs:25-57`, `downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/src/Strategies/Strategy3v2.cs:58-83`, `downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/src/Strategies/Strategy3v2.cs:85-115`, `downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/src/Strategies/Strategy3v2.cs:117-175`, `downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/src/Strategies/Strategy3v2.cs:177-237`, `downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/src/Strategies/Strategy3v2.cs:239-317`, `downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/src/Indicators/@PFE.cs:28-60`, `downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/src/Indicators/@PFE.cs:64-81`.

**Files.** [`Strategy3v2.cs`](../../downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/src/Strategies/Strategy3v2.cs), [`@PFE.cs`](../../downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/src/Indicators/@PFE.cs), [`@EMA.cs`](../../downloads/gdrive/strategy-3v2__1OUOeu_YuOd8g8dyRORWu4RZe1mS0aeXQ/src/Indicators/@EMA.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 88 | 2019-01-01 to 2026-11-13 |  |  |  | no_trades |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 58-minute bars; `Two_Contract_Minimum=1500`, `Three_Contract_Minimum=2000`, `Four_Contract_Minimum=4000`, `Five_Contract_Minimum=8000`, `TradeonSunday=false`, `TradeonMonday=true`, `TradeonTuesday=true`, `TradeonWednesday=true`, `TradeonThursday=true`, `TradeonFriday=true`, `SL=2`, `TP=52`, `Start_Time=05:15`, `End_Time=12:10`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`, `QuantityAboveTwoContractMinimum=2`, `QuantityAboveThreeContractMinimum=3`, `QuantityAboveFourContractMinimum=4`, `QuantityAboveFiveContractMinimum=5`.
- **To know before running it:** Sizes itself: the last strictly exceeded cumulative-profit threshold sets the order quantity, which persists if none is exceeded. Fixed DateTime window: both boundaries are exclusive, and overnight windows admit no entries. Entry switches not published: the author's panel varied the six weekday switches and does not state the selection; the reference set-up enables Monday to Friday (Sunday off: the 05:15-12:10 window never falls on a Sunday session), a choice made here.
- **Comparison with the author's class:** 14,179 identical trades on NQ, 58-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
