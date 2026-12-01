# Strategy 85: the author's open-source classes

Written 2026-12-01 03:09 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-85.md`](../../strategies/strategy-85.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 85 | NQ | Incubator | live | 44 | 22 | 68.2 | 2.13 | $34,845 | $792 | -$23,180 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 19). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy85v3`

*Version:* version 3.

Strategy85v3 trades divergences between the E-mini Nasdaq-100 and its matching micro contract. It submits opposing market entries and tests the current signed spread against the exit threshold for the primary position’s direction.

- **Entry rule:** With Calculate=Calculate.OnEachTick, only primary updates reach the entry logic. The strategy reads the current primary Close[0] and the latest available secondary Closes[1][0]. It calculates the signed spread as (primary price × 20) − (secondary price × 2 × 10). While Position.MarketPosition is Flat, a spread strictly above EntrySpreadThreshold submits a primary market sell-short and a secondary market buy. A spread strictly below −EntrySpreadThreshold submits a primary market buy and a secondary market sell-short. Equality sends no entry. The primary order is submitted first in either branch.
- **Exits:** A short primary position triggers exits on spread < ExitSpreadThreshold. A long primary triggers exits on spread > −ExitSpreadThreshold. Equality leaves the spread exit inactive. The code tests the current spread on each eligible update, so an unchanged spread can qualify for exit when ExitSpreadThreshold exceeds EntrySpreadThreshold. The code calls ExitLong and ExitShort for the NQ Entry signal, then ExitLong and ExitShort with quantity 1 for the MNQ Entry signal. All four are market-exit calls. The two three-argument calls name MNQ Entry but supply no secondary series index. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable native session-close handling. The source specifies no price stop or target.
- **Filters and limits:** Both CurrentBars[0] and CurrentBars[1] must be at least 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The source has no clock window, weekday test or P&L limit. It logs the observed spread when the absolute change since the last logged value exceeds 1. That test does not gate orders.
- **Size:** Each primary entry uses DefaultQuantity. Each secondary entry specifies series 1 and DefaultQuantity × 10. At DefaultQuantity=1 the entry orders request one NQ and ten MNQ contracts. The two entries are submitted separately.
- **Documented set-up:** The August 2024 release tested NQ 09-24 against MNQ from June 30 through August 20, 2024. Its optimization table includes 55-minute NQ with EntrySpreadThreshold=30 and ExitSpreadThreshold=40, as well as other exit levels at that period. The release also illustrates an optimizer search with entry 10–120 by 10, exit 10–70 by 5 and period 5–100 by 5. The author identified the period as minutes in October. The source defaults are EntrySpreadThreshold=90, ExitSpreadThreshold=26 and MnqInstrumentName="MNQ 09-24". The author instructs readers to update the micro contract month. The October 2026 forward-test listing identifies NQ. The source does not say which intraday window applied to either test.
- **Needs:** The strategy uses no indicators. It adds a one-minute series for MnqInstrumentName. Primary tick updates can move the spread across a threshold before bar close, and the code uses the latest available secondary value without checking for a matching timestamp. Reproducing those intrabar decisions requires tick-level updates.
- **Limits:** The code checks the primary position before entry and exit. It contains no separate test that the secondary leg filled or flattened. A literal quantity of one is passed on the explicit exits naming the micro entry even when its original entry quantity was ten. The author reported in October 2024 that live and simulated forward results differed.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy85__1PjRwC7BeAasGF0LDSzjNqD7cVs2ZBwzo/src/Strategies/Strategy85v3.cs:25-46`, `downloads/gdrive/strategy85__1PjRwC7BeAasGF0LDSzjNqD7cVs2ZBwzo/src/Strategies/Strategy85v3.cs:48-79`, `downloads/gdrive/strategy85__1PjRwC7BeAasGF0LDSzjNqD7cVs2ZBwzo/src/Strategies/Strategy85v3.cs:89-104`, `downloads/gdrive/strategy85__1PjRwC7BeAasGF0LDSzjNqD7cVs2ZBwzo/src/Strategies/Strategy85v3.cs:106-130`, `content/newsletter/2024-08-22-automated-trading-strategy-85-a-spread/index.md:32-34`, `content/newsletter/2024-08-22-automated-trading-strategy-85-a-spread/index.md:50-56`, `content/newsletter/2024-08-22-automated-trading-strategy-85-a-spread/index.md:89-97`, `content/newsletter/2024-08-22-automated-trading-strategy-85-a-spread/index.md:105-129`, `content/newsletter/2024-08-22-automated-trading-strategy-85-a-spread/index.md:148-154`, `data/ocr/da494e99311d8e60c1e40ecd79b9960879423064e842c1a6ea9cfde036e2ce81.txt:1-13`, `content/newsletter/2024-08-22-automated-trading-strategy-85-a-spread/comments.md:43-55`, `strategies/strategy-85.md:19-31`, `forwardtest/strategy/strategy-85.md:20-22`.

**Files.** [`Strategy85v3.cs`](../../downloads/gdrive/strategy85__1PjRwC7BeAasGF0LDSzjNqD7cVs2ZBwzo/src/Strategies/Strategy85v3.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 55 | 2019-01-01 to 2026-11-13 | 3,680 | -$65,245 | -1.32 |  |

The class at its code defaults with one change: the contract month written into its code (`MNQ 09-24`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 2,924 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 55-minute bars; `EntrySpreadThreshold=30`, `ExitSpreadThreshold=40`, `MnqInstrumentName=MNQ 12-26`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PrimaryPointValue=20`, `SecondaryPointValue=2`, `SecondarySpreadContracts=10`, `SecondaryEntryQuantityMultiplier=10`, `SecondarySignalExitQuantity=1`.
- **To know before running it:** Adds another instrument: MNQ 12-26. Adds another instrument: MES 12-26 on ES through MnqInstrumentName. Needs tick data: Calculate.OnEachTick can detect a temporary divergence between primary bar closes. Historical minute-only processing can produce different orders. Secondary history limits the common test window. The supplied data store starts MNQ on 2019-05-06 and MES on 2021-12-01. Data availability is recorded in lib/mkqueue.py:9–12. The explicit exits naming MNQ Entry pass quantity one and lack a secondary series index. Verify secondary exits and leg-level fills in NinjaTrader. Trades two instruments at once: one mini and ten matching micros on opposite sides (NQ/MNQ or ES/MES). No separate micro runs: the micro contract is the second leg of the trade.
- **Comparison with the author's class:** 3,859 identical trades on NQ, 55-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
