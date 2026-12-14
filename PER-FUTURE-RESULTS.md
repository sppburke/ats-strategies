# Best strategy for each future, and the $50 million basket

*Written 13 December 2026. Back-tests in NinjaTrader, 1 May 2019 to 8 December 2026, in US dollars after modeled fees and slippage. Figures of a strategy are for one contract, figures of a basket for the contracts shown. The settings were chosen on the same years, so expect less in real trading. Private research, not advice.*

## The basket to trade

For the $50 million pool: 4 ES with VBreak1 Optimized, 6 MES with PressureFlow Optimized, 11 MNQ with VBreak2 and 3 NQ with VORB. In the back-test this made **$321,837 a year** with a **Sharpe ratio of 2.66** and a largest drawdown of $69,472. With the estimated price impact of its own orders it made $290,300 a year with 2.40 and $75,307. The plan sets aside $956,682, 1.9% of the pool.

| Future | Strategy (file) | Contracts | Set in the strategy's properties | Capital to set aside | Share of the pool | Initial margin (8 December) | Share of the basket's risk |
|---|---|---:|---|---:|---:|---:|---:|
| **ES** | [OrderFlox VBreak1 Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenVBreak1Optimized_ES_S0.cs) | **4** | set `TradeQuantity` to 4 | $335,526 | 0.67% | $111,842 | 20.6% |
| **MES** | [OrderFlox PressureFlow Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenPressureFlowOptimized_MES.cs) | **6** | set `TradeQuantity` to 6 | $50,329 | 0.10% | $16,776 | 1.6% |
| **MNQ** | [OrderFlox VBreak2](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVBreak2_MNQ_S0.cs) | **11** | keep `LongEnableRangeSizing` and `ShortEnableRangeSizing` off; set `TradeQuantity` to 11 | $153,149 | 0.31% | $51,050 | 11.2% |
| **NQ** | [OrderFlox VORB](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVORB_NQ.cs) | **3** | turn `UseFixedTradeQuantity` on; set `TradeQuantity` to 3 | $417,678 | 0.84% | $139,226 | 66.6% |
| Cash | not used by the basket |  |  | $49,043,318 | 98.09% |  |  |
| **Total** |  | **24** |  | **$50,000,000** | **100.00%** | **$318,894** | **100%** |

- **Why so little of the pool?** The size is limited by the market and by the risk, not by your capital. The contracts traded in one minute stay within 0.75% of the usual volume of that minute, because larger orders can move the price and cost profit. MES, MNQ and NQ are at this limit; more of the others would have made the mix worse by the rule below.
- **Capital to set aside** is three times the initial margin that NinjaTrader's broker listed on 8 December. Margins change, and a loss can be larger than this reserve. The rest of the $50 million stays in cash; interest on it is not counted.
- **Share of the basket's risk** shows how much a strategy adds to the basket's daily ups and downs, counting how the strategies move together. NQ VORB alone stands for 66.6% of the risk and 67.3% of the profit. The result depends heavily on this one strategy.
- **The other 14 futures get $0.** They have no strategy that passed, or their size limit is zero contracts.

**Why this mix?** 120 strategy and future combinations passed. Of these, 34 cannot trade even one contract within the size limit; 40 have no usable test with settings chosen each January (made only for the four index futures), mostly because their only setting was found on all years; and 1 cannot trade one contract under the stricter limits of the basket. The other 45, all on the four index futures, allow 10,194,239 mixes with at most one strategy per future, whole contracts, and the limits explained under "Managing the size". All of them were compared. Each mix got the average of two Sharpe ratios: all years (2.66 for this one), and 2021 to 2026 with the settings chosen anew each January from earlier data (2.62; strategies with only one original setting keep it). This mix has the best average among all that made at least $300,000 a year before price impact, with no strategy above two thirds of the risk. The profit level and the risk limit are a judgement, not a result of the tests.

- **Smoothest**, at least $100,000 a year: Sharpe 2.89, but only $162,733 a year.
- **More money**, at least $375,000 a year: $375,312 a year, $53,475 more than this one, but Sharpe 2.38 and a largest drawdown of $100,073.

The largest drawdowns of these three mixes were $31,081 to $100,073, about 0.2% of the pool for the largest. Small differences between mixes can be luck.

## The three best strategies for prop-firm accounts

This list is for running the same strategy on the same future in every account. All 119 pairs that passed with High fills, on MNQ, ES, MES, CL, NQ and NG, went alone through a simulation of two firms' account rules, LucidFlex $50K and FundedNext Rapid Pro $50K.

1. **[VORB on MNQ](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVORB_MNQ_S0.cs)**, 1 contract, $835 per attempt: made money before 2024 and since.
2. **[VORB Optimized on MNQ](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVORBOptimized_MNQ.cs)**, 1 contract, $724 per attempt: made money before 2024 and since; more of its funded accounts stay open than with number 1.
3. **[Momentum on MNQ](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenMomentum_MNQ_S0.cs)**, 2 contracts, $989 per attempt: **for research only.** It lost money before 2024, and at half of the back-tested profit 55% to 64% of its two-year programs end with a loss.

**Before you pay for an evaluation**, get each firm's written approval for this code and for running it in several accounts. This study does not show that they allow it.

**How they are ranked.** Only half of the back-tested profit counts. To be listed, a pair must earn money per attempt on average at each firm, over all starts and over the starts since 2024 (twice: with the average profit of all years and with that of the years before 2024). Pairs that also did so before 2024 come first. Inside each group, the average of the two firms over all starts decides. Each pair counts once, with the settings of its file and its best number of contracts.

**Only numbers 1 and 2 passed every profit check.** None of the other 117 pairs did at the sizes tried (one or two MNQ contracts, one to three MES, one contract of the others).

**Most attempts pay nothing.** An attempt is one evaluation and, if it is passed, up to 250 funded trading days. Its result is 90% of the simulated payouts minus the first fee. Even with number 1, 69% of the attempts end without a payout. A smaller number of good ones lifts the average.

**In the accounts.** First figure: half of the back-tested profit. In brackets: all of it / none of it. "Half" means: on every day with a trade, half of the strategy's average profit on such days is taken off the day's result and off its lowest point, and nothing if that average is zero or negative. These are three scenarios, not limits: real losses can be larger.

|  | 1. VORB on MNQ | 2. VORB Optimized on MNQ | 3. Momentum on MNQ |
|---|---:|---:|---:|
| Contracts | 1 | 1 | 2 |
| **LucidFlex $50K** |  |  |  |
| Evaluations passed within 250 trading days | 53.3% (97.3% / 22.0%) | 52.9% (99.2% / 25.3%) | 27.8% (29.4% / 26.2%) |
| Evaluations failed | 40.0% (2.5% / 77.0%) | 20.7% (0.0% / 70.4%) | 69.0% (66.0% / 73.7%) |
| Evaluations still open after 250 trading days | 6.7% (0.1% / 1.0%) | 26.5% (0.8% / 4.3%) | 3.2% (4.6% / 0.1%) |
| Trading days until passed, median | 113 (88 / 96) | 121 (120 / 128) | 73 (70 / 76) |
| **Net per attempt, average** | **$938 ($3,878 / -$64)** | **$853 ($3,650 / -$89)** | **$1,072 ($1,122 / $1,022)** |
| Attempts without any payout | 68.8% (3.7% / 97.7%) | 61.7% (1.0% / 100.0%) | 77.1% (77.1% / 77.1%) |
| Net per attempt, before 2024 | $449 ($3,725 / -$89) | $416 ($3,145 / -$89) | -$89 (-$89 / -$89) |
| Net per attempt, starts since 2024 | $1,729 ($3,112 / -$59) | $1,701 ($4,236 / -$89) | $4,952 ($5,188 / $4,725) |
| The same, with the average profit of the years before 2024 | $1,742 ($3,112 / $183) | $2,365 ($4,236 / -$36) | $5,188 ($5,188 / $5,188) |
| Net of a two-year program, average | $2,358 ($5,267 / -$96) | $1,975 ($4,761 / -$349) | $1,886 ($2,068 / $1,692) |
| Net of a two-year program, median | $2,881 ($5,048 / -$356) | $1,967 ($5,070 / -$356) | -$178 (-$89 / -$356) |
| Two-year programs that end with a loss | 23.4% (0.2% / 72.5%) | 39.2% (1.0% / 100.0%) | 54.6% (53.7% / 55.2%) |
| Funded accounts with a payout within a year | 58.1% (97.5% / 23.4%) | 55.3% (100.0% / 27.8%) | 28.8% (30.5% / 26.2%) |
| Trading days until the first payout, median | 96 (74 / 82) | 108 (102 / 107) | 66 (64 / 68) |
| Funded accounts still open after a year | 22.3% (35.2% / 6.8%) | 57.8% (52.3% / 12.4%) | 5.4% (8.3% / 1.3%) |
| Funded accounts finished by their fifth payout within a year | 12.2% (53.5% / 0.0%) | 5.1% (40.4% / 0.1%) | 20.3% (21.4% / 18.8%) |
| **FundedNext Rapid Pro $50K** |  |  |  |
| Evaluations passed within 250 trading days | 53.3% (97.3% / 22.0%) | 52.9% (99.2% / 25.3%) | 27.8% (29.4% / 26.2%) |
| Evaluations failed | 40.0% (2.5% / 77.0%) | 20.7% (0.0% / 70.4%) | 69.0% (66.0% / 73.7%) |
| Evaluations still open after 250 trading days | 6.7% (0.1% / 1.0%) | 26.5% (0.8% / 4.3%) | 3.2% (4.6% / 0.1%) |
| Trading days until passed, median | 113 (88 / 96) | 121 (120 / 128) | 73 (70 / 76) |
| **Net per attempt, average** | **$731 ($3,919 / -$129)** | **$596 ($3,338 / -$150)** | **$907 ($942 / $870)** |
| Attempts without any payout | 68.8% (3.7% / 97.7%) | 61.7% (1.0% / 100.0%) | 77.1% (77.1% / 77.1%) |
| Net per attempt, before 2024 | $375 ($4,020 / -$150) | $304 ($2,862 / -$150) | -$150 (-$150 / -$150) |
| Net per attempt, starts since 2024 | $1,128 ($2,993 / -$122) | $1,605 ($3,814 / -$150) | $4,441 ($4,625 / $4,249) |
| The same, with the average profit of the years before 2024 | $1,374 ($2,993 / $58) | $2,103 ($3,814 / -$102) | $4,625 ($4,625 / $4,625) |
| Net of a two-year program, average | $2,118 ($4,752 / -$324) | $1,543 ($4,286 / -$474) | $1,348 ($1,334 / $1,068) |
| Net of a two-year program, median | $2,375 ($4,800 / -$500) | $1,650 ($4,800 / -$500) | -$500 (-$500 / -$500) |
| Two-year programs that end with a loss | 23.4% (0.2% / 74.8%) | 39.2% (1.0% / 100.0%) | 64.1% (63.9% / 67.9%) |
| Funded accounts with a payout within a year | 58.1% (97.5% / 23.4%) | 55.3% (100.0% / 27.8%) | 28.8% (30.5% / 26.2%) |
| Trading days until the first payout, median | 96 (74 / 82) | 108 (102 / 107) | 66 (64 / 68) |
| Funded accounts still open after a year | 35.1% (37.9% / 13.9%) | 68.6% (54.1% / 22.2%) | 6.1% (7.2% / 1.5%) |
| Funded accounts finished by their fifth payout within a year | 13.8% (57.1% / 0.0%) | 5.8% (43.9% / 0.0%) | 20.4% (21.8% / 19.4%) |

<details><summary>More figures of the simulation</summary>

|  | 1. VORB on MNQ | 2. VORB Optimized on MNQ | 3. Momentum on MNQ |
|---|---:|---:|---:|
| **LucidFlex $50K** |  |  |  |
| Evaluations simulated (start days) | 1,572 | 1,572 | 1,572 |
| Attempts simulated (start days) | 1,322 | 1,322 | 1,322 |
| Trading days until passed, a quarter of the passes within | 64 (62 / 77) | 79 (79 / 86) | 53 (51 / 55) |
| Trading days until passed, three quarters of the passes within | 164 (121 / 128) | 183 (171 / 169) | 105 (97 / 108) |
| Net of a one-year program, average | $766 ($2,554 / -$194) | $502 ($1,775 / -$215) | $805 ($962 / $662) |
| Payouts of a funded account within a year, average | $1,647 ($4,170 / $443) | $1,573 ($3,532 / $419) | $1,293 ($1,364 / $1,225) |
| Funded accounts open or finished after half a year | 66.2% (92.5% / 31.6%) | 88.7% (96.0% / 51.1%) | 45.4% (45.9% / 41.1%) |
| Funded accounts open or finished after a year | 34.5% (88.7% / 6.8%) | 62.9% (92.7% / 12.5%) | 25.7% (29.7% / 20.1%) |
| **FundedNext Rapid Pro $50K** |  |  |  |
| Evaluations simulated (start days) | 1,572 | 1,572 | 1,572 |
| Attempts simulated (start days) | 1,322 | 1,322 | 1,322 |
| Trading days until passed, a quarter of the passes within | 64 (62 / 77) | 79 (79 / 86) | 53 (51 / 55) |
| Trading days until passed, three quarters of the passes within | 164 (121 / 128) | 183 (171 / 169) | 105 (97 / 108) |
| Net of a one-year program, average | $492 ($2,256 / -$385) | $303 ($1,407 / -$383) | $605 ($723 / $470) |
| Payouts of a funded account within a year, average | $1,564 ($3,958 / $402) | $1,499 ($3,315 / $419) | $1,146 ($1,216 / $1,073) |
| Funded accounts open or finished after half a year | 71.5% (96.1% / 33.0%) | 93.6% (98.8% / 53.6%) | 45.5% (46.0% / 41.1%) |
| Funded accounts open or finished after a year | 48.9% (95.0% / 13.9%) | 74.4% (98.0% / 22.2%) | 26.5% (29.0% / 21.0%) |

"Finished" = the fifth payout was reached.

</details>

**What the simulation assumes.** Both evaluations need a profit of $3,000. LucidFlex costs $88.90 each time, with its 40% rule (no day may bring more than 40% of the profit) and its $1,200 daily limit; FundedNext costs $149.99 the first time and $174.99 later, without a daily limit. A round trip of one MNQ costs $2.90. Payouts are asked for from $1,000 on and leave $1,500 above the locked limit: that is a choice of this study, not a rule of the firms. The evaluations start on 1,572 different days and the attempts on 1,322, so most of them share their market days with many others. "Before 2024" counts attempts with all their 500 days before 2024; attempts that cross into 2024 count only in the overall average. Median days count only the accounts that got there.

**Two-year program:** one account at a time for up to 504 trading days. After a loss a new one is bought only if the fees since the last payout, including the new one, stay within $500. It ends with the fifth payout, or if an evaluation is still open after 250 days. The rows on funded accounts start directly in the funded stage, one account on each day, for a year of 252 trading days. A fifth payout ends the account at FundedNext; at LucidFlex the firm then decides about a live account.

**In the back-test**, one contract, after modeled fees and slippage, 1 May 2019 to 8 December 2026.

|  | 1. VORB on MNQ | 2. VORB Optimized on MNQ | 3. Momentum on MNQ |
|---|---:|---:|---:|
| Repository | OrderFlox | OrderFlox | NinjaBot |
| Bars | 1 min | 1 min | 15 min |
| Entries, Central time | 09:01 to 14:46 | 09:01 to 14:46 | 08:01 to 10:01 |
| Last exit, Central time | 15:01 | 14:51 | 10:16 |
| Entries outside 08:30 to 15:00 | 0.0% | 0.0% | 15.2% |
| Place in the ranking of its future | 2 of 55 | 1 of 55 | 8 of 55 |
| Score (average of the next two) | 2.38 | 2.40 | 1.77 |
| Sharpe, all years | 2.31 | 2.19 | 0.75 |
| Sharpe since 2024 | 2.46 | 2.60 | 2.79 |
| Sharpe of the test over time, 2021 to 2024 | 2.90 (1 setting) | 2.60 (1 setting) | 0.42 (1 setting) |
| Sharpe of the same years with the settings below | 2.90 | 2.48 | 0.42 |
| Sharpe with settings chosen each January, 2021 to 2026 | one setting only | 2.02 | one setting only |
| Net a year | $7,023 | $5,964 | $992 |
| Net, all years | $54,762 | $46,507 | $7,732 |
| Volatility a year | $3,047 | $2,728 | $1,324 |
| Largest drawdown on daily closes | $2,078, from 2026-08-06, made up 2026-11-05 | $1,857, from 2026-11-06, not made up yet | $5,022, from 2020-05-05, made up 2024-10-29 |
| Below its high on 8 December 2026 | $1,314 | $1,285 | $913 |
| Calmar | 3.38 | 3.21 | 0.20 |
| Sortino | 4.33 | 4.22 | 1.10 |
| Profit factor | 1.45 | 1.47 | 1.15 |
| Winners | 46.1% | 37.6% | 51.9% |
| Average trade | $31.73 | $26.95 | $7.29 |
| Average win / average loss | $221 / -$130 | $224 / -$92 | $107 / -$100 |
| Largest win / largest loss | $598 / -$203 | $598 / -$203 | $167 / -$151 |
| Longest losing streak, trades | 7 | 14 | 10 |
| Trades | 1,726 | 1,726 | 1,060 |
| Trades a year | 221 | 221 | 136 |
| Minutes held, average | 189 | 146 | 46 |
| Time in the market | 12.0% | 9.3% | 1.8% |
| Net from longs / from shorts | $26,892 / $27,870 | $24,083 / $22,424 | $2,274 / $5,458 |
| Best day | $598 (2021-01-04) | $598 (2022-03-02) | $325 (2025-05-19) |
| Worst day | -$203 (2020-02-24) | -$203 (2020-02-24) | -$453 (2022-05-03) |
| Worst month | -$1,392 (2026-11) | -$1,162 (2026-11) | -$683 (2023-07) |
| Days with a gain | 40.5% | 33.0% | 25.6% |
| Initial margin of 8 December, one contract | $4,641 | $4,641 | $4,641 |
| Most contracts at once, all your accounts together | 12 | 12 | 5 |
| Net 2019 (from May) | -$349 | -$312 | $108 |
| Net 2020 | $2,939 | $2,856 | -$624 |
| Net 2021 | $7,328 | $3,133 | $83 |
| Net 2022 | $11,850 | $10,718 | -$883 |
| Net 2023 | $7,073 | $5,164 | -$2,730 |
| Net 2024 | $10,187 | $8,560 | $5,825 |
| Net 2025 | $7,118 | $6,915 | $4,048 |
| Net 2026 (to 8 December) | $8,616 | $9,474 | $1,905 |

**Good to know**

- **Numbers 1 and 2 are two versions of one idea.** 1,726 of 1,726 entries are identical; the exits differ. The next strategies with another idea: Range Optimized on MNQ, 1 contract ($692 per attempt) and Volatility Optimized on MNQ, 1 contract ($426 per attempt). The median two-year program of both loses money at both firms.
- **With number 3, most two-year programs lose money.** The median one ends with -$178 at LucidFlex and -$500 at FundedNext. The average is higher because some programs earn a lot.
- **Most contracts at once** is the volume rule of the $50 million pool: all entries and exits of a minute, in all your accounts, stay within 0.75% of the usual volume of that minute. That allows 12 / 12 / 5 MNQ for numbers 1 / 2 / 3. Larger orders can move the price.
- **If you run more than one of them:** 1 and 2: correlation 0.89, opposite positions on 0 days; 1 and 3: correlation 0.16, opposite positions on 106 days; 2 and 3: correlation 0.15, opposite positions on 100 days. LucidFlex forbids opposite positions at the same time, also across accounts and firms.
- **Copying one strategy concentrates the risk.** Several accounts can fail together, even though fills, balances and losses can differ between them. Both firms close an account $2,000 below its highest closing balance; that limit stops rising at $50,100. Compare that with the drawdowns above.
- **Open losses** count during the day at FundedNext. LucidFlex does not say whether they do; we assumed it.
- **Positions must be closed** by 15:10 Central time at FundedNext and by 15:45 at LucidFlex, and earlier before holidays.
- **Not tested:** other firms, copying software, refused or late payouts, more contracts than stated. The settings were chosen on the same years.
- **Ask first, in writing.** LucidFlex's agreement for funded accounts asks for its written approval before you use an automated strategy and bars software that someone else owns or developed. FundedNext's help allows copying between your own accounts, also at other firms, but its U.S. terms ask for written permission. Tradeify bars one bot at several firms; TakeProfitTrader bars automated trading. These rules were read on 13 December 2026.

<details><summary>All settings of the three</summary>

**1. VORB on MNQ**: `DefensiveMaxContracts` 1, `FixedDollarMaxContracts` 1, `FixedRiskDollars` 500.

**2. VORB Optimized on MNQ**: `BreakEvenR` 0.625, `CashEndMinute` 900, `CashGapCheckEndMinute` 960, `CashStartMinute` 511, `CheckpointExitMinProfitR` 0, `CheckpointExitMinute` 870, `CheckpointExitProfitR` 1, `CheckpointMinutes` 15, `DefensiveMaxContracts` 1, `EndOfDayExitMinute` 890, `FirstSignalMinute` 540, `FirstSignalVwapReturn` 0.002, `FixedDollarMaxContracts` 2, `FixedRiskDollars` 500, `HighVolatilityPercentile` 0.75, `HighVolatilityTargetR` 1.25, `HistoryLength` 120, `LastSignalMinute` 885, `LowVolatilityTargetR` 3, `MinimumCloseLocation` 0.6, `MomentumCheckpoints` 2, `OpeningRangeMinutes` 15, `ReferenceOpenUtcMinute` 1380, `StopCapPoints` 100, `StopRangeMultiple` 1, `TradingDateRolloverMinute` 1020, `TrapDelayMinutes` 2, `TrapReferenceReturn` 0.01, `TrendLookbackSessions` 20, `UseVendorSizing` False, `WeakDelayMinutes` 1, `WeakMomentumReturn` 0.0025, `WeakPenetrationFraction` 0.25.

**3. Momentum on MNQ**: `BeTrailUpdateMode` OnBar, `BreakevenOffsetTicks` 4, `BreakevenTriggerTicks` 40, `EnableBreakeven` False, `EnableTrailing` False, `EndHour` 10, `EndMinute` 0, `Lb` 14, `MacdFast` 9, `MacdSignal` 11, `MacdSlow` 48, `MaxTradesPerDay` 0, `StartHour` 8, `StartMinute` 0, `StopTicks` 296, `TargetTicks` 321, `TrailingDistanceTicks` 30, `TrailingStepTicks` 4, `TrailingTriggerTicks` 40, `contractSize` 1.

</details>

## Best strategy for each future

Six futures have a strategy that passed the tests: MNQ, ES, MES, CL, NQ and NG. On CL and NG the size limit is zero contracts, because the market is too thin at the strategy's trading times. For the other twelve the table shows the version that came first. **Don't trade those**: they failed the tests.

A strategy passed if it traded at least 20 times a year on average, made money over the whole period, and had a positive Sharpe ratio in the **test over time**: 2021 to 2024, each year with the setting that had been best in the years before (a year without a usable setting stayed in cash). For 95 of the 120 combinations that passed, marked *one setting*, there was only one setting to choose from, and it is not always the one in the file. For them this test shows how those years went, not that the setting could have been found in advance.

The strategies that passed come first. Inside each group the higher average of two Sharpe ratios wins: all years, and since 2024.

| Future |  | First in the ranking (file with the settings) | Bars | Result of the tests | Sharpe, all years | Sharpe since 2024 | Sharpe of the test over time, 2021 to 2024 | Net a year | Largest drawdown | Size limit, one order |
|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| **MNQ** | Micro E-mini Nasdaq-100 | [OrderFlox VORB Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVORBOptimized_MNQ.cs) | 1 min | **passed**, one setting | 2.19 | 2.60 | 2.60 | $5,964 | $1,857 | 12 |
| **ZN** | 10-Year T-Note | [ATS Strategy 4 Enhanced Optimized](independent-strategies/per-future/ZN/Strategy4EnhancedOptimized_ZN.cs) | 55 min | loses money over the whole period | -0.53 | -0.43 | -0.82 | -$1,109 | $9,947 | 1 |
| **ZF** | 5-Year T-Note | [ATS Strategy 134 Optimized](independent-strategies/per-future/ZF/Strategy134Optimized_ZF.cs) | 21 min | failed the test over time (-1.02) | 0.14 | 0.42 | -1.02 | $106 | $1,704 | 6 |
| **ZT** | 2-Year T-Note | [ATS Strategy 101v2 Optimized](independent-strategies/per-future/ZT/Strategy101v2Optimized_ZT.cs) | 90 min | failed the test over time (-0.11) | 0.13 | -0.24 | -0.11 | $86 | $1,491 | 1 |
| **ES** | E-mini S&P 500 | [OrderFlox PressureFlow Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenPressureFlowOptimized_ES.cs) | 1 min | **passed**, one setting | 1.00 | 1.92 | 1.33 | $8,385 | $15,232 | 9 |
| **MES** | Micro E-mini S&P 500 | [OrderFlox PressureFlow Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenPressureFlowOptimized_MES.cs) | 1 min | **passed**, one setting | 0.92 | 1.75 | 1.13 | $792 | $1,682 | 7 |
| **TN** | Ultra 10-Year T-Note | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/TN/OpenPressureFlow_TN.cs) | 1 min | failed the test over time (-0.93) | 0.16 | 0.06 | -0.93 | $232 | $4,165 | 0 |
| **FGBL** | Euro-Bund | [NinjaBot Impulse Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/FGBL/OpenImpulseOptimized_FGBL.cs) | 5 min | failed the test over time (-0.08) | 0.07 | 0.83 | -0.08 | $170 | $5,030 | 0 |
| **CL** | Crude Oil (WTI) | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/CL/OpenPressureFlow_CL.cs) | 1 min | **passed**, but the size limit is 0: the market is too thin at its trading times | 0.75 | 0.81 | 1.01 | $4,562 | $5,214 | 0 |
| **FGBM** | Euro-Bobl | [ATS Strategy 101v2 Optimized](independent-strategies/per-future/FGBM/Strategy101v2Optimized_FGBM.cs) | 90 min | loses money over the whole period | -0.56 | -0.29 | — | -$1,155 | $12,092 | 0 |
| **NQ** | E-mini Nasdaq-100 | [OrderFlox VORB](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVORB_NQ.cs) | 1 min | **passed**, one setting | 2.39 | 2.39 | 2.96 | $72,190 | $22,901 | 3 |
| **UB** | Ultra T-Bond | [ATS Strategy 223 (published rules)](independent-strategies/per-future/UB/Strategy223WednesdayShort_UB.cs) | 1 min | loses money over the whole period | -0.32 | -0.30 | — | -$1,264 | $18,380 | 1 |
| **FGBS** | Euro-Schatz | [ATS Strategy 101v2 Optimized](independent-strategies/per-future/FGBS/Strategy101v2Optimized_FGBS.cs) | 90 min | loses money over the whole period | -0.17 | -0.03 | — | -$104 | $2,044 | 0 |
| **ZB** | 30-Year T-Bond | [ATS Strategy 4 Enhanced Optimized](independent-strategies/per-future/ZB/Strategy4EnhancedOptimized_ZB.cs) | 55 min | loses money over the whole period | -0.26 | 0.04 | -0.65 | -$1,030 | $17,100 | 0 |
| **FESX** | Euro Stoxx 50 | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/FESX/OpenPressureFlow_FESX_S0.cs) | 1 min | loses money over the whole period | -0.02 | 1.39 | — | -$43 | $11,058 | 2 |
| **ZQ** | 30-Day Fed Funds | [ATS Strategy 112 Optimized](independent-strategies/per-future/ZQ/Strategy112Optimized_ZQ.cs) | 8 min | loses money over the whole period | -1.18 | -0.60 | -1.66 | -$127 | $1,078 | 0 |
| **NG** | Natural Gas | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NG/OpenPressureFlow_NG.cs) | 1 min | **passed**, but the size limit is 0: the market is too thin at its trading times | 0.60 | 1.07 | 0.26 | $5,467 | $14,201 | 0 |
| **ZC** | Corn | [ATS Strategy 101v2 Optimized](independent-strategies/per-future/ZC/Strategy101v2Optimized_ZC.cs) | 90 min | loses money over the whole period | -0.87 | -0.03 | -1.01 | -$1,071 | $8,539 | 0 |

## Every strategy that passed

120 strategy and future combinations passed. The ranking with all figures is in [PER-FUTURE-RANKINGS.md](PER-FUTURE-RANKINGS.md).

*One setting*: the test over time had only one setting to choose from. **January choice** is the stronger test, made for the index futures only: 2021 to 2026, each January the setting was chosen from a full list, using only the years before. An empty field means that there is no usable result of that test.

| Future | Strategy | Sharpe, all years | Sharpe since 2024 | Test over time, 2021 to 2024 | January choice, 2021 to 2026 | Net a year | Largest drawdown | Size limit, one order |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **MNQ** | [OrderFlox VORB Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVORBOptimized_MNQ.cs) *(one setting)* | 2.19 | 2.60 | 2.60 | 2.02 | $5,964 | $1,857 | 12 |
| **MNQ** | [OrderFlox VORB](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVORB_MNQ_S0.cs) *(one setting)* | 2.31 | 2.46 | 2.90 |  | $7,023 | $2,078 | 12 |
| **MNQ** | [OrderFlox VBreak2](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVBreak2_MNQ_S0.cs) | 2.07 | 2.26 | 1.39 | 1.36 | $4,890 | $2,044 | 12 |
| **MNQ** | [NinjaBot Momentum Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenMomentumOptimized_MNQ_Series_f74ec1495f76.cs) *(one setting)* | 1.11 | 2.97 | 0.06 | 1.22 | $1,111 | $3,780 | 10 |
| **MNQ** | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenPressureFlow_MNQ_S0.cs) | 1.76 | 2.27 | 1.68 | 1.61 | $4,645 | $2,476 | 1 |
| **MNQ** | [OrderFlox PressureFlow Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenPressureFlowOptimized_MNQ_S0.cs) *(one setting)* | 1.60 | 2.22 | 1.81 | 1.26 | $2,556 | $1,837 | 12 |
| **MNQ** | [OrderFlox VBreak2 Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVBreak2Optimized_MNQ_S0.cs) *(one setting)* | 2.00 | 1.76 | 2.46 | 1.83 | $3,438 | $1,008 | 12 |
| **MNQ** | [NinjaBot Momentum](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenMomentum_MNQ_S0.cs) *(one setting)* | 0.75 | 2.79 | 0.42 |  | $992 | $5,022 | 8 |
| **MNQ** | [OrderFlox VBreak1 Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVBreak1Optimized_MNQ_S0.cs) *(one setting)* | 1.60 | 1.53 | 1.90 | 1.33 | $3,463 | $2,104 | 13 |
| **MNQ** | [OrderFlox VBreak1](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVBreak1_MNQ_S0.cs) | 1.45 | 1.35 | 1.32 | 1.40 | $3,304 | $2,328 | 13 |
| **MNQ** | [OrderFlox MORB V1 Overnight Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenMORBV1OvernightOptimized_MNQ_S0.cs) *(one setting)* | 1.12 | 1.62 | 1.08 | 1.06 | $2,926 | $2,101 | 7 |
| **MNQ** | [NinjaBot TS4](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenTS4_MNQ_S0.cs) *(one setting)* | 0.51 | 2.05 | 0.15 |  | $430 | $1,769 | 3 |
| **MNQ** | [NinjaBot Trend](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenTrend_MNQ_S0.cs) | 0.54 | 1.91 | 0.34 | 0.32 | $769 | $4,574 | 12 |
| **MNQ** | [ATS Strategy 115 Optimized](independent-strategies/per-future/MNQ/Strategy115Optimized_MNQ_S0.cs) *(one setting)* | 0.90 | 1.50 | 0.73 |  | $3,418 | $4,175 | 15 |
| **MNQ** | [NinjaBot Impulse Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenImpulseOptimized_MNQ_S0.cs) *(one setting)* | 0.99 | 1.37 | 0.97 |  | $3,838 | $4,513 | 2 |
| **MNQ** | [ATS Strategy 1 Enhanced Optimized](independent-strategies/per-future/MNQ/Strategy1EnhancedOptimized_MNQ_S0.cs) *(one setting)* | 0.68 | 1.57 | 0.72 |  | $1,485 | $2,485 | 1 |
| **MNQ** | [NinjaBot Range Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenRangeOptimized_MNQ_S0.cs) *(one setting)* | 0.61 | 1.30 | 0.45 |  | $2,315 | $5,856 | 2 |
| **MNQ** | [NinjaBot Volatility Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenVolatilityOptimized_MNQ_S0.cs) *(one setting)* | 0.61 | 1.24 | 0.84 |  | $1,963 | $5,625 | 11 |
| **MNQ** | [NinjaBot Trend Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenTrendOptimized_MNQ_S0.cs) *(one setting)* | 0.60 | 1.23 | 0.68 |  | $1,309 | $3,515 | 10 |
| **MNQ** | [ATS Strategy 4 Enhanced Optimized](independent-strategies/per-future/MNQ/Strategy4EnhancedOptimized_MNQ_S0.cs) *(one setting)* | 0.75 | 1.05 | 0.63 |  | $1,879 | $2,892 | 3 |
| **MNQ** | [NinjaBot TS4 Optimized Hold-Limited](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenTS4OptimizedHoldLimited_MNQ_S0.cs) *(one setting)* | 0.59 | 1.17 | 0.41 |  | $705 | $3,132 | 3 |
| **MNQ** | [ATS Strategy 210A Optimized](independent-strategies/per-future/MNQ/Strategy210AOptimized_MNQ_S0.cs) *(one setting)* | 0.78 | 0.95 | 0.79 |  | $2,559 | $4,686 | 2 |
| **MNQ** | [OrderFlox MORB V2 Overnight Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenMORBV2OvernightOptimized_MNQ_S0.cs) *(one setting)* | 0.59 | 1.05 | 0.55 |  | $1,631 | $3,800 | 8 |
| **MNQ** | [NinjaBot TS4 Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MNQ/OpenTS4Optimized_MNQ_S0.cs) *(one setting)* | 0.61 | 0.91 | 0.71 |  | $1,039 | $3,970 | 2 |
| **MNQ** | [ATS Strategy 210B Optimized](independent-strategies/per-future/MNQ/Strategy210BOptimized_MNQ_S0.cs) *(one setting)* | 0.65 | 0.83 | 0.97 |  | $2,776 | $6,073 | 1 |
| **MNQ** | [ATS Strategy 159 Optimized](independent-strategies/per-future/MNQ/Strategy159Optimized_MNQ_S0.cs) *(one setting)* | 0.56 | 0.89 | 1.51 |  | $1,105 | $3,931 | 14 |
| **MNQ** | [ATS Strategy 134 Optimized](independent-strategies/per-future/MNQ/Strategy134Optimized_MNQ_S0.cs) *(one setting)* | 0.47 | 0.94 | 0.47 |  | $842 | $2,154 | 23 |
| **MNQ** | [ATS Strategy 131 Optimized](independent-strategies/per-future/MNQ/Strategy131Optimized_MNQ_S0.cs) *(one setting)* | 0.34 | 0.94 | 0.26 |  | $403 | $3,802 | 1 |
| **MNQ** | [ATS Strategy 130 Optimized](independent-strategies/per-future/MNQ/Strategy130Optimized_MNQ_S0.cs) *(one setting)* | 0.44 | 0.78 | 0.48 |  | $166 | $509 | 2 |
| **MNQ** | [ATS Strategy 120a Optimized](independent-strategies/per-future/MNQ/Strategy120aOptimized_MNQ_S0.cs) *(one setting)* | 0.47 | 0.70 | 0.13 |  | $2,399 | $10,141 | 1 |
| **MNQ** | [ATS Strategy 3 Enhanced (July) Optimized](independent-strategies/per-future/MNQ/Strategy3EnhJulyOptimized_MNQ_S0.cs) *(one setting)* | 0.41 | 0.53 | 0.70 |  | $2,074 | $10,148 | 1 |
| **MNQ** | [ATS Strategy 120a Enhanced Optimized](independent-strategies/per-future/MNQ/Strategy120aEnhOptimized_MNQ_S0.cs) *(one setting)* | 0.21 | 0.41 | 0.01 |  | $967 | $10,251 | 1 |
| **MNQ** | [ATS Strategy 2 Enhanced Optimized](independent-strategies/per-future/MNQ/Strategy2EnhancedOptimized_MNQ_S0.cs) *(one setting)* | 0.26 | 0.04 | 0.46 |  | $125 | $1,175 | 1 |
| **MNQ** | [ATS Strategy 184 (published rules)](independent-strategies/per-future/MNQ/Strategy184PortfolioMomentum8_MNQ.cs) | 0.11 | 0.06 | 0.38 |  | $253 | $5,785 | 3 |
| **ES** | [OrderFlox PressureFlow Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenPressureFlowOptimized_ES.cs) *(one setting)* | 1.00 | 1.92 | 1.33 | 0.43 | $8,385 | $15,232 | 9 |
| **ES** | [OrderFlox VORB Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenVORBOptimized_ES_S0.cs) *(one setting)* | 1.10 | 1.72 | 0.89 | 0.85 | $18,111 | $26,996 | 9 |
| **ES** | [ATS Strategy 2 Enhanced Optimized](independent-strategies/per-future/ES/Strategy2EnhancedOptimized_ES_S0.cs) *(one setting)* | 0.90 | 1.91 | 0.84 | 0.31 | $1,962 | $3,359 | 1 |
| **ES** | [OrderFlox VBreak2 Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenVBreak2Optimized_ES_S0.cs) *(one setting)* | 1.28 | 1.45 | 1.19 | 0.70 | $14,535 | $12,815 | 9 |
| **ES** | [OrderFlox MORB V1 Overnight Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenMORBV1OvernightOptimized_ES_S0.cs) *(one setting)* | 1.02 | 1.33 | 0.57 | 0.76 | $10,288 | $13,514 | 1 |
| **ES** | [OrderFlox VBreak1](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenVBreak1_ES_S0.cs) | 1.08 | 1.24 | 0.83 | 0.72 | $11,447 | $10,687 | 9 |
| **ES** | [OrderFlox VBreak1 Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenVBreak1Optimized_ES_S0.cs) *(one setting)* | 1.09 | 1.22 | 1.06 | 0.72 | $11,708 | $11,203 | 9 |
| **ES** | [ATS Strategy 112 Optimized](independent-strategies/per-future/ES/Strategy112Optimized_ES_S0.cs) *(one setting)* | 0.69 | 1.62 | 0.55 | -0.09 | $3,860 | $14,978 | 0 |
| **ES** | [OrderFlox MORB V2 Overnight Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenMORBV2OvernightOptimized_ES_S0.cs) *(one setting)* | 0.71 | 1.22 | 0.28 | 0.28 | $10,235 | $24,325 | 2 |
| **ES** | [ATS Strategy 115 Optimized](independent-strategies/per-future/ES/Strategy115Optimized_ES_S0.cs) *(one setting)* | 0.57 | 1.28 | 0.46 | -0.08 | $11,111 | $39,606 | 11 |
| **ES** | [NinjaBot Impulse Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/ES/OpenImpulseOptimized_ES_S0.cs) *(one setting)* | 0.63 | 0.99 | 0.67 |  | $12,412 | $42,629 | 1 |
| **ES** | [ATS Strategy 5 Enhanced Optimized](independent-strategies/per-future/ES/Strategy5EnhancedOptimized_ES_S0.cs) *(one setting)* | 0.61 | 0.99 | 0.70 |  | $7,988 | $16,648 | 1 |
| **ES** | [ATS Strategy 120a Optimized](independent-strategies/per-future/ES/Strategy120aOptimized_ES_S0.cs) *(one setting)* | 0.53 | 1.07 | 0.19 |  | $14,733 | $52,305 | 0 |
| **ES** | [NinjaBot Volatility Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/ES/OpenVolatilityOptimized_ES_S0.cs) *(one setting)* | 0.18 | 1.32 | 0.22 |  | $3,168 | $67,645 | 10 |
| **ES** | [OrderFlox VORB](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenVORB_ES_S0.cs) *(one setting)* | 0.76 | 0.70 | 0.95 |  | $14,421 | $21,723 | 9 |
| **ES** | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenPressureFlow_ES_S0.cs) | 0.64 | 0.74 | 1.59 | 0.92 | $9,099 | $20,471 | 1 |
| **ES** | [ATS Strategy 1 Enhanced Optimized](independent-strategies/per-future/ES/Strategy1EnhancedOptimized_ES_S0.cs) *(one setting)* | 0.23 | 0.87 | 0.38 |  | $2,509 | $20,193 | 1 |
| **ES** | [ATS Strategy 130 Optimized](independent-strategies/per-future/ES/Strategy130Optimized_ES_S0.cs) *(one setting)* | 0.08 | 0.84 | 0.08 |  | $151 | $6,642 | 3 |
| **ES** | [ATS Strategy 120b Optimized](independent-strategies/per-future/ES/Strategy120bOptimized_ES_S0.cs) *(one setting)* *(standard fills)* | 0.17 | 0.66 | 0.06 |  | $2,759 | $39,491 | 0 |
| **ES** | [ATS Strategy 3 Enhanced (July) Optimized](independent-strategies/per-future/ES/Strategy3EnhJulyOptimized_ES_S0.cs) *(one setting)* | 0.26 | 0.55 | 0.15 |  | $7,150 | $59,926 | 1 |
| **ES** | [ATS Strategy 134 Optimized](independent-strategies/per-future/ES/Strategy134Optimized_ES_S0.cs) *(one setting)* | 0.18 | 0.27 | 0.52 |  | $1,475 | $14,711 | 16 |
| **ES** | [NinjaBot Momentum](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/ES/OpenMomentum_ES_S0.cs) *(one setting)* | 0.03 | 0.27 | 0.17 |  | $204 | $13,813 | 3 |
| **MES** | [OrderFlox PressureFlow Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenPressureFlowOptimized_MES.cs) *(one setting)* | 0.92 | 1.75 | 1.13 | 0.27 | $792 | $1,682 | 7 |
| **MES** | [OrderFlox VBreak2 Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenVBreak2Optimized_MES_S0.cs) *(one setting)* | 1.03 | 1.34 | 1.01 | 0.31 | $1,219 | $1,950 | 7 |
| **MES** | [OrderFlox VBreak1 Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenVBreak1Optimized_MES_S0.cs) *(one setting)* | 1.10 | 1.16 | 1.06 | 0.55 | $899 | $864 | 8 |
| **MES** | [OrderFlox VORB Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenVORBOptimized_MES_S0.cs) *(one setting)* | 0.82 | 1.41 | 0.60 | 0.82 | $1,339 | $2,200 | 7 |
| **MES** | [OrderFlox MORB V1 Overnight Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenMORBV1OvernightOptimized_MES_S0.cs) *(one setting)* | 1.03 | 1.12 | 0.35 | 0.57 | $1,088 | $1,151 | 2 |
| **MES** | [NinjaBot Impulse Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/MES/OpenImpulseOptimized_MES_S0.cs) *(one setting)* | 0.84 | 1.01 | 0.79 | 0.52 | $1,649 | $2,660 | 1 |
| **MES** | [OrderFlox VBreak1](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenVBreak1_MES_S0.cs) | 0.80 | 0.97 | 0.25 | 0.87 | $725 | $1,310 | 7 |
| **MES** | [OrderFlox MORB V2 Overnight Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenMORBV2OvernightOptimized_MES_S0.cs) *(one setting)* | 0.55 | 1.11 | 0.06 | 0.38 | $804 | $2,608 | 3 |
| **MES** | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenPressureFlow_MES_S0.cs) | 0.65 | 0.86 | 1.23 | 0.72 | $926 | $2,155 | 1 |
| **MES** | [OrderFlox VORB](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenVORB_MES_S0.cs) *(one setting)* | 0.81 | 0.67 | 0.89 |  | $1,532 | $2,467 | 7 |
| **MES** | [ATS Strategy 120a Optimized](independent-strategies/per-future/MES/Strategy120aOptimized_MES_S0.cs) *(one setting)* | 0.41 | 0.90 | 0.03 | 0.38 | $1,137 | $5,604 | 0 |
| **MES** | [ATS Strategy 115 Optimized](independent-strategies/per-future/MES/Strategy115Optimized_MES_S0.cs) *(one setting)* | 0.29 | 0.88 | 0.32 |  | $584 | $4,086 | 9 |
| **MES** | [ATS Strategy 5 Enhanced Optimized](independent-strategies/per-future/MES/Strategy5EnhancedOptimized_MES_S0.cs) *(one setting)* | 0.33 | 0.70 | 0.41 |  | $424 | $2,058 | 1 |
| **MES** | [ATS Strategy 3 Enhanced (July) Optimized](independent-strategies/per-future/MES/Strategy3EnhJulyOptimized_MES_S0.cs) *(one setting)* | 0.10 | 0.44 | 0.01 |  | $268 | $6,683 | 1 |
| **MES** | [ATS Strategy 2 Enhanced Optimized](independent-strategies/per-future/MES/Strategy2EnhancedOptimized_MES_S0.cs) *(one setting)* | 0.03 | 0.34 | 0.32 |  | $8 | $471 | 1 |
| **CL** | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/CL/OpenPressureFlow_CL.cs) | 0.75 | 0.81 | 1.01 |  | $4,562 | $5,214 | 0 |
| **CL** | [ATS Strategy 182 (published rules)](independent-strategies/per-future/CL/Strategy182PortfolioAcceleration_CL.cs) | 0.34 | 0.54 | 0.03 |  | $3,526 | $22,033 | 0 |
| **CL** | [ATS Strategy 134 Optimized](independent-strategies/per-future/CL/Strategy134Optimized_CL_S0.cs) | 0.40 | 0.39 | 0.22 |  | $3,884 | $14,038 | 0 |
| **CL** | [OrderFlox PressureFlow Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/CL/OpenPressureFlowOptimized_CL_S0.cs) | 0.01 | -0.53 | 0.18 |  | $40 | $16,261 | 0 |
| **NQ** | [OrderFlox VORB](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVORB_NQ.cs) *(one setting)* | 2.39 | 2.39 | 2.96 |  | $72,190 | $22,901 | 3 |
| **NQ** | [OrderFlox VORB Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVORBOptimized_NQ.cs) *(one setting)* | 2.25 | 2.44 | 2.73 | 2.16 | $65,696 | $19,413 | 3 |
| **NQ** | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenPressureFlow_NQ_S0.cs) | 1.82 | 2.55 | 1.46 | 1.49 | $38,970 | $15,633 | 0 |
| **NQ** | [NinjaBot Momentum Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenMomentumOptimized_NQ_S0.cs) *(one setting)* | 1.21 | 3.07 | 0.25 | 1.31 | $12,072 | $37,844 | 2 |
| **NQ** | [OrderFlox VBreak2 Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVBreak2Optimized_NQ_S0.cs) *(one setting)* | 2.21 | 2.04 | 2.48 | 2.06 | $38,312 | $10,549 | 3 |
| **NQ** | [OrderFlox VBreak2](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVBreak2_NQ_S0.cs) | 2.00 | 2.23 | 1.38 | 1.44 | $32,443 | $13,629 | 3 |
| **NQ** | [OrderFlox PressureFlow Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenPressureFlowOptimized_NQ_S0.cs) *(one setting)* | 1.78 | 2.31 | 1.95 | 1.15 | $28,632 | $13,227 | 3 |
| **NQ** | [NinjaBot Momentum](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenMomentum_NQ_S0.cs) *(one setting)* | 0.86 | 2.95 | 0.46 |  | $11,407 | $46,393 | 1 |
| **NQ** | [OrderFlox MORB V1 Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenMORBV1Optimized_NQ_S0.cs) *(one setting)* | 1.05 | 2.32 | 0.16 | 0.99 | $22,155 | $46,814 | 0 |
| **NQ** | [OrderFlox MORB V1](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenMORBV1_NQ_S0.cs) | 1.01 | 2.34 | 0.13 | 1.22 | $19,330 | $56,009 | 0 |
| **NQ** | [OrderFlox VBreak1 Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVBreak1Optimized_NQ_S0.cs) *(one setting)* | 1.70 | 1.60 | 1.89 | 1.52 | $33,564 | $21,854 | 3 |
| **NQ** | [OrderFlox VBreak1](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVBreak1_NQ_S0.cs) | 1.59 | 1.51 | 1.69 | 1.25 | $35,011 | $21,324 | 3 |
| **NQ** | [OrderFlox MORB V1 Overnight Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenMORBV1OvernightOptimized_NQ_S0.cs) *(one setting)* | 1.26 | 1.81 | 1.19 |  | $33,209 | $20,217 | 1 |
| **NQ** | [NinjaBot Trend](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenTrend_NQ_S0.cs) | 0.95 | 1.98 | 0.57 | 0.67 | $13,920 | $20,899 | 3 |
| **NQ** | [ATS Strategy 115 Optimized](independent-strategies/per-future/NQ/Strategy115Optimized_NQ_S0.cs) *(one setting)* | 1.05 | 1.66 | 0.90 |  | $40,170 | $36,532 | 4 |
| **NQ** | [NinjaBot Range Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenRangeOptimized_NQ_S0.cs) *(one setting)* | 0.94 | 1.59 | 0.85 |  | $35,157 | $39,995 | 0 |
| **NQ** | [NinjaBot Impulse Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenImpulseOptimized_NQ_S0.cs) *(one setting)* | 1.00 | 1.43 | 1.00 |  | $38,511 | $43,045 | 0 |
| **NQ** | [ATS Strategy 159 Optimized](independent-strategies/per-future/NQ/Strategy159Optimized_NQ_S0.cs) *(one setting)* | 0.82 | 1.57 | 1.05 |  | $16,335 | $31,410 | 3 |
| **NQ** | [NinjaBot Trend Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenTrendOptimized_NQ_S0.cs) *(one setting)* | 0.86 | 1.48 | 0.88 |  | $18,938 | $29,731 | 2 |
| **NQ** | [ATS Strategy 1 Enhanced Optimized](independent-strategies/per-future/NQ/Strategy1EnhancedOptimized_NQ_S0.cs) *(one setting)* | 0.76 | 1.53 | 0.64 |  | $16,192 | $24,169 | 0 |
| **NQ** | [NinjaBot TS4](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenTS4_NQ_S0.cs) *(one setting)* | 0.71 | 1.48 | 0.65 |  | $6,578 | $15,174 | 1 |
| **NQ** | [NinjaBot TS4 Optimized Hold-Limited](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenTS4OptimizedHoldLimited_NQ_S0.cs) *(one setting)* | 0.73 | 1.24 | 0.56 |  | $8,917 | $29,685 | 0 |
| **NQ** | [NinjaBot Volatility Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenVolatilityOptimized_NQ_S0.cs) *(one setting)* | 0.80 | 1.12 | 1.16 |  | $25,338 | $38,629 | 4 |
| **NQ** | [ATS Strategy 210A Optimized](independent-strategies/per-future/NQ/Strategy210AOptimized_NQ_S0.cs) *(one setting)* | 0.86 | 1.03 | 0.84 |  | $28,931 | $46,587 | 0 |
| **NQ** | [ATS Strategy 210B Optimized](independent-strategies/per-future/NQ/Strategy210BOptimized_NQ_S0.cs) *(one setting)* | 0.80 | 0.99 | 1.08 |  | $34,508 | $55,725 | 0 |
| **NQ** | [ATS Strategy 131 Optimized](independent-strategies/per-future/NQ/Strategy131Optimized_NQ_S0.cs) *(one setting)* | 0.65 | 1.09 | 0.80 |  | $8,032 | $30,680 | 0 |
| **NQ** | [NinjaBot TS4 Optimized](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenTS4Optimized_NQ_S0.cs) *(one setting)* | 0.72 | 1.00 | 0.67 |  | $12,340 | $34,030 | 0 |
| **NQ** | [OrderFlox MORB V2 Overnight Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenMORBV2OvernightOptimized_NQ_S0.cs) *(one setting)* | 0.64 | 1.03 | 0.64 |  | $17,594 | $34,874 | 1 |
| **NQ** | [ATS Strategy 120a Optimized](independent-strategies/per-future/NQ/Strategy120aOptimized_NQ_S0.cs) *(one setting)* | 0.65 | 0.97 | 0.27 |  | $33,111 | $96,526 | 0 |
| **NQ** | [ATS Strategy 130 Optimized](independent-strategies/per-future/NQ/Strategy130Optimized_NQ_S0.cs) *(one setting)* | 0.58 | 1.00 | 0.64 |  | $2,240 | $6,076 | 0 |
| **NQ** | [ATS Strategy 134 Optimized](independent-strategies/per-future/NQ/Strategy134Optimized_NQ_S0.cs) *(one setting)* | 0.57 | 0.97 | 0.51 |  | $10,188 | $22,340 | 6 |
| **NQ** | [ATS Strategy 4 Enhanced Optimized](independent-strategies/per-future/NQ/Strategy4EnhancedOptimized_NQ_S0.cs) *(one setting)* | 0.55 | 0.94 | 0.27 |  | $14,133 | $45,446 | 0 |
| **NQ** | [ATS Strategy 3 Enhanced (July) Optimized](independent-strategies/per-future/NQ/Strategy3EnhJulyOptimized_NQ_S0.cs) *(one setting)* | 0.55 | 0.66 | 0.92 |  | $27,653 | $99,332 | 0 |
| **NQ** | [NinjaBot Volatility Optimized Hold-Limited](https://github.com/sppburke/ninja-bot/blob/main/Per-Future%20Strategies/NQ/OpenVolatilityOptimizedHoldLimited_NQ_S0.cs) *(one setting)* | 0.19 | 1.00 | 0.17 |  | $5,754 | $92,235 | 4 |
| **NQ** | [ATS Strategy 120a Enhanced Optimized](independent-strategies/per-future/NQ/Strategy120aEnhOptimized_NQ_S0.cs) *(one setting)* | 0.31 | 0.56 | 0.08 |  | $14,307 | $96,334 | 0 |
| **NQ** | [ATS Strategy 2 Enhanced Optimized](independent-strategies/per-future/NQ/Strategy2EnhancedOptimized_NQ_S0.cs) *(one setting)* | 0.54 | 0.08 | 0.62 |  | $2,616 | $8,423 | 0 |
| **NQ** | [ATS Strategy 4455 Optimized](independent-strategies/per-future/NQ/Strategy4455Optimized_NQ_S0.cs) *(one setting)* | 0.07 | 0.44 | 0.15 |  | $641 | $21,842 | 0 |
| **NQ** | [ATS Strategy 112 Optimized](independent-strategies/per-future/NQ/Strategy112Optimized_NQ_S0.cs) *(one setting)* | 0.18 | 0.28 | 0.39 |  | $1,374 | $12,064 | 0 |
| **NQ** | [ATS Strategy 184 (published rules)](independent-strategies/per-future/NQ/Strategy184PortfolioMomentum8_NQ.cs) | 0.16 | 0.13 | 0.44 |  | $3,722 | $56,895 | 0 |
| **NG** | [OrderFlox PressureFlow](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NG/OpenPressureFlow_NG.cs) | 0.60 | 1.07 | 0.26 |  | $5,467 | $14,201 | 0 |
| **NG** | [ATS Strategy 115 Optimized](independent-strategies/per-future/NG/Strategy115Optimized_NG_S0.cs) | 0.34 | 0.51 | 0.03 |  | $5,308 | $31,004 | 0 |
| **NG** | [ATS Strategy 134 Optimized](independent-strategies/per-future/NG/Strategy134Optimized_NG_S0.cs) | 0.52 | 0.04 | 0.44 |  | $5,222 | $11,643 | 0 |
| **NG** | [ATS Strategy 210A Optimized](independent-strategies/per-future/NG/Strategy210AOptimized_NG_S0.cs) | 0.22 | 0.09 | 0.30 |  | $2,387 | $17,114 | 0 |
| **NG** | [ATS Strategy 210B Optimized](independent-strategies/per-future/NG/Strategy210BOptimized_NG_S0.cs) | 0.27 | -0.04 | 0.77 |  | $3,778 | $32,742 | 0 |
| **NG** | [OrderFlox VBreak1](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NG/OpenVBreak1_NG_S0.cs) | 0.03 | 0.07 | 0.02 |  | $196 | $14,836 | 0 |

## The basket in numbers

**Its strategies, each at the basket's size** (a year is 252 days of the basket's common calendar, so these figures can differ slightly from the one-contract tables)

| Strategy | Contracts | Bars | Sharpe, all years | Sharpe since 2024 | January choice, 2021 to 2026 | Net a year at this size | Net, all years, at this size | Largest drawdown at this size | Profit factor | Winners | Trade signals | Signals a year |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **ES** [OrderFlox VBreak1 Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/ES/OpenVBreak1Optimized_ES_S0.cs) | 4 | 1 min | 1.09 | 1.22 | 0.72 | $46,832 | $365,739 | $44,811 | 1.32 | 39% | 1,056 | 135 |
| **MES** [OrderFlox PressureFlow Optimized](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MES/OpenPressureFlowOptimized_MES.cs) | 6 | 1 min | 0.92 | 1.75 | 0.27 | $4,729 | $36,930 | $10,089 | 1.32 | 45% | 613 | 78 |
| **MNQ** [OrderFlox VBreak2](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/MNQ/OpenVBreak2_MNQ_S0.cs) | 11 | 1 min | 2.07 | 2.26 | 1.36 | $53,705 | $419,411 | $22,487 | 1.26 | 66% | 3,765 | 482 |
| **NQ** [OrderFlox VORB](https://github.com/sppburke/orderflox-strategies/blob/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture/NQ/OpenVORB_NQ.cs) | 3 | 1 min | 2.39 | 2.39 | one setting | $216,571 | $1,691,314 | $68,703 | 1.47 | 46% | 1,741 | 223 |

**The recommended basket beside three others.** Each strategy trades the number of contracts shown. The provisional mix of 14:00 was chosen under an earlier, looser size rule.

| Measure | Recommended | More money | Smoothest | Provisional (13 December, 14:00) |
|---|---:|---:|---:|---:|
| Contracts | ES VBreak1 Optimized: 4<br>MES PressureFlow Optimized: 6<br>MNQ VBreak2: 11<br>NQ VORB: 3 | ES VBreak1 Optimized: 7<br>MES VORB Optimized: 5<br>MNQ VORB: 10<br>NQ VORB: 3 | ES Strategy 2 Enhanced Optimized: 1<br>MNQ VORB: 12<br>NQ VBreak2 Optimized: 2 | ES PressureFlow Optimized: 9<br>MES VBreak2 Optimized: 7<br>MNQ VORB Optimized: 12<br>NQ VORB Optimized: 3 |
| Capital to set aside | $956,682 (1.91% of the pool) | $1,186,016 (2.37% of the pool) | $529,405 (1.06% of the pool) | $1,398,400 (2.80% of the pool) |
| Sharpe, all years | **2.66** | **2.38** | **2.89** | **2.26** |
| Sharpe since 2024 | 2.84 | 2.53 | 2.97 | 2.94 |
| Net a year | **$321,837** | **$375,312** | **$162,733** | **$352,507** |
| Net, all years | $2,513,394 | $2,931,006 | $1,270,866 | $2,752,914 |
| Return on the $50 million a year | 0.64% | 0.75% | 0.33% | 0.71% |
| Return on the capital set aside a year | 33.6% | 31.6% | 30.7% | 25.2% |
| Volatility a year | $120,951 | $157,903 | $56,382 | $155,666 |
| Sortino | 5.18 | 4.50 | 5.54 | 4.84 |
| Calmar | 4.63 | 3.75 | 5.24 | 3.79 |
| Largest drawdown | $69,472, high 2026-08-06, made up 2026-10-30 | $100,073, high 2026-08-06, made up 2026-11-09 | $31,081, high 2026-09-23, made up 2026-10-22 | $92,996, high 2021-09-28, made up 2022-03-07 |
| Worst day | -$25,921 (2025-04-07) | -$38,932 (2025-04-07) | -$14,225 (2025-08-20) | -$24,094 (2025-11-07) |
| Worst week | -$38,443 (2026-09-26 to 2026-10-02) | -$49,752 (2022-10-29 to 2022-11-04) | -$22,769 (2026-09-26 to 2026-10-02) | -$40,998 (2026-04-25 to 2026-05-01) |
| Worst month | -$28,283 (2024-09) | -$37,533 (2023-09) | -$17,217 (2025-09) | -$50,738 (2022-06) |
| Best month | $121,976 (2022-07) | $166,333 (2022-07) | $65,464 (2025-10) | $202,312 (2022-05) |
| Months with a gain | 73.9% | 73.9% | 81.5% | 70.7% |
| On the worst 5% of days: loses at least / on average | $8,691 / $11,016 | $11,096 / $15,071 | $3,965 / $5,921 | $8,976 / $12,810 |
| On the worst 1% of days: loses at least / on average | $12,531 / $15,069 | $16,921 / $21,752 | $7,114 / $9,136 | $15,198 / $18,134 |
| Trade signals, all years | 7,175 | 6,258 | 4,815 | 5,116 |
| Trade signals a year | 919 | 801 | 617 | 655 |
| Winners | 55.6% | 41.7% | 58.9% | 43.6% |
| Profit factor of all trades | 1.39 | 1.41 | 1.42 | 1.46 |
| Most contracts open at once | 24 | 25 | 15 | 31 |

| Net per calendar year | 2019 (from May) | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (to 8 December) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Recommended | -$14,080 | $217,361 | $344,725 | $537,466 | $246,019 | $368,133 | $295,566 | $518,204 |
| More money | -$939 | $198,385 | $411,117 | $625,664 | $320,866 | $439,075 | $373,605 | $563,234 |
| Smoothest | -$16,678 | $144,966 | $159,452 | $255,916 | $153,685 | $206,662 | $145,545 | $221,317 |
| Provisional (13 December, 14:00) | -$6,246 | $111,603 | $120,228 | $740,287 | $169,094 | $559,374 | $430,840 | $627,734 |

| Daily results move together (1 = fully) | ES VBreak1 Optimized | MES PressureFlow Optimized | MNQ VBreak2 | NQ VORB |
|---|---:|---:|---:|---:|
| ES VBreak1 Optimized | 1.00 | 0.31 | 0.28 | 0.20 |
| MES PressureFlow Optimized | 0.31 | 1.00 | 0.33 | 0.20 |
| MNQ VBreak2 | 0.28 | 0.33 | 1.00 | 0.26 |
| NQ VORB | 0.20 | 0.20 | 0.26 | 1.00 |

## Managing the size

**What more size costs.** Larger orders move the price. With that cost estimated, the basket made $290,300 a year, Sharpe 2.40 at the sizes above; $117,183 a year, Sharpe 2.50 at half size, rounded down (2 ES, 3 MES, 5 MNQ and 1 NQ); and $531,164 a year, Sharpe 2.20 at double size, which is above the limits and only a stress test. Doubling the size does not double the profit.

| Strategy | Contracts | Its own size limit | Tightest minute | Trades per contract in that minute | Usual volume of that minute | Cut the size if that volume falls below | Pause the strategy after this loss from its high |
|---|---:|---:|---:|---:|---:|---:|---:|
| **ES** VBreak1 Optimized | 4 | 9 | 12:59 CT | 1 | 1,292 (252 sessions) | 533.5 | $67,216 |
| **MES** PressureFlow Optimized | 6 | 6 | 13:30 CT | 1 | 932.5 (60 sessions) | 800 | $15,134 |
| **MNQ** VBreak2 | 11 | 11 | 13:31 CT | 2 | 2,959 (252 sessions) | 2,933.5 | $33,730 |
| **NQ** VORB | 3 | 3 | 13:30 CT | 1 | 453 (252 sessions) | 400 | $103,055 |

**How the limit works.** Usual volume is the median of that minute over the last 60 and over the last 252 sessions; the lower one counts. In every minute, all contracts a strategy bought and sold in the back-test stay within 0.75% of it. Two trades per contract in a minute mean that the volume used is twice the number of contracts. NQ with MNQ, and ES with MES, share one market. Counted in minis (ten micros are one mini), both together stay within 0.75% of: mini volume + micro volume ÷ 20, rounded down to a tenth. The limits in the ranking are looser: one order a minute and 252 sessions only.

**What the back-test cannot show.** It checks the trades that happened against the usual volume. On quiet days the real volume is lower, and orders that are waiting also take room, so the rules below can skip trades that the back-test made. The strategy files do not apply these rules by themselves.

**Rules** (the numbers are computed, the rules are a judgement):

- **Start** with about half the contracts for the first two weeks: 2 ES, 3 MES, 5 MNQ and 1 NQ. Then compare fills, margin and volume with this page before going to the sizes in the table.
- **Before every entry**, add up the contracts of that minute: already traded, in waiting orders, and the new order. A stop and a target for the same position count once, because only one of them can fill. If the sum is more than 0.75% of the usual volume of that minute, or more than the share that the two contracts of one index have together, skip the entry. Never skip an exit or a stop.
- **Check the volume** on the first trading day of each month and after every roll. If it is below the number in the table, or another minute in which the strategy trades has become the thinnest, cut the size the same day. More contracts than in the table: only if every limit allows it, and at most one more per month.
- **Halve** a strategy if its last 20 trades slipped more than two ticks per order on average, measured from the middle of bid and offer. **Pause** it after the loss in the table, one and a half times its worst back-tested drawdown.
- **Roll** every future on the official rollover date that NinjaTrader shows, and trade half size until two full sessions in the new month had enough volume.

## How far to trust these numbers

**Expect less than the tables show.** The strategies, their settings and the mix were chosen on the same years they are judged on. The figures below compare the past with the past; they are not a forecast.

**Settings chosen from the past.** From 2021 to 2026 the basket made $379,250 a year with a Sharpe ratio of 2.91. With the settings chosen anew each January from earlier trades it made $321,398 a year with 2.62. NQ VORB kept its original settings, the only ones tested.

**The hard test: strategies chosen from the past too.** Each January, for NQ, MNQ, ES and MES, only the years before decide which strategies and settings trade. Every strategy needed a positive Sharpe ratio with High fills in those years. One with several settings also had to keep at least half of its Sharpe ratio with Standard fills, measured on its best setting that was tested both ways. Its settings were then scored by their Sharpe ratio over all earlier years and over the last two, averaged with neighboring settings; the one that traded could differ from the one checked. That made $280,964 a year with a Sharpe ratio of 1.50 and a largest drawdown of $164,142. With the best three strategies of each future it was $234,753 a year and 1.86, with fractions of a contract. This test still knows too much: the rules were written in 2026, and the list of settings and the sizes come from all the years. In some minutes it also trades more than today's volume limits allow, because it does not check several trades in one minute or the limit two contracts of one index share.

| 2021 to 2026 | Sharpe | Net a year | Largest drawdown | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (to 8 December) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Same basket, settings as in the files | 2.91 | $379,250 | $69,472 | $344,725 | $537,466 | $246,019 | $368,133 | $295,566 | $518,204 |
| Same basket, settings chosen anew each January | 2.62 | $321,398 | $76,000 | $330,914 | $419,279 | $248,758 | $323,879 | $243,043 | $391,847 |
| **Strategy and settings chosen anew each January**, best one of each index future | **1.50** | **$280,964** | **$164,142** | -$27,814 | $252,324 | $239,738 | $511,691 | $282,937 | $452,550 |
| The same with the best three of each | 1.86 | $234,753 | $74,965 | $147,540 | $180,933 | $200,945 | $333,296 | $205,364 | $361,866 |

Settings chosen each January were tested with Standard fills, settings that stay the same with High fills. The two rows of the hard test use their own sizes and not the profit and risk limits behind the recommended mix.

Other limits:

- **Worse fills.** With one more tick of cost on every order, the basket's Sharpe ratio falls from 2.66 to 2.44.
- **No real money yet.** These are back-tests. After corrections, the plain versions of the six OrderFlox strategies gave the same orders and fills as the vendor's builds in selected runs of NinjaTrader's market replay (MNQ, autumn 2026). The Optimized versions have no vendor's build to compare with. Nothing in this study has traded a live account.
- **The index futures are two markets, not four.** NQ and MNQ follow the same index, and so do ES and MES.
- **Where it stands.** On 8 December 2026 the basket was $22,285 below its high of 18 November 2026. Its largest drawdown so far is $69,472.

## Full statistics of the best strategies

One contract, after fees and slippage.

**Risk and return**

| Future | Net, whole period | Net a day | Capital for one contract | Return on it a year | Sortino | Profit factor | Largest drawdown | It lasted | Calmar | Worst day | Worst month |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **MNQ** | $46,507 | $23.67 | $13,923 | 42.8% | 4.22 | 1.47 | $1,857 | not recovered | 3.21 | -$203 (2020-02-24) | -$1,162 (2026-11) |
| **ZN** | -$8,630 | -$4.40 | $6,188 | -17.9% | -0.70 | 0.78 | $9,947 | not recovered | -0.11 | -$1,988 (2022-11-10) | -$1,633 (2022-11) |
| **ZF** | $823 | $0.42 | $4,125 | 2.6% | 0.26 | 1.08 | $1,704 | 1091 sessions | 0.06 | -$418 (2023-08-10) | -$562 (2020-02) |
| **ZT** | $671 | $0.34 | $3,960 | 2.2% | 0.20 | 1.08 | $1,491 | 657 sessions | 0.06 | -$511 (2021-11-30) | -$402 (2024-01) |
| **ES** | $65,486 | $33.28 | $83,882 | 10.0% | 1.99 | 1.38 | $15,232 | 681 sessions | 0.55 | -$2,985 (2020-03-24) | -$4,263 (2020-04) |
| **MES** | $6,155 | $3.14 | $8,388 | 9.4% | 1.86 | 1.32 | $1,682 | 759 sessions | 0.47 | -$216 (2022-11-02) | -$456 (2020-04) |
| **TN** | $1,799 | $0.92 | $8,415 | 2.8% | 0.25 | 1.09 | $4,165 | not recovered | 0.06 | -$645 (2022-07-26) | -$945 (2022-05) |
| **FGBL** | $1,304 | $0.67 | $6,522 | 2.6% | 0.11 | 1.04 | $5,030 | 1510 sessions | 0.03 | -$1,138 (2022-10-24) | -$1,205 (2020-02) |
| **CL** | $31,625 | $18.10 | $25,621 | 17.8% | 1.37 | 1.22 | $5,214 | 344 sessions | 0.87 | -$1,731 (2026-03-18) | -$3,459 (2026-03) |
| **FGBM** | -$8,871 | -$4.58 | $3,587 | -32.2% | -0.73 | 0.78 | $12,092 | not recovered | -0.10 | -$1,664 (2022-06-15) | -$1,545 (2023-11) |
| **NQ** | $563,771 | $286.47 | $139,226 | 51.9% | 4.50 | 1.47 | $22,901 | 73 sessions | 3.15 | -$2,015 (2020-02-24) | -$8,998 (2026-03) |
| **UB** | -$9,830 | -$5.02 | $16,995 | -7.4% | -0.54 | 0.86 | $18,380 | not recovered | -0.07 | -$2,098 (2022-09-21) | -$2,298 (2022-09) |
| **FGBS** | -$797 | -$0.41 | $1,390 | -7.5% | -0.23 | 0.93 | $2,044 | not recovered | -0.05 | -$383 (2023-12-13) | -$374 (2026-10) |
| **ZB** | -$8,016 | -$4.09 | $12,210 | -8.4% | -0.35 | 0.89 | $17,100 | not recovered | -0.06 | -$2,383 (2019-08-07) | -$2,883 (2023-03) |
| **FESX** | -$328 | -$0.17 | $15,507 | -0.3% | -0.03 | 0.99 | $11,058 | not recovered | 0.00 | -$893 (2020-03-25) | -$1,538 (2022-06) |
| **ZQ** | -$984 | -$0.50 | $741 | -17.1% | -1.39 | 0.55 | $1,078 | not recovered | -0.12 | -$75 (2023-03-14) | -$373 (2020-03) |
| **NG** | $42,501 | $21.70 | $11,051 | 49.5% | 1.00 | 1.18 | $14,201 | 232 sessions | 0.38 | -$2,706 (2022-06-15) | -$11,260 (2022-08) |
| **ZC** | -$8,101 | -$4.25 | $3,630 | -29.5% | -1.16 | 0.72 | $8,539 | not recovered | -0.13 | -$551 (2022-01-12) | -$1,415 (2022-01) |

**Trades**

| Future | Trades | A year | Winners | Average trade | Average win | Average loss | Largest loss | Longest losing streak | Minutes held | Time in the market | Net from longs | Net from shorts |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **MNQ** | 1,726 | 221 | 37.6% | $26.95 | $224 | -$92 | -$203 | 14 | 146 | 9.3% | $24,083 | $22,424 |
| **ZN** | 280 | 36 | 41.1% | -$30.82 | $267 | -$239 | -$1,988 | 9 | 622 | 6.4% | -$7,624 | -$1,006 |
| **ZF** | 237 | 30 | 42.6% | $3.47 | $109 | -$75 | -$418 | 16 | 253 | 2.2% | -$2,507 | $3,330 |
| **ZT** | 221 | 28 | 46.6% | $3.04 | $89 | -$72 | -$511 | 11 | 384 | 3.1% | -$269 | $940 |
| **ES** | 567 | 73 | 46.9% | $115.49 | $887 | -$567 | -$1,818 | 8 | 132 | 2.8% | $35,426 | $30,059 |
| **MES** | 613 | 79 | 45.4% | $10.04 | $91 | -$57 | -$183 | 9 | 126 | 2.9% | $3,903 | $2,252 |
| **TN** | 184 | 24 | 47.3% | $9.78 | $256 | -$211 | -$645 | 6 | 208 | 1.4% | $583 | $1,216 |
| **FGBL** | 160 | 21 | 48.8% | $8.15 | $431 | -$394 | -$1,138 | 9 | 567 | 5.6% | $360 | $944 |
| **CL** | 646 | 93 | 42.6% | $48.95 | $649 | -$396 | -$1,465 | 14 | 90 | 2.4% | $14,352 | $17,273 |
| **FGBM** | 348 | 45 | 44.0% | -$25.49 | $211 | -$211 | -$1,664 | 9 | 709 | 15.2% | $0 | -$8,871 |
| **NQ** | 1,741 | 223 | 46.1% | $323.82 | $2,186 | -$1,271 | -$2,015 | 9 | 190 | 12.2% | $275,341 | $288,430 |
| **UB** | 391 | 50 | 38.1% | -$25.14 | $398 | -$286 | -$2,098 | 11 | 90 | 1.3% | $0 | -$9,830 |
| **FGBS** | 324 | 42 | 45.4% | -$2.46 | $68 | -$61 | -$383 | 7 | 715 | 14.2% | $0 | -$797 |
| **ZB** | 292 | 38 | 39.7% | -$27.45 | $586 | -$432 | -$2,317 | 9 | 603 | 6.5% | -$1,349 | -$6,666 |
| **FESX** | 261 | 34 | 45.2% | -$1.26 | $281 | -$234 | -$893 | 8 | 269 | 4.3% | -$3,372 | $3,045 |
| **ZQ** | 173 | 22 | 49.1% | -$5.68 | $14 | -$25 | -$36 | 11 | 18 | 0.1% | -$342 | -$641 |
| **NG** | 912 | 117 | 48.5% | $46.60 | $627 | -$499 | -$2,706 | 11 | 230 | 7.7% | $17,031 | $25,470 |
| **ZC** | 322 | 43 | 44.1% | -$25.16 | $146 | -$160 | -$357 | 9 | 190 | 3.0% | $0 | -$8,101 |

**Net result per calendar year**

| Future | 2019 (from May) | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 (to 8 December) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **MNQ** | -$312 | $2,856 | $3,133 | $10,718 | $5,164 | $8,560 | $6,915 | $9,474 |
| **ZN** | -$213 | -$2,109 | -$1,522 | -$1,182 | -$1,472 | -$1,854 | $68 | -$347 |
| **ZF** | $192 | -$170 | -$814 | $116 | $665 | $385 | $1,277 | -$829 |
| **ZT** | -$156 | -$398 | -$875 | $1,602 | $928 | -$468 | $105 | -$66 |
| **ES** | $401 | -$3,613 | -$4,141 | $20,584 | -$5,409 | $17,150 | $16,685 | $23,828 |
| **MES** | -$85 | -$233 | -$842 | $2,164 | -$527 | $1,628 | $1,296 | $2,753 |
| **TN** | $1,366 | $1,983 | -$377 | -$689 | -$678 | -$1,209 | -$135 | $1,537 |
| **FGBL** | -$1,150 | -$410 | -$2,315 | -$577 | $1,233 | $1,643 | $248 | $2,632 |
| **CL** | $2,814 | $383 | $5,501 | $7,824 | -$161 | $414 | $4,688 | $10,162 |
| **FGBM** | -$100 | -$3,134 | -$420 | -$102 | -$3,714 | -$3,076 | -$95 | $1,771 |
| **NQ** | -$2,581 | $45,261 | $78,720 | $123,540 | $69,226 | $98,121 | $66,951 | $84,534 |
| **UB** | $604 | $6,965 | -$4,691 | -$4,410 | -$6,406 | $2,599 | -$4,566 | $76 |
| **FGBS** | $2 | -$291 | -$323 | $715 | -$841 | -$771 | $235 | $478 |
| **ZB** | -$1,451 | $4,496 | -$3,273 | -$686 | -$7,407 | -$1,240 | -$2,623 | $4,168 |
| **FESX** | -$692 | -$4,606 | -$676 | -$3,362 | -$1,450 | $3,075 | $2,735 | $4,648 |
| **ZQ** | -$77 | -$254 | -$23 | -$320 | -$152 | -$101 | -$28 | -$28 |
| **NG** | -$960 | $2,064 | $9,641 | $12,638 | -$2,640 | $10,943 | $12,376 | -$1,561 |
| **ZC** | -$727 | -$3,271 | $1,080 | -$2,376 | -$2,706 | $1,892 | $223 | -$2,217 |

## What was tested

The open-source strategy versions of the three repositories on all futures: 55 versions on 18 futures, 990 combinations, 70,222 setting tests, nearly all of them searches with Standard fills. The best setting of each combination that can be tested and trades at least 20 times a year was then run again with High fill resolution (ATS Strategies 120b and 120c with Standard fills: they use a second bar series, which High does not allow). Each one that then made money, with at least 20 trades a year, went through the test over time. VORB and TS4 went straight to the accurate run on the four index futures, without a search.

- **ATS Strategies 182, 184, 185 and 287** trade on the past results of other strategies. That input covers only 15 May 2023 to 13 November 2026, so they have no trades outside these dates, and their test over time rests on 2024 alone.
- **CL:** 218 trading days between 6 March 2020 and 8 January 2021 are left out, because the joined price series of the contracts is at or below zero there and NinjaTrader can then refuse stops and targets.

| Result | Combinations |
|---|---:|
| passed | 86 |
| passed, size limit zero contracts | 34 |
| failed the test over time | 50 |
| lost money | 761 |
| too few trades (no setting trades 20 times a year) | 29 |
| lost money in the first search; its accurate run does not count | 12 |
| cannot be tested on this future | 18 |
| **all** | **990** |

Every combination with its figures: [PER-FUTURE-ALL-RESULTS.csv](PER-FUTURE-ALL-RESULTS.csv). How the study works: [PER-FUTURE-OPTIMIZATION.md](PER-FUTURE-OPTIMIZATION.md).

| Future | Versions with setting tests | Setting tests | Versions with a scored run | Passed |
|---|---:|---:|---:|---:|
| **MNQ** | 55 | 2,396 | 55 | 34 |
| **ZN** | 55 | 5,943 | 55 | 0 |
| **ZF** | 55 | 2,948 | 50 | 0 |
| **ZT** | 55 | 5,921 | 54 | 0 |
| **ES** | 55 | 3,436 | 55 | 22 |
| **MES** | 55 | 3,585 | 55 | 15 |
| **TN** | 55 | 4,564 | 54 | 0 |
| **FGBL** | 53 | 4,906 | 50 | 0 |
| **CL** | 55 | 6,200 | 54 | 4 |
| **FGBM** | 53 | 2,564 | 51 | 0 |
| **NQ** | 55 | 2,855 | 55 | 39 |
| **UB** | 55 | 2,937 | 46 | 0 |
| **FGBS** | 53 | 4,926 | 50 | 0 |
| **ZB** | 55 | 2,989 | 54 | 0 |
| **FESX** | 55 | 3,792 | 54 | 0 |
| **ZQ** | 50 | 2,643 | 41 | 0 |
| **NG** | 55 | 4,733 | 54 | 6 |
| **ZC** | 53 | 2,884 | 44 | 0 |

Left out:

- **The authors' own strategies** (the ATS author's open classes, license-key builds and vendor files): the study was limited to the open versions written here.
- **Four ATS strategies that need tick data** (121 A, B, C and 132): NinjaTrader holds about one year of ticks for them, too little to compare. Their results are in the [ATS catalogue](https://github.com/sppburke/ats-strategies/blob/main/independent-strategies/CATALOGUE.md).

## Using the strategy files

A strategy name with a link leads to its NinjaTrader file. The strategy's settings in the file are the tested ones, for one contract; the Analyzer's own options are not (see below). Folders: ATS: [`independent-strategies/per-future`](https://github.com/sppburke/ats-strategies/tree/main/independent-strategies/per-future), NinjaBot: [`Per-Future Strategies`](https://github.com/sppburke/ninja-bot/tree/main/Per-Future%20Strategies) and OrderFlox: [`Open Source/Strategies/OrderFloxAlgorithmsPerFuture`](https://github.com/sppburke/orderflox-strategies/tree/main/Open%20Source/Strategies/OrderFloxAlgorithmsPerFuture).

1. Copy the file into `Documents/NinjaTrader 8/bin/Custom/Strategies`, together with the files it needs (the README of each folder lists them), and compile (F5 in the NinjaScript editor).
2. Put it on a chart of the future with the bar size of the table. NinjaTrader must run in US Central time.
3. Keep the settings. Change only the number of contracts, as the basket table says. If the folder's README names an input file, set it in `InputCsvPath`.
4. Roll to the next contract month on the official rollover date that NinjaTrader shows.
5. VORB needs at least 120 earlier complete trading days on the chart, evening hours included, before it gives a signal. If it writes that its position must be reconciled, it has stopped: compare its position and orders with the account by hand, then start it again.

To repeat the one-contract back-test in the Strategy Analyzer, set *Order fill resolution* to High with 1-minute bars (Standard for the strategies marked so), slippage to 0, commission off, Tick Replay off and *Fill limit orders on touch* off. The files start with other values for these options, so set them every time. The study subtracts its own fees and slippage afterwards, so NinjaTrader's own total is higher than the tables.
