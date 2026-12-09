# Per-future optimization and the $50 million basket

Status: **in progress** (started 2026-12-08). The same file is kept in the three repositories (`ats-strategies`, `ninja-bot`, `orderflox-strategies`); each repository's results are added here as they come in.

## The request (owner, 2026-12-08)

- Optimize every strategy of ATS, NinjaBot and OrderFlox on each of the 18 futures below.
- Save the best version of each strategy per future in its own repository, state prominently which strategy belongs to which future, update the READMEs everywhere, and push.
- Then build the combination that maximizes risk-adjusted return, with at most one strategy per future and any number of future/strategy pairs (up to all 18), for a **$50,000,000** pool: every relevant statistic of each best pair and of the basket, and the capital to give each pair.
- **Open-source strategies only** (owner, 2026-12-08): "make sure to only use open sourced strategies and make new optimized versions of those". Candidates: in `ats-strategies`, the classes of `independent-strategies/optimized/` (built from the repository's own independent replicas, never from the author's code); in `ninja-bot`, `Open Source Strategies/` and the `Optimized Strategies/` classes built from them; in `orderflox-strategies`, `OrderFloxAlgorithmsOpen/` and `OrderFloxAlgorithmsOptimized/`. Each future gets a new optimized version of each open class, saved in that class's repository.

## The 18 futures

Chosen from the futures NinjaTrader Brokerage lists as tradable (its margins feed of 2026-12-08, 175 products): ranked by contracts traded per day in November 2026, those trading at least $10 billion a day (32), of which the owner kept the first 18.

| # | Symbol | Contract | Exchange | Contracts/day (Nov 2026) | $/day | Open interest (end Nov 2026) | Point value | Tick (NinjaTrader) |
|---:|---|---|---|---:|---:|---:|---:|---|
| 1 | MNQ | Micro E-mini Nasdaq-100 | CME | 3,954,893 | $209.5B | 225,719 | $2.00 | 0.25 / $0.50 |
| 2 | ZN | 10-Year T-Note | CBOT | 3,862,781 | $386.3B | 6,295,478 | $1000.00 | 005/32.0 / $15.62 |
| 3 | ZF | 5-Year T-Note | CBOT | 3,153,039 | $315.3B | 6,507,647 | $1000.00 | 003/32.0 / $7.81 |
| 4 | ZT | 2-Year T-Note | CBOT | 2,206,272 | $441.3B | 3,975,122 | $2000.00 | 001/32.0 / $7.81 |
| 5 | ES | E-mini S&P 500 | CME | 2,084,066 | $753.5B | 2,119,167 | $50.00 | 0.25 / $12.50 |
| 6 | MES | Micro E-mini S&P 500 | CME | 1,685,557 | $60.9B | 367,364 | $5.00 | 0.25 / $1.25 |
| 7 | TN | Ultra 10-Year T-Note | CBOT | 1,401,428 | $140.1B | 2,537,435 | $1000.00 | 005/32.0 / $15.62 |
| 8 | FGBL | Euro-Bund | Eurex | 1,086,069 | $118.3B | 1,686,034 | 1000.00 EUR | 0.01 / 10.00 EUR |
| 9 | CL | Crude Oil (WTI) | NYMEX | 943,259 | $77.0B | 1,885,501 | $1000.00 | 0.01 / $10.00 |
| 10 | FGBM | Euro-Bobl | Eurex | 913,523 | $99.5B | 1,861,426 | 1000.00 EUR | 0.010 / 10.00 EUR |
| 11 | NQ | E-mini Nasdaq-100 | CME | 896,392 | $474.9B | 314,877 | $20.00 | 0.25 / $5.00 |
| 12 | UB | Ultra T-Bond | CBOT | 890,730 | $89.1B | 2,504,178 | $1000.00 | 01/32.0 / $31.25 |
| 13 | FGBS | Euro-Schatz | Eurex | 885,462 | $96.5B | 3,362,661 | 1000.00 EUR | 0.005 / 5.00 EUR |
| 14 | ZB | 30-Year T-Bond | CBOT | 866,053 | $86.6B | 1,880,927 | $1000.00 | 01/32.0 / $31.25 |
| 15 | FESX | Euro Stoxx 50 | Eurex | 803,906 | $53.4B | 2,190,976 | 10.00 EUR | 1.0 / 10.00 EUR |
| 16 | ZQ | 30-Day Fed Funds | CBOT | 600,009 | $3,000.0B* | 2,625,990 | $4167.00 | 0.003 / $10.42 |
| 17 | NG | Natural Gas | NYMEX | 578,449 | $20.1B | 1,596,712 | $10000.00 | 0.001 / $10.00 |
| 18 | ZC | Corn | CBOT | 566,443 | $13.0B | 1,791,275 | $50.00 | 2/8.0 / $12.50 |

\* Rate futures count at face value, as the exchanges count them; ZQ's $5 million face value makes it the largest by dollars although its price risk per contract is small.

Sources: CME Group Exchange ADV Report and Open Interest Report (monthly, November 2026); Eurex Monthly Statistics (November 2026, `monthlystat_202611.xls`); point value and tick from NinjaTrader's margins feed (`https://ninjatrader.com/api/margins`, as of 2026-12-08). $/day = contracts per day × one contract's value. Ticks are shown as NinjaTrader writes them: `005/32.0` is half of 1/32 of a point, `2/8.0` is 2/8 of a cent.

## Best strategy per future

Pending: filled in when the optimization finishes. One row per future: the best strategy across the three repositories, its repository and version, and its statistics after costs.

| Future | Best strategy | Repository | Version / settings | Sharpe (out of sample) | Annual return | Max drawdown | Trades per year |
|---|---|---|---|---:|---:|---:|---:|
| MNQ | pending | | | | | | |
| ZN | pending | | | | | | |
| ZF | pending | | | | | | |
| ZT | pending | | | | | | |
| ES | pending | | | | | | |
| MES | pending | | | | | | |
| TN | pending | | | | | | |
| FGBL | pending | | | | | | |
| CL | pending | | | | | | |
| FGBM | pending | | | | | | |
| NQ | pending | | | | | | |
| UB | pending | | | | | | |
| FGBS | pending | | | | | | |
| ZB | pending | | | | | | |
| FESX | pending | | | | | | |
| ZQ | pending | | | | | | |
| NG | pending | | | | | | |
| ZC | pending | | | | | | |

## The $50 million basket

Pending: the chosen future/strategy pairs (at most one strategy per future), each pair's share of the $50,000,000, its capital and contracts, and the basket's expected return, volatility, Sharpe ratio, drawdown and correlations.

## Method

Being set up (2026-12-08): one-minute bars from NinjaTrader's own historical data for the 18 futures (2019 onward); each strategy's settings searched per future, with tick-based settings and session windows set for that market rather than copied from ES/NQ; ranking by Sharpe ratio of daily profit after NinjaTrader Brokerage's published fees and one tick of slippage per side, checked on a held-out recent period; capacity limits from each future's traded volume. Details are added here as each step is run.
