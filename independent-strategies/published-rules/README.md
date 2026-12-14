# Published-rule strategies for NinjaTrader 8

Six independent strategy classes implement trading rules from the December ATS descriptions. The Python runner implements three portfolio selectors and two entry filters. All use local inputs. Code is available under the [0BSD license](../LICENSE).

## Strategy Analyzer handoff

Copy the seven C# files in this directory and the supplied [Strategy210AIndep.cs](../Strategy210AIndep.cs) to the NinjaTrader user folder under `bin/Custom/Strategies`. If a copy of Strategy210AIndep.cs is already installed, update that copy so the entry filter used by 292 is available. Compile in the NinjaScript Editor with F5. Select a class by its exact name below.

| Strategy Analyzer name | Instrument and Last bars | Default signal and parameters to optimize |
|---|---|---|
| `Strategy223WednesdayShort` | One instrument per run, 1 minute | Short during Wednesday 19:00–20:00 UTC. Outside the window, target flat. Parameters are `TradingDayUtc`, `StartHourUtc`, `StartMinuteUtc`, `DurationMinutes`, and `OrderQuantity`. The publication labels the deployment multi-asset and leaves its basket unspecified. |
| `Strategy182PortfolioAcceleration` | NQ, 60 minutes | Compare two consecutive blocks of `ComparisonHours` (6 by default) of portfolio P&L. Follow two gains or two losses only when the more recent move is larger in magnitude. Otherwise go flat. |
| `Strategy184PortfolioMomentum8` | NQ, 60 minutes | Follow portfolio P&L over `LookbackHours` (8). Stay flat when absolute portfolio P&L is at or below `NoiseMultiplier` (1) × sample SD over `NoiseWindowHours` (168) × square root of the lookback. |
| `Strategy185PortfolioMomentum36` | NQ, 60 minutes | Same rule as 184, with `LookbackHours` set to 36. Comparing 184 and 185 at identical settings is a useful control. |
| `Strategy287AdaptiveCrude` | CL, 60 minutes | Use CL-strategy P&L to generate 25 signals. Select the signal with the largest trailing sum of subsequent CL price moves in its direction. The independent grid uses `LookbackBaseHours` (3) × 1, 2, 4, 8, 16 and five noise multipliers from `NoiseStart` (0) in increments of `NoiseStep` (0.5). `NoiseWindowHours` defaults to 168, `TrainingBars` to 120 and `MinimumTrainingBars` to 24. |
| `Strategy292ConfirmedFlow` | NQ, 1 minute | Apply the independent 210A entry and exit rules. Accept an entry only when its direction agrees with the displacement across `ConfirmationWindow` (8) completed higher-bar intervals of `ConfirmationMinutes` (15). These settings are independent choices. The inherited entry window is 09:35–15:55 on the NinjaTrader **platform clock**. |

223 and 292 require only the price series. 223 uses the platform time-zone setting to convert bar times to UTC. It evaluates at bar close, so a market order can fill later if a bar is missing. 292 builds its confirmation bars from completed primary minutes, anchored to the trading session. A new session or missing minute resets the confirmation history. Its default needs nine complete 15-minute bars and a subsequent one-minute bar before confirmation is available. Baseline 210A continues to allow all entries that pass its existing rules.

For **182, 184, 185 and 287**, set `InputCsvPath` to an absolute path on the machine running NinjaTrader. Use an ETH trading-hours template with session starts on whole UTC hours. On the reference instrument (NQ for 182, 184 and 185, CL for 287), session ends must also fall on whole UTC hours. On other instruments, full UTC hours before a partial session close remain usable. All four use bar-close decisions, one contract per entry and a cap of one by default. `ContractsPerEntry` and `MaxContracts` control additions on subsequent same-direction signals. The strategies request a flat position at the session end or when an hour has no input row. A missing or malformed input file, or bars other than 60 minutes, stops the run with an error. The input is read once per run for repeatable Analyzer comparisons.

287 scores each candidate's **previously issued** signal against the following contiguous bar of the chart's instrument, close minus open, in gross points. Session breaks earn no return. Equal scores favor the shorter lookback and then the smaller noise multiplier. The publication leaves the grid values, scoring interval and treatment of costs open. Set Analyzer commissions and slippage explicitly when evaluating executed trades.

Rule sources include the [array strategy descriptions](https://automatedtradingstrategies.substack.com/p/array-strategies-the-most-asked-about) and [Strategy 292 description](https://automatedtradingstrategies.substack.com/p/navier-stokes-update-is-the-singularity). The portfolio-fed strategies reproduce the published decision structure on whichever trade history you supply. The publisher used its own forward-test book.

## Historical inputs

The input files are not in this repository. The command below rebuilds all five in `research-inputs/` from the local back-test archive; [PER-FUTURE-MANIFEST.addendum.json](../../PER-FUTURE-MANIFEST.addendum.json) lists the SHA-256 of the two hourly files the study used (`csv_inputs`). They cover **2023-05-15 05:00 UTC through 2026-11-13 23:00 UTC**, with an exclusive endpoint for trade timestamps.

| File | Use |
|---|---|
| `seven_hourly.csv` | Ready-to-use `InputCsvPath` for 182, 184 and 185. Hourly realized P&L from the seven existing portfolio deployments. |
| `cl_example_hourly.csv` | Ready-to-use `InputCsvPath` for 287. A separate illustrative CL book from the archived plain Strategy 3, 30 and 31 CL backtests. |
| `seven_trades.csv` | 6,518 timestamped simulated closed trades from the portfolio. Input to Swing Watch and to the hourly builder. |
| `seven_daily.csv` | Completed daily portfolio results per strategy, used by the Python rules. |
| `seven_roster.csv` | Fixed seven-strategy comparison universe. For the S1 example, all seven are eligible Front Page candidates, a local assumption. |

To reproduce these files, set `ARCHIVE_ROOT` to the folder of the back-tests of 17 November 2026 and run this command in this directory, using a new output directory.

```sh
python3 prepare_archive_inputs.py "$ARCHIVE_ROOT" ./research-inputs
```

The preparation script names every original run. It writes temporary files next to the output directory and in the system's temporary directory and removes them. The input ledger uses the exported one-contract simulated P&L less the archive's round-turn commission and one tick per contract. For FDAX it converts using the last available ECB EUR/USD observation **before** the exit date, then rounds to USD cents. This prevents an intraday signal from seeing an exchange rate released later that day. The seven-strategy membership is fixed retrospectively. Evaluation of strategy selection should account for that choice. The CL example uses a separate 5,091-trade history.

For a different portfolio, supply a CSV containing `exit_time,instrument,pnl`. Use offset-aware timestamps, consistent account currency and one row per completed trade. Set coverage to an interval during which the strategies were continuously observed. For CL-strategy input, add `--cl-feed` and include instrument root `CL`.

```sh
python3 build_hourly_pnl.py closed_trades.csv hourly.csv --start 2025-01-01T00:00:00Z --end 2026-01-01T00:00:00Z
```

Hourly CSV columns are `hour_end_utc,portfolio_pnl,cl_pnl`. A decision at time T may use trades closed during the clock hour ending at T. The builder assigns a fill timestamped exactly T to the next hour. Within declared coverage an observed hour with zero realized P&L gets an explicit zero. In the seven-strategy file the CL column is empty because that portfolio has no CL component. A missing hour in a custom file invalidates signal windows that span it. Frozen inputs should be rebuilt for each separate observation interval if the ledger has an outage.

## Portfolio selectors and filters

Run `portfolio_rules.py` with Python 3.10+ and IANA time zone data. It emits JSON. The selector modes return strategy IDs to run next. The Swing Watch mode returns decisions for each historical entry.

| Name | Mode or result | Rule |
|---|---|---|
| S1 Winning Days | `s1` | Daily, choose one eligible Front Page strategy with the highest winning-day share. The independent default requires 20 observed trading days. |
| A3 Smallest Average Week | `a3` | Weekly, require at least 20 calendar days and at least half of completed traded weeks positive. Pick up to three candidates with the lowest average weekly P&L. |
| A4 Lowest Profit Factor | `a4` | Weekly, apply the consistency and age filters, require at least four traded weeks and take up to six candidates with the lowest profit factor. |
| Swing Watch — Profit Factor Extremes | `swing` → `pf_copy` | Track rolling 20-trade profit factor against prior readings. Enable entries at the bottom quintile and pause at the top quintile. |
| Swing Watch — Deep Dip and Great Day | `swing` → `dip_copy` | Enable entries after a drawdown of two daily P&L standard deviations and pause after a day gaining 1.5 standard deviations. |

The selectors default to a 16:30 America/Chicago decision on weekdays for S1 and Fridays for A3/A4. For Swing Watch, eligibility defaults to lifetime profit factor 0.9–1.1, more than 30 closed trades and at least 60 days. Both filters keep observing skipped trades. An entry decision precedes any outcome with the same timestamp. Daily input rows in the sample become available at 16:05 Central. Results after 16:00 Central belong to the next weekday session for this dataset. Use each mode's `--help` for its optimizer parameters.

```sh
python3 portfolio_rules.py a3 --roster research-inputs/seven_roster.csv --daily research-inputs/seven_daily.csv --as-of 2026-11-06T16:30:00-06:00
python3 portfolio_rules.py swing --roster research-inputs/seven_roster.csv --daily research-inputs/seven_daily.csv --trades research-inputs/seven_trades.csv --as-of 2026-11-13T16:30:00-06:00 --summary-only
```

Rule sources include the [weekly selection article](https://automatedtradingstrategies.substack.com/p/ats-selection-models-what-the-best), [S1 model page](https://atsforwardtest.com/model/m-s1) and [Swing Watch in the members' lab](https://atsforwardtest.com/members).

For a baseline comparison, run the supplied defaults first. Keep upstream trade inputs fixed across parameter trials, reserve later dates for evaluation, and give 287 its training history before the evaluation start. Backtests need the instrument's NinjaTrader price data in addition to the CSVs. The Python regression tests run with `python3 -m unittest discover -s tests`.

## Validation performed

The December 10 source bundle passed 104 assertions in a local C# harness with NinjaTrader API test doubles. The assertions covered UTC and session boundaries, higher-bar timing, input gaps, forward-only CL scoring and order-state transitions. Both hourly files loaded in that harness. Twelve Python tests passed, all four portfolio commands ran on the seven-strategy sample, and the trade, hourly and daily ledgers reconciled. These checks establish implementation behavior only.

A review on December 11, 2026 changed six of the eight C# files. The changed versions compiled in NinjaTrader 8.1.9.1 on December 13 and ran in the Strategy Analyzer on 18 futures the same day. The input files were rebuilt with the command above on December 13 and matched the study's byte for byte.

## Per-future study (December 13, 2026)

The [published-rule addendum](../../PER-FUTURE-OPTIMIZATION.md#published-rule-addendum--december-13-2026) of the per-future study screened the six classes on 18 futures. That screening recommended none of them. The study's versions are in [`../per-future/`](../per-future/), one file for each class and future with a usable setting, each marked "not recommended, not in the basket".

Later the same day the best settings also ran at the study's accurate fill setting, next to all other strategies. The current results are in the [ranking for each future](../../PER-FUTURE-RANKINGS.md).

- The classes run on any instrument. NQ (182, 184, 185, 292) and CL (287) are the markets the rules were described for. On other instruments 182, 184, 185 and 287 still follow the same input file.
- The base `Strategy292ConfirmedFlow` exposes `MinimumStopPoints` (default 1.0) and `OrderQuantity` (default 1) through the hooks in [Strategy210AIndep.cs](../Strategy210AIndep.cs). The per-future files use the values recorded in the manifest. Standalone 210A retains its one-point stop floor and one-contract entry size.
