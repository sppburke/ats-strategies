## The strategies, best forward-test rank first

Three kinds of numbers appear in the sections below ("Which numbers come from which method"). The results tables and the yearly tables are back-tests of one contract with fills on one-minute bars and costs charged per fill. The lines under "How the settings were chosen" come from the optimizer's grid, which uses the Analyzer's standard fills and an approximate cost. The size tables price the one-minute-fill trade lists again at larger sizes.

In the results tables, "Sharpe" is the annualized Sharpe ratio of daily net profit over every session day of the period, including days without a trade. "Since 2024" is 2024-01-01 to 2026-11-13. "Trades priced" counts the trades the cost model can price ("Trades the model cannot price"). "Gross", "Cost" and "Net" are ticks per priced trade. "Daily sd" is the standard deviation of the daily net profit in dollars, and "Max drawdown" the largest fall of the cumulated daily net profit in dollars.

<<forward>>

**How trades end, with the reference set-up and with the delivered settings.** The form of the entry rule is the same in both. What the settings change is which signals become entries, the trading window and how a trade ends. The table gives each run's trades as the Analyzer lists them (all of them, also the few the cost model cannot price), their shares by the name of the order that closed them, and the median time in a trade. The names are the strategy's own signal names and NinjaTrader's ("Exit on session close" is the platform closing the position at the end of the trading session). A strategy whose delivered settings are the reference set-up has one row per instrument.

Each section also has a table of holding times: the median time in a trade, the time within which nine trades in ten end, the number of trades held more than ten hours with the profit they bring, and the calendar year with the most profit. Its profit figures are the Analyzer's, before the cost model's costs, so they are larger than the net figures of the results tables. Where a section has an "Alternative", its rows carry that label in every table of the section; the summary and the capacity tables of this document use the delivered settings only.

<<exits>>

<<sections>>
