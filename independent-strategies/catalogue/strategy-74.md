# Strategy 74: the author's open-source classes

Written 2026-12-01 20:35 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-74.md`](../../strategies/strategy-74.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 74 | NQ | Observe | live | 4 | 2 | 50 | 1.1 | $640 | $160 | -$6,675 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 99). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy74`

*Version:* the author's release.

Strategy74 checks two tick series for a possible reversal at each primary bar close. A Doji on the longer series allows a directional candlestick pattern on the shorter series to trigger a market entry.

- **Entry rule:** Each of four independent conditions requires the current 9,999-tick Doji output to equal 1. On the 1,111-tick series, a current BullishEngulfing reading of 1 calls EnterLong, as does a ThreeWhiteSoldiers reading of 1. A BearishEngulfing reading of 1 calls EnterShort, as does a ThreeBlackCrows reading of 1. The source checks these four confirmations in that order. Each match draws a vertical line at zero bars ago using the same drawing tag and submits a market entry with an empty signal name.
- **Exits:** An accepted opposite entry can reverse an open position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable NinjaTrader’s session-close handling. The source contains no explicit exit order, stop loss or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The strategy returns on every nonprimary update. It also returns if CurrentBars[0] is below 1, CurrentBars[1] is below 0 or CurrentBars[2] is below 0. It defines no clock or weekday filter. The bundled indicator tests a pattern only if that indicator has flagged neither of its two previous bars. It recognizes a Doji when the absolute open-to-close distance is at most 7% of the high-to-low range. The Doji uses trend strength for its initial bar count. The four directional patterns use it to identify the preceding swing trend.
- **Size:** Both entry methods pass Convert.ToInt32(DefaultQuantity). EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit accepted entries on each side. The author tested one contract per instrument.
- **Documented set-up:** The October 17, 2023 release table covers October 16, 2022 through October 15, 2023. It lists 41-minute primary bars for NQ and MNQ, 58-minute bars for ES, MES, EMD, M2K and RTY, 38 minutes for MYM and 19 minutes for NKD. All five patterns use trend strength 4. The archived Strategy74 class enables the native session-close exit with a 30-second setting. The November 2026 deployment lists NQ. The archive gives no trading window or primary bar period for that deployment.
- **Needs:** The class uses NinjaTrader’s CandlestickPattern indicator on two added NQ 12-23 Last series. It needs historical trade ticks to build the 1,111-tick confirmation bars and the 9,999-tick Doji bars. All five indicators use the corresponding Closes series.
- **Limits:** The archived class names NQ for both secondary series even when the primary instrument changes. The author instructs readers to change the embedded series when applying the rules to a different instrument. The code reads each indicator at [0] without requiring both tick series to close together or the pattern to have just appeared.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-74.md:7-13`, `strategies/strategy-74.md:24-33`, `strategies/strategy-74.md:35-41`, `forwardtest/book.csv:99-99`, `content/strategy-descriptions/2023-10-17-automated-trading-strategy-74-hunting/index.md:106-110`, `data/ocr/a0ac081ed2a7196d98afb4ce9b80c3a697cb285a5e53deb8d9900c7ecec86f54.txt:2-10`, `content/strategy-descriptions/2023-10-17-automated-trading-strategy-74-hunting/index.md:114-142`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Strategies/Strategy74.cs:28-60`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Strategies/Strategy74.cs:62-85`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Strategies/Strategy74.cs:87-121`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@CandlestickPattern.cs:282-286`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@CandlestickPattern.cs:297-311`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@CandlestickPattern.cs:377-397`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@CandlestickPattern.cs:477-492`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@CandlestickPattern.cs:510-519`.

**Files.** [`Strategy74.cs`](../../downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Strategies/Strategy74.cs), [`@CandlestickPattern.cs`](../../downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@CandlestickPattern.cs), [`@MAX.cs`](../../downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@MIN.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 41 | 2019-01-01 to 2026-11-13 | 22 | $11,925 | 0.18 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 12-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 41-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `DojiTrendStrength=4`, `BullishEngulfingTrendStrength=4`, `ThreeWhiteSoldiersTrendStrength=4`, `BearishEngulfingTrendStrength=4`, `ThreeBlackCrowsTrendStrength=4`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Needs tick data: the 1,111-tick and 9,999-tick Last bars supply all five candlestick signals.
- **Comparison with the author's class:** 22 identical trades on NQ, 41-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1a`): score 0.21 against -0.14 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.63 against 0.04). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **All trades fall on 2025-11-23 or later:** the delivered version makes 42 on NQ and 4 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy74Optimized.cs`](../optimized-originals/Strategy74Optimized.cs), labeled `Strategy74Optimized`; its defaults are the settings for NQ and MNQ on 24-minute bars. ES and MES: 24-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (42 trades), ES (4 trades).
- **Changed from the reference set-up, NQ and MNQ:** `BearishEngulfingTrendStrength` 4 → 6, `BullishEngulfingTrendStrength` 4 → 3, `ThreeWhiteSoldiersTrendStrength` 4 → 6, bar period (minutes) 41 → 24.
- **Changed from the reference set-up, ES and MES:** `BearishEngulfingTrendStrength` 4 → 6, `BullishEngulfingTrendStrength` 4 → 3, `ThreeWhiteSoldiersTrendStrength` 4 → 6, bar period (minutes) 41 → 24.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 22 | $6 | 0.18 | 0.29 | 1.33 | $12,510 |
| Optimized (delivered) | NQ | 42 | $37 | 0.74 | 1.22 | 2.86 | $14,351 |
| Reference set-up | MNQ | 16 | −$3 | −0.81 | −1.31 | 0.09 | $6,474 |
| Optimized (delivered) | MNQ | 23 | $1 | 0.23 | 0.38 | 1.61 | $3,060 |
| Reference set-up | ES | 5 | −$1 | −0.10 | −0.16 | 0.72 | $7,473 |
| Optimized (delivered) | ES | 4 | $2 | 0.28 | 0.46 | 4.91 | $793 |
| Reference set-up | MES | 6 | $0.3 | 0.36 | 0.47 | 2.13 | $183 |
| Optimized (delivered) | MES | 9 | −$1 | −0.59 | −0.77 | 0.21 | $1,298 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $6 → $37 (Sharpe 0.18 → 0.74, since 2024 0.29 → 1.22); MNQ −$3 → $1 (Sharpe −0.81 → 0.23, since 2024 −1.31 → 0.38); ES −$1 → $2 (Sharpe −0.10 → 0.28, since 2024 −0.16 → 0.46); MES $0.3 → −$1 (Sharpe 0.36 → −0.59, since 2024 0.47 → −0.77). **On MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on MES.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $37 → $36; MNQ $1 → $1; ES $2 → $1; MES −$1 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 57%; MNQ 176%; ES 123%; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $10,440, 2026 $64,021; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $3,820, 2026 −$723.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 30 contracts (capital about $4,664,392, $979 a day); two thirds up to 150 or more (the largest size searched) ($22,990,562, $3,999 a day); the net result a day still grows at 150 contracts, the largest size searched ($22,990,562, $3,999 a day); participation limit: not met even by one contract (52.4% of the entries and 21.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 38 contracts (capital about $748,956, $49 a day); two thirds up to 150 or more (the largest size searched) ($2,948,764, $168 a day); the net result a day still grows at 150 contracts, the largest size searched ($2,948,764, $168 a day); participation limit: up to 1 contract (0.0% of the entries and 0.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 81 contracts (capital about $1,371,243, $109 a day); two thirds up to 150 or more (the largest size searched) ($2,523,172, $192 a day); the net result a day still grows at 150 contracts, the largest size searched ($2,523,172, $192 a day); participation limit: not met even by one contract (25.0% of the entries and 0.0% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (22.2% of the entries and 0.0% of those exits exceed it at one contract).
  - **These capital figures are far too small:** they spread the risk of the months since 2025-11-23 over all sessions since 2019 (MES: 2021-12). On the days on which the class can trade at all the daily standard deviation is larger, and so is the capital a size needs: about 2.8 times on NQ and ES (the square root of 2,035 sessions over about 253).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 15 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.5% late there; 81% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 15 ($541 a day, Sharpe 0.78), two thirds up to 15 ($541 a day, Sharpe 0.78); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 0.0% late there; 91% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 25 ($35 a day, Sharpe 0.26), two thirds up to 30 ($42 a day, Sharpe 0.26).

**Delivered: optimized settings (candidate `s1a`).** On the final comparison it scores 0.21 against −0.14 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.63 and 0.04): on NQ 0.68 over the whole history and 1.13 for 2024-26 (reference set-up: 0.20 and 0.34), on ES 0.26 and 0.43 (−0.14 and −0.23), on MNQ 0.21 and 0.35 (−0.79 and −1.28), on MES −0.61 and −0.80 (0.33 and 0.44). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$1,190 on MES, against $74,461 on NQ, $2,808 on MNQ and $3,097 on ES. **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.55. In 55% of the 210 half/half splits (of 252) in which the rule could choose of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half). **All of its trades fall on 2025-11-23 or later** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting. No set of the grid makes 20 trades in those months on both markets; the choice was made among the sets with at least 5 a year.

How the choice was made and tested:

- Of candidate `s1a`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `BearishEngulfingTrendStrength` 6 (the largest value tested); `BullishEngulfingTrendStrength` 3 (the smallest value tested); `ThreeWhiteSoldiersTrendStrength` 6 (the largest value tested); `BarMinutes` 24 (the smallest value tested).
- Candidate `s1` scored −0.03. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.04. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1a` (delivered) scored 0.21. It was the first study's choice before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- Candidate `s1d` scored 0.14. It was the first study's second candidate before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- Candidate `s2` scored −0.04. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- **The delivered set would not pass the search's own trade floor** (independent review b20): it makes four ES trades in 253 sessions (3.98 a year; the floor is five). It is the choice of the earlier study, stayed in the comparison because its runs had been made, and scored best there; the present search's first choice scores −0.03. The probability of backtest overfitting above belongs to that search.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.14) | $6 (0.18 / 0.29; $12,510; 0.27) | −$3 (−0.81 / −1.31; $6,474; −1.04) | −$1 (−0.10 / −0.16; $7,473; −0.19) | **$0.3 (0.36 / 0.47; $183; 0.38)** |
| `s1` (-0.03) | $17 (0.56 / 0.92; $11,805; 0.70) | −$3 (−0.70 / −1.13; $6,506; −0.84) | −$1 (−0.11 / −0.18; $7,653; −0.20) | **$0.2 (0.23 / 0.30; $183; 0.23)** |
| `s1a` (0.21), delivered | $37 (0.74 / 1.22; $14,351; 0.91) | $1 (0.23 / 0.38; $3,060; 0.28) | $2 (0.28 / 0.46; $793; 0.35) | −$1 (−0.59 / −0.77; $1,298; −0.71) |
| `s1b` (-0.04) | $16 (0.52 / 0.86; $11,805; 0.67) | −$3 (−0.70 / −1.13; $6,506; −0.84) | −$1 (−0.11 / −0.18; $7,653; −0.20) | **$0.2 (0.23 / 0.30; $183; 0.23)** |
| `s1d` (0.14) | **$41 (0.79 / 1.31; $18,606; 0.89)** | **$2 (0.36 / 0.58; $2,030; 0.48)** | −$0.02 (−0.10 / −0.16; $105; −0.23) | **−$1 (−0.48 / −0.63; $1,030; −0.56)** |
| `s2` (-0.04) | $17 (0.56 / 0.92; $11,805; 0.70) | −$3 (−0.72 / −1.17; $6,506; −0.88) | −$1 (−0.11 / −0.18; $7,653; −0.20) | **$0.2 (0.23 / 0.30; $183; 0.23)** |

- Candidate `s1`, what differs from the delivered settings: `ThreeBlackCrowsTrendStrength` 4 → 6, `ThreeWhiteSoldiersTrendStrength` 6 → 4, bar period (minutes) 24 → 41 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `ThreeWhiteSoldiersTrendStrength` 6 → 2, bar period (minutes) 24 → 41 (on every market).
- Candidate `s1d`, what differs from the delivered settings: `BullishEngulfingTrendStrength` 3 → 6, `ThreeBlackCrowsTrendStrength` 4 → 6, `ThreeWhiteSoldiersTrendStrength` 6 → 2 (on every market).
- Candidate `s2`, what differs from the delivered settings: `ThreeBlackCrowsTrendStrength` 4 → 8, `ThreeWhiteSoldiersTrendStrength` 6 → 4, bar period (minutes) 24 → 41 (on every market).
- **On MES the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

**Second grid.** The note written before its runs (a correction made later is marked as one; on that day the study still counted every year since 2019, and the first grid's choice it starts from has changed since):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 432 sets per market.

First-grid choice: BearishEngulfingTrendStrength=6, BullishEngulfingTrendStrength=3, ThreeBlackCrowsTrendStrength=6, ThreeWhiteSoldiersTrendStrength=4, BarMinutes=41 (NQ); BearishEngulfingTrendStrength=6, BullishEngulfingTrendStrength=3, ThreeBlackCrowsTrendStrength=6, ThreeWhiteSoldiersTrendStrength=4, BarMinutes=41 (ES).
Bars: [24, 41, 58] -> [24, 32, 33, 41, 49, 50, 58] (refined: half-gaps (neighbours and midpoints)).

- BearishEngulfingTrendStrength: NQ [6, 8, 10], ES [6, 8, 10] (upper edge, beyond it)
- BullishEngulfingTrendStrength: NQ [1, 2, 3], ES [1, 2, 3] (lower edge, beyond it)
- ThreeBlackCrowsTrendStrength: NQ [6, 8, 10], ES [6, 8, 10] (upper edge, beyond it)
- ThreeWhiteSoldiersTrendStrength: NQ [3, 4, 5], ES [3, 4, 5] (refined: half-gaps)

Sets per market per bar period: 81; per market: 567.

</details>

- **Independent review** ([b17](../optimized-originals/reviews/b17.md), 2026-12-01 05:45; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 1, 7, 10; corrected or answered since: 1, 7, 10. The reviewer on the weight of the evidence (figures as they were on that day): Only 13 sets passed the original NQ five-trades/year screen. No year qualified for walk-forward. Of 126 usable overfitting splits, 70 finished below the median and 56 had empty test halves. The s1b final had just 41/24/2/8 trades on NQ/MNQ/ES/MES. The s1b grid neighborhood averaged 0.821, but all five varying settings were at an edge. Its best 5% supplied 51% of NQ net and 114% of MNQ net. Doubling costs left +$40.29/day NQ and −$0.05 ES. Coverage and small counts dominate the difference between finalists.
- **Independent review** ([b20](../optimized-originals/reviews/b20.md), 2026-12-01 08:50; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 5, 7, 9; corrected or answered since: 5, 7, 9. The reviewer on the weight of the evidence (figures as they were on that day): ES produced just 17 distinct daily outcomes across 432 sets. The delivered 24-minute set made 42 NQ trades and four ES trades. There were 115 losses and one median tie across 210 usable splits. The best 5% supplied 57% of NQ net and 123% of ES net. Doubled costs leave $35.91/$1.47 on the minis and −$0.97 on MES.
