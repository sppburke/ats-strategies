# A run on simulated accounts: what to run, how, and when to stop

**Purpose.** Every figure of this archive comes from back-tests on the history the settings were chosen on. The cheapest independent evidence is time: run the classes with the strongest evidence on a simulated account with live prices for a few weeks, compare the trades with what the Strategy Analyzer makes of the same days, and measure what the order worker's orders cost. Nothing here trades real money.

**Which classes.** The rule was fixed before this list was made (README of [`optimized-originals/`](../optimized-originals/README.md), "Where the evidence is strongest"): a walk-forward score of the first search of at least 0.5 and a mean score over five neighbouring bar lengths of at least 0.5 on that market; neither test chose the settings. It gives 24 class-markets of 20 classes. A class whose profit depends on the order of prices inside a minute is not in it. All figures are after modeled costs, one contract, 2019 to 2026, in sample.

| Class file (folder `optimized-originals/`) | Market | Bars | To set on ES | Walk-forward / five lengths | Net a day (Sharpe) | Net a day with costs doubled | Trades a week | Median hold | Most contracts at once | Contracts at the participation limit | Note |
|---|---|---:|---|---|---|---:|---:|---:|---:|---:|---|
| `Strategy57Optimized.cs` | NQ | 31 min | the defaults | 1.15 / 1.16 | $55 (0.98) | $49 | 0.9 | 403 min | 1 | 0 | weak evidence (flag of its page) |
| `Strategy63fOptimized.cs` | NQ | 10 min | the defaults | 1.23 / 0.95 | $2 (0.23) | −$1 | 0.6 | 0 min | 1 | 1 | loses with costs doubled |
| `AutoStrategy77Optimized.cs` | NQ | 18 min | the defaults | 0.82 / 1.02 | $128 (1.09) | $122 | 0.9 | 515 min | 1 | 0 |  |
| `Strategy9_EnhancedOptimized.cs` | NQ | 87 min | the defaults | 0.80 / 1.14 | $163 (1.24) | $148 | 2.9 | 248 min | 1 | 0 |  |
| `Strategy3Optimized.cs` | NQ | 88 min | the defaults | 0.80 / 0.78 | $179 (0.65) | $54 | 16.4 | 264 min | 1 | 0 |  |
| `AutoStrategy78Optimized.cs` | NQ | 55 min | the defaults | 1.00 / 0.76 | $117 (0.77) | $91 | 4.0 | 389 min | 1 | 0 |  |
| `Strategy83bOptimized.cs` | NQ | 52 min | the defaults | 0.72 / 0.78 | $60 (1.10) | $57 | 0.5 | 391 min | 1 | 0 | weak evidence (flag of its page) |
| `Strategy6_B_EnhancedOptimized.cs` | NQ | 39 min | the defaults | 1.00 / 0.72 | $106 (0.72) | $80 | 4.8 | 273 min | 1 | 0 |  |
| `Strategy25Optimized.cs` | NQ | 88 min | the defaults | 1.04 / 0.68 | $868 (0.64) | $860 | 0.8 | 33,208 min | 5 | 0 | weak evidence (flag of its page); median trade held for days |
| `Strategy6Optimized.cs` | NQ | 59 min | the defaults | 0.68 / 0.83 | $336 (1.33) | $286 | 7.3 | 649 min | 1 | 0 |  |
| `Strategy63gOptimized.cs` | NQ | 31 min | the defaults | 1.08 / 0.63 | $4 (0.24) | $2 | 0.5 | 31 min | 1 | 0 | weak evidence (flag of its page) |
| `Strategy13Optimized.cs` | NQ | 53 min | the defaults | 0.63 / 0.84 | $170 (0.72) | $122 | 7.1 | 372 min | 1 | 0 |  |
| `Strategy1Optimized.cs` | NQ | 102 min | the defaults | 0.60 / 0.76 | $165 (0.92) | $134 | 4.6 | 359 min | 1 | 0 |  |
| `Strategy40Optimized.cs` | NQ | 2 min | the defaults | 0.59 / 1.16 | $92 (0.95) | $89 | 0.6 | 280 min | 1 | 0 |  |
| `Strategy14Optimized.cs` | NQ | 62 min | the defaults | 0.57 / 0.79 | $195 (0.90) | $159 | 5.7 | 387 min | 1 | 0 | weak evidence (flag of its page) |
| `AutoStrategy55Optimized.cs` | NQ | 55 min | the defaults | 0.52 / 0.71 | $112 (0.79) | $106 | 0.8 | 1,324 min | 1 | 0 |  |
| `ManusOptimized.cs` | NQ | 22 min | the defaults | 0.52 / 0.57 | $38 (0.69) | $29 | 2.1 | 125 min | 1 | 0 |  |
| `AutoStrategy101Optimized.cs` | NQ | 68 min | the defaults | 0.51 / 0.76 | $141 (0.94) | $118 | 2.7 | 783 min | 1 | 0 | weak evidence (flag of its page) |
| `Strategy63gOptimized.cs` | ES | 31 min | `SL=625`, `TP=16` | 1.29 / 1.52 | $4 (0.41) | $2 | 0.5 | 31 min | 1 | 1 | weak evidence (flag of its page) |
| `AutoStrategy77Optimized.cs` | ES | 18 min | `StdDevThreshold=13.2` | 0.82 / 1.26 | $79 (1.26) | $74 | 1.0 | 731 min | 1 | 0 |  |
| `Strategy25Optimized.cs` | ES | 88 min | the same | 0.94 / 0.77 | $496 (0.69) | $488 | 1.1 | 24,628 min | 5 | 0 | weak evidence (flag of its page); median trade held for days |
| `Strategy61bOptimized.cs` | ES | 48 min | the same | 0.66 / 1.18 | $71 (1.10) | $64 | 1.3 | 467 min | 1 | 0 |  |
| `Strategy57Optimized.cs` | ES | 31 min | the same | 0.81 / 0.59 | $11 (0.42) | $6 | 0.8 | 341 min | 1 | 0 | weak evidence (flag of its page) |
| `CHAuthorityVWAP_Simple_FixedOptimized.cs` | ES | 7 min | the same | 0.51 / 0.55 | $11 (0.34) | $6 | 1.1 | 49 min | 1 | 1 | weak evidence (flag of its page) |

Run one contract of each. The settings are the class defaults on NQ (and on MNQ, with the page's amounts for settings in account currency); on ES the column says what to change (MES: the page).

**Before the start.**

1. NinjaTrader 8.1.9.1 with its clock on US Central time, the index futures contract of the quarter, a connection with live prices, and two simulated accounts: *signal* (the classes trade one contract there) and *target* (the order worker trades there, if it is used).
2. Charts: one a row, the bar length of the table, trading hours "<Use instrument settings>" (the CME index futures ETH template), days to load: 60 or more (the longest warm-up of the list needs fewer). On the chart: Strategies, the class, account *signal*, `Start behavior = Wait until flat`, calculate on bar close (the default).
3. Every class: look at the Strategies tab after the first bar: the row must be green, with no message in the Log tab. A class with an added series takes the chart's contract month by itself (setting `AddedSeriesMonth`, empty).
4. Rollover: in mid-March, mid-June, mid-September and mid-December change the charts to the new contract on the day NinjaTrader's rollover table names; let positions go flat first.

**While it runs.** Nothing is changed for four weeks: no settings, no class added after seeing results. Note every interruption (connection, restart, missed session); days with an interruption are left out of the comparison.

**Every weekend.** Run the same class files in the Strategy Analyzer over the week (one-minute order fill resolution, as in the study) and compare trade by trade: same side, same entry bar, price within two ticks. Then, for the order worker, `python3 tca.py` on the week's logs: cost per contract against the model's figure.

**What counts as a pass after four weeks** (fixed now):

- at least 95% of the class's trades have their counterpart in the Analyzer's run of the same days, and the other way round (differences at a session's first bars and at contract changes explained one by one);
- the mean entry and exit slippage against the Analyzer's price is at most one and a half times the cost model's;
- the order worker: no unexplained difference between its ledger and the account, no double exit, every alarm explained; executed share within its time at least 95%; cost within one and a half times the model.

**What four weeks cannot show.** A Sharpe ratio: with two to ten trades a week a class's result over a month is noise (for a true Sharpe ratio of 1 the standard error of a month's estimate is about 3.5). Do not drop a class for a losing month or add size for a winning one. The run tests execution and code, not profitability; for profitability keep the record running and look again after at least six months, all classes together.

**Stop at once** when a class's open position differs from what the chart shows, when an order is rejected twice in a row, when the account's day result falls below the daily loss set in the order worker, or when the connection was away for more than a minute with a position open (then compare before starting again).
