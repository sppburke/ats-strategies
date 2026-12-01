# Strategy 253: the author's open-source classes

Written 2026-12-01 08:35 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-253.md`](../../strategies/strategy-253.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy253`

*Version:* the author's release.

Holds NQ in a selected direction ahead of scheduled FOMC, CPI and payrolls releases, with a long bias by default. The event clock determines when to enter and leave, and a protective stop limits the overnight hold.

- **Entry rule:** On each eligible primary bar close, convert Time[0] to Eastern and find the first event strictly after that close. The close must be at or after the event minus WindowHours, strictly before the event minus ExitMinutesBefore, and at or after the previous event plus NoEntryMinutesAfter if one exists. While flat, submit an Eve market entry if the next event is unfinished and the daily halt is clear. Direction=EveDirection.Long calls EnterLong, and the Short choice calls EnterShort. A session-close or other temporary flatten can allow another entry for the same event.
- **Exits:** For a fresh entry, set a stop loss at StopPoints divided by TickSize, rounded to the nearest whole tick with a one-tick minimum. While holding, submit a PreEventExit market exit on the first eligible close outside the window or when the next event differs from the one held for. The native session exit uses IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. A PreEventExit or an exit whose name contains “stop” without regard to case ends the attempt for that event. On a real-time restart with an adopted position still inside the window, re-arm a stop-market for the held quantity at the average position price minus StopPoints for a long or plus StopPoints for a short, rounded to tick size.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=2 and EntriesPerDirection=1. A primary bar with CurrentBar at least BarsRequiredToTrade resets the halt and records realized cumulative strategy P&L only when Bars.IsFirstBarOfSession is true. A change from that baseline at or below minus DailyLossLimit latches the halt for the session and blocks fresh entries. DailyLossLimit=1000. Malformed calendar entries are logged and skipped, and the class sorts the valid dates before trading.
- **Size:** DefaultQuantity=1. Normal market entries use the platform strategy quantity, with no quantity argument. The author specifies one NQ contract per entry. An adopted position keeps its actual quantity for the restart stop.
- **Documented set-up:** On October 27, 2026 the author started the simulation with one NQ contract. The November 11 installation instructions specify one-minute NQ bars on CME US Index Futures ETH with the default inputs. WindowHours=24, ExitMinutesBefore=5, NoEntryMinutesAfter=30, Direction=EveDirection.Long, StopPoints=200 and DailyLossLimit=1000. EventTimes="2026-06-17 14:00;2026-07-02 08:30;2026-07-14 08:30;2026-07-29 14:00;2026-08-07 08:30;2026-08-12 08:30;2026-09-04 08:30;2026-09-11 08:30;2026-09-16 14:00;2026-10-02 08:30;2026-10-14 08:30;2026-10-28 14:00;2026-11-06 08:30;2026-11-10 08:30;2026-12-04 08:30;2026-12-09 14:00;2026-12-10 08:30". The event times are Eastern. The FOMC release is at 13:00 Central, and CPI and payrolls are at 07:30 Central. The default cutoff is 12:55 or 07:25 Central, five minutes before release. The documented daily CME break is 16:00–17:00 Central.
- **Needs:** Uses a single primary bar series, the configured platform time zone and the Eastern Standard Time zone. The event schedule comes from the EventTimes string. There are no indicator calls, added data series or intrabar tick inputs. The class writes execution and session CSV logs under Documents/ATS/{Name}.
- **Limits:** The shipped calendar begins June 17, 2026 and ends December 10, 2026. The operator must extend it for subsequent releases. A close-time comparison acts only on an available bar. If timezone conversion fails the class uses the supplied timestamp. IsInstantiatedOnEachOptimizationIteration=false and DataLoaded clears the event list but leaves the completed-event set intact. A reused instance can therefore skip events completed in an earlier iteration.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-253.md:18-32`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:123-135`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:147-159`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:165-174`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:14-48`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:50-85`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:91-109`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:111-149`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:150-180`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:183-215`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:217-239`.

**Files.** [`Strategy253.cs`](../../downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 1 | 2019-01-01 to 2026-11-13 | 22 | $7,885 | 0.12 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 1-minute bars; `EventTimes=2026-06-17 14:00;2026-07-02 08:30;2026-07-14 08:30;2026-07-29 14:00;2026-08-07 08:30;2026-08-12 08:30;2026-09-04 08:30;2026-09-11 08:30;2026-09-16 14:00;2026-10-02 08:30;2026-10-14 08:30;2026-10-28 14:00;2026-11-06 08:30;2026-11-10 08:30;2026-12-04 08:30;2026-12-09 14:00;2026-12-10 08:30`, `WindowHours=24`, `ExitMinutesBefore=5`, `NoEntryMinutesAfter=30`, `Direction=Long`, `StopPoints=200`, `DailyLossLimit=1000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MinimumStopTicks=1`.
- **To know before running it:** Trades only on dates written into the code. The shipped EventTimes calendar is editable and in Eastern time. It covers 17 releases from June 17 through December 10, 2026. Only 14 fall inside the study dates, and a holding window may start before a release date. IsInstantiatedOnEachOptimizationIteration=false, and DataLoaded clears only the parsed calendar. On a reused instance, doneEvents can suppress entries for completed releases in later parameter combinations. Running each combination on a fresh instance avoids this carry-over. The supplied property reader skips EventTimes because its Display name contains a semicolon. Its default parser also stops at the first semicolon in the calendar string. Building the comparison and grid from this entry requires a reader that handles quoted strings.
- **Comparison with the author's class:** 22 identical trades on NQ, 1-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1a`): score 0.19 against 0.14 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.19 against 0.14). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **All trades fall on 2026-06-16 or later:** the delivered version makes 25 on NQ and 26 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy253Optimized.cs`](../optimized-originals/Strategy253Optimized.cs), labeled `Strategy253Optimized`; its defaults are the settings for NQ and MNQ on 2-minute bars. ES and MES: 2-minute bars, and set `StopPoints=64`, `DailyLossLimit=200`. **On the micros the settings in account currency are one tenth:** MNQ `DailyLossLimit=100`; MES `DailyLossLimit=20` (set them; nothing is converted by itself).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `StopPoints`, `DailyLossLimit` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (25 trades), ES (26 trades).
- **Changed from the reference set-up, NQ and MNQ:** `ExitMinutesBefore` 5 → 2, `StopPoints` 200 → 320, bar period (minutes) 1 → 2.
- **Changed from the reference set-up, ES and MES:** `ExitMinutesBefore` 5 → 2, `StopPoints` 40 → 64, bar period (minutes) 1 → 2.
- **On the micros** these settings are in account currency and are divided by ten: `DailyLossLimit`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 22 | $4 | 0.12 | 0.19 | 1.21 | $16,490 |
| Optimized (delivered) | NQ | 25 | $5 | 0.14 | 0.23 | 1.23 | $16,076 |
| Reference set-up | MNQ | 22 | $0.4 | 0.11 | 0.18 | 1.20 | $1,660 |
| Optimized (delivered) | MNQ | 25 | $0.5 | 0.14 | 0.23 | 1.22 | $1,610 |
| Reference set-up | ES | 23 | −$0.3 | −0.02 | −0.04 | 0.96 | $6,926 |
| Optimized (delivered) | ES | 26 | $0.2 | 0.01 | 0.02 | 1.02 | $7,946 |
| Reference set-up | MES | 23 | −$0.1 | −0.04 | −0.06 | 0.94 | $703 |
| Optimized (delivered) | MES | 26 | −$0.01 | −0.00 | −0.01 | 0.99 | $811 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $4 → $5 (Sharpe 0.12 → 0.14, since 2024 0.19 → 0.23); MNQ $0.4 → $0.5 (Sharpe 0.11 → 0.14, since 2024 0.18 → 0.23); ES −$0.3 → $0.2 (Sharpe −0.02 → 0.01, since 2024 −0.04 → 0.02); MES −$0.1 → −$0.01 (Sharpe −0.04 → −0.00, since 2024 −0.06 → −0.01).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $5 → $4; MNQ $0.5 → $0.4; ES $0.2 → −$0.2; MES −$0.01 → −$0.1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 230%; MNQ 236%; ES 2196%; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $0, 2026 $9,959; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $0, 2026 $430.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $221,779, $9 a day); two thirds up to 11 ($1,218,965, $36 a day); most net result a day at 29 contracts ($3,213,153, $53 a day); participation limit: not met even by one contract (0.0% of the entries and 20.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $45,305, $2 a day); two thirds up to 25 ($282,924, $8 a day); most net result a day at 78 contracts ($882,292, $14 a day); participation limit: up to 1 contract (0.0% of the entries and 0.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $44,720, $0.2 a day); two thirds up to 1 ($44,720, $0.2 a day); most net result a day at 2 contracts ($89,458, $0.2 a day); participation limit: up to 2 contracts (0.0% of the entries and 0.0% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 1 contract (0.0% of the entries and 0.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the largest size of the tested ladder that still does; 8.0% late there; 100% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 3 ($15 a day, Sharpe 0.15), two thirds up to 4 ($16 a day, Sharpe 0.12); ES: at least nine tenths of the executed exits on time up to 75 contracts (the largest size of the tested ladder that still does; 3.8% late there; 79% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 2 ($1 a day, Sharpe 0.03), two thirds up to 2 ($1 a day, Sharpe 0.03).

**Delivered: optimized settings (candidate `s1a`).** On the final comparison it scores 0.19 against 0.14 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.19 and 0.14): on NQ 0.24 over the whole history and 0.40 for 2024-26 (reference set-up: 0.24 and 0.40), on ES 0.05 and 0.08 (−0.03 and −0.04), on MNQ 0.24 and 0.39 (0.24 and 0.39), on MES 0.04 and 0.05 (−0.05 and −0.07). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$10 on MES, against $9,959 on NQ, $968 on MNQ and $430 on ES. **All of its trades fall after 2026-06-16** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting.

How the choice was made and tested:

- Of candidate `s1a`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `ExitMinutesBefore` 2 (the smallest value tested); `StopPoints` 320 (the largest value tested).
- Candidate `s1` scored 0.00. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.00. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1a` (delivered) scored 0.19. It was the first study's choice before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- Candidate `s1d` scored 0.14. It was the first study's second candidate before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- **Orders worked over minutes do not fit this class:** it leaves before a scheduled announcement, and an order spread over ten minutes would still hold contracts at the announcement. The worked sizes above do not know that deadline; an independent review found two contracts on each mini as the largest tested size that keeps to it. All of its scheduled events lie before the day the author published it (2026-11-11).

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.14) | $4 (0.12 / 0.19; $16,490; 0.32) | $0.4 (0.11 / 0.18; $1,660; 0.31) | −$0.3 (−0.02 / −0.04; $6,926; −0.04) | −$0.1 (−0.04 / −0.06; $703; −0.06) |
| `s1` (0.00) | no trade | no trade | no trade | no trade |
| `s1a` (0.19), delivered | $5 (0.14 / 0.23; $16,076; 0.32) | $0.5 (0.14 / 0.23; $1,610; 0.32) | $0.2 (0.01 / 0.02; $7,946; 0.06) | −$0.01 (−0.00 / −0.01; $811; 0.04) |
| `s1b` (0.00) | no trade | no trade | no trade | no trade |
| `s1d` (0.14) | $4 (0.11 / 0.18; $16,681; 0.27) | $0.4 (0.11 / 0.17; $1,668; 0.27) | −$0.1 (−0.01 / −0.01; $7,869; 0.03) | −$0.1 (−0.03 / −0.04; $800; 0.00) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `WindowHours` 24 → 16 (on every market).
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `StopPoints` 320 → 260, `WindowHours` 24 → 16, bar period (minutes) 2 → 1; ES and MES: `StopPoints` 64 → 52, `WindowHours` 24 → 16, bar period (minutes) 2 → 1.
- Candidate `s1d`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `ExitMinutesBefore` 2 → 5, bar period (minutes) 2 → 1 (on every market).

- **Independent review** ([b17](../optimized-originals/reviews/b17.md), 2026-12-01 05:45; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 8, 15; corrected or answered since: 3, 8, 15. The reviewer on the weight of the evidence (figures as they were on that day): Only 32/200 sets qualified. Five neighbors ranged from −0.229 to +0.746. The entire $9,959 NQ net came in 2026. One November 9 trade grossed $15,810. The best 5% supplied 230% of NQ net and 2,196% of ES net. Doubled costs left +$4.46/day NQ and −$0.17 ES. The supplied calendar provides no post-publication trade in the test window.
